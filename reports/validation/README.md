# LEGACY DataCoDW Validation

Everything in this directory belongs to the earlier DataCoDW staging/surrogate-key/two-fact implementation, including the original SSIS first-run evidence and acceptance. Its stored counts and observations are preserved. Successful repeat execution was accepted from operator confirmation, without second-run evidence or independent post-repeat data verification.

These files are not Natural Keys runtime proof. Current offline source controls are in reports/naturalkeys_validation; current SSAS references and individually bounded saved observations are in reports/ssas_validation. The validation workbook retains the old observations in the explicitly historical Staging Validation sheet.
