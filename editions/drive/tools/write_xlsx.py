"""Render the scalar formula fixtures received from build_mvp.mjs."""
import json
import sys

from openpyxl import Workbook
from openpyxl.worksheet.formula import ArrayFormula
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

book = Workbook()
book.remove(book.active)
status = {'Requests': [2], 'Jobs': [3, 12], 'Team': [3, 4], 'Fixes': [10]}
for name, spec in json.load(sys.stdin).items():
    sheet = book.create_sheet(name)
    sheet.sheet_view.showGridLines = False
    if name != 'Home':
        sheet.freeze_panes = 'A2'
    for col, width in enumerate(spec['widths'], 1):
        sheet.column_dimensions[get_column_letter(col)].width = width
    for r, row in enumerate(spec['data'], 1):
        sheet.append(row)
        section = name == 'Home' and r in (2, 4, 9, 11, 15)
        prompt = name == 'Home' and 5 <= r <= 8
        height = 180 if prompt or name == 'Rules' else spec['height']
        sheet.row_dimensions[r].height = 34 if r == 1 else height
        for cell in sheet[r]:
            cell.alignment = Alignment(vertical='center', wrap_text=True)
            cell.font = Font(name='Arial', size=11, bold=r == 1 or section,
                             color='FFFFFF' if r == 1 else '12344B')
            fill = 'FFFFFF'
            if r == 1:
                fill = '12344B'
            elif section or cell.column in status.get(name, []):
                fill = 'DFF3EF'
            elif name == 'Home' and cell.coordinate == 'B3':
                fill = 'FFF0BD'
            elif prompt and cell.column == 1:
                fill = 'EAF1F5'
            cell.fill = PatternFill('solid', fgColor=fill)
# Sheets spills View by itself; the offline file needs an explicit array area to show the list.
if 'View' in book.sheetnames:
    view = book['View']
    for cell in view[2]:
        if isinstance(cell.value, str) and cell.value.startswith('='):
            area = '%s2:%s400' % (cell.column_letter, cell.column_letter)
            cell.value = ArrayFormula(area, cell.value)
with open(sys.argv[1], 'xb') as output:
    book.save(output)
