"""Made-up games that nobody has seen before: every number makes another one, with other figures, colours, keys, speeds and rules. A player gets to see the picture and may press keys, nothing else. World(seed) or World(seed, 'catch'); KINDS are the ways there are.
The world has a clock of its own, so a minute of play takes a few seconds, and it knows the truth: .score, .deaths, .events."""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont
def ends_with_it():  # each process of a check begins with this: when the check is gone because somebody cut it off, it ends too. Fifteen of them stayed in memory otherwise, for good
    import multiprocessing, os, threading; threading.Thread(target=lambda: (multiprocessing.parent_process().join(), os._exit(1)), daemon=True).start()

KINDS = 'catch dodge collect maze shoot pong bricks cross snake flap blocks'.split()
class Pic(np.ndarray): at = 0.0; x = y = 0; scale = 1

def sprite(r, w, h, colours):  # a figure as in old games: the same on its left and on its right, in two or three colours. Two pictures of it, for it moves its legs. (colours, where it is something)
    g = max(5, min(10, w // 2)), max(5, min(10, h // 2)); half = (g[0] + 1) // 2; fill = [[r.random() < (.78 if 0 < y < g[1] - 1 and x > 0 else .42) for x in range(half)] for y in range(g[1])]; tint = [[r.choice(colours) if r.random() < .45 else colours[0] for x in range(half)] for y in range(g[1])]; out = []
    for x in range(half): fill[g[1] // 2][x] = True
    for f in range(2):
        if f: y = g[1] - 1; fill = [row[:] for row in fill]; fill[y] = [r.random() < .5 for _ in range(half)]
        a = np.zeros((g[1], g[0], 3), np.uint8); m = np.zeros((g[1], g[0]), bool)
        for y in range(g[1]):
            for x in range(g[0]): q = min(x, g[0] - 1 - x); a[y, x] = tint[y][q]; m[y, x] = fill[y][q]
        i, j = np.arange(h) * g[1] // h, np.arange(w) * g[0] // w; out.append((a[i][:, j], m[i][:, j]))
    return out

class Thing:
    def __init__(s, kind, x, y, w, h, look, vx=0.0, vy=0.0, **more): s.kind, s.x, s.y, s.w, s.h, s.look, s.vx, s.vy = kind, float(x), float(y), w, h, look, vx, vy; s.gone = False; s.age = 0.0; s.__dict__.update(more)
    def hits(s, o, k=.8): return abs(s.x - o.x) < k * (s.w + o.w) / 2 and abs(s.y - o.y) < k * (s.h + o.h) / 2

class World:
    def __init__(s, seed, kind=None, lag=.05):
        s.mouse = str(kind).endswith('@'); kind = kind and kind.rstrip('@'); s.pointer = None  # catch@ is the same game, but the figure goes where the pointer is
        s.seed = seed; r = s.r = random.Random(seed * 7919 + 13); s.kind = kind or KINDS[seed % len(KINDS)]; s.W, s.H = r.choice(((320, 240), (400, 300), (300, 360), (360, 270))); s.t = 0.0; s.lag = lag; s.score = 0; s.deaths = 0; s.events = []; s.down = set(); s.waiting = []; s.things = []; s.dead_for = 0.0; s.next_shot = 0.0; s.shown = []; s.pointer = None
        dark = r.random() < .75; hue = lambda lo, hi: tuple(int(r.uniform(lo, hi)) for _ in range(3)); s.back = hue(0, 50) if dark else hue(170, 235)
        far = lambda c, o: max(abs(a - b) for a, b in zip(c, o))
        def paint(but=()):  # colours that stand out from the ground, and from others
            while True:
                c = tuple(int(255 * v) for v in __import__('colorsys').hsv_to_rgb(r.random(), r.uniform(.35, 1), r.uniform(.6, 1) if dark else r.uniform(.15, .75)))
                if far(c, s.back) > 90 and all(far(c, o) > 70 for o in but): return c
        s.mine = paint(); s.kindc = paint((s.mine,)); s.badc = paint((s.mine, s.kindc)); s.wallc = paint((s.mine, s.kindc, s.badc)); size = r.randint(14, 24); s.size = size
        fig = lambda c, w, h: sprite(r, w, h, [c, tuple(int(.6 * v) for v in c), paint()][:r.choice((1, 2, 3))])
        s.fig = fig; s.good = fig(s.kindc, size * 2 // 3 + r.randint(0, 4), size * 2 // 3 + r.randint(0, 4)); s.bad = fig(s.badc, size + r.randint(-3, 5), size + r.randint(-3, 5)); s.pace = r.uniform(90, 200)
        s.arrows = dict(zip(r.choice(('left right up down', 'left right up down', 'left right up down', 'a d w s')).split(), ((-1, 0), (1, 0), (0, -1), (0, 1)))); s.fire = r.choice(('space', 'space', 'space', 'ctrl', 'x')); s.glide = r.choice((0, 0, 0, .12)); s.speed = [0.0, 0.0]
        s.hud = 18; s.ground = np.empty((s.H, s.W, 3), np.uint8); s.ground[:] = s.back; how = r.choice(('flat', 'flat', 'stars', 'shade', 'tiles')) if s.kind not in ('maze', 'snake') else r.choice(('flat', 'flat', 'tiles')); n = np.random.default_rng(seed)
        if how == 'stars': m = n.random((s.H, s.W)) < .004; s.ground[m] = (150, 150, 150)
        if how == 'shade': s.ground = np.clip(s.ground + (np.linspace(-14, 30, s.H)[:, None, None]), 0, 255).astype(np.uint8)
        if how == 'tiles': g = size; a = (np.arange(s.H)[:, None] // g + np.arange(s.W)[None] // g) % 2 == 0; s.ground = np.clip(s.ground.astype(int) + np.where(a, 9, 0)[..., None], 0, 255).astype(np.uint8)
        s.font = ImageFont.load_default(13); s.word = r.choice(('SCORE', 'Score', 'POINTS', 'Pts')); s.below = r.random() < .25; s.y0, s.y1 = (0, s.H - s.hud) if s.below else (s.hud, s.H); s.told = None
        s.me = Thing('me', s.W / 2, (s.y0 + s.y1) / 2, size, size, fig(s.mine, size, size)); s.walls = None; getattr(s, 'make_' + s.kind)(); s.home = s.me.x, s.me.y; s.next = 0.0; s.pictures = 0; s.draw_now()
    # ---- what a player may do
    def look(s): p = s.shown[1]; return p if s.less == 1 else s.lessened(p)
    less = 1.0
    def lessened(s, p): h, w = p.shape[:2]; q = p[(np.arange(int(h * s.less)) / s.less).astype(int)][:, (np.arange(int(w * s.less)) / s.less).astype(int)].view(Pic); q.at = p.at; q.scale = 1; return q  # as a large window looks in a small picture
    def hold(s, keys): s.waiting.append((s.t + .015, set(k for k in keys.split('+') if k)))
    def point(s, x, y): s.waiting.append((s.t + .015, (x, y)))
    def now(s): return s.t
    def wait(s, d): s.run(max(d, .0))
    def run(s, secs):
        end = s.t + secs
        while s.t < end - 1e-9: s.step(1 / 60)
    # ---- the clock
    def step(s, dt):
        s.t += dt
        while s.waiting and s.waiting[0][0] <= s.t:
            new = s.waiting.pop(0)[1]
            if isinstance(new, tuple): s.pointer = new; continue
            new = {s.fire if s.mouse and k == 'mouse' else k for k in new}; s.pressed = new - s.down; s.down = new; s.taps(s.pressed)
        for o in s.things: o.age += dt
        if s.dead_for > 0:
            s.dead_for -= dt
            if s.dead_for <= 0: s.again()
        else: getattr(s, 'step_' + s.kind)(dt)
        s.things = [o for o in s.things if not o.gone]
        if s.t >= s.next: s.next = s.t + s.r.choice((1 / 30, 1 / 30, 1 / 20)); s.draw_now()
        while s.queue and s.queue[0][0] <= s.t: s.shown = s.queue.pop(0)
    queue = ()
    def taps(s, keys): pass
    def win(s, n, what='good'): s.score += n; s.events.append((round(s.t, 2), what, n))
    def die(s): s.deaths += 1; s.events.append((round(s.t, 2), 'dead', 0)); s.dead_for = .7
    def again(s): s.me.x, s.me.y = s.home; s.speed = [0.0, 0.0]; s.things = [o for o in s.things if o.kind in ('good', 'brick', 'foe') or math.hypot(o.x - s.me.x, o.y - s.me.y) > 4 * s.size]
    # ---- the picture
    def put(s, p, o, look=None):
        a, m = (look or o.look)[int(o.age * 4) % 2]; h, w = m.shape; x, y = int(round(o.x - w / 2)), int(round(o.y - h / 2)); x0, y0, x1, y1 = max(0, x), max(0, y), min(s.W, x + w), min(s.H, y + h)
        if x1 > x0 and y1 > y0: q = slice(y0 - y, y1 - y), slice(x0 - x, x1 - x); z = p[y0:y1, x0:x1]; z[m[q]] = a[q][m[q]]
    def draw_now(s):
        p = s.ground.copy()
        if s.walls is not None: g = s.grid; big = np.repeat(np.repeat(s.walls, g, 0), g, 1); p[s.oy:s.oy + big.shape[0], s.ox:s.ox + big.shape[1]][big] = s.wallc
        for o in s.things: s.put(p, o)
        if s.dead_for <= 0 or int(s.dead_for * 12) % 2: s.put(p, s.me)
        lives = max(0, 5 - s.deaths % 6); key = s.score, lives
        if s.told is None or s.told[0] != key: im = Image.new('RGB', (s.W, s.hud), (0, 0, 0) if s.back[0] < 100 else (250, 250, 250)); d = ImageDraw.Draw(im); c = (230, 230, 230) if s.back[0] < 100 else (20, 20, 20); d.text((6, 1), f'{s.word} {s.score}', fill=c, font=s.font); d.text((s.W - 70, 1), f'LIVES {lives}', fill=c, font=s.font); s.told = key, np.asarray(im)
        y = s.H - s.hud if s.below else 0; p[y:y + s.hud] = s.told[1]; s.pictures += 1; q = p.view(Pic); q.at = s.t + s.lag; q.scale = 1
        if not s.queue: s.queue = []
        s.queue.append((s.t + s.lag, q)); s.shown = s.shown or (s.t, q)
    # ---- how the figure goes
    def go(s, dt, axes='xy', wall=None):
        want = [0.0, 0.0]
        for k in s.down:
            if k in s.arrows: a = s.arrows[k]; want[0] += a[0]; want[1] += a[1]
        if s.mouse: want = [max(-9, min(9, (p - q) / max(dt, 1e-3) / s.pace)) for p, q in zip(s.pointer or (s.me.x, s.me.y), (s.me.x, s.me.y))]
        for i, ax in enumerate('xy'):
            v = want[i] * s.pace if ax in axes else 0.0; s.speed[i] = v if not s.glide else s.speed[i] + (v - s.speed[i]) * min(1, dt / s.glide)
        m = s.me; x, y = m.x + s.speed[0] * dt, m.y + s.speed[1] * dt; m.x = min(max(x, m.w / 2), s.W - m.w / 2) if not s.blocked(x, m.y) else m.x; m.y = min(max(y, s.y0 + m.h / 2), s.y1 - m.h / 2) if not s.blocked(m.x, y) else m.y
    def blocked(s, x, y):
        if s.walls is None: return False
        g = s.grid; e = .46 * g; return any(s.walls[int(min(max((y + b - s.oy) // g, 0), s.walls.shape[0] - 1)), int(min(max((x + a - s.ox) // g, 0), s.walls.shape[1] - 1))] for a in (-e, e) for b in (-e, e))
    # ---- things fall: some are to be caught, others not
    def make_catch(s): s.me.y = s.y1 - s.size * .8; s.fall = s.r.uniform(60, 130); s.rate = s.r.uniform(.7, 1.3); s.due = 0
    def step_catch(s, dt):
        s.go(dt, 'x'); s.due -= dt
        if s.due <= 0: s.due = s.rate * s.r.uniform(.6, 1.4); g = s.r.random() < .6; q = s.good if g else s.bad; h, w = q[0][1].shape; s.things.append(Thing('good' if g else 'bad', s.r.uniform(w, s.W - w), s.y0 + h / 2, w, h, q, 0, s.fall * s.r.uniform(.8, 1.25)))
        for o in s.things:
            o.y += o.vy * dt
            if o.hits(s.me): o.gone = True; s.win(10) if o.kind == 'good' else s.die()
            if o.y > s.y1 - o.h / 2: o.gone = True
    def best_catch(s): g = [o for o in s.things if o.kind == 'good' and abs(o.x - s.me.x) / s.pace < (s.me.y - o.y) / o.vy + .15]; o = max(g, key=lambda o: o.y, default=None); return s.towards(o.x if o else s.W / 2, None)
    def towards(s, x, y):
        k = [];
        for i, (a, b) in enumerate(((x, s.me.x), (y, s.me.y))):
            if a is not None and abs(a - b) > 3: k += [n for n, d in s.arrows.items() if d[i] == (1 if a > b else -1)]
        return '+'.join(k)
    # ---- only not to be hit. Points come with the time
    def make_dodge(s): s.rate = s.r.uniform(.25, .5); s.due = 0; s.since = 0.0; s.flee = s.r.uniform(60, 140)
    def step_dodge(s, dt):
        s.go(dt); s.due -= dt; s.since += dt
        if s.since > 1: s.since -= 1; s.win(1, 'time')
        if s.due <= 0:
            s.due = s.rate; side = s.r.randrange(4); h, w = s.bad[0][1].shape; x, y = ((-w, s.r.uniform(s.y0, s.y1)), (s.W + w, s.r.uniform(s.y0, s.y1)), (s.r.uniform(0, s.W), s.y0 - h), (s.r.uniform(0, s.W), s.y1 + h))[side]; tx, ty = s.r.uniform(.2, .8) * s.W, s.r.uniform(.2, .8) * s.H; d = math.hypot(tx - x, ty - y); v = s.flee * s.r.uniform(.7, 1.3); s.things.append(Thing('bad', x, y, w, h, s.bad, (tx - x) / d * v, (ty - y) / d * v))
        for o in s.things:
            o.x += o.vx * dt; o.y += o.vy * dt
            if o.hits(s.me): o.gone = True; s.die(); break
            if not (-60 < o.x < s.W + 60 and s.y0 - 60 < o.y < s.y1 + 60): o.gone = True
    # ---- things lie about, and somebody is after you
    def make_collect(s):
        for _ in range(s.r.randint(4, 9)): s.lay()
        h, w = s.bad[0][1].shape; s.chase = s.r.random() < .5
        for _ in range(s.r.randint(1, 3)): a = s.r.uniform(0, 6.28); v = s.pace * s.r.uniform(.35, .7); s.things.append(Thing('foe', s.r.choice((.1, .9)) * s.W, s.r.choice((.2, .85)) * s.H, w, h, s.bad, math.cos(a) * v, math.sin(a) * v, v=v))
    def lay(s):
        h, w = s.good[0][1].shape
        while True:
            x, y = s.r.uniform(w, s.W - w), s.r.uniform(s.y0 + h, s.y1 - h)
            if math.hypot(x - s.me.x, y - s.me.y) > 2.5 * s.size: s.things.append(Thing('good', x, y, w, h, s.good)); return
    def step_collect(s, dt):
        s.go(dt)
        for o in list(s.things):
            if o.kind == 'foe':
                if s.chase: d = math.hypot(s.me.x - o.x, s.me.y - o.y) + 1e-6; k = min(1, 1.5 * dt); o.vx += k * ((s.me.x - o.x) / d * o.v - o.vx); o.vy += k * ((s.me.y - o.y) / d * o.v - o.vy)
                o.x += o.vx * dt; o.y += o.vy * dt
                if not o.w / 2 < o.x < s.W - o.w / 2: o.vx *= -1; o.x = min(max(o.x, o.w / 2), s.W - o.w / 2)
                if not s.y0 + o.h / 2 < o.y < s.y1 - o.h / 2: o.vy *= -1; o.y = min(max(o.y, s.y0 + o.h / 2), s.y1 - o.h / 2)
            if o.hits(s.me):
                if o.kind == 'good': o.gone = True; s.win(10); s.lay()
                else: o.x, o.y = s.W - s.home[0] * .2, s.y0 + o.h; s.die(); break
    # ---- a maze full of dots
    def make_maze(s):
        r = s.r; g = s.grid = r.choice((16, 18, 20)); n, m = (s.y1 - s.y0) // g, s.W // g; n -= 1 - n % 2; m -= 1 - m % 2; s.ox, s.oy = (s.W - m * g) // 2, s.y0 + (s.y1 - s.y0 - n * g) // 2; w = np.ones((n, m), bool); st = [(1, 1)]; w[1, 1] = False
        while st:
            y, x = st[-1]; q = [(a, b) for a, b in ((2, 0), (-2, 0), (0, 2), (0, -2)) if 0 < y + a < n and 0 < x + b < m and w[y + a, x + b]]
            if not q: st.pop(); continue
            a, b = r.choice(q); w[y + a // 2, x + b // 2] = w[y + a, x + b] = False; st.append((y + a, x + b))
        for _ in range(n * m // 7):  # not only one way to every place
            y, x = r.randrange(1, n - 1), r.randrange(1, m - 1)
            if (y + x) % 2: w[y, x] = False
        s.walls = w; e = g - 3; s.me.w = s.me.h = e; s.me.look = s.fig(s.mine, e, e); s.free = [(y, x) for y in range(n) for x in range(m) if not w[y, x]]; y, x = r.choice(s.free); s.at = lambda y, x: (s.ox + (x + .5) * g, s.oy + (y + .5) * g); s.me.x, s.me.y = s.at(y, x); s.keeps = r.random() < .5; s.head = (0, 0); s.want = (0, 0); d = max(4, g // 4); dot = [(np.full((d, d, 3), s.kindc, np.uint8), np.ones((d, d), bool))] * 2; s.dot = dot; s.dots(); e -= 1; s.badl = s.fig(s.badc, e, e); s.pace = min(s.pace, 130)
        for _ in range(r.randint(1, 3)): q = max((r.choice(s.free) for _ in range(12)), key=lambda c: abs(c[0] - y) + abs(c[1] - x)); a, b = s.at(*q); s.things.append(Thing('foe', a, b, e, e, s.badl, to=q, was=q, first=q, v=s.pace * r.uniform(.45, .75)))
    def dots(s): d = len(s.dot[0][1]); s.things += [Thing('good', *s.at(y, x), d, d, s.dot) for y, x in s.free if math.hypot(s.at(y, x)[0] - s.me.x, s.at(y, x)[1] - s.me.y) > s.grid]
    def step_maze(s, dt):
        g = s.grid; m = s.me; cell = lambda o: (int((o.y - s.oy) // g), int((o.x - s.ox) // g)); y, x = cell(m); cx, cy = s.at(y, x); held = [s.arrows[k] for k in s.down if k in s.arrows]
        if held: s.want = held[0] if len(held) == 1 or s.head not in held else next(h for h in held if h != s.head)
        elif not s.keeps: s.want = s.head = (0, 0)
        go_ = lambda d: d != (0, 0) and not s.walls[y + d[1], x + d[0]]; v = s.pace * dt
        if s.want != s.head and go_(s.want) and abs(m.x - cx) <= v + .3 + (9 if s.want[0] and not s.head[1] else 0) and abs(m.y - cy) <= v + .3 + (9 if s.want[1] and not s.head[0] else 0): m.x, m.y = (m.x, cy) if s.want[0] else (cx, m.y); s.head = s.want
        elif s.want == (-s.head[0], -s.head[1]): s.head = s.want
        ahead = go_(s.head)
        if s.head != (0, 0):
            nx, ny = m.x + s.head[0] * v, m.y + s.head[1] * v
            if not ahead: nx, ny = (min(nx, cx) if s.head[0] > 0 else max(nx, cx) if s.head[0] < 0 else nx), (min(ny, cy) if s.head[1] > 0 else max(ny, cy) if s.head[1] < 0 else ny)
            m.x, m.y = nx, ny
        for o in list(s.things):
            if o.kind == 'foe':
                a, b = s.at(*o.to); d = math.hypot(a - o.x, b - o.y); u = o.v * dt
                if d <= u: o.x, o.y = a, b; q = [(o.to[0] + i, o.to[1] + j) for i, j in ((0, 1), (1, 0), (0, -1), (-1, 0)) if not s.walls[o.to[0] + i, o.to[1] + j]]; q2 = [c for c in q if c != o.was] or q; o.was, o.to = o.to, s.r.choice(q2)
                else: o.x += (a - o.x) / d * u; o.y += (b - o.y) / d * u
            if o.hits(m, .7 if o.kind == 'foe' else 1):
                if o.kind == 'good': o.gone = True; s.win(1)
                else: s.die(); break
        if not any(o.kind == 'good' and not o.gone for o in s.things): s.dots()
    # ---- a row of them comes down, and shoots
    def make_shoot(s):
        s.me.y = s.y1 - s.size * .8; s.shot = [(np.full((8, 3, 3), s.mine, np.uint8), np.ones((8, 3), bool))] * 2; s.bomb = [(np.full((8, 4, 3), s.badc, np.uint8), np.ones((8, 4), bool))] * 2; s.dir = 1; s.row(); s.quickness = s.r.uniform(18, 45); s.ready = 0.0; s.reload = s.r.uniform(.25, .5); s.bombs = s.r.uniform(.6, 1.6); s.due = 1.0; s.shotv = s.r.uniform(200, 320)
    def row(s):
        h, w = s.bad[0][1].shape; n = min(8, s.W // (w * 2))
        for j in range(s.r.randint(2, 3)):
            for i in range(n): s.things.append(Thing('foe', w + i * w * 1.6, s.y0 + h + j * h * 1.5, w, h, s.bad))
    def taps(s, keys):
        if s.kind == 'flap' and s.fire in keys and s.dead_for <= 0: s.speed[1] = -s.jump
        if s.kind == 'blocks' and s.dead_for <= 0 and s.flash <= 0: [s.told_(k) for k in sorted(keys)]
    def step_shoot(s, dt):
        s.go(dt, 'x'); s.ready -= dt; s.due -= dt; foes = [o for o in s.things if o.kind == 'foe']
        if s.fire in s.down and s.ready <= 0: s.ready = s.reload; s.things.append(Thing('shot', s.me.x, s.me.y - s.me.h / 2 - 4, 3, 8, s.shot, 0, -s.shotv))
        if not foes: s.row(); return
        if any((o.x > s.W - o.w and s.dir > 0) or (o.x < o.w and s.dir < 0) for o in foes):
            s.dir *= -1
            for o in foes: o.y += 5
        if max(o.y for o in foes) > s.me.y - 2 * s.size:
            for o in foes: o.gone = True
            s.die(); return
        if s.due <= 0: s.due = s.bombs * s.r.uniform(.5, 1.5); o = s.r.choice(foes); s.things.append(Thing('bad', o.x, o.y + o.h, 4, 8, s.bomb, 0, s.r.uniform(90, 140)))
        for o in s.things:
            if o.kind == 'foe': o.x += s.dir * s.quickness * dt
            else: o.y += o.vy * dt
            if o.kind == 'shot':
                q = next((f for f in foes if not f.gone and o.hits(f, 1)), None)
                if q: q.gone = o.gone = True; s.win(10)
            if o.kind == 'bad' and o.hits(s.me): o.gone = True; s.die(); break
            if o.kind != 'foe' and not s.y0 + 4 < o.y < s.y1 - 4: o.gone = True
    # ---- a ball that must not get past
    def make_pong(s):
        s.up = s.r.random() < .4; a, b = s.r.randint(36, 56), 7; m = s.me; m.w, m.h = (a, b) if not s.up else (b, a); m.look = [(np.full((m.h, m.w, 3), s.mine, np.uint8), np.ones((m.h, m.w), bool))] * 2; m.x, m.y = (s.W / 2, s.y1 - 14) if not s.up else (14, (s.y0 + s.y1) / 2); d = s.r.randint(7, 11); yy, xx = np.mgrid[:d, :d]; s.ballm = [(np.full((d, d, 3), s.kindc, np.uint8), (yy - d / 2 + .5) ** 2 + (xx - d / 2 + .5) ** 2 < d * d / 4 + .5)] * 2; s.ballv = s.r.uniform(110, 190); s.serve()
    def serve(s): a = s.r.uniform(-.9, .9); v = s.ballv; d = len(s.ballm[0][1]); vx, vy = (math.sin(a) * v, -math.cos(a) * v) if not getattr(s, 'up', False) else (math.cos(a) * v, math.sin(a) * v); s.things = [o for o in s.things if o.kind != 'ball'] + [Thing('ball', s.W / 2, (s.y0 + s.y1) / 2, d, d, s.ballm, vx, vy)]
    def again(s):
        s.me.x, s.me.y = s.home; s.speed = [0.0, 0.0]; s.head = s.want = (0, 0)
        if s.kind in ('pong', 'bricks'): s.serve()
        elif s.kind == 'snake': s.make_snake(True)
        elif s.kind == 'blocks': s.make_blocks(True)
        elif s.kind == 'flap': s.things = []; s.due = 0
        elif s.kind == 'maze':  # everybody begins at home again
            for o in s.things:
                if o.kind == 'foe': o.to = o.was = o.first; o.x, o.y = s.at(*o.first)
        else: s.things = [o for o in s.things if o.kind in ('good', 'brick', 'foe') or math.hypot(o.x - s.me.x, o.y - s.me.y) > 4 * s.size]
    def fly(s, o, dt):
        up = getattr(s, 'up', False); o.x += o.vx * dt; o.y += o.vy * dt; m = s.me
        if o.x > s.W - o.w / 2 or o.x < o.w / 2 and not up: o.vx = -abs(o.vx) if o.x > s.W / 2 else abs(o.vx)
        if o.y < s.y0 + o.h / 2 or o.y > s.y1 - o.h / 2 and up: o.vy = -abs(o.vy) if o.y > s.H / 2 else abs(o.vy)
        if o.hits(m, 1) and (o.vx < 0 if up else o.vy > 0):
            e = (o.y - m.y) / (m.h / 2) if up else (o.x - m.x) / (m.w / 2); a = max(-1.05, min(1.05, e)) * 1.0; v = math.hypot(o.vx, o.vy); o.vx, o.vy = (math.cos(a) * v, math.sin(a) * v) if up else (math.sin(a) * v, -math.cos(a) * v); return True
        if o.x < -5 if up else o.y > s.y1: o.gone = True; s.die()
        return False
    def step_pong(s, dt):
        s.go(dt, 'y' if s.up else 'x')
        for o in s.things:
            if o.kind == 'ball' and s.fly(o, dt): s.win(1)
    def make_bricks(s): s.up = False; s.r.random(); s.make_pong(); s.up = False; m = s.me; m.w, m.h = max(m.w, m.h), 7; m.look = [(np.full((m.h, m.w, 3), s.mine, np.uint8), np.ones((m.h, m.w), bool))] * 2; m.x, m.y = s.W / 2, s.y1 - 14; s.wall_()
    def wall_(s):
        n = s.r.randint(7, 11); w = s.W // n; h = 11
        for j in range(4): c = [s.wallc, s.badc, s.kindc, s.wallc][j]; a = np.full((h - 2, w - 2, 3), c, np.uint8); s.things += [Thing('brick', (i + .5) * w, s.y0 + 26 + j * h, w - 2, h - 2, [(a, np.ones(a.shape[:2], bool))] * 2) for i in range(n)]
        s.serve()
    def step_bricks(s, dt):
        s.go(dt, 'x'); b = [o for o in s.things if o.kind == 'brick']
        if not b: s.wall_(); return
        for o in s.things:
            if o.kind == 'ball':
                s.fly(o, dt); q = next((x for x in b if not x.gone and o.hits(x, 1)), None)
                if q: q.gone = True; s.win(10); o.vy, o.vx = (-o.vy, o.vx) if abs(o.x - q.x) / q.w < abs(o.y - q.y) / q.h + .3 else (o.vy, -o.vx)
    # ---- over a road, from below to above
    def make_cross(s):
        n = s.r.randint(3, 5); g = (s.y1 - s.y0) / (n + 2); s.laneh = g; s.me.y = s.y1 - g / 2; s.lanes = []; s.steps = s.r.random() < .5
        for i in range(n): y = s.y0 + (i + 1.5) * g; v = s.r.uniform(35, 90) * s.r.choice((-1, 1)); w = s.r.randint(24, 46); q = s.fig(s.badc, w, int(min(g * .7, 22))); gap = s.r.uniform(2.6, 4) * w; s.lanes.append((y, v)); s.things += [Thing('foe', x, y, w, len(q[0][1]), q, v, 0) for x in np.arange(s.r.uniform(0, gap), s.W + w, gap)]
        s.pace = min(s.pace, 130); s.flag = Thing('goal', s.W / 2, s.y0 + g / 2, s.W, 8, [(np.full((8, s.W, 3), s.kindc, np.uint8), np.ones((8, s.W), bool))] * 2); s.things.append(s.flag)
    def step_cross(s, dt):
        s.go(dt)
        for o in s.things:
            if o.kind != 'foe': continue
            o.x += o.vx * dt; o.x = -o.w if o.x > s.W + o.w else s.W + o.w if o.x < -o.w else o.x
            if o.hits(s.me): s.die(); break
        if s.me.y < s.flag.y + 6: s.win(50); s.me.x, s.me.y = s.home
    # ---- a worm that grows
    def make_snake(s, again=False):
        g = s.grid = 16 if not again else s.grid; n, m = (s.y1 - s.y0) // g, s.W // g; s.ox, s.oy = (s.W - m * g) // 2, s.y0 + (s.y1 - s.y0 - n * g) // 2
        if not again: s.beat = s.r.uniform(.12, .2)
        w = np.zeros((n, m), bool); w[0] = w[-1] = True; w[:, 0] = w[:, -1] = True; s.walls = w; s.body = [(n // 2, m // 2 - i) for i in range(3)]; s.head = s.want = (1, 0); s.since = 0.0; one = lambda c: [(np.full((g - 2, g - 2, 3), c, np.uint8), np.ones((g - 2, g - 2), bool))] * 2; s.look_ = one(s.mine), one(tuple(int(.75 * v) for v in s.mine)), one(s.kindc); s.food = None; s.worm()
    def worm(s):
        n, m = s.walls.shape; at = lambda c: (s.ox + (c[1] + .5) * s.grid, s.oy + (c[0] + .5) * s.grid); g = s.grid - 2
        while s.food is None or s.food in s.body: s.food = s.r.randrange(1, n - 1), s.r.randrange(1, m - 1)
        s.me = Thing('me', *at(s.body[0]), g, g, s.look_[0]); s.things = [Thing('body', *at(c), g, g, s.look_[1]) for c in s.body[1:]] + [Thing('good', *at(s.food), g, g, s.look_[2])]
    def step_snake(s, dt):
        for k in s.down:
            if k in s.arrows and s.arrows[k] != (-s.head[0], -s.head[1]): s.want = s.arrows[k]
        s.since += dt
        if s.since < s.beat: return
        s.since -= s.beat; s.head = s.want; y, x = s.body[0]; c = y + s.head[1], x + s.head[0]
        if s.walls[c] or c in s.body[:-1]: s.die(); return
        s.body.insert(0, c)
        if c == s.food: s.food = None; s.win(10)
        else: s.body.pop()
        s.worm()
    # ---- it falls, and a key lifts it
    def make_flap(s): s.me.x = s.W * .25; s.fall = s.r.uniform(420, 620); s.jump = s.r.uniform(150, 190); s.gap = s.r.uniform(95, 120); s.due = 0.0; s.pipe = s.r.uniform(70, 100); s.speed = [0.0, 0.0]; s.passed = 0
    def step_flap(s, dt):
        s.speed[1] += s.fall * dt; m = s.me; m.y += s.speed[1] * dt; s.due -= dt
        if s.due <= 0:
            s.due = 2.2; c = s.r.uniform(s.y0 + s.gap * .7, s.y1 - s.gap * .7); w = 26
            for a, b in ((s.y0, c - s.gap / 2), (c + s.gap / 2, s.y1)): h = max(2, int(b - a)); s.things.append(Thing('bad', s.W + w, (a + b) / 2, w, h, [(np.full((h, w, 3), s.wallc, np.uint8), np.ones((h, w), bool))] * 2, -s.pipe, 0, top=a == s.y0))
        for o in s.things:
            was = o.x; o.x += o.vx * dt
            if o.hits(m, .95): s.die(); break
            if o.top and was >= m.x > o.x: s.win(1)
            if o.x < -40: o.gone = True
        if not s.y0 + m.h / 2 < m.y < s.y1 - m.h / 2 and s.dead_for <= 0: s.die()

    # ---- pieces of four cells fall into a well: a row that is full goes away
    FOUR = [np.array(q, bool) for q in ([[1, 1, 1, 1]], [[1, 1], [1, 1]], [[0, 1, 0], [1, 1, 1]], [[0, 1, 1], [1, 1, 0]], [[1, 1, 0], [0, 1, 1]], [[1, 0, 0], [1, 1, 1]], [[0, 0, 1], [1, 1, 1]])]
    def make_blocks(s, again=False):
        r = s.r
        if not again:
            s.high, s.wide = r.choice((18, 20, 20, 20, 22)), r.choice((10, 10, 10, 10, 10, 8, 12)); g = s.grid = min(r.randint(11, 20), (s.y1 - s.y0 - 8) // s.high); w, h = s.wide * g, s.high * g; s.ox = r.choice(((s.W - w) // 2, max(6, (s.W - w) // 5))); s.oy = s.y1 - h - r.randint(4, max(4, s.y1 - s.y0 - h - 4)); box = s.ground[s.oy:s.oy + h, s.ox:s.ox + w]; f = r.choice((0, 1, 2, 3)); light = s.back[0] > 100
            if f: s.ground[s.oy - f:s.oy + h + f, s.ox - f:s.ox + w + f] = s.wallc
            if s.seed % 2: s.less = random.Random(s.seed).uniform(max(.5, 6.6 / g), .97)
            how = r.choice(('own', 'stone', 'lines', 'same')); box[:] = s.back if how == 'same' else tuple(min(255, v + 25) if light else v // 3 for v in s.back)
            if how == 'lines': box[::g] = box[:, ::g] = tuple(int(v) + (-16 if light else 16) for v in box[1, 1])
            if how == 'stone': q = np.random.default_rng(s.seed).integers(-14, 15, (h // 7 + 2, w // 9 + 2, 1)); box[:] = np.clip(box.astype(int) + np.repeat(np.repeat(q, 7, 0), 9, 1)[3:h + 3, 2:w + 2] + (np.add.outer(np.arange(h), np.arange(w)) % 23 == 0)[..., None] * 16, 0, 255)
            one = r.random() < .25; hsv = __import__('colorsys').hsv_to_rgb; first = r.random(); tint = lambda i: tuple(int(255 * v) for v in hsv((first + i / 7) % 1, r.uniform(.5, 1), r.uniform(.3, .7) if light else r.uniform(.65, 1))); c = [tint(0 if one else i) for i in range(7)]; c = [c[0]] * 7 if one else c; style = r.choice(('flat', 'gap', 'bevel', 'bevel')); s.tiles_ = [s.tile(q, g, style) for q in c]; s.under = box.copy()
            s.beat = r.uniform(.35, .9); s.smooth = r.random() < .35; s.above = r.random() < .3; s.late_ = r.choice((0, .4)); s.shade_ = r.choice((None, None, None, 'faint', 'outline')); s.next_ = r.random() < .6; s.turns_ = r.choice((1, -1)); s.anchor = r.random() < .3; s.waits_ = r.choice((0, 0, .3)); s.first_, s.again_ = r.uniform(.17, .3), r.uniform(.04, .07); name = {v: k for k, v in s.arrows.items()}; s.left_, s.right_, up, s.soft = (name[v] for v in ((-1, 0), (1, 0), (0, -1), (0, 1))); s.turn_ = r.choice((up, up, up, 'x', 'z', 'space')); s.slam = 'space' if s.turn_ != 'space' and r.random() < .6 else up if s.turn_ != up and r.random() < .4 else None; s.rows_done = s.pieces_ = 0
        s.stack = np.full((s.high, s.wide), -1); s.flash = 0.0; s.held_ = {}; s.coming = r.randrange(7); s.spawn()
    @staticmethod
    def tile(c, g, style):
        a = np.full((g, g, 3), c, np.uint8); m = np.ones((g, g), bool); e = max(1, g // 8)
        if style == 'gap': m[-1] = m[:, -1] = False
        if style == 'bevel': a[:e] = a[:, :e] = [min(255, int(v * 1.35) + 20) for v in c]; a[-e:] = a[:, -e:] = [int(v * .55) for v in c]
        return a, m
    def spawn(s):
        s.which = s.coming; s.coming = s.r.randrange(7); s.shape = s.FOUR[s.which]; h, w = s.shape.shape; s.at_ = [1 - h if s.above else 0, (s.wide - w) // 2]; s.since = 0.0; s.rests = 0.0; s.pieces_ += 1
        if not s.fits(s.shape, *s.at_): s.die()
        s.show()
    def fits(s, q, y, x): return all(0 <= x + j < s.wide and y + i < s.high and (y + i < 0 or s.stack[y + i, x + j] < 0) for i, j in zip(*np.nonzero(q)))
    def told_(s, k):
        y, x = s.at_
        if k in (s.left_, s.right_): s.at_[1] += s.fits(s.shape, y, d := x + (1 if k == s.right_ else -1)) * (d - x); s.held_[k] = 0.0
        if k == s.turn_:
            q = np.rot90(s.shape, s.turns_); (h, w), (a, b) = s.shape.shape, q.shape; v, u = (y, x) if s.anchor else (y + (h - a) // 2, x + (w - b) // 2)
            for d in (0, -1, 1):
                if s.fits(q, v, u + d): s.shape = q; s.at_ = [v, u + d]; break
        if k == s.slam:
            while s.fits(s.shape, s.at_[0] + 1, s.at_[1]): s.at_[0] += 1
            s.lock()
        s.show()
    def lock(s):
        for i, j in zip(*np.nonzero(s.shape)):
            if s.at_[0] + i >= 0: s.stack[s.at_[0] + i, s.at_[1] + j] = s.which
        full = (s.stack >= 0).all(1); s.shape = np.zeros((1, 1), bool); s.flash = 1e-6
        if full.any(): s.rows_done += int(full.sum()); s.win(10 * int(full.sum())); s.beat = max(.08, s.beat * .97); s.full = full; s.flash = max(1e-6, s.waits_)
        else: s.full = None
    def step_blocks(s, dt):
        if s.flash > 0:
            s.flash -= dt
            if s.flash <= 0:
                if s.full is not None: s.stack = np.concatenate([np.full((int(s.full.sum()), s.wide), -1), s.stack[~s.full]])
                s.spawn()
            s.show(); return
        for k in (s.left_, s.right_):
            if k in s.down and k in s.held_:
                s.held_[k] += dt
                if s.held_[k] > s.first_: t = s.held_[k] - s.again_; s.told_(k); s.held_[k] = t
        s.since += dt; beat = min(s.beat, .05) if s.soft in s.down else s.beat; y, x = s.at_
        if s.fits(s.shape, y + 1, x):
            s.rests = 0.0
            if s.since >= beat: s.since = 0.0; s.at_[0] += 1
        else:
            s.rests += dt
            if s.rests > max(s.late_, beat if not s.late_ else 0): s.lock()
        s.show()
    def picture_of(s, q, tile, g, faint=0.0, outline=False):
        a, m = tile; h, w = q.shape; big = np.zeros((h * g, w * g, 3), np.uint8); on = np.zeros((h * g, w * g), bool)
        for i, j in zip(*np.nonzero(q)):
            z = slice(i * g, i * g + g), slice(j * g, j * g + g); big[z] = a; on[z] = m
            if outline: on[z][2:-2, 2:-2] = False
        if faint: big = (big * faint + np.array(s.under[g // 2, g // 2]) * (1 - faint)).astype(np.uint8)
        return big, on
    def show(s):
        g = s.grid; H, W = s.high * g, s.wide * g; a, on = np.zeros((H, W, 3), np.uint8), np.zeros((H, W), bool); white = s.flash > 0 and s.full is not None and int(s.flash * 20) % 2
        def lay(q, tile, y, x, **how):  # what stands above the field is not to be seen
            b, m = s.picture_of(q, tile, g, **how); y, x = int(round(y * g)), int(x * g); c = max(0, -y); b, m = b[c:], m[c:]; y = max(0, y); h, w = m.shape; h = min(h, H - y)
            if h > 0: z = slice(y, y + h), slice(x, x + w); a[z][m[:h]] = b[:h][m[:h]]; on[z] |= m[:h]
        for k in range(7):
            if (s.stack == k).any(): lay(s.stack == k, s.tiles_[k], 0, 0)
        if white: q = np.repeat(s.full, g); a[q] = 255; on[q] = True
        if s.shape.any():
            y, x = s.at_; d = y
            while s.fits(s.shape, d + 1, x): d += 1
            if s.shade_ and d > y: lay(s.shape, s.tiles_[s.which], d, x, **({'faint': .3} if s.shade_ == 'faint' else {'outline': True}))
            lay(s.shape, s.tiles_[s.which], y + (min(1, s.since / s.beat) if s.smooth and d > y else 0), x)
        s.me = Thing('me', s.ox + W / 2, s.oy + H / 2, W, H, [(a, on)] * 2); s.things = []
        if s.next_ and s.ox + W + 4 * g + 12 < s.W: q = s.picture_of(s.FOUR[s.coming], s.tiles_[s.coming], g); s.things = [Thing('next', s.ox + W + 10 + q[1].shape[1] / 2, s.oy + 3 * g, q[1].shape[1], q[1].shape[0], [q] * 2)]

def sheet(pics, wide=5):  # some of its pictures side by side
    h, w = pics[0].shape[:2]; o = Image.new('RGB', (w * wide + 4 * wide, (h + 4) * ((len(pics) + wide - 1) // wide)), (90, 90, 90))
    for i, p in enumerate(pics): o.paste(Image.fromarray(np.ascontiguousarray(p)), (i % wide * (w + 4), i // wide * (h + 4)))
    return o
if __name__ == '__main__':
    import sys
    pics = []
    for i, k in enumerate(KINDS):
        w = World(100 + i, k); r = random.Random(1)
        for _ in range(12): w.hold(r.choice([*w.arrows, w.fire])); w.run(.3)
        pics.append(w.look()); print(k, w.W, w.H, w.score, w.deaths)
    H, W = max(p.shape[0] for p in pics), max(p.shape[1] for p in pics); sheet([np.pad(p, ((0, H - p.shape[0]), (0, W - p.shape[1]), (0, 0))) for p in pics]).save(sys.argv[1])
