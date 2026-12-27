# Freedoom on X11: pictures before, after and back again, to the side (it turns) and up and down (it walks): doom_rec.py TREE   writes doom_pairs.npz
import os, subprocess, sys, time
sys.path.insert(0, sys.argv[1]); os.environ['PC_ALONE'] = '1'
import numpy as np
import pc, pc_world as W, pc_live as V; H = pc.H
subprocess.run(['pkill', '-x', 'chocolate-doom']); time.sleep(.3)
subprocess.Popen(['/usr/games/chocolate-doom', '-iwad', '/usr/share/games/doom/freedoom1.wad', '-window', '-geometry', '800x600', '-warp', '1', '1', '-skill', '1', '-nomonsters', '-nosound'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, cwd='/tmp'); v = None
for _ in range(120):
    if v := next((v for v in pc.windows() if 'doom' in v['title'].lower() and v['bounds']['width'] > 300), None): break
    time.sleep(.25)
time.sleep(3); H.front(v['hwnd']); time.sleep(.5)
w = W.World(pc, 'Play the open game alone against the computer'); win = next(q for q in w.windows() if 'doom' in q.title.lower()); s = w.sight(win); print('box', s.box, 'wide', s.wide, flush=True)
def rest(secs=.25): time.sleep(secs); return np.asarray(s.look(None, .3))[::2, ::2].copy()
s.turn(8); time.sleep(.2); rows = []; pics = []
for place in range(14):
    for n in (24, 60, 120, 187): a = rest(); s.turn(n); b = rest(); s.turn(-n); c = rest(); rows.append((place, n, 0)); pics += [a, b, c]
    for n in (40, 95, 150): a = rest(); s.turn(0, n); b = rest(); s.turn(0, -n); c = rest(); rows.append((place, 0, n)); pics += [a, b, c]
    s.turn(300)
np.savez_compressed('/tmp/doom_pairs.npz', rows=np.array(rows), pics=np.array(pics)); print(len(rows), pics[0].shape, os.path.getsize('/tmp/doom_pairs.npz') // 1024, 'kB', flush=True)
subprocess.run(['pkill', '-x', 'chocolate-doom']); os._exit(0)
