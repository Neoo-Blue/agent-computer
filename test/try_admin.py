"""Programs that run as administrator, used by a pc that has ordinary rights only: pc admin on, and then everything goes through to them.
Only for a computer that nobody uses (GitHub), and there with the rights of an administrator: it sets up a task of Windows and takes it away again. The pc under test is started with ordinary rights, as an agent has them."""
import ctypes as C, ctypes.wintypes as W, json, os, pathlib, subprocess, sys, tempfile, threading, time; sys.stdout.reconfigure(encoding='utf-8')
PC = str(pathlib.Path.home() / '.pc/bin/pc.exe'); bad = []
if sys.argv[1:2] == ['inner']:  # this one has ordinary rights
    a = json.loads(sys.argv[2]); r = subprocess.run(a['cmd'], input=a.get('text'), capture_output=True, encoding='utf-8', errors='replace', timeout=a['secs']); pathlib.Path(sys.argv[3]).write_text(json.dumps([r.returncode, r.stdout + r.stderr]), 'utf-8'); sys.exit()
if sys.platform != 'win32' or not os.environ.get('CI') and '--here' not in sys.argv: sys.exit(print('left out: this is for a computer that nobody uses'))
K, A = C.WinDLL('kernel32', use_last_error=True), C.WinDLL('advapi32', use_last_error=True); H = C.c_void_p; K.CloseHandle.argtypes = [H]; A.SaferCloseLevel.argtypes = [H]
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
    [K.CloseHandle(q) for q in (i.proc, i.thread, tok)]; A.SaferCloseLevel(lv); code, said = json.loads(out.read_text('utf-8')) if out.exists() else (-1, 'nothing came back'); out.unlink(missing_ok=True); return code, said.strip()
def check(name, ok, more=''): ok or bad.append(name); print('ok  ' if ok else 'BAD ', name, '' if ok else str(more)[-900:], flush=True)
def pc(*a, text=None, secs=60): return plain(PC, *a, text=text, secs=secs)
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import pc_hands as hands, winreg
asked = []
def person():
    while True:
        if (h := hands.U.FindWindowW(None, 'pc asks')) and hands.U.IsWindowVisible(h): asked.append(time.time()); time.sleep(.05); hands.U.PostMessageW(H(h), 0x10, 0, 0); time.sleep(.15)
        time.sleep(.01)
hands.U.PostMessageW.argtypes = [H, C.c_uint, H, H]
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
HELPER = [None]
def all_of(pid):
    out = []; F = C.WINFUNCTYPE(C.c_bool, H, H); hands.U.GetWindowLongW.restype = C.c_long
    def one(h, _):
        p = W.DWORD(); th = hands.U.GetWindowThreadProcessId(H(h), C.byref(p))
        if p.value == pid:
            t = C.create_unicode_buffer(200); hands.U.GetWindowTextW(H(h), t, 200); k = C.create_unicode_buffer(80); hands.U.GetClassNameW(H(h), k, 80); r = W.RECT(); hands.U.GetWindowRect(H(h), C.byref(r)); out.append((h, th, k.value, t.value[:60], 'SEEN' if hands.U.IsWindowVisible(H(h)) else 'hidden', 'iconic' if hands.U.IsIconic(H(h)) else '', hex(hands.U.GetWindowLongW(H(h), -16) & 0xffffffff), hex(hands.U.GetWindowLongW(H(h), -20) & 0xffffffff), (r.left, r.top, r.right, r.bottom)))
        return True
    hands.U.EnumWindows(F(one), None); return out
def dump(why):
    print(f'---- {why}', flush=True); me = os.getpid()
    its = [p for p, up, n in hands.processes() if n == 'pythonw.exe' and "'serve','admin'" in hands.line_of(p).replace(' ', '')]; HELPER[0] = its[-1] if its else None; print('     its processes', its)
    for p in its:
        for w in all_of(p): print('     its', p, w)
    r = subprocess.run([str(SPY), 'dump', '--native', '--pid', str(HELPER[0])], capture_output=True, encoding='utf-8', errors='replace', timeout=30); q = r.stdout.split('\nThread '); print('\n'.join(['       ' + x for y in q if 'mainloop' in y or 'attend' in y for x in y.splitlines()])[:7000] or r.stdout[-3000:] + r.stderr[-500:])
    try:
        from PIL import ImageGrab; ImageGrab.grab().save(PICS / f'{int(time.time())}.png')
    except Exception as e: print('     no picture', e)
    sys.stdout.flush()
T0 = time.time(); RUNS = collections.deque()
def dog():
    while True:
        time.sleep(.5)
        if RUNS and time.time() - RUNS[0][0] > 12: t, what = RUNS.popleft(); dump(f'{what} has not come back after 12 s'); time.sleep(8); dump(f'{what}, 8 s later')

def timed(what, *a, **k):
    q = (time.time(), what); RUNS.append(q)
    try: return pc(*a, **k)
    finally:
        try: RUNS.remove(q)
        except ValueError: pass
r = subprocess.run([PC, 'admin', 'on'], capture_output=True, encoding='utf-8', errors='replace', timeout=240); print('     ' + (r.stdout + r.stderr).strip().replace('\n', '\n     ')[:600])
n = late = 0; end = time.time() + 60 * float(os.environ.get('MINUTES', '8')); most = 0; RUNS = None
def once_():
    global n, late, most
    n += 1; k = len(asked); got = []; t = time.time(); th = threading.Thread(target=lambda: got.append(pc('open', 'regedit', 'admin', secs=30))); th.start()
    while len(asked) == k and time.time() - t < 5 and th.is_alive(): time.sleep(.01)
    if len(asked) == k and th.is_alive():
        late += 1; print(f'{n}: after {time.time() - T0:.0f} s no question can be seen for 5 s', flush=True)
        if late <= 3:
            dump(f'question {n}')
            for w in all_of(HELPER[0]):
                if w[2] == 'TkTopLevel' and w[4] == 'hidden': print('     shown from outside:', hands.U.ShowWindow(H(w[0]), 4)); time.sleep(1); print('     now', [x for x in all_of(HELPER[0]) if x[0] == w[0]])
    else: most = max(most, (asked[-1] if len(asked) > k else time.time()) - t)
    th.join(40)
    if n <= 2 or not got or 'did not allow' not in str(got[0][1]): print('    ', n, len(asked) - k, got, flush=True)
try:
    while time.time() < end: once_()
finally: r = subprocess.run([PC, 'admin', 'off'], capture_output=True, encoding='utf-8', errors='replace', timeout=240)
print(f'{n} questions, {late} never came up, the slowest of the others after {most:.1f} s')
log = pathlib.Path(r'C:\ProgramData\pc-asks.log'); lines = log.read_text('utf-8').splitlines() if log.exists() else []
print(len(lines), 'lines;', sum('CURED' in x for x in lines), 'lines about a cure'); print('\n'.join(lines[:8])); print('....')
for i, x in enumerate(lines):
    if 'NOT SEEN' in x or 'CURED' in x or 'one second later' in x or 'after ShowWindow' in x or 'deiconify' in x or 'topmost' in x or 'Error' in x: print('\n'.join(lines[i - 2:i]) if 'NOT SEEN' in x else ''); print(x)
sys.exit(late > 0)
