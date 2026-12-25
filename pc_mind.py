"""The pupil: it learns a game that nobody has explained, while it plays it, in a few seconds.

It sees pictures and may press keys, nothing else. First it watches for a moment, then it presses the keys one after the other and sees what answers to them: that is itself.
From then on it plays, and learns from what comes of it: what is gone after a touch and brings points is good, what costs a life is bad, what cannot be walked through is a wall.
Ten times in a second or more it thinks through several hundred ways to go on, each more than a second long, with everybody else going on as they do now, and takes the best.

  Mind(tools, keys='', good=(), bad=())   tools: look() the newest picture with .at, hold('left+space'), now(), wait(secs)
  .play(secs)                              learns and plays. .told() what it has found out, in words. .good and .bad: colours that somebody has named
Everything is measured in points of a picture that is at most WIDE points wide."""
import collections, math
import numpy as np
WIDE = 400
_w = np.clip(1 - np.abs(((np.arange(32) * 8 + 4) / 127.5)[:, None] - np.arange(3)), 0, 1).astype(np.float32)
SHADE = (_w[:, None, None, :, None, None] * _w[None, :, None, None, :, None] * _w[None, None, :, None, None, :]).reshape(32768, 27)  # for every colour, how much it is like each of 27 plain ones
def codes(q): q = q >> 3; return (q[..., 0].astype(np.int32) << 10) | (q[..., 1].astype(np.int32) << 5) | q[..., 2]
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
def blobs(m, code, least=5, close=1):  # each part of the field, with its place and its colours
    L, l, t, r, b, _ = parts(m, close); k = len(l)
    if not k: return []
    q = L[m]; n = np.bincount(q, minlength=k); c = SHADE[code[m]]; o = np.argsort(q, kind='stable'); at = np.concatenate([[0], np.cumsum(n)[:-1]]); look = np.add.reduceat(np.concatenate([c[o], np.zeros((1, 27), np.float32)]), np.minimum(at, len(o)), axis=0) / np.maximum(n, 1)[:, None]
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
    def __init__(s, t, b): Track.N += 1; s.n = Track.N; s.path = collections.deque([(t, b.x, b.y)], maxlen=60); s.all = [(t, b.x, b.y)]; s.b = b; s.t = s.born = t; s.vx = s.vy = 0.0; s.kind = None; s.votes = collections.Counter(); s.many = 1; s.touch = -9.0; s.w, s.h = b.w, b.h; s.from_ = b.x, b.y; s.still = t; s.beside = None; s.with_ = 0; s.mine = False; s.same = 0; s.whole = False; s.turned = None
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
    def __init__(s): s.keys = {}; s.delay, s.glide, s.way, s.fit = .08, 0.0, 'held', 0.0; s.rest = (0.0, 0.0); s.jump = None; s.w = s.h = 12.0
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

class Mind:
    TRY = ('right left right left up down up down', 'd a d a w s w s'); FIRE = 'space ctrl x z'.split(); AHEAD, STEP = 20, .065
    def __init__(s, tools, keys='', good=(), bad=(), wide=WIDE):
        s.t = tools; s.wide = wide; s.log = [(-99.0, frozenset())]; s.down = frozenset(); s.kinds = []; s.tracks = []; s.lost = []; s.me = None; s.body = Body(); s.base = None; s.at = -1.0; s.rounds = 0; s.says = []; s.script = []; s.stage = 0; s.hints = [tuple(good), tuple(bad)]; s.asked = keys.split()
        s.still = []; s.looked = -9.0; s.dirty = True; s.x = s.y = s.vx = s.vy = 0.0; s.seen = -9.0; s.deaths = 0; s.died = -9.0; s.contacts = collections.deque(maxlen=60); s.numbers = {}; s.score = None; s.gains = []; s.floor = None; s.trail = None; s.field = None; s.fire = None; s.shot = None; s.news = []; s.begun = None; s.known = None; s.goal = None; s.tried = {}; s.visited = {}; s.took = 0.0; s.doubt = {}; s.stuck = 0; s.single = False; s.snug = .8; s.bumps = collections.deque(maxlen=12); s.strips = {}; s.counts = []; s.limits = [collections.deque(maxlen=9) for _ in range(4)]; s.lab = None; s.laid = -9.0; s.deadly = None; s.beenat = None; s.vains = []
    def say(s, *a): s.says.append((round(s.t.now() - s.begun, 1), ' '.join(map(str, a))))
    def press(s, *keys):
        q = frozenset(k for k in keys if k)
        if q != s.down: s.t.hold('+'.join(sorted(q))); s.down = q; s.log.append((s.t.now(), q))
    def play(s, secs):
        end = s.t.now() + secs
        while s.t.now() < end: s.round()
        s.press()
    def round(s):
        if s.begun is None: s.begun = s.t.now(); s.plan_first()
        p = s.t.look()
        if p is None or p.at <= s.at: s.t.wait(.005); return False
        s.rounds += 1; s.see(p); s.learn(); s.act(); return True

    # ---------------------------------------------------------------- seeing
    def see(s, p):
        k = s.k = max(1, math.ceil(max(p.shape[:2]) / s.wide)); q = np.asarray(p)[k // 2::k, k // 2::k, :3]; t = p.at; dt = t - s.at if s.at > 0 else 0.0; s.at = t; c = codes(q); s.q, s.c = q, c; s.whole = np.asarray(p)[..., :3]
        if s.base is None or s.base.shape != q.shape: s.base = q.copy(); s.last = q; s.age = np.full(q.shape[:2], 9.0, np.float32); s.basec = c.copy(); s.often(); s.H, s.W = q.shape[:2]; s.box = [0.0, 0.0, float(s.W), float(s.H)]; s.dirty = True
        same = off(q, s.last) < 12; s.age = np.where(same, s.age + dt, 0); s.last = q; d = off(q, s.base) > 26
        if d.any():
            f = s.freq; g = (c >> 11 & 15) << 8 | (c >> 6 & 15) << 4 | (c >> 1 & 15); b = s.basec; h = (b >> 11 & 15) << 8 | (b >> 6 & 15) << 4 | (b >> 1 & 15); bare = d & (f[g] > 3 * f[h] + .002); old = d & (s.age > 1.3)
            if s.me and s.known: x, y, w, h_ = s.x, s.y, s.body.w * .75 + 2, s.body.h * .75 + 2; old[max(0, int(y - h_)):int(y + h_) + 1, max(0, int(x - w)):int(x + w) + 1] = False
            new = bare | old
            if new.any(): s.base[new] = q[new]; s.basec[new] = c[new]; d &= ~new; s.dirty = True
        if s.rounds % 40 == 1: s.often()
        s.mask = d; found = blobs(d, c, close=2); s.follow(t, found, dt)
        if s.dirty and t - s.looked > .2: s.looked = t; s.dirty = False; s.lying()
    def often(s): b = s.basec; g = (b >> 11 & 15) << 8 | (b >> 6 & 15) << 4 | (b >> 1 & 15); s.freq = np.bincount(g.ravel(), minlength=4096) / g.size  # how much of the picture has each colour
    def kind_of(s, b, large=False, whole=False):
        cut = b.x - b.w / 2 < 2 or b.y - b.h / 2 < 2 + s.top_ or b.x + b.w / 2 > s.W - 3 or b.y + b.h / 2 > s.H - 3 - s.low_; like = (lambda k: unlike(k.look, b.look) * 2) if large else lambda k: k.like(b, cut, whole); best = min((k for k in s.kinds if k.large == large), key=like, default=None)
        if best is None or like(best) > .42: best = Kind(len(s.kinds), b); best.large = large; s.kinds.append(best)
        elif not cut and best.seen < 60 and b.n > .5 * best.n_: a = 1 / (min(best.seen, 20) + 1); best.look += a * (b.look - best.look); best.w += a * (b.w - best.w); best.h += a * (b.h - best.h); best.n_ += a * (b.n - best.n_)
        best.sizes.append((b.w, b.h)); best.seen += 1; return best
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
    def plan_first(s): s.stage = 0; s.script = [(.15, ())]; s.since = s.t.now()
    def drill(s, keys):  # each key by itself, with a moment of nothing after it, and then the same without a pause: what stops, what glides on and what keeps going can be told apart
        q = keys.split(); out = []
        for i, k in enumerate(q): out += [(.2 if i % 2 else .26, (k,)), (.1 if i < len(q) // 2 else .02, ())]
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
    def who(s, but=None):  # which one of them does what the keys say
        names = sorted({k for t, q in s.log for k in q if t > s.since - .01}); best = None
        if not names: return None
        log = [(-99.0, frozenset()), *(q for q in s.log if q[0] > s.since - .01)]
        for kind, path, o in s.chains():
            path = [p for p in path if p[0] > s.since]
            if kind is but or len(path) < 9 or max(np.ptp([p[1] for p in path]), np.ptp([p[2] for p in path])) < 5: continue
            for way in ('held', 'latched'):
                a = answers(path, log, names, way)
                if not a: continue
                much = max((math.hypot(*v) for v in a[3].values()), default=0); worth = a[0] * min(1, much / 25) * min(1, len(path) / 20) - (.05 if way == 'latched' else 0)
                if best is None or worth > best[0]: best = worth, a, kind, o, way
            for key in [k for k in names if k not in ('left', 'right', 'down', 'a', 'd', 's')]:
                a = s.leaps(path, key)
                if a and a[0] > .75 and (best is None or a[0] > best[0] + .1): best = a[0], a, kind, o, 'leaps'
        return best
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
        worth, a, kind, o, way = best; share, delay, glide, keys, rest = a; o = min((z for z in s.tracks if z.t == s.at and unlike(z.b.look, kind.look) < .3 and abs(z.b.x - o.path[-1][1]) < (z.w + o.w) / 2 + 40 and abs(z.b.y - o.path[-1][2]) < (z.h + o.h) / 2 + 40), key=lambda z: (z is not o) * 5 - z.b.n, default=o); s.me = o; b = s.body; b.delay, b.glide, b.way, b.fit = delay, glide, way, share; kind.mine = True; q = np.array(kind.sizes); b.w, b.h = float(np.percentile(q[:, 0], 65)), float(np.percentile(q[:, 1], 65))
        if way == 'leaps': b.rest = rest; b.keys = keys; much = 0
        else: s.set_keys(keys, rest)
        s.x, s.y = o.path[-1][1:]; s.seen = o.t; s.known = kind; s.home = s.x, s.y; s.trail = np.zeros((s.H, s.W), bool); s.steps_ = collections.deque(); s.since_known = s.t.now(); s.mypath = collections.deque(maxlen=260); s.refined = s.since_known
        s.grow(o.b, way)
        for q in {id(z): z for z in [o, *(z for z in s.lost + s.tracks if z.kind is kind and way != 'leaps')]}.values() if len([z for z in s.tracks if z.kind is kind]) < 2 else [o]:  # where I have been already
            for t, x, y in q.all: s.been(x, y)
        s.trail[max(0, int(s.y - b.h * .6)):int(s.y + b.h * .6) + 1, max(0, int(s.x - b.w * .6)):int(s.x + b.w * .6) + 1] = False; s.unpaint(s.x, s.y); s.looked = s.at; s.lying()
        s.say(f'I am the {s.colour(kind.look)} one, {b.w:.0f}x{b.h:.0f}; {way}: ' + ', '.join(f'{k} {v[0]:+.0f},{v[1]:+.0f}' for k, v in b.keys.items()) + f'; seen after {delay:.2f} s' + (f', glides {glide:.2f}' if glide else '') + f' ({share:.0%} sure)')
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
        if a and a[0] > .4: b.delay = .7 * b.delay + .3 * a[1]; b.glide = a[2]; b.fit = a[0]; new = a[3]; x, y = (max((abs(v[ax]) for v in new.values()), default=0) for ax in (0, 1)); b.keys = {k: (Body.WAYS[k][0] * (x if a[4][0] > .5 and x > 10 else abs(v[0])), Body.WAYS[k][1] * (y if a[4][1] > .5 and y > 10 else abs(v[1]))) if k in Body.WAYS else v for k, v in b.keys.items()}
    @staticmethod
    def colour(look): c = np.array([[r, g, b] for r in (0, 128, 255) for g in (0, 128, 255) for b in (0, 128, 255)]); return '#%02x%02x%02x' % tuple(int(v) for v in look @ c / max(1e-6, look.sum()))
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
        while s.steps_ and t - s.steps_[0][0] > .4:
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
        t0 = min(t, s.seen); q = [c for c in s.contacts if t0 - .5 < c[0] <= t + .01]; s.glad = not sure and s.won(t0 - .35, t); s.gone_ = s.gone_ and not again
        if q: n = max(c[0] for c in q); q = [c for c in q if n - c[0] < .2]
        for c in q: s.judge(c, good=s.glad / len(q), bad=(not s.glad) / len(q))
        if not again: s.died = t
        if not s.glad: s.deaths += 1; s.say(f'dead ({how})', ', '.join(f'{c[1].n}' for c in q)); q or s.edge_(t); q or s.away(t)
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
        p = [q for q in s.steps_ if t - q[0] < .16]
        if len(p) < 3 or t - p[0][0] < .09: return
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
                elif s.stuck > 4: s.stuck = 0; s.bumps.append((s.x + (w > 0 or -1) * (b.w / 2 + 1) * (ax == 0), s.y + (w > 0 or -1) * (b.h / 2 + 1) * (ax == 1), t + 12)); s.freed = None,; s.laid = -9.0
            near = s.lying_at(x0, y0, x1, y1); large = [k for i, k in near.items() if k.large and i not in s.margin]
            for k in large:
                was = k.wall(); k.blocks += 1
                if k.wall() != was: s.say(f'{k.n} lets nobody through'); s.walls_()
            if ax in s.doubt and not s.lying_at(x0 - 2 * (ax == 1), y0 - 2 * (ax == 0), x1 + 2 * (ax == 1), y1 + 2 * (ax == 0)) and x0 > 0 and y0 > s.top_ and x1 < s.W and y1 < s.H - s.low_:
                if all(math.hypot(s.x - e[0], s.y - e[1]) > .5 * max(b.w, b.h) or t - e[2] > .5 for e in s.doubt[ax]): s.doubt[ax].append((s.x, s.y, t))
                if len(s.doubt[ax]) > 2: s.doubt.pop(ax); b.keys = {k: v for k, v in b.keys.items() if abs(v[ax]) < 5}; s.say(f'I go only {"up and down" if ax == 0 else "to the sides"}'); s.laid = -9.0
            elif not large and s.trail.sum() > 100 and not (near and any(not k.large for i, k in near.items() if i not in s.margin)):
                n = 2 * ax + (w > 0); edge = (s.x if ax == 0 else s.y) + (w > 0 or -1) * (b.w if ax == 0 else b.h) / 2; s.limits[n].append(edge)
                if len(s.limits[n]) > 3: e = float(np.median(s.limits[n])); s.box[(0, 2, 1, 3)[n]] = max(0.0, e) if not w > 0 else min(float((s.W, s.H)[ax]), e); s.freed = None,; s.laid = -9.0
    def lying_at(s, x0, y0, x1, y1):  # which of the things that lie there touch this piece of the picture
        if getattr(s, 'lab', None) is None: return {}
        z = s.lab[max(0, int(y0)):max(0, int(math.ceil(y1))), max(0, int(x0)):max(0, int(math.ceil(x1)))]; return {int(i): s.whose[int(i)] for i in np.unique(z) if int(i) in s.whose}
    def read(s, t):
        """The numbers at the upper and lower edge. Only where something changes it is read, before and after: that tells whether it has become more or less, whatever stands beside it."""
        P = s.whole; k = s.k; strips = [(0, int(s.top_ * k)), (P.shape[0] - int(s.low_ * k), P.shape[0])]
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
        if s.script:
            if not hasattr(s, 'step_'): s.step_ = t; s.press(*s.script[0][1])
            if t - s.step_ >= s.script[0][0]:
                s.script.pop(0); s.step_ = t
                if s.script: s.press(*s.script[0][1])
            if s.script: return
        if s.known is None: s.next_stage(t); return
        s.choose(t)
    def next_stage(s, t):
        s.stage += 1
        if s.stage == 1: s.since = t
        if s.stage > 1:
            best = s.who()
            if best and best[0] > .45: s.meet(best); s.press(); return
            s.say('nobody follows yet' + (f' (best {best[0]:.2f})' if best else '')); s.since = t
        q = [*([' '.join(s.asked)] if s.asked else []), s.TRY[0], s.TRY[1], s.TRY[0]]; s.script = s.drill(q[(s.stage - 1) % len(q)]); s.step_ = t; s.press(*s.script[0][1])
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
