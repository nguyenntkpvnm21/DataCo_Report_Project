# Natural Keys Warehouse Review

Active architecture is DataCoDW_NaturalKeys: ten physical dimensions and one physical FactOrderItem, using natural/composite keys. `sql/14_Export_DW_NaturalKeys.sql` is the schema reference. `docs/Source_to_Warehouse_Mapping.md` records the implemented fields and types.

FactOrderItem grain is OrderItemId. Financial fields and quantity are additive at item level. OrderId repeats normally. SSAS obtains order-level delivery records through OrderDelivery, a DISTINCT Named Query in its DSV. Do not sum repeated shipping durations from item rows, join a second fact, or present delivery measures as product-filtered.

The schema has eleven PKs, eleven FKs, zero IDENTITY columns and one LineCount=1 CHECK. Product -> Category -> Department is the snowflake branch; Destination uses all five geographical fields as a composite key. DATE serves both date roles; stored money is DECIMAL(19,9). Customer and product descriptors are attached through their business IDs.

The official question contract is `analysis/business_questions.json`, also represented in the workbook Q01-Q10 sheet. Q02 uses the entire selected market-scope denominator; Q03 requires ten products by sales; Q04 compares sales/profit/margin without mandatory median flags; Q08 ranks Regions with at least 100 eligible orders. These replace the earlier detailed rules.

The full CSV baseline and main-sales baseline are recomputed in `reports/naturalkeys_validation/`. Saved Natural Keys SQL/SSAS screenshots corroborate the displayed counts and sums; this source review is not a direct database integrity check. Legacy DataCoDW staging acceptance remains useful as historical evidence only.

Source assumptions to maintain: one consistent set of order attributes per OrderId; unique dimension business keys; complete natural-key relationships; a single parent category/department per product. Offline source checks enforce these for the supplied dataset. Full refresh deletes and reloads targets; it does not implement SCD history or transactional incremental processing.
