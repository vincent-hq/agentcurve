"""Recalculate synthetic cases on a temporary copy of the generated MVP."""
from pathlib import Path
import json
import shutil
import subprocess
import sys
import tempfile
from openpyxl import load_workbook
from openpyxl.formula.translate import Translator

# LibreOffice exercises SORTBY, not Sheets SORT. Guard the native batch too:
# with a single job, FILTER(State) becomes text instead of a sort-column index.
for locale in ('zh-TW', 'en'):
    batch = json.loads(subprocess.check_output(['node', str(Path(__file__).with_name('sheets_batch.mjs')), locale]))
    updates = [item['updateCells'] for item in batch['requests'] if 'updateCells' in item]
    rows = next(u['rows'] for u in updates if u['rows'][0]['values'][0].get('userEnteredValue', {}).get('stringValue') == 'Job ID'
                and len(u['rows'][0]['values']) == 6)
    fields = [cell.get('userEnteredValue', {}) for cell in rows[1]['values']]
    formula = fields[0]['formulaValue']
    assert not any(fields[1:]) and 'IFERROR' not in formula, 'View must spill from A2 and expose errors'
    assert 'SORT(FILTER(HSTACK(Jobs!A2:B,Jobs!D2:E,Jobs!C2:C,Jobs!L2:L),Jobs!B2:B<>""),5,TRUE)' in formula, 'one-job View'

book = load_workbook(sys.argv[1])
assert book.sheetnames == ['Home', 'Requests', 'Jobs', 'Team', 'Rules', 'Settings', 'Fixes', 'View']
assert book['Home']['B3'].value is None
url = 'https://docs.google.com/spreadsheets/d/example/edit'
book['Home']['B3'] = url
requests, jobs, fixes = book['Requests'], book['Jobs'], book['Fixes']
cases = [
    ('Sequence', '---', 'Active', 'RWW'),
    ('Sequence', '+--', 'Active', 'TRW'),
    ('Sequence', '++-', 'Active', 'TTR'),
    ('Sequence', '+++', 'Returned', 'TTT'),
    ('Sequence', '+', 'Done', 'T'),
    ('Parallel', '--', 'Active', 'RR'),
    ('Parallel', '-+', 'Active', 'RT'),
    ('Parallel', '+++', 'Done', 'TTT'),
    ('Sequence', 'x-', 'Blocked', 'BW'),
    ('Parallel', 'x-', 'Active', 'BR'),
    ('Parallel', 'x+', 'Stopped', 'BT'),
    ('Sequence', '?-', 'Invalid', 'IW'),
    ('Sequence', '-+', 'Invalid', 'RI'),
    ('Sequence', '-', 'Draft', 'W'),
    ('Sequence', '_', 'Invalid', 'I'),
    ('Sequence', '!', 'Invalid', 'I'),
    ('Single', '--', 'Active', 'RW'),
    ('Single', '+-', 'Active', 'TR'),
    ('', '+', 'Done', 'T'),
]
# Grow the scalar calculation fixture just as the native MAP columns spill.
def expand(sheet, row, columns):
    for column in columns:
        source = sheet[column+'2']
        dest = sheet[column+str(row)]
        dest.value = Translator(source.value, origin=source.coordinate).translate_formula(dest.coordinate)


team = book['Team']
team.append(['Review-05', 'Custom reviewer'])
expand(team, 6, 'E')
# Short or differently cased platform names get the same default interval.
for row, (agent, platform) in enumerate([('Alias-06', ' duet '), ('Alias-07', 'Dots'), ('Alias-08', 'grok')], 7):
    team.append([agent, platform])
    expand(team, row, 'E')
for row in range(2,7):
    team.cell(row, 3, 'Manual')
cases += [('Sequence', '+'*5, 'Returned', 'TTTTT')]*8 + [
    ('Sequence', '++++-', 'Active', 'TTTTR'),
    ('Parallel', '------', 'Active', 'RRRRRR'),
    ('Sequence', '+'*12, 'Done', 'T'*12),
    ('Sequence', 'z', 'Invalid', 'I'),
    ('Sequence', 'm', 'Invalid', 'W'),
    # F:I written, status still blank: the member is mid-write, not wrong.
    ('Sequence', 'p-', 'Active', 'RW'),
    ('Sequence', '-p', 'Active', 'RW'),
]
starts = {}
j = 2
for r, (mode, steps, expected, _) in enumerate(cases, 2):
    expand(requests, r, 'ABJKN')
    starts[r] = j
    for col, value in enumerate(['request', 'v1', 'internal', mode], 3):
        requests.cell(r, col, value)
    requests.cell(r, 12, str(len(steps) + int(steps=='m')))
    if expected != 'Draft':
        requests.cell(r, 7, 'Sent')
    if expected in ('Done', 'Stopped'):
        requests.cell(r, 8, f'R{r-1:03}')
        requests.cell(r, 9, 'summary')
    for index, step in enumerate(steps):
        expand(jobs, j, 'ACKLN')
        jobs.cell(j, 2, f'R{r-1:03}')
        jobs.cell(j, 4, 'unknown' if step=='z' else team.cell(3+index%4, 1).value)
        if step != '_':
            jobs.cell(j, 5, 'write')
        if step in '+x?!p':
            jobs.cell(j, 6, 'wrong' if step == '?' else f'R{r-1:03}-{index+1}')
            if step not in 'x!':
                jobs.cell(j, 7, 'output')
                jobs.cell(j, 8, 'source')
            jobs.cell(j, 9, 'missing')
            if step != 'p':
                jobs.cell(j, 10, 'Blocked' if step == 'x' else 'Submitted')
        j += 1
# A lead or opener halfway through closing (H filled, I blank) leaves the request Returned.
assert cases[3][2] == 'Returned'
requests.cell(5, 8, 'R004')
# Shared protocol cases (protocol/cases.json) run after the original fixtures.
shared = json.loads((Path(__file__).parents[1]/'protocol/cases.json').read_text(encoding='utf-8'))
names = {'lead': 'PM-01', 'dots': 'Dots-02', 'muse': 'Muse-03', 'grok': 'Grok-04', 'review': 'Review-05'}
extra = 10  # after the alias members
for member in shared['team']:
    if member['id'] in names:
        team.cell(int(names[member['id']][-1]) + 1, 3, member['pickup'] or None)
    else:
        team.cell(extra, 1, member['id'])
        team.cell(extra, 2, 'Fixture')
        team.cell(extra, 3, member['pickup'] or None)
        extra += 1
defaults = shared['defaults']
protocol_rows = {}
r = len(cases) + 2
fr = 2


def fill_reply(sheet, row, first, kind, reply_id):
    """Write reply ID, output, rationale, open questions and status starting at column first."""
    sheet.cell(row, first, 'wrong' if kind == 'wrong_reply_id' else reply_id)
    if kind in ('submitted', 'wrong_reply_id'):
        sheet.cell(row, first + 1, 'output')
        sheet.cell(row, first + 2, 'source')
    sheet.cell(row, first + 3, 'reason')
    sheet.cell(row, first + 4, 'Blocked' if kind == 'blocked' else 'Submitted')


for case in shared['cases']:
    expand(requests, r, 'ABJKN')
    starts[r] = j
    rid = f'R{r-1:03}'
    protocol_rows[r] = case
    for col, field in enumerate(['original_request', 'source', 'constraints'], 3):
        if field not in case.get('omit', []):
            requests.cell(r, col, defaults[field])
    requests.cell(r, 6, case['mode'])
    requests.cell(r, 12, str(case.get('job_count', len(case['steps']))))
    if case.get('dispatch', defaults['dispatch']):
        requests.cell(r, 7, case.get('dispatch', defaults['dispatch']))
    if case.get('report'):
        requests.cell(r, 8, rid)
        requests.cell(r, 9, 'summary')
    for index, step in enumerate(case['steps'], 1):
        if isinstance(step, dict):
            agent, reply, fixes_for = step['agent'], step['reply'], step.get('corrections', [])
            assignment = step.get('assignment', defaults['assignment'])
        else:
            agent, reply, fixes_for = step[0], step[1], []
            assignment = step[2] if len(step) > 2 else defaults['assignment']
        expand(jobs, j, 'ACKLN')
        jobs.cell(j, 2, rid)
        jobs.cell(j, 4, names.get(agent, agent))
        if assignment:
            jobs.cell(j, 5, assignment)
        if reply != 'none':
            fill_reply(jobs, j, 6, reply, f'{rid}-{index}')
        for attempt, fix in enumerate(fixes_for, 2):
            expand(fixes, fr, 'JK')
            who = fix.get('agent', agent)
            fixes.cell(fr, 1, f'{rid}-{index}')
            fixes.cell(fr, 2, str(fix.get('attempt', attempt)))
            fixes.cell(fr, 3, names.get(who, who))
            if fix.get('reason', 'Fix'):
                fixes.cell(fr, 4, fix.get('reason', 'Fix'))
            fill_reply(fixes, fr, 5, fix['reply'], f'{rid}-{index}')
            fr += 1
        j += 1
    r += 1


# DR-01: stamp every row the way the lead does before Sent, then damage some copies.
def text(sheet, row, col):
    value = sheet.cell(row, col).value
    return '' if value is None else str(value)


def field(value):
    return f'{len(value)}:{value}'


def stamp_requests(rows):
    for row in rows:
        if text(requests, row, 3):
            requests.cell(row, 13, '|'.join([f'R{row-1:03}', field(text(requests, row, 3)), field(text(requests, row, 4)),
                                             field(text(requests, row, 5)), text(requests, row, 6), text(requests, row, 12)]))


def stamp_jobs(rows):
    seen = {}
    for row in range(2, max(rows) + 1):
        rid = text(jobs, row, 2)
        if rid:
            seen[rid] = seen.get(rid, 0) + 1
            if row in rows:
                jobs.cell(row, 13, '|'.join([f'{rid}-{seen[rid]}', field(text(jobs, row, 4)), field(text(jobs, row, 5))]))


def swap(sheet, a, b, cols):
    for col in cols:
        first, second = sheet.cell(a, col).value, sheet.cell(b, col).value
        sheet.cell(a, col, second)
        sheet.cell(b, col, first)


def shift_up(sheet, row, last, cols):
    """Delete a row the way Sheets does for input cells: later rows move up, formulas stay."""
    for current in range(row, last):
        for col in cols:
            sheet.cell(current, col, sheet.cell(current + 1, col).value)
    for col in cols:
        sheet.cell(last, col, None)


stamp_requests(range(2, r))
stamp_jobs(range(2, j))
REQUEST_INPUTS, JOB_INPUTS = (3, 4, 5, 6, 7, 8, 9, 12, 13), (2, 4, 5, 6, 7, 8, 9, 10, 13)
scenarios = {}


def scenario(name, contents, steps=(('Dots-02',),)):
    """Add Sent requests with the given original requests and pending jobs, stamped by the lead."""
    global r, j
    rows = []
    for content in contents:
        expand(requests, r, 'ABJKN')
        for col, value in ((3, content), (4, 'v1'), (5, 'None'), (6, 'Sequence'), (7, 'Sent'), (12, str(len(steps)))):
            requests.cell(r, col, value)
        stamp_requests([r])
        job_rows = []
        for agent, *task in steps:
            expand(jobs, j, 'ACKLN')
            jobs.cell(j, 2, f'R{r-1:03}')
            jobs.cell(j, 4, agent)
            jobs.cell(j, 5, task[0] if task else content)
            job_rows.append(j)
            j += 1
        stamp_jobs(job_rows)
        rows.append((r, job_rows))
        r += 1
    scenarios[name] = rows
    return rows


(a, _), (b, _) = scenario('partial sort C:G', ['撰寫春季文案', '撰寫秋季文案'])
damage = [lambda: swap(requests, a, b, range(3, 8))]
(a2, _), (b2, _) = scenario('full row sort', ['Spring copy', 'Autumn copy'])
damage.append(lambda: swap(requests, a2, b2, REQUEST_INPUTS))
(a3, _), (b3, _) = scenario('restored sort', ['Spring note', 'Autumn note'])
damage += [lambda: swap(requests, a3, b3, range(3, 8))] * 2
(a4, _), (b4, _), (c4, _) = scenario('request deleted', ['First', 'Second', 'Third'])
damage.append(lambda: shift_up(requests, b4, c4, REQUEST_INPUTS))
[(a5, (x5, y5))] = scenario('job partial sort', ['Two steps'], (('Dots-02', 'Draft A'), ('Muse-03', 'Draft B')))
damage.append(lambda: swap(jobs, x5, y5, (4, 5)))
[(a6, (x6, y6, z6))] = scenario('job deleted', ['Three steps'],
                               (('Dots-02', 'Step 1'), ('Muse-03', 'Step 2'), ('Dots-02', 'Step 3')))
damage.append(lambda: shift_up(jobs, y6, z6, JOB_INPUTS))
# Additions are normal work: text appended after stamped fields keeps the row valid.
[(a7, (x7,))] = scenario('additions appended', ['Draft the memo'], (('Dots-02', 'Write the memo'),))
for col in (3, 4, 5):
    requests.cell(a7, col, text(requests, a7, col) + '\n[Addition] Use the 2027 figures.')
jobs.cell(x7, 5, text(jobs, x7, 5) + '\n[Addition] Keep it under one page.')
# Editing stamped text itself cannot be told apart from moved content, so it holds.
[(a8, (x8,))] = scenario('stamped text edited', ['Plan the launch'], (('Dots-02', 'Outline the launch'),))
damage.append(lambda: jobs.cell(x8, 5, 'Outline the relaunch'))
# A sort between rows where one text extends the other is still caught.
[(a9, (x9, y9))] = scenario('prefix sort', ['Prefix steps'], (('Dots-02', 'Step 1'), ('Dots-02', 'Step 10')))
damage.append(lambda: swap(jobs, x9, y9, (5,)))
empty_row = r
expand(requests, empty_row, 'ABJKN')
# Another member opened one of the fixtures, and a claimed row holds only its Assigned by ID.
requests.cell(a7, 15, 'Grok-04')
requests.cell(empty_row, 15, 'Muse-03')


def recalc(folder, name):
    book.save(folder/name)
    subprocess.run([shutil.which('soffice') or '/Applications/LibreOffice.app/Contents/MacOS/soffice',
                    '-env:UserInstallation='+(folder/'profile').as_uri(), '--headless',
                    '--convert-to', 'xlsx', '--outdir', str(folder/'out'), str(folder/name)],
                   check=True, timeout=90)
    return load_workbook(folder/'out'/name, data_only=True)


def home_value(result, labels):
    return next(row[1].value for row in result['Home'].iter_rows() if row[0].value in labels)


with tempfile.TemporaryDirectory() as folder:
    path = Path(folder)
    result = recalc(path, 'cases.xlsx')
    # The offline array area for View is larger than the list; its unused cells read #N/A.
    errors = [(s.title, c.coordinate, c.value) for s in result for row in s for c in row
              if c.data_type == 'e' and not (s.title == 'View' and c.value == '#N/A')]
    assert not errors, errors[:3]
    rules = '\n'.join(cell.value for cell in result['Rules']['B'])
    english = result['Home']['B1'].value.startswith('Hand off')
    locale = 'en' if english else 'zh-TW'
    release = json.loads((Path(__file__).parents[1]/'release.json').read_text(encoding='utf-8'))
    meta = dict(list(result['Settings'].values)[1:])
    assert meta['locale'] == locale and meta['version'] == release['version']
    assert meta['schema_version'] == str(release['schema_version'])
    assert meta['release_date'] == release['release_date']
    assert release['templates'][locale] + '/copy' in meta['copy_template']
    assert meta['version'] in result['Home']['B1'].value
    assert result['Home']['B16'].value == release['notes'][locale]
    assert ('user constraints' in rules and 'If unable' in rules) if english else '對外操作' not in rules and '使用者指定條件' in rules
    assert (english or '無法完成時' in rules) and 'Blocked' in rules
    if not english:
        growth = result['Rules']['B8'].value
        for phrase in ('先按代號和平台查 Team', '沿用原列', '不得代填 C、D', '單一程式碼區塊', '完整設定指令'):
            assert phrase in growth, phrase
        for row, interval in enumerate(('1 小時', '30 分鐘', '10 分鐘', '5 分鐘', '10 分鐘', '1 小時', '30 分鐘', '5 分鐘'), 2):
            assert f'預設每 {interval}一次' in result['Team'][f'E{row}'].value
    wake = 'AC Check in' if english else 'AC 開工'
    for text in [rules, result['Home']['B9'].value, result['Home']['B12'].value, result['Team']['E6'].value]:
        assert wake in text
        assert ('Check in' if english else '開工') not in text.replace(wake, '')
    for i in range(4):
        prompt = result['Home'].cell(i+5, 2).value
        assert ('your own tools' if english else '自己的工具') in prompt and '禁對外' not in prompt and '只執行本團隊內部工作' not in prompt
        assert url in prompt and result['Team'].cell(i+2, 1).value in prompt and wake in prompt
    for r, (_, _, expected, states) in enumerate(cases, 2):
        assert result['Requests'].cell(r, 2).value == expected, r
        for i, code in enumerate(states):
            state = dict(R='Ready', W='Waiting', T='Returned', I='Invalid', B='Blocked')[code]
            assert result['Jobs'].cell(starts[r]+i, 3).value == state, (r, i)
    for row, case in protocol_rows.items():
        assert result['Requests'].cell(row, 2).value == case['expect']['progress'], case['id']
        for i, state in enumerate(case['expect']['jobs']):
            assert result['Jobs'].cell(starts[row]+i, 3).value == state, (case['id'], i)
    def progress(row):
        return result['Requests'].cell(row, 2).value

    def state(row):
        return result['Jobs'].cell(row, 3).value

    def seen():
        return {name: [(progress(row), [state(x) for x in job_rows]) for row, job_rows in rows]
                for name, rows in scenarios.items()}

    clean = seen()
    assert all(rows == [('Active', ['Ready'] + ['Waiting'] * (len(states) - 1))] * len(rows)
               for rows in clean.values() for _, states in rows), clean
    assert home_value(result, ('Row check', '列序檢查')) in ('Row order OK', '列序正常')
    assert result['Settings']['B11'].value == 0 and result['Settings']['A11'].value == 'row_mismatches'
    view = [row for row in result['View'].iter_rows(min_row=2, values_only=True) if row[0] and row[0] != '#N/A']
    assert [c for c in result['View'][1]][4].value == 'State' and not any('output' in str(v) for row in view for v in row), 'view'
    assert any(row[5] and str(row[5]).startswith('Fixes row ') for row in view), 'view shows counted source'
    jobs_ready = sum(result['Jobs'].cell(row, 3).value == 'Ready' for row in range(2, j))
    corrected = next(row for row, case in protocol_rows.items() if case['id'] == 'five-step-fourth-corrected')
    assert result['Jobs'].cell(starts[corrected] + 3, 12).value.startswith('Fixes row '), 'counted version'
    assert result['Jobs'].cell(starts[corrected], 12).value == 'Jobs'
    assert result['Requests'].cell(empty_row, 2).value == 'Empty'
    assert result['Requests']['O1'].value == 'Assigned by'
    # Any connected member opens and collects; the lead only manages the team.
    assert [result['Rules'][f'A{n}'].value for n in (4, 5, 7)] == ['All · Dispatch', 'All · Dispatch', 'All · Return']
    assert all('Assigned by' in result['Rules'][f'B{n}'].value for n in (3, 4))
    for cell, phrase in (('B4', 'never such a request' if english else '都不算委託'),
                         ('B4', 'never overwrite it' if english else '不得覆蓋'),
                         ('B7', 'the current lead collects it' if english else '由現任總管接手'),
                         ('B10', 'Every member can open' if english else '每位成員都可'),
                         ('B12', 'cannot open requests' if english else '不得開新單'),
                         ('B15', 'All members freeze' if english else '所有成員凍結')):
        assert phrase in result['Rules'][cell].value, (cell, phrase)
    assert result['Requests']['A26'].value == 'R025'
    assert 'Review-05' in result['Team']['E6'].value and url in result['Team']['E6'].value
    assert j > 74
    if english:
        for row, interval in enumerate(("1 hour","30 minutes","10 minutes","5 minutes","10 minutes","1 hour","30 minutes","5 minutes"), 2):
            assert f"check every {interval}" in result["Team"][f"E{row}"].value
        assert "complete setup message" in result["Rules"]["B8"].value
    # Recalculate independent management scenarios without touching the damage fixture.
    original = book
    book = load_workbook(path / 'cases.xlsx')
    settings = book['Settings']
    assert result['Settings']['B12'].value == 'PM-01'
    assert result['Rules']['A10'].value == 'Management v1'
    assert result['Rules']['A15'].value == 'Transfer'
    assert [result['Rules'][f'A{n}'].value for n in range(16,20)] == [
        'Setup · Worker', 'Setup · Lead', 'Connection', 'Reconnect']
    assert ('Connected' if english else '已連接') in result['Rules']['B16'].value and ('Assigned' if english else '已派工') in result['Rules']['B17'].value
    assert [result['Rules'][f'A{n}'].value for n in range(20,23)] == [
        'Conversation scope', 'Schedule check', 'Dispatch check']
    if english:
        assert 'Never guess' in result['Rules']['B20'].value
        assert 'Never recreate' in result['Rules']['B21'].value
        assert 'two actual intervals' in result['Rules']['B22'].value
    else:
        for n, phrases in [(20, ['不跨表', '專屬新對話']), (21, ['不得自行重建', '保留 C', 'Manual', '不能刷新']), (22, ['兩個實際週期', '不得代改'])]:
            assert all(phrase in result['Rules'][f'B{n}'].value for phrase in phrases)
        assert '不重複排程' in result['Rules']['B19'].value
    assert 'Settings' in result['Team']['E6'].value
    # Use the closed one-step fixture and five subsequent assignments.
    last = starts[6]
    assert state(last) == 'Returned'
    settings['B12'] = 'Dots-02'
    settings['B13'] = str(last)
    settings['A14'], settings['B14'] = 'member:Muse-03', 'Paused|' + str(last+1)
    settings['A15'], settings['B15'] = 'member:Grok-04', 'Removed|' + str(last)
    # Move no source rows. Stamp the agent on a fresh assignment before Sent.
    target = book['Jobs']
    for offset, member in enumerate(['Muse-03','Muse-03','Grok-04','Dots-02','PM-01'], 1):
        row = last+offset
        target['D'+str(row)] = member
        target['M'+str(row)] = target['M'+str(row)].value.split('|')[0]+'|'+field(member)+'|5:write'
    managed = recalc(path, 'managed.xlsx')
    assert managed['Settings']['B11'].value == 0
    assert 'Dots-02' in managed['Home']['B9'].value
    assert ('Accept requests' if english else '日常接受') in managed['Team']['E3'].value and ('When I ask' if english else '我在這裡交辦時') in managed['Team']['E2'].value
    assert managed['Requests']['B6'].value == 'Done'
    assert [managed['Jobs']['K'+str(last+i)].value for i in range(6)] == [
        'Returned','Pending','Invalid','Invalid','Returned','Returned']
    settings['B14'] = 'Active'
    settings['B15'] = 'Active'
    resumed = recalc(path, 'resumed.xlsx')
    assert resumed['Jobs']['K'+str(last+2)].value == 'Pending'
    assert resumed['Jobs']['K'+str(last+3)].value == 'Pending'
    book = original
    for change in damage:
        change()
    result = recalc(path, 'damaged.xlsx')
    hurt = seen()
    assert [p for p, _ in hurt['partial sort C:G']] == ['Invalid', 'Invalid'], hurt
    assert [p for p, _ in hurt['full row sort']] == ['Invalid', 'Invalid'], hurt
    assert hurt['restored sort'] == [('Active', ['Waiting'])] * 2, hurt
    assert hurt['request deleted'][0] == ('Active', ['Waiting']) and hurt['request deleted'][1][0] == 'Invalid', hurt
    assert hurt['job partial sort'] == [('Invalid', ['Invalid', 'Invalid'])], hurt
    assert hurt['job deleted'][0][0] == 'Invalid', hurt
    assert hurt['additions appended'] == [('Active', ['Waiting'])], hurt
    assert hurt['stamped text edited'] == [('Invalid', ['Invalid'])], hurt
    assert hurt['prefix sort'][0][0] == 'Invalid', hurt
    # Finished work keeps its result while new steps are on hold.
    done = [row for row, (_, _, expected, _) in enumerate(cases, 2) if expected in ('Done', 'Stopped', 'Returned', 'Blocked')]
    assert done and all(result['Requests'].cell(row, 2).value == cases[row-2][2] for row in done), 'finished kept'
    warning = home_value(result, ('Row check', '列序檢查'))
    assert result['Settings']['B11'].value > 0 and str(int(result['Settings']['B11'].value)) in warning, warning
    assert 'on hold' in warning or '暫停' in warning, warning
    assert jobs_ready > 0 and not any(result['Jobs'].cell(row, 3).value == 'Ready' for row in range(2, j)), 'hold'
    print(len(cases), 'MVP cases,', len(protocol_rows), 'shared protocol cases and five setup prompts passed;',
          len(scenarios), 'row-order scenarios passed')
