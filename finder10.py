# macOS 26, the Finder's list view: what its controls look like, and what each step of the search along the bar sees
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
b4 = lambda c: tuple(int(c['bounds'][k]) for k in ('x', 'y', 'width', 'height'))
T0 = [0]; told = lambda *a: out(f'   {time.time() - T0[0]:5.2f}', *a)
for r in range(2):
    d = pathlib.Path('/tmp/md') / f'ten{time.time_ns() % 10 ** 7}'; (d / 'box').mkdir(parents=True); [(d / n).write_text(n) for n in (*(f'f{i:03}.txt' for i in range(300)), 'f777.txt.bak', LONG)]; W = d.name; quiet('open', str(d)); time.sleep(1.2); w = pc.window(W); h = w['hwnd']; quiet('key', W, 'cmd+2'); time.sleep(1.2)
    if not r:
        t = E.tree(h, full=True); out('window', b4(w), len(t)); i = next((i for i, c in enumerate(t) if c.get('name') == 'box'), 0)
        for c in t[max(0, i - 30):i + 22]: out('  ' * c['depth'], c['role'], c.get('cls'), repr(c.get('name')), b4(c), 'ref' if c.get('ref_id') else '-', c.get('value'), c.get('aid'), c.get('states'))
        out('bars', [(b4(c), c.get('value'), c.get('states')) for c in t if c['role'] == 'scrollbar']); out('named Name:', [(c['role'], c.get('name'), b4(c), c['depth']) for c in t if c.get('name') in ('Name', 'Size', 'Kind', 'Date Modified')])
        act_, inside_, wheel_ = E.act, E.inside, H.wheel
        def act(ref, what, value=None):
            t0 = time.time(); r = act_(ref, what, value) if value is not None else act_(ref, what); told('act', what, value, '->', r, f'{time.time() - t0:.2f}'); return r
        def inside(ref, *a):
            t0 = time.time(); r = inside_(ref, *a); n = [(c['name'], c['role'], int(c['bounds']['x']), int(c['bounds']['y'])) for c in r or [] if c['role'] in (*pc.ROWS, 'cell') and c.get('name')]; told('inside', len(r or []), 'named', len(n), n[:5], '..', n[-3:], f'{time.time() - t0:.2f}'); return r
        def wheel(*a, **k): told('wheel', a[1:]); return wheel_(*a, **k)
        E.act, E.inside, H.wheel = act, inside, wheel
    for n in ('f199.txt', 'f011.txt', LONG, 'f120.txt', LONG):
        out('#####', n); T0[0] = time.time(); f = quiet('click', W, n); s = time.time() - T0[0]; time.sleep(.4); c = pathlib.Path('/tmp/x'); q = (quiet('key', W, 'cmd+c'), quiet('clip'))[1]; out('ok ' if n in q else 'BAD', n, f'{s:.2f} s', q[-90:], '|', f[:160])
    T0[0] = time.time(); f = quiet('drag', W, 'f010.txt', 'box'); time.sleep(1); out('drag', f'{time.time() - T0[0] - 1:.2f} s', f[:120], [x.name for x in (d / 'box').iterdir()])
    quiet('close', W)
