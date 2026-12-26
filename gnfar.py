# what GNOME's Files names at the middle of a file, once its list has moved
import contextlib, io, os, pathlib, random, sys, time
sys.path.insert(0, '/src'); os.environ['PC_ALONE'] = '1'
import pc; H = pc.H; E = pc.E; S = H.S
def quiet(*a):
    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        try: pc.main(list(a))
        except BaseException as x: print(type(x).__name__, str(x)[:200])
    return f.getvalue().replace('\n', ' / ')[:260]
def of(e):
    if not e: return None
    r = S.ask([(*e, S.ACC, 'GetRole', '', ()), S.get(e, S.ACC, 'Name'), S.lies(e), S.get(e, S.ACC, 'Parent')], 1); return f'{e[1][-12:]} role {r[0] and r[0][0]} {str(r[1] and r[1][0])[:16]!r} raw {r[2] and tuple(r[2][0])} box {S.box(e)} parent asked {str(r[3] and r[3][0][1])[-8:]} remembered {str(S.parent(e) and S.parent(e)[1])[-8:]}'
def chain(e, n=4):
    out = []
    while e and len(out) < n: out.append(of(e)); e = S.parent(e)
    return out
d = pathlib.Path('/tmp/gnfar') / 'far'; (d / 'box').mkdir(parents=True); [(d / n).write_text(n) for n in (f'f{i:03}.txt' for i in range(300))]; quiet('open', str(d)); time.sleep(1.2); w = pc.window('far'); h = w['hwnd']; o = w['bounds']; print('window', o, 'shift', S.shift(h), 'kit', S.kit(h))
bar = max((c for c in E.tree(h, full=True) if c['role'] == 'scrollbar' and c.get('ref_id')), key=lambda c: c['bounds']['height']); most = float(bar.get('most') or 0); random.seed(5); bad = 0
for k in range(14):
    v = random.choice((0, .06, .12, .19, .25, .4, .5, .75, .9, .95)) * most; E.act(bar['ref_id'], 'set', repr(float(round(v))))
    for wait in (.1, .4, 1.0):
        time.sleep(wait); files = [c for c in E.tree(h, full=True) if str(c.get('name')).startswith('f') and c.get('ref_id') and 'offscreen' not in c['states'] and c['role'] in (*pc.ROWS, 'cell') and c['bounds']['y'] > o['y'] + 60 and c['bounds']['y'] + c['bounds']['height'] < o['y'] + o['height'] - 10]
        said = [(c, E.hits(c['ref_id'], int(c['bounds']['x'] + c['bounds']['width'] / 2), int(c['bounds']['y'] + c['bounds']['height'] / 2))) for c in files]; wrong = [c for c, r in said if r is False]
        print(f'at {v:.0f} after {wait} s: {len(files)} files, hits', *(f'{x}:{sum(r is x for _, r in said)}' for x in (True, None, False)), flush=True)
        if wrong and bad < 5:
            bad += 1; c = wrong[0]; b = c['bounds']; x, y = int(b['x'] + b['width'] / 2), int(b['y'] + b['height'] / 2); print('   file', c['name'], b, 'point', (x, y), of(c['ref_id'].element)); print('   named', *chain(S.at(x, y, h)), sep='\n      ')
quiet('close', 'far')
