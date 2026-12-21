# Official Q01-Q10 MDX

Active executable queries: `ssas/analysis/DataCo_Business_Analysis.mdx`. Use catalog DataCo_SSAS_NaturalKeys and cube DataCo, and run one SELECT/WITH block at a time. Separate model-validation demonstrations are in `ssas/validation/DataCo_Cube_Validation_NaturalKeys.mdx`.

`analysis/business_questions.json` governs measures and scope. Q01-Q05 exclude Shipping canceled. Q06-Q10 retain the all-order scope and use the eligibility measures for late rate/average days. Default time is Order Date. Delivery measures have no Product relationship.

## Q02 contribution in a selected geographical scope

Q02 divides each Market or Region's sales by total sales in the selected scope. Every displayed row shares that denominator. The official `ssas/analysis/DataCo_Business_Analysis.mdx` query covers all markets and its `.DefaultMember` denominator is correct for that scope.

Filtering the rows changes which members are visible. A subselect can restrict the subcube, but it does not change the identity of the hierarchy's `.DefaultMember` to the selected Market or construct a sum over selected members. In the live Africa subselect test, Central Africa still showed **0.89%** with the full-market denominator. Explicitly aggregate the selected members at one hierarchy level in the denominator. Keep date, delivery-status and other external filters identical for both terms.

This read-only example was tested against `DataCo_SSAS_NaturalKeys` / `DataCo`:

```mdx
WITH
SET [Selected Markets] AS {
    [DimDestination].[Destination Hierarchy].[Market].&[Africa]
}
MEMBER [Measures].[Selected Market Sales] AS
    SUM([Selected Markets], [Measures].[Sales After Discount])
MEMBER [Measures].[Sales Contribution] AS
    IIF(
        [Measures].[Selected Market Sales] = 0,
        NULL,
        [Measures].[Sales After Discount] / [Measures].[Selected Market Sales]
    ),
    FORMAT_STRING = "0.00%"
SELECT
    {[Measures].[Sales After Discount], [Measures].[Sales Contribution]} ON COLUMNS,
    NON EMPTY DRILLDOWNLEVEL([Selected Markets]) ON ROWS
FROM [DataCo]
WHERE EXCEPT(
    [DimDeliveryStatus].[Delivery Status].[Delivery Status].MEMBERS,
    {[DimDeliveryStatus].[Delivery Status].&[Shipping canceled]}
)
```

With Africa selected, sales total 1,982,179.87 and Central Africa contributes **14.24%**. With all markets, Central Africa contributes **0.89%**. For multiple Markets, add each selected Market once to `[Selected Markets]`. The live Africa + Europe check produced Market shares of 17.49% and 82.51%, with Central Africa at **2.49%** of the combined total. For a selected Region or Country scope, use the distinct members of that level as the explicit denominator set and adjust the row set to that level. Use full hierarchy paths for repeated captions. Adding both a parent and its child would count the same sales twice.

This section supersedes the implementation hint about subselects in the frozen question specification and validation workbook. The business definition, official full-scope query and baseline are unchanged. See the [runtime evidence](../../reports/runtime_acceptance/2026-12-21/README.md) for the tested variants.

## Ranking and saved evidence

Q03 uses TOPCOUNT with ten eligible products; a smaller eligible slice must be described explicitly. Extra profit/quantity columns and ProductId tie-breaking are not required. The CSV baseline records whether positions ten and eleven tie. Q04 returns category sales/profit/margin without mandatory median screening. Q08 ranks Region nodes with Eligible Order Count >=100, displaying Market context and both counts. Country-path integrity checks are separate.

Saved MDX images exist for Q01-Q10. Their visible results can be compared with reports/naturalkeys_validation CSV controls. Saved images establish displayed historical results, not all unshown rows, interactive filters or a new runtime execution. See `docs/DataCo_Excel_Pivot_Guide.md` and `docs/DataCo_Dashboard_Mapping.md` for the completed clients and verification scopes.
