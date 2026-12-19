# Natural Keys Offline Validation and Workbook Reproduction

Use Python and `scripts/requirements-chau-validation.txt`. The current CSV/reference/workbook tools use pandas plus the Python standard library; IPython is required only for executing the baseline notebook. No machine-local Node runtime is required. Run from the repository root:

```powershell
python -X utf8 scripts/chau_validate.py
python -X utf8 scripts/chau_ssas_reference.py
python -X utf8 scripts/chau_update_workbook.py
python -X utf8 scripts/chau_run_notebook.py
python -X utf8 scripts/chau_verify.py
python -X utf8 -m unittest discover -s scripts -p test_chau_ssas_validation.py -v
python -X utf8 scripts/chau_compile_results.py
```

The CSV controls go to reports/naturalkeys_validation; ninety SSAS reference expectations go to reports/ssas_validation. The reference generator also regenerates sql/15_Validate_NaturalKeys_ReadOnly.sql but never executes it. The compiler writes a technical results index, not a report chapter. All these commands are offline and never load/process/deploy a database or cube.

The validation workbook has three required sheets: Q01-Q10 (official contract), Staging Validation (clearly historical DataCoDW observations), SSAS Validation (Natural Keys expectations and evidenced status). Reproduction reads `analysis/business_questions.json`, not a historical Git revision's question definitions. The saved-observation file is a transcription of named existing images; it must not contain invented observations. Reference regeneration does not overwrite it.

To reconstruct a separate workbook from a tracked base without touching current work:

```powershell
python -X utf8 scripts/chau_update_workbook.py --base-revision HEAD --output "$env:TEMP/DataCo_validation_rebuilt.xlsx"
```

The updater preserves every unrelated ZIP part, formulas and retained staging observations; checks enforce the whole required-sheet/header/expected-value contract. Existing non-image runtime results cause a review stop rather than being overwritten. `excel/DataCo_OLAP_Analysis.xlsx` and the preprocessing workbook are read-only inputs, never updater targets.

For fresh read-only warehouse or cube checks, use sql/15_Validate_NaturalKeys_ReadOnly.sql, scripts/chau_capture_ssas.ps1 and the official SSAS guide on a working authenticated instance. Keep runtime observations separate from saved images and offline references. No ETL is performed by validation tools.

Historical DataCoDW first-run evidence remains in reports/validation/ssis_acceptance/. Its repeat-run criterion accepts operator confirmation without any second-run artifact; post-repeat data was not independently verified. Optional offline recheck: `python -X utf8 scripts/ssis_acceptance.py --verify-stored`. This does not validate the Natural Keys implementation. Historical finalization is retired so it cannot restore superseded business rules.
