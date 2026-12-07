"""Recompute Chau's CSV controls and reconcile recorded SQL evidence without writes to SQL.

Run from any directory with the project's Python interpreter. Only aggregate outputs
are saved. Monetary arithmetic uses Decimal. No customer personal fields are read.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import subprocess
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
import xml.etree.ElementTree as ET

import pandas as pd
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'reports' / 'validation'
MONEY = ['Sales', 'Order Item Discount', 'Order Item Total', 'Order Profit Per Order']
LOCATION = ['Market', 'Order Region', 'Order Country', 'Order State', 'Order City']
ORDER_ATTRS = ['Customer Id', 'order date (DateOrders)', 'shipping date (DateOrders)',
               'Shipping Mode', 'Type', 'Order Status', 'Delivery Status',
               'Days for shipping (real)', 'Days for shipment (scheduled)',
               'Late_delivery_risk', *LOCATION]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT, text=True).strip()


def ratio(a, b):
    return Decimal(int(a)) / Decimal(int(b)) if b else None


def financial(frame):
    return [len(frame), frame['Order Item Id'].nunique(), frame['Order Id'].nunique(),
            *[sum(frame[c], Decimal(0)) for c in MONEY]]


def shipping(frame):
    eligible = frame['Delivery Status'].ne('Shipping canceled')
    late = eligible & frame['Late_delivery_risk'].eq('1')
    days = int(frame.loc[eligible, 'Days for shipping (real)'].sum())
    n = int(eligible.sum())
    return [len(frame), int((~eligible).sum()), n, int(late.sum()),
            ratio(late.sum(), n), ratio(days, n), days,
            int(frame['Days for shipping (real)'].sum()),
            int(frame['Days for shipment (scheduled)'].sum())]


def scalar(value):
    if isinstance(value, Decimal):
        return format(value, 'f')
    if hasattr(value, 'item'):
        return value.item()
    return value


def save_csv(name, rows):
    if not rows:
        return
    with (OUT / name).open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows([{k: scalar(v) for k, v in r.items()} for r in rows])


def markdown_table(section):
    text = (ROOT / 'docs/SSIS_Validation_Results.md').read_text(encoding='utf-8')
    block = text.split(section, 1)[1].split('\n## ', 1)[0]
    return [[v.strip() for v in line.strip().strip('|').split('|')]
            for line in block.splitlines() if line.startswith('|')]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    src = ROOT / 'data/processed/DataCoSupplyChainDataset_clean.csv'
    fields = list(dict.fromkeys(['Order Item Id', 'Order Id', 'Product Card Id',
        'Product Name', 'Category Id', 'Category Name', 'Department Id', 'Department Name',
        'Customer Segment', 'Customer City', 'Customer State', 'Customer Country',
        'Order Item Quantity', *ORDER_ATTRS, *MONEY]))
    d = pd.read_csv(src, usecols=fields, dtype=str, keep_default_na=False, encoding='utf-8-sig')
    checks = []

    def check(name, condition, detail):
        checks.append({'check': name, 'passed': bool(condition), 'detail': detail})

    check('Agreed Git blob identity', git('hash-object', str(src)) ==
          git('rev-parse', 'd0c66bc:data/processed/DataCoSupplyChainDataset_clean.csv'),
          'Working CSV compared with the blob in commit d0c66bc.')
    check('Unique item IDs', d['Order Item Id'].is_unique, f'{len(d)} input rows')
    check('Required source cells present', d[fields].ne('').all().all(), 'No imputation permitted.')
    raw_bytes = src.read_bytes()
    check('CSV input uses CRLF only', raw_bytes.count(b'\r\n') == raw_bytes.count(b'\n') == 180520
          and raw_bytes.count(b'\r') == 180520, 'UTF-8, 53 columns; CRLF is the SSIS input contract.')
    source_text = [c for c in fields if c not in MONEY and c not in
                   ['Order Item Id','Order Id','Product Card Id','Category Id','Department Id',
                    'Customer Id','Order Item Quantity','Days for shipping (real)',
                    'Days for shipment (scheduled)','Late_delivery_risk']]
    check('CSV text contains no control or edge whitespace', all(
        not d[c].str.contains(r'[\x00-\x1f\x7f]',regex=True).any() and d[c].eq(d[c].str.strip()).all()
        for c in source_text), 'No trim is applied during validation; invisible differences fail.')
    flat = ET.parse(ROOT/'ssis/DataCo_SSIS/DataCo_SSIS/Load_StgDataCo.dtsx').getroot()
    dts = '{www.microsoft.com/SqlServer/Dts}'
    cm = next(e for e in flat.iter() if e.tag == dts+'ConnectionManager' and dts+'HeaderRowDelimiter' in e.attrib)
    columns = cm.find(dts+'FlatFileColumns')
    check('SSIS header and final column delimiters are CRLF',
          cm.attrib[dts+'HeaderRowDelimiter'] == '_x000D__x000A_' and len(columns)==53 and
          columns[-1].attrib[dts+'ColumnDelimiter']=='_x000D__x000A_', 'All mappings and source metadata retained.')
    conflicts = d.groupby('Order Id', sort=False)[ORDER_ATTRS].nunique(dropna=False).gt(1).sum()
    check('Order attribute consistency', conflicts.eq(0).all(), conflicts.to_dict())
    for key, attrs in [('Customer Id', ['Customer Segment', 'Customer City', 'Customer State', 'Customer Country']),
                       ('Product Card Id', ['Product Name', 'Category Id', 'Category Name', 'Department Id', 'Department Name'])]:
        bad = d.groupby(key)[attrs].nunique(dropna=False).gt(1).sum()
        check(key + ' attribute consistency', bad.eq(0).all(), bad.to_dict())
    if not all(x['passed'] for x in checks):
        raise ValueError('Source identity, completeness or grain checks failed: ' + str(checks))
    for c in MONEY:
        d[c] = d[c].map(Decimal)
        check(c + ' decimal(19,9) compatibility', d[c].map(
            lambda x: x.is_finite() and abs(x) < Decimal('10000000000') and
            x == x.quantize(Decimal('.000000001'))).all(), 'No precision loss allowed.')
    for c in ['Order Item Quantity', 'Days for shipping (real)', 'Days for shipment (scheduled)']:
        v = pd.to_numeric(d[c], errors='raise')
        check(c + ' integer domain', (v.ge(0) & v.mod(1).eq(0)).all(), 'Observed integer values.')
        d[c] = v.astype('int64')
    orders = d[['Order Id', *ORDER_ATTRS]].drop_duplicates('Order Id').copy()
    check('Late flag agrees with delivery status',
          orders['Late_delivery_risk'].eq('1').eq(orders['Delivery Status'].eq('Late delivery')).all(),
          'Includes checking that canceled shipments have a zero late flag.')
    check('Risk domain', orders['Late_delivery_risk'].isin(['0', '1']).all(), 'Binary source flag.')
    main_sales = d.loc[d['Delivery Status'].ne('Shipping canceled')]
    full, main_values = financial(d), financial(main_sales)
    modes = {m: shipping(g) for m, g in orders.groupby('Shipping Mode', sort=True)}
    total = shipping(orders)
    check('Shipping subgroup counts and numerators reconcile',
          all(sum(v[i] for v in modes.values()) == total[i] for i in [0, 1, 2, 3, 6, 7, 8]),
          'Totals recomputed from counts and eligible day numerators, not averages of ratios.')
    check('Eligible orders match main-sales distinct orders', main_values[2] == total[2], str(total[2]))
    baseline = full + main_values + total[:6]
    wb = load_workbook(ROOT / 'reports/DataCo_Analysis_Validation.xlsx', read_only=True)
    ws = wb['Staging Validation']
    for row, expected in enumerate(baseline, 5):
        old = ws.cell(row, 4).value
        if isinstance(expected, Decimal) and row in [23, 24]:
            ok = old is not None and abs(Decimal(str(old)) - expected) < Decimal('1e-14')
        else:
            ok = old is not None and Decimal(str(old)) == Decimal(str(expected))
        check(f'Existing CSV baseline D{row}', ok, f'Independent recomputation: {expected}')
    for row, mode in enumerate(['First Class', 'Same Day', 'Second Class', 'Standard Class', 'Total'], 28):
        values = total if mode == 'Total' else modes[mode]
        for col, expected in enumerate(values[:6], 2):
            old = ws.cell(row, col).value
            check(f'Existing shipping baseline {mode} column {col}', old is not None and
                  abs(Decimal(str(old)) - Decimal(str(expected))) < Decimal('1e-14'), str(expected))
    wb.close()

    # Read actual recorded outputs. These are historical observations, not fresh queries.
    stage = {r[0]: r[1] for r in markdown_table('## 2. Staging') if len(r) == 2}
    fact_money = {r[0]: r[1:] for r in markdown_table('## 4. FactOrderItem') if len(r) == 3}
    fact_counts = {r[0]: r[1] for r in markdown_table('## 4. FactOrderItem') if len(r) == 2}
    delivery = {r[0]: r[1] for r in markdown_table('## 5. FactOrderDelivery') if len(r) == 2}
    day_totals = {r[0]: r[1:] for r in markdown_table('## 5. FactOrderDelivery') if len(r) == 3}
    def num(s):
        return Decimal(s.replace(',', '').replace('%', ''))
    evidence = 'docs/SSIS_Validation_Results.md; docs/images/SSIS_Facts_Validation.png'
    records = []
    def compare(scope, metric, csv_value, sql_value, source=evidence, note=''):
        observed = num(sql_value) if sql_value is not None else None
        diff = observed - Decimal(str(csv_value)) if observed is not None else None
        records.append({'scope': scope, 'metric': metric, 'csv': scalar(csv_value),
                        'sql': scalar(observed), 'difference': scalar(diff),
                        'status': 'PENDING' if observed is None else ('PASS (recorded)' if diff == 0 else 'FAIL'),
                        'evidence': source if observed is not None else '', 'note': note})
    for i, name in enumerate(['Rows', 'Distinct order item IDs', 'Distinct order IDs']):
        compare('Staging full dataset', name, full[i], stage[name],
                'docs/SSIS_Validation_Results.md; docs/images/SSIS_Staging_Validation.png')
    labels = ['Sales before discount', 'Discount amount', 'Sales after discount', 'Recorded profit']
    for scope, pos in [('Staging full dataset', 0), ('FactOrderItem full dataset', 1)]:
        compare(scope, 'Quantity', int(d['Order Item Quantity'].sum()), fact_money['Quantity'][pos])
        for i, label in enumerate(labels): compare(scope, label, full[i+3], fact_money[label][pos])
    for i, label in enumerate(['Rows', 'Distinct order item IDs', 'Distinct order IDs']):
        compare('FactOrderItem full dataset', label, full[i], fact_counts[label], note='Also visible in fact validation screenshot.')
    for i, label in enumerate(['Rows', 'Shipping-canceled orders', 'Eligible orders', 'Late orders']):
        compare('FactOrderDelivery all orders', label, total[i], delivery[label])
    for i, label in [(7, 'Actual shipping days'), (8, 'Scheduled shipping days'), (6, 'Eligible actual shipping days')]:
        for scope, pos in [('Staging order grain', 0), ('FactOrderDelivery all orders', 1)]:
            compare(scope, label, total[i], day_totals[label][pos])
    for label, val in zip(['Rows', 'Distinct order item IDs', 'Distinct order IDs', *labels], main_values):
        compare('Staging main sales', label, val, None, note='No recorded SQL output for this filtered scope.')
    observed_rate = num(delivery['Late delivery rate among eligible orders'])
    check('Recorded percentage display', (total[4]*100).quantize(Decimal('.01')) == observed_rate,
          '57.31% is rounded to two percentage decimals, not an exact source ratio.')

    dimensions = {name: int(value) for name, value in {
        'DimDate': (pd.to_datetime(pd.concat([d[ORDER_ATTRS[1]], d[ORDER_ATTRS[2]]])).max().normalize() -
                    pd.to_datetime(pd.concat([d[ORDER_ATTRS[1]], d[ORDER_ATTRS[2]]])).min().normalize()).days + 1,
        'DimCustomer': d['Customer Id'].nunique(), 'DimProduct': d['Product Card Id'].nunique(),
        'DimDestination': len(d[LOCATION].drop_duplicates()), 'DimShippingMode': d['Shipping Mode'].nunique(),
        'DimTransactionType': d['Type'].nunique(), 'DimOrderStatus': d['Order Status'].nunique(),
        'DimDeliveryStatus': d['Delivery Status'].nunique()}.items()}
    for r in markdown_table('## 3. Dimensions'):
        if r[0] in dimensions: compare('Dimensions', r[0], dimensions[r[0]], r[1],
              'docs/SSIS_Validation_Results.md; docs/images/SSIS_Dimensions_Validation.png')
    live_dir = ROOT/'reports/validation/ssis_acceptance'
    live_path = live_dir/'after_run1.json'
    if live_path.exists():
        live = json.loads(live_path.read_text(encoding='utf-8'))
        check('Live capture uses the current CSV hash', live.get('csv_sha256') == digest(src), str(live_path))
        def sets(first):
            return [s['rows'] for s in live['result_sets'] if s['columns'][0] == first]
        finances = [t for t in sets('Scope') if t and 'GrossSales' in t[0]]
        shipping_total = next(r for t in sets('ShippingMode') for r in t if r.get('ShippingMode')=='Total' and 'TotalOrders' in r)
        dims = {r['Dimension']:r['Rows'] for t in sets('Dimension') for r in t}
        metric_columns = dict(zip(labels,['GrossSales','Discount','SalesValue','Profit']))
        metric_columns.update({'Rows':'ItemRows','Distinct order item IDs':'DistinctItems','Distinct order IDs':'DistinctOrders','Quantity':'Quantity'})
        ship_columns = {'Rows':'TotalOrders','Shipping-canceled orders':'CanceledOrders','Eligible orders':'EligibleOrders','Late orders':'LateOrders',
                        'Actual shipping days':'ActualShippingDays','Scheduled shipping days':'ScheduledShippingDays','Eligible actual shipping days':'EligibleActualShippingDays'}
        for record in records:
            scope=record['scope'];metric=record['metric']
            if scope=='Dimensions':observed=Decimal(dims[metric])
            elif scope in ['Staging order grain','FactOrderDelivery all orders']:observed=Decimal(shipping_total[ship_columns[metric]])
            else:
                table=finances[1 if scope=='FactOrderItem full dataset' else 0]
                row=next(r for r in table if r['Scope']==('Main Sales Scope' if scope=='Staging main sales' else 'Full Dataset'))
                observed=Decimal(row[metric_columns[metric]])
            difference=observed-Decimal(str(record['csv']))
            record.update(sql=scalar(observed),difference=scalar(difference),status='PASS (live capture)' if difference==0 else 'FAIL',
                          evidence=live_path.relative_to(ROOT).as_posix(),note='Actual SQL captured after CRLF repair. Complete Master_ETL execution status is separate; this CSV script does not execute SQL.')
        labels_live = [r for t in sets('ShippingModeKey') for r in t]
        check('SQL shipping labels match exact source UTF-16 bytes', len(labels_live)==4 and
              {r['ShippingMode']:r['LabelUTF16Hex'] for r in labels_live} ==
              {m:m.encode('utf-16-le').hex().upper() for m in d['Shipping Mode'].unique()}, 'Binary comparison detects CR/LF and trailing spaces.')
    check('Recorded SQL comparisons agree', all(r['status'] != 'FAIL' for r in records),
          'Only same-scope recorded aggregates are compared. Missing output remains PENDING.')
    text_lengths = {c: int(d[c].map(lambda s: len(s.encode('utf-16-le'))//2).max())
                    for c in fields if c not in MONEY and pd.api.types.is_string_dtype(d[c])}
    actual_text = ['Customer Segment', 'Customer City', 'Customer State', 'Customer Country',
                  'Product Name', 'Category Name', 'Department Name', *LOCATION,
                  'Shipping Mode', 'Type', 'Order Status', 'Delivery Status']
    check('Staging text fits NVARCHAR(100)', all(text_lengths[c] <= 100 for c in actual_text),
          {c: text_lengths[c] for c in actual_text})
    # CSV equivalents for future cube tests. These are not cube results.
    shipping_names = ['Total Orders', 'Canceled Orders', 'Eligible Orders', 'Late Orders',
                      'Late Delivery Rate', 'Average Actual Shipping Days', 'Eligible Actual Shipping Days',
                      'Actual Shipping Days', 'Scheduled Shipping Days']
    save_csv('shipping_baseline.csv', [dict(zip(['Shipping Mode', *shipping_names], [m, *v]))
             for m, v in [*modes.items(), ('Total', total)]])
    for filename, keys in [('Q08_regions_csv.csv', LOCATION[:2]), ('Q08_countries_csv.csv', LOCATION[:3]),
                           ('Q10_cancellations_csv.csv', ['Type', 'Market'])]:
        rows = []
        for key, group in orders.groupby(keys, sort=True):
            key = key if isinstance(key, tuple) else (key,)
            vals = shipping(group)
            row = dict(zip(keys, key)); row.update(dict(zip(shipping_names, vals)))
            row['Cancellation Rate'] = ratio(vals[1], vals[0])
            if filename.startswith('Q08_countries'): row['Country Ranking Eligible (>=100)'] = vals[2] >= 100
            rows.append(row)
        save_csv(filename, rows)
    dated = orders.assign(**{'Order Year-Month': orders['order date (DateOrders)'].str[:7]})
    save_csv('Q09_monthly_csv.csv', [dict(zip(['Order Year-Month', *shipping_names], [key, *shipping(group)]))
             for key, group in dated.groupby('Order Year-Month', sort=True)])
    save_csv('csv_sql_reconciliation.csv', records)
    save_csv('csv_checks.csv', checks)
    package_inventory = []
    for p in sorted((ROOT/'ssis').rglob('*.dtsx')):
        r = ET.parse(p).getroot()
        elems = list(r.iter())
        package_inventory.append({'path': p.relative_to(ROOT).as_posix(), 'sha256': digest(p),
            'tasks': [{k.split('}')[-1]: v for k, v in e.attrib.items() if k.split('}')[-1] in
                      ['ObjectName', 'ExecutableType']} for e in elems if e.tag.endswith('}Executable')],
            'components': [e.attrib for e in elems if e.tag == 'component'],
            'paths': [e.attrib for e in elems if e.tag == 'path'],
            'monetary_output_columns': [e.attrib for e in elems if e.tag == 'outputColumn' and
                          e.attrib.get('dataType') in ['numeric', 'decimal']]})
    result = {'generated_utc': datetime.now(timezone.utc).isoformat(), 'git_head': git('rev-parse', 'HEAD'),
              'csv_sha256': digest(src), 'csv_git_blob': git('hash-object', str(src)),
              'agreed_blob': git('rev-parse', 'd0c66bc:data/processed/DataCoSupplyChainDataset_clean.csv'),
              'financial_full': list(map(scalar, full)), 'financial_main_sales': list(map(scalar, main_values)),
              'quantity_full': int(d['Order Item Quantity'].sum()),
              'quantity_main_sales': int(main_sales['Order Item Quantity'].sum()),
              'shipping': {k: list(map(scalar, v)) for k, v in {**modes, 'Total': total}.items()},
              'dimensions': dimensions, 'text_utf16_max_lengths': text_lengths,
              'checks': checks, 'comparisons': records, 'package_inventory': package_inventory,
              'execution_basis': 'CSV executed locally; SQL uses dated live post-repair captures when present, otherwise historic recorded evidence. This script does not connect to SQL.',
              'recorded_evidence_sha256': {p.relative_to(ROOT).as_posix(): digest(p) for p in
                  [ROOT/'docs/SSIS_Validation_Results.md', *sorted((ROOT/'docs/images').glob('SSIS_*.png'))]}}
    (OUT/'baseline.json').write_text(json.dumps(result, indent=2, ensure_ascii=True), encoding='utf-8')
    if not all(c['passed'] for c in checks):
        raise AssertionError('Validation failed. Inspect reports/validation/csv_checks.csv.')
    print(json.dumps({'checks_passed': len(checks), 'recorded_comparisons': len(records),
                      'pending': sum(x['status']=='PENDING' for x in records),
                      'csv_sha256': result['csv_sha256']}, indent=2))


if __name__ == '__main__':
    main()
