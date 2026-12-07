# DataCo SSIS Validation Results

## 1. Validation scope

Date: 2026-12-07.

The results below were recorded from successful local package executions and SSMS validation queries. The complete `Master_ETL.dtsx` workflow was rerun, followed by validation of staging, dimensions, and facts. The reported counts and totals remained unchanged.

The checks establish agreement for the identifiers, coverage, aggregates, and indicators listed below. They do not constitute a field-by-field comparison of every warehouse row or a fresh-machine installation test.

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

The following totals agree between staging and `FactOrderItem`:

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

The following order-level totals agree between staging and `FactOrderDelivery`:

| Measure | Staging (one row per order) | FactOrderDelivery |
| --- | ---: | ---: |
| Orders | 65752 | 65752 |
| Actual shipping days | 230191 | 230191 |
| Scheduled shipping days | 192931 | 192931 |
| Eligible actual shipping days | 220235 | 220235 |

Shipping cancellations are retained in the warehouse and excluded from the eligible-order denominator. Order-level shipping days are counted once per order.

## 6. Package execution evidence

`Master_ETL.dtsx` completed successfully in the order Run Staging → Run Dimensions → Run Facts. Re-execution against the same CSV preserved the reported dimension/fact counts and totals.

Suggested evidence filenames:

| File in docs/images/ | Content |
| --- | --- |
| SSIS_Master_ETL_Success.png | Successful execution of all three master tasks |
| SSIS_Staging_Validation.png | Staging counts and financial totals |
| SSIS_Dimensions_Validation.png | Dimension counts and destination coverage |
| SSIS_Facts_Validation.png | Item totals and order-level delivery checks |

Keep representative staging, dimension, and fact Data Flow screenshots for Chapter 3 alongside these validation images. Evidence filenames are a packaging convention; save the actual screenshots under these names when assembling the repository handoff.
