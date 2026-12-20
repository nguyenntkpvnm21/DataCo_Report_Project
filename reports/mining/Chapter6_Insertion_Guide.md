# Chapter 6 figure and table insertion guide

Paths are repository-relative. Captions and proposed sections are provided for manual insertion into the combined report. Every file is generated from actual data or saved predictions.

## Figure evidence 1: Eligible-order class distribution

- Path: `reports/mining/figures/target_classes.png`
- Proposed section: 6.3
- Caption: The descriptive cohort contains 36,048 late and 26,849 non-late orders; no severe imbalance is present.

## Figure evidence 2: Non-negative delay distribution

- Path: `reports/mining/figures/delay_days.png`
- Proposed section: 6.3
- Caption: Regression exploration is retained: 42.69% zero delay and a 0–4-day range; this is not the selected official target.

## Figure evidence 3: Signed shipping duration deviation

- Path: `reports/mining/figures/signed_delay.png`
- Proposed section: 6.3
- Caption: Descriptive signed differences range from −2 to 4 days.

## Figure evidence 4: Positive shipping duration deviation

- Path: `reports/mining/figures/positive_delay.png`
- Proposed section: 6.3
- Caption: Only this descriptive plot conditions on positive delay; regression training used all eligible orders.

## Figure evidence 5: Shipping deviation boxplots

- Path: `reports/mining/figures/delay_boxplot.png`
- Proposed section: 6.3
- Caption: Signed and non-negative targets retain all observed extreme values.

## Figure evidence 6: Training numerical predictor distributions

- Path: `reports/mining/figures/train_numeric_features.png`
- Proposed section: 6.2
- Caption: Only retained training observations inform predictor-quality assessment.

## Figure evidence 7: Training shipping-service distribution

- Path: `reports/mining/figures/train_shipping_mode.png`
- Proposed section: 6.3
- Caption: Service classes have distinct sample sizes; rates must be interpreted with their denominators.

## Figure evidence 8: Training market distribution

- Path: `reports/mining/figures/train_market.png`
- Proposed section: 6.3
- Caption: Destination coverage in the training period.

## Figure evidence 9: Training region distribution

- Path: `reports/mining/figures/train_order_region.png`
- Proposed section: 6.3
- Caption: Regional sample sizes vary; detailed counts are in train_order_region.csv.

## Figure evidence 10: Training monthly late rate

- Path: `reports/mining/figures/train_monthly_late_rate.png`
- Proposed section: 6.3
- Caption: Historical target proportions by order month; no test-driven selection occurred.

## Figure evidence 11: Validation threshold tradeoffs: lr_full

- Path: `reports/mining/figures/validation_threshold_lr_full.png`
- Proposed section: 6.5
- Caption: Precision, recall, balanced accuracy, false positives and false negatives across validation thresholds; dashed line is the locked operating point.

## Figure evidence 12: Final-test confusion matrix: lr_full

- Path: `reports/mining/figures/final_cm_lr_full.png`
- Proposed section: 6.5
- Caption: Identical 12,580 held-out orders at the validation-selected threshold. Counts are exact; rows are actual labels and columns are predictions.

## Figure evidence 13: Grouped fitted-model weights: lr_full

- Path: `reports/mining/figures/interpretation_weights_lr_full.png`
- Proposed section: 6.5
- Caption: Absolute LR coefficients or Forest impurity importances summed by original predictor. These are model sensitivities, not causal effects.

## Figure evidence 14: Validation permutation sensitivity: lr_full

- Path: `reports/mining/figures/interpretation_permutation_lr_full.png`
- Proposed section: 6.7
- Caption: Average precision decrease over three permutations. Negative values are retained; error bars are repeat standard deviations, not confidence intervals.

## Figure evidence 15: Validation threshold tradeoffs: rf_full

- Path: `reports/mining/figures/validation_threshold_rf_full.png`
- Proposed section: 6.6
- Caption: Precision, recall, balanced accuracy, false positives and false negatives across validation thresholds; dashed line is the locked operating point.

## Figure evidence 16: Final-test confusion matrix: rf_full

- Path: `reports/mining/figures/final_cm_rf_full.png`
- Proposed section: 6.6
- Caption: Identical 12,580 held-out orders at the validation-selected threshold. Counts are exact; rows are actual labels and columns are predictions.

## Figure evidence 17: Grouped fitted-model weights: rf_full

- Path: `reports/mining/figures/interpretation_weights_rf_full.png`
- Proposed section: 6.6
- Caption: Absolute LR coefficients or Forest impurity importances summed by original predictor. These are model sensitivities, not causal effects.

## Figure evidence 18: Validation permutation sensitivity: rf_full

- Path: `reports/mining/figures/interpretation_permutation_rf_full.png`
- Proposed section: 6.7
- Caption: Average precision decrease over three permutations. Negative values are retained; error bars are repeat standard deviations, not confidence intervals.

## Figure evidence 19: Final-test baseline confusion matrix: majority

- Path: `reports/mining/figures/final_cm_majority.png`
- Proposed section: 6.7
- Caption: Train-derived baseline evaluated on the same final-test orders as both official models.

## Figure evidence 20: Final-test baseline confusion matrix: shipping_rate

- Path: `reports/mining/figures/final_cm_shipping_rate.png`
- Proposed section: 6.7
- Caption: Train-derived baseline evaluated on the same final-test orders as both official models.

## Figure evidence 21: Final-test ROC comparison

- Path: `reports/mining/figures/final_roc.png`
- Proposed section: 6.7
- Caption: Frozen official models and both baselines; Forest AUC=0.7787 versus service-only AUC=0.7443.

## Figure evidence 22: Final-test precision–recall comparison

- Path: `reports/mining/figures/final_precision_recall.png`
- Proposed section: 6.7
- Caption: Average precision is reported; it is not trapezoidal PR area. Performance depends on the observed late-order prevalence.

## Figure evidence 23: Final-test metric comparison

- Path: `reports/mining/figures/final_metric_comparison.png`
- Proposed section: 6.7
- Caption: Comparison includes both baselines and full-feature official models; baseline F1 alone is misleading because it alerts on every order.

## Figure evidence 24: Final-test feature-set ablation

- Path: `reports/mining/figures/final_ablation.png`
- Proposed section: 6.7
- Caption: Both algorithms use Mode only, Full features and Without mode variants. All configurations and thresholds were fixed before test scoring.

## Figure evidence 25: Final-test recall by shipping service and market

- Path: `reports/mining/figures/final_error_groups.png`
- Proposed section: 6.7
- Caption: Subgroup counts and undefined metrics are documented in test_error_analysis.csv; no subgroup was used for post-test tuning.

## Figure evidence 26: Training Same Day label pattern

- Path: `reports/mining/figures/train_same_day_hour_pattern.png`
- Proposed section: 6.7
- Caption: All 2,163 training Same Day shipments occur exactly 12 hours after placement; calendar-day labels switch at noon. This is a data-pattern limitation, not a causal finding.

## Figure evidence 27: Phase 1 pilot evidence: roc

- Path: `reports/mining/figures/pilot_roc.png`
- Proposed section: 6.3
- Caption: Historical validation pilot; retained to explain problem selection. This figure is not a final-test or official regression result.

## Figure evidence 28: Phase 1 pilot evidence: precision recall

- Path: `reports/mining/figures/pilot_precision_recall.png`
- Proposed section: 6.3
- Caption: Historical validation pilot; retained to explain problem selection. This figure is not a final-test or official regression result.

## Figure evidence 29: Phase 1 pilot evidence: cm majority baseline

- Path: `reports/mining/figures/pilot_cm_majority_baseline.png`
- Proposed section: 6.3
- Caption: Historical validation pilot; retained to explain problem selection. This figure is not a final-test or official regression result.

## Figure evidence 30: Phase 1 pilot evidence: cm logistic regression

- Path: `reports/mining/figures/pilot_cm_logistic_regression.png`
- Proposed section: 6.3
- Caption: Historical validation pilot; retained to explain problem selection. This figure is not a final-test or official regression result.

## Figure evidence 31: Phase 1 pilot evidence: cm random forest classifier

- Path: `reports/mining/figures/pilot_cm_random_forest_classifier.png`
- Proposed section: 6.3
- Caption: Historical validation pilot; retained to explain problem selection. This figure is not a final-test or official regression result.

## Figure evidence 32: Phase 1 pilot evidence: residuals mean baseline

- Path: `reports/mining/figures/pilot_residuals_mean_baseline.png`
- Proposed section: 6.3
- Caption: Historical validation pilot; retained to explain problem selection. This figure is not a final-test or official regression result.

## Figure evidence 33: Phase 1 pilot evidence: residuals linear regression

- Path: `reports/mining/figures/pilot_residuals_linear_regression.png`
- Proposed section: 6.3
- Caption: Historical validation pilot; retained to explain problem selection. This figure is not a final-test or official regression result.

## Figure evidence 34: Phase 1 pilot evidence: residuals random forest regressor

- Path: `reports/mining/figures/pilot_residuals_random_forest_regressor.png`
- Proposed section: 6.3
- Caption: Historical validation pilot; retained to explain problem selection. This figure is not a final-test or official regression result.

## Figure evidence 35: Phase 1 pilot evidence: actual predicted mean baseline

- Path: `reports/mining/figures/pilot_actual_predicted_mean_baseline.png`
- Proposed section: 6.3
- Caption: Historical validation pilot; retained to explain problem selection. This figure is not a final-test or official regression result.

## Figure evidence 36: Phase 1 pilot evidence: actual predicted linear regression

- Path: `reports/mining/figures/pilot_actual_predicted_linear_regression.png`
- Proposed section: 6.3
- Caption: Historical validation pilot; retained to explain problem selection. This figure is not a final-test or official regression result.

## Figure evidence 37: Phase 1 pilot evidence: actual predicted random forest regressor

- Path: `reports/mining/figures/pilot_actual_predicted_random_forest_regressor.png`
- Proposed section: 6.3
- Caption: Historical validation pilot; retained to explain problem selection. This figure is not a final-test or official regression result.

## Tables

| path | section | title |
|---|---|---|
| reports/mining/source_reconciliation.csv | 6.2 | Source control reconciliation |
| reports/mining/cohort_summary.csv | 6.2 | Before/after order aggregation and cohort exclusions |
| reports/mining/official_feature_manifest.csv | 6.2 | Official source and derived feature availability review |
| reports/mining/class_distribution.csv | 6.3 | Eligible class distribution |
| reports/mining/delay_summary.csv | 6.3 | Both regression target distributions |
| reports/mining/pilot_results.csv | 6.3 | Historical classification and regression validation pilots |
| reports/mining/service_diagnostics.csv | 6.3 | Phase 1 service diagnostics |
| reports/mining/split_summary.csv | 6.4 | Time ranges and boundary exclusions |
| reports/mining/shipping_mode_baseline_training.csv | 6.4 | Train-only service late probabilities |
| reports/mining/official_validation_metrics.csv | 6.4 | Validation operating points for all variants |
| reports/mining/model_comparison.csv | 6.7 | Final-test metrics, counts and timings |
| reports/mining/ablation_comparison.csv | 6.7 | Final-test algorithm-level feature ablation |
| reports/mining/test_threshold_comparison.csv | 6.7 | Frozen default versus selected test operating points |
| reports/mining/actual_predicted_summary.csv | 6.7 | Actual and predicted class counts |
| reports/mining/incremental_feature_value.csv | 6.7 | Matched incremental validation/test metric deltas |
| reports/mining/encoded_model_weights.csv | 6.5–6.7 | Signed LR coefficients and Forest importances |
| reports/mining/grouped_model_weights.csv | 6.5–6.7 | Weights grouped by source feature |
| reports/mining/validation_permutation_importance.csv | 6.7 | Validation sensitivity of each original feature/group |
| reports/mining/validation_permutation_repeats.csv | 6.7 | All three permutation-repeat measurements |
| reports/mining/train_same_day_hour_pattern.csv | 6.7 | Train-only Same Day service/hour pattern |
| reports/mining/test_error_analysis.csv | 6.7 | Subgroup counts and errors; undefined metrics blank |
