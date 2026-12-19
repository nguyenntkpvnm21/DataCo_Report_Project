# Natural Keys SSIS Run Guide

Active target: `DataCoDW_NaturalKeys`. Source: `data/processed/DataCoSupplyChainDataset_clean.csv` (UTF-8, 53 columns, CRLF). The Flat File sources select 32 fields; that is not the dataset's column count. Official packages are in `ssis/DataCo_SSIS/DataCo_SSIS/`.

## Prepare a separate project database

Use SQL Server, Visual Studio with SSIS support, and the OLE DB provider required by the saved connection managers. Create an empty database named `DataCoDW_NaturalKeys` explicitly before executing `sql/14_Export_DW_NaturalKeys.sql`: this export begins with USE and does not create the database. The export creates ten dimensions and FactOrderItem, eleven PKs, eleven FKs, zero IDENTITY columns and the LineCount CHECK. Do not run it over an existing populated schema.

Open `ssis/DataCo_SSIS/DataCo_SSIS.slnx`. Configure `LAPTOP-7TQ0MSKS.DataCoDW_NaturalKeys.conmgr` for the local server and this database. In both Natural Keys child packages, update every Flat File Connection Manager if the repository path differs from the saved D: path. Check UTF-8, header CRLF, 53 source columns and final-column CRLF. The exact-path .gitattributes rule keeps this CSV CRLF in the working tree. Keep its field mappings, precision and source content.

## Official execution

Set `Master_ETL_NaturalKeys.dtsx` as the startup package. Its two Execute Package tasks run `Load_Dimensions_NaturalKeys.dtsx` followed by `Load_FactOrderItem_NaturalKeys.dtsx` on success. The earlier Master_ETL and Load_StgDataCo packages are legacy and are not the startup path.

The dimension package clears FactOrderItem before dependent dimensions; it then loads base dimensions using Flat File Source, Data Conversion, Multicast, Sort with duplicate elimination and OLE DB Destination. Category and Product have separate flows to respect Department -> Category -> Product dependencies. Its OLE DB calendar source generates 2015-01-01 through 2018-02-06 with a recursive CTE (MAXRECURSION 2000). The fact package clears FactOrderItem, reads the CSV, performs numeric/text conversion and Convert Fact Dates using Data Conversion, then loads the fact.

There is no staging load, Lookup-based incremental load or Derived Column transformation in this official path. This is a full refresh: execution deletes target contents before loading. It is intended for the dedicated academic database, and is not documented as a transactional incremental or SCD implementation. Calendar bounds are fixed to this dataset and must be reviewed for a different source period.

## Validate and retain evidence

After an intentionally executed load, run `sql/15_Validate_NaturalKeys_ReadOnly.sql` against DataCoDW_NaturalKeys and compare with `reports/naturalkeys_validation/baseline.json`. Check keys, row counts, monetary precision, FK/CHECK trust and binary Shipping Mode labels. Compare the displayed results with the saved Natural Keys images listed in `docs/SSIS_Validation_Results.md`.

Expected counts: 180519 fact rows, 65752 distinct orders and the ten populations in `docs/Source_to_Warehouse_Mapping.md`. Preserve negative profit, zero values and cancellations. Four money columns remain DECIMAL(19,9); source timestamps become DATE roles in the warehouse. Validate order consistency before order-level DISTINCT aggregation.

Offline reproduction instructions are in `docs/Chau_Validation_Run_Guide.md`. Retained staging acceptance and its operator-confirmed second execution belong to the historical DataCoDW implementation; they do not establish repeat execution of the Natural Keys packages. No additional ETL execution is required merely to refresh documentation.
