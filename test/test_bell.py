# The bell and the proof that nothing has happened, on Windows itself, with a window of our own that is never shown. Nothing is sent, and no other program is touched.
import ctypes as C, ctypes.wintypes as W, pathlib, statistics, sys, threading, time; sys.stdout.reconfigure(encoding='utf-8')
if sys.platform != 'win32': print('only on Windows'); sys.exit()
sys.path.insert(0, str(pathlib.Path(__file__).parents[1])); import pc_hands as H
bad = 0
def check(name, got, want):
    global bad; ok = got == want; bad += not ok; print('ok  ' if ok else 'BAD ', name, '' if ok else f': {got!r}, not {want!r}')
U, K = H.U, H.K; H.sig(U.CreateWindowExW, C.c_void_p, W.DWORD, W.LPCWSTR, W.LPCWSTR, W.DWORD, *[C.c_int] * 4, *[C.c_void_p] * 4); H.sig(U.SetWindowTextW, W.BOOL, C.c_void_p, W.LPCWSTR); H.sig(U.NotifyWinEvent, None, W.DWORD, C.c_void_p, C.c_long, C.c_long); H.sig(U.DispatchMessageW, C.c_ssize_t, C.POINTER(W.MSG)); H.sig(U.DestroyWindow, W.BOOL, C.c_void_p)
WORK = 0x8001; BURN = 0x8002  # what the window can be asked to do: to be blocked for so many ms, or to compute for so long while it still answers
class Hidden(threading.Thread):
    def __init__(s, kind): super().__init__(daemon=True); s.kind, s.up = kind, threading.Event(); s.start(); s.up.wait()
    def run(s):
        s.h = U.CreateWindowExW(0, s.kind, 'hidden', 0, 0, 0, 10, 10, None, None, None, None); s.up.set(); m = W.MSG(); till = 0
        while True:
            if time.perf_counter() < till:
                [None for _ in range(20000)]
                if not U.PeekMessageW(C.byref(m), None, 0, 0, 1): continue
            elif U.GetMessageW(C.byref(m), None, 0, 0) <= 0: return
            if m.message == WORK: time.sleep(m.wParam / 1000)
            elif m.message == BURN: till = time.perf_counter() + m.wParam / 1000
            else: U.DispatchMessageW(C.byref(m))
edit, new = Hidden('EDIT'), Hidden('STATIC')
def bell():
    b = H.listen(); end = time.time() + 2
    while not b.up and time.time() < end: time.sleep(.001)
    return b
b = bell(); check('the bell is up', b.up > 0, True)
late = []
for i in range(15):
    while H.nap(.03, True): pass
    t = [0]; threading.Timer(.04, lambda: (t.__setitem__(0, time.perf_counter()), U.SetWindowTextW(new.h, f'title {i}'))).start(); end = time.perf_counter() + 1
    while not (H.nap(.5, True) and t[0]) and time.perf_counter() < end: pass
    late.append(1000 * (time.perf_counter() - t[0]))
check(f'a new title rings within a few ms ({statistics.median(late):.1f} ms)', statistics.median(late) < 8, True)
check('it is known who told', H.told(H.pid(edit.h)[0]) > time.time() - 1, True)
d = []
for secs in (.005, .01, .03):
    t = time.perf_counter(); H.CLOCK.__dict__.pop('e', None) if secs == .01 else None
    while H.nap(secs, True): t = time.perf_counter()
    d.append(time.perf_counter() - t - secs)
check('without a ring it wakes in time', max(d) < .006 and min(d) > -.0015, True)

two = []; ts = [threading.Thread(target=lambda: ([None for _ in range(9) if H.nap(.03, True)], two.append(H.nap(.6, True)))) for _ in 'ab']; [t.start() for t in ts]; time.sleep(.35); U.SetWindowTextW(new.h, 'for both'); [t.join() for t in ts]; check('two who wait at the same time both hear it', two, [True, True]); H.CLOCK.__dict__.pop('e', None); H.nap(.01); check('nothing is left behind of those who have gone', [e for e in H.EARS if not e[0].is_alive()], [])

# ---- the proof. The hidden window plays the one in front
now_ = [edit.h]; U.GetForegroundWindow = lambda: now_[0]; H.focus = lambda: H.Focus(size=C.sizeof(H.Focus), focus=edit.h); me = H.pid(edit.h)[0]
def after(what=None, plain=True, quiet=.06, secs=1.0):  # an input, what comes of it, and how long it takes until that has come to rest
    bell().stir.clear(); time.sleep(.04); H.LAST[0] = time.time(); what and what(); t = time.perf_counter(); r = H.settle(quiet, secs, plain); return r, time.perf_counter() - t
ds = [after()[1] for _ in range(9)]; check(f'nothing has happened: known at once ({1000 * statistics.median(ds):.0f} ms)', statistics.median(ds) < .03, True)
r, d = after(); check('and remembered for whoever types next', H.still(), True); H.LAST[0] = time.time() + .001; check('until the next input', H.still(), False)
after(); U.NotifyWinEvent(0x8005, edit.h, -4, 0); time.sleep(.05); check('or until the cursor is handed on', H.still(), False)
r, d = after(plain=False); check('after a shortcut nobody relies on it later', (d < .04, H.still()), (True, False))
r, d = after(lambda: U.PostMessageW(edit.h, WORK, 120, 0)); check(f'a program that is busy with it is waited for ({1000 * d:.0f} ms)', d > .115, True)
r, d = after(lambda: U.PostMessageW(edit.h, BURN, 500, 0)); check(f'one that computes and answers: only time helps ({1000 * d:.0f} ms)', .04 < d < .9, True); time.sleep(.5)
r, d = after(lambda: (U.NotifyWinEvent(0x8002, edit.h, 0, 0), time.sleep(.01))); check(f'something was shown: only time helps ({1000 * d:.0f} ms)', d > .04, True)
r, d = after(lambda: ([U.NotifyWinEvent(q, edit.h, -8, 0) for q in (0x8003, 0x8002)], time.sleep(.02))); check('the blinking line in a text is no news', (d < .04, H.stirred(me)), (True, False))
real = H.cls; H.cls = lambda h: '#32770' if h == edit.h else real(h); d = after()[1]; H.cls = real; check('nor is a dialog relied on that belongs to no other window', d > .04, True)
real = H.cls; H.cls = lambda h: 'Chrome_WidgetWin_1'; r, d = after(); check(f'a program that does its work elsewhere ({1000 * d:.0f} ms)', d > .04, True)
now_[0] = new.h; H.cls = lambda h: 'RichEditD2DPT' if h == edit.h else 'Notepad'; d1, d2 = after()[1], after(plain=False)[1]; H.cls = real; now_[0] = edit.h; check('the new Notepad: at once after a plain key, never after a shortcut', (d1 < .04, d2 > .04), (True, True))
own = U.GetWindow; U.GetWindow = lambda h, k: 1; d = after()[1]; U.GetWindow = own; check('a dialog may close on it: only time helps', d > .04, True)
c = H.Calm(); H.LAST[0] = time.time(); t = time.perf_counter()
while not c.look(.1): time.sleep(.005)
check('asked for a longer proof it takes that long', time.perf_counter() - t > .08, True)
x = H.worked(me); t = time.perf_counter()
while time.perf_counter() - t < .1: pass
check('work is counted exactly', .05 < H.worked(me) - x < .4, True); check('nobody knows about a process that is not there', H.worked(0x7ffffff0), 0)

b = bell(); b.used = time.time() - 40; b.join(8); check('nobody waits any more: Windows is told to keep quiet', (b.is_alive(), b.up), (False, 0))
r, d = (H.LAST.__setitem__(0, time.time()), after)[1](); H.BELL[0].used = time.time(); check('and the next one hangs it up again', bell() is not b, True)
dead = H.Bell.run; H.Bell.run = lambda s: time.sleep(1); b = H.BELL[0]; b.used = 0; b.join(8); H.nap(.01, True); t = time.perf_counter(); n = H.nap(.05, True); d = time.perf_counter() - t; H.LAST[0] = time.time(); t = time.perf_counter(); r = H.settle(.06, 1, True); e = time.perf_counter() - t; H.Bell.run = dead
check('without a bell everything works by looking again', (n, .045 < d < .08, r, e > .04, H.still()), (False, True, True, True, False))
print(f'{bad} wrong' if bad else 'all right'); sys.exit(bool(bad))
