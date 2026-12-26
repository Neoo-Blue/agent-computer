"""Whole jobs on a real screen, each from one sentence: pc task does them, and what truly came of them is looked at, never what it says about itself. Real mouse, real keyboard: nobody else can work meanwhile.

  python test/task_jobs.py [NAME ..] [--dev]        --dev: the code of this folder, without installing it
  python test/task_jobs.py [NAME ..] --old          the same sentences given to a fresh agent with the installed pc and its guide, as it was done before
  python test/task_jobs.py [NAME ..] --twice        each job a second time with other content, to see what was learned"""
import atexit, http.server, json, os, pathlib, random, re, shutil, subprocess, sys, tempfile, threading, time, urllib.parse
sys.stdout.reconfigure(encoding='utf-8'); HERE = pathlib.Path(__file__).resolve().parent; HOME = pathlib.Path(os.environ.get('PC_HOME') or pathlib.Path.home() / '.pc'); T = pathlib.Path(tempfile.mkdtemp(prefix='pc-jobs-')); PY = str(pathlib.Path.home() / '.pc/py/Scripts/python.exe')
ARGS = [a for a in sys.argv[1:] if not a.startswith('--')]; DEV, OLD, TWICE = ('--dev' in sys.argv, '--old' in sys.argv, '--twice' in sys.argv); CODE = None; JOBS = []; ROUND = [0]
if DEV: CODE = T / 'code'; CODE.mkdir(); [shutil.copy(p, CODE) for p in HERE.parent.glob('pc*.py')]
PC = [PY, str(CODE / 'pc_go.py')] if DEV else [str(pathlib.Path.home() / '.pc/bin/pc.exe')]
def job(f): JOBS.append(f); return f
def until(f, secs=3):
    end = time.time() + secs
    while True:
        try:
            if v := f(): return v
        except (OSError, ValueError, UnicodeError): pass
        if time.time() > end: return None
        time.sleep(.1)
def pick(*a): return a[ROUND[0] % len(a)]   # other content in the second round
def text(p): return pathlib.Path(p).read_bytes().decode('utf-8-sig', 'replace').replace('\r\n', '\n')

@job
def list_():
    """A list written and saved"""
    f = T / pick('list.txt', 'tools.txt'); w = pick(['milk', 'bread', 'eggs'], ['hammer', 'saw', 'nails'])
    yield f'In Notepad write a list with {w[0]}, {w[1]} and {w[2]}, each on its own line, and save it as {f}'
    yield until(lambda: [l.strip().casefold() for l in text(f).split('\n') if l.strip()] == w)
@job
def sum_():
    """A sum worked out in one program and written down in another"""
    f = T / pick('sum.txt', 'sum2.txt'); a, b = pick((1234, 5678), (4321, 8765))
    yield f'Work out {a} times {b} with the Calculator, and write only the result into a text file with Notepad: {f}'
    yield until(lambda: re.sub(r'\D', '', text(f)) == str(a * b))
@job
def sorted_():
    """Files put into a new folder"""
    d = T / pick('mixed', 'mixed2'); d.mkdir(exist_ok=True); kind, name = pick(('jpg', 'pictures'), ('csv', 'tables')); [(d / n).write_text('x') for n in (f'a.{kind}', f'b.{kind}', f'c.{kind}', 'notes.txt', 'plan.md')]
    yield f'In the folder {d} make a new folder called {name} and move the three {kind} files into it. Do it in the File Explorer.'
    yield until(lambda: sorted(p.name for p in (d / name).iterdir()) == [f'a.{kind}', f'b.{kind}', f'c.{kind}'] and sorted(p.name for p in d.iterdir()) == sorted([name, 'notes.txt', 'plan.md']))
SENT = []
PAGE = '''<!doctype html><title>Members</title><style>body{font:16px sans-serif;margin:40px;max-width:640px}label{display:block;margin:12px 0 4px}#nag{position:fixed;inset:0;background:#0008;display:none}#nag div{background:#fff;margin:160px auto;width:340px;padding:24px}</style>
<h1>New member</h1><form id=f><label>Full name<br><input name=name></label><label>E-mail<br><input name=mail type=email></label><label>Group<br><select name=group><option>Choose<option>Swimming<option>Climbing<option>Chess</select></label>
<label><input type=checkbox name=news checked> Send me the newsletter</label><label>Remarks<br><textarea name=remarks rows=3></textarea></label><p><button>Add member</button></form><p id=done></p><div id=nag><div>Get 10 % off your first course!<p><button onclick="nag.style.display='none'">Not now</button> <button>Yes, please</button></div></div>
<script>setTimeout(()=>{if(!window.quiet)nag.style.display='block'},2500);f.onsubmit=async e=>{e.preventDefault();await fetch('/add',{method:'POST',body:new URLSearchParams(new FormData(f))});done.textContent='Member added';f.reset()}</script>'''
class Site(http.server.BaseHTTPRequestHandler):
    def do_GET(s): b = PAGE.encode(); s.send_response(200); s.send_header('Content-Type', 'text/html; charset=utf-8'); s.send_header('Content-Length', str(len(b))); s.end_headers(); s.wfile.write(b)
    def do_POST(s): SENT.append(dict(urllib.parse.parse_qsl(s.rfile.read(int(s.headers['Content-Length'])).decode()))); s.send_response(204); s.end_headers()
    def log_message(s, *a): pass
@job
def members():
    """A form on a page nobody knows, with an advertisement that comes up in the middle"""
    web = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Site); threading.Thread(target=web.serve_forever, daemon=True).start(); SENT.clear(); a, b = pick((('Anna Berg', 'anna@berg.example', 'Climbing'), ('Tom Li', 'tom@li.example', 'Chess')), (('Ida Moss', 'ida@moss.example', 'Swimming'), ('Jon Falk', 'jon@falk.example', 'Climbing')))
    yield f'On http://127.0.0.1:{web.server_port}/ add two members: {a[0]} ({a[1]}, {a[2]}) and {b[0]} ({b[1]}, {b[2]}). Neither of them wants the newsletter.'
    yield until(lambda: [(s.get('name'), s.get('mail'), s.get('group'), s.get('news')) for s in SENT] == [(*a, None), (*b, None)]); web.shutdown()
@job
def picture_():
    """Two shapes drawn and saved"""
    f = T / pick('flag.png', 'sign.png')
    yield f'In Paint draw a large blue rectangle that is filled with blue, and inside it a smaller circle filled with yellow. Save the picture as {f}'
    def right():
        from PIL import Image
        im = Image.open(f).convert('RGB'); p = list(im.resize((200, 150)).getdata()); blue = sum(b > 130 and r < 110 and g < 170 for r, g, b in p); yellow = sum(r > 190 and g > 170 and b < 120 for r, g, b in p); return blue > 1500 and 150 < yellow < blue * 2
    yield until(right)
@job
def character():
    """A program with nothing but one dialog"""
    c, name = pick(('\u20ac', 'euro sign'), ('\u00a7', 'section sign')); subprocess.run('echo.|clip', shell=True)
    yield f'With the Character Map copy the {name} ({c}) to the clipboard.'
    yield until(lambda: subprocess.run(['powershell', '-NoProfile', '-Command', '[Console]::OutputEncoding=[Text.Encoding]::UTF8; Get-Clipboard'], capture_output=True, encoding='utf-8').stdout.strip() == c)

def windows(): return {w['id']: w for w in json.loads(subprocess.run([PY, '-c', 'import json,sys;sys.path.insert(0,sys.argv[1]);import pc_eyes as E;print(json.dumps(E.windows()))', str(CODE or HERE.parent)], capture_output=True, encoding='utf-8').stdout or '[]')}
def shut(had):   # only what has come up since: closed as a person closes it, what is not saved is thrown away
    for i, w in windows().items():
        if i not in had: subprocess.run([*PC, 'close', i, 'discard'], capture_output=True, timeout=40)
def do(sentence):
    t = time.perf_counter()
    if OLD: r = subprocess.run(['claude', '-p', sentence, '--model', 'opus', '--effort', 'low', '--allowedTools', 'Bash(pc *)', 'Skill', '--permission-prompts', 'none', '--no-session-persistence'], capture_output=True, encoding='utf-8', errors='replace', timeout=420, env={k: v for k, v in os.environ.items() if not k.startswith(('CLAUDE', 'ANTHROPIC'))}, stdin=subprocess.DEVNULL)
    else:
        q = subprocess.Popen([*PC, 'task', sentence], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding='utf-8', errors='replace'); said = []; end = threading.Timer(420, q.kill); end.start()
        for l in q.stdout: said.append(l); '--show' in sys.argv and print('    ' + l.rstrip()[:230], flush=True)
        q.wait(); end.cancel(); return time.perf_counter() - t, ''.join(said)
    return time.perf_counter() - t, (r.stdout or '') + (r.stderr or '')
if __name__ == '__main__':
    atexit.register(shutil.rmtree, T, True); bad = 0; rows = []
    if DEV: subprocess.run([*PC, 'see'], capture_output=True, timeout=60); time.sleep(3); atexit.register(lambda: subprocess.run([*PC, 'sleep'], capture_output=True, timeout=60))
    for f in JOBS:
        name = f.__name__.strip('_')
        if ARGS and name not in ARGS: continue
        for ROUND[0] in range(2 if TWICE else 1):
            had = windows(); g = f(); s = next(g)
            try: secs, said = do(s); right = bool(next(g)); next(g, None)
            except subprocess.TimeoutExpired: secs, said, right = 420, 'time is up', False
            bad += not right; rows.append((name, ROUND[0] + 1, right, secs)); print(f'{"PASS" if right else "FAIL"} {name} {"again " if ROUND[0] else ""}{secs:.1f} s', flush=True); tail = [l for l in said.strip().split('\n') if l.strip()]
            print('     ' + '\n     '.join(l[:230] for l in (tail[-2:] if right or '--show' in sys.argv else tail[-40:])), flush=True); shut(had)
    print(f'{len(rows) - bad} of {len(rows)} right, {sum(r[3] for r in rows):.0f} s'); sys.exit(bool(bad))
