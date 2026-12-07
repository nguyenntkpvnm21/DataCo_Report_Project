# DataCo Validation Run Guide

## Requirements

Use Python with scripts/requirements-chau-validation.txt installed. The checks were tested with Python 3.14, pandas 3.0.6 and openpyxl 3.1.5. IPython runs the notebook. The standalone 32-field acceptance script uses the Python standard library. The workbook updater edits worksheet XML and preserves styles, comments and unrelated workbook parts.

## Retained evidence and acceptance criteria

| Criterion | Basis |
| --- | --- |
| Project build | Successful Development build, retained build.log |
| Data correctness | Verified first-run SQL capture and 32-field fingerprints |
| First complete execution | Operator confirmation: all three Master_ETL tasks succeeded in Visual Studio Development |
| Repeat execution | Operator confirmation: all three tasks succeeded again |
| Data after the repeat | Not independently verified; no separate second-run artifacts retained |

Acceptance is recorded in reports/validation/ssis_acceptance/acceptance_summary.json. The repeat-execution criterion accepts operator confirmation and does not require a second-run image, log, SQL capture, fingerprint or separate provenance file. It must not be interpreted as a comparison of database contents between the two executions.

## Offline reproduction

From the repository root:

```powershell
python -X utf8 scripts/chau_validate.py
python -X utf8 scripts/chau_update_workbook.py
python -X utf8 scripts/chau_run_notebook.py
python -X utf8 scripts/chau_verify.py
```

These commands use the clean CSV and retained first-run evidence. They do not query SQL Server or execute ETL. The workbook refresh uses the recorded acceptance criteria and operator confirmations. The notebook recomputes source controls without changing SQL observations.

The first-run capture is after_run1.json, its exact typed row fingerprints are after_run1_staging_hashes.csv, and the validation results are after_run1_validation.json. Capture timestamps identify SQL observation time, not the start/end of package execution. No execution time is inferred where none was recorded.

## Capture procedure for a separate reproduction

For a new validation of the first-run state, scripts/ssis_capture.ps1 uses Windows authentication and SELECT/CTE queries. It records UTC capture time, input hash, exact decimal values, binary Shipping Mode labels, constraint metadata and fact-reference hashes. Do not overwrite retained evidence.

The 32-field comparison distinguishes NULL from empty, preserves control characters and trailing spaces, and canonicalizes integers, nine-place decimal money and second-resolution timestamps. Rows are matched by Order Item Id. No new capture or ETL execution is required for the accepted handoff.

## Input and repair

The input is UTF-8 clean CSV with 53 columns and CRLF record endings. The SSIS pipeline selects 32 columns. The input SHA-256 is 9b1ec4caaedcfb08a2bcf26864ddb50893e49f1a98634a0bff9f25f03b153652. The exact-path .gitattributes rule pins CRLF in the working tree.

sql/11_Repair_ShippingMode_CRLF.sql removes only terminal CR/LF from the four approved dimension labels in a guarded transaction, preserving surrogate keys and fact references. Repeat execution changes zero labels. See SSIS_Run_Guide.md for package configuration and the fixed-snapshot loading limitations.
