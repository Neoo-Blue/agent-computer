# far files in GNOME's Files, with a trace: what the reference says once the list has moved, and why a click is not made with the mouse
import contextlib, io, os, pathlib, sys, time
sys.path.insert(0, '/src'); os.environ['PC_ALONE'] = '1'
import pc; H = pc.H; E = pc.E; S = H.S
LONG = 'Minutes of the meeting in March 2026.txt'
def quiet(*a):
    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        try: pc.main(list(a))
        except BaseException as x: print(type(x).__name__, str(x)[:200])
    return f.getvalue().replace('\n', ' / ')[:260]
T0 = [time.time()]; TALK = [False]
def say(*a):
    if TALK[0]: print(f'      {time.time() - T0[0]:5.2f}', *a, file=sys.__stdout__, flush=True)
def named(ref): return (E0(ref) or {}).get('name') if getattr(ref, 'element', None) is not None else None
def bx(b): return tuple(int(b[k]) for k in ('x', 'y', 'width', 'height')) if isinstance(b, dict) and 'x' in b else None
def brief(r): return (r.get('name'), bx(r.get('bounds')), r.get('states')) if isinstance(r, dict) and 'bounds' in r else bx(r) or (tuple(brief(x) for x in r) if isinstance(r, tuple) else r if isinstance(r, (int, float, str, bool, type(None))) else type(r).__name__)
def told(name, f, show):
    def g(*a, **k):
        t = time.time()
        try: r = f(*a, **k)
        except BaseException as x: say(name, show(a, k), '->', type(x).__name__, str(x)[:90], f'{time.time() - t:.2f} s'); raise
        say(name, show(a, k), '->', str(brief(r))[:200], f'{time.time() - t:.2f} s'); return r
    return g
E0 = E.now; n1 = lambda a, k: brief(a[1])
E.act = told('act', E.act, lambda a, k: (named(a[0]), *a[1:])); E.where = told('where', E.where, lambda a, k: named(a[0])); E.now = told('now', E.now, lambda a, k: ''); E.hits = told('hits', E.hits, lambda a, k: (named(a[0]), *a[1:])); H.click = told('CLICK', H.click, lambda a, k: a[1:]); H.front = told('front', H.front, lambda a, k: a)
for f, show in dict(itself=n1, whole=n1, rolled=n1, bring_in=n1, slid=lambda a, k: a[2:], in_reach=lambda a, k: a[2], off_edge=lambda a, k: (bx(a[0]), a[2]), cut_away=lambda a, k: (bx(a[0]), bx(a[1])), exact=lambda a, k: a[1:2]).items(): setattr(pc, f, told(f, getattr(pc, f), show))
for r in range(2):
    d = pathlib.Path('/tmp/gnfar') / f'far{time.time_ns() % 10 ** 7}'; (d / 'box').mkdir(parents=True); [(d / n).write_text(n) for n in (*(f'f{i:03}.txt' for i in range(300)), 'f777.txt.bak', LONG)]; W = d.name; quiet('open', str(d)); time.sleep(1.2); w = pc.window(W); h = w['hwnd']
    for n in ('f250.txt', 'f007.txt', LONG, 'f120.txt', 'f299.txt', 'f004.txt', 'f777.txt.bak', 'f061.txt'):
        TALK[0] = r == 0; T0[0] = time.time(); f = quiet('click', W, n); s = time.time() - T0[0]; TALK[0] = False; time.sleep(.3)
        c = [x['name'] for x in E.tree(h, full=True) if x['role'] in ('cell', 'option', 'listitem') and 'selected' in x['states']]; quiet('key', W, 'ctrl+c'); q = quiet('clip'); print('ok ' if n in q and q.count('.txt') == 1 + n.endswith('.bak') * 0 else 'BAD', n, f'{s:.2f} s', c, '|', q[-60:], '|', f[:140], flush=True)
    quiet('close', W)
