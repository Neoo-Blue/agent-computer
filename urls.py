# does the Finder tell where a file of its list lies on the disk, in each of its views? And does its list notice that a file has left it
import contextlib, inspect, io, os, pathlib, shutil, subprocess, sys, time
os.environ['PC_ALONE'] = '1'
import pc; H = pc.H; E = pc.E; S = H.S; out = lambda *a: print(*a, file=sys.__stdout__, flush=True)
def quiet(*a):
    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        try: pc.main(list(a))
        except BaseException as x: print(type(x).__name__, str(x)[:200])
    return f.getvalue().replace('\n', ' / ')[:300]
D = pathlib.Path('/tmp/urls'); shutil.rmtree(D, True)
for i, view in enumerate(('cmd+1', 'cmd+2', 'cmd+3', 'cmd+4')):
    d = D / f'zzview{i} ä #1'; (d / 'inner box').mkdir(parents=True); [(d / f'{x}.txt').write_text(x) for x in ('alpha', 'beta', 'gamma', 'delta')]; quiet('open', str(d)); end = time.time() + 6
    while d.name not in quiet('see') and time.time() < end: pass
    quiet('key', d.name, view); time.sleep(1.2); w = next((v for v in pc.windows() if v['title'] == d.name), None)
    if not w: out(view, 'no window', [v['title'] for v in pc.windows()]); continue
    t0 = time.time(); got = E.find(w['hwnd'], 'alpha.txt'); out(f'== {view}: {len(got)} found in {time.time() - t0:.2f} s')
    for c in got[:3]:
        r = c.get('ref_id'); e = None
        out('  ', c['role'], c.get('name'), c.get('cls'), 'ref', type(r).__name__, str(r)[:40])
        try:
            e = E._find(r)[0]
        except Exception as x: out('   element:', repr(x)[:100])
        for up in range(3):
            if e is None: break
            t0 = time.time(); out('     ', up, S.get(e, 'AXRole'), 'URL', S.get(e, 'AXURL'), '| file name', S.get(e, 'AXFilename'), '| document', S.get(e, 'AXDocument'), f'{(time.time() - t0) * 1000:.0f} ms'); e = S.get(e, 'AXParent')
    quiet('close', d.name)
os._exit(0)
