# Mining handoff verification

The accepted experiment remains unchanged: Logistic Regression and Random Forest Classifier, two baselines and four ablations, with the original chronological partitions and validation thresholds. Protected files are enumerated in `provenance/accepted_evidence.json`.

Current execution evidence is recorded separately under `remediation/`: `final_acceptance.json`, `tests.log`, `notebook_execution.json`, `artifact_verification.json`, `dependency_check.json`, `reproduction_summary.json` and `package_verification.json`. The original 22-test acceptance is historical, summarized with provenance in `provenance/original_acceptance_summary.json`; it is not the current test count.

The independent reproduction uses a clean pinned Python 3.13.11 environment and a new external workspace. It regenerates source/cohort/split integrity, fits all eight fixed configurations, checks validation selection, freezes original thresholds before test scoring and compares all final-test metrics and score vectors. No official model, receipt, threshold or result is overwritten.

Artifact-only verification uses the standard library and anonymized predictions, without source data, private IDs or model binaries. Both notebooks read and display accepted evidence. Full local tests additionally check the original private source/cohort/split and saved estimators; those checks require the ignored local inputs documented in `REPRODUCIBILITY.md`.

Snapshot corrections bind exact historical hashes to specific upstream changes or documented editorial replacements/deletions. Historical snapshots are preserved. Immutable experimental evidence cannot be approved through the exception ledger. Deliberate corruption tests cover predictions, metrics, thresholds, figures and unauthorized historical transitions.

Limitations remain: one historical temporal evaluation, cancellation-conditioned population, unverified live field/label timing, poor Standard Class recall, service/calendar regularities, uncalibrated probabilities and no validated operational error costs or prospective deployment evidence. Artifact hashes establish consistency with supplied provenance, not independent authorship or protection against replacement of the entire package.
