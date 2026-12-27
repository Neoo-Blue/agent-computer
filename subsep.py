"""a menu inside a menu, opened by three commands that come one after the other, each a program of its own, as an agent calls them: subsep.py CODE ROUNDS"""
import sys, os, time, subprocess
CODE = sys.argv[1]; N = int(sys.argv[2]); sys.path[:0] = [CODE, f'{CODE}/test']; os.environ['PC_ALONE'] = '1'
import pc, basics as B
p = B.begin(); right = 0; secs = []
def do(*a): t = time.time(); r = subprocess.run([sys.executable, f'{CODE}/pc_go.py', *a], capture_output=True, text=True, timeout=60, env={**os.environ, 'PC_ALONE': ''}); secs.append(time.time() - t); return (r.stdout + r.stderr).strip().replace('\n', ' / ')[:230]
for i in range(N):
    had = len(B.state()['log']); r = []
    for name in ('File', 'Export', 'As picture'): r.append(do('click', 'Basics Exam', name)); time.sleep(1)
    ok = B.state()['log'][had:] == ['picture']; right += ok
    if not ok: print(f'round {i} WRONG', r, B.state()['log'][had:], flush=True); [do('key', 'Basics Exam', 'escape') for _ in range(2)]
print(f'one command after the other: {right} of {N} right, a command took {sorted(secs)[len(secs) // 2]:.2f} s in the middle', flush=True); p.kill(); os._exit(0)
