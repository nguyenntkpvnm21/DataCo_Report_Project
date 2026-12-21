# Natural Keys SSAS Review

## Implemented model

The actual project is `ssas/DataCo_SSAS_NaturalKeys/`, with DS_DataCoDW_NaturalKeys, DSV_DataCoDW_NaturalKeys and cube DataCo. Static XML inspection confirms eleven physical tables and the OrderDelivery Named Query, eight database dimensions, nine role-aware cube dimensions, three measure groups, fourteen base and five calculated measures. The internal ID `Fact Order Item 1` has the display name `Distinct Orders`; this is not a fourth group.

Product folds the Department -> Category -> Product snowflake into one database dimension. Date uses Year -> Quarter -> Month -> Date and distinct Order Date / Shipping Date roles. Destination retains the complete geographical path. Order Delivery does not relate to DimProduct and has IgnoreUnrelatedDimensions=false.

Calculated measures in DataCo.cube use aggregate numerators/denominators, returning empty for zero denominators: sales/distinct orders (AOV), profit/sales (margin), late/eligible, eligible actual days/eligible orders, canceled/all orders. Main sales filtering is applied by Q01-Q05; it is not a global cube filter that removes cancellation analysis.

## Evidence and remaining verification

Natural Keys deployment, hierarchy, measure, date-role, product-scope and query screenshots exist under docs/images/SSAS_NaturalKeys_*. Business queries Q01-Q10 have MDX and Cube Browser images. They establish saved execution evidence, not a new connection or proof of every filter context.

The ninety independently computed controls are in `reports/ssas_validation/reference_tests.json`. Their per-test saved evidence, precision limits and remaining contexts are recorded in `saved_comparisons.json` and the workbook SSAS Validation sheet. Exact visible counts may pass from saved evidence. Rounded money/ratios are partial display matches; missing contexts remain NOT VERIFIED. Date-role January 2017 tests must not be closed using the separate February 2018 screenshot.

Two saved Manual images do not yet demonstrate the whole official question: Q02 shows sales but no Sales Contribution; Q03 shows an unrestricted product list rather than Top 10. Their corresponding MDX evidence is retained. These are analytical evidence gaps, not a reason to redesign the cube. See `docs/Project_Status.md`.

The 21 December runtime review connected to SQL and SSAS using Windows Authentication and executed read-only queries on the Natural Keys deployment. The ten MDX Q01–Q10 queries matched the baseline at display precision. The [runtime archive](../reports/runtime_acceptance/2026-12-21/README.md) records the official 90/90 assessment, with 56 exact passes and 34 passes within numerical tolerance, alongside the original assessment. The earlier connection failures and saved evidence remain historical. No ETL, deployment or processing took place during the review.
