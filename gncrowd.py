# GNOME's Files, a folder of 303 that opens in the list view at once: the drag of the exam, with every step told
import contextlib, io, os, pathlib, shutil, sys, time
sys.path.insert(0, '/src'); os.environ['PC_ALONE'] = '1'
import pc; H = pc.H; E = pc.E; S = H.S
out = lambda *a, **k: print(*a, file=sys.__stdout__, flush=True, **k)
def quiet(*a):
    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        try: pc.main(list(a))
        except BaseException as x: print(type(x).__name__, str(x)[:300])
    return f.getvalue().replace('\n', ' / ')[:360]
b4 = lambda c: tuple(int(c['bounds'][k]) for k in ('x', 'y', 'width', 'height')); TALK = [0]; T0 = [0]
def told(*a):
    if TALK[0]: out(f'   {time.time() - T0[0]:5.2f}', *a)
def name(ref):
    try: m = E.now(ref); return m and (m['name'], b4(m))
    except BaseException as x: return type(x).__name__
def wrap(o, n, show):
    f = getattr(o, n)
    def g(*a, **k):
        try: r = f(*a, **k)
        except BaseException as e: told(n, show(a, None), type(e).__name__, str(e)[:120]); raise
        told(n, show(a, r)); return r
    setattr(o, n, g)
wrap(E, 'act', lambda a, r: (name(a[0]), a[1:], r)); wrap(pc, 'place_of', lambda a, r: (a[1], r and r[1], r and r[2] and (r[2]['role'], r[2]['name'], b4(r[2]))))
LONG = 'Minutes of the meeting in March 2026.txt'; f = pathlib.Path('/tmp/gnfar/pcbasicscrowd'); W = f.name
def rows(h): return [(c['name'], b4(c)[1], *(q for q in c.get('states') or [])) for c in E.tree(h, full=True) if c['role'] == 'row']
carry_ = H.carry
def carry(h, a, g, b, *k):
    told('carry', a, '->', b, 'rows', rows(h)[:8]); send_ = H.send; mid = []
    def send(ev):
        r = send_(ev)
        if any(e[0] == 'button' for e in (ev if isinstance(ev, list) else [ev]) if isinstance(e, tuple)): mid.append((round(time.time() - T0[0], 2), ev))
        return r
    H.send = send
    try: r = carry_(h, a, g, b, *k)
    finally: H.send = send_
    told('put down', mid); told('rows', rows(h)[:8]); return r
H.carry = carry
for i in range(4):
    shutil.rmtree(f, True); (f / 'box').mkdir(parents=True); [(f / n).write_text(n) for n in (*(f'f{i:03}.txt' for i in range(300)), 'f777.txt.bak', LONG)]; quiet('open', str(f)); time.sleep(.6)
    if not i: quiet('key', W, 'ctrl+1'); time.sleep(1); quiet('close', W); time.sleep(.5); continue
    out('##### round', i); inside = lambda: sorted(x.name for x in (f / 'box').iterdir()); h = pc.window(W)['hwnd']; out('kinds', len(rows(h)), rows(h)[:4])
    for n in ('f250.txt', 'f007.txt', LONG): r = quiet('click', W, n); out('click', n, r[:80])
    r = quiet('drag', W, 'f250.txt', 'box'); out('drag f250', r[:140], inside()); T0[0] = time.time(); TALK[0] = 1
    r = quiet('drag', W, 'f003.txt', 'box'); TALK[0] = 0; end = time.time() + 2.5
    while time.time() < end and not inside(): time.sleep(.05)
    out('ok ' if inside() == ['f003.txt'] else 'BAD', 'drag f003', r[:140], inside(), 'rows now', rows(h)[:8]); quiet('shot', W)
    for n in ('f004.txt', 'f005.txt'): T0[0] = time.time(); TALK[0] = 1; r = quiet('drag', W, n, 'box'); TALK[0] = 0; time.sleep(1); out('and', n, r[:140], inside())
    quiet('close', W); time.sleep(.5)
