# Phase 1 reproduction

Use the existing local Windows virtual environment; commands run from repository root:

```powershell
.venv/Scripts/python.exe -m pip install -r requirements-mining.txt
.venv/Scripts/python.exe -m scripts.dataco_mining.run_mining
.venv/Scripts/python.exe -m scripts.dataco_mining.service_diagnostics
.venv/Scripts/python.exe -m scripts.dataco_mining.prepare_review
.venv/Scripts/python.exe -m scripts.dataco_mining.verify_phase1
```

The first command is only needed when dependencies are missing. The pipeline writes mining outputs only, then stops at T06. `prepare_review` assembles the G1 report and read-only notebook from actual outputs. `verify_phase1` executes the exploration notebook in a fresh kernel with the running interpreter, runs acceptance tests, checks images/artifacts and records status. These checks are Phase 1 acceptance, not completion of T12.

Initial inspection used `rg --files`, `Get-Content`, `git status --short`, `git log -5 --oneline`, `git rev-parse HEAD` and `.venv/Scripts/python.exe -m pip list`. Missing dependencies were installed using `.venv/Scripts/python.exe -m pip install scikit-learn matplotlib nbformat nbclient`. The initial pilot ran successfully; a warning-only compatibility cleanup and explicit undefined subgroup R² handling were then applied and the pipeline rerun. No parameter search was performed.

Training uses seed 42, at most two Forest workers, 100 trees, depth 12 and leaf minimum 20; exact estimator parameters and feature names are recorded in `experiment_manifest.json`. No large model binaries are needed for Phase 1. `data/mining` is narrowly ignored: local cohort, IDs and validation predictions can be regenerated. Do not publish those row-level files unnecessarily. No source or existing notebook is overwritten.

Final test must remain reserved until G1 approval and frozen official configurations. T07–T13 have not been started.
