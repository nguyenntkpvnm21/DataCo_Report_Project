"""Approved classification experiment. Separate train/freeze and one-time test stages.

python -m scripts.dataco_mining.official train
python -m scripts.dataco_mining.official evaluate
All row-level artifacts and fitted pipelines remain under ignored data/mining/.
"""
import argparse
from datetime import datetime, timezone
import importlib.metadata
import json
from pathlib import Path
import time
import warnings

import joblib
import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from .run_mining import (ROOT, OUT, LOCAL, SOURCE, FEATURES, CATEGORICAL,
    NUMERICAL, SEED, sha, save_json, save_csv, class_metrics)

TARGET = 'Late_delivery_risk'
MODELS = LOCAL / 'official_models'
FROZEN = OUT / 'official_frozen_config.json'
THRESHOLD_RULE = ('Maximize validation balanced accuracy (equal weight to late recall and '
    'non-late specificity); ties at 12 decimals choose greatest threshold (fewer alerts). '
    'No monetary FP/FN costs or minimum recall were supplied. This is a statistical '
    'operating point, not a validated business-cost optimum.')


def now():
    return datetime.now(timezone.utc).isoformat()


def read_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def ids_hash(values):
    import hashlib
    return hashlib.sha256('\n'.join(map(str,sorted(map(int,values)))).encode()).hexdigest()


class ShippingModeBaseline(ClassifierMixin, BaseEstimator):
    """Empirical train-only late fraction per shipping service; unknown -> train prior."""
    def fit(self, X, y):
        self.classes_=np.array([0,1])
        self.prior_=float(np.mean(y))
        f=pd.DataFrame({'service':X['Shipping Mode'].to_numpy(),'y':np.asarray(y)})
        self.rates_=f.groupby('service').y.mean().to_dict()
        self.counts_=f.groupby('service').size().to_dict()
        self.n_samples_seen_=len(y)
        return self

    def predict_proba(self, X):
        p=X['Shipping Mode'].map(self.rates_).fillna(self.prior_).to_numpy(dtype=float)
        return np.c_[1-p,p]

    def predict(self, X):
        return (self.predict_proba(X)[:,1]>=.5).astype(int)


def make_preprocessor(features, algorithm):
    cats=[c for c in CATEGORICAL if c in features]
    nums=[c for c in NUMERICAL if c in features]
    num_steps=[('impute',SimpleImputer(strategy='median'))]
    if algorithm=='lr':num_steps.append(('scale',StandardScaler()))
    return ColumnTransformer([
        ('cat',Pipeline([('impute',SimpleImputer(strategy='most_frequent')),
            ('onehot',OneHotEncoder(handle_unknown='infrequent_if_exist',min_frequency=30,
                max_categories=40,sparse_output=True))]),cats),
        ('num',Pipeline(num_steps),nums)],sparse_threshold=1.0)


def specification():
    specs=[{'id':'majority','name':'Majority-class baseline','algorithm':'majority','feature_set':'none','features':[]},
        {'id':'shipping_rate','name':'Shipping Mode-only baseline','algorithm':'shipping_rate','feature_set':'mode_only','features':['Shipping Mode']}]
    for algorithm,label in [('lr','Logistic Regression'),('rf','Random Forest Classifier')]:
        for variant,features in [('mode_only',['Shipping Mode']),('full',FEATURES.copy()),
                                 ('without_mode',[c for c in FEATURES if c!='Shipping Mode'])]:
            specs.append({'id':algorithm+'_'+variant,'name':label,'algorithm':algorithm,
                'feature_set':variant,'features':features})
    return specs


def build_model(spec):
    alg=spec['algorithm']
    if alg=='majority':return DummyClassifier(strategy='most_frequent',random_state=SEED)
    if alg=='shipping_rate':return ShippingModeBaseline()
    estimator=(LogisticRegression(alpha=1,max_iter=1000,solver='lbfgs',random_state=SEED)
        if alg=='lr' else RandomForestClassifier(n_estimators=100,max_depth=12,
            min_samples_leaf=20,max_features='sqrt',n_jobs=2,random_state=SEED))
    return Pipeline([('preprocess',make_preprocessor(spec['features'],alg)),('model',estimator)])


def model_input(frame,spec):
    return np.zeros((len(frame),1)) if spec['algorithm']=='majority' else frame[spec['features']]


def threshold_table(y, scores):
    """Exact operating points including all score ties; O(n log n), no repeated fits."""
    y=np.asarray(y,dtype=int);scores=np.asarray(scores,dtype=float)
    if set(np.unique(y))!={0,1} or not np.isfinite(scores).all() or ((scores<0)|(scores>1)).any():
        raise ValueError('Threshold selection needs both binary classes and finite probabilities')
    thresholds=np.unique(np.r_[0.,.5,1.,np.nextafter(1.,2.),scores])
    sort=np.argsort(scores,kind='stable');s=scores[sort];yy=y[sort]
    prefix=np.r_[0,np.cumsum(yy)];index=np.searchsorted(s,thresholds,side='left')
    fn=prefix[index];tn=index-fn;tp=y.sum()-fn;fp=len(y)-y.sum()-tn
    div=lambda a,b:np.divide(a,b,out=np.zeros_like(a,dtype=float),where=b!=0)
    return pd.DataFrame({'threshold':thresholds,'tp':tp,'fp':fp,'fn':fn,'tn':tn,
        'precision':div(tp,tp+fp),'recall':div(tp,tp+fn),'specificity':div(tn,tn+fp),
        'f1':div(2*tp,2*tp+fp+fn),'balanced_accuracy':(div(tp,tp+fn)+div(tn,tn+fp))/2,
        'alert_rate':div(tp+fp,np.full(len(tp),len(y)))})


def select_threshold(table):
    best=table.balanced_accuracy.round(12).max()
    return float(table.loc[table.balanced_accuracy.round(12).eq(best),'threshold'].max())


def load_cohort():
    audit=read_json(OUT/'input_audit.json');split=read_json(OUT/'split_manifest.json')
    if sha(SOURCE)!=audit['sha256'] or sha(LOCAL/'split_ids.csv')!=split['split_file_sha256']:
        raise ValueError('Source/split identity differs from Phase 1')
    o=pd.read_csv(LOCAL/'order_cohort.csv');s=pd.read_csv(LOCAL/'split_ids.csv')
    if not o['Order Id'].is_unique or not s['Order Id'].is_unique or set(o['Order Id'])!=set(s['Order Id']):
        raise ValueError('Order-level cohort/split identity violated')
    if o['Delivery Status'].eq('Shipping canceled').any():raise ValueError('Canceled order in cohort')
    manifest=pd.read_csv(OUT/'feature_manifest.csv')
    if set(manifest.loc[manifest.included_or_excluded.eq('included'),'feature_name'])!=set(FEATURES):
        raise ValueError('Feature contract differs from Phase 1')
    if o[TARGET].ne(o['delay_days'].gt(0).astype(int)).any():raise ValueError('Target mismatch')
    # Validate local cache against source every time via persisted SHA and original audit.
    return o.set_index('Order Id'),s,split


def partition(o,s,name):
    return o.loc[s.loc[s.partition.eq(name),'Order Id']].copy()


def train_and_freeze():
    if FROZEN.exists() or (OUT/'final_metrics.json').exists():
        raise FileExistsError('Official experiment already frozen; use a separate explicitly reviewed run to change it')
    OUT.mkdir(exist_ok=True);MODELS.mkdir(parents=True,exist_ok=True)
    # Preserve all existing Phase 1 artifacts byte-for-byte, including the regression investigation.
    protected=[]
    for folder in ['reports/mining','scripts/dataco_mining','notebooks']:
        for p in (ROOT/folder).rglob('*'):
            if p.is_file() and '__pycache__' not in p.parts:
                protected.append({'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)})
    save_json('phase2_start_snapshot.json',{'created_utc':now(),'files':protected})
    save_json('g1_approval.json',{'approved':True,'date_local':'2026-12-20',
        'authority':'Explicit user message in this conversation',
        'direction':'Classification','official_algorithms':['Logistic Regression','Random Forest Classifier'],
        'additional_requirements':['Train-only majority and Shipping Mode baselines','mode-only/full/without-mode ablation',
            'validation-only threshold optimization','freeze before final test','preserve regression pilots'],
        'git_and_docs':'No git add/commit/push/pull or Google Docs edits authorized for Phase 2'})
    o,s,split=load_cohort()
    train=partition(o,s,'train');val=partition(o,s,'validation')
    ytrain=train[TARGET].to_numpy();yv=val[TARGET].to_numpy()
    predictions=pd.DataFrame({'Order Id':val.index,'actual':yv})
    results=[];models=[];warns=[]
    for spec in specification():
        print('Training',spec['id'],flush=True)
        model=build_model(spec);start=time.perf_counter()
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter('always');model.fit(model_input(train,spec),ytrain)
        fit_seconds=time.perf_counter()-start
        warns.extend([{'id':spec['id'],'category':w.category.__name__,'message':str(w.message)} for w in caught])
        if any('ConvergenceWarning'==w.category.__name__ for w in caught):
            raise RuntimeError('Unresolved convergence warning; fix before freezing')
        start=time.perf_counter();scores=model.predict_proba(model_input(val,spec))[:,1]
        predict_seconds=time.perf_counter()-start
        table=threshold_table(yv,scores)
        threshold=.5 if spec['algorithm']=='majority' else select_threshold(table)
        save_csv('threshold_curve_'+spec['id']+'.csv',table)
        spec={**spec,'threshold':threshold,'fit_seconds':fit_seconds,'validation_predict_seconds':predict_seconds}
        for operating_point,t in [('default',.5),('selected',threshold)]:
            results.append({'id':spec['id'],'model':spec['name'],'feature_set':spec['feature_set'],
                'partition':'validation','operating_point':operating_point,'threshold':t,
                **class_metrics(yv,scores>=t,scores)})
        predictions[spec['id']+'_score']=scores
        predictions[spec['id']+'_prediction']=(scores>=threshold).astype(int)
        path=MODELS/(spec['id']+'.joblib');joblib.dump(model,path,compress=3)
        estimator=model['model'] if isinstance(model,Pipeline) else model
        spec.update({'model_path':path.relative_to(ROOT).as_posix(),'model_sha256':sha(path),
            'estimator_params':estimator.get_params(),
            'encoded_features':list(model['preprocess'].get_feature_names_out()) if isinstance(model,Pipeline) else [],
            'train_n':len(train),'validation_n':len(val)})
        if spec['algorithm']=='shipping_rate':
            save_csv('shipping_mode_baseline_training.csv',pd.DataFrame([{'Shipping Mode':k,
                'train_orders':model.counts_[k],'late_probability':v} for k,v in model.rates_.items()]))
        models.append(spec)
    predictions.to_csv(LOCAL/'official_validation_predictions.csv',index=False)
    frame=pd.DataFrame(results);save_csv('official_validation_metrics.csv',frame)
    save_json('official_training_warnings.json',warns)
    # No hyperparameter search; retain bounded pilot settings and all 13 established predictors.
    official=frame.loc[frame.id.isin(['lr_full','rf_full']) & frame.operating_point.eq('selected')]
    selected=official.sort_values(['balanced_accuracy','average_precision','id'],ascending=[False,False,True]).iloc[0]['id']
    frozen={'status':'FROZEN BEFORE FINAL TEST','frozen_utc':now(),'g1_approved':True,
        'target':TARGET,'positive_class':1,'prediction_time':'At order placement after service selection and basket completion',
        'features':FEATURES,'threshold_selection_rule':THRESHOLD_RULE,
        'hyperparameter_policy':'No additional grid search; fixed Phase-1 pilot settings. No class weighting/resampling.',
        'primary_model_selected_on_validation':selected,
        'model_selection_rule':'Highest validation balanced accuracy at selected threshold, AP tie-break',
        'refit_policy':'Do not refit on validation: all eight estimators remain fitted on the original 40,006 train rows; preserve threshold/probability mapping.',
        'preprocessing':{'categorical':'Train-only most-frequent imputation; sparse OHE min_frequency=30, max_categories=40; unknown -> infrequent or zeros',
            'numeric':'Train-only median imputation; StandardScaler for LR only; no scaling for forests',
            'empty_features':'Mode-only variants have no numerical branch; majority ignores inputs'},
        'seed':SEED,'models':models,'source_sha256':sha(SOURCE),'cohort_sha256':sha(LOCAL/'order_cohort.csv'),
        'split_sha256':sha(LOCAL/'split_ids.csv'),'feature_manifest_sha256':sha(OUT/'feature_manifest.csv'),
        'train_ids_sha256':ids_hash(train.index),'validation_ids_sha256':ids_hash(val.index),
        'test_ids_sha256':split['partitions']['test']['order_ids_sha256'],
        'test_n':split['partitions']['test']['n'],'test_evaluated_at_freeze':False,
        'validation_predictions_sha256':sha(LOCAL/'official_validation_predictions.csv'),
        'training_module_sha256':sha(Path(__file__)),
        'dependencies':{p:importlib.metadata.version(p) for p in ['numpy','pandas','scikit-learn','scipy','joblib']}}
    save_json('official_frozen_config.json',frozen)
    # Separate receipt ensures the freeze can be checked without rewriting its content later.
    save_json('official_freeze_receipt.json',{'freeze_sha256':sha(FROZEN),'created_utc':now(),
        'final_metrics_existed':(OUT/'final_metrics.json').exists()})
    print('Frozen configuration and eight train-only estimators. Test has not been scored.',flush=True)


def check_freeze():
    frozen=read_json(FROZEN);receipt=read_json(OUT/'official_freeze_receipt.json')
    if not frozen['g1_approved'] or frozen['test_evaluated_at_freeze']:
        raise ValueError('Invalid approval/freeze state')
    checks=[(FROZEN,receipt['freeze_sha256']), (SOURCE,frozen['source_sha256']),
        (LOCAL/'order_cohort.csv',frozen['cohort_sha256']), (LOCAL/'split_ids.csv',frozen['split_sha256']),
        (OUT/'feature_manifest.csv',frozen['feature_manifest_sha256']),
        (Path(__file__),frozen['training_module_sha256'])]
    checks.extend((ROOT/m['model_path'],m['model_sha256']) for m in frozen['models'])
    for path,expected in checks:
        if sha(path)!=expected:raise ValueError('Frozen artifact changed: '+str(path))
    return frozen


def evaluate_once():
    if (OUT/'final_metrics.json').exists() or (OUT/'test_open_receipt.json').exists():
        raise FileExistsError('Final test has already been opened; do not overwrite or retune')
    frozen=check_freeze();o,s,split=load_cohort()
    # The test frame is constructed for scoring only after all configuration checks pass.
    test=partition(o,s,'test')
    if len(test)!=frozen['test_n'] or ids_hash(test.index)!=frozen['test_ids_sha256']:
        raise ValueError('Final-test identity mismatch')
    save_json('test_open_receipt.json',{'opened_utc':now(),'freeze_sha256':sha(FROZEN),
        'models_frozen':True,'test_n':len(test),'purpose':'One locked evaluation of all baselines/ablation/official models'})
    y=test[TARGET].to_numpy();predictions=pd.DataFrame({'Order Id':test.index,'actual':y})
    rows=[];default_rows=[]
    for spec in frozen['models']:
        model=joblib.load(ROOT/spec['model_path']);start=time.perf_counter()
        scores=model.predict_proba(model_input(test,spec))[:,1]
        duration=time.perf_counter()-start
        if not np.isfinite(scores).all() or ((scores<0)|(scores>1)).any():raise ValueError('Invalid probabilities')
        predictions[spec['id']+'_score']=scores
        predictions[spec['id']+'_prediction']=(scores>=spec['threshold']).astype(int)
        row={'id':spec['id'],'model':spec['name'],'feature_set':spec['feature_set'],
            'threshold':spec['threshold'],'partition':'test','n':len(y),
            'fit_seconds':spec['fit_seconds'],'predict_seconds':duration,
            **class_metrics(y,scores>=spec['threshold'],scores)}
        rows.append(row)
        for point,t in [('default',.5),('selected',spec['threshold'])]:
            default_rows.append({'id':spec['id'],'operating_point':point,'threshold':t,
                **class_metrics(y,scores>=t,scores)})
    predictions.to_csv(LOCAL/'official_test_predictions.csv',index=False)
    frame=pd.DataFrame(rows);save_csv('model_comparison.csv',frame)
    save_csv('test_threshold_comparison.csv',pd.DataFrame(default_rows))
    save_csv('ablation_comparison.csv',frame.loc[frame.id.str.startswith(('lr_','rf_'))])
    save_json('final_metrics.json',{'evaluated_utc':now(),'partition':'test','n':len(test),
        'positive_class':1,'freeze_sha256':sha(FROZEN),'source_sha256':sha(SOURCE),
        'split_sha256':sha(LOCAL/'split_ids.csv'),'test_ids_sha256':ids_hash(test.index),
        'predictions_sha256':sha(LOCAL/'official_test_predictions.csv'),
        'primary_model_selected_before_test':frozen['primary_model_selected_on_validation'],
        'model_selection_after_test':False,'models':rows})
    print(frame[['id','threshold','balanced_accuracy','precision','recall','f1','roc_auc','average_precision']].to_string(index=False),flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage',choices=['train','evaluate'])
    args=parser.parse_args()
    train_and_freeze() if args.stage=='train' else evaluate_once()
