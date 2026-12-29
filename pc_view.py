"""What a small program (pc_react) can do where a window has taken the mouse: the pointer is gone there, and moving the mouse turns the view.

  turn(right, down)   turns it by so many degrees
  aim(x, y)           turns it so that this place of the picture comes to the middle, and gives how far off that was
  level()             looks straight ahead, neither up nor down, wherever it looked before
  people(area)        who is to be seen

How far one point of the mouse turns the view, and how late that shows, is measured on the view itself (pc_live.View): so it holds for every program and every setting, and nobody has to tell it.

Who is to be seen is told by a small net that knows people in general. It does not come with pc: where it does not lie on this computer the word is not there. A look of it takes longer than a picture stands, and the
view goes on meanwhile. So it is kept in which direction somebody is, not where in a picture: then it can be told where they are in the picture that is there now.

Aiming at people is for games against the computer. Unless the job says that it is one, the person is asked first."""
import collections, math, re, threading, time
import pc_live as V
from pc_react import Halt, Spot
from pc_task import Wrong

COMPUTER = re.compile(r'\b(bots?|(computer|ai|npc|cpu)[ -]?(controlled )?(players?|opponents?|enem(y|ies)|soldiers?|characters?)|against (the )?(computer|ai|cpu|machine)|offline|single[ -]?player|solo mode|training|practi[cs]e|campaign|story mode|computergegner|gegen den computer|einzelspieler|contre l.ordinateur|hors ligne|contra (la|el) (máquina|ordenador|computadora)|sin conexión)\b|电脑玩家|电脑对手|机器人|人机|单机|离线|训练|練習|オフライン|봇|오프라인', re.I)
HUMAN = re.compile(r'\b(on ?line|multi ?player|matchmaking|ranked|public server|real (people|players?|persons?)|other (people|players|persons)|people|humans?|strangers?|my friends?)\b|在线|联机|网战|真人|网友|别的玩家|其他玩家|排位|匹配|オンライン|온라인', re.I)
class Seen(__import__('numpy').ndarray):   # a picture that knows when it came, and how much smaller it is than what it shows
    def __array_finalize__(s, o): s.at, s.scale = getattr(o, 'at', 0.0), getattr(o, 'scale', 1)
def over(a, b):
    """How much two boxes (left, top, width, height) are the same, 0 to 1."""
    l, t, r, u = max(a[0], b[0]), max(a[1], b[1]), min(a[0] + a[2], b[0] + b[2]), min(a[1] + a[3], b[1] + b[3]); q = max(0, r - l) * max(0, u - t); return q / (a[2] * a[3] + b[2] * b[3] - q + 1e-9)

class Net:
    """YOLOX tiny, or any net of that kind: it says where in a picture people are. FOLDER holds people.onnx and, in run, what it runs with. It looks at two strips at once: all of the width, small, and below it a part, larger: one after
    the other half of the width and a quarter, round the middle or where somebody was seen last. Who is far away is only to be told in the larger one."""
    WIDE, ROW = 416, 112
    def __init__(s, folder, threads=0):
        import os, sys, numpy as np
        sys.path.insert(0, str(folder / 'run'))
        try: import onnxruntime as ort
        finally: sys.path.pop(0)
        many = lambda n: bytes([n & 127 | 128, n >> 7]); head, side = bytes.fromhex('0a0208010a0208030a0308'), bytes.fromhex('0a0308') + many(s.WIDE); net = (folder / 'people.onnx').read_bytes().replace(head + many(s.WIDE) + side, head + many(2 * s.ROW) + side)   # the same net, told that its picture is flatter: half the points, half the time
        o = ort.SessionOptions(); o.intra_op_num_threads = threads or max(2, min(8, (os.cpu_count() or 4) // 2)); o.inter_op_num_threads = 1; o.log_severity_level = 3; s.net = ort.InferenceSession(net, o, providers=['CPUExecutionProvider']); s.name = s.net.get_inputs()[0].name; s.looks = 0; g, k = [], []
        for z in (8, 16, 32): y, x = np.meshgrid(np.arange(2 * s.ROW // z), np.arange(s.WIDE // z), indexing='ij'); g.append(np.stack((x, y), 2).reshape(-1, 2)); k.append(np.full((x.size, 1), z))
        s.grid, s.step = np.concatenate(g).astype(np.float32), np.concatenate(k).astype(np.float32)
    def look(s, raw, w, h, focus=None):
        """RAW: blue, green, red and a filler for each point of a picture W by H. [(how sure, left, top, width, height)] in its points."""
        import numpy as np; from PIL import Image
        im = Image.frombuffer('RGBX', (w, h), raw, 'raw', 'RGBX', 0, 1); s.looks += 1; q = np.empty((2 * s.ROW, s.WIDE, 3), np.uint8); part = []; x, y = focus or (w / 2, h / 2)
        for i, (k, mx, my) in enumerate(((w / s.WIDE, w / 2, .57 * h), (max(1.0, w / s.WIDE / (2 if s.looks % 2 else 4)), x, y + (0 if focus else .035 * h)))):
            b, t = s.WIDE * k, min(s.ROW * k, h); l, o = min(max(mx - b / 2, 0), w - b), min(max(my - t / 2, 0), h - t); part.append((k, l, o)); q[i * s.ROW:(i + 1) * s.ROW] = np.asarray(im.resize((s.WIDE, s.ROW), Image.BILINEAR, (l, o, l + b, o + t)))[:, :, :3]
        z = s.net.run(None, {s.name: q.transpose(2, 0, 1)[None].astype(np.float32)})[0][0]; sure = z[:, 4] * z[:, 5]; i = np.nonzero(sure > .3)[0]; c, r = (z[i, :2] + s.grid[i]) * s.step[i], np.exp(z[i, 2:4]) * s.step[i]; out = []
        for n, (cx, cy), (b, t) in sorted(zip(sure[i].tolist(), c.tolist(), r.tolist()), reverse=True):
            low = cy >= s.ROW; k, l, o = part[low]; a, u = max(cy - t / 2, low * s.ROW), min(cy + t / 2, (low + 1) * s.ROW); box = (cx - b / 2) * k + l, (a - low * s.ROW) * k + o, b * k, (u - a) * k; cut = (cy - t / 2 < low * s.ROW + 1) + (cy + t / 2 > (low + 1) * s.ROW - 1)
            if u - a > 12: out.append((cut, k, n, box))
        best = []
        for cut, k, n, b in sorted(out, key=lambda q: (q[0], q[1], -q[2])):   # the largest picture of somebody that is not cut off counts
            if not any(over(b, o) > .3 or abs(b[0] + b[2] / 2 - o[0] - o[2] / 2) < .5 * max(b[2], o[2]) and abs(b[1] - o[1]) < .5 * max(b[3], o[3]) for _, o in best): best.append((n, b))
        return [(n, *b) for n, b in best]

class Watch(threading.Thread):
    """Looks for people in the newest picture, again and again, beside the program. LOOKS: (when, what the net said)"""
    def __init__(s, grab, net, view): super().__init__(daemon=True); s.grab, s.net, s.v, s.on, s.focus = grab, net, view, True, None; s.looks = collections.deque(maxlen=12)
    def run(s):
        last = None; x, y, b, h = s.v.box; net = s.net()
        while s.on:
            try: raw, at = s.grab(x, y, b, h, last)
            except OSError: time.sleep(.1); continue
            if raw is None: time.sleep(.004); continue
            last = at; s.looks.append((at, net.look(raw, b, h, s.focus)))

class Crowd:
    """Who is there, by the direction in which they are, in points of the mouse. That stays the same however the view turns meanwhile. Whoever keeps their place in the picture while the view turns quickly is nobody: that is oneself, the own hands.
    A look takes 40 ms on one computer and 400 on another: who was there in the last look is there until another one says that they are not."""
    def __init__(s, view): s.v = view; s.k = view.k; s.all = []; s.mine = []; s.was = None; s.gaps = collections.deque([.1], maxlen=3)
    def way(s, x, y, z):
        """The direction in which this place of the picture lies, and how much larger something is drawn there than in the middle, across and down: the picture is flat, the eye is not."""
        if not s.k: return x, y, 1, 1
        f = s.v.far * s.v.wide; a = math.atan((x - s.v.box[2] / 2) / f); c = math.cos(a); b = math.atan((y - s.v.box[3] / 2) * c / f); return z[0] + s.k[0] * f * a, z[1] + (s.k[1] or s.k[0]) * f * b, c ** -2, 1 / c / math.cos(b) ** 2
    def place(s, X, Y, z):
        if not s.k: return X, Y, 1, 1
        f = s.v.far * s.v.wide; a, b = (X - z[0]) / s.k[0] / f, (Y - z[1]) / (s.k[1] or s.k[0]) / f
        if max(abs(a), abs(b)) > 1.2: return None
        c = math.cos(a); return s.v.box[2] / 2 + f * math.tan(a), s.v.box[3] / 2 + f * math.tan(b) / c, c ** -2, 1 / c / math.cos(b) ** 2
    def below(s, l, t, w, h):
        """Does it reach in from below, with its upper end under the middle? That is the own hand with what it holds. Of somebody close by the feet are out of sight as well, but the head is as high as the own eyes."""
        W, H = s.v.box[2:]; return t + h > min(H, .57 * H + Net.ROW * W / Net.WIDE / 2) - .02 * H and t > .52 * H   # the net draws its edge a little too high now and then
    def saw(s, at, z, found):
        near = lambda a, b: math.hypot((a[0] - b[0]) / (s.k[0] if s.k else 1), (a[1] - b[1]) / ((s.k[1] or s.k[0]) if s.k else 1)); now = [q[1:] for q in found]; went = near(z, s.was[1]) if s.was and s.k else 0
        gap = at - s.was[0] if s.was else 0
        if gap: s.gaps.append(gap)
        if s.k and 0 < gap < 1.5 and went > s.v.far * s.v.wide * max(1.5 * gap, .12):
            for b in now:   # by far less than the view has turned: somebody whom one follows also goes a part of the way with it
                if went > 1.2 * b[2] and any(over(b, o) > .45 and math.hypot(b[0] + b[2] / 2 - o[0] - o[2] / 2, b[1] + b[3] / 2 - o[1] - o[3] / 2) < .25 * went for o in s.was[2]): s.mine = [m for m in s.mine if over(m[0], b) < .45] + [(b, at)]
        s.was = at, z, now; free = list(s.all)
        for sure, l, t, w, h in found:
            if w > 1.3 * h or s.below(l, t, w, h) or any(at - m[1] < 20 and over((l, t, w, h), m[0]) > .45 for m in s.mine): continue   # who lies on the floor, and oneself
            X, Y, across, down = s.way(l + w / 2, t + h / 2, z); w, h = w / across, h / down; q = min(free, key=lambda q: near((X, Y), s.then(q, at)), default=None)
            if q and near((X, Y), s.then(q, at)) < 24 + 1.2 * w: free.remove(q); q['w'], q['h'] = (q['w'] + w) / 2, (q['h'] + h) / 2; q['n'] += 1; q['sure'] = max(sure, .9 * q['sure'])
            else: q = dict(w=w, h=h, n=1, sure=sure, path=collections.deque(maxlen=8), v=(0.0, 0.0)); s.all.append(q)
            q['path'].append((at, X, Y)); q['v'] = s.speed(q['path'])
        s.all = [q for q in s.all if at - q['path'][-1][0] < max(.6, 2.2 * gap)]
    def then(s, q, at):   # he goes on as he went, until the look after the next one could have told: nobody knows more than that
        t, X, Y = q['path'][-1]; dt = min(max(at - t, 0), max(.3, 2.2 * min(s.gaps)), 1); return X + q['v'][0] * dt, Y + q['v'][1] * dt
    def speed(s, path):
        """By where they were in the last third of a second, or in the last three looks when a look takes long. What only trembles goes nowhere."""
        p = [q for i, q in enumerate(path) if (ago := path[-1][0] - q[0]) < .35 or ago < 1.5 and i >= len(path) - 3]; n = len(p)
        if n < 3 or p[-1][0] - p[0][0] < .08: return 0.0, 0.0
        m = sum(q[0] for q in p) / n; d = sum((q[0] - m) ** 2 for q in p); out = []
        for i in (1, 2): c = sum(q[i] for q in p) / n; a = sum((q[0] - m) * (q[i] - c) for q in p) / d; e = sum((q[i] - c - a * (q[0] - m)) ** 2 for q in p) / max(n - 2, 1) / d; out.append(a * max(0.0, 1 - 3 * e / (a * a + 1e-9)))
        return tuple(out)
    def now(s, at, z):
        """Where they are in the picture of this moment: [Spot] in points of the view, the nearest first."""
        out = []
        for q in s.all:
            if at - q['path'][-1][0] > (.35 if q['path'][-1][0] < s.was[0] else 2) or q['n'] < 2 and q['sure'] < .45: continue   # one that is hardly to be told has to be seen twice
            p = s.place(*s.then(q, at), z)
            if p and -q['w'] < p[0] < s.v.box[2] + q['w'] and -q['h'] < p[1] < s.v.box[3] + q['h']: o = Spot(*p[:2], q['w'] * p[2], q['h'] * p[3], round(100 * q['sure']), at); o.vx, o.vy = (q['v'][i] / ((s.k[i] or s.k[0]) if s.k else 1) for i in (0, 1)); out.append(o)
        return sorted(out, key=lambda o: -o.h)

class Views:
    """A part of the World (pc_world), which has the windows, the hands, the camera and the words of a small program."""
    net = None         # what makes the net, False when there is none
    view_ = eye = crowd = None
    people_ = ()       # who was to be seen last
    may = False        # it is clear that there are only computer players
    offered = ()       # the windows of which the model has heard already what it can do in them
    shelf = None       # words that somebody has written for this computer (pc_extra)
    shown_own = ()     # the windows for which the model has read of them
    def extra(s):
        if s.shelf is None: import pc_extra; s.shelf = pc_extra.Own(s.P.ROOT / 'words')
        return s.shelf
    def taken(s, w):
        """Has this window taken the mouse? The pointer is gone then, or may not leave it."""
        try: return bool(s.H.is_front(s.raw[w.id]['hwnd'])) and not s.H.loose_pointer()
        except (AttributeError, KeyError, OSError): return False
    def knows(s):
        """What makes the net that knows people, when it lies on this computer."""
        if s.net is None:
            d = s.P.ROOT / 'people'; made = []; s.net = (lambda: (made or made.append(Net(d)) or made)[0]) if (d / 'people.onnx').is_file() and (d / 'run').is_dir() else False
        return s.net
    def inside(s, w):
        """Where the view lies on the screen: x, y, width, height. Everything inside the frame of the window, or the picture in a page. Its middle is where one looks."""
        try: H = s.H; h = H.H(s.raw[w.id]['hwnd']); r, q = H.W.RECT(), H.W.POINT(); H.U.GetClientRect(h, H.C.byref(r)); H.U.ClientToScreen(h, H.C.byref(q)); box = (q.x, q.y, r.right, r.bottom) if r.right > 99 and r.bottom > 99 else w.box
        except (AttributeError, OSError): box = w.box
        if s.pages.get(w.id):
            size = lambda t: t.box[2] * t.box[3]; there = [t for t in s.things(w) if t.role in ('picture', 'document') and size(t) > .1 * box[2] * box[3]]
            if there: box = max([t for t in there if t.role == 'picture'] or there, key=size).box
        return tuple(int(v) for v in box)
    def sight(s, w):
        """The view in this window (pc_live.View). It is made anew when the window has another size."""
        import numpy as np
        key = w.id, tuple(w.box)
        if s.view_ and s.view_.key == key: return s.view_
        s.eyes_shut(); s.view_ = None; x, y, b, h = s.inside(w); l, t, m, n = b // 25, h // 7, b - 2 * (b // 25), h // 2; hwnd = s.raw[w.id]['hwnd']
        def look(after=None, secs=0):   # what lies round the middle, without what is held in the hand
            raw, at = s.grab(x + l, y + t, m, n, after, secs)
            if raw is None: return None
            p = np.frombuffer(raw, np.uint8).reshape(n, m, 4)[:, :, :3].view(Seen); p.at = at; return p
        v = s.view_ = V.View(look, lambda dx, dy: s.H.turn(hwnd, dx, dy), b); v.key, v.box, v.corner, v.bad, v.pic, v.past = key, (x, y, b, h), (x - w.box[0], y - w.box[1]), -9.0, None, collections.deque(maxlen=200); return v
    def grab(s, x, y, b, h, after=None, secs=0):
        cam = s.H.camera()
        if cam is None: raise OSError('no camera')
        return cam.take(x, y, b, h, after, secs, 0)
    def measured(s, v):
        """Is it known how the mouse turns this view? The first time that takes two or three seconds. Where nothing can be told, before a bare wall, it is tried again later."""
        if v.k: return True
        if time.perf_counter() - v.bad < 1.5: return False
        s.stand()   # while it walks everything in the picture moves, and nothing right comes of it
        try: v.measure(4)
        except OSError: v.k = None
        v.bad = time.perf_counter(); s.crowd = None; return bool(v.k)
    def stand(s):
        """All keys go up, and it comes to rest. The program presses them again."""
    def follow(s, w, v, eyes):
        """How far the view is turned in the picture that the program sees now."""
        if not v.k: return 0, 0
        if v.pic is None or v.pic.at != eyes.t or not v.past:   # of the picture the middle, above what is held in the hand: further out a turn draws everything wider
            H, W = eyes.now.shape[:2]; v.pic = eyes.now[H // 10:H * 6 // 10, W // 5:W - W // 5].view(Seen); v.pic.at, v.pic.scale = eyes.t, max(1, round(eyes.scale * s.scale(w))); v.past.append((eyes.t, *v.shown(eyes.t, v.pic)[1:], v.doubt))
        return v.past[-1][1:3]
    @staticmethod
    def once(v, at):
        """How far the view was turned in the picture of that moment, by the pictures that the program has seen just before and after. None where that is not certain: then nobody is told rather than somebody in a wrong place."""
        old = new = None
        for q in reversed(v.past):
            if q[0] >= at - .0005: new = q
            if q[0] <= at + .0005: old = q; break
        if not old or not new or new[0] - old[0] > .15 or max(old[3], new[3]) > v.wide / 40 or math.hypot((new[1] - old[1]) / v.k[0], (new[2] - old[2]) / (v.k[1] or v.k[0])) > v.wide / 100: return None
        return (old[1] + new[1]) / 2, (old[2] + new[2]) / 2
    def sights(s, w, eyes):
        """The words, for this window. None of them where the pointer is free."""
        if not s.taken(w): return {k: v for k, v in dict(turn=lambda *a: None, aim=lambda *a: 999.0, level=lambda: None, people=lambda *a: []).items() if s.view_ and s.view_.key[0] == w.id and (k != 'people' or s.knows())}   # it had it, and gives it away for a moment: a menu, a pause
        q = s.scale(w)
        if s.eye and s.view_ and s.view_.key == (w.id, tuple(w.box)) and s.view_.k: s.follow(w, s.view_, eyes)   # every picture, whatever the program does with it
        def turn(right, down=0):
            v = s.sight(w); s.hits += 1; known = s.measured(v); once = v.round or 2 * math.pi * v.far * v.wide * abs(v.k[0]) if known else 4500   # roughly, away from the wall
            v.swing(right / 360 * once, down / 360 * once * (math.copysign(1, v.k[1]) if known else 1))
        def aim(x, y):
            v = s.sight(w); s.hits += 1
            if not v.k: s.measured(v); return 999.0   # this picture is an old one by now
            s.follow(w, v, eyes)
            if v.doubt > v.wide / 20: return 999.0   # in the middle of a turn: the next picture tells
            return v.aim(x * q - v.corner[0] - v.box[2] / 2, y * q - v.corner[1] - v.box[3] / 2, v.pic) / q
        def level():
            v = s.sight(w); s.hits += 1
            if s.measured(v): v.ahead(v.k[1] or v.k[0], v.far); v.past.clear(); s.crowd = None
        def people(area=None):
            s.may_look(w); v = s.sight(w)
            if s.eye is None: s.eye = Watch(s.grab, s.knows(), v); s.eye.start()
            if s.crowd is None or s.crowd.k is not v.k: s.crowd = Crowd(v)
            z = s.follow(w, v, eyes)
            while s.eye.looks and s.eye.looks[0][0] <= eyes.t:
                at, found = s.eye.looks.popleft()
                if not v.k: s.crowd.saw(at, (0, 0), found)
                elif at > v.bad and (then := s.once(v, at)): s.crowd.saw(at, then, found)   # what was seen while it was measured belongs to nothing
            seen = s.crowd.now(eyes.t, z); s.eye.focus = (seen[0].x, seen[0].y) if seen else None
            for p in seen: p.x, p.y, p.w, p.h, p.vx, p.vy = (p.x + v.corner[0]) / q, (p.y + v.corner[1]) / q, p.w / q, p.h / q, p.vx / q, p.vy / q
            s.people_ = [p for p in seen if not area or area[0] <= p.x <= area[2] and area[1] <= p.y <= area[3]]; return list(s.people_)
        return dict(turn=turn, aim=aim, level=level, **(dict(people=people) if s.knows() else {}))
    def may_look(s, w):
        """People are looked for only where they are figures of the computer: the job says so, or the person does."""
        if s.may: return
        if not COMPUTER.search(s.job) or HUMAN.search(s.job):
            try: s.want(f'The AI wants to find the people in "{s.raw[w.id]["title"][:80]}" and to aim at them. That is only for games against the computer, never against other people. Are all of them computer players?', 'Only computer players', 'nobody was looked for', w, no='people() is only for games against the computer, and the job does not say that all the others are computer players')
            except Wrong as e: raise Halt(str(e)) from None
        s.may = True
    def eyes_shut(s):
        if s.eye: s.eye.on = False
        s.eye = s.crowd = None; s.people_ = ()   # what was measured of the view still holds
    def offer(s, w, blind=True):
        """What the model is told about a window that has taken the mouse, once; and of the words that somebody has written for this window, once, whatever it is. BLIND: it does not tell what is in it."""
        if w is None: return ''
        own = '' if w.id in s.shown_own else s.extra().told(w); s.shown_own = (*s.shown_own, w.id); own = own and f'For this window there are words of its own on this computer, for a small program (react). They know more of it than you can see: use them first, and as they say.\n{own}'
        if not blind or w.id in s.offered or not s.taken(w): return own
        s.offered = (*s.offered, w.id); q = s.scale(w); x, y, b, h = s.inside(w)
        return (f'{own}\n' * bool(own) + f'This window has taken the mouse: the pointer is gone, and moving the mouse turns the view. It looks at its middle, {(x - w.box[0] + b / 2) / q:.0f},{(y - w.box[1] + h / 2) / q:.0f}. click and hover are of no use in it. A small program (react) can use this here as well:\n'
                'turn(right, down)     turns the view by so many degrees: turn(-90), turn(180)\n'
                'aim(x, y)             turns it so that this place comes to the middle, also when it moves. Gives how far off it was, in points\n'
                'level()               looks straight ahead, neither up nor down, wherever it looked before\n'
                + ('people(area)          who is to be seen, the nearest first, as things like those of blobs. Only for games against the computer\n' if s.knows() else '')
                + 'still()               for so many seconds hardly anything in the picture has changed: something is in the way\n'
                'hold("mouse")  press("mouse", .3)  free("mouse")     the button of the mouse, for what lies in the middle. "mouse-right" is the other one\n'
                'Begin with a program at once and make it better while it runs: as long as none runs nobody moves here, and every single order takes seconds. A new one still knows nothing of what has changed since your picture: turn by what it sees itself, and use level() rather than a turn up or down that you have worked out.\n'
                'To walk about: hold("w"), and if still() > .4: turn(100). It learns how the mouse turns this view the first time that it is used, that takes three seconds.')
