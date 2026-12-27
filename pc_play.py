"""A player for whatever is seen from the eyes of somebody who walks about: it shoots at what is an enemy, goes on by itself where nobody has been yet, and does what its agent tells it in between, one thing after the other.
Nobody can think thirty times in a second. So these are the instincts, and the agent has the ideas: where to go, what is an enemy, when to run. Everything here can be replaced while it runs.

  Player(tools)    .play() is the loop. .do("face 90", "walk 2", "press e", "to 640,380") gives orders, .enemies are colours, .health and .ammo places on the screen where a number stands
  Digits(slow)     reads a number at a fixed place in a thousandth of a second. A slow reader teaches it the signs, one by one
TOOLS brings what touches the world: look() the newest picture, smaller by .scale; piece(box) a part of it as it is; hold(keys), view (pc_live.View), mid, now(), wait(secs), read_piece(picture).
Places are in points of the window everywhere."""
import collections, math, re, time
TAU = 2 * math.pi
class Log(list):  # what happened, the last few hundred of it
    def append(s, x):
        super().append(x)
        if len(s) > 400: del s[:100]

class Digits:
    """Reads the numbers on the screen of a game, in a few thousandths of a second. It knows the digits of the fonts of this computer and those of clocks and machines; what looks like none of them a slower reader is asked about once (SLOW, gives the text of a small picture or '')."""
    FONTS = 'arialbd arial impact consolab consola courbd verdanab verdana tahomabd trebucbd segoeuib segoeui timesbd georgiab calibrib bahnschrift comicbd framd ariblk lucon micross cambriab palab seguibl DejaVuSans-Bold DejaVuSansMono LiberationSans-Bold LiberationMono-Bold Ubuntu-B FreeSansBold Helvetica Menlo'.split() + ['Arial Bold', 'Arial', 'Impact', 'Verdana Bold', 'Verdana', 'Tahoma Bold', 'Trebuchet MS Bold', 'Georgia Bold', 'Courier New Bold', 'Times New Roman Bold', 'Comic Sans MS Bold', 'Arial Black']; KNOWN = None
    def __init__(s, slow=None): s.slow, s.signs, s.asked, s.value, s.by = slow, [], -9.0, None, None
    @staticmethod
    def cut(p, low=.38, tall=48, by=None):  # the signs of a picture, from left to right: (x, y, width, height, their shape on 10 x 14 squares). What touches the edge does not count. BY: 'colour' or 'light' makes them out from what lies along the edge, where a number fills most of its field
        import numpy as np
        k = max(1, p.shape[0] // tall); z = np.asarray(p)[::k, ::k].astype(np.float32); z = z.reshape(*z.shape[:2], -1); c = z.max(2) - z.min(2); g = c if by == 'colour' or not by and np.percentile(c, 92) > 90 and np.median(c) < 45 else z.mean(2); a, b = np.percentile(g, (2, 98) if tall < 100 else (.1, 99.9)); back = float(np.median(np.concatenate([g[0], g[-1], g[:, 0], g[:, -1]]) if by else g))
        if b - a < 35: return []
        m = np.abs(g - back) > low * max(b - back, back - a); H, W = m.shape; left = set(zip(*(q.tolist() for q in np.nonzero(m)))); out = []
        while left:  # what hangs together
            st = [left.pop()]; pts = []
            while st:
                y, x = st.pop(); pts.append((y, x))
                for q in ((y - 1, x - 1), (y - 1, x), (y - 1, x + 1), (y, x - 1), (y, x + 1), (y + 1, x - 1), (y + 1, x), (y + 1, x + 1)):
                    if q in left: left.remove(q); st.append(q)
            y, x = np.array(pts).T; t, l, h, w = int(y.min()), int(x.min()), int(y.max() - y.min()) + 1, int(x.max() - x.min()) + 1
            if h < 6 or w < 2 or w > 1.6 * h or len(pts) < .12 * h * w or (l == 0 or l + w == W or t == 0 or t + h == H) and h > .8 * H: continue
            q = np.zeros((h + 1, w + 1)); q[y - t + 1, x - l + 1] = 1; q = q.cumsum(0).cumsum(1); Y, X = np.linspace(0, h, 15), np.linspace(0, w, 11); i, j = np.minimum(Y.astype(int), h - 1), np.minimum(X.astype(int), w - 1); u, v = (Y - i)[:, None], (X - j)[None]
            q = q[i][:, j] * (1 - u) * (1 - v) + q[i + 1][:, j] * u * (1 - v) + q[i][:, j + 1] * (1 - u) * v + q[i + 1][:, j + 1] * u * v; q = np.pad(np.diff(np.diff(q, axis=0), axis=1), 1, mode='edge'); q = q[1:-1, 1:-1] * 2 + q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:]; out.append((l * k, t * k, w * k, h * k, ((q - q.mean()) / (q.std() + 1e-6)).ravel()))
        return sorted(out, key=lambda q: q[0])
    @classmethod
    def school(cls):
        import numpy as np
        from PIL import Image, ImageDraw, ImageFont
        S = []
        def add(im, c): q = cls.cut(np.asarray(im)); q and S.append((max(q, key=lambda z: z[2] * z[3]), c if c.isdigit() else ''))
        for f in (*cls.FONTS, ''):  # the last one comes with Pillow: it is there on every computer
            try: font = ImageFont.truetype(f + '.ttf', 44) if f else ImageFont.load_default(44)
            except (OSError, TypeError): continue
            for c in '0123456789%/': im = Image.new('RGB', (90, 76)); ImageDraw.Draw(im).text((20, 8), c, font=font, fill=(255, 255, 255)); add(im, c)
        for t, (w, h) in ((6, (24, 44)), (9, (30, 44)), (12, (32, 46))):  # as on clocks: seven bars, the four open above
            bars = dict(a=(0, 0, w, t), b=(w - t, 0, w, h // 2), c=(w - t, h // 2, w, h), d=(0, h - t, w, h), e=(0, h // 2, t, h), f=(0, 0, t, h // 2), g=(0, (h - t) // 2, w, (h + t) // 2))
            for c, on in zip('0123456789', ('abcdef', 'bc', 'abged', 'abgcd', 'fgbc', 'afgcd', 'afgcde', 'abc', 'abcdefg', 'abcdfg')): im = Image.new('RGB', (90, 76)); d = ImageDraw.Draw(im); [d.rectangle([v + (20 if i % 2 == 0 else 14) for i, v in enumerate(bars[q])], fill=(255, 255, 255)) for q in on]; add(im, c)
        cls.KNOWN = np.array([q[4] for q, _ in S]) / 140, np.array([q[2] / q[3] for q, _ in S]), [d for _, d in S]
    def one(s, x):  # (the digit, '' for another sign, None when it is like nothing; how sure)
        import numpy as np
        if Digits.KNOWN is None: Digits.school()
        M, R, D = Digits.KNOWN; best = {}
        for d, v in [*zip(D, (M @ x[4] - .35 * np.abs(R - x[2] / x[3])).tolist()), *((d, float(q[4] @ x[4]) / 140 - .8 * abs(q[2] / q[3] - x[2] / x[3])) for q, d in s.signs)]: best[d] = max(best.get(d, -1), v)
        r = sorted(best.items(), key=lambda q: -q[1]); return (r[0][0], r[0][1]) if r and r[0][1] > .6 and (len(r) < 2 or r[0][1] - r[1][1] > .06 or r[0][1] > .9) else (None, r[0][1] if r else 0)
    def rows(s, q):  # signs that stand side by side and are as tall as each other: one number each
        out = []; q = [x for x in q if not any(y is not x and y[2] * y[3] > 1.5 * x[2] * x[3] and y[0] <= x[0] + x[2] / 2 <= y[0] + y[2] and y[1] <= x[1] + x[3] / 2 <= y[1] + y[3] for y in q)]  # not the dots of a sign for per cent
        for x in q:
            r = next((r for r in out if abs(r[-1][1] - x[1]) < .3 * x[3] and .75 < r[-1][3] / x[3] < 1.33 and -.3 * x[3] < x[0] - r[-1][0] - r[-1][2] < .45 * x[3]), None)
            r.append(x) if r else out.append([x])
        ends = []
        for r in out:  # digits stand at the same distance from one another: where it is wider, another number begins
            d = [b[0] + b[2] / 2 - a[0] - a[2] / 2 for a, b in zip(r, r[1:])]; mid = sorted(d)[len(d) // 2] if len(d) > 1 else 9e9; cut = [i + 1 for i, v in enumerate(d) if v > 1.17 * mid and v - mid > .1 * r[0][3]]; ends += [r[a:b] for a, b in zip([0, *cut], [*cut, len(r)])]
        return ends
    def numbers(s, p):  # every number in a picture: [(the number, x, y, width, height)]. First roughly where signs stand in a row, then each row more closely
        out = []; H, W = p.shape[:2]
        for r in s.rows(s.cut(p, tall=140)):  # finely, or what stands close together would hang together
            x, y, h = r[0][0], min(q[1] for q in r), max(q[1] + q[3] for q in r) - min(q[1] for q in r); w = r[-1][0] + r[-1][2] - x
            if len(r) > 8 or h < 9: continue
            m = int(.3 * h) + 1; z = p[max(0, y - m):y + h + m, max(0, x - m):x + w + m]; best = max(([(q, *s.one(q)) for q in t] for t in s.rows(s.cut(z)) if t[0][3] > .6 * h), key=lambda t: sum(v for _, d, v in t if d), default=[])
            while best and not best[-1][1]: best.pop()  # a sign for per cent, or what nobody knows
            if best and all(d is not None for _, d, _ in best) and len(best) < 9 and min(v for _, d, v in best) > .66: out.append((int(''.join(d for _, d, _ in best) or 0), x, y, w, h))
        return out
    def read(s, p, now=None):  # the number at a place where one stands. None when there is none to be read
        now = time.monotonic() if now is None else now; rows = []
        for by in (s.by, *(b for b in (None, 'colour', 'light') if b != s.by)):  # the way that worked the last time first
            q = s.cut(p, by=by); tall = max((x[3] for x in q), default=0); r = [[(x, *s.one(x)) for x in r] for r in s.rows([x for x in q if x[3] > .6 * tall])] if tall > .3 * p.shape[0] else []
            if any(t and all(d is not None for _, d, _ in t) and any(d for _, d, _ in t) for t in r): s.by = by; rows = r; break
            rows = rows or r
        if not rows: return None
        best = max(rows, key=lambda r: (sum(v for _, d, v in r if d), len(r))); q = [x for x, _, _ in best]; known = [d for _, d, _ in best]
        if None not in known: t = ''.join(known); s.value = int(t) if t else None; return s.value
        if s.slow and now - s.asked > .5:
            s.asked = now; t = re.sub(r'(?<=\d)[Il|]|[Il|](?=\d)', '1', re.sub(r'[Oo]', '0', s.slow(p) or '')); d = ''.join(re.findall(r'\d', t)); behind = bool(re.match(r'\d', t)) and not t[-1:].isdigit()
            if d and len(d) <= len(q):
                same, rest = (q[:len(d)], q[len(d):]) if behind else (q[len(q) - len(d):], q[:len(q) - len(d)])
                for x, c in [*zip(same, d), *((x, '') for x in rest)]: s.one(x)[0] is None and len(s.signs) < 60 and s.signs.append((x, c))
                s.value = int(d); return s.value
        return None
class Player:
    SIDE, NEAR, FAR, GO = .8, .42, .13, 1.3  # how long it dodges to one side; an enemy larger than this part of the picture is too near, smaller than that too far away; so long it walks before it stands still for a moment to look
    def __init__(s, tools, enemies=(), health=None, ammo=None, fire='mouse', use='e', skip=(), keys='w a s d', run=''):
        import pc_sight as S
        p = tools.look(); k = p.scale; h, w = p.shape[:2]; v = tools.view; s.f = abs(v.round / TAU / v.k[0]); s.right = 1 if v.k[0] > 0 else -1; e = max(2, w // 146); boxes = [((x - p.x) / k, (y - p.y) / k, b / k, t / k) for x, y, b, t in skip] + [(0, 0, w, e), (0, h - e, w, e), (0, 0, e, h), (w - e, 0, e, h)]
        s.t, s.view, s.k = tools, v, k; s.walker = S.Walker(s.f / k, (w, h), TAU / v.round, v.lag, boxes); s.stir = S.Stir(s.f / k, (w, h), boxes); s.kinds = S.Kinds((w, h)); s.enemies = [tuple(c) for c in enemies]; s.boxes = {'health': health, 'ammo': ammo}; s.fire, s.use, s.skip = fire, use, list(skip); s.real = dict(zip('wasd', keys.split())); s.run = run; s.dodge = bool(enemies)
        s.orders = collections.deque(); s.mode = 'explore'; s.tried = []; s.nothing = -99.0; s.log = Log(); s.fresh = tools.now(); s.trod = 0; s.pics = collections.deque(maxlen=90); s.numbers = {}; s.eyes = {n: Digits(tools.read_piece) for n in s.boxes}; s.foe = None; s.held = None; s.move = 0.0, set(), ''; s.walked = s.veiled = s.since = s.fired = s.hurt = s.went = s.stood = s.shot = -9.0; s.gave_up = []; s.checked = []; s.hints = collections.deque(maxlen=12); s.shown_foes = []; s.dead = False; s.note = ''; s.begun = tools.now(); s.home = v.sent[-1][1]; s.level_ = v.sent[-1][2]; s.keys = ''; s.rounds = 0; s.near = 60; s.least = 130; s.p = s.shown = p; s.at = 0.0; s.halt = -9.0; s.examples = []; s.known = 0; s.places = 0; s.bumps = 0; s.push = -9.0; s.again = 8.0; s.keep = lambda: None; s.tiny = collections.deque(maxlen=4); s.losses = collections.deque(maxlen=6); s.left = s.looked = -9.0; s.trail = collections.deque(maxlen=60); s.targets = collections.deque(maxlen=12); s.walked_ = 0.0; s.how = s.drawn = None; s.fights = True; s.zero = None; s.views = []; s.turned_ = False; s.doors = collections.deque(maxlen=60); s.tapped = s.passage = -9.0; s.taught = 0; s.said_ = []; s.save = lambda p, box: None; s.calm = -9.0; s.masked = s.kept = s.blocked = False; s.heads = []; s.start = None; s.wrong = s.proved = 0
    # ---- where it looks
    def yaw(s, x=None): return ((s.view.sent[-1][1] if x is None else x) - s.home) / s.view.round * TAU * s.right
    def heading(s): return math.degrees(s.yaw()) % 360  # 0 is where it looked when it began, 90 to the right of that
    def say(s, *a): s.log.append((round(s.t.now() - s.begun, 1), ' '.join(str(x) for x in a)))
    def face(s, degrees, level=True): go = (degrees - s.heading() + 180) % 360 - 180; s.view.swing(go / 360 * s.view.round * s.right, s.level_ - s.view.sent[-1][2] if level else 0)
    def bearing(s, x, p): return math.degrees(s.yaw(s.view.shown(p.at, p)[1]) + math.atan((x - s.t.mid[0]) / s.f)) % 360  # which point of the compass lies at X, a place in the window, on the picture P
    def place(s, g):  # where in its sketch the wall lies that is seen in the direction G
        w = s.walker; a = math.radians(g) + w.base; r = next((r * .2 for r in range(4, 90) if w.L[int((w.y + r * .2 * math.sin(a)) / w.U), int((w.x + r * .2 * math.cos(a)) / w.U)] > .3), 8.0); return w.x + r * math.cos(a), w.y + r * math.sin(a)
    def towards(s, x, y): w = s.walker; return math.degrees(math.atan2(y - w.y, x - w.x) - w.base) % 360  # in which direction that place lies now
    def hold(s, keys):
        if keys != s.keys: s.t.hold('+'.join([s.real.get(k, k) for k in keys.split('+')] + ([s.run] if s.run and set(keys.split('+')) & set('wasd') else []))); s.keys = keys
    # ---- orders
    def do(s, *orders, first=False):
        if s.dead: raise ValueError('it is dead: no order is carried out any more. Begin the game again, then player(..) once more')
        if first: s.orders.clear()
        for o in orders:
            w, *a = o.replace(',', ' ').split() if isinstance(o, str) else o; f = getattr(s, 'do_' + w, None)
            if not f: raise ValueError(f'"{w}" is no order. Orders: ' + ' '.join(sorted(n[3:] for n in dir(s) if n.startswith('do_'))))
            s.orders.append([o, f(*a)])
        return s
    def do_face(s, degrees): s.face(float(degrees)); yield from s.do_wait(s.view.delay[1])
    def do_turn(s, degrees): s.face(s.heading() + float(degrees)); yield from s.do_wait(s.view.delay[1])
    def do_left(s, degrees=90): yield from s.do_turn(-float(degrees))
    def do_right(s, degrees=90): yield from s.do_turn(degrees)
    def do_back(s, secs=1): yield from s.do_walk(secs, 's')
    def do_leave(s, since=None):  # back the way it came, to where nothing hurt, and not here again
        w = s.walker; since = since or s.t.now() - 1; s.say('it hurts here: back'); here = [z for z in s.trail if z[0] > since - .4]; back = [z for z in s.trail if z[0] <= since - .4][-6:]; s.stood = s.t.now() + 5
        if back: yield from s.go_to(*back[0][1:], 5)
        s.stood = s.t.now()
        for _, x, y in here:
            i, j = int(y / w.U), int(x / w.U)
            if math.hypot(w.x - x, w.y - y) > 1.5: w.L[i - 2:i + 3, j - 2:j + 3] = 2.0; w.hard[i - 2:i + 3, j - 2:j + 3] = True  # as good as a wall, though it can see the ground there
        w.plan_at = -9; w.path = []
    def do_wait(s, secs):
        end = s.t.now() + float(secs); s.hold('')
        while s.t.now() < end: yield
    def do_press(s, key, secs=.08):
        end = s.t.now() + float(secs); s.hold(key)
        while s.t.now() < end: yield
        yield from s.do_wait(.15)
    def do_shoot(s, secs=.5): yield from s.do_press(s.fire, secs)
    def small(s):  # the upper part of what it sees, a few points only: there the hand with the gun is not in the way
        g = max(1, s.p.shape[1] // 90); h = s.p.shape[0]; return s.p[int(.04 * h):int(.6 * h):g, ::g].astype('int16')
    def same(s, a, b): import pc_sight as S; return S.still(a, b)  # does it stand still?
    def ahead(s):  # how far off the wall is that it looks at, in heights of its eyes above the floor
        import numpy as np
        E, e = s.walker.eyes, getattr(s.walker, 'e', None)
        if e is None: return 9.0
        z = E.f / e; no = np.isnan(z); mid = (np.abs(E.a) < .35) & ~no; return float(E.near.min()) if no.mean() > .85 and E.walled > .5 else float(np.median(z[mid])) if mid.any() else 9.0  # no floor in sight at all: its nose is at it
    def do_try(s, tries=1, secs=.6):  # is that a door? The key, and a look whether anything begins to move there. It has opened when one can go through
        if tries < 2:
            s.hold('w'); yield from s.do_wait_(.16); was = s.small(); yield from s.do_wait_(.14); s.hold('')
            if not s.same(s.small(), was): return  # nothing holds it up here
        w = s.walker; s.doors.append((w.x, w.y, s.heading())); yield from s.do_wait(.12); was = s.small()
        for i in range(tries):  # once, and on against it: a second press would close it again
            s.calm = s.t.now() + 1.8; s.hold(s.use); yield from s.do_wait_(.07); s.hold('w'); end = s.t.now() + (secs if tries < 2 else 1.9); was = s.small(); then = s.t.now(); goes = 0
            while s.t.now() < end and goes < 2:
                yield
                if s.t.now() - then > .14: now = s.small(); goes = 0 if s.same(now, was) else goes + 1; was = now; then = s.t.now()
            if goes > 1:
                s.forget_ahead(); s.walker.done_with(); s.calm = -9.0; yield from s.do_walk(.45)
                if s.walked_ > .3: s.say('through a door'); s.fresh = s.t.now(); yield from s.do_wait(.25); return  # on the threshold it looks first
        s.hold('')
        if tries > 1: s.say('no door opened there')
    def do_wait_(s, secs):  # the same, but what is held stays held
        end = s.t.now() + secs
        while s.t.now() < end: yield
    def ends(s):
        """Where passages end, on its sketch: a wall ahead, one on each side, and the way it came from. Nobody builds a passage to nowhere, so that is where doors are. [(x, y, which way the wall lies, how far from here)], the nearest first."""
        import numpy as np
        w = s.walker; i0, i1, j0, j1 = w.box; F = w.L[i0:i1, j0:j1] < -.5; i, j = np.nonzero(F); i, j = i + i0, j + j0; x, y = (j + .5) * w.U, (i + .5) * w.U; near = np.hypot(x - w.x, y - w.y) < 45; i, j, x, y = i[near], j[near], x[near], y[near]; a = np.arange(16) * TAU / 16; d = np.arange(1, 13) * .3
        if not len(i): return []
        I = np.clip((y[:, None, None] + np.sin(a)[None, :, None] * d) / w.U, 0, w.N - 1).astype(int); J = np.clip((x[:, None, None] + np.cos(a)[None, :, None] * d) / w.U, 0, w.N - 1).astype(int); wall = w.L[I, J] > .3; r = np.where(wall.any(2), (wall.argmax(2) + 1) * .3, 9.0); side = lambda k: np.minimum(np.roll(r, -k, 1), np.minimum(np.roll(r, -k + 1, 1), np.roll(r, -k - 1, 1)))
        def narrow(back):  # is it still narrow so far behind that place? A corner of a room is not
            X, Y = x[:, None] - back * np.cos(a), y[:, None] - back * np.sin(a); wide = []
            for t in (TAU / 4, -TAU / 4): h = w.L[np.clip((Y[..., None] + np.sin(a + t)[None, :, None] * d) / w.U, 0, w.N - 1).astype(int), np.clip((X[..., None] + np.cos(a + t)[None, :, None] * d) / w.U, 0, w.N - 1).astype(int)] > .3; wide.append(np.where(h.any(2), (h.argmax(2) + 1) * .3, 9.0))
            return wide[0] + wide[1] < 4.0
        ok = (r > .5) & (r < 1.6) & (side(4) < 2.0) & (side(-4) < 2.0) & (side(4) + side(-4) < 3.6) & (side(8) > 3.4) & narrow(1.5) & narrow(3.0); c, k = np.nonzero(ok); out = []
        for n in np.argsort(np.hypot(x[c] - w.x, y[c] - w.y) + r[c, k]):
            e = float(x[c[n]]), float(y[c[n]]), float(a[k[n]])
            if all(math.dist(e[:2], o[:2]) > 1.8 for o in out) and all(math.dist((e[0] + math.cos(e[2]), e[1] + math.sin(e[2])), t) > 1.6 for t in s.tried): out.append((*e, float(math.hypot(e[0] - w.x, e[1] - w.y))))
        return out[:9]
    def dead_end(s):  # does it look along a passage that ends? A wall close by on both sides, and one ahead. Nobody builds a passage to nowhere: there is a door more often than not
        import numpy as np
        w = s.walker; E, e = w.eyes, getattr(w, 'e', None)
        if e is None or s.foe: return False
        z = E.f / e; ok = ~np.isnan(z); side = z * np.abs(E.tan); l, r = (ok & (E.a * k > .3) & (side < 6) for k in (-1, 1)); mid = ok & (np.abs(E.a) < .22)
        if min(l.sum(), r.sum()) < 4 or mid.sum() < 2 or max(np.percentile(side[l], 85), np.percentile(side[r], 85)) > 1.8 or min(z[l].max(), z[r].max()) < 2.2: return False
        d = float(np.median(z[mid])); a = s.yaw() + w.base; x, y = w.x + d * math.cos(a), w.y + d * math.sin(a)
        if not 1.7 < d < 6 or float(z[mid].max() - z[mid].min()) > .5 * d or any(math.dist((x, y), t) < 2.5 for t in s.tried): return False
        s.tried.append((x, y)); return True
    def do_end(s):  # the door may be ahead, or beside
        s.say('to the end of a passage'); yield from s.do_walk(2.5, near=1.7); h = s.heading(); k = s.fresh
        for a in (0, 90, -90):
            s.face(h + a); yield from s.do_wait(s.view.delay[1] + .05)
            if s.ahead() < 2.2: yield from s.do_try(1, .8)
            if s.fresh > k: return
    def do_ends(s):  # to the end of the nearest passage that it has not tried yet
        e = next(iter(s.ends()), None)
        if not e: s.nothing = s.t.now(); return
        x, y, a, _ = e; s.say('to the end of a passage'); s.tried.append((x + math.cos(a), y + math.sin(a))); yield from s.go_to(x, y, 14); s.face(math.degrees(a - s.walker.base)); yield from s.do_wait(s.view.delay[1]); yield from s.do_walk(.8); yield from s.do_try()
    def go_to(s, x, y, secs=20):  # to a place on its sketch, round the walls
        w = s.walker; end = s.t.now() + secs; best = 9e9; since = s.t.now(); w.wish = x, y; w.path = []; w.plan_at = -9
        while s.t.now() < end and (far := math.hypot(w.x - w.wish[0], w.y - w.wish[1])) > 1.0:
            if far < best - .5: best, since = far, s.t.now()
            s.explore(s.p, False); yield
            if s.t.now() - since > 4 or s.t.now() - since > 1.2 and not w.path: s.say('does not come nearer'); break
        if math.hypot(w.wish[0] - x, w.wish[1] - y) > 1.5: s.say(w.note if 'no way' in w.note else 'no way there was known: as near as it could')
        w.wish = None; w.path = []; w.plan_at = -9; s.hold('')
    def do_at(s, x, y=None):  # to a place on the picture that map() has shown last, round the walls
        if not s.drawn: raise ValueError('show(me.map()) first: "at X,Y" is a place on that picture')
        yield from s.go_to(*s.drawn[1](float(x), float(y)))
    def map(s, wide=760):
        """Its sketch of the place, seen from above, drawn while it walks: show(me.map()). White: walls, blue: floor it has seen, green: where it has been, black: unknown. The arrow is where it stands and looks, up is direction 0. Where blue ends in black there is more to be seen: do("at 420,310") walks to that point of the picture, round the walls."""
        import numpy as np
        from PIL import Image, ImageDraw
        from pc_look import letters
        w = s.walker; i0, i1, j0, j1 = (max(0, w.box[0] - 6), min(w.N, w.box[1] + 7), max(0, w.box[2] - 6), min(w.N, w.box[3] + 7)); L = w.L[i0:i1, j0:j1]; o = np.zeros((*L.shape, 3), np.uint8); o[:] = 24, 26, 32; o[L < -.3] = 62, 82, 128; o[(L < -.3) & w.been[i0:i1, j0:j1]] = 78, 128, 92; o[L > .3] = 235, 235, 235
        a = w.base + TAU / 4; c, q = math.cos(a), math.sin(a); hh, ww = L.shape; W = (abs(ww * c) + abs(hh * q)) * w.U, (abs(ww * q) + abs(hh * c)) * w.U; k = min(wide / W[0], 620 / W[1]); size = int(W[0] * k), int(W[1] * k) + 30; mx, my = W[0] * k / 2, W[1] * k / 2; x0, y0 = (j0 + ww / 2) * w.U, (i0 + hh / 2) * w.U  # the middle of the sketch is the middle of the picture; it is turned so that 0 is above
        X, Y = np.meshgrid((np.arange(size[0]) - mx) / k, (np.arange(size[1] - 30) - my) / k); u, v = ((x0 + X * c - Y * q) / w.U - j0).astype(int), ((y0 + X * q + Y * c) / w.U - i0).astype(int); ok = (u >= 0) & (u < ww) & (v >= 0) & (v < hh); im = np.zeros((*X.shape, 3), np.uint8); im[:] = 24, 26, 32; im[ok] = o[v[ok], u[ok]]
        s.drawn = lambda x, y: (((x - x0) * c + (y - y0) * q) * k + mx, ((y - y0) * c - (x - x0) * q) * k + my), lambda X, Y: (x0 + ((X - mx) * c - (Y - my) * q) / k, y0 + ((X - mx) * q + (Y - my) * c) / k)  # from the sketch to the picture, and back
        r = Image.new('RGB', size, (24, 26, 32)); r.paste(Image.fromarray(im), (0, 0)); d = ImageDraw.Draw(r); at = s.drawn[0]; px, py = at(w.x, w.y); h = s.yaw(); tip = lambda b, l: (px + l * math.sin(h + b), py - l * math.cos(h + b)); d.polygon([tip(0, 16), tip(2.5, 11), tip(-2.5, 11)], fill=(255, 190, 60)); t = letters(15)
        for z in list(s.trail)[::4]: x, y = at(z[1], z[2]); d.ellipse((x - 1, y - 1, x + 1, y + 1), fill=(150, 220, 160))
        d.text((6, size[1] - 15), s.state(), fill=(230, 230, 230), font=t, anchor='lm'); return r
    def do_whence(s):  # who shoots? Not somebody it has before its eyes: first behind it, then to both sides, then on as before
        h = s.heading()
        for a, secs in ((0, .25), (180, .15), (90, .15), (270, .15), (0, 0)): s.face(h + a); yield from s.do_wait(s.view.delay[1] + secs)
    def do_look(s):  # once round, standing still for a moment in every direction
        v = s.view; yield from s.do_wait(v.delay[1]); a = v.newest()[1]; h = s.heading()
        for _ in range(4): s.face(s.heading() + 90); yield from s.do_wait(v.delay[1] + .16)
        if not getattr(v, 'sure', True):  # once round was only estimated: by how much has it missed the place where it began?
            S, fit, _ = v.side(a, v.newest()[1]); rest = abs(s.f * v.k[0]) * math.atan(S / s.f)
            if fit > .5 and abs(rest) < .3 * v.round:
                v.round = abs(v.round + rest); v.sure = True; s.f = v.round / TAU / abs(v.k[0]); s.walker.per = TAU / v.round; s.home = v.sent[-1][1] - (h - rest / v.round * 360) / 360 * v.round * s.right; s.say('knows now how far once round is'); s.keep()
    def do_walk(s, secs, keys='w', near=0):  # straight on, so many seconds of walking: a look round or a fight in between does not count. It notices when it is held up
        s.blocked = False; left = secs = float(secs); h = s.heading(); still = 0; was = None; last = s.t.now(); then = -9.0; s.walked_ = 0.0
        while left > 0:
            if not s.dodge and left > .5 and s.t.now() - s.stood > s.GO: yield from s.glance(); last = s.t.now(); was = None
            s.face(h); s.hold(keys); yield; now = s.t.now()
            if now - last > .3: was = None  # it had to fight in between
            left -= min(.1, now - last); last = now; s.walked_ = secs - left
            if near and s.walked_ > .1 and s.ahead() < near: break
            if now - then > .13 and s.walked_ > .15:
                q = s.small(); still = still + 1 if was is not None and s.same(q, was) else 0; was = q; then = now
                if still > 1 or s.walker.nose is not None and s.walked_ > .5: s.walked_ -= .3; s.blocked = True; s.say(f'held up after {max(0, s.walked_):.1f} s'); break
        s.hold('')
    def glance(s):  # stands still so long that whatever moves by itself shows
        s.hold(''); end = s.t.now() + .3
        while s.t.now() < end: yield
        s.stood = s.t.now()
    def do_to(s, x, y=None, secs=None):  # to a point of the picture that look() has shown last: as far as the floor there, or until something is in the way
        p = s.shown; x = float(x)
        if s.how and s.how[0] == 'round': s.face(x * 360 / s.how[1]); yield from s.do_wait(s.view.delay[1]); yield from s.do_walk(float(secs or 6)); return
        if s.how: x = p.x + x / s.how[0] * p.scale; y = None if y is None else p.y + (float(y) - s.how[1]) / s.how[0] * p.scale
        g = s.bearing(x, p); down = (float(y) - s.t.mid[1]) if y is not None else 0; far = s.f / down if down > s.f * .02 else 99; s.face(g); yield from s.do_wait(s.view.delay[1]); yield from s.do_walk(float(secs) if secs else min(6.0, far / max(s.walker.v, 2)))
    def do_go(s, degrees, secs=6):  # in that direction, until something is in the way. That may be a door
        s.face(float(degrees)); yield from s.do_wait(s.view.delay[1]); yield from s.do_walk(float(secs))
        if s.blocked: yield from s.do_try()
    def do_open(s, degrees=None):  # a door: up to it, the key, and through as soon as it is open
        s.face(s.heading() if degrees is None else float(degrees)); yield from s.do_wait(s.view.delay[1]); yield from s.do_walk(6, near=1.7); yield from s.do_try(3)
    def look(s, wide=1000):
        """What it sees right now, large, with the directions above it: what stands below 45 is reached with do("go 45"). For whoever gives the orders."""
        from PIL import Image, ImageDraw
        from pc_look import letters
        p = s.t.piece(s.t.area) if hasattr(s.t, 'area') else s.p; s.shown = p; k = wide / p.shape[1]; s.how = k, 34; im = Image.fromarray(__import__('numpy').ascontiguousarray(p)).resize((wide, round(p.shape[0] * k)), Image.LANCZOS); o = Image.new('RGB', (wide, im.height + 62), (24, 26, 32)); o.paste(im, (0, 34)); d = ImageDraw.Draw(o); f = letters(17); h = math.degrees(s.yaw(s.view.shown(p.at, p)[1])); wide_ = math.degrees(math.atan(p.shape[1] / 2 * p.scale / s.f))
        for a in range(math.ceil((h - wide_) / 5) * 5, int(h + wide_) + 1, 5):
            x = round((s.t.mid[0] - p.x + s.f * math.tan(math.radians(a - h))) / p.scale * k); d.line((x, 26 if a % 10 else 20, x, 34), fill=(255, 215, 130)); a % 10 or d.text((x, 11), str(a % 360), fill=(255, 215, 130), font=f, anchor='mm')
        d.text((8, im.height + 48), s.state() + '   ' + '; '.join(f'{t} s {x}' for t, x in list(s.log)[-4:]), fill=(230, 230, 230), font=f, anchor='lm'); return o
    def enemy(s, x, y, w, h):
        """You see an enemy: the frame round it on the picture that look() has shown last, its left and upper edge, its width and height: me.enemy(612, 300, 70, 150). From then on it knows them at once, also while it walks, in the dark and far away, and shoots without waiting. Each further one makes it surer. It is kept for the next time."""
        import numpy as np
        if not s.how: raise ValueError('show(me.look()) or show(me.around()) first: the frame counts on that picture')
        if s.walker.eyes.veil is not None and s.how[0] != 'round': raise ValueError('everything is red from a hit on that picture: once more on the next one')
        if s.how[0] == 'round':  # on the picture of all directions
            _, wide, tall, f, views = s.how; a = (x + w / 2) * 360 / wide; g, p = min(views, key=lambda v: abs((v[0] - a + 180) % 360 - 180)); at = lambda X, Y: (lambda d: ((p.shape[1] - 1) / 2 + f * math.tan(d), (Y - 28 - tall / 2) / (wide / TAU) * f / math.cos(d) + p.shape[0] / 2))(max(-1.2, min(1.2, math.radians((X * 360 / wide - g + 180) % 360 - 180)))); (l, t), (r, d) = at(x, y), at(x + w, y + h); j = getattr(p, 'scale', 1); n = max(1, round(s.k / j)); p = np.asarray(p)[::n, ::n].copy(); box = l / n, t / n, (r - l) / n, (d - t) / n
        else: k, top = s.how; p = np.asarray(s.shown)[::s.k, ::s.k].copy(); e = 1 / k / s.k; box = tuple(float(v) for v in (x * e, (y - top) * e, w * e, h * e))
        if not (0 <= box[0] < p.shape[1] and 0 <= box[1] < p.shape[0] and box[2] > 3 and box[3] > 5): raise ValueError('that is no frame on the picture of look(): left, upper edge, width, height')
        s.teach(p, box); s.said_ = s.said_[-5:] + [(p, box)]; s.save(p, box); return f'knows {s.taught} of them'
    def teach(s, p, box):
        if not s.taught and s.places < 4: s.kinds.scenery(p)
        if not s.taught: s.kinds.kinds.pop('enemy', None)  # what it had made out itself may have been a lamp
        s.kinds.learn('enemy', p, box); s.taught += 1
    def first_look(s, p, now):  # it looks round once when it begins: what keeps its place meanwhile is the hand with the gun, a map, numbers. They tell nothing about the way, and are no enemy
        import pc_live as V
        h = s.heading()
        if now - s.view.sent[-1][0] > s.view.lag + .015 and all(abs((h - a + 180) % 360 - 180) > 25 for a, _ in s.heads): s.heads.append((h, p.copy())); s.kinds.scenery(p); s.places += 1
        if s.start is None and s.heads and now - s.view.sent[-1][0] > .2: s.start = s.walker.x, s.walker.y, h, p.copy()
        if len(s.heads) < 4: return
        s.masked = True; H, W = p.shape[:2]; q = [b for b in V.stays([v for _, v in s.heads]) if b[2] * b[3] > .0015 * H * W and b[2] < .8 * W]; s.heads = []
        if not q: return
        import pc_sight as S
        q = [(max(0, x - 3), max(0, y - 4), w + 6, h + 8) for x, y, w, h in q]; w = s.walker; w.mask([*w.made[4], *q]); s.stir = S.Stir(s.f / s.k, (W, H), w.made[4]); s.skip += [(x * p.scale + p.x, y * p.scale + p.y, a * p.scale, b * p.scale) for x, y, a, b in q]
    def shot_at(s, many=9):
        """What it took for an enemy, each with a frame round it, the last one last: show(me.shot_at()). When that is only a lamp or a door, tell it what they look like: me.enemies = [(red, green, blue)], or me.fights = False."""
        from PIL import Image, ImageDraw
        q = list(s.targets)[-many:]
        if not q: return None
        k = 420 / q[0][1].shape[1]; ims = []
        for t, p, (x, y, w, h) in q: im = Image.fromarray(__import__('numpy').ascontiguousarray(p)).resize((420, round(p.shape[0] * k))); d = ImageDraw.Draw(im); d.rectangle([(x - w / 2) * k - 3, (y - h / 2) * k - 3, (x + w / 2) * k + 3, (y + h / 2) * k + 3], outline=(255, 255, 0), width=2); d.text((4, 4), f'{t - s.begun:.1f} s', fill=(255, 255, 0)); ims.append(im)
        W, H = ims[0].size; o = Image.new('RGB', (min(3, len(ims)) * (W + 4), -(-len(ims) // 3) * (H + 4))); [o.paste(im, (i % 3 * (W + 4), i // 3 * (H + 4))) for i, im in enumerate(ims)]; return o
    def do_explore(s, secs=10):
        end = s.t.now() + float(secs)
        while s.t.now() < end: s.explore(s.p); yield
    def forget_ahead(s, far=5.0):  # what stood here may be open now: the sketch of what lies ahead is wiped
        w = s.walker; a = s.yaw() + w.base
        for r in (x * .3 for x in range(1, int(far / .3))):
            for b in (-.35, -.2, 0, .2, .35): i, j = int((w.y + r * math.sin(a + b)) / w.U), int((w.x + r * math.cos(a + b)) / w.U); w.L[i, j] = 0; w.mw[i, j] = 0; w.hard[i, j] = False
        w.plan_at = -9
    # ---- what it does by itself
    def see(s, p, now):  # the enemies in this picture, in points of the window: [(x, y, w, h, size)], the largest first
        import pc_live as V
        k = p.scale; z = s.view.shown(p.at, p); held = '+'.join(x for x in s.keys.split('+') if x in 'wasd') + ('+mouse' if now - s.fired < .25 else ''); out = []; near = [r for r in s.stir.see(now, p, s.yaw(z[1]), held) if r[4] > (.25 if now - s.hurt < 1.2 else .5)] if not s.enemies else []
        for c in s.enemies: near += [(x, y, w, h, 1) for x, y, w, h, n in V.blobs(p, c, s.near, least=max(4, s.least / k ** 2), step=1)]
        stir = [r[:4] for r in near]; known = set()
        if s.taught:  # whoever looks like the ones that were pointed out
            least = .4 if now - s.hurt < 1.2 else min(.88, .5 + .06 * max(0, s.wrong - s.proved))  # the more often it was wrong the surer it has to be
            those = [r for r in s.kinds.see(p, ['enemy'])[:7] if r[5] > least]
            for (_, x, y, w, h, sure), out_ in zip(those, s.kinds.apart(p, 'enemy', [r[1:5] for r in those])):
                if out_ > 2.2: near = [r for r in near if abs(r[0] - x) > .5 * (r[2] + w) or abs(r[1] - y) > .5 * (r[3] + h)] + [(x, y, w, h, 1.0)]; known.add((x, y))
        for x, y, w, h, sure in near:
            r = x * k + p.x, y * k + p.y, w * k, h * k, w * h * k * k
            if w > 1.7 * h and y > .5 * p.shape[0] or w * h < 40: continue  # what lies flat on the floor is what is left of one
            if any(a <= r[0] <= a + c_ and b <= r[1] <= b + d for a, b, c_, d in s.skip) or w > .4 * p.shape[1] or h > 1.6 * w and y - h / 2 < 3 and h > .7 * p.shape[0]: continue  # a wall close by
            if any(now < t and abs((s.towards(a, b) - s.bearing(r[0], p) + 180) % 360 - 180) < 6 for a, b, t in s.gave_up): continue
            feet = (y + h / 2) * k + p.y - s.t.mid[1]; tall = h * k / max(feet, 1); like = (1 if h > .9 * w else .4) * (1 if w > .28 * h else .15) * (1 if .8 < tall < 2.8 else .45 if .7 < tall < 4 else .1)  # whoever stands on the floor is as tall as the eye is high above it, or half as much again, however far away he is. A lamp on the wall is not, nor a bottle
            if like < .3 and (sure < 2 or tall < .7) and not s.enemies and not ((x, y) in known and (now - s.hurt < 2 or any(abs(a - x) < .5 * (c_ + w) and abs(b - y) < .5 * (d + h) for a, b, c_, d in stir))): continue
            out.append((*r, r[4] * like, (x, y) in known))
        return sorted(out, key=lambda r: -r[5])
    def fight(s, p, foes, now):
        last = s.foe and min(foes, key=lambda r: abs((s.bearing(r[0], p) - s.foe[0] + 180) % 360 - 180)); one = last if last and abs((s.bearing(last[0], p) - s.foe[0] + 180) % 360 - 180) < 15 else foes[0]  # it stays with the one it has begun with
        x, y, w, h, n, _, known = one; g = s.bearing(x, p); tall = h / p.shape[0] / p.scale; off = s.view.aim(x - s.t.mid[0], y - .12 * h - s.t.mid[1], p); on = off < max(10, w * .42) or not s.view.k[1] and abs(off) < w * .5
        if not s.foe or abs((g - s.foe[0] + 180) % 360 - 180) >= 15: s.foe = [g, now, n, 0.0, g, 0.0, [], n, -9.0, now, now, now, False]; s.say('sees something at', round(g)); s.targets.append((now, p.copy(), ((x - p.x) / p.scale, (y - p.y) / p.scale, w / p.scale, h / p.scale)))
        if abs((g - s.foe[0] + 180) % 360 - 180) > max(1.5, 45 * min(.2, now - s.foe[11])) and not s.enemies: s.foe[4], s.foe[7], s.foe[5] = g, n, 0.0  # nobody jumps: that is something else, beside it
        s.foe[3] += .03 if on else 0; s.foe[0] = g; s.foe[11] = now
        if set(s.keys.split('+')) & set('wasd'): s.foe[10] = now  # while it walks itself everything seems to go about
        if now - s.foe[10] < .2: s.foe[4], s.foe[7] = g, n
        else: s.foe[5] = max(s.foe[5], abs((g - s.foe[4] + 180) % 360 - 180))
        if s.foe[5] > 3 and s.foe[6]: s.examples = (s.examples + s.foe[6])[-6:]; s.foe[6] = []  # it goes about: so that is what they look like
        if not s.known and w > 24 and h > 40 and not s.keys.strip('mouse+') and len(s.foe[6]) < 4 and now - s.shot > .35: s.shot = now; s.foe[6].append((p.copy(), ((x - w / 2 - p.x) / p.scale, (y - h / 2 - p.y) / p.scale, w / p.scale, h / p.scale)))
        if (s.foe[3] > 3 or s.foe[3] > 1.1 and s.foe[5] < 1.6) and .8 < n / max(s.foe[2], 1) < 1.25: s.gave_up.append((*s.place(g), now + 60)); s.gave_up = s.gave_up[-20:]; s.say('no enemy after all at', round(g)); s.foe = None; return  # shot at for long, and it does not mind: a picture on the wall, a box
        alive = s.enemies or s.foe[5] > (1.0 if known else 1.5) or now - s.foe[10] > .2 and not .75 < n / max(s.foe[7], 1) < 1.33 or now - s.hurt < 2.5 or now - s.foe[8] < 1.5  # a lamp and a bottle glitter where they are; an enemy goes about, or comes nearer, or hits
        if alive and known and not s.foe[12]: s.foe[12] = True; s.proved += 1
        if alive: s.foe[8] = now if not (s.enemies or now - s.hurt < 2.5) else s.foe[8]
        elif now - s.foe[9] > (1.4 if known else 1.0):
            s.gave_up.append((*s.place(g), now + 25)); s.gave_up = s.gave_up[-20:]; s.foe = None; s.hold('')
            if known and s.wrong < 24: s.wrong += 1; s.kinds.learn('nothing', p.copy(), ((x - w / 2 - p.x) / p.scale, (y - h / 2 - p.y) / p.scale, w / p.scale, h / p.scale))  # it looks a little like one, and is none
            return
        if now - s.foe[1] > 1.6: s.foe[1], s.foe[2] = now, n
        dodge = s.dodge or now - s.hurt < 1.2; side = ('a' if int(now / s.SIDE) % 2 else 'd') if dodge else ''; fire = on and alive and (now * 5) % 1 < .75; s.fired = now if fire else s.fired
        s.hold('+'.join(k for k in (side, 's' if tall > s.NEAR else 'w' if tall < s.FAR and s.enemies else '', s.fire if fire else '') if k))
    def explore(s, p, free=True):
        now = s.t.now(); turn, keys, s.note = s.move
        if free and now - s.fresh > 9 and now - s.nothing > 15 and s.walker.known and s.note != 'on to what it has not seen': s.do('ends'); return
        if free and now - s.passage > .2 and s.walker.known and s.note != 'on to what it has not seen':
            s.passage = now
            if s.dead_end(): s.do('end'); return
        if now - s.tapped > (.7 if free else 2.0) and s.walker.known and s.ahead() < 1.8: s.tapped = now; s.walker.patient = now + 1.7  # close to a wall it taps the key for doors in passing: if it was one, there is more to be seen in a moment
        s.bumps = s.walker.stats['bumps']
        if not s.dodge and (now < s.halt or keys and now - s.stood > s.GO and now - s.went > s.GO):
            if now >= s.halt: s.halt = now + .3
            s.stood = s.halt; return s.hold('')
        level = s.level_ - s.view.sent[-1][2]
        if abs(turn) > .002 or abs(level) > 3: s.view.turn(turn / TAU * s.view.round * s.right, level)
        s.went = s.went if keys else now; s.hold('+'.join(sorted(keys) + ([s.use] if now - s.tapped < .08 else [])))
    def guard(s):  # it waits, with its eyes to where most room is, and not to the wall
        s.hold('')
        if s.turned_ or s.keys: return
        w = s.walker; far = lambda a: next((r for r in range(1, 40) if w.L[int((w.y + r * .4 * math.sin(a)) / w.U), int((w.x + r * .4 * math.cos(a)) / w.U)] >= 0), 40); s.turned_ = True; b = s.yaw() + w.base; q = {k: far(b + k * TAU / 16) for k in range(16)}; k = max(q, key=lambda k: min(q[k], q[(k + 1) % 16], q[(k - 1) % 16]) + .3 * q[k]); q[k] > q[0] + 4 and s.face(s.heading() + k * 22.5)
    def suspect(s, p, now):  # while it walks, movement tells little: but what looks like the last enemies is worth standing still for
        for _, x, y, w, h, sure in s.kinds.see(p, ['enemy'])[:2]:
            if sure > .5: g = s.bearing(x * p.scale + p.x, p); s.hints.append((now, g)); same = [t for t, a in s.hints if now - t < .5 and abs((a - g + 180) % 360 - 180) < 7]
            else: continue
            if len(same) > 1 and not any(now < t and abs((a - g + 180) % 360 - 180) < 9 for a, t in s.checked): s.halt = now + .35; s.checked.append((g, now + 4)); s.checked = s.checked[-9:]; s.say('is there somebody at', round(g)); return
    def watch(s, p):  # the numbers on the screen
        for k, box in s.boxes.items():
            if not box: continue
            v = s.eyes[k].read(s.t.piece(box), s.t.now()); was = s.numbers.get(k)
            if k == 'health' and v == 0 and was and s.t.now() - (s.zero or 9e9) > .7: s.numbers[k] = 0; s.dead = True; s.say('dead'); continue  # seen for a moment only it was misread
            s.zero = (s.zero or s.t.now()) if k == 'health' and v == 0 else None if k == 'health' and v else s.zero
            if v is None or v > 999 or v == was or k == 'health' and v == 0: continue
            s.numbers[k] = v
            if was is not None and k == 'health' and v < was:
                now = s.hurt = s.t.now(); s.say(f'hurt, health {v}'); s.losses.append((now, was - v)); q = [x for x in s.losses if now - x[0] < 3.5]; same = [x for x in q if abs(x[1] - was + v) < 2]
                if len(same) > 1 and v and s.fights and now - s.left > 4 and (odd := s.walker.strange() or (len(same) > 2 and now - s.since > 2)):  # as much each time, again and again: that is the ground. It goes back to where nothing hurt, and shuns what looks like this
                    if isinstance(odd, tuple) and s.walker.shun(*odd): s.say('ground like this hurts: it will go round it')
                    s.left = now; s.orders.clear(); s.orders.append(['leave', s.do_leave(same[0][0])])
    def round(s):  # one picture, many times in a second
        s.p = p = s.t.look(); now = s.t.now()
        if p.at == s.at: return
        s.at = p.at; s.rounds += 1
        if s.rounds % 5 == 0: s.watch(p)
        if not s.trail or now - s.trail[-1][0] > .25: s.trail.append((now, s.walker.x, s.walker.y))
        if s.rounds % 25 == 0:  # how much of the place it knows: does that still grow?
            b = s.walker.box; n = int((abs(s.walker.L[b[0]:b[1], b[2]:b[3]]) > .3).sum())
            if n > s.trod + 30 or s.foe: s.trod, s.fresh = n, now
        if s.rounds % 10 == 0: g = max(1, 4 // p.scale); s.pics.append((now, p[::g, ::g].copy(), s.keys, dict(s.numbers), s.heading()))
        if s.walker.paced > 5 and not s.kept: s.kept = True; s.keep()  # how fast it walks here is known now, also for the next time
        if s.dead: s.hold(''); return 'dead'
        if s.walker and not s.walker.known and not s.masked: s.first_look(p, now)
        foes = s.see(p, now) if s.fights and s.walker.known and s.numbers.get('ammo') != 0 else []; foes = foes if now > s.calm or now - s.hurt < .5 else [r for r in foes if r[6]]; held = set(s.keys.split('+')) & set('wasd')  # the walker sees what happens all the time, also in a fight, or it would lose its place. Twenty-five pictures a second are what it is used to
        if now - s.walked > .034 or held != s.held: s.move = s.walker.step(now, p, s.yaw(), held); s.walked, s.held = now, held; g = max(1, p.shape[1] // 40); s.tiny.append(p[::g, ::g].astype('int16'))
        else: s.move = 0.0, s.move[1], s.move[2]
        if (red := s.walker.eyes.veil) is not None and red[0] > max(32, 2 * max(red[1], red[2])) and now - s.veiled > .5 and s.numbers.get('health') is None:  # red over the whole picture, from one moment to the next. Gold is something it has picked up, and a red wall comes nearer little by little. Where the health is to be read, that tells it better
            import numpy as np
            m = [np.median((s.tiny[-1] - t).reshape(-1, 3), axis=0) for t in list(s.tiny)[:-1]]
            if any(x[0] > 6 and x[0] - max(x[1], x[2]) > 12 for x in m): s.hurt = now; s.say('hurt')
        if s.walker.eyes.veil is not None: s.veiled = now
        if foes: s.since = now; s.fight(p, foes, now); return
        if s.foe:
            if now - s.since < .3: s.hold('' if not s.dodge else s.keys.replace(s.fire, '').strip('+')); return  # it may only have gone behind something for a moment
            s.say('quiet again'); s.foe = None; s.hold(''); return
        if s.examples and now - s.since > .3 and s.known < 3: s.kinds.learn('enemy', *s.examples.pop(0)); s.known += 1; s.known == 1 and s.say('has learned what they look like'); return
        if not s.enemies and s.places < 12 and s.rounds % 25 == 0 and now - s.since > 1.5: s.kinds.scenery(p); s.places += 1; return
        if s.fights and now - s.hurt < .6 and now - s.fired > 1 and now - s.since > .8 and now - s.looked > 6 and not (s.orders and s.orders[0][0] in ('look', 'leave')): s.hurt = -9.0; s.looked = now; s.say('from where? looks behind'); s.orders.appendleft(['look', s.do_whence()])  # somebody shoots, and is not to be seen
        if not s.orders and not getattr(s.view, 'sure', True) and now - s.begun > s.again: s.again += 20; s.do('look')
        if s.orders:
            s.turned_ = False
            try: next(s.orders[0][1])
            except StopIteration:
                o = s.orders.popleft()[0]; o in ('try', 'ends', 'end', 'round', 'peek') or s.say('done:', o)
            except Exception as e: s.say(f'order failed: {type(e).__name__}: {e}'); s.orders.popleft()
            return
        if s.known and s.keys and s.rounds % 3 == 0 and not s.taught: s.suspect(p, now)
        s.explore(p) if s.mode == 'explore' else s.guard()
    def play(s, secs=3600):
        end = s.t.now() + secs
        while s.t.now() < end:
            if s.round() == 'dead' and not s.rise(): break
            s.t.wait(.003)
        s.hold(''); return 'dead' if s.dead else 'time is up'
    def rise(s):  # after a death nearly every game goes on with the key for "use", a click or return. True when it is alive again
        for key in (s.use, s.fire, 'enter', s.use, s.fire):
            s.hold(''); s.t.wait(1.2); s.hold(key); s.t.wait(.12); s.hold(''); end = s.t.now() + 1.6
            while s.t.now() < end:
                s.t.wait(.1); v = s.eyes['health'].read(s.t.piece(s.boxes['health']), s.t.now())
                if v and v < 1000:
                    s.t.wait(.4); import pc_sight as S
                    import pc_live as V
                    w = s.walker; there = list(s.trail)[-8:-3]; p = s.t.look(); s.stir.past.clear(); s.stir.tracks = []; s.dead = False; s.zero = None; s.numbers = {'health': v}; s.orders.clear(); s.foe = None; s.gave_up = []; s.losses.clear(); s.fresh = s.t.now(); again = V.turned(s.start[3], p, (s.f / p.scale / p.shape[1],)) if s.start else (0, 0)
                    if s.start and again[1] > .45 and abs(again[0]) < .12 * p.shape[1]:  # it stands where it stood at the beginning: the sketch still holds, only the doors are closed again
                        x, y, h, _ = s.start; s.home = s.view.sent[-1][1] - h / 360 * s.view.round * s.right; w.put(x, y, s.yaw()); s.trail.clear(); s.doors.clear(); s.tried = []; s.say('was dead, and stands at the beginning again: directions and map still hold')
                        if there: s.orders.append(['back to where it died', s.go_to(*there[0][1:], 40)])
                        return True
                    s.walker = n = S.Walker(*w.made); n.v, n.tau, n.paced = w.v, w.tau, w.paced; n.eyes.kinds, n.eyes.bad = w.eyes.kinds, w.eyes.bad; s.trail.clear(); s.tried = []; s.start = None; s.home = s.view.sent[-1][1]; s.say('was dead, and is alive again, somewhere else. 0 is where it looks now'); return True
        return False
    def now(s, *orders): return s.do(*orders, first=True)  # at once, instead of whatever it was about to do
    def peek(s, key='tab'):
        """What a key shows as long as it is pressed twice, such as the map of the game itself: show(me.peek("tab"))."""
        s.seen_ = None; s.orders.appendleft(['peek', s.do_peek(key)]); end = s.t.now() + 3
        while s.t.now() < end and s.seen_ is None and not s.dead: s.t.wait(.03)
        from PIL import Image
        s.how = None; return Image.fromarray(__import__('numpy').ascontiguousarray(s.seen_)) if s.seen_ is not None else None
    def do_peek(s, key):
        yield from s.do_press(key, .06); yield from s.do_wait(.2); p = s.t.piece(s.t.area) if hasattr(s.t, 'area') else s.p; s.seen_ = p.copy(); yield from s.do_press(key, .06)
    def wait(s, secs=20):
        """Waits until the orders are carried out, or until something happens that you should know of: it has lost much, it is dead. Gives back how it stands."""
        end = s.t.now() + secs; had = s.numbers.get('health')
        while s.t.now() < end and not s.dead and (s.orders or s.foe) and not (had and s.numbers.get('health', had) < .7 * had): s.t.wait(.05)
        return s.state()
    def around(s, wide=1500):
        """Everything round it in one picture, with the directions above: show(me.around()). It turns once round for that, in about a second. What lies below 120 is reached with do("go 120")."""
        import numpy as np
        from PIL import Image, ImageDraw
        from pc_look import letters
        if s.foe or s.t.now() - s.hurt < 1.5: return s.look()  # under fire it does not turn its back on anybody
        s.views = []; s.orders.appendleft(['round', s.do_round()]); end = s.t.now() + 6
        while s.t.now() < end and not s.dead and not s.foe and any(o[0] == 'round' for o in s.orders): s.t.wait(.03)
        if not s.views or s.foe: return s.look()
        H = max(1, s.views[0][1].shape[0]); a = np.arange(wide) * 360 / wide; near = np.array([[abs((h - x + 180) % 360 - 180) for x in a] for h, _ in s.views]).argmin(0); f = s.f / s.views[0][1].scale; tall = int(min(H, 2 * f * .75) * wide / TAU / f); o = np.zeros((tall, wide, 3), np.uint8)
        for i, (h, p) in enumerate(s.views):
            c = np.nonzero(near == i)[0]; d = np.radians((a[c] - h + 180) % 360 - 180); X = (p.shape[1] - 1) / 2 + f * np.tan(np.clip(d, -1.3, 1.3)); Y = (np.arange(tall) - tall / 2)[:, None] / (wide / TAU) * f / np.cos(d)[None] + p.shape[0] / 2; ok = (X >= 0) & (X < p.shape[1]) & (Y >= 0) & (Y < p.shape[0]); o[:, c] = np.asarray(p)[np.clip(Y, 0, p.shape[0] - 1).astype(int), np.clip(X, 0, p.shape[1] - 1).astype(int)[None]] * ok[..., None]
        im = Image.new('RGB', (wide, tall + 56), (24, 26, 32)); im.paste(Image.fromarray(o), (0, 28)); d = ImageDraw.Draw(im); t = letters(17)
        for g in range(0, 360, 10): x = g * wide // 360; d.line((x, 18 if g % 30 == 0 else 23, x, 28), fill=(255, 215, 130)); g % 30 or d.text((max(12, x), 9), str(g), fill=(255, 215, 130), font=t, anchor='mm')
        x = int(s.heading() * wide / 360); d.polygon([(x - 7, tall + 30), (x + 7, tall + 30), (x, tall + 22)], fill=(255, 215, 130)); d.text((8, tall + 43), s.state(), fill=(230, 230, 230), font=t, anchor='lm'); s.how = 'round', wide, tall, f, [(h, p) for h, p in s.views]; return im
    def do_round(s):  # for around(): a picture in every direction
        n = max(3, math.ceil(360 / (math.degrees(2 * math.atan(s.p.shape[1] / 2 * s.p.scale / s.f)) * .92))); h = s.heading()
        for i in range(n): s.face(h + i * 360 / n); yield from s.do_wait(s.view.delay[1] + .08); p = s.t.piece(s.t.area) if hasattr(s.t, 'area') else s.p; s.views.append((math.degrees(s.yaw(s.view.shown(p.at, p)[1])) % 360, p.copy()))
        s.face(h); yield from s.do_wait(s.view.delay[1])
    def state(s): return f'{"no bullets left, " if s.numbers.get("ammo") == 0 else ""}{"dead" if s.dead else "fights" if s.foe else "does " + str(s.orders[0][0]) if s.orders else s.mode}, heading {s.heading():.0f}' + ''.join(f', {k} {v}' for k, v in s.numbers.items()) + (f', {s.note}' if s.note and s.mode == 'explore' else '') + (f'. It has come to nothing new for {s.t.now() - s.fresh:.0f} s: look for a door or a switch, and send it there' if s.t.now() - s.fresh > 9 and not s.dead else '')

def table(groups, near):
    """To which of these groups of colours does a colour belong? One look for all of them: a bit for each group, for every colour there is (in steps of 8)."""
    import numpy as np
    v = np.arange(32) * 8 + 4; r, g, b = np.meshgrid(v, v, v, indexing='ij'); t = np.zeros((32, 32, 32), np.uint8)
    for i, cs in enumerate(groups):
        for c in cs: t |= ((abs(r - c[0]) < near) & (abs(g - c[1]) < near) & (abs(b - c[2]) < near)).astype(np.uint8) << i
    return t.ravel()
def kinds_of(p, t): import numpy as np; q = (np.asarray(p) >> 3).astype(np.intp); return t[(q[:, :, 0] << 10) | (q[:, :, 1] << 5) | q[:, :, 2]]
def learn_colours(p, groups, near=45):
    """For every colour there is, to which of these groups it belongs (a bit for each group), to one at most: to the one it is most like. A group is told by colours (red, green, blue), or by places (x, y) in the picture P: there it learns the whole thing that stands at that place, with its lights and shadows. The last group is the ground on which nothing stands, if it is told."""
    import numpy as np
    a = np.asarray(p).astype(np.int16); H, W = a.shape[:2]; k = p.scale; wall = np.zeros((H, W), bool)
    for c in groups[3] if len(groups) > 3 else (): len(c) == 3 and np.logical_or(wall, np.abs(a - np.array(c)).max(2) < near, out=wall)  # what was told to be wall is neither the ground nor a part of anything
    q = (a[::3, ::3] >> 4)[~wall[::3, ::3]]; v, n = np.unique(q if len(q) else (a[::3, ::3] >> 4).reshape(-1, 3), axis=0, return_counts=True); back = v[n.argmax()] * 16 + 8; thing = np.abs(a - back).max(2) > 40; axis = np.arange(32) * 8 + 4; w = np.zeros((len(groups), 32, 32, 32), np.float32); size = None; taken = np.zeros((H, W), bool)
    def like(g, c, near, much):  # how much a colour is like this one
        d = [np.abs(axis - x) for x in c[:3]]; z = np.maximum(np.maximum(d[0][:, None, None], d[1][None, :, None]), d[2][None, None, :]); np.maximum(w[g], much * np.clip(1.02 - z / near, 0, 1), out=w[g])
    def whole(x, y, wide):  # what stands at this place, as far as it hangs together
        x0, y0, x1, y1 = max(0, x - wide), max(0, y - wide), min(W, x + wide + 1), min(H, y + wide + 1); t = thing[y0:y1, x0:x1] & (g == 3 or ~wall[y0:y1, x0:x1]); m = np.zeros_like(t); m[max(0, y - y0 - 2):y - y0 + 3, max(0, x - x0 - 2):x - x0 + 3] = True; m &= t
        for _ in range(4 * wide):
            q = m.copy(); q[1:] |= m[:-1]; q[:-1] |= m[1:]; q[:, 1:] |= m[:, :-1]; q[:, :-1] |= m[:, 1:]; q &= t
            if (q == m).all(): break
            m = q
        return x0, y0, m
    for g, cs in enumerate(groups):
        for c in cs:
            spots = []
            if len(c) == 2: spots = [(int((c[0] - p.x) / k), int((c[1] - p.y) / k))]
            else:
                like(g, c, near, .8)
                if g != 4: import pc_live as V; spots = [(int((x - 0) / 1), int(y)) for x, y, *_ in V.blobs(a, c[:3], near, least=max(6, 30 // k ** 2), step=1) if 0 <= x < W and 0 <= y < H and thing[int(y), int(x)] and not taken[int(y), int(x)] and (g < 3 or wall[int(y), int(x)])][:1]
            for x, y in spots:
                x, y = min(W - 1, max(0, x)), min(H - 1, max(0, y)); wide = max(12, int(max(H, W) * .12)) if size is None or g == 3 else int(1.3 * size); x0, y0, m = whole(x, y, wide); q = a[y0:y0 + m.shape[0], x0:x0 + m.shape[1]][m]; ys, xs = np.nonzero(m)
                if len(q) < 4 or g < 3 and min(np.ptp(ys), np.ptp(xs)) > 1.7 * wide: like(g, tuple(np.median(a[max(0, y - 1):y + 2, max(0, x - 1):x + 2].reshape(-1, 3), axis=0)), near, .8); continue  # there is no end to it: only the colour right there
                taken[y0:y0 + m.shape[0], x0:x0 + m.shape[1]] |= m
                if g == 0 and size is None: size = max(np.ptp(ys), np.ptp(xs)) + 1
                v, n = np.unique(q >> 3, axis=0, return_counts=True); o = np.argsort(-n)[:48]; share = n / n.sum()
                for i in o:
                    if share[i] > .004: like(g, v[i] * 8 + 4, 44 if g == 3 and share[i] > .1 else 22, .45 + .55 * min(1, share[i] / .06))
    best = w.argmax(0); top = w.max(0); w2 = w.copy(); np.put_along_axis(w2, best[None], 0, 0); second = w2.max(0); r, g_, b = np.meshgrid(axis, axis, axis, indexing='ij'); ground = np.maximum(np.maximum(abs(r - back[0]), abs(g_ - back[1])), abs(b - back[2])) < 36
    t = np.where((top > .12) & (top > 1.15 * second) & (~ground | (best == 4)), 1 << best, 0).astype(np.uint8); return t.ravel(), size and size * k

def pieces(m):
    """What hangs together in a field of True and False: a number for every point, 0 where nothing is, and how many there are."""
    import numpy as np
    h, w = m.shape; z = np.zeros((h, w + 1), np.int8); z[:, :w] = m; d = np.diff(np.pad(z, ((0, 0), (1, 0))), axis=1); ys, a = np.nonzero(d == 1); _, b = np.nonzero(d == -1); up = list(range(len(ys))); first = np.searchsorted(ys, np.arange(h + 1)).tolist(); A, B = a.tolist(), b.tolist()
    for y in range(1, h):
        i, j = first[y - 1], first[y]; i1, j1 = j, first[y + 1]
        while i < i1 and j < j1:
            if A[i] <= B[j] and A[j] <= B[i]:
                u, v = i, j
                while up[u] != u: up[u] = up[up[u]]; u = up[u]
                while up[v] != v: up[v] = up[up[v]]; v = up[v]
                up[max(u, v)] = min(u, v)
            if B[i] < B[j]: i += 1
            else: j += 1
    root = np.zeros(len(up) + 1, np.intp); n = 0
    for i, u in enumerate(up):
        if u == i: n += 1; root[i + 1] = n
        else: root[i + 1] = root[u + 1]
    return root[(np.cumsum((d == 1)[:, :w].ravel()) * m.ravel())].reshape(h, w), n

def far_(a, b): import numpy as np; d = np.abs(a - b); return np.maximum(np.maximum(d[:, :, 0], d[:, :, 1]), d[:, :, 2])  # how far two pictures are from each other, point by point. Five times as fast as .max(2)
class Gatherer:
    """For whatever is seen from above, or from the side without falling: a figure that goes where the keys point. It goes for what is good, on the quickest way round the walls, and keeps away from what is bad, looking ahead to where that will be.
    ME, GOOD, BAD, WALLS: colours or places in the window, one or several. BAD things that change their colour are not bad any more, until they have it again. FREE instead of WALLS: only there it can go. Without BAD it is wary: whatever moves by itself and is not good is bad, whatever its colour."""
    KEYS = {(-1, 0): 'left', (1, 0): 'right', (0, -1): 'up', (0, 1): 'down'}
    def __init__(s, tools, me, good=(), bad=(), walls=(), free=(), keys=None, near=45, fear=None, slant=False, wary=None):
        s.t, s.fear, s.slant = tools, fear, slant; s.wary = not len(bad) if wary is None else wary; s.groups = [[]] * 5; s.size = None; s.colours(me, good, bad, walls, free, near); s.keys = {**s.KEYS, **dict(zip(s.KEYS, (keys or '').split()))}; s.log = Log(); s.begun = tools.now()
        s.at = s.ground = s.last = s.calm = s.goal = s.links = s.open = None; s.down = s.recent = ''; s.rounds = s.lost = s.caught = s.left = s.turned = 0; s.way = []; s.foes = []; s.speed = s.quick = s.went = 0.0; s.track = collections.deque(maxlen=30); s.pics = collections.deque(maxlen=60); s.moved = s.pressed = s.ate = tools.now(); s.why = ''; s.over = False; s.bumps = {}; s.fresh = s.gone = s.empty = s.refuge = s.food = s.been = None; s.pace, s.paces = (collections.deque(maxlen=n) for n in (90, 400))
    def say(s, *a): s.log.append((round(s.t.now() - s.begun, 1), ' '.join(str(x) for x in a)))
    def hold(s, k, then=''):  # K now, and THEN as soon as it can be. Many a game goes by the key that was pressed last, others by those that are down: this is right for both
        for q in ([] if s.recent == (then or k) else [then and k or '']) + ['+'.join(x for x in (k, then) if x)]:
            if q != s.down: s.t.hold(q); s.down = q; s.pressed = s.t.now()
        s.recent = then or k
    def colours(s, me=None, good=None, bad=None, walls=None, free=None, near=45):  # also while it plays: what is None stays as it was
        many = lambda c: [tuple(c)] if len(c) and not hasattr(c[0], '__len__') else [tuple(x) for x in c]; s.groups = [many(c) if c is not None else old for c, old in zip((me, good, bad, walls, free), s.groups)]; p = s.t.look(); s.table, size = learn_colours(p, s.groups, near); s.walled = bool(s.groups[3]) or not s.groups[4]; s.size = s.size or ((size, size) if size else None); s.anew = True  # the player itself lets go of what it has seen so far: it may be in the middle of a round
    def state(s):
        n = sum(f['bad'] for f in s.foes); return ('nothing good is left. ' if s.over else f'{s.left} good left, ') + (f'goes {s.down or "nowhere"}' + (f' for the one at {s.goal[0]:.0f},{s.goal[1]:.0f}' if s.goal else ', keeps away' if n and s.down else '')) + (f', {n} bad in sight' if n else '') + (f', caught {s.caught} times' if s.caught else '') + (f'. It stands: {s.why}' if s.why else '')
    def wait(s, secs=60):
        """Waits until something happens that you should know of: it has been caught, nothing good is left, it cannot get on. Gives back how it stands."""
        end = s.t.now() + secs; c = s.caught
        while s.t.now() < end and s.caught == c and not s.over and not s.why: s.t.wait(.05)
        return s.state()
    def all(s, p, m, least): import pc_live as V; return [(x * p.scale + p.x, y * p.scale + p.y, w * p.scale, h * p.scale) for x, y, w, h, n in V.blobs(m, step=1, least=least)]
    def whole(s, p, kind):  # what hangs together is one thing: a few of its points that look like something else belong to it as well
        import numpy as np
        q = np.asarray(p).astype(np.int16); wall = (kind & 8) > 0
        if s.empty is None or s.rounds % 300 == 0: z = (q[::3, ::3] >> 4)[~wall[::3, ::3]]; v, n = np.unique(z if len(z) else (q[::3, ::3] >> 4).reshape(-1, 3), axis=0, return_counts=True); s.empty = (v[n.argmax()] * 16 + 8).astype(np.int16)  # the ground: the most frequent colour that is no wall
        thing = (far_(q, s.empty) > 40) & ~wall; lab, n = pieces(thing); z = lab.ravel(); size = np.bincount(z, minlength=n + 1); c = np.stack([np.bincount(z, ((kind >> b) & 1).ravel(), n + 1) for b in range(4)]); sure = c.sum(0); best = c.argmax(0); to = np.where((c.max(0) > .6 * sure) & (sure > .4 * size) & (size > 3), 1 << best, 0).astype(np.uint8)
        if s.calm is not None and s.calm.shape == lab.shape and s.size: big = 1.3 * s.size[0] * s.size[1] / p.scale ** 2; rest = np.bincount(z, (s.calm > 30).ravel(), n + 1); to[(c[1] > .3 * sure) & (c[0] == 0) & (size < big) & (rest > .8 * size) & (sure > .3 * size)] = 2  # a small thing that lies still and looks good for a good part is good
        to[0] = 0; k = to[lab]; return np.where(k > 0, k, kind)
    def movers(s, p, kind):  # what is not part of the ground: the ground is whatever has looked the same for a second
        import numpy as np
        q = np.asarray(p).astype(np.int16)
        if s.ground is None or s.ground.shape != q.shape: s.ground, s.last, s.calm = q.copy(), q, np.full(q.shape[:2], 31, np.uint8); return np.zeros(q.shape[:2], bool)
        same = far_(q, s.last) < 14; s.calm = np.where(same, np.minimum(s.calm, 200) + 1, 0).astype(np.uint8); s.last = q; new = s.calm == 31 if s.rounds % 30 else s.calm > 30; s.ground[new] = q[new]
        m = (far_(q, s.ground) > 45) & (far_(q, s.empty) > 30) & ((kind & 3) == 0); return m if m.mean() < .25 else np.zeros_like(m)
    @staticmethod
    def squares(m, g): h, w = m.shape[0] // g, m.shape[1] // g; return m[:h * g, :w * g].reshape(h, g, w, g).sum((1, 3))
    def field(s, k, scale):
        """Where the middle of the figure can be, in squares of a quarter of its size: s.links tells for every such square to which ones it leads. What is a wall for a moment only, because somebody of that colour passes by, is none."""
        import numpy as np
        g = min(s.size) / scale / 4; g = s.g if s.open is not None and .7 < g / s.g < 1.4 else max(1, round(g)); m = s.squares(((k & 8) > 0) | s.firmly if s.walled else ((k & 23) == 0) | s.firmly, g) > .4 * g * g
        s.firm = m.astype(np.float32) if s.open is None or s.firm.shape != m.shape else s.firm + .08 * (m - s.firm); m = s.firm > .5; now = s.t.now(); s.bumps = {c: t for c, t in s.bumps.items() if now < t}; h, w = m.shape
        for i, j in s.bumps: m[i, j] = True
        if s.walled: m = m.copy(); m[:, :2] = m[:, 2:3]; m[:, -2:] = m[:, -3:-2]; m[:2] = m[2:3]; m[-2:] = m[-3:-2]  # a frame round the whole does not close the ways that lead out of it
        z = np.pad(m, 1, constant_values=not s.walled); f = ~np.logical_or.reduce([z[1 + a:1 + a + h, 1 + b:1 + b + w] for a in (-1, 0, 1) for b in (-1, 0, 1)])
        if s.been is not None and s.been.shape == f.shape: f |= now - s.been < 8  # where it has just walked there is no wall, whatever it looks like
        if s.open is None or s.g != g or s.open.shape != f.shape or (s.open != f).any():
            s.open, s.g = f, g; F = f.ravel().tolist(); s.links = L = [()] * (h * w); near = np.zeros((h, w), np.float32); q = ~f
            for much in (.6, .3, .1): q = np.pad(q, 1, constant_values=not s.walled); q = q[1:-1, 1:-1] | q[:-2, 1:-1] | q[2:, 1:-1] | q[1:-1, :-2] | q[1:-1, 2:]; near += much * q  # the way goes along the middle: at the walls many a game lets nobody turn off
            s.tight = near.ravel().tolist(); side = [bool(s.walled and 0 < a.mean() < .3) for a in (f[:, 0] & f[:, -1], f[0] & f[-1])]  # openings on both sides, opposite each other: whoever goes out there comes in again here
            for u in np.nonzero(f.ravel())[0].tolist():
                i, j = divmod(u, w); L[u] = tuple(v for v in (u - 1 if j else i * w + w - 1 if side[0] else -1, u + 1 if j < w - 1 else i * w if side[0] else -1, u - w if i else (h - 1) * w + j if side[1] else -1, u + w if i < h - 1 else j if side[1] else -1) if v >= 0 and F[v])
        return g
    def follow(s, p, found, now):  # the same ones as in the picture before: where each of them is heading, and since when it stands
        size = max(s.size); old = list(s.foes); s.foes = []
        for x, y, w, h, bad in found:
            f = min(old, key=lambda f: math.dist((f['x'], f['y']), (x, y)), default=None)
            if f and math.dist((f['x'], f['y']), (x, y)) < 1.3 * size: old.remove(f)
            else: f = dict(seen=collections.deque(maxlen=20), way=(0, 0), stood=now - 9, since=now, roams=False, run=0.0, ran=0.0)
            q = f['seen']; q.append((now, x, y)); f.update(x=x, y=y, bad=bad); a = next((z for z in q if now - z[0] < .24), q[-1]); dt = now - a[0]; dx, dy = x - a[1], y - a[2]
            if dt > .07:
                v = (abs(dx) + abs(dy)) / dt
                if abs(dx) + abs(dy) > .12 * size and v < 12 * size:
                    way = (1 if dx > 0 else -1, 0) if abs(dx) > abs(dy) else (0, 1 if dy > 0 else -1)
                    if bad: s.paces.append(v)
                    go = math.dist((x, y), q[-2][1:]) if len(q) > 1 else 0
                    if way == f['way']:
                        a = f['run']; f['run'] += go
                        if f['ran'] > .7 * size and a < .7 * size <= f['run'] and bad and all(o is f or math.dist((o['x'], o['y']), (x, y)) > 2 * size for o in s.foes + old): s.turned += 1; f['ran'] = 0.0
                    else: f['ran'] = f['run'] if way == (-f['way'][0], -f['way'][1]) and bad else 0.0; f['run'] = 0.0
                    f['way'] = way; f['stood'] = now; f['roams'] = True; s.went += dt / 5
                elif dt > .15 and now - f['stood'] > .5: f['way'] = (0, 0)
            s.foes.append(f)
    def danger(s, p, now, size, W, cell):  # after how many squares somebody bad could be there, on his quickest way. Nobody turns round on the spot, unless they have been seen to do so; who stands, or has another colour just now, needs a moment
        L = s.links; back = 0 if s.turned > 2 + .15 * s.went else round(2.5 * size); FAR = 400; soon = [FAR] * len(L); cost = {}
        def spread(foes, far):
            q = [[] for _ in range(far)]
            for f, late in foes:
                c = cell(f['x'], f['y']); i, j = divmod(c, W)
                if not L[c]:
                    r = int(size * .8); near = [(abs(a) + abs(b), (i + a) * W + j + b) for a in range(-r, r + 1) for b in range(-r, r + 1) if 0 <= i + a and (i + a) * W + j + b < len(L) and 0 <= j + b < W and L[(i + a) * W + j + b]]
                    if not near: continue
                    c = min(near)[1]; i, j = divmod(c, W)
                if late < soon[c]: soon[c] = late; q[late].append(c)
                dx, dy = f['way']; r = int(1.2 * size)
                if back and (dx or dy):
                    for a in range(1, r + 1):
                        for b in range(-r, r + 1): u = (i - dy * a + (b if dx else 0)) * W + j - dx * a + (b if dy else 0); 0 <= u < len(L) and cost.setdefault(u, back)
            for d, now_ in enumerate(q):
                for u in now_:
                    if soon[u] != d: continue
                    e = d + 1
                    for v in L[u]:
                        if e < soon[v]:
                            z = e + cost[v] if v in cost and u not in cost else e
                            if z < soon[v]:
                                soon[v] = z
                                if z < far: q[z].append(v)
        late = round(2.5 * size); spread([(f, late) for f in s.foes if not f['bad']], late + round(1.5 * size)); cost.clear(); spread([(f, 0 if now - f['stood'] < 1.5 else late) for f in s.foes if f['bad']], 130)
        return soon
    def round(s):
        import heapq, numpy as np
        if s.anew: s.anew = False; s.ground = s.open = None
        p = s.t.look(); now = s.t.now(); s.rounds += 1; kind = s.whole(p, kinds_of(p, s.table)); mine = s.all(p, (kind & 1) > 0, 6)
        if s.rounds % 10 == 0: k = max(1, 4 // p.scale); s.pics.append((now, p[::k, ::k].copy(), s.down, {}, None))
        big = max(s.size) if s.size else 0; mine = [r for r in mine if max(r[2:]) > .45 * big]
        if len(mine) > 1 and s.calm is not None and s.calm.shape == kind.shape: at = lambda v, o: max(0, int((v - o) / p.scale)); mine = [r for r in mine if s.calm[at(r[1] - r[3] / 2, p.y):at(r[1] + r[3] / 2, p.y) + 1, at(r[0] - r[2] / 2, p.x):at(r[0] + r[2] / 2, p.x) + 1].min() <= 30] or mine  # the little copies of it that show how many lives are left never move
        if not mine:
            s.lost += 1
            if s.gone is None: s.gone = now
            if s.lost == 12: s.hold('')
            if s.lost == 40: s.say('the figure is not to be seen')
            return 'lost' if now - s.gone > 25 else None
        x, y, w, h = max(mine, key=lambda r: r[2] * r[3] - (2 * math.dist(r[:2], s.at) if s.at else 0)); jump = s.at and math.dist((x, y), s.at); away = s.gone is not None and now - s.gone > .6
        if s.at and big and (away or jump > 3 * big and not (min(abs(x - p.x), abs(p.x + p.shape[1] * p.scale - x), abs(y - p.y), abs(p.y + p.shape[0] * p.scale - y)) < 1.6 * big)): s.caught += 1; s.say(f'it was caught, {s.caught} times by now; {s.left} good left'); s.hold(''); s.foes = []; s.track.clear(); s.moved = now - .5; s.why = ''
        s.lost = 0; s.gone = None; s.size = (w, h) if not s.size else tuple(max(.9 * a, b) if b < 1.5 * a else a for a, b in zip(s.size, (w, h))); s.at = x, y; s.track.append((now, x, y)); z = [t for t in s.track if .1 < now - t[0] < .3]
        if z and abs(x - z[0][1]) + abs(y - z[0][2]) > .1 * big: s.pace.append((abs(x - z[0][1]) + abs(y - z[0][2])) / (now - z[0][0]))
        if s.rounds % 8 == 0: s.speed, s.quick = (sorted(q)[int(.7 * len(q))] if len(q) > 5 else 0.0 for q in (s.pace, s.paces))
        if any(abs(x - t[1]) + abs(y - t[2]) > .12 * max(s.size) for t in s.track if now - t[0] < .5): s.moved = now
        move = s.movers(p, kind); s.firmly = ((kind & 4) > 0) & (s.calm > 30); g0 = s.field(kind, p.scale); g = g0 * p.scale; H, W = s.open.shape; L = s.links; cell = lambda x, y: min(H - 1, max(0, int((y - p.y) / g))) * W + min(W - 1, max(0, int((x - p.x) / g))); here = start = cell(x, y); i, j = divmod(here, W); size = max(s.size) / g
        if not L[here]:  # a little beside the way: the next place where it could be
            a, b = np.nonzero(s.open)
            if not len(a): s.why = 'there is wall everywhere, as it sees it. Is the colour of the walls right?'; return None
            n = int(np.argmin((a - i) ** 2 + (b - j) ** 2)); start = int(a[n]) * W + int(b[n])
        ill = (kind & 4) > 0
        old = ill & (s.calm > 30); ill &= ~old  # what looks bad and has always stood there is part of the scenery: it goes round it as round a wall, see field(). Not so whoever has been seen to move
        for f in s.foes:
            if f['roams']: a, b, r = int((f['y'] - p.y) / p.scale), int((f['x'] - p.x) / p.scale), int(.8 * max(s.size) / p.scale); a0, b0 = max(0, a - r), max(0, b - r); ill[a0:a + r + 1, b0:b + r + 1] |= old[a0:a + r + 1, b0:b + r + 1]
        m = ill | move; r = .62 * max(s.size) / p.scale; a, b = (y - p.y) / p.scale, (x - p.x) / p.scale; m[max(0, int(a - r)):int(a + r) + 1, max(0, int(b - r)):int(b + r) + 1] = False  # never itself
        z = m.copy(); z[1:] |= m[:-1]; z[:, 1:] |= z[:, :-1].copy(); found = []
        for X, Y, w, h in s.all(p, z, 6):
            if min(w, h) < .4 * min(s.size) or max(w, h) > 4 * max(s.size): continue
            a, b = int((Y - p.y) / p.scale), int((X - p.x) / p.scale); r, c = max(1, int(h / p.scale / 2)), max(1, int(w / p.scale / 2)); part = float(ill[max(0, a - r):a + r + 1, max(0, b - c):b + c + 1].mean()); found.append((X, Y, w, h, s.wary or part > .08))
        s.follow(p, found, now); soon = s.danger(p, now, size, W, cell); rel = min(1.6, max(.5, (s.speed or 1) / max(s.quick, .7 * (s.speed or 1)))) if s.quick else 1.0; body, room = .8 * size * rel + .8, (s.fear / g if s.fear else 2.2 * size)
        good = (s.squares((kind & 2) > 0, g0) >= 2) & s.open
        if s.food is None or s.food.shape != good.shape: s.food = good.copy(); s.been = np.full(good.shape, -99.0, np.float32)
        for c, r in [(cell(f['x'], f['y']), round(.7 * size)) for f in s.foes] + [(here, round(.8 * size))]: a, b = divmod(c, W); z = slice(max(0, a - r), a + r + 1), slice(max(0, b - r), b + r + 1); good[z] = s.food[z]  # what somebody stands before is still there
        r = max(1, round(.22 * size)); z = slice(max(0, i - r), i + r + 1), slice(max(0, j - r), j + r + 1); good[z] = False; s.been[z] = now; s.food = good; G = set(np.nonzero((good & ((now - s.been < .4) | (now - s.been > 20))).ravel())[0].tolist())  # where it has just been there is nothing more to be had, even if something is still to be seen there
        if s.rounds % 8 == 1:
            n = len([r for r in s.all(p, (kind & 2) > 0, 2) if math.dist(r[:2], (x, y)) > .5 * max(s.size) and all(math.dist(r[:2], (f['x'], f['y'])) > .6 * max(s.size) for f in s.foes) and L[cell(*r[:2])]])
            if n < s.left: s.ate = now
            if n > s.left + 8 and s.over: s.say(f'there is more: {n} good things'); s.over = False
            s.fresh = (s.fresh or now) if not n and s.groups[1] else None; s.left = n
            if s.fresh and now - s.fresh > 1.2 and not s.over: s.over = True; s.say(f'nothing good is left; caught {s.caught} times')
        z = [t for t in s.track if now - t[0] < .13]; dx, dy = (x - z[0][1], y - z[0][2]) if z else (0, 0); back = (-1 if dx > 0 else 1) if abs(dx) > max(abs(dy), 1) else (-W if dy > 0 else W) if abs(dy) > 1 else None  # turning round costs something: else it would sway for ever between two things that are equally near
        far = {start: 0.0}; came = {}; n_ = {start: 0}; q = [(0.0, start)]; best = (-1e9, start); old = s.goal and cell(*s.goal); limit = 1e9; aims = []; done = set(); T = s.tight; round_ = 2 * max(1, round(s.speed * s.t.lag / g))  # turning back takes longer than it looks: for a moment it still goes on the old way
        s.fled = lambda u, n: s.flees(u, n, soon, rel, body, size, u - came[u] if u in came else 0, round_); hungry = min(1.0, max(0.0, (now - s.ate - 6) / 12)); body *= 1 - .25 * hungry
        while q:
            d, u = heapq.heappop(q)
            if u in done: continue
            done.add(u)
            if d > limit: break
            n = n_[u]; left = soon[u] * rel; v = min(left - n, room) + .5 * min(left - n, 60) + .3 * min(n, 60) - .02 * d + (4 if u == s.refuge else 0)  # nothing to be had: to where they are far away, and need longer than it does
            if v > best[0]: best = v, u
            if u in G:
                if not aims: limit = d + (1.5 * size if old else .5 * size) if s.fled(u, n) else limit
                aims.append(u)
                if len(aims) > 400: break
            for v in L[u]:
                m = n + 1 + (round_ if u == start and v - u == back else 0); z = soon[v] * rel - m
                if z < body and n > 0: continue  # they would be there first
                e = d + 1 + T[v] + (.2 if u in came and v - u != u - came[u] else 0) + (0 if z > room else (3 - 2 * hungry) * (room - max(z, -room)) / size)
                if u == start and v - u == back: e += 1.5 * size
                if e < far.get(v, 1e9): far[v] = e; came[v] = u; n_[v] = m; heapq.heappush(q, (e, v))
        end = None; tried = 0
        for u in sorted(aims, key=lambda u: far[u] - (1.5 * size if old is not None and abs(u // W - old // W) + abs(u % W - old % W) < 2 else 0)):  # what it was after before it goes on to be after, unless something else is clearly nearer
            tried += 1
            if s.fled(u, n_[u]): end = u; break
            if tried > 12: break
        s.refuge = best[1] if end is None else None; u = end if end is not None else best[1]; way = [u]; s.goal = (p.x + (u % W + .5) * g, p.y + (u // W + .5) * g) if end is not None else None
        while u in came: u = came[u]; way.append(u)
        way.reverse(); s.way = way; want = set(); then = ''
        turn = lambda u, v: s.keys[(1, 0)] if v - u == 1 or v - u == 1 - W else s.keys[(-1, 0)] if v - u == -1 or v - u == W - 1 else s.keys[(0, 1)] if v - u == W or v < u - W else s.keys[(0, -1)]
        if len(way) > 1:
            ahead = max(1, round(s.speed * s.t.lag / g)); k = min(ahead + 2, len(way) - 1); a, b = turn(way[0], way[1]), turn(way[k - 1], way[k]); want = {a}; then = b if b != a and {a, b} not in ({s.keys[1, 0], s.keys[-1, 0]}, {s.keys[0, 1], s.keys[0, -1]}) else ''  # a key pressed now is only felt a little later, and many a game lets it turn off in the very middle only: so just before a turn both keys are down
            if s.slant and k + 2 < len(way): a, b = way[k + 2] // W - way[k] // W, way[k + 2] % W - way[k] % W; want = {s.keys[(1 if b > 0 else -1, 0)] if b else '', s.keys[(0, 1 if a > 0 else -1)] if a else ''} - {''} or want
        if start != here and abs(start // W - i) + abs(start % W - j) < 3 and not s.slant: then = ''; a, b = start // W, start % W; want = {s.keys[(0, 1 if a > i else -1)] if a != i else s.keys[(1 if b > j else -1, 0)]}
        still = now - s.moved; s.why = ''
        if not want and still > .8 and L[start]: v = L[start][int(now * 1.5) % len(L[start])]; want = {turn(start, v)}  # some games wait for the first key
        if still > .7 and want and now - s.pressed > .7:  # it does not move although a key is held: perhaps the game waits for one to be pressed anew
            s.hold(''); s.pressed = now
            if still > 2.2 and len(way) > 1 and s.speed:  # or there is something in its way that it takes for free
                v = way[min(len(way) - 1, max(2, round(.6 * size)))]; a, b = divmod(v, W); s.bumps.update({(a + c, b + d): now + 15 for c in (-1, 0, 1) for d in (-1, 0, 1) if 0 <= a + c < H and 0 <= b + d < W and abs(a + c - i) + abs(b + d - j) > 1})
        s.hold('+'.join(sorted(want)), then)
        if still > 3: s.why = 'nothing good is in reach' if not s.goal and not s.foes else 'those who are bad leave it no way' if not s.goal else f'{s.down} is held, but it does not move. Is there something in its way, or does the game wait for another key?'
    def flees(s, u, n, soon, rel, body, size, came=0, back=0):  # having got there, can it still get away? CAME: in which direction it gets there, BACK: how long it takes to turn round
        if soon[u] * rel - n > 6 * size: return True
        K = n + round(4.5 * size); q = [(n, u)]; seen = {u}; L = s.links
        first = u
        for m, u in q:
            if m >= K: return True
            for v in L[u]:
                k = m + 1 + (back if u == first and came and v - u == -came else 0)
                if v not in seen and soon[v] * rel - k > .8 * body: seen.add(v); q.append((k, v))
        return False
    def play(s, secs=3600):
        end = s.t.now() + secs
        while s.t.now() < end:
            if s.round() == 'lost': s.hold(''); return 'the figure is gone'
            s.t.wait(.004)
        s.hold(''); return 'time is up'

def np_(p): import numpy as np; return np.asarray(p)
class Steerer:
    """Keeps something in the middle with two keys: a car on its road, a paddle under a ball, a ship under what it shoots at. OFF(p) says for every picture how far to the right (more than 0) or to the left (less than 0) it has to go, -1 to 1; None: not to be seen, then it does what it did.
    A key acts late, and what it has set in motion goes on for a moment. How late is found out on the way: it is that time by which the movement follows the keys best. So it lets go early instead of swinging to and fro.
    ALWAYS: a key that is held all the time. GAS: the key that makes it faster. It is held all the time at first; before a bend, or where no lane is free, it goes at half speed; and whenever it has lost its way it goes slower, .share is the part of its full speed, until it can keep to it: so it finds out by itself how fast it can go. Where it goes off by more than SLOW it is let go altogether. HARD: two more keys, left and right, for just such sharp bends (air brakes, drifting)."""
    def __init__(s, tools, off, keys='left right', always='', dead=.03, late=.12, soft=.25, slow=.6, hard='', gas='', brake=''):
        s.brake = brake; s.t, s.off, (s.minus, s.plus), s.always, s.dead, s.late, s.soft = tools, off, keys.split()[:2], always, dead, late, soft; s.slow, s.hard = slow, (hard.split() + ['', ''])[:2]; s.gas, s.share, s.least, s.stood, s.astray, s.lost = gas, 1.0, .3, False, None, -9.0; s.seen = collections.deque(maxlen=3); s.seen_at = s.freed = -9.0; s.tries = s.nowhere = 0; s.free_for = 1.3; s.pushed = None; s.speed = 0.0; s.timed = None; s.giving = True; s.away = ''; s.forced = collections.deque(); s.judged = tools.now(); s.past = collections.deque(maxlen=240); s.down = None; s.rounds = 0; s.pics = collections.deque(maxlen=60); s.log = Log(); s.begun = tools.now(); s.e = 0.0
    def say(s, *a): s.log.append((round(s.t.now() - s.begun, 1), ' '.join(str(x) for x in a)))
    def hold(s, k):
        if k != s.down: s.t.hold(k); s.down = k
    def state(s): return (f'gets nowhere, {s.nowhere} times by now, ' if s.t.now() - s.freed < 3 else '') + f'off {s.e:+.2f}' + (f', goes at {s.share:.0%} of its speed' if s.gas and s.share < 1 else '')
    def do(s, *orders):
        """For once you decide: do("left 2", "right .5", "let 1") steers there for so many seconds, or lets go of the gas, one after the other; any other key as well: "down 1"."""
        for o in orders: k, *t = str(o).split(); s.forced.append((k, -float(t[0]) if t else -1.0))
        return s
    scale = property(lambda s: getattr(s.t, 'scale_', None), lambda s, v: setattr(s.t, 'scale_', int(v)))  # 1, 2, 4 or 8: how many times smaller the pictures are that OFF gets
    def learn(s):  # by how much later the way it moves follows the key that is down
        import numpy as np
        q = np.array(s.past); t = np.arange(q[0, 0], q[-1, 0], .02)
        if len(t) < 90 or np.abs(np.diff(q[:, 2])).sum() < 4: return
        e = np.interp(t, q[:, 0], q[:, 1]); k = q[np.clip(np.searchsorted(q[:, 0], t, side='right') - 1, 0, len(q) - 1), 2]; v = np.gradient(np.convolve(e, np.ones(5) / 5, 'same'), .02)[3:-3]; k = k[3:-3]; best = min(range(2, 22), key=lambda n: float(np.corrcoef(k[:-n], v[n:])[0, 1]) if k[:-n].std() > 0 and v[n:].std() > 0 else 0); s.late += .3 * (best * .02 - s.late)
    def round(s):
        p = s.t.look(); now = s.t.now(); s.rounds += 1; hasattr(s.off, 'clock') and setattr(s.off, 'clock', now); e = s.off(p)
        if s.rounds % 10 == 0: k = max(1, 4 // p.scale); s.pics.append((now, p[::k, ::k].copy(), s.down or '', {'off': f'{e:+.2f}' if e is not None else 'not seen'}, None)); s.shot = len(s.pics)
        try: return s.steer(p, now, e)
        finally:
            if s.rounds % 10 == 0: s.pics[-1] = (*s.pics[-1][:2], s.down or '', *s.pics[-1][3:])  # the keys it has decided on for this picture
    def steer(s, p, now, e):
        if s.forced:  # somebody has said where to go
            key, until = s.forced[0]
            if until < 0: s.forced[0] = key, now - until; until = now - until
            if now < until: return s.hold('+'.join(x for x in ((s.plus if key == 'right' else s.minus if key == 'left' else '' if key == 'let' else key), s.always, s.gas if key != 'let' else '') if x))
            s.forced.popleft()
        if (duty := getattr(s.off, 'duty', None)) is not None and e is not None and getattr(s.off, 'ready', True):  # the road itself knows how hard to steer, and whether to give gas
            key = 0 if abs(duty) < .08 else int(math.copysign(1, duty)) if abs(duty) > .9 or (now * 11) % 1 < abs(duty) else 0; s.e = e; s.off.brakes = 1.0 if s.brake else .2; s.stood = False; s.past.append((now, e, key, getattr(s.off, 'mid', e))); s.off.key(now, key)
            return s.hold('+'.join(x for x in (s.always, s.gas if s.off.gas else s.brake, s.plus if key > 0 else s.minus if key < 0 else '') if x))
        bend = abs(getattr(s.off, 'bend', 0.0)); less = bend > .35 * s.share + .05 or getattr(s.off, 'clear', 1.0) < .35
        if s.gas:  # how fast it goes: about five seconds of gas make it as fast as it can be, and five without let it stand. So it can hold back before a bend, or where no lane is free, without coming to stand
            t = now - s.timed if s.timed is not None else 0.0; s.timed = now; s.speed = min(1.0, max(0.0, s.speed + min(t, .3) / 5 * (1 if s.gas in (s.down or '').split('+') else -1))); aim = s.share * (.55 if less else 1) + .001; s.speed = min(s.speed, .15) if getattr(s.off, 'crawls', False) else s.speed; s.giving = s.speed < (aim if s.giving else aim - .06)
        go = [s.always, s.gas if s.giving else '']
        s.waits = None if getattr(s.off, 'ready', True) else now if getattr(s, 'waits', None) is None else s.waits  # on a road without any grain it is never sure: after two seconds it goes by what the road says
        if s.gas and s.waits is not None and now - s.waits < 2:  # it stands: first of all it has to get going, and away from what it stands at. It has run into something, or that little gas was too little
            if not s.stood and getattr(s.off, 'many', 0) > 12:
                if s.share > .75: s.share *= .75
                else: s.least = min(.9, s.share + .1); s.share = min(1.0, s.least + .1)
            s.speed = 0.0; s.giving = True
            way = getattr(s.off, 'side', 0.0) or e or 0.0; s.stood = True; return s.hold('+'.join(x for x in (s.always, s.gas, (s.plus if way > 0 else s.minus) if abs(way) > .08 and getattr(s.off, 'many', 0) > 12 and (now * 1.5) % 1 < .8 else '') if x))
        mid = getattr(s.off, 'mid', e) if e is not None else None; s.astray = (s.astray or now) if mid is None or abs(mid) > .7 else None  # MID: how far it is from the middle of the road, whatever lane it wants to be in
        if s.gas and s.astray and now - s.astray > .35 and now - s.lost > 3: s.lost = now; s.share = max(s.least, s.share * .75); s.say(f'lost the way: slower, {s.share:.2f}')
        elif s.gas and now - s.lost > 6 and now - s.judged > 1: s.judged = now; s.share = min(1.0, s.share + .02)
        s.stood = False
        if s.gas and now - s.seen_at > .5:  # it presses against something, and gets nowhere: away from it, to the side where the road is, or else to one side and then to the other
            import pc_sight as S
            g = max(1, p.shape[1] // 60); q = np_(p)[::g, ::g].astype('int16'); s.seen.append(q); s.seen_at = now
            if len(s.seen) == 3 and getattr(s.off, 'crawls', True) and S.still(s.seen[0], q) and now - s.freed > s.free_for + 1.2: s.free_for = 1.3 if now - s.freed > 15 else min(8.0, 2 * s.free_for); way = getattr(s.off, 'side', 0.0); s.tries += 1; s.nowhere += 1; s.freed = now; s.away = s.plus if (way > 0 if abs(way) > .05 else s.tries % 2) else s.minus; s.say('gets nowhere: away from it')
        if s.gas and now - s.freed < s.free_for and not (now - s.freed > 1 and getattr(s.off, 'under', 0.0) > .6): return s.hold('+'.join(x for x in (s.always, s.gas, s.away) if x))
        if e is None: return s.hold('+'.join(x for x in go if x))
        s.e = e; past = [x for x in s.past if now - x[0] < .12]; v = (e - past[0][1]) / (now - past[0][0]) if past and now - past[0][0] > .03 else 0.0; before = next((x for x in s.past if now - x[0] < .3), None); out = (mid - before[3]) / (now - before[0]) if before and now - before[0] > .15 else 0.0; soon = e + max(-1.5, min(1.5, v)) * s.late * 1.3; key = 0 if abs(soon) < s.dead else 1 if soon > 0 else -1
        if key and abs(soon) < s.soft and (now * 12) % 1 > .35 + .65 * abs(soon) / s.soft: key = 0  # a little: only now and then
        s.pushed = (s.pushed or now) if s.gas and key * mid > .4 and out * key > -.1 else None; fast = s.pushed is not None and .2 < now - s.pushed < 2.5  # it steers against it and is carried further out all the same: too fast for this bend, so off the gas until it comes round
        sharp = abs(soon) > s.slow and e * soon > 0 and abs(mid) > .4; s.past.append((now, e, key, mid)); hasattr(s.off, 'key') and s.off.key(now, key); s.hold('+'.join(x for x in (s.always, '' if fast or sharp and (now * 4) % 1 > .5 else go[1], s.plus if key > 0 else s.minus if key < 0 else '', s.hard[soon > 0] if sharp else '') if x))
        if s.rounds % 60 == 0 and len(s.past) > 100: s.learn()
    def play(s, secs=3600):
        end = s.t.now() + secs
        while s.t.now() < end: s.round(); s.t.wait(.004)
        s.hold(''); return 'time is up'

class Traffic:
    """An even road, row by row, and what stands or drives on it. How wide the road is in a row tells how far away that row is, uphill and downhill as well: 1 is where half the road is as wide as half the picture."""
    def __init__(s): s.steep = None; s.steeps = collections.deque(maxlen=60); s.know = []; s.paces = collections.deque(maxlen=40); s.pace = 5.0; s.quick = 1.3; s.rows = None; s.grain = collections.deque(maxlen=60); s.lanes = []; s.belief = None; s.v = 0.0; s.way_ = 0.0; s.sure = 0.0; s.flat = None; s.flats = collections.deque(maxlen=300); s.lies = (0.0, 0.0, 0.0); s.lied = 0; s.bend = 0.0; s.plan = None
    fast = property(lambda s: max(s.v, .3) if s.sure > .4 else 5.0)  # units a second; on a road without any grain nothing tells how fast it goes
    def lie(s, road, bend):
        """Where the road lies right before the car, from both its edges at once: on even ground they are two straight lines that meet at the horizon, and how flat they run follows from how high the eye is, which never changes. So one of them is enough where a lorry hides the other, or where that lies outside the picture. ROAD: what has its colour, from the lowest row upwards. Gives (where it is on the road, in which row before the lowest one the lines meet, how well that fits)."""
        import numpy as np
        n, W = road.shape; h = W / 2; b = max(3, W // 50); d = 3 * b; q = np.cumsum(np.pad(road.astype(np.float32), ((0, 0), (d, d)), mode='edge'), 1); q = np.pad(q, ((0, 0), (1, 0))); i = np.arange(W + 1) + d; r, l = (x - o - .3 * (1 - x) * (1 - o) for x, o in (((q[:, i] - q[:, i - b]) / b, (q[:, i + d] - q[:, i]) / d), ((q[:, i + b] - q[:, i]) / b, (q[:, i] - q[:, i - d]) / d)))  # 1: here the road ends on the right, here on the left; less than 0: there is none. It goes on beyond a stripe
        for E, i, j in ((r, slice(W - b, None), slice(W - b, W)), (l, slice(0, b + 1), slice(0, b))): E[:, i] = np.where(road[:, j].mean(1) > .5, .25, -.3)[:, None]  # it may well end outside the picture, but only where it goes on up to there
        me0, top0, sure = s.lies; c0 = s.flat or 2.5; y = np.arange(0, n, 2); u = W / 320
        tops = np.arange(26, 150, 4.0) * u if sure < .4 or s.lied % 8 == 0 else np.arange(-24, 25, 3.0) * u + top0; slopes = np.arange(-.6, 6.6, .1); s.lied += 1
        for fine in (0, 1):
            w = c0 * (tops[:, None] - y); far = h / np.maximum(w, 1); use = (w > .28 * h) & (far < 3.2); many = np.maximum(use.sum(1), 8)[:, None]; more = h + bend * h * far
            def on(E, sign, slopes): i = np.round(more[:, None] + sign * slopes[None, :, None] * (tops[:, None] - y)[:, None]).astype(int); return np.where(use[:, None], E[y[None, None], np.clip(i, 0, W)], 0).sum(-1) / many
            sr, sl = (slopes, slopes) if not fine else best; R, L = on(r, 1, sr), on(l, -1, sl); c = (sr[:, None] + sl[None]) / 2; me = (sl[None] - sr[:, None]) / np.maximum(2 * c, .1)
            good = R[:, :, None] + L[:, None] - (.8 * np.abs(np.log(np.maximum(c, .1) / c0)).clip(0, 1.5) + .8 * sure * np.minimum(np.abs(me - me0), .5) + 9 * (np.abs(me) > 1.35))[None] - (.15 * sure * np.minimum(np.abs(tops - top0) / (20 * u), 1))[:, None, None]
            i = np.unravel_index(int(good.argmax()), good.shape); top = float(tops[i[0]]); a_, b_ = sr[i[1]], sl[i[2]]; best = a_ + np.arange(-.12, .121, .03), b_ + np.arange(-.12, .121, .03); tops = top + np.arange(-3, 3.1, 1) * u
        c, me, good = float(c[i[1], i[2]]), float(me[i[1], i[2]]), float((R[i[0], i[1]] + L[i[0], i[2]]) / 2)
        if good > .6: s.flats.append(c); s.flat = float(np.median(s.flats)) if len(s.flats) > 8 else s.flat
        s.lies = me, top, max(0.0, min(1.0, good)); s.c_ = c; return s.lies
    def see(s, p, kind, low, mid, body=0):
        """P: the picture. KIND: the colour of the road (middle, spread, usual distance from it). LOW: the lowest row that the car itself does not cover. MID: where the middle of the road is there, more or less. BODY: half as wide as the car is; to the left and right of it others may drive as well, further down than LOW."""
        import numpy as np
        H, W = p.shape[:2]; q = np.asarray(p)[:low + 1].astype(np.float32); m = q.mean(2) + 12; mu = kind[0]
        z = np.stack([np.log(m) * 1.6, (q[:, :, 0] - q[:, :, 1]) / m * 2.2, (q[:, :, 2] - q[:, :, 1]) / m * 2.2], 2); road = np.zeros((low + 1, W), bool); mu = np.array(mu, float)
        n = max(4, H // 16); c = z[low - n:low + 1, max(0, int(min(max(mid, .3 * W), .7 * W) - .15 * W)):int(min(max(mid, .3 * W), .7 * W) + .15 * W)].reshape(-1, 3); s.grain.append(np.percentile(np.abs(c - np.median(c, 0)), 75, axis=0)); most = np.maximum(2.8 * np.median(s.grain, 0), (.2, .1, .1))  # how much its colour changes from place to place
        s.lie((np.abs(z[max(0, low - H // 4):low + 1][::-1] - mu) < most).all(2), s.bend)
        # its two edges, from below upwards. It becomes narrower; where only one of them jumps inwards somebody stands before it
        L, R, rows = [], [], []; l, r = 0.0, float(W); vl = vr = 0.0; gone = 0; w_ = None
        for y in range(low, -1, -1):
            a, b = max(0, int(l + vl - 2)), min(W, int(np.ceil(r + vr + 2))); road[y] = (np.abs(z[y] - mu) < most).all(1); g = road[y, a:b]; n = np.count_nonzero(g); wide = r - l
            if n < max(2, .08 * wide):
                gone += 1
                if gone > max(2, .1 * wide): break
                l += vl; r += vr; L.append(l); R.append(r); rows.append(y); continue
            mu += .25 * (z[y, a:b][g].mean(0) - mu)  # far away it takes on the colour of the air
            i = np.flatnonzero(g); x0, x1 = a + i[0], a + i[-1] + 1; dl, dr = x0 - l, r - x1; much = max(3.0, .09 * wide); gone = 0
            if rows and dl > much and dr <= much: x0 = l + max(0.0, vl) if vl < much else l  # hidden on the left
            elif rows and dr > much and dl <= much: x1 = r + min(0.0, vr) if vr > -much else r
            elif dl > much and dr > much: vl = vr = 0.0  # behind a crest it is narrower all at once
            if x1 - x0 < 3: break
            if abs(x0 - l) <= much: vl += .2 * ((x0 - l) - vl)
            if abs(x1 - r) <= much: vr += .2 * ((x1 - r) - vr)
            l, r = float(x0), float(x1); L.append(l); R.append(r); rows.append(y)
        n = len(rows) - gone  # where it is not to be seen any more it has come to its end
        L, R, rows = L[:n], R[:n], rows[:n]
        if n < 8: s.rows = None; return None
        s.L, s.R = np.array(L), np.array(R)
        L, R, y = np.array(L), np.array(R), np.array(rows, float); A, B = L < 1.5, R > W - 1.5; w = (R - L) / 2; both = np.flatnonzero(~A & ~B)
        if not len(both): s.rows = None; return None
        t = both[(w[both] > .22 * W) | (np.arange(len(both)) < 10)]
        if len(t) > 5 and t[-1] - t[0] < 1.5 * len(t):
            c = -np.polyfit(np.arange(len(t)), w[t], 1)[0]
            if .3 < c < 8: s.steeps.append(c); s.steep = float(np.median(s.steeps))
        f = both[0]; c = s.steep or 1.5; i = np.arange(n); w = np.where(i < f, w[f] + c * (f - i), w); M = np.where(A & ~B, R - w, np.where(B & ~A, L + w, (L + R) / 2))
        w = np.maximum(w, 1.0); far = np.maximum.accumulate(W / 2 / w); no = A & B & (i < f); k = ~no & (far < max(6, 2 * far[f]))
        if no.any():  # its middle there follows from where it lies further up
            g = np.polyfit(far[k], ((M - W / 2) / w)[k], 2 if k.sum() > 20 and np.ptp(far[k]) > 2 else 1 if k.sum() > 5 and np.ptp(far[k]) > .3 else 0, w=np.sqrt(np.abs(np.gradient(far)[k]).clip(1e-3, 1))) if k.sum() > 1 else [(M[f] - W / 2) / w[f]]; M[no] = W / 2 + w[no] * np.polyval(g, far[no])
        s.rows, s.M, s.w, s.far = np.array(rows), M, w, far
        # who stands on it: by the foot. What is above that hides what lies behind, and tells nothing about where that is
        x = np.arange(W); full = ~road[s.rows]; w, far, left, right = s.w, s.far, W / 2 - body - 2, W / 2 + body + 2; below = np.arange(int(.96 * H), s.rows[0], -1) if body else x[:0]
        if len(below):  # beside the car, down to its wheels: who is there is hidden behind it in part
            w_ = w[0] + (s.steep or 1.5) * (below - s.rows[0]); q = np.asarray(p)[below].astype(np.float32); m = q.mean(2) + 12; z = np.stack([np.log(m) * 1.6, (q[:, :, 0] - q[:, :, 1]) / m * 2.2, (q[:, :, 2] - q[:, :, 1]) / m * 2.2], 2); g = (np.abs(z - np.array(kind[0], float)) >= most).any(2) & ~((x > left) & (x < right))
            M, w, far, full = np.concatenate([W / 2 + (M[0] - W / 2) / w[0] * w_, M]), np.concatenate([w_, w]), np.concatenate([W / 2 / w_, far]), np.concatenate([g, full])
        odd = full & (np.abs(x[None] - M[:, None]) < .93 * w[:, None]); taken = np.zeros(W, bool); out = []; wide = w
        for i in range(len(wide)):
            w = wide[i]; g = odd[i] & ~taken
            if not g.any(): continue
            e = np.flatnonzero(np.diff(np.concatenate([[0], g.view(np.int8), [0]])))
            for a, b in zip(e[::2], e[1::2]):
                if b - a < max(2.5, .11 * w): continue
                up = full[i:i + max(2, int(np.ceil(.12 * w)) + 1), a:b]  # does it go on above that? A stripe on the road does not
                if up.mean() < .7: continue
                d = int(np.ceil(.15 * w)); a0 = max(0, a - d); k = np.flatnonzero(full[i:i + max(2, int(.3 * w)), a0:b + d].mean(0) > .4); a_, b_ = (max(a0 + k[0], min(a, int(M[i] - w))), min(a0 + k[-1] + 1, max(b, int(M[i] + w)))) if len(k) else (a, b)
                if i < len(below) and b_ - a_ < .5 * w:
                    if left - 3 <= b_ < right: b_ = int(a_ + .5 * w)  # it goes on behind the car
                    elif left < a_ <= right + 3: a_ = max(0, int(b_ - .5 * w))
                out.append((float(((a_ + b_) / 2 - M[i]) / w), float((b_ - a_) / w), float(far[i]), i)); taken[max(0, a_ - 1):b_ + 1] = True
        return out
    def speed(s, p, at):
        """How fast it goes, in those same units a second: by how much the stripes, the kerbs and the grass beside the road have come nearer since the picture before, wherever they lie. A guess from two pictures may be wrong; nobody goes fast at one moment and slowly at the next, so all of them together are right."""
        import numpy as np
        if s.rows is None: return
        W = p.shape[1]; Z, step = np.arange(.9, 4, .02), .02; V = np.arange(0, 12.01, .25); n = min(len(s.rows), int(np.searchsorted(s.far, Z[-1])) + 1); q = np.asarray(p)[s.rows[:n]].astype(np.float32).mean(2); at_ = np.array([np.linspace(a, b, 4) for a, b in ((-1.5, -1.2), (-1.12, -1.03), (-.36, -.3), (.3, .36), (1.03, 1.12), (1.2, 1.5))])
        x = s.M[:n, None, None] + at_[None] * s.w[:n, None, None]; ok = ((x >= 0) & (x < W - 1)).all(2); v = q[np.arange(n)[:, None, None], np.clip(x, 0, W - 1).astype(int)].mean(2); new = np.full((len(at_), len(Z)), np.nan)
        for i in range(len(at_)):
            if ok[:, i].sum() > 12: new[i] = np.interp(Z, s.far[:n][ok[:, i]], v[ok[:, i], i], left=np.nan, right=np.nan)
        last = s.lanes[-1][1] if s.lanes else at; s.lanes = [o for o in s.lanes if 0 < at - o[1] < .13][-4:]
        if s.lanes:
            like = np.zeros(len(V)); old, t = min(s.lanes, key=lambda o: abs(at - o[1] - .07)); dt = at - t  # longer ago, and kerbs that come in regular steps would have moved on by a whole one
            for j, e in enumerate(V):
                d = e * dt / step; i = int(d); r = d - i; N = len(Z) - i - 1
                if N < 45: break
                a = old[:, i:i + N] * (1 - r) + old[:, i + 1:i + 1 + N] * r; b = new[:, :N]; ok = np.isfinite(a) & np.isfinite(b); k = ok.sum(1); g = k > 40
                if not g.any(): continue
                ok, k = ok[g], k[g][:, None]; a, b = (np.where(ok, c, 0) for c in (a[g], b[g])); a, b = (np.where(ok, c - c.sum(1, keepdims=True) / k, 0) for c in (a, b)); e = np.sqrt((a * a).sum(1) * (b * b).sum(1)); big = np.minimum(e / k[:, 0], 60); like[j] = ((a * b).sum(1) / (e + 1e-3) * big).sum() / (big.sum() + 8)
            much = np.exp(-.5 * ((V[:, None] - V[None]) / max(4 * (at - last), .05)) ** 2); b = np.ones(len(V)) / len(V) if s.belief is None else s.belief; b = (.999 * (much / much.sum(0)) @ b + .001 / len(V)) * np.exp(3 * like); s.belief = b = b / b.sum(); j = int(b.argmax()); g = slice(max(0, j - 2), j + 3); s.v = float((b[g] * V[g]).sum() / b[g].sum())
            s.sure += .03 * ((b[g].sum() > .5) - s.sure)
        s.way_ += s.fast * max(0.0, min(.2, at - last)); s.lanes.append((new, at))
    def follow(s, seen, at):
        """The same ones as in the picture before, and how fast it comes up to each: s.know = [[where, how wide, how far, how much nearer in a second (None: not known yet), when seen last, since when]]."""
        import numpy as np
        old, s.know = s.know, []
        for u, w, z, i in seen:
            q = min((q for q in old if abs(q[0] - u) < .2 + .1 * z / 3 and .67 * z < q[2] < 1.5 * z), key=lambda q: abs(q[0] - u) + abs(q[2] - (q[3] or s.pace) * (at - q[4]) - z) * .3, default=None)
            if q is None: s.know.append([u, w, z, None, at, at, z, at, 0.0]); continue
            old = [x for x in old if x is not q]; dt = at - q[4]
            if dt <= 0: s.know.append(q); continue
            v = (q[2] - z) / dt; t = at - q[5]; v = v if q[3] is None else q[3] + min(1, dt / .25) * (v - q[3]); to = q[8] + min(1, dt / .35) * (max(-1.5, min(1.5, (u - q[0]) / dt)) - q[8]) if at - q[5] > .1 else 0.0; s.know.append([q[0] + .5 * (u - q[0]), q[1] + .3 * (w - q[1]), z, v, at, q[5], q[6], at, to])
            if t > .3 and dt < .2 and v > .5: s.paces.append(v / s.fast)
        s.know += [[*q[:2], q[2] - (s.pace if q[3] is None else q[3]) * (at - q[4]), q[3], at, *q[5:]] for q in old if at - q[7] < (.6 if q[2] < 1.2 else .3) and .2 < q[2] < 2.2 and q[7] - q[5] > .1]  # hidden for a moment, or already beside it
        s.pace = max(.5, s.fast * (float(np.percentile(s.paces, 70)) if len(s.paces) > 8 else .75))
    def way(s, me, own, z0, push=None, slow=None, quick=None, ahead=0.0):
        """Where to go from here so that nobody is in the way when it gets there: (where on the road it is then, a tenth of a second each; what that costs: 10 and more is a collision or the grass; how hard it has to steer now, -1 to 1). ME: where it is now, OWN: how wide it is, both as parts of half the road; Z0: how far away its own wheels are. QUICK: how fast the keys push it to the side at each of these moments, PUSH: what else does, as a bend. SLOW: by how much less it comes up to everybody at each of them."""
        import numpy as np
        U = np.linspace(-1.2, 1.2, 61); du = U[1] - U[0]; m = len(U); n = 26; bad = np.zeros((n, m)); t = np.arange(n) * .1 + ahead; push = np.zeros(n) if push is None else push; quick = np.full(n, s.quick) if quick is None else quick; gone = np.concatenate([[0], np.cumsum(slow[:-1]) * .1]) if slow is not None else np.zeros(n)
        for u, w, z, v, *_, to in s.know:
            sure = 1 if v is not None or z < 1.2 else .5; v = s.pace if v is None else v;  # seen for the first time: that may be anything
            far = z - z0 - v * t + gone; on = (far < .5 + .12 * max(v, 0)) & (far > -.5 - .12 * max(v, 0))  # how far off it is at each moment
            if not on.any(): continue
            d = np.abs(U[None] - np.clip(u + .7 * to * np.minimum(t[on], .8), -.95, .95)[:, None]) - (w + own) / 2; bad[on] = np.maximum(bad[on], sure * np.where(d < .02, 10.0, np.maximum(0, 3 - 15 * (d - .02))))
        edge = 1 - .35 * own; keep = np.zeros((n, m)) if s.plan is None else 1.2 * np.minimum(np.abs(U[None] - np.interp(t - ahead + s.plan[1], t - ahead, s.plan[0])[:, None]), .5) * (t < .9 + ahead)[:, None]; cost = bad + (.8 * U * U + np.where(np.abs(U) > edge, 2 + 8 * (np.abs(U) - edge), 0))[None]; cost_, cost = cost, cost + keep; best = np.zeros((n, m)); go = np.zeros((n, m), int); best[-1] = cost[-1]; i = np.arange(m)
        for j in range(n - 2, -1, -1):
            a, b = (int(round((q * quick[j] + push[j]) * .1 / du)) for q in (-1, 1)); steps = np.arange(a, max(a, b) + 1); to = i[None] + steps[:, None]; q = np.where((to >= 0) & (to < m), best[j + 1][np.clip(to, 0, m - 1)], 1e3 + 1e3 * np.abs(to - m // 2) / m) + .06 * np.abs(steps - push[j] * .1 / du)[:, None] * du; k = q.argmin(0); go[j] = np.clip(i + steps[k], 0, m - 1); best[j] = cost[j] + q[k, i]
        x = x0 = int(np.abs(U - me).argmin()); out = []; worst = 0.0
        for j in range(n): out.append(float(U[x])); worst += float(cost_[j, x]) * (1 if j < 13 else .25) if j else 0.0; x = go[j, x]
        three = min(3, n - 1); return out, worst, float(np.clip(((out[three] - out[0]) / (.1 * three) - float(np.mean(push[:three]))) / quick[0], -1, 1))
class Road:
    """Where the road goes, for whoever drives on it: Steerer(tools, Road(), always='up'). Two things tell a road in any game: row by row it looks the same on its left and on its right, and what lies right in front of the wheels is part of it. Its middle is followed upwards by both, without jumps, from picture to picture, up to where nothing comes nearer any more: that is the horizon. Gives how far to the right (up to 1) or left (down to -1) it goes; .line is the middle, row by row, .sure how well it is seen (0 to 1), .far where it ends (0 above, 1 below), .bend how far it goes aside from here to there. On an even road it also sees what stands or drives there, and takes a lane that is free: .shift.
    BEGIN: at which height of the picture it begins to look at most (0 above, 1 below); where the car itself is, which stands still while the ground flies past, it finds out on the way. TOP: how high it looks at most."""
    def __init__(s, begin=.9, top=.15, wide=.84): s.begin, s.top, s.wide = begin, top, wide; s.kinds = []; s.old = s.size = s.last = None; s.line = []; s.edge = []; s.traffic = Traffic(); s.keys = collections.deque(maxlen=900); s.places = collections.deque(maxlen=900); s.curves = collections.deque(maxlen=200); s.slides = False; s.kappa = s.turns = s.fits = s.curve = s.me = 0.0; s.late = .06; s.brakes = .2; s.duty = None; s.asphalt = None; s.placed = s.fear = 0.0; s.gas = True; s.path = []; s.worst = 0.0; s.sure = s.bend = 0.0; s.pictures = 0; s.at = s.went = -9.0; s.far = top; s.goes = s.body = None; s.many = 0; s.shift = s.shift_ = s.side = s.even = s.lay = s.under = s.mid = 0.0; s.known = 0; s.half = s.deep = None; s.wides = collections.deque(maxlen=60); s.flow = 0.0; s.flows = collections.deque(maxlen=900); s.clear = 1.0; s.tops, s.widths = (collections.deque(maxlen=900) for _ in range(2))
    then = None  # a change of what it says: road.then = lambda v: v + .1
    crawls = property(lambda s: len(s.flows) > 90 and s.flow < .68 * sorted(s.flows)[len(s.flows) // 2])  # much less changes from picture to picture than usual: it has lost its speed
    ready = property(lambda s: s.many > 12 and s.at - s.went < 1.0)  # does it drive? Standing still nobody can tell what is road and what is car
    def sizes(s, h, w):  # what stays the same from picture to picture
        import numpy as np
        a, b = int(s.top * h), int(s.begin * h); s.rows = np.arange(b, a, -max(1, round((b - a) / 30))); s.up = (s.rows - a) / (b - a); n = int(s.wide * w / 2); c = np.arange(w); d = np.unique(np.round(n * np.linspace(.03, 1, 22) ** 1.3).astype(int).clip(1)); L, R = c[:, None] - d, c[:, None] + d; s.L, s.R = np.clip(L, 0, w - 1), np.clip(R, 0, w - 1); near = np.exp(-(d[None] / (n * (.25 + .75 * s.up[:, None]))) ** 2)  # the road becomes narrower towards the horizon
        s.g = (near[:, None] * ((L >= 0) & (R < w))[None]).astype(np.float32); s.G = s.g.sum(2) + 1e-6; s.g /= s.G[..., None]; s.part = np.minimum(1, s.G / (.8 * s.G.max(1, keepdims=True))); s.a, s.b, s.c, s.size = a, b, c, (h, w); s.goes = np.zeros(len(s.rows)); s.many = 0; s.first = int(np.argmin(np.abs(s.rows - .62 * h))); s.inner = np.abs(c - (w - 1) / 2) < .27 * w; s.keep = np.zeros((len(s.rows), int(s.inner.sum()) - 1))
    def horizon(s, y, at):  # what comes nearer grows from picture to picture; what is far away is only pushed aside when the view turns. So the rows in which a push does not explain what has changed belong to the ground before it
        import numpy as np
        if s.last is None or not .03 < at - s.last[1] < .5: s.last = (y, at) if s.last is None or at - s.last[1] >= .5 or at < s.last[1] else s.last; return
        t = np.abs(s.last[0] - y).sum(2)[:len(y) // 2] > .12; m = t.shape[1] // 2; s.flow += .12 * (float(t.mean()) * .04 / min(.1, at - s.last[1]) - s.flow); s.flows.append(s.flow)
        if float((t[:, :m].any(1) & t[:, m:].any(1)).mean()) < .3: s.last = y, at; return  # it stands: only somebody else drives by. When it drives itself something changes on both sides of every row
        s.went = at
        a, b = s.last[0], y; w = y.shape[1]; k = 6; best = None
        for d in range(-k, k + 1, 2): e = np.abs(a[:, k:w - k] - b[:, k + d:w - k + d]).sum(2).mean(1); best = e if best is None else np.minimum(best, e)
        rough = np.abs(np.diff(y, axis=1)).sum(2).mean(1) + .05; s.goes += (.12 if s.many > 8 else 1 / (s.many + 1)) * (best / rough - s.goes)
        s.keep += (.06 if s.many > 16 else 1 / (s.many + 1)) * ((np.abs(np.diff(b[:, s.inner], axis=1)).sum(2) > .3) - s.keep); s.many += 1; s.last = y, at
        if s.many > 12:  # the car itself stands still while the ground flies past: its outline is always at the same place. So it begins to look above that
            there = (s.keep > .9).any(1); j = i = 0
            while i < .5 * len(there) and i - j < 4: i += 1; j = i if there[i - 1] else j
            s.tops.append(j); s.first = j = int(np.percentile(s.tops, 25)); c = np.nonzero((s.keep[:j] > .9).any(0))[0] if j > 1 else []; s.widths.append(float(c[-1] - c[0] + 1) / 2 if len(c) > 1 else 0.0); s.body = float(np.median(s.widths)) or None  # half as wide as the car is
    def edges(s, ground):
        """The middle of an even road and half its width, row by row upwards, from its two edges. Where one lies outside the picture the other one tells it, for how wide the road is there follows from the rows further up, where it is narrower, or else from what was seen before; where both do, the middle follows from the rows above as well."""
        import numpy as np
        m, w = ground.shape; q = [np.nonzero(g)[0] for g in ground]; n = next((i for i in range(m) if len(q[i]) < 2 or i > 5 and (len(q[i]) < 4 or len(q[i]) < .3 * len(q[i - 3]))), m)  # there it ends
        a, b = (np.array([float(x[j]) for x in q[:n]]) + j_ for j, j_ in ((0, 0), (-1, 1))); A, B = a < 1.5, b > w - 1.5; both = np.nonzero(~A & ~B)[0]; h = (b - a) / 2; i = np.arange(n); want = np.maximum(1.0, s.half * (1 - i / s.deep)) if s.half else None
        if len(both) > 2:  # how it becomes narrower in this very picture: on a hill otherwise than on the plain
            c, d = np.polyfit(both, h[both], 1)
            if c < -.05 and .12 * w < d < 1.5 * w: want = np.maximum(1.0, d + c * i); s.wides.append((d, min(3.0 * m, -d / c))); s.half, s.deep = (float(np.median([e[j] for e in s.wides])) for j in (0, 1))
        if want is None: want = np.maximum(h, 1.0)
        for j in np.nonzero(2 * h > 2.6 * want)[0]: g = q[j]; g = max(np.split(g, np.nonzero(np.diff(g) > max(3, .5 * want[j]))[0] + 1), key=len); a[j], b[j] = g[0], g[-1] + 1; A[j], B[j], h[j] = a[j] < 1.5, b[j] > w - 1.5, (b[j] - a[j]) / 2  # something of the same colour beside it: the widest piece is the road
        wide = np.maximum(h, want); x = np.where(A & B, np.nan, np.where(A, b - wide, np.where(B, a + wide, (a + b) / 2)))
        for j in np.nonzero(~A & ~B & (h < .7 * want))[0]: near = x[j - 1] if j and np.isfinite(x[j - 1]) else x[j]; x[j] = min(a[j] + want[j], b[j] - want[j], key=lambda v: abs(v - near))  # somebody stands before one edge
        ok = np.nonzero(np.isfinite(x))[0]
        if not len(ok): return np.full(n, w / 2 if s.old is None else float(np.clip(s.old[0], 0, w))), want
        if ok[0]: c = np.polyfit(ok[:7], x[ok[:7]], 1)[0] if len(ok) > 3 else 0.0; x[:ok[0]] = x[ok[0]] + (c * (i[:ok[0]] - ok[0])).clip(-.5 * w, .5 * w)
        ok = np.nonzero(np.isfinite(x))[0]; return np.interp(i, ok, x[ok]), want
    def drive(s, p, k, at):
        """On an even road: looks far ahead, tells the others apart, and goes where nobody will be when it gets there. What it gives back is how far it has to go to the side. Where the keys push the car itself to the side, instead of turning it, it says as well how hard to steer (.duty) and whether there is time to give gas (.gas)."""
        import numpy as np
        g = max(1, round(p.shape[1] / 320)); f = np.asarray(p)[::g, ::g]; H, W = f.shape[:2]; t = s.traffic; seen = t.see(f, s.asphalt, min(H - 1, int(s.edge[0][0] / g)), s.edge[0][1] / g, (s.body or .13 * W * g / k) * k / g); s.duty = None
        if seen is None: return None
        t.speed(f, at); t.follow(seen, at); z0 = W / 2 / (t.w[0] + (t.steep or 1.5) * max(0.0, .95 * H - t.rows[0])); me = [float((W / 2 - t.M[0]) / t.w[0])] + [t.lies[0]] * (t.lies[2] > .4); own = float(np.clip(2 * (s.body or .13 * W * g / k) * k / g * z0 / (W / 2), .1, .8)); aside = (t.M - W / 2) / t.w; far = t.far < min(t.far[-1], 9)
        if far.sum() > 12 and np.ptp(t.far[far]) > 1.5: s.curves.append((t.way_ + 2, float(np.clip(np.polyfit(t.far[far], aside[far], 2, w=np.sqrt(np.abs(np.gradient(t.far)[far]).clip(1e-3, 1)))[0], -.4, .4)), min(4.0, float(np.ptp(t.far[far])) / 2.5) ** 3))
        v = t.fast; curve = s.curve = t.bend = s.bends(t.way_); t.plan = (s.path, at - s.placed) if s.path and at - s.placed < .3 else None; dt = max(0.0, min(.2, at - s.placed)); s.placed = at; will = s.me + ((s.turns * v * s.steered(at - dt - s.late, at - s.late) + s.kappa * v * v * curve) * dt if s.slides and dt else 0.0)
        seen = min(me, key=lambda x: abs(x - will)); s.places.append((at, seen, curve, v)); me = seen if s.pictures < 60 else will + float(np.clip(.5 * (seen - will), -max(.06, 1.8 * dt), max(.06, 1.8 * dt)) + .04 * np.clip(sum(me) / len(me) - will, -.3, .3))  # two ways of looking: the one that fits to where it has steered is right
        if s.pictures % 15 == 0: s.pushed()
        now = np.arange(26) * .1; push = None; ways = {}
        if s.slides:
            on = np.array([max((s.bends(t.way_ + v * x + e) for e in (0, 1.5)), key=abs) for x in now[::3]]).repeat(3)[:len(now)]; more = np.clip(s.speed_(at, .3) - s.turns * v * s.steered(at - .3 - s.late, at - s.late) - s.kappa * v * v * curve, -1.2, 1.2) * .7 * np.exp(-now / .8); ahead = float(np.clip((s.clock or at) - at, 0, .15)) + s.late; me_ = me + (s.turns * v * s.steered(at - s.late, at - s.late + ahead) + s.kappa * v * v * curve + .5 * float(more[0])) * ahead  # what is pressed now acts so much later than what the picture shows; until then the keys pressed before go on acting. what the bend does, and what else has carried it to the side just now
            for share in (1.0, .8, .6, .35) if v > 1.5 else (1.0,):  # with full gas, or slower? What pushes to the side in a bend grows with the square of the speed
                x = np.maximum(share, 1 - s.brakes * now); ways[share] = t.way(me_, own, z0, np.clip(1.25 * s.kappa * v * v * on * x * x + more, -4, 4), (1 - x) * v if share < 1 else None, np.maximum(s.turns * v * x, .15), ahead)
            best = min(ways, key=lambda q: ways[q][1] + 6 * (1 - q)); best = best if ways[best][1] < .7 * ways[1.0][1] else 1.0; path, worst, s.duty = ways[best]; s.fear += .3 * ((best < 1) - s.fear); s.gas = s.fear < .6  # one picture alone may be wrong, and what the brake takes in a moment the gas needs five to give back
        else: path, worst, _ = t.way(me, own, z0)
        u = np.interp((t.far - z0) / t.pace, now, path); near = t.far < max(z0 + .35 * t.pace, t.far[min(5, len(t.far) - 1)]); by = np.abs(np.gradient(t.far)) * near + 1e-6; s.line = [(float(y) * g, float(x) * g) for y, x in zip(t.rows, t.M + u * t.w)]; s.me, s.path, s.own, s.z0, s.worst = me, path, own, z0, worst; s.clear = 1.0 if worst < 9 else .3; s.mid = float(np.clip(-.75 * me, -1, 1)); s.shift = path[3] - me
        return float(np.clip(1.5 * ((aside + u) * by).sum() / by.sum(), -1, 1))
    def key(s, now, k): s.keys.append((now, k))  # which way it has steered: -1, 0, 1
    def speed_(s, at, back=.2):  # how fast it goes to the side
        q = [x for x in s.places if at - x[0] < back]; return max(-3.0, min(3.0, (q[-1][1] - q[0][1]) / (q[-1][0] - q[0][0]))) if len(q) > 2 and q[-1][0] - q[0][0] > .4 * back else 0.0
    def steered(s, a, b):  # how hard on average between two moments
        import bisect
        n = bisect.bisect_right(s.keys, (a, 9)) - 1; t, total = a, 0.0
        for i in range(max(n, 0), len(s.keys)):
            x, k = s.keys[i]; end = min(b, s.keys[i + 1][0] if i + 1 < len(s.keys) else b); total += k * max(0.0, end - max(x, a))
            if end >= b: break
        return total / max(b - a, 1e-6)
    def bends(s, d):  # how the road bends at this place: what was seen from afar, when it lay two units ahead
        q = sorted((c, w) for x, c, w in s.curves if abs(x - d) < 1.2) or sorted((c, w) for _, c, w in list(s.curves)[-9:]); half = sum(w for _, w in q) / 2  # the further it saw, the more that counts
        for c, w in q:
            half -= w
            if half <= 0: return c
        return 0.0
    def pushed(s):
        """Do the keys push the car itself to the side, as in the old racers, instead of turning it? How fast, how late, and what does a bend do to it? All of it follows from how it has moved in the last half minute: the keys act with the speed, a bend with its square."""
        import numpy as np
        q = np.array(s.places); k = np.array(s.keys, float)
        if len(q) < 90 or len(k) < 20 or q[-1, 0] - q[0, 0] < 4: return
        t = np.arange(max(q[0, 0], k[0, 0]) + .3, q[-1, 0] - .12, .05); moved = (np.interp(t + .1, q[:, 0], q[:, 1]) - np.interp(t - .1, q[:, 0], q[:, 1])) / .2; c, v = (np.interp(t, q[:, 0], q[:, j]) for j in (2, 3)); ok = (np.abs(moved) < 4) & (v > .8); sums = np.concatenate([[0], np.cumsum(k[:-1, 1] * np.diff(k[:, 0]))]); best = None
        if ok.sum() < 60: return
        for late in (.02, .06, .1, .14):
            A = np.stack([(np.interp(t + .1 - late, k[:, 0], sums) - np.interp(t - .1 - late, k[:, 0], sums)) / .2 * v, c * v * v], 1)[ok]; y = moved[ok]; w = np.ones(len(y))
            if np.abs(A[:, 0]).sum() < .1 * len(y): return
            for _ in range(10): z = np.linalg.lstsq(np.concatenate([A * w[:, None], np.diag([.5, .5])]), np.concatenate([y * w, [0, 0]]), rcond=None)[0]; e = y - A @ z; w = 1 / np.sqrt(1 + (e / .3) ** 2)
            fits = 1 - float(np.median(np.abs(e)) / (np.median(np.abs(y)) + .02))
            if best is None or fits > best[0]: best = fits, late, z
        s.fits, late, (a, b) = best; s.slides = s.fits > (.1 if s.slides else .2) and a > .05
        if s.slides: r = .5 if s.turns else 1; s.turns += r * (float(np.clip(a, .05, 1)) - s.turns); s.kappa += r * (float(np.clip(b, -2, 2)) - s.kappa); s.late += r * (late - s.late)
    same = said = None; fresh = 0.0; clock = 0.0
    def __call__(s, p):
        few = np_(p)[::5, ::5]; at = float(getattr(p, 'at', 0.0) or 0.0)
        if s.same is not None and at and at - s.fresh < .25 and few.shape == s.same.shape and (few == s.same).all(): v = s.said  # the screen has not changed yet: who took this for a new picture would think that everything stands still
        else: s.same, s.fresh = few.copy(), at; v = s.said = s.see(p)
        return s.then(v) if s.then and v is not None else v
    def see(s, p):
        import numpy as np
        k = max(1, round(p.shape[1] / 84)); h, w = p.shape[0] // k, p.shape[1] // k; s.size == (h, w) or s.sizes(h, w); a, b, c, rows = s.a, s.b, s.c, s.rows; f = max(1, k // 3); s.pictures += 1; s.duty = None
        q = np.asarray(p)[(a * k) + f // 2:(b + 1) * k:f, f // 2:w * k:f].astype(np.float32); e = k // f; H, W = (b + 1 - a), w; q = q[:H * e, :W * e].reshape(H, e, W, e, 3).mean((1, 3)) if e > 1 and q.shape[0] >= H * e and q.shape[1] >= W * e else q[::max(1, e), ::max(1, e)][:H, :W]
        m = q.mean(2) + 12; z = np.stack([np.log(m) * 1.6, (q[:, :, 0] - q[:, :, 1]) / m * 2.2, (q[:, :, 2] - q[:, :, 1]) / m * 2.2], 2); y = z[::-1][:(rows[0] - rows[-1]) + 1:max(1, rows[0] - rows[1])]; at = float(getattr(p, 'at', 0.0) or s.pictures / 30); s.horizon(y, at)
        near = np.sort(s.goes[:len(rows) // 3])[len(rows) // 6]; n = len(rows)
        if s.many > 8 and near > .3: low = np.nonzero(np.convolve(s.goes, np.ones(3) / 3, 'same') < .35 * near)[0]; n = max(len(rows) // 3, int(low[low > len(rows) // 4][0]) if (low > len(rows) // 4).any() else n)
        s.far = float(rows[n - 1] / h); y, rows = y[:n], rows[:n]; g_ = s.g[:n]
        low_ = y[:3]; j0 = min(s.first, max(0, n - 6)); y, rows, n = y[j0:], rows[j0:], n - j0; g_ = g_[j0:]; old = s.old[j0:] if s.old is not None and len(s.old) > j0 + 3 else None
        l, r = y[:, s.L], y[:, s.R]; mean = np.einsum('rcdk,rcd->rck', l + r, g_) / 2; both = np.einsum('rcdk,rcdk,rcd->rc', l, r, g_) - (mean * mean).sum(2); all_ = np.einsum('rcdk,rcdk,rcd->rc', l, l, g_) / 2 + np.einsum('rcdk,rcdk,rcd->rc', r, r, g_) / 2 - (mean * mean).sum(2); same = both / (all_ + .02) * s.part[j0:j0 + n]  # as much alike to its left and to its right
        x0 = w / 2 if old is None else float(np.clip(old[0], .2 * w, .8 * w)); t = y[:max(2, h // 25), max(0, int(x0 - .12 * w)):int(x0 + .12 * w)].reshape(-1, 3)
        e = int(s.body or .13 * w) + 2; beside = [low_[:, a:b].reshape(-1, 3) for a, b in ((max(0, w // 2 - e - w // 10), max(1, w // 2 - e)), (w // 2 + e, w // 2 + e + w // 10))]
        if s.known < 40:  # what is before it at the very beginning may be the back of a lorry: the road lies beside its wheels as well, on both sides
            if (np.abs(np.median(beside[0], 0) - np.median(beside[1], 0)) < (.2, .09, .09)).all(): t = np.concatenate(beside)
        mu, sd = np.median(t, 0), t.std(0) + .2; raw = np.percentile(np.abs(t - mu), 60, axis=0) * 1.5; near = min(s.kinds, key=lambda e: float((((e[0] - mu) / e[1]) ** 2).sum()), default=None)  # like what lies before the wheels
        if near is not None and (s.asphalt is None or (np.abs(t - near[0]) < (.2, .09, .09)).all(1).mean() > .5): s.asphalt = near
        goes_ = at - s.went < .3 or s.many < 12  # only while it drives: what it stands before is no road
        if goes_ and near is not None:  # is it of one colour, as roads of asphalt are? Only the road itself can tell that, not the grass beside it and not a lorry before it. And the longer it has been so, the less it is given up when only half of it lies before the wheels
            if (np.abs(t - near[0]) < (.2, .09, .09)).all(1).mean() > .5: s.known = min(1000, s.known + 1); s.even += .04 * (1 - s.even)
            elif (np.abs(near[0] - mu) < np.maximum(2 * near[2], (.3, .12, .12))).all(): s.known = max(0, s.known - 1); s.even -= .01 / (1 + s.known / 40) * s.even
        if near is not None and not goes_: pass
        elif near is not None and float((((near[0] - mu) / near[1]) ** 2).sum()) < 6:
            if s.even < .5 or (np.abs(near[0] - mu) < np.maximum(2 * near[2], (.3, .12, .12))).all(): u = .1 if s.even < .5 else .04; near[0] += u * (mu - near[0]); near[1] += u * ((sd if s.even < .5 else np.minimum(sd, near[1])) - near[1]); near[2] += u * ((raw if s.even < .5 else np.minimum(raw, near[2])) - near[2])  # an even road stays what it is: whoever drives before it does not teach it another colour
        elif not s.kinds or s.sure > .4 and s.even < .5: s.kinds = s.kinds[-2:] + [[mu, sd, raw]]
        like = np.zeros((n, w), np.float32)
        strict = np.zeros((n, w), np.float32)
        for mu, sd, raw in s.kinds: like = np.maximum(like, np.exp(-.5 * np.minimum((((y - mu) / sd) ** 2).sum(2) / 2.5, 20))); strict = np.maximum(strict, np.exp(-.5 * np.minimum((((y - mu) / np.maximum(raw, (.16, .07, .07))) ** 2).sum(2) / 2.5, 20)))  # STRICT: for a road of one colour
        a_, b_ = (float((strict if s.even > .5 else like)[:max(3, n // 3), z].mean()) for z in (slice(0, w // 2), slice(w // 2, None))); s.side = b_ - a_ if max(a_, b_) > .25 and abs(b_ - a_) > .1 else s.lay  # on which side the road is: more than 0 the right one. Where none is to be seen: where it was last
        z = int(s.body or .13 * w); u = (strict if s.even > .5 else like)[:max(2, n // 5), max(0, w // 2 - z):w // 2 + z].mean(1); s.under = float(u[:3].max() if s.even > .5 else u.mean()); s.under = max(s.under, min(float((np.abs(q - s.asphalt[0]) < (.25, .12, .12)).all(1).mean()) for q in beside) if s.even > .5 and s.asphalt is not None else 0.0)  # behind a crest only the first row shows any road, or none: then it lies beside the wheels, on both sides. is there road right before the wheels?
        e = max(1, w // 40); f = np.cumsum(np.pad(like, ((0, 0), (e + 1, e)), mode='edge'), 1); like = (f[:, 2 * e + 1:] - f[:, :-2 * e - 1]) / (2 * e + 1); like0, rows_ = strict, rows; score = same + .5 * like
        if old is not None and at - s.at < .4: j = min(n, len(old)); score[:j] -= .25 * np.minimum(1, np.abs(c[None] - old[:j, None]) / (.12 * w))  # a road does not jump
        s.at = at; j = min(n, 5); score[:j] -= .5 * ((c - w / 2) / (.3 * w)) ** 2; S = score[0] - .5 * ((c - w / 2) / (.3 * w)) ** 2; back = []; T = np.full((5, w), -1e9)  # it lies before the car, more or less in the middle
        for i in range(1, n):  # the best way up through all rows, in small steps to the side
            T[0, :-2] = S[2:] - .2; T[1, :-1] = S[1:] - .1; T[2] = S; T[3, 1:] = S[:-1] - .1; T[4, 2:] = S[:-2] - .2; u = T.argmax(0); S = T[u, c] + score[i]; back.append(c + 2 - u)
        x = int(S.argmax()); line = [x]
        for v in back[::-1]: x = int(v[x]); line.append(x)
        line = line[::-1]; each = same[np.arange(n), line].clip(0); m3 = np.convolve(each, np.ones(3) / 3, 'same'); end = next((i for i in range(max(4, n // 3), n - 1) if m3[i] < .22 and each[:i].mean() > .3), n)  # there it ends: above the horizon nothing is alike on both sides
        n, line, each, rows = end, line[:end], each[:end], rows[:end]; s.far = float(rows[-1] / h); line = np.convolve(np.pad(np.array(line, float), 2, mode='edge'), np.ones(5) / 5, 'valid'); s.old = np.concatenate([np.full(j0, line[0]), line]); s.shift = 0.0
        m = like0.shape[0]; ground = like0 > .5; x0_ = int(np.clip(w / 2, 0, w - 1)); s.even -= .003 / (1 + s.known / 40) * s.even * (at - s.went < .3 and max(a_, b_) < .08)  # nothing of its colour far and wide: perhaps the road is another one by now
        if n > 5 and s.many > 12 and s.even > .5:  # an even road: from its colour alone its two edges can be made out, and whatever else stands or drives on it. A lorry looks the same on both sides too, but it is no road
            mid_, wide_ = s.edges(ground); k_ = len(mid_)
            if 0 < k_ < 6 and m > 5: mid_, wide_ = np.append(mid_, np.full(6 - k_, mid_[-1])), np.append(wide_, np.full(6 - k_, wide_[-1])); k_ = 6  # behind a crest: only a little of it is to be seen
            if k_ > 5: n = k_; rows = rows_[:n]; line = np.convolve(np.pad(mid_, 2, mode='edge'), np.ones(5) / 5, 'valid'); each = np.maximum(np.interp(np.arange(n), np.arange(len(each)), each), .5); s.old = np.concatenate([np.full(j0, line[0]), line]); s.far = float(rows[-1] / h)
            s.edge = [((r_ + .5) * k, (x_ + .5) * k) for r_, x_ in zip(rows, line)]
        s.line = [((r_ + .5) * k, (x_ + .5) * k) for r_, x_ in zip(rows, line)]; g = (each + .1) * np.interp(np.linspace(1, 0, n), (0, .25, .8, 1), (1.2, 1, .4, .2)); s.sure = float(each.mean()); s.mid = float(np.clip((s.old[j0] - w / 2) / (w / 2), -1, 1)); s.lay = s.mid if s.sure > .35 and abs(s.old[j0] - w / 2) > .06 * w else s.lay; j = max(1, n // 4); m = s.old[j0:]; s.bend = float(m[-j:].mean() - m[:j].mean()) / (w / 2)
        if s.even > .5 and s.under < .2 and s.many > 12: s.bend = 0.0; way = s.side or s.lay; s.mid = .8 if way > 0 else -.8; return .7 if way > 0 else -.7  # it has come off the road: back to it
        if s.even > .5 and s.many > 12 and s.edge and (v := s.drive(p, k, at)) is not None: return v
        return float(np.clip(((line + .5 - w / 2) * g).sum() / (g.sum() + 1e-6) / (w / 2) * 1.6, -1, 1)) if s.sure > .1 else None
