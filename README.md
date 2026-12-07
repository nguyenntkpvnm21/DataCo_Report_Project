# DataCo warehouse and SSIS

The project loads the DataCo historical clean CSV into DataCoDW using staging, eight dimensions and two fact tables. The input retains 53 source columns; the SSIS pipeline selects 32 fields. FactOrderItem is at order-item grain and FactOrderDelivery is at order grain.

Start with docs/SSIS_Run_Guide.md. SQL creation/load-source/validation scripts are in sql/ and the Visual Studio solution is ssis/DataCo_SSIS/DataCo_SSIS.slnx. The input contract is UTF-8 with CRLF record endings.

SSIS acceptance is complete under the recorded criteria: data was verified from the retained first-run SQL capture and fingerprints; the successful repeat was confirmed by the operator. No independent post-second-run data verification is claimed. See docs/SSIS_Validation_Results.md and reports/validation/ssis_acceptance/acceptance_summary.json.

The Q01-Q10 specification and reconciliation workbook is reports/DataCo_Analysis_Validation.xlsx. Offline validation instructions are in docs/Chau_Validation_Run_Guide.md. The technical handoff file list is docs/SSIS_Handoff_Files.txt.
