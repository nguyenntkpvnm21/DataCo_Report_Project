# Native Excel PivotTable Implementation Guide

Task 8 is BLOCKED until Nguyen's processed DataCo cube and physical field names are available. Excel Desktop is installed. No static workbook has been substituted for native cube-connected PivotTables. The existing two-sheet baseline workbook remains a reconciliation artifact.

Create a separate `reports/DataCo_OLAP_Analysis.xlsx` after the cube handoff. Use Excel's Analysis Services connection to the documented server/catalog/cube. Store no passwords. Save and reopen the native connection/PivotTables, refresh against the same cube and verify after filtering. The following are logical field placements, not verified physical captions.

| Sheet / QID | Rows | Columns / values | Filters and sorting | Acceptance |
| --- | --- | --- | --- | --- |
| Q01 | Order Year -> Quarter -> Month | Sales Value; Profit | Exclude Shipping canceled; chronological year-qualified keys | Subtotals reconcile; January 2018 clearly partial year |
| Q02 | Market -> Region | Sales Value; Profit; contribution shares | Main-sales scope; descending sales | Denominator follows confirmed external-filter convention |
| Q03 | Product ID and Name | Sales Value; Profit; Quantity | Main-sales scope; Top 10 by sales; proposed Product ID tie break | Re-rank after filtering; distinct IDs preserved |
| Q04 | Department -> Category ID and Name | Sales Value; Profit; Profit Margin | Main-sales scope; high/low rule pending agreement | Margin is total profit / total sales; no unapproved labels |
| Q05 | Customer Segment | Sales Value; Distinct Item Orders; AOV | Main-sales scope; default Order Date | Count distinct OrderId within sales filters, never count item rows |
| Q06 | Shipping Mode | Total Orders; Eligible Orders; Average Actual Shipping Days | Include cancellations in total; eligible average | Match per-mode counts and weighted totals |
| Q07 | Shipping Mode | Late Orders; Eligible Orders; Late Rate | Rate descending; eligible ratio | Match shipping_baseline.csv |
| Q08 | Market -> Region -> Country path | Eligible Orders; Late Orders; Late Rate | Country eligible>=100 after external filters; separate regional view | Display volumes and full geographic identity |
| Q09 | Order Year -> Month | Total Orders; Eligible Orders; Late Orders; Late Rate | Chronological year-month | Match Q09_monthly_csv.csv |
| Q10 | Transaction Type | Market; Total Orders; Canceled Orders; Cancellation Rate | Include all orders | Recompute grand totals; match Q10_cancellations_csv.csv |

Apply Order Date, Market and applicable shared-dimension slicers consistently. Do not connect Product slicers to delivery pivots. If distinct count is absent in cube, return to Task 6; Excel row counts are not an acceptable substitute. Use native calculated cube measures for AOV/rates/margin. Do not use average-of-rate Pivot aggregation. Display undefined rates as blank, valid zero rates as zero, and source monetary units without assuming currency.

Record worksheet, native pivot name, source connection, refresh time and exact filters for every QID. Save genuine screenshots under `docs/images/analysis/` only after actual execution. Chau supplies Q01-Q05 Excel outputs to Nguyen for his analysis sections. Completion requires all ten live configurations, successful reopen/refresh and corresponding results in Cube Browser/MDX.
