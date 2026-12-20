"""Verify the published experiment using only anonymized predictions and artifacts.

Python standard library only. No sklearn, source CSV, model unpickling or fitting.
Run: python -m scripts.dataco_mining.artifact_verify --root .
"""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import struct
import zlib

BASE = Path(__file__).resolve().parents[2]
MODEL_IDS = ['majority','shipping_rate','lr_mode_only','lr_full','lr_without_mode','rf_mode_only','rf_full','rf_without_mode']
SELECTED = ['target_classes.png','delay_days.png','validation_threshold_lr_full.png','final_cm_lr_full.png',
    'validation_threshold_rf_full.png','final_cm_rf_full.png','final_roc.png','final_ablation.png',
    'final_error_groups.png','train_same_day_hour_pattern.png']


def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda:f.read(1048576),b''):h.update(block)
    return h.hexdigest()


def load(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def rows(path):
    with Path(path).open(newline='',encoding='utf-8-sig') as f:return list(csv.DictReader(f))


def metric_values(y,score,threshold):
    """Independent definitions, with tied-score rank AUC and step-weighted AP."""
    if len(y)!=len(score) or not y or set(y)!={0,1}:raise ValueError('Both binary classes are required')
    if any(not math.isfinite(x) or x<0 or x>1 for x in score):raise ValueError('Invalid probability')
    pred=[int(x>=threshold) for x in score]
    tp=sum(a==1 and b==1 for a,b in zip(y,pred));tn=sum(a==0 and b==0 for a,b in zip(y,pred))
    fp=sum(a==0 and b==1 for a,b in zip(y,pred));fn=sum(a==1 and b==0 for a,b in zip(y,pred))
    p=sum(y);n=len(y)-p;rank_sum=0.;ap=0.;cum=0;previous=0;ordered=sorted(zip(score,y),reverse=True)
    i=0
    while i<len(y):
        j=i+1
        while j<len(y) and ordered[j][0]==ordered[i][0]:j+=1
        positives=sum(v for _,v in ordered[i:j]);cum+=positives
        ap+=(cum-previous)/p*cum/j;previous=cum
        # Descending positions i+1..j correspond to ascending ranks N-j+1..N-i.
        rank_sum+=positives*((len(y)-j+1+len(y)-i)/2)
        i=j
    return {'accuracy':(tp+tn)/len(y),'balanced_accuracy':(tp/p+tn/n)/2,
        'precision':tp/(tp+fp) if tp+fp else 0.,'recall':tp/p,
        'f1':2*tp/(2*tp+fp+fn),'roc_auc':(rank_sum-p*(p+1)/2)/(p*n),
        'average_precision':ap,'tn':tn,'fp':fp,'fn':fn,'tp':tp}


def chosen_threshold(y,score):
    counts={}
    for s,a in zip(score,y):
        pair=counts.setdefault(s,[0,0]);pair[a]+=1
    candidates=set(counts)|{0.,.5,1.,math.nextafter(1.,2.)}
    p=sum(y);n=len(y)-p;tp=p;fp=n;previous=0.;best=(-1.,-1.)
    # At t=s, all observations tied at s must still be predicted positive.
    below_pos=below_neg=0;keys=sorted(counts);index=0
    for t in sorted(candidates):
        while index<len(keys) and keys[index]<t:
            c=counts[keys[index]];below_neg+=c[0];below_pos+=c[1];index+=1
        ba=((p-below_pos)/p+below_neg/n)/2
        point=(round(ba,12),t)
        if point>best:best=point
    return best[1]


def assert_metrics(actual,expected,label):
    for key,value in actual.items():
        if key not in expected or abs(float(expected[key])-value)>1e-11:
            raise ValueError(f'{label}: {key} differs ({value} vs {expected.get(key)})')


def check_png(path):
    b=Path(path).read_bytes()
    if b[:8]!=b'\x89PNG\r\n\x1a\n':raise ValueError('Not PNG: '+str(path))
    i=8;ended=False
    while i<len(b):
        size=struct.unpack('>I',b[i:i+4])[0];kind=b[i+4:i+8];payload=b[i+8:i+8+size]
        checksum=struct.unpack('>I',b[i+8+size:i+12+size])[0]
        if zlib.crc32(kind+payload)&0xffffffff!=checksum:raise ValueError('PNG chunk CRC: '+str(path))
        i+=size+12
        if kind==b'IEND':ended=True;break
    if not ended or i!=len(b):raise ValueError('Incomplete PNG: '+str(path))


def verify(root=BASE,inventory=True):
    root=Path(root).resolve();out=root/'reports/mining'
    baseline=load(out/'provenance/accepted_evidence.json')
    for item in baseline['immutable_files']:
        p=root/item['path']
        if not p.is_file() or sha(p)!=item['sha256']:raise ValueError('Accepted evidence changed: '+item['path'])
    if inventory:
        for item in load(out/'artifact_inventory.json')['files']:
            p=root/item['path']
            if not p.is_file() or sha(p)!=item['sha256']:raise ValueError('Artifact integrity mismatch: '+item['path'])
    frozen=load(out/'official_frozen_config.json');final=load(out/'final_metrics.json')
    receipt=load(out/'official_freeze_receipt.json');opened=load(out/'test_open_receipt.json')
    if sha(out/'official_frozen_config.json')!=receipt['freeze_sha256'] or receipt['freeze_sha256']!=final['freeze_sha256']:
        raise ValueError('Freeze identity mismatch')
    if not frozen['frozen_utc']<opened['opened_utc']<=final['evaluated_utc']:raise ValueError('Invalid experiment chronology')
    if [m['id'] for m in frozen['models']]!=MODEL_IDS or final['model_selection_after_test']:
        raise ValueError('Model set/selection protocol changed')
    if frozen['primary_model_selected_on_validation']!=final['primary_model_selected_before_test']:raise ValueError('Selection changed')
    if sha(root/'scripts/dataco_mining/official.py')!=frozen['training_module_sha256']:raise ValueError('Frozen fitting code changed')
    comparison={r['id']:r for r in rows(out/'model_comparison.csv')}
    ablation={r['id']:r for r in rows(out/'ablation_comparison.csv')}
    threshold_test=rows(out/'test_threshold_comparison.csv');validation=rows(out/'official_validation_metrics.csv')
    results=[]
    for part,n in [('test',12580),('validation',9816)]:
        data=rows(out/f'predictions/{part}_anonymized.csv')
        expected_fields={'prediction_row','actual'}|{m+'_'+suffix for m in MODEL_IDS for suffix in ['score','prediction']}
        if len(data)!=n or set(data[0])!=expected_fields:raise ValueError('Prediction population/schema mismatch')
        if [int(r['prediction_row']) for r in data]!=list(range(1,n+1)):raise ValueError('Prediction row index mismatch')
        y=[int(r['actual']) for r in data]
        for spec in frozen['models']:
            sid=spec['id'];scores=[float(r[sid+'_score']) for r in data];t=spec['threshold']
            if [int(r[sid+'_prediction']) for r in data]!=[int(s>=t) for s in scores]:raise ValueError('Frozen label mismatch: '+sid)
            values=metric_values(y,scores,t)
            if part=='test':
                expected=next(m for m in final['models'] if m['id']==sid)
                assert_metrics(values,expected,sid);assert_metrics(values,comparison[sid],sid+' CSV')
                if sid in ablation:assert_metrics(values,ablation[sid],sid+' ablation')
                points=[r for r in threshold_test if r['id']==sid]
            else:
                selected=.5 if sid=='majority' else chosen_threshold(y,scores)
                if abs(selected-t)>1e-14:raise ValueError('Validation threshold differs: '+sid)
                points=[r for r in validation if r['id']==sid]
            if len(points)!=2:raise ValueError('Missing operating points: '+sid)
            for point in points:assert_metrics(metric_values(y,scores,float(point['threshold'])),point,sid+' '+part)
            results.append({'partition':part,'id':sid,'n':n,'threshold':t,'metrics':values,'status':'PASS'})
    catalog=rows(out/'figure_catalog.csv');selected=[r for r in catalog if r['report_figure']]
    if [Path(r['path']).name for r in sorted(selected,key=lambda r:int(r['report_figure'].split('.')[1]))]!=SELECTED:
        raise ValueError('Ten selected report figures differ')
    png=list((out/'figures').glob('*.png'))
    if {str(p.relative_to(root)).replace('\\','/') for p in png}!={r['path'] for r in catalog}:raise ValueError('Incomplete figure catalog')
    for p in png:check_png(p)
    tables=rows(out/'table_catalog.csv')
    if len([r for r in tables if r['report_table']])!=7:raise ValueError('Expected seven report tables')
    for item in tables:
        if not (root/item['path']).is_file():raise ValueError('Missing evidence table')
    chapter=(out/'Chapter6_Evidence.md').read_text(encoding='utf-8')
    import re
    headings=re.findall(r'^## (6\.\d+)\. ',chapter,re.M)
    if headings!=['6.1','6.2','6.3','6.4','6.5','6.6']:raise ValueError('Chapter section structure differs')
    if not chapter.startswith('# CHAPTER 6. LATE DELIVERY PREDICTION'):raise ValueError('Chapter title differs')
    return {'status':'PASS','workflow':'artifact-only; no fitting, unpickling or source data',
        'accepted_immutable_files':len(baseline['immutable_files']),'metric_sets':len(results),
        'models':8,'png_files_checked':len(png),'selected_report_figures':10,'report_tables':7,'results':results,
        'unavailable_without_private_inputs':['Original Order Id membership/cohort reconstruction','Training-only fit and predictor availability guarantees',
            'Original model-binary hashes and saved estimator predictions','Pixel-to-data semantic reconstruction beyond accepted figure hashes'],
        'integrity_scope':'SHA-256 against accepted provenance and supplied inventory; not a digital signature or proof against replacement of the entire package.'}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=BASE);p.add_argument('--output',type=Path)
    a=p.parse_args();result=verify(a.root);text=json.dumps(result,indent=2)+'\n'
    if a.output:a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(text,encoding='utf-8')
    print(f"PASS: 8 configurations, {result['metric_sets']} metric sets, {result['png_files_checked']} PNGs; no training.")


if __name__=='__main__':main()
