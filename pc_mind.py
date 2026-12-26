"""The pupil: it learns a game that nobody has explained, while it plays it, in a few seconds.

It sees pictures and may press keys, nothing else. First it watches for a moment, then it presses the keys one after the other and sees what answers to them: that is itself.
From then on it plays, and learns from what comes of it: what is gone after a touch and brings points is good, what costs a life is bad, what cannot be walked through is a wall.
Ten times in a second or more it thinks through several hundred ways to go on, each more than a second long, with everybody else going on as they do now, and takes the best.

  Mind(tools, keys='', good=(), bad=())   tools: look() the newest picture with .at, hold('left+space'), now(), wait(secs)
  .play(secs)                              learns and plays. .told() what it has found out, in words. .good and .bad: colours that somebody has named
Everything is measured in points of a picture that is at most WIDE points wide."""
import collections, math, re
import numpy as np
WIDE = 400
_w = np.clip(1 - np.abs(((np.arange(32) * 8 + 4) / 127.5)[:, None] - np.arange(3)), 0, 1).astype(np.float32)
SHADE = (_w[:, None, None, :, None, None] * _w[None, :, None, None, :, None] * _w[None, None, :, None, None, :]).reshape(32768, 27)  # for every colour, how much it is like each of 27 plain ones
def codes(q): q = q >> 3; return (q[..., 0].astype(np.int32) << 10) | (q[..., 1].astype(np.int32) << 5) | q[..., 2]
def sign(v): return int(v > 0) - int(v < 0)
def off(a, b): return np.abs(a.astype(np.int16) - b).max(2)

def parts(m, close=1):
    """What hangs together in a field of True and False: (the number of its part for each point, -1 for none; left, top, right, bottom, how many points: an array each). CLOSE: over gaps of so many points."""
    if close:
        m = m.copy()
        for _ in range(close): m[:, 1:] |= m[:, :-1].copy(); m[1:] |= m[:-1].copy()
    H, W = m.shape; z = np.zeros((H, W + 2), np.int8); z[:, 1:-1] = m; e = np.diff(z, axis=1); y, a = np.nonzero(e == 1); b = np.nonzero(e == -1)[1]; n = len(y); V = W + 2
    if not n: return np.full((H, W), -1, np.int32), *(np.zeros(0, np.int64) for _ in range(5))
    lo, hi = np.searchsorted(y * V + b, (y - 1) * V + a, 'left'), np.searchsorted(y * V + a, (y - 1) * V + b, 'right'); c = np.maximum(hi - lo, 0); i = np.repeat(np.arange(n), c); j = np.arange(int(c.sum())) - np.repeat(np.cumsum(c) - c, c) + np.repeat(lo, c); up = joined(np.arange(n), i, j)
    r, lab = np.unique(up, return_inverse=True); k = len(r); l, t, R, B = np.full(k, W), np.full(k, H), np.zeros(k, np.int64), np.zeros(k, np.int64); np.minimum.at(l, lab, a); np.minimum.at(t, lab, y); np.maximum.at(R, lab, b); np.maximum.at(B, lab, y + 1)
    f = np.zeros(H * V + 1, np.int32); np.add.at(f, y * V + a, lab + 1); np.add.at(f, y * V + b, -lab - 1); L = np.cumsum(f)[:-1].reshape(H, V)[:, :W] - 1; return L.astype(np.int32), l, t, R, B, np.bincount(lab, b - a, k).astype(np.int64)

def joined(up, i, j):  # numbers that belong together get the smallest one of them
    while len(i):
        p, q = up[i], up[j]; d = p != q
        if not d.any(): break
        i, j, p, q = i[d], j[d], p[d], q[d]; np.minimum.at(up, np.maximum(p, q), np.minimum(p, q))
        while True:
            z = up[up]
            if (z == up).all(): break
            up = z
    return up
def flow(b, tol=13):  # the picture in regions without an edge inside: a number for each point
    H, W = b.shape[:2]; q = b.astype(np.int16); new = np.ones((H, W), bool); new[:, 1:] = np.abs(np.diff(q, axis=1)).max(2) >= tol; run = np.cumsum(new.ravel()).reshape(H, W) - 1; v = np.abs(np.diff(q, axis=0)).max(2) < tol; a, c = run[:-1][v], run[1:][v]
    if len(a): k = np.ones(len(a), bool); k[1:] = (a[1:] != a[:-1]) | (c[1:] != c[:-1]); a, c = a[k], c[k]
    return joined(np.arange(int(run[-1, -1]) + 1), a, c)[run]
class Blob:
    __slots__ = 'x y w h n look'.split()
    def __init__(s, x, y, w, h, n, look): s.x, s.y, s.w, s.h, s.n, s.look = x, y, w, h, n, look
def blobs(m, code, least=5, close=1, weight=None):  # each part of the field, with its place and its colours. WEIGHT: how much each point counts for the colours
    L, l, t, r, b, _ = parts(m, close); k = len(l)
    if not k: return []
    q = L[m]; n = np.bincount(q, minlength=k); c = SHADE[code[m]]; g = n
    if weight is not None: e = weight[m].astype(np.float32) ** 3; c = c * e[:, None]; g = np.bincount(q, e, k)
    o = np.argsort(q, kind='stable'); at = np.concatenate([[0], np.cumsum(n)[:-1]]); look = np.add.reduceat(np.concatenate([c[o], np.zeros((1, 27), np.float32)]), np.minimum(at, len(o)), axis=0) / np.maximum(g, 1)[:, None]
    return [Blob((l[i] + r[i] - close) / 2, (t[i] + b[i] - close) / 2, max(1, int(r[i] - l[i]) - close), max(1, int(b[i] - t[i]) - close), int(n[i]), look[i]) for i in range(k) if n[i] >= least]
def unlike(a, b): return float(np.abs(a - b).sum()) / 2  # 0 the same colours, 1 quite others

class Kind:
    """All that look the same are of one kind, and what one of them does to me holds for all."""
    def __init__(s, n, b): s.n, s.look, s.w, s.h, s.seen, s.n_ = n, b.look.copy(), float(b.w), float(b.h), 1, float(b.n); s.good = s.bad = s.none = s.blocks = s.shot = 0.0; s.mine = s.missile = s.bounces = False; s.pace = 0.0; s.count = 0; s.goes = 0; s.named = 0; s.aim = 0.0; s.curious = False; s.large = False; s.sides = [collections.deque(maxlen=9) for _ in range(4)]; s.gone = [0] * 4; s.keep = 0; s.sizes = collections.deque(maxlen=60)
    def like(s, b, cut=False, whole=False):  # how much something differs from this kind. CUT: it stands at the edge, so that only a part of it is to be seen. WHOLE: it is no piece of something larger, for it has kept its size on its way
        part = cut or b.n < .5 * s.n_ and not whole; u, v = math.log(b.w / s.w), math.log(b.h / s.h); f = lambda z: (.35 * z if z > 0 else -.06 * z) if part else .35 * abs(z); return unlike(s.look, b.look) * (1.6 if part else 1) + min(f(u) + f(v), .9)
    def value(s):  # (what a touch is worth, how likely it is the end)
        if s.named: return (1.0, 0.0) if s.named > 0 else (0.0, 1.0)
        n = s.good + s.bad + s.none; g, b = s.guess(); w = .6
        if s.keep > s.bad: return 1.0, 0.0
        if n < .9 and s.goes >= .3 and s.curious: return .55, .0  # nobody knows yet: touch one
        return (s.good + w * g) / (n + w), (s.bad + w * b) / (n + w)
    def wall(s): return s.large and s.blocks > 0 and s.good <= s.blocks and s.bad < .4
    def guess(s):  # before anybody has touched one: what stands still and is small and is there many times is mostly good, what moves is mostly not
        if s.aim > .5: return 0.0, .95
        if s.large: return (.0, .05) if s.blocks else (.35, .05)
        if s.goes < .3: return (.75, .05) if s.count >= 3 else (.6, .15)
        return .45, .45
class Track:
    """One that moves, from picture to picture."""
    N = 0
    def __init__(s, t, b): Track.N += 1; s.n = Track.N; s.path = collections.deque([(t, b.x, b.y)], maxlen=60); s.all = [(t, b.x, b.y)]; s.b = b; s.t = s.born = t; s.vx = s.vy = 0.0; s.kind = None; s.votes = collections.Counter(); s.many = 1; s.touch = -9.0; s.w, s.h = b.w, b.h; s.from_ = b.x, b.y; s.still = t; s.beside = None; s.with_ = 0; s.mine = False; s.same = 0; s.whole = False; s.turned = None; s.beat = 0.0
    def at(s, t): d = min(t - s.t, .5); return s.path[-1][1] + s.vx * d, s.path[-1][2] + s.vy * d
    def add(s, t, b):
        if abs(b.x - s.path[-1][1]) + abs(b.y - s.path[-1][2]) > .6: s.still = t
        s.same = s.same + 1 if abs(b.w - s.b.w) < 2 and abs(b.h - s.b.h) < 2 else 0; was = s.vx, s.vy
        s.path.append((t, b.x, b.y)); s.all.append((t, b.x, b.y)); s.b = b; s.t = t; s.many += 1; s.w += .3 * (b.w - s.w); s.h += .3 * (b.h - s.h); q = [p for p in s.path if t - p[0] < .24][-7:]; v = s.slope(q)
        if len(q) > 3:
            z = s.slope(q[-3:])
            if math.hypot(z[0] - v[0], z[1] - v[1]) > 45 + .4 * math.hypot(*v): v = z; keep = q[-3:]; s.path.clear(); s.path.extend(keep)
        s.vx, s.vy = v
        for i in (0, 1):
            if was[i] * v[i] < 0 and min(abs(was[i]), abs(v[i])) > 25: s.turned = 2 * i + (was[i] > 0), max((p[1 + i] for p in list(s.all)[-6:]), key=lambda z: z * (was[i] > 0 or -1)), t  # it has turned round: on which side, and where
    @staticmethod
    def slope(q):
        if len(q) < 2: return 0.0, 0.0
        t = np.array(q); d = t[:, 0] - t[:, 0].mean(); n = float((d * d).sum())
        return (float((d * t[:, 1]).sum()) / n, float((d * t[:, 2]).sum()) / n) if n > 1e-9 else (0.0, 0.0)

class Body:
    """How I answer to the keys: which key takes me where and how fast, how long that takes to be seen, whether I glide, keep going, or fall and am lifted."""
    WAYS = {'left': (-1, 0), 'right': (1, 0), 'up': (0, -1), 'down': (0, 1), 'a': (-1, 0), 'd': (1, 0), 'w': (0, -1), 's': (0, 1)}
    MOUSE = {'mouse<': (-1, 0), 'mouse>': (1, 0), 'mouse^': (0, -1), 'mouse_': (0, 1)}  # no keys: the pointer goes on in this direction
    def __init__(s): s.keys = {}; s.delay, s.glide, s.way, s.fit = .08, 0.0, 'held', 0.0; s.rest = (0.0, 0.0); s.jump = None; s.w = s.h = 12.0; s.beat = 0.0
def answers(path, log, names, way='held', plain=True, delays=(.0, .03, .06, .09, .12, .16, .21), glides=(0.0, .06, .12, .25, .5)):
    """How the pace of something follows the keys. PATH: [(when, x, y)], LOG: [(when, the keys that were down from then on)]. Gives (how much of its movement the keys explain, delay, glide, {key: (points a second to the right, down)}, its pace without a key)."""
    p = np.array(path); keep = [0]
    for i in range(1, len(p)):  # stretches of a tenth of a second: a single point's worth of error does not count for much then
        if p[i, 0] - p[keep[-1], 0] > .055: keep.append(i)
    p = p[keep]
    if len(p) < 8: return None
    d = np.diff(p[:, 0]); ok = d < .3; a, b = p[:-1, 0][ok], p[1:, 0][ok]; v = (np.diff(p[:, 1:], axis=0) / d[:, None])[ok]
    if len(v) < 7: return None
    wild = np.abs(v).max(1) > 900; a, b, v = a[~wild], b[~wild], v[~wild]; t0, step = a[0] - 1.0, .01; T = np.arange(t0, b[-1] + .02, step); K = np.zeros((len(T), len(names)), np.float32); on = [k for k in log if k[0] < T[-1]]
    for (t, keys), nxt in zip(on, [*(q[0] for q in on[1:]), T[-1] + 1]):
        i, j = max(0, int(math.ceil((t - t0) / step))), max(0, int(math.ceil((nxt - t0) / step)))
        if way == 'held' or len(keys & set(names)): K[i:j if way == 'held' else None] = 0; K[i:j if way == 'held' else None, [names.index(k) for k in keys if k in names]] = 1
    total = float(((v - v.mean(0)) ** 2).sum())
    if total < 1: return None
    best = None
    for g in glides if way == 'held' else (0.0,):
        if g: q = np.exp(-np.arange(0, 4 * g, step) / g); q /= q.sum(); F = np.stack([np.convolve(K[:, i], q)[:len(T)] for i in range(len(names))], 1)
        else: F = K
        C = np.concatenate([np.zeros((1, len(names)), np.float32), np.cumsum(F, 0)])
        for e in delays:
            i, j = (np.clip(((z - e - t0) / step).astype(int), 0, len(T) - 1) for z in (a, b)); f = (C[j] - C[i]) / np.maximum(j - i, 1)[:, None]
            if plain:  # left is to the left, and as fast as right
                r = 0.0; way_ = np.array([Body.WAYS.get(k, (0, 0)) for k in names], np.float32); g_ = f @ way_; w2 = []
                for ax in (0, 1): y = g_[:, ax]; u = v[:, ax] - v[:, ax].mean(); y0 = y - y.mean(); k = max(0.0, float((y0 * u).sum()) / (float((y0 * y0).sum()) + .3)); w2.append(k); r += float(((u - k * y0) ** 2).sum())
                share = 1 - r / total; keys = {k: (w2[0] * q_[0], w2[1] * q_[1]) for k, q_ in ((k, Body.WAYS[k]) for k in names if k in Body.WAYS)}; rest = tuple(float((np.abs(g_[:, ax]) * (b - a)).sum()) for ax in (0, 1))  # for how long each axis was tried, as far as it was to be seen
            else: X = np.concatenate([f, np.ones((len(f), 1), np.float32)], 1); M = X.T @ X + .05 * np.eye(X.shape[1]); M[-1, -1] += .5; w = np.linalg.solve(M, X.T @ v); r = float(((v - X @ w) ** 2).sum()); share = 1 - r / total; keys = {k: (float(w[i, 0]), float(w[i, 1])) for i, k in enumerate(names)}; rest = float(w[-1, 0]), float(w[-1, 1])
            if best is None or share > best[0] + (.01 if g else 0): best = share, e, g, keys, rest
    return best

def stepped(path):
    """Many a figure stands, jumps on by a whole cell and stands again. Here as an even way, so that its pace can be compared with the keys: every jump is spread over the time until the next one. (the way, seconds from jump to jump: 0 for whatever moves evenly anyway)"""
    p = np.array(path, float)
    if len(p) < 8: return path, 0.0
    d = np.abs(np.diff(p[:, 1:], axis=0)).max(1); j = np.nonzero(d > 2.5)[0] + 1
    if len(j) < 4 or d[d <= 2.5].sum() > .2 * d.sum(): return path, 0.0
    gaps = np.diff(p[j, 0]); near = gaps[gaps < .7]; beat = float(np.median(near)) if len(near) > 2 else 0.0
    if beat < .07 or beat < 1.7 * float(np.median(np.diff(p[:, 0]))): return path, 0.0
    ends = np.minimum(p[j, 0] + beat, np.r_[p[j[1:], 0], 9e9]); T = np.r_[p[0, 0], np.stack([p[j, 0], ends], 1).ravel()]; Q = np.concatenate([p[:1, 1:], np.stack([p[j - 1, 1:], p[j, 1:]], 1).reshape(-1, 2)]); at = np.arange(p[0, 0], p[-1, 0] + 1e-6, .025)
    return list(zip(at.tolist(), np.interp(at, T, Q[:, 0]).tolist(), np.interp(at, T, Q[:, 1]).tolist())), beat

class Mind:
    TRY = ('right left right left up down up down', 'd a d a w s w s'); FIRE = 'space ctrl x z'.split(); AHEAD, STEP = 20, .065
    def __init__(s, tools, keys='', good=(), bad=(), wide=WIDE):
        s.t = tools; s.wide = wide; s.log = [(-99.0, frozenset())]; s.down = frozenset(); s.kinds = []; s.tracks = []; s.lost = []; s.me = None; s.body = Body(); s.base = None; s.at = -1.0; s.rounds = 0; s.says = []; s.script = []; s.stage = 0; s.hints = [tuple(good), tuple(bad)]; s.told_keys(keys)
        s.still = []; s.looked = -9.0; s.dirty = True; s.x = s.y = s.vx = s.vy = 0.0; s.seen = -9.0; s.deaths = 0; s.died = -9.0; s.contacts = collections.deque(maxlen=60); s.numbers = {}; s.score = None; s.gains = []; s.floor = None; s.trail = None; s.field = None; s.fire = None; s.shot = None; s.news = []; s.begun = None; s.known = None; s.goal = None; s.tried = {}; s.visited = {}; s.took = 0.0; s.doubt = {}; s.stuck = 0; s.single = False; s.snug = .8; s.bumps = collections.deque(maxlen=12); s.strips = {}; s.counts = []; s.limits = [collections.deque(maxlen=9) for _ in range(4)]; s.lab = None; s.laid = -9.0; s.deadly = None; s.beenat = None; s.vains = []; s.fresh = collections.deque(maxlen=500); s.moves = collections.deque(maxlen=40); s.film = collections.deque(maxlen=110); s.player = None
    def told_keys(s, keys):  # 'z c shift | ctrl': what may move me, and what may shoot, out of a manual. Without the line: somebody says that these are the keys, so they come first
        go, line, act = keys.partition('|'); q = go.split(); s.asked = q * 2 if len(q) < 5 else q; act = act.split(); s.FIRE = [*act, *(k for k in Mind.FIRE if k not in act)]; s.first = not line
    def say(s, *a): s.says.append((round(s.t.now() - s.begun, 1), ' '.join(map(str, a))))
    def press(s, *keys):
        q = frozenset(k for k in keys if k)
        if q != s.down:
            real = q - set(Body.MOUSE); real != s.down - set(Body.MOUSE) and s.t.hold('+'.join(sorted(s.means.get(k, k) for k in real))); s.down = q; s.log.append((s.t.now(), q))
    spot = None  # where the pointer is, when I follow it
    def carry(s, t):  # the pointer goes on in the direction that was chosen
        b = s.body; vx, vy = s.pace_of(s.down); dt = min(.08, t - s.carried); s.carried = t; x, y = s.spot
        for ax, me in ((0, s.x), (1, s.y)):  # it must not run away from me, nor into nothing
            if ax in b.axes and abs((x, y)[ax] - me - b.beside[ax]) > 45 + .15 * s.W and not s.gone_: x, y = (me + b.beside[0], y) if ax == 0 else (x, me + b.beside[1])
        x, y = min(max(x + vx * dt, 2), s.W - 3), min(max(y + vy * dt, 2), s.H - 3)
        if (x, y) != s.spot: s.spot = x, y; s.t.point(s.sides[1] + x * s.k, y * s.k)
    carried = 0.0
    def play(s, secs):
        end = s.t.now() + secs
        while s.t.now() < end: s.round()
        s.press()
    def round(s):
        if s.begun is None: s.begun = s.t.now(); s.plan_first()
        p = s.t.look()
        if p is None or p.at <= s.at:
            if s.player and s.player.todo and s.t.now() >= s.player.till: s.player.act(s.t.now())  # the keys that are left do not wait for the next picture
            if p is None or (now := s.t.now()) - s.at < .15: s.t.wait(.005); return False
            p = p.view(); p.at = now - .03  # nothing has moved since: it looks the same now. In a game that waits for a key there would be no next picture
        s.rounds += 1; s.see(p); s.learn(); s.act(); s.t.wait(.002); return True  # a pause every time: where every picture is new already, nobody else would ever have a turn, not even who wants to stop it

    # ---------------------------------------------------------------- seeing
    def see(s, p):
        P = s.all_ = np.asarray(p)[..., :3]
        if s.base is None or s.sides[0] != P.shape: s.sides = P.shape, *s.inner(P)
        elif s.sides[3] is not None and s.rounds % 25 == 0 and s.beside(P, *s.sides[1:4]) > s.sides[4] + .004: s.sides = P.shape, 0, P.shape[1], None, 0; s.base = None  # something is going on there after all
        P = s.whole = P[:, s.sides[1]:s.sides[2]]; k = s.k = max(1, math.ceil(max(P.shape[:2]) / s.wide)); q = P[k // 2::k, k // 2::k]; t = p.at; dt = t - s.at if s.at > 0 else 0.0; s.at = t; c = codes(q); s.q, s.c = q, c
        if s.base is None or s.base.shape != q.shape: s.base = q.copy(); s.last = q; s.age = np.full(q.shape[:2], 9.0, np.float32); s.basec = c.copy(); s.often(); s.H, s.W = q.shape[:2]; s.box = [0.0, 0.0, float(s.W), float(s.H)]; s.dirty = True; s.beenat = s.field = None; s.laid = -9.0; s.trail = np.zeros(q.shape[:2], bool) if s.known else None
        same = off(q, s.last) < 12; s.age = np.where(same, s.age + dt, 0); s.last = q
        if s.player: return
        if s.known is None and (not s.film or t - s.film[-1][0] > .07): s.film.append((t, q))
        far = off(q, s.base); d = far > 26
        if s.known is None or s.body.way == 'line': f = blobs(d & ~same, c, least=3, close=2, weight=far); s.moves.append(len(f)); s.fresh.append((t, f if len(f) < 40 else [], np.packbits(d[::2, ::2], axis=1)))
        if d.any():
            f = s.freq; g = (c >> 11 & 15) << 8 | (c >> 6 & 15) << 4 | (c >> 1 & 15); b = s.basec; h = (b >> 11 & 15) << 8 | (b >> 6 & 15) << 4 | (b >> 1 & 15); bare = d & (f[g] > 3 * f[h] + .002); old = d & (s.age > 1.3)
            if s.me and s.known: x, y, w, h_ = s.x, s.y, s.body.w * .75 + 2, s.body.h * .75 + 2; old[max(0, int(y - h_)):int(y + h_) + 1, max(0, int(x - w)):int(x + w) + 1] = False
            new = bare | old
            if new.any(): s.base[new] = q[new]; s.basec[new] = c[new]; d &= ~new; s.dirty = True
        if s.rounds % 40 == 1: s.often()
        s.mask = d; found = blobs(d, c, close=2); s.follow(t, found, dt)
        if s.dirty and t - s.looked > (.2 if s.known else .6): s.looked = t; s.dirty = False; s.lying()
    sides = (None, 0, 0, None, 0)
    @staticmethod
    def inner(P):  # a field in the middle of a wide window, with nothing at both sides of it: (from, to, the colour beside it, how much is there anyway). Only where a border goes straight down: what is merely dark there belongs to the field
        H, W = P.shape[:2]; z = P[int(.15 * H):int(.85 * H):3].astype(np.int16); g = np.median(z[:, :4].reshape(-1, 3), 0); no = 0, W, None, 0
        if np.abs(np.median(z[:, -4:].reshape(-1, 3), 0) - g).max() > 12: return no
        bare = (np.abs(z - g).max(2) < 12).mean(0) > .995; a = int(np.argmin(bare)); b = W - int(np.argmin(bare[::-1])); wall = lambda x: 0 < x < W and (np.abs(z[:, min(x + 2, W - 1)] - z[:, max(x - 3, 0)]).max(1) > 14).mean() > .6
        if a + W - b < .15 * W or b - a < .2 * W or not wall(a) or not wall(b): return no
        a, b = max(0, a - 3) if a > 14 else 0, min(W, b + 3) if W - b > 14 else W; g = g.astype(np.int16); return a, b, g, Mind.beside(P, a, b, g)
    @staticmethod
    def beside(P, a, b, g): z = np.concatenate([P[::9, :max(0, a - 2):9], P[::9, b + 2::9]], 1); return float((off(z, g) > 14).mean()) if z.size else 0.0  # how much there is at the sides that is not bare
    def often(s): b = s.basec; g = (b >> 11 & 15) << 8 | (b >> 6 & 15) << 4 | (b >> 1 & 15); s.freq = np.bincount(g.ravel(), minlength=4096) / g.size; i = int(s.freq.argmax()); s.bare = np.array([i >> 8, i >> 4 & 15, i & 15]) * 16.0 + 8  # how much of the picture has each colour, and the one there is most of
    def akin(s, a, b, most=.3):  # the same colour, or the same one mixed with the ground: a thin line has now its own one and now the soft one of its edge
        if unlike(a, b) < most: return True
        u, v = s.rgb(a) - s.bare, s.rgb(b) - s.bare; m, n = float(u @ u) ** .5, float(v @ v) ** .5; return min(m, n) > .4 * max(m, n, 60) and float(u @ v) > .96 * m * n
    def kind_of(s, b, large=False, whole=False):
        cut = b.x - b.w / 2 < 2 or b.y - b.h / 2 < 2 + s.top_ or b.x + b.w / 2 > s.W - 3 or b.y + b.h / 2 > s.H - 3 - s.low_; like = (lambda k: unlike(k.look, b.look) * 2) if large else lambda k: k.like(b, cut, whole); best = min((k for k in s.kinds if k.large == large), key=like, default=None)
        if best is None or like(best) > .42: best = Kind(len(s.kinds), b); best.large = large; s.kinds.append(best); s.hinted(best)
        elif not cut and best.seen < 60 and b.n > .5 * best.n_: a = 1 / (min(best.seen, 20) + 1); best.look += a * (b.look - best.look); best.w += a * (b.w - best.w); best.h += a * (b.h - best.h); best.n_ += a * (b.n - best.n_)
        best.sizes.append((b.w, b.h)); best.seen += 1; return best
    def hinted(s, k):  # somebody who understands the picture has said what it is, by its colour
        c = s.rgb(k.look)
        for v, q in zip((1, -1), s.hints):
            if any(isinstance(h, (tuple, list)) and np.abs(c - np.array(h)).max() < 45 for h in q): k.named = v
    def name(s, good=(), bad=()):  # by number, as on the picture of shown(), or by colour
        s.hints = [(*s.hints[0], *good), (*s.hints[1], *bad)]
        for k in list(s.kinds):
            s.hinted(k)
            if k.n in good: k.named = 1
            if k.n in bad: k.named = -1
        s.dirty = True; s.looked = -9.0
    def follow(s, t, found, dt):  # which one is which of those in the picture before
        T = s.tracks; s.tracks = []; free = list(range(len(found)))
        if T and found:
            a = np.array([[*o.at(t), o.w, o.h, 8 + .5 * max(o.w, o.h) + 1.2 * math.hypot(o.vx, o.vy) * dt + (90 * dt if o.many < 3 else 0)] for o in T]); b = np.array([[q.x, q.y, q.w, q.h] for q in found]); L = np.stack([o.b.look for o in T]); M = np.stack([q.look for q in found])
            cost = np.hypot(a[:, None, 0] - b[None, :, 0], a[:, None, 1] - b[None, :, 1]) / a[:, 4:5] + 1.2 * np.abs(L[:, None] - M[None]).sum(2) / 2 + .4 * np.abs(np.log(a[:, None, 2] / b[None, :, 2])) + .4 * np.abs(np.log(a[:, None, 3] / b[None, :, 3])); taken = set()
            for i in np.argsort(cost, axis=None):
                u, v = divmod(int(i), len(found))
                if cost[u, v] > 1.5: break
                if u in taken or v not in free: continue
                taken.add(u); free.remove(v); T[u].add(t, found[v]); s.tracks.append(T[u])
            T = [o for u, o in enumerate(T) if u not in taken]
        for v in free:  # new, or one that was lost to sight for a moment
            b = found[v]; o = min((o for o in s.lost if t - o.t < 2.5 and unlike(o.b.look, b.look) < .3 and math.hypot(o.path[-1][1] - b.x, o.path[-1][2] - b.y) < 6 + .8 * max(o.w, o.h)), key=lambda o: math.hypot(o.path[-1][1] - b.x, o.path[-1][2] - b.y), default=None)
            if o: s.lost.remove(o); o.path.clear(); o.path.append((t, b.x, b.y)); o.add(t, b)
            else: o = Track(t, b); s.news.append(o)
            s.tracks.append(o)
        for o in T:
            if t - o.t < .07: s.tracks.append(o)
            else: s.lost.append(o); s.parted(o, t)
        s.lost = [o for o in s.lost if t - o.t < 12]
        for o in s.tracks:
            if o.t == t and o.same > 2 and not o.whole and o.many > 4 and math.hypot(o.b.x - o.from_[0], o.b.y - o.from_[1]) > .6 * max(o.w, o.h): o.whole = True; o.votes.clear()
            if o.t == t and o.turned and o.turned[2] == t and o.kind and not o.kind.mine and s.known: s.turns(o)
            if o.t == t and (o.many < 12 or o.many % 8 == 0 or o.whole and len(o.votes) < 1): k = s.kind_of(o.b, whole=o.whole); o.votes[k.n] += 1; o.kind = s.kinds[o.votes.most_common(1)[0][0]]; k = o.kind; k.pace += .1 * (math.hypot(o.vx, o.vy) - k.pace); k.goes += .1 * ((math.hypot(o.vx, o.vy) > 12) - k.goes)
    def turns(s, o):  # it came back at a side of the field: so do all of its kind, and the way they will go can be told
        side, at, t = o.turned; k = o.kind; box = s.box; lim = box[(0, 2, 1, 3)[side]]; size = (box[2] - box[0], box[3] - box[1])[side // 2]; w = (o.w, o.h)[side // 2] / 2
        if abs(at - lim) < w + .07 * size + 4 and not (abs(o.b.x - s.x) < (o.w + s.body.w) / 2 + 16 and abs(o.b.y - s.y) < (o.h + s.body.h) / 2 + 16): k.sides[side].append(at); k.bounces = True
    def range_of(s, k, w, h): return [float(np.median(q)) if (q := k.sides[i]) else (s.box[(0, 2, 1, 3)[i]] + (.5, -.5)[i % 2] * (w, h)[i // 2]) if k.gone[i] < 2 else (-9e3, 9e3)[i % 2] for i in range(4)]
    def lying(s):
        """What lies still: small things, and large ones, which may be walls. The ground is what stays behind where I have been, and what goes over into it without an edge."""
        b = s.base; h, w = b.shape[:2]; R = flow(b); size = np.bincount(R.ravel()); mine = s.trail if s.trail is not None and s.trail.sum() > 40 else None
        if mine is None: top = np.bincount(s.basec.ravel(), minlength=32768); ground = (off(b, np.median(b[s.basec == int(top.argmax())], axis=0)[None, None]) < 26) | (R == size.argmax())
        else: on = np.bincount(R[mine], minlength=len(size)); yes = (on > 25) | (on > .3 * size) & (on > 3); near = np.zeros(32768, bool); c_, n_ = np.unique(s.basec[mine & yes[R]], return_counts=True); near[c_[n_ > .01 * mine.sum()]] = True; ground = yes[R] | near[s.basec] & (size[R] > 40)
        s.ground = ground; L, l, t, r, B, n = parts(~ground, 1); s.lab = L; s.whose = {}; s.margin = set(); c = SHADE[s.basec]; s.still = []; big = 2.6 * max(s.body.w, s.body.h, 9); s.solid = np.zeros((h, w), bool); m = ~ground; q = L[m]; k = len(l)
        if not k: s.walls_(); return
        N = np.bincount(q, minlength=k); look = np.stack([np.bincount(q, c[m][:, i], k) for i in range(27)], 1) / np.maximum(N, 1)[:, None]; small = (r - l < big) & (B - t < big)
        for i in sorted(np.nonzero(N >= 5)[0].tolist(), key=lambda i: bool(small[i])):  # a single stone of a wall is wall as well
            if small[i] and max(r[i] - l[i], B[i] - t[i]) > .6 * min(s.body.w, s.body.h) and any(k.large and unlike(k.look, look[i]) < .1 for k in s.whose.values()): small[i] = False
            o = Blob((l[i] + r[i] - 1) / 2, (t[i] + B[i] - 1) / 2, max(1, int(r[i] - l[i]) - 1), max(1, int(B[i] - t[i]) - 1), int(N[i]), look[i]); o_ = s.kind_of(o, not small[i]); s.still.append((o, o_, bool(small[i]))); s.whose[i] = o_
        s.edges_(l, t, r, B, h, w); edge = (t >= h - s.low_) | (B <= s.top_); s.margin = set(np.nonzero(edge)[0].tolist()); s.walls_()
        many = collections.Counter(k.n for _, k, _ in s.still)
        for k in s.kinds: k.count = many.get(k.n, k.count if k.goes > .3 else 0)
    def walls_(s):  # what is known to let nobody through, and what kills
        wall = [i for i, k in s.whose.items() if k.wall() and i not in s.margin]; bad = [i for i, k in s.whose.items() if k.large and k.value()[1] > .4 and i not in s.margin]; m = ~s.ground; s.solid = np.isin(s.lab, wall) & m if wall else np.zeros(m.shape, bool); s.deadly = np.isin(s.lab, bad) & m if bad else None; s.freed = None,; s.laid = -9.0
    def edges_(s, l, t, r, B, h, w):  # numbers and words stand above or below, often in a bar of their own: nobody goes there
        top = low = 0; high, deep = s.reach
        for i in range(len(l)):
            if r[i] - l[i] > .9 * w and B[i] - t[i] < .15 * h: top = max(top, int(B[i])) if t[i] <= 1 else top; low = max(low, h - int(t[i])) if B[i] >= h - 2 else low
        for up in (True, False):
            q = [i for i in range(len(l)) if 4 < B[i] - t[i] < .08 * h + 6 and (B[i] < .15 * h if up else t[i] > .85 * h)]
            for i in q:
                z = [j for j in q if abs(t[j] - t[i]) < 3 and abs(B[j] - B[i]) < 3]; wide = np.array([r[j] - l[j] for j in z])
                if len(z) > 2 and wide.std() > .12 * wide.mean(): top, low = (max(top, int(B[z].max()) + 1), low) if up else (top, max(low, h - int(t[z].min()) + 1))
        top, low = max(0, min(top, int(high))), max(0, min(low, int(h - deep)))
        if (top, low) != (s.top_, s.low_): s.top_, s.low_ = top, low; s.box[1], s.box[3] = float(top), float(h - low); s.freed = None,
    # ---------------------------------------------------------------- learning
    old = None
    def plan_first(s): s.stage = 0; s.script = [(.15, ())]; s.since = s.t.now()
    def kept(s):  # what I know of myself and of the others, for the next time
        b = s.body; r = lambda v: [round(float(x), 3) for x in v]
        return {'body': {'keys': {k: r(v) for k, v in b.keys.items()}, 'delay': round(b.delay, 3), 'glide': b.glide, 'way': b.way, 'rest': r(b.rest), 'w': b.w, 'h': b.h, 'axes': list(getattr(b, 'axes', ())), 'beside': r(getattr(b, 'beside', ()))}, 'fire': s.fire, 'means': s.means, 'size': [s.W, s.H], 'me': s.kinds.index(s.known),
                'kinds': [[r(k.look), *r((k.w, k.h, k.n_, k.good, k.bad, k.none, k.blocks, k.shot, k.pace, k.goes, k.aim)), k.count, int(k.large), k.named] for k in s.kinds]} if s.known in s.kinds else None
    def recall(s, d):
        s.old = d; s.kinds = []; s.means = d.get('means') or {}
        for i, (look, w, h, n_, *v, count, large, named) in enumerate(d['kinds']):
            k = Kind(i, Blob(0, 0, w, h, n_, np.array(look, np.float32))); k.good, k.bad, k.none, k.blocks, k.shot, k.pace, k.goes, k.aim = v; k.seen, k.count, k.large, k.named = 20, count, bool(large), named; k.mine = i == d['me']; s.kinds.append(k)
    def known_again(s):  # there I am: it looks like me, and it goes where I point
        b = s.old['body']; me = s.kinds[s.old['me']]; keys = {k: tuple(v) for k, v in b['keys'].items()}; best = None
        for o in s.tracks + s.lost:
            q = [p for p in o.all if p[0] > s.since]
            if o.kind is not me or len(q) < 5: continue
            far = math.hypot(np.ptp([p[1] for p in q]), np.ptp([p[2] for p in q]))
            if far > 3 and (best is None or far > best[0]): best = far, o
        if not best: return False
        s.meet((1.0, (1.0, b['delay'], b['glide'], keys, tuple(b['rest'])), me, best[1], b['way'])); s.body.keys = keys; s.fire = s.old['fire']; return True
    def drill(s, keys):  # each key by itself, with a moment of nothing after it, and then the same without a pause: what stops, what glides on and what keeps going can be told apart
        q = keys.split(); out = []; slow = 1.6 if s.stage > 2 else 1.0  # whoever goes from cell to cell may need longer than that for a single one
        for i, k in enumerate(q): out += [((.2 if i % 2 else .26) * slow, (k,)), (.14 if i < len(q) // 2 else .02, ())]
        return out
    def chains(s):  # what has moved, one after the other of the same look: a figure that was away for a moment is still the same one
        out = []
        for o in sorted(s.lost + s.tracks, key=lambda o: o.born):
            if o.kind is None or o.many < 3: continue
            c = next((c for c in out if c[0] is o.kind and c[1][-1][0] <= o.born + .02 and unlike(c[2].b.look, o.b.look) < .3), None)
            if c: c[1].extend(o.all); c[2] = o
            else: out.append([o.kind, list(o.all), o])
        return out
    unsure, sure = 0, 1.0
    @staticmethod
    def jumps(path, log, names, way='held'):  # one that walks to both sides and leaves the ground for a moment when a key says so: only how it goes to the sides follows the keys at every moment
        up = [k for k in names if Body.WAYS.get(k) == (0, -1)]; on = [t for (t, q), (_, was) in zip(log[1:], log) for k in up if k in q and k not in was]; p = np.array(path)
        if not on or len(p) < 9: return None
        dt = np.diff(p[:, 0]); dy = np.abs(np.diff(p[:, 2])); far = dy.sum(); late = np.array([min((t - a for a in on if t >= a), default=9.0) for t in p[1:, 0]]); high = min(float(p[(p[:, 0] >= t) & (p[:, 0] < t + 1.0), 2].min(initial=1e9)) - float(np.interp(t, p[:, 0], p[:, 2])) for t in on)
        if high > -6 or dy[late > 1.1].sum() > .12 * far or np.ptp(p[:, 1]) < 8: return None  # it was in the air at other times as well, or not after every press
        a = answers([(t, x, 0.0) for t, x, _ in path], log, names, way)
        if not a: return None
        fast = float(np.percentile(dy[(late < .3) & (dt > .01)] / dt[(late < .3) & (dt > .01)], 80)) if ((late < .3) & (dt > .01)).any() else 0.0; return (*a[:3], {k: (0.0, -fast) if k in up else v for k, v in a[3].items()}, (a[4][0], 9.0))
    means = {}  # keys of another kind: 'left' -> 'z'. Everything else in here speaks of left, right, up and down
    def meant(s, path):  # which way each key of another kind has taken this one: {'z': 'left'}
        p = np.array(path); at = lambda t: [float(np.interp(t, p[:, 0], p[:, i])) for i in (1, 2)]; far = {}
        for (t, q), (e, _) in zip(s.log, s.log[1:]):
            for k in q:
                if k not in Body.WAYS and t > s.since - .01 and p[0, 0] < t + .1 and e < p[-1, 0]: (x0, y0), (x1, y1) = at(t + .04), at(e + .08); far.setdefault(k, []).append((x1 - x0, y1 - y0))
        out = {}
        for ax, sg, name in ((0, -1, 'left'), (0, 1, 'right'), (1, -1, 'up'), (1, 1, 'down')):
            q = [(min(sg * d[ax] for d in v), k) for k, v in far.items() if k not in out and all(sg * d[ax] > max(3, .8 * abs(d[1 - ax])) for d in v)]  # every time the same way
            if q: out[max(q)[1]] = name
        return out if {'left', 'right'} <= set(out.values()) or {'up', 'down'} <= set(out.values()) else {}
    def who(s, but=None):  # which one of them does what the keys say
        names = sorted({k for t, q in s.log for k in q if t > s.since - .01}); best = None
        if not names: return None
        log = [(-99.0, frozenset()), *(q for q in s.log if q[0] > s.since - .01)]
        for kind, path, o in s.chains():
            path = [p for p in path if p[0] > s.since]
            if kind is but or len(path) < 9 or max(np.ptp([p[1] for p in path]), np.ptp([p[2] for p in path])) < 5: continue
            a = s.hops(path)
            if a and a[0] > .6 and (best is None or best[0] < .7 and a[0] > best[0] + .1): best = a[0], a[:5], kind, o, a[5]; o.beat = a[6]
            path, beat = stepped(path); o.beat = o.beat or beat
            two = [(way, a) for way in ('held', 'latched') if (a := answers(path, log, names, way))]
            if len(two) > 1 and abs(two[0][1][0] - two[1][1][0]) < .25 and two[0][1][2] < .2 and (on := s.keeps_on(path, two[0][1][1])) is not None: two = [two[on]]  # both say the same as long as a key is down
            for way, a in two:
                much = max((math.hypot(*v) for v in a[3].values()), default=0); worth = a[0] * min(1, much / 25) * min(1, len(path) / 20)
                if best is None or worth > best[0]: best = worth, a, kind, o, way
            o.means = {}
            if (a := s.jumps(path, log, names)) and (w_ := a[0] * min(1, max(abs(v[0]) for v in a[3].values()) / 25) * min(1, len(path) / 20)) > .5 and (best is None or w_ > best[0] + .1): best = w_, a, kind, o, 'held'
            if any(k not in Body.WAYS for k in names) and (to := s.meant(path)):
                log_ = [(t, frozenset(to.get(k, k) for k in q)) for t, q in log]
                for way in ('held', 'latched'):
                    a = max((x for x in (answers(path, log_, sorted(to.values()), way), s.jumps(path, log_, sorted(to.values()), way)) if x), key=lambda x: x[0], default=None); a = (*a[:3], {k: v for k, v in a[3].items() if k in to.values()}, a[4]) if a else None; much = max((math.hypot(*v) for v in a[3].values()), default=0) if a else 0; worth = .9 * a[0] * min(1, much / 25) * min(1, len(path) / 20) if a else 0
                    if worth > .4 and (best is None or worth > best[0]): best = worth, a, kind, o, way; o.means = {v: k for k, v in to.items()}
            a = s.steered(path)
            if a and a[0] > .6 and (best is None or best[0] < .7 and a[0] > best[0] + .1): best = a[0], a, kind, o, 'latched'
            for key in [k for k in names if k not in ('left', 'right', 'down', 'a', 'd', 's')]:
                a = s.leaps(path, key)
                if a and a[0] > .75 and (best is None or a[0] > best[0] + .1): best = a[0], a, kind, o, 'leaps'
        return best
    def keeps_on(s, path, late):  # a key is let go: does it go on all the same? None when that was not to be seen
        p = np.array(path); at = lambda t: np.array([np.interp(t, p[:, 0], p[:, i]) for i in (1, 2)]); n = yes = 0
        for (a, q), (b, r), (c, _) in zip(s.log, s.log[1:], s.log[2:]):
            if not q or r or a < s.since - .01 or c - b < .07 or not p[0, 0] < a + late or p[-1, 0] < c + late: continue
            was, now = (float(np.abs(at(v) - at(u)).max()) / (v - u) for u, v in ((b + late - .08, b + late), (max(b, c - .08) + late, c + late)))
            if was > 20: n += 1; yes += now > .5 * was
        return int(yes > .5 * n) if n > 1 else None
    def hops(s, path):
        """It stands and jumps on by a whole cell. Does every jump go where the last key points? Nobody does so by chance, and it takes only a few of them."""
        p = np.array(path); d = np.diff(p[:, 1:], axis=0); m = np.abs(d).max(1); j = np.nonzero(m > 2.5)[0]
        if len(j) < 4 or m[m <= 2.5].sum() > .2 * m.sum() or np.abs(d[j]).min(1).max() > .35 * m[j].min(): return None  # only along one axis at a time
        L = float(np.median(m[j])); at = p[j + 1, 0]; way = [(1, sign(d[i, 1])) if abs(d[i, 1]) > abs(d[i, 0]) else (0, sign(d[i, 0])) for i in j]
        if np.abs(m[j] / L - np.maximum(1, np.round(m[j] / L))).max() > .3 or float(np.median(np.diff(p[:, 0]))) > .6 * float(np.median(np.diff(at))) or len(set(way)) < 2: return None
        to = {k: (1, sign(v[1])) if v[1] else (0, sign(v[0])) for k, v in Body.WAYS.items()}; on = [(a, to[k]) for (a, q), (_, was) in zip(s.log[1:], s.log) for k in q - was if k in to and a > s.since - .01]; best = None
        for e in (.0, .04, .08, .13, .2, .3):
            hit = [next((w for a, w in reversed(on) if a <= x - e), None) == y for x, y in zip(at, way)]; n = sum(hit)
            if len({y for y, h in zip(way, hit) if h}) > 1 and (best is None or n > best[0]): best = n, e
        if not best: return None
        gaps = np.diff(at); beat = float(np.min(gaps)) if len(gaps) else .2; beat = max(.07, min(beat, .5)); free = sum(not next((q for a, q in reversed(s.log) if a <= x - best[1]), ()) for x in at)  # how many of them came with no key down
        n = len(j); return (best[0] / n) ** 2 * min(1.0, .4 + .09 * n), best[1], 0.0, {k: (Body.WAYS[k][0] * L / beat, Body.WAYS[k][1] * L / beat) for k in Body.WAYS if any(k in q for a, q in s.log if a > s.since - .01)}, (1.0, 1.0), 'latched' if free > .25 * n else 'held', beat
    def steered(s, *paths, first=True):
        """In a maze it goes on by itself and turns only where it can. But whenever it turns, it turns to where the last key points: whoever goes by himself does so once in three times. Several PATHS: one round after the other. FIRST: the way in which it sets out counts as well."""
        q = [x for x in map(s.turns_of, paths) if x]
        if not q: return None
        turns, at, way, fast = [t for x in q for t in x[0][not first:]], [t for x in q for t in x[1]], [w for x in q for w in x[2]], max(x[3] for x in q); n = len(turns)
        if n < 4 or len({w for _, w in turns}) < 2: return None
        to = {k: (2 if v_[1] < 0 else 3) if v_[1] else (0 if v_[0] < 0 else 1) for k, v_ in Body.WAYS.items()}; on = [(a, to[k]) for (a, q), (_, was) in zip(s.log[1:], s.log) for k in q - was if k in to and a > s.since - .01]; best = None
        for e in (.0, .04, .08, .13, .2):
            right = sum(next((w for a, w in reversed(on) if a <= x - e), -1) == y for x, y in turns)
            if best is None or right > best[0]: best = right, e
        free = [w < 0 for x, w in zip(at, way) if not any(q for (a, q), b in zip(s.log, [*(z[0] for z in s.log[1:]), 9e9]) if a < x + .06 - best[1] and b > x - best[1])]  # no key was down: does it stand then?
        if len(free) > 4 and sum(free) > .6 * len(free): return None  # it goes on only as long as a key is held
        share = best[0] / n; return share ** 2 * min(1.0, .5 + .1 * n), best[1], 0.0, {k: (Body.WAYS[k][0] * fast, Body.WAYS[k][1] * fast) for k in Body.WAYS if any(k in q for a, q in s.log if a > s.since - .01)}, (1.0, 1.0)
    @staticmethod
    def turns_of(path):  # ([(when, which way it went from then on)], every moment, which way it went at each of them: -1 it stood, how fast it goes)
        p = np.array(path); t = p[:, 0]; j = np.searchsorted(t, t + .085); ok = j < len(p)
        if ok.sum() < 12: return None
        d = (t[j[ok]] - t[ok])[:, None]; v = (p[j[ok], 1:] - p[ok, 1:]) / d; m = np.abs(v); fast = float(np.percentile(m.max(1), 75))
        if fast < 15: return None
        way = np.where(m.max(1) < .35 * fast, -1, m.argmax(1) * 2 + (v[np.arange(len(v)), m.argmax(1)] > 0)); at = t[ok]; turns = []; now = -1; i = 0  # 0 left, 1 right, 2 up, 3 down
        while i < len(way):
            k = i
            while k < len(way) and way[k] == way[i]: k += 1
            if k - i > 2 and way[i] != now:
                if way[i] >= 0: turns.append((at[i] + .04, int(way[i])))
                now = way[i]
            i = k
        return turns, at.tolist(), way.tolist(), fast
    knack = None  # which keys turn and drop the pieces, from the round before
    def falls(s):  # does something fall that consists of four cells, and goes to the side when I say so? Looked at after every key
        if not any(o.path[-1][2] - o.all[0][2] > 3 and o.many > 5 for o in s.tracks + s.lost if o.t > s.since): return False
        import pc_blocks as B
        w = B.found(list(s.film), s.log)
        if not w: return False
        L = w.L; b = s.body; b.way, b.w, b.h, b.delay = 'blocks', 2 * L, 2 * L, w.late; s.known = k = Kind(len(s.kinds), Blob(0, 0, 2 * L, 2 * L, int(4 * L * L), s.kinds[0].look if s.kinds else np.zeros(27, np.float32))); k.mine = True; s.kinds.append(k); s.me = None; s.mypath = collections.deque(maxlen=9); s.since_known = s.t.now(); s.gone_ = False; s.seen = s.at; s.script = []; s.press(); s.film.clear(); s.player = B.Blocks(s, w)
        s.say(f'pieces of four cells fall, {L * s.k:.0f} points a cell; {w.left} and {w.right} move them' + (f', {w.turn[0]} turns' if w.turn else '')); return True
    lined = 0
    def zigzag(s):
        """The next key for the end of a line, which must not run into itself: a turn every time, to the side where there is more room."""
        q = [p for p, _ in s.heads(s.since)]; name = {v: k for k, v in Body.WAYS.items() if (k in 'adws') == s.other}; g = s.grows() if q else None; p = g[2] if g and g[0] > .3 else max(q, key=lambda p: (round(p[-1][0], 1), len(p)), default=None); m = s.mask | ~s.ground if s.ground is not None else s.mask
        if not p: s.zigs += 1; return name[((1, 0), (0, 1), (-1, 0), (0, 1))[s.zigs % 4]]
        (_, u, v), (_, x, y) = p[-2:]; across = (0, 1) if abs(x - u) > abs(y - v) else (1, 0)
        def room(d):
            n = 6
            while n < 160 and s.box[0] <= (a := x + n * d[0]) < s.box[2] - 1 and s.box[1] <= (b := y + n * d[1]) < s.box[3] - 1 and not m[int(b), int(a)]: n += 2
            return n
        s.zigs += 1; return name[max((across, (-across[0], -across[1])), key=room)]
    zigs = 0; ground = None
    def lines_up(s):  # is it the end of a line that I am? Then other keys tell it sooner. Looked at after every key
        if s.zig:
            g = s.grows()
            if g and g[0] > .85: s.script = []; s.meet_line(g); s.press(); return
            if len(s.script) < 2 and s.zigs < 11: s.script += s.drill(s.zigzag())
        elif s.stage == 1 and s.drilled in s.TRY and 5 < len(s.script) and s.lined < 3 and s.heads(s.since): s.lined += 1; s.zig = True; s.zigs = 0; s.script = s.drill(s.zigzag())
    zig = line_there = bent = False
    def busy(s): return len(s.moves) > 9 and sorted(s.moves)[len(s.moves) // 2] > 9  # so much moves there at once: neither a line that grows nor pieces that fall one by one
    def heads(s, since, least=7):
        """The ends of lines that grow, as a snake does: every new piece lies beside the one before it, and that one stays. [(its way, its pieces)]"""
        out = []
        for t, q, full in s.fresh:
            if t < since: continue
            q = list(q)
            for o in sorted(out, key=lambda o: -len(o[0])):
                (t0, x, y), b = o[0][-1], o[1][-1]; r = 1.3 * max(b.w, b.h) + 4
                if t - t0 < .7 and (z := min((z for z in q if abs(z.x - x) < r and abs(z.y - y) < r and s.akin(z.look, b.look, .35)), key=lambda z: abs(z.x - x) + abs(z.y - y), default=None)): q.remove(z); o[0].append((t, z.x, z.y)); o[1].append(z); o[2].append(full)
            out += [([(t, z.x, z.y)], [z], [full]) for z in q]
        T = [t for t, *_ in s.fresh if t >= since]; tick = float(np.median(np.diff(T))) if len(T) > 3 else .05
        def line(p, q, full):  # what it has drawn is still there, also where it has turned: whatever moves as a whole takes itself along
            P = np.array(p); d = np.abs(np.diff(P[:, 1:], axis=0)); across = [b.h if u > v else b.w for (u, v), b in zip(d, q[1:])]; r = float(np.median(across)); step = float(np.percentile(d.max(1), 75))
            def stays(behind):  # in how many of the pictures it was still there so far behind
                n = yes = 0
                for i in range(2, len(p)):
                    far = np.abs(P[:i, 1:] - P[i, 1:]).max(1) >= behind
                    if not far.any(): continue
                    _, x, y = P[np.nonzero(far)[0][-1]]; e = max(1.0, .35 * r); z = np.unpackbits(full[i][max(0, int((y - e) / 2)):int((y + e) / 2) + 1], axis=1)[:, max(0, int((x - e) / 2)):int((x + e) / 2) + 1]; n += 1; yes += z.size > 0 and z.mean() > .3
                return n > 3 and yes > .7 * n
            return .75 < step / r < 1.5 and float(np.median(np.diff(P[:, 0]))) > 1.7 * tick and stays(1.1 * r) or stays(max(25.0, 5 * r))  # cell by cell, or one that has become much longer than it is wide
        return [(p, q) for p, q, full in out if len(p) >= least and (least < 7 or line(p, q, full))]
    def grows(s):  # which of them turns where the keys point, or None
        best = None; q = s.heads(s.since); s.line_there = bool(q); s.bent = False; same = []
        for p, b in sorted(q, key=lambda o: o[0][0][0]):
            P = np.array(p); u = np.arange(P[0, 0], P[-1, 0] + .03, .03); w, beat = stepped(np.c_[u, P[np.searchsorted(P[:, 0], u + 1e-6, 'right') - 1, 1:]]); s.bent |= bool(np.ptp(P[:, 1]) > 3 and np.ptp(P[:, 2]) > 3); look = np.mean([z.look for z in b], 0)
            g = min((g for g in same if g[1][-1][0][-1][0] <= p[0][0] + .02), key=lambda g: unlike(g[0], look), default=None)  # another round of the same one: it has the same colour, and begins after the end of the one before
            if g and s.akin(g[0], look): g[1].append((p, b, w, beat))
            else: same.append((look, [(p, b, w, beat)]))
        for _, g in same:
            a = s.steered(*[x[2] for x in g], first=False)  # a line that comes in again at the other side of the field has not turned there
            if a and (best is None or a[0] > best[0]): best = a[0], a, g[-1][0], g[-1][1], max(x[3] for x in g)
        return best
    def meet_line(s, best):  # that is me: the end of a line
        worth, a, p, q, beat = best; b = s.body; d = np.abs(np.diff(np.array(p)[:, 1:], axis=0)).max(1); L = float(np.median(d[d > 2])) if (d > 2).any() else 4.0; L = float(d[abs(d - L) < .35 * L].mean()); b.w = b.h = L = max(4.0, L); b.way, b.delay, b.glide, b.fit, b.beat = 'line', a[1], 0.0, worth, beat or .05; fast = L / b.beat; four = [k for k in a[3]]; b.keys = {k: (Body.WAYS[k][0] * fast, Body.WAYS[k][1] * fast) for k in (('a', 'd', 'w', 's') if set(four) & set('adws') else ('left', 'right', 'up', 'down'))}
        look = np.mean([z.look for z in q[-8:]], 0); s.known = k = Kind(len(s.kinds), Blob(0, 0, L, L, int(L * L), look)); k.mine = True; s.kinds.append(k); s.me = None; s.trail = np.zeros((s.H, s.W), bool); s.steps_ = collections.deque(); s.mypath = collections.deque(maxlen=260); s.since_known = s.refined = s.t.now(); s.gone_ = False; s.lying(); s.take_up(p); s.outset = p[0][1:]
        s.say(f'I am the end of a line that grows, {s.colour(look)}, {L:.0f} points a step, {1 / b.beat:.0f} steps a second ({worth:.0%} sure)')
    def take_up(s, p): (_, x0, y0), (t, x, y) = p[-2:]; s.x, s.y, s.seen, s.moved = x, y, s.at, s.at; s.home = x, y; dx, dy = x - x0, y - y0; s.going = (0, sign(dy)) if abs(dy) > abs(dx) else (sign(dx), 0); s.pieces += 1; s.turn = None
    going = (1, 0); food = (); other = False; pieces = 0; decided = -1; moved = -9.0; turn = None; late = ()
    def line(s, t):
        """Where the end of my line has got to, what it has met there, and whether it still goes on."""
        b = s.body; L = b.w
        if s.gone_:  # another round: there it begins to grow again
            if t - s.sought < .15: return
            s.sought = t; q = [p for p, o in s.heads(s.died + .05, 4) if s.akin(np.mean([z.look for z in o[-8:]], 0), s.known.look) or math.hypot(p[0][1] - s.outset[0], p[0][2] - s.outset[1]) < 3 * L]  # the same colour, or the same place as the last time
            if q: s.gone_ = False; s.take_up(max(q, key=len)); s.outset = q[-1][0][1:]
            elif t - s.died > 12: s.known.mine = False; s.known = None; s.stage = 0; s.press()
            return
        gx, gy = s.going; q = [o for o in s.fresh[-1][1] if s.fresh[-1][0] == t and abs(o.x - s.x) < 1.7 * L and abs(o.y - s.y) < 1.7 * L and max(o.w, o.h) < 4.5 * L and max(abs(o.x - s.x), abs(o.y - s.y)) > .3 * L and (s.akin(o.look, s.known.look, .45) or abs(o.x - s.x - gx * L) + abs(o.y - s.y - gy * L) < .5 * L)]  # right where the next one has to come it may have another colour
        if q:
            o = min(q, key=lambda o: math.hypot(o.x - s.x - .6 * L * gx, o.y - s.y - .6 * L * gy)); dx, dy = o.x - s.x, o.y - s.y; far = lambda d, w: sign(d) * max(0.0, w - L) / 2  # a piece may hold two steps, or the last cell once more in another colour: its far end is where I am
            if abs(dx) > abs(dy): s.going = (sign(dx), 0); s.x, s.y = o.x + far(dx, o.w), o.y if o.h < 1.5 * L else o.y + far(dy, o.h)
            else: s.going = (0, sign(dy)); s.y, s.x = o.y + far(dy, o.h), o.x if o.w < 1.5 * L else o.x + far(dx, o.w)
            s.pieces += 1; s.moved = s.seen = t; s.mypath.append((t, s.x, s.y))
            if s.turn and s.turn[0] != (gx, gy): s.late = (*s.late[-7:], int(s.going == (gx, gy)))  # I had asked for a turn: did it come with this step?
            for x, y, k in s.food:
                if abs(x - s.x) < .6 * L and abs(y - s.y) < .6 * L: s.contacts.append([t, k, (x, y, None), None]); s.judge(s.contacts[-1], good=1.0)
        elif t - s.moved > max(3.2 * b.beat, .3):  # it does not go on: what was right before me?
            for x, y, k in s.food:
                if abs(x - s.x - gx * L) < .6 * L and abs(y - s.y - gy * L) < .6 * L: s.contacts.append([t, k, (x, y, None), None])
            s.gone_ = True; s.dead(t, 'the line has ended')
        else: s.seen = t
    def line_way(s, t):
        """Cell by cell: where there is room enough, and there the nearest of what is good."""
        b = s.body; L = b.w
        if s.gone_: s.press(); return
        if s.decided == s.pieces: return
        s.decided = s.pieces; m = s.mask | ~s.ground; add = lambda z: np.pad(z.cumsum(0, np.int32).cumsum(1), ((1, 0), (1, 0)) + ((0, 0),) * (z.ndim - 2)); lo, hi = s.top_, s.H - s.low_; i0, i1, j0, j1 = int((s.x - .4 * L) / L), int((s.W - s.x - .4 * L) / L), int((s.y - lo - .4 * L) / L), int((hi - s.y - .4 * L) / L)
        xs, ys = s.x + L * np.arange(-i0, i1 + 1), s.y + L * np.arange(-j0, j1 + 1); r = .32 * L; at = lambda v, top: (np.clip(np.round(v - r), 0, top - 1).astype(int), np.clip(np.round(v + r) + 1, 1, top).astype(int)); (x0, x1), (y0, y1) = at(xs, s.W), at(ys, s.H); size = np.outer(y1 - y0, x1 - x0); of = lambda c: c[y1][:, x1] - c[y0][:, x1] - c[y1][:, x0] + c[y0][:, x0]; full = of(add(m)) > .3 * size; C = of(add(s.q)) / size[..., None]
        if not full.all(): full &= np.abs(C - np.median(C[~full], 0)).max(-1) > 14  # where the end of a line has just gone away it still counts as something new
        V = len(xs) + 2; ok = np.pad(~full, 1); food = set(); s.food = []
        colour = {(j + 1) * V + i + 1: C[j, i] for j, i in zip(*np.nonzero(full))}; left = set(colour); own = {(int(round((y - s.y) / L)) + j0 + 1) * V + int(round((x - s.x) / L)) + i0 + 1 for _, x, y in list(s.mypath)[-60:]}; mine = [colour[a] for a in own if a in colour][:1] + [s.rgb(s.known.look)]; same = lambda a, b: np.abs(a - b).max() < 45
        while left:  # whatever is alone in its colour, or two by two, is no wall and no line: it may be what one has to get
            g = [left.pop()]
            for a in g:
                for n in (a - 1, a + 1, a - V, a + V):
                    if n in left and same(colour[a], colour[n]): left.discard(n); g.append(n)
            J, I = {a // V for a in g}, {a % V for a in g}
            if len(J) > 2 or len(I) > 2 or own & set(g) and any(same(colour[g[0]], z) for z in mine) or (j0 + 1) * V + i0 + 1 in g: continue
            z = SHADE[s.c[y0[min(J) - 1]:y1[max(J) - 1], x0[min(I) - 1]:x1[max(I) - 1]]].mean((0, 1)); k = s.kind_of(Blob(float(np.mean([xs[i - 1] for i in I])), float(np.mean([ys[j - 1] for j in J])), len(I) * L, len(J) * L, int(len(g) * L * L), z)); v, e = k.value()
            if v - 1.5 * e > .05: food |= set(g); s.food += [(xs[a % V - 1], ys[a // V - 1], k) for a in g]; ok.ravel()[g] = True
        ok = ok.ravel().tolist(); me = (j0 + 1) * V + i0 + 1; to = {k: (sign(v[0]), sign(v[1])) for k, v in b.keys.items()}; go = s.going
        if len(s.late) > 2 and sum(s.late) > .6 * len(s.late): me += go[0] + go[1] * V; go = s.turn[0] if s.turn else go  # what I press now counts one step later
        def room(i):  # how many cells can be reached from there, and how far it is to what is good
            seen = {i}; q = [(i, 1)]; near = 999 if i not in food else 1
            for a, d in q:
                if len(q) > 1400: break
                for n in (a - 1, a + 1, a - V, a + V):
                    if ok[n] and n not in seen and n != me:
                        seen.add(n); q.append((n, d + 1))
                        if n in food and near == 999: near = d + 1
            return len(q), near
        ways = {k: room(me + d[0] + d[1] * V) for k, d in to.items() if d != (-go[0], -go[1]) and ok[me + d[0] + d[1] * V]}
        if not ways: return
        most = max(a for a, _ in ways.values()); k = min((k for k, (a, _) in ways.items() if a >= .7 * most), key=lambda k: (ways[k][1], to[k] != go, -ways[k][0])); s.goal = None; s.turn = to[k], t
        s.press(*(() if to[k] == go else (k,)))
    def leaps(s, path, key):  # does it fall, and does this key lift it?
        on = [t for (t, q), (_, was) in zip(s.log[1:], s.log) if key in q and key not in was]; p = np.array(path)
        if len(on) < 3 or len(p) < 16: return None
        dt = np.diff(p[:, 0]); ok = (dt < .12) & (dt > .01); m = (p[1:, 0] + p[:-1, 0])[ok] / 2; v = np.diff(p[:, 2])[ok] / dt[ok]; best = None
        for e in (.03, .06, .09, .12, .16):
            since = np.array([min((t - e - a for a in on if t - e >= a), default=9.0) for t in m]); z = since < .9
            if z.sum() < 10 or abs(v[z]).max() > 900: continue
            X = np.stack([np.ones(z.sum()), since[z]], 1); w, *_ = np.linalg.lstsq(X, v[z], rcond=None); total = float(((v[z] - v[z].mean()) ** 2).sum()); share = 1 - float(((v[z] - X @ w) ** 2).sum()) / (total + 1e-6)
            if w[0] < -40 and w[1] > 100 and (v[z] < -20).sum() > 3 and (v[z] > 20).sum() > 3 and (best is None or share > best[0]): best = share, e, 0.0, {key: (0.0, float(w[0]))}, (0.0, float(w[1]))
        return best
    def meet(s, best):  # that is me
        worth, a, kind, o, way = best; share, delay, glide, keys, rest = a[:5]; s.body.beat = o.beat
        if m_ := getattr(o, 'means', None): s.means = m_; s.log = [(t, frozenset({v: k for k, v in m_.items()}.get(k, k) for k in q)) for t, q in s.log]
        o = min((z for z in s.tracks if z.t == s.at and unlike(z.b.look, kind.look) < .3 and abs(z.b.x - o.path[-1][1]) < (z.w + o.w) / 2 + 40 and abs(z.b.y - o.path[-1][2]) < (z.h + o.h) / 2 + 40), key=lambda z: (z is not o) * 5 - z.b.n, default=o); s.me = o; b = s.body; b.delay, b.glide, b.way, b.fit = delay, glide, way, share; kind.mine = True; q = np.array(kind.sizes); b.w, b.h = float(np.percentile(q[:, 0], 65)), float(np.percentile(q[:, 1], 65))
        if way == 'leaps': b.rest = rest; b.keys = keys; much = 0
        elif way == 'pointer': b.axes, b.beside = a[5:]; b.keys = {k: (v[0] * s.W, v[1] * s.W) for k, v in Body.MOUSE.items() if (v[0] == 0) in b.axes}; b.rest = (0.0, 0.0); s.spot = s.lead[-1][1:]; s.carried = s.t.now(); s.FIRE = ('mouse', 'space', 'enter')
        else: s.set_keys(keys, rest)
        if s.means: b.keys = {k: v for k, v in b.keys.items() if k in s.means}; s.FIRE = [k for k in s.FIRE if k not in s.means.values()]
        s.x, s.y = o.path[-1][1:]; s.seen = o.t; s.known = kind; s.home = s.x, s.y; s.trail = np.zeros((s.H, s.W), bool); s.steps_ = collections.deque(); s.since_known = s.t.now(); s.mypath = collections.deque(maxlen=260); s.refined = s.since_known
        s.grow(o.b, way)
        for q in {id(z): z for z in [o, *(z for z in s.lost + s.tracks if z.kind is kind and way != 'leaps')]}.values() if len([z for z in s.tracks if z.kind is kind]) < 2 else [o]:  # where I have been already
            for t, x, y in q.all: s.been(x, y)
        s.trail[max(0, int(s.y - b.h * .6)):int(s.y + b.h * .6) + 1, max(0, int(s.x - b.w * .6)):int(s.x + b.w * .6) + 1] = False; s.unpaint(s.x, s.y); s.looked = s.at; s.lying()
        s.say(f'I am the {s.colour(kind.look)} one, {b.w:.0f}x{b.h:.0f}; {way}: ' + ', '.join(f'{s.means.get(k, k)} {v[0]:+.0f},{v[1]:+.0f}' for k, v in b.keys.items()) + f'; seen after {delay:.2f} s' + (f', glides {glide:.2f}' if glide else '') + f' ({share:.0%} sure)')
    def grow(s, o, way):  # a part of me may still pass for ground, because I stood there when I began to look: what goes over into me without an edge is me as well
        b = s.body; w, h = 3 * max(o.w, b.w) + 8, 3 * max(o.h, b.h) + 8; x0, x1, y0, y1 = max(0, int(o.x - w)), min(s.W, int(o.x + w)), max(0, int(o.y - h)), min(s.H, int(o.y + h)); q = s.q[y0:y1, x0:x1]; m = np.zeros(q.shape[:2], bool); u = slice(max(0, int(o.y - o.h / 2) - y0), int(o.y + o.h / 2) + 1 - y0), slice(max(0, int(o.x - o.w / 2) - x0), int(o.x + o.w / 2) + 1 - x0); m[u] = s.mask[y0:y1, x0:x1][u]; R = flow(q); n = int(R.max()) + 1; size = np.bincount(R.ravel(), minlength=n); on = np.bincount(R[m], minlength=n); rim = np.zeros(n, bool); rim[np.concatenate([R[0], R[-1], R[:, 0], R[:, -1]])] = True; z = ((on > 3) & ~rim & (size < 8 * max(8, o.n)))[R]
        if not z.any(): return
        v, c = np.nonzero(z); w, h = int(c.max() - c.min()), int(v.max() - v.min())
        if w < 1.2 * b.w and h < 1.2 * b.h or w > 4 * b.w or h > 4 * b.h: return
        fx, fy = (1.8 if w > 1.2 * b.w else 1), (1.8 if h > 1.2 * b.h else 1); b.w, b.h = float(max(w, b.w)), float(max(h, b.h)); s.x, s.y = x0 + float(c.max() + c.min()) / 2, y0 + float(v.max() + v.min()) / 2; look = SHADE[codes(q[z])].mean(0); s.known = k = Kind(len(s.kinds), Blob(s.x, s.y, b.w, b.h, int(z.sum()), look)); k.mine = True; s.kinds.append(k); s.me = None
        if way != 'leaps': b.keys = {k: (v[0] * fx, v[1] * fy) for k, v in b.keys.items()}
    def unpaint(s, x, y):  # I stood still for so long that I was taken for a part of the ground
        b = s.body; r = slice(max(0, int(y - b.h / 2 - 1)), int(y + b.h / 2) + 2), slice(max(0, int(x - b.w / 2 - 1)), int(x + b.w / 2) + 2); z = s.trail if s.trail.sum() > 40 else np.ones(s.trail.shape, bool); c = np.bincount(s.basec[z], minlength=32768); c[np.unique(s.c[r])[np.bincount(s.c[r].ravel(), minlength=32768)[np.unique(s.c[r])] > .3 * s.c[r].size]] //= 2; g = int(c.argmax()); colour = np.median(s.base[s.basec == g], axis=0).astype(np.uint8); m = off(s.q[r], colour[None, None]) > 26
        s.base[r][m] = colour; s.basec[r][m] = g; s.dirty = True
    def been(s, x, y): w, h = .4 * s.body.w, .4 * s.body.h; s.trail[max(0, int(y - h)):int(y + h) + 1, max(0, int(x - w)):int(x + w) + 1] = True
    def set_keys(s, keys, tried):  # an axis on which the keys did nothing is none; one that could not be tried, because I was not to be seen, is taken to be like the other one
        b = s.body; x, y = (max((abs(v[ax]) for v in keys.values()), default=0) for ax in (0, 1)); s.doubt = {}; one, two = x, y
        if x < .25 * y or x < 10: x = two; s.doubt[0] = []
        if y < .25 * one or y < 10: y = one; s.doubt[1] = []
        four = [k for k in Body.WAYS if k in keys]; four = ['a', 'd', 'w', 's'] if set(four) & set('adws') else ['left', 'right', 'up', 'down']; b.keys = {k: (Body.WAYS[k][0] * x, Body.WAYS[k][1] * y) for k in four}; b.keys = {k: v for k, v in b.keys.items() if v != (0, 0) and v != (0.0, 0.0) and abs(v[0]) + abs(v[1]) > 5}; b.rest = (0.0, 0.0)
    def surely(s, t):  # is that really me? I go only where a key says: somebody else does so by chance
        b = s.body; p = [q for q in s.mypath if t - q[0] < 5 and (q[0] > s.died + .8 or q[0] < s.died - .1)]; right = n = i = 0; ways = [(a, k & set(b.keys)) for a, k in s.log if a > t - 9]
        for j in range(1, len(p)):
            d = p[j][0] - p[i][0]
            if d < .12: continue
            dx, dy = p[j][1] - p[i][1], p[j][2] - p[i][2]
            if d < .3 and 5 < abs(dx) + abs(dy) < 90:
                a0, a1 = p[i][0] - b.delay - .08 - b.glide, p[j][0] - b.delay + .02; k = set().union(*[k for a, k in ways if a0 < a < a1], *[k for a, k in ways if a <= a0 and k][-1:]); n += 1; right += all(abs(v) < 3 or any(b.keys[z][ax] * v > 0 for z in k) for ax, v in enumerate((dx, dy)))
            i = j
        return right / n if n > 9 else None
    def refine(s, t):  # my own measure, taken again and again while I play
        b = s.body
        if b.way == 'pointer': return
        if t - s.refined > 1 and b.way != 'leaps':
            sure = s.surely(t); s.sure = sure if sure is not None else s.sure
            if sure is not None and sure < .6:
                s.unsure += 1
                if s.unsure > 1:  # somebody else: who does what the keys say?
                    since, s.since = s.since, t - 7; s.known.mine = False; old = s.known; s.known = None; best = s.who(but=old); s.since = t; s.unsure = 0; s.say(f'the {s.colour(old.look)} one is not me')
                    if best and best[0] > .45: s.meet(best)
                    else: s.stage = 0; s.press()
                    s.refined = t; return
            elif sure is not None: s.unsure = 0
        if t - s.refined < 1 or b.way == 'leaps': return
        s.refined = t; p = [q for q in s.mypath if t - q[0] < 8 and q[0] > s.died + .8 or q[0] < s.died - .1 and t - q[0] < 8]
        if len(p) < 40: return
        a = answers(p, [q for q in s.log if q[0] > t - 10] or s.log[-1:], sorted(b.keys), b.way)
        for ax in (0, 1):
            if a and a[0] > .4 and a[4][ax] > .2 and max((abs(v[ax]) for v in a[3].values()), default=0) > 25: s.doubt.pop(ax, 0)
        if a and a[0] > .4: b.delay = .7 * b.delay + .3 * a[1]; b.glide = a[2]; b.fit = a[0]; new = a[3]; x, y = (max((abs(v[ax]) for v in new.values()), default=0) for ax in (0, 1)); i = [0]
        if a and a[0] > .4:
            for j in range(1, len(p)):
                if p[j][0] - p[i[-1]][0] > .055: i.append(j)
            v = [(abs(p[m][1] - p[n][1]) / (p[m][0] - p[n][0]), abs(p[m][2] - p[n][2]) / (p[m][0] - p[n][0])) for n, m in zip(i, i[1:]) if p[m][0] - p[n][0] < .3]; q = [[z[ax] for z in v if 12 < z[ax] < 900] for ax in (0, 1)]; x, y = (max(e, float(np.percentile(z, 60))) if len(z) > 8 and s.solid.any() else e for e, z in zip((x, y), q))  # a wall in the way does not make me slower
            b.keys = {k: (Body.WAYS[k][0] * (x if a[4][0] > .5 and x > 10 else abs(v[0])), Body.WAYS[k][1] * (y if a[4][1] > .5 and y > 10 else abs(v[1]))) if k in Body.WAYS else v for k, v in b.keys.items()}
    @staticmethod
    def rgb(look): c = np.array([[r, g, b] for r in (0, 128, 255) for g in (0, 128, 255) for b in (0, 128, 255)]); return look @ c / max(1e-6, look.sum())
    @staticmethod
    def colour(look): return '#%02x%02x%02x' % tuple(int(v) for v in Mind.rgb(look))
    def myself(s, t):  # where I am in this picture
        b = s.body; o = s.me; dt = t - s.seen; x, y = s.ahead(s.seen, t)[:2] if b.way != 'leaps' else (s.x, s.y); size = max(b.w, b.h); near = lambda q: .55 < q.w / b.w < 1.7 and .55 < q.h / b.h < 1.7 and s.mine_(q) > .5
        good = o is not None and o.t == t and near(o.b)
        if not good:
            q = [z for z in s.tracks if z.t == t and near(z.b)]; z = min(q, key=lambda z: math.hypot(z.b.x - x, z.b.y - y) + 30 * unlike(z.b.look, s.known.look), default=None)
            if z and (math.hypot(z.b.x - x, z.b.y - y) < 1.2 * size + 200 * min(dt, .3) or t - s.seen > .25): s.me = o = z; good = True
        if good:
            far = math.hypot(o.b.x - s.x, o.b.y - s.y); fast = max((math.hypot(*v) for v in b.keys.values()), default=100)
            if not s.gone_ and far > 1.6 * size + 2.5 * fast * max(dt, .03): s.dead(t, 'jumped')
            s.x, s.y, s.vx, s.vy = o.b.x, o.b.y, o.vx, o.vy; s.seen = t; s.gone_ = False; s.mypath.append((t, s.x, s.y)); s.reach = min(s.reach[0], s.y - .4 * b.h), max(s.reach[1], s.y + .4 * b.h); s.parts_of_me(t)
            if s.codes_ is None or s.rounds % 5 == 0 and .85 < o.b.w / b.w < 1.15 and .85 < o.b.h / b.h < 1.15 and s.mine_(o.b) > .8 and t - s.since_known < 15: s.colours_(o.b)
        elif t - s.seen > .01:  # hidden, melted into one with somebody else, or gone? My own colours tell
            r = slice(max(0, int(y - b.h / 2 - 8)), int(y + b.h / 2) + 9), slice(max(0, int(x - b.w / 2 - 8)), int(x + b.w / 2) + 9); z = s.mask[r]; m = z & s.codes_[s.c[r]] if s.codes_ is not None and z.size else z; n = int(m.sum()); large = any(q.t == t and abs(q.b.x - x) < q.b.w / 2 and abs(q.b.y - y) < q.b.h / 2 and q.b.w * q.b.h > 1.1 * b.w * b.h for q in s.tracks)
            if n > .4 * s.known.n_:
                v, u = np.nonzero(m); u0, u1, v0, v1 = u.min(), u.max() + 1, v.min(), v.max() + 1
                if .7 < (u1 - u0) / b.w < 1.25: x = r[1].start + (u0 + u1) / 2
                if .7 < (v1 - v0) / b.h < 1.25: y = r[0].start + (v0 + v1) / 2
                s.x, s.y = min(max(x, 0), s.W), min(max(y, 0), s.H); s.seen = t; s.me = None
            elif large and t - s.seen < .15: pass
            elif t - s.seen > .1 and z.size and z.mean() < .1 and s.codes_ is not None and s.codes_[s.c[r]].mean() > .25: s.unpaint(x, y); s.seen = max(s.seen, t - .06)
            elif t - s.seen > .1 and not s.gone_: s.gone_ = True; s.dead(t, 'gone')
        if s.gone_ and t - s.seen > .7 and t > s.seen: s.seek(t)
        s.steps_.append((t, s.x, s.y))
        for n, (i, v, sign) in enumerate(((0, s.x - b.w / 2, 1), (2, s.x + b.w / 2, -1), (1, s.y - b.h / 2, 1), (3, s.y + b.h / 2, -1))):
            if (s.box[i] - v) * sign > 3 and not s.gone_: s.box[i] = v; s.limits[n].clear(); s.freed = None,
        while s.steps_ and t - s.steps_[0][0] > .4 + 2 * b.beat:
            _, u, v = s.steps_.popleft()
            if abs(u - s.x) > .5 * b.w or abs(v - s.y) > .5 * b.h: s.been(u, v)
    def parts_of_me(s, t):
        b = s.body
        for o in s.tracks:
            if o is s.me or o.t != t or o.kind is s.known or abs(o.b.x - s.x) > .9 * b.w + 3 or abs(o.b.y - s.y) > .9 * b.h + 3: continue
            d = o.b.x - s.x, o.b.y - s.y; was = o.beside
            if was is None: o.beside = d, (s.x, s.y); continue
            if abs(s.x - was[1][0]) + abs(s.y - was[1][1]) < 3: continue
            o.with_ = o.with_ + 1 if abs(d[0] - was[0][0]) + abs(d[1] - was[0][1]) < 2.6 else 0; o.beside = d, (s.x, s.y)
            if o.with_ > 4: o.mine = True
    def mine_(s, o):  # how much of it has my colours
        if s.codes_ is None: return 1 - 2 * unlike(o.look, s.known.look)
        r = slice(max(0, int(o.y - o.h / 2)), int(o.y + o.h / 2) + 1), slice(max(0, int(o.x - o.w / 2)), int(o.x + o.w / 2) + 1); m = s.mask[r]; return float(s.codes_[s.c[r]][m].mean()) if m.any() else 0.0
    def seek(s, t):  # lost for a while: my colours anywhere, even if I have been taken for a part of the ground
        if s.codes_ is None or t - s.sought < .2: return
        s.sought = t; b = s.body; q = [o for o in blobs(s.codes_[s.c], s.c, close=2) if .6 < o.w / b.w < 1.5 and .6 < o.h / b.h < 1.5 and o.n > .5 * s.known.n_ and not s.writing(o) and unlike(o.look, s.known.look) < .3]
        if not q: return
        o = min(q, key=lambda o: unlike(o.look, s.known.look) + .002 * math.hypot(o.x - s.home[0], o.y - s.home[1])); s.x, s.y = o.x, o.y; s.seen = t; s.gone_ = False; s.me = None; s.unpaint(o.x, o.y)
    sought = -9.0
    codes_ = None
    def colours_(s, o):  # those that I have and the ground has not
        r = slice(max(0, int(o.y - o.h / 2)), int(o.y + o.h / 2) + 1), slice(max(0, int(o.x - o.w / 2)), int(o.x + o.w / 2) + 1); q = s.c[r][s.mask[r]]
        if len(q) < 4: return
        n = np.bincount(q, minlength=32768); bare = np.bincount(s.basec[~s.mask], minlength=32768); a = np.nonzero((n > .04 * len(q)) & (bare < .004 * s.c.size))[0]; s.codes_ = s.codes_ if s.codes_ is not None else np.zeros(32768, bool); s.codes_[a] = True
        for i in a.tolist():  # and their nearest neighbours: pictures are never quite clean
            for d in (1, -1, 32, -32, 1024, -1024):
                if 0 <= i + d < 32768 and bare[i + d] < .004 * s.c.size: s.codes_[i + d] = True
    gone_ = False
    def judge(s, c, good=0.0, bad=0.0, none=0.0):  # what a touch has brought. It may be judged anew when more is known
        k = c[1]
        if c[3]: k.good -= c[3][0]; k.bad -= c[3][1]; k.none -= c[3][2]
        c[3] = good, bad, none; k.good += good; k.bad += bad; k.none += none
    def won(s, a, b): return any(a <= g[0] <= b and g[1] > 0 and g[2][4] >= g[2][3] for g in s.gains[-30:])  # has a number risen that does not rise by itself all the time?
    def dead(s, t, how, sure=False):
        again = t - s.died < 1.2
        if again and not (sure and s.glad): return
        t0 = min(t, s.seen); q = [c for c in s.contacts if t0 - .5 < c[0] <= t + .01 and not c[1].wall()]; s.glad = not sure and s.won(t0 - .35, t); s.gone_ = s.gone_ and not again
        if q: n = max(c[0] for c in q); q = [c for c in q if n - c[0] < .2]
        for c in q: s.judge(c, good=s.glad / len(q), bad=(not s.glad) / len(q))
        if not again: s.died = t
        if not s.glad: s.deaths += 1; s.say(f'dead ({how})', ', '.join(f'{c[1].n}' for c in q)); q or s.body.way == 'line' or (s.edge_(t), s.away(t))
    glad = False
    def away(s, t):  # nobody touched me, but somebody has just left the field: that one must not get away
        for o in {o.n: o for o in s.lost + s.tracks if o.kind and not o.kind.mine and not o.kind.missile and t - o.t < .6 and o.many > 4}.values():
            u, v = o.path[-1][1] + .12 * o.vx, o.path[-1][2] + .12 * o.vy
            if u < s.box[0] + 2 or u > s.box[2] - 2 or v < s.box[1] + 2 or v > s.box[3] - 2: o.kind.keep += 1; s.say(f'{o.kind.n} must not get away')
    def edge_(s, t):  # nobody was near: it was the edge, or a wall
        b = s.body
        for i, d in enumerate((s.x - b.w / 2 - s.box[0], s.box[2] - s.x - b.w / 2, s.y - b.h / 2 - s.box[1], s.box[3] - s.y - b.h / 2)):
            if d < 12: s.edges[i] += 1
    edges = (0, 0, 0, 0)
    def things(s):  # everybody but me: (what, kind, x, y, w, h, vx, vy)
        out = [(o, o.kind, o.b.x, o.b.y, o.w, o.h, o.vx, o.vy) for o in s.tracks if o is not s.me and not o.mine and o.kind and o.many > 1 and not s.writing(o.b) and not o.kind.missile and not (o.kind.mine and s.known and len([1 for z in s.tracks if z.kind is o.kind]) < 3)]
        return out + [(o, k, o.x, o.y, o.w, o.h, 0.0, 0.0) for o, k, small in s.still if small and not s.writing(o) and not any(abs(o.x - e[0]) < 5 and abs(o.y - e[1]) < 5 and s.at < e[2] for e in s.vains)]
    def writing(s, o): return o.y < s.top_ or o.y > s.H - s.low_
    top_ = low_ = 0; reach = 9e9, -9e9
    def learn(s):
        t = s.at
        if s.known is None: return
        if s.edges == (0, 0, 0, 0): s.edges = [0, 0, 0, 0]
        if s.player: s.player.see(t, s.q); return
        if s.body.way == 'line': s.line(t); s.read(t); return
        s.myself(t); s.read(t); s.refine(t)
        if s.known is None: return
        s.stopped(t); b = s.body
        if not s.gone_ and t - s.died > .3:
            for o, k, x, y, w, h, vx, vy in s.things():
                if abs(x - s.x) < (w + b.w) / 2 + 1 and abs(y - s.y) < (h + b.h) / 2 + 1:
                    key = id(o) if isinstance(o, Track) else (round(x / 4), round(y / 4))
                    if s.touched.get(key, -9) < t - .4: s.contacts.append([t, k, (x, y, o), None])
                    s.touched[key] = t
            for i, k in s.lying_at(s.x - b.w / 2 - 2, s.y - b.h / 2 - 2, s.x + b.w / 2 + 2, s.y + b.h / 2 + 2).items():
                if k.large and i not in s.margin:
                    if s.touched.get(('l', i), -9) < t - .6: s.contacts.append([t, k, (s.x, s.y, None), None])
                    s.touched['l', i] = t
        for c in s.contacts:  # what came of it, a third of a second later
            if c[3] or t - c[0] < .35 or s.gone_: continue
            k = c[1]; x, y, o = c[2]; gone = False if o is None else t - o.t > .1 if isinstance(o, Track) else not any(abs(z.x - x) < 3 and abs(z.y - y) < 3 and q is k for z, q, _ in s.still); up = s.won(c[0] - .06, c[0] + .34); s.judge(c, good=1.0 if up else .5 if gone else 0, none=0 if up or gone else .3)
            if not up and not gone and not k.large: s.vains.append((x, y, t + 20)); del s.vains[:-30]; s.laid = -9.0
        for o in list(s.news):  # what has come out of me, just after a key?
            if o.many < 6 and not o.whole and t - o.t < .1: continue
            s.news.remove(o)
            if o.many < 3 or not s.known: continue
            x, y = o.from_; key = next((k for (a, q), (_, was) in zip(s.log[:0:-1], s.log[-2::-1]) for k in q - was if k not in b.keys and .0 < o.born - a < .3), None)
            if abs(x - s.x) < .7 * b.w + 6 and abs(y - s.y) < b.h + 12 and math.hypot(o.vx, o.vy) > 60 and (key or s.fire and s.fire in s.down) and (o.path[-1][1] - s.x) * o.vx + (o.path[-1][2] - s.y) * o.vy > 0:
                o.kind.shot += 1; key = key or s.fire
                if o.kind.shot >= 2 and not o.kind.missile and not o.kind.mine: o.kind.missile = True; s.fire = key; s.shot = [o.vx, o.vy, o.w, o.h]; s.say(f'{key} shoots')
    touched = {}
    def stopped(s, t):
        """Do I stand although a key should move me? Then what lies there is a wall, or it is the edge of the field."""
        b = s.body
        if b.way == 'leaps' or s.gone_ or t - s.seen > .03 or t - s.died < 1: return
        p = [q for q in s.steps_ if t - q[0] < .16 + 1.8 * b.beat]
        if len(p) < 3 or t - p[0][0] < .09 + 1.5 * b.beat: return
        a0, a1 = p[0][0] - b.delay - .06 - 2 * b.glide, t - b.delay; q = [k for a, k in s.log if a <= a0][-1:] + [k for a, k in s.log if a0 < a < a1]; keys = frozenset.intersection(*q); some = frozenset.union(*q)  # those that were down all the time, and those that were down at some time
        want = s.pace_of(keys)
        for ax in (0, 1):
            w = want[ax]; went = p[-1][1 + ax] - p[0][1 + ax]
            if abs(w) < 20 or any(abs(b.keys[k][ax]) > 5 for k in some - keys if k in b.keys): continue
            if went * (w > 0 or -1) > .3 * abs(w) * (t - p[0][0]): s.doubt.pop(ax, 0); continue
            x0, x1, y0, y1 = s.x - b.w / 2, s.x + b.w / 2, s.y - b.h / 2, s.y + b.h / 2
            if ax == 0: x0, x1 = (x1 - 1, x1 + 4) if w > 0 else (x0 - 4, x0 + 1); y0 += 2; y1 -= 2
            else: y0, y1 = (y1 - 1, y1 + 4) if w > 0 else (y0 - 4, y0 + 1); x0 += 2; x1 -= 2
            u, v = s.step_on(s.free_(), s.x, s.y, 3 * (w > 0 or -1) * (ax == 0), 3 * (w > 0 or -1) * (ax == 1)); held = [k for k in keys if k in b.keys]
            if abs(u - s.x) + abs(v - s.y) > 2 and s.free_()[0] is not None:  # it should go on here, but it does not
                s.stuck += 1
                if len(held) > 1 and s.stuck > 2: s.single = True; s.stuck = 0
                elif s.stuck > 2 and s.snug < .9: s.snug = .97; s.stuck = 0; s.freed = None,; s.laid = -9.0
                elif s.stuck > 4: s.stuck = 0; s.bumps.append((s.x + (w > 0 or -1) * (b.w / 2 + 4) * (ax == 0), s.y + (w > 0 or -1) * (b.h / 2 + 4) * (ax == 1), t + 12)); s.freed = None,; s.laid = -9.0
            near = s.lying_at(x0, y0, x1, y1); large = [k for i, k in near.items() if k.large and i not in s.margin]
            for k in large:
                was = k.wall(); k.blocks += 1
                if k.wall() != was: s.say(f'{k.n} lets nobody through'); s.walls_()
            if ax in s.doubt and not s.lying_at(x0 - 2 * (ax == 1), y0 - 2 * (ax == 0), x1 + 2 * (ax == 1), y1 + 2 * (ax == 0)) and x0 > 0 and y0 > s.top_ and x1 < s.W and y1 < s.H - s.low_:
                if all(math.hypot(s.x - e[0], s.y - e[1]) > .5 * max(b.w, b.h) or t - e[2] > .5 for e in s.doubt[ax]): s.doubt[ax].append((s.x, s.y, t))
                if len(s.doubt[ax]) > 2: s.doubt.pop(ax); b.keys = {k: v for k, v in b.keys.items() if abs(v[ax]) < 5}; s.say(f'I go only {"up and down" if ax == 0 else "to the sides"}'); s.laid = -9.0
            elif not large and s.trail.sum() > 100 and not (near and any(not k.large for i, k in near.items() if i not in s.margin)):
                n = 2 * ax + (w > 0); edge = (s.x if ax == 0 else s.y) + (w > 0 or -1) * (b.w if ax == 0 else b.h) / 2; s.limits[n].append(edge)
                if len(s.limits[n]) > 3 and sum((x, y)[ax] * (w > 0 or -1) > edge * (w > 0 or -1) + (ww, hh)[ax] for _, _, x, y, ww, hh, *_ in s.things()) > 1: s.limits[n].clear(); s.bumps.append((s.x + (w > 0 or -1) * (b.w / 2 + 4) * (ax == 0), s.y + (w > 0 or -1) * (b.h / 2 + 4) * (ax == 1), t + 12)); s.freed = None,; s.laid = -9.0
                elif len(s.limits[n]) > 3: e = float(np.median(s.limits[n])); s.box[(0, 2, 1, 3)[n]] = max(0.0, e) if not w > 0 else min(float((s.W, s.H)[ax]), e); s.freed = None,; s.laid = -9.0
    def lying_at(s, x0, y0, x1, y1):  # which of the things that lie there touch this piece of the picture
        if getattr(s, 'lab', None) is None: return {}
        z = s.lab[max(0, int(y0)):max(0, int(math.ceil(y1))), max(0, int(x0)):max(0, int(math.ceil(x1)))]; return {int(i): s.whose[int(i)] for i in np.unique(z) if int(i) in s.whose}
    def read(s, t):
        """The numbers at the upper and lower edge. Only where something changes it is read, before and after: that tells whether it has become more or less, whatever stands beside it."""
        P = s.all_; k = s.k; strips = [(0, int(s.top_ * k)), (P.shape[0] - int(s.low_ * k), P.shape[0])]
        for n, (a, b) in enumerate(strips):
            if b - a < 6: continue
            z = P[a:b]; was = s.strips.get(n)
            if was is None or was[0].shape != z.shape: s.strips[n] = [z.copy(), z, t]; continue
            if off(z, was[1]).max() > 40: was[1] = z.copy(); was[2] = t; continue  # it is just changing
            m = off(z, was[0]) > 60
            if not m.any(): continue
            c = np.nonzero(m.any(0))[0]; r = np.nonzero(m.any(1))[0]; h = max(6, r[-1] - r[0] + 1); cuts = np.nonzero(np.diff(c) > 1.2 * h)[0]
            for u, v in zip([0, *(cuts + 1)], [*cuts, len(c) - 1]):
                x0, x1 = int(c[u]), int(c[v]); q = slice(max(0, r[0] - h // 2 - 2), r[-1] + h // 2 + 3), slice(max(0, x0 - 2), x1 + 3 * h); one, two = s.number(was[0][q], x0), s.number(z[q], x0); place = next((g for g in s.counts if g[0] == n and abs(g[1] - x0) < 4 * h), None)
                if not place: place = [n, x0, collections.deque(maxlen=12), 0, 1, False]; s.counts.append(place)  # .., how often it rose with nobody near me, how often after a touch, whether it counts lives
                place[2].append((was[2], one, two)); ts = [g[0] for g in place[2]]; d = np.diff(ts[-5:]); clock = len(d) > 2 and d.std() < .15 * d.mean() and .4 < d.mean() < 2.1
                if clock: continue
                if one is None or two is None or one == two or not s.known: continue
                touched = any(-.1 < was[2] - g[0] < .5 for g in s.contacts)
                if 0 < one - two < 3 and one < 100 and (touched or s.gone_ or t - s.seen > .05 or t - s.died < .6): place[5] = True; s.dead(t, 'a life less', True)
                elif two > one and not place[5]: place[4 if touched else 3] += 1; s.gains.append((was[2], two - one, place))
            was[0] = z.copy()
    @staticmethod
    def number(z, x0=0):  # the digits in a small piece of the picture, or None when there is something else
        import pc_play as Y
        if Y.Digits.KNOWN is None: Y.Digits.school()
        f = max(1, math.ceil(40 / z.shape[0] * 1.6))
        if f > 1: from PIL import Image; z = np.asarray(Image.fromarray(np.ascontiguousarray(z)).resize((z.shape[1] * f, z.shape[0] * f), Image.BICUBIC))
        q = Y.Digits.cut(z, tall=140); M_, R, D = Y.Digits.KNOWN; tall = max((x[3] for x in q), default=0); out = ''; end = None
        for x in q:
            if x[3] < .7 * tall: continue
            if end is not None and x[0] - end > .5 * tall: break
            v = M_ @ x[4] - .35 * np.abs(R - x[2] / x[3]); best = {}
            for d, e in zip(D, v.tolist()):
                if d: best[d] = max(best.get(d, -1), e)
            r = sorted(best.items(), key=lambda g: -g[1])
            if r[0][1] < .6 or r[0][1] - r[1][1] < .02: return None
            out += r[0][0]; end = x[0] + x[2]
        return int(out) if out else None
    def parted(s, o, t):  # one is not there any more. Was it at me? Has a shot of mine met it?
        if o.kind and o.many > 5 and s.known:  # or has it left the field?
            u, v = o.path[-1][1] + .1 * o.vx, o.path[-1][2] + .1 * o.vy
            for i, out in enumerate((u < s.box[0] + o.w / 2, u > s.box[2] - o.w / 2, v < s.box[1] + o.h / 2, v > s.box[3] - o.h / 2)): o.kind.gone[i] += out
        if s.known and o.kind and not o.kind.mine and not o.kind.missile and o.many > 2 and not s.gone_:
            (x, y), b = o.at(min(t, o.t + .07)), s.body
            if abs(x - s.x) < (o.w + b.w) / 2 + 5 and abs(y - s.y) < (o.h + b.h) / 2 + 5 and s.touched.get(id(o), -9) < o.t - .4: s.contacts.append([o.t, o.kind, (x, y, o), None]); s.touched[id(o)] = o.t
        if s.fire and o.kind and not o.kind.missile and not o.kind.mine:
            if any(z.kind and z.kind.missile and abs(z.path[-1][1] + z.vx * (o.t - z.t) - o.path[-1][1]) < o.w / 2 + 8 and abs(z.path[-1][2] + z.vy * (o.t - z.t) - o.path[-1][2]) < o.h / 2 + 16 and abs(z.t - o.t) < .12 for z in s.tracks + s.lost): o.kind.aim = min(1.0, o.kind.aim + .4)
    # ---------------------------------------------------------------- acting
    def act(s):
        t = s.t.now()
        if s.lead is not None and s.script and t - s.toured > (.9 if s.calm(t - s.toured) else 2.3): s.script = []
        if s.lead is not None and s.script:  # round and round, now wider and now narrower, so that nobody else happens to do the same
            q = t - s.toured; x, y = s.W * (.5 + .3 * math.sin(3.4 * q)), s.H * (.55 + .27 * math.sin(4.7 * q + .6)); s.lead.append((t, x, y)); s.t.point(s.sides[1] + x * s.k, y * s.k)
        if s.script:
            if not hasattr(s, 'step_'): s.step_ = t; s.press(*s.script[0][1])
            if s.cells and s.stage == 1 and s.drilled == s.TRY[0] and 2 < len(s.script) <= 8: s.script = s.script[:1]  # a board: four keys will do to see whether anybody follows
            if t - s.step_ >= s.script[0][0]:
                s.script.pop(0); s.step_ = t
                if s.known is None and s.lead is None and s.stage: s.busy() or s.falls() or s.lines_up()
                if s.known: return
                if s.script and s.known is None and s.lead is None and s.stage:  # where nothing at all has moved since the first one, no key is pressed a second time
                    n = len(s.drilled.split()); before = s.drilled.split()[:n - (len(s.script) + 1) // 2]
                    while len(s.script) > 1 and s.script[0][1] and s.script[0][1][0] in before and s.calm(t - s.since): s.script = s.script[2:] or [(.02, ())]
                if s.script: s.press(*s.script[0][1])
            if s.script: return
        if s.known is None: s.next_stage(t); return
        if s.player: s.player.act(t); return
        if s.body.way == 'line': s.line_way(t); return
        s.choose(t)
        if s.body.way == 'pointer': s.carry(t)
    def next_stage(s, t):
        s.stage += 1
        if s.stage == 1: s.since = t
        if s.old and s.stage < 3 and s.old['body']['way'] in ('held', 'latched'):
            if s.stage == 2 and s.known_again(): s.press(); return
            if s.stage == 1: q = [k for k in s.old['body']['keys']]; s.drilled = ' '.join([*q[::-1], *q][:4]); s.script = s.drill(s.drilled); s.step_ = t; s.press(*s.script[0][1]); return
        if s.lead:  # the pointer has gone round for a while: who went along?
            best = s.whom()
            if best and best[0] > .75: s.meet(best); s.lead = None; return
            s.lead = None; s.since = t
        elif s.stage > 1:
            if not s.busy() and s.falls(): return
            g = s.grows() if not s.busy() else None
            if g and g[0] > .55: s.meet_line(g); s.press(); return
            best = s.who()
            if best and best[0] > (.7 if s.line_there and s.lined < 3 else .45): s.meet(best); s.press(); return
            if s.line_there and s.lined < 3: s.other = s.other if s.bent else not s.other; s.lined += 1; s.zig = True; s.zigs = 0; s.script = s.drill(s.zigzag()); s.since = t; s.stage -= 1; s.step_ = t; s.press(*s.script[0][1]); return
            s.zig = False
            if best and best[0] > .25 and not s.again: s.again = True; s.drilled = s.drilled if len(s.drilled.split()) > 4 else s.TRY[0]; s.stage -= 1; s.script = s.drill(s.drilled); s.step_ = t; s.press(*s.script[0][1]); return  # somebody might: the same once more, together with what was seen the first time
            s.again = False
            s.say('nobody follows yet' + (f' (best {best[0]:.2f})' if best else '')); s.since = t
            if (s.stage - bool(s.asked and not s.first)) % 3 == 2 and hasattr(s.t, 'point') and not s.cells:  # what the manual says comes before the pointer
                s.press(); s.stage -= 1; s.tour(t); return
        q = [s.TRY[s.knack is not None and s.knack['left'] == 'a'], s.TRY[1], s.TRY[0]]; q[not s.first:0] = [' '.join(s.asked)] if s.asked else []; s.drilled = q[(s.stage - 1) % len(q)] if not s.cells or s.asked and s.first or s.again else 'right left up down'; s.script = s.drill(s.drilled); s.step_ = t; s.press(*s.script[0][1])
    def calm(s, secs): return s.base is not None and float((s.age < secs).mean()) < .0004  # has nothing moved for so long?
    cells = False  # what is to be seen looks like a board: then nobody goes after the pointer
    lead = None  # where the pointer was: [(when, x, y)]
    again = False
    def afresh(s):  # something came between: the same keys once more, from the first one
        t = s.t.now(); s.since = t
        if s.lead is not None: s.tour(t)
        else: s.script = [(.06, ()), *s.drill(s.drilled)]; s.step_ = t
    def tour(s, t): s.lead = []; s.script = [(.0, ())] + [(.03, ())] * 60; s.step_ = t; s.toured = t
    def whom(s):  # which one goes where the pointer goes
        L = np.array(s.lead); best = None
        if len(L) < 12: return None
        for kind, path, o in s.chains():
            p = np.array([q for q in path if q[0] > s.since + .1])
            if len(p) < 10: continue
            for e in (.0, .02, .04, .06, .08, .1, .13, .16, .2, .25):
                ok = p[:, 0] - e > L[0, 0]
                if ok.sum() < 10: continue
                fit = []
                for ax in (1, 2):
                    u, v = np.interp(p[ok, 0] - e, L[:, 0], L[:, ax]), p[ok, ax]; du, dv = u - u.mean(), v - v.mean(); k = float((du * dv).sum()) / (float((du * du).sum()) + 1e-6); fit.append((1 - float(((dv - k * du) ** 2).sum()) / (float((dv * dv).sum()) + 1e-6) if np.ptp(v) > .05 * s.W and .8 < k < 1.25 else 0.0, float((u - v).mean())))
                worth = max(f[0] for f in fit) * min(1, ok.sum() / 18)
                if best is None or worth > best[0]: best = worth, (worth, e, 0.0, {}, (0.0, 0.0), [ax for ax in (0, 1) if fit[ax][0] > .75], (fit[0][1], fit[1][1])), kind, o, 'pointer'
        return best
    def ahead(s, since, till, at=None):  # where I shall be: from the place where I was seen, on with the keys that are down already. (x, y, vx, vy)
        b = s.body; (x, y), (vx, vy) = at or (s.x, s.y), (s.vx, s.vy) if not at else s.pace_of(next((k for a, k in reversed(s.log) if a <= since - b.delay), frozenset())); t = since; q = [(a + b.delay, k) for a, k in s.log[-12:]] if not at else [(a + b.delay, k) for a, k in s.log[-150:]]; F = s.free_()
        while t < till - 1e-6:
            d = min(.02, till - t); keys = next((k for a, k in reversed(q) if a <= t + .5 * d), frozenset()); w = s.pace_of(keys)
            if b.glide: a = 1 - math.exp(-d / b.glide); vx += (w[0] - vx) * a; vy += (w[1] - vy) * a
            else: vx, vy = w
            x, y = s.step_on(F, x, y, vx * d, vy * d); t += d
        return x, y, vx, vy
    def pace_of(s, keys):
        b = s.body
        if b.way == 'latched' and not any(k in b.keys for k in keys):
            keys = next((q for _, q in reversed(s.log) if any(k in b.keys for k in q)), ())
        v = [b.keys[k] for k in keys if k in b.keys]; return b.rest[0] + sum(z[0] for z in v), b.rest[1] + sum(z[1] for z in v)
    def step_on(s, F, x, y, dx, dy):
        x1, y1 = min(max(x + dx, F[1]), F[2]), min(max(y + dy, F[3]), F[4])
        if F[0] is None: return x1, y1
        ok = lambda u, v: F[0][min(max(int(v), 0), s.H - 1), min(max(int(u), 0), s.W - 1)]
        if ok(x, y): x1 = x1 if ok(x1, y) else x; y1 = y1 if ok(x1, y1) else y
        return x1, y1
    def free_(s):  # where my middle can be: (a field, or None where there are no walls; from and to on each side)
        b = s.body; key = s.looked, round(b.w), round(b.h), s.snug, len(s.bumps), any(s.at < e[2] for e in s.bumps)
        if getattr(s, 'freed', (None,))[0] == key: return s.freed[1]
        lim = [s.box[0] + b.w / 2 - 1, s.box[2] - b.w / 2 + 1, s.box[1] + b.h / 2 - 1, s.box[3] - b.h / 2 + 1]; m = getattr(s, 'solid', None); f = None; now = [e for e in s.bumps if s.at < e[2]]
        if now and m is not None:
            m = m.copy()
            for x, y, _ in now: m[max(0, int(y - 2)):int(y + 2) + 1, max(0, int(x - 2)):int(x + 2) + 1] = True
        if m is not None and m.any():
            w, h = max(1, int(s.snug * b.w) // 2), max(1, int(s.snug * b.h) // 2); c = np.pad(m.astype(np.int32).cumsum(0).cumsum(1), ((1, 0), (1, 0))); y, x = np.arange(s.H), np.arange(s.W); t_, b_, l_, r_ = np.clip(y - h, 0, s.H), np.clip(y + h + 1, 0, s.H), np.clip(x - w, 0, s.W), np.clip(x + w + 1, 0, s.W); f = c[b_][:, r_] - c[t_][:, r_] - c[b_][:, l_] + c[t_][:, l_] == 0
        s.freed = key, (f, *lim); return s.freed[1]
    def kills(s):  # where my middle must not be
        if getattr(s, 'killed', (None,))[0] is not s.deadly:
            b = s.body; w, h = max(1, int(.9 * b.w) // 2), max(1, int(.9 * b.h) // 2); c = np.pad(s.deadly.astype(np.int32).cumsum(0).cumsum(1), ((1, 0), (1, 0))); y, x = np.arange(s.H), np.arange(s.W); t_, b_, l_, r_ = np.clip(y - h, 0, s.H), np.clip(y + h + 1, 0, s.H), np.clip(x - w, 0, s.W), np.clip(x + w + 1, 0, s.W); s.killed = s.deadly, c[b_][:, r_] - c[t_][:, r_] - c[b_][:, l_] + c[t_][:, l_] > 0
        return s.killed[1]
    def choose(s, t):
        b = s.body
        if s.gone_ or t - s.died < .1: s.press(); return
        s.best_way(t)
    G = 4
    def lay(s, t, fast):
        """For every place how much it is worth to be there: what is good and near, however the way goes; unknown things; and places where I have never been."""
        g, b = s.G, s.body; h, w = s.H // g, s.W // g; F = s.free_(); yy, xx = np.arange(h) * g + g / 2, np.arange(w) * g + g / 2; ok = np.zeros((h, w), bool); ok[np.ix_((yy >= F[3] - g / 2) & (yy <= F[4] + g / 2), (xx >= F[1] - g / 2) & (xx <= F[2] + g / 2))] = True
        if F[0] is not None: ok &= F[0][:h * g, :w * g].reshape(h, g, w, g).any((1, 3))
        L = np.full((h, w), -99.0, np.float32)
        if s.beenat is None: s.beenat = np.full((h, w), -99.0)
        i, j = max(0, int((s.y - b.h * .7) / g)), max(0, int((s.x - b.w * .7) / g)); s.beenat[i:int((s.y + b.h * .7) / g) + 1, j:int((s.x + b.w * .7) / g) + 1] = t; L[ok & (t - s.beenat > 25)] = math.log(.06)
        def put(x0, x1, y0, y1, v): z = L[max(0, int(y0 / g)):max(0, int(y1 / g) + 1), max(0, int(x0 / g)):max(0, int(x1 / g) + 1)]; np.maximum(z, math.log(v), out=z)
        for o, k, x, y, ww, hh, vx, vy in s.things():
            if math.hypot(vx, vy) > 12: continue
            a, c = k.value(); v = a - 1.5 * c
            if v > .03: put(x - (ww + b.w) * .4, x + (ww + b.w) * .4, y - (hh + b.h) * .4, y + (hh + b.h) * .4, v)
        for i, k in s.whose.items():
            if not k.large or i in s.margin or k.wall(): continue
            a, c = k.value(); v = a - 1.5 * c
            if v > .03: m = (s.lab[g // 2::g, g // 2::g][:h, :w] == i); r, q = max(1, round(b.h / 2 / g)), max(1, round(b.w / 2 / g)); m = np.pad(m, ((r, r), (q, q))); m = np.logical_or.reduce([m[a_:a_ + h, q:q + w] for a_ in range(2 * r + 1)]) if h > 2 * r else m; m = np.pad(m[:h, :w], ((0, 0), (q, q))); m = np.logical_or.reduce([m[:, a_:a_ + w] for a_ in range(2 * q + 1)]); L[m] = np.maximum(L[m], math.log(v))
        L[~ok] = -99.0; c = np.float32(.3 * g / max(20.0, fast)); one = [any(abs(v[ax]) > 5 for v in b.keys.values()) for ax in (0, 1)]; slant = all(one) and F[0] is None; Z = np.full((h + 2, w + 2), -99.0, np.float32); Z[1:-1, 1:-1] = L
        for n in range(400):
            m = Z[1:-1, 1:-1].copy()
            if one[0]: np.maximum(m, Z[1:-1, :-2] - c, out=m); np.maximum(m, Z[1:-1, 2:] - c, out=m)
            if one[1]: np.maximum(m, Z[:-2, 1:-1] - c, out=m); np.maximum(m, Z[2:, 1:-1] - c, out=m)
            if slant:
                for u in (slice(None, -2), slice(2, None)):
                    for q in (slice(None, -2), slice(2, None)): np.maximum(m, Z[u, q] - c, out=m)
            m[~ok] = -99.0
            if n % 8 == 7 and np.array_equal(m, Z[1:-1, 1:-1]): break
            Z[1:-1, 1:-1] = m
        s.field = np.exp(m); s.laid = t; s.ok = ok
    def ways(s):  # every way to press the keys that move me: (keys, points a second to the right, down)
        b = s.body; x = [('', (0, 0))] + [(k, v) for k, v in b.keys.items() if abs(v[0]) > abs(v[1])]; y = [('', (0, 0))] + [(k, v) for k, v in b.keys.items() if abs(v[0]) <= abs(v[1])]; return [((i, j), b.rest[0] + v[0] + w[0], b.rest[1] + v[1] + w[1]) for i, v in x for j, w in y]
    def best_way(s, t):
        """All ways to go on that consist of one direction and then another one, each seen through for more than a second."""
        b = s.body; T0 = t + b.delay; x, y, vx, vy = s.ahead(s.seen, T0); W = s.ways(); n = len(W); S, D = s.AHEAD, s.STEP; F = s.free_()
        if F[0] is not None and not F[0][min(max(int(y), 0), s.H - 1), min(max(int(x), 0), s.W - 1)]:  # measured a little wrong: I cannot be in a wall, so I am beside it
            i, j = max(0, int(y) - 7), max(0, int(x) - 7); v, u = np.nonzero(F[0][i:int(y) + 8, j:int(x) + 8])
            if len(v): m = int(np.argmin((v + i - y) ** 2 + (u + j - x) ** 2)); x, y = float(u[m] + j) + .5, float(v[m] + i) + .5
        cut = (1, 2, 3, 5, 8, 12); A, B, C = [np.array(z) for z in zip(*[(i, i, S) for i in range(n)], *[(i, j, c) for i in range(n) for j in range(n) if i != j for c in cut])]; V = np.array([w[1:] for w in W], np.float32); P = np.empty((len(A), S, 2), np.float32); X, Y = np.full(len(A), x, np.float32), np.full(len(A), y, np.float32); U, Z = np.full(len(A), vx, np.float32), np.full(len(A), vy, np.float32); g = 1 - math.exp(-D / b.glide) if b.glide else 1.0; fast = float(np.abs(V).max()); m = max(1, math.ceil(fast * D / 3)) if F[0] is not None else 1
        for i in range(S):
            w = V[np.where(i < C, A, B)]; U += (w[:, 0] - U) * g; Z += (w[:, 1] - Z) * g
            for _ in range(m):
                x1, y1 = np.clip(X + U * D / m, F[1], F[2]), np.clip(Y + Z * D / m, F[3], F[4])
                if F[0] is not None:
                    ok = F[0][np.clip(Y, 0, s.H - 1).astype(int), np.clip(X, 0, s.W - 1).astype(int)]; a = F[0][np.clip(Y, 0, s.H - 1).astype(int), np.clip(x1, 0, s.W - 1).astype(int)]; x1 = np.where(a | ~ok, x1, X); a = F[0][np.clip(y1, 0, s.H - 1).astype(int), np.clip(x1, 0, s.W - 1).astype(int)]; y1 = np.where(a | ~ok, y1, Y)
                X, Y = x1, y1
            P[:, i, 0], P[:, i, 1] = X, Y
        if t - s.laid > .25: s.lay(t, fast)
        s.wonder(t); gain, risk, end, goal = s.worth(P, T0, V, fast, F); total = gain + end - risk; i = int(np.argmax(total + 1e-4 * (A == B) + .02 * np.array([set(filter(None, W[a][0])) == set(s.down) - {s.fire} for a in range(n)])[A])); s.goal = goal(i); s.chosen = float(gain[i]), float(risk[i]), float(end[i]); s.path = P[i]; keys = [k for k in W[A[i]][0] if k]
        if len(keys) == 2 and F[0] is not None: keys = s.one_first(F, keys)
        s.press(*keys, *s.trigger(t))
    def one_first(s, F, keys):  # two keys at once round a corner: only while I am on my way. Who stands goes by one of them
        b = s.body; go = []; moving = math.hypot(s.vx, s.vy) > .4 * max(abs(v) for k in keys for v in b.keys[k])
        for k in keys: v = b.keys[k]; n = max(abs(v[0]), abs(v[1])); x, y = s.step_on(F, s.x, s.y, v[0] / n * 3, v[1] / n * 3); go.append(abs(x - s.x) + abs(y - s.y) > 1)
        if moving or go[0] == go[1] and not s.single: return keys
        return [k for k, g in zip(keys, go) if g] if go[0] != go[1] else [keys[int(s.at / .35) % 2]]
    def wonder(s, t):  # one unknown kind at a time is worth a try
        q = [k for k in {k.n: k for _, k, *_ in s.things()}.values() if not k.mine and not k.missile and k.good + k.bad + k.none < .9 and k.goes >= .3 and k.seen > 4]
        for k in s.kinds: k.curious = False
        if q and t - s.died > 1: min(q, key=lambda k: (k.w * k.h, k.n)).curious = True
    def trigger(s, t):  # the key that shoots, or one that might
        if s.fire: return (s.fire,) if t % .17 < .09 else ()
        q = [k for k in s.FIRE if s.tried.get(k, 0) < 4]
        if not q or t - s.since_known < .1: return ()
        k = q[0]
        if t - s.tapped > .35: s.tapped = t; s.tried[k] = s.tried.get(k, 0) + 1; s.tapping = k
        return (s.tapping,) if t - s.tapped < .08 else ()
    tapped, tapping = -9.0, None
    def worth(s, P, T0, V, fast, F):
        """What each way is worth: (what it touches that is good, what it touches that is bad, what lies ahead at its end), and what it goes for."""
        S, D = P.shape[1], s.STEP; t = T0 + D * np.arange(1, S + 1) - s.at; f = np.exp(-.3 * D * np.arange(1, S + 1)); q = s.things(); b = s.body; n = len(P); gain, risk, end = np.zeros(n, np.float32), np.zeros(n, np.float32), np.zeros(n, np.float32); val = [k.value() for _, k, *_ in q]; good = [i for i in range(len(q)) if val[i][0] - 1.5 * val[i][1] > .05]; bad = [i for i in range(len(q)) if val[i][1] > .12 and i not in good]; alive = np.ones((n, S), np.float32); goals = np.zeros(n, int); names = []
        def places(ix, t):  # where they will be: (times, them, 2)
            a = np.array([q[i][2:8] for i in ix], np.float32); O = a[None, :, :2] + a[None, :, 4:6] * t[:, None, None]
            for j, i in enumerate(ix):
                if q[i][1].bounces: r = s.range_of(q[i][1], *a[j, 2:4]); O[:, j, 0] = s.back(O[:, j, 0], r[0], r[1]); O[:, j, 1] = s.back(O[:, j, 1], r[2], r[3])
            return a, O
        if bad:
            bad.sort(key=lambda i: abs(q[i][2] - s.x) + abs(q[i][3] - s.y) - .5 * math.hypot(q[i][6], q[i][7])); bad = bad[:16]; a, O = places(bad, t); w, h = (a[:, 2] + b.w + D * np.abs(a[:, 4])) / 2, (a[:, 3] + b.h + D * np.abs(a[:, 5])) / 2; p = np.array([val[i][1] for i in bad], np.float32); dx, dy = np.abs(P[:, :, None, 0] - O[None, :, :, 0]) - w, np.abs(P[:, :, None, 1] - O[None, :, :, 1]) - h; e = np.maximum(dx, dy); hit = np.clip(1 - e / 7, 0, 1) ** 2 * .35 + (e < -1) * .65; z = (hit * p).max(2); alive = np.cumprod(1 - .9 * np.minimum(z, 1), 1); risk = 3 * ((np.concatenate([np.ones((n, 1), np.float32), alive[:, :-1]], 1) - alive) * f).sum(1)
        far = max((abs(V[:, 0]).max(), abs(V[:, 1]).max())); one = [abs(V[:, 0]).max() > 5, abs(V[:, 1]).max() > 5]
        if good:
            good.sort(key=lambda i: math.hypot(q[i][2] - s.x, q[i][3] - s.y)); good = good[:24]; a, O = places(good, t); w, h = .85 * (a[:, 2] + b.w + D * np.abs(a[:, 4])) / 2, .85 * (a[:, 3] + b.h + D * np.abs(a[:, 5])) / 2; v = np.array([val[i][0] - 1.5 * val[i][1] for i in good], np.float32); hit = (np.abs(P[:, :, None, 0] - O[None, :, :, 0]) < w) & (np.abs(P[:, :, None, 1] - O[None, :, :, 1]) < h); first = hit.argmax(1); got = hit.any(1); gain = (got * v * f[first] * np.take_along_axis(alive, first, 1)).sum(1)
            go_ = [i for i in good if math.hypot(q[i][6], q[i][7]) > 12][:10]
        if good and go_:  # and those that come along later: where could I meet them?
            J = np.arange(0, 52) * .08; a, O = places(go_, t[-1] + J); E = P[:, -1]; v = np.array([val[i][0] - 1.5 * val[i][1] for i in go_], np.float32); w, h = .85 * (a[:, 2] + b.w) / 2 + .04 * np.abs(a[:, 4]), .85 * (a[:, 3] + b.h) / 2 + .04 * np.abs(a[:, 5]); got = got[:, [good.index(i) for i in go_]]; nx = np.maximum(np.abs(E[:, None, None, 0] - O[None, :, :, 0]) - w, 0) / max(1.0, abs(V[:, 0]).max()); ny = np.maximum(np.abs(E[:, None, None, 1] - O[None, :, :, 1]) - h, 0) / max(1.0, abs(V[:, 1]).max()); need = np.maximum(nx, ny); can = need <= J[None, :, None] + .02; soon = can.argmax(1); ever = can.any(1) & ~got; worth_ = ever * v * f[-1] * np.exp(-.3 * J[soon]) * alive[:, -1:]
            goals = worth_.argmax(1); end = worth_.max(1) + .15 * (worth_.sum(1) - worth_.max(1)); names = go_
        E = P[:, -1]; g = s.G; there = s.field[np.clip(E[:, 1] / g, 0, s.field.shape[0] - 1).astype(int), np.clip(E[:, 0] / g, 0, s.field.shape[1] - 1).astype(int)] * f[-1] * alive[:, -1]; end = np.maximum(end, there) + .15 * np.minimum(end, there)
        if s.deadly is not None:
            z = s.kills()[np.clip(P[:, :, 1], 0, s.H - 1).astype(int), np.clip(P[:, :, 0], 0, s.W - 1).astype(int)]; risk = risk + 3 * (z * f).max(1) * z.any(1)
        if s.fire and s.shot: gain = gain + s.shooting(P, t, f, alive, q, val)
        return gain, risk, end, lambda i: (q[names[goals[i]]][2:4] if names else None)
    def shooting(s, P, t, f, alive, q, val):  # from where would a shot meet somebody?
        ix = [i for i in range(len(q)) if not q[i][1].mine and (q[i][1].aim > .2 or q[i][1].goes > .2 and q[i][1].aim == 0 and q[i][4] > 6)][:30]
        if not ix: return 0
        a = np.array([q[i][2:8] for i in ix], np.float32); O = a[None, :, :2] + a[None, :, 4:6] * t[:, None, None]; sx, sy, w, h = s.shot; ax = 1 if abs(sy) >= abs(sx) else 0; v = (sx, sy)[ax]; rel = v - a[:, 4 + ax]; tt = (O[None, :, :, ax] - P[:, :, None, ax]) / np.where(np.abs(rel) < 20, 20 * np.sign(v), rel); side = 1 - ax; miss = np.abs(O[None, :, :, side] + a[:, 4 + side] * tt - P[:, :, None, side] - (sx, sy)[side] * tt); hit = (tt > 0) & (tt < 2.5) & (miss < a[:, 2 + side] / 2 + 1); p = np.array([.25 if q[i][1].aim < .2 else 1.0 for i in ix]); return .5 * ((hit * p * np.exp(-.5 * np.clip(tt, 0, 3))).max(2) * alive * f).sum(1) * s.STEP / .35
    @staticmethod
    def back(x, lo, hi):  # it turns round at the edge
        w = max(1.0, hi - lo); z = (x - lo) % (2 * w); return lo + np.where(z > w, 2 * w - z, z)
    def told(s): return s.says

class Game:
    """The pupil in front of a game that nobody has explained. It gets past the title and the menu by the words that stand there, finds out what the keys do, plays, and begins anew when it is over.
    Besides those of Mind, TOOLS has read(): [(words, (left, top, right, bottom))] of the window as it stands, size(), click(x, y), tap(key), and menus(): what in the menus of the program begins a game."""
    ENOUGH = 4  # how much a line has to look like the way into the game
    again = None  # the key that has led into the next round
    words_at = np.zeros((1, 1, 3), np.int16)  # the picture whose words were read last
    vain = 0; deaf = False
    def __init__(s, tools, keys='', good=(), bad=()): s.t = tools; s.keys, s.good, s.bad = keys, good, bad; s.mind = None; s.log = []; s.t0 = s.t.now(); s.stage = 'begins'; s.steps = 0; s.pics = collections.deque(maxlen=40); s.since = None; s.over = 0; s.trace = []; s.here = None; s.board = None; s.way = []; s.old = None; s.began = False; s.helped = collections.deque(); s.pressed = collections.Counter()
    def say(s, x): s.log.append((round(s.t.now() - s.t0, 1), x))
    def small(s, p=None): p = p if p is not None else s.t.look(); k = max(1, max(p.shape[:2]) // 160); return np.asarray(p)[k // 2::k, k // 2::k, :3].astype(np.int16)
    def other(s, a, b): return 1.0 if a.shape != b.shape else float((np.abs(a - b).max(2) > 30).mean())  # how much of the picture is another one
    def comes(s, was, secs=1.2, least=.03):  # something has been pressed: is there another picture, and does it stand?
        end = s.t.now() + secs; new = 0
        while s.t.now() < end:
            s.t.wait(.05); new = max(new, s.other(was, s.small()))
            if new > least:
                a = s.small()
                for _ in range(8):  # until it has faded in
                    s.t.wait(.08); b = s.small()
                    if s.other(a, b) < .02: break
                    a = b
                return new
        return new
    def settle(s, secs=5.0):  # a title fades in, and before it there is often nothing at all to be seen. Does it stand still now?
        end = s.t.now() + secs; a = s.small(); calm = 0; since = None
        while (t := s.t.now()) < end:
            s.t.wait(.1); b = s.small(); bare = int((b.max((0, 1)) - b.min((0, 1))).max()) < 40; since = since or (None if bare else t); calm = calm + 1 if not bare and s.other(a, b) < .02 else 0; a = b
            if calm > 2 or since and t - since > 1.5: return calm > 2
        return False
    def begin(s, secs=20, bar=False, once=False):  # ONCE: whoever asks looks for himself whether it goes on now
        """By the words, as a person does it: whatever looks most like the way into the game, until nothing there does any more."""
        import pc_past as P
        t = s.t; done = set(); end = t.now() + secs; n = 0; s.words_at = s.small(); lines = t.read(); often = s.pressed; again = told = False; page = lambda q: {P.read_right(w) for w, _ in q}; own = set(P.read_right(t.title()).split()) if hasattr(t, 'title') else set(); ways = lambda q, done=(): [x for x in P.begins(q, t.size(), done, bar and not (s.began and not s.over)) if x[1] == 'key' or x[0] > 8.5 or not set(P.read_right(x[3]).split()) <= own]  # once it has begun, "New" in the bar along the top only throws away what is going on
        while t.now() < end and not s.helped:
            s.lines = lines
            if P.of_keys(lines): t.tap('escape'); t.wait(.3); lines = t.read(); s.trace.append((round(t.now() - s.t0, 1), 'key', 'escape', 'the keys', 0)); end = end if P.of_keys(lines) is False else 0; continue
            c = sorted((x for x in ways(lines, done) if x[0] >= s.ENOUGH and often[P.read_right(x[3])] < 2 and not (n and not s.over and P.ANEW.search(P.read_right(x[3])))), key=lambda x: 3 * often[P.read_right(x[3])] - x[0])  # what was pressed a moment ago is the heading of the next page now
            if not c:
                if not again or told or t.now() > end - 1: break  # a sentence has said which key begins: then it has begun
                t.wait(.5); s.words_at = s.small(); lines = t.read(); again = False; continue  # the next page may still be fading in
            sure, how, what, words = c[0]; hit = False; often[P.read_right(words)] += 1; told = how == 'key' and sure >= 12
            for h, w in [(how, what)] if how == 'key' else [*([('key', m_[1].lower())] if (m_ := re.match(r'\W*[-:=)]\W*([A-Za-z])', words)) else []), *(one := [('key', '1')] if re.search(r'\b(single|one|1)[ -]?player\b', words, re.I) and any(re.search(r'\bpress\b', w, re.I) for w, _ in lines) else []), *((how, what), ('walk', what))[::-1 if s.deaf else 1], *([('key', words.strip()[0].lower())] if words.strip()[:1].isalpha() else []), *(() if P.asks(lines) else (('key', 'enter'), ('key', 'space')))]:  # some menus only listen to the keys, and some to the letter with which an entry begins. Before "- single player" there stands one that was too small to be read
                if h == 'walk':
                    if (there := s.walk_to(what, lines)) is None: break  # the mark goes round, and it is not to be seen where it is: whatever is pressed now may be "Quit"
                    if not there: continue
                    h, w = 'key', 'enter'
                was = s.small(); t.tap(w) if h == 'key' else t.click(*w); n += 1; new = s.comes(was, .9 if h == 'click' else .7); s.trace.append((round(t.now() - s.t0, 1), h, w, words, round(new, 3)))
                if new < .004 or s.flickers(new): continue
                s.deaf = how == 'click' and h == 'key'  # it does not listen to the mouse: on the next page the keys come first
                s.words_at = s.small(); now = t.read()
                a, b = page(lines), page(now)
                if new > .25 or len(a & b) < .6 * max(len(a), len(b)) or not any(x[1:3] == (how, what) or x[1] == how and x[3] == words for x in ways(now)): s.began = s.began or bool(re.search(r'\b(start|play|begin)', P.read_right(words))); s.say(f'{"pressed " + w if h == "key" else "clicked"} for "{words[:40]}"'); s.way.append([h, w if h == 'key' else [int(v) for v in w], words[:60], round(new, 3)]); lines = now; hit = again = True; stays = len(a & b) > .6 * max(1, min(len(a), len(b))); break
            if hit and once: break
            if hit: done = {(how, what), (how, words)} if stays else set()  # the page is still the same one: it stands in a bar there, beside the game that it has begun
            else: done |= {(how, what), (how, words)}
        s.steps += n; return n
    def flickers(s, new): a = s.small(); return new < .05 and max(s.t.wait(.11) or s.other(a, s.small()) for _ in range(8)) > .5 * new  # as much is another one there all the time: it was not the key
    def as_before(s):
        """The way in is known from the last time: the same words at the same places, without reading a thing."""
        t = s.t; o = s.old; way = o.get('way') or []
        if list(t.size()) != o.get('window'): return False
        for h, w, words, *much in way:  # MUCH: how much of the picture was another one the last time
            was = s.small(); t.tap(w) if h == 'key' else t.click(*w); new = s.comes(was, 1.0, min(.03, .5 * much[0]) if much else .03); s.trace.append((round(t.now() - s.t0, 1), h, w, words, round(new, 3)))
            if new < .004: return False
            s.way.append([h, w, words, *much])
        way and s.say('began it as the last time: ' + ', '.join(f'"{x[2][:24]}"' if x[2] else str(x[1]) for x in way)); return True
    def walk_to(s, at, lines):
        """In a menu that only listens to the keys: the mark goes on from entry to entry until it lies on the one at this place. Every press changes two of them, the one that had it and the one that has it now."""
        t = s.t; box = min((b for _, b in lines if b[0] <= at[0] <= b[2] and b[1] <= at[1] <= b[3]), key=lambda b: b[0] - b[2], default=None)
        if not box: return False
        h = box[3] - box[1]; mid = lambda b: ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2); like = [b for _, b in lines if .55 < (b[3] - b[1]) / h < 1.8]; lists = []
        for ax in (1, 0):  # one below the other, or side by side
            q = [b for _, b in lines if (b in like and (abs(mid(b)[0] - mid(box)[0]) < 1.5 * h or abs(b[2] - box[2]) < h) or abs(b[0] - box[0]) < h / 2 and .3 < (b[3] - b[1]) / h < 3) and abs(mid(b)[1] - mid(box)[1]) < 12 * h] if ax else [b for b in like if abs(mid(b)[1] - mid(box)[1]) < .9 * h]; out = []
            for b in sorted(q, key=lambda b: b[ax]):
                if out and b[ax] < out[-1][ax + 2] - .4 * h: o = out[-1]; out[-1] = min(o[0], b[0]), min(o[1], b[1]), max(o[2], b[2]), max(o[3], b[3])
                else: out.append(b)
            lists.append((len(out), ax, out))
        n, ax, its = max(lists, key=lambda x: (x[0], x[1]))
        if n < 2: return False
        me = next(i for i, b in enumerate(its) if b[ax] <= mid(box)[ax] <= b[ax + 2])
        def seen(): p = t.look(); return p, getattr(p, 'x', 0), getattr(p, 'y', 0), np.asarray(p)[..., :3].astype(np.int16)
        def beats():  # the one that grows brighter and darker by itself is the one that has the mark
            f = [seen()]
            for _ in range(3): t.wait(.09); f.append(seen())
            q = [s.moved(f[0], x, its, h, ax)[0] for x in f[1:]]; d = [max(x[i] for x in q) for i in range(n)] if all(q) else [0.0] * n; i = max(range(n), key=lambda i: d[i]); return d, i if d[i] > .04 and all(x < .25 * d[i] for j, x in enumerate(d) if j != i) else None
        rest, at_ = beats(); alive = at_ is not None; at_ = at_ if alive else s.marked(seen(), its); went = False; down = True; still = 0; pair = set(); end = t.now() + 6; been = {at_}  # REST: what changes there by itself
        for _ in range(2 * n + 4):
            if at_ == me: return True
            if t.now() > end: break
            if at_ is not None: down = at_ < me  # where it is not to be seen, it goes on the same way
            a = b = seen(); t.tap((('left', 'right'), ('up', 'down'))[ax][down]); t.wait(.1)
            for _ in range(6):  # until the mark has arrived
                was, b = b, seen()
                if was is not a and max(s.moved(was, b, its, h, ax)[0] or [0]) < .01: break
                t.wait(.04)
            if alive:  # it tells by itself where it is
                was, at_ = at_, beats()[1]; s.trace.append((round(t.now() - s.t0, 1), 'walk', f'{was} {at_} to {me}', '', 0)); stays = at_ == was is not None; still = still + 1 if stays else 0; went |= at_ != was
                if still > 1 or None not in (was, at_) and min(was, at_) < me < max(was, at_) or at_ not in (was, None) and at_ in been: break  # it does not listen to these keys, or it goes past this one, or it has been everywhere: then this is no entry
                been.add(at_); continue
            d, now, two = s.moved(a, b, its, h, ax); s.trace.append((round(t.now() - s.t0, 1), 'walk', f'{at_} {now} to {me}', '', round(max(d or [0]), 3)))
            if d is None: return None if went else False
            d = [max(0.0, x - 1.5 * r) for x, r in zip(d, rest or d)]
            if max(d) < .02:  # it does not go on from the last one to the first one, or it does not listen to these keys
                still += 1; down = not down; at_ = None
                if still > 1: break
                continue
            if now is None and len(two) == 2: now = min(two - {at_}) if at_ in two else min(two - pair) if len(two & pair) == 1 else None  # from one to the next, and on to the one after it
            still = 0; went = True; at_ = now; pair = two
        return None if went else False
    @staticmethod
    def moved(a, b, its, h, ax):  # a key was pressed: (how much of each entry is another one now, with what stands beside it; which one has the mark now)
        if a[3].shape != b[3].shape: return None, None, set()
        gap = lambda i, j: 3 * h if ax or not 0 <= max(i, j) < len(its) or min(i, j) < 0 else max(0, (its[max(i, j)][0] - its[min(i, j)][2]) * (.65 if j < i else .35)); cut = lambda p, i, e=1: p[3][max(0, int(its[i][1] - p[2])):max(0, int(its[i][3] - p[2])), max(0, int(its[i][0] - p[1] - e * gap(i, i - 1))):max(0, int(its[i][2] - p[1] + e * gap(i, i + 1)))].reshape(-1, 3); area = [max(1.0, (x1 - x0) * (y1 - y0)) for x0, y0, x1, y1 in its]
        diff = [np.abs(cut(a, i) - cut(b, i)).max(1) > 30 for i in range(len(its))]; d = [float(m.sum()) / z for m, z in zip(diff, area)]; hit = sorted((i for i, x in enumerate(d) if x > max(.02, .3 * max(d))), key=lambda i: -d[i])[:2]
        if not hit: return d, None, set()
        code = lambda z: (z[:, 0] >> 5) * 64 + (z[:, 1] >> 5) * 8 + (z[:, 2] >> 5); count = lambda p, i, e: np.bincount(code(cut(p, i, e)), minlength=512); ground = int(sum(count(b, i, 1) for i in range(len(its))).argmax()); worth = np.zeros(512); rest = [i for i in range(len(its)) if i not in hit]
        for i in rest: q = count(b, i, 0); q[ground] = 0; worth += .5 / len(rest) * (q > .1 * max(1, q.max()))
        worth[ground] = 1.0; calm = lambda p, i: float(worth[code(cut(p, i))[diff[i]]].sum()) / area[i]  # the ground 1, letters like those of the others a half, anything else nothing: what the mark is made of
        gain = [calm(b, i) - calm(a, i) for i in hit]; sure = len(hit) == 1 or max(gain) - min(gain) > .25 * (d[hit[0]] + d[hit[1]]) * .5; return d, hit[int(np.argmin(gain))] if sure and min(gain) <= 0 else None, set(hit)  # one entry alone, and it is plainer than before: the mark has left it for a place that is not among them
    @staticmethod
    def marked(p, its):  # the entry that differs from all the others, in its colour or in what lies under it
        f = []
        for x0, y0, x1, y1 in its:
            z = p[3][max(0, int(y0 - p[2])):max(0, int(y1 - p[2])), max(0, int(x0 - p[1])):max(0, int(x1 - p[1]))].reshape(-1, 3)
            if len(z) < 20: return None
            c, n = np.unique(z >> 5, axis=0, return_counts=True); g = c[n.argmax()] * 32 + 16; ink = z[np.abs(z - g).max(1) > 60]; f.append(np.r_[np.median(ink, 0) if len(ink) > 9 else g, g])
        if len(f) < 3: return None
        D = np.abs(np.array(f)[:, None] - np.array(f)[None]).max(2); d = np.array([np.median(np.delete(D[i], i)) for i in range(len(f))]); i = int(d.argmax()); rest = np.delete(np.delete(D, i, 0), i, 1); return i if d[i] > 60 and float(np.percentile(rest, 90)) < .5 * d[i] else None
    def blind(s, what, least=.02):  # nothing says how it begins: what most games begin with
        import pc_past as P
        if what[0] != 'menu' and P.asks(getattr(s, 'lines', ())): s.say('it shows terms or an offer: that is for the person to decide'); return 0
        how, w = what; was = s.small(); size = s.t.size()
        if how == 'menu': w()
        elif how == 'key': s.t.tap(w)
        else: s.t.click(*(w or (s.t.mid() if hasattr(s.t, 'mid') else (size[0] // 2, size[1] // 2))))
        new = s.comes(was, .6); s.trace.append((round(s.t.now() - s.t0, 1), how, 'menu' if how == 'menu' else w, '', round(new, 3))); new > least and (s.say(f'{"the menu" if how == "menu" else w or "a click"} changes something'), how != 'menu' and not s.mind and s.way.append([how, w if how == 'key' else [int(v) for v in w or (size[0] // 2, size[1] // 2)], '', round(new, 3)])); return new
    def leaf(s, way, far):  # it has turned over a page: as long as there is always another one, and none that says how the game begins, the same once more
        for i in range(6):
            s.settle(1.5)
            if n := s.begin(8): return n
            if i > 4 or way[0] == 'menu' or s.helped or s.blind(way, far) <= far: return 0
        return 0
    scale = 1, 0, 0  # how the last picture that was shown lies in the window: so many times smaller, and where it begins
    def help(s, how, what):
        """Somebody who sees the picture says what is to be done here: 'key' and which one, or 'click' and a place in the picture shown last."""
        j, x, y = s.scale; s.helped.append((how, what if how == 'key' else (int(what[0] * j + x), int(what[1] * j + y))))
    taught = ()  # what somebody has said, each with the picture that stood there then
    def as_told(s):  # the same picture stands there once more: so the same is to be done, and nobody has to say it a second time
        now = s.small()
        for was, h, w in reversed(s.taught):
            if s.other(was, now) < .02:
                s.t.tap(w) if h == 'key' else s.t.click(*w); new = s.comes(now, 1.2, .004); s.trace.append((round(s.t.now() - s.t0, 1), h, w, 'as told before', round(new, 3)))
                if new >= .004: s.say(f'{"pressed " + w if h == "key" else "clicked"} as told before'); s.settle(1.0); return True
        return False
    def led(s):  # that is done, and kept for the next time
        while s.helped:
            h, w = s.helped.popleft(); was = s.small(); s.t.tap(w) if h == 'key' else s.t.click(*w); new = s.comes(was, 1.2, .004); s.trace.append((round(s.t.now() - s.t0, 1), h, w, 'as told', round(new, 3))); new >= .004 and setattr(s, 'taught', (*s.taught[-9:], (was, h, w))); s.way.append([h, w if h == 'key' else list(w), '', round(new, 3)]); s.say((f'pressed {w}' if h == 'key' else f'clicked {w[0]},{w[1]}') + ' as told' + ('' if new >= .004 else ', and nothing has changed'))
        s.settle(1.5); s.begin(8)
    def play(s):
        """Into the game, and then it plays. As often as somebody says what is to be done, it begins to learn anew from there."""
        import pc_past as P
        if s.helped: s.first = s.t.which() if hasattr(s.t, 'which') else None; tries = [*(q := s.t.menus()), *(x for x in getattr(s.t, 'blind', P.BLIND) if x not in q)]
        else: tries = s.enter()
        while s.goes(tries): s.over = 0
    TRIES = 45  # so many seconds it looks for the way by itself
    def enter(s):
        import pc_past as P
        has = lambda n: hasattr(s.t, n); mark = lambda x: s.trace.append((round(s.t.now() - s.t0, 1), x, '', '', 0)); has('large') and s.t.large(); mark('large'); calm = s.settle(); mark('settled'); quick = s.old and s.as_before(); n = len(s.way) if quick else s.begin(); mark('begun'); menus = s.t.menus()
        if not n and not menus and calm and (bar_ := s.in_the_bar()) and s.stands() and s.blind(bar_[0], .004) > .004: n = s.begin(8, True)
        mark('menus'); tries = [*menus, *(q := [('key', k) for k in s.keys.partition('|')[2].split()][:2]), *(x for x in getattr(s.t, 'blind', P.BLIND) if x not in menus and x not in q)]; s.here = s.first = s.t.which() if has('which') else None
        runs = not n and calm and tries and not menus and not s.stands(); runs and mark('it moves already')
        if runs:  # a title in which something moves, or the game itself, and there these two do no harm
            a = s.small(); s.t.wait(.3); far = max(.12, 3 * s.other(a, s.small()))
            for k in ('enter', 'space'):
                tries = [x for x in tries if x != ('key', k)]
                if s.blind(('key', k), far) > far: n = s.leaf(('key', k), far); break
        while not n and calm and tries and not menus and not runs:  # no word says how, and nothing moves: a title. A program with menus shows its board at once
            way = tries.pop(0)
            if (new := s.blind(way)) > .02: n = s.leaf(way, max(.1, .5 * new)); break
        n and s.settle(1.5); return tries
    def goes(s, tries):  # True: somebody has said how it goes on
        import pc_past as P
        left = not s.helped and not s.began and P.asks(getattr(s, 'lines', ())) and s.stands(); s.helped and s.led(); s.here = s.t.which() if hasattr(s.t, 'which') else None; begun = s.t.now(); s.stage = 'learns'; m = s.mind = Mind(s.t, s.keys, s.good, s.bad); s.old and s.old.get('mind') and m.recall(s.old['mind']); m.knack = (s.old or {}).get('falls'); s.cells_seen(m); drills = idle = checks = 0; heard = 0; tried_ = False; still = lost = None; read = -9.0
        if left: s.stage = 'waits for you'; return False  # terms or an offer: trying out the keys could agree to them
        def nobody():  # True: here the pupil comes to its end
            nonlocal idle, tried_
            if s.helped: return
            if s.t.now() - begun > s.TRIES: s.stage = 'waits for you'; return True
            if s.taught and s.as_told(): s.anew(); return
            if s.a_board(): return True  # before anything else is pressed: beside a board that lies there ready stands "Start over"
            if drills == 1 and m.asked and not m.first: return  # first the keys that the manual names
            idle += s.waits()
            if s.other(s.words_at, s.small()) > .004 and s.begin(8, not tried_): tried_ = True; s.anew(); return  # what was read already says nothing new
            if idle > 1 or idle and not tries: s.stage = 'waits for you'; return True  # nothing moves by itself, and nobody follows: here somebody has to think
            tried_ = True; new = 0
            if not tries: s.stage = 'nobody follows the keys'; s.t.wait(.05); return
            while tries and new < .02 and not s.helped: way = tries.pop(0); new = s.blind(way)
            if (s.leaf(way, .25) if new > .25 else s.begin()) or new > .02: s.anew()
        while True:
            if s.helped: m.press(); return True
            m.round(); t = s.t.now()
            if s.here and s.t.which() != s.here: m.press(); s.asked(); continue
            for x in m.says[heard:]: s.log.append((round(x[0] + m.begun - s.t0, 1), x[1]))
            heard = len(m.says)
            if m.known is None:
                if m.stage > drills + 1:  # a whole round of keys, and nobody has followed
                    drills = m.stage - 1; m.press()
                    if nobody(): return bool(s.helped)  # a word that came in this very moment counts
                    m.afresh()
                continue
            if s.stage != 'plays':
                if m.cells and not m.player and s.waits() and s.a_board(): return  # tiles that move with the keys and stand still otherwise: there one has to think, not to be quick
                if checks < 2 and not m.player and ((new := s.other(s.words_at, s.small()) > .01) or s.a_mark()):  # another picture than the one whose words were read
                    checks += 1; m.press(); lines = getattr(s.t, 'read_in', s.t.read)() if new else s.lines; s.words_at = s.small()
                    if any(x[0] >= 7 for x in P.begins(lines, s.t.size(), (), False)): m.known.mine = False; m.known = None; m.stage = 0; m.lined = 0; m.zig = False; s.say('only a menu in which something moves'); s.begin(); s.anew(); continue
                if m.body.way == 'pointer' and len(m.body.axes) > 1 and s.waits(): s.stage = 'waits for you'; s.say('it draws a pointer of its own, and nothing else moves'); return True
                s.stage = 'plays'; s.since = t; s.say('plays'); s.pressed.clear()
            # is it over? I am gone for good, or nothing on the screen moves although I press keys
            lost = (lost or t) if m.gone_ or t - m.seen > .3 else None; q = float((m.age < 1.2).mean()); still = (still or t) if q < .0004 else None
            if s.again and lost and t - lost > .4 and t - read > 3:  # what led on the last time leads on again: nothing has to be read for that
                read = t; m.press(); was = s.small(); s.t.tap(s.again); new = s.comes(was, .5); s.trace.append((round(t - s.t0, 1), 'key', s.again, 'as before', round(new, 3)))
                if new > .02: s.anew(); still = lost = None
                else: s.vain += 1; s.again, read = (s.again, t - 2.6) if s.vain % 3 else (None, -9.0)  # it may not listen yet
                continue
            if (lost and t - lost > 1.6 or still and t - still > 1.5) and t - read > 3:
                read = t; m.press(); s.over += 1; n_ = len(s.trace); s.pressed.clear(); tried = int(s.as_told()) or s.begin(8); s.again = s.trace[-1][2] if tried == 1 and s.trace[-1][1] == 'key' and len(s.trace) == n_ + 1 else None
                if not tried: [s.blind(('key', k)) for k in (('space', 'enter')[s.over % 2],)]
                s.anew(); still = lost = None
    def in_the_bar(s):  # "Game" at the top of a window that tells nothing about its menus
        import pc_past as P
        return [('click', ((b[0] + b[2]) // 2, (b[1] + b[3]) // 2)) for w, b in s.lines if b[3] < min(95, .2 * s.t.size()[1]) and P.read_right(w) == 'game'][:1]
    lines = (); live = False
    def a_mark(s):  # what follows the keys stands beside a line of a list that was read there: it is the mark of a menu
        m = s.mind; p = s.t.look(); x, y = getattr(p, 'x', 0) + m.sides[1] + m.x * m.k, getattr(p, 'y', 0) + m.y * m.k; q = [b for _, b in s.lines]
        return any(b[1] <= y <= b[3] and b[0] - 3 * (b[3] - b[1]) <= x <= b[2] + 3 * (b[3] - b[1]) and len({c[1] // max(1, c[3] - c[1]) for c in q if abs(c[0] - b[0]) < (b[3] - b[1]) / 2}) > 2 for b in q)
    def waits(s): s.mind.press(); s.t.wait(.3); return s.stands()  # nothing moves while no key is down: it is my turn
    def stands(s): a = s.small(); s.t.wait(.45); return s.other(a, s.small()) < .0005
    def cells_seen(s, m):  # does it look like a board? Found out beside the first keys: then fewer of them are tried
        if not hasattr(s.t, 'board'): return
        import threading, pc_board as B
        p = s.t.look(); p = np.asarray(p)[..., :3].copy() if p is not None else None
        def f():
            g = B.grid(p)
            if g and (g[0][-1] - g[0][0]) * (g[1][-1] - g[1][0]) > .3 * p.shape[0] * p.shape[1] and B.real(p, *g): m.cells = True
        p is not None and threading.Thread(target=f, daemon=True).start()
    def a_board(s):  # nobody follows, and what is to be seen are cells: then somebody who thinks has to say where to click
        if s.live or not hasattr(s.t, 'board') or not (b := s.t.board()): return False
        s.mind and s.mind.press()
        if all(b.alive(s.t.wait) for _ in range(3)): s.live = True; s.mind and setattr(s.mind, 'cells', False); s.say('cells as on a board, but things go about there by themselves'); return False  # what turns a stone over is through with it after a second
        s.board = b; s.stage = 'a board'; s.say(f'a board: {len(b.rows)} rows, {len(b.rows[0])} columns'); return True
    def asked(s):  # a question, a list of the best, or a new window has come up: it is dealt with like a title
        w = s.t.which(); s.say(f'another window: "{s.t.title()[:50]}"'); s.settle(1)
        if not s.begin(6, True) and w != s.first:
            for k in ('enter', 'escape'): s.t.which() == w and s.blind(('key', k))
        s.here = s.t.which(); s.anew()
    def anew(s):  # another picture stands there: the ground has to be seen anew, what is known of everybody stays
        m = s.mind; m.base = None; m.tracks, m.lost, m.news = [], [], []; m.me = None; m.at = -1.0; m.contacts.clear(); m.top_ = m.low_ = 0
        if m.player: m.knack = m.player.knack(); m.player = m.known = m.lead = None; m.stage = 0; m.script = []; m.film.clear(); m.since = s.t.now()  # the well is looked for anew: there may be another picture behind it
        if m.known: m.gone_ = True; m.sought = -9.0
    def kept(s):
        m = s.mind; k = m.kept() if m and m.known and m.body.way in ('held', 'latched') else None; f = m and (m.player.knack() if m.player else m.knack); return {'way': s.way[:12], 'window': list(s.t.size()), **({'mind': k} if k else {}), **({'falls': f} if f else {})}
    def name(s, good=(), bad=()): s.good, s.bad = (*s.good, *good), (*s.bad, *bad); s.mind and s.mind.name(good, bad)
    def seen_(s):  # the kinds that are to be seen now, the most telling ones first: [(kind, how many, what I hold of it)]
        m = s.mind; q = [k for _, k, *_ in m.things()] + [k for i, k in m.whose.items() if k.large and i not in m.margin and k.blocks + k.good + k.bad > .3]; n = collections.Counter(k.n for k in q); out = []
        for i, many in n.items():
            k = m.kinds[i]; g, b = k.value(); proven = bool(k.named) or k.good + k.bad + k.none + k.blocks > .9; what = 'wall' if k.wall() else 'good' if g - 1.5 * b > .3 else 'bad' if b > .35 else 'no matter'; out.append((k, many, what + ('' if proven else '?')))
        return sorted(out, key=lambda x: (x[2].endswith('?'), -x[1]))[:10]
    def knows(s):
        """What it has found out so far, in words."""
        m = s.mind
        if not m or not m.known: return ''
        if m.player: return m.player.told()
        b = m.body; hand = 'the pointer' if b.way == 'pointer' else ' '.join(m.means.get(k, k) for k in b.keys) + ('' if b.way == 'held' else ' (one press, and it keeps going)' if b.way == 'latched' else ' (it is the end of a line that grows)' if b.way == 'line' else ' (it falls, this lifts it)')
        return f'your figure: {m.colour(m.known.look)}, {b.w * m.k:.0f}x{b.h * m.k:.0f} points; it follows {hand}' + (f'; {m.fire} shoots' if m.fire else '') + '\n' + '; '.join(f'{k.n} {what} ({m.colour(k.look)}, {k.w * m.k:.0f}x{k.h * m.k:.0f}, {many} there)' for k, many, what in s.seen_())
    def shown(s):
        """The newest picture, with everything in it that it has made out: yellow the figure, green good, red bad, white not known yet, blue a wall, each with the number of its kind."""
        from PIL import Image, ImageDraw
        m = s.mind; p = np.asarray(m.all_ if m and hasattr(m, 'all_') else s.t.look())[..., :3]; s.looked = p.copy(); j = max(1, -(-max(p.shape[:2]) // 1560)); o_ = getattr(s.t, 'p', None); s.scale = j, getattr(o_, 'x', 0), getattr(o_, 'y', 0); im = Image.fromarray(np.ascontiguousarray(p[::j, ::j])); d = ImageDraw.Draw(im)
        if not m or not m.known: return im
        if m.player: b = m.player; l, r = b.walls or (b.x0, b.x1); q = m.k / j; d.rectangle([m.sides[1] / j + l * q - 2, 0, m.sides[1] / j + r * q + 2, (b.floor or m.H) * q + 2], outline=(255, 225, 0), width=2); return im
        q = m.k / j; o_ = m.sides[1] / j; box = lambda x, y, w, h, c, n='': (d.rectangle((o_ + (x - w / 2) * q - 2, (y - h / 2) * q - 2, o_ + (x + w / 2) * q + 2, (y + h / 2) * q + 2), outline=c, width=2), n and d.text((o_ + (x + w / 2) * q + 4, (y - h / 2) * q - 4), n, fill=c)); of = {k.n: what for k, _, what in s.seen_()}; told = collections.Counter()
        for _, k, x, y, w, h, *_ in m.things():
            told[k.n] += 1; c = {'good': (60, 255, 90), 'bad': (255, 60, 60), 'wall': (90, 150, 255)}.get(of.get(k.n, '').rstrip('?'), (255, 255, 255)); told[k.n] < 13 and box(x, y, w, h, c, str(k.n) if told[k.n] < 4 else '')
        m.gone_ or box(m.x, m.y, m.body.w, m.body.h, (255, 225, 0), 'you'); return im
    def stands_there(s):
        """What was read there last, with its place in the picture that was shown: [(words, x, y)], what may lead on first."""
        import pc_past as P
        j, x, y = s.scale; good = {w.strip(): n for n, _, _, w in reversed(P.begins(s.lines, s.t.size()))}; return [(w, X, Y) for w, b in sorted(s.lines, key=lambda l: -good.get(l[0].strip(), 0)) if (X := round(((b[0] + b[2]) / 2 - x) / j)) >= 0 and (Y := round(((b[1] + b[3]) / 2 - y) / j)) >= 0]  # not what stands above the page, on the bar of the browser
    def told(s): return '; '.join(x for _, x in s.log[-6:] if x != 'plays') + f' | {s.state()}' + (f'\n{s.board}' if s.board else f'\n{s.knows()}' if s.stage == 'plays' else '')
    def state(s): m = s.mind; return f'{s.stage}' + (f', {m.deaths} times dead' if m and m.deaths else '')
