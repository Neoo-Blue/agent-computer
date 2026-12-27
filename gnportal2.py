# GNOME Files' window for saving, looked at step by step: what its fields are called, what ctrl+l brings, how it goes to a folder, when its button comes on
import contextlib, io, os, pathlib, shutil, subprocess, sys, time
sys.path.insert(0, '/src'); os.environ['PC_ALONE'] = '1'
import pc, pc_save as V; H = pc.H; E = pc.E; S = H.S
T0 = time.time(); out = lambda *a, **k: print(f'{time.time() - T0:7.2f}', *a, file=sys.__stdout__, flush=True, **k)
def quiet(*a):
    f = io.StringIO(); t = time.time()
    with contextlib.redirect_stdout(f):
        try: pc.main(list(a))
        except BaseException as x: print(type(x).__name__, str(x)[:600])
    return f'{time.time() - t:.2f} s ' + f.getvalue().replace('\n', ' / ')[:900]
def names(c):
    e = getattr(c.get('ref_id'), 'element', None)
    if not e: return None
    try: n = S.get(e, S.ACT, 'NActions') or 0; return [x[0] if x else x for x in S.ask([(*e, S.ACT, 'GetName', 'i', (i,)) for i in range(n)])]
    except Exception as x: return repr(x)[:60]
def line(c): return c['role'], repr(c.get('name')), repr(c.get('value'))[:80], c.get('states'), tuple(c['bounds'].values()), c['cls'], names(c)
def tree(w, only=None): t = E.tree(w['hwnd'], full=True); [out('     ', *line(c)) for c in t if not only or c['role'] in only]; return t
def shot(n): r = quiet('shot'); f = r.split(' s ')[1].split(' / ')[0]; os.path.exists(f) and shutil.copy(f, f'/tmp/pics/{n}.png')
def front(): h = S.front(); w = S.win(h) if h else None; return h, w and w.title
O = pathlib.Path('/tmp/portal'); shutil.rmtree(O, True); (O / 'out').mkdir(parents=True); (O / 'out' / 'only').mkdir(); [(O / 'out' / f'old{i}.txt').write_text('x') for i in range(3)]
app = 'gnome-text-editor'
out('before', front(), [(w['id'], w['app_name'], w['title']) for w in pc.windows()])
out(quiet('open', app)[:300]); out('in front', front(), 'over', S.now().get('over') if hasattr(S, 'now') else None)
for i in range(3): out('after opening', front(), quiet('see', app, '3')[:160]); time.sleep(.3)
out('type', quiet('type', app, 'Good morning')[:200]); shot('a-typed'); had = {w['id'] for w in pc.windows()}
out('save as', quiet('click', app, 'Save As...')[:500]); w = None; t = time.time()
while not w and time.time() - t < 8: w = next((w for w in pc.windows() if w['id'] not in had), None); time.sleep(.02)
out('its window', w and (w['app_name'], w['title'], w['cls']), f'{time.time() - t:.2f} s after the click'); time.sleep(1.2)
if not w: shot('a-nothing'); [out('  ', x['id'], x['app_name'], x['title']) for x in pc.windows()]; raise SystemExit
out('##### the whole window'); t = tree(w); shot('b-window')
kinds = ('textfield', 'combobox', 'button', 'menubutton', 'switch', 'statictext', 'searchfield')
f = V.field_for(pc.controls(w), w['title']); out('the field for the name', f and line(f))
t = time.time()
try: out('set the name', E.act(f['ref_id'], 'set', 'one.txt'), f'{time.time() - t:.3f} s')
except Exception as x: out('set the name', type(x).__name__, x)
time.sleep(.3); tree(w, kinds)
out('##### ctrl+l'); H.press(w['hwnd'], 'ctrl+l'); time.sleep(.4); tree(w, kinds); out('the control with the cursor', S.focused()[0], (n := E.focused()) and str(n)[:300]); shot('c-place')
c = [c for c in E.tree(w['hwnd'], full=True) if c['role'] == 'textfield']; p = next((x for x in c if 'focused' in x['states']), None); out('the field for the place', p and line(p))
if p:
    t = time.time()
    try: out('set the place', E.act(p['ref_id'], 'set', str(O / 'out')), f'{time.time() - t:.3f} s', E.now(p['ref_id']))
    except Exception as x: out('set the place', type(x).__name__, x)
    for i in range(4): time.sleep(.15); out('  now', E.now(p['ref_id']) and E.now(p['ref_id']).get('value')); 
    shot('d-path'); H.press(w['hwnd'], 'return'); t = time.time()
    for i in range(12): time.sleep(.1); out(f'  {time.time() - t:.2f} after return:', [(c['role'], c.get('name'), c.get('value'), c.get('states')) for c in E.tree(w['hwnd'], full=True) if c['role'] in ('button', 'textfield') and c.get('name') not in ('Back', 'Forward', 'Close')][:12]) if i in (0, 2, 5, 11) else None
out('##### in the folder'); tree(w); shot('e-folder'); out('asks', str(V.asks(w['title'], pc.controls(w), False))[:300]); out('asks, named', str(V.asks(w['title'], pc.controls(w), True))[:300])
out('##### a name that is there already'); f = next((c for c in E.tree(w['hwnd'], full=True) if c['role'] in ('textfield',) ), None); out('a field', f and line(f))
b = next((c for c in E.tree(w['hwnd'], full=True) if 'Edit File Name' in str(c.get('name')) or c['role'] == 'button' and 'one.txt' in str(c.get('name'))), None); out('its button', b and line(b))
if b: out('press', E.act(b['ref_id'], 'press')); time.sleep(.3); tree(w, kinds)
f = next((c for c in E.tree(w['hwnd'], full=True) if c['role'] == 'textfield'), None); out('a field', f and line(f))
if f:
    try: out('set', E.act(f['ref_id'], 'set', 'old1.txt'))
    except Exception as x: out('set', type(x).__name__, x)
    time.sleep(.4); tree(w, kinds); go = next((c for c in E.tree(w['hwnd'], full=True) if c['role'] == 'button' and str(c.get('name')) in ('Replace', 'Save', '_Replace', 'Replace Replace', 'Save Save')), None); out('go', go and line(go))
    if go: E.act(go['ref_id'], 'press'); time.sleep(.6); [out('  ', x['id'], x['app_name'], x['title'], x['cls']) for x in pc.windows()]; tree(w); shot('f-replace'); out('asks', str(V.asks(w['title'], pc.controls(w), True))[:400])
    a = next((c for c in E.tree(w['hwnd'], full=True) if c['role'] == 'button' and str(c.get('name')) == 'Cancel'), None); out('cancel', a and line(a)); a and E.act(a['ref_id'], 'press'); time.sleep(.5); tree(w, kinds)
    f = next((c for c in E.tree(w['hwnd'], full=True) if c['role'] == 'textfield'), None)
    if f: E.act(f['ref_id'], 'set', 'one.txt'); time.sleep(.2); go = next((c for c in E.tree(w['hwnd'], full=True) if c['role'] == 'button' and str(c.get('name')) in ('Save', 'Save Save')), None); out('go', go and line(go)); t = time.time(); go and E.act(go['ref_id'], 'press')
    while time.time() - t < 3 and not (O / 'out' / 'one.txt').exists(): time.sleep(.02)
    out('written', (O / 'out' / 'one.txt').exists(), f'{time.time() - t:.2f} s'); [out('  ', x['id'], x['app_name'], x['title']) for x in pc.windows()]
shot('g-end')
