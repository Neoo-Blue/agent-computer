"""Only a trial: what stays behind in the process of the File Explorer when its windows are opened and closed, with and without pc"""
import ctypes as C, os, pathlib, subprocess, sys, tempfile, time
from ctypes import wintypes as W
sys.path.insert(0, 'test'); import res as R
U = R.U; U.FindWindowW.restype = C.c_void_p; PC = str(pathlib.Path.home() / '.pc/bin/pc.exe'); T = pathlib.Path(tempfile.mkdtemp()).resolve() / 'leak here'; T.mkdir(); [(T / f'file {i}.txt').write_text('x') for i in range(12)]; (T / 'sub').mkdir()
q = W.DWORD(); U.GetWindowThreadProcessId(C.c_void_p(U.FindWindowW('Shell_TrayWnd', None)), C.byref(q)); SHELL = q.value
def threads(pid):
    class E(C.Structure): _fields_ = [('size', W.DWORD), ('use', W.DWORD), ('id', W.DWORD), ('pid', W.DWORD), ('b', C.c_long), ('d', C.c_long), ('f', W.DWORD)]
    R.K.CreateToolhelp32Snapshot.restype = C.c_void_p; s = R.K.CreateToolhelp32Snapshot(4, 0); e = E(); e.size = C.sizeof(e); n = 0; ok = R.K.Thread32First(C.c_void_p(s), C.byref(e))
    while ok: n += e.pid == pid; ok = R.K.Thread32Next(C.c_void_p(s), C.byref(e))
    R.K.CloseHandle(C.c_void_p(s)); return n
def now(): w = R.windows(SHELL); return {**R.of(SHELL), 'threads': threads(SHELL), 'WorkerW': w['WorkerW'], 'IME': w['IME'], 'cabins': w['CabinetWClass']}
def cabins():
    out = []; F = C.WINFUNCTYPE(C.c_int, C.c_void_p, C.c_void_p); b = C.create_unicode_buffer(200)
    def f(h, _): U.GetClassNameW(C.c_void_p(h), b, 200); b.value == 'CabinetWClass' and U.IsWindowVisible(C.c_void_p(h)) and out.append(h); return 1
    U.EnumWindows(F(f), 0); return out
def pc(*a, text=None): r = subprocess.run([PC, *a], input=text, capture_output=True, encoding='utf-8', errors='replace', timeout=60); return (r.stdout + r.stderr).strip()
def until(f, secs=15):
    end = time.time() + secs
    while not (r := f()) and time.time() < end: time.sleep(.05)
    return r
def one(how):
    had = cabins(); subprocess.Popen(['explorer.exe', str(T)]); w = until(lambda: [h for h in cabins() if h not in had])
    if not w: print('no window came'); return
    time.sleep(1.2); said = ''
    if how == 'see': said = pc('see', 'explorer')
    if how == 'job': said = pc('do', text='click explorer "file 3.txt"\nkey explorer f2\nkey explorer escape\nright explorer "file 5.txt"\nkey explorer escape\nclick explorer "file 7.txt"')
    U.PostMessageW(C.c_void_p(w[0]), 16, 0, 0); until(lambda: w[0] not in cabins(), 5); time.sleep(.3); return said
def told(name, a, b, n): print(f'#### {name:34} per window: ' + ', '.join(f'{k} {(b[k] - a[k]) / n:+.1f}' for k in a) + f'   now {b}', flush=True)
N = int(sys.argv[1]) if len(sys.argv) > 1 else 10; print('at the beginning', now()); [one('') for _ in range(3)]; time.sleep(3); first = now(); print('after three windows', first, flush=True)
for name, how in (('nobody looks', ''), ('pc sees it', 'see'), ('pc does something in it', 'job'), ('nobody looks, once more', '')):
    a = now(); r = [one(how) for _ in range(N)]; time.sleep(4); told(name, a, now(), N); how and print('     ', str(r[-1])[:200].replace('\n', ' / '))
a = now(); pc('sleep'); time.sleep(3); told('pc has gone to sleep', a, now(), 1); time.sleep(75); told('75 s later', a, now(), 1)
