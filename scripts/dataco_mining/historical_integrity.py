"""Explicit historical-snapshot transitions; unrecorded changes always fail."""
from pathlib import Path
import hashlib
import json

ROOT=Path(__file__).resolve().parents[2]


def digest(path,mode='bytes'):
    data=Path(path).read_bytes()
    if mode=='git_lf':data=data.replace(b'\r\n',b'\n')
    return hashlib.sha256(data).hexdigest()


def validate_transition(path,old_hash,rule=None):
    path=Path(path)
    if path.is_file() and digest(path)==old_hash:return 'unchanged'
    if not rule or rule['old_sha256']!=old_hash or not rule.get('justification') or not rule.get('evidence'):
        raise ValueError('Unapproved historical change: '+str(path))
    if rule['action']=='deleted':
        if path.exists():raise ValueError('Approved-deleted file unexpectedly present: '+str(path))
    elif rule['action']=='replaced':
        if not path.is_file() or digest(path,rule.get('encoding','bytes'))!=rule['new_sha256']:
            raise ValueError('Approved replacement differs: '+str(path))
    elif rule['action']=='external_context':
        # Not an experimental dependency: a local task note absent from a clean checkout.
        if path.exists() and digest(path)!=old_hash:raise ValueError('Unexpected local-context change: '+str(path))
    else:raise ValueError('Invalid historical change action')
    return 'approved_'+rule['action']


def verify_snapshot(name,root=ROOT):
    root=Path(root);out=root/'reports/mining'
    snapshot=json.loads((out/('phase2_start_snapshot.json' if name=='phase2' else 'provenance/initial_file_hashes.json')).read_text(encoding='utf-8'))
    ledger=json.loads((out/'provenance/approved_changes.json').read_text(encoding='utf-8'))
    protected={r['path'] for r in json.loads((out/'provenance/accepted_evidence.json').read_text(encoding='utf-8'))['immutable_files']}
    rules={r['path']:r for r in ledger[name]};result=[]
    for row in snapshot['files']:
        if row['path'] in protected and (not (root/row['path']).is_file() or digest(root/row['path'])!=row['sha256']):
            raise ValueError('Immutable historical evidence modified: '+row['path'])
        result.append({'path':row['path'],'status':validate_transition(root/row['path'],row['sha256'],rules.get(row['path']))})
    return result
