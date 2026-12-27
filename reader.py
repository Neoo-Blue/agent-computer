# which programs tell their controls when nobody says that a screen reader is running? Started as a person starts them, not by pc.   reader.py CODE "program with arguments" ..
import os, shlex, subprocess, sys, time
sys.path.insert(0, sys.argv[1]); os.environ['PC_ALONE'] = '1'
import pc; E, S = pc.E, pc.H.S
print('the environment names', {k: v for k, v in os.environ.items() if 'ACCESS' in k or 'A11Y' in k}, flush=True); wrong = 0
for line in sys.argv[2:]:
    had = {s.h for s in S.stack()}; p = subprocess.Popen(shlex.split(line), stdout=-3, stderr=-3, start_new_session=True); t = time.time(); w = None
    while not w and time.time() < t + 25: time.sleep(.05); w = next((s for s in S.stack() if s.h not in had and s.kind in ('window', 'dialog') and s.title), None)
    if not w: print('BAD', line, 'no window', flush=True); wrong += 1; continue
    up = time.time() - t; time.sleep(1); seen = []
    for wait in (0, .5, 1.5):
        time.sleep(wait); a = time.time()
        try: r = E.tree(w.h); seen.append((len(r), sum(bool(n['name']) for n in r), any(n['role'] == 'document' for n in r), round((time.time() - a) * 1000)))
        except Exception as e: seen.append((type(e).__name__, round((time.time() - a) * 1000)))
    ok = isinstance(seen[0][0], int) and seen[0][1] > 5; wrong += not ok
    print('ok ' if ok else 'BAD', shlex.split(line)[0], repr(w.title[:40]), S.kit(w.h), f'window after {up:.1f} s; controls, with a name, a page, ms:', *seen, flush=True)
    try: os.killpg(p.pid, 15)
    except ProcessLookupError: pass
    time.sleep(.6)
print(f'{wrong} wrong' if wrong else 'all right', flush=True); os._exit(0)
