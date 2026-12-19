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
// DR-01: while any stamped row disagrees with its fingerprint (Settings!B11), nothing is released.
export const ROW_CHECK = 'Settings!$B$11';
const ready = `AND(${ROW_CHECK}=0,${request('J')}="Valid",OR(${request('F')}="Parallel",${prior}))`;
const complete = 'AND(@F=@A,@J="Submitted",COUNTA(@G:@I)=3)';
const blocked = 'AND(@F=@A,@J="Blocked",@I<>"")';
// Stamps (DR-01): the lead copies each Fingerprint into Stamp before Sent. The
// fingerprint is the row ID plus every identifying field in full, each prefixed by
// its length, compared with EXACT. Any sort, partial sort or deletion that moves an
// ID or content apart from its stamp is detected; only identical content can match.
const field = x => `LEN(${x})&":"&${x}`;
const jobsStamped = 'COUNTIFS(Jobs!$B:$B,@A,Jobs!$M:$M,"<>")=COUNTIF(Jobs!$B:$B,@A)';
const plan = `AND(@G="Sent",COUNTA(@C:@E)=3,OR(@F="Sequence",@F="Parallel"),IFERROR(VALUE(@L),0)>0,COUNTIF(Jobs!$B:$B,@A)=IFERROR(VALUE(@L),0),@M<>"",EXACT(@M,@N),${jobsStamped})`;

export const requests = {
  A: 'IF(@C="","","R"&TEXT(@row-1,"000"))',
  J: `IF(@G="","",IF(${plan},"Valid","Invalid"))`,
  K: `IF(@J<>"Valid","",IF(${count('Invalid')}>0,"Invalid",IF(OR(${count('Ready')}>0,AND(${ROW_CHECK}>0,${count('Waiting')}>0)),"Active",IF(${count('Blocked')}>0,"Blocked",IF(${count('Returned')}=VALUE(@L),"Returned","Invalid")))))`,
  B: 'IF(@G="",IF(COUNTA(@C:@I,@L)=0,"Empty","Draft"),IF(@J<>"Valid","Invalid",IF(COUNTA(@H:@I)=0,@K,IF(AND(@H=@A,@I<>""),IF(@K="Returned","Done",IF(@K="Blocked","Stopped","Invalid")),"Invalid"))))',
  N: `IF(@C="","",@A&"|"&${field('@C')}&"|"&${field('@D')}&"|"&${field('@E')}&"|"&@F&"|"&@L)`
};

// Corrections (AC-01): a wrong delivery stays in Jobs F:J. The same member appends
// a Fixes row with the job ID and attempt 2, then 3. Returned and Blocked are final.
const fixes = 'COUNTIF(Fixes!$A:$A,@A)';
const hasFix = n => `COUNTIF(Fixes!$K:$K,@A&"#${n}")`;
const fixAt = n => `IFERROR(INDEX(Fixes!$J:$J,MATCH(@A&"#${n}",Fixes!$K:$K,0)),"Invalid")`;
const original = `IF(COUNTA(@F:@J)=0,"Pending",IF(${complete},"Returned",IF(${blocked},"Blocked","Invalid")))`;
// A record by the wrong member, without a reason or for an unknown job is a Conflict.
// A Conflict anywhere, or a valid attempt 2 followed by attempt 3, is never overridden.
const conflicts = 'COUNTIFS(Fixes!$A:$A,@A,Fixes!$J:$J,"Conflict")';
const fixed = `IF(OR(COUNTA(@F:@J)=0,${complete},${blocked},${fixes}>2,${conflicts}>0,${hasFix(2)}<>1,AND(${fixes}=2,${hasFix(3)}<>1),AND(${fixes}=2,${fixAt(2)}<>"Invalid")),"Invalid",IF(${fixes}=1,${fixAt(2)},${fixAt(3)}))`;
const job = 'INDEX(Jobs!$D:$D,MATCH(@A,Jobs!$A:$A,0))';

export const fixRows = {
  J: `IF(@A="","",IFERROR(IF(OR(@C="",@C<>${job},TRIM(@D)=""),"Conflict",IF(AND(@E=@A,@I="Submitted",COUNTA(@F:@H)=3),"Returned",IF(AND(@E=@A,@I="Blocked",@H<>""),"Blocked","Invalid"))),"Conflict"))`,
  K: 'IF(@A="","",@A&"#"&@B)'
};

export const jobs = {
  A: 'IF(@B="","",@B&"-"&(1+COUNTIF(^B,@B)))',
  // Independent reply validation prevents a circular reference between steps.
  K: `IF(@B="","",IF(OR(@E="",NOT(${registered}),COUNTIF(Requests!$A:$A,@B)<>1,AND(@M<>"",NOT(EXACT(@M,@N)))),"Invalid",IF(${fixes}=0,${original},${fixed})))`,
  L: `IF(@B="","",IF(${fixes}=0,"Jobs",IFERROR("Fixes row "&MATCH(@A&"#"&(${fixes}+1),Fixes!$K:$K,0),"Conflict")))`,
  N: `IF(@B="","",@A&"|"&${field('@D')}&"|"&${field('@E')})`,
  C: `IF(@B="",IF(COUNTA(@D:@J)=0,"","Invalid"),IF(@K="Invalid","Invalid",IF(${ready},IF(@K="Pending","Ready",@K),IF(@K="Pending","Waiting","Invalid"))))`
};
