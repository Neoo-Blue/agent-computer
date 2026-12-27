# a folder has opened under a file that was held over it: how long until the window shows its old folder again, and when is the key for that lost
import contextlib, inspect, io, os, pathlib, shutil, subprocess, sys, time
os.environ['PC_ALONE'] = '1'
import pc; H = pc.H; E = pc.E; S = H.S; out = lambda *a: print(*a, file=sys.__stdout__, flush=True)
def quiet(*a):
    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        try: pc.main(list(a))
        except BaseException as x: print(type(x).__name__, str(x)[:200])
    return f.getvalue().replace('\n', ' / ')[:240]
SRC = inspect.getsource(H.carry); A = "    except BaseException: send(key(code('escape'), 0)"
assert SRC.count(A) == 1
def made(s): ns = H.__dict__; keep = ns['carry']; exec(compile(SRC.replace(A, f"        time.sleep({s})\n" + A), 'carry', 'exec'), ns); f = ns['carry']; ns['carry'] = keep; return f
def back_entry(h):  # the entry of the menu bar with cmd+[ : (its name, is it switched on)
    try:
        for m in (S.get(S.get(S.app(S.pid(h)), 'AXMenuBar'), 'AXChildren') or [])[1:]:
            for k in [k for q in S.get(m, 'AXChildren') or [] for k in S.get(q, 'AXChildren') or []]:
                if S.get(k, 'AXMenuItemCmdChar') == '[' and not S.get(k, 'AXMenuItemCmdModifiers'): return S.get(k, 'AXTitle'), S.get(k, 'AXEnabled')
    except (TimeoutError, OSError) as x: return repr(x)[:60], None
    return 'none', None
title = lambda h: next((v['title'] for v in pc.windows() if v['hwnd'] == h), None)
press_ = H.press; log = []; UP = [0.0]; send_ = H.send
def send(*a, **k):
    r = send_(*a, **k)
    if any(e and e[0] == 'button' and e[2] is False for e in a if isinstance(e, tuple)): UP[0] = time.time()
    return r
H.send = send
def press(h, c, *a, **k):
    if c != 'cmd+[': return press_(h, c, *a, **k)
    was = title(h); tries = [f'the button was up {time.time() - UP[0]:.3f} s before the key']
    if not was: out('no title for', h, [(v['hwnd'], v['title']) for v in pc.windows()])
    for i in range(4):
        t0 = time.time(); r = press_(h, c, *a, **k); t1 = time.time()
        while title(h) == was and time.time() - t1 < 1.5: time.sleep(.02)
        now = title(h); tries.append(f'{i + 1}: key took {t1 - t0:.3f} -> {r}, after {time.time() - t1:.3f} s it shows {now!r}, in front {S.front() == h}')
        if now != was: break
        tries.append(f'the entry says {back_entry(h)}')
    log.append((was, len([t for t in tries if t[1:2] == ':']), tries)); time.sleep(1); after = title(h)
    if after != now: log[-1][2].append(f'and a second later {after!r}')
    return True
H.press = press; N = int(os.environ.get('N', 10)); shutil.rmtree('/tmp/spring', True); sums = {}; n = 0
for j in range(N):
    for load in [round(.5 + .02 * i, 2) for i in range(19)]:
        busy = [subprocess.Popen(['/usr/bin/yes'], stdout=subprocess.DEVNULL) for _ in range(0)]
        try:
            n += 1; d = pathlib.Path('/tmp/spring') / f'spring{n}way'; (d / 'inner box').mkdir(parents=True); [(d / f'{x}.txt').write_text(x) for x in ('alpha', 'beta', 'gamma', 'delta')]
            quiet('open', str(d)); end = time.time() + 6
            while d.name not in quiet('see') and time.time() < end: pass
            H.carry = made(load); log.clear(); t = time.time(); r = quiet('drag', d.name, 'alpha.txt', 'inner box'); t = time.time() - t; top = (pc.windows() or [{}])[0].get('title')
            k = sums.setdefault(load, []); k.append((log[0][1] if log else 0, top == d.name, t)); out(f'{j} held {load:.2f} {t:.1f} s, shows {top!r}; {r[:170]}'); [out('      ', x) for l in log if l[1] != 1 or j < 1 or any('later' in q for q in l[2]) for x in l[2]]
            quiet('close', 'inner box' if top == 'inner box' else d.name)
        finally: [(p.kill(), p.wait()) for p in busy]
for load, l in sums.items(): out(f'#### held {load:.2f} more: opened {sum(x[0] > 0 for x in l)} of {len(l)}; presses {sorted(x[0] for x in l)}; shows the old folder {sum(x[1] for x in l)}; the drag took {min(x[2] for x in l):.1f} to {max(x[2] for x in l):.1f} s')
os._exit(0)
