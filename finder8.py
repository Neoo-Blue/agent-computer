# is it the look right after a jump that breaks it, when a click on a file in the Finder sometimes chooses nothing: small steps, cmd+c, or whether anybody asked what lies there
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

import random
WAIT = [0]; SETS = [0]; act_ = E.act
def act(ref, what, value=None, secs=2.0):
    r = act_(ref, what, value, secs) if value is not None else act_(ref, what)
    if what in ('set', 'show'): SETS[0] += 1; time.sleep(WAIT[0])
    return r
E.act = act; T0 = time.time(); sums = {}; back = {}
for wait in (0, .1, .05, .2, 0, .1, .03, .3):
    if time.time() - T0 > 235: break
    WAIT[0] = wait; random.seed(5); d = folder(); last = None; line = []; spent = []
    for k in range(9):
        n = f'f{random.choice((3, 7, 12, 88, 120, 171, 250, 280)):03}.txt'
        if n == last: continue
        last = n; SETS[0] = 0; t0 = time.time(); a = quiet('click', name, n); spent.append(time.time() - t0); time.sleep(.35); c = chosen(); ok = c == [n]; line.append(f'{"ok" if ok else "BAD"} {n[:4]} {SETS[0]} jumps {spent[-1]:.1f} s'); s = sums.setdefault(wait, [0, 0, 0.0]); s[0] += SETS[0] > 0; s[1] += SETS[0] > 0 and not ok; s[2] += spent[-1]
        if not ok and SETS[0]:
            v = S.get(bar['ref_id'].element, 'AXValue'); q = click(n)
            for how, far, pause in (('far away and back, calmly', .95 if v < .5 else .05, .3), ('to another view and back', None, .3)):
                if q.startswith('ok'): break
                if far is not None: act_(bar['ref_id'], 'set', repr(far)); time.sleep(pause); act_(bar['ref_id'], 'set', repr(v)); time.sleep(pause)
                else: quiet('key', name, 'cmd+2'); time.sleep(.6); quiet('key', name, 'cmd+1'); time.sleep(.6); E.act(bar['ref_id'], 'set', repr(v)) if S.get(bar['ref_id'].element, 'AXValue') is not None else None; time.sleep(.3)
                q = click(n); b = back.setdefault(how, [0, 0]); b[0] += 1; b[1] += q.startswith('ok')
            line[-1] += f' [then: {q[:40]}]'
    print(f'wait {wait}: ' + ' | '.join(line), flush=True); quiet('close', name)
print('wait: clicks after jumps, of them wrong, seconds in all'); [print('  ', k, v) for k, v in sorted(sums.items())]; print('back', back)
