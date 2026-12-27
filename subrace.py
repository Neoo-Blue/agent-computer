"""When does a menu inside a menu of GTK 3 stay shut on GNOME (Wayland)? subrace.py CODE ROUNDS: 'File' is pressed, D seconds later the pointer goes to 'Export', and .52 s after the first press the button goes down there. Does 'As picture' come?"""
import sys, os, time, collections
CODE = sys.argv[1]; N = int(sys.argv[2]); sys.path[:0] = [CODE, f'{CODE}/test']; os.environ['PC_ALONE'] = '1'
import pc, basics as B
H, E, S = pc.H, pc.E, pc.H.S; p = B.begin(); r = next(w for w in pc.windows() if 'Basics' in w['title']); h = r['hwnd']; H.front(h)
mid = lambda n: (n['bounds']['x'] + n['bounds']['width'] // 2, n['bounds']['y'] + n['bounds']['height'] // 2)
def entry(name, secs=1.5):
    end = time.time() + secs
    while time.time() < end:
        for q in E.popups(r['pid']):
            try: n = next((n for n in E.tree(q, secs=1.0) if n.get('name') == name and (n.get('bounds') or {}).get('width')), None)
            except Exception: n = None
            if n: return mid(n)
        time.sleep(.02)
file = mid(next(n for e, n in H.bar(h) if n.get('name') == 'File')); G = H.S; ask = getattr(G, 'ask', None); import json
import importlib; D = importlib.import_module('pc_gnome') if 'gnome' in os.environ.get('XDG_CURRENT_DESKTOP', '').lower() and os.environ.get('XDG_SESSION_TYPE') == 'wayland' else None
def raw(*its):   # past the waiting that pc itself does
    if D: D.ask('Send', 's', json.dumps([(e[0], S.BUTTON[e[1]], int(e[2])) if e[0] == 'button' else (e[0], int(e[1]), int(e[2])) for e in its]))
    else: S.send([(*e, 1) if e[0] == 'button' else e for e in its])
kinds = lambda: [s.kind for s in S.stack() if s.kind == 'menu']
raw(('move', *file), ('button', 'left', 1), ('button', 'left', 0)); time.sleep(.6); exp = entry('Export'); print('File', file, 'Export', exp, 'menus', kinds()); H.press(h, 'escape'); time.sleep(.3)
out = collections.defaultdict(list); odd = []; t00 = time.time()
for i in range(N):
    for d in [x / 100 for x in range(4, 52, 3)] + [.29, .3, .31, None]:   # None: move and press in one
        if time.time() - t00 > 250: break
        raw(('move', *file), ('button', 'left', 1), ('button', 'left', 0)); t0 = time.monotonic(); first = kinds() if d is None else []
        if d is not None: time.sleep(max(0, t0 + d - time.monotonic())); raw(('move', *exp))
        time.sleep(max(0, t0 + .52 - time.monotonic())); at = time.monotonic() - t0; raw(('move', *exp), ('button', 'left', 1), ('button', 'left', 0)); time.sleep(.45); m = len(kinds()); ok = m >= 2 and bool(entry('As picture', .3)); out[d].append(ok)
        if not ok: odd.append((d, round(at, 3), m))
        for _ in range(3):
            if not kinds(): break
            H.press(h, 'escape'); time.sleep(.06)
        time.sleep(.1)
for d, v in out.items(): print(f'pointer there after {d}: {sum(v)} of {len(v)} came', '' if all(v) else '  <-----')
print('not come:', odd[:40]); p.kill(); os._exit(0)
