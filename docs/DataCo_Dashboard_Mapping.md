# Power BI Dashboard Mapping

Nguyen owns all ten questions and Chapter 5. `powerbi/DataCo_Business_Analysis.pbix` uses Live Connection to `DataCo_SSAS_NaturalKeys` / `DataCo`. All five Power BI runtime tests passed on a temporary copy in the [21 December review](../reports/runtime_acceptance/2026-12-21/README.md), including 17 qualifying Regions when filtering Q08 to 2016 and Central Africa's 14.24% contribution when filtering Q02 to Africa.

| Page | Questions |
| --- | --- |
| Sales Overview | Q01-Q02 |
| Product and Profitability | Q03-Q05 |
| Shipping Performance | Q06-Q10 |

## Visual contract

| Question | Visual | Measures and analytical scope |
| --- | --- | --- |
| Q01 | Year-Month combo chart with sales columns and distinct-order line | Sales After Discount; Distinct Orders. Order Date default; exclude Delivery Status = Shipping canceled. |
| Q02 | Market/Region Matrix and Donut | Sales After Discount; Sales Contribution. Order Date default; exclude Delivery Status = Shipping canceled. |
| Q03 | Top 10 product bar chart | Sales After Discount. Order Date default; exclude Delivery Status = Shipping canceled. |
| Q04 | Category sales/profit/margin Table | Sales After Discount; Profit Amount; Profit Margin. Order Date default; exclude Delivery Status = Shipping canceled. |
| Q05 | Customer-segment Table | Sales After Discount; Distinct Orders; Average Order Value. Order Date default; exclude Delivery Status = Shipping canceled. |
| Q06 | Shipping Mode Table | Order Count; Eligible Order Count; Average Actual Shipping Days. Order Date default; no global Delivery Status exclusion. Eligibility is defined inside the measures. |
| Q07 | Late-rate bar chart with both counts in tooltips | Eligible Order Count; Late Order Count; Late Delivery Rate. Order Date default; no global Delivery Status exclusion. Eligibility is defined inside the measures. |
| Q08 | Table with Market context and global Region rate ranking | Eligible Order Count; Late Order Count; Late Delivery Rate. Order Date default; no global Delivery Status exclusion. Eligibility is defined inside the measures. |
| Q09 | Year-Month combo chart with eligible and late columns and late-rate line | Eligible Order Count; Late Order Count; Late Delivery Rate. Order Date default; no global Delivery Status exclusion. Eligibility is defined inside the measures. |
| Q10 | Market x Transaction Type cancellation matrix | Order Count; Canceled Order Count; Shipping Cancellation Rate. Order Date default; no global Delivery Status exclusion. Eligibility is defined inside the measures. |

Demonstrate Matrix, Table and Chart across the report. Q05 belongs to Product and Profitability. Do not apply a report-wide Shipping canceled exclusion: Q10 requires canceled orders and an all-order denominator. Q01-Q05 sales visuals exclude Delivery Status = Shipping canceled; do not substitute Order Status.

Use cube AOV, Profit Margin and delivery ratios. Sales Contribution is a query-scoped member in the business MDX and an Excel grand-total display calculation; it is not one of the five deployed calculated cube measures. The Matrix shows sales and the Donut shows percentage of the selected total. Central Africa is about 14.24% with only Africa selected and 0.89% of the full market scope. Its denominator preserves the selected market/time/other analysis scope while removing the comparison row, and never becomes the parent-market subtotal merely because a Region is displayed.

Product/Category interactions apply only to supported item-level measures. Keep them off delivery visuals because Order Delivery has no Product relationship. Apply Q08 >=100 at Region level after slicers, retain Market identity and distinguish hierarchical order from rate ranking. Q03 must show ten unique eligible products where enough exist; log any boundary tie.

The report contains eleven analytical visuals and seven dropdown slicers. Year and Market appear on every page, and Shipping Mode appears on Shipping Performance. The saved pages have all slicers reset. Sixteen images in `docs/images/` cover Q01-Q10, three additional Q02 views and three page overviews. For a live check, open a copy in Power BI Desktop with access to the corresponding cube, then compare representative filtered results with the baseline.
