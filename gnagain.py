# GNOME's older Files, a folder of 303: from icons to the list view, and at once a file far down in it is clicked, again and again. gnagain.py HOW_OFTEN [busy]
import contextlib, io, multiprocessing, os, pathlib, shutil, sys, time
sys.path.insert(0, '/src'); os.environ['PC_ALONE'] = '1'
def burn():
    while True: pass
import pc; H = pc.H; E = pc.E; S = H.S
out = lambda *a, **k: print(*a, file=sys.__stdout__, flush=True, **k)
def quiet(*a):
    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        try: pc.main(list(a))
        except BaseException as x: print(type(x).__name__, str(x)[:300])
    return f.getvalue().replace('\n', ' / ')
LOG = []; T0 = [0]
def wrap(o, n, show, deep=[0]):
    f = getattr(o, n)
    def g(*a, **k):
        t = time.time()
        try: r = f(*a, **k)
        except BaseException as e: LOG.append(f'   {t - T0[0]:5.2f} +{time.time() - t:.2f} {n} {type(e).__name__} {str(e)[:120]}'); raise
        LOG.append(f'   {t - T0[0]:5.2f} +{time.time() - t:.2f} {n} {show(a, r)}'); return r
    setattr(o, n, g)
name = lambda c: c and (c.get('role'), c.get('name'), [q for q in c.get('states') or []], tuple(int(v) for v in (c.get('bounds') or {}).values())) if isinstance(c, dict) or not c else name(c[1])
wrap(E, 'far', lambda a, r: (len(r), [c['name'] for c in r if 'f199' in c['name']])); wrap(E, 'tree', lambda a, r: (len(r), getattr(r, 'took', 0) and round(r.took, 2), [c['name'] for c in r if str(c.get('name')).startswith('f')][:3])); wrap(E, 'act', lambda a, r: (a[1:], r))
for n in ('further', 'slid', 'exact', 'bring_in', 'on_picture', 'larger', 'reach', 'own_press', 'locate', 'the_file', 'plainly'):
    if hasattr(pc, n): wrap(pc, n, lambda a, r, n=n: (str(a[1])[:60] if len(a) > 1 else '', name(r) if isinstance(r, (dict, tuple)) else str(r)[:80]))
LONG = 'Minutes of the meeting in March 2026.txt'; f = pathlib.Path('/tmp/gnfar/pcbasicscrowd'); W = f.name; shutil.rmtree(f, True); (f / 'box').mkdir(parents=True); [(f / n).write_text(n) for n in (*(f'f{i:03}.txt' for i in range(300)), 'f777.txt.bak', LONG)]
out(quiet('open', str(f))[:200]); time.sleep(3); load = [multiprocessing.Process(target=burn, daemon=True) for _ in range(5 if 'busy' in sys.argv else 0)]; [p.start() for p in load]
bad = 0
for i in range(int(sys.argv[1])):
    quiet('key', W, 'ctrl+2'); time.sleep(1.2); quiet('click', W, 'f250.txt') if i % 2 else 0; quiet('key', W, 'ctrl+1'); time.sleep((1, .3, 0, 1, 2)[i % 5])
    LOG.clear(); T0[0] = time.time(); r = quiet('click', W, 'f199.txt'); s = time.time() - T0[0]; log = LOG[:]; quiet('key', W, 'ctrl+c'); time.sleep(.2); q = quiet('clip'); ok = 'f199.txt' in q and q.count('.txt') == 1; bad += not ok
    out(f'{"ok " if ok else "BAD"} {i} {s:.2f} s', '' if ok else (r[:300], q[:200]))
    if not ok or s > 1.5: out('\n'.join(l[:300] for l in log[:90]))
    if not ok:
        h = pc.window(W)['hwnd']
        for k in range(8): t = time.time(); x = E.far(h, want='f199.txt'); n = len(E.tree(h)); out(f'   later {time.time() - T0[0]:.1f}: far {len(x)} in {time.time() - t:.2f} s, tree {n}'); time.sleep(.5)
[p.terminate() for p in load]
out(f'#### {bad} wrong'); os._exit(0)
