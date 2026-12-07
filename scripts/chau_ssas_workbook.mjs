// Author the requested SSAS Validation worksheet; preserve old sheets in the Python merger.
import fs from 'node:fs/promises';
import { FileBlob, SpreadsheetFile, Workbook } from '@oai/artifact-tool';

const [mode,input,payloadPath,output,previewDir]=process.argv.slice(2);
await fs.mkdir(previewDir,{recursive:true});
if(mode==='preview') {
  const existing=await SpreadsheetFile.importXlsx(await FileBlob.load(input));
  const preview=await existing.render({sheetName:'Staging Validation',range:'A4:H11',format:'png',scale:1});
  await fs.writeFile(`${previewDir}/before_ssas.png`,new Uint8Array(await preview.arrayBuffer()));
  console.log('Rendered existing worksheet before modification.');
  process.exit(0);
}
const payload=JSON.parse(await fs.readFile(payloadPath,'utf8'));
const workbook=Workbook.create();
const sheet=workbook.worksheets.add('SSAS Validation');
sheet.showGridLines=false;
sheet.getRange('A1:L1').merge();sheet.getRange('A1').values=[['DATACO | SSAS VALIDATION']];
sheet.getRange('A2:L2').merge();sheet.getRange('A2').values=[[payload.subtitle]];
sheet.getRange('A4:L4').values=[payload.headers];
sheet.getRangeByIndexes(4,0,payload.rows.length,12).values=payload.rows;
sheet.getRange(`A1:L${payload.rows.length+4}`).format.font={name:'Aptos',size:10};
sheet.getRange(`A1:L${payload.rows.length+4}`).format.verticalAlignment='center';
sheet.getRange(`A1:L${payload.rows.length+4}`).format.wrapText=true;
sheet.getRange('A1').format.font={name:'Aptos',size:16,bold:true,color:'#17365D'};
sheet.getRange('A4:L4').format={fill:'#17365D',font:{name:'Aptos',size:10,bold:true,color:'#FFFFFF'},wrapText:true};
const widths=[20,30,35,65,29,29,29,18,60,34,50,75];
for(let i=0;i<12;i++)sheet.getRangeByIndexes(0,i,payload.rows.length+4,1).format.columnWidth=widths[i];
sheet.getRange(`A5:L${payload.rows.length+4}`).format.rowHeight=60;
sheet.getRange('A1:L2').format.rowHeight=30;
sheet.getRange('A4:L4').format.rowHeight=32;
sheet.getRange(`E5:G${payload.rows.length+4}`).setNumberFormat('@');
sheet.freezePanes.freezeRows(4);sheet.freezePanes.freezeColumns(4);
const preview=await workbook.render({sheetName:'SSAS Validation',range:'A4:H12',format:'png',scale:1});
await fs.writeFile(`${previewDir}/ssas_prepared.png`,new Uint8Array(await preview.arrayBuffer()));
const file=await SpreadsheetFile.exportXlsx(workbook);await file.save(output);
console.log(`Authored ${payload.rows.length} independent SSAS test references. No SSAS result supplied.`);
