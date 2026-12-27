"""the exam's own order "type", each time through a whole pc task: what stands in the field when it is wrong? typo2.py CODE ROUNDS [BUSY]"""
import sys, os, time, subprocess, types
CODE = sys.argv[1]; N = int(sys.argv[2]); BUSY = int(sys.argv[3]) if len(sys.argv) > 3 else 0; sys.path[:0] = [f'{CODE}/test', CODE]; os.environ['PC_TASK_LOG'] = '1'; sys.argv[1:] = []
import basics as B, task_play as P
real = subprocess.run; last = [None]
def run(*a, **k): last[0] = real(*a, **k); return last[0]
P.subprocess = types.SimpleNamespace(run=run); TEXT = 'Zoë 你好 €'; bad = 0; t0 = time.time(); p = None; load = []
for i in range(N):
    if i % 8 == 0:
        [q.kill() for q in load]; p and p.kill(); time.sleep(.5); p = B.begin(); load = [subprocess.Popen([sys.executable, '-c', 'while True: pass']) for _ in range(BUSY)]
        P.play('window', 'fill "Name" = "Anna Bell"')
    no, secs = P.play('window', f'click "Name" => ?\nkey ctrl+a => ?\ntype "{TEXT}"'); ok = B.is_('name', TEXT, 2)
    if not ok: bad += 1; s = B.state(); print(f'## round {i} ({secs:.1f} s): WRONG, there stands {s["name"]!r}; keys {s["log"][-10:]}; {no}', flush=True); print('   ', (last[0].stdout + last[0].stderr).strip().replace('\n', '\n    ')[-2500:], flush=True)
print(f'#### {bad} of {N} texts wrong through pc task, busy {BUSY}, {time.time() - t0:.0f} s in all', flush=True); [q.kill() for q in load]; p.kill(); os._exit(0)
