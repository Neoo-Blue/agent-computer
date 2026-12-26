# the copying drag on a Mac: does the pointer show that it will be a copy, and when? With a quiet machine and with a busy one
import contextlib, ctypes as C, io, os, pathlib, shutil, subprocess, sys, time
os.environ['PC_ALONE'] = '1'
import pc; H = pc.H; E = pc.E; S = H.S; SL = S.SL
def quiet(*a):
    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        try: pc.main(list(a))
        except BaseException as x: print(type(x).__name__, str(x)[:200])
    return f.getvalue().replace('\n', ' / ')[:200]
def look():  # how many green points the pointer has, and how large its picture is
    me = SL.SLSMainConnectionID(); n = S.INT()
    if SL.SLSGetGlobalCursorDataSize(me, C.byref(n)) or not 0 < n.value < 4_000_000: return None
    b = (C.c_ubyte * n.value)(); row, depth, parts, bits = S.INT(), S.INT(), S.INT(), S.INT(); r, hot = S.Rect(), S.Point()
    if SL.CGSGetGlobalCursorData(me, b, C.byref(n), C.byref(row), C.byref(r), C.byref(hot), C.byref(depth), C.byref(parts), C.byref(bits)): return None
    raw = bytes(b); return sum(1 for i in range(0, len(raw) - 3, 4) if raw[i + 3] > 100 and (g := raw[i + 1]) > 110 and g > raw[i] * 1.5 and g > raw[i + 2] * 1.5), (int(r.w), int(r.h))
SEEN = []; send_ = H.send
def send(*a, **k):
    r = send_(*a, **k); t = time.time(); x = look(); SEEN.append((round(t % 100, 3), x, round(time.time() - t, 3))); return r
N = int(os.environ.get('N', 24))
for busy in (0, 1, 2):
    d = pathlib.Path('/tmp/md') / f'copy{busy}folder'; shutil.rmtree(d, True); (d / 'box').mkdir(parents=True); [(d / f'f{i:02}.txt').write_text(str(i)) for i in range(N)]; quiet('open', str(d)); time.sleep(1.5); load = [subprocess.Popen(['sh', '-c', 'while :; do :; done']) for _ in range(busy * os.cpu_count())]; bad = 0; print('#### busy', busy, 'the pointer now', look(), flush=True)
    for i in range(N):
        SEEN.clear(); H.send = send if i % 3 == 0 else send_; r = quiet('drag', d.name, f'f{i:02}.txt', 'box', 'ctrl'); H.send = send_; end = time.time() + 3; a, c = d / f'f{i:02}.txt', d / 'box' / f'f{i:02}.txt'
        while not c.exists() and time.time() < end: time.sleep(.05)
        time.sleep(.2); what = 'copied' if a.exists() and c.exists() else 'MOVED' if c.exists() else 'nothing'; bad += what != 'copied'; q = []
        for t, x, s in SEEN:
            if not q or q[-1][1] != x: q.append((t, x, s))
        print('  ', i, what, '' if what == 'copied' else r[:120], 'pointer', q[:9], 'last', SEEN[-1:] , flush=True)
        if 'finder "box"' in r or 'no open window' in r: quiet('open', str(d)); time.sleep(1.5)
    print('#### busy', busy, 'of', N, bad, 'not copied', flush=True); [p.kill() for p in load]; quiet('close', d.name)
