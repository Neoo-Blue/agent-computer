# a program that was running before pc came: does it tell its controls once pc has said that somebody listens? With what pc says now, and with the screen reader's switch beside it as 0.3.0 did.   late.py CODE "program" ..
import os, shlex, subprocess, sys, time
CODE = sys.argv[1]; BUS = ['gdbus', 'call', '--session', '--dest', 'org.a11y.Bus', '--object-path', '/org/a11y/bus', '--method', 'org.freedesktop.DBus.Properties.Set', 'org.a11y.Status']
def say(name, on): subprocess.run([*BUS, name, f'<{"true" if on else "false"}>'], stdout=-3, stderr=-3)
LOOK = '''
import os, sys, time
sys.path.insert(0, sys.argv[1]); os.environ['PC_ALONE'] = '1'
import pc; E, S = pc.E, pc.H.S; had = set(sys.argv[2].split(',')); out = []; t = time.time(); last = None
if sys.argv[3] == 'list': print(','.join(str(s.h) for s in S.stack())); os._exit(0)
w = next((s for s in S.stack() if str(s.h) not in had and s.kind in ('window', 'dialog') and s.title and 'LibreOffice ' not in s.title[:12]), None)
if not w: print('no window', [(s.title, s.kind) for s in S.stack()]); os._exit(0)
while time.time() - t < 3:
    a = time.time()
    try: n = len(E.tree(w.h))
    except Exception as e: n = type(e).__name__
    if n != last: out.append(f'{n} at {a - t:.2f} s ({round((time.time() - a) * 1000)} ms)'); last = n
    time.sleep(.02)
print(repr(w.title[:30]), S.kit(w.h) or 'not on the bus', '; '.join(out)); os._exit(0)
'''
def look(had, how): r = subprocess.run([sys.executable, '-u', '-c', LOOK, CODE, had, how], capture_output=True, text=True); return (r.stdout.strip() or r.stderr.strip())[-400:]
for line in sys.argv[2:]:
    for way in ('told before it starts', 'told while it runs', 'told while it runs, with the reader'):
        say('ScreenReaderEnabled', False); say('IsEnabled', way.startswith('told before')); had = look('', 'list'); say('IsEnabled', way.startswith('told before'))
        p = subprocess.Popen(shlex.split(line), stdout=-3, stderr=-3, start_new_session=True); time.sleep(5)
        if 'reader' in way: say('ScreenReaderEnabled', True); time.sleep(.3)
        print(shlex.split(line)[0], '|', way, '|', look(had, 'look'), flush=True)
        try: os.killpg(p.pid, 15)
        except ProcessLookupError: pass
        time.sleep(.6)
say('ScreenReaderEnabled', False)
