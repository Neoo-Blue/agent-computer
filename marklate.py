"""words marked by pc when KDE's clipboard puts the last marked text back later than the last key: its process (plasmashell) is held while ctrl+v replaces what was marked, as a busy machine does it now and then. With this tree's pc.py and with oldpc.py. marklate.py CODE ROUNDS WAY.. (new, old)"""
import sys, os, time, subprocess, re, shutil, pathlib, signal, importlib.util
REAL = pathlib.Path(importlib.util.find_spec('pc').origin); assert 'site-packages' in str(REAL), REAL  # the command loads what was installed, and not ~/.pc/app
CODE, N, WAYS = sys.argv[1], int(sys.argv[2]), sys.argv[3:]; sys.path[:0] = [f'{CODE}/test']; LOG = '/tmp/wl.txt'
import basics as B
A = B.A; pc = B.pc; do = B.do; SHELL = [int(p) for p in subprocess.run(['pgrep', '-x', 'plasmashell'], capture_output=True, text=True).stdout.split()]; print('plasmashell:', len(SHELL), 'running')
def lines(a): return [l for l in open(LOG, errors='replace').read()[a:].split('\n') if re.search(r'selection|cancel|keyboard.*(key|enter|leave)\(', l) and not re.search(r'\.offer\(', l)]
def held(how): [os.kill(p, how) for p in SHELL]
p = subprocess.Popen(['/usr/bin/python3', f'{CODE}/test/window_gtk.py', str(B.STATE)], stdout=subprocess.DEVNULL, stderr=open(LOG, 'w'), env={**os.environ, 'WAYLAND_DEBUG': 'client'}); assert B.until(lambda: B.STATE.exists(), 25); time.sleep(.5)
for way in WAYS:
    late = way[-1:] != '-'; name = way.rstrip('-'); shutil.copy(f'{CODE}/pc.py' if name == 'new' else f'{CODE}/oldpc.py', REAL); pc('sleep'); pc('see'); print(way, 'runs with the mend' if "H.press(w['hwnd'], 'shift'); H.settle" in REAL.read_text(encoding='utf-8') else 'runs without the mend'); bad = 0; took = []; no = 0
    for i in range(N):
        do(f'click "{A}" Remarks', f'key "{A}" ctrl+a', f'type "{A}" "one two three"', f'key "{A}" ctrl+a', f'key "{A}" ctrl+c'); time.sleep(.3); since = os.path.getsize(LOG)
        late and held(signal.SIGSTOP)
        try: pc('key', A, 'ctrl+v')
        finally: late and held(signal.SIGCONT)
        time.sleep(.4); t = time.time(); r = pc('mark', A, 'two three'); took.append(time.time() - t); ok = B.is_('mark', 'two three', 1.5); time.sleep(.3); ok = ok and B.state()['mark'] == 'two three'; pc('key', A, 'ctrl+c'); c = pc('clip').strip(); bad += not ok; l = lines(since); no += any('cancelled' in x for x in l)
        if i == 0 or not ok and i < 3: print(f'-- {way} round {i}: {"ok" if ok else "WRONG"}: {r!r}; copied: {c[:40]!r}; the window says {B.state()["mark"]!r}'); print('\n'.join('     ' + x[:170] for x in l[:44]), flush=True)
    print(f'#### {way}: {bad} of {N} wrong, refused in {no}, {sorted(took)[N // 2]:.2f} s in the middle', flush=True)
p.kill(); os._exit(0)
