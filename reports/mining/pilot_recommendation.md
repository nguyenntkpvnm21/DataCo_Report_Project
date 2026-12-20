# G1 review — Phase 1 only

T00–T06 were implemented and executed. Acceptance is recorded separately in `phase1_validation.json`. G1 is PENDING user/team approval; T07–T13 are TODO. These are validation pilot results, not official or final-test results.

## Source, cohort and targets

Source: `data/processed/DataCoSupplyChainDataset_clean.csv`. SHA-256: `9b1ec4caaedcfb08a2bcf26864ddb50893e49f1a98634a0bff9f25f03b153652`; matches the previous source fingerprint. All count controls reconcile; the reference late percentage is rounded. One clean CSV version was found. Source remains unchanged.

| metric | actual | reference | match |
|---|---|---|---|
| original_rows | 180519.0000 | 180519.0000 | True |
| original_columns | 53.0000 | 53.0000 | True |
| unique_item_ids | 180519.0000 | 180519.0000 | True |
| distinct_orders | 65752.0000 | 65752.0000 | True |
| distinct_customers | 20652.0000 | 20652.0000 | True |
| distinct_products | 118.0000 | 118.0000 | True |
| shipping_canceled_orders | 2855.0000 | 2855.0000 | True |
| eligible_orders | 62897.0000 | 62897.0000 | True |
| late_orders | 36048.0000 | 36048.0000 | True |
| non_late_orders | 26849.0000 | 26849.0000 | True |
| late_rate_percent | 57.3127 | 57.3100 | True |

Each eligible order has exactly one row. All audited order-level fields are consistent; no arbitrary first-value resolution or silent order removal occurred. Basket quantity is summed, items/products/categories are counted distinctly. Recorded Sales, Order Item Discount and Order Item Total are summed from original decimal strings once per item. No source amounts were recalculated and no currency unit is assumed. Financial fields are audit-only: the static dictionary does not establish their exact snapshot availability at purchase.

Classification target is source `Late_delivery_risk` (1 = late); it matches both Delivery Status and positive duration deviation on eligible orders. Regression uses `delay_days=max(real-scheduled,0)` on all eligible orders, including zero delays. Signed delay is descriptive only. Shipment date differences match recorded actual calendar days; all target consistency counts are zero. This is shipping duration deviation, not verified customer receipt delay.

| target | count | mean | std | skew | zero_n | zero_fraction | 0.0 | 0.25 | 0.5 | 0.75 | 0.9 | 0.95 | 0.99 | 1.0 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| signed_delay | 62897 | 0.5659 | 1.4938 | 0.0312 | 11722 | 0.1864 | -2.0000 | 0.0000 | 1.0000 | 1.0000 | 2.0000 | 3.0000 | 4.0000 | 4.0000 |
| delay_days | 62897 | 0.9274 | 1.0431 | 1.1769 | 26849 | 0.4269 | 0.0000 | 0.0000 | 1.0000 | 1.0000 | 2.0000 | 3.0000 | 4.0000 | 4.0000 |
| positive_delay | 36048 | 1.6181 | 0.8837 | 1.4162 | 0 | 0.0000 | 1.0000 | 1.0000 | 1.0000 | 2.0000 | 3.0000 | 4.0000 | 4.0000 | 4.0000 |

Class imbalance is mild: 57.31% late versus 42.69% not late (ratio approximately 1.343). No SMOTE, resampling or weighting was applied. Non-negative delay has a 42.69% mass at zero, mean 0.9274 days, median 1 day and range 0–4 days. Positive-delay mean is 1.6181 days; signed delay ranges from −2 to 4 days. All valid extremes were retained.

## Features and leakage

The 13 predictors are: `Shipping Mode`, `Customer Segment`, `Type`, `Market`, `Order Region`, `Order Country`, `order_month`, `order_weekday`, `order_hour`, `item_count`, `total_quantity`, `product_count`, `category_count`.

Their purchase-time availability is a documented assumption based on booking/basket semantics, not established historical field-version evidence. This limits deployment claims. Features derive solely within each current order; no full-cohort target encoding, fitting or cross-order statistics are used. The complete source-and-derived feature review is in `feature_manifest.csv`.

Actual duration, shipping timestamp, Delivery Status, targets, final status, realized profits, raw IDs and personal attributes are excluded. Sales/discount values remain audit-only pending stronger availability evidence. Raw order ID is retained locally for reconciliation and split membership only. Fine destination State (1,064 training values) and City (3,495) are excluded. Country has 164 training values and is grouped by training-only OHE (min_frequency=30, max_categories=40); unknown categories are handled. Numerical imputation/scaling and encoding are fitted only on training observations.

Scheduled duration is an exact function of Shipping Mode in training (First Class=1, Same Day=0, Second Class=2, Standard Class=4), so it is excluded as redundant. Quarter is redundant with month. Product count and category count are highly correlated (training correlation 0.9986); both are retained for the fixed pilot basket specification, with no claim of independent effects. Market/region/country also encode related geography. Regularization controls the linear pilot; any simplification must remain within development data after G1.

Training First Class orders are 100% labeled late (6,151 orders), Second Class about 80.05%, Standard Class about 39.98%. These are strong historical associations with service/scheduled-duration rules, not causal service effects. This pattern limits generalization claims. Feature quality, cardinality, numeric summaries/correlations and group tables are all training-only; full-cohort target plots are descriptive audit evidence only.

## Temporal protocol

Nominal chronological 64% train / 16% validation / 20% final test; timestamps tied at cutoffs stay together. Training-to-validation cutoff is 2017-01-06 17:53; validation-to-test cutoff is 2017-07-10 00:38.

Label-observation proxy is `max(shipping timestamp, order timestamp + actual shipping days) + 1 day`. A training outcome must precede validation start strictly, and a validation outcome must precede test start strictly. This purges 248 training and 247 validation orders. Purged training late rate is 64.92%, purged validation late rate 72.06%; retained rates and exact ranges appear below. Purged rows are retained in the local split file, not silently deleted. Both directions use identical retained training and validation orders.

| partition | n | order_min | order_max | late_rate | delay_mean |
|---|---|---|---|---|---|
| train | 40006 | 2015-01-01 00:00:00 | 2017-01-04 17:32:00 | 0.5733 | 0.9273 |
| purged_train | 248 | 2016-12-30 19:07:00 | 2017-01-06 16:50:00 | 0.6492 | 1.2137 |
| validation | 9816 | 2017-01-06 17:53:00 | 2017-07-08 11:51:00 | 0.5650 | 0.9072 |
| purged_validation | 247 | 2017-07-03 02:13:00 | 2017-07-10 00:17:00 | 0.7206 | 1.2915 |
| test | 12580 | 2017-07-10 00:38:00 | 2018-01-31 23:38:00 | 0.5745 | 0.9306 |

Shipping time is dispatch time per dictionary; there is no explicit label creation or customer receipt timestamp. The conservative proxy supports retrospective temporal simulation; a deployment-valid observation process has not been proven. Retrospective cancellation exclusion restricts evaluation to non-shipping-canceled orders; this is not a model for every incoming purchase and future cancellation is never used as a predictor.

The 12,580 final-test orders are reserved. Only required audit counts/distributions and identity hashes were calculated for them. No pilot fit/predict, feature decisions, threshold tuning or problem selection used test performance. Local split IDs and SHA-256 are recorded in `split_manifest.json`.

## Classification pilot (validation only)

| model | accuracy | balanced_accuracy | precision | recall | f1 | roc_auc | average_precision | tn | fp | fn | tp | fit_predict_seconds |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Majority baseline | 0.5650 | 0.5000 | 0.5650 | 1.0000 | 0.7220 | 0.5000 | 0.5650 | 0.0000 | 4270.0000 | 0.0000 | 5546.0000 | 0.2418 |
| Logistic Regression | 0.7042 | 0.7273 | 0.8831 | 0.5490 | 0.6771 | 0.7434 | 0.8324 | 3867.0000 | 403.0000 | 2501.0000 | 3045.0000 | 0.3055 |
| Random Forest Classifier | 0.7228 | 0.7439 | 0.8892 | 0.5819 | 0.7034 | 0.7688 | 0.8456 | 3868.0000 | 402.0000 | 2319.0000 | 3227.0000 | 2.3771 |

Positive class is late; threshold is the fixed default 0.5. Majority baseline learns the training majority and alerts on every validation order. Consequently its recall is 100% and F1 (0.7220) exceeds Logistic Regression (0.6771) and Random Forest (0.7034), but it has zero specificity and 4,270 false positives. F1 alone would therefore be misleading for prioritization.

Random Forest has 402 false positives and 2,319 false negatives, precision 88.92% and recall 58.19%; Logistic Regression has 403 false positives and 2,501 false negatives. Forest balanced accuracy improves by 24.39 percentage points and AP by 0.2806 versus baseline, but misses 41.81% of late orders at this threshold. It offers a smaller, higher precision review queue; it is not comprehensive late-order detection. Threshold/cost tradeoffs remain unresolved without operational preferences. Logistic Regression is easier to explain; Forest supports interactions and improves validation discrimination at greater training cost. No threshold search was performed.

## Regression pilot (validation only)

| model | mae | rmse | r2 | fit_predict_seconds |
|---|---|---|---|---|
| Mean baseline | 0.7866 | 1.0346 | -0.0004 | 0.1539 |
| Linear Regression | 0.6951 | 0.8852 | 0.2676 | 0.4260 |
| Random Forest Regressor | 0.6653 | 0.8783 | 0.2790 | 8.3338 |

Mean baseline is learned from training (0.92731 days), suitable for the RMSE objective; MAE is a complementary measure. All regressors use a predeclared zero lower bound for predictions; none produced negative raw predictions here. No upper clipping is applied. Forest reduces MAE by 15.43% and RMSE by 15.10% relative to mean baseline; Linear Regression reduces MAE by 11.64% and RMSE by 14.44%. Forest explains about 27.9% of validation variance.

| model | group | n | mae | rmse | r2 |
|---|---|---|---|---|---|
| Mean baseline | zero | 4270 | 0.9273 | 0.9273 | undefined |
| Mean baseline | positive | 5546 | 0.6784 | 1.1101 | -0.5959 |
| Mean baseline | large_ge_3_days | 729 | 2.5871 | 2.6349 | -26.7944 |
| Linear Regression | zero | 4270 | 0.7215 | 0.8342 | undefined |
| Linear Regression | positive | 5546 | 0.6748 | 0.9225 | -0.1021 |
| Linear Regression | large_ge_3_days | 729 | 1.5081 | 1.5892 | -9.1101 |
| Random Forest Regressor | zero | 4270 | 0.6930 | 0.8248 | undefined |
| Random Forest Regressor | positive | 5546 | 0.6439 | 0.9174 | -0.0899 |
| Random Forest Regressor | large_ge_3_days | 729 | 1.5154 | 1.5973 | -9.2145 |

Residuals are actual minus predicted days; their distribution and quantiles are in the residual figures and `pilot_residual_summary.csv`. Constant-zero subgroup R² is undefined and left blank rather than forced to zero. For 729 validation orders with delay ≥3 days, Forest MAE remains about 1.5154 days versus baseline 2.5871; severity estimates are still weak. Positive-delay subgroup R² is negative, so the model has limited ability to distinguish severity within actual late orders. These subgroups are diagnostic only; no late-only training occurred.

## Service-rule baseline and ablation

The updated mining review pulled at user request (`3a17497`) emphasizes service-related deterministic patterns. An additional T06 diagnostic learns per-Shipping-Mode late probability and mean delay from training only, then evaluates the same validation orders. A service-only classifier uses a fixed 0.5 threshold. Ablations remove Shipping Mode; scheduled duration was already excluded, so neither service variable is available. The other settings and retained cohorts stay unchanged. No test evaluation or tuning is performed.

| direction | model | accuracy | balanced_accuracy | precision | recall | f1 | roc_auc | average_precision | tn | fp | fn | tp | mae | rmse | r2 | fit_predict_seconds | partition | n_train | n_validation |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| classification | Shipping Mode only baseline | 0.6957 | 0.7199 | 0.8805 | 0.5339 | 0.6647 | 0.7400 | 0.7783 | 3868.0000 | 402.0000 | 2585.0000 | 2961.0000 | undefined | undefined | undefined | undefined | validation | 40006 | 9816 |
| regression | Shipping Mode only baseline | undefined | undefined | undefined | undefined | undefined | undefined | undefined | undefined | undefined | undefined | undefined | 0.6897 | 0.8849 | 0.2681 | undefined | validation | 40006 | 9816 |
| classification | Logistic Regression without service | 0.5640 | 0.5037 | 0.5669 | 0.9674 | 0.7149 | 0.5177 | 0.5772 | 171.0000 | 4099.0000 | 181.0000 | 5365.0000 | undefined | undefined | undefined | 0.3707 | validation | 40006 | 9816 |
| classification | Random Forest Classifier without service | 0.5640 | 0.4999 | 0.5649 | 0.9930 | 0.7202 | 0.5213 | 0.5788 | 29.0000 | 4241.0000 | 39.0000 | 5507.0000 | undefined | undefined | undefined | 2.4550 | validation | 40006 | 9816 |
| regression | Linear Regression without service | undefined | undefined | undefined | undefined | undefined | undefined | undefined | undefined | undefined | undefined | undefined | 0.7867 | 1.0343 | 0.0002 | 0.4235 | validation | 40006 | 9816 |
| regression | Random Forest Regressor without service | undefined | undefined | undefined | undefined | undefined | undefined | undefined | undefined | undefined | undefined | undefined | 0.7889 | 1.0355 | -0.0022 | 9.4228 | validation | 40006 | 9816 |

The service-only classifier already reaches balanced accuracy 71.99% and ROC-AUC 0.7400. Forest adds only about 2.40 percentage points of balanced accuracy and 0.0288 AUC over that stronger baseline. Removing service collapses classification AUC to 0.518–0.521. The service-only regressor reaches RMSE 0.8849 days, close to the full Forest's 0.8783; removing service returns regression nearly to the mean baseline. Thus most predictive signal comes from service/scheduled-duration structure, and incremental value from complex modeling is limited. These are not additional official algorithms. Retain the operational baseline and ablation in final analysis; beating the majority/mean baseline alone does not establish substantial added business value. Regression actual-versus-predicted plots were also generated from saved validation predictions without refitting.

## Recommendation for discussion with Nguyên

Recommend **Classification with Logistic Regression and Random Forest Classifier** for official work, subject to Châu/team confirmation at G1. It supports early risk review and order prioritization, has useful validation discrimination over its own majority baseline, and provides an interpretable linear reference plus a nonlinear model. Regression also beats its own baseline but the zero-heavy 0–4-day target and modest explained variance limit reliable severity estimation. F1 and MAE are different objectives and are not compared numerically across directions.

This is a recommendation, not an approved choice. No official model, final test evaluation, deployment benefit or Chapter 6 final result is claimed. Historical 2015–2018 data, no live booking snapshots, cancellation conditioning, proxy label timing, correlated predictors and the strong service-label pattern all limit external validity. Monetary savings and causal effects have not been measured. One chronological validation window is used; uncertainty across time remains unassessed.

Please discuss the direction and two algorithms with Nguyên and confirm G1 before T07–T13. Current code stops at T06.
