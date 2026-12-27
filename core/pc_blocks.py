"""Pieces of four cells fall into a well, and a row that is full goes away: Tetris, and all that are like it. Nobody says so. The pupil (pc_mind) sees that something falls that consists of four cells and goes to the side by one of them when a key says so;
how large a cell is, where the walls and the floor are, which key turns a piece and which one drops it, it finds out while it plays.

  found(film, log)     film: [(when, picture)], log: [(when, the keys that were down from then on)] -> what it knows of the game, or None
  Blocks(mind, what)   the player: see(t, picture), act(t)"""
import math
from types import SimpleNamespace as Bag
import numpy as np
from pc_mind import parts, off

def as_key(q): return q.shape, q.tobytes()
WAYS = {}  # every piece as it can lie: how it lies after one, two and three quarter turns to the left
for _q in ([[1, 1, 1, 1]], [[1, 1], [1, 1]], [[0, 1, 0], [1, 1, 1]], [[0, 1, 1], [1, 1, 0]], [[1, 1, 0], [0, 1, 1]], [[1, 0, 0], [1, 1, 1]], [[0, 0, 1], [1, 1, 1]]):
    for _k in range(4): _z = np.ascontiguousarray(np.rot90(np.array(_q, bool), _k)); WAYS[as_key(_z)] = [np.ascontiguousarray(np.rot90(_z, j)) for j in range(4)]
SIDE = {'left': -1, 'right': 1, 'a': -1, 'd': 1}; PLAIN = {as_key(np.ones(z, bool)) for z in ((2, 2), (1, 4), (4, 1))}

def lumps(m, close=1): _, l, t, r, b, n = parts(m, close); return [(int(l[i]), int(t[i]), min(int(r[i]) - close, m.shape[1]), min(int(b[i]) - close, m.shape[0])) for i in range(len(l)) if n[i] >= 24]
def shares(m, rows, cols):  # how much of each cell there is
    h, w = m.shape; ys, xs = np.linspace(0, h, rows + 1).round().astype(int), np.linspace(0, w, cols + 1).round().astype(int); return np.add.reduceat(np.add.reduceat(m.astype(np.int32), ys[:-1], 0), xs[:-1], 1) / np.outer(np.diff(ys), np.diff(xs))
def four(m, L=None):
    """A field of True and False, cut out as closely as possible: is it a piece of four cells? (how it lies, how large a cell is, how much of a cell is filled)"""
    h, w = m.shape
    for r, c in ((1, 4), (4, 1), (2, 2), (2, 3), (3, 2)):
        a, b = (h + .5) / r, (w + .5) / c
        if min(a, b) < 4 or abs(a - b) > .1 * max(a, b) + .7 or L and abs((a + b) / 2 - L) > .08 * L + .7: continue
        e = shares(m, r, c); q = e > .5 * e.max()
        if q.sum() == 4 and e.max() > .3 and as_key(np.ascontiguousarray(q)) in WAYS and (q.all() or e[~q].max() < .2 * e.max() + .03): return np.ascontiguousarray(q), (a + b) / 2, float(e[q].mean())
def turns(q): return WAYS[as_key(q)]
def alike(a, b): return any(np.array_equal(a, z) for z in turns(b))  # the same piece, however it lies
def way_round(a, b): return 0 if np.array_equal(a, turns(a)[2]) else next((z for z in (1, 3) if np.array_equal(b, turns(a)[z])), 0)  # 1: it has turned to the left, 3: to the right, 0: that cannot be told
def lattice(at, L):  # all these places lie on one grid: the sizes of a cell with which that goes
    c = L * np.arange(.87, 1.1301, .002); d = (np.array(sorted(set(at)), float) - min(at))[:, None] / c; return c[(np.abs(d - d.round()) * c).max(0) < 1.01]
def sized(spots, L):
    """How large a cell is, more closely than one piece can tell: in a picture that was made smaller a cell has 7.4 points, and ten of them are another well than ten times 8. SPOTS: where pieces have been, [(left, top)]."""
    if not len(c := lattice([x for x, _ in spots], L)): return None
    tops = {y for _, y in spots}; z = np.intersect1d(c, lattice(tops, L)) if len(tops) > 3 else ()  # does it fall by whole cells as well?
    c = z if len(z) else c; w = np.exp(-.5 * ((c / L - 1) / .03) ** 2); return float((c * w).sum() / w.sum())
def fours(m, L=None): return sorted([(x[0], x[1], x[2], x[3], *f) for x in lumps(m) if (f := four(m[x[1]:x[3], x[0]:x[2]], L))], key=lambda x: x[1])

def found(film, log):
    film = [f for f in film if f[1].shape == film[-1][1].shape]; n = len(film); on = [(t, k) for (t, q), (_, was) in zip(log[1:], log) for k in q - was if t > film[0][0]] if n else []; keys = {k for _, k in on}
    if n < 8 or not (keys >= {'left', 'right'} or keys >= {'a', 'd'}): return None
    tries = 5
    for j in dict.fromkeys((n - 1, 3 * n // 4, n // 2)):
        for i in dict.fromkeys((0, n // 4, n // 2, 5 * n // 8, 3 * n // 4, 7 * n // 8)):  # two pictures between which it has fallen by its own height: what lies outside of both places is the ground
            if i > j - 4: break
            a, b = film[i][1], film[j][1]; q = fours(off(a, b) > 24)
            pairs = [(A, B) for A in q for B in q if B[1] >= A[3] - 1 and abs(A[5] - B[5]) <= .1 * A[5] + .5 and abs(A[0] - B[0]) <= 7 * A[5] and alike(A[4], B[4])]
            if len(pairs) > 2: continue  # one falls at a time. Where many do, it is another game
            for A, B in pairs:
                if not tries: return None
                tries -= 1; ground = b.copy(); z = slice(B[1], B[3]), slice(B[0], B[2]); ground[z] = a[z]
                if w := follows(film, ground, (A[5] + B[5]) / 2, A, on, log): return w
    return None
def follows(film, ground, L, A, on, log):
    """Does it go to the side when a key says so, by whole cells, and never against the key? And is it the same one that falls, without anybody pressing down?"""
    u0, u1 = max(0, int(A[0] - 9 * L)), int(A[2] + 9 * L); T = [t for t, _ in film]; known = {}
    def at(i, near=None):  # where the falling one is in this picture: (when, left, top, how it lies, how much of a cell is filled)
        if i not in known: known[i] = [(T[i], x[0] + u0, x[1], x[4], x[6], x[5]) for x in fours(off(film[i][1][:, u0:u1], ground[:, u0:u1]) > 24, L)]
        return min(known[i], key=lambda x: abs(x[1] - (near or A)[1 if near else 0]) + abs(x[2] - (near[2] if near else 0)), default=None)
    when = [t for t, _ in log]; plain = as_key(A[4]) in PLAIN
    def held(t0, t1): return set().union(*(q for _, q in log[max(0, int(np.searchsorted(when, t0)) - 1):max(1, int(np.searchsorted(when, t1)))]))  # every key that was down in this time
    def falls(i, p):  # followed from picture to picture, a second to both sides: how far does it come down by itself?
        far = 0; xs = [p[1]]
        for d in (1, -1):
            z, k = p, i + d
            while 0 <= k < len(T) and abs(T[k] - T[i]) < 1.3 and (y := at(k, z)) and abs(y[1] - z[1]) < 3.3 * L and -.4 * L < (y[2] - z[2]) * d < 3.3 * L:
                t0, t1 = sorted((T[k], T[k - d]))
                if abs(y[1] - z[1]) > .2 * L and not held(t0 - .35, t1) & set(SIDE): return False  # nobody told it to go to the side
                far += (y[2] - z[2]) * d * (not held(t0, t1) - set(SIDE)); xs.append(y[1]); z = y; k += d
        return far > .8 * L and (not plain or len(set(xs)) > 1 and len(lattice(xs, L)) > 0)  # a square or a bar is to be found in many a game: such a one has to jump from cell to cell
    yes, no, turn, late, steps, top, mine, down_ = {}, 0, None, [], [], A[1], [], []
    for i, (t, k) in enumerate(on):
        end = min(t + .32, *(e + .03 for e, _ in on[i + 1:i + 2]), T[-1]); a, b = int(np.searchsorted(T, t + .01)) - 1, int(np.searchsorted(T, end)) - 1
        if a < 0 or b <= a or end < t + .1 or not (p := at(a)) or not (q := at(b, p)): continue
        d = (q[1] - p[1]) / L; down = (q[2] - p[2]) / L; same = np.array_equal(p[3], q[3]); top = min(top, p[2])
        if down < -1.3 or down > 4 or not alike(p[3], q[3]): continue  # another piece
        mine += [p, q]
        if k in SIDE and same and abs(d) > .5:
            good = d * SIDE[k] > 0 and abs(d - round(d)) < .3; yes[k] = yes.get(k, 0) + good; no += not good
            if good: down_.append((a, p)); steps.append((abs(q[1] - p[1]), round(abs(d)))); late += [next((T[c] for c in range(a + 1, b + 1) if (z := at(c, p)) and z[1] != p[1]), end) - t]
        elif k not in SIDE and not same: turn = k, way_round(p[3], q[3])
        elif k not in SIDE and abs(d) > .5: no += 1
    pair = next(((a, b) for a, b in (('left', 'right'), ('a', 'd')) if yes.get(a) and yes.get(b)), None)
    if not pair or no or 2 * sum(falls(i, p) for i, p in down_) <= len(down_): return None
    q = [x for i in known for x in known[i] if abs(x[1] - A[0]) < 5 * L]; last = max(q, key=lambda x: x[0]); by_steps = sum(a for a, _ in steps) / sum(n for _, n in steps); spots = [(x[1], x[2]) for x in mine]; return Bag(L=sized(spots, float(np.median([x[5] for x in mine]))) or by_steps, spots=spots, ground=ground, left=pair[0], right=pair[1], soft='s' if pair[0] == 'a' else 'down', turn=turn, late=float(np.clip(np.median(late), .02, .3)), last=last, full=float(np.median([x[4] for x in q])), top=top)

def places(S, q):
    """Every way to let this piece fall into the well: (how many quarter turns to the left, column, row it comes to lie in, the well after that), S[0] is the row at the bottom."""
    R, C = S.shape; high = np.where(S.any(0), R - np.argmax(S[::-1], 0), 0); out = []; seen = set()
    for k, z in enumerate(turns(q)):
        if as_key(z) in seen: continue
        seen.add(as_key(z)); h, w = z.shape; up = z[::-1]; low = np.argmax(up, 0)
        for c in range(C - w + 1):
            u = int((high[c:c + w] - low).max())
            if u + h > R: continue
            B = S.copy(); B[u:u + h, c:c + w] |= up; out.append((k, c, u, h, B))
    return out
def judged(B, u, h):
    """How good these wells are, by the six well known measures: B (which one, row from the bottom, column), in which row the piece lies, how high it is."""
    n, R, C = B.shape; full = B.all(2); gone = full.sum(1)
    if gone.any():
        for i in np.nonzero(gone)[0]: B[i] = np.concatenate([B[i][~full[i]], np.zeros((int(gone[i]), C), bool)])
    wall = np.ones((n, R, 1), bool); W = np.concatenate([wall, B, wall], 2); rows = (W[:, :, 1:] != W[:, :, :-1]).sum((1, 2)); F = np.concatenate([np.ones((n, 1, C), bool), B, np.zeros((n, 1, C), bool)], 1); cols = (F[:, 1:] != F[:, :-1]).sum((1, 2)); over = np.maximum.accumulate(B[:, ::-1], 1)[:, ::-1]; holes = (over & ~B).sum((1, 2)); open_ = ~over & W[:, :, :-2] & W[:, :, 2:]; run = np.zeros((n, C), int); wells = np.zeros(n)
    for i in range(R - 1, -1, -1): run = (run + 1) * open_[:, i]; wells += run.sum(1)
    return -4.5002 * (u + (h - 1) / 2) + 3.4181 * gone - 3.2179 * rows - 9.3487 * cols - 7.8993 * holes - 3.3856 * wells

class Blocks:
    TAP, PAUSE = .035, .03
    felt = False; due = None; until = 0.0; gain = 0  # what the last keys have to bring about, and how long that may take
    def __init__(s, m, w):
        s.m = m; s.__dict__.update(vars(w)); s.turn, s.dir = w.turn or (None, 0); s.todo = []; s.till = 0.0; s.H, s.W = w.ground.shape[:2]; s.floor = None; s.S = None; s.piece = None; s.goal = None; s.state = 'falls'; s.at_drop = None; s.rows = s.pieces = 0; s.fresh = True; s.slam = None; s.vain = 0; s.seen_new = m.at
        up = 'w' if s.left == 'a' else 'up'; s.turns = [k for k in dict.fromkeys((up, 'x', 'z', 'space', 'up', 'w', 'enter')) if k not in (s.left, s.right, s.soft)]; s.slams = ['space', up]; s.tried = {}; s.looks = []; s.stands(*w.last[1:4])
        if k := m.knack: s.__dict__.update({x: k[x] for x in ('turn', 'dir', 'slam') if x in k}); s.tests = 'turn' not in k; s.stiff = not s.tests and not s.turn; s.slams = [x for x in s.slams if x != s.turn]  # from the last round, or the last time
    def stands(s, x, y, shape):  # where the well stands
        s.floor = None; g = s.sides(x, y, shape); s.walls = g and g[:2]; s.C = g and g[2]; s.L = g[3] if g else s.L; s.feel = [] if g else [s.left, s.right]; s.box(); s.floor = s.walls and s.bottom(y + shape.shape[0] * s.L + 2, s.x0 + 1, s.x1 - 1); s.box()
    def sides(s, x, y, shape):
        """The walls as the picture tells them: from the piece to both sides as long as the ground looks as it does above and below it. (where the first column begins, where the last one ends, how many there are, how large they are)"""
        L = s.L; n, k = int(round(L)), max(1, int(.17 * L)); x = int(round(x)); low = s.bottom(y + shape.shape[0] * L + 2, x + 1, x + shape.shape[1] * L - 1) or s.H; z = np.median(s.ground[int(s.top):int(low)].astype(np.int16), 0); like = z[x + k:x + n - k]; tone = np.median(like, 0)
        def same(c): l = int(round(x + c * L)) + k; return k <= l and l + len(like) + k <= s.W and np.abs(z[l:l + len(like)] - like).max() < 26
        def edge(c, d):  # the very place where another colour begins
            for i in range(int(2.2 * L)):
                u = int(x + (c + .5) * L) + d * i
                if not 0 <= u < s.W: return None
                if np.abs(z[u] - tone).max() > 26: return float(u + (d < 0))
        a = b = 0
        while a > -14 and same(a - 1): a -= 1
        while b < 14 and same(b + 1): b += 1
        e, f = edge(a, -1), edge(b, 1)
        if e is None or f is None: return (x + a * L, x + (b + 1) * L, 10, L) if b - a == 9 else None
        many = (f - e) / L; n = 10 if abs(many - 10) < .75 else round(many)
        if not 6 <= n <= 14 or abs(many - n) > .75: return None
        L = sized(s.spots, (f - e) / n) or L
        if abs((f - e) / L - n) > .12: e = x - round((x - e) / L) * L; f = e + n * L  # a border that belongs to neither: the pieces know better
        return e, f, n, (f - e) / n
    def bottom(s, y, x0, x1):  # the floor as the picture tells it: going down from the piece, where all across the well another colour begins
        z = np.median(s.ground[:, max(0, int(x0)):max(int(x0) + 1, int(x1))].astype(np.int16), 1); n = max(4, int(s.L))
        for v in range(int(y) + 1, s.H):
            if np.abs(z[v] - np.median(z[max(0, v - n):v], 0)).max() > 26: return float(v)
        return None
    def box(s):  # the piece of the picture that has to be looked at
        l, r = s.walls or (max(0, s.last[1] - 10 * s.L), min(s.W, s.last[1] + 14 * s.L)); s.x0 = max(0, int(round(l))); s.x1 = min(s.W, int(round(r))); s.y0 = 0; s.y1 = s.H if s.floor is None else min(s.H, int(round(s.floor)))
    def middles(s, q):  # the colour in the middle of every cell of the well: [row from the bottom][column]
        R = max(4, min(26, max(16, round((s.floor - s.top) / s.L)), int(s.floor / s.L))); L = s.L; c = np.pad(q.astype(np.int32).cumsum(0).cumsum(1), ((1, 0), (1, 0), (0, 0))); at = lambda v, top: np.clip(np.round(v), 0, top).astype(int); y0, y1 = at(s.floor - L * (np.arange(R) + .74), s.H - 1), at(s.floor - L * (np.arange(R) + .26), s.H - 1); x0, x1 = at(s.walls[0] + L * (np.arange(s.C) + .26), s.W - 1), at(s.walls[0] + L * (np.arange(s.C) + .74), s.W - 1); y1, x1 = np.maximum(y1, y0 + 1), np.maximum(x1, x0 + 1)
        return (c[y1][:, x1] - c[y0][:, x1] - c[y1][:, x0] + c[y0][:, x0]) / np.outer(y1 - y0, x1 - x0)[..., None]
    def filled(s, q):
        """Which cells hold a piece: those that look like one that has fallen here, not like the ground. (that, how far each cell is from looking like the ground)"""
        M, G = s.middles(q), s.middles(s.ground); R = len(M); far = lambda a, b: np.abs(a - b).max(-1); band = np.stack([np.median(G[max(0, u - 1):u + 2].reshape(-1, 3), 0) for u in range(R)])[:, None]; B = np.array(s.looks).reshape(-1, 3)
        if len(B):  # what lay there before anybody looked had passed for ground
            z = np.min([far(G, b) for b in B], 0); old = (z < 22) & (far(G, band) > 2 * z + 14)
            for u, k in zip(*np.nonzero(old)): s.ground[s.cell(u, k)] = band[u, 0].astype(np.uint8); G[u, k] = band[u, 0]
        g = np.minimum(far(M, G), far(M, band)); b = np.min([far(M, x) for x in B], 0) if len(B) else np.full(g.shape, 999.0); S = (g > 14) & ((b < g) & (b < 45) | (g > 70))
        for u, k in zip(*np.nonzero(~S & (far(M, G) > 24) & (far(M, band) < 20))): s.ground[s.cell(u, k)] = q[s.cell(u, k)]  # and what is bare now is ground
        return S, g
    def cell(s, u, k): L = s.L; return slice(max(0, int(round(s.floor - (u + 1) * L))), max(0, int(round(s.floor - u * L)))), slice(max(0, int(round(s.walls[0] + k * L))), int(round(s.walls[0] + (k + 1) * L)))
    # ---- seeing
    def see(s, t, q):
        if t - s.seen_new < 2.5: s.m.seen = t
        z = slice(s.y0, s.y1), slice(s.x0, s.x1); d = off(q[z], s.ground[z]); m = d > 24; c = [(a + s.x0, b + s.y0, e + s.x0, f + s.y0, *g) for a, b, e, f, *g in fours(m, s.L)]; known = s.floor is not None and s.walls
        if not c and known and s.S is not None:  # it may touch what lies there already: that is taken out
            m2 = m.copy(); L = s.L
            for u, k in zip(*np.nonzero(s.S)): m2[max(0, int(s.floor - (u + 1) * L - s.y0)):max(0, int(math.ceil(s.floor - u * L - s.y0)) + 1), max(0, int(s.walls[0] + k * L - s.x0)):int(math.ceil(s.walls[0] + (k + 1) * L - s.x0))] = False
            c = [(a + s.x0, b + s.y0, e + s.x0, f + s.y0, *g) for a, b, e, f, *g in fours(m2, s.L)]
        if known and s.S is not None: c = [x for x in c if not s.lies(x)]
        c = [x for x in c if not s.bare(x, q)]; p = c[0] if c else None; s.at = t; old = s.piece
        if p is None:
            if t - s.seen_new > 1.2: s.piece = None
            return
        new = False
        if s.state == 'dropped':
            y, shape, x, when = s.at_drop; same = np.array_equal(p[4], shape) and abs(p[0] - x) < .5 * s.L
            if same and p[1] > y - .5 * s.L:
                if s.how == 'soft': s.at_drop = p[1], shape, x, when if p[1] < y + .5 * s.L else t; s.piece = p; s.seen_new = t; return  # it is on its way down
                if p[1] > y + 2.2 * s.L: s.fell = True; return  # there it lies
                if t - when < .3 + s.late: return
                s.tried['slam', s.key] = 1 if s.slam else 9; s.state = 'falls'; s.piece = p; s.seen_new = t; s.vain += 1; s.slam = None if s.vain > 2 else s.slam; return  # that key does not drop it
            if p[1] > y - .5 * s.L and p[1] > s.top + 3.2 * s.L: return  # somebody who has been lying there
            new = True
        elif old is None or p[1] < old[1] - 1.3 * s.L or not alike(p[4], old[4]): new = True  # the other one has come to rest by itself
        s.piece = p; s.seen_new = t; s.top = min(s.top, p[1]); s.spots.append(p[:2])
        if new or s.fresh:
            if s.state == 'dropped': s.pieces += 1; s.rows += s.gain; s.gain = 0; s.vain = 0; s.slam = s.key if s.how == 'slam' else s.slam
            s.state = 'falls'; s.goal = None; s.tries = 0; s.fell = False; s.fresh = False; s.todo = []; s.due = None; s.m.press()
            if s.pieces < 9 and not s.feel and not s.felt and (L := sized(s.spots, s.L)) and abs(L - s.L) > .004 * s.L: s.L = L; s.S = None; s.stands(p[0], p[1], p[4])  # every place where one has been tells the size more closely
        look = s.look(p, q)
        if new and all(np.abs(look - x).max() > 10 for x in s.looks) and len(s.looks) < 12: s.looks.append(look)
        if new:  # where the lowest one lies is the floor
            low = [x for x in lumps(m) if x[1] + s.y0 > p[3] + s.L and x[3] - x[1] > .6 * s.L]; f = max((x[3] for x in low), default=0) + s.y0
            if low and (s.floor is None or f > s.floor + .5 * s.L or f < s.floor - .5 * s.L and s.pieces > 3): s.floor = float(f); s.box(); return
        if s.floor is not None and s.walls:
            S, g = s.filled(q); h, w = p[4].shape; u, k = round((s.floor - p[3]) / s.L), round((p[0] - s.walls[0]) / s.L); a = max(0, u - 1); mine = g[max(0, u):u + h, max(0, k):k + w]; mine = float(mine.max()) if mine.size else 99.0; S[a:u + h + 1, max(0, k):k + w] = False  # without the piece itself
            if S[:, max(0, k):k + w].any() and (z := s.shadow(S, p[4], k)) and np.mean([g[c] for c in z]) < .75 * mine: S[tuple(zip(*z))] = False  # where it would come to lie there may be its shadow: fainter than the piece
            if s.S is not None and s.goal and not np.array_equal(S, s.S) and s.tries < 4: s.goal = None  # a row has gone meanwhile
            s.S = S
    fell = False; how = key = ''; tries = 0; after = -9.0
    def look(s, p, q): i, j = next(zip(*np.nonzero(p[4]))); L = s.L; return q[p[1]:p[3], p[0]:p[2]][int((i + .26) * L):int((i + .74) * L) + 1, int((j + .26) * L):int((j + .74) * L) + 1].reshape(-1, 3).mean(0)  # the colour in the middle of a cell
    def bare(s, p, q):
        """Is it the ground itself? When that was noted, a shadow may have lain there, and now that it has gone the place looks like a piece."""
        a = s.look(p, q); g = np.abs(a - np.median(q[p[1]:p[3], s.x0:s.x1].reshape(-1, 3), 0)).max()
        if g > 14 or any(np.abs(a - x).max() <= g for x in s.looks): return False
        for i, j in zip(*np.nonzero(p[4])): z = slice(int(p[1] + i * s.L), int(p[1] + (i + 1) * s.L) + 1), slice(int(p[0] + j * s.L), int(p[0] + (j + 1) * s.L) + 1); s.ground[z] = q[z]
        return True
    def lies(s, x):  # it is a part of what has been lying there
        u, k = round((s.floor - x[3]) / s.L), round((x[0] - s.walls[0]) / s.L); (R, C), h = s.S.shape, x[4].shape[0]; return all(0 <= u + h - 1 - i < R and 0 <= k + j < C and s.S[u + h - 1 - i, k + j] for i, j in zip(*np.nonzero(x[4])))
    @staticmethod
    def shadow(S, q, k):  # the four cells that it would fall into, when they are all filled already: [(row, column)]
        R, C = S.shape; h, w = q.shape; q = q[::-1]
        if k < 0 or k + w > C: return None
        for u in range(R - h, -1, -1):
            if not S[u:u + h, k:k + w][q].all(): continue
            B = S.copy(); B[u:u + h, k:k + w] &= ~q; free = lambda v: not (B[v:v + h, k:k + w] & q).any(); return [(u + i, k + j) for i, j in zip(*np.nonzero(q))] if all(map(free, range(u, R - h + 1))) and (u == 0 or not free(u - 1)) else None
    # ---- acting
    def tap(s, *keys, due=None):
        s.due = due
        for k in keys: s.todo += [(s.TAP, (k,)), (s.PAUSE, ())]
    def act(s, t):
        m = s.m
        if t < s.till: return
        if s.todo:
            d, keys = s.todo.pop(0); m.press(*keys); s.till = t + d
            if not s.todo: s.until = t + .3; s.after = t if s.due else t + d + s.late - .02; s.till = t + (d if not s.due else 0)
            return
        p = s.piece
        if p is None or s.state == 'dropped' or s.seen_new < s.after: return
        if s.due and t < s.until and not s.due(p): return
        s.due = None; L = s.L
        if s.feel: return s.feels(p)
        if s.turn is None and s.tests and not np.array_equal(p[4], turns(p[4])[1]): return s.which_turns(p)
        k = round((p[0] - s.walls[0]) / L)
        if s.goal is None:
            S = s.S if s.S is not None else np.zeros((22, s.C), bool); c = [x for x in places(S, p[4]) if x[0] == 0 or not s.stiff]
            if not c: s.goal = p[4], k
            else: v = judged(np.array([x[4] for x in c]), np.array([x[2] for x in c]), np.array([x[3] for x in c])); i = int(np.argmax(v)); s.goal = turns(p[4])[c[i][0]], c[i][1]; s.gain = int(c[i][4].all(1).sum())
        shape, col = s.goal
        if not np.array_equal(shape, p[4]) and s.tries < 6: s.tries += 1; return s.turns_(p, shape)
        if k != col and s.tries < 9 and np.array_equal(shape, p[4]): s.tries += 1; s.tap(*[s.left if col < k else s.right] * abs(col - k), due=lambda q: round((q[0] - s.walls[0]) / s.L) == col); return
        s.drops(t, p)
    tests = True; now = None
    def which_turns(s, p):
        if s.now and s.now[2] == s.pieces and not np.array_equal(s.now[1], p[4]) and alike(s.now[1], p[4]): s.turn = s.now[0]; s.dir = way_round(s.now[1], p[4]); s.slams = [k for k in s.slams if k != s.turn]; s.goal = None; s.m.say(f'{s.turn} turns'); return
        k = min(s.turns, key=lambda k: s.tried.get(k, 0)); n = s.tried[k] = s.tried.get(k, 0) + 1
        if n > 2: s.tests = False; return
        s.now = k, p[4], s.pieces; s.tap(k, due=lambda q: not np.array_equal(q[4], p[4]))
    def turns_(s, p, shape):
        if s.turn is None: s.goal = None; s.stiff = True; return
        if not s.dir and s.now and not np.array_equal(p[4], turns(p[4])[2]) and s.now[2] == s.pieces and (z := way_round(s.now[1], p[4])): s.dir = z  # which way round it goes, one turn has told
        n = next(i for i in range(4) if np.array_equal(turns(p[4])[i], shape)); twice = np.array_equal(p[4], turns(p[4])[2]); s.now = s.turn, p[4], s.pieces; s.tap(*[s.turn] * (1 if twice or not s.dir else n if s.dir == 1 else 4 - n), due=lambda q: np.array_equal(q[4], shape) or not s.dir and not np.array_equal(q[4], p[4]))
    stiff = False  # no key turns a piece
    def drops(s, t, p):
        k = (s.slam or next((k for k in s.slams if s.tried.get(('slam', k), 0) < 2 and k != s.turn), None)) if s.turn or not s.tests else None; s.at_drop = p[1], p[4], p[0], t; s.state = 'dropped'; s.fell = False
        if k: s.how, s.key = 'slam', k; s.tried['slam', k] = s.tried.get(('slam', k), 0) + (s.slam is None); s.tap(k)
        else: s.how, s.key = 'soft', s.soft; s.m.press(s.soft)
    def feels(s, p):  # the picture does not tell where the walls are: go there and see
        k = s.feel[0]; was = s.tried.get('wall')
        if was and was[0] == k and abs(was[1] - p[0]) < .4 * s.L:
            s.tried[k] = p[0] if k == s.left else p[2]; s.feel.pop(0); s.tried['wall'] = None
            if not s.feel: l, r = s.tried[s.left], s.tried[s.right]; s.felt = True; s.C = max(4, round((r - l) / s.L)); s.walls = l, r; s.L = (r - l + (.5 if s.full < .97 else 0)) / s.C; s.floor = s.floor or s.bottom(p[3] + 2, l + 1, r - 1); s.box()
            return
        s.tried['wall'] = k, p[0]; s.tap(*[k] * (4 if was and was[0] == k else 7))
    # ---- telling
    def knack(s): return {'left': s.left, 'right': s.right, **({'turn': s.turn, 'dir': s.dir} if s.turn or s.stiff else {}), **({'slam': s.slam} if s.slam else {})}  # what holds for the next round, and for the next time
    def told(s):
        n = len(s.S) if s.S is not None else 0
        return f'pieces of four cells fall into a well of {s.C or "?"} columns, {s.L * s.m.k:.0f} points a cell; {s.left} and {s.right} move them' + (f', {s.turn} turns them' if s.turn else '') + (f', {s.slam} drops them' if s.slam else f', {s.soft} makes them fall faster') + f'. So far {s.pieces} pieces and {s.rows} full rows'
