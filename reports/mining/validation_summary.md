# Official mining acceptance

Status: PASS after actual execution. T00–T13: DONE within the authorized academic mining scope. G1: APPROVED (Classification, Logistic Regression and Random Forest Classifier). Historical Phase 1 pending text is retained unchanged as an audit snapshot.

- 22 tests passed; zero failed or skipped. Command: `C:\Users\Windows\Documents\BI\DataCo_Report_Project\.venv\Scripts\python.exe -m unittest discover -s tests -p test_dataco_*.py -v`; exit code 0. Log: `reports/mining/official_tests.log`.
- Two notebooks executed from first to last code cell in separate fresh kernels using the local `.venv` interpreter: exploration (5 cells, preserved without rewriting) and modeling (6 cells, saved with actual outputs).
- 37 PNG files decoded successfully, with exact paths, English titles/captions and proposed sections in `figure_catalog.csv` and `Chapter6_Insertion_Guide.md`. 21 source tables are cataloged.
- Eight frozen estimators/baselines share the exact 12,580 final-test Order Id values. All final-test metric definitions, including tied-score AUC and AP, are independently recalculated by the tests; prediction reconciliation is exported in `prediction_reconciliation.csv`.
- Source/cohort/split identity, cancellation/target logic, chronological observation-time purges, allowed features, train-only preprocessing, unknown-category behavior, exact threshold ties, pre-test approval/freeze/open ordering, and refusal to reopen/overwrite the consumed test all passed.
- Frozen saved models reproduce predictions. Full LR and Forest are independently refitted on original training data for reproducibility only; their validation scores match within absolute tolerance 1e-12. No model or threshold was reselected from test results.
- Phase 1 source/code/notebook/results (including all regression exploration) are byte-preserved. Pre-existing user changes and BI/OLAP files remain intact. `official.py` and frozen artifacts remain hash-identical to the pre-test receipt.
- Dependency check passed with exit code 0. No new Phase 2 libraries were required. Package versions are in `official_environment.json`.

The initial saved-service-baseline loader failure was corrected through a compatibility loader, without modifying frozen files or metrics. Local Jupyter/Tornado may emit Windows event-loop or local-kernel transport warnings; completed cells and process exits, rather than absence of stderr, determine acceptance. No unresolved modeling convergence warning remains.

There are no unfinished technical tasks in T07–T13. Limits remain: historical service/calendar patterns; nearly absent Standard Class recall; unverified live booking/label timing; cancellation-conditioned population; no cost-optimal threshold, probability calibration, multi-window uncertainty estimate or prospective deployment evidence. Manual Google Docs insertion and report-wide editing/publication are outside this run. No Git mutation or Google Docs write occurred in Phase 2.
