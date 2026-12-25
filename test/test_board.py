"""Boards that were made up, read back as rows of letters: with lines, without lines, with numbers, on a chessboard, with a bar above; and pictures that are no board at all."""
import os, sys, random, time; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, pc_board as B
from PIL import Image, ImageDraw, ImageFont
bad = 0
def check(name, ok, more=''):
    global bad; bad += not ok; print('ok  ' if ok else 'BAD ', name, more)
class Pic(np.ndarray): x = y = 0
class Eye:  # a window with a board that answers to a click
    def __init__(s, draw, state): s.draw, s.state, s.t = draw, state, 0.0
    def look(s): return np.asarray(s.draw(s.state)).view(Pic)
    def click(s, x, y, button='left'): s.state = s.press(x, y, button)
    def wait(s, secs): s.t += secs
    def now(s): s.t += .001; return s.t
def tiles(rows, size, colours, at=(40, 60), room=(520, 420), gap=2, ground=(200, 200, 200), line=None, sign=None):
    im = Image.new('RGB', room, ground); d = ImageDraw.Draw(im); f = ImageFont.load_default(size * .6)
    for r, w in enumerate(rows):
        for c, v in enumerate(w):
            x, y = at[0] + c * size, at[1] + r * size; d.rectangle((x + gap, y + gap, x + size - gap - 1, y + size - gap - 1), fill=colours.get(v, colours['.']))
            if v.isdigit(): d.text((x + size / 2, y + size / 2), v, fill=(20, 20, 20), font=f, anchor='mm')
            elif sign and v in sign: d.ellipse((x + size * .25, y + size * .25, x + size * .75, y + size * .75), fill=sign[v])
    d.text((10, 8), 'File  Edit  Help      Score 120', fill=(0, 0, 0), font=ImageFont.load_default(15)); return im
def same(got, want):  # the letters may be others, but one for each look
    if len(got) != len(want) or len(got[0]) != len(want[0]): return False
    a, b = {}, {}
    return all(a.setdefault(g, w) == w and b.setdefault(w, g) == g for x, y in zip(got, want) for g, w in zip(x, y))
random.seed(3)
C = {'.': (240, 240, 240), 'R': (200, 40, 40), 'G': (40, 160, 60), 'B': (50, 70, 200), 'Y': (220, 200, 50)}
rows = [[random.choice('RGBY') for _ in range(9)] for _ in range(7)]; b = B.Board(Eye(lambda s: tiles(s, 40, C), rows)); check('coloured tiles, each colour a letter of its own', same(b.rows, rows), f'{len(b.rows)} x {len(b.rows[0])}')
rows = [[random.choice('....1238') for _ in range(9)] for _ in range(8)]; b = B.Board(Eye(lambda s: tiles(s, 42, C, gap=1, ground=(120, 120, 120)), rows)); check('numbers are numbers, and the plain cell is a point', b.rows == rows, '' if b.rows == rows else '\n' + str(b))
rows = [[random.choice('.....XO') for _ in range(8)] for _ in range(8)]
def chess(s):
    im = tiles(s, 44, C, gap=0, sign={'X': (20, 20, 20), 'O': (250, 250, 250)}); q = np.asarray(im).copy()
    for r in range(8):
        for c in range(8): z = q[60 + r * 44:104 + r * 44, 40 + c * 44:84 + c * 44]; (r + c) % 2 and z.__setitem__((z == 240).all(2), (110, 150, 90))
    return Image.fromarray(q)
b = B.Board(Eye(chess, rows)); check('a chessboard: light and dark are both empty', [[v == '.' for v in w] for w in b.rows] == [[v == '.' for v in w] for w in rows], f'{len(b.rows)} x {len(b.rows[0])}')
rows = [['.'] * 6 for _ in range(6)]; e = Eye(lambda s: tiles(s, 50, C, gap=1, ground=(90, 90, 90)), rows)
def press(x, y, button): r, c = int((y - 60) // 50), int((x - 40) // 50); q = [list(w) for w in e.state]; q[r][c] = 'R' if button == 'left' else '3'; return q
e.press = press; b = B.Board(e); d = b.click(2, 4); check('a click tells what has changed', [x[:3] for x in d] == [(2, 4, '.')] and d[0][3] not in '.0123456789', d); d = b.click(5, 0, 'right'); check('and so does the next one', d == [(5, 0, '.', '3')], d); check('the plain cells keep their name', sum(v == '.' for w in b.rows for v in w) == 34); check('where', b.where('3') == [(5, 0)])
check('it lies still', not b.alive(e.wait)); still = e.wait
def blinks(secs): e.t += secs; e.state = [['RG'[int(e.t / .4) % 2] if (r, c) == (0, 0) else v for c, v in enumerate(w)] for r, w in enumerate(e.state)]
def about(secs): e.t += secs; e.state = [['R' if c == int(e.t / .4) % 6 else '.' for c in range(6)] for _ in range(6)]
kept = e.state; check('one cell that blinks does no harm', not b.alive(blinks)); check('where things go from cell to cell by themselves nobody thinks turn by turn', b.alive(about)); e.state = kept; b.look()
t = time.time(); b.look(); check('a second look takes a few thousandths of a second', time.time() - t < .15, f'{1000 * (time.time() - t):.0f} ms')
q = np.zeros((400, 560, 3), np.uint8); q[:] = np.linspace(40, 200, 560)[None, :, None]; im = Image.fromarray(q); d = ImageDraw.Draw(im); [d.ellipse((x, y, x + w, y + w), fill=tuple(random.randrange(256) for _ in range(3))) for x, y, w in ((random.randrange(500), random.randrange(350), random.randrange(8, 60)) for _ in range(14))]; check('a landscape is no board', B.grid(np.asarray(im)) is None)
im = Image.new('RGB', (560, 400), (255, 255, 255)); d = ImageDraw.Draw(im); [d.text((30, 20 + 90 * i), t, fill=(0, 0, 0), font=ImageFont.load_default(20 + 6 * i)) for i, t in enumerate(('A letter of a few words', 'and one more line of it', 'that ends somewhere', 'here'))]; check('a few lines of text are no board', B.grid(np.asarray(im)) is None)
print('all right' if not bad else f'{bad} BAD'); sys.exit(bool(bad))
