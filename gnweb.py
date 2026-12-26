# a browser asks for a file, or saves one: on a GNOME of today the window for that belongs to the desktop (the portal). What the guide says, step by step
import contextlib, io, os, pathlib, shutil, subprocess, sys, time
sys.path.insert(0, '/src'); os.environ['PC_ALONE'] = '1'
import pc, pc_save as V; H = pc.H; E = pc.E; S = H.S
out = lambda *a, **k: print(*a, file=sys.__stdout__, flush=True, **k)
def quiet(*a, cut=700):
    f = io.StringIO(); t = time.time()
    with contextlib.redirect_stdout(f):
        try: pc.main(list(a))
        except BaseException as x: print(type(x).__name__, str(x)[:600])
    return f'{time.time() - t:.2f} s ' + f.getvalue().replace('\n', ' / ')[:cut]
def wins(): return [(w['id'], w['app_name'], w['title'], w['cls'], w['pid'], [S.win(o).title if S.win(o) else o for o in [getattr(S.win(w['hwnd']), 'owner', 0)] if o], tuple(w['bounds'].values())) for w in pc.windows()]
def shot(n): r = quiet('shot'); f = r.split(' s ')[1].split(' / ')[0]; os.path.exists(f) and shutil.copy(f, f'/tmp/pics/{n}.png')
def tree(w, n=45): [out('     ', c['depth'], c['role'], repr(c.get('name'))[:60], repr(c.get('value'))[:60], c.get('states'), tuple(c['bounds'].values()), c['cls']) for c in E.tree(w['hwnd'], full=True)[:n]]
O = pathlib.Path('/tmp/web'); shutil.rmtree(O, True); (O / 'in').mkdir(parents=True); (O / 'out').mkdir()
for n in ('cat.txt', 'dog.txt', 'cat and dog.txt'): (O / 'in' / n).write_text(n)
(O / 'page.html').write_text('''<!doctype html><title>Send us a file</title><h1>Send us a file</h1><p><label>Your file <input type=file id=f onchange="document.getElementById('s').textContent = 'Taken: ' + [...this.files].map(x => x.name).join(', ')"></label><p id=s>Taken: nothing<p>The end of the page''')
for app in sys.argv[1:] or ['google-chrome', 'firefox']:
    name = 'chrome' if 'chrome' in app else app
    out('#####', name, quiet('open', name, str(O / 'page.html'))[:400]); time.sleep(2); [out('  ', *w) for w in wins()]; shot(name + '-1'); out('see', quiet('see', name, cut=1500))
    b = 'Choose File' if name == 'chrome' else 'Browse...'
    for k, n in enumerate(('cat.txt', 'cat and dog.txt')):
        out('--- choose', n); had = {w['id'] for w in pc.windows()}; out('click', quiet('click', name, b)); time.sleep(1.2); [out('  ', *w) for w in wins()]; new = [w for w in pc.windows() if w['id'] not in had]; shot(f'{name}-{k}-asked')
        if not k: [tree(w) for w in new[:1]]
        out('   belongs to it:', [w['title'] for w in pc.matching(name, pc.windows())]); out('type', quiet('type', name, str(O / 'in' / n))); shot(f'{name}-{k}-typed'); out('return', quiet('key', name, 'return')); time.sleep(.6); [out('  ', *w) for w in wins()]; shot(f'{name}-{k}-end')
        r = quiet('see', name, 'Taken', cut=900); ok = f'Taken: {n}' in r; out('ok ' if ok else 'BAD', name, 'chooses', n, r[:300])
        for _ in range(3):
            if len(pc.windows()) > len(had): quiet('key', name, 'escape'); time.sleep(.5)
    for n in ('page one.html', 'two.html', 'two.html'):
        f = O / 'out' / n; was = f.exists(); was and f.write_text('old'); r = quiet('save', name, str(f), *(['over'] if was else [])); end = time.time() + 3
        while time.time() < end and not (f.exists() and 'Send us' in f.read_text()): time.sleep(.1)
        ok = f.exists() and 'Send us' in f.read_text(); out('ok ' if ok else 'BAD', name, 'saves', n, r); ok or shot(f'{name}-save-{n[:3]}')
        if not ok: [out('  ', *w) for w in wins()]; [quiet('key', name, 'escape') for _ in range(2)]
    out('close', quiet('close', name)); time.sleep(1)
