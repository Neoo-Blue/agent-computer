# The words for what goes on by itself: fields of a game, things of one colour, how far the view has moved, the last seconds as pictures. Runs anywhere; on Windows the camera too, on whatever the screen shows.
import pathlib, sys, time; sys.path.insert(0, str(pathlib.Path(__file__).parents[1])); sys.stdout.reconfigure(encoding='utf-8')
import numpy as np, pc_live as V
bad = 0
def check(name, ok, more=''): global bad; bad += not ok; print('ok  ' if ok else 'BAD ', name, '' if ok else more)
p = np.zeros((400, 200, 3), np.uint8); p[:, :, 2] = 20
for r, c in ((0, 0), (19, 9), (7, 3)): p[r * 20:r * 20 + 20, c * 20:c * 20 + 20] = (250, 120, 0); p[r * 20 + 2:r * 20 + 5, c * 20 + 2:c * 20 + 18] = 255
q = V.cells(p, 10, 20); check('a field of a game: one colour for each cell, whatever shines in it', q.shape == (20, 10, 3) and sorted(zip(*map(list, np.nonzero(q[:, :, 0] > 200)))) == [(0, 0), (7, 3), (19, 9)], q[:, :, 0])
s = np.zeros((600, 800, 3), np.uint8); s[100:140, 200:260] = (0, 200, 210); s[300:420, 500:560] = (0, 210, 200); s[300:340, 440:501] = (0, 210, 200); s[10:12, 10:12] = (0, 200, 200); t = time.perf_counter(); b = V.blobs(s, (0, 205, 205), least=50); t = 1000 * (time.perf_counter() - t)
check('things of one colour: the largest first, what touches is one, specks are left out', len(b) == 2 and abs(b[0][0] - 513) < 12 and b[0][2:4] == (120, 120) and abs(b[1][0] - 230) < 3 and abs(b[1][1] - 120) < 3, b); print(f'     {t:.1f} ms')
rng = np.random.default_rng(3); n = rng.random((300, 400)) > .6; t = time.perf_counter(); b = V.blobs(n, step=1, least=1); t = 1000 * (time.perf_counter() - t); check('nothing is lost or counted twice in a wild pattern', sum(x[4] for x in b) == int(n.sum()), (sum(x[4] for x in b), int(n.sum()))); print(f'     {len(b)} of them in {t:.0f} ms')
w = rng.integers(0, 255, (40, 60, 3), dtype=np.uint8).repeat(12, 0).repeat(12, 1); check('how far the view has moved', all(max(abs(V.moved(w[60:360, 60:560], w[60 - dy:360 - dy, 60 - dx:560 - dx])[0] - dx), abs(V.moved(w[60:360, 60:560], w[60 - dy:360 - dy, 60 - dx:560 - dx])[1] - dy)) <= 1 for dx, dy in ((0, 0), (37, 0), (-25, 8), (12, -40))), [V.moved(w[60:360, 60:560], w[60 - dy:360 - dy, 60 - dx:560 - dx]) for dx, dy in ((0, 0), (37, 0), (-25, 8), (12, -40))])
scene = w.astype(np.int16).copy(); scene[200:260, 400:470] = (0, 220, 220); a = scene[60:420, 80:680].astype(np.uint8); b_ = scene[60:420, 40:640].astype(np.uint8); yy, xx = np.mgrid[0:360, 0:600]; near_ = scene[(60 + 180 + (yy - 180) / 1.2).astype(int), (80 + 300 + (xx - 300) / 1.2).astype(int)].astype(np.uint8)
check('what a key does: nothing, aside, forward, backward', [V.effect(a, a, 600), 'right' in V.effect(a, b_, 600), 'forward' in V.effect(a, near_, 600), 'backward' in V.effect(near_, a, 600)] == ['', True, True, True], [V.effect(a, a, 600), V.effect(a, b_, 600), V.effect(a, near_, 600), V.effect(near_, a, 600)])
hud = []; [hud.append(q := scene[60:420, 40 * i:600 + 40 * i].astype(np.uint8).copy()) or q.__setitem__((slice(320, 345), slice(20, 90)), np.tile(np.array([[250] * 5 + [10] * 5] * 1, np.uint8)[:, :, None], (25, 7, 3))[:, :70]) for i in range(4)]
got = V.stays(hud); check('what keeps its place while everything else goes by', len(got) == 1 and abs(got[0][0] - 20) < 12 and abs(got[0][1] - 320) < 12, got)
beast = []; [beast.append(q := a.copy()) or q.__setitem__((slice(150 + 8 * (i % 3), 200 + 8 * (i % 3)), slice(300, 340)), (200, 30, 160)) for i in range(6)]; got = V.lives(beast); check('what moves by itself, with its colour', len(got) == 1 and abs(got[0][0] - 300) < 14 and max(abs(c - d) for c, d in zip(got[0][4], (200, 30, 160))) < 40, got)
g = V.find(a, a[100:140, 200:260].copy()); check('a small picture in a large one', len(g) >= 1 and abs(g[0][0] - 230) < 2 and abs(g[0][1] - 120) < 2 and V.find(a, rng.integers(0, 255, (40, 60, 3), dtype=np.uint8)) == [], g)
class World:  # a round wall seen from its middle, with a mouse that turns the view, and shows it a little later
    def __init__(s, per, delay): s.wall = rng.integers(30, 225, (24, 96, 3), dtype=np.uint8).repeat(20, 0).repeat(20, 1); s.per, s.delay, s.f = per, delay, 200; s.turns = []; s.t0 = time.perf_counter(); s.xx = np.arctan((np.arange(400) - 200) / 200); s.yy = np.arange(300) - 150
    def turn(s, dx, dy): s.turns.append((time.perf_counter(), dx, dy)); return [s.turns[-1]]
    def angle(s, at): return [sum(q[i] for q in s.turns if q[0] <= at - s.delay) * s.per for i in (1, 2)]
    def look(s, after=None, secs=0):
        n = int((time.perf_counter() - s.t0) * 60)
        if after is not None and s.t0 + n / 60 <= after: time.sleep(max(0, s.t0 + (n + 1) / 60 - time.perf_counter())); n += 1
        at = s.t0 + n / 60; yaw, pitch = s.angle(at); H, W = s.wall.shape[:2]; r = ((s.yy[:, None] / (s.f / np.cos(s.xx))[None, :] + np.tan(pitch)) * 190 + H / 2).astype(int).clip(0, H - 1); q = s.wall[r, ((s.xx + yaw) / 6.28318 * W).astype(int) % W].view(Seen); q.at = at; return q
class Seen(np.ndarray): pass
for per, delay in ((.0022, .05), (.006, .09)):
    o = World(per, delay); v = V.View(lambda *a: (lambda q: (setattr(c := q[45:195, 16:384], 'at', q.at), c)[1])(o.look(*a)), o.turn, 400); v.measure(); ok = abs(v.k[0] * per * 200 - 1) < .08; goal = o.angle(9e9)[0] + .5; t1 = time.perf_counter(); off = 999
    while time.perf_counter() - t1 < 1.2: q = o.look(); x = np.tan(goal - o.angle(q.at)[0]) * 200; v.aim(x, 0, q); time.sleep(.006)
    check(f'how far the mouse turns a view is measured, and a point brought to its middle ({v.k[0]:.3f} for {1 / per / 200:.3f})', ok and abs(np.tan(goal - o.angle(9e9)[0]) * 200) < 4, (v.k, np.tan(goal - o.angle(9e9)[0]) * 200)); r = v.circle(); check('and once round', abs(r * per / 6.28318 - 1) < .01, r * per / 6.28318)
f = V.Film(); t0 = time.perf_counter(); [f.saw(np.full((60, 80, 3), i * 8, np.uint8), t0 + i * .1) for i in range(30)]; f.did('left .001'); im = f.sheet(1, 6); check('the last seconds side by side', im is not None and im.width > 400); [f.saw(p, t0 + 5 + i) for i in range(130)]; check('ten seconds are kept whole, and a minute and a half in between', f.pics[-1][0] - f.pics[0][0] <= 10 and 60 < f.pics[-1][0] - f.old[0][0] <= 100, (f.pics[-1][0] - f.pics[0][0], f.pics[-1][0] - f.old[0][0]))
if sys.platform == 'win32':
    import pc_eyes
    try:
        c = V.Camera(); a, at = c.take(0, 0, 200, 100); ts = []
        for i in range(40): t = time.perf_counter(); c.take(10, 10, 64, 64); ts.append(1000 * (time.perf_counter() - t))
        check('the camera: a part of the screen, and when it came there', len(a) == 200 * 100 * 4 and 0 <= time.perf_counter() - at < 9e5, (len(a), at)); print(f'     a small part in {sorted(ts)[20]:.2f} ms'); t = time.perf_counter(); r = c.take(0, 0, 64, 64, after=time.perf_counter() + 5, secs=.2); check('nothing newer came: it says so in time', r[0] is None and time.perf_counter() - t < .6); c.close(); check('and it can begin again', len(c.take(0, 0, 8, 8)[0]) == 256); c.close()
        import pc_hands; X, Y = (pc_hands.U.GetSystemMetrics(i) // 8 * 8 for i in (0, 1)); old = max(pc_hands.region(0, 0, X, Y)); first = []; c.close()
        for i in range(5): t = time.perf_counter(); c = V.Camera(); a = c.take(0, 0, X, Y)[0]; first.append((max(a[::4001]), round(1000 * (time.perf_counter() - t)))); c.close()
        check('the first picture of a camera is the screen, not an empty one', not old or all(m for m, _ in first), first); print('     it is there after', sorted(t for _, t in first)[2], 'ms')
    except OSError as e: print('     no camera on this screen:', e)
print(f'{bad} wrong' if bad else 'all right'); sys.exit(bool(bad))
