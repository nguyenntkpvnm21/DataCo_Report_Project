# SQL Entry Points

Active: 14_Export_DW_NaturalKeys.sql creates the current tables after an empty DataCoDW_NaturalKeys database is explicitly created. 15_Validate_NaturalKeys_ReadOnly.sql is generated from current reference contexts and contains SELECT/CTE statements only; connect explicitly to DataCoDW_NaturalKeys.

Files 01 through 13 are LEGACY DataCoDW staging/two-fact scripts. They are retained for historical reproduction only. In particular, 11_Repair_ShippingMode_CRLF.sql repairs surrogate-key dimension labels in the old database, not the current natural-key schema. Do not execute the legacy scripts as the final deployment path.

See docs/Repository_Artifacts.md and the Natural Keys run guides for scope, prerequisites and evidence limitations.
