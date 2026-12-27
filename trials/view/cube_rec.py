# AssaultCube on X11: pictures before and after turns of known size, for the offline scripts: cube_rec.py TREE   writes cube_pairs.npz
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
def rest(secs=.22): time.sleep(secs); return np.asarray(s.look(None, .3))[::2, ::2].copy()
rows = []; pics = []; s.turn(0, 3000); time.sleep(.3); s.turn(0, -Q90); time.sleep(.3)
for tilt in (0, 160):  # straight ahead, and 15 degrees down
    s.turn(0, tilt); time.sleep(.2)
    for place in range(10):
        a = rest()
        for n in (24, 60, 120, 187):
            s.turn(n); b = rest(); s.turn(-n); rows.append((place, tilt, n, 0)); pics += [a, b]; time.sleep(.12); s.turn(0, -n); b = rest(); s.turn(0, n); rows.append((place, tilt, 0, -n)); pics += [a, b]; time.sleep(.12)
        s.turn(396); time.sleep(.15)
np.savez_compressed('/tmp/cube_pairs.npz', rows=np.array(rows), pics=np.array(pics)); print(len(rows), pics[0].shape, os.path.getsize('/tmp/cube_pairs.npz') // 1024, 'kB', flush=True)
subprocess.run(['pkill', '-x', 'ac_client']); os._exit(0)
