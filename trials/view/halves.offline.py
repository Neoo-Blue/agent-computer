# up and down: does what lies above the middle go the same way as what lies below it? A mouse that walks brings one up and the other down. halves.offline.py PC_LIVE cube.npz doom.npz
import sys, types; import numpy as np
m = types.ModuleType('l'); m.__file__ = sys.argv[1]; sys.modules['l'] = m; exec(compile(open(sys.argv[1], encoding='utf-8').read(), sys.argv[1], 'exec'), m.__dict__)
cube, doom = ({k: z[k] for k in z.files} for z in (np.load(sys.argv[2]), np.load(sys.argv[3]))); its = []
for i, (p, t, dx, dy) in enumerate(cube['rows']):
    if dy: its.append(('cube', int(dy), cube['pics'][2 * i], cube['pics'][2 * i + 1]))
for i, (p, n, up) in enumerate(doom['rows']):
    if up: a, b, c = doom['pics'][3 * i:3 * i + 3]; its += [('doom', int(up), a, b), ('doom', int(up), b, c), ('doom', int(up), a, c)][:2]
out = {}
for g, n, a, b in its:
    h = a.shape[0]; k = h // 2; w = m.moved(a, b, True)[1]; u = m.moved(a[:k], b[:k], True)[1]; l = m.moved(a[k:], b[k:], True)[1]; out.setdefault((g, abs(n)), []).append((w, u, l))
for name, ok in (('whole alone', lambda w, u, l: abs(w) > 4), ('both the same way', lambda w, u, l: abs(w) > 4 and w * u > 0 and w * l > 0), ('both, at least half as far', lambda w, u, l: abs(w) > 4 and u / w > .5 and l / w > .5), ('one as far, the other not against it', lambda w, u, l: abs(w) > 4 and max(u / w, l / w) > .7 and min(u / w, l / w) >= 0), ('both within a third', lambda w, u, l: abs(w) > 4 and all(.67 < x / w < 1.5 for x in (u, l)))):
    print(f'{name:38}', '  '.join(f'{g}{n}: {sum(ok(*q) for q in o)}/{len(o)}' for (g, n), o in sorted(out.items())))
print('doom, whole, above, below:', [q for (g, n), o in sorted(out.items()) if g == 'doom' for q in o if abs(q[0]) > 4][:14])
