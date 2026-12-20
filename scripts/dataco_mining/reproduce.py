"""Full independent reproduction in a new directory. Never writes official evidence.

Python 3.13; install requirements-mining-official.txt in a separate environment.
python -m scripts.dataco_mining.reproduce --destination ../DataCo_Reproduction --source data/processed/DataCoSupplyChainDataset_clean.csv
"""
import argparse
import csv
from datetime import datetime,timezone
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time

from .artifact_verify import sha,load,rows,metric_values,assert_metrics

ROOT=Path(__file__).resolve().parents[2]


def write(path,data):
    Path(path).write_text(json.dumps(data,indent=2,default=lambda x:x.item() if hasattr(x,'item') else str(x))+'\n',encoding='utf-8')


def worker(destination):
    import joblib
    import numpy as np
    import pandas as pd
    from . import run_mining as prep,official as exp
    reference=destination/'reference';expected=load(reference/'reports/mining/official_frozen_config.json')
    prep.OUT.mkdir(parents=True);prep.LOCAL.mkdir(parents=True)
    columns,o,audit=prep.audit_and_prepare();prep.feature_manifest(columns);part,split=prep.make_split(o)
    identities={'source':(prep.SOURCE,expected['source_sha256']),
        'cohort':(prep.LOCAL/'order_cohort.csv',expected['cohort_sha256']),
        'split':(prep.LOCAL/'split_ids.csv',expected['split_sha256']),
        'feature_manifest':(prep.OUT/'feature_manifest.csv',expected['feature_manifest_sha256'])}
    for name,(path,digest) in identities.items():
        if sha(path)!=digest:raise ValueError('Reproduced '+name+' identity differs')
    o=o.set_index('Order Id');s=pd.read_csv(prep.LOCAL/'split_ids.csv')
    train=exp.partition(o,s,'train');val=exp.partition(o,s,'validation')
    models=[];validation=[];configurations=[];model_dir=prep.LOCAL/'reproduced_models';model_dir.mkdir()
    for spec in expected['models']:
        print('Independent fit:',spec['id'],flush=True)
        model=exp.build_model(spec);estimator=model['model'] if hasattr(model,'named_steps') else model
        if estimator.get_params()!=spec['estimator_params']:raise ValueError('Estimator configuration differs: '+spec['id'])
        start=time.perf_counter();model.fit(exp.model_input(train,spec),train[exp.TARGET]);duration=time.perf_counter()-start
        score=model.predict_proba(exp.model_input(val,spec))[:,1]
        reproduced=.5 if spec['algorithm']=='majority' else exp.select_threshold(exp.threshold_table(val[exp.TARGET],score))
        if abs(reproduced-spec['threshold'])>1e-12:raise ValueError('Validation threshold protocol differs: '+spec['id'])
        # Evaluation always uses the original approved threshold, never a new test-derived value.
        validation.append({'id':spec['id'],'selected_validation_threshold':reproduced,
            'evaluation_threshold':spec['threshold'],'fit_seconds':duration})
        model_path=model_dir/(spec['id']+'.joblib');joblib.dump(model,model_path,compress=3)
        configurations.append({'id':spec['id'],'features':spec['features'],'estimator_params':spec['estimator_params'],
            'threshold':spec['threshold'],'model_sha256':sha(model_path)})
        models.append((spec,model))
    freeze={'status':'INDEPENDENT REPRODUCTION; ORIGINAL CONFIGURATION REUSED',
        'frozen_utc':datetime.now(timezone.utc).isoformat(),'original_freeze_sha256':sha(reference/'reports/mining/official_frozen_config.json'),
        'source_sha256':sha(prep.SOURCE),'split_sha256':sha(prep.LOCAL/'split_ids.csv'),'models':configurations}
    write(destination/'reproduction_freeze.json',freeze)
    test=exp.partition(o,s,'test');reference_predictions=rows(reference/'reports/mining/predictions/test_anonymized.csv')
    original=load(reference/'reports/mining/final_metrics.json');evaluations=[];score_deltas=[]
    prediction=pd.DataFrame({'prediction_row':range(1,len(test)+1),'actual':test[exp.TARGET].to_numpy()})
    for spec,model in models:
        sid=spec['id'];score=model.predict_proba(exp.model_input(test,spec))[:,1]
        metrics=metric_values(test[exp.TARGET].astype(int).tolist(),score.tolist(),spec['threshold'])
        expected_metrics=next(m for m in original['models'] if m['id']==sid)
        assert_metrics(metrics,expected_metrics,'independent '+sid)
        delta=float(np.max(np.abs(score-np.array([float(r[sid+'_score']) for r in reference_predictions]))))
        if delta>1e-12:raise ValueError('Independent test probabilities differ: '+sid)
        prediction[sid+'_score']=score;prediction[sid+'_prediction']=(score>=spec['threshold']).astype(int)
        score_deltas.append({'id':sid,'maximum_probability_difference':delta})
        evaluations.append({'id':sid,'status':'PASS','metrics':metrics})
    prediction.to_csv(destination/'reproduced_test_predictions.csv',index=False)
    report=subprocess.run([sys.executable,'-m','scripts.dataco_mining.write_chapter6','--root',str(reference)],cwd=destination,capture_output=True,text=True)
    (destination/'report_generation.log').write_text(report.stdout+report.stderr,encoding='utf-8')
    if report.returncode:raise RuntimeError('Independent report generation failed')
    result={'status':'PASS','workflow':'full independent reproduction','python':sys.version.split()[0],
        'source_integrity':True,'cohort_integrity':True,'split_integrity':True,'feature_manifest_integrity':True,
        'train_n':len(train),'validation_n':len(val),'test_n':len(test),'models_fitted':8,
        'original_settings_used':True,'original_thresholds_used':True,'final_test_tuning':False,
        'freeze_precedes_evaluation':True,'validation_selection_checks':validation,'probability_checks':score_deltas,
        'report_generation_exit_code':report.returncode,'results':evaluations}
    write(destination/'reproduction_summary.json',result)
    print('PASS: all eight independent fits match original test metrics and scores within 1e-12.',flush=True)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--destination',type=Path);p.add_argument('--source',type=Path)
    p.add_argument('--python',type=Path,default=Path(sys.executable));p.add_argument('--worker',type=Path)
    a=p.parse_args()
    if a.worker:return worker(a.worker.resolve())
    if not a.destination or not a.source:p.error('--destination and --source are required')
    target=a.destination.resolve();source=a.source.resolve()
    if target==ROOT or target.is_relative_to(ROOT) or target.exists():raise ValueError('Use a NEW destination outside the source repository')
    expected=load(ROOT/'reports/mining/official_frozen_config.json')
    if not source.is_file() or sha(source)!=expected['source_sha256']:raise ValueError('Missing/wrong clean CSV; see REPRODUCIBILITY.md')
    dictionary=ROOT/'data/raw/DescriptionDataCoSupplyChain.csv'
    if not dictionary.exists():dictionary=ROOT/'data/dictionary/DescriptionDataCoSupplyChain.csv'
    if not dictionary.exists():raise FileNotFoundError('Required DescriptionDataCoSupplyChain.csv dictionary')
    target.mkdir(parents=True);shutil.copytree(ROOT/'scripts/dataco_mining',target/'scripts/dataco_mining',ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    reference=target/'reference';reference.mkdir()
    for folder in ['reports/mining','scripts/dataco_mining','notebooks']:
        shutil.copytree(ROOT/folder,reference/folder,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    for p in ROOT.glob('requirements-mining*.txt'):shutil.copy2(p,reference/p.name)
    (target/'data/processed').mkdir(parents=True);(target/'data/raw').mkdir(parents=True)
    shutil.copy2(source,target/'data/processed/DataCoSupplyChainDataset_clean.csv');shutil.copy2(dictionary,target/'data/raw/DescriptionDataCoSupplyChain.csv')
    command=[str(a.python),'-m','scripts.dataco_mining.reproduce','--worker',str(target)]
    with (target/'reproduction_run.log').open('w',encoding='utf-8') as log:
        result=subprocess.run(command,cwd=target,stdout=log,stderr=subprocess.STDOUT)
    write(target/'command_result.json',{'command':['python','-m','scripts.dataco_mining.reproduce','--worker','<new isolated directory>'],'exit_code':result.returncode})
    print('Independent reproduction exit code:',result.returncode)
    if result.returncode:raise SystemExit(result.returncode)


if __name__=='__main__':main()
