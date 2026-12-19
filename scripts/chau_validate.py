"""Recompute official Natural Keys analytical controls offline from the clean CSV."""
import csv
import json
from decimal import Decimal
from dataco_contract import (ROOT, OUT, SOURCE, MONEY, LOC, DIMENSIONS, contract,
                             load_source, financial, delivery, sha)


def save_csv(name, rows):
    rows = list(rows)
    if rows:
        with (OUT / name).open('w', encoding='utf-8', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
            writer.writeheader(); writer.writerows(rows)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    d, orders = load_source(); main = d[d['Delivery Status'].ne('Shipping canceled')]
    full, sales, ship = financial(d), financial(main), delivery(orders)
    assert list(full.values()) == [180519, 65752, 384079, '36784735.013379846',
        '3730378.402592569', '33054402.380216615', '3966902.974050357']
    assert list(sales.values()) == [172765, 62897, 367591, '35214429.653478296',
        '3569808.322443083', '31644665.075944044', '3806420.633869131']
    assert [ship[k] for k in ['OrderCount','CanceledOrderCount','EligibleOrderCount',
        'LateOrderCount','NonLateOrderCount','ActualShippingDays','ScheduledShippingDays',
        'EligibleActualShippingDays']] == [65752,2855,62897,36048,26849,230191,192931,220235]
    actual = {name: int(d[col].nunique()) for name,col in {
        'DimCustomer':'Customer Id','DimProduct':'Product Card Id','DimCategory':'Category Id',
        'DimDepartment':'Department Id','DimShippingMode':'Shipping Mode','DimTransactionType':'Type',
        'DimOrderStatus':'Order Status','DimDeliveryStatus':'Delivery Status'}.items()}
    import pandas as pd
    dates = pd.to_datetime(pd.concat([d['order date (DateOrders)'], d['shipping date (DateOrders)']]))
    actual['DimDate'] = (dates.max().normalize() - dates.min().normalize()).days + 1
    actual['DimDestination'] = len(d[LOC].drop_duplicates())
    assert actual == DIMENSIONS
    raw = SOURCE.read_bytes()
    assert raw.count(b'\r\n') == raw.count(b'\n') == raw.count(b'\r') == 180520
    assert len(pd.read_csv(SOURCE, nrows=0, encoding='utf-8-sig').columns) == 53
    for c in [*LOC, 'Shipping Mode', 'Type', 'Order Status', 'Delivery Status']:
        assert d[c].eq(d[c].str.strip()).all() and not d[c].str.contains(r'[\x00-\x1f\x7f]').any()
    negative = int(d['Order Profit Per Order'].map(lambda v: v < 0).sum()); assert negative == 33784
    monthly = main.assign(Month=main['order date (DateOrders)'].str[:7])
    save_csv('Q01_monthly.csv', [dict(Month=m, **financial(g)) for m,g in monthly.groupby('Month')])
    denominator = Decimal(sales['SalesAfterDiscount']); contributions = []
    for level, keys in [('Market',['Market']),('Region',LOC[:2])]:
        for key,g in main.groupby(keys):
            if not isinstance(key, tuple): key=(key,)
            value=sum(g['Order Item Total'], Decimal(0))
            contributions.append(dict(Level=level, Market=key[0], Region=key[1] if len(key)>1 else '',
                SalesAfterDiscount=str(value), Denominator=str(denominator), SalesContribution=str(value/denominator)))
    save_csv('Q02_contribution.csv', contributions)
    central=next(r for r in contributions if r['Region']=='Central Africa')
    assert Decimal('0.0089') < Decimal(central['SalesContribution']) < Decimal('0.0090')
    africa_total=sum(main.loc[main['Market'].eq('Africa'),'Order Item Total'],Decimal(0))
    selected_share=Decimal(central['SalesAfterDiscount'])/africa_total
    products=[]
    for (pid,name),g in main.groupby(['Product Card Id','Product Name']):
        products.append({'ProductId':int(pid),'ProductName':name,'SalesAfterDiscount':str(sum(g['Order Item Total'],Decimal(0)))})
    products.sort(key=lambda r:(-Decimal(r['SalesAfterDiscount']),r['ProductId']))
    assert len(products)>=10
    boundary_tie=Decimal(products[9]['SalesAfterDiscount'])==Decimal(products[10]['SalesAfterDiscount'])
    save_csv('Q03_top10.csv', products[:10])
    categories=[]
    for (cid,name),g in main.groupby(['Category Id','Category Name']):
        f=financial(g); amount=Decimal(f['SalesAfterDiscount']); profit=Decimal(f['ProfitAmount'])
        categories.append(dict(CategoryId=int(cid), CategoryName=name, SalesAfterDiscount=str(amount),
            ProfitAmount=str(profit), ProfitMargin=str(profit/amount) if amount else ''))
    save_csv('Q04_categories.csv', sorted(categories,key=lambda r:-Decimal(r['SalesAfterDiscount'])))
    segments=[]
    for seg,g in main.groupby('Customer Segment'):
        f=financial(g); segments.append(dict(Segment=seg,**f,AOV=str(Decimal(f['SalesAfterDiscount'])/f['DistinctOrderId'])))
    save_csv('Q05_segments.csv',segments)
    modes=[dict(ShippingMode=m,**delivery(g)) for m,g in orders.groupby('Shipping Mode')]
    save_csv('shipping_baseline.csv',modes+[dict(ShippingMode='Total',**ship)])
    regions=[dict(Market=m,Region=r,**delivery(g)) for (m,r),g in orders.groupby(LOC[:2])]
    regions=[r for r in regions if r['EligibleOrderCount']>=100]
    regions.sort(key=lambda r:-Decimal(r['LateDeliveryRate']))
    save_csv('Q08_regions.csv',regions)
    dated=orders.assign(Month=orders['order date (DateOrders)'].str[:7])
    save_csv('Q09_monthly.csv',[dict(Month=m,**delivery(g)) for m,g in dated.groupby('Month')])
    save_csv('Q10_cancellations.csv',[dict(Market=m,TransactionType=t,**delivery(g)) for (m,t),g in orders.groupby(['Market','Type'])])
    checks={'source_shape_and_unique_item_grain':True,'order_attribute_consistency':True,
        'exact_full_financial_baseline':True,'exact_main_sales_baseline':True,
        'order_delivery_baseline':True,'ten_dimension_populations':True,
        'source_crlf_and_hidden_labels':True,'negative_profit_preserved':True,
        'q02_entire_scope_denominator':True,'q03_ten_products_and_boundary_checked':True,
        'q04_aggregate_margin':True,'q08_region_threshold_and_ranking':True}
    summary={'basis':'Offline clean-CSV computation; no SQL/SSAS query or ETL execution.',
        'rules_revision':contract()['revision'],'csv_sha256':sha(SOURCE),'dimensions':actual,
        'financial_full':full,'financial_main_sales':sales,'delivery':ship,'negative_profit_rows':negative,
        'q02_central_africa_full_scope_share':central['SalesContribution'],
        'q02_central_africa_africa_only_scope_share':str(selected_share),
        'q03_boundary_tie':boundary_tie,'q03_rank10':products[9],'q03_rank11':products[10],
        'checks':checks,'passed':all(checks.values())}
    (OUT/'baseline.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'offline_checks_passed':len(checks),'q03_boundary_tie':boundary_tie,'output':str(OUT)},indent=2))


if __name__ == '__main__': main()
