# DataCo Supply Chain — Business Intelligence Final Project

## 1. Project Overview

This academic Business Intelligence project investigates sales performance, profitability, customer purchasing behavior and shipping reliability using the DataCo supply chain dataset. It includes Excel-based dimensional preparation, SQL Server data warehousing, SSIS integration, SSAS multidimensional analysis, MDX, Excel OLAP PivotTables, Power BI and an independent Python data mining experiment.

The authoritative technical architecture is the **Natural Keys implementation** documented in Chapters 2–4 of the group report. The business-analysis and data-mining responsibilities follow the revised **December 18, 2026 task**. Earlier implementation artifacts may be retained as development history; they do not represent the final architecture.

## 2. Dataset and Preparation

The project uses one original transactional dataset.

| File | Role |
| --- | --- |
| DataCoSupplyChainDataset.csv | Original transactional dataset |
| DescriptionDataCoSupplyChain.csv | Supporting attribute dictionary, not an additional transactional dataset |
| DataCoSupplyChainDataset_clean.csv | Cleaned data derived from the original CSV; common input to integration and mining |

The supplementary website access logs (`tokenized_access_logs.csv`) are outside the selected project scope.

The original source contains **180,519 order-item records, 53 columns and 65,752 distinct orders**. Data preparation preserves the transaction grain, source financial amounts, negative-profit records and canceled deliveries. The cleaned data is used to select the attributes required for warehouse construction and analysis.

The Excel dimensional-preparation workbook demonstrates selecting and copying relevant columns, removing duplicate dimension records and organizing dimension tables. It is distinct from the Excel OLAP workbook used for analysis of the deployed SSAS cube.

## 3. System Workflow

```text
Original DataCo CSV
        |
        v
Cleaned transactional CSV and validation
        |
        +--> Excel-based dimensional preparation
        |
        +--> SSIS direct source-to-warehouse integration
        |           |
        |           v
        |    SQL Server: DataCoDW_NaturalKeys
        |    10 physical dimensions + 1 physical fact
        |           |
        |           v
        |    SSAS DSV: 11 imported tables + OrderDelivery Named Query
        |           |
        |           v
        |    SSAS Multidimensional Cube: DataCo
        |           |
        |           +--> SSAS Cube Browser (manual analysis)
        |           +--> MDX
        |           +--> Excel OLAP PivotTables
        |           +--> Power BI
        |
        +--> Python data mining (independent order-level experiment)
```

The final SSIS implementation loads the target dimensional tables and FactOrderItem directly from the cleaned source; it does not require the earlier staging-table architecture. The mining experiment uses the cleaned dataset independently and does not require the local SSAS server.

## 4. Final Relational Warehouse

**Database:** `DataCoDW_NaturalKeys` (SQL Server).

**Schema:** Snowflake Schema with **10 physical dimension tables and 1 physical fact table**. The normalized product branch connects DimProduct → DimCategory → DimDepartment. Existing natural identifiers and descriptive/composite keys are used instead of generated surrogate identity keys.

### 4.1. Dimension tables

| Table | Natural primary key | Records | Purpose |
| --- | --- | ---: | --- |
| DimDate | FullDate | 1,133 | Calendar attributes and two date roles |
| DimCustomer | CustomerId | 20,652 | Customer segment and customer geography |
| DimProduct | ProductId | 118 | Product analysis |
| DimCategory | CategoryId | 51 | Product category |
| DimDepartment | DepartmentId | 11 | Product department |
| DimDestination | Market, OrderRegion, OrderCountry, OrderState, OrderCity | 3,772 | Destination geography |
| DimShippingMode | ShippingMode | 4 | Shipping method |
| DimTransactionType | TransactionType | 4 | Transaction type |
| DimOrderStatus | OrderStatus | 9 | Order processing status |
| DimDeliveryStatus | DeliveryStatus | 4 | Delivery outcome |

The destination dimension uses the full five-attribute composite key to distinguish locations with identical names. OrderStatus and DeliveryStatus represent different aspects of an order and remain separate dimensions.

### 4.2. Fact table

`FactOrderItem` is the only physical fact table. Its grain is one record per OrderItemId (natural primary key).

- 180,519 records and 180,519 distinct OrderItemId values.
- 65,752 distinct OrderId values; OrderId is not the primary key.
- OrderDate and ShippingDate both reference DimDate.
- The five destination attributes jointly reference DimDestination.
- Quantities, sales before discount, discount amount, sales after discount and recorded profit are preserved from the source.
- ActualShippingDays, ScheduledShippingDays, LateDeliveryRisk and associated delivery attributes are retained.
- LineCount defaults to one per order item.

The physical schema has 11 primary-key constraints, 11 foreign-key constraints and no identity columns in the warehouse tables, as documented in the Natural Keys validation.

### 4.3. Order-level analytical source

`OrderDelivery` is a **Named Query defined within the SSAS Data Source View (DSV)**. It is not a physical fact table and is not a SQL Server view that must be created in the relational database.

The Named Query retrieves 65,752 distinct order-level records from FactOrderItem using SELECT DISTINCT on OrderId and the corresponding order-level attributes. OrderId is its logical primary key. The query also defines numeric indicators for order count, canceled orders, eligible orders, late eligible orders and eligible actual shipping days.

This logical analytical source prevents repeated order counts and delivery-duration measures when one order contains multiple items. The relational warehouse still contains only 11 physical tables.

## 5. SSIS Data Integration

The current SSIS implementation follows a direct source-to-warehouse architecture.

| Package | Responsibility |
| --- | --- |
| Load_Dimensions_NaturalKeys.dtsx | Prepare and load all ten dimension tables |
| Load_FactOrderItem_NaturalKeys.dtsx | Load transactional records into FactOrderItem |
| Master_ETL_NaturalKeys.dtsx | Execute the dimension package followed by the fact package |

The implemented transformations include:

- Flat File Source for the cleaned CSV.
- Data Conversion for compatible destination types.
- Multicast to distribute records into dimension-processing branches.
- Sort with duplicate removal for dimension records.
- Separate category and product loading tasks, respecting Department → Category → Product dependencies.
- A SQL-generated calendar for DimDate, spanning order and shipping dates.
- Order and shipping date conversion and OLE DB Destination loading.
- A database default of one for LineCount.

**Derived Column is not used in the implemented Natural Keys workflow**, as documented in Chapter 3.2.3. The necessary transformations are handled by Data Conversion, Sort, SQL calendar expressions, the LineCount database default, and SSAS calculations. Financial values are not unnecessarily recalculated.

The Master ETL supports repeatable execution using controlled clearing and reloading of target tables in foreign-key-compatible order. Use a dedicated project database when running it, because the reload procedure clears existing target data.

## 6. SSAS Multidimensional Cube

| Component | Name |
| --- | --- |
| SSAS project and deployed database | DataCo_SSAS_NaturalKeys |
| Relational database | DataCoDW_NaturalKeys |
| Data Source | DS_DataCoDW_NaturalKeys |
| Data Source View | DSV_DataCoDW_NaturalKeys |
| Cube | DataCo |

The DSV contains the 11 imported physical tables plus the OrderDelivery Named Query. The latter is configured inside SSAS, not added as a physical relational object.

### 6.1. Dimensions and hierarchies

There are **8 SSAS database dimensions** and **9 cube dimensions**. DimProduct combines the three physical product-related dimension tables into one analytical dimension. DimDate is used twice at cube level, as Order Date and Shipping Date.

The three user-defined hierarchies are:

- Calendar: Calendar Year → Calendar Quarter → Calendar Month → Date.
- Product Hierarchy: Department → Category → Product.
- Destination Hierarchy: Market → Region → Country → State → City.

The cube uses natural attribute keys and the appropriate attribute relationships; geographical hierarchy keys include the corresponding parent geography.

### 6.2. Measure groups and aggregation

| Measure group | Source | Base measures |
| --- | --- | --- |
| Fact Order Item | FactOrderItem | Quantity, Sales Before Discount, Discount Amount, Sales After Discount, Profit Amount, Line Count (Sum) |
| Distinct Orders | FactOrderItem | Distinct Orders (DistinctCount of OrderId) |
| Order Delivery | OrderDelivery Named Query | Order Count, Canceled Order Count, Eligible Order Count, Late Order Count, Actual Shipping Days, Scheduled Shipping Days, Eligible Actual Shipping Days (Sum) |

Fact Order Item and Distinct Orders have relationships with all nine cube dimensions. Order Delivery has relationships with eight cube dimensions and no relationship to DimProduct. Its IgnoreUnrelatedDimensions property is False, so delivery measures must not be interpreted as product-level measures.

Distinct order counts are non-additive across overlapping groups; calculate the distinct count directly in the selected cube context rather than summing subgroup counts.

### 6.3. Calculated measures

| Measure | Formula |
| --- | --- |
| Average Order Value | Sales After Discount / Distinct Orders |
| Profit Margin | Profit Amount / Sales After Discount |
| Late Delivery Rate | Late Order Count / Eligible Order Count |
| Average Actual Shipping Days | Eligible Actual Shipping Days / Eligible Order Count |
| Shipping Cancellation Rate | Canceled Order Count / Order Count |

The cube uses MDX calculations with a null result for zero denominators. Ratios are evaluated from aggregated numerators and denominators in the current analytical context rather than by averaging subgroup percentages.

The final cube has **14 base measures and 5 calculated measures (19 total)**.

## 7. Validation and Business Rules

The following reference results are established by the SQL and SSAS validation documented in Chapters 3 and 4. Amounts are displayed at the reported precision; use source values and the saved validation queries when performing exact comparisons.

### Financial validation

| Measure | All records | Excluding Shipping canceled |
| --- | ---: | ---: |
| Sales Before Discount | 36,784,735.01 | 35,214,429.65 |
| Discount Amount | 3,730,378.40 | 3,569,808.32 |
| Sales After Discount | 33,054,402.38 | 31,644,665.08 |
| Profit Amount | 3,966,902.97 | 3,806,420.63 |

Additional full-scope checks: 180,519 order items, 384,079 units of total quantity and 33,784 negative-profit order-item records. Source financial measures, including negative values, are retained.

### Order-level validation

| Measure | Result |
| --- | ---: |
| Order Count / full-scope Distinct Orders | 65,752 |
| Canceled Order Count | 2,855 |
| Eligible Order Count | 62,897 |
| Late Order Count | 36,048 |
| Actual Shipping Days | 230,191 |
| Scheduled Shipping Days | 192,931 |
| Eligible Actual Shipping Days | 220,235 |
| Average Order Value (all records) | 502.71 |
| Profit Margin (all records) | 12.00% |
| Late Delivery Rate | 57.31% |
| Average Actual Shipping Days | 3.5015 |
| Shipping Cancellation Rate | 4.34% |

- Canceled orders are defined by Delivery Status = Shipping canceled, not by a similarly named Order Status value.
- Eligible Order Count = Order Count − Canceled Order Count.
- Late Order Count counts eligible orders with LateDeliveryRisk = 1.
- Cancellations are retained in the warehouse. Delivery-rate and average-duration measures use their defined eligible-order denominators.
- Order Date is the default temporal context for the ten business questions. The separate Shipping Date role is used for shipment-date analysis and validation.
- Do not use item-level repeated shipping attributes as additive order-level measures.

The final Natural Keys cube deployment, processing, financial validation, delivery validation, date-role checks, product-scope checks and MDX function demonstrations are documented in the report and repository evidence.

## 8. Ten Business Questions

The December 18 group task uses the same ten questions across SSAS Manual, MDX, Excel and Power BI, subject to the capabilities of each tool.

| ID | Business question | Main measures |
| --- | --- | --- |
| Q01 | Monthly Sales and Order Trend | Sales After Discount, Distinct Orders |
| Q02 | Sales Contribution by Market and Region | Sales After Discount, share of selected grand total |
| Q03 | Top 10 Products by Sales | Sales After Discount |
| Q04 | Sales and Profitability by Category | Sales After Discount, Profit Amount, Profit Margin |
| Q05 | Average Order Value by Customer Segment | Sales After Discount, Distinct Orders, Average Order Value |
| Q06 | Shipping Volume and Delivery Time by Shipping Mode | Order Count, Eligible Order Count, Average Actual Shipping Days |
| Q07 | Late Delivery Rate by Shipping Mode | Eligible Order Count, Late Order Count, Late Delivery Rate |
| Q08 | Late Delivery Rate by Region | Eligible Order Count, Late Order Count, Late Delivery Rate |
| Q09 | Monthly Late Delivery Trend | Eligible Order Count, Late Order Count, Late Delivery Rate |
| Q10 | Shipping Cancellation Rate by Market and Transaction Type | Order Count, Canceled Order Count, Shipping Cancellation Rate |

### Analytical conventions

- Q01–Q05 exclude Shipping canceled.
- Q06–Q09 use the order-level and eligible-order measures without an additional Delivery Status filter.
- Q10 includes all orders to preserve the correct cancellation denominator.
- Q02 uses the entire selected analytical market-scope total. The shipped full-scope MDX uses the hierarchy default member; selected-market variants need a subselect, since an axis-only restriction does not redefine that denominator. See `analysis/mdx/README.md`.
- Q03 returns ten eligible products by sales; profit/quantity and ProductId tie-breaking are optional. The current CSV has no rank-10/rank-11 tie. Q04 requires sales/profit/margin without mandatory median screening.
- Q08 ranks Region nodes with at least 100 Eligible Orders, displays Market context and ranks by late rate descending. Country ranking is not required.

MDX validation includes NON EMPTY, MEMBERS, CrossJoin, TOPCOUNT, GENERATE, DRILLDOWNLEVEL and EXCEPT as demonstrated in Chapter 4. Business-analysis MDX queries are distinct from the cube-validation queries.

### Power BI report organization

| Planned report page | Questions |
| --- | --- |
| Sales Overview | Q01–Q02 |
| Product and Profitability | Q03–Q05 |
| Shipping Performance | Q06–Q10 |

The Power BI report must demonstrate Matrix, Table and Chart visuals. Excel PivotTables must use the deployed DataCo cube, not the independent preprocessing workbook. A business-analysis question should use matching definitions and filtering across tools; differences in sort order or visualization do not change the underlying measure values.

## 9. Data Mining

Châu performs the entire data mining experiment independently in Python using the cleaned CSV. No SSIS or SSAS installation is required on Châu's machine for this workstream.

Use one observation per order and exclude Delivery Status = Shipping canceled (62,897 eligible orders). **Classification is the selected official task**, comparing **Logistic Regression and Random Forest Classifier**, both owned by Châu.

Exploration considered classification and regression. Châu reported preliminary Random Forest classifier Balanced Accuracy 74.39% and ROC-AUC 0.769, and regressor MAE 0.665 days / R-squared 0.279. These are member-reported preliminary findings, not independently reproduced final results. Regression remains selection background, not a second official prediction task.

Official work still requires leakage review, order-level preparation, common train/validation/test partitions, a Shipping Mode-only baseline, incremental feature value, validation-only threshold tuning and held-out test evaluation. No final model metrics are inferred from the preliminary report. See `docs/DataCo_Mining_Review.md`.

## 10. Repository Artifacts and Reproduction

The repository contains or is intended to receive the following technical work products. An artifact listed here is a deliverable, not proof that it has already been committed. The full active/legacy/in-progress classification is in `docs/Repository_Artifacts.md`; current progress is in `docs/Project_Status.md`.

| Artifact | Purpose |
| --- | --- |
| Original CSV, data dictionary and cleaned CSV | Data source and preparation |
| DataCo_Excel_Preparation.xlsx | Excel dimensional preparation evidence |
| Natural Keys SQL scripts and three SSIS packages | Final warehouse and ETL |
| `ssas/DataCo_SSAS_NaturalKeys/` | Final SSAS multidimensional project |
| `ssas/validation/DataCo_Cube_Validation_NaturalKeys.mdx` | Final cube validation queries |
| Business-analysis MDX queries for Q01–Q10 | Reproducible analysis |
| `docs/images/` | Recorded technical and analytical screenshots |
| DataCo_OLAP_Analysis.xlsx | Excel workbook connected to the cube |
| Power BI .pbix file | Cube-connected business report |
| DataCo_Mining_Review.md | Agreed scope, review and experimental plan |
| Python source, notebooks, figures and results | Data mining deliverables |
| Report on Google Docs | Working report; final DOCX/PDF are exported for Google Drive submission, outside this Git repository |

Current Excel OLAP progress: Q01-Q02 have saved results; Q03-Q10 are unfinished. Power BI is not started. The three local Excel artifacts remain untracked until reviewed for publication.

### Local setup

Required tools include SQL Server Database Engine, SSIS, SSAS in Multidimensional mode, SSMS, Visual Studio with the relevant SSIS/SSAS extensions, Excel, Power BI Desktop and a Python environment for the independent mining workstream.

1. Obtain the cleaned source from the repository's data artifacts.
2. Use the **Natural Keys** relational schema scripts to create DataCoDW_NaturalKeys. Do not prepare the earlier staging-based warehouse as the final SSAS source.
3. Configure the Natural Keys SSIS Flat File and OLE DB connections. Execute Master_ETL_NaturalKeys.dtsx on the dedicated project database and check the documented dimensions, fact counts, keys and consolidated values.
4. Open `ssas/DataCo_SSAS_NaturalKeys/DataCo_SSAS_NaturalKeys.slnx`. Configure its relational data source and target Analysis Services instance for your environment.
5. Verify that the project DSV contains OrderDelivery as a Named Query. No second physical fact or SQL Server view named OrderDelivery is required. Build, deploy and process the final cube.
6. Run the Natural Keys validation MDX statements, then the Q01–Q10 business-analysis queries. Connect the query window to DataCo_SSAS_NaturalKeys and select the DataCo cube.
7. Connect Excel and Power BI to that same deployed cube and compare results using the approved filters and measures.
8. Reproduce the offline controls using `docs/Chau_Validation_Run_Guide.md`. The separate mining experiment is owned by Châu; its official model artifacts are still pending.

Excel and Power BI reports connect to a local Analysis Services instance in Nguyên's working environment. To refresh live data on another computer, an accessible instance with the corresponding cube and compatible connection settings is required. Copying the report files alone does not deploy the cube.

## 11. Team Responsibilities and Report Structure

The December 18, 2026 task is the authoritative allocation for reporting and data mining.

| Workstream / report section | Owner |
| --- | --- |
| Chapter 1.1–1.2: problem, objectives and workflow | Nguyên |
| Chapter 1.3–1.5: dataset description, quality and cleaning | Châu |
| Chapter 1.6: Excel dimensional preparation | Châu writes; Nguyên provides the preparation workbook and evidence |
| Chapters 2–4: warehouse, SSIS and SSAS | Nguyên |
| SSAS Manual and MDX for Q01–Q10 | Nguyên |
| Cube-connected Excel and Power BI for Q01–Q10 | Nguyên |
| Chapter 5: Business Analysis and Reporting (all ten questions) | Nguyên |
| Entire data mining workflow, both selected algorithms and Chapter 6 | Châu |
| Chapter 7: Conclusion and Future Work | Nguyên; Châu provides mining results |
| Final report compilation, formatting and DOCX/PDF export | Châu; Nguyên reviews technical consistency |

Nguyên owns the technical reporting tools that depend on his SSAS installation. Châu owns the independent mining experiment. The earlier division of the ten business questions or of the individual mining algorithms is superseded.

## 12. Final Submission

The official submission is a Google Drive folder shared with `phungntk@uit.edu.vn` containing:

1. Final project report (DOCX and PDF; maximum 100 pages).
2. Dataset.
3. SSIS project.
4. SSAS project, including the Power BI file and Excel file(s).
5. Data mining Python file(s) and related artifacts.
6. Videos, if prepared for bonus credit.

A presentation slide deck is not part of the group's agreed submission work.

This README records the stable technical design, requirements and responsibilities. Actual completion and experiment results are determined from the committed artifacts and validated report rather than inferred from a planned deliverable list.
