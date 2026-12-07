// Author only the requested Staging Validation cells with Artifact Tool.
// The Python wrapper preserves all unrelated original XLSX package parts.
import fs from 'node:fs/promises';
import { FileBlob, SpreadsheetFile } from '@oai/artifact-tool';

const [input, payloadPath, output, previewDir] = process.argv.slice(2);
const payload = JSON.parse(await fs.readFile(payloadPath, 'utf8'));
const workbook = await SpreadsheetFile.importXlsx(await FileBlob.load(input));
const sheet = workbook.worksheets.getItem('Staging Validation');
await fs.mkdir(previewDir, { recursive: true });
const before = await workbook.render({sheetName:'Staging Validation', range:process.env.CHAU_PREVIEW_RANGE || 'A4:H11', scale:1, format:'png'});
await fs.writeFile(`${previewDir}/${process.env.CHAU_PREVIEW_NAME || 'before'}.png`, new Uint8Array(await before.arrayBuffer()));
if (process.env.CHAU_PREVIEW_ONLY === '1') process.exit(0);
for (const [cell, value] of Object.entries(payload.cells)) sheet.getRange(cell).values = [[value]];
for (let row=35;row<=payload.lastRow;row++) {
  sheet.getRange(`A${row}:H${row}`).format.font = {name:'Aptos',size:10};
  sheet.getRange(`A${row}:H${row}`).format.wrapText = true;
  sheet.getRange(`A${row}:H${row}`).format.verticalAlignment = 'center';
}
const file = await SpreadsheetFile.exportXlsx(workbook);
await file.save(output);
console.log('Authored reconciliation cells. Original workbook preservation is checked by the Python wrapper.');
