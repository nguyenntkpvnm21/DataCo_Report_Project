# DataCo SSAS Review and Measure Contract

Task 6 execution status: BLOCKED. Readiness preparation is complete. This document is a technical test plan, not report prose or evidence that a cube was deployed.

## Actual environment

The local default SSAS service is running and ADOMD.NET 160 connects to localhost. Catalog discovery returned DataWareHouse_SISS and MultidimensionalProject1. Cube schema discovery returned no cube rows for these catalogs during this review. Neither is identified as Nguyen's DataCo deployment. No DataCo `.dwproj`, `.cube`, `.dim`, `.dsv`, processing log or connection manifest exists in the repository. No unrelated catalog data was queried and no replacement cube was created. Excel and Power BI Desktop are installed. See `reports/validation/environment.json`.

Required handoff from Nguyen: actual server/catalog/cube names, source project, processed cube, processing output, exported metadata for measures/dimensions/hierarchies and the physical measure-name mapping. Passwords are not needed in repository files.

## Logical measures (not verified physical names)

| Measure | Grain / aggregation | Source and scope |
| --- | --- | --- |
| Gross Sales | Item / SUM | FactOrderItem.SalesBeforeDiscount |
| Discount | Item / SUM | FactOrderItem.DiscountAmount |
| Sales Value | Item / SUM | FactOrderItem.SalesAfterDiscount |
| Profit | Item / SUM | FactOrderItem.ProfitAmount |
| Quantity | Item / SUM | FactOrderItem.Quantity |
| Distinct Item Orders | Item / distinct count | FactOrderItem.OrderId, including same delivery-status and other filters as Sales Value |
| Profit Margin | Calculated | Profit / Sales Value; undefined if denominator zero |
| AOV | Calculated | Sales Value / Distinct Item Orders; undefined if denominator zero |
| Total Orders | Order / SUM | FactOrderDelivery.OrderCount; includes shipping cancellations |
| Canceled Orders | Order / SUM | CanceledOrderCount defined by Delivery Status=Shipping canceled |
| Eligible Orders | Order / SUM | EligibleOrderCount |
| Late Orders | Order / SUM | LateOrderCount; eligible only |
| Eligible Actual Shipping Days | Order / SUM | EligibleActualShippingDays |
| Late Rate | Calculated | Late Orders / Eligible Orders; undefined for zero denominator |
| Average Actual Shipping Days | Calculated | Eligible Actual Shipping Days / Eligible Orders; current CSV has no missing actual days |
| Cancellation Rate | Calculated | Canceled Orders / Total Orders; undefined for zero denominator |

Q01-Q05 apply a report/measure scope excluding Shipping canceled. Do not globally filter cancellations out of the entire cube or dashboard: Q06/Q09 total counts and Q10 need them. Main-sales measures must propagate identical filters into Q05's distinct count.

## Test cases

Actual cube result is PENDING in every row. Source-derived controls are expected results only.

| Test | Configuration | Expected result / acceptance | Actual |
| --- | --- | --- | --- |
| C01 DSV | Two facts, eight dimensions, 17 FK roles | No direct fact-to-fact relationship; Product only item fact; Order Date and Shipping Date roles | PENDING |
| C02 Source totals | No filters | 180519 item rows, 65752 orders; four exact financial totals in baseline.json | PENDING |
| C03 Main sales | Delivery Status excludes Shipping canceled | 172765 lines, 62897 distinct orders; Sales Value 31644665.075944044; Profit 3806420.633869131 | PENDING |
| C04 Order measures | All orders | Total 65752, canceled 2855, eligible 62897, late 36048, eligible day sum 220235 | PENDING |
| C05 Total ratios | All orders then each mode | Recalculate ratios from counts/day sums; match shipping_baseline.csv. First Class late rate 1; Same Day average 1648/3407 | PENDING |
| C06 Q05 filter | Customer Segment and main-sales scope | Distinct count and sales have same Order Date/status context; segment subtotal AOV not averaged | PENDING |
| C07 Dates | Calendar Year -> Quarter -> Month -> Date | Year-qualified quarter/month keys and attribute relationships; 2018 Order Date has January only; Shipping Date through Feb 6 | PENDING |
| C08 Geography | Market -> Region -> Country -> State -> City | Composite ancestor-path keys; no false global uniqueness for country names; match source dimension combinations | PENDING |
| C09 Q08 threshold | Country path nodes | >=100 eligible after slicers; display volumes; do not apply this threshold to region totals | PENDING |
| C10 Product interaction | Product filter with delivery measures | Delivery results must be suppressed or clearly marked unsupported; unchanged unrelated totals must not masquerade as product-filtered shipping | PENDING |
| C11 Empty cell | Slice with no eligible orders | Undefined rate/average, genuine zero numerator over positive denominator remains zero | PENDING |
| C12 Two statuses | Order Status vs Delivery Status | Independent members; shipping cancellations 2855, not the 1367 Order Status=CANCELED orders | PENDING |
| C13 Processing | Deploy and process actual project | Genuine success output; warnings checked; counts/keys match SQL; no inferred success from source files | PENDING |
| C14 Clients | Cube Browser, MDX, Excel, Power BI | Same cube and equivalent filters produce corresponding values; physical names documented | PENDING |
| C15 Shares / thresholds | Q02/Q04 | Business decisions recorded before labels assert high/low or approved denominator scope | PENDING |

Use `reports/validation/Q08_*_csv.csv`, `Q09_monthly_csv.csv`, `Q10_cancellations_csv.csv` and shipping_baseline.csv as independent expected aggregates. CSV controls do not replace cube execution, genuine screenshots or SQL comparison.
