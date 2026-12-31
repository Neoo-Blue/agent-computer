"""The way the hand goes: quick, and never quite a straight line. Looked at on paper: nothing is moved or pressed on this screen."""
import math, pathlib, sys, threading, time, types; sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent)); import pc_live as V
WIN = sys.platform == 'win32'; H = __import__('pc_hands' if WIN else 'pc_hands_else')
if WIN:  # as long as Windows is the real one: the label asks it what the keys are called, and it has the pictures of all pointers
    import ctypes, pc_show
    k = ctypes.WinDLL('kernel32').GetModuleHandleW; k.restype = ctypes.c_void_p; ctypes.WinDLL('ole32'); its = k('ole32.dll'); SIGNS = [H.forbids(c) for c in (H.U.LoadCursorW(None, 32648), H.U.LoadCursorW(its, 1), H.U.LoadCursorW(its, 2), H.U.LoadCursorW(its, 3), H.U.LoadCursorW(None, 32512), None)]
bad = []
def check(what, ok, more=''): (ok or bad.append(what)); print('ok   ' if ok else 'WRONG', what, '' if ok else str(more)[:400])
def beside(p, a, b): d = math.hypot(b[0] - a[0], b[1] - a[1]); return abs((p[0] - a[0]) * (b[1] - a[1]) - (p[1] - a[1]) * (b[0] - a[0])) / d   # how far a point lies from the straight line
def along(p, a, b): d = math.hypot(b[0] - a[0], b[1] - a[1]); return ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / d

check('the keys that end a program or leave it are known: they are refused, so nobody is told to use them', [H.leads_away(c) for c in (*(('cmd+q', 'cmd+tab') if sys.platform == 'darwin' else ('alt+f4', 'alt+tab')), 'ctrl+s', 'f5')] == [True, True, False, False])

# a screen of 1920 by 1080 with one window, and a menu that hangs out of it
class Desk:
    def __init__(s): s.did = []; s.at = 0, 0; s.flags = 1; s.cur = 7; s.clip = 0, 0, 1920, 1080; s.menu = None
    def send(s, *e):
        for q in e: s.did.append((time.perf_counter(), *q)); s.at = q[1:] if q[0] == 'to' else s.at
    def under(s, x, y): l, t, r, b = s.menu or (0, 0, 0, 0); return 'menu' if l <= x < r and t <= y < b else 'window'
    def cursor(s, p): c = p._obj; c.flags, c.cur, c.x, c.y = s.flags, s.cur, *s.at; return 1
    def pos(s, p): p._obj.x, p._obj.y = s.at; return 1
    def clipped(s, p): r = p._obj; r.left, r.top, r.right, r.bottom = s.clip; return 1
    def ways(s): return [q[2:] for q in s.did if q[1] == 'to']
    def clear(s, *at): s.did.clear(); s.at = at or s.at
desk = Desk(); size = {0: 1920, 1: 1080, 76: 0, 77: 0, 78: 1920, 79: 1080, 23: 0}
U = types.SimpleNamespace(GetSystemMetrics=size.get, GetCursorInfo=desk.cursor, GetCursorPos=desk.pos, GetClipCursor=desk.clipped, GetDoubleClickTime=lambda: 0, GetForegroundWindow=lambda: 'window', GetWindowLongW=lambda *a: 0, SetForegroundWindow=lambda h: desk.send(('front', h)))
if WIN: H.U = U; H.carriers = lambda *a: {1}; H.pid = lambda h: (1, 1); H.at_rest = lambda *a: None; H.carrying = lambda its: False; H.refused = lambda: False; H.of_files = lambda *a: False
H.send = desk.send; H.move = lambda x, y: ('to', x, y); H.button = lambda b, i: ('up' if i else 'down', b); H.key = lambda k, up, l=None: ('key', k, up); H.under = desk.under; H.root = lambda h: h; H.front = lambda h, *a: h; H.is_front = lambda h: True; H.here = lambda h, x, y: None; H.inside = lambda h, x, y: False
H.settle = lambda *a: 0; H.region = lambda *a: b''; OVER = []; H.lies_open = lambda *a: not OVER; H.foreign = lambda *a: bool(OVER); H.title = H.cls = lambda h: 'News'; H.taken = lambda *a: True; H.In = lambda kind, e: ('wheel', 0)
if not WIN:  # there the file of each system is asked, and a button says itself whether it goes down
    def win(h, kind, l, t, r, b): return types.SimpleNamespace(h=h, kind=kind, x=l, y=t, w=r - l, t=b - t, title=h, cls=h)
    H.send = lambda *e: desk.send(*[('down' if q[2] else 'up', q[1]) if q[0] == 'button' else q for q in e]); H.family = H.hangs_on = lambda *a: True
    for n, f in dict(pointer=lambda: desk.at, cursor=lambda: '' if desk.flags else 'none', screen=lambda: (0, 0, 1920, 1080), cornered=lambda x, y: (x, y) == (1, 1), stack=lambda: [win('menu', 'menu', *desk.menu)] if desk.menu else [win('window', 'window', 0, 0, 1920, 1080)], win=lambda h: None, shape=lambda: None, answers=lambda *a: True, one_of_several=lambda *a: False, DOUBLE=0).items(): setattr(H.S, n, f)

# the line itself
spots = [(x, y) for x in (3, 400, 960, 1500, 1916) for y in (4, 300, 540, 900, 1075)]; pairs = [(a, b) for a in spots for b in spots if math.hypot(a[0] - b[0], a[1] - b[1]) > 15] + [((500, 500), (500 + x, 500 + y)) for x, y in ((16, 0), (0, 18), (-20, 9), (40, 40), (-70, 3))]
wrong = []
for a, b in pairs:
    f = H.bow(a, b); p = [f(i / 60) for i in range(61)]; d = math.hypot(b[0] - a[0], b[1] - a[1]); off = max(beside(q, a, b) for q in p); on = [along(q, a, b) for q in p]
    if p[0] != a or p[-1] != b or not max(1, .02 * d) <= off <= min(.1 * d + 1, 61) or any(y < x - 1.5 for x, y in zip(on, on[1:])) or any(not (0 <= x < 1920 and 0 <= y < 1080) for x, y in p): wrong.append((a, b, round(off, 1), p[::15]))
check(f'the way from anywhere to anywhere is a slight bow that ends on the spot and never leaves the screen ({len(pairs)} ways)', not wrong, wrong[:3])
check('the same places give the same way', [H.bow((9, 9), (700, 300))(i / 9) for i in range(10)] == [H.bow((9, 9), (700, 300))(i / 9) for i in range(10)])

# how it goes there
def went(a, b, do, most=.2):
    desk.clear(*a); t = time.perf_counter(); do(); secs = time.perf_counter() - t; p = desk.ways(); return p, secs
def bowed(p, a, b, least=1): return len(p) > 1 and p[-1] == b and max(beside(q, a, b) for q in p) >= least
tries = [went((200, 200), (1500, 800), lambda: H.go('window', 1500, 800)) for _ in range(5)]; p, secs = min(tries, key=lambda q: q[1])
check('a long way takes an eighth of a second at most', secs < .14, secs); check('and is a bow', bowed(p, (200, 200), (1500, 800), 20), p); gaps = [math.dist(x, y) for x, y in zip(p, p[1:])]; check('quick at first, slow where it arrives', len(gaps) > 5 and gaps[-1] < .5 * max(gaps), gaps)
p, secs = min((went((600, 600), (670, 620), lambda: H.go('window', 670, 620)) for _ in range(5)), key=lambda q: q[1]); check('a short way takes a thirtieth of a second, and is a bow as well', secs < .045 and bowed(p, (600, 600), (670, 620)), (secs, p))
p, _ = went((600, 600), (604, 602), lambda: H.go('window', 604, 602)); check('a few points are no way', p == [(604, 602)], p)
desk.menu = 900, 200, 1200, 700; p, _ = went((300, 100), (1000, 400), lambda: H.go('window', 1000, 400)); check('to an entry of a menu that hangs open it goes at once: on a way there another one would open', p == [(1000, 400)], p); desk.menu = None
desk.flags = 2; check('a pointer that only waits for the mouse to move, as on a computer that has none or after a touch, has been taken by nobody', H.loose_pointer()); p, _ = went((300, 100), (1000, 400), lambda: H.go('window', 1000, 400)); check('and it goes its way', bowed(p, (300, 100), (1000, 400), 10), p)
desk.flags = 0; check('one that a program has hidden has been taken', not H.loose_pointer()); p, _ = went((300, 100), (1000, 400), lambda: H.go('window', 1000, 400)); check('where a program has hidden the pointer there is no way, for it would turn the view with every piece', p == [(1000, 400)], p)
desk.flags, desk.cur, desk.clip = 1, 0, (0, 0, 800, 600)
if WIN: p, _ = went((300, 100), (1000, 400), lambda: H.go('window', 1000, 400)); check('nor where it keeps it to itself', p == [(1000, 400)], p)
else: p, _ = went((1, 1), (1000, 400), lambda: H.go('window', 1000, 400)); check('nor out of a corner that opens something when it is left at a slant', p == [(1000, 400)], p)
desk.clip = 0, 0, 1920, 1080; p, _ = went((300, 100), (1000, 400), lambda: H.go('window', 1000, 400)); check('while somebody types the pointer is out of sight too: then it goes its way', bowed(p, (300, 100), (1000, 400), 10), p); desk.cur = 7

# every hand that uses it
def order(): return [q[1] for q in desk.did if q[1] != 'to']
def pressed(): return next((q[2:] for i, q in enumerate(desk.did) for q in [desk.did[i - 1]] if desk.did[i][1] == 'down'), None)
for calm in (False, True): p, secs = went((200, 900), (1400, 300), lambda: H.click('window', 1400, 300, calm=calm)); check(f'a click comes along in a bow and presses on the spot{" (calm)" * calm}', bowed(p, (200, 900), (1400, 300), 10) and order() == ['down', 'up'] and pressed() == (1400, 300), (order(), pressed(), p[-3:]))
p, secs = min((went((200, 900), (1400, 300), lambda: H.tap_at('window', 1400, 300)) for _ in range(5)), key=lambda q: q[1]); down = min(q[0] for q in desk.did if q[1] == 'down') - desk.did[0][0]; check('in a game that waits for nobody it is there within a fortieth of a second, and even then not in a straight line', down < .035 and bowed(p, (200, 900), (1400, 300), 5) and pressed() == (1400, 300), (down, p))
p, _ = went((200, 900), (1400, 300), lambda: H.wheel('window', 1400, 300, -3)); check('the wheel is turned where the hand has gone', bowed(p, (200, 900), (1400, 300), 10) and order() == ['wheel'], (p, order()))
p, _ = went((200, 900), (1400, 300), lambda: H.glide(1400, 300)); check('pointing at something', bowed(p, (200, 900), (1400, 300), 10), p)
p, _ = went(desk.at, (1300, 420), lambda: H.click('window', 1300, 420)); check('what has come up while it was pointed at closes when the pointer leaves it: the click behind it goes there at once', set(p) == {(1300, 420)}, p)
p, _ = went(desk.at, (300, 420), lambda: H.click('window', 300, 420)); check('and the next one goes its way again', bowed(p, (1300, 420), (300, 420), 10), p)
H.click('window', 1400, 300); p, _ = went(desk.at, (300, 420), lambda: H.click('window', 300, 420)); check('also from where something was pointed at some time ago', bowed(p, (1400, 300), (300, 420), 10), p)
H.glide(1400, 300); H.click('window', 1400, 300); p, _ = went(desk.at, (1300, 420), lambda: H.click('window', 1300, 420)); check('but not when it was only clicked where it was pointed at', set(p) == {(1300, 420)}, p)
if WIN:  # the last look before the button goes down
    U.IsWindowVisible = lambda h: h != 'menu' or bool(desk.menu); r = []
    for menu, on in (((1200, 380, 1500, 700), 'menu'), (None, 'menu'), (None, None)):
        desk.menu = menu; desk.clear(1250, 500)
        try: H.click('window', 1300, 420, on=on); r.append(order())
        except Exception as e: r.append((getattr(e, 'code', repr(e)), getattr(e, 'sent', None), order()))
    desk.menu = None; check('an entry of a menu is pressed only while that menu is there: what lies below it would get the click', r == [['down', 'up'], ('STALE_REF', False, []), ['down', 'up']], r)
p, _ = went((200, 900), (1400, 300), lambda: H.carry('window', (500, 500), 'window', (1100, 520))); n = next(i for i, q in enumerate(desk.did) if q[1] == 'down'); a = [q[2:] for q in desk.did[:n] if q[1] == 'to']; b = [q[2:] for q in desk.did[n:] if q[1] == 'to']
check('to what is carried away it goes in a bow', bowed(a, (200, 900), (500, 500), 8) and a[-1] == (500, 500), a); off = max(beside(q, (506, 506), (1100, 520)) for q in b); check('and carries it in a bow of a few points: whoever leaves the row with it takes it out of there', 2 <= off <= 9 and b[-1] == (1100, 520) and order() == ['down', 'up'], (off, b[-3:]))
if WIN:  # Windows says when it truly has something in its hand, and the place says whether it takes it: the button waits for both
    def carried(takes=0., says=0., ends=0., files=False, far=False, sure=lambda: True, hold=(), works=None, idle=True):  # so many seconds after the button went down the program has it in its hand, and so many after that the place says yes. None: never. WORKS: is it at work so many seconds after that? None: nobody can tell. IDLE: before that it had nothing to do
        down = lambda k: next((q[0] for q in desk.did if q[1] == k), None); t = lambda k: time.perf_counter() - down(k); up = lambda: down('up') is not None
        has = lambda: takes is not None and down('down') is not None and t('down') >= takes and not (up() and t('up') >= ends); H.carrying = lambda its: has(); H.refused = lambda: has() and (says is None or t('down') < takes + says); H.of_files = lambda *a: files; desk.clear(500, 500); x = None; a, b = (500, 500), (1100, 520)
        if works: H.at_rest = lambda *a: idle and not (down('down') and works(t('down')))
        try: x = H.carry('window', a, 'other' if far else 'window', b, 'left', hold, sure=sure)
        except H.Fail as e: x = e.code
        finally: H.at_rest = lambda *a: None; H.carrying = lambda its: False; H.refused = lambda: False; H.of_files = lambda *a: False
        at = {}; [at.setdefault(' '.join(map(str, q[1:])), round(q[0] - (down('down') or q[0]), 2)) for q in desk.did if q[1] != 'to']; leaves = next((round(q[0] - down('down'), 2) for q in desk.did if q[1] == 'to' and down('down') and q[0] > down('down') and math.dist(q[2:], a) > 20), None); return x, leaves, at
    x, leaves, at = carried(1., files=True); check('several files that the Explorer needs a second to take: only then the hand leaves with them', x is True and 1 <= leaves < 1.3 and at['up left'] > 1.5, (x, leaves, at)); quick = carried(.1, files=True); check('and where they are taken at once nothing is waited for', quick[0] is True and quick[2]['up left'] < 1.2, quick)
    x, leaves, at = carried(None, files=True); check('files that are never taken: it says so, goes back with escape and has not carried anything about', (x, leaves) == ('NOT_TAKEN', None) and 3 <= at['key 27 0'] <= at['up left'] < 3.6, (x, leaves, at))
    x, leaves, at = carried(1.1, far=True); check('another program that begins late: the button stays down until it has begun', x is True and at['up left'] >= 1.1, (x, at)); x, leaves, at = carried(None, far=True); check('one that never tells, as for a page of a browser that is carried over: not for longer than a second there', x is True and 1.2 < at['up left'] < 1.9, (x, at))
    x, leaves, at = carried(None); check('and inside of one window not at all', x is True and at['up left'] < .95, (x, at))
    x, leaves, at = carried(.1, says=1.2); check('the place is slow to say that it takes it: the button waits', x is True and at['up left'] >= 1.3, (x, at)); x, leaves, at = carried(.1, says=None); check('a place that takes nothing is told', x is False and at['up left'] < 2.4, (x, at))
    x, leaves, at = carried(.1, ends=.4, hold=('ctrl',)); check('ctrl stays down until the program has dealt with it: a copy would become a move', x is True and at[f"key {H.HELD['ctrl']} 1"] - at['up left'] > .38, (x, at)); x, leaves, at = carried(.1, ends=9, hold=('ctrl',)); check('but not for ever', 1.9 < at[f"key {H.HELD['ctrl']} 1"] - at['up left'] < 2.4, at)
    comes = threading.Timer(.75, lambda: OVER.append(1)); comes.start(); x, leaves, at = carried(.1, says=None); OVER.clear(); check('a window of another program comes up over the place while it is held there: it goes back with escape, and is not let go over that one', x == 'COVERED' and .7 < at['key 27 0'] <= at['up left'] < 1.1, (x, at))
    x, leaves, at = carried(1.1, works=lambda s: s < 1.1); check('a program that is busy when the button goes down, and answers all the same: the hand leaves only when it has dealt with that', x is True and 1.1 <= leaves < 1.4, (x, leaves, at)); x, leaves, at = carried(None, works=lambda s: s < .8); check('also one that carries by itself, so that Windows knows nothing of it', x is True and .8 <= leaves < 1.1, (x, leaves, at))
    x, leaves, at = carried(None, hold=('ctrl',), works=lambda s: True); check('one that never comes to rest again: three seconds at most, and the keys two more', x is True and 3 <= leaves < 3.5 and 1.9 < at[f"key {H.HELD['ctrl']} 1"] - at['up left'] < 2.5, (x, leaves, at)); x, leaves, at = carried(None, works=lambda s: True, idle=False); check('and one that never looked as if it had nothing to do is not waited for', x is True and leaves < .4 and at['up left'] < .95, (x, leaves, at))
    late_ = lambda *comes: ([q.start() for q in comes], carried(None, works=lambda s: .4 < s < 1.5, hold=('ctrl',)), OVER.clear())[1]; x, leaves, at = late_(); check('a program that is busy when the button comes up: the keys stay down until it has seen that', x is True and at['up left'] < 1.1 and 1.45 < at[f"key {H.HELD['ctrl']} 1"] < 1.8, (x, at))
    x, leaves, at = late_(threading.Timer(1.2, lambda: OVER.append(1))); check('and a window that comes up over the place before it has: that is told', x == 'COVERED' and at['up left'] < 1.1 and 'key 27 0' not in at, (x, at))
    threading.Timer(.75, lambda: OVER.append(1)).start(); x, leaves, at = carried(.1, says=None, hold=('ctrl',)); OVER.clear(); check('with ctrl held it is let go before the escape: both together open the Start menu, and what comes next would go in there', x == 'COVERED' and at[f"key {H.HELD['ctrl']} 1"] <= at['key 27 0'] and sum(q[1:3] == ('key', H.HELD['ctrl']) for q in desk.did) == 2, (x, at))
    threads_ = H.carriers; H.carriers = lambda *a: (OVER.append(1), {1})[1]; x, leaves, at = carried(.1); OVER.clear(); H.carriers = threads_; check('a window comes up over the thing itself in the last moment before the button: it is not pressed in that one', (x, 'down left' in at, 'key 27 0' in at) == ('NOT_TAKEN', False, False), (x, at))
    desk.clear(1300, 420); OVER.append(1)
    try: H.click('window', 1300, 420, hold=('ctrl',)); x = 'ok'
    except H.Fail as e: x = e.code, e.sent
    OVER.clear(); check('nor with ctrl held, and that is let go again', (x, [q[1:] for q in desk.did if q[1] != 'to']) == (('COVERED', False), [('key', H.HELD['ctrl'], 0), ('key', H.HELD['ctrl'], 1)]), (x, order()))
    asks_, sees_ = [], H.foreign; H.foreign = lambda *a: (asks_.append(time.perf_counter()), sees_(*a))[1]; carried(.1); H.foreign = sees_; up_ = next(q[0] for q in desk.did if q[1] == 'up'); last_ = up_ - max(t for t in asks_ if t <= up_); check('whether another window lies over the place is asked right before the button is let go, and once more after that', last_ < .012 and asks_[-1] > up_, (last_, asks_[-1] - up_))
    real_ = H.is_front; H.is_front = lambda h: not OVER; threading.Timer(.75, lambda: OVER.append(1)).start(); x, leaves, at = carried(.1, says=None); OVER.clear(); H.is_front = real_; check('the escape that takes it back goes to the program that carries it, not to the window that has come up', x == 'COVERED' and at.get('front window', 9) <= at['key 27 0'], (x, at))
    check('the sign for a place that takes nothing: that of Windows 11 and that of Windows 10, and neither an arrow nor the signs for moving and copying', SIGNS == [True, True, False, False, False, False], SIGNS)
    x, leaves, at = carried(.1, files=True, sure=lambda: False); check('a list that has moved just now: nothing is pressed', (x, at) == ('MOVED', {}), (x, at))
p, _ = went((200, 900), (1400, 300), lambda: H.pull('window', (500, 500), (900, 800))); n = next(i for i, q in enumerate(desk.did) if q[1] == 'down'); a = [q[2:] for q in desk.did[:n] if q[1] == 'to']; b = [q[2:] for q in desk.did[n:] if q[1] == 'to']
check('to where a line begins it goes in a bow', bowed(a, (200, 900), (500, 500), 8), a); check('the line itself is as straight as it was asked for', max(beside(q, (500, 500), (900, 800)) for q in b) < 1.5, b)
p, _ = went((400, 400), (1200, 500), lambda: H.follow(1200, 500)); check('what a small program points at is reached in a bow', bowed(p, (400, 400), (1200, 500), 5), p); p, secs = went((400, 400), (430, 405), lambda: H.follow(430, 405)); check('and followed without any delay', p == [(430, 405)] and secs < .01, (p, secs))
flags = iter([0, 0, 0, 1, 1, 1, 1, 1]); shows, H.pointer_shows = H.pointer_shows, lambda: bool(next(flags, 1)); desk.clear(1000, 500); H.wake_pointer(1000, 500); H.pointer_shows = shows; p = desk.ways(); check('and so is a pointer woken that a film has hidden', len(p) > 7 and p[-1] == (1000, 500) and max(beside(q, p[0], p[-1]) for q in p) >= 3 and math.dist(p[0], p[-1]) > 100, p)

# the pointer that is drawn for the person: Windows only, elsewhere it is made in another way
if WIN:
    import pc_show as S
    def shown(ways, start=(300, 300)):
        q = S.Pointer.__new__(S.Pointer); q.x, q.y = start; q.way = S.collections.deque(); q.leg = None; q.up = False; q.used = time.monotonic(); q.rung = 0; seen = []; q.show = lambda alpha: seen.append((q.x, q.y)) or 0; q.told(ways, True); end = time.monotonic() + 1
        while (q.way or q.leg) and time.monotonic() < end: q.step(); time.sleep(.004)
        return seen
    p = shown([(380, 310)]); check('the drawn pointer goes in a bow, on short ways too', max(beside(q, (300, 300), (380, 310)) for q in p) >= 2 and math.dist(p[-1], (380, 310)) < .1, p[-2:])
    p = shown([(500, 300), (700, 300), (900, 300)]); check('and along a line that has been drawn as it was drawn', max(abs(y - 300) for x, y in p if x >= 500) < .5 and max(abs(y - 300) for x, y in p if x < 500) >= 4, p[-3:])

else:  # where the mouse belongs to the window that the pointer is over, it has to be over the one that is to turn
    real = H.S, H.steady, H.send, H.time.sleep, H.inside; at = [5, 5]; went_ = []
    def sent_(e): went_.append(e); at[:] = e[1:] if e[0] != 'by' else at
    H.S = types.SimpleNamespace(WAYLAND=True, pointer=lambda: tuple(at), win=lambda h: types.SimpleNamespace(box=(100, 100, 800, 600))); H.steady, H.send, H.time.sleep, H.inside = (lambda h: None), sent_, (lambda s: None), lambda h, x, y: 100 <= x < 900; H.turn(1, 90); H.turn(1, 90); H.S.WAYLAND = False; at[:] = 5, 5; H.turn(1, 90); H.S, H.steady, H.send, H.time.sleep, H.inside = real
    check('on Wayland the pointer goes into the window before that is turned, once, and elsewhere it stays where it is', [e[0] == 'by' or e[1:] for e in went_] == [(500, 400), True, True, True], went_)

# what the orders call a key the hands can press, by every name
import pc_orders as O
if WIN: U.VkKeyScanExW = lambda c, l: {'+': 0x1BB, '=': 0xBB, '-': 0xBD, ',': 0xBC, '.': 0xBE, '/': 0xBF, '`': 0xC0, '\\': 0xDC, ';': 0xBA, "'": 0xDE, '[': 0xDB, ']': 0xDD}.get(c, ord(c.upper()) if c.isascii() and c.isalnum() else -1)
else: codes = H.S.code, H.S.layout; known = getattr(H.S, 'SIGN', None) or H.S.CODES; H.S.code = known.get; H.S.layout = lambda c, plain=False: (c, 0, 0)
combo = (lambda c: H.combo(c, 0)) if WIN else H.combo; lacks = [] if WIN or not O.MAC else ['f21', 'f22', 'f23', 'f24', 'mediastop', 'stoptrack']; no = [k for k in sorted(O.KEYS | set(O.SAME)) if k != 'meta' and combo(O.chord(k)) is None]; check('every key that an order can name is one that can be pressed, but for those that a Mac does not have', no == lacks, no)
check('cmd is the ctrl of this keyboard, on a Mac it is itself', combo('cmd+a') == combo('command+a') == combo('ctrl+a') is not None and combo('cmd+a') != combo('shift+a'), (combo('cmd+a'), combo('ctrl+a'))); check('and a name that nobody knows is none', combo('banana+a') is None)
if not WIN: H.S.code, H.S.layout = codes

# turning a view
sent = []; v = V.View(None, lambda dx, dy: sent.append((dx, dy)) or [(time.perf_counter(), dx, dy)], 1000); wrong = []
for dx, dy in [(x, y) for x in (0, 1, -7, 39, 60, -130, 188, -700, 2711, 16000) for y in (0, 3, -45, 200, -900)]:
    if not dx and not dy: continue
    sent.clear(); was = v.sent[-1][1:]; v.swing(dx, dy); x = y = 0; path = [(0, 0)]
    for a, b in sent: x += a; y += b; path.append((x, y))
    d = math.hypot(dx, dy); off = max(beside(q, (0, 0), (dx, dy)) for q in path)
    if (x, y) != (dx, dy) or (v.sent[-1][1] - was[0], v.sent[-1][2] - was[1]) != (dx, dy) or d >= 40 and not max(1, min(.03 * d, 140)) <= off <= min(.06 * d, 150) + 1 or any(math.hypot(*q) > 200 for q in sent) or len(sent) > 3 + d / 170: wrong.append(((dx, dy), round(off, 1), sent[:4]))
check('a turn adds up to exactly as much as it was meant to be, in a slight bow', not wrong, wrong[:3])
sent.clear(); v.swing(300, 0); check('to the side it goes a little up on the way, as the wrist does', sum(b for a, b in sent[:len(sent) // 2]) < 0, sent); sent.clear(); v.swing(-300, 0); check('to the left as well', sum(b for a, b in sent[:len(sent) // 2]) < 0, sent)
sent.clear(); v.turn(300, 0); check('while the view is being measured it turns straight, in one go', sent == [(300, 0)], sent)

if WIN:  # what is told when something lies over a window, or stays in front of it. A copy of its own, whose front() and here() are the true ones
    import importlib.util; s_ = importlib.util.spec_from_file_location('hands_2', H.__file__); G = importlib.util.module_from_spec(s_); s_.loader.exec_module(G); signs = [0]; names = {1: 'Letter - Word', 7: ''}
    G.U = types.SimpleNamespace(FindWindowW=lambda c, t: signs[0] if c == 'Shell_OOBEProxy' else 0, IsWindowVisible=lambda h: True, IsWindow=lambda h: True, IsWindowEnabled=lambda h: True, IsIconic=lambda h: False, GetForegroundWindow=lambda: 7, GetWindowLongW=lambda *a: 8)
    G.root = lambda h: h; G.under = lambda x, y: 7; G.family = lambda a, b: a == b; G.title = names.get; G.pid = lambda h: (5, 6); G.file_of = lambda p: 'C:\\Windows\\OpenWith.exe'; G.cls = lambda h: 'Some'; G.COVER[0] = lambda f: None; G.QUESTION[0] = lambda f: False; G.stuck = G.above = G.yours = G.is_front = lambda *a: False; G.polite = lambda: None
    def said(f, *a):
        try: return f(*a)
        except G.Fail as e: return str(e)
    r = said(G.here, 1, 5, 5), said(G.front, 1, -1); check('a window without a title is called like its program', '"OpenWith.exe" lies over "Letter - Word"' in r[0] and '"OpenWith.exe" stays there' in r[1] and 'asks the person' not in r[0] + r[1], r)
    signs[0] = 7; r = said(G.here, 1, 5, 5), said(G.front, 1, -1); check('the pages of the first sign-in are for the person: that is said, and not tried again and again', all('Windows itself asks the person something there' in x for x in r), r)
    pressed = []; G.U.AttachThreadInput = G.U.BringWindowToTop = G.U.SetForegroundWindow = lambda *a: 0; G.send = lambda *e: pressed.append([(x.u.k.vk, x.u.k.flags & 2) for x in e if x.type == 1]); signs[0] = 0; said(G.front, 1, .3); taps = [q for q in pressed if (0x12, 0) in q]
    check('Alt is never tapped alone: it would go into the menu of a window that has come to the front meanwhile, and take the cursor out of its text', taps and all(q.index((0x12, 2)) > q.index((0x12, 0)) + 1 for q in taps), pressed)
print(f'{len(bad)} wrong' if bad else 'all right'); sys.exit(1 if bad else 0)
