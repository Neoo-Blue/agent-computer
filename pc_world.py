"""The screen with its hands, as the loop of a whole job (pc_task) needs them: World(P), P being the pc that runs.

What it sees comes from the eyes (P.E) and the camera, what it does goes through the hands (P.H), and what pays, deletes, sends or grants rights is asked of the person first. Everything in
here holds for every program: none is known by name. Where a program tells nothing of itself, its picture has to do."""
import os, re, time
from pc_task import Thing, Window, Wrong, Stop, plain
from pc_ways import form
import pc_lanes as L

ROLES = {'button': 'button', 'menubutton': 'button', 'splitbutton': 'button', 'switch': 'box', 'checkbox': 'box', 'radiobutton': 'choice', 'combobox': 'list', 'textfield': 'field', 'searchfield': 'field', 'textarea': 'field', 'incrementor': 'field', 'spinbutton': 'field',
         'link': 'link', 'image': 'picture', 'canvas': 'picture', 'option': 'item', 'listitem': 'item', 'treeitem': 'item', 'listbox': 'list', 'list': 'list', 'menuitem': 'entry', 'tab': 'tab', 'slider': 'slider', 'progressbar': 'progress', 'statictext': 'text', 'status': 'text', 'row': 'row', 'cell': 'cell',
         'column': 'column', 'document': 'document'}   # what the eyes call a thing, and what the model hears. All others only hold something
PRESSED = ('button', 'link', 'entry', 'tab', 'box', 'choice', 'item')
GRANTS = re.compile(r'\b(allow|grant|authori[sz]e|permit|give (access|control|permission)|trust|install|run anyway|run as administrator|enable (content|macros)|zulassen|erlauben|gewähren|installieren|vertrauen|autoriser|accorder|installer|permitir|autorizar|conceder|instalar|consenti|autorizza|installa)\b'
                    r'|разрешить|установить|доверять|允许|授权|授予|信任|安装|允許|授權|安裝|許可|インストール|信頼|허용|설치|신뢰', re.I)

GONE = re.compile(r'delet|remov|eras|uninstall|empty|lösch|entfern|deinstall|supprim|effac|désinstall|elimin|borrar|quitar|desinstal|exclu|apag|rimuov|cancell|disinstall|удал|очист|删除|刪除|移除|清空|卸载|削除|삭제|제거', re.I)   # what takes something away. Return never presses such a button in the bar of a window, only the one that a question offers

class World:
    def __init__(s, P):
        s.P, s.E, s.H = P, P.E, P.H; s.raw = {}; s.pics = {}; s.load = {}; s.seen = None; s.views = {}; s.asked = 0.0; s.paused = 0.0; s.on = [True]; s.touched = 0.0; s.home = None; s.said = []; s.hosts = None; s.used = set(); s.pages = {}; s.play = {}; s.due = {}; s.reel = None; s.read_ = {}
        s.H.EYE[1] = max(s.H.EYE[1], 9); s.H.hear(lambda: s.on[0] or any(j.alive for j in P.GOING)); s.before = {w['id'] for w in P.windows()}; s.work = {}; s.hid = False; s.yes = None
    def now(s): return time.perf_counter()
    def nap(s, secs):
        """Until something on the screen rings, SECS at most. How much the program in front works meanwhile is measured here, and only here: while it is read it works for us."""
        w = s.seen; p = s.family(w['pid']) if w else (); a = sum(map(s.H.worked, p)); t = time.perf_counter(); s.P.nap(secs); e = time.perf_counter(); d = e - t
        if w and d > .004: s.load[w['id']] = (sum(map(s.H.worked, p)) - a) / d; s.work[w['id']] = s.work.get(w['id'], t) if s.load[w['id']] >= .35 else e   # and since when without a pause
        s.person()
    def family(s, pid):
        """A program made of several processes works in all of them. But not where each page has one of its own: there the others belong to pages that nobody looks at."""
        if s.seen and s.H.modern(s.seen['hwnd']): return pid,
        at, kids = s.raw.get(('kids', pid), (0, (pid,)))
        if time.time() - at > 3:
            try: kids = tuple({pid, *s.H.children(pid)})[:12]
            except (OSError, s.P.Fail): kids = pid,
            s.raw['kids', pid] = time.time(), kids
        return kids
    def person(s):
        """The person has mouse or keyboard: they go first. It goes on when they have let go for a moment, and looks again before it does anything."""
        s.P.wanted()
        if not s.H.by_hand(): return False
        t = time.perf_counter(); s.H.let_go(of=L.me())
        while s.H.by_hand(1.5): s.P.wanted(); L.aside(time.sleep, .1)
        s.paused += time.perf_counter() - t; s.touched = time.perf_counter(); return True

    # what is there
    def host(s):
        """The processes from which this job was started, a terminal or the window of an agent: that is not what the job is about."""
        if s.hosts is None:
            s.hosts = set(); p = (L.me().env or os.environ).get('PC_CALLER') or ''; p = int(p) if p.isdigit() else 0
            desk = s.H.pid(s.H.U.GetShellWindow())[0]
            for _ in range(12):
                if p <= 4 or p in s.hosts or p == desk: break   # from there on it is the desktop of the person
                s.hosts.add(p); p = s.H.parent(p) or 0
        return s.hosts
    def windows(s):
        out = []; ws = s.P.windows(); mine = s.host()
        for w in ws:
            if w.get('minimized') or w['pid'] in mine and w['id'] in s.before and w['id'] not in s.used: continue   # what has come up during the job is not the window of the caller, even when one program shows both
            b = w['bounds']; owner = s.H.U.GetWindow(w['hwnd'], 4) or None; s.raw[w['id']] = w
            out.append(Window(w['id'], w['title'], s.P.short(w), 'dialog' if owner or s.P.blocks(w) else 'window', (b['x'], b['y'], b['width'], b['height']), owner and f'w-{owner}'))
        s.seen = s.raw.get(out[0].id) if out else None; return out
    def thing(s, n, pop=False):
        b = n.get('bounds') or {}; st = set(n.get('states') or []); role = ROLES[n['role']]; can = set(n.get('available_actions') or [])
        on = True if st & {'checked', 'pressed'} or role in ('item', 'tab', 'choice', 'row') and 'selected' in st else False if role in ('box', 'choice') or role == 'tab' or 'Toggle' in can and role != 'entry' else None
        v = n.get('value'); name = (n.get('name') or '').strip()
        return Thing(role, name[:200], None if v is None or role in ('text', 'item', 'link', 'button', 'tab', 'entry') and plain(v) == plain(name) else str(v), on if role != 'item' or on else None, 'disabled' not in st, 'focused' in st, (int(b.get('x', 0)), int(b.get('y', 0)), int(b.get('width', 0)), int(b.get('height', 0))), n, False, 0, 'secure' in st)
    def things(s, w, words=False):
        """All that can be used or read in a window: its controls, those of a menu that hangs open, and with WORDS what stands in its picture and no control tells."""
        r = s.raw[w.id]; out = []; pops = [h for h in s.E.popups(r['pid']) if h != r['hwnd']]
        for h in pops[:3]:
            try: out += [s.thing(n, True) for n in s.P.labelled(s.E.tree(h, secs=1.0), 'menu') if n['role'] in ROLES and 'offscreen' not in (n.get('states') or [])]
            except (s.E.Eyes, s.P.Fail): pass
        try: t = s.P.tree(r)
        except s.P.Fail as e: t = []; w.busy = e.code in ('TIMEOUT', 'APP_UNRESPONSIVE')
        X, Y, W_, H_ = w.box; page = max((n for n in t if n['role'] == 'document' and re.match(r'https?://', str(n.get('value') or ''))), key=lambda n: n['bounds']['width'] * n['bounds']['height'], default=None); s.pages[w.id] = re.sub(r'^https?://([^/:?#]+).*$', r'\1', page['value'], flags=re.S) if page else ''
        for n in t:
            if n['role'] not in ROLES or 'offscreen' in (n.get('states') or []): continue
            q = s.thing(n); up = n.get('inside')
            if not q.name and q.value is None and (q.role in ('text', 'list', 'row', 'cell', 'column', 'item', 'document') and not q.cursor or not n.get('ref_id')): continue
            if q.box[2] <= 0 or q.box[3] <= 0 or q.box[0] >= X + W_ or q.box[1] >= Y + H_ or q.box[0] + q.box[2] <= X or q.box[1] + q.box[3] <= Y: continue
            if q.role == 'text' and out and plain(out[-1].name) == plain(q.name) and s.within(q.box, out[-1].box): continue   # the words on a button, told once more
            if not q.box and q.role == 'list' and not q.name: continue
            out.append(q)
        if words: out += s.written(w, out)
        return out
    def quick(s, w, name):
        """The things of exactly this name that can be seen now. The program looks itself, in hundredths of a second, and need not tell its whole window. None: it has to be read."""
        r = s.raw.get(w.id) if w else None
        if not r or not name: return None
        X, Y, W_, H_ = w.box; out = []
        for h in [h for h in s.E.popups(r['pid']) if h != r['hwnd']][:3] + [r['hwnd']]:
            try: out += [s.thing(n) for n in s.E.find(h, name, secs=.6) if n['role'] in ROLES and n.get('ref_id') and 'offscreen' not in (n.get('states') or [])]
            except (s.E.Eyes, s.P.Fail): return None
        return [t for t in out if t.box[2] > 0 and t.box[3] > 0 and t.box[0] < X + W_ and t.box[1] < Y + H_ and t.box[0] + t.box[2] > X and t.box[1] + t.box[3] > Y]
    def cursor(s, w):
        """What has the cursor in this window. None: nothing, or it is somewhere else."""
        r = s.raw.get(w.id); g = s.E.focused(.5) if r else None
        return s.thing(g) if g and g['pid'] == r['pid'] and g['hwnd'] == r['hwnd'] and g['role'] in ROLES else None
    def holds(s, w, t):
        """All the text in a field, as it is now. None: it does not tell."""
        try: return s.E.text_of(t.ref['ref_id'], 1.0) if t.ref and t.ref.get('ref_id') else None
        except (s.E.Eyes, s.P.Fail): return None
    @staticmethod
    def within(a, b): return a[0] >= b[0] - 3 and a[1] >= b[1] - 3 and a[0] + a[2] <= b[0] + b[2] + 3 and a[1] + a[3] <= b[1] + b[3] + 3
    def written(s, w, told):
        r = s.raw[w.id]; X, Y = w.box[:2]; out = []; names = {plain(t.name) for t in told} | {plain(t.value) for t in told}
        try: lines = s.P.reads(r)
        except s.P.Fail: return []
        for q in lines:
            if q.get('part') or len(q['name'].strip()) < 1 or plain(q['name']) in names: continue
            l, t, rr, b = q['box']; out.append(Thing('text', q['name'].strip()[:200], box=(int(X + l), int(Y + t), int(rr - l), int(b - t)), read=True))
        return out
    def blind(s, w, things):
        """Does the program tell so little of what it shows that one has to see it? By how much of its window is taken up by things that say what they are."""
        X, Y, W_, H_ = w.box; n = 24; grid = [[False] * n for _ in range(n)]
        for t in things:
            x, y, b, h = t.box; large = b * h > .3 * W_ * H_
            if t.read or large and not (t.role in ('document', 'field', 'cell') and t.value) or not (t.name or t.value): continue
            for i in range(max(0, int((y - Y) * n / max(H_, 1))), min(n, int((y + h - Y) * n / max(H_, 1)) + 1)):
                for j in range(max(0, int((x - X) * n / max(W_, 1))), min(n, int((x + b - X) * n / max(W_, 1)) + 1)): grid[i][j] = True
        return sum(map(sum, grid)) < .3 * n * n

    # pictures: one of the window as it was, and whether it looks different now
    def shot(s, w, level=1):
        """The window as it looks now, half as wide and high (LEVEL 2: a quarter). Of the one in front straight from the graphics card, some milliseconds; any other has to be drawn by its program."""
        import numpy as np
        r = s.raw.get(w.id) if w else None
        if not r: return None
        x, y, b, h = map(int, w.box); cam = s.H.camera(); k = 1 << level
        if cam and (s.H.is_front(r['hwnd']) or s.E.clear(r['hwnd'], True)):
            try:
                X, Y, B, H = cam.screen(x + b // 2, y + h // 2).at; l, t, rr, q = max(x, X), max(y, Y), min(x + b, X + B), min(y + h, Y + H); b_, h_ = (rr - l) // k * k, (q - t) // k * k
                raw, _ = cam.take(l, t, b_, h_, level=level); return np.frombuffer(raw, np.uint8).reshape(h_ >> level, b_ >> level, 4)[:, :, :3]
            except OSError: s.H.EYE[2] = time.monotonic() + 20
        try: im = s.P.look(r); return np.asarray(im.resize((max(1, im.width // k), max(1, im.height // k))).convert('RGB'))[:, :, ::-1]
        except (s.P.Fail, ValueError, OSError): return None
    glimpse = shot
    @staticmethod
    def squares(a, b, level=1):
        """Which squares of 8 x 8 points look different. A cursor that blinks is a line, two points wide at most, and does not count."""
        import numpy as np
        if a is None or b is None or a.shape != b.shape: return None
        H, W_ = a.shape[0] // 8 * 8, a.shape[1] // 8 * 8; a, b = a[:H, :W_], b[:H, :W_]; d = np.zeros((H, W_), bool)
        for c in (0, 1, 2): x, y = a[..., c], b[..., c]; d |= (np.where(x > y, x - y, y - x) > (26 if level == 1 else 14))
        rows = np.nonzero(d.any(1))[0]
        if not len(rows): return np.zeros((H // 8, W_ // 8), bool)
        m = d.reshape(H // 8, 8, W_ // 8, 8); wide, high = m.any(1).sum(2), m.any(3).sum(1); return (wide > 2) & (high > 2) | (wide > 5) | (high > 7) & (wide > 2) if level == 1 else (wide > 1) & (high > 0)
    def restless(s, w, shape):
        k = s.pics.get(w.id)
        if not k: return False
        import numpy as np
        h = k['heat'] > 2.2; n, m = shape; return np.repeat(np.repeat(h, 2, 0), 2, 1)[:n, :m] if h.any() and h.shape[0] * 2 >= n and h.shape[1] * 2 >= m else False   # the squares of the small picture are twice as large
    def changed(s, w, was, but=None):
        """Does it look different from WAS? Without what never stands still (a film, a clock), and without the place BUT: a button also looks different when the pointer rests on it."""
        if was is None or w is None: return True
        c = s.squares(was, s.shot(w))
        if c is None: return True
        r = s.restless(w, c.shape)
        if r is not False and r.shape == c.shape: c = c & ~r
        if but: l, t, rr, q = [int(v / 16) for v in (but[0] - w.box[0] - 4, but[1] - w.box[1] - 4, but[0] + but[2] - w.box[0] + 4, but[1] + but[3] - w.box[1] + 4)]; c = c.copy(); c[max(0, t):q + 1, max(0, l):rr + 1] = False
        return bool(c.any())
    def mark(s, w):
        """A number that grows whenever something in the window has changed that does not change all the time."""
        import numpy as np
        if w is None: return 0
        p = s.shot(w, 2); k = s.pics.get(w.id)
        if p is None: return k['n'] if k else 0
        if not k or k['pic'].shape != p.shape: s.pics[w.id] = dict(pic=p, heat=np.zeros((p.shape[0] // 8, p.shape[1] // 8), np.float32), n=(k or dict(n=0))['n'] + 1); return s.pics[w.id]['n']
        c = s.squares(k['pic'], p, 2); k['pic'] = p; k['heat'] *= .85; new = c & ~(k['heat'] > 2.2); k['heat'][c] += 1; k['n'] += bool(new.any()); return k['n']
    def settled(s, w):
        r = s.raw.get(w.id) if w else None
        return not r or not s.H.hung(r['hwnd']) and not s.H.please_wait() and (s.load.get(r['id'], 0) < .35 or time.perf_counter() - s.work.get(r['id'], 1e9) > 6)   # one that never rests, a film or a game, is not waited for
    def settle(s, w, secs):
        end = time.perf_counter() + 4; n = s.mark(w); since = time.perf_counter(); s.saw(w)
        while time.perf_counter() - since < secs * .4 and time.perf_counter() < end:
            s.nap(.03); m = s.mark(w); s.saw(w)
            if m != n or not s.settled(w): n, since = m, time.perf_counter()
    def saw(s, w):
        """Keeps the last seconds in small pictures (film): what came of a key where everything moves cannot be told from one picture."""
        if s.reel is None: import pc_live; s.reel = pc_live.Film()
        p = s.shot(w, 2 if w.box[2] > 700 else 1) if w else None
        if p is not None: s.reel.saw(p[:, :, ::-1], time.perf_counter())
    SIZE = 1400
    def scale(s, w): return max(1.0, w.box[2] / s.SIZE, w.box[3] / 1000)
    def picture(s, w):
        """A JPEG of the window, at most 1400 points wide. Places in it are places in the talk with the model (place, spoken)."""
        import io
        from PIL import Image
        r = s.raw.get(w.id) if w else None
        if not r: return None
        try: s.P.LOOK[1] = 0; im = s.P.look(r)
        except s.P.Fail: return None
        k = s.scale(w); im = im.resize((round(im.width / k), round(im.height / k)), Image.LANCZOS) if k > 1 else im; f = io.BytesIO(); im.convert('RGB').save(f, 'JPEG', quality=80); return f.getvalue()
    def spoken(s, w, x, y): k = s.scale(w); return round((x - w.box[0]) / k), round((y - w.box[1]) / k)   # a place on the screen, as the model hears it
    def place(s, w, at): k = s.scale(w); return int(w.box[0] + (at[0] + .5) * k), int(w.box[1] + (at[1] + .5) * k)
    def file(s, path):
        try: q = os.stat(os.path.expandvars(os.path.expanduser(path))); return q.st_mtime_ns, q.st_size
        except (OSError, ValueError): return None

    # the beginning of a job, and what it is kept under
    def start(s, windows):
        """The window that the job begins with, and what is in it."""
        f = windows[0] if windows else None; return f, s.things(f) if f else []
    BEFORE = r'(?:\b(?:in|into|open|with|using|use|start|launch|run)\s+(?:the\s+)?|(?:打开|启动|运行|使用|用|在)\s*)["\u201c]?'
    def named(s, job):
        """What the job itself names as the place to work in: an address, or a program just as the Start menu calls it. None when that is not certain, or when it is open already."""
        if m := re.search(r'https?://[^\s"\u201d,;]+', job): return m[0].rstrip('.')
        found = [(m.start(), -len(a['name']), a['name']) for a in s.P.start_apps() if len(a['name']) > 2 and (m := re.search(s.BEFORE + re.escape(a['name']) + r'(?![\w-])', job, re.I))]
        if not found: return None
        name = min(found)[2]; return None if any(plain(name) == plain(form(w['title'])) for w in s.P.windows()) else name
    def place_of(s, w):
        """The website when the window shows a page and tells its address, else the program."""
        if w is None: return ''
        page = s.pages.get(w.id); return f'web_{s.P.site(page)}' if page else s.P.short(s.raw[w.id]) if w.id in s.raw else w.program
    def twice(s, keys):
        """Do these shortcuts do no harm when they come twice?"""
        return not s.P.SENT[0] and all(s.P.ONCE_MORE(k) for k in keys)
    def waited(s): return s.asked + s.paused
    def typed(s, w, texts, was):
        """'' when what was typed can be read again, or what is the matter."""
        r = s.raw[w.id]; bare = lambda t: re.sub(r'\s+', '', plain(t)); want = [bare(t) for t in texts if not re.match(r'[=+@-]', t.strip())]; end = time.perf_counter() + 1.2; seen = []; n = 0   # what begins with = is worked out: there its result stands
        same = lambda t, x: t in x or s.P.same_number(x, t) or len(x) > 20 and x.endswith('..') and t.startswith(x[:-2])   # 1.50 is 1.5
        while want:
            if w.id != s.home or not s.H.is_front(r['hwnd']): return ''   # the window that was typed into has made way: enter behind a name does that. What stands behind => tells whether it led there
            g = s.E.focused(.4); n += 1
            if g and 'secure' in (g.get('states') or []): return ''   # a password never tells what it holds
            has = s.E.text_of(g['ref_id'], 1.0) if g and g['pid'] == r['pid'] and g.get('ref_id') else None; left = [t for t in want if has is None or not same(t, bare(has))]
            if left and n % 3 == 1: seen = [bare(x) for t in s.things(w) for x in (t.name, t.value) if x]   # the cursor has gone on, to the next cell for example
            left = [t for t in left if not any(same(t, x) for x in seen)]
            if not left: return ''
            if time.perf_counter() > end or n > 4 and has is None and not seen: break   # it tells nothing of itself: then its picture has to do, and at once
            s.nap(.05)
        try:
            if all(s.P.told_by(s.P.reads(r, t), t[:60]) for t in texts): return ''
        except s.P.Fail: pass
        return '' if not want or s.changed(w, was) and has is None else 'typed, but it did not arrive as it was' + (f'. There stands now: "{has[-160:]}"' if has else '')

    # what the person is asked
    def says(s, w, name, things):
        """The window with the words of the question in its title: a bare OK or Yes says nothing by itself."""
        r = s.raw[w.id]
        return {**r, 'title': f'{r["title"]} ' + ' '.join(t.name for t in things() if t.role == 'text')[:300]} if w.kind == 'dialog' and s.P.clean(name) in s.P.PLAIN else r
    def allowed(s, w, name, things):
        """'' when it may be pressed, else why not. A yes holds until it was really pressed once: our question may have closed the menu in which it stood."""
        P = s.P; r = s.says(w, name, things); t = time.perf_counter(); this = P.short(r), name
        if s.yes and s.yes[0] == this and t - s.yes[1] < 60: return ''
        if (P.risk(r, name) or GRANTS.search(name or '')) and not P.YOLO.exists(): print(f'        (you are asked about "{name[:80]}")', flush=True)
        try:
            P.ONCE.clear(); P.wanted(); P.permit(r, name); s.yes = (this, t) if P.ONCE else None
            if GRANTS.search(name or '') and not P.YOLO.exists():
                P.SENT[0] = True; P.ASKED[w.id] = L.me()
                try: a = P.ask(f'The AI wants to press "{name[:80]}" in {P.short(r)}.\n\n{r["title"][:160]}', 'Just once')
                finally: P.ASKED.pop(w.id, None)
                if a != 'Just once': raise P.Fail(f'the person did not allow "{name}"')
                s.yes = this, time.perf_counter()
        except P.Fail as e: return f'nobody has answered the question about "{name}", so it was not done' if getattr(P.ask, 'silent', False) else str(e)
        finally: s.asked += (d := time.perf_counter() - t) * (d > .5)
        return ''
    def near(s, w, x, y):
        """What is written around a place, in points of the screen: as far as pc looks as well before it presses there (beside)."""
        P = s.P; r = s.raw[w.id]; z = P.unit(r); l, t = int(max(w.box[0], x - 130 * z)), int(max(w.box[1], y - 30 * z)); b, h = int(min(260 * z, w.box[0] + w.box[2] - l)), int(min(60 * z, w.box[1] + w.box[3] - t))
        try: return [q['name'] for q in P.words(P.piece(l, t, b, h), '') if not q.get('part') and len(q['name']) < 60 and abs(q['at'][0] + l - x) < 90 * z and abs(q['at'][1] + t - y) < 22 * z] if b > 8 and h > 8 else []
        except P.Fail: return []
    def refused(s, o, spot, w, things):
        """'' or why this order is not carried out. The rules of pc for what is pressed by name or by place, and two of the same kind for keys: return on a button is that button, and beside a button that sends it sends."""
        P = s.P; r = s.raw[w.id]
        if o.do == 'set' and o.text == 'off': return ''   # to take a tick away sends, buys and allows nothing
        if o.do in ('click', 'double', 'right', 'set', 'pick') and spot is not None:
            if spot.role == 'place':
                x, y = s.place(w, spot.box)
                try: P.ONCE.clear(); P.beside(r, x - w.box[0], y - w.box[1])
                except P.Fail as e: return str(e)
                return next((no for name in s.near(w, x, y) if GRANTS.search(name) and (no := s.allowed(w, name, things))), '')   # beside() knows what pays, deletes and sends, but not what grants rights
            return s.allowed(w, spot.name, things) if o.do != 'right' and (spot.role in PRESSED or spot.role in ('text', 'picture', 'row') and len(spot.name) < 60) else ''   # a button that is only painted is told as mere words
        keys = {k.split('+')[-1]: k for k in o.pressed if k.split('+')[-1] in ('enter', 'space', 'delete')}
        if not keys: return '' if o.do != 'drag' else s.thrown(o, w, things)
        g = s.E.focused(.5); c = s.thing(g) if g and g['pid'] == r['pid'] and g['role'] in ROLES else None   # where the cursor is: that is what these keys act on
        if c and c.role in PRESSED and not (c.role == 'box' and c.on) and (keys.get('enter') == 'enter' or keys.get('space') == 'space'):
            if no := s.allowed(w, c.name, things): return no
        many = c and c.role in ('field', 'document') and c.box[3] > 100 * P.unit(r)   # as high as several lines: there enter only makes a new one
        if c and c.role in ('item', 'row') and 'delete' in keys and (no := s.allowed(w, f'Delete {c.name}', things)): return no
        if 'enter' in keys and not (c and c.role in PRESSED) and not (many and keys['enter'] == 'enter') and (w.kind == 'dialog' or keys['enter'] != 'enter' or not c or c.role in ('field', 'document')):
            far = lambda b: abs(b['x'] + b['width'] / 2 - c.box[0] - c.box[2] / 2) + abs(b['y'] + b['height'] / 2 - c.box[1] - c.box[3] / 2) - (c.box[2] + c.box[3]) / 2 if c else 0
            if r.get('cls') == '#32770' and (d := s.H.ask(r['hwnd'], 0x400, ms=300) or 0) >> 16 == 0x534B: name = s.H.title(s.H.U.GetDlgItem(r['hwnd'], d & 0xffff) or 0).replace('&', ''); return s.allowed(w, name, things)   # a dialog of Windows itself says which button return presses
            try: send = next((n['name'] for n in s.E.kind(r['hwnd']) if n.get('name') and P.risk(r, n['name']) and not {'disabled', 'offscreen'} & set(n.get('states') or []) and (w.kind == 'dialog' or not GONE.search(n['name']) and far(n['bounds']) < 260)), None)
            except (s.E.Eyes, P.Fail): send = None
            if send and (no := s.allowed(w, send, things)): return no
        return ''
    def thrown(s, o, w, things):
        if len(o.points) == 2 and o.points[1].name and s.P.THROWN.search(o.points[1].name): return s.allowed(w, f'Delete {o.points[0]}', things)
        return ''
    def ask(s, question, choices=()):
        t = time.perf_counter(); a = s.P.ask(question, *(choices or ('Yes',))); s.asked += time.perf_counter() - t
        return None if getattr(s.P.ask, 'silent', False) else a

    # what the hands do
    def failed(f):
        def g(s, *a):
            try: return f(s, *a)
            except (s.P.Fail, s.E.Eyes, OSError) as e: raise Wrong(str(e)) from None
        return g
    @failed
    def to_front(s, w):
        r = s.raw[w.id]
        if not s.H.is_front(r['hwnd']): s.H.front(r['hwnd'])
        s.P.CLAIMED[w.id] = s.P.OF[r['pid']] = L.me(); s.home = w.id; s.used.add(w.id)
    @failed
    def click(s, x, how):
        r = s.raw[s.home]; w = s.home_(); more = {'double': {'count': 2}, 'right': {'button': 'right'}}.get(how, {})
        if x.role == 'place' or not x.ref or not x.ref.get('ref_id'):   # mere words, a picture: nothing the program could be asked to press, but the mouse can
            X, Y = s.place(w, x.box) if x.role == 'place' else s.mid(x)
            if how == 'hover': s.H.front(r['hwnd']); return s.H.glide(X, Y)
            s.E.PRESSED[:] = ['']; s.H.click(r['hwnd'], X, Y, more.get('button', 'left'), more.get('count', 1), (), True)
        elif how == 'hover': s.H.front(r['hwnd']); return s.H.glide(*s.mid(x))
        else: s.P.own_press(how, r, x.ref, more)
        if how != 'right': s.yes = None   # it was pressed: the yes is used up
    def mid(s, x):
        """Where a hand takes it. A row of a list where its name stands: whoever pulls at the empty part behind it draws a frame and takes nothing."""
        b = x.box; p = b[0] + int(min(b[2] / 2, 1.7 * b[3]) if x.role in ('item', 'row') and b[2] > 8 * b[3] else b[2] / 2), b[1] + b[3] // 2
        return s.P.in_reach(s.raw[s.home], x.ref, p) if x.ref and x.ref.get('ref_id') else p
    def signs(s, h, text):
        """At the pace that the place with the cursor can take: newer fields look a sign up later, when the next one may already lie in its place. And a window that has only just come up gets the cursor a moment later."""
        h = s.H.front(h); end = time.perf_counter() + 1
        while (f := s.H.focus().focus) and s.H.root(f) != s.H.root(h) and time.perf_counter() < end: time.sleep(.01)
        s.H.signs(h, text, .012 if s.H.cls(f or h).lower().startswith(s.H.SLOW) else 0)
    def home_(s): b = s.raw[s.home]['bounds']; return Window(s.home, box=(b['x'], b['y'], b['width'], b['height']))
    @failed
    def fill(s, x, text):
        r = s.raw[s.home]
        if x.ref is None and x.role != 'place': s.P.by_sight(s.home, text, x.name); return   # only its label could be read: the field lies beside it or below, and a whole text is never replaced
        if x.ref is None: s.click(x, 'click'); s.H.settle(.03, .4); s.H.press(r['hwnd'], 'ctrl+a'); return s.signs(r['hwnd'], text)
        n = x.ref
        if n['role'] == 'combobox' and n.get('ref_id'): n = next((c for c in s.E.inside(n['ref_id']) if c['role'] == 'textfield' and 'readonly' not in c['states']), n)   # the line inside it: what is set in the box around it is shown there, and its program never hears of it
        s.P.fill_(r, n, text, s.home, x.name)
    @failed
    def pick(s, x, text):
        r = s.raw[s.home]
        if x.ref is None: raise Wrong('that list can only be seen in the picture: click it, then its entry')
        if x.ref['role'] not in ('combobox', 'listbox', 'list', 'menubutton', 'textfield', 'searchfield'): raise Wrong(f'{x.role} "{x.name[:60]}" is no list with entries: click what is meant')
        s.P.chosen(r, x.ref, text, x.name); end = time.perf_counter() + .5
        while time.perf_counter() < end and 'expanded' in ((s.E.now(x.ref['ref_id']) or {}).get('states') or []):   # it still hangs open: the next click would only close it. Folding it up keeps what was chosen
            try: s.E.act(x.ref['ref_id'], 'collapse')
            except (s.E.Eyes, s.P.Fail): break
            time.sleep(.03)
    @failed
    def type(s, keys):
        """Texts and keys in turn, as one goes. Signs are sent as signs, so that no input method makes something else of them; a long text goes in at once."""
        r = s.raw[s.home]; h = r['hwnd']
        for i, (kind, v) in enumerate(keys):
            if kind == 'key': s.keys([v], i > 0); continue
            if i and keys[i - 1][0] == 'key': s.H.settle(.012, .25, True)
            g = s.E.focused(.4)
            if g and g['pid'] == r['pid'] and g['role'] in ('button', 'checkbox', 'radiobutton', 'switch', 'menubutton', 'link', 'menuitem'): raise Wrong(f'nothing was typed: the cursor is on the {ROLES[g["role"]]} "{(g.get("name") or "")[:50]}", where letters press things')
            if g: s.P.hides(g, v); s.hid = s.hid or 'secure' in (g.get('states') or [])
            slow = s.H.cls(s.H.focus().focus or h).lower().startswith(s.H.SLOW)   # some look a sign up only when the next one may already lie in its place: they get them one by one
            if len(v) > (120 if slow else 300):
                ref = g and g.get('ref_id'); bare = lambda t: re.sub(r'\s+', '', t or '')
                if s.H.paste(h, v, (lambda: bare(v)[-80:] in bare(s.E.text_of(ref))) if ref and s.E.text_of(ref) is not None else None): continue
            s.signs(h, v)
    @failed
    def keys(s, ks, moved=False):
        """Keys and shortcuts, one after the other. Whether they have done anything is looked at afterwards: a key that got lost is pressed once more by the loop."""
        r = s.raw[s.home]; h = r['hwnd']; s.H.listen()
        for i, k in enumerate(ks):
            if i: s.H.settle(.012, .3, True)
            if (i or moved) and k in ('enter', 'space') and (g := s.E.focused(.4)) and ROLES.get(g['role']) in PRESSED and (no := s.allowed(s.home_(), g.get('name') or '', list)): raise Wrong(no)   # the keys before it have moved the cursor, onto something nobody was asked about yet
            s.reel and s.reel.did(k); last = k.split('+')[-1]; name = k[:len(k) - len(last)] + {'enter': 'return', 'esc': 'escape'}.get(last, last); s.E.PRESSED[:] = [f'key {name}' if '+' in name or last == 'esc' or re.fullmatch(r'f\d+', last) else '']
            if not s.H.press(h, name, name == 'alt+f4' and s.P.came_up(r)): raise Wrong(f'there is no key called {k}')
            if last == 'esc' and i + 1 < len(ks): s.H.settle(.05, .4)   # what it closes gives the cursor back only when it has gone
        s.P.latin_off()
    @failed
    def hold(s, ks, secs):
        r = s.raw[s.home]; end = time.perf_counter() + min(secs, 20)
        try:
            s.H.hold_down(s.H.front(r['hwnd']), *ks)
            w = s.home_(); s.reel and [s.reel.did(k) for k in ks]
            while time.perf_counter() < end: time.sleep(min(.02, max(0, end - time.perf_counter()))); s.P.wanted(); s.H.steady(r['hwnd']); s.saw(w)
        finally: s.H.let_go(of=L.me()); s.H.opened(of=L.me())
    @failed
    def scroll(s, x, way, n):
        r = s.raw[s.home]; b = s.home_().box; X, Y = (x.box[0] + x.box[2] // 2, x.box[1] + x.box[3] // 2) if x else (b[0] + b[2] // 2, b[1] + b[3] * 3 // 5); n = int(n or 5)
        s.H.wheel(r['hwnd'], X, Y, {'down': -n, 'up': n, 'left': -n, 'right': n}[way or 'down'], way in ('left', 'right'))
    @failed
    def show(s, x):
        if x.ref and x.ref.get('ref_id'): s.E.act(x.ref['ref_id'], 'show')
    @failed
    def drag(s, spots):
        r = s.raw[s.home]; w = s.home_(); h = s.H.front(r['hwnd']); at = [s.place(w, x.box) if x.role == 'place' else s.mid(x) for x in spots]
        if any(x.role != 'place' for x in spots): return s.H.carry(h, at[0], h, at[-1])
        if len(at) == 2: return s.H.pull(h, *at)
        s.H.drag(h, at, steps=max(2, 40 // len(at)))
    @failed
    def open(s, what):
        was = s.P.PLAYING[0]; s.P.PLAYING[0] = True   # the window is enough: what the next order needs is waited for there
        try: s.P.opened([what]); s.used.add((s.P.OPENED.get(what) or {}).get('id'))   # also one that was there before: now it is meant
        finally: s.P.PLAYING[0] = was
    def let_go(s, end=True):
        s.due.clear(); s.play = {}
        try: s.H.let_go(of=L.me()); s.P.latin_off()
        except s.P.Fail: pass
        if end:
            s.on[0] = False
            try: s.P.smaller()
            except s.P.Fail: pass

    # for the small programs of the model (pc_react): every new picture, and hands that lose no time
    def level(s, w): return 0 if w.box[2] <= 700 else 1 if w.box[2] <= 1500 else 2
    def grain(s, w): return (1 << s.level(w)) / s.scale(w)
    @failed
    def frame(s, w, after):
        """The newest picture, red, green, blue, and when it came. None when nothing new has come within a moment."""
        import numpy as np
        s.person(); s.H.listen(); now = time.perf_counter()
        for k, t in list(s.due.items()):
            if now >= t: del s.due[k]; s.H.let_go(k, of=L.me())
        r = s.raw[w.id]; n = s.level(w); k = 1 << n; cam = s.H.camera()
        if s.H.DOWN: s.H.steady()
        elif not s.H.is_front(r['hwnd']): s.H.front(r['hwnd'])
        try:
            if not cam: raise OSError('no camera')
            x, y, b, h = s.H.frame(r['hwnd']); X, Y, B, H = cam.screen(x + b // 2, y + h // 2).at; l, t, b, h = max(x, X), max(y, Y), (min(x + b, X + B) - max(x, X)) // k * k, (min(y + h, Y + H) - max(y, Y)) // k * k
            raw, at = cam.take(l, t, b, h, after, .05, n)
            if raw is None: return None, at
            p = np.frombuffer(raw, np.uint8).reshape(h >> n, b >> n, 4)[:, :, 2::-1]
        except OSError:   # refused for the moment: then in the old way, which is slower
            if cam: s.H.EYE[2] = time.monotonic() + 20
            p, at = s.shot(w, n), time.perf_counter()
            if p is None: return None, at
            p = p[:, :, ::-1]
        if s.reel is None: import pc_live; s.reel = pc_live.Film()
        s.reel.saw(p, at); return p, at
    def words(s, w, eyes, say):
        """What a program may use, by name. The hands are the same as ever; what is pressed for a moment goes up by itself."""
        import pc_react as R
        r = s.raw[w.id]; h = r['hwnd']; me = L.me()
        if s.play.get('eyes') is not eyes:
            def hold(k): s.due.pop(k, None); s.H.hold_down(h, s.key(k)); s.reel and s.reel.did(k)
            def free(*ks): s.H.let_go(*[s.key(k) for k in ks], of=me) if ks else s.H.let_go(of=me)
            def press(k, secs=.045): hold(k); s.due[s.key(k)] = time.perf_counter() + secs
            def steer(off, minus, plus, near=8):
                go, other = (plus, minus) if off > 0 else (minus, plus)
                if s.key(other) in s.H.DOWN: free(other)
                if abs(off) > near: s.key(go) in s.H.DOWN or hold(go)
                elif s.key(go) in s.H.DOWN: free(go)
            def to(x, y): X, Y = s.place(w, (x, y)); s.H.send(s.H.move(X, Y))
            sore = [t for t in s.written(w, ()) if len(t.name) < 60 and (s.P.risk(r, t.name) or GRANTS.search(t.name))]   # what pays, deletes, sends or grants rights is asked about here as well. Looked for once, when the program begins
            def click(x, y, button='left'):
                X, Y = s.place(w, (x, y)); t = next((t for t in sore if t.box[0] - 30 <= X <= t.box[0] + t.box[2] + 30 and t.box[1] - 12 <= Y <= t.box[1] + t.box[3] + 12), None)
                if t and (no := s.allowed(w, t.name, list)): raise R.Halt(no)
                s.H.tap_at(h, X, Y, button)
            def number(area): return s.number(w, tuple(int(v) for v in area))
            def stop(text='it is over'): raise R.Halt(str(text))
            s.play = dict(eyes=eyes, born=time.perf_counter(), words=dict(blobs=eyes.blobs, moving=eyes.moving, at=eyes.at, hold=hold, free=free, press=press, steer=steer, to=to, click=click, number=number, say=lambda *a: say(' '.join(map(str, a))[:200]), stop=stop))
        return {**s.play['words'], 'now': time.perf_counter() - s.play['born']}
    @staticmethod
    def key(k): return {'enter': 'return', 'esc': 'escape', 'del': 'delete'}.get(str(k).lower(), str(k).lower())
    def number(s, w, area):
        """A number that stands there. It is read beside the program, twice a second at most: the last one read is the answer."""
        import threading
        at, v = s.read_.get(area, (0, None)); now = time.perf_counter()
        if now - at > .5 and not s.read_.get('busy'):
            s.read_['busy'] = True; (l, t), (r_, b) = s.place(w, area[:2]), s.place(w, area[2:])
            def read():   # without the lane of the job: it must not give the mouse away while the program presses
                try:
                    said = ' '.join(q['name'] for q in s.P.words(s.P.piece(l, t, max(8, r_ - l), max(8, b - t)), '') if not q.get('part')); m = re.search(r'-?\d[\d,. ]*', re.sub(r'(?<!\w)[\dOo.,]+(?!\w)', lambda q: q[0].replace('O', '0').replace('o', '0'), said)); s.read_[area] = time.perf_counter(), int(re.sub(r'\D', '', m[0]) or 0) if m else s.read_.get(area, (0, None))[1]
                except Exception: s.read_[area] = time.perf_counter(), s.read_.get(area, (0, None))[1]
                finally: s.read_['busy'] = False
            threading.Thread(target=read, daemon=True).start()
        return v
    def film(s, w):
        """How it looks now, and the last seconds as a row of small pictures."""
        import io
        p = s.picture(w); im = s.reel.sheet(secs=5, many=12) if s.reel else None
        if im is None: return p
        f = io.BytesIO(); im.convert('RGB').save(f, 'JPEG', quality=75); return [x for x in (p, f.getvalue()) if x]

    # what nobody has ordered
    def surprises(s, expected=()):
        """Windows that nag are put off (later, not now), a box that only complains is closed and its words are told, and what pushes itself in front while nobody did anything goes behind again. By the rules of pc, which name no program."""
        P = s.P; ws = P.windows(); now = tuple((w['id'], w['title']) for w in ws)
        if now == s.said or not ws: return []
        had = {i for i, _ in s.said}; s.said = now; out = []; r = s.raw.get(s.home); wish = [plain(m.text) for m in expected if m.kind == 'window' and not m.no]
        if not r or not had: return []
        new = [w for w in ws if w['id'] not in had]
        if not new or any(q and q in plain(w['title']) for w in new for q in wish): return []
        try:
            if s.H.U.IsWindow(r['hwnd']) and P.popups(P.main_of(r)['id'], None): out.append('(A window that came up by itself was put off with "later".)')
        except P.Fail: pass
        return out

def work(P, job):
    """pc task "JOB", from the request to the answer. Every step is told when it is done, and at the end how quick it was."""
    import json, pc_orders, pc_task, pc_think, pc_ways
    P.SENT[0] = False; P.LEFT.clear(); heard = [] if os.environ.get('PC_TASK_LOG') else None; mind = pc_think.Mind(pc_orders.GUIDE)
    if heard is not None:
        say = mind.say; mind.say = lambda text, picture=None: (heard.append(dict(at=time.perf_counter(), told=text, pictures=0 if picture is None else 1 if isinstance(picture, bytes) else len(picture))), say(text, picture))[1]
    task = None
    try: task = pc_task.Task(job, World(P), mind, lambda t: print(t, flush=True), pc_ways.Ways(str(P.ROOT / 'ways'))); out = task.run()
    finally:   # also when it is broken off in the middle: then the record says how far it came
        mind.close(); task and kept(P, job, task.out, mind, heard)
    r = pc_task.report(out); n = lambda v: '-' if v is None else f'{v:.1f} s'
    print(('' if out.done else 'NOT DONE: ') + out.said); print(f'({n(r["seconds"])} in all; the first movement after {n(r["first"])}, {r["acts"]} movements, {n(r["middle"])} between two of them in the middle, the longest standstill {n(r["still"])}' + (f' ({r["still_for"]})' if r['still_for'] else '') + f'; {r["wrong"]} put right, the model was asked {r["turns"]} times' + (f'; {n(r["person"])} waited for you' if r['person'] else '') + ')')
    return 0 if out.done else 1
def kept(P, job, out, mind, heard):
    """The record of a job, on this computer only: every step with its times. The newest forty stay."""
    import json, pc_task
    try:
        out.ended = out.ended or time.perf_counter(); d = P.ROOT / 'tasks'; d.mkdir(exist_ok=True); [f.unlink(missing_ok=True) for f in sorted(d.glob('*.json'))[:-40]]
        steps = [dict(order=a.order, at=a.moved and round(a.moved - out.began, 2), ended=round((a.ended or out.ended) - out.began, 2), ok=a.ok, why=a.why, again=a.again) for a in out.acts]
        (d / f'{time.strftime("%Y%m%d-%H%M%S")}.json').write_text(json.dumps(dict(job=job, said=out.said, **pc_task.report(out), steps=steps, model=mind.turns, **(dict(talk=[dict(h, at=round(h['at'] - out.began, 2)) for h in heard]) if heard else {})), ensure_ascii=False, indent=1), encoding='utf-8')
    except OSError: pass
