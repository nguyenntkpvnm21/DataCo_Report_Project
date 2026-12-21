# DataCo final submission

Use the active Natural Keys projects and the saved analytical deliverables. The report is compiled in Google Docs and exported outside Git. `Repository_Artifacts.md` classifies supporting and historical material.

| Submission folder | Inputs |
| --- | --- |
| `1. Final Project Report/` | `Report.docx` and `Report.pdf` exported from the final assembled Google Docs report. |
| `2. Dataset/` | `data/raw/DataCoSupplyChainDataset.csv`, `data/raw/DescriptionDataCoSupplyChain.csv`, `data/processed/DataCoSupplyChainDataset_clean.csv`, `excel/DataCo_Excel_Preparation.xlsx`. Preserve the clean CSV's UTF-8 and CRLF format. |
| `3. SSIS Project/` | `ssis/DataCo_SSIS/DataCo_SSIS.slnx` and the tracked source of its nested project. Start `Master_ETL_NaturalKeys.dtsx`. Include `sql/14_Export_DW_NaturalKeys.sql`, `sql/15_Validate_NaturalKeys_ReadOnly.sql`, `docs/SSIS_Run_Guide.md` and `docs/Source_to_Warehouse_Mapping.md`. The solution references retired packages in the same project, so keep those dependencies together and exclude the separate older SSAS project. |
| `4. SSAS/SSAS Project/` | Tracked source files under `ssas/DataCo_SSAS_NaturalKeys/`, plus `docs/SSAS_Run_Guide.md`. |
| `4. SSAS/MDX/` | `ssas/analysis/DataCo_Business_Analysis.mdx`, `ssas/validation/DataCo_Cube_Validation_NaturalKeys.mdx`, `analysis/mdx/README.md` and `analysis/business_questions.json`. |
| `4. SSAS/Excel/` | `excel/DataCo_OLAP_Analysis.xlsx` and `docs/DataCo_Excel_Pivot_Guide.md`. The separate acceptance workbook `reports/DataCo_Analysis_Validation.xlsx` may accompany the evidence. |
| `4. SSAS/Power BI/` | `powerbi/DataCo_Business_Analysis.pbix`, `docs/DataCo_Dashboard_Mapping.md` and the sixteen Power BI images if including standalone evidence. |
| `5. Data Mining/` | `DataCo_Mining_Handoff.zip` and `DataCo_Mining_Handoff.zip.sha256`. Inside the ZIP, start with `reports/mining/REPRODUCIBILITY.md`. Supply the exact clean CSV from the Dataset folder for full reproduction. |
| `6. Videos/` | Optional bonus videos only. |

For supporting evidence, use the ten `Q*_SSAS_Manual.png`, ten `Q*_MDX.png`, ten `Q*_Excel.png` and sixteen Power BI images from `docs/images/`. `SSIS_Validation_Results.md` lists the Natural Keys ETL evidence. Keep preparation evidence and Saved SSAS Validation evidence with their original scope. Retain relative paths for documentation and reproduction, or adjust paths in the copied instructions when distributing only the submission folders. Exclude `.git`, `.local-review`, `.vs`, `bin`, `obj`, `*.user`, caches and private `data/mining` from the submission.

## Setup and verification on the receiving machine

1. Use SQL Server Database Engine and Visual Studio with SSIS support and the required OLE DB provider. For a new setup, follow `SSIS_Run_Guide.md` to configure the source path and database connection. On an existing authenticated instance, run the read-only SQL validation and compare to `reports/naturalkeys_validation/baseline.json`. Check keys, trusts, exact counts and clean Shipping Mode labels.
2. Use SSAS Multidimensional, the Visual Studio Analysis Services project extension and SSMS. Set the relational source and deployment target for the receiving machine as documented. For verification of an existing cube, run the Natural Keys validation MDX and Q01-Q10 in separate queries. Include the global Top 10 and per-department Top 2 queries. Compare to the saved references and retain the actual precision.
3. Open workbook and PBIX copies with Excel and Power BI Desktop. Supply access to `DataCo_SSAS_NaturalKeys` / `DataCo` using the local instance settings. Compare full and representative filtered views, including the Africa contribution, Top N and eligible Region threshold. The [21 December runtime archive](../reports/runtime_acceptance/2026-12-21/README.md) records ten successful PivotTable refreshes and all five Power BI tests on the local deployment.
4. Use Python's standard library for Mining artifact verification. Use the pinned Python 3.13 environment and exact clean CSV for full reproduction. Keep generated private data and model files in a separate directory. The historical full test suite requires the original private artifacts.

## Assembled report export checks

Runtime acceptance is complete for the tested SQL, SSIS validation, MDX, Excel and Power BI scopes. All 90 SSAS runtime checks pass under the [approved criterion](../reports/runtime_acceptance/2026-12-21/SSAS_Tolerance_Proposal.md), with 56 exact and 34 numerical matches. The original 75 PASS, 14 PARTIAL and 1 FAIL assessment is retained for traceability. The full-scope Q02 query remains the report reference. If the report describes a filtered MDX variant, cite the explicit geographical denominator from the [MDX guide](../analysis/mdx/README.md).

The December 21 Word export contains task tabs, outlines, working drafts and a final assembled report. Export the assembled report only. Check the following in the assembled copy before updating the table of contents and lists of figures and tables.

| Location | Correction to make in the report |
| --- | --- |
| 1.6.1-1.6.2 | Remove the duplicate pair of Figures 1.6.1-1.6.2. Match the Source_Data caption to `Excel_SourceData.png` and the copy-columns caption to `Excel_CopyColumns.png`. |
| 3.4 | Replace the duplicated 3.3 dimension-load text and Figures 3.1-3.3 with fact-loading text and the existing fact control/count images. Restore Table 3.3 using the saved fact-loading counts. Keep Table 3.2 for conversion and Tables 3.4-3.5 for financial and delivery validation. |
| 4.5 | The assembled copy repeats 4.4 and omits 4.5.1-4.5.3. Restore deployment/processing, the displayed-precision reconciliation with Tables 3.3-3.5, and the per-department `GENERATE` plus `TOPCOUNT` example from the reviewed draft and saved Natural Keys evidence. |
| Figure 5.2(a) | Replace the repeated Q01 monthly image with `docs/images/Q02_SSAS_Manual.png`. Its caption describes underlying regional sales. Keep the note about percentage contribution in the other tools. |
| 5.4 | Remove the second empty 5.4 heading. |
| Chapter 6 | The assembled report and technical evidence share the approved sections and final results. Follow the assembled report's own table numbering when updating cross-references. The section 6.2 imputation statement is already correct. |

Nguyen verifies Chapters 1.1-1.2, 2-5 and 7 and supplies the source screenshots. Chau compiles the reviewed report, including cover, contribution table, contents, captions, references and appendices. Both members open the final DOCX/PDF and submitted products, verify that the PDF has at most 100 pages, and confirm Google Drive access for the lecturer. The working estimate of 84 pages is provisional.
