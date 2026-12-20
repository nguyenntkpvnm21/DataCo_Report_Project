# CHAPTER 6. DATA MINING

This chapter reports the completed, user-approved classification experiment. Classification with Logistic Regression and Random Forest Classifier was confirmed at G1 on 20 December 2026. Phase 1 regression exploration is retained as evidence of problem selection. The subsection numbering follows the task decomposition and may be aligned with the combined report during compilation. All numerical results below are calculated from repository data and saved predictions.

## 6.1. Prediction Problem and Business Objectives

The objective is to identify historical non-shipping-canceled orders that are likely to exceed their scheduled shipping duration. A prediction is intended at order placement, after shipping service selection and basket completion. The binary target is `Late_delivery_risk`, with 1 denoting late and 0 denoting not late. The source flag agrees with both Delivery Status and a positive difference between recorded actual and scheduled shipping days on every eligible order.

The intended user is an order-operations analyst who reviews an alert queue or ranks orders for investigation. A false positive consumes review capacity on an order that is not late; a false negative leaves a late order without an alert. This experiment measures predictive association, not whether an intervention reduces late shipments. No operational savings or production readiness has been demonstrated. The source describes shipment timestamps and durations; it does not establish the time of confirmed customer receipt.

## 6.2. Order-level Dataset Preparation

The input is the group's existing clean CSV, `data/processed/DataCoSupplyChainDataset_clean.csv`. Its SHA-256 is `9b1ec4caaedcfb08a2bcf26864ddb50893e49f1a98634a0bff9f25f03b153652`, matching the earlier reference. The original preparation and cleaning were reused rather than repeated. The source dictionary is `data/raw/DescriptionDataCoSupplyChain.csv`; audit and reconciliation evidence is in `input_audit.json`, `source_schema.csv` and `source_reconciliation.csv` under `reports/mining`.

There are 180,519 item records and 53 source columns, representing 65,752 distinct orders. Before aggregation, order attributes were checked for within-order consistency; no conflicts were found. Order Item Id is unique and no exact duplicate source rows exist. Basket quantity is summed; distinct item, product and category counts are calculated within each order. Recorded sales, discounts and after-discount amounts are summed from exact source decimals, without reconstructing net sales or assuming a currency unit. These monetary aggregates remain audit-only because their exact availability in a live booking snapshot is unverified.

Exactly 2,855 Shipping canceled orders are excluded, leaving 62,897 eligible orders, each represented once. Source rows are preserved. Retrospective cancellation exclusion conditions the evaluation population; the model is not automatically applicable to every incoming purchase and never uses future cancellation as a predictor. Financial, warehouse, cube and Chapter 5 artifacts were not changed.

The 13 full-model inputs are: `Shipping Mode`, `Customer Segment`, `Type`, `Market`, `Order Region`, `Order Country`, `order_month`, `order_weekday`, `order_hour`, `item_count`, `total_quantity`, `product_count`, `category_count`. These capture shipping service, customer segment, transaction type, coarse destination, placement time and basket composition. Their availability at purchase is a semantic assumption supported by booking/basket meaning, not proof from timestamped production field versions. Actual shipping days, shipping timestamp, delivery outcome, target-derived fields, final order status, realized profit, raw identifiers and personal information are excluded. Order Id is kept only in ignored local audit files. Scheduled duration is excluded because it maps exactly to service in training (First Class=1, Same Day=0, Second Class=2, Standard Class=4); quarter is redundant with month. State and city are omitted to limit cardinality. Product/category counts and geographic predictors are correlated; they are retained from the fixed pilot specification and should not be interpreted as independent effects.

The final feature review is `reports/mining/official_feature_manifest.csv`, copied from the unchanged Phase 1 manifest. No feature was added or removed after test results were available.

## 6.3. Exploratory Analysis and Problem Selection

The eligible cohort contains 36,048 late orders (57.31%) and 26,849 not-late orders (42.69%). The ratio is approximately 1.343:1, which does not justify severe-imbalance treatment by itself. No resampling, SMOTE or class weighting was applied. Training-only feature assessment covers missingness, cardinality, distributions, service/scheduled-duration redundancy, and numerical correlations. All selected predictor values are present in the observed cohort; imputation remains in the reusable pipelines for future missing inputs.

For regression, `delay_days=max(actual_shipping_days-scheduled_shipping_days,0)` was evaluated on all eligible orders. Signed differences were also described, without changing the regression population. Non-negative delay has 42.69% mass at zero, mean 0.9274 days, median 1 day, and range 0–4 days; signed delay ranges from −2 to 4 days. No valid extremes were removed.

Table 6.1. Phase 1 validation pilots (fixed threshold 0.5 for classification; columns unused for a direction are undefined).

| direction | model | accuracy | balanced_accuracy | f1 | roc_auc | mae | rmse | r2 |
|---|---|---|---|---|---|---|---|---|
| classification | Majority baseline | 0.5650 | 0.5000 | 0.7220 | 0.5000 | Undefined | Undefined | Undefined |
| classification | Logistic Regression | 0.7042 | 0.7273 | 0.6771 | 0.7434 | Undefined | Undefined | Undefined |
| classification | Random Forest Classifier | 0.7228 | 0.7439 | 0.7034 | 0.7688 | Undefined | Undefined | Undefined |
| regression | Mean baseline | Undefined | Undefined | Undefined | Undefined | 0.7866 | 1.0346 | -0.0004 |
| regression | Linear Regression | Undefined | Undefined | Undefined | Undefined | 0.6951 | 0.8852 | 0.2676 |
| regression | Random Forest Regressor | Undefined | Undefined | Undefined | Undefined | 0.6653 | 0.8783 | 0.2790 |

Both candidate directions improved over their respective simple baselines on validation. Regression Forest MAE was 0.6653 days versus 0.7866 for the training-mean baseline, with R²=0.2790; its predictions still had limited severity resolution. Classification offered a directly interpretable risk-review use case and useful discrimination, leading to G1 approval. Classification F1 and regression MAE were not compared as if they measured the same objective. Regression results, residuals, source tables and all Phase 1 files remain unchanged; no further regression tuning or final-test regression evaluation was performed.

## 6.4. Experimental Setup and Evaluation Metrics

Orders are sorted by placement timestamp. The nominal split is approximately 64% train, 16% validation and 20% test, with timestamp ties kept together. A label-observation proxy is `max(shipping timestamp, placement timestamp + recorded actual days) + 1 day`. Outcomes must be strictly earlier than the next partition cutoff. This removes 248 boundary training orders and 247 boundary validation orders while retaining their IDs in the split audit. There is no overlap in Order Id across partitions.

Table 6.2. Retained partitions and boundary exclusions. Validation begins 2017-01-06 17:53; final test begins 2017-07-10 00:38.

| partition | n | order_min | order_max | late_rate |
|---|---|---|---|---|
| train | 40006 | 2015-01-01 00:00:00 | 2017-01-04 17:32:00 | 0.5733 |
| purged_train | 248 | 2016-12-30 19:07:00 | 2017-01-06 16:50:00 | 0.6492 |
| validation | 9816 | 2017-01-06 17:53:00 | 2017-07-08 11:51:00 | 0.5650 |
| purged_validation | 247 | 2017-07-03 02:13:00 | 2017-07-10 00:17:00 | 0.7206 |
| test | 12580 | 2017-07-10 00:38:00 | 2018-01-31 23:38:00 | 0.5745 |

There is no explicit label-creation timestamp or customer-receipt event. The proxy is conservative for this retrospective simulation and does not establish deployment-valid observation timing. The unchanged split hash is `10aa3017cbae5b262530e70584ff77f19069be9ecc56604a296a8627ccd66a81`. Both official models, both baselines and all ablations use the same 40,006 training orders, 9,816 validation orders and 12,580 test orders. No refit on validation is performed, preserving the probability-to-threshold mapping selected there.

Each fitted pipeline imputes categorical values using training modes and uses sparse one-hot encoding fitted on training only (`min_frequency=30`, `max_categories=40`). Unknown categories use the learned infrequent bucket or an all-zero encoding when none exists. Numerical features use training medians; Logistic Regression additionally uses StandardScaler, whereas Forest does not require scaling. The full models each have 86 encoded columns. Seed 42 and at most two Forest workers bound resources. No additional hyperparameter grid was searched. Exact estimator parameters, encoded names, feature lists, model-file hashes and timings are in `official_frozen_config.json`.

The majority baseline learns the training majority and predicts late for every order. The stronger Shipping Mode-only baseline estimates the training late fraction per service, with the global training fraction as fallback for an unknown service. Mode-only Logistic Regression and Forest variants are also fitted, allowing a controlled comparison within each algorithm family. Removing Shipping Mode leaves the other 12 predictors; scheduled duration remains excluded, so it cannot substitute directly for the removed service variable.

Thresholds are chosen by maximizing validation balanced accuracy, defined as `(late recall + non-late specificity)/2`. All distinct validation score operating points and endpoints are evaluated with ties kept together. Tied objectives rounded to 12 decimal places choose the greatest threshold, yielding fewer alerts. The majority baseline remains at its constant rule. Equal class-rate weighting avoids selecting the all-late majority rule solely because it has a high F1. It is not a monetary cost optimum: no validated FP/FN costs, minimum recall target, or queue-capacity constraint was provided.

Table 6.3. Validation default and selected operating points.

| id | operating_point | threshold | balanced_accuracy | precision | recall | f1 | fp | fn |
|---|---|---|---|---|---|---|---|---|
| shipping_rate | default | 0.5000 | 0.7199 | 0.8805 | 0.5339 | 0.6647 | 402 | 2585 |
| shipping_rate | selected | 0.8005 | 0.7199 | 0.8805 | 0.5339 | 0.6647 | 402 | 2585 |
| lr_full | default | 0.5000 | 0.7273 | 0.8831 | 0.5490 | 0.6771 | 403 | 2501 |
| lr_full | selected | 0.4799 | 0.7329 | 0.8796 | 0.5665 | 0.6892 | 430 | 2404 |
| rf_full | default | 0.5000 | 0.7439 | 0.8892 | 0.5819 | 0.7034 | 402 | 2319 |
| rf_full | selected | 0.4687 | 0.7439 | 0.8884 | 0.5829 | 0.7040 | 406 | 2313 |

The LR threshold decreases from 0.5 to 0.47989149: validation false negatives fall from 2,501 to 2,404 while false positives rise from 403 to 430. Forest threshold decreases to 0.46872099: false negatives fall from 2,319 to 2,313 while false positives rise from 402 to 406. Its balanced accuracy increases only from 0.743858 to 0.743930. Thus threshold tuning adds little for Forest; a lower threshold alone does not guarantee a useful recall increase because the score distribution is strongly service-structured. For the service-rate baseline, the selected threshold 0.80048787 produces the same decisions as 0.5 because there are only four service scores; the precise cutpoint is not a calibrated business-risk guarantee.

Reported metrics are accuracy, balanced accuracy, positive-class precision/recall/F1, ROC-AUC and average precision (AP). AP is the recall-increment-weighted precision summary, not trapezoidal PR area. Confusion matrices use [not late, late] ordering. Precision/recall are undefined within subgroups with no predicted/actual positives, and subgroup ROC-AUC is undefined for one-class groups; such subgroup values are blank. All overall evaluation cohorts contain both classes.

Random Forest was selected as the preferred full-feature model using validation balanced accuracy, before final testing. The immutable configuration was frozen at `2026-12-19T18:29:48.732959+00:00` UTC and the separate opening receipt records that all models, feature lists and thresholds were locked before the test frame was scored. Test performance never changed the model selection or operating thresholds. The test may be assessed descriptively after this single locked evaluation; it is now consumed and must not be reused as an untouched tuning holdout.

## 6.5. Official Model 1: Logistic Regression

Logistic Regression models the log-odds of the positive class as an intercept plus a weighted sum of encoded/scaled predictors. It provides a regularized, interpretable linear reference. The installed scikit-learn configuration uses L2 regularization (`alpha=1`), `solver=lbfgs`, `max_iter=1000`, seed 42 and no class weighting. The model converged without recorded training warnings. It was fitted on training only and retains the 13 approved original predictors; coefficients are exported at encoded-column level and grouped by the original predictor for interpretation.

At the locked threshold, final-test LR accuracy is 0.7141, balanced accuracy 0.7382, precision 0.8860, recall 0.5764, F1 0.6985, ROC-AUC 0.7544 and AP 0.8425. Its confusion matrix contains TN=4,817, FP=536, FN=3,061 and TP=4,166. This is a high-precision but incomplete alert queue. Relative to its default 0.5 threshold on the same test cohort, the frozen lower threshold identifies 145 additional late orders and produces 48 additional false alerts. This comparison describes the previously frozen choices and was not used to select a new test threshold.

Large fitted service coefficients reinforce the service structure, but an individual coefficient is conditional on the encoded inputs. The overcomplete regularized one-hot design and correlated geography/basket variables prevent simple causal or independent-effect interpretations. Numerical coefficients are per scaled input, and sums of absolute coefficients are only a descriptive grouping. See the LR confusion, threshold and coefficient/permutation figures listed in the evidence catalog.

## 6.6. Official Model 2: Random Forest Classifier

The Random Forest averages class probabilities from bootstrap-trained decision trees, allowing nonlinear relationships and service–time interactions. It uses 100 trees, maximum depth 12, minimum leaf size 20, `max_features=sqrt`, seed 42 and two workers. Other parameters remain as recorded in the frozen configuration; no class weighting or oversampling is applied. Forest uses the same original full feature set and cohorts as LR, with training-only encoding/imputation and no numerical scaling. No training warnings were recorded.

At threshold 0.46872099, final-test Forest accuracy is 0.7256, balanced accuracy 0.7492, precision 0.8963, recall 0.5907, F1 0.7121, ROC-AUC 0.7787 and AP 0.8546. Its confusion matrix contains TN=4,859, FP=494, FN=2,958 and TP=4,269. It raises 4,763 alerts (37.86% of test orders), of which 89.63% are late, while missing 40.93% of actual late orders. Compared with its frozen default-threshold result, the chosen threshold captures 13 additional late orders for six additional false positives; this is a small effect rather than a major gain from threshold optimization.

On this machine the full LR fit took about 0.372 seconds and the full Forest fit about 2.462 seconds. Timings are single-run measurements, not general deployment latency benchmarks. Model loading/integrity checks and any future operational data pipeline are not included in core prediction timings. Forest is less transparent than LR and adds maintenance complexity; its benefit should be judged against the service-only baseline as well as the majority baseline.

## 6.7. Model Comparison and Decision Support

Table 6.4. Final-test baselines and full-feature official models at thresholds locked on validation.

| id | threshold | accuracy | balanced_accuracy | precision | recall | f1 | roc_auc | average_precision | fp | fn |
|---|---|---|---|---|---|---|---|---|---|---|
| majority | 0.5000 | 0.5745 | 0.5000 | 0.5745 | 1.0000 | 0.7297 | 0.5000 | 0.5745 | 5353 | 0 |
| shipping_rate | 0.8005 | 0.6953 | 0.7230 | 0.8883 | 0.5372 | 0.6695 | 0.7443 | 0.7861 | 488 | 3345 |
| lr_full | 0.4799 | 0.7141 | 0.7382 | 0.8860 | 0.5764 | 0.6985 | 0.7544 | 0.8425 | 536 | 3061 |
| rf_full | 0.4687 | 0.7256 | 0.7492 | 0.8963 | 0.5907 | 0.7121 | 0.7787 | 0.8546 | 494 | 2958 |

The majority rule has the highest F1 (0.7297) among these four, but alerts on every order and creates 5,353 false positives. Its specificity is zero and balanced accuracy is 0.5, so it provides no useful prioritization. Forest was preferred based on validation, and its final-test advantage over LR is consistent across balanced accuracy, discrimination and alert quality. This does not turn the holdout into a new model-selection set.

Table 6.5. Algorithm-level ablation on identical final-test orders.

| id | feature_set | balanced_accuracy | precision | recall | f1 | roc_auc | average_precision |
|---|---|---|---|---|---|---|---|
| lr_mode_only | mode_only | 0.7230 | 0.8883 | 0.5372 | 0.6695 | 0.7443 | 0.7861 |
| lr_full | full | 0.7382 | 0.8860 | 0.5764 | 0.6985 | 0.7544 | 0.8425 |
| lr_without_mode | without_mode | 0.5169 | 0.5934 | 0.4521 | 0.5132 | 0.5234 | 0.5890 |
| rf_mode_only | mode_only | 0.7230 | 0.8883 | 0.5372 | 0.6695 | 0.7443 | 0.7861 |
| rf_full | full | 0.7492 | 0.8963 | 0.5907 | 0.7121 | 0.7787 | 0.8546 |
| rf_without_mode | without_mode | 0.5151 | 0.5862 | 0.6397 | 0.6118 | 0.5216 | 0.5905 |

The service-rate baseline and both algorithm-specific mode-only models produce identical test labels and rankings: balanced accuracy 0.7230 and AUC 0.7443. Full LR increases balanced accuracy by 1.52 percentage points and AUC by 0.0101 over mode-only LR. Full Forest increases balanced accuracy by 2.62 points and AUC by 0.0344 over mode-only Forest. Forest captures 387 additional late orders over the simple service-rate rule (4,269 versus 3,882), for six additional false alerts (494 versus 488). The corresponding recall gain is 5.35 percentage points. These are incremental predictive gains, not measured reductions in late shipments or cost savings. Models without service perform near chance: AUC 0.5234 for LR and 0.5216 for Forest, despite some high-recall operating points.

Validation permutation analysis independently identifies the dominant inputs. Shuffling Shipping Mode reduces Forest validation AUC by a mean 0.2631 and AP by 0.2751. Shuffling order hour reduces AUC by 0.0379 and AP by 0.0221; jointly shuffling the other predictors reduces AUC by 0.0351 and AP by 0.0208. Most individual geography, segment, payment and basket variables have tiny or negative marginal AP decreases. This provides limited evidence of incremental usefulness for those predictors in this experiment. Negative drops are retained as sampling/model sensitivity rather than converted to positive importance. Three-repeat standard deviations are not confidence intervals. Correlations can hide shared information, and marginal permutation can create unusual feature combinations. Service-only scores also create large ties, so gains in AP from adding continuous scores should be read alongside AUC and confusion-matrix improvements.

A particularly strong calendar-boundary pattern limits interpretation. In the 2,163 training Same Day orders, every recorded shipping timestamp is exactly 12 hours after placement. All orders placed before noon have a not-late calendar-day label, whereas all placed from noon onward have a late label. This training-only diagnostic was investigated descriptively after evaluation and did not change the locked models. It suggests a calendar-day definition or data-construction regularity; it does not prove the dataset's provenance or the causal effect of placement hour.

Table 6.6. Forest final-test shipping-service errors and sample sizes.

| group | n | late_n | tp | fp | fn | tn | precision | recall | roc_auc |
|---|---|---|---|---|---|---|---|---|---|
| First Class | 1900 | 1900 | 1900 | 0 | 0 | 0 | 1.0000 | 1.0000 | Undefined |
| Same Day | 702 | 374 | 374 | 0 | 0 | 328 | 1.0000 | 1.0000 | 1.0000 |
| Second Class | 2470 | 1982 | 1982 | 488 | 0 | 0 | 0.8024 | 1.0000 | 0.5010 |
| Standard Class | 7508 | 2971 | 13 | 6 | 2958 | 4531 | 0.6842 | 0.0044 | 0.5194 |

Forest detects all 374 late Same Day test orders, consistent with the hour pattern. Of the 387 extra true positives over the service-only rule, 374 are Same Day and only 13 are Standard Class. It misses 2,958 of 2,971 late Standard Class orders, yielding only 0.44% recall in that service group. All final-test false negatives arise there. Thus aggregate recall near 59% conceals a severe service-specific failure. First Class is entirely late in the observed eligible cohort, and Second Class scores discriminate poorly within that service (test AUC about 0.501). Standard Class dominates both volume and missed late orders. For the selected Forest, monthly test recall ranges approximately from 58.45% to 59.92%; this covers one short historical window and does not establish future stability. Detailed Market, Region, Customer Segment, month and delay-group results with sample sizes are retained in `test_error_analysis.csv`. They were not used to retune the models.

The experiment supports a cautious historical risk-review use case: the Forest produces a smaller, high-precision alert queue and modest extra discrimination over service rules. The service-only baseline remains a credible low-complexity alternative when operational simplicity matters. A real deployment decision would require verified booking-time field versions, timely label creation, representative new data, queue-capacity and error-cost requirements, and prospective monitoring. Historical 2015–2018 records, retrospective cancellation filtering, unverified customer-receipt semantics, deterministic service/time patterns, correlated predictors, one validation/test chronology, and uncalibrated probability scores all limit external validity. No repeated time-fold uncertainty estimate or probability calibration experiment was performed. The test is consumed; future tuning requires a new temporal validation/holdout design rather than reusing these test results.

## Reproducibility and evidence

The English evidence notebook is `notebooks/DataCo_Mining_Modeling.ipynb`. It executes from a fresh kernel and displays immutable configurations, saved predictions, independent verification summaries and actual figures; reusable fitting, selection and evaluation logic lives in Python modules. The official source is `scripts/dataco_mining/official.py`; analysis, inference loading, document generation and verification are separate modules. Pipelines and row-level audit IDs/predictions remain local under ignored `data/mining/`. The loader in `predict.py` resolves the service baseline's original `python -m` class serialization name without changing any frozen estimator, parameter, threshold or test result. Loaded predictions and fixed train-only refits are checked against saved outputs. The initial loader test failure and its correction did not trigger retraining, threshold changes or a second model-selection cycle.

Exact configurations and freeze/opening receipts are `official_frozen_config.json`, `official_freeze_receipt.json` and `test_open_receipt.json`. Final metrics are `final_metrics.json`; aggregate model, ablation, threshold and subgroup tables are CSV files. Source, split, cohort, model and prediction hashes enable reconciliation. `validation_summary.md` records actual checks and notebook execution. No source/clean data, prior notebook, BI artifact, Git publication or Google Docs content was changed during Phase 2. Phase 1 pending-status text is historical; the current G1 decision and acceptance status are recorded separately.
