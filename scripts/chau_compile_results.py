"""Compile current technical controls and evidence index; never write report files."""
import json
from dataco_contract import ROOT, contract


def main():
    b=json.loads((ROOT/'reports/naturalkeys_validation/baseline.json').read_text())
    saved=json.loads((ROOT/'reports/ssas_validation/saved_comparisons.json').read_text())
    lines=['# DataCo Technical Results Pack','','Active architecture: DataCoDW_NaturalKeys, ten physical dimensions and one physical FactOrderItem. SSAS catalog DataCo_SSAS_NaturalKeys / cube DataCo. OrderDelivery is a DSV Named Query, not a second table or a SQL view.','','This index is generated from official source controls and individually identified saved evidence. It is technical reference material; the working report is maintained on Google Docs.','','## Exact source financial controls','','| Measure | Full CSV | Main sales |','| --- | ---: | ---: |']
    lines += [f"| {k} | {v} | {b['financial_main_sales'][k]} |" for k,v in b['financial_full'].items()]
    lines += ['','## Order-level source controls','','| Measure | Expected |','| --- | ---: |']
    lines += [f'| {k} | {v} |' for k,v in b['delivery'].items()]
    lines += ['','## Official analytical specification','','| Question | Measures | CSV result file / group |','| --- | --- | --- |']
    names=['Q01_monthly.csv','Q02_contribution.csv','Q03_top10.csv','Q04_categories.csv','Q05_segments.csv',
           'shipping_baseline.csv','shipping_baseline.csv','Q08_regions.csv','Q09_monthly.csv','Q10_cancellations.csv']
    for q,name in zip(contract()['questions'],names):lines.append(f"| {q['id']} {q['question']} | {q['source_measures']} | reports/naturalkeys_validation/{name} |")
    lines += ['','Q02 uses one analytical-scope denominator for Market and Region, not the parent-market subtotal. Mixed hierarchy levels cannot be added. Q03 has no boundary tie at positions ten and eleven in the current full main-sales scope. Q04 does not require median screening; Q08 ranks Regions with >=100 eligible orders. See analysis/business_questions.json for complete filters and acceptance.','','## SSAS saved-evidence status','','| Group | Status counts |','| --- | --- |']
    lines += [f'| {k} | '+', '.join(f'{status}: {count}' for status,count in vals.items())+' |' for k,vals in saved['groups'].items()]
    lines += ['','Exact visible counts can pass from saved evidence. Rounded monetary/ratio matches remain partial; missing contexts remain unverified. No direct runtime execution is inferred. The full ninety-test context/expectation/evidence matrix is in reports/ssas_validation/saved_comparisons.json and the validation workbook.','','## Preparation evidence','','Data quality, missingness, formula discrepancies and preservation results are retained in reports/DataCo_Preparation_Summary.xlsx, reports/DataCo_Data_Preparation_Report.md and notebooks/DataCo_Data_Preparation.ipynb. Initial warehouse proposals in those preparation materials are historical; official keys and mappings are in docs/Source_to_Warehouse_Mapping.md. Raw and clean datasets retain 53 columns and 180519 item rows.','','## Progress and ownership','','Nguyen owns Chapter 1.1-1.2, Chapters 2-5 and 7, and all warehouse/SSIS/SSAS/MDX/Excel OLAP/Power BI work. Chau owns Chapter 1.3-1.6, both classification algorithms and Chapter 6, plus final report compilation. Excel Q01-Q02 has saved connected results; Q03-Q10 remain unfinished. Power BI is not started.','','Classification with Logistic Regression and Random Forest Classifier is decided. The team-member-reported exploratory metrics are documented in docs/DataCo_Mining_Review.md; official reproducible experiment artifacts are still pending. No training or final metric is inferred by this compiler.','','## Evidence boundaries and reproduction','','Current static models, source controls and saved screenshots are distinguished from live runtime verification. The ninety cases do not all have matching observations. Manual Q02 lacks contribution and Manual Q03 lacks Top 10 restriction. The old DataCoDW staging/two-fact acceptance remains historical and does not validate Natural Keys runtime behavior.','','Use docs/Chau_Validation_Run_Guide.md for portable offline reproduction and docs/Repository_Artifacts.md for artifact classification. Use the Natural Keys SSIS/SSAS run guides for explicit execution on an authenticated operator instance. Final DOCX/PDF belongs to the Google Drive submission outside this repository.']
    path=ROOT/'docs/DataCo_Report_Results_Pack.md'
    path.write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(str(path))


if __name__=='__main__':main()
