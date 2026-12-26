# a folder with more files than the window shows, and the drag that is refused
import contextlib, io, os, pathlib, shutil, subprocess, sys, time
os.environ['PC_ALONE'] = '1'
import pc; H = pc.H; E = pc.E; S = H.S; T0 = time.time(); PICS = pathlib.Path(os.environ.get('PC_PICS', '/tmp/pics')); PICS.mkdir(exist_ok=True)
def snap(n): subprocess.run(['screencapture', '-x', str(PICS / n)], capture_output=True, timeout=30)
def run(*w, show=300):
    t = time.time(); b = io.StringIO()
    try:
        with contextlib.redirect_stdout(b): pc.main(list(w)); r = 'ok'
    except BaseException as e: r = f'{type(e).__name__} {str(e)}'
    print(f'{time.time() - T0:6.1f}  {" ".join(w)[:70]}: {time.time() - t:.2f} s {r[:show]} | {" / ".join(b.getvalue().split(chr(10)))[:show]}', flush=True); return r == 'ok'
d = pathlib.Path('/tmp/md/manyfolder'); shutil.rmtree(d, ignore_errors=True); (d / 'box').mkdir(parents=True); [(d / f'f{i:02}.txt').write_text(str(i)) for i in range(60)]; run('open', str(d)); time.sleep(1); snap('many.png')
w = pc.window('manyfolder'); h = w['hwnd']; print('window', w['bounds'], 'front', H.is_front(h))
def show(t):
    for n in t:
        b = n['bounds']
        if b['height'] > 80 or n['role'] in ('scrollbar',): print('   ', n['depth'], n['role'], repr(n['name']), n.get('aid'), tuple(b.values()), n['available_actions'], n['states'], n.get('value'))
t0 = time.time(); t = E.tree(h); print(f'tree {time.time() - t0:.2f} s, {len(t)} nodes, cut {t.cut!r}, long {len(E.LONG.get(h, ()))}'); show(t); own = [n for n in t if (n['name'] or '').startswith(('f', 'box'))]; print('files told:', len(own), [(n['name'], n['role'], n['bounds']['x'], n['bounds']['y'], n['states']) for n in own][:3], [(n['name'], n['bounds']['x'], n['bounds']['y'], n['states']) for n in own][-10:])
print('actions of the last', own[-1]['available_actions'], 'up', [(t[own[-1]['up']]['role'], t[own[-1]['up']]['available_actions'])] if own[-1]['up'] is not None else None)
for e in S.all_in(own[0]['ref_id'].element)[:0]: pass
o = w['bounds']; x, y = int(o['x'] + o['width'] * .6), int(o['y'] + o['height'] * .6)
for k in range(5):
    t0 = time.time(); H.wheel(h, x, y, -5); a = time.time() - t0; time.sleep(.15); t0 = time.time(); q = [n for n in E.tree(h) if (n['name'] or '').startswith('f')]; print(f'wheel {a:.2f} s, tree {time.time() - t0:.2f} s:', len(q), q[0]['name'], q[-1]['name'], q[0]['bounds'], q[-1]['bounds'])
snap('many-down.png'); H.wheel(h, x, y, 40); time.sleep(.5)
run('click', 'manyfolder', 'f55.txt'); run('see', 'manyfolder', 'f55'); run('drag', 'manyfolder', 'f55.txt', 'box', 'ctrl'); print('f55 copied:', (d / 'box/f55.txt').exists(), 'still there:', (d / 'f55.txt').exists())
run('close', 'manyfolder'); d = pathlib.Path('/tmp/md/dragfolder'); shutil.rmtree(d, ignore_errors=True); (d / 'box').mkdir(parents=True); [(d / f'f{i:02}.txt').write_text(str(i)) for i in range(20)]; run('open', str(d)); time.sleep(1); real = H.hangs_on; carry = H.carry
def hangs(f, g):
    r = real(f, g)
    if not r: snap('covered.png'); print('   covered: pointer', S.pointer(), 'what lies there:', [(s.kind, s.title, s.box, s.app, s.pid) for s in S.stack()][:8], flush=True)
    return r
def told(h, a, g, b, *m, **k): v = S.win(h); print('   from', a, 'to', b, 'window', v.box, flush=True); return carry(h, a, g, b, *m, **k)
H.hangs_on, H.carry = hangs, told
for i in range(20):
    if i > 14: snap(f'before-{i}.png')
    ok = run('drag', 'dragfolder', f'f{i:02}.txt', 'box', 'ctrl', show=160); time.sleep(.3)
    if not (d / f'box/f{i:02}.txt').exists(): snap(f'after-{i}.png'); print('   not copied', i, 'window now', pc.window('dragfolder')['bounds'])
