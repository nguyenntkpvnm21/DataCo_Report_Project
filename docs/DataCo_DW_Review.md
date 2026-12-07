# DataCo Warehouse Review

## Scope and conclusion

The warehouse uses two fact grains and eight shared dimensions. Its schema and mappings support Q01-Q10. SSIS acceptance uses the verified first-run SQL data and the operator-confirmed successful repeat. Data after the second run was not independently checked.

## Question-to-warehouse mapping

| Question | Analysis dimensions | Measures, calculation and scope |
| --- | --- | --- |
| Q01 | Order Date: year, quarter, year-month | SUM SalesAfterDiscount and ProfitAmount; exclude Shipping canceled |
| Q02 | Destination: Market and Region | Primary share is after-discount sales. Market denominator is the selected markets total. Regions within a market use the selected regions total in that market. Preserve the same date/other filters and cancellation exclusion. |
| Q03 | ProductId and ProductName | Exactly 10 products by SalesAfterDiscount descending, then ProductId ascending; include profit and quantity. A slice with fewer than 10 eligible products must be identified explicitly. |
| Q04 | Product Category | Population: categories with positive selected-scope after-discount sales. High sales >= median sales; low margin < median margin. Margin = total profit / total after-discount sales. Recompute thresholds after filtering, excluding Shipping canceled. This is a project screening rule, not an industry benchmark. |
| Q05 | Customer Segment | SalesAfterDiscount / distinct item-fact OrderId in the same filtered scope; do not average subgroup AOVs |
| Q06 | Shipping Mode | Total orders includes cancellations; average actual days uses eligible orders only, once per order |
| Q07 | Shipping Mode | LateOrderCount / EligibleOrderCount; calculate totals from summed numerators and denominators |
| Q08 | Destination: Market, Region, Country path | Rank only country nodes with >=100 eligible orders; show counts beside rates; retain all regional totals |
| Q09 | Order Date: year-month | Total, eligible and late orders; eligible late rate in chronological order |
| Q10 | Transaction Type and Market | CanceledOrderCount / OrderCount; cancellation means Delivery Status = Shipping canceled |

## Physical schema and mappings

- FactOrderItem has one row per OrderItemId. Quantity and the four financial fields retain source values.
- FactOrderDelivery has one row per OrderId. Shipping measures and indicators are counted once per order.
- The financial mapping is Sales -> SalesBeforeDiscount, Order Item Discount -> DiscountAmount, Order Item Total -> SalesAfterDiscount, and Order Profit Per Order -> ProfitAmount. Money uses DECIMAL(19,9).
- DimDate provides Order Date and Shipping Date roles; staging timestamps use DATETIME2(0). Coverage is continuous over 1133 days.
- DimCustomer and DimProduct use their source business keys. DimProduct links only to FactOrderItem. Delivery measures do not support product filtering.
- DimDestination uses all five fields: Market, Order Region, Order Country, Order State and Order City. Hierarchy identities must include the ancestor path.
- Order Status and Delivery Status remain separate. Negative values, zero values and canceled orders remain in the warehouse; main sales excludes Shipping canceled at analysis time.
- The facts have 17 non-null FK roles. Dimension business keys are unique. First-run SQL confirms zero orphans and enabled/trusted FK and CHECK constraints.

## CRLF defect and correction

The earlier aggregate review missed terminal CR in Shipping Mode because row counts and totals were unchanged. The CSV working tree uses CRLF while the previous package consumed only LF. The header and final-column delimiters now both consume CRLF; the exact clean CSV path is pinned by .gitattributes. The source data, 53 source fields, 32 selected fields, types and mappings remain unchanged.

The guarded repair corrected four labels in place, retained ShippingModeKey values 1-4 and preserved all fact references. A repeated repair changed zero rows. Exact binary label checks and the full typed CSV-staging comparison prevent this defect from being hidden by aggregate agreement.

## Verified data and limits

First-run evidence confirms 180519 item rows, 65752 orders, 20652 customers, 118 products, 3772 destination combinations, exact full/main-sales monetary controls and the shipping baseline. CSV-staging fingerprints agree for all 180519 x 32 values. Symmetric EXCEPT comparisons between the staging-derived fact sources and actual fact rows are empty.

Both complete Master executions were confirmed successful by the operator in Visual Studio Development. The second execution has no separate retained evidence and no independent post-run data comparison. Acceptance explicitly retains this distinction.

The ETL reloads staging but inserts only previously unseen dimension/fact keys. It is designed for the reviewed immutable historical snapshot, not source-change synchronization or slowly changing dimensions. Conflicting order tuples must be resolved before loading. LateOrderCount currently tests the source risk flag; a canceled order with risk=1 is rejected by the fact CHECK constraint. The verified snapshot contains no such conflict.
