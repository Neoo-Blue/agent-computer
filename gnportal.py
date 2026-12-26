# the window for saving belongs to the desktop here (the portal): what does pc see of it, and does pc save get through it?
import contextlib, io, os, pathlib, shutil, subprocess, sys, time
sys.path.insert(0, '/src'); os.environ['PC_ALONE'] = '1'
import pc, pc_save as V; H = pc.H; E = pc.E; S = H.S
out = lambda *a, **k: print(*a, file=sys.__stdout__, flush=True, **k)
def quiet(*a):
    f = io.StringIO(); t = time.time()
    with contextlib.redirect_stdout(f):
        try: pc.main(list(a))
        except BaseException as x: print(type(x).__name__, str(x)[:600])
    return f'{time.time() - t:.2f} s ' + f.getvalue().replace('\n', ' / ')[:900]
def wins(): return [(w['id'], w['app_name'], w['title'], w['cls'], w['pid'], [S.win(o).title if S.win(o) else o for o in [getattr(S.win(w['hwnd']), 'owner', 0)] if o], tuple(w['bounds'].values())) for w in pc.windows()]
def shot(n): r = quiet('shot'); f = r.split(' s ')[1].split(' / ')[0]; os.path.exists(f) and shutil.copy(f, f'/tmp/pics/{n}.png')
def tree(w, n=70): [out('     ', c['role'], repr(c.get('name')), repr(c.get('value'))[:80], c.get('states'), tuple(c['bounds'].values()), c['cls'], c['available_actions']) for c in E.tree(w['hwnd'], full=True)[:n]]
O = pathlib.Path('/tmp/portal'); shutil.rmtree(O, True); (O / 'out').mkdir(parents=True); [(O / 'out' / f'old{i}.txt').write_text('x') for i in range(3)]
out(subprocess.run("ps -ef | grep -v grep | grep -i portal; busctl --user list 2>/dev/null | grep -i portal; gdbus call --session --dest org.freedesktop.portal.Desktop --object-path /org/freedesktop/portal/desktop --method org.freedesktop.DBus.Properties.Get org.freedesktop.portal.FileChooser version; ps -ef | grep -v grep | grep -iE 'portal|nautilus'", shell=True, capture_output=True, text=True).stdout)
APPS = sys.argv[1:] or ['gnome-text-editor']
for app in APPS:
    out('#####', app, quiet('open', app)[:300]); out('type', quiet('type', app, 'Good morning')[:200]); had = {w['id'] for w in pc.windows()}
    out('save as', quiet('click', app, 'Save As...')[:500]); time.sleep(2.5); [out('  ', *w) for w in wins()]; shot(app + '-1'); new = [w for w in pc.windows() if w['id'] not in had]
    out('   belongs to it:', [w['title'] for w in pc.matching(app, pc.windows())])
    for w in new[:1]: tree(w); out('   asks:', V.asks(w['title'], pc.controls(w), False))
    out('escape', quiet('key', app, 'escape')); time.sleep(1); [out('  ', *w) for w in wins()]
    for n in ('one.txt', 'two.txt', 'old1.txt'):
        f = O / 'out' / n; was = f.exists(); r = quiet('save', app, str(f), *(['over'] if was else [])); ok = f.exists() and f.read_text().strip() == 'Good morning'; out('ok ' if ok else 'BAD', app, n, r); ok or shot(f'{app}-{n}')
        if not ok: [out('  ', *w) for w in wins()]; [quiet('key', app, 'escape') for _ in range(2)]
    shot(app + '-2')
