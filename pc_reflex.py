"""Two ready-made players for games in which nothing has to be thought over, only to be quick: a paddle that has to be where the ball comes, and a figure that runs by itself and has to jump at the right moment.
Somebody who sees the picture says which one is the figure. How it is moved, what the ball is, how fast everything goes and how long a leap takes they find out by themselves, in the first second or two.

  Paddle(tools, me, ball=None, by='', seen=None) ME, BALL: a place (x, y) in the picture where it is. BY: 'mouse', 'left right', 'w s', or '' to find out
  Runner(tools, me, jump='space', duck='', seen=None)   what comes towards it is leapt over, or passed under
  SEEN: the picture from which the place was read. Everything has gone on since then

TOOLS: look() the newest picture (rows, columns, 3) with .at, when it was taken; point(x, y) puts the pointer there, in points of that picture; hold(keys) holds exactly these; now(); wait(secs).
.play() goes on until somebody stops it. .log what has happened, .state() how it stands, .pics what it has seen lately."""
import collections, math
import numpy as np

_n = np.arange(256, dtype=np.int16)
def off(a, b):  # how far each point is from a colour, or from another picture
    a, b = np.asarray(a), np.asarray(b)
    if a.ndim == 1: return float(np.abs(a.astype(float) - b).max())
    if b.ndim > 1: return np.abs(a.astype(np.int16) - b.astype(np.int16)).max(-1)
    x, y, z = (np.abs(_n - int(round(float(v)))).astype(np.uint8) for v in b); return np.maximum(np.maximum(x[a[..., 0]], y[a[..., 1]]), z[a[..., 2]])
def ground_of(p):  # the colour there is most of
    q = (np.asarray(p)[::3, ::3, :3] >> 3).reshape(-1, 3).astype(np.int32); c = (q[:, 0] << 10) | (q[:, 1] << 5) | q[:, 2]; b = int(np.bincount(c, minlength=32768).argmax()); m = c == b; return np.median(np.asarray(p)[::3, ::3, :3].reshape(-1, 3)[m], 0)
def runs(m, least=1, gap=0):  # where a row of True and False is True: [(from, to)]. GAP: over holes of so many
    d = np.diff(np.concatenate([[0], np.asarray(m, np.int8), [0]])); a, b = np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]; out = []
    for x, y in zip(a, b):
        if out and x - out[-1][1] <= gap: out[-1][1] = int(y)
        else: out.append([int(x), int(y)])
    return [(x, y) for x, y in out if y - x >= least]
def piece(m, x, y, reach=9):  # what hangs together around a point: (left, top, right, bottom), None when nothing is near
    from pc_mind import parts
    H, W = m.shape; l0, t0 = max(0, x - 400), max(0, y - 400); z = m[t0:y + 400, l0:x + 400]; L, l, t, r, b, n = parts(z, 1); X, Y = x - l0, y - t0
    near = L[max(0, Y - reach):Y + reach + 1, max(0, X - reach):X + reach + 1]; near = near[near >= 0]
    if not near.size: return None
    i = int(L[Y, X]) if 0 <= Y < L.shape[0] and 0 <= X < L.shape[1] and L[Y, X] >= 0 else int(np.bincount(near).argmax()); return int(l[i]) + l0, int(t[i]) + t0, int(r[i]) + l0, int(b[i]) + t0
class Quick:
    """What both have in common."""
    def __init__(s, tools): s.t = tools; s.log = []; s.pics = collections.deque(maxlen=240); s.t0 = tools.now(); s.held = ''; s.rounds = 0; s.shot = 0; s.moved_ = tools.now(); s.last = None; s.took = 0.0; s.woke = []
    def say(s, x): s.log.append((round(s.t.now() - s.t0, 1), x))
    def hold(s, keys):
        if keys != s.held: s.held = keys; s.t.hold(keys)
    def tap(s, key, secs=.06): s.t.hold(key); s.t.wait(secs); s.t.hold(''); s.held = ''
    def look(s):
        for _ in range(60):  # the next one, not the same once more
            p = s.t.look()
            if s.last is None or p.at > s.last.at or p.shape != s.last.shape: break
            s.t.wait(.002)
        n = s.t.now(); same = s.last is not None and s.last.shape == p.shape and not (off(np.asarray(p)[::4, ::4], np.asarray(s.last)[::4, ::4]) > 24).any(); s.moved_ = s.moved_ if same else n; s.took = .9 * s.took + .1 * (p.at - s.last.at if s.last is not None else .03); s.last = p; s.rounds += 1
        if s.rounds % 12 == 0: k = max(1, max(p.shape[:2]) // 320); s.pics.append((n, np.asarray(p)[::k, ::k].copy(), s.held, {}, None)); s.shot = len(s.pics)
        return p
    def first(s):  # the first pictures of a window may be black: nothing has come yet
        for _ in range(50):
            p = s.look(); q = np.asarray(p)[::8, ::8, :3]
            if int(q.max()) - int(q.min()) > 12: break
            s.t.wait(.04)
        return p
    def wake(s, keys, every=1.0):  # nothing goes on: what mostly begins it, one after the other
        n = s.t.now(); lately = [k for t, k in s.woke if t > s.moved_]
        if s.woke and n - s.woke[-1][0] < (every if len(lately) < 8 else 6): return False
        if len(lately) == 3 and hasattr(s.t, 'again'):  # these keys were not it: what stands there, as on every title
            s.woke.append((n, 'read')); s.say('it is over, or it asks something: ' + ('gone on by its words' if s.t.again() else 'no word there leads on')); s.held = ''; return True
        if len(lately) == 8: s.say('nothing moves any more. Look at it')
        k = keys[len(lately) % len(keys)]; s.woke.append((n, k)); s.say(f'nothing moves: {k}'); s.t.click(getattr(s.last, 'x', 0) + s.last.shape[1] // 2, getattr(s.last, 'y', 0) + s.last.shape[0] // 2) if k == 'click' else s.tap(k); return True

class Paddle(Quick):
    def __init__(s, tools, me, ball=None, by='', seen=None): super().__init__(tools); s.from_ = seen; s.at_me, s.at_ball, s.by = me, ball, by; s.hits = s.missed = 0; s.track = collections.deque(maxlen=9); s.walls = None; s.pos = None; s.goal = None; s.aside = 0.0; s.speed = 300.0; s.seen = tools.now(); s.look_ = None; s.still = {}
    def state(s): return f'{s.hits} times met, {s.missed} times missed; ' + (f'by {s.by}; ' if s.by else '') + f'{1 / max(s.took, .005):.0f} pictures a second'
    def play(s):
        p = s.first(); q = s.from_ if s.from_ is not None and s.from_.shape == p.shape else p; s.find_me(q); s.pos = s.me_now(p) or s.pos
        while True:
            p = s.look(); n = s.t.now(); s.pos = s.me_now(p) or s.pos
            if not s.by: s.find_way()
            b = s.ball_now(p); s.act(p, b)
            if n - s.moved_ > .8 or n - s.seen > 1.6: s.wake(('space', 'click', 'enter'))
            s.t.wait(.001)
    # ---- the paddle: a bar of one colour, on a line that it never leaves
    def find_me(s, p):
        x, y = map(int, s.at_me); H, W = p.shape[:2]; x, y = min(max(x, 0), W - 1), min(max(y, 0), H - 1); q = np.asarray(p)[..., :3]; g = ground_of(p); c = np.median(q[max(0, y - 1):y + 2, max(0, x - 1):x + 2].reshape(-1, 3), 0)
        if off(c, g) < 45:  # beside it, or it has gone on meanwhile, on its line: a bar, and no speck of the ground
            from pc_mind import parts
            L, l, t, r, u, n = parts(off(q, g) > 45, 0); w, h = r - l, u - t; big = np.maximum(w, h); ok = (big > 1.8 * np.minimum(w, h)) & (big > .035 * max(H, W)) & (big < .4 * max(H, W)) & (n > .5 * w * h)
            dx, dy = np.maximum(np.maximum(l - x, x - r), 0), np.maximum(np.maximum(t - y, y - u), 0); far = np.where(h > w, dy + 4.0 * dx, dx + 4.0 * dy); far[~ok] = 1e9; far[np.where(h > w, dx, dy) > 45] = 1e9
            if not len(far) or far.min() > 1e8: raise ValueError(f'nothing stands at {x},{y}: a place on the paddle itself is meant')
            i = int(far.argmin()); z = off(q[t[i]:u[i], l[i]:r[i]], g); Y, X = np.nonzero(z > .6 * z.max()); k = q[t[i]:u[i], l[i]:r[i]][Y, X] >> 4; v, m = np.unique(k, axis=0, return_counts=True); c = v[m.argmax()] * 16.0 + 8; Y, X = np.nonzero(off(q[t[i]:u[i], l[i]:r[i]], c) < 40); j = int(((Y - np.median(Y)) ** 2 + (X - np.median(X)) ** 2).argmin()); y, x = int(t[i] + Y[j]), int(l[i] + X[j])
        b = piece(off(q, c) < 48, x, y) or (x - 20, y - 4, x + 20, y + 4); w, h = b[2] - b[0], b[3] - b[1]
        s.c = c; s.g = g; s.ax = 0 if w >= h else 1; s.size = max(w, h); s.thick = max(3, min(w, h)); s.line = (b[1] + b[3]) / 2 if s.ax == 0 else (b[0] + b[2]) / 2; s.pos = (b[0] + b[2]) / 2 if s.ax == 0 else (b[1] + b[3]) / 2; s.long = W if s.ax == 0 else H; s.far = H if s.ax == 0 else W
        s.say(f'the paddle is {w}x{h}, and goes {"to the sides" if s.ax == 0 else "up and down"}')
        if s.at_ball:  # it looks as it did there
            x, y = min(max(int(s.at_ball[0]), 2), W - 3), min(max(int(s.at_ball[1]), 2), H - 3); s.at_ball = None; z = q[max(0, y - 12):y + 13, max(0, x - 12):x + 13]; d = off(z, g) if off(np.median(q[y - 1:y + 2, x - 1:x + 2].reshape(-1, 3), 0), g) < 40 else None
            if d is not None and (d > 40).any(): Y, X = np.nonzero(d > 40); i = int(((Y - min(y, 12)) ** 2 + (X - min(x, 12)) ** 2).argmin()); y, x = max(0, y - 12) + int(Y[i]), max(0, x - 12) + int(X[i])
            c = np.median(q[max(0, y - 1):y + 2, max(0, x - 1):x + 2].reshape(-1, 3), 0); b = piece(off(q, c) < 60, x, y, 3)
            if b and max(b[2] - b[0], b[3] - b[1]) < .12 * min(H, W): s.look_ = c, max(b[2] - b[0], b[3] - b[1]); s.say(f'the ball is {s.look_[1]} points wide')
    def band(s, p, wide=0):  # the strip in which it goes, as (along it, across, 3)
        a, b = max(0, int(s.line - s.thick / 2 - wide)), int(s.line + s.thick / 2 + wide) + 1; q = np.asarray(p)[..., :3]; return q[a:b].transpose(1, 0, 2) if s.ax == 0 else q[:, a:b]
    def me_now(s, p):
        m = (off(s.band(p), s.c) < 48).mean(1) > .5; r = runs(m, max(4, int(.45 * s.size)), 2)
        if not r: return None
        a, b = min(r, key=lambda r: abs((r[0] + r[1]) / 2 - s.pos) + 2 * abs(r[1] - r[0] - s.size)); s.size += .05 * (min(b - a, 1.6 * s.size) - s.size); return (a + b) / 2
    def other_one(s):  # a bar like mine at the opposite side: whoever looks at a picture may take the one of the other player for the own one
        q = np.asarray(s.last)[..., :3]; line = s.far - s.line; m = off(q, s.g) > 40; w = int(s.far * .12); a, b = max(0, int(line - w)), int(line + w) + 1; z = m[a:b].T if s.ax == 0 else m[:, a:b]; best = None
        from pc_mind import parts
        L, l, t, r, u, n = parts(z, 0)
        for i in range(len(l)):
            long_, wide = int(u[i] - t[i]), int(r[i] - l[i])
            if .6 * s.size < long_ < 1.7 * s.size and wide < .6 * long_ and n[i] > .7 * long_ * wide and (best is None or abs(long_ - s.size) < abs(best[1] - best[0] - s.size)): best = int(t[i]), int(u[i]), a + (l[i] + r[i]) / 2, wide
        if not best: return False
        t, u, line, wide = best; s.line, s.thick, s.size, s.pos = float(line), max(3, wide), u - t, (t + u) / 2; x, y = (int(s.pos), int(line)) if s.ax == 0 else (int(line), int(s.pos)); s.c = np.median(q[max(0, y - 1):y + 2, max(0, x - 1):x + 2].reshape(-1, 3), 0); return True
    def find_way(s):
        """What moves it: the pointer, or two keys."""
        def goes(do, secs=.32):  # how far it has gone after that
            a = s.pos; do(); end = s.t.now() + secs; far = 0
            while s.t.now() < end:
                s.pos = s.me_now(s.look()) or s.pos; far = s.pos - a if abs(s.pos - a) > abs(far) else far; s.t.wait(.002)
            return far
        def to(v): return lambda: s.t.point(*((v, s.line) if s.ax == 0 else (s.line, v)))
        for again in range(8):
            if again in (2, 5) and s.other_one(): s.say('it does not follow, so the one at the other side is tried')
            if s.t.now() - s.moved_ > .5: s.wake(('space', 'click', 'enter'), .3); s.t.wait(.25)
            v = .25 * s.long if s.pos > .5 * s.long else .75 * s.long; d = goes(to(v))
            if abs(s.pos - v) < .2 * s.long and abs(d) > .1 * s.long: s.by = 'mouse'; break
            for a, b in (('left', 'right'), ('a', 'd')) if s.ax == 0 else (('up', 'down'), ('w', 's')):
                more, less = (b, a) if s.pos < .5 * s.long else (a, b); d = goes(lambda: s.hold(more), .25); s.hold('')
                if abs(d) > 5 and (d > 0) == (more == b): s.by = f'{a} {b}'; s.speed = max(60.0, abs(d) / .2); break
            if s.by: break
        if not s.by: s.by = 'mouse'; s.say('it is not to be seen what moves it: the pointer is tried on')
        else: s.say(f'it follows {s.by}' + ('' if s.by == 'mouse' else f', about {s.speed:.0f} points a second'))
        s.seen = s.t.now()
    # ---- the ball: small, and it goes
    fixed = np.zeros((0, 2)); scan = -9.0, np.zeros((0, 2))
    def survey(s, p):  # what looks like the ball and stays where it is: the dashes of a net, bricks, digits
        if s.look_ is None or p.at - s.scan[0] < (.12 if s.scan[0] < 0 or not len(s.fixed) else .7): return
        was, s.track = s.track, collections.deque(maxlen=9); now = np.array([c[:2] for c in s.cells(p)]).reshape(-1, 2); s.track = was; old = s.scan[1]; s.scan = p.at, now
        if len(now) and len(old): s.fixed = now[(np.abs(now[:, None] - old[None]).max(2) < 1.6).any(1)]
        else: s.fixed = np.zeros((0, 2))
    def cells(s, p):  # everything that is not ground and small enough
        from pc_mind import parts
        q = np.asarray(p)[..., :3]; H, W = q.shape[:2]; x0 = y0 = 0; k = 1
        if s.track and p.at - s.track[-1][0] < .25:  # round where it must be by now: that is quick
            t, x, y = s.track[-1]; vx, vy = s.pace(); d = p.at - t; r = 45 + 1.6 * math.hypot(vx, vy) * d + 2 * (s.look_ or (0, 10))[1]; x0, y0 = int(min(max(0, x - r), W - 8)), int(min(max(0, y - r), H - 8)); q = q[y0:int(y + r) + 1, x0:int(x + r) + 1]
        elif s.look_ is not None and s.look_[1] > 7: k = max(1, min(H, W) // 220); q = q[::k, ::k]
        m = off(q, s.g) > 40 if s.look_ is None else off(q, s.look_[0]) < 60; a, b = max(0, int((s.line - s.thick / 2 - 1 - (x0 if s.ax else y0)) / k)), max(0, int((s.line + s.thick / 2 + 2 - (x0 if s.ax else y0)) / k)); o = y0 if s.ax else x0; u, v = max(0, int(((s.pos or 0) - s.size / 2 - 2 - o) / k)), max(0, int(((s.pos or 0) + s.size / 2 + 3 - o) / k))
        if s.ax == 0: m[a:b, u:v] = False
        else: m[u:v, a:b] = False
        L, l, t, r, b, n = parts(m, 0); l, r, t, b = l * k + x0, r * k + x0, t * k + y0, b * k + y0; w, h = r - l, b - t; most = max(10, .09 * min(H, W)); ok = (w <= most) & (h <= most) & (w >= 2) & (h >= 2) & (n * k * k > .4 * w * h)
        if s.look_ is not None: z = s.look_[1]; ok &= (np.maximum(w, h) < 1.9 * z + 3) & (np.maximum(w, h) > .4 * z - 1)
        i = np.nonzero(ok)[0]; return [((l[k] + r[k]) / 2, (t[k] + b[k]) / 2, max(int(w[k]), int(h[k])), int(n[k])) for k in i] if len(i) < 400 else []
    def ball_now(s, p):
        s.survey(p); n = p.at; q = [c for c in s.cells(p) if not len(s.fixed) or np.abs(s.fixed - c[:2]).max(1).min() > 1.8]; keys = {(round(x), round(y)) for x, y, *_ in q}; before = bool(s.still); s.still = {k: s.still.get(k, n) for k in keys}; free = [c for c in q if n - s.still[(round(c[0]), round(c[1]))] < .12]  # what has stood at one place is a digit, or a brick
        if s.track and n - s.track[-1][0] < .4:
            t, x, y = s.track[-1]; vx, vy = s.pace(); dt = n - t; c = min(free or q, key=lambda c: math.hypot(c[0] - x - vx * dt, c[1] - y - vy * dt), default=None)
            if c and math.hypot(c[0] - x - vx * dt, c[1] - y - vy * dt) < max(26, 1.3 * math.hypot(vx, vy) * dt + 14): return s.took_(p, n, c)
            if c and math.hypot(c[0] - x, c[1] - y) < max(30, 2.5 * math.hypot(vx, vy) * dt + 10): return s.took_(p, n, c)  # it has just been turned back
            return None
        s.track.clear(); s.cand = [z for z in getattr(s, 'cand', []) if n - z[-1][0] < .15]  # lost, or never seen: whatever small thing goes straight on is it
        for c in [c for c in q if before and s.still[(round(c[0]), round(c[1]))] == n]:  # what stood there in the picture before does not go anywhere: a letter is none, however many stand in a row
            z = next((z for z in s.cand if 1.5 < math.hypot(c[0] - z[-1][1], c[1] - z[-1][2]) < 60 and (len(z) < 2 or (c[0] - z[-1][1]) * (z[-1][1] - z[-2][1]) + (c[1] - z[-1][2]) * (z[-1][2] - z[-2][2]) > 0) and abs(c[2] - z[-1][3]) < 5), None)
            if z: z.append((n, c[0], c[1], c[2]))
            else: s.cand.append([(n, c[0], c[1], c[2])])
        z = max(s.cand, key=len, default=())
        if len(z) > 4: s.track.extend((t, x, y) for t, x, y, _ in z); s.cand = []; return s.took_(p, n, (z[-1][1], z[-1][2], z[-1][3], 0), False)
        s.cand = s.cand[-60:]; return None
    def took_(s, p, n, c, new=True):
        if s.look_ is None:
            x, y, z = int(c[0]), int(c[1]), c[2]; q = np.asarray(p)[max(0, y - 1):y + 2, max(0, x - 1):x + 2, :3].reshape(-1, 3); s.look_ = np.median(q, 0), z; s.say(f'the ball is {z} points wide')
            if off(s.look_[0], s.g) < 40: s.look_ = None
        if new:
            if s.track and n <= s.track[-1][0]: return s.track[-1]
            s.track.append((n, c[0], c[1]))
        s.seen = s.t.now(); return s.track[-1]
    def pace(s):  # points a second, since it was turned back the last time
        q = list(s.track)
        if len(q) < 2: return 0.0, 0.0
        a = q[-1]; b = q[-2]; dt = max(a[0] - b[0], 1e-3); vx, vy = (a[1] - b[1]) / dt, (a[2] - b[2]) / dt
        for c, d in zip(q[-2::-1], q[-3::-1]):
            e = max(c[0] - d[0], 1e-3); ux, uy = (c[1] - d[1]) / e, (c[2] - d[2]) / e; far = max(1.0, math.hypot(vx, vy))
            if math.hypot(ux - vx, uy - vy) > .45 * far: break
            dt = max(a[0] - d[0], 1e-3); vx, vy = (a[1] - d[1]) / dt, (a[2] - d[2]) / dt
        return vx, vy
    def act(s, p, b):
        if b is None:
            if s.by != 'mouse': s.hold('')
            return
        n, x, y = b; vx, vy = s.pace(); u, v, du, dv = (x, y, vx, vy) if s.ax == 0 else (y, x, vy, vx); r = (s.look_ or (0, 8))[1] / 2; lo, hi = s.walls or (r, s.long - r)
        if s.walls is None: s.walls = [r, s.long - r]
        q = list(s.track)
        if len(q) > 3:  # a wall is where it turned back
            z = [k[1 + s.ax] for k in q[-3:]]
            if z[1] == max(z) and z[1] > z[0] + 1 and z[1] > z[2] + 1 and z[1] > .7 * s.long: s.walls[1] = max(min(s.walls[1], z[1] + 4), z[1])
            if z[1] == min(z) and z[1] < z[0] - 1 and z[1] < z[2] - 1 and z[1] < .3 * s.long: s.walls[0] = min(max(s.walls[0], z[1] - 4), z[1])
            c = [k[2 - s.ax] for k in q[-3:]]; near = abs(c[1] - s.line) < s.thick / 2 + 3 * r + abs(dv) * .05
            if near and (c[1] - c[0]) * (c[2] - c[1]) < 0 and s.t.now() - getattr(s, 'met', -9) > .25: s.met = s.t.now(); s.hits += 1; s.aside = (.0, .3, -.3, .15, -.38, .38, -.15)[s.hits % 7]  # never the same way twice: so it gets everywhere
        side = 1 if s.line > s.far / 2 else -1; gone = (v - s.line) * side > s.thick / 2 + r
        if gone and s.t.now() - getattr(s, 'lost_', -9) > .8: s.lost_ = s.t.now(); s.missed += 1; s.say('missed'); s.track.clear()
        edge = s.line - side * (s.thick / 2 + r)
        if dv * side > 20 and not gone:
            t = max(0.0, (edge - v) / dv); z = u + du * t; w = max(hi - lo, 1); z = (z - lo) % (2 * w); goal = lo + (z if z <= w else 2 * w - z) + s.aside * s.size * (t > .12)
        else: goal = .5 * u + .5 * s.long / 2
        half = s.size / 2; goal = min(max(goal, half * .6), s.long - half * .6); s.goal = goal
        if s.by == 'mouse': s.t.point(*((goal, s.line) if s.ax == 0 else (s.line, goal))); return
        less, more = s.by.split(); d = goal - s.pos; stop = max(3.0, .1 * s.size, s.speed * .03); s.hold(more if d > stop else less if d < -stop else '')

class Runner(Quick):
    def __init__(s, tools, me, jump='space', duck='', seen=None): super().__init__(tools); s.from_ = seen; s.at_me, s.jump, s.duck = me, jump, duck; s.leaps = s.falls = 0; s.box = None; s.v = 0.0; s.flight = None; s.air = -9.0; s.seen_ = collections.deque(maxlen=14); s.side = 1; s.since = tools.now(); s.best = 0.0; s.shift = 0.0; s.tries = []; s.low = False; s.till = 0.0; s.up_at = s.rose = None; s.flights = collections.deque(maxlen=7)
    def state(s): return f'{s.leaps} leaps, {s.falls} times begun anew; longest run {max(s.best, s.t.now() - s.since):.0f} s; ' + (f'what comes goes {s.v:.0f} points a second, a leap takes {s.flight or 0:.2f} s; ' if s.v else '') + f'{1 / max(s.took, .005):.0f} pictures a second'
    def play(s):
        p = s.first(); s.find_me(s.from_ if s.from_ is not None and s.from_.shape == p.shape else p); s.flight = .55
        while True:
            p = s.look(); n = s.t.now()
            if n - s.moved_ > .7:
                s.up_at = None
                if n - s.since > 1.5: s.over(n)
                s.wake((s.jump, s.jump, 'enter', 'click'), .9); s.since = s.t.now(); s.seen_.clear(); continue
            s.measure(p, n); s.act(p, n); s.t.wait(.001)
    def find_me(s, p):
        x, y = map(int, s.at_me); H, W = p.shape[:2]; x, y = min(max(x, 0), W - 1), min(max(y, 0), H - 1); q = np.asarray(p)[..., :3]; s.g = ground_of(p); m = off(q, s.g) > 45; line = m.mean(1) > .55; z = m.copy(); z[line] = False; b = piece(z, x, y, 14)  # without the line it runs on, which would make it as wide as the field
        if not b or b[2] - b[0] > .4 * W: b = x - 20, y - 20, x + 20, y + 20
        s.box = list(b); s.w, s.h = b[2] - b[0], b[3] - b[1]; s.say(f'the figure is {s.w}x{s.h} at {b[0]},{b[1]}'); s.side = 1 if (b[0] + b[2]) / 2 < W / 2 else -1
        a = max(0, b[3] - max(4, s.h // 4)); i = np.nonzero(line[a:b[3] + 8])[0]; s.foot = a + int(i[0]) if len(i) else b[3] - 2  # where the ground begins that it runs on
    def height(s, p):  # how far above its place it is
        l, t, r, b = s.box; a = max(0, t - 5 * s.h); m = off(np.asarray(p)[a:s.foot, max(0, l + s.w // 4):r - s.w // 4, :3], s.g) > 45; rows = np.nonzero(m.mean(1) > .25)[0]; return t - (a + int(rows[0])) if len(rows) else s.h  # by its head: below its feet something may just be passing
    def measure(s, p, n):  # every leap tells how long they take, and when it is down again
        if s.up_at is None: return
        h = s.height(p)
        if h > .25 * s.h: s.rose = s.rose or n; s.down_ = None
        elif s.rose and n - s.rose > .1:
            f = n - s.up_at; s.up_at = None; s.air = n
            if .28 < f < 2: s.flights.append(f); s.flight = float(np.median(s.flights)); len(s.flights) == 1 and s.say(f'a leap takes {f:.2f} s')
        elif n - s.up_at > 1.6: s.up_at = None
    def ahead(s, p):  # the next thing in its way: (how far, how wide, how high its lower edge is above the ground, its height)
        l, t, r, b = s.box; more = int(.6 * s.w) if s.low else 0; q = np.asarray(p)[max(0, b - int(1.6 * s.h)):max(s.foot - max(2, s.h // 12), 1), :, :3]; q = q[:, r + 3 + more:] if s.side > 0 else q[:, :max(0, l - 3 - more)][:, ::-1]  # bent down it is longer: its own nose is nothing in its way
        if q.shape[1] < 20 or not q.shape[0]: return None
        g = np.median(q, 1, keepdims=True); m = off(q, g) > 45; near = m[-max(4, int(.95 * s.h)):]; c = near.sum(0) >= max(3, .13 * s.h); z = runs(c, 3, max(4, int(.55 * s.w)))
        if not z: return None
        a, e = z[0]; rows = np.nonzero(m[:, a:e].any(1))[0]; return a + more, e - a, m.shape[0] - int(rows[-1]) - 1, int(rows[-1] - rows[0] + 1)
    def act(s, p, n):
        z = s.ahead(p)
        if z:
            if s.seen_ and (p.at - s.seen_[-1][0] > .3 or z[0] > s.seen_[-1][1] + 6): s.seen_.clear()
            s.seen_.append((p.at, z[0]))
            if len(s.seen_) > 3 and (d := s.seen_[-1][0] - s.seen_[0][0]) > .04:
                v = (s.seen_[0][1] - s.seen_[-1][1]) / d
                if v > 40: s.v = v if not s.v else .75 * s.v + .25 * v
        up = n < s.air; flies = bool(z and s.v and s.duck and z[2] > .45 * s.h)
        if flies and not up and z[0] < .42 * s.v: s.hold(s.duck); s.low = True; s.till = n + (z[0] + z[1] + 1.8 * s.w) / s.v  # under it, until it has gone away behind the back as well
        if s.low and n < s.till and not (z and not flies and (z[0] + 3) / s.v < s.flight / 3): return
        if s.low: s.hold(''); s.low = False; return
        if not z or not s.v or flies: return
        far, wide, above, tall = z
        when = (far + 3 + min(wide, 3 * s.w) / 2 + s.w / 2) / s.v  # until its middle is below mine
        if up or when > s.flight / 2 + s.shift + .01: return
        s.t.hold(s.jump); s.t.wait(.07); s.t.hold(''); s.held = ''; s.leaps += 1; s.air = n + s.flight * 1.3; s.up_at, s.rose = n if abs(s.height(p)) < .12 * s.h else None, None; s.seen_.clear()  # measured only from the ground on
    def over(s, n):  # it has ended: whether a little earlier or later goes better is tried out
        run = s.moved_ - s.since; s.falls += 1; s.best = max(s.best, run); s.say(f'it ended after {run:.0f} s'); s.tries.append((run, s.shift))
        if len(s.tries) > 1: good = max(s.tries, key=lambda t: t[0])[1]; s.shift = good + (.0, .03, -.03, .015, -.015)[len(s.tries) % 5]
