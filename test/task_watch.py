"""A stop watch that looks at the screen from the outside: when did something move for the first time, and how long did nothing move? It knows nothing of how a job is done, so it is the same
for every way of doing it. A key, the mouse, or a change on the screen is a movement. What never stands still (a film, a clock, a cursor that blinks) is none.

  w = Watch()          it begins
  w.stop()             dict(first, longest, at, still): seconds until the first movement, the longest time without one, when that began, and how much of the whole time nothing moved (pauses of half a second and more)"""
import ctypes, pathlib, sys, threading, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent)); import numpy as np
class Last(ctypes.Structure): _fields_ = [('size', ctypes.c_uint), ('at', ctypes.c_uint)]
class Watch:
    def __init__(s): s.t0 = time.perf_counter(); s.moves = []; s.on = True; s.t = threading.Thread(target=s.run, daemon=True); s.t.start()
    def run(s):
        import pc_live; U = ctypes.windll.user32; U.SetProcessDPIAware(); cam = pc_live.Camera(); w, h = (U.GetSystemMetrics(i) // 32 * 32 for i in (0, 1)); info = Last(8); p = (ctypes.c_long * 2)(); old = was = None; heat = 0
        while s.on:
            now = time.perf_counter(); U.GetLastInputInfo(ctypes.byref(info)); U.GetCursorPos(p); here = info.at, p[0], p[1]; moved = was is not None and here != was; was = here
            try:
                raw, _ = cam.take(0, 0, w, h, level=2); im = np.frombuffer(raw, np.uint8).reshape(h >> 2, w >> 2, 4)[:, :, :3]
                if old is not None: d = (np.maximum(im, old) - np.minimum(im, old)).max(2) > 24; c = d.reshape(h // 32, 8, w // 32, 8).sum((1, 3)) > 2; moved = moved or bool((c & ~(heat > 2.5)).any()); heat = heat * .9 + c
                else: heat = np.zeros((h // 32, w // 32))
                old = im
            except OSError: pass   # the screen belongs to somebody else for a moment
            if moved: s.moves.append(now)
            time.sleep(max(.005, .04 - (time.perf_counter() - now)))
    def stop(s):
        s.on = False; s.t.join(2); end = time.perf_counter(); m = [s.t0, *s.moves, end]; gaps = [(b - a, a - s.t0) for a, b in zip(m, m[1:])]; long, at = max(gaps)
        return dict(first=round(s.moves[0] - s.t0, 1) if s.moves else None, longest=round(long, 1), at=round(at, 1), still=round(sum(g for g, _ in gaps if g >= .5) / (end - s.t0), 2))
if __name__ == '__main__': w = Watch(); time.sleep(float(sys.argv[1]) if len(sys.argv) > 1 else 5); print(w.stop(), len(w.moves))
