# the menu behind a button of GTK 4, as it lies in the tree while it is shut: every element with its role, name, states and children
import contextlib, io, os, sys, time
sys.path.insert(0, '/src'); os.environ['PC_ALONE'] = '1'
import pc; H = pc.H; E = pc.E; S = H.S
out = lambda *a: print(*a, file=sys.__stdout__, flush=True)
def quiet(*a):
    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        try: pc.main(list(a))
        except BaseException as x: print(type(x).__name__, str(x)[:300])
    out('==', *a, f.getvalue().replace('\n', ' / ')[:160])
def raw(e, deep, most):
    if most[0] <= 0: return
    most[0] -= 1; r = S.ask([(*e, S.ACC, 'GetRole', '', ()), S.get(e, S.ACC, 'Name'), (*e, S.ACC, 'GetState', '', ()), S.get(e, S.ACC, 'ChildCount'), (*e, S.ACC, 'GetChildren', '', ())])
    st = S.bits(r[2][0]) if r[2] else 0; n = (r[3] or [None])[0]; kids = [tuple(k) for k in (r[4] or [[]])[0]]
    out('   ' + '  ' * deep, S.ROLE.get((r[0] or [None])[0]), (r[0] or [None])[0], repr((r[1] or [''])[0])[:60], 'states', [i for i in range(44) if st >> i & 1], 'count', n, 'kids', len(kids), e[1][-6:])
    if n and not kids: k = S.ask([(*e, S.ACC, 'GetChildAtIndex', 'i', (i,)) for i in range(min(n, 8))]); out('   ' + '  ' * deep, 'one by one', [x and tuple(x[0]) for x in k])
    for k in kids: raw(k, deep + 1, most)
for app in ('gnome-text-editor', 'gnome-calculator'):
    quiet('open', app)
    with contextlib.redirect_stdout(io.StringIO()): pc.windows(); w = pc.window(app)
    its = pc.tree(w); own = {n['ref_id'].element: n for n in its if n.get('ref_id') and n['role'] in ('button', 'switch', 'menubutton', 'splitbutton') and n['name']}; f = S.folds(w['hwnd'], list(own))
    for e, m in f.items():
        if own[e]['name'].lower() != 'main menu': continue
        out('--', app, own[e]['role'], own[e]['name']); raw(m, 0, [70])
        up = S.parent(m); out('   parent of it', up); quiet('click', app, own[e]['name']); time.sleep(.6); out('-- open now'); raw(m, 0, [70]); quiet('key', app, 'escape'); break
