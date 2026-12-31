"""The lowest layer of pc on the Mac: windows, mouse, keys and pictures through CoreGraphics, controls through the accessibility interface, the clipboard and the text reader (Vision) through Objective-C. Plain ctypes, no packages.
pc_hands_else.py and pc_eyes_else.py stand on it, and on pc_linux.py, which has the same words:

  stack(), win(h), front(), under(x, y)           windows, from the top down. h is a number
  bring(h), shut(h), place(h, ..), show(h, how)   and what is done with them
  send(events), code(name), layout(sign)          mouse and keys: ('move', x, y) ('button', name, down) ('key', code, down) ('wheel', right, up) ('by', dx, dy)
  grab(x, y, w, t), picture(h)                    pictures as BGRX, one point of the screen is one point of the picture
  tops(h), look(elements), parent(e), at(x, y)    controls
  board(), lay(things)                            the clipboard

A person has to allow it once, for the program that pc is started from (System Settings, Privacy & Security): Accessibility, and Screen & System Audio Recording. missing() says which one is lacking.
Whoever adds to this file: the calls for keyboard layouts (TIS) end the process when they come from any but its first thread."""
import ctypes as C, functools, glob, json, os, re, select, shlex, struct, subprocess, sys, tempfile, threading, time
NAME = 'mac'; MOD = 'cmd'; DPI = 96  # controls are as many points large here as they are on a screen of 96 points to the inch
PTR, INT, UINT, LONG, ULONG, REAL, BOOL = C.c_void_p, C.c_int, C.c_uint32, C.c_long, C.c_ulong, C.c_double, C.c_bool; byref = C.byref
def lib(n, private=False): return C.CDLL(f'/System/Library/{"Private" * private}Frameworks/{n}.framework/{n}')
CF, AX, CG, HI, SL, OBJ, SYS = lib('CoreFoundation'), lib('ApplicationServices'), lib('CoreGraphics'), lib('Carbon'), lib('SkyLight', True), C.CDLL('/usr/lib/libobjc.A.dylib'), C.CDLL('/usr/lib/libSystem.B.dylib')
def sleep(secs, was=time.sleep):  # macOS wakes many sleepers at once: 12 ms become 18, and up to 60 in what the system itself has started. It keeps to the time only with a timer that is called strict
    if not 1e-6 < secs < 2: return was(secs)
    try: k = select.kqueue()
    except OSError: return was(secs)
    try: k.control([select.kevent(1, select.KQ_FILTER_TIMER, select.KQ_EV_ADD | select.KQ_EV_ONESHOT, 0x22, round(secs * 1e6))], 0); k.control(None, 1)  # NOTE_CRITICAL | NOTE_USECONDS
    finally: k.close()
time.sleep = sleep  # for all of pc
class Point(C.Structure): _fields_ = [('x', REAL), ('y', REAL)]
class Size(C.Structure): _fields_ = [('w', REAL), ('h', REAL)]
class Rect(C.Structure): _fields_ = [('x', REAL), ('y', REAL), ('w', REAL), ('h', REAL)]
class Span(C.Structure): _fields_ = [('at', LONG), ('n', LONG)]
def sig(f, r, *a): f.restype = r; f.argtypes = a
for f, r, *a in ((CF.CFRelease, None, PTR), (CF.CFRetain, PTR, PTR), (CF.CFHash, ULONG, PTR), (CF.CFEqual, C.c_ubyte, PTR, PTR), (CF.CFGetTypeID, ULONG, PTR), (CF.CFStringGetLength, LONG, PTR), (CF.CFStringGetCharacters, None, PTR, Span, PTR), (CF.CFStringCreateWithCharacters, PTR, PTR, PTR, LONG), (CF.CFNumberIsFloatType, C.c_ubyte, PTR), (CF.CFNumberGetValue, C.c_ubyte, PTR, LONG, PTR),
        (CF.CFNumberCreate, PTR, PTR, LONG, PTR), (CF.CFBooleanGetValue, C.c_ubyte, PTR), (CF.CFArrayGetCount, LONG, PTR), (CF.CFArrayGetValueAtIndex, PTR, PTR, LONG), (CF.CFArrayGetValues, None, PTR, Span, PTR), (CF.CFArrayCreate, PTR, PTR, PTR, LONG, PTR), (CF.CFDictionaryGetValue, PTR, PTR, PTR), (CF.CFDictionaryGetCount, LONG, PTR), (CF.CFDictionaryGetKeysAndValues, None, PTR, PTR, PTR), (CF.CFURLGetString, PTR, PTR), (CF.CFURLCreateFilePathURL, PTR, PTR, PTR, PTR), (CF.CFURLCopyFileSystemPath, PTR, PTR, LONG), (CF.CFAttributedStringGetString, PTR, PTR),
        (CF.CFDateGetAbsoluteTime, REAL, PTR), (CF.CFDateCreate, PTR, PTR, REAL), (CF.CFDataGetLength, LONG, PTR), (CF.CFDataGetBytePtr, PTR, PTR), (CF.CFDataCreate, PTR, PTR, C.c_char_p, LONG), (CF.CFPreferencesCopyAppValue, PTR, PTR, PTR), (CF.CFPreferencesAppSynchronize, C.c_ubyte, PTR), (CF.CFMachPortCreateRunLoopSource, PTR, PTR, PTR, LONG), (CF.CFRunLoopGetCurrent, PTR), (CF.CFRunLoopAddSource, None, PTR, PTR, PTR), (CF.CFRunLoopRunInMode, INT, PTR, REAL, C.c_ubyte), (CF.CFMachPortInvalidate, None, PTR),
        (AX.AXUIElementCreateApplication, PTR, INT), (AX.AXUIElementCreateSystemWide, PTR), (AX.AXUIElementCopyAttributeValue, INT, PTR, PTR, PTR), (AX.AXUIElementCopyMultipleAttributeValues, INT, PTR, PTR, UINT, PTR), (AX.AXUIElementCopyParameterizedAttributeValue, INT, PTR, PTR, PTR, PTR), (AX.AXUIElementSetAttributeValue, INT, PTR, PTR, PTR), (AX.AXUIElementIsAttributeSettable, INT, PTR, PTR, PTR), (AX.AXUIElementCopyActionNames, INT, PTR, PTR), (AX.AXUIElementCopyAttributeNames, INT, PTR, PTR),
        (AX.AXUIElementPerformAction, INT, PTR, PTR), (AX.AXUIElementCopyElementAtPosition, INT, PTR, C.c_float, C.c_float, PTR), (AX.AXUIElementSetMessagingTimeout, INT, PTR, C.c_float), (AX.AXUIElementGetPid, INT, PTR, PTR), (AX._AXUIElementGetWindow, INT, PTR, PTR), (AX.AXValueGetType, UINT, PTR), (AX.AXValueGetValue, C.c_ubyte, PTR, UINT, PTR), (AX.AXValueCreate, PTR, UINT, PTR), (AX.AXIsProcessTrusted, C.c_ubyte), (AX.AXIsProcessTrustedWithOptions, C.c_ubyte, PTR), (AX.GetProcessPID, INT, PTR, PTR), (AX.GetProcessForPID, INT, INT, PTR),
        (CG.CGWindowListCreate, PTR, UINT, UINT), (CG.CGWindowListCopyWindowInfo, PTR, UINT, UINT), (CG.CGWindowListCreateDescriptionFromArray, PTR, PTR), (CG.CGRectMakeWithDictionaryRepresentation, C.c_ubyte, PTR, PTR), (CG.CGMainDisplayID, UINT), (CG.CGDisplayBounds, Rect, UINT), (CG.CGGetActiveDisplayList, INT, UINT, PTR, PTR), (CG.CGSessionCopyCurrentDictionary, PTR), (CG.CGImageGetWidth, ULONG, PTR), (CG.CGImageGetHeight, ULONG, PTR), (CG.CGImageGetColorSpace, PTR, PTR), (CG.CGImageRelease, None, PTR),
        (CG.CGColorSpaceCreateDeviceRGB, PTR), (CG.CGColorSpaceCreateDeviceGray, PTR), (CG.CGBitmapContextCreate, PTR, PTR, ULONG, ULONG, ULONG, ULONG, PTR, UINT), (CG.CGBitmapContextCreateImage, PTR, PTR), (CG.CGContextDrawImage, None, PTR, Rect, PTR), (CG.CGContextRelease, None, PTR), (CG.CGEventSourceCreate, PTR, INT), (CG.CGEventSourceSetLocalEventsSuppressionInterval, None, PTR, REAL), (CG.CGEventSourceKeyState, C.c_ubyte, INT, C.c_uint16), (CG.CGEventSourceFlagsState, C.c_uint64, INT),
        (CG.CGEventSourceSecondsSinceLastEventType, REAL, INT, UINT), (CG.CGEventCreate, PTR, PTR), (CG.CGEventGetLocation, Point, PTR), (CG.CGEventCreateMouseEvent, PTR, PTR, UINT, Point, UINT), (CG.CGEventCreateKeyboardEvent, PTR, PTR, C.c_uint16, C.c_ubyte), (CG.CGEventCreateScrollWheelEvent2, PTR, PTR, UINT, UINT, INT, INT, INT), (CG.CGEventKeyboardSetUnicodeString, None, PTR, ULONG, PTR), (CG.CGEventGetFlags, C.c_uint64, PTR), (CG.CGEventSetFlags, None, PTR, C.c_uint64), (CG.CGEventPost, None, UINT, PTR),
        (CG.CGEventSetIntegerValueField, None, PTR, UINT, C.c_int64), (CG.CGEventGetIntegerValueField, C.c_int64, PTR, UINT), (CG.CGEventTapCreate, PTR, UINT, UINT, UINT, C.c_uint64, PTR, PTR), (SL._SLPSGetFrontProcess, INT, PTR), (SL._SLPSSetFrontProcessWithOptions, INT, PTR, UINT, UINT), (SL.SLSMainConnectionID, INT), (HI.TISCopyCurrentKeyboardLayoutInputSource, PTR), (HI.TISCopyCurrentKeyboardInputSource, PTR), (HI.TISCopyCurrentASCIICapableKeyboardLayoutInputSource, PTR), (HI.TISCreateInputSourceList, PTR, PTR, C.c_ubyte), (HI.TISSelectInputSource, INT, PTR), (HI.TISGetInputSourceProperty, PTR, PTR, PTR), (HI.LMGetKbdType, C.c_ubyte),
        (HI.UCKeyTranslate, INT, PTR, C.c_uint16, C.c_uint16, UINT, UINT, UINT, PTR, ULONG, PTR, PTR), (OBJ.sel_registerName, PTR, C.c_char_p), (OBJ.objc_getClass, PTR, C.c_char_p), (OBJ.objc_autoreleasePoolPush, PTR), (OBJ.objc_autoreleasePoolPop, None, PTR), (SYS.proc_listallpids, INT, PTR, INT), (SYS.proc_pidinfo, INT, INT, INT, C.c_uint64, PTR, INT), (SYS.proc_pidfdinfo, INT, INT, INT, INT, PTR, INT), (SYS.proc_pidpath, INT, INT, PTR, UINT), (SYS.proc_pid_rusage, INT, INT, INT, PTR), (SYS.sysctl, INT, PTR, UINT, PTR, PTR, PTR, ULONG)): sig(f, r, *a)
PHOTO = getattr(CG, 'CGWindowListCreateImage', None); PHOTO and sig(PHOTO, PTR, Rect, UINT, UINT, UINT)

# ---- what the system hands over, as things of Python
@functools.lru_cache(4096)
def cs(s): b = s.encode('utf-16-le'); return CF.CFStringCreateWithCharacters(None, b, len(b) // 2)  # a name of the system. Kept for good
def const(l, n): return PTR.in_dll(l, n).value
def string(p): n = CF.CFStringGetLength(p); b = (C.c_uint16 * n)(); CF.CFStringGetCharacters(p, Span(0, n), b); return bytes(b).decode('utf-16-le', 'replace')
def number_of(p):
    if CF.CFNumberIsFloatType(p): d = REAL(); CF.CFNumberGetValue(p, 13, byref(d)); return d.value if abs(d.value) < float('inf') else None  # Firefox says "not a number" where nothing is known
    i = C.c_int64(); CF.CFNumberGetValue(p, 4, byref(i)); return i.value
def items(p): n = CF.CFArrayGetCount(p); b = (PTR * n)(); n and CF.CFArrayGetValues(p, Span(0, n), b); return b[:]
def pairs(p): n = CF.CFDictionaryGetCount(p); a, b = (PTR * n)(), (PTR * n)(); n and CF.CFDictionaryGetKeysAndValues(p, a, b); return zip(a[:], b[:])
def shaped(p):  # a place, a size, a stretch of text
    k = AX.AXValueGetType(p); t = {1: Point, 2: Size, 3: Rect, 4: Span}.get(k)
    if not t: return None  # 5: a mistake, in the place of an answer
    v = t(); AX.AXValueGetValue(p, k, byref(v)); v = tuple(getattr(v, n) for n, _ in t._fields_); return v if all(n - n == 0 for n in v) else None  # the settings of macOS 26 say of something that it lies at infinity
class El:  # one control. Two of them are the same when the system says so
    __slots__ = ('p', 'n')
    def __init__(s, p): s.p = CF.CFRetain(p); s.n = CF.CFHash(p)
    def __del__(s, free=CF.CFRelease): free(s.p)
    def __hash__(s): return s.n
    def __eq__(s, o): return isinstance(o, El) and (s.p == o.p or s.n == o.n and bool(CF.CFEqual(s.p, o.p)))
    _as_parameter_ = property(lambda s: s.p)
class Day(float):  # a moment, in seconds since 1970
    def __str__(s): t = time.localtime(s); return time.strftime('%Y-%m-%d' if not (t.tm_hour or t.tm_min) else '%Y-%m-%d %H:%M', t)
TYPES = {CF.CFStringGetTypeID(): string, CF.CFNumberGetTypeID(): number_of, CF.CFBooleanGetTypeID(): lambda p: bool(CF.CFBooleanGetValue(p)), CF.CFArrayGetTypeID(): lambda p: [py(x) for x in items(p)], CF.CFDictionaryGetTypeID(): lambda p: {py(a): py(b) for a, b in pairs(p)}, CF.CFURLGetTypeID(): lambda p: string(CF.CFURLGetString(p)), CF.CFAttributedStringGetTypeID(): lambda p: string(CF.CFAttributedStringGetString(p)),
         CF.CFDateGetTypeID(): lambda p: Day(CF.CFDateGetAbsoluteTime(p) + 978307200), CF.CFDataGetTypeID(): lambda p: C.string_at(CF.CFDataGetBytePtr(p), CF.CFDataGetLength(p)), AX.AXUIElementGetTypeID(): El, AX.AXValueGetTypeID(): shaped}
def py(p): f = TYPES.get(CF.CFGetTypeID(p)) if p else None; return f(p) if f else None
def take(p):  # and what was handed over is given back
    try: return py(p)
    finally: p and CF.CFRelease(p)
KEEPS = C.addressof(C.c_char.in_dll(CF, 'kCFTypeArrayCallBacks')); YES, NO = const(CF, 'kCFBooleanTrue'), const(CF, 'kCFBooleanFalse')
sig(CF.CFBundleGetMainBundle, PTR); sig(CF.CFBundleGetInfoDictionary, PTR, PTR); sig(CF.CFDictionarySetValue, None, PTR, PTR, PTR)
CF.CFDictionarySetValue(CF.CFBundleGetInfoDictionary(CF.CFBundleGetMainBundle()), cs('LSUIElement'), YES)  # before the first question about windows: the system would take this process for a program and let the rocket of Python jump in the Dock
def cf(v):  # the other way. Whoever asks lets go of it
    if isinstance(v, bool): return CF.CFRetain(YES if v else NO)
    if isinstance(v, El): return CF.CFRetain(v)
    if isinstance(v, Day): return CF.CFDateCreate(None, v - 978307200)
    if isinstance(v, int): return CF.CFNumberCreate(None, 4, byref(C.c_int64(v)))
    if isinstance(v, float): return CF.CFNumberCreate(None, 13, byref(REAL(v)))
    if isinstance(v, bytes): return CF.CFDataCreate(None, v, len(v))
    if isinstance(v, (Point, Size, Rect, Span)): return AX.AXValueCreate({Point: 1, Size: 2, Rect: 3, Span: 4}[type(v)], byref(v))
    if isinstance(v, (list, tuple)): p = [cf(x) for x in v]; a = CF.CFArrayCreate(None, (PTR * len(p))(*p), len(p), KEEPS); [CF.CFRelease(x) for x in p]; return a
    b = str(v).encode('utf-16-le', 'surrogatepass'); return CF.CFStringCreateWithCharacters(None, b, len(b) // 2)
def pref(key, app): CF.CFPreferencesAppSynchronize(cs(app)); return take(CF.CFPreferencesCopyAppValue(cs(key), cs(app)))
SEL = functools.lru_cache(None)(lambda n: OBJ.sel_registerName(n.encode())); CALLS = {}
def msg(o, name, *a, r=PTR, t=None):  # [o name: a ..]
    o = OBJ.objc_getClass(o.encode()) if isinstance(o, str) else o
    if not o: return None
    t = t or (PTR,) * len(a); f = CALLS.get((r, t))
    if not f: how = 'objc_msgSend_stret' if os.uname().machine == 'x86_64' and isinstance(r, type) and issubclass(r, C.Structure) and C.sizeof(r) > 16 else 'objc_msgSend'; f = CALLS[r, t] = C.CFUNCTYPE(r, PTR, PTR, *t)((how, OBJ))
    return f(o, SEL(name), *a)
class pool:  # what Objective-C makes in passing is let go of at the end
    def __enter__(s): s.p = OBJ.objc_autoreleasePoolPush()
    def __exit__(s, *_): OBJ.objc_autoreleasePoolPop(s.p)
@functools.lru_cache(None)
def needs(n='AppKit'): return lib(n)

# ---- controls: how they are asked
ALL = AX.AXUIElementCreateSystemWide(); WAIT = [0.0]; GONE, SLOW_ = -25202, -25204
def patience(secs):  # how long a program may take for one answer
    secs = max(.05, secs)
    if abs(secs - WAIT[0]) > .2 * secs: WAIT[0] = secs; AX.AXUIElementSetMessagingTimeout(ALL, secs)
patience(1.0)
def in_time(r, t):
    if r == SLOW_ and time.monotonic() - t > .8 * WAIT[0]: raise TimeoutError
    return not r
def get(e, name): v = PTR(); t = time.monotonic(); r = AX.AXUIElementCopyAttributeValue(e, cs(name), byref(v)); return take(v.value) if in_time(r, t) and v.value else None
def got(e, name):  # the same for what is done with windows: whoever does not answer in time says nothing
    try: return get(e, name)
    except TimeoutError: return None
LISTS = {}
def several(e, names):  # many properties in one question
    if names not in LISTS: LISTS[names] = CF.CFArrayCreate(None, (PTR * len(names))(*map(cs, names)), len(names), KEEPS)
    v = PTR(); t = time.monotonic(); r = AX.AXUIElementCopyMultipleAttributeValues(e, LISTS[names], 0, byref(v)); return take(v.value) if in_time(r, t) and v.value else None
def file_of(e):  # the path of the file or folder for which an entry in a list of the Finder stands. In the view as a list the name in its first column tells it, in columns the name beside the picture
    kids = get(e, 'AXChildren') or []
    for q in (e, *[k for c in kids[:1] for k in get(c, 'AXChildren') or []], *kids[1:2]):
        v = PTR(); AX.AXUIElementCopyAttributeValue(q, cs('AXURL'), byref(v)); u = v.value and CF.CFGetTypeID(v) == CF.CFURLGetTypeID() and CF.CFURLCreateFilePathURL(None, v, None); p = u and CF.CFURLCopyFileSystemPath(u, 0); [CF.CFRelease(x) for x in (v.value, u) if x]
        if p: return take(p)
def about(e, name, v): q, a, t = cf(v), PTR(), time.monotonic(); r = AX.AXUIElementCopyParameterizedAttributeValue(e, cs(name), q, byref(a)); CF.CFRelease(q); return take(a.value) if in_time(r, t) and a.value else None
def put(e, name, v): q = cf(v); r = AX.AXUIElementSetAttributeValue(e, cs(name), q); CF.CFRelease(q); return r == 0
def can_put(e, name): b = C.c_ubyte(); return not AX.AXUIElementIsAttributeSettable(e, cs(name), byref(b)) and bool(b.value)
def actions(e): v = PTR(); return (take(v.value) or []) if not AX.AXUIElementCopyActionNames(e, byref(v)) and v.value else []
def truly_has(e, name): v = PTR(); return name in ((take(v.value) or []) if not AX.AXUIElementCopyAttributeNames(e, byref(v)) and v.value else [])  # does it truly have this property? Some answer with a no for what they do not have
def do(e, name):  # a list that opens answers only when it is shut again: then no answer is a yes
    t = time.monotonic(); r = AX.AXUIElementPerformAction(e, cs(name)); return r == 0 or r == SLOW_ and time.monotonic() - t > .8 * WAIT[0]
APPS = {}
def app(p):  # the program as a whole
    if p not in APPS: len(APPS) > 300 and APPS.clear(); q = AX.AXUIElementCreateApplication(p); APPS[p] = El(q); CF.CFRelease(q)
    return APPS[p]
def number_on(e): n = UINT(); return n.value if not AX._AXUIElementGetWindow(e, byref(n)) else 0  # the window a control lies in

# ---- windows
class Win:  # one window. KIND: window dialog tool menu hint dock desktop. SMALL: put away. BIG: as large as the screen. FIXED: its size cannot be changed. MODAL: what it belongs to takes nothing until it is answered
    __slots__ = 'h pid title cls app kind owner x y w t small big fixed modal outer'.split()
    box = property(lambda s: (s.x, s.y, s.w, s.t))
OTHER = {'google chrome': 'chrome', 'microsoft edge': 'msedge', 'brave browser': 'brave', 'visual studio code': 'code', 'visual studio code - insiders': 'code-insiders', 'microsoft word': 'winword', 'microsoft excel': 'excel', 'microsoft powerpoint': 'powerpnt', 'microsoft outlook': 'outlook', 'microsoft teams': 'teams'}  # as they are called on the other systems
def called(f): m = re.search(r'([^/]+)\.app/Contents/MacOS/[^/]+$', f); q = (m[1] if m else os.path.basename(f)).lower(); return OTHER.get(q, q)
KNOWN = []; STAYS = {}; KNOWN.append(STAYS)  # what a window never changes: its process, its class, its kind, whether its size is fixed, whether it wants an answer first, whether it hangs on another one
HEADS = {}; KNOWN.append(HEADS)  # a question of a Mac has no title: then it is called by its first line
TOPS = {}; KNOWN.append(TOPS); AGAIN = {}; KNOWN.append(AGAIN)  # a window -> the control that is the same window; and when to ask again for one that did not say
BARE = 1 << 40; EMPTY, CLOSED, SHOWN = {}, {}, set()  # a program that has no window at all, as Preview before it has a file: while it is in front its menu bar can be used, so it is told as a window as large as the screen, under the number of its process and this. Since when that is so; when pc closed a window of it; and which programs have shown one
def lonely(p):  # that window. None: the program is still starting, or its last window was closed on purpose
    now, t = time.monotonic(), EMPTY.get(p, 0)
    if t <= 0:
        if now < -t: return None
        try: patience(.25); m = get(app(p), 'AXMenuBar'); n = len(m and get(m, 'AXChildren') or ())
        except TimeoutError: n = 0
        t = EMPTY[p] = -now - .3 if n < 3 else now if now - CLOSED.get(p, -99) > 10 else float('inf')  # not ready yet, or one that only asks something: a little later once more
    if t < 0 or now - t < 3: return None
    f = file(p); m = re.search(r'([^/]+)\.app/', f); s = Win(); s.h = s.outer = BARE | p; s.pid, s.app, s.kind, s.owner, s.small, s.big, s.fixed, s.modal = p, called(f), 'window', 0, False, True, True, False; s.title = s.cls = m[1] if m else os.path.basename(f); s.x, s.y, s.w, s.t = screen(); return s
WALL = -2147483603; W_ = {k: cs('kCGWindow' + k) for k in ('Number', 'OwnerPID', 'OwnerName', 'Layer', 'Bounds', 'Name', 'IsOnscreen', 'Alpha')}
def ids(): a = CG.CGWindowListCreate(1, 0); v = tuple(items(a)) if a else (); a and CF.CFRelease(a); return v  # all that can be seen, from the top down. A tenth of a millisecond
def rows(a):  # (number, process, layer, box, title, can it be seen, how opaque, the name of its program)
    out = []
    for d in items(a) if a else []:
        g = lambda k: CF.CFDictionaryGetValue(d, W_[k]); r = Rect(); CG.CGRectMakeWithDictionaryRepresentation(g('Bounds'), byref(r)); out.append((py(g('Number')), py(g('OwnerPID')), py(g('Layer')), (int(r.x), int(r.y), int(r.w), int(r.h)), py(g('Name')) or '', bool(g('IsOnscreen')), py(g('Alpha')), py(g('OwnerName')) or ''))
    a and CF.CFRelease(a); return out
def told_of(p, secs=.4):  # which control is which window, for all windows of a program
    patience(secs); out = {}
    for w in get(app(p), 'AXWindows') or []:
        if n := number_on(w): TOPS[n] = out[n] = w
    return out
def same_window(h, p, box=None):  # the control that is this window. A sheet and a bubble are in no list: they are found by what lies in the middle of them
    if h in TOPS:
        try:
            if get(TOPS[h], 'AXRole'): return TOPS[h]
        except TimeoutError: return TOPS[h]
        TOPS.pop(h, None)  # it was closed and has come back under its old number: then another control is the same window
    if h >= BARE: return None
    try:
        if e := told_of(p).get(h): return e
        for w in {f for n in ('AXFocusedWindow', 'AXMainWindow') if (f := get(app(p), n))} | set(told_of(p).values()):
            for s in (w, *(get(w, 'AXSheets') or ()), *(k for k in get(w, 'AXChildren') or () if get(k, 'AXRole') in ('AXSheet', 'AXPopover', 'AXDrawer'))):
                if number_on(s) == h: TOPS[h] = s; return s
        if box and (e := hit(app(p), box[0] + box[2] // 2, box[1] + box[3] // 2)):
            for _ in range(40):
                if get(e, 'AXRole') in ('AXWindow', 'AXSheet', 'AXDrawer', 'AXPopover', 'AXMenu', 'AXHelpTag') and number_on(e) in (h, 0): TOPS[h] = e; return e
                if not (e := get(e, 'AXParent')): break
    except TimeoutError: pass
    return None
def lasting(h, p, layer, b, name, seen=True, name_=''):
    if k := STAYS.get(h): return k
    f = file(p); q = called(f) if f else name.lower(); kind, fixed, modal, sheet = {24: 'dock', 20: 'dock', 101: 'menu', WALL: 'desktop'}.get(layer, 'window'), False, False, False; sure = True
    if kind == 'desktop' and q != 'finder': kind = 'back'
    if kind == 'window':
        e = same_window(h, p, b if seen else None) if AGAIN.get(h, (0, 0))[1] < time.monotonic() else None
        if e:
            try:
                role, sub, modal = several(e, ('AXRole', 'AXSubrole', 'AXModal')) or (None,) * 3; sheet = role == 'AXSheet'; kind = 'dialog' if sheet or sub in ('AXDialog', 'AXSystemDialog') or modal is True else 'tool' if sub in ('AXFloatingWindow', 'AXSystemFloatingWindow') or role == 'AXPopover' else 'menu' if role == 'AXMenu' else 'hint' if role == 'AXHelpTag' else 'window' if sub == 'AXStandardWindow' or layer < 9 and name_like(e) and (sub != 'AXUnknown' or get(e, 'AXMain') is True or get(e, 'AXCloseButton') is not None) else 'tool'; fixed = not can_put(e, 'AXSize')
                if kind in ('dialog', 'window') and not (sheet or modal or name_ or get(e, 'AXTitle') or get(e, 'AXCloseButton') or buttons(e)) and keyed(p) not in (0, -1, h): kind = 'tool'; n = AGAIN.get(h, (0, 0))[0]; AGAIN[h] = n + 1, 0; sure = n > 30  # nothing to answer in it, and the keys go elsewhere: words to choose from, which Safari hangs under a field
                kind == 'dialog' and not name_ and HEADS.update({h: heading(e)})
            except TimeoutError: sure = False
        else:  # it says nothing of itself: not yet, or never, as many a game. When its program does tell of others, it is only a list of words that hangs under a field, whatever its title
            n, at_, *was = AGAIN.get(h, (0, 0)); sure = n > 6
            if at_ < time.monotonic(): was = ['window' if (name_ or b[2] > 200 and b[3] > 150) and not tells(p) else 'tool']; AGAIN[h] = n + 1, time.monotonic() + .1 * 2 ** n, *was
            kind = was[0]
    if len(STAYS) > 800: STAYS.clear()
    k = p, q, name, kind, fixed, modal is True, sheet
    if sure: STAYS[h] = k
    return k
def tells(p):  # of any window at all?
    try: return bool(told_of(p, .25))
    except TimeoutError: return False
def buttons(e, deep=2): return [n for k in get(e, 'AXChildren') or [] for n in ([get(k, 'AXTitle')] if get(k, 'AXRole') == 'AXButton' else buttons(k, deep - 1) if deep else []) if n]  # what they are called
def heading(e, deep=3):
    for k in (get(e, 'AXChildren') or [])[:20]:
        role = get(k, 'AXRole'); t = get(k, 'AXValue') if role == 'AXStaticText' else heading(k, deep - 1) if deep and role in ('AXGroup', 'AXScrollArea') else ''
        if isinstance(t, str) and t.strip(): return ' '.join(t.split())[:120]
    return ''
def name_like(e): return bool(get(e, 'AXTitle')) or get(e, 'AXCloseButton') is not None
DOCK = [0.0, None]
def dock_box(p):  # its window is as large as the screen. What can be seen of it is the list in it
    if time.monotonic() - DOCK[0] > 1:
        try: patience(.2); e = next(iter(get(app(p), 'AXChildren') or ()), None); v = e and several(e, ('AXPosition', 'AXSize')); DOCK[:] = time.monotonic(), v and v[0] and v[1] and tuple(int(q) for q in (*v[0], *v[1]))
        except TimeoutError: DOCK[0] = time.monotonic()
    return DOCK[1]
def describe(r, small=False):
    h, p, layer, b, title, seen, _, name = r; k = lasting(h, p, layer, b, name, seen, title); title = title or HEADS.get(h, ''); s = Win(); s.h, s.pid, s.title, s.app, s.cls, s.kind, s.fixed, s.modal = h, p, title, k[1], k[2], k[3], k[4], k[5]; s.outer = h; s.owner = 0; s.small = small; s.x, s.y, s.w, s.t = b; s.big = False
    if layer == 20: s.x, s.y, s.w, s.t = dock_box(p) or b
    if s.kind == 'window' and s.w > 500: x, y, w, t = room(None, b); s.big = s.w >= w - 6 and s.t >= t - 6
    return s
LIST = [None, 0.0, []]; AWAY = {}  # a process -> (its windows that cannot be seen, those of them that lie in the Dock)
def stack():  # everything a person can see, from the top down. What is put away comes last. Asked again when another window has come up, gone or moved to the front, and after a moment in any case
    n, now = ids(), time.monotonic()
    if n != LIST[0] or now - LIST[1] > .03: LIST[:] = n, now, look_around(n)
    return list(LIST[2])
def look_around(order):
    place_ = {h: i for i, h in enumerate(order)}; out, hidden, bar = [], {}, None; W, H = screen()[2:]
    for r in rows(CG.CGWindowListCopyWindowInfo(0, 0)):
        h, p, layer, (x, y, w, t), title, seen, clear_, name = r
        if h not in place_:
            if layer == 0 and w >= 100 and t >= 60: hidden.setdefault(p, []).append(r)
            continue
        if layer > 499 and name != 'SecurityAgent' or layer < WALL or w < 4 or t < 4 or not clear_ or x + w <= 0 or y + t <= 0 or x >= W or y >= H and len(screens()) < 2: continue  # what lies over a locked screen, what is being carried by the mouse (500), the picture behind everything, what is kept out of sight. But the question for a password (1000) is told: a person has to answer it
        if layer == 24: bar = r; continue
        if layer == 25 and y + t < 46 or name == 'Window Server': continue  # the symbols beside the clock: part of the menu bar
        out.append((place_[h], r))
    out = [s for _, r in sorted(out, key=lambda x: x[0]) if (s := describe(r)).kind != 'back']
    if bar: i = next((i for i, s in enumerate(out) if s.kind != 'menu' and s.kind != 'hint'), len(out)); s = describe(bar); s.title = ''; dock = [d for d in out if d.kind == 'dock']; out = [d for d in out if d.kind != 'dock']; out[i:i] = [*dock, s]
    for i, s in enumerate(out):
        if s.kind == 'dialog': s.owner = hangs(s, out[i + 1:])
    for p, rs in hidden.items():
        n = tuple(r[0] for r in rs); a = AWAY.get(p)
        if not a or a[0] != n: a = AWAY[p] = n, put_away(p, n)
        out += [describe(r, True) for r in rs if r[0] in a[1]]
    SHOWN.update(s.pid for s in out); p = front_process(); real = [i for i, s in enumerate(out) if s.kind in ('window', 'dialog', 'tool', 'desktop')]
    if any(out[i].pid == p for i in real): EMPTY.pop(p, None)
    elif bar and p and (s := lonely(p)): out.insert(real[0] if real else len(out), s)
    return out
def put_away(p, n):  # which of these lie in the Dock, or belong to a program that is hidden as a whole
    try:
        mine = told_of(p, .25)
        if not mine: return ()
        away = get(app(p), 'AXHidden') is True; return tuple(h for h, e in mine.items() if h in n and (away or get(e, 'AXMinimized') is True))
    except TimeoutError: return ()
def hangs(s, below):  # a sheet hangs on its window, a question that must be answered first on the one below it
    k = STAYS.get(s.h)
    if k and k[6] and (e := TOPS.get(s.h)):
        try:
            if (up_ := get(e, 'AXParent')) and (n := number_on(up_)) and n != s.h: s.modal = True; return n
        except TimeoutError: pass
    return next((b.h for b in below if b.pid == s.pid and b.kind == 'window'), 0) if s.modal else 0
def one(h):  # what the system says about one window: a line of rows(), or None
    if h >= BARE: return next(((h, s.pid, 0, s.box, s.title, True, 1.0, s.cls) for s in stack() if s.h == h), None)
    a = CF.CFArrayCreate(None, (PTR * 1)(h), 1, None); r = rows(CG.CGWindowListCreateDescriptionFromArray(a)); CF.CFRelease(a); return r[0] if r else None
def win(h):  # None when it is gone
    r = one(h) if h else None
    if not r: return None
    s = next((s for s in stack() if s.h == h), None)
    if s and (s.box == r[3] or r[2] == 20) and s.title in (r[4] or HEADS.get(h, ''), ''): return s
    if not s: return describe(r, not r[5])
    q = describe(r, s.small); q.owner, q.modal = s.owner, s.modal; return q
def there(h): return bool(h) and one(h) is not None
def shown(h): r = one(h) if h else None; return bool(r) and (r[5] or any(s.h == h for s in stack()))
def small(h): return any(s.h == h and s.small for s in stack())
def big(h): s = win(h); return bool(s and s.big and not s.small)
def title(h): r = one(h) if h else None; return r[4] or HEADS.get(h, '') if r and r[2] != 24 else ''
def front_process(): n, p = (UINT * 2)(), INT(); return p.value if not SL._SLPSGetFrontProcess(n) and not AX.GetProcessPID(n, byref(p)) else 0
KEYED = [None, 0.0, 0]; DEAF = set()  # programs that never say that they are in front
def keyed(p):  # the window of this program that takes the keys, as it says itself. 0: it does not say. -1: it has not noticed that it is in front. Its windows are gray then, and what is typed goes into the one it had before
    k, now, was = (p, LIST[0]), time.monotonic(), WAIT[0]
    if k == KEYED[0] and now < KEYED[1]: return KEYED[2]
    patience(.1)
    try: e, on = several(app(p), ('AXFocusedWindow', 'AXFrontmost')) or (None, None); KEYED[:] = k, now + .02, -1 if on is False and p not in DEAF else number_on(e) if isinstance(e, El) else 0
    except TimeoutError: KEYED[:] = k, now + .5, 0
    finally: patience(was)
    return KEYED[2]
def front():  # the window that takes the keys: mostly the topmost one of the program in front. 0: none does
    p = front_process(); mine = [s for s in stack() if s.pid == p and not s.small]; up = [s for s in mine if s.kind in ('window', 'dialog')]; n = keyed(p) if up else 0
    if n < 0: return 0
    if n and n not in (up[0].h, up[0].owner) and any(s.h == n for s in up): return n
    return up[0].h if up else next((s.h for s in mine if s.kind == 'tool' and s.title), 0) or next((s.h for s in mine if s.kind == 'desktop'), 0)
def owner(h): return next((s.owner for s in stack() if s.h == h), 0)
def pid(h): k = STAYS.get(h); return k[0] if k else h - BARE if h and h >= BARE else (r[1] if h and (r := one(h)) else 0)
FIND = getattr(SL, 'SLSFindWindowAndOwner', None)
def lying(x, y):  # the number of the topmost window that takes clicks at this point, as the system sees it
    n = UINT()
    if FIND and not FIND(SL.SLSMainConnectionID(), 0, 1, 0, byref(Point(x + .5, y + .5)), byref(Point()), byref(n), byref(UINT())): return n.value
    return next((s.h for s in stack() if not s.small and s.x <= x < s.x + s.w and s.y <= y < s.y + s.t and (s.kind != 'dock' or s.t < 60)), 0)
def under(x, y):  # the window that a click at this point would reach. What lets clicks through does not count, and the menu bar belongs to the window in front
    h = lying(x, y)
    all_ = stack(); s = next((s for s in all_ if s.h == h), None); bar = next((s for s in all_ if s.kind == 'dock' and s.y == 0 and s.t < 60), None)
    if bar and bar.x <= x < bar.x + bar.w and bar.y <= y < bar.y + bar.t and (not s or s.kind == 'dock'): f = front(); e = hit(ALL, x, y); return f if f and e and process_of(e) == pid(f) else bar.h
    return h if s else next((s.h for s in all_ if s.kind == 'desktop'), 0) if h <= 0 or (r := one(h)) and r[2] <= WALL + 25 else h
def process_of(e): n = INT(); return n.value if not AX.AXUIElementGetPid(e, byref(n)) else 0
def hit(e, x, y): v = PTR(); return take(v.value) if not AX.AXUIElementCopyElementAtPosition(e, x, y, byref(v)) and v.value else None
def bring(h, hard=False):  # this window and no other one of its program. HARD: past a program that would rather not
    p = pid(h); e = same_window(h, p); patience(.6); n = (UINT * 2)()
    if e: got(e, 'AXMinimized') and put(e, 'AXMinimized', False); put(e, 'AXMain', True)
    got(app(p), 'AXHidden') is True and put(app(p), 'AXHidden', False)
    if new := front_process() != p or hard:
        AX.GetProcessForPID(p, n) or SL._SLPSSetFrontProcessWithOptions(n, h, 0x200); end = time.monotonic() + .25
        while front_process() != p and time.monotonic() < end: time.sleep(.005)
        if front_process() != p: put(app(p), 'AXFrontmost', True)  # this brings all its windows along
    e and do(e, 'AXRaise'); end = time.monotonic() + .3  # the program is in front a moment before its window lies above those of the others
    while time.monotonic() < end:
        LIST[0] = None
        if next((s.h for s in stack() if s.kind in ('window', 'dialog') and not s.small), h) == h: break
        time.sleep(.005)
    def gray(): KEYED[0] = None; return front_process() == p and front() != h
    if (s := win(h)) and s.kind in ('window', 'dialog') and (new or gray()):  # it lies on top, but the keys go elsewhere: the program is told as the system tells it of a click, one that hits nothing. After a dialog of the system everything says that it has them, and its shortcuts are still lost
        AX.GetProcessForPID(p, n); b = bytearray(248); b[4], b[58], b[32:48], b[60:64] = 248, 16, b'\xff' * 16, struct.pack('<I', h)
        for b[8] in (1, 2): SL.SLPSPostEventRecordTo(n, bytes(b))
        end = time.monotonic() + .3
        while gray() and time.monotonic() < end: time.sleep(.01)
        keyed(p) < 0 and DEAF.add(p)
def shut(h):
    if h >= BARE:  # a program without a window: it is ended
        needs(); p = h - BARE; end = time.monotonic() + 2
        with pool(): msg(msg('NSRunningApplication', 'runningApplicationWithProcessIdentifier:', p, t=(INT,)), 'terminate', r=BOOL)
        while alive(p) and time.monotonic() < end: time.sleep(.02)
        return True
    CLOSED[pid(h)] = time.monotonic()
    e = same_window(h, pid(h)); b = e and (got(e, 'AXCloseButton') or got(e, 'AXCancelButton'))
    if b: return do(b, 'AXPress')
    if e and (s := win(h)) and s.kind in ('dialog', 'tool'): bring(h); k = code('escape'); send([('key', k, 1), ('key', k, 0)])  # one without a button for it, as the sheet that asks for a folder
    return bool(e)
def core(h):  # the inside of a window, without its title: that reaches as far below the middle of the close button as it begins above it
    if not (s := win(h)): return None
    b = (e := same_window(h, s.pid)) and got(e, 'AXCloseButton'); v = b and several(b, ('AXPosition', 'AXSize')); n = round(2 * (v[0][1] + v[1][1] / 2 - s.y)) if v and v[0] and v[1] else 0; n = n if 0 < n < 80 else 0; return s.x, s.y + n, s.w, s.t - n
def bare(on=True): AX.CoreDockSendNotification(PTR(cs('com.apple.showdesktop.awake')), 0)  # everything out of the way of the desktop, or back again
SIZES = os.path.join(tempfile.gettempdir(), f'pc-sizes-{os.getuid()}.json')  # how large a window was before it became as large as the screen. The next call of pc is another process
def sizes(new=None):
    try: d = json.load(open(SIZES))
    except (OSError, ValueError): d = {}
    if new is not None: d = dict([*d.items(), *new.items()][-60:]); d = {k: v for k, v in d.items() if v}; open(SIZES, 'w').write(json.dumps(d))
    return d
def show(h, how):  # big, small, back
    s = win(h); e = s and same_window(h, s.pid); AWAY.clear(); LIST[0] = None
    if not e: return
    if how == 'small': put(e, 'AXMinimized', True); return
    if s.small: put(app(s.pid), 'AXHidden', False); return bring(h)
    if how == 'big' and not s.big: sizes({f'{s.pid}-{h}': s.box}); place(h, *room(h))
    elif how == 'back' and (s.big or got(e, 'AXFullScreen') is True):
        if got(e, 'AXFullScreen') is True: put(e, 'AXFullScreen', False); time.sleep(.8); return
        x, y, w, t = room(h); place(h, *(sizes().get(f'{s.pid}-{h}') or (x + w // 8, y + t // 8, w * 3 // 4, t * 3 // 4)))
def place(h, x, y, w, t):  # what can be seen of it comes there
    s = win(h); e = s and same_window(h, s.pid)
    if not e: return
    if lively := got(app(s.pid), 'AXEnhancedUserInterface') is True: put(app(s.pid), 'AXEnhancedUserInterface', False)  # with it on a window slides to its place, and the next step comes too early
    for _ in range(3):
        put(e, 'AXSize', Size(w, t)); put(e, 'AXPosition', Point(x, y)); put(e, 'AXSize', Size(w, t)); end = time.monotonic() + .25
        while time.monotonic() < end and (r := one(h)) and sum(abs(a - b) for a, b in zip(r[3], (x, y, w, t))) > 2: time.sleep(.01)
        if not r or sum(abs(a - b) for a, b in zip(r[3], (x, y, w, t))) < 3: break
    LIST[0] = None; lively and put(app(s.pid), 'AXEnhancedUserInterface', True)
def screens(): n = UINT(); b = (UINT * 16)(); CG.CGGetActiveDisplayList(16, b, byref(n)); return [(int(r.x), int(r.y), int(r.w), int(r.h)) for r in map(CG.CGDisplayBounds, b[:n.value])] or [(0, 0, 1, 1)]  # the first one has the menu bar
def screen(): a = screens(); x, y = min(s[0] for s in a), min(s[1] for s in a); SIZE[:] = max(s[0] + s[2] for s in a) - x, max(s[1] + s[3] for s in a) - y; return x, y, *SIZE
SIZE = [0, 0]; ROOMS = [0.0, []]
def rooms():  # of each screen the part between the menu bar and the Dock
    if time.monotonic() - ROOMS[0] > 1:
        needs(); H = screens()[0][3]; out = []
        with pool():
            a = msg('NSScreen', 'screens'); all_ = [msg(a, 'objectAtIndex:', i, t=(ULONG,)) for i in range(msg(a, 'count', r=ULONG) or 0)]
            for s in all_: v = msg(s, 'visibleFrame', r=Rect); f = msg(s, 'frame', r=Rect); out.append(((int(f.x), int(H - f.y - f.h), int(f.w), int(f.h)), (int(v.x), int(H - v.y - v.h), int(v.w), int(v.h))))
        ROOMS[:] = time.monotonic(), out
    return ROOMS[1]
def room(h=None, b=None):  # the part of the screen that a window may cover. Of several screens the one it lies on
    if h and not b: r = one(h); b = r and r[3]
    a = rooms(); x, y = (b[0] + b[2] // 2, b[1] + b[3] // 2) if b else (0, 0); return next((v for f, v in a if f[0] <= x < f[0] + f[2] and f[1] <= y < f[1] + f[3]), a[0][1] if a else screen())

# ---- does a program answer?
DOUBLE = .4  # two presses within this time are a double click
SENT = [0.0]  # when the last key or click went out
def answers(h, secs):  # True, False, or None when this program does not know the question. The question goes another way than keys and clicks: they get a moment's start
    p = pid(h)
    if not p or not there(h): return False
    left = SENT[0] + .01 - time.monotonic(); left > 0 and time.sleep(left); q = AX.AXUIElementCreateApplication(p); AX.AXUIElementSetMessagingTimeout(q, secs); v = PTR(); t = time.monotonic(); r = AX.AXUIElementCopyAttributeValue(q, cs('AXRole'), byref(v)); CF.CFRelease(q); v.value and CF.CFRelease(v.value)
    return True if not r else False if r == SLOW_ and (time.monotonic() - t > .8 * secs or hangs_(p)) or not alive(p) else None
def hangs_(p):  # the coloured wheel is turning
    n = (UINT * 2)(); f = getattr(CG, 'CGSEventIsAppUnresponsive', None); return bool(f) and not AX.GetProcessForPID(p, n) and bool(f(SL.SLSMainConnectionID(), n) & 1)

# ---- the bell: the list of windows is so cheap here that it is simply looked at again and again, often while something is going on and seldom otherwise
class Bell(threading.Thread):
    """RINGS: called with (what, window): came gone moved front name. TICK goes up with each of them"""
    def __init__(s): super().__init__(name='bell', daemon=True); s.rings = []; s.tick = 0; s.start()
    def run(s):
        was, front_, how, looked, said, p_ = ids(), 0, {}, 0.0, 0.0, 0
        while True:
            now = time.monotonic(); busy = now - max(SENT[0], s.asked) < 2; time.sleep(.01 if busy else .05)
            try:
                n = ids(); new = []
                if n != was:
                    a, b = set(was), set(n); new = [('came', h) for h in n if h not in a] + [('gone', h) for h in was if h not in b] or [('moved', n[0])]; was = n
                if busy and now - looked > .03 or new:
                    looked = now; all_ = {x.h: (x.title, x.box) for x in stack()}; p = front_process(); f = front_
                    if new or p != p_ or now - said > .15: f, said, p_ = front(), now, p  # the program itself is asked for this, and it has only one ear: whoever reads its controls waits as long
                    new += [('name' if how[h][0] != v[0] else 'moved', h) for h, v in all_.items() if h in how and how[h] != v]; how = all_
                    if f != front_: front_ = f; new.append(('front', f))
            except Exception: continue  # whatever a program answers in the middle of its end, the bell goes on
            for k, h in new:
                s.tick += 1
                for f in list(s.rings):
                    try: f(k, h)
                    except Exception: pass  # whoever listens must not make it deaf
                if k == 'gone' and not there(h): forget(h)
    asked = 0.0
def forget(w):
    for k in KNOWN: k.pop(w, None)
BELL = [None]; ONCE = threading.RLock()
def bell():
    with ONCE:
        if not BELL[0]: BELL[0] = Bell()
        BELL[0].asked = time.monotonic(); return BELL[0]
def open_menus(): return [s.h for s in stack() if s.kind == 'menu']
def idle(): return CG.CGEventSourceSecondsSinceLastEventType(1, 0xffffffff)  # seconds since the last key or movement, whoever made it
def by_hand(ring, needed):  # calls RING(how much) for what the person does with mouse and keys. An event that a program has made carries the number of that program
    me = file(os.getpid())
    def came(_, kind, e, __):
        if e and kind < 30:
            p = CG.CGEventGetIntegerValueField(e, 41)
            if not p or p != os.getpid() and file(p) != me: ring(100 if kind not in (5, 6, 7, 27) else abs(CG.CGEventGetIntegerValueField(e, 4)) + abs(CG.CGEventGetIntegerValueField(e, 5)))
        return e
    def run():
        f = C.CFUNCTYPE(PTR, PTR, UINT, PTR, PTR)(came); tap = CG.CGEventTapCreate(0, 1, 1, sum(1 << k for k in (1, 3, 5, 6, 7, 10, 25, 27)), f, None)
        if not tap: return
        q = CF.CFMachPortCreateRunLoopSource(None, tap, 0); CF.CFRunLoopAddSource(CF.CFRunLoopGetCurrent(), q, const(CF, 'kCFRunLoopCommonModes'))
        while needed(): CF.CFRunLoopRunInMode(const(CF, 'kCFRunLoopDefaultMode'), .5, 0)
        CF.CFMachPortInvalidate(tap); CF.CFRelease(q); CF.CFRelease(tap)
    t = threading.Thread(target=run, name='ear', daemon=True); t.start(); return t

# ---- mouse and keys
SOURCE = CG.CGEventSourceCreate(1); SOURCE and CG.CGEventSourceSetLocalEventsSuppressionInterval(SOURCE, 0.0)  # by itself the system makes the person's mouse deaf for a quarter of a second after each event
HOLD = threading.Lock(); PRESSED = {}; BUTTONS = {}; AT = [0.0, 0, 0]  # modifiers that are down through us; buttons; when and where the pointer was sent last
FLAG = {55: 0x100008, 54: 0x100010, 56: 0x20002, 60: 0x20004, 58: 0x80020, 61: 0x80040, 59: 0x40001, 62: 0x42000, 63: 0x800000}  # a Mac wants to be told with every key which others are held
BUTTON = {'left': (0, 1, 2, 6), 'right': (1, 3, 4, 7), 'middle': (2, 25, 26, 27)}
def pointer(): e = CG.CGEventCreate(None); p = CG.CGEventGetLocation(e); CF.CFRelease(e); return int(p.x), int(p.y)
def cornered(x, y): return False
def where_(): return (AT[1], AT[2]) if time.monotonic() - AT[0] < .1 else pointer()
def post(e, extra=0): CG.CGEventSetFlags(e, functools.reduce(int.__or__, PRESSED.values(), 0x100 | extra)); CG.CGEventPost(0, e); CF.CFRelease(e)
def moved(x, y, dx=0, dy=0): b = next(iter(BUTTONS), None); e = CG.CGEventCreateMouseEvent(SOURCE, BUTTON[b][3] if b else 5, Point(x, y), BUTTON[b][0] if b else 0); (dx or dy) and (CG.CGEventSetIntegerValueField(e, 4, dx), CG.CGEventSetIntegerValueField(e, 5, dy)); AT[:] = time.monotonic(), x, y; post(e)
def send(events):
    with HOLD:
        SENT[0] = time.monotonic()
        for e in events:
            if e[0] == 'move': x, y = where_(); moved(int(e[1]), int(e[2]), int(e[1]) - int(x), int(e[2]) - int(y))
            elif e[0] == 'by':
                if e[1] or e[2]: (x, y), (l, t, w, h) = where_(), screen(); moved(min(max(x + e[1], l), l + w - 1), min(max(y + e[2], t), t + h - 1), int(e[1]), int(e[2]))  # a game that has taken the mouse looks only at how far it went
            elif e[0] == 'button':
                n, down, up_, _ = BUTTON[e[1]]; q = CG.CGEventCreateMouseEvent(SOURCE, down if e[2] else up_, Point(*where_()), n); CG.CGEventSetIntegerValueField(q, 1, e[3] if len(e) > 3 else 1); BUTTONS.__setitem__(e[1], 1) if e[2] else BUTTONS.pop(e[1], None); post(q)
            elif e[0] == 'wheel':
                for n, side in ((int(e[1]), True), (int(e[2]), False)):
                    for _ in range(abs(n)): k = (3 if n > 0 else -3); post(CG.CGEventCreateScrollWheelEvent2(SOURCE, 1, 2, 0 if side else k, -k if side else 0, 0))  # one click of a wheel is three lines
            elif e[0] == 'key':
                c = e[1]
                if c in FLAG: PRESSED.__setitem__(c, FLAG[c]) if e[2] else PRESSED.pop(c, None)
                if c in MEDIA: media(MEDIA[c], e[2]); continue
                q = CG.CGEventCreateKeyboardEvent(SOURCE, c, int(e[2])); post(q, 0xa00000 if c in (123, 124, 125, 126) else 0x800000 if c in FN else 0x200000 if 64 < c < 93 else 0)
            elif e[0] == 'sign':  # the sign itself, with the key it lies on
                b = e[1].encode('utf-16-le'); k = layout(e[1]) or (0, 0, 0); f = 0x20002 * bool(k[1]) | 0x80020 * bool(k[2])
                for down in (1, 0): q = CG.CGEventCreateKeyboardEvent(SOURCE, k[0], down); CG.CGEventKeyboardSetUnicodeString(q, len(b) // 2, b); post(q, f)
FN = {122, 120, 99, 118, 96, 97, 98, 100, 101, 109, 103, 111, 105, 107, 113, 106, 64, 79, 80, 90, 114, 115, 116, 117, 119, 121}  # these come with the sign of the fn key, the arrows and the block of numbers with another one. Not to be read from the event: it remembers the key before, and Cmd+C with fn is no Cmd+C
MEDIA = {1000: 0, 1001: 1, 1002: 7, 1003: 16, 1004: 17, 1005: 18}  # keys that are none: louder, quieter, mute, play, next, back
def media(k, down):  # they go to the system as an event of their own
    needs()
    with pool():
        e = msg('NSEvent', 'otherEventWithType:location:modifierFlags:timestamp:windowNumber:context:subtype:data1:data2:', 14, Point(0, 0), 0xa00 if down else 0xb00, 0.0, 0, None, 8, k << 16 | (0xa00 if down else 0xb00), -1, t=(ULONG, Point, ULONG, REAL, LONG, PTR, C.c_short, LONG, LONG)); q = e and msg(e, 'CGEvent'); q and CG.CGEventPost(0, q)
CODES = {'return': 36, 'enter': 36, 'tab': 48, 'escape': 53, 'esc': 53, 'space': 49, 'backspace': 51, 'delete': 117, 'del': 117, 'forwarddelete': 117, 'insert': 114, 'help': 114, 'home': 115, 'end': 119, 'pageup': 116, 'pagedown': 121, 'left': 123, 'right': 124, 'down': 125, 'up': 126, 'apps': 110, 'menu': 110, 'capslock': 57, 'printscreen': 105, 'scrolllock': 107, 'pause': 113, 'numlock': 71, 'fn': 63, 'ctrl': 59, 'control': 59, 'shift': 56, 'alt': 58, 'option': 58, 'altgr': 58, 'cmd': 55, 'command': 55, 'win': 55, 'windows': 55, 'super': 55,
         'volumeup': 1000, 'volumedown': 1001, 'mute': 1002, 'volumemute': 1002, 'play': 1003, 'playpause': 1003, 'nexttrack': 1004, 'prevtrack': 1005, **dict(zip((f'f{i}' for i in range(1, 21)), (122, 120, 99, 118, 96, 97, 98, 100, 101, 109, 103, 111, 105, 107, 113, 106, 64, 79, 80, 90))), **dict(zip((f'numpad{i}' for i in range(10)), (82, 83, 84, 85, 86, 87, 88, 89, 91, 92))), 'numpadmultiply': 67, 'numpadplus': 69, 'numpadminus': 78, 'numpadperiod': 65, 'numpaddivide': 75, 'numpadenter': 76}
def code(name): return CODES.get(name)  # the number of a key by its name. None: there is none
LATIN = dict(zip('asdfhgzxcv', range(10))) | dict(zip('bqweryt123465=97-80]ou[ip', range(11, 36))) | dict(zip("lj'k;\\,/nm.", range(37, 48))) | {'`': 50}  # where the letters lie on every keyboard, whatever is written on them
KEYS = {}; LAY = [None, 0.0]  # sign -> (key, with shift, with alt); of which layout that is, and when that was last looked at
def layout_now(): return pref('AppleCurrentKeyboardLayoutInputSourceID', 'com.apple.HIToolbox')
def signs_on():  # what lies on each key, from the system. Only from the first thread
    s = HI.TISCopyCurrentKeyboardLayoutInputSource(); d = s and HI.TISGetInputSourceProperty(s, const(HI, 'kTISPropertyUnicodeKeyLayoutData')); out = {}
    if d:
        at_ = CF.CFDataGetBytePtr(d); kind = HI.LMGetKbdType(); b, n, dead = (C.c_uint16 * 8)(), ULONG(), UINT()
        for ks in ((*range(65), *range(93, 127)), range(65, 93)):  # those of the block of numbers last
            for k, (mod, a, z) in ((k, m) for m in ((0, 0, 0), (2, 1, 0), (8, 0, 1), (10, 1, 1)) for k in ks):
                dead.value = 0
                if not HI.UCKeyTranslate(at_, k, 3, mod, kind, 1, byref(dead), 8, byref(n), b) and n.value and k not in (36, 48, 49, 51, 53, 71, 76): t = bytes(b)[:2 * n.value].decode('utf-16-le', 'replace'); t.isprintable() and not '\uf700' <= t[0] <= '\uf8ff' and out.setdefault(t, (k, a, z))
    s and CF.CFRelease(s); return out
def elsewhere(*a):  # by a process of its own, whose first thread it is
    try: return json.loads(subprocess.run([sys.executable, os.path.abspath(__file__), *a], capture_output=True, text=True, timeout=5).stdout or 'null')
    except (OSError, ValueError, subprocess.SubprocessError): return None
def learn():
    if time.monotonic() - LAY[1] < 1: return
    LAY[1] = time.monotonic(); n = layout_now()
    if KEYS and n == LAY[0]: return
    got = signs_on() if not KEYS and threading.current_thread() is threading.main_thread() else {k: tuple(v) for k, v in (elsewhere('layout') or {}).items()}  # the first thread, too, is told only once
    if got: KEYS.clear(); KEYS.update(got)
    LAY[0] = n
def layout(ch, plain=False):  # (the key a sign lies on, shift, alt). PLAIN: as part of a shortcut: with a Russian keyboard the key where the s always is
    if ch in '\n\t \b': return {'\n': 36, '\t': 48, ' ': 49, '\b': 51}[ch], 0, 0
    learn(); return KEYS.get(ch) or ((LATIN[ch.lower()], 0, 0) if ch.lower() in LATIN and (plain or not KEYS) else None)
def held(): return {i for i in range(128) if CG.CGEventSourceKeyState(1, i)} - {57}
def capsed(): return bool(CG.CGEventSourceFlagsState(1) & 0x10000)
def corrects():  # is the cursor in a text of macOS itself? What is typed there the system corrects: a capital at the beginning, the quotes, whole words. What is pasted stays as it is. Put in from outside it would stay too, but then macOS 26 freezes the program at the next Cmd+S
    try: e = focused()[0]; role, sub = e and several(e, ('AXRole', 'AXSubrole')) or (None, None); return role in ('AXTextArea', 'AXTextField', 'AXComboBox') and sub != 'AXSecureTextField' and can_put(e, 'AXSelectedText') and not truly_has(e, 'AXDOMIdentifier')
    except TimeoutError: return False
def write(text, gap, look, taken):  # signs, as they are. LOOK(n): before every tenth, whether to go on
    row = []
    for n, ch in enumerate(text):
        if n % 10 == 0:
            if row: send(row); row = []; time.sleep(.001)
            look(n)
        row += [('key', layout(ch)[0], 1), ('key', layout(ch)[0], 0)] if ch in '\n\t\b' else [('sign', ch)]
        if gap: send(row); row = []; time.sleep(gap)
    send(row)
def choose(i):  # makes this the way of typing. Only from the first thread
    a = HI.TISCreateInputSourceList(None, 0); k = const(HI, 'kTISPropertyInputSourceID'); r = next((HI.TISSelectInputSource(s) == 0 for s in items(a) if py(HI.TISGetInputSourceProperty(s, k)) == i), False); CF.CFRelease(a); return r
def plain():  # goes over to the layout with Latin letters that was used last
    s = HI.TISCopyCurrentASCIICapableKeyboardLayoutInputSource(); i = py(HI.TISGetInputSourceProperty(s, const(HI, 'kTISPropertyInputSourceID'))); CF.CFRelease(s); return bool(i) and choose(i)
def first(f, *a): return globals()[f](*a) if threading.current_thread() is threading.main_thread() else elsewhere(f, *a)
def method():  # an input method that would turn letters into signs: it is put aside, and what comes back opens it again. None: there is none
    on = next((x for x in pref('AppleSelectedInputSources', 'com.apple.HIToolbox') or [] if isinstance(x, dict) and x.get('InputSourceKind') in ('Input Mode', 'Keyboard Input Method')), None)
    if not on: return None
    was = on.get('Input Mode') or on.get('Bundle ID')
    if not was or not first('plain'): return None
    end = time.monotonic() + .4
    while time.monotonic() < end and any(isinstance(x, dict) and x.get('Input Mode') == was for x in pref('AppleSelectedInputSources', 'com.apple.HIToolbox') or []): time.sleep(.01)
    return lambda: first('choose', was)
def shape():  # the picture of the pointer: (bytes, bytes in a row, place and size, the spot that points). None: it is not told
    me = SL.SLSMainConnectionID(); n = INT()
    if SL.SLSGetGlobalCursorDataSize(me, byref(n)) or not 0 < n.value < 4_000_000: return None
    b = (C.c_ubyte * n.value)(); row, depth, parts, bits = INT(), INT(), INT(), INT(); r, hot = Rect(), Point()
    if SL.CGSGetGlobalCursorData(me, b, byref(n), byref(row), byref(r), byref(hot), byref(depth), byref(parts), byref(bits)) or depth.value != 32 or not row.value: return None
    return bytes(b), row.value, r, hot
def cursor():  # what the pointer looks like: 'text', 'none', 'wait' or ''. It is told as a picture only: thin in the middle is the upright bar
    if not getattr(CG, 'CGCursorIsVisible', lambda: 1)(): return 'none'
    if not (p := shape()): return ''
    raw_, row, r, hot = p; h = len(raw_) // row; w = row // 4; solid = [[raw_[y * row + 4 * x + 3] > 100 for x in range(w)] for y in range(h)]; there_ = [i for i, l in enumerate(solid) if any(l)]
    if not there_: return 'none'
    a, z = there_[0], there_[-1]; mid = [sum(l) for l in solid[a + (z - a) * 2 // 5:a + (z - a) * 3 // 5 + 1]]; wide = max(map(sum, solid)); return 'text' if z - a > 8 and max(mid) * 3 <= z - a and wide * 2 < (z - a) * 1.6 and abs(hot.y - r.h / 2) < r.h / 4 else 'wait' if (u := next((s for s in stack() if s.x <= AT[1] < s.x + s.w and s.y <= AT[2] < s.y + s.t), None)) and hangs_(u.pid) else ''

# ---- pictures
def pixels(im, w, t, x=0, y=0, b=None, wide=0, tall=0):  # a picture of the system as BGRX, in this size, or put into a larger one
    wide, tall = wide or w, tall or t; b = b if b is not None else (C.c_char * (4 * wide * tall))(); c = CG.CGBitmapContextCreate(b, wide, tall, 8, 4 * wide, CG.CGImageGetColorSpace(im), 0x2006)
    if not c: s = CG.CGColorSpaceCreateDeviceRGB(); c = CG.CGBitmapContextCreate(b, wide, tall, 8, 4 * wide, s, 0x2006); CF.CFRelease(s)
    CG.CGContextDrawImage(c, Rect(x, tall - y - t, w, t), im); CG.CGContextRelease(c); return b
def grab(x, y, w, t):  # a piece of the screen as it looks now. What lies beyond its edge is black
    X, Y, W, H = screen(); a, b, c, d = max(x, X), max(y, Y), min(x + w, X + W), min(y + t, Y + H); out = (C.c_char * (4 * w * t))()
    if c > a and d > b and (im := photo(Rect(a, b, c - a, d - b), 1, 0)): pixels(im, c - a, d - b, a - x, b - y, out, w, t); CG.CGImageRelease(im)
    return bytes(out)
def photo(r, which, h): return PHOTO(r, which, h, 1 | 16) if PHOTO else None  # 1: without the shadow, 16: a point for a point
def picture(h):  # (width, height, BGRX) of a window, also when something lies over it. None: it gives none
    s = win(h)
    if not s or s.small: return None
    if s.kind == 'dock' or h >= BARE: return s.w, s.t, grab(*s.box)
    im = photo(Rect(float('inf'), float('inf'), 0, 0), 8, h)
    if not im: return None
    b = bytes(pixels(im, s.w, s.t)); CG.CGImageRelease(im); return s.w, s.t, b

# ---- the clipboard
CONCEALED = 'org.nspasteboard.ConcealedType'; SECRETLY = {CONCEALED: b'', 'org.nspasteboard.TransientType': b''}  # what only passes through stays out of the history that some programs keep
PLAIN, FILE = 'public.utf8-plain-text', 'public.file-url'; WORDS = 'UTF8_STRING'  # under this name the other files look for the text
def desk(): needs(); return msg('NSPasteboard', 'generalPasteboard')
def number():  # goes up whenever something is copied
    with pool(): return msg(desk(), 'changeCount', r=LONG)
def listed(p): return [msg(p, 'objectAtIndex:', i, t=(ULONG,)) for i in range(msg(p, 'count', r=ULONG) or 0)] if p else []
def things():  # [{name of a form: how to get it}] of each thing on it
    return [{py(t): (lambda i=i, t=t: py(msg(i, 'dataForType:', t))) for t in listed(msg(i, 'types'))} for i in listed(msg(desk(), 'pasteboardItems'))]
def path_of(b):
    with pool(): u = msg('NSURL', 'URLWithString:', msg(cs(b.decode('utf-8', 'replace')), 'self')); p = u and msg(msg(u, 'filePathURL') or u, 'path'); return py(p) if p else ''
def board():  # ('text', it), ('files', [paths]), ('picture', a file as png), ('secret', '') or ('nothing', '')
    with pool():
        a = things(); has = lambda k: next((i[k]() for i in a if k in i), None)
        if any(CONCEALED in i for i in a): return 'secret', ''
        if f := [path_of(i[FILE]() or b'') for i in a if FILE in i]: return 'files', f
        if (b := has(PLAIN)) is not None: return 'text', b.decode('utf-8', 'replace').replace('\r\n', '\n').replace('\r', '\n')
        if b := has('public.png'): return 'picture', b
        if b := has('public.tiff'): import io; from PIL import Image; q = io.BytesIO(); Image.open(io.BytesIO(b)).save(q, 'PNG'); return 'picture', q.getvalue()
        return 'nothing', ''
def as_text(s): b = s.encode('utf-8', 'replace'); return {PLAIN: b, WORDS: b}
def as_files(ps):  # each file is a thing of its own
    import urllib.parse as u; a = [{FILE: ('file://' + u.quote(os.path.abspath(str(p)))).encode()} for p in ps]; return {**a[0], WORDS: '\n'.join(map(str, ps)).encode(), 'more': a[1:]} if a else {}
def as_picture(b): return {{b'\x89P': 'public.png', b'BM': 'com.microsoft.bmp', b'\xff\xd8': 'public.jpeg', b'MM': 'public.tiff', b'II': 'public.tiff'}.get(b[:2], 'public.png'): b}
def lay(d):
    with pool():
        a = msg('NSMutableArray', 'array')
        for one_ in ({k: v for k, v in d.items() if k not in ('more', WORDS)}, *d.get('more', ())):
            i = msg(msg(msg('NSPasteboardItem', 'alloc'), 'init'), 'autorelease')
            for k, v in one_.items(): q = cf(bytes(v)); msg(i, 'setData:forType:', q, cs(k), r=C.c_ubyte); CF.CFRelease(q)
            msg(a, 'addObject:', i, r=None)
        p = desk(); msg(p, 'clearContents', r=LONG); return bool(msg(p, 'writeObjects:', a, r=C.c_ubyte))
def kept(most=200_000_000, secs=1.0):  # everything on it, or None when it cannot be kept whole
    end, n, out = time.monotonic() + secs, 0, []
    with pool():
        for i in things():
            d = {}
            for k, f in i.items():
                b = f()
                if time.monotonic() > end: return None
                if b is not None: d[k] = b; n += len(b)
                if n > most: return None
            out.append(d)
    return {**out[0], **({WORDS: out[0][PLAIN]} if PLAIN in out[0] else {}), 'more': out[1:]} if out else {}
def clear():
    with pool(): msg(desk(), 'clearContents', r=LONG); return True
def handed(h): return None  # who has fetched it is not told here
def leave(): pass  # what lies on it stays there when this process ends

# ---- processes
def info(p, flavor, n, arg=0): b = C.create_string_buffer(n); k = SYS.proc_pidinfo(p, flavor, arg, b, n); return b.raw[:k] if k > 0 else b''
def file(p): b = C.create_string_buffer(4096); return b.value.decode('utf-8', 'replace') if SYS.proc_pidpath(p, b, 4096) > 0 else ''
def processes():  # (number, that of the one that started it, name) of all that run
    b = (INT * 8192)(); n = SYS.proc_listallpids(b, C.sizeof(b)); out = []
    for p in b[:max(n, 0)]:
        i = info(p, 13, 64)
        if len(i) >= 32 and struct.unpack_from('I', i, 12)[0] != 5: f = file(p); out.append((p, struct.unpack_from('I', i, 4)[0], called(f) if f else i[16:32].split(b'\0')[0].decode('utf-8', 'replace').lower()))
    return out
def short_info(p): i = info(p, 13, 64); return struct.unpack_from('4I', i) if len(i) >= 16 else None
def alive(p): s = short_info(p) if p else None; return bool(s) and s[3] != 5
def up(p): s = short_info(p) if p else None; return s[1] if s else 0
def born(p):
    i = info(p, 3, 136) if p else b''; return struct.unpack_from('Q', i, 120)[0] + struct.unpack_from('Q', i, 128)[0] / 1e6 if len(i) == 136 else 0
def line(p):  # the words it was started with
    q = (INT * 3)(1, 49, p); n = ULONG(1 << 20); b = C.create_string_buffer(n.value)
    if SYS.sysctl(q, 3, b, byref(n), None, 0) or n.value < 5: return []
    raw_ = b.raw[:n.value]; k = struct.unpack_from('i', raw_)[0]; rest = raw_[raw_.index(b'\0', 4):].lstrip(b'\0'); return [x.decode('utf-8', 'replace') for x in rest.split(b'\0')[:k]]
class Base(C.Structure): _fields_ = [('a', UINT), ('b', UINT)]
BASE = Base(); SYS.mach_timebase_info(byref(BASE)); TICK = BASE.a / BASE.b / 1e9  # one tick of the clock that counts work
def usage(p): b = C.create_string_buffer(296); return b.raw if p and not SYS.proc_pid_rusage(p, 4, b) else b''
def work(p, main=False):  # seconds of work so far. MAIN: only the thread that has the windows, which is the first one
    if main and p:
        t = info(p, 6, 8 * 4)
        if len(t) >= 8 and len(i := info(p, 5, 112, struct.unpack_from('Q', t)[0])) == 112: return sum(struct.unpack_from('2Q', i)) / 1e9
    b = usage(p); return sum(struct.unpack_from('2Q', b, 16)) * TICK if b else 0
def io(p): b = usage(p); return sum(struct.unpack_from('2Q', b, 144)) + struct.unpack_from('Q', b, 232)[0] if b else 0
def opened(p, kind):  # the numbers of what a process has open. KIND 1: files, 2: lines to elsewhere
    n = SYS.proc_pidinfo(p, 1, 0, None, 0)
    if n <= 0: return []
    b = info(p, 1, n + 256); return [f for f, k in struct.iter_unpack('iI', b[:len(b) // 8 * 8]) if k == kind]
def lines(p):  # (state, port here) of its connections by TCP
    for f in opened(p, 2):
        b = C.create_string_buffer(792)
        if SYS.proc_pidfdinfo(p, f, 3, b, 792) == 792 and struct.unpack_from('i', b, 256)[0] == 2: yield struct.unpack_from('i', b, 344)[0], struct.unpack_from('>H', b, 268)[0]
def talks(p): return any(s in (2, 4) for s, _ in lines(p))  # has it a connection to somebody?
def everybody(): b = (INT * 8192)(); n = SYS.proc_listallpids(b, C.sizeof(b)); return sorted(b[:max(n, 0)], reverse=True)
def answering(port):  # the process that listens at this port of this computer, 0 when none does
    if p := next((p for p in everybody() for s, n in lines(p) if s == 1 and n == port), 0): return p
    import socket
    with socket.socket() as s: s.settimeout(.2); return int(s.connect_ex(('127.0.0.1', port)) == 0)  # 1: somebody, but not one we may look into
def held_open(path):  # does somebody still write into this file?
    path = os.path.realpath(path)
    for p in everybody():
        for f in opened(p, 1):
            b = C.create_string_buffer(1200)
            if SYS.proc_pidfdinfo(p, f, 2, b, 1200) == 1200 and struct.unpack_from('I', b)[0] & 2 and os.path.realpath(b.raw[176:].split(b'\0')[0].decode('utf-8', 'replace')) == path: return True
    return False
def last_crash(name, secs):  # (when, in which file, which mistake)
    for f in sorted(glob.glob(os.path.expanduser('~/Library/Logs/DiagnosticReports/*.ips')), key=os.path.getmtime, reverse=True)[:20]:
        if time.time() - os.path.getmtime(f) > secs: return None
        try: head, body = open(f, encoding='utf-8', errors='replace').read().split('\n', 1); a, b = json.loads(head), json.loads(body)
        except (OSError, ValueError): continue
        q = str(a.get('app_name') or a.get('name') or '')
        if name.lower() in (q.lower(), called(str(b.get('procPath') or q)), os.path.basename(str(b.get('procPath') or '')).lower()):
            t = next((t for t in b.get('threads', ()) if t.get('triggered')), {}); im = b.get('usedImages') or [{}]; i = next((x.get('imageIndex', 0) for x in t.get('frames', ())), 0); return os.path.getmtime(f), str(im[i].get('name') or q) if i < len(im) else q, (b.get('exception') or {}).get('signal') or (b.get('exception') or {}).get('type') or 'ended'
    return None

# ---- programs that can be started
FOLDERS = ['/Applications', '~/Applications', '/System/Applications', '/System/Library/CoreServices']
def apps():  # [(name, its folder)], each under the name of its file and the one a person sees
    out, seen = [], set(); needs(); boss = msg('NSFileManager', 'defaultManager')
    def add(p):
        n = os.path.basename(p)[:-4]
        if n in seen: return
        seen.add(n); s = cf(p); q = py(msg(boss, 'displayNameAtPath:', s)) or n; CF.CFRelease(s); out.extend((x, p) for x in dict.fromkeys((q.removesuffix('.app'), n)))
    with pool():
        for d in map(os.path.expanduser, FOLDERS):
            for e in sorted(os.scandir(d), key=lambda e: e.name) if os.path.isdir(d) else ():
                if e.name.endswith('.app'): (not d.endswith('CoreServices') or e.name in ('Finder.app', 'Siri.app')) and add(e.path)
                elif e.is_dir() and d != FOLDERS[3]: [add(f.path) for f in sorted(os.scandir(e.path), key=lambda e: e.name) if f.name.endswith('.app')]
    return out
COMMON = {n: w.split('|') for ns, w in (('calculator', 'Calculator'), ('files|file manager|file explorer|explorer|finder', 'Finder'), ('browser|web browser|internet', 'https://example.com|Safari'), ('mail|email', 'mailto:a@example.com|Mail'), ('text editor|editor|notepad|textedit', 'TextEdit'), ('terminal|console|command prompt', 'Terminal'), ('settings|system settings|control panel|preferences', 'System Settings|System Preferences'),
    ('paint|paint program|drawing program', 'Pinta|Paintbrush|Krita'), ('task manager|activity monitor|system monitor', 'Activity Monitor'), ('image viewer|picture viewer|pdf viewer|pdf reader|preview', 'Preview'), ('photos', 'Photos'), ('video player|media player', 'QuickTime Player|VLC|IINA'), ('music player', 'Music'), ('word processor', 'Microsoft Word|Pages|LibreOffice'), ('spreadsheet', 'Microsoft Excel|Numbers|LibreOffice'), ('presentation program', 'Microsoft PowerPoint|Keynote|LibreOffice'),
    ('screenshot|snipping tool', 'Screenshot'), ('app store|software', 'App Store')) for n in ns.split('|')}  # what people call a kind of program
def browses(p):  # is this program a browser? Every one says which addresses it takes
    import plistlib
    try: return any('https' in t.get('CFBundleURLSchemes', ()) for t in plistlib.load(open(os.path.join(p, 'Contents/Info.plist'), 'rb')).get('CFBundleURLTypes', ()))
    except (OSError, ValueError): return False
def meant(q):  # the program of that kind that is used here: (its name, its folder). None: nobody calls a kind of program like that, or there is none
    names = COMMON.get(q) or [k for k, v in OTHER.items() if v == q]
    if not names: return None
    name = lambda p: os.path.basename(p)[:-4]; every = {name(p): p for _, p in reversed(apps())}; every |= {k.lower(): p for k, p in every.items()}
    for w in names:
        if ':' in w:
            with pool(): u = msg(msg('NSWorkspace', 'sharedWorkspace'), 'URLForApplicationToOpenURL:', msg('NSURL', 'URLWithString:', cs(w))); p = py(msg(u, 'path')) if u else None
        else: p = every.get(w)
        if p: return name(p), p
    return None
def inside_of(p):  # the program in the folder that a Mac calls a program
    import plistlib
    try: n = plistlib.load(open(os.path.join(p, 'Contents/Info.plist'), 'rb')).get('CFBundleExecutable') or os.path.basename(p)[:-4]
    except (OSError, ValueError): n = os.path.basename(p)[:-4]
    return os.path.join(p, 'Contents/MacOS', n)
def behind(i): return ()  # which programs may come up instead of this one: here every app is one itself
def aimed(i): return (inside_of(i), []) if i.endswith('.app') else (i, [])
NOT_YET = 'the system has not let it start yet. Before the first start of a program from the internet it looks through it, and it may ask a person: pc see'
def unproven(p):  # does the system still ask before it lets this program start? It has a mark on everything from the internet, and in it one bit for "somebody has said yes"
    b = C.create_string_buffer(200); f = SYS.getxattr; f.argtypes, f.restype = [C.c_char_p, C.c_char_p, PTR, C.c_size_t, C.c_uint32, INT], C.c_ssize_t; n = f(p.encode(), b'com.apple.quarantine', b, 199, 0, 0)
    try: return n > 0 and not int(b.value.split(b';')[0], 16) & 0x40
    except ValueError: return False
def asked_first():  # its question, and what can be answered. Before that it shows a bar for as long as it looks through the program, with nothing but a button to stop it
    for s in stack():
        try:
            if s.app == 'coreservicesuiagent' and s.kind in ('dialog', 'window') and (e := same_window(s.h, s.pid, s.box)) and len(b := buttons(e)) > 1: return s.title, b
        except TimeoutError: pass  # it is only just coming up
def thing(x):  # an address, or what lies on the disk. None: an option, or a word
    if re.match(r'\w[\w+.-]+:', x): return x
    f = os.path.abspath(os.path.expanduser(x)); return f if os.path.exists(f) else None
SAID = {}  # a program that was started here by its file -> (the file with its words, itself)
def run(a):  # its number. The first of what it says is kept, to tell why it has ended. Not through a line to pc itself: that would break when pc goes to sleep, and take the program along
    f = os.path.join(tempfile.gettempdir(), f'pc-said-{time.time_ns()}'); ear = subprocess.Popen(['sh', '-c', 'umask 77; head -c 20000 >"$0"; cat >/dev/null; sleep 60; rm -f "$0"', f], stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    try: p = subprocess.Popen(a, stdin=subprocess.DEVNULL, stdout=ear.stdin, stderr=ear.stdin, start_new_session=True, close_fds=True)
    finally: ear.stdin.close()
    SAID[p.pid] = f, p; return p.pid
def last_words(p):
    try: f, _ = SAID.pop(p); l = [x.strip() for x in open(f, errors='replace') if x.strip()]; os.unlink(f); return ' | '.join(l[-4:])[-500:]
    except (OSError, KeyError): return ''
def held_up(p):  # why a program that was started here shows nothing. 'password': the system asks the person for the one of an administrator. (how it ended, its last words) when it runs no more. None: nothing is wrong yet
    q = SAID.get(p, ('', None))[1]
    if q and q.poll() is not None: return q.poll(), last_words(p)
    return 'password' if q and q.args[0] == 'osascript' and any(s.app == 'securityagent' for s in stack()) else None
def free_rights(): return os.getuid() == 0 or subprocess.run(['sudo', '-n', 'true'], stdin=subprocess.DEVNULL, capture_output=True).returncode == 0  # may this person do what an administrator does without being asked for the password?
def as_root(a):  # the same, with the rights of an administrator and with his own folder for what it keeps. Without free rights the system asks the person
    return a if os.getuid() == 0 else ['sudo', '-n', '-H', *a] if free_rights() else ['osascript', '-e', f'do shell script {json.dumps(shlex.join(a), ensure_ascii=False)} with prompt "An agent works on this computer through pc and needs the rights of an administrator." with administrator privileges']
def admin(on):  # from now on sudo asks nobody for a password. The system itself asks for it once more to allow that. What it said when it did not work. The windows of the system (its settings, an installer) go on asking the person
    import pwd; me = pwd.getpwuid(os.getuid()).pw_name; f = '/etc/sudoers.d/pc-' + re.sub(r'\W', '_', me)
    if not re.fullmatch(r'[A-Za-z_][\w.-]*', me): return f'the name {me!r} cannot be written into the rules'
    do_ = f"""set -e; t=$(mktemp); trap 'rm -f "$t"' EXIT; echo '{me} ALL=(ALL:ALL) NOPASSWD: ALL' >"$t"; /usr/sbin/visudo -cqf "$t"; install -m 440 -o root -g wheel "$t" {f}""" if on else f'rm -f {f}'
    r = subprocess.run(as_root(['sh', '-c', do_]), stdin=subprocess.DEVNULL, capture_output=True, text=True); return '' if not r.returncode else (r.stderr or r.stdout).strip()[-300:] or f'it ended with {r.returncode}'
def start(what, args=(), root=False):  # a program, a file, a folder or an address. ROOT: with the rights of an administrator
    args = [*args]; what = os.path.expanduser(what) if what.startswith('~') else what
    if root: return run(as_root([inside_of(what) if what.endswith('.app') else what, *args]))  # not through the system's own way of starting, which knows only this person
    if what.endswith('.app') and os.path.isdir(what):
        f = os.path.realpath(inside_of(what)); mine = lambda: [p for p in everybody() if file(p) == f]; was = mine(); [d.pop(p, None) for p in was for d in (EMPTY, CLOSED)]
        things = [thing(x) for x in args]; more = args if None in things else []  # files and addresses are told to the program, also to one that is running. Options only count when it starts
        flag = ['--force-renderer-accessibility'] if made_of_chromium(what) and '--force-renderer-accessibility' not in more else []
        r = subprocess.Popen(['open', *(['-n'] if was and more else []), '-a', what, *([] if more else things), *(['--args', *flag, *more] if flag or more else [])], text=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        t = time.monotonic(); new_ = not was and unproven(what)
        while time.monotonic() - t < (60 if new_ else 20):
            c = r.poll()
            if c: raise OSError(r.stderr.read().strip()[:200] or 'the system refused')
            if new_ and (q := asked_first()): raise OSError(f'the system asks first: "{q[0]}" Answer it if that is what is wanted, and it goes on by itself: pc click coreservicesuiagent {" | ".join(q[1])}')
            if (n := [p for p in mine() if p not in was]) and (not new_ or any(s.pid in n for s in stack())): return n[0]
            if c == 0 and was: return 0  # it was running already: nobody waits for a new process
            if c == 0 and time.monotonic() - t > (55 if new_ else 3): return 0
            time.sleep(.03)
        raise OSError(NOT_YET)
    if re.match(r'\w[\w+.-]+:', what) and not os.path.exists(what) or os.path.isdir(what) or os.path.isfile(what) and not os.access(what, os.X_OK) or re.search(r'\.(command|txt|pdf|png|jpe?g|html?|docx?|xlsx?)$', what):
        try: r = subprocess.run(['open', what, *(['--args', *args] if args else [])], capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=20)
        except subprocess.TimeoutExpired: raise OSError(NOT_YET) from None
        r.returncode and refuse(r.stderr); return 0
    return run([what, *args])
def refuse(t): raise (FileNotFoundError if 'does not exist' in t or 'nable to find' in t else OSError)(t.strip()[:200])
def made_of_chromium(p): return any(glob.glob(os.path.join(p, 'Contents/Frameworks', n)) for n in ('Electron Framework.framework', '*Chrome Framework.framework', '*Chromium Framework.framework', 'Microsoft Edge Framework.framework', 'Brave Browser Framework.framework', 'Vivaldi Framework.framework'))
def script(t):
    try: r = subprocess.run(['osascript', '-e', t], capture_output=True, text=True, timeout=5); return r.stdout.strip() if not r.returncode else ''
    except (OSError, subprocess.SubprocessError): return ''
def volume(to=None, mute=None):
    if to is not None: script(f'set volume output volume {max(0, min(100, int(to)))}')
    if mute is not None: script(f'set volume output muted {str(bool(mute)).lower()}')
    m = re.search(r'output volume:(\d+).*output muted:(\w+)', script('get volume settings')); return (int(m[1]), m[2] == 'true') if m else None
def locked(): d = take(CG.CGSessionCopyCurrentDictionary()); return bool(d is None or d.get('CGSSessionScreenIsLocked') or d.get('kCGSSessionOnConsoleKey') is False)
def wake():  # a dark screen comes on. One that wants a password goes on wanting it
    try: io_ = lib('IOKit'); sig(io_.IOPMAssertionDeclareUserActivity, INT, PTR, UINT, PTR); io_.IOPMAssertionDeclareUserActivity(cs('pc'), 0, byref(UINT()))
    except (OSError, AttributeError): pass
    for d in (3, -3): send([('by', d, 0)]); time.sleep(.05)
def answerable():  # the program that the system asks the person about: the terminal or the agent pc was started from
    f = getattr(SYS, 'responsibility_get_pid_responsible_for_pid', None); p = f(os.getpid()) if f else 0; q = file(p) if p and p > 0 else ''; m = re.search(r'([^/]+)\.app/', q); return m[1] if m else os.path.basename(q) or 'the program that starts pc'
def missing():  # what pc check says about the parts of this system that it stands on. What is not allowed yet is asked for: the system then shows the person where
    who = answerable(); at_ = lambda page: f'switch on "{who}" in System Settings, Privacy & Security, {page}, then start {who} again'; out = []; say = lambda what, ok, else_: out.append(f'{what}: ok' if ok else f'{what}: NOT working, {else_}')
    a = bool(AX.AXIsProcessTrusted()); p = bool(CG.CGPreflightScreenCaptureAccess() & 1)
    if not a:
        with pool(): needs(); AX.AXIsProcessTrustedWithOptions(msg('NSDictionary', 'dictionaryWithObject:forKey:', YES, cs('AXTrustedCheckOptionPrompt')))
    elif not p: CG.CGRequestScreenCaptureAccess()  # one question at a time
    say('controls of programs, mouse and keys', a, at_('Accessibility')); say('pictures of the screen', p, at_('Screen & System Audio Recording')); return out

# ---- reading text in a picture
FINER = 2; ONE_READER = threading.Lock(); EAST = '\u3040-\u30ff\u3400-\u9fff\uac00-\ud7a3\uff00-\uffef\u3000-\u303f'
def eastern():  # which of the scripts of the East the person reads: the reader has a model of its own for each, and one for all the others
    a = [str(x) for x in pref('AppleLanguages', 'NSGlobalDomain') or pref('AppleLanguages', '.GlobalPreferences') or []]; return next(({'zh': 'zh-Hant' if re.search('Hant|TW|HK', x) else 'zh-Hans', 'ja': 'ja-JP', 'ko': 'ko-KR'}[x[:2]] for x in a if x[:2] in ('zh', 'ja', 'ko')), None)
OWN = {'ja-JP': '\u3040-\u30ff', 'ko-KR': '\uac00-\ud7a3', 'zh-Hans': '\u3400-\u9fff', 'th-TH': '\u0e00-\u0e7f', 'ar-SA': '\u0600-\u06ff'}  # signs the first reader knows nothing of. It has the Latin and the Cyrillic ones
def tongue(want):  # which reader finds WANT. The first one is three times as quick as those of the East, and nobody needs both for one word
    k = 'all' if want is None else next((k for k, signs in OWN.items() if re.search(f'[{signs}]', want)), 'en-US'); return eastern() or k if k == 'zh-Hans' else k
def read(g, lang='all'):  # the lines of text in a gray picture, each as [(word, x, y, width, height)]
    if min(g.size) < 4 or (e := g.getextrema())[1] - e[0] < 12: return []  # nothing at all is written there
    needs('Vision'); W, H = g.size; b = C.create_string_buffer(g.tobytes(), W * H); s = CG.CGColorSpaceCreateDeviceGray(); c = CG.CGBitmapContextCreate(b, W, H, 8, W, s, 0); im = CG.CGBitmapContextCreateImage(c); east = eastern()
    try:
        with ONE_READER, pool():
            if lang != 'all': return [r for _, r in seen_in(im, W, H, list(dict.fromkeys([lang, 'en-US'])))]
            got = seen_in(im, W, H, ['en-US'])
            if east or not got or any(sure < .5 for sure, _ in got):  # signs of the East are taken for letters by the first one, and it is not sure of them. These lines are taken from the other
                mid = lambda r: (sum(x[2] + x[4] / 2 for x in r) / len(r), min(x[1] for x in r), max(x[1] + x[3] for x in r), max(x[4] for x in r))
                def meets(r, those): y, l, z, h = mid(r); return any(abs(y - m[0]) < max(h, m[3]) / 2 and l < m[2] and m[1] < z for m in map(mid, those))
                other = [r for _, r in seen_in(im, W, H, [east or 'zh-Hans', 'en-US'])]; there_ = [r for r in other if re.search(f'[{EAST}]', ''.join(x[0] for x in r))]; got = [(a, r) for a, r in got if not meets(r, there_)]; old = [r for _, r in got]; got += [(1, r) for r in other if r in there_ or not meets(r, old)]
            return [r for _, r in got]
    finally: CG.CGImageRelease(im); CG.CGContextRelease(c); CF.CFRelease(s)
def seen_in(im, W, H, langs):  # [(how sure, the words of a line)]
    q = msg(msg(msg('VNRecognizeTextRequest', 'alloc'), 'init'), 'autorelease'); msg(q, 'setRecognitionLevel:', 0, r=None, t=(LONG,)); msg(q, 'setUsesLanguageCorrection:', 0, r=None, t=(C.c_ubyte,)); l = cf(langs); msg(q, 'setRecognitionLanguages:', l, r=None); CF.CFRelease(l); out = []
    h = msg(msg(msg('VNImageRequestHandler', 'alloc'), 'initWithCGImage:options:', im, msg('NSDictionary', 'dictionary')), 'autorelease'); msg(h, 'performRequests:error:', msg('NSArray', 'arrayWithObject:', q), None, r=C.c_ubyte)
    for o in listed(msg(q, 'results')):
        t = next(iter(listed(msg(o, 'topCandidates:', 1, t=(ULONG,)))), None)
        if not t: continue
        text = py(msg(t, 'string')); row = []
        for m in re.finditer(rf'[{EAST}]|[^\s{EAST}]+', text):
            v = msg(t, 'boundingBoxForRange:error:', Span(u16(text, m.start()), u16(m[0], len(m[0]))), None, t=(Span, PTR))
            if v: f = msg(v, 'boundingBox', r=Rect); row.append((m[0], f.x * W, (1 - f.y - f.h) * H, f.w * W, f.h * H))
        if row: out.append((msg(t, 'confidence', r=C.c_float), row))
    return out
def u16(t, i): return len(t[:i].encode('utf-16-le')) // 2  # places in a text are counted here so that a rare sign is two
def from16(t, i): return len(t.encode('utf-16-le')[:2 * i].decode('utf-16-le', 'ignore'))

# ---- controls: what they are
ROLE = {'AX' + n: r for r, ns in {'button': 'Button DisclosureTriangle ColorWell DockItem', 'link': 'Link', 'statictext': 'StaticText Heading', 'image': 'Image', 'textfield': 'TextField TextArea DateTimeArea DateField TimeField', 'checkbox': 'CheckBox', 'radiobutton': 'RadioButton', 'combobox': 'PopUpButton ComboBox', 'menubutton': 'MenuButton', 'menubar': 'MenuBar', 'menuitem': 'MenuBarItem MenuItem', 'menu': 'Menu', 'slider': 'Slider', 'incrementor': 'Incrementor', 'progressbar': 'ProgressIndicator BusyIndicator LevelIndicator RelevanceIndicator', 'scrollbar': 'ScrollBar', 'separator': 'Splitter',
        'group': 'Group ScrollArea SplitGroup RadioGroup LayoutArea LayoutItem Browser Grid Matte Page Ruler Popover', 'tablist': 'TabGroup', 'toolbar': 'Toolbar', 'window': 'Window', 'dialog': 'Sheet Drawer', 'table': 'Table', 'outline': 'Outline', 'list': 'List', 'row': 'Row', 'cell': 'Cell', 'document': 'WebArea', 'application': 'Application', 'tooltip': 'HelpTag', 'none': 'Column ValueIndicator Handle'}.items() for n in ns.split()}
SUB = {'AXSwitch': 'switch', 'AXToggle': 'switch', 'AXTabButton': 'tab', 'AXOutlineRow': 'treeitem', 'AXSortButton': 'column', 'AXDialog': 'dialog', 'AXSystemDialog': 'dialog', 'AXSeparatorDockItem': 'separator', 'AXIncrementArrow': 'button', 'AXDecrementArrow': 'button'}
FOLDS = 'button link menubutton combobox treeitem row option cell column tab checkbox switch'.split()
NAMES = {'AXCloseButton': 'Close', 'AXMinimizeButton': 'Minimize', 'AXZoomButton': 'Maximize', 'AXFullScreenButton': 'Maximize', 'AXIncrementArrow': 'More', 'AXDecrementArrow': 'Less'}  # what says nothing of itself
BASE_ = tuple('AX' + n for n in 'Role Subrole Title Description Value Position Size Enabled Focused Selected Expanded Children Identifier PlaceholderValue TitleUIElement Help DOMIdentifier Required ElementBusy'.split())
PEEKED = {}  # what was already asked on the way down, for the levels below in the same reading. Whoever asks anew (tops, or a look at one thing alone) gets nothing from it: the list may have moved in between, and a drag took the file that had come to that place
def raw(e, keep=False):
    if v := PEEKED.pop(e, None):
        if time.monotonic() - v[0] < 1.5:
            if keep: PEEKED[e] = v
            return v[1]
    v = several(e, BASE_)
    if keep and v: len(PEEKED) > 20000 and PEEKED.clear(); PEEKED[e] = time.monotonic(), v
    return v
class From:  # what the thing a control lies in has to say about it: its role, what can be seen of it, whether it is chosen, the text it is a piece of
    __slots__ = 'role clip chosen text at'.split()
    def __init__(s, *a): s.role, s.clip, s.chosen, s.text, s.at = *a, time.monotonic()
CAME = {}  # a control -> where it was found
def both(a, b): x, y = max(a[0], b[0]), max(a[1], b[1]); return x, y, max(0, min(a[0] + a[2], b[0] + b[2]) - x), max(0, min(a[1] + a[3], b[1] + b[3]) - y)
CLIPS = ('AXScrollArea', 'AXWebArea', 'AXWindow', 'AXSheet')
def open_side(b): return b[0], b[1], b[2] + 4000, b[3] + 4000  # what a window that is too small cuts off at its right and at its lower edge cannot be scrolled to: a larger window shows it
COLUMNS = ('AXOutline', 'AXTable')
def titles(e, clip, child=None):  # (the bar with the titles of the columns, what of CLIP can be seen below it). It lies over the list of a program: what has moved under it can neither be seen nor reached, though the list still tells its place. The Finder says of the bar that it is 0 high, and of the titles in it the truth
    z = get(e, 'AXHeader')
    if not isinstance(z, El) or z == child: return z, clip
    low = max((b[1] + b[3] for k in (z, *(get(z, 'AXChildren') or ())[:1]) if (b := box(k))), default=0); return z, (clip[0], low, clip[2], clip[1] + clip[3] - low) if clip[1] < low < clip[1] + clip[3] else clip
def whence(e):  # for one that was not found from above, or some time ago
    f = CAME.get(e)
    if f and time.monotonic() - f.at < 2: return f
    clip, role, chosen, u = open_side(screen()), '', False, e
    for i in range(25):
        below, u = u, get(u, 'AXParent')
        if not u: break
        v = several(u, ('AXRole', 'AXSubrole', 'AXPosition', 'AXSize', 'AXSelected', 'AXDOMIdentifier')) or [None] * 6
        if not i: role, chosen = kind_(v[0], v[1]), v[0] == 'AXRow' and v[4] is True
        if v[0] in CLIPS and v[2] and v[3]: clip = both(clip, (*v[2], *v[3]) if v[0] in CLIPS[:2] else open_side((*v[2], *v[3])))
        if v[0] in COLUMNS and v[5] is None: clip = titles(u, clip, below)[1]
        if v[0] in ('AXWindow', 'AXSheet', 'AXApplication', 'AXMenuBar'): break
    f = CAME[e] = From(role, clip, chosen, ''); return f
def kind_(role, sub): return SUB.get(sub) or ROLE.get(role, 'unknown')
def tidy(t): return re.sub('[\ue000-\uf8ff\u200e\u200f\u202a-\u202e\u2066-\u2069]+', '', t).strip(' \n') if isinstance(t, str) else ''  # without the letters of a font that holds only little pictures, and without signs for the direction
def stands_in(kids, deep=4):  # what is written in a cell or a row, with its place; and whether it can be unfolded: None, True (it is), False
    out, fold = [], None
    for k in kids[:12]:
        v = raw(k, True)
        if not v: continue
        role, title, says, value, at_, size, below = v[0], v[2], v[3], v[4], v[5], v[6], v[11]
        if role == 'AXDisclosureTriangle': fold = bool(value); continue
        t = tidy(value) if role in ('AXStaticText', 'AXTextField', 'AXTextArea', 'AXPopUpButton', 'AXHeading') else ''; t = t or tidy(title) or (tidy(says) if role != 'AXImage' or not below and len(kids) == 1 else '')
        if t: out.append((t, (*(at_ or (0, 0)), *(size or (0, 0))))); continue
        if deep and below: a, b = stands_in(below, deep - 1); out += a; fold = b if fold is None else fold
    return out, fold
def number_as(v): return None if v is None or isinstance(v, (str, bool, El, tuple, list)) else str(v) if isinstance(v, Day) else str(int(v)) if v == int(v) else repr(round(v, 6))
def dated(e):  # the date in Safari or Firefox that this is a part of
    for _ in range(4):
        e = get(e, 'AXParent')
        if not isinstance(e, El): return None
        if (r := get(e, 'AXRole')) == 'AXDateTimeArea' or r == 'AXGroup' and sum(get(k, 'AXRole') == 'AXIncrementor' for k in get(e, 'AXChildren') or ()) > 1: return e
def date_parts(e, deep=3): return [q for k in get(e, 'AXChildren') or [] for q in ([k] if get(k, 'AXRole') == 'AXIncrementor' else date_parts(k, deep - 1) if deep else [])]
PARTS = {'month': 12, 'day': 31, 'year': 275760, 'hour': 23, 'hours': 23, 'minutes': 59, 'seconds': 59}
@functools.cache
def date_words():  # what Safari calls these parts, for each language: {its word: how far that part goes}
    import plistlib; out = []
    for f in glob.glob('/System/Library/Frameworks/WebKit.framework/Versions/A/Frameworks/WebCore.framework/Versions/A/Resources/*.lproj/Localizable.strings'):
        try: t = plistlib.load(open(f, 'rb')); out.append({t[k].lower(): n for k, n in PARTS.items() if k in t})
        except (OSError, ValueError, AttributeError, plistlib.InvalidFileException): pass
    return out
SOME = 300  # what a long list costs are its cells: more of them are told only as far as they can be seen
def look(es, full=False, secs=2.0, off=(0, 0), menus=False, b=None, panes=()):
    """What these elements are: [(node or None, [what lies in it])]. A node has the words of pc; what has no size is left out, but for MENUS."""
    end = time.monotonic() + secs; patience(min(secs, 1.5)); out = []; len(es) == 1 and PEEKED.clear()
    for e in es:
        if time.monotonic() > end: out.append((None, [])); continue
        try: out.append(tell(e, full, menus))
        except TimeoutError:
            if not any(n for n, _ in out): raise
            out.append((None, []))
    return out
def tell(e, full, menus):
    if isinstance(e, Said): return e.node()
    v = raw(e)
    if not v or not v[0]: return None, []
    role, sub, title, says, value, at_, size, on, focus, chosen, open_, kids, aid, hint, label, help_, dom, need, busy = v; k = kind_(role, sub); f = whence(e); kids = [x for x in kids or [] if isinstance(x, El)]; more = {}
    if k == 'none': return None, []
    x, y = at_ or (0, 0); w, t = size or (0, 0); nowhere = w <= 0 or t <= 0; bar_ = role in ('AXMenuBar', 'AXMenuBarItem', 'AXMenu', 'AXMenuItem')
    if nowhere and not kids and not menus: return None, []
    box_ = (int(x), int(y), int(w), int(t)); clip = f.clip if not nowhere else (0, 0, 0, 0); states = []; name = tidy(title); text_ = ''; fold = None; cls_ = role
    if role == 'AXList' and not sub and f.role != 'menu' and dom is not None: k = 'listbox'  # <select> with several lines; other lists of a page say what kind they are
    if f.role == 'listbox' and k in ('statictext', 'group', 'row'): k = 'option'; name = name or tidy(value)
    if role == 'AXImage' and chosen is not None and f.role in ('list', 'group', 'listbox', 'outline'): k = 'option'  # a file in a window of the Finder
    pair = role == 'AXGroup' and f.role == 'list' and dom is None and len(kids) == 2 and (z := raw(kids[1], True)) and z[0] == 'AXTextField' and (raw(kids[0], True) or [''])[0] == 'AXImage'
    if pair: k, chosen = 'option', z[9]  # and one that it shows in a column
    if role == 'AXRow' and sub != 'AXOutlineRow': k = 'option' if sum(1 for q in kids if (z := raw(q, True)) and z[0] == 'AXCell') == 1 else 'row'
    if role == 'AXCell' and f.role in ('option', 'treeitem'): k = 'group'
    date_ = role == 'AXGroup' and dom is not None and len(kids) > 1 and (z := raw(kids[0], True)) and z[0] == 'AXIncrementor' and (z := several(kids[0], ('AXMaxValue', 'AXValueDescription'))) and z[0] is None and isinstance(z[1], str)
    if date_: k = 'textfield'  # to Firefox a date is a group, and no part of it says how far it goes
    if k in ('treeitem', 'cell', 'option', 'row') and not name:
        got, fold = stands_in(kids); parts = [p for p, _ in got]; name = ' '.join(parts[:1] if k in ('treeitem', 'option') else parts)[:2048] if k != 'row' else ''
        if k == 'treeitem' and got and got[0][1][2] > 0: box_ = tuple(map(int, got[0][1]))
    if k == 'statictext': name = tidy(value) if isinstance(value, str) and value else name or tidy(says)
    if not name and k != 'statictext': name = NAMES.get(sub) or tidy(says)
    if not name and isinstance(label, El) and k not in ('window', 'dialog', 'group', 'document', 'menu'):  # a menu would be called like the word it hangs from
        z = several(label, ('AXValue', 'AXTitle', 'AXDescription')) or (); name = next((tidy(q) for q in z if tidy(q)), '').rstrip(':')
    secret = sub == 'AXSecureTextField'
    if k == 'textfield': text_ = '' if secret else str(value).removeprefix('1970-01-01 ') if isinstance(value, Day) else value if isinstance(value, str) else ''; name = name or tidy(hint) or tidy(help_) or ('Search' if sub == 'AXSearchField' else '')
    elif k == 'combobox': text_ = value if isinstance(value, str) else ''
    elif k in ('slider', 'incrementor', 'progressbar', 'scrollbar'): text_ = number_as(value) or ''
    elif k == 'document': text_ = get(e, 'AXURL') or ''
    if k in ('button', 'menubutton', 'checkbox', 'switch', 'radiobutton', 'image') and not name: name = tidy(help_) if k != 'image' else ''
    if f.text and k in ('statictext', 'group') and (k == 'group' and not name or name in f.text): name = ''  # only a piece of the text of the field it lies in
    if k == 'incrementor' or k == 'slider' and full: z = several(e, ('AXMaxValue', 'AXValueDescription')) or (None, None); more['most'] = z[0] if isinstance(z[0], (int, float)) and abs(z[0]) < 1e15 else None; k == 'incrementor' and isinstance(z[1], str) and z[1] and (not text_ or not z[1].isdigit()) and (text_ := z[1] if text_ != '0' else '')
    if k == 'incrementor' and more['most'] is None and (up := dated(e)):  # WebKit and Firefox say of no part of a date how far it goes
        half = lambda t: '' if '/' in t else t.lower(); names = {half(tidy(get(q, 'AXDescription'))) for q in date_parts(up)}; more['most'] = next((w[name.lower()] for some in (lambda: (PARTS,), date_words) for w in some() if names - {''} <= w.keys()), None) if half(name) else 2  # the half of the day has no name in Safari, and is AM/PM in Firefox
        if not name: text_ = tidy(z[1])
        if more['most'] == 23 and '' in names: more['most'] = 12  # before noon and after it is a part of its own
    parts = date_parts(e) if dom is not None and (role == 'AXDateTimeArea' or date_) else []
    if parts and any(get(q, 'AXValue') in (0, None) for q in parts[:3]): text_ = ''  # it says today when nothing is in it
    edit = k == 'textfield' and (secret or bool(parts) or can_put(e, 'AXValue')); num = value if isinstance(value, (int, float)) and not isinstance(value, Day) else None
    if role == 'AXDisclosureTriangle': fold = bool(num)
    unfolds = open_ if isinstance(open_, bool) and k in FOLDS and (open_ or k == 'combobox' or truly_has(e, 'AXExpanded')) else fold
    if k == 'menuitem' and (z := next((q[6] for x in kids if (q := raw(x, True)) and q[0] == 'AXMenu'), None)): unfolds = z[0] > 0
    seen = (box_[0], box_[1] + box_[3] // 2, box_[2], 1) if dom is None and k in ('treeitem', 'option', 'row', 'cell') else box_  # an entry of a list is taken at its middle: where the titles or the edge leave only a strip of it, it has to be brought into sight first
    for s, yes in (('disabled', on is False and k not in ('statictext', 'group', 'window', 'dialog', 'document', 'image', 'separator', 'list', 'scrollbar', 'toolbar')), ('secure', secret), ('offscreen', nowhere or not bar_ and min(both(seen, clip)[2:]) < 1), ('focused', focus is True), ('required', need is True), ('checked', k in ('checkbox', 'switch', 'radiobutton') and num == 1), ('indeterminate', k == 'checkbox' and num == 2), ('expanded', unfolds is True), ('collapsed', unfolds is False), ('selected', chosen is True and k != 'menuitem' or k == 'tab' and num == 1 or k == 'cell' and f.chosen), ('readonly', k == 'textfield' and not edit), ('busy', busy is True), ('haspopup', k == 'menubutton')): yes and states.append(s)
    if k in ('window', 'dialog') and get(e, 'AXModal') is True: states.append('modal')
    if k == 'menuitem' and role == 'AXMenuItem':
        z = several(e, ('AXMenuItemMarkChar', 'AXMenuItemCmdChar', 'AXMenuItemCmdModifiers', 'AXMenuItemCmdVirtualKey', 'AXMenuItemCmdGlyph')) or [None] * 5
        if z[0]: states.append('checked')
        if full and (key := shortcut(*z[1:])): more['keys'] = key
        if not name: k = 'separator'
    can = []; add = can.append
    if k in ('button', 'link', 'menuitem', 'checkbox', 'radiobutton', 'switch', 'tab', 'menubutton', 'option', 'treeitem', 'cell', 'combobox', 'column', 'incrementor'): add('Click')
    if k in ('checkbox', 'switch'): add('Toggle')
    if unfolds is not None or k in ('combobox', 'menubutton'): add('Expand'); add('Collapse')
    if k in ('combobox', 'tab', 'option', 'radiobutton', 'treeitem'): add('Select')
    if edit or k in ('slider', 'incrementor') or role == 'AXComboBox': add('SetValue')
    if edit or role == 'AXComboBox': add('TypeText')
    if role == 'AXScrollArea' or k == 'scrollbar': add('Scroll')
    if k not in ('window', 'dialog', 'menubar'): add('ScrollTo')
    if k in ('textfield', 'button', 'checkbox', 'radiobutton', 'combobox', 'slider', 'incrementor', 'link', 'switch', 'menubutton', 'table', 'outline', 'listbox', 'list'): add('SetFocus')
    hollow = not (kids or name or text_) and (role == 'AXWebArea' or role == 'AXScrollArea' and dom is None and w > 200 and t > 200) and AWAKE.get(process_of(e))  # where the page of a browser will be: for some ten ms after another tab has come to the front there is nothing in it
    if hollow: k = 'document'; add('Click')
    if full and name and help_: more['says'] = tidy(help_)
    node = {'role': k, 'name': name[:2048] or None, 'value': text_[:2048] or None, 'states': states, 'bounds': dict(zip(('x', 'y', 'width', 'height'), box_)) if not nowhere else {'x': 0, 'y': 0, 'width': 0, 'height': 0}, 'available_actions': can, 'aid': 'RootWebArea' if role == 'AXWebArea' or hollow else tidy(dom) or tidy(aid) or None, 'cls': '49' if role == 'AXScrollArea' else '12' if parts else cls_, 'ifs': (), 'n': len(kids), **more}
    if pair or k in ('statictext', 'slider', 'progressbar', 'scrollbar', 'separator') and role != 'AXHeading' or k == 'button' and len(kids) > 8 or k == 'combobox' and not menus or k == 'textfield' and role == 'AXTextField' and dom is not None and not any((raw(q, True) or [''])[0] in ('AXIncrementor', 'AXButton', 'AXDateField') for q in kids[:3]): kids = []
    each = 1 if dom is not None else len(get(e, 'AXColumns') or 'x') if role in COLUMNS else 3 if role == 'AXList' and len(kids) * 3 > SOME and (raw(kids[0], True) or [''])[0] == 'AXGroup' else 1  # a row of nine columns costs twenty questions: Activity Monitor with the processes of everybody took more time than there was, and its search field was never told. A file in a column of the Finder costs three
    if len(kids) * each > SOME: node['long'] = True
    inner = both(f.clip, box_ if role in CLIPS[:2] else open_side(box_)) if role in CLIPS and not nowhere else f.clip; piece = text_ if k == 'textfield' else f.text; len(CAME) > 60000 and CAME.clear(); head = None
    if role in COLUMNS and dom is None: head, inner = titles(e, inner)
    for q in kids[:SOME]: CAME[q] = From(k, inner, k in ('row', 'option', 'treeitem') and chosen is True, piece)
    if head: CAME[head] = From(k, f.clip, False, '')
    return node, kids
def shortcut(sign, mods, virtual, glyph):  # as it is pressed: Cmd+Shift+S
    names = {51: 'Backspace', 117: 'Delete', 36: 'Return', 48: 'Tab', 53: 'Escape', 49: 'Space', 123: 'Left', 124: 'Right', 125: 'Down', 126: 'Up', 115: 'Home', 119: 'End', 116: 'PageUp', 121: 'PageDown', **{CODES[f'f{i}']: f'F{i}' for i in range(1, 21)}}; k = names.get(virtual) or ('Space' if sign == ' ' else tidy(sign).upper()); m = mods if isinstance(mods, int) else 0
    if not k or not k.isprintable() or glyph == 28 or m & 24 == 24: return ''  # a key that few keyboards have, or one with fn: that one goes by its name
    return '+'.join([*(n for n, on in (('Control', m & 4), ('Alt', m & 2), ('Shift', m & 1), ('Cmd', not m & 8)) if on), k])
MENU_ = tuple('AX' + n for n in 'Title Children MenuItemCmdChar MenuItemCmdModifiers MenuItemCmdVirtualKey MenuItemCmdGlyph'.split())
SERVICES = set('Services|Dienste|Dịch vụ|Layanan|Palvelut|Perkhidmatan|Serveis|Servicii|Servicios|Servisler|Servizi|Serviços|Služby|Storitve|Szolgáltatások|Tjenester|Tjänster|Usluge|Usługi|Voorzieningen|Υπηρεσίες|Служби|Службы|שירותים|خدمات|सेवाएँ|บริการ|サービス|服务|服務|서비스'.split('|'))  # the menu with what other programs offer, in the languages of macOS. The system only fills it when somebody asks: that takes up to 3 s in every program
def menus(h, secs=8):  # all that is in the menus of a program, without opening them. Not the first one, which belongs to the system: whoever clicks a row called Sleep does not mean the Sleep in there, and it tells what was opened lately. "Apple > Sleep" finds it all the same. -> [(word, [what is below])]. Behind a tab its keys. One question for each entry: one that has only just started takes long for every answer
    end = time.monotonic() + secs; patience(2)
    def sure(f, *a):
        while True:
            try: return f(*a)
            except TimeoutError:
                if time.monotonic() > end: raise
    def below(ms, deep):  # MS: the menu itself, which has no name
        out = []
        for k in [k for m in ms for k in sure(get, m, 'AXChildren') or []]:
            if time.monotonic() > end: break
            t, more, *z = sure(several, k, MENU_) or [None] * 6
            if (t := tidy(t)) and not (more and deep == 4 and t in SERVICES): keys = shortcut(*z); out.append((t + (f'\t{keys}' if keys else ''), below(more, deep - 1) if more and deep else []))
        return out
    try: top = [sure(several, e, MENU_[:2]) for e in (sure(get, sure(get, app(pid(h)), 'AXMenuBar'), 'AXChildren') or [])[1:]]; return [(tidy(v[0]), below(v[1] or [], 4)) for v in top if v and tidy(v[0])]
    except TimeoutError: return []
class Said:  # a control that is none: the little explanation, which tells nothing of itself. Its words belong to the thing under the pointer
    def __init__(s, text, b): s.text, s.b = text, b
    def node(s): return {'role': 'tooltip', 'name': s.text, 'value': None, 'states': [], 'bounds': dict(zip(('x', 'y', 'width', 'height'), s.b)), 'available_actions': [], 'aid': None, 'cls': 'AXHelpTag', 'ifs': (), 'n': 0}, []
def listening(): return True  # programs tell of their controls whenever they are asked. Only what is built on Chromium wants to be told that somebody will (awake)
AWAKE = {}  # a program that was asked -> is it built on Chromium?
def awake(p):
    if p in AWAKE: return
    len(AWAKE) > 300 and AWAKE.clear(); m = re.match(r'.*?\.app(?=/)', file(p)); AWAKE[p] = bool(m and made_of_chromium(m[0]))
    if AWAKE[p]: put(app(p), 'AXManualAccessibility', True) or put(app(p), 'AXEnhancedUserInterface', True)
PAGES = {}  # a window of a program built on Chromium -> the title under which its page was there
def page_in(e, deep=0):  # a dozen questions
    r = get(e, 'AXRole'); return r == 'AXWebArea' or deep < 15 and r not in ('AXToolbar', 'AXTabGroup', 'AXButton', 'AXTextField', 'AXPopUpButton', 'AXMenuBar') and any(page_in(k, deep + 1) for k in get(e, 'AXChildren') or [])
def tops(h, secs=2.0):  # the control that is this window, and the menu bar of its program behind it
    s = win(h); PEEKED.clear()
    if not s: return []
    patience(min(secs, 1.0))
    if h >= BARE: m = get(app(s.pid), 'AXMenuBar'); return [m] if m else []
    if s.kind == 'desktop': return [k for k in get(app(s.pid), 'AXChildren') or [] if get(k, 'AXRole') == 'AXScrollArea']
    if s.kind == 'dock':
        if s.y or s.t > 60: return get(app(s.pid), 'AXChildren') or []
        p = front_process(); return [m for q in dict.fromkeys([p, *(r[1] for r in rows(CG.CGWindowListCopyWindowInfo(1, 0)) if r[2] == 25)]) for n in (('AXMenuBar',) if q == p else ()) + ('AXExtrasMenuBar',) if q and (m := get(app(q), n))]
    if s.kind == 'hint' or s.kind == 'menu':
        e = same_window(h, s.pid, s.box)
        if s.kind == 'menu': e = e or menu_there(s.pid, s.box); return [e] if e else []
        if e and (v := raw(e)) and (t := next((tidy(q) for q in (v[4], v[2], v[3]) if tidy(q)), '') or ' '.join(q for q, _ in stands_in(v[11] or [])[0])): return [Said(t, s.box)]
        if t := explains(hit(app(s.pid), *pointer())): return [Said(t, s.box)]
        g = grab(*s.box)
        if HINTS.get(h, ('',))[0] != g:  # it is only drawn: then it is read as it is drawn, and anew when the same window shows the next one
            from PIL import Image; w, t = s.w * FINER, s.t * FINER; HINTS[h] = g, ' '.join(x[0] for l in read(Image.frombuffer('RGB', (s.w, s.t), g, 'raw', 'BGRX', 0, 1).convert('L').resize((w, t))) for x in l)
        return [Said(HINTS[h][1], s.box)] if HINTS[h][1] else []
    awake(s.pid); e = same_window(h, s.pid, s.box)
    if e and AWAKE.get(s.pid) and s.kind == 'window' and PAGES.get(h) != s.title:  # another tab has come to the front: it has its title already, but still shows the page before it and tells of none
        end = time.monotonic() + min(secs, 1)
        while not page_in(e) and time.monotonic() < end: time.sleep(.03)
        len(PAGES) > 300 and PAGES.clear(); PAGES[h] = s.title
    bar = get(app(s.pid), 'AXMenuBar') if e and s.kind != 'tool' else None; return [x for x in (e, bar) if x]
HINTS = {}; KNOWN.append(HINTS)
def menu_there(p, b):  # the menu that lies there. It is a part of the thing it came out of: that has the cursor, or lies beside it or under it
    def of(e):
        for _ in range(6):
            if not e: return None
            for m in (e, get(e, 'AXShownMenuUIElement'), *(get(e, 'AXChildren') or ())[:3]):
                if isinstance(m, El) and get(m, 'AXRole') == 'AXMenu' and (q := box(m)) and min(both(q, b)[2:]) > 4: return m
            e = get(e, 'AXParent')
    x, y = pointer(); a = app(p); m = b[0] + b[2] // 2
    for e in (lambda: get(a, 'AXFocusedUIElement'), lambda: hit(a, x, y), *(lambda i=i: hit(a, m, i) for i in (b[1] - 12, *range(b[1] + 10, b[1] + b[3], 20), b[1] + b[3] + 12))):
        try:
            if q := of(e()): return q
        except TimeoutError: return None
def shift(h): return 0, 0
def box(e, off=(0, 0)):
    if isinstance(e, Said): return e.b
    v = several(e, ('AXPosition', 'AXSize')); return tuple(int(n) for n in (*v[0], *v[1])) if v and v[0] and v[1] else None
def parent(e): return get(e, 'AXParent') if isinstance(e, El) else None
def explains(e):  # the words of the little explanation that comes up when the pointer rests on a control, or on what lies in it
    for _ in range(4):
        if e and (t := get(e, 'AXHelp')): return t
        e = e and get(e, 'AXParent')
    return ''
def at(x, y, h):  # the innermost control at a point of this window
    p = pid(h); e = hit(app(p) if p else ALL, x, y); return e if e else None
def in_sight(e, off, secs):  # of a list with very many entries those that can be seen
    end = time.monotonic() + secs
    for n in ('AXVisibleRows', 'AXVisibleCells', 'AXVisibleChildren'):
        if (v := get(e, n)) and len(v) <= 2000: kids = v; break
    else:
        kids = []; f = whence(e); clip = both(f.clip, box(e) or f.clip); seen = False
        for k in get(e, 'AXChildren') or []:
            if time.monotonic() > end: break
            b = box(k); hit_ = bool(b) and min(both(b, clip)[2:]) > 0; seen = seen or hit_; hit_ and kids.append(k)
            if seen and b and b[1] > clip[1] + clip[3] and len(kids) > 5: break  # they lie one below the other
    f = whence(e); v = several(e, ('AXRole', 'AXSubrole', 'AXDOMIdentifier')) or (None,) * 3; k = kind_(*v[:2]); b = box(e); inner = both(f.clip, b) if b else f.clip; head = None
    if v[0] in COLUMNS and v[2] is None: head, inner = titles(e, inner)
    for q in kids: CAME[q] = From(k, inner, False, '')
    if head and head not in kids: kids = [head, *kids]
    if head: CAME[head] = From(k, f.clip, False, '')
    return kids
def all_in(e, secs=1.0): return [k for k in get(e, 'AXChildren') or [] if isinstance(k, El)]  # also of a long one, of which look() shows only what is in sight
def first_words(e, deep=4):  # of a row: what stands in its first cell that says anything
    role, value, title, kids = several(e, ('AXRole', 'AXValue', 'AXTitle', 'AXChildren')) or (None,) * 4
    return role in ('AXStaticText', 'AXTextField') and tidy(value) or tidy(title) or next((t for k in (kids or ())[:6] if deep and (t := first_words(k, deep - 1))), '')
def named_in(e, secs=1.5, most=6000, want=''):  # [(element, its name)]: all that lies in a long list, seen or not. Each name costs up to 7 ms, and most lists are in order: there WANT is found by halving the way, and what stands beside it is not read
    end = time.monotonic() + secs; out = []; rows = (get(e, 'AXRows') or all_in(e))[:most]; low, high = 0, len(rows); key = lambda t: [int(q) if i % 2 else q for i, q in enumerate(re.split(r'(\d+)', t.lower()))]
    while want and high - low > 4:
        m = (low + high) // 2; low, high = (m, high) if key(first_words(rows[m])) < key(want) else (low, m + 1)
    if want and (near := [(k, n) for k in rows[low:high + 2] if want.lower() in ((n := first_words(k)).lower(), n.lower().rpartition('.')[0])]): return near
    for k in rows:
        if time.monotonic() > end: break
        if n := first_words(k): out.append((k, n))
    return out
def focused():  # (the control with the cursor, its window)
    h = front(); p = pid(h) if h else front_process()
    if not p: return None, h
    patience(.6); awake(p); e = get(app(p), 'AXFocusedUIElement'); return (None if e and get(e, 'AXRole') in ('AXWindow', 'AXApplication', 'AXSheet') else e), h
def text(e, most=200000):  # all the text in it. None: it has none, or keeps it to itself
    v = raw(e)
    if not v or v[1] == 'AXSecureTextField': return None
    role, value = v[0], v[4]
    if role in ('AXList', 'AXTable', 'AXOutline'): return ', '.join(chosen_in(e))
    if role == 'AXWebArea' or not isinstance(value, str) and role in ('AXGroup', 'AXScrollArea'):
        a, z = get_raw(e, 'AXStartTextMarker'), get_raw(e, 'AXEndTextMarker')
        if a and z:
            q = CF.CFArrayCreate(None, (PTR * 2)(a, z), 2, KEEPS); r = PTR(); t = PTR()
            if not AX.AXUIElementCopyParameterizedAttributeValue(e, cs('AXTextMarkerRangeForUnorderedTextMarkers'), q, byref(r)) and r.value: AX.AXUIElementCopyParameterizedAttributeValue(e, cs('AXStringForTextMarkerRange'), r, byref(t)); CF.CFRelease(r.value)
            CF.CFRelease(q); got = take(t.value) if t.value else None
            if got: return got.replace('\ufffc', '')[:most]
        out = []; level = [(k, 0) for k in reversed(v[11] or [])]; end = time.monotonic() + 1.5
        while level and time.monotonic() < end and len(out) < 4000:
            k, d = level.pop(); q = raw(k)
            if q and q[0] in ('AXStaticText', 'AXTextArea', 'AXTextField'): out.append(q[4] if isinstance(q[4], str) else '')
            elif q and d < 12: level += [(x, d + 1) for x in reversed(q[11] or [])]
        return '\n'.join(x for x in out if x)[:most] if out else None
    if isinstance(value, str): return value[:most]
    return number_as(value) or role == 'AXIncrementor' and get(e, 'AXValueDescription') or None if role in ('AXSlider', 'AXIncrementor', 'AXDateTimeArea', 'AXProgressIndicator') else '' if role in ('AXTextField', 'AXTextArea', 'AXComboBox') else None
def get_raw(e, n): v = PTR(); return v.value if not AX.AXUIElementCopyAttributeValue(e, cs(n), byref(v)) else None
def when(t):  # '2027-03-14 09:30' as a moment
    m = re.match(r'(\d{4})-(\d\d?)-(\d\d?)(?:[T ](\d\d?):(\d\d))?', t); return Day(time.mktime((*map(int, m.groups()[:3]), int(m[4] or 0), int(m[5] or 0), 0, 0, 0, -1))) if m else None
def act(e, what, value=None):  # False: that control cannot do this
    if not isinstance(e, El): return False
    patience(.6); v = several(e, ('AXRole', 'AXSubrole', 'AXValue', 'AXExpanded')) or [None] * 4; role = v[0]; row = role == 'AXRow'
    if what == 'focus': return put(e, 'AXFocused', True)
    if what == 'show':
        end = time.monotonic() + .6
        while role == 'AXMenuItem' and not (box(e) or (0, 0, 0))[2] and time.monotonic() < end: time.sleep(.01)  # the menu it lies in is only just opening
        return 'AXScrollToVisible' in actions(e) and do(e, 'AXScrollToVisible') or reveal(e)
    if what == 'set':
        if isinstance(v[2], Day): d = when(value); return bool(d) and can_put(e, 'AXValue') and put(e, 'AXValue', d)
        if isinstance(v[2], (int, float)) and not isinstance(v[2], bool):
            try: n = float(value)
            except ValueError: return False
            for x in (int(n) if n == int(n) and isinstance(v[2], int) else n, value):  # Chromium says yes to a number, and only takes the word for it
                put(e, 'AXValue', x); end = time.monotonic() + .25
                while time.monotonic() < end:
                    if isinstance(q := get(e, 'AXValue'), (int, float)) and (abs(q - n) < 1e-6 or role == 'AXScrollBar' and q != v[2] and abs(q - n) < .02): time.sleep(BAR if role == 'AXScrollBar' else 0); return True  # a list stops at whole points
                    time.sleep(.01)
            return get(e, 'AXValue') != v[2] or stepped(e, n)  # it only stops at certain places, or takes nothing but steps
        if role in ('AXTextArea', 'AXTextField', 'AXComboBox') and not truly_has(e, 'AXDOMIdentifier'):  # of macOS itself
            if role == 'AXTextArea' or '/' in value and value[0] in '/~' and get(e, 'AXIdentifier') == 'saveAsNameTextField': return False  # see corrects(): there it is typed or pasted. And see for_name()
            put(e, 'AXFocused', True)  # and a field to search in hears of it only when the cursor is in it
        FILLED[0] = time.time(); return put(e, 'AXValue', value)
    if what == 'back': return False  # a list that has slid sideways: only the wheel brings it back
    if what == 'select':
        if value is not None: return False
        if role in ('AXRadioButton', 'AXMenuItem'): return do(e, 'AXPress')
        return chosen_(e)
    if what in ('expand', 'collapse'):
        on = what == 'expand'
        if row: return put(e, 'AXDisclosing', on)
        if role == 'AXDisclosureTriangle': return bool(v[2]) == on or do(e, 'AXPress')
        if isinstance(v[3], bool): return v[3] == on or put(e, 'AXExpanded', on) or do(e, 'AXPress')
        return do(e, 'AXShowMenu') or do(e, 'AXPress') if on else do(e, 'AXCancel')
    if what == 'press':
        can = actions(e); n = next((n for n in ('AXPress', 'AXPick', 'AXConfirm') if n in can), None); return do(e, n) if n and not (role == 'AXStaticText' and (up_ := parent(e)) and get(up_, 'AXRole') == 'AXList') else chosen_(e)  # what can only be opened (a file) is chosen, as with the mouse
    return False
def stepped(e, n):  # to a number in steps: Chromium's sliders say yes to a value and stay where they are
    a, low, high = (several(e, ('AXValue', 'AXMinValue', 'AXMaxValue')) or [None] * 3)[:3]; way = 'AXIncrement' if isinstance(a, (int, float)) and n > a else 'AXDecrement'
    if not isinstance(a, (int, float)) or way not in actions(e) or isinstance(low, (int, float)) and isinstance(high, (int, float)) and low < high and not low <= n <= high: return False
    def moved(a, secs=.4):
        end = time.monotonic() + secs
        while (b := get(e, 'AXValue')) == a and time.monotonic() < end: time.sleep(.01)
        return b
    do(e, way); b = moved(a)
    if not isinstance(b, (int, float)) or b == a: return False
    k = round(abs(n - b) / abs(b - a)); near = lambda: abs((get(e, 'AXValue') or 0) - n) <= abs(b - a) / 2
    if (n - b) * (b - a) < 0 or k > 1000: return near()
    for _ in range(k): do(e, way)
    end = time.monotonic() + 1
    while not near() and time.monotonic() < end: time.sleep(.01)
    return near()
def chosen_(e):  # this one and no other. A slow program says too late that it has done it: then it is looked at
    up_ = parent(e); names = ('AXSelectedRows', 'AXSelectedChildren')
    if up_ and 'AXPress' in actions(e) and get(up_, 'AXRole') == 'AXList' and not can_put(e, 'AXSelected'):  # a list on a page in Chromium: each press turns one entry on or off
        for x in (get(up_, 'AXChildren') or [])[:SOME]: x != e and get(x, 'AXSelected') is True and do(x, 'AXPress')
        return get(e, 'AXSelected') is True or do(e, 'AXPress')
    was = [x for n in names for x in get(up_, n) or [] if x != e] if up_ else []
    done = bool(up_) and any(put(up_, n, [e]) for n in names) or put(e, 'AXSelected', True) or get(e, 'AXSelected') is True
    if done: [put(x, 'AXSelected', False) for x in was if get(x, 'AXSelected') is True]
    return done
def in_tools(e):  # does it lie in the bar of tools of its window?
    for _ in range(5):
        if not isinstance(e, El): return False
        if got(e, 'AXRole') == 'AXToolbar': return True
        e = got(e, 'AXParent')
    return False
def list_of(e):  # the list of a program that this row lies in. Not on a page: there a second press may do a thing twice
    if not isinstance(e, El) or got(e, 'AXRole') != 'AXRow' or truly_has(e, 'AXDOMIdentifier'): return None
    for _ in range(4):
        e = got(e, 'AXParent')
        if not isinstance(e, El): return None
        if got(e, 'AXRole') in ('AXOutline', 'AXTable'): return e
def chosen_in(e): return [n['name'] for q in (got(e, 'AXSelectedRows') or got(e, 'AXSelectedChildren') or [])[:50] if (n := tell(q, False, True)[0]) and n['name']]  # what is chosen in a list
FILLED = [0]  # when a field was last given its text from outside
def sifted(e, since):  # a list is sifted a moment after the words stand in the field it is searched with, and the same row stands for another entry then. E: such a row, SINCE: when the last key was pressed. -> did that have to be waited for?
    since = max(since, FILLED[0])
    if time.time() - since > 1.5 or not (l := list_of(e)) or not (f := focused()[0]) or got(f, 'AXSubrole') != 'AXSearchField': return False
    was, still = None, 0
    while (t := time.time()) - since < 1.5:
        r = got(l, 'AXRows') or []; now = len(r), [first_words(x).lower() for x in r[:4]]; q = str(got(f, 'AXValue') or '').strip().lower()
        if now != was: was, still = now, t
        if t - still > .1 and q and all(q in x for x in now[1]) or t - still > .2 and t - since > .8: break
        time.sleep(.02)
    return True
def one_of_several(h, x, y):  # in the Finder: is something chosen already at this point?
    if called(file(pid(h))) != 'finder': return False
    e = at(x, y, h)
    for _ in range(4):
        if not isinstance(e, El) or got(e, 'AXRole') == 'AXMenuItem': return False  # the entry of an open menu that the pointer rests on is chosen too
        if got(e, 'AXSelected') is True: return True
        e = got(e, 'AXParent')
    return False
BAR = .05  # s. When a bar is moved, the Finder of macOS 26 lays its files out anew. Whoever asks at once what is there gets an answer, but then a click on a file now and then chooses nothing: 2 of 13, and none of 42 after a pause of .03 s and more
def reveal(e):  # what lies outside of the part that can be seen: the bars of all that it lies in are moved until it can. How far it goes with a bar follows from the size of what lies in there; where that is not told it shows when the bar is moved
    done = False; u = e
    for _ in range(25):
        inner, u = u, get(u, 'AXParent')
        if not u: break
        role, at_, size, *bars = several(u, ('AXRole', 'AXPosition', 'AXSize', 'AXHorizontalScrollBar', 'AXVerticalScrollBar')) or [None] * 5
        if role == 'AXScrollArea' and at_ and size:
            free = titles(inner, (*at_, *size))[1]
            for i, bar in enumerate(bars):
                b = box(e)
                if not b: return done
                if free[i] <= b[i] and b[i] + min(b[2 + i], size[i]) <= at_[i] + size[i]: done = True; continue
                v = get(bar, 'AXValue') if isinstance(bar, El) else None
                if not isinstance(v, (int, float)): return done
                away = lambda b: b[i] + b[2 + i] / 2 - at_[i] - size[i] / 2; in_ = box(inner); more = in_[2 + i] - size[i] if in_ else 0
                t = min(1, max(0, v + away(b) / more)) if more > 1 else v + (.25 if v < .5 else -.25)  # a long way for nothing, and the Finder uses its elements again for other files on it
                if t == v: done = True; continue
                if not put(bar, 'AXValue', float(t)): return done
                time.sleep(BAR); c = box(e)
                if not c or abs(b[i] - c[i]) < 2: put(bar, 'AXValue', float(v)); time.sleep(BAR); return False  # it does not move along, so it is told of and no longer there: back
                done = True
                if more <= 1 or abs(b[i] - c[i] - (t - v) * more) > 40: done = put(bar, 'AXValue', float(min(1, max(0, t + away(c) * (t - v) / (b[i] - c[i]))))); time.sleep(BAR)
        if role in ('AXWindow', 'AXSheet'): break
    return done
def insert(e, words): return False  # see corrects(): what is put in from outside freezes the program at the next Cmd+S
def for_name():  # the field for the name in the system's own window for saving, when the cursor is in it
    try: e = focused()[0]; return e if e and get(e, 'AXIdentifier') == 'saveAsNameTextField' else None
    except TimeoutError: return None
def opening(h, name=''):  # the system's own window in which something to open is chosen. None: H is no such window. Else: does NAME stand chosen in it, and can it be opened?
    try:
        w = next((t for t in tops(h, 1) if get(t, 'AXIdentifier') == 'open-panel'), None)
        if not w or not name: return False if w else None
        left, here, on = [w], [], False
        for e in left:  # it grows while it is gone through
            role, id_, rows, kids, all_, off = several(e, ('AXRole', 'AXIdentifier', 'AXSelectedRows', 'AXSelectedChildren', 'AXChildren', 'AXEnabled')) or (None,) * 6
            on = on or id_ == 'OKButton' and off is True
            if role in ('AXOutline', 'AXTable', 'AXList'): here += [first_words(k) for k in rows or kids or ()]
            if role not in ('AXOutline', 'AXTable', 'AXRow', 'AXCell') and len(left) < 600: left += all_ or ()
        return on and any(n in (name, os.path.splitext(name)[0]) for n in here)
    except TimeoutError: return False
def saves_in(e, folder):  # does the window that this field for a name stands in show that folder?
    needs(); f = cf(folder)
    with pool(): n = py(msg(msg('NSFileManager', 'defaultManager'), 'displayNameAtPath:', f))
    CF.CFRelease(f); shows = lambda k, deep=6: get(k, 'AXRole') == 'AXPopUpButton' and get(k, 'AXValue') == n or deep > 0 and any(shows(c, deep - 1) for c in get(k, 'AXChildren') or ())
    try:
        while e and get(e, 'AXRole') not in ('AXWindow', 'AXSheet'): e = get(e, 'AXParent')
        return bool(e) and shows(e)
    except TimeoutError: return False
def save_on(e):  # is the button switched on that return presses in the window in which this field for a name stands? None: there is no such button
    try:
        while e and get(e, 'AXRole') not in ('AXWindow', 'AXSheet'): e = get(e, 'AXParent')
        left = [e] if e else []
        for k in left:  # it grows while it is gone through
            role, id_, on, kids = several(k, ('AXRole', 'AXIdentifier', 'AXEnabled', 'AXChildren')) or (None,) * 4
            if id_ == 'OKButton': return on is True
            if role not in ('AXOutline', 'AXTable', 'AXList', 'AXBrowser', 'AXPopUpButton') and len(left) < 400: left += kids or ()
    except TimeoutError: pass
def marked(e): v = get(e, 'AXSelectedTextRange'); return (v[0], v[0] + v[1]) if isinstance(v, tuple) and v[1] else None  # from where to where a text is marked
def marks(e, a, z): t = get(e, 'AXValue'); return isinstance(t, str) and (put(e, 'AXFocused', True) or True) and put(e, 'AXSelectedTextRange', Span(u16(t, a), u16(t[a:], z - a)))
def cell(e, where=None, down=0, right=0):  # (row, column) of a cell, or what another one of its table holds
    v = several(e, ('AXRowIndexRange', 'AXColumnIndexRange')) or (None, None); t = e
    for _ in range(8):
        t = t and get(t, 'AXParent')
        if t and get(t, 'AXRole') in ('AXTable', 'AXOutline', 'AXGrid'): break
    if not t: return None
    if v[0] and v[1]: r, c = v[0][0], v[1][0]
    else:
        row = get(e, 'AXParent'); r = get(row, 'AXIndex') if row else None; kids = get(row, 'AXChildren') or [] if row else []
        if r is None or e not in kids: return None
        c = kids.index(e)
    if where == 'where': return r, c
    a, b = where or (r + down, c + right)
    if a < 0 or b < 0: return None
    k = about(t, 'AXCellForColumnAndRow', [b, a])
    if not k: q = get(t, 'AXRows') or []; kids = get(q[a], 'AXChildren') or [] if a < len(q) else []; k = kids[b] if b < len(kids) else None
    return ((n := tell(k, False, True)[0]) and (n['name'] or n['value']) or '') if k else None
threading.current_thread() is threading.main_thread() and learn()
if __name__ == '__main__': w = sys.argv[1:]; print(json.dumps(signs_on() if w[:1] == ['layout'] else choose(w[1]) if w[:1] == ['choose'] else plain() if w[:1] == ['plain'] else None))  # for a thread that may not ask by itself
