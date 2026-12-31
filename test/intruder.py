"""A window that comes up at any moment, as on a real computer: an update, a message, a call. It takes the front and the keys, stays for a while, and goes again. What it is given is written down: nothing of it was meant for it.   python intruder.py LOG SECONDS SEED [KIND]     Only for a computer that is thrown away: any program may take the front there afterwards"""
import ctypes as C, ctypes.wintypes as W, random, sys, time
U, K = C.WinDLL('user32', use_last_error=True), C.WinDLL('kernel32'); LONG_ = C.c_ssize_t
PROC = C.WINFUNCTYPE(LONG_, W.HWND, W.UINT, W.WPARAM, W.LPARAM)
class CLASS(C.Structure): _fields_ = [('size', W.UINT), ('style', W.UINT), ('proc', PROC), ('a', C.c_int), ('b', C.c_int), ('inst', W.HINSTANCE), ('icon', W.HANDLE), ('cursor', W.HANDLE), ('brush', W.HANDLE), ('menu', W.LPCWSTR), ('name', W.LPCWSTR), ('small', W.HANDLE)]
U.DefWindowProcW.argtypes = W.HWND, W.UINT, W.WPARAM, W.LPARAM; U.DefWindowProcW.restype = LONG_; K.GetModuleHandleW.restype = W.HMODULE; K.GetModuleHandleW.argtypes = [W.LPCWSTR]
U.CreateWindowExW.argtypes = W.DWORD, W.LPCWSTR, W.LPCWSTR, W.DWORD, C.c_int, C.c_int, C.c_int, C.c_int, W.HWND, W.HMENU, W.HINSTANCE, C.c_void_p; U.CreateWindowExW.restype = W.HWND; U.LoadCursorW.argtypes = W.HINSTANCE, C.c_void_p; U.LoadCursorW.restype = W.HANDLE
U.SystemParametersInfoW.argtypes = W.UINT, W.UINT, C.c_void_p, W.UINT; U.GetForegroundWindow.restype = W.HWND
LOG = open(sys.argv[1], 'a', encoding='utf-8', buffering=1); secs, seed = float(sys.argv[2]), int(sys.argv[3]); R = random.Random(seed); say = lambda *a: LOG.write(f'{time.time():.3f} ' + ' '.join(map(str, a)) + '\n')
GOT = {0x102: 'sign', 0x100: 'key', 0x104: 'alt key', 0x201: 'left', 0x204: 'right', 0x207: 'middle', 0x20A: 'wheel', 0x20E: 'wheel across'}
def proc(h, m, w, l):
    if m in GOT: say('GOT', GOT[m], w if m not in (0x102,) else repr(chr(w & 0xFFFF)), l & 0xFFFF, l >> 16 & 0xFFFF)
    if m == 0x10: say('told to close')
    return U.DefWindowProcW(h, m, w, l)
keep = PROC(proc); inst = K.GetModuleHandleW(None); c = CLASS(C.sizeof(CLASS), 0, keep, 0, 0, inst, None, U.LoadCursorW(None, 32512), 6, None, 'Intruder', None); U.RegisterClassExW(C.byref(c)); U.SystemParametersInfoW(0x2001, 0, None, 0)  # nothing holds the front from now on
def turn(until):  # its messages
    m = W.MSG()
    while time.time() < until:
        while U.PeekMessageW(C.byref(m), None, 0, 0, 1): U.TranslateMessage(C.byref(m)); U.DispatchMessageW(C.byref(m))
        time.sleep(.002)
U.GetWindowThreadProcessId.argtypes = W.HWND, C.c_void_p; U.SetForegroundWindow.argtypes = U.BringWindowToTop.argtypes = [W.HWND]
def to_front(h):  # as a window that Windows itself lets through: an answer to a call, a program that was started a moment ago
    if U.GetForegroundWindow() == h: return 'in front'
    U.SetForegroundWindow(h)
    if U.GetForegroundWindow() == h: return 'in front'
    f = U.GetForegroundWindow(); a, me = f and U.GetWindowThreadProcessId(f, None), K.GetCurrentThreadId()
    if a and a != me and U.AttachThreadInput(me, a, True): U.BringWindowToTop(h); U.SetForegroundWindow(h); U.AttachThreadInput(me, a, False)
    time.sleep(.01); return 'in front (joined)' if U.GetForegroundWindow() == h else 'behind'
end = time.time() + secs; W_, H_ = U.GetSystemMetrics(0), U.GetSystemMetrics(1); n = 0; say('begins', W_, H_)
if len(sys.argv) > 4 and sys.argv[4] == 'call':  # only when it is called for, and at once
    K.CreateEventW.argtypes = C.c_void_p, W.BOOL, W.BOOL, W.LPCWSTR; K.CreateEventW.restype = W.HANDLE; K.WaitForSingleObject.argtypes = W.HANDLE, W.DWORD; ev = K.CreateEventW(None, False, False, 'pcintruder')
    while time.time() < end:
        if K.WaitForSingleObject(ev, 2) == 0:
            n += 1; h = U.CreateWindowExW(0, 'Intruder', f'An update {n}', 0x10CF0000, W_ - 460, H_ - 330, 420, 200, None, None, inst, None); how = to_front(h); U.SetFocus(h); say('up', n, how); turn(time.time() + R.choice([.2, .5, 1])); say('down', n, 'still in front' if U.GetForegroundWindow() == h else 'not in front any more'); U.DestroyWindow(h)
        turn(time.time())
    sys.exit()
while time.time() < end:
    turn(time.time() + R.uniform(1.2, 4.5)); n += 1; w, t = R.choice([(420, 200), (640, 380), (W_ - 80, H_ - 160)]); x, y = R.randint(0, max(0, W_ - w)), R.randint(0, max(0, H_ - t - 60))
    was = U.GetForegroundWindow(); h = U.CreateWindowExW(0, 'Intruder', f'An update {n}', 0x10CF0000, x, y, w, t, None, None, inst, None); how = to_front(h); U.SetFocus(h); stays = R.choice([.3, .8, 1.5, 3, 6]); say('up', n, (x, y, w, t), how, f'for {stays} s')
    turn(time.time() + stays); say('down', n, 'still in front' if U.GetForegroundWindow() == h else 'not in front any more'); U.DestroyWindow(h)
say('ends after', n)
