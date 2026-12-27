# the real function on the recorded pictures, and the old results unchanged: updown4.offline.py TREE cube.npz OLD
import sys, math, time, importlib.util; sys.path.insert(0, sys.argv[1])
import numpy as np, pc_live as V
s = importlib.util.spec_from_file_location('old_live', sys.argv[3]); O = importlib.util.module_from_spec(s); s.loader.exec_module(O)
d = np.load(sys.argv[2]); rows, pics = d['rows'], d['pics']; same = 0; times = [[], [], []]
bad = dict.fromkeys((24, 60, 120, 187), 0); none = dict(bad); w = []
for i, (place, tilt, dx, dy) in enumerate(rows):
    a, b = pics[2 * i], pics[2 * i + 1]; t = time.perf_counter(); x = V.moved(a, b); times[0].append(time.perf_counter() - t); t = time.perf_counter(); y = O.moved(a, b); times[1].append(time.perf_counter() - t); same += x == y
    if dx: continue
    t = time.perf_counter(); got = -V.moved(a, b, True)[1]; times[2].append(time.perf_counter() - t); real = -math.tan(abs(dy) / 990 * math.pi / 2) * 200; off = abs(got - real) > max(2, .15 * abs(real))
    if off: (none if got == 0 else bad)[abs(dy)] += 1; got and w.append((int(place), int(tilt), int(dy), got, round(real)))
print(f'without LOOSE the same as before: {same} of {len(rows)}; times in ms: now {np.mean(times[0]) * 1000:.1f}, before {np.mean(times[1]) * 1000:.1f}, loose {np.mean(times[2]) * 1000:.1f}'); print('up and down, of 20 each: not told', none, 'told wrongly', bad, w)
