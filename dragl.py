# the Finder's list view: a file from further up onto the folder at the top, after the list stood at its end. Which one is taken along, and where did pc think that it lies
import contextlib, io, os, pathlib, sys, time
os.environ['PC_ALONE'] = '1'
import pc; H = pc.H; E = pc.E; S = H.S
LONG = 'Minutes of the meeting in March 2026.txt'
def quiet(*a):
    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        try: pc.main(list(a))
        except BaseException as x: print(type(x).__name__, str(x)[:200])
    return f.getvalue().replace('\n', ' / ')[:260]
out = lambda *a: print(*a, file=sys.__stdout__, flush=True)
b4 = lambda c: tuple(int(c['bounds'][k]) for k in ('x', 'y', 'width', 'height')); T0 = [0]; L = []; told = lambda *a: L.append((round(time.time() - T0[0], 3), *a))
place_, act_, carry_, send_, now_ = pc.place_of, E.act, H.carry, H.send, E.now
def place_of(*a, **k): t = time.time(); r = place_(*a, **k); told('place_of', a[1:], 'from', round(t - T0[0], 3), r[1], r[2] and (r[2].get('name'), b4(r[2]), r[2].get('states'))); return r
def act(ref, what, *a, **k): t = time.time(); r = act_(ref, what, *a, **k); told('act', what, a, 'from', round(t - T0[0], 3)); return r
def now(ref, *a, **k): r = now_(ref, *a, **k); told('now', r and (r['name'], b4(r))); return r
def under(p):
    try: n = E.at(*p); return n and (n['role'], n.get('name') or n.get('value'), b4(n))
    except BaseException as x: return type(x).__name__
def carry(h, p, g, q, *a, **k): told('carry', p, q); r = carry_(h, p, g, q, *a, **k); told('carried'); return r
def send(*a, **k):
    r = send_(*a, **k)
    for e in a:
        if e and e[0] == 'button': told('button', e, 'under it', under(S.pointer()))
    return r
pc.place_of, E.act, E.now, H.carry, H.send = place_of, act, now, carry, send; good = all_ = 0
for r in range(2):
    d = pathlib.Path('/tmp/md') / f'dl{time.time_ns() % 10 ** 7}'; (d / 'box').mkdir(parents=True); [(d / n).write_text(n) for n in (*(f'f{i:03}.txt' for i in range(300)), LONG)]; W = d.name; quiet('open', str(d)); time.sleep(1.2); quiet('key', W, 'cmd+2'); time.sleep(1.2)
    for i, name in enumerate(('f010.txt', 'f011.txt', 'f012.txt', 'f002.txt', 'f013.txt', 'f014.txt', 'f009.txt', 'f015.txt')):
        if i % 2 == 0: quiet('click', W, LONG)
        had = {x.name for x in (d / 'box').iterdir()}; L.clear(); T0[0] = time.time(); f = quiet('drag', W, name, 'box'); s = time.time() - T0[0]; time.sleep(1.5); new = sorted({x.name for x in (d / 'box').iterdir()} - had); ok = new == [name]; good += ok; all_ += 1
        out('ok ' if ok else 'BAD', r, i, name, f'{s:.2f} s', new, f[:200])
        if not ok or i == 0: [out('     ', *l) for l in L]; out('      in sight now', [(c['name'], int(c['bounds']['y'])) for c in E.tree(pc.window(W)['hwnd']) if c['role'] == 'treeitem' and 'offscreen' not in c['states']][-20:])
    quiet('close', W)
out('####', good, 'of', all_)
# the titles of the columns, in a folder with 303 entries: they are told, and a click on one sorts
d = pathlib.Path('/tmp/md/titles'); (d / 'box').mkdir(parents=True, exist_ok=True); [(d / n).write_text(n) for n in (*(f'f{i:03}.txt' for i in range(300)), LONG)]; quiet('open', str(d)); time.sleep(1.2); quiet('key', 'titles', 'cmd+2'); time.sleep(1.5)
rows = lambda: [c['name'] for c in E.tree(pc.window('titles')['hwnd']) if c['role'] == 'treeitem' and 'offscreen' not in c['states'] and (c['name'] in (LONG, 'box') or c['name'].endswith('.txt'))][:4]
out('titles told', [(c['role'], c['name'], b4(c), c.get('states')) for c in E.tree(pc.window('titles')['hwnd']) if c.get('name') in ('Name', 'Date Modified', 'Size', 'Kind')])
for w in ('Name', 'Name', 'Date Modified', 'Size', 'Name'):
    had = rows(); t = time.time(); f = quiet('click', 'titles', w); s = time.time() - t; time.sleep(1.2); out('title', w, f'{s:.2f} s', had, '->', rows(), f[:160])
quiet('close', 'titles')
