"""Prepare independent C2/C3 controls without SQL writes or a replacement SSAS cube.

The approved reference revision is read with git show into a temporary snapshot.
Existing workbooks, baselines, source data and Nguyen's implementation are not
updated by this script. Monetary inputs are strings and use Decimal arithmetic.
"""
from __future__ import annotations
import csv
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import tempfile
from datetime import datetime, timezone
from decimal import Decimal

import pandas as pd
from openpyxl import load_workbook

ROOT=Path(__file__).resolve().parents[1]
REV='a9a1c95cc2189e6eb3df68014296bdce8e37ce85'
OUT=ROOT/'reports/ssas_validation'
TEMP=Path(tempfile.gettempdir())/'bi_chau_ssas_stage'
MONEY=['Sales','Order Item Discount','Order Item Total','Order Profit Per Order']
LOC=['Market','Order Region','Order Country','Order State','Order City']
ORDER=['Customer Id','order date (DateOrders)','shipping date (DateOrders)',
       'Shipping Mode','Type','Order Status','Delivery Status','Late_delivery_risk',
       'Days for shipping (real)','Days for shipment (scheduled)',*LOC]


def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=True)


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def reference_file(name):
    data=subprocess.check_output(['git','show',REV+':'+name],cwd=ROOT)
    p=TEMP/'reference'/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
    return p


def prepare():
    OUT.mkdir(parents=True,exist_ok=True)
    source=ROOT/'data/processed/DataCoSupplyChainDataset_clean.csv'
    baseline=json.loads((ROOT/'reports/validation/baseline.json').read_text())
    source_digest=sha(source)
    assert source_digest==baseline['csv_sha256']
    # The existing acceptance function is imported but its mutating main is never run.
    code=reference_file('scripts/ssis_acceptance.py')
    for name in ['after_run1.json','after_run1_staging_hashes.csv','acceptance_summary.json','after_run1_validation.json']:
        reference_file('reports/validation/ssis_acceptance/'+name)
    spec=importlib.util.spec_from_file_location('approved_acceptance',code)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    module.ROOT=ROOT;module.OUT=TEMP/'reference/reports/validation/ssis_acceptance'
    approved,hashes=module.csv_baseline()
    capture=json.loads((module.OUT/'after_run1.json').read_text())
    checks=module.validate_snapshot(capture,approved,hashes)
    assert all(c['passed'] for c in checks),[c for c in checks if not c['passed']]
    validation=json.loads((module.OUT/'after_run1_validation.json').read_text())
    artifact_checks=[]
    for name,digest in validation['artifacts_sha256'].items():
        data=(module.OUT/name).read_bytes()
        git_sha=hashlib.sha256(data).hexdigest()
        crlf_sha=hashlib.sha256(data.replace(b'\r\n',b'\n').replace(b'\n',b'\r\n')).hexdigest()
        assert digest in [git_sha,crlf_sha],f'Unexpected capture bytes: {name}'
        artifact_checks.append({'file':name,'git_blob_sha256':git_sha,'recorded_capture_sha256':digest,
              'crlf_reconstruction_sha256':crlf_sha,
              'explanation':'Git LF-normalized text. Reconstructing CRLF alone exactly reproduces recorded capture hash.'})
    summary=json.loads((module.OUT/'acceptance_summary.json').read_text())
    assert summary['passed'] and not summary['second_run_data_verified']
    provenance={
        'working_head':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        'approved_reference_revision':REV,'csv_sha256':source_digest,
        'verified_utc':datetime.now(timezone.utc).isoformat(),
        'rechecked_first_run_checks':len(checks),'rechecked_first_run_passed':True,
        'sql_capture_observed_utc':capture['observed_utc'],
        'retained_capture_sha256':sha(module.OUT/'after_run1.json'),
        'retained_fingerprints_sha256':sha(module.OUT/'after_run1_staging_hashes.csv'),
        'typed_rows_compared':len(hashes),'fields_per_row':32,
        'artifact_byte_provenance':artifact_checks,
        'execution_basis':'Offline verification of retained first-run SQL/fingerprints; no new SQL or ETL execution.',
        'repeat_basis':'Accepted operator confirmation; post-repeat data not independently verified.',
        'reference_access':'Read-only git show. No checkout, pull or local implementation replacement.',
        'checks':checks}
    (OUT/'reference_provenance.json').write_text(json.dumps(provenance,indent=2),encoding='utf-8')
    # Current reference specification supersedes old provisional Q02/Q03/Q04 notes.
    book=load_workbook(reference_file('reports/DataCo_Analysis_Validation.xlsx'),read_only=True)
    ws=book['Q01-Q10'];specs=[]
    for row in range(5,15):
        specs.append(dict(zip(['id','question','objective','grain','dimensions','source_measures',
            'calculation','filters','result','visualization','acceptance','decisions','planning_pages'],
            [ws.cell(row,c).value for c in range(1,14)])))
    book.close()
    (OUT/'approved_question_specification.json').write_text(json.dumps({'revision':REV,'questions':specs},indent=2,ensure_ascii=False),encoding='utf-8')
    fields=list(dict.fromkeys(['Order Item Id','Order Id','Product Card Id','Product Name',
          'Category Id','Category Name','Department Id','Department Name','Customer Segment',
          'Customer City','Customer State','Customer Country','Order Item Quantity',*ORDER,*MONEY]))
    d=pd.read_csv(source,encoding='utf-8-sig',dtype=str,keep_default_na=False,usecols=fields)
    assert d['Order Item Id'].is_unique and d[fields].ne('').all().all()
    assert not d.groupby('Order Id')[ORDER].nunique(dropna=False).gt(1).any().any()
    for c in MONEY:d[c]=d[c].map(Decimal)
    for c in ['Order Item Quantity','Days for shipping (real)','Days for shipment (scheduled)']:d[c]=d[c].map(int)
    orders=d[['Order Id',*ORDER]].drop_duplicates('Order Id').copy()
    hierarchy=[]
    def dependency(name,child,parents):
        tuples=d[child+parents].drop_duplicates()
        conflicts=int(tuples.groupby(child,dropna=False).size().gt(1).sum())
        hierarchy.append({'relationship':name,'child_key_columns':child,'parent_columns':parents,
                          'child_nodes_with_multiple_parents':conflicts,
                          'result':'VALID SOURCE DEPENDENCY' if conflicts==0 else 'ANCESTOR CONTEXT REQUIRED',
                          'cube_attribute_relationship_verified':False})
    dependency('ProductId -> category/department/name',['Product Card Id'],['Product Name','Category Id','Department Id'])
    dependency('CategoryId -> department/name',['Category Id'],['Department Id','Category Name'])
    dependency('DepartmentId -> label',['Department Id'],['Department Name'])
    dependency('CustomerId -> segment/geography',['Customer Id'],['Customer Segment','Customer City','Customer State','Customer Country'])
    dependency('Region name -> market',['Order Region'],['Market'])
    dependency('Country name -> region/market',['Order Country'],['Order Region','Market'])
    dependency('Country path -> region/market',['Market','Order Region','Order Country'],[])
    dependency('State name -> country path',['Order State'],LOC[:3])
    dependency('State path -> country path',LOC[:4],[])
    dependency('City name -> state/country path',['Order City'],LOC[:4])
    dependency('City path -> state/country path',LOC,[])
    (OUT/'source_hierarchy_checks.json').write_text(json.dumps(hierarchy,indent=2),encoding='utf-8')
    rows=[];cases=[];group_seq={}
    def add(group,measure,grain,filters,value,kind='count',basis='CSV',numerator=None,denominator=None,notes=''):
        group_seq[group]=group_seq.get(group,0)+1
        context={'grain':grain,'filters':filters,'measure':measure,'rules_revision':REV,'csv_sha256':source_digest}
        ident=f'{group}-{group_seq[group]:02d}'
        rows.append({'test_id':ident,'measure':measure,'dimension_grain':grain,'filter_context':canonical(filters),
          'reference_result':None if value is None else format(value,'.9f') if kind=='money' else str(value),
          'reference_kind':kind,'reference_basis':basis,'ssas_result':None,'difference':None,'conclusion':'Blocked',
          'reference_evidence':'scripts/chau_ssas_reference.py; reports/ssas_validation/reference_provenance.json',
          'cube_evidence':None,'precision_tolerance':'Exact integer' if kind=='count' else
               'Exact Decimal; any nondecimal cube tolerance requires team agreement' if kind=='money' else
               'Undefined/blank required' if value is None else 'Proposed absolute 1e-12; confirm after inspecting cube type',
          'notes':notes,'numerator':None if numerator is None else str(numerator),
          'denominator':None if denominator is None else str(denominator),
          'context_sha256':hashlib.sha256(canonical(context).encode()).hexdigest()})
        return ident
    def select(frame,filters):
        z=frame
        for key,val in filters.items():
            if key=='date_role':continue
            if key=='date_month':z=z.loc[z[filters['date_role']].str[:7].eq(val)]
            elif key=='date_year':z=z.loc[z[filters['date_role']].str[:4].eq(str(val))]
            elif key=='exclude_shipping_canceled':
                if val:z=z.loc[z['Delivery Status'].ne('Shipping canceled')]
            else:z=z.loc[z[key].eq(val)]
        return z
    def item_controls(group,filters,metrics=None):
        z=select(d,filters)
        values={'LineCount':len(z),'DistinctOrderId':z['Order Id'].nunique(),'Quantity':int(z['Order Item Quantity'].sum()),
          **{dest:sum(z[src],Decimal(0)) for src,dest in zip(MONEY,['SalesBeforeDiscount','DiscountAmount','SalesAfterDiscount','ProfitAmount'])}}
        for metric in metrics or values:
            if metric=='AOV':
                a=values['SalesAfterDiscount'];n=values['DistinctOrderId']
                add(group,metric,'FactOrderItem',filters,a/Decimal(n) if n else None,'ratio',numerator=a,denominator=n)
            elif metric=='ProfitMargin':
                a=values['ProfitAmount'];n=values['SalesAfterDiscount']
                add(group,metric,'FactOrderItem',filters,a/n if n else None,'ratio',numerator=a,denominator=n)
            else:add(group,metric,'FactOrderItem',filters,values[metric],'money' if metric in ['SalesBeforeDiscount','DiscountAmount','SalesAfterDiscount','ProfitAmount'] else 'count')
        cases.append({'group':group,'grain':'item','filters':filters})
    def delivery_controls(group,filters,metrics=None):
        z=select(orders,filters);eligible=z['Delivery Status'].ne('Shipping canceled');late=eligible&z['Late_delivery_risk'].eq('1')
        counts={'OrderCount':len(z),'CanceledOrderCount':int((~eligible).sum()),'EligibleOrderCount':int(eligible.sum()),
                'LateOrderCount':int(late.sum()),'EligibleActualShippingDays':int(z.loc[eligible,'Days for shipping (real)'].sum())}
        for metric in metrics or ['OrderCount','CanceledOrderCount','EligibleOrderCount','LateOrderCount','LateDeliveryRate','AverageActualShippingDays']:
            if metric in counts:add(group,metric,'FactOrderDelivery',filters,counts[metric])
            else:
                a,n={'LateDeliveryRate':(counts['LateOrderCount'],counts['EligibleOrderCount']),
                     'AverageActualShippingDays':(counts['EligibleActualShippingDays'],counts['EligibleOrderCount']),
                     'ShippingCancellationRate':(counts['CanceledOrderCount'],counts['OrderCount'])}[metric]
                add(group,metric,'FactOrderDelivery',filters,Decimal(a)/Decimal(n) if n else None,'ratio',numerator=a,denominator=n)
        cases.append({'group':group,'grain':'order','filters':filters})
    item_controls('SV-01',{})
    delivery_controls('SV-01',{},['OrderCount'])
    main={'exclude_shipping_canceled':True}
    item_controls('SV-02',main,['SalesBeforeDiscount','DiscountAmount','SalesAfterDiscount','ProfitAmount','DistinctOrderId','AOV'])
    # Same concrete month against the two date roles; do not assume equal results.
    for role in ['order date (DateOrders)','shipping date (DateOrders)']:
        f={**main,'date_role':role,'date_month':'2017-01'}
        item_controls('SV-03',f,['SalesAfterDiscount','ProfitAmount','DistinctOrderId'])
        delivery_controls('SV-03',{'date_role':role,'date_month':'2017-01'},['OrderCount','EligibleOrderCount','LateOrderCount','LateDeliveryRate'])
    product='403' if '403' in set(d['Product Card Id']) else min(d['Product Card Id'],key=int)
    item_controls('SV-04',{**main,'Product Card Id':product},['SalesAfterDiscount','ProfitAmount','Quantity','DistinctOrderId','AOV'])
    add('SV-04','DeliveryMeasuresUnderProduct','No Product relationship on FactOrderDelivery',{'Product Card Id':product},None,'behavior',
        notes='Verify documented suppression/unsupported behavior. An unfiltered delivery total must not masquerade as product-filtered. No numeric expected value is invented.')
    paths=orders.loc[orders['Order Country'].eq('Estados Unidos'),LOC[:3]].drop_duplicates().sort_values(LOC[:3])
    assert len(paths)>1,'Expected duplicate-country hierarchy example is absent.'
    for vals in paths.itertuples(index=False,name=None):
        delivery_controls('SV-05',dict(zip(LOC[:3],vals)),['OrderCount','EligibleOrderCount','LateOrderCount','LateDeliveryRate'])
    for mode in [*sorted(orders['Shipping Mode'].unique()),None]:
        delivery_controls('SV-06',{'Shipping Mode':mode} if mode else {})
    item_controls('SV-07',main,['ProfitMargin','AOV'])
    delivery_controls('SV-07',{},['LateDeliveryRate','AverageActualShippingDays','ShippingCancellationRate'])
    delivery_controls('SV-07',{'Delivery Status':'Shipping canceled'},['EligibleOrderCount','LateOrderCount','LateDeliveryRate','AverageActualShippingDays','ShippingCancellationRate'])
    # Grand totals independently agree with accepted first-run controls.
    for r in rows:
        if r['test_id'].startswith('SV-01') and r['measure'] in ['SalesBeforeDiscount','DiscountAmount','SalesAfterDiscount','ProfitAmount']:
            i=['SalesBeforeDiscount','DiscountAmount','SalesAfterDiscount','ProfitAmount'].index(r['measure'])+3
            assert Decimal(r['reference_result'])==approved['financial_full'][i]
    # No source order IDs are exported, only aggregate comparisons and exact filters.
    result={'generated_utc':datetime.now(timezone.utc).isoformat(),'revision':REV,'csv_sha256':source_digest,
            'tests':rows,'reference_cases':cases,'notes':'Prepared independent CSV results; no SSAS query executed.'}
    (OUT/'reference_tests.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf-8')
    cols=['test_id','measure','dimension_grain','filter_context','reference_result','ssas_result','difference',
          'conclusion','reference_evidence','cube_evidence','precision_tolerance','notes','context_sha256']
    with (OUT/'reference_tests.csv').open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=cols,extrasaction='ignore');writer.writeheader();writer.writerows(rows)
    sql=['-- Independent C3 reference queries. Connect explicitly to DataCoDW. SELECT/CTE only.',
         '-- Prepared, not executed against SQL Server in this environment. Exact filter contexts match reference_tests.json.',
         '-- Check order-attribute consistency before using the order-grain DISTINCT controls.',
         "SELECT DB_NAME() AS DatabaseName, SYSUTCDATETIME() AS ObservedUTC;"]
    def literal(v):return "N'"+str(v).replace("'","''")+"'"
    seen=set()
    for case in cases:
        if canonical(case) in seen:continue
        seen.add(canonical(case));f=case['filters'];where=[]
        for k,v in f.items():
            if k=='date_role':continue
            if k=='exclude_shipping_canceled':
                if v:where.append("s.[Delivery Status]<>N'Shipping canceled'")
            elif k in ['date_month','date_year']:
                size=7 if k=='date_month' else 4
                where.append(f'LEFT(CONVERT(VARCHAR(19),s.[{f["date_role"]}],120),{size})={literal(v)}')
            else:where.append(f's.[{k}]={literal(v)}')
        pred=' WHERE '+' AND '.join(where) if where else ''
        sql.append('\n-- '+case['group']+' '+canonical(f))
        if case['grain']=='item':
            sql.append("SELECT N'"+case['group']+"' AS TestGroup, COUNT_BIG(*) AS LineCount, COUNT(DISTINCT s.[Order Id]) AS DistinctOrderId, SUM(CAST(s.[Order Item Quantity] AS BIGINT)) AS Quantity, SUM(s.[Sales]) AS SalesBeforeDiscount, SUM(s.[Order Item Discount]) AS DiscountAmount, SUM(s.[Order Item Total]) AS SalesAfterDiscount, SUM(s.[Order Profit Per Order]) AS ProfitAmount FROM dbo.StgDataCo AS s"+pred+';')
        else:
            cols_sql=', '.join('['+x+']' for x in ['Order Id',*ORDER])
            sql.append(';WITH Orders AS (SELECT DISTINCT '+cols_sql+' FROM dbo.StgDataCo)\n'+
              "SELECT N'"+case['group']+"' AS TestGroup, COUNT_BIG(*) AS OrderCount, SUM(CAST(CASE WHEN s.[Delivery Status]=N'Shipping canceled' THEN 1 ELSE 0 END AS BIGINT)) AS CanceledOrderCount, SUM(CAST(CASE WHEN s.[Delivery Status]<>N'Shipping canceled' THEN 1 ELSE 0 END AS BIGINT)) AS EligibleOrderCount, SUM(CAST(CASE WHEN s.[Delivery Status]<>N'Shipping canceled' AND s.[Late_delivery_risk]=1 THEN 1 ELSE 0 END AS BIGINT)) AS LateOrderCount, SUM(CAST(CASE WHEN s.[Delivery Status]<>N'Shipping canceled' THEN s.[Days for shipping (real)] ELSE 0 END AS BIGINT)) AS EligibleActualShippingDays FROM Orders AS s"+pred+';')
    sql.append('-- Calculate ratios from these returned numerators/denominators with Decimal; zero denominator is undefined.')
    (ROOT/'sql/13_Chau_SSAS_Reference_ReadOnly.sql').write_text('\n'.join(sql)+'\n',encoding='utf-8')
    print(json.dumps({'reference_tests':len(rows),'groups':sorted(group_seq),'hierarchy_checks':len(hierarchy),
         'accepted_first_run_checks_reverified':len(checks),'ssas_executed':0},indent=2))


def verify_cleaning():
    """Reproduce C1's affected-cell/row counts without exporting personal examples."""
    text=['Category Name','Customer Street','Department Name','Order Region','Product Image','Product Name']
    keys=['Order Item Id','Order Id','Customer Id','Product Card Id']
    dates=['order date (DateOrders)','shipping date (DateOrders)']
    columns=text+keys+dates+MONEY+['Order Item Quantity']
    raw=pd.read_csv(ROOT/'data/raw/DataCoSupplyChainDataset.csv',encoding='cp1252',dtype=str,usecols=columns)
    clean=pd.read_csv(ROOT/'data/processed/DataCoSupplyChainDataset_clean.csv',encoding='utf-8-sig',dtype=str,usecols=columns)
    union=pd.Series(False,index=raw.index);counts={}
    for col in text:
        changed=raw[col].notna() & raw[col].ne(raw[col].str.strip())
        counts[col]=int(changed.sum());union|=changed
        assert raw[col].str.strip().equals(clean[col]),col
    result={'text_trim_cells':sum(counts.values()),'text_trim_unique_rows':int(union.sum()),'by_column':counts,
            'rows_raw':len(raw),'rows_clean':len(clean),'identifiers':{},'money':{},'dates':{}}
    for col in keys:
        assert raw[col].equals(clean[col])
        result['identifiers'][col]={'raw_distinct':int(raw[col].nunique()),'clean_distinct':int(clean[col].nunique())}
    for col in MONEY:
        a=sum(map(Decimal,raw[col]),Decimal(0));b=sum(map(Decimal,clean[col]),Decimal(0));assert a==b
        result['money'][col]={'raw':format(a,'.9f'),'clean':format(b,'.9f'),'difference':format(b-a,'.9f')}
    for col in dates:
        a=pd.to_datetime(raw[col],format='%m/%d/%Y %H:%M',errors='coerce')
        b=pd.to_datetime(clean[col],format='%Y-%m-%d %H:%M:%S',errors='coerce');assert a.equals(b)
        result['dates'][col]={'parse_failures':int(a.isna().sum()),'raw_clean_mismatch':int(a.ne(b).sum()),'rows_parsed':int(a.notna().sum())}
    a=sum(map(int,raw['Order Item Quantity']));b=sum(map(int,clean['Order Item Quantity']));assert a==b
    result['quantity']={'raw':a,'clean':b,'difference':b-a};result['no_personal_source_examples_exported']=True
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/'c1_cleaning_evidence.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps({'trimmed_cells':result['text_trim_cells'],'distinct_rows_with_trimming':result['text_trim_unique_rows'],
                      'exact_money_raw_clean_matches':4,'quantity_and_identifier_checks':'passed'},indent=2))


if __name__=='__main__':
    import sys
    verify_cleaning() if '--c1' in sys.argv else prepare()
