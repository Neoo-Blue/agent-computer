import sys, time, os, subprocess, json, pathlib
import pc_mac as S, pc_eyes_else as E, pc_hands_else as H
from PIL import Image
def T(n, f, k=5):
    t = time.perf_counter()
    for _ in range(k): r = f()
    print(f'[{n}: {(time.perf_counter() - t) * 1000 / k:.2f} ms]'); return r
def pic(n): x, y, w, t = S.screen(); Image.frombuffer('RGB', (w, t), S.grab(x, y, w, t), 'raw', 'BGRX', 0, 1).save(f'pics/{n}.png')
def rows(n): print('--', n); [print('  ', r[0], r[1], r[2], r[3], repr(r[4][:40]), r[7]) for r in S.rows(S.CG.CGWindowListCopyWindowInfo(1, 0)) if r[2] > -1000 or r[2] == S.WALL]; print('  =>', [(s.h, s.app, s.kind, s.title[:20], s.owner, s.modal, s.fixed) for s in S.stack()], 'front', S.front())
def tree(h, n=70, **k):
    r = T('tree', lambda: E.tree(h, **k), 1); print(len(r), 'cut', r.cut)
    for q in r[:n]: b = q['bounds']; print('  ' * q['depth'], q['role'], repr((q['name'] or '')[:50]), repr((q['value'] or '')[:40]) if q['value'] else '', ','.join(q['states']), (b['x'], b['y'], b['width'], b['height']), q['aid'] or '', q.get('most') or '', q.get('keys') or '')
    return r
def of(app, title=''): return next((s.h for s in S.stack() if s.app == app and s.kind in ('window', 'dialog') and title in s.title), 0)
def wait(f, secs=8):
    end = time.time() + secs
    while time.time() < end:
        if r := f(): return r
        time.sleep(.05)
import traceback
def step(f):  # one part of the trial: what goes wrong is told, and the next part goes on
    print('==', f.__name__)
    try: f()
    except BaseException as e: print('  !!', type(e).__name__, str(e)[:300]); print('    ', ' | '.join(l.strip() for l in traceback.format_exc().splitlines()[-9:-1])[:700])
def press(k): H.press(S.front(), k); time.sleep(.3)
PC = os.environ['PC']
def pc(*a, text=None, secs=150): r = subprocess.run([PC, *a], input=text, capture_output=True, text=True, timeout=secs); return (r.stdout + r.stderr).strip()
def folder(name, *files): f = pathlib.Path.home() / name; f.mkdir(); [(f / n).mkdir() if '.' not in n else (f / n).write_text(n) for n in files]; S.start(str(f)); h = wait(lambda: of('finder', name), 20); time.sleep(1); return f, h
page = 'file://' + os.path.abspath('form.html')
