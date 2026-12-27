# what mends it when a click on a file in the Finder sometimes chooses nothing: small steps, cmd+c, or whether anybody asked what lies there
import contextlib, io, os, pathlib, subprocess, sys, time
os.environ['PC_ALONE'] = '1'
import pc; H = pc.H; E = pc.E; S = H.S; PICS = pathlib.Path(os.environ.get('PC_PICS', '/tmp/pics')); PICS.mkdir(exist_ok=True)
def folder():
    global w, h, o, name, bar
    d = pathlib.Path('/tmp/md') / f'six{time.time_ns() % 10 ** 8}'; (d / 'box').mkdir(parents=True); [(d / f'f{i:03}.txt').write_text(str(i)) for i in range(300)]; name = d.name; quiet('open', str(d)); time.sleep(1.5)
    w = pc.window(name); h = w['hwnd']; o = w['bounds']; bar = max((n for n in E.tree(h, full=True) if n['role'] == 'scrollbar'), key=lambda b: b['bounds']['x']); return d
def quiet(*a):
    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        try: pc.main(list(a))
        except BaseException as x: print(type(x).__name__, str(x)[:160])
    return f.getvalue().replace('\n', ' / ')[:170]
def tree(): return E.tree(h, full=True)
def file(n): return next((c for c in tree() if c['name'] == n and c['role'] == 'option'), None)
def chosen(): return [n['name'] for n in tree() if n['role'] == 'option' and 'selected' in n['states']]
def to(*vs):
    for v in vs: E.act(bar['ref_id'], 'set', repr(v)); time.sleep(.05); tree(); tree()
def click(n, ask=False, wait=0):
    c = file(n)
    if not c: return 'not told'
    b = c['bounds']; x, y = b['x'] + 32, b['y'] + 32; time.sleep(wait)
    if ask: E.hits(c['ref_id'], x, y); E.at(x, y)
    H.click(h, x, y); time.sleep(.6); r = chosen(); return f'{"ok " if r == [n] else "BAD"} at {(x, y)} chosen {r}'

SETS = []; act_ = E.act
def act(ref, what, value=None, secs=2.0):
    if what == 'set': SETS.append((round(time.time() - T0, 2), value))
    return act_(ref, what, value, secs) if value is not None else act_(ref, what)
E.act = act; T0 = time.time(); val = lambda: S.get(bar['ref_id'].element, 'AXValue')
def nudge(how, n):
    v = val()
    if how == 'the same value': act_(bar['ref_id'], 'set', repr(v))
    elif how == 'two points further': act_(bar['ref_id'], 'set', repr(v + (2 / 5300 if v < .5 else -2 / 5300)))
    elif how == 'the wheel by one and back': H.wheel(h, o['x'] + 540, o['y'] + 240, -1); time.sleep(.1); H.wheel(h, o['x'] + 540, o['y'] + 240, 1)
    elif how == 'the mouse moved': S.send([('move', o['x'] + 500, o['y'] + 300)]); time.sleep(.05); S.send([('move', o['x'] + 520, o['y'] + 310)])
    elif how == 'ten points further': act_(bar['ref_id'], 'set', repr(v + (10 / 5300 if v < .5 else -10 / 5300)))
    time.sleep(.15); return f'{v:.5f} -> {val():.5f}'
WAYS = ['the same value', 'two points further', 'the wheel by one and back', 'the mouse moved', 'ten points further']; bad = 0; good = {}
import random; random.seed(int(os.environ.get('SEED', 1)))
for r in range(3):
    d = folder(); last = None
    for k in range(9):
        n = f'f{random.choice((3, 7, 12, 30, 44, 61, 88, 120, 171, 250, 280)):03}.txt'
        if n == last: continue
        last = n; SETS.clear(); t0 = time.time(); a = quiet('click', name, n); t1 = time.time(); time.sleep(.4); c = chosen(); gaps = [round(b[0] - a_[0], 2) for a_, b in zip(SETS, SETS[1:])]
        print('ok ' if c == [n] else 'BAD', n, f'{t1 - t0:.2f} s', 'set', [v for _, v in SETS], 'gaps', gaps, 'click', round(t1 - T0 - SETS[-1][0], 2) if SETS else None, 'after the last;', a[:60] if c != [n] else '', flush=True)
        if c != [n]:
            bad += 1
            for w_ in WAYS[(bad - 1) % len(WAYS):] + WAYS[:(bad - 1) % len(WAYS)]:
                s = nudge(w_, n); q = click(n); print(f'      {w_}: {s}: {q}', flush=True)
                if q.startswith('ok'): good[w_] = good.get(w_, 0) + 1; break
    quiet('close', name)
print('bad', bad, 'mended by', good)
