"""T06 development-only service baselines and ablation requested by updated review."""
import json
import time
import warnings
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.pipeline import Pipeline
from .run_mining import (LOCAL, OUT, CATEGORICAL, FEATURES, SEED, preprocessing,
    class_metrics, reg_metrics, save_csv, save_json, figure)


def main():
    o=pd.read_csv(LOCAL/'order_cohort.csv').set_index('Order Id')
    split=pd.read_csv(LOCAL/'split_ids.csv')
    train=o.loc[split.loc[split.partition.eq('train'),'Order Id']]
    val=o.loc[split.loc[split.partition.eq('validation'),'Order Id']]
    records=[]
    # Train-derived per-service risk/mean, without validation-derived thresholds.
    cls=train.groupby('Shipping Mode').Late_delivery_risk.mean()
    reg=train.groupby('Shipping Mode').delay_days.mean()
    score=val['Shipping Mode'].map(cls).fillna(train.Late_delivery_risk.mean()).to_numpy()
    pred=val['Shipping Mode'].map(reg).fillna(train.delay_days.mean()).to_numpy()
    pd.DataFrame({'Order Id':val.index,'actual':val.Late_delivery_risk,'prediction':(score>=.5).astype(int),'score':score}).to_csv(LOCAL/'diagnostic_service_classifier.csv',index=False)
    pd.DataFrame({'Order Id':val.index,'actual':val.delay_days,'prediction':pred}).to_csv(LOCAL/'diagnostic_service_regressor.csv',index=False)
    records.append({'direction':'classification','model':'Shipping Mode only baseline',
        **class_metrics(val.Late_delivery_risk,score>=.5,score)})
    records.append({'direction':'regression','model':'Shipping Mode only baseline',**reg_metrics(val.delay_days,pred)})
    cats=[c for c in CATEGORICAL if c!='Shipping Mode']
    models=[('classification','Logistic Regression without service',LogisticRegression(alpha=1,max_iter=1000,random_state=SEED)),
        ('classification','Random Forest Classifier without service',RandomForestClassifier(n_estimators=100,max_depth=12,min_samples_leaf=20,max_features='sqrt',n_jobs=2,random_state=SEED)),
        ('regression','Linear Regression without service',LinearRegression(tol=1e-6)),
        ('regression','Random Forest Regressor without service',RandomForestRegressor(n_estimators=100,max_depth=12,min_samples_leaf=20,max_features=.7,n_jobs=2,random_state=SEED))]
    diagnostic_warnings=[]
    for direction,name,estimator in models:
        target='Late_delivery_risk' if direction=='classification' else 'delay_days'
        model=Pipeline([('preprocess',preprocessing(cats)),('model',estimator)])
        # Also remove service from the actual input frame, not only transformer selection.
        features=[c for c in FEATURES if c!='Shipping Mode']
        start=time.perf_counter()
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter('always')
            model.fit(train[features],train[target]); prediction=model.predict(val[features])
        diagnostic_warnings.extend([{'model':name,'message':str(w.message)} for w in caught])
        if direction=='classification':
            scores=model.predict_proba(val[features])[:,1]
            metrics=class_metrics(val[target],prediction,scores)
        else:
            prediction=np.maximum(prediction,0)
            metrics=reg_metrics(val[target],prediction)
        prediction_frame=pd.DataFrame({'Order Id':val.index,'actual':val[target],'prediction':prediction})
        if direction=='classification':prediction_frame['score']=scores
        prediction_frame.to_csv(LOCAL/('diagnostic_'+name.lower().replace(' ','_')+'.csv'),index=False)
        records.append({'direction':direction,'model':name,'fit_predict_seconds':time.perf_counter()-start,**metrics})
    frame=pd.DataFrame(records)
    frame['partition']='validation';frame['n_train']=len(train);frame['n_validation']=len(val)
    save_csv('service_diagnostics.csv',frame)
    save_json('service_diagnostics_manifest.json',{'reason':'Updated review at 3a17497 requests simple service baselines and consideration of ablation',
        'seed':SEED,'classification_threshold':.5,'training_rows':len(train),'validation_rows':len(val),
        'test_evaluated':False,'without_service_predictors':[c for c in FEATURES if c!='Shipping Mode'],
        'models':[{'name':n,'params':e.get_params()} for _,n,e in models], 'warnings':diagnostic_warnings})
    # Actual-vs-predicted plots from existing validation predictions (no repeated fit).
    for name in ['mean_baseline','linear_regression','random_forest_regressor']:
        f=pd.read_csv(LOCAL/f'validation_{name}.csv')
        fig,ax=plt.subplots(figsize=(6,5))
        counts=ax.hexbin(f.actual,f.prediction,gridsize=25,mincnt=1,cmap='Blues')
        fig.colorbar(counts,ax=ax,label='Orders')
        ax.plot([0,4],[0,4],'--',color='gray',label='Perfect prediction'); ax.legend()
        figure('pilot_actual_predicted_'+name,name.replace('_',' ').title()+': validation','Actual delay (days)','Predicted delay (days)')
    print(frame.to_string(index=False))


if __name__=='__main__':main()
