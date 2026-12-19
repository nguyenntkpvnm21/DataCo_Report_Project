"""Synthetic comparator boundary tests plus actual saved-artifact preservation checks.

Synthetic unit-test values are not cube execution evidence and are never imported
into the workbook. This test suite does not connect to SSAS or write source data.
"""
import copy
import hashlib
import json
from pathlib import Path
import re
import tempfile
import unittest
from zipfile import ZipFile
from xlsx_parts import Book
from validation_evidence import evaluate
from chau_compare_ssas import compare

ROOT=Path(__file__).resolve().parents[1]
TEMP=Path(tempfile.gettempdir())/'bi_chau_ssas_stage'


class ComparatorBoundaries(unittest.TestCase):
    def setUp(self):
        self.reference={'test_id':'SYNTHETIC-ONLY','reference_result':'1','reference_kind':'count','context_sha256':'synthetic-context'}
        self.observed={'test_id':'SYNTHETIC-ONLY','context_sha256':'synthetic-context','executed':True,
            'observed_utc':'synthetic unit test','server_alias':'synthetic','catalog':'synthetic','cube':'synthetic',
            'query_evidence':'synthetic','result_evidence':'synthetic','cube_data_type':'System.Int64','value':'1'}

    def test_missing_is_blocked_not_zero(self):
        self.assertEqual(compare(self.reference,None)['conclusion'],'Blocked')

    def test_exact_count(self):
        self.assertEqual(compare(self.reference,self.observed)['conclusion'],'PASS')
        self.observed['value']='2';self.assertEqual(compare(self.reference,self.observed)['conclusion'],'FAIL')

    def test_context_mismatch_rejected(self):
        self.observed['context_sha256']='wrong'
        with self.assertRaises(ValueError):compare(self.reference,self.observed)

    def test_execution_required(self):
        self.observed['executed']=False
        with self.assertRaises(ValueError):compare(self.reference,self.observed)

    def test_undefined_requires_observed_blank(self):
        self.reference.update(reference_result=None,reference_kind='ratio');self.observed['value']=None
        self.assertEqual(compare(self.reference,self.observed)['conclusion'],'PASS')
        self.observed['value']='0';self.assertEqual(compare(self.reference,self.observed)['conclusion'],'FAIL')

    def test_defined_zero_stays_valid(self):
        self.reference['reference_result']='0';self.observed['value']='0'
        self.assertEqual(compare(self.reference,self.observed)['conclusion'],'PASS')

    def test_money_exact_nine_places(self):
        self.reference.update(reference_kind='money',reference_result='1.123456789')
        self.observed.update(cube_data_type='System.Decimal',value='1.123456788')
        self.assertEqual(compare(self.reference,self.observed)['conclusion'],'FAIL')

    def test_money_double_requires_approval(self):
        self.reference.update(reference_kind='money',reference_result='1.123456789')
        self.observed.update(cube_data_type='System.Double',value='1.123456789')
        self.assertEqual(compare(self.reference,self.observed)['conclusion'],'NEEDS REVIEW')

    def test_ratio_tolerance(self):
        self.reference.update(reference_kind='ratio',reference_result='0.5')
        self.observed['value']='0.5000000000001';self.assertEqual(compare(self.reference,self.observed)['conclusion'],'PASS')
        self.observed['value']='0.50001';self.assertEqual(compare(self.reference,self.observed)['conclusion'],'FAIL')

    def test_behavior_needs_manual_review(self):
        self.reference.update(reference_kind='behavior',reference_result=None)
        self.assertEqual(compare(self.reference,self.observed)['conclusion'],'NEEDS REVIEW')


class SavedArtifactChecks(unittest.TestCase):
    def test_all_seven_groups_and_ninety_unique_ids(self):
        rows=json.loads((ROOT/'reports/ssas_validation/reference_tests.json').read_text())['tests']
        self.assertEqual(len(rows),90)
        self.assertEqual(len({r['test_id'] for r in rows}),90)
        self.assertEqual({r['test_id'][:5] for r in rows},{f'SV-0{i}' for i in range(1,8)})

    def test_existing_workbook_parts_preserved(self):
        evidence=json.loads((ROOT/'reports/ssas_validation/workbook_preservation.json').read_text())
        preserved=evidence['preserved_input_parts_sha256']
        self.assertIn('xl/styles.xml',preserved)
        with ZipFile(ROOT/'reports/DataCo_Analysis_Validation.xlsx') as workbook:
            self.assertEqual(set(workbook.namelist()),set(evidence['original_part_set']))
            for part,expected in preserved.items():
                self.assertEqual(hashlib.sha256(workbook.read(part)).hexdigest(),expected,part)

    def test_no_fake_cube_results(self):
        book=Book(ROOT/'reports/DataCo_Analysis_Validation.xlsx');sheet=book.cells('SSAS Validation')
        refs=json.loads((ROOT/'reports/ssas_validation/reference_tests.json').read_text())['tests']
        obs=json.loads((ROOT/'reports/ssas_validation/saved_observations.json').read_text())['observations']
        lookup={r['test_id']:r for r in obs}
        for row,ref in enumerate(refs,5):
            result=evaluate(ref,lookup.get(ref['test_id']))
            self.assertEqual(sheet[f'H{row}'],result['conclusion'])
            self.assertEqual(sheet.get(f'F{row}'),result['ssas_result'])
        self.assertEqual(sheet['E8'],'36784735.013379846')

    def test_rounded_money_is_partial_not_exact_pass(self):
        refs=json.loads((ROOT/'reports/ssas_validation/reference_tests.json').read_text())['tests']
        obs=json.loads((ROOT/'reports/ssas_validation/saved_observations.json').read_text())['observations']
        ref=next(r for r in refs if r['test_id']=='SV-01-04')
        observed=next(r for r in obs if r['test_id']==ref['test_id'])
        self.assertEqual(evaluate(ref,observed)['conclusion'],'PARTIAL (saved display)')
        self.assertNotEqual(evaluate(ref,observed)['difference'],'0')

    def test_saved_evidence_context_mismatch_is_rejected(self):
        refs=json.loads((ROOT/'reports/ssas_validation/reference_tests.json').read_text())['tests']
        obs=json.loads((ROOT/'reports/ssas_validation/saved_observations.json').read_text())['observations']
        item=copy.deepcopy(obs[0]);item['context_sha256']='wrong'
        with self.assertRaises(ValueError):evaluate(refs[0],item)

    def test_rebuild_from_tracked_base_preserves_contract(self):
        import subprocess,sys
        with tempfile.TemporaryDirectory() as folder:
            target=Path(folder)/'rebuilt.xlsx'
            subprocess.run([sys.executable,str(ROOT/'scripts/chau_update_workbook.py'),
                '--base-revision','HEAD','--output',str(target)],check=True,capture_output=True)
            rebuilt=Book(target);current=Book(ROOT/'reports/DataCo_Analysis_Validation.xlsx')
            for sheet in current.sheets:self.assertEqual(rebuilt.cells(sheet),current.cells(sheet))

    def test_matching_date_roles_are_distinct(self):
        rows=json.loads((ROOT/'reports/ssas_validation/reference_tests.json').read_text())['tests']
        selected=[r for r in rows if r['test_id'].startswith('SV-03') and r['measure']=='SalesAfterDiscount']
        self.assertEqual(len(selected),2);self.assertNotEqual(selected[0]['reference_result'],selected[1]['reference_result'])

    def test_sql_reference_is_read_only(self):
        text=(ROOT/'sql/15_Validate_NaturalKeys_ReadOnly.sql').read_text()
        text=re.sub(r'--[^\n]*','',text);text=re.sub(r"N?'(?:''|[^'])*'",'',text)
        self.assertIsNone(re.search(r'\b(CREATE|DROP|TRUNCATE|ALTER|INSERT|UPDATE|DELETE|MERGE|EXEC|EXECUTE|INTO)\b',text,re.I))


if __name__=='__main__':unittest.main(verbosity=2)
