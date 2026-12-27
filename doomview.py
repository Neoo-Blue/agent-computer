# turning a view in a real 3D game, without the model: doomview.py TREE GAME WAD   (chocolate-doom with Freedoom; Linux and Mac)
import math, os, subprocess, sys, threading, time
sys.path.insert(0, sys.argv[1]); os.environ['PC_ALONE'] = '1'
import numpy as np
import pc, pc_world as W, pc_live as V, pc_task as T; H, S = pc.H, pc.H.S
game = subprocess.Popen([sys.argv[2], '-iwad', sys.argv[3], '-window', '-geometry', '800x600', '-warp', '1', '1', '-skill', '1', '-nomonsters', '-nosound'], stdout=open('/tmp/doom.txt', 'w'), stderr=subprocess.STDOUT, cwd='/tmp'); v = None
def seen(): return next((q for q in pc.windows() if 'doom' in q['title'].lower() and q['bounds']['width'] > 300), None)
for _ in range(160):
    if v := seen(): break
    time.sleep(.25)
print('window:', v and (v['title'], v['bounds']), flush=True)
if not v: print([(q['title'], q['bounds']) for q in pc.windows()]); print(open('/tmp/doom.txt').read()[-900:]); os._exit(1)
time.sleep(3); H.front(v['hwnd']); time.sleep(.7); print('pointer:', S.cursor(), '| the mouse is taken:', not H.loose_pointer(), flush=True)
w = W.World(pc, 'Play the open game alone against the computer'); win = next(q for q in w.windows() if 'doom' in q.title.lower()); s = w.sight(win); wide = s.wide; print('box', s.box, 'wide', wide, flush=True)
def units(n):  # what the game makes of it: more than 10 points at once count double, and one piece is a fifth of the window at most
    f = H.frame(v['hwnd']); most = max(100, min(f[2], f[3]) // 5); k = max(1, -(-abs(n) // most)); p = abs(n) / k; return k * (p if p < 10 else 10 + 2 * (p - 10))
def quarter():  # how many points of the mouse are a quarter in truth: 2048 units
    n = 100
    while units(n) < 2048: n += 1
    return n
try: print('in truth 90 degrees are', q90 := quarter(), 'points of the mouse', flush=True)
except Exception as e: q90 = 1066; print('frame:', type(e).__name__, e)
good = 0; off = []
for place in range(8):
    s.k = s.far = s.votes = None; s.took = []; t0 = time.perf_counter(); time.sleep(.3)
    try: s.measure(4); n = math.pi / 2 * s.far * wide * abs(s.k[0]); good += 1; off.append(n / q90 - 1); print(f'place {place}: {time.perf_counter() - t0:.1f} s, k {s.k[0]:.2f} {s.k[1]:.2f}, far {s.far:.2f}, late {s.lag * 1000:.0f} ms, 90 degrees are {n:.0f} points: {off[-1] * 100:+.0f} %', flush=True)
    except OSError as e: print(f'place {place}: {time.perf_counter() - t0:.1f} s, NOT:', e, flush=True)
    s.turn(520); time.sleep(.35)
print(f'MEASURED {good} of 8, off by {np.median(np.abs(off)) * 100:.0f} % in the middle, {max(map(abs, off)) * 100:.0f} % at most' if off else 'MEASURED 0 of 8', flush=True)
# aim: what lies so far to the side has to come to the middle, in one go
if not s.k:
    for _ in range(4):
        s.turn(700); time.sleep(.4)
        try: s.measure(4); break
        except OSError: s.k = None
if s.k:
    s.far = .45; first = []; third = []
    for x in (60, -60, 150, -150, 260, -260):
        time.sleep(.4); a = s.rough(s.look(None, 1)); rest = x; went = []
        for go in range(3):  # as a program does it: it looks where the thing is now, and aims once more
            p = s.look(None, 1); s.path.clear(); s.before = None; s.aim(rest, 0, p); time.sleep(.3); b = s.newest()[1]; got, fit, _ = s.side(a, b); f = s.far * wide; rest = math.tan(math.atan(x / f) + math.atan(got / f)) * f; went.append(round(rest))
        first.append(abs(went[0])); third.append(abs(went[2])); print(f'aim at {x:+d}: after one, two and three times it is off by {went} (fit {fit:.2f})', flush=True)
    print(f'AIMED after one time within {np.median(first):.0f} points in the middle, {max(first):.0f} at most; after three within {np.median(third):.0f}, {max(third):.0f} at most, of {wide}', flush=True)
# and by a small program, as the model writes one
class Mind:
    more = busy = False
    def __init__(s, *lines): s.lines = list(lines); s.n = 0; s.out = []; s.told = []
    def say(s, text, pic=None): s.told.append(text); a = s.lines[s.n] if s.n < len(s.lines) else 'stop "that was all"'; s.n += 1; s.out = [('line', l) for l in a.split('\n')] + [('end', '')]
    def next(s, secs=0): return s.out.pop(0) if s.out else None
    def cut(s): s.out = []
prog = '''react
once: n = 0; last = now
if now - last > .8 and n < 4: turn(90); n += 1; last = now
if n == 4 and now - last > .8: stop("round after " + str(n))
end'''
lines = []; m = Mind('look', prog, *['stop "done"'] * 4); w2 = W.World(pc, 'Play the open game alone against the computer for a minute'); sent = []; real = H.turn
def turn(h, dx, dy=0, *a, **k): sent.append((dx, dy)); return real(h, dx, dy, *a, **k)
H.turn = turn; t0 = time.time(); T.Task(w2.job, w2, m, say=lambda *a: lines.append(' '.join(map(str, a))), limit=40).run(); H.turn = real
print('the task:', [l[:160] for l in lines][-4:]); told = [t for t in m.told if 'has taken' in t]; print('offered:', told[0][told[0].find('This window has taken'):][:120] if told else 'NOT'); err = [t for t in m.told if 'object has no' in t or 'Error' in t]; print('errors:', err[:1] and err[0][:300])
k = w2.view_; print('PROGRAM', 'turned' if k and k.k else 'NOT', k and k.k and f'k {k.k[0]:.2f}, far {k.far:.2f}, 90 degrees are {math.pi / 2 * k.far * wide * abs(k.k[0]):.0f} points', f'{len(sent)} pieces in {time.time() - t0:.0f} s', flush=True)
game.kill(); os._exit(0)
