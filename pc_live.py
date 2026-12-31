"""What goes on by itself: games, films, machines to watch. The screen as it is at this moment, straight from the graphics card, sixty times in a second.

  Camera().take(x, y, w, h, after, secs)   that part of the screen as BGRX, and when it came to the screen (time.perf_counter). AFTER: only one that is newer than this, waited for SECS at most
  find(p, piece)                           where a small picture is to be found in a large one
  stays(pics), lives(pics), effect(a, b)   what keeps its place while the view goes round, what moves by itself, and what a key has done: getting to know a game that nobody has explained
  cells(p, columns, rows)                  a field of a game as colours: rows, columns, (red, green, blue), each from the middle of its cell
  blobs(p, colour)                         where something of this colour is; moved(a, b)  how far the view has moved from one picture to the next
  View(look, turn, wide)                   a view that the mouse turns, as in a game: .aim(x, y, p) brings a point of a picture to its middle, .circle() finds out how far the mouse goes for once round
  Film                                     the last seconds of what a program saw and pressed, for finding out what went wrong

Windows hands over every new picture of a screen (Desktop Duplication, since Windows 8). Copying from the screen in the old way takes one or several pictures' time for each look, however small the part is.
Where it does not work (another person's session, some remote desktops) Camera raises OSError, and the old way has to do."""
import collections, ctypes as C, ctypes.wintypes as W, math, threading, time

class GUID(C.Structure): _fields_ = [('a', C.c_uint32), ('b', C.c_uint16), ('c', C.c_uint16), ('d', C.c_ubyte * 8)]
def guid(s): p = s.split('-'); return GUID(int(p[0], 16), int(p[1], 16), int(p[2], 16), (C.c_ubyte * 8)(*bytes.fromhex(p[3] + p[4])))
class Out(C.Structure): _fields_ = [('name', C.c_wchar * 32), ('at', W.RECT), ('on', W.BOOL), ('turned', C.c_uint), ('monitor', C.c_void_p)]
class Info(C.Structure): _fields_ = [('shown', C.c_longlong), ('mouse', C.c_longlong), ('count', C.c_uint), ('coalesced', W.BOOL), ('protected', W.BOOL), ('px', C.c_long), ('py', C.c_long), ('pshown', W.BOOL), ('meta', C.c_uint), ('shape', C.c_uint)]
class Tex(C.Structure): _fields_ = [('w', C.c_uint), ('h', C.c_uint), ('mips', C.c_uint), ('many', C.c_uint), ('format', C.c_uint), ('samples', C.c_uint), ('quality', C.c_uint), ('use', C.c_uint), ('bind', C.c_uint), ('cpu', C.c_uint), ('misc', C.c_uint)]
class Mapped(C.Structure): _fields_ = [('p', C.c_void_p), ('row', C.c_uint), ('depth', C.c_uint)]
class Box(C.Structure): _fields_ = [('l', C.c_uint), ('t', C.c_uint), ('front', C.c_uint), ('r', C.c_uint), ('b', C.c_uint), ('back', C.c_uint)]
P = C.c_void_p; TIMEOUT, LOST = 0x887A0027, 0x887A0026; FACTORY, OUTPUT, TEXTURE = map(guid, ('770aae78-f26f-4dba-a829-253c83d1b387', '00cddea8-939b-4b83-a340-a685226666cc', '6f15aaf2-d208-4e89-9ab4-489535d34f9c'))
def call(o, i, *a):  # the method number I of a COM object. A: (type, value). Its answer as a number without a sign
    return C.WINFUNCTYPE(C.c_long, P, *[t for t, _ in a])(C.cast(C.cast(o, C.POINTER(P))[0], C.POINTER(P))[i])(o, *[v for _, v in a]) & 0xffffffff
def drop(*os):
    for o in os:
        if o: C.WINFUNCTYPE(C.c_ulong, P)(C.cast(C.cast(o, C.POINTER(P))[0], C.POINTER(P))[2])(o)
def need(hr, what):
    if hr >= 0x80000000: raise OSError(f'{what}: 0x{hr:08X}')

class Screen:  # one monitor. Its newest picture stays on the card, so that parts of it can be fetched at any time
    def __init__(s, x, y):
        s.dup = s.dev = s.ctx = s.full = s.part = s.mips = s.eye = None; s.size = None; s.fresh = True; s.when = 0.0; s.new = False; f, a, o, one = P(), P(), P(), P()
        need(C.WinDLL('dxgi').CreateDXGIFactory1(C.byref(FACTORY), C.byref(f)) & 0xffffffff, 'no graphics')
        try:
            i = 0
            while not one and call(f, 12, (C.c_uint, i), (P, C.addressof(a))) == 0:
                j = 0
                while not one and call(a, 7, (C.c_uint, j), (P, C.addressof(o))) == 0:
                    d = Out(); call(o, 7, (P, C.addressof(d))); r = d.at
                    if r.left <= x < r.right and r.top <= y < r.bottom:
                        if d.turned > 1: raise OSError('the screen stands on its side')
                        s.at = r.left, r.top, r.right - r.left, r.bottom - r.top; need(call(o, 0, (P, C.addressof(OUTPUT)), (P, C.addressof(one))), 'too old')
                    drop(o); o = P(); j += 1
                if one:
                    s.dev, s.ctx = P(), P(); make = C.WinDLL('d3d11').D3D11CreateDevice; make.argtypes = [P, C.c_uint, P, C.c_uint, P, C.c_uint, C.c_uint, P, P, P]; make.restype = C.c_long
                    need(make(a, 0, None, 0, None, 0, 7, C.byref(s.dev), None, C.byref(s.ctx)) & 0xffffffff, 'no graphics device'); s.dup = P(); need(call(one, 22, (P, s.dev), (P, C.addressof(s.dup))), 'the screen is not handed over')
                drop(a); a = P(); i += 1
            if not s.dup: raise OSError('no such screen')
        except BaseException: s.close(); raise
        finally: drop(one, o, a, f)
        s.zero = time.perf_counter(); q = C.c_longlong(); C.windll.kernel32.QueryPerformanceCounter(C.byref(q)); z = C.c_longlong(); C.windll.kernel32.QueryPerformanceFrequency(C.byref(z)); s.count, s.rate = q.value, z.value  # both count the same clock
    def texture(s, w, h, use, cpu, format=87, mips=1, bind=0, misc=0):
        t = P(); d = Tex(w, h, mips, 1, format, 1, 0, use, bind, cpu, misc); need(call(s.dev, 5, (P, C.addressof(d)), (P, None), (P, C.addressof(t))), 'no room for a picture'); return t
    def next(s, ms):  # waits for a new picture. True when there is one
        i, r = Info(), P(); hr = call(s.dup, 8, (C.c_uint, max(0, int(ms))), (P, C.addressof(i)), (P, C.addressof(r)))
        if hr == TIMEOUT: return False
        need(hr, 'the screen was taken away')
        try:
            if not i.shown: return False  # only the pointer has moved. Or it has just begun: the very first thing Windows hands over is empty and black, the screen itself comes a few milliseconds after it
            t = P(); need(call(r, 0, (P, C.addressof(TEXTURE)), (P, C.addressof(t))), 'no picture')
            try:
                if not s.full:
                    d = Tex(); C.WINFUNCTYPE(None, P, P)(C.cast(C.cast(t, C.POINTER(P))[0], C.POINTER(P))[10])(t, C.addressof(d))
                    if d.format not in (87, 91): raise OSError(f'colours of another kind ({d.format})')
                    s.size = d.w, d.h; s.format = d.format; s.full = s.texture(d.w, d.h, 0, 0, d.format)
                C.WINFUNCTYPE(None, P, P, P)(C.cast(C.cast(s.ctx, C.POINTER(P))[0], C.POINTER(P))[47])(s.ctx, s.full, t)
            finally: drop(t)
            s.fresh = True
            s.when = s.zero + (i.shown - s.count) / s.rate; return True
        finally: drop(r); call(s.dup, 14)
    def less(s, x, y, w, h, level):  # the same, but half, a quarter or an eighth as wide and high: the card itself makes it smaller, each point the middle of those it stands for. A sixteenth of the points is a sixteenth of the work for whoever looks at it
        if not s.mips:
            s.mips = s.texture(*s.size, 0, 0, s.format, 4, 0x28, 1); e = P(); need(call(s.dev, 7, (P, s.mips), (P, None), (P, C.addressof(e))), 'no smaller pictures'); s.eye = e; s.fresh = True
        f = C.WINFUNCTYPE(None, P, P, C.c_uint, C.c_uint, C.c_uint, C.c_uint, P, C.c_uint, P)(C.cast(C.cast(s.ctx, C.POINTER(P))[0], C.POINTER(P))[46])
        if s.fresh: f(s.ctx, s.mips, 0, 0, 0, 0, s.full, 0, None); C.WINFUNCTYPE(None, P, P)(C.cast(C.cast(s.ctx, C.POINTER(P))[0], C.POINTER(P))[54])(s.ctx, s.eye); s.fresh = False
        return s.piece(x >> level, y >> level, w >> level, h >> level, s.mips, level)
    def piece(s, x, y, w, h, of=None, level=0):  # a part of the newest picture
        if not s.part or s.room[0] < w or s.room[1] < h: drop(s.part); s.room = max(w, 64), max(h, 64); s.part = s.texture(*s.room, 3, 0x20000, s.format)
        b = Box(x, y, 0, x + w, y + h, 1); m = Mapped(); C.WINFUNCTYPE(None, P, P, C.c_uint, C.c_uint, C.c_uint, C.c_uint, P, C.c_uint, P)(C.cast(C.cast(s.ctx, C.POINTER(P))[0], C.POINTER(P))[46])(s.ctx, s.part, 0, 0, 0, 0, of or s.full, level, C.addressof(b))
        need(call(s.ctx, 14, (P, s.part), (C.c_uint, 0), (C.c_uint, 1), (C.c_uint, 0), (P, C.addressof(m))), 'the picture cannot be read')
        try:
            raw = C.string_at(m.p, m.row * h) if m.row == 4 * w else b''.join(C.string_at(m.p + m.row * k, 4 * w) for k in range(h)); return raw
        finally: C.WINFUNCTYPE(None, P, P, C.c_uint)(C.cast(C.cast(s.ctx, C.POINTER(P))[0], C.POINTER(P))[15])(s.ctx, s.part, 0)
    def close(s): drop(s.eye, s.mips, s.part, s.full, s.dup, s.ctx, s.dev); s.eye = s.mips = s.part = s.full = s.dup = s.ctx = s.dev = None

class Camera:
    def __init__(s): s.screens = {}; s.lock = threading.Lock(); s.used = 0
    def screen(s, x, y):
        k = next((k for k, q in s.screens.items() if q.at[0] <= x < q.at[0] + q.at[2] and q.at[1] <= y < q.at[1] + q.at[3]), None)
        if k is None: q = Screen(x, y); k = q.at; s.screens[k] = q
        return s.screens[k]
    def take(s, x, y, w, h, after=None, secs=0.0, level=0):
        """(BGRX, when it came to the screen). LEVEL 1, 2 or 3: half, a quarter, an eighth as wide and high. With AFTER None when nothing newer than that came within SECS."""
        end = time.perf_counter() + secs
        with s.lock:
            s.used = time.perf_counter()
            for again in (True, False):
                try:
                    q = s.screen(x + w // 2, y + h // 2); X, Y, B, H = q.at
                    if x < X or y < Y or x + w > X + B or y + h > Y + H: raise OSError('it does not lie on one screen')
                    while q.next(0): pass  # all that has come since the last time: only the newest one counts
                    while not q.full or after is not None and q.when <= after:
                        left = (end if q.full else s.used + .5) - time.perf_counter()
                        if left <= 0:
                            if q.full: return None, q.when
                            raise OSError('no picture came')
                        q.next(min(left, .05) * 1000 + 1)
                    return (q.less(x - X, y - Y, w, h, level) if level else q.piece(x - X, y - Y, w, h)), q.when
                except OSError as e:
                    [q.close() for q in s.screens.values()]; s.screens.clear()  # another resolution, the question of Windows for an administrator, a game that has taken the whole screen: from the beginning
                    if not again or f'{LOST:08X}' not in str(e): raise
    def close(s):
        with s.lock: [q.close() for q in s.screens.values()]; s.screens.clear()

def cells(p, columns, rows):
    import numpy as np
    h, w = p.shape[:2]; y, x = [np.clip(((np.arange(n) + .5) * z / n).astype(int), 0, z - 1) for n, z in ((rows, h), (columns, w))]; d = max(1, int(min(h / rows, w / columns) * .2))
    q = np.stack([p[np.clip(y + a, 0, h - 1)[:, None], np.clip(x + b, 0, w - 1)[None, :]] for a in (-d, 0, d) for b in (-d, 0, d)]); return np.median(q, axis=0).astype(np.uint8)  # nine points round the middle: a line or a shine in one of them does not count

def blobs(p, colour=None, near=60, least=12, step=None):
    """Where something of this colour is: [(x, y, width, height, how many points)], the largest first, x and y its middle in points of the picture.
    P: a picture from pixels(), with COLOUR (red, green, blue) and NEAR, how far off it may be; or a field of True and False that you have made yourself, such as p[:, :, 0] > 200."""
    import numpy as np
    k = step or max(1, round(max(p.shape[:2]) / 400)); q = np.asarray(p)[::k, ::k]; m = q.astype(bool) if q.ndim == 2 else np.logical_and.reduce([(q[:, :, i] >= max(0, c - near)) & (q[:, :, i] <= min(255, c + near)) for i, c in enumerate(colour)])
    edge = np.diff(np.pad(m.astype(np.int8), ((0, 0), (1, 1))), axis=1); ys, a = np.nonzero(edge == 1); _, b = np.nonzero(edge == -1); up = list(range(len(ys)))  # every stretch of a row: from A to B
    def root(i):
        while up[i] != i: up[i] = up[up[i]]; i = up[i]
        return i
    first = np.searchsorted(ys, np.arange(m.shape[0] + 1)); A, B = a.tolist(), b.tolist()
    for y in range(1, m.shape[0]):  # those that touch in two rows belong together
        i, j = int(first[y - 1]), int(first[y]); i1, j1 = j, int(first[y + 1])
        while i < i1 and j < j1:
            if A[i] <= B[j] and A[j] <= B[i]: up[root(j)] = root(i)
            if B[i] < B[j]: i += 1
            else: j += 1
    got = {}
    for i, y in enumerate(ys.tolist()):
        g = got.setdefault(root(i), [0, 0, 0, 9 ** 9, 0, 9 ** 9, 0]); n = B[i] - A[i]; g[0] += n; g[1] += n * (A[i] + B[i] - 1) / 2; g[2] += n * y; g[3] = min(g[3], A[i]); g[4] = max(g[4], B[i]); g[5] = min(g[5], y); g[6] = max(g[6], y + 1)
    return sorted(((round(g[1] / g[0] * k + k / 2), round(g[2] / g[0] * k + k / 2), (g[4] - g[3]) * k, (g[6] - g[5]) * k, g[0] * k * k) for g in got.values() if g[0] * k * k >= least), key=lambda r: -r[4])
def free(u, v, most):  # what does not stand still: False round everything that has edges and is the same in both pictures
    import numpy as np
    few = lambda m: np.lib.stride_tricks.sliding_window_view(np.pad(m.astype(np.float32), 2), (5, 5)).mean((2, 3)); e = np.abs(np.diff(u, axis=1, append=u[:, -1:])) + np.abs(np.diff(u, axis=0, append=u[-1:])) > 20; return few(e & (np.abs(u - v) < 10)) <= most * few(e)
def moved(a, b, loose=False):
    """How far what is seen has moved from picture A to picture B: (to the right, down) in points. For finding out what a turn of the mouse does, or how far a page has scrolled.
    LOOSE: what has edges and stands still in both is left out: what is held in the hand, a compass, a cross in the middle. Otherwise that fits best, and nothing seems to move. (0, 0) when the rest does not fit either."""
    import numpy as np
    k = max(1, round(max(a.shape[:2]) / 250)); u, v = (q.reshape(*q.shape[:2], -1).mean(2, dtype=np.float32) for q in (np.asarray(p)[::k, ::k] for p in (a, b))); h, w = u.shape; soft = np.outer(np.hanning(h), np.hanning(w)).astype(np.float32); near = {(0, 0)}; on = None
    if loose: on = free(u, v, .6); soft = soft * on
    for axis in (1, 0):  # upright edges tell how far to the side, level ones how far up or down. A horizon says nothing about the side, and together they would hide what moves
        x, y = (np.fft.rfft2(np.diff(q, axis=axis, append=q[:, -1:] if axis else q[-1:]) * soft) for q in (u, v)); f = np.conj(x) * y; m = np.abs(f); c = np.fft.irfft2(f / (np.sqrt(m) + 1e-3 * np.sqrt(m.max()) + 1e-9), s=(h, w))
        for _ in range(4 if loose else 2): i, j = np.unravel_index(int(np.argmax(c)), c.shape); near.add((int(j - w if j > w // 2 else j), int(i - h if i > h // 2 else i))); c[max(0, i - 3):i + 4, max(0, j - 3):j + 4] = -9e9
    def fits(d):  # laid over each other like that, are they the same? What goes right across from edge to edge does not count
        dx, dy = d; n, m = w - abs(dx), h - abs(dy)
        if n < w // 5 or m < h // 5: return -1.0
        A, B = ((slice(max(0, -y), max(0, -y) + m), slice(max(0, -x), max(0, -x) + n)) for x, y in ((dx, dy), (-dx, -dy)))
        if loose:
            g = on[A] & on[B]; many = lambda z, i: (z * g).sum(i, keepdims=True) / (g.sum(i, keepdims=True) + 1e-6); p, q = ((z - many(z, 0)) * g for z in (z - many(z, 1) for z in (u[A], v[B])))
            if (n := g.sum()) < .1 * w * h: return -1.0
            m = 1
        else: p, q = (z - z.mean(1, keepdims=True) - z.mean(0, keepdims=True) + z.mean() for z in (u[A], v[B]))
        return float((p * q).sum() / (np.sqrt((p * p).sum() * (q * q).sum()) + 1e-6)) * (n * m / w / h) ** .1
    dx, dy = max(near, key=fits); top = fits((dx, dy))
    if loose and top < .25: return 0, 0
    between = lambda l, r: 0 if l < -.9 or r < -.9 or l - 2 * top + r > -1e-9 else max(-.5, min(.5, .5 * (l - r) / (l - 2 * top + r)))  # and between two points of the rough picture
    return (round((dx + between(fits((dx - 1, dy)), fits((dx + 1, dy)))) * k), round((dy + between(fits((dx, dy - 1)), fits((dx, dy + 1)))) * k)) if k > 1 else (dx, dy)
def nodded(a, b):
    """How far a view has turned up or down, in points; 0 when it has not. Then all of it goes the same way. In some games the mouse walks: that brings what lies above the middle up and what lies below it down."""
    h = len(a) // 2; w, u, v = (moved(a[i], b[i], True)[1] for i in (slice(None), slice(h), slice(h, None))); return w if w and max(u / w, v / w) > .7 and min(u / w, v / w) >= 0 else 0
def turned(a, b, fs=(.38, .5, .62, .8), loose=False):
    """How far a view has turned to the side from picture A to picture B: (how far what was in the middle has moved to the right, in points; how well that fits, 0 to 1; how far away the picture is, in widths of it: the best of FS; {each of FS: how well it fits}).
    A turn does not push a picture aside, it moves the edges further than the middle: every column is looked for where it has to be then. Bars above and below are left out.
    LOOSE: so is what has edges and stands still in both, a tool in the hand, a compass: it says that nothing has turned. Unless that is nearly everything: then nothing has."""
    import numpy as np
    h, w = a.shape[:2]; k = max(1, round(w / 160)); rows = slice(int(.1 * h), int(.66 * h), max(1, h // 45)); u, v = (np.asarray(p)[rows, k // 2::k].reshape(len(range(*rows.indices(h))), -1, 3 if a.ndim == 3 else 1).mean(2, dtype=np.float32) for p in (a, b)); n = u.shape[1]; best = (-1.0, 0.0, fs[0]); each = {}; m = n // 10
    def sharp(q): q = q - q.mean(1, keepdims=True); c = np.cumsum(np.pad(q, ((0, 0), (m + 1, m)), mode='edge'), 1); return q - .7 * (c[:, 2 * m + 1:] - c[:, :-2 * m - 1]) / (2 * m + 1)
    on = free(u, v, .4) if loose else np.ones(u.shape, bool); u, v = sharp(u), sharp(v)
    if (u * u * on).sum() < .1 * (u * u).sum(): on[:] = True
    on = on.astype(np.float32); u, v = u * on, v * on; x = np.arange(n) - (n - 1) / 2; S = np.arange(-int(.46 * n), int(.46 * n) + 1); q = np.arange(n); all_ = float(on.sum()); much = min(1.0, math.sqrt(min(float((u * u).sum()), float((v * v).sum())) / all_) / 2.5)  # a bare wall fits whatever is laid over it
    uv, uu, vv, both = u.T @ v, (u * u).T @ on, on.T @ (v * v), on.T @ on  # every column of the one with every column of the other
    for g in fs:
        f = g * n; t = np.tan(np.clip(np.arctan(x / f)[None] + np.arctan(S / f)[:, None], -1.45, 1.45)) * f + (n - 1) / 2; i = np.rint(t).astype(int); ok = (i >= 0) & (i < n); i = np.clip(i, 0, n - 1); part = ok.mean(1); laid = lambda z: (z[q, i] * ok).sum(1); c = laid(uv) / (np.sqrt(laid(uu) * laid(vv)) + 1e-3); c = np.where((part > .35) & (laid(both) > .25 * all_), c * part ** .15, -1); c = c * much; j = int(c.argmax()); each[g] = float(c[j])
        if c[j] > best[0]: z = .5 * (c[j - 1] - c[j + 1]) / (c[j - 1] - 2 * c[j] + c[j + 1] - 1e-9) if 0 < j < len(S) - 1 and min(c[j - 1], c[j + 1]) > -.5 else 0.0; best = float(c[j]), float(S[j] + max(-.5, min(.5, z))), g  # and between two points
    return best[1] * k, max(0.0, best[0]), best[2], each

def middle(a, b, t, f0):
    """How far away the picture is, in its own points, when the view has turned to the right by T (radians) from picture A to picture B: what was in the middle has moved to the left by that distance times the tangent of T. Only the middle is asked, a fifth of the width: there it hardly matters which distance is meant, while the edges fit several of them nearly alike. F0: the distance it is thought to be. None when nothing fits well."""
    import numpy as np
    g = lambda p: np.asarray(p).reshape(*p.shape[:2], -1).mean(2, dtype=np.float32); u, v = g(a), g(b); h, w = u.shape; m = max(4, round(.1 * w)); X = np.arange(-m, m + 1); Y = np.arange(-int(.3 * h), int(.14 * h), 2); cx, cy = (w - 1) / 2, (h - 1) / 2; x0 = np.rint(cx + X).astype(int); p = u[np.rint(cy + Y).astype(int)][:, x0]; p = p - p.mean(1, keepdims=True); n = float((p * p).sum()); best = []
    if n < 4 * p.size: return None
    for f in f0 * np.exp(np.linspace(-.3, .3, 121)):
        turn = np.arctan(X / f) - t; x = cx + f * np.tan(turn); i = np.floor(x).astype(int)
        if x[0] < 0 or x[-1] >= w - 1: best.append((-1.0, f)); continue
        e = x - i; c = []
        for tall in (np.ones(len(X)), np.cos(np.arctan(X / f)) / np.cos(turn)):   # what goes to the edge grows there; not in every program
            y = np.clip(cy + Y[:, None] * tall[None], 0, h - 2); j = np.floor(y).astype(int); d = y - j; q = (v[j, i] * (1 - e) + v[j, i + 1] * e) * (1 - d) + (v[j + 1, i] * (1 - e) + v[j + 1, i + 1] * e) * d; q = q - q.mean(1, keepdims=True); c.append(float((p * q).sum()) / (math.sqrt(n * float((q * q).sum())) + 1e-6))
        best.append((max(c), f))
    c = [q[0] for q in best]; i = int(np.argmax(c))
    if c[i] < .5 or not 0 < i < len(c) - 1: return None
    z = .5 * (c[i - 1] - c[i + 1]) / (c[i - 1] - 2 * c[i] + c[i + 1] - 1e-9); return float(best[i][1] * math.exp(.005 * max(-.5, min(.5, z))))

def arc(dx, dy, most=187):
    """A turn of the view as a wrist makes it, in pieces that follow one another: never quite straight, but a little further up in the middle, by a twentieth, and never much. Together they are exactly as much."""
    d = math.hypot(dx, dy); n = 1 if d < 40 else max(2 if d < 120 else 3, math.ceil(d / most)); up = math.copysign(4 * min(.05, 150 / max(d, 1)), dx + .5); at = [(round(dx * e + dy * up * e * (1 - e)), round(dy * e - dx * up * e * (1 - e))) for e in (i / n for i in range(n + 1))]
    return [(x - a, y - b) for (a, b), (x, y) in zip(at, at[1:])]

class View:
    """A view that goes round with the mouse. LOOK(after, secs): the newest picture of what lies round its middle, with .at, the moment it came to the screen. TURN(dx, dy) moves the mouse on by so many points: [(when, dx, dy)] of each piece. WIDE: how wide the whole view is.
    How far one point of the mouse turns it, how long that takes to show, and which way is up: all of it is measured on the view itself, with a small turn and back again. So it fits every program and every setting of the mouse."""
    FS = .28, .34, .41, .5, .61, .75, 1.0  # how far away the picture is, in widths of the whole view: from 120 degrees across to 53
    def __init__(s, look, turn, wide): s.look, s.turn_, s.wide = look, turn, wide; s.k = s.delay = s.round = s.far = s.votes = None; s.sure = True; s.sent = collections.deque([(0.0, 0, 0)], maxlen=400); s.took = []; s.path = collections.deque(maxlen=60); s.before = None; s.doubt = s.off = 0.0; s.used = 0.0  # USED: when it was used last. SENT: (when, how far to the right and down all turns so far have gone together)
    def went(s, pieces):
        for t, dx, dy in pieces: _, x, y = s.sent[-1]; s.sent.append((t, x + dx, y + dy))
    def turn(s, dx, dy=0): t = s.turn_(int(round(dx)), int(round(dy))); s.went(t); return t[0][0]  # straight, for whoever measures what comes of it
    def swing(s, dx, dy=0): return [s.turn(x, y if dy or not s.k or s.k[1] else 0) for x, y in arc(round(dx), round(dy))][0]  # as a hand does it. Straight where the mouse does not look up or down: there it may walk
    def newest(s, after=None):  # while everything stands still some systems tell of no new picture: then the one that is there is as good as a new one
        if (p := s.look(after, .05)) is not None: return p.at, s.rough(p)
        now = time.perf_counter()
        if (p := s.look(None, 1.5)) is None: raise OSError('no picture came')
        return max(now, p.at), s.rough(p)
    @staticmethod
    def rough(p): import numpy as np; k = max(1, round(max(p.shape[:2]) / 480)); return np.asarray(p)[::k, ::k].copy(), k  # not every point of it
    def side(s, a, b, held=False):  # how far the middle has moved between two pictures, how well that fits, and how well with each distance. HELD: it has been turned, and something may stand still in the picture all the same
        z = s.wide / (a[0].shape[1] * a[1]); fs = [f * z for f in ((s.far,) if s.far else s.FS)]; got = turned(a[0], b[0], fs)
        if held and abs(got[0]) < a[0].shape[1] / 128 and got[1] < .95 and (rest := turned(a[0], b[0], fs, True))[1] > .4: got = rest  # nothing has moved, it says, and yet it is another picture: a tool in the hand and a compass hide what has turned behind them. Only then, for a bare wall without its edges fits anywhere
        return got[0] * a[1], got[1], {f / z: c for f, c in got[3].items()}
    def try_(s, dx, dy):  # a turn, and what comes of it: how far the middle of the picture has moved, how well that fits, and after how many seconds it was to be seen
        import numpy as np
        a = s.newest()[1]; t0 = s.turn(dx, dy); at = None; m = []; off = lambda p, q: float(np.abs(p[0][::3, ::3].astype(np.int16) - q[0][::3, ::3]).mean())
        while (t := time.perf_counter() - t0) < .4:
            at, b = s.newest(at); m.append((at - t0, b))
            if t > .1 and len(m) > 3 and off(a, b) > 2 and max(off(m[-1][1], q[1]) for q in m[-4:-1]) < .12 * off(a, b): break  # it has come to rest
        if dy: how = lambda b: (nodded(a[0], b[0]) * a[1], 1.0, {})
        else: how = lambda b: s.side(a, b, True)
        got, fit, each = how(m[-1][1]); s.stirs = off(a, m[-1][1])
        if abs(got) > 6 and fit > .3:
            far, s.far = s.far, s.far or max(each, key=each.get, default=None); when = next((t for t, b in m if t > 0 and how(b)[0] / got > .5), None); s.far = far
            if when: s.took.append(when)
        return got, fit, each
    def elect(s):  # which distance fits best, and between two of them; and which ones are not much worse. Where nearly all fit alike, in the dark or before a pattern, it is the usual one: most programs show 80 to 106 degrees across
        q = sorted(s.votes); m = [s.votes[f] / (s.votes_ + 1e-9) - .05 * math.log2(f / .45) ** 2 for f in q]; i = m.index(max(m)); s.far = q[i]; may = [f for f, c in zip(q, m) if c > m[i] - .05]; s.span = min(may) / 1.13, max(may) * 1.13
        if 0 < i < len(q) - 1: l, c, r = m[i - 1:i + 2]; s.far *= 1.22 ** max(-.5, min(.5, .5 * (l - r) / (l - 2 * c + r - 1e-9)))
    def measure(s, secs=99):  # where everything looks alike nothing can be measured: then a little further round. SECS: no longer than that
        s.until = time.perf_counter() + secs; s.pole = False
        for i in range(5):
            p = s.newest()[1][0]
            try:
                if turned(p, p, (.5,))[1] < .6: raise OSError('there is nothing to be seen here by which a turn could be measured')  # a bare wall before the eyes
                return s.measure_here()
            except OSError:
                if i == 4 or time.perf_counter() > s.until: raise
                if s.pole and (ky := s.nod()):  # it looks at its feet or into the sky. From the lowest end 89 degrees up is straight ahead, roughly as long as nobody knows how far away the picture is, and then for good
                    s.wide_ = s.far; s.ahead(ky, .45)
                    try:
                        s.measure_here()
                        if .4 < abs(ky / s.k[0]) < 1.2: s.ahead(ky, s.far); s.k = abs(ky), ky; time.sleep(.2); return s  # up and down it turns as far as to the side: when the two do not agree, something else has moved there
                    except OSError: pass
                    s.k = None; continue
                s.turn(round(s.wide * (.35, .6, .8, .6)[i])); time.sleep(.25)
    def nod(s):  # how far the mouse turns the view up and down: that shows as much at the feet as anywhere, whatever goes round there
        for n in (40, 120, 360, 1080):
            for m in (-n, n):
                got, _, _ = s.try_(0, m)
                if abs(got) > 14: return -m / got
                s.try_(0, -m)
    def ahead(s, ky, far):  # to the lowest end, and from there 89 degrees up: straight ahead, wherever it looked before
        r = ky * far * s.wide; s.turn(0, 3.4 * r); s.turn(0, -math.radians(89) * r); s.path.clear(); s.before = None; time.sleep(.05)
    def measure_here(s):
        """From a turn that hardly shows up to one of a tenth of the width. It is believed only when a smaller one moved the picture as much less, and the way back as far as the way there: a hall with pillars looks just the same a few steps further on, and a game that has not begun yet does not turn at all."""
        s.took = []; s.far = None; votes = dict.fromkeys(s.FS, 0.0); all_ = 0.0; time.sleep(max(0, s.sent[-1][0] + .25 - time.perf_counter())); n, old, bad = 8, None, 0; w = s.wide
        while n < 6000 and bad < 4:
            if time.perf_counter() > s.until and not old: break  # one size is found: the second one is worth its time
            got, fit, each = s.try_(n, 0); round_ = s.stirs; back, fit_, each_ = s.try_(-n, 0); far = (abs(got) + abs(back)) / 2
            if n > 200 and round_ > 3 and far < .02 * w: s.pole = True; break  # everything is another picture, and yet the middle has not moved on: it goes round
            if far <= max(3, .004 * w): old = None; n *= 3; continue  # hardly anything to be seen yet
            if far > .22 * w or min(fit, fit_) < (.4 if far < .03 * w else .3) or abs(got + back) > max(4, far * .25): bad += 1; old = None; n = max(3, n // (5 + bad)); continue  # too far, or something else moves there, above all when it hardly turned and yet does not fit: less again, and never the same sizes as before: the same two pictures would only say the same once more
            if far > .03 * w: votes = {f: c + (far / w) ** 2 * (each.get(f, 0) + each_.get(f, 0)) for f, c in votes.items()}; all_ += 2 * (far / w) ** 2
            if old and far >= .05 * w and got < 0 and abs(far / old[1] * old[0] / n - 1) < .2:  # to the right with the mouse is to the right with the eye, so the picture goes to the left
                s.votes, s.votes_ = votes, all_; s.elect(); f = s.far * w; k = n / f / math.atan(far / f); up = max(2, round(n * .35)); high, low = s.try_(0, up)[0], s.try_(0, -up)[0]; ky = -2 * up / (high - low) if abs(high) > 6 and abs(high + low) <= max(4, abs(high) / 4) and 1 / 2 < abs(up / high / k) < 2 else 0  # there and back alike, and about as far as to the side: in some games the mouse walks
                s.k = k, math.copysign(k, ky) if ky and .7 < abs(ky / k) < 1.45 else ky; s.lag = sorted(s.took or [.1])[len(s.took) // 2]; s.delay = max(0, min(s.took or [.1]) - .025), min(max(s.took or [.1]), 2 * s.lag) + .04; return s  # one that came very late says that the computer was busy then, not that this program is slow. nearly every program turns as far up as it does to the side, and that is measured better
            old = n, far; n = round(n * min(5, max(1.7, .11 * w / far)))
        raise OSError('the view does not turn with the mouse')
    def check(s):  # is what was measured still true? Another page in the same window, another setting of the game: one small turn tells
        if s.round: s.far = s.round / 2 / math.pi / abs(s.k[0]) / s.wide
        n = max(2, round(s.wide * .07 * abs(s.k[0]))); took, s.took = s.took, []; far = -n / s.k[0]; well = False
        for _ in range(3):  # somebody walks through the picture, a door opens: one good try is enough to believe the old numbers, and it takes more than one bad one to give them up
            got, fit, _ = s.try_(n, 0); back, fit_, _ = s.try_(-n, 0); well = min(abs(got - far) + 99 * (fit < .25), abs(back + far) + 99 * (fit_ < .25)) <= max(6, .15 * abs(far))
            if well: break
        fresh_, s.took = s.took, took
        if not well: old = s.k[0]; s.measure(); s.round = s.round if s.round and abs(s.k[0] / old - 1) < .08 else None
        elif fresh_: s.took = (took + fresh_)[-12:]; s.delay = max(0, min(s.took) - .025), max(s.took) + .04; s.lag = sorted(s.took)[len(s.took) // 2]
        s.path.clear(); s.before = None; s.used = time.perf_counter(); return s
    def shown(s, at, p):  # how far of all the turns are to be seen in the picture P of that moment. Most of it the time says; which one of those that are coming to the screen right now is the last one, the picture itself: laid over the one before, moved by as much as that turn moves it, it has to fit. DOUBT: so many points of the view it may still be off
        import numpy as np
        lo, hi = s.delay; q = list(s.sent); sure = [z for z in q if z[0] <= at - hi]; may = [sure[-1] if sure else q[0]] + [z for z in q if at - hi < z[0] <= at - lo]; h, w = p.shape[:2]; less = getattr(p, 'scale', 1); k = max(2 if less == 1 and w > 320 else 1, round(w / 330)); g = np.asarray(p)[h // 8:h - h // 8:k, w // 8:w - w // 8:k, 1].astype(np.int16) if w > 119 and h > 59 else None
        z = next((z for z in reversed(may) if z[0] <= at - s.lag), may[0]); old = s.before
        if old and old[0] == at: return old[2]
        left, more = may, 0.0
        if len(may) > 1 and g is not None and old and old[1] is not None and old[1].shape == g.shape and at - old[0] < .4:
            def fits(z):
                dx, dy = round(-(z[1] - old[2][1]) / s.k[0] / k / less), round(-(z[2] - old[2][2]) / s.k[1] / k / less) if s.k[1] else 0; n, m = g.shape[1] - abs(dx), g.shape[0] - abs(dy)
                return 255.0 if n < g.shape[1] // 3 or m < g.shape[0] // 3 else float(np.abs(g[max(0, dy):max(0, dy) + m, max(0, dx):max(0, dx) + n] - old[1][max(0, -dy):max(0, -dy) + m, max(0, -dx):max(0, -dx) + n]).mean())
            got = [(fits(y), y) for y in may]; low = min(f for f, _ in got); z = min((y for f, y in got if f <= low * 1.04 + .05), key=lambda y: abs(at - s.lag - y[0]))  # when two of them fit alike, the time decides
            q4 = g.shape[1] // 4
            if low < (.5 if max(f for f, _ in got) < 255 else .25) * float(np.abs(g[:, q4:] - g[:, :-q4]).mean()): left = [y for f, y in got if f <= low * 1.25 + .1]; more = old[3]  # it lies on it far better than one place on another: nothing else can be meant but what fits as well. Where one turn has gone too far to be laid over it, only what fits perfectly counts
        far = lambda q: max(math.hypot((y[1] - z[1]) / s.k[0], (y[2] - z[2]) / (s.k[1] or s.k[0])) for y in q)
        s.doubt = min(far(left) + more, far(may)) if s.k else 0.0; s.before = at, g, z, s.doubt; return z  # what adds up from picture to picture is never more than all that the time allows
    def aim(s, x, y, p):
        """Turns the view so that what lies X points to the right of the middle and Y below it comes to the middle. P: the picture it was seen on. What was turned already but was not to be seen then is taken into account, and so is how fast the thing moves by itself. How far off it was, in points of the picture: small enough means it is aimed at now."""
        if not s.k: s.measure()
        s.used = time.perf_counter(); at = p.at; f = s.wide * (s.far or .5) if not s.round else abs(s.round / 2 / math.pi / s.k[0]); a = math.atan(x / f); x, y = a * f * s.k[0], math.atan(y * math.cos(a) / f) * f * s.k[1]; z = s.shown(at, p)
        go = s.goes(at, x + z[1], y + z[2]); late = time.perf_counter() - at + s.lag; want = [q + z[i] + g * late - s.sent[-1][i] for i, q, g in zip((1, 2), (x, y), go)]; s.off = math.hypot(want[0] / s.k[0], want[1] / s.k[1] if s.k[1] else 0)
        if abs(want[0]) >= 1 or abs(want[1]) >= 1: s.swing(*want)
        return s.off
    def goes(s, at, x, y):  # how fast the thing itself moves, in points of the mouse a second: by the time a turn has arrived it is somewhere else. Another thing than the last time begins from the beginning
        if s.path and at <= s.path[-1][0]: s.path.pop()
        if s.path:
            t, X, Y, vx, vy = s.path[-1]; far = max(abs(x - X - vx * (at - t)) / abs(s.k[0]), abs(y - Y - vy * (at - t)) / abs(s.k[1]) if s.k[1] else 0)
            if at - t > .3 or far > max(12, s.wide * .03): s.path.clear()
        q = [p for p in s.path if at - p[0] < .22]; v = 0.0, 0.0
        if len(q) > 3 and at - q[0][0] > .08:
            q = [*((p[0] - at, p[1], p[2]) for p in q), (0.0, x, y)]; n = len(q); t = sum(p[0] for p in q) / n; d = sum((p[0] - t) ** 2 for p in q); v = []
            for i in (1, 2):  # what trembles does not go anywhere: only as much of it counts as is beyond doubt
                m = sum(p[i] for p in q) / n; a = sum((p[0] - t) * p[i] for p in q) / d; e = sum((p[i] - m - a * (p[0] - t)) ** 2 for p in q) / (n - 2) / d; v.append(a * max(0, 1 - 4 * e / (a * a + 1e-12)))
        s.path.append((at, x, y, *v)); return v
    def circle(s, tries=3):
        """How many points of the mouse are once round. One small turn tells it roughly, by how much further the edges go than the middle; then it goes round once, looks from where the beginning may come into sight again, and turns until it stands before it: about a second. .sure: it has found that place again. If not, because something moves there, it begins once more a sixth further on; and when that does not help either the rough number is taken."""
        if s.round: return s.round
        if not s.k: s.measure()
        time.sleep(max(0, s.sent[-1][0] + s.delay[1] - time.perf_counter())); a = s.newest()[1]; w = s.wide; k = abs(s.k[0]); start = s.sent[-1][1]; gone = first = max(1, round(.2 * w * k)); s.turn(gone); time.sleep(s.delay[1]); aside = s.newest()[1]
        if s.votes: far, s.far = s.far, None; S, fit, each = s.side(a, aside); part = .04 if fit > .3 else 0; s.votes = {q: c + part * each.get(q, 0) for q, c in s.votes.items()}; s.votes_ += part; s.elect()  # a fifth of the width shows best how much further the edges go
        else: s.far = s.far or .5; s.span = s.far / 1.3, s.far * 1.3
        f = s.far * w; whole = 2 * math.pi * f * k; step = max(1, round(whole / 24)); lo, hi = (2 * math.pi * q * w * k for q in s.span); best = 0.0, 0
        def seen(to):  # it turns there and looks: how well that fits the first picture, and where that picture would lie
            nonlocal gone
            while gone != to: d = max(-step, min(step, to - gone)); s.turn(d); gone += d
            time.sleep(s.delay[1]); S, fit, _ = s.side(a, s.newest()[1]); return fit, round(gone + f * k * math.atan(S / f))
        while gone < lo - step: s.turn(step); gone += step
        at = None; end = 0; been = []
        while best[0] < .8 and (gone < hi or time.perf_counter() < end):  # as fast as pictures come, a little at a time, so that it cannot go by unseen
            at, b = s.newest(at); S, fit, _ = s.side(a, b); then = next((z[1] for z in reversed(s.sent) if z[0] <= at - s.lag), start) - start; to = round(then + f * k * math.atan(S / f))
            if fit > .4 and to > .8 * lo and all(abs(to - z) > step for z in been):  # there it is, or something much like it: straight ahead there is hardly a doubt any more
                fit, near = seen(to); been.append(to); at = None
                if fit > .15 and near > .8 * lo: been.append(near); fit, near = seen(near)
                best = max(best, (fit, near))
            elif gone < hi: s.turn(step); gone += step; end = time.perf_counter() + s.delay[1]
        if best[0] > .5 and s.span[1] > 1.5 * s.span[0]:  # hardly anything told how much further the edges go: then it may have gone round twice
            fit, near = seen(round(best[1] / 2)); fit, near = seen(near) if fit > .3 else (0, 0); best = (fit, near) if fit > .9 * best[0] else best
        s.sure = best[0] > .5
        if not s.sure and tries > 1: seen(gone + round(whole / 6)); return s.circle(tries - 1)
        s.round = best[1] if s.sure else round(whole); seen(best[1] if s.sure else 0)
        if s.sure and (f := middle(a[0], aside[0], 2 * math.pi * first / s.round, s.far * w / a[1])): s.far = f * a[1] / w; s.votes = None; k = s.round / 2 / math.pi / (f * a[1]); s.k = math.copysign(k, s.k[0]), math.copysign(k, s.k[1]) if s.k[1] and .8 < abs(s.k[1] / s.k[0]) < 1.25 else s.k[1]
        return s.round

def find(p, piece, least=.8, most=8):
    """Where a small picture is to be found in a large one: [(x, y, how alike from 0 to 1)], the best first, X and Y the middle. PIECE: cut out of an earlier picture, such as p[100:140, 200:260]. For a symbol, a figure, a button that only exists as a picture."""
    import numpy as np
    g = lambda q: q.reshape(*q.shape[:2], -1).mean(2, dtype=np.float32); a, b = g(np.asarray(p)), g(np.asarray(piece)); k = max(1, min(b.shape) // 14); u, v = a[::k, ::k], b[::k, ::k]; h, w = v.shape; H, W = u.shape
    if h > H or w > W or v.std() < 1: return []
    v = v - v.mean(); s = (H + h, W + w); c = np.fft.irfft2(np.fft.rfft2(u, s) * np.conj(np.fft.rfft2(v, s)), s)[:H - h + 1, :W - w + 1]
    def sums(q): z = np.pad(q.astype(np.float64).cumsum(0).cumsum(1), ((1, 0), (1, 0))); return z[h:, w:] - z[:-h, w:] - z[h:, :-w] + z[:-h, :-w]
    n = h * w; dev = np.sqrt(np.maximum(sums(u * u) - sums(u) ** 2 / n, 1e-3) * float((v * v).sum())); r = c / dev; out = []
    for _ in range(most * 2):
        i, j = np.unravel_index(int(np.argmax(r)), r.shape); best = float(r[i, j])
        if best < least - .15 or len(out) >= most: break
        r[max(0, i - h // 2):i + h // 2 + 1, max(0, j - w // 2):j + w // 2 + 1] = -1; top = (best, i * k, j * k)
        if k > 1:  # and exactly
            d = b - b.mean(); e = float((d * d).sum()); top = (-1.0, 0, 0)
            for y in range(max(0, i * k - k), min(a.shape[0] - b.shape[0], i * k + k) + 1):
                for x in range(max(0, j * k - k), min(a.shape[1] - b.shape[1], j * k + k) + 1): q = a[y:y + b.shape[0], x:x + b.shape[1]]; q = q - q.mean(); z = float((q * d).sum()) / (math.sqrt(float((q * q).sum()) * e) + 1e-6); top = max(top, (z, y, x))
        if top[0] >= least: out.append((int(top[2] + b.shape[1] / 2), int(top[1] + b.shape[0] / 2), round(top[0], 3)))
    return sorted(out, key=lambda q: -q[2])

def boxes(m, k=1, least=.0004, gap=2):  # the fields of a picture of True and False that hang together, with a little space in between, as (x, y, width, height) in points: the largest first
    import numpy as np
    z = np.pad(m.astype(np.int32).cumsum(0).cumsum(1), ((gap + 1, gap), (gap + 1, gap)), mode='edge'); z[:gap + 1] = 0; z[:, :gap + 1] = 0; g = 2 * gap + 1; f = (z[g:, g:] - z[:-g, g:] - z[g:, :-g] + z[:-g, :-g]) > 0
    return [(int(x - w / 2 + gap * k), int(y - h / 2 + gap * k), int(w - 2 * gap * k), int(h - 2 * gap * k)) for x, y, w, h, n in [(q[0] * k, q[1] * k, q[2] * k, q[3] * k, q[4]) for q in blobs(f, step=1, least=max(4, least * f.size))] if w > 2 * gap * k and h > 2 * gap * k]
def rough_(p, wide=320): import numpy as np; k = max(1, round(p.shape[1] / wide)); h, w = p.shape[0] // k * k, p.shape[1] // k * k; return np.asarray(p)[:h:k, :w:k].astype(np.int16), k
def stays(pics):  # what keeps its place while the view goes round: numbers, bars, a map, the hand with the tool. [(x, y, w, h)]
    import numpy as np
    q = [rough_(p) for p in pics]; k = q[0][1]; s = np.stack([x for x, _ in q]); far = np.abs(np.diff(s, axis=0)).max(3); still_ = far.max(0) < 14; lively = np.zeros_like(still_); m = s[0].mean(2)
    edge = np.zeros_like(still_); edge[1:, 1:] = (np.abs(m[1:, 1:] - m[:-1, 1:]) > 20) | (np.abs(m[1:, 1:] - m[1:, :-1]) > 20)  # an even wall looks the same wherever one looks: only what has a shape counts
    return boxes(edge & still_, k, .0003, 6)[:12]
def lives(pics):  # what moves while the view stands still: [(x, y, w, h, its colour (red, green, blue))]
    import numpy as np
    q = [rough_(p) for p in pics]; k = q[0][1]; s = np.stack([x for x, _ in q]); base = np.median(s, axis=0); far = np.abs(s - base).max(3); m = (far > 26).any(0); out = []
    if m.mean() > .5: return []  # everything moves
    for x, y, w, h in boxes(m, k, .0003, 2)[:10]:  # of what only sways a little the middle never changes: what has the same colour right beside belongs to it
        a, b, c, d = y // k, (y + h) // k + 1, x // k, (x + w) // k + 1; on = far[:, a:b, c:d] > 26
        if on.any(): z = slice(max(0, 2 * a - b), 2 * b - a), slice(max(0, 2 * c - d), 2 * d - c); m[z] |= np.abs(base[z] - np.median(s[:, a:b, c:d][on], axis=0)).max(2) < 34
    for x, y, w, h in boxes(m, k, .0003, 2)[:10]:
        a, b, c, d = y // k, (y + h) // k + 1, x // k, (x + w) // k + 1; part = s[:, a:b, c:d]; on = far[:, a:b, c:d] > 26
        if on.any(): out.append((x, y, w, h, tuple(int(v) for v in np.median(part[on], axis=0))))
    return out
def colours(pics, most=14):
    """The colours that fields are painted with, not those of the soft edges between them: [(colour, how much of the picture it takes)], the most frequent first."""
    import numpy as np
    q = np.stack([np.asarray(p)[:p.shape[0], :p.shape[1]] for p in pics]).astype(np.int16); far = lambda a, b: np.abs(a - b).max(3) < 14; z = q[:, 1:, 1:][far(q[:, 1:, 1:], q[:, :-1, 1:]) & far(q[:, 1:, 1:], q[:, 1:, :-1])]; key = (z[:, 0] >> 3 << 10) | (z[:, 1] >> 3 << 5) | (z[:, 2] >> 3); n = np.bincount(key, minlength=32768); at = np.stack(np.unravel_index(np.arange(32768), (32, 32, 32)), 1) * 8 + 4; out = []
    while len(out) < most and n[i := int(n.argmax())] >= max(3, 4e-5 * len(key)): m = np.abs(at - at[i]).max(1) <= 24; w = n[m]; out.append((tuple(int(x) for x in (at[m] * w[:, None]).sum(0) / w.sum()), float(w.sum() / q[..., 0].size))); n[m] = 0
    return out
def paths(ats, pics):
    """What moves before a ground that stands still, each thing followed from picture to picture: [[(when, x, y, width, height, colour), ..], ..]"""
    import numpy as np
    s = [np.asarray(p).astype(np.int16) for p in pics]; base = np.median(np.stack(s[::max(1, len(s) // 30)]), axis=0).astype(np.int16); live, done = [], []
    def on(t, at): a, b = t[-3 if len(t) > 2 else 0], t[-1]; dt = b[0] - a[0]; g = (at - b[0]) / dt if 0 < dt < .5 else 0; return b[1] + (b[1] - a[1]) * g, b[2] + (b[2] - a[2]) * g
    for at, p in zip(ats, s):
        m = np.abs(p - base).max(2) > 30; new = []
        if m.mean() > .3: continue  # another picture altogether: a menu, a flash
        for x, y, w, h, n in blobs(m, step=1, least=6)[:40]: z = slice(max(0, y - h // 2), y + h // 2 + 1), slice(max(0, x - w // 2), x + w // 2 + 1); new.append((at, x, y, w, h, np.median(p[z][m[z]], axis=0)))
        ways = sorted((math.dist(on(t, at), q[1:3]) + .5 * float(np.abs(q[5] - t[-1][5]).max()) + 10 * abs(math.log(q[3] * q[4] / (t[-1][3] * t[-1][4]))), i, j) for i, t in enumerate(live) for j, q in enumerate(new)); old, got = set(), set()
        for d, i, j in ways:
            if d < 40 and i not in old and j not in got: live[i].append(new[j]); old.add(i); got.add(j)
        live += [[q] for j, q in enumerate(new) if j not in got]; done += [t for t in live if at - t[-1][0] > .4]; live = [t for t in live if at - t[-1][0] <= .4]
    return [t for t in done + live if len(t) > 4 and max(max(q[i] for q in t) - min(q[i] for q in t) for i in (1, 2)) > 5]
def pace(t, a, b):  # points a second, to the right and down, between two moments. None: it was not there
    import numpy as np
    q = np.array([z[:3] for z in t if a <= z[0] <= b], float)
    if len(q) < 3 or q[-1, 0] - q[0, 0] < .4 * (b - a): return None
    q -= q.mean(0); return q[:, 0] @ q[:, 1:] / (q[:, 0] @ q[:, 0])
WAYS = {'left': (-1, 0), 'a': (-1, 0), 'right': (1, 0), 'd': (1, 0), 'up': (0, -1), 'w': (0, -1), 'down': (0, 1), 's': (0, 1)}
def things(ats, pics, pressed):
    """What there is in a picture that is seen from above or from the side, sorted by colour: how many, how large, how fast it moves by itself, and which of it goes where the keys point: that is the figure one plays. PRESSED: [(key, from, to)]."""
    import numpy as np
    k = max(1, round(pics[0].shape[1] / 280)); step = max(1, round(len(pics) / max(1, (ats[-1] - ats[0]) * 12))); n = list(range(0, len(pics), step)); light = [float(pics[i][::4, ::4].mean()) for i in n]; mid = sorted(light)[len(n) // 2]; n = [i for i, l in zip(n, light) if .75 * mid < l < 1.33 * mid + 5]  # neither a menu nor a flash
    s = [np.asarray(pics[i])[::k, ::k] for i in n]; one = pics[n[len(n) // 2]]; out = []; groups = []
    for w in paths([ats[i] for i in n], s):
        c = np.median([z[5] for z in w], axis=0); g = next((g for g in groups if float(np.abs(g[0] - c).max()) < 36), None)
        if g: g[1].append(w)
        else: groups.append((c, [w]))
    for c, ws in groups:
        q = [z for w in ws for x in w[::3] if (z := pace(w, x[0], x[0] + .4)) is not None]; hits = [float(np.dot(z, WAYS[key]) / math.hypot(*z)) for w in ws for key, a, e in pressed if key in WAYS and (z := pace(w, a + .1, e + .15)) is not None and math.hypot(*z) > 6]; w = max(ws, key=len); m = w[len(w) // 2]
        if q and sum(map(len, ws)) > 7 and k * k * float(np.median([z[3] * z[4] for w in ws for z in w])) > 7e-5 * one.shape[0] * one.shape[1]: out.append(dict(colour=tuple(int(x) for x in c), many=max(1, sum(any(z[0] == m[0] for z in w) for w in ws)), at=(m[1] * k, m[2] * k), size=(k * int(np.median([z[3] for w in ws for z in w])), k * int(np.median([z[4] for w in ws for z in w]))), pace=k * float(np.percentile([math.hypot(*z) for z in q], 80)), follows=float(np.mean(hits)) if len(hits) > 2 else 0.0, part=0.0))
    for c, part in colours([pics[i] for i in n[::max(1, len(n) // 4)]]):
        b = [r for r in blobs(one, c, 34, least=6, step=1) if r[2] > 2 and r[3] > 2]
        if b and (part > .006 or all(max(abs(x - y) for x, y in zip(c, o['colour'])) > 36 for o in out)): out.append(dict(colour=c, many=len(b), at=b[0][:2], size=(int(np.median([r[2] for r in b])), int(np.median([r[3] for r in b]))), pace=0.0, follows=0.0, part=part))
    return out
def obeys(ats, pics, pressed):
    """The one thing that goes where the keys point, told apart from what moves by itself: (its colour, its middle now, its size, {key: how far it went to the right and down}). None when nothing does. PRESSED: [(key, from, to)]"""
    import numpy as np
    s = [np.asarray(p).astype(np.int16) for p in pics]; w = s[0].shape[1]; at = lambda t: min(range(len(ats)), key=lambda i: abs(ats[i] - t)); mid = lambda b: (b[0] + b[2] / 2, b[1] + b[3] / 2); found = []; spans = [(k, at(a), at(e + .08), at(a - (e - a))) for k, a, e in pressed]
    cs = np.array([c for c, part in colours(s[::max(1, len(s) // 8)]) if part < .15], np.int16).reshape(-1, 3); near = lambda q: (np.abs(q[:, None] - cs[None]).max(2) < 34).sum(0)
    if not len(cs): return None
    other = [np.abs(s[i] - s[j]).max(2) > 30 for _, i, j, _ in spans]; stirs = [(near(s[i][d]) > 2) & (near(s[j][d]) > 2) if d.mean() < .3 else np.zeros(len(cs), bool) for (_, i, j, _), d in zip(spans, other)]  # a colour of which nothing has left its place and nothing come to another need not be looked for
    for n, c in enumerate(cs):
        def where(i):  # the only thing of this colour in that picture. One that has it in several places has them close together
            b = boxes(np.abs(s[i] - c).max(2) < 34, 1, 0, 2); b = [q for q in b if q[2] * q[3] > .15 * b[0][2] * b[0][3]]
            if len(b) > 1: l, t = min(q[0] for q in b), min(q[1] for q in b); u = l, t, max(q[0] + q[2] for q in b) - l, max(q[1] + q[3] for q in b) - t; b = [u] if max(u[2:]) < .12 * w else []
            return b[0] if b else None
        went, score, last = {}, 0, None
        for (key, i, j, z), stir in zip(spans, stirs):
            way = [where(m) for m in sorted({round(i + (j - i) * q / 6) for q in range(7)})] if stir[n] else []
            if len(way) < 3 or None in way or any(not .6 < x / max(y, 1) < 1.6 for q in way for x, y in zip(q[2:], way[0][2:])): continue
            m = [mid(q) for q in way]; far = max(m, key=lambda q: math.dist(q, m[0])); d = far[0] - m[0][0], far[1] - m[0][1]; l = math.hypot(*d)
            if l <= max(3, .012 * w) or max(map(math.dist, m, m[1:])) > .6 * l + 2: continue  # it stood still, or something else of this colour has come up
            y = where(z); v = tuple(b - a for a, b in zip((m[0][0] - mid(y)[0], m[0][1] - mid(y)[1]) if y else (0, 0), d))
            if math.hypot(*v) < .5 * l: continue  # it goes that way by itself
            if key in WAYS: score += 1 if v[0] * WAYS[key][0] + v[1] * WAYS[key][1] > .9 * math.hypot(*v) else -1
            went[key], last = d, way[-1]
        if score > 1: found.append((score, len(went), last[2] * last[3], n, last, went))
    if not found: return None
    *_, n, b, went = max(found, key=lambda f: f[:4]); return tuple(int(x) for x in cs[n]), mid(b), b[2:], went
def glide(p, q):
    """How far what is seen has moved to the right: (what is far away, near the horizon; what lies near, on the floor). A turn moves both alike, a step to the side only what is near. None: nothing there to tell by."""
    import numpy as np
    h, w = p.shape[:2]; out = []
    for lo, hi in ((.32, .56), (.62, .8)):  # what stays where it is, such as a tool in the hand, is left out
        a, b = (x[int(lo * h):int(hi * h)].astype(np.float32).mean(2) for x in (p, q)); still = (np.abs(a - b) < 6).mean(0) > .9; a, b = (np.where(still, 0, x - x.mean(1, keepdims=True)) for x in (a, b)); n = 2 * w; c = np.fft.irfft((np.conj(np.fft.rfft(a, n)) * np.fft.rfft(b, n)).sum(0), n); d = np.arange(-w * 2 // 5, w * 2 // 5 + 1); A, B = (np.concatenate([[0], (x * x).sum(0).cumsum()]) for x in (a, b)); over = np.sqrt((A[w - np.maximum(d, 0)] - A[np.maximum(-d, 0)]) * (B[w - np.maximum(-d, 0)] - B[np.maximum(d, 0)])); s = c[d % n] / (over + 1e-3) * (1 - .15 * np.abs(d) / w); i = int(s.argmax()); out.append(int(d[i]) if s[i] > .25 else None)
    return None if None in out else tuple(out)
def effect(a, b, wide, but=()):  # what has happened between two pictures of a view, in words. '' when hardly anything has. BUT: fields in which something moves anyway
    import numpy as np
    p, k = rough_(a); q, _ = rough_(b); d = np.abs(p - q).max(2) > 20; k *= getattr(a, 'scale', 1)
    for x, y, w_, h_ in but: d[max(0, y // k - 3):(y + h_) // k + 4, max(0, x // k - 3):(x + w_) // k + 4] = False
    part = float(d.mean())
    if part < .0015: return ''
    if q.mean() < 14 and p.mean() > 24: return 'the picture goes dark (a map, a menu, or it is over)'
    dx, dy = (z * getattr(a, 'scale', 1) for z in moved(np.asarray(a), np.asarray(b))); h, w = p.shape[:2]; mid = lambda x, u, v: x[h // 2 - u:h // 2 + u, w // 2 - v:w // 2 + v]
    if part < .18:
        r = boxes(d, k, .0005, 3)[:4]; return 'only here: ' + ', '.join(f'{x},{y},{b_},{t}' for x, y, b_, t in r) if r else ''
    u, v = h // 3, w // 3; ys, xs = np.mgrid[-u:u:3, -v:v:3]; f = lambda im, s, u=0, v=0: im[np.clip((h / 2 + v + ys * s).astype(int), 0, h - 1), np.clip((w / 2 + u + xs * s).astype(int), 0, w - 1)].astype(np.float32).mean(2)
    def fits(z, u=0, v=0): r, s = (x - x.mean(1, keepdims=True) - x.mean(0, keepdims=True) + x.mean() for x in (f(p, 1 / max(z, 1)), f(q, min(z, 1), u, v))); return float((r * s).sum() / (math.sqrt(float((r * r).sum() * (s * s).sum())) + 1e-6))  # is B a part of A made larger, or the other way round?
    zs = {z: fits(z) for z in (.6, .7, .8, .87, .93, 1, 1.07, 1.15, 1.25, 1.4, 1.6)}; z = max(zs, key=zs.get); says = []; aside_ = fits(1, dx / k, dy / k) if dx or dy else -1
    if z != 1 and zs[z] > zs[1] + .04 and zs[z] > .3 and zs[z] > aside_: says.append('everything grows from the middle: forward' if z > 1 else 'everything shrinks to the middle: backward')
    elif (g := glide(p, q)) and abs(g[1]) > .015 * w and (g[0] * g[1] > 0 or abs(g[0]) < .01 * w): near = abs(g[1]) > 1.25 * abs(g[0]); says.append(f'{"what is near" if near else "everything"} moves to the {"right" if g[1] > 0 else "left"}: a {"step" if near else "turn (or a step)"} to the {"left" if g[1] > 0 else "right"}')
    elif abs(dx) > .012 * wide or abs(dy) > .012 * wide: says.append('the view moves' + (f' {abs(dx)} to the {"right" if dx > 0 else "left"}' if abs(dx) > .012 * wide else '') + (f' {abs(dy)} {"down" if dy > 0 else "up"}' if abs(dy) > .012 * wide else ''))
    return '; '.join(says) or f'{100 * part:.0f}% of the picture is different'

class Film:  # what a program has seen, small, and what it has pressed: the last ten seconds
    SECS, LONG = 10, 90  # everything of the last ten seconds, and five pictures a second of what was before
    def __init__(s): s.pics = collections.deque(); s.old = collections.deque(); s.keys = collections.deque(maxlen=6000)
    def saw(s, p, at):
        if s.pics and at - s.pics[-1][0] < .03: return
        k = max(1, max(p.shape[:2]) // 240); s.pics.append((at, p[::k, ::k].copy()))
        while s.pics and at - s.pics[0][0] > s.SECS:
            q = s.pics.popleft()
            if not s.old or q[0] - s.old[-1][0] >= .2: s.old.append(q)
        while s.old and at - s.old[0][0] > s.LONG: s.old.popleft()
    def did(s, what): s.keys.append((time.perf_counter(), what))
    def sheet(s, secs=4, many=16, ago=0):  # the pictures side by side, below each what was pressed until the next one
        from PIL import Image, ImageDraw
        from pc_look import letters
        t1 = s.pics[-1][0] - ago if s.pics else 0; ps = [x for x in [*s.old, *s.pics] if t1 - secs <= x[0] <= t1]
        if not ps: return None
        ps = [ps[round(i * (len(ps) - 1) / max(1, min(many, len(ps)) - 1))] for i in range(min(many, len(ps)))]; z = max(1, 230 // max(x.shape[1] for _, x in ps)); w, h = max(x.shape[1] for _, x in ps) * z + 6, max(x.shape[0] for _, x in ps) * z + 40; c = max(1, min(len(ps), 1500 // w)); o = Image.new('RGB', (c * w, h * -(-len(ps) // c)), (24, 26, 32)); d = ImageDraw.Draw(o); f = letters(13)
        for i, (t, p) in enumerate(ps):
            x, y = i % c * w, i // c * h; o.paste(Image.fromarray(p).resize((p.shape[1] * z, p.shape[0] * z)), (x, y + 18)); d.text((x + 2, y + 1), f'{t - t1 - ago:+.2f} s', font=f, fill=(150, 200, 255)); until = ps[i + 1][0] if i + 1 < len(ps) else t + 9; d.text((x + 2, y + 20 + p.shape[0] * z), ' '.join(k for q, k in s.keys if t <= q < until)[:max(8, w // 7)], font=f, fill=(255, 210, 120))
        return o
