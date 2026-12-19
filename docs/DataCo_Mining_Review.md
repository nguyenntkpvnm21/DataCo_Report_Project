# DataCo Mining Review and Experimental Plan

**Governing task:** December 18, 2026 — Business Analysis & Data Mining  
**Owner:** Châu  
**Scope:** Official early late-delivery classification using Logistic Regression and Random Forest Classifier; both models and Chapter 6 are owned by Châu.

Classification and the two official algorithms are decided. This document records the experimental requirements and clearly distinguishes member-reported exploration from independently reproducible final training/evaluation artifacts, which are still pending.

## 1. Purpose and Responsibilities

The mining component investigates whether information available at the intended prediction time can help anticipate late delivery or the number of days an order is delayed. It complements historical BI analysis but is executed independently in Python using the cleaned DataCo dataset.

### Châu

- Own the entire data mining workflow for both algorithms: dataset preparation, exploratory analysis, feature selection, leakage checks, preliminary experiments, official model training, evaluation and interpretation.
- Complete the selected classification experiment using Logistic Regression and Random Forest Classifier; document exploration of both directions as selection background.
- Prepare the Python source, notebook(s), experimental outputs, tables and figures.
- Write all of Chapter 6 and provide the selected results and limitations for Chapter 7.
- Complete the remaining assigned Chapter 1 content/evidence and contribute to final report compilation.

### Nguyên

- Own the warehouse, SSIS, SSAS and reporting workstreams.
- Complete SSAS Manual, MDX, Excel OLAP PivotTable and Power BI for all Q01–Q10, and write Chapter 5.
- Supply the existing BI reference counts and measure definitions for reconciliation.
- Participate in the target/algorithm decision and review consistency with the BI component and the report.
- Write Chapter 7 using the final BI and data mining findings.

The earlier allocation of one mining algorithm to each member does not apply. Châu does not need to install or run SSIS/SSAS to complete data mining.

## 2. Source Data and Order-Level Dataset

Use the project's `DataCoSupplyChainDataset_clean.csv`, derived from the single original transactional dataset `DataCoSupplyChainDataset.csv`. Use `DescriptionDataCoSupplyChain.csv` for field interpretation. Do not use the auxiliary website access logs.

The source contains 180,519 order-item records and 65,752 distinct Order Id values. The intended mining observation is **one eligible order**, not one order item.

| Historical reference from validated BI results | Count |
| --- | ---: |
| Order items | 180,519 |
| Distinct orders | 65,752 |
| Orders with Delivery Status = Shipping canceled | 2,855 |
| Eligible orders | 62,897 |
| Eligible orders with LateDeliveryRisk = 1 | 36,048 |
| Eligible orders with LateDeliveryRisk = 0 | 26,849 |

The BI counts are reconciliation references, not proof that a final model-ready mining dataset or particular train/test split has already been produced. Recompute the actual counts from the cleaned source and explain any differences.

### Preparation rules

1. Validate the order identifier, and check order-level consistency of dates, shipping mode, scheduled and actual shipping duration, Delivery Status and Late_delivery_risk across items belonging to each order.
2. Record how missing or inconsistent order-level values are treated.
3. Aggregate item-level information to order grain using only information available at the chosen prediction time.
4. Exclude orders whose **Delivery Status = Shipping canceled**. Do not substitute Order Status = CANCELED for this filter.
5. Keep an order identifier for reconciliation and split checks, but exclude it from model features.
6. Verify that the resulting data has one row per order and no order crosses the training and evaluation partitions.

The expected eligible population before additional mining-specific validation is 62,897 orders. Any further exclusion must be documented and justified. The BI reference uses OrderDelivery as a Named Query in the SSAS DSV; this experiment recreates the necessary order-level preparation directly from the cleaned CSV and does not require the live cube.

## 3. Exploratory Alternatives and Official Classification Decision

The exploratory stage considered the following alternatives; only the classification pair is official:

| Direction | Prediction task | Candidate algorithms |
| --- | --- | --- |
| Classification | Predict whether an eligible order is late | Logistic Regression and Random Forest Classifier |
| Regression | Predict the number of days an eligible order is delayed | Linear Regression and Random Forest Regressor |

The team selected Classification for early operational warning, with Logistic Regression and Random Forest Classifier. Regression is exploratory background only; four final models are not required.

Châu reports preliminary exploration on 62,897 eligible orders: Random Forest Classification Balanced Accuracy 74.39%, ROC-AUC 0.769; Random Forest Regression MAE 0.665 days, R-squared 0.279. These are member-reported preliminary results. The corresponding code, split and experiment artifacts have not yet been supplied for independent reproduction; do not describe these as final test results. Task selection is justified by operational usefulness and feasibility, not by directly comparing ROC-AUC with R-squared.

### 3.1. Classification: late-delivery occurrence

Use the validated binary late-delivery label (source field `Late_delivery_risk`) after checking its consistency with recorded and scheduled shipping durations and delivery outcomes. Keep the target definition documented.

The BI reference population has:

- 36,048 late eligible orders (57.31%).
- 26,849 non-late eligible orders (42.69%).

This reference distribution is not severely imbalanced at the overall binary-population level. Recalculate the actual distribution after mining-specific preparation and check it separately in the train/validation/test partitions. Do not apply class weighting or resampling by default without evidence that it is useful.

Review the target distribution over time, by shipping mode and geographical destination, as well as label quality and prediction errors.

### 3.2. Regression: delay duration

Investigate a numerical target measuring the number of days an eligible order is delayed, using the source fields `Days for shipping (real)` and `Days for shipment (scheduled)`.

A candidate definition to evaluate is:

```text
delay_days = max(0, actual_shipping_days - scheduled_shipping_days)
```

Under this definition, orders that meet or beat their scheduled duration have zero delay. It is an exploratory target definition to validate and confirm, not an already measured final result.

Review:

- The minimum, maximum, quantiles and frequency distribution of delay days.
- The proportion of zero-delay and positive-delay orders.
- Whether the duration values and late-delivery label are consistent.
- Any unusually concentrated values, mode-specific patterns or extreme delays.
- The practical meaning of baseline errors and the usefulness of predicting duration.

Keep the population and target definition explicit. Do not silently train only on historically late orders and then present that result as a prediction of delay duration for all eligible orders.

### 3.3. Confirmed decision and remaining experimental specification

Official target: binary Late_delivery_risk for eligible orders. Intended use: early warning using information available at the documented prediction time. Algorithms: Logistic Regression and Random Forest Classifier. Châu owns the complete workflow and Chapter 6; Nguyên reviews integration and supplies BI controls.

Keep the exploratory classification/regression rationale, target construction, common eligible population and fair comparison protocol. Final feature availability, split, model settings, threshold, held-out results and limitations must be evidenced by actual artifacts. Do not select models or tune thresholds on final test labels. Classification and regression metrics are not directly comparable measures of task quality.

## 4. Feature Availability and Leakage Review

### Prediction time

Define the prediction time explicitly before selecting features, for example when the order is placed and its shipping service is known. Every input must be demonstrably available at that time.

### Candidate features

Potential inputs, subject to confirming their availability and order-level aggregation:

- Shipping Mode and scheduled shipping days.
- Order date/time-derived features.
- Market, region and other destination attributes.
- Customer segment and transaction type.
- Order quantity, item composition and other product-mix information.
- Financial/order attributes known at the chosen prediction time.

Avoid assuming a field is available solely because it appears in the historical CSV. Do not construct predictors using future information, including future customer or order statistics.

### Exclude target leakage and unsuitable identifiers

Exclude the following outcomes, target-derived fields and post-delivery information from early-prediction input features:

- Actual shipping duration.
- Actual shipping date or other post-order timestamps.
- Delivery Status.
- Late_delivery_risk.
- The computed delay duration and other target-derived columns.
- Final Order Status, cancellation outcome and other information determined after the prediction time.
- Raw order identifiers and unnecessary personal identifiers.

Outcome fields may be used only for constructing labels, historical eligibility, and post-hoc evaluation; they must not enter the prediction input matrix.

The BI analysis reports a strong association between Shipping Mode and delivery risk, including 100% late among eligible First Class orders in the observed dataset. Shipping mode and scheduled duration are not inherently leakage if known when predicting, but Châu should examine possible data-specific patterns, compare a simple operational baseline, and interpret unusually strong performance cautiously. A Shipping Mode-only baseline and feature-ablation/incremental-value analysis are required to assess the contribution of other features. A baseline does not count as a third official algorithm.

## 5. Exploratory Data Analysis

Document the exploration and the evidence supporting the already selected classification task:

| Review | Evidence |
| --- | --- |
| Order-level preparation | Source rows, distinct orders, canceled orders, aggregation rules and retained population |
| Data quality | Missingness, duplicate/order consistency checks and exclusions |
| Binary target | Class counts, proportions and relevant distributions |
| Delay duration | Frequency distribution, zero-delay proportion and descriptive statistics |
| Predictors | Availability at prediction time, relationships to target and leakage review |
| Preliminary experiments | Appropriate baselines and initial evidence for both prediction directions |
| Direction selection | Justification and agreement on the selected problem and two algorithms |

Save figures or tables showing relevant data distributions and preprocessing before and after the applied steps. Where a transformation is unnecessary, document that decision rather than inventing a before/after improvement.

A baseline is a reference for evaluating models and does not count as a third official algorithm.

## 6. Experimental Setup and Fair Comparison

- Prefer a chronological train/validation/test split based on order date/time, as agreed in the task. If a different split is necessary, justify it and preserve order-level separation.
- Decide the split protocol before final evaluation and use identical held-out orders for both official algorithms.
- Keep final test data separate from exploratory model/threshold selection and tuning.
- Fit encoders, scalers, imputers, feature-selection procedures and other learned transformations using training data only.
- Use appropriate model-specific preprocessing, documenting differences. Use the same target, eligible population, data partitions and feature-availability rules for both models.
- Record the actual configuration, package/library versions, random seeds where applicable, parameters and sample counts.
- Check the actual class distributions after splitting. If classification needs imbalance treatment, apply class weighting or suitable resampling only within the training procedure; do not rebalance the test set.
- Use validation data or appropriate training-only cross-validation for model tuning and threshold selection.

## 7. Official Classification Evaluation

### Logistic Regression and Random Forest Classifier

Official comparison: Logistic Regression and Random Forest Classifier, already selected by the team.

- Include a majority-class baseline and the required Shipping Mode-only baseline; quantify the incremental value of other features.
- Report a confusion matrix, accuracy, balanced accuracy, precision, recall and F1-score.
- Report ROC-AUC and, where relevant, precision-recall AUC/average precision.
- Tune the decision threshold on the validation set only, then evaluate once on held-out test orders; explain false positives and false negatives.
- Use an evaluation procedure that does not allow access to test labels during tuning.

### Exploratory regression background

The preliminary regression findings may explain task selection. They are not the official model comparison or evidence of a completed final regression pipeline. Do not compare numerical ROC-AUC and R-squared values directly.

Report both official algorithms under the same selected task. Include the actual result even if a model performs poorly or fails to improve on the baseline. Do not predefine a performance target or claim that one algorithm wins before the experiment.

## 8. Deliverables and Chapter 6

Châu provides:

- Order-level preparation and validation results, with a documented target and feature list.
- Exploratory analysis and before/after preprocessing figures.
- Preliminary evaluation and rationale for choosing the final direction.
- Runnable Python source file(s), as required by the submission, and supporting notebook(s) or execution documentation.
- Reproducible environment, preprocessing, split, model parameters and evaluation configuration.
- Evaluation metrics, comparative tables, relevant charts and interpretation for both official algorithms.
- The complete Chapter 6.

Chapter 6 follows the agreed report structure:

| Section | Content |
| --- | --- |
| 6.1. Prediction Problem and Target Definition | Target exploration, preliminary classification/regression investigation, selection rationale and eligibility |
| 6.2. Order-level Dataset Preparation | Aggregation, validation, preprocessing, feature availability and leakage prevention |
| 6.3. Experimental Setup and Evaluation Metrics | Split, baseline, preprocessing protocol and metrics for the chosen direction |
| 6.4. Logistic Regression | Configuration, preprocessing, training and held-out evaluation |
| 6.5. Random Forest Classifier | Configuration, training and held-out evaluation |
| 6.6. Model Comparison and Practical Implications | Fair comparison, interpretation, business implications and limitations |

Use Logistic Regression and Random Forest Classifier as the headings of Sections 6.4 and 6.5. Save the source and experimental evidence in the repository and provide the findings to Nguyên for Chapter 7.

## 9. Interpretation and Limitations

Historical associations and predictive performance are not evidence of causation. The scope is an academic BI/data mining experiment, not real-time shipment intervention or production model deployment.

Discuss the observed target and feature distributions, data quality and possible dataset-specific patterns, limits of the temporal or chosen evaluation split, available predictors, and generalizability beyond the observed dataset. Report only conclusions supported by the completed experiment.

## 10. Acceptance Checklist

- [ ] One eligible observation per order, with source and exclusion counts reconciled.
- [ ] Correct cancellation exclusion based on Delivery Status.
- [ ] Binary-class distribution and delay-day distribution investigated.
- [ ] Prediction time, features, and target leakage reviewed.
- [ ] Both agreed directions considered through exploratory analysis and preliminary experiments.
- [x] Team decision confirmed: Classification with Logistic Regression and Random Forest Classifier; final experiments remain pending.
- [ ] Fair, reproducible comparison with a baseline and held-out evaluation.
- [ ] Actual metrics, plots, results, interpretation and limitations supplied.
- [ ] Runnable Python source and supporting experiment artifacts available for submission.
- [ ] Chapter 6 reflects the experiments actually executed.
- [ ] Relevant results delivered for Chapter 7.

These are acceptance requirements, not claims of completed work. The final project contains two official algorithms for the selected direction.
