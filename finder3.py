# a folder of 300 in the Finder: what its scroll bar takes, and when the files further down are told
import contextlib, io, os, pathlib, shutil, subprocess, sys, time
os.environ['PC_ALONE'] = '1'
import pc; H = pc.H; E = pc.E; S = H.S; T0 = time.time(); PICS = pathlib.Path(os.environ.get('PC_PICS', '/tmp/pics')); PICS.mkdir(exist_ok=True)
def snap(n): subprocess.run(['screencapture', '-x', str(PICS / n)], capture_output=True, timeout=30)
d = pathlib.Path('/tmp/md/crowdfolder'); shutil.rmtree(d, ignore_errors=True); (d / 'box').mkdir(parents=True); [(d / f'f{i:03}.txt').write_text(str(i)) for i in range(300)]; pc.main(['open', str(d)]); time.sleep(1)
w = pc.window('crowdfolder'); h = w['hwnd']; o = w['bounds']; print('window', o)
def look_():
    t0 = time.time(); t = E.tree(h, full=True); own = [n for n in t if (n['name'] or '').startswith('f') and n['role'] == 'option']; bars = [n for n in t if n['role'] == 'scrollbar']; l = next((n for n in t if n['role'] == 'list'), None)
    seen = [n['name'] for n in own if o['y'] + 50 <= n['bounds']['y'] < o['y'] + o['height']]; return bars, l, f'{time.time() - t0:.2f} s, {len(own)} told, in sight {seen[:1]}..{seen[-1:]} ({len(seen)}), last {own[-1]["name"] if own else None} at {own[-1]["bounds"]["y"] if own else None}, list {tuple(l["bounds"].values()) if l else None}, bars {[(b["value"], b["bounds"]["x"]) for b in bars]}'
bars, l, r = look_(); print('at first:', r); bar = max(bars, key=lambda b: b['bounds']['x']); e = bar['ref_id'].element
print('can its value be put?', S.can_put(e, 'AXValue'), 'value', S.get(e, 'AXValue'), 'actions', S.actions(e))
for v in (.5, .83, .1):
    t0 = time.time(); r = S.act(e, 'set', repr(v)); print(f'set {v}: {r} after {time.time() - t0:.2f} s, value {S.get(e, "AXValue")}')
    for k in range(5): print('   ', f'{time.time() - t0:.2f}', look_()[2]); time.sleep(.15)
    snap(f'set-{v}.png')
S.act(e, 'set', '0.0'); time.sleep(.5); x, y = int(o['x'] + o['width'] * .6), int(o['y'] + o['height'] * .6)
for n in (-60, -60, -80, 300):
    t0 = time.time(); H.wheel(h, x, y, n); print(f'wheel {n}: {time.time() - t0:.2f} s')
    for k in range(4): print('   ', f'{time.time() - t0:.2f}', look_()[2]); time.sleep(.15)
snap('wheel.png')
import cProfile, pstats
def loud(name, f):
    def g(*a, **k): t0 = time.time(); r = f(*a, **k); print(f'      {time.time() - T0:6.2f} {name}{str(a[1:3])[:60]} {time.time() - t0:.2f} s -> {str(r)[:200]}', flush=True); return r
    return g
pc.slid = loud('slid', pc.slid); pc.typed_to = loud('typed_to', pc.typed_to); pc.further = loud('further', pc.further); E.act = loud('act', E.act); H.wheel = loud('wheel', H.wheel); E.inside = loud('inside', E.inside); E.shelf = loud('shelf', E.shelf)
t0 = time.time()
try: pc.main(['click', 'crowdfolder', 'f250.txt'])
except BaseException as x_: print(type(x_).__name__, str(x_)[:300])
print(f'click f250: {time.time() - t0:.2f} s', look_()[2])
