"""The small programs of the model: they see and press, and can do nothing else. Nothing is opened, nothing is pressed."""
import pathlib, subprocess, sys, time; sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent)); import numpy as np, pc_react as R
# What could take all the time or all the memory, in a single step of C that nobody can stop: tried in a process of its own, which ends itself after ten seconds
MANY = lambda line: 'a = [0] * 50000\n' + (line + '\n') * 14
GREEDY = {'loops in the kinds that isinstance asks about': 'x = isinstance(0, any(0 for _ in range(50000) for _ in range(50000)))', 'a list that grows there': 'a = [1]\nx = isinstance(0, [a.append(0) for _ in a])', 'a long text there': 'x = isinstance(0, (n := len("a" * 50000000)))', 'a list that is lengthened by itself': 'a = [1]\na.extend(map(abs, a))',
          'the same with +=': 'a = [1]\na += map(abs, a)', 'one that doubles with extend': MANY('a.extend(a)'), 'with a star before it': MANY('a.extend(*[a])'), 'with two stars': MANY('a = [*a, *a]'), 'in its own middle': MANY('a[0:0] = a'), 'twice in one line': 'a = [0] * 50000\n' + ', '.join(['a[0:0]'] * 14) + ' = ' + ', '.join('a' * 14), 'with +': MANY('a = a + a'), 'with + inside something else': MANY('a[0] = a[0] + a').replace('[0] * 50000', '[[0] * 50000]').replace('+ a\n', '+ a[0]\n'),
          'with += inside something else': 'a = ["a" * 50000]\nfor i in range(16): a[0] += a[0]', 'many long texts': 'x = ["a" * 49990 + str(i) for i in range(50000)]', 'a little in every picture': 'once: a = []\na.append(["a" * 49900 + str(len(a) * 100 + i) for i in range(100)])', 'a number that is rounded to a place far away': 'x = round(5, -100000000)', 'rows and columns that change places': 'a = [0] * 50000\nx = list(zip(*[a] * 4000))',
          'many sets put together': 'x = set().union(*[range(i * 50000, i * 50000 + 50000) for i in range(400)])', 'what map makes': 'a = [0] * 50000\nx = list(map(list, [a] * 4000))', 'what sorts': 'a = [0] * 50000\nx = sorted([a] * 4000, key=list)', 'the most frequent of many': 'a = list(range(50000))\nx = max(a, key=a.count)', 'a power of a large number, and its rest': 'n = int("f" * 49000, 16)\nx = pow(3, n, n)', 'a text without an end, behind a sign that looks like %%': 'x = "%5%%999999999d" % 5'}
ENDS = {'a list that is lengthened by itself', 'the same with +=', 'a number that is rounded to a place far away'}   # these are worked out to their end
if sys.argv[1:2] == ['greedy']:
    import faulthandler; R.ROOM = 2**28
    for i, code in list(enumerate(GREEDY.values()))[int(sys.argv[2]):]:
        faulthandler.dump_traceback_later(10, exit=True); how = 'it went through'
        try:
            q = R.Program(code)
            for _ in range(400 if code[:4] == 'once' else 1): q.step({})
        except (R.Halt, R.Unclear) as e: how = f'{type(e).__name__}: {e}'
        faulthandler.cancel_dump_traceback_later(); print(i, how, flush=True); q = None
    sys.exit()
bad = []
def check(what, ok, more=''): (ok or bad.append(what)); print('ok   ' if ok else 'WRONG', what, '' if ok else more)
WORDS = ('blobs', 'moving', 'at', 'now', 'hold', 'free', 'press', 'say', 'stop', 'steer', 'to', 'click', 'number')
def refused(code, why):
    try: R.Program(code, WORDS); check('refused: ' + code[:60], False, 'taken')
    except R.Unclear as e: check('refused: ' + code[:60], why in str(e), str(e))
for code, why in (('import os', 'import'), ('open("x")', 'no open()'), ('blobs.__class__', '.__class__'), ('x = ().__class__', '.__class__'), ('def f(): pass', 'functiondef'), ('eval("1")', 'no eval()'), ('__import__("os")', 'there is no __import__()'), ('_x = 1', 'no names with _'),
                  ('class A: pass', 'classdef'), ('x = blobs\nx(1)', 'no x()'), ('for b in blobs((1,2,3)): b.x = 4', 'things have no'), ('(lambda f: f(f))(lambda f: f(f))', 'there is no f()'), ('x = "{0.__class__}".format(1)', '.format()'), ('x = [].__init__()', '__init__'), ('x = blobs.append', 'things have no .append'), ('with 1: pass', 'with'), ('try:\n  x=1\nexcept: pass', 'try'), ('', 'empty'), ('if x', 'line 1')): refused(code, why)
p = R.Program('once: n = 0\nonce:\n    seen = []\n    big = 5\nn = n + 1\nif n > 2 and big == 5:\n    say(f"round {n:.0f}")', WORDS); said = []
for _ in range(4): p.step(dict(say=said.append))
check('names keep their value from one picture to the next', said == ['round 3', 'round 4'], str(said))
p = R.Program('say((3 * 3 + 16) ** .5)', WORDS); said = []; p.step(dict(say=said.append)); check('a root and a square are allowed', said == [5.0], str(said)); p = R.Program('n = 3\nn **= 2\nsay(.5 ** n + 2 ** (n - 8))', WORDS); said = []; p.step(dict(say=said.append)); check('and any power that stays small', said == [2.001953125], str(said))
p = R.Program('once: q = [(0, 0)]\nseen = {(0, 0)}\nn = 0\nway = [(0, 0)]\nwhile way:\n    x, y = way.pop(0)\n    n = n + 1\n    if n > 40: break\n    for a, b in ((1, 0), (0, 1)):\n        c = (x + a, y + b)\n        if c not in seen and c[0] < 5 and c[1] < 5:\n            seen.add(c)\n            way.append(c)\nsay(len(seen))', WORDS); said = []; p.step(dict(say=said.append)); check('a way can be searched for', said == [25], str(said))
t = time.perf_counter()
try: R.Program('while True: pass', WORDS).step({}); check('a loop without an end is ended', False)
except R.Halt as e: check('a loop without an end is ended', time.perf_counter() - t < R.LONG + .5, str(e))
p = R.Program('low = 3\nfar = max(range(5), key=lambda i: -abs(i - low))\nsay(far + len([i for i in range(9) if i > low]))', WORDS); said = []; p.step(dict(say=said.append)); check('a key and a list may use its own names', said == [8], str(said))
try: R.Program('a = 1\nb = a / 0', WORDS).step({}); check('a mistake is told with its line', False)
except R.Unclear as e: check('a mistake is told with its line', 'line 2' in str(e) and 'ZeroDivision' in str(e), str(e))
def frame(ball, bar, W=960, H=600): f = np.zeros((H, W, 3), np.uint8); f[:] = (12, 16, 40); x, y = ball; f[int(y) - 8:int(y) + 8, int(x) - 8:int(x) + 8] = 255; f[560:574, int(bar) - 60:int(bar) + 60] = (0, 224, 224); return f
e = R.Eyes()
for k in range(12): e.take(frame((300 + 4 * k, 200 + 5 * k), 480), k / 50); b = e.blobs((255, 255, 255)); m = e.moving()
check('a thing of a colour is found with its place, size and speed', len(b) == 1 and abs(b[0].x - 344) < 1 and abs(b[0].y - 255) < 1 and abs(b[0].vx - 200) < 8 and abs(b[0].vy - 250) < 8 and b[0].w == 16, str(b))
check('what moves is seen without knowing its colour', len(m) >= 1 and abs(m[0].x - 342) < 14 and abs(m[0].y - 252) < 14, str(m))
f = frame((300, 200), 480); e.take(f, 1); t = time.perf_counter()
for _ in range(20): e.take(f, 1); e.blobs((255, 255, 255)); e.blobs((0, 224, 224), (0, 545, 960, 590)); e.moving()
ms = (time.perf_counter() - t) / 20 * 1000; check(f'three questions to a picture of 960 x 600 take {ms:.1f} ms', ms < 80)
h = R.Eyes(2.0); h.take(f[::2, ::2], 1); b = h.blobs((0, 224, 224)); check('in a picture half as large the places are the same', len(b) == 1 and abs(b[0].x - 480) < 3 and abs(b[0].y - 567) < 3 and abs(b[0].w - 120) < 4, str(b))
# a whole game: something bounces, a bar has to be below it. The program knows only colours, and how quick things are
def play(code, secs=40, seed=1):
    import random; r = random.Random(seed); x, y, vx, vy, bar, t, hits, lost = 480., 300., r.choice((-1, 1)) * r.uniform(150, 420), 260., 480., 0., 0, 0; e = R.Eyes(); held = set(); dt = 1 / 50
    def steer(off, minus, plus, slack=8): held.clear(); held.update({plus} if off > slack else {minus} if off < -slack else ())
    p = R.Program(code, WORDS)
    while t < secs:
        t += dt; x += vx * dt; y += vy * dt; bar = min(900, max(60, bar + 600 * dt * (('right' in held) - ('left' in held))))
        if x < 8 or x > 952: vx = -vx; x = min(952, max(8, x))
        if y < 40: vy = abs(vy)
        if y > 552 and vy > 0:
            if abs(x - bar) < 68: vy = -vy; vx += (x - bar) * 3; hits += 1
            else: lost += 1; x, y, vx = 480., 200., r.choice((-1, 1)) * r.uniform(150, 420)
        e.take(frame((x, max(10, y)), bar), t); p.step(dict(blobs=e.blobs, moving=e.moving, at=e.at, now=t, steer=steer, hold=held.add, free=held.discard, say=lambda *a: None))
    return hits, lost
t = time.perf_counter(); hits, lost = play('''balls = blobs((255, 255, 255), (0, 0, 960, 556))
bars = blobs((0, 224, 224), (0, 545, 960, 590))
if balls and bars:
    b = balls[0]
    goal = b.x
    if b.vy > 20:
        q = (b.x + b.vx * (552 - b.y) / b.vy - 8) % 1888
        goal = (q if q < 944 else 1888 - q) + 8
    steer(goal - bars[0].x, "left", "right", 10)''', 12); check('nine lines play a game nobody has named here', hits >= 3 and not lost, f'{hits} hit, {lost} lost, {time.perf_counter() - t:.1f} s')
p = R.Program('if not blobs((1, 2, 3)): continue\nsay("x")', WORDS); said = []; p.step(dict(blobs=lambda c: [], say=said.append)); p.step(dict(blobs=lambda c: [1], say=said.append)); check('continue means: that is all for this picture', said == ['x'], str(said))
p = R.Program('once: K = {a: a * 2 for a in range(3)}\nn = {a % 2 for a in K}\nm = 3\nm *= 2\nl = [1, 2]\nl[0] *= 5\nsay(len(n) + m + l[0])', WORDS); said = []; p.step(dict(say=said.append)); check('sets and tables can be worked out in one line', said == [13], str(said))
for code, why in (('x = sorted([1], key=lambda a, a: a)', 'duplicate argument'), ('x = ' + '-' * 5000 + '1', 'too deeply nested'), ('x = max([1], key=lambda abs: sorted([abs], key=abs))', 'stands right there'), ('x = [1]\ny = sorted(x, key=x)', 'stands right there'), ('f = lambda x: list(map(f, [x]))', 'stands right there'), ('x = f"{1:1000000000d}"', 'no such formats'), ('x = _rounds()', 'no names with _')): refused(code, why)
p = R.Program('at = blobs((1, 2, 3))\nmin = 3\nrisk = {5: 2, 7: 1}\nbest = min(risk, key=risk.get)\nfar = 10 ** 9\nfirst = next((b for b in at if b > 1), None)\nsay(best + min + (first or 0) + len(list(map(lambda abs: abs(abs), at))), at(1, 2))', WORDS); said = []; p.step(dict(blobs=lambda c: [1, 2], at=lambda x, y: 'there', say=lambda *a: said.append(a))); check('a name of its own may be a word of the language as well, a table may tell which is the smallest', said == [(14, 'there')], str(said))
p = R.Program('once: say(len(balls))\nballs = blobs((1, 2, 3))\nn = len(balls)', WORDS); said = []; p.step(dict(blobs=lambda c: [1, 2], say=said.append)); p.step(dict(blobs=lambda c: [1], say=said.append)); check('what is done once may speak of what the rest finds', said == [2], str(said))
def ended(what, code, why):
    t = time.perf_counter()
    try: R.Program(code, WORDS).step(dict(at=lambda x, y: (0, 0, 0))); check(what, False, 'it went through')
    except (R.Halt, R.Unclear) as e: check(what, why in str(e) and time.perf_counter() - t < 2, f'{e}, after {time.perf_counter() - t:.1f} s')
ended('loops in loops come to an end', 'for a in range(30000):\n    for b in range(30000):\n        if at(a, b) == (1, 2, 3): c = 1', 'seconds of thinking'); ended('a list that grows while it is gone through does as well', 'l = [1]\nfor a in l:\n    if a: l.append(a)', 'beyond all measure'); ended('no number grows without measure', 'n = 7\nfor i in range(12): n = n * n', 'beyond all measure')
ended('no power without measure', 'n = 9\nn **= 99999999', 'beyond all measure'); ended('nor one of a large number', 'n = 10 ** 60\nn = n ** 60', 'beyond all measure'); ended('no list is made that fills the memory', 'x = [0] * 1000000000', 'beyond all measure'); ended('nor a text', 'x = "%1000000000d" % 5', 'no such formats'); ended('nor one with its width beside it', 'x = "%*d" % (1000000000, 5)', 'no such formats'); ended('nor a range', 'x = list(range(1000000000))', 'rounds in one picture'); ended('nor one that doubles', 'l = [1]\nwhile 1: l = l + l', 'beyond all measure')
p = R.Program('once: l = [1]\nl = l + l\nx = [][0]', WORDS); how = []
for _ in range(20):
    try: p.step({})
    except (R.Halt, R.Unclear) as e: how.append(type(e).__name__)
check('what goes wrong in every picture may not grow meanwhile', how[0] == 'Missing' and 'Halt' in how, str(how))

how = {}
while len(how) < len(GREEDY):
    r = subprocess.run([sys.executable, '-X', 'utf8', __file__, 'greedy', str(len(how))], capture_output=True, text=True, encoding='utf-8'); how |= {int(l.split(' ', 1)[0]): l.split(' ', 1)[1] for l in r.stdout.splitlines()}
    if r.returncode or len(how) < len(GREEDY): how[len(how)] = 'NO END: ' + r.stderr[-60:]
for i, what in enumerate(GREEDY): check(f'comes to an end: {what}', how[i][:4] in ('Halt', 'Uncl', 'Miss') or how[i] == 'it went through' and what in ENDS, how[i])

def says(code, times=1):
    said = []; p = R.Program(code, WORDS); [p.step(dict(say=lambda *a: said.append(a), at=lambda x, y: (1, 2, 3), blobs=lambda c: [3, 7], now=0)) for _ in range(times)]; return said
def told(what, code, want, times=1):
    try: got = says(code, times)
    except (R.Unclear, R.Halt) as e: got = str(e)
    check(what, got == want, got)
told('a helper is a lambda with a name, and may use another one', 'once: far = lambda a, b: hypot(a - b, 3)\nnear = lambda a, b: far(a, b) < 5\nl = [5, 40, 8]\nsay(len([a for a in l if near(a, 4)]), max(l, key=lambda a: far(a, 8)))', [(1, 40), (1, 40)], 2); told('and may be what sorts', 'off = lambda b: abs(b - 7)\nsay(min(blobs((1, 2, 3)), key=off))', [(7,)])
for code in ('f = lambda x: f(x)\nf(1)', 'f = lambda x: g(x)\ng = lambda x: f(x)\nf(1)', 'a = lambda x: x\nb = lambda a: a(a)\nb(b)', 'f = lambda x: x\nf = blobs\nf(1)'): refused(code, 'there is no')
refused('f = lambda x: max([x], key=f)\nsay(max([1], key=f))', 'stands right there'); ended('helpers that call each other twice come to an end', '\n'.join(['f0 = lambda x: x'] + [f'f{i} = lambda x: f{i - 1}(x) + f{i - 1}(x)' for i in range(1, 40)] + ['x = f39(1)']), 'rounds'); ended('and so does what sorts by what sorts', 'x = max(range(9000), key=lambda i: max(range(9000), key=lambda j: j))', 'rounds')
for what, code, want in (('a name that nobody needs', 'for _ in range(2): r, _, b = at(1, 1)\nsay(r + b)', (4,)), (':= in a question', 'if (l := blobs((1, 2, 3))): say(len(l))', (2,)), ('return: that is all for this picture', 'for b in blobs((1, 2, 3)):\n    if b > 2:\n        say(b)\n        return\nsay("no")', (3,)), ('a star', 'a, *l = [*blobs((1, 2, 3)), 9]\nsay(max(*l))', (9,)), ('del, and sets put together', 'l = [1, 2, 3]\ndel l[0]\nk = {5} | set(l)\nsay(len(k & {2, 5}))', (2,)),
                         ('all of it a little to the right', '    once: n = 4\n    if n:\n        say(n)', (4,)), ('marks around it', '```python\nn = 4\nsay(n)\n```', (4,)), ('a remark behind once', 'once:  # at the start\n    n = 4\nsay(n)', (4,)), ('words with places for numbers', 'n = 4.26\nsay("off %.1f of %d, %s" % (n, 7, "x"), "%s" % n)', ('off 4.3 of 7, x', '4.26'))):
    said = []
    try: R.Program(code, WORDS).step(dict(say=lambda *a: said.append(a), at=lambda x, y: (1, 2, 3), blobs=lambda c: [3, 7]))
    except R.Unclear as e: said = [str(e)]
    check(f'plain Python: {what}', said == [want], said)
p = R.Program('once: round_ = 0\nround_ += 1\nsay(round_)', WORDS); said = []; [p.step(dict(say=said.append)) for _ in range(3)]; check('a name of its own is never written over', said == [1, 2, 3], str(said))
ended('what returns at once may not grow either', 'l = [1] * 50000\nl = l + l\nreturn', 'beyond all measure')
told('a whole board may be thought through', 'n = 0\nfor a in range(300):\n    for b in range(300): n += 1\nsay(n)', [(90000,)]); told('a lambda may be used on the spot', 'say((lambda a, b: a + b)(2, 3), (lambda u: min(u, 8 - u))(5))', [(5, 3)]); told('one of two words may be used, whichever fits', 'near = lambda a: a < 3\nsay((min if near(2) else max)(4, 9), (sorted if near(5) else near)(1))', [(4, True)]); told('sets that stay as they are may stand in a table', 't = {frozenset([1, 2]): 5}\nsay(t.get(frozenset([2, 1])), pow(2, 3), isinstance(3, int), chr(ord("a") + 1))', [(5, 8, True, 'b')]); refused('(3 if now else say)(1)', 'there is no'); told('texts are put together and taken apart', 'say("".join(k for k in "TB"), "a b".split(), "+".join(["x", "y"]).upper())', [('TB', ['a', 'b'], 'X+Y')]); ended('but not without measure', 't = "x" * 40000\nt = t.join([t, t, t])', 'beyond all measure'); told('a note put together in the old way', 'say("a %.2f of %d" % (1.5, 3))', [('a 1.50 of 3',)])
told('str is a kind of thing as well as a word', 'T = str\nsay(isinstance("a", T), isinstance(1, (T, list)), str.upper("abc"), str(object=5), list(map(str, [1])), isinstance(str(1), str), "ab" == str("ab"))', [(True, False, 'ABC', '5', ['1'], True, True)])
told('None may stand where something sorts or picks', 'say(list(filter(None, [0, 1, 2])), sorted([3, 1], key=None), max([1, 2], key=None))', [([1, 2], [1, 3], 2)]); told('a power may have a rest', 'say(pow(2, 10, 1000), pow(2, 3), round(2.567, 1), round(2.5), round(1234, -2))', [(24, 8, 2.6, 2, 1200)])
told('%% is a sign and no format', 'say("50%% * 2 = %d" % 100, "100%% 200 %s" % "ok", "%d%%" % 5)', [('50% * 2 = 100', '100% 200 ok', '5%')]); told('a long text alone is not joined to anything', 'say(len(",".join(["a" * 50000])))', [(50000,)])
told('a name of its own that is a word of the language is the same one at the beginning and later on', 'once:\n    map = {}\n    round = 0\nmap[1] = 2\nround += 1\nsay(map.get(1, 0), round, max(3, round))', [(2, 1, 3), (2, 2, 3)], 2)
told('what stands in the brackets is worked out once', 'xs = [10, 20, 30]\ni = [0, 1]\nxs[i.pop()] *= 2\nt = {"a": 7}\nt["a"] %= 4\nt["b"] = 3\nt["b"] **= 2\nt["a"] += 1\nsay(xs, i, t)', [([10, 40, 30], [0], {'a': 4, 'b': 9})]); told('a list that two names have grows for both', 'a = [1]\nb = a\na *= 2\na += (3,)\na.extend(x for x in a)\nc = "x"\nd = c\nc *= 3\nsay(b, c, d)', [([1, 1, 3, 1, 1, 3], 'xxx', 'x')])
told('lists are put together in any way', 'a = [1, 2]\na[1:1] = [7]\na[len(a):] = (8 for _ in range(2))\nb = a + [*a, *range(2)]\na[:1] *= 2\nsay(a, b, sum([[1], [2, 3]], [0]), sum([(1,), (2,)], ()), list(zip(*[[1, 2], [3, 4]])), sorted(set().union(*[[1], [2, 1]])), max(*a), "a" + "b" + str(1))', [([1, 1, 7, 2, 8, 8], [1, 7, 2, 8, 8, 1, 7, 2, 8, 8, 0, 1], [0, 1, 2, 3], (1, 2), [(1, 3), (2, 4)], [1, 2], 8, 'ab1')])
told('a table says what is the smallest', 'risk = {5: 2, 7: 1}\na = [3, 9, 9]\nsay(min(risk, key=risk.get), max(a, key=a.count), sorted([[2], [1, 1]], key=len), list(map(max, [[1, 5], [2]])), list(filter(bool, [0, 4])))', [(7, 9, [[2], [1, 1]], [5, 2], [4])]); told('the rows of a board become its columns', 'b = [[i * j for i in range(20)] for j in range(30)]\nsay(len(list(zip(*b))), len(list(map(list, b))), sum(map(sum, b)))', [(20, 30, 82650)])
t = time.perf_counter(); told('many short lists are put together at once', 'say(len(sum([[1]] * 50000, [])))', [(50000,)]); check('and quickly', time.perf_counter() - t < .5, f'{time.perf_counter() - t:.2f} s')
refused('f = lambda x: list((map if x else map)(f, [x]))\nf(1)', 'there is no'); refused('f = lambda x: x\ny = list(map(map, [f], [[1]]))', 'stands right there'); refused('a = [1]\na[0:0], b = a, 1', 'on a line of its own'); refused('a = [1]\nfor a[0:0] in [a, a]: pass', 'on a line of its own')
def frugal(what, code, why='beyond all measure'):
    """What would be far too large is not made first and measured then."""
    import tracemalloc; tracemalloc.start(); how = 'it went through'
    try: R.Program('s = "a" * 50000\n' + code, WORDS).step(dict(say=lambda *a: ' '.join(map(str, a))[:200]))
    except (R.Halt, R.Unclear) as e: how = str(e)
    most = tracemalloc.get_traced_memory()[1]; tracemalloc.stop(); check(what, why in how and most < 2e7, f'{how}, {most / 1e6:.0f} MB')
frugal('long texts are not put into a text many times', 'x = ("%s" * 2000) % ((s,) * 2000)'); frugal('nor by their name', 'x = ("%(a)s" * 2000) % {"a": s}', 'no such formats'); frugal('nor written out', 'x = str([s] * 2000)'); frugal('nor from inside something else', 'x = [[[s] * 50] * 50]\ny = f"it is {x}"'); frugal('nor said', 'say({1: [s] * 2000})'); frugal('nor one after the other', 'x = list(map(str, [[s] * 5] * 2000))'); frugal('nor are long lists put together', 'x = sum([[0] * 50000] * 200, [])')
ended('a set that stays as it is does not grow either', 'x = frozenset(range(50000)) | frozenset(range(50000, 100000))', 'beyond all measure')
told('what is short may be written out', 'say(str(5) + f"{3:>3}{[1]}" + "%d of %s, 100%%" % (3, [1, 2]) + str(), isinstance("a", str), isinstance(1, (str, list)), list(map(str, (1, 2))), max((1, 10, 9), key=str), sum([1, 2]), sum([[1], [2]], []), max([[1], [2, 3]], key=sum), 7 % 4)', [('5  3[1]3 of [1, 2], 100%', True, False, ['1', '2'], 9, 3, [1, 2], [2, 3], 3)])
p = R.Program('once: W = 10; seen = []; seen.append(4)\nK = {"a": 5}\nwide = lambda x: x + W + K["a"] + len(seen)\nsay(wide(1))', WORDS); p.step(dict(say=lambda *a: None)); said = []; q = R.Program('W2 = wide(2)\nsay(W2 + W)', WORDS, p); q.step(dict(say=said.append)); check('one that begins later, in another game, has the tables with which its helpers work', said == [28], said)
def goes_on(old, new):
    """What a program says that takes the place of another one, and what it says when it is started alone the next time."""
    first, second, alone = [], [], []; p = R.Program(old, WORDS); p.step(dict(say=first.append)); q = R.Program(new, WORDS, p); q.after(p); q.step(dict(say=second.append)); R.Program(q.whole, WORDS).step(dict(say=alone.append)); return second, alone, q.whole
one = 'once:\n    ox = 3\n    L = []\n    for i in range(4): L.append(i)\n    X = lambda c: ox + 2 * c\n    Y = lambda c: X(c) + len(L)\n    unused = 5\nsay(Y(1))'
x = goes_on(one, 'say(Y(2))'); check('a better program can use the helpers of the one before it', x[0] == [11], str(x)); check('and is kept with all that it needs of that one, and nothing else', x[1] == [11] and 'unused' not in x[2], str(x))
x = goes_on(one, '    once: X = lambda c: 100\n    say(Y(2) + ox)'); check('what it says itself counts, also when all of it stands a little to the right', x[0] == x[1] == [107] and x[2].count('X = ') == 1, str(x))
x = goes_on('once: last = None\nwall = lambda k: vec[k] > 1\nback = {"left": "right"}\nvec = {"left": 2, "right": 1}\nseen = last\nsay(1)', 'say((back["left"], wall("left"), last))'); check('so are the tables that the one before it wrote down on every picture', x[0] == x[1] == [('right', True, None)] and 'seen' not in x[2], str(x))
x = goes_on('once: n = 3\nbest = 0\nsay(n)', 'once: n = 5\nbest = 1\nsay(n + best)'); check('and what both of them say is not kept twice', x[0] == x[1] == [6] and x[2].count('n = ') == x[2].count('best = ') == 1, str(x))
x = goes_on('once: step = 0; wait = 3\nif step == 0: step = 1; say(step); return\nstep = 4', 'once: wait = 5\nif step == 4: say("four"); return\nif step == 0: step = 1; say((step, wait)); return\nstep = 4'); check('where it stands at the moment is lent as it was at the beginning, though it also sets it itself later on', x[1] == [(1, 5)] and x[2].count('step = 4') == 1, str(x))
x = goes_on('low = lambda x: [v for v in x if v < 9]\nk = [v for v in (3, 4)]\nsay(low(k))', 'say(low([5, 20]))'); check('a helper with a loop inside is lent as well', x[0] == x[1] == [[5]], str(x))
x = goes_on('once: rate = 2; far = 9 / rate\nsay(far)', 'once: rate = 3\nsay(far + rate)'); check('a line that is lent brings along what it needs itself', x[1] == [7.5], str(x))
x = goes_on('once:\n    A = 10\nf = lambda x: A + x\ny = f(1)\nsay(y)', 'once:\n    B = f(5)\nz = B + 1\nsay(z)'); check('a helper that is needed at the very beginning is there by then, also when it starts alone', x[0] == x[1] == [16], str(x))
x = goes_on('TABLE = list(range(5))\nHALF = sqrt(16) / 2\nsay(TABLE)', 'say(TABLE[1] + HALF)'); check('a table that is worked out from fixed numbers is one', x[0] == x[1] == [3.0], str(x))
x = goes_on('x = 1\nsay(x)\nif x == 1: return\nTABLE = [1, 2, 3]', 'say(TABLE[2])'); check('a table to which the one before never came is lent as well', x[0] == x[1] == [3], str(x))
x = goes_on('once: n = 3; seen = [1]\nn += 1\nseen.append(n)\nsay(n)', 'n += 1\nsay((n, seen))'); check('what it has noted meanwhile is not begun anew', x[0] == [(5, [1, 4])] and x[1] == [(4, [1])], str(x))

e = R.Eyes(); e.take(frame((300, 200), 400), 0.0); e.take(frame((310, 200), 400), 0.1); q = [*e.blobs((255, 255, 255)), *e.moving()]
check('what is seen has plain numbers, with which everything can be worked out', q and all(type(v) in (int, float) for b in q for v in (b.x, b.y, b.w, b.h, b.vx, b.vy, b.n, b.left)), str([type(v) for b in q for v in (b.x, b.y, b.w, b.h, b.vx, b.vy, b.n)]))
print(f'{len(bad)} wrong' if bad else 'all right'); sys.exit(bool(bad))
