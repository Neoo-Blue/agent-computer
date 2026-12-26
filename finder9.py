# the last of 303 files, by its name, on macOS 15: what the reference says once the list has moved
import contextlib, io, os, pathlib, shutil, sys, time
os.environ['PC_ALONE'] = '1'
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
def named(ref):
    e = getattr(ref, 'element', None)
    if e is None: return None
    try: return S.get(e, 'AXFilename') or S.get(e, 'AXTitle') or S.get(e, 'AXValue') or S.get(e, 'AXDescription') or S.get(e, 'AXRole')
    except Exception as x: return type(x).__name__
def bx(b): return tuple(int(b[k]) for k in ('x', 'y', 'width', 'height')) if isinstance(b, dict) and 'x' in b else None
def brief(r): return (r.get('name'), bx(r.get('bounds')), r.get('states')) if isinstance(r, dict) and 'bounds' in r else bx(r) or (tuple(brief(x) for x in r) if isinstance(r, tuple) else r if isinstance(r, (int, float, str, bool, type(None))) else type(r).__name__)
def told(name, f, show):
    def g(*a, **k):
        t = time.time()
        try: r = f(*a, **k)
        except BaseException as x: say(name, show(a, k), '->', type(x).__name__, str(x)[:90], f'{time.time() - t:.2f} s'); raise
        say(name, show(a, k), '->', str(brief(r))[:200], f'{time.time() - t:.2f} s'); return r
    return g
whole_ = pc.whole
def whole(w, n, bar=None):
    say('whole begins:', n['name'], bx(n['bounds']), n.get('states'), 'the reference is', named(n['ref_id'])); r = whole_(w, n, bar)
    say('whole ends:', bx(r['bounds']), 'the reference is now', named(n['ref_id']), 'lies', bx(E.where(n['ref_id'])) if named(n['ref_id']) else None)
    say('afresh:', [(c['name'], bx(c['bounds']), c.get('states')) for c in E.tree(w['hwnd'], full=True) if c['name'] == n['name'] and c['role'] == 'option'], 'bar', [round(float(c.get('value') or 0), 4) for c in E.tree(w['hwnd'], full=True) if c['role'] == 'scrollbar']); return r
pc.whole = whole
E.act = told('act', E.act, lambda a, k: (named(a[0]), *a[1:])); E.where = told('where', E.where, lambda a, k: named(a[0])); H.click = told('CLICK', H.click, lambda a, k: a[1:3]); pc.slid = told('slid', pc.slid, lambda a, k: a[2]); pc.in_reach = told('in_reach', pc.in_reach, lambda a, k: a[2]); pc.off_edge = told('off_edge', pc.off_edge, lambda a, k: (bx(a[0]), a[2])); pc.bring_in = told('bring_in', pc.bring_in, lambda a, k: (a[1]['name'], bx(a[1]['bounds']), a[1].get('states'))); pc.exact = told('exact', pc.exact, lambda a, k: a[1])
for r in range(3):
    d = pathlib.Path('/tmp/md') / f'nine{time.time_ns() % 10 ** 7}'; (d / 'box').mkdir(parents=True); [(d / n).write_text(n) for n in (*(f'f{i:03}.txt' for i in range(300)), 'f777.txt.bak', LONG)]; W = d.name; quiet('open', str(d)); time.sleep(1.2); w = pc.window(W); h = w['hwnd']
    for n in ('f250.txt', 'f007.txt', LONG, 'f120.txt', LONG, 'f299.txt', 'f777.txt.bak', LONG):
        TALK[0] = n == LONG; T0[0] = time.time(); f = quiet('click', W, n); s = time.time() - T0[0]; TALK[0] = False; time.sleep(.4)
        c = [x['name'] for x in E.tree(h, full=True) if x['role'] == 'option' and 'selected' in x['states']]; print('ok ' if c == [n] else 'BAD', n, f'{s:.2f} s', '' if c == [n] else c, f[:120], flush=True)
    quiet('close', W)
