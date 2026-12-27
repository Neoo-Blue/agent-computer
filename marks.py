"""are words that pc marks still marked a moment later? What the window and the desktop say to each other about it is written down too. marks.py CODE ROUNDS WAY..: what was typed before: none, plain, signs (a line with signs that lie on no key), one (a single such sign)"""
import sys, os, time, subprocess, re
CODE = sys.argv[1]; N = int(sys.argv[2]); WAYS = sys.argv[3:]; sys.path[:0] = [CODE, f'{CODE}/test']; os.environ['PC_ALONE'] = '1'
import pc, basics as B
LOG = '/tmp/wl.txt'; p = subprocess.Popen(['/usr/bin/python3', f'{CODE}/test/window_gtk.py', str(B.STATE)], stdout=subprocess.DEVNULL, stderr=open(LOG, 'w'), env={**os.environ, 'WAYLAND_DEBUG': 'client'}); assert B.until(lambda: B.STATE.exists(), 25); time.sleep(.5)
H, E, A = pc.H, pc.E, 'Basics Exam'; WORDS = {'plain': 'Zoe is here', 'signs': 'Zo\u00eb \u4f60\u597d \u20ac \U0001F600 \u0416', 'one': '\u20ac'}
def talk(since): return [l for l in open(LOG, errors='replace').read()[since:].split('\n') if re.search(r'selection|cancel|data_(source|device)|keyboard.*(enter|leave|key\(|modifiers)|keymap', l)]
def step(*a):
    try: return pc.step(list(a))
    except pc.Fail as e: return f'Fail {e}'
def round_(way, show):
    if way in WORDS: step('type', A, WORDS[way], 'Name')
    step('click', A, 'Remarks'); step('key', A, 'ctrl+a'); step('type', A, 'one two three'); step('key', A, 'ctrl+home', 'shift+ctrl+right', 'shift+ctrl+right'); step('key', A, 'ctrl+c'); step('click', A, 'Name'); step('key', A, 'ctrl+a', 'ctrl+v'); time.sleep(.3)
    since = os.path.getsize(LOG); t0 = time.monotonic(); r = step('mark', A, 'two three'); t1 = time.monotonic(); w = next(v for v in pc.windows() if 'Basics' in v['title']); f = E.focused(); seen = []
    for _ in range(25): seen.append('x' if f and f.get('ref_id') and E.marked(f['ref_id']) else '.'); time.sleep(.02)
    ok = B.is_('mark', 'two three', 2); said = talk(since)
    if show or not ok: print(f'-- {way}: {"ok" if ok else "WRONG"}, {r!r} after {t1 - t0:.2f} s, focus {f and f.get("name")!r}, marked every 20 ms: {"".join(seen)}, name {B.state()["name"]!r}'); print('\n'.join('     ' + l[:200] for l in said[:40]), flush=True)
    return ok
for way in WAYS:
    good = sum(round_(way, i == 0) for i in range(N)); print(f'#### {way}: {N - good} of {N} wrong', flush=True)
p.kill(); os._exit(0)
