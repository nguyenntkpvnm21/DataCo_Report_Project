# LEGACY: DataCoDW staging and two-fact validation

Historical evidence only. This implementation is not the current Natural Keys pipeline. Original results follow.

# DataCo SSIS Validation Results

## 1. Acceptance scope

The Development project build succeeded. The operator confirmed two successful complete Master_ETL executions in Visual Studio Development, with Run Staging, Run Dimensions and Run Facts all successful each time.

Data correctness is established by the retained SQL capture and fingerprints after the first execution. The second successful execution is accepted from operator confirmation. No separate second-run image, log, SQL capture, fingerprint or provenance file is retained. Data after the second run was not independently verified; no before/after comparison between the two executions is claimed.

The retained first-run SQL observation time is 2026-12-07T12:34:33.1415894Z. This is a capture time, not a package start/end time. The final decision and its evidence scope are recorded in reports/validation/ssis_acceptance/acceptance_summary.json.

## 2. Staging

| Check | Observed result |
| --- | ---: |
| Rows | 180,519 |
| Distinct order item IDs | 180,519 |
| Distinct order IDs | 65,752 |
| Late orders | 36,048 |
| Shipping-canceled orders | 2,855 |
| Negative-profit item rows | 33,784 |

The clean CSV contains 53 columns; `dbo.StgDataCo` contains the 32 selected columns.

## 3. Dimensions

| Table | Rows | Additional check |
| --- | ---: | --- |
| DimDate | 1,133 | 1,133 distinct date keys; 2015-01-01 through 2018-02-06 |
| DimCustomer | 20,652 | 20,652 distinct customer IDs |
| DimProduct | 118 | 118 distinct product IDs; 51 categories; 11 departments |
| DimDestination | 3,772 | 3,772 source combinations; 0 missing destinations |
| DimShippingMode | 4 | Matches source distinct-value count |
| DimTransactionType | 4 | Matches source distinct-value count |
| DimOrderStatus | 9 | Matches source distinct-value count |
| DimDeliveryStatus | 4 | Matches source distinct-value count |

Destination coverage includes 5 markets, 23 regions, and 164 countries. The fact-input join returned 180,519 rows. The validation script checks missing dimension keys before fact loading; the loaded facts additionally enforce non-null foreign keys.

## 4. FactOrderItem

| Check | Observed result |
| --- | ---: |
| Rows | 180,519 |
| Distinct order item IDs | 180,519 |
| Distinct order IDs | 65,752 |
| Sum of LineCount | 180,519 |
| Negative-profit rows | 33,784 |

The retained first-run SQL confirms agreement between staging and `FactOrderItem`:

| Measure | Staging | FactOrderItem |
| --- | ---: | ---: |
| Quantity | 384079 | 384079 |
| Sales before discount | 36784735.013379846 | 36784735.013379846 |
| Discount amount | 3730378.402592569 | 3730378.402592569 |
| Sales after discount | 33054402.380216615 | 33054402.380216615 |
| Recorded profit | 3966902.974050357 | 3966902.974050357 |

These are full-dataset totals, including shipping cancellations. The sales-analysis exclusion of shipping cancellations is a separate reporting filter.

## 5. FactOrderDelivery

| Check | Observed result |
| --- | ---: |
| Rows | 65,752 |
| Distinct order IDs | 65,752 |
| Sum of OrderCount | 65,752 |
| Late orders | 36,048 |
| Shipping-canceled orders | 2,855 |
| Eligible orders | 62,897 |
| Late delivery rate among eligible orders | 57.31% |

The retained first-run SQL confirms these order-level staging/fact totals:

| Measure | Staging (one row per order) | FactOrderDelivery |
| --- | ---: | ---: |
| Orders | 65752 | 65752 |
| Actual shipping days | 230191 | 230191 |
| Scheduled shipping days | 192931 | 192931 |
| Eligible actual shipping days | 220235 | 220235 |

Shipping cancellations are retained in the warehouse and excluded from the eligible-order denominator. Order-level shipping days are counted once per order.

## 6. Retained evidence

- reports/validation/ssis_acceptance/after_run1.json: actual SQL result sets after the first corrected execution.
- after_run1_staging_hashes.csv: all 180519 typed row fingerprints for the 32 staging fields.
- after_run1_validation.json: first-run validation results and evidence hashes.
- manual_run1_provenance.json: operator-confirmed execution context for the first run.
- acceptance_summary.json: data checks, confirmed execution statuses, acceptance criteria and limitations.
- build.log, before_repair.json and repair logs: build and correction evidence.

Existing images in docs/images document the earlier package workflow and aggregate outputs. They are historical supporting material, not second-run evidence. workbook_structure_sha256.json verifies preservation of styles, comments and unrelated workbook parts without including an obsolete specification workbook.

## 7. CRLF correction and detailed checks

The previous aggregate review missed a terminal CR in Shipping Mode. Git stored LF while core.autocrlf=true produced CRLF in the working tree, but the package consumed LF only. Both header and final-column delimiters now consume CRLF; .gitattributes pins that ending for the exact clean CSV path. Input bytes, 53 source fields, 32 selected fields, SQL types and mappings remain unchanged.

The repair updated four labels transactionally, preserving keys 1-4 and every fact ShippingModeKey. Repeat repair updated zero rows. No dimension or fact was truncated or recreated.

| Check | Before correction | Verified first-run state |
| --- | ---: | ---: |
| Staging rows with hidden/edge Shipping Mode characters | 180519 | 0 |
| Affected dimension labels | 4 | 0 |
| Exact First Class item-row filter | 0 | 27814 |
| Approved dimension members | 4 with CR | 4 exact binary labels |
| Original dimension keys and fact references | Recorded | Unchanged |
| CSV-staging comparison | Aggregate-only checks | 180519 x 32 fields; 0 mismatched rows |
| Source/fact EXCEPT, both directions | Not fully recorded | 0 differing rows |
| Orphans / duplicate dimension business keys | Not fully recorded | 0 / 0 |
| Enabled and trusted FK / CHECK constraints | Not fully recorded | 17 / 4 |

Full and main-sales financial controls match exactly:

| Scope | Sales | Discount | Order Item Total | Profit | Quantity |
| --- | ---: | ---: | ---: | ---: | ---: |
| Full | 36784735.013379846 | 3730378.402592569 | 33054402.380216615 | 3966902.974050357 | 384079 |
| Main sales | 35214429.653478296 | 3569808.322443083 | 31644665.075944044 | 3806420.633869131 | 367591 |

The shipping baseline is 65752 orders, 2855 shipping cancellations, 62897 eligible orders and 36048 late orders. Actual/scheduled day sums are 230191/192931; eligible actual days are 220235. Negative-profit rows remain 33784. Monetary comparisons use exact Decimal values; ratios use their numerators/denominators and presentation rounding.

## 8. Acceptance decision

Accepted under the stated evidence policy: the build and first-run data checks pass, and the operator confirmed the successful repeat. This decision does not certify independently measured data equality after the second execution. The repeat criterion requires confirmation of successful execution, not a separately retained second-run artifact.
