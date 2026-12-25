"""pc_board.py: a board as rows of letters: mines, sudoku, 2048, reversi, tiles that have to be matched, cards, the map of a maze. It is found in a picture by what repeats side by side and one below the other, whatever the game is called and whatever its pieces look like.

  grid(p)                     where the cells are, or None when the picture is no board: a tenth of a second or two, the first time
  Board(eye)                  .rows[r][c] what stands there: '.' the plain cell there is most of, numbers as they are, a letter for every other look, the same one as long as the board lives
  .look() .click(r, c) ..     a few thousandths of a second each; what a click has changed comes back as [(row, column, was, now)]
EYE: look() the newest picture, .x and .y where it begins in the window; click(x, y, button), drag(a, b), wait(secs), now()."""
import collections, math
import numpy as np

def grid(p, least=11, most=190, faint=22, whole=None):
    """The cells of a board, all of one size: (the left edges of its columns and the end of the last one, the same for its rows), or None."""
    q = np.asarray(p)[..., :3].astype(np.int16); H, W = q.shape[:2]; E = np.zeros((2, H, W), np.float32); E[0, :, 1:] = np.abs(np.diff(q, axis=1)).max(2) > faint; E[1, 1:] = np.abs(np.diff(q, axis=0)).max(2) > faint; found = []
    if H < 3 * least or W < 3 * least: return None
    whole = sums(p) if whole is None else whole
    X, Y = pitches(E[0], least, most), pitches(E[1].T, least, most); near = lambda i, C: next((j for j in C if abs(i - j) <= 1), None)
    for d in dict.fromkeys([(i, j) for i in X if (j := near(i, Y))] + [(i, j) for i in X[:3] for j in Y[:3] if near(i, Y) is None and .5 < i / j < 2]):  # nearly always squares
        box = [0, W, 0, H]; r = [None, None]
        for turn in range(5):  # the columns say where the rows have to be looked for, and the other way round
            ax = turn % 2; lo, hi = box[2 * ax], box[2 * ax + 1]
            if turn > 1: lo, hi = max(0, int(lo - 1.3 * d[ax])), min((W, H)[ax], int(hi + 1.3 * d[ax]))
            z = E[0][int(box[2]):int(box[3]), int(lo):int(hi)] if ax == 0 else E[1][int(lo):int(hi), int(box[0]):int(box[1])].T; c = cuts(z, d[ax], d[1 - ax], base(d[ax], (X, Y)[ax])) if min(z.shape) > 20 else None; r[ax] = c and (c[0] + int(lo), *c[1:])
            if not c: break
            box[2 * ax], box[2 * ax + 1] = max(0, r[ax][0]), min((W, H)[ax], r[ax][0] + c[1] * c[2])
        if not (all(r) and r[0][2] > 2 and r[1][2] > 2): continue
        xs, ys = ([round(z[0] + z[1] * i) for i in range(z[2] + 1)] for z in r); known = []; K = np.array(looks(cut(p, xs, ys, all=whole), known, .3)).reshape(len(ys) - 1, -1); top_ = len(known) - 1
        for ax in (0, 1):  # a bar above it may begin and end on such a line too. But what parts the cells does not go through it, and nothing on it is to be seen in the cells
            a, b = r[1 - ax], r[ax]; e = E[1 - ax] if ax else E[1 - ax].T; n = b[2]; k = K if ax else K.T
            if not a[4]:  # no lines: what looks like the cells belongs to them
                L = [K0 for K0 in K.reshape(-1).tolist()]
                if len(set(L)) > .4 * len(L): continue
                while b[2] > 3 and np.isin(k[0], k[1:]).mean() < .4: k = k[1:]; b = b[0] + b[1], b[1], b[2] - 1, *b[3:]
                while b[2] > 3 and np.isin(k[-1], k[:-1]).mean() < .4: k = k[:-1]; b = b[0], b[1], b[2] - 1, *b[3:]
                for side in (-1, 1):
                    while True:
                        at = b[0] + b[1] * (b[2] if side > 0 else -1); w = (W, H)[ax]
                        if at < -.2 * b[1] or at + b[1] > w + .2 * b[1]: break
                        line = [round(at), round(at + b[1])]; other = [round(a[0] + a[1] * i) for i in range(a[2] + 1)]; new = looks(cut(p, *((other, line) if ax else (line, other)), all=whole), known, .3); fresh = [i for i in new if i > top_]
                        if len(fresh) > .45 * len(new) or np.mean([known[i][1] for i in new]) < .5 * np.median([known[i][1] for i in L]): break
                        b = (b[0], b[1], b[2] + 1, *b[3:]) if side > 0 else (b[0] - b[1], b[1], b[2] + 1, *b[3:]); k = np.concatenate([k, [new]] if side > 0 else [[new], k]); top_ = len(known) - 1
                r[ax] = b; K = k if ax else k.T; continue
            def parted(i): y0, y1 = (int(max(0, b[0] + b[1] * (i + v))) for v in (.12, .88)); z = e[y0:y1]; return float(np.mean([z[:, max(0, int(x) - 2):int(x) + 4].mean(0).max() for x in (a[0] + a[1] * k for k in range(1, a[2])) if x < z.shape[1] - 1])) if y1 - y0 > 2 else 0.0
            q = [parted(i) for i in range(n)]; ref = .5 * float(np.median(q)); i, j = 0, n; odd = lambda v, lo, hi: q[v] < ref and np.isin(k[v], k[lo:hi]).mean() < .5
            while j - i > 3 and odd(i, i + 1, j): i += 1
            while j - i > 3 and odd(j - 1, i, j - 1): j -= 1
            r[ax] = b[0] + b[1] * i, b[1], j - i, *b[3:]; K = K[i:j] if ax else K[:, i:j]
        found.append(r)
    out = []
    for a, b in found:
        xs, ys = ([round(z[0] + z[1] * i) for i in range(z[2] + 1)] for z in (a, b)); k = looks(cut(p, xs, ys, all=whole), [], .3); n = len(k); same = sum(c for c in collections.Counter(k).values() if c > 1) / n
        if same > .4 and all(z[3] > (.5 if z[4] else .1) for z in (a, b)): out.append((a[1] * a[2] * b[1] * b[2] / (W * H) * math.sqrt((a[3] + .5 * (not a[4])) * (b[3] + .5 * (not b[4]))) * same * (1 - len(set(k)) / n), a[1] * b[1], xs, ys))  # a board covers much, its lines are clear, and many of its cells look the same
    if not out: return grid(p, least, most, 6, whole) if faint > 6 else None  # squares that are only a little lighter and darker
    top = max(o[0] for o in out); return min((o for o in out if o[0] > .75 * top), key=lambda o: o[1])[2:]
def twins(p, xs, ys, many=80):
    """How many of the cells there are a second time, point by point (0 to 1). On a real board nearly all, because they come from the same few drawings: .9 and more, cards .5. A brick wall or a page with writing on it has .2."""
    w, h = int(np.diff(xs).min()), int(np.diff(ys).min()); m = max(1, int(.1 * min(w, h))); q = np.pad(np.asarray(p)[..., :3], ((h, h), (w, w), (0, 0)), 'edge').astype(np.int16); jy, jx = (max(1, (v - 2 * m) // 14) for v in (h, w)); z = np.stack([q[y + h + m:y + 2 * h - m:jy, x + w + m:x + 2 * w - m:jx].reshape(-1, 3) for y in ys[:-1] for x in xs[:-1]]); some = range(0, len(z), max(1, len(z) // many)); ok = 0
    for i in some: r = (np.abs(z - z[i]).max(2) > 16).mean(1); r[i] = 1; ok += r.min() < .06
    return ok / len(some)
def real(p, xs, ys):  # not a wall of bricks, nor a page with writing on it: the cells come from the same few drawings, point by point or at least at a glance
    H, W = np.asarray(p).shape[:2]
    if (xs[-1] - xs[0]) * (ys[-1] - ys[0]) < .25 * H * W: return False
    return twins(p, xs, ys) > .5 or len(set(looks(cut(p, xs, ys), [], .7))) < .2 * (len(xs) - 1) * (len(ys) - 1)
def pitches(e, least, most):  # how far apart the same comes again, side by side
    e = e[::max(1, len(e) // 240)]; n = e.shape[1]; F = np.fft.rfft(e, 2 * n, axis=1); A = np.fft.irfft((F * np.conj(F)).sum(0), 2 * n)[:n // 2] * n / (n - np.arange(n // 2)); A /= max(A[0], 1e-6)
    r = sorted(((float(A[i] - np.median(A[i - i // 3:i + i // 3 + 1])), i) for i in range(least, min(most, len(A) - 2)) if A[i] >= A[i - 1] and A[i] >= A[i + 1]), reverse=True); return [i for a, i in r[:7] if a > .2 * r[0][0] and a > .012]
def base(d, all): return sum(abs(i / d - round(i / d)) < .06 for i in all if i > 1.5 * d) > 2 and not any(abs(d / i - round(d / i)) < .06 for i in all if i < .7 * d)  # what comes again two, three and four times as far: then it is no chance
def straight(e, n):  # only those edges that go on for so long: the border of a tile, not the outline of what is on it
    c = np.pad((e > 0).cumsum(0, np.int32), ((n, 0), (0, 0))); m = c[n:] - c[:-n] >= .9 * n; k = np.pad(m[::-1].cumsum(0, np.int32), ((n, 0), (0, 0))); return (k[n:] - k[:-n] > 0)[::-1] & (e > 0)
def longest(ok):  # the longest row of yes. One that is missing in between does no harm
    best = 0, 0; i = 0
    while i < len(ok):
        j = i
        while j < len(ok) and (ok[j] or j > i and j + 1 < len(ok) and ok[j + 1]): j += 1
        best = max(best, (i, j), key=lambda z: z[1] - z[0]); i = max(j, i + 1)
    return best
def cuts(e, d, other, sure=False):
    """E: the edges that run downwards. Where do the cells begin that are D wide and OTHER high? (the first, how wide exactly, how many, how clear, whether there are lines) or None"""
    def folded(f): n = len(f) // d; g = np.pad(f, (0, (n + 1) * d - len(f))).reshape(n + 1, d); return n, np.sort(g, 0)[-max(3, (n + 1) // 2):].mean(0)
    f = straight(e, max(6, int(.55 * other))).mean(0); n, s = folded(f); s = np.convolve(np.r_[s[-1:], s, s[:1]], np.ones(3), 'valid'); top = float(s.max())
    if top > .12:
        hot = np.nonzero(s > .5 * top)[0]; gaps = np.diff(np.r_[hot, hot[0] + d]); i = int(gaps.argmax()); arc = d - int(gaps[i]); mid = int(hot[(i + 1) % len(hot)]) + arc / 2; w = arc / 2 + 1.6; pull = 0.0; got = []  # the shortest piece that holds all strong lines
        for x in [mid + k * d for k in range(-1, n + 2)] if arc <= .4 * d else []:  # a line, or the edges on both sides of a gap: there one cell ends and the next begins
            x += pull; lo, hi = int(max(0, math.floor(x - w - 1))), int(min(len(f), math.ceil(x + w + 2)))
            if hi - lo < 2: got.append((x, 0.0)); continue
            z = f[lo:hi]; m = float(z.max()); c = float((z * np.arange(lo, hi)).sum()) / max(1e-6, float(z.sum())) if m > .3 * top else x; c = c if abs(c - x) < 3 else x; pull += .5 * (c - x); got.append((c, m))
        if got:
            es = sorted((m for _, m in got), reverse=True); ref = es[min(len(es) - 1, max(1, len(es) // 3))]; i, j = longest([m > .4 * ref for _, m in got])
            if j - i > 2: k = np.arange(i, j); m, b = np.polyfit(k, [got[v][0] for v in k], 1); return float(b + m * i), float(m), j - i - 1, float(np.mean([got[v][1] for v in k])), True
    f = e.mean(0); n, s = folded(f); wide = max(3, d // 8); s = np.convolve(np.r_[s, s, s], np.ones(wide) / wide, 'same')[d:2 * d]; o = int(s.argmin())  # no lines: pieces with nothing between them
    if s.min() > (.85 if sure else .45) * s.mean(): return None
    m = np.pad(f[o:], (0, (d - (len(f) - o) % d) % d)).reshape(-1, d); v = m.mean(1); ref = float(np.sort(v)[-max(3, len(v) // 2):].mean()); ok = v > .4 * ref
    if s.min() > .45 * s.mean(): t = np.median(m[ok], 0); t = t - t.mean(); z = m - m.mean(1, keepdims=True); ok &= (z @ t) / (np.linalg.norm(z, axis=1) * np.linalg.norm(t) + 1e-9) > .5  # text and bars are as full of edges as the pieces, but in other places
    i, j = longest(ok.tolist()); return (o + i * d, float(d), j - i, ref, False) if j - i > 2 else None
def sums(p): return np.pad(np.asarray(p)[..., :3].astype(np.int32).cumsum(0).cumsum(1), ((1, 0), (1, 0), (0, 0)))
def cut(p, xs, ys, n=12, all=None):  # each cell without its rim, as a small picture: (rows, columns, N, N, 3)
    if all is None: x, y = max(0, min(xs)), max(0, min(ys)); p = np.asarray(p)[y:max(ys) + 1, x:max(xs) + 1]; xs, ys = [v - x for v in xs], [v - y for v in ys]; all = sums(p)
    c = all; H, W = c.shape[0] - 1, c.shape[1] - 1
    def ends(v, top): v = np.asarray(v, float); a = np.clip(np.round(v[:-1, None] + np.diff(v)[:, None] * (.1 + .8 * np.arange(n + 1)[None] / n)), 0, top).astype(int); lo = np.minimum(a[:, :-1], top - 1); return lo, np.maximum(a[:, 1:], lo + 1)
    (y0, y1), (x0, x1) = ends(ys, H), ends(xs, W); at = lambda y, x: c[y[:, None, :, None], x[None, :, None, :]]; return ((at(y1, x1) - at(y0, x1) - at(y1, x0) + at(y0, x0)) / ((y1 - y0)[:, None, :, None] * (x1 - x0)[None, :, None, :])[..., None]).astype(np.float32)
def ink(v): return float(np.abs(v - np.median(v, axis=(0, 1))).mean())  # how much there is on it
def looks(z, known, near):  # which cells look the same: a number for each, row by row. KNOWN: [(look, its ink)], new ones are added
    v = z.reshape(-1, *z.shape[2:]); g = np.median(v, (1, 2)); u = (v - g[:, None, None]).reshape(len(v), -1); a = np.abs(u).mean(1); best = np.full(len(v), 9e9); out = np.full(len(v), -1)
    def far(gk, uk, ak, ix): return (np.abs(u[ix] - uk).mean(1) + .5 * np.abs(g[ix] - gk).mean(1)) / (9 + .5 * (a[ix] + ak))  # thin signs on plain ground differ in few points, and those count. The ground itself may be lighter here and darker there
    for i, (k, b) in enumerate(known): m = np.median(k, (0, 1)); d = far(m, (k - m).ravel(), b, slice(None)); new = d < best; best[new] = d[new]; out[new] = i
    out[best > near] = -1
    while len(left := np.nonzero(out < 0)[0]): i = left[0]; known.append((v[i], float(a[i]))); d = far(g[i], u[i], a[i], left); out[left[d <= near]] = len(known) - 1; out[i] = len(known) - 1
    return out.tolist()
hexed = lambda c: '#%02x%02x%02x' % tuple(int(round(float(v))) for v in c)

class Board:
    LETTERS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'
    def __init__(s, eye): s.eye = eye; s.rows = []; s.known = []; s.names = []; s.near = .2; s.find()
    def find(s):
        """Looks for the board anew: another level may be larger."""
        p = s.eye.look(); g = grid(p)
        if not g: raise OSError('no board is to be seen there: nothing repeats side by side and one below the other')
        s.xs, s.ys = g; z = cut(p, *g); n = z.shape[0] * z.shape[1]
        if not s.known:
            while len(set(looks(z, [], s.near))) > .4 * n and s.near < .7: s.near += .1  # a ground with a pattern of its own
        s.rows = []; s.read(p); return s
    def alive(s, wait):  # things go from cell to cell in it while nobody does anything: then it is no game in which one thinks turn by turn
        p = np.asarray(s.eye.look())[..., :3].astype(np.int16); wait(.4); q = np.asarray(s.eye.look())[..., :3]
        if q.shape != p.shape: return True
        d = np.abs(p - q).max(2) > 30; return sum(d[int(y0):int(y1), int(x0):int(x1)].mean() > .02 for y0, y1 in zip(s.ys, s.ys[1:]) for x0, x1 in zip(s.xs, s.xs[1:])) > 1
    def number(s, p, r, c):  # what is written in this cell, when it is a number
        import pc_play as Y
        from PIL import Image
        if Y.Digits.KNOWN is None: Y.Digits.school()
        x0, x1, y0, y1 = s.xs[c], s.xs[c + 1], s.ys[r], s.ys[r + 1]; dx, dy = (x1 - x0) * .08, (y1 - y0) * .08; v = np.ascontiguousarray(np.asarray(p)[max(0, int(y0 + dy)):int(y1 - dy), max(0, int(x0 + dx)):int(x1 - dx), :3])
        if min(v.shape[:2]) < 10: return None
        f = max(1, -(-64 // v.shape[0])); v = np.asarray(Image.fromarray(v).resize((v.shape[1] * f, v.shape[0] * f), Image.BICUBIC)) if f > 1 else v; q = Y.Digits.cut(v, tall=140); M, R, D = Y.Digits.KNOWN; out = ''
        if not q or len(q) > 5 or min(x[3] for x in q) < .85 * max(x[3] for x in q) or q[0][3] < .14 * v.shape[0]: return None
        for x in q:
            best = {}
            for d, w in zip(D, (M @ x[4] - .35 * np.abs(R - x[2] / x[3])).tolist()): best[d] = max(best.get(d, -1), w)
            o = sorted(best.items(), key=lambda g: -g[1])
            if not o[0][0] or o[0][1] < .82 or o[0][1] - o[1][1] < (.12 if o[0][1] < .84 else .04) or len(q) < 2 and x[3] < .33 * v.shape[0] and (o[0][1] < .9 or o[0][1] - o[1][1] < .25): return None  # a small one has to be beyond doubt
            out += o[0][0]
        return int(out)
    def read(s, p):
        z = cut(p, s.xs, s.ys); k = looks(z, s.known, s.near); C = z.shape[1]; many = collections.Counter(k)
        for i in sorted(range(len(s.names), len(s.known)), key=lambda i: k.index(i)): s.names.append(None)
        if '.' not in s.names and (i := next((i for i, _ in many.most_common() if s.known[i][1] < 6 or many[i] > .3 * len(k)), None)) is not None: s.names[i] = '.'
        if '.' in s.names and len(many) > 1:  # light and dark by turns, as on a chessboard: both are empty
            i = s.names.index('.'); j = next((j for j, _ in many.most_common(3) if j != i and s.names[j] is None and s.known[j][1] < 6), None); K = np.array(k).reshape(-1, C); odd = np.add.outer(np.arange(len(K)), np.arange(C)) % 2
            if j is not None and many[j] > .2 * len(k) and len(set(odd[K == i].tolist())) == 1 and len(set(odd[K == j].tolist())) == 1: s.names[j] = '.'
        for i in dict.fromkeys(k):
            if s.names[i] is None: j = k.index(i); n = s.number(p, *divmod(j, C)) if s.known[i][1] > .8 else None; s.names[i] = str(n) if n is not None else next((x for x in s.LETTERS if x not in s.names), '?')
        s.kinds = k; s.p = p; was = s.rows; s.rows = [[s.names[i] for i in k[a:a + C]] for a in range(0, len(k), C)]; return [(r, c, was[r][c], v) for r, w in enumerate(s.rows) for c, v in enumerate(w) if was[r][c] != v] if was and len(was) == len(s.rows) and len(was[0]) == C else []
    def look(s):
        """What stands there now: .rows, and what is another than at the last look, as [(row, column, was, now)]."""
        return s.read(s.eye.look())
    def at(s, r, c): return s.p.x + (s.xs[c] + s.xs[c + 1]) // 2, s.p.y + (s.ys[r] + s.ys[r + 1]) // 2  # its middle, in points of the window
    def stands(s, secs=1.2, since=.3):  # until something has changed and has come to rest. SINCE: how long it may take to begin
        part = lambda: np.asarray(s.eye.look())[max(0, s.ys[0]):s.ys[-1]:3, max(0, s.xs[0]):s.xs[-1]:3, :3].astype(np.int16); t0 = s.eye.now(); a = part(); first = s.small; new = False; calm = 0
        while (t := s.eye.now() - t0) < secs:
            if not new and first is not None and first.shape == a.shape: new = bool((np.abs(a - first).max(2) > 24).mean() > .0004)
            if calm > 2 and (new or t > since): break
            s.eye.wait(.02); b = part(); calm = calm + 1 if a.shape == b.shape and (np.abs(a - b).max(2) > 24).mean() < .0004 else 0; a = b
        return s.look()
    small = None
    def before(s): s.small = np.asarray(s.eye.look())[max(0, s.ys[0]):s.ys[-1]:3, max(0, s.xs[0]):s.xs[-1]:3, :3].astype(np.int16)
    def click(s, r, c, button='left', secs=1.2):
        """Clicks into this cell, waits until the board stands still again, and tells what has changed: [(row, column, was, now)]."""
        s.before(); s.eye.click(*s.at(r, c), button); return s.stands(secs)
    def drag(s, a, b, secs=1.2): s.before(); s.eye.drag(s.at(*a), s.at(*b)); return s.stands(secs)
    def where(s, name): return [(r, c) for r, w in enumerate(s.rows) for c, v in enumerate(w) if v == name]
    def told(s):  # what the letters look like
        n = collections.Counter(v for w in s.rows for v in w); out = []
        for i, name in enumerate(s.names):
            if name and n[name] and not name.isdigit() and name not in [x[0] for x in out]: v, a = s.known[i]; g = np.median(v, axis=(0, 1)); far = np.abs(v - g).max(2); out.append((name, f'{name} {n[name]} times, ' + (f'{hexed(v[far > .5 * far.max()].mean(0))} on ' if a > 5 else '') + hexed(g)))
        return '; '.join(x for _, x in out[:24])
    def __str__(s): w = max(len(v) for r in s.rows for v in r); n = len(str(len(s.rows) - 1)); return '\n'.join([' ' * n + '  ' + ' '.join(str(i if w > 1 else i % 10).rjust(w) for i in range(len(s.rows[0]))), *(f'{i:>{n}}  ' + ' '.join(v.rjust(w) for v in r) for i, r in enumerate(s.rows)), s.told()])
    __repr__ = __str__
