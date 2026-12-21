# Cube-connected Excel OLAP Guide

Owner: Nguyen (all Q01-Q10 and Chapter 5). Official workbook: `excel/DataCo_OLAP_Analysis.xlsx`, connected to DataCo_SSAS_NaturalKeys / DataCo. This differs from the source-based `excel/DataCo_Excel_Preparation.xlsx` and the validation workbook.

## Current state

The workbook has ten cube-connected PivotTables with cached Q01-Q10 values and screenshots `docs/images/Q01_Excel.png` through `docs/images/Q10_Excel.png`. The validation generators use it as a read-only input.

## Field contract

| Sheet | Rows | Values | Scope / acceptance |
| --- | --- | --- |
| Q01_SalesTrend | Order Year; Order Month | Sales After Discount; Distinct Orders | Order Date default; exclude Delivery Status = Shipping canceled. Do not merge months across years; January 2018 is partial-year coverage. |
| Q02_MarketSales | Market; Region | Sales After Discount; Sales Contribution | Order Date default; exclude Delivery Status = Shipping canceled. Central Africa is approximately 0.89% in the full non-canceled scope. Preserve time/status/external scope in both terms. The shipped MDX is the full-scope query; selected-market variants require a subselect restricting the cube before the denominator is evaluated. An axis-only restriction does not redefine the denominator. |
| Q03_Top10Products | Product | Sales After Discount | Order Date default; exclude Delivery Status = Shipping canceled. Profit and Quantity are optional. No mandatory ProductId tie-break. Check boundary ties in each chosen scope; do not invent products in smaller slices. |
| Q04_CategoryProfitability | Category | Sales After Discount; Profit Amount; Profit Margin | Order Date default; exclude Delivery Status = Shipping canceled. No mandatory dynamic medians or high-sales/low-margin classification. Preserve categories and negative/zero amounts; zero denominator returns empty. |
| Q05_CustomerSegment | Customer Segment | Sales After Discount; Distinct Orders; Average Order Value | Order Date default; exclude Delivery Status = Shipping canceled. Do not count item rows or average subgroup AOVs; zero denominator returns empty. |
| Q06_ShippingPerformance | Shipping Mode | Order Count; Eligible Order Count; Average Actual Shipping Days | Order Date default; no global Delivery Status exclusion. Eligibility is defined inside the measures. Order Count retains cancellations. Eligible day numerator and denominator exclude Shipping canceled. |
| Q07_LateByShippingMode | Shipping Mode | Eligible Order Count; Late Order Count; Late Delivery Rate | Order Date default; no global Delivery Status exclusion. Eligibility is defined inside the measures. Compute once per order; do not average group rates. No global cancellation filter. |
| Q08_LateByRegion | Market; Region | Eligible Order Count; Late Order Count; Late Delivery Rate | Order Date default; no global Delivery Status exclusion. Eligibility is defined inside the measures. Region is the official ranking level; Country ranking is not required. A hierarchical PivotTable may display Market order separately from the MDX global rate ranking. Reapply the threshold after filtering. |
| Q09_LateTrend | Order Year; Order Month | Eligible Order Count; Late Order Count; Late Delivery Rate | Order Date default; no global Delivery Status exclusion. Eligibility is defined inside the measures. Use Order Date by default; keep years separate and do not average monthly rates. |
| Q10_CancellationRate | Market; Transaction Type | Order Count; Canceled Order Count; Shipping Cancellation Rate | Order Date default; no global Delivery Status exclusion. Eligibility is defined inside the measures. Keep all orders; cancellation means Delivery Status = Shipping canceled, never substitute Order Status = CANCELED. |

Use the actual cube measure names above. Retain year with month and use Order Date by default. Shipping Date is a separate explicit analysis role. Do not connect Product slicers to delivery PivotTables. Recalculate aggregate rates through cube measures rather than averaging rows.

For Q02, duplicate Sales After Discount as a percentage of the grand total within the selected analytical scope. Both region rows and market rows refer to that denominator, not the parent-market subtotal. Do not add subtotal and detail rows together. Verify selected-market behavior and Excel OLAP total settings before claiming filtered parity. The current Q02 cache labels the numeric columns Sales After Discount and Sales Contribution.

For Q03, show ten eligible unique products by sales descending and check ties at the boundary after filtering. Extra profit/quantity and a mandatory ID tie-break are not part of acceptance. Q04 uses sales/profit/margin only. Q08 applies >=100 eligible orders to Region; hierarchy display order by Market is allowed, while the MDX query ranks globally by late rate.

To verify refresh, open a copy in Excel, point the workbook connection at the accessible DataCo_SSAS_NaturalKeys / DataCo cube, refresh and compare using the same filters. Check Q02 with Africa selected and Q08 when some regions fall below the threshold. The saved workbook and screenshots cover the completed configurations and visible results.
