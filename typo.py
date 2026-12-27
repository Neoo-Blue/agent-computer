"""does a text with signs that lie on no key arrive whole? typo.py CODE ROUNDS [BUSY] [long]: the core's own three steps in the exam's window, and what truly stands in the field when it is wrong"""
import sys, os, time, subprocess, collections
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
p = B.begin(); load = [subprocess.Popen([sys.executable, '-c', 'while True: pass']) for _ in range(BUSY)]; H, S = pc.H, pc.H.S; bad = 0; t00 = time.time(); sent = collections.deque(maxlen=60)
import pc_gnome as G; raw = G.ask
def ask(name, *a, **k):
    t = time.time(); r = raw(name, *a, **k)
    if name in ('Send', 'Text'): sent.append((round(t - t1, 3), round(time.time() - t, 3), name, str(a[1])[:90], r if name == 'Text' else ''))
    return r
G.ask = ask; TEXT = ' '.join('é' + c for c in 'abcdefghijklmnopqrst') if 'long' in sys.argv else 'Zoë 你好 €'
times = []
for i in range(N):
    t1 = time.time(); sent.clear(); m = Mind(['click "Name" => ?', 'key ctrl+a => ?', f'type "{TEXT}"']); W = pc_world.World(pc, 'x'); task = T.Task('write the name', W, m, say=lambda *a: None, limit=40)
    try: task.run()
    except Exception as e: print('broke off', type(e).__name__, str(e)[:200])
    took = time.time() - t1; ok = B.is_('name', TEXT, 2); times.append(took)
    if not ok:
        bad += 1; print(f'## round {i}: WRONG, there stands {B.state()["name"]!r}; keys {B.state()["log"][-8:]}', flush=True); [print('    ', *x) for x in list(sent)[-24:] if 'long' not in sys.argv]; time.sleep(1.5); print('     a while later', repr(B.state()['name']), flush=True)
    w = next(r for r in pc.windows() if 'Basics' in r['title']); H.press(w['hwnd'], 'ctrl+a'); H.press(w['hwnd'], 'delete'); B.is_('name', '', 1)
print(f'#### {bad} of {N} texts wrong, {len(TEXT)} signs, busy {BUSY}, {sorted(times)[N // 2]:.2f} s in the middle, {time.time() - t00:.0f} s in all', flush=True)
[q.kill() for q in load]; p.kill(); os._exit(0)
