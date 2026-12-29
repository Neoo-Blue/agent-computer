"""A made-up computer with a clock of its own, and a made-up model that writes at the pace of a real one. Whole jobs run in it in no time, without a screen and without a model.

  c = Computer(); w = c.window('Notes', program='notes'); w.add('button', 'Save', click=lambda: ...)
Its windows can be slow to come, lose a click, be busy, be covered by one that nobody has called."""
import copy, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import pc_task as T, pc_react as R

class Pane:
    def __init__(s, c, title, program, kind, id): s.c, s.title, s.program, s.kind, s.id = c, title, program, kind, id; s.things = []; s.busy = False; s.keys = {}; s.lose = 0; s.later = False; s.paint = 0; s.dumb = s.alive = s.dark = s.blank = False; s.size = 800, 600
    def add(s, role, name='', value=None, on=None, click=None, enabled=True, cursor=False, drawn=False, typed=None, secret=False):
        t = T.Thing(role, name, value, on, enabled, cursor, (40, 40 + 30 * len(s.things), 120, 20), None, drawn, 0, secret); t.click = click; t.typed = typed; t.pane = s; s.things.append(t); return t
    def thing(s, name): return next(t for t in s.things if t.name == name)
    @property
    def cursor(s): return next((t for t in s.things if t.cursor), None)
    def point(s, t):
        for x in s.things: x.cursor = x is t
    def state(s): return s.title, s.paint, tuple((t.role, t.name, t.value, t.on, t.enabled) for t in s.things)

class Did(list):   # what was done, and when
    def __init__(s, c): s.c = c; c.did_at = []
    def append(s, x): super().append(x); s.c.did_at.append(s.c.t)
class Computer:
    def __init__(s, no=()): s.t = 0.0; s.panes = []; s.due = []; s.did = Did(s); s.taken = None; s.took_at = s.gave_at = s.persons = 0; s.files = {}; s.count = 0; s.programs = {}; s.no = no; s.answers = {}; s.asked = []; s.rules = True; s.closed = []
    def window(s, title, program='', kind='window', at=0):
        s.count += 1; p = Pane(s, title, program or title.lower(), kind, s.count); s.panes.insert(at, p); return p
    def close(s, p): s.panes.remove(p) if p in s.panes else None
    def after(s, secs, do): s.due.append((s.t + secs, do)); s.due.sort(key=lambda x: x[0])
    def pass_(s, secs):
        end = s.t + secs
        while s.due and s.due[0][0] <= end: t, do = s.due.pop(0); s.t = max(s.t, t); do()
        s.t = end
    def takes(s, secs, do=None): s.taken, s.took_at = (secs, do), s.t   # the person takes over for so long, and does something themselves
    def person(s):   # it is looked at between two movements, as pc_world does it, never in the middle of one
        if s.taken: (secs, do), s.taken = s.taken, None; do and do(); s.pass_(secs); s.gave_at = s.t; s.persons += secs; raise T.Given(secs)
    # what pc_world gives
    def now(s): return s.t
    def nap(s, secs): s.pass_(secs); s.person()
    def windows(s): s.pass_(.001); return [T.Window(p.id, p.title, p.program, p.kind, (0, 0, *p.size), None, p.busy) for p in s.panes]
    def pane(s, w): return next((p for p in s.panes if w is not None and p.id == w.id), None)
    def things(s, w, words=False, told=None, secs=None):
        s.pass_(s.reading if words else .03); p = s.pane(w); out = []
        for t in p.things if p else []:
            if t.read and not words: continue
            c = T.Thing(t.role, t.name, t.value, t.on, t.enabled, t.cursor, t.box, t, t.read, 0, t.secret); out.append(c)
        return out
    def quick(s, w, name): s.pass_(.03); p = s.pane(w); return [T.Thing(t.role, t.name, t.value, t.on, t.enabled, t.cursor, t.box, t, False, 0, t.secret) for t in p.things if not t.read and T.plain(t.name) == T.plain(name)] if p else None
    fluent = False
    def says(s, w): s.pass_(.02); return s.things(w)
    def tells(s): s.fluent = True; s.quick = lambda w, name: (s.pass_(.02), [t for t in s.things(w) if t.role != 'text' and T.plain(t.name) == T.plain(name)])[1]   # a computer on which all of a window is told as quickly as one name in it, and no text is found by its name (Linux, a Mac)
    def holds(s, w, t): return t.ref.value
    def cursor(s, w): p = s.pane(w); t = p and p.cursor; return T.Thing(t.role, t.name, t.value, t.on, t.enabled, True, t.box, t) if t else None
    def glimpse(s, w): p = s.pane(w); return p and p.state()
    def changed(s, w, was, but=None): p = s.pane(w); return (p and p.state()) != was
    def mark(s, w): p = s.pane(w); return p and p.state()
    def looked(s, w): p = s.pane(w); return p and p.paint
    def another(s, w, was, drawn=False): p = s.pane(w); return bool(p) and p.paint != was and (drawn or not p.dark)   # PAINT: which of its screens a game shows. DARK: most of the window is black, whatever stands in it
    def moves(s, w): p = s.pane(w); return bool(p) and p.alive
    def bare(s, w): p = s.pane(w); return bool(p) and p.blank   # BLANK: a page of which nothing has come yet
    def settled(s, w): p = s.pane(w); return p is None or not p.busy
    def running(s, w): r = getattr(s.pane(w), 'runs', False); return r() if callable(r) else r   # a command that is still at work in a terminal, and how much it has done so far
    def barred(s, w): return getattr(s.pane(w), 'barred', False)   # a question has switched it off
    def labours(s, w): return 0 if s.settled(w) else 99
    def settle(s, w, secs, sooner=None):
        end = s.t + secs; s.pass_(min(secs, .1))
        while s.t < end - .001 and not (sooner and sooner()): s.pass_(min(.05, end - s.t))
    def spoken(s, w, x, y): return x, y
    def complete(s, things):   # LATE: what is read off its place on the screen, for nobody tells it
        for t in things: t.value = t.value or getattr(t.ref, 'late', None)
    def named(s, job): return next((n for n in s.programs if f'in {n}' in job), None) if s.knows else None
    knows = unseen = False; touched = 0; source = ''; secrets = (); cost = {}; cut = False; reading = .12   # READING: so long it takes to read a picture
    def eyeing(s, w): return s.reading
    def slow(s, w): return bool(w) and s.cost.get(w.id, 0) > max(.3, s.reading)
    @property
    def hits(s): return sum(isinstance(d, str) and d.startswith('press') for d in s.did)
    def down(s): return False
    def hidden(s): return {x for x in s.secrets if len(x) > 2}
    def grain(s, w): return 1.0
    def fit(s, w, size): p = s.pane(w); had, p.size = p.size, size; return had != size
    def frame(s, w, after): import numpy as np; s.pass_(.033); return np.zeros((40, 40, 3), np.uint8), s.t   # a game: thirty pictures a second
    def words(s, w, eyes, say):
        def stop(why): raise R.Halt(why)
        return dict(blobs=eyes.blobs, moving=eyes.moving, at=eyes.at, now=s.t, say=say, stop=stop, press=lambda k: s.did.append(f'press {k}'))
    def reveal(s, w, name): return False
    def start(s, windows): f = windows[0] if windows else None; return f, s.things(f) if f else []
    def place_of(s, w): return w.program if w else ''
    def site(s, w): p = s.pane(w); return getattr(p, 'site', '')
    def expects(s, w, text):
        had = len(s.panes); end = s.t + 3
        while text[:1] == '/' and len(s.panes) == had and s.t < end: s.pass_(.03)
        return len(s.panes) > had
    def twice(s, keys): return all(k in ('ctrl+shift+s', 'ctrl+s', 'ctrl+o') for k in keys)
    def waited(s): return s.persons
    def let_in(s): s.pass_(.012)
    def typed(s, w, texts, was):
        p = s.pane(w); return '' if p is None or all(any(t in (x.value or '') for x in p.things) for t in texts) else 'typed, but it did not arrive'
    def to_front(s, w):
        p = s.pane(w)
        if p and s.panes[0] is not p: s.panes.remove(p); s.panes.insert(0, p); s.did.append(('front', p.title))
        s.pass_(.01)
    def file(s, path): return s.files.get(path)
    def found(s, name): return []
    def saves(s, w, named=()): return {p: t for p, t in s.files.items() if t > 0 and (p in named or w is not None and re.split(r'[\\/]', p)[-1] in w.title)}
    def newer(s, w, was, want, told=()): return None   # to read all of a picture takes no time here
    def write(s, path): s.files[path] = s.t
    def refused(s, o, spot, spots, w, things):
        if spot is not None and spot.name in s.no: s.asked.append(spot.name); return f'the person said no to {spot.name}'
        return ''
    def surprises(s, expected=()):
        out = []
        for p in list(s.panes):
            later = next((t for t in p.things if t.name in ('Later', 'Not now')), None)
            if s.rules and p.kind == 'note' and later: s.did.append(('rule', later.name)); s.close(p); s.pass_(.05); out.append(f'A window "{p.title}" came up by itself and was put off.')
        return out
    def blind(s, w, things): p = s.pane(w); return bool(p) and p.dumb
    def picture(s, w, part=None): return b'picture'
    def film(s, w): return b'picture'
    def obeys(s, w): return ''
    def offer(s, w, blind=True): return ''   # what can be done in a window that has taken the mouse
    def written(s, w, told, want=None, again=False): return []
    def second(s, w, told, want): at = s.now() + s.reading; return lambda: s.written(w, told, want, True) if s.now() >= at else None
    def around(s, w, t): return t.box
    def text(s, w, t=None): p = s.pane(w); s.pass_(.05); return t.value if t else next((x.value for x in p.things if x.role == 'document' and x.value), None)
    def beginning(s, w, t, most): s.pass_(.01); return (t.ref.value or '')[:most]
    def open(s, what): s.did.append(('open', what)); s.pass_(.02); s.programs.get(what, lambda: None)()
    def click(s, x, how):
        s.did.append((how, x.name or x.box[:2])); s.pass_(.05); t = x.ref
        if t is None: return
        if t.pane.lose == t.name: t.pane.lose = 0; return
        if t.role in ('field', 'document', 'cell'): t.pane.point(t)
        if t.role == 'box': t.on = not t.on
        if t.role == 'choice': t.on = True
        if t.click: t.click()
    def fill(s, x, text): s.did.append(('fill', x.name, text)); s.pass_(.08); x.ref.pane.point(x.ref); x.ref.value = text; s.secrets = (*s.secrets, text) if x.ref.secret else s.secrets
    def pick(s, x, text):
        if x.role == 'text': raise T.Wrong(f'beside "{x.name}" nothing is to be seen that takes a text or unfolds a list')
        s.did.append(('pick', x.name, text)); s.pass_(.15); x.ref.value = text
    def type(s, keys):
        for k, v in keys:
            if k == 'key': s.keys([v]); continue
            s.did.append(('type', v)); s.pass_(.03); t = s.panes[0].cursor if s.panes else None
            if t is not None: t.value = (t.value or '') + v; s.secrets = (*s.secrets, v) if t.secret else s.secrets
    def keys(s, ks):
        for k in ks:
            s.person(); s.did.append(('key', k)); s.pass_(.03); p = s.panes[0] if s.panes else None
            if p is None: continue
            if p.lose == k: p.lose = 0; continue
            if k in p.keys: p.keys[k]()
            elif k == 'enter' and p.cursor is not None and p.cursor.role == 'document': p.cursor.value = (p.cursor.value or '') + '\n'
    def hold(s, ks, secs): s.did.append(('hold', *ks, secs)); s.pass_(secs)
    def scroll(s, x, way, n): s.did.append(('scroll', way)); s.pass_(.05)
    def drag(s, spots): s.did.append(('drag', *[x.box[:2] for x in spots])); s.pass_(.2)
    alone = False
    def unasked(s): return s.alone   # the person wants to be asked nothing
    late_answer = 3
    def ask(s, question, choices=()): s.asked.append(question); s.choices = choices; s.pass_(s.late_answer); return s.answers.get(question)
    def let_go(s, end=True): pass

class Writer:
    """The made-up model. ANSWER(number of the turn, what it is told) gives its lines; the first comes after a second, then one every .15 s, and the end right behind the last one (measured: 1 to 15 ms)."""
    def __init__(s, c, answer, first=1.0, pace=.15): s.c, s.answer, s.first, s.pace = c, answer, first, pace; s.out = []; s.heard = []; s.pictures = []; s.busy = False; s.cuts = 0
    def say(s, text, picture=None):
        s.heard.append(text); s.pictures.append(picture); lines = s.answer(len(s.heard), text); lines = lines.strip().split('\n') if isinstance(lines, str) else lines
        t = s.c.t + s.first; s.out = [(t + i * s.pace, 'line', l.strip()) for i, l in enumerate(lines) if l.strip()]; s.out.append((t + (len(lines) - 1) * s.pace + .01, 'end', 'success')); s.busy = True
    def next(s, secs=0):
        if s.out and s.out[0][0] > s.c.t: s.c.pass_(min(secs or 0, s.out[0][0] - s.c.t) if secs else 0)
        elif not s.out: s.c.pass_(secs or 0)
        if s.out and s.out[0][0] <= s.c.t:
            _, kind, what = s.out.pop(0)
            if kind == 'end': s.busy = False
            return kind, what
        return None
    @property
    def more(s): return any(x[1] == 'line' for x in s.out)
    def cut(s):
        if s.busy: s.cuts += 1; s.out = [x for x in s.out if x[0] <= s.c.t and x[1] == 'line']; s.busy = False
    def close(s): pass

def notes(c, slow=.3, save='Save as', lose=0, late=0):
    """A small program for notes, with a window for saving. Slow: so long each of its windows takes to come up. Late: so much longer the one for saving."""
    def start():
        def up():
            w = c.window('Untitled - Notes', 'notes'); w.lose = lose; doc = w.add('document', 'Text', value='', cursor=True); w.add('button', 'File', click=lambda: None)
            def saving():
                def ask():
                    d = c.window(save, 'notes', 'dialog'); f = d.add('field', 'File name:', value='*.txt', cursor=True)
                    def write(): c.write(f.value); c.close(d); w.title = f.value.split('\\')[-1] + ' - Notes'
                    d.add('button', 'Save', click=write); d.add('button', 'Cancel', click=lambda: c.close(d)); d.keys['enter'] = write; d.keys['esc'] = lambda: c.close(d)
                c.after(slow + late, ask)
            w.keys['ctrl+shift+s'] = saving; w.add('button', 'Save as', click=saving); c.notes = w; c.doc = doc
        c.after(slow, up)
    c.programs['notes'] = start; return c

class Game(Computer):
    """A window with something that moves in it: a picture every fiftieth of a second, and a program that presses keys."""
    def __init__(s, **k): super().__init__(**k); s.window('Game').add('text', 'Score'); s.keys_down = {}
    def grain(s, w): return 1
    def down(s): return bool(s.keys_down)
    def frame(s, w, after):
        import numpy as np
        s.person(); s.pass_(.02); p = np.zeros((60, 80, 3), np.uint8); p[int(s.t * 40) % 50] = 255; return p, s.t
    def words(s, w, eyes, say): return dict(press=lambda k: s.taken or s.did.append('press ' + k), say=lambda *a: say(' '.join(map(str, a))), now=s.t)
