# Chau C3 SSAS Validation Notes

## Current outcome

Prepared **90 independent reference checks**, covering all seven required groups, in the existing workbook's new **SSAS Validation** sheet. For the authorized Git publication, the latest remote workbook from `a9a1c95` is the input: its Q01-Q10 and Staging Validation worksheet XML, styles, comments and unrelated package parts are preserved byte-for-byte. This retains Nguyen's approved decisions and recorded first-run SQL results. No duplicate validation workbook was created.

The references use actual CSV values and the latest approved rules from revision `a9a1c95`. All SSAS result and difference cells remain blank and all 90 conclusions are Blocked. **Zero SSAS tests have executed or passed.** Reopened workbook values, precision and preservation are checked in `reports/ssas_validation/workbook_preservation.json`.

## Revisions and completed prerequisites

Initial inspection used local HEAD `85585c5` and read the newer approved reference through `git show`. On December 8, 2026, Chau explicitly authorized committing and pushing the deliverables. The remote reference `a9a1c95` was then merged, preserving Nguyen's accepted implementation; the SSAS sheet was rebuilt on that reference's workbook. No pull, switch, checkout, reset, clean or configuration change was used. Both decomposition files stay local. The earlier `workflow_status.json` and `final_preservation.json` describe the pre-publication inspection, not the merged publication state. The refreshed `workbook_preservation.json` records the published workbook's hash and retained input-part hashes, enabling preservation tests without temporary local backups.

The newer SSIS acceptance is complete under its recorded evidence criteria. Offline re-execution of the retained acceptance functions passed 71 data checks, including all 180519 x 32 typed staging comparisons. Git LF text bytes differ from the originally captured CRLF file hashes; CRLF reconstruction alone exactly matches both recorded hashes. Both byte representations are recorded in `reference_provenance.json`. Do not present this as a new live SQL query or an independently measured post-second-run state.

## Reference matrix

| Group | Rows | Exact selection and controls |
| --- | --- | --- |
| SV-01 | 8 | Full data: LineCount, distinct item-fact OrderId, quantity, four exact financial sums, order-grain OrderCount |
| SV-02 | 6 | Exclude Shipping canceled: four financial sums, distinct item-fact OrderId and AOV |
| SV-03 | 14 | January 2017 separately under Order Date and Shipping Date; main-sales sales/profit/distinct orders and all-order shipping counts/rate |
| SV-04 | 6 | Product Card Id 403 with main-sales filter: sales, profit, quantity, distinct orders and AOV; separate nonnumeric Product/delivery interaction test |
| SV-05 | 16 | Estados Unidos under USCA, separately for East of USA, South of  USA, US Center and West of USA; full path, total/eligible/late and rate |
| SV-06 | 30 | First Class, Same Day, Second Class, Standard Class and grand total; total/canceled/eligible/late counts, late rate, eligible average days |
| SV-07 | 10 | Main-sales profit margin/AOV; overall late rate/eligible average/cancellation rate; canceled-only slice with zero eligible denominator and cancellation rate 1 |

Exact filters and a SHA-256 for each measure/grain/filter/source/revision context are in `reports/ssas_validation/reference_tests.json` and its CSV counterpart. Order dates and shipping dates are distinct source columns. No first-item product assignment or direct fact-to-fact join is used. Order-level consistency is checked before collapsing rows to one order.

Selected exact controls:

| Context | Measure | CSV reference |
| --- | --- | ---: |
| January 2017, Order Date, main sales | SalesAfterDiscount | 892168.549436225 |
| January 2017, Order Date, main sales | ProfitAmount | 113146.160261576 |
| January 2017, Order Date, main sales | DistinctOrderId | 1685 |
| January 2017, Shipping Date, main sales | SalesAfterDiscount | 896972.599743865 |
| January 2017, Shipping Date, main sales | ProfitAmount | 108056.860272741 |
| January 2017, Shipping Date, main sales | DistinctOrderId | 1682 |
| ProductId 403, main sales | SalesAfterDiscount | 2483852.701568040 |
| ProductId 403, main sales | ProfitAmount | 296711.090172701 |
| ProductId 403, main sales | Quantity | 21263 |
| ProductId 403, main sales | DistinctOrderId | 17954 |

The four USCA region country nodes total 8270 orders, but they must not be represented as one hierarchy node merely because the country caption matches. The country/region scope in each test is explicit. SV-05 verifies hierarchy identity, not the final ranked Q08 business analysis.

## Reproduce preparation

```powershell
../.venv/Scripts/python.exe -X utf8 scripts/chau_ssas_reference.py
../.venv/Scripts/python.exe -X utf8 scripts/chau_ssas_reference.py --c1
../.venv/Scripts/python.exe -X utf8 scripts/chau_extend_ssas_workbook.py --preview
../.venv/Scripts/python.exe -X utf8 scripts/chau_extend_ssas_workbook.py
```

Use the existing pandas/openpyxl interpreter and the previously documented Artifact Tool runtime. No new dependency installation was required. Close Excel first; the builder checks the lock file and an exclusive Windows file open. Existing workbook content is backed up only in the system temporary directory. A preparation rerun refuses to overwrite populated SSAS observations or PASS/FAIL results. It updates the existing SSAS Validation sheet rather than adding duplicates.

The current baseline notebook and older verification script assert a two-sheet workbook and therefore must not be blindly rerun after this explicitly requested third sheet. Their old acceptance applies to the earlier two-sheet artifact. This stage uses its own preservation checks. No source notebook or Nguyen script was changed merely to hide that earlier assumption.

`sql/13_Chau_SSAS_Reference_ReadOnly.sql` supplies matching independent reference queries. It contains SELECT/CTE statements only, uses the selected staging fields as an independent comparison source and never changes a measure group or database. It is static-checked but has not been executed against SQL Server here. Source consistency must hold before the DISTINCT order reference is used. The DSV itself must still use warehouse dimensions/facts, not staging.

## Runtime handoff and capture

No DataCo project or processed cube was found. Fresh local SSAS discovery returned two catalogs with zero cube rows; local DataCoDW SQL connection failed. Google Docs is also inaccessible because both browser access host and native computer pipe are unavailable. These are actual availability blockers, not reported cube implementation failures.

When Nguyen's endpoint is accessible:

1. Inspect the actual project, DSV, dimensions, KeyColumns, attribute relationships, Dimension Usage, measure types and calculated measures. Record physical unique names in the C2 matrix before writing executable MDX.
2. Use `scripts/chau_capture_ssas.ps1` with the documented server/catalog to capture metadata only. For example, `-Catalog` must be the actual discovered DataCo catalog, never a guessed name. The default output is temporary and credentials are not persisted.
3. Bind reviewed SELECT MDX to the exact C3 test contexts. A query manifest must identify the actual catalog/cube, set `reviewed_physical_names` to true and list relative query paths, Test IDs and matching context hashes. No ready-to-run DataCo MDX is fabricated before metadata exists.
4. The read-only capture script can execute that reviewed manifest against the identified cube, saving real rows, .NET types, UTC time and query hashes. It does not deploy/process/create/modify the cube and refuses to overwrite existing query-result files.
5. Convert captured scalar results into an observation file for `scripts/chau_compare_ssas.py`. Every observation requires Test ID, context hash, `executed: true`, observed UTC, server alias, catalog/cube, query/result evidence paths, actual data type and an observed value. An executed null is different from no observation. Evidence paths must exist.
6. Run the comparator. Counts use exact equality; money uses exact Decimal equality. For a different monetary representation, the comparator requires team-approval evidence and a justified explicit tolerance before accepting it. Source values are never rounded to manufacture equality. Ratios use proposed absolute 1e-12, subject to confirmation after inspecting actual cube types.
7. Review comparison output and import only executed matched results into the corresponding SSAS Validation cells, preserving all original evidence. Product/unrelated-delivery behavior requires manual review; it has no invented numeric answer. Resolve discrepancies with Nguyen and rerun affected cases before closing them.

## Completion boundaries

C3 preparation is complete, but final acceptance is BLOCKED until the actual processed cube is available and the comparisons execute. C2 structural configuration is also blocked without the project. C1 English text is delivered in the conversation for pasting; Google Docs publication and Nguyen's review are pending. No report DOCX/PDF was created in the repository, and no messages were sent to Nguyen.
