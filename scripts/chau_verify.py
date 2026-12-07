"""Verify retained first-run controls, workbook preservation and acceptance scope."""
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile
from decimal import Decimal
import pandas as pd
from openpyxl import load_workbook
from chau_validate import shipping

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'reports/validation'
summary=json.loads((OUT/'ssis_acceptance/acceptance_summary.json').read_text())
assert summary['passed'] and summary['data_checks_passed']
assert summary['latest_capture']=='after_run1'
assert summary['second_run_data_verified'] is False
assert summary['acceptance_criteria']['second_run_artifacts_required'] is False
assert summary['execution_status']['repeat_run']['basis']=='operator_confirmation'
assert summary['successful_master_runs']==2
assert not list((OUT/'ssis_acceptance').glob('*run2*'))
assert all(c['passed'] for c in summary['checks'])
source=ROOT/'data/processed/DataCoSupplyChainDataset_clean.csv'
assert hashlib.sha256(source.read_bytes()).hexdigest()==summary['csv_sha256']
manifest=json.loads((OUT/'workbook_structure_sha256.json').read_text(encoding='utf-8'))
with ZipFile(ROOT/'reports/DataCo_Analysis_Validation.xlsx') as b:
    assert set(b.namelist())==set(manifest['unchanged_parts'])|{'xl/worksheets/sheet1.xml','xl/worksheets/sheet2.xml'}
    assert all(hashlib.sha256(b.read(p)).hexdigest()==sha for p,sha in manifest['unchanged_parts'].items())
w=load_workbook(ROOT/'reports/DataCo_Analysis_Validation.xlsx',read_only=True)
assert w.sheetnames==['Q01-Q10','Staging Validation']
sheet=w['Staging Validation'];questions=w['Q01-Q10']
assert all(sheet[f'E{r}'].value is not None and sheet[f'G{r}'].value=='PASS (run 1 SQL)' for r in range(5,25))
assert sheet['G106'].value=='ACCEPTED (operator confirmation)'
assert 'not independently verified' in sheet['H106'].value
assert all('DECIDED' in questions[c].value for c in ['L6','L7','L8'])
assert not any(c.data_type=='e' for sh in w for row in sh for c in row)
for col in ['D','E','F']:
    for row in [8,9,10,11]:
        assert isinstance(sheet[f'{col}{row}'].value,str)
        Decimal(sheet[f'{col}{row}'].value)
w.close()
sample=pd.DataFrame({'Delivery Status':['Shipping canceled','Late delivery','Shipping on time'],
    'Late_delivery_risk':['1','1','0'],'Days for shipping (real)':[999,4,2],
    'Days for shipment (scheduled)':[1,2,2]})
assert shipping(sample)[:4]==[3,1,2,1]
assert shipping(sample)[6]==6
assert shipping(sample.iloc[:0])[4:6]==[None,None]
result={'first_run_data_checks_passed':True,'unrelated_workbook_parts_preserved':True,
        'q02_q03_q04_specification_applied':True,'repeat_execution_accepted_from_operator_confirmation':True,
        'second_run_data_verified':False,'acceptance_passed':True,
        'cancellation_and_zero_denominator_boundaries_passed':True}
(OUT/'final_checks.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print(json.dumps(result,indent=2))
