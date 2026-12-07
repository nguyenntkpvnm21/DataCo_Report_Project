# DataCo Power BI Dashboard Mapping

Task 9 is BLOCKED by missing DataCo SSAS deployment and physical fields. Power BI Desktop is installed. No `.pbix`, mock screenshot or fabricated dashboard is supplied. This is an implementation and validation map, not a completed report.

Use Nguyen's actual SSAS Multidimensional cube. Document the connection and physical measure names from Task 6. Prefer shared cube calculations. Do not globally exclude canceled shipments from the Power BI report.

| Page | QID / visual | Logical fields | Scope / interactions | Validation |
| --- | --- | --- | --- | --- |
| Sales Overview | Q01 sales and profit trends | Order Year-Quarter-Month; Sales Value; Profit | Main-sales scope; chronological axis; mark partial 2018 | Month, quarter and year totals reconcile |
| Sales Overview | Q02 market and region comparison | Destination Market/Region; sales, profit and shares | Main-sales scope; confirmed comparison denominator | Shares reconcile within external filters |
| Sales Overview | Q05 segment comparison | Customer Segment; Sales Value; Distinct Item Orders; AOV | Same sales/status/date filters on every measure | AOV ratio and distinct count reconcile |
| Product and Profitability | Q03 Top 10 products | Product ID/Name; Sales Value; Profit; Quantity | Main-sales scope; rank after slicers; documented ties | Product IDs preserved; Top 10 changes with filters |
| Product and Profitability | Q04 category scatter and table | Category; X sales; Y margin; profit detail | Main-sales scope; high/low thresholds pending agreement | Weighted margin; no unapproved decision labels |
| Shipping Performance | Q06 volume/time by mode | Total Orders; Eligible Orders; Average Actual Shipping Days | Include canceled in total; average eligible only | Exact numerators and denominators match controls |
| Shipping Performance | Q07 rate by mode | Shipping Mode; Late Rate; late and eligible tooltips | Eligible-only ratio | Match shipping_baseline.csv |
| Shipping Performance | Q08 geographic ranking | Market/Region/Country path; rate and eligible volume | Country eligible>=100 after slicers; regional view retains all regions | Threshold and complete geographic identity tested |
| Shipping Performance | Q09 monthly trend | Order Year-Month; total/eligible/late; rate | Chronological order; denominator in tooltip | Match monthly CSV and cube |
| Shipping Performance | Q10 cancellation matrix | Type x Market; Cancellation Rate; total/canceled tooltips | All orders; Delivery Status cancellation definition | Grand total=2855/65752; no mean of cell rates |

## Interaction and validation contract

- Shared time filters use Order Date. Shipping Date is reserved for explicitly separate analysis.
- Keep Product/Category slicers on product/sales views and disable unsupported delivery interactions. An unchanged shipping number must not appear product-filtered.
- Apply main-sales cancellation exclusion to sales visuals/pages, not the global report. Q10 must retain canceled orders.
- Recompute rates and margins from cube numerators/denominators; undefined denominators return blank.
- Test an unfiltered view and one representative year/market/mode slice against cube, MDX and native Excel. Independently calculated CSV tables are controls, not cross-tool execution evidence.
- Use English visual titles, labels, number formats and tooltips. State source monetary units without assuming USD. Do not compare partial 2018 to full years as equivalent periods.

Save `.pbix` and genuine full-page/detail screenshots only after actual connection and execution. Record QID-to-visual names and filters. Reopen with documented connection instructions, test slicer and cross-highlighting behavior, and supply Q01-Q05 outputs to Nguyen. No report prose is drafted now.
