"""The way of the exam with a new folder, on this computer, while a window comes up at a chosen moment. PC: the program under test."""
import os, pathlib, re, shutil, subprocess, sys, tempfile, time
PC = os.environ['PC']; HERE = pathlib.Path(__file__).parent; W = 'pcflowhere'; D = pathlib.Path(tempfile.mkdtemp()); f = D / W; f.mkdir(); [(f / f'f{i:03}.txt').write_text(str(i)) for i in range(12)]
def pc(*a, inp=None): t = time.time(); r = subprocess.run([PC, *map(str, a)], input=inp, capture_output=True, text=True, encoding='utf-8', errors='replace'); return '\n'.join(l for l in (r.stdout + r.stderr).split('\n') if 'open in it' not in l and l.strip()) + f'   [{time.time() - t:.2f} s]'
do = lambda *s: pc('do', inp='\n'.join(s))
def until(q, secs=3):
    end = time.time() + secs
    while time.time() < end:
        if q(): return True
        time.sleep(.05)
    return False
up = subprocess.Popen([sys.executable, str(HERE / 'comes_up.py')], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True); up.stdout.readline(); good = bad = 0
CASES = [(None, 0), (0, .3), (.03, 3), (.1, .3), (.2, 3), (.35, 3), (0, 3), (.35, .3)] if len(sys.argv) < 2 else [tuple(map(float, q.split(','))) for q in sys.argv[1:]]
try:
    pc('open', f); until(lambda: W in pc('see'), 6)
    for i, (delay, stay) in enumerate(CASES):
        a = do(f'click {W} f{i:03}.txt', f'key {W} f2', f'type {W} renamed{i}', f'key {W} return'); until(lambda: any(q.name.startswith(f'renamed{i}') for q in f.iterdir())); b = pc('click', W, 'New'); c = pc('click', W, 'Folder'); t = time.time()
        if delay is not None: up.stdin.write(f'{delay} {stay}\n'); up.stdin.flush()
        time.sleep(.6); d = do(f'type {W} "made here {i}"', f'key {W} return'); ok = until(lambda: (f / f'made here {i}').is_dir()); good += ok; bad += not ok
        print('ok  ' if ok else 'BAD ', (delay, stay), sorted(q.name for q in f.iterdir() if q.is_dir()))
        if not ok or 'opened again' in d or 'not pressed' in d: print('      ' + c.replace('\n', '\n      ')[:500]); print('      ' + d.replace('\n', '\n      ')[:900])
        if delay is not None: print('     ', up.stdout.readline().strip(), f'{time.time() - t:.2f} s after the click', up.stdout.readline().strip())
        for q in list(f.iterdir()): q.is_dir() and shutil.rmtree(q, True)
        time.sleep(.3)
finally:
    print(f'{good} right, {bad} wrong'); up.stdin.close(); up.wait(9); pc('close', W); pc('sleep'); time.sleep(.5); shutil.rmtree(D, True)
