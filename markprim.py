"""words marked by pc when somebody else has put a marked text there since the last key, as KDE's clipboard does it now and then by itself: wl-copy --primary right before it. With this tree's pc.py and with oldpc.py. markprim.py CODE ROUNDS WAY.. (new, old)"""
import sys, os, time, subprocess, re, shutil, pathlib
CODE, N, WAYS = sys.argv[1], int(sys.argv[2]), sys.argv[3:]; sys.path[:0] = [f'{CODE}/test']; APP = pathlib.Path.home() / '.pc/app'; LOG = '/tmp/wl.txt'
import basics as B
A = B.A; pc = B.pc; do = B.do
def lines(a): return [l for l in open(LOG, errors='replace').read()[a:].split('\n') if re.search(r'selection|cancel|keyboard.*key\(', l) and not re.search(r'\.offer\(', l)]
p = subprocess.Popen(['/usr/bin/python3', f'{CODE}/test/window_gtk.py', str(B.STATE)], stdout=subprocess.DEVNULL, stderr=open(LOG, 'w'), env={**os.environ, 'WAYLAND_DEBUG': 'client'}); assert B.until(lambda: B.STATE.exists(), 25); time.sleep(.5)
for way in WAYS:
    shutil.copy(f'{CODE}/pc.py' if way == 'new' else f'{CODE}/oldpc.py', APP / 'pc.py'); pc('sleep'); pc('see'); bad = 0; took = []
    for i in range(N):
        do(f'click "{A}" Remarks', f'key "{A}" ctrl+a', f'type "{A}" "one two three"', f'click "{A}" Name', f'type "{A}" "{way} {i}" Name'); time.sleep(.3)
        subprocess.run(['wl-copy', '--primary', f'other {i}'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10); time.sleep(.2); since = os.path.getsize(LOG)
        t = time.time(); r = pc('mark', A, 'two three'); took.append(time.time() - t); ok = B.is_('mark', 'two three', 1.5); time.sleep(.3); ok = ok and B.state()['mark'] == 'two three'; k = pc('key', A, 'ctrl+c'); c = pc('clip').strip(); bad += not ok
        if i == 0 or not ok and i < 3: print(f'-- {way} round {i}: {"ok" if ok else "WRONG"}: {r!r}; copied: {c[:40]!r}'); print('\n'.join('     ' + l[:170] for l in lines(since)[:26]), flush=True)
    print(f'#### {way}: {bad} of {N} wrong, {sorted(took)[N // 2]:.2f} s in the middle', flush=True)
p.kill(); os._exit(0)
