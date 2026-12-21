# Natural Keys SSAS Run Guide

Active project/catalog: `DataCo_SSAS_NaturalKeys`; cube: `DataCo`. The relational source is `DataCoDW_NaturalKeys`. Use an SSAS Multidimensional instance and Visual Studio with the Analysis Services project extension.

1. Prepare the Natural Keys database using `docs/SSIS_Run_Guide.md`. Check current warehouse results first.
2. Open `ssas/DataCo_SSAS_NaturalKeys/DataCo_SSAS_NaturalKeys.slnx`.
3. Configure `DS_DataCoDW_NaturalKeys.ds` for the local Database Engine server and `DataCoDW_NaturalKeys`. The saved source uses MSOLEDBSQL.1. Give the SSAS service identity appropriate read access.
4. Inspect `DSV_DataCoDW_NaturalKeys.dsv`: eleven physical tables plus `OrderDelivery`, a DISTINCT order-level Named Query. OrderDelivery is neither a second physical fact nor a SQL Server view.
5. Review the eight database dimensions, nine cube dimensions with Order Date/Shipping Date roles, and three measure groups. Fact Order Item has six base measures; Distinct Orders has one; Order Delivery has seven. There are five calculated measures, nineteen measures overall.
6. Set the deployment server to the intended SSAS instance and deployment database to `DataCo_SSAS_NaturalKeys`. Build, deploy and process only as an explicit execution step on that instance.
7. In SSMS connect to this catalog/cube. Run each SELECT block in `ssas/validation/DataCo_Cube_Validation_NaturalKeys.mdx` separately, then each business query in `ssas/analysis/DataCo_Business_Analysis.mdx`. These files contain multiple separate statements, not one query batch.
8. Compare exact CSV controls and the saved-evidence matrix using `docs/SSAS_Validation_Notes.md`. Connect Excel and Power BI to this same catalog/cube.

Unfiltered controls: 180519 items, 65752 distinct orders, sales after discount 33054402.38 at display precision. Main sales excludes Shipping canceled and has 62897 orders and sales 31644665.08. February 2018 has zero orders placed and 248 shipped. Order Delivery has no Product relationship; IgnoreUnrelatedDimensions is false, so unsupported product-level delivery cells are empty.

Q02's shipped query has full market scope. For a selected geographical scope, aggregate the selected members explicitly in the denominator and apply the same time, status and other filters to the numerator. In the live Africa check, a subselect with `.DefaultMember` still used the full-market denominator. See [the tested MDX examples](../analysis/mdx/README.md#q02-contribution-in-a-selected-geographical-scope).

Saved screenshots document prior Natural Keys execution. They are not a fresh runtime query, and do not close all ninety validation contexts. The older `ssas/DataCo_SSAS/` project and its validation MDX/SQL are historical references.
