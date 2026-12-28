# An agent that keeps its commands on a desktop that nobody sees, as Antigravity does on Windows. Such a desktop is made here, and a copy of the code is called on it, with a home and a door of its own. No window is opened
import json, os, pathlib, shutil, subprocess, sys, tempfile, time
sys.stdout.reconfigure(encoding='utf-8')
if sys.platform != 'win32': print('all right: only Windows has such desktops'); sys.exit()
D = pathlib.Path(tempfile.mkdtemp(prefix='pchidden')); import atexit; atexit.register(shutil.rmtree, D, True); (D / 'home').mkdir(); [shutil.copy(p, D) for p in pathlib.Path(__file__).parents[1].glob('pc*.py')]; bad = 0
def check(name, ok, more=''): global bad; bad += not ok; print('ok  ' if ok else 'BAD ', name, '' if ok else str(more)[:700], flush=True)
[os.environ.pop(k) for k in list(os.environ) if k.startswith(('PC_', 'CLAUDE', 'CODEX', 'ANTIGRAVITY'))]; os.environ['PC_HOME'] = str(D / 'home'); os.environ['PYTHONIOENCODING'] = 'utf-8'; sys.path.insert(0, str(D)); import pc_go as G
import ctypes; U = ctypes.WinDLL('user32'); U.CreateDesktopW.restype = ctypes.c_void_p; U.CreateDesktopW.argtypes = [ctypes.c_wchar_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_uint32, ctypes.c_uint32, ctypes.c_void_p]
own = f'pc-check-{os.getpid()}'; desk = U.CreateDesktopW(own, None, None, 0, 0x10000000, None); FILE = D / 'home' / 'hidden'
(D / 'agent.py').write_text('import json, subprocess, sys; out, text, *a = sys.argv[1:]; r = subprocess.run([sys.executable, *a], input=text, capture_output=True, encoding="utf-8"); open(out + ".new", "w", encoding="utf-8").write(json.dumps([r.returncode, r.stdout, r.stderr])); import os; os.replace(out + ".new", out)', 'utf-8')
def there(*a, text=''):  # what an agent hears that calls pc from there
    out = D / 'heard.json'; out.unlink(missing_ok=True); G.begun_on('winsta0\\' + own, sys.executable, str(D / 'agent.py'), str(out), text, str(D / 'pc_go.py'), *a); end = time.time() + 40
    while not out.exists() and time.time() < end: time.sleep(.05)
    return json.loads(out.read_text('utf-8')) if out.exists() else [None, '', 'nothing came']
def here(*a, **env): r = subprocess.run([sys.executable, str(D / 'pc_go.py'), *a], capture_output=True, encoding='utf-8', stdin=subprocess.DEVNULL, env={**os.environ, **env}); return r.returncode, r.stdout, r.stderr
try:
    check('there is such a desktop to try it on', bool(desk)); code, said, why = there('see')
    check('nobody has allowed it: nothing is done, and the person is told what they can type', code == 1 and not said and 'pc hidden on' in why and 'their own' in why and G.knock() is None, (code, said, why))
    code, said, why = there('hidden', 'on'); check('the agent cannot do that itself from there', code == 1 and not FILE.exists(), (code, said, why))
    code, said, why = here('hidden', 'on'); check('nor from the desktop of the person: it is no terminal', code == 1 and 'for the person' in why and not FILE.exists(), (code, said, why))
    code, said, why = here('hidden', 'on', PC_TERMINAL='1'); check('nor by saying that it is one', code == 1 and not FILE.exists(), (code, said, why)); here('sleep')
    for _ in range(100):
        if not (f := G.knock()): break
        f.close(); time.sleep(.1)
    FILE.touch(); t = time.time(); code, said, why = there('py', text='import pc_go\nprint(pc_go.hidden(), 6 * 7)'); secs = time.time() - t
    check('the person has allowed it: a pc is woken on their own desktop and does it', code == 0 and said.split() == ['False', '42'], (code, said, why, secs)); print(f'     {secs:.1f} s with waking it')
    t = time.time(); code, said, why = there('py', text="print('again')"); check('and the next call goes to the same one', said.strip() == 'again' and time.time() - t < 3, (code, said, why, time.time() - t))
    code, said, why = there('hidden', 'off'); check('it is the person who ends it as well', code == 1 and FILE.exists(), (code, said, why))
finally: here('sleep'); U.CloseDesktop(ctypes.c_void_p(desk)) if desk else None
FILE.unlink(missing_ok=True); os.environ['PC_TERMINAL'] = '1'; import pc
pc.main(['hidden', 'on']); a = FILE.exists(); pc.main(['hidden', 'off']); check('in a terminal of their own the person switches it on and off', a and not FILE.exists(), (a, FILE.exists()))
print(f'{bad} wrong' if bad else 'all right', flush=True); os._exit(bool(bad))
