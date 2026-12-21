# Mining verification and independent reproduction


The accepted experiment remains the one published at `bc05697`: Logistic Regression and Random Forest Classifier, the original 13 predictors, chronological partitions, eight configurations/baselines, fixed hyperparameters and validation-selected thresholds. The original freeze, test-opening receipt and metrics are immutable. All editorial corrections and historical exceptions are separate records.


## A. Artifact-only verification — no training or source data


Supported and tested interpreter: CPython 3.13.11. The verifier uses only the Python standard library. From a repository checkout or extracted ZIP root, run either shell's command:


```powershell
python -m scripts.dataco_mining.artifact_verify --root .
```


The same command works in Windows CMD. To write a verification result:


```powershell
python -m scripts.dataco_mining.artifact_verify --root . --output reports/mining/remediation/artifact_verification.json
```


This checks payload hashes, accepted numerical evidence and fitting-code hashes, eight frozen configurations, freeze/evaluation chronology, test and validation anonymized prediction schemas, frozen alert labels, all eleven metric/count definitions, operating-point tables, exact validation threshold selection, ablation tables, the figure catalog, PNG chunk CRCs, six chapter subsections, seven report tables and ten selected figures. ROC-AUC uses average ranks for ties and AP uses recall-increment weighted precision. It neither imports sklearn nor unpickles a model.


The CSVs under `reports/mining/predictions/` contain only a sequential package-local row number, actual binary label and eight score/alert pairs. Original Order Id values are absent. Original and anonymized identities are documented in `provenance/prediction_provenance.json`; original receipts refer to the internal-ID file hashes. Removing IDs does not change any metric. Original test-ID membership, raw-source aggregation, live feature availability and model-binary inference cannot be proved by anonymized predictions alone. Accepted image hashes and PNG integrity do not independently reconstruct pixels from source data. SHA manifests are integrity/provenance checks, not cryptographic signatures.


The optional notebooks display the same read-only evidence. Install the full pinned dependencies before running notebooks; the CLI artifact verifier does not need them.


## B. Full independent reproduction — separate directory and environment


Tested platform: Windows, CPython **3.13.11**. Use Python 3.13; other Python/OS combinations are not yet verified. `requirements-mining-lock.txt` pins the independently installed environment. The shorter direct dependency lists remain available for provenance. No SQL Server, SSIS, SSAS, Excel, Power BI or Git installation is required to execute reproduction from an extracted package.


Required files:


- `data/processed/DataCoSupplyChainDataset_clean.csv`. Obtain it from the group's repository checkout at the accepted source version or have the team supply the exact clean file. Expected SHA-256: `9b1ec4caaedcfb08a2bcf26864ddb50893e49f1a98634a0bff9f25f03b153652`. The transactional source is deliberately excluded from the handoff ZIP. Do not substitute another DataCo download, modify line endings or run cleaning to force a match.

- `data/raw/DescriptionDataCoSupplyChain.csv`, the nontransactional field dictionary from the repository. This small dictionary is included in the clean package; it contains descriptions, not customer records.

- Published `scripts/dataco_mining/`, `reports/mining/`, the two Mining notebooks and requirements files. No original local planning notes or fitted binaries are required.


Expected package layout:


```text
scripts/dataco_mining/                  # protocol, verification, reproduction, templates
reports/mining/                         # accepted results, provenance, anonymized predictions
notebooks/DataCo_Mining_Exploration.ipynb
notebooks/DataCo_Mining_Modeling.ipynb
data/raw/DescriptionDataCoSupplyChain.csv
requirements-mining-lock.txt
requirements-mining.txt
requirements-mining-official.txt
```


PowerShell commands, from that root (the clean CSV may be located elsewhere):


```powershell
py -3.13 -m venv ..\DataCo_Reproduction_Env
..\DataCo_Reproduction_Env\Scripts\python.exe -m pip install -r requirements-mining-lock.txt
..\DataCo_Reproduction_Env\Scripts\python.exe -m scripts.dataco_mining.artifact_verify --root .
..\DataCo_Reproduction_Env\Scripts\python.exe -m scripts.dataco_mining.reproduce --destination ..\DataCo_Reproduction_Run --source data\processed\DataCoSupplyChainDataset_clean.csv
```


The same commands work in CMD; PowerShell-specific activation is not necessary because the interpreter path is explicit. If the destination already exists, choose a new destination rather than deleting an earlier reproduction. The script rejects destinations inside the source project.


Execution order is enforced by the reproduction driver:


1. Copy protocol code and public reference evidence into the new directory. Copy the provided clean CSV and dictionary there, keeping all sensitive intermediate files outside public Git.

2. Regenerate source audit, order-level cohort, features and original chronological split using the existing Phase 1 functions. No regression retraining or new feature/target selection occurs. Verify source, cohort, split and feature-manifest hashes against the accepted frozen configuration.

3. Fit all eight unchanged configurations on the original 40,006 training orders. Validate the threshold-selection protocol on the original 9,816 validation orders. No hyperparameter search is performed.

4. Write `reproduction_freeze.json` before test scoring. Use the original approved thresholds for all subsequent comparisons. Parallel Forest arithmetic may differ at machine precision; probability equivalence is checked at absolute tolerance `1e-12` and metrics/counts at `1e-11`.

5. Evaluate the same 12,580 test orders, compare every model's metrics and probability vector against the published anonymized reference, and regenerate the six-section report in the isolated reference copy.

6. Write `reproduction_summary.json`, `reproduced_test_predictions.csv`, `command_result.json`, `report_generation.log` and `reproduction_run.log` in the new directory. Regenerated cohort/split and locally fitted pipelines remain in its `data/mining/`; they are not publication inputs.


This is reproduction of an already fixed experiment, and does not establish a new untouched holdout. The original official files are not overwritten. Core fitting definitions remain in the byte-preserved `official.py`; the new driver avoids its historical output-writing entry points and creates independent receipts instead.


## Integrity, snapshots and troubleshooting


`provenance/accepted_evidence.json` identifies unchanged numerical evidence, original fitting code, receipts, source protocol and direct dependency pins. `phase2_start_snapshot.json` remains byte-identical. `provenance/initial_file_hashes.json` extracts original hash records without the old working-tree narrative; its original source is retained in Git history. `provenance/approved_changes.json` binds each approved replacement/deletion to its exact old hash, exact target content and justification. Upstream changes are checked against specific Git commits; local editorial changes are limited to the T14–T20 remediation. No exception can authorize a change to immutable experimental evidence. The original complete handoff and session-oriented historical files are retained in an external local archive and at `bc05697`, outside the clean public package.


- Missing clean CSV: obtain the exact group-supplied file; artifact-only verification remains available.

- Source/cohort/split hash mismatch: stop; verify file version, CRLF source contract, Python and pinned packages. Do not change the expected hashes.

- Missing package/version on another computer: report the failing package and installer output. Do not describe a partially installed environment as reproduced.

- Integrity mismatch: restore the accepted file or investigate an explicitly approved change. Do not regenerate the historical snapshot or blanket-update hashes to pass.

- The public artifact verifier runs from the ZIP. Repository-wide snapshot tests run from a full checkout, where the external technical files referenced by the snapshots are available. The published ZIP intentionally omits those unrelated files.

- The full historical suite requires the original private cohorts, predictions and fitted binaries. A reproduction creates new fit artifacts for an equivalence check, so it cannot substitute its new binaries for the originals in hash-based assertions.


The original 22-test acceptance and the 35-test remediation run remain historical. Their receipts and the saved independent reproduction findings are under `reports/mining/remediation/`. The final synchronization preserved the original snapshots. Its per-file ledger records exact hashes for unchanged text across checkout line endings, the absence of the two ignored context files, and the reviewed documentation replacements. The published dataset, model code and experimental evidence still require exact bytes.
