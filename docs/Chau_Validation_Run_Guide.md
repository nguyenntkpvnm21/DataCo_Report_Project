# Chau Validation Run Guide

## Environment

Use the existing interpreter from the parent BI directory: `../.venv/Scripts/python.exe`. It has pandas 3.1.2, openpyxl 3.1.5 and IPython. No Python dependency was installed for this work. `scripts/requirements-chau-validation.txt` records dependencies. The notebook runner uses installed IPython directly and captures actual outputs; nbformat/nbclient are not required for its ordinary Python cells.

Workbook value authoring uses the bundled `@oai/artifact-tool` Node runtime. The default module root is `~/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules`; override `ARTIFACT_NODE_MODULES` if the approved runtime is elsewhere. A junction, builder copy, temporary XLSX files and original backups stay under the system temporary directory `bi_chau_validation`. They are not deliverables or repository dependencies. Node must be on PATH. Original workbook content and all unrelated package parts are verified after export.

## Reproduce from repository root

```powershell
../.venv/Scripts/python.exe -X utf8 scripts/chau_validate.py
../.venv/Scripts/python.exe -X utf8 scripts/chau_update_workbook.py
../.venv/Scripts/python.exe -X utf8 scripts/chau_run_notebook.py
```

The first command only reads the agreed CSV, saved workbook and repository evidence, then writes aggregate controls. The second refreshes the explicitly authorized reconciliation cells. It imports/exports values through Artifact Tool, copies only authored values into the original staging worksheet and preserves the Q01-Q10 XML, styles, comments and other package parts. The third executes every notebook code cell and verifies the baseline without writing workbook SQL cells. No command connects to SQL, modifies CSVs, stages files or creates a commit.

`scripts/chau_verify.py` is an additional session preservation/edge-case check. It requires the initial protected-source manifest and original workbook backup in the temporary directory. It intentionally fails if that original audit snapshot is missing; it must not silently create a new baseline after edits. Future sessions may establish a separate pre-change snapshot with the same declared protected scope before editing. Session verification results are saved in `reports/validation/final_checks.json`.

## Environment probe

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/chau_environment_check.ps1
```

The process-only execution policy permits the inspected local probe script without changing persistent policy. It performs one local SQL read-only connection attempt, service/application inventory and SSAS catalog/cube-name schema discovery. It does not inspect unrelated cube data, change services, deploy, create or load databases. Results include real UTC timestamps in `reports/validation/environment.json`. This machine-local diagnostic file is ignored by Git; generate it locally when reproducing the environment probe.

## When authorized DataCoDW becomes available

Run `sql/10_Chau_Validation_ReadOnly.sql` with `sqlcmd -d DataCoDW` on the documented authorized endpoint. Keep full output, run time, endpoint alias, query version and dataset hash. The script is static-checked for read-only statements, but has not been parsed/executed by SQL Server in this environment. Resolve any syntax or schema differences against the actual engine and record them. Never run the creation/load scripts as a side effect of review.

Before importing new SQL values, distinguish recorded historical evidence from newly executed output, confirm identical filters and preserve existing observations. Main-sales, per-mode, FK, trust and rerun checks remain pending until actual evidence is available. Do not infer zero differences from missing output. Exact monetary comparisons require Decimal, not Excel's floating-point arithmetic.

## Preserved sources and scope

Nguyen's existing SQL 01-09, SSIS project/packages and raw/clean CSVs were not changed. `taskdecomposition.md` remains local and ignored; do not stage it. Existing Task 1 specification is preserved including its historical notes. Those notes do not override the newly recorded source hash verification. Report writing and submission are deferred. Chau authorized staging, committing and pushing the reviewed deliverables. Future Git operations still require approval beyond that scope; no pull or configuration change was authorized.
