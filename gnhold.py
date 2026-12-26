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
    try: im = Image.frombytes('RGB', (1280, 800), bytes(H.region(0, 0, 1280, 800)), 'raw', 'BGRX'); im.save(PICS / f'{name}.png')
    except BaseException as x: out('   no picture', type(x).__name__, str(x)[:200])
def carry(h, a, g, b, *k, **kk):
    al = kk.get('along'); n = [0]; said = []
    out('   carry', a, '->', b); low(h, 600); [out('      over', c['depth'], c['role'], repr(c['name'])[:60], b4(c), c['cls']) for c in E.tree(h, full=True) if c['role'] in ('button', 'group', 'status', 'alert', 'dialog', 'statictext') and b4(c)[1] > 560 and c['depth'] < 4]
    for x in (380, 400, 425, 500, 560, 613, 700, 800): out('      at', x, b[1], (lambda q: q and (q['role'], q['name'], b4(q)))(E.at(x, b[1])))
    shot(now_[0] + '-before')
    def along():
        n[0] += 1; r = al and al(); said.append((round(time.time() - T[0], 2), r))
        if n[0] == 6: shot(now_[0] + '-held'); said.append((round(time.time() - T[0], 2), 'photo'))
        return r
    kk['along'] = along; T = [time.time()]; r = carry_(h, a, g, b, *k, **kk); out('   carried', round(time.time() - T[0], 2), said); shot(now_[0] + '-after'); return r
H.carry = carry; hits_ = []; HITS = E.hits
def hits(ref, x, y): v = HITS(ref, x, y); hits_.append((x, y, v)); (v is False) and out('   hits says no at', x, y, (lambda q: q and (q['role'], q['name'], b4(q), q['cls']))(E.at(x, y)), 'pointer', S.pointer()); return v
E.hits = hits
shutil.rmtree(f, True); (f / 'box').mkdir(parents=True); (f / 'zz').mkdir(); [(f / n).write_text(n) for n in (*(f'f{i:03}.txt' for i in range(300)), 'f777.txt.bak', 'Minutes of the meeting in March 2026.txt')]; quiet('open', str(f)); time.sleep(.6)
quiet('key', W, 'ctrl+1'); time.sleep(1.2); inside = lambda: sorted(x.name for d in ('box', 'zz') for x in (f / d).iterdir()); h = pc.window(W)['hwnd']
for i, (n, to) in enumerate((('f002.txt', 'box'), ('f003.txt', 'box'), ('f004.txt', 'box'), ('f005.txt', 'box'), ('f298.txt', 'zz'), ('f297.txt', 'zz'), ('f296.txt', 'zz'), ('f295.txt', 'zz'))):
    now_[0] = f'{i}-{n[:4]}'; quiet('click', W, 'f199.txt' if to == 'box' else 'f101.txt'); t = time.time(); r = quiet('drag', W, n, to); s = time.time() - t; end = time.time() + 2.5
    while time.time() < end and n not in inside(): time.sleep(.05)
    out('ok ' if n in inside() else 'BAD', f'{n} to {to} {s:.2f} s', r[:170], inside()); shot(now_[0] + '-end')
    if n not in inside(): quiet('key', W, 'escape')
