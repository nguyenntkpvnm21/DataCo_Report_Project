# DataCo Technical Results Pack

Active architecture: DataCoDW_NaturalKeys, ten physical dimensions and one physical FactOrderItem. SSAS catalog DataCo_SSAS_NaturalKeys / cube DataCo. OrderDelivery is a DSV Named Query, not a second table or a SQL view.

This index is generated from official source controls and individually identified saved evidence. It is technical reference material; the working report is maintained on Google Docs.

## Exact source financial controls

| Measure | Full CSV | Main sales |
| --- | ---: | ---: |
| LineCount | 180519 | 172765 |
| DistinctOrderId | 65752 | 62897 |
| Quantity | 384079 | 367591 |
| SalesBeforeDiscount | 36784735.013379846 | 35214429.653478296 |
| DiscountAmount | 3730378.402592569 | 3569808.322443083 |
| SalesAfterDiscount | 33054402.380216615 | 31644665.075944044 |
| ProfitAmount | 3966902.974050357 | 3806420.633869131 |

## Order-level source controls

| Measure | Expected |
| --- | ---: |
| OrderCount | 65752 |
| CanceledOrderCount | 2855 |
| EligibleOrderCount | 62897 |
| LateOrderCount | 36048 |
| NonLateOrderCount | 26849 |
| ActualShippingDays | 230191 |
| ScheduledShippingDays | 192931 |
| EligibleActualShippingDays | 220235 |
| LateDeliveryRate | 0.5731274941571140117970650428 |
| AverageActualShippingDays | 3.501518355406458177655532060 |
| ShippingCancellationRate | 0.04342073244920306606643143935 |

## Official analytical specification

| Question | Measures | CSV result file / group |
| --- | --- | --- |
| Q01 / 5.2.1 Monthly Sales Trend | Sales After Discount; Distinct Orders | reports/naturalkeys_validation/Q01_monthly.csv |
| Q02 / 5.2.2 Sales and Sales Contribution by Market and Region | Sales After Discount; Sales Contribution | reports/naturalkeys_validation/Q02_contribution.csv |
| Q03 / 5.2.3 Top 10 Products by Sales | Sales After Discount | reports/naturalkeys_validation/Q03_top10.csv |
| Q04 / 5.2.4 Sales and Profitability by Product Category | Sales After Discount; Profit Amount; Profit Margin | reports/naturalkeys_validation/Q04_categories.csv |
| Q05 / 5.2.5 Average Order Value by Customer Segment | Sales After Discount; Distinct Orders; Average Order Value | reports/naturalkeys_validation/Q05_segments.csv |
| Q06 / 5.2.6 Shipping Volume and Delivery Time by Shipping Mode | Order Count; Eligible Order Count; Average Actual Shipping Days | reports/naturalkeys_validation/shipping_baseline.csv |
| Q07 / 5.2.7 Late Delivery Rate by Shipping Mode | Eligible Order Count; Late Order Count; Late Delivery Rate | reports/naturalkeys_validation/shipping_baseline.csv |
| Q08 / 5.2.8 Late Delivery Rate by Region | Eligible Order Count; Late Order Count; Late Delivery Rate | reports/naturalkeys_validation/Q08_regions.csv |
| Q09 / 5.2.9 Monthly Late Delivery Trend | Eligible Order Count; Late Order Count; Late Delivery Rate | reports/naturalkeys_validation/Q09_monthly.csv |
| Q10 / 5.2.10 Shipping Cancellation Rate by Market and Transaction Type | Order Count; Canceled Order Count; Shipping Cancellation Rate | reports/naturalkeys_validation/Q10_cancellations.csv |

Q02 uses one analytical-scope denominator for Market and Region, not the parent-market subtotal. Mixed hierarchy levels cannot be added. Q03 has no boundary tie at positions ten and eleven in the current full main-sales scope. Q04 does not require median screening; Q08 ranks Regions with >=100 eligible orders. See analysis/business_questions.json for complete filters and acceptance.

## SSAS saved-evidence status

| Group | Status counts |
| --- | --- |
| SV-01 | PASS (saved evidence): 4, PARTIAL (saved display): 4 |
| SV-02 | PARTIAL (saved display): 4, PASS (saved evidence): 1, NOT VERIFIED: 1 |
| SV-03 | NOT VERIFIED: 14 |
| SV-04 | NOT VERIFIED: 6 |
| SV-05 | NOT VERIFIED: 16 |
| SV-06 | PASS (saved evidence): 20, PARTIAL (saved display): 10 |
| SV-07 | NOT VERIFIED: 7, PARTIAL (saved display): 3 |

Exact visible counts can pass from saved evidence. Rounded monetary/ratio matches remain partial; missing contexts remain unverified. No direct runtime execution is inferred. The full ninety-test context/expectation/evidence matrix is in reports/ssas_validation/saved_comparisons.json and the validation workbook.

## Preparation evidence

Data quality, missingness, formula discrepancies and preservation results are retained in reports/DataCo_Preparation_Summary.xlsx, reports/DataCo_Data_Preparation_Report.md and notebooks/DataCo_Data_Preparation.ipynb. Initial warehouse proposals in those preparation materials are historical; official keys and mappings are in docs/Source_to_Warehouse_Mapping.md. Raw and clean datasets retain 53 columns and 180519 item rows.

## Progress and ownership

Nguyen owns Chapter 1.1-1.2, Chapters 2-5 and 7, and all warehouse/SSIS/SSAS/MDX/Excel OLAP/Power BI work. Chau owns Chapter 1.3-1.6, both classification algorithms and Chapter 6, plus final report compilation. Excel Q01-Q02 has saved connected results; Q03-Q10 remain unfinished. Power BI is not started.

Classification with Logistic Regression and Random Forest Classifier is decided. The team-member-reported exploratory metrics are documented in docs/DataCo_Mining_Review.md; official reproducible experiment artifacts are still pending. No training or final metric is inferred by this compiler.

## Evidence boundaries and reproduction

Current static models, source controls and saved screenshots are distinguished from live runtime verification. The ninety cases do not all have matching observations. Manual Q02 lacks contribution and Manual Q03 lacks Top 10 restriction. The old DataCoDW staging/two-fact acceptance remains historical and does not validate Natural Keys runtime behavior.

Use docs/Chau_Validation_Run_Guide.md for portable offline reproduction and docs/Repository_Artifacts.md for artifact classification. Use the Natural Keys SSIS/SSAS run guides for explicit execution on an authenticated operator instance. Final DOCX/PDF belongs to the Google Drive submission outside this repository.
