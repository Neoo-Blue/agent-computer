"""The two quick players (pc_reflex) in made-up games: a paddle in the pong and the bricks of test/worlds.py, with the pointer and with keys, and a runner in a small game of its own. Beside them somebody who does nothing.
  python3 test/test_reflex.py [-v]"""
import os, random, sys, time; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
import numpy as np, worlds, pc_reflex as X
VERBOSE = '-v' in sys.argv; bad = []
def check(ok, name, more=''): ok or bad.append(name); print('ok  ' if ok else 'BAD ', name, more if VERBOSE or not ok else '')
class Over(Exception): pass
class Tools:  # its thinking costs time in the made-up world as well
    def __init__(s, w, secs): s.w, s.end = w, secs
    def look(s):
        s.w.run(.008)
        if s.w.t > s.end: raise Over
        return s.w.look()
    def hold(s, k): s.w.hold(k)
    def point(s, x, y): s.w.point(x, y)
    def click(s, x, y): pass
    def now(s): return s.w.t
    def wait(s, d):
        s.w.run(max(d, .003))
        if s.w.t > s.end: raise Over
def paddle(kind, seed, secs=45):
    w = worlds.World(seed, kind); w.run(.3); me = X.Paddle(Tools(w, secs), (w.me.x, w.me.y))
    try: me.play()
    except Over: pass
    z = worlds.World(seed, kind); z.run(secs); return me, w, z
class Track:
    """Something runs, things come: blocks of all sizes on the ground, faster and faster. It knows two keys."""
    def __init__(s, seed, birds=False):
        r = s.r = random.Random(seed); s.W, s.H = 600, 150; s.t = 0.0; s.y = s.vy = 0.0; s.g = r.uniform(1500, 2600); s.j = r.uniform(1.0, 1.15) * (2 * s.g * r.uniform(75, 90)) ** .5; s.v = r.uniform(240, 380); s.v0 = s.v; s.things = []; s.due = 1.2; s.dead = 0; s.runs = []; s.born = 0.0; s.keys = set(); s.waiting = []; s.over = -1.0; s.birds = birds; s.low = False; s.pic = None; s.clouds = [[r.uniform(0, 600), r.uniform(10, 50)] for _ in range(3)]
    def run(s, secs):
        end = s.t + secs
        while s.t < end - 1e-9: d = min(1 / 120, end - s.t); s.step(d)
    def hold(s, keys): s.waiting.append((s.t + .02, {k for k in keys.split('+') if k}))
    def point(s, x, y): pass
    def step(s, d):
        s.t += d
        while s.waiting and s.waiting[0][0] <= s.t:
            _, k = s.waiting.pop(0); new = k - s.keys; s.keys = k
            if s.over > 0:
                if new & {'space', 'enter'} and s.t - s.over > .5: s.over = -1.0; s.things = []; s.v = s.v0; s.y = s.vy = 0.0; s.due = 1.0; s.born = s.t
            elif 'space' in new and s.y == 0: s.vy = s.j
        if s.over > 0: return s.draw()
        s.low = 'down' in s.keys and s.y == 0; s.v += 6 * d; s.vy -= s.g * d * (s.y > 0 or s.vy > 0); s.y = max(0.0, s.y + s.vy * d); s.vy = 0.0 if s.y == 0 else s.vy
        for c in s.clouds: c[0] = (c[0] - 30 * d) % 640
        s.due -= d
        if s.due < 0: bird = s.birds and s.r.random() < .35; w = s.r.choice((15, 25, 34, 50)); s.things.append([620.0, 40 if bird else w, 22 if bird else s.r.choice((30, 36, 45)), 34 if bird else 0]); s.due = s.r.uniform(.95, 2.0) * max(.75, 330 / s.v)
        for o in s.things: o[0] -= s.v * d
        s.things = [o for o in s.things if o[0] > -60]; tall = 24 if s.low else 44
        if any(o[0] < 50 + 36 and o[0] + o[1] > 50 + 6 and s.y < o[3] + o[2] - 4 and s.y + tall > o[3] + 3 for o in s.things): s.dead += 1; s.runs.append(s.t - s.born); s.over = s.t
        s.draw()
    def draw(s):
        if s.pic is not None and s.t - s.pic.at < 1 / 60: return
        p = np.full((s.H, s.W, 3), 247, np.uint8); base = 135
        for x, y in s.clouds: p[int(y):int(y) + 8, max(0, int(x)):int(x) + 40] = 215
        p[base:base + 1] = 83; tall = 24 if s.low else 44; y = int(base - s.y); p[max(0, y - tall):y, 50:90 if not s.low else 104] = 83; p[max(0, y - tall):max(0, y - tall + 6), 50:60] = 247
        for x, w, h, up in s.things: p[base - up - h:base - up, max(0, int(x)):max(0, int(x + w))] = 83
        p = p.view(worlds.Pic); p.at = s.t; s.pic = p
    def look(s): return s.pic
def runner(seed, secs=60, birds=False):
    w = Track(seed, birds); w.run(.1); me = X.Runner(Tools(w, secs), (70, 115), 'space', 'down' if birds else '')
    try: me.play()
    except Over: pass
    return me, w
def one(job):
    kind, seed = job
    if kind in worlds.KINDS or kind.endswith('@'): me, w, z = paddle(kind, seed); return kind, seed, (w.score, w.deaths, z.score, z.deaths), me.state() + ' | ' + '; '.join(x for _, x in me.log[:5])
    me, w = runner(seed, 60, kind == 'birds'); return kind, seed, (max([*w.runs, w.t - w.born]), w.dead, 0, 0), me.state() + ' | ' + '; '.join(x for _, x in me.log[:4])
if __name__ == '__main__':
    import multiprocessing as P
    t0 = time.time(); names = {'pong@': 'pong with the pointer', 'pong': 'pong with keys', 'bricks@': 'bricks with the pointer', 'bricks': 'bricks with keys', 'blocks_': 'a runner over blocks', 'birds': 'a runner over blocks and under what flies'}; rows = {}
    with P.Pool(min(10, P.cpu_count())) as pool:
        for kind, seed, r, said in pool.imap(one, [(k, i) for k in names for i in range(1, 7)]): rows.setdefault(kind, []).append(r); VERBOSE and print(f'    {kind:8} {seed}: {r[0]:.0f}, {r[1]} lost; nobody: {r[2]}, {r[3]} | {said}')
    for k, q in rows.items():
        got = np.mean(q, 0)
        if k in ('blocks_', 'birds'): longest = [r[0] for r in q]; check(np.median(longest) > 25 and min(longest) > 8, names[k], f'longest runs {[round(x) for x in longest]} s of 60')
        else: check(got[1] < 1.5 and got[3] > 5 and got[0] > (5 if 'pong' in k else 90), names[k], f'{got[0]:.1f} points and {got[1]:.1f} lost in 45 s; nobody there: {got[2]:.1f} and {got[3]:.1f}')
    print(f'({time.time() - t0:.0f} s)', '\nFAILED: ' + ', '.join(bad) if bad else '\nall passed'); sys.exit(bool(bad))
