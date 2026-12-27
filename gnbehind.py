# what a program made with GTK 4 tells of the menu behind its button before that has ever been open, and which of the questions takes how long
import contextlib, io, os, sys, time
sys.path.insert(0, '/src'); os.environ['PC_ALONE'] = '1'
import pc; H = pc.H; E = pc.E; S = H.S
out = lambda *a: print(*a, file=sys.__stdout__, flush=True)
def quiet(*a):
    f = io.StringIO(); t = time.time()
    with contextlib.redirect_stdout(f):
        try: pc.main(list(a))
        except BaseException as x: print(type(x).__name__, str(x)[:300])
    out(f'== {" ".join(a)}: {time.time() - t:.2f} s', f.getvalue().replace('\n', ' / ')[:160])
def look(what):
    with contextlib.redirect_stdout(io.StringIO()): pc.windows(); w = pc.window(app)
    t = time.time(); its = pc.tree(w); a = time.time() - t; own = [n for n in its if n.get('ref_id') and n['role'] in ('button', 'switch', 'menubutton', 'splitbutton') and n['name']]
    t = time.time(); f = S.folds(w['hwnd'], [n['ref_id'].element for n in own]); b = time.time() - t; t = time.time(); r = E.behind(w['hwnd'], its); c = time.time() - t
    out(f'-- {what}: kit {S.kit(w["hwnd"])!r}, tree {a:.3f} s, folds {b:.3f} s, behind {c:.3f} s; buttons', [(n['role'], n['name'], n['ref_id'].element) for n in own], 'folds', f)
    for c_, rows in r: out('      behind', c_['role'], c_['name'], len(rows), [(n['name'], up) for n, up in rows][:40])
    t = time.time()
    with contextlib.redirect_stdout(io.StringIO()): g = pc.behind_button(w, 'save as')
    out(f'      behind_button {g} {time.time() - t:.3f} s')
apps = sys.argv[1:] or ['gnome-text-editor']
for app in apps:
    quiet('open', app); look('just opened'); time.sleep(1.5); look('1.5 s later'); quiet('type', app, 'Good morning') if 'editor' in app else None; time.sleep(.5); look('something is in it')
    pc.known(pc.key_of(pc.window(app))).clear(); quiet('click', app, 'Main Menu'); time.sleep(.6); quiet('key', app, 'escape'); time.sleep(.6); look('the menu was open once')
