# the Finder's list has jumped: from when on does it take a click on a file, and what helps
import os, pathlib, shutil, subprocess, sys, time
os.environ['PC_ALONE'] = '1'
import pc; H = pc.H; E = pc.E; S = H.S
d = pathlib.Path('/tmp/md') / f'jump{os.getpid()}'; (d / 'box').mkdir(parents=True); [(d / f'f{i:03}.txt').write_text(str(i)) for i in range(300)]; pc.main(['open', str(d)]); time.sleep(1.5)
w = pc.window(d.name); h = w['hwnd']; o = w['bounds']; mid = (o['x'] + 540, o['y'] + 240)
def tree(): return E.tree(h, full=True)
def files(t): return [n for n in t if (n['name'] or '').startswith('f') and n['role'] == 'option' and o['y'] + 60 <= n['bounds']['y'] < o['y'] + o['height'] - 70]
def chosen(): return [n['name'] for n in tree() if n['role'] == 'option' and 'selected' in n['states']]
bar = max((n for n in tree() if n['role'] == 'scrollbar'), key=lambda b: b['bounds']['x']); H.front(h)
def one(how, T, way, value, wiggle=False, after=.6):
    if way == 'set': E.act(bar['ref_id'], 'set', repr(value))
    elif way == 'wheel': H.wheel(h, *mid, value)
    t0 = time.time(); time.sleep(T)
    if wiggle: S.send([('move', mid[0] - 30, mid[1]), ('move', mid[0] - 28, mid[1] + 2)]); time.sleep(.05)
    f = files(tree()); n = min(f, key=lambda n: abs(n['bounds']['x'] - mid[0]) + abs(n['bounds']['y'] - mid[1])); b = n['bounds']; x, y = b['x'] + 32, b['y'] + 32; hit = E.hits(n['ref_id'], x, y); at = E.at(x, y); t1 = time.time() - t0
    if how == 'click': H.click(h, x, y)
    elif how == 'slow click': S.send([('move', x, y)]); time.sleep(.05); S.send([('button', 'left', True)]); time.sleep(.05); S.send([('button', 'left', False)])
    elif how == 'select': 
        try: E.act(n['ref_id'], 'select')
        except Exception as q: print('   select refused:', str(q)[:100])
    time.sleep(after); c = chosen(); print(f'{"ok " if c == [n["name"]] else "BAD"} {way} {value}, {T:.1f} s more{", wiggle" if wiggle else ""}: {how} {n["name"]} {t1:.2f} s after it; hits {hit}, there lies {at and (at["role"], at["name"])}; chosen {c}', flush=True); return c == [n['name']]
k = 0; vals = (.2, .7, .35, .85, .1, .55)
for T in (0, .2, .5, 1.0, 2.0):
    for _ in range(3): one('click', T, 'set', vals[k % 6]); k += 1
for T in (0, .3):
    for _ in range(3): one('click', T, 'set', vals[k % 6], wiggle=True); k += 1
for _ in range(3): one('slow click', 0, 'set', vals[k % 6]); k += 1
for _ in range(3): one('select', 0, 'set', vals[k % 6]); k += 1
for T in (0, .5):
    for v in (-10, 10, -14): one('click', T, 'wheel', v)
print('twice in the same place, without a jump'); one('click', 0, 'none', 0); one('click', 0, 'none', 0)
print('a jump, a click, and a second one')
for _ in range(4):
    if not one('click', 0, 'set', vals[k % 6]): one('click', 0, 'none', 0)
    k += 1
pc.main(['close', d.name])
