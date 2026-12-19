"""Historical DataCoDW comparator: 32 staging fields and retained SQL.

python scripts/ssis_acceptance.py --write-hash-query
powershell -File scripts/ssis_capture.ps1 -Label after_run1 -HashQueryFile sql/12_Staging_32Field_Hashes.sql
python scripts/ssis_acceptance.py --verify-stored
"""
from __future__ import annotations
import argparse
import csv
import hashlib
import json
import subprocess
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'reports/validation/ssis_acceptance'
MONEY = ['Sales', 'Order Item Discount', 'Order Item Total', 'Order Profit Per Order']
FIELDS = [
    ('Order Item Id','int'),('Order Id','int'),('Customer Id','int'),
    ('Customer Segment','text'),('Customer City','text'),('Customer State','text'),('Customer Country','text'),
    ('Product Card Id','int'),('Product Name','text'),('Category Id','int'),('Category Name','text'),
    ('Department Id','int'),('Department Name','text'),
    ('order date (DateOrders)','date'),('shipping date (DateOrders)','date'),
    ('Market','text'),('Order Region','text'),('Order Country','text'),('Order State','text'),('Order City','text'),
    ('Shipping Mode','text'),('Type','text'),('Order Status','text'),('Delivery Status','text'),
    ('Days for shipping (real)','int'),('Days for shipment (scheduled)','int'),('Late_delivery_risk','int'),
    ('Order Item Quantity','int'),*[(c,'money') for c in MONEY]]
MODES = ['First Class','Same Day','Second Class','Standard Class']
NS = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'
TAG = lambda name: '{'+NS+'}'+name
ET.register_namespace('', NS)


def write_hash_query():
    parts=[]
    for name,kind in FIELDS:
        value=f'CONVERT(NVARCHAR(MAX),[{name}]'+(',120)' if kind=='date' else ')')
        parts.append(f"CASE WHEN [{name}] IS NULL THEN N'-1:' ELSE CONVERT(NVARCHAR(20),DATALENGTH({value})/2)+N':'+{value} END")
    sql="-- Read-only, exact 32-field typed fingerprints; UTF-16LE length prefixes preserve hidden/trailing characters.\n"
    sql+="SELECT [Order Item Id], CONVERT(VARCHAR(64),HASHBYTES('SHA2_256',\n    CAST(N'' AS NVARCHAR(MAX))+\n    "+' +\n    '.join(parts)+"),2) AS SHA256\nFROM dbo.StgDataCo ORDER BY [Order Item Id];\n"
    (ROOT/'sql/12_Staging_32Field_Hashes.sql').write_text(sql,encoding='utf-8')


def csv_baseline():
    source=ROOT/'data/processed/DataCoSupplyChainDataset_clean.csv'
    raw=source.read_bytes()
    assert raw.count(b'\r\n')==raw.count(b'\n')==180520 and raw.count(b'\r')==180520
    hashes={};orders={};full=[0,0,0,*[Decimal(0) for _ in MONEY]];main=[0,0,0,*[Decimal(0) for _ in MONEY]]
    quantity=[0,0];negative=0
    with source.open(encoding='utf-8-sig',newline='') as stream:
        reader=csv.DictReader(stream);assert len(reader.fieldnames)==53
        for row in reader:
            parts=[]
            for name,kind in FIELDS:
                value=row[name]
                if value=='': value=None
                elif kind=='int': value=str(int(value))
                elif kind=='money': value=format(Decimal(value),'.9f')
                elif kind=='date': value=datetime.fromisoformat(value).strftime('%Y-%m-%d %H:%M:%S')
                else:
                    assert not any(ord(c)<32 for c in value), (name,'control character')
                    assert value==value.strip(),(name,'edge whitespace')
                parts.append('-1:' if value is None else str(len(value.encode('utf-16-le'))//2)+':'+value)
            key=int(row['Order Item Id']);assert key not in hashes
            hashes[key]=hashlib.sha256(''.join(parts).encode('utf-16-le')).hexdigest().upper()
            canceled=row['Delivery Status']=='Shipping canceled'
            for values,include in [(full,True),(main,not canceled)]:
                if include:
                    values[0]+=1
                    for i,c in enumerate(MONEY,3):values[i]+=Decimal(row[c])
            quantity[0]+=int(row['Order Item Quantity'])
            if not canceled:quantity[1]+=int(row['Order Item Quantity'])
            negative+=Decimal(row['Order Profit Per Order'])<0
            attrs=tuple(row[c] for c in ['Shipping Mode','Delivery Status','Late_delivery_risk','Days for shipping (real)','Days for shipment (scheduled)'])
            order=row['Order Id']
            assert order not in orders or orders[order]==attrs
            orders[order]=attrs
    full[1]=len(hashes);full[2]=len(orders);main[1]=main[0];main[2]=sum(v[1]!='Shipping canceled' for v in orders.values())
    shipping={}
    for mode in [*MODES,'Total']:
        group=[v for v in orders.values() if mode=='Total' or v[0]==mode]
        eligible=[v for v in group if v[1]!='Shipping canceled']
        late=sum(v[2]=='1' for v in eligible);days=sum(int(v[3]) for v in eligible)
        shipping[mode]=[len(group),len(group)-len(eligible),len(eligible),late,
                        Decimal(late)/len(eligible) if eligible else None,Decimal(days)/len(eligible) if eligible else None,
                        days,sum(int(v[3]) for v in group),sum(int(v[4]) for v in group)]
    return {'csv_sha256':hashlib.sha256(raw).hexdigest(),'financial_full':full,'financial_main_sales':main,
            'quantity_full':quantity[0],'quantity_main_sales':quantity[1],'negative_profit':negative,'shipping':shipping},hashes


def tables(snapshot,first_column):
    return [s['rows'] for s in snapshot['result_sets'] if s['columns'][0]==first_column]


def validate_snapshot(snapshot,baseline,hashes,require_clean=True):
    checks=[]
    def check(name,passed,detail=''):
        checks.append({'check':name,'passed':bool(passed),'detail':detail})
    check('Live capture uses the unchanged input CSV',snapshot.get('csv_sha256')==baseline['csv_sha256'])
    scope_tables=tables(snapshot,'Scope')
    finance=[t for t in scope_tables if t and 'GrossSales' in t[0]]
    for table in finance:
        for row in table:
            expected=baseline['financial_full' if row['Scope']=='Full Dataset' else 'financial_main_sales']
            actual=[Decimal(row[c]) for c in ['ItemRows','DistinctItems','DistinctOrders','GrossSales','Discount','SalesValue','Profit']]
            check('Exact financial scope '+row['Scope'],actual==expected)
            check('Quantity '+row['Scope'],int(row['Quantity'])==baseline['quantity_full' if row['Scope']=='Full Dataset' else 'quantity_main_sales'])
    check('Both staging and item fact financial result sets captured',len(finance)==2)
    for table in tables(snapshot,'ShippingMode'):
        if not table or 'TotalOrders' not in table[0]:continue
        for row in table:
            mode=row['ShippingMode'];key=mode if require_clean else mode.rstrip('\r\n')
            check('Exact Shipping Mode label '+repr(mode),not require_clean or mode in [*MODES,'Total'])
            if key not in baseline['shipping']:continue
            expected=baseline['shipping'][key]
            actual=[int(row[c]) for c in ['TotalOrders','CanceledOrders','EligibleOrders','LateOrders','EligibleActualShippingDays','ActualShippingDays','ScheduledShippingDays']]
            check('Shipping numerators '+key,actual==[expected[i] for i in [0,1,2,3,6,7,8]])
            for column,i in [('LateRate',4),('AverageEligibleDays',5)]:
                check(column+' '+key,abs(Decimal(row[column])-expected[i])<Decimal('1e-20'))
    for col in ['Order Id','FactName','MissingFactItem','AdditionalFactItem','MissingFactOrder','AdditionalFactOrder']:
        check('No rows: '+col,all(not t for t in tables(snapshot,col)))
    check('Unique dimension business keys',all(int(r['DuplicateBusinessKeyGroups'])==0 for t in tables(snapshot,'DimensionName') for r in t))
    constraint_tables=tables(snapshot,'name')
    check('17 FK and 4 CHECK constraints captured',list(map(len,constraint_tables))==[17,4])
    check('All FK/CHECK enabled and trusted',all(r['is_disabled'] in ['0','False'] and r['is_not_trusted'] in ['0','False'] for t in constraint_tables for r in t))
    metadata=[r for t in tables(snapshot,'TableName') for r in t]
    staging={r['ColumnName']:r for r in metadata if r['TableName']=='StgDataCo'}
    type_errors=[]
    for name,kind in FIELDS:
        r=staging.get(name,{})
        expected_type={'text':'nvarchar','date':'datetime2','money':'decimal','int':'bit' if name=='Late_delivery_risk' else 'int'}[kind]
        ok=r.get('SQLType')==expected_type
        if kind=='text':ok=ok and r.get('max_length')=='200'
        if kind=='money':ok=ok and r.get('precision')=='19' and r.get('scale')=='9'
        if kind=='date':ok=ok and r.get('scale')=='0'
        if not ok:type_errors.append(name)
    check('All 32 deployed staging names and types preserved',len(staging)==32 and not type_errors,type_errors)
    fact_money=[r for r in metadata if r['TableName']=='FactOrderItem' and r['ColumnName'] in ['SalesBeforeDiscount','DiscountAmount','SalesAfterDiscount','ProfitAmount']]
    check('Fact monetary precision preserved',len(fact_money)==4 and all(r['SQLType']=='decimal' and r['precision']=='19' and r['scale']=='9' for r in fact_money))
    fact_keys=[r for r in metadata if r['TableName'] in ['FactOrderItem','FactOrderDelivery'] and r['ColumnName'].endswith('Key')]
    check('All 17 deployed fact FK columns are nonnullable',len(fact_keys)==17 and all(r['is_nullable'] in ['0','False'] for r in fact_keys))
    date_rows=tables(snapshot,'Dates')[0]
    check('Continuous 1133-day date coverage',len(date_rows)==1 and date_rows[0]['Dates']==date_rows[0]['RequiredContinuousDays']=='1133')
    dim=tables(snapshot,'ShippingModeKey')[0]
    expected_hex={m:m.encode('utf-16-le').hex().upper() for m in MODES}
    check('Exactly four approved binary dimension labels',len(dim)==4 and {r['ShippingMode']:r['LabelUTF16Hex'] for r in dim}==expected_hex)
    stages=[t for t in tables(snapshot,'ShippingMode') if t and 'LabelUTF16Hex' in t[0]][0]
    check('Exactly four approved binary staging labels',len(stages)==4 and {r['ShippingMode']:r['LabelUTF16Hex'] for r in stages}==expected_hex)
    check('No hidden or edge characters in shipping labels',all(int(r['AffectedRows'])==0 for t in tables(snapshot,'Scope') for r in t if 'AffectedRows' in r))
    check('First Class exact filter',tables(snapshot,'LabelFilter')[0][0]['Matches']=='27814')
    check('Negative profit preserved',int(tables(snapshot,'NegativeProfitRows')[0][0]['NegativeProfitRows'])==baseline['negative_profit']==33784)
    for t in tables(snapshot,'FactSourceComparison'):
        r=t[0];expected=180519 if r['FactSourceComparison']=='FactOrderItem' else 65752
        check('Fact source EXCEPT both ways '+r['FactSourceComparison'],int(r['JoinedRows'])==expected and r['DifferentExpectedRows']==r['DifferentActualRows']=='0')
    path=OUT/(snapshot['label']+'_staging_hashes.csv')
    if path.exists():
        with path.open(newline='',encoding='utf-8-sig') as stream:actual={int(r['Order Item Id']):r['SHA256'] for r in csv.DictReader(stream)}
        bad=[k for k in hashes.keys()|actual.keys() if hashes.get(k)!=actual.get(k)]
        check('All 32 typed CSV-staging fields exact',not bad,{'rows':len(actual),'mismatched_rows':len(bad),'first_item_ids':bad[:20],'fields':len(FIELDS),'method':'SHA256 of length-prefixed UTF-16LE; no text trimming, NULL distinct from empty'})
    else:check('All 32 typed CSV-staging fields exact',False,'Missing hash export')
    return checks


def main():
    parser=argparse.ArgumentParser(description='Historical DataCoDW staging evidence verifier; not the Natural Keys pipeline.')
    parser.add_argument('--verify-stored',action='store_true')
    parser.add_argument('--finalize',action='store_true',help='Retired: use chau_update_workbook.py for the current workbook.')
    parser.add_argument('--write-hash-query',action='store_true')
    args=parser.parse_args()
    if args.finalize:parser.error('Historical finalization is retired. Use python scripts/chau_update_workbook.py.')
    if args.write_hash_query:write_hash_query()
    if args.verify_stored:
        baseline,hashes=csv_baseline()
        snapshot=json.loads((OUT/'after_run1.json').read_text())
        checks=validate_snapshot(snapshot,baseline,hashes)
        assert checks and all(c['passed'] for c in checks)
        print(json.dumps({'scope':'Historical DataCoDW staging / two-fact implementation',
            'offline_checks_passed':len(checks),'new_sql_executed':False,'new_etl_executed':False}))


if __name__=='__main__':main()
