# Power BI Dashboard Mapping

Owner: Nguyen, all ten questions and Chapter 5. Status: NOT STARTED; no PBIX or Power BI execution result is available. Use the official DataCo cube in DataCo_SSAS_NaturalKeys.

| Page | Questions |
| --- | --- |
| Sales Overview | Q01-Q02 |
| Product and Profitability | Q03-Q05 |
| Shipping Performance | Q06-Q10 |

## Visual contract

| Question | Visual | Measures and analytical scope |
| --- | --- | --- |
| Q01 | Monthly line chart and order-count table | Sales After Discount; Distinct Orders. Order Date default; exclude Delivery Status = Shipping canceled. |
| Q02 | Market/Region matrix and sales-contribution chart | Sales After Discount; Sales Contribution. Order Date default; exclude Delivery Status = Shipping canceled. |
| Q03 | Top 10 product bar chart | Sales After Discount. Order Date default; exclude Delivery Status = Shipping canceled. |
| Q04 | Category sales/profit/margin table and scatter chart | Sales After Discount; Profit Amount; Profit Margin. Order Date default; exclude Delivery Status = Shipping canceled. |
| Q05 | Customer-segment AOV comparison | Sales After Discount; Distinct Orders; Average Order Value. Order Date default; exclude Delivery Status = Shipping canceled. |
| Q06 | Mode order-volume chart and eligible shipping-time table | Order Count; Eligible Order Count; Average Actual Shipping Days. Order Date default; no global Delivery Status exclusion. Eligibility is defined inside the measures. |
| Q07 | Late rate by mode chart with both counts | Eligible Order Count; Late Order Count; Late Delivery Rate. Order Date default; no global Delivery Status exclusion. Eligibility is defined inside the measures. |
| Q08 | Region ranking with Market context and eligible/late counts | Eligible Order Count; Late Order Count; Late Delivery Rate. Order Date default; no global Delivery Status exclusion. Eligibility is defined inside the measures. |
| Q09 | Monthly late-rate and eligible-order trend | Eligible Order Count; Late Order Count; Late Delivery Rate. Order Date default; no global Delivery Status exclusion. Eligibility is defined inside the measures. |
| Q10 | Market x Transaction Type cancellation matrix | Order Count; Canceled Order Count; Shipping Cancellation Rate. Order Date default; no global Delivery Status exclusion. Eligibility is defined inside the measures. |

Demonstrate Matrix, Table and Chart across the report. Q05 belongs to Product and Profitability. Do not apply a report-wide Shipping canceled exclusion: Q10 requires canceled orders and an all-order denominator. Q01-Q05 sales visuals exclude Delivery Status = Shipping canceled; do not substitute Order Status.

Use cube AOV, Profit Margin and delivery ratios. Sales Contribution is a query-scoped member in the business MDX and an Excel grand-total display calculation; it is not one of the five deployed calculated cube measures. Implement an equivalent supported report calculation for the chosen connection mode and validate it before marking Q02 complete. Its denominator preserves the selected market/time/other analysis scope while removing the comparison row, and never becomes the parent-market subtotal merely because a Region is displayed.

Product/Category interactions apply only to supported item-level measures. Keep them off delivery visuals because Order Delivery has no Product relationship. Apply Q08 >=100 at Region level after slicers, retain Market identity and distinguish hierarchical order from rate ranking. Q03 must show ten unique eligible products where enough exist; log any boundary tie.

Compare unfiltered and representative filtered views with the same cube and offline expectations; record connection, measure names and exact slicers. Save actual PBIX and screenshots only after implementation. No placeholder or static replacement is a completed Power BI deliverable.
