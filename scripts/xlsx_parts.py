"""Read and patch plain validation worksheets without rewriting other XLSX parts.

The OLAP analysis workbook is never a write target. Connections, caches, styles,
comments, formulas outside explicitly addressed cells, and ZIP entries survive.
"""
import io
import posixpath
import re
import xml.etree.ElementTree as E
from pathlib import Path
from zipfile import ZipFile

S = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'
R = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
T = lambda tag: '{'+S+'}'+tag


class Book:
    def __init__(self, path_or_bytes):
        self.zip = ZipFile(io.BytesIO(path_or_bytes) if isinstance(path_or_bytes, bytes) else path_or_bytes)
        self.parts = {n:self.zip.read(n) for n in self.zip.namelist()}
        self.infos = self.zip.infolist()
        wb = E.fromstring(self.parts['xl/workbook.xml'])
        rel = {r.get('Id'):r.get('Target') for r in E.fromstring(self.parts['xl/_rels/workbook.xml.rels'])}
        self.sheets = {}
        for row in wb.find(T('sheets')):
            target=rel[row.get('{'+R+'}id')]
            self.sheets[row.get('name')]=target.lstrip('/') if target.startswith('/') else posixpath.normpath('xl/'+target)
        self.strings=[]
        if 'xl/sharedStrings.xml' in self.parts:
            self.strings=[''.join(x.itertext()) for x in E.fromstring(self.parts['xl/sharedStrings.xml'])]
        self.zip.close()

    def cells(self, sheet):
        result={}
        for c in E.fromstring(self.parts[self.sheets[sheet]]).iter(T('c')):
            val=c.find(T('v')); kind=c.get('t'); value=val.text if val is not None else None
            if kind=='inlineStr':value=''.join(c.find(T('is')).itertext())
            elif kind=='s':value=self.strings[int(value)]
            elif kind not in ['str','e'] and value is not None:
                value=float(value) if any(x in value for x in ['.','E','e']) else int(value)
            result[c.get('r')]=value
        return result

    def patch(self, sheet, updates):
        part=self.sheets[sheet]; root=E.fromstring(self.parts[part]); data=root.find(T('sheetData'))
        for address,value in updates.items():
            rownum=int(re.search(r'\d+',address).group())
            row=next((r for r in data if int(r.get('r'))==rownum),None)
            if row is None:row=E.SubElement(data,T('row'),{'r':str(rownum)})
            c=next((c for c in row if c.get('r')==address),None)
            if c is None:c=E.SubElement(row,T('c'),{'r':address})
            for child in list(c):c.remove(child)
            c.attrib.pop('t',None)
            if isinstance(value,(int,float)):
                E.SubElement(c,T('v')).text=str(value)
            elif value is not None:
                c.set('t','inlineStr');E.SubElement(E.SubElement(c,T('is')),T('t'),
                    {'{http://www.w3.org/XML/1998/namespace}space':'preserve'}).text=str(value)
        def column(cell):
            n=0
            for char in re.match('[A-Z]+',cell.get('r')).group():n=n*26+ord(char)-64
            return n
        for row in data:row[:]=sorted(row,key=column)
        data[:]=sorted(data,key=lambda r:int(r.get('r')))
        E.register_namespace('',S)
        self.parts[part]=E.tostring(root,encoding='utf-8',xml_declaration=True)

    def write(self, path):
        path=Path(path)
        if path.name=='DataCo_OLAP_Analysis.xlsx':raise ValueError('OLAP workbook is a protected read-only artifact.')
        temp=path.with_suffix('.tmp.xlsx')
        with ZipFile(temp,'w') as out:
            for info in self.infos:out.writestr(info,self.parts[info.filename])
        with ZipFile(temp) as check:
            assert check.testzip() is None
            for name in check.namelist():
                if name.endswith(('.xml','.rels')):E.fromstring(check.read(name))
        temp.replace(path)
