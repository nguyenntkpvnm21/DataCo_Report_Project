# DataCo SSIS Run Guide

## 1. Purpose and input

The SSIS project loads the fixed historical DataCo dataset into `DataCoDW`. The workflow is:

`Master_ETL.dtsx` → staging → dimensions → facts.

Input: `data/processed/DataCoSupplyChainDataset_clean.csv` from the shared repository. The CSV retains 53 columns; the staging pipeline selects 32 columns.

## 2. Required environment

- SQL Server Database Engine and SQL Server Management Studio (SSMS).
- Visual Studio with SQL Server Integration Services Projects and the runtime components needed to run the project locally.
- The OLE DB provider selected in the project's database connection, installed on the computer.
- Windows authentication with permission to create and load tables in `DataCoDW`.
- The shared repository, including the clean CSV, SQL scripts, and SSIS solution/project files.

The demonstrated database engine was SQL Server 2022 (major version 16). Use the project's saved target-server setting and the local `Development` configuration when reproducing the run. Azure resources are not required for this local workflow.

## 3. Initialize the database

For a new environment, connect to the local Database Engine in SSMS and run:

```sql
USE master;
GO

IF DB_ID(N'DataCoDW') IS NULL
    EXEC(N'CREATE DATABASE DataCoDW;');
GO
```

Then open and execute these repository scripts in order:

1. `sql/01_Create_Staging.sql`
2. `sql/03_Create_DW.sql`

These scripts create the staging table, eight dimensions, and two facts when the tables do not already exist. They do not modify the structure of existing tables.

`04_Load_DimDate.sql` supplies the SQL used by the date-loading task. The `07_...` and `09_...` source-query files document queries configured inside the fact-loading data flows; they are not separate fact-insertion steps to execute after the package.

## 4. Configure the SQL Server connection

1. Open the existing SSIS solution (`.slnx` or `.sln`) from the repository in Visual Studio.
2. Stop debugging if the project is currently running.
3. In Solution Explorer, expand the project's **Connection Managers** folder.
4. Open `CM_DataCoDW`.
5. Set **Server name** to the Database Engine instance used in SSMS.
6. Use Windows authentication and select `DataCoDW` as the database.
7. Click **Test Connection**, confirm success, and save.

The server name is machine-specific. A named instance uses a name such as `COMPUTER\INSTANCE`; use the actual instance available on the computer.

## 5. Configure the CSV connection

1. Open `Load_StgDataCo.dtsx`.
2. In its Connection Managers pane, open `CM_DataCoCleanCSV`.
3. Change **File name** to the local copy of `data/processed/DataCoSupplyChainDataset_clean.csv`.
4. Preserve the configured column metadata and verify the preview.

Connection settings:

| Setting | Value |
| --- | --- |
| Format | Delimited |
| Code page | 65001 (UTF-8) |
| Unicode checkbox | Unchecked; the file is UTF-8 |
| Text qualifier | Double quote (`"`) |
| Column delimiter | Comma |
| Header and final-column row delimiter | CRLF (`{CR}{LF}`), XML `_x000D__x000A_` |
| Column names in the first data row | Checked |
| Locale | English (United States) |

The existing Data Conversion transformation converts the 32 selected fields to their destination types. Keep its precision, scale, lengths, and mappings unchanged when only changing the file path.

The input contract is **UTF-8 CSV, 53 source columns, CRLF record endings**. In a delimited SSIS connection the final FlatFileColumn delimiter ends the record; `DTS:RowDelimiter` is empty by design. The header delimiter and the final Shipping Mode column delimiter must both be CRLF. Do not change the other 52 comma delimiters or regenerate the mappings.

The clean CSV is stored normalized as LF in Git. `core.autocrlf=true` produced CRLF in the reviewed Windows checkout. `.gitattributes` now pins `text eol=crlf` for this exact CSV on every machine; other paths are unaffected. Confirm with:

```powershell
git check-attr text eol -- data/processed/DataCoSupplyChainDataset_clean.csv
git ls-files --eol -- data/processed/DataCoSupplyChainDataset_clean.csv
```

Before loading an existing affected warehouse, execute `sql/11_Repair_ShippingMode_CRLF.sql` against DataCoDW. It removes only terminal CR/LF from the four approved labels in one transaction, preserving ShippingModeKey and every existing item/delivery fact reference. It rejects unexpected labels or duplicate normalized keys and rolls back on failed postconditions. A repeat execution changes zero rows. Never truncate/recreate dimensions or facts to repair this issue.

## 6. Execute the complete workflow

1. Save all changes in Visual Studio.
2. In Solution Explorer, expand **SSIS Packages**.
3. Right-click `Master_ETL.dtsx` and select **Execute Package**.
4. Confirm that all three tasks finish successfully:

| Order | Master task | Child package |
| --- | --- | --- |
| 1 | Run Staging | `Load_StgDataCo.dtsx` |
| 2 | Run Dimensions | `Load_Dimensions.dtsx` |
| 3 | Run Facts | `Load_Facts.dtsx` |

Green success constraints enforce this sequence. The dimensions package loads `DimDate`, `DimCustomer`, `DimProduct`, `DimDestination`, `DimShippingMode`, `DimTransactionType`, `DimOrderStatus`, and `DimDeliveryStatus`. The facts package loads `FactOrderItem` followed by `FactOrderDelivery`.

After execution, stop debugging and save the solution.

## 7. Validate the warehouse

Execute the following scripts in SSMS against `DataCoDW`:

1. `sql/02_Validate_Staging.sql`
2. `sql/05_Validate_Dimensions.sql`
3. `sql/06_Validate_Fact_Inputs.sql`
4. `sql/08_Validate_Facts.sql`

Compare the outputs with `docs/SSIS_Validation_Results.md`. Check row counts, unique identifiers, missing dimension keys, financial totals, and order-level shipping totals. Queries executing successfully is not sufficient by itself; inspect their returned values.

For detailed data acceptance, use the retained first-run SQL results and 32-field fingerprints. The offline commands do not execute ETL or query the database:

```powershell
python scripts/chau_validate.py
python scripts/ssis_acceptance.py --finalize
python scripts/chau_verify.py
```

The typed comparison preserves exact text, hidden/trailing characters and NULL semantics, while canonicalizing integers, DECIMAL(19,9) money and DATETIME2(0) timestamps. Rows are matched by Order Item Id. Both aggregate controls and binary labels must match; COUNT DISTINCT alone is insufficient.

### Accepted execution and evidence basis

The operator confirmed that Master_ETL completed twice in Visual Studio Development, with all three tasks successful. The first-run data was captured and independently verified. The repeat-run criterion accepts operator confirmation; no second-run image, log, SQL capture, fingerprint or separate provenance is required or retained. Data after that repeat was not independently checked.

The acceptance summary and workbook preserve this distinction. No additional ETL execution or capture is required to complete this handoff. For a separate future reproduction, scripts/ssis_capture.ps1 can capture a first-run state under a new label; do not overwrite retained evidence.

### Runtime environment

The Development project builds successfully. The installed DTExec 16 runtime rejected dimension execution outside SSDT with error 0xC000F427; this runtime requires Integration Services Standard or higher for that execution mode. The successful project executions were performed through Visual Studio/SSDT. Use that supported workflow or an appropriately installed runtime for future reproduction.

## 8. Re-execution and limitations

Staging is truncated and reloaded on each run. Dimensions and facts insert previously unseen keys. Re-running the same fixed CSV must leave the dimension and fact counts unchanged and preserve the validated totals.

Existing dimension attributes and fact measures are not updated if the source values for an existing key change. This project demonstrates repeatable loading of a fixed historical snapshot; it does not implement source-change synchronization or slowly changing dimensions.

Conversion and truncation errors are configured to fail the component. Primary keys, foreign keys, non-null constraints, and check constraints protect the destination tables. A separate rejected-row file and a custom ETL audit log have not been implemented. On failure, inspect the package's Progress/Execution Results output, correct the cause, and rerun the workflow.

## 9. Supporting files

- `docs/images/DataCo_DW_Schema.png`
- `docs/Source_to_Warehouse_Mapping.md`
- `docs/SSIS_Validation_Results.md`
- SQL creation, source-query, and validation scripts in `sql/`.
- The existing SSIS solution/project, package (`.dtsx`), and connection-manager (`.conmgr`) files.

The database diagram is also stored in the local database. Its PNG provides a repository copy; the SQL scripts recreate the warehouse tables and relationships.
