"""Films the screen, and cuts the pictures of the README out of the films: all of one size and in one style.

  film.py record FOLDER [fps=10] [box=x,y,w,h]     the whole screen in real time, or this part of it, until the file FOLDER/stop appears (Windows). A part is much less work, and what lies beside it is not even filmed
  film.py cut OUT.gif SCENES.json [fps=10] [mix=0 colours=128: for pictures like photos, which grow too large otherwise] [wide=480: for a game, where all of the picture changes all the time]   960 x 576: the picture, and below it a strip that says what is being done, how much faster the film runs, and the clock of the job
  film.py sheet OUT.gif SHEET.jpg [n=20]     pictures out of it side by side, to look through before anybody else sees them
  film.py look FOLDER SHEET.jpg [from=0] [to=..] [n=20] [box=x,y,w,h]     the same with a film

A film is a folder with 000000.jpg, 000001.jpg .. and film.json: {"times": [the second of each picture], "windows": [[second, [[class, title, [x, y, w, h], [[part, x, y, w, h], ..]], ..]], ..], "end": seconds}.
Films of another recorder fit as well; "windows" may be [[0, []]].

SCENES.json is a list, one after the other:
  {"film": FOLDER, "from": s, "to": s, "says": "..", "box": [x, y, w, h], "speed": 1, "clock": the second of the film at which the job began, "done": the one at which it was over, there the clock stops, "tenths": 1, "cut": [[from, to], ..], "hide": [[x, y, w, h], ..]}
  {"film": FOLDER, "at": [s, s, ..], "each": .25, "says": "..", ..}      single moments, one after the other: for a program that draws its picture anew at every step, take those at which it had come to rest
  {"still": PICTURE, "secs": 1.5, "says": "..", "clock_text": "12:04"}
  {"gif": GIF, "says": "..", "clock_text": ".."}      one that is there already gets the same frame

What is filmed is a fresh agent that got one sentence, or one call in real time. A film that runs faster, or in which something is left out, says so in the strip or in the text beside it.
What tells who the person is gets painted over by itself: their initials in Office and in Paint, and their places and files in the windows for opening and saving, also while such a window comes, goes or moves. Everything else is not:
the titles of terminals, the folders in them, a town on a web page, names in a mail, a round badge with initials in another program, which may be there for a single picture while it starts. So look through every single picture before anybody else does (film.py sheet with n= as many as it has), where a window comes or goes above all."""
import io, json, pathlib, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFile, ImageFilter, ImageFont
WIDE, HIGH, STRIP = 960, 540, 36; INK, WHITE, BLUE, GREY, TRACK = (13, 17, 28), (236, 240, 248), (96, 165, 250), (150, 160, 182), (36, 46, 70); mix = lambda a, b, k: tuple(round(p + (q - p) * k) for p, q in zip(a, b))

# --- filming

def record(folder, fps=10.0, box=None):
    import ctypes as C, ctypes.wintypes as W, queue, threading, time
    sys.path.insert(0, str(pathlib.Path(__file__).parents[1])); import pc_eyes as E, pc_hands as H, pc_live as L
    what = {'SysTreeView32', 'SHELLDLL_DefView', 'Address Band Root', 'ReBarWindow32'}; each_ = C.WINFUNCTYPE(W.BOOL, W.HWND, W.LPARAM)
    def private(h):  # inside a window for opening and saving: the places of the person, the files of the folder it happens to begin in, and its address
        got = []
        def each(k, _):
            b = C.create_unicode_buffer(64); H.U.GetClassNameW(W.HWND(k), b, 64)
            if b.value in what and H.U.IsWindowVisible(W.HWND(k)): r = W.RECT(); H.U.GetWindowRect(W.HWND(k), C.byref(r)); got.append([b.value, r.left - bx, r.top - by, r.right - r.left, r.bottom - r.top])
            return True
        H.U.EnumChildWindows(W.HWND(h), each_(each), 0); return got
    d = pathlib.Path(folder); d.mkdir(parents=True, exist_ok=True); (d / 'stop').unlink(missing_ok=True); bx, by, w, h = box or (0, 0, H.U.GetSystemMetrics(0), H.U.GetSystemMetrics(1)); cam = L.Camera(); q = queue.Queue(40); times, where, seen, last, had = [], [], None, None, None; n = 0
    def keep():  # JPEG without loss of colour: a part that stands still comes out the same bit by bit
        while (job := q.get()) is not None: Image.frombuffer('RGB', (w, h), job[1], 'raw', 'BGRX', 0, 1).save(d / f'{job[0]:06d}.jpg', quality=93, subsampling=0)
    ts = [threading.Thread(target=keep) for _ in range(3)]; [t.start() for t in ts]; C.windll.kernel32.SetPriorityClass(W.HANDLE(-1), 0x8000)  # a little above the others: the film may not stutter while something computes
    began = time.time(); a0 = time.perf_counter(); note = lambda: (d / 'film.json').write_text(json.dumps({'began': began, 'times': times, 'windows': where, 'end': time.perf_counter() - a0}), 'utf-8'); told = 0; print('filming', w, h, flush=True)
    while not (d / 'stop').exists():
        t = time.perf_counter() - a0
        try: p, last = cam.take(bx, by, w, h, after=last, secs=1 / fps)
        except OSError: last = None; time.sleep(.2); continue  # the question of Windows for an administrator, a locked screen
        if p is not None and p != had: q.put((n, p)); times.append(round(time.perf_counter() - a0, 3)); n += 1; had = p
        now = [(v['cls'], v['title'], [round(v['bounds'][k]) - d_ for k, d_ in (('x', bx), ('y', by), ('width', 0), ('height', 0))], private(v['hwnd']) if v['cls'] == '#32770' else []) for v in E.windows() if not v['minimized']]
        if now != seen: where.append((round(t, 3), now)); seen = now
        if t - told > 5: note(); told = t
        time.sleep(max(0, 1 / fps - (time.perf_counter() - a0 - t)))
    [q.put(None) for _ in ts]; [t.join() for t in ts]; note(); print(n, 'pictures in', round(time.perf_counter() - a0, 1), 's')

# --- one picture

def font(size, bold=True):
    for name in (('seguisb.ttf', 'HelveticaNeue.ttc', 'Inter-SemiBold.ttf', 'DejaVuSans-Bold.ttf') if bold else ('segoeui.ttf', 'HelveticaNeue.ttc', 'Inter-Regular.ttf', 'DejaVuSans.ttf')):
        try: return ImageFont.truetype(name, size)
        except OSError: pass
    return ImageFont.load_default(size)
OFFICE = ('OpusApp', 'XLMAIN', 'PPTFrameClass', 'OMain'); FILES = '#32770'; PAINT = 'MSPaintApp'
def badge(im, x, y, r=15):  # the ground beside it over a round badge
    if not (r <= x < im.width - r and r + 1 <= y < im.height - r): return
    ground = im.getpixel((x, y - r - 1)); ring = np.array([im.getpixel((round(x + 9.5 * np.cos(q)), round(y + 9.5 * np.sin(q)))) for q in np.arange(0, 6.28, .4)], int)
    if ring.std(axis=0).max() < 8 and np.abs(ring - ground).max(axis=1).min() > 6: ImageDraw.Draw(im).ellipse((x - r, y - r, x + r, y + r), fill=ground)  # only where there is one
def still(d, f, t):  # the windows for files that are on the picture of this moment although the list of windows does not name them: they fade in and out. What is seen of one is told by how it looks open and how the place looks without it
    T = np.array(f['times']); V = f['windows']; out = []; pic = lambda q: np.asarray(Image.open(d / f'{max(0, int(np.searchsorted(T, q, "right")) - 1):06d}.jpg').convert('RGB'))
    if 'files' not in f:  # each of them once: from when to when it is in the list, its place, its parts
        f['files'] = runs = []; open_ = {}
        for when, ws in V + [[f['end'], []]]:
            here = {(w[1], *w[2]): w for w in ws if w[0] == FILES and w[3:] and w[3]}
            for k in [k for k in open_ if k not in here]: a, w = open_.pop(k); runs.append((a, when, w))
            for k, w in here.items(): open_[k] = (open_[k][0] if k in open_ else when, w)
    for a, b, w in f['files']:
        if a <= t + .05 < b or not a - .6 < t < b + 1.5: continue
        x, y, ww, hh = w[2]; part = lambda q: pic(q)[max(0, y):y + hh:4, max(0, x):x + ww:4].astype(np.float32); open_ = part(min((a + b) / 2, b - .2)); without = part(b + 1.5 if t >= b else a - .6); dif = open_ - without
        if float(((part(t) - without) * dif).sum() / max(1.0, (dif * dif).sum())) > .05: out.append(w)
    return out
def cover(im, windows, hide=(), more=(), near=()):  # MORE: windows for files that are no longer, or not yet, in the list. NEAR: the lists of the moments around it, for a window of Office that is being moved
    for ws in near:
        for cls, title, (x, y, w, h), *_ in ws:
            l, t = x + w - 342, y + 9
            if cls in OFFICE and w > 500 and l >= 0 and y > -4 and not any(q[0] == cls and q[2] == [x, y, w, h] for q in windows): im.paste(im.crop((l, y + 6, l + 192, y + 7)).resize((192, 31)), (l, t))
        for cls, title, (x, y, w, h), *_ in ws:
            if cls == PAINT and w > 500 and not any(q[0] == cls and q[2] == [x, y, w, h] for q in windows): badge(im, x + w - 53, y + 51)
    d = ImageDraw.Draw(im)
    for w in more:
        for name, l, t, ww, hh in w[3]:
            if ww > 4 and hh > 4: d.rectangle((l, t, l + ww, t + hh), fill=im.getpixel((min(max(l + 2, 0), im.width - 1), min(max(t + hh - 3, 0), im.height - 1))))
    d = ImageDraw.Draw(im); hidden = lambda k, l, t, r, b: any(a[2][0] <= l and a[2][1] <= t and a[2][0] + a[2][2] >= r and a[2][1] + a[2][3] >= b for a in windows[:k]); at = lambda x, y: im.getpixel((min(max(int(x), 0), im.width - 1), min(max(int(y), 0), im.height - 1)))
    for k, (cls, title, (x, y, w, h), *parts) in reversed(list(enumerate(windows))):
        if cls in OFFICE and w > 500:
            l, t, r, b = x + w - 342, y + 9, x + w - 150, y + 40
            if l >= 0 and y > -4 and not hidden(k, l, t, r, b): im.paste(im.crop((l, y + 6, r, y + 7)).resize((r - l, b - t)), (l, t))  # the line above it, drawn down: the ground of the title bar changes from left to right
        if cls == PAINT and w > 500 and not hidden(k, x + w - 69, y + 36, x + w - 37, y + 66): badge(im, x + w - 53, y + 51)
        for name, l, t, ww, hh in parts[0] if parts else ():
            if ww > 4 and hh > 4 and not hidden(k, l, t, l + ww, t + hh): d.rectangle((l, t, l + ww, t + hh), fill=at(l + 2, t + hh - 3))
    for x, y, w, h in hide: im.paste(im.crop((x, y, x + w, y + h)).filter(ImageFilter.GaussianBlur(9)), (x, y))
    return im
def fitted(im, box=None):
    if box: im = im.crop((box[0], box[1], box[0] + box[2], box[1] + box[3]))
    k = min(WIDE / im.width, HIGH / im.height); size = (round(im.width * k), round(im.height * k)); size = (WIDE, HIGH) if WIDE - size[0] <= 2 and HIGH - size[1] <= 2 else size
    im = im.resize(size, Image.LANCZOS) if size != im.size else im; o = Image.new('RGB', (WIDE, HIGH), mix(INK, TRACK, .4)); o.paste(im, ((WIDE - size[0]) // 2, (HIGH - size[1]) // 2)); return o
def strip(says, speed, clock, done):
    o = Image.new('RGB', (WIDE, STRIP), INK); g = ImageDraw.Draw(o); g.text((16, STRIP / 2 - 2), says, font=font(18), fill=WHITE, anchor='lm'); x = WIDE - 16
    if clock: x -= g.textlength(clock, font=font(18)); g.text((x, STRIP / 2 - 2), clock, font=font(18), fill=BLUE, anchor='lm'); x -= 14
    if speed and speed > 1: t = f'{speed:g}x faster'; x -= g.textlength(t, font=font(15, False)); g.text((x, STRIP / 2 - 1), t, font=font(15, False), fill=GREY, anchor='lm')
    g.rectangle((0, STRIP - 3, WIDE, STRIP), fill=TRACK); g.rectangle((0, STRIP - 3, round(WIDE * done), STRIP), fill=BLUE); return o
def pictures(scenes, fps):  # (number of the scene, picture, speed, clock, words), one for each moment of the GIF
    films, out = {}, []
    for k, s in enumerate(scenes):
        if 'still' in s: out += [(k, fitted(Image.open(s['still']).convert('RGB'), s.get('box')), s.get('speed'), s.get('clock_text', ''), s['says'])] * round(s['secs'] * fps); continue
        if 'gif' in s:
            g = Image.open(s['gif']); t = 0
            for i in range(g.n_frames):
                g.seek(i); im = None
                while len([1 for o in out if o[0] == k]) / fps < (t + g.info.get('duration', 100)) / 1000 - 1e-6: im = im or fitted(g.convert('RGB'), s.get('box')); out.append((k, im, s.get('speed'), s.get('clock_text', ''), s['says']))
                t += g.info.get('duration', 100)
            continue
        d = pathlib.Path(s['film']); f = films.setdefault(s['film'], json.loads((d / 'film.json').read_text('utf-8'))); T, v, had = np.array(f['times']), s.get('speed', 1), None; moments = [m + .01 for m in s.get('at', ()) for _ in range(max(1, round(s.get('each', .25) * fps)))]; t = 0 if moments else s['from']
        while moments or 'at' not in s and t < s['to'] - 1e-6:
            if moments: t = moments.pop(0)
            if c := next((c for c in s.get('cut', ()) if c[0] <= t < c[1]), None): t = c[1]; continue
            i = max(0, int(np.searchsorted(T, t, 'right')) - 1); w = next((x[1] for x in reversed(f['windows']) if x[0] <= t + .05), f['windows'][0][1])
            if had is None or had[0] != i: had = (i, fitted(cover(Image.open(d / f'{i:06d}.jpg').convert('RGB'), w, s.get('hide', ()), still(d, f, t), [x[1] for x in f['windows'] if t - .9 < x[0] < t + .7]), s.get('box')))
            q = None if s.get('clock') is None else max(0, min(t, s.get('done', t)) - s['clock']); out.append((k, had[1], v, '' if q is None else f'{q:.1f} s' if s.get('tenths') else f'{int(q // 60)}:{int(q % 60):02d}', s['says'])); t += v / fps
    return out

# --- 256 colours, and only what has changed

FIXED = [INK, TRACK, WHITE, BLUE, GREY] + [mix(INK, c, k / 5) for c in (WHITE, BLUE, GREY) for k in range(1, 5)]; BAYER = np.array([[0, 2], [3, 1]])
for _ in range(2): BAYER = np.block([[4 * BAYER, 4 * BAYER + 2], [4 * BAYER + 3, 4 * BAYER + 1]])
BAYER = (BAYER + .5) / 64 - .5; packed = lambda a: (a[..., 0].astype(np.int32) << 16) | (a[..., 1].astype(np.int32) << 8) | a[..., 2]
def palette(ims, many=255):  # MANY colours for one scene: those of the strip, the flat ones exactly as they are, and the rest where the colours of the pictures lie
    a = np.concatenate([np.asarray(i)[::2, ::2].reshape(-1, 3) for i in ims]); u, n = np.unique(packed(a), return_counts=True); o = np.argsort(-n)[:110]; flat = [int(c) for c, m in zip(u[o], n[o]) if m >= len(a) * .0012]; all_ = list(dict.fromkeys(FIXED + [(c >> 16, c >> 8 & 255, c & 255) for c in flat])); rest = a[~np.isin(packed(a), flat)]; want = many - len(all_)
    if len(rest) > 64:
        g_ = np.random.default_rng(1); cell = np.unique(rest >> 3, axis=0) * 8 + 4; r = np.concatenate([rest[g_.integers(0, len(rest), min(len(rest), 40000))], cell[g_.integers(0, len(cell), 20000)].astype(np.uint8)]); g_.shuffle(r);  # a third of it goes to colours that are rare: the eyes in a face are small, and are what one looks at
        side = int(len(r) ** .5); r = r[:side * side]; c = np.array(Image.fromarray(r.reshape(side, side, 3)).quantize(want, Image.MEDIANCUT).getpalette()[:want * 3], np.float32).reshape(-1, 3); r = r.astype(np.float32)
        for _ in range(4): near = np.concatenate([((r[i:i + 8000, None] - c[None]) ** 2).sum(-1).argmin(1) for i in range(0, len(r), 8000)]); total = np.zeros_like(c); np.add.at(total, near, r); m = np.bincount(near, minlength=len(c)); c = np.where(m[:, None] > 0, total / np.maximum(m, 1)[:, None], c)
        all_ += [tuple(int(round(x)) for x in y) for y in c]
    p = np.zeros((255, 3), np.uint8); p[:len(all_[:255])] = all_[:255]; n = len(all_[:255]); g = np.arange(64, dtype=np.float32) * 4 + 2; full = np.stack(np.meshgrid(g, g, g, indexing='ij'), -1).reshape(-1, 3); weigh = np.array([.9, 1.2, .8], np.float32); q = p[:n].astype(np.float32)
    near = np.concatenate([(((full[i:i + 16384, None] - q[None]) * weigh) ** 2).sum(-1).argmin(1) for i in range(0, len(full), 16384)]).astype(np.uint8); exact = np.full(1 << 24, -1, np.int16); exact[packed(p[:n])[::-1]] = np.arange(n)[::-1]; return p, near, exact
def indexed(a, p, near, exact, mix_=14):  # a colour that is not in the palette is mixed from two, in a pattern that stands still
    pick = lambda b: near[(b[..., 0].astype(np.int32) >> 2 << 12) | (b[..., 1].astype(np.int32) >> 2 << 6) | (b[..., 2] >> 2)]; i = pick(a); far = np.abs(a.astype(np.int16) - p[i]).max(-1) > 4
    if mix_ and far.any(): h, w = a.shape[:2]; i = np.where(far, pick(np.clip(a + np.tile(BAYER, (h // 8 + 1, w // 8 + 1))[:h, :w, None] * mix_, 0, 255).astype(np.uint8)), i)
    e = exact[packed(a)]; return np.where(e >= 0, e, i).astype(np.uint8)
def cut(out, scenes, fps=10.0, threshold=7, mix_=14, many=255):
    pics = pictures(scenes, fps); W, H = WIDE, HIGH + STRIP; le = lambda v: int(v).to_bytes(2, 'little'); fp = io.BytesIO(); fp.write(b'GIF89a' + le(W) + le(H) + b'\x70\0\0' + b'!\xff\x0bNETSCAPE2.0\x03\x01\0\0\0'); scene = ref = before = calm = pal = None; frames, sizes = [], {}
    y, x = np.mgrid[0:H, 0:W]; R = 12; far = lambda v, n: np.where(v < R, R - .5 - v, np.where(v >= n - R, v - (n - R) + .5, 0)); cx, cy = far(x, W), far(y, H); corner = (cx > 0) & (cy > 0) & (cx ** 2 + cy ** 2 > R * R)
    for k, (s, im, speed, clock, says) in enumerate(pics):
        a = np.concatenate([np.asarray(im), np.asarray(strip(says, speed, clock, (k + 1) / len(pics)))])
        if s != scene: mine = [q[1] for q in pics if q[0] == s]; pal = palette([mine[round(z * (len(mine) - 1) / 15)] for z in range(16)], many); scene = s; ref = a.copy(); calm = np.zeros(a.shape[:2], np.uint8); change = ~corner
        else: calm = np.where((a == before).all(-1), np.minimum(calm, 9) + 1, 0); d = np.abs(a.astype(np.int16) - ref).max(-1); far_ = d > threshold; change = ((d > 0) if far_.mean() > .3 else far_ | (calm == 2) & (d > 0)) & ~corner; ref[change] = a[change]  # another view is shown whole, and what has come to rest exactly: no shadow of what was there before stays
        before = a
        if not change.any(): frames[-1][1] += 100 / fps; continue
        ys, xs = np.flatnonzero(change.any(1)), np.flatnonzero(change.any(0)); t, b, l, r = ys[0], ys[-1] + 1, xs[0], xs[-1] + 1; frames.append([(l, t, pal[0], np.where(change[t:b, l:r], indexed(a[t:b, l:r], *pal, mix_), 255).astype(np.uint8), s), 100 / fps])
    frames[-1][1] += 100 * scenes[-1].get('hold', 1.2); owed = 0
    for (l, t, p, i, s), cs in frames:
        owed += cs; d = round(owed); owed -= d; h, w = i.shape; at = fp.tell(); used = np.unique(i); used = used[used != 255]; bits = max(2, int(np.ceil(np.log2(len(used) + 1)))); new = np.full(256, len(used), np.uint8); new[used] = np.arange(len(used)); few = np.zeros((1 << bits, 3), np.uint8); few[:len(used)] = p[used]  # only the colours that this picture needs
        fp.write(b'!\xf9\x04\x05' + le(d) + bytes([len(used)]) + b'\0,' + le(l) + le(t) + le(w) + le(h) + bytes([0x80 | bits - 1]) + few.tobytes() + bytes([bits])); q = Image.fromarray(new[i]); q.encoderconfig = (bits, 0); ImageFile._save(q, fp, [('gif', (0, 0, w, h), 0, 'L')]); fp.write(b'\0'); sizes[s] = sizes.get(s, 0) + fp.tell() - at
    fp.write(b';'); pathlib.Path(out).write_bytes(fp.getvalue()); print(out, len(frames), 'pictures,', f'{sum(c for _, c in frames) / 100:.1f} s, {len(fp.getvalue()) / 1e6:.2f} MB; scenes:', ', '.join(f'{k + 1}: {v / 1e6:.2f}' for k, v in sizes.items()))

# --- looking through

def beside(ims, out, across=4): h = ims[0].height; o = Image.new('RGB', (across * ims[0].width, -(-len(ims) // across) * h), 'white'); [o.paste(m, (k % across * m.width, k // across * h)) for k, m in enumerate(ims)]; o.save(out, quality=88)
def sheet(gif, out, n=20, across=4, wide=620): g = Image.open(gif); ims = [(g.seek(round(i * (g.n_frames - 1) / max(1, n - 1))), g.convert('RGB').resize((wide, round(g.height * wide / g.width)), Image.LANCZOS))[1] for i in range(n)]; beside(ims, out, across)
def look(folder, out, begin=0.0, to=1e9, n=20, box=None, across=4, wide=500):
    d = pathlib.Path(folder); f = json.loads((d / 'film.json').read_text('utf-8')); T = np.array(f['times']); to = min(to, f['end']); ims = []
    for k in range(n):
        t = begin + (to - begin) * k / max(1, n - 1); i = max(0, int(np.searchsorted(T, t, 'right')) - 1); im = Image.open(d / f'{i:06d}.jpg').convert('RGB'); im = im.crop((box[0], box[1], box[0] + box[2], box[1] + box[3])) if box else im; im = im.resize((wide, round(im.height * wide / im.width)), Image.LANCZOS); g = ImageDraw.Draw(im); g.rectangle((0, 0, 78, 22), fill=INK); g.text((6, 11), f'{t:.1f} s', font=font(14), fill='yellow', anchor='lm'); ims.append(im)
    beside(ims, out, across); print(len(T), 'pictures', round(f['end']), 's')
if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if '=' not in x]; o = dict(x.split('=', 1) for x in sys.argv[1:] if '=' in x)
    if 'wide' in o: WIDE = int(o['wide']); HIGH = round(WIDE * 9 / 16)
    if a[:1] == ['record']: record(a[1], float(o.get('fps', 10)), tuple(map(int, o['box'].split(','))) if 'box' in o else None)
    elif a[:1] == ['cut']: cut(a[1], json.loads(pathlib.Path(a[2]).read_text('utf-8')), float(o.get('fps', 10)), int(o.get('threshold', 7)), int(o.get('mix', 14)), int(o.get('colours', 255)))
    elif a[:1] == ['sheet']: sheet(a[1], a[2], int(o.get('n', 20)), int(o.get('across', 4)))
    elif a[:1] == ['look']: look(a[1], a[2], float(o.get('from', 0)), float(o.get('to', 1e9)), int(o.get('n', 20)), tuple(map(int, o['box'].split(','))) if 'box' in o else None, int(o.get('across', 4)), int(o.get('wide', 500)))
    else: print(__doc__)
