# Project Status and Responsibilities

Active architecture: DataCoDW_NaturalKeys / DataCo_SSAS_NaturalKeys / cube DataCo. Status distinguishes implementation, saved evidence, offline checks and current runtime access. The latest supplied working-document export was reread: its corrected Chapter 1.1-1.2 workflow and updated Chapter 5-6 allocation are retained, not sent back for rework.

## Ownership

| Owner | Responsibility |
| --- | --- |
| Nguyen | Chapter 1.1-1.2, Chapters 2-5 and 7; warehouse, SSIS, SSAS Manual, MDX, Excel OLAP, Power BI; technical integration |
| Chau | Chapter 1.3-1.6 (Excel preparation images from Nguyen); both official mining models and all Chapter 6; report compilation/formatting/final export |

## Delivery status

- Warehouse, SSIS and SSAS Natural Keys projects exist with recorded execution/validation screenshots. No additional deploy/process/ETL is performed in this review.
- MDX Q01-Q10 implements the official specification. Q02 selected-market variants still require separate filtered-scope verification; the saved full-scope result remains valid.
- SSAS Manual Q02 is missing contribution values. Manual Q03 does not yet demonstrate a restricted Top 10. Preserve the existing images and add corrected evidence after the operator performs the missing analyses.
- Excel Q01-Q02 contains connected cached values and images. Q03 is an empty prepared sheet; Q03-Q10 remains unfinished. Correct the Q02 sales-amount caption when next editing Excel.
- Power BI is NOT STARTED. No placeholder PBIX is supplied.
- Classification is selected: Logistic Regression and Random Forest Classifier, both owned by Chau. Preliminary exploration metrics are member-reported; final code/split/evaluation artifacts and Chapter 6 are pending.
- The working report is on Google Docs; final DOCX/PDF export goes into the separate Google Drive submission, at most 100 pages. No slide task is assigned.

## Q01-Q10 consistency matrix

PASS below is bounded to the stated method. SAVED means reviewed visible historical output, not fresh runtime or every hidden row/filter.

| Q | Official specification | Workbook | MDX | SSAS Manual | Excel | Power BI |
| --- | --- | --- | --- | --- | --- | --- |
| Q01 | Monthly Sales Trend | PASS (offline contract) | PASS (static contract); saved displayed results available | SAVED (visible results) | SAVED Q01-Q02; filtered refresh not independently verified | NOT STARTED |
| Q02 | Sales and Sales Contribution by Market and Region | PASS (offline contract) | PASS (static contract); saved displayed results available | PARTIAL | SAVED Q01-Q02; filtered refresh not independently verified | NOT STARTED |
| Q03 | Top 10 Products by Sales | PASS (offline contract) | PASS (static contract); saved displayed results available | PARTIAL | NOT STARTED (result) | NOT STARTED |
| Q04 | Sales and Profitability by Product Category | PASS (offline contract) | PASS (static contract); saved displayed results available | SAVED (visible results) | NOT STARTED (result) | NOT STARTED |
| Q05 | Average Order Value by Customer Segment | PASS (offline contract) | PASS (static contract); saved displayed results available | SAVED (visible results) | NOT STARTED (result) | NOT STARTED |
| Q06 | Shipping Volume and Delivery Time by Shipping Mode | PASS (offline contract) | PASS (static contract); saved displayed results available | SAVED (visible results) | NOT STARTED (result) | NOT STARTED |
| Q07 | Late Delivery Rate by Shipping Mode | PASS (offline contract) | PASS (static contract); saved displayed results available | SAVED (visible results) | NOT STARTED (result) | NOT STARTED |
| Q08 | Late Delivery Rate by Region | PASS (offline contract) | PASS (static contract); saved displayed results available | SAVED (visible results) | NOT STARTED (result) | NOT STARTED |
| Q09 | Monthly Late Delivery Trend | PASS (offline contract) | PASS (static contract); saved displayed results available | SAVED (visible results) | NOT STARTED (result) | NOT STARTED |
| Q10 | Shipping Cancellation Rate by Market and Transaction Type | PASS (offline contract) | PASS (static contract); saved displayed results available | SAVED (visible results) | NOT STARTED (result) | NOT STARTED |

## Verification boundaries

SSAS Validation has ninety contexts; see docs/SSAS_Validation_Notes.md and reports/ssas_validation/saved_comparisons.json for per-test evidence and group totals. Exact visible counts pass from saved evidence; rounded financial/ratio displays remain partial; unmatched contexts remain NOT VERIFIED.

Current SQL and SSAS read-only connection attempts failed before results were returned (SQL encryption/security-package initialization; SSAS authentication). No current database integrity, fresh full-precision cube result, interactive client refresh, or Natural Keys rerun stability is asserted. Historical staging acceptance remains separately scoped.

## Working-document synchronization

The supplied updated outline already assigns all Chapter 5 to Nguyen and all Chapter 6 to Chau. Chapter 1.1-1.2 already describes the direct Natural Keys workflow; Chapters 2-4 match the actual models. No architectural or allocation rewrite is required. The latest supplied snapshot still describes the mining selection process and leaves 6.4/6.5 as generic algorithm headings to be named later. Record the newer confirmed classification decision in the mining outline/section 6.1 and name 6.4 Logistic Regression / 6.5 Random Forest Classifier. The existing section 1.2 exploration description may remain as process background; a brief confirmed-decision sentence can be added without rewriting it. Do not repeat updates already present on the current shared Google Docs.
