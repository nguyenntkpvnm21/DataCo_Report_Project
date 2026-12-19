# DataCo Supply Chain — Business Intelligence Final Project

## 1. Project Overview

This academic Business Intelligence project analyzes sales performance, profitability, and shipping reliability using the DataCo supply chain dataset. It combines data preparation, SQL Server data warehousing, SSIS integration, SSAS multidimensional analysis, Excel PivotTables, Power BI reporting, and an independent Python data mining experiment.

The final analytical design adopts a natural-key dimensional warehouse. All OLAP and reporting work must use the same final cube and business definitions.

## 2. Data Source and Preparation

- **Original dataset:** `DataCoSupplyChainDataset.csv`.
- **Data dictionary:** `DescriptionDataCoSupplyChain.csv` (field descriptions, not a second transactional dataset).
- The cleaned dataset is derived from the original transactional file.
- The auxiliary `tokenized_access_logs.csv` file is outside the analytical scope.
- The source contains 180,519 order-item records, 53 columns and 65,752 distinct orders.
- Data preparation preserves the original transaction grain, financial amounts, negative profits and relevant delivery outcomes.
- Excel preprocessing demonstrates selecting columns, removing duplicate dimension records and preparing dimension tables. The Excel preparation workbook is separate from the OLAP analysis workbook.

The dataset supports historical analysis of sales, product performance, customer segments, geographic destinations, delivery duration, late deliveries and shipping cancellations.

## 3. Project Workflow

```text
Original DataCo CSV
        |
        v
Cleaned transactional CSV and data validation
        |
        +--> Excel preparation and dimensional data organization
        |
        +--> SSIS / SQL Server data integration
        |           |
        |           v
        |    DataCoDW_NaturalKeys
        |           |
        |           v
        |    SSAS Multidimensional Cube: DataCo
        |           |
        |           +--> Cube Browser (manual analysis)
        |           +--> MDX
        |           +--> Excel OLAP PivotTables
        |           +--> Power BI
        |
        +--> Python Data Mining (independent order-level experiment)
```

The earlier staging and warehouse implementation, its SSIS packages, SQL scripts and validation evidence remain part of the project's development history. Do not confuse those earlier artifacts with the final Natural Keys schema used by SSAS.

## 4. Final Data Warehouse Architecture

**SQL Server database:** `DataCoDW_NaturalKeys`

The final relational warehouse has **10 physical dimension tables, one physical fact table and one order-level analytical view**. It uses natural keys from the source data rather than introducing surrogate keys for the final design. Product attributes are organized into a snowflake branch; the other dimensions support the applicable fact relationships.

### Dimension tables

| Table | Natural key or identifying attributes | Analytical purpose |
| --- | --- | --- |
| DimDate | FullDate | Calendar year, quarter, month and date |
| DimCustomer | CustomerId | Customer, segment and customer geography |
| DimProduct | ProductId | Product analysis |
| DimCategory | CategoryId | Product category |
| DimDepartment | DepartmentId | Product department |
| DimDestination | Market, OrderRegion, OrderCountry, OrderState, OrderCity | Geographic destination hierarchy |
| DimShippingMode | ShippingMode | Shipping service |
| DimTransactionType | TransactionType | Transaction method |
| DimOrderStatus | OrderStatus | Order processing status |
| DimDeliveryStatus | DeliveryStatus | Delivery outcome |

The product branch follows `DimProduct` → `DimCategory` → `DimDepartment`. The same physical date dimension supports the order date and shipping date roles in the cube.

### Fact table and analytical view

| Object | Type | Grain | Reference record count |
| --- | --- | --- | ---: |
| FactOrderItem | Physical fact table | One row per OrderItemId | 180,519 |
| OrderDelivery | Order-level analytical view | One row per OrderId | 65,752 |

`FactOrderItem` stores item-level quantities, sales, discounts, profit and related source attributes. `OrderDelivery` provides order-grain shipping measures so that a multi-item order does not multiply order counts or delivery durations.

The order-level view is **not a second physical fact table**. Shipping cancellations remain available for analysis; their treatment depends on the selected measure and business question.

## 5. SSIS and Data Integration

The integration stage selects relevant fields, standardizes data types, prepares dimensional records and loads transactional data into the warehouse. The repository retains the SSIS project, SQL scripts, data mapping, validation results and screenshots documenting the implemented work.

When reproducing the project:

1. Use the cleaned dataset derived from the original DataCo CSV.
2. Review the existing SQL scripts and SSIS run guide to identify the applicable preparation and loading steps.
3. Recreate and populate the final Natural Keys warehouse, including its order-level view. A schema-only export does not replace the data-loading process.
4. Verify row counts, natural keys, dimension relationships, data types and source-to-warehouse financial totals.
5. Confirm that the final SSAS data source points to `DataCoDW_NaturalKeys`, not the earlier warehouse.

The report explains data selection and transformations, including Derived Column where used, with before/after evidence. Reuse the actual configuration and execution evidence rather than describing unimplemented transformations.

## 6. SSAS Multidimensional Analysis

- **SSAS project / deployed database:** `DataCo_SSAS_NaturalKeys`
- **Cube:** `DataCo`
- **Data source:** `DS_DataCoDW_NaturalKeys`
- **Data source view:** `DSV_DataCoDW_NaturalKeys`

The cube exposes eight database dimensions and separate Order Date and Shipping Date roles. The three user hierarchies are:

- Calendar: Calendar Year → Calendar Quarter → Calendar Month → Date
- Product Hierarchy: Department → Category → Product
- Destination Hierarchy: Market → Region → Country → State → City

The cube contains three measure groups:

| Measure group | Purpose |
| --- | --- |
| Fact Order Item | Item-level sales, discount, quantity, profit and line count |
| Distinct Orders | Distinct count of orders in the current dimensional context |
| Order Delivery | Order-level delivery, eligibility, cancellation and shipping-duration measures |

Calculated measures include:

| Measure | Definition |
| --- | --- |
| Average Order Value | Sales After Discount / Distinct Orders |
| Profit Margin | Profit Amount / Sales After Discount |
| Late Delivery Rate | Late Order Count / Eligible Order Count |
| Average Actual Shipping Days | Eligible Actual Shipping Days / Eligible Order Count |
| Shipping Cancellation Rate | Canceled Order Count / Order Count |

The intended result for a zero denominator is null, as configured by the cube calculations. Ratios should be evaluated in the current cube context, not averaged across precomputed subgroup ratios. Distinct counts should not be added across overlapping dimensional groups.

### Analysis conventions

- Default time basis: Order Date, unless the question specifies otherwise.
- Q01–Q05 exclude Delivery Status = Shipping canceled.
- Q06–Q09 use order-level and eligible-order measures without an additional cancellation filter.
- Q10 includes all orders so cancellation rates retain their correct denominator.
- Product and financial analysis uses the item-level measures; shipping analysis uses order-level measures.
- Sales After Discount and Profit Amount are source-based financial measures; the report does not assume a currency conversion.

### Reference validation totals

The reported source and cube results establish the following reference counts for the selected data:

| Measure | Reference |
| --- | ---: |
| Line Count | 180,519 |
| All orders | 65,752 |
| Canceled orders | 2,855 |
| Eligible orders | 62,897 |
| Late eligible orders | 36,048 |
| Late delivery rate among eligible orders | 57.31% |
| Shipping cancellation rate | 4.34% |

For the non-canceled financial scope used in Q01–Q05, the reference sales after discount are approximately 31,644,665.08 and the distinct order count is 62,897. Use the saved SQL and MDX validation evidence to explain reconciliation and rounding.

## 7. Business Questions and Reporting

The same ten business questions are used for SSAS Manual, MDX, Excel PivotTable and Power BI analysis.

| ID | Business question | Main measures |
| --- | --- | --- |
| Q01 | Monthly Sales and Order Trend | Sales After Discount, Distinct Orders |
| Q02 | Sales Contribution by Market and Region | Sales After Discount, contribution to grand total |
| Q03 | Top 10 Products by Sales | Sales After Discount |
| Q04 | Sales and Profitability by Category | Sales After Discount, Profit Amount, Profit Margin |
| Q05 | Average Order Value by Customer Segment | Sales After Discount, Distinct Orders, Average Order Value |
| Q06 | Shipping Volume and Delivery Time by Shipping Mode | Order Count, Eligible Order Count, Average Actual Shipping Days |
| Q07 | Late Delivery Rate by Shipping Mode | Eligible Order Count, Late Order Count, Late Delivery Rate |
| Q08 | Late Delivery Rate by Region | Eligible Order Count, Late Order Count, Late Delivery Rate |
| Q09 | Monthly Late Delivery Trend | Eligible Order Count, Late Order Count, Late Delivery Rate |
| Q10 | Shipping Cancellation Rate by Market and Transaction Type | Order Count, Canceled Order Count, Shipping Cancellation Rate |

Use the same dimensional context, filters and definitions when comparing results across tools. Q02 contributions use the selected grand total, not an individual parent market's total. Q03 ranks products by sales. Q08 interpretations account for the size of each eligible-order population.

- **SSAS Manual:** visual exploration in Cube Browser, with captured results.
- **MDX:** reproducible queries, including validation and examples of analytical functions such as TOPCOUNT, GENERATE, CROSSJOIN and DRILLDOWNLEVEL where implemented.
- **Excel:** genuine OLAP PivotTables connected to the final DataCo cube; separate from the preparation workbook.
- **Power BI:** cube-connected report using at least Matrix, Table and Chart visuals, with the ten questions mapped to the relevant visuals.

## 8. Data Mining

Data mining is carried out independently in Python using the cleaned dataset. It does not require access to the local SSAS instance.

The experiment uses order-level observations, analyzes the distribution of the delivery target, excludes information unavailable at prediction time, and compares two suitable machine learning algorithms under the same evaluation conditions.

The final prediction formulation (late-delivery occurrence, delay severity, or an appropriate alternative within the delivery-delay objective) and model configuration are determined after exploratory analysis and baseline evaluation. Logistic Regression and Random Forest are initial candidates for binary classification, not proof of final model selection or performance.

See `DataCo_Mining_Review.md` for the current experimental plan, responsibilities and acceptance criteria.

## 9. Repository Artifacts

Main artifacts include:

| Artifact | Purpose |
| --- | --- |
| Original and cleaned DataCo CSVs; data dictionary | Data source, preparation and traceability |
| DataCo_Excel_Preparation.xlsx | Excel dimensional preparation evidence |
| SSIS project, SQL scripts and related guide | Data integration and warehouse construction |
| `ssas/DataCo_SSAS_NaturalKeys/` | Final SSAS multidimensional project |
| `ssas/validation/DataCo_Cube_Validation_NaturalKeys.mdx` | Cube validation |
| `ssas/analysis/DataCo_Business_Analysis.mdx` | Q01–Q10 business queries |
| `docs/images/` | Warehouse, SSIS, SSAS and reporting evidence |
| DataCo_Mining_Review.md | Data mining scope, review and work assignment |
| DataCo_OLAP_Analysis.xlsx | OLAP workbook to be finalized and committed |
| Power BI .pbix file | Cube-connected report to be finalized and committed |
| Python source, notebooks and model results | Data mining deliverables |

Earlier versions of SQL/SSAS artifacts may be retained for traceability. The Natural Keys SSAS project and its corresponding validation queries are the authoritative final cube artifacts.

## 10. Running the Analysis

Required tools include SQL Server Database Engine, SQL Server Integration Services, SQL Server Analysis Services in Multidimensional mode, SSMS, Visual Studio with the corresponding SSIS/SSAS project extensions, Excel, Power BI Desktop and a Python environment for mining.

1. Prepare the final warehouse using the applicable scripts and integration procedure.
2. Open `ssas/DataCo_SSAS_NaturalKeys/DataCo_SSAS_NaturalKeys.slnx` in Visual Studio.
3. Configure the SQL data source and deployment server for the local environment.
4. Build, deploy and process the cube. Confirm that the deployed database is `DataCo_SSAS_NaturalKeys` and the selected cube is `DataCo`.
5. Execute the Natural Keys validation MDX statements in SSMS, then run the business-analysis queries.
6. Connect Excel through the SSAS cube and reproduce the PivotTables using the approved questions.
7. Connect Power BI to the same cube and compare the visuals with MDX and Excel values.
8. Run the mining experiment separately following its documented preprocessing, environment and evaluation procedure.

Excel and Power BI use a local SSAS instance. Opening their files on another computer does not automatically provide access to the original server. To refresh or interact with live cube data, deploy/process the same cube on an accessible SSAS instance and configure the connection accordingly. Screenshots and report figures provide evidence of results from the working environment.

## 11. Team Responsibilities

The current task allocation follows the revised plan agreed on December 18, 2026.

| Workstream | Owner |
| --- | --- |
| Source data preparation, validation support, Chapter 1 evidence | Châu, with Nguyên responsible for the already assigned technical preparation work |
| Warehouse, SSIS, final SSAS cube and technical validation | Nguyên |
| SSAS Manual and MDX for all Q01–Q10 | Nguyên |
| Cube-connected Excel and Power BI reports for all Q01–Q10 | Nguyên |
| Chapter 5 — Business Analysis and Reporting | Nguyên |
| Entire Data Mining experiment and Chapter 6 | Châu |
| Final report compilation and formatting | Châu, with technical review by Nguyên |

Nguyên is responsible for the analysis tools that depend on his local SSAS installation. Châu is responsible for the independent Python mining experiment, including both final algorithms. The detailed writing division of the report follows the revised December 18 task and the group's updated report allocation; the earlier split of Q01–Q05 versus Q06–Q10 and the earlier division of the two mining algorithms no longer apply.

## 12. Current Status and Final Submission

As of December 20, 2026, based on the team's reported progress:

- Warehouse integration and SSAS Natural Keys implementation/validation: completed in the working environment.
- SSAS Manual and MDX Q01–Q10: completed and reported pushed.
- Excel preprocessing evidence: completed and reported pushed.
- Excel OLAP analysis: complete and commit the workbook after checking all questions; screenshots alone are not the workbook deliverable.
- Power BI: complete and commit the report file and analysis evidence.
- Data mining: Châu's workstream; final target/model decision and experimental results are pending confirmation.
- Report: complete and reconcile the remaining chapters and evidence before submission.

The official submission is a shared Google Drive folder containing:

1. Final report (DOCX and PDF; maximum 100 pages).
2. Dataset.
3. SSIS project.
4. SSAS project, Power BI file and Excel file(s).
5. Data Mining Python file(s) and related artifacts.
6. Videos, if prepared as bonus material.

Share access with the instructor at `phungntk@uit.edu.vn`. A presentation slide deck is not part of the agreed submission work.
