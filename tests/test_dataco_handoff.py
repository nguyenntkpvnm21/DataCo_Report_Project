"""Data-free handoff, approved-transition and deliberate-corruption tests."""
import csv
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from scripts.dataco_mining.artifact_verify import BASE,verify,load,metric_values,chosen_threshold
from scripts.dataco_mining.historical_integrity import validate_transition,verify_snapshot,digest


class ArtifactReview(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(prefix='dataco_artifact_test_')
        self.root=Path(self.temp.name).resolve()
        self.assertTrue(self.root.is_relative_to(Path(tempfile.gettempdir()).resolve()))
        inventory=load(BASE/'reports/mining/artifact_inventory.json')
        for item in inventory['files']:
            p=self.root/item['path'];p.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(BASE/item['path'],p)
        shutil.copy2(BASE/'reports/mining/artifact_inventory.json',self.root/'reports/mining/artifact_inventory.json')

    def tearDown(self):self.temp.cleanup()

    def test_artifacts_need_no_source_csv_models_or_git(self):
        self.assertFalse((self.root/'data/processed').exists())
        self.assertFalse((self.root/'data/mining').exists())
        self.assertFalse((self.root/'.git').exists())
        result=verify(self.root);self.assertEqual(result['models'],8);self.assertEqual(result['metric_sets'],16)

    def test_modified_metric_evidence_is_rejected(self):
        p=self.root/'reports/mining/final_metrics.json';data=load(p);data['models'][0]['accuracy']=1.;p.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError,'Accepted evidence changed'):verify(self.root)

    def test_modified_frozen_threshold_is_rejected(self):
        p=self.root/'reports/mining/official_frozen_config.json';data=load(p);data['models'][3]['threshold']=.01;p.write_text(json.dumps(data))
        with self.assertRaises(ValueError):verify(self.root)

    def test_modified_anonymous_prediction_is_rejected(self):
        p=self.root/'reports/mining/predictions/test_anonymized.csv';p.write_bytes(p.read_bytes().replace(b'0.800',b'0.700',1))
        with self.assertRaises(ValueError):verify(self.root)

    def test_corrupt_accepted_figure_is_rejected(self):
        p=self.root/'reports/mining/figures/final_cm_rf_full.png';p.write_bytes(p.read_bytes()[:-10])
        with self.assertRaises(ValueError):verify(self.root)

    def test_ledger_cannot_approve_immutable_evidence_change(self):
        p=self.root/'reports/mining/pilot_results.csv'
        old=digest(p);p.write_bytes(p.read_bytes()+b'\n')
        ledger=self.root/'reports/mining/provenance/approved_changes.json'
        data=load(ledger)
        data['phase2'].append({'path':'reports/mining/pilot_results.csv','old_sha256':old,
            'new_sha256':digest(p),'action':'replaced','justification':'Invalid approval attempt','evidence':'Synthetic test'})
        ledger.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError,'Immutable historical evidence modified'):
            verify_snapshot('phase2',self.root)

    def test_wrong_report_structure_is_rejected(self):
        p=self.root/'reports/mining/Chapter6_Evidence.md';p.write_text(p.read_text(encoding='utf-8').replace('## 6.6.','## 6.7.'),encoding='utf-8')
        with self.assertRaisesRegex(ValueError,'Chapter section'):verify(self.root,inventory=False)

    def test_seven_tables_and_exact_ten_selected_figures(self):
        result=verify(self.root);self.assertEqual(result['selected_report_figures'],10);self.assertEqual(result['report_tables'],7)


class HistoricalTransitions(unittest.TestCase):
    def test_exact_approved_replacement_and_unauthorized_change(self):
        with tempfile.TemporaryDirectory() as directory:
            p=Path(directory)/'sample.txt';p.write_text('old');old=digest(p);p.write_text('approved')
            rule={'old_sha256':old,'new_sha256':digest(p),'action':'replaced','justification':'Approved editorial correction','evidence':'Reviewed source change'}
            self.assertEqual(validate_transition(p,old,rule),'approved_replaced')
            p.write_text('unauthorized')
            with self.assertRaises(ValueError):validate_transition(p,old,rule)

    def test_approved_deletion_does_not_allow_resurrection(self):
        with tempfile.TemporaryDirectory() as directory:
            p=Path(directory)/'removed.txt';rule={'old_sha256':'original','action':'deleted','justification':'Upstream retirement','evidence':'Commit deletion'}
            self.assertEqual(validate_transition(p,'original',rule),'approved_deleted')
            p.write_text('unexpected')
            with self.assertRaises(ValueError):validate_transition(p,'original',rule)

    def test_no_blanket_hash_exception(self):
        with tempfile.TemporaryDirectory() as directory:
            p=Path(directory)/'sample';p.write_text('different')
            with self.assertRaisesRegex(ValueError,'Unapproved'):validate_transition(p,'original')

    def test_current_approved_snapshots_still_cover_every_record(self):
        self.assertEqual(len(verify_snapshot('phase2')),73)
        self.assertEqual(len(verify_snapshot('initial')),196)

    def test_tied_scores_and_frozen_operating_point(self):
        m=metric_values([0,1,0,1],[.2,.8,.2,.8],.8)
        self.assertEqual(m['roc_auc'],1.);self.assertEqual(m['average_precision'],1.)
        self.assertEqual(m['tp'],2);self.assertEqual(chosen_threshold([0,1,0,1],[.2,.8,.2,.8]),.8)


if __name__=='__main__':unittest.main(verbosity=2)
