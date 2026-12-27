"""draw: a small SVG becomes mouse strokes and bucket fills for a paint program. No window is touched, this is geometry only.
  plan(svg, width, height) -> {'ops': [..], 'notes': [..]}   how to draw it on a white canvas of width x height pixels
     ['pen', '#rrggbb', w]       take the pen in this colour and thickness
     ['stroke', [[x, y], ..]]    one drag of the mouse through these points, a single point is a dot
     ['bucket', '#rrggbb']       take the fill tool in this colour
     ['fill', [x, y]]            one click with it
  preview(ops, width, height) -> Pillow image of what the program will show
Try it: python draw.py drawing.svg preview.png 1200 800"""
import math, re

# ---- reading: tags, colours, sizes, paths
TAG = re.compile(r'<!--.*?(?:-->|$)|<!\[CDATA\[(.*?)(?:\]\]>|$)|<[!?][^>]*(?:>|$)|<(/?)\s*([A-Za-z][\w:.-]*)([^>]*)(?:>|$)|([^<]+)|<', re.S)
ATTR = re.compile(r'''([A-Za-z_][\w:.-]*)\s*=\s*(?:"([^"]*)"?|'([^']*)'?|([^\s"']+))''')
NUM = re.compile(r'[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?')
STEP = re.compile(r'[\s,]*([+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?)'); FLAG = re.compile(r'[\s,]*([01])')
SHAPES = {'circle', 'ellipse', 'rect', 'line', 'polyline', 'polygon', 'path'}
LEAF = SHAPES | {'stop', 'use', 'image'}  # they hold nothing but a title or an animation, so a missing "/" does not swallow what follows
KEPT = ('fill', 'stroke', 'stroke-width', 'fill-rule', 'fill-opacity', 'stroke-opacity', 'stroke-linecap', 'stroke-linejoin', 'stroke-dasharray', 'font-size', 'font-weight', 'letter-spacing',
        'text-anchor', 'dominant-baseline', 'color', 'visibility')  # a g hands these on to what is in it
SILENT = {'defs', 'title', 'desc', 'metadata', 'style', 'lineargradient', 'radialgradient', 'stop', 'clippath', 'mask', 'filter', 'pattern', 'marker', 'symbol'}  # not drawn themselves
UNIT = {'pt': 4 / 3, 'pc': 16, 'mm': 96 / 25.4, 'cm': 96 / 2.54, 'in': 96, 'rem': 16}
ONE = (1, 0, 0, 1, 0, 0)

def tree(svg):
    top = ['', {}, []]; stack = [top]; ids = {}
    for m in TAG.finditer(svg):
        if m[3]:
            tag, end = m[3].split(':')[-1].lower(), m[4].rstrip().endswith('/')
            if m[2]:
                for i in range(len(stack) - 1, 0, -1):
                    if stack[i][0] == tag: del stack[i:]; break
                continue
            if stack[-1][0] in LEAF and not tag.startswith(('title', 'desc', 'anim', 'set')): stack.pop()
            at = {a.split(':')[-1].lower() if a != 'xml:id' else a: next(v for v in (b, c, d) if v or v is d) for a, b, c, d in ATTR.findall(m[4].rstrip().rstrip('/'))}
            node = [tag, at, []]; stack[-1][2].append(node); ids.setdefault(at.get('id'), node)
            if not end: stack.append(node)
        elif (m[1] or m[5]) and stack[-1][0] in ('text', 'tspan', 'textpath', 'style', 'a'): stack[-1][2].append(m[1] or m[5])
    return top, ids

def nums(s): return [float(v) for v in NUM.findall(s or '')]
def size(s, whole=0, em=16, default=0):
    m = NUM.match(str(s if s is not None else '').strip())
    if not m: return default
    v, u = float(m[0]), str(s).strip()[m.end():].strip().lower()
    return v * whole / 100 if u == '%' else v * em if u == 'em' else v * em / 2 if u == 'ex' else v * UNIT.get(u, 1)
def rules(s): return {k.strip().lower(): v.replace('!important', '').strip() for k, _, v in (x.partition(':') for x in (s or '').split(';')) if v.strip()}
def times(m, n): return (m[0] * n[0] + m[2] * n[1], m[1] * n[0] + m[3] * n[1], m[0] * n[2] + m[2] * n[3], m[1] * n[2] + m[3] * n[3], m[0] * n[4] + m[2] * n[5] + m[4], m[1] * n[4] + m[3] * n[5] + m[5])
def turned(s, say):  # transform="translate(3 4) rotate(20)"
    m = ONE
    for name, args in re.findall(r'(\w+)\s*\(([^)]*)\)', s or ''):
        v = nums(args); name = name.lower(); c = lambda i, d=0: v[i] if len(v) > i else d
        if name == 'matrix' and len(v) > 5: n = tuple(v[:6])
        elif name == 'translate': n = (1, 0, 0, 1, c(0), c(1))
        elif name in ('translatex', 'translatey'): n = (1, 0, 0, 1, c(0) if name[-1] == 'x' else 0, c(0) if name[-1] == 'y' else 0)
        elif name == 'scale': n = (c(0, 1), 0, 0, c(1, c(0, 1)), 0, 0)
        elif name in ('scalex', 'scaley'): n = (c(0, 1) if name[-1] == 'x' else 1, 0, 0, c(0, 1) if name[-1] == 'y' else 1, 0, 0)
        elif name == 'rotate':
            a = math.radians(c(0)); n = times(times((1, 0, 0, 1, c(1), c(2)), (math.cos(a), math.sin(a), -math.sin(a), math.cos(a), 0, 0)), (1, 0, 0, 1, -c(1), -c(2)))
        elif name == 'skewx': n = (1, 0, math.tan(math.radians(c(0))), 1, 0, 0)
        elif name == 'skewy': n = (1, math.tan(math.radians(c(0))), 0, 1, 0, 0)
        else: say(f'transform {name} ignored'); continue
        m = times(m, n)
    return m

def colour(s):  # -> (r, g, b), opacity; None when there is nothing to paint, KeyError when it is no colour
    from PIL import ImageColor
    s = s.strip().lower()
    if s in ('none', 'transparent'): return None
    if s in ImageColor.colormap: s = ImageColor.colormap[s]; s = s if isinstance(s, str) else '#%02x%02x%02x' % tuple(s[:3])
    if re.fullmatch(r'#?(?:[0-9a-f]{3,4}|[0-9a-f]{6}|[0-9a-f]{8})', s):
        s = s.lstrip('#'); s = ''.join(x * 2 for x in s) if len(s) < 5 else s
        return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4)), int(s[6:8] or 'ff', 16) / 255
    m = re.match(r'(rgb|hsl)a?\s*\(([^)]*)', s); v = re.findall(r'([+-]?[\d.]+)\s*(%?)', m[2]) if m else []
    if len(v) < 3: raise KeyError(s)
    a = float(v[3][0]) / (100 if v[3][1] else 1) if len(v) > 3 else 1
    if m[1] == 'rgb': c = [float(x) * (2.55 if p else 1) for x, p in v[:3]]
    else:
        import colorsys
        c = [255 * x for x in colorsys.hls_to_rgb(float(v[0][0]) / 360 % 1, min(1, float(v[2][0]) / 100), min(1, float(v[1][0]) / 100))]
    return tuple(max(0, min(255, round(x))) for x in c), max(0, min(1, a))

# A line on paper is a list: [closed, (x, y), then (x, y) for a straight piece or (x1, y1, x2, y2, x, y) for a curve]
def oval(cx, cy, rx, ry):
    k, h = rx * .5522848, ry * .5522848
    return [True, (cx + rx, cy), (cx + rx, cy + h, cx + k, cy + ry, cx, cy + ry), (cx - k, cy + ry, cx - rx, cy + h, cx - rx, cy), (cx - rx, cy - h, cx - k, cy - ry, cx, cy - ry), (cx + k, cy - ry, cx + rx, cy - h, cx + rx, cy)]
def arc(x0, y0, rx, ry, turn, large, sweep, x, y):  # the A command as curves of at most a quarter turn
    rx, ry = abs(rx), abs(ry)
    if not rx or not ry or (x0 == x and y0 == y): return [(x, y)]
    f = math.radians(turn); c, s = math.cos(f), math.sin(f); dx, dy = (x0 - x) / 2, (y0 - y) / 2
    p, q = c * dx + s * dy, c * dy - s * dx; l = (p / rx) ** 2 + (q / ry) ** 2
    if l > 1: rx *= math.sqrt(l); ry *= math.sqrt(l)
    k = math.sqrt(max(0, (rx * ry) ** 2 / ((rx * q) ** 2 + (ry * p) ** 2) - 1)) * (-1 if large == sweep else 1)
    u, v = k * rx * q / ry, -k * ry * p / rx; cx, cy = c * u - s * v + (x0 + x) / 2, s * u + c * v + (y0 + y) / 2
    a = math.atan2((q - v) / ry, (p - u) / rx); d = math.atan2((-q - v) / ry, (-p - u) / rx) - a
    d += 2 * math.pi if sweep and d < 0 else -2 * math.pi if not sweep and d > 0 else 0
    n = max(1, math.ceil(abs(d) / (math.pi / 2) - 1e-6)); d /= n; t = 4 / 3 * math.tan(d / 4); out = []
    at = lambda e, g: (cx + c * rx * e - s * ry * g, cy + s * rx * e + c * ry * g)
    for i in range(n):
        b, e = a + i * d, a + (i + 1) * d; cb, sb, ce, se = math.cos(b), math.sin(b), math.cos(e), math.sin(e)
        out.append((*at(cb - t * sb, sb + t * cb), *at(ce + t * se, se - t * ce), *at(ce, se)))
    out[-1] = out[-1][:4] + (x, y); return out
def path(d, say=lambda s: None):
    subs, i, cmd, x, y, sx, sy, hx, hy, prev = [], 0, '', 0., 0., 0., 0., 0., 0., ''
    def num():
        nonlocal i
        m = STEP.match(d, i)
        if not m: raise ValueError
        i = m.end(); return float(m[1])
    def flag():
        nonlocal i
        m = FLAG.match(d, i)
        if not m: raise ValueError
        i = m.end(); return m[1] == '1'
    def add(p):
        if not subs or subs[-1][0] or prev in 'Mm' and len(subs[-1]) < 2: subs.append([False, (x, y)])
        subs[-1].append(p)
    d = d or ''
    while True:
        while i < len(d) and d[i] in ' \t\r\n,;': i += 1
        if i >= len(d): break
        try:
            if d[i].isalpha():
                cmd = d[i]; i += 1
                if cmd.upper() not in 'MLHVCSQTAZ': raise ValueError
            elif not cmd or cmd in 'Zz': raise ValueError
            c = cmd.upper(); ox, oy = (x, y) if cmd.islower() else (0, 0)
            if c == 'Z':
                if subs: subs[-1][0] = True
                x, y = sx, sy
            elif c == 'M': x, y = ox + num(), oy + num(); sx, sy = x, y; subs.append([False, (x, y)]); cmd = 'l' if cmd == 'm' else 'L'
            elif c in 'LHV':
                nx = ox + num() if c != 'V' else x; ny = oy + num() if c != 'H' else y; add((nx, ny)); x, y = nx, ny
            elif c in 'CS':
                a, b = (ox + num(), oy + num()) if c == 'C' else (2 * x - hx, 2 * y - hy) if prev in 'CS' and prev else (x, y)
                hx, hy, nx, ny = ox + num(), oy + num(), ox + num(), oy + num(); add((a, b, hx, hy, nx, ny)); x, y = nx, ny
            elif c in 'QT':
                hx, hy = (ox + num(), oy + num()) if c == 'Q' else (2 * x - hx, 2 * y - hy) if prev in 'QT' and prev else (x, y)
                nx, ny = ox + num(), oy + num(); add((x + (hx - x) * 2 / 3, y + (hy - y) * 2 / 3, nx + (hx - nx) * 2 / 3, ny + (hy - ny) * 2 / 3, nx, ny)); x, y = nx, ny
            else:
                rx, ry, turn, large, sweep, nx, ny = num(), num(), num(), flag(), flag(), ox + num(), oy + num()
                for p in arc(x, y, rx, ry, turn, large, sweep, nx, ny): add(p)
                x, y = nx, ny
            prev = c
        except ValueError: say(f'path data not understood after {i} characters, the rest of that path is left out'); break
    return [s for s in subs if len(s) > 2 or s[0]]
def moved(sub, m):
    a, b, c, d, e, f = m
    return [sub[0]] + [tuple(v for i in range(0, len(p), 2) for v in (a * p[i] + c * p[i + 1] + e, b * p[i] + d * p[i + 1] + f)) for p in sub[1:]]

# Letters of one line each, 7 high, written so that the mouse is rarely lifted: name, width, path. Small letters are the same ones, a little smaller
GLYPHS = '''A 4.8 M0 7L2.4 0L4.8 7L3.94 4.5H.86|B 4.3 M0 0H2.3C3.4 0 4 .7 4 1.7C4 2.7 3.4 3.4 2.3 3.4H0H2.4C3.7 3.4 4.3 4.2 4.3 5.2C4.3 6.3 3.6 7 2.4 7H0Z|C 4.5 M4.5 1.5C4.1 .5 3.3 0 2.4 0C.9 0 0 1.3 0 3.5C0 5.7 .9 7 2.4 7C3.3 7 4.1 6.5 4.5 5.5
D 4.5 M0 0H1.9C3.6 0 4.5 1.3 4.5 3.5C4.5 5.7 3.6 7 1.9 7H0Z|E 4 M4 0H0V3.4H3.3H0V7H4|F 3.9 M3.9 0H0V3.4H3.3H0V7|G 4.7 M4.5 1.5C4.1 .5 3.3 0 2.4 0C.9 0 0 1.3 0 3.5C0 5.7 .9 7 2.4 7C3.7 7 4.7 6.2 4.7 4.6V3.9H2.7|H 4.5 M0 0V7V3.4H4.5V0V7
I 0 M0 0V7|J 3.4 M3.4 0V4.9C3.4 6.3 2.8 7 1.7 7C.7 7 0 6.3 0 5|K 4.4 M0 0V7V4.5L4.2 0L1.6 2.79L4.4 7|L 3.8 M0 0V7H3.8|M 5.6 M0 7V0L2.8 5L5.6 0V7|N 4.5 M0 7V0L4.5 7V0|O 5 M2.5 0C.9 0 0 1.4 0 3.5C0 5.6 .9 7 2.5 7C4.1 7 5 5.6 5 3.5C5 1.4 4.1 0 2.5 0Z
P 4.2 M0 7V0H2.3C3.6 0 4.2 .8 4.2 2C4.2 3.2 3.6 4 2.3 4H0|Q 5 M2.5 0C.9 0 0 1.4 0 3.5C0 5.6 .9 7 2.5 7C4.1 7 5 5.6 5 3.5C5 1.4 4.1 0 2.5 0ZM3.2 5L5 7.4|R 4.4 M0 7V0H2.3C3.6 0 4.2 .8 4.2 1.9C4.2 3.1 3.6 3.8 2.3 3.8H0H2.2L4.4 7
S 4.2 M4 1.3C3.7 .4 3 0 2.1 0C.9 0 .2 .7 .2 1.7C.2 2.8 1 3.1 2.1 3.4C3.4 3.7 4.2 4.1 4.2 5.2C4.2 6.3 3.4 7 2.1 7C1 7 .3 6.5 0 5.6|T 4.6 M0 0H4.6H2.3V7|U 4.5 M0 0V4.5C0 6.2 .8 7 2.25 7C3.7 7 4.5 6.2 4.5 4.5V0|V 4.6 M0 0L2.3 7L4.6 0|W 6.6 M0 0L1.6 7L3.3 1L5 7L6.6 0
X 4.4 M0 0L4.4 7L2.2 3.5L4.4 0L0 7|Y 4.6 M0 0L2.3 3.6L4.6 0L2.3 3.6V7|Z 4.2 M0 0H4.2L0 7H4.2|0 4.4 M2.2 0C.8 0 0 1.4 0 3.5C0 5.6 .8 7 2.2 7C3.6 7 4.4 5.6 4.4 3.5C4.4 1.4 3.6 0 2.2 0Z|1 1.8 M0 1.5L1.8 0V7|2 4.2 M.1 1.8C.2 .7 1 0 2.1 0C3.3 0 4.1 .8 4.1 1.9C4.1 3.3 2.7 4.3 0 7H4.2
3 4.2 M.2 1.3C.5 .5 1.2 0 2.1 0C3.3 0 4 .7 4 1.7C4 2.7 3.3 3.3 2 3.3C3.4 3.3 4.2 4 4.2 5.1C4.2 6.3 3.4 7 2.1 7C1 7 .3 6.5 0 5.5|4 4.5 M3.3 7V0L0 4.8H4.5|5 4.2 M3.9 0H.8L.4 3.1C.9 2.7 1.5 2.5 2.1 2.5C3.4 2.5 4.2 3.4 4.2 4.7C4.2 6.1 3.3 7 2 7C1 7 .3 6.5 0 5.6
6 4.2 M3.8 1C3.5 .3 2.9 0 2.3 0C.8 0 0 1.5 0 4C0 6 .8 7 2.1 7C3.4 7 4.2 6.1 4.2 4.8C4.2 3.5 3.4 2.7 2.2 2.7C1.1 2.7 .3 3.3 0 4.3|7 4.2 M0 0H4.2L1.5 7|8 4.2 M2.1 3.3C.9 3.3 .2 2.6 .2 1.7C.2 .7 1 0 2.1 0C3.2 0 4 .7 4 1.7C4 2.6 3.3 3.3 2.1 3.3C.8 3.3 0 4.1 0 5.1C0 6.3 .8 7 2.1 7C3.4 7 4.2 6.3 4.2 5.1C4.2 4.1 3.4 3.3 2.1 3.3Z
9 4.2 M.4 6C.7 6.7 1.3 7 1.9 7C3.4 7 4.2 5.5 4.2 3C4.2 1 3.4 0 2.1 0C.8 0 0 .9 0 2.2C0 3.5 .8 4.3 2 4.3C3.1 4.3 3.9 3.7 4.2 2.7|. 0 M0 6.9H0|, .3 M.3 6.6L0 8|: 0 M0 2.6H0M0 6.9H0|; .3 M.3 2.6H.3M.3 6.6L0 8|! 0 M0 0V4.8M0 6.9H0|? 3.6 M0 1.6C.1 .6 .8 0 1.8 0C2.9 0 3.6 .7 3.6 1.7C3.6 3 1.8 3.2 1.8 4.9M1.8 6.9H1.8
' 0 M0 0V1.6|" 1.4 M0 0V1.6M1.4 0V1.6|- 2.4 M0 4.1H2.4|_ 4.4 M0 8H4.4|+ 4 M0 4.1H4H2V2.1V6.1|= 4 M0 3.2H4M0 5.1H4|/ 2.8 M0 7.4L2.8 -.4|\\ 2.8 M0 -.4L2.8 7.4|( 1.5 M1.5 -.6C.5 .7 0 2 0 3.5C0 5 .5 6.4 1.5 7.7|) 1.5 M0 -.6C1 .7 1.5 2 1.5 3.5C1.5 5 1 6.4 0 7.7|[ 1.4 M1.4 -.5H0V7.6H1.4|] 1.4 M0 -.5H1.4V7.6H0
< 3.6 M3.6 1.9L0 4.1L3.6 6.3|> 3.6 M0 1.9L3.6 4.1L0 6.3|* 2.8 M1.4 0V3.2V1.6L0 .8L2.8 2.4L1.4 1.6L2.8 .8L0 2.4|# 4.4 M1.5 0L.7 7M3.7 0L2.9 7M.2 2.3H4.4M0 4.7H4.2|% 5.4 M4.6 0L.8 7M1.1 0C.4 0 0 .6 0 1.5C0 2.4 .4 3 1.1 3C1.8 3 2.2 2.4 2.2 1.5C2.2 .6 1.8 0 1.1 0ZM4.3 4C3.6 4 3.2 4.6 3.2 5.5C3.2 6.4 3.6 7 4.3 7C5 7 5.4 6.4 5.4 5.5C5.4 4.6 5 4 4.3 4Z
& 4.6 M4.6 7L1.1 2.4C.5 1.5 .8 0 2 0C3.2 0 3.5 1.5 2.5 2.4L1 3.6C-.5 4.9 .1 7 1.8 7C3.2 7 4.2 5.8 4.4 4.2|$ 4.2 M4 1.3C3.7 .4 3 0 2.1 0C.9 0 .2 .7 .2 1.7C.2 2.8 1 3.1 2.1 3.4C3.4 3.7 4.2 4.1 4.2 5.2C4.2 6.3 3.4 7 2.1 7C1 7 .3 6.5 0 5.6M2.1 -.7V7.7|\u00b0 2 M1 0C.4 0 0 .4 0 1C0 1.6 .4 2 1 2C1.6 2 2 1.6 2 1C2 .4 1.6 0 1 0Z|\u00b7 0 M0 3.9H0'''
SAME = {'\u2013': '-', '\u2014': '-', '\u2212': '-', '\u2010': '-', '\u2018': "'", '\u2019': "'", '\u201c': '"', '\u201d': '"', '\u2022': '\u00b7', '\u00d7': 'X', '`': "'", '\u2026': '...'}
LETTERS = {}
def letter(ch):  # -> [(width, lines, scale)], None when there is none
    if not LETTERS:
        for g in re.split(r'[|\n]', GLYPHS): name, w, d = g.split(' ', 2); LETTERS[name] = float(w), path(d)
    if ch in SAME: return [letter(c)[0] for c in SAME[ch]]
    if ch.upper() not in LETTERS:
        import unicodedata
        ch = next((c for c in unicodedata.normalize('NFKD', ch) if c.upper() in LETTERS), None)
        if ch is None: return None
    return [(*LETTERS[ch.upper()], .8 if ch != ch.upper() else 1)]

def read(svg, say):  # -> shapes from the back to the front, the box of the drawing or None
    top, ids = tree(svg); shapes, sheet = [], []
    root = next((k for k in top[2] if k[0] == 'svg'), None)
    if root is None: say('no svg element, taken as a list of shapes'); root = top
    elif not re.search(r'</\s*(?:\w+:)?svg\s*>', svg, re.I): say('the svg element was not closed')
    at = root[1]; v = nums(at.get('viewbox')); wide, high = (0 if '%' in at.get(k, '%') else size(at.get(k)) for k in ('width', 'height'))
    box = tuple(v[:4]) if len(v) > 3 and v[2] > 0 and v[3] > 0 else (0, 0, wide, high) if wide > 0 and high > 0 else None
    if at.get('viewbox') and len(v) < 4: say('viewBox not understood')
    vw, vh = box[2:] if box else (0, 0); diag = math.hypot(vw, vh) / math.sqrt(2)
    def css(node):
        for k in node[2]:
            if isinstance(k, str): continue
            if k[0] == 'style':
                for sel, body in re.findall(r'([^{}]+)\{([^}]*)\}', re.sub(r'/\*.*?\*/', '', ''.join(x for x in k[2] if isinstance(x, str)), flags=re.S)):
                    for one in sel.split(','):
                        m = re.fullmatch(r'\s*([\w-]*|\*)([.#][\w-]+)?\s*', one)
                        if m and one.strip(): sheet.append(((2 if (m[2] or '')[:1] == '#' else 1 if m[2] else 0, len(sheet)), m[1].lower().strip('*'), m[2] or '', rules(body)))
                        elif '@' not in one: say(f'style rule {one.strip()} ignored')
            else: css(k)
    css(top); sheet.sort(key=lambda r: r[0])
    def looks(node):  # attributes, then the style sheet, then its own style
        tag, at, _ = node; out = dict(at)
        for _, t, who, body in sheet:
            if (not t or t == tag) and (not who or (who[1:] == at.get('id') if who[0] == '#' else who[1:] in at.get('class', '').split())): out.update(body)
        out.update(rules(at.get('style'))); return {k: v for k, v in out.items() if v != 'inherit'}
    def paint(value, p, key):
        m = re.match(r'url\(\s*["\']?#([^)"\']+)["\']?\s*\)\s*(.*)', value or '')
        if m:
            node, seen = ids.get(m[1]), 0
            while node and node[0].endswith('gradient') and not any(k[0] == 'stop' for k in node[2]) and seen < 5: node, seen = ids.get(node[1].get('href', '')[1:]), seen + 1
            stops = [looks(k) for k in node[2] if k[0] == 'stop'] if node and node[0].endswith('gradient') else []; cs = []
            for s in stops:
                try: c = colour(s.get('stop-color', 'black')); cs.append((*c[0], c[1] * size(s.get('stop-opacity', '1'), 1, default=1))) if c else None
                except KeyError: pass
            if cs: say('a colour gradient is painted in its middle colour'); a = [sum(x) / len(cs) for x in zip(*cs)]; return tuple(round(x) for x in a[:3]), a[3]
            say(f'{key} {m[0].strip()} ignored'); value = m[2] or 'none'
        if (value or '').lower() == 'currentcolor': value = p.get('color', 'black')
        try: return colour(value or 'black')
        except KeyError: say(f'colour {value} not known, black instead' if key == 'fill' else f'colour {value} not known'); return ((0, 0, 0), 1) if key == 'fill' else None
    def put(subs, m, p, opened=False):  # one shape: its area and then its line
        subs = [moved(s, m) for s in subs]; o = p['_o']; zoom = math.sqrt(abs(m[0] * m[3] - m[1] * m[2]))
        if p.get('visibility') in ('hidden', 'collapse') or not subs: return
        f = None if opened else paint(p.get('fill', 'black'), p, 'fill')
        f = f and (f[0], f[1] * o * size(p.get('fill-opacity', '1'), 1, default=1))
        s = paint(p.get('stroke', 'none'), p, 'stroke'); w = size(p.get('stroke-width', '1'), diag, default=1) * zoom
        s = s and (s[0], s[1] * o * size(p.get('stroke-opacity', '1'), 1, default=1))
        if f and f[1] > .02: shapes.append({'kind': 'area', 'subs': subs, 'rgb': f[0], 'a': f[1], 'odd': p.get('fill-rule') == 'evenodd', 'edge': bool(s and s[1] > .02 and w > 0)})
        if s and s[1] > .02 and w > 0:
            dash = [abs(x) * zoom for x in nums(p.get('stroke-dasharray'))]
            shapes.append({'kind': 'line', 'subs': subs, 'rgb': s[0], 'a': s[1], 'w': w, 'cap': p.get('stroke-linecap', 'butt'), 'join': p.get('stroke-linejoin', 'miter'), 'dash': dash if sum(dash) > 0 else [], 'edge': bool(f and f[1] > .02)})
    def words(node, m, p):
        import html
        lines, pen = [], [None]  # each with its own start: [x, y, anchor, [(width, [(lines, props, size, scale, x)])]]
        def go(node, p, first):
            at = looks(node); em = size(p.get('font-size', '16'), 16); spot = [nums(at.get(k)) for k in ('x', 'y')]
            shift = [size((at.get(k) or '0').split()[0].split(',')[0], 0, em) for k in ('dx', 'dy')]
            if first or spot[0] or spot[1]:
                old = lines[-1] if lines else [0, 0, '', [], 0]
                lines.append([spot[0][0] if spot[0] else old[0] + (0 if first else old[4]), spot[1][0] if spot[1] else old[1], p.get('text-anchor', 'start'), [], 0]); pen[0] = lines[-1]
            line = pen[0]; line[1] += shift[1]; line[4] += shift[0]
            for k in node[2]:
                if not isinstance(k, str):
                    if k[0] in ('tspan', 'textpath', 'a'):
                        if k[0] == 'textpath': say('text along a path is written straight')
                        go(k, inherit(k, p, looks(k)), False)
                    continue
                for ch in re.sub(r'\s+', ' ', html.unescape(k)):
                    line = pen[0]; gap = size(p.get('letter-spacing'), 0, em)
                    if ch == ' ':
                        if line[3] and line[3][-1] != ' ': line[3].append(' '); line[4] += .28 * em + gap
                        continue
                    for g in letter(ch) or [None]:
                        if g is None: say(f'no letter for {ch!r}'); continue
                        line[3].append((g, p, em, line[4])); line[4] += (g[0] * g[2] + 1.35) * em / 10 + gap
        go(node, p, True)
        for x, y, anchor, items, _ in lines:
            while items and items[-1] == ' ': items.pop()
            if not items: continue
            (g, _, em, at) = items[-1]; end = at + g[0] * g[2] * em / 10; x -= end / 2 if anchor == 'middle' else end if anchor == 'end' else 0; groups = {}
            for it in items:
                if it != ' ': groups.setdefault((id(it[1]), it[2]), []).append(it)
            for its in groups.values():
                p, em = its[0][1:3]; k = em / 10; base = p.get('dominant-baseline', ''); drop = 3.5 if base in ('middle', 'central') else 7 if base in ('hanging', 'text-before-edge', 'text-top') else 0
                f = paint(p.get('fill', 'black'), p, 'fill'); f = f and (f[0], f[1] * size(p.get('fill-opacity', '1'), 1, default=1)) or paint(p.get('stroke', 'none'), p, 'stroke')
                if not f or f[1] * p['_o'] < .02 or p.get('visibility') == 'hidden': continue
                heavy = p.get('font-weight', ''); heavy = heavy in ('bold', 'bolder') or size(heavy) >= 600; zoom = math.sqrt(abs(m[0] * m[3] - m[1] * m[2]))
                subs = [moved(s, times(m, (k * g[2], 0, 0, k * g[2], x + at, y + (drop - 7 * g[2]) * k))) for g, _, _, at in its for s in g[1]]
                shapes.append({'kind': 'line', 'subs': subs, 'rgb': f[0], 'a': f[1] * p['_o'], 'w': em * (.15 if heavy else .095) * zoom, 'cap': 'round', 'join': 'round', 'dash': [], 'edge': False, 'text': em * zoom})
    def inherit(node, p, at):
        q = {**p, **{k: at[k] for k in KEPT if k in at}}; q['_o'] = p['_o'] * max(0, min(1, size(at.get('opacity', '1'), 1, default=1)))
        if 'font-size' in at: q['font-size'] = str(size({'small': '13', 'medium': '16', 'large': '18', 'x-large': '24', 'xx-large': '32'}.get(at['font-size'], at['font-size']), size(p.get('font-size', '16')), size(p.get('font-size', '16')), 16))
        return q
    def walk(node, m, p, deep=0):
        for k in node[2]:
            if isinstance(k, str): continue
            tag = k[0]
            if tag in SILENT: continue
            at = looks(k)
            if at.get('display') == 'none': continue
            for a in ('clip-path', 'mask', 'filter', 'marker-start', 'marker-mid', 'marker-end'):
                if at.get(a, 'none') != 'none': say(f'{a} ignored')
            q = inherit(k, p, at); n = times(m, turned(at.get('transform'), say)) if at.get('transform') else m; g = lambda a, whole=0, d=0: size(at.get(a), whole, size(q.get('font-size', '16')), d)
            if tag in ('g', 'a', 'switch'): walk(k, n, q, deep)
            elif tag == 'svg':
                v = nums(at.get('viewbox')); n = times(n, (1, 0, 0, 1, g('x', vw), g('y', vh))) if k is not root else n
                if len(v) > 3 and v[2] > 0 and v[3] > 0 and k is not root: w, h = g('width', vw, v[2]), g('height', vh, v[3]); z = min(w / v[2], h / v[3]); n = times(n, (z, 0, 0, z, (w - z * v[2]) / 2 - z * v[0], (h - z * v[3]) / 2 - z * v[1]))
                walk(k, n, q, deep)
            elif tag == 'use':
                t = ids.get((at.get('href') or '')[1:])
                if not t or deep > 5: say(f"use {at.get('href')} ignored"); continue
                n = times(n, (1, 0, 0, 1, g('x', vw), g('y', vh))); v = nums(t[1].get('viewbox'))
                if t[0] == 'symbol' and len(v) > 3 and v[2] > 0 and v[3] > 0: w, h = g('width', vw, v[2]), g('height', vh, v[3]); z = min(w / v[2], h / v[3]); n = times(n, (z, 0, 0, z, -z * v[0], -z * v[1]))
                walk(['', {}, [['g', t[1], t[2]] if t[0] == 'symbol' else t]], n, q, deep + 1)
            elif tag == 'text': words(k, n, q)
            elif tag in SHAPES:
                pts = nums(at.get('points')); subs = []
                if tag == 'circle': r = g('r', diag); subs = [oval(g('cx', vw), g('cy', vh), r, r)] if r > 0 else []
                elif tag == 'ellipse': rx = g('rx', vw, g('ry', vh)); ry = g('ry', vh, rx); subs = [oval(g('cx', vw), g('cy', vh), rx, ry)] if rx > 0 and ry > 0 else []
                elif tag == 'line': subs = [[False, (g('x1', vw), g('y1', vh)), (g('x2', vw), g('y2', vh))]]
                elif tag == 'rect':
                    x, y, w, h = g('x', vw), g('y', vh), g('width', vw), g('height', vh); rx = g('rx', vw, g('ry', vh)); ry = min(g('ry', vh, rx), h / 2); rx = min(rx, w / 2); a, b = rx * .4477152, ry * .4477152
                    if w > 0 and h > 0 and rx > 0 and ry > 0: subs = [[True, (x + rx, y), (x + w - rx, y), (x + w - a, y, x + w, y + b, x + w, y + ry), (x + w, y + h - ry), (x + w, y + h - b, x + w - a, y + h, x + w - rx, y + h),
                        (x + rx, y + h), (x + a, y + h, x, y + h - b, x, y + h - ry), (x, y + ry), (x, y + b, x + a, y, x + rx, y)]]
                    elif w > 0 and h > 0: subs = [[True, (x, y), (x + w, y), (x + w, y + h), (x, y + h)]]
                elif tag in ('polyline', 'polygon'): subs = [[tag == 'polygon', *zip(pts[::2], pts[1::2])]] if len(pts) > 3 else []
                else: subs = path(at.get('d'), say)
                if subs: put(subs, n, q, tag == 'line')
                else: say(f'a {tag} without a size ignored')
            elif tag.startswith('anim') or tag == 'set': say('animation ignored')
            else: say(f'{tag} ignored')
    walk(['', {}, [root]] if root is not top else top, ONE, {'_o': 1.})
    return shapes, box

# ---- geometry on the canvas. A pixel is the square from (x, y) to (x + 1, y + 1) and belongs to a shape when its middle does
def flat(sub, s, ox, oy, tol=.1):  # -> points a tenth of a pixel from the true line, which of them are corners, closed
    pts, ins, outs, ends = [(sub[1][0] * s + ox, sub[1][1] * s + oy)], [None], [], [0]
    for p in sub[2:]:
        x0, y0 = pts[-1]; q = [v * s + (oy if i % 2 else ox) for i, v in enumerate(p)]; x3, y3 = q[-2:]
        if len(q) == 2:
            if abs(x3 - x0) + abs(y3 - y0) < .02: continue
            pts.append((x3, y3)); a = b = (x3 - x0, y3 - y0)
        else:
            x1, y1, x2, y2 = q[:4]; m = max(math.hypot(x0 - 2 * x1 + x2, y0 - 2 * y1 + y2), math.hypot(x1 - 2 * x2 + x3, y1 - 2 * y2 + y3)); n = max(1, min(300, math.ceil(math.sqrt(.75 * m / tol))))
            if max(abs(x1 - x0), abs(x2 - x0), abs(x3 - x0), abs(y1 - y0), abs(y2 - y0), abs(y3 - y0)) < .02: continue
            a = next(((c, d) for c, d in ((x1 - x0, y1 - y0), (x2 - x0, y2 - y0), (x3 - x0, y3 - y0)) if abs(c) + abs(d) > .02), (1, 0)); b = next(((c, d) for c, d in ((x3 - x2, y3 - y2), (x3 - x1, y3 - y1), (x3 - x0, y3 - y0)) if abs(c) + abs(d) > .02), (1, 0))
            for i in range(1, n + 1):
                t = i / n; u = 1 - t; e, f, g, h = u * u * u, 3 * u * u * t, 3 * u * t * t, t * t * t
                pts.append((e * x0 + f * x1 + g * x2 + h * x3, e * y0 + f * y1 + g * y2 + h * y3))
        outs.append(a); ins.append(b); ends.append(len(pts) - 1)
    closed = sub[0]
    if len(ends) > 1 and math.hypot(pts[0][0] - pts[-1][0], pts[0][1] - pts[-1][1]) < .3 and len(pts) > 3: closed = True; pts.pop(); ends.pop(); ins[0] = ins.pop()
    elif closed and len(ends) > 1: outs.append((pts[0][0] - pts[-1][0], pts[0][1] - pts[-1][1])); ins[0] = outs[-1]
    corner = set()
    for i, a, b in zip(ends, ins, outs):
        if a and b and a[0] * b[0] + a[1] * b[1] < .9 * math.hypot(*a) * math.hypot(*b): corner.add(i)
    return pts, corner, closed

def beads(pts, corner, closed, W, H):  # points a pixel apart along a line: x, y, a sideways step that keeps its distance from both sides at a corner, how sharp the corner is
    n = len(pts); X, Y, U, V, C = [], [], [], [], []
    if n < 2: return [pts[0][0]], [pts[0][1]], [0.], [0.], [0.]
    m = n if closed else n - 1; dirs = []
    for i in range(m):
        ax, ay = pts[i]; bx, by = pts[(i + 1) % n]; l = math.hypot(bx - ax, by - ay) or 1e-9; dirs.append(((bx - ax) / l, (by - ay) / l, l))
    for i in range(m):
        ux, uy, l = dirs[i]; x, y = pts[i]; X.append(x); Y.append(y); c = 0.
        if i or closed:
            px, py, _ = dirs[i - 1]; k = 1 + px * ux + py * uy; z = 1 / k if k > .78 else 1.6 / math.sqrt(2 * k) if k > .02 else 0
            U.append(-(py + uy) * z); V.append((px + ux) * z)
            if i in corner: c = (px * uy - py * ux) / max(k, .05)
        else: U.append(-uy); V.append(ux)
        C.append(c); s = int(l + .5); bx, by = pts[(i + 1) % n]
        if s > 1 and not (x < 0 and bx < 0 or y < 0 and by < 0 or x > W and bx > W or y > H and by > H):
            dx, dy = ux * l / s, uy * l / s; X += [x + dx * j for j in range(1, s)]; Y += [y + dy * j for j in range(1, s)]; U += [-uy] * (s - 1); V += [ux] * (s - 1); C += [0.] * (s - 1)
    if not closed: X.append(pts[-1][0]); Y.append(pts[-1][1]); U.append(-dirs[-1][1]); V.append(dirs[-1][0]); C.append(0.)
    if min(X) < 2 or max(X) > W - 3: X = [min(max(v, 2.), W - 3.) for v in X]
    if min(Y) < 2 or max(Y) > H - 3: Y = [min(max(v, 2.), H - 3.) for v in Y]
    return X, Y, U, V, C

def inside(polys, odd, clip, W):  # the pixels of an area as (first, end) places in a map with W pixels a row
    x0, y0, x1, y1 = clip; rows = {}; out = []
    for pts in polys:
        ax, ay = pts[-1]
        for bx, by in pts:
            if ay != by:
                px, py, qx, qy, d = (ax, ay, bx, by, 1) if ay < by else (bx, by, ax, ay, -1)
                a, b = max(y0, math.ceil(py - .5)), min(y1, math.ceil(qy - .5))
                if a < b:
                    k = (qx - px) / (qy - py); x = px + (a + .5 - py) * k
                    for y in range(a, b): rows.setdefault(y, []).append((x, d)); x += k
            ax, ay = bx, by
    for y, xs in rows.items():
        o = y * W; xs.sort(); wind = 0; start = None
        for x, d in xs:
            was = wind; wind = wind ^ 1 if odd else wind + d
            if not was: start = x
            elif not wind:
                a, b = max(x0, math.ceil(start - .5)), min(x1, math.ceil(x - .5))
                if a < b: out.append((o + a, o + b))
    return out

def rods(pts, closed, r, clip, W):  # the pixels under a round pen of radius r that goes along these points
    x0, y0, x1, y1 = clip; out = []; rr = r * r; ceil, floor, sqrt = math.ceil, math.floor, math.sqrt
    for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1] if closed or len(pts) == 1 else pts[1:]):
        if ay > by: ax, ay, bx, by = bx, by, ax, ay
        dx, dy = bx - ax, by - ay; l = math.hypot(dx, dy); nx, ny = (-dy / l, dx / l) if l > 1e-9 else (-1., 0.); k = dx / dy if dy > 1e-9 else 0.
        a0, a1, b0, b1 = ay + r * ny, by + r * ny, ay - r * ny, by - r * ny; left, right = ax + r * nx - a0 * k, ax - r * nx - b0 * k
        for y in range(max(y0, ceil(ay - r - .5)), min(y1, floor(by + r - .5) + 1)):
            c = y + .5
            if c < a0: d = rr - (c - ay) ** 2; a = ax - sqrt(d) if d > 0 else ax
            elif c > a1: d = rr - (c - by) ** 2; a = bx - sqrt(d) if d > 0 else bx
            else: a = left + c * k
            if c < b0: d = rr - (c - ay) ** 2; b = ax + sqrt(d) if d > 0 else ax
            elif c > b1: d = rr - (c - by) ** 2; b = bx + sqrt(d) if d > 0 else bx
            else: b = right + c * k
            a, b = ceil(a - .5001), floor(b - .4999) + 1
            if a < x0: a = x0
            if b > x1: b = x1
            if a < b: out.append((y * W + a, y * W + b))
    return out

def hem(pts, closed, w, join, cap):  # the outline of a line so thick that it is drawn as an area
    r = w / 2; n = len(pts); turn = lambda p, a, b, ccw: [(p[0] + r * math.cos(t), p[1] + r * math.sin(t)) for t in (a + (b - a) * i / 8 for i in range(9))]
    if n < 2: return [turn(pts[0], 0, 2 * math.pi, 0)[:-1]] if cap == 'round' else []
    def side(q, closed):
        out = []; m = len(q); dirs = [((q[(i + 1) % m][0] - q[i][0]), (q[(i + 1) % m][1] - q[i][1])) for i in range(m if closed else m - 1)]; dirs = [(a / (math.hypot(a, b) or 1), b / (math.hypot(a, b) or 1)) for a, b in dirs]
        for i, (x, y) in enumerate(q):
            a, b = dirs[i - 1] if i or closed else None, dirs[i] if i < len(dirs) else None
            if a is None: out.append((x - b[1] * r, y + b[0] * r)); continue
            if b is None: out.append((x - a[1] * r, y + a[0] * r)); continue
            k, cr = 1 + a[0] * b[0] + a[1] * b[1], a[0] * b[1] - a[1] * b[0]
            if k > 1.9 or cr < 0 and join == 'miter' and k > .125: out.append((x - (a[1] + b[1]) / k * r, y + (a[0] + b[0]) / k * r))
            elif cr > 0: out += [(x - a[1] * r, y + a[0] * r), (x, y), (x - b[1] * r, y + b[0] * r)]
            elif join == 'round':
                s, e = math.atan2(a[0], -a[1]), math.atan2(b[0], -b[1]); e -= 2 * math.pi if e > s else 0; out += turn((x, y), s, e, 0)
            else: out += [(x - a[1] * r, y + a[0] * r), (x - b[1] * r, y + b[0] * r)]
        if not closed and cap != 'butt':
            (x, y), (a, b) = q[-1], dirs[-1]
            if cap == 'round': s = math.atan2(a, -b); out += turn((x, y), s, s - math.pi, 0)[1:-1]
            else: out += [(x - b * r + a * r, y + a * r + b * r), (x + b * r + a * r, y - a * r + b * r)]
        return out
    return [side(pts, True), side(pts[::-1], True)] if closed else [side(pts, False) + side(pts[::-1], False)]

def swath(pts, corner, closed, w, join, cap, clip, W):  # the pixels of such a line, put together from simple pieces
    r = w / 2; out = []; n = len(pts); m = n if closed else n - 1; d = []
    for i in range(m): (ax, ay), (bx, by) = pts[i], pts[(i + 1) % n]; l = math.hypot(bx - ax, by - ay) or 1; d.append(((bx - ax) / l * r, (by - ay) / l * r))
    for i in range(m):
        (ax, ay), (bx, by), (u, v) = pts[i], pts[(i + 1) % n], d[i]
        if not closed and cap == 'square':
            if not i: ax -= u; ay -= v
            if i == m - 1: bx += u; by += v
        out += inside([[(ax - v, ay + u), (bx - v, by + u), (bx + v, by - u), (ax + v, ay - u)]], False, clip, W)
        if i or closed:
            (x, y), (p, q) = pts[i], d[i - 1]; k = 1 + (p * u + q * v) / r / r; e = 1 if p * v - q * u < 0 else -1  # the outer side of the turn
            if i in corner and join == 'round': out += rods([(x, y)], False, r, clip, W)
            elif i in corner and join == 'miter' and k > .125: out += inside([[(x, y), (x - e * q, y + e * p), (x - e * (q + v) / k, y + e * (p + u) / k), (x - e * v, y + e * u)]], False, clip, W)
            else: out += inside([[(x, y), (x - e * q, y + e * p), (x - e * v, y + e * u)]], False, clip, W)
    if cap == 'round' and not closed: out += rods(pts[:1], False, r, clip, W) + rods(pts[-1:], False, r, clip, W)
    return out

def lean(q, hard, tol=.5):  # the fewest whole-number points that stay within half a pixel of the line; those in hard (corners, ends) are kept
    n = len(q); i = 0; flo = math.floor; P = [(flo(x + .5), flo(y + .5)) for x, y in q]; out = [P[0]]
    def off(a, b, i, j):  # how far the line is from the straight piece a to b
        (ax, ay), (bx, by) = a, b; dx, dy = bx - ax, by - ay; l = math.hypot(dx, dy)
        if l < .5: return max(math.hypot(q[k][0] - ax, q[k][1] - ay) for k in range(i, j + 1))
        return max(abs((x - ax) * dy - (y - ay) * dx) for x, y in q[i:j + 1:max(1, (j - i) // 9)]) / l
    for e in sorted(set(hard) | {n - 1}):
        while i < e:
            j = e
            if e - i > 1 and off(q[i], q[e], i, e) > .3 and off(out[-1], P[e], i, e) > tol:
                step = 2
                while i + step < e and off(q[i], q[i + step], i, i + step) <= .45: step *= 2
                lo, hi = i + step // 2, min(i + step, e)
                while hi - lo > 1:
                    mid = (lo + hi) // 2
                    if off(q[i], q[mid], i, mid) <= .45: lo = mid
                    else: hi = mid
                j, best = lo, 9
                for k in range(lo, max(i, lo - 2 - (lo - i) // 3), -1):  # of the last third the first place that loses nothing by rounding
                    d = max(off(out[-1], P[k], i, k), math.hypot(P[k][0] - q[k][0], P[k][1] - q[k][1]) - .2)
                    if d < best: j, best = k, d
                    if d <= tol - .08: break
            if P[j] != out[-1]: out.append(P[j])
            i = j
    return [list(p) for p in out]

def runs(st, closed):  # where a line is needed: (first, last), beyond the end when a closed line goes on over its start
    r = [(m.start(), m.end() - 1) for m in re.finditer(b'N+', st)]; n = len(st)
    if closed and r:
        if r[0] == (0, n - 1): return [(0, n)]
        if len(r) > 1 and r[0][0] == 0 and r[-1][1] == n - 1: a = r.pop(0); r[-1] = (r[-1][0], a[1] + n)
    return r

def pools(S, W, H):  # the connected white areas of a map, each a list of (first, end), neighbours above, below, left and right
    find = re.compile(b'\0+').finditer; P, rows, prev = [], [], []
    for y in range(H):
        o = y * W; cur = []; i = 0; n = len(prev)
        for m in find(S, o, o + W):
            a, b = m.span(); ua, ub = a - W, b - W; lab = -1
            while i < n and prev[i][1] <= ua: i += 1
            j = i
            while j < n and prev[j][0] < ub:
                r = prev[j][2]
                while P[r] != r: P[r] = P[P[r]]; r = P[r]
                if lab < 0: lab = r
                elif r != lab:
                    if r < lab: P[lab] = r; lab = r
                    else: P[r] = lab
                j += 1
            if lab < 0: lab = len(P); P.append(lab)
            if j > i: i = j - 1
            cur.append((a, b, lab))
        rows += cur; prev = cur
    out = {}
    for a, b, r in rows:
        while P[r] != r: r = P[r]
        out.setdefault(r, []).append((a, b))
    return list(out.values())

def deep(pool, W):  # the place in an area that is farthest from its edges, and how far
    x0, x1 = min(a % W for a, _ in pool), max((b - 1) % W for _, b in pool) + 1; y0, y1 = pool[0][0] // W, pool[-1][0] // W + 1
    f = max(1, min(15, (max(x1 - x0, y1 - y0) + 24) // 48)); w = (x1 - x0 + f - 1) // f * f; h = (y1 - y0 + f - 1) // f * f; M = bytearray(w * h); full = b'\xff' * w
    for a, b in pool: o = (a // W - y0) * w + a % W - x0; M[o:o + b - a] = full[:b - a]
    if f > 1:
        from PIL import Image
        M = Image.frombytes('L', (w, h), bytes(M)).reduce(f).tobytes(); w //= f; h //= f
    best = 0; at = []; up = [0] * (w + 1)
    for y in range(h):
        row = [0]; left = 0
        for x, v in enumerate(M[y * w:y * w + w]):
            if v == 255:  # the largest square whose last corner is here
                d = up[x]; e = up[x + 1]; left = (d if d < e else e) if (d if d < e else e) < left else left; left += 1
                if left >= best:
                    if left > best: best = left; at = []
                    at.append((x, y))
            else: left = 0
            row.append(left)
        up = row
    if not best:
        a, b = max(pool, key=lambda r: r[1] - r[0]); y, x = divmod((a + b - 1) // 2, W); return x, y, 0
    x, y = at[len(at) // 2]; return x0 + x * f + f // 2 - (best - 1) * f // 2, y0 + y * f + f // 2 - (best - 1) * f // 2, (best * f - 1) // 2

# ---- the plan
PEN, STROKE, BUCKET, FILL = 4, 1, 4, 1  # what an operation costs: choosing a tool and a colour takes several times as long as a drag or a click
RIM = [(math.cos(i * math.pi / 4), math.sin(i * math.pi / 4)) for i in range(8)]

def cells(pool, W):  # an area as {row: [(first, end)]} with plain columns
    out = {}
    for a, b in pool: out.setdefault(a // W, []).append((a % W, (b - 1) % W + 1))
    return out
def scribble(rows, w):  # lines that cover a small area with a pen of this thickness: along both edges of a narrow band, to and fro in a wide one
    xs = [x for r in rows.values() for x in r]; x0, x1 = min(a for a, _ in xs), max(b for _, b in xs); y0, y1 = min(rows), max(rows) + 1; flip = x1 - x0 > y1 - y0
    if flip:  # wider than high: columns instead of rows
        cols = {}
        for y, r in sorted(rows.items()):
            for a, b in r:
                for x in range(a, b):
                    c = cols.setdefault(x, [])
                    if c and c[-1][1] == y: c[-1][1] = y + 1
                    else: c.append([y, y + 1])
        rows = cols
    done, live = [], []; r = (w - 1) // 2
    for y in range(min(rows), max(rows) + 1):  # bands: one stretch in every row, each touching the one before
        new = []
        for a, b in rows.get(y, []):
            t = next((t for t in live if t[-1][1] <= b and a <= t[-1][2]), None)
            if t: live.remove(t)
            else: t = []
            t.append((y, a, b)); new.append(t)
        done += live; live = new
    out = []; put = lambda q: lean([(float(x), float(y)) for x, y in q], set(), .5)
    for t in done + live:
        wide = max(b - a for _, a, b in t); y0, y1 = t[0][0], t[-1][0]; mid = lambda a, b: (a + b - 1) / 2; ins = lambda y: min(max(y, min(y0 + r, (y0 + y1) // 2)), max(y1 - r, (y0 + y1 + 1) // 2))
        if wide <= w: line = put([(mid(a, b), ins(y)) for y, a, b in t])
        elif wide <= 2 * w:
            left, right = [(min(a + r, mid(a, b)), ins(y)) for y, a, b in t], [(max(b - 1 - r, mid(a, b)), ins(y)) for y, a, b in t]; line = put(left) + put(right[::-1])
        else:
            line = []; ys = sorted({ins(y) for y in range(y0 + r, y1 - r + 1, max(1, w - 1))} | {ins(y1 - r)})
            for y in ys:
                near = t[max(0, y - r - y0):y + r + 1 - y0]; a, b = min(x[1] for x in near), max(x[2] for x in near); a, b = (a + r, b - 1 - r) if b - a > 2 * r else (int(mid(a, b)),) * 2
                line += [[a, y], [b, y]] if not line or abs(line[-1][0] - a) <= abs(line[-1][0] - b) else [[b, y], [a, y]]
        line = [p for i, p in enumerate(line) if not i or p != line[i - 1]]; out.append([[y, x] for x, y in line] if flip else line)
    return out
def fence(rows, want, zone, T, W):  # the edge of what is meant to have a colour of its own inside an area that would be filled with another one
    edge = set(); x0, y0, x1, y1 = zone; find = re.compile(re.escape(bytes([want])) + b'+').finditer
    for y in range(y0, y1):
        for a, b in rows.get(y, ()):
            a, b = max(a, x0), min(b, x1); o = y * W
            for m in find(T, o + a, o + b) if a < b else ():
                s, e = m.start() - o, m.end() - o
                if s > a: edge.add((s, y))
                if e < b: edge.add((e - 1, y))
                for v in (-1, 1):
                    q = o + v * W
                    if y + v in rows and T.count(want, q + s, q + e) < e - s: edge |= {(x, y) for x in range(s, e) if T[q + x] != want and any(p <= x < r for p, r in rows[y + v])}
    out = []; near = [(1, 0), (0, 1), (-1, 0), (0, -1), (1, 1), (-1, 1), (-1, -1), (1, -1)]
    while edge:
        p = min(edge, key=lambda p: sum((p[0] + u, p[1] + v) in edge for u, v in near)); line = [p]; edge.discard(p)
        while True:
            p = next(((p[0] + u, p[1] + v) for u, v in near if (p[0] + u, p[1] + v) in edge), None)
            if not p: break
            line.append(p); edge.discard(p)
        if len(line) > 12 and abs(line[0][0] - line[-1][0]) + abs(line[0][1] - line[-1][1]) < 4: line.append(line[0])
        if len(line) > 2: out.append(lean([(float(x), float(y)) for x, y in line], set(), .9))
    return out
def passages(pool, T, W, H):  # an area without its narrow parts falls into rooms. -> {place: colour of its room}, {colour: places where rooms of different colours meet}
    from PIL import Image, ImageFilter
    x0, x1 = min(a % W for a, _ in pool), max((b - 1) % W for _, b in pool) + 1; y0, y1 = pool[0][0] // W, pool[-1][0] // W + 1; w, h = x1 - x0 + 2, y1 - y0 + 2; M = bytearray(w * h); full = b'\xff' * w
    for a, b in pool: o = (a // W - y0 + 1) * w + a % W - x0 + 1; M[o:o + b - a] = full[:b - a]
    open_ = Image.frombytes('L', (w, h), bytes(M)).filter(ImageFilter.MinFilter(3)).point([1] + [0] * 255).tobytes(); rooms, color, front = {}, [], []; back = (y0 - 1) * W + x0 - 1
    for i, room in enumerate(pools(open_, w, h)):
        n = {}
        for a, b in room:
            p = a // w * W + a % w + back; seg = T[p:p + b - a]
            for v in set(seg): n[v] = n.get(v, 0) + seg.count(v)
            for q in range(p, p + b - a): rooms[q] = i
            front += range(p, p + b - a)
        color.append(max(n, key=n.get))
    meet = {}
    while front:
        new = []
        for p in front:
            i = rooms[p]; k = (p // W - y0 + 1) * w + p % W - x0 + 1
            for q, m in ((p - 1, k - 1), (p + 1, k + 1), (p - W, k - w), (p + W, k + w)):
                if not M[m]: continue  # not in the area. M has a margin all round, so what lies at the edge of the picture has no neighbour on its other side
                j = rooms.get(q)
                if j is None: rooms[q] = i; new.append(q)
                elif color[i] != color[j]: c = T[p] or T[q] or color[i] or color[j]; meet.setdefault(c, []); meet[c] += [(p % W, p // W)] if all(abs(p % W - x) + abs(p // W - y) > 2 for x, y in meet[c][-6:]) else []
        front = new
    return {p: color[i] for p, i in rooms.items()}, meet
def attach(lines, bits, fine):  # adds small work to a stroke that passes by: there, along bits, and back. False when none is near
    near = []
    for l in lines:
        for i in range(max(1, len(l) - 1)):
            (ax, ay), (bx, by) = l[i], l[min(i + 1, len(l) - 1)]; dx, dy = bx - ax, by - ay; q = dx * dx + dy * dy
            for flip, (x, y) in enumerate((bits[0], bits[-1])):
                t = max(0, min(1, ((x - ax) * dx + (y - ay) * dy) / q)) if q else 0; u, v = round(ax + t * dx), round(ay + t * dy); d = (u - x) ** 2 + (v - y) ** 2
                if d < 600: near.append((d, len(near), flip, l, i, [u, v]))
    for d, _, flip, l, i, p in sorted(near)[:12]:
        q = bits[::-1] if flip else bits
        if fine(p, q[0]): l[i + 1:i + 1] = [p, *q, *([] if fine(q[-1], p) else q[-2::-1]), p] if p != l[i] else [*q, *([] if fine(q[-1], p) else q[-2::-1]), p]; return True
    return False
def way(lines, at):  # one pen's strokes in an order with short ways between them; a closed line may start anywhere
    todo = [l for l in lines if l]; out = []
    while todo:
        best = None
        for i, l in enumerate(todo):
            if len(l) > 3 and l[0] == l[-1]:
                for j, p in enumerate(l[:-1]):
                    d = (p[0] - at[0]) ** 2 + (p[1] - at[1]) ** 2
                    if best is None or d < best[0]: best = d, i, j, 0
            else:
                for j, p in ((0, l[0]), (1, l[-1])):
                    d = (p[0] - at[0]) ** 2 + (p[1] - at[1]) ** 2
                    if best is None or d < best[0]: best = d, i, j, 1
        d, i, j, plain = best; l = todo.pop(i); l = (l[::-1] if j else l) if plain else l[j:-1] + l[:j + 1]
        if out and d <= 8: out[-1] += l if d else l[1:]  # it starts where the last one ended
        else: out.append(l)
        at = out[-1][-1]
    return out, at

def compose(shapes, late, W, H, clip, widths):
    """Works out one way to draw the shapes: those in late are drawn over the filled areas, all others before the fills.
    Two maps say what is on top at every pixel: T the colour (0 is white), K the pen when it is a line that a pen draws, 0 when it is an area"""
    T, K, over, pens, pal = bytearray(W * H), bytearray(W * H), None, [None], [(255, 255, 255)]; low = min(W, H) < 400
    def tint(c):  # nearly equal colours are one
        for i, p in enumerate(pal):
            if max(abs(c[0] - p[0]), abs(c[1] - p[1]), abs(c[2] - p[2])) <= 4: return i
        if len(pal) > 250: return min(range(len(pal)), key=lambda i: sum((a - b) ** 2 for a, b in zip(c, pal[i])))
        pal.append(tuple(c)); return len(pal) - 1
    def pen(c, w, phase=0):
        if (c, w, phase) not in pens: pens.append((c, w, phase))
        return pens.index((c, w, phase))
    # 1 what is seen
    for i, p in enumerate(shapes):
        top = i in late and p['kind'] == 'line'
        if top and over is None: over = T[:], K[:]
        maps = [over] if top else [(T, K)] + ([over] if over else []); M = maps[0][0]; c = p['rgb']
        if p['a'] < .98:  # see-through: one colour, mixed with what is under most of it
            n = {}
            for a, b in p['spans'][::3]:
                for v in {M[a], M[(a + b) // 2], M[b - 1]}: n[v] = n.get(v, 0) + b - a
            u = pal[max(n, key=n.get)] if n else (255, 255, 255); c = tuple(round(x * p['a'] + y * (1 - p['a'])) for x, y in zip(c, u))
        c = p['c'] = tint(c); k = p['pen'] = pen(c, p['w'], int(top)) if p['kind'] == 'line' else 0; p['drop'] = False
        if k: p['drop'] = not c and all(M.count(0, a, b) == b - a for a, b in p['spans'])
        if p['drop'] or k and not c and not top: p['drop'] = True; continue
        fc, fk = bytes([c]) * W, bytes([k]) * W
        for M, Q in maps:
            for a, b in p['spans']: M[a:b] = fc[:b - a]; Q[a:b] = fk[:b - a]
        if p.get('sharp'):  # where it is thinner than a pixel it would have gaps
            for (X, Y, U, V, C), closed, thin in p['beads']:
                for j in range(len(X)):
                    x, y, u, v = X[j], Y[j], U[j], V[j]; q = int(y) * W + int(x); thin[j] = M[int(y + v) * W + int(x + u)] != c and M[int(y - v) * W + int(x - u)] != c and clip[0] <= x < clip[2] and clip[1] <= y < clip[3]
                    if thin[j]:
                        for M2, Q in maps: M2[q] = M2[q + 1] = c; Q[q] = Q[q + 1] = 0
    # 2 which parts of the lines a pen can draw. N needed, B under a later line, C the same colour lies there, X something else does
    def seen(p, T, K):
        c, k, w = p['c'], p['pen'], p['w']; out = []; hidden = 0; r = w / 2 - 1.5; rim = sorted({round(b * r) * W + round(a * r) for a, b in RIM} - {0}) if w > 6 else []; size = W * H; edge = max(1, min(w / 2 - .75, 3))
        for (X, Y, U, V, C), closed, _ in p['beads']:
            n = len(X); st = bytearray(n); by = [0] * n
            for i in range(n):
                q = int(Y[i]) * W + int(X[i]); j = K[q]
                if j == k:
                    st[i] = 78
                    for d in rim:
                        d += q; m = K[d] if 0 <= d < size else 0
                        if m != k:
                            if m: by[i] = m
                            elif not 0 <= d < size or T[d] != c: st[i] = 88; break
                    else:
                        if by[i]: st[i] = 66 if pens[by[i]][2] == pens[k][2] else 88
                elif j: st[i] = 67 if pens[j][0] == c else 66; by[i] = j
                elif T[q] == c:
                    u, v = U[i] * edge, V[i] * edge; st[i] = 78 if any(K[min(H - 1, max(0, int(Y[i] + e * v))) * W + min(W - 1, max(0, int(X[i] + e * u)))] == k for e in (1, -1)) else 67
                else:
                    u, v = U[i], V[i]; st[i] = 78 if w < 7 and (K[int(Y[i] + v) * W + int(X[i] + u)] == k or K[int(Y[i] - v) * W + int(X[i] - u)] == k) else 88
            out.append((st, by))
        if w > 6:
            tab = bytes(1 if i == k else 0 for i in range(256)); M = bytearray(size)
            for a, b in p['spans']: M[a:b] = K[a:b].translate(tab)
            for (st, _), ((X, Y, _, _, C), closed, _) in zip(out, p['beads']):
                n = len(X)
                for a, b in runs(st, closed):
                    for a, b in rods([(X[i % n], Y[i % n]) for i in range(a, b + 1) if C[i % n] or i == b or (i - a) % 3 == 0], False, w / 2, clip, W): M[a:b] = bytes(b - a)
            hidden = M.count(1)
        return out, hidden
    changed = False; lines = []
    for i, p in enumerate(shapes):
        if p['kind'] != 'line' or p['drop']: continue
        states, hidden = seen(p, *(over if i in late else (T, K)))
        if hidden > 12 and p.get('hem'): p.update(p['hem']()); changed = True  # cut or half covered by something: an area, which has exact edges
        else: lines.append((p, states))
    if changed: return compose(shapes, late, W, H, clip, widths)
    # 3 the borders between areas, from the front to the back: (run, its own colour, [(run, the other colour)])
    done, borders, whose = bytearray(W * H), [], [0] * 256; x0, y0, x1, y1 = clip; ring = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    frame = {'c': 0, 'beads': [(beads(ring, {0, 1, 2, 3}, True, W, H), True, None)]}
    for p in [frame] + [p for i, p in reversed(list(enumerate(shapes))) if p['kind'] == 'area']:
        c = p['c']
        for loop in p['beads']:
            (X, Y, U, V, C), closed, thin = loop; n = len(X); st = bytearray(b'X' * n); by = [0] * n; side = [0] * n
            for i in range(n):
                x, y, u, v = X[i], Y[i], U[i], V[i]; l = T[int(y + v) * W + int(x + u)]; r = T[int(y - v) * W + int(x - u)]
                if l == r:
                    if thin and thin[i] and c: q = int(y) * W + int(x); st[i] = 78 if T[q] == c and not K[q] and not done[q] else 88; by[i] = l
                    continue
                if l == c: side[i] = 1; o = r
                elif r == c: side[i] = -1; o = l
                else: continue
                q = int(y) * W + int(x)
                if K[q]: st[i] = 66; by[i] = K[q]
                elif done[q]: st[i] = 68; by[i] = whose[done[q]]
                else: st[i] = 78; by[i] = o
            rs = [r for r in runs(st, closed) if r[1] - r[0] > 1 or n < 14]
            for a, b in rs:
                parts = []; s = a
                for i in range(a, b + 1):
                    if i == b or by[(i + 1) % n] != by[i % n]:
                        if parts and i - s < 3: parts[-1] = (parts[-1][0], i, parts[-1][2])
                        else: parts.append((s, i, by[i % n]))
                        s = i + 1
                borders.append({'loop': loop, 'side': side, 'st': st, 'by': by, 'run': (a, b), 'c': c, 'parts': parts, 'own': True})
            for r, (a, b) in enumerate(rs, len(borders) - len(rs)):
                v = r % 255 + 1; whose[v] = r; v = bytes([v]) * 3
                for i in range(a, b + 1): q = int(Y[i % n]) * W + int(X[i % n]); done[q - 1:q + 2] = done[q - W - 1:q - W + 2] = done[q + W - 1:q + W + 2] = v
    # 4 a border may take the colour of either side: first its own, then see which pens can be saved
    have = {c for c, w, phase in pens[1:] if not phase and 2 <= w <= 4}
    pale = {i for i, c in enumerate(pal) if min(c) > 235}
    for b in borders: b['own'] = b['c'] > 0 and (b['c'] not in pale or any(o in pale for *_, o in b['parts']))
    def cost():
        used = set(); n = 0
        for b in borders:
            if b['own']: used.add(b['c']); n += 1
            else: used |= {o for *_, o in b['parts']}; n += len(b['parts'])
        return PEN * len(used - have - {0}) + STROKE * n, used
    small = {c for c in range(1, len(pal)) if (T.count(c) - sum(K.count(k) for k in range(1, len(pens)) if pens[k][0] == c)) / 500 < BUCKET + FILL * sum(b['c'] == c for b in borders)}
    best, used = cost(); tried = True
    while tried:
        tried = False
        for c in sorted(used - have - small - {0}, key=lambda c: sum(b['c'] == c and b['own'] for b in borders)):
            mine = [b for b in borders if b['own'] and b['c'] == c]
            if not mine or any(not o for b in mine for *_, o in b['parts']) or any(any((b['loop'][2] or b'')) for b in mine): continue
            for b in mine: b['own'] = False
            now, use = cost()
            if now < best: best, used, tried = now, use, True
            else:
                for b in mine: b['own'] = True
    nibs = {}
    def nib(c):  # the pen for borders of a colour: one that is there anyway, or a thin one
        if c not in nibs:
            def room(w):  # is what the pen covers beside the border of this colour nearly everywhere
                n = miss = 0; d = w - .75
                for b in borders:
                    if (b['c'] if b['own'] else 0) != c and (b['own'] or all(o != c for *_, o in b['parts'])): continue
                    (X, Y, U, V, _), _, _ = b['loop']; m = len(X)
                    for x, e, o in [(*b['run'], c)] if b['own'] else b['parts']:
                        if o == c:
                            for i in range(x, e + 1, 3): i %= m; t = b['side'][i] * (d if b['own'] else -d); n += 1; miss += T[min(H - 1, max(0, int(Y[i] + V[i] * t))) * W + min(W - 1, max(0, int(X[i] + U[i] * t)))] != c
                return miss <= .03 * n
            fit = sorted((w for d, w, phase in pens[1:] if d == c and not phase and 2 <= w <= 9), key=lambda w: abs(w - 3)); w = next((w for w in fit if w < 5 or room(w)), 2 if low else 3)
            nibs[c] = pen(c, w if not widths or w in widths else min(widths, key=lambda v: abs(v - 3) + 9 * (v < 2)))
        return nibs[c]
    # 5 every line as pieces of one pen: (pen, loop, run, side, states)
    pieces = {}
    for b in borders:
        for a, e, o in [(*b['run'], b['c'])] if b['own'] else b['parts']:
            if o: pieces.setdefault((nib(o), id(b['loop'][0]), b['own']), []).append((a, e, b))
    mine = lambda b: nib(b['c'] if b['own'] else next((o for *_, o in b['parts'] if o), 1))
    after = {}  # (upper pen, lower pen): how many strokes are saved when the lower one comes first, and a little for every place where it runs into the upper one
    def gaps(rs, n, closed): return [(rs[i][1], rs[i + 1][0]) for i in range(len(rs) - 1)] + ([(rs[-1][1], rs[0][0] + n)] if closed and rs and rs[-1][1] < rs[0][0] + n else [])
    def note(k, rs, st, by, closed):
        n = len(st)
        for a, b in gaps(rs, n, closed):
            hid = {by[i % n] for i in range(a + 1, b) if st[i % n] == 66}
            if hid and all(st[i % n] != 88 for i in range(a + 1, b)):
                for h in hid - {k}: after[h, k] = after.get((h, k), 0) + 1
    for (k, _, _), rs in pieces.items():
        rs.sort(key=lambda r: r[0]); st, by = rs[0][2]['st'], rs[0][2]['by']; n = len(st); note(k, [r[:2] for r in rs], st, by, rs[0][2]['loop'][1])
        for a, b, _ in rs:
            for j in ((a - 1) % n, (b + 1) % n):
                h = by[j] if st[j] == 66 else mine(borders[by[j]]) if st[j] == 68 else k
                if h != k: after[h, k] = after.get((h, k), 0) + .2
    tracks = [(p, loop, st, by, runs(st, loop[1])) for p, states in lines for loop, (st, by) in zip(p['beads'], states)]
    for p, loop, st, by, rs in tracks: note(p['pen'], rs, st, by, loop[1])
    order = []; left = [k for k in range(1, len(pens))]
    while left:  # the pen that has the least to draw over the others goes first
        k = min(left, key=lambda k: (pens[k][2], sum(after.get((k, j), 0) for j in left), -sum(after.get((j, k), 0) for j in left), pens[k][0])); order.append(k); left.remove(k)
    rank = {k: i for i, k in enumerate(order)}; strokes = {k: [] for k in order}
    # 6 from pieces to strokes: over the gaps that a later pen closes, a little further at the ends, in few points
    def join(k, rs, st, by, closed, X, Y, near):
        n = len(st); out = [list(r) for r in rs]; c = pens[k][0]
        def small(a, b):
            if b - a < 5: return all(st[i % n] != 88 for i in range(a + 1, b)) or near
            return b - a < 160 and all(st[i % n] in (66, 67, 68, 78) and (st[i % n] != 66 or rank.get(by[i % n], -1) > rank[k] or by[i % n] == k) for i in range(a + 1, b)) and sum(st[i % n] in (67, 68) for i in range(a + 1, b)) < 40 \
                and all(st[i % n] != 68 or T[int(Y[i % n]) * W + int(X[i % n])] == c for i in range(a + 1, b))
        i = 0
        while i + 1 < len(out):
            if small(out[i][1], out[i + 1][0]): out[i][1] = out.pop(i + 1)[1]
            else: i += 1
        if closed and out and out[-1][1] < out[0][0] + n and small(out[-1][1], out[0][0] + n):
            if len(out) == 1: out = [[out[0][0], out[0][0] + n]]
            else: a = out.pop(0); out[-1][1] = a[1] + n
        return out
    def trail(loop, a, b, side, off, shift, more):
        (X, Y, U, V, C), closed, thin = loop; n = len(X); hard = set(); q = []; full = closed and b - a >= n
        if full:
            sharp = [i for i in range(n) if C[i]]; a = sharp[0] if sharp else min(range(a, a + min(n, 9)), key=lambda i: abs(X[i % n] + side * U[i % n] * off - shift - .5 - math.floor(X[i % n] + side * U[i % n] * off - shift)) * -1); b = a + n
        elif more:  # until the pen itself, which runs beside the edge, is well inside what closes the gap
            st, by, k = more; c = pens[k][0]
            for d in (-1, 1):
                into = 0; h = None
                for step in range(9):
                    i = (a if d < 0 else b) + d; j = i % n
                    if not closed and not 0 <= i < n or b - a >= n: break
                    spot = int(Y[j] + side * V[j] * off) * W + int(X[j] + side * U[j] * off); h = mine(borders[by[j]]) if st[j] == 68 else h; line = K[spot]
                    if not line and T[spot] == c:
                        if h is None and st[j] == 88 and step > 2: break
                    elif line == k or not line and (h is None or h == k): break  # nothing to close there
                    else:
                        into += 1; h = line or h
                        if into > (3 if rank[h] > rank[k] else 2 if pens[h][1] > 4 else 1): break
                    if d < 0: a = i
                    else: b = i
        skip = set()
        if off:
            for i in range(a, b + 1):
                if C[i % n] * side > 0:
                    for d in range(1, 1 + min(6, int(off * abs(C[i % n]) + .5))): skip |= {i - d, i + d}
        for i in range(a, b + 1):
            j = i % n
            if i in skip and not C[j]: continue
            o = 0 if thin and thin[j] else off * side
            if C[j]: hard.add(len(q))
            q.append((X[j] + U[j] * o - shift, Y[j] + V[j] * o - shift))
        if not q: j = a % n; q = [(X[j] - shift, Y[j] - shift)]
        return [[min(max(x, 0), W - 1), min(max(y, 0), H - 1)] for x, y in lean(q, hard)]
    for (k, _, own), rs in pieces.items():
        b = rs[0][2]; loop = b['loop']; (X, Y, *_), closed, _ = loop; w = pens[k][1]; n = len(X)
        for r in join(k, [r[:2] for r in rs], b['st'], b['by'], closed, X, Y, False):
            s = [b['side'][i % n] for i in range(r[0], r[1] + 1)]; s = 1 if sum(s) >= 0 else -1; strokes[k].append(trail(loop, *r, s if own else -s, w / 2, .5 * (w % 2), (b['st'], b['by'], k)))
    for p, loop, st, by, rs in tracks:
        k = p['pen']; w = p['w']; (X, Y, *_), closed, _ = loop; n = len(X)
        for a, b in join(k, rs, st, by, closed, X, Y, w < 7):
            if b == a and n > 3 and len(rs) > 1: continue
            if w > 3 and b - a > w:
                M = over[0] if pens[k][2] else T; bare = lambda i: (closed or 0 <= i < n) and st[i % n] == 88 and not M[int(Y[i % n]) * W + int(X[i % n])]; cut = min(3, int(w / 2 - 1)); a, b = a + cut * bare(a - 1), b - cut * bare(b + 1)
            strokes[k].append(trail(loop, a, b, 0, 0, .5 * (w % 2), None if pens[k][2] else (st, by, k)))
    busy = {k for k, _, _ in pieces} | {p['pen'] for p, _ in lines if p['edge']}
    return finish(shapes, late, W, H, clip, T, K, busy, pens, pal, order, strokes)

def ink(S, W, H, lines, c, w):  # what these strokes leave on a map
    e = .5 * (w % 2); fc = bytes([c]) * W
    for l in lines:
        for a, b in rods([(x + e, y + e) for x, y in l], False, w / 2, (0, 0, W, H), W): S[a:b] = fc[:b - a]

def finish(shapes, late, W, H, clip, T, K, busy, pens, pal, order, strokes):
    """Draws the strokes on a map as the program would, looks which white areas they leave, and gives each its colour"""
    from PIL import Image, ImageChops
    S = bytearray(W * H); early = [k for k in order if not pens[k][2]]
    for k in early: ink(S, W, H, strokes[k], *pens[k][:2])
    def pen(c):  # the thinnest good pen of a colour, a new one when there is none
        fit = [k for k in early if pens[k][0] == c and strokes[k] and pens[k][1] < 8]
        if fit: return min(fit, key=lambda k: abs(pens[k][1] - 3))
        k = next((k for k in early if pens[k][0] == c and pens[k][1] < 8), None)
        if k is None: pens.append((c, 3, 0)); k = len(pens) - 1; early.insert(0, k); strokes[k] = []
        return k
    for again in range(4):
        todo = []; leak = False; E = T[:]
        for pool in pools(S, W, H):
            n = {}; area = 0
            for a, b in pool:
                v = T[a]; l = b - a; area += l; m = T.count(v, a, b); n[v] = n.get(v, 0) + m
                if m < l:
                    for v in set(T[a:b]) - {v}: n[v] = n.get(v, 0) + T.count(v, a, b)
            c = max(n, key=n.get); fc = bytes([c]) * W; todo.append((c, pool, area, n))
            if len(n) > 1:
                for a, b in pool: E[a:b] = fc[:b - a]
        if again < 3:
            w, h = W - W % 3, H - H % 3; wrong = ImageChops.difference(Image.frombytes('L', (W, H), bytes(E)), Image.frombytes('L', (W, H), bytes(T))).point([0] + [255] * 255).crop((0, 0, w, h)).reduce(3); w //= 3
            if wrong.getextrema()[1] == 255:  # a real patch, not the fringe of an edge
                bad = {}
                for m in re.finditer(b'\xff', wrong.tobytes()): y, x = divmod(m.start(), w); bad.setdefault(y * 3 + 1, []).append(x * 3 + 1)
                for c, pool, _, n in todo:
                    if len(n) < 2: continue
                    hit = {}
                    for a, b in pool:
                        y = a // W
                        for x in bad.get(y, ()):
                            if a <= y * W + x < b: hit.setdefault(T[y * W + x], []).append((x, y))
                    if not hit: continue
                    rooms, plugs = passages(pool, T, W, H); jobs = [(d, [[list(p)] for p in at]) for d, at in plugs.items()]
                    for v, at in hit.items():
                        at = [p for p in at if rooms.get(p[1] * W + p[0], v) != v]  # its room is mostly something else: the border itself is missing
                        if at: d = v or c; xs, ys = [x for x, _ in at], [y for _, y in at]; jobs.append((d, fence(cells(pool, W), d, (max(0, min(xs) - 7), max(0, min(ys) - 7), min(W, max(xs) + 8), min(H, max(ys) + 8)), T, W)))
                    for d, new in jobs:
                        if new: k = pen(d); strokes[k] += new; ink(S, W, H, new, *pens[k][:2]); leak = True
        if not leak: break
    fine = lambda c: lambda p, q: all(T[round(p[1] + (q[1] - p[1]) * i / 9) * W + round(p[0] + (q[0] - p[0]) * i / 9)] == c for i in range(10))
    by = {}
    for c, pool, area, _ in todo:
        if c: by.setdefault(c, []).append((pool, area, deep(pool, W) if area > 24 else (0, 0, 0)))
    fills = {}
    for c, them in by.items():
        big = [t for t in them if t[2][2] > 1]; thin = [t for t in them if t[2][2] < 2]; has = [k for k in early if pens[k][0] == c and strokes[k] and pens[k][1] < 8]; w = pens[pen(c)][1] if has else 3
        if big and sum(t[1] for t in big) / max(1, w - 1) / 250 + (0 if has else PEN) + .1 < BUCKET + FILL * len(big): thin += big; big = []  # so little that the pen does it
        if big: fills[c] = [t[2][:2] for t in big]
        if not has and sum(t[1] for t in thin) < 12: continue
        for pool, area, _ in thin:
            k = pen(c)
            for bits in scribble(cells(pool, W), pens[k][1]):
                if not attach(strokes[k], bits, fine(c)) and (area > 7 or not has): strokes[k].append(bits)
    ops, at, price = [], (0, 0), 0; name = lambda c: '#%02x%02x%02x' % pal[c]
    def lines(ks):
        nonlocal at, price
        for k in ks:
            if not strokes[k]: continue
            l, at = way(strokes[k], at); ops.append(['pen', name(pens[k][0]), pens[k][1]]); ops.extend(['stroke', x] for x in l); price += PEN + STROKE * len(l) + sum(map(len, l)) * .01
    lines(early); last = next((pens[k][0] for k in reversed(early) if strokes[k]), 0); first = next((pens[k][0] for k in order if pens[k][2] and strokes[k]), 0)
    for c in sorted(fills, key=lambda c: (c != last, c == first)):
        ops.append(['bucket', name(c)]); price += BUCKET + FILL * len(fills[c]); left = fills[c]
        while left: p = min(left, key=lambda p: (p[0] - at[0]) ** 2 + (p[1] - at[1]) ** 2); left.remove(p); at = p; ops.append(['fill', list(p)])
    lines([k for k in order if pens[k][2]])
    # which pens' lines cut areas into parts that need a click each, more than it costs to draw them over the areas at the end
    L = bytearray(W * H); them = [t for t in todo if t[0]][:255]; groups = {}; cut = set()
    for i, (c, pool, *_) in enumerate(them):
        v = bytes([i + 1]) * W
        for a, b in pool: L[a:b] = v[:b - a]
    for i, p in enumerate(shapes):
        if p['kind'] == 'line' and not p['edge'] and i not in late and not p['drop']: groups.setdefault(p['pen'], []).append(i)
    for k, those in groups.items():
        up = list(range(len(them) + 1)); saved = 0; d = pens[k][1] / 2 + 1.6
        for i in those:
            for (X, Y, U, V, C), _, _ in shapes[i]['beads']:
                for j in range(1, len(X), 3):
                    a, b = (L[min(H - 1, max(0, int(Y[j] + V[j] * e))) * W + min(W - 1, max(0, int(X[j] + U[j] * e)))] for e in (d, -d))
                    if a and b and a != b and them[a - 1][0] == them[b - 1][0]:
                        while up[a] != a: a = up[a]
                        while up[b] != b: b = up[b]
                        if a != b: up[a] = b; saved += 1
        if saved * FILL > (PEN if k in busy else 0): cut |= set(those)
    return price, ops, cut

def trim(pts, corner, d):  # a line shorter by d at both ends, because the pen is round and reaches that much further
    def cut(p):
        d2, i = d, 0
        while i < len(p) - 1:
            l = math.dist(p[i], p[i + 1])
            if l > d2: return i, [(p[i][0] + (p[i + 1][0] - p[i][0]) * d2 / l, p[i][1] + (p[i + 1][1] - p[i][1]) * d2 / l)] + p[i + 1:]
            d2 -= l; i += 1
        return i, p[-1:]
    if d <= 0 or sum(map(math.dist, pts, pts[1:])) <= 2 * d + .1: return (pts, corner) if d <= 0 else ([((pts[0][0] + pts[-1][0]) / 2, (pts[0][1] + pts[-1][1]) / 2)], set())
    i, p = cut(pts); j, q = cut(p[::-1]); return q[::-1], {c - i for c in corner if 0 < c - i < len(q) - 1}
def dashed(pts, closed, dash):
    if len(dash) % 2: dash = dash * 2
    q = pts + pts[:1] if closed else pts; out, line, i, left = [], [q[0]], 0, dash[0]
    for a, b in zip(q, q[1:]):
        l = math.dist(a, b); at = 0
        while l - at > left:
            at += left; p = (a[0] + (b[0] - a[0]) * at / l, a[1] + (b[1] - a[1]) * at / l)
            if i % 2 == 0: line.append(p); out.append(line)
            i += 1; left = dash[i % len(dash)] or 1e-6; line = [p]
        left -= l - at
        if i % 2 == 0: line.append(b)
    if i % 2 == 0 and len(line) > 1: out.append(line)
    return out

def plan(svg, width, height, widths=None):
    """widths: the thicknesses the program offers, when it does not take any"""
    W, H = int(width), int(height); notes = []; say = lambda s: s in notes or notes.append(s)
    raw, box = read(svg, say)
    def reach(s):
        xs, ys = [], []
        for sub in s['subs']:
            x0, y0 = sub[1]; xs.append(x0); ys.append(y0)
            for p in sub[2:]:
                if len(p) > 2:
                    for t in (.2, .4, .6, .8): u = 1 - t; xs.append(u ** 3 * x0 + 3 * u * u * t * p[0] + 3 * u * t * t * p[2] + t ** 3 * p[4]); ys.append(u ** 3 * y0 + 3 * u * u * t * p[1] + 3 * u * t * t * p[3] + t ** 3 * p[5])
                x0, y0 = p[-2:]; xs.append(x0); ys.append(y0)
        e = s.get('w', 0) / 2; return min(xs) - e, min(ys) - e, max(xs) + e, max(ys) + e
    raw = [s for s in raw if all(math.isfinite(v) and abs(v) < 1e7 for v in reach(s))]
    if not raw or W < 8 or H < 8: say('nothing to draw'); return {'ops': [], 'notes': notes}
    # one scale, in the middle, a small margin
    spots = [reach(s) for s in raw]; whole = min(s[0] for s in spots), min(s[1] for s in spots), max(s[2] for s in spots), max(s[3] for s in spots); m = max(3, round(.02 * min(W, H)))
    page = box and any(a < box[0] + .05 * box[2] and b < box[1] + .05 * box[3] and c > box[0] + .95 * box[2] and d > box[1] + .95 * box[3] for a, b, c, d in spots)
    if box and not page and sum(not (box[0] <= (a + c) / 2 <= box[0] + box[2] and box[1] <= (b + d) / 2 <= box[1] + box[3]) for a, b, c, d in spots) > .5 * len(spots): say('much of the drawing lies outside its viewBox, so it is fitted by what is drawn'); box = None
    bx, by, bw, bh = box or (whole[0], whole[1], whole[2] - whole[0], whole[3] - whole[1])
    if page and abs(W * bh / (H * bw) - 1) < .1: m = 0; q = W * bh / (H * bw); bx, by, bw, bh = (bx, by + bh * (1 - 1 / q) / 2, bw, bh / q) if q > 1 else (bx + bw * (1 - q) / 2, by, bw * q, bh)  # a picture with a background goes to the very edges, and a little of it is cut off rather than a border left
    z = min((W - 2 * m) / bw if bw > 1e-6 else 1e9, (H - 2 * m) / bh if bh > 1e-6 else 1e9); z = 1 if z > 1e8 else z; ox, oy = (W - z * bw) / 2 - z * bx, (H - z * bh) / 2 - z * by
    rim = 0 if page and not m else 3
    clip = tuple(max(rim, min(n - rim, round(v))) for v, n in ((ox + z * bx, W), (oy + z * by, H), (ox + z * (bx + bw), W), (oy + z * (by + bh), H))) if box else (3, 3, W - 3, H - 3)
    # thicknesses in whole pixels; nearly equal ones of a colour become one
    fit = (lambda w: min(widths, key=lambda v: abs(v - w))) if widths else (lambda w: int(w + .5)); use = {}; most = max(widths) * 1.2 if widths else 40
    for s, r in zip(raw, spots):
        if s['kind'] == 'line': s['w'] *= z; s['pen'] = fit(max(2 if s['edge'] else 1, s['w'])); g = use.setdefault((s['rgb'], s['a']), {}); g[s['pen']] = g.get(s['pen'], 0) + (r[2] - r[0] + r[3] - r[1]) * z
    same = {}
    for key, g in use.items():
        ws = sorted(g); i = 0
        while i < len(ws):
            j = i
            while j + 1 < len(ws) and ws[i] > 1 and ws[j + 1] <= max(ws[i] * 1.35, ws[i] + 1): j += 1
            keep = max(ws[i:j + 1], key=g.get); same.update({(key, w): keep for w in ws[i:j + 1]}); i = j + 1
    shapes = []
    def area(rgb, a, loops, odd, edge=False, spans=None):
        loops = [l for l in loops if len(l[0]) > 1]; put = [beads(*l[:2], True, W, H) for l in loops]
        size = sum(abs(sum(p[0] * q[1] - p[1] * q[0] for p, q in zip(l[0], l[0][1:] + l[0][:1]))) / 2 for l in loops); round_ = sum(math.dist(p, q) for l in loops for p, q in zip(l[0], l[0][1:] + l[0][:1]))
        sharp = not edge and (2 * size < 5 * round_ or any(abs(c) > 2.1 for b in put for c in b[4]))
        return {'kind': 'area', 'rgb': rgb, 'a': a, 'spans': inside([l[0] for l in loops], odd, clip, W) if spans is None else spans, 'beads': [(b, True, bytearray(len(b[0]))) for b in put], 'sharp': sharp}
    for i, s in enumerate(raw):
        loops = [flat(sub, z, ox, oy) for sub in s['subs']]
        if s['kind'] == 'area': 
            if sum(abs(sum(p[0] * q[1] - p[1] * q[0] for p, q in zip(l[0], l[0][1:] + l[0][:1]))) for l in loops) > .2 * sum(math.dist(p, q) for l in loops for p, q in zip(l[0], l[0][1:] + l[0][:1])): shapes.append(area(s['rgb'], s['a'], loops, s['odd'], s['edge']))
            elif s['edge']: raw[i + 1]['edge'] = False
            continue
        if s['dash'] and not s.get('text'):
            dash = [d * z for d in s['dash']]; n = sum(sum(map(math.dist, p, p[1:])) for p, _, _ in loops) / (sum(dash) * (1 + len(dash) % 2) / 2 / max(1, len(dash) // 2) or 1)
            if n > 150: say('a line of very many dashes is drawn without gaps')
            else: loops = [(d, set(), False) for p, _, closed in loops for d in dashed(p, closed, dash)]
        w = same[(s['rgb'], s['a']), s['pen']]
        def thick(s=s, loops=loops):
            out = []
            for pts, _, closed in loops:
                for q in hem(pts, closed and len(pts) > 2, s['w'], s['join'], s['cap']):
                    q = [p for i, p in enumerate(q) if math.dist(p, q[i - 1]) > .02]; n = len(q)
                    if n > 2: out.append((q, {i for i in range(n) if (q[i][0] - q[i - 1][0]) * (q[(i + 1) % n][0] - q[i][0]) + (q[i][1] - q[i - 1][1]) * (q[(i + 1) % n][1] - q[i][1]) < .85 * math.dist(q[i], q[i - 1]) * math.dist(q[i], q[(i + 1) % n])}, True))
            return area(s['rgb'], s['a'], out, False, False, [x for p, c, closed in loops if len(p) > 1 or s['cap'] == 'round' for x in swath(p, c, closed and len(p) > 2, s['w'], s['join'], s['cap'], clip, W)])
        long = max((sum(map(math.dist, p, p[1:])) for p, _, _ in loops), default=0)
        square = s['w'] >= 14 and (s['join'] == 'miter' and any(c for _, c, _ in loops) or s['cap'] != 'round' and long < 6 * s['w']) or s['w'] >= 4 and s['cap'] != 'round' and long < s['w']
        if s['w'] > most or square: shapes.append(thick()); continue
        put = []
        for pts, corner, closed in loops:
            if not closed and s['cap'] == 'butt' and len(pts) > 1: pts, corner = trim(pts, corner, min(s['w'], w) / 2)
            put.append((pts, corner, closed))
        shapes.append({'kind': 'line', 'rgb': s['rgb'], 'a': s['a'], 'w': w, 'edge': s['edge'], 'hem': thick if w > 6 else None, 'spans': [x for pts, _, closed in put for x in rods(pts, closed, w / 2, clip, W)], 'beads': [(beads(*l, W, H), l[2], None) for l in put]})
    late = {i for i, s in enumerate(shapes) if s['kind'] == 'line' and min(s['rgb']) > 235}  # white on white is no use before the fills
    best = compose(shapes, late, W, H, clip, widths)
    if best[2]: best = min(best, compose(shapes, late | best[2], W, H, clip, widths), key=lambda r: r[0])
    ops = best[1]
    return {'ops': ops, 'notes': notes}

def preview(ops, width, height):
    from PIL import Image
    W, H = int(width), int(height); S = bytearray(W * H); pal = [(255, 255, 255)]; c = 0; w = 1
    def tint(s):
        s = tuple(int(s[i:i + 2], 16) for i in (1, 3, 5))
        if s not in pal: pal.append(s)
        return pal.index(s)
    for op, *a in ops:
        if op in ('pen', 'bucket'): c = tint(a[0]); w = a[1] if op == 'pen' else w
        elif op == 'stroke': ink(S, W, H, [a[0]], c, w)
        else: flood(S, W, H, *a[0], c)
    return Image.frombytes('P', (W, H), bytes(S)).convert('RGB') if False else picture(S, W, H, pal)
def picture(S, W, H, pal):
    from PIL import Image
    im = Image.frombytes('P', (W, H), bytes(S)); im.putpalette([v for c in pal for v in c]); return im.convert('RGB')
def flood(S, W, H, x, y, c):  # one click with the fill tool: the connected area of exactly this colour, neighbours above, below, left and right
    old = S[y * W + x]
    if old == c: return 0
    M = S.translate(bytes(0 if i == old else 1 for i in range(256))); todo = [y * W + x]; new = bytes([c]) * W; full = b'\1' * W; n = 0
    while todo:
        p = todo.pop()
        if M[p]: continue
        o = p - p % W; a = M.rfind(1, o, p) + 1 or o; b = M.find(1, p, o + W); b = o + W if b < 0 else b; S[a:b] = new[:b - a]; M[a:b] = full[:b - a]; n += b - a
        for d in (-W, W):
            if 0 <= o + d < W * H:
                i = M.find(0, a + d, b + d)
                while i >= 0:
                    todo.append(i); i = M.find(1, i, b + d)
                    if i >= 0: i = M.find(0, i, b + d)
    return n

# ---- the hand: Windows Paint. Its controls are found by their places, not by their names, so it works in every language
CARD = 44; SIDE = 8  # how much higher and wider the picture is as long as a card with the colours lies below it: first a bar, so that nothing that is poured out above runs into it, then the colours
def own_colours(svg):  # those in a drawing that Paint does not have
    out = []
    for m in re.finditer(r'#([0-9a-f]{6}|[0-9a-f]{3})\b|rgb\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*\)', svg, re.I):
        c = '#' + ((m[1] if len(m[1]) == 6 else ''.join(x * 2 for x in m[1])).lower() if m[1] else ''.join(f'{min(int(v), 255):02x}' for v in m.group(2, 3, 4)))
        if c not in out and all(apart(rgb(p), rgb(c)) >= 12 for p in PALETTE): out.append(c)
    return out
def empty(w, h, colours=()):  # a white picture of this size as a PNG, without transparency: what Paint is opened with, so that nobody has to ask it for the size, nor for a place to save. With a card of COLOURS below it, as painters have one
    from PIL import Image; import io
    b = io.BytesIO(); im = Image.new('RGB', (w + SIDE * bool(colours), h + CARD * bool(colours)), 'white')
    if colours: im.paste((90, 90, 90), (0, h, w + SIDE, h + CARD)); im.paste((90, 90, 90), (w + 1, 0, w + SIDE, h)); [im.paste(rgb(c), (x, h + CARD - 13, x + 11, h + CARD)) for c, (x, _) in card(w, h, colours, corner=True).items()]
    im.save(b, 'PNG', compress_level=1); return b.getvalue()
def card(w, h, colours, corner=False): return {c: (i * 12 + (0 if corner else 5), h + CARD - 6) for i, c in enumerate(colours) if i * 12 + 11 <= w}  # where each colour lies
MIXER = {}  # where the window for own colours has its field and its button, for a Paint of this size, counted from its corner
PALETTE = ['#' + c for c in '000000 7f7f7f 880015 ed1c24 ff7f27 fff200 22b14c 00a2e8 3f48cc a349a4 ffffff c3c3c3 b97a57 ffaec9 ffc90e efe4b0 b5e61d 99d9ea 7092be c8bfe7'.split()]
def rgb(c): return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
def apart(a, b): return sum(abs(x - y) for x, y in zip(a, b))
def grip(q, W, T, z):  # is there a handle of the canvas under this point? They sit in the corners and in the middle of each edge, 32 points of the screen long, and reach over the outermost line of the picture: whoever presses there pulls the canvas to another size
    near = lambda v, n: min(v, n - 1 - v) * z < 2; mid = lambda v, n: abs(v - n / 2) * z < 22; x, y = q; return near(x, W) and (mid(y, T) or near(y, T)) or near(y, T) and mid(x, W)
def off_grips(pts, W, T, z=1):  # the same line, begun where no handle is: from its other end, or from further on, back to its beginning and along it once more
    pts = [list(q) for q in pts]
    if not grip(pts[0], W, T, z): return pts
    if not grip(pts[-1], W, T, z): return pts[::-1]
    k = next((i for i, q in enumerate(pts) if not grip(q, W, T, z)), None)
    if k is not None: return pts[k:0:-1] + pts
    a, b = max(zip(pts, pts[1:]), key=lambda s: math.dist(*s), default=(pts[0], pts[0])); m = [round((a[0] + b[0]) / 2), round((a[1] + b[1]) / 2)]; m = m if not grip(m, W, T, z) else [min(max(pts[0][0], 3), W - 4), min(max(pts[0][1], 3), T - 4)]; i = pts.index(a) if len(pts) > 1 else 0; return [m] + pts[i::-1] + pts
class Paint:
    ALL = False  # it has colours of its own: only the others are put on the card
    tells = False  # which colour it draws with
    by = 6  # so exactly
    mixed = 0  # how many colours were mixed
    def __init__(s, E, H, h, Fail, press, fill, want=None): s.want = want; s.E, s.H, s.h, s.Fail, s.press, s.fill = E, H, h, Fail, press, fill; s.last = None; s.held = [None, None, None]; s.own = {}; s.card = {}; s.off = [0, 0]; s.slow = 0; s.pause = lambda: False; s.look()
    def look(s):
        t = s.E.tree(s.h); i = next((i for i, n in enumerate(t) if n['aid'] == 'PencilTool'), None); boxes = {}
        for k, n in enumerate(t): n['role'] == 'option' and boxes.setdefault(n['up'], []).append(k)
        if i is None and boxes: raise s.Fail('the window of Paint is too narrow to show its tools: give it at least 57 hundredths of the screen, such as place=0,50,57,50')
        if i is None: raise s.Fail('this does not look like Paint')
        s.tools = [n for n in t if n['role'] == 'switch' and n['up'] == t[i]['up']]; box = max(boxes, key=lambda b: (len(boxes[b]) == 30, b)); s.colours = [t[k] for k in boxes[box]]; s.edit = next((n for n in t[boxes[box][-1] + 1:] if n['role'] == 'button'), None); s.now = next((n['bounds'] for n in t[max(0, box - 6):box] if n['role'] == 'radiobutton'), None); s.tells = s.tells or bool(s.now)
        s.image = next((n['bounds'] for n in t if n['aid'] == 'image'), None); s.view = next((n['bounds'] for n in t if n['aid'] == 'scrollViewer'), None); s.slider = next((n for n in t if n['role'] == 'slider' and n['bounds']['height'] > n['bounds']['width']), None)
        if not s.image or not s.image['width'] or not s.image['height'] or not s.view: raise s.Fail('Paint shows no picture yet')
        m = re.findall(r'\d+', next((n['name'] for n in t if n['aid'] == 'CanvasSizeTextBlock' and n['name']), '')); s.size = (int(m[0]), int(m[1])) if len(m) > 1 else (s.image['width'], s.image['height']); s.scale = s.image['width'] / s.size[0]; s.t = t
    def zoom(s, larger): s.H.press(s.h, 'ctrl+pageup' if larger else 'ctrl+pagedown')
    def seen(s):  # while the picture moves or is laid out anew there is none for a moment
        try: s.look(); return True
        except s.Fail: return False
    def until(s, f, secs=3):
        import time
        end = time.monotonic() + secs
        while not (r := f()) and time.monotonic() < end: time.sleep(.015)
        return r
    def part(s, aid=None, role=None, value=None): return next((n for n in s.E.tree(s.h) if n['ref_id'] and (aid is None or n['aid'] == aid) and (role is None or n['role'] == role) and (value is None or (n['value'] or '').startswith(value))), None)
    def resize(s, w, h):  # Image properties, ctrl+e
        s.H.press(s.h, 'ctrl+e'); ok = s.until(lambda: s.part('PrimaryButton'))
        if not ok: raise s.Fail('the window for the size of the picture did not open')
        f = [n for n in s.E.tree(s.h) if n['role'] == 'incrementor' and 'SetValue' in n['available_actions']][:2] or [n for n in s.E.tree(s.h) if n['role'] == 'textfield' and (n['value'] or '').isdigit()]; f = f if len(f) == 2 else f[::2][:2]
        for n, v in zip(f, (w, h)): s.fill(n, str(v))
        s.press(s.part('PrimaryButton')); s.H.settle(); s.until(lambda: s.seen() and s.size == (w, h)); s.rest()
    def rest(s):  # the number changes first, the picture moves later: it is in place when it has the right shape and two looks agree
        was = [None]
        def still():
            if not s.seen(): was[0] = None; return False
            now = dict(s.image); ok = now == was[0] and abs(now['width'] / s.size[0] - now['height'] / s.size[1]) < .01; was[0] = now; return ok
        s.until(still, 3) or s.look()
    def sync(s):  # presses on buttons overtake strokes that are still waiting in line, so the last stroke must be on the canvas first
        if not s.last: return True
        x, y, c, r = s.last; ok = s.until(lambda: s.shows(x, y, c, r), 2.5); s.last = None; return bool(ok)
    def shows(s, x, y, c, r=2):
        b = s.H.region(x - r, y - r, 2 * r + 1, 2 * r + 1); return any(apart((b[i + 2], b[i + 1], b[i]), c) < 60 for i in range(0, len(b), 4))
    def tool(s, i, anew=False):
        if s.held[0] != i or anew: s.press(s.tools[i]); s.held[0] = i; s.held[2] = None
    def width(s, w):
        if s.held[2] != w and s.slider: s.E.act(s.slider['ref_id'], 'set', w); s.held[2] = w
    def slot(s, i):  # one of the colours in the ribbon. Paint makes the whole row anew when one is added, and those that were read a moment before are gone
        for k in range(3):
            try: s.press(s.colours[i]); return
            except s.Fail as e:
                if getattr(e, 'sent', False) or getattr(e, 'code', '') not in ('STALE_REF', 'NOT_THERE') or k == 2: raise
                s.until(s.seen) or s.look()
    def taken(s, c, by=6):  # is this the colour that Paint draws with now? Nearly all points of the spot must have it: the dark ground of the ribbon, or the shadow of a pointer over it, is close enough to a dark blue to be taken for it
        if not s.now: s.seen()
        if not s.now: return not s.tells  # the row is being made anew at this moment
        b = s.now; r = s.H.region(b['x'] + b['width'] // 2 - 1, b['y'] + b['height'] // 2 - 1, 3, 3); return sum(apart((r[i + 2], r[i + 1], r[i]), rgb(c)) < by for i in range(0, 36, 4)) > 6
    def colour(s, c, again=3):
        import time
        if s.held[1] == c: return
        near = min(range(20), key=lambda i: apart(rgb(PALETTE[i]), rgb(c)))
        if (own := bool(s.card.get(c)) and len(s.tools) > 5): s.press(s.tools[4]); s.H.drag(s.h, [s.at(s.card[c])])  # taken from the card with the dropper; Paint goes back to the pen or the bucket by itself
        elif own := apart(rgb(PALETTE[near]), rgb(c)) >= 12 and c in s.own and s.own[c] < len(s.colours): s.slot(s.own[c])  # Paint keeps the colours that were made in the row below
        elif apart(rgb(PALETTE[near]), rgb(c)) < 12: s.slot(near)
        else:
            mid = lambda n: (n['bounds']['x'] + n['bounds']['width'] // 2, n['bounds']['y'] + n['bounds']['height'] // 2); X, Y, *room = s.H.frame(s.h); known = MIXER.pop(tuple(room), None); known = known and [(x + X, y + Y) for x, y in known]; s.E.SAFE[0] = False; s.press(s.edit); f = s.until(lambda: s.E.at(*known[0], 'HexTextBox'), 1.2) if known else None; quick = bool(f)  # it comes up in the same place every time: asking for what is there takes milliseconds, reading the whole window half a second
            if not f: time.sleep(.3); f = s.until(lambda: s.part('HexTextBox'))  # its list of own colours freezes Paint when somebody looks into it: it has to be there before it can be left out
            if not f: raise s.Fail('the window for colours did not open')
            s.fill(f, c); b = s.E.at(*known[1], 'PrimaryButton') if quick else None; b = b or s.part('PrimaryButton'); s.mixer = mid(f), mid(b); MIXER[tuple(room)] = [(x - X, y - Y) for x, y in s.mixer]; s.press(b); s.until(lambda: not s.E.at(*s.mixer[0], 'HexTextBox'), 2); s.H.settle(.03, .5); s.E.SAFE[0] = True
            s.until(s.seen) or s.look(); k = 20 + s.mixed % 10; s.mixed += 1; s.own = {**{n: v for n, v in s.own.items() if v != k}, c: k}  # ten places: the eleventh takes the first one's
        is_ = PALETTE[near] if apart(rgb(PALETTE[near]), rgb(c)) < 12 and not own else c
        if not s.until(lambda: s.taken(is_, s.by), 1 if own else 2) and not (again < 2 and s.taken(is_, 40) and (s.__setattr__('by', 40) or True)):  # a screen that shows every colour a little different is told by the third try  # chosen is not yet in use: what Paint shows as its colour is what it draws with
            if not again: raise s.Fail(f'Paint does not take the colour {c}')  # never on with another one: that cannot be mended any more
            s.until(s.seen) or s.look()
            for _ in range(3):  # somebody has pulled the canvas to another size, and the card lies elsewhere: that is taken back
                if not s.card or tuple(s.size) == getattr(s, 'whole', tuple(s.size)): break
                s.H.press(s.h, 'ctrl+z'); s.H.settle(.05, .6); s.until(s.seen) or s.look()
                if tuple(s.size) == s.whole: s.held[1] = None; s.tool(s.held[0], True); return s.colour(c, again - 1)
            s.own.pop(c, None); s.card.update({c: None} if c in s.card else {}); s.until(s.seen) or s.look(); s.tool(s.held[0], True); return s.colour(c, again - 1)  # something else stands in that place: mixed anew. The card itself is still there, and has to be cut off at the end
        s.held[1] = c
    def at(s, p): return int(s.image['x'] + s.off[0] + (p[0] + .5) * s.scale), int(s.image['y'] + s.off[1] + (p[1] + .5) * s.scale)
    def corner(s):  # where the canvas really begins on the screen. In the middle of an odd number of points it lies between two of them, Windows tells the one before and Paint draws at the one after: every line would be one point off, and a colour runs out through the gap that is left at the edge
        s.off = [(s.view[k] - s.image[k]) % 2 if s.view[k] > s.image[k] else 0 for k in ('width', 'height')]
        if abs(s.scale - 1) > .01: s.off = [0, 0]; return
        b = s.image; W, T = s.size; raw = s.H.region(b['x'] - 4, b['y'] - 4, b['width'] + 8, b['height'] + 8); L = b['width'] + 8; dot = lambda x, y: raw[4 * ((y + 4) * L + x + 4):][:3]
        if not s.card:  # an empty canvas begins where white begins. Measured a third of the way down, because there are handles in the middle and in the corners
            for i, look in enumerate((lambda v: dot(v, T // 3), lambda v: dot(W // 3, v))):
                hit = next((v for v in range(-3, 4) if look(v) == look(v + 1) == look(v + 2) == b'\xff\xff\xff' and look(v - 1) != b'\xff\xff\xff'), None)
                if hit is not None: s.off[i] = hit
            return
        bar = b'\x5a\x5a\x5a'; y, x = (T - CARD) // 2, (W - SIDE) // 2
        for i, (first, look) in enumerate(((W - SIDE + 1, lambda v: dot(v, y)), (T - CARD, lambda v: dot(x, v)))):
            hit = next((v for v in range(first - 3, first + 4) if look(v) == bar and look(v + 1) == bar and look(v - 1) != bar), None)
            if hit is not None: s.off[i] = hit - first
    def run(s, ops):
        was = s.E.SAFE[0]; s.E.SAFE[0] = True
        try: return s.draw(ops)
        finally: s.E.SAFE[0] = was
    def draw(s, ops):
        done = 0; s.H.front(s.h); poured = []; s.corner(); s.whole = tuple(s.size)
        def check():  # a click gets lost now and then: each area is looked at, and filled once more when it is still empty
            s.sync()
            for q in [q for q in poured if not s.shows(*q, pen, 1)]:
                if not s.until(lambda: s.shows(*q, pen, 1), .25): s.H.front(s.h); s.H.drag(s.h, [q]); s.last = (*q, pen, 1); s.sync()
            poured.clear()
        for op in ops:
            if s.pause(): s.H.front(s.h)  # others who work at the same time have had their turn
            if op[0] in ('pen', 'bucket'):
                check(); s.tool(0 if op[0] == 'pen' else 1); s.colour(op[1])
                if op[0] == 'pen': s.width(op[2])
                pen = rgb(op[1])
            else:
                p = [s.at(q) for q in (off_grips(op[1], *s.size, s.scale) if op[0] == 'stroke' else [op[1]] if not grip(op[1], *s.size, s.scale) else [[min(max(op[1][0], 2), s.size[0] - 3), min(max(op[1][1], 2), s.size[1] - 3)]])]
                for again in range(4):
                    try: s.H.drag(s.h, p); break
                    except s.Fail:  # something came in front of it
                        if again == 3: raise
                        s.H.front(s.h)
                s.last = (*p[-1], pen, 2); op[0] == 'fill' and poured.append(p[-1])
            done += 1
        check(); return done + s.mend(ops)
    def bare(s): return (s.size[0] - SIDE + 2, s.size[1] - CARD) if s.card else tuple(s.size)  # without the card. Two columns more than wanted, for no line quite reaches the last one: they are cut off as well
    def mend(s, ops):  # what should have a colour and is still white is filled where it lies: the lines of Paint are a little thicker than planned, and a colour does not run through every gap it was meant to
        n = 0; Z = 4; size = s.bare(); want = preview(ops, *size).convert('RGB')
        for _ in range(2):
            s.H.front(s.h); got = s.picture(); got = got if got.size == tuple(s.size) else got.resize(tuple(s.size), 0); got = got.crop((0, 0, *size)); W, T = size[0] // Z, size[1] // Z; a, b = (im.resize((W, T), 0).tobytes() for im in (want, got)); todo = {}
            open_ = {i for i in range(W * T) if b[3 * i:3 * i + 3] == b'\xff\xff\xff' and sum(a[3 * i:3 * i + 3]) < 750}  # cream is not white
            while open_:
                first = open_.pop(); area = [first]; c = a[3 * first:3 * first + 3]
                for i in area:  # it grows while it is gone through
                    for j in (i - W, i + W, *((i - 1,) if i % W else ()), *((i + 1,) if i % W < W - 1 else ())):
                        if j in open_ and a[3 * j:3 * j + 3] == c: open_.discard(j); area.append(j)
                if len(area) < 5: continue
                inner = set(area); deep = max(area, key=lambda i: next((r for r in range(1, 40) if any(i + d not in inner for d in (-r, r, -r * W, r * W))), 40)); todo.setdefault('#%02x%02x%02x' % tuple(c), []).append((deep % W * Z + Z // 2, deep // W * Z + Z // 2))
            if not todo: break
            for c, places in todo.items():
                s.tool(1); s.colour(c)
                for q in places: q = s.at(q); s.H.front(s.h); s.H.drag(s.h, [q]); s.last = (*q, rgb(c), 1); s.sync(); n += 1
        return n
    def picture(s):  # the canvas as it looks now
        from PIL import Image
        b = s.image; raw = s.H.region(b['x'], b['y'], b['width'], b['height']); return Image.frombuffer('RGB', (b['width'], b['height']), raw, 'raw', 'BGRX', 0, 1)
    def right(s, ops):  # how much of it is as planned, in percent
        W, T = s.bare(); want = preview(ops, W, T).convert('RGB').resize((W // 3, T // 3), 0); got = s.picture(); got = got.crop((0, 0, round(got.width * W / s.size[0]), round(got.height * T / s.size[1]))).resize(want.size, 0); a, b = want.tobytes(), got.tobytes(); return 100 * sum(abs(a[i] - b[i]) + abs(a[i + 1] - b[i + 1]) + abs(a[i + 2] - b[i + 2]) < 100 for i in range(0, len(a), 3)) / (len(a) // 3)

class Pinta(Paint):  # the paint program of Linux, there for Windows and macOS as well. It tells nothing about its canvas: where that lies is seen from the bar of the card. Tools are taken with the mouse, for a press by name would overtake the strokes that are still on their way
    ALL = True
    NAMES = 'Paintbrush', 'Paint Bucket', None, None, 'Color Picker', None
    def look(s):
        if not s.want: raise s.Fail('Pinta is drawn in only with a white picture of pc on it')
        t = s.t = s.E.tree(s.h); by = {n['name']: n for n in t if n['role'] in ('switch', 'radiobutton', 'button') and n['name']}; s.tools = [by.get(n) for n in s.NAMES]; s.colours = []; s.slider = s.now = s.edit = None; s.size = s.want
        if not all(s.tools[i] for i in (0, 1, 4)): raise s.Fail('Pinta does not show its tools: View > Tool Windows > Tools. They are known by their English names')
        x, y, w, h = s.H.frame(s.h); right = lambda n: n['bounds']['x'] + n['bounds']['width']; a = max(right(n) for n in s.tools if n) + 4; top = min(n['bounds']['y'] for n in s.tools if n); b = min((n['bounds']['x'] for n in t if n['role'] == 'statictext' and n['bounds']['x'] > x + w * .6 and n['bounds']['y'] < top + 40), default=x + w); s.view = {'x': a, 'y': top - 20, 'width': b - a, 'height': y + h - top + 20}
        if getattr(s, 'cut', None): s.size = s.cut; X, Y = s.image['x'], s.image['y']; s.image = {'x': X, 'y': Y, 'width': round(s.size[0] * s.scale), 'height': round(s.size[1] * s.scale)}; return
        v = s.view; raw = s.H.region(v['x'], v['y'], v['width'], v['height']); W = v['width']; best = None; bar = b'\x5a\x5a\x5a'
        for r in range(v['height']):  # the bar is the longest line in that gray, and its first row lies right below the canvas
            line = raw[4 * r * W:4 * (r + 1) * W]; n = line.count(bar)
            if n > 40 and (best is None or n > best[0] * 1.05): i = line.index(bar); best = n, r, i // 4
        if not best: raise s.Fail('Pinta shows no picture yet')
        n, r, i = best; s.scale = n / s.want[0]; s.scale = 1 if abs(s.scale - 1) < .005 else s.scale; s.image = {'x': v['x'] + i, 'y': v['y'] + r - round((s.want[1] - CARD) * s.scale), 'width': round(s.want[0] * s.scale), 'height': round(s.want[1] * s.scale)}
    def zoom(s, larger): s.H.press(s.h, 'ctrl+0' if larger else 'ctrl+b')
    def corner(s): s.off = [0, 0]
    def click(s, n): b = n['bounds']; s.H.drag(s.h, [(b['x'] + b['width'] // 2, b['y'] + b['height'] // 2)])
    def tool(s, i, anew=False):
        if s.held[0] == i and not anew: return
        s.click(s.tools[i]); s.held[0] = i; s.held[2] = None
        if i in (0, 1) and i not in s.own: s.own[i] = True; s.H.settle(.05, 1); s.plain(i)
    def plain(s, i):  # hard edges, and nothing but exactly this colour is poured over: as the plan thinks it to be
        t = s.E.tree(s.h); y = s.tools[0]['bounds']['y']; bar = [n for n in t if n['bounds']['y'] < y and n['bounds']['height']]
        if i == 1:
            n = next((n for n in bar if n['role'] == 'slider'), None)
            if n and n['value'] not in ('0', '0.0', None): s.E.act(n['ref_id'], 'set', 0)
            return
        s.wide = next((n for n in bar if n['role'] in ('textfield', 'incrementor') and n['bounds']['y'] > min(m['bounds']['y'] for m in bar if m['role'] in ('textfield', 'incrementor')) + 9 or n['role'] == 'incrementor'), None); low = s.wide and s.wide['bounds']; row = [n for n in bar if n['role'] in ('switch', 'button') and not n['name'] and low and n['bounds']['y'] <= low['y'] + low['height'] / 2 <= n['bounds']['y'] + n['bounds']['height']]
        if row: b = row[-1]['bounds']; s.H.drag(s.h, [(b['x'] + b['width'] - 7, b['y'] + b['height'] // 2)]); n = s.until(lambda: next((n for h in (s.h, *s.E.popups(s.H.pid(s.h)[0])) for n in s.E.tree(h) if n['name'] == 'Antialiasing Off' and n['bounds']['height']), None), 1.5); s.E.act(n['ref_id'], 'press') if n else s.H.press(s.h, 'escape'); s.H.settle(.05, 1)
    def width(s, w):
        if s.held[2] != w and getattr(s, 'wide', None): s.fill(s.wide, str(w)); s.held[2] = w
    def colour(s, c, again=True):
        if s.held[1] == c: return
        i = s.held[0]; p = s.card.get(c) or s.card[min(s.card, key=lambda k: apart(rgb(k), rgb(c)))]; s.click(s.tools[4]); s.H.drag(s.h, [s.at(p)]); s.held[1] = c; s.click(s.tools[i])
    def resize(s, w, h):  # Image > Resize Canvas: what lies to the right and below is cut off
        s.H.press(s.h, 'ctrl+shift+r'); d = s.until(lambda: next((x for x in s.E.windows() if x['hwnd'] != s.h and x['pid'] == s.H.pid(s.h)[0] and any(n['role'] == 'radiobutton' for n in s.E.tree(x['hwnd']))), None))
        if not d: raise s.Fail('the window for the size of the canvas did not open')
        t = lambda: s.E.tree(d['hwnd']); n = t(); s.E.act([x for x in n if x['role'] == 'radiobutton'][1]['ref_id'], 'press'); s.H.settle(.05, .5); n = t(); box = next(x for x in n if x['role'] == 'checkbox')
        if 'checked' in box['states']: s.E.act(box['ref_id'], 'press'); s.H.settle(.05, .5)
        for x, v in zip([x for x in n if x['role'] == 'incrementor'][-2:], (w, h)): s.E.act(x['ref_id'], 'set', v)
        first = min((x for x in n if x['role'] == 'button' and not x['name']), key=lambda x: (x['bounds']['y'] // 9, x['bounds']['x']), default=None); first and s.E.act(first['ref_id'], 'press'); s.H.settle(.05, .5); n = [x for x in t() if x['role'] == 'button' and x['name']]; s.E.act(next((x for x in n if x['name'] == 'OK'), n[-1])['ref_id'], 'press'); s.until(lambda: not s.H.U.IsWindow(d['hwnd'])); s.H.settle(.05, 1)
        if s.until(lambda: s.H.region(s.image['x'], s.image['y'] + round((h + 4) * s.scale), 9, 1)[:3] != b'\x5a\x5a\x5a', 1.5) is False: raise s.Fail('the strip with the colours below the picture could not be cut off')
        v = s.view; s.cut = (w, h); a = s.want; s.image['x'] += round((a[0] - w) * s.scale / 2) if a[0] * s.scale < v['width'] else 0; s.image['y'] += round((a[1] - h) * s.scale / 2) if a[1] * s.scale < v['height'] else 0; s.look()  # it lies in the middle again
def painter(name): return {'mspaint': Paint, 'pinta': Pinta}.get(name)


if __name__ == '__main__':
    import json, sys, time
    if len(sys.argv) < 3: sys.exit(__doc__)
    size_ = [int(v) for v in sys.argv[3:5]] or [1200, 800]; t = time.perf_counter(); r = plan(open(sys.argv[1], encoding='utf-8').read(), *size_); t = time.perf_counter() - t
    preview(r['ops'], *size_).save(sys.argv[2]); n = [o[0] for o in r['ops']]
    print(json.dumps({'ms': round(t * 1000), **{k: n.count(k) for k in ('pen', 'stroke', 'bucket', 'fill')}, 'points': sum(len(o[1]) for o in r['ops'] if o[0] == 'stroke'), 'notes': r['notes']}, ensure_ascii=False))
