# what GNOME's Files names at the middle of a file, once its list has moved: the whole way up from there, and the way down from the file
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
    r = S.ask([(*e, S.ACC, 'GetRole', '', ()), S.get(e, S.ACC, 'Name'), S.lies(e), S.get(e, S.ACC, 'ChildCount'), (*e, S.ACC, 'GetIndexInParent', '', ())], 1); return f'{e[1][-8:]} role {r[0] and r[0][0]} {str(r[1] and r[1][0])[:18]!r} {r[2] and tuple(r[2][0])} kids {r[3] and r[3][0]} index {r[4] and r[4][0]}'
def up(e, n=14):
    out = []
    while e and len(out) < n: out.append(of(e)); e = S.parent(e)
    return out
def down(e, d=0): return [' ' * d + of(e)] + ([x for k in S.all_in(e) for x in down(k, d + 1)] if d < 7 else [])
d = pathlib.Path('/tmp/gnfar') / 'far'; (d / 'box').mkdir(parents=True); LONG = 'Minutes of the meeting in March 2026.txt'; [(d / n).write_text(n) for n in (*(f'f{i:03}.txt' for i in range(300)), LONG)]; quiet('open', str(d)); time.sleep(1.2); w = pc.window('far'); h = w['hwnd']; o = w['bounds']; print('window', o, 'shift', S.shift(h), 'kit', S.kit(h), 'tops', *(of(t) for t in S.tops(h)))
said = [0]; hits_ = E.hits; out = lambda *a, **k: print(*a, file=sys.__stdout__, flush=True, **k)
def hits(ref, x, y, *a):
    r = hits_(ref, x, y, *a)
    if r is False and said[0] < 1:
        said[0] += 1; e = ref.element; u = S.under(x, y); out('  FALSE at', (x, y), 'for', of(e), 'window there', u, 'ours', h, 'pid', S.pid(u) if u else None, S.pid(h)); out('  named, and up:', *up(S.at(x, y, h)), sep='\n      '); out('  the file, and up:', *up(e), sep='\n      '); out('  the file, and down:', *down(e), sep='\n      ')
    return r
E.hits = hits
for n in ('f250.txt', 'f007.txt', LONG, 'f120.txt', 'f299.txt', 'f004.txt', 'f061.txt', 'f200.txt'):
    said[0] = 0; t = time.time(); r = quiet('click', 'far', n); s = time.time() - t; time.sleep(.3); c = [x['name'] for x in E.tree(h, full=True) if x['role'] in ('cell', 'option', 'listitem') and 'selected' in x['states']]; print('ok ' if c == [n] else 'BAD', n, f'{s:.2f} s', c, '|', r[:140], flush=True)
quiet('close', 'far')
