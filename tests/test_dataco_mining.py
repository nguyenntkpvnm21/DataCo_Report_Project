"""Phase-1 acceptance and failure-path checks; no final-test evaluation."""
import json
from pathlib import Path
import unittest
import warnings

import numpy as np
import pandas as pd

from scripts.dataco_mining.run_mining import (
    ROOT, OUT, LOCAL, SOURCE, FEATURES, ORDER_DATE, SHIP_DATE, REAL, SCHEDULED,
    CATEGORICAL, NUMERICAL, aggregate, validate_orders, preprocessing, sha)


class MiningAcceptance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.o = pd.read_csv(LOCAL/'order_cohort.csv')
        cls.s = pd.read_csv(LOCAL/'split_ids.csv')
        cls.audit = json.loads((OUT/'input_audit.json').read_text(encoding='utf-8'))
        cls.manifest = json.loads((OUT/'split_manifest.json').read_text(encoding='utf-8'))

    def test_source_preserved_and_controls(self):
        self.assertEqual(sha(SOURCE), self.audit['sha256'])
        self.assertTrue(self.audit['reference_hash_match'])
        self.assertTrue(self.audit['reference_controls_all_match'])
        self.assertEqual(self.audit['exact_duplicate_rows'], 0)
        self.assertFalse(any(self.audit['target_consistency'].values()))

    def test_existing_files_preserved(self):
        original = json.loads((OUT/'initial_inventory.json').read_text(encoding='utf-8'))
        authorized = json.loads((OUT/'authorized_pull.json').read_text(encoding='utf-8'))['updated_files']
        for f in original['files']:
            if f['path'] == '.gitignore': continue  # explicitly scoped ignore addition
            self.assertEqual(sha(ROOT/f['path']), authorized.get(f['path'],f['sha256']), f['path'])

    def test_cohort_targets(self):
        o=self.o
        self.assertTrue(o['Order Id'].is_unique)
        self.assertEqual(len(o), self.audit['counts']['eligible_orders'])
        self.assertFalse(o['Delivery Status'].eq('Shipping canceled').any())
        np.testing.assert_array_equal(o['signed_delay'], o[REAL]-o[SCHEDULED])
        np.testing.assert_array_equal(o['delay_days'], np.maximum(o['signed_delay'],0))
        np.testing.assert_array_equal(o['Late_delivery_risk'], o['delay_days'].gt(0).astype(int))
        self.assertFalse({'Customer Id','Customer Email','Customer Street','Order City'} & set(o.columns))

    def test_splits_temporal_and_purged(self):
        s=self.s
        self.assertTrue(s['Order Id'].is_unique)
        self.assertEqual(set(s['Order Id']),set(self.o['Order Id']))
        self.assertEqual(sha(LOCAL/'split_ids.csv'),self.manifest['split_file_sha256'])
        for left,right in [('train','validation'),('validation','test')]:
            a=s.loc[s.partition.eq(left)];b=s.loc[s.partition.eq(right)]
            self.assertLess(pd.to_datetime(a.order_date).max(),pd.to_datetime(b.order_date).min())
            self.assertLess(pd.to_datetime(a.label_observation_proxy).max(),pd.to_datetime(b.order_date).min())
            self.assertFalse(set(a['Order Id']) & set(b['Order Id']))
        times=s.groupby('order_date')['partition'].apply(lambda x: len(set(x)-{'purged_train','purged_validation'}))
        self.assertTrue(times.le(1).all())

    def test_feature_contract(self):
        m=pd.read_csv(OUT/'feature_manifest.csv')
        self.assertEqual(set(m.loc[m.included_or_excluded.eq('included'),'feature_name']),set(FEATURES))
        self.assertFalse({REAL,SHIP_DATE,SCHEDULED,'Order Id','Customer Id','Late_delivery_risk','delay_days','signed_delay','Delivery Status','Order Status'} & set(FEATURES))
        self.assertEqual(self.o[FEATURES].isna().sum().sum(),0)
        e=json.loads((OUT/'experiment_manifest.json').read_text(encoding='utf-8'))
        self.assertFalse(e['test_evaluated'])
        self.assertFalse(self.manifest['test_evaluated'])
        self.assertEqual(len({x['validation_order_ids_sha256'] for x in e['models']}),1)
        self.assertEqual({x['fitted_training_rows'] for x in e['models']},{self.manifest['partitions']['train']['n']})

    def test_train_only_preprocessing_unknown_categories(self):
        train=pd.DataFrame({**{c:['a','a','b'] for c in CATEGORICAL},**{c:[1.,2.,3.] for c in NUMERICAL}})
        val=pd.DataFrame({**{c:['FUTURE_ONLY'] for c in CATEGORICAL},**{c:[1000.] for c in NUMERICAL}})
        p=preprocessing().fit(train)
        med=p.named_transformers_['num'].named_steps['impute'].statistics_.copy()
        with warnings.catch_warnings():
            warnings.simplefilter('ignore'); result=p.transform(val)
        self.assertTrue(np.isfinite(result.data).all())
        np.testing.assert_array_equal(med,p.named_transformers_['num'].named_steps['impute'].statistics_)
        self.assertTrue(all('FUTURE_ONLY' not in cats for cats in p.named_transformers_['cat'].named_steps['onehot'].categories_))

    def test_conflicting_orders_and_duplicate_items_rejected(self):
        cols=['Order Id','Order Item Id',*__import__('scripts.dataco_mining.run_mining',fromlist=['ORDER_FIELDS']).ORDER_FIELDS,
            'Product Card Id','Category Id','Order Item Quantity','Sales','Order Item Discount','Order Item Total']
        d=pd.read_csv(SOURCE,usecols=cols,nrows=1,dtype={'Sales':str,'Order Item Discount':str,'Order Item Total':str})
        bad=pd.concat([d,d],ignore_index=True)
        with self.assertRaisesRegex(ValueError,'duplicated'):validate_orders(bad)
        bad.loc[1,'Order Item Id']=int(d['Order Item Id'].iloc[0])+999999
        bad.loc[1,'Shipping Mode']='CONFLICT'
        with self.assertRaisesRegex(ValueError,'Conflicting'):validate_orders(bad)
        bad.loc[1,'Shipping Mode']=d['Shipping Mode'].iloc[0]
        bad.loc[1,'Sales']='0.000000001'
        result=aggregate(bad)
        from decimal import Decimal
        self.assertEqual(result.recorded_sales.iloc[0],Decimal(d.Sales.iloc[0])+Decimal('0.000000001'))
        self.assertEqual(result.item_count.iloc[0],2)
        self.assertEqual(result.total_quantity.iloc[0],2*d['Order Item Quantity'].iloc[0])

    def test_validation_predictions_and_metrics_independent(self):
        results=pd.read_csv(OUT/'pilot_results.csv')
        wanted=set(self.s.loc[self.s.partition.eq('validation'),'Order Id'])
        train_ids=self.s.loc[self.s.partition.eq('train'),'Order Id']
        train=self.o.set_index('Order Id').loc[train_ids]
        for _,r in results.iterrows():
            f=pd.read_csv(LOCAL/('validation_'+r['model'].lower().replace(' ','_')+'.csv'))
            self.assertEqual(set(f['Order Id']),wanted)
            self.assertEqual(len(f),len(wanted))
            self.assertTrue(np.isfinite(f.select_dtypes(include='number')).all().all())
            y=f.actual.to_numpy(); p=f.prediction.to_numpy()
            if r.direction=='classification':
                tp=((y==1)&(p==1)).sum();tn=((y==0)&(p==0)).sum()
                fp=((y==0)&(p==1)).sum();fn=((y==1)&(p==0)).sum()
                self.assertAlmostEqual(r.accuracy,(tp+tn)/len(y))
                self.assertAlmostEqual(r.f1,2*tp/(2*tp+fp+fn))
                self.assertAlmostEqual(r.balanced_accuracy,(tp/(tp+fn)+tn/(tn+fp))/2)
                self.assertEqual([r.tn,r.fp,r.fn,r.tp],[tn,fp,fn,tp])
                if r['model']=='Majority baseline':self.assertTrue((p==train.Late_delivery_risk.mode().iloc[0]).all())
            else:
                self.assertTrue((p>=0).all())
                self.assertAlmostEqual(r.mae,np.abs(y-p).mean())
                self.assertAlmostEqual(r.rmse,np.sqrt(np.square(y-p).mean()))
                self.assertAlmostEqual(r.r2,1-np.square(y-p).sum()/np.square(y-y.mean()).sum())
                if r['model']=='Mean baseline':np.testing.assert_allclose(p,train.delay_days.mean())

    def test_service_diagnostic_validation_cohort(self):
        wanted=set(self.s.loc[self.s.partition.eq('validation'),'Order Id'])
        test_ids=set(self.s.loc[self.s.partition.eq('test'),'Order Id'])
        files=list(LOCAL.glob('diagnostic_*.csv'))
        self.assertEqual(len(files),6)
        for path in files:
            f=pd.read_csv(path)
            self.assertEqual(set(f['Order Id']),wanted)
            self.assertFalse(set(f['Order Id']) & test_ids)
            self.assertTrue(np.isfinite(f.select_dtypes(include='number')).all().all())
        manifest=json.loads((OUT/'service_diagnostics_manifest.json').read_text())
        self.assertFalse(manifest['test_evaluated'])
        self.assertFalse({'Shipping Mode',SCHEDULED} & set(manifest['without_service_predictors']))


if __name__=='__main__':unittest.main(verbosity=2)
