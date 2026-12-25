"""The players of pc_play.py in small made-up worlds, with a clock of their own: nothing is opened, nothing is pressed."""
import math, pathlib, random, sys; sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import numpy as np, pc_live as V, pc_play as Y
from PIL import Image, ImageDraw, ImageFont
bad = []
def check(what, ok, more=''): print('ok   ' if ok else 'WRONG', what, more); ok or bad.append(what)
class Pic(np.ndarray):
    def __array_finalize__(s, o): s.at, s.x, s.y, s.scale = (getattr(o, n, d) for n, d in (('at', 0.0), ('x', 0), ('y', 0), ('scale', 1)))
def picture(im, at): p = np.asarray(im).view(Pic); p.at = at; return p

# ---- a maze, seen from above: dots to be eaten, two that hunt, keys that act a little late
M = ['###################', '#........#........#', '#.##.###.#.###.##.#', '#.................#', '#.##.#.#####.#.##.#', '#....#...#...#....#', '#.##.###.#.###.##.#', '#....#.......#....#', '#.##.#.##.##.#.##.#', '#......#...#......#', '#.##.#.#####.#.##.#', '#....#.......#....#', '#.##.#.#####.#.##.#', '#.................#', '###################']
WAY = {'left': (-1, 0), 'right': (1, 0), 'up': (0, -1), 'down': (0, 1)}
class Maze:
    lag = .08; T = 16
    def __init__(s, seed, hunters=2): s.r = random.Random(seed); s.m = [list(r) for r in M]; s.t = 0.0; T = s.T; s.x, s.y = 9 * T + 8.0, 13 * T + 8.0; s.d = s.want = (0, 0); s.f = [[c * T + 8.0, 9 * T + 8.0, (1, 0)] for c in (8, 10)][:hunters]; s.q = []; s.caught = False; s.left = sum(r.count('.') for r in M); s.eat()
    def free(s, i, j): return s.m[i][j] != '#'
    def eat(s):
        i, j = int(s.y / s.T), int(s.x / s.T)
        if s.m[i][j] == '.': s.m[i][j] = ' '; s.left -= 1
    def go(s, x, y, d, v):
        T = s.T; i, j = int(y / T), int(x / T); cx, cy = j * T + T / 2, i * T + T / 2; nx, ny = x + d[0] * v, y + d[1] * v
        if ((nx - cx) * d[0] > 0 or (ny - cy) * d[1] > 0) and not s.free(i + d[1], j + d[0]): return cx, cy
        return (nx, cy) if d[0] else (cx, ny) if d[1] else (x, y)
    def step(s, dt):
        s.t += dt; T = s.T
        while s.q and s.q[0][0] <= s.t: s.want = WAY.get(s.q.pop(0)[1], s.want)
        middle = lambda x, y, v: abs(x - int(x / T) * T - 8) + abs(y - int(y / T) * T - 8) < v * dt * .6 + .01
        if s.want != s.d and (middle(s.x, s.y, 80) or s.want == (-s.d[0], -s.d[1])) and s.free(int(s.y / T) + s.want[1], int(s.x / T) + s.want[0]): s.d = s.want
        s.x, s.y = s.go(s.x, s.y, s.d, 80 * dt); s.eat()
        for f in s.f:
            if middle(f[0], f[1], 56):
                i, j = int(f[1] / T), int(f[0] / T); ways = [d for d in WAY.values() if s.free(i + d[1], j + d[0])]; on = [d for d in ways if d != (-f[2][0], -f[2][1])] or ways; f[2] = min(on, key=lambda d: abs(f[0] + d[0] * T - s.x) + abs(f[1] + d[1] * T - s.y)) if s.r.random() < .3 else s.r.choice(on)
            f[0], f[1] = s.go(f[0], f[1], f[2], 56 * dt); s.caught |= abs(f[0] - s.x) + abs(f[1] - s.y) < T * .7
    def look(s):
        T = s.T; im = Image.new('RGB', (len(M[0]) * T, len(M) * T)); d = ImageDraw.Draw(im)
        for i, r in enumerate(s.m):
            for j, c in enumerate(r): c == '#' and d.rectangle((j * T + 2, i * T + 2, j * T + T - 3, i * T + T - 3), fill=(20, 20, 200)); c == '.' and d.rectangle((j * T + 7, i * T + 7, j * T + 9, i * T + 9), fill=(230, 230, 230))
        d.pieslice((s.x - 7, s.y - 7, s.x + 7, s.y + 7), 30, 330, fill=(255, 255, 0)); [d.rectangle((f[0] - 6, f[1] - 6, f[0] + 6, f[1] + 6), fill=c) for f, c in zip(s.f, ((255, 0, 0), (255, 0, 255)))]; return picture(im, s.t)
    def hold(s, k): s.q.append((s.t + .06, k.split('+')[-1]))  # two keys at once: the one that came last counts, as in most games
    def now(s): return s.t
    def wait(s, t): pass
def maze(seed, secs, hunters=2, told=True):
    w = Maze(seed, hunters); all_ = w.left; g = Y.Gatherer(w, (255, 255, 0), (230, 230, 230), [(255, 0, 0), (255, 0, 255)] if told else [], (20, 20, 200))
    while w.t < secs and w.left and not w.caught: g.round(); [w.step(1 / 60) for _ in range(3)]
    return all_ - w.left, all_, w.t, w.caught
eaten, all_, t, _ = maze(1, 60, 0); check('nobody about: everything is eaten, and on short ways', eaten == all_ and t < 45, f'{eaten} of {all_} in {t:.0f} s')
got = [maze(seed, 24) for seed in (1, 3)]; check('with two hunters about it goes on eating and is not caught', sum(q[0] for q in got) > .55 * 2 * all_ and not any(q[3] for q in got), str([(q[0], round(q[2]), q[3]) for q in got]))
got = maze(1, 20, told=False); check('nor when nobody has told it who is bad: what moves by itself is', got[0] > .45 * all_ and not got[3], str((got[0], round(got[2]), got[3])))

# ---- which of all these figures is mine
w = Maze(4); film, pressed = [], []
def pass_(secs):
    end = w.t + secs
    while w.t < end: film.append(w.look()); w.step(1 / 30)
pass_(.6)
for k in 'left right left right up down left right'.split(): a = w.t; w.hold(k); pass_(.3); pressed.append((k, a, w.t)); pass_(.2)
o = V.things([p.at for p in film], film, pressed); me = max(o, key=lambda x: x['follows']); near = lambda a, b: max(abs(x - y) for x, y in zip(a, b)) < 40
check('the figure that follows the keys is found', near(me['colour'], (255, 255, 0)) and me['follows'] > .45, str(me))
check('the hunters move by themselves', all(any(near(x['colour'], c) and x['pace'] > 20 and x is not me for x in o) for c in ((255, 0, 0), (255, 0, 255))))
check('the walls stand still, and there are many dots', any(near(x['colour'], (20, 20, 200)) and not x['pace'] for x in o) and any(near(x['colour'], (230, 230, 230)) and x['many'] > 50 for x in o))

# ---- a car that slides, on a road that bends
class Road:
    scale = 4
    def __init__(s, seed, late): s.r = random.Random(seed); s.t = s.x = s.v = s.bend = 0.0; s.k = 0; s.q = []; s.late = late; s.kept = set()
    def look(s): p = np.zeros((8, 8, 3), np.uint8).view(Pic); p.scale = 4; return p
    def hold(s, k): s.kept.add('up' in k.split('+')); s.q.append((s.t + s.late, k.split('+').count('right') - k.split('+').count('left')))
    def now(s): return s.t
    def wait(s, d): pass
    def step(s, dt):
        s.t += dt
        while s.q and s.q[0][0] <= s.t: s.k = s.q.pop(0)[1]
        if s.r.random() < dt / 1.5: s.bend = s.r.uniform(-.5, .5)
        s.v += (1.6 * s.k - s.v) * dt / .15; s.x += (s.bend - s.v) * dt
for late, far in ((.05, .06), (.15, .14)):
    off = []
    for seed in range(3):
        r = Road(seed, late); m = Y.Steerer(r, lambda p: max(-1, min(1, r.x)), always='up')
        while r.t < 30: m.round(); r.step(1 / 60); r.step(1 / 60); off.append(abs(r.x))
    check(f'keys that act {late} s late keep it in the middle', sum(off) / len(off) < far and r.kept == {True}, f'off by {sum(off) / len(off):.3f} on average')

# ---- the same with eyes: a road that bends, seen from a car, and nobody says where it goes
class Way:  # a road that bends, seen from a car: x its place on the road, yaw where it looks
    scale = 1
    def __init__(s, seed, w=320, h=180): s.r = random.Random(seed); s.g = np.random.default_rng(seed); s.w, s.h = w, h; s.t = s.d = 0.0; s.x = s.yaw = s.rate = 0.0; s.k = 0; s.q = []; s.bends = [s.r.uniform(-.012, .012) for _ in range(400)]; s.noise = s.g.normal(0, 9, (512, 64)); s.out = 0
    def bend(s, d): i = d / 40; return s.bends[int(i) % 400] * (1 - i % 1) + s.bends[(int(i) + 1) % 400] * (i % 1)
    def look(s):
        h, w = s.h, s.w; hz = int(.3 * h); rows = np.arange(hz + 1, h); z = 60.0 / (rows - hz) * h / 90; X = (np.arange(w) - w / 2)[None] / (w / 2)
        ds = np.linspace(0, z[0], 60); c = np.cumsum(np.cumsum([s.bend(s.d + v) for v in ds]) * (ds[1]) * ds[1]); mid = np.interp(z, ds, c)  # where the middle of the road lies at that distance
        lat = X * z[:, None] * .9 + s.x + np.tan(s.yaw) * z[:, None] - mid[:, None]; p = np.zeros((h, w, 3)); p[:hz + 1] = (170, 190, 215); road = np.abs(lat) < 5; n = s.noise[((s.d + z) * 3).astype(int)[:, None] % 512, (np.abs(lat) * 4).astype(int) % 64][..., None]
        p[hz + 1:] = np.where(road[..., None], np.array((62, 58, 60)) + n, np.where((np.abs(lat) < 6)[..., None], np.array((200, 90, 40)), np.array((96, 104, 80)) + 2 * n)); p[int(.7 * h):int(.92 * h), int(.42 * w):int(.58 * w)] = (40, 130, 200); q = p.clip(0, 255).astype(np.uint8).view(Pic); q.scale = 1; q.at = s.t; return q
    def hold(s, k): s.q.append((s.t + .06, k.split('+').count('right') - k.split('+').count('left')))
    def now(s): return s.t
    def wait(s, d): pass
    def step(s, dt, v=22):
        s.t += dt
        while s.q and s.q[0][0] <= s.t: s.k = s.q.pop(0)[1]
        s.rate += (1.1 * s.k - s.rate) * dt / .12; s.yaw += (s.rate - s.bend(s.d) * v) * dt; s.x += math.sin(s.yaw) * v * dt; s.d += v * dt; s.yaw = max(-1, min(1, s.yaw)); s.out += dt * (abs(s.x) > 5)
W = Way(1); see = Y.Road(); m = Y.Steerer(W, see, gas='up')
while W.t < 25: m.round(); W.step(1 / 60); W.step(1 / 60)
check('it sees where the road goes and stays on it', W.out == 0 and abs(W.x) < 2, f'off the road {W.out:.1f} s of 25')

# ---- a number is read by its signs, once somebody slower has said what they are
for f_ in ('arialbd.ttf', 'Arial Bold.ttf', 'LiberationSans-Bold.ttf', 'DejaVuSans-Bold.ttf'):
    try: font = ImageFont.truetype(f_, 60); break
    except OSError: font = ImageFont.load_default(60)
asked = []; now = [0]
def number(n, back=(20, 30, 25)): im = Image.new('RGB', (260, 90), back); d = ImageDraw.Draw(im); d.rectangle((10, 35, 40, 50), fill=(250, 250, 250)); d.rectangle((18, 25, 32, 62), fill=(250, 250, 250)); d.text((90, 8), str(n), font=font, fill=(250, 250, 250)); return np.asarray(im)
D = Y.Digits(lambda p: (asked.append(1), str(now[0]))[1]); wrong = []
for i, n in enumerate([100, 95, 87, 76, 64, 53, 42, 31, 20, 100, 98, 7, 0, 34, 56, 9, 0, 81, 100, 3]):
    now[0] = n
    if (r := D.read(number(n, (120, 20, 20) if i % 5 == 4 else (20, 30, 25)), i)) != n: wrong.append((n, r))
check('numbers are read by their signs', not wrong and len(asked) < 12, f'{wrong} the slow reader was asked {len(asked)} times of 20')
# ---- what a reviewer has found: other keys, colours changed in the middle of a round, nobody told what is wall
w = Maze(3, 0); g = Y.Gatherer(w, (255, 255, 0), (230, 230, 230), [], (20, 20, 200), keys='a d w s'); check('other keys than the arrows', set(g.keys.values()) == set('adws'), g.keys)
g.round(); g.colours(good=(230, 230, 230)); g.round(); check('its colours can be changed while it plays', g.ground is not None and not g.anew)
g = Y.Gatherer(w, (255, 255, 0), (230, 230, 230)); check('without a word about walls nothing is one, but what is in the way', g.walled)
r = Y.Road(); r.see = lambda p: .25; r.then = lambda v: v + .5; check('what a road says can be changed on its way', r(np.zeros((40, 60, 3), np.uint8)) == .75)

print('all right' if not bad else f'{len(bad)} wrong: {bad}'); sys.exit(bool(bad))
