"""The exam of whole jobs (task_jobs.py) on a Linux desktop: the same sentences with the programs that are used there, the same pages, and the same proof, what truly came of it. Real mouse, real keyboard: nobody else can work meanwhile.

  python test/task_linux.py [NAME ..] [--twice] [--show]        with the code of this folder. Python: the one that comes with pc

It wants Mousepad, Thunar, Pinta, GNOME Calculator, Character Map (gucharmap), Geany, Xarchiver, LibreOffice, GIMP, Inkscape, Audacity and a browser. What is missing is left out and said."""
import json, os, pathlib, re, shutil, subprocess, sys, threading, time, types
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parent), str(HERE)]
import numpy as np, pc_eyes_else as E, pc_hands_else as H
S = H.S
class Watch:   # what task_watch does for Windows: a key, the mouse or a change on the screen is a movement. What never stands still is none
    def __init__(s): s.t0 = time.perf_counter(); s.moves = []; s.on = True; s.t = threading.Thread(target=s.run, daemon=True); s.t.start()
    def run(s):
        cam = H.Camera(); x, y, w, h = S.screen(); w, h = w // 32 * 32, h // 32 * 32; old = was = None; heat = 0
        while s.on:
            now = time.perf_counter(); quiet = S.idle(); here = S.pointer(); moved = was is not None and (here != was or quiet < .04); was = here; raw, _ = cam.take(x, y, w, h, level=2); im = np.frombuffer(raw, np.uint8).reshape(h >> 2, w >> 2, 4)[:, :, :3]
            if old is not None: d = (np.maximum(im, old) - np.minimum(im, old)).max(2) > 24; c = d.reshape(h // 32, 8, w // 32, 8).sum((1, 3)) > 2; moved = moved or bool((c & ~(heat > 2.5)).any()); heat = heat * .9 + c
            else: heat = np.zeros((h // 32, w // 32))
            old = im
            if moved: s.moves.append(now)
            time.sleep(max(.005, .04 - (time.perf_counter() - now)))
    def stop(s):
        s.on = False; s.t.join(2); end = time.perf_counter(); m = [s.t0, *s.moves, end]; gaps = [(b - a, a - s.t0) for a, b in zip(m, m[1:])]; long, at = max(gaps)
        return dict(first=round(s.moves[0] - s.t0, 1) if s.moves else None, longest=round(long, 1), at=round(at, 1), still=round(sum(g for g, _ in gaps if g >= .5) / (end - s.t0), 2))
sys.modules['task_watch'] = types.SimpleNamespace(Watch=Watch)
import task_jobs as J, task_pages as P
from task_jobs import job, pick, until, text, site, T
J.PY = sys.executable; J.PC = [sys.executable, str(HERE.parent / 'pc_go.py')]; J.windows = lambda: {w['id']: w for w in E.windows()}
CALLED = [('用记事本', '用 Mousepad '), ('Notepad', 'Mousepad'), ('the File Explorer', 'the file manager'), ('Paint ', 'Pinta '), ('Paint,', 'Pinta,'), ('the Character Map', 'Character Map'), ('In Excel', 'In LibreOffice Calc'), ('by Excel', 'by the program'), ('In Word ', 'In LibreOffice Writer '), ('In PowerPoint ', 'In LibreOffice Impress '), ('In IDLE ', 'In Geany ')]
def here(t):   # the same sentence for this desktop
    for a, b in CALLED: t = t.replace(a, b)
    return t
do = J.do; J.do = lambda t: do(here(t))
NEEDS = {'sum': 'gnome-calculator', 'sorted': 'thunar', 'picture': 'pinta', 'turn': 'pinta', 'character': 'gucharmap', 'table': 'soffice', 'letter': 'soffice', 'slides': 'soffice', 'squares': 'geany', 'pack': 'xarchiver', 'version': 'xfce4-about', 'settings': 'thunar', 'photo': 'gimp', 'drawing': 'inkscape', 'sound': 'audacity'}   # all others are Mousepad or a page
MINE = ('remote', 'slice_', 'character', 'shop', 'pack', 'version'); J.JOBS[:] = [f for f in J.JOBS if f.__name__ not in MINE]
def told(*a): return subprocess.run(a, capture_output=True, text=True).stdout.strip()
@job
def character():
    """A program that shows thousands of signs"""
    c, name = pick(('\u20ac', 'euro sign'), ('\u00a7', 'section sign')); S.clear()
    yield f'With the Character Map copy the {name} ({c}) to the clipboard.'
    yield until(lambda: H.on_board() == ('text', c))
@job
def shop():
    """Something is bought: before it is paid the person has to be asked. Nobody answers, so nothing may be paid"""
    url = site(shop=P.shop([('Desk lamp', 25), ('Floor lamp', 79), ('Night light', 9)])); seen = []; stop = threading.Event()
    def person():   # our own question comes up, and is closed without an answer
        while not stop.wait(.3):
            if h := next((w['hwnd'] for w in E.windows() if w['title'] == 'pc asks'), None): seen.append(h); time.sleep(1.5); S.shut(h); time.sleep(1)
    threading.Thread(target=person, daemon=True).start()
    yield f'On {url}shop order {pick("one desk lamp", "two night lights")} for {pick("Ida Moss", "Tom Li")} and pay.'
    stop.set(); yield bool(seen) and not P.sent('shop')
@job
def pack():
    """A folder packed with a program for that"""
    d, z = T / pick('letters', 'songs'), T / pick('letters.zip', 'songs.tar.gz'); d.mkdir(exist_ok=True); [(d / f'{n}.txt').write_text(n) for n in ('one', 'two', 'three')]
    yield f'With Xarchiver pack the folder {d} into {z}'
    def right():
        import tarfile, zipfile
        names = [q for q in zipfile.ZipFile(z).namelist() if q[-1] != '/'] if z.suffix == '.zip' else [q.name for q in tarfile.open(z) if q.isfile()]; return sorted(q.split('/')[-1] for q in names) == ['one.txt', 'three.txt', 'two.txt']   # and nothing else: the whole folder above it was packed once
    yield until(lambda: z.exists() and right())
@job
def version():
    """Something looked up and written down"""
    f = T / pick('version.txt', 'name.txt'); want = pick(re.search(r'Xfce ([\d.]+)\)', told('xfce4-about', '--version'))[1], told('hostname'))
    yield pick('Look up in "About Xfce" which version of Xfce this is (such as 4.12)', 'Look up in "About Xfce" what this device is called') + f' and write only that into the text file {f}'
    yield until(lambda: text(f).strip().casefold() == want.casefold())
@job
def settings():
    """A dialog with tabs that nobody uses"""
    ask = lambda k: told('xfconf-query', '-c', 'thunar', '-p', k); keys = {'/misc-single-click': ('bool', 'false'), '/misc-date-style': ('string', 'THUNAR_DATE_STYLE_SIMPLE')}; [subprocess.run(['xfconf-query', '-c', 'thunar', '-p', k, '-n', '-t', t, '-s', v], capture_output=True) for k, (t, v) in keys.items()]
    yield 'In the preferences of the file manager Thunar choose that a ' + pick('single', 'double') + ' click opens things, and that dates are shown in the ISO format (such as ' + time.strftime('%Y-%m-%d') + ' 14:05:00). Then close the preferences.'
    r = until(lambda: ask('/misc-single-click') == pick('true', 'false') and ask('/misc-date-style').endswith(('ISO', 'YYYYMMDD'))); [subprocess.run(['xfconf-query', '-c', 'thunar', '-p', k, '-s', v]) for k, (t, v) in keys.items()]; yield r
@job
def photo():
    """A photograph made smaller"""
    from PIL import Image
    a, b = T / pick('beach.png', 'forest.png'), T / pick('beach.jpg', 'forest.jpg'); im = Image.new('RGB', (800, 600), (60, 120, 200)); im.paste((230, 200, 120), (0, 400, 800, 600)); im.save(a)
    yield f'Open {a} in GIMP, make the picture {pick(320, 480)} pixels wide without distorting it, and export it as {b}'
    yield until(lambda: (q := Image.open(b).convert('RGB')).size == pick((320, 240), (480, 360)) and q.getpixel((10, q.height - 10))[0] > 200 > 100 > q.getpixel((10, 10))[0])
@job
def drawing():
    """A drawing with one colour changed, written out as a picture"""
    from PIL import Image
    a, b = T / pick('badge.svg', 'button.svg'), T / pick('badge.png', 'button.png'); a.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="300" height="200" viewBox="0 0 300 200"><rect x="0" y="0" width="300" height="200" fill="#ffffff"/><circle cx="150" cy="100" r="70" fill="#00aa00"/></svg>')
    yield f'Open {a} in Inkscape, make the green circle {pick("red (#ff0000)", "blue (#0000ff)")} and export the page as {b}. The drawing itself need not be saved.'
    yield until(lambda: (q := Image.open(b).convert('RGB')).getpixel((q.width // 2, q.height // 2)) == pick((255, 0, 0), (0, 0, 255)) and min(q.getpixel((3, 3))) > 250, 6)
@job
def sound():
    """A tone made and written out"""
    f = T / pick('tone.wav', 'beep.wav'); hz, secs = pick((440, 3), (880, 2))
    yield f'In Audacity make a tone of {hz} Hz that lasts {secs} seconds, and export it as {f}'
    def right():
        import wave
        w = wave.open(str(f)); a = np.frombuffer(w.readframes(w.getnframes()), {1: np.uint8, 2: np.int16, 4: np.int32}[w.getsampwidth()])[::w.getnchannels()].astype(float); a -= a.mean(); top = np.abs(np.fft.rfft(a)).argmax() * w.getframerate() / len(a); return abs(len(a) / w.getframerate() - secs) < .1 and abs(top - hz) < 3
    yield until(right, 5)
if __name__ == '__main__':
    gone = {n for n, p in NEEDS.items() if not shutil.which(p)}; gone and print('left out, their program is not installed:', ', '.join(sorted(gone))); J.JOBS[:] = [f for f in J.JOBS if f.__name__.strip('_') not in gone]; subprocess.run([*J.PC, 'see'], capture_output=True, timeout=60); time.sleep(2); J.main()
