"""Which way of opening a menu inside a menu of GTK 3 holds on GNOME (Wayland), also with a busy machine? subways.py CODE SECONDS BUSY. The program's own talk with the desktop is written down (WAYLAND_DEBUG) and shown for the first wrong ones"""
import sys, os, time, subprocess, collections, json, re
CODE, SECS, BUSY = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); sys.path[:0] = [CODE, f'{CODE}/test']; os.environ['PC_ALONE'] = '1'
import pc, basics as B, pc_gnome as D
H, E, S = pc.H, pc.E, pc.H.S; LOG = '/tmp/wl.txt'; real = subprocess.Popen
def Popen(a, **k):
    if 'window_gtk' in str(a): k = {**k, 'stderr': open(LOG, 'wb'), 'env': {**os.environ, 'WAYLAND_DEBUG': '1'}}
    return real(a, **k)
subprocess.Popen = Popen; p = B.begin(); subprocess.Popen = real; r = next(w for w in pc.windows() if 'Basics' in w['title']); h = r['hwnd']; H.front(h)
mid = lambda n: (n['bounds']['x'] + n['bounds']['width'] // 2, n['bounds']['y'] + n['bounds']['height'] // 2)
kinds = lambda: [s.kind for s in S.stack() if s.kind == 'menu']
def raw(*its): D.ask('Send', 's', json.dumps([(e[0], S.BUTTON[e[1]], int(e[2])) if e[0] == 'button' else (e[0], int(e[1]), int(e[2])) for e in its]))
def entry(name, secs=1.5):
    end = time.time() + secs
    while time.time() < end:
        for q in E.popups(r['pid']):
            try: n = next((n for n in E.tree(q, secs=1.0) if n.get('name') == name and (n.get('bounds') or {}).get('width')), None)
            except Exception: n = None
            if n: return mid(n)
        time.sleep(.02)
def shown(n, secs):
    t = time.monotonic()
    while time.monotonic() < t + secs:
        if len(kinds()) >= n: return round(time.monotonic() - t, 2)
        time.sleep(.01)
def shut():
    for _ in range(6):
        if not kinds(): return
        H.press(h, 'escape'); time.sleep(.12)
exp = None
for _ in range(5):
    time.sleep(1); file = mid(next(n for e, n in H.bar(h) if n.get('name') == 'File')); H.click(h, *file); shown(1, 3); exp = entry('Export'); print('File', file, 'Export', exp, 'menus', kinds()); shut()
    if exp: break
down, up = ('button', 'left', 1), ('button', 'left', 0); there = ('move', *(exp or (0, 0)))
def now(): raw(there, down, up)
def rest(): raw(there); return shown(2, 1.5)
def rest3(): raw(there); time.sleep(.3); raw(down, up)
def until(): raw(there); t = shown(2, 1.5); raw(down, up); return t
def held(): raw(there); raw(down); time.sleep(.08); raw(up)
def held3(): raw(there, down); time.sleep(.3); raw(up)
def twice(): raw(there); time.sleep(.03); raw(down, up)
load = [real([sys.executable, '-c', 'while True: pass']) for _ in range(BUSY)]; out = collections.defaultdict(list); told = 0; t00 = time.time(); lost = 0
while time.time() - t00 < SECS:
    for way in (now, rest, rest3, until, held, held3, twice):
        shut(); H.click(h, *file)
        if shown(1, 3) is None: lost += 1; continue
        time.sleep(max(0, D.DOWN[0] + 1.0 - time.monotonic())); pos = os.path.getsize(LOG); t = way(); time.sleep(.8); m = len(kinds()); out[way.__name__].append((m, t))
        if m < 2 and told < 4:
            told += 1; print(f'## {way.__name__}: {m} menus open afterwards')
            with open(LOG, 'rb') as f: f.seek(pos); lines = f.read().decode('utf-8', 'replace').splitlines()
            print('\n'.join('   ' + l.strip()[:190] for l in [l for l in lines if re.search(r'popup|grab|button|pointer.*(enter|leave)|keyboard.*(enter|leave)|\.destroy|get_toplevel|activated|error', l) and 'wl_buffer' not in l and 'callback' not in l and 'region' not in l][:46]), flush=True)
for w, v in out.items(): ts = sorted(t for m, t in v if t is not None); print(f'{w}: {sum(m >= 2 for m, t in v)} of {len(v)} open; menus {dict(collections.Counter(m for m, t in v))}', f'; came by itself in the middle after {ts[len(ts) // 2]} s, at the latest {ts[-1]} s, not at all {sum(t is None for m, t in v)}' if ts else '', flush=True)
print(f'busy {BUSY}, "File" did not open {lost} times'); [q.kill() for q in load]; p.kill(); os._exit(0)
