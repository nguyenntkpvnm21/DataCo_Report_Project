# DataCo SSAS Run Guide

1. Prepare and load `DataCoDW` using `docs/SSIS_Run_Guide.md`.
2. Open `ssas/DataCo_SSAS/DataCo_SSAS.slnx` in Visual Studio with the
   Analysis Services project extension.
3. Open `DS_DataCoDW.ds` and set the server to the SQL Server Database Engine
   instance hosting `DataCoDW`. Keep `DataCoDW` as the initial catalog.
   The SSAS service account needs read access to this database for processing.
4. In the project Deployment properties, set Server to the target Analysis
   Services Multidimensional instance and Database to `DataCo_SSAS`.
   Deploy the project and confirm that processing succeeds.
5. In SSMS, connect to Analysis Services and run the checks in
   `ssas/validation/DataCo_Cube_Validation.mdx` one at a time.
   Run `ssas/validation/Validate_Date_Roles.sql` on the Database Engine.

The unfiltered cube should return 180,519 order items, 65,752 distinct orders,
and 33,054,402.38 in sales after discount at two decimal places. For February
2018, both SQL and MDX should return 0 orders placed and 248 orders shipped.