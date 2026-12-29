"""The screen with its hands, as the loop of a whole job (pc_task) needs them: World(P), P being the pc that runs.

What it sees comes from the eyes (P.E) and the camera, what it does goes through the hands (P.H), and what pays, deletes, sends or grants rights is asked of the person first (pc_asks).
Everything in here holds for every program: none is known by name. Where a program tells nothing of itself, its picture has to do."""
import collections, os, re, time
from pc_asks import Asks, GIVES, PASTING, PRESSED, SHELL, is_heavy
from pc_orders import called
from pc_shell import RUNS
from pc_view import Views
from pc_task import FILES, Given, Thing, Window, Wrong, plain
from pc_ways import SECRET, form
import pc_lanes as L

ROLES = {'button': 'button', 'menubutton': 'button', 'splitbutton': 'button', 'switch': 'box', 'checkbox': 'box', 'radiobutton': 'choice', 'combobox': 'list', 'textfield': 'field', 'searchfield': 'field', 'textarea': 'field', 'incrementor': 'field', 'spinbutton': 'field',
         'link': 'link', 'image': 'picture', 'canvas': 'picture', 'option': 'item', 'listitem': 'item', 'treeitem': 'item', 'listbox': 'list', 'list': 'list', 'menuitem': 'entry', 'tab': 'tab', 'slider': 'slider', 'progressbar': 'progress', 'statictext': 'text', 'status': 'text', 'row': 'row', 'cell': 'cell',
         'column': 'column', 'document': 'document'}   # what the eyes call a thing, and what the model hears. All others only hold something
if os.name != 'nt': ROLES['menu'] = 'entry'   # there the words of a menu bar stand in the window like everything else, and an entry that unfolds more is called so too
STAYS = re.compile(r'((ctrl|shift)\+)*(enter|up|down|left|right|home|end|pageup|pagedown|backspace|delete)')   # keys that move within a text
ADDRESS = re.compile(r'https?://[A-Za-z0-9._~:@%\[\]-]+(?:[/?#][^\s"\u201c\u201d,;\uff0c\u3002\uff1b\uff1a\uff01\uff1f\u3001\uff08\uff09\u300a\u300b\u300c\u300d\u3010\u3011]*)?')   # in a sentence that goes on behind it without a blank as well
CHAIN = re.compile(r'[!-~]{25,}')   # a path, an address: readers of pictures leave such a long chain of signs out, so that it is not seen there says nothing
WORD = re.compile(r'[\u3040-\u9fff]{1,3}|[^\W_\u3040-\u9fff]+')   # in a script without blanks three signs are a word

PATH = re.compile(r'''(?:[A-Za-z]:|~|(?<![\w:/\\]))[\\/](?![\\/])[^\s"'<>|?*;,]*''')   # a file or a folder in a sentence or a command. No address, and nothing on a server
def usual():
    """The folders in which everybody keeps files, as this computer calls them."""
    home = os.path.expanduser('~'); its = []
    if os.name == 'nt':
        import ctypes as C, uuid
        for n in ('B4BFCC3A-DB2C-424C-B029-7FE99A87C641', 'FDD39AD0-238F-46AF-ADB4-6C85480369C7', '374DE290-123F-4565-9164-39C4925E467B', '33E28130-4E1E-4676-835A-98395C3BC3BB', '4BD8D571-6D19-48D3-BE97-422220080E43', '18989B1D-99B5-455B-841C-AB7C74E4DDFC'):   # desktop, documents, downloads, pictures, music, videos
            b = C.c_wchar_p()
            if not C.windll.shell32.SHGetKnownFolderPath(uuid.UUID(n).bytes_le, 0x4000, None, C.byref(b)) and b.value: its.append(b.value); C.windll.ole32.CoTaskMemFree(b)
    else:
        try:
            with open(os.path.join(os.environ.get('XDG_CONFIG_HOME') or os.path.join(home, '.config'), 'user-dirs.dirs'), errors='replace') as f: its = [os.path.expandvars(d) for d in re.findall(r'^XDG_\w+_DIR="([^"]+)"', f.read(), re.M)]
        except OSError: pass
    return list(dict.fromkeys([home, *(its or [os.path.join(home, n) for n in ('Desktop', 'Documents', 'Downloads', 'Pictures', 'Music', 'Movies')])]))
def in_its_way(text, shown):
    """Does a field show this text in a way of its own? C:C stands in the box for cells as C1:C1048576, 1/2 as 01/02/2026: every word, number and sign of it, in this order, with more between them. A letter that was lost or came twice is no such way."""
    cut = lambda t: [x.lstrip('0') or '0' if x.isdigit() else x for x in re.findall(r'\d+|[^\W\d_]+|[^\w\s]|_', plain(t))]; rest = iter(cut(shown)); return bool(cut(text)) and all(x in rest for x in cut(text))
class World(Asks, Views):
    source = ''        # the file out of which the last text was read, for the program itself does not tell it
    put = None         # (kind, name) of what had the cursor when the last text was typed
    into = None        # (that text, the field or cell it was typed into, its kind), when keys behind it may have taken the cursor away
    go = None          # the browser that the job wants, when it names one
    order = ()         # the windows as they lie, the first one in front
    filled = None      # [what was filled last, with what, has return been pressed there?]
    side = None        # (the window of the same program that lay in front before, how it looked before something was typed)
    echo = 0           # when a window was read last
    rested = True      # had it nothing to do before that?
    cut = False        # was there no time to tell all that is in it?
    fluent = os.name != 'nt'   # does it take a program no longer to tell all that is in a window than to find one name in it?
    eyed = {}          # window -> how many seconds it has taken to read its picture. The same for all jobs
    showing = {}       # window -> (its title, the file that it shows, when that was looked up)
    lines = {}         # the picture of a list that does not say what it shows -> what stands in it, None as long as that is being read. For all jobs as well
    bar = None         # [the part of the window that was clicked, or that had the keyboard when a key was pressed; the part that has had it since; does a text cursor stand there?; was it a click?]
    def __init__(s, P, job=''):
        s.P, s.E, s.H = P, P.E, P.H; s.job = job; s.runs = None, 0, False; s.raw = {}; s.pics = {}; s.load = {}; s.naps = {}; s.seen = None; s.paused = 0.0; s.on = [True]; s.touched = 0.0; s.home = None; s.said = []; s.hosts = None; s.used = set(); s.pages = {}; s.boxes = {}; s.wrote = {}; s.cost = {}; s.born = {}; s.sought = {}; s.legible = set(); s.play = {}; s.due = {}; s.reel = None; s.read_ = {}; s.titled = {}; s.tip = None
        s.epoch = time.time(); s.hints = []; s.spots = -9, []; s.nearby = {}; s.sleepy = set()   # for files that are called only by their name
        s.H.EYE[1] = max(s.H.EYE[1], 9); s.H.hear(lambda: s.on[0] or any(j.alive for j in P.GOING)); s.before = {w['id'] for w in P.windows()}; s.work = {}; s.heard = time.monotonic(); s.went_on = True; L.me().lent = s.lent
    def now(s): return time.perf_counter()
    def nap(s, secs):
        """Until something on the screen rings, SECS at most. How much the program in front works meanwhile is measured here, and only here: while it is read it works for us."""
        w = s.seen; p = s.family(w['pid']) if w else (); a = sum(map(s.H.worked, p)); t = time.perf_counter(); s.P.nap(secs); e = time.perf_counter(); d = e - t
        if w and t - s.echo < .4:   # it has only just been read, and goes on working for that a moment longer. Else reading makes work, work is a reason to read again, and it never comes to rest
            s.naps.pop(w['id'], None); s.load[w['id']] = 0
            if s.rested: s.work[w['id']] = e
        elif w and d > .004:   # Windows counts such work in steps of 16 ms: only over a quarter of a second they say something
            m = [x for x in s.naps.get(w['id'], ()) if e - x[0] < 1.5] + [(e, d, sum(map(s.H.worked, p)) - a)]
            while len(m) > 1 and sum(x[1] for x in m[1:]) >= .25: m.pop(0)
            s.naps[w['id']] = m; long = sum(x[1] for x in m); s.load[w['id']] = sum(x[2] for x in m) / max(long, .25); s.work[w['id']] = s.work.get(w['id'], t) if s.load[w['id']] >= .35 or long < .2 else e   # and since when without a pause. A moment is too short to tell
        if s.bar and w: s.writes()
        s.person()
    def writes(s):
        """After a click into a text, or a key that stays in it: in which part of the window is the cursor? The part that has the keyboard, and the one in which a cursor stands."""
        b = s.bar; g = s.H.focus(); at = getattr(g, 'caret', None)
        if g.focus and s.H.belongs(g.focus, b[0]): b[1] = g.focus; b[2] = b[2] or bool(at) and s.H.belongs(at, g.focus) or b[3] and s.H.beam()   # above a text the pointer is the bar for writing, also where a program paints its cursor itself
        return g.focus, at if at and s.H.belongs(at, b[0]) else None
    def back(s, r):
        """The cursor was in a text a moment ago, and since then another part of the same window has taken the keyboard, a pane that has unfolded by itself. It goes back, for the cursor still stands there."""
        if not s.bar: return
        s.H.taken(r['hwnd'], 3); now, left = s.writes(); part, had, sure, clicked = s.bar; had = had or left   # a program that is busy takes the click and what is typed behind it only later, and the pane may come in between: so it is waited for
        if now and had and (left or sure and clicked) and not s.H.belongs(now, part) and s.H.root(now) == s.H.root(part) and s.H.U.IsWindowVisible(had): s.H.give(had)   # a key may have taken it to the next field: then no cursor is left behind
    def family(s, pid):
        """A program made of several processes works in all of them. But not where each page has one of its own: there the others belong to pages that nobody looks at."""
        if s.seen and s.H.modern(s.seen['hwnd']): return pid,
        at, kids = s.raw.get(('kids', pid), (0, (pid,)))
        if time.time() - at > 3:
            try: kids = tuple({pid, *s.H.children(pid)})[:12]
            except (OSError, s.P.Fail): kids = pid,
            s.raw['kids', pid] = time.time(), kids
        return kids
    def lent(s, l):
        """The person has taken the computer over, with the keys on the label. Nothing is pressed and nothing is looked at until they give it back; then the loop goes on from what is there. With a mere touch it is otherwise: see below."""
        t = time.perf_counter(); s.H.let_go(of=l); s.due.clear(); l.yours = True; print('        (you have taken over: it waits until you give the computer back)', flush=True)
        try:
            while s.H.yours() and not l.left(): L.aside(time.sleep, .05)
        finally: l.yours = False
        if l.left(): return   # nobody waits for the job any more, and wanted() ends it
        s.H.got_back(); secs = time.perf_counter() - t; s.paused += secs; s.touched = time.perf_counter(); s.heard = time.monotonic(); s.filled = s.bar = s.yes = s.side = None; raise Given(secs)   # what was typed into a shell still counts: nobody knows whether they have taken it away
    def person(s):
        """The person has mouse or keyboard: they go first. It goes on when they have let go for a moment. TOUCHED: when they have pressed something, for then the cursor may be somewhere else."""
        s.P.wanted(); now = time.monotonic(); since, s.heard = s.heard, now
        if not s.H.by_hand(min(max(now - since, 1.0), 20)): return False   # since it was looked at last: an order may take longer than a second
        t = time.perf_counter(); s.H.let_go(of=L.me()); s.due.clear()
        while s.H.by_hand(1.5): s.P.wanted(); L.aside(time.sleep, .1)
        if any(n >= 100 and at > since - 1 for at, n in list(s.H.BY_HAND)): s.touched = time.perf_counter()
        s.paused += time.perf_counter() - t; s.heard = time.monotonic(); return True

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
            s.raw[w['id']] = w; s.born.setdefault(w['id'], time.perf_counter()); out.append(s.window(w)); t = w['title'].strip('*\u2022\u25cf ')
            if s.titled.get(w['id'], ('',))[0] != t: s.titled[w['id']] = t, time.perf_counter()
        home = s.raw.get(s.home); others = [w for w in out if s.H.floats(s.raw[w.id]['hwnd']) and w.id not in s.used and not (home and home['pid'] == s.raw[w.id]['pid'])]   # a badge, a hint, a face in the corner that some other program keeps on top of everything: it never takes the keyboard, so nobody works in it
        for w in others: w.kind = 'note'; out.remove(w); out.append(w)
        act = next((w for w in out if s.raw[w.id].get('is_focused') and w.kind != 'note'), None)   # the one that has the keyboard is the one in front. Another one may float above it: a small window of the same program, a film that is kept on top
        if act and act is not out[0]: out.remove(act); out.insert(0, act)
        s.order = [w.id for w in out]; s.seen = s.raw.get(out[0].id) if out else None; return out
    def window(s, w): b = w['bounds']; owner = s.H.U.GetWindow(w['hwnd'], 4) or None; return Window(w['id'], w['title'], s.P.short(w), 'dialog' if owner or s.P.blocks(w) else 'window', (b['x'], b['y'], b['width'], b['height']), owner and f'w-{owner}')
    def home_(s): return s.window(s.raw[s.home])
    def thing(s, n, bare=False):   # BARE: nothing lies over its window, so what is on the screen there is its own
        b = n.get('bounds') or {}; st = set(n.get('states') or []); role = ROLES[n['role']]; can = set(n.get('available_actions') or [])
        on = True if st & {'checked', 'pressed'} or role in ('item', 'tab', 'choice', 'row') and 'selected' in st else False if role in ('box', 'choice') or role == 'tab' or 'Toggle' in can and role != 'entry' else None
        v = n.get('value'); name = (n.get('name') or '').strip()
        if v is None and bare and n.get('unsaid') and 'offscreen' not in st: v = s.stands_in(n)
        return Thing(role, name[:200], None if v is None or role in ('text', 'item', 'link', 'button', 'tab', 'entry') and plain(v) == plain(name) else str(v), on if role != 'item' or on else None, 'disabled' not in st, 'focused' in st, (int(b.get('x', 0)), int(b.get('y', 0)), int(b.get('width', 0)), int(b.get('height', 0))), n, False, 0, 'secure' in st)
    def stands_in(s, n):
        """What such a list shows, read off its place on the screen, once for every picture it has had. That is done beside everything else: whoever asks first gets no answer, and nobody waits for one."""
        import threading
        try: im = s.P.piece(*(int(n['bounds'][k]) for k in ('x', 'y', 'width', 'height'))); n['unsaid'] = k = im.size, im.tobytes()
        except (s.P.Fail, OSError, ValueError): return None
        def read():
            try: s.lines[k] = s.P.one_line(im)
            except Exception: s.lines[k] = ''   # then it stays unsaid
        if k not in s.lines: len(s.lines) > 200 and s.lines.clear(); s.lines[k] = None; threading.Thread(target=read, daemon=True).start()
        return s.lines.get(k) or None
    def complete(s, things):
        """Somebody is about to be told of these things: what is being read at this moment is waited for, which takes some hundredths of a second for each."""
        end = time.perf_counter() + .3
        for t in things:
            if t.value is not None or not t.ref or not isinstance(k := t.ref.get('unsaid'), tuple): continue
            while s.lines.get(k, '') is None and time.perf_counter() < end: time.sleep(.005)
            t.value = s.lines.get(k) or None
    def told(s, n, w):
        """What the eyes have found, as a thing, when it is one and belongs to this program. Or to a browser that draws the pages of it, a process of its own: then it is enough that this window is the one in front."""
        r = s.raw[w.id]; return s.thing(n) if n and (n.get('pid', r['pid']) == r['pid'] or n.get('hwnd') == r['hwnd']) and n['role'] in ROLES else None
    def arrived(s, r):
        """Questions reach a window before the click or the key that still lies in its queue: asked at once, it would tell how it was before, and do nothing of what it was told until it has answered."""
        if time.time() - s.H.LAST[0] < .3: s.H.taken(r['hwnd'], .15)
    def things(s, w, words=False, told=None, secs=None):
        """All that can be used or read in a window: its controls, those of a menu that hangs open, and with WORDS what stands in its picture and no control tells. WORDS may be what is looked for: then it is read only in
        the languages that are needed for that. TOLD: its controls, when they have only just been read. SECS: so long it may take, then what has been told by then has to do."""
        if told is not None: return told + s.written(w, told, words if isinstance(words, str) and w.kind != 'dialog' else None)
        r = s.raw[w.id]; out = []; s.arrived(r); pops = [h for h in s.E.popups(r['pid']) if h != r['hwnd']]
        for h in pops[:3]:
            try: out += [s.thing(n) for n in s.P.labelled(s.E.tree(h, secs=1.0), 'menu') if n['role'] in ROLES and (n.get('name') or n['role'] != 'menu') and 'offscreen' not in (n.get('states') or [])]
            except (s.E.Eyes, s.P.Fail): pass
        for h in [] if os.name == 'nt' else s.E.hints(r['pid'])[:1]:   # the little explanation of a program that draws with Qt, or of a Mac: it tells its words itself
            try: out += [Thing('text', n['name'][:200], box=(*(int(n['bounds'][k]) for k in ('x', 'y', 'width', 'height')),)) for n in s.E.tree(h, secs=.3) if n.get('name')]
            except (s.E.Eyes, s.P.Fail): pass
        at = time.perf_counter()
        s.cut = False
        try: seen = getattr(s.P, 'IN_SIGHT', {}); t = s.P.tree(r, **seen) if secs is None else s.P.labelled(raw_ := s.E.tree(r['hwnd'], secs=secs, **seen), None); s.cut = secs is not None and getattr(raw_, 'cut', None) == 'time'
        except (s.E.Eyes, s.P.Fail) as e: t = []; w.busy = s.cut = getattr(e, 'code', '') in ('TIMEOUT', 'APP_UNRESPONSIVE')
        s.rested = s.load.get(w.id, 0) < .35 and (s.rested or at - s.echo > .4); s.echo = time.perf_counter(); s.cost[w.id] = max(s.echo - at, .7 * s.cost.get(w.id, 0))   # one that took long once will do so again
        X, Y, W_, H_ = w.box; page = max((n for n in t if n['role'] == 'document' and re.match(r'https?://', str(n.get('value') or ''))), key=lambda n: n['bounds']['width'] * n['bounds']['height'], default=None); s.pages[w.id] = re.sub(r'^https?://([^/:?#]+).*$', r'\1', page['value'], flags=re.S) if page else ''
        bare = not pops and s.order[:1] == [w.id]; holds = None; raw = ''   # the last thing that has words of its own, and the last text just as it was told
        s.boxes[w.id] = [((int(b['x']), int(b['y']), int(b['width']), int(b['height'])), n.get('name') or '') for n in t if n['role'] == 'dialog' and 'offscreen' not in (n.get('states') or []) and (b := n.get('bounds') or {}).get('width')]
        for n in t:
            if n['role'] not in ROLES or 'offscreen' in (n.get('states') or []): continue
            q = s.thing(n, bare)
            if not q.name and q.value is None and (q.role in ('text', 'list', 'row', 'cell', 'column', 'item', 'document') and not q.cursor or n['role'] == 'menu' or not n.get('ref_id')): continue
            if q.box[2] <= 0 or q.box[3] <= 0 or n['role'] not in ('menu', 'menuitem') and (q.box[0] >= X + W_ or q.box[1] >= Y + H_ or q.box[0] + q.box[2] <= X or q.box[1] + q.box[3] <= Y): continue   # the menus of a program on a Mac lie at the top of the screen, outside its window
            if q.role == 'text' and holds and plain(q.name) in plain(holds.name) and s.within(q.box, holds.box): continue   # the words on a button, told once more
            if q.role == 'text' and out and out[-1].role == 'text' and abs(q.box[1] - out[-1].box[1]) < 5 and abs(q.box[3] - out[-1].box[3]) < 5 and -2 <= (gap := q.box[0] - out[-1].box[0] - out[-1].box[2]) < 1.2 * q.box[3] and len(out[-1].name) < 160:   # one line in several pieces: "Thank you, " and "Mira" and "!"
                a = out[-1]; now = n.get('name') or ''; a.bits = (a.bits or [(a.name, a.box)]) + [(q.name, q.box)]; a.name = (a.name + (' ' if gap > .2 * q.box[3] or raw[-1:].isspace() or now[:1].isspace() else '') + q.name)[:200]; a.box = (a.box[0], min(a.box[1], q.box[1]), q.box[0] + q.box[2] - a.box[0], max(a.box[3], q.box[3])); a.ref = None; raw = now; continue
            if q.role != 'text' and q.name and q.role != 'document': holds = q
            raw = n.get('name') or ''; out.append(q)
        if s.tip and s.tip[2] and max(abs(p - q) for p, q in zip(s.tip, s.H.S.pointer())) < 4: out.append(Thing('text', s.tip[2][:200], box=(*s.tip[:2], 1, 1)))   # the pointer still lies there
        if words: out += s.written(w, out, words if isinstance(words, str) and w.kind != 'dialog' else None)
        return out
    def says(s, w):
        """All that a window tells at this moment, asked in passing while something is waited for (FLUENT). It is no reading after which the work of its program counts for nothing (nap), else nobody would ever know whether it is at work. None: that took long a moment ago."""
        t0 = time.perf_counter(); at, took = s.sought.get((w.id, ''), (0, 0))
        if t0 - at < 4 * took > .4: return None
        echo, rested = s.echo, s.rested
        try: return s.things(w, secs=.6)
        finally: s.echo, s.rested = echo, rested; now = time.perf_counter(); s.sought[w.id, ''] = now, now - t0
    def quick(s, w, name):
        """The things of exactly this name that can be seen now. The program looks itself, in hundredths of a second, and need not tell its whole window. None: it has to be read."""
        r = s.raw.get(w.id) if w else None
        if not r or not name: return None
        s.arrived(r); X, Y, W_, H_ = w.box; out = []; began = time.perf_counter(); at, took = s.sought.get((w.id, name), (0, 0))
        if began - at < 4 * took > .4: return None   # to look for this name took it long, and would again: meanwhile its picture tells sooner
        try:
            pops = [h for h in s.E.popups(r['pid']) if h != r['hwnd']][:3]
            for h in pops + [r['hwnd']]:
                found = s.E.find(h, name, secs=.6)
                if len(found) > 11: return None   # there may be more of them than it tells
                out += [s.thing(n, not pops and s.order[:1] == [w.id]) for n in found if n['role'] in ROLES and n.get('ref_id') and 'offscreen' not in (n.get('states') or [])]
        except (s.E.Eyes, s.P.Fail): return None
        finally:
            now = time.perf_counter(); s.sought[w.id, name] = now, now - began
            if now - began > .3: s.cost[w.id] = max(s.cost.get(w.id, 0), now - began)   # so all that it is asked will take long, for as long as it is busy
        return [t for t in out if t.box[2] > 0 and t.box[3] > 0 and (t.ref['role'] in ('menu', 'menuitem') or t.box[0] < X + W_ and t.box[1] < Y + H_ and t.box[0] + t.box[2] > X and t.box[1] + t.box[3] > Y)]
    def reveal(s, w, name):
        """Something of this name that lies out of sight, further down for example: its program brings it into sight itself. False when there is not just one, or when it cannot do that: then the wheel has to do."""
        def here(a, b): a, b = a.get('bounds') or {}, b.get('bounds') or {}; return bool(a.get('width') and b.get('width')) and all(abs(a[k] + a[n] / 2 - b[k] - b[n] / 2) <= max(a[n], b[n]) / 2 for k, n in (('x', 'width'), ('y', 'height')))   # a cell and the link in it have the same name
        try: far = [n for n in s.E.find(s.raw[w.id]['hwnd'], name, secs=.6) if n.get('ref_id') and 'offscreen' in (n.get('states') or [])]; return bool(far) and all(here(n, far[-1]) for n in far[:-1]) and s.E.act(far[-1]['ref_id'], 'show') == 'ok'
        except (s.E.Eyes, s.P.Fail, KeyError): return False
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
    def written(s, w, told, want=None, again=False):
        """What stands in its picture and nobody has told. AGAIN: looked at a second time, enlarged differently."""
        r = s.raw[w.id]; names = {plain(t.name) for t in told} | {plain(t.value) for t in told}; t0 = time.perf_counter()
        if s.eyeing(w) > .5 and any(t.value and t.role in ('field', 'document') and t.box[2] * t.box[3] > .5 * w.box[2] * w.box[3] for t in told) and s.P.a_terminal(r): return []   # a terminal tells every word that stands in it, and to read its picture as well takes a second
        try: lines = (s.P.again_read if again else s.P.reads)(r, want)
        except s.P.Fail: return []
        len(s.eyed) > 200 and s.eyed.clear(); s.eyed[w.id] = max(s.eyed.get(w.id, 0), time.perf_counter() - t0)   # the longest counts: of a picture that has hardly changed only the piece that is new is read
        return s.of_picture(w, lines, names)
    def newer(s, w, was, want, told=()):
        """What stands in those places of its picture that look different from WAS, and is not told by one of these things: TOLD. None: all of it has to be read, for too much is different, or may be read, for that takes no time."""
        k = w.id, s.mark(w), id(was)
        if s.newest[0] != k:
            its = s.parts(w, was, told)
            try: s.newest = k, None if its is None else s.of_picture(w, [q for b in its for q in s.P.words_in(s.P.look(s.raw[w.id]), b, want)], set())
            except (s.P.Fail, s.E.Eyes): return None
        return s.newest[1]
    def second(s, w, told, want):
        """The second look, beside everything else. Gives a function for what it has found: None as long as it is still looking."""
        import threading; r = s.raw[w.id]; got = []; names = {plain(t.name) for t in told} | {plain(t.value) for t in told}
        def look(im):
            try: got.append(s.P.again_read(r, want, im))
            except Exception: got.append([])   # whoever waits for it is to hear something
        try: im = s.P.look(r)
        except (s.P.Fail, s.E.Eyes): return lambda: []
        threading.Thread(target=look, args=(im,), daemon=True).start(); return lambda: s.of_picture(w, got[0], names) if got else None
    @staticmethod
    def of_picture(w, lines, names):
        """The lines that were read off its picture as things, without those that its program has told already."""
        X, Y = w.box[:2]; out = []
        for q in lines:
            if q.get('part') or len(q['name'].strip()) < 1 or plain(q['name']) in names: continue
            l, t, rr, b = q['box']; out.append(Thing('text', q['name'].strip()[:200], box=(int(X + l), int(Y + t), int(rr - l), int(b - t)), read=True, bits=[(v, (int(X + x), int(Y + y), int(g), int(h))) for v, x, y, g, h in q.get('bits') or ()]))
        return out
    def eyeing(s, w): return s.eyed.get(w.id) or getattr(s.H, 'READING', .1)   # so many seconds it takes to read its picture
    def slow(s, w):
        """Does it take long to ask this window, and longer than to read its picture? Then its picture comes first. Windows reads one in a tenth of a second, a program of ours on Linux needs seconds for it."""
        return bool(w) and s.cost.get(w.id, 0) > max(.3, s.eyeing(w))
    def blind(s, w, things):
        """Does the program tell so little of what it shows that one has to see it? By how much of its window is taken up by things that say what they are. A page that has nearly nothing in it draws everything itself."""
        if not w: return False   # the last window has closed meanwhile
        page = max((t for t in things if t.role == 'document' and re.match(r'\w+://', t.value or '')), key=lambda t: t.box[2] * t.box[3], default=None)
        if page: return sum(1 for t in things if t is not page and (t.name or t.value) and s.within(t.box, page.box)) < 6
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
                if b_ >= k <= h_: raw, _ = cam.take(l, t, b_, h_, level=level); return np.frombuffer(raw, np.uint8).reshape(h_ >> level, b_ >> level, 4)[:, :, :3]
                if b < k or h < k: return None   # a program that is just starting: its window has no size yet, or is no more than a line. One that lies beyond the edge draws itself
            except OSError: s.H.EYE[2] = time.monotonic() + 20
        try: im = s.P.look(r); return np.asarray(im.resize((max(1, im.width // k), max(1, im.height // k))).convert('RGB'))[:, :, ::-1]
        except (s.P.Fail, ValueError, OSError): return None
    glimpse = shot
    LABELS = ('text', 'button', 'link', 'entry', 'tab', 'item', 'box', 'choice', 'column', 'cell')   # whose name is what stands on it
    newest = None, None   # (which window, how it looks, compared with what), what is new in it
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
    def news(s, w, was):
        """The squares in which a window looks different from WAS (shot), without what never stands still: a film, a clock. None: nobody can tell."""
        c = None if was is None or w is None else s.squares(was, s.shot(w))
        if c is None: return None
        r = s.restless(w, c.shape); return c & ~r if r is not False and r.shape == c.shape else c
    def parts(s, w, was, told=()):
        """The places of a window that look different from WAS, in its own points, the largest one first. None: all of it has to be read, for too much has changed or nobody can tell what, or may be read, for that takes no time. Without those in which one of the things TOLD says itself what stands there."""
        c = s.news(w, was) if s.eyeing(w) > .5 else None; size = lambda b: (b[2] - b[0]) * (b[3] - b[1])
        if c is None or c.shape != (int(w.box[3]) // 16, int(w.box[2]) // 16): return None   # one that hangs over the edge of the screen: its picture begins there, and not at its own edge
        for t in told:
            if t.read or not (t.name and t.role in s.LABELS or t.value and len(t.value) < 2000 and t.role in ('field', 'document', 'cell', 'list') and not re.match(r'\w+://', t.value)): continue   # of a long text it may tell only the beginning, and the value of a page is its address
            x, y = t.box[0] - w.box[0], t.box[1] - w.box[1]; c[max(0, y // 16):max(0, -(-(y + t.box[3]) // 16)), max(0, x // 16):max(0, -(-(x + t.box[2]) // 16))] = False
        if c.mean() > .3: return None
        its = s.P.gather([(l - 30, t - 12, r + 30, u + 12) for l, t, r, u in s.P.places(c, 16)]); return sorted(its, key=size, reverse=True) if sum(map(size, its)) < .3 * w.box[2] * w.box[3] else None
    def changed(s, w, was, but=None):
        """Does it look different from WAS? Without what never stands still, and without the place BUT: a button also looks different when the pointer rests on it."""
        c = s.news(w, was)
        if c is None: return True
        if but: l, t, rr, q = [int(v / 16) for v in (but[0] - w.box[0] - 4, but[1] - w.box[1] - 4, but[0] + but[2] - w.box[0] + 4, but[1] + but[3] - w.box[1] + 4)]; c = c.copy(); c[max(0, t):q + 1, max(0, l):rr + 1] = False
        return bool(c.any())
    def mark(s, w):
        """A number that grows whenever something in the window has changed that does not change all the time."""
        import numpy as np
        if w is None: return 0
        p = s.shot(w, 2); k = s.pics.get(w.id)
        if p is None: return k['n'] if k else 0
        if not k or k['pic'].shape != p.shape: s.pics[w.id] = dict(pic=p, heat=np.zeros((p.shape[0] // 8, p.shape[1] // 8), np.float32), life=0, n=(k or dict(n=0))['n'] + 1); return s.pics[w.id]['n']
        c = s.squares(k['pic'], p, 2); at, was = k.get('turn') or (-9, None); t = time.perf_counter(); blinks = 0 < c.sum() < 5 and t - at < 1.3 and not s.squares(was, p, 2).any()   # something small is again as it was a moment ago: a cursor that is a block, as in a terminal
        if c.any(): k['turn'] = t, k['pic']
        k['pic'] = p; k['life'] = k['life'] * .9 + bool(c.any()); hot = k['heat'] > 2.2; k['heat'] *= .85; new = c & ~(k['heat'] > 2.2); k['heat'][c] += 1; k['n'] += bool(new.any() and not blinks or (hot & ~(k['heat'] > 2.2)).any()); return k['n']   # what has moved all the time and stands still now is news as well: a counter that has come to its end
    def looked(s, w): k = s.pics.get(w.id) if w else None; return k and k['pic']   # how it looked when it was last marked
    def another(s, w, was, drawn=False):
        """Is most of the window another picture than WAS, another page or another screen of a game? What never stands still does not count. DRAWN: or most of what is drawn in it. On a black page that is a line of text and nothing else."""
        k = s.pics.get(w.id) if w else None; c = s.squares(was, k['pic'], 2) if k else False
        if c is None or c is False: return c is None   # None: it has another size now
        calm = ~(k['heat'] > 2.2); c = c & calm; n, m = c.shape
        if not drawn or c.mean() > .5: return bool(c.mean() > .5)
        now, had = (calm & s.drawn(p) for p in (k['pic'], was)); c, now, had = (x[1:-1, 1:-1] for x in (c, now, had))   # without its frame, which is always the same
        return bool(now.sum() > 3 and c.sum() > .5 * (c | now | had).sum())   # nothing at all is no other screen: the next one is on its way
    @staticmethod
    def drawn(p):   # where in a small picture something is drawn: all squares that are not of one colour
        n, m = p.shape[0] // 8, p.shape[1] // 8; q = p[:n * 8, :m * 8].reshape(n, 8, m, 8, -1); return (q.max((1, 3)) - q.min((1, 3)) > 40).any(-1)
    def bare(s, w): p = s.shot(w, 2); return p is not None and s.drawn(p)[5:-1, 1:-1].sum() < 4   # a page that is still on its way: nothing is drawn below the bars of its browser
    def moves(s, w):
        """Is there life in it: something that never stands still, or something that wanders, now here, now there? Also a moment after it has come to rest: many a game stops when a life is lost. A clock is none."""
        k = s.pics.get(w.id) if w else None; return bool(k) and k['life'] > 4
    def settled(s, w):
        r = s.raw.get(w.id) if w else None
        return not r or not s.H.hung(r['hwnd']) and not s.patience(r) and (s.load.get(r['id'], 0) < .35 or time.perf_counter() - s.work.get(r['id'], 1e9) > 6)   # one that never rests, a film or a game, is not waited for
    def patience(s, r):
        """Does it ask for patience? Its pointer is an hourglass. But one over a window that a question has switched off says nothing, neither of that window nor of the question in front of it: it waits for an answer, however long."""
        if not s.H.please_wait() or not s.H.U.IsWindowEnabled(r['hwnd']): return False
        at = s.H.pointer(); v = at and s.H.under(*at); return not v or bool(s.H.U.IsWindowEnabled(v))
    def barred(s, w):
        """Has a question switched this window off?"""
        r = s.raw.get(w.id) if w else None; return bool(r) and not s.H.U.IsWindowEnabled(r['hwnd'])
    def running(s, w):
        """Is a command still at work in this terminal, also when nothing of it shows? Only where the system tells it."""
        r = s.raw.get(w.id) if w else None; tells = getattr(getattr(s.H, 'S', None), 'running', None); t = time.perf_counter()
        if not r or not tells or not s.P.a_terminal(r): return False
        if s.runs[0] != r['pid'] or t - s.runs[1] > .5: s.runs = r['pid'], t, tells(r['pid'])
        return s.runs[2]
    def labours(s, w):
        """How long it has been at work without a pause."""
        r = s.raw.get(w.id) if w else None
        return 0 if not r else 99 if s.H.hung(r['hwnd']) or s.patience(r) else 0 if s.load.get(r['id'], 0) < .35 else time.perf_counter() - s.work.get(r['id'], time.perf_counter())
    def settle(s, w, secs, sooner=None):
        """Until it has come to rest. SOONER: is a tenth of a second of that enough?"""
        end = time.perf_counter() + 1.5 * secs; n = s.mark(w); since = time.perf_counter(); s.saw(w)
        while (still := time.perf_counter() - since) < secs * .4 and time.perf_counter() < end:
            if still > .1 and sooner and sooner(): return
            s.nap(.03); m = s.mark(w); s.saw(w)
            if m != n or not s.settled(w): n, since = m, time.perf_counter()
    def saw(s, w):
        """Keeps the last seconds in small pictures (film): what came of a key where everything moves cannot be told from one picture."""
        if s.reel is None: import pc_live; s.reel = pc_live.Film()
        p = s.shot(w, 2 if w.box[2] > 700 else 1) if w else None
        if p is not None: s.reel.saw(p[:, :, ::-1], time.perf_counter())
    SIZE = 1400
    def scale(s, w): return max(1.0, w.box[2] / s.SIZE, w.box[3] / 1000)
    def around(s, w, t):
        """The part of a window that is worth seeing when somebody wants to look at this thing: x, y, w, h on the screen."""
        X, Y, W_, H_ = w.box; x, y, b, h = (*s.place(w, t.box), 1, 1) if t.role == 'place' else t.box; b_, h_ = min(W_, max(b + 60, 480)), min(H_, max(h + 40, 320)); return int(min(max(X, x + b / 2 - b_ / 2), X + W_ - b_)), int(min(max(Y, y + h / 2 - h_ / 2), Y + H_ - h_)), int(b_), int(h_)
    def text(s, w, t=None):
        """All the text of a field, or of the document or page in this window, also what is out of sight. None: it tells none. An editor that says nothing of its text shows a file, and which one stands in its title: then it is read
        out of that file, as it was last saved (SOURCE)."""
        s.source = ''
        def of(n):
            try: return s.E.text_of(n['ref_id'], 3.0) if n and n.get('ref_id') else None
            except (s.E.Eyes, s.P.Fail): return None
        if t is not None: return of(t.ref) or t.value or t.name
        path = s.shown_file(w); lies = path and s.saved(path)
        def tells():
            end = time.perf_counter() + 5; z = s.P.unit(s.raw[w.id])
            while True:   # a field of one line is no document. When there is nothing else a page may still be on its way: that gets a moment, a table or a dialog has none
                try: pages = [q for n in s.E.kind(s.raw[w.id]['hwnd'], 50030, whole=False) if (q := s.told(n, w))]
                except (s.E.Eyes, s.P.Fail): pages = []
                for q in sorted(pages, key=lambda q: -q.box[2] * q.box[3])[:2]:   # asked for alone: a page may take seconds to tell all that is on it
                    if (v := of(q.ref)) and len(v.strip()) > 40: return v
                there = s.things(w); all_ = sorted((q for q in there if q.role == 'document' or q.role == 'field' and q.box[3] > 80 * z), key=lambda q: -q.box[2] * q.box[3])
                for q in all_:
                    if (v := of(q.ref)) and len(v.strip()) > 1: return v
                if lies or s.settled(w) and (all_ or time.perf_counter() > end - 4.2) or time.perf_counter() > end: break
                s.nap(.15)
            return '\n'.join(' = '.join(dict.fromkeys(x for x in (q.name, q.value) if x)) for q in there if q.role in ('text', 'cell', 'item', 'row')) or None
        v = tells()
        if lies and s.silent(v, lies): s.source = path; return lies
        return None if v and all(len(l) < 40 and len(l.split()) < 6 for l in v.splitlines()) and s.draws(w) else v   # nothing but what is written on tabs and buttons
    def draws(s, w):
        """Is the cursor in an editor that draws its text itself? What is typed there goes into a field as small as a point, which holds nothing."""
        n = s.E.focused(.5); b = (n or {}).get('bounds') or {}; return bool(n) and n['role'] == 'textfield' and 0 < max(b.get('width', 0), b.get('height', 0)) < 4 and not (n.get('value') or '').strip()
    @staticmethod
    def silent(told, text):
        """Does what a program tells say nothing of this text? No line of it stands there, and not most of the words at its beginning, as in a table that is told cell by cell. A few of them stand in the names of files and headings beside it."""
        flat = lambda x: ' '.join(x.split()).casefold(); told = flat(told or ''); words = set(re.findall(r'\w{3,}', text[:2000].casefold()))
        return not (flat(text) in told or any(len(l) > 11 and l in told for l in map(flat, text[:50000].splitlines())) or sum(x in told for x in words) > max(1, len(words) * .66))
    @staticmethod
    def saved(path):
        """What stands in a file. '' when it is no text, or too much of it."""
        try:
            if os.path.getsize(path) > 2e6: return ''
            with open(path, 'rb') as f: b = f.read()
        except OSError: return ''
        if b[:2] in (b'\xff\xfe', b'\xfe\xff'): return b.decode('utf-16', 'replace')
        try: t = b.decode('utf-8-sig')
        except UnicodeDecodeError: t = b.decode('cp1252', 'replace')
        return '' if re.search(r'[\0-\x08\x0e-\x1a]', t) or not t.strip() else t.replace('\r\n', '\n')
    def shown_file(s, w):
        """The file that a window shows, going by its title: "wind.py - kite - Editor", "*wind.py (~/kite)", "C:\\kite\\wind.py". It has to lie where this job can mean it, and in a folder that the title names when it names one. '' when there is none or
        several could be meant. Not of a page, a terminal or a question: they may be called like a file and show something else."""
        r = s.raw[w.id]; real = lambda p: os.path.expandvars(os.path.expanduser(p))
        parts = [q for q in (q.strip(' *\u25cf\u2022\u200e\u200f"\'') for q in re.split(r'\s+[-\u2013\u2014|\u2022\u00b7]\s+|[()\[\]]', w.title)) if q]
        name = next((m[1] for q in parts if (m := re.fullmatch(r'(?:.*[\\/])?([^\\/:*?"<>|]+\.\w{1,8})', q))), '')
        if not name or w.kind == 'dialog' or s.pages.get(w.id) or s.P.short(r) in s.P.BROWSERS or s.P.a_terminal(r): return ''
        if whole := next((p for p in map(real, [*FILES.findall(w.title), *filter(PATH.match, parts)]) if os.path.isfile(p)), ''): return whole
        others = [os.path.basename(q.rstrip('\\/')).casefold() for q in parts if not q.endswith(name)]; folders = [real(q) for q in parts if PATH.match(q)]; one = lambda ps: list({os.path.realpath(p): p for p in ps if os.path.isfile(p)}.values())
        got = [*s.lies(name), *(os.path.join(d, name) for d in folders)]; end = time.perf_counter() + .3
        for d in s.spots[1]:   # a project has folders of its own, and a file of this name may lie in several of them
            for at, below, files in os.walk(d) if os.path.basename(d).casefold() in others else ():
                if name in files: got.append(os.path.join(at, name))
                below[:] = [b for b in below if b[0] != '.' and b != 'node_modules']
                if time.perf_counter() > end: return ''
        got = one(got); its = [p for p in got if set(others) & {d.casefold() for d in re.split(r'[\\/]', os.path.dirname(p))}]
        best = its or got if len(others) < 2 else its   # of two other names in a title one is that of the program. What is the other one, when no folder is called so?
        return best[0] if len(best) == 1 else ''
    def beginning(s, w, t, most):
        """The first MOST signs of the text of one thing, when it can tell them at once. None otherwise: nobody waits for that."""
        try: return s.E.beginning(t.ref['ref_id'], most) if t.ref and t.ref.get('ref_id') else None
        except (s.E.Eyes, s.P.Fail): return None
    def picture(s, w, part=None):
        """A JPEG of the window, at most 1400 points wide. Places in it are places in the talk with the model (place, spoken). PART: only this piece of it, enlarged."""
        import io
        from PIL import Image
        r = s.raw.get(w.id) if w else None
        if not r: return None
        try: s.P.LOOK[1] = 0; im = s.P.look(r)
        except s.P.Fail: return None
        if part: x, y = part[0] - w.box[0], part[1] - w.box[1]; im = im.crop((x, y, x + part[2], y + part[3])); k = max(1 / 3, part[2] / s.SIZE, part[3] / 1000); f = io.BytesIO(); im.resize((round(im.width / k), round(im.height / k)), Image.LANCZOS).convert('RGB').save(f, 'JPEG', quality=85); return f.getvalue()
        k = s.scale(w); im = im.resize((round(im.width / k), round(im.height / k)), Image.HAMMING) if k > 1 else im; f = io.BytesIO(); im.convert('RGB').save(f, 'JPEG', quality=80); return f.getvalue()
    def spoken(s, w, x, y): k = s.scale(w); return round((x - w.box[0]) / k), round((y - w.box[1]) / k)   # a place on the screen, as the model hears it
    def place(s, w, at): k = s.scale(w); return int(w.box[0] + (at[0] + .5) * k), int(w.box[1] + (at[1] + .5) * k)
    def file(s, path):
        """When it was written and how large it is, None when it is not there. One that is named without its folder: of all with that name, wherever this job can mean it, the one that was written last since the job began. An older one proves nothing."""
        f = os.path.expandvars(os.path.expanduser(path)); bare = not os.path.dirname(f); got = []
        for p in s.lies(f) if bare else [f]:
            try: q = os.stat(p)
            except (OSError, ValueError): continue
            if not bare or max(q.st_mtime, q.st_ctime) > s.epoch - .1: got.append((q.st_mtime_ns, q.st_size))   # a copy keeps the date of what it was made from
        return max(got, default=None)
    def lies(s, name):
        """Where a file of this name may lie: in the folders that the job names, that were opened or typed, where the program in front has its files open, and where everybody keeps theirs."""
        if time.perf_counter() - s.spots[0] > 1:
            for t in (s.job, *s.hints[-60:]):
                for p in [*FILES.findall(t), *re.findall(r'"([^"\n]*[\\/][^"\n]*)"', t), t.strip(), *PATH.findall(t)]:
                    p = os.path.expandvars(os.path.expanduser(p))
                    if PATH.match(p): s.nearby.update(dict.fromkeys((p, os.path.dirname(p))))   # what begins with two strokes is an address, or lies on a server
            r = s.raw.get(s.home); at = getattr(getattr(s.H, 'S', None), 'works_in', None)
            if r and at: s.nearby.update(dict.fromkeys(d for p in s.family(r['pid']) for d in at(p)))
            its = [d for d in s.nearby if os.path.isdir(d)]
            for d in usual():
                if d in s.sleepy: continue
                t = time.perf_counter()
                try: its += [d, *[e.path for e in os.scandir(d) if e.is_dir() and not e.name.startswith('.')][:80]]
                except OSError: pass
                if time.perf_counter() - t > .3: s.sleepy.add(d)   # it lies on another computer, or on a disk that sleeps
            s.spots = time.perf_counter(), list(dict.fromkeys(its))
        return [os.path.join(d, name) for d in s.spots[1]]

    def found(s, name):
        """The files and folders of this name, which was written without saying where, wherever this job can mean it."""
        return [] if re.search(r'[\\/:*?"<>|]', name) else list({os.path.realpath(p): p for p in s.lies(name) if os.path.exists(p)}.values())

    def saves(s, w, named=()):
        """Those files of NAMED, and the one that window W shows, that have been written since this job began: {path: when, on the clock of now()}."""
        t = w.title.strip('*\u2022\u25cf ') if w else ''; at = time.perf_counter()
        if t and ((k := s.showing.get(w.id)) is None or k[0] != t or not k[1] and at - k[2] > 2): s.showing[w.id] = t, s.shown_file(w), at   # looked up once for each title
        out = {}
        for p in dict.fromkeys((*named, *(s.showing[w.id][1:2] if t else ()))):
            try: q = os.stat(os.path.expandvars(os.path.expanduser(p)))
            except (OSError, ValueError): continue
            if (m := max(q.st_mtime, q.st_ctime)) > s.epoch: out[p] = time.perf_counter() - time.time() + m
        return out

    # the beginning of a job, and what it is kept under
    def start(s, windows):
        """The window that the job begins with, and what is in it."""
        f = windows[0] if windows else None; below = next((w for w in windows[1:] if w.kind != 'note'), None)
        if f and below and f.title == 'Overview' and s.raw[f.id]['hwnd'] == getattr(getattr(s.H, 'S', None), 'SHELL', 0): f = below; s.to_front(f)   # GNOME shows all windows small after signing in, and nobody works in there
        return f, s.things(f, secs=.8) if f else []   # the model is told in any case: what is missing it asks for
    BEFORE = r'(?:\b(?:in|into|open|with|using|use|start|launch|run)\s+(?:the\s+)?(?:Windows\s+)?|(?:打开|启动|运行|使用|用|在)\s*)["\u201c]?'
    NOT = re.compile(r"\b(don.?t|do not|not|never|without|nicht|nie|ohne|ne|pas|sans|sin|non|não|senza|не|без)\b[^.;,:!?]{0,25}$|(不要?|别|勿)[^。，；]{0,4}$", re.I)   # in front of it: "do not open Mail"
    def meant(s, job, n, how='(?i:'):
        """Where the job says to work in N, or with it. HOW '(?:': written just like that. Its maker or its kind may stand before it, written large: "in Acme Notes"."""
        return [m for m in re.finditer(f'(?i:{s.BEFORE})(?:[A-Z][\\w.&-]*\\s+){{0,2}}{how}{re.escape(n)})' + r'(?![A-Za-z0-9_\u00c0-\u024f-])', job) if not s.NOT.search(job[:m.start()])][:1]   # behind it a Chinese sentence goes on without a gap
    def browser(s, job):
        """The one that the job wants, of all that this computer knows as browsers: what starts it. None: any."""
        if os.name != 'nt':
            low = job.casefold(); found = []
            for a in s.P.start_apps():
                n = re.sub(r'(\s+(web|browser|esr|beta|stable|nightly))+$', '', a['name'], flags=re.I); last = n.split()[-1] if n.split() else ''   # nobody says the name of the maker, nor of what kind it is
                m = last and last.casefold() in low and (s.meant(job, a['name']) or s.meant(job, n) or s.meant(job, last, '(?:'))
                if m and s.H.S.browses(a['id']): found.append((m[0].start(), a['name']))
            return min(found, key=lambda x: x[0])[1] if found else None   # two at the same place in the job: the first of the menu
        import winreg as R; found = []
        for root in (R.HKEY_LOCAL_MACHINE, R.HKEY_CURRENT_USER):
            try:
                with R.OpenKey(root, r'SOFTWARE\Clients\StartMenuInternet') as k:
                    for q in [R.EnumKey(k, i) for i in range(R.QueryInfoKey(k)[0])]:
                        name = R.QueryValue(k, q) or q; go = re.match(r'\s*"?(.+?\.exe)', R.QueryValue(k, q + r'\shell\open\command'), re.I)
                        if go: found += [(m.start(), go[1]) for n, how in ((name, '(?i:'), (name.split()[-1], '(?:')) for m in s.meant(job, n, how)]   # its last word is enough: nobody says the name of the maker
            except OSError: continue
        return min(found)[1] if found else None
    def named(s, job):
        """What the job itself names as the place to work in: an address, or a program just as the Start menu calls it. None when that is not certain, or when it is open already."""
        s.go = s.browser(job)
        if (m := ADDRESS.search(job)) and not s.NOT.search(job[:m.start()]): return m[0].rstrip('.')
        low = job.casefold(); apps = [a['name'] for a in s.P.start_apps() if len(a['name']) > 2 and not re.search(r'\.(chm|html?|url|txt|pdf|rtf)$', a.get('id') or '', re.I)]
        found = [(m.start(), -len(n), n) for n in apps if n.casefold() in low for m in s.meant(job, n)]
        if not found:   # PrusaSlicer for "PrusaSlicer 2.9.3", 7-Zip for "7-Zip File Manager": how it begins, written like that, when only one begins so
            short = collections.defaultdict(set); [short[' '.join(n.split()[:k])].add(n) for n in apps for k in range(1, len(n.split()))]; bare = lambda n: re.sub(r'\([^)]*\)|[\d.]+', '', n).split()
            found = [(m.start(), -len(b), b if len(n) > 1 else [*n][0]) for b, n in short.items() if len(b) > 3 and b in job and (len(n) == 1 or all(bare(x) == b.split() for x in n)) for m in s.meant(job, b, '(?:')]   # two that differ only in their number are one program: which of them, is decided where it is opened
        if not found: return None
        name = min(found)[2]; return None if any(plain(name) == plain(form(w['title'])) for w in s.P.windows()) else name
    def place_of(s, w):
        """The website when the window shows a page and tells its address, else the program."""
        if w is None: return ''
        page = s.pages.get(w.id); return f'web_{s.P.site(page)}' if page else s.P.short(s.raw[w.id]) if w.id in s.raw else w.program
    def site(s, w): page = s.pages.get(w.id) if w else ''; return page and f'https://{page}'   # the website that this window shows, '' when it is none, None as long as all of it has never been read
    def twice(s, keys):
        """Do these shortcuts do no harm when they come twice?"""
        return not s.P.SENT[0] and all(s.P.ONCE_MORE(k) for k in keys)
    def waited(s): return s.asked + s.paused
    def let_in(s): s.H.settle(.012, .3, True)   # the keys so far have been taken, and others may follow
    def hidden(s): return {x for x in s.P.HIDDEN.get(L.me().agent, ()) if len(x) > 2}   # what has gone into fields for passwords
    def typed(s, w, texts, was):
        """'' when what was typed can be read again, or what is the matter. The one field with the cursor is asked first, the whole window only when the cursor has gone on, to the next cell for example."""
        r = s.raw[w.id]; bare = lambda t: re.sub(r'\s+', '', plain(t)); want = {t: bare(t) for t in texts if not re.match(r'[=+@-]', t.strip())}; end = time.perf_counter() + 1.2; seen = []; n = looked = 0; left = want; whole = False   # what begins with = is worked out: there its result stands
        blind = w.id not in s.legible or any(len(WORD.findall(CHAIN.sub(' ', t))) < 3 for t in texts if CHAIN.search(t))   # nothing that was typed here could be read in the picture so far, or it cannot be: a path, an address
        same = lambda t, x: t in x or s.P.same_number(x, t) or len(x) > 20 and x.endswith('..') and t.startswith(x[:-2])   # 1.50 is 1.5
        def astray():   # nobody tells what stands here. Does it stand in the window before this one, which had the cursor a moment ago?
            v = s.side and s.side[0] in s.raw and s.window(s.raw[s.side[0]]); return f'typed, but it went into the window "{v.title[:60]}"' if v and s.changed(v, s.side[1]) and s.painted(s.raw[v.id], left, s.parts(v, s.side[1])) else ''
        def shown():   # can it be read in the picture? Where that takes long only what looks different now is read, and nothing twice
            nonlocal looked; its = None
            if s.eyeing(w) > .5:
                s.settle(w, .12)   # a line that is still being drawn would be read half
                if looked == (looked := s.mark(w)) or (its := s.parts(w, was)) is None and has is not None and not slow: return False   # to read all of it takes seconds, and a field that is empty may still tell
            return s.painted(r, left, its)
        while want:
            if w.id != s.home or not s.H.is_front(r['hwnd']): return ''   # the window that was typed into has made way: enter behind a name does that. What stands behind => tells whether it led there
            s.arrived(r); g = s.E.focused(.4); n += 1
            if g and 'secure' in (g.get('states') or []): return ''   # a password never tells what it holds
            has = s.E.text_of(g['ref_id'], 1.0) if g and g['pid'] == r['pid'] and g.get('ref_id') else None; left = {t: b for t, b in want.items() if has is None or not same(b, bare(has))}
            if s.into and s.into[0] in left and (own := s.E.text_of(s.into[1], .4)) and (same(left[s.into[0]], bare(own)) or s.into[2] != 'cell' and in_its_way(s.into[0], own)): del left[s.into[0]]   # the field that has been left is asked itself, before the whole window
            if not left: return ''
            if s.went_on == 'enter' and all(re.match(r'(https?://|www\.)\S+$', t.strip(), re.I) for t in left) and s.changed(w, was): return ''   # an address: the line shows it in another way as soon as return is pressed
            slow = s.slow(w); mute = has is None or not bare(has).strip('\u200b\ufeff') and (g['role'], g.get('name')) == s.put and (n > 2 or not s.went_on)   # nobody tells what stands there. Or it says to be empty, though something has just been typed into it: so does the editor of VS Code, always. Behind a return key it may be the next line, which is empty: then everything is asked first
            if (mute or slow) and s.changed(w, was) and shown(): s.legible.add(w.id); return ''   # no answer will come, however long one waits: but it can be read
            if n % 3 == (2 if s.went_on else 0) and (not slow or not whole and time.perf_counter() > end - .3): whole = True; seen = [bare(x) for t in s.things(w) for x in (t.name, t.value) if x]
            left = {t: b for t, b in left.items() if not any(same(b, x) for x in seen)}
            if not left: return ''
            if slow and has is None and n > 1 and blind and s.changed(w, was): return astray()   # nor is it worth a second or more to ask for everything in the window
            if s.went_on == 'enter' and (has is None or g['role'] != 'cell' and (g['role'], g.get('name')) != s.put) and blind and s.changed(w, was) and time.perf_counter() > end - .9: return astray()   # the return key has taken it away, to where nobody can read it: an address, a message, a line for commands that has closed. Then the cursor is somewhere else, and what stands there says nothing about it. Only a table keeps what was written into the cell before
            if s.went_on == 'enter' and n > 1 and (SHELL.search((g or {}).get('name') or '') or s.P.a_terminal(r)) and s.changed(w, was): return astray()   # a command is gone as soon as it is carried out, when it clears the screen or tells more than fits on it. An editor may have a terminal as well
            if time.perf_counter() > end + (1.5 if not blind and has is None else 2.5 if s.eyeing(w) > .5 and not s.settled(w) else 0) or n > 4 and has is None and not seen and blind: break   # where all that was typed so far could be read in the picture a program may only be slow to show it: a text that is typed twice for that is worse than a second
            s.nap(.02 if n < 3 else .05)
        if s.painted(r, left): return ''   # only what no field has told
        if (no := astray() if want else ''): return no
        return '' if not want or s.changed(w, was) and has is None and blind else 'typed, but it did not arrive as it was' + (f'. There stands now: "{has[-160:]}"' if has else '')

    def painted(s, r, texts, its=None):
        """Do these texts stand in the picture? In one line, or in several: then their words make up nearly all of their letters. So a sign or a single letter that was read as another does not count for much, a garbled word does. ITS: these places of it are read, and nothing else."""
        def stands(t, seen):
            if s.P.told_by(seen, t[:60]): return True
            have = re.sub(r'[\W_]', '', plain(' '.join(q['name'] for q in seen))); ws = WORD.findall(plain(CHAIN.sub(' ', t)))
            return len(ws) > 2 and sum(len(w) for w in ws if w in have) >= .75 * sum(map(len, ws))
        try:   # what a first look does not find is looked for once more, enlarged differently: a small word in a table
            if its is None: return all(any(stands(t, read(r, t)) for read in (s.P.reads, s.P.again_read)) for t in texts)
            im = s.P.look(r); seen = []; left = texts
            for b, other in [(b, other) for other in (False, True) for b in its]:
                seen += s.P.words_in(im, b, ' '.join(left), other); left = [t for t in left if not stands(t, seen)]
                if not left: return True
            return False
        except s.P.Fail: return False
    def unasked(s):
        """Is there nobody who could decide what the job leaves open? The person in a window, where they want windows; else whoever has given the job."""
        j = L.me().job; return s.P.YOLO.exists() or not s.P.asking() and not (j and j.whole)
    def ask(s, question, choices=()):
        """What only the person can decide. None: nobody has answered. Without windows the question goes to whoever has given the job, an agent most often: that one knows more of what the person wants, and can ask them where they talk with each other."""
        t = time.perf_counter(); box = s.P.asking(); a = s.P.ask(question, *(choices or ('Yes',))) if box else s.P.put_to(question + (f' ({" / ".join(choices)})' if choices else '')); s.asked += time.perf_counter() - t
        if a is None or box and getattr(s.P.ask, 'silent', False): return None
        s.answers = *s.answers, (question, a); return a

    # what the hands do
    def failed(f):
        def g(s, *a):
            s.H.yours() and s.P.wanted()   # the hand is just about to do something
            try: return f(s, *a)
            except (s.P.Fail, s.E.Eyes, OSError) as e: s.H.yours() and s.P.wanted(); raise Wrong(str(e)) from None
        return g
    @failed
    def to_front(s, w):
        r = s.raw[w.id]
        if not s.H.is_front(r['hwnd']): s.H.front(r['hwnd'])
        if w.id != s.home: s.wrote[s.home] = s.typed_, s.line_; s.typed_, s.line_ = s.wrote.get(w.id, ('', ''))   # what was written in another window is no part of a command, and what was written here before still stands here
        s.P.CLAIMED[w.id] = s.P.OF[r['pid']] = L.me(); s.home = w.id; s.used.add(w.id)
    @failed
    def click(s, x, how):
        r = s.raw[s.home]; w = s.home_(); more = {'double': {'count': 2}, 'right': {'button': 'right'}}.get(how, {})
        if x.role == 'place' or not x.ref or not x.ref.get('ref_id'):   # mere words, a picture: nothing the program could be asked to press, but the mouse can
            X, Y = s.place(w, x.box) if x.role == 'place' else s.mid(x)
            if x.role == 'place' and s.taken(w):   # the pointer is gone, and moving the mouse would turn the view: the button alone, for what lies in the middle
                for _ in range(0 if how == 'hover' else more.get('count', 1)): b = more.get('button', 'left'); s.H.send(s.H.button(b, 0)); time.sleep(.05); s.H.send(s.H.button(b, 1)); time.sleep(.04)
                s.yes = s.filled = s.bar = None; return
            if how == 'hover': return s.rests(r, X, Y)
            s.E.PRESSED[:] = ['']; s.H.click(r['hwnd'], X, Y, more.get('button', 'left'), more.get('count', 1), (), True)
        elif how == 'hover': return s.rests(r, *s.mid(x), x.ref)
        else: s.P.own_press(how, r, x.ref, more)
        if how != 'right': s.yes = None   # it was pressed: the yes is used up
        s.filled = None; x = s.H.pointer() if how in ('click', 'double') else None; s.bar = x and [s.H.child(*x), None, False, True]
    def rests(s, r, x, y, ref=None):
        """The pointer lies still on something. What that says of itself its program tells at once (Linux, Mac): nobody has to wait for the little window that comes up, nor to read it from the screen."""
        s.H.front(r['hwnd']); s.H.glide(x, y); n = None if os.name == 'nt' else ref or s.E.at(x, y); s.tip = (x, y, s.E.explains(n['ref_id'])) if n and n.get('ref_id') else None
    def mid(s, x):
        """Where a hand takes it. A row of a list where its name stands: whoever pulls at the empty part behind it draws a frame and takes nothing."""
        b = x.box; p = b[0] + int(min(b[2] / 2, 1.7 * b[3]) if x.role in ('item', 'row') and b[2] > 8 * b[3] else b[2] / 2), b[1] + b[3] // 2
        return s.P.in_reach(s.raw[s.home], x.ref, p) if x.ref and x.ref.get('ref_id') else p
    def ready(s, h):
        """Where the cursor is, once it has come to rest: a window that has only just come up gets it a moment later, and its field may be emptied once more until it can be seen."""
        end = time.perf_counter() + 1; age = lambda: time.perf_counter() - s.born.get(s.home, 0)
        while (f := s.H.focus().focus) and s.H.root(f) != s.H.root(h) and time.perf_counter() < end: time.sleep(.01)
        if age() > 3: return f
        s.H.taken(h, 3); calm = time.perf_counter()
        while age() < 5:
            if not (hidden := s.H.unborn(h)) and (age() > .4 or (g := s.E.focused(.2)) and g['role'] in ROLES): break   # one that does not tell where its cursor is may still have it in the window before
            t = time.perf_counter(); time.sleep(.01); s.H.taken(h, 1)
            if time.perf_counter() - t > .06: calm = time.perf_counter()   # it is still at work, or gets no time from a busy computer
            elif hidden and time.perf_counter() - calm > .4: break   # nothing more to do, and the field stays hidden: that is how this program is
        return s.H.focus().focus
    def in_one(s, f, text):
        """The whole text, if this field takes one. What was pressed before is dealt with first: it still lies in the queue, and a text goes past that."""
        if not f or os.name != 'nt': return False   # only Windows has fields that take one from outside
        s.H.taken(f, 2); was = s.H.mark(f); return bool(s.H.insert(f, text)) and (was is None or s.H.mark(f) != was)
    def signs(s, h, text):
        """At the pace that the place with the cursor can take: newer fields look a sign up later, when the next one may already lie in its place. Those of them that take a whole text get it at once."""
        h = s.H.front(h); f = s.ready(h); kind = s.H.cls(f or h).lower()
        if not kind.startswith(s.H.SLOW): return s.H.signs(h, text)
        if s.in_one(f, text): return
        if 'edit' not in kind:
            for ch in text: s.H.signs(h, ch, .012); s.H.taken(f or h, 2)   # the next one goes out when this one has been taken
            return
        def at():   # where the cursor stands, as every classic field tells it: it moves on when a sign has truly arrived, however busy the computer is. One that is stuck for a moment is waited for: whatever is sent to it meanwhile all becomes the last sign
            end = time.perf_counter() + 5
            while (v := s.H.ask(f, 0xB0, ms=200)) is None and time.perf_counter() < end: time.sleep(.01)
            return v
        p = at(); lost = 0
        for i, ch in enumerate(text):
            if lost > 2 or p in (None, 0xffffffff): return s.H.signs(h, text[i:], .012)   # it does not tell
            for again in (0, 1):   # one that does not arrive was swallowed, by a window that has pushed itself in front or by a program that was just looking up the word before it: it is sent once more
                if again and s.H.focus().focus not in (f, None): s.H.front(h)
                s.H.signs(h, ch); end = time.perf_counter() + (.4 if again else .15)
                while (q := at()) == p and time.perf_counter() < end: time.sleep(.001)
                if q == p: s.H.taken(f, 2); q = at()   # it may still lie in the queue: only one that has gone from there without a trace was swallowed
                if q != p: break
            if again and q and p is not None and (q & 0xffff) - (p & 0xffff) == 2 * len(ch.encode('utf-16-le')) // 2: s.H.press(h, 'backspace'); s.H.settle(.02, .2); q = at()   # it had only been slow: now it stands there twice
            lost += q == p; p = q
    @failed
    def fill(s, x, text):
        r = s.raw[s.home]; s.bar = None; s.filled = [x, text, False]; s.hints.append(text)   # the keyboard goes to another field, and that is meant
        if x.secret or x.role == 'text' and SECRET.search(x.name): s.things(s.home_()); s.may_sign_in(s.home_())   # what lies beside a word is not known before it is clicked. And the address is asked for anew: since the window was read last a click may have led to another website
        if x.role != 'place' and (s.P.a_terminal(r) or SHELL.search(x.name)): s.typed_ += text; s.line_ += text   # what is filled in there is a command as well (sure). At a place it is typed, and counted there
        if x.role == 'text': return s.beside(x, text)
        if x.ref is None: s.click(x, 'click'); s.H.settle(.03, .4); s.H.press(r['hwnd'], 'ctrl+a'); return s.type([('text', text)])   # which looks at what has the cursor there: it may be a password
        n = x.ref
        if n['role'] == 'combobox' and n.get('ref_id') and not (line := next((c for c in s.E.inside(n['ref_id']) if c['role'] == 'textfield' and 'readonly' not in c['states']), None)):   # a list, or a line with proposals? Above a line to write in the pointer is the upright bar
            s.H.front(r['hwnd']); s.H.go(r['hwnd'], *s.mid(x)); end = time.perf_counter() + .25
            while not s.H.beam() and time.perf_counter() < end: time.sleep(.01)
            if not s.H.beam(): return s.pick(x, text)
        elif n['role'] == 'combobox' and n.get('ref_id'): n = line   # the line inside it: what is set in the box around it is shown there, and its program never hears of it
        s.P.fill_(r, n, text, s.home, x.name)
    def still_in(s):
        """Is the cursor in the field that was filled last, with return behind it, and does that hold the same as then? What is typed next was never meant to stand behind it: most programs hand the cursor on, only a moment later. A line for messages is empty by then."""
        if not s.filled or not s.filled[2]: return False
        x, text, _ = s.filled; g = s.E.focused(.4)
        if not g or g['role'] not in ('textfield', 'searchfield', 'combobox', 'incrementor') or not x.name or plain(g.get('name')) != plain(x.name): return False
        has = s.E.text_of(g['ref_id'], .5) if g.get('ref_id') else None; return bool(has) and '\n' not in has and plain(has) == plain(text)
    def beside(s, x, text):
        """Only a label is there. What it belongs to lies beside it or below, takes a text or unfolds a list, and has no name of its own. A whole text is never replaced."""
        b, w = x.box, s.home_().box; s.P.by_sight(s.home, text, x.name, at=(b[0] + b[2] // 2 - w[0], b[1] + b[3] // 2 - w[1])); s.yes = None
    @failed
    def pick(s, x, text):
        r = s.raw[s.home]; s.bar = None
        if x.ref is None and x.role != 'text': raise Wrong('that list can only be seen in the picture: click it, then its entry')
        if x.role != 'text' and x.ref['role'] not in ('combobox', 'listbox', 'list', 'menubutton', 'textfield', 'searchfield'): raise Wrong(f'{x.role} "{x.name[:60]}" is no list with entries: click what is meant')
        if no := s.allowed(s.home_(), text, list, 'entry'): raise Wrong(no)   # Camera = Allow
        if x.role == 'text': return s.beside(x, text)
        s.P.chosen(r, x.ref, text, x.name); s.yes = None; end = time.perf_counter() + .5
        while time.perf_counter() < end and 'expanded' in ((s.E.now(x.ref['ref_id']) or {}).get('states') or []):   # it still hangs open: the next click would only close it. Folding it up keeps what was chosen
            try: s.E.act(x.ref['ref_id'], 'collapse')
            except (s.E.Eyes, s.P.Fail): break
            time.sleep(.03)
    def loaded(s):
        """Linux and Mac: a file that has just been opened stands in the title of its window some hundredths of a second before its text is there. What was typed into that gap stood in front of the old text, and ctrl+a had marked nothing."""
        t, at = s.titled.get(s.home, ('', 0))
        if os.name != 'nt' and time.perf_counter() - at < .4: s.titled[s.home] = t, 0; s.settle(s.home_(), .3)
    def expects(s, w, text):
        """Is this a whole path, right behind a shortcut such as ctrl+shift+s? Then it is meant for the window that this has called for, and that is waited for."""
        return s.P.called_for(s.raw[w.id], text)
    @failed
    def type(s, keys):
        """Texts and keys in turn, as one goes. Signs are sent as signs, so that no input method makes something else of them; a long text goes in at once."""
        s.hints += [t for k, t in keys if k == 'text']; r = s.raw[s.home]; h = r['hwnd']; s.back(r); s.loaded(); other = next((i for i in s.order if i != s.home and s.raw[i]['pid'] == r['pid']), None) if time.perf_counter() - s.born.get(s.home, 0) < 3 else None; s.side = other and (other, s.glimpse(s.window(s.raw[other])))
        if keys[0][0] == 'text' and s.still_in():
            end = time.perf_counter() + 1.5
            while (stays := s.still_in()) and time.perf_counter() < end: s.nap(.05)
            if stays: raise Wrong(f'nothing was typed: the cursor is still in "{s.filled[0].name[:60]}", which holds "{s.filled[1][:60]}"')
            return s.type(keys) if s.H.is_front(h) else s.elsewhere(keys)
        s.filled = s.into = None; s.went_on = keys[-1][1] if keys[-1][0] == 'key' else sum(k == 'text' for k, _ in keys) > 1   # is the cursor somewhere else afterwards?
        for i, (kind, v) in enumerate(keys):
            if kind == 'key': s.keys([v]); continue
            if i and keys[i - 1][0] == 'key': s.H.settle(.012, .25, True)
            if not i: s.ready(h)
            g = s.E.focused(.4)
            if g and g['pid'] == r['pid'] and g['role'] in ('button', 'checkbox', 'radiobutton', 'switch', 'menubutton', 'link', 'menuitem'): raise Wrong(f'nothing was typed: the cursor is on the {ROLES[g["role"]]} "{(g.get("name") or "")[:50]}", where letters press things')
            if g: s.P.hides(g, v)   # before the question: after a no it is printed and kept nowhere either
            if g and 'secure' in (g.get('states') or []): s.things(s.home_()); s.may_sign_in(s.home_())
            if not i and g and s.P.takes_place(r, g, str(g.get('value') or ''), v): s.H.press(s.H.front(h), 'ctrl+a')   # Linux and Mac propose a name of which only the part before the ending is marked: list.txt became /home/new.txt.txt
            s.put = g and (g['role'], g.get('name')); s.into = (v, g['ref_id'], g['role']) if i + 1 < len(keys) and g and g.get('ref_id') and g['pid'] == r['pid'] and ROLES.get(g['role']) in ('field', 'list', 'cell') else None
            s.typed_ += v; s.line_ += v
            slow = s.H.cls(s.H.focus().focus or h).lower().startswith(s.H.SLOW)   # some look a sign up only when the next one may already lie in its place: they get them one by one
            if len(v) > (120 if slow else 300) or getattr(s.H, 'corrects', bool)():   # a Mac makes A new one of a new one, but only where it is typed
                if os.name != 'nt' and s.H.insert(s.H.front(h), v): continue   # a whole path in a window for files goes to its folder first. Pasted, the folder stays the old one, and the file lies where nobody looks for it
                if s.in_one(s.H.focus().focus, v): continue
                ref = g and g.get('ref_id'); bare = lambda t: re.sub(r'\s+', '', t or '')
                if s.H.paste(h, v, (lambda: bare(v)[-80:] in bare(s.E.text_of(ref))) if ref and s.E.text_of(ref) is not None else None): continue
            s.signs(h, v)
            if g and g['role'] == 'cell': s.P.only_typed(h, g, v)
        if s.bar: s.H.taken(h, 3); f = s.H.focus().focus; s.bar = None if f and not s.H.belongs(f, s.bar[0]) and s.H.cls(f) == s.H.cls(s.bar[0]) else s.bar   # a field that is full hands the keyboard on to the next one of its kind. That is no pane, and nothing goes back
    def elsewhere(s, keys):
        """Return has taken the cursor to the window behind the small one that was filled: the text belongs there."""
        s.filled = None; w = next((w for w in s.windows() if s.H.is_front(s.raw[w.id]['hwnd'])), None)
        if not w or s.raw[w.id]['pid'] != s.raw[s.home]['pid']: raise Wrong('nothing was typed: the window that was filled last has lost the cursor to another one')
        s.home = w.id; s.type(keys)
    @failed
    def keys(s, ks):
        """Keys and shortcuts, one after the other. Whether they have done anything is looked at afterwards: a key that got lost is pressed once more by the loop."""
        r = s.raw[s.home]; h = r['hwnd']; w = s.home_(); s.H.listen(); s.back(r); s.loaded(); had = s.filled and not s.filled[2] and ks[0] == 'enter' and s.P.CONFIRMED == [r['id']]; s.filled = [*s.filled[:2], True] if s.filled and not s.filled[2] and ks[-1] == 'enter' else None; s.bar = [f, None, False, False] if all(STAYS.fullmatch(k) for k in ks) and (f := s.H.focus().focus) else None   # any other key may be meant to take the cursor elsewhere: ctrl+f unfolds a pane
        if had: s.P.CONFIRMED.clear(); s.counts(ks[0]); ks = ks[1:]   # a field in a bar with tools has had its return already (with_return). A second one would go into the text behind it, where everything may be marked
        for i, k in enumerate(ks):
            if i: s.H.settle(.012, .3, True)
            then = s.touched
            if s.person() and s.touched > then: raise Wrong('the person has used mouse or keyboard meanwhile, the cursor may be somewhere else')   # in the middle of a table that is being typed
            s.sure(k, w, lambda: s.things(w)); s.yes = None   # what it presses is asked about now, for the keys before it may have moved the cursor
            now = time.perf_counter(); s.reel and s.reel.did(k); s.tries += ((k, now, now + .3),); last = k.split('+')[-1]; name = k[:len(k) - len(last)] + {'enter': 'return', 'esc': 'escape'}.get(last, last); s.E.PRESSED[:] = [f'key {name}' if '+' in name or last == 'esc' or re.fullmatch(r'f\d+', last) else '']
            if os.name != 'nt' and '+' in name: s.P.CALLED[:] = time.time(), {v['id'] for v in s.P.windows()}   # it may call for a window: these were there before (expects)
            if not s.H.press(h, name, name == 'alt+f4' and s.P.came_up(r)): raise Wrong(f'there is no key called {k}')
            s.P.LAST_KEY[:] = time.time(), name, None
            s.counts(k)
            if last == 'esc' and i + 1 < len(ks): s.H.settle(.05, .4)   # what it closes gives the cursor back only when it has gone
        s.P.latin_off()
    @failed
    def hold(s, ks, secs):
        r = s.raw[s.home]; w = s.home_(); ks = [s.key(k) for k in ks]
        if no := s.leaves(ks): raise Wrong(no)
        for k in s.at_once(ks): s.sure(k, w, lambda: s.things(w)); s.yes = None; s.counts(k)   # what goes down beside ctrl belongs to it
        t0 = time.perf_counter(); end = t0 + min(secs, 20)
        try:
            s.H.hold_down(s.H.front(r['hwnd']), *ks); s.reel and [s.reel.did(k) for k in ks]
            while time.perf_counter() < end:
                time.sleep(min(.02, max(0, end - time.perf_counter()))); s.H.steady(r['hwnd']); s.saw(w)
                if s.person(): raise Wrong('the person has taken mouse or keyboard, so the key was let go')
        finally: s.H.let_go(of=L.me()); s.tries += ((ks[0], t0, time.perf_counter()),) if len(ks) == 1 else (); s.H.opened(of=L.me())
    @failed
    def scroll(s, x, way, n):
        r = s.raw[s.home]; w = s.home_(); b = w.box; X, Y = s.place(w, x.box) if x and x.role == 'place' else (x.box[0] + x.box[2] // 2, x.box[1] + x.box[3] // 2) if x else (b[0] + b[2] // 2, b[1] + b[3] * 3 // 5); n = int(n or 5)
        s.H.wheel(r['hwnd'], X, Y, {'down': -n, 'up': n, 'left': -n, 'right': n}[way or 'down'], way in ('left', 'right'))
    @staticmethod
    def leaves(ks):
        """'' or why these keys are not held at the same time."""
        down = {p for k in ks for p in k.split('+')}; return 'alt and win are not held together with other keys, for that closes or leaves a window: key does shortcuts' if len(down) > 1 and down & {'alt', 'win', 'windows', 'super'} else ''
    @failed
    def drag(s, spots):
        r = s.raw[s.home]; w = s.home_(); s.bar = None; h = s.H.front(r['hwnd']); rows = [x for x in spots if x.ref and x.ref.get('ref_id') and x.ref['role'] in (*s.P.ROWS, 'cell')] if os.name != 'nt' else []
        for left in (2, 1, 0):   # a list that has moved since it was read, or moves just now, takes its elements again for other files: what is carried is what was meant, from where it lies by now to where the other one lies by now
            for x in rows: b = x.ref.get('bounds'); x.ref = s.P.itself(r, x.ref); n = x.ref.get('bounds'); x.box = (x.box[0] + int(n['x'] - b['x']), x.box[1] + int(n['y'] - b['y']), *x.box[2:]) if b and n else x.box
            at = [s.place(w, x.box) if x.role == 'place' else s.mid(x) for x in spots]
            if all(x.role == 'place' for x in spots): break
            try: return s.H.carry(h, at[0], h, at[-1], **({'sure': lambda: s.P.lies_still(spots[0].ref)} if spots[0] in rows else {}))
            except s.P.Fail as e:
                if getattr(e, 'code', '') != 'MOVED' or not left: raise
                time.sleep(.3)
        if len(at) == 2: return s.H.pull(h, *at)
        s.H.go(h, *at[0]); s.H.drag(h, at, steps=max(2, 40 // len(at)))
    @failed
    def open(s, what):
        s.hints.append(what); lead = r'~/|[A-Za-z]:[\\/]' + '|/' * (os.name != 'nt')   # how the place of a file begins. On Windows a slash alone begins a word of command: cmd /c del C:\a.txt was taken for a program and its file, and nobody was asked
        there = lambda f: os.path.exists(os.path.expandvars(os.path.expanduser(f))); m = None if there(what) else re.fullmatch(rf"""([^/\\:"']+?)\s+(["']?)((?:{lead}|https?://[^/]).+?)\2""", what); a = [m[1], m[3]] if m else [what]   # "painter /home/me/cat.png": a program and its file in one, or a browser and an address
        if re.match(lead, what) and not there(what): raise Wrong(f'there is no file or folder {what}')   # else it was looked for among the programs
        reads = lambda f: bool(RUNS.fullmatch(re.split(r'[\\/]', f)[-1].lower().removesuffix('.exe'))); its = bool(m) and reads(a[0])   # it carries out what it is given
        if (not m or os.name == 'nt' or its) and (os.path.isfile(f := os.path.expandvars(os.path.expanduser(a[-1]))) or f.endswith('.app') and os.path.isdir(f)): s.may_run(a[-1], its)   # a script that is opened in an editor runs nothing
        if m and re.fullmatch(r'[\w-]+(\.exe)?', a[0]) and is_heavy(a[0]) or re.fullmatch(r'(shutdown|reboot|poweroff|halt)(\.exe)?(\s+[-/].*)?', what, re.I): s.may_command(None, ' '.join(a))   # rm /home/me/cat.png is a program and its file as well
        was = s.P.PLAYING[0]; s.P.PLAYING[0] = True   # the window is enough: what the next order needs is waited for there
        try:
            if re.match(r'https?://[^/]', a[-1], re.I): s.P.within(a[0]); s.P.started([s.go, what] if s.go and not m else a, {w['id'] for w in s.P.windows()})   # an address always opens anew: that a page of the same site lies open somewhere, as pc looks for it otherwise, does not make it the one that is meant
            else:
                try: s.P.opened(a)
                except s.P.Fail as e:   # a whole command line, as the window for running something takes it
                    line = s.H.parts(what) if 'no program called' in str(e) else []
                    if len(line) < 2 or line == a or not (os.path.isfile(line[0]) or s.P.on_disk(s.P.clean(line[0]).removesuffix('.exe'))): raise
                    s.may_start(what, line, reads(line[0])); s.P.opened(line)
            s.used.add((s.P.OPENED.get(a[0]) or s.P.OPENED.get(what) or {}).get('id'))   # also one that was there before: now it is meant
        finally: s.P.PLAYING[0] = was
    def let_go(s, end=True):
        s.due.clear(); s.play = {}; s.eyes_shut()
        try: s.H.let_go(of=L.me()); s.P.latin_off()
        except s.P.Fail: pass
        if end:
            s.on[0] = False
            try: s.P.smaller()
            except s.P.Fail: pass

    # for the small programs of the model (pc_react): every new picture, and hands that lose no time
    hits = 0           # how often one of them has moved a hand
    def down(s): return bool(s.H.DOWN)
    @failed
    def fit(s, w, size):
        """Gives the window this size, or makes it as large as the screen when it was that. True: it had another one. What has only one size keeps it."""
        h = s.raw[w.id]['hwnd']; x, y, *now = s.H.frame(h); X, Y, B, T = s.H.room(h); b, t = size; near = lambda p: abs(p[0] - b) < 9 and abs(p[1] - t) < 9
        if near(now) or not s.H.U.GetWindowLongW(h, -16) & 0x50000: return False
        if b > B - 9 and t > T - 9: s.H.U.ShowWindowAsync(h, 3); b, t = B, T
        else: s.H.lay(h, max(X, min(x, X + B - b)), max(Y, min(y, Y + T - t)), b, t)
        end = time.perf_counter() + 1
        while not near(s.H.frame(h)[2:]) and time.perf_counter() < end: time.sleep(.02)
        return True
    def level(s, w): return 0 if w.box[2] <= 700 else 1 if w.box[2] <= 1500 else 2
    def grain(s, w): return (1 << s.level(w)) / s.scale(w)
    @failed
    def frame(s, w, after):
        """The newest picture, red, green, blue, and when it came. None when nothing new has come within a moment."""
        import numpy as np
        s.person(); s.H.listen(); now = time.perf_counter()
        for k, (t, up) in list(s.due.items()):
            if up and now >= t + .03: del s.due[k]   # until then it stays up, and for one whole picture however slowly they come: a game that looks at the keys only once in a picture has to see that
            elif now >= t and not up: s.H.let_go(k, of=L.me()); s.due[k] = t, True
        r = s.raw[w.id]; n = s.level(w); k = 1 << n; cam = s.H.camera()
        if not s.H.U.IsWindowEnabled(r['hwnd']): raise Wrong('a window of its own that wants an answer has come up over it')
        try: s.H.steady() if s.H.DOWN else s.H.is_front(r['hwnd']) or s.H.front(r['hwnd'])
        except s.P.Fail: s.due.clear(); s.H.front(r['hwnd'])   # something has pushed itself in front: the keys are up by now, and the window comes back
        try:
            if not cam: raise OSError('no camera')
            x, y, b, h = s.H.frame(r['hwnd']); X, Y, B, H = cam.screen(x + b // 2, y + h // 2).at; l, t, b, h = max(x, X), max(y, Y), (min(x + b, X + B) - max(x, X)) // k * k, (min(y + h, Y + H) - max(y, Y)) // k * k
            if b < 1 or h < 1: time.sleep(.01); return None, now   # it is going this very moment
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
    def stand(s): s.H.let_go(of=L.me()); s.due.clear(); time.sleep(.35)
    def words(s, w, eyes, say):
        """What a program may use, by name. The hands are the same as ever; what is pressed for a moment goes up by itself."""
        import pc_react as R
        r = s.raw[w.id]; h = r['hwnd']; me = L.me()
        if s.play.get('eyes') is not eyes:
            calm = {}; SAYS = '. What pays, sends, deletes or grants a right is no work for a program: it is pressed with an order'
            def order_(said): raise R.Halt(f'that would give the command "{said[:60]}"{SAYS}')
            def hold(k):
                if s.H.yours(): return   # the person has taken over a moment ago: the next picture tells it
                k = s.key(k); s.due.pop(k, None); s.hits += 1
                if k not in s.H.DOWN:
                    if k.startswith('mouse') and not s.taken(w):
                        if s.view_ and s.view_.key[0] == w.id: return   # a menu, a pause: there is something under the pointer now
                        raise R.Halt('click(x, y) is there for the mouse')
                    if no := s.leaves([*s.H.DOWN, k]): no in calm or say(f'{k} was left out: {no}'); calm[no] = 1; return   # no game is lost over one key
                    now = time.perf_counter()
                    for named in s.at_once([*s.H.DOWN, k])[-1:]:   # with what is held already: ctrl, and then enter, sends
                        if ('+' in named or named in ('enter', 'space', 'delete', 'backspace')) and now - calm.get(named, -9) > 2:   # where the cursor is changes slowly
                            if no := s.alone(w, s.by_key(named, w, lambda: s.things(w), 0)): raise R.Halt(f'{named} would press "{no[:60]}"{SAYS}')
                            calm[named] = now
                        if named in PASTING and not s.P.YOLO.exists(): s.pasted(named, w, order_)
                        if named == 'ctrl+c' or GIVES.fullmatch(named) and not s.P.YOLO.exists() and s.weighty(): s.given(named, w, order_)   # and what stands in a terminal does not
                        s.counts(named)
                s.H.hold_down(h, k); s.reel and s.reel.did(k)
            def free(*ks): ks = [s.key(k) for k in ks]; s.H.let_go(*ks, of=me); s.due.update({k: (time.perf_counter(), True) for k in s.due if not ks or k in ks})   # what was pressed for a while stays up for one picture then, and no longer
            def press(k, secs=.045):   # pressed once more while it is still down from the last time it would never go up: a game that counts each press would see one
                s.hits += 1
                if s.key(k) not in s.due: hold(k); s.due[s.key(k)] = time.perf_counter() + min(5, max(0, secs)), False   # in this order something that is no number (0 / 0) counts as 0
            def steer(off, minus, plus, near=8):
                go, other = (plus, minus) if off > 0 else (minus, plus)
                if s.key(other) in s.H.DOWN: free(other)
                if abs(off) > near: s.key(go) in s.H.DOWN or hold(go)
                elif s.key(go) in s.H.DOWN: free(go)
            def to(x, y): s.H.yours() or s.H.follow(*s.place(w, (x, y))); s.hits += 1
            def click(x, y, button='left'):   # what stands there is read again only when that place looks different
                if s.H.yours(): return
                s.hits += 1; X, Y = s.place(w, (x, y)); l, t, q, b = eyes.cut((x - 70, y - 16, x + 70, y + 16)); look = eyes.now[t:b, l:q].tobytes(); at = int(x) // 8, int(y) // 8
                if calm.get(at) != look:
                    if no := s.alone(w, s.met(w, Thing('place', box=(int(x), int(y), 1, 1)))): raise R.Halt(f'at {x:.0f},{y:.0f} stands "{no[:60]}"{SAYS}')
                    len(calm) > 500 and calm.clear(); calm[at] = look
                s.H.tap_at(h, X, Y, button)
            def number(area): return s.number(w, tuple(int(v) for v in area))
            def stop(text='it is over'): raise R.Halt(str(text))
            s.play = dict(eyes=eyes, born=time.perf_counter(), words=dict(blobs=eyes.blobs, moving=eyes.moving, at=eyes.at, hold=hold, free=free, press=press, steer=steer, to=to, click=click, number=number, say=lambda *a: say(' '.join(map(str, a))[:200]), stop=stop))
            s.play['words'].update(s.extra().words(s, w, eyes, say, {*s.play['words'], 'still', 'turn', 'aim', 'level', 'people', 'now'}))
        return {**s.play['words'], **(dict(still=eyes.still, **s.sights(w, eyes)) if s.taken(w) or s.view_ and s.view_.key[0] == w.id else {}), 'now': time.perf_counter() - s.play['born']}
    @staticmethod
    def key(k): return '+'.join({'enter': 'return', 'esc': 'escape'}.get(q, q) for q in map(called, str(k).lower().split('+'))) if len(str(k)) > 1 else str(k).lower()   # ArrowLeft, LeftShift, Cmd: by whatever name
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
            q = threading.Thread(target=read, daemon=True); q.start()
            if not at: q.join(.6); v = s.read_.get(area, (0, None))[1]   # the first time it is waited for
        return v
    def film(s, w):
        """How it looks now, and the last seconds as a row of small pictures."""
        import io
        p = s.picture(w); im = s.reel.sheet(secs=5, many=12) if s.reel else None
        if im is None: return p
        f = io.BytesIO(); im.convert('RGB').save(f, 'JPEG', quality=75); return [x for x in (p, f.getvalue()) if x]

    tries, tried_ = (), None   # (key, from, to) of those that an order has pressed, and the last one that was told of
    def obeys(s, w):
        """What goes where the keys point that were tried, in words: whoever tries one key after the other and looks then finds everything where it was. '' when nothing does, or nothing new was tried."""
        import pc_live as V
        t = s.tries = tuple(q for q in s.tries if q[1] > time.perf_counter() - 60)[-8:]
        if not s.reel or not t or t[-1] == s.tried_ or sum(k in V.WAYS for k, *_ in t) < 2: return ''
        s.tried_ = t[-1]; ps = [x for x in [*s.reel.old, *s.reel.pics] if any(a - (e - a) - .1 < x[0] < e + .15 for _, a, e in t)]; ps = [x for x in ps if x[1].shape == ps[-1][1].shape]
        if len(ps) < 6 or not (o := V.obeys(*zip(*ps), t)): return ''
        c, at, size, went = o; k = w.box[2] / ps[-1][1].shape[1] / s.scale(w); say = lambda d: ' and '.join(f'{abs(v) * k:.0f} {way[v > 0]}' for v, way in zip(d, (('to the left', 'to the right'), ('up', 'down'))) if abs(v) > .25 * max(map(abs, d)))
        no = [q for q in dict.fromkeys(q for q, *_ in t) if q not in went]; return f'What goes where the keys point: {c}, {size[0] * k:.0f} x {size[1] * k:.0f}, now at {at[0] * k:.0f},{at[1] * k:.0f}. ' + ', '.join(f'{q}: {say(d)}' for q, d in went.items()) + '.' + (f' It did not move with: {", ".join(no)}.' if no else '')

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
    asked = time.perf_counter(); import json, pc_orders, pc_task, pc_think, pc_ways
    P.SENT[0] = False; P.LEFT.clear(); heard = [] if os.environ.get('PC_TASK_LOG') else None; mind = pc_think.Mind(pc_orders.GUIDE, note=str(P.ROOT / 'plan'))
    if heard is not None:
        say, nxt = mind.say, mind.next; mind.say = lambda text, picture=None: (heard.append(dict(at=time.perf_counter(), told=text, pictures=0 if picture is None else 1 if isinstance(picture, bytes) else len(picture), wrote=[])), say(text, picture))[1]
        def next_(secs=None): x = nxt(secs); x and x[0] == 'line' and heard and heard[-1]['wrote'].append(x[1]); return x
        mind.next = next_
    task = None; me = L.me(); P.label(me)
    try: task = pc_task.Task(job, World(P, job), mind, lambda t: print(t, flush=True), pc_ways.Ways(str(P.ROOT / 'ways'))); task.asked_at = asked; out = task.run()
    finally:   # also when it is broken off in the middle: then the record says how far it came
        P.label(me, False, 1.5); mind.close(); task and kept(P, task.hush(job), task.out, mind, [dict(h, told=task.hush(h['told']), wrote=task.hush('\n'.join(h['wrote']))) for h in heard or ()], task.trace if heard else ())
    r = pc_task.report(out); n = lambda v: '-' if v is None else f'{v:.1f} s'
    print(('' if out.done else 'NOT DONE: ') + out.said); print(f'({n(r["seconds"])} in all; the first movement after {n(r["first"])}, {r["acts"]} movements, {n(r["middle"])} between two of them in the middle, the longest standstill {n(r["still"])}' + (f' ({r["still_for"]})' if r['still_for'] else '') + f'; {r["wrong"]} put right, the model was asked {r["turns"]} times' + (f'; {n(r["person"])} waited for you' if r['person'] else '') + ')')
    return 0 if out.done else 1
def kept(P, job, out, mind, heard, trace=()):
    """The record of a job, on this computer only: every step with its times. The newest forty stay. With PC_TASK_LOG=1 also what the model was told, and what every wait was for."""
    import json, pc_task
    try:
        out.ended = out.ended or time.perf_counter(); d = P.ROOT / 'tasks'; d.mkdir(exist_ok=True); P.swept(sorted(d.glob('*.json'))[:-40])
        steps = [dict(order=a.order, at=a.moved and round(a.moved - out.began, 2), ended=round((a.ended or out.ended) - out.began, 2), ok=a.ok, why=a.why, again=a.again) for a in out.acts]
        (d / f'{time.strftime("%Y%m%d-%H%M%S")}.json').write_text(json.dumps(dict(job=job, said=out.said, **pc_task.report(out), steps=steps, model=mind.turns, **(dict(talk=[dict(h, at=round(h['at'] - out.began, 2)) for h in heard], trace=[(round(t - out.began, 2), x) for t, x in trace]) if heard else {})), ensure_ascii=False, indent=1), encoding='utf-8')
    except OSError: pass
