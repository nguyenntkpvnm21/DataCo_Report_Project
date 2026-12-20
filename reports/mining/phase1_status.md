# Phase 1 acceptance

T00–T06: DONE after executed pilots, artifact checks, 5 notebook code cells in a fresh kernel, 9 passing acceptance tests and 21 decoded PNG figures. See `phase1_validation.json` and `phase1_tests.log` for actual evidence. G1: PENDING USER/TEAM APPROVAL. T07–T13: TODO.

Checked: source preservation/control reconciliation, one eligible order per row, targets/cancellations, exact decimal aggregation, explicit rejection of conflicts/duplicate items, chronological partition separation, observation-time purges, train-only preprocessing and unknown categories, manifest feature agreement, identical validation IDs, finite predictions, independently recalculated core metrics and train-derived baselines. Existing files preserved, except the deliberate narrow `.gitignore` addition and the two documents replaced by the user-authorized fast-forward pull. No final-test predictions were generated.

All pilots ran successfully. The initial run exposed deprecation warnings; compatibility syntax was updated and the recorded rerun completed. Current model warnings are recorded in `pilot_warnings.json`; constant-target subgroup R² is explicitly undefined. The source dataset and pre-existing modified notebook/status file are unchanged.

Pending: Châu and Nguyên choose the official direction and two algorithms; threshold/cost preferences and deployable feature/label timestamp guarantees remain unestablished. No official training, final test evaluation or final Chapter 6 claim was made.
