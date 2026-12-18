"""Recalculate synthetic cases on a temporary copy of the generated MVP."""
from pathlib import Path
import json
import shutil
import subprocess
import sys
import tempfile
from openpyxl import load_workbook
from openpyxl.formula.translate import Translator

book = load_workbook(sys.argv[1])
assert book.sheetnames == ['Home', 'Requests', 'Jobs', 'Team', 'Rules', 'Settings']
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
# Grow the scalar calculation fixture just as the native MAP columns spill.
def expand(sheet, row, columns):
    for column in columns:
        source = sheet[column+'2']
        dest = sheet[column+str(row)]
        dest.value = Translator(source.value, origin=source.coordinate).translate_formula(dest.coordinate)


team = book['Team']
team.append(['Review-05', 'Custom reviewer'])
expand(team, 6, 'E')
for row in range(2,7):
    team.cell(row, 3, 'Manual')
cases += [('Sequence', '+'*5, 'Returned', 'TTTTT')]*8 + [
    ('Sequence', '++++-', 'Active', 'TTTTR'),
    ('Parallel', '------', 'Active', 'RRRRRR'),
    ('Sequence', '+'*12, 'Done', 'T'*12),
    ('Sequence', 'z', 'Invalid', 'I'),
    ('Sequence', 'm', 'Invalid', 'W'),
]
starts = {}
j = 2
for r, (mode, steps, expected, _) in enumerate(cases, 2):
    expand(requests, r, 'ABJK')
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
        expand(jobs, j, 'ACK')
        jobs.cell(j, 2, f'R{r-1:03}')
        jobs.cell(j, 4, 'unknown' if step=='z' else team.cell(3+index%4, 1).value)
        if step != '_':
            jobs.cell(j, 5, 'write')
        if step in '+x?!':
            jobs.cell(j, 6, 'wrong' if step == '?' else f'R{r-1:03}-{index+1}')
            if step not in 'x!':
                jobs.cell(j, 7, 'output')
                jobs.cell(j, 8, 'source')
            jobs.cell(j, 9, 'missing')
            jobs.cell(j, 10, 'Blocked' if step == 'x' else 'Submitted')
        j += 1
expand(requests, len(cases)+2, 'ABJK')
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
    assert result['Requests'].cell(len(cases)+2, 2).value == 'Empty'
    assert result['Requests']['A26'].value == 'R025'
    assert 'Review-05' in result['Team']['E6'].value and url in result['Team']['E6'].value
    assert j > 74
    print(len(cases), 'MVP cases and five setup prompts passed')
