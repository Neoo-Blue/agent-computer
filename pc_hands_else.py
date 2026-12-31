"""The hands of pc on Linux and Mac: what pc_hands.py is on Windows, under the same names, so that pc.py needs to know nothing of the difference.
Below it lies one file for each system (pc_linux.py, pc_mac.py) with the few things that are really different. Nothing is sent before it is proven that the right window is in front and lies under the pointer.
What moves the mouse and holds keys is the same as in pc_hands.py, line by line: whoever changes it there changes it here."""
import atexit, collections, ctypes as C, ctypes.wintypes as W, math, os, re, shlex, shutil, signal, subprocess, sys, threading, time
if sys.platform == 'darwin': import pc_mac as S
else: import pc_linux as S

class Fail(Exception):  # sent: whether anything had already reached the program. pc puts its own in this place
    def __init__(s, text, code='ACTION_FAILED', sent=False): super().__init__(text); s.code, s.sent = code, sent
H = C.c_void_p; MAC = S.NAME == 'mac'

# ---- what pc.py asks Windows itself, answered here
class U:
    IsWindow = staticmethod(lambda h: S.there(h)); IsWindowVisible = staticmethod(lambda h: S.shown(h)); IsIconic = staticmethod(lambda h: S.small(h)); IsZoomed = staticmethod(lambda h: S.big(h)); GetForegroundWindow = staticmethod(lambda: S.front()); GetDpiForWindow = staticmethod(lambda h: S.DPI)
    GetClipboardSequenceNumber = staticmethod(lambda: S.number()); GetSystemMetrics = staticmethod(lambda i: S.screen()[{76: 0, 77: 1, 78: 2, 79: 3, 0: 2, 1: 3}[i]]); SetForegroundWindow = staticmethod(lambda h: S.bring(h)); GetDesktopWindow = staticmethod(lambda: next((s.h for s in S.stack() if s.kind == 'desktop'), 0))
    @staticmethod
    def IsWindowEnabled(h): return not dialog_over(h)
    @staticmethod
    def FindWindowExW(up, after, c, _):
        if c == 'SHELLDLL_DefView': return up  # the desktop itself, on which the symbols lie
        row = [s.h for s in S.stack() if class_of(s) == c] if not up else []; return next(iter(row[row.index(after) + 1:] if after in row else row), None)
    @staticmethod
    def GetWindow(h, what): return S.owner(h) if what == 4 else 0
    @staticmethod
    def GetShellWindow(): return next((s.h for s in S.stack() if s.kind in ('desktop', 'dock')), 0)
    @staticmethod
    def GetWindowLongW(h, what):  # only what pc looks at: has it a title bar, can it be made as large as the screen, is it a tool
        s = S.win(h)
        if not s: return 0
        return (0xC80000 | (0 if s.fixed or s.modal else 0x70000)) if what == -16 and s.kind in ('window', 'dialog') else 0x80 if what == -20 and s.kind == 'tool' else 0
    @staticmethod
    def PostMessageW(h, m, a, b): S.shut(h) if m == 16 or m == 0x112 and a == 0xF060 else None; return True
    @staticmethod
    def ShowWindowAsync(h, how): S.show(h, {3: 'big', 6: 'small', 2: 'small'}.get(how, 'back')); return True
    @staticmethod
    def GetCursorPos(p): p._obj.x, p._obj.y = S.pointer(); return True
    @staticmethod
    def GetClientRect(h, p): q = core(getattr(h, 'value', h)); p._obj.right, p._obj.bottom = q[2:]; return bool(q[2])
    @staticmethod
    def ClientToScreen(h, p): q = core(getattr(h, 'value', h)); p._obj.x, p._obj.y = p._obj.x + q[0], p._obj.y + q[1]; return bool(q[2])
class K:
    @staticmethod
    def GetLocaleInfoW(_, what, b, n):  # how dates are written here, and what stands for morning and afternoon
        import locale
        try: was = locale.setlocale(locale.LC_TIME); locale.setlocale(locale.LC_TIME, ''); t = time.strftime('%x', (2033, 11, 22, 13, 0, 0, 1, 326, 0)) if what == 0x1F else time.strftime('%p', (2033, 1, 1, 9 if what == 0x28 else 15, 0, 0, 0, 1, 0)); locale.setlocale(locale.LC_TIME, was)
        except locale.Error: t = '11/22/33' if what == 0x1F else 'AM' if what == 0x28 else 'PM'
        b.value = (t.replace('22', 'dd').replace('2033', 'yyyy').replace('33', 'yy').replace('11', 'MM') if what == 0x1F else t)[:n - 1]; return len(b.value)
    @staticmethod
    def CloseHandle(_): return True

# ---- sending
OURS = [0]; LAST = [0]  # when the last input was sent, by the clock that never goes back and by that of pc
def send(*e):
    if not e: return
    if locked(): end = time.monotonic() + 3; [time.sleep(.1) for _ in iter(lambda: locked() and time.monotonic() < end, False)]
    if locked(): raise Fail('nothing was sent: the screen is locked', 'PERM_DENIED')
    S.send(e); OURS[0] = time.monotonic(); LAST[0] = time.time()
def ours(): return time.monotonic() - S.idle() - OURS[0] < .03  # was the last key or mouse click made here?
BY_HAND = collections.deque(maxlen=400); EAR = [None, lambda: False]  # (when, how much) of what did not come from here; the thread that listens, and whether that is still needed
def hear(needed):  # only that something was done is kept, never which key
    EAR[1] = needed; BY_HAND.clear()
    if not (EAR[0] and EAR[0].is_alive()): EAR[0] = S.by_hand(lambda n: BY_HAND.append((time.monotonic(), n)), lambda: EAR[1]())
def by_hand(secs=1.0, bare=True): now = time.monotonic(); return sum(n for t, n in list(BY_HAND) if now - t < secs) >= 80  # a push against the table is not yet a person who wants the mouse
BUSY = [None]
def yours(): return False  # taking over with a shortcut that stands on the screen is there on Windows only so far
def hand_over(on): pass
def got_back(): pass
def polite(secs=2.5):  # somebody is typing: what they type next must not land in the window that is about to come up, so wait for a pause. Moving the mouse does not count
    end = time.monotonic() + secs; was = S.pointer()
    while time.monotonic() < end:
        if ours() or S.idle() > .45 or S.pointer() != was: return
        time.sleep(.03)
LOCK = [0.0, False]
def locked():  # asked at most twice in a second
    if time.monotonic() - LOCK[0] > .5: LOCK[:] = time.monotonic(), S.locked()
    return LOCK[1]

# ---- windows. Their kinds have the names that Windows has for them: pc.py knows a dialog, a browser or the desktop by these
CHROMIUM = {'chrome', 'chromium', 'brave', 'msedge', 'vivaldi', 'opera', 'code', 'codium', 'slack', 'discord', 'obsidian', 'signal', 'signal-desktop', 'teams', 'spotify', 'electron', 'google chrome', 'microsoft edge', 'brave browser', 'visual studio code', 'arc'}
FILES = {'nautilus', 'thunar', 'nemo', 'dolphin', 'caja', 'pcmanfm', 'pcmanfm-qt', 'finder', 'files'}; CLS = {}; S.KNOWN.append(CLS)
def drawn_by_chromium(p):  # every program that brings a browser of its own along has this file beside it, or in its frameworks
    d = os.path.dirname(S.file(p) or ''); return bool(d) and any(os.path.exists(os.path.join(d, x)) for x in ('chrome_100_percent.pak', 'resources.pak', '../Frameworks/Electron Framework.framework'))
def class_of(s):
    if s.kind in ('dock', 'desktop', 'dialog', 'menu', 'hint'): return {'dock': 'Shell_TrayWnd', 'desktop': 'Progman', 'dialog': '#32770', 'menu': '#32768', 'hint': 'tooltips_class32'}[s.kind]
    a = s.app.lower(); return 'Chrome_WidgetWin_1' if a in CHROMIUM or drawn_by_chromium(s.pid) else 'MozillaWindowClass' if a in ('firefox', 'thunderbird', 'librewolf', 'zen') else 'CabinetWClass' if a in FILES else s.cls or a
def cls(h):
    if h in CLS: return CLS[h]
    s = S.win(h) if h else None
    if not s: return ''
    len(CLS) > 500 and CLS.clear(); c = class_of(s)
    if s.cls: CLS[h] = c
    return c
def title(h): return S.title(h) if h and cls(h) not in ('#32768', 'tooltips_class32') else ''  # a menu and an explanation have none: it would be the name of the program
def pid(h): p = S.pid(h) if h else 0; return p, p
def root(h): return h or None
def frame(h): s = S.win(h); return s.box if s else (0, 0, 0, 0)  # what can be seen of the window
def core(h): return S.core(h) or (0, 0, 0, 0) if hasattr(S, 'core') else frame(h)  # the same without its title and its edges
def grow(h):  # makes a window as large as the screen. What it was before, to put it back; None when it is large already or cannot be
    s = S.win(h); W_ = S.screen()
    if not s or s.kind != 'window' or s.fixed or s.big or s.w * s.t > .8 * W_[2] * W_[3]: return None
    S.show(h, 'big'); end = time.monotonic() + 1
    while not S.big(h) and time.monotonic() < end: time.sleep(.01)
    ask(h, 0); return s.box
def back(h, p):
    if S.there(h): S.show(h, 'back'); time.sleep(.05); S.place(h, *p)
def room(h=None): return S.room(h)
def beyond(x, y): return not any(a <= x < a + c and b <= y < b + d for a, b, c, d in S.screens())  # on no screen at all: the pointer would stop at the edge, and press what lies there
def into_sight(h):  # of which a part lies beyond the edge of the screen: wholly to where it can be seen and pressed. False when it is there already
    a, b, c, d = frame(h); x, y, w, t = room(h)
    if not c or a >= x - 1 and b >= y - 1 and a + c <= x + w + 1 and b + d <= y + t + 1 or S.big(h): return False
    if c <= w and d <= t: lay(h, min(max(a, x), x + w - c), min(max(b, y), y + t - d), c, d)
    else: lay(h, x, y, min(c, w), min(d, t))
    ask(h, 0); return True
def lay(h, x, y, w, t):  # puts what can be seen of a window into this place
    if S.big(h) or S.small(h): S.show(h, 'back'); end = time.monotonic() + 1; [time.sleep(.01) for _ in iter(lambda: (S.big(h) or S.small(h)) and time.monotonic() < end, False)]
    S.place(h, x, y, w, t); return frame(h)
def popup_open(): return bool(S.open_menus())
def file_line(h): return None  # windows for opening files have no line that is known without looking
def give_cursor(h, c): return False
def ask(h, m, w=0, l=None, ms=1000):  # M 0: does it answer? None: no. Everything else is a question of Windows
    if m: return None
    a = S.answers(h, ms / 1000); return None if a is False else 0
def stuck(h, ms=1500): return ask(h, 0, ms=ms) is None  # it does not answer: whatever is asked of it would wait for ever
def hung(h): return stuck(h, 300)
def waits(h): p = pid(h)[0]; return (True if S.talks(p) else None) if p else None  # does it wait for somebody else: the network, another program? None: that cannot be told
def within(secs, f):  # for calls into another program that have no end of their own. None: it took too long, and is left behind
    out = []; t = threading.Thread(target=lambda: out.append(f()), daemon=True); t.start(); t.join(secs); return out[0] if out else None
class Where:  # as Windows tells it: FOCUS is here always the window in front, FLAGS tell of an open menu
    __slots__ = 'focus flags menu rect'.split()
    def __init__(s): s.focus = S.front(); s.flags = 4 if popup_open() else 0; s.menu = None; s.rect = W.RECT()
def focus(): return Where()
def me(): return str(os.getuid())
def raised_here(): return False
def level(p): return 0x2000  # nobody is above anybody here: a window of another person's program takes input like every other one
def above(h): return False
GUEST = [lambda f, h: False]; EDGE = ('Shell_TrayWnd',)  # the panel or the menu bar: always on top, and never "the window in front"
BARE = [False]  # everything was folded away to get at the desktop
def hangs_on(f, h):  # does the window F belong to H, over one or more in between?
    for _ in range(5):
        if not f or f == h: return bool(f)
        f = S.owner(f)
    return False
def dialog_over(h):  # the dialog that has to be answered before the window H takes anything: one that hangs on it, or on a window on which it hangs itself. 0: there is none. Of two that lock each other the upper one counts
    def up(q): out = [q]; [out.append(o) for _ in range(5) if (o := S.owner(out[-1])) and o not in out]; return out
    mine = None
    for s in S.stack():
        if not s.modal or s.small: continue
        if s.h == h: return 0
        mine = mine or up(h)
        if s.h not in mine and {*mine} & {*up(s.h)}: return s.h
    return 0
def is_front(h): f = S.front(); return f == h or cls(h) in EDGE or bool(f and h) and GUEST[0](f, h)
SHARED = [lambda: False]  # are several at work at the same time?
TYPED = [0.0]  # until when a window may well be at what was typed last: a screen reader hears of every key first, and gedit then needs 25 thousandths of a second for each
def front(h, secs=1.2):  # brings the window to the front and proves it
    if not h or not S.there(h): raise Fail('that window is gone', 'STALE_REF')
    if cls(h) in EDGE or cls(h) in ('#32768', 'tooltips_class32'): return h
    if cls(h) == 'Progman':  # to the front means here: everything else out of the way. It comes back at the end
        if not is_front(h) and not BARE[0]: polite(); S.bare(True); BARE[0] = True; time.sleep(.3)
        return h
    if stuck(h, max(1500, 1000 * (TYPED[0] - time.monotonic()))): raise Fail(f'"{title(h)[:60]}" does not answer right now', 'APP_UNRESPONSIVE')
    if S.small(h): S.show(h, 'back')
    elif not U.IsWindowEnabled(h): h = dialog_over(h) or h  # a dialog of its own is waiting for an answer
    if is_front(h): return h
    polite(); end = time.monotonic() + secs; k = 0
    while not is_front(h):
        if time.monotonic() > end: raise Fail(f'"{title(h)[:60]}" could not be brought to the front, "{title(S.front())[:60]}" stays there', 'NOT_IN_FRONT')
        S.bring(h, k > 1); k += 1; soon = time.monotonic() + .15
        while not is_front(h) and time.monotonic() < soon: time.sleep(.004)
    ask(h, 0, ms=400); return h  # it has taken notice
def under(x, y): return S.under(x, y) or None
def family(a, b): return a == b or bool(a and b) and (pid(a)[0] == pid(b)[0] or GUEST[0](a, b))  # menus and lists hang out of their window as windows of their own

# ---- mouse
def move(x, y): return 'move', x, y
# the way of the hand: quick, slower where it arrives, and never quite a straight line
def bow(a, b, most=60):  # the place after such a share of the way from A to B. It bends towards the middle of the screen, so it never leaves it, and by MOST points at most. The same places give the same way
    dx, dy = b[0] - a[0], b[1] - a[1]; d = math.hypot(dx, dy) or 1; x, y = dy / d, -dx / d; l, t, w, u = S.screen()
    if x * (2 * l + w - a[0] - b[0]) + y * (2 * t + u - a[1] - b[1]) < 0: x, y = -x, -y
    c = 4 * min(max(.07 * d, 2), most); return lambda e: (round(a[0] + dx * e + x * c * e * (1 - e)), round(a[1] + dy * e + y * c * e * (1 - e)))
def travel(a, b, secs, most=60):  # so long on the way from A to B, however busy the computer is. The last step is left to whoever knows what comes then
    at = bow(a, b, most); t0 = time.perf_counter() - .008
    while (t := (time.perf_counter() - t0) / secs) < 1: send(move(*at((t * t * (3 - 2 * t)) ** .8))); time.sleep(.008)
def roams(h, a):  # may the pointer go wherever it likes? Not where a program has hidden it: there every piece of a way would turn the view. Not out of the corner with which GNOME opens its overview. And not while a menu of this program hangs open: on a way across its neighbours it would close
    return pointer_shows() and not S.cornered(*a) and not (h and any(s.kind == 'menu' and family(s.h, h) for s in S.stack()))
POINTED = [None]  # where somebody points and waits for what comes up there
def go(h, x, y, most=.12, least=12):  # the pointer goes to a place in the window H, in MOST seconds at most. From what it points at it goes at once: on a way across the neighbours that would close. LEAST: a step that small is no way
    a = tuple(S.pointer()); d = math.hypot(x - a[0], y - a[1])
    if d > least and a != POINTED[0] and roams(h, a): travel(a, (x, y), min(most, .02 + d / 12000))
    send(move(x, y)); POINTED[0] = POINTED[0] if POINTED[0] == (x, y) else None
def follow(x, y): go(None, x, y, .024, 60)  # what a small program points at, picture after picture
WATCH = [None]  # who wants to know where the hand goes: the pointer that is drawn for the person
def seen(points, click=True): WATCH[0] and WATCH[0](points, click)
def button(b, i): return 'button', b, not i
def MouseIn(*a, **k): return 'by', 0, 0  # an empty event, as pc.py sends one on Windows
def Either(m): return m
def In(_, e): return e
QUESTION = [lambda f: False]  # is it our own question to the person that lies there? Then it is waited for until it has gone, and True comes back
def inside(h, x, y): l, t, w, u = frame(h); return l <= x < l + w and t <= y < t + u  # what is pulled may well end beyond the window: its own border, for example
def here(h, x, y):  # the pointer is on the window that is meant, or nothing is pressed
    if (f := under(x, y)) and not family(f, h) and cls(f) not in EDGE and cls(h) != 'Progman': S.bring(h, True); ask(h, 0, ms=200); time.sleep(.03)  # it is the window in front, and yet one that has just come up lies over it: on top with it
    if not family(f := under(x, y), h) and QUESTION[0](f): front(h); send(move(x, y)); return here(h, x, y)
    if not family(f := under(x, y), h): raise Fail(f'nothing was pressed: at that spot "{title(f)[:60] or cls(f)}" lies over "{title(h)[:60]}"', 'COVERED')
def beam(): return S.cursor() in ('text', 'xterm', 'ibeam', 'vertical-text')  # is the pointer over something to write in?
def please_wait(): return S.cursor() in ('wait', 'watch', 'progress', 'left_ptr_watch', 'half-busy')  # does the pointer ask for patience?
def pointer_shows(): return S.cursor() != 'none'
def wake_pointer(x, y):  # a show, a film or a game hides the pointer when it has not moved for a while, and a click then only brings it back. It shows again when it comes along as from a hand: a small step or a jump is not enough
    for _ in range(2):
        if pointer_shows(): time.sleep(.06); return
        at = bow((x - 160, y - 64), (x, y)); [(send(move(*at(i / 8))), time.sleep(.013)) for i in range(9)]
PRESSED_AT = [0.0, 0, 0]  # when and where a button went down last
def pressed_at(x, y): PRESSED_AT[:] = time.monotonic(), x, y
def apart(x, y):  # two presses on the same spot in quick succession are a double click, and a pull that begins with the second one is none. A person takes longer in between
    t, a, b = PRESSED_AT; left = t + S.DOUBLE + .03 - time.monotonic()
    if left > 0 and abs(a - x) < 8 and abs(b - y) < 8: time.sleep(left)
def clicks(which, count): return [('button', which, d, i + 1) for i in range(count) for d in (True, False)]  # the last number: the how manieth press in a row. A Mac wants to be told
def click(h, x, y, which='left', count=1, hold=(), calm=False, until=None):  # CALM: on something that is only drawn there (a slide show, a game, a map). It looks where the pointer is only now and then, and takes a click that comes and goes in one moment for nothing. UNTIL: the button stays down until that is so, .3 s at most
    h = front(h); k = [HELD[q] for q in hold]
    if not k and hasattr(S, 'bubble') and S.bubble(h): send(key(HELD['shift'], 0), key(HELD['shift'], 1))  # the first key goes to that bubble, whatever is clicked: better this one than the first of a text
    go(h, x, y); here(h, x, y)
    if not is_front(h) and not family(S.front(), h) and cls(h) != 'Progman': raise Fail('nothing was pressed: another window came to the front', 'NOT_IN_FRONT')
    if calm:
        if not pointer_shows(): wake_pointer(x, y)
        send(*[key(q, 0) for q in k], move(x, y)); time.sleep(.045); down = False
        try:
            for i in range(count):
                if i: time.sleep(.03)
                here(h, x, y); send(move(x, y), ('button', which, True, i + 1)); down = True; time.sleep(.04); send(('button', which, False, i + 1)); down = False
        finally: send(*([button(which, 1)] if down else []), *[key(q, 1) for q in reversed(k)]); pressed_at(x, y)
        return seen([(x, y)])
    if MAC and not k and which == 'left' and count == 1 and S.one_of_several(h, x, y): press(h, 'ctrl+alt+a'); time.sleep(.05)  # Finder keeps all that is chosen when one of them is clicked
    if until and not k:
        send(move(x, y), ('button', which, True, 1)); end = time.monotonic() + .3
        try:
            while not until() and time.monotonic() < end: time.sleep(.01)
        finally: send(('button', which, False, 1)); pressed_at(x, y)
        return seen([(x, y)])
    if not k: send(move(x, y), *clicks(which, count)); pressed_at(x, y); return seen([(x, y)])
    try: send(*[key(q, 0) for q in k], move(x, y)); time.sleep(.015); send(*clicks(which, count)); pressed_at(x, y); time.sleep(.02); taken(h, .3)  # ctrl stays down until the click has been taken: a slow program looks at it only then
    finally: send(*[key(q, 1) for q in reversed(k)])
    seen([(x, y)])
def lies_open(g, x, y): return hangs_on(under(x, y), g)  # is it this very window that can be seen there, or something that hangs on it? Another window of the same program is not
ASKS = {'dolphin', 'plasmashell'}  # KDE's file manager and its desktop ask at every drop what is to be done with it, unless a key says so
def carry(h, a, g, b, which='left', hold=(), secs=.3, along=None, sure=None):  # takes something at A in the window H and puts it down at B in the window G, the way a hand does it: a small pull that says "I am taking it", the way there, a moment over the place until it is ready, and only then the keys and the button. ALONG: where that place is by now. SURE: does the same thing still lie at A? Asked when the hand is there, and before it takes anything
    if not hold and which == 'left' and {getattr(S.win(x), 'app', '').lower() for x in (h, g)} <= ASKS: hold = ('shift',)  # it is moved, as everywhere else
    front(h); apart(*a); go(h, *a); here(h, *a); settle(.02, .3); k = [HELD[{'ctrl': 'alt', 'shift': 'cmd'}.get(q, q) if MAC else q] for q in hold]; dx, dy = (6 if b[0] >= a[0] else -6), (6 if b[1] >= a[1] else -6); looks = lambda: MAC and k and (S.shape() or [0])[0]; free = over = looks(); down = []
    if sure and not sure(): raise Fail('its list has moved in the very moment in which it was to be taken, and something else lies there now', 'MOVED')
    send(move(*a), button(which, 0))
    def keys_():
        for q in k: send(key(q, 0)); down.append(q)
    try:
        time.sleep(.07)
        for i in (1, 2, 3): send(move(a[0] + dx * i // 2, a[1] + dy * i // 2)); time.sleep(.02)
        if MAC: keys_()  # there a busy program notices them late, and moves what was to be copied: it has the whole way for that
        travel((a[0] + dx, a[1] + dy), b, secs, 8); send(move(*b))  # only a slight bow: a tab that leaves its row becomes a window of its own
        if not MAC: keys_()
        i = calm = 0; t0 = time.monotonic()
        while (i < 2 if MAC else time.monotonic() < t0 + .27) or along and calm < 3 and time.monotonic() < t0 + (.12 if MAC else 2.5):  # a Mac and GNOME's Files open the folder over which something is held for half a second, and a Mac then stays in it: so the clock counts here, also on a busy computer
            if (q := along and along()) and q != b: b = q; calm = 0  # a list slides on by itself while something is held near its edge: after it, as a hand would go
            else: calm += 1
            send(move(b[0] + (i % 2) * 2, b[1])); time.sleep(.03); i += 1
        if MAC: S.answers(g, .1)  # it has taken these moves then
        send(move(*b)); time.sleep(.02); over = looks()
        f = next((s for s in S.stack() if s.kind not in ('hint', 'menu', 'splash') and s.x <= b[0] < s.x + s.w and s.y <= b[1] < s.y + s.t), None)  # what is carried hangs under the pointer as a small window of its own
        if not f or not hangs_on(f.h, g): raise Fail(f'it was not put down: over that place lies "{f and (f.title[:60] or f.cls)}"', 'COVERED')
    except BaseException: send(*[key(q, 1) for q in reversed(down)]); down.clear(); send(key(code('escape'), 0), key(code('escape'), 1)); time.sleep(.15); raise  # it goes back to where it was, when that has been heard before the button comes up. Without the keys: together with one of them escape is a shortcut of the desktop
    finally:
        send(button(which, 1)); time.sleep(.03); end = time.monotonic() + (1.5 if over != free else .3)
        while MAC and down and time.monotonic() < end and looks() == over: time.sleep(.02)  # the Finder asks for the keys only when it deals with the drop, and the first time that takes a while: let go too early, what was to be copied was moved. Until then the pointer has its green plus
        send(*[key(q, 1) for q in reversed(down)])
    seen([a, b], True)
def glide(x, y, secs=.2):  # to a place as a hand goes there, so that whatever waits for a pointer on its way notices it
    a = tuple(S.pointer()); travel(a, (x, y), secs, 3 if a == POINTED[0] else 60)  # from one entry that unfolds to the next one it stays in its row
    for q in (x, x + 1, x): send(move(q, y)); time.sleep(.01)
    POINTED[0] = x, y; seen([(x, y)], False)
def tap_at(h, x, y, which='left', count=1, secs=.02):  # for a program that looks at the screen itself, many times in a second: there in a fortieth of a second, down for as long as one picture lasts, and nobody waits for what comes of it
    h = front(h); go(h, x, y, .024); here(h, x, y)
    for i in range(count):
        if i: time.sleep(.03)
        send(move(x, y), ('button', which, True, i + 1))
        try: time.sleep(secs)
        finally: send(('button', which, False, i + 1))
    seen([(x, y)])
def drag(h, points, which='left', steps=0):  # one stroke, in one batch: fast, and nobody moving the mouse can bend it. The window must be in front already
    x, y = points[0]; apart(x, y); send(move(x, y)); here(h, x, y); inside(h, *points[-1]) and here(h, *points[-1]); p = points
    if len(p) == 1: p = [p[0], p[0]]
    if steps: p = [(round(a[0] + (b[0] - a[0]) * i / steps), round(a[1] + (b[1] - a[1]) * i / steps)) for a, b in zip(p, p[1:]) for i in range(steps)] + [p[-1]]  # for things that are dragged and look where they are on the way
    send(move(*p[0]), button(which, 0))
    for q in p[1:]: send(move(*q)); len(p) > 2 and taken(h, .05)  # a program looks only at the newest of the movements that wait in line, and a circle would become a straight line
    taken(h, .5); send(move(*p[-1]), button(which, 1)); seen(p, len(points) < 3)  # let go only when it has seen the way: several movements that wait together are made one
def pull(h, a, b, which='left'):  # from one place to another, the way a hand does it. Programs draw a frame or the thing itself under the pointer, and what counts is how far that has come when the button goes up
    (l, r), (t, u) = sorted((a[0], b[0])), sorted((a[1], b[1])); half = lambda p, q: (p + q) // 2
    spots = [(b[0] - 9, b[1] - 9, 19, 19)] + ([(b[0] - 6, half(t, u) - 6, 13, 13), (half(l, r) - 6, b[1] - 6, 13, 13)] if r - l > 60 and u - t > 60 else [])  # where it goes to, and the far edges of a frame
    apart(*a); go(h, a[0] + 1, a[1]); here(h, *a); inside(h, *b) and here(h, *b); settle(.016, .3); send(move(*a)); settle(.016, .3)
    shows = lambda q: [region(*s) for s in q]; whole = (l, t, max(r - l, 1), max(u - t, 1)); was, all_ = shows(spots), region(*whole); here(h, *a); send(move(*a), button(which, 0))
    try:
        settle(.016, .3)
        for i in range(1, 9): send(move(round(a[0] + (b[0] - a[0]) * i / 8), round(a[1] + (b[1] - a[1]) * i / 8))); time.sleep(.01)
        t0 = time.monotonic(); drawn = None
        while (gone := time.monotonic() - t0) < .8:  # the end is told again until the frame is there
            send(move(b[0] + (1 if a[0] > b[0] else -1), b[1])); time.sleep(.016); send(move(*b)); time.sleep(.016)
            if spots and any(x != y for x, y in zip(shows(spots), was)): time.sleep(.016); break
            if gone > .15 and drawn is None: drawn = region(*whole) != all_  # nothing is drawn at all: there is nothing to wait for
            if drawn is False: break
    finally: send(move(*b), button(which, 1))
    seen([a, b], True)
# for whatever goes on by itself, such as a game: keys and buttons that stay down, and a mouse that only moves on from where it is
DOWN = {}  # what is being held: name -> (how it is let go, for whom it is held)
MEANT = [None]  # and for which window
def steady(h=None):  # what is held must reach the window that is meant, and no other
    h = h or MEANT[0]
    if not h or is_front(h) or family(S.front(), h): return
    if DOWN: let_go(); raise Fail('another window came to the front: everything was let go', 'NOT_IN_FRONT')
    front(h)
def hold_down(h, *names):  # letters, shift, space, up, ..; mouse, mouse-right and mouse-middle are the buttons
    steady(h); names = [x for q in names for x in (str(q).lower().split('+') if len(str(q)) > 1 else [str(q).lower()])]
    if any(n.startswith('mouse') for n in names):  # it goes down where the pointer is. Before the first key does
        try: here(h, *S.pointer())
        except Fail as e: let_go(); raise Fail(f'{e}. The pointer is not over it: click there first', e.code) from None
    MEANT[0] = h
    if any(not n.startswith('mouse') and n not in DOWN for n in names): shut(h, 1)
    for n in names:
        if n in DOWN: continue
        if n.startswith('mouse'): b = {'mouse': 'left', 'mouse-left': 'left', 'mouse-right': 'right', 'mouse-middle': 'middle'}.get(n); up = b and button(b, 1); down = b and button(b, 0)
        else: q = combo(n) if n not in HELD else ([], HELD[n]); up, down = (key(q[1], 1), key(q[1], 0)) if q else (None, None)
        if not down: let_go(); raise Fail(f'there is no key called "{n}"')
        send(down); DOWN[n] = up, WHO[0]()
WHO = [lambda: None]
def let_go(*names, of=None):  # these, or everything. OF: only what is held for that one
    no = None
    for n in [str(x).lower() for x in names] or [n for n, (_, who) in list(DOWN.items()) if of is None or who is of]:
        for q in n.split('+') if len(n) > 1 else [n]:
            if up := DOWN.pop(q, None): S.send([up[0]]); OURS[0] = time.monotonic(); LAST[0] = time.time()  # also behind a lock screen: it must not stay down
atexit.register(lambda: DOWN and let_go())
WENT = [0.0]  # when the mouse was last moved on
def turn(h, dx, dy=0, secs=0):  # by so many points: looking around in a game, where the pointer itself is hidden. [(when, right, down)] of each piece
    steady(h); f = frame(h)
    if getattr(S, 'WAYLAND', 0) and not inside(h, *S.pointer()): send(move(f[0] + f[2] // 2, f[1] + f[3] // 2)); time.sleep(.15)  # there the mouse belongs to the window that the pointer is over, and to no other
    n = max(1, -(-max(abs(dx), abs(dy)) // max(100, min(f[2], f[3]) // 5)), round(secs / .016)); done = [0, 0]; out = []
    for i in range(1, n + 1):
        time.sleep(max(0, WENT[0] + max(.012, secs / n if i > 1 else 0) - time.perf_counter()))
        x, y = round(dx * i / n) - done[0], round(dy * i / n) - done[1]; done = [done[0] + x, done[1] + y]; send(('by', x, y)); WENT[0] = time.perf_counter(); out.append((WENT[0], x, y))
    return out
def loose_pointer(): return S.loose() if hasattr(S, 'loose') else pointer_shows()  # the pointer is to be seen: no program has taken the mouse
def wheel(h, x, y, clicks, side=False, hold=()):  # SIDE: to the left and right. HOLD: with ctrl held it makes larger and smaller
    h = front(h); go(h, x, y); here(h, x, y); k = [HELD[q] for q in hold]
    try: send(*[key(q, 0) for q in k], ('wheel', clicks if side else 0, 0 if side else clicks)); k and time.sleep(.05)
    finally: k and send(*[key(q, 1) for q in k])
    seen([(x, y)], False)

# ---- keys
NAMED = {'plus': '+', 'minus': '-', 'comma': ',', 'period': '.', 'slash': '/', 'semicolon': ';', 'quote': "'", 'leftbracket': '[', 'rightbracket': ']', 'backslash': '\\', 'equal': '=', 'grave': '`'}
HELD = {k: v for k, v in ((n, S.code(m)) for n, m in (dict(ctrl='cmd', control='ctrl', cmd='cmd', command='cmd', win='cmd', super='cmd', shift='shift', alt='alt', option='alt') if MAC else dict(ctrl='ctrl', control='ctrl', shift='shift', alt='alt', option='alt', win='win', super='win', cmd='ctrl', command='ctrl')).items()) if v is not None}
# What pc.py and what was learned elsewhere say for Windows. On a Mac cmd does what ctrl does there, and these are the ones that differ in more than that
SAME = {'ctrl+home': 'cmd+up', 'ctrl+end': 'cmd+down', 'ctrl+shift+home': 'cmd+shift+up', 'ctrl+shift+end': 'cmd+shift+down', 'home': 'cmd+left', 'end': 'cmd+right', 'shift+home': 'cmd+shift+left', 'shift+end': 'cmd+shift+right', 'ctrl+left': 'alt+left', 'ctrl+right': 'alt+right', 'ctrl+shift+left': 'alt+shift+left', 'ctrl+shift+right': 'alt+shift+right', 'ctrl+y': 'cmd+shift+z', 'ctrl+backspace': 'alt+backspace', 'alt+f4': 'cmd+q', 'ctrl+f4': 'cmd+w', 'f2': 'return', 'ctrl+h': 'cmd+alt+f', **{q + '+delete': q + '+backspace' for q in ('cmd', 'cmd+shift', 'alt')}} if MAC else {}  # the last: what Apple calls Delete is the key above return, cmd+delete moves to the Trash
def same(c): *m, last = c.lower().split('+'); return SAME.get('+'.join([*sorted({'command': 'cmd', 'option': 'alt'}.get(x, x) for x in m), last]), c)  # shift+ctrl+right is ctrl+shift+right
def code(n): return S.code(n)
def key(k, up, l=None): return 'key', k, not up
def combo(c, l=None):  # 'ctrl+shift+s' as key numbers. None: not one for here
    c = same(c); *m, last = c.lower().split('+') if not c.endswith('+') else [*c[:-1].lower().rstrip('+').split('+'), '+']; m = [x for x in m if x]
    if any(x not in HELD for x in m): return None
    if last in HELD: return [HELD[x] for x in m], HELD[last]
    m = [HELD[x] for x in m]; v = S.code(last) if len(last) > 1 and last not in NAMED else None
    if v is None:
        s = S.layout(NAMED.get(last, last), bool(m)) if len(NAMED.get(last, last)) == 1 else None
        if not s or s[2]: return None
        v = s[0]; m += [HELD['shift']] * (s[1] and HELD['shift'] not in m)
    return m, v
def names_of(c): *m, last = c.lower().split('+') if not c.endswith('+') else [c.lower()]; return {HELD.get(x, x) for x in m}, last
AWAY = {'cmd+q', 'cmd+tab', 'cmd+h', 'cmd+alt+escape', 'cmd+alt+h'} if MAC else {'alt+f4', 'alt+tab', 'alt+escape', 'ctrl+escape', 'ctrl+alt+delete', 'ctrl+alt+backspace', 'win+l', 'ctrl+alt+l'}  # they take the program away from the work, or close it
NEVER = {'control+cmd+q', 'cmd+shift+q'} if MAC else {'win+l', 'ctrl+alt+l', 'ctrl+alt+delete', 'ctrl+alt+backspace'}  # they lock the computer or end everything, and only the person can open it again
def among(c, those): c = same(c); return any(names_of(c) == names_of(x) for x in those)
def leads_away(c): return among(c, AWAY) or among(c, NEVER)
def to_desktop(c):  # a shortcut that the desktop keeps for itself: in Xfce ctrl+f12 leads to the twelfth workspace, and no window ever gets it
    if not hasattr(S, 'grabbed') or among(c, AWAY) or not re.search(r'\+|^f\d+$', c.lower()): return False
    q = combo(c); return bool(q) and S.grabbed(q[1], q[0])
def chord(c):  # keys for the system itself, whichever window is in front: win+e, volumeup
    q = combo(c)
    if q is None: raise Fail(f'there is no key called "{c}"')
    if among(c, NEVER): raise Fail(f'{c} is not pressed: it would lock the computer or end everything, and only the person can open it again', 'POLICY_DENIED')
    if among(c, {'alt+f4', 'cmd+q'}): raise Fail(f'{c} needs a window: pc close APP', 'POLICY_DENIED')
    m, v = q; polite(); send(*loose(), *[key(x, 0) for x in m], key(v, 0)); time.sleep(.03); send(key(v, 1)); time.sleep(.02); send(*[key(x, 1) for x in reversed(m)])
def loose(): d = S.held(); return [key(v, 1) for v in dict.fromkeys(HELD.values()) if v in d]  # what somebody happens to hold down
def taken(h, most=.3):  # has the window dealt with the last key? The question waits behind it
    if S.answers(h, most) is None: time.sleep(min(most, .03))
PAINTS = {}
def paints(h):  # tells it nothing of its controls? Then it may be a game, which looks at the keyboard only once for every picture it paints: a key that is down for a thousandth of a second was never there
    if h not in PAINTS or PAINTS[h][1] < time.monotonic():
        try: v = not S.tops(h, .3)
        except (OSError, EOFError, TimeoutError): v = True
        PAINTS[h] = v, time.monotonic() + (3 if v else 600)
    return PAINTS[h][0]
def ripen(h):  # behind a name that was typed a program looks first whether it will do. Until then the button that return presses is switched off, and the key would be lost
    if hasattr(S, 'ripe') and (s := S.win(h)) and s.kind == 'dialog':
        while time.monotonic() - S.SENT[0] < .8:
            try:
                if S.ripe(h) is not False: return
            except OSError: pass  # it is busy with just that
            time.sleep(.02)
def press(h, c, mine=False):  # mine: a window that came up during the work, so it may be closed
    h = front(h); q = combo(c)
    if q is None: return False
    if among(c, NEVER) or not mine and among(c, AWAY): raise Fail(f'{c} is not pressed: it would close this window or leave it' + (', and it was open before the work began' if among(c, {'alt+f4', 'cmd+q'}) else ''), 'POLICY_DENIED')
    m, v = q
    if (m or re.fullmatch(r'f\d\d?|del(ete)?', c.lower())) and (s := S.win(h)) and s.app in FILES: time.sleep(max(0, S.SENT[0] + .13 - time.monotonic()))  # what can be done with marked files is switched on a tenth of a second after the marking: GNOME's Files, and those made from it
    to = c.lower() in ('return', 'enter') and (ripen(h) or only_shown(h))
    if m and not MAC and HELD['ctrl'] in m and re.search(r'\+[a-z]$', c.lower()):
        for _ in range(2):  # the first escape leads to the head of its pane, the second one to the page
            if not S.list_keeps(h): break
            send(*loose(), key(code('escape'), 0), key(code('escape'), 1)); taken(h, .3)
    if re.fullmatch(r'(ctrl|cmd|command|control)\+(shift\+)?(c|x|insert)', c.lower()): COPIED[:] = S.number(), time.monotonic()
    if not m and paints(h): shut(h); send(*loose(), key(v, 0)); time.sleep(.035); send(key(v, 1)); return True
    m and shut(h); send(*loose(), *[key(x, 0) for x in m], key(v, 0), key(v, 1))
    if m:
        try: time.sleep(.012); taken(h)  # a person holds them a little longer than the key, and some programs look only then
        finally: send(*[key(x, 1) for x in reversed(m)])
    end = time.monotonic() + 2.5
    while to and time.monotonic() < end:  # and once more, as soon as it is marked
        if (n := to[1]() or {}).get('hwnd') == h and n['role'] != 'textfield' and re.fullmatch(re.escape(to[0]) + r'(\. \S+)?', str(n.get('name') or '')): send(key(v, 0), key(v, 1)); break  # its list says "a.txt. File"
        time.sleep(.03)
    return True
def only_shown(h):  # since GNOME 47 the window in which a program asks for a file is that of GNOME's Files. A path typed there and the return key only go to that file and mark it. Its name, when such a path stands in the field, and what tells where the cursor is
    if MAC or not (s := S.win(h)) or s.app != 'nautilus' or s.kind != 'dialog': return None
    import pc_eyes_else as E; n = E.focused() or {}; f = os.path.expanduser(str(n.get('value') or '')); return (os.path.basename(f), E.focused) if n.get('role') == 'textfield' and f[:1] == '/' and os.path.isfile(f) else None

# ---- text
SHUT, LOOKED = {}, [None, 0.0]  # window -> (what opens its input method again, for whom it is shut); and what was last looked at, and when
def shut(h, often=0):  # keys shall arrive as keys, not as the beginnings of signs. Until opened()
    now = time.monotonic()
    if h in SHUT or LOOKED[0] == h and now - LOOKED[1] < often: return
    LOOKED[:] = h, now; back = S.method()
    if back: SHUT[h] = back, WHO[0]()
def opened(of=None, to=None):  # everything as it was before. OF: only what was shut for that one. TO: somebody else goes on with it
    for g, (back, who) in list(SHUT.items()):
        if of is not None and who is not of: continue
        if to is not None: SHUT[g] = back, to; continue
        SHUT.pop(g, None); LOOKED[0] = None; taken(g, .1); back()
SLOW = ('java', 'sun-awt')  # these look up a typed sign later, when the next one may already lie in its place
def insert(h, text):  # straight into an ordinary text field: only Windows has such. Here a whole path to save under, where the field takes only a name: to its folder first, then the name alone. On a Mac through the little window that cmd+shift+g opens: typed, the first "/" opens that window and the next signs are lost; pasted or set, the folder stays the old one
    path = re.match(r'[~/].*/.', text) and '\n' not in text; e = path and hasattr(S, 'for_name') and S.for_name(); opens = MAC and path and not e and S.opening(h) is not None; whole = os.path.expanduser(text); folder, name = os.path.split(whole.rstrip('/')); g = [None, 0]
    if not e and not opens: return None
    if not os.path.isdir(folder): raise Fail(f'nothing was typed: there is no folder {folder}')
    if opens:
        if not os.path.exists(whole): raise Fail(f'nothing was typed: there is no "{name}" in {folder}')
        folder = whole  # the window for opening takes all of it the same way, and chooses the file
    def soon(f, secs):
        end = time.monotonic() + secs
        while not (r := f()) and time.monotonic() < end: time.sleep(.03)
        return r
    if not MAC:  # the window of GNOME's Files. The name goes in first, for its field is shut as soon as the cursor leaves it. The folder is there when the bar above the files shows something else than before: another way to it, and a way back
        import pc_eyes_else as E; its = lambda: [(n['role'], n['name'], 'disabled' in n['states'], n['bounds']['y'], n['ref_id']) for n in E.tree(h) if n['role'] in ('button', 'textfield')]; above = lambda ns: [n[:3] for n in ns if n[3] < low]
        S.act(e, 'set', name); was = its(); f = None
        for _ in range(3):
            press(h, 'ctrl+l')
            if f := soon(lambda: (k := S.focused()[0]) and k != e and S.in_line() and k, 1): break
        if not f: raise Fail('nothing was typed: the field for a folder has not come up', sent=True)
        b = S.box(f, S.shift(h)); low = b[1] + b[3]
        if S.text(f) != folder:
            if not S.act(f, 'set', folder) or not soon(lambda: S.text(f) == folder, .5): raise Fail(f'the field for a folder did not take {folder}', sent=True)
            press(h, 'return')
            if not soon(lambda: (now := above(its())) != above(was) and not any(n[0] == 'textfield' for n in now), 6): raise Fail(f'it did not go to the folder {folder}: look where it stands', sent=True)
        if not (n := next((n for n in its() if n[0] == 'button' and n[1] == name and n[3] > low), None)) or not E.act(n[4], 'press') or not soon(S.for_name, 1.5): raise Fail(f'it went to the folder {folder}, but the cursor did not come back to the name', sent=True)  # a button that is called like the file unfolds its field again
        return True
    def came(): g[:] = S.focused(); return g[0] and g[0] != e and g[1] != h
    def there(k): soon(lambda: not stuck(g[1]), 8); press(g[1], k)  # it looks through the disk while the folder is written, and a slow Mac has no answer in that time
    for _ in range(3):  # Preview loses it for a moment after the kind of file was chosen
        press(h, 'cmd+shift+g')
        if soon(came, 1.2) or not opens and S.for_name() != e: break
    if not soon(came, 2): raise Fail('nothing was typed: the window that asks for a folder has not come up', sent=True)
    if S.text(g[0]) != folder and not (S.act(g[0], 'set', folder) and soon(lambda: S.text(g[0]) == folder, .5)): there('cmd+a'); paste(g[1], folder, lambda: S.text(g[0]) == folder); time.sleep(.2)  # it opens with the last folder in it. Pasted over the same one, it had arrived at once by all signs, the old clipboard came back, and that was what got pasted
    there('return')
    if opens:
        if not soon(lambda: not S.there(g[1]) and S.opening(h, name), 4): raise Fail(f'it did not go to {whole}: look where it stands', sent=True)
        return True
    if not soon(lambda: not S.there(g[1]) and S.saves_in(e, folder), 4): raise Fail(f'it did not go to the folder {folder}: look where it stands', sent=True)
    if not S.act(e, 'set', name) or not soon(lambda: S.text(e) in (name, os.path.splitext(name)[0]), 1): raise Fail(f'it went to the folder {folder}, but did not take the name', sent=True)
    if not soon(lambda: S.save_on(e) is not False, 2): raise Fail(f'{whole} stands there, but the button that saves stays switched off in that window, and return would do nothing. When nothing else is missing there, it has come up broken, and so will the next one: end the program' + (f' (click {s.app} "Quit {s.app}")' if (s := S.win(h)) else '') + ' and open the file once more', 'OFF', sent=True)  # Preview, about once in a hundred times when it has just been started: from its first moment on. Nothing in it helps, and no second window (none of 9 times). Started anew it was right each time (15 of 15)
    return True
def mark(h): return None
def take_out(h, at): return False
def read_anew(h): return False
def unborn(h): return False
def says(h): return ''
def child(x, y): return under(x, y)
def floats(h): return False
def pointer(): return None  # so nothing of what follows is ever asked here: which part of a window has the keyboard is not told from outside
def belongs(a, b): return True
def give(h): return False
def holds(h): return None
def many_lines(h): return False
def chars(h, text): signs(h, text); return True
def corrects(): return getattr(S, 'corrects', bool)()  # does the system correct what is typed where the cursor is? Then it is pasted
def unfolds(h, text, look):  # in a list of files the first sign unfolds a field, for a path or a search. What comes before that is drawn is swallowed. So many signs were typed
    path = text[:1] in ('/', '~')
    if not hasattr(S, 'in_line') or not path and (len(text) < 2 or getattr(S.win(h), 'kind', '') != 'dialog'): return 0
    try:
        if S.in_line() is not False: return 0
        back = path and S.to_files(h)
    except OSError: return 0
    for _ in range(1 + bool(back)):  # the first one may only have led back to the folder
        S.write(text[0], 0, look, lambda: taken(h, 2)); end = time.monotonic() + .4
        while time.monotonic() < end:
            try:
                if S.in_line() is not False: return 0 if back and (f := S.focused()[0]) and not S.text(f) else 1  # and then the field may be empty
            except OSError: pass  # it is busy with just that
            time.sleep(.01)
    return 1
def signs(h, text, gap=0):  # typed as signs, not as keys: the same on every keyboard and with every input method
    text = text.replace('\r\n', '\n')
    def look(n):
        if not is_front(h): raise Fail(f'another window came to the front after {n} of {len(text)} signs', 'NOT_IN_FRONT', n > 0)
    if locked(): raise Fail('nothing was typed: the screen is locked', 'PERM_DENIED')
    if insert(h, text): return
    look(0); shut(h); send(*loose()); most = min(2 + .05 * len(text), 30)
    try: S.write(text[unfolds(h, text, look):], gap, look, lambda: taken(h, most))
    finally: OURS[0] = time.monotonic(); TYPED[0] = OURS[0] + most; LAST[0] = time.time()
def struck(h, text, gap=.012):  # typed as a person does it, key by key, for programs that look at the keyboard itself and take no signs. False: one of them is on no key of this keyboard, and nothing was typed
    h = front(h); rows = []; caps = S.capsed(); more = S.code('altgr')
    for ch in text.replace('\r\n', '\n'):
        k = S.layout(ch)
        if not k or k[2] and more is None: return False
        rows.append((k[0], [HELD['shift']] * bool(k[1] ^ (caps and ch.isalpha() and ch.isascii())) + [more] * bool(k[2])))
    shut(h); send(*loose()); down = []
    try:
        for i, (v, m) in enumerate(rows):
            if i % 10 == 0 and not is_front(h): raise Fail(f'another window came to the front after {i} of {len(rows)} signs', 'NOT_IN_FRONT', i > 0)
            if m != down:  # some programs look at shift only when they come to the letter, a picture later: it goes down well before the letter does, and up well after it
                i and time.sleep(.045); send(*[key(x, 1) for x in reversed(down) if x not in m], *[key(x, 0) for x in m if x not in down]); down = m; time.sleep(.03)
            send(key(v, 0)); time.sleep(gap); send(key(v, 1)); time.sleep(.003)
    finally: down and (time.sleep(.05), send(*[key(x, 1) for x in reversed(down)]))
    return True
def tap(h, c):  # a key without ctrl or alt, for steps in a row: the window was proven to be in front at the beginning, here it is only looked at
    if not is_front(h): raise Fail(f'"{title(S.front())[:60]}" came to the front', 'NOT_IN_FRONT')
    m, v = combo(c); send(*loose(), *[key(x, 0) for x in m], key(v, 0), key(v, 1), *[key(x, 1) for x in m])
# the clipboard belongs to the person: what is on it is kept and put back
class Was(dict): pass
def kept(most=200_000_000, secs=1.0): k = S.kept(most, secs); return None if k is None else Was(k)  # everything on the clipboard, or None when it cannot be kept whole
def put(things): return S.lay(dict(things)) if things else S.clear()
def free_board(most=0): pass  # nobody can hold it here
def paste(h, text, arrived=None, secs=.8, refused=None, same=None, more=None):  # False: not possible without losing what is on the clipboard. MORE: the same in other forms as well, {kind: bytes}
    was = kept(); text = text.replace('\r\n', '\n')
    if was is None or not S.lay({**S.as_text(text), **(more or {}), **S.SECRETLY}): return False
    try:
        n = S.handed(h)
        if not press(h, 'ctrl+shift+v' if not MAC and re.search('term|konsole|kitty|alacritty', cls(h).lower()) else 'ctrl+v'): return False
        t0 = was_ = time.monotonic(); m = toil(h); calm = 0; got = None
        while True:  # the old clipboard comes back when the text has arrived, or when the program has fetched it and dealt with it. Never while it is still busy: it would paste what the person had copied
            if arrived and arrived(): break
            time.sleep(.02); now = time.monotonic(); t = now - t0; k = toil(h); busy = (k - m) / max(now - was_, .001) > .25 or ask(h, 0, ms=300) is None; m, was_ = k, now; calm = 0 if busy else calm + 1
            if n is not None and got is None and S.handed(h) > n: got = now
            if got and calm > 2 and now - got > (.5 if arrived else .06): break  # it has it, whatever it made of it
            if t > (secs if arrived else 1.2) and calm > 6 and not got or t > 12: break
    finally: put(was)
    return 'taken' if got else True
class Lent:  # the clipboard for several texts one after the other: kept once and put back once. What the person copies meanwhile is what they get back
    def __init__(s): s.was = s.mine = None; s.at = 0
    def put(s, text):  # False: not possible without losing what is on it
        if s.mine is None or S.number() != s.at:
            if (now := kept()) is None: return False
            if s.mine is None or now.get('UTF8_STRING') != s.mine: s.was = now
        m = S.as_text(text)
        if not S.lay({**m, **S.SECRETLY}): return False
        s.mine = m.get('UTF8_STRING'); s.at = S.number(); return True
    def back(s):
        if s.mine is None: return
        if S.number() == s.at: put(s.was)  # otherwise something new is on it
        s.mine = None
atexit.register(S.leave)

# ---- rest
def state(h=None): return S.front(), S.front(), popup_open(), None
class Bell:  # what S tells of windows, as pc_hands.py keeps it: when each program has last shown or hidden one, and who sleeps until then
    def __init__(s): s.stir, s.told, s.topped = {}, {}, 0.0; s.up = time.time(); s.b = S.bell(); s.b.rings.append(s.ring)
    def ring(s, what, h):
        now = time.time(); p = S.STAYS.get(h, (0,))[0]; s.told[p] = now
        if what not in ('name', 'moved'): s.stir[p] = now
        if what != 'moved': s.topped = now
        for e in tuple(EARS): e[1].set(); what != 'moved' and e[2].set()
BELL = [None]; CLOCK = threading.local(); EARS = []; HANGS = threading.Lock()
def ear():  # everybody who waits has one of their own: a single one for two would wake only the first
    if not hasattr(CLOCK, 'e'):
        with HANGS: EARS[:] = [e for e in EARS if e[0].is_alive()]; CLOCK.e = threading.current_thread(), threading.Event(), threading.Event(); EARS.append(CLOCK.e)
    return CLOCK.e
def listen():
    if not BELL[0]:
        with HANGS: BELL[0] = BELL[0] or Bell()
    return BELL[0]
def stirred(p): b = BELL[0]; return not b or b.up >= LAST[0] or max(b.stir.get(p, 0), b.stir.get(0, 0)) >= LAST[0]  # has it shown or hidden something since the last input? True also when nobody could hear it
def topped(): return BELL[0].topped if BELL[0] else 9e9  # when a window of its own has last come, gone or changed its name. Unknown: as if it were now
def told(p): return BELL[0].told.get(p, 0) if BELL[0] else 0  # when this program has last told that something is new
def nap(secs, top=False, least=.004):  # sleeps until the bell rings, SECS at most: whoever waits looks again then, and after that time in any case. TOP: only for windows that come and go. True: it rang
    listen(); _, all_, tops = ear(); time.sleep(min(secs, least)); e = tops if top else all_
    if secs <= least: return False
    r = e.wait(secs - least); e.clear(); return r
def worked(p): return S.work(p)
def cpu(p): return S.work(p)
def toil(h): p = pid(h)[0]; return S.work(p, True) if p else 0  # seconds of work that the thread of a window has done so far
PAGES = ('chrome_widgetwin', 'mozilla', 'progman', 'java', 'sun-awt')  # here other threads and processes do the work, and the one with the window has nothing to do meanwhile
def modern(h): return cls(h).lower().startswith(PAGES)
class Calm:  # the proof that the last key or click has set off nothing more: the program has answered since then, the thread of its window has done no work for longer than one picture lasts, and no window has come or gone. Never for a dialog, which may close on what was pressed: there is no proof then, only time
    def __init__(s, plain=False): s.f = 0; s.sure = False
    def look(s, secs=.03):  # asked again and again, some milliseconds apart
        f = S.front(); listen()
        if f != s.f: s.f = f; s.sure = bool(f) and cls(f) not in ('#32770', '') and not modern(f) and not S.owner(f); s.did, s.at, s.since, s.n = toil(f), time.time(), time.time(), 0; return False
        if not s.sure or stirred(pid(f)[0]): return False
        if S.answers(f, .15) is not True: s.n, s.since = 0, time.time(); return False
        n, now = toil(f), time.time(); busy = n - s.did > .0007 + .04 * (now - s.at); s.did, s.at = n, now
        if busy: s.n, s.since = 0, now; return False
        s.n += 1; return s.n > 2 and now - max(s.since, LAST[0]) >= secs
PROVEN = [0, None]  # after which input it was proven that nothing had come of it, and how things stood then
def still(): return PROVEN[0] == LAST[0] and PROVEN[1] == state() and not stirred(pid(S.front())[0])
def late_bars(h): return .42 if getattr(S, 'office', bool)(h) else 0  # LibreOffice tells its bars a third of a second after the last key or click what is marked now, and writes over what was put into one of their fields meanwhile
def settle(quiet=.05, secs=1.0, plain=False):  # what the last key or click set off has come to rest. That is known at once where nothing has happened (Calm), and otherwise when nothing has moved for QUIET. PLAIN: it was no shortcut, nothing is about to open
    end = time.monotonic() + secs; was = state(); since = time.monotonic(); calm = Calm(plain); calm.look()
    while time.monotonic() < end:
        nap(.008); f = was[0]
        if f and ask(f, 0, ms=150) is None: since = time.monotonic(); continue
        if (now := state()) != was: was, since = now, time.monotonic()
        elif time.monotonic() - since > quiet: return True
        elif calm.look(): PROVEN[:] = LAST[0] if plain else 0, was; return True
    return False

# ---- pictures
def scale(h): return 1
def picture(h=None):  # (width, height, bytes as BGRX) of a window, also when it is covered, or of all screens
    if not h: x, y, w, t = S.screen(); return w, t, S.grab(x, y, w, t)
    s = S.win(h)
    if not s or s.small or s.w < 1 or s.t < 1: raise Fail('a minimized window has no picture', 'MINIMIZED')
    p = S.picture(h)
    if not p and is_front(h): p = s.w, s.t, S.grab(s.x, s.y, s.w, s.t)  # it does not draw itself for others, but it is there to be seen
    if not p: raise Fail('that window gives no picture of itself', 'ACTION_FAILED')
    return p
EYE = [None, 0, 0, False]
Lies = collections.namedtuple('Lies', 'at')
class Camera:  # the same as the one of pc_live.py for Windows, made of pictures of the screen: when one came there is when it was first seen
    def __init__(s): s.last = {}; s.used = 0
    def screen(s, x, y): return Lies(next((b for b in S.screens() if b[0] <= x < b[0] + b[2] and b[1] <= y < b[1] + b[3]), S.screen()))  # where the one with this point lies: left, top, width, height
    def take(s, x, y, w, h, after=None, secs=0.0, level=0):
        s.used = time.perf_counter(); end = s.used + secs; k = x, y, w, h, level
        while True:
            at = time.perf_counter(); raw = S.grab(x, y, w, h)
            if level: from PIL import Image; raw = Image.frombuffer('RGBX', (w, h), raw, 'raw', 'RGBX', 0, 1).reduce(1 << level).tobytes('raw', 'RGBX')  # each point the middle of those it stands for
            was = s.last.get(k)
            if was and was[0] == raw: at = was[1]
            else:
                if len(s.last) > 8: s.last.clear()
                s.last[k] = raw, at
            if after is None or at > after: return raw, at
            if time.perf_counter() >= end: return None, at
            time.sleep(.003)
    def close(s): s.last.clear()
def camera():
    if not EYE[0]: EYE[0] = Camera()
    return EYE[0]
READING = getattr(S, 'READING', .3)  # so many seconds it takes to read the picture of a window, before it was measured
def tongue(want): return S.tongue(want) if hasattr(S, 'tongue') else 'all'  # which reader finds this word, where there are several
def read(g, lang='all'): return S.read(g) if lang == 'all' else S.read(g, lang)  # the text in a picture
def region(x, y, w, h): return S.grab(x, y, w, h)  # a piece of the screen as it looks now, as BGRX

def file_of(p): return S.file(p) if p else ''
full = file_of
def parent(p): return S.up(p)
def called(file): return '', ''
def bar(h):  # [(element, node)] of the words in the menu bar, looked for from the top of the window
    level = S.tops(h, 1)
    for _ in range(9):
        r = S.look(level, True, 1, S.shift(h)) if level else []
        if m := next((k for n, k in r if n and n['role'] == 'menubar' and k and n['bounds']['width']), None): return [(e, n) for e, (n, _) in zip(m, S.look(m, True, 1, S.shift(h))) if n and n['name']]
        level = [k for n, ks in r if n and n['role'] not in ('document', 'table', 'outline', 'list', 'toolbar', 'textfield') for k in ks][:300]
    return []
def menus(h, deep=7):  # what is in the menus of a program, without opening them: [(text, [what is below])]. Behind a tab its shortcut, as Windows writes it. Qt lays one without a name between a word and its entries: three floors of a menu are six there
    if hasattr(S, 'menus'): return S.menus(h)
    try:
        top = bar(h); out = [(n['name'], []) for _, n in top]; level = [(e, o[1]) for (e, _), o in zip(top, out)]
        for _ in range(deep):
            r = S.look([e for e, _ in level], True, 2, (0, 0), True) if level else []; kids = [(k, into) for (_, into), (n, ks) in zip(level, r) if n for k in ks]; r = S.look([k for k, _ in kids], True, 2, (0, 0), True) if kids else []; level = []
            for (k, into), (n, ks) in zip(kids, r):
                if not n or not n['name']:
                    if ks and n: level.append((k, into))  # some put another one in between that has no name
                    continue
                into.append((n['name'] + (f'\t{n["keys"]}' if n.get('keys') else ''), [])); ks and level.append((k, into[-1][1]))
        return out
    except (OSError, EOFError, TimeoutError): return []
def told_in(h):  # how many entries the menus tell at the moment: with a document open they are more (Kate begins with a page of welcome)
    if hasattr(S, 'menus'): return 0  # a Mac shows all of them all the time, some of them grey
    try:
        level = [e for e, _ in bar(h)]; n = 0
        for _ in range(2): kids = [ks for _, ks in S.look(level, True, 1, (0, 0), True)] if level else []; n += sum(map(len, kids)); level = [ks[0] for ks in kids if len(ks) == 1]  # Qt lays one without a name in between
        return n
    except (OSError, EOFError, TimeoutError): return 0
def menu_spots(h):  # where the words of the menu bar are on the screen: [(word, (x, y))]
    try: return [(n['name'], (n['bounds']['x'] + n['bounds']['width'] // 2, n['bounds']['y'] + n['bounds']['height'] // 2)) for _, n in bar(h) if n['bounds']['width']]
    except (OSError, EOFError, TimeoutError): return []
def filled_menus(h):  # some programs put into a menu what belongs there only when it is opened for the first time (Thunar). So each is opened once, as a person looks through them, and then they tell
    p = S.win(h).pid; up = lambda: {s.h for s in S.stack() if s.kind == 'menu' and s.pid == p}; had = was = up()
    for i, (_, (x, y)) in enumerate(menu_spots(h)[:16]):
        click(h, x, y) if not i else glide(x, y, .05); end = time.monotonic() + .5
        while (now := up()) in (had, was) and time.monotonic() < end: time.sleep(.015)
        if now == had and not i: break  # nothing unfolds here
        was = now
    for _ in range(3):
        if up() <= had: break
        press(h, 'escape'); settle(.02, .3)
    return menus(h)
def volume(to=None, mute=None):
    v = S.volume(to, mute)
    if not v: raise Fail('this computer has no loudspeaker')
    return v
COPIED = [0, 0.0]  # what number the clipboard had before something was copied last, and when that was
def on_board():  # what is on the clipboard: ('text', it), ('files', [paths]), ('picture', its bytes) or ('nothing', '')
    while time.monotonic() - COPIED[1] < 1.2 and S.number() == COPIED[0]: time.sleep(.02)  # it was asked for a moment ago and has not come yet
    return S.board()
def lay_down(what):  # text, a list of files, or a picture, onto the clipboard, to be pasted somewhere
    if isinstance(what, str): return S.lay(S.as_text(what.replace('\r\n', '\n')))
    if isinstance(what, bytes):
        if what[:2] == b'BM': import io; from PIL import Image; b = io.BytesIO(); Image.open(io.BytesIO(what)).save(b, 'PNG'); what = b.getvalue()
        return S.lay(S.as_picture(what))
    return S.lay(S.as_files(what))

# ---- starting programs
def shell(f): return f
def apps(): return S.apps()  # everything the menu can start: [(name, id)]
def meant(q): return S.meant(q)  # "calculator", "files", "browser": which program is that here? (its name, id)
def on_path(n): return S.shutil_which(n) if hasattr(S, 'shutil_which') else shutil.which(n)  # a program by the name of its file
def aimed(i): f, a = S.aimed(i); return f, shlex.join(a)  # the file behind an entry of the menu, and the words it is started with
def opener(f): return S.opener(f) if hasattr(S, 'opener') else ''  # which program opens a file like this one here: its file. '' when the system does not tell
def start(what, args=None, verb=None):  # a program, file, folder, entry of the menu or address. The number of its process when that is known
    what = str(what); what = what[16:] if what.startswith('shell:AppsFolder') else what; what = what.lstrip('\\')
    if verb == 'runas' and not hasattr(S, 'as_root'): raise Fail('here the system itself asks the person when a program needs the rights of an administrator: open it without the word admin', 'PERM_DENIED')
    try: return S.start(what, shlex.split(args) if isinstance(args, str) else args or (), *([True] if verb == 'runas' else []))
    except FileNotFoundError: raise Fail('there is no such program or file', 'APP_NOT_FOUND') from None
    except OSError as e: raise Fail(f'it could not be started: {e.strerror or e}') from None
def held_up(p): return S.held_up(p) if hasattr(S, 'held_up') else None  # why a program that was started shows nothing: 'password', or (how it ended, its last words)
def free_rights(): return hasattr(S, 'free_rights') and S.free_rights()  # does nobody ask for a password when something needs the rights of an administrator?
def of_root(p):  # does it run with the rights of the administrator?
    try: return (int(subprocess.run(['ps', '-o', 'uid=', '-p', str(p)], capture_output=True, text=True).stdout or -1) if MAC else os.stat(f'/proc/{p}').st_uid) == 0
    except (OSError, ValueError): return False
def admin(on):
    if not hasattr(S, 'admin'): raise Fail('here the system itself asks the person when something needs the rights of an administrator', 'PERM_DENIED')
    if e := S.admin(on): raise Fail(f'not set up: {e}')
def who(p): return os.path.basename(S.file(p)).lower(), ''
def born(p): return S.born(p)
def line_of(p): return shlex.join(S.line(p))  # with what a process was started
def parts(line):
    try: return shlex.split(line)
    except ValueError: return line.split()
def processes(): return S.processes()  # (number, that of the one that started it, name) of all that run
def kin(p, first, since):  # was this process started by pc, or by something pc has started (FIRST), since then? Many programs begin with a small one that only starts the real one under another name
    if born(p) < since - .5: return False
    up = {a: b for a, b, _ in processes()}; q = p
    for _ in range(8):
        b = up.get(q)
        if not b or born(b) > born(q): return False
        if b in (os.getpid(), first): return True
        q = b
    return False
def children(p):  # a process and its helpers: what it has started of its own kind
    rows = processes(); out = [p]; kind = next((n for a, _, n in rows if a == p), '')
    for x in out: out += [a for a, b, n in rows if b == x and n == kind and a not in out and born(a) >= born(x)]
    return out
def end(p, secs=4):  # ends a process and what it has started, and waits until it is gone
    all_ = children(p); till = time.monotonic() + secs
    for how, until in ((signal.SIGTERM, till - secs / 2), (signal.SIGKILL, till)):
        for x in all_:
            try: os.kill(x, how)
            except ProcessLookupError: pass
            except PermissionError:
                if not free_rights() or subprocess.run(['sudo', '-n', 'kill', f'-{int(how)}', str(x)], capture_output=True).returncode and S.alive(x): raise Fail('that program belongs to somebody else and cannot be ended', 'PERM_DENIED') from None
        while time.monotonic() < until:
            if not any(map(S.alive, all_)): return True
            time.sleep(.02)
    return False
def alive(p): return S.alive(p)
def fallen(p): return False
def last_crash(name, secs=600): return S.last_crash(name, secs)  # (when, in which file, which mistake); None when there was none
class Held:  # a process that is being used
    def __init__(s, p): s.pid = p; s.name = os.path.basename(S.file(p)); s.since = born(p)
    def crashed(s): return not (S.alive(s.pid) and abs(born(s.pid) - s.since) < 1) and bool(s.name) and bool(S.last_crash(s.name, 60))
def io(p): return S.io(p)
def behind(h): return h
