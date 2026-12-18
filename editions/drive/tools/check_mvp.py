"""Recalculate synthetic cases on a temporary copy of the generated MVP."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from openpyxl import load_workbook

book = load_workbook(sys.argv[1])
assert book.sheetnames == ['Home', 'Requests', 'Jobs', 'Team', 'Rules']
assert book['Home']['B3'].value is None
url = 'https://docs.google.com/spreadsheets/d/example/edit'
book['Home']['B3'] = url
requests, jobs = book['Requests'], book['Jobs']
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
]
for r, (mode, steps, expected, _) in enumerate(cases, 2):
    for col, value in enumerate(['request', 'v1', 'internal', mode], 3):
        requests.cell(r, col, value)
    if expected != 'Draft':
        requests.cell(r, 7, 'Sent')
    if expected in ('Done', 'Stopped'):
        requests.cell(r, 8, requests.cell(r, 1).value)
        requests.cell(r, 9, 'summary')
    for index, step in enumerate(steps):
        j = 2 + (r-2)*3 + index
        jobs.cell(j, 4, book['Team'].cell(3+index, 1).value)
        if step != '_':
            jobs.cell(j, 5, 'write')
        if step in '-_':
            continue
        jobs.cell(j, 6, 'wrong' if step == '?' else jobs.cell(j, 1).value)
        if step not in 'x!':
            jobs.cell(j, 7, 'output')
            jobs.cell(j, 8, 'source')
        jobs.cell(j, 9, 'missing')
        jobs.cell(j, 10, 'Blocked' if step == 'x' else 'Submitted')
with tempfile.TemporaryDirectory() as folder:
    path = Path(folder)
    book.save(path/'cases.xlsx')
    subprocess.run([shutil.which('soffice') or '/Applications/LibreOffice.app/Contents/MacOS/soffice',
                    '-env:UserInstallation='+(path/'profile').as_uri(), '--headless',
                    '--convert-to', 'xlsx', '--outdir', str(path/'out'), str(path/'cases.xlsx')],
                   check=True, timeout=60)
    result = load_workbook(path/'out/cases.xlsx', data_only=True)
    errors = [(s.title, c.coordinate, c.value) for s in result for row in s for c in row if c.data_type == 'e']
    assert not errors, errors[:3]
    rules = '\n'.join(cell.value for cell in result['Rules']['B'])
    english = result['Home']['B1'].value.startswith('Hand off')
    assert ('user constraints' in rules and 'If unable' in rules) if english else '對外操作' not in rules and '使用者指定條件' in rules
    assert (english or '無法完成時' in rules) and 'Blocked' in rules
    for i in range(4):
        prompt = result['Home'].cell(i+5, 2).value
        assert ('your own tools' if english else '自己的工具') in prompt and '禁對外' not in prompt and '只執行本團隊內部工作' not in prompt
        assert url in prompt and result['Team'].cell(i+2, 1).value in prompt and ('Check in' if english else '開工') in prompt
    for r, (_, _, expected, states) in enumerate(cases, 2):
        assert result['Requests'].cell(r, 2).value == expected, r
        for i, code in enumerate(states):
            state = dict(R='Ready', W='Waiting', T='Returned', I='Invalid', B='Blocked')[code]
            assert result['Jobs'].cell(2+(r-2)*3+i, 3).value == state, (r, i)
    assert result['Requests']['B25'].value == 'Empty'
    print(len(cases), 'MVP cases and four setup prompts passed')
