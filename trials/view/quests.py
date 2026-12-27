# the building of test_sight with other beginnings: quests.py TREE FIRST LAST
import os, sys, pathlib, re
tree = pathlib.Path(sys.argv[1]); a, b = int(sys.argv[2]), int(sys.argv[3]); os.chdir(tree); sys.path.insert(0, str(tree))
text = (tree / 'test/test_sight.py').read_text(encoding='utf-8'); head = text[:text.index("w, took, _, once = quest(3, 0, 38)")]
start = head.index("ROOMS = "); G = {'__file__': str(tree / 'test/test_sight.py'), '__name__': 'x'}
pre = text[:text.index('\n', text.index('from pc_sight import'))]; exec(compile(pre, 'pre', 'exec'), G); exec(compile(head[start:], 'quest', 'exec'), G)
for seed in range(a, b):
    keep = {}
    V = G['V']; old = V.View.__init__
    def init(s, *q, **k): old(s, *q, **k); keep['v'] = s
    V.View.__init__ = init
    try: w, took, _, once = G['quest'](seed, 0, 38)
    finally: V.View.__init__ = old
    been = [n for n, (l, t, r, u) in G['PARTS'].items() if any(l <= x <= r and t <= y <= u for x, y in w.been)]
    print(f'{seed} rooms {len(been)} held up {w.bumps:.1f} once {once:.4f} far {keep["v"].far:.3f} k {keep["v"].k[0]:.3f} {"" if len(been) >= 4 and w.bumps < 3 else "WRONG"}', flush=True)
