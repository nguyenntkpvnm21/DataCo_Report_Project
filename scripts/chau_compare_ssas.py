"""Compare explicitly executed cube observations with prepared C3 references.

Usage: python scripts/chau_compare_ssas.py --observations /path/to/observations.json
The observation JSON must identify real query evidence, execution time, endpoint
alias, catalog, cube, data type and exact reference-context hash. This script never
invents cube values or overwrites workbook cells; review its exported comparison
before any approved workbook import.
"""
import argparse
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'reports/ssas_validation'


def compare(reference, observation):
    result={'test_id':reference['test_id'],'reference_result':reference['reference_result'],
            'ssas_result':None,'difference':None,'conclusion':'Blocked','notes':'No executed cube observation.'}
    if observation is None:return result
    for field in ['test_id','context_sha256','observed_utc','server_alias','catalog','cube','query_evidence','result_evidence','cube_data_type']:
        if not observation.get(field):raise ValueError('Missing execution provenance: '+field)
    if observation['context_sha256']!=reference['context_sha256']:raise ValueError('Filter/grain/reference context mismatch for '+reference['test_id'])
    if observation.get('executed') is not True or 'value' not in observation:raise ValueError('An explicitly executed value, including an observed null, is required.')
    value=observation['value'];expected=reference['reference_result'];kind=reference['reference_kind']
    result['ssas_result']=value;result['notes']=observation['result_evidence']
    if kind=='behavior':
        result.update(conclusion='NEEDS REVIEW',notes='Product/unrelated-measure behavior needs documented manual evidence; no numeric comparison applies.')
        return result
    if expected is None:
        result.update(conclusion='PASS' if value is None else 'FAIL',notes='Executed zero-denominator result must be blank/undefined.')
        return result
    if value is None:result.update(conclusion='FAIL',notes='Executed blank differs from defined reference.');return result
    a=Decimal(str(value));b=Decimal(str(expected))
    if not a.is_finite():raise ValueError('Non-finite cube result.')
    difference=a-b;result['difference']=format(difference,'f')
    if kind=='money' and observation['cube_data_type'] not in ['System.Decimal','Decimal','decimal']:
        policy=observation.get('approved_tolerance_policy')
        if not policy or not policy.get('team_approval_evidence') or 'absolute_tolerance' not in policy:
            result.update(conclusion='NEEDS REVIEW',notes='Different monetary representation requires a justified team-approved tolerance; exact source was not rounded.')
            return result
        tolerance=Decimal(str(policy['absolute_tolerance']))
        if tolerance<0:raise ValueError('Negative monetary tolerance.')
    else:tolerance=Decimal('1e-12') if kind=='ratio' else Decimal(0)
    result['conclusion']='PASS' if abs(difference)<=tolerance else 'FAIL'
    return result


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--observations',type=Path,required=True);args=parser.parse_args()
    data=json.loads((OUT/'reference_tests.json').read_text());observed=json.loads(args.observations.read_text(encoding='utf-8-sig'))
    rows=observed.get('observations',[])
    ids=[x['test_id'] for x in rows]
    if len(ids)!=len(set(ids)):raise ValueError('Duplicate cube observation test IDs.')
    lookup={x['test_id']:x for x in rows};known={r['test_id'] for r in data['tests']}
    if set(lookup)-known:raise ValueError('Unknown test IDs in cube observations.')
    result=[compare(r,lookup.get(r['test_id'])) for r in data['tests']]
    # Evidence is linked and must exist; empty strings are not execution evidence.
    for row in rows:
        for field in ['query_evidence','result_evidence']:
            p=Path(row[field]);p=p if p.is_absolute() else ROOT/p
            if not p.is_file():raise FileNotFoundError('Actual evidence file missing: '+str(p))
    (OUT/'cube_comparisons.json').write_text(json.dumps({'source':str(args.observations),'comparisons':result},indent=2),encoding='utf-8')
    print(json.dumps({s:sum(r['conclusion']==s for r in result) for s in ['PASS','FAIL','Blocked','NEEDS REVIEW']},indent=2))


if __name__=='__main__':main()
