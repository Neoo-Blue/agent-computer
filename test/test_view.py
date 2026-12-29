"""Where a window has taken the mouse: turning the view, aiming, seeing who is there. A made-up round hall with people in it, seen through a view that shows each turn a little late; and a made-up net that takes its time and sees the own hands as well. Nothing is opened, nothing is pressed."""
import math, pathlib, sys, threading, time, types; sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent)); import numpy as np, pc_react as R, pc_view as S
bad = []
def check(what, ok, more=''): (ok or bad.append(what)); print('ok   ' if ok else 'WRONG', what, '' if ok else str(more)[:400])
rng = np.random.default_rng(3)
class Hall:
    """A round wall seen from its middle, W by H points, F away. PER: so many radians for one point of the mouse; LATE: after so many seconds a turn is to be seen. Somebody stands or walks at an angle: PEOPLE [(angle, how much it changes in a second, height in points)]"""
    W, H, F = 800, 450, 300.0
    def __init__(s, per=.0012, late=.045, people=(), hands=None): s.wall = rng.integers(30, 225, (24, 96), dtype=np.uint8).repeat(20, 0).repeat(20, 1); s.per, s.late, s.people, s.hands = per, late, people, hands; s.turns = []; s.t0 = time.perf_counter(); s.taken = True; s.down = []; s.lock = threading.Lock()
    def turn(s, h, dx, dy=0, secs=0): t = time.perf_counter(); s.turns.append((t, dx, dy)); return [(t, dx, dy)]
    def yaw(s, at): return sum(q[1] for q in list(s.turns) if q[0] <= at - s.late) * s.per
    def pitch(s, at): return sum(q[2] for q in list(s.turns) if q[0] <= at - s.late) * s.per
    def aims(s): return sum(q[1] for q in s.turns) * s.per   # where it looks, all turns counted
    def when(s, i, at): a, v, h = s.people[i]; return a + v * (at - s.t0)
    def spot(s, i, at): d = (s.when(i, at) - s.yaw(at) + math.pi) % (2 * math.pi) - math.pi; h = s.people[i][2]; c = math.cos(d); return (s.W / 2 + s.F * math.tan(d), s.H / 2 + s.F * math.tan(math.atan(.3 * h / s.F) - s.pitch(at)) / c, .4 * h / c / c, h / c) if abs(d) < 1.1 else None
    def picture(s, l, t, b, h, after=None, secs=0, level=0):   # as the camera gives it: (raw, when)
        n = int((time.perf_counter() - s.t0) * 50); at = s.t0 + n / 50
        if after is not None and at <= after:
            if not secs: return None, at
            time.sleep(max(0, s.t0 + (n + 1) / 50 - time.perf_counter())); at = s.t0 + (n + 1) / 50
        k = 1 << level; xx = np.arctan((np.arange(l, l + b, k) - s.W / 2) / s.F); c = ((xx + s.yaw(at)) / 6.28318 * s.wall.shape[1]).astype(int) % s.wall.shape[1]; rr = ((np.arange(t, t + h, k) - s.H / 2) * .8 + 200 + s.F * .8 * math.tan(s.pitch(at))).astype(int).clip(0, s.wall.shape[0] - 1)
        if (b, h) == (s.W, s.H) and not level: s.full = at   # what the net gets to see
        q = np.empty((len(rr), len(c), 4), np.uint8); q[...] = s.wall[rr][:, c][..., None]; return q.tobytes(), at
class Net:   # what the small net would say to such a picture: it knows the hall, and needs 40 ms
    def __init__(s, hall): s.hall = hall; s.looks = 0; s.late = .04
    def look(s, raw, b, h, focus=None): at = s.hall.full; s.looks += 1; time.sleep(s.late); o = [(.8, x - w / 2, y - t / 2, w, t) for i in range(len(s.hall.people)) if (q := s.hall.spot(i, at)) and 0 < q[0] < b for x, y, w, t in [q]]; return o + ([(.7, *s.hall.hands)] if s.hall.hands else [])
class Seer(S.Views):   # the part of the world that this is about
    made = []
    pages = {}; hits = 0; job = 'play against the computer players'
    def __init__(s, hall, net=None): s.made.append(s); s.hall = hall; s.raw = {'w-1': dict(id='w-1', hwnd=1, title='Hall')}; s.asked_ = []; s.H = types.SimpleNamespace(turn=hall.turn, is_front=lambda h: True, loose_pointer=lambda: not hall.taken, camera=lambda: types.SimpleNamespace(take=hall.picture), U=types.SimpleNamespace(), DOWN={}); s.P = types.SimpleNamespace(ROOT=pathlib.Path('nowhere')); s.net = net and (lambda: net)
    def scale(s, w): return 1.0
    def level(s, w): return 1
    def want(s, question, yes, instead, w=None, **k): s.asked_.append(question); raise S.Halt('no')
WIN = types.SimpleNamespace(id='w-1', box=(0, 0, 800, 450), title='Hall')
def play(seer, step, secs, eyes=None):
    """Runs STEP(words) on every picture for SECS, as a small program would be run."""
    e = eyes or R.Eyes(2.0); last = None; end = time.perf_counter() + secs; n = 0
    while time.perf_counter() < end:
        raw, at = seer.hall.picture(0, 0, 800, 450, last, .05, 1)
        if raw is None: continue
        last = at; e.take(np.frombuffer(raw, np.uint8).reshape(225, 400, 4)[:, :, 2::-1], at); step(seer.sights(WIN, e), at); n += 1
    return n
class Beat(threading.Thread):
    """Was the computer held up meanwhile? Whoever only wants to wake up every 5 ms notices."""
    def __init__(s): super().__init__(daemon=True); s.worst = 0.0; s.on = True; s.start()
    def run(s):
        while s.on: t = time.perf_counter(); time.sleep(.005); s.worst = max(s.worst, time.perf_counter() - t - .005)
def told(*q): return q
def fairly(play_, *a):
    """PLAY_ runs something in real time and tells what has come of it: (what, right?, more). When something is wrong there and the computer was held up for a moment, by other tests that run beside this one, that says little about the program: then the best of five counts. Not the first one that goes well, for a real fault that shows only now and then would hide behind that."""
    tries = []
    while True:
        beat = Beat(); got = list(play_(*a)); beat.on = False; [s.eyes_shut() for s in Seer.made]; Seer.made.clear(); right = all(q[1] for q in got); tries.append(right)
        if beat.worst < .04 or right and len(tries) == 1 or tries.count(right) == 3: break
        print(f'      {"right" if right else "wrong"}, but the computer was held up for {beat.worst:.2f} s: once more')
    for q in got: check(*q)

# turning and aiming, with nothing told about how far the mouse turns the view or how late that shows
def quarter(per, late):
    hall = Hall(per, late); s = Seer(hall); went = []
    play(s, lambda w, at: went or (w['turn'](90), went.append(1)), 3.2); yield told(f'turn(90) is a quarter of the way round, whatever the mouse does there ({math.degrees(hall.aims()):.0f} degrees)', abs(math.degrees(hall.aims()) - 90) < 9, hall.aims())
    hall = Hall(per, late, [(.6, 0, 120)]); s = Seer(hall); off = []
    play(s, lambda w, at: (q := hall.spot(0, at)) and off.append(w['aim'](q[0], q[1])), 4.6); yield told(f'aim brings a place to the middle and keeps it there', abs(hall.aims() - .6) * 300 < 6 and off[-1] < 6, (hall.aims(), off[-3:]))
for q in ((.0012, .03), (.004, .08)): fairly(quarter, *q)
class Flat(Hall):   # the camera tells only of what has changed, as on Linux and on a Mac; and the mouse does not look up or down here, it walks
    def pitch(s, at): return 0.0
    def picture(s, l, t, b, h, after=None, secs=0, level=0):
        end = time.perf_counter() + secs; k = l, t, b, h, level; seen = s.__dict__.setdefault('seen', {})
        while True:
            raw, at = Hall.picture(s, l, t, b, h, None, 0, level)
            if seen.get(k, ('',))[0] != raw: seen[k] = raw, at
            if after is None or seen[k][1] > after: return seen[k]
            if time.perf_counter() >= end: return None, at
            time.sleep(.004)
def flat():
    hall = Flat(); s = Seer(hall); t0 = time.perf_counter(); got = s.measured(s.sight(WIN)); secs = time.perf_counter() - t0
    yield told(f'where nothing moves, and the camera tells only of what has changed, it finds out how the mouse turns the view all the same ({secs:.1f} s)', got and secs < 4 and abs(s.view_.k[0] * .0012 * 300 - 1) < .12, (secs, s.view_.k)); m = len(hall.turns); went = []
    play(s, lambda w, at: went or (w['turn'](90), went.append(1)), 1); yield told('where the mouse does not look up or down a turn to the side goes straight', went and s.view_.k and not s.view_.k[1] and len(hall.turns) > m and not any(q[2] for q in hall.turns[m:]), hall.turns[m:][:6])
fairly(flat)
a, b = (rng.integers(40, 215, (40, 46), dtype=np.uint8).repeat(8, 0).repeat(8, 1)[y:y + 240, :360].copy() for y in (40, 40)); wall = rng.integers(40, 215, (40, 46), dtype=np.uint8).repeat(8, 0).repeat(8, 1); up = wall[40:280, :360].copy(), wall[62:302, :360].copy(); held = rng.integers(0, 255, (60, 60), dtype=np.uint8).repeat(3, 0).repeat(3, 1)
for p in (a, b, *up): p[60:, 90:270] = held   # what is held in the hand stands still in every picture, and has more edges than all the rest
check('a turn up or down is found although what is held in the hand stands still in the picture', S.V.moved(*up, True) == (0, -22), S.V.moved(*up, True)); check('and nothing is told where the rest does not go together', S.V.moved(a, b, True) == (0, 0), S.V.moved(a, b, True))
far_ = np.random.default_rng(6).integers(40, 215, (60, 45), dtype=np.uint8).repeat(8, 0).repeat(8, 1); on = far_[100:340], np.concatenate([far_[108:228], far_[206:326]]); got = S.V.nodded(*on), S.V.nodded(*on[::-1]), S.V.nodded(far_[100:340], far_[122:362])   # a step forward: what lies above the middle goes up, what lies below it down
check('in a game where the mouse walks it has not looked up or down', S.V.moved(*on, True)[1] and got == (0, 0, -22), (got, S.V.moved(*on, True)))
wide = np.random.default_rng(5).integers(40, 215, (30, 100), dtype=np.uint8).repeat(8, 0).repeat(8, 1); a, b = (wide[:, np.rint((np.arctan((np.arange(360) - 179.5) / 180) + t) * 240 + 400).astype(int)].copy() for t in (0, .2))
for p in (a, b): p[60:, 90:270] = held
got = S.V.turned(a, b, (.5,), True); check('nor does it hide a turn to the side', abs(got[0] + 180 * math.tan(.2)) < 4 and got[1] > .5, got[:2])
class Restless(Hall):   # where it looks first something moves all the time: water, a screen, somebody who walks to and fro
    def picture(s, *a):
        raw, at = Hall.picture(s, *a)
        if raw is None or len(raw) != 800 * 450 * 4: return raw, at
        q = np.frombuffer(raw, np.uint8).reshape(450, 800, 4).copy(); there = np.abs((np.arctan((np.arange(800) - 400) / s.F) + s.yaw(at) + math.pi) % (2 * math.pi) - math.pi) < .75; q[:, there] = np.random.default_rng(int(at * 1000) % 99991).integers(30, 225, (30, int(there.sum()) // 20 + 1), dtype=np.uint8).repeat(15, 0).repeat(20, 1)[:, :int(there.sum()), None]; return q.tobytes(), at
def round_(far, per, hall=Hall):
    """One whole turn in a hall that is so far away: how wrong the distance and the turn of one point of the mouse are afterwards"""
    hall = hall(per, .03); hall.F = far * 800; look = lambda after=None, secs=0: None if (q := hall.picture(0, 0, 800, 450, after, secs))[0] is None else shot(*q); v = S.V.View(look, lambda dx, dy: hall.turn(1, dx, dy), 800); v.measure(); v.circle(); return v.far / far, v.k[0] * per * far * 800, v.sure
def shot(raw, at): p = np.frombuffer(raw, np.uint8).reshape(450, 800, 4)[:, :, :3].view(S.Seen); p.at = at; return p
def rounds():
    got = [round_(*q) for q in ((.3, .0009), (.375, .0012), (.525, .002), (.3, .0015))]; yield told('once round tells exactly how far away the picture is, and how far a point of the mouse turns it', all(q[2] and abs(q[0] - 1) < .015 and abs(q[1] - 1) < .015 for q in got), [tuple(round(float(z), 3) for z in q) for q in got])
fairly(rounds)
def restless():
    hall = Restless(.0012, .03); look = lambda after=None, secs=0: None if (q := hall.picture(0, 0, 800, 450, after, secs))[0] is None else shot(*q); v = S.V.View(look, lambda dx, dy: hall.turn(1, dx, dy), 800); v.k, v.far, v.delay, v.lag, v.span = (2.78, 2.78), .375, (.01, .07), .04, (.34, .41); got = v.circle(); yield told('where something moves right before it, it looks for another place to begin the whole turn', v.sure and abs(got * .0012 / 2 / math.pi - 1) < .003, (got * .0012 / 2 / math.pi, v.sure))
fairly(restless)
def odd(n, _):   # with two of the sizes the way back seems shorter, as before a fence: there the same two pictures say the same wrong thing every time
    return (0 if abs(n) < 10 else n * (-.3 if n in (-24, -60) else -.5)), .9, {f: .9 - abs(f - .5) for f in S.V.View.FS}
v = S.V.View(None, lambda *a: [(0.0, *a)], 800); v.try_, v.stirs, v.until, v.pole = odd, 9, math.inf, False
try: v.measure_here()
except OSError: pass
check('a size that says something wrong is not tried again and again until it gives up', v.k and abs(v.k[0] / 2 - 1) < .1, v.k)
seen = {8: (-18, .32), -8: (23, .33), 34: (-27, .36), -34: (34, .34), 99: (-50, .35), -99: (63, .37), 168: (-75, .35), -168: (84, .4)}   # somebody walks on meanwhile: what was once believed there
def walks(n, _): g, c = seen.get(n, (-n / 3, .33)); return g, c, dict.fromkeys(S.V.View.FS, c)
v.try_, v.k = walks, None
try: v.measure_here()
except OSError: pass
check('what does not fit although it has hardly turned moves by itself: nothing is believed there', not v.k, v.k)
def elected(*fits): v.votes, v.votes_ = dict(zip(v.FS, fits)), 1.0; v.elect(); return v.far
check('where every distance fits nearly alike the usual one is taken', .38 < elected(.30, .31, .30, .31, .32, .33, .34) < .62, v.far); check('and a clear one stays what it is, however unusual', abs(elected(.2, .3, .4, .5, .7, .9, .7) - .75) < .03 and abs(elected(.9, .7, .5, .4, .3, .2, .1) - .28) < .03, v.far)

# people: where they are now, although the net is slow and the view goes on turning meanwhile
def begun(people, hands=None):
    """A hall in which the view has been measured already. PEOPLE as from now: [(how far to the right of where it looks, how much that changes in a second, height)]"""
    hall = Hall(.0015, .045, [], hands); s = Seer(hall, Net(hall)); s.measured(s.sight(WIN)); time.sleep(.1); t = time.perf_counter() - hall.t0; hall.people = [(hall.aims() + a - v * t, v, h) for a, v, h in people]; return hall, s
def seen():
    hall, s = begun([(.2, .25, 120)]); wrong = []; quick = []; shown = []
    def step(w, at):
        shown.append(at); goal = hall.when(0, at) + .4 * math.sin(at * 2.4); w['turn'](math.degrees(max(-.05, min(.05, goal - hall.aims())))); q = w['people'](); true = hall.spot(0, at)
        if q and true: wrong.append(abs(q[0].x - true[0])); quick.append(q[0].vx)
    play(s, step, 3); wrong = wrong[20:]; yield told(f'people() tells where somebody is in this very picture, while the view turns ({np.median(wrong) if wrong else 999:.1f} points off)', len(wrong) > max(40, .7 * (len(shown) - 20)) and np.median(wrong) < 5 and np.percentile(wrong, 90) < 14, (len(wrong), len(shown), wrong[-5:]))   # in most of the pictures that there were: a slow computer has fewer of them in three seconds
    yield told('as a thing like those of blobs, with its size', s.people_ and all(hasattr(s.people_[0], n) for n in ('x', 'y', 'w', 'h', 'top', 'vx')) and abs(s.people_[0].h - 120) < 20, s.people_)
fairly(seen)
def followed():
    hall, s = begun([(.5, .45, 110)]); off = []; there = []
    def step(w, at):
        q = w['people'](); there.append((at, len(q)))
        if q: w['aim'](q[0].x, q[0].y); off.append(at)
    play(s, step, 2.5); end = there[-1][0]; late = [abs(hall.when(0, t) - hall.yaw(t)) * 300 for t in off if t > end - 1]; yield told(f'somebody who walks is followed, and stays in the middle ({np.median(late) if late else 999:.0f} points off, 44 wide)', len(late) > 15 and np.median(late) < 14 and max(late) < 40, (len(late), late[-5:]))   # in the last second. A slow computer has fewer pictures in it, and so many of them would reach back to where he has only just been seen
    then = [n for t, n in there if t > end - 1.3]; yield told('and is not taken for the own hands, although he keeps his place in the picture', sum(1 for n in then if n) > .93 * len(then), (sum(1 for n in then if n), len(then)))
fairly(followed)

# the same by a clock of its own, whatever this computer does meanwhile: somebody walks past, and one look of the net takes so long
EYE = types.SimpleNamespace(k=(2.0, 2.0), far=.375, wide=800, box=(0, 0, 800, 450))
def passes(look, speed=.45, hold=()):
    """[how far off he was told to be, None when nobody was] for every picture from the fifth look on. HOLD: these looks take so long"""
    c = S.Crowd(EYE); where = lambda t: 400 + 300 * math.tan(-.55 + speed * t); out = []; due = None; n = 0; t = 0.0
    while -.55 + speed * t < .55:
        if due and t >= due[1]: c.saw(due[0], (0, 0), [(.8, where(due[0]) - 22, 170, 44, 110)]); due = None; n += 1
        if due is None: due = t, t + (hold[1] if hold and n % hold[0] == hold[0] - 1 else look)
        q = c.now(t, (0, 0)); n > 4 and out.append(abs(q[0].x - where(t)) if q else None); t += .02
    return out, c
for look in (.04, .12, .25, .4):
    out, c = passes(look); there = [q for q in out if q is not None]; check(f'a net that takes {1000 * look:.0f} ms for a look: he is there all the time, and where he is', len(there) == len(out) > 5 and np.median(there) < 8, (len(there), len(out), np.median(there or [999])))
out, c = passes(.04, hold=(12, .7)); there = [q for q in out if q is not None]; check('a look that is held up now and then: he does not vanish', len(there) == len(out), (len(there), len(out)))
c = S.Crowd(EYE); [c.saw(.05 * i, (0, 0), [(.8, 300, 170, 44, 110)]) for i in range(6)]; gone = [bool(c.now(.25 + .05 * i, (0, 0))) for i in range(1, 30) if c.saw(.25 + .05 * i, (0, 0), []) or 1]; check('and he who has gone is gone in less than half a second', gone[0] and not any(gone[9:]), gone)
def turned(points, shift, secs=.04): c = S.Crowd(EYE); c.saw(1.0, (0, 0), [(.8, 379, 171, 44, 110)]); c.saw(1.0 + secs, (2.0 * points, 0), [(.8, 379 - shift, 170, 44, 110)]); return len(c.mine)
check('who is followed is not the own hand: the view has turned 24 points, and he has gone 16 of them to the side', not turned(24, 16)); check('nor when it has turned far, and he has run along for a part of it', not turned(120, 50)); check('the hand is: the view has turned far, and it has hardly moved', turned(120, 6) == 1 and turned(200, 12, .2) == 1)

# for ten seconds the view goes to and fro without a pause, by the same clock: what is uncertain about each picture must not add up, or nobody is believed to be where the net has seen him any more
v = S.V.View(None, None, 800); v.k, v.far, v.lag, v.delay = (1.0, 1.0), .375, .057, (.02, .1); wall_ = rng.integers(30, 225, (12, 300), dtype=np.uint8).repeat(20, 0).repeat(20, 1); total = 0; off = []; doubts = []
for i in range(500):
    at = 1 + i * .02; true = next(q[1] for q in reversed(v.sent) if q[0] <= at - .045); x = 3000 + round(true); z = v.shown(at, wall_[:225, x:x + 480, None].repeat(3, 2)); off.append(abs(z[1] - true)); doubts.append(v.doubt); dx = round(12 * math.sin(i * .05)); v.went([(at + .004, dx, 0)])
check('while the view turns without a pause it stays certain how far it has turned', max(doubts) < 15 and max(off) < 15, (round(max(doubts), 1), round(max(off), 1), [round(q) for q in doubts[::25]]))

# places far from the middle: the picture is flat, the eye is not
WIDE = types.SimpleNamespace(k=(.9, .9), far=.376, wide=1600, box=(0, 0, 1600, 900)); f = .376 * 1600
def drawn(right, down, wide, high, looks=0.0, sure=.8):
    """The box of somebody in this direction (in radians, from straight ahead), seen by a view that looks so far to the right"""
    a = right - looks; x, y = 800 + f * math.tan(a), 450 + f * math.tan(down) / math.cos(a); w, h = wide * f / math.cos(a) ** 2, high * f / math.cos(a) / math.cos(down) ** 2; return sure, x - w / 2, y - h / 2, w, h
c = S.Crowd(WIDE); [c.saw(1 + .05 * i, (0, 0), [drawn(.77, .18, .05, .14)]) for i in range(3)]; q = c.now(1.12, (.77 * .9 * f, 0)); s_, l, t, w, h = drawn(.77, .18, .05, .14, .77)
check('who was seen at the edge is, when the view has turned to him, where he is, and as large as he is', len(q) == 1 and abs(q[0].x - l - w / 2) < 8 and abs(q[0].y - t - h / 2) < 8 and abs(q[0].h / h - 1) < .08 and abs(q[0].w / w - 1) < .1, (q, l + w / 2, t + h / 2, w, h))
c.saw(1.17, (.77 * .9 * f, 0), [drawn(.77, .18, .05, .14, .77)]); check('and he is one, not two', len(c.now(1.18, (.77 * .9 * f, 0))) == 1, c.now(1.18, (.77 * .9 * f, 0)))
import pc_live as V; sent = []; v = V.View(lambda *a: None, lambda dx, dy: sent.append((dx, dy)) or [(time.perf_counter(), dx, dy)], 1600); v.k, v.far, v.delay, v.lag = (.9, .9), .376, (0, .05), .03; p = np.zeros((90, 160, 3), np.uint8).view(S.Seen); p.at = time.perf_counter(); v.aim(583, 155, p); a = math.atan(583 / f)
check('the first turn towards somebody at the edge already ends on him', sent and abs(sum(q[0] for q in sent) - .9 * f * a) < 3 and abs(sum(q[1] for q in sent) - .9 * f * math.atan(155 * math.cos(a) / f)) < 3, (sent, .9 * f * a, .9 * f * math.atan(155 * math.cos(a) / f)))
# the own hand reaches in from below. Somebody who stands close by does as well, but the head is where the own eyes are
def there(*boxes): c = S.Crowd(WIDE); [c.saw(1 + .05 * i, (0, 0), list(boxes)) for i in range(3)]; return c.now(1.12, (0, 0))
check('the own hand with what it holds is nobody, before the view has ever turned', there((.71, 930, 560, 150, 168)) == [] and there((.6, 760, 575, 120, 153)) == []); check('somebody close by is somebody, though the feet are out of sight', len(there((.6, 500, 380, 240, 348))) == 1); check('and so is somebody far away below the middle', len(there((.6, 900, 520, 30, 80))) == 1)
check('whoever stands there with his legs apart, or behind a box, is as wide as high and somebody all the same', all(len(there(b)) == 1 for b in ((.76, 1005, 299, 100, 90), (.8, 1022, 300, 99, 98), (.71, 700, 481, 74, 60), (.79, 700, 485, 49, 45)))); check('whoever lies there is not', there((.8, 500, 480, 250, 110)) == [])
check('a pistol in the own hand is nobody, though it ends a few points above the edge of what is looked at', not any(there(b) for b in ((.71, 1000, 578, 168, 150), (.8, 1000, 575, 164, 154), (.6, 1000, 577, 164, 151), (.47, 1000, 594, 154, 135), (.53, 971, 558, 122, 166))))

# a turn of 60 degrees at a time, in small pieces as they are truly sent, and people all round: they are told where they are, or not at all
class Steps(Hall):
    def turn(s, h, dx, dy=0, secs=0):
        n = max(1, -(-max(abs(dx), abs(dy)) // 187)); out = []; x = y = 0
        for i in range(1, n + 1): out += Hall.turn(s, h, round(dx * i / n) - x, round(dy * i / n) - y); x, y = round(dx * i / n), round(dy * i / n); i < n and time.sleep(.012)
        return out
def wide():
    hall = Steps(.0011, .06); n = Net(hall); n.late = .1; s = Seer(hall, n); uneven = {}; true_ = hall.yaw; hall.yaw = lambda at: true_(at + uneven.setdefault(round(at, 3), rng.uniform(-.012, .012)))   # no game shows every turn equally late
    s.measured(s.sight(WIN)); s.view_.lag, s.view_.delay = .06, (.03, .11); time.sleep(.1); hall.people = [(hall.aims() + .1 + i * .7, 0, 100) for i in range(9)];   # how late this hall shows a turn is known here: how well that is measured is looked at above, and a slow computer finds more
    beside = []; blind = [0, 0]; last = [0]; unsure = []
    def step(w, at):
        q = w['people'](); true = [t for i in range(9) if (t := hall.spot(i, at)) and 40 < t[0] < 760]; blind[0] += bool(true) and not q; blind[1] += bool(true); sure = s.view_.doubt <= 40; sure and beside.extend(min((math.hypot(p.x - t[0], p.y - t[1]) for t in (hall.spot(i, at) for i in range(9)) if t), default=999) for p in q)
        if int(at / .7) != last[0]: last[0] = int(at / .7); w['turn'](60)
    play(s, step, 5); beside = sorted(beside[10:]); yield told('while the view turns by 60 degrees again and again people are told where they are', len(beside) > 40 and beside[int(.97 * len(beside))] < 30, (len(beside), [round(beside[int(k * (len(beside) - 1))]) for k in (.5, .9, .97, 1)] if beside else 0)); yield told('and they are not lost for long by it', blind[0] < .85 * blind[1], blind)
    def step(w, at): v = s.view_; was, n = v.doubt, len(hall.turns); v.doubt = v.wide / 10; unsure.append((w['aim'](500, 225), len(hall.turns) - n)); v.doubt = was
    unsure.clear(); play(s, step, .3); yield told('where the picture cannot tell how far the view has turned nobody is aimed at: the next one tells', len(unsure) > 3 and set(unsure) == {(999.0, 0)}, unsure[:5])
fairly(wide)

# straight ahead, wherever it looked before. And measured before the bare floor: there the picture goes round when the mouse goes to the side, and nothing moves on
class Neck(Steps):
    """One can look up and down in it, but not further than 89 degrees"""
    def pitch(s, at):
        v = s.tilt
        for t, dx, dy in list(s.turns):
            if t <= at - s.late: v = max(-1.553, min(1.553, v + dy * s.per))
        return v
    tilt = 0.0
    def picture(s, l, t, b, h, after=None, secs=0, level=0):
        raw, at = Hall.picture(s, l, t, b, h, after, secs, level)
        if raw is None or abs(s.pitch(at)) < 1.25: return raw, at
        k = 1 << level; p = np.frombuffer(raw, np.uint8).reshape(-1, len(range(l, l + b, k)), 4); turn_ = int(s.yaw(at) * 40); return p[::-1 if turn_ % 2 else 1, ::-1 if turn_ // 2 % 2 else 1].copy().tobytes(), at   # it goes round
def ahead(tilt):
    hall = Neck(.0011, .04); hall.tilt = tilt; s = Seer(hall, Net(hall)); t0 = time.perf_counter(); took = []
    def step(w, at): took.append(time.perf_counter()); (len(took) == 1 or s.view_ and not s.view_.k and len(took) % 20 == 0) and w['level']()
    play(s, step, 4.6); gaps = max(b - a for a, b in zip([t0] + took, took)); down = math.degrees(hall.pitch(9e9)); yield told(f'level() looks straight ahead, from {math.degrees(tilt):.0f} degrees down ({down:.1f}), and the program never stands still for long ({gaps:.1f} s)', s.view_.k and abs(down) < 8 and gaps < 5 and abs(s.view_.k[0] * .0011 * s.view_.far * 800 - 1) < .12, (down, gaps, s.view_.k, 1 / .0011 / 300))
for q in (0.0, 1.553, -1.2): fairly(ahead, q)

# it is on its way when the view is to be measured for the first time: everything comes nearer, and the middle does not move on
class Walker(Neck):
    """W is down until somebody lets go of it. Then it takes a moment until it stands"""
    walks = True; stood = 1e9
    def picture(s, l, t, b, h, after=None, secs=0, level=0):
        raw, at = Neck.picture(s, l, t, b, h, after, secs, level)
        if raw is None or not s.walks and at > s.stood + .15: return raw, at
        k = 1 << level; p = np.frombuffer(raw, np.uint8).reshape(-1, len(range(l, l + b, k)), 4); z = 1 + (at * 1.7) % .5; H, W = p.shape[:2]; return p[(H / 2 + (np.arange(H) - H / 2) / z).astype(int)][:, (W / 2 + (np.arange(W) - W / 2) / z).astype(int)].copy().tobytes(), at
def walking():
    hall = Walker(.0011, .04); s = Seer(hall, Net(hall)); s.stand = lambda: (setattr(hall, 'walks', False), setattr(hall, 'stood', time.perf_counter())); hall.people = [(.3, 0, 100)]; many = []
    def step(w, at):
        many.append(at); w['people']()
        if len(many) == 3: w['turn'](90)
        if len(many) == 30: w['level']()
    e = R.Eyes(2.0); play(s, step, 4.4, e); [play(s, step, 2, e) for _ in range(6) if len(many) <= 60]   # a busy computer takes longer
    yield told('before it measures how the mouse turns the view it stands still', s.view_ and s.view_.k and abs(s.view_.k[0] * .0011 * s.view_.far * 800 - 1) < .12, s.view_ and (s.view_.k, 1 / .0011 / 300)); yield told('and after level() the program goes on, and sees people again', len(many) > 60, len(many))
    hall = Walker(.0011, .04); s = Seer(hall); t0 = time.perf_counter(); got = s.measured(s.sight(WIN)); yield told('when it cannot be made to stand nothing wrong is believed', not got or abs(s.view_.k[0] * .0011 * s.view_.far * 800 - 1) < .2, (got, s.view_.k, 1 / .0011 / 300)); yield told('and it gives up in time', time.perf_counter() - t0 < 7, time.perf_counter() - t0)
fairly(walking)

# whoever stays at his place in the picture while the view turns is oneself: the own hands
def hands():
    hall, s = begun([(.1, 0, 120)], (520, 260, 60, 90)); mine = []; his = []; when = []; last = [0]
    def step(w, at):
        q = w['people'](); mine.append(len([p for p in q if abs(p.x - 550) < 12 and abs(p.y - 305) < 12])); his.append(len(q) - mine[-1]); when.append(at)
        if int(at * 2.5) != last[0]: last[0] = int(at * 2.5); w['turn'](25 if last[0] % 2 else -25)
    play(s, step, 3); i = next(i for i, t in enumerate(when) if t > when[-1] - 1.5); yield told('the own hands are nobody, once the view has turned', sum(mine[i:]) == 0, sum(mine[i:])); yield told('and he who stands there still is somebody', sum(1 for n in his[i:] if n) > .66 * len(his[i:]), his[-20:])
    hall, s = begun([], (520, 260, 60, 90)); got = []; play(s, lambda w, at: got.append(len(w['people']())), .8); yield told('as long as it has not turned nobody can know that, and they are told', got[-1] == 1, got[-5:])
fairly(hands)
class Lies(Net):
    def look(s, raw, b, h, focus=None): time.sleep(.02); return [(.8, 300, 300, 150, 60), (.7, 500, 200, 50, 120)]
def lying():
    hall = Hall(); s = Seer(hall, Lies(hall)); got = []; play(s, lambda w, at: got.append(len(w['people']())), 1.2); yield told('who lies on the floor is left out', got[-1] == 1, got[-5:])
fairly(lying)

# what is there, and what is not
hall = Hall(); s = Seer(hall); w = s.sights(WIN, R.Eyes()); check('without the net there is no word for people', 'people' not in w and 'turn' in w and 'aim' in w, list(w))
hall.taken = False; check('where the pointer is free there is nothing to turn', s.sights(WIN, R.Eyes()) == {}, s.sights(WIN, R.Eyes()))
t = s.offer(WIN); check('and the model hears nothing of it', t == '', t); hall.taken = True; t = s.offer(WIN); check('where the mouse is taken it is told what it can do there, once', 'turn(' in t and 'aim(' in t and 'people(' not in t and s.offer(WIN) == '', t)
s = Seer(hall, Net(hall)); check('and of people when the net is there', 'people(' in s.offer(WIN), '')
# words of somebody's own (pc_extra): the model hears of them once for each window, whether that has taken the mouse or not
import pathlib as P_, tempfile as T_; D_ = P_.Path(T_.mkdtemp()); (D_ / 'words').mkdir(); (D_ / 'words/dig.py').write_text('"""dig(deep)     digs down"""\ndef fits(window): return "Hall" in window.title\ndef words(world, window, eyes, say): return dict(dig=lambda deep: deep, turn=1)\n', 'utf-8')
s = Seer(hall); s.P.ROOT = D_; hall.taken = False; t = s.offer(WIN); check('a word of the own is told where the pointer is free too, and nothing of turning', 'dig(deep)     digs down' in t and 'turn(' not in t, t); check('.. once', s.offer(WIN) == '', ''); hall.taken = True; t = s.offer(WIN); check('.. and not again with the words for a view', 'turn(' in t and 'dig(' not in t, t)
s = Seer(hall); s.P.ROOT = D_; t = s.offer(WIN); check('both together where the view is there from the beginning', 'turn(' in t and 'dig(deep)' in t, t); s = Seer(hall); s.P.ROOT = D_; t = s.offer(WIN, False); check('and in a window that tells what is in it only its own ones', 'dig(deep)' in t and 'turn(' not in t, t); hall.taken = True

# only against computer players: the job has to say so, or the person
for job, ask in (('play against the computer players for two minutes', False), ('beat the bots', False), ('打五个电脑玩家', False), ('practice offline', False), ('spiele gegen die Bots', False), ('play it and win', True), ('shoot the other players', True), ('play online against people', True), ('beat the bots and the people on this server', True)):
    s = Seer(hall, Net(hall)); s.job = job
    try: s.sights(WIN, R.Eyes())['people'](); ended = False
    except S.Halt: ended = True
    check(f'{"asks" if ask else "asks nobody"}: {job}', bool(s.asked_) == ask == ended, (s.asked_, ended)); s.eyes_shut()

# nothing has moved for a while: before a wall, or nothing has begun
e = R.Eyes(); flat = np.full((100, 160, 3), 90, np.uint8); a = rng.integers(0, 255, (100, 160, 3), dtype=np.uint8); b = a.copy(); b[80:, 100:] = 5
for i in range(10): e.take(a if i % 2 else np.roll(a, 9, 1), i * .1)
check('still() is 0 while the picture moves', e.still() < .11, e.still())
for i in range(10, 30): e.take(a if i % 3 else b, i * .1)
check('and counts the seconds in which only a corner of it does', 1.7 < e.still() < 2.1, e.still())
print(f'{len(bad)} wrong' if bad else 'all right'); sys.exit(bool(bad))
