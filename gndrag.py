# GNOME's Files in its list view: where a file may be taken and where it may be put down
import contextlib, io, os, pathlib, sys, time
sys.path.insert(0, '/src'); os.environ['PC_ALONE'] = '1'
import pc; H = pc.H; E = pc.E; S = H.S
out = lambda *a, **k: print(*a, file=sys.__stdout__, flush=True, **k)
def quiet(*a):
    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        try: pc.main(list(a))
        except BaseException as x: print(type(x).__name__, str(x)[:300])
    return f.getvalue().replace('\n', ' / ')[:360]
d = pathlib.Path('/tmp/gnfar') / 'far'; box = d / 'box'; box.mkdir(parents=True); [(d / f'f{i:03}.txt').write_text('x' * i) for i in range(60)]; quiet('open', str(d)); time.sleep(1.2); w = pc.window('far'); h = w['hwnd']
quiet('key', 'far', 'ctrl+1'); time.sleep(1.5)
b4 = lambda c: tuple(int(c['bounds'][k]) for k in ('x', 'y', 'width', 'height'))
stem = lambda s: str(s or '').partition(' ')[0].rstrip('.') if str(s or '').endswith(('File', 'Folder')) else str(s or '')
def lie(n): c = [c for c in E.tree(h, full=True) if stem(c.get('name')) in (n, n + '.txt') and c['role'] in ('row', 'cell', 'option')]; return c
def ask(e, *q):
    try: return S.ask([(*e, S.ACC, *q)])[0]
    except Exception as x: return type(x).__name__
def below(e, k=0):
    try: n = S.ask([S.get(e, S.ACC, 'ChildCount')])[0]; nm = S.ask([S.get(e, S.ACC, 'Name')])[0]; bx = S.box(e)
    except Exception as x: out('  ' * k, 'gone', x); return
    out('     ' + '  ' * k, 'role', ask(e, 'GetRole', '', ()), 'name', nm, 'box', bx, 'children', n)
    c = n[0] if isinstance(n, (list, tuple)) and n else n
    for i in range(min(int(c) if str(c).isdigit() else 0, 8)):
        g = ask(e, 'GetChildAtIndex', 'i', (i,))
        try: below(tuple(g[0]), k + 1)
        except Exception as x: out('     ' + '  ' * k, 'child', i, g, x)
out('window', w['bounds'], 'kit', S.kit(h))
for n in ('box', 'f002'):
    for c in lie(n): out('  ', c['role'], c.get('cls'), c['name'], b4(c), c.get('states'), c.get('available_actions'))
    if lie(n): below(lie(n)[0]['ref_id'].element)
pic = quiet('shot', 'far'); out(pic)
try: pathlib.Path('/tmp/pics/far.png').write_bytes(pathlib.Path(pic.split(' / ')[0].strip()).read_bytes())
except Exception as x: out('no picture', x)
carry_ = H.carry
def carry(h, a, g, b, *k, **kk): out('      carry', a, '->', b, k, kk); return carry_(h, a, g, b, *k, **kk)
H.carry = carry
def there(n, secs=1.5):
    end = time.time() + secs
    while time.time() < end:
        if (box / f'{n}.txt').exists() and not (d / f'{n}.txt').exists(): return True
        time.sleep(.03)
    return False
for n in ('f002', 'f000', 'f001'): t = time.time(); r = quiet('drag', 'far', f'{n}.txt', 'box'); s = time.time() - t; out('pc drag', n, 'arrived' if there(n) else 'NOT THERE', f'{s:.2f} s', r[:200])
def at(n):
    c = lie(n); c = next((x for x in c if x['role'] == 'row'), c[0]); return b4(c)
k = 3
def go(sx, gx):
    global k
    n = f'f{k:03}'; k += 1; time.sleep(.5); a, b = at(n), at('box'); p, q = (a[0] + sx, a[1] + a[3] // 2), (b[0] + gx, b[1] + b[3] // 2)
    try: carry_(h, p, h, q)
    except Exception as x: out('  ', type(x).__name__, x)
    ok = there(n); out(f'   taken {sx:4} put down {gx:4}', n, 'arrived' if ok else 'not there')
    if not ok: quiet('key', 'far', 'escape')
out('row of box', at('box'), 'row of f004', at('f004'))
for gx in (14, 26, 38, 50, 60, 70, 80, 95, 120, 200, 400): go(60, gx)
for sx in (14, 26, 38, 50, 70, 80, 95, 110, 130, 200, 400): go(sx, 50)
quiet('close', 'far')
