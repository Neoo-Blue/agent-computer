"""What an agent gets to see: pictures of windows and the words that belong to them, put together into one picture. So one answer holds what was done and what came of it.

Claude Code shows the output of a command as a picture when it is nothing but a picture, written as data:image/jpeg;base64,... Nothing else may be in it then, so the report of the steps
stands below the picture. For all others the words are printed as always, and the picture is a file."""
import base64, glob, io, math, os, re, sys, time

MOST = 1568  # how wide a picture is at most: enough to read small letters, and it does not cost more than it has to
GAP = 6
SHARP, OLDER = (2576, 4784), (1568, 1568)  # what a model gets to see as it is: so many points along the longer side, so many pieces of 28 x 28. What is larger is made smaller before the model sees it, and nobody tells: every place it names would be wrong. From Claude 4.7 on, and before
BEFORE_47 = re.compile(r'claude-(instant|[123]\b|[a-z]+-(3|4-[0-6]\b|4-20))')
TOLD = {}
def room(since=None):  # SINCE: when this call began. which of the two. The surroundings may name the model; else the record of the session does, for everybody who works in it at the moment. Nothing but that name is read
    if m := os.environ.get('PC_MODEL'): return OLDER if BEFORE_47.search(m) else SHARP
    s = os.environ.get('CLAUDE_CODE_SESSION_ID') or ''; now = time.time(); was = TOLD.get(s)
    if was and now - was[0] < 20: return was[1]
    r = None; since = since or now
    if re.fullmatch(r'[\w-]{8,64}', s):
        home = os.path.join(os.environ.get('CLAUDE_CONFIG_DIR') or os.path.expanduser('~/.claude'), 'projects', '*', s)
        for f in glob.glob(home + '.jsonl') + glob.glob(os.path.join(home, 'subagents', '**', '*.jsonl'), recursive=True):
            try:
                if since - os.path.getmtime(f) > 180: continue
                with open(f, 'rb') as h: h.seek(max(0, os.path.getsize(f) - 300000)); names = re.findall(rb'"model":"(claude-[\w.-]+)"', h.read())
                if names: r = OLDER if r is OLDER or BEFORE_47.search(names[-1].decode()) else SHARP
            except OSError: pass
    if r is None: return OLDER if BEFORE_47.search(os.environ.get('ANTHROPIC_MODEL') or '') else SHARP  # nobody else knows it
    TOLD[s] = now, r; return r
def highest(width, room):  # how high a picture of this width may be
    c = math.ceil(width / 28); return min(room[0] // 28, room[1] // c) * 28 if c * 28 <= room[0] else 0

def letters(size, text=''):
    from PIL import ImageFont
    for f in (('msyh.ttc', 'segoeui.ttf') if re.search('[\u2e80-\ud7ff\uf900-\uffef]', text) else ('segoeui.ttf', 'msyh.ttc')) if sys.platform == 'win32' else ('Arial Unicode.ttf', 'PingFang.ttc', 'NotoSansCJK-Regular.ttc', 'DejaVuSans.ttf'):
        try: return ImageFont.truetype(f, size)
        except OSError: pass
    return ImageFont.load_default(size)

PLAIN = re.compile(r'^(\[[^\]]*\] )?\d+ (ok( \((?!it says|the field is called|in the background|done once more|it was not ready)[^)]*\))*|open|already open): (?!.*administrator)')  # nothing but that it went well. Whatever else stands there has to be read
def short(said):  # of a report only what has to be read: that a step went well is said by the number of steps
    return [l.rstrip() for l in said.splitlines() if l.strip() and not PLAIN.match(l) and not l.startswith('worth keeping?') and not re.fullmatch(r'(\[[^\]]*\] )?\d+ (look|shot|pause)\b.*', l)]

def wrap(rows, font, width):  # between two words where there are any; Chinese has none, and an address neither
    out = []
    for r in rows:
        rest, in_ = r.expandtabs(4), ''
        while True:
            t = in_ + rest[:500]; a, b = 0, len(t)
            while a < b:
                m = (a + b + 1) // 2; a, b = (m, b) if font.getlength(t[:m]) <= width else (a, m - 1)
            k = max(1, a - len(in_))
            if k >= len(rest): out.append(in_ + rest); break
            gap = rest.rfind(' ', 0, k + 1); k = gap if gap > .4 * k else k; out.append(in_ + rest[:k].rstrip()); rest, in_ = rest[k:].lstrip(), '    '
    return out

def fit(sizes, width, height, bar):  # in how many columns do the pictures become largest? (columns, scale)
    n = len(sizes); w, h = max(s[0] for s in sizes), max(s[1] for s in sizes); best = (0, 1)
    for c in range(1, n + 1):
        r = math.ceil(n / c); best = max(best, (min((width - GAP * (c - 1)) / c / w, ((height - GAP * (r - 1)) / r - bar) / h), c))
    return best[1], best[0]

def sheet(pics, said='', bad=False, before='', space=SHARP, whole=None):
    """PICS: [(picture, what stands above it, how much it may be enlarged)], 1: a page, whose points are told as they are seen: it stays as it is where there is room. SPACE: what the model sees as it is. WHOLE: a file for the text when there is no room for all of it.
    The sheet, and for every picture where it lies on it: (left, top, right, bottom)."""
    from PIL import Image, ImageDraw
    old = [l.rstrip() for l in re.sub(r'\x1b\[[0-9;?]*[A-Za-z]', '', before).splitlines() if l.strip()]; rows = [(l, 1) for l in old] + [(l, 0) for l in short(said)]; one = len(pics) == 1; bar = 0 if one else 22; font = letters(16, said + before); step = 22; edge = min(MOST, space[0])
    if one: w, h = pics[0][0].size; z = min(edge / w, edge * .8 / h, pics[0][2]); cols = 1
    else: cols, z = fit([p[0].size for p in pics], edge, edge * .85, bar); z = min(z, *(p[2] for p in pics))
    if len(rows) > 120: rows = rows[:60] + rows[-60:]  # every row is a line at least, and more than 117 fit nowhere
    rows = [(r if len(r) < 60000 else r[:30000] + ' ... ' + r[-30000:], k) for r, k in rows]; least = sum(max(1, math.ceil(len(r) / 500)) for r, _ in rows); page = any(p[2] == 1 and not any(p[3:]) for p in pics)  # with a fourth part, what its places mean, pc reckons them itself: nothing is to be told
    if one and page and w <= space[0] and h + 14 + step * min(12, least) <= highest(w, space): z = 1
    wrapped = lambda: [(l, was) for was in (1, 0) for l in wrap([r for r, k in rows if k == was], font, width - 24)]
    while True:  # as large as the model sees it, with room for a dozen lines at least
        places = []; x = y = tall = 0
        for i, (im, name, *_) in enumerate(pics):
            w, h = max(1, round(im.width * z)), max(1, round(im.height * z))
            if i and i % cols == 0: x = 0; y += tall + GAP; tall = 0
            places.append((x, y + bar, x + w, y + bar + h)); x += w + GAP; tall = max(tall, h + bar)
        note = page and abs(z - 1) > .002; height = max(p[3] for p in places); width = max(max(p[2] for p in places), min(edge, 900) if rows or note else 0); top = highest(width, space); most = int((top - height - 14) // step) - note; lines = None
        if height <= top and (most >= 12 or least <= most and len(lines := wrapped()) <= most) or z < .02: lines = wrapped() if lines is None else lines; break
        z *= .98
    if len(lines) > max(most, 0):  # the beginning and the end. All of it is in a file
        if whole:
            with open(whole, 'w', encoding='utf-8') as f: f.write('\n'.join([*old, *short(said)]))
        gone = len(lines) - most + 1; keep = max(most - 1, 0); lines = [*lines[:keep // 2], (f'... {gone} more lines ...' + (f' all of it: {whole}' if whole else ''), 1), *lines[len(lines) - (keep - keep // 2):]]
    if note: lines.insert(0, (f'(this picture is {z:.0%} of its size: a place on it times {1 / z:.3f} is the place to click at, or to drag from)' if one else '(these pictures are smaller than they should be: for a place to click at, show one of them alone)', 1))
    foot = len(lines) * step + 14 if lines else 0; out = Image.new('RGB', (width, height + foot), (24, 26, 32)); d = ImageDraw.Draw(out); small = letters(14, ' '.join(p[1] or '' for p in pics))
    for (im, name, *_), p in zip(pics, places):
        size = p[2] - p[0], p[3] - p[1]; im = im.convert('RGB'); out.paste(im if im.size == size else im.resize(size, Image.LANCZOS if z < 1 else Image.BICUBIC), p[:2])
        if bar and name: d.text((p[0] + 4, p[1] - bar + 2), name[:int((p[2] - p[0]) / 7)], font=small, fill=(150, 200, 255))
    for i, (l, was) in enumerate(lines): d.text((12, height + 6 + i * step), l, font=font, fill=(150, 200, 255) if was else (255, 150, 110) if bad and re.search(r'stopped|failed|NOT', l) else (235, 236, 240))  # blue: what the commands before this one have printed
    return out, places

def as_text(im, quality=82):  # what Claude Code takes for a picture
    b = io.BytesIO(); im.save(b, 'JPEG', quality=quality); return 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()
