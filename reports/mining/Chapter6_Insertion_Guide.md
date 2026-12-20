# Chapter 6 insertion guide

Final structure: six subsections, seven tables and ten selected figures. Supporting experimental figures remain technical evidence.

## Figure 6.1: Eligible-order class distribution

Path: `reports/mining/figures/target_classes.png`
Section: 6.1
Caption: The descriptive cohort contains 36,048 late and 26,849 non-late orders; no severe imbalance is present.

## Figure 6.2: Non-negative delay distribution

Path: `reports/mining/figures/delay_days.png`
Section: 6.1
Caption: Regression exploration is retained: 42.69% zero delay and a 0–4-day range; this is not the selected official target.

## Figure 6.3: Validation threshold tradeoffs: lr_full

Path: `reports/mining/figures/validation_threshold_lr_full.png`
Section: 6.4
Caption: Precision, recall, balanced accuracy, false positives and false negatives across validation thresholds; dashed line is the locked operating point.

## Figure 6.4: Final-test confusion matrix: lr_full

Path: `reports/mining/figures/final_cm_lr_full.png`
Section: 6.4
Caption: Identical 12,580 held-out orders at the validation-selected threshold. Counts are exact; rows are actual labels and columns are predictions.

## Figure 6.5: Validation threshold tradeoffs: rf_full

Path: `reports/mining/figures/validation_threshold_rf_full.png`
Section: 6.5
Caption: Precision, recall, balanced accuracy, false positives and false negatives across validation thresholds; dashed line is the locked operating point.

## Figure 6.6: Final-test confusion matrix: rf_full

Path: `reports/mining/figures/final_cm_rf_full.png`
Section: 6.5
Caption: Identical 12,580 held-out orders at the validation-selected threshold. Counts are exact; rows are actual labels and columns are predictions.

## Figure 6.7: Final-test ROC comparison

Path: `reports/mining/figures/final_roc.png`
Section: 6.6
Caption: Frozen official models and both baselines; Forest AUC=0.7787 versus service-only AUC=0.7443.

## Figure 6.8: Final-test feature-set ablation

Path: `reports/mining/figures/final_ablation.png`
Section: 6.6
Caption: Both algorithms use Mode only, Full features and Without mode variants. All configurations and thresholds were fixed before test scoring.

## Figure 6.9: Final-test recall by shipping service and market

Path: `reports/mining/figures/final_error_groups.png`
Section: 6.6
Caption: Subgroup counts and undefined metrics are documented in test_error_analysis.csv; no subgroup was used for post-test tuning.

## Figure 6.10: Training Same Day label pattern

Path: `reports/mining/figures/train_same_day_hour_pattern.png`
Section: 6.6
Caption: All 2,163 training Same Day shipments occur exactly 12 hours after placement; calendar-day labels switch at noon. This is a data-pattern limitation, not a causal finding.

## Seven report tables

| report_table | title | section | path |
|---|---|---|---|
| 6.1000 | Classification and Regression validation pilots | 6.1000 | reports/mining/pilot_results.csv |
| 6.2000 | Source-to-order preparation and cohort exclusions | 6.2000 | reports/mining/cohort_summary.csv |
| 6.3000 | Chronological partitions and boundary exclusions | 6.3000 | reports/mining/split_summary.csv |
| 6.4000 | Validation operating points | 6.3000 | reports/mining/official_validation_metrics.csv |
| 6.5000 | Final-test baseline and full-model comparison | 6.6000 | reports/mining/model_comparison.csv |
| 6.6000 | Final-test algorithm-level ablation | 6.6000 | reports/mining/ablation_comparison.csv |
| 6.7000 | Forest final-test shipping-service errors | 6.6000 | reports/mining/test_error_analysis.csv |

## Supporting figures

- `reports/mining/figures/signed_delay.png`: Descriptive signed differences range from −2 to 4 days.
- `reports/mining/figures/positive_delay.png`: Only this descriptive plot conditions on positive delay; regression training used all eligible orders.
- `reports/mining/figures/delay_boxplot.png`: Signed and non-negative targets retain all observed extreme values.
- `reports/mining/figures/train_numeric_features.png`: Only retained training observations inform predictor-quality assessment.
- `reports/mining/figures/train_shipping_mode.png`: Service classes have distinct sample sizes; rates must be interpreted with their denominators.
- `reports/mining/figures/train_market.png`: Destination coverage in the training period.
- `reports/mining/figures/train_order_region.png`: Regional sample sizes vary; detailed counts are in train_order_region.csv.
- `reports/mining/figures/train_monthly_late_rate.png`: Historical target proportions by order month; no test-driven selection occurred.
- `reports/mining/figures/interpretation_weights_lr_full.png`: Absolute LR coefficients or Forest impurity importances summed by original predictor. These are model sensitivities, not causal effects.
- `reports/mining/figures/interpretation_permutation_lr_full.png`: Average precision decrease over three permutations. Negative values are retained; error bars are repeat standard deviations, not confidence intervals.
- `reports/mining/figures/interpretation_weights_rf_full.png`: Absolute LR coefficients or Forest impurity importances summed by original predictor. These are model sensitivities, not causal effects.
- `reports/mining/figures/interpretation_permutation_rf_full.png`: Average precision decrease over three permutations. Negative values are retained; error bars are repeat standard deviations, not confidence intervals.
- `reports/mining/figures/final_cm_majority.png`: Train-derived baseline evaluated on the same final-test orders as both official models.
- `reports/mining/figures/final_cm_shipping_rate.png`: Train-derived baseline evaluated on the same final-test orders as both official models.
- `reports/mining/figures/final_precision_recall.png`: Average precision is reported; it is not trapezoidal PR area. Performance depends on the observed late-order prevalence.
- `reports/mining/figures/final_metric_comparison.png`: Comparison includes both baselines and full-feature official models; baseline F1 alone is misleading because it alerts on every order.
- `reports/mining/figures/pilot_roc.png`: Historical validation pilot; retained to explain problem selection. This figure is not a final-test or official regression result.
- `reports/mining/figures/pilot_precision_recall.png`: Historical validation pilot; retained to explain problem selection. This figure is not a final-test or official regression result.
- `reports/mining/figures/pilot_cm_majority_baseline.png`: Historical validation pilot; retained to explain problem selection. This figure is not a final-test or official regression result.
- `reports/mining/figures/pilot_cm_logistic_regression.png`: Historical validation pilot; retained to explain problem selection. This figure is not a final-test or official regression result.
- `reports/mining/figures/pilot_cm_random_forest_classifier.png`: Historical validation pilot; retained to explain problem selection. This figure is not a final-test or official regression result.
- `reports/mining/figures/pilot_residuals_mean_baseline.png`: Historical validation pilot; retained to explain problem selection. This figure is not a final-test or official regression result.
- `reports/mining/figures/pilot_residuals_linear_regression.png`: Historical validation pilot; retained to explain problem selection. This figure is not a final-test or official regression result.
- `reports/mining/figures/pilot_residuals_random_forest_regressor.png`: Historical validation pilot; retained to explain problem selection. This figure is not a final-test or official regression result.
- `reports/mining/figures/pilot_actual_predicted_mean_baseline.png`: Historical validation pilot; retained to explain problem selection. This figure is not a final-test or official regression result.
- `reports/mining/figures/pilot_actual_predicted_linear_regression.png`: Historical validation pilot; retained to explain problem selection. This figure is not a final-test or official regression result.
- `reports/mining/figures/pilot_actual_predicted_random_forest_regressor.png`: Historical validation pilot; retained to explain problem selection. This figure is not a final-test or official regression result.

The supplied Section 6.2 imputation correction is included verbatim in the chapter. No Google Docs content is edited by this generator.
