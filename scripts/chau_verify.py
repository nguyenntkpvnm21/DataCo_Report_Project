"""Verify workbook content, preservation, official rules and static model contracts.

All checks are offline. This is not proof of current SQL/SSAS runtime state.
"""
from collections import Counter
from decimal import Decimal
import hashlib
import json
import re
import xml.etree.ElementTree as E
from dataco_contract import ROOT, SOURCE, DIMENSIONS, contract, sha
from validation_evidence import evaluate
from xlsx_parts import Book


def main():
    checks=[]
    def check(name, condition):
        checks.append({'check':name,'passed':bool(condition)})
        assert condition, name
    b=Book(ROOT/'reports/DataCo_Analysis_Validation.xlsx'); rules=contract()
    check('Three required validation sheets',list(b.sheets)==['Q01-Q10','Staging Validation','SSAS Validation'])
    q=b.cells('Q01-Q10'); stage=b.cells('Staging Validation'); s=b.cells('SSAS Validation')
    headers=['ID / Report Section','Business Question','Decision Objective','Fact / Grain','Dimension / Analysis Level',
             'Measure / CSV Source','Business Calculation','Filters / Scope','Expected Result / Sort Order',
             'Proposed Visualization','Acceptance Checks / Warehouse Requirements','Items to Confirm','Report section']
    check('Question sheet headers', [q.get(f'{chr(65+i)}4') for i in range(13)]==headers)
    fields=['id','question','objective','grain','dimensions','source_measures','calculation','filters','result',
            'visualization','acceptance','decisions','planning_pages']
    for rn,question in enumerate(rules['questions'],5):
        check(question['id']+' complete official specification',
              all(q.get(f'{chr(65+i)}{rn}')==question[k] for i,k in enumerate(fields)))
    check('Historical staging scope is explicit','LEGACY' in stage['A1'] and 'not natural keys' in stage['A2'].lower())
    check('Historical staging headers retained',all(stage.get(a) for a in ['A4','B4','C4','D4','E4','F4','G4','H4']))
    check('Historical repeat confirmation scope retained',stage['G106']=='ACCEPTED (operator confirmation)' and 'not independently verified' in stage['H106'])
    for col in ['D','E','F']:
        for rn in [8,9,10,11]:
            check(f'Exact historical money text {col}{rn}',isinstance(stage[f'{col}{rn}'],str))
            Decimal(stage[f'{col}{rn}'])
    preservation=json.loads((ROOT/'reports/ssas_validation/workbook_preservation.json').read_text())
    check('All original workbook ZIP parts retained',set(b.parts)==set(preservation['original_part_set']))
    check('Styles comments formulas and unrelated parts preserved',all(hashlib.sha256(b.parts[p]).hexdigest()==v for p,v in preservation['preserved_input_parts_sha256'].items()))
    retained={k:v for k,v in stage.items() if k not in ['A1','A2']}
    check('Every retained staging observation preserved',hashlib.sha256(json.dumps(retained,sort_keys=True,ensure_ascii=False).encode()).hexdigest()==preservation['retained_staging_values_sha256'])
    refs=json.loads((ROOT/'reports/ssas_validation/reference_tests.json').read_text())
    obs=json.loads((ROOT/'reports/ssas_validation/saved_observations.json').read_text())
    lookup={r['test_id']:r for r in obs['observations']}
    check('Ninety unique contexts across seven groups',len(refs['tests'])==len({r['test_id'] for r in refs['tests']})==90 and {r['test_id'][:5] for r in refs['tests']}=={f'SV-0{i}' for i in range(1,8)})
    check('SSAS headers retained',[s.get(f'{chr(65+i)}4') for i in range(12)]==['Test ID','Measure','Dimension / Grain','Filter Context','SQL/CSV Result','SSAS Result','Difference','Conclusion','Reference query / evidence','Cube query / evidence','Precision / tolerance','Notes'])
    results=[]
    for rn,ref in enumerate(refs['tests'],5):
        r=evaluate(ref,lookup.get(ref['test_id'])); results.append(r)
        expected=int(ref['reference_result']) if ref['reference_kind']=='count' and ref['reference_result'] is not None else ref['reference_result']
        check(ref['test_id']+' reference and evidenced status',s[f'A{rn}']==ref['test_id'] and s[f'E{rn}']==expected and
              s.get(f'F{rn}')==r['ssas_result'] and s.get(f'G{rn}')==r['difference'] and
              s[f'H{rn}']==r['conclusion'] and s.get(f'J{rn}')==r['cube_evidence'])
    check('No unmatched or failed saved comparisons',not any(r['conclusion']=='FAIL' for r in results) and len(lookup)==46)
    baseline=json.loads((ROOT/'reports/naturalkeys_validation/baseline.json').read_text())
    check('Source hash and official revision',baseline['csv_sha256']==sha(SOURCE) and baseline['rules_revision']==rules['revision']==refs['revision'])
    check('Ten dimension baselines',baseline['dimensions']==DIMENSIONS)
    check('All offline source checks passed',baseline['passed'] and all(baseline['checks'].values()))
    mdx=(ROOT/'ssas/analysis/DataCo_Business_Analysis.mdx').read_text(encoding='utf-8-sig')
    statements=re.split(r'(?m)^SELECT\s*$',mdx)[1:]
    check('Ten business MDX SELECT statements',len(statements)==10)
    for i,(question,statement) in enumerate(zip(rules['questions'],statements),1):
        head=statement.split('FROM [DataCo]',1)[0]
        check(f'Q{i:02} official measure names in MDX',all('[Measures].['+name+']' in head for name in question['source_measures'].split('; ')))
        check(f'Q{i:02} cancellation filter scope',('WHERE EXCEPT' in statement)==(i<=5))
    check('Q02 uses whole analytical-scope default member',
          '[DimDestination].[Destination Hierarchy].DefaultMember' in mdx and '.PARENT' not in statements[1].upper())
    check('Q03 ten products by after-discount sales',bool(re.search(r',\s*10,\s*\[Measures\]\.\[Sales After Discount\]',statements[2])))
    check('Q04 category sales/profit/margin without mandatory median flag',
          '[Category].MEMBERS' in statements[3] and 'MEDIAN(' not in statements[3].upper())
    check('Q08 Region threshold and descending rate',
          '[Region].MEMBERS' in statements[7] and '[Measures].[Eligible Order Count] >= 100' in statements[7] and 'BDESC' in statements[7])
    sql=(ROOT/'sql/14_Export_DW_NaturalKeys.sql').read_text(encoding='utf-16')
    check('Natural-key schema: eleven tables eleven PK eleven FK zero IDENTITY one CHECK',
        len(re.findall(r'CREATE TABLE',sql))==11 and len(re.findall(r'PRIMARY KEY',sql))==11 and
        len(re.findall(r'FOREIGN KEY',sql))==11 and not re.search(r'\bIDENTITY\s*\(',sql) and len(re.findall(r'CHECK\s*\(',sql))==1)
    ns={'a':'http://schemas.microsoft.com/analysisservices/2003/engine'}
    cube=E.parse(ROOT/'ssas/DataCo_SSAS_NaturalKeys/DataCo.cube').getroot()
    groups=cube.findall('./a:MeasureGroups/a:MeasureGroup',ns)
    check('Three named measure groups',[g.findtext('a:Name',namespaces=ns) for g in groups]==['Fact Order Item','Distinct Orders','Order Delivery'])
    check('Fourteen base and five calculated measures',sum(len(g.findall('./a:Measures/a:Measure',ns)) for g in groups)==14 and
          len(re.findall(r'CREATE MEMBER',E.tostring(cube,encoding='unicode'),re.I))==5)
    check('Eight database dimensions and nine cube roles',len(list((ROOT/'ssas/DataCo_SSAS_NaturalKeys').glob('*.dim')))==8 and len(cube.findall('./a:Dimensions/a:Dimension',ns))==9)
    delivery_group=groups[2]
    check('Delivery measures unrelated to Product and suppressed',delivery_group.findtext('a:IgnoreUnrelatedDimensions',namespaces=ns)=='false' and
          'DimProduct' not in [x.findtext('a:CubeDimensionID',namespaces=ns) for x in delivery_group.findall('./a:Dimensions/a:Dimension',ns)])
    for name in ['Load_Dimensions_NaturalKeys','Load_FactOrderItem_NaturalKeys']:
        package=E.parse(ROOT/f'ssis/DataCo_SSIS/DataCo_SSIS/{name}.dtsx').getroot();dts='{www.microsoft.com/SqlServer/Dts}'
        flat=[e for e in package.iter() if dts+'HeaderRowDelimiter' in e.attrib]
        check(name+' CRLF and 53-column source metadata',bool(flat) and all(e.get(dts+'HeaderRowDelimiter')=='_x000D__x000A_' and len(e.find(dts+'FlatFileColumns'))==53 and e.find(dts+'FlatFileColumns')[-1].get(dts+'ColumnDelimiter')=='_x000D__x000A_' for e in flat))
        check(name+' has no staging or Derived Column',not any('DerivedColumn' in e.get('componentClassID','') for e in package.iter('component')) and 'dbo.StgDataCo' not in E.tostring(package,encoding='unicode'))
    summary={'basis':'Offline artifact/content checks only','checks':checks,'passed':all(c['passed'] for c in checks),
             'checks_passed':len(checks),'saved_status_counts':dict(Counter(r['conclusion'] for r in results)),
             'runtime_executed':False}
    (ROOT/'reports/naturalkeys_validation/verification.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in summary.items() if k!='checks'},indent=2))


if __name__=='__main__':main()
