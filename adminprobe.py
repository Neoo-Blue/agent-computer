"""Activity Monitor as an administrator, started again and again: what does its window tell, and when? adminprobe.py ROUNDS"""
import collections, os, subprocess, sys, time
os.environ['PC_ALONE'] = '1'; sys.path.insert(0, os.getcwd())
import pc
E, M = pc.E, pc.H.S; NAME = 'activity monitor'
def do(*a):
    t = time.time()
    try: r = pc.step([*a]); r = r[0] if isinstance(r, tuple) else r
    except (Exception, SystemExit) as e: r = repr(e)
    return f'{time.time() - t:.1f} s: ' + str(r)[:260].replace('\n', ' / ')
def raw(e, d=0):
    v = [M.got(e, x) for x in ('AXRole', 'AXSubrole', 'AXIdentifier', 'AXTitle', 'AXDescription')]; k = M.got(e, 'AXChildren') or []; print('      ' + '  ' * d, *[x for x in v if x], f'({len(k)})', flush=True)
    for c in k[:14] if d < 3 else (): raw(c, d + 1)
def where(e, name, way=()):  # how deep it lies
    if (M.got(e, 'AXSubrole') == name or name in (M.got(e, 'AXDescription'), M.got(e, 'AXTitle'))) and way: return way
    for c in (M.got(e, 'AXChildren') or [])[:14] if len(way) < 7 else ():
        if r := where(c, name, (*way, str(M.got(c, 'AXRole'))[2:])): return r
def compared(h):  # both ways, one after the other in the same state
    out = []
    for some, name in ((300, 'by cells'), (10 ** 6, 'by rows'), (300, 'by cells'), (10 ** 6, 'by rows')):
        M.SOME = some; t = time.time()
        try: ns = E.tree(h); s = f'{len(ns)} parts, cut: {ns.cut}, Search {any(n["name"] == "Search" for n in ns)}, CPU {any(n["name"] == "CPU" for n in ns)}, rows {sum(n["role"] == "treeitem" for n in ns)}'
        except Exception as e: s = repr(e)[:80]
        out.append(f'{name}: {time.time() - t:.2f} s, {s}')
    M.SOME = 300; return out
print('as this person:', do('open', 'Activity Monitor'), '|', do('close', NAME), flush=True); time.sleep(2)
for i in range(int(sys.argv[1])):
    t0 = time.time(); print(f'#### round {i + 1}:', do('open', 'Activity Monitor', 'admin'), flush=True); seen = ''; told = 0
    for k in range(16):
        t = time.time(); w = next((v for v in pc.windows() if pc.short(v) == NAME), None); s = False
        if not w: line = 'no window'
        else:
            try: ns = E.tree(w['hwnd']); s = any(n['name'] == 'Search' for n in ns); line = f'{"SEARCH" if s else "no Search"} {dict(collections.Counter(n["role"] for n in ns))} {[n["name"] for n in ns if n["role"] in ("button", "radiobutton", "textfield", "menubutton")][:12]}'
            except Exception as e: line = 'not told: ' + repr(e)[:200]
        print(f'   {t - t0:5.1f} s, read in {time.time() - t:.2f}: ' + ('the same' if line == seen else line) + (f' | {"in front" if M.front() == w["hwnd"] else "NOT in front"}, answers {M.answers(w["hwnd"], .5)}, {w["bounds"]}' if w else ''), flush=True); seen = line
        if w and k == 2: print('      ' + '\n      '.join(compared(w['hwnd'])), '\n      search field:', next((where(e, 'AXSearchField') for e in M.tops(w['hwnd'])[:1]), None), '| rows', next((where(e, 'AXOutlineRow') for e in M.tops(w['hwnd'])[:1]), None), flush=True)
        if s and k > 5: break
        if k == 7 and w:
            subprocess.run(['screencapture', '-x', f'pics/admin-{i + 1}.png'])
            try: [raw(e) for e in M.tops(w['hwnd'])[:1]]
            except Exception as e: print('      raw:', repr(e)[:200])
            print('      processes:', subprocess.run('ps -axo pid,user,%cpu,etime,comm | grep -i "activity mon" | grep -v grep', shell=True, capture_output=True, text=True).stdout.replace('\n', ' / ')[:400], flush=True)
        time.sleep(.7)
    print('   close', do('close', NAME), flush=True); time.sleep(2)
os._exit(0)
