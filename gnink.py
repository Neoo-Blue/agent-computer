# the saving exam with Inkscape, again and again, and beside it: does Inkscape answer? When not for a while: where does it stand?
import os, subprocess, sys, threading, time
sys.path.insert(0, '/src'); os.environ['PC_ALONE'] = '1'
import pc; H = pc.H; S = H.S; T0 = time.time()
out = lambda *a: print(f'{time.time() - T0:7.2f}', *a, file=sys.__stdout__, flush=True)
def watch(stop):
    since = {}; shown = set(); had = None
    while not stop.is_set():
        try: ws = [s for s in S.stack() if 'inkscape' in (s.app or '').lower()]
        except Exception as x: out('WATCH no stack', type(x).__name__, x); time.sleep(.3); continue
        now_ = [(s.h % 1000, s.kind, s.title[:40], s.box) for s in ws]
        if now_ != had: out('WATCH windows', now_); had = now_
        for s in ws[:1]:
            t = time.time()
            try: a = S.answers(s.h, .3)
            except Exception as x: a = type(x).__name__
            if a is True: 
                if s.pid in since and t - since[s.pid] > .5: out(f'WATCH answers again after {t - since[s.pid]:.1f} s')
                since.pop(s.pid, None); continue
            since.setdefault(s.pid, t); d = t - since[s.pid]; k = int(d // 3)
            if d > 1.5 and (s.pid, k) not in shown and k < 4:
                shown.add((s.pid, k)); out(f'WATCH pid {s.pid} has not answered for {d:.1f} s ({a})')
                r = subprocess.run(['gdb', '-p', str(s.pid), '-batch', '-ex', 'bt 45'], capture_output=True, text=True, timeout=40); [out('   BT', l[:230]) for l in r.stdout.splitlines() if l.startswith('#')]; r.returncode and out(r.stderr[-300:])
        time.sleep(.1)
for i in range(int(sys.argv[1])):
    out('##### round', i + 1); stop = threading.Event(); w = threading.Thread(target=watch, args=(stop,), daemon=True); w.start()
    r = subprocess.run([sys.executable, '/src/test/saves.py', 'inkscape'], capture_output=True, text=True, timeout=200, env={k: v for k, v in os.environ.items() if k != 'PC_ALONE'}); [out('  ', l[:420]) for l in r.stdout.splitlines()]; stop.set(); w.join(5)
    if 'BAD' in r.stdout: [out('   LOG', l[:260]) for l in (open('/tmp/acts.log').read().splitlines()[-70:] if os.path.exists('/tmp/acts.log') else [])]
    os.path.exists('/tmp/acts.log') and os.remove('/tmp/acts.log')
