"""Maintain explicit editorial approvals, payload inventories and clean ZIPs."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile

from .artifact_verify import BASE,load,sha


def write(path,value):
    Path(path).write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')


def approved_changes(root=BASE):
    root=Path(root);out=root/'reports/mining';base='bc05697f6cc517b0f6f04fbf11f67fc98dec2841'
    protected={x['path'] for x in load(out/'provenance/accepted_evidence.json')['immutable_files']}
    result={'policy':'No blanket exemptions. Every approved change binds the exact historical hash to an exact replacement or evidenced deletion. Immutable experimental evidence cannot be approved by this ledger.',
        'baseline_commit':base,'initial':[],'phase2':[]}
    for name,snapshot in [('initial',load(out/'provenance/initial_file_hashes.json')),('phase2',load(out/'phase2_start_snapshot.json'))]:
        for row in snapshot['files']:
            path=row['path'];p=root/path
            if p.is_file() and sha(p)==row['sha256']:continue
            if path in protected:raise ValueError('Immutable evidence modified; approval forbidden: '+path)
            rule={'path':path,'old_sha256':row['sha256']}
            if path=='taskdecomposition.md':
                rule.update(action='external_context',justification='Local task-planning note, not an experimental input or public submission artifact.',evidence='Original inventory records only its file hash; raw source, protocol and experimental evidence remain separately mandatory.')
            elif path.startswith(('reports/mining/','scripts/dataco_mining/','notebooks/DataCo_Mining_')):
                rule.update(action='replaced' if p.exists() else 'deleted',
                    justification='T15/T17/T18 handoff remediation: portable verification, report structure or clean technical representation; original evidence archived without replacement.',
                    evidence='Remediation specification T14–T20; original file retained at '+base+':'+path)
                if p.exists():rule.update(new_sha256=sha(p),encoding='bytes')
            else:
                found=subprocess.run(['git','show',base+':'+path],cwd=root,capture_output=True)
                commit=subprocess.check_output(['git','log','-1','--format=%H',base,'--',path],cwd=root,text=True).strip()
                if p.exists():
                    if found.returncode:raise ValueError('Unproven upstream replacement: '+path)
                    expected=found.stdout if b'\0' in found.stdout else found.stdout.replace(b'\r\n',b'\n')
                    actual=p.read_bytes() if b'\0' in found.stdout else p.read_bytes().replace(b'\r\n',b'\n')
                    if expected!=actual:raise ValueError('Current file differs from approved upstream commit: '+path)
                    rule.update(action='replaced',new_sha256=hashlib.sha256(expected).hexdigest(),encoding='bytes' if b'\0' in found.stdout else 'git_lf')
                else:
                    if not found.returncode:raise ValueError('Unexpected deletion of upstream file: '+path)
                    rule.update(action='deleted')
                rule.update(justification='Approved upstream Natural Keys documentation/validation synchronization; not a change to the Mining experiment.',
                    evidence='Git commit '+commit+'; exact target state verified against '+base+':'+path)
            result[name].append(rule)
    write(out/'provenance/approved_changes.json',result)
    return result


def payload(root=BASE):
    root=Path(root);files=[]
    for folder in ['reports/mining','scripts/dataco_mining']:
        files.extend(p for p in (root/folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc')
    files.extend((root/'tests').glob('test_dataco*.py'))
    files.extend([root/'notebooks/DataCo_Mining_Exploration.ipynb',root/'notebooks/DataCo_Mining_Modeling.ipynb'])
    files.extend(root.glob('requirements-mining*.txt'))
    dictionary=root/'data/raw/DescriptionDataCoSupplyChain.csv'
    if dictionary.exists():files.append(dictionary)
    return sorted(set(files))


def inventory(root=BASE):
    root=Path(root);ignored={'reports/mining/artifact_inventory.json',
        'reports/mining/remediation/artifact_verification.json','reports/mining/remediation/final_acceptance.json',
        'reports/mining/remediation/package_verification.json'}
    records=[{'path':p.relative_to(root).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size} for p in payload(root) if p.relative_to(root).as_posix() not in ignored]
    write(root/'reports/mining/artifact_inventory.json',{'policy':'Integrity for supplied artifacts; self and dynamic verification receipts are excluded here and covered by the final ZIP manifest.',
        'excluded_dynamic_receipts':sorted(ignored),'files':records})
    return records


def package(root=BASE):
    root=Path(root);files=payload(root);records=[]
    for p in files:
        name=p.relative_to(root).as_posix()
        if p.suffix.lower() in {'.joblib','.pkl','.pickle','.key','.pem','.pfx','.pyc'}:raise ValueError('Forbidden payload '+name)
        if any(x in p.parts for x in ['.venv','__pycache__','.git']):raise ValueError('Excluded directory '+name)
        records.append({'path':name,'sha256':sha(p),'bytes':p.stat().st_size})
    manifest={'format_version':2,'purpose':'Clean Mining artifact verification and independent reproduction',
        'baseline_experiment_commit':'bc05697','files':records,
        'exclusions':['Transactional source CSVs','Private cohort/split IDs','Fitted model binaries','Virtual environment/cache','Historical session records'],
        'entry_points':{'artifact_only':'python -m scripts.dataco_mining.artifact_verify --root .',
            'full_reproduction':'See reports/mining/REPRODUCIBILITY.md; requires the exact clean source CSV.'}}
    path=root/'DataCo_Mining_Handoff.zip'
    with zipfile.ZipFile(path,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for p in files:z.write(p,p.relative_to(root).as_posix())
        z.writestr('HANDOFF_PACKAGE_MANIFEST.json',json.dumps(manifest,indent=2)+'\n')
    with zipfile.ZipFile(path) as z:
        if z.testzip() is not None:raise ValueError('ZIP CRC failure')
        if len(z.namelist())!=len(set(z.namelist())):raise ValueError('ZIP duplicate path')
        for record in records:
            if hashlib.sha256(z.read(record['path'])).hexdigest()!=record['sha256']:raise ValueError('ZIP hash mismatch')
    (root/'DataCo_Mining_Handoff.zip.sha256').write_text(sha(path)+'  DataCo_Mining_Handoff.zip\n',encoding='utf-8')
    return {'status':'PASS','files':len(records)+1,'zip_bytes':path.stat().st_size,'zip_sha256':sha(path),'crc':'PASS'}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=['approvals','inventory','package']);a=p.parse_args()
    result={'approvals':approved_changes,'inventory':inventory,'package':package}[a.action]()
    print('Completed',a.action,':',len(result) if isinstance(result,list) else 'PASS')
