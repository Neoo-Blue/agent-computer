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
    def spot(s, i, at): d = (s.when(i, at) - s.yaw(at) + math.pi) % (2 * math.pi) - math.pi; h = s.people[i][2]; return (s.W / 2 + s.F * math.tan(d), s.H / 2 - s.F * math.tan(s.pitch(at)) + .3 * h, .4 * h, h) if abs(d) < 1.1 else None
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
    pages = {}; hits = 0; job = 'play against the computer players'
    def __init__(s, hall, net=None): s.hall = hall; s.raw = {'w-1': dict(id='w-1', hwnd=1, title='Hall')}; s.asked_ = []; s.H = types.SimpleNamespace(turn=hall.turn, is_front=lambda h: True, loose_pointer=lambda: not hall.taken, camera=lambda: types.SimpleNamespace(take=hall.picture), U=types.SimpleNamespace(), DOWN={}); s.P = types.SimpleNamespace(ROOT=pathlib.Path('nowhere')); s.net = net and (lambda: net)
    def scale(s, w): return 1.0
    def level(s, w): return 1
    def want(s, question, yes, instead, w=None): s.asked_.append(question); raise S.Halt('no')
WIN = types.SimpleNamespace(id='w-1', box=(0, 0, 800, 450), title='Hall')
def play(seer, step, secs, eyes=None):
    """Runs STEP(words) on every picture for SECS, as a small program would be run."""
    e = eyes or R.Eyes(2.0); last = None; end = time.perf_counter() + secs; n = 0
    while time.perf_counter() < end:
        raw, at = seer.hall.picture(0, 0, 800, 450, last, .05, 1)
        if raw is None: continue
        last = at; e.take(np.frombuffer(raw, np.uint8).reshape(225, 400, 4)[:, :, 2::-1], at); step(seer.sights(WIN, e), at); n += 1
    return n

# turning and aiming, with nothing told about how far the mouse turns the view or how late that shows
for per, late in ((.0012, .03), (.004, .08)):
    hall = Hall(per, late); s = Seer(hall); went = []
    play(s, lambda w, at: went or (w['turn'](90), went.append(1)), 3.2); check(f'turn(90) is a quarter of the way round, whatever the mouse does there ({math.degrees(hall.aims()):.0f} degrees)', abs(math.degrees(hall.aims()) - 90) < 9, hall.aims())
    hall = Hall(per, late, [(.6, 0, 120)]); s = Seer(hall); off = []
    play(s, lambda w, at: (q := hall.spot(0, at)) and off.append(w['aim'](q[0], q[1])), 3.4); check(f'aim brings a place to the middle and keeps it there', abs(hall.aims() - .6) * 300 < 6 and off[-1] < 6, (hall.aims(), off[-3:]))

# people: where they are now, although the net is slow and the view goes on turning meanwhile
def begun(people, hands=None):
    """A hall in which the view has been measured already. PEOPLE as from now: [(how far to the right of where it looks, how much that changes in a second, height)]"""
    hall = Hall(.0015, .045, [], hands); s = Seer(hall, Net(hall)); s.measured(s.sight(WIN)); time.sleep(.1); t = time.perf_counter() - hall.t0; hall.people = [(hall.aims() + a - v * t, v, h) for a, v, h in people]; return hall, s
hall, s = begun([(.2, .25, 120)]); wrong = []; quick = []
def step(w, at):
    goal = hall.when(0, at) + .4 * math.sin(at * 2.4); w['turn'](math.degrees(max(-.05, min(.05, goal - hall.aims())))); q = w['people'](); true = hall.spot(0, at)
    if q and true: wrong.append(abs(q[0].x - true[0])); quick.append(q[0].vx)
play(s, step, 3); wrong = wrong[20:]; check(f'people() tells where somebody is in this very picture, while the view turns ({np.median(wrong) if wrong else 999:.1f} points off)', len(wrong) > 90 and np.median(wrong) < 5 and np.percentile(wrong, 90) < 14, (len(wrong), wrong[-5:]))
check('as a thing like those of blobs, with its size', s.people_ and all(hasattr(s.people_[0], n) for n in ('x', 'y', 'w', 'h', 'top', 'vx')) and abs(s.people_[0].h - 120) < 20, s.people_)
hall, s = begun([(.5, .45, 110)]); off = []; there = []
def step(w, at):
    q = w['people'](); there.append(len(q))
    if q: w['aim'](q[0].x, q[0].y); off.append(at)
play(s, step, 2.5); late = [abs(hall.when(0, t) - hall.yaw(t)) * 300 for t in off[-60:]]; check(f'somebody who walks is followed, and stays in the middle ({np.median(late) if late else 999:.0f} points off, 44 wide)', len(late) == 60 and np.median(late) < 14 and max(late) < 40, late[-5:])
check('and is not taken for the own hands, although he keeps his place in the picture', sum(1 for n in there[-80:] if n) > 75, sum(1 for n in there[-80:] if n))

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

# whoever stays at his place in the picture while the view turns is oneself: the own hands
hall, s = begun([(.1, 0, 120)], (520, 260, 60, 90)); mine = []; his = []; last = [0]
def step(w, at):
    q = w['people'](); mine.append(len([p for p in q if abs(p.x - 550) < 12 and abs(p.y - 305) < 12])); his.append(len(q) - mine[-1])
    if int(at * 2.5) != last[0]: last[0] = int(at * 2.5); w['turn'](25 if last[0] % 2 else -25)
play(s, step, 3); check('the own hands are nobody, once the view has turned', sum(mine[-90:]) == 0, sum(mine[-90:])); check('and he who stands there still is somebody', sum(1 for n in his[-90:] if n) > 60, his[-20:])
hall, s = begun([], (520, 260, 60, 90)); got = []; play(s, lambda w, at: got.append(len(w['people']())), .8); check('as long as it has not turned nobody can know that, and they are told', got[-1] == 1, got[-5:])
class Lies(Net):
    def look(s, raw, b, h, focus=None): time.sleep(.02); return [(.8, 300, 300, 150, 60), (.7, 500, 200, 50, 120)]
hall = Hall(); s = Seer(hall, Lies(hall)); got = []; play(s, lambda w, at: got.append(len(w['people']())), 1.2); check('who lies on the floor is left out', got[-1] == 1, got[-5:])

# what is there, and what is not
hall = Hall(); s = Seer(hall); w = s.sights(WIN, R.Eyes()); check('without the net there is no word for people', 'people' not in w and 'turn' in w and 'aim' in w, list(w))
hall.taken = False; check('where the pointer is free there is nothing to turn', s.sights(WIN, R.Eyes()) == {}, s.sights(WIN, R.Eyes()))
t = s.offer(WIN); check('and the model hears nothing of it', t == '', t); hall.taken = True; t = s.offer(WIN); check('where the mouse is taken it is told what it can do there, once', 'turn(' in t and 'aim(' in t and 'people(' not in t and s.offer(WIN) == '', t)
s = Seer(hall, Net(hall)); check('and of people when the net is there', 'people(' in s.offer(WIN), '')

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
