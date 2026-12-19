# LEGACY: DataCoDW staging SQL reconciliation

Historical DataCoDW staging / two-fact evidence only. Current Natural Keys results and limitations are in `docs/SSIS_Validation_Results.md`; current source expectations are in `reports/naturalkeys_validation/`. This document must not be used as Natural Keys runtime acceptance. Original observations follow.

# DataCo CSV-SQL Reconciliation

## Evidence basis

The clean input SHA-256 is 9b1ec4caaedcfb08a2bcf26864ddb50893e49f1a98634a0bff9f25f03b153652. Exact monetary controls are recomputed from source strings with Decimal arithmetic.

All SQL data claims below refer to reports/validation/ssis_acceptance/after_run1.json, observed at 2026-12-07T12:34:33.1415894Z. Its companion fingerprints compare all 32 selected staging fields with the CSV, by Order Item Id. No new database query is performed when reproducing the offline checks.

Both complete Master_ETL executions were confirmed successful by the operator in Visual Studio Development. Only first-run data evidence is retained. The repeat is accepted from operator confirmation; no second-run capture, fingerprint, image, log or separate provenance is required or retained. Data after the repeat was not independently verified.

## Exact controls

| Metric | Full CSV | Main sales CSV (exclude Shipping canceled) | Live SQL full staging / item fact | Difference SQL minus CSV |
| --- | ---: | ---: | ---: | ---: |
| Item rows | 180519 | 172765 | 180519 | 0 |
| Distinct item IDs | 180519 | 172765 | 180519 | 0 |
| Distinct order IDs | 65752 | 62897 | 65752 | 0 |
| Quantity | 384079 | 367591 | 384079 | 0 |
| Gross Sales | 36784735.013379846 | 35214429.653478296 | 36784735.013379846 | 0.000000000 |
| Discount | 3730378.402592569 | 3569808.322443083 | 3730378.402592569 | 0.000000000 |
| Sales Value | 33054402.380216615 | 31644665.075944044 | 33054402.380216615 | 0.000000000 |
| Profit | 3966902.974050357 | 3806420.633869131 | 3966902.974050357 | 0.000000000 |

Both full and main-sales controls match first-run staging and FactOrderItem exactly. Main sales has 172765 item rows, 62897 distinct orders, quantity 367591 and four amounts shown above, with zero differences at nine fractional places. The workbook contains the corresponding actual first-run SQL values. These observations are separate from successful-ETL evidence.

| Order control | CSV | Live staging / delivery fact | Difference |
| --- | ---: | ---: | ---: |
| Total orders | 65752 | 65752 | 0 |
| Shipping-canceled orders | 2855 | 2855 | 0 |
| Eligible orders | 62897 | 62897 | 0 |
| Late orders | 36048 | 36048 | 0 |
| Actual shipping days (all orders) | 230191 | 230191 | 0 |
| Scheduled shipping days (all orders) | 192931 | 192931 | 0 |
| Eligible actual shipping days | 220235 | 220235 | 0 |

Late rate is the rational value 36048/62897; the historical 57.31% is rounded display, not an exact ratio. Actual average days is 220235/62897. Both ratios are directly observed in first-run SQL and agree with the Decimal baseline within SQL's returned scale (tolerance 1e-20). Money uses exact Decimal equality, not a floating-point tolerance. Workbook ratio cells retain ordinary display precision; raw captures retain the SQL strings.

## Independently verified shipping breakdown

| Shipping Mode | Total | Canceled | Eligible | Late | Eligible day sum | Late rate (display) | Average eligible days (display) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| First Class | 10079 | 477 | 9602 | 9602 | 19204 | 100.00% | 2.0000 |
| Same Day | 3571 | 164 | 3407 | 1648 | 1648 | 48.37% | 0.4837 |
| Second Class | 12778 | 522 | 12256 | 9803 | 49060 | 79.99% | 4.0029 |
| Standard Class | 39324 | 1692 | 37632 | 14995 | 150323 | 39.85% | 3.9946 |
| Total | 65752 | 2855 | 62897 | 36048 | 220235 | 57.31% | 3.5015 |

The mode counts, eligible-day numerators and weighted totals match independently recomputed CSV, first-run staging and first-run FactOrderDelivery. Every label now matches the source exactly in UTF-16 bytes, including terminal characters. First Class's 100% late rate is an observed dataset result; no causal or operational conclusion follows from it.

Eight dimension counts match recorded output and the retained first-run SQL. All 17 fact FK roles have zero orphans; all eight dimension business keys are unique; the 17 FK and four CHECK constraints are enabled and trusted. Source/fact ID differences are empty. Complete fact source SELECTs and actual fact rows agree by symmetric EXCEPT, including foreign keys and measures. Fact ShippingModeKey hashes are unchanged from before repair.

All 32 selected CSV-staging fields were compared for every Order Item Id: 180519 rows, zero mismatches. Integer/bit, decimal(19,9) and datetime2(0) values are canonicalized by type; strings are not trimmed. Length-prefixed UTF-16LE hashing detects controls and trailing spaces, distinguishes NULL from empty, and avoids separator ambiguity. The fingerprint query and capture script are reproducible. The original review's aggregate-only checks did not establish this property.

## Artifacts and acceptance

- reports/validation/csv_sql_reconciliation.csv contains the exact first-run comparisons and evidence references.
- reports/validation/shipping_baseline.csv contains the source numerators and ratios by mode.
- baseline.json and csv_checks.csv contain reproducible source controls and package metadata.
- reports/validation/ssis_acceptance/ contains the retained first-run SQL, fingerprints, data validation and acceptance summary.
- The two-sheet workbook holds Q01-Q10, the agreed Q02/Q03/Q04 rules and first-run CSV-SQL reconciliation. Repeat execution is explicitly labeled ACCEPTED (operator confirmation), not a SQL comparison.

The earlier aggregate review missed terminal CR in the four Shipping Mode labels. The CRLF configuration and transactional in-place repair corrected it without changing surrogate keys or fact references. First-run binary text comparisons detect hidden controls and trailing spaces; the full typed comparison reports zero differences.

Acceptance is complete under the recorded criteria. First-run data checks passed and repeat execution was confirmed by the operator. The limitation is explicit: no independent comparison of database contents after the second execution was performed. Reproduction instructions are in Chau_Validation_Run_Guide.md and SSIS_Run_Guide.md.
