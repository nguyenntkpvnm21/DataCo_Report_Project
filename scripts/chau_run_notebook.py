"""Execute Chau's baseline notebook with the installed IPython and capture real outputs.

The cells use ordinary Python, so nbformat/nbclient are not required. Every code
cell runs sequentially in one IPython namespace with the project as its cwd.
"""
import json
import os
from pathlib import Path
from datetime import datetime, timezone
from IPython.core.interactiveshell import InteractiveShell
from IPython.utils.capture import capture_output

ROOT=Path(__file__).resolve().parents[1]
path=ROOT/'notebooks/DataCo_Analysis_Validation.ipynb'
notebook=json.loads(path.read_text(encoding='utf-8'))
os.chdir(ROOT)
shell=InteractiveShell.instance()
executed=0
for cell in notebook['cells']:
    if cell['cell_type']!='code':continue
    executed+=1
    with capture_output(stdout=True,stderr=True,display=True) as captured:
        result=shell.run_cell(''.join(cell['source']),store_history=True)
    cell['execution_count']=executed
    cell['outputs']=[]
    for name,text in [('stdout',captured.stdout),('stderr',captured.stderr)]:
        if text:cell['outputs'].append({'output_type':'stream','name':name,'text':text.splitlines(keepends=True)})
    for rich in captured.outputs:
        cell['outputs'].append({'output_type':'display_data','data':rich.data,'metadata':rich.metadata})
    if result.error_before_exec or result.error_in_exec:
        raise RuntimeError(f'Notebook code cell {executed} failed: {result.error_before_exec or result.error_in_exec}')
notebook.setdefault('metadata',{})['chau_execution']={
    'executed_utc':datetime.now(timezone.utc).isoformat(),
    'runner':'scripts/chau_run_notebook.py (installed IPython)',
    'code_cells_executed':executed,'status':'passed','sql_executed':False}
path.write_text(json.dumps(notebook,indent=1,ensure_ascii=False)+'\n',encoding='utf-8')
print(f'Executed {executed} code cells successfully and saved actual captured outputs.')
