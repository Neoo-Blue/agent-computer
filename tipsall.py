# is what a program tells of a control what its little window shows, and how long does each way take? On every system.   tipsall.py CODE "PROGRAM[|FILE]" [N] [WINDOW]
import os, re, sys, time
CODE, APP, N = sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 4
sys.path.insert(0, CODE); os.environ['PC_ALONE'] = '1'; import pc; H, E, S = pc.H, pc.E, pc.H.S
print('#### explanations of', APP); print('   ', pc.step(['open', *APP.split('|')])[0][:120].replace('\n', ' | ')); time.sleep(.7); w = pc.window(sys.argv[4] if len(sys.argv) > 4 else os.path.basename(APP.split('|')[0]).lower()); b0 = w['bounds']; print('    window', w['title'][:60], '| kit', getattr(S, 'kit', lambda h: '-')(w['hwnd']))
seen = lambda n: n.get('ref_id') and n['bounds']['width'] and 'offscreen' not in n['states'] and b0['x'] <= n['bounds']['x'] + n['bounds']['width'] / 2 < b0['x'] + b0['width'] and b0['y'] <= n['bounds']['y'] + n['bounds']['height'] / 2 < b0['y'] + b0['height']
ns = [n for n in pc.tree(w) if seen(n) and n['role'] in ('button', 'switch', 'textfield', 'combobox', 'checkbox', 'incrementor', 'menubutton', 'radiobutton', 'slider', 'tab', 'link')]
t = time.time(); ds = [E.explains(n['ref_id']) for n in ns]; print(f'    {len(ns)} controls, {sum(1 for d in ds if d)} tell an explanation, all asked in {1000 * (time.time() - t):.0f} ms')
real = S.explains; plain = lambda t: sorted(re.findall(r'\w+', t.lower())); says = lambda x: (re.search(r'it says: "(.*)"$', x, re.S) or ['', ''])[1]
its = [(n, d) for n, d in zip(ns, ds) if d]; no = [(n, d) for n, d in zip(ns, ds) if not d]; some = its[::max(1, len(its) // N)][:N] + no[::max(1, len(no) // 2)][:2]
for n, d in some:
    b = n['bounds']; q = f"{int(b['x'] + b['width'] / 2 - b0['x'])},{int(b['y'] + b['height'] / 2 - b0['y'])}"; r = []
    for f in (real, lambda e: ''):
        S.explains = f; t = time.time()
        try: x = pc.hovered(str(w['id']), q, '3')
        except Exception as e: x = repr(e)[:200]
        r.append((x, time.time() - t)); S.explains = real; H.glide(int(b0['x'] + b0['width'] / 2), int(b0['y'] + b0['height'] * .6), .1); time.sleep(.7)
    a, c = says(r[0][0]), says(r[1][0])
    print('   ', 'SAME ' if a and plain(a) == plain(c) else 'told, not shown' if a and not c else 'SHOWN, NOT TOLD' if c and not a else 'neither' if not a else 'DIFFERENT', f'{r[0][1]:.2f} s, by its window {r[1][1]:.2f} s |', n['role'], repr(str(n['name'])[:26]), '| told', repr(a[:120]), '| shown', repr(c[:120]) if a != c else '=')
os._exit(0)
