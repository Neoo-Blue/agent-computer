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
        if s and k > 3: break
        if k == 7 and w:
            subprocess.run(['screencapture', '-x', f'pics/admin-{i + 1}.png'])
            try: [raw(e) for e in M.tops(w['hwnd'])[:1]]
            except Exception as e: print('      raw:', repr(e)[:200])
            print('      processes:', subprocess.run('ps -axo pid,user,%cpu,etime,comm | grep -i "activity mon" | grep -v grep', shell=True, capture_output=True, text=True).stdout.replace('\n', ' / ')[:400], flush=True)
        time.sleep(.7)
    print('   close', do('close', NAME), flush=True); time.sleep(2)
os._exit(0)
