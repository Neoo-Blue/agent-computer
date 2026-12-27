# the Mac's own window for choosing a file to open: what it tells, and whether pc's way with a whole path chooses the right file
import os, subprocess, sys, time
os.environ['PC_ALONE'] = '1'
import pc; H = pc.H; E = pc.E; S = H.S
T0 = time.time(); bad = []
def say(*a): print(f'{time.time() - T0:6.2f}', *a, flush=True)
os.makedirs('/tmp/op/deep er', exist_ok=True); S.learn()
for n in ('one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight'): open(f'/tmp/op/{n}.txt', 'w').write(n + '\n'); open(f'/tmp/op/deep er/{n}.txt', 'w').write(n + ' deep\n')
def who(e): return isinstance(e, S.El) and (S.got(e, 'AXRole'), S.got(e, 'AXIdentifier'), str(S.got(e, 'AXValue'))[:60]) or e
def panel_of(h):
    try: return next((S.got(t, 'AXIdentifier') for t in S.tops(h, 1)), None)
    except Exception as x: return type(x).__name__
def inside(h):  # the button, and all that is chosen anywhere
    left, on, here = [t for t in S.tops(h, 1)][:1], None, []
    for e in left:
        try: v = S.several(e, ('AXRole', 'AXIdentifier', 'AXSelectedRows', 'AXSelectedChildren', 'AXChildren', 'AXEnabled', 'AXTitle')) or (None,) * 7
        except TimeoutError: continue
        if v[1] == 'OKButton': on = (v[6], v[5])
        if v[2] or v[3]: here.append((v[0], v[1], [S.first_words(k)[:20] for k in (v[2] or v[3])[:3]]))
        if v[0] not in ('AXRow', 'AXCell') and len(left) < 600: left += v[4] or ()
    return on, here, len(left)
def see(h, deep=True):
    try: e, f = S.focused(); e = who(e)
    except Exception as x: e, f = type(x).__name__, 0
    return e, 'front', f, inside(h) if deep and S.there(h) else 'gone', S.opening(h, 'three.txt') if S.there(h) else None
def watch(h, secs):
    was = None; end = time.time() + secs
    while time.time() < end:
        if (s := see(h)) != was: say('    ', s); was = s
        time.sleep(.03)
def panel(app):
    w = pc.window(app); H.press(H.front(w['hwnd']), 'cmd+o'); end = time.time() + 8
    while time.time() < end:
        h = S.front(); s = S.win(h)
        if s and panel_of(h) == 'open-panel': return h
        time.sleep(.03)
    say('no panel', see(w['hwnd'], False), panel_of(S.front())); return None
titles = lambda p: [s.title for s in S.stack() if s.pid == p]
def go(app, path, key=None, raw=False):
    t0 = time.time(); h = panel(app); p = pc.window(app)['pid']
    if not h: bad.append(path); return
    say(f'=== {app} {path}: the window came after {time.time() - t0:.2f} s', S.win(h).kind, S.win(h).title, 'owner', S.win(h).owner)
    if key: H.press(h, key); time.sleep(.6)
    if raw:
        say('at first', see(h)); say('tree', [(n['role'], (n['name'] or '')[:18], n['states'][:3]) for n in E.tree(h)][:70]); H.press(h, 'cmd+shift+g'); end = time.time() + 3; e = g = None
        while time.time() < end:
            e, g = S.focused()
            if e and g != h: break
            time.sleep(.03)
        say('field', who(e), 'window', g, panel_of(g), 'panel', h); say('set', S.act(e, 'set', path), who(e)); H.press(g, 'return'); say('return'); watch(h, 2.5)
    else:
        t1 = time.time()
        try: say('insert', H.insert(h, path), f'{time.time() - t1:.2f} s'); say('now', see(h))
        except BaseException as x: say(type(x).__name__, str(x)[:300], f'{time.time() - t1:.2f} s'); watch(h, 1.0)
    H.press(h, 'return'); t1 = time.time(); name = os.path.basename(path)
    while time.time() - t1 < 5 and not any(name.split('.')[0] in t for t in titles(p)): time.sleep(.03)
    ok = any(name.split('.')[0] in t for t in titles(p)) and not S.there(h); say('ok  ' if ok else 'BAD ', path, f'open {time.time() - t1:.2f} s after return', titles(p)); ok or bad.append((app, path))
    for _ in range(3):
        if S.there(h): H.press(h, 'escape'); time.sleep(.6)
    w = pc.window(app); H.press(H.front(w['hwnd']), 'cmd+w'); time.sleep(.5)
subprocess.run(['open', '-a', 'TextEdit', '/tmp/op/one.txt']); time.sleep(4)
w = pc.window('textedit'); say('found', [(n['role'], n['name'], n['bounds'], bool(n['ref_id'])) for n in E.find(w['hwnd'], 'File')])
go('textedit', '/tmp/op/three.txt', raw=True); subprocess.run(['open', '-a', 'TextEdit', '/tmp/op/one.txt']); time.sleep(1)
for path, key in (('/tmp/op/three.txt', None), ('/tmp/op/deep er/four.txt', None), ('/tmp/op/five.txt', 'cmd+1'), ('/tmp/op/deep er/six.txt', None), ('/tmp/op/two.txt', 'cmd+3'), ('/tmp/op/deep er/seven.txt', None), ('/tmp/op/eight.txt', 'cmd+2')): go('textedit', path, key); subprocess.run(['open', '-a', 'TextEdit', '/tmp/op/one.txt']); time.sleep(.6)
h = panel('textedit')
if h:
    try: say('BAD ', H.insert(h, '/tmp/op/none.txt'))
    except BaseException as x: say('ok  ' if 'there is no' in str(x) else 'BAD ', str(x)[:200])
    for _ in range(3):
        if S.there(h): H.press(h, 'escape'); time.sleep(.6)
print(f'BAD {len(bad)}: {bad}' if bad else 'all of them opened')
