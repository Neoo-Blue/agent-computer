# where must the pointer be for a turn to reach a game, and what does the desktop tell of the pointer: wayprobe.py TREE
import os, subprocess, sys, time
sys.path.insert(0, sys.argv[1]); os.environ['PC_ALONE'] = '1'
import numpy as np
import pc; H, S = pc.H, pc.H.S; GN = os.path.exists('/tmp/shell.txt') or 'GNOME' in os.environ.get('XDG_CURRENT_DESKTOP', '')
if GN: import pc_gnome as G
else: import pc_kde as K
def sign():
    if GN: return f"size {G.now(True).get('sign', 'no such word')}"
    x, y = S.pointer(); box = int(x) - 16, int(y) - 16, 48, 48; t = time.perf_counter(); a = [np.asarray(K.shot(0, box, c))[..., :3].astype(int) for c in (False, True, False)]; t = time.perf_counter() - t; n = lambda p, q: int((np.abs(p - q).max(2) > 40).sum()); K.SIGN[0] = -9; return f'points that differ with and without it {n(a[0], a[1])}, without twice {n(a[0], a[2])}; {t / 3 * 1000:.0f} ms a picture; loose() says {K.loose()}'
def tell(what): print(f'{what}: pointer at {tuple(map(int, S.pointer()))}, {sign()}, free: {H.loose_pointer()}', flush=True)
def pic(b): return np.frombuffer(S.grab(*b), np.uint8).reshape(b[3], b[2], 4)[::3, ::3, :3].astype(int)
tell('on the desktop')
for how, more in (('through X11', {'SDL_VIDEODRIVER': 'x11'}), ('Wayland itself', {'SDL_VIDEODRIVER': 'wayland'})):
    game = subprocess.Popen(['/usr/games/chocolate-doom', '-iwad', '/usr/share/games/doom/freedoom1.wad', '-window', '-geometry', '800x600', '-warp', '1', '1', '-skill', '1', '-nomonsters', '-nosound'], stdout=open('/tmp/doom.txt', 'w'), stderr=subprocess.STDOUT, cwd='/tmp', env={**os.environ, **more}); v = None
    for _ in range(60):
        if v := next((q for q in pc.windows() if 'doom' in q['title'].lower() and q['bounds']['width'] > 300), None): break
        time.sleep(.25)
    print('=====', how, v and (v['title'], v['bounds']), 'inside', v and H.core(v['hwnd']), flush=True)
    if not v: print(open('/tmp/doom.txt').read()[-400:]); game.kill(); continue
    time.sleep(3); h = v['hwnd']; H.front(h); time.sleep(.6); x, y, b, t = H.core(h); box = [x + 60, y + 60, b - 120, 260]; mid = x + b // 2, y + t // 2
    def turn(what, how=lambda n: S.send([('by', n, 0)])):
        a = pic(box)
        for n in (80, 80): how(n); time.sleep(.03)
        time.sleep(.35); c = pic(box)
        for n in (-80, -80): how(n); time.sleep(.03)
        time.sleep(.35); d = pic(box); print(f'   {what}: a turn changes the picture by {np.abs(a - c).mean():.1f}, there and back by {np.abs(a - d).mean():.1f}', flush=True)
    S.send([('move', 5, 700)]); time.sleep(.4); tell('the pointer beside it'); turn('bare movements then'); turn('as pc turns now', lambda n: H.turn(h, n)); tell('after that')
    S.send([('move', 5, 700)]); time.sleep(.3); S.send([('move', *mid)]); time.sleep(.4); tell('in its middle'); turn('bare movements then')
    H.click(h, *mid); time.sleep(.5); tell('after a click'); turn('bare movements then'); H.press(h, 'escape'); time.sleep(.6); tell('in the menu of the game'); game.kill(); time.sleep(1)
os._exit(0)
