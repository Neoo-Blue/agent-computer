# AssaultCube on X11: at eight places, how far the mouse turns the view to the side and up and down, against the truth (990 points of the mouse are 90 degrees): cube_places.py TREE
import math, os, subprocess, sys, time
sys.path.insert(0, sys.argv[1]); os.environ['PC_ALONE'] = '1'
import numpy as np; from PIL import Image
import pc, pc_world as W, pc_live as V, pc_task as T; H, S = pc.H, pc.H.S; Q90 = 990
subprocess.run(['pkill', '-x', 'ac_client']); time.sleep(.5)
game = subprocess.Popen(['/usr/games/assaultcube', '-w800', '-h600', '-t0', '--loadmap=ac_complex', '-e"name pc"'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, cwd='/tmp'); v = None
for _ in range(160):
    if v := next((q for q in pc.windows() if 'assaultcube' in q['title'].lower()), None): break
    time.sleep(.25)
print('window:', v and (v['title'], v['bounds']), flush=True)
if not v: os._exit(1)
h = v['hwnd']; time.sleep(6); H.front(h); time.sleep(.5); print('with its menu: pointer', S.cursor(), '| taken:', not H.loose_pointer()); H.press(h, 'escape'); time.sleep(1.2); print('without: pointer', S.cursor(), '| taken:', not H.loose_pointer(), flush=True)
w = W.World(pc, 'Play the open game alone against the computer'); win = next(q for q in w.windows() if 'assaultcube' in q.title.lower()); s = w.sight(win); wide = s.wide; print('box', s.box, 'wide', wide, flush=True)
def shot():
    b = s.box; raw = S.grab(*b); return np.frombuffer(raw, np.uint8).reshape(b[3], b[2], 4)[:, :, :3].astype(np.int16)
Image.fromarray(shot()[:, :, ::-1].astype(np.uint8)).save('/tmp/cube_a.png')
def find(a, x, y, b, reach=70, half=40):  # where is what stood X, Y from the middle in A: how far from the middle of B
    H_, W_ = a.shape[:2]; cx, cy = W_ // 2, H_ // 2; t = a[cy + y - half:cy + y + half:3, cx + x - half:cx + x + half:3].astype(float); best = (1e9, 0, 0)
    for dy in range(-reach, reach + 1, 3):
        for dx in range(-reach, reach + 1, 3):
            q = b[cy + dy - half:cy + dy + half:3, cx + dx - half:cx + dx + half:3]; d = float(np.abs(q - t).mean())
            if d < best[0]: best = d, dx, dy
    return best
tries = []; real_try = s.try_
def try_(dx, dy):
    a = time.perf_counter(); r = real_try(dx, dy); tries.append(f'{dx if dx else (0, dy)}: {r[0]:.0f} ({r[1]:.2f}, {time.perf_counter() - a:.2f})'); return r
s.try_ = try_; s.turn(0, 3000); time.sleep(.3); s.turn(0, -Q90); time.sleep(.3); pics = []
for place in range(8):
    pics.append(shot()[::2, ::2]); tries.clear(); s.k = s.far = s.votes = None; s.took = []; t0 = time.perf_counter()
    try: s.measure(4); n = math.pi / 2 * s.far * wide * abs(s.k[0]); print(f'place {place}: {time.perf_counter() - t0:.1f} s, k {s.k[0]:.2f} {s.k[1]:.2f}, far {s.far:.2f}, {n / Q90 * 100 - 100:+.0f} %', flush=True)
    except OSError as e: print(f'place {place}: {time.perf_counter() - t0:.1f} s, NOT:', str(e)[:60], flush=True)
    print('    ', ' | '.join(tries), flush=True); s.turn(330); time.sleep(.3)
np.savez_compressed('/tmp/cube_places.npz', np.array(pics, np.uint8)); Image.fromarray(np.concatenate([np.concatenate(pics[:4], 1), np.concatenate(pics[4:], 1)], 0)[:, :, ::-1].astype(np.uint8)).save('/tmp/cube_places.png')
subprocess.run(['pkill', '-x', 'ac_client']); os._exit(0)
