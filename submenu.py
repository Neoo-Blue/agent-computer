"""how often does a menu inside a menu stay shut? submenu.py CODE ROUNDS [BUSY]: plays 'File > Export > As picture' through the new core in the window of the exam. BUSY: so many programs that only count run beside it"""
import sys, os, time, subprocess, pathlib, collections
CODE = sys.argv[1]; N = int(sys.argv[2]); BUSY = int(sys.argv[3]) if len(sys.argv) > 3 else 0; sys.path[:0] = [CODE, f'{CODE}/test']; os.environ['PC_ALONE'] = '1'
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
p = B.begin(); load = [subprocess.Popen([sys.executable, '-c', 'while True: pass']) for _ in range(BUSY)]; H, S = pc.H, pc.H.S; bad = 0; t00 = time.time(); secs = []
def menus():
    try: return [(s.kind, getattr(s, 'title', ''), getattr(s, 'box', '')) for s in S.stack() if s.kind == 'menu' or s.small][:4]
    except Exception as e: return f'{type(e).__name__} {e}'
raw = H.send; sent = collections.deque(maxlen=14); real = pc_world.World.failed if hasattr(pc_world.World, 'failed') else None
def send(*a): t = time.time(); r = raw(*a); sent.append((round(t - t1, 3), round(time.time() - t, 3), [x[:3] for x in a][:5])); return r
H.send = send
for i in range(N):
    t1 = time.time(); had = len(B.state()['log']); m = Mind(['click "File" => "Export"', 'click "Export" => "As picture"', 'click "As picture" => ?']); W = pc_world.World(pc, 'x'); task = T.Task('look at the menu', W, m, say=lambda *a: None, limit=40); t0 = W.now()
    try: task.run()
    except Exception as e: print('broke off', type(e).__name__, str(e)[:200])
    ok = B.until(lambda: B.state()['log'][had:] == ['picture'] or len(B.state()['log']) > had and B.state()['log'][-1] == 'picture', 1); secs.append(time.time() - t1)
    if ok and i in (1, 2): print(f'   a right round, {secs[-1]:.2f} s: sent {list(sent)[-6:]}', flush=True)
    if not ok:
        bad += 1; print(f'## round {i}: WRONG after {time.time() - t1:.1f} s; menus now {menus()}', flush=True); [print('   ', l.strip()[:200]) for x in m.heard[1:2] for l in x.splitlines() if '<-' in l]
        print('    acts', [(round(a.t - t0, 2) if hasattr(a, 't') else '', a.do if hasattr(a, 'do') else str(a)[:80]) for a in task.acts][:6]); print('    sent', list(sent)); print('    trace', [(round(t - t0, 2), w[:60]) for t, w in task.trace][:40], flush=True)
        for _ in range(4): H.press(pc_world.World(pc, 'x').windows() and next(r['hwnd'] for r in pc.windows() if 'Basics' in r['title']), 'escape'); time.sleep(.1)
print(f'{bad} of {N} wrong, busy {BUSY}, middle {sorted(secs)[len(secs) // 2]:.2f} s, longest {max(secs):.2f} s, {time.time() - t00:.0f} s in all', flush=True)
[q.kill() for q in load]; p.kill(); os._exit(0)
