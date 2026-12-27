# a file onto a folder on a Mac: how long is it held over the folder, what takes the time, and does the folder open under the hand
import contextlib, inspect, io, math, os, pathlib, re, shutil, subprocess, sys, time
os.environ['PC_ALONE'] = '1'
import pc; H = pc.H; E = pc.E; S = H.S; out = lambda *a: print(*a, file=sys.__stdout__, flush=True)
def quiet(*a):
    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        try: pc.main(list(a))
        except BaseException as x: print(type(x).__name__, str(x)[:200])
    return f.getvalue().replace('\n', ' / ')[:200]
for k in ('enabled', 'delay'): out('com.apple.springing.' + k, subprocess.run(['defaults', 'read', '-g', f'com.apple.springing.{k}'], capture_output=True, text=True).stdout.strip() or 'not set')
SRC = inspect.getsource(H.carry); one = lambda t, a, b: (t.count(a) == 1 or sys.exit(f'{t.count(a)} x {a[:60]}')) and t.replace(a, b)
EARLY = one(SRC, "if MAC: keys_()", "if MAC: keys_(); t = time.monotonic(); b = along and along() or b; along = along if time.monotonic() - t < .04 else None")
SIDE = "        if MAC and time.monotonic() > t0 + LATE: k_ = min(1, 140 / max(1, math.dist(a, b))); send(move(round(b[0] + (a[0] - b[0]) * k_), round(b[1] + (a[1] - b[1]) * k_))); S.answers(g, .1); send(move(*b)); time.sleep(.04)\n"
def also(src, slower=0): return one(src, "    except BaseException: send(key(code('escape'), 0)", (f"        time.sleep({slower})\n" if slower else '') + SIDE + "    except BaseException: send(key(code('escape'), 0)")
MORE = lambda src, s: one(src, "    except BaseException: send(key(code('escape'), 0)", f"        time.sleep({s})\n    except BaseException: send(key(code('escape'), 0)")
H.math, H.LATE = math, .2; WAYS = {'as it was': SRC, 'early and aside': also(EARLY), 'held 1 s more': MORE(SRC, 1), 'held 1 s, then aside': also(EARLY, 1)}; KINDS = ('new window', 'new Finder')
def made(src): ns = H.__dict__; keep = ns['carry']; exec(compile(src, 'carry', 'exec'), ns); f = ns['carry']; ns['carry'] = keep; return f
CARRY = {k: made(v) for k, v in WAYS.items()}; took = []
def timed(o, name, what=None):
    f = getattr(o, name)
    def g(*a, **k):
        t = time.monotonic()
        try: return f(*a, **k)
        finally: took.append((what or name, t, time.monotonic()))
    setattr(o, name, g)
for n in ('answers', 'shape', 'stack'): timed(S, n)
timed(E, 'now', 'along'); T = []; send_ = H.send
def send(*a, **k):
    r = send_(*a, **k); t = time.monotonic()
    for e in a:
        if e and e[0] in ('move', 'button'): T.append((t, *e[:4]))
    return r
H.send = send; way, goal = [''], [None]
def carry(h, p, g, q, *a, **k): goal[0] = q; T.clear(); took.clear(); return CARRY[way[0]](h, p, g, q, *a, **k)
H.carry = carry; N = int(os.environ.get('N', 6)); shutil.rmtree('/tmp/spring', True); sums = {}; n_ = 0
for j in range(N):
    for kind in KINDS:
        for n in WAYS:
            if n.startswith('held') and j > 2: continue
            n_ += 1; d = pathlib.Path('/tmp/spring') / f'spring{n_}way'; (d / 'inner box').mkdir(parents=True); [(d / f'{x}.txt').write_text(x) for x in ('alpha', 'beta', 'gamma', 'delta')]
            if kind == 'new Finder': subprocess.run(['killall', 'Finder'], capture_output=True); time.sleep(3)
            quiet('open', str(d)); end = time.time() + 6
            while d.name not in quiet('see') and time.time() < end: pass
            way[0] = n; r = quiet('drag', d.name, 'alpha.txt', 'inner box'); end = time.time() + 3; there = d / 'inner box' / 'alpha.txt'
            while not there.exists() and time.time() < end: time.sleep(.05)
            time.sleep(1); names = [w['title'] for w in pc.windows()]; opened = 'inner box' in names; up = [t for t, *e in T if e[0] == 'button' and not e[2]] or [0]; q = goal[0]
            near = [t for t, *e in T if e[0] == 'move' and math.dist(e[1:3], q) < 32] if q else []; back = [t for t, *e in T if near and t > near[0] and e[0] == 'move' and math.dist(e[1:3], q) >= 32]; over = up[-1] - (min(t for t in near if t > back[-1]) if back else near[0]) if near else 0; first = back[0] - near[0] if back else 0
            sums.setdefault((kind, n), []).append((opened, there.exists(), over)); inside = [(k, round(b - a, 3)) for k, a, b in took if near and a >= near[0] - .001 and a <= up[-1] and b - a > .02]
            out(f'  {j} {kind:11} {n:21} {"OPENED" if opened else "stays shut"} {"moved" if there.exists() else "NOT MOVED"}; over it for {over:.3f} s{f", and {first:.3f} s before the step aside" if back else ""}; slow: {inside}', r[:150])
            quiet('close', 'inner box' if opened else d.name)
for n, l in sums.items(): out(f'#### {str(n):44} opened {sum(o for o, *_ in l)} of {len(l)}, moved {sum(m for _, m, _ in l)}, over it {min(t for *_, t in l):.2f} to {max(t for *_, t in l):.2f} s')
os._exit(0)
