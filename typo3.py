"""twelve lines with signs that lie on no key, typed in one go: do they arrive whole? typo3.py CODE ROUNDS [BUSY] [core]: with core each line is an order of its own, return between them"""
import sys, os, time, subprocess, difflib
CODE = sys.argv[1]; N = int(sys.argv[2]); BUSY = int(sys.argv[3]) if len(sys.argv) > 3 else 0; core = 'core' in sys.argv; sys.path[:0] = [CODE, f'{CODE}/test']; os.environ['PC_ALONE'] = '1'
import pc, pc_world, pc_task as T
pc.ask = lambda q, *yes: 'No'; pc.ask.silent = False
import basics as B
class Mind:
    more = False; busy = False
    def __init__(s, lines): s.lines = lines; s.heard = []
    def say(s, text, pic=None): s.heard.append(text); s.out = [('line', l) for l in (s.lines if len(s.heard) == 1 else ['stop "the play is over"'])] + [('end', '')]
    def next(s, secs=0): return s.out.pop(0) if s.out else None
    def cut(s): s.out = []
    def close(s): pass
p = B.begin(); load = [subprocess.Popen([sys.executable, '-c', 'while True: pass']) for _ in range(BUSY)]; H = pc.H; bad = 0; t00 = time.time(); times = []
LINES = [f'{i} é{a} {b}ö 你{a}好 {b}€' if i % 3 else f'{i} plain {a}{b}' for i, (a, b) in enumerate(zip('abcdefghijkl', 'mnopqrstuvwx'), 1)]; TEXT = '\n'.join(LINES)
w = next(r for r in pc.windows() if 'Basics' in r['title'])
for i in range(N):
    t1 = time.time()
    if core:
        W = pc_world.World(pc, 'x'); told = []; mind = Mind(['click "Remarks" => ?', 'key ctrl+a => ?', 'type ' + ' enter '.join(f'"{l}"' for l in LINES)]); task = T.Task('write the remarks', W, mind, say=lambda *a: told.append(' '.join(map(str, a))), limit=60)
        try: task.run()
        except Exception as e: print('broke off', type(e).__name__, str(e)[:200])
    else:
        try: pc.step(['click', 'Basics Exam', 'Remarks']); H.press(w['hwnd'], 'ctrl+a'); H.signs(w['hwnd'], TEXT)
        except Exception as e: print('broke off', type(e).__name__, str(e)[:200])
    took = time.time() - t1; ok = B.is_('long', TEXT, 3); times.append(took)
    if not ok: bad += 1; got = B.state()['long']; print(f'## round {i}: WRONG', ' | '.join(x for x in difflib.ndiff(LINES, got.split('\n')) if x[0] in '+-')[:500], flush=True); core and print('    ', took, *told, '| heard:', *[h[-900:] for h in mind.heard[1:]], sep='\n     ', flush=True)
    H.press(w['hwnd'], 'ctrl+a'); H.press(w['hwnd'], 'delete'); B.is_('long', '', 1)
print(f'#### {bad} of {N} texts of twelve lines wrong{", line by line through the core" if core else ""}, {len(TEXT)} signs, busy {BUSY}, {sorted(times)[N // 2]:.2f} s in the middle, {time.time() - t00:.0f} s in all', flush=True)
[q.kill() for q in load]; p.kill(); os._exit(0)
