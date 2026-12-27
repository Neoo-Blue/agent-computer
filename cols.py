# what the Finder tells of its files when it shows them in columns
import contextlib, io, os, pathlib, shutil, sys, time
os.environ['PC_ALONE'] = '1'
import pc; H = pc.H; E = pc.E; S = H.S; out = lambda *a: print(*a, file=sys.__stdout__, flush=True)
def quiet(*a, most=900):
    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        try: pc.main(list(a))
        except BaseException as x: print(type(x).__name__, str(x)[:300])
    return f.getvalue().replace('\n', ' / ')[:most]
d = pathlib.Path('/tmp/colway'); shutil.rmtree(d, True); (d / 'inner box').mkdir(parents=True); [(d / f'{x}.txt').write_text(x) for x in ('alpha', 'beta', 'gamma', 'delta')]
quiet('open', str(d)); time.sleep(1); quiet('key', d.name, 'cmd+3'); time.sleep(1.5); w = next(v for v in pc.windows() if v['title'] == d.name)
def deep(e, n=0, most=9):
    role = S.get(e, 'AXRole'); v = S.get(e, 'AXValue')
    if role in ('AXTextField', 'AXList', 'AXBrowser', 'AXScrollArea', 'AXGroup', 'AXImage', 'AXStaticText', 'AXSplitter'):
        up = []; u = e
        for _ in range(5):
            u = u and S.get(u, 'AXParent'); u and up.append(f"{S.get(u, 'AXRole')}/{S.get(u, 'AXSubrole')}")
        out('  ' * n, role, S.get(e, 'AXSubrole'), repr(str(v)[:40]) if v is not None else '', '| title', S.get(e, 'AXTitle'), '| said', S.get(e, 'AXDescription'), '| url', S.file_of(e), '| can', S.can_put(e, 'AXValue'), '| selected', S.get(e, 'AXSelected'), '| may be', S.can_put(e, 'AXSelected'), '| at', S.box(e), '| up', ' < '.join(up) if role in ('AXTextField', 'AXList') else '')
    if n < most and role not in ('AXOutline', 'AXToolbar', 'AXMenuBar', 'AXTextField'): [deep(k, n + 1, most) for k in (S.get(e, 'AXChildren') or [])[:60]]
top = S.get(E._find(E.tree(w['hwnd'])[0]['ref_id'])[0], 'AXRole'); out('begins with', top); e = E._find(E.tree(w['hwnd'])[0]['ref_id'])[0]
while S.get(e, 'AXRole') != 'AXWindow': e = S.get(e, 'AXParent')
deep(e)
out('see:', quiet('see', d.name, most=2500))
for a in (('click', d.name, 'alpha.txt'), ('see', d.name), ('key', d.name, 'cmd+c'), ('clip',), ('click', d.name, 'inner box'), ('see', d.name), ('drag', d.name, 'beta.txt', 'inner box'), ('double', d.name, 'gamma.txt')): out(' '.join(a), '->', quiet(*a, most=1500)); time.sleep(.5)
out('beta there', (d / 'inner box/beta.txt').exists(), 'windows', [v['title'] for v in pc.windows()][:8])
S.kit and out('selected now', [S.get(x, 'AXValue') for x in []])
import subprocess; subprocess.run(['screencapture', '-x', '/tmp/cols.png'])
os._exit(0)
