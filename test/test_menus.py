"""The way through the title of a game, on titles made up here: the mark is a colour, an arrow, a bar or a larger letter, it goes on from the last entry to the first one or it does not, and the title may have the colour of the mark.
  python3 test/test_menus.py [-v]"""
import os, random, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), HERE]
import numpy as np, pc_mind as M, worlds
from PIL import Image, ImageDraw, ImageFont

class Pic(np.ndarray): x = y = 0
class Title:
    """What a game shows before it begins. It listens to the keys, or to the mouse, or to both"""
    def __init__(s, seed):
        r = s.r = random.Random(seed); s.t = 0.0; s.chosen = None; s.taps = []; s.how = ('colour', 'arrow', 'bar', 'larger')[seed % 4]; s.beside = seed % 5 == 4; s.round = r.random() < .6; s.mouse = r.random() < .3; s.size_ = r.choice(((640, 480), (800, 600), (1280, 800)))
        one = r.choice(('one player', 'Start Game', 'New Game', 'PLAY', 'Single Player')); rest = r.sample(['two players', 'hall of fame', 'configure', 'about', 'High Scores', 'Options', 'Help', 'Credits'], r.randint(2, 4)); s.its = [one, *rest, r.choice(('Quit', 'exit game', 'Exit'))]
        if r.random() < .3: s.its[0], s.its[1] = s.its[1], s.its[0]
        s.want = s.its.index(one); s.at = r.randrange(len(s.its)); s.ground = r.choice(((0, 0, 0), (20, 30, 70), (230, 230, 220), (60, 20, 20))); dark = sum(s.ground) < 380; s.plain = r.choice(((60, 230, 40), (230, 230, 230), (90, 160, 255)) if dark else ((20, 20, 20), (30, 60, 160))); s.lit = r.choice(((255, 230, 40), (255, 80, 60)) if dark else ((200, 30, 30), (0, 130, 40))); s.name = r.choice(('Dodging Diamonds BETA', 'WORMS OF DOOM', 'Rocket')); s.name_c = r.choice((s.lit, s.plain, (200, 120, 200)))
        f = s.size_[1] // 28; s.f, s.g = ImageFont.load_default(f), ImageFont.load_default(int(f * 1.3)); s.boxes = []; W, H = s.size_; y = H * .3; x = W * .08; left = r.random() < .5
        for n in s.its:
            w = s.f.getlength(n)
            if s.beside: s.boxes.append((int(x), int(H * .5), int(x + w), int(H * .5 + f * 1.2))); x += w + 2.2 * f
            else: x_ = W * .4 if left else (W - w) / 2; s.boxes.append((int(x_), int(y), int(x_ + w), int(y + f * 1.2))); y += f * r.choice((1.5, 1.5, 2.3))
    def now(s): return s.t
    def wait(s, d): s.t += max(d, .004)
    def size(s): return s.size_
    def look(s):
        s.t += .01; im = Image.new('RGB', s.size_, s.ground); d = ImageDraw.Draw(im); f = s.f.size
        if s.chosen is not None: d.rectangle((50, 50, 300, 300), fill=(90, 90, 200)); return np.array(im).view(Pic)
        d.text((s.size_[0] * .4, s.size_[1] * .3 - 2 * f), s.name, font=s.f, fill=s.name_c)
        for i, (n, b) in enumerate(zip(s.its, s.boxes)):
            on = i == s.at
            if on and s.how == 'bar': d.rectangle((b[0] - f, b[1] - 1, b[2] + f, b[3] + 1), fill=tuple((v + 128) // 2 if v < 128 else v // 2 for v in s.ground))
            if on and s.how == 'arrow': d.polygon([(b[0] - f * 1.4, b[1] + 2), (b[0] - f * .5, (b[1] + b[3]) / 2), (b[0] - f * 1.4, b[3] - 2)], fill=s.plain)
            d.text(b[:2], n, font=s.g if on and s.how == 'larger' else s.f, fill=s.lit if on and s.how == 'colour' else s.plain)
        return np.array(im).view(Pic)
    def read(s): s.t += .3; return [] if s.chosen is not None else [(s.name, (int(s.size_[0] * .4), int(s.size_[1] * .3 - 2 * s.f.size), int(s.size_[0] * .4 + s.f.getlength(s.name)), int(s.size_[1] * .3 - .8 * s.f.size))), *zip(s.its, s.boxes)]
    def tap(s, k):
        s.taps.append(k); s.t += .03; n = len(s.its); by = {('right' if s.beside else 'down'): 1, ('left' if s.beside else 'up'): -1}.get(k)
        if by: s.at = (s.at + by) % n if s.round else min(n - 1, max(0, s.at + by))
        if k in ('enter', 'space') and s.chosen is None: s.chosen = s.at
    def click(s, x, y): s.t += .03; i = next((i for i, b in enumerate(s.boxes) if b[0] <= x <= b[2] and b[1] <= y <= b[3]), None); s.chosen = i if s.mouse and i is not None and s.chosen is None else s.chosen
    def menus(s): return []
class Locked:
    """A game behind a menu whose letters nobody can read. It begins with a click at one place; SAID: when somebody who sees the picture tells that place, in seconds."""
    class Over(Exception): pass
    def __init__(s, seed, said=None, end=40): s.w = worlds.World(seed, 'catch'); s.w.run(.2); s.open = False; s.said = said; s.end = end; s.g = M.Game(s); r = random.Random(seed); s.box = r.randint(20, s.w.W - 90), r.randint(60, s.w.H - 40); s.since = None
    def now(s): return s.w.t
    def wait(s, d):
        s.w.run(max(d, .004))
        if s.said and s.w.t > s.said: s.said = None; s.g.help('click', (s.box[0] + 30, s.box[1] + 8))
        if s.g.stage == 'plays' and s.since is None: s.since = s.w.t
        if s.w.t > s.end or s.since and s.w.t > s.since + 1: raise s.Over
    def look(s):
        s.w.run(.012)
        if s.open: s.p = s.w.look(); return s.p
        p = np.full((s.w.H, s.w.W, 3), 40, np.uint8); p[20:40, 30:200] = 200; x, y = s.box; p[y:y + 16, x:x + 60] = (90, 160, 90); s.p = p = p.view(worlds.Pic); p.at = s.w.t; return p
    def hold(s, k): s.open and s.w.hold(k)
    def point(s, x, y): s.open and s.w.point(x, y)
    def tap(s, k): s.hold(k); s.w.run(.05); s.hold('')
    def click(s, x, y): s.w.run(.03); s.open = s.open or 0 <= x - s.box[0] < 60 and 0 <= y - s.box[1] < 16
    def read(s): s.w.run(.3); return []
    def size(s): return s.w.W, s.w.H
    def menus(s): return []
    def plays(s):
        try:
            s.g.play()
            if s.said: s.w.run(max(0, s.said - s.w.t)); way = s.g.way; s.g = M.Game(s); s.g.way = way; s.g.help('click', (s.box[0] + 30, s.box[1] + 8)); s.said = None; s.g.play()  # it had given up by itself: whoever helps later begins with that
        except s.Over: pass
        return s.since
def led(say):  # somebody helps once, and never again
    bad = 0
    for seed in range(100, 108):
        a = Locked(seed, 9); one = a.plays(); b = Locked(seed); b.g.old = {**a.g.kept(), 'window': list(b.size())}; two = b.plays(); c = Locked(seed, end=20); alone = c.plays(); ok = one and one < 22 and two and two < 8 and not alone; bad += not ok
        if say or not ok: print('ok  ' if ok else 'BAD ', seed, 'told after 9 s, plays after', one and round(one, 1), '| the next time after', two and round(two, 1), '| never told:', alone, a.g.way, a.g.log[-4:])
    print(f'{bad} of 8 could not be led' if bad else 'all right: told once, it finds the way by itself the next time'); return bad
if __name__ == '__main__':
    bad = led('-v' in sys.argv); secs = []
    if bad: sys.exit(1)
    for seed in range(300):
        w = Title(seed); g = M.Game(w); g.begin(); ok = w.chosen == w.want; bad += not ok; secs.append(w.t)
        if not ok or '-v' in sys.argv: print('ok  ' if ok else 'BAD ', seed, w.how, 'side by side' if w.beside else '', 'round' if w.round else 'not round', w.its, 'wanted', w.want, 'chosen', w.chosen, w.taps, f'{w.t:.1f} s')
    print(f'{bad} of {len(secs)} wrong' if bad else f'all right, {sum(secs) / len(secs):.1f} s each'); sys.exit(bool(bad))
