# what the panel of Plasma tells of itself: its windows, what lies at the top of plasmashell's own list, and which of these pc takes for the panel
import os, sys, time
sys.path.insert(0, '/src'); os.environ['PC_ALONE'] = '1'
import pc
H, E = pc.H, pc.E; S = H.S; G = sys.modules.get('pc_gnome')
for turn in range(2):
    t0 = time.time(); mine = [v for v in S.stack() if v.app == 'plasmashell' or v.kind in ('dock', 'desktop')]
    for v in mine: print('window', v.h, v.kind, repr(v.title), v.app, v.pid, v.box, 'tops', S.tops(v.h), 'shift', S.shift(v.h))
    for pid in {v.pid for v in mine}:
        with S.line_open() as b:
            for a in S.programs(b, 2).get(pid, []):
                kids = [tuple(k) for r in b.ask([(*a, S.ACC, 'GetChildren', '', ())], 2) if r for k in r[0]]; print('program', a, len(kids), 'at its top')
                for k in kids:
                    name, role, n, box = [x[0] if x else None for x in b.ask([S.get(k, S.ACC, 'Name'), (*k, S.ACC, 'GetRole', '', ()), S.get(k, S.ACC, 'ChildCount'), S.lies(k)], 2)]; print('   ', k, repr(name), 'role', role, 'children', n, box)
    for v in mine:
        if v.kind == 'dock': c = E.tree(v.h, full=True); print('tree', len(c), c.cut, [(x['role'], x.get('name')) for x in c][:20])
    print(f'{time.time() - t0:.2f} s'); time.sleep(3)
