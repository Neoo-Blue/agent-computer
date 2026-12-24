# The single skills, one short job each in a real program: the quick check after a change. The whole jobs are in bench.py, which uses what stands here.
#   python test/parts.py [NAME ..]              with the pc command that is installed
#   python test/parts.py --dev ..               with pc.py from this folder, before it is installed
#   python test/parts.py --pc C:/old/pc.py ..   with another version, for comparison
# It opens real windows and uses the real mouse: do not type meanwhile. It closes only what it has opened itself.
import json, os, pathlib, re, struct, subprocess, sys, tempfile, time, wave, zipfile
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent)); sys.stdout.reconfigure(encoding='utf-8')
import pc_eyes as E, pc_hands as H  # only for looking, and for tidying up afterwards
HOME = pathlib.Path.home(); T = pathlib.Path(tempfile.mkdtemp(prefix='pcbench')); import atexit, shutil; atexit.register(shutil.rmtree, T, True); args = sys.argv[1:]; other = args[args.index('--pc') + 1] if '--pc' in args else None
PC = [str(HOME / '.pc/py/Scripts/python.exe'), other or str(HERE.parent / 'pc.py')] if other or '--dev' in args else [str(HOME / '.pc/bin/pc.exe')]; names = [a for i, a in enumerate(args) if not a.startswith('--') and (not i or args[i - 1] != '--pc')]
if '--dev' in args:  # a copy, so that nobody can change it in the middle of a run
    import shutil; COPY = T / 'pc'; COPY.mkdir(); [shutil.copy(p, COPY) for p in HERE.parent.glob('pc*.py')]; PC = [PC[0], str(COPY / 'pc_go.py')]
ENV = {**os.environ, 'PYTHONIOENCODING': 'utf-8', 'PC_POPUPS': 'on'}; LOG = []; JOBS = []

def pc(*a, stdin=None, secs=100):  # one call, as an agent makes it
    t = time.perf_counter()
    try: r = subprocess.run([*PC, *map(str, a)], input=stdin, capture_output=True, encoding='utf-8', errors='replace', timeout=secs, env=ENV); out = (r.stdout + r.stderr).strip(); code = r.returncode
    except subprocess.TimeoutExpired: out, code = f'no answer within {secs} s', 9
    LOG.append((time.perf_counter() - t, a[0], code, out)); return out if code == 0 else ''
def do(text): return pc('do', stdin=text)
def job(f): JOBS.append(f); return f
def ask(*a): t = LOG[:]; out = pc(*a); LOG[:] = t; return out  # a look of the judge, not of the job
def words(p): return [''.join(re.findall(r'<w:t[^>]*>([^<]*)', q)) for q in zipfile.ZipFile(p).read('word/document.xml').decode().split('</w:p>')]
def cells(p, sheet=1):
    z = zipfile.ZipFile(p); s = [''.join(re.findall(r'<t[^>]*>([^<]*)', q)) for q in re.findall(r'<si>(.*?)</si>', z.read('xl/sharedStrings.xml').decode(), re.S)] if 'xl/sharedStrings.xml' in z.namelist() else []; out = {}
    for ref, at, body in re.findall(r'<c r="(\w+)"([^>]*)>(.*?)</c>', z.read(f'xl/worksheets/sheet{sheet}.xml').decode(), re.S):
        v = re.search(r'<v>([^<]*)', body); out[ref] = s[int(v[1])] if v and 't="s"' in at else v[1] if v else None
    return out
def until(f, secs=4):
    end = time.time() + secs
    while time.time() < end:
        try:
            if r := f(): return r
        except (OSError, KeyError, zipfile.BadZipFile, IndexError, ValueError): pass
        time.sleep(.1)
    return False
def size(p): return struct.unpack('>II', pathlib.Path(p).read_bytes()[16:24])
def helper(name, *a): return subprocess.Popen([sys.executable, str(HERE / name), *map(str, a)])
def of(name): return [w for w in E.windows() if w['app_name'].lower().removesuffix('.exe') == name]

# ---- Notepad
@job
def notepad_save():
    text = 'Shopping list\nmilk, bread (2x)\n\u9e21\u86cb and caf\u00e9: 50% off?'
    do(f'open notepad\nkey notepad ctrl+n\ntype notepad "Shopping list"\nkey notepad return\ntype notepad "milk, bread (2x)"\nkey notepad return\ntype notepad "\u9e21\u86cb and caf\u00e9: 50% off?"\nkey notepad ctrl+shift+s\nwait notepad "Save as"\ntype notepad "{T / "list.txt"}"\nkey notepad return\nwait notepad list.txt')
    return until(lambda: (T / 'list.txt').read_text('utf-8-sig').replace('\r\n', '\n').replace('\r', '\n') == text)
@job
def notepad_long_text():  # every sign must arrive, also the unusual ones
    line = 'The quick brown fox jumps over 13 lazy dogs; (a+b)*c = 42, "quoted", it is 100% #1 @home \u4f60\u597d \u00fc\u00df\u00e9 \U0001f600. '; text = (line * 20).strip(); do(f'open notepad\nkey notepad ctrl+n'); pc('type', 'notepad', text)
    do(f'key notepad ctrl+shift+s\nwait notepad "Save as"\ntype notepad "{T / "long.txt"}"\nkey notepad return\nwait notepad long.txt'); return until(lambda: (T / 'long.txt').read_text('utf-8-sig').strip() == text)
@job
def notepad_replace():
    f = T / 'pets.txt'; f.write_text('cat one, cat two, category, a cat', 'utf-8')
    do(f'open "{f}"\nkey notepad ctrl+h\ntype notepad "cat" "Find"\ntype notepad "dog" "Replace"\nclick notepad "Replace all"\nkey notepad escape\nkey notepad ctrl+s'); return until(lambda: f.read_text('utf-8-sig') == 'dog one, dog two, dogegory, a dog')
@job
def notepad_append():
    f = T / 'diary.txt'; f.write_text('Monday: rain', 'utf-8'); do(f'open "{f}"\nkey notepad ctrl+end\nkey notepad return\ntype notepad "Tuesday: sun"\nkey notepad ctrl+s'); return until(lambda: f.read_text('utf-8-sig').split() == 'Monday: rain Tuesday: sun'.split())
@job
def notepad_two_windows():  # the right one of two windows of the same program
    a, b = T / 'first.txt', T / 'second.txt'; a.write_text('A', 'utf-8'); b.write_text('B', 'utf-8')
    do(f'open "{a}"\nopen "{b}"\nkey first.txt ctrl+end\ntype first.txt " one"\nkey first.txt ctrl+s\nkey second.txt ctrl+end\ntype second.txt " two"\nkey second.txt ctrl+s'); return until(lambda: a.read_text('utf-8-sig') == 'A one' and b.read_text('utf-8-sig') == 'B two')

# ---- small programs of Windows
@job
def calculator_sum():
    do('open calculator\nclick calculator Clear\n' + '\n'.join(f'click calculator "{x}"' for x in ('One', 'Two', 'Multiply by', 'Three', 'Four', 'Plus', 'Five', 'Six', 'Equals'))); return 'Display is 464' in ask('see', 'calculator', 'Display')
@job
def calculator_scientific():
    do('open calculator\nkey calculator alt+2\nwait calculator Scientific\nclick calculator Clear\nclick calculator Two\nclick calculator "\'X\' to the exponent"\nclick calculator One\nclick calculator Zero\nclick calculator Equals'); ok = '1,024' in ask('see', 'calculator', 'Display'); ask('key', 'calculator', 'alt+1'); return ok
@job
def character_map():
    was = H.kept(); do('open "Character Map"\ntype charmap "\u03a9mega 7" "Characters to copy :"\nclick charmap Copy'); got = {k: d for k, d in H.kept() or []}.get(13, b'').decode('utf-16-le').rstrip('\0'); H.put(was or []); return got == '\u03a9mega 7'
@job
def system_information(): return bool(do('open msinfo32\nclick msinfo32 Components\ndouble msinfo32 Components\nclick msinfo32 Display\nwait msinfo32 "Adapter"')) and 'dapter' in ask('see', 'msinfo32', 'dapter')
@job
def settings_page(): return bool(do('open settings\nclick systemsettings "Bluetooth & devices"\nclick systemsettings Mouse\nwait systemsettings "pointer speed"')) and 'ointer speed' in ask('see', 'systemsettings', 'pointer speed')
@job
def control_panel(): return bool(do('open "Control Panel"\nclick "Control Panel" "System and Security"\nwait "System and Security" "Security and Maintenance"')) and any(w['title'] == 'System and Security' for w in E.windows())
@job
def stopwatch():
    do('open clock\nclick clock Stopwatch\nclick clock Start\nwait clock Pause'); time.sleep(1); do('click clock Pause'); t = ask('see', 'clock', 'Stopwatch'); do('click clock Reset'); m = re.search(r'(\d+) seconds?\b', t); return bool(m) and 0 < int(m[1]) < 60
@job
def snipping_delay():
    do('open "Snipping Tool"\ntype snippingtool "5 second delay" "Snip Delay Dropdown Menu"'); ok = '5' in ask('see', 'snippingtool', 'second'); do('type snippingtool "No delay" "Snip Delay Dropdown Menu"'); return ok and 'No delay' in ask('see', 'snippingtool', 'delay')

# ---- files
@job
def explorer_folder():
    d = T / 'work'; d.mkdir(); do(f'open "{d}"\nkey work ctrl+shift+n\ntype work "Invoices 2027"\nkey work return'); return until(lambda: (d / 'Invoices 2027').is_dir())
@job
def explorer_rename():
    d = T / 'names'; d.mkdir(); (d / 'draft.txt').write_text('x'); do(f'open "{d}"\nclick names draft\nkey names f2\ntype names "final"\nkey names return'); return until(lambda: (d / 'final.txt').exists() and not (d / 'draft.txt').exists())
@job
def zip_files():
    d = T / 'pack'; d.mkdir(); (d / 'a.txt').write_text('alpha'); (d / 'b.txt').write_text('beta')
    do(f'open "7-Zip File Manager" "{d}"\nclick 7zfm a.txt\nkey 7zfm ctrl+a\nclick 7zfm Add\ntype "Add to Archive" "zip" "Archive format:"\ntype "Add to Archive" "{T / "pack.zip"}" "Archive:"\nclick "Add to Archive" OK'); return until(lambda: {n: zipfile.ZipFile(T / 'pack.zip').read(n) for n in ('a.txt', 'b.txt')} == {'a.txt': b'alpha', 'b.txt': b'beta'})
@job
def git_repository():
    d = T / 'project'; do(f'open "Git GUI"\nkey "Git Gui" ctrl+n\ntype "Git Gui" "{d}"\nkey "Git Gui" return'); return until(lambda: (d / '.git' / 'HEAD').exists())

# ---- Office
@job
def word_letter():
    f = T / 'letter.docx'; do(f'open Word\nclick winword "Blank document"\nwait winword Document\ntype winword "Dear Ms. Novak,"\nkey winword return\ntype winword "Thank you for your order no. 1138 (3 lamps)."\nkey winword return\ntype winword "Kind regards"\nkey winword f12\nwait winword "Save As"\ntype winword "{f}"\nkey winword return\nwait winword letter')
    return until(lambda: [p for p in words(f) if p] == ['Dear Ms. Novak,', 'Thank you for your order no. 1138 (3 lamps).', 'Kind regards'])
@job
def word_format():
    f = T / 'poster.docx'; do(f'open Word\nclick winword "Blank document"\nwait winword Document\ntype winword "Open day"\nkey winword ctrl+a ctrl+b ctrl+e\ntype winword "36" "Font Size"\nkey winword return\nkey winword f12\nwait winword "Save As"\ntype winword "{f}"\nkey winword return\nwait winword poster')
    x = until(lambda: zipfile.ZipFile(f).read('word/document.xml').decode()); return bool(x) and '<w:b/>' in x and 'w:jc w:val="center"' in x and '<w:sz w:val="72"/>' in x
@job
def excel_table():
    f = T / 'sales.xlsx'; rows = [('Month', 'Lamps', 'Desks'), ('January', '120', '45'), ('February', '95', '61'), ('March', '143', '38'), ('Total', '=SUM(B2:B4)', '=SUM(C2:C4)')]; s = 'open Excel\nclick excel "Blank workbook"\nwait excel Book\nkey excel ctrl+home\n'
    for r in rows: s += ''.join(f'type excel "{c}"\nkey excel tab\n' for c in r[:-1]) + f'type excel "{r[-1]}"\nkey excel return\n'
    do(s + f'key excel f12\nwait excel "Save As"\ntype excel "{f}"\nkey excel return\nwait excel sales'); return until(lambda: (c := cells(f)) and c['A1'] == 'Month' and c['B5'] == '358' and c['C5'] == '144' and c['C3'] == '61')
@job
def excel_format():
    f = T / 'price.xlsx'; do(f'open Excel\nclick excel "Blank workbook"\nwait excel Book\nkey excel ctrl+home\ntype excel "1234.5"\nkey excel return up\nkey excel ctrl+shift+4 ctrl+b\nkey excel f12\nwait excel "Save As"\ntype excel "{f}"\nkey excel return\nwait excel price')
    x = until(lambda: zipfile.ZipFile(f).read('xl/styles.xml').decode()); return bool(x) and '<b/>' in x and cells(f).get('A1') == '1234.5' and bool(re.search(r'numFmtId="(8|7|44|16[4-9])"', x))
@job
def powerpoint_title():
    f = T / 'talk.pptx'; do(f'open PowerPoint\nclick powerpnt "Blank Presentation"\nwait powerpnt Presentation1\nclick powerpnt "Click to add title"\ntype powerpnt "Our year in numbers"\nclick powerpnt "Click to add subtitle"\ntype powerpnt "December 2026"\nkey powerpnt escape\nkey powerpnt f12\nwait powerpnt "Save As"\ntype powerpnt "{f}"\nkey powerpnt return\nwait powerpnt talk')
    return until(lambda: re.findall(r'<a:t>([^<]*)', zipfile.ZipFile(f).read('ppt/slides/slide1.xml').decode()) == ['Our year in numbers', 'December 2026'])

# ---- pictures, sound, 3D
@job
def paint_size():
    f = T / 'small.png'; do(f'open Paint\nkey mspaint ctrl+e\ntype mspaint "640" "Width:"\ntype mspaint "360" "Height:"\nclick mspaint OK\nwait mspaint "640 \u00d7 360"\nkey mspaint ctrl+s\nwait mspaint "Save as"\ntype mspaint "{f}"\nkey mspaint return\nwait mspaint small'); return until(lambda: size(f) == (640, 360))
@job
def paint_drawing():  # a house, drawn with the mouse, compared with the plan point by point
    f = T / 'house.png'; svg = '<svg viewBox="0 0 400 300"><rect width="400" height="300" fill="lightblue"/><rect y="220" width="400" height="80" fill="limegreen"/><circle cx="60" cy="55" r="30" fill="gold" stroke="orange" stroke-width="3"/><rect x="130" y="130" width="150" height="110" fill="khaki" stroke="black" stroke-width="3"/><path d="M115 135 L205 60 L295 135 Z" fill="firebrick" stroke="black" stroke-width="3"/><rect x="185" y="175" width="40" height="65" fill="sienna" stroke="black" stroke-width="2"/><rect x="145" y="155" width="28" height="28" fill="white" stroke="black" stroke-width="2"/><circle cx="216" cy="210" r="3" fill="black"/></svg>'
    pc('draw', 'paint', 'size=800x600', stdin=svg); do(f'key mspaint ctrl+s\nwait mspaint "Save as"\ntype mspaint "{f}"\nkey mspaint return\nwait mspaint house')
    def right():
        from PIL import Image
        im = Image.open(f).convert('RGB'); z = im.width / 400; near = lambda x, y, c: sum(abs(a - b) for a, b in zip(im.getpixel((int(x * z), int(y * z))), c)) < 90
        return im.size == (800, 600) and all(near(*q) for q in ((300, 40, (173, 216, 230)), (30, 270, (50, 205, 50)), (60, 55, (255, 215, 0)), (250, 200, (240, 230, 140)), (205, 100, (178, 34, 34)), (200, 200, (160, 82, 45)), (159, 169, (255, 255, 255))))
    return until(right)
@job
def vlc_play():
    f = T / 'tone.wav'; w = wave.open(str(f), 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(8000); w.writeframes(b'\0\0' * 8000 * 40); w.close()
    do(f'open "VLC media player"\n?key "VLC media player updates" alt+n\nkey "VLC media player" ctrl+o\nwait vlc "Select one or more files"\ntype vlc "{f}"\nkey vlc return\nwait vlc tone.wav'); return any('tone.wav' in w['title'] for w in of('vlc'))
@job
def slice_cube():
    v = [(x, y, z) for z in (0, 20) for y in (0, 20) for x in (0, 20)]; tri = [(0, 2, 3), (0, 3, 1), (4, 5, 7), (4, 7, 6), (0, 1, 5), (0, 5, 4), (2, 6, 7), (2, 7, 3), (0, 4, 6), (0, 6, 2), (1, 3, 7), (1, 7, 5)]; f, g = T / 'cube.stl', T / 'cube.bgcode'
    f.write_text('solid c\n' + ''.join('facet normal 0 0 0\nouter loop\n' + ''.join('vertex %d %d %d\n' % v[i] for i in q) + 'endloop\nendfacet\n' for q in tri) + 'endsolid c\n')
    do(f'open PrusaSlicer\n?wait prusa-slicer "App Update available" 5\n?click "App Update available" Cancel\nkey prusa-slicer ctrl+i\nwait prusa-slicer "Choose one or more files"\ntype prusa-slicer "{f}"\nkey prusa-slicer return\nwait prusa-slicer "cube.stl"\nkey prusa-slicer ctrl+r\nwait prusa-slicer "Export G-code" 40\nkey prusa-slicer ctrl+g\nwait prusa-slicer "Save"\ntype prusa-slicer "{g}"\nkey prusa-slicer return'); return until(lambda: g.stat().st_size > 20000 and g.read_bytes()[:4] == b'GCDE', 12)

# ---- web pages
FORM = '''<title>Order</title><h1>Order</h1><form onsubmit="event.preventDefault();document.body.innerHTML='<h1>Thanks '+n.value+', '+q.value+' x '+c.value+(g.checked?', gift':'')+'</h1>'"><label>Your name <input id=n></label><label>Colour <select id=c><option>red<option>blue<option>green</select></label><label>Quantity <input id=q type=number value=1></label><label><input id=g type=checkbox> Gift wrap</label><button>Continue</button></form>'''
@job
def web_form():
    f = T / 'form.html'; f.write_text(FORM, 'utf-8'); u = f.as_uri()
    new = f'new_tab({u!r})\nwait_for_load()\nfill("Your name", "Mia Chen")\nfill("Colour", "blue")\nfill("Quantity", "3")\nfill("Gift wrap", True)\nclick("Continue")\nprint(text())'
    old = f'new_tab({u!r})\nwait_for_load()\njs("n.value=\'Mia Chen\';c.value=\'blue\';q.value=3;g.checked=true;0")\nr=js("(()=>{{const b=document.querySelector(\'button\').getBoundingClientRect();return [b.x+b.width/2,b.y+b.height/2]}})()")\nclick_at_xy(*r)\nimport time; time.sleep(.5)\nprint(js("document.body.innerText"))'
    return 'Thanks Mia Chen, 3 x blue, gift' in pc('web', stdin=old if other else new)
@job
def web_covered():  # a page is clicked although another window lies over the browser
    f = T / 'count.html'; f.write_text('<title>Counter</title><button style="font-size:40px;margin:60px" onclick="this.textContent=\'pressed \'+(window.n=(window.n||0)+1)">Press here</button>', 'utf-8'); pc('web', stdin=f'new_tab({f.as_uri()!r})\nwait_for_load()'); c = helper('cover.py', T / 'c.log', 'all'); time.sleep(1.5)
    out = pc('web', stdin='r=js("(()=>{const b=document.querySelector(\'button\').getBoundingClientRect();return [b.x+b.width/2,b.y+b.height/2]})()")\nclick_at_xy(*r)\nimport time; time.sleep(.4)\nprint(js("document.querySelector(\'button\').textContent"))'); c.kill(); return 'pressed 1' in out

# ---- trouble
@job
def drawn_program():  # shows no controls at all
    log = T / 'blind.log'; p = helper('blind.py', log); time.sleep(2); do('click "Blind App" CONTINUE\ntype "Blind App" "hello 42"'); r = log.read_text('utf-8') if log.exists() else ''; p.kill(); return 'clicked CONTINUE' in r and 'typed hello 42' in r
@job
def covered_window():  # another window lies over it: the click must reach the right one, and only that
    a, b = T / 'under.log', T / 'over.log'; p = helper('blind.py', a); time.sleep(1.5); q = helper('cover.py', b); time.sleep(1.5); do('click "Blind App" CONTINUE'); r = a.read_text('utf-8') if a.exists() else ''; [x.kill() for x in (p, q)]; return 'clicked CONTINUE' in r and not b.exists()
@job
def frozen_program():  # stops answering in the middle of the work
    log = T / 'frozen.log'; f = T / 'shaky.cmd'; os.environ['X'] = '1'; out = do(f'open "{HOME / ".pc/py/Scripts/pythonw.exe"}" "{HERE / "shaky.py"}" "{log}"\nwait "Shaky App" READY\nclick "Shaky App" WORK\nwait "Shaky App" DONE'); r = log.read_text('utf-8') if log.exists() else ''; return 'froze' in r and 'worked' in r

BEGUN = [0]
def started_here(w):
    if other and H.born(w['pid']) > BEGUN[0]: return True  # an older version does not write down what it starts: a program that was born during the job
    try: k = json.loads((pathlib.Path(os.environ.get('PC_HOME') or HOME / '.pc') / 'tmp/started.json').read_text('utf-8'))
    except (OSError, ValueError): return False
    if w['cls'] == 'CabinetWClass': return any(p.name == w['title'].split(' - ')[0] for p in T.rglob('*') if p.is_dir()) or w['title'].split(' - ')[0] in ('Control Panel', 'System and Security')
    return abs(k.get(str(w['pid']), 0) - H.born(w['pid'])) < .01
def clean_(title): return re.split(r' [-\u2013\u2014] ', re.sub(r'^[*\u25cf\u2022\s]+', '', title))[0].strip().lower()
def tidy(before):  # closes what pc has started during this job, without saving. A window somebody else opened meanwhile is not touched, whatever program it is
    end = time.time() + 9
    while time.time() < end:
        new = [w for w in E.windows() if w['id'] not in before and (started_here(w) or any(clean_(w['title']) == f.name.lower() for f in T.iterdir()))]  # or it shows a file of this test, in a program that was open before
        if not new: return
        for w in new:
            try:
                n = next((n for n in E.tree(w['hwnd'], secs=2) if (n['name'] or '').replace('\u2019', "'").lower() in ("don't save", 'no', 'discard') and n['ref_id'] and n['role'] == 'button'), None)
                if n: E.act(n['ref_id'], 'press')
                elif w['app_name'].lower() == 'notepad.exe' and w['title'].startswith('*'): H.press(w['hwnd'], 'ctrl+w')
                elif w['cls'] in ('NUIDialog', '#32770') and H.U.GetWindow(w['hwnd'], 4): H.press(w['hwnd'], 'escape', True)  # a box that only complains, or a window for saving: nothing behind it can be closed as long as it is open. One that belongs to nobody is a program that looks like a box
                else: H.U.PostMessageW(w['hwnd'], 16, 0, 0)
            except Exception: H.U.PostMessageW(w['hwnd'], 16, 0, 0)
        time.sleep(.35)

def run(jobs, what):  # one after the other; what each has opened is closed again. The results go into a file, so that versions can be compared
    out = {}; start = time.time()
    for f in jobs:
        if names and f.__name__ not in names: continue
        LOG.clear(); before = {w['id'] for w in E.windows()}; BEGUN[0] = time.time()
        try: ok = bool(f())
        except Exception as e: ok = False; LOG.append((0, 'bench', 1, repr(e)))
        secs = sum(l[0] for l in LOG); out[f.__name__] = {'ok': ok, 'secs': round(secs, 2), 'calls': len(LOG)}; print(f"{'PASS' if ok else 'FAIL'}  {f.__name__:22} {secs:6.1f} s  {len(LOG)} call{'s' if len(LOG) != 1 else ''}", flush=True)
        if not ok: (T / f'{f.__name__}.log').write_text('\n'.join(f'[{t:.1f} s] {c}:\n{o}' for t, c, _, o in LOG), 'utf-8')  # everything it said, for whoever looks for the reason
        if not ok or '--show' in args: print('\n'.join(f'      [{t:.1f} s] {c}: ' + (o if '--show' in args else o[-900:]).replace('\n', '\n        ') for t, c, _, o in LOG), flush=True)
        tidy(before)
    if '--dev' in args: (COPY / 'pc.py').touch()  # the pc that was awake for this copy sees that its files have changed, and goes
    good = [v for v in out.values() if v['ok']]; print(f"\n{len(good)} of {len(out)} done right, {sum(v['secs'] for v in out.values()):.0f} s in pc, {sum(v['calls'] for v in out.values())} calls, {time.time() - start:.0f} s in all"); name = 'old' if other else 'new'
    d = pathlib.Path(tempfile.gettempdir()) / f'{what}-{name}.json'; d.write_text(json.dumps({**(json.loads(d.read_text()) if d.exists() and names else {}), **out}, indent=1)); print(d); return len(good) < len(out)
if __name__ == '__main__': sys.exit(run(JOBS, 'parts'))
