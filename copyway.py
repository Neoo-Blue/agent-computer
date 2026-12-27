# what is said when a file is copied by dragging it: with alt held, and onto another disk
import contextlib, io, os, pathlib, shutil, subprocess, sys, time
os.environ['PC_ALONE'] = '1'
import pc; H = pc.H; out = lambda *a: print(*a, file=sys.__stdout__, flush=True)
def quiet(*a):
    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        try: pc.main(list(a))
        except BaseException as x: print(type(x).__name__, str(x)[:300])
    return f.getvalue().replace('\n', ' / ')[:300]
d = pathlib.Path('/tmp/copyway'); shutil.rmtree(d, True); (d / 'inner box').mkdir(parents=True); [(d / f'{x}.txt').write_text(x) for x in ('alpha', 'beta', 'gamma', 'delta', 'omega')]
run = lambda *a: subprocess.run(a, capture_output=True, text=True, timeout=60)
run('hdiutil', 'create', '-size', '20m', '-fs', 'HFS+', '-volname', 'Otherdisk', '/tmp/otherdisk.dmg'); r = run('hdiutil', 'attach', '/tmp/otherdisk.dmg'); v = pathlib.Path('/Volumes/Otherdisk'); out('disk', v.is_dir(), r.stderr[:200]); (v / 'far box').mkdir(exist_ok=True)
quiet('open', str(d)); time.sleep(1)
for what, a, there in (('alt', ('alpha.txt', 'inner box', 'alt'), d / 'inner box/alpha.txt'), ('moved', ('beta.txt', 'inner box'), d / 'inner box/beta.txt')):
    t = time.time(); r = quiet('drag', d.name, *a); out(f'{what}: here {(d / a[0]).exists()}, there {there.exists()}, {time.time() - t:.1f} s: {r}')
quiet('open', str(v)); time.sleep(1); out('windows', [w['title'] for w in pc.windows()][:6])
for a in (('gamma.txt', 'to', v.name, 'far box'), ('delta.txt', 'to', v.name)):
    t = time.time(); r = quiet('drag', d.name, *a); time.sleep(.5); q = v / ('far box' if len(a) > 3 else '') / a[0]; out(f'other disk {a[-1]}: here {(d / a[0]).exists()}, there {q.exists()}, {time.time() - t:.1f} s: {r}')
for view in ('cmd+2', 'cmd+3'):  # as a list, in columns
    quiet('key', d.name, view); time.sleep(1); name = {'cmd+2': 'omega.txt', 'cmd+3': 'gamma.txt'}[view]; r = quiet('drag', d.name, name, 'inner box'); time.sleep(.5); out(f'{view}: here {(d / name).exists()}, there {(d / "inner box" / name).exists()}: {r}')
os._exit(0)
