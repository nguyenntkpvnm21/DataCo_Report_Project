"""Build the English report, evidence catalog and modeling notebook from actual results."""
import importlib.metadata
import json
import platform
from pathlib import Path
import nbformat
import pandas as pd
from . import official as exp


def markdown_table(frame):
    def cell(x):
        if pd.isna(x):return 'Undefined'
        if isinstance(x,float):return f'{x:.4f}'
        return str(x).replace('|','/')
    return '| '+' | '.join(map(str,frame.columns))+' |\n|'+'|'.join(['---']*len(frame.columns))+'|\n'+'\n'.join(
        '| '+' | '.join(cell(x) for x in row)+' |' for row in frame.itertuples(index=False,name=None))


def evidence_catalog():
    entries=[]
    def add(filename,title,section,caption):
        entries.append({'path':'reports/mining/figures/'+filename+'.png','title':title,'section':section,'caption':caption})
    add('target_classes','Eligible-order class distribution','6.3','The descriptive cohort contains 36,048 late and 26,849 non-late orders; no severe imbalance is present.')
    add('delay_days','Non-negative delay distribution','6.3','Regression exploration is retained: 42.69% zero delay and a 0–4-day range; this is not the selected official target.')
    add('signed_delay','Signed shipping duration deviation','6.3','Descriptive signed differences range from −2 to 4 days.')
    add('positive_delay','Positive shipping duration deviation','6.3','Only this descriptive plot conditions on positive delay; regression training used all eligible orders.')
    add('delay_boxplot','Shipping deviation boxplots','6.3','Signed and non-negative targets retain all observed extreme values.')
    add('train_numeric_features','Training numerical predictor distributions','6.2','Only retained training observations inform predictor-quality assessment.')
    add('train_shipping_mode','Training shipping-service distribution','6.3','Service classes have distinct sample sizes; rates must be interpreted with their denominators.')
    add('train_market','Training market distribution','6.3','Destination coverage in the training period.')
    add('train_order_region','Training region distribution','6.3','Regional sample sizes vary; detailed counts are in train_order_region.csv.')
    add('train_monthly_late_rate','Training monthly late rate','6.3','Historical target proportions by order month; no test-driven selection occurred.')
    for sid,section in [('lr_full','6.5'),('rf_full','6.6')]:
        add('validation_threshold_'+sid,'Validation threshold tradeoffs: '+sid,section,
            'Precision, recall, balanced accuracy, false positives and false negatives across validation thresholds; dashed line is the locked operating point.')
        add('final_cm_'+sid,'Final-test confusion matrix: '+sid,section,
            'Identical 12,580 held-out orders at the validation-selected threshold. Counts are exact; rows are actual labels and columns are predictions.')
        add('interpretation_weights_'+sid,'Grouped fitted-model weights: '+sid,section,
            'Absolute LR coefficients or Forest impurity importances summed by original predictor. These are model sensitivities, not causal effects.')
        add('interpretation_permutation_'+sid,'Validation permutation sensitivity: '+sid,'6.7',
            'Average precision decrease over three permutations. Negative values are retained; error bars are repeat standard deviations, not confidence intervals.')
    for sid in ['majority','shipping_rate']:
        add('final_cm_'+sid,'Final-test baseline confusion matrix: '+sid,'6.7','Train-derived baseline evaluated on the same final-test orders as both official models.')
    add('final_roc','Final-test ROC comparison','6.7','Frozen official models and both baselines; Forest AUC=0.7787 versus service-only AUC=0.7443.')
    add('final_precision_recall','Final-test precision–recall comparison','6.7','Average precision is reported; it is not trapezoidal PR area. Performance depends on the observed late-order prevalence.')
    add('final_metric_comparison','Final-test metric comparison','6.7','Comparison includes both baselines and full-feature official models; baseline F1 alone is misleading because it alerts on every order.')
    add('final_ablation','Final-test feature-set ablation','6.7','Both algorithms use Mode only, Full features and Without mode variants. All configurations and thresholds were fixed before test scoring.')
    add('final_error_groups','Final-test recall by shipping service and market','6.7','Subgroup counts and undefined metrics are documented in test_error_analysis.csv; no subgroup was used for post-test tuning.')
    add('train_same_day_hour_pattern','Training Same Day label pattern','6.7','All 2,163 training Same Day shipments occur exactly 12 hours after placement; calendar-day labels switch at noon. This is a data-pattern limitation, not a causal finding.')
    for suffix in ['roc','precision_recall','cm_majority_baseline','cm_logistic_regression','cm_random_forest_classifier',
                   'residuals_mean_baseline','residuals_linear_regression','residuals_random_forest_regressor',
                   'actual_predicted_mean_baseline','actual_predicted_linear_regression','actual_predicted_random_forest_regressor']:
        add('pilot_'+suffix,'Phase 1 pilot evidence: '+suffix.replace('_',' '),'6.3','Historical validation pilot; retained to explain problem selection. This figure is not a final-test or official regression result.')
    return entries


def write_report():
    frozen=exp.check_freeze();final=exp.read_json(exp.OUT/'final_metrics.json')
    comparison=pd.read_csv(exp.OUT/'model_comparison.csv')
    validation=pd.read_csv(exp.OUT/'official_validation_metrics.csv')
    pilot=pd.read_csv(exp.OUT/'pilot_results.csv')
    splits=pd.read_csv(exp.OUT/'split_summary.csv')
    delay=pd.read_csv(exp.OUT/'delay_summary.csv')
    ablation=pd.read_csv(exp.OUT/'ablation_comparison.csv')
    errors=pd.read_csv(exp.OUT/'test_error_analysis.csv')
    threshold_test=pd.read_csv(exp.OUT/'test_threshold_comparison.csv')
    primary=comparison.loc[comparison.id.isin(['majority','shipping_rate','lr_full','rf_full'])]
    feature_manifest=pd.read_csv(exp.OUT/'feature_manifest.csv')
    feature_manifest['official_scope']='Inherited unchanged at G1; full feature models use included predictors'
    exp.save_csv('official_feature_manifest.csv',feature_manifest)
    selections=validation.loc[validation.id.isin(['lr_full','rf_full','shipping_rate'])]
    text=f'''# CHAPTER 6. DATA MINING

This chapter reports the completed, user-approved classification experiment. Classification with Logistic Regression and Random Forest Classifier was confirmed at G1 on 20 December 2026. Phase 1 regression exploration is retained as evidence of problem selection. The subsection numbering follows the task decomposition and may be aligned with the combined report during compilation. All numerical results below are calculated from repository data and saved predictions.

## 6.1. Prediction Problem and Business Objectives

The objective is to identify historical non-shipping-canceled orders that are likely to exceed their scheduled shipping duration. A prediction is intended at order placement, after shipping service selection and basket completion. The binary target is `Late_delivery_risk`, with 1 denoting late and 0 denoting not late. The source flag agrees with both Delivery Status and a positive difference between recorded actual and scheduled shipping days on every eligible order.

The intended user is an order-operations analyst who reviews an alert queue or ranks orders for investigation. A false positive consumes review capacity on an order that is not late; a false negative leaves a late order without an alert. This experiment measures predictive association, not whether an intervention reduces late shipments. No operational savings or production readiness has been demonstrated. The source describes shipment timestamps and durations; it does not establish the time of confirmed customer receipt.

## 6.2. Order-level Dataset Preparation

The input is the group's existing clean CSV, `data/processed/DataCoSupplyChainDataset_clean.csv`. Its SHA-256 is `{frozen['source_sha256']}`, matching the earlier reference. The original preparation and cleaning were reused rather than repeated. The source dictionary is `data/raw/DescriptionDataCoSupplyChain.csv`; audit and reconciliation evidence is in `input_audit.json`, `source_schema.csv` and `source_reconciliation.csv` under `reports/mining`.

There are 180,519 item records and 53 source columns, representing 65,752 distinct orders. Before aggregation, order attributes were checked for within-order consistency; no conflicts were found. Order Item Id is unique and no exact duplicate source rows exist. Basket quantity is summed; distinct item, product and category counts are calculated within each order. Recorded sales, discounts and after-discount amounts are summed from exact source decimals, without reconstructing net sales or assuming a currency unit. These monetary aggregates remain audit-only because their exact availability in a live booking snapshot is unverified.

Exactly 2,855 Shipping canceled orders are excluded, leaving 62,897 eligible orders, each represented once. Source rows are preserved. Retrospective cancellation exclusion conditions the evaluation population; the model is not automatically applicable to every incoming purchase and never uses future cancellation as a predictor. Financial, warehouse, cube and Chapter 5 artifacts were not changed.

The 13 full-model inputs are: {', '.join('`'+c+'`' for c in exp.FEATURES)}. These capture shipping service, customer segment, transaction type, coarse destination, placement time and basket composition. Their availability at purchase is a semantic assumption supported by booking/basket meaning, not proof from timestamped production field versions. Actual shipping days, shipping timestamp, delivery outcome, target-derived fields, final order status, realized profit, raw identifiers and personal information are excluded. Order Id is kept only in ignored local audit files. Scheduled duration is excluded because it maps exactly to service in training (First Class=1, Same Day=0, Second Class=2, Standard Class=4); quarter is redundant with month. State and city are omitted to limit cardinality. Product/category counts and geographic predictors are correlated; they are retained from the fixed pilot specification and should not be interpreted as independent effects.

The final feature review is `reports/mining/official_feature_manifest.csv`, copied from the unchanged Phase 1 manifest. No feature was added or removed after test results were available.

## 6.3. Exploratory Analysis and Problem Selection

The eligible cohort contains 36,048 late orders (57.31%) and 26,849 not-late orders (42.69%). The ratio is approximately 1.343:1, which does not justify severe-imbalance treatment by itself. No resampling, SMOTE or class weighting was applied. Training-only feature assessment covers missingness, cardinality, distributions, service/scheduled-duration redundancy, and numerical correlations. All selected predictor values are present in the observed cohort; imputation remains in the reusable pipelines for future missing inputs.

For regression, `delay_days=max(actual_shipping_days-scheduled_shipping_days,0)` was evaluated on all eligible orders. Signed differences were also described, without changing the regression population. Non-negative delay has 42.69% mass at zero, mean 0.9274 days, median 1 day, and range 0–4 days; signed delay ranges from −2 to 4 days. No valid extremes were removed.

Table 6.1. Phase 1 validation pilots (fixed threshold 0.5 for classification; columns unused for a direction are undefined).

{markdown_table(pilot[['direction','model','accuracy','balanced_accuracy','f1','roc_auc','mae','rmse','r2']])}

Both candidate directions improved over their respective simple baselines on validation. Regression Forest MAE was 0.6653 days versus 0.7866 for the training-mean baseline, with R²=0.2790; its predictions still had limited severity resolution. Classification offered a directly interpretable risk-review use case and useful discrimination, leading to G1 approval. Classification F1 and regression MAE were not compared as if they measured the same objective. Regression results, residuals, source tables and all Phase 1 files remain unchanged; no further regression tuning or final-test regression evaluation was performed.

## 6.4. Experimental Setup and Evaluation Metrics

Orders are sorted by placement timestamp. The nominal split is approximately 64% train, 16% validation and 20% test, with timestamp ties kept together. A label-observation proxy is `max(shipping timestamp, placement timestamp + recorded actual days) + 1 day`. Outcomes must be strictly earlier than the next partition cutoff. This removes 248 boundary training orders and 247 boundary validation orders while retaining their IDs in the split audit. There is no overlap in Order Id across partitions.

Table 6.2. Retained partitions and boundary exclusions. Validation begins 2017-01-06 17:53; final test begins 2017-07-10 00:38.

{markdown_table(splits[['partition','n','order_min','order_max','late_rate']])}

There is no explicit label-creation timestamp or customer-receipt event. The proxy is conservative for this retrospective simulation and does not establish deployment-valid observation timing. The unchanged split hash is `{frozen['split_sha256']}`. Both official models, both baselines and all ablations use the same 40,006 training orders, 9,816 validation orders and 12,580 test orders. No refit on validation is performed, preserving the probability-to-threshold mapping selected there.

Each fitted pipeline imputes categorical values using training modes and uses sparse one-hot encoding fitted on training only (`min_frequency=30`, `max_categories=40`). Unknown categories use the learned infrequent bucket or an all-zero encoding when none exists. Numerical features use training medians; Logistic Regression additionally uses StandardScaler, whereas Forest does not require scaling. The full models each have 86 encoded columns. Seed 42 and at most two Forest workers bound resources. No additional hyperparameter grid was searched. Exact estimator parameters, encoded names, feature lists, model-file hashes and timings are in `official_frozen_config.json`.

The majority baseline learns the training majority and predicts late for every order. The stronger Shipping Mode-only baseline estimates the training late fraction per service, with the global training fraction as fallback for an unknown service. Mode-only Logistic Regression and Forest variants are also fitted, allowing a controlled comparison within each algorithm family. Removing Shipping Mode leaves the other 12 predictors; scheduled duration remains excluded, so it cannot substitute directly for the removed service variable.

Thresholds are chosen by maximizing validation balanced accuracy, defined as `(late recall + non-late specificity)/2`. All distinct validation score operating points and endpoints are evaluated with ties kept together. Tied objectives rounded to 12 decimal places choose the greatest threshold, yielding fewer alerts. The majority baseline remains at its constant rule. Equal class-rate weighting avoids selecting the all-late majority rule solely because it has a high F1. It is not a monetary cost optimum: no validated FP/FN costs, minimum recall target, or queue-capacity constraint was provided.

Table 6.3. Validation default and selected operating points.

{markdown_table(selections[['id','operating_point','threshold','balanced_accuracy','precision','recall','f1','fp','fn']])}

The LR threshold decreases from 0.5 to 0.47989149: validation false negatives fall from 2,501 to 2,404 while false positives rise from 403 to 430. Forest threshold decreases to 0.46872099: false negatives fall from 2,319 to 2,313 while false positives rise from 402 to 406. Its balanced accuracy increases only from 0.743858 to 0.743930. Thus threshold tuning adds little for Forest; a lower threshold alone does not guarantee a useful recall increase because the score distribution is strongly service-structured. For the service-rate baseline, the selected threshold 0.80048787 produces the same decisions as 0.5 because there are only four service scores; the precise cutpoint is not a calibrated business-risk guarantee.

Reported metrics are accuracy, balanced accuracy, positive-class precision/recall/F1, ROC-AUC and average precision (AP). AP is the recall-increment-weighted precision summary, not trapezoidal PR area. Confusion matrices use [not late, late] ordering. Precision/recall are undefined within subgroups with no predicted/actual positives, and subgroup ROC-AUC is undefined for one-class groups; such subgroup values are blank. All overall evaluation cohorts contain both classes.

Random Forest was selected as the preferred full-feature model using validation balanced accuracy, before final testing. The immutable configuration was frozen at `{frozen['frozen_utc']}` UTC and the separate opening receipt records that all models, feature lists and thresholds were locked before the test frame was scored. Test performance never changed the model selection or operating thresholds. The test may be assessed descriptively after this single locked evaluation; it is now consumed and must not be reused as an untouched tuning holdout.

## 6.5. Official Model 1: Logistic Regression

Logistic Regression models the log-odds of the positive class as an intercept plus a weighted sum of encoded/scaled predictors. It provides a regularized, interpretable linear reference. The installed scikit-learn configuration uses L2 regularization (`alpha=1`), `solver=lbfgs`, `max_iter=1000`, seed 42 and no class weighting. The model converged without recorded training warnings. It was fitted on training only and retains the 13 approved original predictors; coefficients are exported at encoded-column level and grouped by the original predictor for interpretation.

At the locked threshold, final-test LR accuracy is 0.7141, balanced accuracy 0.7382, precision 0.8860, recall 0.5764, F1 0.6985, ROC-AUC 0.7544 and AP 0.8425. Its confusion matrix contains TN=4,817, FP=536, FN=3,061 and TP=4,166. This is a high-precision but incomplete alert queue. Relative to its default 0.5 threshold on the same test cohort, the frozen lower threshold identifies 145 additional late orders and produces 48 additional false alerts. This comparison describes the previously frozen choices and was not used to select a new test threshold.

Large fitted service coefficients reinforce the service structure, but an individual coefficient is conditional on the encoded inputs. The overcomplete regularized one-hot design and correlated geography/basket variables prevent simple causal or independent-effect interpretations. Numerical coefficients are per scaled input, and sums of absolute coefficients are only a descriptive grouping. See the LR confusion, threshold and coefficient/permutation figures listed in the evidence catalog.

## 6.6. Official Model 2: Random Forest Classifier

The Random Forest averages class probabilities from bootstrap-trained decision trees, allowing nonlinear relationships and service–time interactions. It uses 100 trees, maximum depth 12, minimum leaf size 20, `max_features=sqrt`, seed 42 and two workers. Other parameters remain as recorded in the frozen configuration; no class weighting or oversampling is applied. Forest uses the same original full feature set and cohorts as LR, with training-only encoding/imputation and no numerical scaling. No training warnings were recorded.

At threshold 0.46872099, final-test Forest accuracy is 0.7256, balanced accuracy 0.7492, precision 0.8963, recall 0.5907, F1 0.7121, ROC-AUC 0.7787 and AP 0.8546. Its confusion matrix contains TN=4,859, FP=494, FN=2,958 and TP=4,269. It raises 4,763 alerts (37.86% of test orders), of which 89.63% are late, while missing 40.93% of actual late orders. Compared with its frozen default-threshold result, the chosen threshold captures 13 additional late orders for six additional false positives; this is a small effect rather than a major gain from threshold optimization.

On this machine the full LR fit took about {float(primary.loc[primary.id.eq('lr_full'),'fit_seconds'].iloc[0]):.3f} seconds and the full Forest fit about {float(primary.loc[primary.id.eq('rf_full'),'fit_seconds'].iloc[0]):.3f} seconds. Timings are single-run measurements, not general deployment latency benchmarks. Model loading/integrity checks and any future operational data pipeline are not included in core prediction timings. Forest is less transparent than LR and adds maintenance complexity; its benefit should be judged against the service-only baseline as well as the majority baseline.

## 6.7. Model Comparison and Decision Support

Table 6.4. Final-test baselines and full-feature official models at thresholds locked on validation.

{markdown_table(primary[['id','threshold','accuracy','balanced_accuracy','precision','recall','f1','roc_auc','average_precision','fp','fn']])}

The majority rule has the highest F1 (0.7297) among these four, but alerts on every order and creates 5,353 false positives. Its specificity is zero and balanced accuracy is 0.5, so it provides no useful prioritization. Forest was preferred based on validation, and its final-test advantage over LR is consistent across balanced accuracy, discrimination and alert quality. This does not turn the holdout into a new model-selection set.

Table 6.5. Algorithm-level ablation on identical final-test orders.

{markdown_table(ablation[['id','feature_set','balanced_accuracy','precision','recall','f1','roc_auc','average_precision']])}

The service-rate baseline and both algorithm-specific mode-only models produce identical test labels and rankings: balanced accuracy 0.7230 and AUC 0.7443. Full LR increases balanced accuracy by 1.52 percentage points and AUC by 0.0101 over mode-only LR. Full Forest increases balanced accuracy by 2.62 points and AUC by 0.0344 over mode-only Forest. Forest captures 387 additional late orders over the simple service-rate rule (4,269 versus 3,882), for six additional false alerts (494 versus 488). The corresponding recall gain is 5.35 percentage points. These are incremental predictive gains, not measured reductions in late shipments or cost savings. Models without service perform near chance: AUC 0.5234 for LR and 0.5216 for Forest, despite some high-recall operating points.

Validation permutation analysis independently identifies the dominant inputs. Shuffling Shipping Mode reduces Forest validation AUC by a mean 0.2631 and AP by 0.2751. Shuffling order hour reduces AUC by 0.0379 and AP by 0.0221; jointly shuffling the other predictors reduces AUC by 0.0351 and AP by 0.0208. Most individual geography, segment, payment and basket variables have tiny or negative marginal AP decreases. This provides limited evidence of incremental usefulness for those predictors in this experiment. Negative drops are retained as sampling/model sensitivity rather than converted to positive importance. Three-repeat standard deviations are not confidence intervals. Correlations can hide shared information, and marginal permutation can create unusual feature combinations. Service-only scores also create large ties, so gains in AP from adding continuous scores should be read alongside AUC and confusion-matrix improvements.

A particularly strong calendar-boundary pattern limits interpretation. In the 2,163 training Same Day orders, every recorded shipping timestamp is exactly 12 hours after placement. All orders placed before noon have a not-late calendar-day label, whereas all placed from noon onward have a late label. This training-only diagnostic was investigated descriptively after evaluation and did not change the locked models. It suggests a calendar-day definition or data-construction regularity; it does not prove the dataset's provenance or the causal effect of placement hour.

Table 6.6. Forest final-test shipping-service errors and sample sizes.

{markdown_table(errors.loc[errors.id.eq('rf_full')&errors.group_column.eq('Shipping Mode'),['group','n','late_n','tp','fp','fn','tn','precision','recall','roc_auc']])}

Forest detects all 374 late Same Day test orders, consistent with the hour pattern. Of the 387 extra true positives over the service-only rule, 374 are Same Day and only 13 are Standard Class. It misses 2,958 of 2,971 late Standard Class orders, yielding only 0.44% recall in that service group. All final-test false negatives arise there. Thus aggregate recall near 59% conceals a severe service-specific failure. First Class is entirely late in the observed eligible cohort, and Second Class scores discriminate poorly within that service (test AUC about 0.501). Standard Class dominates both volume and missed late orders. For the selected Forest, monthly test recall ranges approximately from 58.45% to 59.92%; this covers one short historical window and does not establish future stability. Detailed Market, Region, Customer Segment, month and delay-group results with sample sizes are retained in `test_error_analysis.csv`. They were not used to retune the models.

The experiment supports a cautious historical risk-review use case: the Forest produces a smaller, high-precision alert queue and modest extra discrimination over service rules. The service-only baseline remains a credible low-complexity alternative when operational simplicity matters. A real deployment decision would require verified booking-time field versions, timely label creation, representative new data, queue-capacity and error-cost requirements, and prospective monitoring. Historical 2015–2018 records, retrospective cancellation filtering, unverified customer-receipt semantics, deterministic service/time patterns, correlated predictors, one validation/test chronology, and uncalibrated probability scores all limit external validity. No repeated time-fold uncertainty estimate or probability calibration experiment was performed. The test is consumed; future tuning requires a new temporal validation/holdout design rather than reusing these test results.

## Reproducibility and evidence

The English evidence notebook is `notebooks/DataCo_Mining_Modeling.ipynb`. It executes from a fresh kernel and displays immutable configurations, saved predictions, independent verification summaries and actual figures; reusable fitting, selection and evaluation logic lives in Python modules. The official source is `scripts/dataco_mining/official.py`; analysis, inference loading, document generation and verification are separate modules. Pipelines and row-level audit IDs/predictions remain local under ignored `data/mining/`. The loader in `predict.py` resolves the service baseline's original `python -m` class serialization name without changing any frozen estimator, parameter, threshold or test result. Loaded predictions and fixed train-only refits are checked against saved outputs. The initial loader test failure and its correction did not trigger retraining, threshold changes or a second model-selection cycle.

Exact configurations and freeze/opening receipts are `official_frozen_config.json`, `official_freeze_receipt.json` and `test_open_receipt.json`. Final metrics are `final_metrics.json`; aggregate model, ablation, threshold and subgroup tables are CSV files. Source, split, cohort, model and prediction hashes enable reconciliation. `validation_summary.md` records actual checks and notebook execution. No source/clean data, prior notebook, BI artifact, Git publication or Google Docs content was changed during Phase 2. Phase 1 pending-status text is historical; the current G1 decision and acceptance status are recorded separately.
'''
    (exp.OUT/'Chapter6_Evidence.md').write_text(text,encoding='utf-8')
    figures=evidence_catalog();exp.save_csv('figure_catalog.csv',pd.DataFrame(figures))
    tables=[('source_reconciliation.csv','6.2','Source control reconciliation'),('cohort_summary.csv','6.2','Before/after order aggregation and cohort exclusions'),
        ('official_feature_manifest.csv','6.2','Official source and derived feature availability review'),
        ('class_distribution.csv','6.3','Eligible class distribution'),('delay_summary.csv','6.3','Both regression target distributions'),
        ('pilot_results.csv','6.3','Historical classification and regression validation pilots'),('service_diagnostics.csv','6.3','Phase 1 service diagnostics'),
        ('split_summary.csv','6.4','Time ranges and boundary exclusions'),('shipping_mode_baseline_training.csv','6.4','Train-only service late probabilities'),
        ('official_validation_metrics.csv','6.4','Validation operating points for all variants'),
        ('model_comparison.csv','6.7','Final-test metrics, counts and timings'),('ablation_comparison.csv','6.7','Final-test algorithm-level feature ablation'),
        ('test_threshold_comparison.csv','6.7','Frozen default versus selected test operating points'),
        ('actual_predicted_summary.csv','6.7','Actual and predicted class counts'),('incremental_feature_value.csv','6.7','Matched incremental validation/test metric deltas'),
        ('encoded_model_weights.csv','6.5–6.7','Signed LR coefficients and Forest importances'),('grouped_model_weights.csv','6.5–6.7','Weights grouped by source feature'),
        ('validation_permutation_importance.csv','6.7','Validation sensitivity of each original feature/group'),
        ('validation_permutation_repeats.csv','6.7','All three permutation-repeat measurements'),
        ('train_same_day_hour_pattern.csv','6.7','Train-only Same Day service/hour pattern'),('test_error_analysis.csv','6.7','Subgroup counts and errors; undefined metrics blank')]
    exp.save_csv('table_catalog.csv',pd.DataFrame([{'path':'reports/mining/'+p,'section':s,'title':t} for p,s,t in tables]))
    lines=['# Chapter 6 figure and table insertion guide','', 'Paths are repository-relative. Captions and proposed sections are provided for manual insertion into the combined report. Every file is generated from actual data or saved predictions.','']
    for number,item in enumerate(figures,1):
        lines.extend([f'## Figure evidence {number}: {item["title"]}', '',f'- Path: `{item["path"]}`',f'- Proposed section: {item["section"]}',f'- Caption: {item["caption"]}',''])
    lines+=['## Tables','',markdown_table(pd.read_csv(exp.OUT/'table_catalog.csv'))]
    (exp.OUT/'Chapter6_Insertion_Guide.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')


def write_notebook():
    nb=nbformat.v4.new_notebook()
    nb.metadata={'kernelspec':{'display_name':'DataCo local venv','language':'python','name':'python3'},'language_info':{'name':'python','version':platform.python_version()}}
    nb.cells=[nbformat.v4.new_markdown_cell('''# DataCo Official Classification — T07–T13

G1 approved Classification with Logistic Regression and Random Forest Classifier. This evidence notebook reads immutable fitted artifacts and actual outputs. It does not tune parameters, refit on test or repeat final-test selection. Reproduction CLI commands are in `reports/mining/handoff.md`. Phase 1 regression remains historical problem-selection evidence.
'''),nbformat.v4.new_code_cell('''from pathlib import Path
import sys, json
import pandas as pd
from IPython.display import display, Markdown, Image
root = next(p for p in [Path.cwd(), *Path.cwd().parents] if (p/'scripts/dataco_mining/official.py').exists())
if str(root) not in sys.path: sys.path.insert(0,str(root))
from scripts.dataco_mining import official as exp
from scripts.dataco_mining.predict import predict_orders
out=root/'reports/mining'
frozen=exp.check_freeze()
print('Interpreter:',sys.executable)
print('G1:',exp.read_json(out/'g1_approval.json')['direction'])
print('Frozen at:',frozen['frozen_utc'])
print('Preferred model selected before test:',frozen['primary_model_selected_on_validation'])
display(pd.read_csv(out/'split_summary.csv'))'''),
        nbformat.v4.new_markdown_cell('## Validation-only operating-point selection'),
        nbformat.v4.new_code_cell('''v=pd.read_csv(out/'official_validation_metrics.csv')
display(v.loc[v.id.isin(['shipping_rate','lr_full','rf_full'])])
for sid in ['lr_full','rf_full']:
    display(Image(filename=str(out/'figures'/f'validation_threshold_{sid}.png')))'''),
        nbformat.v4.new_markdown_cell('## Locked final-test results and ablation'),
        nbformat.v4.new_code_cell('''for filename in ['model_comparison.csv','ablation_comparison.csv','incremental_feature_value.csv','actual_predicted_summary.csv']:
    print(filename);display(pd.read_csv(out/filename))
for name in ['final_cm_lr_full','final_cm_rf_full','final_roc','final_precision_recall','final_metric_comparison','final_ablation']:
    display(Image(filename=str(out/'figures'/f'{name}.png')))'''),
        nbformat.v4.new_markdown_cell('## Validation interpretation and descriptive final-test errors'),
        nbformat.v4.new_code_cell('''display(pd.read_csv(out/'validation_permutation_importance.csv'))
errors=pd.read_csv(out/'test_error_analysis.csv')
display(errors.loc[errors.id.eq('rf_full') & errors.group_column.eq('Shipping Mode')])
display(pd.read_csv(out/'train_same_day_hour_pattern.csv'))
for name in ['interpretation_weights_lr_full','interpretation_weights_rf_full','interpretation_permutation_rf_full','train_same_day_hour_pattern','final_error_groups']:
    display(Image(filename=str(out/'figures'/f'{name}.png')))'''),
        nbformat.v4.new_markdown_cell('## Saved-model interoperability (validation rows only)'),
        nbformat.v4.new_code_cell('''cohort,split,_=exp.load_cohort()
validation=exp.partition(cohort,split,'validation')
pred=predict_orders(validation.iloc[:10])
assert pred.late_probability.between(0,1).all()
# Display aggregate values only; do not expose audit Order Id values.
display(pred.reset_index(drop=True))
print('Frozen artifact integrity: PASS')
display(pd.read_csv(out/'pilot_results.csv').loc[lambda d:d.direction.eq('regression')])'''),
        nbformat.v4.new_markdown_cell('## Complete English Chapter 6 draft'),
        nbformat.v4.new_code_cell("display(Markdown((out/'Chapter6_Evidence.md').read_text(encoding='utf-8')))"),
        nbformat.v4.new_markdown_cell('The final test has been consumed. Future changes require a new reviewed evaluation protocol; do not tune to this holdout.')]
    nbformat.write(nb,exp.ROOT/'notebooks/DataCo_Mining_Modeling.ipynb')


def write_handoff():
    (exp.OUT/'handoff.md').write_text('''# DataCo Mining final handoff

Scope: approved Classification with Logistic Regression and Random Forest Classifier, T07–T13. Current acceptance is in `validation_summary.md` and `official_validation.json`; Phase 1 pending-G1 status is historical. No Git mutation or Google Docs write was performed in Phase 2. The only locally edited pre-existing tracked file from Phase 1 remains the narrow `.gitignore` change; the user's pre-existing modified status/notebook files are preserved.

## Deliverables

- `reports/mining/Chapter6_Evidence.md`: complete English Chapter 6 text with actual tables and limitations.
- `reports/mining/Chapter6_Insertion_Guide.md`, `figure_catalog.csv`, `table_catalog.csv`: exact figure/table paths, captions and proposed report sections.
- `reports/mining/model_comparison.csv`, `final_metrics.json`, `ablation_comparison.csv`, `incremental_feature_value.csv`: actual test results and added feature value.
- `reports/mining/official_frozen_config.json`, freeze/opening receipts and `g1_approval.json`: approval, immutable settings, thresholds, timing and identities.
- `reports/mining/official_validation_metrics.csv`, `threshold_curve_*.csv`: validation selection evidence and precision/recall/FP/FN tradeoffs.
- `reports/mining/test_error_analysis.csv`, `encoded_model_weights.csv`, `grouped_model_weights.csv`, `validation_permutation_*.csv`: error and interpretation evidence.
- `notebooks/DataCo_Mining_Modeling.ipynb`: executed modeling evidence notebook; prior exploration notebook retained unchanged.
- `scripts/dataco_mining/official.py`, `analyze_official.py`, `predict.py`, `write_chapter6.py`, `verify_official.py`: runnable fit/freeze/evaluation, analysis, inference, report generation and acceptance code.
- `tests/test_dataco_official.py` and existing Phase 1 tests: data, leakage, metrics, serialization, threshold/freeze guards and deterministic reproduction checks.
- `requirements-mining-official.txt` plus inherited `requirements-mining.txt`: pinned dependencies; actual environment also recorded in `official_environment.json`.

Ignored local artifacts in `data/mining/`: original Phase 1 cohort/split/predictions, eight frozen `official_models/*.joblib` pipelines, `official_validation_predictions.csv` and `official_test_predictions.csv`. These contain internal audit order IDs; do not publish them unnecessarily. Models are small enough to keep locally and fully reproducible. Use `load_frozen_model` / `predict_orders` from `predict.py` to load artifacts, including the baseline serialized from a module entry point. Only trusted project model files should be loaded.

## Commands and execution

The existing `.venv` was reused and no additional installation was necessary for Phase 2. Five protocol unit tests passed before official training. The executed sequence was:

```powershell
.venv/Scripts/python.exe -m unittest discover -s tests -p test_dataco_official.py -k OfficialUnit -v
.venv/Scripts/python.exe -m scripts.dataco_mining.official train
.venv/Scripts/python.exe -m scripts.dataco_mining.analyze_official validation
.venv/Scripts/python.exe -m scripts.dataco_mining.official evaluate
.venv/Scripts/python.exe -m scripts.dataco_mining.analyze_official final
.venv/Scripts/python.exe -m unittest discover -s tests -p 'test_dataco_*.py' -v
.venv/Scripts/python.exe -m scripts.dataco_mining.write_chapter6
.venv/Scripts/python.exe -m scripts.dataco_mining.verify_official
```

Before evaluating, all 16 validation operating points were independently reconciled (`pretest_validation_check.json`). The test evaluation completed once with exit code 0 (`official_evaluation_run.log`). An initial artifact-loading test exposed the baseline's `__main__` serialization name; the inference loader now resolves it without rewriting frozen models or thresholds. The corrected complete suite passed. A later descriptive analysis of the existing training-only Same Day pattern regenerated report figures; no model fitting or test selection was repeated. Actual final checks and command exit codes are in `official_validation.json`, `official_tests.log` and the final verification run log.

Training/evaluation commands deliberately refuse to overwrite a freeze or reopen test after its receipt exists. For inspection, run only `verify_official`, the notebooks, or analysis/report commands; these reuse fixed results. For an independent full reproduction, use a separate full project-directory copy preserving all recorded Phase 1 files, source data and local cohort/split; the preservation tests require those baseline files, not just the model scripts. Install the pinned requirements in its environment. Keep the split identities unchanged and omit previously generated official model/results/receipt files there. Run the sequence in order. This reproduces an already chosen protocol; it does not create a new untouched test or permit further tuning to its results. Two full official-model train-only refits are already tested against saved validation scores at absolute tolerance 1e-12.

If the cohort/splits must be regenerated, use the existing Phase 1 pipeline in that separate copy and verify the original source, split and cohort hashes before official training. No cleaning rerun or warehouse/SSAS dependency is required.

## Findings, limitations and remaining work

Random Forest was selected before test and achieves test balanced accuracy 74.92%, precision 89.63%, recall 59.07%, AUC 0.7787 and AP 0.8546. Service-only baseline balanced accuracy is 72.30% and AUC 0.7443; extra feature value is modest. Forest finds 387 more late orders than that baseline for six extra false positives, largely through the Same Day noon/calendar pattern. It still misses 2,958 late orders, all Standard Class. These are retrospective associations, not causal or operational improvements.

G1 is resolved. Technical T07–T13 acceptance has no remaining scope dependency once final verification passes. Deployment validity, cancellation conditioning, live feature snapshots, genuine receipt/label timestamps, operational error costs, probability calibration and external generalization remain limitations rather than completed production work. Manual insertion of Chapter 6 into Google Docs, report-wide numbering/style reconciliation, and team publication are outside this authorized technical run. No Chapter 5, Power BI, warehouse, SSIS, SSAS or MDX work was changed.

## Suggested commits (not executed)

1. `Add reproducible order-level mining audit and validation pilots`
2. `Add frozen classification models, service ablation and validation thresholds`
3. `Add verified final mining results and English Chapter 6 evidence`

Review file scope before any publication. Keep taskdecomposition.md local and excluded; row-level data/model artifacts remain ignored unless the team explicitly chooses to share them securely.
''',encoding='utf-8')
    packages=['numpy','pandas','scikit-learn','scipy','matplotlib','joblib','nbformat','nbclient','ipykernel','jupyter-client','ipython','pillow']
    exp.save_json('official_environment.json',{'python':platform.python_version(),
        'packages':{p:importlib.metadata.version(p) for p in packages},'seed':exp.SEED,
        'scope':'Existing .venv reused; no new Phase 2 package installation required'})
    (exp.ROOT/'requirements-mining-official.txt').write_text('-r requirements-mining.txt\n'+''.join(
        f'{p}=={importlib.metadata.version(p)}\n' for p in ['pillow','jupyter-client','ipython']),encoding='utf-8')


def main():
    write_report();write_notebook();write_handoff()
    print('English Chapter 6, evidence catalogs, handoff, dependencies and notebook generated.')


if __name__=='__main__':main()
