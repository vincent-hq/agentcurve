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
const registered = 'AND(@D<>"",COUNTIF(Team!$A:$A,@D)=1,OR(COUNTIFS(Team!$A:$A,@D,Team!$C:$C,"Manual")=1,COUNTIFS(Team!$A:$A,@D,Team!$C:$C,"Scheduled")=1))';
const prior = 'COUNTIF(^B,@B)=COUNTIFS(^B,@B,^K,"Returned")';
// DR-01: while any stamped row disagrees with its fingerprint (Settings!B11), nothing is released.
export const ROW_CHECK = 'Settings!$B$11';
// A released step: the plan is Valid and its turn has come. While the row check holds,
// pending steps wait but finished ones keep their result.
const released = `AND(${request('J')}="Valid",OR(${request('F')}="Parallel",${prior}))`;
const complete = 'AND(@F=@A,@J="Submitted",COUNTA(@G:@I)=3)';
const blocked = 'AND(@F=@A,@J="Blocked",@I<>"")';
// Stamps (DR-01): the lead copies each Fingerprint into Stamp before Sent. The
// fingerprint is the row ID plus every identifying field in full, each prefixed by
// its length, compared with EXACT. Additions are normal work: text appended after a
// stamped field still matches, because once a row is stamped its Fingerprint reads
// each appendable field only up to the stamped length. Any sort, partial sort or
// deletion that moves an ID or content apart from its stamp is detected, and so is
// an edit to the stamped text itself. In any permutation of distinct rows at least
// one row no longer starts with its own stamped text.
const field = x => `LEN(${x})&":"&${x}`;
// Length of the stamped field whose length prefix starts at position p of the stamp.
const stampedLength = p => `VALUE(MID(@M,${p},FIND(":",@M,${p})-(${p})))`;
const after = p => `(FIND(":",@M,${p})+1+${stampedLength(p)}+1)`;
const cut = (x, p) => `${stampedLength(p)}&":"&LEFT(${x},${stampedLength(p)})`;
// Rebuild the fingerprint from the stamped lengths; any parse failure falls back to
// the full fingerprint, which then fails EXACT like any other mismatch.
const stamped = (full, kept) => `IF(@M="",${full},IFERROR(${kept},${full}))`;
const jobsStamped = 'COUNTIFS(Jobs!$B:$B,@A,Jobs!$M:$M,"<>")=COUNTIF(Jobs!$B:$B,@A)';
const plan = `AND(@G="Sent",COUNTA(@C:@E)=3,IFERROR(VALUE(@L),0)>0,COUNTIF(Jobs!$B:$B,@A)=IFERROR(VALUE(@L),0),@M<>"",EXACT(@M,@N),${jobsStamped})`;

export const requests = {
  A: 'IF(@C="","","R"&TEXT(@row-1,"000"))',
  J: `IF(@G="","",IF(${plan},"Valid","Invalid"))`,
  K: `IF(@J<>"Valid","",IF(${count('Invalid')}>0,"Invalid",IF(OR(${count('Ready')}>0,AND(${ROW_CHECK}>0,${count('Waiting')}>0,OR(@F="Parallel",${count('Blocked')}=0))),"Active",IF(${count('Blocked')}>0,"Blocked",IF(${count('Returned')}=VALUE(@L),"Returned","Invalid")))))`,
  B: 'IF(@G="",IF(COUNTA(@C:@I,@L)=0,"Empty","Draft"),IF(@J<>"Valid","Invalid",IF(@I="",@K,IF(AND(@H=@A,@I<>""),IF(@K="Returned","Done",IF(@K="Blocked","Stopped","Invalid")),"Invalid"))))',
  N: (() => {
    const p1 = '(LEN(@A)+2)', p2 = after(p1), p3 = after(p2);
    const full = `@A&"|"&${field('@C')}&"|"&${field('@D')}&"|"&${field('@E')}&"|"&@F&"|"&@L`;
    const kept = `@A&"|"&${cut('@C', p1)}&"|"&${cut('@D', p2)}&"|"&${cut('@E', p3)}&"|"&@F&"|"&@L`;
    return `IF(@C="","",${stamped(full, kept)})`;
  })()
};

// Corrections (AC-01): a wrong delivery stays in Jobs F:J. The same member appends
// a Fixes row with the job ID and attempt 2, then 3. Returned and Blocked are final.
const fixes = 'COUNTIF(Fixes!$A:$A,@A)';
const hasFix = n => `COUNTIF(Fixes!$K:$K,@A&"#${n}")`;
const fixAt = n => `IFERROR(INDEX(Fixes!$J:$J,MATCH(@A&"#${n}",Fixes!$K:$K,0)),"Invalid")`;
// Status is written last, so a row without one is still being filled in, not wrong.
const original = `IF(@J="","Pending",IF(${complete},"Returned",IF(${blocked},"Blocked","Invalid")))`;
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
  // The worker ID must match exactly; only the assignment accepts additions.
  N: (() => {
    const head = `@A&"|"&${field('@D')}&"|"`;
    return `IF(@B="","",${stamped(`${head}&${field('@E')}`, `${head}&${cut('@E', `(LEN(${head})+1)`)}`)})`;
  })(),
  C: `IF(@B="",IF(COUNTA(@D:@J)=0,"","Invalid"),IF(@K="Invalid","Invalid",IF(${released},IF(@K="Pending",IF(${ROW_CHECK}=0,"Ready","Waiting"),@K),IF(@K="Pending","Waiting","Invalid"))))`
};
