# Mining artifact index

All paths are repository-relative. `artifact_inventory.json` lists public payload files, sizes and hashes. The ZIP adds `HANDOFF_PACKAGE_MANIFEST.json`, including hashes for the dynamic verification receipts excluded from the inventory to avoid self-reference.

| Artifact | Purpose |
|---|---|
| `reports/mining/Chapter6_Evidence.md` | Six-section English chapter with seven tables |
| `reports/mining/Chapter6_Insertion_Guide.md` | Exact ten selected figures and supporting figure captions |
| `reports/mining/figures/` | All 37 accepted experimental images |
| `reports/mining/figure_catalog.csv`, `table_catalog.csv` | Figure and report-table placement |
| `reports/mining/predictions/` | Anonymized validation and test labels, scores and alerts for eight configurations |
| `reports/mining/provenance/` | Accepted evidence, decisions, prediction provenance and exact approved historical transitions |
| `reports/mining/remediation/` | Repository audit, independent reproduction and current acceptance evidence |
| `reports/mining/REPRODUCIBILITY.md` | Data-free verification and isolated full reproduction instructions |
| `scripts/dataco_mining/` | Original experimental definitions and new verification/reproduction/report tools |
| `notebooks/DataCo_Mining_Exploration.ipynb` | Read-only descriptive and pilot evidence |
| `notebooks/DataCo_Mining_Modeling.ipynb` | Read-only official classification evidence and chapter |
| `tests/test_dataco*.py` | Original functional checks and remediation/tamper tests |
| `requirements-mining*.txt` | Historical direct pins and independent environment lock |

The original numerical CSV/JSON results, freeze and test-opening receipts are preserved under `reports/mining/`; their exact protected list is `provenance/accepted_evidence.json`. Original historical session records remain available in Git at `bc05697` and in a separate local archive, outside the clean submission.

Original private cohort/split IDs, internal prediction IDs and fitted model binaries remain ignored under `data/mining/`. The exact transactional clean CSV is needed only for full reproduction; neither it nor model binaries are included in the ZIP. A nontransactional source-field dictionary is included.
