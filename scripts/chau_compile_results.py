"""Compile verified existing results into an English evidence pack, not report prose."""
from __future__ import annotations
import csv
import hashlib
import json
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
from openpyxl import load_workbook
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'docs/DataCo_Report_Results_Pack.md'
V=ROOT/'reports/validation'
MONEY=['Sales','Order Item Discount','Order Item Total','Order Profit Per Order']


def main():
    b=json.loads((V/'baseline.json').read_text())
    clean=ROOT/'data/processed/DataCoSupplyChainDataset_clean.csv'
    assert hashlib.sha256(clean.read_bytes()).hexdigest()==b['csv_sha256']
    w=load_workbook(ROOT/'reports/DataCo_Preparation_Summary.xlsx',read_only=True,data_only=True)
    def sheet(name):return list(w[name].values)[1:]
    def read(name):
        with (V/name).open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))
    def pct(n,d):return f'{Decimal(str(n))/Decimal(str(d))*100:.2f}%' if Decimal(str(d)) else 'undefined'
    def fmt(v):
        if v is None:return 'Not available'
        if isinstance(v,datetime):return v.isoformat(sep=' ')
        return str(v).replace('|',' / ').replace('\n',' ')
    lines=[]
    def add(s=''):lines.extend([s,''])
    def table(headers,rows):
        lines.append('| '+' | '.join(map(fmt,headers))+' |')
        lines.append('| '+' | '.join('---' for _ in headers)+' |')
        for row in rows:lines.append('| '+' | '.join(map(fmt,row))+' |')
        lines.append('')
    add('# DataCo Report Results Pack')
    add('Purpose: detailed verified results, calculation rules, source locations and missing evidence for Chau to write the report. This is an evidence inventory and table collection, not a drafted report chapter.')
    add('Compiled UTC: '+datetime.now(timezone.utc).isoformat())
    add('## 1. How to use the results')
    table(['Evidence label','Meaning','Safe use'],[
        ['CSV VERIFIED','Computed from the agreed clean CSV and checked against saved controls','Use as source-data analysis or independent baseline; do not call it an SSAS/MDX/Power BI result'],
        ['PREPARATION RECORDED','Existing preparation notebook/workbook outputs','Use with the named notebook cell/sheet; historical notebook output is not a fresh full notebook run'],
        ['SQL RECORDED','Nguyen\'s saved validation document and genuine screenshots','Use as recorded SSIS/SQL execution evidence; current review did not rerun ETL or query DataCoDW'],
        ['DERIVED','Calculated from the displayed verified counts or sums','State numerator/denominator and display rounding'],
        ['PENDING','No actual result or required evidence is available','Keep out of results/conclusions until executed; specifications and guides are not experimental results']])
    add('English source names and geographic labels are retained exactly as recorded. Money uses source units: no currency has been established. Exact money is shown with nine decimal places; round only in presentation. Percentages below are display-rounded to two decimal places, except missing-cell percentages where four places help reveal small nonzero counts.')
    add('## 2. Report section readiness and ownership')
    table(['Section','Available material','Evidence status','Remaining dependency'],[
        ['1.3 Dataset Description','Scale, dates, grain, dictionary coverage, file scope','CSV VERIFIED / PREPARATION RECORDED','Confirm actual download location; source publication URL alone does not prove download provenance'],
        ['1.4 Data Quality Assessment','Missingness, duplicate keys, consistency, IQR flags, formula differences','PREPARATION RECORDED; current selected-field checks reverified','No new full preparation notebook run in this compilation'],
        ['1.5 Data Cleaning and Validation','Transformation counts, before/after invariants, exact money controls','PREPARATION RECORDED / CSV VERIFIED','Explain retained discrepancies; do not claim all source formulas agree'],
        ['Chapter 2 (Nguyen)','Implemented 8 dimensions, 2 facts, mapping and review','Source reviewed; saved SQL counts corroborate','Cube-specific settings remain pending'],
        ['3.5 (Nguyen)','Exact CSV versus recorded SQL tables and saved screenshots','SQL RECORDED','Fresh filtered/per-mode/integrity SQL checks and paired rerun logs'],
        ['5.1','Q01-Q10 specification, calculation rules and intended tool connections','Specification only','Actual cube metadata and client connection evidence'],
        ['5.2.1-5.2.5 (Nguyen)','Agreed questions and money baseline','No saved Q01-Q05 business-result tables across tools','Nguyen\'s Cube Browser/MDX; Chau\'s native Excel and Power BI'],
        ['5.2.6-5.2.10 (Chau)','Detailed CSV mode, geographic, monthly and cancellation controls below','CSV VERIFIED only','Actual Cube Browser/MDX/native Excel/Power BI matching results'],
        ['5.3','Three-page dashboard mapping','Design only','Actual PBIX, screenshots and interaction tests'],
        ['5.4','Source observations and qualified interpretation limits','Partial CSV observations','Completed cross-tool Q01-Q10 analysis'],
        ['6.5-6.6','Feature/split/metric contract','Preparation only; no model metrics','Shared mining cohort/split, Logistic Regression, Random Forest predictions'],
        ['Chapter 7','Observed limitations and current technical completion','Partial','Final system and experimental outcomes']])
    add('## 3. Section 1.3: dataset facts')
    overview={r[0]:r[1] for r in sheet('Dataset_Overview')}
    table(['Metric','Result','Evidence'],[
        ['Dataset','DataCo SMART SUPPLY CHAIN FOR BIG DATA ANALYSIS','Existing preparation report / planning document'],
        ['Main raw CSV','data/raw/DataCoSupplyChainDataset.csv','Local source file'],
        ['Dictionary','data/raw/DescriptionDataCoSupplyChain.csv','52 documented fields'],
        ['Clean CSV','data/processed/DataCoSupplyChainDataset_clean.csv','All 53 source columns retained'],
        ['Rows',overview['Rows'],'Dataset_Overview / current checks'],
        ['Columns',overview['Columns'],'Dataset_Overview'],
        ['Observation grain','One row per Order Item Id','180519 unique item IDs'],
        ['Distinct orders',overview['Distinct Order Id'],'Order Id may repeat across lines'],
        ['Distinct customers',overview['Distinct Customer Id'],'Customer Id'],
        ['Distinct products',overview['Distinct Product Card Id'],'Product Card Id'],
        ['Categories',51,'Recorded DimProduct coverage'],['Departments',11,'Recorded DimProduct coverage'],
        ['Markets',5,'Recorded destination coverage'],['Regions',23,'Recorded destination coverage'],
        ['Distinct country names',164,'Recorded destination coverage'],
        ['Market/Region/Country path nodes',len(read('Q08_countries_csv.csv')),'Q08 country control file; 167 nodes are not 167 distinct country names'],
        ['Shipping modes',4,'Current CSV and recorded dimension output'],
        ['Order timestamps',f"{fmt(overview['Order date min'])} to {fmt(overview['Order date max'])}",'Dataset_Overview'],
        ['Shipping timestamps',f"{fmt(overview['Shipping date min'])} to {fmt(overview['Shipping date max'])}",'Dataset_Overview'],
        ['Calendar coverage','2015-01-01 to 2018-02-06; 1133 continuous dates','DimDate recorded output'],
        ['Dictionary coverage','52/53 columns; Order Zipcode not described','Dataset_Overview / DW_Column_Assessment'],
        ['Agreed data version','d0c66bc','Git blob identity verified'],
        ['Clean SHA-256',b['csv_sha256'],'baseline.json'],['Clean Git blob',b['csv_git_blob'],'baseline.json']])
    add('Publication URL recorded by the project: https://data.mendeley.com/datasets/8gx2fvg2k6/5. This compilation did not browse or independently verify that website. Confirm the group\'s actual download source when citing provenance. Access logs are supplementary and excluded from the analytical pipeline: no reliable shared Order Id/Customer Id key has been established. January 2018 is the only observed order month of 2018.')
    add('## 4. Section 1.4: data quality results')
    add('### 4.1 Missing values and duplicate records')
    table(['Column','Missing cells','Missing percentage','Treatment'],[
        [r[0],r[1],f'{Decimal(r[1])/Decimal(180519)*100:.4f}%',
         {'Product Description':'Retain clean-source column; exclude from analytical DW',
          'Order Zipcode':'Retain source missingness; not required by implemented DW',
          'Customer Lname':'No imputation; excluded from analytical DW',
          'Customer Zipcode':'Read lexical source as text; no imputation'}[r[0]]] for r in sheet('Missing_Values')])
    table(['Check','Observed count','Meaning'],[[r[0],r[1],r[2]] for r in sheet('Duplicates')])
    add('Total missing cells: 336209 before and after cleaning. Repeated Order Id rows are expected at item grain; removing them would discard valid order items. Product Description has no observed values, so an IQR count of zero for that column is not evidence of usable data.')
    add('### 4.2 Consistency and equivalent columns')
    cons=sheet('Consistency_Checks')
    for category in ['Order','Customer','Product','Shipping / delivery','Equivalent columns','Cancellation labels']:
        add('Evidence group: '+category)
        rows=[r for r in cons if r[0]==category]
        table(['Entity/key or pair A','Attribute/check or pair B','Count','Count meaning'],[
            [r[1] or 'Not applicable',r[2],r[3],
             'Distinct orders, not a failure count' if category=='Cancellation labels' else
             'Mismatching rows' if category=='Equivalent columns' else
             'Failing rows' if category=='Shipping / delivery' else 'Entities with conflicting attributes'] for r in rows])
    add('The date checks compare real shipping days with calendar-date difference, not elapsed hours divided by 24. Shipping canceled is not equivalent to on-time delivery. Order Status=CANCELED (1367 orders) differs from Delivery Status=Shipping canceled (2855 orders); 1488 shipping-canceled orders have another Order Status.')
    add('### 4.3 Source formula comparisons')
    table(['Comparison','Comparable rows','Mismatch rows after rounding to 2 decimals','Maximum absolute difference','Decision'],sheet('Formula_Checks'))
    add('Keep recorded source values. The 4613 net-sales differences must not be silently corrected by replacing Order Item Total with Sales minus Discount. Profit uses Order Profit Per Order; do not also add the equivalent Benefit per order column.')
    add('### 4.4 IQR flags')
    add('Recorded numeric results only. The source workbook\'s interpretation strings contain damaged text, so they are not copied. IQR flags identify values to review, not proven errors. Identifier and binary columns are not interpretable as ordinary numeric outliers. Flags across columns overlap and must not be summed as unique records.')
    table(['Column','Q1','Q3','IQR','Lower bound','Upper bound','Flagged rows','Flagged percentage'],[r[:8] for r in sheet('Outliers')])
    add('### 4.5 Domain/range checks')
    table(['Rule','Violation count'],sheet('Domain_Checks'))
    add('These checks found zero violations for the listed rules only. They do not establish that every source attribute is semantically correct. Product Status is constant 0. Latitude/Longitude analytical meaning remains unconfirmed. There are 33784 negative-profit item rows; they are retained as valid recorded values, not automatically treated as errors.')
    add('## 5. Section 1.5: cleaning actions and validation')
    changed=[]
    for row in sheet('Standardization_Log'):
        if row[2]:
            changed.append([row[0],row[1],row[2],
                'Values trimmed' if row[1].startswith('Cast') else
                'Nonmissing timestamps parsed, not business values corrected' if row[0].endswith('(DateOrders)') else
                'Nonmissing lexical codes read as text, not a count of corrected errors'])
    table(['Column','Transformation','Affected/nonmissing values','Interpretation'],changed)
    add('Total leading/trailing-whitespace cells trimmed: 24251. This is a cell count, not 24251 distinct rows. No missing value imputation, row deletion, column deletion, measure rounding or measure recomputation was introduced. Personal source examples from Standardization_Log are deliberately omitted.')
    before=sheet('Before_After')
    table(['Invariant','Raw','Clean'],[r[:3] for r in before if r[3]=='Before / after'])
    table(['Phase 5 validation','Passed','Saved detail'],[[r[0],'PASS' if r[1] else 'FAIL',r[2]] for r in before if r[3]=='Validation'])
    add('Recorded Phase 5 result: 16/16 PASS. The preparation notebook also records 7 export checks and 5 report-file checks; these are checks of saved artifacts, not additional independent business findings. No full preparation-notebook execution was performed for this compilation.')
    # Recheck raw/clean monetary preservation without reading personal columns.
    raw=pd.read_csv(ROOT/'data/raw/DataCoSupplyChainDataset.csv',encoding='cp1252',usecols=MONEY+['Order Item Quantity'],dtype=str)
    current=pd.read_csv(clean,encoding='utf-8-sig',usecols=MONEY+['Order Item Quantity','Order Id'],dtype=str)
    preservation=[]
    for c in MONEY:
        a=sum(map(Decimal,raw[c]),Decimal(0));z=sum(map(Decimal,current[c]),Decimal(0))
        assert a==z
        preservation.append([c,format(a,'.9f'),format(z,'.9f'),format(z-a,'.9f')])
    a=sum(map(int,raw['Order Item Quantity']));z=sum(map(int,current['Order Item Quantity']));assert a==z
    preservation.append(['Order Item Quantity',a,z,z-a])
    table(['Measure','Raw sum','Clean sum','Clean minus raw'],preservation)
    grouped=current.groupby('Order Id')['Order Profit Per Order'].agg(['size','nunique'])
    multi=grouped['size'].gt(1)
    table(['Order-grain check recomputed for this pack','Result'],[
        ['Orders with multiple item rows',int(multi.sum())],
        ['Multi-item orders with different recorded line profits',int((multi & grouped['nunique'].gt(1)).sum())],
        ['Single-item orders',int((~multi).sum())]])
    add('The varying line profits support the chosen recorded item-profit aggregation. They do not justify summing the redundant profit alias or establish external accounting semantics.')
    add('## 6. Chapter 2 and section 3.5: implemented warehouse results')
    table(['Object','Recorded rows','Grain / role'],[
        ['StgDataCo',180519,'32 selected source columns'],
        *[[name,count,{'DimDate':'Continuous calendar; Order Date and Shipping Date roles',
            'DimCustomer':'Unique CustomerId','DimProduct':'Unique ProductId; item fact only',
            'DimDestination':'Unique Market/Region/Country/State/City tuple'}.get(name,'Unique descriptive business value')]
           for name,count in b['dimensions'].items()],
        ['FactOrderItem',180519,'One row per Order Item Id'],['FactOrderDelivery',65752,'One row per Order Id']])
    table(['Implemented rule','Evidence / value'],[
        ['Money columns','DECIMAL(19,9) in staging and item fact; SSIS numeric metadata precision 19 / scale 9'],
        ['Staging timestamps','DATETIME2(0)'],['Text','UTF-8 CSV; Unicode conversion; NVARCHAR(100) destination text'],
        ['Mandatory staging IDs','Order Item Id, Order Id, Customer Id, Product Card Id'],
        ['Fact relationships','17 non-null FK roles declared; Product joins item fact only'],
        ['Date generation','Continuous minimum-to-maximum from both order and shipping timestamps'],
        ['Execution sequence','Master_ETL -> staging -> dimensions -> facts; item fact precedes delivery fact'],
        ['Staging rerun','TRUNCATE and reload'],['Dimension/fact rerun','Insert unseen keys; no source updates, deletions or slowly changing dimensions'],
        ['Error handling','Conversion/truncation fails component; no separate rejected-row file or custom ETL audit trail']])
    add('### 6.1 Exact financial control table')
    financial_labels=['Item rows','Distinct item IDs','Distinct order IDs','Gross Sales','Discount','Sales Value','Profit']
    table(['Metric','Full CSV','Main sales CSV','Recorded SQL full staging/item fact'],[
        [label,format(Decimal(str(a)),'.9f') if i>=3 else a,
         format(Decimal(str(c)),'.9f') if i>=3 else c,
         (format(Decimal(str(a)),'.9f') if i>=3 else a)]
        for i,(label,a,c) in enumerate(zip(financial_labels,b['financial_full'],b['financial_main_sales']))])
    table(['Quantity scope','CSV','Recorded SQL'],[
        ['Full',b['quantity_full'],b['quantity_full']],['Main sales',b['quantity_main_sales'],'PENDING']])
    add('Full SQL aggregates above are corroborated by saved staging/fact evidence and independently agree with CSV (zero difference). Main-sales SQL financial/count results have not been captured and remain PENDING. Main sales excludes Delivery Status=Shipping canceled.')
    add('### 6.2 Order-level control table')
    total=b['shipping']['Total']
    table(['Metric','CSV','Recorded SQL','Comparison'],[
        ['Total orders',total[0],total[0],'Exact counts match'],['Shipping-canceled orders',total[1],total[1],'Exact counts match'],
        ['Eligible orders',total[2],total[2],'Exact counts match'],['Late orders',total[3],total[3],'Exact counts match'],
        ['Actual shipping day sum',total[7],total[7],'Exact sums match'],['Scheduled shipping day sum',total[8],total[8],'Exact sums match'],
        ['Eligible actual shipping day sum',total[6],total[6],'Exact sums match'],
        ['Late rate',pct(total[3],total[2]),'57.31%','Recorded SQL is display-rounded; compare 36048/62897 first'],
        ['Average eligible actual days',f'{Decimal(str(total[5])):.4f}','No directly captured SQL average','Derivable from observed 220235/62897; do not label it a directly observed SQL value'],
        ['Shipping cancellation rate',pct(total[1],total[0]),'Not directly captured as a SQL rate','Derived from verified counts 2855/65752']])
    add('### 6.3 Ratios and scope rules for writing')
    table(['Measure','Definition','Derived main-sales/all-order value'],[
        ['Sales Value','SUM(Order Item Total); main sales excludes shipping cancellations',b['financial_main_sales'][5]],
        ['Profit','SUM(Order Profit Per Order); identical main-sales filter',b['financial_main_sales'][6]],
        ['AOV','Sales Value / DISTINCTCOUNT(Order Id) in identical main-sales context',f"{Decimal(b['financial_main_sales'][5])/Decimal(b['financial_main_sales'][2]):.4f}"],
        ['Profit Margin','SUM(Profit) / SUM(Sales Value) in identical main-sales context',pct(b['financial_main_sales'][6],b['financial_main_sales'][5])],
        ['Late Rate','Eligible late orders / eligible orders',pct(total[3],total[2])],
        ['Average Actual Shipping Days','Eligible actual shipping days / eligible orders',f'{Decimal(str(total[5])):.4f}'],
        ['Cancellation Rate','Shipping-canceled orders / all orders',pct(total[1],total[0])]])
    add('Rates and averages at totals must use summed numerators and denominators. Do not average subgroup percentages or AOVs. Return blank/undefined for zero denominator. Default time context is Order Date. Do not directly join the two facts to sum measures. Product filters do not define a delivery-fact relationship.')
    add('### 6.4 Evidence boundaries and review findings')
    table(['Finding','Observed fact','Status / owner'],[
        ['Mapping/code late-flag guard','Mapping specifies eligible AND risk=1; delivery SQL/package tests risk alone. Current CSV has zero canceled+risk=1 conflicts','Nguyen review; no current-snapshot aggregate discrepancy'],
        ['Order-conflict preflight','Source SELECT DISTINCT does not resolve conflicting order tuples; independent current CSV checks pass','Proposed robustness improvement for Nguyen; no source modification made'],
        ['Rerun evidence','Validation document states rerun succeeded; one master-success screenshot exists','No independently timestamped paired before/after run logs'],
        ['Live integrity checks','DDL declares keys/constraints','Deployed types, FK orphans and constraint trust remain unverified live'],
        ['Recorded SQL reconciliation','34 same-scope observations match; 7 filtered comparisons lack output','Not a fresh SQL execution; additional mode/runtime checks also pending'],
        ['Verification counts','70 CSV/control checks and 21 final preservation/boundary checks pass; six notebook code cells execute','Development/validation evidence, not model-performance metrics']])
    add('## 7. Sections 5.2.6 and 5.2.7: shipping-mode results (CSV only)')
    modes=read('shipping_baseline.csv')
    table(['Shipping Mode','Total orders','Canceled','Eligible','Late','Eligible day sum','Late Rate','Average eligible days'],[
        [r['Shipping Mode'],r['Total Orders'],r['Canceled Orders'],r['Eligible Orders'],r['Late Orders'],r['Eligible Actual Shipping Days'],
         pct(r['Late Orders'],r['Eligible Orders']),f"{Decimal(r['Average Actual Shipping Days']):.4f}"] for r in modes])
    add('Observation limits: First Class has 9602 late out of 9602 eligible orders in this historical dataset. Standard Class has the largest total order count. These comparisons are descriptive; they do not demonstrate that choosing a mode causes a delay. Same Day has scheduled day value 0 in the source control; average actual days is 1648/3407. Per-mode SQL and all cube/client results remain PENDING.')
    add('## 8. Section 5.2.8: geographical late delivery (CSV only)')
    regions=read('Q08_regions_csv.csv');countries=read('Q08_countries_csv.csv')
    qualifying=[r for r in countries if int(r['Eligible Orders'])>=100]
    ordered=sorted(qualifying,key=lambda r:(-Decimal(r['Late Delivery Rate']),r['Market'],r['Order Region'],r['Order Country']))
    add(f'Country scope: {len(countries)} Market/Region/Country path nodes; {len(qualifying)} nodes meet the >=100 eligible-order requirement and {len(countries)-len(qualifying)} do not. Distinct country names are not the same as hierarchy nodes. The table below orders equal rates alphabetically for display only; no approved ranking tie-break rule is inferred.')
    table(['Market','Region','Country','Eligible','Late','Late Rate'],[
        [r['Market'],r['Order Region'],r['Order Country'],r['Eligible Orders'],r['Late Orders'],pct(r['Late Orders'],r['Eligible Orders'])] for r in ordered[:10]])
    add('Complete regional table; no country >=100 threshold is applied to these region totals:')
    table(['Market','Region','Total','Eligible','Late','Late Rate'],[
        [r['Market'],r['Order Region'],r['Total Orders'],r['Eligible Orders'],r['Late Orders'],pct(r['Late Orders'],r['Eligible Orders'])] for r in regions])
    add('The complete 167-node country table is `reports/validation/Q08_countries_csv.csv`. Preserve Market/Region/Country context; do not silently collapse the repeated country label Estados Unidos across regions. Apply eligibility threshold after the same external filters used for rate calculation. Rates from small samples are unstable; no causal geographic explanation has been established.')
    add('## 9. Section 5.2.9: monthly late delivery (CSV only)')
    months=read('Q09_monthly_csv.csv')
    table(['Order Year-Month','Total','Canceled','Eligible','Late','Late Rate','Average eligible days'],[
        [r['Order Year-Month'],r['Total Orders'],r['Canceled Orders'],r['Eligible Orders'],r['Late Orders'],pct(r['Late Orders'],r['Eligible Orders']),f"{Decimal(r['Average Actual Shipping Days']):.4f}"] for r in months])
    assert sum(int(r['Total Orders']) for r in months)==total[0]
    assert sum(int(r['Eligible Orders']) for r in months)==total[2]
    assert sum(int(r['Late Orders']) for r in months)==total[3]
    add('All 37 month rows reconcile to the overall order/eligible/late totals. Months use Order Date, sorted by YYYY-MM. January 2018 is partial-year coverage, not a full 2018 total. No correlation coefficient, significance test or causal claim was computed.')
    add('## 10. Section 5.2.10: cancellation by transaction type and market (CSV only)')
    cancel=read('Q10_cancellations_csv.csv')
    table(['Transaction type','Market','Total orders','Canceled orders','Cancellation Rate'],[
        [r['Type'],r['Market'],r['Total Orders'],r['Canceled Orders'],pct(r['Canceled Orders'],r['Total Orders'])] for r in cancel])
    for keys,title in [(['Type'],'Transaction-type totals'),(['Market'],'Market totals')]:
        agg={}
        for r in cancel:
            k=r[keys[0]];a=agg.setdefault(k,[0,0]);a[0]+=int(r['Total Orders']);a[1]+=int(r['Canceled Orders'])
        add(title)
        table([keys[0],'Total orders','Canceled orders','Cancellation Rate'],[[k,a[0],a[1],pct(a[1],a[0])] for k,a in sorted(agg.items())])
    assert sum(int(r['Total Orders']) for r in cancel)==total[0]
    assert sum(int(r['Canceled Orders']) for r in cancel)==total[1]
    add('Grand total: 2855/65752 = '+pct(total[1],total[0])+'. All 20 Type x Market combinations reconcile. Use Delivery Status=Shipping canceled, not Order Status=CANCELED. Group percentages are recalculated from counts. Associations do not prove that a transaction type causes cancellations.')
    add('## 11. Q01-Q05 and mining: results not yet available')
    table(['Item','Existing material','Missing actual results'],[
        ['Q01','Question, fields, time convention and financial baseline','Monthly/quarterly/yearly sales-profit results across tools'],
        ['Q02','Question and destination mapping','Market/region sales-profit contribution results; approved share denominator'],
        ['Q03','Product identity and Top 10 specification','Actual filtered Top 10 product table across tools; confirmed tie policy'],
        ['Q04','Category attributes and weighted-margin formula','Actual category analysis; approved high/low boundaries'],
        ['Q05','Customer segment, Order Id and AOV formula','Actual per-segment sales/distinct orders/AOV across tools'],
        ['SSAS/MDX','Measure and query contracts','Processed DataCo cube, verified names, executed queries and genuine screenshots'],
        ['Excel/Power BI','Native Pivot field guide and dashboard map','Actual connected PivotTables, PBIX and cross-tool matching results'],
        ['Mining dataset','Proposed 62897 eligible orders; target definition','Agreed feature pipeline, temporal split IDs/hashes, label-availability checks'],
        ['Random Forest','Readiness contract only','Trained model, parameters, confusion matrix, Accuracy, Precision, Recall, F1, ROC-AUC and predictions'],
        ['Model comparison','Comparison acceptance criteria','Actual Logistic Regression and Random Forest results on identical test orders']])
    add('Do not reuse IQR percentages, validation PASS counts or historical class proportions as model accuracy. No predictive model was trained. No operational savings, production-readiness result or causal effect has been measured.')
    add('## 12. Evidence and source index')
    table(['Material','Exact location','Use'],[
        ['Data profile and preparation tables','../reports/DataCo_Preparation_Summary.xlsx','Dataset_Overview; Missing_Values; Duplicates; Outliers; Domain_Checks; Consistency_Checks; Formula_Checks; Standardization_Log; Before_After'],
        ['Preparation workflow','../notebooks/DataCo_Data_Preparation.ipynb','Phases 1-8 and saved outputs'],
        ['Q01-Q10 specification and reconciliation','../reports/DataCo_Analysis_Validation.xlsx','Q01-Q10; Staging Validation'],
        ['Executed independent baseline notebook','../notebooks/DataCo_Analysis_Validation.ipynb','Six code cells and captured outputs'],
        ['Exact CSV and recorded SQL controls','../reports/validation/baseline.json','Hashes, dimensions, counts, full-precision money, comparisons'],
        ['Every same-scope comparison','../reports/validation/csv_sql_reconciliation.csv','Observed CSV/SQL/difference/status/evidence'],
        ['Warehouse mapping','Source_to_Warehouse_Mapping.md','32 source fields, types, keys and measures'],
        ['Warehouse implementation review','DataCo_DW_Review.md','Q01-Q10 traceability, findings and limitations'],
        ['Recorded SQL output','SSIS_Validation_Results.md','Staging/dimension/fact tables; original rerun statement'],
        ['Schema figure','images/DataCo_DW_Schema.png','Figure 2.1 architecture'],
        ['Master success screenshot','images/SSIS_Master_ETL_Success.png','Successful three-task ETL execution evidence'],
        ['Staging screenshot','images/SSIS_Staging_Validation.png','Counts, exact money totals, canceled/late/negative-profit counts'],
        ['Dimensions screenshot','images/SSIS_Dimensions_Validation.png','Dimension counts, date range and destination coverage'],
        ['Facts screenshot','images/SSIS_Facts_Validation.png','Item quantities/money, order flags, day sums, rounded late percentage'],
        ['Pending SQL queries','../sql/10_Chau_Validation_ReadOnly.sql','Read-only script, not yet executed against SQL Server'],
        ['Current task status','Chau_Task_Status.md','DONE versus BLOCKED; excludes assumptions of completed cube/mining'],
        ['Reproduction instructions','Chau_Validation_Run_Guide.md','Interpreters, scripts and evidence boundaries']])
    add('Screenshots are existing repository evidence. No new screenshots or charts are fabricated by this compilation. The notebook/source files preserve exact data; the displayed tables use the stated presentation precision. Do not describe the logical MDX/Pivot/dashboard guides as completed applications.')
    add('## 13. Checks performed for this compilation')
    table(['Check','Result'],[
        ['Clean hash equals previously verified source hash','PASS'],
        ['Four raw monetary sums equal clean monetary sums using Decimal','PASS'],
        ['Raw quantity sum equals clean quantity sum','PASS'],
        ['Monthly order/eligible/late counts reconcile to overall controls','PASS'],
        ['Type x Market total/canceled counts reconcile to overall controls','PASS'],
        ['No source/raw/clean/workbook/SQL/SSIS changes by compiler','Read-only inputs; only this pack is written'],
        ['Live SQL/SSAS/client execution during compilation','Not performed'],
        ['Git add/commit/push during compilation','Not performed']])
    OUT.write_text('\n'.join(lines)+'\n',encoding='utf-8')
    w.close()
    print(json.dumps({'output':str(OUT),'lines':len(lines),'country_nodes':len(countries),
                      'country_nodes_eligible_ge100':len(qualifying),'months':len(months),
                      'cancellation_cells':len(cancel),'raw_clean_money_matches':4,
                      'multi_item_orders':int(multi.sum())},indent=2))


if __name__=='__main__':main()
