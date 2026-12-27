# where does the Finder say that a file of its list lies, in each of its views
import contextlib, io, os, pathlib, shutil, sys, time
os.environ['PC_ALONE'] = '1'
import pc; H = pc.H; E = pc.E; S = H.S; C = S.C; CF = S.CF; out = lambda *a: print(*a, file=sys.__stdout__, flush=True)
def quiet(*a):
    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        try: pc.main(list(a))
        except BaseException as x: print(type(x).__name__, str(x)[:200])
    return f.getvalue().replace('\n', ' / ')[:700]
for n, t, a in (('CFURLCreateWithString', C.c_void_p, (C.c_void_p,) * 3), ('CFURLCreateFilePathURL', C.c_void_p, (C.c_void_p,) * 3), ('CFURLCopyFileSystemPath', C.c_void_p, (C.c_void_p, C.c_long))): f = getattr(CF, n); f.restype, f.argtypes = t, a
def path(u):
    if not u: return None
    a = CF.CFURLCreateWithString(None, S.cs(u), None); b = a and CF.CFURLCreateFilePathURL(None, a, None); p = b and CF.CFURLCopyFileSystemPath(b, 0); r = p and S.string(p); [CF.CFRelease(x) for x in (a, b, p) if x]; return r
def below(e, deep=0, most=4):
    u = S.get(e, 'AXURL'); out('       ' + '  ' * deep, S.get(e, 'AXRole'), '| value', str(S.get(e, 'AXValue'))[:40], '| title', S.get(e, 'AXTitle'), '| said', S.get(e, 'AXDescription'), '| url', u, '->', path(u), '| file name', S.get(e, 'AXFilename'))
    if deep < most: [below(k, deep + 1, most) for k in (S.get(e, 'AXChildren') or [])[:3]]
D = pathlib.Path('/tmp/urls'); shutil.rmtree(D, True)
for i, view in enumerate(('cmd+1', 'cmd+2', 'cmd+3', 'cmd+4')):
    d = D / f'zzview{i} ä #1'; (d / 'inner box').mkdir(parents=True); [(d / f'{x}.txt').write_text(x) for x in ('alpha', 'beta', 'gamma', 'delta')]; quiet('open', str(d)); end = time.time() + 6
    while d.name not in quiet('see') and time.time() < end: pass
    quiet('key', d.name, view); time.sleep(1.2); w = next((v for v in pc.windows() if v['title'] == d.name), None)
    if not w: out(view, 'no window', [v['title'] for v in pc.windows()]); continue
    out(f'== {view}:', quiet('see', d.name))
    for name in ('alpha.txt', 'inner box'):
        t0 = time.time(); got = E.find(w['hwnd'], name); out(f'   {name}: {len(got)} found in {time.time() - t0:.2f} s')
        for c in got[:2]:
            try: below(E._find(c['ref_id'])[0])
            except Exception as x: out('      ', repr(x)[:200])
    if not got:
        for c in E.tree(w['hwnd'])[:60]: out('      ', c['role'], c.get('name'), '=', str(c.get('value'))[:40], c.get('cls'))
    if view == 'cmd+1':
        c = E.find(w['hwnd'], 'beta.txt')[0]; e = E._find(c['ref_id'])[0]; u = S.get(e, 'AXURL'); was = path(u); os.rename(d / 'beta.txt', d / 'inner box' / 'beta.txt'); t0 = time.time(); now = path(u); out('   moved by hand: was', was, 'now', now, f'{(time.time() - t0) * 1000:.1f} ms'); os.unlink(d / 'inner box' / 'beta.txt'); out('   removed:', path(u))
    quiet('close', d.name)
os._exit(0)
