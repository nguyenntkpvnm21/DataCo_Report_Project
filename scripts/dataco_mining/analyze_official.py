"""Recreate official figures and descriptive interpretation from frozen models/results.

Validation interpretation never changes the frozen protocol. Final error analysis is
descriptive only; this module contains no fitting or threshold-selection operation.
"""
import argparse
import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.metrics import roc_auc_score,average_precision_score,RocCurveDisplay,PrecisionRecallDisplay

from . import official as exp

FIG=exp.OUT/'figures'


def finish(fig,name,title=None):
    if title:fig.suptitle(title)
    fig.tight_layout();fig.savefig(FIG/(name+'.png'),dpi=160,bbox_inches='tight');plt.close(fig)


def source_feature(encoded,features):
    if encoded.startswith('num__'):return encoded[5:]
    name=encoded.removeprefix('cat__')
    return next(c for c in sorted(features,key=len,reverse=True) if name.startswith(c+'_'))


def validation_interpretation():
    frozen=exp.check_freeze();o,s,_=exp.load_cohort();val=exp.partition(o,s,'validation')
    y=val[exp.TARGET].to_numpy();rows=[];weights=[]
    for spec in frozen['models']:
        if spec['id'] not in ['lr_full','rf_full']:continue
        model=joblib.load(exp.ROOT/spec['model_path']);x=val[spec['features']]
        scores=model.predict_proba(x)[:,1]
        auc=roc_auc_score(y,scores);ap=average_precision_score(y,scores)
        encoded=model['preprocess'].get_feature_names_out()
        values=model['model'].coef_[0] if spec['algorithm']=='lr' else model['model'].feature_importances_
        for name,value in zip(encoded,values):
            weights.append({'id':spec['id'],'encoded_feature':name,'source_feature':source_feature(name,spec['features']),
                'value':float(value),'absolute_value':abs(float(value)),
                'method':'log-odds coefficient; numerical inputs scaled' if spec['algorithm']=='lr' else 'impurity importance'})
        rng=np.random.default_rng(exp.SEED)
        groups=[(c,[c]) for c in spec['features']]+[('All other features jointly',[c for c in spec['features'] if c!='Shipping Mode'])]
        for label,cols in groups:
            for repeat in range(3):
                shuffled=x.copy();perm=rng.permutation(len(x))
                shuffled[cols]=x[cols].iloc[perm].to_numpy()
                perturbed=model.predict_proba(shuffled)[:,1]
                rows.append({'id':spec['id'],'feature':label,'repeat':repeat,'partition':'validation',
                    'roc_auc_drop':auc-roc_auc_score(y,perturbed),
                    'average_precision_drop':ap-average_precision_score(y,perturbed)})
        curve=pd.read_csv(exp.OUT/('threshold_curve_'+spec['id']+'.csv'))
        fig,axes=plt.subplots(1,2,figsize=(12,4))
        for metric in ['precision','recall','balanced_accuracy']:
            axes[0].plot(curve.threshold,curve[metric],label=metric.replace('_',' ').title())
        axes[0].axvline(spec['threshold'],color='black',linestyle='--',label=f'Selected {spec["threshold"]:.4f}')
        axes[0].set(xlabel='Alert threshold',ylabel='Metric (0–1)',xlim=(0,1),ylim=(0,1.03));axes[0].legend(fontsize=8)
        for column in ['fp','fn']:axes[1].plot(curve.threshold,curve[column],label=column.upper())
        axes[1].axvline(spec['threshold'],color='black',linestyle='--')
        axes[1].set(xlabel='Alert threshold',ylabel='Validation orders',xlim=(0,1));axes[1].legend()
        finish(fig,'validation_threshold_'+spec['id'],spec['name']+': validation threshold tradeoffs')
    detail=pd.DataFrame(weights);exp.save_csv('encoded_model_weights.csv',detail)
    grouped=detail.groupby(['id','source_feature']).agg(importance=('absolute_value','sum')).reset_index()
    exp.save_csv('grouped_model_weights.csv',grouped)
    perm=pd.DataFrame(rows);exp.save_csv('validation_permutation_repeats.csv',perm)
    summary=perm.groupby(['id','feature']).agg(roc_auc_drop_mean=('roc_auc_drop','mean'),
        roc_auc_drop_std=('roc_auc_drop','std'),ap_drop_mean=('average_precision_drop','mean'),ap_drop_std=('average_precision_drop','std')).reset_index()
    exp.save_csv('validation_permutation_importance.csv',summary)
    for sid in ['lr_full','rf_full']:
        g=grouped.loc[grouped.id.eq(sid)].sort_values('importance')
        fig,ax=plt.subplots(figsize=(8,6));ax.barh(g.source_feature,g.importance)
        ax.set_xlabel('Sum of absolute coefficients' if sid=='lr_full' else 'Sum of impurity importance')
        ax.set_ylabel('Original predictor');finish(fig,'interpretation_weights_'+sid,sid+': weights grouped by original predictor')
        g=summary.loc[summary.id.eq(sid)].sort_values('ap_drop_mean')
        fig,ax=plt.subplots(figsize=(9,6));ax.barh(g.feature,g.ap_drop_mean,xerr=g.ap_drop_std,capsize=2)
        ax.axvline(0,color='gray',linewidth=.8);ax.set_xlabel('Validation average precision decrease (3 permutations)')
        ax.set_ylabel('Permuted original predictor / group');finish(fig,'interpretation_permutation_'+sid,sid+': validation permutation sensitivity')
    print('Validation-only interpretation and threshold figures generated.',flush=True)


def draw_cm(y,pred,label,filename):
    from sklearn.metrics import confusion_matrix
    cm=confusion_matrix(y,pred,labels=[0,1]);fig,ax=plt.subplots(figsize=(6,5))
    im=ax.imshow(cm,cmap='Blues');fig.colorbar(im,ax=ax,label='Orders')
    ax.set_xticks([0,1],['Not late','Late']);ax.set_yticks([0,1],['Not late','Late'])
    ax.set(xlabel='Predicted class',ylabel='Actual class',title=label+'\nFinal-test confusion matrix')
    for i in range(2):
        for j in range(2):ax.text(j,i,f'{cm[i,j]:,}',ha='center',va='center',color='white' if cm[i,j]>cm.max()/2 else 'black')
    finish(fig,filename)


def final_analysis():
    frozen=exp.check_freeze();final=exp.read_json(exp.OUT/'final_metrics.json')
    o,s,_=exp.load_cohort();test=exp.partition(o,s,'test')
    # Training-only investigation of the hour signal; never alter the frozen models.
    same_day=exp.partition(o,s,'train')
    same_day=same_day.loc[same_day['Shipping Mode'].eq('Same Day')]
    hour=same_day.groupby('order_hour').agg(orders=(exp.TARGET,'size'),late_rate=(exp.TARGET,'mean')).reset_index()
    exp.save_csv('train_same_day_hour_pattern.csv',hour)
    intervals=(pd.to_datetime(same_day['shipping date (DateOrders)'])-pd.to_datetime(same_day['order date (DateOrders)'])).dt.total_seconds()/3600
    exp.save_json('train_same_day_timing_pattern.json',{'partition':'train','n':len(same_day),
        'shipping_interval_hours_counts':intervals.value_counts().sort_index().to_dict(),
        'before_noon_late_n':int(same_day.loc[same_day.order_hour.lt(12),exp.TARGET].sum()),
        'noon_or_later_non_late_n':int(same_day.loc[same_day.order_hour.ge(12),exp.TARGET].eq(0).sum()),
        'interpretation':'Empirical training regularity; possible calendar-boundary or construction artifact. Not provenance/causal proof. Descriptive investigation after locked evaluation; no model changed.'})
    fig,ax=plt.subplots(figsize=(8,4));ax.step(hour.order_hour,hour.late_rate,where='mid');ax.scatter(hour.order_hour,hour.late_rate)
    ax.set(xlabel='Order placement hour (0–23)',ylabel='Late proportion (0–1)',ylim=(-.05,1.05),xticks=range(0,24,2))
    finish(fig,'train_same_day_hour_pattern','Training Same Day orders: label switches at noon (n=2,163)')
    predictions=pd.read_csv(exp.LOCAL/'official_test_predictions.csv',converters={m['id']+'_score':float for m in frozen['models']})
    validation=pd.read_csv(exp.OUT/'official_validation_metrics.csv')
    comparison=pd.read_csv(exp.OUT/'model_comparison.csv')
    y=predictions.actual.to_numpy();main=['majority','shipping_rate','lr_full','rf_full']
    names={m['id']:m['name'] for m in frozen['models']}
    for display,name in [(RocCurveDisplay,'roc'),(PrecisionRecallDisplay,'precision_recall')]:
        fig,ax=plt.subplots(figsize=(8,6))
        for sid in main:display.from_predictions(y,predictions[sid+'_score'],name=names[sid],ax=ax)
        ax.set_title('Frozen classifiers: final-test '+name.replace('_',' '));finish(fig,'final_'+name)
    for sid in main:draw_cm(y,predictions[sid+'_prediction'],names[sid],'final_cm_'+sid)
    g=comparison.loc[comparison.id.isin(main)].set_index('id')
    fig,ax=plt.subplots(figsize=(11,5));g[['balanced_accuracy','precision','recall','f1','roc_auc','average_precision']].plot.bar(ax=ax,rot=0)
    ax.set(xlabel='Classifier',ylabel='Metric (0–1)',ylim=(0,1.12),title='Final-test classification comparison')
    ax.legend(ncols=3,fontsize=8,loc='upper center');finish(fig,'final_metric_comparison')
    ablation=comparison.loc[comparison.id.str.startswith(('lr_','rf_'))].copy()
    fig,axes=plt.subplots(1,2,figsize=(11,4.5))
    for ax,metric in zip(axes,['balanced_accuracy','roc_auc']):
        for prefix,label in [('lr_','Logistic Regression'),('rf_','Random Forest')]:
            f=ablation.loc[ablation.id.str.startswith(prefix)].set_index('feature_set').loc[['mode_only','full','without_mode']]
            ax.plot(['Mode only','Full features','Without mode'],f[metric],marker='o',label=label)
        ax.set(xlabel='Predictor set',ylabel=metric.replace('_',' ').title(),ylim=(.4,1));ax.legend(fontsize=8)
    finish(fig,'final_ablation','Final-test ablation: frozen thresholds, identical orders')
    actual_pred=[];groups=[];deltas=[]
    for spec in frozen['models']:
        sid=spec['id'];pred=predictions[sid+'_prediction'].to_numpy();score=predictions[sid+'_score'].to_numpy()
        actual_pred.append({'id':sid,'actual_late':int(y.sum()),'actual_not_late':int((y==0).sum()),
            'predicted_late':int(pred.sum()),'predicted_not_late':int((pred==0).sum()),'alert_fraction':pred.mean()})
        if sid not in main:continue
        ordered=test.loc[predictions['Order Id']].copy()
        ordered['delay_group']=np.select([ordered.delay_days.eq(0),ordered.delay_days.eq(1),ordered.delay_days.eq(2)],['0 days','1 day','2 days'],default='3–4 days')
        ordered['order_month_period']=pd.to_datetime(ordered['order date (DateOrders)']).dt.to_period('M').astype(str)
        for column in ['Shipping Mode','Market','Order Region','Customer Segment','delay_group','order_month_period']:
            values=ordered[column].to_numpy()
            for value in sorted(set(values)):
                mask=values==value;yy=y[mask];pp=pred[mask];ss=score[mask]
                tp=int(((yy==1)&(pp==1)).sum());fp=int(((yy==0)&(pp==1)).sum())
                fn=int(((yy==1)&(pp==0)).sum());tn=int(((yy==0)&(pp==0)).sum())
                groups.append({'id':sid,'group_column':column,'group':value,'n':int(mask.sum()),
                    'late_n':int(yy.sum()),'alert_n':int(pp.sum()),'tp':tp,'fp':fp,'fn':fn,'tn':tn,
                    'precision':tp/(tp+fp) if tp+fp else np.nan,'recall':tp/(tp+fn) if tp+fn else np.nan,
                    'specificity':tn/(tn+fp) if tn+fp else np.nan,
                    'accuracy':float(np.mean(yy==pp)),
                    'roc_auc':roc_auc_score(yy,ss) if len(np.unique(yy))==2 else np.nan})
    exp.save_csv('actual_predicted_summary.csv',pd.DataFrame(actual_pred))
    errors=pd.DataFrame(groups);exp.save_csv('test_error_analysis.csv',errors)
    fig,axes=plt.subplots(1,2,figsize=(12,4))
    for ax,column in zip(axes,['Shipping Mode','Market']):
        for sid in ['lr_full','rf_full']:
            f=errors.loc[errors.id.eq(sid)&errors.group_column.eq(column)]
            ax.plot(f['group'],f.recall,marker='o',label=names[sid])
        ax.set(xlabel=column,ylabel='Late-order recall (0–1)',ylim=(0,1.05));ax.tick_params(axis='x',rotation=25);ax.legend(fontsize=8)
    finish(fig,'final_error_groups','Final-test recall by subgroup (sample counts in test_error_analysis.csv)')
    # Same-metric deltas quantify incremental value; no cross-task F1/MAE comparisons.
    for partition,frame in [('validation',validation.loc[validation.operating_point.eq('selected')]),('test',comparison)]:
        frame=frame.set_index('id')
        for algorithm in ['lr','rf']:
            for reference in [algorithm+'_mode_only','shipping_rate',algorithm+'_without_mode']:
                deltas.append({'partition':partition,'id':algorithm+'_full','reference':reference,
                    **{'delta_'+m:float(frame.loc[algorithm+'_full',m]-frame.loc[reference,m]) for m in ['balanced_accuracy','precision','recall','f1','roc_auc','average_precision']}})
    exp.save_csv('incremental_feature_value.csv',pd.DataFrame(deltas))
    exp.save_json('official_analysis_manifest.json',{'freeze_sha256':exp.sha(exp.FROZEN),
        'validation_permutation_repeats':3,'seed':exp.SEED,
        'interpretation_data':'Validation for permutation; train-fitted coefficients and impurity importances',
        'test_analysis':'Descriptive only; no fit, threshold selection or configuration changes',
        'undefined_subgroup_metrics':'Blank where a denominator is zero or ROC-AUC has one class',
        'permutation_limitation':'Marginal permutation can form unusual combinations; correlated/redundant inputs can mask contributions. Std across 3 permutations is not a confidence interval.'})
    print('Final figures, ablation, feature deltas and subgroup errors generated.',flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('stage',choices=['validation','final'])
    args=parser.parse_args()
    validation_interpretation() if args.stage=='validation' else final_analysis()
