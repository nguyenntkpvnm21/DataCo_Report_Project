"""Reproducible T00--T06. Run from any cwd with python -m scripts.dataco_mining.run_mining."""
from pathlib import Path
from datetime import datetime, timezone
from decimal import Decimal
import hashlib
import importlib.metadata
import json
import platform
import subprocess
import time
import warnings

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier, DummyRegressor
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.impute import SimpleImputer
from sklearn.metrics import (accuracy_score, balanced_accuracy_score, precision_score,
    recall_score, f1_score, roc_auc_score, average_precision_score, confusion_matrix,
    mean_absolute_error, root_mean_squared_error, r2_score,
    RocCurveDisplay, PrecisionRecallDisplay)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'reports/mining'
LOCAL = ROOT / 'data/mining'
SOURCE = ROOT / 'data/processed/DataCoSupplyChainDataset_clean.csv'
SEED = 42
ORDER_DATE = 'order date (DateOrders)'
SHIP_DATE = 'shipping date (DateOrders)'
REAL = 'Days for shipping (real)'
SCHEDULED = 'Days for shipment (scheduled)'
ORDER_FIELDS = [ORDER_DATE, SHIP_DATE, 'Customer Id', 'Customer Segment', 'Market',
    'Order Region', 'Order Country', 'Order State', 'Order City', 'Shipping Mode',
    'Type', 'Delivery Status', REAL, SCHEDULED, 'Late_delivery_risk']
# Conservative fixed pre-pilot specification: coarse destination; no unverifiable money features.
CATEGORICAL = ['Shipping Mode', 'Customer Segment', 'Type', 'Market', 'Order Region', 'Order Country']
NUMERICAL = ['order_month', 'order_weekday', 'order_hour', 'item_count', 'total_quantity',
    'product_count', 'category_count']
FEATURES = CATEGORICAL + NUMERICAL
BASKET = {'total_quantity': ('Order Item Quantity', 'sum'),
    'item_count': ('Order Item Id', 'nunique'), 'product_count': ('Product Card Id', 'nunique'),
    'category_count': ('Category Id', 'nunique')}
MONEY = {'recorded_sales': 'Sales', 'recorded_discount': 'Order Item Discount',
    'recorded_net_sales': 'Order Item Total'}


def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def save_json(name, value):
    (OUT / name).write_text(json.dumps(value, indent=2, ensure_ascii=False,
        default=lambda x: x.item() if isinstance(x, np.generic) else str(x)) + '\n', encoding='utf-8')


def save_csv(name, frame):
    frame.to_csv(OUT / name, index=False)


def figure(name, title, xlabel, ylabel):
    plt.title(title)
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)
    plt.tight_layout()
    plt.savefig(OUT / 'figures' / (name + '.png'), dpi=150)
    plt.close()


def validate_orders(d):
    if d['Order Item Id'].isna().any() or not d['Order Item Id'].is_unique:
        raise ValueError('Missing or duplicated item identifiers')
    required = ['Order Id', *ORDER_FIELDS, 'Product Card Id', 'Category Id', 'Order Item Quantity', *MONEY.values()]
    if d[required].isna().any().any():
        raise ValueError('Missing required aggregation fields; inspect before continuing')
    conflicts = d.groupby('Order Id')[ORDER_FIELDS].nunique(dropna=False).gt(1).sum()
    if conflicts.any():
        raise ValueError('Conflicting order fields: ' + str(conflicts[conflicts.gt(0)].to_dict()))
    return conflicts


def aggregate(d):
    """Only collapse order attributes after proving functional dependency on Order Id."""
    validate_orders(d)
    base = d[['Order Id', *ORDER_FIELDS]].drop_duplicates('Order Id').set_index('Order Id')
    basket = d.groupby('Order Id').agg(**BASKET)
    # Exact source decimals, summed once per unique item. No reconstructed financial amounts.
    money = d.groupby('Order Id')[list(MONEY.values())].agg(lambda s: sum(map(Decimal, s), Decimal(0)))
    money = money.rename(columns={v: k for k, v in MONEY.items()})
    o = base.join(basket).join(money).reset_index()
    o['signed_delay'] = o[REAL] - o[SCHEDULED]
    o['delay_days'] = o['signed_delay'].clip(lower=0)
    date = pd.to_datetime(o[ORDER_DATE], errors='raise')
    o[ORDER_DATE] = date
    o[SHIP_DATE] = pd.to_datetime(o[SHIP_DATE], errors='raise')
    o['order_month'] = date.dt.month
    o['order_quarter'] = date.dt.quarter
    o['order_weekday'] = date.dt.day_of_week
    o['order_hour'] = date.dt.hour
    return o


def audit_and_prepare():
    print('T01: validate source', flush=True)
    source_hash = sha(SOURCE)
    # Read PII only in memory to calculate schema/duplicate/missing counts; never emit its values.
    d = pd.read_csv(SOURCE, encoding='utf-8-sig', dtype={c: str for c in MONEY.values()})
    conflicts = validate_orders(d)
    save_csv('order_consistency.csv', conflicts.rename_axis('field').reset_index(name='conflicting_orders'))
    dictionary = pd.read_csv(ROOT / 'data/raw/DescriptionDataCoSupplyChain.csv', encoding='utf-8-sig')
    dictionary_fields = dictionary.iloc[:, 0].str.strip().str.casefold()
    schema = pd.DataFrame({'column': d.columns, 'dtype': d.dtypes.astype(str).values,
        'missing': d.isna().sum().values, 'dictionary_match': [c.strip().casefold() in set(dictionary_fields) for c in d.columns]})
    save_csv('source_schema.csv', schema)
    o = aggregate(d)
    canceled = o['Delivery Status'].eq('Shipping canceled')
    eligible = o.loc[~canceled].copy().sort_values([ORDER_DATE, 'Order Id']).reset_index(drop=True)
    target_mismatches = {
        'flag_vs_status_all_orders': int(o['Late_delivery_risk'].ne(o['Delivery Status'].eq('Late delivery').astype(int)).sum()),
        'flag_vs_positive_delay_eligible': int(eligible['Late_delivery_risk'].ne(eligible['signed_delay'].gt(0).astype(int)).sum()),
        'real_days_vs_calendar_date_difference': int(o[REAL].ne((o[SHIP_DATE].dt.normalize() - o[ORDER_DATE].dt.normalize()).dt.days).sum()),
        'negative_shipping_intervals': int(o[SHIP_DATE].lt(o[ORDER_DATE]).sum())}
    if any(target_mismatches.values()) or not o['Late_delivery_risk'].isin([0, 1]).all():
        save_json('target_inconsistencies.json', target_mismatches)
        raise ValueError('Target or timing inconsistencies need investigation')
    actual = {'original_rows': len(d), 'original_columns': len(d.columns),
        'unique_item_ids': d['Order Item Id'].nunique(), 'distinct_orders': len(o),
        'distinct_customers': d['Customer Id'].nunique(), 'distinct_products': d['Product Card Id'].nunique(),
        'shipping_canceled_orders': int(canceled.sum()), 'eligible_orders': len(eligible),
        'late_orders': int(eligible['Late_delivery_risk'].sum()),
        'non_late_orders': int(eligible['Late_delivery_risk'].eq(0).sum()),
        'late_rate_percent': eligible['Late_delivery_risk'].mean() * 100}
    reference = dict(zip(actual, [180519, 53, 180519, 65752, 20652, 118, 2855, 62897, 36048, 26849, 57.31]))
    reconciliation = pd.DataFrame([{'metric': k, 'actual': v, 'reference': reference[k],
        'difference': v - reference[k], 'match': abs(v - reference[k]) < (0.005 if k.endswith('percent') else 1e-9),
        'explanation': 'Reference percentage rounded to two decimals' if k.endswith('percent') else 'Recomputed from source'} for k, v in actual.items()])
    save_csv('source_reconciliation.csv', reconciliation)
    versions = [{'path': p.relative_to(ROOT).as_posix(), 'sha256': sha(p)} for p in (ROOT/'data').rglob('*clean*.csv')]
    audit = {'source': SOURCE.relative_to(ROOT).as_posix(), 'sha256': source_hash,
        'reference_sha256': '9b1ec4caaedcfb08a2bcf26864ddb50893e49f1a98634a0bff9f25f03b153652',
        'encoding': 'UTF-8 decoded strictly (optional BOM accepted)', 'clean_versions': versions,
        'counts': actual, 'exact_duplicate_rows': int(d.duplicated().sum()),
        'delivery_status_orders': o['Delivery Status'].value_counts().to_dict(),
        'late_flag_orders': o['Late_delivery_risk'].value_counts().to_dict(),
        'actual_days': o[REAL].value_counts().sort_index().to_dict(),
        'scheduled_days': o[SCHEDULED].value_counts().sort_index().to_dict(),
        'date_ranges': {c: {'min': str(o[c].min()), 'max': str(o[c].max())} for c in [ORDER_DATE, SHIP_DATE]},
        'target_consistency': target_mismatches, 'source_unchanged_after_read': sha(SOURCE) == source_hash,
        'reference_controls_all_match': bool(reconciliation['match'].all()),
        'financial_rule': 'Sum original decimal strings once per item, never recompute net sales; no assumed currency.'}
    audit['reference_hash_match'] = source_hash == audit['reference_sha256']
    save_json('input_audit.json', audit)
    if not audit['reference_hash_match'] or not audit['reference_controls_all_match']:
        raise ValueError('Source differs from controls: investigate before experimentation')
    save_csv('cohort_summary.csv', pd.DataFrame([{'stage': 'source_items', 'rows': len(d), 'grain': 'order item'},
        {'stage': 'distinct_orders', 'rows': len(o), 'grain': 'order'},
        {'stage': 'excluded_shipping_canceled', 'rows': int(canceled.sum()), 'grain': 'order'},
        {'stage': 'eligible_orders', 'rows': len(eligible), 'grain': 'order'},
        {'stage': 'selected_predictors', 'rows': len(FEATURES), 'grain': 'feature'}]))
    # Retain only coarse destination, audit Order Id and targets. No Customer Id or street/city in local cohort.
    safe = eligible.drop(columns=['Customer Id', 'Order State', 'Order City'])
    safe.to_csv(LOCAL/'order_cohort.csv', index=False)
    return d.columns.tolist(), eligible, audit


def feature_manifest(columns):
    selected_sources = {c: c for c in CATEGORICAL}
    selected_sources.update({'order_month': ORDER_DATE, 'order_weekday': ORDER_DATE, 'order_hour': ORDER_DATE})
    selected_sources.update({k: v[0] for k, v in BASKET.items()})
    rows = []
    for c in columns:
        role, reason = 'excluded', 'Unnecessary detail, redundancy or availability not established'
        if c in [REAL, SHIP_DATE, 'Delivery Status', 'Late_delivery_risk', 'Order Status', 'Benefit per order', 'Order Profit Per Order', 'Order Item Profit Ratio']:
            reason = 'Outcome, outcome proxy, final status or realized profit: prohibited at placement'
        if c.startswith('Customer ') and c != 'Customer Segment' or c in ['Order Customer Id', 'Order Id', 'Order Item Id']:
            reason = 'Personal information or raw identifier; never a predictor'
        if c in MONEY.values() or c == 'Sales per customer':
            reason = 'Recorded sales/discount totals audited; snapshot availability at purchase not established; exclude conservatively'
        if c == SCHEDULED:
            reason = 'Exact mapping from Shipping Mode verified on training; redundant'
        if c in ['Order State', 'Order City']:
            reason = 'Fine geography withheld to bound cardinality; country/region sufficient for fixed pilot specification'
        role = 'target' if c == 'Late_delivery_risk' else 'audit' if c in [REAL, SHIP_DATE, ORDER_DATE, 'Delivery Status', 'Order Id'] else role
        included = c in CATEGORICAL
        rows.append({'feature_name': c, 'original_source_column': c, 'data_type': 'source; see source_schema.csv',
            'transformation': 'identity' if included else 'none / see derived rows',
            'order_level_aggregation_rule': 'unique value after consistency check' if c in ORDER_FIELDS else 'not a model input',
            'feature_role': 'predictor' if included else role,
            'availability_at_prediction_time': 'Assumed known at placement from dictionary semantics; historical snapshots unavailable' if included else 'not used as predictor',
            'included_or_excluded': 'included' if included else 'excluded',
            'reason': 'Order booking service, segment, payment type or destination' if included else reason})
    for c in [*NUMERICAL, 'order_quarter', *MONEY, 'signed_delay', 'delay_days']:
        source = selected_sources.get(c, MONEY.get(c, ORDER_DATE if c == 'order_quarter' else REAL + ' - ' + SCHEDULED))
        rule = str(BASKET[c][1]) if c in BASKET else 'sum exact recorded decimals' if c in MONEY else 'deterministic within order'
        rows.append({'feature_name': c, 'original_source_column': source,
            'data_type': 'numeric', 'transformation': 'max(real - scheduled, 0)' if c == 'delay_days' else 'real - scheduled' if c == 'signed_delay' else 'calendar extraction' if c.startswith('order_') else rule,
            'order_level_aggregation_rule': rule, 'feature_role': 'predictor' if c in FEATURES else 'target' if c == 'delay_days' else 'audit',
            'availability_at_prediction_time': 'Assumed booking timestamp or completed basket at placement; no historical version evidence' if c in FEATURES else 'not used as predictor',
            'included_or_excluded': 'included' if c in FEATURES else 'excluded',
            'reason': 'Available within current order; no cross-order fitting' if c in FEATURES else 'Quarter redundant with month; financial availability unverified; outcomes prohibited as predictors'})
    save_csv('feature_manifest.csv', pd.DataFrame(rows))


def make_split(o):
    print('T05: chronological split and label purge', flush=True)
    dates = o[ORDER_DATE].sort_values().reset_index(drop=True)
    val_start, test_start = dates.iloc[int(len(dates)*0.64)], dates.iloc[int(len(dates)*0.80)]
    part = pd.Series('test', index=o.index)
    part.loc[o[ORDER_DATE].lt(test_start)] = 'validation'
    part.loc[o[ORDER_DATE].lt(val_start)] = 'train'
    # Shipment timestamp is the dictionary's dispatch timestamp, not confirmed customer receipt.
    # Conservatively wait until both timestamp and recorded-duration bound have elapsed, plus one day.
    known = pd.concat([o[SHIP_DATE], o[ORDER_DATE] + pd.to_timedelta(o[REAL], unit='D')], axis=1).max(axis=1) + pd.Timedelta(days=1)
    nominal = part.copy()
    part.loc[part.eq('train') & known.ge(val_start)] = 'purged_train'
    part.loc[part.eq('validation') & known.ge(test_start)] = 'purged_validation'
    split_ids = pd.DataFrame({'Order Id': o['Order Id'], 'partition': part,
        'order_date': o[ORDER_DATE], 'label_observation_proxy': known})
    split_ids.to_csv(LOCAL/'split_ids.csv', index=False)
    summary = {}
    for name in part.unique():
        f = o.loc[part.eq(name)]
        summary[name] = {'n': len(f), 'order_min': str(f[ORDER_DATE].min()), 'order_max': str(f[ORDER_DATE].max()),
            'late_n': int(f['Late_delivery_risk'].sum()), 'late_rate': f['Late_delivery_risk'].mean(),
            'delay_mean': f['delay_days'].mean(), 'delay_zero_n': int(f['delay_days'].eq(0).sum()),
            'delay_quantiles': f['delay_days'].quantile([0, .25, .5, .75, 1]).to_dict(),
            'label_proxy_max': str(known.loc[f.index].max()),
            'order_ids_sha256': hashlib.sha256('\n'.join(map(str, sorted(f['Order Id']))).encode()).hexdigest()}
    manifest = {'seed': SEED, 'strategy': 'chronological nominal 64/16/20, timestamp ties kept together; boundary purge',
        'validation_start': str(val_start), 'test_start': str(test_start), 'partitions': summary,
        'nominal_counts': nominal.value_counts().to_dict(), 'split_file_sha256': sha(LOCAL/'split_ids.csv'),
        'source_sha256': sha(SOURCE), 'test_evaluated': False,
        'label_proxy_rule': 'max(shipping timestamp, order timestamp + actual calendar days) + 1 day; strict earlier than next cutoff',
        'limitation': 'No explicit label creation timestamp or receipt event. Conservative proxy enables retrospective temporal simulation, not a proven deployment-valid evaluation.',
        'test_usage': 'Audit counts/distributions and partition identity only. No test features or labels passed to pilot fit/predict/selection.'}
    save_json('split_manifest.json', manifest)
    save_csv('split_summary.csv', pd.DataFrame([{'partition': k, **{a:b for a,b in v.items() if a!='delay_quantiles'}} for k,v in summary.items()]))
    return part, manifest


def explore(o, part):
    print('T04: descriptive EDA and train-only feature assessment', flush=True)
    train = o.loc[part.eq('train')]
    temporal_profile(train)
    labels = o['Late_delivery_risk'].value_counts().sort_index()
    save_csv('class_distribution.csv', pd.DataFrame({'class': labels.index, 'orders': labels.values,
        'proportion': labels.values / len(o)}))
    labels.rename(index={0: 'Not late', 1: 'Late'}).plot.bar(rot=0)
    figure('target_classes', 'Eligible orders: class distribution (descriptive)', 'Class', 'Orders')
    stats = []
    for name, values in [('signed_delay', o['signed_delay']), ('delay_days', o['delay_days']),
                         ('positive_delay', o.loc[o['delay_days'].gt(0), 'delay_days'])]:
        row = {'target': name, 'count': len(values), 'mean': values.mean(), 'std': values.std(),
            'skew': values.skew(), 'zero_n': int(values.eq(0).sum()), 'zero_fraction': values.eq(0).mean()}
        row.update({str(k): v for k,v in values.quantile([0,.25,.5,.75,.90,.95,.99,1]).items()})
        stats.append(row)
        values.value_counts().sort_index().plot.bar(rot=0)
        figure(name, name.replace('_',' ').title() + ' (eligible cohort; descriptive)', 'Days', 'Orders')
    save_csv('delay_summary.csv', pd.DataFrame(stats))
    o[['signed_delay','delay_days']].plot.box()
    figure('delay_boxplot', 'Shipping duration deviation (descriptive)', 'Target', 'Days')
    quality = [{'feature': c, 'dtype': str(train[c].dtype), 'missing': int(train[c].isna().sum()),
        'cardinality': train[c].nunique(), 'included': c in FEATURES} for c in [*FEATURES, SCHEDULED, 'Order State', 'Order City', 'order_quarter']]
    save_csv('train_feature_quality.csv', pd.DataFrame(quality))
    save_csv('train_numeric_summary.csv', train[NUMERICAL].describe().T.reset_index(names='feature'))
    save_csv('train_numeric_correlations.csv', train[[*NUMERICAL, 'delay_days', 'Late_delivery_risk']].corr().reset_index(names='feature'))
    train[NUMERICAL].hist(figsize=(12,8), bins=24)
    plt.suptitle('Training-period numerical features')
    for ax in plt.gcf().axes:
        ax.set_xlabel('Feature value'); ax.set_ylabel('Orders')
    plt.tight_layout(); plt.savefig(OUT/'figures/train_numeric_features.png', dpi=150); plt.close()
    for c in CATEGORICAL:
        group = train.groupby(c).agg(orders=('Order Id','size'), late_rate=('Late_delivery_risk','mean'), mean_delay=('delay_days','mean')).reset_index()
        save_csv('train_' + c.lower().replace(' ','_') + '.csv', group)
        if c in ['Shipping Mode', 'Market', 'Order Region']:
            group.set_index(c)['orders'].plot.bar(figsize=(10,5), rot=60)
            figure('train_'+c.lower().replace(' ','_'), 'Training orders by '+c, c, 'Orders')
    cross = pd.crosstab(train['Shipping Mode'], train[SCHEDULED])
    save_csv('train_mode_schedule.csv', cross.reset_index())
    if not cross.gt(0).sum(axis=1).eq(1).all():
        raise ValueError('Scheduled duration not determined by shipping mode; revisit fixed feature specification')


def temporal_profile(train):
    dates=pd.to_datetime(train[ORDER_DATE])
    monthly=train.assign(order_month_period=dates.dt.to_period('M').astype(str)).groupby('order_month_period').agg(
        orders=('Order Id','size'),late_rate=('Late_delivery_risk','mean'),mean_delay=('delay_days','mean')).reset_index()
    save_csv('train_monthly_targets.csv',monthly)
    monthly.set_index('order_month_period')['late_rate'].plot(figsize=(10,4),marker='o')
    plt.ylim(0,1)
    figure('train_monthly_late_rate','Training-period monthly late rate','Order month','Late proportion (0–1)')


def preprocessing(categorical=None):
    categorical = CATEGORICAL if categorical is None else categorical
    return ColumnTransformer([
        ('cat', Pipeline([('impute', SimpleImputer(strategy='most_frequent')),
            ('onehot', OneHotEncoder(handle_unknown='infrequent_if_exist', min_frequency=30, max_categories=40, sparse_output=True))]), categorical),
        ('num', Pipeline([('impute', SimpleImputer(strategy='median')), ('scale', StandardScaler())]), NUMERICAL)], sparse_threshold=1.0)


def class_metrics(y, pred, score):
    tn, fp, fn, tp = confusion_matrix(y, pred, labels=[0,1]).ravel()
    return {'accuracy': accuracy_score(y,pred), 'balanced_accuracy': balanced_accuracy_score(y,pred),
        'precision': precision_score(y,pred,zero_division=0), 'recall': recall_score(y,pred,zero_division=0),
        'f1': f1_score(y,pred,zero_division=0), 'roc_auc': roc_auc_score(y,score),
        'average_precision': average_precision_score(y,score), 'tn': tn, 'fp': fp, 'fn': fn, 'tp': tp}


def reg_metrics(y, pred):
    # R2 has no meaning for constant-target subgroups (e.g. all zero-delay orders).
    return {'mae': mean_absolute_error(y,pred), 'rmse': root_mean_squared_error(y,pred),
        'r2': r2_score(y,pred) if np.var(y)>0 else None}


def pilot(train, val):
    """Accept only development frames; no final-test argument or predictions."""
    print('T06: six bounded pilot fits on training, scoring validation only', flush=True)
    models = [('classification','Majority baseline',DummyClassifier(strategy='most_frequent')),
        ('classification','Logistic Regression',LogisticRegression(alpha=1, max_iter=1000, solver='lbfgs', random_state=SEED)),
        ('classification','Random Forest Classifier',RandomForestClassifier(n_estimators=100,max_depth=12,min_samples_leaf=20,max_features='sqrt',n_jobs=2,random_state=SEED)),
        ('regression','Mean baseline',DummyRegressor(strategy='mean')),
        ('regression','Linear Regression',LinearRegression(tol=1e-6)),
        ('regression','Random Forest Regressor',RandomForestRegressor(n_estimators=100,max_depth=12,min_samples_leaf=20,max_features=0.7,n_jobs=2,random_state=SEED))]
    results, configs, subgroup, residuals, all_warnings = [], [], [], [], []
    curves = []
    for direction, name, estimator in models:
        target = 'Late_delivery_risk' if direction == 'classification' else 'delay_days'
        pipe = Pipeline([('preprocess', preprocessing()), ('model',estimator)])
        start = time.perf_counter()
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter('always')
            pipe.fit(train[FEATURES], train[target])
            pred = pipe.predict(val[FEATURES])
        fit_predict_seconds = time.perf_counter()-start
        all_warnings.extend([{'model':name,'category':w.category.__name__,'message':str(w.message)} for w in caught])
        frame = pd.DataFrame({'Order Id': val['Order Id'].values, 'actual': val[target].values})
        frame['raw_prediction'] = pred
        if direction == 'classification':
            scores = pipe.predict_proba(val[FEATURES])[:,1]
            frame['score'] = scores
            metrics = class_metrics(val[target], pred, scores)
            curves.append((name,scores))
            cm = confusion_matrix(val[target],pred,labels=[0,1])
            fig,ax=plt.subplots(figsize=(6,5))
            im=ax.imshow(cm,cmap='Blues'); fig.colorbar(im,ax=ax,label='Orders')
            ax.set_xticks([0,1],['Not late','Late']); ax.set_yticks([0,1],['Not late','Late'])
            for i in range(2):
                for j in range(2):
                    ax.text(j,i,str(cm[i,j]),ha='center',va='center',color='white' if cm[i,j]>cm.max()/2 else 'black')
            figure('pilot_cm_'+name.lower().replace(' ','_'), name + '\nValidation confusion matrix', 'Predicted class', 'Actual class')
        else:
            # Predetermined domain rule for all regressors; no upper clipping or test-based decisions.
            frame['prediction'] = pred = np.maximum(pred,0)
            metrics = reg_metrics(val[target],pred)
            metrics['negative_raw_predictions'] = int(frame['raw_prediction'].lt(0).sum())
            for group, mask in [('zero',val[target].eq(0)), ('positive',val[target].gt(0)), ('large_ge_3_days',val[target].ge(3))]:
                if mask.any():
                    subgroup.append({'model':name,'group':group,'n':int(mask.sum()),**reg_metrics(val.loc[mask,target],pred[mask.to_numpy()])})
            err = val[target].to_numpy()-pred
            residuals.append({'model': name, **pd.Series(err).describe(percentiles=[.05,.25,.5,.75,.95]).to_dict()})
            plt.hist(err,bins=40)
            figure('pilot_residuals_'+name.lower().replace(' ','_'), name+': validation residuals', 'Actual minus predicted delay (days)', 'Orders')
        if 'prediction' not in frame: frame['prediction'] = pred
        if not np.isfinite(frame.select_dtypes(include='number')).all().all(): raise ValueError('Non-finite pilot output')
        frame.to_csv(LOCAL/('validation_'+name.lower().replace(' ','_')+'.csv'),index=False)
        results.append({'direction':direction,'model':name,'partition':'validation','n_train':len(train),
            'n_validation':len(val),'fit_predict_seconds':fit_predict_seconds,**metrics})
        configs.append({'model':name,'direction':direction,'estimator':estimator.get_params(),
            'encoded_feature_count': len(pipe['preprocess'].get_feature_names_out()),
            'fitted_training_rows':len(train), 'validation_order_ids_sha256':hashlib.sha256('\n'.join(map(str,sorted(val['Order Id']))).encode()).hexdigest()})
        print(name, metrics, flush=True)
    for display, plotname in [(RocCurveDisplay,'roc'), (PrecisionRecallDisplay,'precision_recall')]:
        fig,ax=plt.subplots(figsize=(7,5))
        for name, scores in curves: display.from_predictions(val['Late_delivery_risk'],scores,name=name,ax=ax)
        ax.set_title('Classification pilots: validation '+plotname.replace('_',' '))
        fig.tight_layout(); fig.savefig(OUT/('figures/pilot_'+plotname+'.png'),dpi=150);plt.close(fig)
    save_csv('pilot_results.csv',pd.DataFrame(results))
    save_csv('pilot_regression_subgroups.csv',pd.DataFrame(subgroup))
    save_csv('pilot_residual_summary.csv',pd.DataFrame(residuals))
    save_json('pilot_warnings.json',all_warnings)
    save_json('experiment_manifest.json',{'stage':'T06 pilot only; G1 pending', 'seed':SEED,
        'features':FEATURES,'models':configs,'classification_threshold':0.5,
        'regression_postprocessing':'clip to non-negative before metrics; fixed prior to pilot',
        'baseline_objective':'Mean for RMSE; MAE secondary; no resampling or class weighting',
        'preprocessing':'Training-only imputation, sparse OHE min_frequency=30/max_categories=40, numerical scaling. Shared fixed feature list. Forests bounded to 2 workers.',
        'test_evaluated':False, 'source_sha256':sha(SOURCE),'split_sha256':sha(LOCAL/'split_ids.csv')})
    return pd.DataFrame(results)


def main():
    OUT.mkdir(parents=True,exist_ok=True); (OUT/'figures').mkdir(exist_ok=True); LOCAL.mkdir(parents=True,exist_ok=True)
    columns,o,audit=audit_and_prepare()
    feature_manifest(columns)
    part,split=make_split(o)
    explore(o,part)
    # Final test remains in audit-only storage; pilot receives train and validation exclusively.
    pilot(o.loc[part.eq('train')].copy(), o.loc[part.eq('validation')].copy())
    packages=['pandas','numpy','scikit-learn','scipy','matplotlib','joblib','nbformat','nbclient','ipykernel']
    versions={p:importlib.metadata.version(p) for p in packages}
    save_json('environment.json',{'python':platform.python_version(),'packages':versions,
        'git_head':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        'completed_utc':datetime.now(timezone.utc).isoformat()})
    if sha(SOURCE)!=audit['sha256']:raise ValueError('Source changed')
    print('T00-T06 computations finished; verify artifacts and STOP at G1.',flush=True)


if __name__ == '__main__':
    main()
