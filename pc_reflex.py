"""Two ready-made players for games in which nothing has to be thought over, only to be quick: a paddle that has to be where the ball comes, and a figure that runs by itself and has to jump at the right moment.
Somebody who sees the picture says which one is the figure. How it is moved, what the ball is, how fast everything goes and how long a leap takes they find out by themselves, in the first second or two.

  Paddle(tools, me=None, ball=None, by='', seen=None) ME, BALL: a place (x, y) in the picture where it is, None: it finds that itself. BY: 'mouse', 'left right', 'w s', or '' to find out
  Runner(tools, me=None, jump='space', duck='', seen=None)   what comes towards it is leapt over, or passed under
  SEEN: the picture from which the place was read. Everything has gone on since then

TOOLS: look() the newest picture (rows, columns, 3) with .at, when it was taken; point(x, y) puts the pointer there, in points of that picture; hold(keys) holds exactly these; now(); wait(secs).
.play() goes on until somebody stops it. .log what has happened, .state() how it stands, .pics what it has seen lately."""
import collections, heapq, math
import numpy as np

_n = np.arange(256, dtype=np.int16)
def off(a, b):  # how far each point is from a colour, or from another picture
    a, b = np.asarray(a), np.asarray(b)
    if a.ndim == 1: return float(np.abs(a.astype(float) - b).max())
    if b.ndim > 1: return np.abs(a.astype(np.int16) - b.astype(np.int16)).max(-1)
    x, y, z = (np.abs(_n - int(round(float(v)))).astype(np.uint8) for v in b); return np.maximum(np.maximum(x[a[..., 0]], y[a[..., 1]]), z[a[..., 2]])
def ground_of(p):  # the colour there is most of
    q = (np.asarray(p)[::3, ::3, :3] >> 3).reshape(-1, 3).astype(np.int32); c = (q[:, 0] << 10) | (q[:, 1] << 5) | q[:, 2]; b = int(np.bincount(c, minlength=32768).argmax()); m = c == b; return np.median(np.asarray(p)[::3, ::3, :3].reshape(-1, 3)[m], 0)
def grounds(p, many=3):  # what may be the ground: the colour there is most of, and every other one that covers a sixth of the picture
    q = (np.asarray(p)[::3, ::3, :3] >> 3).reshape(-1, 3).astype(np.int32); c = np.bincount((q[:, 0] << 10) | (q[:, 1] << 5) | q[:, 2], minlength=32768); out = []
    for i in np.argsort(c)[:-60:-1]:
        v = np.array([i >> 10, i >> 5 & 31, i & 31]) * 8.0 + 4
        if (c[i] > len(q) / 6 or not out) and all(off(v, o) > 40 for o in out): out.append(v)
        if len(out) == many: break
    return out
def runs(m, least=1, gap=0):  # where a row of True and False is True: [(from, to)]. GAP: over holes of so many
    d = np.diff(np.concatenate([[0], np.asarray(m, np.int8), [0]])); a, b = np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]; out = []
    for x, y in zip(a, b):
        if out and x - out[-1][1] <= gap: out[-1][1] = int(y)
        else: out.append([int(x), int(y)])
    return [(x, y) for x, y in out if y - x >= least]
def unread(p, line):  # what stands in the first row below a line of words, when nobody can read it: [(left, top, right, bottom)], from left to right
    from pc_mind import parts
    q = np.asarray(p)[..., :3]; l, t, r, b = (int(v) for v in line); h = b - t; y0, y1 = b + h // 3, min(q.shape[0], b + 8 * h); m = off(q[y0:y1], ground_of(q)) > 60; _, L, T, R, B, n = parts(m, 0); ok = (B - T > .5 * h) & (B - T < 4 * h) & (n > 12)
    if not ok.any(): return []
    first = int(T[ok].min()); tall = float(np.median((B - T)[ok])); row = ok & (T < first + .8 * tall); row = m[first:int(B[row].max())]; return [(x, y0 + first, z, y0 + first + row.shape[0]) for x, z in runs(row.any(0), int(.4 * tall), int(.55 * tall))]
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
    def place(s, p, at):  # a place in the field. Somebody may have read it off a picture of the whole window: when nothing stands there, and something does where that would be, that is meant
        x, y = map(int, at); H, W = p.shape[:2]; m = off(np.asarray(p)[..., :3], ground_of(p)) > 45; there = lambda x, y: 0 <= x < W and 0 <= y < H and m[max(0, y - 9):y + 10, max(0, x - 9):x + 10].any(); a, b = x - int(getattr(p, 'x', 0)), y - int(getattr(p, 'y', 0))
        if not there(x, y) and there(a, b): x, y = a, b
        return min(max(x, 0), W - 1), min(max(y, 0), H - 1)
    def first(s):  # the first pictures of a window may be black: nothing has come yet
        for _ in range(50):
            p = s.look(); q = np.asarray(p)[::8, ::8, :3]
            if int(q.max()) - int(q.min()) > 12: break
            s.t.wait(.04)
        return p
    def wake(s, keys, every=1.0, since=None, read=3):  # nothing goes on: what mostly begins it, one after the other. SINCE: when it still went on. READ: after how many of them the words are looked at; 0: before each of them
        n = s.t.now(); lately = [k for t, k in s.woke if t > (s.moved_ if since is None else since)]
        if s.woke and n - s.woke[-1][0] < (every if len(lately) < 12 else 6): return False
        i = len(lately); words = i % 2 == 0 if not read else i % (len(keys) + 4) == read
        if words and hasattr(s.t, 'again'):  # what stands there, as on every title
            on = s.t.again(); s.woke.append((s.t.now() + 2 * bool(on), 'read')); s.say('it is over, or it asks something: ' + ('gone on by its words' if on else 'no word there leads on')); s.held = ''; return True  # it may count down from three first
        if len(lately) == 12: s.say('nothing moves any more. Look at it')
        k = keys[(i // 2 if not read else i) % len(keys)]; s.woke.append((n, k)); s.say(f'nothing moves: {k}'); s.t.click(getattr(s.last, 'x', 0) + s.last.shape[1] * getattr(s.last, 'scale', 1) // 2, getattr(s.last, 'y', 0) + s.last.shape[0] * getattr(s.last, 'scale', 1) // 2) if k == 'click' else s.tap(k); return True

class Paddle(Quick):
    def __init__(s, tools, me=None, ball=None, by='', seen=None): super().__init__(tools); s.auto = me is None; s.from_ = seen; s.at_me, s.at_ball, s.by, s.said = me, ball, by if by == 'mouse' else '', by; s.hits = s.missed = 0; s.track = collections.deque(maxlen=9); s.walls = None; s.pos = None; s.goal = None; s.aside = 0.0; s.speed = 300.0; s.seen = tools.now(); s.look_ = None; s.still = {}
    def state(s): return f'{s.hits} times met, {s.missed} times missed; ' + (f'by {s.by}; ' if s.by else '') + f'{1 / max(s.took, .005):.0f} pictures a second'
    def play(s):
        p = s.first()
        if s.at_me is None: p = s.find_self()
        q = s.from_ if s.from_ is not None and s.from_.shape == p.shape else p; s.find_me(q); s.pos = s.me_now(p) or s.pos
        while True:
            p = s.look(); n = s.t.now(); s.pos = s.me_now(p) or s.pos
            if not s.by: s.find_way()
            b = s.ball_now(p); s.act(p, b)
            if n - s.moved_ > .8 or n - s.seen > 1.6: s.wake(('space', 'click', 'enter'), 1.0, min(s.moved_, s.seen), 0 if s.auto else 3)
            s.t.wait(.001)
    # ---- the paddle: a bar of one colour, on a line that it never leaves
    def bars(s, p):  # where one could be, the likeliest first: one that lies at the bottom, one that stands at the left or the right edge
        from pc_mind import parts
        q = np.asarray(p)[..., :3]; H, W = q.shape[:2]; big = max(H, W); _, l, t, r, u, n = parts(off(q, ground_of(q)) > 45, 0); out = []
        for i in np.nonzero(n > 40)[0]:
            w, h = int(r[i] - l[i]), int(u[i] - t[i]); x, y = (l[i] + r[i]) / 2 / W, (t[i] + u[i]) / 2 / H
            if max(w, h) < 1.8 * min(w, h) or not .035 * big < max(w, h) < .4 * big or n[i] < .7 * w * h: continue
            like = (3 if y > .7 else .5 if y < .12 else 0) if w > h else (2 if x < .12 else 1.9 if x > .88 else 0)
            if like: out.append((like + max(w, h) / big, (int(l[i] + r[i]) // 2, int(t[i] + u[i]) // 2)))
        return [at for _, at in sorted(out, reverse=True)]
    def find_self(s):  # nobody has said where it is, perhaps because the game has not even begun: its words lead into it, and then there is a bar
        hasattr(s.t, 'again') and s.t.again() and s.say('begun by its words')
        for i in range(400):
            p = s.look()
            if z := s.bars(p): s.at_me = z[0]; return p
            i > 10 and s.wake(('space', 'click', 'enter'), read=0); s.t.wait(.03)
        raise ValueError('there is nothing like a paddle to be seen: say where it is')
    def find_me(s, p):
        x, y = s.place(p, s.at_me); H, W = p.shape[:2]; q = np.asarray(p)[..., :3]; g = ground_of(p); c = np.median(q[max(0, y - 1):y + 2, max(0, x - 1):x + 2].reshape(-1, 3), 0)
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
        def back(k, d):  # and does the other key bring it back? The paddle of a game that only shows itself goes about as well. Some glide on for a moment: first it has to stand
            goes(lambda: s.hold(''), .15); e = goes(lambda: s.hold(k), .35); s.hold(''); return e * d < 0 and abs(e) > .2 * abs(d)
        def to(v): return lambda: s.t.point(*((v, s.line) if s.ax == 0 else (s.line, v)))
        for again in range(8):
            if again in (2, 5) and s.other_one(): s.say('it does not follow, so the one at the other side is tried')
            if s.t.now() - s.moved_ > .5: s.wake(('space', 'click', 'enter'), .3); s.t.wait(.25)
            if again == 1 and hasattr(s.t, 'again') and s.t.again(): s.say('it only shows itself: begun by its words'); s.t.wait(.4); z = s.bars(s.look()); s.at_me = z[0] if z else s.at_me; z and s.find_me(s.last)
            v = .25 * s.long if s.pos > .5 * s.long else .75 * s.long; d = goes(to(v))
            if abs(s.pos - v) < .2 * s.long and abs(d) > .1 * s.long: s.by = 'mouse'; break
            two = [tuple(s.said.split())] if len(s.said.split()) == 2 else []
            for a, b in two + [*(((('left', 'right'), ('a', 'd')) if s.ax == 0 else (('up', 'down'), ('w', 's')))), *((('z', 'x'), (',', '.')) if s.ax == 0 else (('q', 'a'), ('p', 'l'), ('o', 'l'))) * (again % 3 == 1)]:
                k = b if s.pos < .5 * s.long else a; d = goes(lambda: s.hold(k), .25); s.hold('')
                if abs(d) > 5 and back(a if k == b else b, d): s.by = f'{a} {b}' if (d > 0) == (k == b) else f'{b} {a}'; s.speed = max(60.0, abs(d) / .2); break
            if s.by: break
        if not s.by: s.by = 'mouse'; s.say('it is not to be seen what moves it: the pointer is tried on')
        else: s.say(f'it follows {s.by}' + ('' if s.by == 'mouse' else f', about {s.speed:.0f} points a second'))
        s.seen = s.t.now()
    # ---- the ball: small, and it goes
    fixed = np.zeros((0, 2)); scan = -9.0, np.zeros((0, 2)); loose = 1.8; step = 1
    def survey(s, p):  # what looks like the ball and stays where it is: the dashes of a net, bricks, digits
        if s.look_ is None or p.at - s.scan[0] < (.12 if s.scan[0] < 0 or not len(s.fixed) else .7): return
        was, s.track = s.track, collections.deque(maxlen=9); now = np.array([c[:2] for c in s.cells(p)]).reshape(-1, 2); s.track = was; old = s.scan[1]; s.scan = p.at, now
        s.loose = 1.8 + (s.step if s.step > 1 else 0)  # looked at every third point only, a thing lies up to so far beside its place
        if len(now) and len(old): s.fixed = now[(np.abs(now[:, None] - old[None]).max(2) < 1.6).any(1)]
        else: s.fixed = np.zeros((0, 2))
    def cells(s, p):  # everything that is not ground and small enough
        from pc_mind import parts
        q = np.asarray(p)[..., :3]; H, W = q.shape[:2]; x0 = y0 = 0; k = s.step = 1
        if s.track and p.at - s.track[-1][0] < .25:  # round where it must be by now: that is quick
            t, x, y = s.track[-1]; vx, vy = s.pace(); d = p.at - t; r = 45 + 1.6 * math.hypot(vx, vy) * d + 2 * (s.look_ or (0, 10))[1]; x0, y0 = int(min(max(0, x - r), W - 8)), int(min(max(0, y - r), H - 8)); q = q[y0:int(y + r) + 1, x0:int(x + r) + 1]
        elif s.look_ is not None and s.look_[1] > 7: k = s.step = max(1, min(min(H, W) // 220, int(s.look_[1] // 5))); q = q[::k, ::k]  # each side of the ball is still five points: otherwise its size jumps about from picture to picture, and nobody knows it again
        m = off(q, s.g) > 40 if s.look_ is None else off(q, s.look_[0]) < 60; a, b = max(0, int((s.line - s.thick / 2 - 1 - (x0 if s.ax else y0)) / k)), max(0, int((s.line + s.thick / 2 + 2 - (x0 if s.ax else y0)) / k)); o = y0 if s.ax else x0; u, v = max(0, int(((s.pos or 0) - s.size / 2 - 2 - o) / k)), max(0, int(((s.pos or 0) + s.size / 2 + 3 - o) / k))
        if s.ax == 0: m[a:b, u:v] = False
        else: m[u:v, a:b] = False
        L, l, t, r, b, n = parts(m, 0); l, r, t, b = l * k + x0, r * k + x0, t * k + y0, b * k + y0; w, h = r - l, b - t; most = max(10, .09 * min(H, W)); ok = (w <= most) & (h <= most) & (w >= 2) & (h >= 2) & (n * k * k > .4 * w * h)
        if s.look_ is not None: z = s.look_[1]; ok &= (np.maximum(w, h) < 1.9 * z + 3) & (np.maximum(w, h) > .4 * z - 1)
        i = np.nonzero(ok)[0]; return [((l[k] + r[k]) / 2, (t[k] + b[k]) / 2, max(int(w[k]), int(h[k])), int(n[k])) for k in i] if len(i) < 400 else []
    def ball_now(s, p):
        s.survey(p); n = p.at; q = [c for c in s.cells(p) if not len(s.fixed) or np.abs(s.fixed - c[:2]).max(1).min() > s.loose]; keys = {(round(x), round(y)) for x, y, *_ in q}; before = bool(s.still); s.still = {k: s.still.get(k, n) for k in keys}; free = [c for c in q if n - s.still[(round(c[0]), round(c[1]))] < .12]  # what has stood at one place is a digit, or a brick
        z = list(s.track)[-5:]
        if len(z) == 5 and z[-1][0] - z[0][0] > .07 and max(max(a[k] for a in z) - min(a[k] for a in z) for k in (1, 2)) < 2.5: s.fixed = np.vstack([s.fixed, [z[-1][1:]]]); q = [c for c in q if math.hypot(c[0] - z[-1][1], c[1] - z[-1][2]) > 4]; s.track.clear()  # a ball does not stand still: that was a dash of the net, or a letter
        if s.track and n - s.track[-1][0] < .4:
            t, x, y = s.track[-1]; vx, vy = s.pace(); dt = n - t; c = min(free or q, key=lambda c: math.hypot(c[0] - x - vx * dt, c[1] - y - vy * dt), default=None)
            if c and math.hypot(c[0] - x - vx * dt, c[1] - y - vy * dt) < max(26, 1.3 * math.hypot(vx, vy) * dt + 14): return s.took_(p, n, c)
            if c and math.hypot(c[0] - x, c[1] - y) < max(30, 2.5 * math.hypot(vx, vy) * dt + 10): return s.took_(p, n, c)  # it has just been turned back
            return None
        s.track.clear(); s.cand = [z for z in getattr(s, 'cand', []) if n - z[-1][0] < .15]  # lost, or never seen: whatever small thing goes straight on is it
        for c in [c for c in q if before and s.still[(round(c[0]), round(c[1]))] == n]:  # what stood there in the picture before does not go anywhere: a letter is none, however many stand in a row
            z = next((z for z in s.cand if 1.5 < math.hypot(c[0] - z[-1][1], c[1] - z[-1][2]) < 60 and (len(z) < 2 or (c[0] - z[-1][1]) * (z[-1][1] - z[-2][1]) + (c[1] - z[-1][2]) * (z[-1][2] - z[-2][2]) > 0) and abs(c[2] - z[-1][3]) < 5 + 2 * s.step), None)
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
            if s.track and s.t.now() - s.track[-1][0] > .1 and s.t.now() - getattr(s, 'lost_', -9) > .8:  # gone from sight on its way past me: a paddle at the very edge never sees it behind itself
                _, x, y = s.track[-1]; vx, vy = s.pace(); v, dv = (y, vy) if s.ax == 0 else (x, vx); side = 1 if s.line > s.far / 2 else -1
                if dv * side > 20 and abs(v - s.line) < .16 * abs(dv) + s.thick: s.lost_ = s.t.now(); s.missed += 1; s.say('missed'); s.track.clear()
            if s.by != 'mouse': s.hold('')
            return
        n, x, y = b; vx, vy = s.pace(); u, v, du, dv = (x, y, vx, vy) if s.ax == 0 else (y, x, vy, vx); r = (s.look_ or (0, 8))[1] / 2; lo, hi = s.walls or (r, s.long - r)
        if s.walls is None: s.walls = [r, s.long - r]
        s.walls = [min(s.walls[0], u), max(s.walls[1], u)]; lo, hi = s.walls  # where the ball has been there is no wall: it may have been turned back by the side of a brick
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
    def __init__(s, tools, me=None, jump='space', duck='', seen=None): super().__init__(tools); s.from_ = seen; s.at_me, s.jump, s.duck = me, jump, duck; s.leaps = s.falls = 0; s.box = None; s.v = 0.0; s.flight = None; s.air = -9.0; s.seen_ = collections.deque(maxlen=14); s.side = 1; s.since = tools.now(); s.best = 0.0; s.shift = 0.0; s.tries = []; s.low = False; s.till = 0.0; s.up_at = s.rose = None; s.flights = collections.deque(maxlen=7)
    def state(s): return f'{s.leaps} leaps, {s.falls} times begun anew; longest run {max(s.best, s.t.now() - s.since):.0f} s; ' + (f'what comes goes {s.v:.0f} points a second, a leap takes {s.flight or 0:.2f} s; ' if s.v else '') + f'{1 / max(s.took, .005):.0f} pictures a second'
    def play(s):
        p = s.first()
        if s.at_me is None: p = s.find_self()
        s.find_me(s.from_ if s.from_ is not None and s.from_.shape == p.shape else p); s.flight = .55
        while True:
            p = s.look(); n = s.t.now()
            if n - s.moved_ > .7:
                s.up_at = None
                if n - s.since > 1.5: s.over(n)
                s.wake((s.jump, s.jump, 'enter', 'click'), .9); s.since = s.t.now(); s.seen_.clear(); continue
            s.measure(p, n); s.act(p, n); s.t.wait(.001)
    def find_me(s, p):
        x, y = s.place(p, s.at_me); H, W = p.shape[:2]; q = np.asarray(p)[..., :3]; s.g = ground_of(p); m = off(q, s.g) > 45; line = m.mean(1) > .55; z = m.copy(); z[line] = False; b = piece(z, x, y, 14)  # without the line it runs on, which would make it as wide as the field
        if not b or b[2] - b[0] > .4 * W: b = x - 20, y - 20, x + 20, y + 20
        s.box = list(b); s.w, s.h = b[2] - b[0], b[3] - b[1]; s.say(f'the figure is {s.w}x{s.h} at {b[0]},{b[1]}'); s.side = 1 if (b[0] + b[2]) / 2 < W / 2 else -1
        a = max(0, b[3] - max(4, s.h // 4)); i = np.nonzero(line[a:b[3] + 8])[0]; s.foot = a + int(i[0]) if len(i) else b[3] - 2  # where the ground begins that it runs on
    def find_self(s):  # everything goes past it, and it stays where it is, on the ground: that is the figure
        from pc_mind import parts
        hasattr(s.t, 'again') and s.t.again() and s.say('begun by its words')
        for i in range(60):
            s.tap(s.jump); s.t.wait(.9); m = None
            for _ in range(8): p = s.look(); q = off(np.asarray(p)[..., :3], ground_of(p)) > 45; m = q if m is None or m.shape != q.shape else m & q; s.t.wait(.06)
            H, W = m.shape; row = m.mean(1) > .5; z = m.copy(); z[row] = False; low = int(np.nonzero(row)[0].max()) if row.any() else None; _, l, t, r, u, n = parts(z, 2); c = [(int(n[k]), (int(l[k] + r[k]) // 2, int(t[k] + u[k]) // 2)) for k in np.nonzero((n > 30) & (r - l < .3 * W) & (u - t < .7 * H) & (u - t > .05 * H) & ((l + r) / 2 < .6 * W))[0] if low is None or abs(int(u[k]) - low) < .15 * H]
            if c and s.t.now() - s.moved_ < .6: s.at_me = max(c)[1]; return p
        raise ValueError('nothing stays where it is while the rest goes past: say where the figure is')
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

class Snake(Quick):
    """A line that goes from cell to cell, grows by what it eats, and must touch neither itself nor a wall. Nobody has to say where it is: what was ground and is not any more, three times in a line, one as far from the other, is its head. It takes the shortest way to what lies there, if afterwards there is still a way out."""
    WAYS = {'left': (-1, 0), 'right': (1, 0), 'up': (0, -1), 'down': (0, 1)}; BACK = {'left': 'right', 'right': 'left', 'up': 'down', 'down': 'up'}
    def __init__(s, tools, keys=''):
        super().__init__(tools); s.c = None; s.g = None; s.which = 0; s.more = False; k = keys.split(); s.names = dict(zip(s.WAYS, k if len(k) == 4 else s.WAYS)); s.cell = 0.0; s.beat = .15; s.eaten = s.falls = s.best = 0; s.size = 1; s.tone = None; s.tale = []; s.idle = set(); s.stepped = s.tried = tools.now(); s.fresh()
    def told(s, look, how):  # what became of it when I came to something that looks like this. HOW: 1 it was eaten, 2 it was the end
        z = next((z for z in s.tale if off(look, z[0]) < 25), None)
        if z is None: z = [np.array(look, float), 0, 0]; s.tale.append(z)
        z[how] += 1
    def bad(s, look): return any(z[2] > max(1, z[1]) and off(look, z[0]) < 25 for z in s.tale)  # once may be chance: a round can end for another reason just then
    def fresh(s): s.meals = {}; s.trail = []; s.marks = []; s.past = None; s.way = s.sent = None; s.next_ = None
    def state(s): return f'{s.eaten} eaten, {s.size} long now, {max(s.best, s.size)} at most; {s.falls} times begun anew; ' + (f'cells of {s.cell:.0f} points, {1 / s.beat:.0f} steps a second; ' if s.cell else '') + f'{1 / max(s.took, .005):.0f} pictures a second'
    def play(s):
        s.first()
        while True:
            p = s.look(); n = s.t.now(); k = 1
            if min(p.shape[:2]) >= 760:  # a field as large as the screen has nothing more to tell, and takes many times as long to look at
                k = 2 if min(p.shape[:2]) < 1500 else 4
                if hasattr(s.t, 'small'): s.t.small = k
                p = p[::k, ::k]
            s.dim = p.shape[:2]
            if s.follow(p, n): s.go(p)
            elif n - s.moved_ < .5 and n - max(s.stepped, s.tried) > 3 and (s.c is not None or s.more): s.c = None; s.cell = 0.0; s.which += 1; s.tried = n; s.fresh()  # something goes on there, and I am not to be found: it may look different now, or the ground is another one
            elif n - s.stepped > max(1.0, 7 * s.beat):
                if s.trail:
                    s.falls += 1; s.best = max(s.best, s.size); s.say(f'it ended, {s.size} long')
                    if s.next_ is not None: s.told(s.next_, 2)  # what lay there where it wanted to go
                    s.fresh()
                s.wake(('right', 'click', 'right', 'space', 'right', 'enter'), .9 if n - s.moved_ > .8 else 2.5, s.stepped, 0)  # many wait for the first direction, and hear it only after a click
            s.t.wait(.001)
    def follow(s, p, n):
        """Has it gone on by a cell? What is new in its colour is its head."""
        q = np.asarray(p)[..., :3]
        if s.c is None and s.past is None: g = grounds(q); s.g = g[s.which % len(g)]; s.more = len(g) > 1
        m = off(q, s.g) > 45 if s.c is None else off(q, s.c) < 60; was, s.past = s.past, m
        if was is None or was.shape != m.shape: return False
        d = m & ~was
        if int(d.sum()) < 9: return False
        if s.trail and s.cell:  # the cell beside its head has filled up. What lay there in the same colour has hidden most of that: only a few corners are new
            (u, v), r = s.trail[-1], .4 * s.cell; best = None
            for k, (i, j) in s.WAYS.items():
                x, y = s.org[0] + s.cell * (u + i), s.org[1] + s.cell * (v + j); z = slice(max(0, round(y - r)), max(0, round(y + r)) + 1), slice(max(0, round(x - r)), max(0, round(x + r)) + 1)
                if s.way and k == s.BACK[s.way] or not m[z].size or x < 0 or y < 0: continue
                a, b = float(was[z].mean()), float(m[z].mean())
                if b > .86 and b - a > .12 and (best is None or b - a > best[0]): best = b - a, k, (u + i, v + j)
            if best: s.trail.append(best[2]); s.way = best[1]; s.beat = .8 * s.beat + .2 * min(n - s.stepped, 1.0); s.stepped = n; return True
        from pc_mind import parts
        _, l, t, r, b, k = parts(d, 1); x, y, w = (l + r - 2) / 2, (t + b - 2) / 2, np.maximum(r - l, b - t) - 1; ok = (k > 8) & (w < .2 * min(m.shape))
        if s.cell: ok &= (w > .4 * s.cell) & (w < 1.5 * s.cell)
        if not ok.any(): return False
        if not s.cell:
            if not s.measure([(float(a), float(b), float(c)) for a, b, c in zip(x[ok], y[ok], w[ok])], n): return False
            x, y = s.marks[-1][2:]; r = max(2, .3 * s.cell); z = q[max(0, int(y - r)):int(y + r) + 1, max(0, int(x - r)):int(x + r) + 1].reshape(-1, 3); z = z[off(z, s.g) > 45]
            if len(z): s.c = np.median(z, 0); s.past = off(q, s.c) < 60
            return True
        c = [((a - s.org[0]) / s.cell, (b - s.org[1]) / s.cell, a, b) for a, b in zip(x[ok], y[ok])]
        if s.trail: u, v = s.trail[-1]; a = min(c, key=lambda q: abs(q[0] - u) + abs(q[1] - v)); far = abs(a[0] - u) + abs(a[1] - v)
        else: a, far = c[0], 99
        U, V = round(a[0]), round(a[1])
        if max(abs(a[0] - U), abs(a[1] - V)) > .4 or s.trail and (U, V) == s.trail[-1]: return False
        if far > 3.4 and n - s.stepped < 3 * s.beat: return False  # something else changes there, and it goes on here
        if far > 3.4 or far > 1.4 and U != u and V != v: s.trail = [(U, V)]; s.way = None; s.stepped = n; return False  # somewhere else: a new round, or through the edge to the other side
        i, j = (U > u) - (U < u), (V > v) - (V < v); steps = max(abs(U - u), abs(V - v))
        for e in range(1, steps + 1): s.trail.append((u + e * i, v + e * j))
        del s.trail[:-3000]
        if len(s.trail) == 9 and all(max(q) - min(q) < 3 for q in zip(*s.trail)): s.c = None; s.cell = 0.0; s.tried = n; s.fresh(); return False  # something that turns round on the spot, a flower in a title
        s.way = next(k for k, q in s.WAYS.items() if q == (i, j)); s.beat = .8 * s.beat + .2 * min((n - s.stepped) / steps, 1.0); s.stepped = n; s.marks.append((U, V, a[2], a[3])); del s.marks[:-150]; s.fit(); return True
    def measure(s, c, n):
        """Three steps in a line, one as far as the other and one as long as the other: that is a cell. What else changes in between, something to eat that turns round, does not keep to that."""
        s.marks = [m for m in s.marks if n - m[0] < 2][-60:] + [(n, sorted(c, key=lambda q: -q[2])[:6])]; H = min(s.dim)
        for e in s.marks[-1][1]:
            for i in range(len(s.marks) - 2, 0, -1):
                t1, B = s.marks[i]
                for b in B:
                    f = e[0] - b[0], e[1] - b[1]; g = abs(f[0]) + abs(f[1])
                    if not max(5, H / 70) < g < H / 7 or min(abs(f[0]), abs(f[1])) > .12 * g or not all(.45 * g < z[2] < 1.3 * g for z in (b, e)): continue
                    for t0, A in s.marks[:i]:
                        if abs((n - t1) - (t1 - t0)) > .35 * (n - t1) + .03: continue
                        for a in A:
                            if abs(b[0] - a[0] - f[0]) + abs(b[1] - a[1] - f[1]) > .15 * g or not .45 * g < a[2] < 1.3 * g: continue
                            i_, j_ = round(f[0] / g), round(f[1] / g); s.cell = (abs(e[0] - a[0]) + abs(e[1] - a[1])) / 2; s.org = a[:2]; s.trail = [(0, 0), (i_, j_), (2 * i_, 2 * j_)]; s.marks = [(k * i_, k * j_, *q[:2]) for k, q in enumerate((a, b, e))]; s.way = next(k for k, q in s.WAYS.items() if q == (i_, j_)); s.beat = max(.02, (n - t0) / 2); s.stepped = n; s.fit(); s.say(f'cells of {s.cell:.0f} points, {1 / s.beat:.0f} steps a second'); return True
        return False
    def fit(s):  # the longer the way, the surer the size of a cell and where they begin
        z = np.array(s.marks, float); u, v, x, y = (z - z.mean(0)).T; e = float((u * u + v * v).sum())
        if e: s.cell = float((u * x + v * y).sum()) / e; m = z.mean(0); s.org = m[2] - s.cell * m[0], m[3] - s.cell * m[1]
    def cells(s, p):
        """The field in cells: which are not empty, how each one looks, between which there is a line, and where the counting begins."""
        q = np.asarray(p)[..., :3]; H, W = q.shape[:2]; g = s.cell; ox, oy = s.org; u0, v0 = math.ceil(.4 - ox / g), math.ceil(.4 - oy / g); X, Y = ox + g * np.arange(u0, math.floor((W - 1 - ox) / g - .4) + 1), oy + g * np.arange(v0, math.floor((H - 1 - oy) / g - .4) + 1); o = np.linspace(-.3, .3, 5) * g
        ix, iy = ((A[:, None] + o[None]).round().astype(int).clip(0, n - 1) for A, n in ((X, W), (Y, H))); z = q[iy[:, None, :, None], ix[None, :, None, :]]; m = off(z, s.g) > 38; k = m.sum((2, 3)); full = k > 5; look = ((z * m[..., None]).sum((2, 3)) // np.maximum(k, 1)[..., None]).astype(np.uint8)
        e = np.linspace(.3, .7, max(5, int(.4 * g) + 2)) * g; jx, jy = ((A[:, None] + e[None]).round().astype(int).clip(0, n - 1) for A, n in ((X, W), (Y, H))); cx, cy = X.round().astype(int).clip(0, W - 1), Y.round().astype(int).clip(0, H - 1)
        a, b = (off(q[cy[:, None, None], jx[None]], s.g) > 38).any(2), (off(q[jy[:, None, :], cx[None, :, None]], s.g) > 38).any(2); a[:, :-1] &= ~full[:, :-1] & ~full[:, 1:]; b[:-1] &= ~full[:-1] & ~full[1:]; a[:, -1] = b[-1] = False
        if a.mean() > .25: a[:] = False  # lines everywhere: it is only drawn that way
        if b.mean() > .25: b[:] = False
        return full, look, a, b, u0, v0
    def go(s, p):
        from pc_mind import parts
        full, look, wx, wy, u0, v0 = s.cells(p); H, W = full.shape; tr = [(u - u0, v - v0) for u, v in s.trail]; head = tr[-1]; inside = lambda c: 0 <= c[0] < W and 0 <= c[1] < H
        if not inside(head): return
        if s.trail[-1] in s.meals: s.eaten += 1; s.told(s.meals.pop(s.trail[-1]), 1)
        if len(tr) > 1 and inside(tr[-2]) and full[tr[-2][::-1]]: s.tone = look[tr[-2][::-1]]  # how it looks behind its head
        like = (off(look, s.c) < 60) | (off(look, s.tone) < 45 if s.tone is not None else False); mine = {head}; todo = [head]; lay = {(u - u0, v - v0) for u, v in s.meals} - set(tr[-s.size - 1:])
        while todo:  # what hangs together with the head and looks like it is me. The same look somewhere else is something to eat
            x, y = todo.pop()
            for i, j in s.WAYS.values():
                c = x + i, y + j
                if inside(c) and c not in mine and full[c[::-1]] and like[c[::-1]] and c not in lay: mine.add(c); todo.append(c)  # what lay there by itself a step ago is still something to eat, also when it looks like me and I am beside it
        was, s.size = s.size, len(mine); free = {c: len(mine) for c in mine}  # in how many steps a cell of my own is empty again
        for i, c in enumerate(tr[:-len(mine) - 1:-1]):
            if c in mine: free[c] = len(mine) - i
        rest = full.copy()
        for c in mine: rest[c[::-1]] = False
        food = []; wall = rest.copy(); todo = rest.copy()
        while todo.any():  # what looks alike and hangs together is one thing. A small one is something to eat, also when it lies at a wall
            y, x = np.unravel_index(int(todo.argmax()), todo.shape); same = todo & (off(look, look[y, x]) < 30); todo &= ~same; L, l, t, r, b, k = parts(same, 0)
            for i in np.nonzero((k <= 4) & (r - l <= 2) & (b - t <= 2))[0]:
                c = [(int(x), int(y)) for y, x in np.argwhere(L[t[i]:b[i], l[i]:r[i]] == i) + (t[i], l[i])]
                if any((x + u0, y + v0) in s.idle for x, y in c) or s.bad(look[c[0][::-1]]): continue
                food += c
                for x, y in c: wall[y, x] = False
        s.meals = {(x + u0, y + v0): look[y, x].copy() for x, y in food}
        def ways(c, at, free):  # where one gets from here at that time
            x, y = c
            for k, (i, j) in s.WAYS.items():
                d = x + i, y + j
                if inside(d) and not wall[d[::-1]] and free.get(d, 0) < at and not (wx[y, min(x, d[0])] if i else wy[min(y, d[1]), x]): yield k, d
        def path(f):  # the shortest way there, looked for in its direction first: over an open field that is hardly more than the way itself
            far = lambda c: abs(c[0] - f[0]) + abs(c[1] - f[1]); todo = [(far(head), 0, head)]; came = {head: None}; n = {head: 0}
            while todo:
                _, m, c = heapq.heappop(todo); m = -m
                if c == f:
                    way = []
                    while c != head: way.append(c); c = came[c]
                    return way[::-1]
                if m > n[c]: continue
                for k, e in ways(c, m + 1, free):
                    if c == head and k == back or e in n and n[e] <= m + 1: continue
                    n[e] = m + 1; came[e] = c; heapq.heappush(todo, (m + 1 + far(e), -m - 1, e))
            return None
        def safe(c, free):  # is there room enough until a way opens? More than I am long is always enough
            room = {c}; todo = [c]; opens = 9999
            while todo and len(room) <= len(free) + 8:
                x, y = todo.pop()
                for i, j in s.WAYS.values():
                    d = x + i, y + j
                    if not inside(d) or wall[d[::-1]] or d in room or (wx[y, min(x, d[0])] if i else wy[min(y, d[1]), x]): continue
                    if d in free: opens = min(opens, free[d]) if d != c else opens
                    else: room.add(d); todo.append(d)
            return (1 if len(room) > len(free) + 8 else len(room) - opens), len(room)
        def later(way, more):  # my own cells when that way has been gone
            z = (tr[-len(mine):] + way)[-(len(mine) + more):]; n = len(z); return {c: i + 1 for i, c in enumerate(z)}
        back = s.BACK.get(s.way); want = goal = None  # nobody can turn round on the spot
        for f in sorted(food, key=lambda f: abs(f[0] - head[0]) + abs(f[1] - head[1]))[:4]:
            if (way := path(f)) and safe(f, later(way, 2))[0] >= 0: goal = f; want = next(k for k, q in s.WAYS.items() if q == (way[0][0] - head[0], way[0][1] - head[1])); break
        if not want:  # nothing to be had without a trap: keep close to walls and to myself, that leaves the rest in one piece
            can = [(k, d, *safe(d, later([d], 1))) for k, d in ways(head, 1, free) if k != back]; good = [q for q in can if q[2] >= 0]
            if good: want = min(good, key=lambda q: (sum(1 for _ in ways(q[1], 2, free)), q[0] != s.way))[0]
            elif can: want = max(can, key=lambda q: (q[3], q[0] == s.way))[0]
        if not want: return
        i, j = s.WAYS[want]; d = head[0] + i, head[1] + j; s.next_ = look[d[::-1]] if full[d[::-1]] and d not in mine else None; s.sent = want
        if want != s.way: s.t.hold(s.names[want]); s.t.wait(min(.03, .3 * s.beat)); s.t.hold(''); s.held = ''
