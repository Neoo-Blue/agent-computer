# where the time goes: the first press on a command behind a button of GNOME's kind, and saving. With the names of the functions
import contextlib, cProfile, io, os, pathlib, pstats, sys, time
sys.path.insert(0, '/src'); os.environ['PC_ALONE'] = '1'
import pc; H = pc.H
out = lambda *a: print(*a, file=sys.__stdout__, flush=True); d = pathlib.Path('/tmp/slow'); d.mkdir(exist_ok=True)
def quiet(*a, look=False):
    f = io.StringIO(); t = time.time(); p = cProfile.Profile() if look else None
    with contextlib.redirect_stdout(f):
        try: p.runcall(pc.main, list(a)) if p else pc.main(list(a))
        except BaseException as x: print(type(x).__name__, str(x)[:300])
    s = time.time() - t; out(f'== {" ".join(a)}: {s:.2f} s', f.getvalue().replace('\n', ' / ')[:200])
    if a[0] == 'save' and (g := pathlib.Path(a[2])).exists(): out(f'   written {t + s - g.stat().st_mtime:.2f} s before the end')
    if p:
        b = io.StringIO(); q = pstats.Stats(p, stream=b); q.sort_stats('cumulative').print_stats(r'pc\.py|pc_|rapidocr|onnx|sleep|poll|select|recv', 46); out('\n'.join(l[:150] for l in b.getvalue().splitlines()[6:]))
app = 'gnome-text-editor'
quiet('open', app); time.sleep(1.5); quiet('type', app, 'Good morning'); time.sleep(.5)
quiet('click', app, 'Save As...', look=True); time.sleep(1); quiet('key', app, 'escape'); time.sleep(1); quiet('click', app, 'Save As...'); time.sleep(1); quiet('key', app, 'escape'); time.sleep(1)
quiet('save', app, '/tmp/slow/one.txt', look=True); time.sleep(1); quiet('save', app, '/tmp/slow/two.txt', look=True); time.sleep(1); quiet('save', app, '/tmp/slow/three.txt')
