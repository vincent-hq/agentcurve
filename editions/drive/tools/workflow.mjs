// One formula per computed column. @D is this row's D. ^D is the prefix
// ending immediately before it. The same expressions drive the Calc tests.
export function column(expr, native, row = 2) {
  const pos = native ? 'rownum' : String(row);
  // Convert row-local ranges before individual cell references.
  const body = expr
    .replace(/@([A-Z]):@([A-Z])/g, (_, a, b) => native
      ? `INDEX(${a}:${a},rownum):INDEX(${b}:${b},rownum)` : a+row+':'+b+row)
    .replace(/\^([A-Z])/g, (_, c) => native
      ? `$${c}$1:INDEX($${c}:$${c},rownum-1)` : `$${c}$1:${c}${row-1}`)
    .replace(/@([A-Z])/g, (_, c) => native ? `INDEX(${c}:${c},rownum)` : c+row)
    .replaceAll('@row', native ? pos : 'ROW()');
  // Use an input column to size the spill, never a column containing itself.
  return native ? `=MAP(SEQUENCE(ROWS(D2:D),1,2),LAMBDA(rownum,${body}))` : '='+body;
}

const request = field => `INDEX(Requests!$${field}:$${field},MATCH(@B,Requests!$A:$A,0))`;
const count = state => `COUNTIFS(Jobs!$B:$B,@A,Jobs!$C:$C,"${state}")`;
const registered = 'AND(@D<>"",@D<>Team!$A$2,COUNTIF(Team!$A:$A,@D)=1,OR(COUNTIFS(Team!$A:$A,@D,Team!$C:$C,"Manual")=1,COUNTIFS(Team!$A:$A,@D,Team!$C:$C,"Scheduled")=1))';
const prior = 'COUNTIF(^B,@B)=COUNTIFS(^B,@B,^K,"Returned")';
const ready = `AND(${request('J')}="Valid",OR(${request('F')}="Parallel",${prior}))`;
const complete = 'AND(@F=@A,@J="Submitted",COUNTA(@G:@I)=3)';
const blocked = 'AND(@F=@A,@J="Blocked",@I<>"")';
const plan = 'AND(@G="Sent",COUNTA(@C:@E)=3,OR(@F="Sequence",@F="Parallel"),IFERROR(VALUE(@L),0)>0,COUNTIF(Jobs!$B:$B,@A)=IFERROR(VALUE(@L),0))';

export const requests = {
  A: 'IF(@C="","","R"&TEXT(@row-1,"000"))',
  J: `IF(@G="","",IF(${plan},"Valid","Invalid"))`,
  K: `IF(@J<>"Valid","",IF(${count('Invalid')}>0,"Invalid",IF(${count('Ready')}>0,"Active",IF(${count('Blocked')}>0,"Blocked",IF(${count('Returned')}=VALUE(@L),"Returned","Invalid")))))`,
  B: 'IF(@G="",IF(COUNTA(@C:@I,@L)=0,"Empty","Draft"),IF(@J<>"Valid","Invalid",IF(COUNTA(@H:@I)=0,@K,IF(AND(@H=@A,@I<>""),IF(@K="Returned","Done",IF(@K="Blocked","Stopped","Invalid")),"Invalid"))))'
};

export const jobs = {
  A: 'IF(@B="","",@B&"-"&(1+COUNTIF(^B,@B)))',
  // Independent reply validation prevents a circular reference between steps.
  K: `IF(@B="","",IF(OR(@E="",NOT(${registered}),COUNTIF(Requests!$A:$A,@B)<>1),"Invalid",IF(COUNTA(@F:@J)=0,"Pending",IF(${complete},"Returned",IF(${blocked},"Blocked","Invalid")))))`,
  C: `IF(@B="",IF(COUNTA(@D:@J)=0,"","Invalid"),IF(@K="Invalid","Invalid",IF(${ready},IF(@K="Pending","Ready",@K),IF(@K="Pending","Waiting","Invalid"))))`
};
