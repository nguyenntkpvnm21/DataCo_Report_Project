"""Generate the G1 review and read-only EDA notebook from actual pilot artifacts."""
import ast
import json
from pathlib import Path
import importlib.metadata
import nbformat
import pandas as pd
from .run_mining import ROOT, OUT, FEATURES


def table(frame):
    # Avoid adding tabulate solely for Markdown rendering.
    def cell(x):
        if pd.isna(x):return 'undefined'
        return f'{x:.4f}' if isinstance(x,float) else str(x).replace('|','/')
    return '| ' + ' | '.join(frame.columns) + ' |\n|' + '|'.join(['---']*len(frame.columns)) + '|\n' + '\n'.join('| '+' | '.join(cell(x) for x in row)+' |' for row in frame.itertuples(index=False,name=None))


def main():
    audit=json.loads((OUT/'input_audit.json').read_text(encoding='utf-8'))
    results=pd.read_csv(OUT/'pilot_results.csv')
    delay=pd.read_csv(OUT/'delay_summary.csv')
    splits=pd.read_csv(OUT/'split_summary.csv')
    inventory=json.loads((OUT/'initial_inventory.json').read_text(encoding='utf-8'))
    modules=[]
    for p in (ROOT/'scripts').glob('*.py'):
        tree=ast.parse(p.read_text(encoding='utf-8-sig'))
        modules.append({'path':p.relative_to(ROOT).as_posix(),'purpose':ast.get_docstring(tree),
            'functions':[n.name for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))]})
    (OUT/'existing_code_inventory.json').write_text(json.dumps(modules,indent=2),encoding='utf-8')
    (OUT/'project_inventory.md').write_text(f'''# Phase 1 project inspection

Initial inspection covered local HEAD `{inventory['git_head']}`. During execution the user explicitly requested a pull; `git pull --ff-only` succeeded to `3a17497`, updating only README.md and docs/DataCo_Mining_Review.md. The updated files were read in full and their service-baseline/ablation guidance incorporated. See `authorized_pull.json`. No other Git mutation and no Google Docs operation was performed. No AGENTS.md was found in the project or checked ancestor paths.

The initial snapshot contains {len(inventory['files'])} existing files with sizes and SHA-256 in `initial_inventory.json`. This includes Python, notebooks, data, report workbooks, documentation, SQL, SSIS, SSAS and image evidence. Existing code functions and module descriptions are recorded in `existing_code_inventory.json`.

Existing notebooks implement completed preparation and validation. They contain workbook/clean-CSV writes, so were inspected and preserved rather than rerun. `chau_validate.py` provides useful consistency and exact-decimal financial rules, but couples them to historical SQL/workbook validation; the mining pipeline reuses these rules without executing that workflow. No existing mining feature/split/model implementation was found.

The initial mining review recorded a superseded assignment and the initial README described the older staging/8-dimension/2-fact architecture. The user-authorized pull replaced both with Nguyên's current documentation: independent mining belongs entirely to Châu; final architecture has 10 dimensions, one physical fact and the OrderDelivery analytical view. These files were not edited locally. No warehouse deployment, SQL, SSIS, SSAS, MDX, Power BI or Chapter 5 work was performed.

Initial working changes were `docs/Chau_Task_Status.md` and `notebooks/DataCo_Analysis_Validation.ipynb`; their starting bytes are preserved by acceptance tests. New implementation lives under `scripts/dataco_mining`, `tests/test_dataco_mining.py`, `reports/mining`, one exploration notebook, and ignored `data/mining`. The only existing file edited locally is `.gitignore`, adding the narrow `/data/mining/` rule for audit IDs, cohort and validation predictions. README and the mining review changed only through the authorized fast-forward pull.

Existing `.venv` and Python 3.13.11 were reused. Missing scikit-learn, matplotlib, nbformat and nbclient were installed there with their dependencies. No global installation or virtual environment recreation occurred. Exact versions are in `environment.json` and `requirements-mining.txt`.
''',encoding='utf-8')
    cls=results.loc[results.direction.eq('classification'),['model','accuracy','balanced_accuracy','precision','recall','f1','roc_auc','average_precision','tn','fp','fn','tp','fit_predict_seconds']]
    reg=results.loc[results.direction.eq('regression'),['model','mae','rmse','r2','fit_predict_seconds']]
    diagnostics=pd.read_csv(OUT/'service_diagnostics.csv')
    text=f'''# G1 review — Phase 1 only

T00–T06 were implemented and executed. Acceptance is recorded separately in `phase1_validation.json`. G1 is PENDING user/team approval; T07–T13 are TODO. These are validation pilot results, not official or final-test results.

## Source, cohort and targets

Source: `{audit['source']}`. SHA-256: `{audit['sha256']}`; matches the previous source fingerprint. All count controls reconcile; the reference late percentage is rounded. One clean CSV version was found. Source remains unchanged.

{table(pd.read_csv(OUT/'source_reconciliation.csv')[['metric','actual','reference','match']])}

Each eligible order has exactly one row. All audited order-level fields are consistent; no arbitrary first-value resolution or silent order removal occurred. Basket quantity is summed, items/products/categories are counted distinctly. Recorded Sales, Order Item Discount and Order Item Total are summed from original decimal strings once per item. No source amounts were recalculated and no currency unit is assumed. Financial fields are audit-only: the static dictionary does not establish their exact snapshot availability at purchase.

Classification target is source `Late_delivery_risk` (1 = late); it matches both Delivery Status and positive duration deviation on eligible orders. Regression uses `delay_days=max(real-scheduled,0)` on all eligible orders, including zero delays. Signed delay is descriptive only. Shipment date differences match recorded actual calendar days; all target consistency counts are zero. This is shipping duration deviation, not verified customer receipt delay.

{table(delay)}

Class imbalance is mild: 57.31% late versus 42.69% not late (ratio approximately 1.343). No SMOTE, resampling or weighting was applied. Non-negative delay has a 42.69% mass at zero, mean 0.9274 days, median 1 day and range 0–4 days. Positive-delay mean is 1.6181 days; signed delay ranges from −2 to 4 days. All valid extremes were retained.

## Features and leakage

The 13 predictors are: {', '.join('`'+c+'`' for c in FEATURES)}.

Their purchase-time availability is a documented assumption based on booking/basket semantics, not established historical field-version evidence. This limits deployment claims. Features derive solely within each current order; no full-cohort target encoding, fitting or cross-order statistics are used. The complete source-and-derived feature review is in `feature_manifest.csv`.

Actual duration, shipping timestamp, Delivery Status, targets, final status, realized profits, raw IDs and personal attributes are excluded. Sales/discount values remain audit-only pending stronger availability evidence. Raw order ID is retained locally for reconciliation and split membership only. Fine destination State (1,064 training values) and City (3,495) are excluded. Country has 164 training values and is grouped by training-only OHE (min_frequency=30, max_categories=40); unknown categories are handled. Numerical imputation/scaling and encoding are fitted only on training observations.

Scheduled duration is an exact function of Shipping Mode in training (First Class=1, Same Day=0, Second Class=2, Standard Class=4), so it is excluded as redundant. Quarter is redundant with month. Product count and category count are highly correlated (training correlation 0.9986); both are retained for the fixed pilot basket specification, with no claim of independent effects. Market/region/country also encode related geography. Regularization controls the linear pilot; any simplification must remain within development data after G1.

Training First Class orders are 100% labeled late (6,151 orders), Second Class about 80.05%, Standard Class about 39.98%. These are strong historical associations with service/scheduled-duration rules, not causal service effects. This pattern limits generalization claims. Feature quality, cardinality, numeric summaries/correlations and group tables are all training-only; full-cohort target plots are descriptive audit evidence only.

## Temporal protocol

Nominal chronological 64% train / 16% validation / 20% final test; timestamps tied at cutoffs stay together. Training-to-validation cutoff is 2017-01-06 17:53; validation-to-test cutoff is 2017-07-10 00:38.

Label-observation proxy is `max(shipping timestamp, order timestamp + actual shipping days) + 1 day`. A training outcome must precede validation start strictly, and a validation outcome must precede test start strictly. This purges 248 training and 247 validation orders. Purged training late rate is 64.92%, purged validation late rate 72.06%; retained rates and exact ranges appear below. Purged rows are retained in the local split file, not silently deleted. Both directions use identical retained training and validation orders.

{table(splits[['partition','n','order_min','order_max','late_rate','delay_mean']])}

Shipping time is dispatch time per dictionary; there is no explicit label creation or customer receipt timestamp. The conservative proxy supports retrospective temporal simulation; a deployment-valid observation process has not been proven. Retrospective cancellation exclusion restricts evaluation to non-shipping-canceled orders; this is not a model for every incoming purchase and future cancellation is never used as a predictor.

The 12,580 final-test orders are reserved. Only required audit counts/distributions and identity hashes were calculated for them. No pilot fit/predict, feature decisions, threshold tuning or problem selection used test performance. Local split IDs and SHA-256 are recorded in `split_manifest.json`.

## Classification pilot (validation only)

{table(cls)}

Positive class is late; threshold is the fixed default 0.5. Majority baseline learns the training majority and alerts on every validation order. Consequently its recall is 100% and F1 (0.7220) exceeds Logistic Regression (0.6771) and Random Forest (0.7034), but it has zero specificity and 4,270 false positives. F1 alone would therefore be misleading for prioritization.

Random Forest has 402 false positives and 2,319 false negatives, precision 88.92% and recall 58.19%; Logistic Regression has 403 false positives and 2,501 false negatives. Forest balanced accuracy improves by 24.39 percentage points and AP by 0.2806 versus baseline, but misses 41.81% of late orders at this threshold. It offers a smaller, higher precision review queue; it is not comprehensive late-order detection. Threshold/cost tradeoffs remain unresolved without operational preferences. Logistic Regression is easier to explain; Forest supports interactions and improves validation discrimination at greater training cost. No threshold search was performed.

## Regression pilot (validation only)

{table(reg)}

Mean baseline is learned from training (0.92731 days), suitable for the RMSE objective; MAE is a complementary measure. All regressors use a predeclared zero lower bound for predictions; none produced negative raw predictions here. No upper clipping is applied. Forest reduces MAE by 15.43% and RMSE by 15.10% relative to mean baseline; Linear Regression reduces MAE by 11.64% and RMSE by 14.44%. Forest explains about 27.9% of validation variance.

{table(pd.read_csv(OUT/'pilot_regression_subgroups.csv'))}

Residuals are actual minus predicted days; their distribution and quantiles are in the residual figures and `pilot_residual_summary.csv`. Constant-zero subgroup R² is undefined and left blank rather than forced to zero. For 729 validation orders with delay ≥3 days, Forest MAE remains about 1.5154 days versus baseline 2.5871; severity estimates are still weak. Positive-delay subgroup R² is negative, so the model has limited ability to distinguish severity within actual late orders. These subgroups are diagnostic only; no late-only training occurred.

## Service-rule baseline and ablation

The updated mining review pulled at user request (`3a17497`) emphasizes service-related deterministic patterns. An additional T06 diagnostic learns per-Shipping-Mode late probability and mean delay from training only, then evaluates the same validation orders. A service-only classifier uses a fixed 0.5 threshold. Ablations remove Shipping Mode; scheduled duration was already excluded, so neither service variable is available. The other settings and retained cohorts stay unchanged. No test evaluation or tuning is performed.

{table(diagnostics)}

The service-only classifier already reaches balanced accuracy 71.99% and ROC-AUC 0.7400. Forest adds only about 2.40 percentage points of balanced accuracy and 0.0288 AUC over that stronger baseline. Removing service collapses classification AUC to 0.518–0.521. The service-only regressor reaches RMSE 0.8849 days, close to the full Forest's 0.8783; removing service returns regression nearly to the mean baseline. Thus most predictive signal comes from service/scheduled-duration structure, and incremental value from complex modeling is limited. These are not additional official algorithms. Retain the operational baseline and ablation in final analysis; beating the majority/mean baseline alone does not establish substantial added business value. Regression actual-versus-predicted plots were also generated from saved validation predictions without refitting.

## Recommendation for discussion with Nguyên

Recommend **Classification with Logistic Regression and Random Forest Classifier** for official work, subject to Châu/team confirmation at G1. It supports early risk review and order prioritization, has useful validation discrimination over its own majority baseline, and provides an interpretable linear reference plus a nonlinear model. Regression also beats its own baseline but the zero-heavy 0–4-day target and modest explained variance limit reliable severity estimation. F1 and MAE are different objectives and are not compared numerically across directions.

This is a recommendation, not an approved choice. No official model, final test evaluation, deployment benefit or Chapter 6 final result is claimed. Historical 2015–2018 data, no live booking snapshots, cancellation conditioning, proxy label timing, correlated predictors and the strong service-label pattern all limit external validity. Monetary savings and causal effects have not been measured. One chronological validation window is used; uncertainty across time remains unassessed.

Please discuss the direction and two algorithms with Nguyên and confirm G1 before T07–T13. Current code stops at T06.
'''
    (OUT/'pilot_recommendation.md').write_text(text,encoding='utf-8')
    deps=['pandas','numpy','scikit-learn','scipy','matplotlib','joblib','nbformat','nbclient','ipykernel']
    (ROOT/'requirements-mining.txt').write_text('\n'.join(f'{x}=={importlib.metadata.version(x)}' for x in deps)+'\n',encoding='utf-8')
    nb=nbformat.v4.new_notebook()
    nb.metadata={'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'},'language_info':{'name':'python','version':'3.13.11'}}
    nb.cells=[nbformat.v4.new_markdown_cell('''# DataCo Mining Exploration — T00–T06

This read-only evidence notebook displays actual artifacts generated by `python -m scripts.dataco_mining.run_mining`. It does not clean sources, refit models or evaluate final test. Training feature EDA is separated from descriptive cohort audits. G1 approval is pending.
'''),nbformat.v4.new_code_cell('''from pathlib import Path
import json
import pandas as pd
from IPython.display import display, Markdown, Image
root = next(p for p in [Path.cwd(), *Path.cwd().parents] if (p/'taskdecomposition.md').exists() or (p/'scripts/dataco_mining/run_mining.py').exists())
out = root/'reports/mining'
display(pd.read_csv(out/'source_reconciliation.csv'))
audit = json.loads((out/'input_audit.json').read_text(encoding='utf-8'))
print('Source SHA-256:', audit['sha256'])
print('Target checks:', audit['target_consistency'])'''),
        nbformat.v4.new_markdown_cell('## Cohort and target EDA (descriptive only)'),
        nbformat.v4.new_code_cell('''for name in ['cohort_summary.csv', 'class_distribution.csv', 'delay_summary.csv']:
    print(name); display(pd.read_csv(out/name))
for name in ['target_classes', 'signed_delay', 'delay_days', 'positive_delay', 'delay_boxplot']:
    display(Image(filename=str(out/'figures'/f'{name}.png')))'''),
        nbformat.v4.new_markdown_cell('## Training-only feature assessment and leakage contract'),
        nbformat.v4.new_code_cell('''for name in ['train_feature_quality.csv', 'train_mode_schedule.csv', 'train_monthly_targets.csv', 'train_numeric_correlations.csv', 'feature_manifest.csv']:
    print(name); display(pd.read_csv(out/name))
display(Image(filename=str(out/'figures/train_numeric_features.png')))'''),
        nbformat.v4.new_markdown_cell('## Frozen split and validation pilots — final test remains reserved'),
        nbformat.v4.new_code_cell('''for name in ['split_summary.csv', 'pilot_results.csv', 'pilot_regression_subgroups.csv', 'pilot_residual_summary.csv']:
    print(name); display(pd.read_csv(out/name))
assert json.loads((out/'split_manifest.json').read_text())['test_evaluated'] is False
for name in ['pilot_roc', 'pilot_precision_recall', 'pilot_cm_random_forest_classifier', 'pilot_residuals_random_forest_regressor']:
    display(Image(filename=str(out/'figures'/f'{name}.png')))'''),
        nbformat.v4.new_markdown_cell('## G1 review and limitations'),
        nbformat.v4.new_code_cell("display(Markdown((out/'pilot_recommendation.md').read_text(encoding='utf-8')))"),
        nbformat.v4.new_markdown_cell('Stop here. Official direction and algorithms require user/team approval before T07.')]
    nbformat.write(nb,ROOT/'notebooks/DataCo_Mining_Exploration.ipynb')
    (OUT/'phase1_run_guide.md').write_text('''# Phase 1 reproduction

Use the existing local Windows virtual environment; commands run from repository root:

```powershell
.venv/Scripts/python.exe -m pip install -r requirements-mining.txt
.venv/Scripts/python.exe -m scripts.dataco_mining.run_mining
.venv/Scripts/python.exe -m scripts.dataco_mining.service_diagnostics
.venv/Scripts/python.exe -m scripts.dataco_mining.prepare_review
.venv/Scripts/python.exe -m scripts.dataco_mining.verify_phase1
```

The first command is only needed when dependencies are missing. The pipeline writes mining outputs only, then stops at T06. `prepare_review` assembles the G1 report and read-only notebook from actual outputs. `verify_phase1` executes the exploration notebook in a fresh kernel with the running interpreter, runs acceptance tests, checks images/artifacts and records status. These checks are Phase 1 acceptance, not completion of T12.

Initial inspection used `rg --files`, `Get-Content`, `git status --short`, `git log -5 --oneline`, `git rev-parse HEAD` and `.venv/Scripts/python.exe -m pip list`. Missing dependencies were installed using `.venv/Scripts/python.exe -m pip install scikit-learn matplotlib nbformat nbclient`. The initial pilot ran successfully; a warning-only compatibility cleanup and explicit undefined subgroup R² handling were then applied and the pipeline rerun. No parameter search was performed.

Training uses seed 42, at most two Forest workers, 100 trees, depth 12 and leaf minimum 20; exact estimator parameters and feature names are recorded in `experiment_manifest.json`. No large model binaries are needed for Phase 1. `data/mining` is narrowly ignored: local cohort, IDs and validation predictions can be regenerated. Do not publish those row-level files unnecessarily. No source or existing notebook is overwritten.

Final test must remain reserved until G1 approval and frozen official configurations. T07–T13 have not been started.
''',encoding='utf-8')
    print('G1 review, dependency pins and evidence notebook generated.')


if __name__=='__main__':main()
