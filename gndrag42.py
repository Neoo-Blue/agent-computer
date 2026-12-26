# GNOME's Files, 303 files, in its list view: chosen far below, then the drag of the exam. Every step told when it went wrong
import contextlib, io, os, pathlib, shutil, sys, time
sys.path.insert(0, '/src'); os.environ['PC_ALONE'] = '1'
import pc; H = pc.H; E = pc.E; S = H.S
out = lambda *a, **k: print(*a, file=sys.__stdout__, flush=True, **k)
def quiet(*a):
    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        try: pc.main(list(a))
        except BaseException as x: print(type(x).__name__, str(x)[:300])
    return f.getvalue().replace('\n', ' / ')[:360]
b4 = lambda c: tuple(int(c['bounds'][k]) for k in ('x', 'y', 'width', 'height')); T0 = [0]; LOG = []
def told(*a): LOG.append((f'   {time.time() - T0[0]:5.2f}', *a))
def name(ref):
    try: m = E.now(ref); return m and (m['name'], b4(m), [s for s in m['states'] if s in ('selected', 'offscreen', 'focused')])
    except BaseException as x: return type(x).__name__
def wrap(o, n, show):
    f = getattr(o, n)
    def g(*a, **k):
        try: r = f(*a, **k)
        except BaseException as e: told(n, show(a, None), type(e).__name__, str(e)[:120]); raise
        told(n, show(a, r)); return r
    setattr(o, n, g)
wrap(E, 'act', lambda a, r: (name(a[0]), a[1:], r)); wrap(pc, 'place_of', lambda a, r: (a[1], r and r[1], r and r[2] and (r[2]['role'], r[2]['name'], b4(r[2]), name(r[2].get('ref_id')))))
wrap(pc, 'rolled', lambda a, r: r); wrap(pc, 'bring_in', lambda a, r: (a[1].get('name'), r))
f = pathlib.Path('/tmp/gnfar/pcbasicscrowd'); W = f.name; LONG = 'Minutes of the meeting in March 2026.txt'
def cells(h): return [(c['name'], b4(c)[1], *(q for q in c.get('states') or [] if q in ('selected', 'focused'))) for c in E.tree(h, full=True) if c['role'] == 'cell' and str(c['name']).endswith(('.txt', 'box')) and 'offscreen' not in c['states']]
send_ = H.send
def send(*ev, **k):
    r = send_(*ev, **k)
    if 'button' in str(ev): told('sent', str(ev)[:200], 'pointer', S.pointer(), 'under it', S.under(*S.pointer()))
    return r
H.send = send; carry_ = H.carry
def carry(h, a, g, b, *k, **kk):
    told('carry', a, '->', b, k, 'cells', cells(h)[:5]); r = carry_(h, a, g, b, *k, **kk); told('carried', r, 'cells', cells(h)[:5]); return r
H.carry = carry; good = all_ = 0
for i in range(3):
    shutil.rmtree(f, True); (f / 'box').mkdir(parents=True); (f / 'zz').mkdir(); [(f / n).write_text(n) for n in (*(f'f{i:03}.txt' for i in range(300)), 'f777.txt.bak', LONG)]; quiet('open', str(f)); time.sleep(.6)
    if not i: quiet('key', W, 'ctrl+1'); time.sleep(1.2)
    out('##### window', i); inside = lambda: sorted(x.name for d in ('box', 'zz') for x in (f / d).iterdir()); h = pc.window(W)['hwnd']; out('cells', cells(h)[:4])
    for n, to in (('f002.txt', 'box'), ('f003.txt', 'box'), ('f004.txt', 'box'), ('f005.txt', 'box'), ('f298.txt', 'zz'), ('f297.txt', 'zz'), ('f296.txt', 'zz'), ('f295.txt', 'zz')):
        a = quiet('click', W, 'f199.txt' if to == 'box' else 'f101.txt'); T0[0] = t = time.time(); LOG.clear(); r = quiet('drag', W, n, to); s = time.time() - t; end = time.time() + 2.5
        while time.time() < end and n not in inside(): time.sleep(.05)
        ok = n in inside() and not (f / n).exists(); all_ += 1; good += ok; out('ok ' if ok else 'BAD', f'{n} to {to} {s:.2f} s', r[:170], '' if ok else inside())
        if not ok: [out(*l) for l in LOG]; out('   now', cells(h)[:8], 'where', S.pointer()); out('   shot', quiet('shot', W)); quiet('key', W, 'escape')
    quiet('close', W); time.sleep(.5)
out(f'{good} of {all_}')
