# the way home by the map in test_sight, with other beginnings: homes.py TREE PC_LIVE FIRST LAST
import os, sys, pathlib, math, types
tree = pathlib.Path(sys.argv[1]); a, b = int(sys.argv[3]), int(sys.argv[4]); os.chdir(tree); sys.path.insert(0, str(tree))
m = types.ModuleType('pc_live'); m.__file__ = sys.argv[2]; sys.modules['pc_live'] = m; exec(compile(open(sys.argv[2], encoding='utf-8').read(), sys.argv[2], 'exec'), m.__dict__)
text = (tree / 'test/test_sight.py').read_text(encoding='utf-8'); head = text[:text.index("w, took, _, once = sorted(")]; G = {'__file__': str(tree / 'test/test_sight.py'), '__name__': 'x'}
pre = text[:text.index('\n', text.index('from pc_sight import'))]; exec(compile(pre, 'pre', 'exec'), G); exec(compile(head[head.index('ROOMS = '):], 'quest', 'exec'), G); i = text.index('back = {}'); exec(compile(text[i:text.index('w, took, _, _ = quest(1, 0, 60, then=home)')], 'home', 'exec'), G)
bad = 0
for seed in range(a, b):
    G['back'].clear(); keep = {}; old = G['V'].View.__init__
    def init(s, *q, **k): old(s, *q, **k); keep['v'] = s
    G['V'].View.__init__ = init
    try: w, took, _, once = G['quest'](seed, 0, 60, then=G['home'])
    finally: G['V'].View.__init__ = old
    k = G['back']; X, Y0 = k['start'][2:]; end = math.hypot(w.x - X, w.y - Y0); far = math.hypot(k['at'][0] - X, k['at'][1] - Y0) if 'at' in k else 0; ok = end < 1.5 < far; bad += not ok
    print(f'{seed} {"ok" if ok else "WRONG"} ended {end:.1f} from the start, was {far:.1f} away, {took:.0f} s, once {once:.4f}, far {keep["v"].far:.3f}, k {keep["v"].k[0]:.3f} {keep["v"].k[1]:.3f}', flush=True)
print('of', b - a, 'wrong', bad)
