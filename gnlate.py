# how long after its title does the text of a file stand in the window? The document is looked at every few milliseconds
import os, pathlib, sys, time
sys.path.insert(0, '/src'); os.environ['PC_ALONE'] = '1'
import pc, pc_world; H = pc.H; E = pc.E; S = H.S; APP = 'gnome-text-editor'
out = lambda *a: print(*a, file=sys.__stdout__, flush=True)
O = pathlib.Path('/tmp/gl'); O.mkdir(exist_ok=True)
for i in range(8): (O / f'late{i}.txt').write_text(f'number {i}\n' * (1 if i < 5 else 3000))
W = pc_world.World(pc, 'x'); pc.step(['open', APP]); time.sleep(1)
for i in range(8):
    w = W.windows()[0]; W.to_front(w); h = W.raw[w.id]['hwnd']; H.press(h, 'ctrl+o'); end = time.time() + 5
    while time.time() < end and (d := S.win(S.front())) and d.kind != 'dialog': time.sleep(.02)
    time.sleep(.5); d = S.front(); H.signs(d, f'/tmp/gl/late{i}.txt'); time.sleep(.3); H.press(d, 'return'); t0 = time.time(); seen = []; was = None
    while time.time() - t0 < 2.5:
        f = S.front(); s = S.win(f); t = s.title[:22] if s else ''; n = None
        try: e, _ = S.focused(); n = len(S.text(e) or '') if e and S.pid(f) == s.pid else None
        except Exception as x: n = type(x).__name__
        now = f, t, n
        if now != was: seen.append((round(time.time() - t0, 3), *now)); was = now
        time.sleep(.004)
    out(i, seen)
    w = W.windows()[0]; t1 = time.time(); m = W.mark(w)
