"""Synchronize the validation workbook from the official contract and references.

Run after chau_validate.py and chau_ssas_reference.py. --output creates a review
copy; --base-revision HEAD reconstructs from a tracked workbook without checkout.
This script never opens or modifies excel/DataCo_OLAP_Analysis.xlsx.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess
from dataco_contract import ROOT, contract
from validation_evidence import evaluate
from xlsx_parts import Book


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,default=ROOT/'reports/DataCo_Analysis_Validation.xlsx')
    parser.add_argument('--base-revision')
    args=parser.parse_args()
    if args.output.name=='DataCo_OLAP_Analysis.xlsx':parser.error('The OLAP workbook is protected.')
    base=subprocess.check_output(['git','show',args.base_revision+':reports/DataCo_Analysis_Validation.xlsx'],cwd=ROOT) if args.base_revision else (ROOT/'reports/DataCo_Analysis_Validation.xlsx').read_bytes()
    b=Book(base); before=dict(b.parts)
    assert set(b.sheets)=={'Q01-Q10','Staging Validation','SSAS Validation'}
    fields=['id','question','objective','grain','dimensions','source_measures','calculation',
            'filters','result','visualization','acceptance','decisions','planning_pages']
    updates={'A1':'DATACO | OFFICIAL NATURAL KEYS BUSINESS SPECIFICATION',
             'A2':contract()['revision']+'; matching measures, filters and analytical scope across all tools.',
             'M4':'Report section',
             'A17':'Source: clean CSV, 180519 rows and 53 columns. Current offline expectations: reports/naturalkeys_validation/.',
             'A18':'Sales Before Discount = Sales; Discount Amount = Order Item Discount; Sales After Discount = Order Item Total. Preserve all source values.',
             'A19':'Profit Amount = Order Profit Per Order. Retain negative/zero amounts and cancellations in storage. Source monetary units are not assumed to be USD.',
             'A20':'OrderDelivery is a DSV Named Query, not a physical fact or SQL view. Its shipping measures have no Product relationship.',
             'A21':'Ratios use aggregated numerators and denominators; zero denominators return empty. Money references retain nine fractional places.',
             'A22':'Q01-Q05 exclude Shipping canceled; Q06-Q10 use order-level eligibility measures without a global cancellation filter.',
             'A23':'Staging Validation is historical DataCoDW evidence. SSAS Validation records Natural Keys evidence with explicit precision and scope limitations.'}
    for rn,q in enumerate(contract()['questions'],5):
        for cn,field in enumerate(fields):updates[f'{chr(65+cn)}{rn}']=q[field]
    b.patch('Q01-Q10',updates)
    historic=b.cells('Staging Validation')
    b.patch('Staging Validation',{
        'A1':'LEGACY DATACODW | RETAINED STAGING / TWO-FACT ACCEPTANCE',
        'A2':'Historical first-run SQL and operator-confirmed repeat from the earlier DataCoDW implementation. Not Natural Keys runtime evidence. Original observations remain unchanged.'})
    references=json.loads((ROOT/'reports/ssas_validation/reference_tests.json').read_text())
    observations=json.loads((ROOT/'reports/ssas_validation/saved_observations.json').read_text())
    lookup={r['test_id']:r for r in observations['observations']}
    assert len(lookup)==len(observations['observations'])
    assert not set(lookup)-{r['test_id'] for r in references['tests']}
    results=[evaluate(r,lookup.get(r['test_id'])) for r in references['tests']]
    old=b.cells('SSAS Validation'); updates={
        'A1':'DATACO | NATURAL KEYS SSAS VALIDATION',
        'A2':'Independent CSV expectations; exact saved counts, rounded saved displays, and unverified contexts are distinguished. No new runtime execution.'}
    for rn,(ref,result) in enumerate(zip(references['tests'],results),5):
        # A future exact runtime observation cannot silently be replaced by an image.
        existing=old.get(f'F{rn}'); evidence=old.get(f'J{rn}')
        if existing is not None and evidence and not str(evidence).startswith('docs/images/'):
            raise ValueError('Existing non-image observation requires explicit review before refresh: '+ref['test_id'])
        v=ref['reference_result']
        if ref['reference_kind']=='count' and v is not None:v=int(v)
        vals=[ref['test_id'],ref['measure'],ref['dimension_grain'],ref['filter_context'],v,
              result['ssas_result'],result['difference'],result['conclusion'],ref['reference_evidence'],
              result['cube_evidence'],ref['precision_tolerance'],result['notes']]
        for cn,value in enumerate(vals):updates[f'{chr(65+cn)}{rn}']=value
    b.patch('SSAS Validation',updates)
    changed={b.sheets[n] for n in ['Q01-Q10','Staging Validation','SSAS Validation']}
    assert all(b.parts[n]==v for n,v in before.items() if n not in changed)
    assert {k:v for k,v in b.cells('Staging Validation').items() if k not in ['A1','A2']} == {k:v for k,v in historic.items() if k not in ['A1','A2']}
    b.write(args.output)
    stats=dict(Counter(r['conclusion'] for r in results))
    summary={'rules_revision':contract()['revision'],'basis':'Offline references and reviewed saved screenshots; no new runtime.',
        'status_counts':stats,'groups':{g:dict(Counter(r['conclusion'] for r in results if r['test_id'].startswith(g))) for g in [f'SV-0{i}' for i in range(1,8)]},
        'comparisons':results}
    # Review-copy regeneration leaves the checked-in manifests alone.
    if args.output.resolve()==(ROOT/'reports/DataCo_Analysis_Validation.xlsx').resolve():
        out=ROOT/'reports/ssas_validation'
        (out/'saved_comparisons.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
        preservation={'scope':'Natural Keys validation workbook synchronization',
            'allowed_updated_parts':sorted(changed),'staging_observations_preserved':True,
            'preserved_input_parts_sha256':{n:hashlib.sha256(v).hexdigest() for n,v in before.items() if n not in changed},
            'retained_staging_values_sha256':hashlib.sha256(json.dumps({k:v for k,v in historic.items() if k not in ['A1','A2']},sort_keys=True,ensure_ascii=False).encode()).hexdigest(),
            'original_part_set':sorted(before),'status_counts':stats}
        (out/'workbook_preservation.json').write_text(json.dumps(preservation,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'output':str(args.output),'status_counts':stats},indent=2))


if __name__=='__main__':main()
