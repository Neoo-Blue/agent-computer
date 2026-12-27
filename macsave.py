# why a shortcut gets lost right after a program has opened its window: what the system says at that moment, and whether the shortcut has come through
import os, subprocess, sys, time
os.environ['PC_ALONE'] = '1'
import pc; H = pc.H; E = pc.E; S = H.S
def quiet(*w):
    import io, contextlib
    t = time.time()
    try:
        with contextlib.redirect_stdout(io.StringIO()): pc.main(list(w)); r = 'ok'
    except BaseException as e: r = f'{type(e).__name__} {str(e)[:90]}'
    return f'{" ".join(w)[:40]}: {time.time() - t:.2f} s {r}'
def says(p, h):
    S.needs(); out = {}
    with S.pool():
        a = S.msg('NSRunningApplication', 'runningApplicationWithProcessIdentifier:', p, t=(S.INT,))
        for n in ('isFinishedLaunching', 'isActive', 'ownsMenuBar'): out[n] = bool(S.msg(a, n, r=S.BOOL)) if a else None
    e = S.same_window(h, p); out['front'] = S.front_process() == p; S.KEYED[0] = None; out['keyed'] = S.keyed(p) == h; out['main'] = S.got(e, 'AXMain') if e else None; f = S.got(S.app(p), 'AXFocusedUIElement'); out['cursor'] = S.got(f, 'AXRole') if f else None
    t = time.time(); bar = S.got(S.app(p), 'AXMenuBar'); its = S.got(bar, 'AXChildren') if bar else None; out['words in the bar'] = len(its or ())
    for m in its or ():
        if S.got(m, 'AXTitle') == 'File':
            for sub in S.got(m, 'AXChildren') or ():
                for i in S.got(sub, 'AXChildren') or ():
                    if (S.got(i, 'AXTitle') or '')[:7] in ('Save As', 'Duplica', 'Save…', 'Save'): out[S.got(i, 'AXTitle')] = S.got(i, 'AXEnabled')
    out['asked'] = round(time.time() - t, 3); return out
os.makedirs('/tmp/ms', exist_ok=True)
APP, KEYS = 'TextEdit', 'cmd+alt+shift+s'
for turn, wait in enumerate([0, 0, .15, .3, .5, .8, 1.2, 2, 0, .15, .3, .5]):
    f = f'/tmp/ms/n{turn}.txt'; open(f, 'w').write('one\n'); r = quiet('open', APP, f); time.sleep(wait); w = pc.window(APP); p, h = w['pid'], w['hwnd']; born = time.time() - H.born(p); s0 = says(p, h) if turn % 2 else {}
    had = {v['id'] for v in pc.windows()}; t = time.time(); H.front(h); H.press(h, KEYS); pressed = time.time() - t; came = None; seen = []; last = None
    while time.time() - t < 2.2:
        now = says(p, h) if turn % 2 else None
        if now and {k: v for k, v in now.items() if k != 'asked'} != last: last = {k: v for k, v in now.items() if k != 'asked'}; seen.append((round(time.time() - t, 2), now))
        if new := pc.there_are(had) - had: came = time.time() - t; break
        time.sleep(.02)
    print(f'\n## wait {wait}: {r}; the program was {born:.2f} s old; keys sent in {pressed:.2f} s; ' + (f'the window came after {came:.2f} s' if came else 'LOST, nothing came'), flush=True)
    if s0: print('   before:', s0)
    for q in seen[:6]: print('   ', *q)
    if not came:
        t = time.time(); H.press(h, KEYS)
        while time.time() - t < 3 and not (pc.there_are(had) - had): time.sleep(.02)
        print('   once more:', f'came after {time.time() - t:.2f} s' if pc.there_are(had) - had else 'nothing again')
    quiet('key', APP, 'escape'); print('  ', quiet('close', APP, 'discard'), flush=True); subprocess.run(['killall', APP], capture_output=True); time.sleep(1.2)
