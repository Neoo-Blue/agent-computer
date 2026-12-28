"""What pc shows the person: the pointer, a drawn one, so that they see where something is being done, and by whom. The real mouse is at its place in no time; this one glides after it, rings at every
click, and goes away again when nothing is done for a while. And the label: that the computer is being used, and the keys with which they take it over and give it back. Nobody ever waits for
either of them. Windows only, plain ctypes; Pillow draws the pictures.

  tell(who, points, click)   somebody has moved along these points, and pressed at the last one
  work(who, on, rest)        somebody works from now on. ON False: that ends in REST seconds, unless it is said again
  WISH[0]                    keys that the person has chosen for the label, '' for no label and no shortcut
  SEEN[0]                    True: both can be seen on pictures of the screen too (for a film). Otherwise they are left out of them, so that they are in nobody's way when a window is read"""
import collections, ctypes as C, ctypes.wintypes as W, math, threading, time
from pc_hands import bow
import pc_hands as P
U = C.WinDLL('user32', use_last_error=True); G = C.WinDLL('gdi32'); K = C.WinDLL('kernel32'); H = C.c_void_p; SEEN = [False]
COLOURS = [((20, 104, 255), (70, 190, 255)), ((240, 92, 20), (255, 176, 60)), ((16, 150, 84), (90, 214, 130)), ((136, 58, 226), (206, 140, 255)), ((214, 32, 110), (255, 130, 176)), ((0, 140, 150), (80, 220, 220))]  # blue for the one who works alone; the others when several work at the same time
def sig(f, r, *a): f.restype = r; f.argtypes = a
class Class(C.Structure): _fields_ = [('style', C.c_uint), ('proc', H), ('a', C.c_int), ('b', C.c_int), ('inst', H), ('icon', H), ('cursor', H), ('brush', H), ('menu', W.LPCWSTR), ('name', W.LPCWSTR)]
class Blend(C.Structure): _fields_ = [('op', C.c_ubyte), ('flags', C.c_ubyte), ('alpha', C.c_ubyte), ('format', C.c_ubyte)]
class Head(C.Structure): _fields_ = [('size', W.DWORD), ('w', W.LONG), ('h', W.LONG), ('planes', W.WORD), ('bits', W.WORD), ('comp', W.DWORD), ('img', W.DWORD), ('x', W.LONG), ('y', W.LONG), ('used', W.DWORD), ('imp', W.DWORD)]
sig(U.DefWindowProcW, C.c_ssize_t, H, C.c_uint, C.c_size_t, C.c_ssize_t); sig(U.CreateWindowExW, H, W.DWORD, W.LPCWSTR, W.LPCWSTR, W.DWORD, C.c_int, C.c_int, C.c_int, C.c_int, H, H, H, H); sig(U.UpdateLayeredWindow, W.BOOL, H, H, C.POINTER(W.POINT), C.POINTER(W.SIZE), H, C.POINTER(W.POINT), W.DWORD, C.POINTER(Blend), W.DWORD)
sig(U.SetWindowPos, W.BOOL, H, H, C.c_int, C.c_int, C.c_int, C.c_int, C.c_uint); sig(U.ShowWindow, W.BOOL, H, C.c_int); sig(U.DestroyWindow, W.BOOL, H); sig(U.SetWindowDisplayAffinity, W.BOOL, H, W.DWORD); sig(U.GetDC, H, H); sig(U.ReleaseDC, C.c_int, H, H); sig(U.PeekMessageW, W.BOOL, C.POINTER(W.MSG), H, C.c_uint, C.c_uint, C.c_uint); sig(U.DispatchMessageW, C.c_ssize_t, C.POINTER(W.MSG)); sig(U.MsgWaitForMultipleObjects, W.DWORD, W.DWORD, C.POINTER(H), W.BOOL, W.DWORD, W.DWORD)
sig(G.CreateCompatibleDC, H, H); sig(G.DeleteDC, W.BOOL, H); sig(G.CreateDIBSection, H, H, H, C.c_uint, C.POINTER(H), H, W.DWORD); sig(G.SelectObject, H, H, H); sig(G.DeleteObject, W.BOOL, H); sig(K.CreateEventW, H, H, W.BOOL, W.BOOL, H); sig(K.SetEvent, W.BOOL, H); sig(K.GetModuleHandleW, H, W.LPCWSTR); sig(U.RegisterClassW, W.ATOM, C.POINTER(Class))
sig(U.RegisterHotKey, W.BOOL, H, C.c_int, C.c_uint, C.c_uint); sig(U.UnregisterHotKey, W.BOOL, H, C.c_int); sig(U.GetWindowLongW, C.c_long, H, C.c_int); sig(U.SetWindowLongW, C.c_long, H, C.c_int, C.c_long); sig(U.GetForegroundWindow, H); sig(U.LoadCursorW, H, H, H); sig(U.SetCursor, H, H); sig(U.GetMessageExtraInfo, C.c_ssize_t); sig(K.CreateMutexW, H, H, W.BOOL, W.LPCWSTR); sig(K.CloseHandle, W.BOOL, H)
RINGS = 9; SIDE = 84; TIP = 34  # so many pictures of a ring that grows; the size of each, and where in it the point of the arrow lies

PICTURES = {}  # drawn once
def drawn(colour, z):  # the arrow, and the arrow with the ring in every size, one below the other, as BGRA with the colours multiplied by how solid they are
    if (colour, z) in PICTURES: return PICTURES[colour, z]
    from PIL import Image, ImageChops, ImageDraw, ImageFilter
    q = 3; n = round(SIDE * z); s = q * n / SIDE; big = (q * n, q * n); out = Image.new('RGBA', (n, n * (RINGS + 1))); shape = [(0, 0), (0, 25), (6.2, 19.4), (10.4, 28.6), (15.2, 26.4), (11.2, 17.4), (19, 16.6)]; at = [((TIP + x) * s, (TIP + y) * s) for x, y in shape]; box = tuple(round(v * s) for v in (TIP - 8, TIP - 8, SIDE, SIDE)); small = lambda im: im.resize((n, n), Image.BOX)
    body = Image.new('L', big); ImageDraw.Draw(body).polygon(at, 255); edge = Image.new('L', big); d = ImageDraw.Draw(edge); d.polygon(at, 255); d.line([*at, *at[:2]], 255, round(3.6 * s), 'curve'); shade = Image.new('L', big); shade.paste(edge, (round(1.2 * s), round(2 * s))); shade = small(shade).filter(ImageFilter.GaussianBlur(2.2 * z)).point(lambda v: v * 90 // 255); body, edge = small(body), small(edge)
    a, b = colour; fill = Image.new('RGB', (1, n)); [fill.putpixel((0, y), tuple(round(u + (v - u) * min(1, max(0, (y / z - TIP) / 27))) for u, v in zip(b, a))) for y in range(n)]; fill = fill.resize((n, n)); tint = lambda c, m: Image.merge('RGBA', (*(c if isinstance(c, Image.Image) else Image.new('RGB', (n, n), c)).split(), m))
    arrow = Image.alpha_composite(Image.alpha_composite(tint('black', shade), tint('white', edge)), tint(fill, body))
    for k in range(RINGS + 1):
        im = Image.new('RGBA', (n, n))
        if k:  # it grows and fades
            t = k / RINGS; r = (5 + 25 * (1 - (1 - t) ** 2)) * s; m = Image.new('L', big); d = ImageDraw.Draw(m); c = TIP * s; d.ellipse((c - r, c - r, c + r, c + r), round(80 * (1 - t)), round(240 * (1 - t) ** .8), round((3.6 - 1.6 * t) * s)); im = tint(a, small(m))
        out.paste(Image.alpha_composite(im, arrow), (0, k * n))
    r, g, b, a = out.split(); PICTURES[colour, z] = n, Image.merge('RGBA', (*(ImageChops.multiply(x, a) for x in (b, g, r)), a)).tobytes(); return PICTURES[colour, z]

class Pointer:  # one of them, in the thread that has made it
    def __init__(s, colour, z):
        s.h = U.CreateWindowExW(0x80000 | 0x20 | 0x80 | 0x8 | 0x8000000, 'pc pointer', None, 0x80000000, 0, 0, 1, 1, None, None, K.GetModuleHandleW(None), None); s.n, raw = drawn(colour, z); s.tip = TIP * z; d = U.GetDC(None); s.dc = G.CreateCompatibleDC(d); p = H(); s.bm = G.CreateDIBSection(d, C.byref(Head(40, s.n, -s.n * (RINGS + 1), 1, 32)), 0, C.byref(p), None, 0); C.memmove(p, raw, len(raw)); s.old = G.SelectObject(s.dc, s.bm); U.ReleaseDC(None, d)
        s.way = collections.deque(); s.x = s.y = None; s.t0 = s.rung = 0; s.used = time.monotonic(); s.up = False; s.seen = None; s.leg = None
    def gone(s): G.SelectObject(s.dc, s.old); G.DeleteObject(s.bm); G.DeleteDC(s.dc); U.DestroyWindow(s.h)
    def show(s, alpha):
        t = time.monotonic() - s.rung; k = 1 + int(t / .034) if t < .034 * RINGS else 0
        if s.seen != SEEN[0]: s.seen = SEEN[0]; U.SetWindowDisplayAffinity(s.h, 0 if s.seen else 0x11)
        U.UpdateLayeredWindow(s.h, None, C.byref(W.POINT(round(s.x - s.tip), round(s.y - s.tip))), C.byref(W.SIZE(s.n, s.n)), s.dc, C.byref(W.POINT(0, k * s.n)), 0, C.byref(Blend(0, 0, alpha, 1)), 2)
        if not s.up: s.up = True; U.SetWindowPos(s.h, H(-1), 0, 0, 0, 0, 0x53)  # on top, without taking the cursor from anybody
        return k
    def told(s, points, click):  # to the first of them it goes as a hand does, and from there along the line as it was drawn. Something that was carried from one place to another bends a little
        q = points if len(points) < 9 else [points[round(i * (len(points) - 1) / 8)] for i in range(9)]; s.way.extend((x, y, click and i == len(q) - 1, 60 if not i else 8 if len(q) == 2 else 0) for i, (x, y) in enumerate(q)); s.used = time.monotonic()
        while len(s.way) > 24: s.way.popleft()
    def step(s):  # one picture further. True as long as there is something to show
        now = time.monotonic()
        while not s.leg and s.way:
            x, y, click, most = s.way.popleft()
            if s.x is None: s.x, s.y = x - 60, y - 40
            d = math.hypot(x - s.x, y - s.y); behind = len(s.way); s.leg = bow((s.x, s.y), (x, y), most), now, min(.2, .06 + d / 9000) / (1 + .6 * behind), click  # the more there is to catch up with, the faster
        if s.leg:
            at, t0, secs, click = s.leg; t = min(1, (now - t0) / secs); s.x, s.y = at(1 - (1 - t) ** 3); s.used = now
            if t >= 1:
                s.leg = None
                if click: s.rung = now
        rest = now - s.used
        if s.x is None or rest > 2.9:
            if s.up: s.up = False; U.ShowWindow(s.h, 0); s.x = None
            return False
        k = s.show(255 if rest < 2.5 else round(255 * (2.9 - rest) / .4)); return bool(s.leg or s.way or k or rest > 2.5) or rest

# ---- the label
KEYS = ('ctrl+alt+esc', 'ctrl+alt+f12', 'ctrl+alt+f11', 'ctrl+shift+f12', 'ctrl+alt+pause')  # the first of them that no other program has. None with a letter: on many keyboards ctrl+alt is the key that writes the third sign
WORK = {}; SIGN = [None]; WISH = [None]; FORGOTTEN = 600  # WORK: who works -> until when that is to be seen, None as long as it goes on. FORGOTTEN: so many seconds after the last one who worked or waited the computer goes back by itself
FACES = {'works': ((20, 24, 31), (240, 243, 248), (70, 160, 255), 'An agent is using this computer', 'Take over'), 'theirs': ((255, 186, 58), (38, 26, 2), (150, 84, 0), 'You have taken over. The agent waits', 'Hand back'), 'back': ((20, 24, 31), (240, 243, 248), (72, 214, 130), 'Thank you. The agent goes on', 'Take over')}  # the colour of the plate, of the words, of the dot; what it says, and what the keys do
def plate(face, keys, z):  # (width, height, the picture as BGRA with the colours multiplied by how solid they are). Around the plate is room for its shadow
    if (face, keys, z) in PICTURES: return PICTURES[face, keys, z]
    from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
    ground, ink, dot, words, verb = FACES[face]; n = lambda v: round(v * z)
    def font(name, size):
        try: return ImageFont.truetype(name, n(size))
        except OSError: return ImageFont.load_default(n(size))
    plain, strong, small = font('segoeui.ttf', 15), font('seguisb.ttf', 15), font('seguisb.ttf', 12.5); caps = [k.capitalize() for k in keys.split('+')]; x = n(12) + n(18); rows = [('dot', x, n(9))]; x += n(9) + n(10)
    rows.append((words, x, plain)); x += round(plain.getlength(words)) + n(16)
    for c in caps: b = round(small.getlength(c)) + n(15); rows.append((c, x, b)); x += b + n(5)
    x += n(5); rows.append((verb, x, strong)); x += round(strong.getlength(verb)) + n(20); w, h = x + n(12), n(42) + n(24); q = 4; mid = n(12) + n(21); body = (n(12), n(12), w - n(12) - 1, h - n(12) - 1); soft = lambda f: (lambda m: (f(ImageDraw.Draw(m)), m.resize((w, h), Image.BOX))[1])(Image.new('L', (w * q, h * q))); box = lambda b: tuple(v * q for v in b)
    shape = soft(lambda d: d.rounded_rectangle(box(body), n(13) * q, 255)); shade = ImageChops.offset(shape, 0, n(3)).filter(ImageFilter.GaussianBlur(4 * z)).point(lambda v: v * 105 // 255); tint = lambda c, m: Image.merge('RGBA', (*Image.new('RGB', (w, h), c).split(), m)); im = Image.alpha_composite(tint((0, 0, 0), shade), tint(ground, shape.point(lambda v: v * 245 // 255)))
    lay = lambda c, m: Image.alpha_composite(im, tint(c, m)); im = lay(ink, soft(lambda d: d.rounded_rectangle(box(body), n(13) * q, None, 46, max(1, n(1)) * q))); im = lay(dot, soft(lambda d: d.ellipse(box((rows[0][1], mid - n(9) // 2, rows[0][1] + n(9), mid - n(9) // 2 + n(9))), 255)))
    for c, a, b in rows[2:-1]: r = (a, mid - n(12), a + b, mid + n(12)); im = lay(ink, soft(lambda d: d.rounded_rectangle(box(r), n(5) * q, 34, 110, max(1, n(1)) * q)))
    d = ImageDraw.Draw(im); [d.text((a, mid), c, ink, f, 'lm') for c, a, f in (rows[1], rows[-1])]; [d.text((a + b / 2, mid), c, ink, small, 'mm') for c, a, b in rows[2:-1]]
    r, g, b, a = im.split(); PICTURES[face, keys, z] = w, h, Image.merge('RGBA', (*(ImageChops.multiply(v, a) for v in (b, g, r)), a)).tobytes(); return PICTURES[face, keys, z]
class Sign:
    """The label at the lower edge of the screen. It takes no cursor and lets every click through, but for one of the person's own hand on it: that does what its keys do."""
    def __init__(s, z): s.z = z; s.h = U.CreateWindowExW(0x80000 | 0x20 | 0x80 | 0x8 | 0x8000000, 'pc sign', None, 0x80000000, 0, 0, 1, 1, None, None, K.GetModuleHandleW(None), None); s.keys = ''; s.up = False; s.face = s.drawn = s.one = s.seen = s.front = None; s.place = 0, 0, 0, 0; s.was = False; s.thanks = 0; s.last = time.monotonic(); s.thin = True; s.wish = None
    def said(s): return f'{FACES[s.face][3]}  {s.keys}  {FACES[s.face][4]}' if s.face else ''
    def let(s, through):  # does the mouse go through it?
        x = U.GetWindowLongW(s.h, -20); s.thin = through; U.SetWindowLongW(s.h, -20, x | 0x20 if through else x & ~0x20)
    def rise(s):  # one label is enough, whoever works, and its keys are taken only as long as it is to be seen
        s.wish = WISH[0]; s.one = K.CreateMutexW(None, False, 'Local\\pc-sign')
        if C.get_last_error() == 183: K.CloseHandle(s.one); s.one = None; return False
        s.keys = next((k for k in ([WISH[0]] if WISH[0] else []) + list(KEYS) if (q := P.shortcut(k)) and U.RegisterHotKey(s.h, 1, *q)), '')
        s.keys and belongs(s.keys); s.drawn = None; return True
    def sink(s):
        if s.one: s.up = False; s.face = None; U.ShowWindow(s.h, 0); U.UnregisterHotKey(s.h, 1); K.CloseHandle(s.one); s.one = None; s.thin or s.let(True)
        return False
    def gone(s): s.sink(); U.DestroyWindow(s.h)
    def step(s):  # how it stands now. True as long as it is to be seen
        now = time.monotonic(); theirs = P.yours()
        for k in [k for k, t in list(WORK.items()) if t is not None and t <= now]: WORK.pop(k, None)
        if WORK or not theirs: s.last = now
        elif now - s.last > FORGOTTEN: P.hand_over(False); theirs = False
        if s.was and not theirs: s.thanks = now + 2.5
        s.was = theirs
        if WISH[0] == '' and not theirs or not (WORK or theirs): return s.sink()
        if s.one and s.wish != WISH[0]: s.sink()  # they want other keys from now on
        if not s.one and not s.rise(): return False
        s.face = 'theirs' if theirs else 'back' if now < s.thanks else 'works'; f = U.GetForegroundWindow(); w, h, raw = plate(s.face, s.keys, s.z); l, t, b, u = P.room(f); at = l + (b - w) // 2, t + u - h - round(4 * s.z)
        if s.seen != SEEN[0]: s.seen = SEEN[0]; U.SetWindowDisplayAffinity(s.h, 0 if s.seen else 0x11)
        if s.drawn != (s.face, at): s.draw(at, w, h, raw)
        if s.front != f: s.front = f; U.SetWindowPos(s.h, H(-1), 0, 0, 0, 0, 0x53)  # whatever has come up since: it stays on top
        x, y = P.whereabouts(); m = round(12 * s.z); over = at[0] + m <= x < at[0] + w - m and at[1] + m <= y < at[1] + h - m and not P.ours()
        if over == s.thin: s.let(not over)
        s.up = True; return True
    def draw(s, at, w, h, raw):
        d = U.GetDC(None); dc = G.CreateCompatibleDC(d); p = H(); bm = G.CreateDIBSection(d, C.byref(Head(40, w, -h, 1, 32)), 0, C.byref(p), None, 0); C.memmove(p, raw, len(raw)); old = G.SelectObject(dc, bm)
        U.UpdateLayeredWindow(s.h, None, C.byref(W.POINT(*at)), C.byref(W.SIZE(w, h)), dc, C.byref(W.POINT(0, 0)), 0, C.byref(Blend(0, 0, 255, 1)), 2); G.SelectObject(dc, old); G.DeleteObject(bm); G.DeleteDC(dc); U.ReleaseDC(None, d); s.drawn = s.face, at; s.place = *at, w, h; U.SetWindowPos(s.h, H(-1), 0, 0, 0, 0, 0x53)
def belongs(keys):  # nobody but the person presses these, whether the label is to be seen at the moment or not
    m, v = P.combo(keys, P.tongue()); P.TAKES[0] = set(m), v
belongs(KEYS[0])
def heard(h, m, w, l):  # what Windows tells the label
    if m == 0x21: return 3  # a click on it takes the cursor from nobody
    if m == 0x20: U.SetCursor(U.LoadCursorW(None, 32649)); return 1
    if m == 0x312 or m == 0x202 and U.GetMessageExtraInfo() != P.MARK: P.hand_over(not P.yours()); return 0
    return U.DefWindowProcW(h, m, w, l)
def thin(f):  # the label lies where something is to be pressed: the click goes through it
    if (s := SIGN[0]) and f and f == s.h: s.let(True)
P.COVER[0] = thin

HAND = threading.Lock(); TOLD = collections.deque(); BELL = [None, None]  # what is new; the event that says so, and the thread that waits for it
def ring():
    if not BELL[1] or not BELL[1].is_alive(): BELL[0] = BELL[0] or K.CreateEventW(None, False, False, None); BELL[1] = threading.Thread(target=run, name='pointer', daemon=True); BELL[1].start()
    K.SetEvent(BELL[0])
def tell(who, points, click=True):  # comes back at once
    try:
        with HAND: TOLD.append((who, points, click)); ring()
    except Exception: pass  # it is only for show
def work(who, on=True, rest=20.0):
    try:
        with HAND:
            WORK[who] = None if on else time.monotonic() + rest
            if not (SIGN[0] and SIGN[0].up): ring()  # else it looks by itself
    except Exception: pass
TALK = C.WINFUNCTYPE(C.c_ssize_t, H, C.c_uint, C.c_size_t, C.c_ssize_t); PROC, EARS = TALK(lambda h, m, w, l: U.DefWindowProcW(h, m, w, l)), TALK(heard); MADE = []
def run():
    try: z = C.WinDLL('user32').GetDpiForSystem() / 96
    except AttributeError: z = 1
    if not MADE: MADE.extend(U.RegisterClassW(C.byref(Class(0, C.cast(f, H), 0, 0, K.GetModuleHandleW(None), None, None, None, None, name))) for f, name in ((PROC, 'pc pointer'), (EARS, 'pc sign')))
    all_ = {}; m = W.MSG(); last = time.monotonic(); s = SIGN[0] = Sign(z)
    while True:
        while TOLD:
            who, points, click = TOLD.popleft(); last = time.monotonic()
            if who not in all_:
                if len(all_) >= len(COLOURS): old = min(all_, key=lambda k: all_[k][0].used); all_.pop(old)[0].gone()
                c = who % len(COLOURS); all_[who] = Pointer(COLOURS[c], z * (1.7 if SEEN[0] else 1)), c
            all_[who][0].told(points, click)
        busy = [r for p, _ in all_.values() if (r := p.step()) is not False]; now = time.monotonic()
        for k in [k for k, (p, _) in all_.items() if now - p.used > 30]: all_.pop(k)[0].gone()  # its colour is free for somebody else
        try: up = s.step()
        except Exception: up = s.sink()  # it is only a label: the pointer goes on without it, and so does the work
        if not all_ and not up and not WORK and now - last > 60:
            with HAND:
                if not TOLD and not WORK: s.gone(); SIGN[0] = BELL[1] = None; return
        wait = min(8 if any(r is True for r in busy) else max(10, min(int(1000 * (2.5 - r)) for r in busy)) if busy else 5000, 100 if up else 1000 if WORK or s.was else 5000)
        U.MsgWaitForMultipleObjects(1, (H * 1)(BELL[0]), False, wait, 0x4FF)
        while U.PeekMessageW(C.byref(m), None, 0, 0, 1): U.DispatchMessageW(C.byref(m))
