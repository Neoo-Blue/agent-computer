# level() from a steep look, over and over: levels.py TREE PC_LIVE TILT TIMES
import os, sys, pathlib, types, math
tree = pathlib.Path(sys.argv[1]); os.chdir(tree); sys.path.insert(0, str(tree))
m = types.ModuleType('pc_live'); m.__file__ = sys.argv[2]; sys.modules['pc_live'] = m; exec(compile(open(sys.argv[2], encoding='utf-8').read(), sys.argv[2], 'exec'), m.__dict__)
text = (tree / 'test/test_view.py').read_text(encoding='utf-8'); G = {'__file__': str(tree / 'test/test_view.py'), '__name__': 'x'}
cut = lambda a, b: text[text.index(a):text.index(b)]
exec(compile(text[:text.index('# turning and aiming, with nothing told')], 'head', 'exec'), G); exec(compile(cut('class Steps', '# straight ahead, wherever it looked').rsplit('\ndef wide', 1)[0], 'steps', 'exec'), G); exec(compile(cut('class Neck(Steps)', 'for q in (0.0, 1.553, -1.2)'), 'neck', 'exec'), G)
said = []; old = m.View.measure_here; nod = m.View.nod
def here(s):
    try: r = old(s); said.append(('here', round(s.k[0], 2), round(s.k[1], 2), round(s.far, 2))); return r
    except OSError as e: said.append(('here failed', s.pole)); raise
def nods(s): r = nod(s); said.append(('nod', r and round(r, 2))); return r
m.View.measure_here, m.View.nod = here, nods; bad = 0
for i in range(int(sys.argv[4])):
    said.clear(); beat = G['Beat'](); q = list(G['ahead'](float(sys.argv[3]))); beat.on = False; ok = all(x[1] for x in q); bad += not ok; print('ok' if ok else 'WRONG', [x if isinstance(x, float) and abs(x) > 1e3 else x for x in q[0][2]], f'held up {beat.worst:.3f}', said, flush=True)
print('wrong', bad); os._exit(0)
