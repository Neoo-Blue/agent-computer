"""What a player makes of the pictures of a world he walks about in, with nothing but numpy: nothing here touches the screen, the mouse or a key.

  Walker(f, size, per_turn, lag, skip)   finds its way: where the floor goes, a sketch of where it has been, what is still to be seen. .step(now, p, yaw, held) -> (turn, keys, note)
  Stir(f, size, skip)                    what moves by itself, also while the view turns. .see(now, p, yaw, held) -> [(x, y, w, h, sure)]
  Kinds(size)                            knows a thing again after having been shown it once. .learn(name, p, box), .see(p) -> [(name, x, y, w, h, sure)]

F is how far away the picture is, in points of it (half its width for a view of 90 degrees); SIZE (width, height); SKIP boxes (x, y, w, h) of it that belong to the screen and not to the world."""
import collections, math
import numpy as np

# ---- finding the way. All lengths are in heights of the eye
TAU = 2 * math.pi
def wrap(a): return (a + math.pi) % TAU - math.pi


def still(a, b):
    """Do two small pictures show the same from the same place? 0 to 1 is how much their lines differ: a view that nods while one presses against a wall comes to .3, one that goes on to .8 and more."""
    if a.shape != b.shape: return False
    part = float((np.abs(a - b).max(2) > 12).mean())
    if part < .03: return True
    u, v = (np.concatenate([np.diff(q, axis=1)[1:].ravel(), np.diff(q, axis=0)[:, 1:].ravel()]) for q in (a.mean(2), b.mean(2))); n, m = float((u * u).mean()), float((v * v).mean()); d = part if min(n, m) < 1.5 else 1 - float((u * v).mean()) / math.sqrt(n * m)
    return d < .12 or d < .4 and part < .12


class Eyes:
    """How far the floor goes in every direction of the picture. Two things are compared for every spot below the horizon: does it look
    like floor (learned: brightness for every distance, tint, how much it changes sideways and downwards), or like what stands above the
    horizon in the same column (never floor), or like neither."""
    LEAST = np.array([.10, .035, .035, .38, .38], np.float32)  # nothing is known more exactly than this
    TAUS = np.array([.4, .08, .08, .6, .6])
    M = np.zeros((6, 9), np.float32)  # from three points (red, green, blue): brightness, red, blue, and the brightness of each point
    M[0] = 1 / 9; M[1, 0::3] = 1 / 3; M[2, 2::3] = 1 / 3; M[3, 0:3] = M[4, 3:6] = M[5, 6:9] = 1 / 3

    def __init__(s, f, size, skip=(), cols=50, rows=100):
        w, h = size; s.f, s.w, s.h, s.H = f, w, h, h / 2
        s.cs = max(1, round(w / cols / 3)); s.b = 3 * s.cs; s.n = w // s.b; s.o = (w - s.n * s.b) // 2; s.rs = max(1, int(h / 2 / rows + .5)); s.col = np.arange(s.n)
        s.y = np.arange(h - 1, int(s.H), -s.rs); s.R = len(s.y); s.up = int(.33 * h / s.rs); s.top = int(s.y[-1]) - s.rs * s.up  # rows below the horizon from the lowest up; and so many above it
        s.tan = ((s.col * s.b + s.o + s.b / 2 - w / 2) / f).astype(np.float32); s.a = np.arctan(s.tan)
        s.see = np.ones((s.R, s.n), np.float32); x0 = s.col * s.b + s.o
        for X, Y, W, H in skip: s.see[np.ix_((s.y >= Y - 2 * s.rs) & (s.y < Y + H), (x0 + s.b > X) & (x0 < X + W))] = 0  # nothing to be learned where something fixed is in the way
        s.low = s.see.argmax(0); s.blind = s.see.max(0) == 0; s.near = np.where(s.blind, 99.0, f / np.maximum(s.y[s.low] + .5 - s.H, .5)).astype(np.float32)  # nearer than this no floor can be seen in this column
        s.edge = (s.y - s.H + .25 - .5 * s.rs).astype(np.float32); s.t = s.edge / (h / 2); s.bands = np.minimum((s.t * 8).astype(int), 7); s.need = max(6.0, .1 * s.R)
        s.kinds = []; s.bad = []; s.dark = None; s.veil = None; s.walled = 0.0

    def look(s, p, turned=False):
        """Brightness, tints, change sideways, change downwards, for every spot: below the horizon (the lowest row first), and above it (right above the horizon first)."""
        p = np.ascontiguousarray(p); R, n = s.R + s.up, s.n
        q = p.view('V3')[s.top:int(s.y[0]) + 1:s.rs, s.o:s.o + n * s.b:s.cs, 0].copy().view(np.uint8).reshape(R * n, 9)
        Y, r, b, A, B, C = (s.M @ q.astype(np.float32).T).reshape(6, R, n)[:, ::-1]
        k = len(q) // 17 // 20; lo = np.partition(q[::17, :3], k, axis=0)[k].astype(float); lo -= lo.min(); s.dark = lo if s.dark is None else s.dark; v = lo - s.dark
        if v.max() > 18 and (s.veil is not None or not turned) and np.sort(v)[1] < .8 * v.max():  # a coloured veil over everything (being hit): even the darkest spots shine then. Take it off
            s.veil = v; k = 1 / (1 - v.max() / 255); v = np.maximum(v, 0); Y = np.maximum(Y - v.mean(), 0) * k; r = np.maximum(r - v[0], 0) * k; b = np.maximum(b - v[2], 0) * k; A, B, C = A * k, B * k, C * k
        else: s.veil = None; s.dark = lo if turned else s.dark + .2 * (lo - s.dark)
        side = np.maximum(np.maximum(A, B), C) - np.minimum(np.minimum(A, B), C); down = np.empty((R, n), np.float32)
        np.add(np.add(np.abs(A[1:] - A[:-1]), np.abs(B[1:] - B[:-1])), np.abs(C[1:] - C[:-1]), out=down[1:]); down[0] = down[1]
        x = np.empty((3, R + 8, n), np.float32); x[:, 4:-4] = Y, side, down; x[:, 1:4] = x[:, 4:5]; x[:, -4:] = x[:, -5:-4]; x[:, 0] = 0; c = x.cumsum(1); x = c[:, 7:-1] - c[:, :-8]
        y = x.copy(); y[:, :, 1:-1] += x[:, :, :-2] + x[:, :, 2:]; y[:, :, 1:-1] *= 1 / 3  # soft: over seven rows and three columns
        G = np.empty((5, R, n), np.float32); m = 1 / (y[0] + 70); k = 1.5 / (Y + 10); G[0] = Y + 8; G[3] = y[1] * m + .04; G[4] = y[2] * (m / 3) + .04; np.log(G[0], out=G[0]); np.log(G[3:], out=G[3:]); G[1] = (r - Y) * k; G[2] = (b - Y) * k
        return G[:, :s.R], G[:, s.R + 1:]

    def wall(s, U):  # how each column looks above the horizon: right above it, and higher up
        n = max(3, s.up // 3); o = []
        for q in (U[:, :n], U[:, n:]):
            m = q.sum(1) * (1 / q.shape[1]); v = np.sqrt(np.maximum(np.einsum('ijk,ijk->ik', q, q) * (1 / q.shape[1]) - m * m, 0)) + s.LEAST[:, None]; v[0] += .1; o.append((m, 1 / v, -np.log(v).sum(0) - 4.6))
        return o

    def like(s, G, kind): mu, iv, c = kind; d = (G - mu[:, :, None]) * iv[:, :, None]; return c[:, None] - .5 * np.einsum('ijk,ijk->jk', d, d)

    def score(s, G, U):  # how much more it looks like floor than like anything else, for every spot
        fl = s.like(G, s.kinds[0])
        for k in s.kinds[1:]: fl = np.maximum(fl, s.like(G, k))
        wl = -3.4
        for m, iv, c in s.wall(U): d = (G - m[:, None]) * iv[:, None]; wl = np.maximum(wl, c - .5 * np.einsum('ijk,ijk->jk', d, d))
        k = int(.7 * s.R); see = s.see[:k] > 0; n = see.sum(0); s.walled = float((((wl[:k] > -3.35) & see).sum(0) > .5 * n)[n > 0].mean())  # in how many columns that what lies below the horizon looks like what stands above it: a wall before its nose. A floor of a new kind does not
        for k in s.bad: wl = np.maximum(wl, s.like(G, k) + 1)  # floor that hurts
        return (fl - wl).clip(-3, 3) * s.see

    def ends(s, L):  # in every column how many rows below the horizon the floor ends. nan: something nearer than s.near
        if not s.kinds: return np.full(s.n, np.nan, np.float32)
        C = s.score(*L).cumsum(0); D = C.copy(); D[:, 1:-1] = .5 * C[:, 1:-1] + .25 * (C[:, :-2] + C[:, 2:]); i = D.argmax(0)
        return np.where((D[i, s.col] < s.need) | s.blind, np.nan, np.maximum(s.edge[i], .5))

    def learn(s, X, rows):  # samples of floor: X five values each, ROWS where they were
        b = s.bands[rows]; mu = np.empty((5, 8), np.float32); sd = np.empty((5, 8), np.float32)
        for k in range(8): i = b == k; ok = i.sum() > 12; mu[:, k] = X[:, i].mean(1) if ok else np.nan; sd[:, k] = X[:, i].std(1) if ok else np.nan
        ok = np.isfinite(mu[0])
        if not ok.any(): return False
        x = np.arange(8); r = s.t * 8 - .5; M = np.stack([np.interp(r, x[ok], mu[j][ok]) for j in range(5)]).astype(np.float32); S = np.stack([np.interp(r, x[ok], sd[j][ok]) for j in range(5)]).astype(np.float32)
        S = np.sqrt(S ** 2 + s.LEAST[:, None] ** 2); s.kinds.append((M, 1 / S, -np.log(S).sum(0) - 4.6)); return True

    def grow(s, looks):  # the newest kind of floor, from where it is known upwards, as far as it goes
        for _ in range(2):
            X, Y = [], []; all_, s.kinds = s.kinds, s.kinds[-1:]
            for L in looks: e = s.ends(L); r, c = np.nonzero((s.edge[:, None] > np.where(np.isfinite(e), e, 1e9)[None] + 3) & (s.see > 0)); X.append(L[0][:, r, c]); Y.append(r)
            s.kinds = all_; Y = np.concatenate(Y)
            if len(Y) < 60: break
            old = s.kinds.pop(); s.learn(np.concatenate(X, 1), Y) or s.kinds.append(old)

    def first(s, looks):
        """What the floor looks like, from some looks in several directions: the floor is there in most of them, a wall in one only."""
        k = max(4, int(.22 * s.R)); P = []; W = []; at = []
        for v, (G, U) in enumerate(looks):
            for c in range(1, s.n - 1, 2):
                see = s.see[:k, c - 1:c + 2] > 0
                if see.mean() < .6: continue
                x = G[:, :k, c - 1:c + 2][:, see].mean(1); u = U[:, :, c - 1:c + 2].mean((1, 2)); same = float((((x - u) / s.TAUS) ** 2).sum())
                P.append(x); at.append((v, c)); W.append(min(1.0, max(.03, same / 5)) * (.35 if x[3] - x[4] > .5 else 1.0))  # the same above the horizon: a wall. Upright stripes: rather a wall
        if len(P) < 3: return False
        P, W = np.array(P), np.array(W); near = (((P[:, None] - P[None]) / s.TAUS) ** 2).sum(2) < 5; views = np.array([a for a, _ in at]); many = np.array([len(set(views[q])) for q in near])
        i = int(((near * W[None]).sum(1) * (1 + .5 * (many - 1))).argmax()); me = np.nonzero(near[i])[0]; best = me[W[me] > .4 * W[me].max()]; me = best if len(best) > 3 else me; X, Y = [], []
        for j in me: a, c = at[j]; see = s.see[:k, c - 1:c + 2] > 0; X.append(looks[a][0][:, :k, c - 1:c + 2][:, see]); Y.append(np.repeat(np.arange(k)[:, None], 3, 1)[see])
        s.kinds = []; ok = s.learn(np.concatenate(X, 1), np.concatenate(Y)); ok and s.grow([looks[a] for a in sorted({at[j][0] for j in me})]); return ok

    def trod(s, L, rows, cols):
        """It has walked over this spot of an earlier picture: that is floor. Is it a kind not known yet?"""
        G = L[0][:, rows][:, :, cols]; see = s.see[rows][:, cols] > 0
        if see.mean() < .5: return False
        r = np.arange(s.R)[rows]; known = max([float(np.median((c[r][:, None] - .5 * (((G - mu[:, r][:, :, None]) * iv[:, r][:, :, None]) ** 2).sum(0))[see])) for mu, iv, c in s.kinds] or [-99])
        if known > -2 or not s.learn(G[:, see], np.repeat(r[:, None], see.shape[1], 1)[see]): return False
        s.grow([L]); del s.kinds[1:-5]; return True


class Bits:
    """A sheet of squared paper as one long whole number, a bit for each field: spreading over it costs a microsecond."""
    def __init__(s, h, w): s.h, s.w = h, (w + 8) // 8 * 8; s.n = s.w * h; s.cols = w; s.all = (1 << s.n) - 1
    def of(s, a): b = np.zeros((s.h, s.w), np.uint8); b[:, :s.cols] = a; return int.from_bytes(np.packbits(b, bitorder='little').tobytes(), 'little')
    def to(s, z): return np.unpackbits(np.frombuffer(z.to_bytes(s.n // 8, 'little'), np.uint8), bitorder='little').reshape(s.h, s.w)[:, :s.cols].astype(bool)
    def cross(s, z): return (z | z << 1 | z >> 1 | z << s.w | z >> s.w) & s.all
    def square(s, z): z |= z << 1 | z >> 1; return (z | z << s.w | z >> s.w) & s.all


class Walker:
    U = .4; N = 512; FAR = 15.0; REACH = 1.6; LATER = 12; LAST = 40  # a field of the sketch, how many of them, how far it trusts its eyes, how near counts as having been there; how many fields nearer it must be to go where it only has not been yet, and into corners, instead of on to something new
    KEYS = [{'w'}, {'w', 'd'}, {'d'}, {'s', 'd'}, {'s'}, {'s', 'a'}, {'a'}, {'w', 'a'}]
    EXACT = .0036  # how exactly a wall near by is seen (squared)
    RAYS = np.arange(72) * TAU / 72; S = np.arange(1, 25) * .5
    D9 = np.array([[i, j] for i in (-1, 0, 1) for j in (-1, 0, 1)] + [[-2, 0], [2, 0], [0, -2], [0, 2]]).T

    def __init__(s, f, size, per_turn, lag, skip=()):
        s.made = f, size, per_turn, lag, skip; s.wish = None; s.paces = []; s.paced = 0; s.tau = .08; s.u = 0.0, 0.0; s.asked = -9.0; s.before = s.nose = None; s.knocks = []; s.patient = -9.0; s.firsts = []; s.hard, s.trod = np.zeros((s.N, s.N), bool), np.zeros((s.N, s.N), bool); s.eyes = E = Eyes(f, size, skip); s.per, s.lag = abs(per_turn) or 1e-4, lag; N = s.N; w, h = size
        s.L = np.zeros((N, N), np.float32); s.mx, s.my, s.mw, s.mb, s.born = (np.zeros((N, N), np.float32) for _ in range(5)); s.been, s.near = np.zeros((N, N), bool), np.zeros((N, N), bool); s.face = np.full((N, N), 2, np.int8)  # L: above 0 wall, below 0 free, 0 never seen. m: where in the field the wall is, how often seen and from how near at best; born: since when it is known, face: which way it faces
        s.x = s.y = N * s.U / 2 + .01; s.t = None; s.v = 8.0; s.log = []; s.base = 0.0; s.box = [N // 2 - 4, N // 2 + 4, N // 2 - 4, N // 2 + 4]  # place, speed, what it did lately, how the walls lie to its first view
        s.pic = s.raw = s.sig = None; s.at = None; s.dt = .05; s.lags = [lag - .03, lag + .03]; s.sure = .025; s.swing = .004 * h; s.quiet = 0.0; s.usual = [.3, .3]
        k = max(1, w // 90); s.rows, s.cols = slice(k // 2, None, k), slice(k // 2, None, k); m = np.ones((h, w), bool)
        for X, Y, W, H in skip: m[max(0, int(Y) - k):int(Y + H) + k, max(0, int(X) - k):int(X + W) + k] = False
        s.open = m[s.rows, s.cols]; good = np.nonzero(E.near < 2.5 * E.near.min())[0]; s.left, s.right = float(E.a[good[0]]), float(E.a[good[-1]])  # the part of the picture in which the floor near by can be seen
        s.known = False; s.starts = []; s.t0 = None; s.last = None; s.held = 1.0; s.since = -9; s.ways = []; s.steps = []; s.cell = None; s.tries = collections.Counter(); s.tail = []; s.dark_for = 0.0
        s.path = []; s.goal = None; s.plan_at = -9; s.dir = None; s.slack = .1; s.rel = 0.0; s.look_until = 0; s.looks = 0; s.asides = {}; s.note = ''; s.why = ''; s.stats = collections.Counter(); s.mark(s.x, s.y)

    def mask(s, skip):  # what has turned out to keep its place on the picture, such as the hand with the gun, tells nothing about the floor
        f, size, a, b, old = s.made; s.made = f, size, a, b, skip; E, s.eyes = s.eyes, Eyes(f, size, skip); s.eyes.kinds, s.eyes.bad, s.eyes.dark = E.kinds, E.bad, E.dark; w, h = size; k = max(1, w // 90); m = np.ones((h, w), bool)
        for X, Y, W, H in skip: m[max(0, int(Y) - k):int(Y + H) + k, max(0, int(X) - k):int(X + W) + k] = False
        s.open = m[s.rows, s.cols]; s.raw = None; s.starts = [(s.eyes.look(p, True), t, ok) for p, t, ok in s.firsts]

    # ---- where it is, roughly: by the keys, put right by what it sees
    def way(s, keys, yaw):  # direction of walking, None: standing
        f = ('w' in keys) - ('s' in keys); r = ('d' in keys) - ('a' in keys); return yaw + math.atan2(r, f) if f or r else None
    def went(s, now, yaw, held):
        yaw += s.base
        if s.t is None: s.t = now; s.log = [[now - 9, now, s.x, s.y, 0.0, 0.0, yaw, None]]; return
        th = s.way(held, yaw); was = s.log[-1][7]
        if (th is None) != (was is None) or th is not None and abs(wrap(th - was)) > .5: s.since = s.t; s.held = 1.0  # since when it walks like this
        v = 0.0 if s.nose is not None and th is not None and abs(wrap(th - s.nose)) < .9 else s.v * (1 if s.held > .6 else max(0, s.held)); dt = max(1e-4, now - s.t); to = (math.cos(th), math.sin(th)) if th is not None else (0.0, 0.0); e = math.exp(-dt / s.tau); m = (1 - e) * s.tau / dt  # nobody runs from one moment to the next, nor stands: in some games it glides on for half a second
        vx, vy = (v * (a + (b - a) * m) for a, b in zip(to, s.u)); s.u = tuple(a + (b - a) * e for a, b in zip(to, s.u)); vx, vy = s.slide(vx, vy, now - s.t); s.log.append([s.t, now, s.x, s.y, vx, vy, yaw, th]); s.x += vx * (now - s.t); s.y += vy * (now - s.t); s.t = now
        while len(s.log) > 2 and s.log[1][0] < now - 1.2: s.log.pop(0)
    TAUS = np.array([.03, .1, .17, .25, .35, .5])
    def unit(s, t1, t2):  # how far it would come between these two moments if it ran one step a second, for each inertia: (inertia, 2)
        u = None; P = np.zeros((len(s.TAUS), 2)); T = s.TAUS[:, None]
        for q in s.log:
            to = np.array([math.cos(q[7]), math.sin(q[7])]) if q[7] is not None else np.zeros(2)
            if u is None: u = np.repeat(to[None], len(s.TAUS), 0)
            if q[0] >= t2: break
            for a, b, inside in ((q[0], min(max(t1, q[0]), q[1]), False), (min(max(t1, q[0]), q[1]), min(q[1], t2), True)):
                if b <= a: continue
                e = np.exp(-(b - a) / T); P += (to * (b - a) + (u - to) * (1 - e) * T) * inside; u = to + (u - to) * e
        return P
    def learn_pace(s, x, y, W, t):  # how fast it walks, and how long it takes to get going and to stop: from how far it has really come between two looks, for all it has pressed
        ref = next((q for q in reversed(s.tail) if t - .3 < q[0] < t - .09 and abs(wrap(q[1] - W[-1])) < .5), None)
        if ref is None: return
        r = s.fit(x, y, W[:-1], .2, t, ref[4])
        if r is None or r[3] < .5 * r[4]: return
        T, A, b = r[:3]; C0 = np.linalg.inv(A + np.diag([.05, .05, 1 / s.swing ** 2, 1 / .015 ** 2])); M = np.array([x - ref[2], y - ref[3]]) + (C0 @ b)[:2]; I = np.linalg.inv(C0[:2, :2] + 1e-3 * np.eye(2)); P = s.unit(ref[0], t)
        if np.abs(P).max() < .02 or float(np.hypot(*M)) > 6: return
        s.paces.append((np.einsum('ki,ij,j->k', P, I, M), np.einsum('ki,ij,kj->k', P, I, P), float(M @ I @ M))); q = s.paces[-90:]; a, b, c = (sum(v) for v in zip(*q))
        if len(q) > 14 and b.max() > 1.0 and t - s.asked > .3:
            s.asked = t; v = a / np.maximum(b, 1e-6); cost = c - v * a; k = int(cost.argmin()); new = min(24.0, max(1.5, float(v[k]))); s.paced = s.paced + 1 if abs(new / s.v - 1) < .1 else 0; s.v, s.tau = new, float(s.TAUS[k]); s.steps = []; s.cost = cost
    def slide(s, vx, vy, dt, R=.4):  # nobody walks through walls that he knows well: he stops there, or slides along them
        L, U = s.L, s.U
        if vx: a = s.x + vx * dt + math.copysign(R, vx); j = int(a / U); vx = 0.0 if max(L[int((s.y - .25) / U), j], L[int(s.y / U), j], L[int((s.y + .25) / U), j]) > 2 else vx
        if vy: b = s.y + vy * dt + math.copysign(R, vy); i = int(b / U); vy = 0.0 if max(L[i, int((s.x - .25) / U)], L[i, int(s.x / U)], L[i, int((s.x + .25) / U)]) > 2 else vy
        return vx, vy
    def pose(s, t):
        for q in reversed(s.log):
            if q[0] <= t: d = min(t, q[1]) - q[0]; return q[2] + q[4] * d, q[3] + q[5] * d, q[6]
        q = s.log[0]; return q[2], q[3], q[6]
    def dir_at(s, t): return next((q[7] for q in reversed(s.log) if q[0] <= t), None)
    def pushes(s, a, b): return all(q[7] is not None for q in s.log if q[1] > a and q[0] < b)  # were the keys down all the time between A and B?
    def shift(s, dx, dy):
        s.x += dx; s.y += dy
        for q in s.log: q[2] += dx; q[3] += dy
    def stop(s, t, th):  # held up since T: what was reckoned after that did not happen
        x, y, _ = s.pose(t)
        for q in s.log:
            if q[1] <= t: continue
            if q[0] < t: q[4] = q[5] = 0.0; q[2], q[3] = x, y; continue
            if q[7] is not None and abs(wrap(q[7] - th)) < .8: q[4] = q[5] = 0.0
            q[2], q[3] = x, y; x += q[4] * (q[1] - q[0]); y += q[5] * (q[1] - q[0])
        s.x, s.y = x, y

    # ---- the sketch
    def mark(s, x, y):  # where the body is, nothing stands
        U = s.U; i0, i1, j0, j1 = int((y - .42) / U), int((y + .42) / U) + 1, int((x - .42) / U), int((x + .42) / U) + 1; s.L[i0:i1, j0:j1] = np.minimum(s.L[i0:i1, j0:j1], -2.0); s.trod[int(y / U), int(x / U)] = True
    def points(s, x, y, yaw, e):  # what the picture shows, on the sketch: a point where each column's floor ends
        z = s.eyes.f / e; c, q = math.cos(yaw), math.sin(yaw); ux, uy = c - q * s.eyes.tan, q + c * s.eyes.tan; return z, ux, uy, x + z * ux, y + z * uy
    def walls(s, yaw, e):
        """The straight pieces of wall in a look: which columns, where (seen from the body), which way they face (0: along x, 1: along y, 2: neither), how a shift, a sway and a higher eye would show, how exact."""
        E = s.eyes; z, ux, uy, px, py = s.points(0.0, 0.0, yaw, e); ok = np.isfinite(z) & (z < s.FAR); n = E.n; k = 2; r = np.where(ok, e, -99.0); a, b = np.maximum(E.col - k, 0), np.minimum(E.col + k, n - 1); flat = lambda i: (np.abs(r - r[i]) < 1.2 * k * E.b + 2) & ok[i]
        a, b = np.where(flat(a), a, E.col), np.where(flat(b), b, E.col); dx, dy = px[b] - px[a], py[b] - py[a]; l = np.hypot(dx, dy); w = b - a; bent = np.abs((r[a] * (b - E.col) + r[b] * (E.col - a)) / np.maximum(w, 1) - r) > .8 + .02 * r; I = np.nonzero(ok & (l > .02) & (w > 1) & ~bent)[0]  # the direction of the wall, from the columns beside; not where two walls meet
        if len(I) < 5: return None
        nx, ny, z = -dy[I] / l[I], dx[I] / l[I], z[I]; a, b = np.abs(nx) < .2, np.abs(ny) < .2; nx, ny = np.where(a, 0, np.where(b, np.sign(nx), nx)), np.where(b, 0, np.where(a, np.sign(ny), ny)); g = nx * ux[I] + ny * uy[I]; J = np.stack([nx, ny, g * z * z / E.f, g * z])
        r = e[I]; k = np.concatenate([[0], np.cumsum((np.abs(np.diff(r)) > .3) | (np.diff(I) > 1))])  # columns of one wall straight ahead share the same rounding: together they count little more than one
        return px[I], py[I], np.where(a, 1, np.where(b, 0, 2)), J, (J[2] * E.rs * .7) ** 2 + .07 ** 2, np.bincount(k)[k] ** -.75, z
    def fit(s, x, y, W, free, t, ref=None):
        """How far off the place is, so that walls seen now lie on walls known for a while (or on those of earlier looks: REF). FREE: how much it may be off (1/variance). Also how much the picture sways."""
        px, py, way, J, sig, share, z = W; px, py = px + x, py + y; T = np.zeros(4); P = np.diag([free, free, 1 / s.swing ** 2, 1 / .015 ** 2]); U = s.U; m = np.arange(len(px))
        for it in range(2):
            qx, qy = px + T[0], py + T[1]
            if ref is not None: ex, ey = ref[0][:, None] - qx, ref[1][:, None] - qy; d = ex * ex + ey * ey + 9 * (ref[2][:, None] != way); k = d.argmin(0); known = sig
            else: i9, j9 = (qy / U).astype(int) + s.D9[0][:, None], (qx / U).astype(int) + s.D9[1][:, None]; old = (s.L[i9, j9] > .3) & (s.born[i9, j9] < t - .4) & (s.face[i9, j9] == way); ex, ey = s.mx[i9, j9] - qx, s.my[i9, j9] - qy; d = np.where(old, ex * ex + ey * ey, 9.0); k = d.argmin(0); known = .7 * s.EXACT / np.maximum(s.mb[i9[k, m], j9[k, m]], .004)
            hit = d[k, m] < 1.7; var = sig + known
            if hit.sum() < 5: return None
            R = J[0] * (ex[k, m] + T[0]) + J[1] * (ey[k, m] + T[1]); left = R - J.T @ T; w = np.where(hit, share / var / (1 + left * left / var / 4) ** 2, 0); A = (J * w) @ J.T; T = np.linalg.solve(A + P, (J * w) @ R)
        left = R - J.T @ T; good = hit & (left * left < 6 * var); far = good & (z > 6) & (np.abs(J[2]) > .05)
        if ref is None and far.sum() > 4: s.swing = min(.02 * s.eyes.h, max(.003 * s.eyes.h, math.sqrt(.97 * s.swing ** 2 + .03 * (1.5 * float(np.median((R - J[:2].T @ T[:2])[far] / J[2][far]))) ** 2)))  # does the picture sway? Far walls tell
        return T, A, (J * w) @ R, int(good.sum()), int(hit.sum()), len(px)
    def draw(s, x, y, yaw, e, t, w=1.0):
        """One look onto the sketch: what lies before the walls is free."""
        E, U, N, F = s.eyes, s.U, s.N, s.FAR; f = E.f; z, ux, uy, px, py = s.points(x, y, yaw, e); c, q = math.cos(yaw), math.sin(yaw); seen = np.isfinite(z); z = np.where(seen, z, 0)
        cx = [x, x + F * (c - q * E.tan[0]), x + F * (c - q * E.tan[-1]), x + F * c]; cy = [y, y + F * (q + c * E.tan[0]), y + F * (q + c * E.tan[-1]), y + F * q]
        j0, j1, i0, i1 = max(2, int(min(cx) / U)), min(N - 3, int(max(cx) / U) + 1), max(2, int(min(cy) / U)), min(N - 3, int(max(cy) / U) + 1)
        X, Y = ((np.arange(j0, j1) + .5) * U - x).astype(np.float32), ((np.arange(i0, i1) + .5) * U - y).astype(np.float32)[:, None]; zz = X * c + Y * q
        col = (Y * c - X * q) / np.maximum(zz, .05) * (f / E.b) + (E.w / 2 - E.o) / E.b; inside = (zz > .05) & (zz < F) & (col >= 0) & (col < E.n); k = np.where(inside, col, 0).astype(int)
        k2 = np.clip(np.where(col - k > .5, k + 1, k - 1), 0, E.n - 1); d = np.minimum(z[k], z[k2]); clear = inside & (zz < d - .3 - 1.2 * d * d / f * E.rs); W = s.L[i0:i1, j0:j1]; W -= clear * np.float32(.7 * w); np.maximum(W, np.where(s.hard[i0:i1, j0:j1], 2.0, -4.0), out=W)
        shut = (E.walled > .3) & inside & ~seen[k] & (zz < np.minimum(E.near[k], 2.5)) & (zz > .5) & (np.abs(W) <= .3); W[shut] = .35; s.box = [min(s.box[0], i0), max(s.box[1], i1), min(s.box[2], j0), max(s.box[3], j1)]  # no floor to be seen: something stands nearer than that
        ok = np.nonzero(seen & (z < F))[0]
        if not len(ok): return
        qx, qy, qz = [px[ok]], [py[ok]], [z[ok]]; r = np.where(seen, e, -99.0); a = ok[:-1][np.diff(ok) == 1]; a = a[np.abs(r[a] - r[a + 1]) < 1.3 * E.b]
        a = a[(np.abs(2 * r[a] - r[np.maximum(a - 1, 0)] - r[a + 1]) < .5 * E.b + 1) | (np.abs(2 * r[a + 1] - r[a] - r[np.minimum(a + 2, E.n - 1)]) < .5 * E.b + 1)]  # between two columns on the same wall there is wall too
        for u in (.25, .5, .75): qx.append(px[a] + u * (px[a + 1] - px[a])); qy.append(py[a] + u * (py[a + 1] - py[a])); qz.append(z[a])
        f1 = np.full(E.n, 2); dx, dy = np.abs(px[a + 1] - px[a]), np.abs(py[a + 1] - py[a]); k = np.where(dy < .2 * dx, 1, np.where(dx < .2 * dy, 0, 2)); f1[a + 1] = k; f1[a] = k; qf = np.concatenate([f1[ok], k, k, k])
        qx, qy, qz = np.concatenate(qx), np.concatenate(qy), np.concatenate(qz); g = w * 1.6 / (1 + (qz / 7) ** 2); ex = s.EXACT / (s.EXACT + (.35 * qz * qz * E.rs / f) ** 2); u, first, inv = np.unique((qy / U).astype(int) * N + (qx / U).astype(int), return_index=True, return_inverse=True)
        sw = np.minimum(np.bincount(inv, g), 1.6 * w); ew = np.bincount(inv, ex); sx, sy = np.bincount(inv, ex * qx) / ew, np.bincount(inv, ex * qy) / ew; ew /= np.bincount(inv)
        L, mw, mb, mx, my = s.L.reshape(-1), s.mw.reshape(-1), s.mb.reshape(-1), s.mx.reshape(-1), s.my.reshape(-1); old = L[u]; mm = np.where(old > 0, mw[u], 0); n = np.minimum(mm + ew, 12); mb[u] = np.maximum(np.where(old > 0, mb[u], 0), ew)
        mx[u] += (sx - mx[u]) * np.where(mm > 0, ew / n, 1); my[u] += (sy - my[u]) * np.where(mm > 0, ew / n, 1); mw[u] = n
        new = np.minimum(np.where(old < 0, old * .5, old) + sw + .7 * w * clear.reshape(-1)[np.clip((u // N - i0) * (j1 - j0) + u % N - j0, 0, clear.size - 1)], 5); L[u] = new; k = qf[first]; F1 = s.face.reshape(-1); F1[u] = np.where((k < 2) | (old <= .3), k, F1[u]); k = u[(new > .3) & (old <= .3)]; s.born.reshape(-1)[k] = t; W[s.trod[i0:i1, j0:j1] & (W > -.5) & ~s.hard[i0:i1, j0:j1]] = -.5

    # ---- one picture
    def same(s, a, b, by):  # how different two pictures look right above the horizon, if the view has turned by BY between them
        E = s.eyes
        if abs(by) < 1e-3: return float(np.minimum(np.abs(a - b) / E.TAUS[:, None], 3).mean())
        c = (np.tan(np.clip(E.a + by, -1.5, 1.5)) * E.f + E.w / 2 - E.o) / E.b; ok = (c >= 0) & (c < E.n - .01) & (np.abs(E.a + by) < 1.4)
        return float(np.minimum(np.abs(a[:, ok] - b[:, c[ok].astype(int)]) / E.TAUS[:, None], 3).mean()) if ok.sum() > 5 else None
    def late(s, lo, hi):  # the delay lies between these two: a turn was to be seen already, or not yet
        a, b = s.lags
        if lo >= b: a, b = lo - .002, lo + .004
        elif hi <= a: a, b = hi - .004, hi + .002
        else: a, b = max(a, lo) - .0002, min(b, hi) + .0002
        s.lags = [a, b]; s.lag = (a + b) / 2; s.sure = min(.025, max(.006, (b - a) / 2 + .003))
    def see(s, p, now):
        E = s.eyes; t = p.at - s.lag; x, y, yaw = s.pose(t); raw = np.asarray(p)[s.rows, s.cols].astype(np.int16)
        new = float((np.abs(raw - s.raw).max(2)[s.open] > 5).mean()) if s.raw is not None else 1.0; s.raw = raw  # how many points have changed
        if s.at: s.dt += .1 * (min(.2, max(.01, p.at - s.at)) - s.dt)
        s.at = p.at; ways = []
        for q in s.log:  # it may have been turned already or not yet: the picture itself has to say
            if q[1] > t - s.sure and q[0] < t + s.sure and all(abs(wrap(q[6] - o[6])) > .02 for o in ways): ways.append(q)
        turned = s.last is None or abs(wrap(yaw - s.last[2])) > .02 or len(ways) > 1; L = E.look(p, turned); sig = L[1][:, :max(3, E.up // 3)].mean(1); was, s.sig = s.sig if s.sig is not None else sig, sig
        if not s.known: s.starts.append((L, t, len(ways) < 2)); s.firsts.append((np.asarray(p).copy(), t, len(ways) < 2)); del s.firsts[:-60]; return
        s.stats['pictures'] += 1
        if len(ways) > 1:
            s.stats['doubt'] += 1; d = [s.same(sig, was, wrap(q[6] - s.last[2])) for q in ways]; ok = [k for k in range(len(ways)) if d[k] is not None and d[k] < 2.5 * s.usual[1] + .1]
            k = min(ok, key=lambda k: d[k]) if ok else next((k for k in range(len(ways)) if d[k] is None), None)  # the one that fits the last picture; if none does, the one that shares nothing with it
            if k is None or len(ok) > 1 and sorted(d[j] for j in ok)[1] < 1.3 * d[k] + .02: s.last = x, y, yaw, t; s.sig = None if k is None else sig; s.stats['left out'] += 1; s.sig = sig; return
            yaw = ways[k][6]; turned = abs(wrap(yaw - s.last[2])) > .02; s.late(p.at - ways[k][1], p.at - ways[k][0])
        if not turned: s.usual[1] += .1 * (min(s.same(sig, was, 0), 2) - s.usual[1])
        e = E.ends(L); s.e = e; s.sees = L; moving = s.pushes(s.last[3], t); th = s.dir_at(t); near = .03
        if E.veil is None:
            W = s.walls(yaw, e); refs = [q for q in s.tail if t - .5 < q[0] < t - .09 and abs(wrap(q[1] - yaw)) < 1.2][-4:]  # some earlier looks in about this direction
            if W and s.paced < 6: s.learn_pace(x, y, (*W, yaw), t)
            if W and refs:  # how far has it really come since then?
                ref = refs[-1]; D = np.array([x - ref[2], y - ref[3]]); far = float(np.hypot(*D)); sure = .02 + .06 * far; near = sure; r = s.fit(x, y, W, 1 / (.05 + far) ** 2, t, [np.concatenate([q[4][i] for q in refs]) for i in range(3)])
                if r is not None and r[3] > .5 * r[4]:
                    T, A, b = r[:3]; sway = [1 / s.swing ** 2, 1 / .015 ** 2]; C = np.linalg.inv(A + np.diag([1 / (.05 + far) ** 2] * 2 + sway)); T = C @ b; odd = float(T[:2] @ np.linalg.solve(C[:2, :2] + sure ** 2 * np.eye(2), T[:2])); q = 1.0  # do the eyes contradict the keys?
                    if far > .25 and s.pushes(ref[0], t):
                        d = np.array([*D, 0, 0]) / far; q = 1 + float(T @ d) / far; k = min(1.0, .03 * far * far / max(float(d @ C @ d), 1e-6)); s.why = f'q {q:.2f} k {k:.2f} far {far:.2f} odd {odd:.1f}'
                        if k > .25 and q < 1.6: s.held += .6 * min(1, 2 * k) * (min(max(q, -.5), 1.2) - s.held); s.steps.append((q * far, far, k)); del s.steps[:-60]
                    if odd < 9 or q > 1.3: T = np.linalg.solve(A + np.diag([1 / sure ** 2] * 2 + sway), b) if q <= 1.3 else T * (s.paced < 2)  # nobody walks faster than he can
                    else: s.stats['odd'] += 1; near = .05
                    s.shift(T[0], T[1]); x += T[0]; y += T[1]
            else: near += .08 * math.hypot(x - s.last[0], y - s.last[1])
            r = s.fit(x, y, W, 1 / near ** 2, t) if W else None
            if r is not None:
                T, A, b, good, hit, n = r
                if good > .5 * hit: s.stats['fits'] += 1; s.shift(T[0], T[1]); x += T[0]; y += T[1]; e = np.maximum(e * (1 - T[3]) - T[2], .5)
                else: s.stats['bad fits'] += 1
        if s.before is None or abs(wrap(yaw - s.before[1])) > .012 or t - s.before[0] > .5: s.before = t, yaw, raw
        elif t - s.before[0] > .12:  # held up: the same lines at the same places, though the view may nod a little while it presses against a wall, and the light may flicker
            n = raw.shape[0]; stays = still(raw[n // 25:n * 3 // 5], s.before[2][n // 25:n * 3 // 5]); s.before = t, yaw, raw
            if stays and moving and s.last[3] > s.since + .15: s.held = min(s.held, .5) - .3
        if not turned:  # nothing changes although the keys are down
            if not moving: s.quiet += .1 * (min(new, .05) - s.quiet) if t - s.since > .3 else 0
            elif s.last[3] > s.since + .1:
                if new < min(.04, .15 * s.usual[0]) + s.quiet: s.held += .4 * (0 - s.held)
                elif s.held > .7: s.usual[0] += .05 * (new - s.usual[0])
        if E.veil is None:
            s.draw(x, y, yaw, e, t); s.foot(x, y, yaw, L, t)
            if W: s.tail.append((t, yaw, x, y, (W[0] + x, W[1] + y, W[2]))); del s.tail[:-14]
        low = E.near < 2 * E.near.min(); off = np.abs(E.a - (wrap(th - yaw) if th is not None else 9)); mid = (off < .3) & low; mid = mid if mid.sum() > 3 else (off < .7) & low  # where the hand with the gun does not hide what lies at its feet
        blind = mid.sum() > 3 and np.isnan(e[mid]).all() and E.walled > .5
        if not blind: s.nose = None
        s.dark_for = s.dark_for + t - s.last[3] if blind and moving else 0.0  # it walks towards something so near that there is no floor before it: that cannot last long
        if s.dark_for > 1.1 * float(E.near.min()) / s.v + .1: s.held = 0.0; s.dark_for = 0.0; s.nose = th  # from now on it stands before it, however long it presses against it
        s.last = x, y, yaw, t; s.speed()
        if s.held < .45 and th is not None: s.bump(t, th)
    def speed(s):  # how fast it walks, from the last steps that went well
        if len(s.steps) < 6 or s.held < .7 or s.paced < 6: return
        a = np.array(s.steps); w = a[:, 2] * (a[:, 0] > .4 * a[:, 1]) * (a[:, 0] < 2 * a[:, 1]); r = float((w * a[:, 0]).sum() / max((w * a[:, 1]).sum(), 1e-6)) if w.sum() > 2 else 1.0
        k = 1 + .15 * (min(1.5, max(.7, r)) - 1); s.v = min(20.0, max(2.0, s.v * k)); s.steps = [(q[0], q[1] * k, q[2]) for q in s.steps]
    def bump(s, t, th):  # held up: what is in the way there is a wall, whatever it looks like
        s.stats['bumps'] += 1; s.stop(t, th); x, y, _ = s.pose(t)
        again = t > s.patient and any(math.hypot(x - a, y - b) < 1.2 and abs(wrap(th - c)) < .7 for a, b, c in s.knocks); s.knocks.append((x, y, th)); del s.knocks[:-40]  # held up at the same place once more: whatever it seems to see there, that is a wall
        for a in (-.5, 0, .5):
            for r in (.8, 1.1): i, j = int((y + r * math.sin(th + a)) / s.U), int((x + r * math.cos(th + a)) / s.U); s.L[i, j] = max(s.L[i, j], 3.0); s.hard[i, j] |= again
        s.held = 1.0; s.u = 0.0, 0.0; s.plan_at = -9; s.steps = []; s.since = s.t; s.dir = None
    def foot(s, x, y, yaw, L, t):  # what lies at the feet now will have been walked over soon: then it is floor
        E = s.eyes
        for q in s.ways:
            if not q[3] and math.hypot(q[0] - x, q[1] - y) < .45: q[3] = True; s.stats['new floors'] += E.trod(q[4], q[5], q[6])
        s.ways = [q for q in s.ways if not q[3] and t - q[2] < 1.5]; th = s.dir_at(t)
        if th is None or s.ways and t - s.ways[-1][2] < .15: return
        a = wrap(th - yaw); z = 1.25 * float(E.near.min())
        if abs(a) > E.a[-1] * .9: return
        c = int(np.argmin(np.abs(E.a - a) + 9 * (E.near > 1.05 * E.near.min())))
        if abs(E.tan[c] - math.tan(a)) * z < .7: r = z / math.cos(E.a[c]); s.ways.append([x + r * math.cos(yaw + E.a[c]), y + r * math.sin(yaw + E.a[c]), t, False, L, slice(0, max(3, int(.16 * E.R))), slice(max(0, c - 1), c + 2)])

    # ---- the start
    def around(s, now, yaw):  # it looks round once
        if s.t0 is None: s.t0 = now; s.y0 = yaw; s.turns = max(4, math.ceil(TAU / max(.6, (s.right - s.left) * .95))); s.stay = s.dt + .05
        k = int((now - s.t0) / s.stay)
        if k >= s.turns and s.at and s.at - s.lag > s.t0 + s.turns * s.stay - .05:
            if s.begin(): return 0.0, set(), 'has looked round'
            s.t0 = now; s.y0 += .4; k = 0
        return wrap(s.y0 + min(k, s.turns) * TAU / s.turns - yaw), set(), 'looks round'
    def begin(s):  # the first looks are in: learn the floor, see how the walls lie, draw them all
        if not s.eyes.first([L for L, t, ok in s.starts if ok]): s.starts = s.starts[-3:]; return False
        s.known = True; a = b = 0.0; got = [(s.eyes.ends(L), t) for L, t, ok in s.starts if ok]
        for e, t in got:
            _, _, yaw = s.pose(t); z, _, _, px, py = s.points(s.x, s.y, yaw, e); ok = np.isfinite(z[4:] + z[2:-2] + z[:-4]) & (z[2:-2] < 9) & (np.abs(2 * e[2:-2] - e[4:] - e[:-4]) < 2)
            dx, dy = (px[4:] - px[:-4])[ok], (py[4:] - py[:-4])[ok]; l = np.minimum(np.hypot(dx, dy), 2); h = 4 * np.arctan2(dy, dx); a += float((l * np.cos(h)).sum()); b += float((l * np.sin(h)).sum())
        s.base = -math.atan2(b, a) / 4
        for q in s.log: q[6] += s.base
        for e, t in got: x, y, yaw = s.pose(t); s.draw(x, y, yaw, e, t)
        s.last = s.x, s.y, s.log[-1][6], s.starts[-1][1]; s.starts = []; s.firsts = []; return True

    # ---- where to go
    def plan(s, now):
        """The nearest place where something new is to be seen, and the way there."""
        U = s.U; i0, i1, j0, j1 = max(1, s.box[0] - 2), min(s.N - 1, s.box[1] + 2), max(1, s.box[2] - 2), min(s.N - 1, s.box[3] + 2); L = s.L[i0:i1, j0:j1]; B = Bits(i1 - i0, j1 - j0); been, near = B.of(s.been[i0:i1, j0:j1]), B.of(s.near[i0:i1, j0:j1])
        i, j = int(s.y / U) - i0, int(s.x / U) - j0; at = 1 << (i * B.w + j); mine = 0
        if s.wish:  # somebody has said where to go: that place alone is of interest
            a_, b_ = max(0, min(B.h - 1, int(s.wish[1] / U) - i0)), max(0, min(B.cols - 1, int(s.wish[0] / U) - j0)); want = B.square(1 << (a_ * B.w + b_)); been = near = B.all & ~want
        if s.goal: a, b = int(s.goal[1] / U) - i0, int(s.goal[0] / U) - j0; mine = B.square(B.square(1 << (a * B.w + b))) if 0 <= a < B.h and 0 <= b < B.cols else 0
        for bold in (0, 1, 2):  # if there is no way: through narrow places; then through what may not be a wall after all
            wall, free = B.of(L > (.3, .3, 1.2)[bold]) & ~at, B.of(L < -.3) | at; c4 = B.of((L > .3) & (L <= 1.2)) if bold == 2 else 0; tight = B.square(wall); close = B.square(tight); c1, c2, c3 = free & ~close, free & close & ~tight, free & tight
            blank = B.all & ~(wall | free | c4); core = blank & blank >> 1 & blank >> B.w & blank >> B.w + 1; blank = core | core << 1 | core << B.w | core << B.w + 1  # nothing known, two fields wide at least
            ok = free if bold else free & ~tight; edge = ok & B.cross(blank); todo = ok & ~near; rest = ok & ~been; F = [at]; done = at; best = None; t = 0; idle = 0; spread = []
            while t < 2000:
                z = F[-1]; spread.append((B.cross(z) if t % 2 else B.square(z)) if z else 0); t += 1; a = spread[t - 1] & c1
                if t > 1: a |= spread[t - 2] & c2
                if t > 5: a |= spread[t - 6] & c3
                if c4 and t > 11: a |= spread[t - 12] & c4
                a &= ~done; done |= a; F.append(a); idle = 0 if a else idle + 1
                if idle > 12: break
                for more, what, h in ((0, 'to where it was sent', a & want), ) if s.wish else ((0, 'on to what it has not seen', a & edge), (s.LATER, 'to where it has not been', a & todo), (s.LAST, 'into the corners', a & rest)):
                    if h and (best is None or t + more < best[0]): best = (t + more, h, what, t)
                    if h & mine and t + more - 6 < best[0]: best = (t + more - 6, h & mine, what, t)  # rather go on with what it has begun
                if best and t >= best[0]: break
            if best: break
            if s.wish and bold == 2:  # no way there is known: to the place that is nearest to it
                m = np.argwhere(B.to(done)); e = m[((m - (a_, b_)) ** 2).sum(1).argmin()]; s.wish = (e[1] + j0 + .5) * U, (e[0] + i0 + .5) * U; s.path = []; s.note = 'no way there is known: as near as it can'; return False
        if best is None: s.forget(); return False
        t = best[3]; n = (best[1] & -best[1]).bit_length() - 1; way = [n]  # and back from there to where it stands
        while t > 0:
            bit = 1 << n; t -= 1 if c1 & bit else 2 if c2 & bit else 12 if c4 & bit else 6; z = F[t] if t >= 0 else 0
            for q in ((1, -1, B.w, -B.w) if t % 2 else (1, -1, B.w, -B.w, B.w + 1, B.w - 1, -B.w + 1, -B.w - 1)):
                if n + q >= 0 and z >> (n + q) & 1: n += q; way.append(n); break
            else: break
        s.path = [((q % B.w + j0 + .5) * U, (q // B.w + i0 + .5) * U) for q in reversed(way)]; s.goal = s.path[-1]; s.note = best[2]; s.tight = (B.to(tight), i0, j0); s.cost = best[3]; s.stats['bold'] += bold > 0
        if len(way) * U < 1.2:  # it stands there and there is still nothing to be seen: then nothing is there
            c = i, j; s.tries[c] += 1
            if s.tries[c] > 3: a, b = int(s.goal[1] / U), int(s.goal[0] / U); W = s.L[a - 3:a + 4, b - 3:b + 4]; W[np.abs(W) <= .3] = .35; s.been[a - 2:a + 3, b - 2:b + 3] = s.near[a - 2:a + 3, b - 2:b + 3] = True; s.tries.clear()
        return True
    def strange(s):  # does what lies at its feet look different from the floor it began on? The samples of it, or None
        E, L = s.eyes, getattr(s, 'sees', None)
        if L is None or not E.kinds: return None
        k = max(3, int(.12 * E.R)); r, c = np.nonzero(E.see[:k] > 0)
        if len(r) < 12: return None
        X = L[0][:, r, c]; mu, iv, q = E.kinds[0]; like = q[r] - .5 * (((X - mu[:, r]) * iv[:, r]) ** 2).sum(0); return (X, r) if float(np.median(like)) < -5 else None
    def shun(s, X, r):  # floor that looks like this is as good as a wall
        E = s.eyes; old, E.kinds = E.kinds, []
        try: ok = E.learn(X, r)
        finally: bad, E.kinds = E.kinds, old
        if ok: E.bad = (E.bad + bad)[-3:]; s.plan_at = -9
        return ok
    def done_with(s):  # what it knows by now is behind it: from here on only what is new is of interest, until nothing new is left
        k = np.abs(s.L) > .3; s.been |= k; s.near |= k; s.path = []; s.goal = None; s.plan_at = -9
    def put(s, x, y, yaw):  # it stands there now, all of a sudden: after a death the level begins again at the same place. The sketch still holds
        s.x, s.y = x, y; s.log = s.log[-1:]; q = s.log[0]; q[2:8] = x, y, 0.0, 0.0, yaw + s.base, None; s.u = 0.0, 0.0; s.tail = []; s.ways = []; s.last = x, y, yaw + s.base, s.t; s.path = []; s.goal = None; s.plan_at = -9; s.held = 1.0; s.nose = s.before = s.sig = None; s.steps = []; s.knocks = []
    def forget(s):  # nothing left to do: then something was wrong. Everything counts as new again, and walls only half
        s.stats['began again'] += 1; s.eyes.bad = []; s.hard[:] = False; s.knocks = []; s.been[:] = False; s.near[:] = False; s.L[s.L > 0] *= .5; s.path = []; s.goal = None; s.note = 'has been everywhere, begins again'
    def anew(s):  # at the edge of the paper: a new sheet. What floor looks like, how fast it walks and how the walls lie stays known
        s.stats['new sheets'] += 1; c = s.N * s.U / 2 + .01; dx, dy = c - s.x, c - s.y; s.shift(dx, dy); s.last = (s.last[0] + dx, s.last[1] + dy, *s.last[2:]); n = s.N // 2
        for a in (s.L, s.mx, s.my, s.mw, s.mb, s.born): a[:] = 0
        s.hard[:] = s.trod[:] = False; s.knocks = []; s.been[:] = False; s.near[:] = False; s.face[:] = 2; s.tail = []; s.ways = []; s.path = []; s.goal = None; s.cell = None; s.tries.clear(); s.box = [n - 4, n + 4, n - 4, n + 4]; s.plan_at = -9
    def straight(s, x, y, a, b):  # can it walk there in a straight line without brushing a wall?
        T, i0, j0 = s.tight; n = int(max(abs(a - x), abs(b - y)) / (.5 * s.U)) + 2; t = np.linspace(0, 1, n)[1:]; i, j = ((y + t * (b - y)) / s.U).astype(int) - i0, ((x + t * (a - x)) / s.U).astype(int) - j0; return not T[i.clip(0, T.shape[0] - 1), j.clip(0, T.shape[1] - 1)].any()
    def heading(s):  # the direction of the farthest point of the way that it can walk to straight
        P = s.path
        if not P: return None
        k = min(range(len(P)), key=lambda i: (P[i][0] - s.x) ** 2 + (P[i][1] - s.y) ** 2); best = min(k + 2, len(P) - 1)
        for i in range(min(k + 14, len(P) - 1), best, -2):
            if s.straight(s.x, s.y, *P[i]): best = i; break
        dx, dy = P[best][0] - s.x, P[best][1] - s.y; l = math.hypot(dx, dy); s.slack = min(.2, .25 / max(l, .1)); return math.atan2(dy, dx) if l > .15 else None
    def touch(s, i, j):  # it has been here: everything within reach that can be got to; and what is not far from here
        if s.cell == (i, j): return
        s.cell = i, j
        for r, M in ((s.REACH, s.been), (s.REACH * 2.2, s.near)):
            n = int(r / s.U); W = np.zeros((2 * n + 3, 2 * n + 3), bool); W[1:-1, 1:-1] = s.L[i - n:i + n + 1, j - n:j + n + 1] < -.3; g = np.zeros_like(W); g[n + 1, n + 1] = True
            for k in range(n):
                h = g.copy(); h[1:] |= g[:-1]; h[:-1] |= g[1:]; h[:, 1:] |= g[:, :-1]; h[:, :-1] |= g[:, 1:]
                if k % 2: h[1:, 1:] |= g[:-1, :-1]; h[1:, :-1] |= g[:-1, 1:]; h[:-1, 1:] |= g[1:, :-1]; h[:-1, :-1] |= g[1:, 1:]
                g = h & W
            M[i - n:i + n + 1, j - n:j + n + 1] |= g[1:-1, 1:-1]; M[i, j] = True

    # ---- where to look
    def blanks(s, x, y):  # in which directions does it look into the unknown from here, and how far off is that
        c, q = np.cos(s.RAYS)[:, None], np.sin(s.RAYS)[:, None]; L = s.L[((y + q * s.S) / s.U).astype(int), ((x + c * s.S) / s.U).astype(int)]; stop = L > -.3; k = stop.argmax(1); r = np.arange(72); k1 = np.minimum(k + 1, 23)
        return stop[r, k] & (np.abs(L[r, k]) <= .3) & (np.abs(L[r, k1]) <= .3), s.S[k]
    def aside(s, now, th):  # ahead, and now and then for a moment to where it has not seen anything yet
        if now < s.look_until: return th + s.rel
        if s.looks >= 2: s.looks = 0; s.rel = 0.0; s.look_until = now + s.dt + .02; return th
        blank, far = s.blanks(s.x, s.y); best = (3.0, None); a = wrap(s.RAYS - th); at = lambda k: (k * 45 + round(math.degrees(th) / 45) * 45) % 360
        for k in range(-3, 5):
            d = wrap(a - k * TAU / 8); n = float((blank & (d > s.left + .05) & (d < s.right - .05) & (far * np.cos(d) > s.eyes.near.min())).sum()) - 1.0 * (k != 0) - 9 * (now - s.asides.get(at(k), -9) < .5)
            if n > best[0]: best = (n, k)
        if best[1] in (None, 0): s.rel = 0.0; s.looks = 0; s.look_until = now + .5 * s.dt; return th
        s.looks += 1; s.stats['glances'] += 1; s.rel = best[1] * TAU / 8; s.look_until = now + s.dt + .03; s.asides[at(best[1])] = now; return th + s.rel

    def step(s, now, p, yaw, held):
        """NOW: the time; P: the newest picture (p.at); YAW: how far the view has been turned so far, in radians; HELD: the keys that are down. Gives back how far to turn now, which keys to hold from now on, and what it is doing."""
        s.went(now, yaw, held)
        if p is not None and s.pic is not p: s.pic = p; s.see(p, now)
        yaw += s.base
        if not s.known: return s.around(now, yaw)
        if not 25 < min(s.x, s.y) <= max(s.x, s.y) < s.N * s.U - 25: s.anew()
        s.mark(s.x, s.y); s.touch(int(s.y / s.U), int(s.x / s.U))
        if now - s.plan_at > .15 or not s.path: s.plan(now); s.plan_at = now
        th = s.heading()
        if th is not None and s.dir is not None and abs(wrap(th - s.dir)) < s.slack: th = s.dir  # calm: the direction only changes when it has to
        s.dir = th
        if th is None: return wrap(s.aside(now, yaw) - yaw), set(), s.note
        view = s.aside(now, th); k = round(wrap(th - view) / (TAU / 8)) % 8; view = th - (k if k < 5 else k - 8) * TAU / 8; by = wrap(view - yaw); return by if abs(by) > .02 else 0.0, s.KEYS[k], s.note


# ---- what moves by itself
# What moves by itself (enemies, animals, balls, cars), seen by a player who turns, walks and side-steps himself.
# 
# Pictures a tenth of a second apart are compared. The turn is known, so it is taken out exactly: what then still differs has moved. Walking makes everything flow
# away from the point one walks towards, the nearer the faster: for every depth there is one way how a spot must have moved. What fits none of these depths, neither
# in the picture before nor in the one after (what a corner has just uncovered is missing in one of them, never in both), moves by itself. From then on it is
# followed by what it looks like, also when it stands still for a moment, until it has not stirred for a while.
class Stir:
    GAP = .115  # seconds between two pictures that are compared. Many games let a figure step only eight times a second: less would often show nothing
    DEEP = np.array((0, 2, 4, 6, 8, 11, 14, 18, 23, 29, 36, 44, 53, 63, 75, 88), np.float32) / 146  # the depths that are tried: by such a part of the way to the middle a spot at the edge of the picture has moved
    WAYS = {'w': (0, 1), 's': (0, -1), 'd': (1, 0), 'a': (-1, 0)}
    def __init__(s, f, size, skip=()):
        (w, h), s.k = size, max(1, round(size[0] / 300)); k = s.k; s.f, s.W, s.H = f / k, len(range(0, w, k)), len(range(0, h, k)); no = np.zeros((s.H, s.W), bool); no[0] = no[-1] = no[:, 0] = no[:, -1] = True
        for x, y, a, b in skip: no[max(0, int(y / k) - 2):int((y + b) / k) + 3, max(0, int(x / k) - 2):int((x + a) / k) + 3] = True
        rows = np.nonzero(~no.all(1))[0]; s.mx, s.my = (s.W - 1) / 2, (rows[0] + rows[-1]) / 2 if len(rows) else s.H / 2  # the horizon lies in the middle of what is left when bars right across are taken away
        s.known = np.where(no, 0, 0xffffffff).astype(np.uint32).ravel(); s.past = collections.deque(); s.tracks = []; s.out = []; s.raw = s.way = None; s.gone = s.last = s.shot = -9.0; s.b = 0.0
        s.grids = {g: (np.arange(0, s.H, g, np.float32)[:, None] - s.my, np.arange(0, s.W, g, np.float32) - s.mx) for g in (2, 4, 5)}; s.free = {g: s.known.reshape(s.H, s.W)[::g, ::g] != 0 for g in s.grids}; y, x = np.mgrid[-2:3, -4:5]; s.wide = x.ravel(), y.ravel(); y, x = np.mgrid[-2:3, -2:3]; s.close = x.ravel(), y.ravel()
    def ready(s, y, c, now, yaw):  # a picture made ready for being compared: brightness, colour, and both the other way round. NEAR is the lowest of each round every point: so half a point more or less does not count, and what is too dark and what is too bright is found in one go. 0: nothing is known there
        z = (y + (c.astype(np.uint32) << 8)) * np.uint32(65537) ^ np.uint32(0xffff0000); return s.wider(dict(t=now, yaw=yaw, z=z, flat=z.ravel() & s.known, last=z.ravel().view(np.uint8), near=[]))
    def wider(s, o):
        n = o['last']
        for e in 4, 4 * s.W: m = np.minimum(n[e:], n[:-e]); n = n.copy(); np.minimum(m[e:], m[:-e], out=n[e:-e])
        o['last'] = n; o['near'].append(n.view(np.uint32) & s.known); return o
    def where(s, d, q, way, b, g):  # which point of an earlier picture shows what lies at every G-th point of the new one: the view has turned by D since and gone on by each of Q (as a part of the depth) towards WAY, B: up and down with each step
        ys, xs = s.grids[g]; a = np.arctan(xs / s.f) + d; ok = np.abs(a) < 1.4; X = s.f * np.tan(np.where(ok, a, 0)).astype(np.float32); m = (1 / np.maximum(.05, 1 + q * math.cos(way))).astype(np.float32)
        x = np.where(ok, X * m[:, None] + (s.f * math.sin(way) * q * m)[:, None] + s.mx + .5, 0).clip(0, s.W - 1).astype(np.intp); i = (ys * np.sqrt((s.f ** 2 + X * X) / (s.f ** 2 + xs * xs)).astype(np.float32)) * m[:, None, None]
        i += (s.f * b * q * m + s.my + .5).astype(np.float32)[:, None, None]; i = i.clip(0, s.H - 1).astype(np.intp); i *= s.W; i += x[:, None]; return i
    def off(s, new, g, old, i, tau, far=False):  # where every G-th point differs from what lies there in the picture OLD, for each depth, and where nothing is known
        if len(old['near']) < 2 and (len(i) > 1 or far): s.wider(old)
        n = np.concatenate([old['near'][0].take(i[:8]), old['near'][1].take(i[8:])]) if len(i) > 8 else old['near'][far].take(i); S = new['z'][::g, ::g].copy().view(np.uint8).reshape(*i.shape[1:], 4); return ((n.view(np.uint8).reshape(*i.shape, 4) > np.minimum(S, 255 - tau) + np.uint8(tau)).view(np.uint32)[..., 0] != 0) & s.free[g], n == 0
    @staticmethod
    def count(m):  # how many of the 25 points round each one are marked
        n, h, w = m.shape; c = np.zeros((n, h + 4, w + 4), np.uint8); c[:, 2:-2, 2:-2] = m; a = c[:, :-1] + c[:, 1:]; c = a[:, :-3] + a[:, 2:-1] + c[:, 4:]; a = c[..., :-1] + c[..., 1:]; return a[..., :-3] + a[..., 2:-1] + c[..., 4:]
    def see(s, now, p, yaw, held=''):
        """What moves by itself: [(x, y, w, h, sure)], the surest first, x and y the middle, in points of the picture. NOW in seconds, P the picture, YAW the direction of the view in it, growing to the right, HELD the keys that are down, with 'mouse' among them when the player himself shoots."""
        p = p[::s.k, ::s.k]; raw = p[::3].copy()
        if s.raw is not None and np.array_equal(raw, s.raw): return s.out  # many games draw less often than the screen is looked at
        s.raw = raw; way = [sum(z) for z in zip(*(s.WAYS.get(k.strip(), (0, 0)) for k in held.split('+')))]
        if any(way): s.way = math.atan2(*way); s.gone = now
        elif now - s.gone > 1.1: s.way = None  # it glides on for a while
        if 'mouse' in held: s.shot = now
        r, g, b = np.ascontiguousarray(p.transpose(2, 0, 1)); y, c, tau = (r >> 2) + (g >> 1) + (b >> 2), 128 + (r >> 1) - (b >> 1), 8
        while s.past and not 0 < now - s.past[0]['t'] < .4: s.past.popleft()
        if s.past:  # a flash over the whole picture: every colour is brought back to what it was, or it would look as if everything had moved
            o = s.past[-1]; a = o['flat'].take(s.where(yaw - o['yaw'], np.zeros(1), 0, 0, 5)[0]); ok = a != 0; a = a[ok].view(np.uint8).reshape(-1, 4)
            for i, z in enumerate((y, c)):
                n, m = z[::5, ::5][ok].astype(np.float32), a[:, i].astype(np.float32)
                if len(n) > 300 and abs(float(np.median(n - m))) > 3:
                    on = np.ones(len(n), bool)
                    for _ in range(4): u, v = n[on].mean(), m[on].mean(); k = float(((n[on] - u) * (m[on] - v)).sum() / (((n[on] - u) ** 2).sum() + 1)); e = np.abs((n - u) * k + v - m); on = e <= max(2, float(np.percentile(e, 65)))
                    z[...] = (((np.arange(256) - u) * k + v).clip(0, 255) + .5).astype(np.uint8)[z]; tau = 14
        o = s.ready(y, c, now, yaw); o['tau'] = tau; old = min((q for q in s.past if .05 < now - q['t']), key=lambda q: (s.way is not None and 'cost' not in q, abs(now - q['t'] - s.GAP)), default=None)
        for t in s.tracks:
            dt = now - t['t']
            if not s.find(t, o) and not t['away']: t['sure'] *= math.exp(-dt / (.5 if s.way is None else 1))  # not to be seen: it has turned round, or something stands before it
            if now - t['stirred'] > .35: t['sure'] *= math.exp(-dt / (1.5 if s.way is None else 4 if t['calm'] else .8))  # while walking hardly anything tells whether it stirs: what was seen from a place where one stood is believed for longer
        s.tracks = sorted((t for t in s.tracks if t['sure'] > .08 and now - t['seen'] < 1.5 and not any(t is not q and 3 * t['w'] * t['h'] < q['w'] * q['h'] and abs(t['x'] - q['x']) < .6 * q['w'] and abs(t['y'] - q['y']) < .6 * q['h'] for q in s.tracks)), key=lambda t: -t['sure'])[:6]  # a hand or a gun belongs to the figure it is found in
        if old and now - s.last > (.045 if s.way is None else .095): s.last = now; s.compare(old, o)  # all the depths take three times as long as one
        s.past.append(o); s.out = sorted(((round(t['x'] * s.k), round(t['y'] * s.k), round(t['w'] * s.k), round(t['h'] * s.k), round(t['sure'], 2)) for t in s.tracks if not t['away'] and now - t['seen'] < .3), key=lambda q: -q[4]); return s.out
    def compare(s, a, b):  # what is in the picture A that fits neither the one before it nor the one after it, which is B
        walk = s.way is not None; g = 4 if walk else 2; q = s.DEEP / (1 - s.DEEP) if walk else np.zeros(1, np.float32); tau = max(a['tau'], b['tau']); d = b['yaw'] - a['yaw']; best = lambda z, k: np.take_along_axis(z, k[None], 0)[0]
        way = s.way + d / 2 if walk else 0.0  # the way of the player as it looks from the middle of the turn
        if walk:  # each step goes up and down as well: the height with which most of it fits
            tries = np.arange(-.45, .46, .15); bad = []
            for e in tries: m, no = s.off(b, 5, a, s.where(d, q[::3], way, e, 5), tau); bad.append(s.count(m | no).min(0).mean())
            s.b = float(np.clip(tries[int(np.argmin(bad))], -.7, .7))
        if not walk or b['t'] - s.gone > .3:  # when he stands still, nothing but a figure and the place where it was a moment ago is marked
            calm = abs(d) < .003 and b['t'] - s.gone > 2; m = s.off(b, 2, a, s.where(d, np.zeros(1, np.float32), 0, 0, 2), tau, abs(d) > .15)[0]; m = m[0] & (s.count(m)[0] > (2 if calm else 6))  # a thin line is the edge of a wall that does not fit to the point
            if not walk or m.mean() < .02: return s.found(b, m, 2, new=not walk and abs(d) < .3, least=5 if calm else 12)
        m, no = s.off(b, g, a, s.where(d, q, way, s.b, g), tau); c = s.count(m)
        k = c.argmin(0); b.update(cost=best(c, k), bad=best(m, k), deep=k)
        for t in s.tracks:  # how near it is, by the way everything flows there
            z = s.DEEP[k[max(0, int(t['y'] / g)):int((t['y'] + t['h'] / 2) / g) + 1, max(0, int((t['x'] - t['w'] / 2) / g)):int((t['x'] + t['w'] / 2) / g) + 1]]
            if z.size and not t['away']: t['near'] += .4 * (float(np.percentile(z, 35)) - t['near'])
        if 'cost' not in a: return
        m, no = s.off(a, g, b, s.where(-d, -s.DEEP, way - d, s.b, g), tau); c = s.count(m); most = np.where(a['cost'] < 6, a['deep'], 0).astype(np.uint8)
        for _ in range(6): most = np.pad(most, 1); most = np.maximum(np.maximum(most[:-2, 1:-1], most[2:, 1:-1]), np.maximum(most[1:-1, :-2], most[1:-1, 2:]))
        c[np.arange(len(c))[:, None, None] > most + 1] = 99; k = c.argmin(0)  # what was hidden a moment ago lies behind what is beside it: it cannot flow faster than that
        s.found(a, best(m, k) & a['bad'] & (np.minimum(best(c, k), a['cost']) > 6), g, b)
    def found(s, o, mark, g, newest=None, new=True, least=5):  # what is marked in the picture O, put together to figures. While walking it is not the newest one, and each is looked for there
        ys, xs = np.nonzero(mark)
        if len(ys) < 4 or len(ys) > .25 * mark.size: return
        c = 8 // g; n = s.W // 8 + 3; at = ys // c * n + xs // c; full = set(np.nonzero(np.bincount(at) >= (1 if newest else 2))[0].tolist()); near = [i * n + j for i in (-2, -1, 0, 1, 2) for j in (-1, 0, 1)]; parts = []
        while full:
            todo = [full.pop()]; mine = list(todo)
            while todo: i = todo.pop(); q = [i + e for e in near if i + e in full]; full.difference_update(q); todo += q; mine += q
            on = np.isin(at, mine); y, x = ys[on] * g, xs[on] * g; (l, r), (u, d) = np.sort(x)[[len(x) // 50, -1 - len(x) // 50]], np.sort(y)[[len(y) // 50, -1 - len(y) // 50]]; len(x) > 4 and parts.append([float(l), float(u), float(r + g), float(d + g), x, y])
        i = 0
        while i < len(parts) < 12:  # legs, a head and a gun that stir while the rest stands still
            l, u, r, d = parts[i][:4]
            for j in range(i + 1, len(parts)):
                L, U, R, D = parts[j][:4]
                if min(r, R) - max(l, L) > -.1 * max(r - l, R - L) and max(u, U) - min(d, D) < .4 * max(d - u, D - U) and 9 * min(len(parts[i][4]), len(parts[j][4])) > max(len(parts[i][4]), len(parts[j][4])): z = parts.pop(j); parts[i] = [min(l, L), min(u, U), max(r, R), max(d, D), np.append(parts[i][4], z[4]), np.append(parts[i][5], z[5])]; i = -1; break
            i += 1
        new = new and len(parts) < 6 and o['t'] - s.shot > .45  # when it stirs everywhere at once the light has changed, or the player was pushed or has shot: no time to find anything new
        for l, u, r, d, x, y in parts:
            w, h = r - l, d - u
            if len(x) < least or w < 4 or h < (6 if least < 9 else 9) or w > .6 * s.W or w > 3 * h: continue
            q = np.linspace(0, len(y) - 1, min(len(y), 90)).astype(int); t = dict(x=(l + r) / 2, y=(u + d) / 2, w=w, h=h, vx=0.0, vy=0.0, yaw=o['yaw'], t=o['t'], sure=0.0, seen=o['t'], stirred=-9.0, away=False, calm=not newest, near=0.0); t['u'], t['v'] = (x[q] + .5 - t['x']) / w, (y[q] + .5 - t['y']) / h; t['look'] = o['flat'][y[q] * s.W + x[q]].view(np.uint8).reshape(-1, 4)[:, :2].astype(np.int16)
            if not newest or s.find(t, newest, .3): s.believe(t, len(y) * g * g / (w * h), newest, new)
    def find(s, t, o, reach=.15):  # looks for a figure in a newer picture: where it has to be after the turn, and round there. True when it was found
        dt = o['t'] - t['t']; a = math.atan((t['x'] - s.mx) / s.f) - (o['yaw'] - t['yaw']); X = s.f * math.tan(max(-1.3, min(1.3, a))); k = math.sqrt((s.f ** 2 + X * X) / (s.f ** 2 + (t['x'] - s.mx) ** 2)); w, h, Y = t['w'] * k, t['h'] * k, (t['y'] - s.my) * k + s.my; X += s.mx
        t['away'] = abs(a) >= 1.3 or not -w * .2 < X < s.W + w * .2
        if t['away']: t.update(x=X, y=Y, w=w, h=h, yaw=o['yaw'], t=o['t'], vx=0.0, vy=0.0); return False
        if s.way is not None:  # it comes nearer, and flows away from where one walks to, as much as what lies round it
            e = dt / s.GAP; z = (1 - t['near'] * math.cos(s.way)) ** -e; w, h, X, Y = w * z, h * z, (X - s.mx) * z - s.f * t['near'] * math.sin(s.way) * e + s.mx, (Y - s.my) * z + s.my
        x, y = X + t['vx'] * dt, Y + t['vy'] * dt
        def at(x, y, sizes): px, py = [np.stack([m + e * n * z for z in sizes]).astype(np.intp) for m, e, n in ((x, t['u'], w), (y, t['v'], h))]; return np.where((px >= 0) & (px < s.W) & (py >= 0) & (py < s.H), py * s.W + px, 0)
        def cost(x, y, sizes, dx, dy):  # how badly it fits there. What is hidden or beyond the edge does not count
            c = o['flat'].take(at(x, y, sizes)[:, None] + (dy * s.W + dx)[None, :, None], mode='clip'); ok = c != 0
            e = np.abs(c.view(np.uint8).reshape(*c.shape, 4)[..., :2] - t['look']); e = np.minimum(e[..., 0] + e[..., 1], 60) * ok; n = ok.sum(-1); return np.where(n > .4 * len(t['u']), e.sum(-1) / np.maximum(n, 1), 60)
        still = cost(X, Y, (1,), np.zeros(1, np.intp), np.zeros(1, np.intp))[0, 0]; z = 1
        if still > 2:
            sx, sy = max(1, round((3 + reach * w + 60 * dt) / 4)), max(1, round((2 + reach / 3 * h + (40 if s.way is not None else 15) * dt) / 2)); sizes = (.94, 1, 1.07) if s.way is not None else (1,); c = cost(x, y, sizes, s.wide[0] * sx, s.wide[1] * sy); usual = float(np.median(c)); i, j = divmod(int(c.argmin()), 45); z = sizes[i]; dx, dy = s.wide[0][j] * sx, s.wide[1][j] * sy
            e = max(1, (sx + 1) // 3), max(1, (sy + 1) // 3); c = cost(x + dx, y + dy, (z,), s.close[0] * e[0], s.close[1] * e[1])[0]; j = int(c.argmin()); low = float(c[j]); x, y = x + dx + s.close[0][j] * e[0], y + dy + s.close[1][j] * e[1]
            if low > 26 or low > max(6, .75 * usual): t.update(x=X, y=Y, w=w, h=h, yaw=o['yaw'], t=o['t'], vx=0.0, vy=0.0); return False
        else: x, y = X, Y
        if dt > 0: a = min(1, dt / .15); t['vx'] = max(-250, min(250, t['vx'] + a * ((x - X) / dt - t['vx']))); t['vy'] = max(-80, min(80, t['vy'] + a * ((y - Y) / dt - t['vy'])))
        if s.way is not None: w, h = w * z, h * z; c = o['flat'].take(at(x, y, (1,))[0]); t['look'] = np.where(c[:, None] != 0, (t['look'] + c.view(np.uint8).reshape(-1, 4)[:, :2]) // 2, t['look']).astype(np.int16)  # while walking nothing else tells that it has changed
        t.update(x=float(x), y=float(y), w=w, h=h, yaw=o['yaw'], t=o['t'], seen=o['t']); return True
    def believe(s, t, full, walk, new):  # a figure that has stirred: one that is known already, two that stand close together, or a new one
        same = [q for q in s.tracks if not q['away'] and abs(q['x'] - t['x']) < .5 * max(q['w'], t['w']) and abs(q['y'] - t['y']) < .5 * max(q['h'], t['h'])]; gain = .28 if walk else .6 if full > .1 else .45
        same.sort(key=lambda q: abs(q['x'] - t['x']) / t['w'] + abs(q['y'] - t['y']) / t['h'] + abs(math.log(q['w'] / t['w'])) + abs(math.log(q['h'] / t['h'])))
        if len(same) > 1 and t['w'] < 1.4 * same[0]['w']: same = same[:1]  # it is this one, and not two that stand close together
        for q in same:
            if t['seen'] - q['stirred'] > .05: q['sure'] += (1 - q['sure']) * gain
            q['stirred'] = t['seen']
        if len(same) == 1:
            q = same[0]
            for m, n in ('x', 'w'), ('y', 'h'):  # when only a leg stirs the box stays as it is, but so that the leg lies in it
                if t[n] > .5 * q[n]: q[m] += .7 * (t[m] - q[m]); q[n] += (.5 if t[n] > q[n] else .35) * (t[n] - q[n])
                else: e = max(0, abs(t[m] - q[m]) + t[n] / 2 - q[n] / 2); q[m] += math.copysign(e, t[m] - q[m]); q[n] *= .95
            q['u'], q['v'] = (t['x'] + t['u'] * t['w'] - q['x']) / q['w'], (t['y'] + t['v'] * t['h'] - q['y']) / q['h']; q['look'] = t['look']
        elif not same and new: t.update(sure=gain, stirred=t['seen']); s.tracks.append(t)


# ---- knowing a thing again
# Knows things again in pictures after one look. Flat worlds: the very same little picture, to the point. Three dimensions: colours that belong to the thing
# and to hardly anything else give a few boxes, a small grid of colours and light, learned from the example against known scenery, judges them. numpy only.
N = 32768; GW, GH, OUT = 12, 16, 8  # colours; points at which a box is looked at; how many half points a window may stick out of the picture
TOP, GAM, STEP, LEAST, MIX, FAR, LAM = 40, .6, 1.22, .08, .5, .28, .15  # boxes that are judged; evidence is a sum over area ** (1 - GAM); steps of size; least evidence against that of the example; weight of evidence and of size; how careful with few examples
_q = np.minimum(np.sqrt(np.arange(256) / 255) * 32, 31).astype(np.uint8)  # 32 steps of brightness, finer in the dark
_mid = np.array([np.arange(256)[_q == i].mean() if (_q == i).any() else (i + .5) ** 2 / 1024 * 255 for i in range(32)]); _n = np.arange(N); _rgb = np.stack([_mid[_n >> 10], _mid[_n >> 5 & 31], _mid[_n & 31]], 1)  # the colour each number stands for
def _num(c): c = _q[np.clip(c, 0, 255).astype(np.uint8)].astype(np.uint16); return c[..., 0] << 10 | c[..., 1] << 5 | c[..., 2]
_lit = [_num(_rgb * l).astype(int) for l in np.geomspace(.28, 1.5, 13)]; _k = _rgb.max(1) + 14
_hue = np.stack([(_rgb[:, 0] - _rgb[:, 1]) / _k * 1.5, (_rgb[:, 1] - _rgb[:, 2]) / _k * 1.5, np.log(_rgb.mean(1) + 10)], 1).astype(np.float32)  # two hues that light does not change, and the light (a factor becomes a sum)
_near = np.array([(0, 0, 1, 1), (.12, 0, 1, 1), (-.12, 0, 1, 1), (0, .1, 1, 1), (0, -.1, 1, 1), (0, 0, 1.25, 1), (0, 0, .8, 1), (0, 0, 1.15, 1.15), (0, 0, .87, .87)])  # a little to all sides, wider, taller

_tint = (np.clip(_hue[:, 0] / 1.5 * 16 + 16.5, 0, 31).astype(int) << 5) + np.clip(_hue[:, 1] / 1.5 * 16 + 16.5, 0, 31).astype(int)  # the colour without its light, in 32 x 32 steps

def _tints(h):
    h = np.pad(np.bincount(_tint, h, 1024).reshape(32, 32), 1); h = h[:-2] * .25 + h[1:-1] * .5 + h[2:] * .25; h = h[:, :-2] * .25 + h[:, 1:-1] * .5 + h[:, 2:] * .25; return h.ravel()[_tint] / h.sum()
def _lights(h): return sum(np.bincount(m, h, N) for m in _lit) / len(_lit)  # how often the colours would be seen in other light
def _soft(h):  # neighbours in colour count a little too
    h = h.reshape(32, 32, 32)
    for a in range(3): h = np.moveaxis(h, a, 0); g = h * .5; g[1:] += h[:-1] * .25; g[:-1] += h[1:] * .25; h = np.moveaxis(g, 0, a)
    return h.ravel() / h.sum()
def _cover(a, b):  # shared area of all boxes A with all boxes B: of the smaller one, and of both together
    x = np.minimum(a[:, None, 0] + a[:, None, 2], b[:, 0] + b[:, 2]) - np.maximum(a[:, None, 0], b[:, 0]); y = np.minimum(a[:, None, 1] + a[:, None, 3], b[:, 1] + b[:, 3]) - np.maximum(a[:, None, 1], b[:, 1])
    o = np.maximum(x, 0) * np.maximum(y, 0); A, B = a[:, None, 2] * a[:, None, 3], b[:, 2] * b[:, 3]; return o / np.minimum(A, B), o / (A + B - o)
def _apart(b, most, inside=2.):  # which of the boxes, best first, are not on a better one
    i, u = _cover(b, b); bad = (u > most) | (i > inside); free = np.ones(len(b), bool); keep = []
    for n in range(len(b)):
        if free[n]: keep.append(n); free &= ~bad[n]
    return keep
def _move(b, j): W, H = b[:, None, 2] * j[:, 2], b[:, None, 3] * j[:, 3]; return np.stack([b[:, None, 0] + b[:, None, 2] * (.5 + j[:, 0]) - W / 2, b[:, None, 1] + b[:, None, 3] * (.5 + j[:, 1]) - H / 2, W, H], 2)  # boxes B, moved and stretched by J
def _pack(p): p = p.astype(np.uint32); return p[..., 0] << 16 | p[..., 1] << 8 | p[..., 2]

class Same:  # one little picture that is looked for point by point; what lies behind it does not count
    def __init__(s, q, x, y, w, h):
        H, W = q.shape; s.w, s.h = w, h; b = q[y:y + h, x:x + w]; e = np.full((h + 2, w + 2), 1 << 24, np.int64); y0, x0, y1, x1 = max(y - 1, 0), max(x - 1, 0), min(y + h + 1, H), min(x + w + 1, W); e[y0 - y + 1:y1 - y + 1, x0 - x + 1:x1 - x + 1] = q[y0:y1, x0:x1]
        ring = np.ones((h + 2, w + 2), bool); ring[1:-1, 1:-1] = False; back = np.zeros((h + 2, w + 2), bool); cs, ns = np.unique(e[ring & (e < 1 << 24)], return_counts=True)
        for i in np.argsort(-ns)[:6]:  # behind the thing: joined to the outside in one colour; a neighbour that touches has its colour too, but then nearly all would go
            a = e == cs[i]; g = ring & a
            for _ in range(80):
                f = g.copy(); f[1:] |= g[:-1]; f[:-1] |= g[1:]; f[:, 1:] |= g[:, :-1]; f[:, :-1] |= g[:, 1:]; f &= a
                if (f == g).all(): break
                g = f
            if ns[i] > .3 * ns.sum() or (g & ~ring).sum() < .3 * w * h: back |= g
        m = ~back[1:-1, 1:-1]
        if w * h < 5000:  # specks that do not hang together with the rest (stars behind a ship) are not the thing
            left, bits = m.copy(), []
            while left.any() and len(bits) < 60:
                g = np.zeros((h + 2, w + 2), bool); j, i = np.argwhere(left)[0]; g[j + 1, i + 1] = True; n = 0
                while g.sum() != n: n = g.sum(); f = g | np.roll(g, 1, 0) | np.roll(g, -1, 0); g = (f | np.roll(f, 1, 1) | np.roll(f, -1, 1)); g[1:-1, 1:-1] &= m; g[[0, -1]] = False; g[:, [0, -1]] = False
                bits.append(g[1:-1, 1:-1]); left &= ~bits[-1]
            if bits: most = max(b.sum() for b in bits); m = np.any([b for b in bits if b.sum() >= .08 * most], 0)
            f = np.pad(m, 1); like = sum((np.roll(e, (a, b), (0, 1)) == e) & np.roll(f, (a, b), (0, 1)) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b); rim = sum(np.roll(back, d, a) for a in (0, 1) for d in (1, -1)) > 0; g = m & ((like == 0) & rim)[1:-1, 1:-1]
            if g.sum() < .2 * m.sum(): m &= ~g  # nor is a single point on the outline that is like none beside it
        if m.sum() < max(3, .08 * w * h): m[:] = True
        yy, xx = np.nonzero(m); v = b[yy, xx]; u, inv, c = np.unique(q, return_inverse=True, return_counts=True); r = np.argsort(c[inv.reshape(q.shape)[y + yy, x + xx]] + np.random.default_rng(0).random(len(v)), kind='stable')
        s.y, s.x, s.v = yy[r], xx[r], v[r]; f = np.pad(m, 1); s.edge = []  # pairs of points on both sides of the outline: they must differ as they do here
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)): j, i = np.nonzero(m & ~f[1 + dy:h + 1 + dy, 1 + dx:w + 1 + dx]); g = e[j + 1, i + 1] != e[j + 1 + dy, i + 1 + dx]; s.edge.append((j[g], i[g], j[g] + dy, i[g] + dx))
        s.edge = [np.concatenate(z) for z in zip(*s.edge)]; s.plain = len(np.unique(v)) < 3; s.whole = bool(m.all())
    def find(s, q):
        H, W = q.shape; F = q.ravel(); o = np.flatnonzero(F == s.v[0]) - s.y[0] * W - s.x[0]; o = o[(o >= 0)]; o = o[(o % W <= W - s.w) & (o // W <= H - s.h)]; at = s.y * W + s.x; n = 1
        while n < len(at) and len(o): t = 1 if n < 6 else 64; o = o[(F[o[:, None] + at[n:n + t]] == s.v[n:n + t]).all(1)]; n += t
        if not len(o): return []
        y, x = np.divmod(o, W); y0, x0, y1, x1 = s.edge
        if len(y0): a, b = y[:, None] + y1, x[:, None] + x1; out = (a < 0) | (a >= H) | (b < 0) | (b >= W); g = (out | (q[np.clip(a, 0, H - 1), np.clip(b, 0, W - 1)] != q[y[:, None] + y0, x[:, None] + x0])).mean(1)
        else: g = np.ones(len(o))
        if s.plain: z = g > .45; o, y, x, g = o[z], y[z], x[z], g[z]  # a patch of one colour is everywhere inside a larger one
        r = np.lexsort((o, -np.round(g, 1)))[:400]; at = {}; keep = []  # touching is fine, lying on one another is not
        for i in r.tolist():
            a, b = int(x[i]), int(y[i]); u, v = a // s.w, b // s.h
            if not any(abs(a - A) < .9 * s.w and abs(b - B) < .9 * s.h for U in (u - 1, u, u + 1) for V in (v - 1, v, v + 1) for A, B in at.get((U, V), ())): at.setdefault((u, v), []).append((a, b)); keep.append((a, b, s.w, s.h))
        return keep

class Kind: pass

class Kinds:
    def __init__(s, size): s.w, s.h = size; s.seen = np.zeros(N); s.rooms = []; s.kinds = {}; s.n = 0
    def _look(s, p):  # the picture as colour numbers; a flash that lies over everything (even black has its colour, and all black the same) is taken away
        p = np.ascontiguousarray(p); f = np.sort(p[3::7, 3::7].reshape(-1, 3), 0).astype(float); flash = len(f) and (f[len(f) // 50] - f[0]).max() < 3; f = f[len(f) // 50] if flash else np.zeros(3); a = f.max() / 255
        if .06 < a and f.min() < .3 * f.max(): v = [np.frombuffer(p[..., i].tobytes().translate(_q[np.clip((np.arange(256) - f[i]) / max(1 - a, .2), 0, 255).astype(np.uint8)].tobytes()), np.uint8).reshape(p.shape[:2]).astype(np.uint16) for i in range(3)]
        else: v = np.frombuffer(p.tobytes().translate(_q.tobytes()), np.uint8).reshape(p.shape).astype(np.uint16); v = v[..., 0], v[..., 1], v[..., 2]
        return v[0] << 10 | v[1] << 5 | v[2]
    def scenery(s, p): c = s._look(p); s.seen += np.bincount(c.ravel(), minlength=N) / c.size; s.rooms = (s.rooms + [c])[-12:]
    def _colours(s, k):  # how much more often a colour is in the thing than elsewhere, and how much of that the example has
        b = s.seen + sum(o.near for o in s.kinds.values()); one = np.log((_soft(_lights(k.own)) + 2e-5) / (_soft(_lights(b) + .3 * b) + 2e-5)); two = np.log((_tints(k.own) + 1e-3) / (_tints(b) + 1e-3)); k.lut = np.clip((one + two) / 5, -1, 1).astype(np.float32); k.up = np.maximum(k.lut, 0); k.much = 1e9; k.size = 1.
        for c, b in k.ex: I = s._sums(k, c); x0, y0, x1, y1 = [int(round(v / 2)) + OUT for v in (b[0], b[1], b[0] + b[2], b[1] + b[3])]; x0, x1 = np.clip((x0, x1), 0, I.shape[1] - 1); y0, y1 = np.clip((y0, y1), 0, I.shape[0] - 1); k.much = min(k.much, max(4 * float(I[y1, x1] - I[y0, x1] - I[y1, x0] + I[y0, x0]) / (b[2] * b[3]) ** (1 - GAM), .05)); k.size = b[2] * b[3]
    def _sums(s, k, c):  # running sums of how much each point has the thing's colours, less what is usual in this very picture; two points in one
        H, W = c.shape[0] // 2, c.shape[1] // 2; m = k.up.take(c[:2 * H, :2 * W], mode='clip'); m = m[::2] + m[1::2]; m = (m[:, ::2] + m[:, 1::2]) * .25; m -= m.mean(); I = np.zeros((H + 1 + 2 * OUT, W + 1 + 2 * OUT), np.float32)
        np.cumsum(np.cumsum(m, 1, out=m), 0, out=I[OUT + 1:OUT + 1 + H, OUT + 1:OUT + 1 + W]); I[:, OUT + 1 + W:] = I[:, OUT + W:OUT + 1 + W]; I[OUT + 1 + H:] = I[OUT + H:OUT + 1 + H]; return I
    def _find(s, k, c, n=TOP):  # the windows of all sizes that hold most of the thing's colours for their size
        I = s._sums(k, c); J = np.ascontiguousarray(I[::2, ::2]); o = []; h = max(10, 7 / k.shape); least = k.much * LEAST
        while h < c.shape[0] * 1.1:
            w = h * k.shape; A, f = (I, 2) if min(w, h) < 11 else (J, 4); a, b = max(2, round(w / f)), max(2, round(h / f)); h *= STEP
            if b >= A.shape[0] or a >= A.shape[1]: break
            v = A[b:, a:] - A[:-b, a:]; v -= A[b:, :-a]; v += A[:-b, :-a]; z = 4 / (f * f * a * b) ** (1 - GAM); i = np.flatnonzero(v > least / z)
            if len(i) > 1500: i = i[np.argpartition(-v.ravel()[i], 1500)[:1500]]
            if len(i): H, W = v.shape; j, i = np.divmod(i, W); q = v[j, i]; g = (q >= v[np.maximum(j - 1, 0), i]) & (q >= v[np.minimum(j + 1, H - 1), i]) & (q >= v[j, np.maximum(i - 1, 0)]) & (q >= v[j, np.minimum(i + 1, W - 1)]); i, j, q = i[g], j[g], q[g]; t = f / 2; o.append(np.stack([(i * t - OUT) * 2, (j * t - OUT) * 2, np.full(len(i), a * f), np.full(len(i), b * f), q * z], 1))
        if not o: return np.zeros((0, 5))
        o = np.concatenate(o); o = o[np.argsort(-o[:, 4])[:3 * n]]; return o[_apart(o, .6)[:n]]
    def _patches(s, k, c, b):  # what is in the boxes B and a little round them, as numbers that do not depend on size and light
        H, W = c.shape; u = np.linspace(-.17, 1.17, GW); v = np.linspace(-.12, 1.12, GH); x = np.floor(b[:, 0:1] + b[:, 2:3] * u).astype(int); y = np.floor(b[:, 1:2] + b[:, 3:4] * v).astype(int); n = len(b)
        e = (((y >= 0) & (y < H))[:, :, None] & ((x >= 0) & (x < W))[:, None, :]).astype(np.float32); d = c[np.clip(y, 0, H - 1)[:, :, None], np.clip(x, 0, W - 1)[:, None, :]]
        m = k.lut.take(d, mode='clip') * e; h = _hue.take(d, axis=0, mode='clip') * e[..., None]; q = e.sum((1, 2)) + 1e-3; l = h[..., 2]; l = (l - (l.sum((1, 2)) / q)[:, None, None]) * e; l = l / (np.sqrt((l * l).sum((1, 2)) / q)[:, None, None] + .15)
        g = lambda a, r, t: a.reshape(n, GH // r, r, GW // t, t).mean((2, 4)).reshape(n, -1); i = m[:, 2:-2, 2:-2]
        return np.concatenate([g(m, 2, 2) * 1.5, g(h[..., 0], 4, 3), g(h[..., 1], 4, 3), g(l, 2, 2) * .4, i.mean((1, 2))[:, None] * 2, (i > .25).mean((1, 2))[:, None] * 2, np.maximum(i, 0).max(2).mean(1)[:, None]], 1)
    def apart(s, p, name, boxes):
        """How much more of the thing's colours there is inside each frame (x, y its middle, w, h) than beside it. A brown man stands out from a brown wall, a piece of the wall does not."""
        k = s.kinds.get(name)
        if k is None or not len(boxes): return [0.0] * len(boxes)
        m = k.up.take(s._look(p), mode='clip'); H, W = m.shape; o = []
        for x, y, w, h in boxes: l, r, t, d, g = max(0, int(x - w / 2)), min(W, int(x + w / 2)), max(0, int(y - h / 2)), min(H, int(y + h / 2)), max(3, int(.8 * w)); q = np.concatenate([m[t:d, max(0, l - g):max(0, l - 2)].ravel(), m[t:d, r + 2:r + g].ravel()]); o.append(float(m[t:d, l:r].mean()) / (float(q.mean()) + .02) if q.size and r > l and d > t else 0.0)
        return o
    def learn(s, name, p, box):
        x, y, w, h = [float(v) for v in box[:4]]; c = s._look(p); k = s.kinds.get(name); X, Y = max(0, round(x)), max(0, round(y)); W, H = max(2, min(round(x + w), c.shape[1]) - X), max(2, min(round(y + h), c.shape[0]) - Y)
        if k is None: k = s.kinds[name] = Kind(); k.ex = []; k.same = []; k.own = np.zeros(N); k.near = np.zeros(N); k.flat = False; k.at = set()
        d = c[Y:Y + H, X:X + W]; yy, xx = np.mgrid[0:d.shape[0], 0:d.shape[1]]; g = np.exp(-((xx + .5 - W / 2) / (.4 * W)) ** 2 - ((yy + .5 - H / 2) / (.5 * H)) ** 2)  # the middle belongs to the thing for sure, the corners hardly
        k.own += np.bincount(d.ravel(), g.ravel(), N) / g.sum(); k.near += 4 * (np.bincount(c.ravel(), minlength=N) - np.bincount(d.ravel(), minlength=N)) / c.size; k.ex.append((c, (x, y, w, h))); q = _pack(p); t = Same(q, X, Y, W, H); k.same.append(t); k.at.add((X, Y)); k.flat |= len(t.find(q)) > 1
        for o in s.kinds: s._fit(o)
    def _fit(s, name):
        k = s.kinds[name]; k.shape = float(np.exp(np.mean([np.log(b[2] / b[3]) for _, b in k.ex]))); s._colours(k); rng = np.random.default_rng(0); r = rng.uniform; pos, neg, part = [], [], []
        good = np.concatenate([[[0, 0, 1, 1]], np.stack([r(-.09, .09, 24), r(-.07, .07, 24), r(.8, 1.25, 24), r(.87, 1.15, 24)], 1)]); z = r(.2, .72, 60); far = lambda n: r(.4, .75, n) * rng.choice([-1, 1], n)
        bad = np.concatenate([np.stack(v, 1) for v in ((r(-.5, .5, 60) * (1.1 - z), r(-.5, .5, 60) * (1.1 - z), z * r(.8, 1.3, 60), z), (far(20), r(-.3, .3, 20), r(.7, 1.3, 20), r(.8, 1.2, 20)), (r(-.2, .2, 20), far(20), r(.8, 1.2, 20), r(.7, 1.2, 20)), (r(-.5, .5, 25), r(-.4, .4, 25), r(1.5, 2.6, 25), r(1.5, 2.6, 25)))])  # pieces of it, beside it, far too much
        for c, (x, y, w, h) in k.ex[-6:]:
            x0, y0 = max(0, int(x - 1.5 * w)), max(0, int(y - 1.5 * h)); d = c[y0:int(y + 2.5 * h), x0:int(x + 2.5 * w)]
            for l in (1, .45):
                e = d if l == 1 else _num(_rgb[d] * l)
                for j, to in ((good, pos), (bad, part)): q = _move(np.array([[x - x0, y - y0, w, h]]), j)[0]; to.append(s._patches(k, e, q)); q[:, 0] = d.shape[1] - q[:, 0] - q[:, 2]; to.append(s._patches(k, e[:, ::-1], q))
        pos, part = np.concatenate(pos), np.concatenate(part); tops = []
        for c, b in [(c, None) for c in s.rooms] + k.ex[-4:]:
            q = s._find(k, c, 30)
            if b is not None and len(q): q = q[_cover(q, np.array([b]))[0][:, 0] < .15]
            if len(q): neg.append(s._patches(k, c, q))
            if b is None: tops.append((neg[-1], s._proof(k, q)) if len(q) else None)  # only scenery says what is too little: next to the example there may be more of its kind
        for o, z in s.kinds.items():
            if o != name: neg += [np.repeat(s._patches(k, c, np.array([b])), 20, 0) for c, b in z.ex]
        neg = np.concatenate(neg) if neg else part; m = pos.mean(0); A = pos - m; k.w, k.b = [], []
        for v in (neg, part): n = v.mean(0); B = v - n; S = A.T @ A / len(A) * .5 + B.T @ B / len(B); S[np.diag_indices_from(S)] += LAM * np.trace(S) / len(S); w = np.linalg.solve(S, m - n); w /= w @ (m - n); k.w.append(w); k.b.append(w @ n)  # two questions: is it this and not scenery; is it the whole of it and not a piece
        k.w = np.array(k.w).T.astype(np.float32); k.b = np.array(k.b); k.false = [float((s._mark(k, v[0]) + v[1]).max()) if v else -1. for v in tops]; k.cut = max(CUT, float(np.percentile(k.false or [-1.], 90)) + .1)
    def _mark(s, k, f): return (f @ k.w - k.b).min(1)
    def _proof(s, k, q): a = np.log(q[:, 2] * q[:, 3] / k.size); return MIX * (np.log(np.maximum(q[:, 4], 1e-3) / k.much) - GAM * a) + FAR * np.minimum(a, 0)  # how full of its colours, a little less for the small
    def _raw(s, k, c):  # boxes and marks, the best first
        q = s._find(k, c)
        if not len(q): return q
        v = s._mark(k, s._patches(k, c, q)) + s._proof(k, q); i = np.argsort(-v); q = np.concatenate([q[i, :4], v[i][:, None]], 1); return q[_apart(q, .3, .6)]
    def see(s, p, names=None, look=None):
        if not s.kinds: return []
        c = s._look(p); Q = None; o = []; s.n += 1; s.seen += np.bincount(c[s.n % 3::3, ::3].ravel(), minlength=N) * (9 / c.size / 30)  # what is seen all the time is not special
        if s.n % 60 == 0: [s._colours(k) for k in s.kinds.values()]
        for name, k in s.kinds.items():
            if names is not None and name not in names and name != 'nothing': continue
            if look is not None:
                b = np.array([v[:4] for v in look], float).reshape(-1, 4); e = _move(b, _near); v = s._mark(k, s._patches(k, c, e.reshape(-1, 4))).reshape(len(b), -1).max(1) if len(b) else []; o += [(name, *map(float, b[i]), float(1 / (1 + np.exp(-(v[i] - .5) * 8)))) for i in range(len(b))]; continue
            if k.flat or s.n < 40 or s.n % 15 == 0:
                Q = _pack(p) if Q is None else Q; g = [b for t in k.same for b in t.find(Q)]
                if len(g) and not k.flat: k.at |= {b[:2] for b in g}; k.flat = len(g) > 1 or len(k.at) > 5  # the same to the point in many places: a flat world, and what is only alike is not it
                if len(g): g = [g[i] for i in _apart(np.array(g, float), .3, .5)] if len(k.same) > 1 else g; o += [(name, *map(float, b), 1.) for b in g]; continue
            o += [(name, *map(float, b[:4]), float(1 / (1 + np.exp(-(b[4] - k.cut) * 8))) * (.5 if k.flat else 1)) for b in s._raw(k, c)[:12]]
        o.sort(key=lambda v: -v[5]); f = [i for i, v in enumerate(o) if v[5] < 1]; keep = [i for i, v in enumerate(o) if v[5] == 1]  # exact copies stand; of the rest the best at each place
        if f and look is None: F = np.array([o[i][1:5] for i in f]); free = (_cover(F, np.array([o[i][1:5] for i in keep]))[0] < .5).all(1) if keep else np.ones(len(f), bool); keep += [f[i] for i in _apart(F, .4, .7) if free[i]]
        elif f: keep = range(len(o))
        return [(n, x + w / 2, y + h / 2, w, h, a) for n, x, y, w, h, a in (o[i] for i in keep) if n != 'nothing' and (a > .05 or look is not None)]
CUT = .15  # the least mark that counts; known scenery that comes near the thing raises it
