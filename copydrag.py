# the copying drag on a Mac, the first one of a Finder that has just been started: with the keys let go as before, and with them held until the drop has been taken
import contextlib, io, os, pathlib, shutil, subprocess, sys, time
os.environ['PC_ALONE'] = '1'
import pc; H = pc.H; E = pc.E; S = H.S
def quiet(*a):
    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        try: pc.main(list(a))
        except BaseException as x: print(type(x).__name__, str(x)[:200])
    return f.getvalue().replace('\n', ' / ')[:200]
shape_ = S.shape; N = int(os.environ.get('N', 12)); sums = {}
for i in range(2 * N):
    new = i % 2; subprocess.run(['killall', 'Finder'], capture_output=True); time.sleep(3)
    d = pathlib.Path('/tmp/md') / f'first{i}folder'; shutil.rmtree(d, True); (d / 'box').mkdir(parents=True); [(d / f'f{j:02}.txt').write_text(str(j)) for j in range(6)]; quiet('open', str(d)); time.sleep(1.2)
    S.shape = shape_ if new else lambda: (object(), 0, 0, 0); T = []; send_ = H.send
    def send(*a, **k):
        r = send_(*a, **k)
        if 'button' in str(a) or 'key' in str(a): T.append((round(time.time() % 100, 3), str(a)[:70]))
        return r
    H.send = send
    for j in range(3):
        T.clear(); r = quiet('drag', d.name, f'f{j:02}.txt', 'box', 'ctrl'); a, c = d / f'f{j:02}.txt', d / 'box' / f'f{j:02}.txt'; end = time.time() + 3
        while not c.exists() and time.time() < end: time.sleep(.05)
        time.sleep(.3); what = 'copied' if a.exists() and c.exists() else 'MOVED' if c.exists() else 'nothing'; k = ('held on' if new else 'let go', 'first' if not j else 'later'); sums.setdefault(k, []).append(what); up = [t for t, s in T if 'button' in s and 'False' in s]; let = [t for t, s in T if 'key' in s and 'False' in s]
        print(f'  {i:2} {k} {what}', '' if what == 'copied' else r[:160], 'the keys were held on for', round(let[-1] - up[-1], 3) if up and let else T, flush=True)
    H.send = send_; S.shape = shape_; quiet('close', d.name)
for k, v in sums.items(): print('####', k, len(v), 'drags:', {x: v.count(x) for x in set(v)}, flush=True)
