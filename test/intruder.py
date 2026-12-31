# A window that comes up at any moment, as on every computer where somebody lives: a message, an update, a call. It takes the front and the keys, stays for a while and goes again, and it writes down every key and every click
# that it was given: none of that was meant for it. test/basics.py starts it when PC_DISTURB is set to a number, which says when and where the windows come up.
#   python test/intruder.py LOG SECONDS SEED     It ends sooner as soon as there is a file LOG.stop. Windows only
import ctypes as C, ctypes.wintypes as W, os, random, sys, time
U, K = C.WinDLL('user32'), C.WinDLL('kernel32'); LONG_ = C.c_ssize_t; PROC = C.WINFUNCTYPE(LONG_, W.HWND, W.UINT, W.WPARAM, W.LPARAM)
class CLASS(C.Structure): _fields_ = [('size', W.UINT), ('style', W.UINT), ('proc', PROC), ('a', C.c_int), ('b', C.c_int), ('inst', W.HINSTANCE), ('icon', W.HANDLE), ('cursor', W.HANDLE), ('brush', W.HANDLE), ('menu', W.LPCWSTR), ('name', W.LPCWSTR), ('small', W.HANDLE)]
def sig(f, r, *a): f.restype, f.argtypes = r, a
sig(U.DefWindowProcW, LONG_, W.HWND, W.UINT, W.WPARAM, W.LPARAM); sig(K.GetModuleHandleW, W.HMODULE, W.LPCWSTR); sig(U.LoadCursorW, W.HANDLE, W.HINSTANCE, C.c_void_p); sig(U.SystemParametersInfoW, W.BOOL, W.UINT, W.UINT, C.c_void_p, W.UINT); sig(U.GetForegroundWindow, W.HWND)
sig(U.CreateWindowExW, W.HWND, W.DWORD, W.LPCWSTR, W.LPCWSTR, W.DWORD, C.c_int, C.c_int, C.c_int, C.c_int, W.HWND, W.HMENU, W.HINSTANCE, C.c_void_p); sig(U.GetWindowThreadProcessId, W.DWORD, W.HWND, C.c_void_p); sig(U.SetForegroundWindow, W.BOOL, W.HWND); sig(U.BringWindowToTop, W.BOOL, W.HWND)
FILE, secs, R = sys.argv[1], float(sys.argv[2]), random.Random(int(sys.argv[3])); LOG = open(FILE, 'a', encoding='utf-8', buffering=1); say = lambda *a: LOG.write(f'{time.time():.3f} ' + ' '.join(map(str, a)) + '\n')
GOT = {0x102: 'sign', 0x100: 'key', 0x104: 'alt key', 0x201: 'left', 0x204: 'right', 0x207: 'middle', 0x20A: 'wheel', 0x20E: 'wheel across'}
def proc(h, m, w, l):
    if m in GOT: say('GOT', GOT[m], repr(chr(w & 0xFFFF)) if m == 0x102 else w, l & 0xFFFF, l >> 16 & 0xFFFF)
    if m == 0x10: say('told to close')
    return U.DefWindowProcW(h, m, w, l)
keep = PROC(proc); inst = K.GetModuleHandleW(None); c = CLASS(C.sizeof(CLASS), 0, keep, 0, 0, inst, None, U.LoadCursorW(None, 32512), 6, None, 'Intruder', None); U.RegisterClassExW(C.byref(c))
was = W.DWORD(); U.SystemParametersInfoW(0x2000, 0, C.byref(was), 0); U.SystemParametersInfoW(0x2001, 0, None, 0)  # as long as it runs Windows lets every program in front, not only one that somebody has just clicked in
over = lambda: time.time() > end or os.path.exists(FILE + '.stop')
def turn(until):  # its messages
    m = W.MSG()
    while time.time() < until and not over():
        while U.PeekMessageW(C.byref(m), None, 0, 0, 1): U.TranslateMessage(C.byref(m)); U.DispatchMessageW(C.byref(m))
        time.sleep(.002)
def to_front(h):  # as one that Windows itself lets through
    U.SetForegroundWindow(h)
    if U.GetForegroundWindow() == h: return 'in front'
    f = U.GetForegroundWindow(); a, me = f and U.GetWindowThreadProcessId(f, None), K.GetCurrentThreadId()
    if a and a != me and U.AttachThreadInput(me, a, True): U.BringWindowToTop(h); U.SetForegroundWindow(h); U.AttachThreadInput(me, a, False)
    time.sleep(.01); return 'in front' if U.GetForegroundWindow() == h else 'behind'
end = time.time() + secs; wide, high = U.GetSystemMetrics(0), U.GetSystemMetrics(1); n = 0
try:
    while not over():
        turn(time.time() + R.uniform(1.2, 4.5)); n += 1; w, t = R.choice([(420, 200), (640, 380), (wide - 80, high - 160)]); x, y, stays = R.randint(0, max(0, wide - w)), R.randint(0, max(0, high - t - 60)), R.choice([.3, .8, 1.5, 3, 6])
        if over(): break
        h = U.CreateWindowExW(0, 'Intruder', f'An update {n}', 0x10CF0000, x, y, w, t, None, None, inst, None); how = to_front(h); U.SetFocus(h); say('up', n, (x, y, w, t), how, f'for {stays} s'); turn(time.time() + stays); say('down', n); U.DestroyWindow(h)
finally: U.SystemParametersInfoW(0x2001, 0, C.c_void_p(was.value), 0)
