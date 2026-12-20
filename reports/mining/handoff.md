# DataCo Mining final handoff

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
