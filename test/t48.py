"""Only a trial, only on a computer that is thrown away: "Group by" in the menu "Sort" of the File Explorer. How fast does its further menu come by a click and by being asked to unfold, when does a window that comes up break it for good, and what helps then?   MODE SECONDS"""
import contextlib, io, os, pathlib, random, shutil, subprocess, sys, tempfile, time
HOME = pathlib.Path.home(); sys.path.insert(0, str(HOME / '.pc' / 'app')); sys.stdout.reconfigure(encoding='utf-8'); import pc as m; H = m.H; E = m.E; U = H.U
mode, secs = sys.argv[1], float(sys.argv[2]); HERE = pathlib.Path(__file__).parent; W = 'pcfurther'; D = pathlib.Path(tempfile.mkdtemp()); f = D / W; f.mkdir(); [(f / f'f{i:03}.txt').write_text(str(i)) for i in range(12)]
up = subprocess.Popen([sys.executable, str(HERE / 'comes_up.py')], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True); up.stdout.readline(); v = h = pid = None; R = random.Random(7); T0 = time.time()
def open_():
    global v, h, pid
    was = {x['id'] for x in m.windows()}; os.startfile(f); end = time.time() + 12; v = None
    while not v and time.time() < end: time.sleep(.1); v = next((x for x in m.windows() if W in x['title'] and x['id'] not in was), None)
    time.sleep(1.2); pid = v['pid']; h = v['hwnd']; H.front(h)
def shut_():
    U.PostMessageW(h, 0x10, 0, 0); end = time.time() + 4
    while U.IsWindow(h) and time.time() < end: time.sleep(.05)
    time.sleep(.2)
def quiet(*a):
    with contextlib.redirect_stdout(io.StringIO()): return m.take(a[0], [v['id'], *a[1:]], 2)
def menus(): return [q for q in E.popups(pid) if not E.a_hint(q)]
def find(name): return next((c for q in E.popups(pid) for c in E.find(q, name) if c['role'] == 'menuitem' and c.get('bounds')), None)
def mid(c): b = c['bounds'] if c else {'x': 5, 'y': 5, 'width': 2, 'height': 2}; return int(b['x'] + b['width'] / 2), int(b['y'] + b['height'] / 2)
def told(name='Group by'): c = find(name); return c and next((q for q in c['states'] if q in ('collapsed', 'expanded')), '?')
def esc(n=2, gap=.35):
    for _ in range(n): H.press(H.front(h), 'escape'); time.sleep(gap)
def first(name='Sort'):
    for i in range(3):
        n = len(menus()); quiet('click', name); end = time.time() + 1.2
        while len(menus()) <= n and time.time() < end: time.sleep(.02)
        if len(menus()) > n: time.sleep(.45); return i + 1
    return 0
def ask(how, c):
    x, y = mid(c)
    if how == 'click': H.click(h, x, y)
    else: H.send(H.move(x, y)); time.sleep(.03); E.act(c['ref_id'], 'expand')
def further(how='click', secs=1.5):
    c = find('Group by')
    if not c: return None
    n = len(menus()); t = time.time(); ask(how, c)
    while time.time() - t < secs:
        if len(menus()) > n: return round(time.time() - t, 2)
        time.sleep(.008)
    return 0
def crash():
    r = subprocess.run(['wevtutil', 'qe', 'Application', "/q:*[System[(Level=1 or Level=2) and TimeCreated[timediff(@SystemTime) <= 1200000]]]", '/c:6', '/rd:true', '/f:text'], capture_output=True, encoding='utf-8', errors='replace').stdout
    return [l.strip() for l in r.splitlines() if 'xplorer' in l or 'ault' in l or 'xception' in l][:40]
try:
    if mode == 'speed':  # both ways one after the other, in one window and in new ones. Does what comes up take a click?
        out = {'click': [], 'expand': []}; took = {'click': [0, 0], 'expand': [0, 0]}
        while time.time() - T0 < secs:
            open_()
            for how in ('click', 'expand', 'click', 'expand'):
                first(); s = further(how); out[how].append(s); time.sleep(.45); c = find('Type'); both = len(menus())
                if s:
                    e = next((c for q in menus()[:1] for c in E.find(q, 'Date created') if c.get('bounds')), None); ok = bool(e)
                    if e: H.click(h, *mid(e)); time.sleep(.6); ok = not menus()
                    took[how][not ok] += 1
                esc(1) if menus() else None; esc(1) if menus() else None
            shut_()
        print('####', {k: (sorted(q), 'an entry in it took the click (yes, no)', took[k]) for k, q in out.items()})
    if mode == 'broken':  # a window comes up GAP after it: does the further menu ever come again
        GAPS = (0, .05, .1, .2, .3, .4, .55, .8); bad = {}
        while time.time() - T0 < secs:
            for how in ('click', 'expand'):
                gap = R.choice(GAPS); open_(); first(); c = find('Group by')
                if not c: shut_(); continue
                ask(how, c); time.sleep(gap); n = len(menus()); up.stdin.write('0 0.3\n'); up.stdin.flush(); up.stdout.readline(); up.stdout.readline(); time.sleep(.2); H.front(h); time.sleep(.3); left = len(menus()); esc(2) if left else None
                first(); t = told(); s = further('click'); esc(2); first(); s2 = further('expand'); esc(2); bad.setdefault((how, gap), []).append((bool(n > 1), t, bool(s), bool(s2))); print(f'{how:7} {gap:4} s: further menu open by then {n > 1}, left open {left}; next time it says {t}, by a click {s}, by asking {s2}', flush=True); shut_()
        print('####'); [print('   ', k, 'works afterwards', sum(q[2] for q in x), 'of', len(x), '| by asking', sum(q[3] for q in x)) for k, x in sorted(bad.items())]
    if mode == 'heal':
        def by_right():  # the menu of the empty place in the list
            r = E.box(h); H.click(h, r['x'] + r['width'] - 60, r['y'] + r['height'] - 70, 'right'); time.sleep(1); c = find('Group by'); return further('click') if c else [x.get('name') for q in menus() for x in E.tree(q, secs=.5) if x['role'] == 'menuitem'][:12]
        def new_one(keep):
            global v, h, pid
            old = h; keep or shut_(); open_(); first(); r = further('click'); esc(2); keep and U.PostMessageW(old, 0x10, 0, 0); return r
        while time.time() - T0 < secs:
            for what, way in (('the menu of the right button', by_right), ('a new window, the old one shut', lambda: new_one(False)), ('a new window beside the old one', lambda: new_one(True))):
                for _ in range(6):
                    open_(); first(); c = find('Group by'); ask('click', c); time.sleep(.1); up.stdin.write('0 0.3\n'); up.stdin.flush(); up.stdout.readline(); up.stdout.readline(); time.sleep(.2); H.front(h); time.sleep(.3); first(); s = further('click'); esc(2)
                    if s: shut_(); continue
                    break
                print(f'{what:34} broken before: {s == 0}; then: {way()}', flush=True); esc(1); shut_()
finally:
    up.stdin.close(); up.wait(9); print('crashed:', crash() or 'nothing'); shutil.rmtree(D, ignore_errors=True)
