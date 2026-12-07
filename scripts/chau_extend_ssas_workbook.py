"""Append/update SSAS Validation, preserving the bytes of every existing sheet.

New cell values and worksheet geometry are authored with Artifact Tool. Only the
new worksheet and package registration metadata are merged into the original XLSX.
Existing styles, comments, formulas and worksheet parts remain byte-identical.
No verified cube observations may be overwritten by a preparation rerun.
"""
from __future__ import annotations
import copy
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as E
from zipfile import ZipFile, ZIP_DEFLATED
from decimal import Decimal

from openpyxl import load_workbook

ROOT=Path(__file__).resolve().parents[1]
TEMP=Path(tempfile.gettempdir())/'bi_chau_ssas_stage'
S='http://schemas.openxmlformats.org/spreadsheetml/2006/main'
R='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
P='http://schemas.openxmlformats.org/package/2006/relationships'
C='http://schemas.openxmlformats.org/package/2006/content-types'
T=lambda n:'{'+S+'}'+n
E.register_namespace('',S)
E.register_namespace('r',R)


def artifacts(target):
    TEMP.mkdir(exist_ok=True)
    runtime=Path(os.environ.get('ARTIFACT_NODE_MODULES',str(Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules')))
    junction=TEMP/'node_modules'
    if not junction.exists():subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{junction}' -Target '{runtime}' | Out-Null"],check=True)
    builder=TEMP/'chau_ssas_workbook.mjs';shutil.copy2(ROOT/'scripts/chau_ssas_workbook.mjs',builder)
    return builder


def main():
    import sys
    target=ROOT/'reports/DataCo_Analysis_Validation.xlsx'
    builder=artifacts(target)
    if '--preview' in sys.argv:
        subprocess.run(['node',str(builder),'preview',str(target),'unused','unused',str(TEMP)],check=True)
        return
    data=json.loads((ROOT/'reports/ssas_validation/reference_tests.json').read_text())
    w=load_workbook(target)
    assert 'Q01-Q10' in w.sheetnames and 'Staging Validation' in w.sheetnames
    if 'SSAS Validation' in w.sheetnames:
        old=w['SSAS Validation']
        # A prepared sheet can be regenerated, but populated cube results need review.
        if any(old.cell(r,6).value is not None or old.cell(r,8).value not in [None,'Blocked','Pending','BLOCKED','PENDING'] for r in range(5,old.max_row+1)):
            raise ValueError('Verified SSAS results already exist. Review/import them instead of overwriting.')
    if (target.parent/('~$'+target.name)).exists():raise RuntimeError('Close the workbook before updating it.')
    w.close()
    # Windows exclusive open detects an open Excel/file lock without controlling the UI.
    import ctypes
    create=ctypes.windll.kernel32.CreateFileW;create.argtypes=[ctypes.c_wchar_p,ctypes.c_uint32,ctypes.c_uint32,ctypes.c_void_p,ctypes.c_uint32,ctypes.c_uint32,ctypes.c_void_p];create.restype=ctypes.c_void_p
    h=create(str(target),0x80000000,0,None,3,0,None)
    if h==ctypes.c_void_p(-1).value:raise RuntimeError('Workbook is locked/open; close it first.')
    ctypes.windll.kernel32.CloseHandle.argtypes=[ctypes.c_void_p];ctypes.windll.kernel32.CloseHandle(h)
    rows=[]
    for r in data['tests']:
        v=r['reference_result']
        if r['reference_kind']=='count' and v is not None:v=int(v)
        rows.append([r['test_id'],r['measure'],r['dimension_grain'],r['filter_context'],v,None,None,'Blocked',
                     r['reference_evidence'],None,r['precision_tolerance'],r['notes'] or
                     'Independent CSV reference prepared. Actual processed DataCo cube and verified object names are unavailable.'])
    payload={'headers':['Test ID','Measure','Dimension / Grain','Filter Context','SQL/CSV Result','SSAS Result','Difference','Conclusion',
             'Reference query / evidence','Cube query / evidence','Precision / tolerance','Notes'],
             'subtitle':'Independent CSV references. Approved rules: a9a1c95. Cube results are blank; no SSAS test has passed. Existing sheets retain their original revision.',
             'rows':rows}
    payload_path=TEMP/'ssas_workbook_payload.json';payload_path.write_text(json.dumps(payload,ensure_ascii=False),encoding='utf-8')
    authored=TEMP/'ssas_authored.xlsx'
    subprocess.run(['node',str(builder),'build',str(target),str(payload_path),str(authored),str(TEMP)],check=True)
    backup=TEMP/'workbook_before_ssas.xlsx'
    if not backup.exists():shutil.copy2(target,backup)
    with ZipFile(target) as original,ZipFile(authored) as new:
        parts={n:original.read(n) for n in original.namelist()}
        wb=E.fromstring(parts['xl/workbook.xml']);rels=E.fromstring(parts['xl/_rels/workbook.xml.rels']);types=E.fromstring(parts['[Content_Types].xml'])
        sheets=wb.find(T('sheets'))
        existing=next((x for x in sheets if x.attrib['name']=='SSAS Validation'),None)
        if existing is None:
            num=max(int(x.attrib['sheetId']) for x in sheets)+1
            used={x.attrib['Id'] for x in rels};i=1
            while f'rId{i}' in used:i+=1
            rid=f'rId{i}';part=f'xl/worksheets/sheet{num}.xml'
            E.SubElement(sheets,T('sheet'),{'name':'SSAS Validation','sheetId':str(num),'{'+R+'}id':rid})
            E.SubElement(rels,'{'+P+'}Relationship',{'Id':rid,'Type':R+'/worksheet','Target':f'/xl/worksheets/sheet{num}.xml'})
            E.SubElement(types,'{'+C+'}Override',{'PartName':'/'+part,'ContentType':'application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml'})
        else:
            rid=existing.attrib['{'+R+'}id'];link=next(x for x in rels if x.attrib['Id']==rid)
            loc=link.attrib['Target'];part=loc.lstrip('/') if loc.startswith('/') else 'xl/'+loc
        root=E.fromstring(new.read('xl/worksheets/sheet1.xml'))
        ss=[]
        if 'xl/sharedStrings.xml' in new.namelist():ss=[''.join(x.itertext()) for x in E.fromstring(new.read('xl/sharedStrings.xml')).findall(T('si'))]
        original_sheet=E.fromstring(parts['xl/worksheets/sheet2.xml'])
        style={x.attrib['r']:x.attrib.get('s') for x in original_sheet.iter(T('c'))}
        mapped={'A':'B','B':'B','C':'H','D':'H','E':'D','F':'D','G':'F','H':'G','I':'H','J':'H','K':'H','L':'H'}
        for cell in root.iter(T('c')):
            address=cell.attrib['r'];row=int(''.join(filter(str.isdigit,address)));col=''.join(filter(str.isalpha,address))
            sample='A1' if row==1 else 'A2' if row==2 else ('A4' if col not in 'ABCDEFGH' else col+'4') if row==4 else mapped[col]+('8' if col in ['E','F','G'] else '5')
            if style.get(sample) is not None:cell.set('s',style[sample])
            else:cell.attrib.pop('s',None)
            if cell.attrib.get('t')=='s':
                text=ss[int(cell.find(T('v')).text)];cell.remove(cell.find(T('v')));cell.set('t','inlineStr')
                E.SubElement(E.SubElement(cell,T('is')),T('t')).text=text
        # Native filter and stable leading context columns for long review tables.
        filter_node=root.find(T('autoFilter'))
        if filter_node is None:
            node=E.Element(T('autoFilter'),{'ref':f'A4:L{len(rows)+4}'})
            merged=root.find(T('mergeCells'))
            root.insert(list(root).index(merged) if merged is not None else list(root).index(root.find(T('sheetData')))+1,node)
        for view in wb.findall('.//'+T('workbookView')):view.set('activeTab',str(len(sheets)-1))
        parts[part]=E.tostring(root,encoding='utf-8',xml_declaration=True)
        for name,obj in [('xl/workbook.xml',wb),('xl/_rels/workbook.xml.rels',rels),('[Content_Types].xml',types)]:parts[name]=E.tostring(obj,encoding='utf-8',xml_declaration=True)
        output=TEMP/'workbook_with_ssas.xlsx'
        with ZipFile(output,'w',ZIP_DEFLATED) as dest:
            for name,content in parts.items():dest.writestr(name,content)
    with ZipFile(target) as before,ZipFile(output) as after:
        allowed={part,'xl/workbook.xml','xl/_rels/workbook.xml.rels','[Content_Types].xml'}
        assert all(before.read(n)==after.read(n) for n in before.namelist() if n not in allowed)
    saved=load_workbook(output);s=saved['SSAS Validation']
    assert saved.sheetnames==['Q01-Q10','Staging Validation','SSAS Validation']
    assert s.max_row==len(rows)+4
    for rn,expected in enumerate(rows,5):
        for cn,value in enumerate(expected,1):assert s.cell(rn,cn).value==value,(rn,cn,value,s.cell(rn,cn).value)
    assert all(s.cell(r,6).value is None and s.cell(r,7).value is None and s.cell(r,8).value=='Blocked' for r in range(5,s.max_row+1))
    saved.close();shutil.copy2(output,target)
    result={'ssas_rows':len(rows),'ssas_results_supplied':0,'ssas_passed':0,'existing_sheet_parts_byte_identical':True,
            'existing_styles_comments_and_unrelated_parts_preserved':True,'reference_revision':data['revision'],
            'workbook_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),
            'preserved_input_parts_sha256':{n:hashlib.sha256(before_content).hexdigest()
                for n,before_content in parts.items() if n not in allowed}}
    (ROOT/'reports/ssas_validation/workbook_preservation.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
