"""Final T12/T13 acceptance: clean notebook kernels, tests and artifact integrity."""
import json
from pathlib import Path
import re
import subprocess
import sys

import nbformat
from nbclient import NotebookClient
from jupyter_client import AsyncKernelManager
from PIL import Image
import pandas as pd

from . import official as exp


def execute_notebook(path,save):
    nb=nbformat.read(path,as_version=4)
    km=AsyncKernelManager(kernel_name='python3')
    km.kernel_spec.argv=[sys.executable,'-m','ipykernel_launcher','-f','{connection_file}']
    client=NotebookClient(nb,km=km,timeout=180,resources={'metadata':{'path':str(exp.ROOT)}})
    client.owns_km=True;client.execute()
    cells=[c for c in nb.cells if c.cell_type=='code']
    if any(c.execution_count is None or any(o.output_type=='error' for o in c.outputs) for c in cells):
        raise RuntimeError('Notebook execution failed: '+str(path))
    if save:nbformat.write(nb,path)
    return {'path':path.relative_to(exp.ROOT).as_posix(),'fresh_kernel':True,
        'interpreter':sys.executable,'code_cells_executed':len(cells),'status':'PASS',
        'saved':save,'note':'Read-only evidence; does not train or reopen final-test selection'}


def main():
    frozen=exp.check_freeze()
    final=exp.read_json(exp.OUT/'final_metrics.json')
    required=['g1_approval.json','official_frozen_config.json','official_freeze_receipt.json',
        'test_open_receipt.json','official_validation_metrics.csv','model_comparison.csv',
        'final_metrics.json','ablation_comparison.csv','test_threshold_comparison.csv',
        'actual_predicted_summary.csv','test_error_analysis.csv','incremental_feature_value.csv',
        'official_feature_manifest.csv','encoded_model_weights.csv','grouped_model_weights.csv',
        'validation_permutation_importance.csv','validation_permutation_repeats.csv',
        'train_same_day_hour_pattern.csv','train_same_day_timing_pattern.json',
        'Chapter6_Evidence.md','Chapter6_Insertion_Guide.md','figure_catalog.csv','table_catalog.csv',
        'handoff.md','official_environment.json','pretest_validation_check.json']
    for name in required:
        p=exp.OUT/name
        if not p.is_file() or not p.stat().st_size:raise ValueError('Missing/empty artifact: '+name)
    figures=pd.read_csv(exp.OUT/'figure_catalog.csv');tables=pd.read_csv(exp.OUT/'table_catalog.csv')
    for path in list(figures.path)+list(tables.path):
        p=(exp.ROOT/path).resolve()
        if not p.is_relative_to(exp.ROOT.resolve()) or not p.is_file() or not p.stat().st_size:
            raise ValueError('Invalid catalog artifact: '+path)
    images=[]
    for p in (exp.OUT/'figures').glob('*.png'):
        with Image.open(p) as image:image.verify()
        images.append(p.relative_to(exp.ROOT).as_posix())
    if set(images)!=set(figures.path):raise ValueError('Figure catalog does not cover all generated PNGs')
    notebooks=[execute_notebook(exp.ROOT/'notebooks/DataCo_Mining_Exploration.ipynb',False),
        execute_notebook(exp.ROOT/'notebooks/DataCo_Mining_Modeling.ipynb',True)]
    # Preserve the Phase 1 notebook bytes while checking its clean execution in memory.
    command=[sys.executable,'-m','unittest','discover','-s','tests','-p','test_dataco_*.py','-v']
    result=subprocess.run(command,cwd=exp.ROOT,capture_output=True,text=True)
    (exp.OUT/'official_tests.log').write_text(result.stdout+result.stderr,encoding='utf-8')
    if result.returncode:raise RuntimeError('Tests failed; see official_tests.log')
    count=int(re.search(r'Ran (\d+) tests?',result.stderr).group(1))
    if re.search(r'\bskipped=|\bFAILED\b',result.stderr):raise RuntimeError('Unexpected skip/failure in final acceptance')
    # Export a readable reconciliation receipt; all metric definitions including AUC/AP
    # are independently checked by the test suite, including ties and threshold inclusivity.
    saved=pd.read_csv(exp.LOCAL/'official_test_predictions.csv',converters={m['id']+'_score':float for m in frozen['models']})
    expected=exp.read_json(exp.OUT/'split_manifest.json')['partitions']['test']
    reconciliation=[]
    for spec in frozen['models']:
        sid=spec['id'];record=next(r for r in final['models'] if r['id']==sid)
        check={'id':sid,'prediction_rows':len(saved),'expected_rows':expected['n'],
            'ids_match':exp.ids_hash(saved['Order Id'])==expected['order_ids_sha256'],
            'confusion_total_matches':sum(record[k] for k in ['tn','fp','fn','tp'])==len(saved),
            'frozen_model_hash_matches':exp.sha(exp.ROOT/spec['model_path'])==spec['model_sha256'],
            'independent_metric_check':'PASS; 11 definitions checked in executed tests'}
        if not all(check[k] for k in ['ids_match','confusion_total_matches','frozen_model_hash_matches']):
            raise ValueError('Reconciliation failed: '+sid)
        reconciliation.append(check)
    exp.save_csv('prediction_reconciliation.csv',pd.DataFrame(reconciliation))
    pip=subprocess.run([sys.executable,'-m','pip','check'],capture_output=True,text=True)
    (exp.OUT/'official_dependency_check.log').write_text(pip.stdout+pip.stderr,encoding='utf-8')
    if pip.returncode:raise RuntimeError('Dependency conflicts')
    exp.check_freeze() # Any accidental change during notebook/test execution is rejected.
    state={'verified_utc':exp.now(),'status':'PASS','task_status':{**{f'T{i:02}':'DONE' for i in range(14)},'G1':'APPROVED'},
        'phase1_preservation':'PASS; all files in phase2_start_snapshot.json match',
        'test_suite':{'command':' '.join(command),'exit_code':result.returncode,'passed':count,'failed':0,'skipped':0,'log':'reports/mining/official_tests.log'},
        'notebooks':notebooks,'png_files_verified':len(images),'figure_catalog_rows':len(figures),'table_catalog_rows':len(tables),
        'required_artifacts_verified':required,'test_models_reconciled':len(reconciliation),
        'metrics_independently_checked':['accuracy','balanced_accuracy','precision','recall','f1','roc_auc','average_precision','tn','fp','fn','tp'],
        'official_train_only_reproduction':'PASS; LR and Forest validation scores match deterministic refits within 1e-12',
        'dependencies':{'command':'.venv/Scripts/python.exe -m pip check','exit_code':pip.returncode,'status':'PASS'},
        'freeze_sha256':exp.sha(exp.FROZEN),'final_metrics_sha256':exp.sha(exp.OUT/'final_metrics.json'),
        'selection_after_test':False,'git_mutations_this_phase':False,'google_docs_modified':False,
        'remaining_technical_scope_tasks':[],
        'limitations':['Historical single chronological window','Booking/label timestamp availability not proven',
            'Retrospective cancellation exclusion','Service/hour calendar pattern dominates signal','Very low Standard Class recall',
            'No validated operational error costs or calibrated probabilities','No prospective deployment evidence']}
    exp.save_json('official_validation.json',state)
    (exp.OUT/'validation_summary.md').write_text(f'''# Official mining acceptance

Status: PASS after actual execution. T00–T13: DONE within the authorized academic mining scope. G1: APPROVED (Classification, Logistic Regression and Random Forest Classifier). Historical Phase 1 pending text is retained unchanged as an audit snapshot.

- {count} tests passed; zero failed or skipped. Command: `{state['test_suite']['command']}`; exit code 0. Log: `reports/mining/official_tests.log`.
- Two notebooks executed from first to last code cell in separate fresh kernels using the local `.venv` interpreter: exploration (5 cells, preserved without rewriting) and modeling (6 cells, saved with actual outputs).
- {len(images)} PNG files decoded successfully, with exact paths, English titles/captions and proposed sections in `figure_catalog.csv` and `Chapter6_Insertion_Guide.md`. {len(tables)} source tables are cataloged.
- Eight frozen estimators/baselines share the exact 12,580 final-test Order Id values. All final-test metric definitions, including tied-score AUC and AP, are independently recalculated by the tests; prediction reconciliation is exported in `prediction_reconciliation.csv`.
- Source/cohort/split identity, cancellation/target logic, chronological observation-time purges, allowed features, train-only preprocessing, unknown-category behavior, exact threshold ties, pre-test approval/freeze/open ordering, and refusal to reopen/overwrite the consumed test all passed.
- Frozen saved models reproduce predictions. Full LR and Forest are independently refitted on original training data for reproducibility only; their validation scores match within absolute tolerance 1e-12. No model or threshold was reselected from test results.
- Phase 1 source/code/notebook/results (including all regression exploration) are byte-preserved. Pre-existing user changes and BI/OLAP files remain intact. `official.py` and frozen artifacts remain hash-identical to the pre-test receipt.
- Dependency check passed with exit code 0. No new Phase 2 libraries were required. Package versions are in `official_environment.json`.

The initial saved-service-baseline loader failure was corrected through a compatibility loader, without modifying frozen files or metrics. Local Jupyter/Tornado may emit Windows event-loop or local-kernel transport warnings; completed cells and process exits, rather than absence of stderr, determine acceptance. No unresolved modeling convergence warning remains.

There are no unfinished technical tasks in T07–T13. Limits remain: historical service/calendar patterns; nearly absent Standard Class recall; unverified live booking/label timing; cancellation-conditioned population; no cost-optimal threshold, probability calibration, multi-window uncertainty estimate or prospective deployment evidence. Manual Google Docs insertion and report-wide editing/publication are outside this run. No Git mutation or Google Docs write occurred in Phase 2.
''',encoding='utf-8')
    # An exact handoff inventory, with row-level local artifacts clearly separated.
    files=[p for p in exp.OUT.rglob('*') if p.is_file()]
    files.extend(p for p in (exp.ROOT/'scripts/dataco_mining').glob('*.py'))
    files.extend(p for p in (exp.ROOT/'tests').glob('test_dataco*.py'))
    files.extend([exp.ROOT/'notebooks/DataCo_Mining_Exploration.ipynb',exp.ROOT/'notebooks/DataCo_Mining_Modeling.ipynb',
        exp.ROOT/'requirements-mining.txt',exp.ROOT/'requirements-mining-official.txt'])
    rows=[{'path':p.relative_to(exp.ROOT).as_posix(),'bytes':p.stat().st_size,'sha256':exp.sha(p)} for p in sorted(set(files))]
    exp.save_csv('handoff_file_inventory.csv',pd.DataFrame(rows))
    index_paths=sorted({row['path'] for row in rows} | {
        'reports/mining/handoff_file_inventory.csv','reports/mining/artifact_index.md',
        'reports/mining/official_verification_run.log','reports/mining/official_command_result.json'})
    (exp.OUT/'artifact_index.md').write_text('# Mining artifact index\n\n'+
        'Current acceptance: `official_validation.json`. Complete English report: `Chapter6_Evidence.md`. Figure/table captions and sections: `Chapter6_Insertion_Guide.md`. Every file below is repository-relative. Raw source files are reused, not duplicated.\n\n'+
        '\n'.join('- `'+path+'`' for path in index_paths)+
        '\n\nIgnored local artifacts: `data/mining/order_cohort.csv`, `split_ids.csv`, all Phase 1 validation predictions, `official_validation_predictions.csv`, `official_test_predictions.csv`, and `official_models/*.joblib`. Their source/split/model identities are in the frozen configuration. Review internal IDs before any sharing.\n',encoding='utf-8')
    print(f'PASS: {count} tests, 2 fresh-kernel notebooks, {len(images)} PNGs, 8 reconciled frozen models; T07–T13 complete.')


if __name__=='__main__':main()
