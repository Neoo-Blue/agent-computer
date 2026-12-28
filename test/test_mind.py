"""How well the pupil (pc_mind) learns games that nobody has made for it: test/worlds.py makes them up. For each kind of game several of them: what it reached in the first half minute and in the second one, beside somebody who presses keys at random.
  python3 test/test_mind.py [KIND ..] [--seeds 100-109] [--secs 60] [-v]"""
import os, random, sys, time; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
import worlds, pc_mind as M

class Tools:  # its thinking costs time in the made-up world as well
    COST = .012
    def __init__(s, w): s.w = w; s.took = []; s.last = time.perf_counter()
    def look(s): return s.w.look()
    def hold(s, k): s.w.hold(k)
    def point(s, x, y): s.w.point(x, y)
    def now(s): return s.w.now()
    def wait(s, d): s.w.run(max(d, .004))
def play(seed, kind, secs=60, say=False):
    w = worlds.World(seed, kind); w.run(.2); m = M.Mind(Tools(w)); marks = []; busy = []
    while w.t < secs:
        a = time.perf_counter(); was = m.rounds; m.round(); d = time.perf_counter() - a
        if m.rounds > was: busy.append(d); w.run(Tools.COST)
        if len(marks) < 1 and w.t >= secs / 2: marks.append((w.score, w.deaths))
    if say: print('\n'.join(f'   {t:5.1f} {x}' for t, x in m.says))
    return m, w, marks[0], (w.score - marks[0][0], w.deaths - marks[0][1]), 1000 * sum(busy) / max(1, len(busy))
def chance(seed, kind, secs=60):
    w = worlds.World(seed, kind); r = random.Random(seed); marks = []; keys = [*w.arrows, w.fire]
    while w.t < secs:
        w.hold('+'.join(r.sample(keys, r.choice((1, 1, 2))))); w.run(r.uniform(.1, .5))
        if len(marks) < 1 and w.t >= secs / 2: marks.append((w.score, w.deaths))
    return marks[0], (w.score - marks[0][0], w.deaths - marks[0][1])
def one(a):
    k, i, secs, say = a
    try: m, w, one, two, ms = play(i, k, secs, say); return k, i, (*one, *two, *(q for z in chance(i, k, secs) for q in z), ms), '' if m.known else 'NOT FOUND'
    except Exception: import traceback; return k, i, (0,) * 9, 'BROKE ' + traceback.format_exc()[-500:]
if __name__ == '__main__':
    import multiprocessing as P
    a = sys.argv[1:]; o = lambda n, d: a[a.index(n) + 1] if n in a else d; lo, hi = map(int, o('--seeds', '100-104').split('-')); secs = float(o('--secs', 60)); kinds = [k for k in a if k.rstrip('@') in worlds.KINDS] or [*worlds.KINDS, 'catch@', 'dodge@', 'pong@', 'bricks@']; jobs = [(k, i, secs, '-v' in a) for k in kinds for i in range(lo, hi + 1)]; rows = {}; many = int(o('--jobs', P.cpu_count()))
    with P.Pool(many, worlds.ends_with_it) as pool:
        for k, i, r, what in (pool.imap(one, jobs) if many > 1 else map(one, jobs)):
            rows.setdefault(k, []).append(r); '-q' in a or print(f'{k:8} {i}: first half {r[0]:5} points {r[1]:3} deaths, second {r[2]:5} {r[3]:3}; by chance {r[4]:5} {r[5]:3}, {r[6]:5} {r[7]:3}; {r[8]:.0f} ms', what, flush=True)
    for k, q in rows.items(): n = len(q); s = [sum(r[i] for r in q) / n for i in range(9)]; better = sum(r[2] > r[6] or r[2] == r[6] and r[3] < r[7] for r in q); print(f'{k:8} mean: {s[0]:6.1f} {s[1]:5.1f} | {s[2]:6.1f} {s[3]:5.1f} || chance {s[4]:6.1f} {s[5]:5.1f} | {s[6]:6.1f} {s[7]:5.1f}   better than chance {better}/{n}   {s[8]:.0f} ms', flush=True)
