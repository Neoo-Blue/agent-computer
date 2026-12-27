# GNOME's Files, 303 files, in its list view: several moves in a row into one folder, nothing between them. Every step told when one went wrong, and of one that went right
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
b4 = lambda c: tuple(int(c['bounds'][k]) for k in ('x', 'y', 'width', 'height')); T0 = [0]; LOG = []; DEEP = [0]
def told(*a): LOG.append((f'   {time.time() - T0[0]:5.2f}', '  ' * DEEP[0], *a))
def name(ref):
    try: m = E.now(ref); return m and (m['name'], b4(m), [s for s in m['states'] if s in ('selected', 'offscreen', 'focused')])
    except BaseException as x: return type(x).__name__
def wrap(o, n, show):
    f = getattr(o, n)
    def g(*a, **k):
        t = time.time(); DEEP[0] += 1
        try: r = f(*a, **k)
        except BaseException as e: DEEP[0] -= 1; told(n, show(a, None), type(e).__name__, str(e)[:120]); raise
        DEEP[0] -= 1; told(n, show(a, r), f'{time.time() - t:.2f} s'); return r
    setattr(o, n, g)
wrap(E, 'act', lambda a, r: (name(a[0]), a[1:], r)); wrap(pc, 'place_of', lambda a, r: (a[1], r and r[1], r and r[2] and (r[2]['role'], r[2]['name'], b4(r[2]), name(r[2].get('ref_id'))))); wrap(pc, 'locate', lambda a, r: a[1]); wrap(pc, 'has_left', lambda a, r: r); wrap(pc, 'nap', lambda a, r: a)
wrap(pc, 'rolled', lambda a, r: r); wrap(pc, 'bring_in', lambda a, r: (a[1].get('name'), r)); wrap(pc, 'in_reach', lambda a, r: (a[1].get('name'), a[2], r, a[3:]))
raw = lambda x, y: (lambda k: k and (S.ask([(*k, S.ACC, 'GetRole', '', ()), S.get(k, S.ACC, 'Name')]), S.box(k, S.shift(S.under(x, y)))))(S.at(x, y, S.under(x, y), True))
f = pathlib.Path('/tmp/gnfar/pcbasicscrowd'); W = f.name; LONG = 'Minutes of the meeting in March 2026.txt'; send_ = H.send
def send(*ev, **k):
    r = send_(*ev, **k)
    if 'button' in str(ev): told('sent', str(ev)[:200], 'pointer', S.pointer(), 'under it', S.under(*S.pointer()), raw(*S.pointer()))
    return r
H.send = send; carry_ = H.carry
def carry(h, a, g, b, *k, **kk):
    told('carry', a, '->', b); r = carry_(h, a, g, b, *k, **kk); told('carried', r); return r
H.carry = carry; good = all_ = 0; ICONS = 'icons' in sys.argv; way = ['zz', 'box']
for i in range(3):
    shutil.rmtree(f, True); (f / 'box').mkdir(parents=True); (f / 'zz').mkdir(); [(f / n).write_text(n) for n in (*(f'f{i:03}.txt' for i in range(300)), 'f777.txt.bak', LONG)]; quiet('open', str(f)); time.sleep(.6)
    if not i: quiet('key', W, 'ctrl+2' if ICONS else 'ctrl+1'); time.sleep(1.2)
    out('##### window', i); inside = lambda: sorted(x.name for d in ('box', 'zz') for x in (f / d).iterdir())
    for to in way:
        for j, n in enumerate(['f299.txt', 'f298.txt', 'f297.txt', 'f296.txt', 'f295.txt', 'f294.txt'] if to == 'zz' else ['f000.txt', 'f001.txt', 'f002.txt', 'f003.txt', 'f004.txt', 'f005.txt']):
            T0[0] = t = time.time(); LOG.clear(); r = quiet('drag', W, n, to); s = time.time() - t; end = time.time() + (.6 if j < 5 else 2.5)
            while time.time() < end and n not in inside(): time.sleep(.03)
            ok = n in inside() and not (f / n).exists(); all_ += 1; good += ok; out('ok ' if ok else 'BAD', f'{n} to {to} {s:.2f} s', r[:170], '' if ok else inside())
            if not ok or i == 1 and j in (1, 3): [out(*l) for l in LOG]
            if not ok: out('   shot', quiet('shot', W)); quiet('key', W, 'escape')
    quiet('close', W); time.sleep(.5)
out(f'{good} of {all_}')
