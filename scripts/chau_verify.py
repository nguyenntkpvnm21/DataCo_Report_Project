"""Verify preserved source, saved artifacts and important reconciliation boundaries."""
import hashlib
import json
import re
import tempfile
from pathlib import Path
from decimal import Decimal
from zipfile import ZipFile
import xml.etree.ElementTree as E
import pandas as pd
from openpyxl import load_workbook
from chau_validate import shipping

ROOT=Path(__file__).resolve().parents[1]
scratch=Path(tempfile.gettempdir())/'bi_chau_validation'
results=[]
def check(name,passed):
    results.append({'check':name,'passed':bool(passed)})
    if not passed:raise AssertionError(name)

protected=json.loads((scratch/'protected_original.json').read_text())
check('Nguyen source, raw/clean CSVs and local decomposition unchanged',all(
    hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==sha for path,sha in protected.items()))
with ZipFile(scratch/'DataCo_Analysis_Validation.xlsx.original') as a,ZipFile(ROOT/'reports/DataCo_Analysis_Validation.xlsx') as b:
    check('Q01-Q10 XML byte-identical to original',a.read('xl/worksheets/sheet1.xml')==b.read('xl/worksheets/sheet1.xml'))
    check('All unrelated workbook parts preserved',a.namelist()==b.namelist() and all(
        a.read(p)==b.read(p) for p in a.namelist() if p!='xl/worksheets/sheet2.xml'))
w=load_workbook(ROOT/'reports/DataCo_Analysis_Validation.xlsx')
s=w['Staging Validation']
check('Two original sheets preserved',w.sheetnames==['Q01-Q10','Staging Validation'])
check('Missing main-sales SQL and differences are blank',all(s[f'{col}{r}'].value is None for col in 'EF' for r in range(12,19)))
check('Unobserved SQL average remains blank',s['E24'].value is None and s['F24'].value is None)
check('SQL display rounding is visible and qualified',s['G23'].value=='PASS (display rounding)' and Decimal(s['F23'].value)!=0)
check('Exact monetary strings retain nine fractional places',all(
    isinstance(s[f'{col}{r}'].value,str) and re.fullmatch(r'-?\d+\.\d{9}',s[f'{col}{r}'].value)
    for col in ['D','E','F'] for r in [8,9,10,11]))
check('No workbook formula error values',not any(c.data_type=='e' for sh in w for row in sh for c in row))
w.close()
b=json.loads((ROOT/'reports/validation/baseline.json').read_text())
check('All source/baseline checks passed',all(c['passed'] for c in b['checks']))
check('All observed SQL comparisons agree',all(c['status'] in ['PASS (recorded)','PENDING'] for c in b['comparisons']))
check('Eight dimensions independently reconciled',len([c for c in b['comparisons'] if c['scope']=='Dimensions' and c['status']=='PASS (recorded)'])==8)
check('Stage/fact numeric output metadata retains 19,9',all(
    c.get('precision')=='19' and c.get('scale')=='9' for p in b['package_inventory'] for c in p['monetary_output_columns']))

# Boundary tests protect denominator policy, cancellation handling and weighted totals.
sample=pd.DataFrame({'Delivery Status':['Shipping canceled','Late delivery','Shipping on time'],
    'Late_delivery_risk':['1','1','0'],'Days for shipping (real)':[999,4,2],
    'Days for shipment (scheduled)':[1,2,2]})
v=shipping(sample)
check('Canceled risk flag excluded from late numerator and eligible days',v[:4]==[3,1,2,1] and v[6]==6 and v[5]==Decimal(3))
empty=shipping(sample.iloc[:0])
check('Zero eligible denominator remains undefined',empty[4] is None and empty[5] is None)
check('Zero late numerator over positive eligible count is valid zero',shipping(sample.iloc[2:])[4]==0)

def normalized(text):return re.sub(r'\s+',' ',text).strip().rstrip(';')
p=ROOT/'ssis/DataCo_SSIS/DataCo_SSIS'
root=E.parse(p/'Load_Facts.dtsx').getroot()
commands=[e.text or '' for e in root.iter('property') if e.attrib.get('name')=='SqlCommand']
for sql in ['07_Load_FactOrderItem_Source.sql','09_Load_FactOrderDelivery_Source.sql']:
    check('Package query matches '+sql,normalized((ROOT/'sql'/sql).read_text()) in [normalized(x) for x in commands])
q=(ROOT/'sql/10_Chau_Validation_ReadOnly.sql').read_text()
no_comments=re.sub(r'--[^\n]*','',q)
no_strings=re.sub(r"N?'(?:''|[^'])*'",'',no_comments)
check('Added SQL is SELECT/CTE only with no write statements',not re.search(
    r'\b(CREATE|DROP|TRUNCATE|ALTER|INSERT|UPDATE|DELETE|MERGE|EXEC|EXECUTE|GRANT|REVOKE|DENY|INTO)\b',no_strings,re.I))
n=json.loads((ROOT/'notebooks/DataCo_Analysis_Validation.ipynb').read_text())
check('Notebook has actual successful execution metadata',n['metadata']['chau_execution']['status']=='passed' and
      n['metadata']['chau_execution']['code_cells_executed']==len([c for c in n['cells'] if c['cell_type']=='code']) and
      all(c['execution_count'] and not any(o['output_type']=='error' for o in c['outputs']) for c in n['cells'] if c['cell_type']=='code'))
check('Source CSV hash retained after notebook and workbook reruns',hashlib.sha256((ROOT/'data/processed/DataCoSupplyChainDataset_clean.csv').read_bytes()).hexdigest()==b['csv_sha256'])
(ROOT/'reports/validation/final_checks.json').write_text(json.dumps(results,indent=2))
print(f'{len(results)} final preservation, evidence and boundary checks passed.')
