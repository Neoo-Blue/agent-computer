"""The pointer of pc: a drawn one, so that the person sees where something is being done, and by whom. The real mouse is at its place in no time; this one glides after it, rings at every
click, and goes away again when nothing is done for a while. Nobody ever waits for it. Windows only, plain ctypes; Pillow draws the picture.

  tell(who, points, click)   somebody has moved along these points, and pressed at the last one
  SEEN[0]                    True: it can be seen on pictures of the screen too (for a film). Otherwise it is left out of them, so that it is in nobody's way when a window is read"""
import collections, ctypes as C, ctypes.wintypes as W, math, threading, time
from pc_hands import bow
U = C.WinDLL('user32', use_last_error=True); G = C.WinDLL('gdi32'); K = C.WinDLL('kernel32'); H = C.c_void_p; SEEN = [False]
COLOURS = [((20, 104, 255), (70, 190, 255)), ((240, 92, 20), (255, 176, 60)), ((16, 150, 84), (90, 214, 130)), ((136, 58, 226), (206, 140, 255)), ((214, 32, 110), (255, 130, 176)), ((0, 140, 150), (80, 220, 220))]  # blue for the one who works alone; the others when several work at the same time
def sig(f, r, *a): f.restype = r; f.argtypes = a
class Class(C.Structure): _fields_ = [('style', C.c_uint), ('proc', H), ('a', C.c_int), ('b', C.c_int), ('inst', H), ('icon', H), ('cursor', H), ('brush', H), ('menu', W.LPCWSTR), ('name', W.LPCWSTR)]
class Blend(C.Structure): _fields_ = [('op', C.c_ubyte), ('flags', C.c_ubyte), ('alpha', C.c_ubyte), ('format', C.c_ubyte)]
class Head(C.Structure): _fields_ = [('size', W.DWORD), ('w', W.LONG), ('h', W.LONG), ('planes', W.WORD), ('bits', W.WORD), ('comp', W.DWORD), ('img', W.DWORD), ('x', W.LONG), ('y', W.LONG), ('used', W.DWORD), ('imp', W.DWORD)]
sig(U.DefWindowProcW, C.c_ssize_t, H, C.c_uint, C.c_size_t, C.c_ssize_t); sig(U.CreateWindowExW, H, W.DWORD, W.LPCWSTR, W.LPCWSTR, W.DWORD, C.c_int, C.c_int, C.c_int, C.c_int, H, H, H, H); sig(U.UpdateLayeredWindow, W.BOOL, H, H, C.POINTER(W.POINT), C.POINTER(W.SIZE), H, C.POINTER(W.POINT), W.DWORD, C.POINTER(Blend), W.DWORD)
sig(U.SetWindowPos, W.BOOL, H, H, C.c_int, C.c_int, C.c_int, C.c_int, C.c_uint); sig(U.ShowWindow, W.BOOL, H, C.c_int); sig(U.DestroyWindow, W.BOOL, H); sig(U.SetWindowDisplayAffinity, W.BOOL, H, W.DWORD); sig(U.GetDC, H, H); sig(U.ReleaseDC, C.c_int, H, H); sig(U.PeekMessageW, W.BOOL, C.POINTER(W.MSG), H, C.c_uint, C.c_uint, C.c_uint); sig(U.DispatchMessageW, C.c_ssize_t, C.POINTER(W.MSG)); sig(U.MsgWaitForMultipleObjects, W.DWORD, W.DWORD, C.POINTER(H), W.BOOL, W.DWORD, W.DWORD)
sig(G.CreateCompatibleDC, H, H); sig(G.DeleteDC, W.BOOL, H); sig(G.CreateDIBSection, H, H, H, C.c_uint, C.POINTER(H), H, W.DWORD); sig(G.SelectObject, H, H, H); sig(G.DeleteObject, W.BOOL, H); sig(K.CreateEventW, H, H, W.BOOL, W.BOOL, H); sig(K.SetEvent, W.BOOL, H); sig(K.GetModuleHandleW, H, W.LPCWSTR); sig(U.RegisterClassW, W.ATOM, C.POINTER(Class))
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

HAND = threading.Lock(); TOLD = collections.deque(); BELL = [None, None]  # what is new; the event that says so, and the thread that waits for it
def tell(who, points, click=True):  # comes back at once
    try:
        with HAND:
            TOLD.append((who, points, click))
            if not BELL[1] or not BELL[1].is_alive(): BELL[0] = BELL[0] or K.CreateEventW(None, False, False, None); BELL[1] = threading.Thread(target=run, name='pointer', daemon=True); BELL[1].start()
        K.SetEvent(BELL[0])
    except Exception: pass  # it is only for show
PROC = C.WINFUNCTYPE(C.c_ssize_t, H, C.c_uint, C.c_size_t, C.c_ssize_t)(lambda h, m, w, l: U.DefWindowProcW(h, m, w, l)); MADE = []
def run():
    try: z = C.WinDLL('user32').GetDpiForSystem() / 96
    except AttributeError: z = 1
    if not MADE: MADE.append(U.RegisterClassW(C.byref(Class(0, C.cast(PROC, H), 0, 0, K.GetModuleHandleW(None), None, None, None, None, 'pc pointer'))))
    all_ = {}; m = W.MSG(); last = time.monotonic()
    while True:
        while TOLD:
            who, points, click = TOLD.popleft(); last = time.monotonic()
            if who not in all_:
                if len(all_) >= len(COLOURS): old = min(all_, key=lambda k: all_[k][0].used); all_.pop(old)[0].gone()
                c = who % len(COLOURS); all_[who] = Pointer(COLOURS[c], z * (1.7 if SEEN[0] else 1)), c
            all_[who][0].told(points, click)
        busy = [r for p, _ in all_.values() if (r := p.step()) is not False]; now = time.monotonic()
        for k in [k for k, (p, _) in all_.items() if now - p.used > 30]: all_.pop(k)[0].gone()  # its colour is free for somebody else
        if not all_ and now - last > 60:
            with HAND:
                if not TOLD: BELL[1] = None; return
        wait = 8 if any(r is True for r in busy) else max(10, min(int(1000 * (2.5 - r)) for r in busy)) if busy else 5000
        U.MsgWaitForMultipleObjects(1, (H * 1)(BELL[0]), False, wait, 0x4FF)
        while U.PeekMessageW(C.byref(m), None, 0, 0, 1): U.DispatchMessageW(C.byref(m))
