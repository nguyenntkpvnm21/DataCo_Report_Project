# DataCo Report Results Pack

Historical compilation from the earlier local snapshot. The newer approved revision `a9a1c95` contains completed SSIS acceptance and decided Q02/Q03/Q04 rules that supersede this pack's older pending statements. For the current C1-C3 assignment, use `DataCo_SSAS_Review.md`, `SSAS_Validation_Notes.md` and `reports/ssas_validation/` instead. Original result tables below are retained as historical working material.

Purpose: detailed verified results, calculation rules, source locations and missing evidence for Chau to write the report. This is an evidence inventory and table collection, not a drafted report chapter.

Compiled UTC: 2026-12-07T08:57:59.971312+00:00

## 1. How to use the results

| Evidence label | Meaning | Safe use |
| --- | --- | --- |
| CSV VERIFIED | Computed from the agreed clean CSV and checked against saved controls | Use as source-data analysis or independent baseline; do not call it an SSAS/MDX/Power BI result |
| PREPARATION RECORDED | Existing preparation notebook/workbook outputs | Use with the named notebook cell/sheet; historical notebook output is not a fresh full notebook run |
| SQL RECORDED | Nguyen's saved validation document and genuine screenshots | Use as recorded SSIS/SQL execution evidence; current review did not rerun ETL or query DataCoDW |
| DERIVED | Calculated from the displayed verified counts or sums | State numerator/denominator and display rounding |
| PENDING | No actual result or required evidence is available | Keep out of results/conclusions until executed; specifications and guides are not experimental results |

English source names and geographic labels are retained exactly as recorded. Money uses source units: no currency has been established. Exact money is shown with nine decimal places; round only in presentation. Percentages below are display-rounded to two decimal places, except missing-cell percentages where four places help reveal small nonzero counts.

## 2. Report section readiness and ownership

| Section | Available material | Evidence status | Remaining dependency |
| --- | --- | --- | --- |
| 1.3 Dataset Description | Scale, dates, grain, dictionary coverage, file scope | CSV VERIFIED / PREPARATION RECORDED | Confirm actual download location; source publication URL alone does not prove download provenance |
| 1.4 Data Quality Assessment | Missingness, duplicate keys, consistency, IQR flags, formula differences | PREPARATION RECORDED; current selected-field checks reverified | No new full preparation notebook run in this compilation |
| 1.5 Data Cleaning and Validation | Transformation counts, before/after invariants, exact money controls | PREPARATION RECORDED / CSV VERIFIED | Explain retained discrepancies; do not claim all source formulas agree |
| Chapter 2 (Nguyen) | Implemented 8 dimensions, 2 facts, mapping and review | Source reviewed; saved SQL counts corroborate | Cube-specific settings remain pending |
| 3.5 (Nguyen) | Exact CSV versus recorded SQL tables and saved screenshots | SQL RECORDED | Fresh filtered/per-mode/integrity SQL checks and paired rerun logs |
| 5.1 | Q01-Q10 specification, calculation rules and intended tool connections | Specification only | Actual cube metadata and client connection evidence |
| 5.2.1-5.2.5 (Nguyen) | Agreed questions and money baseline | No saved Q01-Q05 business-result tables across tools | Nguyen's Cube Browser/MDX; Chau's native Excel and Power BI |
| 5.2.6-5.2.10 (Chau) | Detailed CSV mode, geographic, monthly and cancellation controls below | CSV VERIFIED only | Actual Cube Browser/MDX/native Excel/Power BI matching results |
| 5.3 | Three-page dashboard mapping | Design only | Actual PBIX, screenshots and interaction tests |
| 5.4 | Source observations and qualified interpretation limits | Partial CSV observations | Completed cross-tool Q01-Q10 analysis |
| 6.5-6.6 | Feature/split/metric contract | Preparation only; no model metrics | Shared mining cohort/split, Logistic Regression, Random Forest predictions |
| Chapter 7 | Observed limitations and current technical completion | Partial | Final system and experimental outcomes |

## 3. Section 1.3: dataset facts

| Metric | Result | Evidence |
| --- | --- | --- |
| Dataset | DataCo SMART SUPPLY CHAIN FOR BIG DATA ANALYSIS | Existing preparation report / planning document |
| Main raw CSV | data/raw/DataCoSupplyChainDataset.csv | Local source file |
| Dictionary | data/raw/DescriptionDataCoSupplyChain.csv | 52 documented fields |
| Clean CSV | data/processed/DataCoSupplyChainDataset_clean.csv | All 53 source columns retained |
| Rows | 180519 | Dataset_Overview / current checks |
| Columns | 53 | Dataset_Overview |
| Observation grain | One row per Order Item Id | 180519 unique item IDs |
| Distinct orders | 65752 | Order Id may repeat across lines |
| Distinct customers | 20652 | Customer Id |
| Distinct products | 118 | Product Card Id |
| Categories | 51 | Recorded DimProduct coverage |
| Departments | 11 | Recorded DimProduct coverage |
| Markets | 5 | Recorded destination coverage |
| Regions | 23 | Recorded destination coverage |
| Distinct country names | 164 | Recorded destination coverage |
| Market/Region/Country path nodes | 167 | Q08 country control file; 167 nodes are not 167 distinct country names |
| Shipping modes | 4 | Current CSV and recorded dimension output |
| Order timestamps | 2015-01-01 00:00:00 to 2018-01-31 23:38:00 | Dataset_Overview |
| Shipping timestamps | 2015-01-03 00:00:00 to 2018-02-06 22:14:00 | Dataset_Overview |
| Calendar coverage | 2015-01-01 to 2018-02-06; 1133 continuous dates | DimDate recorded output |
| Dictionary coverage | 52/53 columns; Order Zipcode not described | Dataset_Overview / DW_Column_Assessment |
| Agreed data version | d0c66bc | Git blob identity verified |
| Clean SHA-256 | 9b1ec4caaedcfb08a2bcf26864ddb50893e49f1a98634a0bff9f25f03b153652 | baseline.json |
| Clean Git blob | e4810fec59e99bb42976c857c683bf5243154939 | baseline.json |

Publication URL recorded by the project: https://data.mendeley.com/datasets/8gx2fvg2k6/5. This compilation did not browse or independently verify that website. Confirm the group's actual download source when citing provenance. Access logs are supplementary and excluded from the analytical pipeline: no reliable shared Order Id/Customer Id key has been established. January 2018 is the only observed order month of 2018.

## 4. Section 1.4: data quality results

### 4.1 Missing values and duplicate records

| Column | Missing cells | Missing percentage | Treatment |
| --- | --- | --- | --- |
| Product Description | 180519 | 100.0000% | Retain clean-source column; exclude from analytical DW |
| Order Zipcode | 155679 | 86.2397% | Retain source missingness; not required by implemented DW |
| Customer Lname | 8 | 0.0044% | No imputation; excluded from analytical DW |
| Customer Zipcode | 3 | 0.0017% | Read lexical source as text; no imputation |

| Check | Observed count | Meaning |
| --- | --- | --- |
| Exact duplicate rows | 0 | None found. |
| Duplicate Order Item Id | 0 | Order Item Id is unique. |
| Repeated Order Id rows | 114767 | Expected at order-item grain. |
| Distinct Order Id | 65752 | Count distinct orders, not item rows. |

Total missing cells: 336209 before and after cleaning. Repeated Order Id rows are expected at item grain; removing them would discard valid order items. Product Description has no observed values, so an IQR count of zero for that column is not evidence of usable data.

### 4.2 Consistency and equivalent columns

Evidence group: Order

| Entity/key or pair A | Attribute/check or pair B | Count | Count meaning |
| --- | --- | --- | --- |
| Order Id | Customer Id | 0 | Entities with conflicting attributes |
| Order Id | Order Customer Id | 0 | Entities with conflicting attributes |
| Order Id | order date (DateOrders) | 0 | Entities with conflicting attributes |
| Order Id | shipping date (DateOrders) | 0 | Entities with conflicting attributes |
| Order Id | Shipping Mode | 0 | Entities with conflicting attributes |
| Order Id | Delivery Status | 0 | Entities with conflicting attributes |
| Order Id | Late_delivery_risk | 0 | Entities with conflicting attributes |
| Order Id | Order Status | 0 | Entities with conflicting attributes |
| Order Id | Type | 0 | Entities with conflicting attributes |
| Order Id | Market | 0 | Entities with conflicting attributes |
| Order Id | Order City | 0 | Entities with conflicting attributes |
| Order Id | Order State | 0 | Entities with conflicting attributes |
| Order Id | Order Country | 0 | Entities with conflicting attributes |
| Order Id | Order Region | 0 | Entities with conflicting attributes |
| Order Id | Order Zipcode | 0 | Entities with conflicting attributes |

Evidence group: Customer

| Entity/key or pair A | Attribute/check or pair B | Count | Count meaning |
| --- | --- | --- | --- |
| Customer Id | Customer Fname | 0 | Entities with conflicting attributes |
| Customer Id | Customer Lname | 0 | Entities with conflicting attributes |
| Customer Id | Customer Segment | 0 | Entities with conflicting attributes |
| Customer Id | Customer City | 0 | Entities with conflicting attributes |
| Customer Id | Customer State | 0 | Entities with conflicting attributes |
| Customer Id | Customer Country | 0 | Entities with conflicting attributes |
| Customer Id | Customer Street | 0 | Entities with conflicting attributes |
| Customer Id | Customer Zipcode | 0 | Entities with conflicting attributes |

Evidence group: Product

| Entity/key or pair A | Attribute/check or pair B | Count | Count meaning |
| --- | --- | --- | --- |
| Product Card Id | Product Name | 0 | Entities with conflicting attributes |
| Product Card Id | Product Price | 0 | Entities with conflicting attributes |
| Product Card Id | Category Id | 0 | Entities with conflicting attributes |
| Product Card Id | Category Name | 0 | Entities with conflicting attributes |
| Product Card Id | Department Id | 0 | Entities with conflicting attributes |
| Product Card Id | Department Name | 0 | Entities with conflicting attributes |
| Product Card Id | Product Status | 0 | Entities with conflicting attributes |
| Product Card Id | Product Image | 0 | Entities with conflicting attributes |

Evidence group: Shipping / delivery

| Entity/key or pair A | Attribute/check or pair B | Count | Count meaning |
| --- | --- | --- | --- |
| Not applicable | Order date parse failures | 0 | Failing rows |
| Not applicable | Shipping date parse failures | 0 | Failing rows |
| Not applicable | Shipping date earlier than order date | 0 | Failing rows |
| Not applicable | Real shipping days differ from calendar-day difference | 0 | Failing rows |
| Not applicable | Late_delivery_risk conflicts with Delivery Status | 0 | Failing rows |

Evidence group: Equivalent columns

| Entity/key or pair A | Attribute/check or pair B | Count | Count meaning |
| --- | --- | --- | --- |
| Customer Id | Order Customer Id | 0 | Mismatching rows |
| Product Card Id | Order Item Cardprod Id | 0 | Mismatching rows |
| Category Id | Product Category Id | 0 | Mismatching rows |
| Product Price | Order Item Product Price | 0 | Mismatching rows |
| Benefit per order | Order Profit Per Order | 0 | Mismatching rows |
| Sales per customer | Order Item Total | 0 | Mismatching rows |

Evidence group: Cancellation labels

| Entity/key or pair A | Attribute/check or pair B | Count | Count meaning |
| --- | --- | --- | --- |
| Not applicable | Order Status = CANCELED | 1367 | Distinct orders, not a failure count |
| Not applicable | Delivery Status = Shipping canceled | 2855 | Distinct orders, not a failure count |
| Not applicable | Both labels on the same order | 1367 | Distinct orders, not a failure count |
| Not applicable | Order canceled but shipment status differs | 0 | Distinct orders, not a failure count |
| Not applicable | Shipment canceled but order status differs | 1488 | Distinct orders, not a failure count |

The date checks compare real shipping days with calendar-date difference, not elapsed hours divided by 24. Shipping canceled is not equivalent to on-time delivery. Order Status=CANCELED (1367 orders) differs from Delivery Status=Shipping canceled (2855 orders); 1488 shipping-canceled orders have another Order Status.

### 4.3 Source formula comparisons

| Comparison | Comparable rows | Mismatch rows after rounding to 2 decimals | Maximum absolute difference | Decision |
| --- | --- | --- | --- | --- |
| Sales vs product price x quantity | 180519 | 0 | 2.289999997628911e-05 | Report discrepancy; do not recalculate or overwrite source values. |
| Order Item Total vs Sales - Discount | 180519 | 4613 | 0.01001354999999648 | Report discrepancy; do not recalculate or overwrite source values. |
| Discount vs Sales x Discount Rate | 180519 | 11175 | 9.999397400010011 | Report discrepancy; do not recalculate or overwrite source values. |

Keep recorded source values. The 4613 net-sales differences must not be silently corrected by replacing Order Item Total with Sales minus Discount. Profit uses Order Profit Per Order; do not also add the equivalent Benefit per order column.

### 4.4 IQR flags

Recorded numeric results only. The source workbook's interpretation strings contain damaged text, so they are not copied. IQR flags identify values to review, not proven errors. Identifier and binary columns are not interpretable as ordinary numeric outliers. Flags across columns overlap and must not be summed as unique records.

| Column | Q1 | Q3 | IQR | Lower bound | Upper bound | Flagged rows | Flagged percentage |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Benefit per order | 7 | 64.80000305 | 57.80000305 | -79.70000457500001 | 151.500007625 | 18942 | 10.49 |
| Order Profit Per Order | 7 | 64.80000305 | 57.80000305 | -79.70000457500001 | 151.500007625 | 18942 | 10.49 |
| Order Item Profit Ratio | 0.079999998 | 0.360000014 | 0.280000016 | -0.3400000259999999 | 0.7800000379999998 | 17300 | 9.58 |
| Order Item Discount | 5.400000095 | 29.98999977 | 24.589999675 | -31.4849994175 | 66.8749992825 | 7537 | 4.18 |
| Order Item Product Price | 50 | 199.9900055 | 149.9900055 | -174.98500825 | 424.97501375 | 2048 | 1.13 |
| Product Price | 50 | 199.9900055 | 149.9900055 | -174.98500825 | 424.97501375 | 2048 | 1.13 |
| Sales per customer | 104.3799973 | 247.3999939 | 143.0199966 | -110.1499976 | 461.9299888 | 1943 | 1.08 |
| Order Item Total | 104.3799973 | 247.3999939 | 143.0199966 | -110.1499976 | 461.9299888 | 1943 | 1.08 |
| Longitude | -98.44631195 | -66.37058258 | 32.07572936999999 | -146.559906005 | -18.25698852500002 | 1414 | 0.78 |
| Customer Id | 3258.5 | 9779 | 6520.5 | -6522.25 | 19559.75 | 1198 | 0.66 |
| Order Customer Id | 3258.5 | 9779 | 6520.5 | -6522.25 | 19559.75 | 1198 | 0.66 |
| Sales | 119.9800034 | 299.9500122 | 179.9700088 | -149.9750098000001 | 569.9050254000001 | 488 | 0.27 |
| Department Id | 4 | 7 | 3 | -0.5 | 11.5 | 362 | 0.2 |
| Latitude | 18.26543236 | 39.27961731 | 21.01418495 | -13.255845065 | 70.800894735 | 9 | 0 |
| Customer Zipcode | 725 | 78207 | 77482 | -115498 | 194430 | 0 | 0 |
| Order Id | 18057 | 54144 | 36087 | -36073.5 | 108274.5 | 0 | 0 |
| Late_delivery_risk | 0 | 1 | 1 | -1.5 | 2.5 | 0 | 0 |
| Days for shipment (scheduled) | 2 | 4 | 2 | -1 | 7 | 0 | 0 |
| Days for shipping (real) | 2 | 5 | 3 | -2.5 | 9.5 | 0 | 0 |
| Category Id | 18 | 45 | 27 | -22.5 | 85.5 | 0 | 0 |
| Order Item Id | 45130.5 | 135389.5 | 90259 | -90258 | 270778 | 0 | 0 |
| Order Item Quantity | 1 | 3 | 2 | -2 | 6 | 0 | 0 |
| Order Item Cardprod Id | 403 | 1004 | 601 | -498.5 | 1905.5 | 0 | 0 |
| Order Item Discount Rate | 0.039999999 | 0.159999996 | 0.119999997 | -0.1399999965 | 0.3399999915 | 0 | 0 |
| Order Zipcode | 23464 | 90008 | 66544 | -76352 | 189824 | 0 | 0 |
| Product Card Id | 403 | 1004 | 601 | -498.5 | 1905.5 | 0 | 0 |
| Product Category Id | 18 | 45 | 27 | -22.5 | 85.5 | 0 | 0 |
| Product Description | Not available | Not available | Not available | Not available | Not available | 0 | 0 |
| Product Status | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

### 4.5 Domain/range checks

| Rule | Violation count |
| --- | --- |
| Order Item Product Price <= 0 | 0 |
| Sales <= 0 | 0 |
| Order Item Quantity <= 0 | 0 |
| Order Item Discount < 0 | 0 |
| Order Item Discount > Sales | 0 |
| Order Item Discount Rate outside [0, 1] | 0 |
| Days for shipping (real) < 0 | 0 |
| Days for shipment (scheduled) < 0 | 0 |
| Late_delivery_risk outside {0, 1} | 0 |
| Product Status outside {0, 1} | 0 |
| Latitude outside [-90, 90] | 0 |
| Longitude outside [-180, 180] | 0 |

These checks found zero violations for the listed rules only. They do not establish that every source attribute is semantically correct. Product Status is constant 0. Latitude/Longitude analytical meaning remains unconfirmed. There are 33784 negative-profit item rows; they are retained as valid recorded values, not automatically treated as errors.

## 5. Section 1.5: cleaning actions and validation

| Column | Transformation | Affected/nonmissing values | Interpretation |
| --- | --- | --- | --- |
| Category Name | Cast to nullable string; trim leading/trailing whitespace; blank-only to missing | 1475 | Values trimmed |
| Customer Street | Cast to nullable string; trim leading/trailing whitespace; blank-only to missing | 1829 | Values trimmed |
| Department Name | Cast to nullable string; trim leading/trailing whitespace; blank-only to missing | 362 | Values trimmed |
| Order Region | Cast to nullable string; trim leading/trailing whitespace; blank-only to missing | 17925 | Values trimmed |
| Product Image | Cast to nullable string; trim leading/trailing whitespace; blank-only to missing | 886 | Values trimmed |
| Product Name | Cast to nullable string; trim leading/trailing whitespace; blank-only to missing | 1774 | Values trimmed |
| order date (DateOrders) | Parse with format %m/%d/%Y %H:%M to datetime64[ns] | 180519 | Nonmissing timestamps parsed, not business values corrected |
| shipping date (DateOrders) | Parse with format %m/%d/%Y %H:%M to datetime64[ns] | 180519 | Nonmissing timestamps parsed, not business values corrected |
| Customer Zipcode | Read lexical source value as nullable string; trim whitespace | 180516 | Nonmissing lexical codes read as text, not a count of corrected errors |
| Order Zipcode | Read lexical source value as nullable string; trim whitespace | 24840 | Nonmissing lexical codes read as text, not a count of corrected errors |

Total leading/trailing-whitespace cells trimmed: 24251. This is a cell count, not 24251 distinct rows. No missing value imputation, row deletion, column deletion, measure rounding or measure recomputation was introduced. Personal source examples from Standardization_Log are deliberately omitted.

| Invariant | Raw | Clean |
| --- | --- | --- |
| Rows | 180519 | 180519 |
| Columns | 53 | 53 |
| Missing cells | 336209 | 336209 |
| Exact duplicate rows | 0 | 0 |
| Duplicate Order Item Id | 0 | 0 |
| Repeated Order Id rows | 114767 | 114767 |
| Trimmed text cells | 24251 | 0 |

| Phase 5 validation | Passed | Saved detail |
| --- | --- | --- |
| Row count preserved | PASS | raw=180519, clean=180519 |
| Column count preserved | PASS | raw=53, clean=53 |
| Column names and order preserved | PASS | Cleaned table retains source schema and order. |
| Missing count preserved | PASS | raw=336209, clean=336209 |
| Per-column missing pattern preserved | PASS | columns with changed missing count=0 |
| Exact duplicate rows unchanged | PASS | raw=0, clean=0 |
| Order Item Id remains unique | PASS | duplicate keys=0 |
| Order Id repeats are preserved | PASS | repeated item rows=114767 |
| Raw dataframe unchanged | PASS | Compared to deep snapshot made before transformations. |
| All date values preserved after parsing | PASS | Raw dates parsed using the documented source format. |
| Text whitespace removed | PASS | Checked text and postal-code columns. |
| Domain checks pass on clean data | PASS | All listed domain rules have zero violations. |
| Entity consistency passes on clean data | PASS | Order, customer, and product attribute mapping. |
| Equivalent columns still match | PASS | All six source column pairs. |
| Numeric measures unchanged | PASS | No rounding or recalculation applied. |
| Negative profit retained | PASS | Negative source values remain unchanged. |

Recorded Phase 5 result: 16/16 PASS. The preparation notebook also records 7 export checks and 5 report-file checks; these are checks of saved artifacts, not additional independent business findings. No full preparation-notebook execution was performed for this compilation.

| Measure | Raw sum | Clean sum | Clean minus raw |
| --- | --- | --- | --- |
| Sales | 36784735.013379846 | 36784735.013379846 | 0.000000000 |
| Order Item Discount | 3730378.402592569 | 3730378.402592569 | 0.000000000 |
| Order Item Total | 33054402.380216615 | 33054402.380216615 | 0.000000000 |
| Order Profit Per Order | 3966902.974050357 | 3966902.974050357 | 0.000000000 |
| Order Item Quantity | 384079 | 384079 | 0 |

| Order-grain check recomputed for this pack | Result |
| --- | --- |
| Orders with multiple item rows | 45902 |
| Multi-item orders with different recorded line profits | 45902 |
| Single-item orders | 19850 |

The varying line profits support the chosen recorded item-profit aggregation. They do not justify summing the redundant profit alias or establish external accounting semantics.

## 6. Chapter 2 and section 3.5: implemented warehouse results

| Object | Recorded rows | Grain / role |
| --- | --- | --- |
| StgDataCo | 180519 | 32 selected source columns |
| DimDate | 1133 | Continuous calendar; Order Date and Shipping Date roles |
| DimCustomer | 20652 | Unique CustomerId |
| DimProduct | 118 | Unique ProductId; item fact only |
| DimDestination | 3772 | Unique Market/Region/Country/State/City tuple |
| DimShippingMode | 4 | Unique descriptive business value |
| DimTransactionType | 4 | Unique descriptive business value |
| DimOrderStatus | 9 | Unique descriptive business value |
| DimDeliveryStatus | 4 | Unique descriptive business value |
| FactOrderItem | 180519 | One row per Order Item Id |
| FactOrderDelivery | 65752 | One row per Order Id |

| Implemented rule | Evidence / value |
| --- | --- |
| Money columns | DECIMAL(19,9) in staging and item fact; SSIS numeric metadata precision 19 / scale 9 |
| Staging timestamps | DATETIME2(0) |
| Text | UTF-8 CSV; Unicode conversion; NVARCHAR(100) destination text |
| Mandatory staging IDs | Order Item Id, Order Id, Customer Id, Product Card Id |
| Fact relationships | 17 non-null FK roles declared; Product joins item fact only |
| Date generation | Continuous minimum-to-maximum from both order and shipping timestamps |
| Execution sequence | Master_ETL -> staging -> dimensions -> facts; item fact precedes delivery fact |
| Staging rerun | TRUNCATE and reload |
| Dimension/fact rerun | Insert unseen keys; no source updates, deletions or slowly changing dimensions |
| Error handling | Conversion/truncation fails component; no separate rejected-row file or custom ETL audit trail |

### 6.1 Exact financial control table

| Metric | Full CSV | Main sales CSV | Recorded SQL full staging/item fact |
| --- | --- | --- | --- |
| Item rows | 180519 | 172765 | 180519 |
| Distinct item IDs | 180519 | 172765 | 180519 |
| Distinct order IDs | 65752 | 62897 | 65752 |
| Gross Sales | 36784735.013379846 | 35214429.653478296 | 36784735.013379846 |
| Discount | 3730378.402592569 | 3569808.322443083 | 3730378.402592569 |
| Sales Value | 33054402.380216615 | 31644665.075944044 | 33054402.380216615 |
| Profit | 3966902.974050357 | 3806420.633869131 | 3966902.974050357 |

| Quantity scope | CSV | Recorded SQL |
| --- | --- | --- |
| Full | 384079 | 384079 |
| Main sales | 367591 | PENDING |

Full SQL aggregates above are corroborated by saved staging/fact evidence and independently agree with CSV (zero difference). Main-sales SQL financial/count results have not been captured and remain PENDING. Main sales excludes Delivery Status=Shipping canceled.

### 6.2 Order-level control table

| Metric | CSV | Recorded SQL | Comparison |
| --- | --- | --- | --- |
| Total orders | 65752 | 65752 | Exact counts match |
| Shipping-canceled orders | 2855 | 2855 | Exact counts match |
| Eligible orders | 62897 | 62897 | Exact counts match |
| Late orders | 36048 | 36048 | Exact counts match |
| Actual shipping day sum | 230191 | 230191 | Exact sums match |
| Scheduled shipping day sum | 192931 | 192931 | Exact sums match |
| Eligible actual shipping day sum | 220235 | 220235 | Exact sums match |
| Late rate | 57.31% | 57.31% | Recorded SQL is display-rounded; compare 36048/62897 first |
| Average eligible actual days | 3.5015 | No directly captured SQL average | Derivable from observed 220235/62897; do not label it a directly observed SQL value |
| Shipping cancellation rate | 4.34% | Not directly captured as a SQL rate | Derived from verified counts 2855/65752 |

### 6.3 Ratios and scope rules for writing

| Measure | Definition | Derived main-sales/all-order value |
| --- | --- | --- |
| Sales Value | SUM(Order Item Total); main sales excludes shipping cancellations | 31644665.075944044 |
| Profit | SUM(Order Profit Per Order); identical main-sales filter | 3806420.633869131 |
| AOV | Sales Value / DISTINCTCOUNT(Order Id) in identical main-sales context | 503.1188 |
| Profit Margin | SUM(Profit) / SUM(Sales Value) in identical main-sales context | 12.03% |
| Late Rate | Eligible late orders / eligible orders | 57.31% |
| Average Actual Shipping Days | Eligible actual shipping days / eligible orders | 3.5015 |
| Cancellation Rate | Shipping-canceled orders / all orders | 4.34% |

Rates and averages at totals must use summed numerators and denominators. Do not average subgroup percentages or AOVs. Return blank/undefined for zero denominator. Default time context is Order Date. Do not directly join the two facts to sum measures. Product filters do not define a delivery-fact relationship.

### 6.4 Evidence boundaries and review findings

| Finding | Observed fact | Status / owner |
| --- | --- | --- |
| Mapping/code late-flag guard | Mapping specifies eligible AND risk=1; delivery SQL/package tests risk alone. Current CSV has zero canceled+risk=1 conflicts | Nguyen review; no current-snapshot aggregate discrepancy |
| Order-conflict preflight | Source SELECT DISTINCT does not resolve conflicting order tuples; independent current CSV checks pass | Proposed robustness improvement for Nguyen; no source modification made |
| Rerun evidence | Validation document states rerun succeeded; one master-success screenshot exists | No independently timestamped paired before/after run logs |
| Live integrity checks | DDL declares keys/constraints | Deployed types, FK orphans and constraint trust remain unverified live |
| Recorded SQL reconciliation | 34 same-scope observations match; 7 filtered comparisons lack output | Not a fresh SQL execution; additional mode/runtime checks also pending |
| Verification counts | 70 CSV/control checks and 21 final preservation/boundary checks pass; six notebook code cells execute | Development/validation evidence, not model-performance metrics |

## 7. Sections 5.2.6 and 5.2.7: shipping-mode results (CSV only)

| Shipping Mode | Total orders | Canceled | Eligible | Late | Eligible day sum | Late Rate | Average eligible days |
| --- | --- | --- | --- | --- | --- | --- | --- |
| First Class | 10079 | 477 | 9602 | 9602 | 19204 | 100.00% | 2.0000 |
| Same Day | 3571 | 164 | 3407 | 1648 | 1648 | 48.37% | 0.4837 |
| Second Class | 12778 | 522 | 12256 | 9803 | 49060 | 79.99% | 4.0029 |
| Standard Class | 39324 | 1692 | 37632 | 14995 | 150323 | 39.85% | 3.9946 |
| Total | 65752 | 2855 | 62897 | 36048 | 220235 | 57.31% | 3.5015 |

Observation limits: First Class has 9602 late out of 9602 eligible orders in this historical dataset. Standard Class has the largest total order count. These comparisons are descriptive; they do not demonstrate that choosing a mode causes a delay. Same Day has scheduled day value 0 in the source control; average actual days is 1648/3407. Per-mode SQL and all cube/client results remain PENDING.

## 8. Section 5.2.8: geographical late delivery (CSV only)

Country scope: 167 Market/Region/Country path nodes; 65 nodes meet the >=100 eligible-order requirement and 102 do not. Distinct country names are not the same as hierarchy nodes. The table below orders equal rates alphabetically for display only; no approved ranking tie-break rule is inferred.

| Market | Region | Country | Eligible | Late | Late Rate |
| --- | --- | --- | --- | --- | --- |
| Europe | Northern Europe | Irlanda | 179 | 113 | 63.13% |
| Pacific Asia | Eastern Asia | Corea del Sur | 267 | 167 | 62.55% |
| LATAM | South America | Chile | 233 | 144 | 61.80% |
| Europe | Western Europe | Suiza | 122 | 75 | 61.48% |
| LATAM | South America | Venezuela | 302 | 184 | 60.93% |
| Africa | Central Africa | República Democrática del Congo | 317 | 193 | 60.88% |
| Pacific Asia | Southeast Asia | Malasia | 247 | 149 | 60.32% |
| Europe | Eastern Europe | Rusia | 309 | 185 | 59.87% |
| LATAM | Central America | Nicaragua | 959 | 572 | 59.65% |
| Europe | Western Europe | Bélgica | 236 | 140 | 59.32% |

Complete regional table; no country >=100 threshold is applied to these region totals:

| Market | Region | Total | Eligible | Late | Late Rate |
| --- | --- | --- | --- | --- | --- |
| Africa | Central Africa | 556 | 533 | 320 | 60.04% |
| Africa | East Africa | 613 | 589 | 348 | 59.08% |
| Africa | North Africa | 1064 | 1013 | 578 | 57.06% |
| Africa | Southern Africa | 398 | 380 | 214 | 56.32% |
| Africa | West Africa | 1223 | 1174 | 626 | 53.32% |
| Europe | Eastern Europe | 1292 | 1246 | 723 | 58.03% |
| Europe | Northern Europe | 3716 | 3564 | 1996 | 56.00% |
| Europe | Southern Europe | 3543 | 3390 | 1895 | 55.90% |
| Europe | Western Europe | 10010 | 9563 | 5585 | 58.40% |
| LATAM | Caribbean | 2806 | 2675 | 1487 | 55.59% |
| LATAM | Central America | 9396 | 9001 | 5156 | 57.28% |
| LATAM | South America | 4979 | 4738 | 2696 | 56.90% |
| Pacific Asia | Central Asia | 184 | 180 | 102 | 56.67% |
| Pacific Asia | Eastern Asia | 3318 | 3171 | 1818 | 57.33% |
| Pacific Asia | Oceania | 4362 | 4175 | 2382 | 57.05% |
| Pacific Asia | South Asia | 3335 | 3219 | 1865 | 57.94% |
| Pacific Asia | Southeast Asia | 4356 | 4173 | 2421 | 58.02% |
| Pacific Asia | West Asia | 2022 | 1935 | 1132 | 58.50% |
| USCA | Canada | 309 | 291 | 153 | 52.58% |
| USCA | East of USA | 2323 | 2219 | 1276 | 57.50% |
| USCA | South of  USA | 1345 | 1280 | 753 | 58.83% |
| USCA | US Center | 1935 | 1852 | 1071 | 57.83% |
| USCA | West of USA | 2667 | 2536 | 1451 | 57.22% |

The complete 167-node country table is `reports/validation/Q08_countries_csv.csv`. Preserve Market/Region/Country context; do not silently collapse the repeated country label Estados Unidos across regions. Apply eligibility threshold after the same external filters used for rate calculation. Rates from small samples are unstable; no causal geographic explanation has been established.

## 9. Section 5.2.9: monthly late delivery (CSV only)

| Order Year-Month | Total | Canceled | Eligible | Late | Late Rate | Average eligible days |
| --- | --- | --- | --- | --- | --- | --- |
| 2015-01 | 1787 | 74 | 1713 | 963 | 56.22% | 3.5546 |
| 2015-02 | 1585 | 80 | 1505 | 871 | 57.87% | 3.5136 |
| 2015-03 | 1781 | 79 | 1702 | 978 | 57.46% | 3.4577 |
| 2015-04 | 1710 | 71 | 1639 | 927 | 56.56% | 3.5656 |
| 2015-05 | 1776 | 92 | 1684 | 969 | 57.54% | 3.4685 |
| 2015-06 | 1725 | 74 | 1651 | 941 | 57.00% | 3.5536 |
| 2015-07 | 1763 | 59 | 1704 | 963 | 56.51% | 3.4660 |
| 2015-08 | 1762 | 84 | 1678 | 966 | 57.57% | 3.4642 |
| 2015-09 | 1706 | 72 | 1634 | 951 | 58.20% | 3.5435 |
| 2015-10 | 1775 | 79 | 1696 | 973 | 57.37% | 3.4770 |
| 2015-11 | 1729 | 71 | 1658 | 941 | 56.76% | 3.5151 |
| 2015-12 | 1805 | 74 | 1731 | 988 | 57.08% | 3.4622 |
| 2016-01 | 1772 | 69 | 1703 | 998 | 58.60% | 3.5173 |
| 2016-02 | 1650 | 76 | 1574 | 893 | 56.73% | 3.5902 |
| 2016-03 | 1764 | 64 | 1700 | 987 | 58.06% | 3.4894 |
| 2016-04 | 1706 | 76 | 1630 | 925 | 56.75% | 3.5000 |
| 2016-05 | 1763 | 88 | 1675 | 971 | 57.97% | 3.4937 |
| 2016-06 | 1690 | 73 | 1617 | 968 | 59.86% | 3.5665 |
| 2016-07 | 1758 | 96 | 1662 | 922 | 55.48% | 3.4525 |
| 2016-08 | 1766 | 68 | 1698 | 983 | 57.89% | 3.5088 |
| 2016-09 | 1730 | 66 | 1664 | 949 | 57.03% | 3.4838 |
| 2016-10 | 1776 | 73 | 1703 | 976 | 57.31% | 3.4404 |
| 2016-11 | 1721 | 82 | 1639 | 935 | 57.05% | 3.5333 |
| 2016-12 | 1763 | 73 | 1690 | 990 | 58.58% | 3.4728 |
| 2017-01 | 1745 | 60 | 1685 | 940 | 55.79% | 3.5484 |
| 2017-02 | 1614 | 76 | 1538 | 879 | 57.15% | 3.4811 |
| 2017-03 | 1782 | 72 | 1710 | 984 | 57.54% | 3.4637 |
| 2017-04 | 1739 | 73 | 1666 | 917 | 55.04% | 3.5300 |
| 2017-05 | 1763 | 91 | 1672 | 965 | 57.72% | 3.4468 |
| 2017-06 | 1676 | 71 | 1605 | 911 | 56.76% | 3.5377 |
| 2017-07 | 1776 | 83 | 1693 | 966 | 57.06% | 3.4554 |
| 2017-08 | 1768 | 73 | 1695 | 981 | 57.88% | 3.5091 |
| 2017-09 | 1723 | 83 | 1640 | 941 | 57.38% | 3.5110 |
| 2017-10 | 2101 | 82 | 2019 | 1137 | 56.32% | 3.4770 |
| 2017-11 | 2055 | 99 | 1956 | 1132 | 57.87% | 3.5266 |
| 2017-12 | 2124 | 93 | 2031 | 1172 | 57.71% | 3.4958 |
| 2018-01 | 2123 | 86 | 2037 | 1195 | 58.66% | 3.5017 |

All 37 month rows reconcile to the overall order/eligible/late totals. Months use Order Date, sorted by YYYY-MM. January 2018 is partial-year coverage, not a full 2018 total. No correlation coefficient, significance test or causal claim was computed.

## 10. Section 5.2.10: cancellation by transaction type and market (CSV only)

| Transaction type | Market | Total orders | Canceled orders | Cancellation Rate |
| --- | --- | --- | --- | --- |
| CASH | Africa | 405 | 0 | 0.00% |
| CASH | Europe | 2035 | 0 | 0.00% |
| CASH | LATAM | 1935 | 0 | 0.00% |
| CASH | Pacific Asia | 1935 | 0 | 0.00% |
| CASH | USCA | 939 | 0 | 0.00% |
| DEBIT | Africa | 1503 | 0 | 0.00% |
| DEBIT | Europe | 7210 | 0 | 0.00% |
| DEBIT | LATAM | 6535 | 0 | 0.00% |
| DEBIT | Pacific Asia | 6744 | 0 | 0.00% |
| DEBIT | USCA | 3348 | 0 | 0.00% |
| PAYMENT | Africa | 854 | 0 | 0.00% |
| PAYMENT | Europe | 4312 | 0 | 0.00% |
| PAYMENT | LATAM | 3878 | 0 | 0.00% |
| PAYMENT | Pacific Asia | 4134 | 0 | 0.00% |
| PAYMENT | USCA | 1908 | 0 | 0.00% |
| TRANSFER | Africa | 1092 | 165 | 15.11% |
| TRANSFER | Europe | 5004 | 798 | 15.95% |
| TRANSFER | LATAM | 4833 | 767 | 15.87% |
| TRANSFER | Pacific Asia | 4764 | 724 | 15.20% |
| TRANSFER | USCA | 2384 | 401 | 16.82% |

Transaction-type totals

| Type | Total orders | Canceled orders | Cancellation Rate |
| --- | --- | --- | --- |
| CASH | 7249 | 0 | 0.00% |
| DEBIT | 25340 | 0 | 0.00% |
| PAYMENT | 15086 | 0 | 0.00% |
| TRANSFER | 18077 | 2855 | 15.79% |

Market totals

| Market | Total orders | Canceled orders | Cancellation Rate |
| --- | --- | --- | --- |
| Africa | 3854 | 165 | 4.28% |
| Europe | 18561 | 798 | 4.30% |
| LATAM | 17181 | 767 | 4.46% |
| Pacific Asia | 17577 | 724 | 4.12% |
| USCA | 8579 | 401 | 4.67% |

Grand total: 2855/65752 = 4.34%. All 20 Type x Market combinations reconcile. Use Delivery Status=Shipping canceled, not Order Status=CANCELED. Group percentages are recalculated from counts. Associations do not prove that a transaction type causes cancellations.

## 11. Q01-Q05 and mining: results not yet available

| Item | Existing material | Missing actual results |
| --- | --- | --- |
| Q01 | Question, fields, time convention and financial baseline | Monthly/quarterly/yearly sales-profit results across tools |
| Q02 | Question and destination mapping | Market/region sales-profit contribution results; approved share denominator |
| Q03 | Product identity and Top 10 specification | Actual filtered Top 10 product table across tools; confirmed tie policy |
| Q04 | Category attributes and weighted-margin formula | Actual category analysis; approved high/low boundaries |
| Q05 | Customer segment, Order Id and AOV formula | Actual per-segment sales/distinct orders/AOV across tools |
| SSAS/MDX | Measure and query contracts | Processed DataCo cube, verified names, executed queries and genuine screenshots |
| Excel/Power BI | Native Pivot field guide and dashboard map | Actual connected PivotTables, PBIX and cross-tool matching results |
| Mining dataset | Proposed 62897 eligible orders; target definition | Agreed feature pipeline, temporal split IDs/hashes, label-availability checks |
| Random Forest | Readiness contract only | Trained model, parameters, confusion matrix, Accuracy, Precision, Recall, F1, ROC-AUC and predictions |
| Model comparison | Comparison acceptance criteria | Actual Logistic Regression and Random Forest results on identical test orders |

Do not reuse IQR percentages, validation PASS counts or historical class proportions as model accuracy. No predictive model was trained. No operational savings, production-readiness result or causal effect has been measured.

## 12. Evidence and source index

| Material | Exact location | Use |
| --- | --- | --- |
| Data profile and preparation tables | ../reports/DataCo_Preparation_Summary.xlsx | Dataset_Overview; Missing_Values; Duplicates; Outliers; Domain_Checks; Consistency_Checks; Formula_Checks; Standardization_Log; Before_After |
| Preparation workflow | ../notebooks/DataCo_Data_Preparation.ipynb | Phases 1-8 and saved outputs |
| Q01-Q10 specification and reconciliation | ../reports/DataCo_Analysis_Validation.xlsx | Q01-Q10; Staging Validation |
| Executed independent baseline notebook | ../notebooks/DataCo_Analysis_Validation.ipynb | Six code cells and captured outputs |
| Exact CSV and recorded SQL controls | ../reports/validation/baseline.json | Hashes, dimensions, counts, full-precision money, comparisons |
| Every same-scope comparison | ../reports/validation/csv_sql_reconciliation.csv | Observed CSV/SQL/difference/status/evidence |
| Warehouse mapping | Source_to_Warehouse_Mapping.md | 32 source fields, types, keys and measures |
| Warehouse implementation review | DataCo_DW_Review.md | Q01-Q10 traceability, findings and limitations |
| Recorded SQL output | SSIS_Validation_Results.md | Staging/dimension/fact tables; original rerun statement |
| Schema figure | images/DataCo_DW_Schema.png | Figure 2.1 architecture |
| Master success screenshot | images/SSIS_Master_ETL_Success.png | Successful three-task ETL execution evidence |
| Staging screenshot | images/SSIS_Staging_Validation.png | Counts, exact money totals, canceled/late/negative-profit counts |
| Dimensions screenshot | images/SSIS_Dimensions_Validation.png | Dimension counts, date range and destination coverage |
| Facts screenshot | images/SSIS_Facts_Validation.png | Item quantities/money, order flags, day sums, rounded late percentage |
| Pending SQL queries | ../sql/10_Chau_Validation_ReadOnly.sql | Read-only script, not yet executed against SQL Server |
| Current task status | Chau_Task_Status.md | DONE versus BLOCKED; excludes assumptions of completed cube/mining |
| Reproduction instructions | Chau_Validation_Run_Guide.md | Interpreters, scripts and evidence boundaries |

Screenshots are existing repository evidence. No new screenshots or charts are fabricated by this compilation. The notebook/source files preserve exact data; the displayed tables use the stated presentation precision. Do not describe the logical MDX/Pivot/dashboard guides as completed applications.

## 13. Checks performed for this compilation

| Check | Result |
| --- | --- |
| Clean hash equals previously verified source hash | PASS |
| Four raw monetary sums equal clean monetary sums using Decimal | PASS |
| Raw quantity sum equals clean quantity sum | PASS |
| Monthly order/eligible/late counts reconcile to overall controls | PASS |
| Type x Market total/canceled counts reconcile to overall controls | PASS |
| No source/raw/clean/workbook/SQL/SSIS changes by compiler | Read-only inputs; only this pack is written |
| Live SQL/SSAS/client execution during compilation | Not performed |
| Git add/commit/push during compilation | Not performed |

