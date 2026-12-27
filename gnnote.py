# what lies over the lowest folder while Files shows its note about the last move, point by point
import contextlib, io, os, pathlib, shutil, sys, time
sys.path.insert(0, '/src'); os.environ['PC_ALONE'] = '1'
import pc; H = pc.H; E = pc.E; S = H.S
out = lambda *a, **k: print(*a, file=sys.__stdout__, flush=True, **k)
def quiet(*a):
    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        try: pc.main(list(a))
        except BaseException as x: print(type(x).__name__, str(x)[:300])
    return f.getvalue().replace('\n', ' / ')[:300]
f = pathlib.Path('/tmp/gnfar/pcbasicscrowd'); W = f.name; shutil.rmtree(f, True); (f / 'box').mkdir(parents=True); (f / 'zz').mkdir(); [(f / n).write_text(n) for n in (f'f{i:03}.txt' for i in range(300))]; quiet('open', str(f)); time.sleep(.6)
quiet('key', W, 'ctrl+1'); time.sleep(1.2); h = pc.window(W)['hwnd']; short = lambda e: e and (S.ask([(*e, S.ACC, 'GetRole', '', ()), S.get(e, S.ACC, 'Name')]), S.box(e, S.shift(h)))
for n in ('f299.txt', 'f298.txt'):
    out('#####', n, quiet('drag', W, n, 'zz')); time.sleep(.5); w = pc.window(W); z = [c for c in E.tree(h, full=True) if str(c['name']).startswith('zz') and c['role'] in ('row', 'cell') and c.get('ref_id')]; out([(c['role'], c['name'], tuple(c['bounds'].values())) for c in z])
    c = z[-1]; e = c['ref_id'].element; b = c['bounds']; y = int(b['y'] + b['height'] / 2); up = [e]; [up.append(S.parent(up[-1])) for _ in range(14) if up[-1]]; out('above it', [short(k) for k in up if k][:14])
    for x in range(int(b['x']) + 3, int(b['x'] + b['width']), 24):
        t = time.time(); r = E.hits(c['ref_id'], x, y, 0); ms = round((time.time() - t) * 1000); k = S.at(x, y, h, True); out('  ', x, y, r, ms, 'ms', short(k), 'ghost' if k and S.ghost(k) else '', 'plain', short(S.at(x, y, h)))
    t = time.time(); r = pc.in_reach(w, c, (int(b['x'] + 74), y), True); out('  in_reach', r, round((time.time() - t) * 1000), 'ms')
