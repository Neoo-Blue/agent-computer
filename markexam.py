"""the part "keys" of the exam again and again, each time with a new window, with this tree's typing and with that of old74.py: are the words marked at its end? What the window and the desktop say about it is written down. markexam.py CODE ROUNDS WAY.. (new, old)"""
import sys, os, time, subprocess, re, shutil, pathlib
CODE, N, WAYS = sys.argv[1], int(sys.argv[2]), sys.argv[3:]; sys.path[:0] = [f'{CODE}/test']; APP = pathlib.Path.home() / '.pc/app'; LOG = '/tmp/wl.txt'
import basics as B
FOR = r'selection|cancel|data_(source|device)|keyboard.*(enter|leave|key\()'; since = [0]; real = B.pc
def pc(*a, **k):
    if a[:1] == ('mark',): since[0] = os.path.getsize(LOG)
    return real(*a, **k)
B.pc = pc; B.do = lambda *lines: pc('do', text='\n'.join(lines))
def lines(a, z=None): return [l for l in open(LOG, errors='replace').read()[a:z].split('\n') if re.search(FOR, l) and not re.search(r'\.offer\(', l)]
for way in WAYS:
    shutil.copy(f'{CODE}/pc_gnome.py' if way == 'new' else f'{CODE}/old74.py', APP / 'pc_gnome.py'); real('sleep'); real('see'); bad = 0
    for i in range(N):
        B.STATE.unlink(missing_ok=True); B.bad.clear(); p = subprocess.Popen(['/usr/bin/python3', f'{CODE}/test/window_gtk.py', str(B.STATE)], stdout=subprocess.DEVNULL, stderr=open(LOG, 'w'), env={**os.environ, 'WAYLAND_DEBUG': 'client'}); assert B.until(lambda: B.STATE.exists(), 25); time.sleep(.5)
        out = sys.stdout; sys.stdout = open('/tmp/keys.txt', 'w')
        try: B.keys()
        finally: sys.stdout.close(); sys.stdout = out
        wrong = 'marking words by themselves' in B.bad; bad += wrong; others = [b for b in B.bad if 'marking words' not in b]
        if others: print('   others wrong:', others)
        if wrong or i == 0: print(f'-- {way} round {i}: {"WRONG" if wrong else "ok"}; before the mark:'); print('\n'.join('     ' + l[:170] for l in lines(0, since[0])[-14:])); print('   from the mark on:'); print('\n'.join('     ' + l[:170] for l in lines(since[0])[:40]), flush=True)
        p.kill(); p.wait(); time.sleep(.3)
    print(f'#### {way}: {bad} of {N} wrong', flush=True)
