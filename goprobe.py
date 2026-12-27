import os, subprocess, sys, time
os.environ['PC_ALONE'] = '1'
import pc; H = pc.H; E = pc.E; S = H.S
from PIL import Image
T0 = time.time()
def say(*a): print(f'{time.time() - T0:6.2f}', *a, flush=True)
def sh(*a, **k): r = subprocess.run(a, capture_output=True, text=True, **k); return (r.stdout + r.stderr).strip()
def pc_(*a):
    t = time.time()
    try: pc.main(list(a)); return f'ok {time.time() - t:.2f} s'
    except BaseException as e: return f'{type(e).__name__} {str(e)[:200]} {time.time() - t:.2f} s'
for d in ('a', 'b', 'c d'): os.makedirs('/tmp/go/' + d, exist_ok=True)
Image.new('RGB', (64, 40), (200, 60, 40)).save('/tmp/go/photo.png'); S.learn()
def who(e):
    if not isinstance(e, S.El): return e
    up = []; k = e
    for _ in range(9):
        k = k and S.get(k, 'AXParent')
        if not k: break
        if S.get(k, 'AXRole') in ('AXWindow', 'AXSheet'): up.append(f"{S.get(k, 'AXRole')}:{S.get(k, 'AXIdentifier')}:{S.get(k, 'AXTitle')}")
    return S.get(e, 'AXRole'), S.get(e, 'AXIdentifier'), str(S.text(e))[:60], up
def see():
    try: e, h = S.focused(); return who(e), h
    except Exception as x: return type(x).__name__, 0
def watch(secs, till=lambda s: False):
    was = None; end = time.time() + secs
    while time.time() < end:
        s = see()
        if s != was: say('    ', s); was = s
        if till(s): break
        time.sleep(.03)
    return was
def go(app, field, folder, how):
    sh('pbcopy', input='OLD CLIPBOARD'); w = pc.window(app); H.front(w['hwnd']); e = S.for_name()
    if not e:
        q, n = pc.locate(app, field, 2); E.act(n['ref_id'], 'focus'); time.sleep(.2); e = S.for_name()
    say(f'--- {app} {how} {folder}', who(e), 'window', w['hwnd'], 'front', S.front())
    if not e: return 'no field for a name'
    h = S.front(); H.press(h, 'cmd+shift+g'); s = watch(3, lambda s: s[1] and s[1] != h and s[0][0:1] and isinstance(s[0], tuple) and s[0][1] != 'saveAsNameTextField'); g = S.focused(); time.sleep(.05)
    if how == 'set': r = S.act(g[0], 'set', folder); say('     set:', r, repr(S.text(g[0])))
    elif how == 'paste': H.press(g[1], 'cmd+a'); r = H.paste(g[1], folder, lambda: S.text(g[0]) == folder); say('     pasted:', r, repr(S.text(g[0]))); time.sleep(.2)
    H.press(g[1], 'return'); t = time.time(); end = t + 4
    while time.time() < end and not (not S.there(g[1]) and S.saves_in(e, folder)): time.sleep(.03)
    ok = not S.there(g[1]) and S.saves_in(e, folder); say('     ', 'ARRIVED' if ok else 'NOT THERE', f'{time.time() - t:.2f} s; the window is there: {S.there(g[1])}', 'now', see())
    if S.there(g[1]): H.press(g[1], 'escape'); time.sleep(.4)
    return ok
FOLD = ['/tmp/go/a', '/tmp/go/a', '/tmp/go/b', '/tmp/go/c d', '/tmp/go/c d', '/tmp/go/a']
open('/tmp/go/n.txt', 'w').write('x\n')
for app, name, f, keys, field in (('preview', 'Preview', '/tmp/go/photo.png', ['click', 'preview', 'File > Export...'], 'Export As:'), ('textedit', 'TextEdit', '/tmp/go/n.txt', ['key', 'textedit', 'cmd+alt+shift+s'], 'Save As:')):
    sh('open', '-a', name, f); time.sleep(3.5); say(name, pc_(*keys), pc_('wait', app, field, '5')); tally = {}
    if app == 'preview': say('format', pc_('type', 'preview', 'JPEG', 'Format:'))
    for how in ('set', 'paste', 'set', 'paste'):
        for folder in FOLD:
            try: r = go(app, field, folder, how)
            except BaseException as x: r = f'{type(x).__name__} {str(x)[:160]}'; say('     ', r)
            tally.setdefault(how, []).append(r)
    for how, r in tally.items(): say(f'SUM {app} {how}: {sum(x is True for x in r)} of {len(r)}', [x for x in r if x is not True])
    r = []
    for i in range(10): sh('pbcopy', input='OLD CLIPBOARD'); r.append(pc_('type', app, f'{FOLD[i % 6]}/small{i}', field)); say('pc type', r[-1])
    say(f'SUM {app} pc type: {sum(x.startswith("ok") for x in r)} of {len(r)}'); say(pc_('key', app, 'escape'))
