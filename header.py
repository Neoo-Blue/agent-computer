# the bar with the titles of the columns lies over the list it belongs to: what does the system tell of it, in the Finder and in other programs with lists?
import contextlib, io, os, pathlib, sys, time
os.environ['PC_ALONE'] = '1'
import pc, pc_mac as M; H = pc.H; E = pc.E; S = H.S
out = lambda *a: print(*a, file=sys.__stdout__, flush=True)
def quiet(*a):
    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        try: pc.main(list(a))
        except BaseException as x: print(type(x).__name__, str(x)[:300])
    return f.getvalue().replace('\n', ' / ')[:260]
names = lambda e: M.take_names(e) if hasattr(M, 'take_names') else (lambda v: (M.take(v.value) or []) if not M.AX.AXUIElementCopyAttributeNames(e, M.byref(v)) and v.value else [])(M.PTR())
def lists(e, deep=9):
    r = M.get(e, 'AXRole')
    if r in ('AXOutline', 'AXTable', 'AXBrowser'): yield e
    if deep:
        for k in (M.get(e, 'AXChildren') or [])[:40]: yield from lists(k, deep - 1)
def tell(w, title):
    out('#####', title); top = M.tops(w['hwnd'])[0]
    for l in lists(top):
        up = M.parent(l); h = M.get(l, 'AXHeader'); out('  list', M.get(l, 'AXRole'), repr(M.get(l, 'AXDescription')), M.box(l), 'in', M.get(up, 'AXRole'), M.box(up), 'header', h and (M.get(h, 'AXRole'), M.box(h), [(M.get(k, 'AXRole'), M.get(k, 'AXTitle'), M.box(k)) for k in (M.get(h, 'AXChildren') or [])[:3]]), 'rows', len(M.get(l, 'AXRows') or [])); out('    knows', ' '.join(names(l))[:700]); out('    pane knows', ' '.join(names(up))[:500])
        out('    first in sight', [(M.first_words(r), M.box(r)) for r in (M.get(l, 'AXVisibleRows') or [])[:4]]); b = M.box(up)
        if b: out('    going down', [(y, (lambda e: e and (M.get(e, 'AXRole'), M.first_words(e) if M.get(e, 'AXRole') != 'AXScrollArea' else '', M.box(e)))(M.at(b[0] + 70, y, w['hwnd']))) for y in range(b[1] + 1, b[1] + 64, 6)])
d = pathlib.Path('/tmp/md') / f'head{time.time_ns() % 10 ** 7}'; d.mkdir(parents=True); (d / 'box').mkdir(); [(d / f'f{i:03}.txt').write_text('x') for i in range(300)]; W = d.name; quiet('open', str(d)); time.sleep(1.2); quiet('key', W, 'cmd+2'); time.sleep(1.2)
w = pc.window(W); tell(w, 'the Finder, at the top')
bars = [c for c in E.tree(w['hwnd'], full=True) if c['role'] == 'scrollbar']; out([(c['value'], tuple(c['bounds'].values())) for c in bars])
for v in ('0.004', '0.01', '0.5'): E.act(max(bars, key=lambda c: c['bounds']['height'] + c['bounds']['x'])['ref_id'], 'set', v); time.sleep(.4); tell(w, f'the Finder, the bar at {v}'); r = quiet('shot', W); f = r.split(' / ')[0]; os.path.exists(f) and __import__('shutil').copy(f, os.environ['PC_PICS'] + f'/head{v}.png')
for a in ('Activity Monitor',): quiet('open', a); time.sleep(3); w = pc.window(a.lower()); tell(w, a)
