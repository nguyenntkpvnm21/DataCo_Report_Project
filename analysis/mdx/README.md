# Official Q01-Q10 MDX

Active executable queries: `ssas/analysis/DataCo_Business_Analysis.mdx`. Use catalog DataCo_SSAS_NaturalKeys and cube DataCo, and run one SELECT/WITH block at a time. Separate model-validation demonstrations are in `ssas/validation/DataCo_Cube_Validation_NaturalKeys.mdx`.

`analysis/business_questions.json` governs measures and scope. Q01-Q05 exclude Shipping canceled. Q06-Q10 retain the all-order scope and use the eligibility measures for late rate/average days. Default time is Order Date. Delivery measures have no Product relationship.

Q02 divides Market and Region sales by the same full analytical-scope total, not by the parent Market subtotal. The existing query and saved evidence use all markets. To redefine scope to selected markets, first apply an SSAS subselect that restricts the cube to those markets, then evaluate the existing default-member denominator in that subcube. Merely reducing the row set keeps the full-cube denominator. Apply identical date/status/external filters; test any filtered variant before reporting its results. Market subtotal rows and Region rows must not be added together.

Q03 uses TOPCOUNT with ten eligible products; a smaller eligible slice must be described explicitly. Extra profit/quantity columns and ProductId tie-breaking are not required. The CSV baseline records whether positions ten and eleven tie. Q04 returns category sales/profit/margin without mandatory median screening. Q08 ranks Region nodes with Eligible Order Count >=100, displaying Market context and both counts. Country-path integrity checks are separate.

Saved MDX images exist for Q01-Q10. Their visible results can be compared with reports/naturalkeys_validation CSV controls. Saved images establish displayed historical results, not all unshown rows, interactive filters or a new runtime execution. See `docs/DataCo_Excel_Pivot_Guide.md` and `docs/DataCo_Dashboard_Mapping.md` for the completed clients and verification scopes.
