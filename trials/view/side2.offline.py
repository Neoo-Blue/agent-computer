# turned() of one pc_live against that of another, on recorded pictures: side2.offline.py NEW_pc_live OLD_pc_live cube_pairs.npz doom_pairs.npz
import sys, math, time, types; import numpy as np
def load(f, name, *put):
    s = open(f, encoding='utf-8').read()
    for a, b in put: assert s.count(a) == 1, (s.count(a), a); s = s.replace(a, b)
    m = types.ModuleType(name); m.__file__ = f; sys.modules[name] = m; exec(compile(s, f, 'exec'), m.__dict__); return m
new, old = load(sys.argv[1], 'new_'), load(sys.argv[2], 'old_'); cube, doom = ({k: z[k] for k in z.files} for z in (np.load(sys.argv[3]), np.load(sys.argv[4])))
def units(n):
    q = 0
    while n > 0: p = min(n, 187); q += p if p < 10 else 10 + 2 * (p - 10); n -= p
    return q
its, still, ups = [], [], []; seen = {}
for i, (place, tilt, dx, dy) in enumerate(cube['rows']):
    a, b = cube['pics'][2 * i], cube['pics'][2 * i + 1]
    if dx: its.append(('cube', int(dx), a, b, math.tan(dx / 990 * math.pi / 2) * 200))
    if (int(place), int(tilt)) in seen: still.append(('cube', 0, seen[int(place), int(tilt)], a, 0.0))
    seen[int(place), int(tilt)] = a
for i, (p, m, up) in enumerate(doom['rows']):
    a, b, c = doom['pics'][3 * i:3 * i + 3]
    if up: ups.append((int(up), a, b, c)); still.append(('doom', 0, a, a, 0.0)); continue
    r = math.tan(units(int(m)) / 8192 * 2 * math.pi) * 180; its += [('doom', int(m), a, b, r), ('doom', int(m), b, c, -r)]; still.append(('doom', 1, a, c, 0.0))
one = lambda f, a, b, *more: f(a, b, [x * 400 / a.shape[1] for x in new.View.FS], *more)
worst = max(max(abs(p - q) for p, q in zip(one(new.turned, a, b)[:3], one(old.turned, a, b)[:3])) for _, _, a, b, _ in its[::9]); print('without LOOSE the same as before, at most off by', worst)
def test(name, f, *more):
    out = {}; t = time.perf_counter()
    for game, n, a, b, real in its: g, q, _, _ = one(f, a, b, *more); out.setdefault((game, n), []).append((abs(-g - real) > max(1.5, .15 * abs(real)), q))
    ms = (time.perf_counter() - t) / len(its) * 1000; w = lambda x: sum(b for (g, _), o in out.items() if g == x for b, _ in o); low = min(np.median([q for b, q in o if not b] or [0]) for o in out.values())
    z = [(g, *one(f, a, b, *more)[:2]) for g, _, a, b, _ in still]; bad = sum(abs(s) > 6 and q >= .3 for _, s, q in z)
    print(f'{name:34} {ms:5.1f} ms  cube {w("cube")}/80  doom {w("doom")}/112  weakest middle fit {low:.2f}  stood still, told as a turn: {bad}/{len(z)}  {[(g, round(s), round(q, 2)) for g, s, q in z if abs(s) > 6 and q >= .3][:4]}', flush=True)
test('before', old.turned); test('now', new.turned, True)
for left in ('.25', '.4'): test('left ' + left, load(sys.argv[1], 'v_', ('< .1 * (u * u).sum()', f'< {left} * (u * u).sum()')).turned, True)
for part in ('.3', '.5'): test('part ' + part, load(sys.argv[1], 'v_', ('on = free(u, v, .4) if', f'on = free(u, v, {part}) if')).turned, True)
print('Doom, where the mouse walks:', len(ups), 'times')
for k in (1.85,):
    told = []
    for n, a, b, c in ups: high, low = -new.moved(a, b, True)[1] * 1.0, -new.moved(b, c, True)[1] * 1.0; W = 800 / a.shape[1]; high *= W; low *= W; told.append((n, round(high), round(low), abs(high) > 6 and abs(high + low) <= max(4, abs(high) / 4) and 1 / 2 < abs(n / high / k) < 2, abs(high) > 6 and 1 / 3 < abs(n / high / k) < 3))
    print('  believed now', sum(t[3] for t in told), 'before', sum(t[4] for t in told), [t[:3] for t in told if t[3]][:6])
