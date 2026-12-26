"""The exam: the same jobs for two ways of working, several times each. What counts is what is there afterwards, never what either way says of itself. Real mouse, real keyboard, one job at a time.

  exam.py warm                      every program once, so that none of them greets a job with its first start; then keeps how the programs and folders look
  exam.py validate [N ..]           are the jobs sound? Untouched: wrong. Done by a script: right. Nearly right: wrong
  exam.py run SEED ROUNDS [N ..]    each job ROUNDS times with each way; goes on where it stopped
  exam.py one N new|old             a single run that counts for nothing
It prints numbers of jobs, never what they are: who runs the exam need not know them. Everything about a run lies in C:\\exam\\out"""
import base64, ctypes, hashlib, http.server, importlib.util, json, os, pathlib, random, re, shutil, subprocess, sys, threading, time, traceback, urllib.parse
from ctypes import wintypes as W
import psutil
from PIL import ImageGrab
sys.stdout.reconfigure(encoding='utf-8'); X = pathlib.Path(r'C:\exam'); OUT = X / os.environ.get('EXAM_OUT', 'out'); OUT.mkdir(exist_ok=True); FILE = X / os.environ.get('EXAM_JOBS', 'jobs.py'); HOME = pathlib.Path.home(); PY = str(HOME / '.pc/py/Scripts/python.exe'); CORE = X / 'core'; U = ctypes.windll.user32; U.SetProcessDPIAware()
ENV = {**os.environ, 'PATH': f'{X / "bin"};{HOME / ".pc/bin"};' + os.environ['PATH'], 'FAR_PORT': '8766', 'PC_TASK_LOG': '1', 'PYTHONUTF8': '1'}
FOLDERS = [HOME / n for n in ('Desktop', 'Documents', 'Downloads', 'Pictures', 'Music', 'Videos')]; ROAM, LOCAL = pathlib.Path(os.environ['APPDATA']), pathlib.Path(os.environ['LOCALAPPDATA'])
PROFILES = [ROAM / 'LibreOffice', ROAM / 'GIMP', LOCAL / 'GIMP', ROAM / 'inkscape', ROAM / 'Notepad++', ROAM / 'vlc', ROAM / 'audacity', ROAM / 'gnucash', LOCAL / 'SumatraPDF', LOCAL / 'DB Browser for SQLite', LOCAL / 'Microsoft/Edge/User Data', LOCAL / 'Google/Chrome/User Data', ROAM / 'Mozilla', ROAM / 'WinMerge', ROAM / 'Anki2', ROAM / 'cherrytree', LOCAL / 'cherrytree', ROAM / 'SpeedCrunch', LOCAL / 'SpeedCrunch', ROAM / 'GottCode', LOCAL / 'GottCode', ROAM / 'IrfanView', LOCAL / 'Packages/Microsoft.WindowsNotepad_8wekyb3d8bbwe/LocalState']
OWN = re.compile(r'(?i)\\(\.pc|\.pc-new|exam\\py|exam\\bin|uv|Git|hostedtoolcache|actions-runner|runners?|Windows Defender[^\\]*)\\')   # the two ways themselves, this program, the line, GitHub's own
SYSTEM = {'notepad.exe', 'mspaint.exe', 'win32calc.exe', 'calc.exe', 'calculatorapp.exe', 'systemsettings.exe', 'mmc.exe', 'regedit.exe', 'charmap.exe', 'control.exe', 'rundll32.exe', 'cmd.exe', 'powershell.exe', 'pwsh.exe', 'taskmgr.exe', 'wordpad.exe', 'snippingtool.exe', 'magnify.exe', 'msinfo32.exe',
    'perfmon.exe', 'cleanmgr.exe', 'dfrgui.exe', 'dllhost.exe', 'wscript.exe', 'mshta.exe', 'osk.exe', 'psr.exe', 'odbcad32.exe', 'hh.exe', 'wmplayer.exe', 'openwith.exe', 'fsquirt.exe', 'eudcedit.exe', 'sndvol.exe', 'soundrecorder.exe', 'stikynot.exe', 'windowsterminal.exe'}

# ---- what a job is made of
class Env:
    """What a job may use. Folders are empty at the beginning of a run (work: a folder of its own under C:\\exam\\work)."""
    desktop, documents, downloads, pictures = FOLDERS[:4]
    def __init__(s, n): s.n = n; s.work = X / 'work' / str(n); shutil.rmtree(s.work, True); s.work.mkdir(parents=True); s.sent = []; s.state = {}; s.url = ''; s._srv = None
    def serve(s, pages, answer=None):
        """pages: {'/': '<!doctype html>..', '/x.png': b'..'}; answer(path, data) -> dict or str, for what pages send with POST. Everything a page sends is kept in s.sent as {'path', 'data', 'at'}. Gives the address"""
        env = s
        class H(http.server.BaseHTTPRequestHandler):
            def log_message(h, *a): pass
            def give(h, b, kind, code=200):
                h.send_response(code); h.send_header('Content-Type', kind); h.send_header('Content-Length', str(len(b))); h.send_header('Cache-Control', 'no-store'); h.end_headers(); h.wfile.write(b)
            def do_GET(h):
                p = urllib.parse.urlsplit(h.path).path; b = pages.get(p)
                if b is None: return h.give(b'not found', 'text/plain', 404)
                kind = {'html': 'text/html; charset=utf-8', 'css': 'text/css', 'js': 'text/javascript', 'png': 'image/png', 'jpg': 'image/jpeg', 'svg': 'image/svg+xml', 'json': 'application/json', 'pdf': 'application/pdf', 'csv': 'text/csv', 'txt': 'text/plain; charset=utf-8'}.get(p.rsplit('.', 1)[-1], 'text/html; charset=utf-8')
                h.give(b if isinstance(b, bytes) else b.encode(), kind)
            def do_POST(h):
                raw = h.rfile.read(int(h.headers.get('Content-Length') or 0)).decode('utf-8', 'replace'); p = urllib.parse.urlsplit(h.path).path
                try: d = json.loads(raw)
                except ValueError: d = {k: v[0] if len(v) == 1 else v for k, v in urllib.parse.parse_qs(raw, keep_blank_values=True).items()}
                env.sent.append({'path': p, 'data': d, 'at': time.time()}); a = answer(p, d) if answer else None
                h.give(a.encode(), 'text/html; charset=utf-8') if isinstance(a, str) else h.give(json.dumps(a if a is not None else {'ok': True}).encode(), 'application/json')
        class V(http.server.ThreadingHTTPServer): allow_reuse_address = False; daemon_threads = True
        s._srv = V(('127.0.0.1', 8100 + s.n), H); threading.Thread(target=s._srv.serve_forever, daemon=True).start(); s.url = f'http://127.0.0.1:{8100 + s.n}/'; return s.url
    def post(s, path, data): import urllib.request as q; return q.urlopen(q.Request(s.url.rstrip('/') + path, json.dumps(data).encode(), {'Content-Type': 'application/json'}), timeout=10).read()
    def run(s, *cmd, timeout=90): return subprocess.run([str(c) for c in cmd], capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=timeout, stdin=subprocess.DEVNULL)
    def ps(s, script, timeout=90): return s.run('powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-Command', script, timeout=timeout).stdout.strip()
    def close(s):
        if s._srv: s._srv.shutdown(); s._srv.server_close(); s._srv = None
class Job:
    def __init__(s, name, kind, sentence, setup, check, solve, wrongs=(), limit=300): s.name, s.kind, s.sentence, s.setup, s.check, s.solve, s.wrongs, s.limit = name, kind, sentence, setup, check, solve, list(wrongs), limit
def jobs():
    p = FILE; m = importlib.util.module_from_spec(importlib.util.spec_from_file_location('jobs', p)); m.Job, m.Env = Job, Env; m.__spec__.loader.exec_module(m); return m.JOBS

# ---- a clean machine for every run
def windows():
    got = []
    @ctypes.WINFUNCTYPE(W.BOOL, W.HWND, W.LPARAM)
    def one(h, _):
        if U.IsWindowVisible(h): p = W.DWORD(); U.GetWindowThreadProcessId(h, ctypes.byref(p)); c = ctypes.create_unicode_buffer(200); U.GetClassNameW(h, c, 200); got.append((h, p.value, c.value))
        return True
    U.EnumWindows(one, 0); return got
def exe(p):
    try: return p.exe()
    except (psutil.Error, OSError): return ''
def ours(p): e = exe(p); return bool(OWN.search(e + '\\')) or p.pid in BASE
def programs():  # what was started since the beginning and is neither one of the two ways nor the exam itself
    for p in psutil.process_iter():
        e = exe(p)
        if e and not ours(p) and (re.match(r'(?i)c:\\(program files|users|programdata\\chocolatey\\lib|tools)', e) or p.name().lower() in SYSTEM): yield p
def clean(profiles=True):
    sleep_both()   # the background of either way may still hold a file of the job before
    pids = {p.pid for p in programs()}
    for h, pid, c in windows():
        if pid in pids or c == 'CabinetWClass': U.PostMessageW(h, 0x10, 0, 0)
    for _ in range(12):
        time.sleep(.25)
        if not any(pid in pids or c == 'CabinetWClass' for h, pid, c in windows()): break
    for p in list(programs()):
        try: p.kill()
        except psutil.Error: pass
    time.sleep(.4)
    end = time.time() + 30
    while left := [f for d in FOLDERS if d.exists() for f in d.iterdir() if f.name not in LOOKS.get(str(d), [])]:   # a program that was just closed may hold its file for a moment longer
        for f in left:
            try: shutil.rmtree(f, onexc=lambda again, p, x: (os.chmod(p, 0o700), again(p))) if f.is_dir() and not f.is_symlink() else f.unlink(missing_ok=True)
            except OSError:
                if time.time() > end: raise
                time.sleep(.5)
    if profiles:
        for k, d in enumerate(PROFILES):
            if (X / 'profiles' / str(k)).exists(): subprocess.run(['robocopy', str(X / 'profiles' / str(k)), str(d), '/MIR', '/NFL', '/NDL', '/NJH', '/NJS', '/NP', '/R:1', '/W:1', '/MT:8'], capture_output=True)
    subprocess.run(['powershell', '-NoProfile', '-Command', 'Clear-RecycleBin -Force -ErrorAction SilentlyContinue; Set-Clipboard -Value $null'], capture_output=True)
    U.SetCursorPos(U.GetSystemMetrics(0) // 2, U.GetSystemMetrics(1) // 2)
BASE = set(); LOOKS = json.loads((X / 'looks.json').read_text()) if (X / 'looks.json').exists() else {}
def begin():
    f = X / 'base.json'; now = {p.pid: p.create_time() for p in psutil.process_iter()}
    if not f.exists(): f.write_text(json.dumps(now))
    BASE.update(int(k) for k, t in json.loads(f.read_text()).items() if now.get(int(k)) == t); BASE.update([os.getpid(), *(q.pid for q in psutil.Process().parents() + psutil.Process().children(True))])   # and what this program itself hangs on, its console above all
    for h, pid, c in windows():
        if pid in BASE and c in ('ConsoleWindowClass', 'CASCADIA_HOSTING_WINDOW_CLASS'): U.ShowWindow(h, 6)   # the black window in which GitHub's own program runs

PF = pathlib.Path(r'C:\Program Files'); LO = PF / r'LibreOffice\program\soffice.exe'
def find(*pats): return next((str(f) for pat in pats for root in (PF, pathlib.Path(r'C:\Program Files (x86)'), LOCAL, LOCAL / 'Programs', pathlib.Path(r'C:\ProgramData\chocolatey\lib')) for f in root.glob(pat)), None)
def all_programs(): return {k: v for k, v in {'calc': [LO, '--calc'], 'writer': [LO, '--writer'], 'impress': [LO, '--impress'], 'draw': [LO, '--draw'], 'gimp': [find('GIMP 3/bin/gimp-3.?.exe', 'GIMP 3/bin/gimp-3.exe')], 'inkscape': [find('Inkscape/bin/inkscape.exe')], 'notepadpp': [find('Notepad++/notepad++.exe')],
    'vlc': [find('VideoLAN/VLC/vlc.exe')], 'audacity': [find('Audacity/Audacity.exe')], 'sumatra': [find('SumatraPDF/SumatraPDF.exe')], 'sqlite': [find('DB Browser for SQLite/DB Browser for SQLite.exe')], 'gnucash': [find('gnucash/bin/gnucash.exe')], 'winmerge': [find('WinMerge/WinMergeU.exe')], 'paintnet': [find('paint.net/paintdotnet.exe')],
    'anki': [find('Anki/anki.exe', 'Programs/Anki/anki.exe')], 'cherrytree': [find('CherryTree/ucrt64/bin/cherrytree.exe', 'CherryTree/**/cherrytree.exe')], 'speedcrunch': [find('SpeedCrunch/speedcrunch.exe')], 'focuswriter': [find('focuswriter/bin/**/FocusWriter.exe')], 'irfanview': [find('IrfanView/i_view64.exe', 'IrfanView/i_view32.exe')],
    'puzzles': [find('Simon Tatham*/galaxies.exe', '**/galaxies.exe')], '7zip': [find('7-Zip/7zFM.exe')], 'paint': ['mspaint.exe'], 'notepad': ['notepad.exe'], 'charmap': ['charmap.exe'], 'calculator': ['calc.exe'], 'regedit': ['regedit.exe'], 'tasks': ['mmc.exe', 'taskschd.msc'], 'control': ['control.exe'], 'explorer': ['explorer.exe', str(HOME / 'Documents')],
    'settings': ['cmd', '/c', 'start', 'ms-settings:'], 'edge': [find('Microsoft/Edge/Application/msedge.exe'), 'http://127.0.0.1:8099/'], 'chrome': [find('Google/Chrome/Application/chrome.exe'), 'http://127.0.0.1:8099/'], 'firefox': [find('Mozilla Firefox/firefox.exe'), 'http://127.0.0.1:8099/']}.items()}
def warm(which=()):  # each program once, with a picture of how it greets
    (X / 'warm').mkdir(exist_ok=True); env = Env(-1); env.serve({'/': '<!doctype html><title>Welcome</title><h1>Welcome</h1>'})
    for k, cmd in all_programs().items():
        if which and k not in which: continue
        if not cmd[0]: print(k, 'is NOT there', flush=True); continue
        had = {h for h, _, _ in windows()}; t = time.time()
        try: subprocess.Popen([str(c) for c in cmd], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, cwd=str(HOME))
        except OSError as x: print(k, 'does not start:', x, flush=True); continue
        while time.time() < t + 60 and not {h for h, _, _ in windows()} - had: time.sleep(.2)
        first = time.time() - t; time.sleep(6 if k in ('gimp', 'inkscape', 'anki', 'gnucash', 'paintnet', 'edge', 'chrome', 'firefox') else 3); i = ImageGrab.grab(); i.thumbnail((960, 540)); i.save(X / 'warm' / f'{k}.png'); print(f'{k}: a window after {first:.1f} s', flush=True); clean(False)
    env.close()
def looks():  # how programs and folders look before the first job: every run begins like this
    for k, d in enumerate(PROFILES): d.exists() and subprocess.run(['robocopy', str(d), str(X / 'profiles' / str(k)), '/MIR', '/NFL', '/NDL', '/NJH', '/NJS', '/NP', '/R:1', '/W:1', '/MT:8'], capture_output=True)
    (X / 'looks.json').write_text(json.dumps({str(d): [f.name for f in d.iterdir()] if d.exists() else [] for d in FOLDERS})); print('kept:', [d.name for d in PROFILES if d.exists()])

# ---- one run
def sleep_both():
    for home, code in ((None, HOME / '.pc'), (HOME / '.pc-new', HOME / '.pc-new')):
        go = next(iter(code.glob('code/pc_go.py')), None) if home else None
        cmd = [PY, str(go), 'sleep'] if go else [str(HOME / '.pc/bin/pc.exe'), 'sleep'] if not home else None
        if cmd: subprocess.run(cmd, capture_output=True, env={**ENV, **({'PC_HOME': str(home)} if home else {})}, timeout=60)
def breaks(): return sum(f.read_text(errors='replace').count('the line is gone') for f in X.glob('far-*.log')) + len(list(X.glob('far-*.log')))
def tree(p):
    try: return [*psutil.Process(p).children(recursive=True), psutil.Process(p)]
    except psutil.Error: return []
def one(n, job, core, name):
    clean(); env = Env(n); r = {'job': n, 'kind': job.kind, 'core': core, 'name': name, 'at': time.strftime('%H:%M:%S')}
    try:
        job.setup(env); sleep_both(); time.sleep(.5); s = job.sentence.replace('{url}', env.url); old = core == 'old'
        if old: subprocess.run([str(HOME / '.pc/bin/pc.exe'), 'see'], capture_output=True, env=ENV, timeout=60); time.sleep(2)   # awake in the background, as task_run.py does it for the new way
        b = breaks(); out = open(OUT / f'{name}.txt', 'wb'); t = time.perf_counter(); p = subprocess.Popen([PY, 'test/task_run.py', s, *(['--old'] if old else [])], cwd=CORE, stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.STDOUT, env=ENV); r['over'] = False
        try: p.wait(job.limit + (0 if old else 6))
        except subprocess.TimeoutExpired:
            r['over'] = True
            for c in tree(p.pid):
                try: c.kill()
                except psutil.Error: pass
        r['wall'] = round(time.perf_counter() - t, 1); r['code'] = p.poll(); out.close(); last = (OUT / f'{name}.txt').read_text('utf-8', 'replace').strip().splitlines()[-1:] or ['']
        try: r.update({k: v for k, v in json.loads(last[0]).items() if k in ('done', 'seconds', 'first', 'longest', 'still')})
        except ValueError: r['seconds'] = r['wall']
        if r['over']: sleep_both(); r['seconds'] = job.limit
        r['breaks'] = breaks() - b; time.sleep(1.5); ImageGrab.grab().save(OUT / f'{name}.png')
        try: ok, note = job.check(env)
        except Exception:
            [p.kill() for p in list(programs())]; time.sleep(1); ok, note = job.check(env)   # a file held open by its program
        r['right'] = bool(ok) and not r['over']; r['state'] = bool(ok); r['note'] = str(note)[:500]
    except Exception: r['error'] = traceback.format_exc()[-1500:]
    finally: env.close()
    return r
def validate(which):
    log = open(X / 'validate.log', 'w', encoding='utf-8'); bad = 0
    for n, job in enumerate(jobs(), 1):
        if which and n not in which: continue
        def state(what, f, want):
            nonlocal bad
            clean(); env = Env(n)
            try:
                job.setup(env); f and f(env); time.sleep(.3); ok, note = job.check(env); fine = bool(ok) == want
            except Exception: fine, ok, note = False, None, traceback.format_exc()
            finally: env.close()
            bad += not fine; log.write(f'--- job {n} {job.name}: {what}: {"as it should be" if fine else "NOT as it should be"}; check said {ok}: {note}\n'); log.flush(); return 'ok' if fine else 'BAD' if ok is not None else 'CRASH'
        print(f'job {n:2} ({job.kind}): untouched {state("untouched", None, False)}, done by a script {state("done by a script", job.solve, True)}, nearly right', *[state(f'nearly right {k}', f, False) for k, f in enumerate(job.wrongs, 1)], flush=True)
    clean(); print('all sound' if not bad else f'{bad} not sound', flush=True)
def plan(seed, rounds, which, count):
    rnd = random.Random(seed); todo = []
    for r in range(1, rounds + 1):
        order = [n for n in range(1, count + 1) if not which or n in which]; rnd.shuffle(order)
        for n in order: todo += [(r, n, c) for c in (('new', 'old') if (r + n) % 2 else ('old', 'new'))]
    return todo
def main():
    a = sys.argv[1:]; begin()
    if a[0] == 'warm': return warm(a[1:])
    if a[0] == 'looks': return looks()
    if a[0] == 'validate': return validate([int(x) for x in a[1:]])
    J = jobs(); print(FILE.name, hashlib.sha256(FILE.read_bytes()).hexdigest(), len(J), 'jobs', flush=True)
    if a[0] == 'one': r = one(int(a[1]), J[int(a[1]) - 1], a[2], f'try-{a[1]}-{a[2]}'); print({k: v for k, v in r.items() if k not in ('note', 'error')}, 'ERROR' if 'error' in r else ''); return clean()
    seed, rounds = int(a[1]), int(a[2]); f = OUT / 'results.jsonl'; had = [json.loads(l) for l in f.read_text('utf-8').splitlines()] if f.exists() else []; done = {(r['round'], r['job'], r['core']) for r in had if r['counts']}
    for r, n, c in plan(seed, rounds, [int(x) for x in a[3:]], len(J)):
        while (r, n, c) not in done and not (X / 'stop').exists():
            k = sum(1 for x in had if (x['round'], x['job'], x['core']) == (r, n, c)); x = one(n, J[n - 1], c, f'{r}-{n:02}-{c}' + (f'-{k}' if k else '')); x['round'] = r; x['counts'] = 'error' not in x and not x.get('breaks')
            had.append(x); open(f, 'a', encoding='utf-8').write(json.dumps(x, ensure_ascii=False) + '\n')
            print(time.strftime('%H:%M:%S'), f'round {r} job {n:2} {c}:', 'right' if x.get('right') else 'wrong', f"{x.get('seconds', 0):6.1f} s", '' if x['counts'] else ('the line broke, again' if 'error' not in x else 'ERROR in the exam itself'), 'over the time' if x.get('over') else '', flush=True)
            if x['counts']: done.add((r, n, c))
            elif k >= 3: print('four times without a result, on with the next', flush=True); break
    clean(); print('over', flush=True)
if __name__ == '__main__': main()
