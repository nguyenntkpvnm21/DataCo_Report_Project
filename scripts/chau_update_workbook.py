"""Refresh reconciliation cells while preserving Task 1 and the original XLSX package.

Artifact Tool authors changed values in a temporary workbook. Only those authored
cell values are copied into the original staging worksheet XML. Existing styles,
comments, relationships, Q01-Q10 XML and all other package parts are preserved.
No openpyxl writing, raw data mutation, SQL execution or Git mutation is performed.
"""
from __future__ import annotations
import copy
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as E
from zipfile import ZipFile, ZIP_DEFLATED
from decimal import Decimal

ROOT = Path(__file__).resolve().parents[1]
NS = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'
TAG = lambda name: '{'+NS+'}'+name
E.register_namespace('', NS)


def payload(b):
    cells = {
        'A1': 'DATACO | STAGING VALIDATION - RECORDED SQL RECONCILIATION',
        'A2': 'CSV recomputed locally. SQL values are recorded repository evidence, not a fresh SQL execution. Blank SQL means pending.',
    }
    vals = b['financial_full'] + b['financial_main_sales'] + b['shipping']['Total'][:6]
    money_rows = {8,9,10,11,15,16,17,18}
    for row, v in enumerate(vals, 5):
        cells[f'D{row}'] = format(Decimal(str(v)), '.9f') if row in money_rows else float(v) if row in [23,24] else int(v)
        cells[f'E{row}'] = None
        cells[f'F{row}'] = None
        cells[f'G{row}'] = 'PENDING SQL'
    # Staging screenshot directly shows these counts and four exact sums.
    stage_metrics={5:'Rows',6:'Distinct order item IDs',7:'Distinct order IDs',
                   8:'Sales before discount',9:'Discount amount',10:'Sales after discount',11:'Recorded profit'}
    for row,metric in stage_metrics.items():
        observation=next(r for r in b['comparisons'] if r['scope']=='Staging full dataset' and r['metric']==metric)
        assert observation['sql'] is not None and observation['status']=='PASS (recorded)'
        cells[f'E{row}'] = format(Decimal(str(observation['sql'])),'.9f') if row in money_rows else int(Decimal(str(observation['sql'])))
        cells[f'F{row}'] = format(Decimal(str(observation['difference'])),'.9f') if row in money_rows else int(Decimal(str(observation['difference'])))
        cells[f'G{row}'] = 'PASS (recorded)'
        cells[f'H{row}'] = 'Recorded: SSIS_Staging_Validation.png; SSIS_Validation_Results.md. CSV independently matches.'
    for row,metric in [(19,'Rows'),(20,'Shipping-canceled orders'),(21,'Eligible orders'),(22,'Late orders')]:
        observation=next(r for r in b['comparisons'] if r['scope']=='FactOrderDelivery all orders' and r['metric']==metric)
        assert observation['sql'] is not None and observation['status']=='PASS (recorded)'
        cells[f'E{row}'] = int(Decimal(str(observation['sql'])))
        cells[f'F{row}'] = int(Decimal(str(observation['difference'])))
        cells[f'G{row}'] = 'PASS (recorded)'
        cells[f'H{row}'] = 'Recorded: SSIS_Facts_Validation.png; SSIS_Validation_Results.md.'
    cells['E23'] = .5731
    cells['F23'] = format(Decimal('.5731') - Decimal(b['shipping']['Total'][4]), 'f')
    cells['G23'] = 'PASS (display rounding)'
    cells['H23'] = 'Recorded SQL 57.31% rounded to two percentage decimals. Counts 36048/62897 match exactly. Difference is rounding.'
    cells['H24'] = 'No directly observed SQL average. Recorded numerator 220235 and denominator 62897 imply 3.501518355406458 days.'
    for row, mode in enumerate(['First Class','Same Day','Second Class','Standard Class','Total'],28):
        for col, v in zip('BCDEFG', b['shipping'][mode][:6]):
            cells[f'{col}{row}'] = float(v) if col in 'FG' else int(v)
        cells[f'H{row}'] = 'CSV independently verified. SQL per-mode output pending.'
    headers = ['Scope','Metric','Evidence basis','Actual CSV','Actual SQL','Difference (SQL - CSV)','Status','Evidence / limitation']
    for col, text in zip('ABCDEFGH', headers):cells[f'{col}35'] = text
    row=36
    for r in b['comparisons']:
        money = r['metric'] in ['Sales before discount','Discount amount','Sales after discount','Recorded profit']
        def val(x):
            return None if x is None else format(Decimal(str(x)),'.9f') if money else int(Decimal(str(x)))
        for col,v in zip('ABCDEFGH',[r['scope'],r['metric'],'Recorded SQL' if r['sql'] is not None else 'Awaiting SQL',
                          val(r['csv']),val(r['sql']),val(r['difference']),r['status'],
                          (r['evidence'] + '. '+r['note']).strip('. ')]):cells[f'{col}{row}']=v
        row+=1
    # Per-mode SQL results and full runtime integrity checks are explicitly pending.
    for mode,values in b['shipping'].items():
        for metric,index in [('Total Orders',0),('Canceled Orders',1),('Eligible Orders',2),('Late Orders',3),('Eligible Actual Shipping Days',6)]:
            for col,v in zip('ABCDEFGH',[f'Shipping: {mode}',metric,'Awaiting SQL',int(values[index]),None,None,'PENDING',
                  'Run sql/10_Chau_Validation_ReadOnly.sql sections 4-5.']):cells[f'{col}{row}']=v
            row+=1
    for metric in ['All 17 FK roles orphan checks','Dimension business-key uniqueness (live)',
                   'Deployed types and constraint trust','Source/fact missing or additional IDs',
                   'Independently timestamped ETL rerun']:
        for col,v in zip('ABCDEFGH',['Runtime integrity',metric,'Awaiting execution',None,None,None,'PENDING',
                 'Repository DDL and recorded aggregates alone do not prove this live result.']):cells[f'{col}{row}']=v
        row+=1
    # Add the missing filtered quantity without inventing SQL output.
    for col,v in zip('ABCDEFGH',['Main Sales Scope','Quantity','Awaiting SQL',b['quantity_main_sales'],None,None,'PENDING',
                   'Exclude Delivery Status = Shipping canceled in both systems.']):cells[f'{col}{row}']=v
    return {'cells':cells,'lastRow':row}


def patch_package(original, authored, plan, output):
    with ZipFile(original) as src, ZipFile(authored) as new:
        target='xl/worksheets/sheet2.xml'
        old=E.fromstring(src.read(target)); authored_root=E.fromstring(new.read(target))
        strings=[]
        if 'xl/sharedStrings.xml' in new.namelist():
            strings=[''.join(x.itertext()) for x in E.fromstring(new.read('xl/sharedStrings.xml')).findall(TAG('si'))]
        authored_cells={c.attrib['r']:c for c in authored_root.iter(TAG('c'))}
        data=old.find(TAG('sheetData'));rows={int(r.attrib['r']):r for r in data}
        styles={c.attrib['r']:c.attrib.get('s') for c in old.iter(TAG('c'))}
        for address,value in plan['cells'].items():
            rn=int(''.join(filter(str.isdigit,address)));col=''.join(filter(str.isalpha,address))
            if rn not in rows:
                rr=E.SubElement(data,TAG('row'),{'r':str(rn),'ht':'45','customHeight':'1'});rows[rn]=rr
            rr=rows[rn]; existing=next((c for c in rr if c.attrib.get('r')==address),None)
            if existing is not None:rr.remove(existing)
            nc=E.Element(TAG('c'),{'r':address})
            style=styles.get(address,styles.get(f'{col}4' if rn==35 else f'{col}5'))
            if style is not None:nc.set('s',style)
            ac=authored_cells.get(address)
            if value is not None:
                if ac is None:raise AssertionError(f'Artifact export lost {address}')
                if ac.attrib.get('t')=='s':
                    text=strings[int(ac.find(TAG('v')).text)]
                    nc.set('t','inlineStr');E.SubElement(E.SubElement(nc,TAG('is')),TAG('t')).text=text
                else:
                    if 't' in ac.attrib:nc.set('t',ac.attrib['t'])
                    for child in ac:
                        if child.tag in [TAG('v'),TAG('f'),TAG('is')]:nc.append(copy.deepcopy(child))
            rr.append(nc)
        for rr in data:
            rr[:]=sorted(rr,key=lambda c:sum((ord(x)-64)*26**i for i,x in enumerate(reversed(''.join(filter(str.isalpha,c.attrib['r']))))))
        data[:]=sorted(data,key=lambda r:int(r.attrib['r']))
        old.find(TAG('dimension')).set('ref',f'A1:H{plan["lastRow"]}')
        with ZipFile(output,'w',ZIP_DEFLATED) as dest:
            for entry in src.infolist():dest.writestr(entry,E.tostring(old,encoding='utf-8',xml_declaration=True) if entry.filename==target else src.read(entry.filename))
    with ZipFile(original) as a,ZipFile(output) as b:
        assert a.namelist()==b.namelist(), 'Unrelated XLSX package parts changed.'
        for name in a.namelist():
            if name!=target:assert a.read(name)==b.read(name), f'Unrelated XLSX part changed: {name}'


def main():
    b=json.loads((ROOT/'reports/validation/baseline.json').read_text())
    plan=payload(b)
    target=ROOT/'reports/DataCo_Analysis_Validation.xlsx'
    scratch=Path(tempfile.gettempdir())/'bi_chau_validation';scratch.mkdir(exist_ok=True)
    backup=scratch/'DataCo_Analysis_Validation.xlsx.original'
    if not backup.exists():shutil.copy2(target,backup)
    runtime=Path(os.environ.get('ARTIFACT_NODE_MODULES',str(Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules')))
    junction=scratch/'node_modules'
    if not junction.exists():
        subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{junction}' -Target '{runtime}' | Out-Null"],check=True)
    script=scratch/'chau_workbook.mjs';shutil.copy2(ROOT/'scripts/chau_workbook.mjs',script)
    payload_path=scratch/'workbook_updates.json';payload_path.write_text(json.dumps(plan),encoding='utf-8')
    authored=scratch/'artifact_authored.xlsx'
    subprocess.run(['node',str(script),str(target),str(payload_path),str(authored),str(scratch)],check=True)
    patched=scratch/'patched.xlsx';patch_package(target,authored,plan,patched)
    from openpyxl import load_workbook
    before=load_workbook(target);after=load_workbook(patched)
    assert before.sheetnames==after.sheetnames==['Q01-Q10','Staging Validation']
    assert list(before['Q01-Q10'].values)==list(after['Q01-Q10'].values)
    for cell,value in plan['cells'].items():
        actual=after['Staging Validation'][cell].value
        if isinstance(value,float):assert abs(actual-value)<1e-14,(cell,actual,value)
        else:assert actual==value,(cell,actual,value)
    before.close();after.close();shutil.copy2(patched,target)
    result={'changed_cells':len(plan['cells']),'last_row':plan['lastRow'],
            'q01_q10_xml_byte_identical':True,'all_unrelated_package_parts_byte_identical':True,
            'exact_money_strings_verified':True,'two_sheets_preserved':True}
    (ROOT/'reports/validation/workbook_verification.json').write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
