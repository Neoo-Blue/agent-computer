# GNOME 46: a click in the list view that said ok and had chosen nothing. The order of the exam, without the way along the bar
import contextlib, io, os, pathlib, sys, time
sys.path.insert(0, '/src'); os.environ['PC_ALONE'] = '1'
import pc; H = pc.H; E = pc.E; S = H.S
out = lambda *a, **k: print(*a, file=sys.__stdout__, flush=True, **k)
def quiet(*a):
    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        try: pc.main(list(a))
        except BaseException as x: print(type(x).__name__, str(x)[:300])
    return f.getvalue().replace('\n', ' / ')[:360]
d = pathlib.Path('/tmp/gnfar') / 'far'; (d / 'box').mkdir(parents=True); LONG = 'Minutes of the meeting in March 2026.txt'; [(d / n).write_text(n) for n in (*(f'f{i:03}.txt' for i in range(300)), LONG)]; quiet('open', str(d)); time.sleep(1.2); w = pc.window('far'); h = w['hwnd']
quiet('key', 'far', 'ctrl+1'); time.sleep(1.5); pc.slid = lambda *a, **k: None
b4 = lambda c: tuple(int(c['bounds'][k]) for k in ('x', 'y', 'width', 'height'))
def rows(): return [(c['name'], b4(c)[1], b4(c)[3], *(q for q in c.get('states') or [])) for c in E.tree(h, full=True) if c['role'] == 'row']
def bar(): return next(((c.get('value'), c.get('most'), b4(c)) for c in E.tree(h, full=True) if c['role'] == 'scrollbar' and c['bounds']['height'] > 100), None)
def chosen(): return [c['name'] for c in E.tree(h, full=True) if 'selected' in (c.get('states') or []) and c['role'] in ('cell', 'row')][:3]
T0 = [0]; told = lambda *a: out(f'   {time.time() - T0[0]:5.2f}', *a)
def wrap(o, n, show):
    f = getattr(o, n)
    def g(*a, **k):
        try: r = f(*a, **k)
        except BaseException as e: told(n, show(a, None), type(e).__name__, str(e)[:90]); raise
        told(n, show(a, r)); return r
    setattr(o, n, g)
name = lambda ref: (m := E.now(ref)) and (m['name'], b4(m), m['states'])
wrap(E, 'act', lambda a, r: (name(a[0]), a[1:], r)); wrap(E, 'hits', lambda a, r: (name(a[0]), a[1:], r)); wrap(H, 'click', lambda a, r: (a[1:], r)); wrap(H, 'grow', lambda a, r: r); wrap(pc, 'larger', lambda a, r: r and (r[0]['bounds'], r[1].get('name'), r[1].get('bounds'), r[1].get('states')))
wrap(pc, 'own_press', lambda a, r: (a[2].get('name'), a[2].get('bounds'), a[2].get('states'), r)); wrap(pc, 'whole', lambda a, r: (a[1].get('name'), b4(a[1]), r and b4(r)))
for n in ('f199.txt', 'f011.txt', LONG, 'f005.txt', 'f000.txt', LONG):
    out('#####', n, 'bar', bar(), 'window', b4(pc.window('far')), 'rows', rows()[:3], '..', rows()[-3:], len(rows())); T0[0] = time.time(); r = quiet('click', 'far', n); s = time.time() - T0[0]; c0 = chosen(); time.sleep(.3); quiet('key', 'far', 'ctrl+c'); q = quiet('clip'); out('ok ' if n in q and q.count('.txt') == 1 else 'BAD', n, f'{s:.2f} s', '|', q[-90:], '|', r[:200]); out('   bar', bar(), 'chosen at once', c0, 'later', chosen())
quiet('close', 'far')
