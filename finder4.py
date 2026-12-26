# back up in a folder of 300 in the Finder: what is told of a file that was in sight before, what ScrollTo does to it, and where the click goes
import os, pathlib, shutil, subprocess, sys, time
os.environ['PC_ALONE'] = '1'
import pc; H = pc.H; E = pc.E; S = H.S; T0 = time.time(); PICS = pathlib.Path(os.environ.get('PC_PICS', '/tmp/pics')); PICS.mkdir(exist_ok=True)
def snap(n): subprocess.run(['screencapture', '-x', str(PICS / n)], capture_output=True, timeout=30)
d = pathlib.Path('/tmp/md/backfolder'); shutil.rmtree(d, ignore_errors=True); (d / 'box').mkdir(parents=True); [(d / f'f{i:03}.txt').write_text(str(i)) for i in range(300)]; pc.main(['open', str(d)]); time.sleep(1)
w = pc.window('backfolder'); h = w['hwnd']; o = w['bounds']; print('window', o)
def look_():
    t0 = time.time(); t = E.tree(h, full=True); own = [n for n in t if (n['name'] or '').startswith('f') and n['role'] == 'option']; bars = [n for n in t if n['role'] == 'scrollbar']
    seen = [n['name'] for n in own if o['y'] + 50 <= n['bounds']['y'] < o['y'] + o['height']]; f7 = [(n['bounds']['x'], n['bounds']['y'], n['states']) for n in own if n['name'] == 'f007.txt']
    return f'{time.time() - t0:.2f} s, {len(own)} told, in sight {seen[:1]}..{seen[-1:]} ({len(seen)}), f007 {f7}, chosen {[n["name"] for n in own if "selected" in n["states"]]}, bars {[b["value"] for b in bars]}'
def loud(name, f, cut=150):
    def g(*a, **k):
        t0 = time.time()
        try: r = f(*a, **k)
        except BaseException as x: print(f'      {t0 - T0:6.2f} {name}{str(a)[:cut]} {time.time() - t0:.2f} s !! {type(x).__name__} {str(x)[:120]}', flush=True); raise
        print(f'      {t0 - T0:6.2f} {name}{str(a)[:cut]} {time.time() - t0:.2f} s -> {str(r)[:170]}', flush=True); return r
    return g
def go(*a):
    print('==', *a); t0 = time.time()
    try: pc.main(list(a))
    except BaseException as x_: print(type(x_).__name__, str(x_)[:300])
    print(f'   {time.time() - t0:.2f} s', look_(), flush=True)
def clip(): pc.main(['key', 'backfolder', 'cmd+c']); time.sleep(.3); pc.main(['clip'])
print('at first', look_()); go('click', 'backfolder', 'f250.txt')
try: clip()
except BaseException as x_: print(type(x_).__name__, str(x_)[:200])
n = next((n for n in E.tree(h, full=True) if n['name'] == 'f007.txt'), None); print('f007 as it is told now:', n)
if n and '--show' in sys.argv:
    e = n['ref_id'].element
    for k in range(3):
        try: print('ScrollTo:', E.act(n['ref_id'], 'show'))
        except Exception as x_: print('ScrollTo refused', x_)
        for q in range(4): time.sleep(.15); print('   ', look_())
    print('the parent', S.actions(S.parent(e)), S.box(S.parent(e))); 
    try: print('ScrollTo of the group around it', S.act(S.parent(e), 'show', None))
    except Exception as x_: print('refused', x_)
    time.sleep(.3); print('   ', look_()); go('click', 'backfolder', 'f250.txt')
E.act = loud('act', E.act); E.where = loud('where', E.where); H.click = loud('H.click', H.click); H.carry = loud('H.carry', H.carry); H.wheel = loud('wheel', H.wheel); pc.slid = loud('slid', pc.slid); pc.rolled = loud('rolled', pc.rolled); pc.further = loud('further', pc.further); pc.exact = loud('exact', pc.exact); pc.whole = loud('whole', pc.whole)
go('click', 'backfolder', 'f007.txt'); snap('f007.png')
try: clip()
except BaseException as x_: print(type(x_).__name__, str(x_)[:200])
go('drag', 'backfolder', 'f007.txt', 'box'); snap('f007-dragged.png'); time.sleep(1); print('in the box', sorted(x.name for x in (d / 'box').iterdir()))
go('click', 'backfolder', 'f250.txt'); go('drag', 'backfolder', 'f009.txt', 'box'); time.sleep(1); print('in the box', sorted(x.name for x in (d / 'box').iterdir()))
