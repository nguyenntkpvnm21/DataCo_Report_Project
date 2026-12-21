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
- Excel opened the preparation workbook and refreshed all ten OLAP PivotTables on a temporary copy. The refreshed results matched the reviewed cache. The source-based preparation and validation workbooks retain their separate roles.
- Power BI has three pages, eleven analytical visuals and seven slicers. All five live tests passed on a temporary PBIX copy, including Q02's Africa contribution and Q08's 2016 Region threshold. Sixteen earlier screenshots remain available as separate evidence.
- The official Mining classification uses Logistic Regression and Random Forest. Frozen metrics, Chapter 6 evidence, notebooks and the handoff ZIP are available. Artifact-only verification can run without the clean CSV or fitted binaries. The producer's full reproduction and test receipts are separate from artifact verification.
- See `Final_Submission_Checklist.md` for the assembled report corrections, submission file list and remaining export checks.

## Q01-Q10 evidence

The scope below combines saved Manual evidence with the live MDX, Excel and Power BI checks described in [the runtime archive](../reports/runtime_acceptance/2026-12-21/README.md). The per-question mapping is in `../reports/ssas_validation/workflow_status.json`.

| Questions | Manual | MDX | Excel | Power BI |
| --- | --- | --- | --- | --- |
| Q01, Q04-Q10 | Saved visible results | Live queries matched baseline at display precision | Refreshed PivotTables matched reviewed values | Three pages loaded live. Q08 and delivery totals checked in the documented scopes |
| Q02 | Underlying Market/Region sales | Full-scope contribution passed. Explicit selected-market denominator verified separately | Sales and contribution in refreshed full scope | Live Matrix and Donut, with Africa-filter interaction |
| Q03 | Underlying Product sales | Live Top 10 by Sales After Discount | Refreshed Top 10 retained | Ten live bars in descending sales order |

## Verification boundaries

SQL read-only validation on the deployed Natural Keys warehouse matched the baseline. DTExec `/Validate` succeeded for all three packages. The official runtime SSAS assessment is **90/90 PASS: 56 exact and 34 within numerical tolerance**. The original live assessment remains recorded as **75 PASS, 14 PARTIAL and 1 FAIL**. The separate screenshot-based assessment retains **25 PASS, 21 PARTIAL and 44 NOT VERIFIED**. See [SSAS validation notes](SSAS_Validation_Notes.md) for the three scopes.

The Natural Keys execution images and historical DataCoDW staging acceptance retain separate scopes. The 100-page requirement applies to the final exported PDF.
