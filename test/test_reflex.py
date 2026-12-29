"""The two quick players (pc_reflex) in made-up games: a paddle in the pong and the bricks of test/worlds.py, with the pointer and with keys, and a runner in a small game of its own. Beside them somebody who does nothing.
  python3 test/test_reflex.py [-v] [snake pong ..]"""
import os, random, sys, time; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
import math, numpy as np, worlds, pc_reflex as X
VERBOSE = '-v' in sys.argv; bad = []
def check(ok, name, more=''): ok or bad.append(name); print('ok  ' if ok else 'BAD ', name, more if VERBOSE or not ok else '')
class Over(Exception): pass
class Tools:  # its thinking costs time in the made-up world as well
    def __init__(s, w, secs): s.w, s.end = w, secs
    def look(s):
        s.w.run(.008)
        if s.w.t > s.end: raise Over
        return s.w.look()
    def hold(s, k): s.w.hold(k)
    def point(s, x, y): s.w.point(x, y)
    def click(s, x, y): pass
    def now(s): return s.w.t
    def wait(s, d):
        s.w.run(max(d, .003))
        if s.w.t > s.end: raise Over
class Large(Tools):  # the same game three times as large, as they are on a screen. In the middle hangs a net, and its dashes look just like the ball
    def look(s):
        p = super().look(); q = np.repeat(np.repeat(np.asarray(p), 3, 0), 3, 1).view(worlds.Pic); q.at = p.at
        if s.w.kind == 'pong':
            z = s.w.ballm[0][0]; d = 3 * len(z); up = getattr(s.w, 'up', False); m = q.shape[1 if up else 0] // 2
            for a in range(d, q.shape[0 if up else 1] - d, 2 * d): (q[a:a + d, m - d // 2:m + d // 2] if up else q[m - d // 2:m + d // 2, a:a + d])[:] = z[len(z) // 2, len(z) // 2]
        return q
    def point(s, x, y): super().point(x / 3, y / 3)
def paddle(kind, seed, secs=45, large=False):
    w = worlds.World(seed, kind); w.run(.3); me = X.Paddle((Large if large else Tools)(w, secs))
    try: me.play()
    except Over: pass
    z = worlds.World(seed, kind); z.run(secs); return me, w, z
class Track:
    """Something runs, things come: blocks of all sizes on the ground, faster and faster. It knows two keys."""
    def __init__(s, seed, birds=False):
        r = s.r = random.Random(seed); s.W, s.H = 600, 150; s.t = 0.0; s.y = s.vy = 0.0; s.g = r.uniform(1500, 2600); s.j = r.uniform(1.0, 1.15) * (2 * s.g * r.uniform(75, 90)) ** .5; s.v = r.uniform(240, 380); s.v0 = s.v; s.things = []; s.due = 1.2; s.dead = 0; s.runs = []; s.born = 0.0; s.keys = set(); s.waiting = []; s.over = -1.0; s.birds = birds; s.low = False; s.pic = None; s.clouds = [[r.uniform(0, 600), r.uniform(10, 50)] for _ in range(3)]
    def run(s, secs):
        end = s.t + secs
        while s.t < end - 1e-9: d = min(1 / 120, end - s.t); s.step(d)
    def hold(s, keys): s.waiting.append((s.t + .02, {k for k in keys.split('+') if k}))
    def point(s, x, y): pass
    def step(s, d):
        s.t += d
        while s.waiting and s.waiting[0][0] <= s.t:
            _, k = s.waiting.pop(0); new = k - s.keys; s.keys = k
            if s.over > 0:
                if new & {'space', 'enter'} and s.t - s.over > .5: s.over = -1.0; s.things = []; s.v = s.v0; s.y = s.vy = 0.0; s.due = 1.0; s.born = s.t
            elif 'space' in new and s.y == 0: s.vy = s.j
        if s.over > 0: return s.draw()
        s.low = 'down' in s.keys and s.y == 0; s.v += 6 * d; s.vy -= s.g * d * (s.y > 0 or s.vy > 0); s.y = max(0.0, s.y + s.vy * d); s.vy = 0.0 if s.y == 0 else s.vy
        for c in s.clouds: c[0] = (c[0] - 30 * d) % 640
        s.due -= d
        if s.due < 0: bird = s.birds and s.r.random() < .35; w = s.r.choice((15, 25, 34, 50)); s.things.append([620.0, 40 if bird else w, 22 if bird else s.r.choice((30, 36, 45)), 34 if bird else 0]); s.due = s.r.uniform(.95, 2.0) * max(.75, 330 / s.v)
        for o in s.things: o[0] -= s.v * d
        s.things = [o for o in s.things if o[0] > -60]; tall = 24 if s.low else 44
        if any(o[0] < 50 + 36 and o[0] + o[1] > 50 + 6 and s.y < o[3] + o[2] - 4 and s.y + tall > o[3] + 3 for o in s.things): s.dead += 1; s.runs.append(s.t - s.born); s.over = s.t
        s.draw()
    def draw(s):
        if s.pic is not None and s.t - s.pic.at < 1 / 60: return
        p = np.full((s.H, s.W, 3), 247, np.uint8); base = 135
        for x, y in s.clouds: p[int(y):int(y) + 8, max(0, int(x)):int(x) + 40] = 215
        p[base:base + 1] = 83; tall = 24 if s.low else 44; y = int(base - s.y); p[max(0, y - tall):y, 50:90 if not s.low else 104] = 83; p[max(0, y - tall):max(0, y - tall + 6), 50:60] = 247
        for x, w, h, up in s.things: p[base - up - h:base - up, max(0, int(x)):max(0, int(x + w))] = 83
        p = p.view(worlds.Pic); p.at = s.t; s.pic = p
    def look(s): return s.pic
def runner(seed, secs=60, birds=False):
    w = Track(seed, birds); w.run(.1); me = X.Runner(Tools(w, secs), (70, 115), 'space', 'down' if birds else '')
    try: me.play()
    except Over: pass
    return me, w
class Garden:
    """A line that goes from cell to cell over a field without walls: the edge ends it. What there is to eat has the colour of the line, and turns round. It begins after a title that blinks, with a click or a key, and counts down first."""
    def __init__(s, seed, g=26, n=(15, 21), beat=.16):
        r = s.r = random.Random(seed); s.g, (s.n, s.m), s.beat = g, n, beat; s.W, s.H = g * s.m + 4, g * s.n + 4; s.t = 0.0; s.bare = r.choice(((170, 200, 105), (24, 26, 40), (236, 230, 214))); s.ink = r.choice(((40, 50, 28), (60, 40, 90))) if sum(s.bare) > 300 else (214, 220, 160); s.score = s.deaths = s.best = 0; s.state = 'title'; s.since = 0.0; s.keys = set(); s.pic = None; s.queue = []; s.last = 0.0
        s.shade = np.full((s.H, s.W, 3), s.bare, np.float32); y, x = np.mgrid[0:s.H, 0:s.W]; e = np.minimum(np.minimum(x, s.W - 1 - x), np.minimum(y, s.H - 1 - y)); s.shade *= np.clip(.88 + e / 400, 0, 1)[..., None]
    def begin(s): s.state = 'count'; s.since = s.t
    def start(s): s.body = [(s.m // 2, 2), (s.m // 2, 1)]; s.way = s.want = (0, 1); s.state = 'plays'; s.last = s.t; s.put(); s.born = s.t
    def put(s):
        while True:
            s.food = s.r.randrange(s.m), s.r.randrange(s.n)
            if s.food not in s.body: return
    def key(s, k):
        if s.state == 'title' and s.t - s.since > .4 and k in ('space', 'enter'): s.begin()
        w = {'left': (-1, 0), 'right': (1, 0), 'up': (0, -1), 'down': (0, 1)}.get(k)
        if w and s.state == 'plays' and (w[0] + s.way[0], w[1] + s.way[1]) != (0, 0): s.want = w
    def run(s, d):
        end = s.t + d
        while s.t < end - 1e-9:
            s.t = min(end, s.t + 1 / 60)
            if s.state == 'count' and s.t - s.since > 1.5: s.start()
            if s.state == 'over' and s.t - s.since > 2: s.state = 'title'; s.since = s.t
            if s.state == 'plays' and s.t - s.last >= s.beat:
                s.last += s.beat; s.way = s.want; u = s.body[0][0] + s.way[0], s.body[0][1] + s.way[1]
                if not (0 <= u[0] < s.m and 0 <= u[1] < s.n) or u in s.body[:-1]: s.deaths += 1; s.best = max(s.best, len(s.body)); s.state = 'over'; s.since = s.t
                else:
                    s.body.insert(0, u)
                    if u == s.food: s.score += 1; s.put()
                    else: s.body.pop()
    def draw(s):
        p = s.shade.copy(); g = s.g; ink = np.array(s.ink, np.float32)
        def cell(c, a=1.0): x, y = 2 + c[0] * g, 2 + c[1] * g; q = p[y:y + g, x:x + g]; q[1:-1, 1:-1] = q[1:-1, 1:-1] * (1 - a) + ink * a; q[0, 3:-3] = q[-1, 3:-3] = q[3:-3, 0] = q[3:-3, -1] = q[g // 2, 0] * (1 - a) + ink * a
        def bloom(cx, cy, r, a=1.0):  # five leaves that turn round
            y, x = np.mgrid[int(cy - r):int(cy + r) + 1, int(cx - r):int(cx + r) + 1]; z = np.hypot(x - cx, y - cy); f = np.arctan2(y - cy, x - cx) + 1.6 * s.t; m = (z < r * (.62 + .36 * np.cos(4 * f))) & (z > r * .18); y, x = y[m], x[m]; ok = (y >= 0) & (y < s.H) & (x >= 0) & (x < s.W); p[y[ok], x[ok]] = p[y[ok], x[ok]] * (1 - a) + ink * a
        if s.state in ('plays', 'over'):
            a = 1.0 if s.state == 'plays' else .3
            for c in s.body: cell(c, a)
            bloom(2 + (s.food[0] + .5) * g, 2 + (s.food[1] + .5) * g, g * .5, a)
        if s.state == 'over': p[int(.3 * s.H):int(.45 * s.H), int(.25 * s.W):int(.75 * s.W)] = ink
        if s.state == 'title': bloom(60, 60, 13); bloom(s.W - 60, 60, 13); p[90:120, 120:s.W - 120:9] = ink; p[90:120, 121:s.W - 120:9] = ink
        if s.state == 'count': i = int((s.t - s.since) / .5); p[int(.35 * s.H):int(.65 * s.H), int(.45 * s.W) - 10 * i:int(.5 * s.W) + 14 * i] = ink
        p = p.astype(np.uint8).view(worlds.Pic); p.at = s.t; s.pic = p
class Late(Tools):  # what is seen of it is two pictures old, and it asks for a click or a key first
    def __init__(s, w, secs): super().__init__(w, secs); s.down = ''; s.old = []
    def look(s):
        s.wait(.012); s.w.draw(); s.old.append(s.w.pic); del s.old[:-4]; return s.old[-3] if len(s.old) > 2 else s.old[0]
    def hold(s, k):
        if k and k != s.down: s.w.key(k)
        s.down = k
    def click(s, x, y): s.w.state == 'title' and s.w.begin()
    def again(s): return s.w.state == 'title' and (s.w.begin() or True)
class Vast(Late):  # over a whole page, three times as large
    def look(s): p = super().look(); q = np.repeat(np.repeat(np.asarray(p), 3, 0), 3, 1).view(worlds.Pic); q.at = p.at; return q
def garden(seed, secs=45, vast=False):
    w = Garden(seed, beat=(.16, .16, .12, .09, .075, .14)[seed - 1]); me = X.Snake((Vast if vast else Late)(w, secs))
    try: me.play()
    except Over: pass
    return me, w
def snake(seed, secs=60):
    w = worlds.World(seed, 'snake'); w.run(.3); me = X.Snake(Tools(w, secs), ' '.join(w.arrows))
    try: me.play()
    except Over: pass
    z = worlds.World(seed, 'snake'); z.run(secs); return me, w, z
def one(job):
    kind, seed = job
    if kind.startswith('garden'): me, w = garden(seed, 15 if kind.endswith('+') else 45, kind.endswith('+')); return kind, seed, (w.score, w.deaths, 0, 0), me.state() + ' | ' + '; '.join(x for _, x in me.log[:5])
    if kind == 'snake': me, w, z = snake(seed); return kind, seed, (w.score, w.deaths, z.score, z.deaths), me.state() + ' | ' + '; '.join(x for _, x in me.log[:5])
    if kind in worlds.KINDS or kind.endswith(('@', '+')): me, w, z = paddle(kind.rstrip('+'), seed, 20 if kind.endswith('+') else 45, kind.endswith('+')); return kind, seed, (w.score, w.deaths, z.score, z.deaths), me.state() + ' | ' + '; '.join(x for _, x in me.log[:5])
    me, w = runner(seed, 60, kind == 'birds'); return kind, seed, (max([*w.runs, w.t - w.born]), w.dead, 0, 0), me.state() + ' | ' + '; '.join(x for _, x in me.log[:4])
if __name__ == '__main__':
    import multiprocessing as P
    t0 = time.time(); names = {'pong@': 'pong with the pointer', 'pong': 'pong with keys', 'bricks@': 'bricks with the pointer', 'bricks': 'bricks with keys', 'pong+': 'pong on a large screen', 'bricks+': 'bricks on a large screen', 'blocks_': 'a runner over blocks', 'birds': 'a runner over blocks and under what flies', 'snake': 'a snake', 'garden': 'a snake whose food looks like itself and turns round', 'garden+': 'the same over a whole page'}; rows = {}
    only = [x for x in sys.argv[1:] if x in names]; names = {k: v for k, v in names.items() if not only or k in only}
    with P.Pool(min(10, P.cpu_count()), worlds.ends_with_it) as pool:
        for kind, seed, r, said in pool.imap(one, [(k, i) for k in names for i in range(1, 4 if k.endswith('+') or os.environ.get('CI') else 7)]): rows.setdefault(kind, []).append(r); VERBOSE and print(f'    {kind:8} {seed}: {r[0]:.0f}, {r[1]} lost; nobody: {r[2]}, {r[3]} | {said}')
    # what counts is how few balls are lost. The bricks only show that it plays: somebody who loses every ball gets more of them, because each new ball flies straight into the wall
    for k, q in rows.items():
        got = np.mean(q, 0)
        if k in ('blocks_', 'birds'): longest = [r[0] for r in q]; check(np.median(longest) > 25 and min(longest) > 8, names[k], f'longest runs {[round(x) for x in longest]} s of 60')
        elif k == 'garden+': check(got[0] > 4 and got[1] < 1, names[k], f'{got[0]:.1f} eaten and {got[1]:.1f} times ended in 15 s')
        elif k.endswith('+'): check(got[1] < 1.4 and got[3] > 2, names[k], f'{got[0]:.1f} points and {got[1]:.1f} lost in 20 s; nobody there: {got[2]:.1f} and {got[3]:.1f}')
        elif k in ('snake', 'garden'): check(got[0] > 12 and got[1] < 3, names[k], f'{got[0]:.1f} eaten and {got[1]:.1f} times ended in a minute')
        else: check(got[1] < 1.5 and got[3] > 5 and got[0] > (5 if 'pong' in k else 40), names[k], f'{got[0]:.1f} points and {got[1]:.1f} lost in 45 s; nobody there: {got[2]:.1f} and {got[3]:.1f}')
    print(f'({time.time() - t0:.0f} s)', '\nFAILED: ' + ', '.join(bad) if bad else '\nall passed'); sys.exit(bool(bad))
