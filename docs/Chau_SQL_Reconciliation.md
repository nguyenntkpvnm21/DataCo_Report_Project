# Chau CSV-SQL Reconciliation

## Execution basis

Date: 2026-12-07, Asia/Ho_Chi_Minh. CSV controls were executed locally using `scripts/chau_validate.py`. Exact Decimal arithmetic reads all four monetary columns as strings. The input SHA-256 is `9b1ec4caaedcfb08a2bcf26864ddb50893e49f1a98634a0bff9f25f03b153652`, identical to agreed Git blob `e4810fec59e99bb42976c857c683bf5243154939` at `d0c66bc`.

SQL observations come from Nguyen's `docs/SSIS_Validation_Results.md` dated 2026-12-07 and the four saved screenshots. Staging, dimension and fact screenshots were visually checked against the document. The captured database is DataCoDW on Nguyen's saved workstation endpoint (not the current local workstation). The evidence does not provide exact capture times, a query-run identifier or a runtime CSV hash. The review therefore establishes agreement with recorded output, not a new SQL execution or conclusive chain of custody for that earlier run. File hashes are saved in `reports/validation/baseline.json`.

Read-only local SQL probe: `sqlcmd -S . -E -d master -l 5` failed with Named Pipes error 2 / login timeout. No local Database Engine service was found by the probe. No attempt was made to reach Nguyen's workstation remotely, install an engine, create a database or load packages. Local SSAS is reachable but its catalog inventory has no identified DataCo catalog. Full environment output and timestamps are in `reports/validation/environment.json`.

## Exact controls

| Metric | Full CSV | Main sales CSV (exclude Shipping canceled) | Recorded SQL full staging / item fact | Difference SQL minus CSV |
| --- | ---: | ---: | ---: | ---: |
| Item rows | 180519 | 172765 | 180519 | 0 |
| Distinct item IDs | 180519 | 172765 | 180519 | 0 |
| Distinct order IDs | 65752 | 62897 | 65752 | 0 |
| Quantity | 384079 | 367591 | 384079 | 0 |
| Gross Sales | 36784735.013379846 | 35214429.653478296 | 36784735.013379846 | 0.000000000 |
| Discount | 3730378.402592569 | 3569808.322443083 | 3730378.402592569 | 0.000000000 |
| Sales Value | 33054402.380216615 | 31644665.075944044 | 33054402.380216615 | 0.000000000 |
| Profit | 3966902.974050357 | 3806420.633869131 | 3966902.974050357 | 0.000000000 |

Full monetary values are corroborated by staging and fact screenshots. Full quantity appears in the fact screenshot's staging and item-fact rows. Main-sales SQL output has not been captured. Its SQL cells and differences remain blank/PENDING.

| Order control | CSV | Recorded staging / delivery fact | Difference |
| --- | ---: | ---: | ---: |
| Total orders | 65752 | 65752 | 0 |
| Shipping-canceled orders | 2855 | 2855 | 0 |
| Eligible orders | 62897 | 62897 | 0 |
| Late orders | 36048 | 36048 | 0 |
| Actual shipping days (all orders) | 230191 | 230191 | 0 |
| Scheduled shipping days (all orders) | 192931 | 192931 | 0 |
| Eligible actual shipping days | 220235 | 220235 | 0 |

Late rate is exactly the rational value 36048/62897, approximately 0.5731274941571141. The screenshot reports 57.31% after rounding to two percentage decimals. Compare the counts first; the displayed 57.31% is not an exact ratio. Average actual days is 220235/62897, approximately 3.501518355406458. That average can be derived from recorded aggregates, but no directly observed SQL average is available, so its actual-SQL baseline cell remains blank.

## Independently verified shipping breakdown

| Shipping Mode | Total | Canceled | Eligible | Late | Eligible day sum | Late rate (display) | Average eligible days (display) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| First Class | 10079 | 477 | 9602 | 9602 | 19204 | 100.00% | 2.0000 |
| Same Day | 3571 | 164 | 3407 | 1648 | 1648 | 48.37% | 0.4837 |
| Second Class | 12778 | 522 | 12256 | 9803 | 49060 | 79.99% | 4.0029 |
| Standard Class | 39324 | 1692 | 37632 | 14995 | 150323 | 39.85% | 3.9946 |
| Total | 65752 | 2855 | 62897 | 36048 | 220235 | 57.31% | 3.5015 |

The mode counts, eligible-day numerators and weighted totals were recomputed independently and checked against the existing Task 2 workbook. These are CSV results. No saved per-mode SQL table exists. First Class's 100% late rate is an observed dataset result; no causal or operational conclusion follows from it.

Eight dimension counts also match recorded output: Date 1,133; Customer 20,652; Product 118; Destination 3,772; Shipping Mode 4; Transaction Type 4; Order Status 9; Delivery Status 4. Source required fields are complete, item IDs unique, and selected order/customer/product attributes have no conflicts. Current selected text fits NVARCHAR(100) measured in UTF-16 code units.

## Artifacts and preservation

- `reports/validation/csv_sql_reconciliation.csv`: every same-scope comparison with exact values, difference, evidence and pending status.
- `reports/validation/shipping_baseline.csv`: exact CSV numerators and ratios by mode.
- `reports/validation/csv_checks.csv` and `baseline.json`: checks, provenance and package metadata.
- `reports/validation/Q08_regions_csv.csv`, `Q08_countries_csv.csv`, `Q09_monthly_csv.csv`, `Q10_cancellations_csv.csv`: independent future cube controls, explicitly CSV results. Country eligibility is evaluated at Market/Region/Country path with >=100 eligible orders. No global-country reinterpretation is applied.
- Existing two-sheet workbook: Task 1 is preserved. Task 2 CSV cells and mode breakdown are retained. Recorded SQL observations are added with explicit historical provenance. Missing SQL is never replaced with zero.
- Notebook rerun refreshes CSV controls without overwriting reconciliation evidence. Its execution is verified separately from a live SQL run.

## Pending tests and handoff

Task 5 remains BLOCKED for full acceptance. Run `sql/10_Chau_Validation_ReadOnly.sql` against the authorized DataCoDW endpoint with Windows authentication and save complete output. It includes exact full/main-sales financial scopes, per-mode shipping numerators, order-conflict checks, all 17 FK roles, business-key uniqueness, deployed types, constraint trust, source/fact ID differences and date coverage. The script contains only SELECT/CTE queries and is static-reviewed, not SQL Server execution-tested in this environment.

Capture paired pre/post outputs during the next separately authorized ETL rerun; this review does not rerun a data-loading package. The existing document asserts re-execution, but the repository lacks independently timestamped before/after logs. Do not convert that assertion into a newly verified rerun.

If any mismatch appears: confirm identical CSV hash, cancellation scope and Order Date; inspect selected IDs and FK joins; compare exact line values before aggregation; check source-change limitations of insert-only lookups. Preserve the first differing output and do not mark PASS until resolved. Nguyen owns SQL/SSIS implementation and report section 3.5. This file and aggregate tables supply technical handoff material; report prose remains deferred.
