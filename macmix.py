# three things that went wrong once at GitHub: a drag that should copy, a switch that was not found, a menu word that was not learned
import contextlib, io, os, pathlib, shutil, subprocess, sys, time
os.environ['PC_ALONE'] = '1'
import pc; H = pc.H; E = pc.E; S = H.S; T0 = time.time(); PICS = pathlib.Path(os.environ.get('PC_PICS', '/tmp/pics')); PICS.mkdir(exist_ok=True)
def run(*w, show=220):
    t = time.time(); b = io.StringIO()
    try:
        with contextlib.redirect_stdout(b): pc.main(list(w)); r = 'ok'
    except BaseException as e: r = f'{type(e).__name__} {str(e)}'
    print(f'{time.time() - T0:6.1f}  {" ".join(w)[:70]}: {time.time() - t:.2f} s {r[:show]} | {" / ".join(b.getvalue().split(chr(10)))[:show]}', flush=True); return r == 'ok'
def snap(n): subprocess.run(['screencapture', '-x', str(PICS / n)], capture_output=True, timeout=30)
N = int(os.environ.get('N', 12)); want = sys.argv[1:] or ['drag', 'settings', 'calc']
if 'drag' in want:
    new = H.carry; ns = H.__dict__; exec(open('oldcarry.txt').read(), ns); old = ns['carry']; load = []
    for name, f, busy in (('old', old, 0), ('new', new, 0), ('old', old, 1), ('new', new, 1)) if N == 12 else (('new', new, 0), ('old', old, 0)):
        d = pathlib.Path('/tmp/md') / f'{name}{busy}folder'; shutil.rmtree(d, ignore_errors=True); (d / 'box').mkdir(parents=True); [(d / f'f{i:02}.txt').write_text(str(i)) for i in range(N)]; H.carry = f; moved = other = 0; run('open', str(d), show=60); time.sleep(1.5)
        if busy == 1: load = [subprocess.Popen(['sh', '-c', 'while :; do :; done']) for _ in range(2 * os.cpu_count())]
        t = time.time()
        for i in range(N):
            b = io.StringIO()
            try:
                with contextlib.redirect_stdout(b): pc.main(['drag', d.name, f'f{i:02}.txt', 'box', 'ctrl'])
            except BaseException as e: b.write(f'{type(e).__name__} {str(e)[:150]}')
            end = time.time() + 3; a, c = d / f'f{i:02}.txt', d / 'box' / f'f{i:02}.txt'
            while not c.exists() and time.time() < end: time.sleep(.05)
            time.sleep(.2); there, copied = a.exists(), c.exists(); moved += copied and not there; other += not copied
            if 'no open window' in b.getvalue() or 'finder "box"' in b.getvalue(): run('open', str(d), show=60); time.sleep(1.5)  # the folder under the pointer sprang open, and the window shows that one now
            if not (there and copied): print('      ', i, 'moved' if copied else 'nothing came of it', '|', b.getvalue().replace(chr(10), ' / ')[:200])
        print(f'#### {name}, {"busy" if busy == 1 else "quiet"}: of {N} {moved} moved instead of copied, {other} not at all, {(time.time() - t) / N:.2f} s each', flush=True)
        [p.kill() for p in load]; load = []; run('close', d.name, show=60)
if 'settings' in want:
    for i in range(8):
        print('== round', i); run('open', 'System Settings'); run('click', 'system settings', 'Appearance'); run('click', 'system settings', 'Dark#1'); run('click', 'system settings', 'Desktop & Dock')
        for k in (1, 2):
            was_ = subprocess.run('defaults read com.apple.dock autohide', shell=True, capture_output=True, text=True).stdout.strip(); ok_ = run('click', 'system settings', 'Automatically hide and show the Dock', show=900); time.sleep(.6); print('       autohide was', was_, 'is', subprocess.run('defaults read com.apple.dock autohide', shell=True, capture_output=True, text=True).stdout.strip(), flush=True)
            if not ok_:
                snap(f'dock-{i}-{k}.png'); w = pc.window('system settings'); t = E.tree(w['hwnd']); print('   the tree has', len(t), 'controls, cut:', getattr(t, 'cut', None), [(n['role'], n['name'], n['bounds']) for n in t if n['name'] and n['role'] in ('switch', 'checkbox', 'heading', 'combobox')][:40])
        run('click', 'system settings', 'Appearance'); run('click', 'system settings', 'Light#1'); run('close', 'system settings'); time.sleep(1)
if 'calc' in want:
    for i in range(4):
        [p.unlink() for q in ('maps', 'know') for p in (pathlib.Path.home() / '.pc' / q).glob('calc*')]; run('study', 'Calculator', show=80); k = pc.map_of('calculator'); its = k.get('items', {}); w = pc.window('calculator')
        print('   Copy learned:', 'copy' in its, len(its), 'commands; the Edit menu now:', next((below for word, below in H.menus(w['hwnd']) if word.split(chr(9))[0] == 'Edit'), None), flush=True); run('close', 'calculator', show=60); time.sleep(.8)

if 'keys' in want:
    was = pc.one_key
    def told(*a, **k): print(f'      {time.time() - T0:.2f} one_key', a[1:], k, flush=True); return was(*a, **k)
    pc.one_key = told; f = pathlib.Path('/tmp/keys.txt'); f.write_text('one\n')
    for i in range(12):
        print('== round', i); run('open', 'TextEdit', str(f), show=60); run('key', 'textedit', 'cmd+alt+shift+s', show=120); run('wait', 'textedit', 'Save As:', show=120); run('key', 'textedit', 'esc', show=60); run('close', 'textedit', show=60); time.sleep(.5)
        if i % 3 == 2: subprocess.run(['killall', 'TextEdit'], capture_output=True); time.sleep(1.5)
