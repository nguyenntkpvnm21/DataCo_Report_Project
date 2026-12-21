# Repository Artifact Classification

Current technical authority: the actual SQL/SSIS/SSAS Natural Keys implementation and `analysis/business_questions.json`. Current responsibilities and progress are in `docs/Project_Status.md`. The submission file list is in `docs/Final_Submission_Checklist.md`.

| Path / scope | Classification | Use |
| --- | --- | --- |
| data/raw/, data/processed/ | Active source | Original transactional CSV, dictionary and unchanged 53-column clean CSV |
| sql/14_Export_DW_NaturalKeys.sql | Active | Create tables in an explicitly pre-created empty DataCoDW_NaturalKeys database |
| sql/15_Validate_NaturalKeys_ReadOnly.sql | Active | Generated SELECT/CTE-only warehouse reference queries |
| sql/01 through sql/13 | Legacy | Earlier DataCoDW staging / surrogate-key / two-fact implementation and its validation; never the current deployment path |
| ssis/DataCo_SSIS/DataCo_SSIS/*NaturalKeys.dtsx and NaturalKeys.conmgr | Active | Three official direct-load packages and their database connection |
| ssis/DataCo_SSIS/DataCo_SSIS/Load_StgDataCo.dtsx, Load_Dimensions.dtsx, Load_Facts.dtsx, Master_ETL.dtsx, CM_DataCoDW.conmgr | Legacy | Earlier staging ETL retained inside the solution; do not select as current startup package |
| ssis/DataCo_SSIS/ solution and project metadata | Active mixed project | Hosts the named active and legacy packages; explicitly use Master_ETL_NaturalKeys |
| ssas/DataCo_SSAS_NaturalKeys/ | Active | Final SSAS project, DS, DSV, dimensions, cube and partitions |
| ssas/DataCo_SSAS/ | Legacy | Earlier cube against DataCoDW |
| ssas/analysis/DataCo_Business_Analysis.mdx | Active | Ten official analytical queries, with saved results |
| ssas/validation/DataCo_Cube_Validation_NaturalKeys.mdx | Active | Current model-validation demonstrations |
| ssas/validation/DataCo_Cube_Validation.mdx, Validate_Date_Roles.sql | Legacy | Validation against the earlier warehouse/cube |
| analysis/business_questions.json, analysis/mdx/README.md | Active | Official rules, report tool scope and MDX usage |
| excel/DataCo_Excel_Preparation.xlsx | Active recorded preparation | Source-based dimensional preparation; not SSIS input or cube-connected Q01-Q10 analysis |
| excel/DataCo_OLAP_Analysis.xlsx | Active | Ten connected PivotTables with cached Q01-Q10 results |
| powerbi/DataCo_Business_Analysis.pbix | Active | Three cube-connected report pages covering Q01-Q10 |
| reports/DataCo_Analysis_Validation.xlsx | Active mixed-scope workbook | Q01-Q10 official; Staging Validation explicitly legacy; SSAS Validation current expectations and evidence |
| reports/DataCo_Preparation_Summary.xlsx, notebooks/DataCo_Data_Preparation.ipynb | Active source-quality evidence | Initial DW proposals within them are historical, not current architecture contracts |
| reports/DataCo_Data_Preparation_Report.md | Active source-quality report | Section 4's initial two-fact proposal is historical |
| notebooks/DataCo_Analysis_Validation.ipynb | Active offline | Six executable analytical/workbook verification cells |
| reports/naturalkeys_validation/ | Active offline | Exact current CSV controls and static verification results; not live SQL output |
| reports/ssas_validation/ | Active reference/evidence | Current ninety contexts, independently computed expectations, saved screenshot transcriptions and bounded comparisons; C1 source-cleaning/citation records retain their stated provenance |
| reports/validation/ | Legacy | Old staging acceptance, baseline, CSV tables and recorded comparisons; preserved in their original scope |
| docs/legacy/, docs/Chau_SQL_Reconciliation.md | Legacy | Earlier staging report and exact reconciliations |
| docs/images/*NaturalKeys*, SSIS_10Dims_*, SSIS_FactOrderItem_* | Active saved evidence | Natural Keys model/run/SQL/SSAS screenshots; only the visible scope/precision is established |
| docs/images/Q*_MDX.png, Q*_SSAS_Manual.png | Active saved evidence | Q01-Q10 analytical screenshots, with the gaps listed in Project_Status |
| docs/images/Q01_Excel.png through Q10_Excel.png | Validation / evidence | Ten connected Excel screenshots |
| docs/images/Q*_PowerBI*.png, PowerBI_*.png | Validation / evidence | Sixteen Power BI screenshots |
| reports/mining/, notebooks/DataCo_Mining_*.ipynb, scripts/dataco_mining/, requirements-mining*.txt | Active / evidence | Official classification, frozen results, reproduction tools and historical pilots |
| DataCo_Mining_Handoff.zip and DataCo_Mining_Handoff.zip.sha256 | Active handoff | Mining results, verifier and reproduction instructions |
| data/mining/ | Internal / excluded | Private cohort, split IDs, predictions and fitted binaries |
| reports/runtime_acceptance/2026-12-21/ | Current runtime evidence | Local SQL, SSIS validation, MDX, Excel and Power BI checks, with the original SSAS outcomes, pre-approval preview and official 90/90 assessment |
| Other docs/images/SSIS_* and DataCo_DW_Schema.png | Legacy | Earlier staging/two-fact execution and schema screenshots |
| docs/images/Excel_*.png | Active preparation evidence | Source-based Excel preparation, not cube-connected analysis |
| scripts/ssis_acceptance.py, scripts/ssis_capture.ps1 | Legacy helpers | Historical staging comparator/capture; current acceptance does not require running them |
| Other scripts/ Python/PowerShell helpers | Active offline or read-only tools | Current contract/reference/workbook, optional authenticated read-only SSAS capture and comparator; no implicit ETL/processing |
| .local-review/, ignored local task notes, .vs/, bin/, obj/, caches | Internal / excluded | Local working material and build outputs; outside the technical submission and version control |

No official report DOCX/PDF is managed in Git. Work on Google Docs and export the final report into the separate Google Drive submission. Never reuse old DataCoDW validation as current Natural Keys runtime proof.
