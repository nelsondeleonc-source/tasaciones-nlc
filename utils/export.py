"""Export utilities: Word, Excel, JSON for tasaciones"""
import json
import math
from datetime import datetime
from io import BytesIO
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
from .models import format_money, fecha_corta, hechos, is_cerrado

# NLC brand colors
NAVY = RGBColor(0x1F, 0x38, 0x64)
LIMA = RGBColor(0xB4, 0xD3, 0x34)
GROUND = RGBColor(0xF1, 0xF2, 0xEC)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

NAVY_HEX = '1F3864'
LIMA_HEX = 'B4D334'
GROUND_HEX = 'F1F2EC'

# Column layout shared by both exports: (header, word_width_in, excel_width_chars, align)
COLS = [
    ('Cliente',      1.2, 24, 'left'),
    ('Ubicación',    2.4, 50, 'left'),
    ('Coordenadas',  1.0, 22, 'left'),
    ('Tipo',         0.55, 13, 'center'),
    ('Fecha',        0.55, 12, 'center'),
    ('Anexos',       0.45, 9, 'center'),
    ('Informe',      0.45, 9, 'center'),
    ('Revisión',     0.45, 9, 'center'),
    ('Avance',       0.5, 11, 'center'),
    ('Monto',        0.7, 14, 'right'),
    ('Adelanto',     0.65, 14, 'right'),
    ('Pendiente',    0.65, 14, 'right'),
    ('Cobro',        0.55, 13, 'center'),
]

ALIGN_WORD = {
    'left': WD_ALIGN_PARAGRAPH.LEFT,
    'right': WD_ALIGN_PARAGRAPH.RIGHT,
    'center': WD_ALIGN_PARAGRAPH.CENTER,
}
ALIGN_EXCEL = {'left': 'left', 'right': 'right', 'center': 'center'}


def _ordenar(casos):
    return [c for c in casos if not is_cerrado(c)] + [c for c in casos if is_cerrado(c)]


def _fila_valores(caso):
    """Build the row of display values for one caso, matching COLS order."""
    monto = caso['pago']['monto'] or 0
    adelanto = caso['pago']['adelanto'] or 0
    pendiente = max(0, monto - adelanto)
    return [
        caso['cliente'],
        caso['ref'],
        caso.get('coordenadas') or '',
        caso['tipo'] or 'Hipotecario',
        fecha_corta(caso['fecha']) if caso['fecha'] else '',
        'Sí' if caso['pasos']['anexos'] else 'No',
        'Sí' if caso['pasos']['informe'] else 'No',
        'Sí' if caso['pasos']['revision'] else 'No',
        'Terminado' if is_cerrado(caso) else f"{hechos(caso)} de 3",
        monto,
        adelanto,
        pendiente if not caso['pago']['pagado'] else 0,
        'Pagado' if caso['pago']['pagado'] else ('Adelanto' if adelanto else 'Sin cobrar'),
    ]


def _titulo():
    meses = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio',
             'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']
    now = datetime.now()
    return f"{now.day} de {meses[now.month - 1]} de {now.year}"


def shade_cell(cell, hex_color):
    """Apply background color to a Word table cell (hex string, no '#')."""
    shading_elm = OxmlElement('w:shd')
    shading_elm.set(qn('w:fill'), hex_color)
    cell._element.get_or_add_tcPr().append(shading_elm)


def _set_repeat_header(row):
    """Mark a Word table row to repeat on every printed page."""
    trPr = row._tr.get_or_add_trPr()
    tblHeader = OxmlElement('w:tblHeader')
    tblHeader.set(qn('w:val'), 'true')
    trPr.append(tblHeader)


def _set_fixed_layout(table):
    tblPr = table._tbl.tblPr
    layout = OxmlElement('w:tblLayout')
    layout.set(qn('w:type'), 'fixed')
    tblPr.append(layout)


def export_word(casos):
    """Generate Word document (.docx) with the case table, landscape and sized to fit."""
    doc = Document()

    style = doc.styles['Normal']
    style.font.name = 'Cambria'
    style.font.size = Pt(10)

    # Landscape orientation, tight margins so 13 columns actually fit
    section = doc.sections[0]
    section.orientation = WD_ORIENT.LANDSCAPE
    section.page_width, section.page_height = section.page_height, section.page_width
    section.top_margin = Inches(0.5)
    section.bottom_margin = Inches(0.5)
    section.left_margin = Inches(0.4)
    section.right_margin = Inches(0.4)

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run('Control de Tasaciones · NLC')
    run.font.size = Pt(16)
    run.font.bold = True
    run.font.color.rgb = NAVY

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = subtitle.add_run(_titulo())
    run.font.size = Pt(11)
    run.font.color.rgb = NAVY

    doc.add_paragraph()

    headers = [c[0] for c in COLS]
    widths = [Inches(c[1]) for c in COLS]
    aligns = [c[3] for c in COLS]

    table = doc.add_table(rows=1, cols=len(COLS))
    table.style = 'Table Grid'
    table.autofit = False
    _set_fixed_layout(table)

    for i, w in enumerate(widths):
        table.columns[i].width = w

    hdr_cells = table.rows[0].cells
    for i, col in enumerate(headers):
        cell = hdr_cells[i]
        cell.width = widths[i]
        shade_cell(cell, NAVY_HEX)
        para = cell.paragraphs[0]
        para.alignment = ALIGN_WORD[aligns[i]]
        run = para.add_run(col)
        run.font.bold = True
        run.font.color.rgb = WHITE
        run.font.size = Pt(9)
    _set_repeat_header(table.rows[0])

    orden = _ordenar(casos)
    for idx, caso in enumerate(orden):
        row = table.add_row()
        valores = _fila_valores(caso)
        monto, adelanto, pendiente = valores[9], valores[10], valores[11]
        display = list(valores)
        display[9] = format_money(monto) if monto else ''
        display[10] = format_money(adelanto) if adelanto else ''
        display[11] = format_money(pendiente) if (monto and not caso['pago']['pagado']) else ''

        for i, val in enumerate(display):
            cell = row.cells[i]
            cell.width = widths[i]
            if idx % 2 == 1:
                shade_cell(cell, GROUND_HEX)
            para = cell.paragraphs[0]
            para.alignment = ALIGN_WORD[aligns[i]]
            run = para.add_run(str(val) if val != '' else ' ')
            run.font.size = Pt(9)

    row = table.add_row()
    tot_monto = sum(c['pago']['monto'] or 0 for c in casos)
    tot_adelanto = sum(c['pago']['adelanto'] or 0 for c in casos)
    tot_pendiente = sum(max(0, (c['pago']['monto'] or 0) - (c['pago']['adelanto'] or 0))
                         for c in casos if not c['pago']['pagado'])

    totals = ['TOTALES'] + [''] * 7 + [
        f'{len(casos)} casos', format_money(tot_monto), format_money(tot_adelanto),
        format_money(tot_pendiente), ''
    ]
    for i, val in enumerate(totals):
        cell = row.cells[i]
        cell.width = widths[i]
        shade_cell(cell, LIMA_HEX)
        para = cell.paragraphs[0]
        para.alignment = ALIGN_WORD[aligns[i]]
        run = para.add_run(str(val) if val != '' else ' ')
        run.font.bold = True
        run.font.size = Pt(9)

    output = BytesIO()
    doc.save(output)
    output.seek(0)
    return output.getvalue()


def export_excel(casos):
    """Generate a real .xlsx with NLC styling: real numbers, wrapped text, tuned widths."""
    wb = Workbook()
    ws = wb.active
    ws.title = 'Tasaciones'

    n_cols = len(COLS)
    last_col_letter = get_column_letter(n_cols)

    # Title rows
    ws.merge_cells(f'A1:{last_col_letter}1')
    c = ws['A1']
    c.value = 'Control de Tasaciones · NLC'
    c.font = Font(name='Cambria', size=16, bold=True, color=NAVY_HEX)
    c.alignment = Alignment(horizontal='center')

    ws.merge_cells(f'A2:{last_col_letter}2')
    c = ws['A2']
    c.value = _titulo()
    c.font = Font(name='Cambria', size=11, color=NAVY_HEX)
    c.alignment = Alignment(horizontal='center')

    header_row = 4
    headers = [col[0] for col in COLS]
    aligns = [ALIGN_EXCEL[col[3]] for col in COLS]
    MONTO_COL, ADELANTO_COL, PENDIENTE_COL, COBRO_COL = 9, 10, 11, 12  # 0-indexed
    monto_letter = get_column_letter(MONTO_COL + 1)      # J
    adelanto_letter = get_column_letter(ADELANTO_COL + 1)  # K
    cobro_letter = get_column_letter(COBRO_COL + 1)        # M
    input_money_cols = {MONTO_COL, ADELANTO_COL}

    for i, h in enumerate(headers):
        cell = ws.cell(row=header_row, column=i + 1, value=h)
        cell.font = Font(name='Cambria', size=10, bold=True, color='FFFFFF')
        cell.fill = PatternFill('solid', fgColor=NAVY_HEX)
        cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)

    orden = _ordenar(casos)
    ubic_width = COLS[1][2]
    first_data_row = header_row + 1
    r = first_data_row
    for idx, caso in enumerate(orden):
        valores = _fila_valores(caso)
        max_lines = 1
        for i, val in enumerate(valores):
            cell = ws.cell(row=r, column=i + 1)
            if i == PENDIENTE_COL:
                # Live formula: Monto - Adelanto, 0 if ya pagado, vacío si faltan datos
                cell.value = (
                    f'=IF({cobro_letter}{r}="Pagado",0,'
                    f'IF(OR({monto_letter}{r}="",{adelanto_letter}{r}=""),"",'
                    f'MAX({monto_letter}{r}-{adelanto_letter}{r},0)))'
                )
                cell.number_format = '#,##0.00'
            elif i in input_money_cols:
                cell.value = val if val else None
                cell.number_format = '#,##0.00'
            else:
                cell.value = val
            cell.font = Font(name='Cambria', size=10)
            wrap = (i == 1)  # wrap the Ubicación column
            cell.alignment = Alignment(horizontal=aligns[i], vertical='top', wrap_text=wrap)
            if idx % 2 == 1:
                cell.fill = PatternFill('solid', fgColor=GROUND_HEX)
            if wrap and val:
                max_lines = max(max_lines, math.ceil(len(str(val)) / max(ubic_width - 4, 10)))
        ws.row_dimensions[r].height = max(15, min(max_lines, 8) * 14)
        r += 1
    last_data_row = r - 1

    # Totals row: SUM formulas so it stays correct if montos se editan luego en Excel
    totals = ['TOTALES'] + [''] * 7 + [f'{len(casos)} casos', None, None, None, '']
    for i, val in enumerate(totals):
        cell = ws.cell(row=r, column=i + 1, value=(val if val != '' else None))
        if i == MONTO_COL:
            cell.value = f'=SUM({monto_letter}{first_data_row}:{monto_letter}{last_data_row})'
        elif i == ADELANTO_COL:
            cell.value = f'=SUM({adelanto_letter}{first_data_row}:{adelanto_letter}{last_data_row})'
        elif i == PENDIENTE_COL:
            pendiente_letter = get_column_letter(PENDIENTE_COL + 1)
            cell.value = f'=SUM({pendiente_letter}{first_data_row}:{pendiente_letter}{last_data_row})'
        cell.font = Font(name='Cambria', size=10, bold=True)
        cell.fill = PatternFill('solid', fgColor=LIMA_HEX)
        cell.alignment = Alignment(horizontal=aligns[i])
        if i in (MONTO_COL, ADELANTO_COL, PENDIENTE_COL):
            cell.number_format = '#,##0.00'

    for i, col in enumerate(COLS):
        ws.column_dimensions[get_column_letter(i + 1)].width = col[2]

    ws.freeze_panes = f'A{header_row + 1}'

    output = BytesIO()
    wb.save(output)
    output.seek(0)
    return output.getvalue()


def export_json(casos):
    """Export cases as JSON"""
    return json.dumps(casos, indent=2, ensure_ascii=False)


def import_json(json_str):
    """Parse JSON casos list"""
    return json.loads(json_str)
