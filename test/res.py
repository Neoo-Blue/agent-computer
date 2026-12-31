"""How much an explorer process holds: handles, threads, memory, USER and GDI objects, windows. Only looks"""
import ctypes as C, sys, collections
from ctypes import wintypes as W
K, U, P = C.WinDLL('kernel32'), C.WinDLL('user32'), C.WinDLL('psapi'); K.OpenProcess.restype = C.c_void_p
class M(C.Structure): _fields_ = [('cb', W.DWORD), ('f', W.DWORD)] + [(x, C.c_size_t) for x in ('peakws', 'ws', 'qpp', 'qp', 'qpn', 'qn', 'pf', 'ppf', 'priv')]
def of(pid):
    h = K.OpenProcess(0x1000 | 0x400, False, pid); n = W.DWORD(); K.GetProcessHandleCount(C.c_void_p(h), C.byref(n)); m = M(); m.cb = C.sizeof(m); P.GetProcessMemoryInfo(C.c_void_p(h), C.byref(m), m.cb); g = [U.GetGuiResources(C.c_void_p(h), i) for i in (1, 0)]; K.CloseHandle(C.c_void_p(h)); return dict(handles=n.value, mb=m.priv // 2 ** 20, user=g[0], gdi=g[1])
def windows(pid):
    out = collections.Counter(); F = C.WINFUNCTYPE(C.c_int, C.c_void_p, C.c_void_p); b = C.create_unicode_buffer(200)
    def f(h, _): q = W.DWORD(); U.GetWindowThreadProcessId(C.c_void_p(h), C.byref(q)); q.value == pid and (U.GetClassNameW(C.c_void_p(h), b, 200), out.update([b.value])); return 1
    U.EnumWindows(F(f), 0); return out
if __name__ == '__main__':
    for p in map(int, sys.argv[1:]): print(p, of(p), dict(windows(p).most_common(12)))
