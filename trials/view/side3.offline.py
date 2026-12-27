# ways of leaving out what stands still in a turn to the side, on recorded pictures: side3.offline.py NEW_pc_live OLD_pc_live cube_pairs.npz doom_pairs.npz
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

def rule(low, high):
    def f(a, b, fs):
        q = new.turned(a, b, fs)
        if abs(q[0]) >= 2.5 * max(1, round(a.shape[1] / 160)) / 2 or q[1] > high: return q
        r = new.turned(a, b, fs, True); return r if r[1] > low else q
    return f
test('before', old.turned); test('always', new.turned, True)
for low, high in ((.3, .95), (.4, .95), (.5, .95), (.4, .9), (.4, 1.1)): test(f'only where it says 0: {low} {high}', rule(low, high))
z = [(round(q[1], 2), round(q[0], 1)) for g, _, a, b, _ in still for q in [one(new.turned, a, b)]]; print('how well it fits where nothing has turned: lowest', sorted(z)[:8]); z = [(round(q[1], 2)) for g, _, a, b, r in its if g == 'cube' for q in [one(new.turned, a, b)] if abs(q[0]) < 2.5]; print('cube, says 0 although it has turned:', len(z), 'fits', sorted(z)[::8])
