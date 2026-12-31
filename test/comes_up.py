"""A window that comes to the front when it is told to: one line "DELAY STAY" on its input each time. It changes no setting."""
import ctypes as C, ctypes.wintypes as W, sys, threading, time, queue
U, K = C.WinDLL('user32'), C.WinDLL('kernel32'); L_ = C.c_ssize_t; PROC = C.WINFUNCTYPE(L_, W.HWND, W.UINT, W.WPARAM, W.LPARAM)
class CLASS(C.Structure): _fields_ = [('size', W.UINT), ('style', W.UINT), ('proc', PROC), ('a', C.c_int), ('b', C.c_int), ('inst', W.HINSTANCE), ('icon', W.HANDLE), ('cursor', W.HANDLE), ('brush', W.HANDLE), ('menu', W.LPCWSTR), ('name', W.LPCWSTR), ('small', W.HANDLE)]
def sig(f, r, *a): f.restype, f.argtypes = r, a
sig(U.DefWindowProcW, L_, W.HWND, W.UINT, W.WPARAM, W.LPARAM); sig(K.GetModuleHandleW, W.HMODULE, W.LPCWSTR); sig(U.LoadCursorW, W.HANDLE, W.HINSTANCE, C.c_void_p); sig(U.GetForegroundWindow, W.HWND)
sig(U.CreateWindowExW, W.HWND, W.DWORD, W.LPCWSTR, W.LPCWSTR, W.DWORD, C.c_int, C.c_int, C.c_int, C.c_int, W.HWND, W.HMENU, W.HINSTANCE, C.c_void_p); sig(U.GetWindowThreadProcessId, W.DWORD, W.HWND, C.c_void_p); sig(U.SetForegroundWindow, W.BOOL, W.HWND); sig(U.BringWindowToTop, W.BOOL, W.HWND)
keep = PROC(lambda h, m, w, l: U.DefWindowProcW(h, m, w, l)); inst = K.GetModuleHandleW(None); c = CLASS(C.sizeof(CLASS), 0, keep, 0, 0, inst, None, U.LoadCursorW(None, 32512), 6, None, 'ComesUp', None); U.RegisterClassExW(C.byref(c))
Q = queue.Queue(); threading.Thread(target=lambda: ([Q.put(l.split()) for l in sys.stdin], Q.put(None)), daemon=True).start()
def turn(until):
    m = W.MSG()
    while time.time() < until:
        while U.PeekMessageW(C.byref(m), None, 0, 0, 1): U.TranslateMessage(C.byref(m)); U.DispatchMessageW(C.byref(m))
        time.sleep(.002)
print('ready', flush=True)
while (q := Q.get()) is not None:
    delay, stay = map(float, q); time.sleep(delay); h = U.CreateWindowExW(0, 'ComesUp', 'An update', 0x10CF0000, 60, 40, 520, 300, None, None, inst, None); U.SetForegroundWindow(h)
    if U.GetForegroundWindow() != h:
        f = U.GetForegroundWindow(); a, me = f and U.GetWindowThreadProcessId(f, None), K.GetCurrentThreadId()
        if a and a != me and U.AttachThreadInput(me, a, True): U.BringWindowToTop(h); U.SetForegroundWindow(h); U.AttachThreadInput(me, a, False)
    U.SetFocus(h); time.sleep(.01); print(f'up {time.time():.3f}', 'in front' if U.GetForegroundWindow() == h else 'behind', flush=True); turn(time.time() + stay); U.DestroyWindow(h); turn(time.time() + .05); print('down', flush=True)
