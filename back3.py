# a file is let go over a folder at the moment that folder opens: does the window show its old folder in the end, and what is said
import contextlib, inspect, io, os, pathlib, shutil, sys, threading, time
os.environ['PC_ALONE'] = '1'
import pc; H = pc.H; E = pc.E; S = H.S; out = lambda *a: print(*a, file=sys.__stdout__, flush=True)
def quiet(*a):
    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        try: pc.main(list(a))
        except BaseException as x: print(type(x).__name__, str(x)[:200])
    return f.getvalue().replace('\n', ' / ')[:240]
SRC = inspect.getsource(H.carry); A = "    except BaseException: send(key(code('escape'), 0)"; assert SRC.count(A) == 1
def made(s): ns = H.__dict__; keep = ns['carry']; exec(compile(SRC.replace(A, f"        time.sleep({s})\n" + A), 'carry', 'exec'), ns); f = ns['carry']; ns['carry'] = keep; return f
CARRY = H.carry
def first(f):  # only the first time in a round: a second try holds as pc does
    def g(*a, **k): H.carry = CARRY; return f(*a, **k)
    return g
UP = [0.0]; send_ = H.send; press_ = H.press; pressed = []
def send(*a, **k):
    r = send_(*a, **k)
    if any(e and e[0] == 'button' and e[2] is False for e in a if isinstance(e, tuple)): UP[0] = time.time()
    return r
def press(h, c, *a, **k):
    if c == 'cmd+[': pressed.append(time.time())
    return press_(h, c, *a, **k)
H.send, H.press = send, press
def title(h): r = S.one(h); return r[4] if r else None
def watch(h, f, stop, out_):  # every change of the title, and when the file is there
    was = there = None
    while not stop.is_set():
        t = title(h); q = f.exists()
        if t != was: out_.append((time.time(), t)); was = t
        if q != there: out_.append((time.time(), 'THE FILE IS THERE' if q else 'not there')); there = q
        time.sleep(.005)
N = int(os.environ.get('N', 6)); shutil.rmtree('/tmp/spring', True); n = 0; sums = {}
for j in range(N):
    for hold in [round(.48 + .01 * i, 2) for i in range(9)]:
        n += 1; d = pathlib.Path('/tmp/spring') / f'spring{n}way'; (d / 'inner box').mkdir(parents=True); [(d / f'{x}.txt').write_text(x) for x in ('alpha', 'beta', 'gamma', 'delta')]
        quiet('open', str(d)); end = time.time() + 6
        while d.name not in quiet('see') and time.time() < end: pass
        h = next((v['hwnd'] for v in pc.windows() if v['title'] == d.name), 0); H.carry = CARRY; H.carry = first(made(hold)); pressed.clear(); stop, seen = threading.Event(), []; w = threading.Thread(target=watch, args=(h, d / 'inner box' / 'alpha.txt', stop, seen)); w.start()
        r = quiet('drag', d.name, 'alpha.txt', 'inner box'); t_ = time.time(); time.sleep(1); stop.set(); w.join(); top = title(h); moved = (d / 'inner box' / 'alpha.txt').exists()
        kind = ('' if top == d.name else 'WRONG FOLDER, ') + ('moved' if moved else 'NOT MOVED') + ', ' + ' > '.join('X' if t == d.name else str(t) for _, t in seen if t not in ('THE FILE IS THERE', 'not there')) + f', {len(pressed)} keys' + (', says it still stands there' if 'still stands' in r else '') + (', two tries' if 'two tries' in r else '') + (', called ok' if r.startswith('ok') else ', NOT called ok'); sums.setdefault(hold, []).append(kind)
        out(f'{j} held {hold:.2f} {kind}; ' + '  '.join(f'{t - UP[0]:+.3f} {"X" if x == d.name else x}' for t, x in seen) + ('  keys at ' + ' '.join(f'{x - UP[0]:+.3f}' for x in pressed) if pressed else '') + f'  done at {t_ - UP[0]:+.3f}' + '; ' + r[:230])
        quiet('close', 'inner box' if top == 'inner box' else d.name)
for hold, l in sums.items(): out(f'#### held {hold:.2f} more: ' + ';  '.join(f'{l.count(k)} x {k}' for k in sorted(set(l))))
os._exit(0)
