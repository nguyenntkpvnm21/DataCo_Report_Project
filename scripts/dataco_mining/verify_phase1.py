"""Execute the read-only notebook and acceptance checks; stop before G1."""
import json
from pathlib import Path
import subprocess
import sys
import re
from datetime import datetime, timezone
import nbformat
from nbclient import NotebookClient
from jupyter_client import AsyncKernelManager
from PIL import Image
from .run_mining import ROOT, OUT, sha, save_json


def main():
    notebook=ROOT/'notebooks/DataCo_Mining_Exploration.ipynb'
    nb=nbformat.read(notebook,as_version=4)
    km=AsyncKernelManager(kernel_name='python3')
    km.kernel_spec.argv=[sys.executable,'-m','ipykernel_launcher','-f','{connection_file}']
    client=NotebookClient(nb,km=km,timeout=180,resources={'metadata':{'path':str(ROOT)}})
    client.owns_km=True
    client.execute()
    cells=[c for c in nb.cells if c.cell_type=='code']
    if not all(c.execution_count is not None and not any(o.output_type=='error' for o in c.outputs) for c in cells):
        raise RuntimeError('Notebook execution incomplete')
    nbformat.write(nb,notebook)
    command=[sys.executable,'-m','unittest','discover','-s','tests','-p','test_dataco_mining.py','-v']
    test=subprocess.run(command,cwd=ROOT,capture_output=True,text=True)
    (OUT/'phase1_tests.log').write_text(test.stdout+test.stderr,encoding='utf-8')
    if test.returncode:raise RuntimeError('Acceptance tests failed; see phase1_tests.log')
    n_tests=int(re.search(r'Ran (\d+) tests?',test.stderr).group(1))
    checked=[]
    for p in (OUT/'figures').glob('*.png'):
        with Image.open(p) as im:
            im.verify()
        checked.append(p.name)
    required=['input_audit.json','cohort_summary.csv','feature_manifest.csv','split_manifest.json',
        'pilot_results.csv','pilot_recommendation.md','experiment_manifest.json', 'service_diagnostics.csv',
        'environment.json','project_inventory.md','source_reconciliation.csv','order_consistency.csv']
    for name in required:
        if not (OUT/name).is_file() or (OUT/name).stat().st_size==0:raise RuntimeError('Missing '+name)
    status={'verified_utc':datetime.now(timezone.utc).isoformat(),
        'task_status':{**{f'T{i:02}':'DONE' for i in range(7)},'G1':'PENDING USER/TEAM APPROVAL',**{f'T{i:02}':'TODO' for i in range(7,14)}},
        'notebook':{'path':notebook.relative_to(ROOT).as_posix(),'fresh_kernel':True,'executed_code_cells':len(cells),'status':'PASS'},
        'tests':{'command':' '.join(command),'exit_code':test.returncode,'tests_run':n_tests,'status':'PASS','log':'reports/mining/phase1_tests.log'},
        'images_decoded':len(checked),'figures':checked,'required_artifacts_checked':required,
        'final_test_evaluated':False,
        'git_pull':'Only user-authorized git pull --ff-only to 3a17497; no add/commit/push.',
        'scope':'Acceptance for Phase 1 only. Official-model tests and T12 remain TODO.'}
    save_json('phase1_validation.json',status)
    (OUT/'phase1_status.md').write_text(f'''# Phase 1 acceptance

T00–T06: DONE after executed pilots, artifact checks, {len(cells)} notebook code cells in a fresh kernel, {n_tests} passing acceptance tests and {len(checked)} decoded PNG figures. See `phase1_validation.json` and `phase1_tests.log` for actual evidence. G1: PENDING USER/TEAM APPROVAL. T07–T13: TODO.

Checked: source preservation/control reconciliation, one eligible order per row, targets/cancellations, exact decimal aggregation, explicit rejection of conflicts/duplicate items, chronological partition separation, observation-time purges, train-only preprocessing and unknown categories, manifest feature agreement, identical validation IDs, finite predictions, independently recalculated core metrics and train-derived baselines. Existing files preserved, except the deliberate narrow `.gitignore` addition and the two documents replaced by the user-authorized fast-forward pull. No final-test predictions were generated.

All pilots ran successfully. The initial run exposed deprecation warnings; compatibility syntax was updated and the recorded rerun completed. Current model warnings are recorded in `pilot_warnings.json`; constant-target subgroup R² is explicitly undefined. The source dataset and pre-existing modified notebook/status file are unchanged.

Pending: Châu and Nguyên choose the official direction and two algorithms; threshold/cost preferences and deployable feature/label timestamp guarantees remain unestablished. No official training, final test evaluation or final Chapter 6 claim was made.
''',encoding='utf-8')
    paths=[p for p in OUT.rglob('*') if p.is_file()]
    rows=['# Phase 1 artifact index','', 'All paths are relative to the repository root. Row-level cohort, split IDs and validation predictions are local under ignored `data/mining/`.','']
    rows.extend(f'- `{p.relative_to(ROOT).as_posix()}`' for p in sorted(paths))
    (OUT/'phase1_artifact_index.md').write_text('\n'.join(rows)+'\n',encoding='utf-8')
    print(json.dumps(status,indent=2))


if __name__=='__main__':main()
