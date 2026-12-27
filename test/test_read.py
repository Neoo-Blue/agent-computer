"""What is only painted has to be read: small type, letters taken for others, a second look in another size. Pictures are made here, nothing is opened or pressed. Needs Windows' own reader for English."""
import ast, pathlib, re, sys, threading, time, types; sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent)); import pc as M, pc_look
from PIL import Image, ImageDraw, ImageFont
bad = []
def check(what, ok, more=''): print('ok   ' if ok else 'WRONG', what, more); ok or bad.append(what)
s = M.same_words
check('look-alikes are the same', M.likened('0K') == M.likened('OK') and M.likened('Fi1e') == M.likened('File') and M.likened('c0rner') == M.likened('comer'))
for a, b, want in (('Directory', 'Directooc', True), ('Unstaged Changes', 'Unstaged Changcs', True), ('Completed', 'Complete', False), ('Connected', 'Connecting', False), ('Install', 'Uninstall', False), ('Select all', 'Deselect all', False), ('file 12', 'file 13', False), ('Import', 'Export', False), ('Enable', 'Disable', False)):
    check(f'{a} and {b} are {"one" if want else "two"}', M.misread(s(a), s(b)) == want)
line = lambda t: {'name': t, 'role': 'word', 'at': (50, 50), 'box': (0, 40, 100, 60)}
for asked, there in (('Unmute all participants', 'Mute all participants'), ('Import settings', 'Export settings'), ('Turn on notifications', 'Turn off notifications'), ('Sort ascending', 'Sort descending'), ('Install updates', 'Uninstall updates'), ('Show all comments', 'Hide all comments'), ('Level 5', 'Levels'), ('Page 5', 'Pages'), ('\u4fdd\u5b58\u6240\u6709\u66f4\u6539', '\u4e0d\u4fdd\u5b58\u6240\u6709\u66f4\u6539'), ('Delete selected rows', 'Select deleted rows')):
    check(f'{asked} is not pressed on {there}', not M.pick_word([line(there)], asked) and not M.told_by([line(there)], asked))
for asked, there in (('Settings', 'Settlngs'), ('Import settings', 'lmport settlngs'), ('remote', 'rernote'), ('OK', '0K'), ('Initial Commit Message', 'Initial Commit Messagc'), ('Unstaged Changes', 'Unstaged Changcs')):
    check(f'{asked} is found though it was read as {there}', bool(M.pick_word([line(there)], asked)) and M.told_by([line(there)], asked))
for read, others, want in (('Joggle Window', [], 'Toggle Window'), ('Open Becent', ['Open Recent'], 'Open Recent'), ('O Lock Interface', [], 'Lock Interface'), ('Save As...', ['5ave As...'], 'Save As...'), ('A new one', [], 'A new one'), ('Brush', [], 'Brush'), ('Bevel', [], 'Bevel')):
    check(f'{read} in a menu is {want}', M.better_read(read, others) == want, M.better_read(read, others))

# The picture of a window is read once, and then only where something has changed: on Linux all of it takes two seconds. One frame round all changes was nearly the whole window as soon as a title above and a line below had changed
pieces9 = []
def drawn9(*its, size=(1600, 1000)):   # a word is a block of a gray of its own, so that a made-up reader can read it
    im = Image.new('RGB', size, 'white'); d = ImageDraw.Draw(im); [d.rectangle((x, y, x + 79, y + 15), fill=(g,) * 3) for g, x, y in its]; return im
def reader9(im, want=None, other=False):
    pieces9.append((im.size, other)); g = im.convert('L'); return [dict(name=f'w{v}', role='word', box=tuple(map(float, b)), at=((b[0] + b[2]) // 2, (b[1] + b[3]) // 2)) for _, v in g.getcolors() if v != 255 for b in [g.point(lambda q, v=v: 255 * (q == v)).getbbox()]]
def seen9(im, other=False, **k): pieces9.clear(); r = (M.again_read if other else M.reads)(dict(id='w9'), None, im, **k); return sorted((x['name'], *map(int, x['box'][:2])) for x in r), sum(a * b for (a, b), _ in pieces9) / 1.6e6, len(pieces9)
kept9 = M.words, M.NAT, getattr(M, 'H', None); M.words, M.NAT = reader9, True; many = [(20 + i, 100 * (i % 14) + 20, 60 * (i // 14) + 100) for i in range(140)]; as_ = lambda its: sorted((f'w{g}', x, y) for g, x, y in its)
if sys.platform != 'win32': M.H = types.SimpleNamespace(tongue=lambda want: 'all')
for other in (False, True):
    how = ' (the second reading)' if other else ''; M.SIGHT.clear(); one = drawn9(*many); a, part, n = seen9(one, other); check('the first time all of it is read' + how, a == as_(many) and part == 1, (part, n))
    a, part, n = seen9(one.copy(), other); check('nothing when it is the same picture' + how, a == as_(many) and n == 0, n)
    now = [(200, 700, 20), *many, (201, 30, 960)]; a, part, n = seen9(drawn9(*now), other); check('a title above and a line below: only these two' + how, a == as_(now) and part < .05 and n == 2, (part, n, len(a)))
    now[5] = (202, *now[5][1:]); now.pop(60); a, part, n = seen9(drawn9(*now), other); check('one that says something else now, and one that has gone' + how, a == as_(now) and part < .05, (part, n, len(a)))
    was = now[:]; now[20] = (now[20][0], now[20][1] + 40, now[20][2]); a, part, n = seen9(drawn9(*now), other); check('one that has moved by half its width is read as a whole' + how, a == as_(now) and part < .05, (part, n))
    now = [(g if i % 9 else 203 + i // 9, x, y) for i, (g, x, y) in enumerate(now)]; a, part, n = seen9(drawn9(*now), other); check('many small places are no many readings' + how, a == as_(now) and n <= 6, (part, n))
    now = [(g, x, y + 7) for g, x, y in now]; a, part, n = seen9(drawn9(*now), other); check('and when everything has moved, no more than all of it' + how, a == as_(now) and part <= 1 and n <= 5, (part, n))
    rows9 = [(i % 250, 40 + 22 * (i % 60), 20 + 30 * (i // 60)) for i in range(900)]; seen9(Image.new('RGB', (1600, 1000), 'white'), other); dots9 = Image.new('RGB', (1600, 1000), 'white'); [dots9.putpixel((x, y), (0, 0, 0)) for _, x, y in rows9]; t9 = time.time(); seen9(dots9, other); check('hundreds of specks are sorted out in no time' + how, time.time() - t9 < .4, round(time.time() - t9, 2))
M.words, M.NAT, M.H = kept9

# The reader of Linux keeps what it was told last. After one line had been read without looking for where it stands, every picture after it was read that way too and ended in an error
class Keeps9:
    use = dict(use_det=True, use_cls=True, use_rec=True, return_word_box=False)
    def __call__(s, im, **k):
        s.use = {**s.use, **k}; t9 = 'Move to end'; at9 = lambda i: [[10 + 40 * i, 5], [40 + 40 * i, 5], [40 + 40 * i, 20], [10 + 40 * i, 20]]
        return types.SimpleNamespace(txts=[t9], scores=[.99], word_results=[[(w, .99, at9(i)) for i, w in enumerate(t9.split())] if s.use['use_det'] else object()] if s.use['return_word_box'] else None)
fun9 = {n.name: n for n in ast.parse(pathlib.Path(M.__file__).with_name('pc_linux.py').read_text('utf-8')).body if isinstance(n, ast.FunctionDef) and n.name in ('read', 'one_line')}
ns9 = dict(READER=[Keeps9()], ONE_READER=threading.Lock(), EAST=M.EAST, re=re); exec(compile(ast.Module([*fun9.values()], []), 'pc_linux', 'exec'), ns9); im9 = Image.new('L', (200, 30), 255); im9.putpixel((5, 5), 0)
one9 = ns9['read'](im9), ns9['one_line'](im9), ns9['one_line'](im9)
try: two9 = ns9['read'](im9)
except TypeError as e: two9 = e
check('on Linux a picture is read as before after one line has been read', one9[1:] == ('Move to end',) * 2 and one9[0] == two9 and [w[0] for w in one9[0][0]] == ['Move', 'to', 'end'], two9)

# What is to be ready before anybody asks has to be used once: a white picture is given back without a look, and on Linux the reader was still to be loaded, up to fifteen seconds, when it was needed first
seen9 = []; kept9 = M.words; M.words = lambda im, *a: seen9.append(im.convert('L').getextrema()) or []; M.warmed(); M.words = kept9; check('the reader is made ready with a picture on which something is written', seen9 and seen9[0][0] < 100 and seen9[0][1] > 200, seen9)

WORDS = ['Options', 'Continue', 'New folder', 'Level 12', 'Health 85', 'Save as', 'Press any key', 'Directory:', 'Commit message', 'Cancel', 'Apply', 'Browse']
# A window that has closed never answers the question whether it is alive. Whoever has closed a dialog waited three tenths of a second for that, each time
gone7, asked7 = [9.0], []; clock7 = types.SimpleNamespace(monotonic=lambda: now7[0]); now7 = [0.0]
class Event7:
    def __init__(s): s.at = 9.0
    def set(s): s.at = now7[0]
    def is_set(s): return now7[0] >= s.at
    def wait(s, secs): now7[0] = min(now7[0] + max(secs, 0), max(s.at, now7[0])); return s.is_set()
fun7 = [n for n in ast.parse(pathlib.Path(M.__file__).with_name('pc_linux.py').read_text('utf-8')).body if isinstance(n, ast.FunctionDef) and n.name == 'answers']
ns7 = dict(PONG={}, ASKED=[0], atom=str, pings=lambda h: True, bell=lambda: None, there=lambda h: now7[0] < gone7[0], time=clock7, threading=types.SimpleNamespace(Event=Event7)); exec(compile(ast.Module(fun7, []), 'pc_linux', 'exec'), ns7)
def asks7(gone, after):
    now7[0], gone7[0] = 0.0, gone; ns7['tell'] = lambda *a, **k: [setattr(e, 'at', after) for e in ns7['PONG'].values()]; r = ns7['answers'](5, .3); return r, round(now7[0], 2), len(ns7['PONG'])
got7 = asks7(0.05, 9.0), asks7(9.0, 0.1), asks7(9.0, 9.0), asks7(9.0, 0.0); check('a window that closes while it is asked is not waited for any longer, one that is only slow is', got7[0][0] is False and got7[0][1] < .1 and got7[1:] == ((True, .1, 0), (False, .3, 0), (True, 0.0, 0)), str(got7))

def page(size, back=(240, 240, 240), ink=(20, 20, 20)):  # two columns of words, the last ones beside a white field with a frame
    f = pc_look.letters(size) if sys.platform != 'win32' else ImageFont.truetype('segoeui.ttf', size); im = Image.new('RGB', (size * 34, size * 16), back); d = ImageDraw.Draw(im)
    for i, t in enumerate(WORDS): x, y = 12 + i % 2 * size * 17, 10 + i // 2 * round(size * 2.5); d.text((x, y), t, fill=ink, font=f); w = d.textlength(t, font=f); d.rectangle((x + w + 3, y - 1, x + w + size * 5, y + size * 1.5), fill=(255, 255, 255), outline=(120, 120, 120))
    return im
try: M.words(page(20))
except Exception as e: print(f'left out, there is no reader here: {type(e).__name__}: {str(e)[:80]}'); print('all right' if not bad else f'{len(bad)} wrong: {bad}'); sys.exit(bool(bad))
for size, least in ((9, 9), (11, 11), (14, 11), (20, 11), (40, 11)):
    im = page(size); t = time.time(); a = M.words(im); b = M.words(im, None, True); took = time.time() - t; got = [w for w in WORDS if M.told_by(a, w) or M.told_by(b, w)]
    check(f'type of {size} points', len(got) >= least, f'{len(got)} of {len(WORDS)} in {took * 500:.0f} ms each, missing {[w for w in WORDS if w not in got]}')
im = page(12); at = {x['name']: x['at'] for x in M.words(im) if not x.get('part')}; n = M.pick_word(M.words(im), 'Cancel'); want = (12 + 1 * 12 * 17, 10 + 4 * 30); check('it is where it stands, though it was read enlarged', n and abs(n['box'][0] - want[0]) < 4 and abs(n['box'][1] - want[1]) < 8, str(n and n['box']))
# The chosen row of a list that has not got the keyboard: white letters on a light gray, in a white window. The program told nothing of its list, and nobody could read them
def pale(ink, ground):
    f = pc_look.letters(16) if sys.platform != 'win32' else ImageFont.truetype('segoeui.ttf', 16); im = Image.new('RGB', (900, 300), 'white'); d = ImageDraw.Draw(im); d.rectangle((280, 100, 693, 122), fill=(ground,) * 3); d.text((300, 100), 'cube.stl', font=f, fill=(ink,) * 3)
    for y, t in ((60, 'Name of the part'), (140, 'Print settings')): d.text((300, y), t, font=f, fill=(20, 20, 20))
    return im
for ink, ground in ((255, 217), (255, 230), (255, 240), (215, 255), (90, 60), (75, 45)):
    im = pale(ink, ground); got = M.words(im) + M.words(im, None, True); check(f'letters as light as {ink} on a ground of {ground}', M.told_by(got, 'cube.stl') and M.told_by(got, 'Print settings'), sorted({x['name'] for x in got}))
# The larger a window, the less its small type was enlarged, and in one as wide as 3400 points it was not at all: every fourth word was missing
if sys.platform == 'win32':
    import random; r = random.Random(3); im = Image.new('RGB', (3418, 1377), (250, 250, 250)); d = ImageDraw.Draw(im); said = []; MANY = 'Account Address Amount Archive Balance Border Budget Calendar Category Chapter Comment Contents Customer Delivery Details Document Download Editor Filter Folder Header History Invoice Language Library Margin Message Monthly Number Office Paragraph Picture Preview Product Project Quarter Receipt Region Review Search Section Shipping Speaker Storage Summary Template Transfer Version Volume Weekly'.split()
    for y in range(20, 1340, 52):
        for x in range(20, 3300, 230): t = r.choice(MANY); a, b = x + r.randrange(90), y + r.randrange(20); d.text((a, b), t, font=ImageFont.truetype(r.choice(('segoeui.ttf', 'arial.ttf', 'calibri.ttf')), r.choice((12, 12, 13, 14))), fill=(r.choice((0, 30, 96)),) * 3); said.append((t, a, b))
    t9 = time.time(); got = M.words(im); took = time.time() - t9; hits = sum(any(x['name'].strip() == t and abs(x['box'][0] - a) < 14 and abs(x['box'][1] - b) < 16 for x in got) for t, a, b in said); check('small type in a window 3400 points wide', hits > .88 * len(said), f'{hits} of {len(said)} in {took:.2f} s')
box = [x['box'] for x in M.words(im)]; check('no place lies beyond the edge of the picture, not by a hair', all(l >= 0 and t >= 0 and r <= im.width and b <= im.height for l, t, r, b in box))
if sys.platform == 'darwin' and M.NAT:  # there the readers differ: one for Latin and Cyrillic letters, and one for each script of the East, which takes three times as long
    S = M.H.S; asked = []; real = S.seen_in; S.seen_in = lambda *a: asked.append(a[3]) or real(*a); a = M.words(page(14), 'Continue'); S.seen_in = real
    check('a word is looked for by the one reader that knows its letters, and once', asked == [['en-US']] and M.told_by(a, 'Continue'), asked); check('.. another script has another one', [S.tongue(w) for w in (None, 'Save', 'Сохранить', '저장', 'かな')] == ['all', 'en-US', 'en-US', 'ko-KR', 'ja-JP'])
print('all right' if not bad else f'{len(bad)} wrong: {bad}'); sys.exit(bool(bad))
