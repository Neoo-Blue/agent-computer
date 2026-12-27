# GNOME Text Editor's save window: when does GTK put a name of its own into the field?
import contextlib, io, os, pathlib, shutil, subprocess, sys, time
sys.path.insert(0, '/src'); os.environ['PC_ALONE'] = '1'
import pc, pc_save as V; H = pc.H; E = pc.E
out = lambda *a, **k: print(*a, file=sys.__stdout__, flush=True, **k); say = lambda *a: out(f'{time.time() % 1000:8.3f}   pc:', *a)
def quiet(*a):
    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        try: pc.main(list(a))
        except BaseException as x: print(type(x).__name__, str(x)[:300])
    return f.getvalue().replace('\n', ' / ')[:460]
def wrap(o, n, show):
    f = getattr(o, n)
    def g(*a, **k):
        say(n, 'begins', show(a))
        try: r = f(*a, **k)
        except BaseException as e: say(n, type(e).__name__, str(e)[:120]); raise
        say(n, '->', str(r)[:80]); return r
    setattr(o, n, g)
wrap(pc, 'typing', lambda a: a[1:]); wrap(pc, 'own_press', lambda a: (a[0], a[2].get('name'))); wrap(E, 'act', lambda a: a[1:]); wrap(H, 'press', lambda a: a[1:]); wrap(H, 'paste', lambda a: a[1:2]); wrap(V, 'went_in', lambda a: a)
o = pathlib.Path('/tmp/gnsave'); shutil.rmtree(o, True); (o / 'out').mkdir(parents=True); quiet('open', 'gnome-text-editor')
for i in range(8):
    f = o / 'out' / f'x{i}.txt'; quiet('key', 'gnome-text-editor', 'ctrl+n'); time.sleep(.5); quiet('type', 'gnome-text-editor', f'Good morning {i}'); out(f'##### {i}'); p = subprocess.Popen([sys.executable, '-u', '/src/gnpoll.py', '9'], stdout=sys.__stdout__, stderr=subprocess.DEVNULL); time.sleep(1.5); t = time.time(); r = quiet('save', 'gnome-text-editor', str(f)); out('ok ' if f.exists() else 'BAD', i, f'{time.time() - t:.2f} s', r[:400]); p.wait()
    if not f.exists(): [quiet('key', 'gnome-text-editor', 'escape') for _ in range(3)]
