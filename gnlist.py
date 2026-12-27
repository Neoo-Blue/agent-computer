# GNOME's Files in its list view: what its controls look like, and what each search for a file does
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
b4 = lambda c: tuple(int(c['bounds'][k]) for k in ('x', 'y', 'width', 'height')); one = lambda c: f"{'  ' * c['depth']}{c['role']}/{c.get('cls')} {str(c.get('name'))[:30]!r} {b4(c)} {'ref' if c.get('ref_id') else '-'} {c.get('value')} most {c.get('most')} {','.join(c.get('states') or [])}"
quiet('key', 'far', 'ctrl+1'); r = quiet('click', 'far', 'f199.txt'); quiet('key', 'far', 'ctrl+c'); q = quiet('clip'); out('ok ' if 'f199.txt' in q and q.count('.txt') == 1 else 'BAD', 'right after the change of the view', r[:200], q[-90:]); quiet('key', 'far', 'ctrl+Home'); time.sleep(1); out('window', w['bounds'], 'kit', S.kit(h)); t = E.tree(h, full=True); out(len(t), 'nodes')
i = next((i for i, c in enumerate(t) if c.get('name') in ('f000.txt', 'f001.txt', 'box')), 20)
for c in t[max(0, i - 34):i + 14]: out(one(c))
out('bars:'); [out(one(c)) for c in t if c['role'] == 'scrollbar']
f = E.far(h); out('far', len(f), [(c['role'], c['name'], c.get('states')) for c in f[:6]], '..', [c['name'] for c in f[-4:]])
act_, inside_, wheel_ = E.act, E.inside, H.wheel; T0 = [0]; told = lambda *a: out(f'   {time.time() - T0[0]:5.2f}', *a)
def act(ref, what, value=None):
    try: r = act_(ref, what, value) if value is not None else act_(ref, what); told('act', what, value, '->', r); return r
    except BaseException as e: told('act', what, value, type(e).__name__, str(e)[:80]); raise
def inside(ref, *a):
    r = inside_(ref, *a); n = [(c.get('name'), int(c['bounds']['y'])) for c in r or [] if c['role'] in (*pc.ROWS, 'cell') and c.get('name')]; told('inside', len(r or []), 'named', len(n), n[:2], n[-2:]); return r
def wheel(*a, **k): told('wheel', a[1:]); return wheel_(*a, **k)
E.act, E.inside, H.wheel = act, inside, wheel
def chosen(): return [c['name'] for c in E.tree(h, full=True) if 'selected' in (c.get('states') or []) and c['role'] in ('cell', 'row')][:3]
def bar(): return next(((c.get('value'), c.get('most')) for c in E.tree(h, full=True) if c['role'] == 'scrollbar' and c['bounds']['height'] > 100), None)
def one_(n):
    out('#####', n); T0[0] = time.time(); r = quiet('click', 'far', n); s = time.time() - T0[0]; time.sleep(.3); quiet('key', 'far', 'ctrl+c'); q = quiet('clip'); out('ok ' if n in q and q.count('.txt') == 1 else 'BAD', n, f'{s:.2f} s', '|', q[-90:], '|', r[:200]); out('   bar', bar(), 'selected', chosen())
for n in ('f199.txt', 'f011.txt', LONG): one_(n)
out('##### drag f010.txt onto box'); T0[0] = time.time(); r = quiet('drag', 'far', 'f010.txt', 'box'); time.sleep(.6); out(f'{time.time() - T0[0]:.2f} s', r[:200], [x.name for x in (d / 'box').iterdir()])
for n in ('f250.txt', 'f000.txt', 'f299.txt', 'f120.txt'): one_(n)
out('##### now without the way along the bar, as it was before'); slid_ = pc.slid; pc.slid = lambda *a, **k: None; press_, hits_, click_ = pc.press, E.hits, H.click
def hits(ref, x, y, *a): r = hits_(ref, x, y, *a); told('hits', E.now(ref), (x, y), r); return r
def click(*a, **k): told('click', a[1:]); return click_(*a, **k)
E.hits, H.click = hits, click
for n in ('f011.txt', LONG, 'box'): one_(n)
quiet('close', 'far')
