# What was made on a website goes into a file: save(path) finds the way by itself. On pages of our own that ask as the known ones do, in an invisible Chrome that is started and stopped here
import ctypes, functools, http.server, json, os, pathlib, re, shutil, struct, subprocess, sys, tempfile, threading, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); sys.stdout.reconfigure(encoding='utf-8'); import pc_web as W, pc_save as V, pc_look as K
T = pathlib.Path(tempfile.mkdtemp(prefix='pcfetch')); import atexit; atexit.register(shutil.rmtree, T, True); bad = []
def check(ok, name, more=''): ok or bad.append(name); print('ok  ' if ok else 'BAD ', name, '' if ok else more)
# ---- which thing on a page is meant: names as they stand on real websites
def R(name, role='button', **k): return {'i': 0, 'role': role, 'name': name, 'value': '', 'new': False, 'in': False, 'opts': [], 'off': False, 'away': False, **k}
def first(e, *rows, open_=False, tried=None, **k): s = V.next_step([R(r, **k) if isinstance(r, str) else {**r, **k} for r in rows], e, tried or {}, open_); return s and (s[2] if s[0] == 'choose' else (s[1] or {}).get('name') if s[0] == 'press' else (s[0], (s[1] or {}).get('name')))
for name, got, want in (
    ('a menu that may hold it', first('svg', 'Page menu', 'Share', 'Undo'), 'Page menu'), ('Export before Download in a menu', first('svg', 'Edit', 'Export', 'Download', 'Preferences', new=True), 'Export'), ('the kind', first('svg', 'PNG', 'SVG', 'Transparent', new=True, role='menuitem'), 'SVG'),
    ('a file, and not the settings', first('txt', R('Download CyberChef', 'link'), 'Save recipe', 'Save output to file', 'Copy raw output'), 'Save output to file'), ('the plain kind before the special one', first('html', 'Markdown', 'HTML', 'Styled HTML', 'PDF', new=True), 'HTML'),
    ('no ending: what the page has', first('', 'Open (.gantt file)', 'Save As (.gantt file)', 'Import / Export'), 'Save As (.gantt file)'), ('kind and word together', first('svg', 'Close export', 'Download PNG', 'Download SVG', 'Go premium', new=True), 'Download SVG'),
    ('a link that leads away is left', first('svg', R('Download', 'link', away=True), 'File'), 'File'), ('Save alone may publish', first('svg', 'Save', 'Share'), None), ('Save Regex too', first('json', 'Save Regex'), None), ('but not in the window of Export', first('svg', 'Save', 'Cancel', open_=True, tried={('button', 'export'): 1}, **{'in': True}), 'Save'),
    ('a list of kinds', first('svg', R('Format', 'list', value='PNG', opts=['PNG', 'JPEG', 'SVG']), 'Export', open_=True, **{'in': True}), 'SVG'), ('a name first', first('json', R('File name', 'field'), 'Export', open_=True, **{'in': True}), ('fill', 'File name')), ('a window that wants an account', first('svg', 'Sign in with Google', 'Sign up', 'Close', open_=True, **{'in': True}), ('leave', 'Close')),
    ('in Chinese', first('png', '\u6587\u4ef6', '\u5bfc\u51fa PNG', '\u5206\u4eab'), '\u5bfc\u51fa PNG'), ('nothing of the kind', first('svg', 'Undo', 'Redo'), None)): check(got == want, name, f'{got!r}, not {want!r}')
# ---- the whole way, in a browser
give = "function give(name,text,type){const l=document.createElement('a');l.href=window.URL.createObjectURL(new Blob([text],{type:type||'text/plain'}));l.download=name;document.body.append(l);l.click();l.remove()}const SVG='<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"30\" height=\"20\"><circle r=\"9\"/></svg>';function show(i,on){document.getElementById(i).style.display=on===false?'none':'block'}"
page = lambda title, body, more='': f'<title>{title}</title><script>{give}{more}</script><style>.d{{display:none;position:fixed;inset:40px;background:#eee}}</style>{body}'
P = {'plain': page('Plain', '<button onclick="give(\'drawing.svg\',SVG)">Download SVG</button><button onclick="give(\'drawing.png\',\'x\')">Download PNG</button><a href="away.html">Download</a>'), 'away': page('Away', 'gone'),
     'menu': page('Menu', '<button onclick="show(\'m\')">Page menu</button><button onclick="document.title=\'published\'">Save</button><div id=m style="display:none"><div role=menuitem onclick="show(\'k\')">Export</div><div role=menuitem>Preferences</div></div><div id=k style="display:none"><div role=menuitem onclick="give(\'a.png\',\'x\')">PNG</div><div role=menuitem onclick="give(\'a.svg\',SVG)">SVG</div></div>'),
     'window': page('Window', '<button onclick="show(\'w\')">Export</button><div id=w class=d role=dialog>What kind? <label>Format <select id=f><option>PNG<option>SVG</select></label><label>File name <input id=n></label><button onclick="show(\'w\',false)">Cancel</button><button onclick="n.value&&give(n.value+\'.\'+f.value.toLowerCase(),f.value==\'SVG\'?SVG:\'x\')">Save</button></div>'),
     'asks': page('Asks', '<button onclick="const n=prompt(\'Please enter a filename:\',\'download.dat\');n&&give(n,\'hello lamp\')">Save output to file</button><button>Copy output</button>'),
     'account': page('Account', '<button onclick="show(\'s\')">Download</button><button onclick="show(\'m\')">File</button><div id=s class=d role=dialog>Sign in to go on <button>Sign in</button><button onclick="show(\'s\',false)">Close</button></div><div id=m style="display:none"><div role=menuitem onclick="give(\'b.json\',\'[1]\')">Export as JSON</div></div>'),
     'slow': page('Slow', '<button onclick="show(\'p\');setTimeout(()=>{show(\'p\',false);give(\'page.html\',\'<h1>Lamp</h1>\')},3200)">Export document</button><p id=p style="display:none">Preparing HTML...</p>'),
     'other': page('Other', '<button onclick="give(\'c.png\',\'x\')">Export</button>'), 'tab': page('Tab', '<button onclick="window.open(window.URL.createObjectURL(new Blob([SVG],{type:\'image/svg+xml\'})))">Export as SVG</button>'),
     'none': page('None', '<h1>An article</h1><p>Words</p><button onclick="document.title=\'published\'">Save</button>'), 'picker': page('Picker', '<button onclick="window.showSaveFilePicker?document.title=\'a window of the system\':give(\'d.csv\',\'a,b\')">Save to disk</button>'),
     'divs': page('Divs', '<div style="cursor:pointer" onclick="show(\'q\')">Export</div><div id=q style="display:none"><div style="cursor:pointer" onclick="give(\'e.svg\',SVG)">Vector (.svg)</div></div>')}
for f, h in P.items(): (T / f'{f}.html').write_text('<!doctype html><meta charset=utf-8>' + h, 'utf-8')
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(s, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=str(T))); threading.Thread(target=srv.serve_forever, daemon=True).start(); U = f'http://127.0.0.1:{srv.server_port}/'
exe = next(str(p) for r in ('PROGRAMFILES', 'PROGRAMFILES(X86)', 'LOCALAPPDATA') for q in ('Google/Chrome/Application/chrome.exe', 'Microsoft/Edge/Application/msedge.exe') if os.environ.get(r) and (p := pathlib.Path(os.environ[r]) / q).exists()) if os.name == 'nt' else shutil.which('google-chrome') or shutil.which('chromium') or '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
D = T / 'down'; D.mkdir(); (T / 'profile/Default').mkdir(parents=True); (T / 'profile/Default/Preferences').write_text(json.dumps({'download': {'default_directory': str(D), 'prompt_for_download': False}}))  # what the pages give lands here, and not with the person
c = subprocess.Popen([exe, '--headless=new', '--remote-debugging-port=0', f'--user-data-dir={T / "profile"}', '--no-first-run', '--window-size=1200,800', *(['--password-store=basic', '--use-mock-keychain'] if os.name != 'nt' else []), 'about:blank'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); a = T / 'profile/DevToolsActivePort'; end = time.time() + 15
if os.name == 'nt':  # it ends with this test, however that one ends: nobody sees such a browser, and thirty processes of them were found
    K32 = ctypes.WinDLL('kernel32'); K32.CreateJobObjectW.restype = ctypes.c_void_p; JOB = K32.CreateJobObjectW(None, None); how = ctypes.create_string_buffer(144); struct.pack_into('<I', how, 16, 0x2000); K32.SetInformationJobObject(ctypes.c_void_p(JOB), 9, how, 144); K32.AssignProcessToJobObject(ctypes.c_void_p(JOB), ctypes.c_void_p(int(c._handle)))
else: atexit.register(lambda: c.poll() is None and c.kill())
while not (a.exists() and len(a.read_text().split()) > 1) and time.time() < end: time.sleep(.05)
port, path = a.read_text().split()[:2]; POP = "(()=>{const b=[...document.querySelectorAll('[role=dialog] button')].find(b=>/reject/i.test(b.innerText));if(b){b.click();return b.innerText}return ''})()"
b = W.Browser(int(port), path, tabfile=T / 'tab'); said = []
real = W.helpers; W.helpers = lambda b_, say, *a: real(b_, say, *a) | {'print': say}; O = T / 'out'; O.mkdir()
def go(site, call, name, want, file='', holds=''):
    said.clear(); t = time.perf_counter(); old = sys.stderr; import io; sys.stderr = io.StringIO()
    try: W.run(f'new_tab("{U}{site}.html"); wait_for_load()\nprint({call})\nprint("title", js("document.title"))' if '\n' not in call else f'new_tab("{U}{site}.html"); wait_for_load()\n{call}', b, say=lambda *x: said.append(' '.join(map(str, x))), pictures=str(T), folder=str(O)); err = sys.stderr.getvalue()
    finally: sys.stderr = old
    out = '\n'.join(said) + err; ok = re.search(want, out, re.S) is not None and (not file or (O / file).exists() and holds in (O / file).read_text('utf-8', 'replace')); check(ok, f'{name} ({1000 * (time.perf_counter() - t):.0f} ms)', f'\n     {out[:700]!r} {[x.name for x in O.iterdir()]}')
go('plain', 'save("a1.svg")', 'one button does it, and the link that leads away is left', r'a1\.svg \(\d+ bytes.*, by Download SVG\s+title Plain', 'a1.svg', '<circle'); go('menu', 'save("a2.svg")', 'through two menus, and Save is not pressed', r'by Page menu > Export > SVG\s+title Menu', 'a2.svg', '<circle')
go('window', 'save("a3.svg")', 'a window with a list of kinds that wants a name', r'by Export > SVG > Save', 'a3.svg', '<circle'); go('asks', 'save("a4.txt")', 'a page that asks for the name', r'a4\.txt \(10 bytes, 1 line\), by Save output to file', 'a4.txt', 'hello lamp')
go('account', 'save("a5.json")', 'a window that wants an account is closed, and another way taken', r'by Download > File > Export as JSON', 'a5.json', '[1]'); go('slow', 'save("a6.html")', 'a page that works on it for a while', r'by Export document', 'a6.html', 'Lamp')
go('other', 'save("a7.svg")', 'only another kind: that is said, and the file is there', r'no \.svg came out of this page, only \S*a7\.png', 'a7.png'); go('tab', 'save("a8.svg")', 'the page shows it in a tab of its own', r'a8\.svg \(.*title Tab', 'a8.svg', '<circle')
go('none', 'save("a9.svg")', 'nothing of the kind: what may publish is only named', r'no file came out.*may keep it with the website'); go('none', 'save("a9.pdf")', 'a page without an export, as a PDF', r'a9\.pdf .*as it would be printed.*title None', 'a9.pdf', '%PDF')
go('picker', 'save("b1.csv")', 'no window of the system', r'b1\.csv.*title Picker', 'b1.csv', 'a,b'); go('divs', 'save("b2.svg")', 'things that only look like buttons', r'by Export > Vector \(\.svg\)', 'b2.svg', '<circle')
go('plain', 'save("b3")', 'no ending: the one of the page', r'b3\.svg ', 'b3.svg', '<circle'); go('plain', 'save("a1.svg")', 'what is there already stays', 'is there already'); go('plain', 'save("a1.svg", over=True)', 'unless it is to be written over', r'a1\.svg \(')
go('menu', 'save("b4.png", "Page menu")', 'along a name that was given', r'by Page menu > Export > PNG', 'b4.png'); go('plain', 'save("nowhere/x.svg")', 'a folder that is not there', 'there is no folder'); check(not list(D.iterdir()), 'nothing is left in the folder for downloads', [x.name for x in D.iterdir()])
# ---- the points of a picture are those of the page
from PIL import Image
pic = lambda w, h: Image.new('RGB', (w, h), 'white')
im, at = K.sheet([(pic(1920, 998), 'x', 1)], 'one\ntwo'); check(at == [(0, 0, 1920, 998)], 'a large page stays as it is', at); im, at = K.sheet([(pic(1300, 700), 'x', 1)], ''); check(at == [(0, 0, 1300, 700)] and im.size == (1300, 700), 'a small one too', at)
im, at = K.sheet([(pic(1920, 998), 'x', 1)], 'one', space=K.OLDER); check(at[0][2] <= 1568 and im.height > at[0][3] + 20, 'a model that sees less gets a smaller one, and is told', (at, im.size)); im, at = K.sheet([(pic(1920, 998), 'x', 2)], ''); check(at[0][2] == 1568, 'a window as before', at)
got = []; W.SHOWS[0] = lambda im, title, points=False: got.append((im.size, points)); W.run(f'new_tab("{U}plain.html"); wait_for_load()\ncdp("Emulation.setDeviceMetricsOverride", width=1000, height=600, deviceScaleFactor=1.5, mobile=False)\nshow()', b, say=print, pictures=str(T)); check(got == [((1000, 600), True)], 'on a screen that is set to 150 % as well', got)
try: b.call('Browser.close', secs=2)
except (W.Fail, OSError): pass
try: c.wait(8)
except subprocess.TimeoutExpired: pass
srv.shutdown(); print('\nFAILED: ' + ', '.join(bad) if bad else '\nall passed'); sys.exit(bool(bad))
