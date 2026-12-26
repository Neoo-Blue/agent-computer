# GNOME's Files, 303 files, in its list view: what lies over the goal at the lower end while a file is held there
import contextlib, io, os, pathlib, shutil, sys, time
sys.path.insert(0, '/src'); os.environ['PC_ALONE'] = '1'
import pc; H = pc.H; E = pc.E; S = H.S
from PIL import Image
out = lambda *a, **k: print(*a, file=sys.__stdout__, flush=True, **k); PICS = pathlib.Path('/tmp/pics')
def quiet(*a):
    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        try: pc.main(list(a))
        except BaseException as x: print(type(x).__name__, str(x)[:300])
    return f.getvalue().replace('\n', ' / ')[:360]
b4 = lambda c: tuple(int(c['bounds'][k]) for k in ('x', 'y', 'width', 'height'))
f = pathlib.Path('/tmp/gnfar/pcbasicscrowd'); W = f.name; carry_ = H.carry; now_ = ['']
def low(h, y0):
    for c in E.tree(h, full=True):
        b = b4(c)
        if b[1] + b[3] > y0 and b[3] < 140 and 'offscreen' not in (c.get('states') or []): out('      ', c['depth'], c['role'], repr(c['name'])[:50], b, c['cls'], (c.get('states') or [])[:4])
def shot(name):
    try: g = H.region(0, 0, 1280, 800); im = Image.frombytes('RGB', (g[0], g[1]), bytes(g[2]), 'raw', 'BGRX'); im.save(PICS / f'{name}.png')
    except BaseException as x: out('   no picture', type(x).__name__, str(x)[:200])
def carry(h, a, g, b, *k, **kk):
    al = kk.get('along'); n = [0]
    def along():
        n[0] += 1
        if n[0] == 4:
            shot(now_[0] + '-held'); out('   held over', b, 'along says', al and al())
            low(h, 560)
        return al and al()
    kk['along'] = along; out('   carry', a, '->', b); shot(now_[0] + '-before'); r = carry_(h, a, g, b, *k, **kk); shot(now_[0] + '-after'); return r
H.carry = carry
shutil.rmtree(f, True); (f / 'box').mkdir(parents=True); (f / 'zz').mkdir(); [(f / n).write_text(n) for n in (*(f'f{i:03}.txt' for i in range(300)), 'f777.txt.bak')]; quiet('open', str(f)); time.sleep(.6)
quiet('key', W, 'ctrl+1'); time.sleep(1.2); inside = lambda: sorted(x.name for d in ('box', 'zz') for x in (f / d).iterdir()); h = pc.window(W)['hwnd']
for i, (n, to, rest) in enumerate((('f002.txt', 'box', 0), ('f298.txt', 'zz', 0), ('f297.txt', 'zz', 0), ('f296.txt', 'zz', 12), ('f295.txt', 'zz', 12))):
    time.sleep(rest); now_[0] = f'{i}-{n[:4]}'; quiet('click', W, 'f199.txt' if to == 'box' else 'f101.txt'); t = time.time(); r = quiet('drag', W, n, to); s = time.time() - t; end = time.time() + 2.5
    while time.time() < end and n not in inside(): time.sleep(.05)
    out('ok ' if n in inside() else 'BAD', f'{n} to {to} {s:.2f} s', r[:170], inside()); shot(now_[0] + '-end'); quiet('key', W, 'escape')
