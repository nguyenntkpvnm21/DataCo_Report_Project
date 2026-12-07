# Shared Mining Dataset Review

Task 10: BLOCKED for actual acceptance. Tasks 11 and 12: BLOCKED. Independent readiness work is complete. No mining source, shared feature manifest, split IDs, Logistic Regression result or Random Forest result was found in the repository. The current selected interpreter has pandas, openpyxl and IPython; scikit-learn and matplotlib are absent. Those packages were not installed because the agreed shared training cohort does not yet exist.

Do not train an independent Random Forest on an independently invented split. Nguyen owns the shared dataset and Logistic Regression. Chau reviews the common cohort and trains Random Forest after that contract is agreed. No report section or model-comparison claims are drafted.

## Proposed shared manifest (not approved)

| Field | Required definition / review |
| --- | --- |
| Input | Clean CSV SHA-256 9b1ec4caaedcfb08a2bcf26864ddb50893e49f1a98634a0bff9f25f03b153652; commit d0c66bc blob identity |
| Unit | Exactly one row per Order Id after checking order-level attribute consistency |
| Cohort | Exclude Delivery Status=Shipping canceled; CSV currently has 62897 candidate eligible orders before any additional agreed exclusions |
| Target | Late_delivery_risk, positive class 1; current eligible counts late=36048, other=26849 |
| Audit IDs | Preserve Order Id only for cohort/split and prediction reconciliation; never a predictor |
| Timing | Prediction at order placement; document feature availability and label-observation timing |
| Split | Proposed chronological approximately 80/20 by Order Date; record actual cutoff/tie handling, split IDs and their hashes; no common order ID; all training labels observable before evaluation period |
| Validation | Within-train time-aware validation; no test tuning or threshold selection |
| Preprocessing | Imputation, encoding and scaling fit on train only; unknown categorical values handled |
| Common evaluation | Identical held-out order IDs, target convention, positive class and metric definitions for both models |
| Baseline | Majority-class choice learned from train, evaluated on the same test cohort; no test-derived majority predictor |

## Feature availability and aggregation contract

| Candidate | Proposed aggregation / acceptance |
| --- | --- |
| Shipping Mode, scheduled days, transaction type, customer segment, destination path | Must have one value per order; never select first row across a conflict |
| Order month/quarter/weekday/hour | Derive from placement timestamp; year-month chronology retained for splitting |
| Quantity | Sum Order Item Quantity once per item, then group by order |
| Item count | Number of unique Order Item Id; reject duplicate item IDs |
| Distinct products/categories | Count business IDs per order, not first product or number of repeated names |
| Gross Sales, Discount, Sales Value | Sum the respective recorded source fields at item grain; do not recompute net sales; verify availability at purchase |
| Actual shipping days, shipping timestamp, Delivery Status | Prohibited predictor: observed delivery outcome |
| Target or any outcome-derived feature | Prohibited predictor: label leakage |
| Final Order Status and actual profit | Exclude absent evidence that values are known at purchase |
| Personal names, password, email, street address; raw customer/order/item IDs | Exclude from predictors and shared aggregate outputs |

## Acceptance tests for the actual handoff

1. Verify source hash, item uniqueness, one record per order and no conflicting selected order attributes. Reconcile cohort exclusions and class counts against independent CSV controls.
2. Inspect the exact feature-generation code, per-order aggregation and temporal availability. Check prohibited fields and derived leakage, including risk flags under other names.
3. Verify cutoff, no same Order Id in train/test and training-label availability before evaluation begins. Document any boundary purge and its impact on counts/classes.
4. Verify train-only preprocessing and time-aware inner validation. Both models must use the same persisted split manifest, not separately seeded random splits.
5. For Random Forest record seeds, parameters, versions, data/split hashes and probability predictions. Calculate confusion matrix, accuracy, positive-class precision/recall/F1 and ROC-AUC when defined. Undefined metrics must be explained.
6. Recalculate both models' metrics from matched test predictions, compare to a train-defined majority baseline and assess false positives/false negatives. Select thresholds using validation data only.
7. Reproduce actual plots with English labels, retain `.py` plus notebook, and verify a clean rerun before marking DONE. Do not infer causal effects or fabricate savings/production readiness.

Next dependency is Nguyen's actual shared feature/split pipeline and Logistic Regression cohort, followed by a documented group agreement. No message was sent to Nguyen and no existing source was modified.
