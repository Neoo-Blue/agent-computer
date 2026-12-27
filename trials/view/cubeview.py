# turning a view where the mouse also looks up and down: cubeview.py TREE   (AssaultCube, X11). 3.0 / 33 degrees for one point of the mouse, 90 degrees across
import math, os, subprocess, sys, time
sys.path.insert(0, sys.argv[1]); os.environ['PC_ALONE'] = '1'
import numpy as np; from PIL import Image
import pc, pc_world as W, pc_live as V, pc_task as T; H, S = pc.H, pc.H.S; Q90 = 990
subprocess.run(['pkill', '-x', 'ac_client']); time.sleep(.5)
game = subprocess.Popen(['/usr/games/assaultcube', '-w800', '-h600', '-t0', '--loadmap=ac_complex', '-e"name pc"'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, cwd='/tmp'); v = None
for _ in range(160):
    if v := next((q for q in pc.windows() if 'assaultcube' in q['title'].lower()), None): break
    time.sleep(.25)
print('window:', v and (v['title'], v['bounds']), flush=True)
if not v: os._exit(1)
h = v['hwnd']; time.sleep(6); H.front(h); time.sleep(.5); print('with its menu: pointer', S.cursor(), '| taken:', not H.loose_pointer()); H.press(h, 'escape'); time.sleep(1.2); print('without: pointer', S.cursor(), '| taken:', not H.loose_pointer(), flush=True)
w = W.World(pc, 'Play the open game alone against the computer'); win = next(q for q in w.windows() if 'assaultcube' in q.title.lower()); s = w.sight(win); wide = s.wide; print('box', s.box, 'wide', wide, flush=True)
def shot():
    b = s.box; raw = S.grab(*b); return np.frombuffer(raw, np.uint8).reshape(b[3], b[2], 4)[:, :, :3].astype(np.int16)
Image.fromarray(shot()[:, :, ::-1].astype(np.uint8)).save('/tmp/cube_a.png')
def find(a, x, y, b, reach=70, half=40):  # where is what stood X, Y from the middle in A: how far from the middle of B
    H_, W_ = a.shape[:2]; cx, cy = W_ // 2, H_ // 2; t = a[cy + y - half:cy + y + half:3, cx + x - half:cx + x + half:3].astype(float); best = (1e9, 0, 0)
    for dy in range(-reach, reach + 1, 3):
        for dx in range(-reach, reach + 1, 3):
            q = b[cy + dy - half:cy + dy + half:3, cx + dx - half:cx + dx + half:3]; d = float(np.abs(q - t).mean())
            if d < best[0]: best = d, dx, dy
    return best
off = []; up = []
for place in range(8):
    s.k = s.far = s.votes = None; s.took = []; t0 = time.perf_counter(); time.sleep(.3)
    try: s.measure(4); n = math.pi / 2 * s.far * wide * abs(s.k[0]); off.append(n / Q90 - 1); up.append(s.k[1] != 0); print(f'place {place}: {time.perf_counter() - t0:.1f} s, k {s.k[0]:.2f} {s.k[1]:.2f}, far {s.far:.2f}, late {s.lag * 1000:.0f} ms, 90 degrees are {n:.0f} points: {off[-1] * 100:+.0f} %', flush=True)
    except OSError as e: print(f'place {place}: {time.perf_counter() - t0:.1f} s, NOT:', e, flush=True)
    s.turn(330); time.sleep(.3)
print(f'MEASURED {len(off)} of 8, off by {np.median(np.abs(off)) * 100:.0f} % in the middle, {max(map(abs, off)) * 100:.0f} % at most; up and down known {sum(up)} times' if off else 'MEASURED 0 of 8', flush=True)
if not s.k or not s.k[1]:
    for _ in range(4):
        s.turn(400); time.sleep(.3)
        try:
            s.measure(4)
            if s.k[1]: break
        except OSError: s.k = None
bad = []
for x, y in ((60, 20), (-120, 40), (180, -60), (-200, -40), (90, 90), (-150, 70)):
    a = shot(); p = s.look(None, 1); s.path.clear(); s.before = None; s.aim(x, y, p); time.sleep(.3); d, dx, dy = find(a, x, y, shot()); bad.append(math.hypot(dx, dy)); print(f'aim at {x:+d},{y:+d}: it came to {dx:+d},{dy:+d} (differs by {d:.0f})', flush=True); s.aim(-x, -y, s.look(None, 1)); time.sleep(.3)
print(f'AIMED after one time within {np.median(bad):.0f} points in the middle, {max(bad):.0f} at most, of {wide}', flush=True)
class Mind:
    more = busy = False
    def __init__(s, *lines): s.lines = list(lines); s.n = 0; s.out = []; s.told = []
    def say(s, text, pic=None): s.told.append(text); a = s.lines[s.n] if s.n < len(s.lines) else 'stop "that was all"'; s.n += 1; s.out = [('line', l) for l in a.split('\n')] + [('end', '')]
    def next(s, secs=0): return s.out.pop(0) if s.out else None
    def cut(s): s.out = []
def run(prog):
    m = Mind('look', prog, *['stop "done"'] * 4); w2 = W.World(pc, 'Play the open game alone against the computer for a minute'); T.Task(w2.job, w2, m, say=lambda *a: None, limit=40).run(); err = [t for t in m.told if 'object has no' in t or 'Error' in t]; return w2.view_, err[:1] and err[0][:300]
# level: first to a known tilt from the very lowest end (there the game stops at 90 degrees)
s.turn(0, 3000); time.sleep(.2); s.turn(0, -Q90); time.sleep(.4); even = shot(); s.turn(0, 420); time.sleep(.4); low = shot()
k, err = run('''react
once: n = 0; last = now
if now - last > .5 and n == 0: level(); n = 1; last = now
if n == 1 and now - last > .8: stop("level")
end'''); time.sleep(.4); now = shot(); d, dx, dy = find(even, 0, 0, now, 100); print(f'LEVEL from 38 degrees down: the picture lies {dx:+d},{dy:+d} beside the even one (differs by {d:.0f}; it was {float(np.abs(even - low).mean()):.0f}, now {float(np.abs(even - now).mean()):.0f})', err, flush=True)
Image.fromarray(np.concatenate([even, low, now], 1)[:, :, ::-1].astype(np.uint8)[::2, ::2]).save('/tmp/cube_level.png')
start = shot(); k, err = run('''react
once: n = 0; last = now
if now - last > .6 and n < 4: turn(90); n += 1; last = now
if n == 4 and now - last > .8: stop("round")
end'''); time.sleep(.4); end = shot(); d, dx, dy = find(start, 0, 0, end, 140); print('ROUND by a program:', k and k.k and f'k {k.k[0]:.2f} {k.k[1]:.2f}, far {k.far:.2f}, 90 degrees are {math.pi / 2 * k.far * wide * abs(k.k[0]):.0f} points', f'after four times 90 it lies {dx:+d},{dy:+d} beside the beginning (differs by {d:.0f})', err, flush=True)
Image.fromarray(np.concatenate([start, end], 1)[:, :, ::-1].astype(np.uint8)[::2, ::2]).save('/tmp/cube_round.png')
subprocess.run(['pkill', '-x', 'ac_client']); os._exit(0)
