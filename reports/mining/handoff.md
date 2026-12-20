# Mining technical handoff

Start with `REPRODUCIBILITY.md`. Artifact-only verification needs Python's standard library and the supplied anonymized predictions; independent reproduction needs Python 3.13, the pinned environment and exact clean CSV. Original evaluation settings, receipts, metrics, probability outputs and all 37 figures are unchanged.

The official models are Logistic Regression and Random Forest Classifier. Majority and Shipping Mode-only baselines and both algorithm-level feature ablations remain part of the eight-configuration comparison. Regression is historical problem-selection evidence, not an additional official model task. The test has already been consumed; no new test tuning is performed.

Chapter 6 now follows six report subsections. `Chapter6_Insertion_Guide.md` identifies the seven report tables and ten selected figures; the remaining images are supporting technical artifacts. The corrected training-only missing-value/imputation statement is included verbatim in Section 6.2.

Key files:

- `Chapter6_Evidence.md`, `Chapter6_Insertion_Guide.md`, `figure_catalog.csv`, `table_catalog.csv`.
- `official_frozen_config.json`, `official_freeze_receipt.json`, `test_open_receipt.json`, `final_metrics.json`.
- `model_comparison.csv`, `ablation_comparison.csv`, `incremental_feature_value.csv`, `test_error_analysis.csv`.
- `predictions/test_anonymized.csv`, `predictions/validation_anonymized.csv` and `provenance/prediction_provenance.json`.
- `provenance/accepted_evidence.json`, `phase2_start_snapshot.json`, `provenance/approved_changes.json`.
- `remediation/`: current audit, test, artifact-verification and isolated-reproduction results.
- `scripts/dataco_mining/artifact_verify.py`, `reproduce.py`, `historical_integrity.py`, `write_chapter6.py` and the unchanged original experimental definitions.

Original source/cohort/split IDs, unsafe serialized models, virtual environments, session records and transactional datasets are excluded from the clean ZIP. The nontransactional field dictionary is included. Full source/protocol checks are separated from the checks possible with public artifacts alone.

The modest incremental predictive value and substantial subgroup limitations remain explicit: most signal comes from Shipping Mode and the Same Day/calendar-hour pattern; Standard Class recall is very low. No operational savings, causality or production readiness is claimed.
