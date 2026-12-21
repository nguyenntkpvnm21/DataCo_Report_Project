# Project Status and Responsibilities

Active architecture: `DataCoDW_NaturalKeys`, `DataCo_SSAS_NaturalKeys` and cube `DataCo`. The December 18 task establishes ownership. The December 21 task covers final review, report compilation and submission.

## Ownership

| Owner | Responsibility |
| --- | --- |
| Nguyen | Chapter 1.1-1.2, Chapters 2-5 and 7; warehouse, SSIS, SSAS Manual, MDX, Excel OLAP, Power BI; technical integration |
| Chau | Chapter 1.3-1.6 (Excel preparation images from Nguyen); both official mining models and all Chapter 6; report compilation/formatting/final export |

## Delivery status

- Natural Keys SQL, SSIS and SSAS source projects and saved execution evidence are available. The official path loads the clean CSV directly into ten dimensions and `FactOrderItem`. SSAS `OrderDelivery` is an order-level Named Query.
- Manual and MDX evidence covers Q01-Q10. Manual Q02 shows underlying sales, and Manual Q03 shows product sales before ranking. MDX, Excel and Power BI implement contribution and Top 10.
- Excel OLAP contains ten connected PivotTables with cached results and ten screenshots. The source-based dimensional preparation workbook and the validation workbook have separate roles.
- Power BI contains three pages, eleven analytical visuals and seven slicers, with sixteen screenshots. Configuration and saved evidence are accepted. Independent runtime verification is PARTIAL.
- The official Mining classification uses Logistic Regression and Random Forest. Frozen metrics, Chapter 6 evidence, notebooks and the handoff ZIP are available. Artifact-only verification can run without the clean CSV or fitted binaries. The producer's full reproduction and test receipts are separate from artifact verification.
- See `Final_Submission_Checklist.md` for the assembled report corrections, submission file list and remaining export checks.

## Q01-Q10 evidence

The scope below is based on static definitions, Excel caches and saved images. The detailed per-question mapping is in `../reports/ssas_validation/workflow_status.json`.

| Questions | Manual | MDX | Excel | Power BI |
| --- | --- | --- | --- | --- |
| Q01, Q04-Q10 | Saved visible results | Static contract and saved evidence | Connected PivotTables and cached values | Configuration and saved evidence |
| Q02 | Underlying Market/Region sales | Full-scope contribution | Sales and contribution on the same scope | Matrix and Donut, with Africa-filter evidence |
| Q03 | Underlying Product sales | Top 10 by Sales After Discount | Top 10 value filter | Top N = 10 |

## Verification boundaries

The ninety SSAS Validation contexts have 25 PASS from exact visible saved counts, 21 PARTIAL from rounded saved displays and 44 NOT VERIFIED. See `SSAS_Validation_Notes.md`. The warehouse and cube connection attempts in the final audit stopped before query results because the Windows security package could not establish the connection. Current database integrity and new MDX results therefore remain unverified. Excel refresh and Power BI interactive runtime are also unverified in this environment.

The Natural Keys execution images and historical DataCoDW staging acceptance retain separate scopes. The 100-page requirement applies to the final exported PDF.
