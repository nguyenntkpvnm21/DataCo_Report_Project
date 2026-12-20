"""Official protocol tests, independent metrics, saved-model and reproduction checks."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import warnings

import joblib
import numpy as np
import pandas as pd

from scripts.dataco_mining import official as exp
from scripts.dataco_mining.predict import load_frozen_model,predict_orders


def independent_metrics(y,score,threshold):
    """Metric definitions calculated independently of sklearn evaluation functions."""
    y=np.asarray(y,dtype=int);score=np.asarray(score,dtype=float);p=(score>=threshold).astype(int)
    tp=int(((y==1)&(p==1)).sum());tn=int(((y==0)&(p==0)).sum())
    fp=int(((y==0)&(p==1)).sum());fn=int(((y==1)&(p==0)).sum())
    precision=tp/(tp+fp) if tp+fp else 0.
    recall=tp/(tp+fn);specificity=tn/(tn+fp)
    # Mann-Whitney AUC with average ranks handles probability ties exactly.
    ranks=pd.Series(score).rank(method='average').to_numpy()
    positive=y.sum();negative=len(y)-positive
    auc=(ranks[y==1].sum()-positive*(positive+1)/2)/(positive*negative)
    order=np.argsort(-score,kind='stable');ss=score[order];yy=y[order]
    ends=np.r_[np.flatnonzero(np.diff(ss)!=0),len(y)-1]
    cum=np.cumsum(yy)[ends];ap=float(np.sum(np.diff(np.r_[0,cum])/positive * cum/(ends+1)))
    return {'accuracy':(tp+tn)/len(y),'balanced_accuracy':(recall+specificity)/2,
        'precision':precision,'recall':recall,'f1':2*tp/(2*tp+fp+fn),
        'roc_auc':auc,'average_precision':ap,'tn':tn,'fp':fp,'fn':fn,'tp':tp}


class OfficialUnit(unittest.TestCase):
    def test_exact_thresholds_with_ties(self):
        y=np.array([0,1,1,0,1,0]);scores=np.array([.1,.4,.4,.5,.8,.8])
        table=exp.threshold_table(y,scores)
        for _,r in table.iterrows():
            independent=independent_metrics(y,scores,r.threshold)
            for key in ['balanced_accuracy','precision','recall','f1','tp','fp','fn','tn']:
                self.assertAlmostEqual(r[key],independent[key])
        self.assertAlmostEqual(table.balanced_accuracy.max(),
            table.loc[table.threshold.eq(exp.select_threshold(table)),'balanced_accuracy'].iloc[0])
        self.assertEqual(int(table.loc[table.threshold.eq(.4),'tp'].iloc[0]),3)

    def test_threshold_tie_prefers_fewer_alerts(self):
        table=pd.DataFrame({'threshold':[.1,.2,.3], 'balanced_accuracy':[.7,.7,.6]})
        self.assertEqual(exp.select_threshold(table),.2)
        with self.assertRaises(ValueError):exp.threshold_table([1,1],[.1,.9])
        with self.assertRaises(ValueError):exp.threshold_table([0,1],[np.nan,.9])

    def test_service_baseline_train_only_and_unknown(self):
        model=exp.ShippingModeBaseline().fit(pd.DataFrame({'Shipping Mode':['a','a','b']}),[1,0,1])
        np.testing.assert_allclose(model.predict_proba(pd.DataFrame({'Shipping Mode':['a','b','unknown']}))[:,1],[.5,1.,2/3])
        self.assertEqual(model.n_samples_seen_,3)

    def test_model_feature_sets_and_preprocessing(self):
        for spec in exp.specification():
            self.assertFalse(set(spec['features']) & {'Days for shipping (real)','Order Id','Late_delivery_risk','delay_days','Days for shipment (scheduled)'})
            if spec['feature_set']=='mode_only':self.assertEqual(spec['features'],['Shipping Mode'])
            if spec['feature_set']=='without_mode':self.assertNotIn('Shipping Mode',spec['features'])
        for algorithm in ['lr','rf']:
            full=next(s for s in exp.specification() if s['id']==algorithm+'_full')
            train=pd.DataFrame({**{c:['a','a','b'] for c in exp.CATEGORICAL},**{c:[1.,np.nan,3.] for c in exp.NUMERICAL}})
            val=pd.DataFrame({**{c:['FUTURE'] for c in exp.CATEGORICAL},**{c:[999.] for c in exp.NUMERICAL}})
            pre=exp.make_preprocessor(full['features'],algorithm).fit(train)
            with warnings.catch_warnings():
                warnings.simplefilter('ignore');result=pre.transform(val)
            self.assertTrue(np.isfinite(result.data).all())
            self.assertEqual('scale' in pre.named_transformers_['num'].named_steps,algorithm=='lr')
            np.testing.assert_allclose(pre.named_transformers_['num'].named_steps['impute'].statistics_,np.full(len(exp.NUMERICAL),2.))
            self.assertTrue(all('FUTURE' not in x for x in pre.named_transformers_['cat'].named_steps['onehot'].categories_))

    def test_one_time_evaluation_guard(self):
        with tempfile.TemporaryDirectory() as directory:
            p=Path(directory);(p/'test_open_receipt.json').write_text('{}')
            with patch.object(exp,'OUT',p):
                with self.assertRaises(FileExistsError):exp.evaluate_once()


@unittest.skipUnless((exp.OUT/'final_metrics.json').exists(),'Final evaluation artifacts not created yet')
class OfficialArtifacts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.frozen=exp.check_freeze()
        cls.final=exp.read_json(exp.OUT/'final_metrics.json')
        cls.o,cls.s,_=exp.load_cohort()
        cls.train=exp.partition(cls.o,cls.s,'train');cls.val=exp.partition(cls.o,cls.s,'validation')
        cls.test=exp.partition(cls.o,cls.s,'test')
        exact_scores={m['id']+'_score':float for m in cls.frozen['models']}
        cls.vp=pd.read_csv(exp.LOCAL/'official_validation_predictions.csv',converters=exact_scores)
        cls.tp=pd.read_csv(exp.LOCAL/'official_test_predictions.csv',converters=exact_scores)

    def test_phase1_and_regression_preserved(self):
        from scripts.dataco_mining.historical_integrity import verify_snapshot
        checked=verify_snapshot('phase2')
        self.assertEqual(len(checked),73)

    def test_approval_and_chronological_freeze(self):
        self.assertTrue(self.frozen['g1_approved'])
        self.assertEqual(exp.read_json(exp.OUT/'provenance/experiment_decision.json')['direction'],'Classification')
        opened=exp.read_json(exp.OUT/'test_open_receipt.json')
        self.assertLess(self.frozen['frozen_utc'],opened['opened_utc'])
        self.assertEqual(opened['freeze_sha256'],self.final['freeze_sha256'])
        self.assertFalse(self.final['model_selection_after_test'])
        self.assertEqual(self.frozen['primary_model_selected_on_validation'],self.final['primary_model_selected_before_test'])
        self.assertEqual(self.final['n'],len(self.test))
        self.assertEqual(self.final['test_ids_sha256'],exp.ids_hash(self.test.index))

    def test_tampered_frozen_file_rejected(self):
        original=exp.sha
        def tampered(path):
            return 'tampered' if Path(path)==exp.SOURCE else original(path)
        with patch.object(exp,'sha',side_effect=tampered):
            with self.assertRaisesRegex(ValueError,'Frozen artifact changed'):exp.check_freeze()

    def test_all_test_and_validation_metrics_independent(self):
        validation=pd.read_csv(exp.OUT/'official_validation_metrics.csv')
        for spec in self.frozen['models']:
            sid=spec['id'];test_record=next(x for x in self.final['models'] if x['id']==sid)
            self.assertEqual(set(self.tp['Order Id']),set(self.test.index))
            self.assertEqual(set(self.vp['Order Id']),set(self.val.index))
            for pred,record,threshold in [(self.tp,test_record,spec['threshold'])]+[
                (self.vp,r.to_dict(),r.threshold) for _,r in validation.loc[validation.id.eq(sid)].iterrows()]:
                values=independent_metrics(pred.actual,pred[sid+'_score'],threshold)
                for metric,value in values.items():self.assertAlmostEqual(record[metric],value,places=11,msg=sid+' '+metric)
            np.testing.assert_array_equal(self.tp[sid+'_prediction'],(self.tp[sid+'_score']>=spec['threshold']).astype(int))
        self.assertEqual(exp.sha(exp.LOCAL/'official_test_predictions.csv'),self.final['predictions_sha256'])
        expected=self.test.loc[self.tp['Order Id'],exp.TARGET].to_numpy()
        np.testing.assert_array_equal(self.tp.actual,expected)

    def test_thresholds_learned_only_from_validation(self):
        for spec in self.frozen['models']:
            curve=exp.threshold_table(self.vp.actual,self.vp[spec['id']+'_score'])
            selected=.5 if spec['algorithm']=='majority' else exp.select_threshold(curve)
            self.assertAlmostEqual(spec['threshold'],selected,places=14)
            saved=pd.read_csv(exp.OUT/('threshold_curve_'+spec['id']+'.csv'))
            np.testing.assert_allclose(saved.balanced_accuracy,curve.balanced_accuracy,atol=1e-14)

    def test_saved_models_predictions_and_training_identity(self):
        for spec in self.frozen['models']:
            model,loaded_spec=load_frozen_model(spec['id'])
            score=model.predict_proba(exp.model_input(self.test,spec))[:,1]
            np.testing.assert_allclose(score,self.tp[spec['id']+'_score'],atol=1e-14)
            self.assertEqual(spec['train_n'],len(self.train))
            if spec['algorithm']=='majority':
                self.assertTrue(self.tp[spec['id']+'_prediction'].eq(self.train[exp.TARGET].mode().iloc[0]).all())
            if spec['algorithm']=='shipping_rate':
                expected=self.train.groupby('Shipping Mode')[exp.TARGET].mean().to_dict()
                self.assertEqual(model.rates_,expected)
                self.assertEqual(model.n_samples_seen_,len(self.train))

    def test_inference_loader_for_baseline_and_official_models(self):
        for sid in ['shipping_rate','lr_full','rf_full']:
            result=predict_orders(self.val.iloc[:20],sid)
            expected=self.vp.set_index('Order Id').loc[result.index]
            np.testing.assert_allclose(result.late_probability,expected[sid+'_score'],atol=1e-14)
            np.testing.assert_array_equal(result.late_alert,expected[sid+'_prediction'])
        with self.assertRaisesRegex(ValueError,'Missing placement-time predictors'):
            predict_orders(self.val.drop(columns=['Shipping Mode']),'rf_full')

    def test_independent_reproduction_receipt_for_all_configurations(self):
        # Actual refitting belongs exclusively to the isolated reproduction workflow.
        result=exp.read_json(exp.OUT/'remediation/reproduction_summary.json')
        self.assertEqual(result['status'],'PASS')
        self.assertEqual(result['models_fitted'],8)
        self.assertTrue(result['source_integrity'] and result['cohort_integrity'] and result['split_integrity'])
        self.assertTrue(result['original_settings_used'] and result['original_thresholds_used'])
        self.assertFalse(result['final_test_tuning'])
        for item in result['probability_checks']:self.assertLessEqual(item['maximum_probability_difference'],1e-12)
        for item in result['results']:
            expected=next(m for m in self.final['models'] if m['id']==item['id'])
            for key,value in item['metrics'].items():self.assertAlmostEqual(value,expected[key],places=11)


if __name__=='__main__':unittest.main(verbosity=2)
