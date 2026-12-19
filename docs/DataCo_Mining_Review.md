# DataCo Mining Review and Experimental Plan

**Updated:** 2026-12-20  
**Task allocation effective:** 2026-12-18  
**Owner:** Châu  
**Status:** Experimental plan; final target, algorithms and performance results require confirmation from the completed experiment.

## 1. Purpose and Scope

The data mining component complements the DataCo BI project by investigating whether information available before delivery can help predict delivery delay or its severity. This is a Python-based experiment independent of the SQL Server Analysis Services instance.

The final project requires two algorithms. Both must address the same selected prediction formulation and be evaluated on the same held-out data under consistent conditions. This document defines the review and selection process; it does not claim that a model has already been trained, selected or validated.

## 2. Current Responsibility Allocation

The revised task of December 18 supersedes the previous split of Logistic Regression and Random Forest between Nguyên and Châu.

### Châu — Entire Data Mining Workstream

- Review and prepare the cleaned dataset for an order-level experiment.
- Examine data quality, observation grain, order consistency and target distributions.
- Investigate class imbalance and the distribution of delay duration.
- Compare the feasibility of late-delivery occurrence prediction and delay-severity prediction.
- Decide the final target and justify the selected formulation.
- Select, implement and evaluate both machine learning algorithms.
- Document the full preprocessing, feature-selection, training and evaluation procedure.
- Produce Python source files, notebooks, figures, tables and results.
- Write all of Chapter 6 and provide conclusions and limitations for the combined report.

### Nguyên — BI / OLAP Workstream

- Maintain the warehouse, SSIS and SSAS implementation and technical validation.
- Complete SSAS Manual, MDX, Excel PivotTable and Power BI analysis for all ten business questions and document the business analysis in Chapter 5.
- Supply verified warehouse and cube definitions, counts and analysis figures when needed to reconcile the report.
- Review consistency between the historical BI analysis and the mining experiment.
- Nguyên is not assigned a separate mining algorithm or required to run the mining experiments on the SSAS machine.

## 3. Dataset and Observation Grain

Use the cleaned version derived from `DataCoSupplyChainDataset.csv`. The source contains 180,519 order-item records belonging to 65,752 distinct orders. The independent mining dataset must be prepared from the same cleaned source rather than requiring the live OLAP cube.

The intended prediction unit is one order, not one order item.

Before aggregation:

1. Check order identifiers for missing or invalid values.
2. Check that order-level dates, scheduled shipping days, actual shipping days, shipping mode and delivery outcomes are consistent across items belonging to the same order.
3. Document any inconsistencies, how they are handled, and the number of affected orders.
4. Aggregate eligible item-level predictors to order level using only information available at the selected prediction time.
5. Exclude canceled shipments from the late-delivery experiment where the delivery outcome is not meaningful, and record the removal count.
6. Preserve a unique order identifier for traceability, but do not use it as a model predictor.

Do not randomly split item rows from the same order into both training and testing data.

## 4. Target Exploration and Selection

Do not finalize the target solely because one algorithm or one target gives a larger nominal score. First determine which problem is operationally meaningful and can be supported by the observed data.

### Candidate A — Binary late-delivery occurrence

Predict whether an eligible order arrives later than its scheduled shipping duration.

The candidate label is based on the actual and scheduled shipping durations, or the validated delivery label. Cross-check the definitions against each other and explain any discrepancy before using the target.

Review:

- Late and non-late counts and proportions.
- Distribution by year/month, shipping mode and destination.
- Label consistency and missing cases.
- Majority-class and simple operational baselines.
- The costs of false negatives and false positives.

The reported historical cube totals are 62,897 eligible orders, including 36,048 late and 26,849 non-late orders (approximately 57.31% and 42.69%). This is a reference from the historical cube, not a measured distribution of the final mining train/test sets. It does not indicate a severely imbalanced binary population on its own. Recalculate the distribution after all mining-specific eligibility rules, transformations and split decisions.

### Candidate B — Severity of delivery delay

Define a delay in days using actual shipping duration minus scheduled shipping duration.

Possible formulations to consider:

- Numerical regression with a clearly documented signed or nonnegative delay target.
- Multiclass classification using a small number of operationally meaningful delay categories.
- A conditional severity task for late orders only, if the intended operational use and population are explicitly justified.

Do not silently interchange these formulations. For example, a model trained only on historically late orders is not by itself a model that can predict severity for every new order.

Review:

- Minimum, maximum, quantiles and frequency distribution of delay days.
- The number of observations at zero and in each positive-delay range.
- Outliers and possible data-generation patterns.
- The number of observations in each proposed severity class.
- Baseline prediction performance and practical usefulness.

If severity classes are proposed, choose and justify thresholds using operational meaning and training observations, not test performance.

### Decision gate

Châu must document the chosen target, eligible population, prediction time, rationale, and selected two algorithms before final model testing.

A binary classification problem can retain Logistic Regression and Random Forest if the exploration supports that choice. A severity problem requires corresponding multiclass classifiers or regressors; for example, a linear baseline and a tree-ensemble model are possible candidates for regression. These are options, not a new predetermined assignment.

Do not directly compare accuracy for classification with MAE for regression to decide which problem is better.

## 5. Feature Review and Data Leakage

### Prediction time

Specify the exact point at which a prediction would be made, such as when an order is placed and its shipping service is selected. Every feature must be available at that point.

### Candidate features

Potential features, subject to validation against the dataset and prediction time:

- Shipping mode and scheduled shipping duration.
- Order date/time derived features.
- Market, region and destination information.
- Customer segment and transaction type.
- Order size, item quantity and product mix.
- Financial information known at ordering, where its availability is verified.

Review any feature using an order-level aggregate to ensure no outcome or post-delivery field is included.

### Exclude outcome-derived or late-available inputs

- Actual shipping duration.
- Actual shipping date or actual delivery date.
- Delivery Status and any late-delivery-risk target label.
- Calculated delay days, delay categories or other transformations of the target.
- Final order status, cancellation outcome or realized information that is not available at the chosen prediction time.
- Raw order identifiers and personal identifiers that create memorization or privacy risks.

This list refers to model inputs. Outcome fields may be used to construct labels and determine eligibility in the historical data.

Shipping mode and scheduled duration are legitimate predictors only if they are available at the selected prediction time. The historical cube indicates a particularly strong relationship between shipping mode and late-delivery rates (including 100% for eligible First Class orders). Investigate possible deterministic or synthetic patterns, compare simple baselines and consider an ablation without these variables. Do not treat a high model score as evidence of real-world generalization.

## 6. Exploratory Data Analysis

Minimum deliverables before training:

| Review | Required evidence |
| --- | --- |
| Source-to-order aggregation | Record counts, distinct orders and aggregation rules |
| Data quality | Missingness, duplicate order handling, order-level consistency |
| Target distribution | Counts/proportions or delay duration histogram |
| Candidate predictors | Distributions and relationship to the target |
| Imbalance | Class counts overall and by split, where applicable |
| Leakage review | Used and excluded feature lists with rationale |
| Target decision | Chosen formulation and reasons for rejecting alternatives |

Retain useful charts showing the data before and after relevant preprocessing. The report should explain why the selected target and predictors are suitable rather than merely show exported figures.

## 7. Experimental Setup

- Define the train/validation/test procedure before final evaluation.
- Prefer a chronological holdout when the intended use is future-order prediction, provided the data supports meaningful temporal separation. If using a different split, justify that choice.
- Ensure the same order cannot occur in multiple splits. For a non-temporal classification split, consider stratification where feasible.
- Fit imputation, encoding, scaling, feature selection and other learned preprocessing on training data only.
- Perform hyperparameter tuning using training/validation data or cross-validation restricted to the training period.
- Keep the held-out test set separate until the final evaluation.
- Use the same eligible population, target, features (or clearly documented model-specific preprocessing), split and evaluation protocol for both algorithms.
- Record random seeds, package versions, model parameters, thresholds and the final number of samples in each split.

### Handling imbalance

Measure class distributions first rather than applying resampling by default. If imbalance materially affects the selected problem, compare suitable class weighting or training-only resampling and report their effect. Never resample or synthesize the held-out evaluation data.

## 8. Baselines and Evaluation

### For binary classification

- Majority-class baseline; an optional simple shipping-mode/scheduled-duration baseline.
- Confusion matrix.
- Accuracy, balanced accuracy where useful, precision, recall and F1.
- ROC-AUC and, where relevant, precision-recall AUC / average precision.
- A documented decision threshold selected without using the final test set.
- Explain errors and precision–recall tradeoffs in operational terms.

### For multiclass severity classification

- Class distribution and simple baseline.
- Confusion matrix.
- Per-class precision, recall and F1; macro-F1 and accuracy as appropriate.
- Explain whether errors occur between adjacent or substantially different severity categories.

### For regression

- Document the units and meaning of the target.
- A simple baseline such as the training median.
- MAE, RMSE and R² where appropriate.
- Actual-vs-predicted and residual/error plots, including performance for larger delays.
- Explain how well the prediction improves on the baseline in practical units.

Use only metrics relevant to the final formulation. Evaluate both final algorithms on the same held-out observations and report all relevant results, including an unfavorable outcome. Do not precommit to a target accuracy or fabricate improvement.

## 9. Final Model Comparison and Interpretation

The final comparison must report:

| Item | Requirement |
| --- | --- |
| Algorithm choice | Justification for both models and chosen prediction formulation |
| Configuration | Preprocessing and actual model parameters |
| Comparison | Same held-out data and relevant evaluation metrics |
| Baseline | Evidence of whether each model improves on a simple baseline |
| Interpretation | Explain useful patterns, errors and operational implications |
| Limitations | Historical/synthetic data characteristics, available predictors, sampling and generalization |
| Reproducibility | Code, environment, seed, split and results artifacts |

Predictive associations do not demonstrate causation. The historical data and experimental evaluation do not establish production readiness or guarantee operational benefits.

## 10. Deliverables and Report

Châu provides:

- A runnable Python source file or files, as required by the final submission.
- Notebook(s) or other reproducible experiment documentation.
- Data preparation and feature/target definitions.
- Saved exploratory analysis and preprocessing figures.
- Actual model training configuration and evaluation results for two algorithms.
- Comparative tables and suitable evaluation charts.
- Environment/dependency information and execution instructions.
- Complete Chapter 6 and relevant conclusions for the final report.

Chapter 6 can retain its existing report structure:

1. Prediction Problem and Target Definition
2. Order-level Dataset Preparation
3. Experimental Setup and Evaluation Metrics
4. First Selected Algorithm
5. Second Selected Algorithm
6. Model Comparison and Practical Implications

Replace the provisional model headings with the actual selected algorithm names after the experiment design is confirmed. The final report must agree with the code and saved output.

## 11. Acceptance Checklist

- [ ] One observation per eligible order; aggregation and filtering reconciled.
- [ ] Target and prediction time defined consistently.
- [ ] Class imbalance and severity distributions investigated as applicable.
- [ ] Data leakage checks and feature exclusions documented.
- [ ] Final prediction formulation and two algorithms justified.
- [ ] Reproducible preprocessing, split, tuning and baseline procedure.
- [ ] Both algorithms evaluated on identical held-out data.
- [ ] Actual metrics, figures, model comparison and limitations documented.
- [ ] Python source and associated artifacts committed and prepared for submission.
- [ ] Chapter 6 reconciled with the experiment outputs.
- [ ] Report allocation and Git documentation reflect the December 18 task.

No checklist item is considered passed solely because it is listed in this plan.
