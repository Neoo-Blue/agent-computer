"""Only a trial: writes down each change of the window that has the cursor, looked at a thousand times a second"""
import ctypes, os, sys, time
sys.path.insert(0, os.getcwd()); import pc_hands as H
ctypes.WinDLL('winmm').timeBeginPeriod(1); last = None; end = time.time() + float(sys.argv[1]); out = open(os.path.expanduser('~/watch.log'), 'w', encoding='utf-8', buffering=1)
while time.time() < end:
    g = H.focus(); f = H.root(H.U.GetForegroundWindow()); k = (H.title(f) if f else None, H.cls(g.focus) if g.focus else None, g.focus, g.flags)
    if k != last: out.write(f'{time.time():.4f} {k}\n'); last = k
    time.sleep(.001)
