# DataCo Data Warehouse Review

Reviewer: Chau. Review date: 2026-12-07 (Asia/Ho_Chi_Minh). Repository baseline: `78bc3e6`.

## Scope and conclusion

Task 4 is complete as a repository design and implementation review. The existing two-fact, eight-dimension architecture supports the source fields and grains required by Q01-Q10. No redesign is required. Runtime behavior beyond the saved execution evidence remains unverified. This review does not certify a deployed cube or a fresh ETL run.

Reviewed in full: `docs/Source_to_Warehouse_Mapping.md`, `docs/SSIS_Run_Guide.md`, `docs/SSIS_Validation_Results.md`, all nine existing SQL scripts, the four `.dtsx` packages, `.conmgr`, `.dtproj`, `.params`, solution/database metadata, both notebooks and both existing workbooks. Inspected the schema PNG and four SSIS/SSMS evidence images. The local planning PDF has 33 physical pages (page 33 is blank), including the agreed rules on pp. 24-26, responsibilities on pp. 27-31 and Figure 2.1 on p. 32. Earlier proposals in that PDF do not override those later rules. README is empty.

The working clean CSV is exactly the Git blob at `d0c66bc`:

- SHA-256: `9b1ec4caaedcfb08a2bcf26864ddb50893e49f1a98634a0bff9f25f03b153652`.
- Git blob: `e4810fec59e99bb42976c857c683bf5243154939`.
- Machine-readable checks and package metadata: `reports/validation/baseline.json`.

## Q01-Q10 traceability matrix

PASS below means the implemented warehouse supports the requirement. UNVERIFIED refers to downstream calculations and live behavior, not an observed warehouse defect. CSV fields retain identical names in StgDataCo. Item financial fields map through `07_Load_FactOrderItem_Source.sql`; shipping indicators map through `09_Load_FactOrderDelivery_Source.sql`.

| QID | Source fields and staging | Warehouse fields and date/dimension role | Required calculation and filter | Intended result | Implementation evidence | Assessment |
| --- | --- | --- | --- | --- | --- | --- |
| Q01 | order date (DateOrders), Order Item Total, Order Profit Per Order, Delivery Status | FactOrderItem.OrderDateKey, SalesAfterDiscount, ProfitAmount; DimDate.CalendarYear/CalendarQuarter/CalendarMonth; DimDeliveryStatus | SUM money; exclude Shipping canceled; default Order Date | Chronological year, quarter, year-month sales and profit | sql/01_Create_Staging.sql:24; sql/03_Create_DW.sql:6,176; sql/07_Load_FactOrderItem_Source.sql:5,18,19,25 | PASS warehouse; year-qualified hierarchy and cube filters UNVERIFIED |
| Q02 | Market, Order Region, Order Item Total, Order Profit Per Order, Delivery Status | DestinationKey to DimDestination.Market/OrderRegion; item financial measures | SUM money; group share = group amount / comparison-scope amount; exclude Shipping canceled | Market/region amounts, shares and descending sales order | sql/03_Create_DW.sql:79,92; sql/07_Load_FactOrderItem_Source.sql:18,19,39 | PASS warehouse; share denominator is an OPEN DECISION |
| Q03 | Product Card Id, Product Name, Order Item Total, Order Profit Per Order, Order Item Quantity | FactOrderItem.ProductKey, Quantity and money; DimProduct.ProductId/ProductName | Rank distinct ProductId by filtered SUM(SalesAfterDiscount), retain profit/quantity; exclude Shipping canceled | Top 10 products with ID, name, value, profit, quantity | sql/03_Create_DW.sql:55,69,176; sql/07_Load_FactOrderItem_Source.sql:15,18,19,36 | PASS warehouse; deterministic tie handling remains a reporting proposal |
| Q04 | Category Id/Name, Department Id/Name, Order Item Total, Order Profit Per Order | DimProduct category/department attributes; FactOrderItem sales/profit | SUM(ProfitAmount)/SUM(SalesAfterDiscount), not mean line ratios; exclude Shipping canceled | Category sales, profit and weighted margin | sql/03_Create_DW.sql:55; sql/07_Load_FactOrderItem_Source.sql:18,19,36 | PASS warehouse; high/low thresholds are an OPEN DECISION |
| Q05 | Customer Id, Customer Segment, Order Id, Order Item Total, Delivery Status | DimCustomer.CustomerSegment; FactOrderItem.OrderId and SalesAfterDiscount | DISTINCTCOUNT(item fact OrderId) under the same sales filters; AOV = sales/distinct orders; exclude Shipping canceled | Segment sales, orders, AOV | sql/03_Create_DW.sql:32,45,178; sql/07_Load_FactOrderItem_Source.sql:3,18,33 | PASS warehouse; cube distinct-count implementation UNVERIFIED |
| Q06 | Shipping Mode, Order Id, Days for shipping (real), Delivery Status | DimShippingMode; FactOrderDelivery.OrderCount, EligibleOrderCount, EligibleActualShippingDays | SUM(OrderCount) includes canceled; average = SUM(EligibleActualShippingDays)/SUM(EligibleOrderCount) | Per-mode volume and eligible average actual days | sql/03_Create_DW.sql:253,292; sql/09_Load_FactOrderDelivery_Source.sql:14,30,36 | PASS warehouse; zero missing eligible days verified in CSV; live per-mode SQL PENDING |
| Q07 | Shipping Mode, Late_delivery_risk, Delivery Status | Delivery fact LateOrderCount/EligibleOrderCount | Ratio of eligible late orders to eligible orders; zero denominator undefined | Per-mode counts and late rate | sql/09_Load_FactOrderDelivery_Source.sql:17,30; sql/03_Create_DW.sql:282 | PASS for current CSV; explicit eligibility guard differs from mapping (F01) |
| Q08 | Market, Order Region, Order Country, Late_delivery_risk, Delivery Status | DimDestination hierarchy path; delivery indicators | Same eligible ratio; country path nodes require >=100 eligible orders; region totals retain all nodes | Region table and qualifying country nodes with volumes | sql/03_Create_DW.sql:79,92; sql/09_Load_FactOrderDelivery_Source.sql:57; Load_Dimensions.dtsx:1019 | PASS warehouse identity; hierarchy keys and threshold application UNVERIFIED |
| Q09 | order date (DateOrders), Order Id, Late_delivery_risk, Delivery Status | Delivery fact OrderDateKey; DimDate.CalendarYear/CalendarMonth | Total/eligible/late counts; ratio from summed counts; chronological year-month | Monthly volumes and late rates | sql/03_Create_DW.sql:6,253; sql/09_Load_FactOrderDelivery_Source.sql:4,43 | PASS warehouse; year-month hierarchy and cube calculations UNVERIFIED |
| Q10 | Type, Market, Order Id, Delivery Status | DimTransactionType.TransactionType; DimDestination.Market; delivery OrderCount/CanceledOrderCount | SUM(CanceledOrderCount)/SUM(OrderCount); retain every order; never substitute Order Status=CANCELED | Type x Market cancellation matrix with volumes | sql/03_Create_DW.sql:125,253; sql/09_Load_FactOrderDelivery_Source.sql:25,50,64 | PASS warehouse; cancellation filter and cross-tool reconciliation UNVERIFIED |

Package references above are relative to `ssis/DataCo_SSIS/DataCo_SSIS/`.

## Physical schema, ETL and evidence checks

| Area | Observed implementation | Assessment and limits |
| --- | --- | --- |
| Grain and uniqueness | Item PK OrderItemId; delivery PK OrderId; seven identity dimension PKs; date PK YYYYMMDD. DDL at sql/03_Create_DW.sql:201,276 and dimension definitions | PASS static. Saved fact output has 180,519 items / 65,752 orders. No direct fact-to-fact join in source queries |
| Figure 2.1 | Schema image and PDF p.32 show the same eight dimensions, two facts, two date roles and Product attached only to item fact | PASS. No demand to add Product to delivery fact |
| Customer/product identities | UNIQUE(CustomerId), UNIQUE(ProductId), source SELECT DISTINCT plus business-key no-match lookup | PASS fixed CSV. Independent selected-attribute consistency checks have zero conflicts. Updates are not synchronized |
| Destination identity | Five non-null NVARCHAR(100) columns, one five-column unique nonclustered key; five-column source joins and lookup | PASS. Hierarchy member keys must use ancestor paths, especially repeated country names |
| FK and null policy | All 17 fact FK roles non-null and declared; staging has four mandatory IDs, remaining columns nullable | PASS DDL. Selected source fields actually contain no empty values. Live FK orphans, disabled/untrusted constraints and deployed types remain PENDING |
| Money precision | Staging/fact DECIMAL(19,9); SSIS staging Data Conversion outputs and fact source/destination metadata precision 19, scale 9 | PASS metadata and recorded exact sums. See Load_StgDataCo.dtsx:1194,1256,1278,1300 and Load_Facts.dtsx:1296-1315,1680-1699 |
| Unicode/length | UTF-8 flat file code page 65001, US locale, quoted comma-delimited LF records; Unicode conversion; NVARCHAR(100) DDL | PASS current CSV. UTF-16 code-unit maxima verified in baseline.json; no selected text exceeds 100 |
| Dates | DATETIME2(0) staging; date component joins to continuous DimDate from both timestamps; no replacement of source money/date measures | PASS source and recorded coverage 2015-01-01 to 2018-02-06, 1,133 days. Order data in 2018 is January only |
| Two status concepts | DimOrderStatus and DimDeliveryStatus independently linked to both facts | PASS. CANCELED order status and Shipping canceled are separate labels |
| Sequencing | Master success constraints staging -> dimensions -> facts; date -> seven other dimensions; item fact -> delivery fact | PASS source at Master_ETL.dtsx:77-88. Saved master screenshot shows all three successful tasks |
| Rerun behavior | Staging TRUNCATE and reload; date NOT EXISTS; dimension/fact lookups send only unmatched IDs to destinations | PASS design for unchanged snapshot. No updates, deletions or SCD. Rerun asserted in validation document; no independently dated before/after logs |
| Error handling | Conversion/truncation fail component; PK/FK/CHECK protect inserts; no rejected-row file/custom audit trail | Implemented limitation documented in run guide. No proof of global transaction/rollback. Partial runs require diagnosis and rerun |
| Runtime environment | Saved CSV path D:\DataCo_Report_Project; saved server is Nguyen's workstation; target SQLServer2017 while saved evidence uses Database Engine 16 | Portability dependency, not a demonstrated ETL defect. Installed local DTExec is version 130; no unsupported runtime execution attempted |
| Completeness of validation | Saved staging/dimension/fact screenshots corroborate recorded counts and totals | Aggregate evidence only. No field-by-field validation or live per-mode, main-sales, orphan/trust results available |

## Findings and actions

No confirmed discrepancy in current-source aggregates was found. Findings below distinguish actual code differences, missing evidence, future requirements and open decisions.

| ID / category | Severity / affected QIDs | Observed evidence | Proposed action / owner | Acceptance test |
| --- | --- | --- | --- | --- |
| F01 Mapping/code guard difference | Low for fixed snapshot; Q07-Q09 | Mapping defines LateOrderCount as eligible AND risk=1. sql/09_Load_FactOrderDelivery_Source.sql:19 and Load_Facts.dtsx:483 test risk alone. The current CSV has zero canceled rows with late risk=1. DDL CHECK LateOrderCount<=EligibleOrderCount rejects that future conflict | Nguyen reviews whether to add explicit eligibility or retain documented fail-on-conflict policy. Do not change either implementation here | A synthetic canceled+risk=1 case must either produce LateOrderCount=0 under an agreed guard or fail clearly before loading; existing valid snapshot totals unchanged |
| F02 Missing automatic conflict preflight | Medium robustness; Q06-Q10 | Delivery SELECT DISTINCT collapses complete order tuples, not conflicting attributes. No preflight fail task observed. Current CSV consistency passes independently | Nguyen may add preflight or formally constrain scope to reviewed immutable snapshot | Deliberately conflicting order attributes must stop before fact insertion. Do not use first-row selection |
| F03 Runtime coverage gap | Medium evidence; all | Saved aggregates exist but main-sales SQL, mode breakdown, full orphan/trust checks and row-level comparisons do not | Chau runs sql/10_Chau_Validation_ReadOnly.sql when DataCoDW becomes accessible | Exact same-scope sums and counts match CSV, no missing/additional IDs or FK orphans, constraints enabled and trusted |
| F04 Rerun provenance gap | Low evidence; all | docs/SSIS_Validation_Results.md:7 asserts rerun; one master success screenshot exists, without paired run IDs/timestamps | Nguyen supplies paired execution evidence during next authorized ETL run | Two run records on same CSV hash with identical counts/totals; no duplicate keys |
| F05 Cube contracts not implemented here | Required future work; all | No SSAS source or DataCo catalog in repository/environment inventory | Nguyen implements cube; Chau verifies Task 6 tests | Two measure groups, valid shared/date dimensions, Q05 distinct-count filter, total ratios, Year-Month keys, composite geographic hierarchy; delivery measures do not imply a Product relationship |
| D01 Q02 share comparison scope | Open business decision; Q02 | Existing Q01-Q10 specification proposes external-filter total excluding current row | Group confirms denominator; no approval inferred | Shares sum to 100% in a nonzero comparison scope and behave correctly under slicers |
| D02 Category high/low thresholds | Open business decision; Q04 | Existing specification proposes filtered category medians | Group confirms threshold and boundary semantics | Display all categories; test ties and zero sales; use weighted margin |
| D03 Ranking policy | Open detail; Q03/Q08 | Q03 proposed ProductId tie break; Q08 mandatory country-path eligible threshold >=100 | Group confirms tie policy and path-versus-global-country interpretation | Deterministic Top 10; Q08 threshold after external filters; retain volume and regional totals |

## Review status

Task 4 DONE. Task 5 is a partial reconciliation against historical evidence; live checks remain BLOCKED. No Nguyen-owned source was modified. Task 6 and later cube-dependent execution remain BLOCKED by the missing DataCo cube, not by absence of Excel or Power BI applications.
