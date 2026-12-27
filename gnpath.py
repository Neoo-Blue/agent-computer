# a whole path, typed into the window of GNOME's Files by the old commands (type, key return), without a word on which field is meant
import contextlib, io, os, pathlib, shutil, subprocess, sys, time
sys.path.insert(0, '/src'); os.environ['PC_ALONE'] = '1'
import pc; H = pc.H; E = pc.E; S = H.S; APP = 'gnome-text-editor'; bad = []
out = lambda *a, **k: print(*a, file=sys.__stdout__, flush=True, **k)
def quiet(*a):
    f = io.StringIO(); t = time.time()
    with contextlib.redirect_stdout(f):
        try: pc.main(list(a))
        except BaseException as x: print(type(x).__name__, str(x)[:600])
    return f'{time.time() - t:.2f} s ' + f.getvalue().replace('\n', ' / ')[:300]
def until(f, secs=4):
    end = time.time() + secs
    while time.time() < end:
        try:
            if f(): return True
        except (OSError, StopIteration): pass
        time.sleep(.05)
    return False
def check(what, ok, *more):
    out('ok  ' if ok else 'BAD ', what, *([] if ok else more)); ok or bad.append(what)
    if not ok:
        r = quiet('shot'); f = r.split(' s ')[1].split(' / ')[0]; os.path.exists(f) and shutil.copy(f, f'/tmp/pics/path{len(bad)}.png'); out('     windows', [(w['app_name'], w['title'], w['cls']) for w in pc.windows()])
        g = E.focused() or {}; out('     cursor', g.get('role'), g.get('name'), g.get('value')); [quiet('key', APP, 'escape') for _ in range(2)]
titles = lambda: [w['title'] for w in pc.windows() if pc.short(w) == 'texteditor' or 'ext' in w['app_name']]
O = pathlib.Path('/tmp/gp/out'); shutil.rmtree('/tmp/gp', True); O.mkdir(parents=True); (O / 'Ünter deep').mkdir(); (O / 'there.txt').write_text('old\n'); (O / 'other.txt').write_text('an old one\n'); (O / 'Ünter deep' / 'far.txt').write_text('far\n'); home = pathlib.Path.home()
def save(f, text, over=False):
    a = quiet('key', APP, 'ctrl+shift+s'); b = quiet('type', APP, str(f)); g = E.focused() or {}; c = quiet('key', APP, 'return'); f = pathlib.Path(str(f)).expanduser()
    if over: until(lambda: any(n['name'] == 'Replace' and n['role'] == 'button' and n['depth'] > 0 for w in pc.windows() for n in E.tree(w['hwnd']))); time.sleep(.3); d = quiet('click', APP, 'Replace'); c += ' | ' + d
    check(f'saved as {f}', until(lambda: f.read_text().strip() == text), a, '|', b, '|', c, '| the cursor was in', g.get('role'), g.get('value')); out('       ', b[:90], '|', c[:160])
def open_(f, name):
    a = quiet('key', APP, 'ctrl+o'); time.sleep(.6); b = quiet('type', APP, str(f)); c = quiet('key', APP, 'return'); check(f'opened {f}', until(lambda: any(name in t for t in titles())), a, '|', b, '|', c, titles()); out('       ', b[:90], '|', c[:160])
for view in ('icon-view', 'list-view'):
    out('#####', view); subprocess.run(['gsettings', 'set', 'org.gnome.nautilus.preferences', 'default-folder-viewer', view]); v = view[0]
    out(quiet('open', APP)[:120]); quiet('key', APP, 'ctrl+n'); time.sleep(.4); out(quiet('type', APP, 'Good morning')[:100])
    save(O / f'{v} new.txt', 'Good morning'); save(O / f'{v} second.txt', 'Good morning'); save(O / 'Ünter deep' / f'{v} Grüße.txt', 'Good morning'); save(f'~/{v}-home.txt', 'Good morning'); save(O / 'there.txt', 'Good morning', True); (O / 'there.txt').write_text('old\n')
    quiet('key', APP, 'ctrl+shift+s'); r = quiet('type', APP, '/no/such/folder/x.txt'); portal = any('nautilus' in w['app_name'] for w in pc.windows()); check('of a folder that is not there it is said', 'there is no folder' in r or not portal, r); quiet('key', APP, 'escape'); time.sleep(.5)
    open_(O / 'other.txt', 'other.txt'); open_(O / 'Ünter deep' / 'far.txt', 'far.txt'); r = quiet('save', APP, str(O / f'{v} by save.txt')); check('pc save', until(lambda: (O / f'{v} by save.txt').read_text().strip() == 'far'), r); out('       ', r)
    for _ in range(3): quiet('key', APP, 'ctrl+w'); time.sleep(.3)
def steps(text):  # pc do: all at once, nobody waits for a window in between
    kept, sys.stdin = sys.stdin, io.StringIO(text)
    try: return quiet('do')
    finally: sys.stdin = kept
out('##### the first save window of a session: what shows it has to be started first' if portal else '##### several steps at once')
for i in range(6):
    if portal and i < 4: [subprocess.run(['pkill', '-f', n]) for n in ('xdg-desktop-portal', 'nautilus')]; time.sleep(.5)
    quiet('key', APP, 'ctrl+n'); time.sleep(.4); quiet('type', APP, f'Cold {i}'); f = O / f'cold {i}.txt'
    r = steps(f'key {APP} ctrl+shift+s\ntype {APP} "{f}"\nkey {APP} return\n'); check(f'saved by three steps in one go: {f.name}', until(lambda: f.read_text().strip() == f'Cold {i}', 5), r); out('       ', r[:200])
out(f'\nBAD {len(bad)}: {bad}' if bad else '\nall right')
