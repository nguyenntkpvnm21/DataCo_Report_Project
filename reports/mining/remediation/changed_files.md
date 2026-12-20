# Remediation file changes

- Added `scripts/dataco_mining/artifact_verify.py`, `reproduce.py`, `historical_integrity.py`, `handoff_tools.py` and `templates/`.
- Updated `write_chapter6.py`, `prepare_review.py`, `verify_phase1.py` and `verify_official.py` for portable read-only review.
- Updated both `notebooks/DataCo_Mining_*.ipynb` and executed them in fresh kernels.
- Added `tests/test_dataco_handoff.py`; updated historical integrity checks and isolated reproduction acceptance in the two existing Mining test files.
- Added `requirements-mining-lock.txt`; retained both original direct-dependency files unchanged.
- Updated Chapter 6, insertion guide, figure/table catalogs, technical handoff, artifact index and validation summary.
- Added `REPRODUCIBILITY.md`, `artifact_inventory.json`, `predictions/`, `provenance/` and `remediation/` under `reports/mining/`.
- Retired 20 session-oriented public records. Their exact paths and historical hashes are recorded in `provenance/approved_changes.json`; original records remain archived outside the repository and in baseline Git history. Technical decisions, original acceptance counts and initial inventory hashes have clean provenance-preserving representations.
- Rebuilt `DataCo_Mining_Handoff.zip` and added its SHA-256 sidecar.

No root README, general status, Warehouse, SSIS, SSAS, Excel OLAP, Power BI or Google Docs content is changed.
