"""Generate the six-section English chapter and portable evidence notebooks.

Reads accepted results only; never fits models or rewrites experimental receipts.
"""
import argparse
import csv
import json
from pathlib import Path
from .artifact_verify import sha,load,rows

ROOT=Path(__file__).resolve().parents[2]

def table(data,columns):
    def value(s, column):
        if s is None or s=='':return 'Undefined'
        if column in {'report_table', 'section'}:
            return str(s)
        try:
            n=float(s)
            return str(int(n)) if n.is_integer() else f'{n:.4f}'
        except (ValueError,TypeError):return str(s).replace('|','/')
    return '| '+' | '.join(columns)+' |\n|'+'|'.join(['---']*len(columns))+'|\n'+'\n'.join('| '+' | '.join(value(r.get(c), c) for c in columns)+' |' for r in data)

def generate(root=ROOT,notebooks=True):
    root=Path(root);out=root/'reports/mining';templates=Path(__file__).parent/'templates'
    baseline=load(out/'provenance/accepted_evidence.json')
    for item in baseline['immutable_files']:
        p=root/item['path']
        if not p.is_file() or sha(p)!=item['sha256']:raise ValueError('Accepted experiment evidence differs: '+item['path'])
    definitions=[
        (1,'6.1','pilot_results.csv','Classification and Regression validation pilots',['direction','model','accuracy','balanced_accuracy','f1','roc_auc','mae','rmse','r2']),
        (2,'6.2','cohort_summary.csv','Source-to-order preparation and cohort exclusions',['stage','rows','grain']),
        (3,'6.3','split_summary.csv','Chronological partitions and boundary exclusions',['partition','n','order_min','order_max','late_rate']),
        (4,'6.3','official_validation_metrics.csv','Validation operating points',['id','operating_point','threshold','balanced_accuracy','precision','recall','f1','fp','fn']),
        (5,'6.6','model_comparison.csv','Final-test baseline and full-model comparison',['id','threshold','accuracy','balanced_accuracy','precision','recall','f1','roc_auc','average_precision','fp','fn']),
        (6,'6.6','ablation_comparison.csv','Final-test algorithm-level ablation',['id','feature_set','balanced_accuracy','precision','recall','f1','roc_auc','average_precision']),
        (7,'6.6','test_error_analysis.csv','Forest final-test shipping-service errors',['group','n','late_n','tp','fp','fn','tn','precision','recall','roc_auc'])]
    text=(templates/'chapter6.md').read_text(encoding='utf-8');catalog=[]
    for n,section,file,title,columns in definitions:
        data=rows(out/file)
        if n==4:data=[r for r in data if r['id'] in ['shipping_rate','lr_full','rf_full']]
        if n==5:data=[r for r in data if r['id'] in ['majority','shipping_rate','lr_full','rf_full']]
        if n==7:data=[r for r in data if r['id']=='rf_full' and r['group_column']=='Shipping Mode']
        text=text.replace('{{TABLE_'+str(n)+'}}',f'Table 6.{n}. {title}.\n\n'+table(data,columns)+'\n')
        catalog.append({'path':'reports/mining/'+file,'section':section,'title':title,'report_table':'6.'+str(n)})
    (out/'Chapter6_Evidence.md').write_text(text,encoding='utf-8')
    figures=rows(templates/'figures.csv')
    for name,data,fields in [('figure_catalog.csv',figures,['path','title','section','caption','report_figure']),('table_catalog.csv',catalog,['path','section','title','report_table'])]:
        with (out/name).open('w',newline='',encoding='utf-8') as f:
            w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(data)
    guide=['# Chapter 6 insertion guide','','Final structure: six subsections, seven tables and ten selected figures. Supporting experimental figures remain technical evidence.','']
    selected=sorted([r for r in figures if r['report_figure']],key=lambda r:int(r['report_figure'].split('.')[1]))
    for r in selected:
        guide += [f"## Figure {r['report_figure']}: {r['title']}",'',f"Path: `{r['path']}`",f"Section: {r['section']}",f"Caption: {r['caption']}",'']
    guide+=['## Seven report tables','',table(catalog,['report_table','title','section','path']),'','## Supporting figures','']
    guide += [f"- `{r['path']}`: {r['caption']}" for r in figures if not r['report_figure']]
    guide+=['','The supplied Section 6.2 imputation correction is included verbatim in the chapter. No Google Docs content is edited by this generator.']
    (out/'Chapter6_Insertion_Guide.md').write_text('\n'.join(guide)+'\n',encoding='utf-8')
    if notebooks:write_notebooks(root)

def write_notebooks(root):
    import nbformat
    setup="""from pathlib import Path
import sys
import pandas as pd
from IPython.display import display, Markdown, Image
root=next(p for p in [Path.cwd(),*Path.cwd().parents] if (p/'scripts/dataco_mining/artifact_verify.py').is_file())
if str(root) not in sys.path:sys.path.insert(0,str(root))
from scripts.dataco_mining.artifact_verify import verify
result=verify(root)
print('Artifact-only verification:',result['status'],'; models:',result['models'])
out=root/'reports/mining'
"""
    for kind in ['Exploration','Modeling']:
        nb=nbformat.v4.new_notebook();nb.metadata={'kernelspec':{'name':'python3','display_name':'Python 3','language':'python'},'language_info':{'name':'python'}}
        nb.cells=[nbformat.v4.new_markdown_cell('# DataCo Mining '+kind+'\n\nRead-only artifact verification. No source CSV, model binary loading or fitting. Full independent reproduction is a separate CLI workflow.'),nbformat.v4.new_code_cell(setup)]
        files=['cohort_summary.csv','class_distribution.csv','delay_summary.csv','pilot_results.csv','train_feature_quality.csv'] if kind=='Exploration' else ['official_validation_metrics.csv','model_comparison.csv','ablation_comparison.csv','incremental_feature_value.csv']
        nb.cells.append(nbformat.v4.new_code_cell('for filename in '+repr(files)+':\n    print(filename);display(pd.read_csv(out/filename))'))
        images=['target_classes','delay_days','signed_delay','train_numeric_features'] if kind=='Exploration' else ['validation_threshold_lr_full','final_cm_lr_full','validation_threshold_rf_full','final_cm_rf_full','final_roc','final_ablation','final_error_groups','train_same_day_hour_pattern']
        nb.cells.append(nbformat.v4.new_code_cell('for name in '+repr(images)+":\n    display(Image(filename=str(out/'figures'/f'{name}.png')))"))
        if kind=='Modeling':nb.cells.append(nbformat.v4.new_code_cell("display(Markdown((out/'Chapter6_Evidence.md').read_text(encoding='utf-8')))"))
        nbformat.write(nb,root/f'notebooks/DataCo_Mining_{kind}.ipynb')

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=ROOT);p.add_argument('--no-notebooks',action='store_true');a=p.parse_args()
    generate(a.root,not a.no_notebooks);print('Generated six sections, seven tables and ten selected figure references from unchanged results.')

if __name__=='__main__':main()
