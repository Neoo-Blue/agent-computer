# a page with 16,500 parts: is all of its text there, is all that shows told, and does a button far below get pressed? longpages.py CODE 'PROGRAM ..' ..
import sys, os, time, re, subprocess
CODE = sys.argv[1]; sys.path.insert(0, CODE + '/test'); sys.path.insert(0, CODE); os.environ['PC_ALONE'] = '1'
import task_pages as P, pc
H, E, S = pc.H, pc.E, pc.H.S; T = time.monotonic; bad = 0; LINES = int(os.environ.get('LINES_', 1500))
def say(ok, *a): global bad; bad += not ok; print('ok ' if ok else 'BAD', *a, flush=True)
rows = ''.join(f'<p>Line {i}: <a href="#l{i}">chapter {i}</a> and <code>code {i}</code> as <b>well</b>.</p>' for i in range(LINES))
web, url = P.serve({f'long{k}': f'<title>Long Page {k}</title><h1>Long Page</h1>{rows}<label>Number at the end <input id=n></label> <button onclick="document.title=\'Checked {k}\'">Check</button>' for k in range(9)})
def whole(h):  # the whole of it, as slowly as it may be
    for _ in range(3):
        try: return E.tree(h, limit=90000, secs=20, view='useful')
        except Exception as e: err = e
    raise err
def shows(t, box):  # what of it lies in the window and has a name
    X, Y, W, D = box; return {(n['role'], n['name'], n['bounds']['x'], n['bounds']['y']) for n in t if n['name'] and 'offscreen' not in n['states'] and n['bounds']['width'] and n['bounds']['x'] < X + W and n['bounds']['y'] < Y + D and n['bounds']['x'] + n['bounds']['width'] > X and n['bounds']['y'] + n['bounds']['height'] > Y}
for k, cmd in enumerate(sys.argv[2:]):
    name = cmd.split()[0]; subprocess.Popen([*cmd.split(), url + f'long{k}'], stdout=-3, stderr=-3, start_new_session=True); end = T() + 40; w = None
    while not w and T() < end: time.sleep(.2); w = next((v for v in pc.windows() if f'Long Page {k}' in v['title']), None)
    if not w: say(False, name, 'no window', [v['title'][:40] for v in pc.windows()]); continue
    h = w['hwnd']; doc = None; end = T() + 20
    while T() < end and not (doc and (E.text_of(doc['ref_id']) or '').count('Line ') >= LINES): time.sleep(.3); doc = next(iter(E.kind(h, 50030, whole=False)), None)
    if not doc: say(False, name, 'tells no page'); continue
    t = T(); text = E.text_of(doc['ref_id']) or ''; took = T() - t; n = len(re.findall(r'(?m)^Line \d+: chapter \d+ and code \d+ as well\.$', text)); say(n == LINES, name, f'{n} of {LINES} lines of its text in {took:.2f} s, {len(text)} signs')
    for where in ('at the top', 'far below'):
        if where == 'far below': H.press(h, 'end'); time.sleep(1)
        box = S.win(h).box; t = T(); quick = E.tree(h, view='screen'); a = T() - t; was = S.sees; S.sees = lambda e: None; t = T(); full = whole(h); b = T() - t; S.sees = was
        some, all_ = shows(quick, box), shows(full, box); gone = sorted(all_ - some, key=lambda q: (q[3], q[2])); say(not gone and len(all_) > 5, name, where, f'{len(all_)} things in sight, {len(gone)} of them missing in the quick way {gone[:5]}; {a:.2f} s, all of it {b:.2f} s, {len(full)} parts, cut {full.cut!r}')
    H.press(h, 'home'); time.sleep(.6); t = T(); r = pc.step(['click', w['id'], 'Check']); took = T() - t; time.sleep(.5); say(any(f'Checked {k}' in v['title'] for v in pc.windows()), name, f'the button below {LINES} lines is pressed: {str(r[0])[:120]!r}, {took:.1f} s')
print('all right' if not bad else f'{bad} wrong'); os._exit(0)
