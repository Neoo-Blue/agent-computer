"""Windows' own hands: the window in front, mouse, keys, text, pictures and starting programs. Plain ctypes.
Nothing is sent before it is proven that the right window is in front and lies under the pointer."""
import collections, ctypes as C, ctypes.wintypes as W, math, threading, time
U = C.WinDLL('user32', use_last_error=True); K = C.WinDLL('kernel32', use_last_error=True); D = C.WinDLL('dwmapi'); G = C.WinDLL('gdi32'); I = C.WinDLL('imm32')
for way in (lambda: U.SetProcessDpiAwarenessContext(C.c_void_p(-4)), lambda: C.WinDLL('shcore').SetProcessDpiAwareness(2) == 0, lambda: U.SetProcessDPIAware()):  # so that a point is a real pixel
    try:
        if way(): break
    except (OSError, AttributeError): pass

class Fail(Exception):  # sent: whether anything had already reached the program. pc puts its own in this place
    def __init__(s, text, code='ACTION_FAILED', sent=False): super().__init__(text); s.code, s.sent = code, sent

H, LP = C.c_void_p, C.c_ssize_t
def sig(f, r, *a): f.restype = r; f.argtypes = a
sig(U.GetForegroundWindow, H); sig(U.GetAncestor, H, H, C.c_uint); sig(U.WindowFromPoint, H, W.POINT); sig(U.IsChild, W.BOOL, H, H); sig(U.SetFocus, H, H); sig(U.IsIconic, W.BOOL, H); sig(U.IsWindow, W.BOOL, H); sig(U.IsWindowVisible, W.BOOL, H); sig(U.IsWindowEnabled, W.BOOL, H)
sig(U.ShowWindowAsync, W.BOOL, H, C.c_int); sig(U.SetForegroundWindow, W.BOOL, H); sig(U.BringWindowToTop, W.BOOL, H); sig(U.GetLastActivePopup, H, H); sig(U.GetWindow, H, H, C.c_uint)
sig(U.GetWindowThreadProcessId, W.DWORD, H, C.POINTER(W.DWORD)); sig(U.AttachThreadInput, W.BOOL, W.DWORD, W.DWORD, W.BOOL); sig(U.GetClassNameW, C.c_int, H, W.LPWSTR, C.c_int); sig(U.GetWindowTextW, C.c_int, H, W.LPWSTR, C.c_int)
sig(U.SendMessageTimeoutW, LP, H, C.c_uint, C.c_size_t, H, C.c_uint, C.c_uint, C.POINTER(C.c_size_t)); sig(U.GetWindowLongW, C.c_long, H, C.c_int); sig(U.IsHungAppWindow, W.BOOL, H)
sig(U.GetKeyboardLayout, H, W.DWORD); sig(U.VkKeyScanExW, C.c_short, C.c_wchar, H); sig(U.MapVirtualKeyExW, C.c_uint, C.c_uint, C.c_uint, H); sig(U.GetAsyncKeyState, C.c_short, C.c_int); sig(U.GetKeyState, C.c_short, C.c_int)
sig(U.GetWindowRect, W.BOOL, H, C.POINTER(W.RECT)); sig(U.GetWindowDC, H, H); sig(U.ReleaseDC, C.c_int, H, H); sig(U.PrintWindow, W.BOOL, H, H, C.c_uint); sig(D.DwmGetWindowAttribute, C.c_long, H, W.DWORD, H, W.DWORD)
sig(G.CreateCompatibleDC, H, H); sig(G.DeleteDC, W.BOOL, H); sig(G.CreateDIBSection, H, H, H, C.c_uint, C.POINTER(H), H, W.DWORD); sig(G.SelectObject, H, H, H); sig(G.DeleteObject, W.BOOL, H); sig(G.BitBlt, W.BOOL, H, C.c_int, C.c_int, C.c_int, C.c_int, H, C.c_int, C.c_int, W.DWORD); sig(U.GetDC, H, H)
sig(U.GetDpiForWindow, C.c_uint, H); sig(U.MonitorFromWindow, H, H, W.DWORD); sig(I.ImmGetDefaultIMEWnd, H, H); sig(K.OpenProcess, H, W.DWORD, W.BOOL, W.DWORD); sig(K.CloseHandle, W.BOOL, H)

class MouseIn(C.Structure): _fields_ = [('dx', W.LONG), ('dy', W.LONG), ('data', W.DWORD), ('flags', W.DWORD), ('time', W.DWORD), ('extra', C.c_size_t)]
class KeyIn(C.Structure): _fields_ = [('vk', W.WORD), ('scan', W.WORD), ('flags', W.DWORD), ('time', W.DWORD), ('extra', C.c_size_t)]
class Either(C.Union): _fields_ = [('m', MouseIn), ('k', KeyIn)]
class In(C.Structure): _anonymous_ = ('u',); _fields_ = [('type', W.DWORD), ('u', Either)]
class Focus(C.Structure): _fields_ = [('size', W.DWORD), ('flags', W.DWORD), ('active', H), ('focus', H), ('capture', H), ('menu', H), ('move', H), ('caret', H), ('rect', W.RECT)]
sig(U.PostMessageW, W.BOOL, H, C.c_uint, C.c_size_t, C.c_ssize_t); sig(U.OpenClipboard, W.BOOL, H); sig(U.GetClipboardData, H, C.c_uint); sig(U.SetClipboardData, H, C.c_uint, H); sig(U.EnumClipboardFormats, C.c_uint, C.c_uint); sig(U.GetClipboardFormatNameW, C.c_int, C.c_uint, W.LPWSTR, C.c_int); sig(U.RegisterClipboardFormatW, C.c_uint, W.LPCWSTR); sig(K.GlobalAlloc, H, C.c_uint, C.c_size_t); sig(K.GlobalLock, H, H); sig(K.GlobalUnlock, W.BOOL, H); sig(K.GlobalSize, C.c_size_t, H); sig(K.GlobalFree, H, H)
sig(K.GetProcessId, W.DWORD, H); sig(K.QueryFullProcessImageNameW, W.BOOL, H, W.DWORD, W.LPWSTR, C.POINTER(W.DWORD)); sig(K.GetApplicationUserModelId, C.c_long, H, C.POINTER(W.DWORD), W.LPWSTR); sig(K.GetProcessTimes, W.BOOL, H, H, H, H, H)
sig(U.GetWindowPlacement, W.BOOL, H, H); sig(U.SetWindowPlacement, W.BOOL, H, H); sig(U.IsZoomed, W.BOOL, H)
sig(K.GetTickCount, W.DWORD); sig(U.SendInput, C.c_uint, C.c_uint, C.POINTER(In), C.c_int); sig(U.GetGUIThreadInfo, W.BOOL, W.DWORD, C.POINTER(Focus))

class Last(C.Structure): _fields_ = [('size', C.c_uint), ('at', W.DWORD)]
OURS = [0]; LAST = [0]  # when the last input was sent, by the clock of the keyboard and by that of pc
MARK = 0x7063  # everything that is sent from here carries this, so that it can be told from the hand of the person
DOWN_HERE = set()  # the keys and buttons that are down because of what was sent from here
def sort_of(x):  # (which key or button, does it go up?). None: a movement, the wheel, a sign
    if x.type: return (x.k.vk, bool(x.k.flags & 2)) if x.k.vk else None
    return next(((-b, u) for b, d, up in ((1, 2, 4), (2, 8, 16), (3, 32, 64)) for m, u in ((d, False), (up, True)) if x.m.flags & m), None)
def send(*e):
    for x in e: (x.k if x.type else x.m).extra = MARK
    if e and yours():  # the person has taken over: what is held goes up, and nothing else is sent
        up = [x for x in e if (q := sort_of(x)) and q[1] and q[0] in DOWN_HERE]
        if len(up) < len(e): up and send(*up); raise Fail(THEIRS, 'TAKEN_OVER')
    for q in filter(None, map(sort_of, e)): (DOWN_HERE.discard if q[1] else DOWN_HERE.add)(q[0])
    BUSY[0] and BUSY[0](); n = U.SendInput(len(e), (In * len(e))(*e), C.sizeof(In)) if e else 0; end = time.monotonic() + 3
    while e and not n and time.monotonic() < end: time.sleep(.05); n = 0 if locked() else U.SendInput(len(e), (In * len(e))(*e), C.sizeof(In))  # nothing of it has gone out: Windows itself had the screen for a moment
    if n != len(e): raise Fail('Windows refused the input: the screen is locked or another program holds it', 'PERM_DENIED', n > 0)
    OURS[0] = K.GetTickCount(); LAST[0] = time.time()
def ours():  # was the last key or mouse click made here?
    U.GetLastInputInfo(C.byref(i := Last(8))); return (i.at - OURS[0] - 16) & 0xffffffff > 0x7fffffff
class Raw(C.Structure): _fields_ = [('page', W.USHORT), ('usage', W.USHORT), ('flags', W.DWORD), ('to', H)]
class Event(C.Structure): _fields_ = [('type', W.DWORD), ('size', W.DWORD), ('device', H), ('w', C.c_size_t), ('flags', W.USHORT), ('pad', W.USHORT), ('buttons', W.DWORD), ('raw', W.DWORD), ('x', W.LONG), ('y', W.LONG), ('extra', W.DWORD)]  # for a key the first of these are: its code, flags, reserved, number, message, extra
BY_HAND = collections.deque(maxlen=400); EAR = [None, lambda: False]  # (when, how much) of what did not come from here; the thread that listens, and whether that is still needed
def touch(e):  # how much that was: a movement as many points as it went, a button or a key 100, and a little less for ctrl, shift, alt or win: that alone does nothing yet, and may become the shortcut for taking over. A key that goes up went down before, and that has counted
    if e.type: return 0 if e.pad & 1 else 90 if e.buttons >> 16 in (16, 17, 18, 91, 92) else 100
    return 100 if e.buttons & 0xffff else abs(e.x) + abs(e.y)
def hear(needed):  # Windows tells everybody who asks what mouse and keyboards do. Only that something was done is kept, never which key
    EAR[1] = needed; BY_HAND.clear()
    if EAR[0] and EAR[0].is_alive(): return
    def run():
        sig(U.CreateWindowExW, H, W.DWORD, W.LPCWSTR, W.LPCWSTR, W.DWORD, C.c_int, C.c_int, C.c_int, C.c_int, H, H, H, H); sig(U.GetRawInputData, C.c_uint, H, C.c_uint, H, C.POINTER(C.c_uint), C.c_uint); sig(U.DefWindowProcW, C.c_ssize_t, H, C.c_uint, C.c_size_t, C.c_ssize_t); sig(U.DestroyWindow, W.BOOL, H); sig(U.RegisterRawInputDevices, W.BOOL, H, C.c_uint, C.c_uint)
        f = U.CreateWindowExW(0, 'Static', None, 0, 0, 0, 0, 0, H(-3), None, None, None); d = (Raw * 2)(Raw(1, 2, 0x100, f), Raw(1, 6, 0x100, f)); m = W.MSG(); e = Event()
        if not f or not U.RegisterRawInputDevices(C.addressof(d), 2, C.sizeof(Raw)): return
        while EAR[1]():
            U.MsgWaitForMultipleObjects(0, None, False, 500, 0x4FF)
            while U.PeekMessageW(C.byref(m), None, 0, 0, 1):
                if m.message == 0xFF and U.GetRawInputData(H(m.lParam), 0x10000003, C.addressof(e), C.byref(C.c_uint(C.sizeof(e))), 24) not in (0, 0xffffffff) and (e.x if e.type else e.extra) != MARK and (n := touch(e)) and time.monotonic() > DEAF[0]: BY_HAND.append((time.monotonic(), n))
                U.DefWindowProcW(m.hWnd, m.message, m.wParam, m.lParam)
        d[0].flags = d[1].flags = 1; d[0].to = d[1].to = None; U.RegisterRawInputDevices(C.addressof(d), 2, C.sizeof(Raw)); U.DestroyWindow(f)
    EAR[0] = threading.Thread(target=run, name='ear', daemon=True); EAR[0].start()
def by_hand(secs=1.0, bare=True): now = time.monotonic(); return sum(n for t, n in list(BY_HAND) if now - t < secs and (bare or n != 90)) >= 80  # a push against the table is not yet a person who wants the mouse. BARE: ctrl, shift, alt or win alone count as well
# the person takes the computer over with one shortcut, which stands on the screen (pc_show), and gives it back with the same. All pc on this desktop know it from an event of Windows, which is gone with the last of them
THEIRS = 'the person has taken over the computer, so nothing is pressed'; SWITCH = []; BUSY = [None]; DEAF = [0.0]; TAKES = [None]; COVER = [lambda f: False]  # BUSY: whoever wants to know that something is being sent. DEAF: until when a hand does not count, for it is only letting go of that shortcut. TAKES: the shortcut, as key numbers. COVER: is it the label that lies there? Then it lets the mouse through
sig(K.CreateEventW, H, H, W.BOOL, W.BOOL, H); sig(K.SetEvent, W.BOOL, H); sig(K.ResetEvent, W.BOOL, H); sig(K.WaitForSingleObject, W.DWORD, H, W.DWORD)
def switch():
    if not SWITCH:
        class Sec(C.Structure): _fields_ = [('size', W.DWORD), ('what', H), ('inherit', W.BOOL)]
        d = H(); name = C.create_unicode_buffer('Local\\pc-yours'); f = C.WinDLL('advapi32').ConvertStringSecurityDescriptorToSecurityDescriptorW; ok = f(C.c_wchar_p('D:(A;;GA;;;IU)(A;;GA;;;BA)(A;;GA;;;SY)S:(ML;;NW;;;ME)'), 1, C.byref(d), None); s = Sec(C.sizeof(Sec), d, 0)  # also for a pc that runs as administrator, and one that does not
        SWITCH.append(K.CreateEventW(C.byref(s) if ok else None, True, False, C.cast(name, H)))
    return SWITCH[0]
def yours(): return K.WaitForSingleObject(switch(), 0) == 0  # has the person taken over?
def hand_over(on):  # ON: the computer is the person's, and whatever is held down here goes up. Else they give it back
    (K.SetEvent if on else K.ResetEvent)(switch())
    if not on: got_back(); return
    try: let_go()
    except Fail: pass  # it goes up as soon as Windows takes keys again
def got_back(): DEAF[0] = time.monotonic() + .7; BY_HAND.clear()  # the keys of that shortcut are no new touch. Every pc that has waited forgets them for itself: only one of them has the label, and the others hear nothing but the keys
def shortcut(c):  # as Windows wants to have it: which of alt, ctrl, shift and win, and the key. None: there is no such key
    q = combo(c, tongue()); return q and (sum({18: 1, 17: 2, 16: 4, 91: 8}[m] for m in set(q[0])) | 0x4000, q[1])
def not_theirs(c):
    if TAKES[0] and (q := combo(c, tongue())) and (set(q[0]), q[1]) == TAKES[0]: raise Fail(f'{c} is not pressed: with it the person takes the computer over and gives it back', 'POLICY_DENIED')
def polite(secs=2.5):  # somebody is typing: what they type next must not land in the window that is about to come up, so wait for a pause. Moving the mouse does not count
    end = time.monotonic() + secs; at = lambda: (U.GetCursorPos(C.byref(p := W.POINT())), p.x, p.y)[1:]; was = at()
    while time.monotonic() < end:
        U.GetLastInputInfo(C.byref(i := Last(8))); ago = (K.GetTickCount() - i.at) & 0xffffffff
        if (i.at - OURS[0] - 16) & 0xffffffff > 0x7fffffff or ago > 450 or at() != was: return
        time.sleep(.03)

# ---- windows
def cls(h): b = C.create_unicode_buffer(200); U.GetClassNameW(h, b, 200); return b.value
def title(h): b = C.create_unicode_buffer(400); U.GetWindowTextW(h, b, 400); return b.value
def pid(h): p = W.DWORD(); t = U.GetWindowThreadProcessId(h, C.byref(p)); return p.value, t
def root(h): return U.GetAncestor(h, 2) if h else None
def frame(h):  # what can be seen of the window, without the invisible borders Windows adds
    r = W.RECT()
    if D.DwmGetWindowAttribute(h, 9, C.byref(r), C.sizeof(r)): U.GetWindowRect(h, C.byref(r))
    return r.left, r.top, r.right - r.left, r.bottom - r.top
class Place(C.Structure): _fields_ = [('size', C.c_uint), ('flags', C.c_uint), ('show', C.c_uint), ('low', W.POINT), ('high', W.POINT), ('rect', W.RECT)]
def grow(h):  # makes a window as large as the screen. What it was before, to put it back; None when it is large already or cannot be
    h = root(h); p = Place(C.sizeof(Place)); x, y, w, t = frame(h)
    if not U.GetWindowLongW(h, -16) & 0x10000 or not U.GetWindowPlacement(h, C.byref(p)) or p.show == 3 or w * t > .8 * U.GetSystemMetrics(0) * U.GetSystemMetrics(1): return None
    U.ShowWindowAsync(h, 3); end = time.monotonic() + 1
    while not U.IsZoomed(h) and time.monotonic() < end: time.sleep(.01)
    ask(h, 0); return p
def back(h, p):
    if U.IsWindow(h): U.SetWindowPlacement(h, C.byref(p))
def room(h=None):  # the part of its screen that a window may cover, without the taskbar
    class Info(C.Structure): _fields_ = [('size', W.DWORD), ('all', W.RECT), ('work', W.RECT), ('flags', W.DWORD)]
    sig(U.GetMonitorInfoW, W.BOOL, H, H); i = Info(C.sizeof(Info)); U.GetMonitorInfoW(U.MonitorFromWindow(h, 1), C.byref(i)); r = i.work; return r.left, r.top, r.right - r.left, r.bottom - r.top
def into_sight(h):  # of which a part lies behind the taskbar or beyond the edge of the screen: wholly to where it can be seen and pressed. False when it is there already
    h = root(h); a, b, c, d = frame(h); x, y, w, t = room(h)
    if a >= x - 1 and b >= y - 1 and a + c <= x + w + 1 and b + d <= y + t + 1 or U.IsZoomed(h): return False
    if c <= w and d <= t: lay(h, min(max(a, x), x + w - c), min(max(b, y), y + t - d), c, d)
    else: lay(h, x, y, min(c, w), min(d, t))
    ask(h, 0); return True
def lay(h, x, y, w, t):  # puts what can be seen of a window into this place. The invisible border around it is allowed for
    h = root(h)
    if U.IsZoomed(h) or U.IsIconic(h): U.ShowWindowAsync(h, 9); end = time.monotonic() + 1; [time.sleep(.01) for _ in iter(lambda: (U.IsZoomed(h) or U.IsIconic(h)) and time.monotonic() < end, False)]
    r = W.RECT()
    for _ in range(2): U.GetWindowRect(h, C.byref(r)); a, b, c, d = frame(h); U.SetWindowPos(h, None, x - (a - r.left), y - (b - r.top), w + (r.right - r.left - c), t + (r.bottom - r.top - d), 0x14)  # twice: some have other borders when they are smaller
    return frame(h)
def popup_open(): return bool(focus().flags & 28)
sig(U.GetDlgCtrlID, C.c_int, H); sig(U.EnumChildWindows, W.BOOL, H, H, H); sig(U.GetParent, H, H)
def file_line(h):  # the line for the name in the windows of Windows for opening and saving files
    out = []; f = C.WINFUNCTYPE(W.BOOL, H, H)(lambda c, _: not (cls(c) == 'Edit' and U.GetDlgCtrlID(c) in (1001, 1148) and U.IsWindowVisible(c) and cls(U.GetParent(c)) == 'ComboBox' and out.append(c) is None)); U.EnumChildWindows(h, f, None); return out[0] if out else None
def give_cursor(h, c): ask(h, 0x28, c, H(1), 400); return focus().focus == c  # WM_NEXTDLGCTL: the dialog itself moves its cursor there
def ask(h, m, w=0, l=None, ms=1000):  # a question to the program, with an end. None: no answer
    r = C.c_size_t(); return r.value if U.SendMessageTimeoutW(h, m, w, l, 2, ms, C.byref(r)) else None
def hung(h): return bool(U.IsHungAppWindow(h))  # Windows itself says so: it has taken nothing out of its queue for five seconds
def stuck(h, ms=1500): return hung(h) or ask(h, 0, ms=ms) is None  # it does not answer: whatever is asked of it would wait for ever
class Link(C.Structure): _fields_ = [('kind', C.c_int), ('state', C.c_int), ('pid', W.DWORD), ('tid', W.DWORD), ('rest', C.c_ubyte * 264)]
def waiting(t, p):  # does this thread of the process P wait for somebody else: another program, the network, a disk, a pipe? Windows keeps the chain of who waits for whom. None: it does not say
    A = C.WinDLL('advapi32', use_last_error=True); sig(A.OpenThreadWaitChainSession, H, W.DWORD, H); sig(A.CloseThreadWaitChainSession, None, H); sig(A.GetThreadWaitChain, W.BOOL, H, C.c_size_t, W.DWORD, W.DWORD, C.POINTER(W.DWORD), C.POINTER(Link), C.POINTER(W.BOOL)); sig(K.OpenThread, H, W.DWORD, W.BOOL, W.DWORD); sig(K.GetThreadIOPendingFlag, W.BOOL, H, C.POINTER(W.BOOL))
    s = A.OpenThreadWaitChainSession(0, None); n, ring, a = W.DWORD(16), W.BOOL(), (Link * 16)()
    if not s: return None
    try:
        if not A.GetThreadWaitChain(s, 0, 15, t, C.byref(n), a, C.byref(ring)) or not n.value: return None
    finally: A.CloseThreadWaitChainSession(s)
    links = a[:min(n.value, 16)]; threads = [x for x in links if x.kind == 8]
    if any(x.kind in (7, 11, 12) or x.kind == 8 and x.pid and x.pid != p for x in links) or n.value > 16: return True  # the end of a process, a socket, a shared folder, or a thread that belongs to another program
    for x in threads:
        q = K.OpenThread(0x40, False, x.tid); io_ = W.BOOL()
        try:
            if q and K.GetThreadIOPendingFlag(q, C.byref(io_)) and io_.value: return True
        finally: q and K.CloseHandle(q)
    return None if any(x.state == 1 for x in links) else False
def reasons(p, states=False):  # what every thread of a process waits for, by the numbers of Windows: 4 it sleeps, 13 for a message, 17 for the answer of a service or of another program. STATES: and before that whether it waits at all: 5 says so
    N = C.WinDLL('ntdll').NtQuerySystemInformation; sig(N, C.c_long, C.c_int, H, W.DWORD, H); z = 1 << 20; i = 0
    while (r := N(5, b := C.create_string_buffer(z), z, None)) and z < 1 << 25: z *= 2
    num = lambda at, k=C.c_uint: k.from_buffer(b, at).value
    while not r:
        if num(i + 80, C.c_size_t) == p: return {num(j + 48, C.c_size_t): (num(j + 68), num(j + 72)) if states else num(j + 72) for j in range(i + 256, i + 256 + 80 * num(i + 4), 80)}
        if not num(i): break
        i += num(i)
    return {}
def at_rest(p, threads):  # do these threads of a program wait for what comes next, a key or the mouse? One that is at work does not, nor one that sleeps in the middle of its work, though that one may go on answering (PowerShell does). None: nobody can tell
    s = reasons(p, True) if C.sizeof(H) == 8 else {}; s = [s.get(t) for t in threads]; return None if not s or None in s else all(q == (5, 13) for q in s)
def talks(p):  # has this process a connection to somebody, or is it calling one?
    T = C.WinDLL('iphlpapi').GetExtendedTcpTable; sig(T, W.DWORD, H, C.POINTER(W.DWORD), W.BOOL, W.DWORD, C.c_int, W.DWORD)
    for net, row, of, at in ((2, 6, 5, 0), (23, 14, 13, 12)):  # the old and the new kind of addresses: how many numbers a line has, which one is the process, and which the state of the connection
        n = W.DWORD(); T(None, C.byref(n), 0, net, 4, 0); n.value += 9000; b = (W.DWORD * (n.value // 4))()
        if not T(b, C.byref(n), 0, net, 4, 0) and any(b[1 + i * row + of] == p and b[1 + i * row + at] in (3, 5) for i in range(b[0])): return True
    return False
def held_up(t, p):  # the thread T of the process P, by itself or through another one of the same process: a program often leaves it to a helper to talk to the printer or the network, and the chain does not show that it waits for that one
    why = reasons(p) if C.sizeof(H) == 8 else {}; r = True if 17 in why.values() else waiting(t, p)
    return None if r is False and why.get(t) != 4 and talks(p) else r
def waits(h): p, t = pid(h); return within(1.5, lambda: held_up(t, p)) if t else None
def within(secs, f):  # for calls into another program that have no end of their own. None: it took too long, and is left behind
    out = []; t = threading.Thread(target=lambda: out.append(f()), daemon=True); t.start(); t.join(secs); return out[0] if out else None
def focus():  # of the window in front: which control has the cursor, and whether a menu is open
    g = Focus(size=C.sizeof(Focus)); return g if U.GetGUIThreadInfo(0, C.byref(g)) else Focus()
def me():  # the person whose process this is, by the number Windows knows them by
    A = C.WinDLL('advapi32'); t = H(); n = W.DWORD(); b = C.create_string_buffer(256); out = W.LPWSTR(); sig(K.GetCurrentProcess, H); sig(A.OpenProcessToken, W.BOOL, H, W.DWORD, C.POINTER(H)); sig(A.GetTokenInformation, W.BOOL, H, C.c_int, H, W.DWORD, C.POINTER(W.DWORD)); sig(A.ConvertSidToStringSidW, W.BOOL, H, C.POINTER(W.LPWSTR))
    if not A.OpenProcessToken(K.GetCurrentProcess(), 8, C.byref(t)): raise Fail('Windows does not say who this is')
    try:
        if not A.GetTokenInformation(t, 1, b, 256, C.byref(n)) or not A.ConvertSidToStringSidW(C.cast(b, C.POINTER(H))[0], C.byref(out)): raise Fail('Windows does not say who this is')
        try: return out.value
        finally: sig(K.LocalFree, H, H); K.LocalFree(C.cast(out, H))
    finally: K.CloseHandle(t)
def locked():  # behind the lock screen, and while Windows asks for the rights of an administrator, no program can reach the screen
    sig(U.OpenInputDesktop, H, W.DWORD, W.BOOL, W.DWORD); sig(U.CloseDesktop, W.BOOL, H); d = U.OpenInputDesktop(0, False, 0x100)
    if d: U.CloseDesktop(d)
    return not d
def raised_here():  # was this one process given the rights of an administrator, while the person works without them?
    A = C.WinDLL('advapi32'); t = H(); n, v = W.DWORD(), W.DWORD(); sig(K.GetCurrentProcess, H); sig(A.OpenProcessToken, W.BOOL, H, W.DWORD, C.POINTER(H)); sig(A.GetTokenInformation, W.BOOL, H, C.c_int, H, W.DWORD, C.POINTER(W.DWORD))
    if not A.OpenProcessToken(K.GetCurrentProcess(), 8, C.byref(t)): return False
    try: return bool(A.GetTokenInformation(t, 18, C.byref(v), 4, C.byref(n))) and v.value == 2
    finally: K.CloseHandle(t)
def level(p):  # how trusted a process is; one that runs as administrator takes no input from others
    A = C.WinDLL('advapi32'); t = H(); sig(A.OpenProcessToken, W.BOOL, H, W.DWORD, C.POINTER(H)); sig(A.GetTokenInformation, W.BOOL, H, C.c_int, H, W.DWORD, C.POINTER(W.DWORD)); sig(A.GetSidSubAuthorityCount, C.POINTER(C.c_ubyte), H); sig(A.GetSidSubAuthority, C.POINTER(W.DWORD), H, W.DWORD); sig(K.GetCurrentProcess, H)
    h = K.OpenProcess(0x1000, False, p) if p else K.GetCurrentProcess()
    if not h: return None
    try:
        if not A.OpenProcessToken(h, 8, C.byref(t)): return None
        n = W.DWORD(); b = C.create_string_buffer(256)
        try: return A.GetSidSubAuthority(s := C.cast(b, C.POINTER(H))[0], A.GetSidSubAuthorityCount(s)[0] - 1)[0] if A.GetTokenInformation(t, 25, b, 256, C.byref(n)) else None
        finally: K.CloseHandle(t)
    finally:
        if p: K.CloseHandle(h)
MINE = []
def above(h):
    if not MINE: MINE.append(level(0) or 0x2000)
    v = level(pid(h)[0]); return v is not None and v > MINE[0]

def own_menu(f, h): return bool(f) and U.IsWindowEnabled(h) and bool(U.GetWindowLongW(f, -20) & 0x8000080 or cls(f) == '#32768') and U.GetWindowLongW(f, -16) & 0xC00000 != 0xC00000 and pid(f)[0] == pid(h)[0] and U.GetAncestor(f, 3) == h  # a menu that was opened with the keyboard is a window of its own, and takes the keys. It belongs to the window below it: bringing that one forward would close it. A question without a title bar is none: that switches off the window below it
GUEST = [lambda f, h: False]  # is F a page that H shows in a side panel, drawn by a browser of its own?
EDGE = ('Shell_TrayWnd', 'Shell_SecondaryTrayWnd', 'TopLevelWindowForOverflowXamlIsland', 'NotifyIconOverflowWindow')  # the taskbar and what hangs on it: always on top, and never "the window in front"
BARE = [False]  # everything was folded away to get at the desktop
def is_front(h): f = root(U.GetForegroundWindow()); return cls(h) in EDGE or f == h or own_menu(f, h) or bool(f and h) and f != h and GUEST[0](f, h)
SHARED = [lambda: False]  # are several at work at the same time?
def through():  # a program with more rights than this one lies in front: then Windows drops every movement, click and key that comes from here, and tells nobody. With the taskbar in front, which belongs to everybody, they arrive
    f = U.GetForegroundWindow()
    if not f or not above(f): return False
    U.SetForegroundWindow(U.FindWindowW('Shell_TrayWnd', None)); end = time.monotonic() + .5
    while U.GetForegroundWindow() == f and time.monotonic() < end: time.sleep(.01)
    if U.GetForegroundWindow() == f: raise Fail(f'"{title(f)[:60]}" lies in front and runs as administrator: as long as it does, Windows lets neither mouse nor keys through. The person can put another window in front, or allow it once and for all: pc admin on', 'NOT_IN_FRONT')
    time.sleep(.15); return True  # a list that is called for in the very moment of the change is shut again with it
def unfolded(f): return bool(f) and cls(f) == 'Windows.UI.Core.CoreWindow' and file_of(pid(f)[0]).lower().rsplit('\\', 1)[-1] in ('searchhost.exe', 'searchapp.exe', 'startmenuexperiencehost.exe', 'shellexperiencehost.exe')  # the Start menu, the search, the list of notifications: they lie over everything until somebody folds them up
def titles_in(h, kind):  # the titles of the windows of one kind that lie in H. The File Explorer has one for each of its tabs, called like the folder in it: told at once, where reading the whole window takes a third of a second
    out = []; f = C.WINFUNCTYPE(W.BOOL, H, H)(lambda c, _: cls(c) == kind and out.append(title(c)) or True); U.EnumChildWindows(h, f, None); return out
def read_anew(h):  # the File Explorer misses now and then that a file has come (of 2,256 five were not there after four seconds), and then shows it no sooner than with F5. This is the same without the keyboard: what is chosen stays chosen, and nothing is scrolled. Is there such a list in H?
    out = []; f = C.WINFUNCTYPE(W.BOOL, H, H)(lambda c, _: cls(c) == 'SHELLDLL_DefView' and U.IsWindowVisible(c) and out.append(c) or True); U.EnumChildWindows(h, f, None); [U.PostMessageW(c, 0x111, 28931, 0) for c in out]; return bool(out)
def known_as(h): return title(h)[:60] or (file_of(pid(h)[0]) or cls(h)).rsplit('\\', 1)[-1]  # some windows have no title, the one that asks which program is to open a file for example
def set_up():  # at the first sign-in, and sometimes after an update, Windows asks people about themselves (privacy, an account): pages of its own over the whole screen, and nothing comes in front of them before they are answered
    o = U.FindWindowW('Shell_OOBEProxy', None); return ': Windows itself asks the person something there, as at a first sign-in, and lets nothing in front of it until that is answered. It is for them to decide. Tell them what it says (pc see shows it), and go on afterwards' if o and U.IsWindowVisible(o) else ''
def front(h, secs=1.2):  # brings the window to the front and proves it
    h = root(h)
    if yours(): raise Fail(THEIRS, 'TAKEN_OVER')
    if not h or not U.IsWindow(h): raise Fail('that window is gone', 'STALE_REF')
    if cls(h) in EDGE: through(); return h
    if cls(h) in ('Progman', 'WorkerW') and not is_front(h) and cls(root(U.GetForegroundWindow()) or 0) not in ('Progman', 'WorkerW'):  # to the front means here: everything else out of the way. It comes back at the end
        polite(); send(key(0x5B, 0, None), key(0x44, 0, None), key(0x44, 1, None), key(0x5B, 1, None)); BARE[0] = True; end = time.monotonic() + 1.5
        while cls(root(U.GetForegroundWindow()) or 0) not in ('Progman', 'WorkerW') and time.monotonic() < end: time.sleep(.02)
        time.sleep(.25); return h
    if stuck(h): raise Fail(f'"{title(h)[:60]}" does not answer right now', 'APP_UNRESPONSIVE')
    if U.IsIconic(h): U.ShowWindowAsync(h, 9)
    elif not U.IsWindowEnabled(h) and (d := U.GetLastActivePopup(h)) and d != h and U.IsWindowVisible(d): h = d  # a dialog of its own is waiting for an answer
    if not is_front(h): polite()
    end = time.monotonic() + secs; k = 0
    while not is_front(h):
        if time.monotonic() > end:
            raise Fail(f'"{title(h)[:60]}" runs as administrator: it can be seen but not controlled' if above(h) else f'"{title(h)[:60]}" could not be brought to the front, "{known_as(root(U.GetForegroundWindow()))}" stays there{set_up()}', 'NOT_IN_FRONT')
        me, other = K.GetCurrentThreadId(), pid(U.GetForegroundWindow())[1] if U.GetForegroundWindow() else 0
        send(In(0, Either(m=MouseIn())))  # an empty mouse event: whoever made the last input may choose the window in front
        tied = k % 3 == 1 and other and other != me and U.AttachThreadInput(me, other, True)
        if k % 3 == 2: send(*(In(1, Either(k=KeyIn(vk, 0, up))) for vk, up in ((0x12, 0), (0xE8, 0), (0xE8, 2), (0x12, 2))))  # Alt opens the way past a program that keeps the front for itself. With a key that means nothing in between: Alt alone goes into the menu of the window that has come up in this very moment, and the cursor is no longer in its text (Notepad of Windows 11: 96 of 96 times, with that key never)
        U.BringWindowToTop(h); U.SetForegroundWindow(h)
        if tied: U.AttachThreadInput(me, other, False)
        k += 1; soon = time.monotonic() + .08
        while not is_front(h) and time.monotonic() < soon: time.sleep(.004)
        if k in (2, 5, 12, 20, 30, 40) and not is_front(h) and unfolded(U.GetForegroundWindow()): send(key(27, 0, None), key(27, 1, None)); time.sleep(.2); end = time.monotonic() + secs  # as a person does it: escape. What was typed into the search goes first, then the window. More than twice, for a search that is busy hears none of them: when it had not answered for 2.5 to 4 s, two were never enough (0 of 24), six always
        if k == 3 and not is_front(h) and not above(h) and through(): end = time.monotonic() + secs
    if k: ask(h, 0, ms=400)  # it has taken notice
    if k and SHARED[0](): was = LAST[0]; send(In(1, Either(k=KeyIn(0xE8, 0, 0))), In(1, Either(k=KeyIn(0xE8, 0, 2)))); LAST[0] = was  # a key that means nothing. Whoever got the last input may push a window of its own in front, and that would be the program left behind, just when its dialog is ready: what is typed here would go in there
    return h
def under(x, y): return root(U.WindowFromPoint(W.POINT(x, y)))
def family(a, b): return a == b or bool(a and b) and (pid(a)[0] == pid(b)[0] or GUEST[0](a, b))  # menus and lists hang out of their window as windows of their own

# ---- mouse
def move(x, y):
    X, Y, w, h = (U.GetSystemMetrics(i) for i in (76, 77, 78, 79))
    return In(0, Either(m=MouseIn(((x - X) * 65536 + w - 1) // w, ((y - Y) * 65536 + h - 1) // h, 0, 0xE001)))  # absolute, over all screens, never merged with the next one
WATCH = [None]  # who wants to know where the hand goes: the pointer that is drawn for the person
def seen(points, click=True): WATCH[0] and WATCH[0](points, click)
BUTTONS = {'left': (2, 4), 'right': (8, 16), 'middle': (32, 64)}
def button(b, i): return In(0, Either(m=MouseIn(0, 0, 0, BUTTONS[{'left': 'right', 'right': 'left'}.get(b, b) if U.GetSystemMetrics(23) else b][i])))  # for a left-handed person Windows exchanges the two, also those that are sent from here
sig(U.SetWindowPos, W.BOOL, H, H, C.c_int, C.c_int, C.c_int, C.c_int, C.c_uint)
QUESTION = [lambda f: False]  # is it our own question to the person that lies there? Then it is waited for until it has gone, and True comes back
def inside(h, x, y): l, t, w, u = frame(root(h)); return l <= x < l + w and t <= y < t + u  # what is pulled may well end beyond the window: its own border, for example
def here(h, x, y):  # the pointer is on the window that is meant, or nothing is pressed
    COVER[0](under(x, y))
    if (f := under(x, y)) and not family(f, h) and not U.GetWindowLongW(f, -20) & 8: U.SetWindowPos(h, None, 0, 0, 0, 0, 0x13); ask(h, 0, ms=200)  # it is the window in front, and yet one that has just come up lies over it: on top with it. What wants to stay on top of everything stays there
    if not family(f := under(x, y), h) and QUESTION[0](f): front(h); send(move(x, y)); return here(h, x, y)
    if not family(f := under(x, y), h): raise Fail(f'nothing was pressed: at that spot "{known_as(f)}" lies over "{title(h)[:60]}"{set_up()}', 'COVERED')
class Cursor(C.Structure): _fields_ = [('size', W.DWORD), ('flags', W.DWORD), ('cur', H), ('x', W.LONG), ('y', W.LONG)]
sig(U.LoadCursorW, H, H, H); sig(U.GetIconInfoExW, W.BOOL, H, H)
class Picture(C.Structure): _fields_ = [('size', W.DWORD), ('icon', W.BOOL), ('x', W.DWORD), ('y', W.DWORD), ('mask', H), ('color', H), ('number', W.WORD), ('module', W.WCHAR * 260), ('name', W.WCHAR * 260)]  # of a pointer, and where it comes from
# the way of the hand: quick, slower where it arrives, and never quite a straight line
def bow(a, b, most=60):  # the place after such a share of the way from A to B. It bends towards the middle of the screen, so it never leaves it, and by MOST points at most. The same places give the same way
    dx, dy = b[0] - a[0], b[1] - a[1]; d = math.hypot(dx, dy) or 1; x, y = dy / d, -dx / d; l, t, w, u = (U.GetSystemMetrics(i) for i in (76, 77, 78, 79))
    if x * (2 * l + w - a[0] - b[0]) + y * (2 * t + u - a[1] - b[1]) < 0: x, y = -x, -y
    c = 4 * min(max(.07 * d, 2), most); return lambda e: (round(a[0] + dx * e + x * c * e * (1 - e)), round(a[1] + dy * e + y * c * e * (1 - e)))
def travel(a, b, secs, most=60):  # so long on the way from A to B, however busy the computer is. The last step is left to whoever knows what comes then
    at = bow(a, b, most); t0 = time.perf_counter() - .008
    while (t := (time.perf_counter() - t0) / secs) < 1: send(move(*at((t * t * (3 - 2 * t)) ** .8))); time.sleep(.008)
def whereabouts(): p = W.POINT(); U.GetCursorPos(C.byref(p)); return p.x, p.y
def roams():  # may the pointer go wherever it likes? Not where a program has hidden it and keeps it to itself: there every piece of a way would turn the view. While somebody types it is out of sight as well
    c = Cursor(C.sizeof(Cursor)); return not U.GetCursorInfo(C.byref(c)) or bool(c.flags & 3) and (bool(c.cur) or unfenced())
POINTED = [None]  # where somebody points and waits for what comes up there
def go(h, x, y, most=.12, least=12):  # the pointer goes to a place in the window H, in MOST seconds at most. To what hangs out of that window, a menu or a list, it goes at once, and so it does from what it points at: on a way across its neighbours that would close. LEAST: a step that small is no way
    a = whereabouts(); d = math.hypot(x - a[0], y - a[1])
    if d > least and a != POINTED[0] and roams() and (h is None or under(x, y) == root(h)): travel(a, (x, y), min(most, .02 + d / 12000))
    send(move(x, y)); POINTED[0] = POINTED[0] if POINTED[0] == (x, y) else None
def follow(x, y): go(None, x, y, .024, 60)  # what a small program points at, picture after picture
def beam():  # is the pointer over something to write in? There it is the upright bar, in nearly every program
    c = Cursor(C.sizeof(Cursor)); return bool(U.GetCursorInfo(C.byref(c))) and bool(c.cur) and c.cur == U.LoadCursorW(None, 32513)
def please_wait():  # does the pointer ask for patience? A program that waits for somebody else (a service, a disk, the network) does no work itself, and only that tells it from one that is done
    c = Cursor(C.sizeof(Cursor)); return bool(U.GetCursorInfo(C.byref(c))) and bool(c.cur) and c.cur in (U.LoadCursorW(None, 32514), U.LoadCursorW(None, 32650))
def pointer_shows(): return not U.GetCursorInfo(C.byref(c := Cursor(C.sizeof(Cursor)))) or bool(c.flags & 3)  # 2: only Windows holds it back until the mouse moves, after a touch or where there is none. No program has hidden it
def wake_pointer(x, y):  # a show, a film or a game hides the pointer when it has not moved for a while, and a click then only brings it back. It shows again when it comes along as from a hand: a small step or a jump is not enough
    for _ in range(2):
        if pointer_shows(): time.sleep(.06); return
        at = bow((x - 160, y - 64), (x, y)); [(send(move(*at(i / 8))), time.sleep(.013)) for i in range(9)]
PRESSED_AT = [0.0, 0, 0]  # when and where a button went down last
def pressed_at(x, y): PRESSED_AT[:] = time.monotonic(), x, y
def apart(x, y):  # two presses on the same spot in quick succession are a double click, and a pull that begins with the second one is none. A person takes longer in between
    t, a, b = PRESSED_AT; left = t + U.GetDoubleClickTime() / 1000 + .03 - time.monotonic()
    if left > 0 and abs(a - x) < 8 and abs(b - y) < 8: time.sleep(left)
def click(h, x, y, which='left', count=1, hold=(), calm=False, on=None):  # ON: the open menu in which that place lies. CALM: on something that is only drawn there (a slide show, a game, a map). It looks where the pointer is only now and then, and takes a click that comes and goes in one moment for nothing
    h = front(h); go(h, x, y); here(h, x, y)
    if not is_front(h) and not family(root(U.GetForegroundWindow()), h): raise Fail('nothing was pressed: another window came to the front', 'NOT_IN_FRONT')
    if on and (not U.IsWindowVisible(on) or under(x, y) != on): raise Fail('nothing was pressed: the menu in which it lies was shut in this very moment', 'STALE_REF')  # what lies below it would get the click: "Home" where "Folder" was meant
    k = [HELD[q] for q in hold]
    if calm:
        if not pointer_shows(): wake_pointer(x, y)
        send(*[key(q, 0, None) for q in k], move(x, y)); time.sleep(.045); down = False
        try:
            for i in range(count):
                if i: time.sleep(.03)
                here(h, x, y); send(move(x, y), button(which, 0)); down = True; time.sleep(.04); send(button(which, 1)); down = False
        finally: send(*([button(which, 1)] if down else []), *[key(q, 1, None) for q in reversed(k)]); pressed_at(x, y)
        return seen([(x, y)])
    if not k: send(move(x, y), *[button(which, i) for _ in range(count) for i in (0, 1)]); pressed_at(x, y); return seen([(x, y)])
    try:
        send(*[key(q, 0, None) for q in k], move(x, y)); time.sleep(.015)
        if foreign(h, x, y): raise Fail('nothing was pressed: another window came up there in this very moment', 'COVERED')
        send(*[button(which, i) for _ in range(count) for i in (0, 1)]); pressed_at(x, y); time.sleep(.02); taken(h, .3)  # ctrl stays down until the click has been taken: a slow program looks at it only then
    finally: send(*[key(q, 1, None) for q in reversed(k)])
    seen([(x, y)])
def lies_open(g, x, y):  # is it this very window that can be seen there, or something that hangs on it? Another window of the same program is not
    f = under(x, y); g = root(g)
    for _ in range(5):
        if not f or f == g: return bool(f)
        f = U.GetWindow(f, 4)
    return False
def foreign(g, x, y): f = under(x, y); return bool(f) and not lies_open(g, x, y) and not family(f, g)  # does a window of another program lie there?
def carriers(h, x, y): return {pid(q)[1] for q in (h, U.WindowFromPoint(W.POINT(x, y))) if q}  # the threads that may be the ones to carry what is taken there
def carrying(threads):  # has it been taken? Nearly every program lets Windows itself carry its files, words and pictures, and as long as that goes on a window of this kind has caught the mouse
    return any(U.GetGUIThreadInfo(t, C.byref(g := Focus(size=C.sizeof(Focus)))) and g.capture and cls(g.capture) == 'CLIPBRDWNDCLASS' for t in threads)
def forbids(cur):  # is that the sign for "not here"? Windows 11 shows the one that every program can have, Windows 10 its own for what is carried: the first picture of a pointer in OLE32.dll
    if not cur or cur == U.LoadCursorW(None, 32648): return bool(cur)
    i = Picture(size=C.sizeof(Picture)); ok = U.GetIconInfoExW(cur, C.byref(i)); [G.DeleteObject(b) for b in (i.mask, i.color) if b]; return bool(ok) and i.number == 1 and i.module.lower().endswith('ole32.dll')
def refused(): return bool(U.GetCursorInfo(C.byref(c := Cursor(C.sizeof(Cursor))))) and forbids(c.cur)  # while something is carried: the place under the pointer takes nothing. Windows shows its sign for all programs
def in_files(f):  # is this control part of a list of files: in the Explorer, on the desktop, in a window for opening and saving?
    while f and cls(f) != 'SHELLDLL_DefView': f = U.GetAncestor(f, 1)
    return bool(f)
def of_files(x, y): return in_files(U.WindowFromPoint(W.POINT(x, y)))  # does such a list lie there? What is taken out of it Windows always carries
def at_files(h):  # the control of the window H that has the keys, when it is part of a list of files. When another window was in front meanwhile, it may be the window itself, and then no key does anything in the list
    g = Focus(size=C.sizeof(Focus)); f = g.focus if U.GetGUIThreadInfo(pid(h)[1], C.byref(g)) else None; return f if f and in_files(f) else None
def naming(h): f = at_files(h); return f if f and cls(f) == 'Edit' else None  # the little field in which a file of the window H gets its name just now
def carry(h, a, g, b, which='left', hold=(), secs=.3, sure=None):  # takes something at A in the window H and puts it down at B in the window G, the way a hand does it: a small pull that says "I am taking it", the way there, a moment over the place until it is ready, and only then the keys and the button. SURE: it is an entry of a list, and does it still lie at A? False comes back when the place at B takes nothing, and COVERED when another window came up there after the button had been let go
    front(h); apart(*a); go(h, *a); here(h, *a); settle(.02, .3); k = [HELD[q] for q in hold]; dx, dy = (6 if b[0] >= a[0] else -6), (6 if b[1] >= a[1] else -6)
    if sure and not sure(): raise Fail('its list has moved in the very moment in which it was to be taken, and something else lies there now', 'MOVED')
    its = carriers(h, *a); files = sure and of_files(*a); down = []; no = False; p = pid(h)[0]; rests = not files and (at_rest(p, its) or time.sleep(.03) or at_rest(p, its))
    busy = lambda: rests and not carrying(its) and at_rest(p, its) is False  # it has not dealt with the hand yet. Said only of a program of which Windows could tell before the press that it had nothing to do
    if foreign(h, *a): raise Fail('nothing was taken: another window came up there in this very moment', 'NOT_TAKEN')  # the button would go down in that one, and the hand would carry nothing
    send(move(*a), button(which, 0))
    try:
        time.sleep(.07)
        for i in (1, 2, 3): send(move(a[0] + dx * i // 2, a[1] + dy * i // 2)); time.sleep(.02)
        t0 = time.monotonic(); taken(h, 3)  # it may have been busy until now
        while busy() and time.monotonic() - t0 < 3: time.sleep(.02)  # some go on answering while they are. Whoever leaves with an empty hand lets go of nothing, or of it over a window that has come up meanwhile
        t0 = time.monotonic()
        while files and not carrying(its):  # with several files, or for the first time, the Explorer needs a while until it has them in its hand. When the button comes up before that, nothing is put down anywhere
            if time.monotonic() - t0 > 3: raise Fail('it could not be taken: it was pulled at for three seconds and stayed where it was', 'NOT_TAKEN')
            i += 1; send(move(a[0] + dx * 3 // 2 + i % 2, a[1] + dy * 3 // 2)); time.sleep(.02)
        travel((a[0] + dx, a[1] + dy), b, secs, 8); send(move(*b))  # only a slight bow: a tab that leaves its row becomes a window of its own
        for q in k: send(key(q, 0, None)); down.append(q)
        def covered(): raise Fail(f'it was not put down: over that place lies "{title(under(*b))[:60] or cls(under(*b))}"', 'COVERED')
        if not lies_open(g, *b): covered()
        i = 0; t0 = time.monotonic(); late = lambda: time.monotonic() - t0 < 1.5 and refused() if carrying(its) else root(g) != root(h) and time.monotonic() - t0 < 1  # the place has not said yet that it takes it, or the program still has not got it in its hand
        while i < 9 or late(): send(move(b[0] + (i % 2) * 2, b[1])); time.sleep(.03); i += 1; foreign(g, *b) and covered()  # one that comes up in the very last moment would get it: a file was dropped on a Terminal that way
        send(move(*b)); time.sleep(.02); no = carrying(its) and refused(); foreign(g, *b) and covered()
    except BaseException:
        send(*[key(q, 1, None) for q in reversed(down)]); down.clear()  # escape together with ctrl opens the Start menu, and with ctrl and shift the Task Manager
        if not is_front(h): U.SetForegroundWindow(h); time.sleep(.02)  # the window that has come up has the keyboard now, and escape would shut it unread
        send(key(27, 0, None), key(27, 1, None)); raise  # it goes back to where it was
    finally:
        had = carrying(its); send(button(which, 1)); time.sleep(.03); t0 = time.monotonic()
        while (carrying(its) or not had and busy()) and time.monotonic() - t0 < 2: time.sleep(.01)  # the program looks at the keys only when it deals with the drop: let go before that, what was to be copied is moved
        send(*[key(q, 1, None) for q in reversed(down)])
    lost = foreign(g, *b); seen([a, b], True); return 'COVERED' if lost else not no
def glide(x, y, secs=.2):  # to a place as a hand goes there, so that whatever waits for a pointer on its way notices it
    a = whereabouts(); travel(a, (x, y), secs, 3 if a == POINTED[0] else 60)  # from one entry that unfolds to the next one it stays in its row
    for q in (x, x + 1, x): send(move(q, y)); time.sleep(.01)
    POINTED[0] = x, y; seen([(x, y)], False)
def tap_at(h, x, y, which='left', count=1, secs=.02):  # for a program that looks at the screen itself, many times in a second: there in a fortieth of a second, down for as long as one picture lasts, and nobody waits for what comes of it
    h = front(h); go(h, x, y, .024); here(h, x, y)
    for i in range(count):
        if i: time.sleep(.03)
        send(move(x, y), button(which, 0))
        try: time.sleep(secs)
        finally: send(button(which, 1))
    seen([(x, y)])
def drag(h, points, which='left', steps=0):  # one stroke, in one batch: fast, and nobody moving the mouse can bend it. The window must be in front already
    x, y = points[0]; apart(x, y); send(move(x, y)); here(h, x, y); inside(h, *points[-1]) and here(h, *points[-1]); p = points
    if len(p) == 1: p = [p[0], p[0]]
    if steps: p = [(round(a[0] + (b[0] - a[0]) * i / steps), round(a[1] + (b[1] - a[1]) * i / steps)) for a, b in zip(p, p[1:]) for i in range(steps)] + [p[-1]]  # for things that are dragged and look where they are on the way
    send(move(*p[0]), button(which, 0), *[move(*q) for q in p[1:]], button(which, 1)); seen(p, len(points) < 3)
def pull(h, a, b, which='left'):  # from one place to another, the way a hand does it. Programs draw a frame or the thing itself under the pointer, and what counts is how far that has come when the button goes up: a text box of PowerPoint that was let go too early is as narrow as one letter
    (l, r), (t, u) = sorted((a[0], b[0])), sorted((a[1], b[1])); half = lambda p, q: (p + q) // 2
    spots = [(b[0] - 9, b[1] - 9, 19, 19)] + ([(b[0] - 6, half(t, u) - 6, 13, 13), (half(l, r) - 6, b[1] - 6, 13, 13)] if r - l > 60 and u - t > 60 else [])  # where it goes to, and the far edges of a frame
    apart(*a); go(h, a[0] + 1, a[1]); here(h, *a); inside(h, *b) and here(h, *b); settle(.016, .3); send(move(*a)); settle(.016, .3)  # a busy program begins somewhere on the way there when the button follows at once
    shows = lambda q: [region(*s) for s in q]; whole = (l, t, max(r - l, 1), max(u - t, 1)); was, all_ = shows(spots), region(*whole); here(h, *a); send(move(*a), button(which, 0))  # together, so that nobody who moves the mouse comes in between
    try:
        settle(.016, .3)
        for i in range(1, 9): send(move(round(a[0] + (b[0] - a[0]) * i / 8), round(a[1] + (b[1] - a[1]) * i / 8))); time.sleep(.01)
        t0 = time.monotonic(); drawn = None
        while (gone := time.monotonic() - t0) < .8:  # while it was busy with the beginning, moves have run into one and the last ones got lost: the end is told again until the frame is there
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
    if not h or is_front(h) or family(root(U.GetForegroundWindow()), h): return
    if DOWN: let_go(); raise Fail('another window came to the front: everything was let go', 'NOT_IN_FRONT')
    front(h)
def hold_down(h, *names):  # letters, shift, space, up, ..; mouse, mouse-right and mouse-middle are the buttons
    steady(h); l = tongue(); names = [x for q in names for x in (str(q).lower().split('+') if len(str(q)) > 1 else [str(q).lower()])]
    if any(n.startswith('mouse') for n in names):  # it goes down where the pointer is. Before the first key does
        p = W.POINT(); U.GetCursorPos(C.byref(p))
        try: here(h, p.x, p.y)
        except Fail as e: let_go(); raise Fail(f'{e}. The pointer is not over it: click there first', e.code) from None
    MEANT[0] = h
    if any(not n.startswith('mouse') and n not in DOWN for n in names): shut(h, 1)
    for n in names:
        if n in DOWN: continue
        if n.startswith('mouse'): b = {'mouse': 'left', 'mouse-left': 'left', 'mouse-right': 'right', 'mouse-middle': 'middle'}.get(n); up = b and button(b, 1); down = b and button(b, 0)
        else: q = combo(n, l) if n not in HELD else ([], HELD[n]); up, down = (key(q[1], 1, l), key(q[1], 0, l)) if q else (None, None)
        if not down: let_go(); raise Fail(f'there is no key called "{n}"')
        send(down); DOWN[n] = up, WHO[0]()
WHO = [lambda: None]
def let_go(*names, of=None):  # these, or everything. OF: only what is held for that one
    no = None
    for n in [str(x).lower() for x in names] or [n for n, (_, who) in list(DOWN.items()) if of is None or who is of]:
        for q in n.split('+') if len(n) > 1 else [n]:
            if not (up := DOWN.pop(q, None)): continue
            try: no or send(up[0])
            except Fail as e: no = e
            if no: threading.Thread(target=owed, args=(q, up[0]), daemon=True).start()
    if no: raise no
def owed(q, up):  # Windows has the screen for itself (it is locked, or asks for an administrator) and takes no key, not even one that goes up. It goes up as soon as that is over, or it would stay down for ever
    while q not in DOWN:
        time.sleep(.3)
        if not locked():
            try: return send(up)
            except Fail: pass
sig(U.SystemParametersInfoW, W.BOOL, C.c_uint, C.c_uint, H, C.c_uint)
def evenly(*events):  # the mouse of Windows goes further the faster it is moved, and a slider changes that once more. What looks around by so many points has to arrive as so many: both are off for the thousandth of a second in which this is sent, and never written down
    a, v = (C.c_int * 3)(), C.c_int(10); U.SystemParametersInfoW(3, 0, C.addressof(a), 0); U.SystemParametersInfoW(0x70, 0, C.addressof(v), 0); odd = a[2] or v.value != 10
    try:
        if odd: plain_ = (C.c_int * 3)(0, 0, 0); U.SystemParametersInfoW(4, 0, C.addressof(plain_), 0); U.SystemParametersInfoW(0x71, 0, H(10), 0)
        send(*events)
    finally:
        if odd: U.SystemParametersInfoW(4, 0, C.addressof(a), 0); U.SystemParametersInfoW(0x71, 0, H(v.value), 0)
WENT = [0.0]  # when the mouse was last moved on
def turn(h, dx, dy=0, secs=0):  # by so many points: looking around in a game, where the pointer itself is hidden. [(when, right, down)] of each piece. A program that keeps the mouse puts it back into the middle of its window again and again: what comes while it does so is lost or counted twice, and nothing may go beyond the edge
    steady(h); f = frame(h); n = max(1, -(-max(abs(dx), abs(dy)) // max(100, min(f[2], f[3]) // 5)), round(secs / .016)); done = [0, 0]; out = []
    for i in range(1, n + 1):
        time.sleep(max(0, WENT[0] + max(.012, secs / n if i > 1 else 0) - time.perf_counter()))
        x, y = round(dx * i / n) - done[0], round(dy * i / n) - done[1]; done = [done[0] + x, done[1] + y]; evenly(In(0, Either(m=MouseIn(x, y, 0, 0x2001)))); WENT[0] = time.perf_counter(); out.append((WENT[0], x, y))
    return out
sig(U.GetClipCursor, W.BOOL, C.POINTER(W.RECT))
def unfenced(): r = W.RECT(); return bool(U.GetClipCursor(C.byref(r))) and r.right - r.left >= U.GetSystemMetrics(78) and r.bottom - r.top >= U.GetSystemMetrics(79)
def loose_pointer(): return pointer_shows() and unfenced()  # the pointer is to be seen and may go everywhere: no program has taken the mouse
def wheel(h, x, y, clicks, side=False, hold=()):  # SIDE: to the left and right. HOLD: with ctrl held it makes larger and smaller
    h = front(h); go(h, x, y); here(h, x, y); k = [HELD[q] for q in hold]
    try: send(*[key(q, 0, None) for q in k], In(0, Either(m=MouseIn(0, 0, W.DWORD(clicks * 120).value, 0x1000 if side else 0x800)))); k and time.sleep(.05)
    finally: k and send(*[key(q, 1, None) for q in k])
    seen([(x, y)], False)

# ---- keys
KEYS = {'return': 13, 'enter': 13, 'tab': 9, 'escape': 27, 'esc': 27, 'space': 32, 'backspace': 8, 'delete': 46, 'del': 46, 'forwarddelete': 46, 'insert': 45, 'home': 36, 'end': 35, 'pageup': 33, 'pagedown': 34, 'left': 37, 'up': 38, 'right': 39, 'down': 40, 'apps': 93, 'menu': 93, 'capslock': 20, 'printscreen': 44, 'plus': 0xBB, 'minus': 0xBD, 'comma': 0xBC, 'period': 0xBE, 'slash': 0xBF, 'semicolon': 0xBA, 'quote': 0xDE, 'leftbracket': 0xDB, 'rightbracket': 0xDD, 'backslash': 0xDC, 'equal': 0xBB, 'grave': 0xC0, 'pause': 19, 'numlock': 144, 'scrolllock': 145, 'volumeup': 0xAF, 'volumedown': 0xAE, 'mute': 0xAD, 'volumemute': 0xAD, 'play': 0xB3, 'playpause': 0xB3, 'nexttrack': 0xB0, 'prevtrack': 0xB1, 'stoptrack': 0xB2, 'browserback': 0xA6, 'browserforward': 0xA7, 'win': 0x5B, 'windows': 0x5B,
        **{f'numpad{i}': 0x60 + i for i in range(10)}, 'numpadmultiply': 0x6A, 'numpadplus': 0x6B, 'numpadminus': 0x6D, 'numpadperiod': 0x6E, 'numpaddivide': 0x6F, **{f'f{i}': 111 + i for i in range(1, 25)}}
HELD = {'ctrl': 17, 'control': 17, 'cmd': 17, 'command': 17, 'shift': 16, 'alt': 18, 'option': 18, 'win': 0x5B, 'super': 0x5B}  # what a Mac calls cmd is ctrl here
FAR = {33, 34, 35, 36, 37, 38, 39, 40, 44, 45, 46, 91, 92, 93, *range(0xA6, 0xB8)}  # keys with a second code
def tongue(): return U.GetKeyboardLayout(pid(U.GetForegroundWindow())[1])
def key(vk, up, l): return In(1, Either(k=KeyIn(vk, U.MapVirtualKeyExW(vk, 0, l), 2 * up | (vk in FAR), 0, 0)))
def combo(c, l):  # 'ctrl+shift+s' as key numbers. None: not one for here
    *m, last = c.lower().split('+') if not c.endswith('+') else [*c[:-1].lower().rstrip('+').split('+'), '+']; m = [x for x in m if x]
    if any(x not in HELD for x in m): return None
    if last in HELD: return [HELD[x] for x in m], HELD[last]  # alt alone goes to the menus
    m = [HELD[x] for x in m]; v = KEYS.get(last)
    if v is None and len(last) == 1 and last.isascii() and last.isalnum() and (m or U.VkKeyScanExW(last, l) == -1): v = ord(last.upper())  # with a Russian or Greek keyboard there is no key that writes an s, but ctrl+s is where it always is
    if v is None and len(last) == 1:
        s = U.VkKeyScanExW(last, l)
        if s == -1 or s >> 8 & 6: return None
        v = s & 255; m += [16] * (s >> 8 & 1 and 16 not in m)
    return None if v is None else (m, v)
def chord(c):  # keys for Windows itself, whichever window is in front: win+e, win+shift+s, volumeup
    q = combo(c, tongue())
    if q is None: raise Fail(f'there is no key called "{c}"')
    m, v = q; not_theirs(c)
    if 0x5B in m and v == 0x4C: raise Fail('win+l is not pressed: it would lock the computer, and only the person can open it again', 'POLICY_DENIED')
    if 18 in m and v == 115: raise Fail('alt+f4 needs a window: pc close APP', 'POLICY_DENIED')
    through(); polite(); send(*loose(), *[key(x, 0, None) for x in m], key(v, 0, None)); time.sleep(.03); send(key(v, 1, None)); time.sleep(.02); send(*[key(x, 1, None) for x in reversed(m)])
AWAY = (({18}, 115), ({18}, 9), ({18}, 27), ({17}, 27), ({17, 16}, 27))  # alt+f4, alt+tab, alt+escape, ctrl+escape, ctrl+shift+escape: they take the program away from the work, or close it
def leads_away(c): q = combo(c, tongue()); return bool(q) and any(a <= set(q[0]) and q[1] == b for a, b in AWAY)
def loose(): return [key(v, 1, None) for v in (16, 17, 18, 91, 92) if U.GetAsyncKeyState(v) & 0x8000]  # what somebody happens to hold down
def taken(h, most=.3):  # has the window dealt with the last key? Between two answers it takes one message out of its queue: ctrl down, the letter down, the letter up
    end = time.monotonic() + most; n = 0
    while n < 4 and U.IsWindow(h) and time.monotonic() < end: n += ask(h, 0, ms=100) is not None
OWN = ('edit', 'richedit', 'button', 'combo', 'listbox', 'sys', 'msctls', 'tool', '#32770', '_ww', 'excel', 'mdiclass', 'paneclass', 'netui', 'directui', 'scintilla', 'consolewindow', 'cascadia', 'windowsforms', 'hwndwrapper', 'bosa', 'fullpage')
def paints(h): return not cls(h).lower().startswith(OWN)  # no window of a kind that is known to be told about each key: a game may look at the keyboard only once for every picture it paints, and a key that is down for a thousandth of a second was never there
def press(h, c, mine=False):  # mine: a window that came up during the work, so it may be closed
    not_theirs(c); h = front(h); l = tongue(); q = combo(c, l)
    if q is None: return False
    m, v = q
    if not mine and leads_away(c): raise Fail(f'{c} is not pressed: it would close this window or leave it' + (', and it was open before the work began' if v == 115 else ''), 'POLICY_DENIED')
    if m in ([17], [17, 16]) and v in (67, 88, 45) or m == [91, 16] and v == 83: COPIED[:] = U.GetClipboardSequenceNumber(), time.monotonic()
    if not m and paints(focus().focus or h): shut(h); send(*loose(), key(v, 0, l)); time.sleep(.035); send(key(v, 1, l)); return True
    send(*loose(), *[key(x, 0, l) for x in m], key(v, 0, l), key(v, 1, l))
    if m:
        try: time.sleep(.012); taken(h)  # a person holds them a little longer than the key, and some programs look only then
        finally: send(*[key(x, 1, l) for x in reversed(m)])
    return True

# ---- text
def native(h):  # an input method that would turn letters into signs is on
    w = I.ImmGetDefaultIMEWnd(h); return bool(w and ask(w, 0x283, 5, ms=200) and (ask(w, 0x283, 1, ms=200) or 0) & 1)
def latin(h):  # an open input method takes keys for itself, also where they are shortcuts, and on some pages every key, the arrows too, even while it is set to plain letters. Shut for the moment. What opens it again, None when nothing had to be done
    w = I.ImmGetDefaultIMEWnd(h) if h else None
    if not w or not ask(w, 0x283, 5, ms=200): return None
    was = ask(w, 0x283, 1, ms=200) or 0; ask(w, 0x283, 6, 0, 200); time.sleep(.02)
    return lambda: (taken(h, .1), ask(w, 0x283, 6, 1, 200), ask(w, 0x283, 2, was, 200))
SHUT, LOOKED = {}, [None, 0.0]  # control with the cursor -> (what opens its input method again, for whom it is shut); and where that was last looked at, and when
def shut(h, often=0):  # keys shall arrive as keys, not as the beginnings of signs. Until opened()
    g = focus().focus or h; now = time.monotonic()
    if LOOKED[0] == g and now - LOOKED[1] < often: return
    LOOKED[:] = g, now; back = latin(g)
    if back: SHUT[g] = back, WHO[0]()
def opened(of=None, to=None):  # everything as it was before. OF: only what was shut for that one. TO: somebody else goes on with it
    for g, (back, who) in list(SHUT.items()):
        if of is not None and who is not of: continue
        if to is not None: SHUT[g] = back, to; continue
        SHUT.pop(g, None); LOOKED[0] = None; back()
EDITS = ('edit', 'richedit', 'tedit', 'tmemo', 'windowsforms10.edit', 'windowsforms10.richedit', 'windowsforms10.window.8.richedit')
SLOW = ('windows.ui.', 'microsoft.ui.', 'inputsite', 'inputnonclient', 'richeditd2dpt', 'applicationframe')  # these look up a typed sign later, when the next one may already lie in its place
def unborn(h):  # a window that has only just come up: its text field is there and cannot be seen yet, and the window itself still has the cursor. Until it is shown such a field may be emptied once more, and what was put into it is gone
    if focus().focus not in (h, None): return False
    got = []; f = C.WINFUNCTYPE(W.BOOL, H, H)(lambda c, _: not (cls(c).lower().startswith(EDITS) and not U.IsWindowVisible(c) and got.append(c) is None)); U.EnumChildWindows(h, f, None); return bool(got)
def insert(h, text):  # straight into an ordinary text field, in no time, however long. None: that is not one
    c = cls(h).lower()
    if not c.startswith(EDITS) or c == 'richedit60w': return None
    if U.GetWindowLongW(h, -16) & 0x800: raise Fail('that field can only be read', 'READ_ONLY')
    b = C.create_unicode_buffer(text.replace('\r\n', '\n').replace('\n', '\r\n')); return ask(h, 0xC2, 1, C.cast(b, H), 4000) is not None
def mark(h):  # how much text an ordinary text field holds and where the cursor stands in it: whether a key did something there can be seen from that. None for anything else
    c = cls(h).lower() if h else ''
    if not c.startswith(EDITS): return None
    n = ask(h, 0x0E, ms=200); return None if n is None else (n, ask(h, 0xB0, ms=200))
def take_out(h, at): return ask(h, 0xB1, at, at + 1) is not None and ask(h, 0x303) is not None  # one sign out of such a field, without the keyboard: another window may have that now
def many_lines(h): return bool(U.GetWindowLongW(h, -16) & 4) or cls(h).lower().startswith('richeditd2dpt')
def units(text): b = text.replace('\r\n', '\n').replace('\n', '\r').encode('utf-16-le'); return [int.from_bytes(b[i:i + 2], 'little') for i in range(0, len(b), 2)]
def chars(h, text):  # into the queue of the control with the cursor: no keyboard, no input method in between
    end = time.monotonic() + 30
    for u in units(text):
        while not U.PostMessageW(h, 0x102, u, 1):
            if time.monotonic() > end or not U.IsWindow(h): raise Fail('the program did not take all of the text', 'TIMEOUT', True)
            time.sleep(.01)
    return ask(h, 0, ms=2000) is not None
def signs(h, text, gap=0):  # typed as signs, not as keys: the same on every keyboard and with every input method
    n = 0; send(*loose())
    for ch in text.replace('\r\n', '\n'):
        if n % 10 == 0 and not is_front(h): raise Fail(f'another window came to the front after {n} of {len(text)} signs', 'NOT_IN_FRONT', n > 0)
        if ch in '\n\t': v = 13 if ch == '\n' else 9; send(key(v, 0, None), key(v, 1, None))
        else: send(*[In(1, Either(k=KeyIn(0, u, f, 0, 0))) for u in units(ch) for f in (4, 6)])
        n += 1; gap and time.sleep(gap)
def struck(h, text, gap=.012):  # typed as a person does it, key by key, for programs that look at the keyboard itself and take no signs. False: one of them is on no key of this keyboard, and nothing was typed
    h = front(h); l = tongue(); rows = []; caps = U.GetKeyState(20) & 1
    for ch in text.replace('\r\n', '\n'):
        s = {'\n': 13, '\t': 9}.get(ch) or U.VkKeyScanExW(ch, l)
        if s == -1 or s >> 8 & 0xf8: return False
        v, m = s & 255, s >> 8 & 7; rows.append((v, [16] * ((m & 1) ^ (caps and ch.isalpha() and ch.isascii())) + [17] * (m >> 1 & 1) + [18] * (m >> 2)))
    shut(h); send(*loose()); down = []
    try:
        for i, (v, m) in enumerate(rows):
            if i % 10 == 0 and not is_front(h): raise Fail(f'another window came to the front after {i} of {len(rows)} signs', 'NOT_IN_FRONT', i > 0)
            if m != down:  # some programs look at shift only when they come to the letter, a picture later: it goes down well before the letter does, and up well after it
                i and time.sleep(.045); send(*[key(x, 1, l) for x in reversed(down) if x not in m], *[key(x, 0, l) for x in m if x not in down]); down = m; time.sleep(.03)
            send(key(v, 0, l)); time.sleep(gap); send(key(v, 1, l)); time.sleep(.003)
    finally: down and (time.sleep(.05), send(*[key(x, 1, l) for x in reversed(down)]))
    return True
# for steps in a row (burst in pc.py): the window was proven to be in front at the beginning, here it is only looked at, which costs nothing
def tap(h, c):  # a key without ctrl or alt. It takes its place behind everything that was sent before it
    if not is_front(h): raise Fail(f'"{title(root(U.GetForegroundWindow()))[:60]}" came to the front', 'NOT_IN_FRONT')
    send(*loose(), key(KEYS[c], 0, None), key(KEYS[c], 1, None))
def says(h):  # what a control of an ordinary window shows, a date field for example. '' when it does not answer
    b = C.create_unicode_buffer(300); r = C.c_size_t(); return b.value if U.SendMessageTimeoutW(h, 13, 300, C.addressof(b), 2, 400, C.byref(r)) else ''
def child(x, y): return U.WindowFromPoint(W.POINT(x, y))  # the very control under a point, not the window it lies in
def floats(h): return bool(U.GetWindowLongW(h, -20) & 0x08000000)  # a window that never takes the keyboard, not even when it is clicked
def pointer(): p = W.POINT(); return (p.x, p.y) if U.GetCursorPos(C.byref(p)) else None
def belongs(a, b): return a == b or bool(U.IsChild(a, b)) or bool(U.IsChild(b, a))  # is one of these two parts of a window inside the other?
def give(h):  # the keyboard back to this part of a window, where its cursor still stands
    me, other = K.GetCurrentThreadId(), pid(h)[1]; tied = other != me and U.AttachThreadInput(me, other, True)
    try: U.SetFocus(h)
    finally: tied and U.AttachThreadInput(me, other, False)
    return belongs(focus().focus or 0, h)
def holds(h):  # all the text in an ordinary text field. None: it is too long, a password, or it does not tell
    n = ask(h, 0x0E, ms=200)
    if n is None or n > 200000 or U.GetWindowLongW(h, -16) & 0x20: return None
    b = C.create_unicode_buffer(n + 2); return b.value if ask(h, 0x0D, n + 2, C.cast(b, H)) is not None else None
# the clipboard belongs to the person: what is on it is kept and put back, and what passes through stays out of its history
NOT_KEPT = ('ExcludeClipboardContentFromMonitorProcessing', 'CanIncludeInClipboardHistory', 'CanUploadToCloudClipboard')
def board(f, tries=20):
    for _ in range(tries):
        if U.OpenClipboard(None):
            try: return f()
            finally: U.CloseClipboard()
        time.sleep(.01)
def free_board(most=.04):  # what was just put on the clipboard is looked at by others: Windows itself, the history, programs that share it with another computer. As long as one of them holds it, a program that wants to paste gets nothing
    end = time.monotonic() + most; n = 0
    while n < 2 and time.monotonic() < end:
        if ok := U.OpenClipboard(None): U.CloseClipboard()
        n = n + 1 if ok else 0; time.sleep(.001)
def kept(most=200_000_000, secs=1.0):  # everything on the clipboard, or None when it cannot be kept whole
    def f():
        out, n, k, end = [], 0, 0, time.monotonic() + secs
        while k := U.EnumClipboardFormats(k):
            b = C.create_unicode_buffer(120); U.GetClipboardFormatNameW(k, b, 120)
            if b.value == 'DataObject' and not U.IsClipboardFormatAvailable(13): return None  # a chart, a shape, files: only the program it was copied in can hand it over
            if k in (2, 3, 9, 14) or 0x80 <= k <= 0x8E or 0x200 <= k <= 0x3FF or b.value in ('DataObject', 'Ole Private Data', *NOT_KEPT): continue  # Windows makes the picture ones again from what is kept
            if k in (8, 17) and any(x in (8, 17) for x, _ in out): continue  # the same picture in another form: Windows makes one from the other
            g = U.GetClipboardData(k)
            if time.monotonic() > end: return None
            if not g or not (z := K.GlobalSize(g)): continue
            n += z
            if n > most or not (p := K.GlobalLock(g)): return None
            out.append((k, C.string_at(p, z))); K.GlobalUnlock(g)
        was = Was(out); was.secret = bool(U.IsClipboardFormatAvailable(U.RegisterClipboardFormatW(NOT_KEPT[0]))); return was
    return board(f)
class Was(list): secret = True  # what was on the clipboard before. When it comes back it is only marked as a secret if it was one
def put(items, quiet=True):  # QUIET: only lent for a moment, so it does not belong into the history of the clipboard
    def f():
        U.EmptyClipboard()
        for k, d in [*items, *[(U.RegisterClipboardFormatW(n), b'\0\0\0\0') for n in NOT_KEPT[not getattr(items, 'secret', True):] if quiet]]:
            g = K.GlobalAlloc(2, max(1, len(d))); C.memmove(K.GlobalLock(g), d, len(d)); K.GlobalUnlock(g)
            if not U.SetClipboardData(k, g): K.GlobalFree(g)
        return True
    return board(f)
def paste(h, text, arrived=None, secs=.8, refused=None, same=None):  # False: not possible without losing what is on the clipboard. REFUSED: closes the box in which a program says that it cannot paste, if there is one. SAME: does the field provably still hold what it held? Only then it is pasted once more
    was = kept()
    if was is None or not put([(13, text.replace('\r\n', '\n').replace('\n', '\r\n').encode('utf-16-le') + b'\0\0')]): return False
    try:
        free_board()
        if not press(h, 'ctrl+v'): return False
        t0 = was_ = time.monotonic(); n = toil(h); calm = 0; tries = 3 if arrived else 1; soon = 2 if modern(h) else .3; nothing = lambda: tries > 1 and same and same()  # on a page the thread of the window has nothing to do while the page is still at work with the text: there only time tells
        while True:  # the old clipboard comes back when the text has arrived, or, for a program that does not tell, when it has done its work. Never while it is still busy: it would paste what the person had copied
            if arrived and arrived(): break
            time.sleep(.02 if arrived else .15); t = time.monotonic() - t0; m = toil(h); now_ = time.monotonic(); busy = (m - n) / max(now_ - was_, .001) > .25 or ask(h, 0, ms=300) is None; n, was_ = m, now_; calm = 0 if busy else calm + 1
            if tries > 1 and (refused and not U.IsWindowEnabled(h) and refused() or t > soon and calm > 6 and nothing()): tries -= 1; free_board(.2); press(h, 'ctrl+v'); t0 = time.monotonic(); calm = 0; continue  # it has nothing to do any more and nothing came in, or it says so: somebody else held the clipboard in that moment
            if t > (secs if arrived else .6) and calm > (12 if arrived else 3) and not (t < soon + .4 and nothing()) or t > 12: break
    finally: put(was) if was else board(lambda: U.EmptyClipboard() or True)
    return True
class Lent:  # the clipboard for several texts one after the other: kept once and put back once. What the person copies meanwhile is what they get back
    def __init__(s): s.was = s.mine = None; s.at = 0
    def put(s, text):  # False: not possible without losing what is on it
        if s.mine is None or U.GetClipboardSequenceNumber() != s.at:
            if (now := kept()) is None: return False
            if s.mine is None or not (dict(now).get(13) or b'').startswith(s.mine): s.was = now
        m = text.encode('utf-16-le') + b'\0\0'
        if not put([(13, m)]): return False  # somebody holds it: nothing on it was changed, so nothing is put back for this
        s.mine = m; s.at = U.GetClipboardSequenceNumber(); free_board(); return True
    def back(s):
        if s.mine is None: return
        if U.GetClipboardSequenceNumber() != s.at and not (dict(kept() or []).get(13) or b'').startswith(s.mine): s.mine = None; return  # something new is on it, also when it is too much to be read
        put(s.was) if s.was else board(lambda: U.EmptyClipboard() or True); s.mine = None

# ---- rest
def state(h=None): g = focus(); f = U.GetForegroundWindow(); return f, g.focus, g.flags & 28, g.menu
# Windows tells by itself when a window appears, comes to the front, gets the cursor, changes its title or opens a menu: a bell to sleep on, so that nobody has to be asked again and again
sig(U.SetWinEventHook, H, W.DWORD, W.DWORD, H, H, W.DWORD, W.DWORD, W.DWORD); sig(U.UnhookWinEvent, W.BOOL, H); sig(U.GetMessageW, C.c_int, C.POINTER(W.MSG), H, C.c_uint, C.c_uint); sig(U.SetTimer, C.c_size_t, H, C.c_size_t, C.c_uint, H); sig(U.GetDesktopWindow, H)
sig(K.CreateWaitableTimerExW, H, H, H, W.DWORD, W.DWORD); sig(K.SetWaitableTimer, W.BOOL, H, C.POINTER(C.c_longlong), C.c_long, H, H, W.BOOL); sig(K.WaitForMultipleObjects, W.DWORD, W.DWORD, C.POINTER(H), W.BOOL, W.DWORD)
sig(K.OpenThread, H, W.DWORD, W.BOOL, W.DWORD); sig(K.QueryThreadCycleTime, W.BOOL, H, C.POINTER(C.c_ulonglong)); sig(K.QueryProcessCycleTime, W.BOOL, H, C.POINTER(C.c_ulonglong))
RINGS = ((3, 7), (0x10, 0x11), (0x8002, 0x8003), (0x8005, 0x8005), (0x800C, 0x800C), (0x8017, 0x8018))  # in front, menus; dialogs; shown, hidden; the cursor; a name; hidden and shown by Windows itself. Never places (0x800B): those ring without end
class Bell(threading.Thread):  # only while somebody waits: half a minute after the last one Windows is told to keep quiet again
    def __init__(s): super().__init__(name='bell', daemon=True); s.up = 0; s.used = time.time(); s.stir, s.told, s.front = {}, {}, {}; s.topped = 0; s.start()  # UP: since when it is heard, 0 when it is not. STIR: when each program has last shown, hidden or handed on something. TOLD: also when only a name has changed. FRONT: when one of its windows has last come to the front
    def ring(s, hook, what, h, thing, child, thread, ms):
        if thing in (-8, -9): return  # the blinking line in a text, which is hidden and shown again with every sign, and the pointer of the mouse: neither is news
        try:
            now = time.time(); p = pid(h)[0] if h else 0; s.told[p] = now
            if what != 0x800C: s.stir[p] = now
            if what == 3: s.front[p] = now
            top = what < 0x8000 or not thing and not child and U.GetAncestor(h, 1) == U.GetDesktopWindow()  # a window of its own, not something in one
            if top: s.topped = now
            for e in tuple(EARS): K.SetEvent(e[1]); top and K.SetEvent(e[2])
        except Exception: pass  # that window has gone already
    def run(s):
        f = C.WINFUNCTYPE(None, H, W.DWORD, H, C.c_long, C.c_long, W.DWORD, W.DWORD)(s.ring); hooks = [U.SetWinEventHook(a, b, None, f, 0, 0, 0) for a, b in RINGS]; U.SetTimer(None, 0, 5000, None); m = W.MSG()
        if all(hooks): s.up = time.time()
        while time.time() - s.used < 30 and U.GetMessageW(C.byref(m), None, 0, 0) > 0: pass  # RING is called from in there
        s.up = 0; [U.UnhookWinEvent(q) for q in hooks if q]
BELL = [None]; CLOCK = threading.local(); EARS = []; HANGS = threading.Lock()
def ear():  # everybody who waits has one of their own: a single one for two would wake only the first. (whose, for everything, for windows only, a clock exact to half a millisecond where Windows can do that)
    if not hasattr(CLOCK, 'e'):
        with HANGS:
            gone = [e for e in EARS if not e[0].is_alive()]; EARS[:] = [e for e in EARS if e[0].is_alive()]; [K.CloseHandle(x) for e in gone for x in e[1:] if x]
            CLOCK.e = threading.current_thread(), K.CreateEventW(None, False, False, None), K.CreateEventW(None, False, False, None), K.CreateWaitableTimerExW(None, None, 2, 0x1F0003) or K.CreateWaitableTimerExW(None, None, 0, 0x1F0003); EARS.append(CLOCK.e)
    return CLOCK.e
def listen(secs=0):  # SECS: for so long nobody will ask, and it is to stay awake all the same
    b = BELL[0]
    if not b or not b.is_alive():
        with HANGS: b = BELL[0] if BELL[0] and BELL[0].is_alive() else Bell(); BELL[0] = b
    b.used = max(b.used, time.time() + secs); return b
def fronted(p, since): b = BELL[0]; return b and b.up and next((q for q, t in list(b.front.items()) if q != p and t > since), 0)  # has a window of another program than P come to the front since then? Which program that is
def stirred(p): b = BELL[0]; return not b or not b.up or b.up >= LAST[0] or b.stir.get(p, 0) >= LAST[0]  # has it shown, hidden or handed on something since the last input? True also when nobody could hear it
def topped(): return BELL[0].topped if BELL[0] and BELL[0].up else 9e9  # when a window of its own has last come, gone or changed its name. Unknown: as if it were now
def told(p): return BELL[0].told.get(p, 0) if BELL[0] else 0  # when this program has last told that something is new
def nap(secs, top=False, least=.004):  # sleeps until the bell rings, SECS at most: whoever waits looks again then, and after that time in any case, for not every program rings. TOP: only for windows, not for what happens in them. True: it rang
    listen(); _, all_, tops, clock = ear(); time.sleep(min(secs, least))  # what comes in one burst is looked at once
    if secs <= least: return False
    if not clock: time.sleep(secs - least); return False
    K.SetWaitableTimer(clock, C.byref(C.c_longlong(-int((secs - least) * 1e7))), 0, None, None, False); return K.WaitForMultipleObjects(2, (H * 2)(tops if top else all_, clock), False, int(secs * 1000) + 500) == 0
def speed():  # steps of the processor in a second: work is counted in them, exactly, where the clock of H.cpu only moves every 16 ms
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r'HARDWARE\DESCRIPTION\System\CentralProcessor\0') as k: return winreg.QueryValueEx(k, '~MHz')[0] * 1e6
    except OSError: return 2.5e9
SPEED = speed()
def worked(p):  # as cpu(), to a millionth of a second
    h = K.OpenProcess(0x1000, False, p); n = C.c_ulonglong()
    try: return n.value / SPEED if h and K.QueryProcessCycleTime(h, C.byref(n)) else 0
    finally: h and K.CloseHandle(h)
def toil(h):  # seconds of work that the thread of a window, and the one with the cursor, have done so far
    a = 0
    for t in {pid(x)[1] for x in (h, focus().focus) if x and (x == h or pid(x)[0] == pid(h)[0])}:
        q = K.OpenThread(0x800, False, t); n = C.c_ulonglong()
        if q: a += n.value if K.QueryThreadCycleTime(q, C.byref(n)) else 0; K.CloseHandle(q)
    return a / SPEED
KEEPS = ('_wwg', 'excel', 'paneclassdc', 'mdiclass', 'edit', 'richedit20', 'richedit50', 'richedit60', 'tedit', 'tmemo', 'windowsforms10', 'combobox', 'button', 'listbox', 'syslistview32', 'systreeview32')  # these do what a key asks for before they answer the next question
PAGES = (*SLOW, 'chrome_widgetwin', 'mozilla', 'winuidesktop', 'webview', 'cabinetwclass', 'progman', 'workerw', 'qt', 'wx')  # here other threads and processes do the work, and the one with the window has nothing to do meanwhile
def modern(h): return any(cls(x).lower().startswith(PAGES) for x in {h, focus().focus} if x)
class Calm:  # the proof that the last key or click has set off nothing more: the program has answered twice since then, the thread of its window has done no work in between, and nothing has been shown, hidden or handed on. Only for kinds of windows that work one thing after the other, and never for a dialog, which may close on what was pressed: there is no proof then, only time
    def __init__(s, plain=False): s.plain, s.f, s.q, s.sure = plain, None, [], False
    def __del__(s): [K.CloseHandle(q) for q in s.q]
    def work(s):
        n = C.c_ulonglong(); a = [K.QueryThreadCycleTime(q, C.byref(n)) and n.value for q in s.q]; return sum(a) if a and all(a) else None
    def look(s, secs=.007):  # asked again and again, some milliseconds apart
        f, g = U.GetForegroundWindow(), focus().focus; listen()
        if (f, g) != s.f:
            c = cls(g or f).lower(); s.f, s.n = (f, g), 0; s.__del__(); s.q = [q for t in {pid(x)[1] for x in (f, g) if x} if (q := K.OpenThread(0x800, False, t))]
            s.sure = bool(f) and not U.GetWindow(f, 4) and not cls(f).lower().startswith(('#32770', *PAGES)) and (c.startswith(KEEPS) or s.plain and c.startswith('richeditd2dpt')); s.did, s.at, s.since = s.work(), time.time(), time.time(); return False
        if not s.sure or stirred(pid(f)[0]): return False
        if any(ask(x, 0, ms=150) is None for x in {f, g} if x): s.n, s.since = 0, time.time(); return False
        n, now = s.work(), time.time(); busy = n is None or s.did is None or n - s.did > SPEED * (.0005 + .03 * (now - s.at)); s.did, s.at = n, now
        if busy: s.n, s.since = 0, now; return False
        s.n += 1; return s.n > 1 and now - max(s.since, LAST[0]) >= secs
PROVEN = [0, None]  # after which input it was proven that nothing had come of it, and how things stood then
def still(): return PROVEN[0] == LAST[0] and PROVEN[1] == state() and not stirred(pid(U.GetForegroundWindow())[0])
def late_bars(h): return .42 if cls(h) == 'SALFRAME' else 0  # LibreOffice tells its bars a third of a second after the last key or click what is marked now, and writes over what was put into one of their fields meanwhile
def settle(quiet=.05, secs=1.0, plain=False):  # what the last key or click set off has come to rest. That is known at once where nothing has happened (Calm), and otherwise when nothing has moved for QUIET. PLAIN: it was no shortcut, nothing is about to open
    end = time.monotonic() + secs; was = state(); since = time.monotonic(); calm = Calm(plain); calm.look()
    while time.monotonic() < end:
        nap(.005 if calm.sure else .008); f = U.GetForegroundWindow()
        if f and ask(f, 0, ms=150) is None: since = time.monotonic(); continue
        if (now := state()) != was: was, since = now, time.monotonic()
        elif time.monotonic() - since > quiet: return True
        elif calm.look(): PROVEN[:] = LAST[0] if plain else 0, was; return True
    return False

# ---- pictures
def scale(h):  # a program that knows nothing of display scaling draws itself small, and Windows enlarges it on the way to the screen
    x, y = C.c_uint(96), C.c_uint(96)
    try: S = C.WinDLL('shcore'); sig(S.GetDpiForMonitor, C.c_long, H, C.c_int, C.POINTER(C.c_uint), C.POINTER(C.c_uint)); S.GetDpiForMonitor(U.MonitorFromWindow(h, 2), 0, C.byref(x), C.byref(y)); return x.value / (U.GetDpiForWindow(h) or x.value)
    except (OSError, AttributeError): return 1
class Head(C.Structure): _fields_ = [('size', W.DWORD), ('w', W.LONG), ('h', W.LONG), ('planes', W.WORD), ('bits', W.WORD), ('comp', W.DWORD), ('img', W.DWORD), ('x', W.LONG), ('y', W.LONG), ('used', W.DWORD), ('imp', W.DWORD)]
def picture(h=None):  # (width, height, bytes as BGRX) of a window, also when it is covered, or of all screens. Smaller than the window when the program draws itself small
    if h: X, Y, w, t = frame(h); r = W.RECT(); U.GetWindowRect(h, C.byref(r)); z = scale(h); fw, ft, dx, dy, w, t = (round(v / z) for v in (r.right - r.left, r.bottom - r.top, X - r.left, Y - r.top, w, t))
    else: X, Y, w, t = (U.GetSystemMetrics(i) for i in (76, 77, 78, 79)); fw, ft, dx, dy = w, t, 0, 0
    if w < 1 or t < 1 or h and U.IsIconic(h): raise Fail('a minimized window has no picture', 'MINIMIZED')
    s = U.GetDC(None); d = G.CreateCompatibleDC(s); p = H(); b = G.CreateDIBSection(s, C.byref(Head(40, fw, -ft, 1, 32)), 0, C.byref(p), None, 0); old = G.SelectObject(d, b)
    try:
        if h and stuck(h): raise Fail('that program does not answer right now', 'APP_UNRESPONSIVE')
        ok = within(4, lambda: U.PrintWindow(h, d, 2)) if h else G.BitBlt(d, 0, 0, w, t, s, X, Y, 0x40CC0020)
        if not ok and h and is_front(h) and scale(h) == 1: ok = G.BitBlt(d, dx, dy, w, t, s, X, Y, 0x40CC0020)  # it does not draw itself for others, but it is there to be seen
        if not ok: raise Fail('that window gives no picture of itself', 'ACTION_FAILED')
        G.GdiFlush(); raw = C.string_at(p, fw * ft * 4)
        return (w, t, raw) if (fw, ft) == (w, t) else (w, t, b''.join(raw[((y + dy) * fw + dx) * 4:((y + dy) * fw + dx + w) * 4] for y in range(t)))
    finally: G.SelectObject(d, old); G.DeleteObject(b); G.DeleteDC(d); U.ReleaseDC(None, s)

def cpu(p):  # seconds of work a process has done so far: is it busy, although nothing moves on its window?
    h = K.OpenProcess(0x1000, False, p); t = [W.FILETIME() for _ in range(4)]
    if not h: return 0
    try: return sum(x.dwHighDateTime * 4294967296 + x.dwLowDateTime for x in t[2:]) / 1e7 if K.GetProcessTimes(h, *map(C.byref, t)) else 0
    finally: K.CloseHandle(h)
EYE = [None, 0, 0, False]  # the camera (pc_live.py), how often a piece of the screen was wanted, until when it is not tried again, and whether the drawn pointer is to be seen on pictures at the moment
def camera():  # the newest picture straight from the graphics card: a small piece in half a millisecond instead of sixteen. None where that does not work. It takes a tenth of a second to begin, so not for the first look of a call that stands alone
    EYE[1] += 1
    if EYE[3] or EYE[1] < 4 or time.monotonic() < EYE[2]: return None
    if not EYE[0]:
        try: import pc_live; EYE[0] = pc_live.Camera()
        except (ImportError, SyntaxError, OSError, AttributeError): EYE[2] = time.monotonic() + 9e9
    return EYE[0]
def region(x, y, w, h):  # a piece of the screen as it looks now, as BGRX
    if c := camera():
        try: return c.take(x, y, w, h)[0]
        except OSError: EYE[2] = time.monotonic() + 20  # somebody else has the screen, or it is locked
    s = U.GetDC(None); d = G.CreateCompatibleDC(s); p = H(); b = G.CreateDIBSection(s, C.byref(Head(40, w, -h, 1, 32)), 0, C.byref(p), None, 0); old = G.SelectObject(d, b)
    try: G.BitBlt(d, 0, 0, w, h, s, x, y, 0xCC0020); G.GdiFlush(); return C.string_at(p, w * h * 4)
    finally: G.SelectObject(d, old); G.DeleteObject(b); G.DeleteDC(d); U.ReleaseDC(None, s)

V = C.WinDLL('version'); sig(V.GetFileVersionInfoSizeW, W.DWORD, W.LPCWSTR, H); sig(V.GetFileVersionInfoW, W.BOOL, W.LPCWSTR, W.DWORD, W.DWORD, H); sig(V.VerQueryValueW, W.BOOL, H, W.LPCWSTR, C.POINTER(H), C.POINTER(C.c_uint))
def file_of(p):  # the program file of a process
    h = K.OpenProcess(0x1000, False, p)
    if not h: return ''
    try: b, n = C.create_unicode_buffer(600), W.DWORD(600); return b.value if K.QueryFullProcessImageNameW(h, 0, b, C.byref(n)) else ''
    finally: K.CloseHandle(h)
def parent(p):  # the process that has started this one
    class Info(C.Structure): _fields_ = [('a', H), ('peb', H), ('b', H * 2), ('pid', H), ('up', H)]
    h = K.OpenProcess(0x1000, False, p)
    if not h: return 0
    try: i = Info(); n = C.c_ulong(); return int(i.up or 0) if C.windll.ntdll.NtQueryInformationProcess(H(h), 0, C.byref(i), C.sizeof(i), C.byref(n)) == 0 else 0
    finally: K.CloseHandle(h)
def called(file):  # what a program calls itself: (its name, its number)
    n = V.GetFileVersionInfoSizeW(file, None)
    if not n: return '', ''
    b = C.create_string_buffer(n); p, z = H(), C.c_uint()
    if not V.GetFileVersionInfoW(file, 0, n, b) or not V.VerQueryValueW(b, '\\VarFileInfo\\Translation', C.byref(p), C.byref(z)) or z.value < 4: return '', ''
    a, c = C.cast(p, C.POINTER(W.WORD))[:2]
    def of(k): return C.wstring_at(p.value).strip() if V.VerQueryValueW(b, f'\\StringFileInfo\\{a:04x}{c:04x}\\{k}', C.byref(p), C.byref(z)) and z.value else ''
    return of('FileDescription') or of('ProductName'), of('ProductVersion')
sig(U.GetMenu, H, H); sig(U.GetSubMenu, H, H, C.c_int); sig(U.GetMenuItemCount, C.c_int, H); sig(U.GetMenuStringW, C.c_int, H, C.c_uint, W.LPWSTR, C.c_int, C.c_uint)
def menus(h, deep=3):  # the menu bar of an older program, as Windows itself knows it, without opening anything: [(text, [what is below])]
    def read(m, d):
        out = []
        for i in range(max(0, min(U.GetMenuItemCount(m), 80))):
            b = C.create_unicode_buffer(200); U.GetMenuStringW(m, i, b, 200, 0x400); s = U.GetSubMenu(m, i)
            if b.value: out.append((b.value, read(s, d - 1) if s and d > 1 else []))
        return out
    m = U.GetMenu(root(h)); return read(m, deep) if m and U.IsWindow(h) and not U.GetWindowLongW(h, -16) & 0x40000000 else []

sig(U.GetMenuItemRect, W.BOOL, H, H, C.c_uint, H)
def menu_spots(h):  # where the words of such a menu bar are on the screen: [(word, (x, y))]. Only those with something below them: one without does something when it is pressed
    m = U.GetMenu(root(h)); out = []
    for i in range(max(0, min(U.GetMenuItemCount(m), 40)) if m else 0):
        b, r = C.create_unicode_buffer(200), W.RECT(); U.GetMenuStringW(m, i, b, 200, 0x400)
        if U.GetSubMenu(m, i) and U.GetMenuItemRect(root(h), m, i, C.byref(r)) and r.right > r.left: out.append((b.value, ((r.left + r.right) // 2, (r.top + r.bottom) // 2)))
    return out

def volume(to=None, mute=None):  # how loud the computer is, from 0 to 100, and whether it is silent. TO and MUTE change that first
    import uuid
    O = C.WinDLL('ole32'); g = lambda s: C.addressof(b) if (b := C.create_string_buffer(uuid.UUID(s).bytes_le, 16)) and keep.append(b) is None else 0; keep = []; at = lambda o, i, *a: C.WINFUNCTYPE(C.c_long, H, *[t for t, _ in a])(C.cast(C.cast(o, C.POINTER(H))[0], C.POINTER(H))[i])(o, *[v for _, v in a]); e, d, v = H(), H(), H(); x, m = C.c_float(), C.c_int()
    O.CoCreateInstance.argtypes = [H, H, W.DWORD, H, H]
    try:
        if O.CoCreateInstance(g('BCDE0395-E52F-467C-8E3D-C4579291692E'), None, 23, g('A95664D2-9614-4F35-A746-DE8DB63617E6'), C.byref(e)) or at(e, 4, (C.c_int, 0), (C.c_int, 1), (H, C.addressof(d))) or at(d, 3, (H, g('5CDF2C82-841E-4546-9722-0CF74078229A')), (W.DWORD, 23), (H, None), (H, C.addressof(v))): raise Fail('this computer has no loudspeaker')
        if to is not None: at(v, 7, (C.c_float, max(0, min(100, to)) / 100), (H, None))
        if mute is not None: at(v, 14, (C.c_int, bool(mute)), (H, None))
        at(v, 9, (H, C.addressof(x))); at(v, 15, (H, C.addressof(m))); return round(x.value * 100), bool(m.value)
    finally: [at(o, 2) for o in (v, d, e) if o]
COPIED = [0, 0.0]  # what number the clipboard had before something was copied last, and when that was
def on_board():  # what is on the clipboard: ('text', it), ('files', [paths]), ('picture', its bytes as a .bmp) or ('nothing', '')
    import struct
    while time.monotonic() - COPIED[1] < 1.2 and U.GetClipboardSequenceNumber() == COPIED[0]: time.sleep(.02)  # it was asked for a moment ago and has not come yet
    if time.monotonic() - COPIED[1] < 1.2: time.sleep(.03)
    def f():
        if U.IsClipboardFormatAvailable(U.RegisterClipboardFormatW('ExcludeClipboardContentFromMonitorProcessing')) or U.IsClipboardFormatAvailable(U.RegisterClipboardFormatW('Clipboard Viewer Ignore')): return 'secret', ''  # a password manager says so
        for k, what in ((15, 'files'), (13, 'text'), (8, 'picture')):
            if not U.IsClipboardFormatAvailable(k) or not (g := U.GetClipboardData(k)) or not (z := K.GlobalSize(g)) or not (p := K.GlobalLock(g)): continue
            b = C.string_at(p, z); K.GlobalUnlock(g)
            if what == 'text': return what, b.decode('utf-16-le', 'replace').split('\0')[0].replace('\r\n', '\n')
            if what == 'files': n, wide = struct.unpack_from('<I', b)[0], struct.unpack_from('<I', b, 16)[0]; return what, [x for x in b[n:].decode('utf-16-le' if wide else 'mbcs', 'replace').split('\0\0')[0].split('\0') if x]
            size, _, _, _, bits, comp, _, _, _, used = struct.unpack_from('<IiiHHIIiiI', b); start = 14 + size + (12 if comp == 3 and size == 40 else 0) + 4 * (used or (1 << bits if bits < 9 else 0)); return what, b'BM' + struct.pack('<IHHI', 14 + len(b), 0, 0, start) + b
        return 'nothing', ''
    return board(f)
def lay_down(what):  # text, a list of files, or a picture as .bmp, onto the clipboard, to be pasted somewhere
    import struct
    if isinstance(what, str): return put([(13, what.replace('\r\n', '\n').replace('\n', '\r\n').encode('utf-16-le') + b'\0\0')], False)
    if isinstance(what, bytes): return put([(8, what[14:])], False)
    return put([(15, struct.pack('<IiiII', 20, 0, 0, 0, 1) + '\0'.join(what).encode('utf-16-le') + b'\0\0\0\0'), (U.RegisterClipboardFormatW('Preferred DropEffect'), struct.pack('<I', 5))], False)

# ---- starting programs
def shell(f):  # what the desktop of Windows itself does needs COM, in the way of one thread for itself. Only for as long as it takes: a program of an agent that gives Office orders in this thread afterwards needs it the other way
    def g(*a, **k):
        O = C.WinDLL('ole32'); ok = O.CoInitializeEx(None, 2) in (0, 1)
        try: return f(*a, **k)
        finally: ok and O.CoUninitialize()
    return g
@shell
def apps():  # everything the Start menu can start: [(name, id)]
    S = C.WinDLL('shell32'); O = C.WinDLL('ole32'); L = C.WinDLL('shlwapi')
    sig(S.SHParseDisplayName, C.c_long, W.LPCWSTR, H, C.POINTER(H), W.DWORD, H); sig(S.SHBindToObject, C.c_long, H, H, H, H, C.POINTER(H)); sig(O.CoTaskMemFree, None, H); sig(L.StrRetToStrW, C.c_long, H, H, C.POINTER(H))
    call = lambda o, i, *a: C.WINFUNCTYPE(C.c_long, H, *[t for t, _ in a])(C.cast(C.cast(o, C.POINTER(H))[0], C.POINTER(H))[i])(o, *[v for _, v in a])
    folder = (C.c_ubyte * 16)(0xE6, 0x14, 0x02, 0, 0, 0, 0, 0, 0xC0, 0, 0, 0, 0, 0, 0, 0x46); place, box, row = H(), H(), H(); out = []
    if S.SHParseDisplayName('shell:AppsFolder', None, C.byref(place), 0, None) or S.SHBindToObject(None, place, None, folder, C.byref(box)): return out
    def said(item, how):
        r = C.create_string_buffer(280); s = H()
        if call(box, 11, (H, item), (W.DWORD, how), (H, C.addressof(r))) or L.StrRetToStrW(r, item, C.byref(s)): return ''
        try: return C.wstring_at(s.value)
        finally: O.CoTaskMemFree(s)
    if call(box, 4, (H, None), (W.DWORD, 0x60), (H, C.addressof(row))) == 0 and row:
        item = H()
        while call(row, 3, (C.c_ulong, 1), (H, C.addressof(item)), (H, None)) == 0 and item: out.append((said(item, 0), said(item, 0x8001))); O.CoTaskMemFree(item); item = H()
        call(row, 2)
    call(box, 2); O.CoTaskMemFree(place); return out
@shell
def aimed(i):  # the file behind an entry of the Start menu, and the words it is started with. Nothing for apps that came as a package
    S = C.WinDLL('shell32'); O = C.WinDLL('ole32'); sig(S.SHCreateItemFromParsingName, C.c_long, W.LPCWSTR, H, H, C.POINTER(H)); sig(O.CoTaskMemFree, None, H); sig(O.CLSIDFromString, C.c_long, W.LPCWSTR, H); it = H()
    guid = lambda s: (O.CLSIDFromString(s, g := (C.c_ubyte * 16)()), g)[1]; call = lambda k, *a: C.WINFUNCTYPE(C.c_long, H, *[t for t, _ in a])(C.cast(C.cast(it, C.POINTER(H))[0], C.POINTER(H))[k])(it, *[v for _, v in a])
    if S.SHCreateItemFromParsingName('shell:AppsFolder\\' + i, None, guid('{7E9FB0D3-919F-4307-AB2E-9B1860310C93}'), C.byref(it)) or not it: return '', ''
    def said(key, n):
        k = (C.c_ubyte * 20)(*guid(key), n, 0, 0, 0); s = H()
        if call(17, (H, C.addressof(k)), (H, C.addressof(s))) or not s: return ''
        try: return C.wstring_at(s.value)
        finally: O.CoTaskMemFree(s)
    try: return said('{B9B4B3FC-2B51-4A42-B5D8-324146AFCF25}', 2), said('{436F2667-14E2-4FEB-B30A-146C53B5B674}', 100)  # System.Link.TargetParsingPath and .Arguments
    finally: C.WINFUNCTYPE(C.c_ulong, H)(C.cast(C.cast(it, C.POINTER(H))[0], C.POINTER(H))[2])(it)
def kin(p, first, since):  # was this process started by pc, or by something pc has started (FIRST), since then? Many programs begin with a small one that only starts the real one under another name
    if born(p) < since - .5: return False
    up = {a: b for a, b, _ in processes()}; q = p
    for _ in range(8):
        b = up.get(q)
        if not b or born(b) > born(q): return False  # the number of one that has gone was given to another
        if b in (K.GetCurrentProcessId(), first): return True
        q = b
    return False
def opener(f):  # which program opens a file like this one here: its file, or the id of an app that came as a package. '' when Windows does not tell
    import os; S = C.WinDLL('shlwapi'); b = C.create_unicode_buffer(800); told = lambda k: not S.AssocQueryStringW(0, k, os.path.splitext(f)[1] or '.', None, b, C.byref(W.DWORD(800))) and b.value or ''; p = told(2); i = told(21)
    return i if '!' in i and ('\\windowsapps\\' in p.lower() or not p) else p
class Exec(C.Structure): _fields_ = [('size', W.DWORD), ('mask', W.ULONG), ('hwnd', H), ('verb', W.LPCWSTR), ('file', W.LPCWSTR), ('params', W.LPCWSTR), ('dir', W.LPCWSTR), ('show', C.c_int), ('inst', H), ('ids', H), ('cls', W.LPCWSTR), ('key', H), ('hot', W.DWORD), ('icon', H), ('proc', H)]
WHY = {2: 'there is no such program or file', 3: 'there is no such folder', 5: 'Windows did not allow it', 740: 'it only runs as administrator', 1155: 'no program is set for this kind of file', 1223: 'it asked for administrator rights and nobody said yes'}
@shell
def start(what, args=None, verb=None, calm=False):  # CALM: without a black window beside its own, for a program that writes into one as well. a program, file, folder, Start menu entry (shell:AppsFolder\\ID) or address. The number of its process when Windows tells it
    S = C.WinDLL('shell32', use_last_error=True); e = Exec(C.sizeof(Exec), 0x8540 if calm else 0x540, None, verb, what, args, None, 1); send(In(0, Either(m=MouseIn())))  # the empty event lets the new window come to the front
    if not S.ShellExecuteExW(C.byref(e)): n = C.get_last_error(); raise Fail(WHY.get(n, f'Windows could not start it (error {n})'), 'APP_NOT_FOUND' if n in (2, 3) else 'ACTION_FAILED')
    try: return K.GetProcessId(e.proc) if e.proc else 0
    finally: e.proc and K.CloseHandle(e.proc)
@shell
def able(ending):  # which programs open files with that ending, by the names that Windows shows
    O, S = C.WinDLL('ole32'), C.WinDLL('shell32'); sig(O.CoTaskMemFree, None, H); sig(S.SHAssocEnumHandlers, C.c_long, W.LPCWSTR, C.c_int, C.POINTER(H)); e = H(); out = []
    call = lambda o, n, *a: C.WINFUNCTYPE(C.c_long, H, *[t for t, _ in a])(C.cast(C.cast(o, C.POINTER(H))[0], C.POINTER(H))[n])(o, *[v for _, v in a])
    if S.SHAssocEnumHandlers(ending, 0, C.byref(e)) or not e: return out
    while not call(e, 3, (W.ULONG, 1), (C.POINTER(H), C.byref(h := H())), (C.POINTER(W.ULONG), C.byref(n := W.ULONG()))) and n.value and h:
        s = H()
        if not call(h, 4, (C.POINTER(H), C.byref(s))) and s: out.append(C.wstring_at(s.value)); O.CoTaskMemFree(s)
        call(h, 2)
    call(e, 2); return out
@shell
def hand(i, args):  # an app that came as a package (I: its id), with a file or with words. As an entry of the Start menu it would drop them without a sound. The number of its process
    import os, subprocess; O, S = C.WinDLL('ole32'), C.WinDLL('shell32'); sig(O.CLSIDFromString, C.c_long, W.LPCWSTR, H); sig(O.CoCreateInstance, C.c_long, H, H, W.DWORD, H, C.POINTER(H)); sig(S.SHCreateItemFromParsingName, C.c_long, W.LPCWSTR, H, H, C.POINTER(H)); sig(S.SHCreateShellItemArrayFromShellItem, C.c_long, H, H, C.POINTER(H))
    guid = lambda s: (O.CLSIDFromString(s, g := (C.c_ubyte * 16)()), g)[1]; call = lambda o, n, *a: C.WINFUNCTYPE(C.c_long, H, *[t for t, _ in a])(C.cast(C.cast(o, C.POINTER(H))[0], C.POINTER(H))[n])(o, *[v for _, v in a]); m, item, many, p = H(), H(), H(), W.DWORD(); hr = -1
    if O.CoCreateInstance(guid('{45BA127D-10A8-46EA-8AB7-56EA9078943C}'), None, 4, guid('{2E941141-7F97-4756-BA1D-9DECDE894A3D}'), C.byref(m)) or not m: raise Fail('Windows could not start it', 'ACTION_FAILED')
    send(In(0, Either(m=MouseIn())))  # as in start()
    try:
        if len(args) == 1 and os.path.exists(args[0]) and not S.SHCreateItemFromParsingName(os.path.abspath(args[0]), None, guid('{43826D1E-E718-42EE-BC55-A1E261C37BFE}'), C.byref(item)) and not S.SHCreateShellItemArrayFromShellItem(item, guid('{B63EA76D-1F85-456F-A19C-48159EFA858B}'), C.byref(many)): hr = call(m, 4, (W.LPCWSTR, i), (H, many), (W.LPCWSTR, None), (C.POINTER(W.DWORD), C.byref(p)))
        if hr: hr = call(m, 3, (W.LPCWSTR, i), (W.LPCWSTR, subprocess.list2cmdline(args)), (C.c_int, 0), (C.POINTER(W.DWORD), C.byref(p)))  # it takes no such files that way: as words, if it reads any
    finally: [call(o, 2) for o in (many, item, m) if o]
    if hr: raise Fail(f'Windows could not start it (error {hr & 0xffffffff:x})', 'ACTION_FAILED')
    return p.value
def who(p):  # (file name of the program, its app id when it came as a package) of a process
    q = K.OpenProcess(0x1000, False, p)
    if not q: return '', ''
    try:
        b, n = C.create_unicode_buffer(600), W.DWORD(600); K.QueryFullProcessImageNameW(q, 0, b, C.byref(n)); i, m = C.create_unicode_buffer(200), W.DWORD(200)
        return b.value.rsplit('\\', 1)[-1].lower().removesuffix('.exe'), i.value if K.GetApplicationUserModelId(q, C.byref(m), i) == 0 else ''
    finally: K.CloseHandle(q)
def born(p):  # when a process started, in seconds
    q = K.OpenProcess(0x1000, False, p); t = [C.c_ulonglong() for _ in range(4)]
    try: return t[0].value / 1e7 - 11644473600 if q and K.GetProcessTimes(q, *map(C.byref, t)) else 0
    finally: q and K.CloseHandle(q)
def line_of(p):  # with what a process was started: its command line, to start it the same way again
    q = K.OpenProcess(0x1000, False, p); n = W.DWORD(0); N = C.WinDLL('ntdll').NtQueryInformationProcess; sig(N, C.c_long, H, C.c_int, H, W.DWORD, H)
    if not q: return ''
    try:
        N(q, 60, None, 0, C.byref(n)); b = C.create_string_buffer(max(n.value, 32))
        if N(q, 60, b, len(b), C.byref(n)): return ''
        z = C.cast(b, C.POINTER(W.WORD))[0]; return C.wstring_at(C.cast(b, C.POINTER(H))[1], z // 2) if z else ''
    finally: K.CloseHandle(q)
def full(p):
    q = K.OpenProcess(0x1000, False, p); b, n = C.create_unicode_buffer(1000), W.DWORD(1000)
    if not q: return ''
    try: K.QueryFullProcessImageNameW(q, 0, b, C.byref(n)); return b.value
    finally: K.CloseHandle(q)
def parts(line):  # a command line as its words
    S = C.WinDLL('shell32'); sig(S.CommandLineToArgvW, C.POINTER(W.LPWSTR), W.LPCWSTR, C.POINTER(C.c_int)); sig(K.LocalFree, H, H); n = C.c_int(); a = S.CommandLineToArgvW(line, C.byref(n)) if line else None
    try: return [a[i] for i in range(n.value)] if a else []
    finally: a and K.LocalFree(a)
class Row(C.Structure): _fields_ = [('size', W.DWORD), ('use', W.DWORD), ('pid', W.DWORD), ('heap', C.c_size_t), ('module', W.DWORD), ('threads', W.DWORD), ('parent', W.DWORD), ('pri', C.c_long), ('flags', W.DWORD), ('exe', C.c_wchar * 260)]
def processes():  # (number, that of the one that started it, name) of all that run
    sig(K.CreateToolhelp32Snapshot, H, W.DWORD, W.DWORD); sig(K.Process32FirstW, W.BOOL, H, C.POINTER(Row)); sig(K.Process32NextW, W.BOOL, H, C.POINTER(Row)); q = K.CreateToolhelp32Snapshot(2, 0); r = Row(size=C.sizeof(Row)); rows = []; go = K.Process32FirstW(q, C.byref(r))
    while go: rows.append((r.pid, r.parent, r.exe.lower())); go = K.Process32NextW(q, C.byref(r))
    K.CloseHandle(q); return rows
def children(p):  # a process and its helpers: what it has started of its own kind. Word, a terminal or the agent itself may have been started by Explorer or by an editor: those are none
    rows = processes(); out = [p]; kind = next((n for a, _, n in rows if a == p), '')
    for x in out if kind != 'explorer.exe' else []: out += [a for a, b, n in rows if b == x and n == kind and a not in out and born(a) >= born(x)]
    return out
def end(p, secs=4):  # ends a process and what it has started, and waits until it is gone
    sig(K.TerminateProcess, W.BOOL, H, C.c_uint); sig(K.WaitForSingleObject, W.DWORD, H, W.DWORD); held = [K.OpenProcess(0x100001, False, x) for x in children(p)]
    if not held[0]: raise Fail('Windows does not allow to end that program', 'PERM_DENIED')
    try:
        for q in held: q and K.TerminateProcess(q, 1)
        till = time.monotonic() + secs; return all(K.WaitForSingleObject(q, max(0, int(1000 * (till - time.monotonic())))) == 0 for q in held if q)
    finally: [K.CloseHandle(q) for q in held if q]
def alive(p): q = K.OpenProcess(0x100000, False, p); sig(K.WaitForSingleObject, W.DWORD, H, W.DWORD); r = bool(q) and K.WaitForSingleObject(q, 0) == 0x102; q and K.CloseHandle(q); return r
def fallen(p): import re; return any(n == 'werfault.exe' and re.search(rf'(?i)-p {p}\b', line_of(a)) for a, _, n in processes())  # it has crashed, and Windows is just writing down how: its window still stands there, but it answers nobody any more
def last_crash(name, secs=600):  # what Windows has noted about the last crash of that program: (when, in which file, which mistake); None when there was none
    import datetime, os, re, subprocess
    q = f"*[System[Provider[@Name='Application Error'] and TimeCreated[timediff(@SystemTime) <= {int(secs * 1000)}]]]"
    try: x = subprocess.run([os.path.join(os.environ.get('SYSTEMROOT', r'C:\Windows'), 'System32', 'wevtutil.exe'), 'qe', 'Application', f'/q:{q}', '/c:12', '/rd:true', '/f:xml'], capture_output=True, timeout=5, creationflags=0x8000000).stdout.decode('utf-8', 'replace')
    except (OSError, subprocess.SubprocessError): return None
    for e in re.findall(r'<Event .*?</Event>', x, re.S):
        d = re.findall(r'<Data[^>]*>([^<]*)</Data>', e); t = re.search(r"SystemTime='([^']+)'", e)
        if len(d) > 6 and d[0].lower().removesuffix('.exe') == name.lower().removesuffix('.exe') and t: return datetime.datetime.fromisoformat(t[1][:19] + '+00:00').timestamp(), d[3], d[6]
class Held:  # a process that is being used. With this in hand it can still be told how it ended when it is gone
    def __init__(s, p): s.pid = p; s.h = K.OpenProcess(0x101000, False, p); sig(K.GetExitCodeProcess, W.BOOL, H, C.POINTER(W.DWORD)); sig(K.WaitForSingleObject, W.DWORD, H, W.DWORD)
    def __del__(s): s.h and K.CloseHandle(s.h)
    def crashed(s): c = W.DWORD(); return bool(s.h and K.WaitForSingleObject(s.h, 0) == 0 and K.GetExitCodeProcess(s.h, C.byref(c)) and c.value >= 0xC0000000)  # the numbers of Windows for a fall. Everything else was closed by somebody
def io(p):  # bytes a process has read and written so far, and what went over the network, which Windows counts with the rest: one that computes for ever does neither, one that saves or exports does
    q = K.OpenProcess(0x1000, False, p); b = (C.c_ulonglong * 6)(); sig(K.GetProcessIoCounters, W.BOOL, H, H)
    try: return sum(b[3:6]) if q and K.GetProcessIoCounters(q, b) else 0
    finally: q and K.CloseHandle(q)
def behind(h):  # Windows puts a pale copy in the place of a window that does not answer: the real one behind it
    if cls(h) != 'Ghost': return h
    try: sig(U.HungWindowFromGhostWindow, H, H); return U.HungWindowFromGhostWindow(h) or h
    except AttributeError: return h
