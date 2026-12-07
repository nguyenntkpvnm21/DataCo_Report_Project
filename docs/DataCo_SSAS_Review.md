# Chau C2: DataCo SSAS Readiness Review

## Scope, revision and evidence

This review follows local `taskdecomposition_ssas_chau.md`, which supersedes the older task list for this stage. Nguyen owns cube construction, deployment, processing and Chapter 4. Chau reviews readiness and reconciles actual outputs. Final dashboards, final analytical MDX, mining and report compilation are outside this stage.

Approved reference: `a9a1c95cc2189e6eb3df68014296bdce8e37ce85`. Current working HEAD remains `85585c5`; no revision switch, pull or source replacement occurred. Newer accepted files were read with `git show` into a temporary snapshot. The working tree's older Q01-Q10 and Staging Validation sheets are preserved, including their historical notes. The reference workbook's decided Q02/Q03/Q04 rules govern this review; see `reports/ssas_validation/approved_question_specification.json`.

The accepted revision fixes the prior terminal-CR Shipping Mode defect. It includes a retained first-run SQL capture, all 180519 typed row fingerprints, full/main-sales controls, mode controls and constraint checks. The existing read-only acceptance function was run against those artifacts: **71 checks passed**, including all **180519 x 32 fields**. Git normalizes the evidence files to LF; reconstructing CRLF alone exactly reproduces both recorded capture/fingerprint SHA-256 values. Both Git-blob and original-capture hashes are recorded separately in `reports/ssas_validation/reference_provenance.json`. This is offline re-verification, not new SQL execution.

SSIS is accepted under the recorded team policy: first-run data checked, successful repeat accepted from operator confirmation, no independently checked post-repeat state. Older local claims that full/main-sales or per-mode SSIS evidence is missing are superseded by this accepted revision. No new ETL run, repair, schema change or second-run evidence was demanded.

## Actual cube availability

Fresh local probe: SQL Database Engine connection to `.` failed with Named Pipes error 2 / timeout. Local SSAS responds to ADOMD.NET. Its two visible catalogs expose no cube rows through MDSCHEMA_CUBES. No `.dwproj`, `.cube`, `.dim`, `.dsv`, processing logs, analytical MDX or Chapter 4 document is present in the working tree or reference revision. Actual DataCo cube object names cannot be verified. Excel and Power BI installations do not establish cube availability.

Runtime execution status: **BLOCKED**, not a cube defect. Sanitized availability is in `reports/ssas_validation/workflow_status.json`. Nguyen's actual project, processed cube endpoint/catalog/cube and processing evidence are the next dependencies. No guessed physical unique names or replacement cube were created.

## Source hierarchy verification

The independent CSV checks below verify source dependencies only. They do not prove that cube KeyColumns or attribute relationships have been configured correctly.

| Relationship | Source result | Cube requirement |
| --- | --- | --- |
| ProductId to product name/category/department | 0 conflicting product keys | Product business ID; CategoryId and DepartmentId hierarchy relationships |
| CategoryId to department/category name | 0 conflicting category keys | Department -> Category -> Product with verified attribute relationships |
| DepartmentId to label | 0 conflicts | Business ID as key, label as caption |
| CustomerId to segment/selected customer geography | 0 conflicting customer keys | Customer ID key and required segment/geography attributes |
| Region name to Market | 0 multi-parent region names in this snapshot | Preserve Market context for portable hierarchy keys |
| Country name to Region/Market | 1 country label has multiple ancestor paths | Key country nodes by full Market/Region/Country context |
| State name to Country/Region/Market | 19 state labels have multiple ancestor paths | Key state nodes by complete parent path |
| City name to State/Country/Region/Market | 145 city labels have multiple ancestor paths | Key city nodes by complete parent path |
| Country/state/city complete paths | Unique source path identities | Natural hierarchy relationships use those full keys |
| Calendar captions | Month and quarter numbers repeat across years by definition | Year-aware quarter/month keys, chronological sorting and separate date roles |

Raw aggregate evidence: `reports/ssas_validation/source_hierarchy_checks.json`. Estados Unidos occurs in four USCA region nodes; C3 includes exact comparisons for all four. Repeated labels are not source defects and must not be merged merely because captions match.

## Physical structure and measure contract

Required DSV: eight warehouse dimensions and the two accepted facts, with no staging measure group and no direct fact-to-fact join. FactOrderItem grain is OrderItemId; FactOrderDelivery grain is OrderId. All warehouse foreign-key roles are declared and verified in the retained first-run SQL. Their actual DSV/Dimension Usage configuration is unverified.

| Measure group | Required base attributes and aggregation | Dimension Usage |
| --- | --- | --- |
| FactOrderItem | SUM Quantity, SalesBeforeDiscount, DiscountAmount, SalesAfterDiscount, ProfitAmount, LineCount; distinct count OrderId | Order Date, Shipping Date, Customer, Product, Destination, Shipping Mode, Transaction Type, Order Status, Delivery Status |
| FactOrderDelivery | SUM OrderCount, LateOrderCount, CanceledOrderCount, EligibleOrderCount, ActualShippingDays, ScheduledShippingDays, EligibleActualShippingDays | Same shared/date roles, excluding Product |

| Calculated measure | Required numerator / denominator | Scope |
| --- | --- | --- |
| Profit Margin | SUM(ProfitAmount) / SUM(SalesAfterDiscount) | Identical financial filters; undefined at zero denominator |
| Average Order Value | SUM(SalesAfterDiscount) / distinct item-fact OrderId | Same product, date, status and other filters on both terms |
| Late Delivery Rate | SUM(LateOrderCount) / SUM(EligibleOrderCount) | Eligible shipments; recompute totals from summed counts |
| Average Actual Shipping Days | SUM(EligibleActualShippingDays) / SUM(EligibleOrderCount) | Eligible orders; never average repeated item-level shipping days |
| Shipping Cancellation Rate | SUM(CanceledOrderCount) / SUM(OrderCount) | All orders in scope; Delivery Status defines cancellation |

Main sales excludes Shipping canceled. Do not globally remove canceled orders from the cube; Q06/Q09 total orders and Q10 require them. Keep Order Status and Delivery Status separate, preserve negatives/zeros, use Order Date by default and display percentage measures as percentages. No currency assumption is authorized. Actual SSAS numeric types must be inspected; source DECIMAL(19,9) does not prove SSAS preserves that type. A different monetary representation requires an explicit, justified team-approved tolerance.

Delivery measures under Product filters must be suppressed or unambiguously marked unsupported. A repeated unfiltered total must not appear to be a product-filtered shipping result. No expected numeric product-delivery value is invented for C3's behavior test.

## Q01-Q10 readiness matrix

Logical source columns below are verified warehouse fields. Actual cube object names are **not available** in every row. Required settings are not marked implemented merely because their source columns exist.

| QID | Required dimensions / logical measures | Approved filters / expected behavior | Actual cube objects and evidence | Structural readiness / query status | Action |
| --- | --- | --- | --- | --- | --- |
| Q01 | Order Date Year/Quarter/Month; SalesAfterDiscount, ProfitAmount | Main sales; year-aware keys; chronological order; partial 2018 identified | Not available; source mapping and reference specification only | Warehouse supports; cube/query BLOCKED | Inspect date role, KeyColumns, relationships and totals |
| Q02 | Market/Region; sales, profit, Sales Share | After-discount share. Market denominator: selected markets. Within a market: selected regions under that parent. Preserve external filters; remove current row filter only | Not available; approved workbook G6/H6/L6 | Warehouse supports; cube/query BLOCKED | Validate selected-set denominator, parent context and zero denominator |
| Q03 | ProductId/Name; sales, profit, quantity | Main sales; sales descending then numeric ProductId ascending; exactly 10 if at least 10 eligible, otherwise explicitly show fewer | Not available; approved workbook I7/L7 | Warehouse supports; cube/query BLOCKED | Confirm deterministic tie handling and filtered distinct product IDs |
| Q04 | Category; sales, profit, margin | Main sales. Same positive-sales category population for both medians. High sales >= median sales; low margin < median margin. Recompute inside each filter scope | Not available; approved workbook G8/H8/L8 | Warehouse supports; cube/query BLOCKED | Validate dynamic medians, boundary equality and negative profit retention |
| Q05 | Customer Segment; sales, distinct item-fact orders, AOV | Identical main-sales/date/product filters on numerator and denominator | Not available; approved workbook G9/H9 | Warehouse supports; cube/query BLOCKED | Inspect distinct-count measure and dimensional relationships |
| Q06 | Shipping Mode; total/eligible orders, eligible day numerator and average | Total includes canceled; average excludes canceled; one row per order | Not available; approved workbook G10/H10 | Warehouse supports; cube/query BLOCKED | Compare each mode and grand total with C3 SV-06 |
| Q07 | Shipping Mode; late/eligible counts and rate | Ratio of summed counts; zero denominator blank | Not available; approved workbook G11/H11 | Warehouse supports; cube/query BLOCKED | Verify eligible denominator and total ratio |
| Q08 | Market/Region/Country paths; eligible/late counts and rate | Country ranking >=100 eligible after filters; all region totals retained. Current reference uses geographic path nodes, not an invented global-country aggregate | Not available; approved workbook G12/H12; repeated-country source checks | Warehouse supports; cube/query BLOCKED | Inspect full ancestor keys; confirm displayed country scope before ranking |
| Q09 | Order Year-Month; total/eligible/late orders, rate | Order Date; chronological year-month; total includes canceled | Not available; approved workbook G13/H13 | Warehouse supports; cube/query BLOCKED | Compare January 2017 under both date roles separately |
| Q10 | Transaction Type x Market; canceled/total orders, rate | All orders; Shipping canceled differs from Order Status=CANCELED | Not available; approved workbook G14/H14 | Warehouse supports; cube/query BLOCKED | Test all-order denominator and recomputed grand total |

## Findings and resolution notes

| ID | Affected checks | Evidence / expected behavior | Impact | Recommended action / owner | Status |
| --- | --- | --- | --- | --- | --- |
| C2-B01 | All QIDs | No identified processed DataCo cube or project in working/reference trees or fresh local discovery | Cannot inspect actual DSV, dimensions, calculations or execute reconciliation | Nguyen supplies actual project/endpoint/processing evidence; Chau then runs prepared review | BLOCKED dependency; not a confirmed implementation defect |
| C2-R01 | Q02/Q03/Q04 | Local old workbook retains provisional notes; approved reference workbook contains DECIDED rules | Using local proposals would apply obsolete requirements | New C2/C3 controls use reference rules; old worksheets deliberately preserved without merging Nguyen's changes | Resolved for this review; local revision divergence documented |
| C2-R02 | Q08 | 1 country, 19 state and 145 city captions have multiple parents in source | Caption-only keys could merge distinct members | Nguyen verifies full ancestor KeyColumns and attribute relationships | Source requirement verified; cube behavior untested |
| C2-R03 | Q01/Q09 | Quarter/month captions are not globally unique over 2015-2018 | Yearless keys could aggregate unrelated periods | Nguyen verifies year-qualified keys and two date roles | Requirement prepared; cube behavior untested |
| C2-R04 | Q05 / SV-04 | Item-fact distinct OrderId must retain product/status/date context | Delivery OrderCount cannot replace product-filtered distinct count | Nguyen verifies physical distinct-count implementation; Chau compares ProductId 403 references | Requirement prepared; cube behavior untested |
| C2-R05 | All financial checks | Source precision is 19,9; actual cube measure type unknown | Blind tolerance could hide rounding/type errors | Inspect actual measure type; keep exact source strings and require approved monetary tolerance if needed | Pending metadata |
| C2-R06 | SSIS prerequisite | Newer accepted CRLF repair and first-run data evidence verified offline | Earlier aggregate-only blocker statements are outdated | Accept completed SSIS scope without rerunning or altering it | Resolved under approved evidence policy |
| C2-B02 | Chapter 4 | No chapter/source document accessible locally; Google Docs browser/native hosts unavailable | Cannot review Nguyen's actual chapter or publish C1 | Review supplied existing document once access works; preserve Nguyen's authorship | BLOCKED access |

No Nguyen implementation was modified. Actual cube readiness acceptance remains blocked. Refer to `SSAS_Validation_Notes.md` for C3 preparation, exact slices, runtime capture and comparison instructions.
