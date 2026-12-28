"""Programs that run as administrator, used by a pc that has ordinary rights only: pc admin on, and then everything goes through to them.
Only for a computer that nobody uses (GitHub), and there with the rights of an administrator: it sets up a task of Windows and takes it away again. The pc under test is started with ordinary rights, as an agent has them."""
import ctypes as C, ctypes.wintypes as W, json, os, pathlib, subprocess, sys, tempfile, threading, time; sys.stdout.reconfigure(encoding='utf-8')
PC = str(pathlib.Path.home() / '.pc/bin/pc.exe'); bad = []
if sys.argv[1:2] == ['inner']:  # this one has ordinary rights
    a = json.loads(sys.argv[2]); r = subprocess.run(a['cmd'], input=a.get('text'), capture_output=True, encoding='utf-8', errors='replace', timeout=a['secs']); pathlib.Path(sys.argv[3]).write_text(json.dumps([r.returncode, r.stdout + r.stderr]), 'utf-8'); sys.exit()
if sys.platform != 'win32' or not os.environ.get('CI') and '--here' not in sys.argv: sys.exit(print('left out: this is for a computer that nobody uses'))
K, A = C.WinDLL('kernel32', use_last_error=True), C.WinDLL('advapi32', use_last_error=True); H = C.c_void_p
class Start(C.Structure): _fields_ = [('cb', W.DWORD), ('a', W.LPWSTR), ('desk', W.LPWSTR), ('title', W.LPWSTR), *((n, W.DWORD) for n in 'x y w h cw ch fill flags'.split()), ('show', W.WORD), ('b', W.WORD), ('c', H), ('i', H), ('o', H), ('e', H)]
class Info(C.Structure): _fields_ = [('proc', H), ('thread', H), ('pid', W.DWORD), ('tid', W.DWORD)]
class Label(C.Structure): _fields_ = [('sid', H), ('attr', W.DWORD)]
for f, *t in ((A.SaferCreateLevel, W.DWORD, W.DWORD, W.DWORD, C.POINTER(H), H), (A.SaferComputeTokenFromLevel, H, H, C.POINTER(H), W.DWORD, H), (A.ConvertStringSidToSidW, W.LPCWSTR, C.POINTER(H)), (A.SetTokenInformation, H, C.c_int, H, W.DWORD), (A.CreateProcessAsUserW, H, W.LPCWSTR, W.LPWSTR, H, H, W.BOOL, W.DWORD, H, W.LPCWSTR, C.POINTER(Start), C.POINTER(Info)), (K.WaitForSingleObject, H, W.DWORD), (K.CloseHandle, H)): f.argtypes = t
def need(ok, what): ok or sys.exit(f'{what} failed: {C.WinError(C.get_last_error())}')
def plain(*cmd, text=None, secs=60):  # a command with the rights of an ordinary user: the same person, but no administrator
    lv, tok, sid = H(), H(), H(); need(A.SaferCreateLevel(2, 0x20000, 1, C.byref(lv), None), 'SaferCreateLevel'); need(A.SaferComputeTokenFromLevel(lv, None, C.byref(tok), 0, None), 'SaferComputeTokenFromLevel')
    need(A.ConvertStringSidToSidW('S-1-16-8192', C.byref(sid)), 'the level'); need(A.SetTokenInformation(tok, 25, C.byref(Label(sid, 0x20)), C.sizeof(Label) + 12), 'SetTokenInformation')
    out = pathlib.Path(tempfile.mktemp(suffix='.json')); line = subprocess.list2cmdline([sys.executable, __file__, 'inner', json.dumps({'cmd': cmd, 'text': text, 'secs': secs}), str(out)]); s, i = Start(cb=C.sizeof(Start)), Info()
    need(A.CreateProcessAsUserW(tok, None, C.create_unicode_buffer(line), None, None, False, 0x08000000, None, None, C.byref(s), C.byref(i)), 'CreateProcessAsUser'); K.WaitForSingleObject(i.proc, (secs + 10) * 1000)
    code, said = json.loads(out.read_text('utf-8')) if out.exists() else (-1, 'nothing came back'); out.unlink(missing_ok=True); return code, said.strip()
def check(name, ok, more=''): ok or bad.append(name); print('ok  ' if ok else 'BAD ', name, '' if ok else str(more)[-900:], flush=True)
def pc(*a, text=None, secs=60): return plain(PC, *a, text=text, secs=secs)
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import pc_hands as hands, winreg
asked = []
def person():  # somebody who sits there and says "Just once", the button in the middle, whenever pc asks
    while True:
        if (h := hands.U.FindWindowW(None, 'pc asks')) and hands.U.IsWindowVisible(h): time.sleep(.6); x, y, w, t = hands.frame(h); asked.append(time.time()); hands.click(h, x + w // 2, y + t - 30); time.sleep(1.5)
        time.sleep(.1)
threading.Thread(target=person, daemon=True).start()
def level_of(name): p = [p for p, _, n in hands.processes() if n == name]; return max((hands.level(q) or 0 for q in p), default=0)


# ---- only the trial: the same order again and again, and when it takes long, what everybody is doing at that moment
import collections
PICS = pathlib.Path(os.environ.get('PC_PICS', 'pics')); PICS.mkdir(exist_ok=True); SPY = pathlib.Path(sys.executable).with_name('py-spy.exe')
def windows_():
    out = []; F = C.WINFUNCTYPE(C.c_bool, H, H)
    def one(h, _):
        if hands.U.IsWindowVisible(h):
            t = C.create_unicode_buffer(200); hands.U.GetWindowTextW(h, t, 200); k = C.create_unicode_buffer(80); hands.U.GetClassNameW(h, k, 80); p = W.DWORD(); hands.U.GetWindowThreadProcessId(h, C.byref(p))
            r = W.RECT(); hands.U.GetWindowRect(h, C.byref(r))
            if t.value or k.value in ('#32770',): out.append((hex(h or 0), p.value, k.value, t.value[:70], (r.left, r.top, r.right, r.bottom)))
        return True
    hands.U.EnumWindows(F(one), None); return out
def dump(why):
    print(f'---- {why}: asked {[round(x - T0, 1) for x in asked]}', flush=True)
    for w in windows_(): print('     window', w)
    q = W.POINT(); hands.U.GetCursorPos(C.byref(q)); print('     pointer', q.x, q.y, 'front', hex(hands.U.GetForegroundWindow() or 0))
    for p, up, n in hands.processes():
        if n in ('python.exe', 'pythonw.exe', 'pc.exe', 'mmc.exe', 'consent.exe', 'schtasks.exe'):
            print(f'     process {p} from {up} {n} level {hex(hands.level(p) or 0)} {hands.line_of(p)[-160:]}')
            if n.startswith('python') and p != os.getpid():
                r = subprocess.run([str(SPY), 'dump', '--pid', str(p)], capture_output=True, encoding='utf-8', errors='replace', timeout=30); print('       ' + (r.stdout + r.stderr[-300:]).replace('\n', '\n       ')[:6000])
    try:
        from PIL import ImageGrab; ImageGrab.grab().save(PICS / f'{int(time.time())}.png')
    except Exception as e: print('     no picture', e)
    sys.stdout.flush()
T0 = time.time(); RUNS = collections.deque()
def dog():
    while True:
        time.sleep(.5)
        if RUNS and time.time() - RUNS[0][0] > 12: t, what = RUNS.popleft(); dump(f'{what} has not come back after 12 s'); time.sleep(8); dump(f'{what}, 8 s later')
threading.Thread(target=dog, daemon=True).start()
def timed(what, *a, **k):
    q = (time.time(), what); RUNS.append(q)
    try: return pc(*a, **k)
    finally:
        try: RUNS.remove(q)
        except ValueError: pass
r = subprocess.run([PC, 'admin', 'on'], capture_output=True, encoding='utf-8', errors='replace', timeout=240); print('     ' + (r.stdout + r.stderr).strip().replace('\n', '\n     ')[:600])
n = 0; end = time.time() + 60 * float(os.environ.get('MINUTES', '14'))
try:
    code, said = pc('open', 'regedit', 'admin'); print('regedit', code, said[:200]); code, said = pc('do', text='[regedit]\ndouble HKEY_CURRENT_USER\nwait Software\nclick Software\n'); print(code, said[-200:]); code, said = pc('look', 'regedit'); code, said = pc('close', 'regedit'); print('closed', code)
    while time.time() < end and len(bad) < 3:
        n += 1; k = len(asked); t = time.time(); code, said = timed(f'open {n}', 'open', 'services.msc', secs=40); took = time.time() - t
        check(f'{n}: opened in {took:.1f} s, asked {len(asked) - k} times', code == 0 and level_of('mmc.exe') >= 0x3000, (code, said[:300]))
        code, said = timed(f'close {n}', 'close', 'services', secs=40); e = time.time() + 5
        while level_of('mmc.exe') and time.time() < e: time.sleep(.1)
        if n % 4 == 0:
            code, said = timed(f'regedit {n}', 'open', 'regedit', 'admin', secs=40); check(f'{n}: regedit', code == 0, said[:300]); timed(f'close regedit {n}', 'close', 'regedit', secs=40)
finally:
    r = subprocess.run([PC, 'admin', 'off'], capture_output=True, encoding='utf-8', errors='replace', timeout=240)
print(f'{n} times. ' + ('all right' if not bad else f'{len(bad)} wrong: ' + '; '.join(bad))); sys.exit(bool(bad))
