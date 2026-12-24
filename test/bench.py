# Thirty whole jobs, each from the empty screen to the finished result: an article that is written, laid out and saved; a table with its chart; a drawing; a video that is found,
# played and skipped forward. Judged by what comes out (the file, the picture, the page), never by what pc says about itself.
#   python test/bench.py [NAME ..] [--dev | --pc C:/old/pc.py] [--show]      as in parts.py
import zlib; import parts as P; from parts import *
JOBS = []
def job(f): JOBS.append(f); return f
def save(app, path, key='f12', window='Save As'): return f'key {app} {key}\nwait {app} "{window}"\ntype {app} "{path}"\nkey {app} return\nwait {app} "{pathlib.Path(path).stem}"\n'
def lines(app, *text): return ''.join(f'type {app} "{t}"\nkey {app} return\n' if t else f'key {app} return\n' for t in text)
def xml(p, part='word/document.xml'): return zipfile.ZipFile(p).read(part).decode('utf-8')
def number(s): return float(re.sub(r'[^\d.]', '', s))
def writes(name, *text):  # a report in Notepad, as the last step of many jobs
    f = T / name; do('open notepad\nkey notepad ctrl+n\n' + lines('notepad', *text) + save('notepad', f, 'ctrl+shift+s', 'Save as')); return f

# ---- documents
@job
def article():  # written, set in type with title, headings, a list, justified text and page numbers, saved as Word and as PDF
    f = T / 'small-forests.docx'; g = T / 'small-forests.pdf'
    s = 'open Word\nclick winword "Blank document"\nwait winword Document\ntype winword "Georgia" "Font"\nkey winword return\ntype winword "28" "Font Size"\nkey winword return\nkey winword ctrl+b ctrl+e\n'
    s += lines('winword', 'Why Cities Plant Small Forests') + 'key winword ctrl+b\ntype winword "12" "Font Size"\nkey winword return\n' + lines('winword', 'By the pc bench, December 2026'); body = 'key winword ctrl+j ctrl+5\n'
    s += 'key winword ctrl+alt+1\n' + lines('winword', 'A forest the size of a tennis court') + body
    s += lines('winword', 'A patch of ground between two parking lots does not look like much. Planted densely with native trees, it turns into a young forest within three years, and it asks for almost no care after that.', 'The idea is simple: many species, close together, in soil that has been loosened and fed. The plants compete for light and grow quickly.')
    s += 'key winword ctrl+alt+1\n' + lines('winword', 'What the neighbours notice') + body + lines('winword', 'On hot afternoons the air beside the trees is cooler. Rain that used to run into the drains stays in the ground. Birds come first, then insects, then children.')
    s += 'key winword ctrl+alt+1\n' + lines('winword', 'How to begin') + 'key winword ctrl+shift+l\n' + lines('winword', 'Find a place that gets six hours of sun.', 'Ask the city who owns the ground.', 'Invite everybody who lives around it.') + 'key winword return\nkey winword ctrl+shift+n\n'
    s += 'click winword Insert\nclick winword "Page Number"\nclick winword "Bottom of Page"\nclick winword "Plain Number 2"\nclick winword "Close Header and Footer"\n'
    do(s + save('winword', f)); do(f'key winword f12\nwait winword "Save As"\ntype winword "PDF (*.pdf)" "Save as type:"\n?type winword off "Open file after publishing"\ntype winword "{g}" "File name:"\nkey winword return')
    def right():
        x = xml(f); t = [p for p in words(f) if p]; foot = [n for n in zipfile.ZipFile(f).namelist() if 'footer' in n and n.endswith('.xml')]
        return t[0] == 'Why Cities Plant Small Forests' and len(t) == 11 and x.count('w:pStyle w:val="Heading1"') == 3 and 'w:sz w:val="56"' in x and 'Georgia' in x and x.count('w:jc w:val="both"') >= 3 and x.count('w:val="ListBullet"') == 3 and 'w:line="360"' in x and any('PAGE' in xml(f, n) for n in foot) and g.stat().st_size > 9000
    return until(right, 9)
@job
def letters():  # one letter, then the same for two customers, each in a file of its own
    a = T / 'letter-template.docx'; do('open Word\nclick winword "Blank document"\nwait winword Document\n' + lines('winword', 'Dear [name],', '', 'Your lamp is repaired and ready. The bill is [sum] dollars. We are open from nine to five.', '', 'Kind regards,', 'Lamp Workshop') + save('winword', a))
    for who, much in (('Ms. Okafor', '48'), ('Mr. Lindqvist', '112')):
        do('key winword ctrl+h\n' + ''.join(f'type winword "{x}" "Find what:"\ntype winword "{y}" "Replace with:"\nclick winword "Replace All"\nclick winword OK\n' for x, y in (('[name]', who), ('[sum]', much))) + 'key winword escape\n' + save('winword', T / f'letter-{much}.docx')); do('key winword ctrl+z ctrl+z')
    return until(lambda: words(T / 'letter-48.docx')[0] == 'Dear Ms. Okafor,' and 'is 48 dollars' in ' '.join(words(T / 'letter-48.docx')) and words(T / 'letter-112.docx')[0] == 'Dear Mr. Lindqvist,' and 'is 112 dollars' in ' '.join(words(T / 'letter-112.docx')))
@job
def minutes():  # notes in Notepad are read, and the decisions in them become minutes in Word
    n = T / 'notes.txt'; n.write_text('meeting tue, 4 people\nDECISION: move the bench to the north side\nlong talk about paint\nDECISION: buy 12 chairs\nlunch\nDECISION: meet again on 14 January\n', 'utf-8'); f = T / 'minutes.docx'
    do(f'open "{n}"'); got = [l.split(': ', 1)[1] for l in pc('text', 'notes.txt').splitlines() if l.startswith('DECISION')]
    do('open Word\nclick winword "Blank document"\nwait winword Document\nkey winword ctrl+alt+1\n' + lines('winword', 'Minutes of the garden group') + lines('winword', f'{len(got)} decisions were made.') + 'key winword ctrl+shift+l\n' + lines('winword', *got) + save('winword', f))
    return until(lambda: [p for p in words(f) if p] == ['Minutes of the garden group', '3 decisions were made.', 'move the bench to the north side', 'buy 12 chairs', 'meet again on 14 January'] or [p.lower() for p in words(f) if p][2:] == [g.lower() for g in got] and xml(f).count('w:val="ListBullet"') >= 3)
@job
def poster():  # a picture is drawn, then put into a Word page with a headline and a caption
    img, f = T / 'sun.png', T / 'poster.docx'; pc('draw', 'paint', 'size=600x400', f'save={img}', stdin='<svg viewBox="0 0 300 200"><rect width="300" height="200" fill="#99d9ea"/><circle cx="150" cy="90" r="50" fill="#fff200" stroke="#ff7f27" stroke-width="6"/><path d="M0 160 Q75 130 150 160 T300 160 V200 H0 Z" fill="#22b14c" stroke="black" stroke-width="3"/></svg>')
    do(f'open Word\nclick winword "Blank document"\nwait winword Document\nkey winword ctrl+e ctrl+b\ntype winword "48" "Font Size"\nkey winword return\n' + lines('winword', 'Summer party') + f'click winword Insert\nclick winword Pictures\nclick winword "This Device..."\nwait winword "Insert Picture"\ntype winword "{img}"\nkey winword return\nkey winword ctrl+end\nkey winword return\ntype winword "18" "Font Size"\nkey winword return\ntype winword "Saturday, 20 June, in the yard"\n' + save('winword', f))
    return until(lambda: [p for p in words(f) if p] == ['Summer party', 'Saturday, 20 June, in the yard'] and any('media/image' in n for n in zipfile.ZipFile(f).namelist()) and 'w:sz w:val="96"' in xml(f), 6)
@job
def talk():  # four slides: a title and three with points
    f = T / 'talk.pptx'; S = [('The library of things', ['Why own a drill that runs 12 minutes in its life?']), ('What people borrow', ['Drills and ladders', 'Cake tins', 'Tents']), ('What it costs', ['A room and two shelves', 'One evening a week']), ('Next steps', ['Collect 50 things', 'Find five helpers', 'Open in March'])]
    s = f'open PowerPoint\nclick powerpnt "Blank Presentation"\nwait powerpnt Presentation\nclick powerpnt "Click to add title"\ntype powerpnt "{S[0][0]}"\nclick powerpnt "Click to add subtitle"\ntype powerpnt "{S[0][1][0]}"\n'
    for t, points in S[1:]: s += f'key powerpnt ctrl+m\nclick powerpnt "Click to add title"\ntype powerpnt "{t}"\nclick powerpnt "Click to add text"\n' + '\nkey powerpnt return\n'.join(f'type powerpnt "{p}"' for p in points) + '\n'
    do(s + 'key powerpnt escape\n' + save('powerpnt', f)); return until(lambda: [re.findall(r'<a:t>([^<]*)', xml(f, f'ppt/slides/slide{i}.xml')) for i in range(1, 5)] == [[t, *p] for t, p in S], 6)

# ---- tables
def table(rows):
    if not other: return 'table excel ' + ' '.join('"' + '|'.join(r) + '"' for r in rows) + '\n'
    return ''.join(''.join(f'type excel "{c}"\nkey excel tab\n' for c in r[:-1]) + f'type excel "{r[-1]}"\nkey excel return\n' for r in rows)
NEW = 'open Excel\nclick excel "Blank workbook"\nwait excel Book\nkey excel ctrl+home\n'
@job
def sales_report():  # a table with sums, headings in bold, money as money, columns as wide as needed, and a chart
    f = T / 'sales.xlsx'; do(NEW + table([('Region', 'October', 'November', 'December', 'Total'), *[(r, a, b, c, f'=SUM(B{i}:D{i})') for i, (r, a, b, c) in enumerate((('North', '1200', '1350', '1800'), ('South', '900', '1100', '1500'), ('West', '700', '650', '990')), 2)], ('All', '=SUM(B2:B4)', '=SUM(C2:C4)', '=SUM(D2:D4)', '=SUM(E2:E4)')])
        + 'key excel ctrl+home\nkey excel shift+space ctrl+b\nkey excel ctrl+home\nkey excel ctrl+a ctrl+shift+4\nkey excel alt h o i\nkey excel ctrl+home\nkey excel alt+f1\nkey excel escape escape\n' + save('excel', f))
    return until(lambda: (c := cells(f)) and c['A5'] == 'All' and c['E5'] == '10190' and c['E2'] == '4350' and any('charts/chart' in n for n in zipfile.ZipFile(f).namelist()) and '<b/>' in xml(f, 'xl/styles.xml') and '<cols>' in xml(f, 'xl/worksheets/sheet1.xml'), 6)
@job
def invoice():  # four things, how many, at what price, the tax and the total
    f = T / 'invoice-1042.xlsx'; items = (('Desk lamp', '3', '39.5'), ('Bulb, warm white', '12', '4.25'), ('Cable, 2 m', '3', '6'), ('Assembly', '1', '45'))
    do(NEW + table([('Invoice 1042', ''), ('', ''), ('Item', 'Quantity', 'Price', 'Amount'), *[(*x, f'=B{i}*C{i}') for i, x in enumerate(items, 4)], ('Subtotal', '', '', '=SUM(D4:D7)'), ('Tax 19%', '', '', '=ROUND(D8*0.19,2)'), ('Total', '', '', '=D8+D9')]) + 'key excel up ctrl+b\nkey excel ctrl+home ctrl+b\n' + save('excel', f))
    return until(lambda: (c := cells(f)) and c['A1'] == 'Invoice 1042' and c['A5'] == 'Bulb, warm white' and float(c['D8']) == 232.5 and float(c['D9']) == 44.18 and float(c['D10']) == 276.68, 6)
@job
def csv_to_workbook():  # a file from somewhere else gets a column, a row of averages, and becomes a workbook
    c, f = T / 'rain.csv', T / 'rain.xlsx'; c.write_text('City,Spring,Summer\nPorto,310,60\nBergen,480,560\nCairo,8,0\n', 'utf-8')
    do(f'open Excel "{c}"\nwait excel rain\nkey excel ctrl+home\nkey excel right right right\ntype excel "Half year"\nkey excel return\n' + table([(f'=B{i}+C{i}',) for i in (2, 3, 4)]) + f'key excel ctrl+home\nkey excel down down down down\n' + table([('Average', '=AVERAGE(B2:B4)', '=AVERAGE(C2:C4)', '=AVERAGE(D2:D4)')]) + f'key excel f12\nwait excel "Save As"\ntype excel "Excel Workbook (*.xlsx)" "Save as type:"\ntype excel "{f}" "File name:"\nkey excel return\nwait excel rain.xlsx')
    return until(lambda: (k := cells(f)) and k['D1'] == 'Half year' and k['D3'] == '1040' and k['A5'] == 'Average' and k['B5'] == '266' and round(float(k['D5']), 1) == 472.7, 6)
@job
def budget_letter():  # the sum in a workbook is looked up and goes into a letter
    b, f = T / 'budget.xlsx', T / 'request.docx'; do(NEW + table([('Item', 'Cost'), ('Seeds', '85'), ('Tools', '240'), ('Water tank', '379'), ('Sum', '=SUM(B2:B4)')]) + save('excel', b)); do('key excel ctrl+home\nkey excel down down down down right')
    got = pc('text', 'excel').strip(); do('open Word\nclick winword "Blank document"\nwait winword Document\n' + lines('winword', 'Dear council,', f'our garden needs {got} dollars this year.', 'Thank you.') + save('winword', f)); return until(lambda: 'our garden needs 704 dollars this year.' in ' '.join(words(f)).replace('Our', 'our'), 6)
@job
def calculator_to_sheet():  # three sums on the calculator, the results into a table
    W = {'0': 'Zero', '1': 'One', '2': 'Two', '3': 'Three', '4': 'Four', '5': 'Five', '6': 'Six', '7': 'Seven', '8': 'Eight', '9': 'Nine', '*': '"Multiply by"', '+': 'Plus', '-': 'Minus', '=': 'Equals'}; got = []; do('open calculator')
    for x in ('48*36=', '1290-577=', '305+88+7='): do('click calculator Clear\n' + '\n'.join('click calculator ' + W[k] for k in x)); got.append(re.search(r'Display is ([\d,.]+)', pc('see', 'calculator', 'Display'))[1].replace(',', ''))
    f = T / 'counted.xlsx'; do(NEW + table([('Room', 'Tiles'), *zip(('Kitchen', 'Hall', 'Bath'), got), ('Sum', '=SUM(B2:B4)')]) + save('excel', f)); return until(lambda: (c := cells(f)) and (c['B2'], c['B3'], c['B4'], c['B5']) == ('1728', '713', '400', '2841'), 6)

# ---- texts
@job
def todo_list():  # written, saved, closed, opened again, two things ticked off, one added
    f = writes('todo.txt', '[ ] call the plumber', '[ ] order paint', '[ ] book the train'); do(f'close todo.txt\nopen "{f}"\nkey notepad ctrl+h\n' + ''.join(f'type notepad "[ ] {x}" "Find"\ntype notepad "[x] {x}" "Replace"\nclick notepad "Replace all"\n' for x in ('call the plumber', 'order paint')) + 'key notepad escape\nkey notepad ctrl+end\ntype notepad "[ ] water the plants"\nkey notepad ctrl+s\nclose notepad')
    return until(lambda: f.read_text('utf-8-sig').split('\n') and [l.strip() for l in f.read_text('utf-8-sig').splitlines() if l.strip()] == ['[x] call the plumber', '[x] order paint', '[ ] book the train', '[ ] water the plants'])
@job
def two_languages():  # every sign has to be right
    T_ = ('Opening hours / \u8425\u4e1a\u65f6\u95f4', 'Mon\u2013Fri 9:00\u201318:00 \u5468\u4e00\u81f3\u5468\u4e94', 'Sat 10:00\u201314:00 \u5468\u516d', 'Closed on Sunday \u5468\u65e5\u4f11\u606f', 'Caf\u00e9 \u201cZur Linde\u201d \u2013 5 \u20ac \u2615'); f = writes('hours.txt', *T_); do(f'key notepad ctrl+h\ntype notepad "Sunday" "Find"\ntype notepad "Sundays and holidays" "Replace"\nclick notepad "Replace all"\nkey notepad escape\nkey notepad ctrl+s')
    return until(lambda: tuple(l for l in f.read_text('utf-8-sig').splitlines() if l) == tuple(l.replace('Sunday', 'Sundays and holidays') for l in T_))
@job
def clean_log():  # three words replaced, the first line gone, saved under a new name; the old file stays as it is
    a, b = T / 'server.log', T / 'server-clean.log'; text = 'DEBUG start\nERR disk nearly full\nWRN slow answer\nERR no space left\nINF done\n'; a.write_text(text, 'utf-8')
    do(f'open "{a}"\nkey notepad ctrl+home\nkey notepad shift+down\nkey notepad delete\nkey notepad ctrl+h\n' + ''.join(f'type notepad "{x}" "Find"\ntype notepad "{y}" "Replace"\nclick notepad "Replace all"\n' for x, y in (('ERR', 'Error:'), ('WRN', 'Warning:'), ('INF', 'Info:'))) + 'key notepad escape\n' + save('notepad', b, 'ctrl+shift+s', 'Save as'))
    return until(lambda: b.read_text('utf-8-sig').split('\n')[0:4] and b.read_text('utf-8-sig').splitlines() == ['Error: disk nearly full', 'Warning: slow answer', 'Error: no space left', 'Info: done']) and a.read_text('utf-8') == text

# ---- files
@job
def sort_folder():  # nine files go into three new folders
    d = T / 'mixed'; d.mkdir(); G = {'Pictures': ('beach.png', 'dog.png', 'lake.png'), 'Letters': ('bank.txt', 'rent.txt', 'school.txt'), 'Sounds': ('bell.wav', 'rain.wav', 'train.wav')}; [(d / n).write_text(n) for g in G.values() for n in g]
    s = f'open "{d}"\n' + ''.join(f'key mixed ctrl+shift+n\ntype mixed "{g}"\nkey mixed return\n' for g in G)
    for g, n in G.items(): s += f'click mixed {n[0]}\nclick mixed {n[1]} ctrl\nclick mixed {n[2]} ctrl\nkey mixed ctrl+x\ndouble mixed {g}\nwait {g} "{g}"\nkey {g} ctrl+v\nwait {g} {n[2]}\nkey {g} alt+up\nwait mixed Pictures\n'
    do(s); return until(lambda: all((d / g / n).read_text() == n for g, x in G.items() for n in x) and not [p for p in d.iterdir() if p.is_file()], 6)
@job
def backup():  # a folder is packed, and unpacked somewhere else: nothing may be missing
    d, z, o = T / 'thesis', T / 'thesis.zip', T / 'restored'; (d / 'img').mkdir(parents=True); F = {'chapter1.txt': 'Once', 'chapter2.txt': 'more ' * 400, 'img/map.txt': 'N'}; [(d / k).write_text(v) for k, v in F.items()]
    do(f'open "7-Zip File Manager" "{d}"\nclick 7zfm chapter1.txt\nkey 7zfm ctrl+a\nclick 7zfm Add\ntype "Add to Archive" "zip" "Archive format:"\ntype "Add to Archive" "{z}" "Archive:"\nclick "Add to Archive" OK\nwait 7zfm thesis\nclose 7zfm'); until(lambda: z.exists() and len(zipfile.ZipFile(z).namelist()) >= 3, 5)
    do(f'open "7-Zip File Manager" "{z}"\nclick 7zfm Extract\nwait 7zfm Copy\ntype 7zfm "{o}" "Copy to:"\nclick 7zfm OK'); return until(lambda: {k: next(p for p in o.rglob(pathlib.Path(k).name)).read_text() for k in F} == F, 6)
@job
def photo_series():  # five pictures with names from a camera get a common name, and a folder
    d = T / 'camera'; d.mkdir(); [(d / f'DSC0{i}77.png').write_text(str(i)) for i in range(1, 6)]
    do(f'open "{d}"\nkey camera ctrl+shift+n\ntype camera "Lake"\nkey camera return\nclick camera DSC0177.png\nclick camera DSC0577.png shift\nkey camera f2\ntype camera "Lake trip"\nkey camera return\nkey camera ctrl+x\ndouble camera Lake\nwait Lake Lake\nkey Lake ctrl+v'); return until(lambda: sorted(p.name for p in (d / 'Lake').iterdir()) == [f'Lake trip ({i}).png' for i in range(1, 6)] and sorted(p.read_text() for p in (d / 'Lake').iterdir()) == list('12345'), 6)
@job
def first_commit():  # a project: folder, README, repository, first commit
    d = T / 'greenhouse'; d.mkdir(); do('open notepad\nkey notepad ctrl+n\n' + lines('notepad', '# Greenhouse', 'Opens the windows when it gets hot.') + save('notepad', d / 'README.md', 'ctrl+shift+s', 'Save as').replace(f'type notepad "{d / "README.md"}"', f'type notepad "{d / "README.md"}"'))
    subprocess.run(['git', 'init', '-q', str(d)]); [subprocess.run(['git', '-C', str(d), 'config', k, v]) for k, v in (('user.name', 'pc bench'), ('user.email', 'bench@example.com'))]
    do(f'open "Git GUI"\nkey "Git Gui" ctrl+o\ntype "Git Gui" "{d}"\nkey "Git Gui" return\nwait "Git Gui (greenhouse)" greenhouse\nkey "Git Gui (greenhouse)" ctrl+i\n?click "Git Gui" Yes\ntype "Git Gui (greenhouse)" "Describe the greenhouse"\nkey "Git Gui (greenhouse)" ctrl+return')
    return until(lambda: subprocess.run(['git', '-C', str(d), 'log', '--format=%s', '--name-only'], capture_output=True, text=True).stdout.split('\n\n') == ['Describe the greenhouse', 'README.md\n'], 6)

# ---- pictures
ART = {'clock': '<svg viewBox="0 0 400 400"><circle cx="200" cy="200" r="170" fill="#ed1c24" stroke="black" stroke-width="6"/><circle cx="200" cy="200" r="140" fill="white" stroke="black" stroke-width="4"/>' + ''.join(f'<text x="{200 + 112 * __import__("math").sin(i * .5236):.0f}" y="{212 - 112 * __import__("math").cos(i * .5236):.0f}" font-size="32" text-anchor="middle" stroke-width="4">{i}</text>' for i in range(1, 13)) + '<path d="M200 200 L150 150 M200 200 L280 130" stroke="black" stroke-width="9" fill="none"/><circle cx="200" cy="200" r="10" fill="#ffc90e" stroke="black" stroke-width="3"/></svg>',
       'pig': '<svg viewBox="0 0 400 360"><g stroke="black" stroke-width="5"><path d="M100 95 L88 28 L160 62 Z M300 95 L312 28 L240 62 Z" fill="#ff7f27"/><ellipse cx="200" cy="190" rx="150" ry="140" fill="#ffc90e"/><ellipse cx="200" cy="225" rx="58" ry="40" fill="#ffaec9"/><circle cx="140" cy="150" r="24" fill="white"/><circle cx="260" cy="150" r="24" fill="white"/></g><circle cx="146" cy="153" r="11" fill="black"/><circle cx="254" cy="153" r="11" fill="black"/><ellipse cx="182" cy="225" rx="9" ry="14" fill="#880015"/><ellipse cx="218" cy="225" rx="9" ry="14" fill="#880015"/><path d="M165 285 Q200 310 235 285" fill="none" stroke="black" stroke-width="5"/></svg>',
       'boat': '<svg viewBox="0 0 400 300"><rect width="400" height="300" fill="#99d9ea"/><circle cx="340" cy="50" r="26" fill="#fff200" stroke="#ff7f27" stroke-width="4"/><path d="M0 215 Q50 190 100 215 T200 215 T300 215 T400 215 V300 H0 Z" fill="#00a2e8" stroke="#3f48cc" stroke-width="3"/><g stroke="black" stroke-width="4"><path d="M190 50 V190 H95 Z" fill="#ed1c24"/><path d="M204 65 V190 H285 Z" fill="white"/><path d="M85 202 H310 Q300 250 255 255 H140 Q95 250 85 202 Z" fill="#b97a57"/></g></svg>'}
def drawing(name, size, points):
    f = T / f'{name}.png'; pc('draw', 'paint', f'size={size}', f'save={f}', stdin=ART[name])
    def right():
        from PIL import Image
        im = Image.open(f).convert('RGB'); W, H_ = map(int, size.split('x')); vb = [float(v) for v in re.search(r'viewBox="0 0 (\d+) (\d+)"', ART[name]).groups()]; m = max(3, round(.02 * min(W, H_))); z = min((W - 2 * m) / vb[0], (H_ - 2 * m) / vb[1]); ox, oy = (W - z * vb[0]) / 2, (H_ - z * vb[1]) / 2
        return im.size == (W, H_) and all(sum(abs(a - b) for a, b in zip(im.getpixel((int(ox + x * z), int(oy + y * z))), tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)))) < 60 for x, y, c in points)
    return until(right, 5)
@job
def draw_clock(): return drawing('clock', '800x800', [(200, 45, 'ed1c24'), (200, 290, 'ffffff'), (165, 165, '000000'), (200, 200, 'ffc90e'), (10, 10, 'ffffff')])
@job
def draw_pig(): return drawing('pig', '900x810', [(200, 90, 'ffc90e'), (110, 60, 'ff7f27'), (200, 200, 'ffaec9'), (146, 153, '000000'), (182, 225, '880015'), (125, 150, 'ffffff')])
@job
def draw_boat(): return drawing('boat', '1000x750', [(20, 20, '99d9ea'), (340, 50, 'fff200'), (160, 160, 'ed1c24'), (220, 150, 'ffffff'), (200, 225, 'b97a57'), (200, 280, '00a2e8')])
@job
def edit_photo():  # half the size, turned to the right, saved as another kind of file
    from PIL import Image, ImageDraw
    a, b = T / 'wide.png', T / 'tall.jpg'; im = Image.new('RGB', (1000, 600), '#3f48cc'); ImageDraw.Draw(im).rectangle((0, 0, 300, 200), fill='#ffc90e'); im.save(a)
    do(f'open Paint "{a}"\nkey mspaint ctrl+w\nwait mspaint "Resize and Skew"\ntype mspaint "50" "Horizontal"\nclick mspaint OK\nclick mspaint Rotate\nclick mspaint "Rotate right 90\u00b0"\nkey mspaint f12\nwait mspaint "Save as"\ntype mspaint "JPEG" "Save as type:"\ntype mspaint "{b}" "File name:"\nkey mspaint return')
    return until(lambda: (i := Image.open(b).convert('RGB')).size == (300, 500) and i.getpixel((290, 10))[0] > 200 and i.getpixel((20, 480))[2] > 150, 6)

# ---- things, sounds
@job
def print_3d():  # a cube is loaded, filled to 30 percent, sliced and written for the printer
    v = [(x, y, z) for z in (0, 20) for y in (0, 20) for x in (0, 20)]; tri = [(0, 2, 3), (0, 3, 1), (4, 5, 7), (4, 7, 6), (0, 1, 5), (0, 5, 4), (2, 6, 7), (2, 7, 3), (0, 4, 6), (0, 6, 2), (1, 3, 7), (1, 7, 5)]; f, g = T / 'cube.stl', T / 'cube.bgcode'
    f.write_text('solid c\n' + ''.join('facet normal 0 0 0\nouter loop\n' + ''.join('vertex %d %d %d\n' % v[i] for i in q) + 'endloop\nendfacet\n' for q in tri) + 'endsolid c\n')
    do(f'open "PrusaSlicer 2.9.3"\n?wait prusa-slicer "App Update available" 5\n?click "App Update available" Cancel\nkey prusa-slicer ctrl+i\nwait prusa-slicer "Choose one or more files"\ntype prusa-slicer "{f}"\nkey prusa-slicer return\nwait prusa-slicer "cube.stl"\ntype prusa-slicer "30%" "Infill:"\nkey prusa-slicer ctrl+r\nwait prusa-slicer "Used Filament (g)" 40\nkey prusa-slicer ctrl+g\nwait prusa-slicer "Save G-code"\ntype prusa-slicer "{g}"\nkey prusa-slicer return')
    def told():  # what the printer file says about itself: blocks, some of them packed
        b = g.read_bytes(); i = 10; out = b''
        while b[:4] == b'GCDE' and i < len(b):
            kind, packed, size = struct.unpack('<HHI', b[i:i + 8]); i += 8; n = struct.unpack('<I', b[i:i + 4])[0] if packed else size; i += (4 if packed else 0) + (6 if kind == 5 else 2)
            if kind in (0, 2, 3, 4): out += zlib.decompress(b[i:i + n]) if packed == 1 else b[i:i + n]
            i += n + 4 * b[8]
        return out.decode('utf-8', 'replace')
    return until(lambda: 'fill_density=30%' in (t := told()) and 'filament used [g]=' in t, 12)
@job
def playlist():  # three sounds in a row, the second one is played, the list is kept
    N = ('1-dawn', '2-noon', '3-night'); [(w := wave.open(str(T / f'{n}.wav'), 'wb'), w.setnchannels(1), w.setsampwidth(2), w.setframerate(8000), w.writeframes(b'\0\0' * 8000 * 30), w.close()) for n in N]; f = T / 'day.m3u'; q = ' '.join(f'""{T / (n + ".wav")}""' for n in N)
    do(f'open "VLC media player"\n?key "VLC media player updates" alt+n\nkey "VLC media player" ctrl+o\nwait vlc "Select one or more files"\ntype vlc "{q}"\nkey vlc return\nwait vlc "1-dawn.wav - VLC"\nclick vlc Playback\nclick vlc Next\nwait vlc "2-noon.wav - VLC"\nkey vlc ctrl+y\nwait vlc "Save playlist"\ntype vlc "M3U playlist (*.m3u)" "Save as type:"\ntype vlc "{f}" "File name:"\nkey vlc return'); playing = any('2-noon' in w['title'] for w in of('vlc'))
    return playing and until(lambda: [n for n in N if n in f.read_text('utf-8', 'replace')] == list(N))

# ---- the computer itself
@job
def computer_report():  # processor, memory and maker are looked up and written down
    do('open msinfo32\nwait msinfo32 Processor'); t = pc('see', 'msinfo32'); find = lambda k: (re.search(rf'{k} = ([^|\n]+)', t) or [0, ''])[1].strip(); got = [find('System Manufacturer'), find('System Model'), find('Processor').split(',')[0]]; f = writes('computer.txt', *(f'{k}: {v}' for k, v in zip(('Maker', 'Model', 'Processor'), got)))
    r = subprocess.run(['powershell', '-NoProfile', '-Command', '$c=Get-CimInstance Win32_ComputerSystem; $c.Manufacturer; $c.Model; (Get-CimInstance Win32_Processor).Name'], capture_output=True, text=True).stdout.split('\n'); return until(lambda: [l.split(': ', 1)[1].strip() for l in f.read_text('utf-8-sig').splitlines() if l] == [x.strip() for x in r[:3]])
@job
def screen_report():  # resolution and scale out of the Settings
    do('open ms-settings:display\nwait systemsettings "Display resolution"'); r = re.search(r'(\d{3,5})\s*[\u00d7x]\s*(\d{3,5})', pc('see', 'systemsettings', 'resolution')) or re.search(r'(\d{3,5})\s*[\u00d7x]\s*(\d{3,5})', pc('see', 'systemsettings')); z = re.search(r'(\d{3})%', pc('see', 'systemsettings', 'scale')); f = writes('screen.txt', f'{r[1]} x {r[2]}', f'{z[1]} %')
    U = H.U; return until(lambda: f.read_text('utf-8-sig').split() == [str(U.GetSystemMetrics(0)), 'x', str(U.GetSystemMetrics(1)), str(round(U.GetDpiForSystem() / .96)), '%'])
@job
def lap_times():  # a stopwatch with three laps, and the laps in a file
    do('open clock\nclick clock Stopwatch\n?click clock Reset\nclick clock Start\nwait clock Pause'); [(time.sleep(.6), do('click clock Laps')) for _ in range(3)]; do('click clock Pause'); t = pc('see', 'clock'); laps = [f'Lap {n}: {x}' for n, x in reversed(re.findall(r'Lap (\d+), [^,]*, ([^,]*centisec\w*)', t))]; do('click clock Reset'); f = writes('laps.txt', *laps[:3]); return len(laps) >= 3 and until(lambda: f.read_text('utf-8-sig').splitlines()[:3] == laps[:3])

# ---- websites
SHOP = '''<title>Teapot shop</title><div role=dialog id=k style="position:fixed;bottom:0;background:#eee;padding:20px">We use cookies. <button onclick="document.title+=' tracked'">Accept all</button><button onclick="k.remove()">Reject all</button></div><h1>Teapot shop</h1><input id=s placeholder="Search products"><button onclick="show(s.value)">Search</button><div id=r></div><p id=n>Cart: 0</p><button onclick="pay()">Go to the address</button><div id=f></div><script>const G=[['Blue teapot',24],['Red teapot',26],['Teapot cosy',9],['Green cup',7]];let C=[];function show(q){r.innerHTML='';G.filter(g=>g[0].toLowerCase().includes(q.toLowerCase())).forEach(g=>{const d=document.createElement('div');d.innerHTML=g[0]+' $'+g[1]+' <button aria-label="Add '+g[0]+'">Add</button>';d.querySelector('button').onclick=()=>{C.push(g);n.textContent='Cart: '+C.length};r.append(d)})}
function pay(){f.innerHTML='<label>Full name <input id=a></label><label>Street <input id=b></label><label>City <input id=c></label><label>Delivery <select id=d><option>Standard<option>Express</select></label><label><input type=checkbox id=t> I have read the conditions</label><button id=go>Finish</button>';go.onclick=()=>{if(!t.checked)return alert('Please tick the box');document.body.innerHTML='<h1>Thank you, '+a.value+'</h1><p>Order T-'+(1000+C.reduce((x,g)=>x+g[1],0))+': '+C.map(g=>g[0]).join(' and ')+' to '+b.value+', '+c.value+', '+d.value+'</p>'}}</script>'''
def page(name, html): f = T / name; f.write_text('<!doctype html><meta charset=utf-8>' + html, 'utf-8'); return f.as_uri()
@job
def shop_order():  # cookies refused, two things found and put in the cart, address filled in, the order number written down
    out = pc('web', stdin=f'new_tab({page("shop.html", SHOP)!r})\nwait_for_load()\nfor q in ("blue", "cosy"):\n    fill("Search products", q); click("Search"); click("Add")\nclick("Go to the address")\nfill("Full name", "Mia Chen"); fill("Street", "4 Mill Lane"); fill("City", "Bristol"); fill("Delivery", "Express"); fill("I have read", True)\nclick("Finish"); print(text())')
    m = re.search(r'Order (T-\d+): (.*)', out); f = writes('order.txt', f'Order {m[1]}', m[2]); return 'tracked' not in out and until(lambda: f.read_text('utf-8-sig').split('\n')[0].strip() == 'Order T-1033' and 'Blue teapot and Teapot cosy to 4 Mill Lane, Bristol, Express' in f.read_text('utf-8-sig'))
@job
def video():  # somebody is looked for on YouTube, a film of theirs is played and skipped forward. In pc's own browser, where nobody is signed in: without a like
    out = pc('web', stdin='''new_tab("https://www.youtube.com"); wait_for_load()
fill("search_query", "Grant Sanderson 3Blue1Brown"); press_key("Enter")
wait_for_element("ytd-video-renderer a#video-title", 12, visible=True)
print(click(js("document.querySelector('ytd-video-renderer a#video-title').innerText")))
wait_for_element("video", 10); js("document.querySelector('video').muted=true;0")
at = lambda: js("(()=>{const v=document.querySelector('video');return v?Math.floor(v.currentTime):0})()")
for i in range(80):
    if not js("!!document.querySelector('.ad-showing,.ad-interrupting')") and at() > 0: break
    if there("Skip"): click("Skip")
    wait(.4)
a = at(); js("document.querySelector('#movie_player').focus()")
for i in range(3): press_key("l"); wait(.3)
wait(.6); print("SKIPPED", a, at(), js("document.querySelector('video').paused"))
press_key("k")'''); m = re.search(r'SKIPPED (\d+) (\d+) (\w+)', out); return bool(m) and 28 <= int(m[2]) - int(m[1]) <= 36 and m[3] == 'False'
@job
def research():  # three heights are looked up in Wikipedia and become a table, the highest first
    out = pc('web', stdin='''import re
for m in ("Mont_Blanc", "Mount_Kilimanjaro", "Denali"):
    new_tab("https://en.wikipedia.org/wiki/" + m); wait_for_load()
    t = js("[...document.querySelectorAll('.infobox tr')].map(r=>r.innerText).find(x=>/^Elevation/.test(x))||''")
    print("HEIGHT", m, re.search(r"([\\d,.]+)\\s*m\\b", t).group(1).replace(",", ""))'''); got = sorted(((a.replace('_', ' '), float(b)) for a, b in re.findall(r'HEIGHT (\S+) ([\d.]+)', out)), key=lambda x: -x[1]); f = T / 'mountains.xlsx'
    do(NEW + table([('Mountain', 'Metres'), *[(a, f'{b:g}') for a, b in got]]) + 'key excel ctrl+home\nkey excel shift+space ctrl+b\n' + save('excel', f)); return until(lambda: (c := cells(f)) and [c['A2'], c['A3'], c['A4']] == ['Denali', 'Mount Kilimanjaro', 'Mont Blanc'] and 6180 < float(c['B2']) < 6200 and 4800 < float(c['B4']) < 4812, 6)

# ---- trouble
@job
def hard_day():  # a text is written while an update window pushes itself in front and another window lies over everything; then a program freezes in the middle of its work
    f = T / 'calm.txt'; log = T / 'pop.log'; do('open notepad\nkey notepad ctrl+n\n' + lines('notepad', 'First line')); p = helper('popup.py', log, 'Software Update', 'A new version is available.', 'Install now', 'Remind me later'); time.sleep(1.5); q = helper('cover.py', T / 'cover.log'); time.sleep(1.2)
    do(lines('notepad', 'Second line, in spite of everything') + save('notepad', f, 'ctrl+shift+s', 'Save as')); a = until(lambda: f.read_text('utf-8-sig').split('\n')[:2] and [l for l in f.read_text('utf-8-sig').splitlines() if l] == ['First line', 'Second line, in spite of everything']); [x.kill() for x in (p, q)]
    z = T / 'frozen.log'; do(f'open "{HOME / ".pc/py/Scripts/pythonw.exe"}" "{HERE / "shaky.py"}" "{z}"\nwait "Shaky App" READY\nclick "Shaky App" WORK\nwait "Shaky App" DONE'); r = z.read_text('utf-8') if z.exists() else ''; return a and 'Install now' not in (log.read_text('utf-8') if log.exists() else '') and not (T / 'cover.log').exists() and 'froze' in r and 'worked' in r
if __name__ == '__main__': sys.exit(run(JOBS, 'bench'))
