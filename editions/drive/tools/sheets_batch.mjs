// Build a spreadsheets.batchUpdate body for a NEW spreadsheet with a single
// blank sheet (ID 0). Do not apply it to an existing team workspace.
import {execFileSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';

const builder = fileURLToPath(new URL('./build_mvp.mjs',import.meta.url));
const spec = JSON.parse(execFileSync(process.execPath,[builder,'--sheets',process.argv[2] || 'zh-TW']));
const structure = [], content = [];
const sizes = {Home:spec.Home.data.length, Team:32, Rules:spec.Rules.data.length, Requests:100, Jobs:300,
  Settings:Math.max(spec.Settings.data.length, 100), Fixes:200, View:300};
const rgb = hex => Object.fromEntries(['red','green','blue'].map((name,i) =>
  [name,parseInt(hex.slice(i*2,i*2+2),16)/255]));

for (const [index, title] of Object.keys(sizes).entries()) {
  const sheetId = index ? 800+index : 0;
  const {data, widths} = spec[title];
  const n = sizes[title], w = widths.length;
  const gridProperties = {hideGridlines:true, frozenRowCount:1, frozenColumnCount:[3,4].includes(index)?2:0};
  if (!index) {
    structure.push({updateSheetProperties:{properties:{sheetId,title,gridProperties},
      fields:'title,gridProperties.hideGridlines,gridProperties.frozenRowCount'}});
  } else {
    structure.push({addSheet:{properties:{sheetId,title,gridProperties:{
      ...gridProperties,rowCount:n,columnCount:w}}}});
  }
  function size(dimension,startIndex,endIndex,pixelSize) {
    content.push({updateDimensionProperties:{range:{sheetId,dimension,startIndex,endIndex},
      properties:{pixelSize},fields:'pixelSize'}});
  }
  widths.forEach((width,i)=>size('COLUMNS',i,i+1,Math.round(width*7.5)));
  size('ROWS',0,1,index?42:54);
  size('ROWS',1,n,[62,180,185,88,88,65,65,40][index]);
  if (!index) size('ROWS',4,8,175);
  if (title === 'Rules') size('ROWS',7,8,350);
  if (title === 'Rules' && n > 9) size('ROWS',9,n,350);
  function style(startRowIndex,endRowIndex,startColumnIndex,endColumnIndex,bg,fg,bold=false,fontSize=11) {
    const range = {sheetId,startRowIndex,endRowIndex,startColumnIndex,endColumnIndex};
    const userEnteredFormat = {backgroundColor:rgb(bg),verticalAlignment:'MIDDLE',wrapStrategy:'WRAP',
      textFormat:{fontFamily:'Arial',fontSize,bold,foregroundColor:rgb(fg)}};
    content.push({repeatCell:{range,cell:{userEnteredFormat},fields:'userEnteredFormat'}});
  }
  style(0,n,0,w,'F8FBFC','15374A');
  style(0,1,0,w,'12344B','FFFFFF',true,index?11:15);
  if (!index) {
    for (const r of [1,3,8,10,14]) style(r,r+1,0,w,'DFF3EF','105F58',true);
    style(2,3,1,2,'FFF0BD','174991',true);
    style(4,8,0,1,'E1EEF6','12344B',true);
  } else if (title==='Team') style(1,n,2,4,'DFF3EF','105F58');
  else if (title==='Rules' || title==='Settings') style(1,n,0,1,'E1EEF6','12344B',true);
  else if (title==='Fixes') style(1,n,9,10,'DFF3EF','105F58',true);
  else if (title==='View') {
    style(1,n,0,w,'EEF2F5','5B6B78');
    content.push({addProtectedRange:{protectedRange:{range:{sheetId},warningOnly:true,
      description:'Read-only view. Edit Jobs instead.'}}});
  }
  else style(1,n,index-2,index-1,'DFF3EF','105F58',true);
  // DR-01: warn (owner can still confirm) before anyone types over a formula column.
  if (['Team','Requests','Jobs','Fixes'].includes(title)) {
    (data[1] || []).forEach((value, col) => {
      if (typeof value === 'string' && value.startsWith('=')) {
        content.push({addProtectedRange:{protectedRange:{warningOnly:true,
          range:{sheetId,startRowIndex:1,endRowIndex:n,startColumnIndex:col,endColumnIndex:col+1},
          description:`Formula column ${String.fromCharCode(65+col)}. Do not type, paste, sort or clear here.`}}});
      }
    });
  }
  const rows = data.map(row=>({values:row.map(v=>v==null ? {} : {
    userEnteredValue:v.startsWith('=')?{formulaValue:v}:{stringValue:v}
  })}));
  content.push({updateCells:{start:{sheetId,rowIndex:0,columnIndex:0},rows,fields:'userEnteredValue'}});
}
process.stdout.write(JSON.stringify({requests:[...structure,...content]}));
