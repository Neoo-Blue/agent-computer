"""How quickly the loop with a REAL model learns a game that nobody has ever seen: test/worlds.py makes them up, with other figures, colours, keys and rules for every number. No screen is
needed, but the model is: it counts towards the plan. Beside it somebody who presses keys at random.
  python test/play_made.py catch 100 [--secs 60] [--log]"""
import io, os, pathlib, random, sys, time; sys.stdout.reconfigure(encoding='utf-8'); HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parent), str(HERE)]
import numpy as np, pc_orders, pc_task as T, pc_think, pc_react as R, pc_live as V, worlds
from PIL import Image
BIG = 3
class Screen:
    """A made-up game in a window, three times as large, that goes on while the model thinks."""
    def __init__(s, seed, kind): s.g = worlds.World(seed, kind); s.g.run(.3); s.zero = time.perf_counter() - s.g.t; s.reel = V.Film(); s.down = set(); s.due = {}; s.marks = []; s.ran = None; s.play = None
    def go(s):
        t = time.perf_counter() - s.zero
        for k, at in list(s.due.items()):
            if time.perf_counter() >= at: del s.due[k]; s.lift(k)
        s.g.run(max(0, t - s.g.t)); s.marks.append((t, s.g.score, s.g.deaths)); return np.asarray(s.g.look())
    def press(s, k): s.down.add(k); s.g.hold('+'.join(s.down)); s.reel.did(k)
    def lift(s, *ks): s.down -= set(ks or s.down); s.g.hold('+'.join(s.down))
    def now(s): return time.perf_counter()
    def nap(s, secs): time.sleep(secs); s.go()
    def windows(s): return [T.Window('g', 'A game', 'game', 'window', (0, 0, s.g.W * BIG, s.g.H * BIG))]
    def start(s, ws): return ws[0], s.things(ws[0])
    def things(s, w, words=False, told=None, secs=None): s.go(); return [T.Thing('text', f'{s.g.word} {s.g.score}', box=(12, 4 if not s.g.below else (s.g.H - 16) * BIG, 200, 40), read=True)]
    def named(s, job): return None
    def quick(s, w, name): return None
    def holds(s, w, t): return None
    def cursor(s, w): return None
    def place_of(s, w): return 'game'
    def surprises(s, expected=()): return []
    def refused(s, *a): return ''
    def to_front(s, w): pass
    def spoken(s, w, x, y): return x, y
    def glimpse(s, w): return s.go().copy()
    def changed(s, w, was, but=None): return bool((s.go() != was).any())
    def mark(s, w): return s.g.pictures
    def settled(s, w): return True
    def settle(s, w, secs): s.hold([], .2)
    def blind(s, w, things): return True
    touched = 0; cost = {}
    def hidden(s): return set()
    def reveal(s, w, name): return False
    def site(s, w): return ''
    def twice(s, keys): return False
    def waited(s): return 0
    def typed(s, *a): return ''
    def let_go(s, end=True): s.due.clear(); s.play = None; s.lift()
    def jpeg(s, im, q=80): f = io.BytesIO(); im.save(f, 'JPEG', quality=q); return f.getvalue()
    def picture(s, w, part=None):
        p = s.jpeg(Image.fromarray(np.repeat(np.repeat(s.go(), BIG, 0), BIG, 1))); im = s.reel.sheet(secs=4, many=10); return [p, s.jpeg(im.convert('RGB'))] if im is not None else p
    film = picture
    def hold(s, ks, secs):
        for k in ks: s.press(k)
        end = time.perf_counter() + secs
        while time.perf_counter() < end: time.sleep(.015); p = s.go(); s.reel.saw(p, time.perf_counter())
        s.lift(*ks)
    def keys(s, ks): [s.hold([k], .06) for k in ks]
    def click(s, x, how): s.g.point(x.box[0] / BIG, x.box[1] / BIG); s.hold(['mouse'], .05)
    def grain(s, w): return float(BIG)
    def frame(s, w, after):
        time.sleep(.004); p = s.go(); at = s.g.look().at
        if after == at: return None, after
        s.reel.saw(p, time.perf_counter()); return p, at
    def words(s, w, eyes, say):
        if s.ran is None: s.ran = time.perf_counter() - s.zero
        def free(*ks): s.lift(*ks)
        def tap(k): s.press(k); s.due[k] = time.perf_counter() + .045
        def steer(off, a, b, near=8):
            go, other = (b, a) if off > 0 else (a, b)
            if other in s.down: s.lift(other)
            if abs(off) > near: go in s.down or s.press(go)
            elif go in s.down: s.lift(go)
        def click(x, y): s.g.point(x / BIG, y / BIG); tap('mouse')
        def stop(t='over'): raise R.Halt(str(t))
        return dict(blobs=eyes.blobs, moving=eyes.moving, at=eyes.at, hold=s.press, free=free, press=tap, steer=steer, to=lambda x, y: s.g.point(x / BIG, y / BIG), click=click, number=lambda a: s.g.score if a[0] < s.g.W * BIG / 2 else 5 - s.g.deaths % 6, say=lambda *a: say(' '.join(map(str, a))[:200]), stop=stop, now=time.perf_counter() - s.zero)
def chance(seed, kind, secs):
    w = worlds.World(seed, kind); r = random.Random(seed); keys = [*w.arrows, w.fire]; half = None
    while w.t < secs:
        w.hold('+'.join(r.sample(keys, r.choice((1, 1, 2))))); w.run(r.uniform(.1, .5))
        if half is None and w.t >= secs / 2: half = w.score, w.deaths
    return half, (w.score - half[0], w.deaths - half[1])
if __name__ == '__main__':
    a = sys.argv[1:]; secs = float(a[a.index('--secs') + 1]) if '--secs' in a else 60; kind, seed = a[0], int(a[1]); m = pc_think.Mind(pc_orders.GUIDE); w = Screen(seed, kind); log = []
    say = m.say; m.say = lambda t, p=None: (log.append(f'--- {time.perf_counter() - w.zero:.1f} s, told: {t[:700]}'), say(t, p))[1]; nxt = m.next
    def heard(x=None):
        r = nxt(x); r and log.append(f'{time.perf_counter() - w.zero:6.1f} {r[1]}'); return r
    m.next = heard; t = T.Task(f'Play this game for {secs:.0f} seconds and get as many points as you can. Nobody has explained it, and you do not know its keys.', w, m, say=lambda *a: None, limit=secs); out = t.run(); m.close()
    half = next((x for x in w.marks if x[0] >= secs / 2), w.marks[-1]); end = w.marks[-1]; c = chance(seed, kind, secs)
    if '--log' in a: print('\n'.join(log))
    print(f'{kind} {seed}: a program runs after {w.ran and round(w.ran, 1)} s; first half {half[1]} points {half[2]} deaths, second half {end[1] - half[1]} points {end[2] - half[2]} deaths; by chance {c[0][0]} {c[0][1]}, {c[1][0]} {c[1][1]}; {out.turns} turns, {out.beats} rounds; {out.said[:80]}')
