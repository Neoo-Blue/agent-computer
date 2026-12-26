import os, subprocess, sys, time
os.environ['PC_ALONE'] = '1'
import pc; H = pc.H; E = pc.E; S = H.S
T0 = time.time()
def say(*a): print(f'{time.time() - T0:6.2f}', *a, flush=True)
def sh(*a, **k): r = subprocess.run(a, capture_output=True, text=True, **k); return (r.stdout + r.stderr).strip()
os.makedirs('/tmp/op/deep er', exist_ok=True); S.learn()
for n in ('one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight'): open(f'/tmp/op/{n}.txt', 'w').write(n + '\n'); open(f'/tmp/op/deep er/{n}.txt', 'w').write(n + ' deep\n')
def who(e): return isinstance(e, S.El) and (S.get(e, 'AXRole'), S.get(e, 'AXIdentifier'), str(S.text(e))[:60]) or e
def button(h):
    try: w = S.tops(h, 1)[0]; b = S.get(w, 'AXDefaultButton'); return b and (S.get(b, 'AXTitle'), S.get(b, 'AXEnabled'), S.get(b, 'AXIdentifier')), S.get(w, 'AXIdentifier'), S.get(w, 'AXSubrole')
    except Exception as x: return type(x).__name__
def see(h):
    try: e, f = S.focused(); e = who(e)
    except Exception as x: e, f = type(x).__name__, 0
    return e, 'front', f, button(h), [(s.h, s.kind, s.title[:24], s.modal) for s in S.stack() if s.pid == S.win(h).pid] if S.win(h) else 'gone'
def watch(h, secs):
    was = None; end = time.time() + secs
    while time.time() < end:
        if (s := see(h)) != was: say('    ', s); was = s
        time.sleep(.03)
def panel(app):
    w = pc.window(app); H.press(H.front(w['hwnd']), 'cmd+o'); end = time.time() + 5; had = {w['hwnd']}
    while time.time() < end:
        s = S.win(S.front())
        if s and s.kind == 'dialog': time.sleep(.3); return s.h
        time.sleep(.03)
    say('no panel', see(w['hwnd'])); return None
sh('open', '-a', 'TextEdit', '/tmp/op/one.txt'); time.sleep(4)
w = pc.window('textedit'); t = E.tree(w['hwnd']); say('bar', [(n['role'], n['name'], n['bounds'], n['states']) for n in t if n['role'] in ('menu', 'menubar')][:6]); say('found', [(n['role'], n['name'], n['bounds'], bool(n['ref_id'])) for n in E.find(w['hwnd'], 'File')])
say('=== signs as they are typed now'); h = panel('textedit')
if h:
    say('panel', see(h))
    try: H.signs(h, '/tmp/op/two.txt')
    except BaseException as x: say(type(x).__name__, str(x)[:200])
    watch(h, 1.5); H.press(h, 'return'); say('return'); watch(h, 3); say('titles', [s.title for s in S.stack() if s.pid == w['pid']])
    for _ in range(3):
        if S.there(h): H.press(h, 'escape'); time.sleep(.6)
for path in ('/tmp/op/three.txt', '/tmp/op/deep er/four.txt', '/tmp/op/deep er/five.txt', '/tmp/op/six.txt'):
    say('=== the folder window, the path set', path); h = panel('textedit')
    if not h: continue
    say('panel', see(h)); H.press(h, 'cmd+shift+g'); end = time.time() + 2; e = None
    while time.time() < end:
        e, g = S.focused()
        if e and g != h: break
        time.sleep(.03)
    say('field', who(e), 'window', g, 'panel', h); say('set', S.act(e, 'set', path), who(e)); watch(h, .4); H.press(g, 'return'); say('return'); watch(h, 2.5 if 'five' not in path else .0)
    if S.there(h): H.press(h, 'return'); say('return again')
    watch(h, 2.5); say('titles', [s.title for s in S.stack() if s.pid == w['pid']])
    for _ in range(3):
        if S.there(h): H.press(h, 'escape'); time.sleep(.6)
