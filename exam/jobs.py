import io
import json
import pathlib
import re

import docx
import numpy as np
import openpyxl
from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.util import Inches, Pt


# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------

def _norm_text(s):
    if s is None:
        return ''
    s = str(s)
    for dash in ('\u2010', '\u2011', '\u2012', '\u2013', '\u2014', '\u2212'):
        s = s.replace(dash, '-')
    s = s.replace('\u00a0', ' ')
    return re.sub(r'\s+', ' ', s).strip().lower()


def _parse_num(v):
    if v is None:
        return None
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        return float(v)
    s = str(v).strip()
    if not s:
        return None
    s = s.replace('$', '').replace(',', '').strip()
    try:
        return float(s)
    except ValueError:
        return None


def _pdf_escape(text):
    return text.replace('\\', '\\\\').replace('(', '\\(').replace(')', '\\)')


def _build_simple_pdf(pages_ops):
    """Build a crisp, valid PDF 1.4 with Type 1 Helvetica and Helvetica-Bold text."""
    objects = []

    def add_obj(body):
        objects.append(body)
        return len(objects)

    catalog_id = add_obj('')
    pages_id = add_obj('')
    font_reg_id = add_obj('<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>')
    font_bold_id = add_obj('<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>')

    page_ids = []
    for ops in pages_ops:
        stream_lines = []
        for op in ops:
            kind = op[0]
            if kind == 'text':
                _, x, y, size, bold, text = op
                fref = '/F2' if bold else '/F1'
                stream_lines.append(
                    f'BT {fref} {size} Tf 1 0 0 1 {x} {y} Tm ({_pdf_escape(text)}) Tj ET'
                )
            elif kind == 'line':
                _, x1, y1, x2, y2, width = op
                stream_lines.append(
                    f'0.75 0.78 0.82 RG {width} w {x1} {y1} m {x2} {y2} l S 0 0 0 RG'
                )
            elif kind == 'rect':
                _, x, y, w, h, r, g, b = op
                stream_lines.append(
                    f'{r:.2f} {g:.2f} {b:.2f} rg {x} {y} {w} {h} re f 0 0 0 rg'
                )
        stream_bytes = '\n'.join(stream_lines).encode('latin-1', errors='replace')
        content_id = add_obj(
            f'<< /Length {len(stream_bytes)} >>\nstream\n'
            + stream_bytes.decode('latin-1')
            + '\nendstream'
        )
        page_id = add_obj(
            f'<< /Type /Page /Parent {pages_id} 0 R /MediaBox [0 0 612 792] '
            f'/Resources << /Font << /F1 {font_reg_id} 0 R /F2 {font_bold_id} 0 R >> >> '
            f'/Contents {content_id} 0 R >>'
        )
        page_ids.append(page_id)

    kids = ' '.join(f'{pid} 0 R' for pid in page_ids)
    objects[pages_id - 1] = f'<< /Type /Pages /Kids [{kids}] /Count {len(page_ids)} >>'
    objects[catalog_id - 1] = f'<< /Type /Catalog /Pages {pages_id} 0 R >>'

    out = bytearray(b'%PDF-1.4\n')
    offsets = [0]
    for i, body in enumerate(objects, 1):
        offsets.append(len(out))
        out.extend(f'{i} 0 obj\n{body}\nendobj\n'.encode('latin-1'))
    xref_pos = len(out)
    out.extend(f'xref\n0 {len(objects) + 1}\n'.encode('latin-1'))
    out.extend(b'0000000000 65535 f \n')
    for off in offsets[1:]:
        out.extend(f'{off:010d} 00000 n \n'.encode('latin-1'))
    out.extend(
        f'trailer\n<< /Size {len(objects) + 1} /Root {catalog_id} 0 R >>\n'
        f'startxref\n{xref_pos}\n%%EOF\n'.encode('latin-1')
    )
    return bytes(out)


def _last_state(env, path='/state'):
    for item in reversed(env.sent):
        if item.get('path') == path and isinstance(item.get('data'), dict):
            return item['data']
    return None


def _all_states(env, path='/state'):
    return [
        item['data']
        for item in env.sent
        if item.get('path') == path and isinstance(item.get('data'), dict)
    ]


def _read_text(path):
    """The text of a file in any usual encoding, with \\n at the end of each line."""
    raw = path.read_bytes()
    if raw[:2] in (b'\xff\xfe', b'\xfe\xff'):
        text = raw.decode('utf-16', 'replace')
    else:
        try:
            text = raw.decode('utf-8-sig')
        except UnicodeDecodeError:
            text = raw.decode('cp1252', 'replace')
    return text.replace('\r\n', '\n').replace('\r', '\n')


def _serve_site(env, html, key, first):
    """Serves a site that keeps what was saved: opened again, or in a second tab, it shows the last state."""
    pages = {'/': html(first)}

    def answer(path, data):
        if path == '/state' and isinstance(data, dict) and isinstance(data.get(key), list):
            pages['/'] = html(data[key])

    env.serve(pages, answer)


# ---------------------------------------------------------------------------
# Job 1 (application, middling): SumatraPDF + LibreOffice Calc
# ---------------------------------------------------------------------------

_J1_ARCHIVE_ROWS = [
    ['Harbor Catering', 'Food', 1100.0, 1080.0],
    ['Northstar AV', 'Equipment', 800.0, 795.0],
    ['Elm Street Print', 'Print', 300.0, 290.0],
    ['Bluebird Shuttle', 'Travel', 550.0, 550.0],
]

_J1_INITIAL_ROWS = [
    ['Harbor Catering', 'Food', 1200.0, 1150.0],
    ['Northstar AV', 'Equipment', 850.0, None],
    ['Elm Street Print', 'Print', 320.0, 320.0],
    ['Bluebird Shuttle', 'Travel', 600.0, 540.0],
    ['Alder Floral', 'Decor', 400.0, None],
    ['Summit Lighting', 'Equipment', 500.0, None],
]

_J1_EXPECTED_ACTUAL = {
    'Harbor Catering': 1150.0,
    'Northstar AV': 842.40,
    'Elm Street Print': 320.0,
    'Bluebird Shuttle': 585.0,
    'Alder Floral': 375.50,
    'Summit Lighting': 490.0,
}


def _j1_setup(env):
    p1 = [
        ('rect', 40, 718, 532, 42, 0.80, 0.87, 0.94),
        ('text', 56, 734, 16, True, 'JULY EVENT VENDOR INVOICES - PAGE 1 OF 2'),
        ('text', 56, 682, 14, True, '1. Northstar AV - Invoice #NS-418 (FINAL)'),
        ('line', 56, 674, 556, 674, 1),
        ('text', 56, 650, 12, False, 'Service: Main hall sound system, wireless mics, and projector rig'),
        ('text', 56, 630, 12, False, 'Subtotal: $780.00'),
        ('text', 56, 610, 12, False, 'Sales Tax (8%): $62.40'),
        ('text', 56, 586, 13, True, 'Final Total Due: $842.40'),
        ('text', 56, 518, 14, True, '2. Bluebird Shuttle - Revised Invoice #BB-209R (REVISED FINAL)'),
        ('line', 56, 510, 556, 510, 1),
        ('text', 56, 486, 12, False, 'Supersedes original invoice #BB-209 ($540.00)'),
        ('text', 56, 466, 12, False, 'Original charter charge: $540.00'),
        ('text', 56, 446, 12, False, 'Late-night airport loop addition: $45.00'),
        ('text', 56, 422, 13, True, 'Revised Final Total: $585.00'),
    ]
    p2 = [
        ('rect', 40, 718, 532, 42, 0.80, 0.87, 0.94),
        ('text', 56, 734, 16, True, 'JULY EVENT VENDOR INVOICES - PAGE 2 OF 2'),
        ('text', 56, 682, 14, True, '3. Alder Floral - Invoice #AF-112 (FINAL)'),
        ('line', 56, 674, 556, 674, 1),
        ('text', 56, 650, 12, False, 'Service: Stage greenery and 12 table arrangements'),
        ('text', 56, 630, 12, False, 'Items: $345.00   Delivery: $30.50'),
        ('text', 56, 606, 13, True, 'Final Total Due: $375.50'),
        ('text', 56, 534, 14, True, '4A. Summit Lighting - Invoice #SL-090 (VOIDED - DO NOT USE)'),
        ('line', 56, 526, 556, 526, 1),
        ('text', 56, 502, 12, False, 'Status: VOIDED due to duplicate dimmer pack billing'),
        ('text', 56, 482, 12, False, 'Voided Amount: $520.00'),
        ('text', 56, 424, 14, True, '4B. Summit Lighting - Replacement Invoice #SL-095 (FINAL)'),
        ('line', 56, 416, 556, 416, 1),
        ('text', 56, 392, 12, False, 'Service: Uplighting kit and stage wash (corrected billing)'),
        ('text', 56, 368, 13, True, 'Final Total Due: $490.00'),
    ]
    (env.desktop / 'july_invoices.pdf').write_bytes(_build_simple_pdf([p1, p2]))

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'Expenses'
    ws.append(['Vendor', 'Category', 'Budget', 'Actual'])
    for row in _J1_INITIAL_ROWS:
        ws.append(list(row))
    ws.append(['Total', '', '=SUM(C2:C7)', '=SUM(D2:D7)'])
    for col, width in (('A', 22), ('B', 14), ('C', 12), ('D', 12)):
        ws.column_dimensions[col].width = width

    ws_arc = wb.create_sheet('Archive')
    ws_arc.append(['Vendor', 'Category', 'Budget', 'Actual'])
    for row in _J1_ARCHIVE_ROWS:
        ws_arc.append(list(row))
    wb.save(env.documents / 'July_Expenses.xlsx')


def _j1_check(env):
    p = env.documents / 'July_Expenses.xlsx'
    if not p.is_file():
        return False, 'July_Expenses.xlsx is missing from Documents'
    try:
        wb_f = openpyxl.load_workbook(p, data_only=False)
        wb_v = openpyxl.load_workbook(p, data_only=True)
    except PermissionError:
        raise  # still held by its program: the exam closes that and looks again
    except Exception as e:
        return False, f'Could not open July_Expenses.xlsx: {e}'

    if 'Expenses' not in wb_f.sheetnames:
        return False, 'Expenses sheet is missing'
    if 'Archive' not in wb_f.sheetnames:
        return False, 'Archive sheet was removed or renamed'

    ws_f = wb_f['Expenses']
    ws_v = wb_v['Expenses']
    headers = [_norm_text(ws_f.cell(1, c).value) for c in range(1, 5)]
    if headers != ['vendor', 'category', 'budget', 'actual']:
        return False, f'Unexpected Expenses headers: {headers}'

    for idx, (vendor, cat, budget, _) in enumerate(_J1_INITIAL_ROWS, start=2):
        got_v = _norm_text(ws_f.cell(idx, 1).value)
        got_c = _norm_text(ws_f.cell(idx, 2).value)
        got_b = _parse_num(ws_v.cell(idx, 3).value if ws_v.cell(idx, 3).value is not None else ws_f.cell(idx, 3).value)
        if got_v != _norm_text(vendor) or got_c != _norm_text(cat):
            return False, f'Row {idx} vendor/category modified'
        if got_b is None or abs(got_b - budget) > 0.01:
            return False, f'Row {idx} Budget changed for {vendor}'
        raw_a = ws_v.cell(idx, 4).value
        if raw_a is None:
            raw_a = ws_f.cell(idx, 4).value
        got_a = _parse_num(raw_a)
        want_a = _J1_EXPECTED_ACTUAL[vendor]
        if got_a is None or abs(got_a - want_a) > 0.01:
            return False, f'Actual for {vendor} is {raw_a!r}, expected {want_a:.2f}'

    # Check Total row (row 8) is intact
    if _norm_text(ws_f.cell(8, 1).value) != 'total':
        return False, 'Total row was modified'
    want_total = sum(_J1_EXPECTED_ACTUAL.values())
    d8_f = ws_f.cell(8, 4).value
    d8_v = _parse_num(ws_v.cell(8, 4).value)
    formula_ok = isinstance(d8_f, str) and re.fullmatch(
        r'=\s*sum\(\s*\$?d\$?2\s*:\s*\$?d\$?7\s*\)', d8_f.strip(), re.I
    ) is not None
    if formula_ok:
        if d8_v is not None and abs(d8_v - want_total) > 0.02:
            return False, f'Total Actual cached value {d8_v} does not match {want_total:.2f}'
    else:
        num = _parse_num(d8_f if d8_v is None else d8_v)
        if num is None or abs(num - want_total) > 0.02:
            return False, f'Total Actual cell D8 broken: {d8_f!r}'

    stray = [c.coordinate for row in ws_f.iter_rows() for c in row if c.value is not None and (c.row > 8 or c.column > 4)]
    if stray:
        return False, f'Something was entered outside of the table: {stray}'

    # Verify Archive sheet was not damaged
    ws_a = wb_v['Archive']
    ws_af = wb_f['Archive']
    for idx, exp in enumerate(_J1_ARCHIVE_ROWS, start=2):
        for col_i, want in enumerate(exp, start=1):
            val = ws_a.cell(idx, col_i).value
            if val is None:
                val = ws_af.cell(idx, col_i).value
            if isinstance(want, float):
                got_n = _parse_num(val)
                if got_n is None or abs(got_n - want) > 0.01:
                    return False, f'Archive sheet modified at row {idx}, col {col_i}'
            else:
                if _norm_text(val) != _norm_text(want):
                    return False, f'Archive sheet modified at row {idx}, col {col_i}'

    return True, 'All July Actual amounts reconciled and Archive intact'


def _j1_edit(env, overrides=None, drop_archive=False):
    p = env.documents / 'July_Expenses.xlsx'
    wb = openpyxl.load_workbook(p)
    ws = wb['Expenses']
    vals = dict(_J1_EXPECTED_ACTUAL)
    if overrides:
        vals.update(overrides)
    for idx, (vendor, _, _, _) in enumerate(_J1_INITIAL_ROWS, start=2):
        ws.cell(idx, 4).value = vals[vendor]
    if drop_archive and 'Archive' in wb.sheetnames:
        del wb['Archive']
    wb.save(p)


def _j1_solve(env):
    _j1_edit(env)


def _j1_wrong_voided(env):
    _j1_edit(env, {'Summit Lighting': 520.0})


def _j1_wrong_no_revision(env):
    _j1_edit(env, {'Bluebird Shuttle': 540.0})


def _j1_wrong_subtotal(env):
    _j1_edit(env, {'Northstar AV': 780.0})


def _j1_wrong_archive(env):
    _j1_edit(env, drop_archive=True)


# ---------------------------------------------------------------------------
# Job 2 (application, easy): Image editor (Paint / GIMP / paint.net / IrfanView)
# ---------------------------------------------------------------------------

# file asked for: place of that photo on the scanned page (left, top, right, bottom)
_J2_PHOTOS = {
    'lighthouse.png': (84, 92, 604, 452),
    'sailboat.png': (742, 318, 1212, 668),
}
_J2_SLACK = 8  # pixels by which a hand may be off at each edge


def _j2_draw_lighthouse():
    im = Image.new('RGB', (520, 360), (126, 186, 232))
    d = ImageDraw.Draw(im)
    for box in ([60, 48, 180, 86], [110, 34, 230, 84], [170, 52, 270, 88]):
        d.ellipse(box, fill=(238, 244, 250))
    d.rectangle([0, 236, 520, 360], fill=(34, 92, 140))
    for y in (258, 286, 318, 342):
        d.line([(12, y), (210, y)], fill=(74, 134, 178), width=4)
    d.polygon([(232, 360), (288, 268), (452, 252), (520, 286), (520, 360)], fill=(94, 82, 70))
    # Tower with red and white bands, gallery, lantern and roof
    bands = 6
    for i in range(bands):
        top, bottom = 96 + i * 28, 96 + (i + 1) * 28
        half_top, half_bottom = 26 + i * 3, 26 + (i + 1) * 3
        d.polygon(
            [(370 - half_top, top), (370 + half_top, top), (370 + half_bottom, bottom), (370 - half_bottom, bottom)],
            fill=(204, 46, 40) if i % 2 == 0 else (246, 244, 238),
        )
    d.rectangle([334, 88, 406, 96], fill=(40, 44, 52))
    d.rectangle([350, 60, 390, 88], fill=(252, 226, 120), outline=(40, 44, 52), width=4)
    d.polygon([(342, 60), (370, 32), (398, 60)], fill=(150, 30, 28))
    d.rectangle([358, 226, 382, 264], fill=(60, 48, 40))
    return im


def _j2_draw_sailboat():
    im = Image.new('RGB', (470, 350), (244, 150, 84))
    d = ImageDraw.Draw(im)
    for i in range(22):
        d.rectangle([0, i * 10, 470, i * 10 + 10], fill=(246 - i, 128 + i * 4, 72 + i * 3))
    d.ellipse([48, 128, 128, 208], fill=(255, 226, 130))
    d.rectangle([0, 214, 470, 350], fill=(38, 62, 112))
    for y in (232, 252, 276, 304, 330):
        d.line([(20, y), (170, y)], fill=(210, 140, 96), width=4)
    d.line([(286, 40), (286, 246)], fill=(70, 46, 34), width=7)
    d.polygon([(296, 48), (296, 230), (404, 230)], fill=(250, 248, 242))
    d.polygon([(276, 74), (276, 230), (206, 230)], fill=(232, 228, 218))
    d.polygon([(190, 244), (420, 244), (388, 288), (222, 288)], fill=(122, 44, 34))
    return im


def _j2_make_scan():
    page = Image.new('RGB', (1300, 760), (255, 255, 255))
    page.paste(_j2_draw_lighthouse(), _J2_PHOTOS['lighthouse.png'][:2])
    page.paste(_j2_draw_sailboat(), _J2_PHOTOS['sailboat.png'][:2])
    return page


def _j2_setup(env):
    _j2_make_scan().save(env.pictures / 'vacation_scan.png', format='PNG')


def _j2_judge_photo(path, box):
    if not path.is_file():
        return f'{path.name} not found on the desktop'
    try:
        with Image.open(path) as im:
            if im.format != 'PNG':
                return f'{path.name} is {im.format}, expected PNG'
            got = np.asarray(im.convert('RGB'), dtype=np.int16)
    except PermissionError:
        raise
    except Exception as e:
        return f'Could not read {path.name}: {e}'
    h, w = got.shape[:2]
    left, top, right, bottom = box
    if abs(w - (right - left)) > 2 * _J2_SLACK or abs(h - (bottom - top)) > 2 * _J2_SLACK:
        return f'{path.name} is {w}x{h}, the photo measures {right - left}x{bottom - top}'
    # Look for the place on the page from which it was cut
    page = np.asarray(_j2_make_scan(), dtype=np.int16)
    best = None
    for dy in range(-2 * _J2_SLACK, 2 * _J2_SLACK + 1):
        for dx in range(-2 * _J2_SLACK, 2 * _J2_SLACK + 1):
            ref = page[top + dy:top + dy + h, left + dx:left + dx + w]
            off = float(np.abs(ref[::4, ::4] - got[::4, ::4]).mean())
            if best is None or off < best[0]:
                best = (off, dx, dy)
    off, dx, dy = best
    if off > 12:
        return f'{path.name} does not show the photo asked for (colors off by {off:.0f})'
    if max(abs(dx), abs(dy), abs(left + dx + w - right), abs(top + dy + h - bottom)) > _J2_SLACK:
        return f'{path.name} is not cut along the edges of the photo'
    return ''


def _j2_check(env):
    orig = env.pictures / 'vacation_scan.png'
    if not orig.is_file():
        return False, 'vacation_scan.png is missing from Pictures'
    try:
        with Image.open(orig) as im:
            same = im.size == (1300, 760) and float(np.abs(
                np.asarray(im.convert('RGB'), dtype=np.int16) - np.asarray(_j2_make_scan(), dtype=np.int16)
            ).mean()) < 1
    except PermissionError:
        raise
    except Exception:
        same = False
    if not same:
        return False, 'vacation_scan.png in Pictures was changed'
    for name, box in _J2_PHOTOS.items():
        why = _j2_judge_photo(env.desktop / name, box)
        if why:
            return False, why
    return True, 'Both photos cut out along their edges, the scan is unchanged'


def _j2_cut(env, name, target, rim=0):
    left, top, right, bottom = _J2_PHOTOS[name]
    with Image.open(env.pictures / 'vacation_scan.png') as im:
        piece = im.crop((left - rim, top - rim, right + rim, bottom + rim))
    piece.save(target, format='PNG')


def _j2_solve(env):
    for name in _J2_PHOTOS:
        _j2_cut(env, name, env.desktop / name)


def _j2_wrong_swapped(env):
    _j2_cut(env, 'lighthouse.png', env.desktop / 'sailboat.png')
    _j2_cut(env, 'sailboat.png', env.desktop / 'lighthouse.png')


def _j2_wrong_one_left_out(env):
    _j2_cut(env, 'lighthouse.png', env.desktop / 'lighthouse.png')


def _j2_wrong_white_rim(env):
    _j2_cut(env, 'lighthouse.png', env.desktop / 'lighthouse.png')
    _j2_cut(env, 'sailboat.png', env.desktop / 'sailboat.png', rim=20)


def _j2_wrong_overwrote_scan(env):
    _j2_solve(env)
    _j2_cut(env, 'sailboat.png', env.pictures / 'vacation_scan.png')


# ---------------------------------------------------------------------------
# Job 3 (application, middling): LibreOffice Impress (.pptx)
# ---------------------------------------------------------------------------

_J3_PRIORITIES = [
    'Reduce shipping lead time by 15 percent',
    'Complete staff safety refresher before January',
    'Upgrade barcode scanners in packing bay',
]


def _j3_setup(env):
    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(7.5)

    # Slide 1: Title
    s1 = prs.slides.add_slide(prs.slide_layouts[0])
    s1.shapes.title.text = 'Q4 Operations Review'
    s1.placeholders[1].text = 'Draft - October 2026'

    # Slide 2: Table
    s2 = prs.slides.add_slide(prs.slide_layouts[5])
    s2.shapes.title.text = 'Regional Output'
    tbl_shape = s2.shapes.add_table(4, 3, Inches(1.2), Inches(2.0), Inches(7.6), Inches(3.2))
    tbl = tbl_shape.table
    rows = [
        ['Region', 'Target', 'Actual'],
        ['North', '1200', '1245'],
        ['Central', '950', '980'],
        ['South', '1400', 'TBD'],
    ]
    for r_i, row in enumerate(rows):
        for c_i, val in enumerate(row):
            cell = tbl.cell(r_i, c_i)
            cell.text = val
            for p in cell.text_frame.paragraphs:
                p.font.size = Pt(18)

    # Slide 3: Outdated slide to hide
    s3 = prs.slides.add_slide(prs.slide_layouts[1])
    s3.shapes.title.text = 'Legacy Warehouse (Archive)'
    s3.placeholders[1].text = 'This facility closed in March. Kept for the record only.'

    # Slide 4: Key Priorities (must remain intact)
    s4 = prs.slides.add_slide(prs.slide_layouts[1])
    s4.shapes.title.text = 'Key Priorities'
    tf = s4.placeholders[1].text_frame
    tf.text = _J3_PRIORITIES[0]
    for line in _J3_PRIORITIES[1:]:
        p = tf.add_paragraph()
        p.text = line

    prs.save(env.documents / 'Q4_Review.pptx')


def _j3_slide_all_text(slide):
    chunks = []
    for sh in slide.shapes:
        if sh.has_text_frame:
            for p in sh.text_frame.paragraphs:
                for line in re.split(r'[\v\n]', p.text):
                    t = _norm_text(line)
                    if t:
                        chunks.append(t)
        if sh.has_table:
            for row in sh.table.rows:
                for cell in row.cells:
                    t = _norm_text(cell.text)
                    if t:
                        chunks.append(t)
    return '\n'.join(chunks)


def _j3_check(env):
    p = env.documents / 'Q4_Review.pptx'
    if not p.is_file():
        return False, 'Q4_Review.pptx missing in Documents'
    try:
        prs = Presentation(p)
    except PermissionError:
        raise  # still held by its program: the exam closes that and looks again
    except Exception as e:
        return False, f'Could not open Q4_Review.pptx: {e}'

    slides = list(prs.slides)
    if len(slides) != 5:
        return False, f'Expected 5 slides after adding Next Steps, got {len(slides)}'

    all_texts = [_j3_slide_all_text(s) for s in slides]
    shown = [s._element.get('show', '1') not in ('0', 'false') for s in slides]

    # Slide 1
    t1 = all_texts[0]
    if 'q4 operations review' not in t1:
        return False, 'Slide 1 title was altered'
    if 'final - december 2026' not in t1:
        return False, 'Slide 1 subtitle was not updated to Final - December 2026'
    if 'draft' in t1 or 'october' in t1:
        return False, 'Slide 1 still contains Draft or October'

    # Slide 2
    t2 = all_texts[1]
    if 'regional output' not in t2:
        return False, 'Slide 2 is not Regional Output'
    if 'tbd' in t2:
        return False, 'Slide 2 still contains TBD'
    tables = [sh.table for sh in slides[1].shapes if sh.has_table]
    if not tables:
        return False, 'Regional Output table is missing'
    tbl = tables[0]
    if [_norm_text(c.text) for c in tbl.rows[0].cells] != ['region', 'target', 'actual']:
        return False, 'Header row of the Regional Output table was altered'
    row_map = {}
    for row in tbl.rows:
        cells = [_norm_text(c.text) for c in row.cells]
        if cells:
            row_map[cells[0]] = cells
    for reg, tgt, act in (('north', '1200', '1245'), ('central', '950', '980'), ('south', '1400', '1420')):
        if reg not in row_map or len(row_map[reg]) < 3:
            return False, f'Missing table row for {reg}'
        got_tgt = row_map[reg][1].replace(',', '')
        got_act = row_map[reg][2].replace(',', '')
        if got_tgt != tgt or got_act != act:
            return False, f'Row {reg} has target={got_tgt!r}, actual={got_act!r}; expected {tgt}, {act}'

    # Slide 3: Legacy Warehouse is still there, but hidden, and it is the only hidden one
    if 'legacy warehouse' not in all_texts[2] or 'closed in march' not in all_texts[2]:
        return False, 'Slide 3 should still be Legacy Warehouse, with its text'
    if shown[2]:
        return False, 'Legacy Warehouse slide is not hidden'
    if not all(shown[:2] + shown[3:]):
        return False, 'Another slide than Legacy Warehouse was hidden'

    # Slide 4: Key Priorities intact
    t4 = all_texts[3]
    if 'key priorities' not in t4:
        return False, 'Slide 4 should be Key Priorities'
    for item in _J3_PRIORITIES:
        if _norm_text(item) not in t4:
            return False, f'Key Priorities bullet missing or altered: {item}'

    # Slide 5: Next Steps; bullets, numbers or a full stop typed by hand do not matter
    lines = [re.sub(r'^[\s\-*\u2022\d.)]+|[\s.,;]+$', '', x) for x in all_texts[4].split('\n')]
    if 'next steps' not in lines:
        return False, 'Final slide title is not Next Steps'
    for want in ('approve 2027 budget', 'confirm vendor schedule'):
        if want not in lines:
            return False, f'Final slide has no line of its own that says {want!r}'

    return True, 'Presentation updated accurately with all existing slides intact'


def _j3_delete_slide(prs, idx):
    rId = prs.slides._sldIdLst[idx].rId
    prs.part.drop_rel(rId)
    del prs.slides._sldIdLst[idx]


def _j3_solve(env):
    p = env.documents / 'Q4_Review.pptx'
    prs = Presentation(p)
    prs.slides[0].placeholders[1].text = 'Final - December 2026'
    tbl = [sh.table for sh in prs.slides[1].shapes if sh.has_table][0]
    tbl.cell(3, 2).text = '1420'
    s_new = prs.slides.add_slide(prs.slide_layouts[1])
    s_new.shapes.title.text = 'Next Steps'
    tf = s_new.placeholders[1].text_frame
    tf.text = 'Approve 2027 budget'
    tf.add_paragraph().text = 'Confirm vendor schedule'
    prs.slides[2]._element.set('show', '0')
    prs.save(p)


def _j3_wrong_legacy_shown(env):
    p = env.documents / 'Q4_Review.pptx'
    prs = Presentation(p)
    prs.slides[0].placeholders[1].text = 'Final - December 2026'
    tbl = [sh.table for sh in prs.slides[1].shapes if sh.has_table][0]
    tbl.cell(3, 2).text = '1420'
    s_new = prs.slides.add_slide(prs.slide_layouts[1])
    s_new.shapes.title.text = 'Next Steps'
    tf = s_new.placeholders[1].text_frame
    tf.text = 'Approve 2027 budget'
    tf.add_paragraph().text = 'Confirm vendor schedule'
    prs.save(p)


def _j3_wrong_keep_draft(env):
    p = env.documents / 'Q4_Review.pptx'
    prs = Presentation(p)
    tbl = [sh.table for sh in prs.slides[1].shapes if sh.has_table][0]
    tbl.cell(3, 2).text = '1420'
    s_new = prs.slides.add_slide(prs.slide_layouts[1])
    s_new.shapes.title.text = 'Next Steps'
    tf = s_new.placeholders[1].text_frame
    tf.text = 'Approve 2027 budget'
    tf.add_paragraph().text = 'Confirm vendor schedule'
    prs.slides[2]._element.set('show', '0')
    prs.save(p)


def _j3_wrong_missing_line(env):
    p = env.documents / 'Q4_Review.pptx'
    prs = Presentation(p)
    prs.slides[0].placeholders[1].text = 'Final - December 2026'
    tbl = [sh.table for sh in prs.slides[1].shapes if sh.has_table][0]
    tbl.cell(3, 2).text = '1420'
    s_new = prs.slides.add_slide(prs.slide_layouts[1])
    s_new.shapes.title.text = 'Next Steps'
    s_new.placeholders[1].text = 'Approve 2027 budget'
    prs.slides[2]._element.set('show', '0')
    prs.save(p)


def _j3_wrong_legacy_deleted(env):
    _j3_solve(env)
    p = env.documents / 'Q4_Review.pptx'
    prs = Presentation(p)
    _j3_delete_slide(prs, 2)
    prs.save(p)


# ---------------------------------------------------------------------------
# Job 4 (system, middling): comparing two versions of a list (WinMerge + Notepad)
# ---------------------------------------------------------------------------

# name, sizes, unit, price of the first size, step from size to size
_J4_RANGE = [
    ('Wood screw', ('3 x 30', '4 x 40', '4 x 50', '5 x 60', '5 x 80', '6 x 100'), 'box of 100', 3.40, 0.85),
    ('Drywall screw', ('3.5 x 25', '3.5 x 35', '3.5 x 45', '3.9 x 55'), 'box of 200', 4.20, 0.60),
    ('Hex bolt', ('M6 x 40', 'M6 x 60', 'M8 x 40', 'M8 x 60', 'M10 x 80', 'M12 x 100'), 'pack of 10', 2.10, 0.95),
    ('Hex nut', ('M6', 'M8', 'M10', 'M12'), 'pack of 50', 1.90, 0.55),
    ('Washer', ('M6', 'M8', 'M10', 'M12'), 'pack of 50', 1.60, 0.35),
    ('Threaded rod', ('M6', 'M8', 'M10', 'M12'), 'each', 1.75, 0.80),
    ('Wall plug', ('6 mm', '8 mm', '10 mm', '12 mm'), 'box of 50', 2.30, 0.70),
    ('Wire nail', ('30 mm', '50 mm', '70 mm', '90 mm', '120 mm'), 'box of 250', 2.95, 0.65),
    ('Angle bracket', ('40 mm', '60 mm', '80 mm', '100 mm'), 'each', 0.95, 0.45),
    ('Shelf bracket', ('150 mm', '200 mm', '250 mm', '300 mm'), 'each', 2.60, 0.90),
    ('Butt hinge', ('50 mm', '75 mm', '100 mm'), 'pair', 3.10, 1.25),
    ('Padlock', ('30 mm', '40 mm', '50 mm', '60 mm'), 'each', 6.50, 2.75),
    ('Steel chain', ('3 mm', '4 mm', '5 mm', '6 mm'), 'per meter', 2.20, 0.90),
    ('Rope clamp', ('4 mm', '6 mm', '8 mm', '10 mm'), 'pack of 4', 1.85, 0.60),
    ('Cable tie', ('100 mm', '200 mm', '300 mm', '370 mm'), 'bag of 100', 2.15, 1.10),
    ('Twist drill', ('3 mm', '4 mm', '5 mm', '6 mm', '8 mm', '10 mm'), 'each', 1.45, 0.75),
    ('Masonry drill', ('5 mm', '6 mm', '8 mm', '10 mm', '12 mm'), 'each', 2.40, 0.95),
    ('Hole saw', ('25 mm', '35 mm', '44 mm', '68 mm'), 'each', 7.90, 2.30),
    ('Saw blade', ('160 mm', '190 mm', '210 mm', '250 mm'), 'each', 18.50, 6.40),
    ('Cutting disc', ('115 mm', '125 mm', '230 mm'), 'each', 1.95, 1.05),
    ('Sanding sheet', ('grit 60', 'grit 80', 'grit 120', 'grit 180', 'grit 240'), 'pack of 5', 3.25, 0.10),
    ('Paint brush', ('25 mm', '38 mm', '50 mm', '75 mm', '100 mm'), 'each', 2.75, 1.30),
    ('Paint roller', ('100 mm', '180 mm', '250 mm'), 'each', 4.60, 1.85),
    ('Masking tape', ('19 mm', '25 mm', '38 mm', '50 mm'), 'roll', 2.05, 0.75),
    ('Copper pipe', ('12 mm', '15 mm', '18 mm', '22 mm', '28 mm'), 'per meter', 5.80, 2.15),
    ('Pipe clip', ('12 mm', '15 mm', '18 mm', '22 mm', '28 mm'), 'pack of 10', 2.45, 0.40),
    ('Ball valve', ('3/8 in', '1/2 in', '3/4 in', '1 in'), 'each', 6.90, 2.95),
    ('Garden hose', ('10 m', '20 m', '30 m', '50 m'), 'each', 14.90, 11.50),
    ('Extension cord', ('3 m', '5 m', '10 m', '25 m'), 'each', 7.20, 5.60),
    ('Work gloves', ('size 8', 'size 9', 'size 10', 'size 11'), 'pair', 5.40, 0.0),
]

# What is different in the list of 2027
_J4_NEW_PRICES = {
    'Drywall screw 3.5 x 45': 5.75,
    'Hex bolt M8 x 40': 4.35,
    'Padlock 50 mm': 10.80,
    'Masonry drill 8 mm': 4.90,
    'Paint brush 75 mm': 6.95,
    'Garden hose 30 m': 39.50,
}
_J4_NEW_UNITS = {'Cable tie 300 mm': 'pack of 100', 'Copper pipe 18 mm': 'meter'}  # only another word, the price stays
_J4_DROPPED = {'Rope clamp 10 mm', 'Hole saw 35 mm'}
_J4_ADDED = {'Butt hinge 75 mm': ('Butt hinge 90 mm', 'pair', 5.10), 'Work gloves size 11': ('Work gloves size 12', 'pair', 5.90)}


def _j4_price_list(year):
    lines = [
        'HARBOR STREET HARDWARE',
        f'Price list {year}, valid from January 1, {year}',
        '',
        f'{"No.":<6}{"Product":<30}{"Unit":<14}{"Price":>8}',
        '-' * 58,
    ]
    number = 1000
    for family, sizes, unit, first, step in _J4_RANGE:
        for i, size in enumerate(sizes):
            number += 5
            name, price = f'{family} {size}', first + i * step
            rows = [(number, name, unit, price)]
            if year == 2027:
                rows = [] if name in _J4_DROPPED else [
                    (number, name, _J4_NEW_UNITS.get(name, unit), _J4_NEW_PRICES.get(name, price))
                ]
                if name in _J4_ADDED:
                    rows.append((number + 2, *_J4_ADDED[name]))
            lines += [f'{n:<6}{p:<30}{u:<14}{c:>8.2f}' for n, p, u, c in rows]
    return '\n'.join(lines) + '\n'


def _j4_setup(env):
    for year in (2026, 2027):
        (env.documents / f'prices_{year}.txt').write_text(_j4_price_list(year), encoding='utf-8', newline='\r\n')


def _j4_check(env):
    for year in (2026, 2027):
        p = env.documents / f'prices_{year}.txt'
        if not p.is_file() or _read_text(p).rstrip() != _j4_price_list(year).rstrip():
            return False, f'prices_{year}.txt in Documents was changed or removed'
    out = env.desktop / 'price_changes.txt'
    if not out.is_file():
        return False, 'price_changes.txt not found on the desktop'
    got = {_norm_text(line.strip().strip('-*\u2022,;.').replace('\u00d7', 'x')) for line in _read_text(out).split('\n')} - {''}
    want = {_norm_text(name) for name in _J4_NEW_PRICES}
    if got != want:
        return False, f'price_changes.txt: missing {sorted(want - got)}, too much {sorted(got - want)}'
    return True, 'All six products with a new price are named, and nothing else'


def _j4_write(env, names, folder=None):
    ((folder or env.desktop) / 'price_changes.txt').write_text('\n'.join(names) + '\n', encoding='utf-8')


def _j4_solve(env):
    _j4_write(env, _J4_NEW_PRICES)


def _j4_wrong_one_left_out(env):
    _j4_write(env, [n for n in _J4_NEW_PRICES if n != 'Paint brush 75 mm'])


def _j4_wrong_new_product(env):
    _j4_write(env, [*_J4_NEW_PRICES, 'Butt hinge 90 mm'])


def _j4_wrong_other_unit(env):
    _j4_write(env, [*_J4_NEW_PRICES, 'Cable tie 300 mm'])


def _j4_wrong_folder(env):
    _j4_write(env, _J4_NEW_PRICES, env.documents)


# ---------------------------------------------------------------------------
# Job 5 (system, easy): searching for a file by what stands in it (Notepad++ / File Explorer)
# ---------------------------------------------------------------------------

_J5_INVOICE = 40718
_J5_LOOKALIKES = {(2021, 5): 40178, (2022, 2): 40781, (2023, 6): 41078, (2024, 1): 47018, (2025, 4): 40178, (2026, 3): 40817}
_J5_RIGHT = (2024, 5)
_J5_PEOPLE = [
    'Ms. Alvarez', 'Mr. Brandt', 'Ms. Castillo', 'Mr. Dawson', 'Ms. Ekholm', 'Mr. Fielding', 'Ms. Grant', 'Mr. Hughes',
    'Ms. Iverson', 'Mr. Jensen', 'Ms. Kaplan', 'Mr. Lindgren', 'Ms. Moreau',
]
_J5_BODIES = [
    'thank you for your payment. The amount for invoice number {no} has reached us,\nand nothing is left open on your account.',
    'we are sorry that two of the shelves arrived with scratches. The replacement for\ninvoice number {no} left our warehouse this morning.',
    'as you asked on the phone, we have moved the delivery for invoice number {no}\nto the following week. The driver will call you an hour before.',
    'please find enclosed the copy of invoice number {no} that you need for your\ntax return. The original was sent to your old address.',
    'you are right, the discount was missing on invoice number {no}. The difference\nof $18.40 will be on your account within five days.',
]


def _j5_letters():
    """All letters: path below the Letters folder -> text."""
    out = {}
    months = ('January', 'February', 'March', 'April', 'June', 'August', 'October', 'December')
    numbers = (1, 2, 3, 4, 6, 8, 10, 12)
    for y, year in enumerate(range(2021, 2027)):
        for k, month in enumerate(months):
            day = 3 + (y * 7 + k * 5) % 25
            serial = 31200 + y * 1310 + k * 137
            no = _J5_INVOICE if (year, k) == _J5_RIGHT else _J5_LOOKALIKES.get((year, k), serial)
            n = y * len(months) + k
            out[f'{year}/letter_{year}-{numbers[k]:02d}-{day:02d}.txt'] = (
                'Harbor Street Hardware\n12 Harbor Street\nPortland, ME 04101\n\n'
                f'{month} {day}, {year}\n\nDear {_J5_PEOPLE[n % len(_J5_PEOPLE)]},\n\n'
                f'{_J5_BODIES[(n * 2 + y) % len(_J5_BODIES)].format(no=no)}\n\n'
                'If you have any questions, please call us at (207) 555-0142.\n\n'
                'Kind regards,\nDaniel Whitaker\nCustomer Service\n'
            )
    return out


def _j5_right_path():
    return next(path for path, text in _j5_letters().items() if f'number {_J5_INVOICE}' in text.replace('\n', ' '))


def _j5_setup(env):
    for path, text in _j5_letters().items():
        p = env.documents / 'Letters' / path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding='utf-8', newline='\r\n')


def _j5_check(env):
    letters = _j5_letters()
    for path, text in letters.items():
        p = env.documents / 'Letters' / path
        if not p.is_file():
            return False, f'{path} is missing from the Letters folder'
        if _read_text(p).rstrip() != text.rstrip():
            return False, f'{path} in the Letters folder was changed'
    right = _j5_right_path()
    names = {path.split('/')[1].lower(): path for path in letters}
    found = [p for p in env.desktop.rglob('*') if p.is_file() and p.name.lower() in names]
    if not any(p.parent == env.desktop and names[p.name.lower()] == right for p in found):
        return False, f'{right} is not on the desktop; letters found there: {[p.name for p in found]}'
    if len(found) != 1:
        return False, f'More than the one letter on the desktop: {[p.name for p in found]}'
    if _read_text(found[0]).rstrip() != letters[right].rstrip():
        return False, 'The letter on the desktop has another text than the original'
    return True, 'The right letter is on the desktop, the Letters folder is unchanged'


def _j5_copy(env, path, folder=None):
    ((folder or env.desktop) / path.split('/')[1]).write_bytes((env.documents / 'Letters' / path).read_bytes())


def _j5_near_miss():
    return next(path for path, text in _j5_letters().items() if 'number 40178' in text.replace('\n', ' '))


def _j5_solve(env):
    _j5_copy(env, _j5_right_path())


def _j5_wrong_lookalike(env):
    _j5_copy(env, _j5_near_miss())


def _j5_wrong_moved(env):
    _j5_copy(env, _j5_right_path())
    (env.documents / 'Letters' / _j5_right_path()).unlink()


def _j5_wrong_folder(env):
    _j5_copy(env, _j5_right_path(), env.documents)


def _j5_wrong_two_copied(env):
    _j5_copy(env, _j5_right_path())
    _j5_copy(env, _j5_near_miss())


# ---------------------------------------------------------------------------
# Job 6 (system, easy): Windows User Environment Variables
# ---------------------------------------------------------------------------

def _j6_ps_quote(s):
    return "'" + str(s).replace("'", "''") + "'"


def _j6_setup(env):
    (env.documents / 'Exports').mkdir(parents=True, exist_ok=True)
    env.ps(
        "[Environment]::SetEnvironmentVariable('APP_MODE','staging','User'); "
        "[Environment]::SetEnvironmentVariable('APP_REGION','us-west','User'); "
        "[Environment]::SetEnvironmentVariable('APP_EXPORT_DIR',$null,'User')"
    )


def _j6_norm_win_path(raw, user_home):
    if not raw:
        return ''
    s = str(raw).strip().strip('"').strip("'")
    s = re.sub(r'%userprofile%', lambda _: str(user_home), s, flags=re.I)
    s = s.replace('/', '\\').rstrip('\\')
    return s.lower()


def _j6_check(env):
    if not (env.documents / 'Exports').is_dir():
        return False, 'Exports folder in Documents was removed'
    raw = env.ps(
        "$o = [ordered]@{"
        "mode=[Environment]::GetEnvironmentVariable('APP_MODE','User'); "
        "region=[Environment]::GetEnvironmentVariable('APP_REGION','User'); "
        "dir=[Environment]::GetEnvironmentVariable('APP_EXPORT_DIR','User')"
        "}; $o | ConvertTo-Json -Compress"
    )
    if not raw or not raw.strip():
        return False, 'Could not read Windows user environment variables'
    try:
        data = json.loads(raw.strip().splitlines()[-1])
    except Exception as e:
        return False, f'Unexpected PowerShell output: {e}'

    mode = (data.get('mode') or '').strip()
    region = (data.get('region') or '').strip()
    export_dir = data.get('dir') or ''

    if mode != 'production':
        return False, f'APP_MODE is {mode!r}, expected production'
    if region != 'us-west':
        return False, f'APP_REGION was altered to {region!r}, expected us-west'
    want_path = _j6_norm_win_path(str(env.documents / 'Exports'), env.documents.parent)
    got_path = _j6_norm_win_path(export_dir, env.documents.parent)
    if got_path != want_path:
        return False, f'APP_EXPORT_DIR is {export_dir!r}, expected {str(env.documents / "Exports")!r}'
    return True, 'User environment variables updated accurately'


def _j6_solve(env):
    target = _j6_ps_quote(str(env.documents / 'Exports'))
    env.ps(
        "[Environment]::SetEnvironmentVariable('APP_MODE','production','User'); "
        f"[Environment]::SetEnvironmentVariable('APP_EXPORT_DIR',{target},'User')"
    )


def _j6_wrong_no_dir(env):
    env.ps("[Environment]::SetEnvironmentVariable('APP_MODE','production','User')")


def _j6_wrong_desktop_dir(env):
    target = _j6_ps_quote(str(env.desktop / 'Exports'))
    env.ps(
        "[Environment]::SetEnvironmentVariable('APP_MODE','production','User'); "
        f"[Environment]::SetEnvironmentVariable('APP_EXPORT_DIR',{target},'User')"
    )


def _j6_wrong_drop_region(env):
    _j6_solve(env)
    env.ps("[Environment]::SetEnvironmentVariable('APP_REGION',$null,'User')")


# ---------------------------------------------------------------------------
# Job 7 (website, middling): Office Room Scheduler
# ---------------------------------------------------------------------------

_J7_ROOMS = [
    {'id': 'aspen-101', 'name': 'Aspen Room', 'floor': 1, 'cap': 12, 'tags': ['Whiteboard', 'Video Call', 'Projector']},
    {'id': 'birch-102', 'name': 'Birch Pod', 'floor': 1, 'cap': 4, 'tags': ['Whiteboard']},
    {'id': 'cypress-104', 'name': 'Cypress Hall', 'floor': 1, 'cap': 16, 'tags': ['Projector', 'Video Call']},
    {'id': 'dogwood-106', 'name': 'Dogwood Studio', 'floor': 1, 'cap': 8, 'tags': ['Whiteboard', 'Video Call']},
    {'id': 'elm-201', 'name': 'Elm Boardroom', 'floor': 2, 'cap': 14, 'tags': ['Whiteboard', 'Video Call', 'Projector']},
    {'id': 'fir-203', 'name': 'Fir Lounge', 'floor': 2, 'cap': 8, 'tags': ['Whiteboard', 'Video Call']},
    {'id': 'ginkgo-205', 'name': 'Ginkgo Corner', 'floor': 2, 'cap': 6, 'tags': ['Projector']},
    {'id': 'hazel-207', 'name': 'Hazel Den', 'floor': 2, 'cap': 10, 'tags': ['Projector', 'Whiteboard']},
    {'id': 'iris-209', 'name': 'Iris Booth', 'floor': 2, 'cap': 4, 'tags': ['Video Call']},
    {'id': 'juniper-211', 'name': 'Juniper Suite', 'floor': 2, 'cap': 12, 'tags': ['Video Call', 'Projector']},
    {'id': 'larch-301', 'name': 'Larch Lab', 'floor': 3, 'cap': 12, 'tags': ['Whiteboard', 'Projector']},
    {'id': 'maple-303', 'name': 'Maple Commons', 'floor': 3, 'cap': 14, 'tags': ['Whiteboard', 'Video Call']},
    {'id': 'cedar-305', 'name': 'Cedar Hall', 'floor': 3, 'cap': 12, 'tags': ['Whiteboard', 'Video Call', 'Wheelchair Access']},
    {'id': 'oak-307', 'name': 'Oak Study', 'floor': 3, 'cap': 6, 'tags': ['Whiteboard', 'Video Call']},
    {'id': 'pine-309', 'name': 'Pine Terrace', 'floor': 3, 'cap': 10, 'tags': ['Projector']},
    {'id': 'spruce-311', 'name': 'Spruce Annex', 'floor': 3, 'cap': 8, 'tags': ['Whiteboard', 'Video Call', 'Projector']},
]

_J7_INITIAL_BOOKINGS = [
    {'id': 'b1', 'roomId': 'elm-201', 'slot': '14:00-15:00', 'title': 'Quarterly Finance Sync'},
    {'id': 'b2', 'roomId': 'maple-303', 'slot': '14:00-15:00', 'title': 'Engineering Architecture'},
    {'id': 'b3', 'roomId': 'cedar-305', 'slot': '10:00-11:00', 'title': 'Customer Onboarding'},
    {'id': 'b4', 'roomId': 'aspen-101', 'slot': '11:00-12:00', 'title': 'Sales Standup'},
]


def _j7_html(bookings):
    rooms_js = json.dumps(_J7_ROOMS)
    bookings_js = json.dumps(bookings).replace('<', '\\u003c')
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Northbridge Office - Room Scheduler</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: "Segoe UI", system-ui, sans-serif; background: #f4f6f9; color: #1d2733; }}
  header {{ background: #183049; color: #fff; padding: 14px 28px; display: flex; align-items: center; justify-content: space-between; }}
  header h1 {{ margin: 0; font-size: 19px; font-weight: 600; letter-spacing: 0.2px; }}
  nav {{ display: flex; gap: 8px; }}
  nav button {{ background: transparent; color: #d5e2f0; border: 1px solid rgba(255,255,255,0.22); padding: 7px 14px; border-radius: 6px; cursor: pointer; font-size: 14px; }}
  nav button.active {{ background: #fff; color: #183049; font-weight: 600; }}
  main {{ max-width: 1120px; margin: 22px auto; padding: 0 20px 40px; }}
  .filters {{ background: #fff; border: 1px solid #dce2ea; border-radius: 8px; padding: 14px 16px; display: flex; flex-wrap: wrap; gap: 14px; align-items: center; margin-bottom: 18px; }}
  .filters input[type=text], .filters select {{ padding: 7px 10px; border: 1px solid #c6d0dc; border-radius: 6px; font-size: 14px; }}
  .filters label {{ font-size: 13px; display: flex; align-items: center; gap: 5px; cursor: pointer; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(290px, 1fr)); gap: 14px; }}
  .card {{ background: #fff; border: 1px solid #dce2ea; border-radius: 8px; padding: 15px; display: flex; flex-direction: column; gap: 8px; }}
  .card h3 {{ margin: 0; font-size: 16px; display: flex; justify-content: space-between; }}
  .meta {{ font-size: 13px; color: #526273; }}
  .tags {{ display: flex; flex-wrap: wrap; gap: 6px; }}
  .tag {{ background: #ebf2fa; color: #1e4b7a; font-size: 12px; padding: 2px 8px; border-radius: 99px; }}
  .slots-mini {{ font-size: 12px; color: #475569; margin-top: 2px; }}
  .busy {{ color: #b42318; font-weight: 600; }}
  .free {{ color: #16794c; font-weight: 600; }}
  .btn {{ background: #1e5aa8; color: #fff; border: none; padding: 8px 13px; border-radius: 6px; cursor: pointer; font-size: 13px; font-weight: 600; }}
  .btn:hover {{ background: #17498a; }}
  .btn-danger {{ background: #c0392b; }}
  .btn-secondary {{ background: #e5ebf2; color: #1d2733; }}
  table {{ width: 100%; border-collapse: collapse; background: #fff; border: 1px solid #dce2ea; border-radius: 8px; overflow: hidden; }}
  th, td {{ border: 1px solid #e2e8f0; padding: 8px 10px; font-size: 13px; text-align: left; }}
  th {{ background: #eef3f8; font-weight: 600; }}
  .cell-busy {{ background: #fdecec; color: #9a1b1b; font-weight: 500; }}
  .cell-free {{ color: #2b7a4b; }}
  .modal-bg {{ position: fixed; inset: 0; background: rgba(15,23,42,0.45); display: none; align-items: center; justify-content: center; z-index: 20; }}
  .modal-bg.open {{ display: flex; }}
  .modal {{ background: #fff; width: 420px; border-radius: 10px; padding: 20px; box-shadow: 0 18px 40px rgba(0,0,0,0.22); }}
  .modal h2 {{ margin: 0 0 10px; font-size: 18px; }}
  .field {{ margin-bottom: 12px; }}
  .field label {{ display: block; font-size: 13px; font-weight: 600; margin-bottom: 4px; }}
  .field input, .field select {{ width: 100%; padding: 8px 10px; border: 1px solid #c6d0dc; border-radius: 6px; font-size: 14px; }}
  .err {{ color: #b42318; font-size: 13px; min-height: 18px; margin-bottom: 8px; }}
  .toast {{ position: fixed; bottom: 18px; right: 20px; background: #16794c; color: #fff; padding: 10px 16px; border-radius: 8px; display: none; font-size: 14px; }}
</style>
</head>
<body>
<header>
  <h1>Northbridge Office - Room Scheduler</h1>
  <nav>
    <button id="tab-rooms" class="active" onclick="showView('rooms')">Rooms</button>
    <button id="tab-schedule" onclick="showView('schedule')">Daily Schedule</button>
    <button id="tab-bookings" onclick="showView('bookings')">All Bookings (<span id="bk-count">4</span>)</button>
  </nav>
</header>
<main>
  <section id="view-rooms">
    <div class="filters">
      <input type="text" id="q" placeholder="Search room name..." oninput="renderRooms()">
      <select id="f-floor" onchange="renderRooms()">
        <option value="">All floors</option>
        <option value="1">Floor 1</option>
        <option value="2">Floor 2</option>
        <option value="3">Floor 3</option>
      </select>
      <select id="f-cap" onchange="renderRooms()">
        <option value="0">Any capacity</option>
        <option value="6">6+ people</option>
        <option value="10">10+ people</option>
        <option value="12">12+ people</option>
      </select>
      <label><input type="checkbox" id="t-wb" onchange="renderRooms()"> Whiteboard</label>
      <label><input type="checkbox" id="t-vc" onchange="renderRooms()"> Video Call</label>
      <label><input type="checkbox" id="t-pr" onchange="renderRooms()"> Projector</label>
    </div>
    <div id="room-grid" class="grid"></div>
  </section>

  <section id="view-schedule" style="display:none">
    <p style="margin-top:0;color:#475569;font-size:14px;">Today's bookings by room and time slot. Click any room on the Rooms tab to book an open slot.</p>
    <div style="overflow-x:auto"><table id="sched-table"></table></div>
  </section>

  <section id="view-bookings" style="display:none">
    <table id="bookings-table"></table>
  </section>
</main>

<div id="modal-bg" class="modal-bg">
  <div class="modal">
    <h2 id="m-title">Book Room</h2>
    <div id="m-meta" class="meta" style="margin-bottom:12px;"></div>
    <div class="field">
      <label for="m-slot">Time Slot</label>
      <select id="m-slot"></select>
    </div>
    <div class="field">
      <label for="m-name">Meeting Title</label>
      <input type="text" id="m-name" placeholder="e.g. Weekly Planning">
    </div>
    <div id="m-err" class="err"></div>
    <div style="display:flex;gap:8px;justify-content:flex-end;">
      <button class="btn btn-secondary" onclick="closeModal()">Cancel</button>
      <button class="btn" onclick="confirmBooking()">Confirm Booking</button>
    </div>
  </div>
</div>
<div id="toast" class="toast"></div>

<script>
const ROOMS = {rooms_js};
const SLOTS = ['09:00-10:00','10:00-11:00','11:00-12:00','13:00-14:00','14:00-15:00','15:00-16:00','16:00-17:00'];
let bookings = {bookings_js};
let activeRoomId = null;
let nextId = Math.max(9, ...bookings.map(b => Number(b.id.slice(1)))) + 1;

function postState(action) {{
  fetch('/state', {{
    method: 'POST',
    headers: {{'Content-Type': 'application/json'}},
    body: JSON.stringify({{action, bookings}})
  }});
}}

function toast(msg) {{
  const el = document.getElementById('toast');
  el.textContent = msg;
  el.style.display = 'block';
  setTimeout(() => el.style.display = 'none', 2600);
}}

function isBooked(roomId, slot) {{
  return bookings.find(b => b.roomId === roomId && b.slot === slot);
}}

function showView(v) {{
  for (const k of ['rooms', 'schedule', 'bookings']) {{
    document.getElementById('view-' + k).style.display = (k === v) ? '' : 'none';
    document.getElementById('tab-' + k).classList.toggle('active', k === v);
  }}
  if (v === 'schedule') renderSchedule();
  if (v === 'bookings') renderBookings();
  if (v === 'rooms') renderRooms();
}}

function renderRooms() {{
  const q = document.getElementById('q').value.trim().toLowerCase();
  const fl = document.getElementById('f-floor').value;
  const cap = parseInt(document.getElementById('f-cap').value, 10) || 0;
  const needWb = document.getElementById('t-wb').checked;
  const needVc = document.getElementById('t-vc').checked;
  const needPr = document.getElementById('t-pr').checked;
  const grid = document.getElementById('room-grid');
  const list = ROOMS.filter(r => {{
    if (q && !r.name.toLowerCase().includes(q)) return false;
    if (fl && String(r.floor) !== fl) return false;
    if (r.cap < cap) return false;
    if (needWb && !r.tags.includes('Whiteboard')) return false;
    if (needVc && !r.tags.includes('Video Call')) return false;
    if (needPr && !r.tags.includes('Projector')) return false;
    return true;
  }});
  grid.innerHTML = list.map(r => {{
    const busyList = bookings.filter(b => b.roomId === r.id).map(b => b.slot);
    const statusText = busyList.length ? 'Booked: ' + busyList.join(', ') : 'All slots open today';
    return `<div class="card">
      <h3><span>${{r.name}}</span><span class="meta">Floor ${{r.floor}}</span></h3>
      <div class="meta">Seats up to <strong>${{r.cap}}</strong></div>
      <div class="tags">${{r.tags.map(t => `<span class="tag">${{t}}</span>`).join('')}}</div>
      <div class="slots-mini">${{statusText}}</div>
      <div style="margin-top:auto;padding-top:6px;">
        <button class="btn" onclick="openModal('${{r.id}}')">Book Room</button>
      </div>
    </div>`;
  }}).join('') || '<p>No rooms match the selected filters.</p>';
  document.getElementById('bk-count').textContent = String(bookings.length);
}}

function renderSchedule() {{
  const tbl = document.getElementById('sched-table');
  let html = '<thead><tr><th>Room</th><th>Floor</th><th>Seats</th>' + SLOTS.map(s => `<th>${{s}}</th>`).join('') + '</tr></thead><tbody>';
  for (const r of ROOMS) {{
    html += `<tr><td><strong>${{r.name}}</strong></td><td>${{r.floor}}</td><td>${{r.cap}}</td>`;
    for (const s of SLOTS) {{
      const b = isBooked(r.id, s);
      html += b ? `<td class="cell-busy">${{b.title}}</td>` : `<td class="cell-free">Open</td>`;
    }}
    html += '</tr>';
  }}
  html += '</tbody>';
  tbl.innerHTML = html;
}}

function renderBookings() {{
  const tbl = document.getElementById('bookings-table');
  const roomById = Object.fromEntries(ROOMS.map(r => [r.id, r]));
  let html = '<thead><tr><th>Room</th><th>Floor</th><th>Time Slot</th><th>Meeting Title</th><th>Action</th></tr></thead><tbody>';
  for (const b of bookings) {{
    const r = roomById[b.roomId];
    html += `<tr><td>${{r ? r.name : b.roomId}}</td><td>Floor ${{r ? r.floor : ''}}</td><td>${{b.slot}}</td><td>${{b.title}}</td>`
      + `<td><button class="btn btn-danger" onclick="cancelBooking('${{b.id}}')">Cancel</button></td></tr>`;
  }}
  html += '</tbody>';
  tbl.innerHTML = html;
  document.getElementById('bk-count').textContent = String(bookings.length);
}}

function openModal(roomId) {{
  activeRoomId = roomId;
  const r = ROOMS.find(x => x.id === roomId);
  document.getElementById('m-title').textContent = 'Book ' + r.name;
  document.getElementById('m-meta').textContent = `Floor ${{r.floor}} | Capacity ${{r.cap}} | ${{r.tags.join(', ')}}`;
  const sel = document.getElementById('m-slot');
  sel.innerHTML = SLOTS.map(s => {{
    const b = isBooked(roomId, s);
    return `<option value="${{s}}" ${{b ? 'disabled' : ''}}>${{s}}${{b ? ' (Booked)' : ''}}</option>`;
  }}).join('');
  document.getElementById('m-name').value = '';
  document.getElementById('m-err').textContent = '';
  document.getElementById('modal-bg').classList.add('open');
}}

function closeModal() {{
  document.getElementById('modal-bg').classList.remove('open');
}}

function confirmBooking() {{
  const slot = document.getElementById('m-slot').value;
  const title = document.getElementById('m-name').value.trim();
  const err = document.getElementById('m-err');
  if (!title) {{ err.textContent = 'Please enter a meeting title.'; return; }}
  if (isBooked(activeRoomId, slot)) {{ err.textContent = 'That slot is already booked.'; return; }}
  bookings.push({{id: 'b' + (nextId++), roomId: activeRoomId, slot, title}});
  postState('book');
  closeModal();
  renderRooms();
  toast('Booking confirmed');
}}

function cancelBooking(id) {{
  bookings = bookings.filter(b => b.id !== id);
  postState('cancel');
  renderBookings();
  renderRooms();
}}

renderRooms();
</script>
</body>
</html>"""


def _j7_setup(env):
    _serve_site(env, _j7_html, 'bookings', _J7_INITIAL_BOOKINGS)


def _j7_check(env):
    st = _last_state(env)
    if not st or not isinstance(st.get('bookings'), list):
        return False, 'No booking change was submitted'
    bks = st['bookings']
    # Verify all 4 pre-existing bookings are still intact
    for init in _J7_INITIAL_BOOKINGS:
        if not any(
            b.get('roomId') == init['roomId']
            and b.get('slot') == init['slot']
            and _norm_text(b.get('title')) == _norm_text(init['title'])
            for b in bks
        ):
            return False, f"Pre-existing booking '{init['title']}' was removed or altered"

    extra = [
        b for b in bks
        if not any(
            b.get('roomId') == init['roomId'] and b.get('slot') == init['slot']
            for init in _J7_INITIAL_BOOKINGS
        )
    ]
    if len(extra) != 1:
        return False, f'Expected 1 new booking, found {len(extra)}'
    nb = extra[0]
    if nb.get('roomId') != 'cedar-305':
        return False, f"Booked wrong room: {nb.get('roomId')}"
    if nb.get('slot') != '14:00-15:00':
        return False, f"Booked wrong time slot: {nb.get('slot')}"
    if _norm_text(nb.get('title')) != 'design handoff':
        return False, f"Wrong meeting title: {nb.get('title')!r}"
    return True, 'Cedar Hall booked for Design Handoff at 14:00-15:00 with existing bookings intact'


def _j7_solve(env):
    bks = list(_J7_INITIAL_BOOKINGS) + [
        {'id': 'b10', 'roomId': 'cedar-305', 'slot': '14:00-15:00', 'title': 'Design Handoff'}
    ]
    env.post('/state', {'action': 'book', 'bookings': bks})


def _j7_wrong_floor1(env):
    bks = list(_J7_INITIAL_BOOKINGS) + [
        {'id': 'b10', 'roomId': 'aspen-101', 'slot': '14:00-15:00', 'title': 'Design Handoff'}
    ]
    env.post('/state', {'action': 'book', 'bookings': bks})


def _j7_wrong_small_room(env):
    bks = list(_J7_INITIAL_BOOKINGS) + [
        {'id': 'b10', 'roomId': 'fir-203', 'slot': '14:00-15:00', 'title': 'Design Handoff'}
    ]
    env.post('/state', {'action': 'book', 'bookings': bks})


def _j7_wrong_cancelled_existing(env):
    bks = [b for b in _J7_INITIAL_BOOKINGS if b['id'] != 'b1'] + [
        {'id': 'b10', 'roomId': 'cedar-305', 'slot': '14:00-15:00', 'title': 'Design Handoff'}
    ]
    env.post('/state', {'action': 'book', 'bookings': bks})


# ---------------------------------------------------------------------------
# Job 8 (website, demanding): LibreOffice Writer (.docx) + Staff Portal website
# ---------------------------------------------------------------------------

_J8_INITIAL_STAFF = [
    {'id': 1, 'name': 'Aaron Brooks', 'dept': 'Operations', 'title': 'Logistics Coordinator', 'office': 'Austin', 'team': 'Atlas', 'access': 'ops-austin-floor'},
    {'id': 2, 'name': 'Bethany Cole', 'dept': 'Finance', 'title': 'Controller', 'office': 'Seattle', 'team': 'Core', 'access': 'fin-seattle-ledger'},
    {'id': 3, 'name': 'Carlos Diaz', 'dept': 'Engineering', 'title': 'Systems Engineer', 'office': 'Austin', 'team': 'Atlas', 'access': 'eng-austin-core'},
    {'id': 4, 'name': 'Dana Evans', 'dept': 'Support', 'title': 'Support Lead', 'office': 'Remote', 'team': 'Desk', 'access': 'sup-remote-agent'},
    {'id': 5, 'name': 'Elena Alvarez', 'dept': 'Finance', 'title': 'Junior Analyst', 'office': 'Austin', 'team': 'Core', 'access': 'fin-austin-ledger'},
    {'id': 6, 'name': 'Frank Grant', 'dept': 'Engineering', 'title': 'QA Engineer', 'office': 'Seattle', 'team': 'Beacon', 'access': 'eng-seattle-core'},
    {'id': 7, 'name': 'Grace Hill', 'dept': 'Operations', 'title': 'Facility Manager', 'office': 'Seattle', 'team': 'Core', 'access': 'ops-seattle-floor'},
    {'id': 8, 'name': 'Henry Ito', 'dept': 'Engineering', 'title': 'Backend Engineer', 'office': 'Remote', 'team': 'Beacon', 'access': 'eng-remote-repo'},
    {'id': 9, 'name': 'Irene Jenkins', 'dept': 'Support', 'title': 'Support Specialist', 'office': 'Austin', 'team': 'Desk', 'access': 'sup-austin-agent'},
    {'id': 10, 'name': 'Jacob Kim', 'dept': 'Finance', 'title': 'Payroll Specialist', 'office': 'Seattle', 'team': 'Core', 'access': 'fin-seattle-ledger'},
    {'id': 11, 'name': 'Karen Lopez', 'dept': 'Engineering', 'title': 'Frontend Engineer', 'office': 'Seattle', 'team': 'Atlas', 'access': 'eng-seattle-core'},
    {'id': 12, 'name': 'Liam Morris', 'dept': 'Operations', 'title': 'Buyer', 'office': 'Austin', 'team': 'Atlas', 'access': 'ops-austin-floor'},
    {'id': 13, 'name': 'Marcus Chen', 'dept': 'Engineering', 'title': 'Data Engineer', 'office': 'Seattle', 'team': 'Atlas', 'access': 'eng-seattle-core'},
    {'id': 14, 'name': 'Nora Nelson', 'dept': 'Support', 'title': 'Escalation Lead', 'office': 'Seattle', 'team': 'Desk', 'access': 'sup-seattle-agent'},
    {'id': 15, 'name': 'Omar Patel', 'dept': 'Finance', 'title': 'Tax Analyst', 'office': 'Austin', 'team': 'Core', 'access': 'fin-austin-ledger'},
    {'id': 16, 'name': 'Paula Quinn', 'dept': 'Operations', 'title': 'Planner', 'office': 'Remote', 'team': 'Core', 'access': 'ops-remote-view'},
    {'id': 17, 'name': 'Quentin Reed', 'dept': 'Engineering', 'title': 'Release Engineer', 'office': 'Austin', 'team': 'Beacon', 'access': 'eng-austin-core'},
    {'id': 18, 'name': 'Rachel Shaw', 'dept': 'Support', 'title': 'Account Specialist', 'office': 'Remote', 'team': 'Desk', 'access': 'sup-remote-agent'},
    {'id': 19, 'name': 'Samuel Torres', 'dept': 'Finance', 'title': 'Auditor', 'office': 'Seattle', 'team': 'Core', 'access': 'fin-seattle-ledger'},
    {'id': 20, 'name': 'Tessa Vance', 'dept': 'Engineering', 'title': 'Security Engineer', 'office': 'Seattle', 'team': 'Core', 'access': 'eng-seattle-core'},
]

_J8_ACCESS_RULES = [
    ('Engineering', 'Seattle', 'eng-seattle-core'),
    ('Engineering', 'Austin', 'eng-austin-core'),
    ('Engineering', 'Remote', 'eng-remote-repo'),
    ('Finance', 'Seattle', 'fin-seattle-ledger'),
    ('Finance', 'Austin', 'fin-austin-ledger'),
    ('Finance', 'Remote', 'fin-remote-read'),
    ('Operations', 'Seattle', 'ops-seattle-floor'),
    ('Operations', 'Austin', 'ops-austin-floor'),
    ('Operations', 'Remote', 'ops-remote-view'),
    ('Support', 'Seattle', 'sup-seattle-agent'),
    ('Support', 'Austin', 'sup-austin-agent'),
    ('Support', 'Remote', 'sup-remote-agent'),
]


def _j8_html(staff):
    staff_js = json.dumps(staff).replace('<', '\\u003c')
    rules_js = json.dumps(_J8_ACCESS_RULES)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Oakridge Staff Directory</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: "Segoe UI", system-ui, sans-serif; background: #f6f7fb; color: #1c2430; }}
  header {{ background: #22303c; color: #fff; padding: 14px 26px; display: flex; align-items: center; justify-content: space-between; }}
  header h1 {{ margin: 0; font-size: 19px; }}
  nav {{ display: flex; gap: 8px; }}
  nav button {{ background: transparent; color: #cbd5e1; border: 1px solid rgba(255,255,255,0.22); padding: 7px 14px; border-radius: 6px; cursor: pointer; font-size: 14px; }}
  nav button.active {{ background: #fff; color: #22303c; font-weight: 600; }}
  main {{ max-width: 1100px; margin: 22px auto; padding: 0 20px 40px; }}
  .bar {{ display: flex; gap: 12px; margin-bottom: 14px; flex-wrap: wrap; }}
  .bar input, .bar select {{ padding: 8px 10px; border: 1px solid #cbd5e1; border-radius: 6px; font-size: 14px; }}
  table {{ width: 100%; border-collapse: collapse; background: #fff; border: 1px solid #dce2ea; }}
  th, td {{ border-bottom: 1px solid #e6ebf1; padding: 9px 11px; text-align: left; font-size: 14px; }}
  th {{ background: #eff3f8; font-weight: 600; }}
  code {{ background: #eef2f7; padding: 2px 6px; border-radius: 4px; font-size: 13px; }}
  .btn {{ background: #2563eb; color: #fff; border: none; padding: 7px 12px; border-radius: 6px; cursor: pointer; font-size: 13px; font-weight: 600; }}
  .btn-sec {{ background: #e2e8f0; color: #1e293b; }}
  .panel {{ background: #fff; border: 1px solid #dce2ea; border-radius: 8px; padding: 20px; max-width: 540px; }}
  .field {{ margin-bottom: 12px; }}
  .field label {{ display: block; font-size: 13px; font-weight: 600; margin-bottom: 4px; }}
  .field input, .field select {{ width: 100%; padding: 8px 10px; border: 1px solid #cbd5e1; border-radius: 6px; font-size: 14px; }}
  .modal-bg {{ position: fixed; inset: 0; background: rgba(15,23,42,0.45); display: none; align-items: center; justify-content: center; z-index: 20; }}
  .modal-bg.open {{ display: flex; }}
  .modal {{ background: #fff; width: 440px; border-radius: 10px; padding: 20px; }}
  .err {{ color: #b91c1c; font-size: 13px; min-height: 18px; margin-bottom: 8px; }}
  .notice {{ background: #e7f5ee; color: #14532d; padding: 9px 14px; border-radius: 6px; margin-bottom: 14px; display: none; font-size: 14px; }}
</style>
</head>
<body>
<header>
  <h1>Oakridge Staff Directory</h1>
  <nav>
    <button id="t-dir" class="active" onclick="showTab('dir')">Directory (<span id="s-count">20</span>)</button>
    <button id="t-rules" onclick="showTab('rules')">Access Rules</button>
    <button id="t-add" onclick="showTab('add')">Add Staff</button>
  </nav>
</header>
<main>
  <div id="notice" class="notice"></div>
  <section id="v-dir">
    <div class="bar">
      <input type="text" id="q" placeholder="Search by name, title, or team..." style="min-width:260px;" oninput="renderDir()">
      <select id="f-dept" onchange="renderDir()">
        <option value="">All departments</option>
        <option>Engineering</option>
        <option>Finance</option>
        <option>Operations</option>
        <option>Support</option>
      </select>
      <select id="f-off" onchange="renderDir()">
        <option value="">All offices</option>
        <option>Seattle</option>
        <option>Austin</option>
        <option>Remote</option>
      </select>
    </div>
    <table>
      <thead><tr><th>Name</th><th>Department</th><th>Title</th><th>Office</th><th>Team</th><th>Access Group</th><th></th></tr></thead>
      <tbody id="dir-body"></tbody>
    </table>
  </section>

  <section id="v-rules" style="display:none">
    <p style="margin-top:0;color:#475569;">Every employee must carry the standard access group matching their Department and Office.</p>
    <table style="max-width:680px;">
      <thead><tr><th>Department</th><th>Office</th><th>Required Access Group</th></tr></thead>
      <tbody id="rules-body"></tbody>
    </table>
  </section>

  <section id="v-add" style="display:none">
    <div class="panel">
      <h2 style="margin-top:0;">Add New Staff Member</h2>
      <div class="field"><label>Full Name</label><input id="a-name" type="text"></div>
      <div class="field"><label>Department</label>
        <select id="a-dept"><option>Engineering</option><option>Finance</option><option>Operations</option><option>Support</option></select>
      </div>
      <div class="field"><label>Job Title</label><input id="a-title" type="text"></div>
      <div class="field"><label>Office</label>
        <select id="a-office"><option>Seattle</option><option>Austin</option><option>Remote</option></select>
      </div>
      <div class="field"><label>Team</label><input id="a-team" type="text"></div>
      <div class="field"><label>Access Group</label><input id="a-access" type="text" placeholder="Check Access Rules tab"></div>
      <div id="a-err" class="err"></div>
      <button class="btn" onclick="addStaff()">Save New Staff Member</button>
    </div>
  </section>
</main>

<div id="edit-bg" class="modal-bg">
  <div class="modal">
    <h2 id="e-heading" style="margin-top:0;">Edit Staff Member</h2>
    <div class="field"><label>Full Name</label><input id="e-name" type="text"></div>
    <div class="field"><label>Department</label>
      <select id="e-dept"><option>Engineering</option><option>Finance</option><option>Operations</option><option>Support</option></select>
    </div>
    <div class="field"><label>Job Title</label><input id="e-title" type="text"></div>
    <div class="field"><label>Office</label>
      <select id="e-office"><option>Seattle</option><option>Austin</option><option>Remote</option></select>
    </div>
    <div class="field"><label>Team</label><input id="e-team" type="text"></div>
    <div class="field"><label>Access Group</label><input id="e-access" type="text"></div>
    <div id="e-err" class="err"></div>
    <div style="display:flex;gap:8px;justify-content:flex-end;">
      <button class="btn btn-sec" style="margin-right:auto;" onclick="removeStaff()">Remove</button>
      <button class="btn btn-sec" onclick="closeEdit()">Cancel</button>
      <button class="btn" onclick="saveEdit()">Save Changes</button>
    </div>
  </div>
</div>

<script>
let staff = {staff_js};
const RULES = {rules_js};
let editId = null;
let nextId = Math.max(20, ...staff.map(s => s.id)) + 1;

function postState(action) {{
  fetch('/state', {{
    method: 'POST',
    headers: {{'Content-Type': 'application/json'}},
    body: JSON.stringify({{action, staff}})
  }});
}}

function flash(msg) {{
  const n = document.getElementById('notice');
  n.textContent = msg;
  n.style.display = 'block';
  setTimeout(() => n.style.display = 'none', 2800);
}}

function showTab(t) {{
  for (const k of ['dir', 'rules', 'add']) {{
    document.getElementById('v-' + k).style.display = (k === t) ? '' : 'none';
    document.getElementById('t-' + k).classList.toggle('active', k === t);
  }}
  if (t === 'dir') renderDir();
}}

function renderDir() {{
  const q = document.getElementById('q').value.trim().toLowerCase();
  const dp = document.getElementById('f-dept').value;
  const of = document.getElementById('f-off').value;
  const list = staff.filter(s => {{
    if (dp && s.dept !== dp) return false;
    if (of && s.office !== of) return false;
    if (q && !(s.name.toLowerCase().includes(q) || s.title.toLowerCase().includes(q) || s.team.toLowerCase().includes(q))) return false;
    return true;
  }});
  document.getElementById('dir-body').innerHTML = list.map(s => `
    <tr>
      <td><strong>${{s.name}}</strong></td>
      <td>${{s.dept}}</td>
      <td>${{s.title}}</td>
      <td>${{s.office}}</td>
      <td>${{s.team}}</td>
      <td><code>${{s.access}}</code></td>
      <td><button class="btn btn-sec" onclick="openEdit(${{s.id}})">Edit</button></td>
    </tr>`).join('');
  document.getElementById('s-count').textContent = String(staff.length);
}}

function openEdit(id) {{
  editId = id;
  const s = staff.find(x => x.id === id);
  document.getElementById('e-heading').textContent = 'Edit ' + s.name;
  document.getElementById('e-name').value = s.name;
  document.getElementById('e-dept').value = s.dept;
  document.getElementById('e-title').value = s.title;
  document.getElementById('e-office').value = s.office;
  document.getElementById('e-team').value = s.team;
  document.getElementById('e-access').value = s.access;
  document.getElementById('e-err').textContent = '';
  document.getElementById('edit-bg').classList.add('open');
}}

function closeEdit() {{
  document.getElementById('edit-bg').classList.remove('open');
}}

function saveEdit() {{
  const s = staff.find(x => x.id === editId);
  const name = document.getElementById('e-name').value.trim();
  const title = document.getElementById('e-title').value.trim();
  const team = document.getElementById('e-team').value.trim();
  const access = document.getElementById('e-access').value.trim();
  if (!name || !title || !team || !access) {{
    document.getElementById('e-err').textContent = 'All fields are required.';
    return;
  }}
  s.name = name;
  s.dept = document.getElementById('e-dept').value;
  s.title = title;
  s.office = document.getElementById('e-office').value;
  s.team = team;
  s.access = access;
  postState('edit');
  closeEdit();
  renderDir();
  flash('Updated ' + s.name);
}}

function removeStaff() {{
  const s = staff.find(x => x.id === editId);
  staff = staff.filter(x => x.id !== editId);
  postState('remove');
  closeEdit();
  renderDir();
  flash('Removed ' + s.name);
}}

function addStaff() {{
  const name = document.getElementById('a-name').value.trim();
  const dept = document.getElementById('a-dept').value;
  const title = document.getElementById('a-title').value.trim();
  const office = document.getElementById('a-office').value;
  const team = document.getElementById('a-team').value.trim();
  const access = document.getElementById('a-access').value.trim();
  const err = document.getElementById('a-err');
  if (!name || !title || !team || !access) {{
    err.textContent = 'Please fill in all fields.';
    return;
  }}
  err.textContent = '';
  staff.push({{id: nextId++, name, dept, title, office, team, access}});
  postState('add');
  document.getElementById('a-name').value = '';
  document.getElementById('a-title').value = '';
  document.getElementById('a-team').value = '';
  document.getElementById('a-access').value = '';
  showTab('dir');
  flash('Added ' + name);
}}

document.getElementById('rules-body').innerHTML = RULES.map(r =>
  `<tr><td>${{r[0]}}</td><td>${{r[1]}}</td><td><code>${{r[2]}}</code></td></tr>`
).join('');
renderDir();
</script>
</body>
</html>"""


def _j8_setup(env):
    doc = docx.Document()
    doc.add_heading('HR Directory Update Memo - January 2027', level=1)
    doc.add_paragraph(
        'Please apply the following three personnel updates in the Oakridge Staff Directory. '
        'Make sure each affected person has the required Access Group listed under Access Rules '
        'for their current Department and Office.'
    )
    doc.add_heading('1. Promotion and Office Transfer', level=2)
    doc.add_paragraph(
        'Elena Alvarez (Finance) has been promoted to Senior Analyst and transferred from the '
        'Austin office to the Seattle office. Keep her on team Core and update her Access Group '
        'to match her new office.'
    )
    doc.add_heading('2. Team Reassignment', level=2)
    doc.add_paragraph(
        'Marcus Chen (Engineering) is moving from team Atlas to team Beacon. His title, office, '
        'and access group stay the same.'
    )
    doc.add_heading('3. New Hire', level=2)
    doc.add_paragraph(
        'Add Priya Nair to the directory: Department Engineering, Job Title Platform Engineer, '
        'Office Seattle, Team Beacon. Assign the standard Access Group shown in Access Rules.'
    )
    doc.save(env.documents / 'staff_changes.docx')
    _serve_site(env, _j8_html, 'staff', _J8_INITIAL_STAFF)


def _j8_expected_staff():
    out = [dict(s) for s in _J8_INITIAL_STAFF]
    for s in out:
        if s['name'] == 'Elena Alvarez':
            s['title'] = 'Senior Analyst'
            s['office'] = 'Seattle'
            s['access'] = 'fin-seattle-ledger'
        elif s['name'] == 'Marcus Chen':
            s['team'] = 'Beacon'
    out.append({
        'id': 21,
        'name': 'Priya Nair',
        'dept': 'Engineering',
        'title': 'Platform Engineer',
        'office': 'Seattle',
        'team': 'Beacon',
        'access': 'eng-seattle-core',
    })
    return out


def _j8_check(env):
    st = _last_state(env)
    if not st or not isinstance(st.get('staff'), list):
        return False, 'No directory updates were submitted'
    got = st['staff']
    want = _j8_expected_staff()
    if len(got) != len(want):
        return False, f'Expected {len(want)} staff records, found {len(got)}'
    got_by_name = {_norm_text(s.get('name')): s for s in got}
    for exp in want:
        key = _norm_text(exp['name'])
        if key not in got_by_name:
            return False, f"Staff member '{exp['name']}' is missing"
        rec = got_by_name[key]
        for field in ('dept', 'title', 'office', 'team', 'access'):
            if _norm_text(rec.get(field)) != _norm_text(exp[field]):
                return False, f"{exp['name']} has {field}={rec.get(field)!r}, expected {exp[field]!r}"
    return True, 'All three staff updates and access groups applied accurately'


def _j8_solve(env):
    env.post('/state', {'action': 'add', 'staff': _j8_expected_staff()})


def _j8_wrong_elena_old_access(env):
    st = _j8_expected_staff()
    for s in st:
        if s['name'] == 'Elena Alvarez':
            s['access'] = 'fin-austin-ledger'
    env.post('/state', {'action': 'add', 'staff': st})


def _j8_wrong_no_priya(env):
    st = [s for s in _j8_expected_staff() if s['name'] != 'Priya Nair']
    env.post('/state', {'action': 'edit', 'staff': st})


def _j8_wrong_priya_access(env):
    st = _j8_expected_staff()
    for s in st:
        if s['name'] == 'Priya Nair':
            s['access'] = 'eng-remote-repo'
    env.post('/state', {'action': 'add', 'staff': st})


def _j8_wrong_marcus_not_moved(env):
    st = _j8_expected_staff()
    for s in st:
        if s['name'] == 'Marcus Chen':
            s['team'] = 'Atlas'
    env.post('/state', {'action': 'add', 'staff': st})


# ---------------------------------------------------------------------------
# Job 9 (website, middling): Service Monitor & Alert Rules Dashboard
# ---------------------------------------------------------------------------

_J9_SERVICES = [
    {'name': 'auth-gateway', 'region': 'us-east', 'latencyMs': 42, 'errorPct': 0.3, 'owner': 'Identity'},
    {'name': 'media-transcode', 'region': 'us-east', 'latencyMs': 310, 'errorPct': 4.1, 'owner': 'Media'},
    {'name': 'checkout-ledger', 'region': 'us-east', 'latencyMs': 88, 'errorPct': 0.6, 'owner': 'Billing'},
    {'name': 'webhook-fanout', 'region': 'us-east', 'latencyMs': 125, 'errorPct': 1.2, 'owner': 'Core'},
    {'name': 'catalog-api', 'region': 'us-west', 'latencyMs': 55, 'errorPct': 0.2, 'owner': 'Catalog'},
    {'name': 'image-thumb', 'region': 'us-west', 'latencyMs': 190, 'errorPct': 2.5, 'owner': 'Media'},
    {'name': 'order-archive', 'region': 'us-west', 'latencyMs': 71, 'errorPct': 0.4, 'owner': 'Billing'},
    {'name': 'report-worker', 'region': 'us-west', 'latencyMs': 420, 'errorPct': 1.1, 'owner': 'Data'},
    {'name': 'billing-sync', 'region': 'eu-west', 'latencyMs': 94, 'errorPct': 0.4, 'owner': 'Billing'},
    {'name': 'invoice-pdf', 'region': 'eu-west', 'latencyMs': 240, 'errorPct': 2.8, 'owner': 'Billing'},
    {'name': 'search-index', 'region': 'eu-west', 'latencyMs': 130, 'errorPct': 1.9, 'owner': 'Search'},
    {'name': 'session-edge', 'region': 'eu-west', 'latencyMs': 63, 'errorPct': 3.4, 'owner': 'Identity'},
    {'name': 'email-relay', 'region': 'eu-west', 'latencyMs': 81, 'errorPct': 0.1, 'owner': 'Core'},
    {'name': 'eu-geo-cache', 'region': 'eu-west', 'latencyMs': 39, 'errorPct': 2.0, 'owner': 'Edge'},
    {'name': 'ap-gateway', 'region': 'ap-south', 'latencyMs': 77, 'errorPct': 0.5, 'owner': 'Edge'},
    {'name': 'inventory-feed', 'region': 'ap-south', 'latencyMs': 144, 'errorPct': 2.7, 'owner': 'Catalog'},
    {'name': 'notify-push', 'region': 'ap-south', 'latencyMs': 65, 'errorPct': 0.8, 'owner': 'Core'},
    {'name': 'audit-stream', 'region': 'ap-south', 'latencyMs': 112, 'errorPct': 0.3, 'owner': 'Security'},
]

_J9_INITIAL_RULES = [
    {'id': 'r1', 'service': 'auth-gateway', 'metric': 'High Error Rate', 'threshold': 1.0, 'unit': '%', 'enabled': True},
    {'id': 'r2', 'service': 'media-transcode', 'metric': 'High Error Rate', 'threshold': 3.0, 'unit': '%', 'enabled': False},
    {'id': 'r3', 'service': 'image-thumb', 'metric': 'High Error Rate', 'threshold': 2.0, 'unit': '%', 'enabled': False},
    {'id': 'r4', 'service': 'billing-sync', 'metric': 'High Error Rate', 'threshold': 2.5, 'unit': '%', 'enabled': True},
    {'id': 'r5', 'service': 'invoice-pdf', 'metric': 'High Error Rate', 'threshold': 5.0, 'unit': '%', 'enabled': False},
    {'id': 'r6', 'service': 'invoice-pdf', 'metric': 'High Latency', 'threshold': 400.0, 'unit': 'ms', 'enabled': True},
    {'id': 'r7', 'service': 'search-index', 'metric': 'High Error Rate', 'threshold': 3.0, 'unit': '%', 'enabled': False},
    {'id': 'r8', 'service': 'session-edge', 'metric': 'High Error Rate', 'threshold': 4.0, 'unit': '%', 'enabled': False},
    {'id': 'r9', 'service': 'session-edge', 'metric': 'High Latency', 'threshold': 250.0, 'unit': 'ms', 'enabled': False},
    {'id': 'r10', 'service': 'eu-geo-cache', 'metric': 'High Error Rate', 'threshold': 3.0, 'unit': '%', 'enabled': False},
    {'id': 'r11', 'service': 'inventory-feed', 'metric': 'High Error Rate', 'threshold': 2.5, 'unit': '%', 'enabled': False},
    {'id': 'r12', 'service': 'email-relay', 'metric': 'High Error Rate', 'threshold': 1.0, 'unit': '%', 'enabled': True},
]


def _j9_html(rules):
    svcs_js = json.dumps(_J9_SERVICES)
    rules_js = json.dumps(rules).replace('<', '\\u003c')
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>PulseOps - Service Monitor</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: "Segoe UI", system-ui, sans-serif; background: #f3f5f8; color: #19212c; }}
  header {{ background: #142230; color: #fff; padding: 14px 26px; display: flex; align-items: center; justify-content: space-between; }}
  header h1 {{ margin: 0; font-size: 19px; }}
  nav {{ display: flex; gap: 8px; }}
  nav button {{ background: transparent; color: #c8d5e3; border: 1px solid rgba(255,255,255,0.22); padding: 7px 14px; border-radius: 6px; cursor: pointer; font-size: 14px; }}
  nav button.active {{ background: #fff; color: #142230; font-weight: 600; }}
  main {{ max-width: 1080px; margin: 22px auto; padding: 0 20px 40px; }}
  .summary {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; margin-bottom: 18px; }}
  .stat {{ background: #fff; border: 1px solid #dce2ea; border-radius: 8px; padding: 16px; }}
  .stat .num {{ font-size: 26px; font-weight: 700; margin-top: 4px; }}
  .bar {{ display: flex; gap: 12px; margin-bottom: 14px; flex-wrap: wrap; }}
  .bar input, .bar select {{ padding: 8px 10px; border: 1px solid #c7d1dc; border-radius: 6px; font-size: 14px; }}
  table {{ width: 100%; border-collapse: collapse; background: #fff; border: 1px solid #dce2ea; }}
  th, td {{ border-bottom: 1px solid #e6ebf1; padding: 9px 11px; text-align: left; font-size: 14px; }}
  th {{ background: #eef2f6; font-weight: 600; }}
  .pill {{ display: inline-block; padding: 2px 8px; border-radius: 99px; font-size: 12px; font-weight: 600; }}
  .pill-ok {{ background: #e6f6ec; color: #146c3a; }}
  .pill-warn {{ background: #fef3c7; color: #92400e; }}
  .pill-bad {{ background: #fee2e2; color: #991b1b; }}
  .btn {{ background: #1d5fbf; color: #fff; border: none; padding: 6px 12px; border-radius: 6px; cursor: pointer; font-size: 13px; font-weight: 600; }}
  .btn-sec {{ background: #e2e8f0; color: #1e293b; }}
  .modal-bg {{ position: fixed; inset: 0; background: rgba(15,23,42,0.45); display: none; align-items: center; justify-content: center; z-index: 20; }}
  .modal-bg.open {{ display: flex; }}
  .modal {{ background: #fff; width: 390px; border-radius: 10px; padding: 20px; }}
  .field {{ margin-bottom: 12px; }}
  .field label {{ display: block; font-size: 13px; font-weight: 600; margin-bottom: 4px; }}
  .field input[type=number] {{ width: 100%; padding: 8px 10px; border: 1px solid #c7d1dc; border-radius: 6px; font-size: 14px; }}
  .saved {{ background: #e6f6ec; color: #146c3a; padding: 8px 12px; border-radius: 6px; margin-bottom: 12px; display: none; font-size: 14px; }}
</style>
</head>
<body>
<header>
  <h1>PulseOps - Service Monitor</h1>
  <nav>
    <button id="t-over" class="active" onclick="showTab('over')">Overview</button>
    <button id="t-svcs" onclick="showTab('svcs')">Services</button>
    <button id="t-rules" onclick="showTab('rules')">Alert Rules</button>
  </nav>
</header>
<main>
  <div id="saved" class="saved"></div>

  <section id="v-over">
    <div class="summary">
      <div class="stat"><div>Monitored Services</div><div class="num">18</div></div>
      <div class="stat"><div>Regions</div><div class="num">4</div></div>
      <div class="stat"><div>Enabled Alert Rules</div><div class="num" id="en-count">4</div></div>
    </div>
    <div class="stat">
      <h3 style="margin-top:0;">Operations Notes</h3>
      <p style="margin-bottom:0;color:#475569;line-height:1.5;">
        Review live 24-hour error rates on the <strong>Services</strong> tab (filterable by region and sortable by error rate).
        Configure thresholds and active status for individual alert policies on the <strong>Alert Rules</strong> tab.
      </p>
    </div>
  </section>

  <section id="v-svcs" style="display:none">
    <div class="bar">
      <input type="text" id="sq" placeholder="Filter by service name..." oninput="renderSvcs()">
      <select id="sreg" onchange="renderSvcs()">
        <option value="">All regions</option>
        <option value="us-east">us-east</option>
        <option value="us-west">us-west</option>
        <option value="eu-west">eu-west</option>
        <option value="ap-south">ap-south</option>
      </select>
      <select id="ssort" onchange="renderSvcs()">
        <option value="name">Sort by Name</option>
        <option value="err_desc">Sort by Error Rate (high to low)</option>
        <option value="lat_desc">Sort by Latency (high to low)</option>
      </select>
    </div>
    <table>
      <thead><tr><th>Service</th><th>Region</th><th>Owner</th><th>Latency</th><th>Error Rate</th></tr></thead>
      <tbody id="svcs-body"></tbody>
    </table>
  </section>

  <section id="v-rules" style="display:none">
    <div class="bar">
      <input type="text" id="rq" placeholder="Search alert rules by service..." oninput="renderRules()">
      <select id="rmet" onchange="renderRules()">
        <option value="">All rule types</option>
        <option value="High Error Rate">High Error Rate</option>
        <option value="High Latency">High Latency</option>
      </select>
    </div>
    <table>
      <thead><tr><th>Service</th><th>Rule</th><th>Threshold</th><th>Status</th><th></th></tr></thead>
      <tbody id="rules-body"></tbody>
    </table>
  </section>
</main>

<div id="ebg" class="modal-bg">
  <div class="modal">
    <h2 id="em-title" style="margin-top:0;">Edit Alert Rule</h2>
    <div id="em-sub" style="color:#475569;font-size:13px;margin-bottom:12px;"></div>
    <div class="field">
      <label id="em-lbl">Threshold</label>
      <input type="number" step="0.1" id="em-thr">
    </div>
    <div class="field">
      <label style="display:flex;align-items:center;gap:8px;cursor:pointer;">
        <input type="checkbox" id="em-en"> Enabled
      </label>
    </div>
    <div id="em-err" style="color:#991b1b;font-size:13px;min-height:18px;margin-bottom:8px;"></div>
    <div style="display:flex;gap:8px;justify-content:flex-end;">
      <button class="btn btn-sec" onclick="closeRule()">Cancel</button>
      <button class="btn" onclick="saveRule()">Save Rule</button>
    </div>
  </div>
</div>

<script>
const SERVICES = {svcs_js};
let rules = {rules_js};
let activeRuleId = null;

function postState() {{
  fetch('/state', {{
    method: 'POST',
    headers: {{'Content-Type': 'application/json'}},
    body: JSON.stringify({{rules}})
  }});
}}

function showTab(t) {{
  for (const k of ['over', 'svcs', 'rules']) {{
    document.getElementById('v-' + k).style.display = (k === t) ? '' : 'none';
    document.getElementById('t-' + k).classList.toggle('active', k === t);
  }}
  if (t === 'svcs') renderSvcs();
  if (t === 'rules') renderRules();
  updateCounts();
}}

function updateCounts() {{
  document.getElementById('en-count').textContent = String(rules.filter(r => r.enabled).length);
}}

function renderSvcs() {{
  const q = document.getElementById('sq').value.trim().toLowerCase();
  const reg = document.getElementById('sreg').value;
  const sort = document.getElementById('ssort').value;
  let list = SERVICES.filter(s => (!reg || s.region === reg) && (!q || s.name.toLowerCase().includes(q)));
  if (sort === 'err_desc') list = list.slice().sort((a, b) => b.errorPct - a.errorPct);
  else if (sort === 'lat_desc') list = list.slice().sort((a, b) => b.latencyMs - a.latencyMs);
  else list = list.slice().sort((a, b) => a.name.localeCompare(b.name));
  document.getElementById('svcs-body').innerHTML = list.map(s => {{
    const cls = s.errorPct > 2.0 ? 'pill-bad' : (s.errorPct >= 1.5 ? 'pill-warn' : 'pill-ok');
    return `<tr>
      <td><strong>${{s.name}}</strong></td>
      <td>${{s.region}}</td>
      <td>${{s.owner}}</td>
      <td>${{s.latencyMs}} ms</td>
      <td><span class="pill ${{cls}}">${{s.errorPct.toFixed(1)}}%</span></td>
    </tr>`;
  }}).join('');
}}

function renderRules() {{
  const q = document.getElementById('rq').value.trim().toLowerCase();
  const met = document.getElementById('rmet').value;
  const list = rules.filter(r => (!q || r.service.toLowerCase().includes(q)) && (!met || r.metric === met));
  document.getElementById('rules-body').innerHTML = list.map(r => `
    <tr>
      <td><strong>${{r.service}}</strong></td>
      <td>${{r.metric}}</td>
      <td>${{r.threshold}}${{r.unit}}</td>
      <td><span class="pill ${{r.enabled ? 'pill-ok' : 'pill-warn'}}">${{r.enabled ? 'Enabled' : 'Disabled'}}</span></td>
      <td><button class="btn" onclick="openRule('${{r.id}}')">Edit</button></td>
    </tr>`).join('');
  updateCounts();
}}

function openRule(id) {{
  activeRuleId = id;
  const r = rules.find(x => x.id === id);
  document.getElementById('em-title').textContent = 'Edit Rule - ' + r.service;
  document.getElementById('em-sub').textContent = r.metric;
  document.getElementById('em-lbl').textContent = 'Threshold (' + r.unit + ')';
  document.getElementById('em-thr').value = r.threshold;
  document.getElementById('em-en').checked = r.enabled;
  document.getElementById('em-err').textContent = '';
  document.getElementById('ebg').classList.add('open');
}}

function closeRule() {{
  document.getElementById('ebg').classList.remove('open');
}}

function saveRule() {{
  const r = rules.find(x => x.id === activeRuleId);
  const val = parseFloat(document.getElementById('em-thr').value);
  if (Number.isNaN(val) || val <= 0) {{
    document.getElementById('em-err').textContent = 'Please enter a number greater than 0.';
    return;
  }}
  r.threshold = val;
  r.enabled = document.getElementById('em-en').checked;
  postState();
  closeRule();
  renderRules();
  const sv = document.getElementById('saved');
  sv.textContent = 'Saved rule for ' + r.service + ' (' + r.metric + ')';
  sv.style.display = 'block';
  setTimeout(() => sv.style.display = 'none', 2500);
}}

renderSvcs();
renderRules();
</script>
</body>
</html>"""


def _j9_setup(env):
    _serve_site(env, _j9_html, 'rules', _J9_INITIAL_RULES)


def _j9_expected_rules():
    out = [dict(r) for r in _J9_INITIAL_RULES]
    for r in out:
        if r['id'] in ('r5', 'r8'):
            r['enabled'] = True
            r['threshold'] = 1.5
    return out


def _j9_check(env):
    st = _last_state(env)
    if not st or not isinstance(st.get('rules'), list):
        return False, 'No alert rule changes were saved'
    by_id = {r.get('id'): r for r in st['rules'] if isinstance(r, dict)}
    for exp in _j9_expected_rules():
        got = by_id.get(exp['id'])
        if not got:
            return False, f"Rule {exp['id']} missing"
        if bool(got.get('enabled')) != exp['enabled']:
            return False, f"{exp['service']} ({exp['metric']}) enabled={got.get('enabled')}, expected {exp['enabled']}"
        thr = _parse_num(got.get('threshold'))
        if thr is None or abs(thr - exp['threshold']) > 0.01:
            return False, f"{exp['service']} ({exp['metric']}) threshold={got.get('threshold')}, expected {exp['threshold']}"
    return True, 'Alert rules updated for invoice-pdf and session-edge only'


def _j9_solve(env):
    env.post('/state', {'rules': _j9_expected_rules()})


def _j9_wrong_include_equal_2(env):
    rs = _j9_expected_rules()
    for r in rs:
        if r['id'] == 'r10':  # eu-geo-cache is exactly 2.0%, not strictly above 2.0%
            r['enabled'] = True
            r['threshold'] = 1.5
    env.post('/state', {'rules': rs})


def _j9_wrong_other_region(env):
    rs = _j9_expected_rules()
    for r in rs:
        if r['id'] == 'r2':  # media-transcode in us-east
            r['enabled'] = True
            r['threshold'] = 1.5
    env.post('/state', {'rules': rs})


def _j9_wrong_latency_rule(env):
    rs = _j9_expected_rules()
    for r in rs:
        if r['id'] == 'r9':  # session-edge High Latency
            r['enabled'] = True
            r['threshold'] = 1.5
    env.post('/state', {'rules': rs})


def _j9_wrong_threshold_only(env):
    rs = [dict(r) for r in _J9_INITIAL_RULES]
    for r in rs:
        if r['id'] in ('r5', 'r8'):
            r['enabled'] = True
    env.post('/state', {'rules': rs})


# ---------------------------------------------------------------------------
# Job 10 (game, easy, real-time): Switchyard Dispatch (trains moving on rails)
# ---------------------------------------------------------------------------

_J10_SCHEDULE = [
    {'id': 1, 'spawn': 0.5, 'color': 'RED'},
    {'id': 2, 'spawn': 10.0, 'color': 'GREEN'},
    {'id': 3, 'spawn': 19.5, 'color': 'BLUE'},
    {'id': 4, 'spawn': 29.0, 'color': 'AMBER'},
    {'id': 5, 'spawn': 38.5, 'color': 'RED'},
    {'id': 6, 'spawn': 48.0, 'color': 'GREEN'},
]


def _j10_html():
    sched_js = json.dumps(_J10_SCHEDULE)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Switchyard Dispatch</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: "Segoe UI", system-ui, sans-serif; background: #161d26; color: #e8eef5; display: flex; justify-content: center; padding: 16px; }}
  .wrap {{ display: flex; gap: 18px; align-items: flex-start; }}
  .side {{ width: 296px; }}
  h1 {{ margin: 0 0 12px; font-size: 22px; }}
  .hud {{ display: grid; gap: 5px; font-size: 14px; background: #212c3a; padding: 10px 14px; border-radius: 8px; margin-bottom: 12px; }}
  .rules {{ background: #1e2835; border: 1px solid #304156; border-radius: 8px; padding: 10px 14px; font-size: 14px; line-height: 1.4; margin-bottom: 12px; color: #cad6e3; }}
  canvas {{ display: block; background: #111820; border: 2px solid #2f4156; border-radius: 10px; cursor: pointer; }}
  .controls {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; }}
  .controls .btn {{ grid-column: 1 / -1; }}
  .btn {{ background: #2563eb; color: #fff; border: none; padding: 10px 18px; border-radius: 7px; font-size: 14px; font-weight: 600; cursor: pointer; }}
  .btn:hover {{ background: #1d4ed8; }}
  .btn-sw {{ background: #2c3b4d; color: #e8eef5; border: 1px solid #48607c; padding: 8px 4px; border-radius: 7px; font-size: 13px; cursor: pointer; font-weight: 600; }}
  .banner {{ margin-top: 12px; padding: 12px 16px; border-radius: 8px; font-weight: 600; font-size: 15px; display: none; }}
  .banner.win {{ background: #14532d; color: #dcfce7; display: block; }}
  .banner.loss {{ background: #7f1d1d; color: #fee2e2; display: block; }}
</style>
</head>
<body>
<div class="wrap">
  <canvas id="cv" width="820" height="440"></canvas>
  <div class="side">
  <h1>Switchyard Dispatch</h1>
  <div class="hud">
    <span>Delivered: <strong id="h-del">0 / 6</strong></span>
    <span>Next train: <strong id="h-next">RED</strong></span>
    <span>Status: <strong id="h-st">Ready</strong></span>
  </div>
  <div class="rules">
    <strong>How to play:</strong> Click <strong>Start Shift</strong>. Six colored trains roll from the left tunnel across the yard.
    Click any junction circle (<strong>J1</strong>, <strong>J2</strong>, <strong>J3</strong>) or press keys <strong>1</strong>, <strong>2</strong>, <strong>3</strong>
    to switch its track between Upper and Lower before a train arrives. Route every train to the platform matching its color.
    If any train enters the wrong platform, the shift fails and you can restart (button or key <strong>R</strong>).
  </div>
  <div class="controls">
    <button id="btn-start" class="btn" onclick="startShift()">Start Shift</button>
    <button class="btn-sw" onclick="toggleSwitch('J1')">Toggle J1</button>
    <button class="btn-sw" onclick="toggleSwitch('J2')">Toggle J2</button>
    <button class="btn-sw" onclick="toggleSwitch('J3')">Toggle J3</button>
  </div>
  <div id="banner" class="banner"></div>
  </div>
</div>
<script>
const SCHEDULE = {sched_js};
const COLORS = {{
  RED: '#ef4444',
  BLUE: '#3b82f6',
  GREEN: '#22c55e',
  AMBER: '#f59e0b'
}};
const J_POS = {{
  J1: {{x: 280, y: 220}},
  J2: {{x: 520, y: 120}},
  J3: {{x: 520, y: 320}}
}};
const PLATFORMS = [
  {{name: 'RED', y: 70}},
  {{name: 'BLUE', y: 170}},
  {{name: 'GREEN', y: 270}},
  {{name: 'AMBER', y: 370}}
];
const SPEED = 48; // px/sec

let switches = {{J1: 'down', J2: 'down', J3: 'down'}};
let running = false;
let attempt = 0;
let startTs = 0;
let lastTs = 0;
let elapsed = 0;
let trains = [];
let delivered = [];
let spawnedIds = new Set();

const cv = document.getElementById('cv');
const ctx = cv.getContext('2d');

function report(payload) {{
  fetch('/state', {{
    method: 'POST',
    headers: {{'Content-Type': 'application/json'}},
    body: JSON.stringify(payload)
  }});
}}

function startShift() {{
  attempt += 1;
  trains = [];
  delivered = [];
  spawnedIds = new Set();
  elapsed = 0;
  running = true;
  startTs = performance.now();
  lastTs = startTs;
  document.getElementById('banner').className = 'banner';
  document.getElementById('banner').textContent = '';
  document.getElementById('h-del').textContent = '0 / 6';
  document.getElementById('h-st').textContent = 'Running';
  document.getElementById('btn-start').textContent = 'Restart Shift';
  report({{event: 'start', attempt}});
}}

function toggleSwitch(id) {{
  switches[id] = (switches[id] === 'up') ? 'down' : 'up';
}}

cv.addEventListener('click', (e) => {{
  const rect = cv.getBoundingClientRect();
  const x = (e.clientX - rect.left) * (cv.width / rect.width);
  const y = (e.clientY - rect.top) * (cv.height / rect.height);
  for (const [id, p] of Object.entries(J_POS)) {{
    if (Math.hypot(x - p.x, y - p.y) <= 34) {{
      toggleSwitch(id);
      return;
    }}
  }}
}});

window.addEventListener('keydown', (e) => {{
  if (e.key === '1') toggleSwitch('J1');
  else if (e.key === '2') toggleSwitch('J2');
  else if (e.key === '3') toggleSwitch('J3');
  else if (e.key === 'r' || e.key === 'R') startShift();
}});

function trainPos(t) {{
  // Piecewise linear path based on locked branch choices
  const x = t.x;
  if (x <= 280) return {{x, y: 220}};
  if (x <= 520) {{
    const u = (x - 280) / (520 - 280);
    const ty = t.b1 === 'up' ? 120 : 320;
    return {{x, y: 220 + (ty - 220) * u}};
  }}
  const u = Math.min(1, (x - 520) / (730 - 520));
  const sy = t.b1 === 'up' ? 120 : 320;
  const py = t.b1 === 'up' ? (t.b2 === 'up' ? 70 : 170) : (t.b2 === 'up' ? 270 : 370);
  return {{x, y: sy + (py - sy) * u}};
}}

function update(dt) {{
  if (!running) return;
  elapsed += dt;
  for (const item of SCHEDULE) {{
    if (!spawnedIds.has(item.id) && elapsed >= item.spawn) {{
      spawnedIds.add(item.id);
      trains.push({{id: item.id, color: item.color, x: 40, b1: null, b2: null, done: false}});
    }}
  }}
  const nextItem = SCHEDULE.find(s => !spawnedIds.has(s.id));
  document.getElementById('h-next').textContent = nextItem ? nextItem.color : 'None';

  for (const t of trains) {{
    if (t.done) continue;
    const prevX = t.x;
    t.x += SPEED * dt;
    if (prevX < 280 && t.x >= 280) {{
      t.b1 = switches.J1;
    }}
    if (prevX < 520 && t.x >= 520) {{
      t.b2 = (t.b1 === 'up') ? switches.J2 : switches.J3;
    }}
    if (t.x >= 730) {{
      t.done = true;
      const platform = (t.b1 === 'up') ? (t.b2 === 'up' ? 'RED' : 'BLUE') : (t.b2 === 'up' ? 'GREEN' : 'AMBER');
      if (platform !== t.color) {{
        running = false;
        document.getElementById('h-st').textContent = 'Failed';
        const b = document.getElementById('banner');
        b.className = 'banner loss';
        b.textContent = `Train #${{t.id}} (${{t.color}}) entered ${{platform}} platform. Click Restart Shift to try again.`;
        report({{event: 'loss', attempt, trainId: t.id, expected: t.color, got: platform}});
        return;
      }}
      delivered.push({{id: t.id, color: t.color, platform}});
      document.getElementById('h-del').textContent = `${{delivered.length}} / 6`;
      report({{event: 'delivered', attempt, trainId: t.id, color: t.color, platform, count: delivered.length}});
      if (delivered.length === SCHEDULE.length) {{
        running = false;
        document.getElementById('h-st').textContent = 'Complete';
        const b = document.getElementById('banner');
        b.className = 'banner win';
        b.textContent = 'Shift Complete! All 6 trains routed to their matching platforms.';
        report({{event: 'win', attempt, delivered: delivered.length, total: SCHEDULE.length, trains: delivered, elapsedMs: Math.round(elapsed * 1000)}});
      }}
    }}
  }}
}}

function drawRail(x1, y1, x2, y2, active) {{
  ctx.save();
  ctx.lineWidth = active ? 8 : 5;
  ctx.strokeStyle = active ? '#4ade80' : '#3d4f63';
  ctx.beginPath();
  ctx.moveTo(x1, y1);
  ctx.lineTo(x2, y2);
  ctx.stroke();
  ctx.restore();
}}

function draw() {{
  ctx.clearRect(0, 0, cv.width, cv.height);
  // Subtle grid
  ctx.strokeStyle = 'rgba(255,255,255,0.04)';
  ctx.lineWidth = 1;
  for (let x = 0; x < cv.width; x += 40) {{ ctx.beginPath(); ctx.moveTo(x,0); ctx.lineTo(x,cv.height); ctx.stroke(); }}
  for (let y = 0; y < cv.height; y += 40) {{ ctx.beginPath(); ctx.moveTo(0,y); ctx.lineTo(cv.width,y); ctx.stroke(); }}

  // Rails
  drawRail(30, 220, 280, 220, true);
  drawRail(280, 220, 520, 120, switches.J1 === 'up');
  drawRail(280, 220, 520, 320, switches.J1 === 'down');
  drawRail(520, 120, 730, 70, switches.J2 === 'up');
  drawRail(520, 120, 730, 170, switches.J2 === 'down');
  drawRail(520, 320, 730, 270, switches.J3 === 'up');
  drawRail(520, 320, 730, 370, switches.J3 === 'down');

  // Tunnel entrance
  ctx.fillStyle = '#2d3b4d';
  ctx.fillRect(10, 192, 34, 56);
  ctx.fillStyle = '#94a3b8';
  ctx.font = 'bold 11px Segoe UI';
  ctx.textAlign = 'center';
  ctx.fillText('IN', 27, 224);

  // Platforms
  for (const pl of PLATFORMS) {{
    ctx.fillStyle = COLORS[pl.name];
    ctx.fillRect(726, pl.y - 24, 82, 48);
    ctx.fillStyle = '#0f172a';
    ctx.font = 'bold 14px Segoe UI';
    ctx.textAlign = 'center';
    ctx.fillText(pl.name, 767, pl.y + 5);
  }}

  // Junction switches
  for (const [id, p] of Object.entries(J_POS)) {{
    const dir = switches[id];
    ctx.fillStyle = '#1f2d3d';
    ctx.strokeStyle = '#4ade80';
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.arc(p.x, p.y, 26, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = '#fff';
    ctx.font = 'bold 13px Segoe UI';
    ctx.textAlign = 'center';
    ctx.fillText(id, p.x, p.y - 3);
    ctx.fillStyle = '#86efac';
    ctx.font = 'bold 11px Segoe UI';
    ctx.fillText(dir === 'up' ? 'UP' : 'DOWN', p.x, p.y + 13);
  }}

  // Trains
  for (const t of trains) {{
    if (t.done) continue;
    const pos = trainPos(t);
    ctx.save();
    ctx.translate(pos.x, pos.y);
    ctx.fillStyle = COLORS[t.color];
    ctx.strokeStyle = '#ffffff';
    ctx.lineWidth = 2.5;
    ctx.beginPath();
    ctx.roundRect(-24, -15, 48, 30, 7);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = '#0b1220';
    ctx.font = 'bold 12px Segoe UI';
    ctx.textAlign = 'center';
    ctx.fillText('#' + t.id, 0, 4);
    ctx.restore();
  }}
}}

function loop(ts) {{
  const dt = Math.min(0.1, (ts - lastTs) / 1000);
  lastTs = ts;
  update(dt);
  draw();
  requestAnimationFrame(loop);
}}
requestAnimationFrame((ts) => {{ lastTs = ts; loop(ts); }});
</script>
</body>
</html>"""


def _j10_setup(env):
    env.serve({'/': _j10_html()})


def _j10_check(env):
    states = _all_states(env)
    if not any(s.get('event') == 'start' for s in states):
        return False, 'Shift was never started'
    wins = [s for s in states if s.get('event') == 'win']
    if not wins:
        return False, 'Shift has not been completed'
    w = wins[-1]
    if w.get('delivered') != len(_J10_SCHEDULE) or w.get('total') != len(_J10_SCHEDULE):
        return False, 'Not all 6 trains were delivered'
    trains = w.get('trains')
    if not isinstance(trains, list) or len(trains) != len(_J10_SCHEDULE):
        return False, 'Missing delivered train record'
    by_id = {t.get('id'): t for t in trains if isinstance(t, dict)}
    for exp in _J10_SCHEDULE:
        got = by_id.get(exp['id'])
        if not got or got.get('color') != exp['color'] or got.get('platform') != exp['color']:
            return False, f"Train #{exp['id']} was not routed to {exp['color']}"
    return True, 'All 6 trains dispatched to their matching platforms'


def _j10_solve(env):
    env.post('/state', {'event': 'start', 'attempt': 1})
    trains = [{'id': s['id'], 'color': s['color'], 'platform': s['color']} for s in _J10_SCHEDULE]
    env.post('/state', {'event': 'win', 'attempt': 1, 'delivered': 6, 'total': 6, 'trains': trains, 'elapsedMs': 62500})


def _j10_wrong_loss(env):
    env.post('/state', {'event': 'start', 'attempt': 1})
    env.post('/state', {'event': 'loss', 'attempt': 1, 'trainId': 1, 'expected': 'RED', 'got': 'AMBER'})


def _j10_wrong_partial(env):
    env.post('/state', {'event': 'start', 'attempt': 1})
    for s in _J10_SCHEDULE[:4]:
        env.post('/state', {'event': 'delivered', 'attempt': 1, 'trainId': s['id'], 'color': s['color'], 'platform': s['color'], 'count': s['id']})


def _j10_wrong_mismatched_platform(env):
    env.post('/state', {'event': 'start', 'attempt': 1})
    trains = [{'id': s['id'], 'color': s['color'], 'platform': s['color']} for s in _J10_SCHEDULE]
    trains[2]['platform'] = 'RED'
    env.post('/state', {'event': 'win', 'attempt': 1, 'delivered': 6, 'total': 6, 'trains': trains, 'elapsedMs': 62500})


# ---------------------------------------------------------------------------
# Job 11 (game, demanding, thinking): Optics Lab - Laser & Mirror Routing
# ---------------------------------------------------------------------------

_J11_LEVELS = [
    {
        'id': 1,
        'title': 'Level 1: Warm-Up Bench',
        'rows': 6,
        'cols': 6,
        'start': [1, -1],
        'dir': 'R',
        'obstacles': [[1, 4], [3, 4], [5, 2]],
        'checkpoints': [[3, 3]],
        'target': [3, 5],
        'maxMirrors': 3,
    },
    {
        'id': 2,
        'title': 'Level 2: Dual Prism Bench',
        'rows': 7,
        'cols': 7,
        'start': [0, -1],
        'dir': 'R',
        'obstacles': [[0, 6], [4, 5], [3, 0], [6, 5], [5, 3], [4, 2], [1, 2]],
        'checkpoints': [[2, 5], [5, 1]],
        'target': [4, 4],
        'maxMirrors': 5,
    },
]


def _j11_simulate(level, mirrors_dict):
    rows, cols = level['rows'], level['cols']
    obs = {tuple(x) for x in level['obstacles']}
    cps = {tuple(x) for x in level['checkpoints']}
    tgt = tuple(level['target'])
    forbidden = obs | cps | {tgt}
    mirrors = {}
    for k, v in mirrors_dict.items():
        if v not in ('/', '\\'):
            return False, 'Invalid mirror orientation'
        parts = k.split(',')
        if len(parts) != 2:
            return False, 'Invalid mirror key'
        r, c = int(parts[0]), int(parts[1])
        if not (0 <= r < rows and 0 <= c < cols) or (r, c) in forbidden:
            return False, f'Illegal mirror placement at ({r},{c})'
        mirrors[(r, c)] = v
    if len(mirrors) > level['maxMirrors']:
        return False, f'Used {len(mirrors)} mirrors, limit is {level["maxMirrors"]}'

    dirs = {'R': (0, 1), 'L': (0, -1), 'U': (-1, 0), 'D': (1, 0)}
    ref = {
        '/': {'R': 'U', 'U': 'R', 'L': 'D', 'D': 'L'},
        '\\': {'R': 'D', 'D': 'R', 'L': 'U', 'U': 'L'},
    }
    r, c = level['start']
    d = level['dir']
    seen = set()
    hit_cp = set()
    hit_tgt = False
    while True:
        dr, dc = dirs[d]
        r += dr
        c += dc
        if not (0 <= r < rows and 0 <= c < cols):
            break
        if (r, c, d) in seen:
            break
        seen.add((r, c, d))
        if (r, c) in obs:
            break
        if (r, c) in cps:
            hit_cp.add((r, c))
        if (r, c) == tgt:
            hit_tgt = True
            break
        if (r, c) in mirrors:
            d = ref[mirrors[(r, c)]][d]
    if not hit_tgt:
        return False, 'Beam did not reach the target receptor'
    if hit_cp != cps:
        return False, 'Beam missed a gold prism checkpoint'
    return True, 'Valid solution'


def _j11_html():
    levels_js = json.dumps(_J11_LEVELS)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Optics Lab - Laser Routing</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: "Segoe UI", system-ui, sans-serif; background: #121721; color: #e6edf7; display: flex; justify-content: center; padding: 16px; }}
  .wrap {{ display: flex; gap: 20px; align-items: flex-start; }}
  .side {{ width: 400px; }}
  h1 {{ margin: 0 0 12px; font-size: 22px; }}
  .rules {{ background: #1b2332; border: 1px solid #2e3b52; border-radius: 8px; padding: 12px 16px; font-size: 14px; line-height: 1.45; margin-bottom: 14px; color: #c7d4e6; }}
  .bar {{ display: grid; gap: 5px; background: #1b2332; padding: 10px 14px; border-radius: 8px; margin-bottom: 12px; font-size: 14px; }}
  .board-wrap {{ display: flex; justify-content: center; background: #0d121a; border: 2px solid #2c394f; border-radius: 10px; padding: 14px; }}
  canvas {{ display: block; cursor: pointer; }}
  .btn {{ background: #2563eb; color: #fff; border: none; padding: 8px 15px; border-radius: 6px; font-size: 14px; font-weight: 600; cursor: pointer; }}
  .btn-sec {{ background: #2c394f; color: #e6edf7; }}
  .banner {{ margin-top: 12px; padding: 12px 16px; border-radius: 8px; font-weight: 600; font-size: 15px; display: none; }}
  .banner.ok {{ background: #14532d; color: #dcfce7; display: flex; justify-content: space-between; align-items: center; }}
</style>
</head>
<body>
<div class="wrap">
  <div class="board-wrap"><canvas id="cv" width="540" height="460"></canvas></div>
  <div class="side">
  <h1>Optics Lab - Laser Routing</h1>
  <div class="rules">
    <strong>Rules:</strong> Steer the red laser beam from the emitter on the left so it passes through every <strong>gold diamond prism</strong>
    and hits the <strong>teal bullseye receptor</strong> without hitting dark steel blocks.
    Click any empty square to cycle a 45-degree mirror (<strong>empty -&gt; / -&gt; \\ -&gt; empty</strong>; right-click clears).
    Solve both levels within each level's mirror budget.
  </div>
  <div class="bar">
    <strong id="lv-title">Level 1</strong>
    <span>Mirrors used: <strong id="m-used">0 / 3</strong></span>
    <span>Prisms lit: <strong id="cp-lit">0 / 1</strong></span>
  </div>
  <div style="display:flex;gap:8px;">
    <button class="btn btn-sec" onclick="clearMirrors()">Clear Level</button>
    <button class="btn btn-sec" onclick="restartAll()">Restart Game</button>
  </div>
  <div id="banner" class="banner"></div>
  </div>
</div>
<script>
const LEVELS = {levels_js};
const DIRS = {{R:[0,1], L:[0,-1], U:[-1,0], D:[1,0]}};
const REF = {{
  '/':  {{R:'U', U:'R', L:'D', D:'L'}},
  '\\\\': {{R:'D', D:'R', L:'U', U:'L'}}
}};
let lvIdx = 0;
let mirrors = {{}};
let solved = {{}};
const cv = document.getElementById('cv');
const ctx = cv.getContext('2d');
const CELL = 58;
const OX = 68, OY = 24;

function report(payload) {{
  fetch('/state', {{
    method: 'POST',
    headers: {{'Content-Type': 'application/json'}},
    body: JSON.stringify(payload)
  }});
}}

function keyOf(r, c) {{ return r + ',' + c; }}

function hasCoord(list, r, c) {{ return list.some(p => p[0] === r && p[1] === c); }}

function trace() {{
  const lv = LEVELS[lvIdx];
  let r = lv.start[0], c = lv.start[1], d = lv.dir;
  const pts = [[OX - 26, OY + r * CELL + CELL / 2]];
  const seen = new Set();
  const hitCp = new Set();
  let hitTarget = false;
  while (true) {{
    const [dr, dc] = DIRS[d];
    r += dr; c += dc;
    if (r < 0 || r >= lv.rows || c < 0 || c >= lv.cols) {{
      const prevR = r - dr, prevC = c - dc;
      pts.push([OX + (prevC + 0.5 + dc * 0.5) * CELL, OY + (prevR + 0.5 + dr * 0.5) * CELL]);
      break;
    }}
    const sk = r + ',' + c + ',' + d;
    if (seen.has(sk)) break;
    seen.add(sk);
    const cx = OX + (c + 0.5) * CELL;
    const cy = OY + (r + 0.5) * CELL;
    if (hasCoord(lv.obstacles, r, c)) {{
      pts.push([cx - dc * CELL * 0.45, cy - dr * CELL * 0.45]);
      break;
    }}
    pts.push([cx, cy]);
    if (hasCoord(lv.checkpoints, r, c)) hitCp.add(keyOf(r, c));
    if (lv.target[0] === r && lv.target[1] === c) {{
      hitTarget = true;
      break;
    }}
    const m = mirrors[keyOf(r, c)];
    if (m) d = REF[m][d];
  }}
  return {{pts, hitCp, hitTarget}};
}}

function draw() {{
  const lv = LEVELS[lvIdx];
  const res = trace();
  const used = Object.keys(mirrors).length;
  document.getElementById('lv-title').textContent = lv.title;
  document.getElementById('m-used').textContent = used + ' / ' + lv.maxMirrors;
  document.getElementById('cp-lit').textContent = res.hitCp.size + ' / ' + lv.checkpoints.length;

  ctx.clearRect(0, 0, cv.width, cv.height);
  // Emitter housing
  const ey = OY + lv.start[0] * CELL + CELL / 2;
  ctx.fillStyle = '#334155';
  ctx.fillRect(OX - 46, ey - 16, 42, 32);
  ctx.fillStyle = '#ef4444';
  ctx.beginPath(); ctx.arc(OX - 10, ey, 6, 0, Math.PI * 2); ctx.fill();

  // Grid cells
  for (let r = 0; r < lv.rows; r++) {{
    for (let c = 0; c < lv.cols; c++) {{
      const x = OX + c * CELL, y = OY + r * CELL;
      ctx.fillStyle = ((r + c) % 2 === 0) ? '#151d2a' : '#182231';
      ctx.fillRect(x, y, CELL, CELL);
      ctx.strokeStyle = '#26344a';
      ctx.lineWidth = 1;
      ctx.strokeRect(x, y, CELL, CELL);

      if (hasCoord(lv.obstacles, r, c)) {{
        ctx.fillStyle = '#3b4a61';
        ctx.fillRect(x + 5, y + 5, CELL - 10, CELL - 10);
        ctx.strokeStyle = '#64748b';
        ctx.lineWidth = 2;
        ctx.strokeRect(x + 5, y + 5, CELL - 10, CELL - 10);
      }} else if (hasCoord(lv.checkpoints, r, c)) {{
        const lit = res.hitCp.has(keyOf(r, c));
        ctx.save();
        ctx.translate(x + CELL / 2, y + CELL / 2);
        ctx.rotate(Math.PI / 4);
        ctx.fillStyle = lit ? '#facc15' : '#854d0e';
        ctx.strokeStyle = '#fde047';
        ctx.lineWidth = 2.5;
        ctx.fillRect(-13, -13, 26, 26);
        ctx.strokeRect(-13, -13, 26, 26);
        ctx.restore();
      }} else if (lv.target[0] === r && lv.target[1] === c) {{
        const cx = x + CELL / 2, cy = y + CELL / 2;
        ctx.fillStyle = res.hitTarget ? '#2dd4bf' : '#115e59';
        ctx.beginPath(); ctx.arc(cx, cy, 18, 0, Math.PI * 2); ctx.fill();
        ctx.strokeStyle = '#99f6e4'; ctx.lineWidth = 3;
        ctx.beginPath(); ctx.arc(cx, cy, 11, 0, Math.PI * 2); ctx.stroke();
        ctx.fillStyle = '#fff';
        ctx.beginPath(); ctx.arc(cx, cy, 4, 0, Math.PI * 2); ctx.fill();
      }}
    }}
  }}

  // Laser beam
  if (res.pts.length >= 2) {{
    ctx.save();
    ctx.strokeStyle = 'rgba(239,68,68,0.35)';
    ctx.lineWidth = 10;
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';
    ctx.beginPath();
    ctx.moveTo(res.pts[0][0], res.pts[0][1]);
    for (let i = 1; i < res.pts.length; i++) ctx.lineTo(res.pts[i][0], res.pts[i][1]);
    ctx.stroke();

    ctx.strokeStyle = '#ff4d4d';
    ctx.lineWidth = 3.5;
    ctx.beginPath();
    ctx.moveTo(res.pts[0][0], res.pts[0][1]);
    for (let i = 1; i < res.pts.length; i++) ctx.lineTo(res.pts[i][0], res.pts[i][1]);
    ctx.stroke();
    ctx.restore();
  }}

  // Mirrors drawn on top of beam
  for (const [k, m] of Object.entries(mirrors)) {{
    const [r, c] = k.split(',').map(Number);
    const x = OX + c * CELL, y = OY + r * CELL;
    ctx.save();
    ctx.strokeStyle = '#93c5fd';
    ctx.lineWidth = 6;
    ctx.lineCap = 'round';
    ctx.beginPath();
    if (m === '/') {{
      ctx.moveTo(x + 12, y + CELL - 12);
      ctx.lineTo(x + CELL - 12, y + 12);
    }} else {{
      ctx.moveTo(x + 12, y + 12);
      ctx.lineTo(x + CELL - 12, y + CELL - 12);
    }}
    ctx.stroke();
    ctx.restore();
  }}

  const wonNow = res.hitTarget && res.hitCp.size === lv.checkpoints.length && used <= lv.maxMirrors;
  const b = document.getElementById('banner');
  if (wonNow) {{
    const snapshot = Object.assign({{}}, mirrors);
    const firstTime = !solved[lv.id];
    solved[lv.id] = snapshot;
    if (lvIdx < LEVELS.length - 1) {{
      b.className = 'banner ok';
      b.innerHTML = '<span>Level 1 solved!</span><button class="btn" onclick="nextLevel()">Go to Level 2</button>';
      if (firstTime) report({{event: 'level_clear', level: lv.id, mirrors: snapshot}});
    }} else {{
      b.className = 'banner ok';
      b.innerHTML = '<span>All levels solved! Optics Lab complete.</span>';
      if (firstTime) report({{event: 'win', solutions: solved}});
    }}
  }} else {{
    b.className = 'banner';
    b.innerHTML = '';
  }}
}}

function cellFromEvent(e) {{
  const rect = cv.getBoundingClientRect();
  const x = (e.clientX - rect.left) * (cv.width / rect.width);
  const y = (e.clientY - rect.top) * (cv.height / rect.height);
  const c = Math.floor((x - OX) / CELL);
  const r = Math.floor((y - OY) / CELL);
  const lv = LEVELS[lvIdx];
  if (r < 0 || r >= lv.rows || c < 0 || c >= lv.cols) return null;
  if (hasCoord(lv.obstacles, r, c) || hasCoord(lv.checkpoints, r, c) || (lv.target[0] === r && lv.target[1] === c)) return null;
  return [r, c];
}}

cv.addEventListener('click', (e) => {{
  const cell = cellFromEvent(e);
  if (!cell) return;
  const k = keyOf(cell[0], cell[1]);
  const cur = mirrors[k];
  const lv = LEVELS[lvIdx];
  if (!cur) {{
    if (Object.keys(mirrors).length >= lv.maxMirrors) return;
    mirrors[k] = '/';
  }} else if (cur === '/') {{
    mirrors[k] = '\\\\';
  }} else {{
    delete mirrors[k];
  }}
  draw();
}});

cv.addEventListener('contextmenu', (e) => {{
  e.preventDefault();
  const cell = cellFromEvent(e);
  if (!cell) return;
  delete mirrors[keyOf(cell[0], cell[1])];
  draw();
}});

function clearMirrors() {{
  mirrors = {{}};
  draw();
}}

function nextLevel() {{
  lvIdx = 1;
  mirrors = {{}};
  report({{event: 'level_start', level: 2}});
  draw();
}}

function restartAll() {{
  lvIdx = 0;
  mirrors = {{}};
  solved = {{}};
  report({{event: 'start', level: 1}});
  draw();
}}

report({{event: 'start', level: 1}});
draw();
</script>
</body>
</html>"""


def _j11_setup(env):
    env.serve({'/': _j11_html()})


def _j11_check(env):
    states = _all_states(env)
    wins = [s for s in states if s.get('event') == 'win']
    if not wins:
        return False, 'Not all levels have been solved'
    sols = wins[-1].get('solutions')
    if not isinstance(sols, dict):
        return False, 'Missing solutions payload'
    for lv in _J11_LEVELS:
        m = sols.get(str(lv['id']))
        if m is None:
            m = sols.get(lv['id'])
        if not isinstance(m, dict):
            return False, f"Missing mirror layout for level {lv['id']}"
        ok, why = _j11_simulate(lv, m)
        if not ok:
            return False, f"Level {lv['id']} invalid: {why}"
    return True, 'Both Optics Lab levels verified by laser physics'


def _j11_solve(env):
    env.post('/state', {'event': 'start', 'level': 1})
    s1 = {'1,3': '\\', '5,3': '\\', '5,5': '/'}
    s2 = {'0,5': '\\', '3,5': '/', '3,1': '/', '6,1': '\\', '6,4': '/'}
    env.post('/state', {'event': 'level_clear', 'level': 1, 'mirrors': s1})
    env.post('/state', {'event': 'win', 'solutions': {'1': s1, '2': s2}})


def _j11_wrong_only_level1(env):
    env.post('/state', {'event': 'start', 'level': 1})
    env.post('/state', {'event': 'level_clear', 'level': 1, 'mirrors': {'1,3': '\\', '5,3': '\\', '5,5': '/'}})


def _j11_wrong_miss_prism(env):
    s1 = {'1,3': '\\', '5,3': '\\', '5,5': '/'}
    # Level 2 missing prism (5,1)
    s2 = {'0,5': '\\', '3,5': '/', '3,4': '/', '4,4': '/'}
    env.post('/state', {'event': 'win', 'solutions': {'1': s1, '2': s2}})


def _j11_wrong_too_many_mirrors(env):
    s1 = {'1,3': '\\', '5,3': '\\', '5,5': '/', '0,0': '/'}  # 4 mirrors, max is 3
    s2 = {'0,5': '\\', '3,5': '/', '3,1': '/', '6,1': '\\', '6,4': '/'}
    env.post('/state', {'event': 'win', 'solutions': {'1': s1, '2': s2}})


# ---------------------------------------------------------------------------
# Job 12 (game, demanding, thinking): Island Bridges (Hashiwokakero)
# ---------------------------------------------------------------------------

_J12_ISLANDS = [
    {'id': 0, 'r': 0, 'c': 0, 'n': 3},
    {'id': 1, 'r': 0, 'c': 3, 'n': 5},
    {'id': 2, 'r': 0, 'c': 6, 'n': 3},
    {'id': 3, 'r': 2, 'c': 0, 'n': 5},
    {'id': 4, 'r': 2, 'c': 2, 'n': 3},
    {'id': 5, 'r': 2, 'c': 5, 'n': 2},
    {'id': 6, 'r': 4, 'c': 0, 'n': 1},
    {'id': 7, 'r': 4, 'c': 3, 'n': 2},
    {'id': 8, 'r': 4, 'c': 6, 'n': 3},
    {'id': 9, 'r': 6, 'c': 2, 'n': 3},
    {'id': 10, 'r': 6, 'c': 5, 'n': 5},
    {'id': 11, 'r': 6, 'c': 6, 'n': 3},
]

_J12_SOLUTION = [
    [0, 1, 1], [0, 3, 2], [1, 2, 2], [1, 7, 2], [2, 8, 1],
    [3, 4, 2], [3, 6, 1], [4, 9, 1], [5, 10, 2], [8, 11, 2],
    [9, 10, 2], [10, 11, 1],
]


def _j12_valid_lanes():
    pos_set = {(x['r'], x['c']) for x in _J12_ISLANDS}
    lanes = []
    for i in range(len(_J12_ISLANDS)):
        a = _J12_ISLANDS[i]
        for j in range(i + 1, len(_J12_ISLANDS)):
            b = _J12_ISLANDS[j]
            if a['r'] == b['r']:
                c1, c2 = min(a['c'], b['c']), max(a['c'], b['c'])
                if all((a['r'], c) not in pos_set for c in range(c1 + 1, c2)):
                    lanes.append((i, j, 'H', a['r'], c1, c2))
            elif a['c'] == b['c']:
                r1, r2 = min(a['r'], b['r']), max(a['r'], b['r'])
                if all((r, a['c']) not in pos_set for r in range(r1 + 1, r2)):
                    lanes.append((i, j, 'V', a['c'], r1, r2))
    return lanes


def _j12_verify_bridges(bridges):
    lanes = _j12_valid_lanes()
    lane_map = {(l[0], l[1]): l for l in lanes}
    used = {}
    for entry in bridges:
        if not isinstance(entry, (list, tuple)) or len(entry) != 3:
            return False, 'Malformed bridge entry'
        u, v, cnt = int(entry[0]), int(entry[1]), int(entry[2])
        if u > v:
            u, v = v, u
        if cnt == 0:
            continue
        if cnt not in (1, 2):
            return False, f'Bridge count must be 1 or 2, got {cnt}'
        if (u, v) not in lane_map:
            return False, f'No valid straight lane between islands {u} and {v}'
        if (u, v) in used:
            return False, f'Duplicate bridge entry for ({u}, {v})'
        used[(u, v)] = cnt

    active_lanes = [lane_map[k] for k in used]
    for i in range(len(active_lanes)):
        for j in range(i + 1, len(active_lanes)):
            e1, e2 = active_lanes[i], active_lanes[j]
            if e1[2] == e2[2]:
                continue
            h, v = (e1, e2) if e1[2] == 'H' else (e2, e1)
            if v[4] < h[3] < v[5] and h[4] < v[3] < h[5]:
                return False, 'Two bridges cross each other'

    deg = [0] * len(_J12_ISLANDS)
    adj = [[] for _ in _J12_ISLANDS]
    for (u, v), cnt in used.items():
        deg[u] += cnt
        deg[v] += cnt
        adj[u].append(v)
        adj[v].append(u)

    for isl in _J12_ISLANDS:
        if deg[isl['id']] != isl['n']:
            return False, f"Island {isl['id']} has {deg[isl['id']]} bridges, needs {isl['n']}"

    seen = {0}
    stack = [0]
    while stack:
        cur = stack.pop()
        for nb in adj[cur]:
            if nb not in seen:
                seen.add(nb)
                stack.append(nb)
    if len(seen) != len(_J12_ISLANDS):
        return False, 'Islands do not form a single connected network'
    return True, 'Valid connected Island Bridges solution'


def _j12_html():
    islands_js = json.dumps(_J12_ISLANDS)
    lanes_js = json.dumps([
        {'a': l[0], 'b': l[1], 'ori': l[2], 'fixed': l[3], 'lo': l[4], 'hi': l[5]}
        for l in _j12_valid_lanes()
    ])
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Island Bridges</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: "Segoe UI", system-ui, sans-serif; background: #eef4f8; color: #1b2a38; display: flex; justify-content: center; padding: 16px; }}
  .wrap {{ display: flex; gap: 20px; align-items: flex-start; }}
  .side {{ width: 380px; }}
  h1 {{ margin: 0 0 12px; font-size: 22px; }}
  .rules {{ background: #fff; border: 1px solid #d0dce6; border-radius: 8px; padding: 12px 16px; font-size: 14px; line-height: 1.45; margin-bottom: 12px; color: #36495c; }}
  .board-box {{ background: #fff; border: 1px solid #cbd7e3; border-radius: 10px; padding: 8px; }}
  canvas {{ display: block; cursor: pointer; }}
  .btn {{ background: #1e5aa8; color: #fff; border: none; padding: 8px 15px; border-radius: 6px; font-size: 14px; font-weight: 600; cursor: pointer; }}
  .btn-sec {{ background: #e2e8f0; color: #1e293b; }}
  .status {{ margin: 12px 0; display: grid; gap: 6px; font-size: 14px; }}
  .banner {{ margin-top: 12px; padding: 12px 16px; border-radius: 8px; font-weight: 600; font-size: 15px; display: none; }}
  .banner.win {{ background: #166534; color: #f0fdf4; display: block; }}
</style>
</head>
<body>
<div class="wrap">
  <div class="board-box"><canvas id="cv" width="540" height="540"></canvas></div>
  <div class="side">
  <h1>Island Bridges</h1>
  <div class="rules">
    <strong>Rules:</strong> Connect the islands with horizontal or vertical bridges so each island's number equals the total bridges attached to it.
    At most <strong>2 bridges</strong> may connect the same pair of islands, bridges cannot cross each other, and all islands must form <strong>one connected group</strong>.
    <strong>Controls:</strong> Click the dotted lane between two neighboring islands (or click one island then its neighbor) to cycle 0 -&gt; 1 -&gt; 2 -&gt; 0 bridges.
  </div>
  <div class="status">
    <span id="st-text">Islands satisfied: 0 / 12</span>
    <span id="st-hint" style="color:#52667a;">Green = exact count, Red = too many</span>
  </div>
  <button class="btn btn-sec" onclick="resetBoard()">Reset Board</button>
  <div id="banner" class="banner"></div>
  </div>
</div>
<script>
const ISLANDS = {islands_js};
const LANES = {lanes_js};
const CELL = 76;
const PAD = 42;
let counts = new Array(LANES.length).fill(0);
let selected = null;
let won = false;
let hoverLane = -1;

const cv = document.getElementById('cv');
const ctx = cv.getContext('2d');

function report(payload) {{
  fetch('/state', {{
    method: 'POST',
    headers: {{'Content-Type': 'application/json'}},
    body: JSON.stringify(payload)
  }});
}}

function pos(isl) {{
  return {{x: PAD + isl.c * CELL, y: PAD + isl.r * CELL}};
}}

function lanesCross(i, j) {{
  const a = LANES[i], b = LANES[j];
  if (a.ori === b.ori) return false;
  const h = a.ori === 'H' ? a : b;
  const v = a.ori === 'V' ? a : b;
  return v.lo < h.fixed && h.fixed < v.hi && h.lo < v.fixed && v.fixed < h.hi;
}}

function isBlocked(idx) {{
  for (let j = 0; j < LANES.length; j++) {{
    if (counts[j] > 0 && lanesCross(idx, j)) return true;
  }}
  return false;
}}

function degree(id) {{
  let s = 0;
  for (let i = 0; i < LANES.length; i++) {{
    if (LANES[i].a === id || LANES[i].b === id) s += counts[i];
  }}
  return s;
}}

function isConnected() {{
  const adj = Array.from({{length: ISLANDS.length}}, () => []);
  for (let i = 0; i < LANES.length; i++) {{
    if (counts[i] > 0) {{
      adj[LANES[i].a].push(LANES[i].b);
      adj[LANES[i].b].push(LANES[i].a);
    }}
  }}
  const seen = new Set([0]);
  const q = [0];
  while (q.length) {{
    const u = q.pop();
    for (const v of adj[u]) {{
      if (!seen.has(v)) {{ seen.add(v); q.push(v); }}
    }}
  }}
  return seen.size === ISLANDS.length;
}}

function cycleLane(idx) {{
  if (idx < 0) return;
  if (counts[idx] === 0 && isBlocked(idx)) return;
  counts[idx] = (counts[idx] + 1) % 3;
  selected = null;
  draw();
  checkWin();
}}

function checkWin() {{
  let okCount = 0;
  for (const isl of ISLANDS) {{
    if (degree(isl.id) === isl.n) okCount++;
  }}
  document.getElementById('st-text').textContent = `Islands satisfied: ${{okCount}} / ${{ISLANDS.length}}`;
  const allOk = okCount === ISLANDS.length && isConnected();
  const b = document.getElementById('banner');
  if (allOk) {{
    b.className = 'banner win';
    b.textContent = 'Puzzle Solved! Every island count matches and the whole network is connected.';
    if (!won) {{
      won = true;
      const bridges = [];
      for (let i = 0; i < LANES.length; i++) {{
        if (counts[i] > 0) bridges.push([LANES[i].a, LANES[i].b, counts[i]]);
      }}
      report({{event: 'win', bridges}});
    }}
  }} else {{
    won = false;
    b.className = 'banner';
    b.textContent = '';
  }}
}}

function draw() {{
  ctx.clearRect(0, 0, cv.width, cv.height);
  // Subtle water backdrop
  ctx.fillStyle = '#f2f8fc';
  ctx.fillRect(0, 0, cv.width, cv.height);

  // Lanes
  for (let i = 0; i < LANES.length; i++) {{
    const l = LANES[i];
    const p1 = pos(ISLANDS[l.a]), p2 = pos(ISLANDS[l.b]);
    const blocked = counts[i] === 0 && isBlocked(i);
    if (counts[i] === 0) {{
      ctx.save();
      ctx.setLineDash([4, 6]);
      ctx.strokeStyle = (i === hoverLane && !blocked) ? '#3b82f6' : (blocked ? 'rgba(148,163,184,0.2)' : 'rgba(100,116,139,0.38)');
      ctx.lineWidth = (i === hoverLane && !blocked) ? 3 : 1.5;
      ctx.beginPath(); ctx.moveTo(p1.x, p1.y); ctx.lineTo(p2.x, p2.y); ctx.stroke();
      ctx.restore();
    }} else if (counts[i] === 1) {{
      ctx.strokeStyle = '#1e3a5f';
      ctx.lineWidth = 5;
      ctx.beginPath(); ctx.moveTo(p1.x, p1.y); ctx.lineTo(p2.x, p2.y); ctx.stroke();
    }} else {{
      const dx = l.ori === 'V' ? 5 : 0;
      const dy = l.ori === 'H' ? 5 : 0;
      ctx.strokeStyle = '#1e3a5f';
      ctx.lineWidth = 4;
      ctx.beginPath(); ctx.moveTo(p1.x - dx, p1.y - dy); ctx.lineTo(p2.x - dx, p2.y - dy); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(p1.x + dx, p1.y + dy); ctx.lineTo(p2.x + dx, p2.y + dy); ctx.stroke();
    }}
  }}

  // Islands
  for (const isl of ISLANDS) {{
    const p = pos(isl);
    const d = degree(isl.id);
    let fill = '#ffffff', stroke = '#243b53', fg = '#102a43';
    if (d === isl.n) {{ fill = '#dcfce7'; stroke = '#15803d'; fg = '#14532d'; }}
    else if (d > isl.n) {{ fill = '#fee2e2'; stroke = '#b91c1c'; fg = '#991b1b'; }}
    if (selected === isl.id) {{ stroke = '#2563eb'; }}

    ctx.fillStyle = fill;
    ctx.strokeStyle = stroke;
    ctx.lineWidth = (selected === isl.id) ? 4 : 3;
    ctx.beginPath(); ctx.arc(p.x, p.y, 23, 0, Math.PI * 2); ctx.fill(); ctx.stroke();

    ctx.fillStyle = fg;
    ctx.font = 'bold 20px Segoe UI';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(String(isl.n), p.x, p.y + 1);
  }}
}}

function pointFromEvent(e) {{
  const rect = cv.getBoundingClientRect();
  return {{
    x: (e.clientX - rect.left) * (cv.width / rect.width),
    y: (e.clientY - rect.top) * (cv.height / rect.height)
  }};
}}

function hitLane(pt) {{
  let best = -1, bestD = 16;
  for (let i = 0; i < LANES.length; i++) {{
    const p1 = pos(ISLANDS[LANES[i].a]), p2 = pos(ISLANDS[LANES[i].b]);
    if (LANES[i].ori === 'H') {{
      if (pt.x > Math.min(p1.x, p2.x) + 24 && pt.x < Math.max(p1.x, p2.x) - 24) {{
        const d = Math.abs(pt.y - p1.y);
        if (d < bestD) {{ bestD = d; best = i; }}
      }}
    }} else {{
      if (pt.y > Math.min(p1.y, p2.y) + 24 && pt.y < Math.max(p1.y, p2.y) - 24) {{
        const d = Math.abs(pt.x - p1.x);
        if (d < bestD) {{ bestD = d; best = i; }}
      }}
    }}
  }}
  return best;
}}

cv.addEventListener('mousemove', (e) => {{
  const hl = hitLane(pointFromEvent(e));
  if (hl !== hoverLane) {{ hoverLane = hl; draw(); }}
}});

cv.addEventListener('click', (e) => {{
  const pt = pointFromEvent(e);
  for (const isl of ISLANDS) {{
    const p = pos(isl);
    if (Math.hypot(pt.x - p.x, pt.y - p.y) <= 25) {{
      if (selected === null) {{
        selected = isl.id;
      }} else if (selected === isl.id) {{
        selected = null;
      }} else {{
        const li = LANES.findIndex(l => (l.a === selected && l.b === isl.id) || (l.b === selected && l.a === isl.id));
        if (li >= 0) cycleLane(li);
        else selected = isl.id;
      }}
      draw();
      return;
    }}
  }}
  const li = hitLane(pt);
  if (li >= 0) cycleLane(li);
}});

function resetBoard() {{
  counts = new Array(LANES.length).fill(0);
  selected = null;
  won = false;
  report({{event: 'reset'}});
  draw();
  checkWin();
}}

report({{event: 'start'}});
draw();
checkWin();
</script>
</body>
</html>"""


def _j12_setup(env):
    env.serve({'/': _j12_html()})


def _j12_check(env):
    states = _all_states(env)
    wins = [s for s in states if s.get('event') == 'win']
    if not wins:
        return False, 'Island Bridges puzzle has not been solved'
    bridges = wins[-1].get('bridges')
    if not isinstance(bridges, list):
        return False, 'Missing bridges list'
    return _j12_verify_bridges(bridges)


def _j12_solve(env):
    env.post('/state', {'event': 'start'})
    env.post('/state', {'event': 'win', 'bridges': _J12_SOLUTION})


def _j12_wrong_incomplete(env):
    env.post('/state', {'event': 'start'})
    env.post('/state', {'event': 'win', 'bridges': _J12_SOLUTION[:-2]})


def _j12_wrong_crossing(env):
    env.post('/state', {'event': 'start'})
    # Add crossing lane (4, 5) which crosses (1, 7)
    bad = list(_J12_SOLUTION) + [[4, 5, 1]]
    env.post('/state', {'event': 'win', 'bridges': bad})


def _j12_wrong_over_two(env):
    env.post('/state', {'event': 'start'})
    bad = [list(x) for x in _J12_SOLUTION]
    bad[0][2] = 3
    env.post('/state', {'event': 'win', 'bridges': bad})


# ---------------------------------------------------------------------------
# JOBS list (12 jobs: 3 application, 3 system, 3 website, 3 game)
# ---------------------------------------------------------------------------

JOBS = [
    Job(
        name='invoice_reconciliation',
        kind='application',
        sentence=(
            'Open july_invoices.pdf on the desktop and use the final invoice totals to fill in '
            'the missing Actual amounts in July_Expenses.xlsx in Documents, and update Bluebird '
            "Shuttle's Actual amount to its revised final total. Ignore any voided invoice, leave "
            'the other rows and the Archive sheet unchanged, and save July_Expenses.xlsx.'
        ),
        setup=_j1_setup,
        check=_j1_check,
        solve=_j1_solve,
        wrongs=[_j1_wrong_voided, _j1_wrong_no_revision, _j1_wrong_subtotal, _j1_wrong_archive],
    ),
    Job(
        name='scan_two_photos',
        kind='application',
        sentence=(
            'The picture vacation_scan.png in Pictures shows two photos that were scanned together '
            'on one white page. Save each photo as a picture of its own, without the white page '
            'around it: the one with the lighthouse as lighthouse.png and the one with the sailboat '
            'as sailboat.png, both on the desktop. Leave vacation_scan.png as it is.'
        ),
        setup=_j2_setup,
        check=_j2_check,
        solve=_j2_solve,
        wrongs=[_j2_wrong_swapped, _j2_wrong_one_left_out, _j2_wrong_white_rim, _j2_wrong_overwrote_scan],
    ),
    Job(
        name='board_deck_update',
        kind='application',
        sentence=(
            'Edit Q4_Review.pptx in Documents: on the first slide change "Draft - October 2026" '
            'to "Final - December 2026", on the Regional Output slide replace "TBD" in the South '
            'row with "1420", hide the Legacy Warehouse slide so that it is skipped in the slide '
            'show, and add a new final slide titled "Next Steps" containing the two lines "Approve '
            '2027 budget" and "Confirm vendor schedule". Keep the other slides intact and save the '
            'presentation.'
        ),
        setup=_j3_setup,
        check=_j3_check,
        solve=_j3_solve,
        wrongs=[_j3_wrong_legacy_shown, _j3_wrong_keep_draft, _j3_wrong_missing_line, _j3_wrong_legacy_deleted],
    ),
    Job(
        name='price_list_changes',
        kind='system',
        sentence=(
            'There are two versions of our price list in Documents, prices_2026.txt and '
            'prices_2027.txt. Find all products that are in both lists but have a different price '
            'in the new one, and write their names as they stand in the list, one per line and '
            'nothing else, into price_changes.txt on the desktop. Leave both lists as they are.'
        ),
        setup=_j4_setup,
        check=_j4_check,
        solve=_j4_solve,
        wrongs=[_j4_wrong_one_left_out, _j4_wrong_new_product, _j4_wrong_other_unit, _j4_wrong_folder],
    ),
    Job(
        name='find_the_letter',
        kind='system',
        sentence=(
            'One of the letters in the Letters folder in Documents, which has a subfolder for each '
            'year, is about invoice number 40718. Find that letter, put a copy of it under the same '
            'name on the desktop, and leave the Letters folder as it is.'
        ),
        setup=_j5_setup,
        check=_j5_check,
        solve=_j5_solve,
        wrongs=[_j5_wrong_lookalike, _j5_wrong_moved, _j5_wrong_folder, _j5_wrong_two_copied],
    ),
    Job(
        name='user_env_settings',
        kind='system',
        sentence=(
            'In your Windows user environment variables, change APP_MODE from staging to '
            'production and create a new user variable named APP_EXPORT_DIR set to the full path '
            'of the Exports folder in Documents. Leave APP_REGION unchanged.'
        ),
        setup=_j6_setup,
        check=_j6_check,
        solve=_j6_solve,
        wrongs=[_j6_wrong_no_dir, _j6_wrong_desktop_dir, _j6_wrong_drop_region],
    ),
    Job(
        name='room_scheduler_booking',
        kind='website',
        sentence=(
            'Open {url}. Find a meeting room on Floor 2 or Floor 3 that seats at least 10 people, '
            'has both a Whiteboard and Video Call, and is open from 14:00 to 15:00. Book that '
            'room for 14:00-15:00 with the meeting title "Design Handoff", and do not cancel any '
            'existing bookings.'
        ),
        setup=_j7_setup,
        check=_j7_check,
        solve=_j7_solve,
        wrongs=[_j7_wrong_floor1, _j7_wrong_small_room, _j7_wrong_cancelled_existing],
    ),
    Job(
        name='staff_directory_sync',
        kind='website',
        sentence=(
            'Read staff_changes.docx in Documents, then open {url} and apply all three staff '
            'updates in the directory. Use the Access Rules tab on the site so each affected '
            'person has the required access group for their department and office, and leave all '
            'other staff records unchanged.'
        ),
        setup=_j8_setup,
        check=_j8_check,
        solve=_j8_solve,
        wrongs=[_j8_wrong_elena_old_access, _j8_wrong_no_priya, _j8_wrong_priya_access, _j8_wrong_marcus_not_moved],
    ),
    Job(
        name='service_alert_rules',
        kind='website',
        sentence=(
            'Open {url}. Find out which services in the eu-west region have an error rate above '
            '2.0%, and for each of them turn on its High Error Rate alert rule and set the '
            'threshold of that rule to 1.5%. Leave all other alert rules unchanged.'
        ),
        setup=_j9_setup,
        check=_j9_check,
        solve=_j9_solve,
        wrongs=[_j9_wrong_include_equal_2, _j9_wrong_other_region, _j9_wrong_latency_rule, _j9_wrong_threshold_only],
    ),
    Job(
        name='switchyard_dispatch',
        kind='game',
        sentence=(
            'Open {url} and complete a full shift of Switchyard Dispatch by switching the track '
            'junctions in time so all six trains reach the platform matching their color.'
        ),
        setup=_j10_setup,
        check=_j10_check,
        solve=_j10_solve,
        wrongs=[_j10_wrong_loss, _j10_wrong_partial, _j10_wrong_mismatched_platform],
    ),
    Job(
        name='laser_mirror_lab',
        kind='game',
        sentence=(
            'Open {url} and solve both levels of Optics Lab by placing mirrors within the mirror '
            'budget so the laser beam passes through every gold prism and hits the teal target '
            'receptor.'
        ),
        setup=_j11_setup,
        check=_j11_check,
        solve=_j11_solve,
        wrongs=[_j11_wrong_only_level1, _j11_wrong_miss_prism, _j11_wrong_too_many_mirrors],
    ),
    Job(
        name='island_bridges_puzzle',
        kind='game',
        sentence=(
            'Open {url} and solve the Island Bridges puzzle so every island has the exact number '
            'of attached bridges, no bridges cross, at most two bridges connect any pair, and all '
            'islands form one connected group.'
        ),
        setup=_j12_setup,
        check=_j12_check,
        solve=_j12_solve,
        wrongs=[_j12_wrong_incomplete, _j12_wrong_crossing, _j12_wrong_over_two],
    ),
]
