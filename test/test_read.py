"""What is only painted has to be read: small type, letters taken for others, a second look in another size. Pictures are made here, nothing is opened or pressed. Needs Windows' own reader for English."""
import pathlib, sys, time; sys.stdout.reconfigure(encoding='utf-8')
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
# What is to be ready before anybody asks has to be used once: a white picture is given back without a look, and on Linux the reader was still to be loaded, up to fifteen seconds, when it was needed first
seen9 = []; kept9 = M.words; M.words = lambda im, *a: seen9.append(im.convert('L').getextrema()) or []; M.warmed(); M.words = kept9; check('the reader is made ready with a picture on which something is written', seen9 and seen9[0][0] < 100 and seen9[0][1] > 200, seen9)

WORDS = ['Options', 'Continue', 'New folder', 'Level 12', 'Health 85', 'Save as', 'Press any key', 'Directory:', 'Commit message', 'Cancel', 'Apply', 'Browse']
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
box = [x['box'] for x in M.words(im)]; check('no place lies beyond the edge of the picture, not by a hair', all(l >= 0 and t >= 0 and r <= im.width and b <= im.height for l, t, r, b in box))
if sys.platform == 'darwin' and M.NAT:  # there the readers differ: one for Latin and Cyrillic letters, and one for each script of the East, which takes three times as long
    S = M.H.S; asked = []; real = S.seen_in; S.seen_in = lambda *a: asked.append(a[3]) or real(*a); a = M.words(page(14), 'Continue'); S.seen_in = real
    check('a word is looked for by the one reader that knows its letters, and once', asked == [['en-US']] and M.told_by(a, 'Continue'), asked); check('.. another script has another one', [S.tongue(w) for w in (None, 'Save', 'Сохранить', '저장', 'かな')] == ['all', 'en-US', 'en-US', 'ko-KR', 'ja-JP'])
print('all right' if not bad else f'{len(bad)} wrong: {bad}'); sys.exit(bool(bad))
