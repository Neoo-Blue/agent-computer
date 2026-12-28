"""The lowest layer of pc on Linux: windows, mouse, keys, pictures and the clipboard through X11, controls through AT-SPI over D-Bus. Plain ctypes and a socket, no packages.
pc_hands_else.py and pc_eyes_else.py stand on it, and on pc_mac.py, which has the same words:

  stack(), win(h), front(), under(x, y)           windows, from the top down. h is a number
  bring(h), shut(h), place(h, ..), show(h, how)   and what is done with them
  send(events), code(name), layout(sign)          mouse and keys: ('move', x, y) ('button', name, down) ('key', code, down) ('wheel', right, up) ('by', dx, dy)
  grab(x, y, w, t), picture(h)                    pictures as BGRX
  tops(h), look(elements), parent(e), at(x, y)    controls. An element is a pair: which program, which of its objects
  board(), lay(things)                            the clipboard

Wayland lets no program see or touch the windows of others. On GNOME pc_gnome.py asks the desktop itself and takes the place of everything here that goes to X, on KDE Plasma pc_kde.py does; on other desktops this module is refused, and pc says so."""
import collections, ctypes as C, functools, os, re, select, shutil, socket, struct, subprocess, sys, tempfile, threading, time
WAYLAND = os.environ.get('XDG_SESSION_TYPE') == 'wayland' or bool(os.environ.get('WAYLAND_DISPLAY'))
NAME = 'linux'; MOD = 'ctrl'
X = C.CDLL('libX11.so.6'); T = C.CDLL('libXtst.so.6'); byref = C.byref; ID, PTR, INT, UINT, LONG, ULONG = C.c_ulong, C.c_void_p, C.c_int, C.c_uint, C.c_long, C.c_ulong
def lib(name):
    try: return C.CDLL(name)
    except OSError: return None
FX, XC, XI = lib('libXfixes.so.3'), lib('libXcomposite.so.1'), lib('libXi.so.6')
def sig(f, r, *a): f.restype = r; f.argtypes = a
sig(X.XOpenDisplay, PTR, C.c_char_p); sig(X.XDefaultRootWindow, ID, PTR); sig(X.XInternAtom, ID, PTR, C.c_char_p, INT); sig(X.XGetAtomName, PTR, PTR, ID); sig(X.XFree, INT, PTR); sig(X.XFlush, INT, PTR); sig(X.XSync, INT, PTR, INT)
sig(X.XGetWindowProperty, INT, PTR, ID, ID, LONG, LONG, INT, ID, PTR, PTR, PTR, PTR, PTR); sig(X.XQueryTree, INT, PTR, ID, PTR, PTR, PTR, PTR); sig(X.XGetWindowAttributes, INT, PTR, ID, PTR); sig(X.XTranslateCoordinates, INT, PTR, ID, ID, INT, INT, PTR, PTR, PTR)
sig(X.XQueryPointer, INT, PTR, ID, *[PTR] * 7); sig(X.XSendEvent, INT, PTR, ID, INT, LONG, PTR); sig(X.XIconifyWindow, INT, PTR, ID, INT); sig(X.XMoveResizeWindow, INT, PTR, ID, INT, INT, UINT, UINT); sig(X.XGetImage, PTR, PTR, ID, INT, INT, UINT, UINT, ULONG, INT)
sig(X.XGetKeyboardMapping, PTR, PTR, C.c_ubyte, INT, PTR); sig(X.XDisplayKeycodes, INT, PTR, PTR, PTR); sig(X.XStringToKeysym, ULONG, C.c_char_p); sig(X.XChangeKeyboardMapping, INT, PTR, INT, INT, PTR, INT); sig(X.XQueryKeymap, INT, PTR, PTR); sig(X.XkbGetState, INT, PTR, UINT, PTR)
sig(X.XCreateSimpleWindow, ID, PTR, ID, INT, INT, UINT, UINT, UINT, ULONG, ULONG); sig(X.XSelectInput, INT, PTR, ID, LONG); sig(X.XNextEvent, INT, PTR, PTR); sig(X.XPending, INT, PTR); sig(X.XConnectionNumber, INT, PTR); sig(X.XChangeProperty, INT, PTR, ID, ID, ID, INT, INT, PTR, INT); sig(X.XDeleteProperty, INT, PTR, ID, ID)
sig(X.XSetSelectionOwner, INT, PTR, ID, ID, ULONG); sig(X.XGetSelectionOwner, ID, PTR, ID); sig(X.XConvertSelection, INT, PTR, ID, ID, ID, ID, ULONG); sig(X.XResourceManagerString, C.c_char_p, PTR); sig(X.XGetWMNormalHints, INT, PTR, ID, PTR, PTR); sig(X.XFreePixmap, INT, PTR, ID); sig(X.XQueryExtension, INT, PTR, C.c_char_p, PTR, PTR, PTR); sig(X.XGetEventData, INT, PTR, PTR); sig(X.XFreeEventData, None, PTR, PTR); sig(X.XCloseDisplay, INT, PTR)
sig(T.XTestFakeMotionEvent, INT, PTR, INT, INT, INT, ULONG); sig(T.XTestFakeRelativeMotionEvent, INT, PTR, INT, INT, ULONG); sig(T.XTestFakeButtonEvent, INT, PTR, UINT, INT, ULONG); sig(T.XTestFakeKeyEvent, INT, PTR, UINT, INT, ULONG); sig(T.XTestGrabControl, INT, PTR, INT)
if XC: sig(XC.XCompositeRedirectWindow, None, PTR, ID, INT); sig(XC.XCompositeNameWindowPixmap, ID, PTR, ID)
if FX: sig(FX.XFixesSelectSelectionInput, None, PTR, ID, ID, ULONG); sig(FX.XFixesQueryExtension, INT, PTR, PTR, PTR); sig(FX.XFixesGetCursorImage, PTR, PTR)
class Attr(C.Structure): _fields_ = [('x', INT), ('y', INT), ('w', INT), ('h', INT), ('border', INT), ('depth', INT), ('visual', PTR), ('root', ID), ('kind', INT), ('bit', INT), ('win', INT), ('backing', INT), ('planes', ULONG), ('pixel', ULONG), ('under', INT), ('map', ID), ('installed', INT), ('state', INT), ('all', LONG), ('your', LONG), ('no', LONG), ('override', INT), ('screen', PTR)]
class Image(C.Structure): _fields_ = [('w', INT), ('h', INT), ('off', INT), ('format', INT), ('data', PTR), ('order', INT), ('unit', INT), ('bit', INT), ('pad', INT), ('depth', INT), ('row', INT), ('bpp', INT), ('red', ULONG), ('green', ULONG), ('blue', ULONG), ('more', PTR), ('create', PTR), ('destroy', C.CFUNCTYPE(INT, PTR))]
class Message(C.Structure): _fields_ = [('type', INT), ('serial', ULONG), ('sent', INT), ('display', PTR), ('window', ID), ('what', ID), ('format', INT), ('l', LONG * 5), ('room', C.c_ubyte * 200)]
class Wish(C.Structure): _fields_ = [('type', INT), ('serial', ULONG), ('sent', INT), ('display', PTR), ('owner', ID), ('requestor', ID), ('selection', ID), ('target', ID), ('property', ID), ('time', ULONG), ('room', C.c_ubyte * 200)]  # somebody wants what is on the clipboard
class Reply(C.Structure): _fields_ = [('type', INT), ('serial', ULONG), ('sent', INT), ('display', PTR), ('requestor', ID), ('selection', ID), ('target', ID), ('property', ID), ('time', ULONG), ('room', C.c_ubyte * 200)]
class Changed(C.Structure): _fields_ = [('type', INT), ('serial', ULONG), ('sent', INT), ('display', PTR), ('window', ID), ('atom', ID), ('time', ULONG), ('state', INT), ('room', C.c_ubyte * 200)]
class Cookie(C.Structure): _fields_ = [('type', INT), ('serial', ULONG), ('sent', INT), ('display', PTR), ('ext', INT), ('evtype', INT), ('cookie', UINT), ('data', PTR), ('room', C.c_ubyte * 200)]
X.XInitThreads(); BAD = [0]
_quiet = C.CFUNCTYPE(INT, PTR, PTR)(lambda d, e: BAD.__setitem__(0, BAD[0] + 1) or 0); X.XSetErrorHandler(_quiet)  # a window that has gone meanwhile is no reason to end, which is what Xlib does by itself
D = X.XOpenDisplay(None)
if not D: raise ImportError(f'there is no screen here (DISPLAY is {os.environ.get("DISPLAY") or "not set"})')
ROOT = X.XDefaultRootWindow(D)

# ---- windows
ATOMS = {}
def atom(n, d=None):
    if n not in ATOMS: ATOMS[n] = X.XInternAtom(D, n.encode(), 0)
    return ATOMS[n]
NAMES = {}
def atom_name(a):
    if a not in NAMES: p = X.XGetAtomName(D, a); NAMES[a] = C.string_at(p).decode('latin-1') if p else ''; p and X.XFree(p)
    return NAMES[a]
def prop(w, name, many=4096, d=None):  # a property of a window: bytes, or a list of numbers. None when it has none
    kind, f, n, left, p = ID(), INT(), ULONG(), ULONG(), PTR(); a = name if isinstance(name, int) else atom(name)
    if X.XGetWindowProperty(d or D, w, a, 0, many, 0, 0, byref(kind), byref(f), byref(n), byref(left), byref(p)) or not p: return None
    try: return C.string_at(p, n.value) if f.value == 8 else C.cast(p, C.POINTER(ULONG if f.value == 32 else C.c_ushort))[:n.value] if f.value else None
    finally: X.XFree(p)
def one(w, name): v = prop(w, name, 1); return v[0] if v and not isinstance(v, bytes) else 0
def words_of(b): return (b or b'').decode('utf-8', 'replace').rstrip('\0')
def tree_of(w):  # (its parent, what lies in it, the lowest first)
    r, up, p, n = ID(), ID(), PTR(), UINT()
    if not X.XQueryTree(D, w, byref(r), byref(up), byref(p), byref(n)): return 0, []
    try: return up.value, C.cast(p, C.POINTER(ID))[:n.value] if p else []
    finally: p and X.XFree(p)
def attr(w): a = Attr(); return a if X.XGetWindowAttributes(D, w, byref(a)) else None
def spot(w, x=0, y=0): a, b, c = INT(), INT(), ID(); X.XTranslateCoordinates(D, w, ROOT, x, y, byref(a), byref(b), byref(c)); return a.value, b.value, c.value
FRAMES = {}  # a window -> what the window manager has put around it
def frame_of(w, tops=None):
    f = FRAMES.get(w)
    if f and (f in tops if tops is not None else tree_of(f)[0] == ROOT): return f
    f = w
    while (up := tree_of(f)[0]) not in (0, ROOT): f = up
    if up: FRAMES[w] = f
    return f if up else 0
class Win:  # one window. KIND: window dialog tool menu hint dock desktop. SMALL: put away. BIG: as large as the screen. FIXED: its size cannot be changed. MODAL: what it belongs to takes nothing until it is answered
    __slots__ = 'h pid title cls app kind owner x y w t small big fixed modal outer'.split()
    box = property(lambda s: (s.x, s.y, s.w, s.t))
KIND = {'_NET_WM_WINDOW_TYPE_' + a: b for a, b in (('MENU', 'menu'), ('DROPDOWN_MENU', 'menu'), ('POPUP_MENU', 'menu'), ('COMBO', 'menu'), ('TOOLTIP', 'hint'), ('NOTIFICATION', 'tool'), ('DND', 'hint'), ('SPLASH', 'splash'), ('DOCK', 'dock'), ('DESKTOP', 'desktop'), ('DIALOG', 'dialog'), ('UTILITY', 'tool'), ('TOOLBAR', 'tool'), ('NORMAL', 'window'))}
KNOWN = [FRAMES]  # everything that is noted down by the number of a window
STAYS = {}; KNOWN.append(STAYS)  # what a window never changes: its process, its class, its kind, whether its size is fixed
YOUNG = {}; KNOWN.append(YOUNG)  # but LibreOffice opens every window as soffice, and calls it libreoffice-draw once it knows what is in it: until when the class of a window is asked for again
OWNERS = {}  # which client of the screen a process is: menus do not always say whose they are
BASE = ~0x1fffff
XRES = lib('libXRes.so.1')
class Spec(C.Structure): _fields_ = [('client', ID), ('mask', C.c_uint)]
class Told_(C.Structure): _fields_ = [('spec', Spec), ('length', C.c_long), ('value', PTR)]
if XRES: sig(XRES.XResQueryClientIds, INT, PTR, C.c_long, PTR, PTR, PTR); sig(XRES.XResGetClientPid, INT, PTR); sig(XRES.XResClientIdsDestroy, None, C.c_long, PTR)
def owner_told(w):  # old programs do not say which process they are. The server knows it of everybody on this computer
    if not XRES: return 0
    n, q, z = C.c_long(), C.POINTER(Told_)(), Spec(w, 2)
    try:
        if XRES.XResQueryClientIds(D, 1, C.byref(z), C.byref(n), C.byref(q)): return 0
        p = next((p for i in range(n.value) if (p := XRES.XResGetClientPid(C.byref(q[i]))) > 0), 0); XRES.XResClientIdsDestroy(n, q); return p
    except (OSError, ValueError): return 0
def of_process(p):  # a program that runs with the rights of a group, as many games do, hides its file from everybody, but not what it is called
    try: return os.path.basename(os.readlink(f'/proc/{p}/exe')).removesuffix(' (deleted)')
    except OSError: pass
    try:
        with open(f'/proc/{p}/comm', errors='replace') as f: return f.read().strip()
    except OSError: return ''
OTHER = {'google-chrome': 'chrome', 'google-chrome-stable': 'chrome', 'chromium-browser': 'chromium', 'brave-browser': 'brave', 'navigator': 'firefox', 'microsoft-edge': 'msedge'}
def named(w, p): b = [x for x in words_of(prop(w, 'WM_CLASS', 64)).split('\0') if x]; c = b[-1] if b else ''; return of_class(c, p), c
def of_class(c, p):  # what a program is called: by the class of its window, which is what people know. One file may be many programs (soffice.bin, python3)
    exe = of_process(p) if p else ''; q = re.sub(r'\s+', '-', re.sub(r'^(org|com|net|io|de)(\.[\w-]+)+\.', '', c)).lower() or exe.lower()
    q = q.rsplit('/', 1)[-1] or q; q = re.sub(r'\.(py|pl|rb|sh|exe|bin)$|-v?\d+(\.\d+)*$', '', q) or q; return OTHER.get(q, q)  # gimp and gimp-2.10 are the same program, called by one name or the other depending on how it was started
def fixed(w):
    h, s = (LONG * 20)(), LONG()
    if not X.XGetWMNormalHints(D, w, byref(h), byref(s)): return False
    n = C.cast(byref(h), C.POINTER(INT)); return bool(h[0] & 48 == 48) and n[6 + 0] == n[6 + 2] and n[6 + 1] == n[6 + 3]  # flags(8 bytes) x y w h min_w min_h max_w max_h
def fills(a): return a.w >= SIZE[0] and a.h >= SIZE[1]  # no menu is as large as the screen: that is a game which has taken all of it, past the window manager
def glass(w): return w & BASE == one(ROOT, '_NET_SUPPORTING_WM_CHECK') & BASE  # a pane of the window manager itself
def lasting(w, managed):
    if (k := STAYS.get(w)) and k[0]:
        if alive(k[0]):
            if time.monotonic() < YOUNG.get(w, 0) and (n := named(w, k[0]))[1] not in ('', k[2]): STAYS[w] = k = (k[0], *n, *k[3:])
            return k
        forget(w)  # the program has gone, and the next one was given the same number for its window
    p = one(w, '_NET_WM_PID') or (o if alive(o := OWNERS.get(w & BASE, 0)) else 0) or owner_told(w); app, c = named(w, p); types = [atom_name(t) for t in prop(w, '_NET_WM_WINDOW_TYPE', 8) or []]; kind = next((KIND[t] for t in types if t in KIND), None) or ('window' if managed or (a := attr(w)) and fills(a) else 'menu')
    if p: OWNERS[w & BASE] = p
    if len(STAYS) > 800: STAYS.clear()
    STAYS[w] = k = p, app, c, kind, fixed(w); YOUNG[w] = time.monotonic() + 20; return k
FULL = {}  # a client -> the window that it has laid over the whole screen: how older games fill it. The one that the window manager knows of stays underneath, small and empty
def laid_over(w): k = FULL.get(w & BASE); a = k and attr(k); return (k, a) if a and a.state == 2 else None
def core(w):  # the inside of a window, without what the window manager has put around it, and without the shadow that it draws around itself: (x, y, width, height)
    q = laid_over(w); k = q[0] if q else w; its = [c for c in tree_of(k)[1] if (b := attr(c)) and b.state == 2] if q else []; k = its[0] if len(its) == 1 else k; a = attr(k)
    if not a: return None
    x, y, _ = spot(k); l, r, u, d = (prop(k, '_GTK_FRAME_EXTENTS', 4) or [0] * 4)[:4]; return x + l, y + u, a.w - l - r, a.h - u - d
def called_by(w, pid, app):  # LibreOffice's dialogs call themselves soffice, and hang on a document that is called libreoffice-writer: one program has one name, that of the window it all belongs to
    for _ in range(6):
        up = one(w, 'WM_TRANSIENT_FOR')
        if up in (0, w, ROOT) or not attr(up) or (k := lasting(up, True))[0] != pid or not k[1]: break
        w, app = up, k[1]
    return app
def describe(w, outer=0, managed=True, a=None):
    a = a or attr(w)
    if not a: return None
    s = Win(); s.h = w; s.pid, s.app, s.cls, s.kind, s.fixed = lasting(w, managed); s.outer = outer or w; st = {atom_name(x) for x in prop(w, '_NET_WM_STATE', 32) or []}; s.title = words_of(prop(w, '_NET_WM_NAME')) or (prop(w, 'WM_NAME') or b'').decode('latin-1').rstrip('\0')
    up = one(w, 'WM_TRANSIENT_FOR'); s.owner = up if up not in (0, w, ROOT) else 0; s.app = called_by(w, s.pid, s.app) if s.owner and s.pid else s.app; s.small = managed and ('_NET_WM_STATE_HIDDEN' in st or a.state != 2 and (prop(w, 'WM_STATE', 2) or [1])[0] == 3); s.big = {'_NET_WM_STATE_MAXIMIZED_VERT', '_NET_WM_STATE_MAXIMIZED_HORZ'} <= st or '_NET_WM_STATE_FULLSCREEN' in st; s.modal = '_NET_WM_STATE_MODAL' in st
    if s.owner and s.kind == 'window' and managed: s.kind = 'dialog'
    if not managed and s.kind == 'window' and fills(a): s.title, s.big, s.fixed = s.title or s.app, True, True
    x, y, _ = spot(w); l = r = u = d = 0
    if managed:
        if e := prop(w, '_NET_FRAME_EXTENTS', 4): l, r, u, d = e[:4]
        if e := prop(w, '_GTK_FRAME_EXTENTS', 4): l, r, u, d = l - e[0], r - e[1], u - e[2], d - e[3]  # the shadow that a program draws around itself
    s.x, s.y, s.w, s.t = x - l, y - u, a.w + l + r, a.h + u + d
    if managed and FULL and (q := laid_over(w)): s.outer, s.x, s.y, s.w, s.t, s.big = q[0], q[1].x, q[1].y, q[1].w, q[1].h, True
    return s
def floats(a): return bool(a) and a.state == 2 and bool(a.override) and a.kind != 2 and a.w > 3 and a.h > 3 and -a.w < a.x < SIZE[0] and -a.h < a.y < SIZE[1]  # a menu, a hint, a list: something that the window manager has no say in, and that can be seen
LIST = [-1, 0.0, []]
def stack():  # everything a person can see, from the top down. What is put away comes last. Asked again only when the bell has rung since then
    b = bell(); n, now = b.tick, time.monotonic()
    if LIST[0] != n or now - LIST[1] > .5: LIST[:] = n, now, look_around()
    return list(LIST[2])
def look_around():
    _, kids = tree_of(ROOT); tops = set(kids); mine = {}; here = one(ROOT, '_NET_CURRENT_DESKTOP'); out, away = [], []
    for c in prop(ROOT, '_NET_CLIENT_LIST_STACKING') or prop(ROOT, '_NET_CLIENT_LIST') or []: mine[frame_of(c, tops)] = c
    all_ = {c & BASE for c in mine.values()}
    for k in reversed(kids):
        if c := mine.pop(k, None): s = describe(c, k)
        else:
            a = attr(k)
            if not floats(a): continue
            if fills(a) and not title(k):  # the glass pane of a window manager, or the screen of a game
                if k & BASE in all_: FULL[k & BASE] = k
                if k & BASE in all_ or glass(k): continue
            s = describe(k, k, False, a)
            if not s or not s.pid: continue
        if not s: continue
        if c and s.kind not in ('dock', 'desktop') and not s.small and (n := prop(c, '_NET_WM_DESKTOP', 1)) and n[0] not in (here, 0xffffffff, 0xffffffffffffffff): continue  # on another desktop
        (away if s.small else out).append(s)
    return out + away
def win(h):  # None when it is gone
    a = attr(h) if h else None
    if not a: return None
    f = frame_of(h); return describe(h, f, not a.override, a) if f else None
def there(h): return bool(h) and attr(h) is not None and frame_of(h) != 0
def shown(h): a = attr(h) if h else None; return bool(a) and (a.state == 2 or (prop(h, 'WM_STATE', 2) or [0])[0] == 3)
def small(h): return '_NET_WM_STATE_HIDDEN' in {atom_name(x) for x in prop(h, '_NET_WM_STATE', 32) or []}
def big(h): return {'_NET_WM_STATE_MAXIMIZED_VERT', '_NET_WM_STATE_MAXIMIZED_HORZ'} <= {atom_name(x) for x in prop(h, '_NET_WM_STATE', 32) or []}
def title(h): return words_of(prop(h, '_NET_WM_NAME')) or (prop(h, 'WM_NAME') or b'').decode('latin-1').rstrip('\0')
def front():
    h, wide = one(ROOT, '_NET_ACTIVE_WINDOW'), bell().wide; kids = tree_of(ROOT)[1] if wide else []; w = next((k for k in reversed(kids) if k in wide), 0)  # the pane of a compositor says that it has come as well, and is in no list
    if not w or h and frame_of(h) in kids[kids.index(w):]: return h
    return next((c for c in prop(ROOT, '_NET_CLIENT_LIST') or [] if c & BASE == w & BASE), w)  # what covers the whole screen has the keys as well, and the window manager still names the window below it
def owner(h): o = one(h, 'WM_TRANSIENT_FOR'); return o if o not in (0, h, ROOT) else 0
def pid(h): k = STAYS.get(h); return k[0] if k and k[0] and alive(k[0]) else (s.pid if (s := win(h)) else 0)
def under(x, y):  # the window that lies open at this point
    top = spot(ROOT, int(x), int(y))[2]
    if not top: return next((s.h for s in stack() if s.kind == 'desktop'), 0)
    for c in prop(ROOT, '_NET_CLIENT_LIST') or []:
        if frame_of(c) == top or FULL.get(c & BASE) == top: return c
    return top
def tell(w, name, *l, to=None):
    e = Message(type=33, window=w, what=atom(name), format=32); e.l[:len(l)] = l; X.XSendEvent(D, to or ROOT, 0, 0 if to else 0x180000, byref(e)); X.XFlush(D)
def bring(h, hard=False):  # HARD: past a window manager that would rather not
    if hard: X.XRaiseWindow(PTR(D), ID(h)); X.XSetInputFocus(PTR(D), ID(h), 2, ULONG(0)); X.XSync(D, 0)
    tell(h, '_NET_ACTIVE_WINDOW', 2, 0, 0)
def shut(h): tell(h, '_NET_CLOSE_WINDOW', 0, 2)
def bare(on=True): tell(ROOT, '_NET_SHOWING_DESKTOP', int(on))  # everything out of the way of the desktop, or back again
def show(h, how):  # big, small, back
    if how == 'small': X.XIconifyWindow(D, h, 0); X.XFlush(D); return
    if how == 'back' and small(h): return bring(h)
    tell(h, '_NET_WM_STATE', int(how == 'big'), atom('_NET_WM_STATE_MAXIMIZED_VERT'), atom('_NET_WM_STATE_MAXIMIZED_HORZ'), 2)
def meant_at(g, f, a): return a[:2] if g == 10 else (f[0] + (g - 1) % 3 * (f[2] - a[2]) // 2, f[1] + (g - 1) // 3 * (f[3] - a[3]) // 2)  # which point a program means when it speaks of the place of its window: a corner of the frame (F), the first one for most, or that of its inside (A), as with many a Qt program
def place(h, x, y, w, t):  # what can be seen of it comes there
    for _ in range(3):
        s = win(h)
        if not s or laid_over(h) or h in bell().wide: return
        if abs(s.x - x) + abs(s.y - y) + abs(s.w - w) + abs(s.t - t) < 2: return
        a = attr(h); f = attr(s.outer) if s.outer != h else a; n = prop(h, 'WM_NORMAL_HINTS', 18) or [0]; fx, fy = meant_at(n[17] or 1 if n[0] & 512 and len(n) > 17 else 1, (f.x, f.y, f.w, f.h), (*spot(h)[:2], a.w, a.h)) if s.outer != h else (a.x, a.y)
        X.XMoveResizeWindow(D, h, fx + x - s.x, fy + y - s.y, max(1, a.w + w - s.w), max(1, a.h + t - s.t)); X.XSync(D, 0); was = s.box; end = time.monotonic() + .25
        while time.monotonic() < end and (s := win(h)) and s.box == was: time.sleep(.01)
        time.sleep(.02)
def screen(): a = attr(ROOT); SIZE[:] = a.w, a.h; return 0, 0, a.w, a.h
SIZE = [0, 0]; screen()
def room(h=None):  # the part of the screen that a window may cover
    v = prop(ROOT, '_NET_WORKAREA', 64); x, y, w, t = v[4 * min(one(ROOT, '_NET_CURRENT_DESKTOP'), len(v) // 4 - 1):][:4] if v and len(v) > 3 else screen(); s = win(h) if h else None
    for a, b, c, d in screens():  # of several screens the one it lies on
        if s and a <= s.x + s.w // 2 < a + c and b <= s.y + s.t // 2 < b + d: l, u = max(a, x), max(b, y); return l, u, min(a + c, x + w) - l, min(b + d, y + t) - u
    return x, y, w, t
XN = lib('libXinerama.so.1')
class One(C.Structure): _fields_ = [('n', INT), ('x', C.c_short), ('y', C.c_short), ('w', C.c_short), ('h', C.c_short)]
def screens():
    if not XN: return [screen()]
    n = INT(); sig(XN.XineramaQueryScreens, C.POINTER(One), PTR, PTR); p = XN.XineramaQueryScreens(D, byref(n)); out = [(q.x, q.y, q.w, q.h) for q in p[:n.value]] if p else []; p and X.XFree(p); return out or [screen()]
def density():  # points to the inch, as programs are told
    m = re.search(rb'Xft\.dpi:\s*(\d+)', X.XResourceManagerString(D) or b''); return int(m[1]) if m else 96
DPI = density()

# ---- does a program answer? The question that window managers ask (_NET_WM_PING) waits behind all keys and clicks that were sent before: when the answer comes, they have been taken
PONG = {}; ASKED = [0]
def pings(h): return atom('_NET_WM_PING') in (prop(h, 'WM_PROTOCOLS', 32) or [])
DOUBLE = .4  # two presses within this time are a double click
def answers(h, secs):  # True, False, or None when this program does not know the question. A window that closes now will never answer: nobody waits for that
    if not h or not pings(h): return None if there(h) else False
    b = bell(); ASKED[0] += 1; n = ASKED[0] & 0xffff | 0x70630000; e = PONG[n] = threading.Event(); end = time.monotonic() + secs
    try:
        tell(h, 'WM_PROTOCOLS', atom('_NET_WM_PING'), n, h, to=h)
        while not e.wait(max(0, min(.02, end - time.monotonic()))):
            if time.monotonic() >= end or not there(h): return e.is_set()
        return True
    finally: PONG.pop(n, None)

# ---- the bell: X tells by itself when a window appears, moves, goes, comes to the front or changes its name
class Shown(C.Structure): _fields_ = [('type', INT), ('serial', ULONG), ('sent', INT), ('display', PTR), ('over', ID), ('window', ID), ('own', INT), ('room', C.c_ubyte * 200)]
class Bell(threading.Thread):
    """RINGS: called with (what, window): came gone moved front name state. TICK goes up with each of them. OPEN: the menus that are open. WIDE: the games that have taken the whole screen past the window manager. BOARD: how often something was copied"""
    def __init__(s):
        super().__init__(name='bell', daemon=True); s.rings, s.open, s.wide, s.known = [], {}, {}, set(); s.d = X.XOpenDisplay(None); s.tick = s.board = 0; s.fix = -1
        s.mine = X.XCreateSimpleWindow(s.d, ROOT, -10, -10, 1, 1, 0, 0, 0); X.XSelectInput(s.d, ROOT, 0xa0000 | 0x400000)  # 0x20000 with it: Qt sends its answer to the question whether it is alive only to those who ask for this too
        if FX:
            a, b = INT(), INT()
            if FX.XFixesQueryExtension(s.d, byref(a), byref(b)): s.fix = a.value; FX.XFixesSelectSelectionInput(s.d, s.mine, atom('CLIPBOARD'), 7)
        s.clients(); X.XSync(s.d, 0)
        for k in tree_of(ROOT)[1]: s.menu(k)
        s.start()
    def menu(s, w):
        a = attr(w); k = floats(a) and lasting(w, False)[3]
        if k == 'menu': s.open[w] = time.time()
        elif k == 'window' and fills(a) and not glass(w): s.wide[w] = time.time()
    def clients(s):  # a new name is told only by the window that has it
        now = set(prop(ROOT, '_NET_CLIENT_LIST') or []); [forget(w) for w in s.known - now]; [X.XSelectInput(s.d, w, 0x400000) for w in now - s.known]; s.known = now
    def run(s):
        e = Message(); what = {atom('_NET_ACTIVE_WINDOW'): 'front', atom('_NET_CLIENT_LIST'): 'came', atom('_NET_CLIENT_LIST_STACKING'): 'moved', atom('_NET_WM_NAME'): 'name', atom('WM_NAME'): 'name', atom('_NET_WM_STATE'): 'state', atom('WM_STATE'): 'state', atom('_NET_CURRENT_DESKTOP'): 'moved'}; proto, ping, lists = atom('WM_PROTOCOLS'), atom('_NET_WM_PING'), atom('_NET_CLIENT_LIST')
        while True:
            X.XNextEvent(s.d, byref(e))
            if e.type == 33:
                if e.what == proto and e.l[0] == ping and (p := PONG.get(e.l[1])): p.set()
                continue
            if e.type == s.fix: s.board += 1; continue
            q = C.cast(byref(e), C.POINTER(Shown))[0]; w, k = q.window, None
            if e.type == 28:
                k = what.get(w); w = e.window
                if k == 'came' and q.window == lists: s.clients()
            elif e.type == 19: k = 'came'; q.own and s.menu(w)
            elif e.type in (17, 18): k = 'gone'; s.open.pop(w, None); s.wide.pop(w, None)
            elif e.type in (21, 22, 26): k = 'moved'
            if not k: continue
            s.tick += 1
            for f in list(s.rings):
                try: f(k, w)
                except Exception: pass  # whoever listens must not make it deaf
            if k == 'gone': forget(w)
def forget(w):  # the number of a window that has gone is given to another one very soon
    for k in KNOWN: k.pop(w, None)
BELL = [None]; ONCE = threading.RLock()
def bell():
    with ONCE:
        if not BELL[0]: BELL[0] = Bell()
        return BELL[0]
def open_menus(): return list(bell().open)
XS = lib('libXss.so.1')
class Idle(C.Structure): _fields_ = [('window', ID), ('state', INT), ('kind', INT), ('since', ULONG), ('idle', ULONG), ('mask', ULONG)]
if XS: sig(XS.XScreenSaverQueryInfo, INT, PTR, ID, PTR)
def idle(): i = Idle(); return i.idle / 1000 if XS and XS.XScreenSaverQueryInfo(D, ROOT, byref(i)) else 99.0  # seconds since the last key or movement, whoever made it
def by_hand(ring, needed):  # calls RING(how much) for what the person does with mouse and keys. What is sent from here comes from a device of its own (XTEST)
    def run():
        if not XI: return
        d = X.XOpenDisplay(None); a, b, c = INT(), INT(), INT()
        if not X.XQueryExtension(d, b'XInputExtension', byref(a), byref(b), byref(c)): return
        class Mask(C.Structure): _fields_ = [('device', INT), ('n', INT), ('bits', PTR)]
        class Raw(C.Structure): _fields_ = [('type', INT), ('serial', ULONG), ('sent', INT), ('display', PTR), ('ext', INT), ('evtype', INT), ('time', ULONG), ('device', INT), ('source', INT), ('detail', INT), ('flags', INT), ('n', INT), ('mask', C.POINTER(C.c_ubyte)), ('values', C.POINTER(C.c_double)), ('raw', C.POINTER(C.c_double))]
        class Info(C.Structure): _fields_ = [('id', INT), ('name', C.c_char_p), ('use', INT), ('to', INT), ('on', INT), ('n', INT), ('classes', PTR)]
        sig(XI.XISelectEvents, INT, PTR, ID, PTR, INT); sig(XI.XIQueryDevice, C.POINTER(Info), PTR, INT, PTR); v = INT(2), INT(2); XI.XIQueryVersion(PTR(d), byref(v[0]), byref(v[1])); n = INT(); q = XI.XIQueryDevice(d, 0, byref(n)); own = {q[i].id for i in range(n.value) if b'XTEST' in (q[i].name or b'')}
        bits = (C.c_ubyte * 4)(); [bits.__setitem__(k >> 3, bits[k >> 3] | 1 << (k & 7)) for k in (13, 15, 17)]; m = Mask(1, 4, C.addressof(bits)); XI.XISelectEvents(d, ROOT, byref(m), 1); X.XFlush(d); e = Cookie(); f = X.XConnectionNumber(d)
        while needed():
            if not X.XPending(d) and not select.select([f], [], [], .5)[0]: continue
            while X.XPending(d):
                X.XNextEvent(d, byref(e))
                if e.type == 35 and e.ext == a.value and X.XGetEventData(d, byref(e)):
                    r = C.cast(e.data, C.POINTER(Raw))[0]
                    if r.source not in own and r.device not in own: ring(100 if e.evtype != 17 else sum(abs(r.raw[i]) for i in range(sum(bin(r.mask[j]).count('1') for j in range(r.n)))))
                    X.XFreeEventData(d, byref(e))
        X.XCloseDisplay(d)
    t = threading.Thread(target=run, name='ear', daemon=True); t.start(); return t

# ---- mouse and keys
BUTTON = {'left': 1, 'middle': 2, 'right': 3}
def pointer(): r, c, x, y, a, b, m = ID(), ID(), INT(), INT(), INT(), INT(), UINT(); X.XQueryPointer(D, ROOT, byref(r), byref(c), byref(x), byref(y), byref(a), byref(b), byref(m)); return x.value, y.value
def cornered(x, y): return False  # a corner of the desktop that opens something when the pointer leaves it: only GNOME has one
HOLD = threading.Lock()
SENT = [0.0]  # when the last key or click went out
def send(events):
    SENT[0] = time.monotonic()
    with HOLD:
        for e in events:
            if e[0] == 'move': T.XTestFakeMotionEvent(D, -1, int(e[1]), int(e[2]), 0)
            elif e[0] == 'button': T.XTestFakeButtonEvent(D, BUTTON[e[1]], int(e[2]), 0)
            elif e[0] == 'key': T.XTestFakeKeyEvent(D, e[1], int(e[2]), 0)
            elif e[0] == 'by': T.XTestFakeRelativeMotionEvent(D, int(e[1]), int(e[2]), 0)
            elif e[0] == 'wheel':
                for n, more, less in ((e[1], 7, 6), (e[2], 4, 5)):  # right and left, up and down
                    for _ in range(abs(int(n))): b = more if n > 0 else less; T.XTestFakeButtonEvent(D, b, 1, 0); T.XTestFakeButtonEvent(D, b, 0, 0)
        X.XSync(D, 0)
SIGN = {'return': 'Return', 'enter': 'Return', 'tab': 'Tab', 'escape': 'Escape', 'esc': 'Escape', 'space': 'space', 'backspace': 'BackSpace', 'delete': 'Delete', 'del': 'Delete', 'forwarddelete': 'Delete', 'insert': 'Insert', 'home': 'Home', 'end': 'End', 'pageup': 'Prior', 'pagedown': 'Next', 'left': 'Left', 'up': 'Up', 'right': 'Right', 'down': 'Down', 'apps': 'Menu', 'menu': 'Menu', 'capslock': 'Caps_Lock', 'printscreen': 'Print', 'pause': 'Pause', 'numlock': 'Num_Lock', 'scrolllock': 'Scroll_Lock',
        'volumeup': 'XF86AudioRaiseVolume', 'volumedown': 'XF86AudioLowerVolume', 'mute': 'XF86AudioMute', 'volumemute': 'XF86AudioMute', 'play': 'XF86AudioPlay', 'playpause': 'XF86AudioPlay', 'nexttrack': 'XF86AudioNext', 'prevtrack': 'XF86AudioPrev', 'stoptrack': 'XF86AudioStop', 'browserback': 'XF86Back', 'browserforward': 'XF86Forward', 'ctrl': 'Control_L', 'control': 'Control_L', 'shift': 'Shift_L', 'alt': 'Alt_L', 'option': 'Alt_L', 'win': 'Super_L', 'windows': 'Super_L', 'super': 'Super_L', 'cmd': 'Super_L', 'command': 'Super_L', 'altgr': 'ISO_Level3_Shift',
        **{f'numpad{i}': f'KP_{i}' for i in range(10)}, 'numpadmultiply': 'KP_Multiply', 'numpadplus': 'KP_Add', 'numpadminus': 'KP_Subtract', 'numpadperiod': 'KP_Decimal', 'numpaddivide': 'KP_Divide', 'numpadenter': 'KP_Enter', **{f'f{i}': f'F{i}' for i in range(1, 25)}}
KEYS = {}; SPARE = []; LAY = [None]  # keysym -> [(keycode, with shift, with altgr)] of the group in use; codes that nothing lies on; which map that is
class Group(C.Structure): _fields_ = [('group', C.c_ubyte), ('rest', C.c_ubyte * 40)]
def learn(again=False):  # which sign lies on which key at this moment
    g = Group(); X.XkbGetState(D, 0x100, byref(g))
    if not again and LAY[0] == g.group: return
    a, b, n = INT(), INT(), INT(); X.XDisplayKeycodes(D, byref(a), byref(b)); p = X.XGetKeyboardMapping(D, a.value, b.value - a.value + 1, byref(n)); m = C.cast(p, C.POINTER(ULONG))[:(b.value - a.value + 1) * n.value]; X.XFree(p); KEYS.clear(); SPARE[:] = []
    for i in range(b.value - a.value + 1):
        row = m[i * n.value:(i + 1) * n.value]; k = a.value + i
        if not any(row): SPARE.append(k); continue
        two = g.group % 2 * 2 if len(row) > 3 and any(row[2:4]) else 0
        for j, (s, l3) in {two: (0, 0), two + 1: (1, 0), 4: (0, 1), 5: (1, 1)}.items():
            if j < len(row) and row[j]: KEYS.setdefault(row[j], []).append((k, s, l3))
        if row[0] and not (len(row) > 1 and row[1]) and 0x61 <= row[0] <= 0x7a: KEYS.setdefault(row[0] - 32, []).append((k, 1, 0))  # one sign alone: the capital lies above it
    [v.sort(key=lambda x: (x[2], x[1])) for v in KEYS.values()]; LAY[0] = g.group
def keysym(ch):
    n = ord(ch); return {'\n': 0xff0d, '\t': 0xff09, '\b': 0xff08}.get(ch) or (n if 0x20 <= n < 0x7f or 0xa0 <= n < 0x100 else 0x1000000 | n)
def syms(ch):  # a Russian, Greek or Chinese keyboard may know a sign by an older number
    s = keysym(ch); return [s, *([o] if (o := OLD.get(ord(ch))) else [])]
OLD = {0x20ac: 0x20ac, **{0x430 + i: v for i, v in enumerate([0x6c1, 0x6c2, 0x6d7, 0x6c7, 0x6c4, 0x6c5, 0x6d6, 0x6da, 0x6c9, 0x6ca, 0x6cb, 0x6cc, 0x6cd, 0x6ce, 0x6cf, 0x6d0, 0x6d2, 0x6d3, 0x6d4, 0x6d5, 0x6c6, 0x6c8, 0x6c3, 0x6de, 0x6db, 0x6dd, 0x6df, 0x6d9, 0x6d8, 0x6dc, 0x6c0, 0x6d1])}}
OLD.update({k - 32: v + 32 for k, v in list(OLD.items()) if 0x430 <= k < 0x450})
def code(name):  # the number of a key by its name. None: there is none
    learn(); s = X.XStringToKeysym(SIGN[name].encode()) if name in SIGN else 0; k = KEYS.get(s); return k[0][0] if k else None
LATIN = dict(zip('qwertyuiop[]', range(24, 36))) | dict(zip("asdfghjkl;'`", range(38, 50))) | dict(zip('\\zxcvbnm,./', range(51, 62))) | dict(zip('1234567890-=', range(10, 22)))  # where the letters lie on every keyboard, whatever is written on them
def layout(ch, plain=False):  # (the key a sign lies on, shift, altgr). PLAIN: as part of a shortcut: with a Russian keyboard the key where the s always is
    learn(); k = next((KEYS[s] for s in syms(ch) if s in KEYS), None)
    if k: return k[0]
    return (LATIN[ch.lower()], 0, 0) if plain and ch.lower() in LATIN else None
class Row(C.Structure): _fields_ = [('per', INT), ('codes', C.POINTER(C.c_ubyte))]
class With(C.Structure): _fields_ = [('mods', INT), ('status', INT)]
class Heard(C.Structure): _fields_ = [('dev', INT), ('len', INT), ('bits', PTR)]
ASKED_FOR = {}
def grabbed(v, held_):  # does the desktop keep this key for itself (the window manager, a program for shortcuts)? Then no window ever gets it. V: its number, HELD_: the numbers of those that are held with it. X gives one key to one program only and refuses it to the next: that tells it
    if not ASKED_FOR: sig(X.XGrabKey, INT, PTR, INT, UINT, ID, INT, INT, INT); sig(X.XUngrabKey, INT, PTR, INT, UINT, ID); sig(X.XGetModifierMapping, C.POINTER(Row), PTR); sig(X.XFreeModifiermap, INT, C.POINTER(Row)); XI and (sig(XI.XIQueryVersion, INT, PTR, PTR, PTR), XI.XIQueryVersion(D, byref(INT(2)), byref(INT(2))), sig(XI.XIGrabKeycode, INT, PTR, INT, INT, ID, INT, INT, INT, PTR, INT, PTR), sig(XI.XIUngrabKeycode, INT, PTR, INT, INT, ID, INT, PTR))
    k = v, *sorted(set(held_)); now = time.monotonic()
    if k in ASKED_FOR and now - ASKED_FOR[k][1] < 60: return ASKED_FOR[k][0]
    m = X.XGetModifierMapping(D); n = m.contents.per; mask = sum(1 << i for i in range(8) if set(m.contents.codes[i * n:(i + 1) * n]) & set(held_)); X.XFreeModifiermap(m); X.XSync(D, 0); was = BAD[0]
    X.XGrabKey(D, v, mask, ROOT, 0, 1, 1); X.XSync(D, 0); no = BAD[0] > was
    if not no: X.XUngrabKey(D, v, mask, ROOT)
    if not no and XI:  # GNOME asks for its keys in the newer way, and the two do not know of each other
        b = (C.c_ubyte * 4)(4); h = Heard(1, 4, C.addressof(b)); w = With(mask, 0); no = XI.XIGrabKeycode(D, 1, v, ROOT, 1, 1, 0, byref(h), 1, byref(w)) > 0
        if not no: XI.XIUngrabKeycode(D, 1, v, ROOT, 1, byref(w))
    X.XSync(D, 0); ASKED_FOR[k] = no, now; return no
def held(): b = C.create_string_buffer(32); X.XQueryKeymap(D, b); r = b.raw; return {i for i in range(8, 256) if r[i >> 3] >> (i & 7) & 1}
def capsed(): g = (C.c_ubyte * 40)(); X.XkbGetState(D, 0x100, byref(g)); return bool(g[3] & 2 or g[6] & 2)
def write(text, gap, look, taken):  # signs, as they are. LOOK(n): before every tenth, whether to go on. TAKEN(): waits until the program has read the keys so far
    shift, more = code('shift'), code('altgr'); n = 0; caps = capsed(); down = []
    try:
        for part in borrow(text):
            if n and LENT: taken()
            row = []
            for ch, (k, s, g) in part:
                if n % 10 == 0:
                    if row: send(row); row = []
                    look(n)
                want = [shift] * (s ^ (caps and ch.isalpha() and ch.isascii())) + [more] * (g and more is not None)
                if want != down: row += [('key', x, 0) for x in down if x not in want] + [('key', x, 1) for x in want if x not in down]; down = want
                row += [('key', k, 1), ('key', k, 0)]; n += 1
                if gap: send(row); row = []; time.sleep(gap)
            row += [('key', x, 0) for x in down]; down = []; send(row)
        if LENT: taken()
    finally: down and send([('key', x, 0) for x in down]); returned()
LENT = []  # keys that carry a sign for the moment
def borrow(text):  # signs that are on no key get one of the keys that nothing lies on, as many at a time as there are. [(so much of the text, what to press)]
    learn(); part, need = [], {}
    for ch in text:
        k = layout(ch)
        if not k:
            if ch not in need and len(need) >= len(SPARE[:60]): yield give(part, need); part, need = [], {}
            need.setdefault(ch, None)
        part.append((ch, k))
    if part: yield give(part, need)
def give(part, need):
    if need:
        for c, ch in zip(SPARE, need): s = keysym(ch); X.XChangeKeyboardMapping(D, c, 2, byref((ULONG * 2)(s, s)), 1); need[ch] = c; c in LENT or LENT.append(c)
        X.XSync(D, 0); time.sleep(.03)  # programs hear of it by themselves, and look it up when the first key comes
    return [(ch, k or (need[ch], 0, 0)) for ch, k in part]
def returned():
    for c in LENT: X.XChangeKeyboardMapping(D, c, 2, byref((ULONG * 2)(0, 0)), 1)
    if LENT: LENT.clear(); X.XSync(D, 0)
def method():  # an input method that would turn letters into signs: what shuts it, and what opens it again. None: there is none, or it is off
    def run(*a):
        try: return subprocess.run(a, capture_output=True, text=True, timeout=1).stdout.strip()
        except (OSError, subprocess.SubprocessError): return ''
    if time.monotonic() - NO_IM[0] < 20: return None
    names = {n for _, _, n in processes()}
    for x in ('fcitx5', 'fcitx'):
        if x in names: return (lambda: run(x + '-remote', '-o')) if run(x + '-remote') == '2' and run(x + '-remote', '-c') is not None else None
    if 'ibus-daemon' in names and (was := run('ibus', 'engine')) and not was.startswith('xkb:'): run('ibus', 'engine', 'xkb:us::eng'); return lambda: run('ibus', 'engine', was)
    NO_IM[0] = time.monotonic(); return None
NO_IM = [-99.0]
CURSOR = [None, '']
def cursor():  # what the pointer looks like, by its name: text, watch, ..
    class Cur(C.Structure): _fields_ = [('x', C.c_short), ('y', C.c_short), ('w', C.c_ushort), ('h', C.c_ushort), ('xhot', C.c_ushort), ('yhot', C.c_ushort), ('serial', ULONG), ('pixels', C.POINTER(ULONG)), ('atom', ID), ('name', C.c_char_p)]
    if not FX: return ''
    a, b = INT(), INT()
    if not CURSOR[0]: FX.XFixesQueryExtension(D, byref(a), byref(b)); v = INT(4), INT(0); FX.XFixesQueryVersion(PTR(D), byref(v[0]), byref(v[1])); CURSOR[0] = True
    p = FX.XFixesGetCursorImage(D)
    if not p: return ''
    c = C.cast(p, C.POINTER(Cur))[0]; n = (c.name or b'').decode('latin-1').lower()
    if not n: n = 'none' if not any(c.pixels[i] >> 24 & 255 for i in range(c.w * c.h)) else 'text' if c.h >= 9 and max(sum((c.pixels[y * c.w + x] >> 24 & 255) > 100 for x in range(c.w)) for y in range(c.h // 2 - 2, c.h // 2 + 2)) <= 4 and sum((v >> 24 & 255) > 100 for v in c.pixels[:c.w * c.h]) >= 9 else ''  # without a name: thin in the middle is the upright bar
    X.XFree(p); return n

# ---- pictures
def pixels(d, x, y, w, t):  # BGRX of a window or pixmap
    p = X.XGetImage(D, d, x, y, w, t, 0xffffffffffffffff, 2)
    if not p: return None
    i = C.cast(p, C.POINTER(Image))[0]
    try:
        if i.bpp != 32: return None
        return C.string_at(i.data, i.row * i.h) if i.row == 4 * w else b''.join(C.string_at(i.data + r * i.row, 4 * w) for r in range(i.h))
    finally: i.destroy(p)
def grab(x, y, w, t):  # a piece of the screen as it looks now. What lies beyond its edge is black
    _, _, W, H = screen(); a, b, c, d = max(x, 0), max(y, 0), min(x + w, W), min(y + t, H)
    if (a, b, c, d) == (x, y, x + w, y + t): return pixels(ROOT, x, y, w, t) or bytes(4 * w * t)
    out = bytearray(4 * w * t)
    if c > a and d > b and (raw := pixels(ROOT, a, b, c - a, d - b)):
        for r in range(d - b): k = 4 * ((b - y + r) * w + a - x); out[k:k + 4 * (c - a)] = raw[4 * r * (c - a):4 * (r + 1) * (c - a)]
    return bytes(out)
REDIRECTED = set()
def picture(h):  # (width, height, BGRX) of a window, also when something lies over it. None: it gives none
    s = win(h)
    if not s or s.small or not XC: return None
    f = s.outer; a = attr(f)
    if f not in REDIRECTED: XC.XCompositeRedirectWindow(D, f, 0); X.XSync(D, 0); REDIRECTED.add(f); answers(h, .5); time.sleep(.05)  # from now on it keeps a picture of itself. What was covered is drawn first
    n = BAD[0]; p = XC.XCompositeNameWindowPixmap(D, f); X.XSync(D, 0)
    if BAD[0] != n or not p: return None
    try: x, y = s.x - a.x, s.y - a.y; x, y = max(0, x), max(0, y); w, t = min(s.w, a.w - x), min(s.t, a.h - y); raw = pixels(p, x, y, w, t); return raw and (w, t, raw)
    finally: X.XFreePixmap(D, p)

# ---- the clipboard. On X nothing lies there: whoever has copied something hands it over when somebody wants it. So what is put there from here is kept by a thread of ours, and at the end by a small process
CLIP, WANTS = 'CLIPBOARD', ('UTF8_STRING', 'text/plain;charset=utf-8', 'text/plain', 'STRING', 'TEXT'); BIGGEST = 200_000
class Keeper(threading.Thread):  # hands over what we have put on the clipboard
    def __init__(s):
        super().__init__(name='clipboard', daemon=True); s.d = X.XOpenDisplay(None); s.w = X.XCreateSimpleWindow(s.d, ROOT, -10, -10, 1, 1, 0, 0, 0); s.things = {}; s.has = False; s.taken = {}; s.going = {}; s.lock = threading.Lock(); s.start()
    def lay(s, things):  # {name of a kind: bytes}
        with s.lock: s.things = things; s.taken = {}
        for _ in range(20):
            X.XSetSelectionOwner(s.d, atom(CLIP), s.w, 0); X.XSync(s.d, 0)
            if X.XGetSelectionOwner(D, atom(CLIP)) == s.w: s.has = True; return True
            time.sleep(.01)
        return False
    def put(s, w, p, kind, data, f=8):
        b = (C.c_ubyte * max(1, len(data))).from_buffer_copy(data or b'\0') if f == 8 else (ULONG * len(data))(*data); X.XChangeProperty(s.d, w, p, kind, f, 0, byref(b), len(data))
    def run(s):
        e = Message(); f = X.XConnectionNumber(s.d)
        while True:
            if not X.XPending(s.d) and not select.select([f], [], [], 1)[0]: continue
            X.XNextEvent(s.d, byref(e))
            if e.type == 29: s.has = False  # somebody else has copied something
            elif e.type == 30: s.give(C.cast(byref(e), C.POINTER(Wish))[0])
            elif e.type == 28:  # a large thing goes over in pieces: the last one was taken
                c = C.cast(byref(e), C.POINTER(Changed))[0]
                if c.state == 1 and (g := s.going.get((c.window, c.atom))): kind, data, at = g; s.put(c.window, c.atom, kind, data[at:at + BIGGEST]); X.XFlush(s.d); g[2] = at + BIGGEST; at >= len(data) and s.going.pop((c.window, c.atom))
    def give(s, q):
        with s.lock: things = s.things
        name = atom_name(q.target); p = q.property or q.target; r = Reply(type=31, requestor=q.requestor, selection=q.selection, target=q.target, property=p, time=q.time); data = things.get(name)
        if data is None and name in WANTS: data = next((things[k] for k in WANTS if k in things), None)
        if name == 'TARGETS': s.put(q.requestor, p, 4, [atom('TARGETS'), atom('TIMESTAMP'), *[atom(k) for k in things]], 32)
        elif name == 'TIMESTAMP': s.put(q.requestor, p, 19, [0], 32)
        elif data is None: r.property = 0
        elif len(data) > BIGGEST: X.XSelectInput(s.d, q.requestor, 0x400000); s.going[q.requestor, p] = [q.target, data, 0]; s.put(q.requestor, p, atom('INCR'), [len(data)], 32)
        else: s.put(q.requestor, p, q.target, data)
        if data is not None: k = q.requestor & BASE; s.taken[k] = s.taken.get(k, 0) + 1
        X.XSendEvent(s.d, q.requestor, 0, 0, byref(r)); X.XFlush(s.d)
KEEPER = [None]
def keeper():
    with ONCE:
        if not KEEPER[0]: KEEPER[0] = Keeper()
        return KEEPER[0]
def fetch(name, secs=1.0):  # what is on the clipboard in this form. None: nothing, or nobody answers
    d = X.XOpenDisplay(None); w = X.XCreateSimpleWindow(d, ROOT, -10, -10, 1, 1, 0, 0, 0); X.XSelectInput(d, w, 0x400000); e = Message(); p = atom('PC_BOARD'); f = X.XConnectionNumber(d); end = time.monotonic() + secs
    def wait(kind, ok=lambda: True):
        while time.monotonic() < end:
            if not X.XPending(d) and not select.select([f], [], [], max(0, end - time.monotonic()))[0]: return False
            X.XNextEvent(d, byref(e))
            if e.type == kind and ok(): return True
        return False
    try:
        X.XConvertSelection(d, atom(CLIP), atom(name), p, w, 0); X.XFlush(d)
        if not wait(31) or not C.cast(byref(e), C.POINTER(Reply))[0].property: return None
        kind, n, m, left, q = ID(), INT(), ULONG(), ULONG(), PTR(); X.XGetWindowProperty(d, w, p, 0, 0x7ffffff, 1, 0, byref(kind), byref(n), byref(m), byref(left), byref(q)); X.XFlush(d)
        part = lambda: C.string_at(q, m.value * (1 if n.value == 8 else 2 if n.value == 16 else 8)) if q else b''
        got = part(); q and X.XFree(q)
        if kind.value != atom('INCR'): return got if n.value == 8 else list(memoryview(got).cast('L')) if n.value == 32 else got
        out = []
        while True:
            end = time.monotonic() + secs
            if not wait(28, lambda: (c := C.cast(byref(e), C.POINTER(Changed))[0]).atom == p and c.state == 0): return None
            q = PTR(); X.XGetWindowProperty(d, w, p, 0, 0x7ffffff, 1, 0, byref(kind), byref(n), byref(m), byref(left), byref(q)); X.XFlush(d); got = part(); q and X.XFree(q)
            if not got: return b''.join(out)
            out.append(got)
    finally: X.XCloseDisplay(d)
def number(): return bell().board  # goes up whenever something is copied
def kinds(): o = X.XGetSelectionOwner(D, atom(CLIP)); return [atom_name(a) for a in fetch('TARGETS') or [] if a] if o else []
SECRET = 'x-kde-passwordManagerHint'
SECRETLY = {SECRET: b'secret'}  # what only passes through stays out of the history that some programs keep
def board():  # ('text', it), ('files', [paths]), ('picture', a file as png), ('secret', '') or ('nothing', '')
    import urllib.parse as u; k = kinds()
    if SECRET in k and (fetch(SECRET) or b'').startswith(b'secret'): return 'secret', ''
    if 'text/uri-list' in k and (b := fetch('text/uri-list')) and b'file://' in b: return 'files', [u.unquote(x[7:].split('/', 1)[-1] if not x.startswith('file:///') else x[7:]) for x in b.decode('utf-8', 'replace').split() if x.startswith('file://')]
    if t := next((x for x in WANTS if x in k), None): return 'text', (fetch(t) or b'').decode('utf-8' if t != 'STRING' else 'latin-1', 'replace').replace('\r\n', '\n')
    if p := next((x for x in ('image/png', 'image/bmp', 'image/jpeg') if x in k), None): return 'picture', fetch(p, 4) or b''
    return 'nothing', ''
def as_text(s): b = s.encode('utf-8'); return {**({'application/x-libreoffice-tsvc': b} if '\t' in s else {}), 'UTF8_STRING': b, 'text/plain;charset=utf-8': b, 'text/plain': b, 'STRING': s.encode('latin-1', 'replace'), 'TEXT': b}
def as_files(ps):
    import urllib.parse as u; f = '\r\n'.join('file://' + u.quote(str(p)) for p in ps) + '\r\n'; return {'text/uri-list': f.encode(), 'x-special/gnome-copied-files': ('copy\n' + f.replace('\r\n', '\n').strip()).encode(), 'x-special/mate-copied-files': ('copy\n' + f.replace('\r\n', '\n').strip()).encode(), 'UTF8_STRING': '\n'.join(map(str, ps)).encode()}
def as_picture(b): return {{b'\x89P': 'image/png', b'BM': 'image/bmp', b'\xff\xd8': 'image/jpeg'}.get(b[:2], 'image/png'): b}
def lay(things):
    n = number(); ok = keeper().lay(things); end = time.monotonic() + .1
    while ok and number() == n and time.monotonic() < end: time.sleep(.001)
    return ok
def kept(most=200_000_000, secs=1.0):  # everything on it, or None when it cannot be kept whole
    if KEEPER[0] and KEEPER[0].has: return dict(KEEPER[0].things)
    out, end, n = {}, time.monotonic() + secs, 0
    for k in kinds():
        if k in ('TARGETS', 'TIMESTAMP', 'MULTIPLE', 'SAVE_TARGETS', 'DELETE', 'INSERT_PROPERTY', 'INSERT_SELECTION'): continue
        if k.startswith('image/') and any(x.startswith('image/') for x in out) and 'image/png' in out: continue  # the same picture once more
        b = fetch(k, max(.1, end - time.monotonic()))
        if time.monotonic() > end: return None
        if b is None: continue
        if isinstance(b, list): b = b''.join(struct.pack('=L', x & 0xffffffff) for x in b)
        n += len(b)
        if n > most: return None
        out[k] = b
    return out
def clear(): X.XSetSelectionOwner(D, atom(CLIP), 0, 0); X.XSync(D, 0); return True
def handed(h): return KEEPER[0].taken.get(h & BASE, 0) if KEEPER[0] else 0  # how often the program of this window has taken what lies there from us
def leave(): leave_with(__file__)
def leave_with(file):  # this process ends: what we have put on the clipboard is kept by a small one of its own, until somebody copies something else
    k = KEEPER[0]
    if not k or not k.has or not k.things: return
    import base64, json; me = subprocess.Popen([sys.executable, os.path.abspath(file), 'keep'], stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True, close_fds=True)
    me.stdin.write(json.dumps({a: base64.b64encode(b).decode() for a, b in k.things.items()}).encode()); me.stdin.close(); end = time.monotonic() + 1
    while k.has and time.monotonic() < end: time.sleep(.005)

# ---- processes, from /proc
def stat(p):
    try:
        with open(f'/proc/{p}/stat', 'rb') as f: b = f.read()
        i = b.rindex(b')'); return [b[b.index(b'(') + 1:i].decode('utf-8', 'replace'), *b[i + 2:].split()]  # name, state, parent, ..
    except (OSError, ValueError): return None
TICK = os.sysconf('SC_CLK_TCK'); BOOT = next((int(l.split()[1]) for l in open('/proc/stat') if l.startswith('btime')), 0)
def processes():  # (number, that of the one that started it, name) of all that run
    out = []
    for n in os.listdir('/proc'):
        if n.isdigit() and (s := stat(n)) and s[1] != b'Z': out.append((int(n), int(s[2]), (os.path.basename(e) if (e := line(int(n), True)) else s[0]).lower()))
    return out
def apart(a):  # Chrome and all that is built on it write their words into one, with blanks between them
    if len(a) != 1 or ' -' not in a[0] and ' /' not in a[0] or os.path.exists(a[0]): return a
    out = []
    for w in a[0].split(' '):
        if out and out[-1].startswith('/') and not os.path.exists(out[-1]) and os.path.isdir(os.path.dirname(out[-1])): out[-1] += ' ' + w  # a blank in the name of a file
        else: out.append(w)
    return out
def line(p, first=False):  # the words it was started with
    try:
        with open(f'/proc/{p}/cmdline', 'rb') as f: a = f.read(200 if first else -1).decode('utf-8', 'replace').split('\0')
        return a[0].split(' ')[0] if first else apart([x for x in a if x] if a[-1] == '' else a)
    except OSError: return '' if first else []
def alive(p): s = stat(p); return bool(s) and s[1] not in (b'Z', b'X')
def up(p): s = stat(p); return int(s[2]) if s else 0
def born(p): s = stat(p); return BOOT + int(s[20]) / TICK if s else 0
def file(p):
    try: return os.readlink(f'/proc/{p}/exe').removesuffix(' (deleted)')
    except PermissionError: a = line(p, True); return os.path.realpath(a) if a.startswith('/') else shutil.which(a) or a  # a program of the administrator does not show its file, only how it was called
    except OSError: return ''
def running(p):
    """Is a command at work in the terminal of this program, in the one that was typed into last? The terminal itself tells: while it works it stands as the shell has left it, takes whole lines and shows them, and nobody reads one. A prompt, an editor and a pager take single keys, a question reads a line, and one for a password shows nothing of it. The answer is how much it has done so far, in seconds of work and megabytes, with all that it has started: what changes nothing about that for long may be waiting for something that never comes.
    Less than nothing: it is at work or asks for something, and nobody can tell which, for sudo runs it in a second terminal behind this one, and that belongs to the administrator."""
    import termios; every = [(n, s) for n in os.listdir('/proc') if n.isdigit() and (s := stat(n))]; last = None
    def waits(n):
        try:
            with open(f'/proc/{n}/wchan') as f: return f.read()
        except OSError: return ''
    def lines(to):  # does it take whole lines, and show them? None: it cannot be opened
        try:
            f = os.open(to, os.O_RDONLY | os.O_NOCTTY | os.O_NONBLOCK)
            try: how = termios.tcgetattr(f)[3]; return bool(how & termios.ICANON and how & termios.ECHO)
            finally: os.close(f)
        except (OSError, termios.error): return None
    def with_all(its):  # and with what they have started
        while more := {n for n, s in every if s[2].decode() in its} - its: its |= more
        return its
    for n, s in every:
        if int(s[2]) != p or s[5] == b'0': continue
        try: to = os.readlink(f'/proc/{n}/fd/0'); at = os.stat(to).st_atime
        except OSError: continue
        if to.startswith('/dev/') and (last is None or at > last[0]): last = at, to, s
    if not last or (whole := lines(last[1])) is None: return False
    first = front = {n: s for n, s in every if s[3] == last[2][6]}; tty = last[2][5]
    for _ in range(4):  # it hands every key on to a terminal of its own, as sudo and apt do: then that one tells
        if whole is not False: break
        inner = next((s for n, s in every if s[4].decode() == n and s[5] not in (b'0', tty) and n in with_all({*front})), None)
        if not inner: return False
        tty = inner[5]; front = {n: s for n, s in every if s[3] == inner[6]}; whole = lines(f'/dev/pts/{(os.major(int(tty)) - 136) * 256 + os.minor(int(tty))}')
    if not whole and not front or whole is False or whole and any(waits(n) in ('wait_woken', 'n_tty_read') for n in front): return False
    if whole is None and len(with_all({*front})) == 1 and all(s[1] == b'S' and s[0] in shells() for s in front.values()): return False  # a shell in which nothing runs waits for the next line
    done = 1 + sum(work(n) + io(n) / 1e6 for n in with_all({*first})); return done if whole else -done
def shells():  # what this system calls a shell
    try:
        with open('/etc/shells') as f: return {l.strip().rsplit('/', 1)[-1] for l in f if l.startswith('/')} | {'sh'}
    except OSError: return {'sh', 'bash'}
def work(p, main=False):  # seconds of work so far, exact to the microsecond where the kernel tells. MAIN: only the thread that has the windows
    try:
        if main: return int(open(f'/proc/{p}/schedstat').read().split()[0]) / 1e9
        return sum(int(open(f'/proc/{p}/task/{t}/schedstat').read().split()[0]) for t in os.listdir(f'/proc/{p}/task')) / 1e9
    except (OSError, ValueError, IndexError): s = stat(p); return (int(s[12]) + int(s[13])) / TICK if s else 0
def io(p):
    try: return sum(int(l.split()[1]) for l in open(f'/proc/{p}/io') if l.startswith(('rchar', 'wchar')))
    except (OSError, ValueError): return 0
def talks(p):  # has it a connection to somebody?
    try: mine = {os.readlink(f'/proc/{p}/fd/{f}') for f in os.listdir(f'/proc/{p}/fd')}
    except OSError: return False
    for n in ('tcp', 'tcp6'):
        try:
            for l in open(f'/proc/{p}/net/{n}'):
                f = l.split()
                if f[3] in ('01', '02') and f'socket:[{f[9]}]' in mine: return True
        except (OSError, IndexError): pass
    return False
def answering(port):  # the process that listens at this port of this computer, 0 when none does
    its = set()
    for f in ('/proc/net/tcp', '/proc/net/tcp6'):
        try:
            for l in open(f).readlines()[1:]:
                q = l.split()
                if q[3] == '0A' and int(q[1].rsplit(':', 1)[1], 16) == port: its.add(f'socket:[{q[9]}]')
        except OSError: pass
    return next((p for p, to in opened_by() if to in its), 1) if its else 0  # 1: somebody, but not whose files we may see
def opened_by():  # (process, what it has open) of all that belong to this person
    for p in filter(str.isdigit, os.listdir('/proc')):
        try:
            for f in os.scandir(f'/proc/{p}/fd'):
                try: yield int(p), os.readlink(f.path)
                except OSError: pass
        except OSError: pass
def works_in(p):  # the folder that a program was started in, and those of the files it has open: LibreOffice holds a document as long as it shows it
    out = []
    for f in (f'/proc/{p}/cwd', *(f'/proc/{p}/fd/{n}' for n in (os.listdir(f'/proc/{p}/fd') if os.access(f'/proc/{p}/fd', os.R_OK) else ()))):
        try: to = os.readlink(f)
        except OSError: continue
        if to.startswith('/') and not re.match(r'/(proc|dev|sys|run|usr|etc|var|opt|snap|lib\w*|boot)(/|$)|/$', to) and '/.' not in to: out.append(to if f.endswith('cwd') else os.path.dirname(to))
    return list(dict.fromkeys(out))
def held_open(path):  # does somebody still write into this file?
    path = os.path.realpath(path)
    for p in filter(str.isdigit, os.listdir('/proc')):
        try:
            for f in os.scandir(f'/proc/{p}/fd'):
                if os.readlink(f.path) == path and int(re.search(r'flags:\s+(\d+)', open(f'/proc/{p}/fdinfo/{f.name}').read())[1], 8) & 3: return True
        except (OSError, TypeError): pass
    return False
def last_crash(name, secs):  # (when, in which file, which mistake)
    try: r = subprocess.run(['coredumpctl', '--json=short', '-r', '-n', '12', 'list'], capture_output=True, text=True, timeout=4).stdout; import json; rows = json.loads(r or '[]')
    except (OSError, ValueError, subprocess.SubprocessError): rows = []
    try: rows += [{'time': f.stat().st_mtime * 1e6, 'exe': f.name.split('.')[0].replace('_', '/'), 'sig': '?'} for f in os.scandir('/var/crash') if f.name.endswith('.crash')]  # where Ubuntu keeps them
    except OSError: pass
    return next(((x['time'] / 1e6, os.path.basename(x.get('exe') or ''), f'signal {x.get("sig")}') for x in rows if os.path.basename(x.get('exe') or '').lower().startswith(name.lower()) and time.time() - x['time'] / 1e6 < secs), None)

# ---- programs that can be started: the entries of the menu, as files
def entry(f):  # (name, line to start it) of a .desktop file. None: not for people
    try: t = open(f, encoding='utf-8', errors='replace').read()
    except OSError: return None
    m = re.search(r'^\[Desktop Entry\]\s*$(.*?)(?=^\[|\Z)', t, re.M | re.S); d = dict(re.findall(r'^([\w\[\]@.-]+)\s*=\s*(.*?)\s*$', m[1], re.M)) if m else {}; lang = (os.environ.get('LC_ALL') or os.environ.get('LC_MESSAGES') or os.environ.get('LANG') or '').split('.')[0]
    if d.get('Type') != 'Application' or d.get('NoDisplay') == 'true' or d.get('Hidden') == 'true' or not d.get('Exec'): return None
    return d.get(f'Name[{lang}]') or d.get(f'Name[{lang.split("_")[0]}]') or d.get('Name', ''), d['Exec'], d.get('Path') or None, d.get('Terminal') == 'true', d.get('Name', ''), f"{d.get('GenericName', '')};{d.get('Categories', '')}"
def folders(): return [os.path.join(p, 'applications') for p in [os.environ.get('XDG_DATA_HOME') or os.path.expanduser('~/.local/share'), *(os.environ.get('XDG_DATA_DIRS') or '/usr/local/share:/usr/share').split(':'), '/var/lib/snapd/desktop', '/var/lib/flatpak/exports/share', os.path.expanduser('~/.local/share/flatpak/exports/share')] if p]
def apps():  # [(name, its file)]
    out, seen = [], set()
    for d in dict.fromkeys(folders()):
        for r, _, fs in os.walk(d):
            for f in sorted(fs):
                k = os.path.relpath(os.path.join(r, f), d)
                if not f.endswith('.desktop') or k in seen: continue
                seen.add(k); e = entry(os.path.join(r, f))
                if e: out += [(n, os.path.join(r, f)) for n in dict.fromkeys((e[0], e[4])) if n]
    return out
COMMON = {}  # what people call a kind of program -> (the kind of file that it opens, words that its entry says about itself, words in its name)
for names_, *how_ in (('calculator', '', ';Calculator;', 'alculat|kcalc'), ('files|file manager|file explorer|explorer|finder', 'inode/directory', ';FileManager;', ''), ('browser|web browser|internet', 'x-scheme-handler/https', ';WebBrowser;', ''),
                      ('text editor|editor|notepad|textedit', 'text/plain', ';TextEditor;', ''), ('terminal|console|command prompt', '', ';TerminalEmulator;', ''), ('paint|paint program|drawing program', '', ';RasterGraphics;', r'^pinta$||paint|^drawing$'),
                      ('settings|system settings|control panel|preferences', '', '', r'^settings( manager)?$|^system settings$|^control cent'), ('task manager|activity monitor|system monitor', '', ';Monitor;', r'^(task manager|system monitor)$'), ('image viewer|picture viewer|photos|preview', 'image/png', '', 'image viewer'),
                      ('pdf viewer|pdf reader', 'application/pdf', '', 'document viewer|pdf'), ('mail|email', 'x-scheme-handler/mailto', ';Email;', ''), ('video player|media player', 'video/mp4', ';Player;', ''), ('music player', 'audio/mpeg', ';Player;', ''), ('word processor', 'application/vnd.oasis.opendocument.text', ';WordProcessor;', ''),
                      ('spreadsheet', 'application/vnd.oasis.opendocument.spreadsheet', ';Spreadsheet;', ''), ('presentation program', 'application/vnd.oasis.opendocument.presentation', ';Presentation;', ''), ('screenshot|snipping tool', '', '', 'screenshot'), ('app store|software', '', ';PackageManager;', '^software$')):
    for n_ in names_.split('|'): COMMON[n_] = how_
def browses(f): e = entry(f); return bool(e) and ';WebBrowser;' in f';{e[5]};'  # is this entry of the menu a browser?
def meant(q):  # the program of that kind that is used here: (its name, its file). None: nobody calls a kind of program like that, or there is none
    if q not in COMMON: return None
    kind, says, named = COMMON[q]; every = apps(); last = lambda f: os.path.basename(f)
    if kind:
        try: d = subprocess.run(['xdg-mime', 'query', 'default', kind], capture_output=True, text=True, timeout=3).stdout.strip()
        except (OSError, subprocess.SubprocessError): d = ''
        if d and (x := next((x for x in every if last(x[1]) == d), None)): return x
    desk = os.environ.get('XDG_CURRENT_DESKTOP', '').lower(); every.sort(key=lambda x: not (desk and desk.split(':')[-1] in last(x[1]).lower()))  # what belongs to this desktop first
    return next((x for w in named.split('||') if w for x in every if re.search(w, x[0], re.I)), None) or says and next((x for x in every if says in f';{entry(x[1])[5]};'), None) or None
def aimed(i):  # (the file behind an entry of the menu, the words that go with it)
    import shlex, shutil; e = entry(i)
    if not e: return '', []
    a = [x for x in shlex.split(e[1]) if not re.fullmatch(r'%[a-zA-Z]', x)]
    while a and (a[0] == 'env' or re.match(r'\w+=', a[0])): a.pop(0)
    return (shutil_which(a[0]) or a[0], a[1:]) if a else ('', [])
def behind(i):  # Xfce's "File Manager", "Web Browser", "Mail Reader" and "Terminal Emulator" only hand over to the program that the person prefers, and that one may run already: the names of all that may come up
    f, a = aimed(i); kind = a[1].replace('MailReader', 'Email') if os.path.basename(f) == 'exo-open' and a[:1] == ['--launch'] and a[1:] else ''
    return {os.path.basename(aimed(g)[0]).lower() for _, g in apps() if f';{kind};' in f';{entry(g)[5]};'} if kind else set()
def opener(f):  # which program the desktop opens this file with. An entry that is in no menu counts as well: many viewers have one of that kind
    import shlex
    def says(*a):
        try: return subprocess.run(a, capture_output=True, text=True, timeout=3, env={**os.environ, 'LC_ALL': 'C'}).stdout
        except (OSError, subprocess.SubprocessError): return ''
    if shutil_which('gio'): kind = (re.findall(r'content-type: (\S+)', says('gio', 'info', '-a', 'standard::content-type', os.path.abspath(f))) or [''])[0]; e = re.findall(r'^Default application.*?([^\s/]+\.desktop)$', says('gio', 'mime', kind), re.M) if kind else []
    else: kind = says('xdg-mime', 'query', 'filetype', f).strip(); e = says('xdg-mime', 'query', 'default', kind).split() if kind else []
    p = next((p for d in folders() for p in [os.path.join(d, e[0])] if os.path.isfile(p)), None) if e else None
    try: a = shlex.split((re.findall(r'^Exec\s*=\s*(.*)$', open(p, encoding='utf-8', errors='replace').read(), re.M) or [''])[0]) if p else []
    except (OSError, ValueError): a = []
    while a and (a[0] == 'env' or re.match(r'\w+=', a[0])): a.pop(0)
    return shutil_which(a[0]) or a[0] if a else ''
SEEING = {'QT_LINUX_ACCESSIBILITY_ALWAYS_ON': '1', 'QT_ACCESSIBILITY': '1', 'GNOME_ACCESSIBILITY': '1', 'ACCESSIBILITY_ENABLED': '1'}  # so that a program tells about its controls from the first moment on
CHROMIUM = ('chrome', 'chromium', 'chromium-browser', 'google-chrome', 'google-chrome-stable', 'brave-browser', 'microsoft-edge', 'code', 'code-insiders', 'codium', 'slack', 'discord', 'electron', 'obsidian', 'signal-desktop', 'teams', 'spotify', 'vivaldi')
BRIDGED = lambda: all(any(os.path.exists(f'{d}/gtk-2.0/modules/{n}.so') for d in (f'/usr/lib/{os.uname().machine}-linux-gnu', '/usr/lib64', '/usr/lib')) for n in ('libgail', 'libatk-bridge'))  # GTK 2 tells of its controls only through these two, and on Debian and Ubuntu each comes in a package of its own
def silent(p):  # why a program tells nothing of its controls, and what helps
    try: its = open(f'/proc/{p}/maps').read()
    except OSError: return ''
    late = 'It tells nothing of its controls, because it was not started by pc: close it, when nothing in it is unsaved, and open it with pc open. Then everything in it has a name'
    if 'libgtk-x11-2.0' not in its:  # Chrome and Qt 5 make up their mind when they start: one that ran before anybody listened stays silent
        if not re.search(r'libQt[56]Gui|libatk-bridge-2', its) or b'QT_LINUX_ACCESSIBILITY_ALWAYS_ON=' in open(f'/proc/{p}/environ', 'rb').read(): return ''
        with line_open() as b: tells = programs(b)
        return '' if tells.keys() & {*family(p)} else late
    if 'libgail.so' in its and 'modules/libatk-bridge.so' in its: return ''
    if BRIDGED(): return late
    how = next((f'sudo {t} install {n}' for t, n in (('apt-get', 'libatk-adaptor libgail-common'), ('dnf', 'at-spi2-atk'), ('zypper', 'at-spi2-atk-gtk2')) if shutil_which(t)), 'the packages with gtk-2.0/modules/libatk-bridge.so and libgail.so')
    return f'It is made with GTK 2 and tells nothing of its controls, because a part of the system is missing on this computer. So all of it is read from the picture, which is slow and unsure. This helps: {how}. Then close it and open it again'
def run(a, folder=None):  # its number
    a = [*a]; os.path.basename(a[0]) in CHROMIUM and '--force-renderer-accessibility' not in a and a.insert(1, '--force-renderer-accessibility')
    d = os.environ.get('XDG_RUNTIME_DIR') or ''; f = os.path.join(d if os.access(d, os.W_OK) else tempfile.gettempdir(), f'pc-said-{time.time_ns()}')
    ear = subprocess.Popen(['sh', '-c', 'umask 77; head -c 20000 >"$0"; cat >/dev/null; sleep 60; rm -f "$0"', f], stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)  # the first of what it says is kept, to tell why it has ended. Not through a line to pc itself: that would break when pc goes to sleep, and take the program along
    try: p = subprocess.Popen(a, stdin=subprocess.DEVNULL, stdout=ear.stdin, stderr=ear.stdin, start_new_session=True, close_fds=True, cwd=folder, env={**os.environ, **SEEING, 'PATH': paths(), **({'GTK_MODULES': ':'.join(dict.fromkeys([*filter(None, os.environ.get('GTK_MODULES', '').split(':')), 'gail', 'atk-bridge']))} if BRIDGED() else {})})
    finally: ear.stdin.close()
    SAID[p.pid] = f, p; return p.pid
SAID = {}  # a program that was started here -> (the file with its words, itself)
def last_words(p):  # without the complaints that many make all the time
    f, _ = SAID.pop(p, ('', None))
    try: l = [x for x in (re.sub(r'\x1b\[[\d;]*[a-zA-Z]', '', x).strip() for x in open(f, errors='replace')) if x]; os.unlink(f)
    except OSError: return ''
    return ' | '.join(([x for x in l if not re.search(r'-(WARNING|CRITICAL|Message|INFO|DEBUG)\b|deprecat', x)] or l)[-4:])[-500:]
def held_up(p):  # why a program that was started here shows nothing. 'password': it wants the rights of an administrator, and the desktop asks the person for the password. (how it ended, its last words) when nothing of it runs any more. None: nothing is wrong yet
    its = [s for n in os.listdir('/proc') if n.isdigit() and (s := stat(n)) and s[4] == str(p).encode() and s[1] not in (b'Z', b'X')]; q = SAID.get(p, ('', None))[1]
    if any(s[0] in ('pkexec', 'gksu', 'gksudo', 'kdesu', 'kdesudo', 'lxqt-sudo') for s in its): return 'password'
    return None if its or not q or not q.poll() and (q.returncode is None or q.args[1:2] == ['open']) else (q.returncode, last_words(p))  # what only hands a file over has done its work when it ends
def free_rights(): return os.getuid() == 0 or bool(shutil_which('sudo')) and subprocess.run(['sudo', '-n', 'true'], stdin=subprocess.DEVNULL, capture_output=True).returncode == 0  # may this person do what an administrator does without being asked for the password?
def as_root(a):  # the same, with the rights of an administrator. What it needs to show itself here and to tell of its controls goes along
    if os.getuid() == 0: return a
    env = {**{k: os.environ[k] for k in ('DISPLAY', 'XAUTHORITY', 'XDG_CURRENT_DESKTOP', 'XDG_DATA_DIRS', 'LANG', 'LANGUAGE', 'LC_ALL') if k in os.environ}, **SEEING, 'AT_SPI_BUS_ADDRESS': listening()}
    return [*(['sudo', '-n'] if free_rights() else ['pkexec']), 'env', *(f'{k}={v}' for k, v in env.items()), *a]
def admin(on):  # from now on nobody is asked for a password when this person does what an administrator may do, in sudo and in the windows of the desktop. The system itself asks for it once more to allow that. What it said when it did not work
    import pwd; me = pwd.getpwuid(os.getuid()).pw_name; n = 'pc-' + re.sub(r'\W', '_', me); su, js, old = f'/etc/sudoers.d/{n}', f'/etc/polkit-1/rules.d/49-{n}.rules', f'/etc/polkit-1/localauthority/50-local.d/{n}.pkla'
    if not re.fullmatch(r'[A-Za-z_][\w.-]*', me): return f'the name {me!r} cannot be written into the rules'
    do = f'''set -e; t=$(mktemp); trap 'rm -f "$t"' EXIT; echo '{me} ALL=(ALL:ALL) NOPASSWD: ALL' >"$t"; visudo -cqf "$t"; install -m 440 -o root -g root "$t" {su}
if [ -d /etc/polkit-1/rules.d ]; then echo 'polkit.addRule(function(action, subject) {{ if (subject.user == "{me}") return polkit.Result.YES; }});' >{js}; chmod 644 {js}; fi
if [ -d /etc/polkit-1/localauthority ]; then mkdir -p {os.path.dirname(old)}; printf '[pc]\\nIdentity=unix-user:{me}\\nAction=*\\nResultAny=yes\\nResultInactive=yes\\nResultActive=yes\\n' >{old}; chmod 644 {old}; fi''' if on else f'rm -f {su} {js} {old}'
    r = subprocess.run([*(['sudo', '-n'] if free_rights() else ['pkexec']), 'sh', '-c', do], stdin=subprocess.DEVNULL, capture_output=True, text=True); return '' if not r.returncode else (r.stderr or r.stdout).strip()[-300:] or f'it ended with {r.returncode}'
def start(what, args=(), root=False):  # a program, an entry of the menu, a file, a folder or an address. ROOT: with the rights of an administrator
    listening(); args = [*args]; run_ = run if not root else lambda a, folder=None: run(as_root(a), folder)
    if what.endswith('.desktop') and (e := entry(what)):
        f, own = aimed(what)
        if e[3]: return run([next((t for t in ('x-terminal-emulator', 'xfce4-terminal', 'gnome-terminal', 'konsole', 'xterm') if shutil_which(t)), 'xterm'), '-e', f, *own, *args])
        return run_([f, *own, *args], e[2])
    if os.path.isfile(what) and os.access(what, os.X_OK) and not re.search(r'\.\w{2,5}$', os.path.basename(what)) or shutil_which(what) and '/' not in what: return run_([what, *args])
    gio = os.path.isfile(what) and 'kde' not in os.environ.get('XDG_CURRENT_DESKTOP', '').lower() and shutil_which('gio')
    if gio: return run([gio, 'open', os.path.abspath(what)])  # on Xfce xdg-open leaves before the program it calls has come up, and then the bus drops its message: 10 of 40 texts for gedit were never shown, and none of 70 with gio
    run(['xdg-open', what]); return 0  # another program takes it over: which one, its window will tell
def paths(): return os.pathsep.join(dict.fromkeys([*(os.environ.get('PATH') or '/usr/bin:/bin').split(os.pathsep), '/usr/local/bin', '/usr/games', '/usr/local/games', '/usr/sbin', '/sbin', '/snap/bin', '/var/lib/flatpak/exports/bin', os.path.expanduser('~/.local/bin')]))  # where programs lie: a service, or a shell over the net, is not told of all of it
def shutil_which(n): return shutil.which(n, path=paths())
def volume(to=None, mute=None):
    def do(*a):
        try: return subprocess.run(a, capture_output=True, text=True, timeout=3)
        except (OSError, subprocess.SubprocessError): return None
    if to is not None: do('pactl', 'set-sink-volume', '@DEFAULT_SINK@', f'{max(0, min(100, int(to)))}%')
    if mute is not None: do('pactl', 'set-sink-mute', '@DEFAULT_SINK@', str(int(bool(mute))))
    a, b = do('pactl', 'get-sink-volume', '@DEFAULT_SINK@'), do('pactl', 'get-sink-mute', '@DEFAULT_SINK@'); m = a and re.search(r'(\d+)%', a.stdout); return (int(m[1]), 'yes' in b.stdout) if m else None
def locked():
    try: return any(session().ask([(n, p, n, 'GetActive', '', ())], .3)[0] == [True] for n, p in (('org.freedesktop.ScreenSaver', '/org/freedesktop/ScreenSaver'), ('org.xfce.ScreenSaver', '/org/xfce/ScreenSaver'), ('org.gnome.ScreenSaver', '/org/gnome/ScreenSaver')) if n in names_on())
    except (OSError, EOFError, TimeoutError): return False
def wake():  # a dark screen comes on. One that wants a password goes on wanting it
    X.XResetScreenSaver(PTR(D)); xe = lib('libXext.so.6'); a, b = INT(), INT()
    if xe and xe.DPMSQueryExtension(PTR(D), byref(a), byref(b)): xe.DPMSForceLevel(PTR(D), C.c_ushort(0))
    for n, p in (('org.freedesktop.ScreenSaver', '/org/freedesktop/ScreenSaver'), ('org.xfce.ScreenSaver', '/org/xfce/ScreenSaver'), ('org.gnome.ScreenSaver', '/org/gnome/ScreenSaver')):
        try: n in names_on() and session().ask([(n, p, n, 'SimulateUserActivity', '', ())], .5)
        except (OSError, EOFError, TimeoutError): pass
    for d in (3, -3): send([('by', d, 0)]); time.sleep(.05)
def missing():  # what pc check says about the parts of this system that it stands on
    out = []; say = lambda what, ok, else_: out.append(f'{what}: ok' if ok else f'{what}: NOT working, {else_}')
    try: say('controls of programs', bool(ask([(*REG, ACC, 'GetChildren', '', ())])[0]), 'no program tells any: is the package at-spi2-core there?')
    except (OSError, EOFError, TimeoutError) as e: say('controls of programs', False, f'{e}. The package at-spi2-core is needed')
    v = [INT() for _ in range(4)]; say('mouse and keys', T.XTestQueryExtension(PTR(D), *map(byref, v)), 'this screen has no XTEST'); old = lib('libgtk-x11-2.0.so.0'); old and say('programs made with GTK 2', BRIDGED(), 'they are only read from the picture: the packages libatk-adaptor and libgail-common are needed'); say('pictures of covered windows', XC, 'the package libxcomposite1 is needed'); return out
FINER = 1; READING = 1.5; READER = []; ONE_READER = threading.Lock(); SHORT = 128  # what is smaller on its short side is enlarged to this before it is read. The reader's own 736 makes a line around the pointer (260 x 60) larger than two screens: .85 s instead of .09, and it reads less of it
EAST = '\u3040-\u30ff\u3400-\u9fff\uac00-\ud7a3\uff00-\uffef\u3000-\u303f'
def read(g):  # the lines of text in a gray picture, each as [(word, x, y, width, height)]
    import numpy as np
    if min(g.size) < 4 or (e := g.getextrema())[1] - e[0] < 12: return []  # nothing at all is written there
    with ONE_READER:
        if not READER:
            import logging; from rapidocr import RapidOCR; logging.getLogger('RapidOCR').setLevel(logging.ERROR)
            READER.append(RapidOCR(params={'Global.log_level': 'error', 'Global.use_cls': False, 'Det.limit_side_len': SHORT, 'EngineConfig.onnxruntime.intra_op_num_threads': min(8, os.cpu_count() or 4)}))
        a = np.asarray(g); r = READER[0](np.stack([a] * 3, 2), use_det=True, use_cls=False, use_rec=True, return_word_box=True)  # it keeps what it was told last: every call has to say all of it
    out = []
    for text, bits in zip(r.txts or (), r.word_results or ()):  # with Chinese in a line it tells every letter by itself: they are put together as the text of the line has them
        row, rest = [], [(w, min(p[0] for p in b), min(p[1] for p in b), max(p[0] for p in b), max(p[1] for p in b)) for w, _, b in bits]
        for w in re.findall(rf'[{EAST}]|[^\s{EAST}]+', text):
            got = []
            while rest and len(''.join(x[0] for x in got)) < len(w): got.append(rest.pop(0))
            if got: l, t, e, u = min(x[1] for x in got), min(x[2] for x in got), max(x[3] for x in got), max(x[4] for x in got); row.append((w, l, t, e - l, u - t))
        if row: out.append(row)
    return out
def one_line(g):  # the one line that stands in a gray picture. Nobody looks for where it stands, which takes three times as long as reading it. '' when there is none, or it is not sure
    import numpy as np
    if min(g.size) < 4 or (e := g.getextrema())[1] - e[0] < 12: return ''
    READER or read(g); a = np.asarray(g)  # it is made by the first who reads
    with ONE_READER: r = READER[0](np.stack([a] * 3, 2), use_det=False, use_cls=False, use_rec=True, return_word_box=False)
    return next((t.strip() for t, p in zip(r.txts or (), r.scores or ()) if p > .7), '')
def names_on(): return (session().ask([(BUS, '/org/freedesktop/DBus', BUS, 'ListNames', '', ())], .5)[0] or [[]])[0]

# ---- D-Bus: only what is needed to ask many questions at once and to read the answers. A program answers thousands of them in a tenth of a second when none waits for the one before
BUS = 'org.freedesktop.DBus'; SIZES = {'y': 1, 'b': 4, 'n': 2, 'q': 2, 'i': 4, 'u': 4, 'x': 8, 't': 8, 'd': 8, 's': 4, 'o': 4, 'a': 4, 'h': 4, '(': 8, '{': 8, 'g': 1, 'v': 1}; CODE = {'n': '<h', 'q': '<H', 'i': '<i', 'u': '<I', 'x': '<q', 't': '<Q', 'd': '<d', 'b': '<I', 'h': '<I'}
@functools.lru_cache(None)
def split(sig_):  # a signature as its single types
    out, i = [], 0
    while i < len(sig_):
        j = i
        while sig_[j] == 'a': j += 1
        if sig_[j] in '({':
            deep = 0
            while True:
                deep += (sig_[j] in '({') - (sig_[j] in ')}'); j += 1
                if not deep: break
        else: j += 1
        out.append(sig_[i:j]); i = j
    return tuple(out)
def pack(kinds_, values, at=0):
    b = bytearray(at)
    def go(k, v):
        b.extend(bytes(-len(b) % SIZES[k[0]]))
        if k in 'so': d = v.encode('utf-8', 'surrogatepass'); b.extend(struct.pack('<I', len(d)) + d + b'\0')
        elif k == 'g': d = v.encode(); b.extend(bytes((len(d),)) + d + b'\0')
        elif k == 'v': go('g', v[0]); go(v[0], v[1])
        elif k == 'y': b.append(v)
        elif k[0] == 'a':
            i = len(b); b.extend(bytes(4)); b.extend(bytes(-len(b) % SIZES[k[1]])); s = len(b)
            for x in v.items() if isinstance(v, dict) else v: go(k[1:], x)
            b[i:i + 4] = struct.pack('<I', len(b) - s)
        elif k[0] in '({': [go(a, x) for a, x in zip(split(k[1:-1]), v)]
        else: b.extend(struct.pack(CODE[k], v))
    for k, v in zip(split(kinds_), values): go(k, v)
    return bytes(b[at:])
def unpack(kinds_, b, at=0):
    def go(k, i):
        c = k[0]
        if c in 'so': i = i + 3 & ~3; n = int.from_bytes(b[i:i + 4], 'little'); return b[i + 4:i + 4 + n].decode('utf-8', 'replace'), i + 5 + n
        if c in 'uib': i = i + 3 & ~3; v = struct.unpack_from(CODE[c], b, i)[0]; return bool(v) if c == 'b' else v, i + 4
        if c == 'a':
            i = i + 3 & ~3; n = int.from_bytes(b[i:i + 4], 'little'); i += 4; z = SIZES[k[1]]; i = -(-i // z) * z; end = i + n; out = []; q = k[1:]
            if q == 'u': return list(struct.unpack_from(f'<{n // 4}I', b, i)), end
            if q[0] == '{':
                kk, vk = split(q[1:-1]); d = {}
                while i < end: i = i + 7 & ~7; x, i = go(kk, i); d[x], i = go(vk, i)
                return d, end
            while i < end: x, i = go(q, i); out.append(x)
            return out, end
        if c == '(':
            i = i + 7 & ~7; out = []
            for q in split(k[1:-1]): x, i = go(q, i); out.append(x)
            return tuple(out), i
        if c == 'v': n = b[i]; q = b[i + 1:i + 1 + n].decode(); return go(q, i + 2 + n)
        if c == 'g': n = b[i]; return b[i + 1:i + 1 + n].decode(), i + 2 + n
        if c == 'y': return b[i], i + 1
        z = SIZES[c]; i = -(-i // z) * z; return struct.unpack_from(CODE[c], b, i)[0], i + z
    out = []
    for k in split(kinds_): v, at = go(k, at); out.append(v)
    return out
@functools.lru_cache(4000)
def tail(dest, iface, member, sig_, body):  # everything of a message but the object it is for: the same for thousands of them
    f = bytearray()
    for n, k, v in ((2, 's', iface), (3, 's', member), (6, 's', dest)): d = v.encode(); f += bytes(-len(f) % 8) + bytes((n, 1, ord(k), 0)) + struct.pack('<I', len(d)) + d + b'\0'
    if sig_: f += bytes(-len(f) % 8) + bytes((8, 1, 103, 0, len(sig_))) + sig_.encode() + b'\0'
    return len(f), bytes(f) + bytes(-len(f) % 8) + body, len(body)
@functools.lru_cache(2000)
def packed(sig_, args): return pack(sig_, args)
class Bus:  # one line to a bus. Whoever has it uses it alone. FDS: open files may go along
    def __init__(s, address, fds=False):
        s.k = None; no = None
        for a in address.split(';'):
            q = dict(x.split('=', 1) for x in a.partition(':')[2].split(',') if '=' in x)
            if not a.startswith('unix:') or not (q.get('path') or q.get('abstract')): continue
            import urllib.parse as u; s.k = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM); s.k.settimeout(2)
            try: s.k.connect(u.unquote(q['path']) if 'path' in q else '\0' + u.unquote(q['abstract'])); break
            except OSError as e: no = e; s.k = None
        if not s.k: raise OSError(f'no way to that bus: {no}')
        s.k.sendall(b'\0AUTH EXTERNAL ' + str(os.getuid()).encode().hex().encode() + b'\r\n'); r = s.k.recv(500)
        if not r.startswith(b'OK'): raise OSError('the bus does not take us')
        if fds: s.k.sendall(b'NEGOTIATE_UNIX_FD\r\n'); s.k.recv(500)
        s.k.sendall(b'BEGIN\r\n'); s.n = 0; s.b = b''; s.name = s.ask([(BUS, '/org/freedesktop/DBus', BUS, 'Hello', '', ())], 2)[0][0]
    def message(s, dest, path, iface, member, sig_, args):
        s.n += 1; n, rest, z = tail(dest, iface, member, sig_, packed(sig_, args) if sig_ else b''); p = path.encode(); l = len(p) + 9; l += -l % 8
        return struct.pack('<4BIII', 108, 1, 0, 1, z, s.n, l + n) + b'\1\1o\0' + struct.pack('<I', len(p)) + p + bytes(l - 8 - len(p)) + rest
    def next(s, end):  # (kind, serial it answers, path, member, sender, signature, body) of the next message
        while True:
            if len(s.b) >= 16:
                kind, body, fields = s.b[1], *struct.unpack_from('<I4xI', s.b, 4); head = 16 + fields + (-fields % 8)
                if len(s.b) >= head + body: break
            left = end - time.monotonic()
            if left <= 0: raise TimeoutError
            s.k.settimeout(left)
            try: d = s.k.recv(1 << 18)
            except socket.timeout: raise TimeoutError from None
            if not d: raise EOFError
            s.b += d
        b = s.b; i, z = 16, 16 + fields; f = {}
        while i < z:
            i = i + 7 & ~7
            if i >= z: break
            c, k = b[i], b[i + 2]; i += 4
            if k == 117: f[c] = int.from_bytes(b[i:i + 4], 'little'); i += 4
            elif k == 103: n = b[i]; f[c] = b[i + 1:i + 1 + n].decode(); i += n + 2
            else: n = int.from_bytes(b[i:i + 4], 'little'); f[c] = b[i + 4:i + 4 + n].decode('utf-8', 'replace'); i += n + 5
        s.b = b[head + body:]; s.this = int.from_bytes(b[8:12], 'little'); return kind, f.get(5, 0), f.get(1), f.get(3), f.get(7), f.get(8, ''), b[head:head + body]
    def ask(s, calls, secs=2.0):
        """The answers to all these questions, in their order: a list of values, or None where one was refused. (to whom, which object, interface, word, signature, values)"""
        end = time.monotonic() + secs; out = [None] * len(calls)
        for a in range(0, len(calls), 300):  # not more at once than fits into the line in both directions
            some = calls[a:a + 300]; first = s.n + 1; s.k.settimeout(max(.01, end - time.monotonic()))
            try: s.k.sendall(b''.join(s.message(*c) for c in some))
            except socket.timeout: raise TimeoutError from None
            open_ = len(some)
            while open_:
                kind, to, _, _, _, k, body = s.next(end); i = to - first
                if kind not in (2, 3) or not 0 <= i < len(some): continue
                open_ -= 1
                if kind == 2: out[a + i] = unpack(k, body) if k else []
        return out
LINES, POOL, WHERE = threading.Lock(), [], [None]
def session(): return line_to(os.environ.get('DBUS_SESSION_BUS_ADDRESS') or f'unix:path=/run/user/{os.getuid()}/bus')
SESSIONS = threading.local()
def line_to(a):
    if getattr(SESSIONS, 'a', None) != a: SESSIONS.b = Bus(a); SESSIONS.a = a
    return SESSIONS.b
def listening():  # programs only build up what they tell about their controls when somebody wants it. Said once
    if WHERE[0]: return WHERE[0]
    b = session(); WHERE[0] = b.ask([('org.a11y.Bus', '/org/a11y/bus', 'org.a11y.Bus', 'GetAddress', '', ())], 5)[0][0]
    b.ask([('org.a11y.Bus', '/org/a11y/bus', 'org.freedesktop.DBus.Properties', 'Set', 'ssv', ('org.a11y.Status', 'IsEnabled', ('b', True)))], 2)  # never ScreenReaderEnabled beside it: on GNOME that starts the screen reader, which reads aloud from then on, also after the next sign-in
    if words_of(prop(ROOT, 'AT_SPI_BUS')) != WHERE[0]: X.XChangeProperty(PTR(D), ROOT, atom('AT_SPI_BUS'), 31, 8, 0, WHERE[0].encode(), len(WHERE[0])); X.XFlush(PTR(D))  # a program with the rights of an administrator does not belong to this person's session: here it reads where to tell about its controls. Many desktops leave that out
    return WHERE[0]
class line_open:  # one of the lines to the programs, for as long as it is needed
    def __enter__(s):
        with LINES: s.b = POOL.pop() if POOL else None
        s.b = s.b or Bus(listening()); return s.b
    def __exit__(s, kind, *_):
        if kind in (EOFError, OSError, BrokenPipeError, ConnectionResetError): return
        with LINES: len(POOL) < 6 and POOL.append(s.b)

# ---- controls. An element: (which program, which object)
A = 'org.a11y.atspi.'; ACC, ACT, COMP, TEXT, EDIT_, VAL, SEL, TAB = (A + x for x in ('Accessible', 'Action', 'Component', 'Text', 'EditableText', 'Value', 'Selection', 'Table')); PROPS = 'org.freedesktop.DBus.Properties'
NONE = '/org/a11y/atspi/null'; REG = ('org.a11y.atspi.Registry', '/org/a11y/atspi/accessible/root')
ROLE = {n: r for r, ns in {'unknown': (0, 67, 70, 107, 106), 'statictext': (1, 29, 81, 83, 116, 73, 105, 119, 120, 121, 122, 123, 127, 128, 108, 109), 'dialog': (2, 9, 16, 19, 22), 'image': (3, 26, 27, 80, 100, 13), 'canvas': (6,), 'group': (4, 5, 14, 15, 17, 18, 20, 21, 24, 28, 30, 36, 39, 46, 49, 53, 68, 71, 72, 74, 78, 84, 85, 86, 87, 99, 102, 103, 104, 110, 111, 112, 113, 114, 115, 117, 118, 124, 125, 126, 25, 97), 'checkbox': (7,), 'menuitem': (8, 35, 45, 59), 'column': (10,),
        'combobox': (11,), 'textfield': (12, 40, 76, 77, 79), 'window': (23, 69), 'list': (31,), 'option': (32,), 'menu': (33, 41), 'tab': (37,), 'tablist': (38,), 'progressbar': (42,), 'button': (43,), 'radiobutton': (44,), 'cell': (47, 56, 57, 58), 'scrollbar': (48,), 'separator': (50,), 'slider': (51,), 'incrementor': (52,), 'status': (54, 101), 'table': (55, 66), 'text': (60, 61), 'switch': (62, 130), 'toolbar': (63,), 'tooltip': (64,), 'outline': (65,),
        'application': (75,), 'document': (82, 92, 93, 94, 95, 96), 'link': (88,), 'row': (90,), 'treeitem': (91,), 'listbox': (98,), 'menubutton': (129,), 'menubar': (34,)}.items() for n in ns}
ACTIVE, ARMED, BUSY, CHECKED, COLLAPSED, DEFUNCT, EDITABLE, ENABLED, EXPANDABLE, EXPANDED, FOCUSABLE, FOCUSED = range(1, 13); MODAL, MULTILINE, MANY, PRESSED, SELECTABLE, SELECTED, SENSITIVE, SHOWING, VISIBLE, MANAGES, MIXED, REQUIRED, DEFAULT, CHECKABLE, POPS, READONLY = 16, 17, 18, 20, 22, 23, 24, 25, 30, 31, 32, 33, 39, 41, 42, 43
def bits(v): return (v[0] | v[1] << 32) if v and len(v) > 1 else v[0] if v else 0
def gtk4(e): return '/a11y/' in e[1] and not e[1].startswith('/org/a11y/')
def of_qt(e): return (n := e[1].rpartition('/')[2]).isdigit() and int(n) >= 1 << 31  # its numbers begin there
def state_of(e, v): s = bits(v); return s | 1 << SHOWING if s >> VISIBLE & 1 and gtk4(e) else s  # many a GTK 4 says only that a thing is there, and never that it is to be seen
def get(e, iface, name): return (*e, PROPS, 'Get', 'ss', (iface, name))
def ask(calls, secs=2.0):
    with line_open() as b: return b.ask(calls, secs)
PROGRAMS = {}  # name on the bus -> its process
def programs(b, secs=1.0):  # {process: [(name on the bus, its root)]}
    r = b.ask([(*REG, ACC, 'GetChildren', '', ())], secs)[0]; all_ = [tuple(x) for x in (r[0] if r else [])]; new = [x for x in all_ if x[0] not in PROGRAMS]
    for x, p in zip(new, b.ask([(BUS, '/org/freedesktop/DBus', BUS, 'GetConnectionUnixProcessID', 's', (x[0],)) for x in new], secs)): PROGRAMS[x[0]] = p[0] if p else 0
    out = {}; [out.setdefault(PROGRAMS[x[0]], []).append(x) for x in all_]; return out
TOPS = {}; KNOWN.append(TOPS)  # a window of X -> the control that is the same window; and by how much its places are off
def near(a, b, most=8): return all(abs(x - y) <= most for x, y in zip(a, b))
KITS = {}; KNOWN.append(KITS)
def kit(h):  # what the program draws its controls with: GAIL (GTK 2), gtk (GTK 3), Qt, Gecko, Chromium ..
    if k := KITS.get(h): return k
    try: t = tops(h, 1); r = ask([(t[0][0], '/org/a11y/atspi/accessible/root', PROPS, 'Get', 'ss', ('org.a11y.atspi.Application', 'ToolkitName'))], 1)[0] if t else None
    except TimeoutError: return ''  # it is busy, and will be asked another time
    k = KITS[h] = str(r[0] if r else ''); return k
HINTS = {}; KNOWN.append(HINTS)  # small windows of the menu kind: {window: (is it only an explanation, since when it is known)}
def mute(h):  # GTK 4 shows its little explanations in a window of the same kind as a menu. But a menu has an element of its own
    s = win(h); k = HINTS.get(h)
    if not s or s.t > 110: return False  # higher than three lines
    if k and (not k[0] or time.monotonic() - k[1] > .3): return k[0]  # a menu that has only just come up may still have to tell
    big = next((v.h for v in stack() if v.pid == s.pid and v.kind in ('window', 'dialog')), 0)
    try: only = bool(big) and kit(big) == 'GTK' and not tops(h, 1)
    except (OSError, EOFError, TimeoutError): return False  # it is busy
    len(HINTS) > 200 and HINTS.clear(); HINTS[h] = only, k[1] if k else time.monotonic(); return only
def presses(h): return kit(h) in ('GAIL', 'Qt')  # may an entry of a closed menu be pressed from outside? GTK 2 and Qt do it when they come to it. GTK 3 does it while it is still answering, and when that opens a dialog it tells nobody anything until the dialog is closed again
def rouse(e): return (*e, ACC, 'GetChildren', '', ()), (*e, ACC, 'GetAttributes', '', ())  # Chrome, and what is built on it, sleeps: it names what is in a window, but as nothing. The second of these questions wakes it, because only readers ask it
def page_in(e, secs):
    level = [e]
    for _ in range(16):
        r = ask([q for k in level for q in ((*k, ACC, 'GetRole', '', ()), (*k, ACC, 'GetChildren', '', ()))], secs) if level else []
        if any(x and ROLE.get(x[0]) == 'document' for x in r[::2]): return True
        level = [k for x in r[1::2] if x for k in map(tuple, x[0]) if k[1] != NONE]
    return False
NAPS = set()  # processes that slept on: they are waited for once
def awake(s, e, kids, secs):  # KIDS: what it said was in the window E. If it slept, the page comes a few tenths of a second after the rest
    end = time.monotonic() + min(secs, 3)
    if s.pid in NAPS or s.kind != 'window' or not kids or not kids[0] or any(k[1] != NONE for k in kids[0]): return
    while not page_in(e, secs):
        if time.monotonic() > end: NAPS.add(s.pid); return
        time.sleep(.03)
def tops(h, secs=2.0):  # [the control that is this window]. Several for a menu that says nothing about itself
    s = win(h)
    if not s: return []
    if (k := TOPS.get(h)) and k[1] == s.pid:
        r = ask([get(k[0], ACC, 'ChildCount'), (*k[0], ACC, 'GetState', '', ()), *rouse(k[0])], secs)
        if r[0] and r[1] and not bits(r[1][0]) >> DEFUNCT & 1: awake(s, k[0], r[2], secs); offset(h, s, k[0], secs); return [k[0]]
        TOPS.pop(h, None)
    with line_open() as b:
        kids = [k for pid in family(s.pid) for a in programs(b, secs).get(pid, []) for r in b.ask([(*a, ACC, 'GetChildren', '', ())], secs) if r for k in map(tuple, r[0]) if k[1] != NONE]
        if not kids: return []
        r = b.ask([q for k in kids for q in (get(k, ACC, 'Name'), (*k, ACC, 'GetState', '', ()), lies(k), (*k, ACC, 'GetRole', '', ()), *rouse(k))], secs); best = []
    for i, k in enumerate(kids):
        name, st, box, role = (x[0] if x else None for x in r[6 * i:6 * i + 4]); st = bits(st)
        if st >> DEFUNCT & 1: continue
        same = bool(name) and s.kind not in ('menu', 'hint') and (name == s.title or s.title.startswith(name) or name in s.title); b = box or (0, 0, 0, 0); size = b[2] > 0 and abs(b[2] - s.w) < 60 and abs(b[3] - s.t) < 90; fits = size and lies_there(s, k, b)
        best.append((4 * (same and name == s.title) + 2 * same + 7 * fits + size + (st >> SHOWING & 1) + 2 * (st >> ACTIVE & 1) * (front() == h), -i, k, same or size))
    best = [x for x in best if x[3]] or (best if len(best) == 1 and s.kind in ('window', 'dialog') else [])
    if s.kind == 'menu': best = [x for x in best if x[0] > 3]  # it must lie there
    if not (k := max(best)[2] if best else s.kind == 'menu' and (of_qt(kids[0]) and announced(s) or unfolded(s))): return []
    len(TOPS) > 200 and TOPS.clear(); TOPS[h] = [k, s.pid, 0, 0]; k in kids and awake(s, k, r[6 * kids.index(k) + 4], secs); offset(h, s, k, secs)
    if s.kind != 'menu' and ('state-changed:showing',) not in TOLD and kit(h) == 'Qt': told_by('state-changed:showing')
    return [k]
def bubble(h):  # does one of Chromium's own small windows hang in this one ("Can't update", "Restore pages?")? It has the keys, and the first one goes there even when a click has closed it meanwhile: the beginning of a text was lost, and the field that had just been clicked lost the cursor again
    try:
        if kit(h) != 'Chromium': return False
        k = [tuple(x) for r in ask([(*e, ACC, 'GetChildren', '', ()) for e in tops(h, .3)], .3) if r for x in r[0] if x[1] != NONE]
        return any(r and r[0] in (2, 16) for r in ask([(*x, ACC, 'GetRole', '', ()) for x in k[:12]], .3))  # an alert, a dialog
    except (OSError, EOFError, TimeoutError): return False
def announced(s):  # Qt leaves a menu that came with the right button out of what it tells of a window. It only says that it shows it
    end = time.monotonic() + (.12 if time.time() - bell().open.get(s.h, 0) < .3 else 0)
    while True:
        its = [e for e in reversed(list(SHOWN)) if PROGRAMS.get(e[0]) == s.pid]; r = ask([q for e in its for q in ((*e, ACC, 'GetRole', '', ()), lies(e))], .5) if its else []
        if (k := next((e for e, role, b in zip(its, r[::2], r[1::2]) if role and role[0] == 41 and b and as_large(s, b[0])), None)) or ('state-changed:showing',) not in TOLD or time.monotonic() > end: return k
        time.sleep(.01)
def lies_there(s, k, b): return abs(b[0] - s.x) < 60 and abs(b[1] - s.y) < 90
def as_large(s, b): return abs(b[2] - s.w) < 2 and abs(b[3] - s.t) < 2
def below(es, secs=1.0): return [[tuple(k) for k in (r or [[]])[0] if k[1] != NONE] for r in ask([(*e, ACC, 'GetChildren', '', ()) for e in es], secs)]
def over(h):  # the dialog that a program of GNOME shows inside its window, over everything else there: (element, its name). None: there is none
    t = next(iter(tops(h)), None); ks = [k for es in below(below([t])[0]) for k in es] if t and gtk4(t) else []
    if not 1 < len(ks) < 40: return None
    a, *r = ask([lies(t), *(q for k in ks for q in ((*k, ACC, 'GetRole', '', ()), lies(k), get(k, ACC, 'Name'), (*k, ACC, 'GetState', '', ())))])
    return next(((k, n[0] if n else '') for k, c, b, n, st in reversed([*zip(ks, r[::4], r[1::4], r[2::4], r[3::4])]) if a and c and c[0] in (2, 16) and b and near(b[0][2:], a[0][2:], 2) and st and bits(st[0]) >> SHOWING & 1), None)
def unfolded(s):  # GTK 4 keeps an open menu below its button, though it is a window of its own: the element that is as large as that window
    for v in stack():
        level = [t for t in tops(v.h) if gtk4(t)] if v.pid == s.pid and v.kind in ('window', 'dialog', 'tool') else []
        while level := [k for ks in below(level) for k in ks]:
            if e := next((e for e, b in zip(level, ask([*map(lies, level)])) if b and as_large(s, b[0])), None): return e
def folds(h, es=()):  # {a button: the menu that lies behind it}. GTK 3 notes with the menu whose it is, GTK 4 with the button (of ES) what it unfolds
    own = [k for t in tops(h) if not gtk4(t) for k in all_in(t)]; es = [e for e in es if gtk4(e)]; up_ = [tuple(p[0]) if p else e for e, p in zip(es, ask([get(e, ACC, 'Parent') for e in es]))]; out = {}
    r = ask([(*x, ACC, 'GetRelationSet', '', ()) for x in [*own, *es, *up_]]); to = lambda v, kind: next((tuple(t[0]) for k, t in (v or [[]])[0] if t and k == kind), None); n = len(own); m = n + len(es)
    for x, v in zip(own, r): out.update({to(v, 15): x} if to(v, 15) else {})
    for e, v, u in zip(es, r[n:m], r[m:]): out.update({e: to(v, 3) or to(u, 3)} if to(v, 3) or to(u, 3) else {})  # the button lies in another one, and that one says it
    return out
def family(p):  # a program may have its windows in one process and its controls in another one: a child, or the one that has started it
    out = [p, up(p)]; return out + [a for a in set(PROGRAMS.values()) if a not in out and up(a) == p]
def offset(h, s, k, secs):  # GTK 4 counts from the corner of its own window, others from that of the screen
    b = (ask([lies(k)], secs)[0] or [(0, 0, 0, 0)])[0]; a = attr(h)
    if not a or b[2] < 2: return
    x, y, _ = spot(h); t = TOPS.get(h) or [0, 0]  # it may have closed just now, and another thread has forgotten it
    if gtk4(k): c = (x, y) if near((a.w, a.h), b[2:], 2) else s.box; t[2:] = c[0] - b[0], c[1] - b[1]; return  # with its shadow, or without it
    t[2:] = (x, y) if b[0] == b[1] == 0 and (abs(x) > 2 or abs(y) > 2) and abs(b[2] - a.w) < 80 and not near(b, s.box, 2) else (0, 0)  # with its frame it may truly lie in the corner of the screen
def shift(h): k = TOPS.get(h); return (k[2], k[3]) if k else (0, 0)
ASTRAY = {}  # what is told at a wrong place -> (one element, another, a function that takes the shift of the window and what these two say of their places, and gives the true shift). It is needed for what lies in the inner pane of LibreOffice (that pane, what holds it). Whenever its window has changed size that pane forgets the menu bar above it, and all in it is told too high, until the pointer comes in. What holds it is told right, but the pane names another as its parent: so whoever has only one thing in it is noted down on the way (ALONE)
ALONE = {}
def lies(e): return (*e, COMP, 'GetExtents', 'u', (int(gtk4(e)),))  # GTK 4 knows places only in its own window, and says 0, 0 to whoever asks for those on the screen
def lying(e, x, y): return (*e, COMP, 'GetAccessibleAtPoint', 'iiu', (int(x), int(y), int(gtk4(e))))  # what lies there
def lag(off, r):  # R: where the pane says it is, and what holds it
    a, z = (x[0] if x else None for x in r) if len(r) == 2 else (None, None); return (off[0] + z[0] - a[0], off[1] + z[1] - a[1]) if a and z and a[2:] == z[2:] else off
def straight(es, ask, secs=1.0):  # the fields that LibreOffice has from GTK (the one for the cell, the list of fonts) know themselves where they lie: what the pane around them gets wrong does not go for them
    es = [e for e in es if e in ASTRAY and ASTRAY[e][2] is lag]
    for e, a in zip(es, ask([(*e, ACC, 'GetAttributes', '', ()) for e in es], secs) if es else ()): a and a[0].get('toolkit') == 'gtk' and ASTRAY.pop(e, None)
def aside(e, off):
    p = ASTRAY.get(e); to = p[2](off, ask([*map(lies, p[:2])])) if p else off
    if to != off: straight([e], ask)
    return to if e in ASTRAY else off
def heirs(e, kids, role=''):
    if p := ASTRAY.get(e): len(ASTRAY) > 50000 and ASTRAY.clear(); ASTRAY.update(dict.fromkeys(kids, p))
    return kids
def vast(e, secs=1.0): n = ask([get(e, ACC, 'ChildCount')], secs)[0]; return bool(n) and not 0 <= n[0] <= 40000  # a spreadsheet. Asked for all that is in it, LibreOffice makes an object for each of its billions of cells, until the computer has no memory left
def all_in(e, secs=1.0): return [] if vast(e, secs) else heirs(e, [tuple(x) for x in (ask([(*e, ACC, 'GetChildren', '', ())], secs)[0] or [[]])[0] if x[1] != NONE])  # also of a long one, of which look() shows only what is in sight
def unfolded_in(h):  # [(element, its box)] of what Firefox and Thunderbird have unfolded over their page. On Wayland these are parts of the window, and no desktop tells of them
    if kit(h) != 'Gecko': return []
    kids = [k for e in tops(h) for k in all_in(e)]; r = ask([q for k in kids for q in ((*k, ACC, 'GetState', '', ()), lies(k), (*k, ACC, 'GetAttributes', '', ()))]); dx, dy = shift(h)
    return [(k, (b[0][0] + dx, b[0][1] + dy, *b[0][2:])) for k, st, b, a in zip(kids, r[::3], r[1::3], r[2::3]) if st and b and a and bits(st[0]) >> SHOWING & 1 and a[0].get('tag') in ('panel', 'menupopup')]
def inner(h):  # the dialogs that a program has drawn into its own window instead of opening one for them
    own = [k for t in tops(h) for k in all_in(t)]; return [k for k, r in zip(own, ask([(*k, ACC, 'GetRole', '', ()) for k in own])) if r and ROLE.get(r[0]) == 'dialog']
def named_in(e, secs=1.5, most=6000, want=''):  # [(element, its name)]: all that lies in a long list, seen or not. Of a spreadsheet only the cell WANT, as B60
    if vast(e, secs):
        at = re.fullmatch(r'([A-Z]{1,3})([1-9]\d{0,6})', want.strip().upper()); k = at and ask([(*e, TAB, 'GetAccessibleAt', 'ii', (int(at[2]) - 1, functools.reduce(lambda n, c: 26 * n + ord(c) - 64, at[1], 0) - 1))], secs)[0]
        n = k and k[0][1] != NONE and ask([get(tuple(k[0]), ACC, 'Name')], secs)[0]; return [(heirs(e, [tuple(k[0])])[0], n[0])] if n and n[0].upper() == at[0] else []
    k = all_in(e, secs)[:most]; name = lambda es: [v[0] if v else '' for v in ask([get(x, ACC, 'Name') for x in es], secs)]; says = name(k); mute = [i for i, n in enumerate(says) if not n]
    parts = [[tuple(x) for x in (r or [[]])[0] if x[1] != NONE] for r in ask([(*k[i], ACC, 'GetChildren', '', ()) for i in mute], secs)]; flat = name([x for p in parts for x in p]); at = 0
    for i, p in zip(mute, parts): says[i] = ' '.join(filter(None, flat[at:at + len(p)])); at += len(p)  # a cell with a picture and a word in it: the word is its name
    return [(x, n) for x, n in zip(k, says) if n]
ROLES = []  # how GNOME's file manager says what an entry is, behind its name: letter.odt. File, Music. Folder. Starred
def bare_name(s):
    if not ROLES: import gettext; t = gettext.translation('nautilus', fallback=True); f, d, st = (re.escape(t.pgettext('Role', x)) for x in ('File', 'Folder', 'Starred')); ROLES.append(re.compile(rf'(?<=.)\. (?:{f}|{d})(?:\. {st})?$'))
    return ROLES[0].sub('', s)
def called(s, k):  # GTK 4 tells what a button is called and what it is for as one, _Save Save, and of one without a name the kind: GtkMenuButton, EditorSourceView
    if k == 'cell': s = bare_name(s)
    t = s.replace('_', ''); n = len(t) // 2; return '' if re.fullmatch('(Gtk|Adw|Hdy)[A-Z]\\w+' if k in ('button', 'statictext', 'menuitem', 'option', 'link') else '([A-Z][a-z0-9]+){2,}', s) else t[:n] if n and t[n] == ' ' and t[:n] == t[n + 1:] else s
SIGNS_ONLY = re.compile('[\ue000-\uf8ff]+')  # letters of a font that holds only little pictures
SOME = 300; BINDING = re.compile(r'<(\w+)>')
def look(es, full=False, secs=2.0, off=(0, 0), menus=False, b=None, panes=()):
    """What these elements are: [(node or None, [what lies in it])]. A node has the words of pc; kids that nobody can see (a closed menu) are left out, but for MENUS and for what is only scrolled out of sight (PANES: what lies in something that scrolls)."""
    if b is None:
        with line_open() as b: return look(es, full, secs, off, menus, b, panes)
    end = time.monotonic() + secs; left = lambda: max(.01, end - time.monotonic()); pairs = list({ASTRAY[e] for e in es if e in ASTRAY})
    r = b.ask([q for e in es for q in ((*e, ACC, 'GetRole', '', ()), (*e, ACC, 'GetState', '', ()), get(e, ACC, 'Name'), (*e, ACC, 'GetInterfaces', '', ()), get(e, ACC, 'ChildCount'), lies(e))] + [lies(x) for p in pairs for x in p[:2]], left()); out = []; more, whose = [], []; kids, of, files = [], [], []
    offs = {p: p[2](off, r[6 * len(es) + 2 * j:][:2]) for j, p in enumerate(pairs)}; straight([e for i, e in enumerate(es) if offs.get(ASTRAY.get(e), off) != off and (r[6 * i] or [0])[0] not in (56, 73)], b.ask, left())  # not the cells and the lines of a text, of which there are hundreds
    for i, e in enumerate(es):
        role, st, name, ifs, n, box = (x[0] if x else None for x in r[6 * i:6 * i + 6])
        if role is None and st is None: out.append([None, [], None]); continue
        if role == 46 and e in ALONE and e not in ASTRAY: ASTRAY[e] = (e, ALONE[e], lag)
        dx, dy = offs.get(ASTRAY.get(e), off)
        st = state_of(e, st); ifs = {x[len(A):] for x in ifs or [] if x.startswith(A)}; has = lambda k: bool(st >> k & 1); k = ROLE.get(role, 'unknown'); x, y, w, t = box or (0, 0, 0, 0); n = n if isinstance(n, int) else 0
        edit = (has(EDITABLE) or role == 12) and not has(READONLY);  # a field for a date takes no text itself, its parts do
        secret = role == 40; name = SIGNS_ONLY.sub('', name or '').strip(); name = called(name, k) if gtk4(e) else name; nowhere = w <= 0 or t <= 0 or x < -20000 or y < -20000
        if nowhere and gtk4(e): st &= ~(1 << SHOWING)
        if ((nowhere or not has(VISIBLE)) and not has(SHOWING) or nowhere and k == 'cell') and not menus and k != 'application' and not (e in panes and has(VISIBLE) and k != 'cell'): out.append([None, [], None]); continue  # a page of a dialog that is not the one in front, a closed menu: nobody sees it, nor what lies in it
        if k == 'text': k = 'textfield' if edit or role == 60 else 'statictext'
        if k in ('statictext', 'group', 'document') and edit and 'EditableText' in ifs and has(FOCUSABLE): k = 'textfield'
        if k == 'button' and has(POPS): k = 'menubutton'
        if role == 62 and w and t and not (w > 1.5 * t and w < 90 and not name): k = 'switch'  # a button that stays down
        if k == 'cell' and role in (57, 10): k = 'column'
        if k == 'canvas' and name and has(FOCUSABLE) and 'Image' in ifs: k = 'option'; st |= 1 << SENSITIVE; files.append(i)  # a file among the icons of GNOME's Files up to 43, of Nemo and of Caja: it never says that it can be used
        if k == 'option': name = name.lstrip('\u2022 ')
        states = [s for s, on in (('disabled', not has(SENSITIVE) and not has(ENABLED)), ('secure', secret), ('offscreen', not has(SHOWING) or nowhere), ('focused', has(FOCUSED)), ('required', has(REQUIRED)), ('checked', has(CHECKED) or role == 62 and has(PRESSED)), ('indeterminate', has(MIXED)), ('expanded', has(EXPANDED)), ('collapsed', not has(EXPANDED) and (has(COLLAPSED) or has(EXPANDABLE))), ('selected', has(SELECTED)), ('readonly', has(READONLY) or k == 'textfield' and not edit and role != 60), ('multiselectable', has(MANY)), ('modal', has(MODAL)), ('busy', has(BUSY)), ('haspopup', has(POPS))) if on]
        can = []; do = can.append
        if 'Action' in ifs and k not in ('statictext', 'group', 'window', 'dialog', 'image', 'document', 'scrollbar', 'table', 'list', 'separator') or k in ('button', 'link', 'menuitem', 'checkbox', 'radiobutton', 'switch', 'tab', 'menubutton', 'option', 'treeitem', 'cell', 'combobox'): do('Click')
        if k in ('checkbox', 'switch') or has(CHECKABLE): do('Toggle')
        if has(EXPANDABLE) or k == 'combobox': do('Expand'); do('Collapse')
        if has(SELECTABLE) or k in ('combobox', 'tab', 'option', 'radiobutton'): do('Select')
        if edit or k in ('slider', 'incrementor') and 'Value' in ifs: do('SetValue')
        if edit or role == 60: do('TypeText')
        if role == 49 or k == 'scrollbar': do('Scroll')
        if 'Component' in ifs and k not in ('window', 'dialog'): do('ScrollTo')
        if has(FOCUSABLE): do('SetFocus')
        node = {'role': k, 'name': name[:2048] or None, 'value': None, 'states': states, 'bounds': {'x': x + dx, 'y': y + dy, 'width': max(0, w), 'height': max(0, t)} if not nowhere else {'x': 0, 'y': 0, 'width': 0, 'height': 0}, 'available_actions': can, 'aid': None, 'cls': str(role), 'ifs': ifs, 'n': n}
        out.append([node, [], None]); used = k not in ('group', 'window', 'separator', 'scrollbar', 'unknown', 'toolbar', 'image', 'menubar', 'status', 'dialog', 'list', 'table')
        def want(what, *q): more.append(q if len(q) > 4 else (*e, *q)); whose.append((i, what))
        hyper = 'Hypertext' in ifs and not edit and not secret and k in FLOWS
        if hyper: want('flow', TEXT, 'GetText', 'ii', (0, -1))  # Firefox and LibreOffice say nothing at all when more is asked for than there is
        elif not secret and 'Text' in ifs and (k in ('textfield', 'combobox', 'incrementor') or k == 'cell' or not name and k in ('statictext', 'group', 'document', 'link')): want('text', TEXT, 'GetText', 'ii', (0, -1 if k == 'cell' or role in (60, 73) else 2048))
        if 'Value' in ifs and k in ('slider', 'incrementor', 'progressbar', 'scrollbar'): want('value', *get(e, VAL, 'CurrentValue')); full and want('most', *get(e, VAL, 'MaximumValue'))
        if 'Document' in ifs and role in (82, 95): [want('url', A + 'Document', 'GetAttributeValue', 's', (q,)) for q in ('DocURL', 'URI')]  # Firefox calls it so, Chrome the other way
        if k == 'combobox' and n == 1 and {'Document', 'Hyperlink'} & ifs and 'Selection' not in ifs: want('list', ACC, 'GetChildAtIndex', 'i', (0,))  # Chrome, and Firefox up to 153: only the list below it tells what is chosen
        if k in ('combobox', 'listbox') and 'Selection' in ifs: want('chosen', SEL, 'GetSelectedChild', 'i', (0,))
        if used and (not name or k in ('textfield', 'combobox')) or full and used or k == 'incrementor' and 'Document' in ifs: want('attrs', ACC, 'GetAttributes', '', ())
        if k == 'combobox' and name and of_qt(e): node['value'] = name; want('labels', ACC, 'GetRelationSet', '', ())  # Qt gives what is chosen for the name. How it is called only the words beside it know
        if not name and (used or k == 'image'): want('about', *get(e, ACC, 'Description')); used and want('labels', ACC, 'GetRelationSet', '', ())
        if full and 'Action' in ifs and used: want('keys', ACT, 'GetKeyBinding', 'i', (0,))
        if full and name and k in ('button', 'switch', 'menubutton', 'radiobutton', 'checkbox') and not of_qt(e): want('says', *get(e, ACC, 'Description'))
        if n and not (hyper and k != 'group') and (k not in ('statictext', 'button') and not (k == 'cell' and name and 'Text' in ifs) or k == 'button' and n < 9):
            if n > SOME or n < 0: node['long'] = True
            else: kids.append((*e, ACC, 'GetChildren', '', ())); of.append(i)
    a = b.ask(more + kids, left()); second, whom, below_ = [], [], []
    for (i, what), v in zip(whose, a):
        node = out[i][0]; v = v[0] if v else None
        if v is None: continue
        if what == 'flow':  # a text in which a sign stands for each link, field or picture. Only then is there more to it than its words; but GTK tells the links of a label without a sign
            if node['n'] and node['role'] not in ('group', 'document') and ('\ufffc' in v or node['cls'] == '29'): second.append((*es[i], ACC, 'GetChildren', '', ())); whom.append((i, 'kids'))
            if not node['name'] and node['role'] != 'button': node['name'] = v.replace('\ufffc', '')[:2048].strip(' \n\u2022') or None; '\ufffc' in v and node.update(flow=v[:2048])
        elif what == 'text' and v == '' and node['role'] != 'cell' and node['cls'] != '73': second.append((*es[i], TEXT, 'GetText', 'ii', (0, -1))); whom.append((i, 'value' if node['role'] not in ('statictext', 'group', 'link') else 'label'))
        elif what == 'text': v = v.replace('\ufffc', '').strip('\n'); v = v[-2048:] if node['cls'] == '60' else v[:2048]; node['value' if node['role'] not in ('statictext', 'group', 'link') and (node['name'] or node['role'] != 'cell') else 'name'] = v or None
        elif what == 'url': node['value'] = v or node['value']
        elif what == 'value': node['value'] = str(int(v)) if v == int(v) else repr(round(v, 6)) if abs(v) < 1e15 else None
        elif what == 'most': node['most'] = v
        elif what == 'attrs' and isinstance(v, dict): node['aid'] = v.get('id') or None; node['hint'] = v.get('placeholder-text'); node['cls'] = v.get('class') or node['cls']; v.get('keyshortcuts') and node.update(keys=short_way(v['keyshortcuts']) if gtk4(es[i]) else v['keyshortcuts']); node['role'] == 'incrementor' and 'valuetext' in v and not v['valuetext'].isdigit() and node.update(value=v['valuetext'] if node['value'] != '0' else None); node['role'] == 'combobox' and node.update(value=node['value'] or v.get('valuetext'))  # PM; a part of a date that is still empty; what a list of Firefox shows
        elif what == 'about' and not node['name']: node['name'], node['says'] = headed(v)
        elif what == 'says': node['says'] = v
        elif what == 'keys' and v: bound(node, v)
        elif what == 'list': below_.append((i, tuple(v)))
        elif what == 'chosen' and v[1] != NONE: second.append(get(tuple(v), ACC, 'Name')); whom.append((i, 'value'))
        elif what == 'labels':
            for kind, to in v:
                if kind == 2 and to: node['by'] = tuple(to[0]); asks = [get(tuple(to[0]), ACC, 'Name'), *([(*to[0], TEXT, 'GetText', 'ii', (0, -1))] if gtk4(es[i]) else [])]; second += asks; whom += [(i, 'label')] * len(asks)  # since 4.2 the label beside an entry of a menu has no name, only words
    for i, v in zip(of, a[len(more):]):
        out[i][1] = heirs(es[i], [tuple(x) for x in (v[0] if v else []) if x[1] != NONE], out[i][0]['role'])
        if out[i][0]['cls'] == '39' and len(out[i][1]) == 1: len(ALONE) > 5000 and ALONE.clear(); ALONE[out[i][1][0]] = es[i]
    for (i, what), v in zip(whom, b.ask(second, left()) if second else []):
        if what == 'kids': out[i][1] = heirs(es[i], [tuple(x) for x in (v[0] if v else []) if x[1] != NONE]); continue
        if v and v[0]: out[i][0]['value' if what == 'value' else 'name'] = (called(v[0], out[i][0]['role']) if gtk4(es[i]) else v[0]).replace('\ufffc', '').strip('\n')[:2048] or None
    if below_ := [(i, tuple(v[0])) for (i, _), v in zip(below_, b.ask([(*k, SEL, 'GetSelectedChild', 'i', (0,)) for _, k in below_], left()) if below_ else []) if v and v[0][1] != NONE]:
        for (i, _), v in zip(below_, b.ask([get(k, ACC, 'Name') for _, k in below_], left())): out[i][0]['value'] = out[i][0]['value'] or (v and v[0]) or None
    if files and (up := b.ask([get(es[files[0]], ACC, 'Parent')], left())[0]) and (up := tuple(up[0])) and (n := b.ask([get(up, SEL, 'NSelectedChildren')], left())[0]):  # nor does it say that it is chosen. What holds it knows that
        on = {tuple(v[0]) for v in b.ask([(*up, SEL, 'GetSelectedChild', 'i', (i,)) for i in range(min(n[0], 400))], left()) if v}; [out[i][0]['states'].append('selected') for i in files if es[i] in on]
    for x in out:
        if n := x[0]:
            if not n['name'] and n.get('hint'): n['name'] = n['hint']
            if n['role'] == 'combobox' and n['name'] and not n['value'] and 'Selection' in n['ifs']: n['value'] = n['name']
            n.pop('hint', None)
            if n['cls'] == '95' and not n['aid']: n['aid'] = 'RootWebArea'  # the page of a browser, as it is called on Windows
    return [(a, k) for a, k, _ in out]
def short_way(s): return next((k.replace('Control', 'Ctrl') for k in s.split() if not re.fullmatch(r'Alt\+\w', k)), None)  # 'Control+? Alt+k': the second is only the letter in the open menu
FLOWS = ('statictext', 'cell', 'column', 'option', 'link', 'button', 'group')
def pieces(wanted, off, secs=1.0):  # [(element, from, to)]: where these letters of a text lie
    return [r and (r[0] + off[0], r[1] + off[1], r[2], r[3]) for r in ask([(*e, TEXT, 'GetRangeExtents', 'iiu', (a, z, 0)) for e, a, z in wanted], secs)]
def bound(node, v):  # "n;<Alt>f:n;<Primary>s": the letter in an open menu, the way there, the shortcut
    p = v.split(';'); say = lambda s: '+'.join([*({'primary': 'Ctrl', 'control': 'Ctrl'}.get(x.lower(), x) for x in BINDING.findall(s)), BINDING.sub('', s).upper()]) if s else ''
    if len(p) > 2 and p[2]: node['keys'] = say(p[2])
    elif len(p) == 1 and '<' in v and v[-1] != '>' or re.fullmatch(r'(Ctrl|Alt|Shift|Super)\+.+|F\d+', v): node['keys'] = say(v)
    if len(p) > 1 and p[1]: node['letters'] = ', '.join(say(x) for x in p[1].split(':') if x)
def box(e, off=(0, 0)):
    *q, how = ASTRAY.get(e, (lag,)); r, *p = ask([*map(lies, (e, *q))]); to = how(off, p)
    if to != off: straight([e], ask); off = to if e in ASTRAY else off
    return r and (r[0][0] + off[0], r[0][1] + off[1], r[0][2], r[0][3])
def parent(e): r = ask([get(e, ACC, 'Parent')])[0]; return tuple(r[0]) if r and r[0][1] != NONE else None
def explains(e):  # the words of the little explanation that comes up when the pointer rests on a control. GTK and the browsers tell them as its description. Where it has none, that of the tool around it counts, as for the pointer. Not Qt: there the little window tells more itself, with the keys
    for _ in range(0 if of_qt(e) else 4):
        d, up = ask([get(e, ACC, 'Description'), get(e, ACC, 'Parent')])
        if d and d[0].strip() not in ('', 'None'): return d[0].strip()  # Inkscape 1.4 calls it None where it has none
        if not up or up[0][1] == NONE: break
        e = tuple(up[0])
    return ''
def headed(t):  # what a tool explains of itself, in two: how it is called, and the rest. 'New\nCreate a new document (Ctrl+N)'
    a, _, b = t.strip().partition('\n'); return a.strip()[:2048] or None, b.strip()
def remarks(es, secs=1.0): return [v[0].strip() if v and v[0].strip() != 'None' else '' for v in ask([get(e, ACC, 'Description') for e in es], secs)]  # what is said about each of these. '' where nothing is
def cut_off(got, under):  # GTK 4 tells a place also for what has been scrolled out of sight, under the title of the window perhaps, and never says so. What lies outside of the part that scrolls is marked here
    for e, n in got.items():
        ks = [k for k in under.get(e, ()) if k in got]; b = n['bounds']
        if not gtk4(e) or not any(got[k]['cls'] == '48' for k in ks): continue
        row = [k for k in ks if got[k]['cls'] != '48']
        while row:
            m = got[k := row.pop()]; o = m['bounds']; y = o['y'] + o['height'] / 2 - b['y']; wide = min(o['x'] + o['width'], b['x'] + b['width']) - max(o['x'], b['x'])
            if o['height'] and (o['height'] < b['height'] or not under.get(k)) and not (0 <= y < b['height'] and wide >= min(o['width'] / 2, 40)) and 'offscreen' not in m['states']: m['states'].append('offscreen')
            row += [q for q in under.get(k, ()) if q in got and got[q]['role'] != 'menu']
def unroll(e):  # GTK 4 brings nothing into sight when it is asked to. Its scrollbars can be set, though
    p, did = e, False
    for _ in range(40):
        if not (p := parent(p)): break
        ks = below([p])[0]; bars = [k for k, r in zip(ks, ask([(*k, ACC, 'GetRole', '', ()) for k in ks])) if r and r[0] == 48] if len(ks) < 9 else []
        for k in bars:
            b, o, s, v, a, z = ((r[0] if r else None) for r in ask([lies(e), lies(p), lies(k), get(k, VAL, 'CurrentValue'), get(k, VAL, 'MinimumValue'), get(k, VAL, 'MaximumValue')]))
            if None in (b, o, s, v, a, z) or z <= a: continue
            i = int(s[3] > s[2]); m = max(0, min(24, (o[i + 2] - b[i + 2]) / 2)); d = b[i] - o[i] - m; d = d if d < 0 or b[i + 2] > o[i + 2] else max(0, b[i] + b[i + 2] - o[i] - o[i + 2] + m); to = min(max(v + d, a), z)
            if abs(to - v) < 1: continue
            ask([(*k, PROPS, 'Set', 'ssv', (VAL, 'CurrentValue', ('d', float(to))))]); did = True; end = time.monotonic() + .3
            while time.monotonic() < end and (r := ask([lies(e)])[0]) and r[0] == b: time.sleep(.008)  # it lays everything out anew with the next picture
    return did
def page_of(e):  # what holds this paragraph and its neighbours, each of which is a text of its own (LibreOffice). None: it is no paragraph
    r = ask([(*e, ACC, 'GetRole', '', ())])[0]; p = r and r[0] == 73 and parent(e); return p if p and text(p) is not None else None
def paged(e, x, y, off):  # a notebook of GTK 3 looks for what lies at a place among its tabs only, never in the page that is shown
    pages = [tuple(k) for r in ask([(*t, ACC, 'GetChildren', '', ()) for t in all_in(e)]) for k in (r or [[]])[0] if k[1] != NONE]; r = ask([q for p in pages for q in (lies(p), (*p, ACC, 'GetState', '', ()))]); x, y = x - off[0], y - off[1]
    return next((p for p, b, st in zip(pages, r[::2], r[1::2]) if b and st and bits(st[0]) >> SHOWING & 1 and 0 <= x - b[0][0] < b[0][2] and 0 <= y - b[0][1] < b[0][3]), None)
def ghost(e):  # GTK 4 also names an entry that a list has put aside for later, and that lies unseen over the one that is shown. Its parent does not count it among its children
    p, i = ask([get(e, ACC, 'Parent'), (*e, ACC, 'GetIndexInParent', '', ())])
    if not p or not i: return False
    k = ask([(*p[0], ACC, 'GetChildAtIndex', 'i', (i[0],))])[0]; return not k or tuple(k[0]) != e
def at(x, y, h, raw=False):  # the innermost control at a point of this window. RAW: also a part of GTK 4 that has no name
    e = next(iter(tops(h)), None); seen = set(); last = None
    if e and kit(h) == 'gtk' and len(k := all_in(e)[::-1]) > 1: r = ask([q for x_ in k for q in (lies(x_), (*x_, ACC, 'GetState', '', ()))]); e = next((x_ for x_, b, st in zip(k, r[::2], r[1::2]) if b and st and bits(st[0]) >> SHOWING & 1 and 0 <= x - b[0][0] < b[0][2] and 0 <= y - b[0][1] < b[0][3]), e)  # a menu that GTK 3 unfolds inside the window comes last and lies above all the rest, which the window itself does not say
    while e:
        o = aside(e, shift(h)); r, role = ask([lying(e, x - o[0], y - o[1]), (*e, ACC, 'GetRole', '', ())])
        if last and role and role[0] == 46 and e not in ASTRAY: ASTRAY[e] = (e, last, lag); continue
        if last and role and role[0] in (32, 56) and of_qt(e) and (b := box(e, shift(h))) and not (b[0] <= x < b[0] + b[2] and b[1] <= y < b[1] + b[3]): return None  # Dolphin forgets where its list begins, and names another file than the one that lies there
        k = tuple(r[0]) if r and r[0][1] != NONE else None
        if not k or k == e or k in seen: k = paged(e, x, y, o) if role and role[0] == 38 else None
        if raw and (not k or k in seen) and gtk4(e) and ghost(e) and (p := parent(e)) and ask([(*p, ACC, 'GetRole', '', ())])[0] in ([43], [62]): return None if ghost(p) else p  # a button does not count the picture on it among its children
        if not k or k in seen: return None if gtk4(e) and (not raw and (not last or role and role[0] in (39, 99)) or ghost(e)) else e  # GTK 4 has no name for many a part of it, a picture on a button, and since 4.2 it names no more than the group around everything: nobody can tell then
        seen.add(k); heirs(e, [k]); last, e = e, k
def in_table(e, b, off, secs):  # the cells of a big table between the first and the last one that can be seen
    _, _, W, H = screen(); l, t, r, u = max(b[0], 0), max(b[1], 0), min(b[0] + b[2], W), min(b[1] + b[3], H); put = lambda x, y: lying(e, x - off[0], y - off[1]); ok = lambda v: tuple(v[0]) if v and v[0][1] != NONE else None
    a, z = (next(filter(None, map(ok, ask([put(x + i * d, y + j * d) for j in range(12) for i in range(12)], secs))), None) for x, y, d in ((l + 2, t + 2, 6), (r - 3, u - 3, -6)))
    if not a or not z: return []
    (r0, c0), (r1, c1) = cell(a, 'where') or (0, 0), cell(z, 'where') or (-1, -1)
    if not 0 < (r1 - r0 + 1) * (c1 - c0 + 1) <= 4000: return []
    return [k for v in ask([(*e, TAB, 'GetAccessibleAt', 'ii', (y, x)) for y in range(r0, r1 + 1) for x in range(c0, c1 + 1)], secs) if (k := ok(v))]
def sees(e):  # of a page only what can be seen now: {the page and every part of it that shows: [what of these lies in it]}. The browser looks through all of the page itself, in hundredths of a second: the Python manual has 25,000 parts, and a hundred of them show. None: it does not know the question
    of = lambda ks, what: [a and a[0] for a in ask([get(k, ACC, what) if what in ('Parent', 'ChildCount') else (*k, ACC, what, '', ()) for k in ks], 2)]; ups = lambda ks: zip(ks, (p and tuple(p) for p in of(ks, 'Parent')))
    try:
        r = ask([(*e, A + 'Collection', 'GetMatches', '(aiia{ss}iaiiasib)uib', (((1 << SHOWING, 0), 1, (), 1, (0, 0, 0, 3 << 116 - 96), 3, (), 1, False), 1, 0, True)), lies(e)], 3)  # all that shows, but for plain words (116): Chrome says so of every word, however far below. The library of Ubuntu 22.04 takes the number after it for that
        if not r[0] or not r[0][0] or not r[1]: return None
        up = dict(ups([tuple(x) for x in r[0][0]])); X, Y, W_, H_ = r[1][0]; lone = [k for k, p in up.items() if p != e and p not in up]; todo = []
        for k, b in zip(lone, ask([lies(k) for k in lone], 2)):
            x, y, w, h = b[0] if b else (0, 0, 0, 0); todo.append(k) if w > 0 and h > 0 and x < X + W_ and y < Y + H_ and x + w > X and y + h > Y else up.pop(k)
        while todo := [p for p in {up[k] for k in todo} if p and p[1] != NONE and p != e and p not in up]: up.update(ups(todo))  # what hangs over the page may belong to a part of it that lies far below
        below = {k: [] for k in (e, *up)}; [below[p].append(k) for k, p in up.items() if p in below]; few = [k for k, n in zip(below, of([*below], 'ChildCount')) if n and 0 < n <= SOME]
        kids = {k: [tuple(x) for x in c or ()] for k, c in zip(few, of(few, 'GetChildren'))}; rest = [x for ks in kids.values() for x in ks if x not in below]; words = {x for x, a in zip(rest, of(rest, 'GetRole')) if a == 116}
    except TimeoutError: return None
    return {**below, **{k: [x for x in ks if x in below or x in words] for k, ks in kids.items()}, **{x: [] for x in words}}
def in_sight(e, off, secs, rows=60):  # of a list with very many entries those that can be seen: asked by what lies at each place
    b = box(e, off); off = aside(e, off)
    if not b or b[2] < 4 or b[3] < 4: return []
    until = time.monotonic() + secs; left = lambda: max(.05, until - time.monotonic()); n = ask([get(e, ACC, 'ChildCount')], secs)[0]
    if n and 0 < n[0] <= 3000:  # the places of all of them at once cost less than asking what lies at a hundred points (Inkscape's 432 colours: 16 ms, and 8 ms for every single point)
        _, _, W, H = screen(); l, t, r, u = max(b[0], 0) - off[0], max(b[1], 0) - off[1], min(b[0] + b[2], W) - off[0], min(b[1] + b[3], H) - off[1]
        try: k = [tuple(x) for x in (ask([(*e, ACC, 'GetChildren', '', ())], left())[0] or [[]])[0] if x[1] != NONE]
        except TimeoutError: return []  # it makes all of them only when somebody asks, and is still at it
        if got := [x for x, v in zip(k, ask([*map(lies, k)], left())) if v and v[0][2] > 0 and v[0][3] > 0 and v[0][0] < r and v[0][0] + v[0][2] > l and v[0][1] < u and v[0][1] + v[0][3] > t]: return heirs(e, got)
    if cells := in_table(e, b, off, secs): return heirs(e, cells)
    _, _, W, H = screen(); x0, y0, x1, y1 = max(b[0], 0), max(b[1], 0), min(b[0] + b[2], W), min(b[1] + b[3], H); end = time.monotonic() + secs; out, seen = [], set(); ys = range(y0 + 6, y1 - 2, max(9, (y1 - y0) // (rows * 2))); xs = range(x0 + 12, x1 - 2, max(24, (x1 - x0) // 40))
    pts = [(x, y) for y in ys for x in xs]
    for i in range(0, len(pts), 600):
        if time.monotonic() > end: break
        for r in ask([lying(e, x - off[0], y - off[1]) for x, y in pts[i:i + 600]], max(.1, end - time.monotonic())):
            k = tuple(r[0]) if r and r[0][1] != NONE else None
            if k and k != e and k not in seen: seen.add(k); out.append(k)
    return heirs(e, out)
FOCUS = [None]; TOLD = {}; WITHIN = {}; SHOWN = collections.deque(maxlen=100)  # who has the cursor, who listens to what, in a big table which cell has the cursor, and what programs have come to show last
class Told(threading.Thread):  # programs tell by themselves when another control gets the cursor, or comes to be seen
    def __init__(s, words):
        super().__init__(name='focus', daemon=True); s.words = words; s.b = Bus(listening()); parts = [w.partition(':') for w in words]
        s.b.ask([(BUS, '/org/freedesktop/DBus', BUS, 'AddMatch', 's', (f"type='signal',interface='org.a11y.atspi.Event.Object',member='{a.title().replace('-', '')}'" + (f",arg0='{b}'" if b else ''),)) for a, _, b in parts] + [('org.a11y.atspi.Registry', '/org/a11y/atspi/registry', 'org.a11y.atspi.Registry', 'RegisterEvent', 's', ('object:' + w,)) for w in words]); s.start()
    def run(s):
        while True:
            try: kind, _, path, name, who, k, body = s.b.next(time.monotonic() + 3600)
            except TimeoutError: continue
            except (OSError, EOFError): TOLD.pop(s.words, None); return
            if kind != 4 or k[:3] != 'sii': continue
            what, on = unpack('sii', body)[:2]
            if name == 'StateChanged' and on and what == 'showing': SHOWN.append((who, path))
            elif name == 'StateChanged' and on: FOCUS[0] = who, path; bell().tick += 1
            elif name == 'ActiveDescendantChanged' and k[3:4] == 'v' and isinstance(v := unpack('siiv', body)[3], tuple) and len(v) == 2: len(WITHIN) > 50 and WITHIN.clear(); WITHIN[who, path] = tuple(v)
def told_by(*words):
    with ONCE:
        if words not in TOLD: TOLD[words] = Told(words)
def by_its_box(e, b):  # a spreadsheet has a small field that says where the cursor is, C7. Only needed until it has moved for the first time
    level = tops(front()); end = time.monotonic() + 1
    while level and time.monotonic() < end:
        go = []
        for n, kids in look(level[:600], False, 1, b=b):
            if n and n['role'] == 'textfield' and (m := re.fullmatch(r'([A-Z]{1,3})(\d{1,7})', n['value'] or '')):
                col = 0
                for ch in m[1]: col = 26 * col + ord(ch) - 64
                v = b.ask([(*e, TAB, 'GetAccessibleAt', 'ii', (int(m[2]) - 1, col - 1))], .5)[0]; return tuple(v[0]) if v and v[0][1] != NONE else None
            if n and n['role'] not in ('menubar', 'menu', 'table', 'document'): go += [k for k in kids if k != e]
        level = go
def cursor_in(e, st, b):  # in a table that keeps its cells to itself: the one with the cursor
    if not st >> MANAGES & 1: return e
    k = WITHIN.get(e)
    if k and k[1] != NONE and b.ask([(*k, ACC, 'GetState', '', ())], .5)[0]: return k
    if c := by_its_box(e, b): WITHIN[e] = c; return c
    ks = in_sight(e, (0, 0), .6); return next((k for k, v in zip(ks, b.ask([(*k, ACC, 'GetState', '', ()) for k in ks], .6)) if v and bits(v[0]) >> FOCUSED & 1), e)
def the_one(ks, b):  # in Qt many say that they have the cursor: the text that has it, every button and box that hands it on to that text, the current tab of every row and the current line of every list. A text comes first; a tab or a line counts when its row or its list says so too
    r = b.ask([q for k in ks for q in ((*k, ACC, 'GetRole', '', ()), get(k, ACC, 'Parent'))], .5); best = []
    for i, (k, role, up_) in enumerate(zip(ks, r[::2], r[1::2])):
        role = role[0] if role else 0
        if role in (32, 37, 56, 91) and up_ and (q := b.ask([(*up_[0], ACC, 'GetState', '', ())], .5)[0]) and not bits(q[0]) >> FOCUSED & 1: continue
        best.append((4 if role in (40, 60, 61, 79) else 2 if role in (7, 43, 62) else 1 if role in (20, 38, 39, 85) else 3, i, k))
    return max(best)[2] if best else None
def office(h): return bool(s := win(h)) and s.app.startswith(('libreoffice', 'soffice'))
def still(e, h, b):  # LibreOffice goes on calling a line focused that the cursor has left for another box of the same slide. The box that is selected now holds the right one
    if not office(h): return e
    kids = lambda x: [tuple(k) for k in (b.ask([(*x, ACC, 'GetChildren', '', ())], .5)[0] or [[]])[0] if k[1] != NONE]; on = lambda ks, bit: [k for k, v in zip(ks, b.ask([(*k, ACC, 'GetState', '', ()) for k in ks], .5)) if v and bits(v[0]) >> bit & 1]
    role, up_ = b.ask([(*e, ACC, 'GetRole', '', ()), get(e, ACC, 'Parent')], .5)
    if not role or role[0] != 73 or not up_ or up_[0][1] == NONE: return e
    p = tuple(up_[0]); role, up_ = b.ask([(*p, ACC, 'GetRole', '', ()), get(p, ACC, 'Parent')], .5)
    if not role or role[0] != 39 or not up_ or up_[0][1] == NONE or on([p], SELECTED): return e
    return next((k for q in on(kids(tuple(up_[0])), SELECTED) for k in on(kids(q), FOCUSED)), e)
def focused():  # (the control with the cursor, its window). As the programs have told, and otherwise the way down from the window in front, along what can be seen
    h = front(); e = next(iter(tops(h)), None) if h else None
    if not e: return None, h
    qt = kit(h) == 'Qt'
    told_by('state-changed:focused', 'active-descendant-changed')
    with line_open() as b:
        f, level, end, box_, mine = FOCUS[0], [e], time.monotonic() + .8, None, []; item = lambda r: bool(r) and (r[0] == 6 or r[0] in (43, 62) and office(h))  # a file in GNOME's older Files goes on saying that it has the cursor when that is in the field for its new name, and so does a button in LibreOffice's bars that was clicked, though the text has kept it
        if f and f[0] == e[0] and (r := b.ask([(*f, ACC, 'GetState', '', ()), (*f, ACC, 'GetRole', '', ())], .5))[0] and state_of(f, r[0][0]) >> FOCUSED & 1 and state_of(f, r[0][0]) >> SHOWING & 1 and not (f == e) and (not qt or r[1] and r[1][0] in (40, 60, 61, 79)):
            if not item(r[1]) or r[1][0] != 6 and not in_bar(f): FOCUS[0] = f = still(f, h, b); return cursor_in(f, bits(r[0][0]), b), h  # one that stands in no bar has it: a closed list tells itself as a button, and the page goes on saying that it has the cursor
            mine.append(f)
        while level and time.monotonic() < end:
            r = b.ask([q for k in level[:1500] for q in ((*k, ACC, 'GetState', '', ()), get(k, ACC, 'ChildCount'))], 1); go = []
            for k, s, n in zip(level, r[::2], r[1::2]):
                s = state_of(k, s[0]) if s else 0
                if s >> FOCUSED & 1 and k != e:
                    if qt or item(b.ask([(*k, ACC, 'GetRole', '', ())], .5)[0]): mine.append(k)
                    elif not n or not 0 < n[0] <= SOME: FOCUS[0] = k = still(k, h, b); return cursor_in(k, s, b), h
                    else: box_ = k; go = [k]; break  # it has the cursor, or something in it
                if s >> SHOWING & 1 and n and 0 < n[0] <= SOME: go.append(k)
            level = [tuple(x) for v in b.ask([(*k, ACC, 'GetChildren', '', ()) for k in go], 1) if v for x in v[0] if x[1] != NONE]
        if mine and (box_ := the_one(mine, b)): s = b.ask([(*box_, ACC, 'GetState', '', ())], .5)[0]; FOCUS[0] = box_; return cursor_in(box_, bits(s[0]) if s else 0, b), h
        if box_: FOCUS[0] = box_
    return box_, h
IN_LINE, CELLS = (27, 88, 113, 116, 119, 120, 124, 125, 126, 127), (10, 47, 56, 57, 58)  # a picture, a link, a formula, words, what stands raised: the line goes on after it
def all_text(e, most=200000, secs=3):  # with what lies in it, as a browser would copy it: a line for each paragraph, a tab between the cells of a row. A page writes one sign wherever something lies in its text. None: there is none
    level, said, under, end = [e], {}, {}, time.monotonic() + secs
    while level and len(said) < 50000 and (left := end - time.monotonic()) > 0:
        try:
            r = ask([q for k in level for q in ((*k, ACC, 'GetRole', '', ()), (*k, TEXT, 'GetText', 'ii', (0, -1)), get(k, ACC, 'ChildCount'), (*k, ACC, 'GetAttributes', '', ()))], left)
            for k, a, b, c in zip(level, r[::4], r[1::4], r[3::4]): a, c = a and a[0], dict(c[0] if c else ()); said[k] = 0 if a == 116 and 'tag' in c else a, b[0] if b and a != 40 else '', c.get('display') or ('inline' if a in IN_LINE else 'table-cell' if a in CELLS else '')  # a browser says itself how it has laid out each part. Chrome calls <code> plain words too, and they have no tag
            level = [k for k, n in zip(level, r[2::4]) if n and 0 < n[0] <= 5000 and said[k][0] not in (11, 40) and (not said[k][1] or '\ufffc' in said[k][1])]; r = ask([(*k, ACC, 'GetChildren', '', ()) for k in level], left)
        except TimeoutError:
            if not said: raise
            break
        for k, c in zip(level, r): under[k] = [x for x in map(tuple, c[0] if c else ()) if x[1] != NONE and x not in said]
        level = [*dict.fromkeys(x for k in level for x in under[k])]
    def put(x): _, t, how = said.get(x, (0, '', '')); return t if how == 'inline' else f' {t} ' if how.startswith('inline') else t.strip() + '\t' if how == 'table-cell' else f'\n{t}\n'
    for k in reversed(said):  # the deepest first
        a, t, how = said[k]; ks = under.get(k, ()); p = iter(ks if not t or t.count('\ufffc') == len(ks) else [x for x in ks if x in said and said[x][0] != 116])  # Chrome counts its plain words among them, though no sign stands for them
        said[k] = a, re.sub('\ufffc', lambda m: put(next(p, None)), t or '\ufffc' * len(ks)), how
    return re.sub(r'[ \t]*\n(?:[ \t]*\n)*', '\n', said[e][1]).strip('\n').rstrip()[:most] or None
def text(e, most=200000):  # all the text in it. None: it has none, or keeps it to itself
    r = ask([(*e, ACC, 'GetRole', '', ()), (*e, ACC, 'GetInterfaces', '', ()), get(e, TEXT, 'CharacterCount'), get(e, ACC, 'ChildCount')])
    if not r[0] or r[0][0] == 40: return None
    if r[0][0] == 11 and of_qt(e): return (ask([get(e, ACC, 'Name')])[0] or [None])[0]  # it goes by the name of what is chosen or typed there
    if r[0][0] in (31, 98) and r[1] and SEL in r[1][0]:  # of a list what is chosen in it
        n = ask([get(e, SEL, 'NSelectedChildren')])[0]; k = [x[0] for x in ask([(*e, SEL, 'GetSelectedChild', 'i', (i,)) for i in range(min(n[0], 50) if n else 0)]) if x and x[0][1] != NONE]; return ', '.join(x[0] for x in ask([get(tuple(x), ACC, 'Name') for x in k]) if x)
    if not r[1] or TEXT not in r[1][0]:  # a page of paragraphs, each of them a text of its own
        if r[0][0] not in (82, 92, 93, 94, 95, 73, 85, 39) or not r[3]: return None
        k = [tuple(x) for x in (ask([(*e, ACC, 'GetChildren', '', ())])[0] or [[]])[0] if x[1] != NONE][:3000]; p = ask([(*x, TEXT, 'GetText', 'ii', (0, -1)) for x in k], 3); p = [q[0] if q else all_text(x) for x, q in zip(k, p)]; return '\n'.join(x for x in p if x is not None)[:most] if any(x is not None for x in p) else None
    v = ask([(*e, TEXT, 'GetText', 'ii', (0, min(r[2][0], most) if r[2] and r[2][0] >= 0 else -1))], 3)[0]; t = v[0] if v else None
    if t and '\ufffc' in t and r[3] and r[3][0] and r[0][0] != 11: t = all_text(e, most) or t
    if t and r[0][0] == 11 and not t.strip('\ufffc'): return None  # a list of Chrome: one sign for each entry
    if not t and VAL in r[1][0] and (n := ask([get(e, VAL, 'CurrentValue')])[0]): return str(int(n[0])) if n[0] == int(n[0]) else repr(round(n[0], 6))  # a slider of a page
    return t
def pressed(c, secs=2.0):  # Qt answers only when the window that has come up from it is closed again. It was pressed, then, and nobody waits for more
    had = {s.h for s in stack()}; end = time.monotonic() + secs; well = lambda r: r is not None and (not r or r[0] is not False)
    with line_open() as b:
        try: return well(b.ask([c], .1)[0])
        except TimeoutError: mine = b.n
        while time.monotonic() < end:
            if any(s.h not in had and s.kind != 'hint' for s in stack()): return True
            try: kind, to, _, _, _, k, body = b.next(time.monotonic() + .03)
            except TimeoutError: continue
            if to == mine: return kind == 2 and well(unpack(k, body) if k else [])
    raise TimeoutError
def act(e, what, value=None):  # False: that control cannot do this
    does = lambda c: (r := ask([c], 2)[0]) is not None and (not r or r[0] is not False)
    if what == 'focus': return does((*e, COMP, 'GrabFocus', '', ()))
    if what == 'show': return does((*e, COMP, 'ScrollTo', 'u', (6,))) or gtk4(e) and unroll(e) or does((*e, COMP, 'GrabFocus', '', ()))  # GTK 3 knows only the last: what gets the cursor is brought into sight
    if what == 'set':
        if re.match(r'[~/].*/.', value) and for_name() == e: return False  # it would show the path and refuse it: whoever types it there goes to its folder first (insert)
        try: v = float(value)
        except ValueError: v = None
        if v is not None and ask([get(e, VAL, 'CurrentValue')])[0]:  # a number is more than what is written there: a field of GTK would show the new one and go on working with the old one
            end = time.time() + .5; did = does((*e, PROPS, 'Set', 'ssv', (VAL, 'CurrentValue', ('d', v))))
            while did and time.time() < end:  # a browser tells the new one a moment later
                if (r := ask([get(e, VAL, 'CurrentValue')])[0]) and abs(r[0] - v) < 1e-6: return True
                time.sleep(.01)
        return does((*e, EDIT_, 'SetTextContents', 's', (value,)))
    if what == 'back': return False  # a list that has slid sideways: only the wheel brings it back
    if what == 'select':
        if value is not None: return False
        up_ = parent(e); i, st = ask([(*e, ACC, 'GetIndexInParent', '', ()), (*up_, ACC, 'GetState', '', ())]) if up_ else (None, None)
        if st and bits(st[0]) >> MANY & 1: does((*up_, SEL, 'ClearSelection', '', ()))  # else it is added to what was chosen before
        return bool(up_ and i) and does((*up_, SEL, 'SelectChild', 'i', (i[0],)))
    names = [x[0] if x else '' for x in ask([(*e, ACT, 'GetName', 'i', (i,)) for i in range(min(8, (ask([get(e, ACT, 'NActions')])[0] or [0])[0]))])]
    want = {'press': ('click', 'press', 'activate', 'jump', 'toggle', 'open', 'select', 'check', 'uncheck', 'dodefault', 'invoke'), 'expand': ('expand or contract', 'expand', 'open', 'press', 'showmenu'), 'collapse': ('expand or contract', 'collapse', 'close', 'press')}[what]
    i = next((names.index(n) for w in want for n in names if n.lower().replace('_', ' ') == w), next((i for i, n in enumerate(names) if what == 'press' and n.lower() != 'setfocus'), None)); return i is not None and pressed((*e, ACT, 'DoAction', 'i', (i,)))
def in_bar(e, h=0):  # does this field stand in a bar with tools? What LibreOffice gets from GTK hangs below the window itself, not below its bar: there it is every one beside the page
    beside = bool(h and office(h) and page(h))
    for _ in range(12 if beside else 5):
        if not (e := parent(e)): return False
        r = (ask([(*e, ACC, 'GetRole', '', ())])[0] or [0])[0]
        if r == 63: return True
        if beside and r in (23, *PAGES): return r == 23
    return False
def in_line():  # is the cursor in a field to write in, and is that drawn already? None when nobody tells where it is
    f = focused(); r = ask([(*f[0], ACC, 'GetState', '', ())], .3)[0] if f and f[0] else None; s = state_of(f[0], r[0]) if r else 0; return bool(s >> EDITABLE & 1 and s >> SHOWING & 1) if s else None
HOLDS = {2, 16, 19, 20, 22, 23, 39, 69}  # a dialog, a panel: what only holds other things
def inwards(h, most, through):  # the controls of a window, one level after the other, through all that only holds others: (control, role, states, whether it lies in a split pane)
    lev = [(e, False) for e in tops(h, .3)]
    for _ in range(most):
        r = ask([c for e, _ in lev for c in ((*e, ACC, 'GetRole', '', ()), (*e, ACC, 'GetState', '', ()))], .3); into = []
        for (e, split), role, st in zip(lev, r[::2], r[1::2]):
            if role: yield e, role[0], bits(st[0]) if st else 0, split
            if role and role[0] in through: into.append((e, split or role[0] == 53))
        lev = [(tuple(k), split) for (_, split), ks in zip(into, ask([(*e, ACC, 'GetChildren', '', ()) for e, _ in into], .3)) if ks for k in ks[0]][:200]
PAGES = 82, 92, 93, 94, 95  # what calls itself a document
def page(h):  # LibreOffice: its page, the largest thing in it that calls itself a document
    its = [(b[2] * b[3], e) for e, role, s, _ in inwards(h, 9, HOLDS | {46, 49}) if role in PAGES and s >> SHOWING & 1 and (b := box(e, shift(h)))]; return max(its, default=(0, None))[1]
def list_keeps(h):  # has a closed list beside the page the keys? In LibreOffice under GTK it keeps them after a choice, and takes ctrl+s for an S: it chooses the next entry that begins with it, and nothing is saved
    e, w = focused() if office(h) else (None, None); return bool(e and w == h and (ask([(*e, ACC, 'GetRole', '', ())], .3)[0] or [0])[0] == 62 and page(h))
def ripe(h):  # is the button switched on that the return key presses in this window? None where nobody tells of one, and where return begins a new line
    if kit(h) not in ('gtk', 'Qt'): return None
    f = focused()
    if f and f[0] and (st := ask([(*f[0], ACC, 'GetState', '', ())], .3)[0]) and bits(st[0]) >> MULTILINE & 1: return None
    return next((bool(s >> SENSITIVE & 1) for _, role, s, _ in inwards(h, 6, HOLDS) if role == 43 and s >> DEFAULT & 1), None)
def for_name():  # the field for a name in the window through which all programs save since GNOME 47, that of GNOME's Files: it takes no path. The one for a path lies above the files, this one below them
    e, h = focused(); s = e and win(h); b = s and s.app == 'nautilus' and s.kind == 'dialog' and in_line() and box(e, shift(h)); return e if b and b[1] > s.y + s.t / 2 else None
def to_files(h):  # GTK 2's window for opening begins with what was used last: no path can be typed there, and the cursor is among the places. From the other one of its two lists, the files, a / leads back
    if kit(h) != 'GAIL' or getattr(win(h), 'kind', '') != 'dialog': return False
    t = [e for e, role, s, split in inwards(h, 11, HOLDS | {49, 53}) if role == 55 and split and s >> SHOWING & 1]; return len(t) == 2 and act(t[1], 'focus')
def insert(e, words): n = ask([get(e, TEXT, 'CaretOffset')])[0]; return bool(n) and bool((ask([(*e, EDIT_, 'InsertText', 'isi', (n[0], words, len(words.encode())))])[0] or [False])[0])
def caret(e, to=None):  # (how long the text is, where the cursor stands in it), or puts it to another place
    if to is not None: return ask([(*e, TEXT, 'SetCaretOffset', 'i', (to,))])[0]
    r = ask([get(e, TEXT, 'CharacterCount'), get(e, TEXT, 'CaretOffset')]); return (r[0][0], r[1][0]) if r[0] and r[1] else None
def marks(e, a, z): r = ask([(*e, TEXT, 'GetNSelections', '', ())])[0]; c = (*e, TEXT, 'SetSelection', 'iii', (0, a, z)) if r and r[0] else (*e, TEXT, 'AddSelection', 'ii', (a, z)); v = ask([c])[0]; return bool(v and v[0])
def marked(e): r = ask([(*e, TEXT, 'GetSelection', 'i', (0,))])[0]; return (r[0], r[1]) if r and len(r) > 1 and r[0] != r[1] else None  # from where to where a text is marked
def cell(e, where=None, down=0, right=0):  # (row, column) of a cell, or what another one of its table holds
    t, i = parent(e), ask([(*e, ACC, 'GetIndexInParent', '', ())])[0]
    if not t or not i: return None
    r = ask([(*t, TAB, 'GetRowAtIndex', 'i', (i[0],)), (*t, TAB, 'GetColumnAtIndex', 'i', (i[0],))])
    if not r[0] or not r[1]: return None
    if where == 'where': return r[0][0], r[1][0]
    a, b = where or (r[0][0] + down, r[1][0] + right); k = ask([(*t, TAB, 'GetAccessibleAt', 'ii', (a, b))])[0]
    if not k or k[0][1] == NONE: return None
    v = ask([(*k[0], TEXT, 'GetText', 'ii', (0, -1)), get(tuple(k[0]), ACC, 'Name')]); return v[0][0] if v[0] else v[1][0] if v[1] else ''
def keep():  # keeps what is on the clipboard after pc has ended
    import base64, json; k = keeper(); k.lay({a: base64.b64decode(b) for a, b in json.loads(sys.stdin.read()).items()}); t = time.time()
    while k.has and time.time() - t < 86400: time.sleep(.5)
if WAYLAND and __name__ != '__main__' and sys.argv[1:] != ['keep']:
    if 'org.kde.KWin' in names_on(): import pc_kde as WAY
    else: import pc_gnome as WAY
    WAY.take_over()
if __name__ == '__main__': keep()
