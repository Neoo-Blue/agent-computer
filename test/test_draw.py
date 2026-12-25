# The planner of pc draw: plans drawings of our own, plays the strokes and fills back, and compares the picture with one painted straight from the shapes by separate code. No screen needed; the pictures go into a temporary folder
import math, pathlib, re, statistics, sys, time, xml.etree.ElementTree as ET
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); sys.stdout.reconfigure(encoding='utf-8')
import pc_draw as draw
from PIL import Image, ImageChops, ImageColor, ImageDraw, ImageFilter
import tempfile; HERE = pathlib.Path(tempfile.mkdtemp(prefix='pcdraw')); import atexit, shutil; atexit.register(shutil.rmtree, HERE, True); (HERE / 'work').mkdir(); bad = 0
def check(name, ok, about=''):
    global bad; bad += not ok; print('ok  ' if ok else 'BAD ', name, about)

DRAWINGS = {}
DRAWINGS['clock'] = '''<svg viewBox="0 0 400 400" xmlns="http://www.w3.org/2000/svg">
<circle cx="200" cy="200" r="180" fill="#fff8dc" stroke="#333333" stroke-width="10"/>
<g stroke="#333333" stroke-width="4"><line x1="200" y1="32" x2="200" y2="48"/><line x1="200" y1="352" x2="200" y2="368"/><line x1="32" y1="200" x2="48" y2="200"/><line x1="352" y1="200" x2="368" y2="200"/></g>
<g font-size="34" text-anchor="middle" dominant-baseline="central" fill="#333333"><text x="200" y="72">12</text><text x="264" y="89">1</text><text x="311" y="136">2</text><text x="328" y="200">3</text><text x="311" y="264">4</text><text x="264" y="311">5</text>
<text x="200" y="328">6</text><text x="136" y="311">7</text><text x="89" y="264">8</text><text x="72" y="200">9</text><text x="89" y="136">10</text><text x="136" y="89">11</text></g>
<line x1="200" y1="200" x2="140" y2="130" stroke="#111111" stroke-width="9" stroke-linecap="round"/><line x1="200" y1="200" x2="280" y2="110" stroke="#111111" stroke-width="6" stroke-linecap="round"/>
<line x1="200" y1="200" x2="210" y2="320" stroke="red" stroke-width="2.5"/><circle cx="200" cy="200" r="9" fill="red"/></svg>'''
DRAWINGS['house'] = '''<svg viewBox="0 0 800 600" xmlns="http://www.w3.org/2000/svg">
<rect width="800" height="600" fill="#87ceeb"/><circle cx="690" cy="95" r="48" fill="#ffd93b"/>
<g fill="white"><ellipse cx="170" cy="95" rx="60" ry="26"/><ellipse cx="215" cy="78" rx="48" ry="30"/><ellipse cx="258" cy="98" rx="52" ry="24"/></g>
<path d="M0 400 Q200 320 400 390 T800 370 V600 H0 Z" fill="#7cb342"/><path d="M340 600 C350 530 400 520 405 470 L455 470 C460 530 470 540 520 600 Z" fill="#d7b98a"/>
<rect x="500" y="150" width="34" height="90" fill="#8d4b32"/><rect x="290" y="270" width="270" height="200" fill="#f4d9a8" stroke="#6b4226" stroke-width="4"/><polygon points="265,272 425,140 585,272" fill="#c0392b" stroke="#6b4226" stroke-width="4" stroke-linejoin="round"/>
<rect x="400" y="370" width="60" height="100" fill="#6b4226"/><circle cx="448" cy="424" r="4" fill="gold"/>
<g fill="#bfe6ff" stroke="#6b4226" stroke-width="4"><rect x="318" y="310" width="58" height="52"/><rect x="484" y="310" width="58" height="52"/></g>
<g stroke="#6b4226" stroke-width="4"><path d="M347 310v52M318 336h58M513 310v52M484 336h58"/></g>
<rect x="112" y="380" width="26" height="100" fill="#795548"/><circle cx="125" cy="330" r="66" fill="#2e7d32"/><circle cx="85" cy="365" r="38" fill="#2e7d32"/><circle cx="165" cy="365" r="38" fill="#2e7d32"/>
<g fill="#e53935"><circle cx="110" cy="310" r="8"/><circle cx="150" cy="335" r="8"/><circle cx="100" cy="360" r="8"/></g>
<g stroke="#fafafa" stroke-width="7"><path d="M600 440v70M630 440v70M660 440v70M690 440v70M720 440v70M750 440v70M585 458h180M585 490h180"/></g>
<g stroke="#2e7d32" stroke-width="4"><path d="M210 560v-40M250 570v-44M290 556v-36"/></g><g fill="#e91e63"><circle cx="210" cy="514" r="11"/><circle cx="250" cy="520" r="11"/><circle cx="290" cy="514" r="11"/></g><g fill="#ffeb3b"><circle cx="210" cy="514" r="4.5"/><circle cx="250" cy="520" r="4.5"/><circle cx="290" cy="514" r="4.5"/></g></svg>'''
DRAWINGS['flower'] = '''<svg viewBox="0 0 300 400" xmlns="http://www.w3.org/2000/svg">
<path d="M150 170 C140 230 165 270 150 330" fill="none" stroke="#388e3c" stroke-width="9" stroke-linecap="round"/><path d="M153 270 C190 220 240 225 250 235 C235 270 190 285 153 270 Z" fill="#66bb6a" stroke="#388e3c" stroke-width="3"/><path d="M149 290 C110 245 65 255 55 265 C70 295 110 305 149 290 Z" fill="#66bb6a" stroke="#388e3c" stroke-width="3"/>
<g fill="#f48fb1" stroke="#ad1457" stroke-width="3"><ellipse cx="150" cy="65" rx="24" ry="46"/><ellipse cx="150" cy="65" rx="24" ry="46" transform="rotate(60 150 120)"/><ellipse cx="150" cy="65" rx="24" ry="46" transform="rotate(120 150 120)"/><ellipse cx="150" cy="65" rx="24" ry="46" transform="rotate(180 150 120)"/>
<ellipse cx="150" cy="65" rx="24" ry="46" transform="rotate(240,150,120)"/><ellipse cx="150" cy="65" rx="24" ry="46" transform="rotate(300 150 120)"/></g><circle cx="150" cy="120" r="27" fill="#ffca28" stroke="#ad1457" stroke-width="3"/>
<g fill="#8d6e63"><circle cx="142" cy="112" r="3"/><circle cx="158" cy="112" r="3"/><circle cx="150" cy="126" r="3"/><circle cx="137" cy="126" r="3"/><circle cx="163" cy="126" r="3"/></g>
<path d="M105 325 h90 l-12 62 h-66 z" fill="#d2691e"/><rect x="98" y="312" width="104" height="18" rx="5" fill="#a0522d"/></svg>'''
DRAWINGS['shapes'] = '''<svg viewBox="0 0 600 400" xmlns="http://www.w3.org/2000/svg">
<rect x="40" y="40" width="240" height="180" fill="#3f51b5"/><circle cx="280" cy="200" r="110" fill="#ff9800"/><polygon points="300,60 520,120 380,300" fill="#4caf50"/><rect x="200" y="150" width="150" height="80" rx="24" fill="#e91e63"/>
<ellipse cx="430" cy="260" rx="120" ry="60" fill="#9c27b0" transform="rotate(-20 430 260)"/><path d="M80 330 A60 60 0 0 1 200 330 Z" fill="#009688"/><path fill-rule="evenodd" d="M470 60 h100 v100 h-100 z M495 85 v50 h50 v-50 z" fill="#795548"/>
<path d="M100 120 q40 -60 80 0 t80 0 t80 0" fill="none" stroke="#212121" stroke-width="8"/><polyline points="350,340 380,300 410,350 440,300 470,350 500,300 530,340" fill="none" stroke="#f44336" stroke-width="5"/><circle cx="430" cy="240" r="30" fill="white"/><circle cx="150" cy="180" r="24" fill="white" stroke="#ffeb3b" stroke-width="6"/>
<polygon points="240,300 250,330 282,330 256,349 266,380 240,361 214,380 224,349 198,330 230,330" fill="#ffc107"/><line x1="30" y1="370" x2="180" y2="250" stroke="#607d8b" stroke-width="14" stroke-linecap="round"/></svg>'''
DRAWINGS['snowman'] = '''<svg viewBox="0 0 400 500" xmlns="http://www.w3.org/2000/svg">
<rect width="400" height="500" fill="#4a90d9"/><path d="M0 420 Q100 390 200 415 T400 405 V500 H0 Z" fill="white"/>
<g fill="white"><circle cx="40" cy="60" r="5"/><circle cx="95" cy="130" r="5"/><circle cx="330" cy="50" r="5"/><circle cx="365" cy="150" r="5"/><circle cx="60" cy="230" r="5"/><circle cx="345" cy="260" r="5"/><circle cx="290" cy="110" r="5"/></g>
<g stroke="#5d4037" stroke-width="6" stroke-linecap="round" fill="none"><path d="M135 270 L65 215 M88 233 L70 240 M88 233 L86 210"/><path d="M265 270 L335 215 M312 233 L330 240 M312 233 L314 210"/></g>
<circle cx="200" cy="380" r="85" fill="white" stroke="#b0bec5" stroke-width="3"/><circle cx="200" cy="270" r="65" fill="white" stroke="#b0bec5" stroke-width="3"/><circle cx="200" cy="175" r="48" fill="white" stroke="#b0bec5" stroke-width="3"/>
<rect x="150" y="122" width="100" height="12" fill="#212121"/><rect x="168" y="62" width="64" height="62" fill="#212121"/><rect x="168" y="106" width="64" height="12" fill="#d32f2f"/>
<circle cx="183" cy="165" r="5" fill="#212121"/><circle cx="217" cy="165" r="5" fill="#212121"/><polygon points="200,175 240,184 200,189" fill="#ff7043"/><path d="M178 197 Q200 214 222 197" fill="none" stroke="#212121" stroke-width="3" stroke-linecap="round"/>
<path d="M158 212 Q200 238 242 212 L246 228 Q200 254 154 228 Z" fill="#d32f2f"/><path d="M225 232 l12 52 l-20 4 l-8 -50 z" fill="#b71c1c"/><g fill="#212121"><circle cx="200" cy="268" r="6"/><circle cx="200" cy="294" r="6"/><circle cx="200" cy="345" r="6"/><circle cx="200" cy="375" r="6"/></g></svg>'''

# ---- the same shapes painted directly: strict XML, points along every curve, three times as large, the middle of each pixel taken
def matrix(s):
    m = [1, 0, 0, 1, 0, 0]
    for n, a in re.findall(r'(\w+)\(([^)]*)\)', s or ''):
        v = [float(x) for x in re.split(r'[ ,]+', a.strip())]
        if n == 'rotate': c, s_ = math.cos(math.radians(v[0])), math.sin(math.radians(v[0])); x, y = (v[1:] + [0, 0])[:2]; t = [c, s_, -s_, c, x - c * x + s_ * y, y - s_ * x - c * y]
        else: t = [1, 0, 0, 1, *(v + [0])[:2]] if n == 'translate' else [v[0], 0, 0, v[-1], 0, 0]
        m = [m[0] * t[0] + m[2] * t[1], m[1] * t[0] + m[3] * t[1], m[0] * t[2] + m[2] * t[3], m[1] * t[2] + m[3] * t[3], m[0] * t[4] + m[2] * t[5] + m[4], m[1] * t[4] + m[3] * t[5] + m[5]]
    return m
def trace(d):
    out, k, i, cur, start, last, cmd = [], re.findall(r'[A-Za-z]|-?\d*\.?\d+', d), 0, (0, 0), (0, 0), None, ''
    while i < len(k):
        if k[i].isalpha(): cmd = k[i]; i += 1
        c, rel = cmd.upper(), cmd.islower(); n = {'M': 2, 'L': 2, 'H': 1, 'V': 1, 'C': 6, 'Q': 4, 'T': 2, 'S': 4, 'A': 7, 'Z': 0}[c]; v = [float(x) for x in k[i:i + n]]; i += n; bx, by = cur if rel else (0, 0)
        if c == 'Z': out[-1][0] = True; cur = start; continue
        if c == 'H': p = [(v[0] + bx, cur[1])]
        elif c == 'V': p = [(cur[0], v[0] + by)]
        elif c == 'A': p = [(v[5] + bx, v[6] + by)]
        else: p = [(v[j] + bx, v[j + 1] + by) for j in range(0, n, 2)]
        if c == 'M': start = cur = p[0]; out.append([False, [cur]]); cmd = 'l' if rel else 'L'; continue
        if out[-1][0]: out.append([False, [cur]])
        if c in 'TS': p = [(2 * cur[0] - last[0], 2 * cur[1] - last[1]) if last else cur, *p]
        if c == 'A':  # only circles are used in the drawings
            r = v[0]; (x0, y0), (x1, y1) = cur, p[0]; h = math.hypot(x1 - x0, y1 - y0) / 2; r = max(r, h); q = math.sqrt(r * r - h * h) * (1 if v[3] != v[4] else -1); cx, cy = (x0 + x1) / 2 - q * (y1 - y0) / 2 / h, (y0 + y1) / 2 + q * (x1 - x0) / 2 / h
            a, b = math.atan2(y0 - cy, x0 - cx), math.atan2(y1 - cy, x1 - cx); b += 2 * math.pi if v[4] and b < a else -2 * math.pi if not v[4] and b > a else 0
            out[-1][1] += [(cx + r * math.cos(a + (b - a) * t / 90), cy + r * math.sin(a + (b - a) * t / 90)) for t in range(1, 91)]
        elif len(p) == 1: out[-1][1] += p
        else:
            q = [cur, *p]
            for t in range(1, 61):
                w = q
                while len(w) > 1: w = [((1 - t / 60) * a[0] + t / 60 * b[0], (1 - t / 60) * a[1] + t / 60 * b[1]) for a, b in zip(w, w[1:])]
                out[-1][1].append(w[0])
        last = p[-2] if len(p) > 1 else None; cur = p[-1]
    return out
def direct(svg, W, H, Z=3, m=None):  # M: the margin. A picture with a background of its own has none
    root = ET.fromstring(re.sub(r' xmlns="[^"]*"', '', svg)); vb = [float(x) for x in root.get('viewBox').split()]; m = max(3, round(.02 * min(W, H))) if m is None else m; s = min((W - 2 * m) / vb[2], (H - 2 * m) / vb[3]); ox, oy = (W - s * vb[2]) / 2 - s * vb[0], (H - s * vb[3]) / 2 - s * vb[1]
    im = Image.new('RGB', (W * Z, H * Z), 'white'); d = ImageDraw.Draw(im)
    def go(e, M, p):
        p = {**p, **e.attrib}; t = matrix(e.get('transform')); M = [M[0] * t[0] + M[2] * t[1], M[1] * t[0] + M[3] * t[1], M[0] * t[2] + M[2] * t[3], M[1] * t[2] + M[3] * t[3], M[0] * t[4] + M[2] * t[5] + M[4], M[1] * t[4] + M[3] * t[5] + M[5]]
        g = lambda k, d=0: float(e.get(k, d)); at = lambda x, y: ((M[0] * x + M[2] * y + M[4]) * Z - .5, (M[1] * x + M[3] * y + M[5]) * Z - .5); subs = []
        if e.tag in ('svg', 'g'):
            for k in e: go(k, M, p)
            return
        if e.tag in ('circle', 'ellipse'): rx, ry = g('rx', e.get('r')), g('ry', e.get('r')); subs = [[True, [(g('cx') + rx * math.cos(t * math.pi / 180), g('cy') + ry * math.sin(t * math.pi / 180)) for t in range(360)]]]
        elif e.tag == 'rect':
            x, y, w, h, r = g('x'), g('y'), g('width'), g('height'), g('rx')
            subs = [[True, [(cx + r * math.cos((a + t * 3) * math.pi / 180), cy + r * math.sin((a + t * 3) * math.pi / 180)) for cx, cy, a in ((x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180), (x + w - r, y + r, 270)) for t in range(31)]]]
        elif e.tag == 'line': subs = [[False, [(g('x1'), g('y1')), (g('x2'), g('y2'))]]]
        elif e.tag in ('polygon', 'polyline'): v = [float(x) for x in re.split(r'[ ,]+', e.get('points').strip())]; subs = [[e.tag == 'polygon', list(zip(v[::2], v[1::2]))]]
        elif e.tag == 'path': subs = trace(e.get('d'))
        z = math.sqrt(abs(M[0] * M[3] - M[1] * M[2])) * Z; fill, stroke, w = p.get('fill', 'black'), p.get('stroke', 'none'), float(p.get('stroke-width', 1)) * z; cap = p.get('stroke-linecap', 'butt')
        if e.tag == 'text':  # the letters are the planner's own, so only their place and size are compared
            f = float(p['font-size']); x = g('x') - (sum(draw.letter(c)[0][0] + 1.35 for c in e.text) - 1.35) * f / 20
            for c in e.text:
                wide, lines, k = draw.letter(c)[0]; subs += [[False, [(x + a * f / 10, g('y') + (b - 3.5) * f / 10) for a, b in draw.flat(l, 1, 0, 0, .001)[0] + ([l[1]] if l[0] else [])]] for l in lines]; x += (wide + 1.35) * f / 10
            stroke, fill, w, cap = fill, 'none', .095 * f * z, 'round'
        subs = [[c, [at(*q) for q in pts]] for c, pts in subs]
        if fill != 'none' and e.tag != 'line':
            mask = Image.new('1', im.size)
            for _, pts in subs:
                one = Image.new('1', im.size); ImageDraw.Draw(one).polygon(pts, fill=1); mask = ImageChops.logical_xor(mask, one)
            im.paste(ImageColor.getrgb(fill), mask=mask)
        if stroke != 'none':
            for closed, pts in subs:
                pts = pts + pts[:1] if closed else pts; r = w / 2
                for (ax, ay), (bx, by) in zip(pts, pts[1:]):
                    l = math.hypot(bx - ax, by - ay) or 1; nx, ny = -(by - ay) / l * r, (bx - ax) / l * r; d.polygon([(ax + nx, ay + ny), (bx + nx, by + ny), (bx - nx, by - ny), (ax - nx, ay - ny)], fill=stroke)
                for x, y in pts if closed or cap == 'round' else pts[1:-1]: d.ellipse((x - r, y - r, x + r, y + r), fill=stroke)
    go(root, [s, 0, 0, s, ox, oy], {}); im = im.resize((W, H), Image.Resampling.NEAREST); box = [round(v) for v in (ox + s * vb[0], oy + s * vb[1], ox + s * (vb[0] + vb[2]), oy + s * (vb[1] + vb[3]))]
    page = Image.new('RGB', (W, H), 'white'); page.paste(im.crop(box), box[:2]); return page  # what lies outside the viewBox is not seen

def compare(got, want, band=2):  # -> share of equal pixels farther than band from every edge of the wanted picture, how many of those are wrong
    size = 2 * band + 1; edge = ImageChops.difference(want.filter(ImageFilter.MaxFilter(size)), want.filter(ImageFilter.MinFilter(size))).convert('RGB').split(); flat = lambda im: im.point(lambda v: 255 if v else 0)
    edge = ImageChops.lighter(ImageChops.lighter(flat(edge[0]), flat(edge[1])), flat(edge[2])); d = ImageChops.difference(got, want).split(); wrong = ImageChops.lighter(ImageChops.lighter(*(x.point(lambda v: 255 if v > 5 else 0) for x in d[:2])), d[2].point(lambda v: 255 if v > 5 else 0))
    far = edge.histogram()[0]; off = ImageChops.multiply(wrong, ImageChops.invert(edge)); n = off.histogram()[255]; return 1 - n / far, n, off
def spills(ops, want, W, H):  # clicks that change nothing, and fills that ran out over what stays wrong to the end
    out = []; now = []; before = None; flat = lambda im: ImageChops.lighter(ImageChops.lighter(*(x.point(lambda v: 255 if v > 5 else 0) for x in im.split()[:2])), im.split()[2].point(lambda v: 255 if v > 5 else 0)); lost = flat(ImageChops.difference(draw.preview(ops, W, H), want))
    for i, op in enumerate(ops):
        if op[0] == 'fill':
            before = before or draw.preview(now, W, H); after = draw.preview(now + [op], W, H); d = flat(ImageChops.difference(before, after)); n = d.histogram()[255]; wrong = ImageChops.multiply(d, lost).filter(ImageFilter.MinFilter(5)).histogram()[255]; before = after
            if not n or wrong: out.append((i, op, n, wrong))
        now.append(op)
    return out

if __name__ == '__main__':
    W, H = 1200, 800
    for name, svg in DRAWINGS.items():
        ms = []
        for _ in range(3): t = time.perf_counter(); r = draw.plan(svg, W, H); ms.append((time.perf_counter() - t) * 1000)
        ops = r['ops']; got = draw.preview(ops, W, H); got.save(HERE / f'preview_{name}.png'); want = direct(svg, W, H); want.save(HERE / 'work' / f'want_{name}.png'); share, n, off = compare(got, want); off.save(HERE / 'work' / f'off_{name}.png')
        k = [o[0] for o in ops]; count = ', '.join(f'{k.count(x)} {x}' for x in ('pen', 'stroke', 'bucket', 'fill'))
        check(f'{name}: right colour', share >= .97, f'{share:.4%}, {n} pixels wrong; {len(ops)} ops ({count}), {sum(len(o[1]) for o in ops if o[0] == "stroke")} points, {min(ms):.0f} ms'); check(f'{name}: no leak', not spills(ops, want, W, H), str(spills(ops, want, W, H))); check(f'{name}: few operations', len(ops) < 300); check(f'{name}: notes', not r['notes'], str(r['notes']))
    lines = [[[0, 427], [300, 420], [600, 500]], [[0, 420], [500, 300], [0, 430]], [[0, 427]], [[724, 0], [0, 427]], [[0, 0], [90, 90]], [[0, 415], [0, 440]], [[1447, 420], [1447, 853]]]; begun = [draw.off_grips(p, 1448, 854) for p in lines]
    check('no line begins on a handle of the canvas', not any(draw.grip(q[0], 1448, 854, 1) for q in begun) and all(all(x in q for x in p) for p, q in zip(lines, begun)) and draw.off_grips([[0, 300], [90, 90]], 1448, 854) == [[0, 300], [90, 90]], str(begun))
    edge = '''<svg viewBox="0 0 1536 864" width="1536" height="864"><rect width="1536" height="864" fill="#0e1838"/><path d="M0 540 C140 500 260 520 400 548 C560 578 700 520 880 530 C1100 540 1300 500 1536 530 L1536 640 L0 640 Z" fill="#57467c"/>
<path d="M0 580 C180 552 320 572 480 588 C700 606 1000 560 1536 580 L1536 660 L0 660 Z" fill="#35345f"/><rect y="606" width="1536" height="140" fill="#1e3a4c"/><path d="M0 622 C200 606 380 616 560 612 L560 640 C360 646 180 640 0 652 Z" fill="#27495a"/><rect x="34" y="508" width="112" height="104" fill="#2d315f"/></svg>'''  # a narrow area that reaches the left edge: its neighbour there is not the last point of the row above
    r = draw.plan(edge, 1536, 864); share, n, _ = compare(draw.preview(r['ops'], 1536, 864), direct(edge, 1536, 864, m=0)); check('a narrow area at the edge of the picture', share >= .97, f'{share:.4%}')
    print('all good' if not bad else f'{bad} BAD'); sys.exit(bool(bad))
