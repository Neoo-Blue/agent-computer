"""A whole job: pc task "...". It looks, thinks and acts by itself until the job is done.

Two halves work at the same time. The slow one, a model (pc_think), writes orders, one on a line, as far ahead as it can foresee. The quick one, in here, carries out each line the moment it
is written, looks at once whether that is there which was announced, and only when it is not does it ask: about this one step, the others stay as they are.

  Task(job, world, mind).run()     Outcome. WORLD is the screen with its hands (pc_world), MIND the model. Both can be made up (test/test_task.py)
  report(outcome)                  how quick it was: the first movement, the pause in the middle, the longest standstill and what it was spent on

What is remembered is what happened: in this window, this order, that came of it (pc_ways). No program, no website and no kind of game is known here by name."""
import collections, functools, contextlib, re, statistics
from dataclasses import dataclass, field, replace
import pc_orders as O, pc_react as R, pc_ways as W

LEAST = 1.0      # so long nothing at all may happen after an order before it counts as gone wrong
MOST = 45.0      # and so long it may take at the very most while its program is still at work
CALM = 4.0       # in front of a screen on which nothing happens nobody waits longer than that, whatever the model has written: it is told so, and may wait on. Each time it does the patience is three times as long. That costs no time when it was only late: it is looked out for while the model thinks (other)
STILL = 8.0      # so long a program may be at work of which nothing is to be seen
SILENT = 40.0    # but a command that is at work in a terminal may say nothing for so long,
IDLE = 15.0      # and for so long when it has done nothing at all meanwhile: it may wait for something that never comes. Each time it is to go on these are three times as long as well
MARKS = re.compile(r'((ctrl|shift)\+)*(up|down|left|right|home|end|pageup|pagedown)|(shift\+)?tab|(ctrl|cmd)\+a')   # keys that move the cursor or mark something, and call for no window
STUCK = 6        # so often in a row a step may go wrong before the job is given up
ALONE = 'Nobody answers questions in this job. What it leaves open you decide yourself, as the person would most likely want it, and at the end you say what you have decided.'
SHOWN = 220      # so many things of a window the model is told at once
PIECE = 12000    # and so many signs of a long text
AT_ONCE = 6000   # of one that it has not seen yet it is told so many without asking
ENDS = 'done', 'stop', 'ask'   # what nobody does before he has seen what he wanted to look at
ROUND = 4.0      # so often it is told how a program of its own is doing (react)
ALONE_FOR = re.compile(r'go on(?: for)? (\d+)\s*(s|sec\w*|m|min\w*)?$')   # but not before that time is over
MOTIONLESS = 10.0   # unless nothing has moved in the window for so long: then it is over there, or stuck

@dataclass
class Thing:
    """Something in a window: a control of the program, or words that were read off its picture."""
    role: str
    name: str = ''
    value: str = None
    on: bool = None           # ticked, pressed, chosen; None: it is nothing that can be
    enabled: bool = True
    cursor: bool = False
    box: tuple = (0, 0, 0, 0)  # x, y, w, h on the screen
    ref: object = None
    read: bool = False        # only read off the picture
    number: int = 0
    secret: bool = False      # a password: what goes in there is kept nowhere
    bits: list = None         # [(words, box)]: the pieces of a line
@dataclass
class Window:
    id: object
    title: str = ''
    program: str = ''
    kind: str = 'window'      # window, dialog, note (a small thing that takes no keys)
    box: tuple = (0, 0, 0, 0)
    owner: object = None
    busy: bool = False

@dataclass
class Act:
    order: str
    began: float              # when its turn came
    moved: float = None       # when the hand moved
    rested: float = None      # when it had come to rest again: a key that was held, a line that was drawn
    ended: float = None
    ok: bool = None
    why: str = ''
    again: int = 0            # so often it was done once more by the quick half alone
    aims: bool = True         # may it have put the cursor somewhere?
@dataclass
class Outcome:
    done: bool
    said: str
    acts: list = field(default_factory=list)
    began: float = 0
    ended: float = 0
    turns: int = 0            # so often the model was asked
    person: float = 0         # seconds that the person needed: for a question, or because they used the mouse themselves
    beats: int = 0            # rounds of the quick programs
    played: list = field(default_factory=list)   # (from, to): something moved all the time in between
    spent: list = field(default_factory=list)    # (what for, from, to): thinking, opening, finding, checking

class Wrong(Exception):
    """An order that cannot be carried out, or after which something else is there than was announced."""
class Missing(Wrong):
    """What an order needs is not there, and nothing has been touched."""
class Unseen(Wrong):
    """It cannot be taken back, and what the model wanted to look at before it has not been shown yet. Nothing of it was done."""
class Stop(Exception):
    """The job ends here, whatever the model thinks of it."""
class Given(BaseException):
    """The person had taken over, and has given the computer back. So long they had it, in seconds. What was just being done has stopped at that moment, and nothing on the way up may take this for a mistake of its own."""
    def __init__(s, secs): super().__init__(f'the person had taken over for {secs:.0f} s'); s.secs = secs

HAN = re.compile('[\u4e00-\u9fff]')
@functools.lru_cache(4096)
def short_signs(t):
    """Chinese in its short signs: a word is the same word in the long ones. Windows knows which belong together; elsewhere it stays as it is."""
    try: import ctypes as C; b = C.create_unicode_buffer(len(t) + 1); return b.value if C.windll.kernel32.LCMapStringW(0x0804, 0x02000000, t, len(t), b, len(t) + 1) else t
    except (ImportError, AttributeError): return t
def plain(t):
    if t and HAN.search(t): t = short_signs(t)
    return re.sub(r'\s+', ' ', (t or '').replace('\u00a0', ' ').replace('\u2026', '...').replace('\u2019', "'").replace('\u2018', "'").replace('\u201c', '"').replace('\u201d', '"').replace('&', '')).strip(' :\uff1a*').casefold()
NO = re.compile(r"\b(don't|do not|not|never|without|nicht|ohne|pas|sans|не|без)\b|^(no|non|não|sin)\s|不|しない|안 함")   # "Save" does not stand in "Don't save"
def alike(want, there, written=False):
    """How well a name fits: 3 the same, 2 the same but for dots, colons, a letter or a shortcut behind it, 1 it stands in it as whole words, 0 not at all. WRITTEN: it is no name but a text that somebody has written,
    in which a "not" turns nothing round."""
    a, b = plain(want), plain(there)
    if not a or not b: return 0
    if a == b: return 3
    bare = lambda t: t.rstrip('. ')
    if bare(a) in (bare(b), bare(re.split(r'\t|\s{2,}|\s\(?(?:ctrl|alt|shift|cmd|strg)\+', b)[0]), bare(re.sub(r'\s?\(\w\)(?=[. ]*$)', '', b))): return 2
    if NO.search(b) and not NO.search(a) and len(b) < 40 and not written: return 0
    return 1 if re.search((r'(?<!\w)(?<!\d[.,])' if a[0].isdigit() else r'(?<!\w)' if re.match(r'\w', a) else '') + re.escape(a) + (r'(?![^\W\d])' if a[-1].isalpha() else r'(?!\w|[.,]\d)' if a[-1].isdigit() else ''), b) or re.search('[\u2e80-\u9fff\uac00-\ud7af]', a) and a in b else 0   # Chinese, Japanese and Korean have no gaps between their words. "Document" is there in "Document1" and ".csv" in "a.csv", but "Doc" is not. Nor is 10 there in 10,000, or 5 in 1.5

def loosely(want, title, program):
    """The name of a window that was only guessed, written together or apart: Blue Planet and blue-planet, Red Baron and redbaronvi. A short one proves nothing: Note is not Notebook."""
    a, b, c = (re.sub(r'[\W_]+', '', plain(t)) for t in (want, title, program)); return len(a) > 6 and (a in b or a == c or len(b) > 3 and a.startswith(b))

FILES = re.compile(r'(?:[A-Za-z]:|~|%\w+%|(?<![\w:/\\]))[\\/](?![\\/])[^"<>|?*\n]*?\.[A-Za-z0-9]{1,5}(?![A-Za-z0-9_\\/])')   # the files that a job names. One that was there before proves nothing at its end
def flat(t): return ' '.join((t or '').split())

class Task:
    def __init__(s, job, world, mind, say=print, ways=None, limit=900):
        s.job, s.w, s.mind, s.say, s.ways, s.limit = job, world, mind, say, ways, limit
        s.queue, s.held, s.kept, s.acts, s.went, s.things, s.windows = collections.deque(), [], [], [], [], [], []; s.told, s.numbers, s.like, s.last = {}, {}, {}, 0; s.wrong, s.idle, s.same, s.well = 0, 0, collections.Counter(), set()
        s.front = s.home = s.before = s.ran = s.reached = None; s.latest = None, None; s.had = {}; s.stood = {}; s.follows = True; s.trace = collections.deque(maxlen=4000); s.known = None, None, -9; s.late = None; s.old, s.loose = set(), None; s.see_it = s.tried = s.lively = False; s.wrote = s.block = s.asked = s.asked_at = s.sight = s.aside = None; s.told_at = 0; s.late_one = None; s.shows = {}; s.reading = '', 0; s.told_of = ''; s.calm = None; s.stored = {}; s.faces = {}; s.long = None; s.texts = {}; s.mine = []; s.passed = collections.deque(maxlen=12); s.then = set(); s.cleared = -1; s.part = None; s.good, s.places, s.opened = [], [], {}; s.secret = W.secrets(job); s.unsure = ''; s.doing = None; s.slow = None; s.drew = set(); s.looked = collections.Counter(); s.vain = 0; s.painted = set(); s.out = Outcome(False, '', s.acts)

    @contextlib.contextmanager
    def spend(s, what):
        t = s.w.now()
        try: yield
        finally: s.out.spent.append((what, t, s.w.now()))

    # ---- what is there
    def look(s, words=False, secs=None):
        """Reads the window in front. Its things keep their numbers for as long as they are the same things. SECS: no longer than that."""
        t = s.w.now(); told = [x for x in s.things if not x.read] if words and s.fresh(s.lately(1.0)) else None   # what it tells has only just been asked: then its picture is all that is missing
        s.glance(); s.things = s.w.things(s.front, words, told, secs) if s.front else []; s.number(s.things, s.front); s.trace.append((t, f'read {len(s.things)} things{" and the picture" if words else ""} in {s.w.now() - t:.2f} s')); s.known = s.front and s.front.id, s.w.mark(s.front), t; s.passed.append((t, s.things, s.front and s.front.id)); return s.front   # counted from its beginning: what has come while it was read may be missing
    def again(s):
        """The same, unless that was done a moment ago and nothing has happened since: no hand has moved, and nothing looks different."""
        return s.front if s.fresh(s.lately(1.5)) else s.look()
    def lately(s, secs):
        """How long a reading counts as long as nothing looks different. One that took two seconds is worth more than one that took a tenth of one."""
        return max(secs, 3 * s.w.cost.get(s.front and s.front.id, 0))
    def fresh(s, secs):
        id, saw, at = s.known; s.glance(); return bool(s.front) and s.front.id == id and s.w.now() - at < secs and not any((a.rested or a.moved or 0) > at - .15 for a in s.acts[-3:]) and s.w.mark(s.front) == saw
    def glance(s): s.windows = s.w.windows(); s.front = s.windows[0] if s.windows else None; return s.front
    def number(s, things, w):
        seen = collections.Counter()
        for t in things:
            k = w.id, t.role, plain(t.name); seen[k] += 1; k += (seen[k],)
            if k not in s.numbers: s.last += 1; s.numbers[k] = s.last
            t.number = s.numbers[k]; t.read and s.painted.add(t.number)
        for t in things: t.like = seen[w.id, t.role, plain(t.name)],   # so many of its kind are there, and between which others it stands: when one comes or goes the others may have changed places, also when there are as many as before (a new mail comes in at the top, the last one falls off)
        for way in (things, things[::-1]):
            last = ''
            for t in way:
                if t.like[0] > 1: t.like += last,
                elif not t.read and re.search(r'[^\W\d_]', t.name): last = plain(t.name)   # no clock and no price, for those change by themselves, and nothing off the picture, which is not always read
    def line(s, t):
        """A thing in one line, whatever its name is: whoever could begin a new one could write what only we say."""
        out = f'{t.number} {t.role}' + (f' "{flat(t.name)}"' if t.name else ' without a name' if t.value is None else '')
        if t.secret: out += ' = (a password)'
        elif t.role == 'link' and t.value is not None:   # where it leads is told only when that is another website
            to, here = (re.sub(r'^https?://(www\.)?([^/:?#]+).*$', r'\2', v or '', flags=re.S) for v in (t.value, s.w.site(s.front))); out += f' -> {to[:60]}' if re.match(r'https?://', t.value) and here and to != here and not to.endswith('.' + here) and not here.endswith('.' + to) else ''
        elif t.value is not None and plain(t.value) != plain(t.name): v = ' / '.join(t.value.splitlines()); out += f' = "{v[:160]}' + ('..' if len(v) > 160 else '') + '"'
        if t.on is not None: out += ' on' if t.on else ' off'
        if t.read or not t.name and t.value is None or t.role == 'picture': x, y = s.w.spoken(s.front, t.box[0] + t.box[2] // 2, t.box[1] + t.box[3] // 2); out += f' at {x},{y}'
        return out + ('' if t.enabled else ' (switched off)') + (' (cursor)' if t.cursor else '')
    def screen(s):
        """The window in front in words. When the model knows it already: what is new in it since it was told last."""
        f = s.front
        if not f: return 'No window is open.'
        now = {t.number: s.line(t) for t in s.things}; was = s.told.get(f.id); s.told[f.id] = now; s.like.update((t.number, t.like) for t in s.things); kind = 'dialog ' if f.kind == 'dialog' else ''
        head = f'In front: {kind}"{flat(f.title)}" [{f.program}]' + (', still busy' if f.busy else ''); rest = [w for w in s.windows[1:] if w.kind != 'note']
        if rest: head += '\nBehind it: ' + ', '.join(f'"{flat(w.title)[:60]}"' for w in rest[:6])
        if was is not None:
            new = [l for n, l in now.items() if was.get(n) != l]; gone = [l for n, l in was.items() if n not in now]
            if len(new) + len(gone) < .6 * len(now) + 4: return head + ('\nNew or changed: ' + '  '.join(new[:SHOWN]) if new else '\nNothing in it has changed.') + ('\nGone: ' + '  '.join(gone[:40]) if gone else '') + s.whole()
        rows, row, y = [], [], None
        for t in sorted(s.things, key=lambda t: t.box[1] + t.box[3] / 2):
            c = t.box[1] + t.box[3] / 2
            if y is not None and c - y > 9: rows.append(row); row = []; y = c
            elif y is None: y = c
            row.append(t)
        out, n = [], 0
        for r in rows + [row]:
            if n > SHOWN: out.append(f'.. and {len(s.things) - n} more further down'); break
            if r: out.append('  '.join(now[t.number] for t in sorted(r, key=lambda t: t.box[0]))); n += len(r)
        return head + '\n' + '\n'.join(out) + s.whole()
    @staticmethod
    def rows(text): return [l for l in (text or '').replace('\ufffc', '').splitlines() if l.strip()]   # without the empty ones
    def whole(s):
        """What the model has not seen yet of the text of a document or a large field: else it goes through it page by page, and has to be asked again after each. All of it when the document is another one, else the new
        lines. What it has typed itself it knows."""
        f, best = s.front, []
        for t in s.things if f else ():
            if t.role != 'document' and not (t.role == 'field' and t.box[3] > 80) or t.secret or t.read or re.match(r'\w+://', t.value or ''): continue   # with a page that is its address, and what stands there is told already
            lines = s.rows(s.w.beginning(f, t, AT_ONCE + 1)); title, was = s.texts.get(t.number, ('', '')); s.texts[t.number] = plain(f.title), plain(' '.join(lines))
            new = [l for l in lines if plain(l) not in was and not any(q in plain(l) or plain(l) in q for q in s.mine)]
            if title != plain(f.title) and new: new = lines
            if len('\n'.join(new)) > len('\n'.join(best)) and (t.value is None or len(' / '.join(lines)) > 160): best, its, more = new, t, new is lines and len('\n'.join(lines)) > AT_ONCE   # a short one stands in its line already
        if not best: return ''
        s.long = its if more else None; return f'\n{"The text of" if best is lines or more else "New in the text of"} {its.number}:\n' + '\n'.join('| ' + l for l in '\n'.join(best)[:AT_ONCE].splitlines()) + ('\n(it goes on. read more: the next part)' if more else '')

    # ---- finding
    def find(s, t, things=None):
        """The things that are meant: those whose name fits best."""
        things = s.things if things is None else things
        if t.number:
            x = [x for x in things if x.number == t.number]
            if x and s.like.get(t.number, x[0].like) != x[0].like: raise Wrong(f'{t.number} may be another thing by now: others of its kind have come, gone or moved since you were told')
            return x
        by = lambda name, x: max(alike(name, x.name), alike(name, x.value) if x.role in ('item', 'cell', 'text', 'row') or x.role == 'list' and not x.name else 0); fits = [(by(t.name, x), x) for x in things]
        if not t.beside: best = max((f for f, _ in fits), default=0); return [x for f, x in fits if f and f == best]
        near = [(by(t.beside, x), x) for x in things]; top = max((f for f, _ in near), default=0); near = [x for f, x in near if f and f == top]; good = [(f, x) for f, x in fits if (f or not t.name) and x not in near and (t.name or x.role != 'text')]
        mid = lambda x: (x.box[0] + x.box[2] / 2, x.box[1] + x.box[3] / 2); down = lambda x, n: abs(mid(x)[1] - mid(n)[1]); far = lambda x, n: down(x, n) * 3 + abs(mid(x)[0] - mid(n)[0]) * .2
        row = lambda a, b: 2 * down(a, b) < max(a.box[3], b.box[3]) + 8; its = lambda x, n: row(x, n) or not any(y is not n and y is not x and y.role == n.role and abs(y.box[0] - n.box[0]) < 9 and row(x, y) for y in things)   # what stands in the row of another one like it is that one's: Anna, who has no button, does not get Berta's
        rank = lambda f, x, n: (0, -f, x.role == 'text', far(x, n)) if row(x, n) else (1, far(x, n) - 100 * f, 0, 0)   # in the same row the name counts first, elsewhere a better name makes up for one row more
        def own(n):
            """The one that belongs to N: in its row, else the nearest. With one above it and one below it about as near, the whole column tells: where the first of them has such a name above it like all the others, a name stands before what belongs to it; where the last one has one below it, behind it."""
            mine = sorted((g for g in good if its(g[1], n)), key=lambda g: rank(*g, n)); y = lambda x: mid(x)[1]
            if not mine or row(mine[0][1], n): return [x for _, x in mine[:1]]
            like = [x for f, x in mine if f == mine[0][0] and not row(x, n)]; up, low = (next((x for x in like if (y(x) < y(n)) is above), None) for above in (True, False))
            if not up or not low or max(down(up, n), down(low, n)) > 2.5 * min(down(up, n), down(low, n)): return [mine[0][1]]
            heads = [y(h) for h in things if h.role == n.role and abs(h.box[0] - n.box[0]) < 9]; all_ = sorted({y(x) for f, x in good if f == mine[0][0] and abs(x.box[0] - low.box[0]) < 9}); even = lambda v, i: all(abs(g - v[i]) < 9 for g in v)
            before, behind = even([a - max((h for h in heads if h < a), default=-9999) for a in all_], 0), even([min((h for h in heads if h > a), default=9999) - a for a in all_], -1); return [low] if before and not behind else [up] if behind and not before else [up, low]
        return list({id(x): x for n in near[:9] for x in own(n)}.values())   # two of them when what it stands beside is there twice, or when it stands between two and nothing tells whose they are: nobody guesses
    def one(s, t, may=(), things=None):
        """The one thing that is meant, None when it is not there. MAY: what kinds this order can be meant for, the best one first. Two that fit equally well are never guessed between."""
        if t.at: return Thing('place', box=(*t.at, 1, 1))
        found = s.find(t, things)
        if t.role: found = [x for x in found if t.role in x.role] or found
        if len(found) > 1 and (kind := next((k for k in may if any(x.role == k for x in found)), None)): found = [x for x in found if x.role == kind]
        for good in (lambda x: not x.read, None if t.nth else lambda x: x.enabled, None if t.role else lambda x: x.role != 'text'):
            if good and len(found) > 1: found = [x for x in found if good(x)] or found
        found = [x for x in found if not any(y is not x and plain(y.name) == plain(x.name) and y.box != x.box and s.lies_in(y.box, x.box) for y in found)] or found   # a line inside its own list, both called the same: the inner one
        if len(found) > 1 and s.doing and s.doing.do == 'click' and t is s.doing.on and not t.nth and len(menu := [x for x in found if x.role == 'entry']) == 1: found = menu   # to open a menu changes nothing. And while one is open nothing beside it can be pressed
        if len(found) == 2 and plain(found[0].name) == plain(found[1].name) and s.shares(found[0].box, found[1].box) > .3: found = [min(found, key=lambda x: (x.role not in s.USED[:7], x.box[2] * x.box[3]))]   # and one that lies askew over it: the same thing, told twice
        found.sort(key=lambda x: (x.box[1] // 8, x.box[0]))
        if t.nth: return found[t.nth - 1] if len(found) >= t.nth else None
        if len({(x.box[0] + x.box[2] // 2, x.box[1] + x.box[3] // 2) for x in found}) > 1: raise Wrong(f'{len(found)} things are called {t}: ' + ', '.join(f'{x.number} {x.role} at {",".join(map(str, s.w.spoken(s.front, x.box[0], x.box[1])))}' for x in found[:8]) + '. Say which: its number, "name"#2, or beside "something"')
        return s.piece(found[0], t) if found else None
    @staticmethod
    def piece(x, t):
        """Of a line in several pieces the one that is meant: in the middle of "Reply Share Delete" stands Share."""
        if not x.bits or alike(t.name, x.name) != 1: return x
        n = len(x.bits); said = lambda r: re.sub('(?<=[\u2e80-\u9fff\uac00-\ud7af]) (?=[\u2e80-\u9fff\uac00-\ud7af])', '', ' '.join(w for w, _ in r)); runs = next((r for k in range(1, n + 1) if (r := [q for i in range(n - k + 1) if alike(t.name, said(q := x.bits[i:i + k]), True)])), [])
        if len(runs) > 1: raise Wrong(f'{t} stands {len(runs)} times in the line "{x.name[:80]}": say which with a place in the picture')
        if not runs: return x
        l, u = (min(b[i] for _, b in runs[0]) for i in (0, 1)); r, d = (max(b[i] + b[i + 2] for _, b in runs[0]) for i in (0, 1)); return replace(x, name=said(runs[0]), box=(l, u, r - l, d - u), bits=None)

    @staticmethod
    def shares(a, b):
        """How much of the smaller one of two boxes lies on the other one."""
        w, h = (min(a[i] + a[i + 2], b[i] + b[i + 2]) - max(a[i], b[i]) for i in (0, 1)); return max(w, 0) * max(h, 0) / max(min(a[2] * a[3], b[2] * b[3]), 1)
    @staticmethod
    def lies_in(a, b): return a[0] >= b[0] - 2 and a[1] >= b[1] - 2 and a[0] + a[2] <= b[0] + b[2] + 2 and a[1] + a[3] <= b[1] + b[3] + 2

    # ---- is it there?
    CHEAP = ('window', 'file', 'change', 'stir', 'open')   # what can be told without reading a window
    def quickly(s, m):
        """The same without reading the window: True and False are certain, None: it has to be read."""
        name = m.text if m.kind == 'words' else m.on.name if m.on and not (m.on.nth or m.on.beside) else ''
        if not name: return None
        if m.kind == 'words' and s.front and alike(name, s.front.title): return not m.no
        x = s.w.quick(s.front, name); x = [t for t in x or () if m.kind == 'words' or s.kind_of(m.on, t)]
        if not x: return None                                    # it may stand there as a part of something longer
        if m.kind == 'words': return not m.no
        if m.kind == 'value': has = [(s.w.holds(s.front, t), t.role in ('field', 'document')) for t in x if t.role in ('field', 'cell', 'list', 'document', 'slider')]; return None if len(has) != 1 or has[0][0] is None else s.equal(m.text, *has[0]) != m.no
        x = [t for t in x if t.on is not None] if m.kind in ('on', 'off') else x
        return None if len(x) != 1 else ((x[0].on is (m.kind == 'on')) if m.kind in ('on', 'off') else x[0].cursor) != m.no
    def holds(s, m, was):
        if m.kind == 'open': return True
        if m.kind == 'any': return any(s.holds(q, was) for q in m.ways)
        u = next((w for w in s.windows if s.front.kind == 'dialog' and w.id == s.front.owner), None) if m.no and s.front else None   # the window on which the one in front hangs. That may be a question about this very thing, and nothing has gone before it is answered
        if m.kind == 'window':   # a dialog has to have gone, of any other window it is enough that it is not in front any more
            here = [w for w in s.windows if alike(m.text, w.title) and w.kind != 'note']
            return not any(w.kind == 'dialog' or w is s.front or w is u or w.program != s.front.program for w in here) if m.no else bool(here) and s.front in here
        if m.kind == 'file': f = s.w.file(m.text); return f is None if m.no else f is not None and f != was['files'].get(m.text)
        if m.kind in ('change', 'stir'): return s.w.changed(s.front, was['look']) != m.no
        if m.kind == 'words': there = lambda things: any(alike(m.text, x.name) or alike(m.text, x.value, x.role in ('field', 'document', 'cell')) for x in things); return (there(s.things) or bool(s.front and alike(m.text, s.front.title)) or bool(u) and s.front.id not in was['windows'] and there(s.w.things(u, False))) != m.no
        x = s.find(m.on, [t for t in s.things if t.on is not None or alike(m.on.beside, t.name)] if m.kind in ('on', 'off') and m.on.beside else None)   # on a page the words of a box stand beside it once more
        if m.on.nth: x = sorted([t for t in x if (t.on is not None if m.kind in ('on', 'off') else t.role != 'text')], key=lambda t: (t.box[1] // 8, t.box[0]))[m.on.nth - 1:m.on.nth]   # the second one of that name, and not any of them
        if m.kind == 'cursor': return any(t.cursor for t in x) != m.no
        if m.kind == 'value' and not (x or m.no or m.on.beside or m.on.nth or m.on.number): x = [t for t in s.things if not t.name and t.value and t.role in ('field', 'list') and s.equal(m.text, t.value, True)]; x = x if len(x) == 1 else []   # the model may know how a field is called that has no name here
        if m.kind == 'value': return any(s.equal(m.text, t.value if t.value is not None else '' if t.role in ('field', 'list') else t.name, t.role in ('field', 'document')) for t in x) != m.no
        return any(t.on is (m.kind == 'on') for t in x) != m.no
    @staticmethod
    def equal(want, has, written=False):
        a, b = plain(want), plain(has); one = lambda t: re.sub(r'\s*/\s*', ' ', t)
        if a == b or one(a) == one(b): return True   # the lines of a text are told with a / between them
        n = lambda t: (m := re.fullmatch(r'([^\d+-]{0,3})([-+]?[\d.,\s]*\d)\s*(\D{0,6})', t)) and (re.sub(r'\s|,(?=\d{3}(\D|$))(?<![+-]0,)(?<!^0,)', '', m[2]).replace(',', '.'), m[1].strip(), m[3].strip()); p, q = n(a), n(b)   # 10,000 is ten thousand
        try: return bool(p and q) and float(p[0]) == float(q[0]) and all(not u or not v or u == v for u, v in zip(p[1:], q[1:])) or len(a) > 2 and not p and alike(want, has, written) > 0   # 10 became "10.00 cm": the same. But 5 pm is not 5 am, and "paid" is not there in "unpaid" or "not paid"
        except ValueError: return False
    def heavy(s, musts):
        """Does it take long to ask the window in front, and is it only about words, which stand in its picture as well?"""
        return s.w.slow(s.front) and all(m.kind in s.CHEAP or m.kind == 'words' for m in musts)
    def missing(s, musts, was, read=True, words=False, seen=True):
        """Those that are not there yet. What is cheap is asked first, then the program for single things; its whole window is read only when that does not settle it. READ False: not now. SEEN: its picture has been looked at already."""
        s.glance(); ask = not words and (seen or not s.heavy(musts)); out, open_ = [], []; deep = sum(m.kind not in s.CHEAP for m in musts); anew = 'since' not in was or bool(s.front) and s.front.id not in was['windows']; at = s.w.now()
        its = s.w.says(s.front) if s.w.fluent and ask and deep and not read and s.front and (anew or s.known[0] == s.front.id and s.known[2] >= was['since']) else None
        by_now = s.by_now(musts, its, was, anew) if its else {}
        for m in musts:
            ok = s.holds(m, was) if all(q.kind in s.CHEAP for q in m.all) else True if m.kind == 'any' and any(q.kind in s.CHEAP and s.holds(q, was) for q in m.ways) else by_now.get(id(m)) if s.w.fluent or not ask or deep > 1 else s.quickly(m)   # one thing is asked for by its name, several are looked for in one reading
            if ok is None: open_.append(m)
            elif not ok: out.append(m)
        if its and not out and not open_ and not s.w.cut: s.things = its; s.known = s.front.id, s.w.mark(s.front), at; s.passed.append((at, its, s.front.id))
        if out or not open_: return out + open_ * bool(out)
        if not read: return open_
        still = lambda: [m for m in open_ if not s.holds(m, was)]; left = open_
        if not words or not s.fresh(s.lately(1.0)): s.look(); left = still()   # the program first, once more, for its picture may take seconds
        gone = ' '.join(m.text for m in open_ if m.no and m.kind == 'words' and not s.knew(m.text)) if not left else ''   # that its program does not tell of it proves nothing: it has gone when it does not stand in the picture either
        if left and words or gone: s.look(words or gone); left = still()
        return left
    def by_now(s, musts, its, was, anew):
        """What its program tells in passing (ITS) of what was announced. True: it is there. But only when one of them at least is news, and was not there when this window was read last: what stood there all along may have been left over from before the order, and counts
        when everything has come to rest. ANEW: all of it is news. False: what was to go is still there. None: nobody can tell yet."""
        had = s.things; s.number(its, s.front); come = lambda m: [q for q in m.all if not q.no and q.kind not in s.CHEAP]
        def so(q, things):
            s.things = things
            try: return s.holds(q, was)
            except Wrong: return None   # others of its name have come or gone
            finally: s.things = had
        now = {id(q): so(q, its) for m in musts for q in (*come(m), m) if m.kind == 'any' or q.kind not in s.CHEAP}; news = anew or any(now[id(q)] and not so(q, had) for m in musts for q in come(m))
        return {id(m): True if news and any(now[id(q)] for q in come(m)) else False if m.no and now.get(id(m)) is False else None for m in musts}
    def fresh_words(s, want):
        """Reads what stands in the window in front where it looks different from when it was last in front of the model. False: that cannot be told, or its whole picture is read as quickly."""
        was = s.faces.get(s.front.id) if s.front and not s.w.blind(s.front, s.things) else None; new = s.w.newer(s.front, was, want, s.things) if was is not None else None
        if new: s.things = s.things + new; s.number(s.things, s.front)
        return new is not None
    def knew(s, text):
        """Has the window in front told these words by itself before? Then they have gone when it does not tell them any more. And with a message that has closed goes what stood in it, unless it was read in this window as well."""
        its = [(id, x.read) for _, things, id in s.passed for x in things if alike(text, x.name) or alike(text, x.value, x.role in ('field', 'document', 'cell'))]; open_ = {w.id for w in s.windows}; here = [read for id, read in its if s.front and id == s.front.id]
        return not all(here) or not here and any(id not in open_ for id, _ in its)

    # ---- the window in which the work goes on
    def base(s):
        """It, as it is now. A dialog that has closed makes way for the window it hung on, else for the one of its program that lies in front: that may be a letter of the person. None: it is not there any more."""
        h = s.home
        return h and (next((w for w in s.windows if w.id == h.id), None) or next((w for w in s.windows if h.owner and w.id == h.owner), None) or next((w for w in s.windows if h.kind == 'dialog' and w.program == h.program and w.kind != 'note'), None))
    def at_home(s, again=False):
        """The work goes on in one window. What belongs to it may lie before it: a window that hangs on it, or one of its program that has come up during the job. What the last order has called up takes its
        place when nobody could know what it would be (LOOSE: the windows there were before). Everything else that has pushed itself in front goes behind again."""
        f, h = s.front, s.base()
        if not f or not s.home or h and (f.id == h.id or f.owner == h.id or f.program == h.program and f.id not in s.old): return
        if s.loose is not None and f.id not in s.loose: s.home = f; return
        if not h: raise Wrong(f'the window "{s.home.title[:60]}", in which the work went on, is not there any more')
        if again: raise Wrong(f'"{f.title[:60]}" pushes itself in front again and again')
        said = f'(Another window, "{f.title[:60]}", had pushed itself in front. The work goes on in "{h.title[:60]}".)'; said in s.went or s.went.append(said); s.w.to_front(h); s.glance(); s.at_home(True)
    def there(s):
        """The same with patience: one window may close a moment before the next one comes."""
        t0 = s.w.now(); quiet = s.quiet()
        while True:
            s.surprises(); s.glance()
            try:
                s.at_home()
                if s.front: return
                raise Wrong('no window is open')
            except Wrong:
                if quiet() > LEAST or s.w.now() - t0 > MOST: raise   # what lies in front now may be frozen, and never come to rest
                s.w.nap(.03)
    def moved_on(s, o, was):
        """After an order that went well: a window that was announced, or in which that was found which was announced, is the one to work in from now on, whichever program it belongs to."""
        new = s.front and s.front.id not in was['windows']; s.loose = was['windows'] if o.open else None
        if s.front and (any(not m.no and (m.kind == 'window' and alike(m.text, s.front.title) or new and m.kind not in s.CHEAP and m.kind != 'open') for m in o.must) or not s.base() and any(m.no and m.kind == 'window' for m in o.must)): s.home = s.front

    # ---- one order
    def carry_out(s, o):
        a = Act(o.line, s.w.now()); s.acts.append(a); s.before = None
        try: s.step(o, a); a.ok = True; s.latest = (o, s.before) if a.moved else s.latest; s.say(f'{s.w.now() - s.t0:6.1f}  {s.shown(o)}')
        except Given: a.why = 'the person had taken over'; raise   # nothing went wrong: it was only left there
        except Exception as e:   # whatever goes wrong down there is one step that went wrong, never the end of the job
            a.ok = False; a.why = str(e) if isinstance(e, (Wrong, Stop)) else f'{type(e).__name__}: {e}'; s.loose = s.before['windows'] if a.moved and s.before and any(m.kind == 'window' and not m.no for m in s.each(o.must)) else None   # it called for a window: the one that has come instead is no stranger
            if isinstance(e, (Wrong, Stop)): raise
            raise Wrong(a.why) from e
        finally: a.ended = s.w.now(); a.order = s.shown(o); a.why = s.hush(a.why)
    def shown(s, o): return s.hush(o.line.replace(f'"{o.text}"', '".."') if o.do == 'fill' and o.text in s.secret else o.line)
    def hush(s, t):
        """Without anything that was meant for a password: that is printed nowhere and kept nowhere, wherever it stands, in an order, in the job itself or in what a program answers."""
        for x in sorted(s.w.hidden() | s.secret, key=len, reverse=True): t = t.replace(x, '..') if len(x) > 2 else t
        return t
    def quiet(s, on=False):
        """How long nothing at all has happened: no window came or went, nothing new in the one in front, and its program has nothing to do. A pause between two windows is no end. After some seconds a picture that changes is
        no sign of work any more: a clock in it goes on for ever. But it stays news (NEWS: when there was some last), for what is waited for may have come with it. SEEN: when the last new picture came, whatever its program is doing.
        ON: it counts on from where it was counted last, when nobody has moved a hand since."""
        t0 = s.w.now(); seen = [None, t0, t0]
        if on and s.calm and s.calm[1] >= max((a.moved for a in s.acts if a.moved), default=0): seen[:] = s.calm
        def still():
            now = [w.id for w in s.windows], s.w.mark(s.front); new, work = now != seen[0], not s.w.settled(s.front)
            if new: seen[2] = still.seen = s.w.now()
            elif work and s.w.now() - seen[2] > 2 and s.w.labours(s.front) < .5: work = False   # a page works for a moment now and then, also a second after it was read. When nothing new has come of it for two seconds, only work without a pause counts
            if new or work: still.news = s.w.now()
            if work or new and (not seen[0] or now[0] != seen[0][0] or s.w.now() - t0 < 3 * LEAST): s.trace.append((s.w.now(), 'other windows' if not seen[0] or now[0] != seen[0][0] else 'another picture' if new else 'at work')); seen[1] = s.w.now()
            seen[0] = now; s.calm = seen; return s.w.now() - seen[1]
        still.news = still.seen = t0; return still
    USED = ('button', 'link', 'entry', 'tab', 'box', 'choice', 'item', 'list', 'field', 'cell', 'document', 'picture', 'slider')
    @staticmethod
    def kind_of(t, x):
        """Is it of the kind that was said, as in box "Fill"? Any other word in front of a name says nothing."""
        return t.role not in O.KINDS or t.role in x.role
    def near(s, t, may):
        """The thing at once, when the program itself finds exactly one of that name which this order can be meant for, or the second one, or the one beside something else that it finds as well."""
        if not t.name: return None
        if not t.nth and not t.beside and s.front.kind == 'dialog' and may[:1] == ('field',) and (c := s.w.cursor(s.front)) and c.role in may and plain(c.name) == plain(t.name): return c   # a dialog has come up with the cursor in this very field: a person writes at once, without looking around
        x = [x for x in s.w.quick(s.front, t.name) or [] if x.role in (may or s.USED) and s.kind_of(t, x) and (x.enabled or t.nth)]; by = s.w.quick(s.front, t.beside) if x and t.beside else []
        try: it = s.one(t, may, x + (by or [])) if x else None
        except Wrong: return None
        if it is not None and it.role == 'cell' and may[:1] == ('field',) and s.w.site(s.front) != '': return None   # in a page that may be the head of a table, and the field that is meant has no name but the words beside it: that takes a look at all of it
        row = lambda a, b: 2 * abs(a.box[1] + a.box[3] / 2 - b.box[1] - b.box[3] / 2) < max(a.box[3], b.box[3]) + 8
        return it if it is None or not t.beside or any(row(it, b) for b in by or ()) else None   # elsewhere than in the same row something else may be meant, with a longer name
    def dear(s):
        """Does it take seconds to read the picture of the window in front? Then that waits until its program was asked and nothing moves any more. Not where its picture has told something before that the program did not (DREW)."""
        return bool(s.front) and s.w.eyeing(s.front) > .5 and s.front.id not in s.drew
    def only_drawn(s, musts):
        """Has its picture told one of these words that its program does not tell? Where it takes seconds to read a picture the program may have come round to it by now."""
        its = [m for m in s.each(musts) if m.kind == 'words' and not m.no and any(x.read and alike(m.text, x.name) for x in s.things)]
        if its and s.w.eyeing(s.front) > .5: told = s.w.things(s.front); its = [m for m in its if not any(alike(m.text, x.name) or alike(m.text, x.value, True) for x in told)]
        return bool(its)
    def drawn(s):
        """Does the window in front tell hardly anything of itself, no more than the buttons of its frame? Then there is nothing but its picture to go by."""
        return sum(1 for t in s.things if t.name and not t.read) < 4
    def first(s, ts, may):
        """The first of these names that is there: one that is called exactly so before one that only sounds like it. As long as anything still moves all of them may be on their way, and what a program does not tell is read off its picture."""
        t0 = s.w.now(); quiet = s.quiet(); words = False
        while True:
            s.there(); still, gone = quiet(), s.w.now() - t0
            for t in ts:
                if t.name and s.near(t, may) is not None: return t
            if (still > .3 or gone > 1) and not (words and still < .9 * LEAST and gone < 3 and s.dear()):
                s.look(' '.join(t.name for t in ts) if words else False)
                for t in ts:
                    try:
                        if t.name and s.one(t, may) is not None: return t
                    except Wrong: return t   # several are called that: the ordinary way tells
                if place := next((t for t in ts if not t.name), None): return place   # that is always there: so it is the last of them
                if words and (still > LEAST or gone > MOST): raise Missing('there is none of these in the window in front: ' + ', '.join(map(str, ts)))
                words = True
            s.w.nap(.05)
    def so(s, musts):
        """if: is all this so? Yes as soon as it is. No when nothing has moved for a moment: what may come needs its time. And that something is not there is only certain then."""
        t0 = s.w.now(); quiet = s.quiet(True); was = dict(look=None, files={}, windows=[w.id for w in s.windows], titles={}, front=None, where=('', '')); words = False; back = set(); no = any(m.no for m in s.each(musts))
        while True:
            s.surprises(musts); still, gone = quiet(), s.w.now() - t0; w = next((w for m in s.each(musts) if m.kind == 'window' and not m.no for w in s.windows if alike(m.text, w.title) and w.kind != 'note' and (w.id not in s.old or s.home and w.program == s.home.program)), None)   # never one of the person's
            if w and s.front and w.id != s.front.id and still > .3 and w.id not in back: back.add(w.id); s.w.to_front(w); s.home = w; continue   # it is there, only behind another one
            left = s.missing(musts, was, still > .25 or gone > 1, ' '.join(m.text for m in s.each(musts) if m.kind == 'words') if words else '')
            if (still > .4 or still > .15 and s.just_saved()) and s.w.settled(s.front) or gone > MOST:   # when the file has been written no question comes any more that would stand before it
                if not left or words or not any(m.kind == 'words' for m in s.each(left)): return not left
                if s.fresh_words(' '.join(m.text for m in s.each(left) if m.kind == 'words')): return not [m for m in left if not s.holds(m, was)]   # to read all of its picture takes seconds: what the model could not know when it wrote this is only where it looks different now
                words = True; continue   # what no control tells may stand in the picture
            if not left and not no: return True
            s.w.nap(.03)
    def ready(s, t, may=()):
        """Waits until what an order needs is there: orders are written ahead, the window may just be opening."""
        t0 = s.w.now(); words = False; heard = None; twice = 0; last = peek = -9; far = False; its = bool(t.number) and t.number not in s.painted; s.glance(); quiet = s.quiet()   # ITS: a number that its program has told. No picture tells whether that is still there
        while True:
            s.there()
            if t.at: return s.one(t)
            still = quiet(); now = s.w.now(); gone = now - t0
            slow = bool(t.name) and not t.role and not t.nth and s.w.slow(s.front)
            if slow and not may and (still > .12 or gone > .5) and now - peek > .4 and peek < quiet.news + .15:   # it takes long to tell anything, and what it tells may stand somewhere else by then: its picture is read first, and again when it is another one
                peek = now
                try: x = s.one(t, may, s.w.things(s.front, f'{t.name} {t.beside}', []))
                except Wrong: x = None
                if x is not None and alike(t.name, x.name) > 1: return x
            if not slow or may or peek > 0:
                x = s.near(t, may)
                if x is not None: return x
                still = quiet(); now = s.w.now(); gone = now - t0
            if last > 0 and heard is None and not words and (gone > .3 and (still > .9 * LEAST or gone > 3 or not s.dear()) or still > .1 and s.drawn()): words = f'{t.name} {t.beside}'.strip() or True   # what a program does not tell is read off its picture
            elif still < .12 and gone < 1 or slow and still < .5 * LEAST and gone < 3 or now - last < .25 or last > now - still + .3 and still <= LEAST: s.w.nap(.03); continue   # something is just coming up, and being asked would only hold it up. Or nothing has happened since it was asked
            f = s.front.id; s.look(words and not its and words); last = s.w.now()
            if not s.front or s.front.id != f: continue   # another window has come in front just then, and it was that one that was read
            try: x = s.one(t, may); heard = None
            except Wrong as e: x, heard = None, e
            gone, still = s.w.now() - t0, quiet(); twice = twice + 1 if heard else 0; h = s.base()
            if x is None and heard is None and still > .5 * LEAST and h and h.id != s.front.id:   # not in the small window in front: then in the one behind it
                front, things = s.front, s.things; s.front = h; s.things = s.w.things(h, False); s.number(s.things, h)
                try: x = s.one(t, may)
                except Wrong as e: heard = e
                if x is not None: s.w.to_front(h); return x
                s.front, s.things = front, things
            if twice > 1 or heard and still > .5 * LEAST: raise heard   # it stays unclear which one is meant: waiting does not help
            if x is not None and (x.enabled or still > 2 * LEAST or gone > MOST): x.read and s.drew.add(s.front.id); return x
            if x is None and heard is None and not far and t.name and s.front:   # further down in its window, for example: then the program brings it into sight
                far = True
                if t.beside and s.w.reveal(s.front, t.beside) or s.w.reveal(s.front, t.name): last = -9; continue   # there may be many buttons of that name, and only one row with this one
                if not words and gone > .3: continue
            if x is None and (still > LEAST and words or gone > MOST): raise heard or Missing(f'there is no {t} in the window in front')
            s.w.nap(.05)
    def needless(s, o):
        """An order for something that is not there, a box that came the last time: is it so already, what was to come of it? The window that was to go is not there, or a rule has put it away. Or the one that was to come
        has come since the model saw the screen. What was there all along proves nothing: the thing may only be called otherwise."""
        must = [m for m in o.must if m.kind != 'open']; s.glance()
        def so(m):
            here = [w for w in s.windows if alike(m.text, w.title)] if m.kind == 'window' else []
            return m.kind == 'window' and (not here if m.no else bool(here) and s.front in here and s.front.id not in s.then) or m.kind == 'words' and m.no and s.cleared > s.told_at and s.quickly(m) is not False
        return s.closing(o) and bool(must) and all(any(map(so, m.all)) for m in must)
    def has_come(s):
        """Is it there already, what the last order was to bring about, or a new window, and was this written before the model could know that? Then there is nothing to wait for but that it comes to rest. Not on a website: there more may come, and nothing tells that it is on its way."""
        o, was = s.latest; last = max((a.moved for a in s.acts if a.moved), default=-1); return bool(o and s.front) and last > s.told_at and not s.w.site(s.front) and (any(m.kind not in ('open', 'change', 'stir', 'any') for m in o.must) or any(w.id not in was['windows'] and w.kind != 'note' for w in s.windows))
    def closing(s, o): return o.do in O.CLICKS or o.do == 'key' and bool(o.pressed) and bool(re.fullmatch(r'alt\+f4|(ctrl|cmd)\+[qw]', o.pressed[0]))
    def meant(s, o):
        """A click or a key that is to close a window (=> no window "Tip"): is there one of that name? When it has gone by itself, a button "Close" is found all the same, in the window behind it, and closes that one. What is still on its way is waited for. A small window with another title is most likely the one that was meant."""
        its = [m.text for m in o.must if m.kind == 'window' and m.no] if s.closing(o) else []; s.glance(); quiet = s.quiet(); end = s.w.now() + 3 * LEAST
        while its and s.front and s.front.kind != 'dialog' and not s.front.owner and not any(alike(t, w.title) or loosely(t, w.title, w.program) for t in its for w in s.windows):
            if quiet() > LEAST or s.w.now() > end:
                s.look()
                if any(x.role == 'text' and alike(t, x.name) > 1 for t in its for x in s.things): return   # a box inside the page: that is no window, whatever the model calls it
                raise Missing(f'there is no window "{its[0]}", and nothing was pressed: in front is "{s.front.title[:60]}"')
            s.w.nap(.05); s.glance()
    def was(s, o):
        files = {p: s.w.file(p) for p in {m.text for m in s.each(o.must) if m.kind == 'file'} | set(s.had)}
        if o.do == 'wait': files = {p: s.stood.get(p, s.had.get(p)) for p in files}   # what the last movement has written is what is waited for, also when it was quicker than this order
        else: s.stood = files
        return dict(look=s.w.glimpse(s.front), files=files, since=max((x.rested or x.moved for x in s.acts[:-1] if x.moved), default=-1), windows=[w.id for w in s.windows], titles={w.id: w.title for w in s.windows}, front=s.front and s.front.id, where=(s.front.program, W.form(s.front.title, s.front.kind)) if s.front else ('', ''))
    def of_group(s, o, spot):
        """pick with the name of a whole group: what is meant is one of those that stand below it or beside it. What stands above it belongs to the one before, and on a page the words of each stand beside it once more. TO: that one has to be on afterwards (musts)."""
        if spot.role != 'text' or not o.on.name or alike(o.text, spot.name) > 1: return spot
        ones = ('choice', 'item', 'tab'); s.again(); its = s.one(O.Target(o.text, 0, o.on.name), ones, [x for x in s.things if x.box[1] + x.box[3] / 2 > spot.box[1] and (x.role in ones or plain(x.name) == plain(spot.name))])
        if not its or its.role not in ones: return spot
        o.to = O.Target(o.text, 0, o.on.name) if its.on is not None else None; return its
    MAY = {'fill': ('field', 'cell', 'document', 'list', 'slider'), 'pick': ('list', 'button', 'choice', 'tab', 'item', 'field'), 'set': ('box', 'choice', 'entry', 'button', 'item')}
    def step(s, o, a):
        do = o.do; a.aims = do not in ('scroll', 'hover', 'set'); s.w.nap(0)   # has the person taken the mouse, or gone away? In a row that goes well nothing else waits
        if do == 'wait':
            s.glance(); s.before = s.was(o); secs = max(o.amount, 2.5 * LEAST)
            if o.open and not s.musts(o):   # wait 5 => ?: until anything is different
                end = s.w.now() + min(secs, CALM); quiet = s.quiet(True); came = s.has_come(); still = False
                while s.w.now() < end and [w.id for w in s.windows] == s.before['windows'] and not s.w.changed(s.front, s.before['look']) and not s.just_saved() and not (still := quiet() > LEAST and came): s.w.nap(.05); s.surprises(); s.glance()
                still or s.w.settle(s.front, .6); return s.moved_on(o, s.before)
            still = min(secs, max(CALM * 3 ** min(s.vain, 4), 30 if any(id is None and s.w.now() - at < 30 for id, at in s.opened.values()) else 0))   # a program that was started and has not come up yet shows nothing for longer. VAIN: so often it has seen the still screen by now, and waits on all the same
            try: s.see(o, s.before, still, o.amount)
            except Wrong as e:
                how = getattr(e, 'how', ''); s.looked[o.line] += how == 'other'
                if how in ('other', 'silent') or not how and still < secs: e = Wrong(f'{e}' if how == 'other' else f'{e} ({"" if how else f"nothing has moved for {still:.0f} s. "}If it may need longer, wait again)'); e.early = True; s.vain += how != 'other'
                raise e
            s.vain = 0; return s.moved_on(o, s.before)
        s.vain = 0
        if do == 'open': return s.open(o, a)
        if do == 'key' and o.pressed in (['alt+tab'], ['cmd+tab']):   # to whichever window was used last. The one that is announced is fetched
            s.glance(); m = next((m for m in s.each(o.must) if m.kind == 'window' and not m.no), None); w = s.titled_so(m.text) if m else None
            if not w: raise Wrong(f'{o.pressed[0]} is not pressed, for nobody can tell where it leads to. open "its title" brings a window to the front')
            s.before = s.was(o); a.moved = s.w.now(); s.w.to_front(w); s.home = w; s.w.nap(.05); s.glance(); o.must = [x for x in o.must if x is not m or alike(m.text, w.title)]; s.see(o, s.before); return s.moved_on(o, s.before)   # one that goes by its program does not say so in its title
        if do == 'scroll' and o.on and not o.text: return s.into_sight(o, a)
        s.meant(o); spot, spots, may = None, [], s.MAY.get(do, ())
        with s.spend('finding'):
            if o.on and o.on.others: o.on = s.first(o.on.all, may)
            w = next((w for w in s.windows if plain(w.title) == plain(o.on.name)), None) if do == 'click' and o.on.name and o.on.role in ('', 'window') and not o.on.nth and not o.on.beside else None
            if w and (w is not s.windows[0] or ' - ' in w.title) and not s.near(o.on, may) and not (s.look(o.on.name), s.find(o.on))[1]:   # its title is meant: one clicks there to go on in that window, and nothing is pressed by it. But not when something in the window in front is called that as well, twice or only painted
                s.before = s.was(o); a.moved = s.w.now(); s.w.to_front(w); s.home = w; s.w.nap(.05); s.glance(); o.must = [m for m in o.must if m.kind != 'change']; s.see(o, s.before); return s.moved_on(o, s.before)
            if o.on: spot = s.ready(o.on, may)
            elif do == 'drag': spots = [s.ready(p) for p in o.points]
            else:
                h = s.home; do == 'type' and s.front and o.keys[0][0] == 'text' and s.w.expects(s.front, o.keys[0][1]); s.there()
                if h and s.home.id != h.id and s.home.program != h.program and s.home.owner != h.id and s.loose is not None: raise Wrong(f'the window "{s.home.title[:60]}" of another program has come up, and nothing was typed into it: nobody has seen it yet')   # what was called up blindly, or a chat that has pushed itself in front?
        if do in O.CLICKS and spot.role not in ('field', 'document', 'cell', 'place', 'text'): a.aims = False   # a button above a text leaves the cursor where the person has put it
        if do in ('type', 'key', 'hold') and s.w.touched > max([s.told_at] + [x.moved for x in s.acts[:-1] if x.moved and x.aims]): raise Wrong('the person has used mouse or keyboard meanwhile, the cursor may be somewhere else')
        if spot is not None and not spot.enabled: raise Wrong(f'{o.on} is there, but switched off')
        if do == 'set' and spot.on is (o.text == 'on'): s.before = s.was(o); return s.see(o, s.before)   # nothing to press, but what was announced has to be there all the same
        if do == 'pick': spot = s.of_group(o, spot)
        if do == 'pick' and spot.role not in ('list', 'field', 'button', 'text') and alike(o.text, spot.name) < 2: raise Wrong(f'{o.on} is no list but a {spot.role}: press what you want in it by its own name')
        asked = s.w.waited(); no = s.w.refused(o, spot, spots, f := s.front, lambda: s.w.things(f, False))   # what pays, deletes, sends or grants rights is asked of the person, and only of them
        if no: raise Wrong(no)
        if s.w.waited() > asked and spot is not None and spot.role != 'place':   # they took their time: it may stand somewhere else by now, and their yes was for what stood there then
            then, spot = spot.name, s.ready(o.on, may)
            if do == 'pick': spot = s.of_group(o, spot)
            if plain(spot.name) != plain(then): raise Wrong(f'the person was asked about "{then}", and there stands "{spot.name}" now: look at it again')
        for again in range(2):
            s.w.to_front(s.front); s.home = s.front; s.before = was = s.was(o); a.moved = a.moved or s.w.now(); asked = s.w.waited(); must = o.must
            if do in O.CLICKS: s.w.click(spot, do)
            elif do == 'set': s.w.click(spot, 'click')
            elif do == 'fill': s.secret |= {o.text} if spot.secret and o.text else set(); s.mine += [plain(o.text)] * (len(o.text) > 3); s.w.fill(spot, o.text); o.keys and s.w.keys(o.keys)
            elif do == 'pick': s.w.pick(spot, o.text) if spot.role in ('list', 'field', 'button') or alike(o.text, spot.name) < 2 else s.w.click(spot, 'click')
            elif do == 'type': s.mine += [plain(v) for k, v in o.keys if k == 'text' and len(v) > 3]; s.w.type(o.keys)
            elif do == 'key': s.w.keys(o.keys)
            elif do == 'hold': s.w.hold(o.keys, o.amount or .5)
            elif do == 'scroll': s.w.scroll(spot, o.text, o.amount)
            elif do == 'drag': s.w.drag(spots)
            a.rested = s.w.now(); a.moved = min(a.rested, a.moved + s.w.waited() - asked)   # while a key, a list or a password waited for the person nothing moved
            try:
                with s.spend('checking'): s.see(o, was)
                if again or not s.unsaved(o, was, must): return s.moved_on(o, was)
            except Wrong:
                if again or not s.lost(o, was) and not s.unsaved(o, was, must): raise
            a.again += 1; o.must = must   # nothing at all has come of it: it got lost on its way, and is done once more
    def open(s, o, a):
        """A program, a file, an address, or a window that lies open somewhere, by its whole title. What was opened in this job already is fetched to the front, unless it shows something else by now."""
        s.glance(); s.before = s.was(o); here, at = s.opened.get(plain(o.text), (None, -99)); a.moved = s.w.now(); fresh = False; w = next((w for w in s.windows if plain(w.title) == plain(o.text)), None) or here and next((w for w in s.windows if w.id == here and not (re.search(r'[/\\]|\w\.\w', o.text) and all(m.kind == 'open' for m in o.must) and s.shows.get(plain(o.text), w.title) != w.title)), None)   # an address or a file whose window is called otherwise by now, and nothing was announced that would tell
        if w: s.w.to_front(w)
        elif here or a.moved - at > 30:
            try: s.start(o.text); fresh = True
            except Wrong as e:   # it is no program: the window that shows it is meant, or the one file of that name where this job has to do with files
                if 'no program called' not in str(e): raise
                if w := s.titled_so(o.text): s.w.to_front(w)
                elif len(its := s.w.found(o.text)) == 1: s.start(its[0]); fresh = True
                elif its: raise Wrong(f'{len(its)} files are called so: ' + ', '.join(its[:5]) + '. Say which')
                else: raise
        try: s.see(o, s.before)
        except Wrong:
            if fresh or not here and not re.search(r'[/\\]|\w\.\w', o.text): raise
            s.start(o.text); s.see(o, s.before)
        came = w or s.front and (s.front.id != s.before['front'] or s.front.title != s.before['titles'].get(s.front.id)) or any(m.kind != 'open' for m in o.must)   # else it is still on its way, and what lies in front is what lay there before
        s.home = s.front; s.loose = s.before['windows'] if o.open else None; s.opened[plain(o.text)] = s.front.id if came and s.front else None, s.w.now(); s.shows[plain(o.text)] = s.front and s.front.title
    def titled_so(s, name):
        """The one window that lies open and has these words in its title, else the one of the program that is called so. None: there is none."""
        its = [w for w in s.windows if w.kind != 'note' and alike(name, w.title)] or [w for w in s.windows if w.kind != 'note' and alike(name, w.program)]
        if len(its) > 1: raise Wrong(f'{len(its)} windows are called so: ' + ', '.join(f'"{flat(w.title)[:80]}"' for w in its[:5]) + '. Say the whole title')
        return its[0] if its else None
    def paged(s):
        """The address that was opened right before this. '': the last thing done was something else."""
        a = next((x for x in reversed(s.acts) if x.ended), None); m = a and re.match(r'open "(\w+://[^"]+)"', a.order); return plain(m[1]) if m else ''
    def arrived(s):
        """A page that was just opened is waited for, as it was told: until something is drawn in it and has come to rest."""
        t0 = s.w.now(); quiet = s.quiet(); s.reached = s.acts[-1]
        while s.front and s.w.bare(s.front) and quiet() < 2 * LEAST and s.w.now() - t0 < STILL: s.w.nap(.05); s.glance()
        s.w.settle(s.front, .6)
    def start(s, what):
        had = {w.id: w.title for w in s.windows}; s.opened[plain(what)] = None, s.w.now()
        with s.spend('opening'):
            try: s.w.open(what)
            except Wrong: s.opened.pop(plain(what), None); raise   # then nothing is on its way
        s.glance(); s.opened[plain(what)] = s.front and had.get(s.front.id) != s.front.title and s.front.id or None, s.w.now()   # a new window, or one that shows something new by now. None: still on its way, and nobody starts it twice
    def lost(s, o, was):
        """May it be done once more? Only what does no harm when it comes twice, scrolling and most shortcuts, and only when nothing at all has changed. Never a click or a text: a server that answers after two seconds shows nothing in the first one."""
        return (o.do == 'scroll' or o.do == 'key' and s.w.twice(o.pressed)) and s.front is not None and s.w.settled(s.front) and [w.id for w in s.windows] == was['windows'] and not s.w.changed(s.front, was['look'])
    def unsaved(s, o, was, must):
        """A shortcut was to write a file. The file is not there, and nothing else has come either: the key got lost, for a program that plays an animation lets every key fall. When all has come to rest it is pressed once more: saving twice does no harm. MUST: what was announced."""
        may = [q for m in must for q in m.all if q.kind != 'open' and not q.no]
        if o.do != 'key' or not any(q.kind == 'file' for q in may) or not s.w.twice(o.pressed): return False
        still = s.quiet(True); end = s.w.now() + 3 * LEAST
        while s.w.now() < end:
            s.glance()
            if s.front is None or [w.id for w in s.windows] != was['windows'] or s.just_saved() or any(s.holds(q, was) for q in may): return False
            if still() > LEAST: return True   # one that is still at work may just be writing it
            s.w.nap(.05)
        return False
    def into_sight(s, o, a):
        """Scrolls until the thing is to be seen."""
        s.there(); s.before = s.was(o); way = 'down'; turned = same = 0; at = set()
        for n in range(60):
            s.look(); x = s.one(o.on)
            if x is None and not n and o.on.name and s.w.reveal(s.front, o.on.name):   # its program knows it, and has brought it into sight by itself. Where it lies now is told a moment later
                a.moved = a.moved or s.w.now(); end = s.w.now() + LEAST; s.w.settle(s.front, .2)
                while (x := (s.look(), s.one(o.on))[1]) is None and s.w.now() < end: s.w.nap(.05)
            if x is None: s.look(o.on.name or True); x = s.one(o.on)   # what is only painted has to be read each time, or the wheel goes past it
            if x is not None: return s.see(o, s.before) if o.must else None
            was, at = at, {(t.name, *t.box[:2]) for t in s.things}; same = same + 1 if len(at ^ was) < 3 else 0   # so often in a row the wheel has moved nothing that can be read. One text may be another one: a clock
            a.moved = a.moved or s.w.now(); was = s.w.glimpse(s.front)
            s.w.nap(0); s.w.to_front(s.front); s.home = s.front; s.w.scroll(None, way, 6); s.w.settle(s.front, .2)
            if same > 4 or not s.w.changed(s.front, was):   # the end is reached, also where a clock or an advertisement goes on: once in the other direction, for it may have stood further up
                turned += 1; way = 'up'; same = 0
                if turned > 1: break
        raise Wrong(f'there is no {o.on}, however far one scrolls')
    def was_there(s, m, was):
        """For done: did it stand there after the last movement, in a message that has gone by itself since? What the job has brought about was to be seen then, and that proves it as well."""
        if m.kind == 'any': return any(s.was_there(q, was) for q in m.ways)
        if m.no or m.kind not in ('words', 'value', 'on', 'off'): return False
        last = max((a.rested or a.moved for a in s.acts if a.moved), default=0); now = s.things
        try:
            for at, s.things, _ in s.passed:
                if at >= last and s.holds(m, was): return True
            return False
        finally: s.things = now
    def behind(s, left, was, words):
        """Does all this stand in the window of the work, while another one that was open before lies on it? One that is new, or hangs on it, is news and has to be told."""
        f, h, things = s.front, s.base(), s.things
        if not f or not h or h.id in (f.id, f.owner) or f.kind == 'dialog' or f.id not in was['windows'] or any(m.no or m.kind in s.CHEAP for m in left): return False
        s.front = h; s.things = s.w.things(h, words or True, [] if s.w.slow(h) else None); s.number(s.things, h)
        if all(s.holds(m, was) for m in left): s.w.to_front(h); return True
        s.front, s.things = f, things; return False
    @staticmethod
    def each(musts): return [q for m in musts for q in m.all]   # also those of which one is enough
    @staticmethod
    def musts(o):
        """What has to be there after an order: what was announced, and a box that was to be ticked or not has to be so."""
        return [m for m in o.must if m.kind != 'open'] + ([O.Must(o.text, on=o.on)] if o.do == 'set' else [O.Must('on', on=o.to)] if o.to else [])
    def goes_on(s):
        """Has the next order been written already, and does it find its way by itself? Then nobody looks at what came of this one, and it is enough that the window has come to rest for a moment. An order for a place in the picture needs the picture that was meant."""
        if not s.queue and s.mind.more: s.wait(0)
        o = s.queue[0] if s.queue else None; return o is not None and o.do not in (*ENDS, 'look', 'read', 'react') and not any(q.at for t in (o.on, *o.points) if t for q in t.all)
    def types_on(s, o):
        """Keys that only mark something or move the cursor, and the next keys are written already: they go into the same queue, and nobody has to see what came of the first ones. Not when the next one is to change something: that must not be what these have changed."""
        if any(m.kind != 'stir' for m in o.must) or not o.pressed or not all(MARKS.fullmatch(k) for k in o.pressed): return False
        if not s.queue and s.mind.more: s.wait(0)
        n = s.queue[0] if s.queue else None; return n is not None and (n.do == 'type' or n.do == 'key' and all(m.kind in ('stir', 'open') for m in n.must))
    def see(s, o, was, least=LEAST, most=0):
        """Until everything is there that was announced, or it is clear that it does not come. LEAST: so long nothing at all may happen. MOST: so long it may take at least while its program is at work."""
        t0 = s.w.now(); must = left = s.musts(o); quiet = s.quiet(); told = read = peek = back = glance = -9; called = set(); ran = None, 0; did = None, 0; most = max(MOST, least + 5, most); first, new = s.w.looked(s.front) if o.do == 'wait' and s.front else None, 0   # NEW: since then most of the window is another picture than when the waiting began. TOLD, READ: when the window was asked last, and when its picture was read. BACK: the same of the one behind it
        page = plain(o.text) if o.do == 'open' and '://' in o.text else s.paged() if o.do == 'wait' else ''; came = lambda: page and s.opened.get(page, (None,))[0]   # the window in which an address was opened by this order or right before it
        mine = lambda w, m: (not s.front or w.program != s.front.program) if o.do == 'done' else w.id not in s.old or came() in ('', None, w.id) if o.do in ('wait', 'open') else not alike(m.text, was['titles'].get(w.id)) or s.home and w.id in (s.home.id, s.home.owner)   # one that was called that before the order is the person's. And for done none of the same program, for what lies in front of it may be a question
        if o.open and not must: s.w.settle(s.front, .2 if o.do == 'hold' else .6, s.goes_on); s.queue or s.mind.busy or s.mind.more or s.look()   # what a key does shows while it is down. And when it goes on at once nobody needs to read it all
        while must:
            if s.types_on(o): return s.w.let_in()
            still = quiet(); now = s.w.now(); gone, since = now - t0, quiet.news; pause = max(.25, min(gone / 4, gone / 20 + 3 * s.w.cost.get(s.front and s.front.id, 0)))   # SINCE then there was nothing new: what was read later than that need not be read again. PAUSE: to tell all that is in it is work for a program, and the longer it takes already the less a moment counts
            sought = [f'{m.text} {m.on.name if m.on else ""}' for m in s.each(left) if m.kind in ('words', 'value')]
            slow = s.w.slow(s.front) and all(m.kind == 'words' for m in left); dear = s.dear()
            if slow and still > .1 and now - peek > .4 and peek < since + .15:   # it takes long to tell what is in it: its picture is read first, and again when it is another one. What is to be gone must not stand there, and the program must not know it
                peek = now; there = s.w.things(s.front, ' '.join(sought), []); left = [m for m in left if any(alike(m.text, x.name) for x in there) == m.no or m.no and was['front'] in [w.id for w in s.windows] and s.w.quick(s.front, m.text) != []]   # with a window that has closed everything has gone that stood in it
                if not left: break
            rest = .6 * least if gone < 3 and s.heavy(must) else 0   # and all of it is only asked when that does not help
            words = ' '.join(sought) if sought and still >= rest and now - read > .15 + pause and read < since + .15 and (still > .15 and gone > .3 and (not dear or still > LEAST and told > since) or still > .1 and told > 0 and s.drawn() or now - max(read, t0) > (3 * s.w.eyeing(s.front) if dear else 1)) else ''   # what the program does not tell is read off its picture: when it has come to rest, at once when it tells hardly anything, once a second where nothing ever rests
            full = words or still >= rest and now - told > pause and told < since + .3 and (still > .12 or gone > .8)   # and while something is just coming up its window is not asked either
            if sought and glance < since and (words or still > .15 and gone > .3 and told > since) and s.w.eyeing(s.front) > .5 and all(m.kind in ('words', 'value') for m in left) and not any(m.no and m.kind == 'words' for m in s.each(must)):   # GLANCE: it takes seconds to read all of its picture, and what an order has brought about stands where the window looks different now. That something is gone is only known when all of it was read
                glance = s.w.now()
                if s.fresh_words(' '.join(sought)) and not [m for m in left if not s.holds(m, was)]: break
            left = s.missing(must, was, full, words, peek > 0); left = [m for m in left if not s.was_there(m, was)] if o.do == 'done' else left; told = s.w.now() if full else told; read = told if words else read   # where it takes long to ask, its picture comes first
            if words and s.front and s.only_drawn(must): s.drew.add(s.front.id)
            if o.do == 'open' and s.front and not s.w.barred(s.front) and (s.front.id not in was['windows'] or s.opened.get(plain(o.text), (0,))[0] == s.front.id): left = [m for m in left if not (m.kind == 'window' and not m.no and loosely(m.text, s.front.title, s.front.program))]   # its window is there, and only writes its name in another way
            if still > LEAST and not s.w.barred(s.front): left = [m for m in left if not (m.kind == 'window' and not m.no and s.front and any(id == s.front.id and alike(m.text, what) for what, (id, _) in s.opened.items()))]   # what was opened under this name is there, and called otherwise: by the folder it shows, by its document. Not with a question over it that has switched it off: an error, most often
            if o.do == 'wait' and s.front and came() == s.front.id and (still > .3 or gone > LEAST) and any(m.kind == 'window' and not m.no for m in left) and not s.w.bare(s.front): must = [m for m in must if m.kind != 'window' or m.no]; continue   # nobody can know beforehand what a page is called, nor in which browser it opens. It was the one that happened to stand open, and the page came in another
            if not left and still < .4 and gone < LEAST and (may := [[q for q in m.ways if q.kind != 'open'] for m in must if m.kind == 'any' and any(q.kind == 'open' for q in m.ways)]):   # "or ?": a moment for what it has named before that
                if still > .12 and told < since + .1 and any(q.kind not in s.CHEAP for ways in may for q in ways): s.look(); told = s.w.now()
                if not all(any(s.holds(q, was) for q in ways) for ways in may): s.surprises(must); s.w.nap(.03); continue
            if not left or (still > .35 * least or gone > 2 * least) and all(m.kind == 'stir' for m in left): break   # nothing was announced and nothing came of it: a cursor that was at the beginning already. What needs it will tell
            s.surprises(must)
            if still > .3 and (hid := next((n for m in s.each(left) if not m.no and m.kind not in s.CHEAP and (n := m.text if m.kind == 'words' else m.on.name) and n not in called), None)):   # it may be there, only out of sight: further down, or above when one has scrolled
                called.add(hid)
                if s.w.reveal(s.front, hid): told = -9; continue
            if still > .3 and (m := next((m for m in s.each(left) if m.kind == 'window' and not m.no), None)) and (w := next((w for w in s.windows if alike(m.text, w.title) and w.kind != 'note' and w.id not in called and mine(w, m)), None)):
                called.add(w.id); s.w.to_front(w); continue   # it is there, but behind another one. Called once: when a question of its own stays in front of it, that has to be told
            if still > .3 and now - back > 1:
                back = now
                if s.behind(left, was, ' '.join(sought)): break
            new = (new or now) if first is not None and s.front and s.front.id == was['front'] and s.w.another(s.front, first, True) else 0; other = new and now - new > 2 * LEAST and read > new + .3 and s.looked[o.line] < 3 and all(m.kind == 'words' and not m.no for m in left) and (s.w.blind(s.front, s.things) or s.w.another(s.front, first))   # another screen has come, and says something else: the model knows better what to do with it than to wait on. The title page of a game stood there for six seconds with "press any key" while it was waited for the word "Start". LOOKED: when it has seen three of them and waits on all the same, it is left alone
            runs = all(m.kind in ('words', 'file') for m in s.each(left)) and s.w.running(s.front); ran = (s.front.id, now) if runs else ran; ended = not runs and s.front and s.front.id == ran[0]   # RAN: when a command was at work in this terminal last. It may say nothing for long, but when it has ended nothing comes any more
            did = (since, runs) if runs and did[0] != since else did; idle = bool(runs) and abs(runs - did[1]) < .05   # DID: how much it had done when it last said something. Less than nothing: nobody can tell whether it is at work or asks for something
            over = now - since > (((CALM if runs < 0 else IDLE) if idle else SILENT) * 3 ** min(s.vain, 3) if o.do == 'wait' and o.amount > STILL else STILL) if runs else still > min(least, 2.5 * LEAST) and now - ran[1] > LEAST if ended else still > least
            stays = o.do != 'wait' and not runs and now - quiet.seen > (STILL if all(m.no and m.kind == 'words' for m in left) else 2 * STILL)   # its program is at work without a pause, but nothing comes of it
            if (over or gone > most or stays or other and not runs) and told > 0:   # before it is called wrong everything is read once more: only what is truly missing is told
                s.look(' '.join(sought)); left = [m for m in left if not s.holds(m, was)]   # its picture as well: when it was read last something else was still missing, or it was not there yet
                again = ' '.join(sought) if left and s.front else ''   # and once more, enlarged differently: a small word in a table. Where that takes seconds the model is asked meanwhile (found)
                if again and not (s.w.eyeing(s.front) > .5 and s.may_come(o)): s.things += s.w.written(s.front, s.things, again, True); s.number(s.things, s.front); left = [m for m in left if not s.holds(m, was)]; again = ''
                if not left or s.behind(left, was, ' '.join(sought)): break
                how = 'work' if gone > most else 'other' if other and not over else 'silent' if runs else 'ended' if ended else 'stays' if stays and not over else ''
                e = Wrong('not there: ' + ', '.join(str(m) + (' (an older one is there, and nothing has been written into it)' if m.kind == 'file' and not m.no and s.w.file(m.text) is not None else '') for m in left) + {'work': f', and the program is still at work after {gone:.0f} s', 'other': ', but another screen has come', 'silent': f', and the command is still at work, but has written nothing for {now - since:.0f} s{" and has not worked either: it may be waiting for something that does not come" if idle and now - since > STILL else ""}', 'ended': ', and the command has ended', 'stays': f'. The program is at work, but nothing new has been drawn for {now - quiet.seen:.0f} s'}.get(how, '')); e.how = how; e.again = again; raise e
            s.w.nap(.03)
        o.must = [next((q for q in m.ways if s.holds(q, was)), m) if m.kind == 'any' else m for m in o.must]   # from here on it is known which of them it was
        if o.do != 'type' or not o.text.strip() or any(m.kind not in ('change', 'stir') for m in must) or not s.front or s.front.id != was['front']: return   # what was announced has come, or return has closed the window: the text itself need not be read any more
        there = lambda: s.w.typed(s.front, [v for k, v in o.keys if k == 'text' and v.strip()], was['look'])
        if (why := there()) and not s.w.settled(s.front):   # it is at work, and takes what was typed when it is done. When it stands there already nobody waits for that
            while not s.w.settled(s.front) and s.w.now() - t0 < MOST: s.w.nap(.05)
            why = there()
        if why: raise Wrong(why)

    # ---- what nobody has ordered
    def surprises(s, expected=()):
        """Windows that nobody has asked for are dealt with on the spot, by rules that hold for every program. What the rules cannot decide the model gets to see."""
        for said in s.w.surprises(s.each(expected)): s.went.append(said); s.cleared = s.w.now()

    # ---- what goes quicker than the model can think
    SIZE = re.compile(r'^# in a window of (\d+) x (\d+)\n', re.M)
    def sized(s, text):
        """The places in a program that is known from an earlier job belong to a window of the size it had then: it gets that again. True: it had another one."""
        m = s.SIZE.match(text); return bool(m) and s.w.fit(s.front, (int(m[1]), int(m[2]))) and bool(s.glance())
    def quick(s, first):
        """Runs a small program of the model on every new picture, tells it now and then what came of it, and puts the better one in its place without a pause. What it has written behind the program waits until that has ended."""
        a = Act('react', s.w.now()); s.acts.append(a); s.there(); s.w.to_front(s.front); s.sized(first); w = s.home = s.front; eyes = R.Eyes(s.w.grain(w)); said, heard = [], []; block = old = last = p = None; told = then = fine = False; bad = odd = ''; beats = 0; held = 0; t0 = came = born = s.w.now(); due = t0 + ROUND; quiet = shown = glanced = 0; heeded = ''; face = None; stirred, stood = t0, False; lame = None, 0; calm = 1; hits = s.w.hits; lasted = None   # LASTED: the last program that played for a while. LAME: a program that goes wrong in every picture, and since when. CALM: as long as all goes well it is asked more and more seldom
        def make(text, last=None): q = R.Program(text, s.w.words(w, eyes, said.append), last); q.size = w.box[2:]; return q
        try:
            p = make(first, s.ran); a.moved = born = s.w.now()   # one that begins later in the job knows the helpers of the one before as well
            while not heard:
                try: pic, t = s.w.frame(w, last)
                except Given as e: s.limit += e.secs; due += e.secs; quiet += e.secs; stirred = s.w.now(); born += e.secs; held += e.secs; last = None; said.append(f'(the person had the game for {e.secs:.0f} s)'); continue   # it was only held up: it goes on by itself, and nobody has to be asked how
                now = s.w.now()
                if pic is not None: last, came = t, now; beats += 1
                elif last is not None and now - came > .25: pic, t = eyes.now, last + now - came   # the picture stands still, but time goes on: a title page, a move that led nowhere. It may be the program that has to do something before the next one comes
                if pic is not None:
                    eyes.take(pic, t)
                    try: p.step(s.w.words(w, eyes, said.append)); lame = None, 0
                    except R.Halt as e: s.went.append(f'(The program ended by itself after {now - t0:.0f} s: {e})'); break
                    except R.Unclear as e:   # a new one that goes wrong gives its place back
                        lame = lame if lame[0] is p else (p, now)
                        if isinstance(e, R.Missing) and now - lame[1] < LEAST: bad = f'WRONG in some pictures, they were left out: {e}\n'   # between two balls there is no ball: for that no game is broken off
                        elif old is None: raise
                        else: p, old, bad, due, hits = old, None, f'WRONG: the new program went wrong, the one before it goes on. {e}\n', 0, -1; eyes.looked.clear()   # of the one that goes on nothing is known since then
                busy = s.mind.busy   # asked before its lines are taken: when it has ended by then all of them are here. Else the last ones would be thrown away with the next question
                while not heard and (x := s.mind.next(0)) is not None:
                    kind, what = x; s.asked = None   # it has begun to write (wait)
                    if kind == 'stop': raise Stop(what)
                    if kind == 'line' and block is None and s.block is None and (m := ALONE_FOR.match(O.bare(what).strip(' `:.').casefold())): secs = min(3600, float(m[1]) * (60 if (m[2] or 's')[0] == 'm' else 1)); quiet = now + secs; due = max(due, quiet); s.limit += secs; fine = True; continue   # it is left to itself for so long, and the job may take that much longer
                    if not told: s.take(what) if kind == 'line' else s.block is not None and s.take('end')   # written in one go with this program: it waits until that has ended
                    elif block is not None and (kind == 'end' or what.strip() == 'end' or what.rstrip() == 'go on'):   # the last line may have been forgotten
                        try: old, p = p, make('\n'.join(block), p); lasted = old if now - born > 8 else lasted; p.after(old); said.clear(); eyes.looked.clear(); born, hits, quiet = now, s.w.hits, 0
                        except R.Unclear as e: bad, due = f'WRONG: the new program cannot be used, the one before it goes on. {e}\n', 0
                        block = None; then = True
                    elif kind == 'end': pass
                    elif (word := O.bare(what).strip(' `:.').casefold()) == 'react': block = []; calm = 1; fine = True
                    elif block is not None: block.append(what)
                    elif word == 'react known' and s.ways and s.ways.program:
                        if s.sized(s.ways.program): w = s.home = s.front; eyes = R.Eyes(s.w.grain(w)); last = None
                        old, p = p, make(s.ways.program); lasted = old if now - born > 8 else lasted; said.clear(); eyes.looked.clear(); born, hits = now, s.w.hits; calm = 1; then = fine = True
                    elif word == 'go on': calm = min(calm * 1.5, 4); fine = True
                    elif (word.split() or [''])[0].rstrip(':') in O.VERBS:
                        if then: told = False; s.queue.clear(); s.take(what)   # it stands behind a better program: that comes first
                        else: heard.append(what)   # another order: that ends it
                    else: odd = f'WRONG: "{what[:80]}" is no order. The program goes on.\n'   # a remark, the marks around its lines
                    if kind == 'end': bad, odd, fine = bad or ('' if fine else odd), '', False   # beside an order that was understood it does no harm: to ask again for it only costs time
                    if kind == 'end' and not bad: due = max(now + ROUND * calm, quiet)
                if quiet > now and now - glanced > 1 and beats:
                    glanced = now; look = eyes.now[::max(1, eyes.now.shape[1] // 160), ::max(1, eyes.now.shape[1] // 160)].astype(int)
                    if face is None or face.shape != look.shape or abs(look - face).max() > 24: face, stirred, stood = look, now, False
                stuck = quiet > now and not stood and now - stirred > MOTIONLESS
                if not busy and not heard and beats and (now > due or stuck or not told and first == (s.ways and s.ways.program) and now - born > 1.5 and s.w.hits == hits and not s.w.down()):   # a remembered program that presses nothing was made for another moment, or for other colours
                    none = [str(c) for c, had in eyes.looked.items() if not had]; eyes.looked.clear()
                    stood = stood or stuck; s.tell(bad + (f'Nothing has moved in it for {now - stirred:.0f} s. ' if stuck else '') + f'It has run for {now - t0 - held:.0f} s, {beats / max(now - t0 - held, .1):.0f} pictures a second.' + ('' if s.w.hits > hits or s.w.down() else ' It has pressed nothing.') + (f' Of {", ".join(none[:6])} there was nothing to be found.' if none else '') + (' It said: ' + ' | '.join(map(str, said[-12:])) if said else '') + '\nHere is how it looks now. A better program, go on, or another order (that ends it).' + ('\nWaiting until it has ended: ' + ' / '.join(o.line for o in s.queue) if s.queue else '') + (f'\n{more}' if (more := s.w.offer(w)) else ''), s.w.film(w)); told, then = True, False; said.clear(); bad = ''; due = now + ROUND; hits = s.w.hits
                if said and str(said[-1]) != heeded and now - shown > 15: shown, heeded = now, str(said[-1]); s.say(f'{now - s.t0:6.1f}  it says: {s.hush(flat(heeded))[:160]}')   # for whoever follows the job: a long one says nothing else
                if now - s.t0 > s.limit: raise Stop(f'not done after {s.limit:.0f} s')
        except R.Unclear as e: a.ok = False; a.why = f'the program: {e}'; raise Wrong(a.why)
        except Wrong as e: raise Wrong(f'{e}. One of the keys may have ended it. Open it again and go on, unless the job is done') if 'window is gone' in str(e) else e
        finally:
            s.ran = p or s.ran; s.w.let_go(False); s.out.beats += beats; a.ended = s.w.now(); a.ok = a.ok is None; said and s.went.append('(It said: ' + ' | '.join(map(str, said[-12:])) + ')')
            if beats: s.out.played.append((t0, a.ended))   # one that could not be read has moved nothing
            lasted = p if a.ended - born > 8 else lasted   # a better one that has only just begun when the game is lost has shown nothing yet
            if lasted: s.places.append(s.w.place_of(w)); s.good.append(s.hush('react\n# in a window of {:.0f} x {:.0f}\n'.format(*lasted.size) + s.SIZE.sub('', lasted.whole) + '\nend'))   # the next time it can begin with that
        if heard: s.queue.clear()
        for l in heard: s.take(l)

    # ---- the talk with the model
    def tell(s, text, picture=None):
        s.out.turns += 1; s.miss = s.second = s.block = s.wrote = s.part = s.aside = None; s.told_at = s.w.now(); s.then = {w.id for w in s.windows}; s.mind.say(text, picture); s.asked = s.w.now(), 0, s.front and s.front.id, s.itself(); s.saw = s.w.mark(s.front); s.sight = s.w.looked(s.front)
        if s.front: len(s.faces) > 50 and s.faces.clear(); s.faces[s.front.id] = s.w.glimpse(s.front)   # how each window looked when the model saw it last
    def just_saved(s):
        """Has the last movement written a file, the one that the window in front shows or one that the job names?"""
        at = max((a.moved for a in s.acts if a.moved), default=None); return at is not None and any(t > at - .05 for t in s.w.saves(s.front, s.had).values())
    def saved(s):
        """Which files have been written since the model was told last, and after which order. Else it looks for signs of that on the screen."""
        its = {p: t for p, t in s.w.saves(s.front, s.had).items() if t > s.stored.get(p, -9) + .01}; s.stored.update(its); after = lambda t: next((f', after {s.brief(a)}' for a in reversed(s.acts) if a.moved and a.moved <= t + .05), ''); return 'SAVED: ' + '; '.join(f'"{p}" has been written{after(t)}' for p, t in its.items()) if its else ''
    def brief(s, a): t = a.order.split(' =>')[0]; return t if len(t) < 90 else t[:80] + '..'
    def itself(s): return {t.number for t in s.things if not t.read}   # what the program tells. The words off its picture are not read each time, and never quite the same way
    def news(s, head):
        s.glance()
        try: s.at_home()   # before it is read, or the model is told what stands in the window of somebody else
        except Wrong: pass   # it has gone: the model sees what is there instead
        short = bool(s.front) and s.w.cost.get(s.front.id, 0) > .3 and not s.fresh(s.lately(1.5))
        if short: had = s.things, s.front.id; s.look(secs=1.2); short = s.w.cut and bool(s.front); s.see_it = s.see_it or short   # one that takes long to tell what is in it, and is at work besides: seconds would go by, and its picture is there at once
        else: s.again()
        if short: s.things = had[0] if had[1] == s.front.id else []; s.late = None; s.known = None, None, -9
        s.late and s.later(); s.home = s.front or s.home; s.late_one = s.loose if s.loose is not None and s.front and s.front.id in s.loose else None; s.loose = None   # what it writes now is meant for the window that it is shown. LATE_ONE: but the one that the last order has called up may still be on its way
        if s.front and not short and sum(1 for t in s.things if t.name) < 4: s.look(True)
        s.w.complete(s.things); blind = bool(s.front) and s.w.blind(s.front, s.things); text = '\n'.join(x for x in [head, *map(flat, s.went), s.saved(), 'SCREEN', s.screen() if not short else f'In front: "{flat(s.front.title)}" [{s.front.program}], at work. It cannot tell just now what is in it: go by the picture, with the words that stand there or with places.'] if x); s.went = []; part = s.see_it if isinstance(s.see_it, tuple) else None
        pic = s.w.picture(s.front, part) if part and s.front else (s.w.film if s.tried else s.w.picture)(s.front) if s.front and (blind or s.see_it) else None; s.lively, s.see_it, s.tried = s.tried, False, False
        if pic and part: a, b = s.w.spoken(s.front, *part[:2]), s.w.spoken(s.front, part[0] + part[2], part[1] + part[3]); text += f'\nThe picture shows a part of this window, enlarged. Its corner at the top left is {a[0]},{a[1]}, the one at the bottom right {b[0]},{b[1]}.'
        elif pic: text += '\nThe picture shows this window. Places in it are X,Y.' + (' The second one shows the last seconds, with the keys below.' if isinstance(pic, list) and len(pic) > 1 else '')
        if pic and s.lively and (more := s.w.obeys(s.front)): text += '\n' + more
        if s.front and (more := s.w.offer(s.front, blind)): text += '\n' + more
        return text, pic
    def text(s, o):
        """The whole text of a document, a page or a field, piece by piece. Every line has a sign in front: it was written by others."""
        if o.text != 'more':
            s.there(); spot = s.ready(o.on) if o.on else None; t = s.w.text(s.front, spot); out = s.w.source
            s.reading = '\n'.join([f'{i}: {l}' for i, l in enumerate(t.splitlines(), 1) if l.strip()] if out else s.rows(t)), 0; s.told_of = f', out of the file {out} as it was last saved, for the program does not tell what it shows. Before each line stands its number' * bool(out)
        elif s.long: s.reading = '\n'.join(s.rows(s.w.text(s.front, s.long))), AT_ONCE   # its beginning was told without being asked for
        s.long = None
        t, at = s.reading; s.reading = t, at + PIECE; piece = '\n'.join('| ' + l for l in t[at:at + PIECE].splitlines())
        return f'The text{f" of {o.on}" if o.on else ""}, {len(t)} signs' + (f', from sign {at} on' if at else s.told_of) + f':\n{piece}' + ('\n(read more: the next part)' if at + PIECE < len(t) else '') if t else 'There is no text that could be read. Here is its picture.'
    def more_comes(s):
        """Do other orders stand behind this one, written in one go? The end of an answer comes a hundredth of a second after its last line: whoever is not at the end by then is still writing."""
        return (bool(s.queue) or s.wait(.06) is not False) and not (s.queue and s.queue[0].do in ENDS)
    def keep(s, o):
        """A look or a read in the middle of other orders. They go on, and what it has shown is told with all the rest: each of several windows that were to be looked at was a question of its own."""
        s.w.unseen = True   # what cannot be taken back does not go on (Unseen)
        if o.do == 'read': said = s.text(o); s.kept.append((f'"{flat(s.front.title)}": ' * bool(s.front) + said.replace('(read more: the next part)', '(there is more of it)'), None if s.reading[0] else s.w.picture(s.front))); return
        s.there(); s.w.settle(s.front, .3); part = s.w.around(s.front, s.ready(o.on)) if o.on else None; s.kept.append((f'"{flat(s.front.title)}"' + (', a part of it, enlarged' if part else ''), s.w.picture(s.front, part) if part else s.w.picture(s.front)))
    def talk(s, head, screen=True):
        """Something is there that the model has to know. What waits is told along, and what it wanted to see on the way. SCREEN False: without what is to be seen, which may take long to tell and is not what it wants now."""
        text, pic = s.news(head) if screen else (head + (f'\nIn front: "{flat(s.front.title)}"' if s.front else ''), None)
        if s.kept:
            pics = [p for _, p in s.kept if p]; n = iter(range(1, 99)); text = text.replace('\nThe picture shows', '\nThe last picture shows') + '\nON THE WAY you wanted to see, in this order:\n' + '\n'.join(f'Picture {next(n)}: {what}' if p else what for what, p in s.kept); pic = pics + ([pic] if isinstance(pic, bytes) else list(pic or [])); s.kept, s.w.unseen = [], False
        s.tell(text + ('\nON HOLD: ' + '\n'.join(o.line for o in s.held[:30]) if s.held else ''), pic); s.asked = s.asked if screen else (*s.asked[:3], None)
    def begin(s):
        s.glance(); s.old = {w.id for w in s.windows}; s.had = {p: s.w.file(p) for p in FILES.findall(s.job)}; first = s.w.named(s.job); known = s.ways.known(s.job, [s.w.place_of(s.front)] if s.front and not first else []) if s.ways else ''
        s.front, s.things = (s.front, []) if first else s.w.start(s.windows); s.home = s.front; s.passed.append((s.w.now(), s.things, s.front and s.front.id)); s.number(s.things, s.front) if s.front else None; head = '\n'.join(x for x in (f'JOB: {s.job}', f'({ALONE})' if s.w.unasked() else '', known, f'(Being opened at this moment: "{first}"' + (', in the usual browser, whichever that is. You need not open it, nor wait for it: what you write is carried out when it is there.)' if '://' in first else '. You need not open it.)') if first else '', 'SCREEN', s.screen()) if x)
        blind = s.front and not first and s.w.blind(s.front, s.things); s.tell(head, s.w.picture(s.front) if blind else None)
        if first:   # what the job calls by its name is opened while the model still thinks
            a = Act(f'open "{first}"', s.w.now(), s.w.now()); s.acts.append(a); s.loose = list(s.old)
            try: s.start(first); a.ok = True; s.home = s.front if s.front and s.front.id not in s.old else s.home
            except Wrong as e: a.ok = False; a.why = str(e); s.went.append(f'("{first}" could not be opened: {e})'); s.home = Window(None, first); s.loose = None   # what is being written at this moment is meant for that one, and for no other
            a.ended = s.w.now()
            if a.ok: s.asked = *s.asked[:2], s.front and s.front.id, None   # it was told that this window comes: that is no news, and no reason to begin to think anew
    def take(s, line):
        """One line of the model goes into the queue."""
        if s.block is not None:
            if line.strip() == 'end' or line.rstrip() == 'go on': s.queue.append(O.Order('react', 'react', text='\n'.join(s.block))); s.block = None
            else: s.block.append(line)
            return
        if s.part is not None: line, s.part = f'{s.part}\n{line}', None
        elif O.NOTHING.match(line): return
        try: o = O.read(line)
        except O.Remark: s.aside = line.strip(); return   # what stands beside it is carried out: to ask again only costs time
        except O.Unclear as e:
            if 'without an end' in str(e) and re.match(r'(done|stop|ask)\b', line) and line.count('\n') < 60: s.part = line; return   # an answer of several lines goes on in the next one
            o = O.Order('unclear', line.strip(), text=str(e))
        s.wrote = o
        if o.do == 'fill' and o.text and W.SECRET.search(o.on.name): s.secret.add(o.text)   # known by its name, also when the field is never found
        if o.do == 'react' and o.text.strip(' .').lower() == 'known' and s.ways and s.ways.program: s.queue.append(O.Order('react', 'react', text=s.ways.program))
        elif o.do == 'react': s.block = []
        elif o.do == 'go': s.queue.extend(s.held); s.held = []
        elif o.do != 'end': s.queue.append(o)
    def next(s):
        """The next order. None when the model has stopped writing and nothing is left to do."""
        if not s.queue:
            with s.spend('thinking'):
                if not s.wait(): return None
        return s.queue.popleft()
    def wait(s, secs=None):
        """Until there is something to do. False: the model has stopped writing. None: nothing has come for SECS."""
        end = s.w.now() + (secs or 0)
        while not s.queue:
            busy = s.mind.busy; x = s.mind.next(.02)
            if x and x[0] == 'stop': raise Stop(x[1])
            if s.second and s.found(bool(x)): continue
            if x is None:
                if s.w.now() - s.t0 > s.limit: raise Stop(f'not done after {s.limit:.0f} s')
                if not busy: return False   # nobody is writing any more: the end of it was heard while a program ran
                if secs is not None and s.w.now() >= end: return None
                s.w.nap(0)
                if s.asked and s.w.now() - s.asked[0] > .35: s.other()
                continue
            kind, what = x; s.asked = None   # it has begun to write: from here on every order is checked by itself
            if kind == 'line': s.take(what); continue
            if s.block is not None: s.take('end')   # a program whose last line was forgotten is a whole one all the same
            if s.part is not None: part, s.part = s.part, None; s.take(part + '"'); s.part = None
            if s.aside and not s.wrote: s.queue.append(O.Order('unclear', s.aside, text='no such order')); return True   # a sentence and nothing else
            if s.aside: s.went.append(f'("{flat(s.aside)[:80]}" is no order, and was left out.)'); s.aside = None
            if not (s.wrote and (s.wrote.open or s.wrote.do in ('look', 'read', 'ask'))): s.held = []   # without go on it does not want them any more. With a ? at the end it wants to see first what comes
            if not s.queue: return False
        return True
    def found(s, now):
        """The second look at the picture, for what an order had announced (see). NOW: the model has begun to write. That waits until the look is over: a step that has gone well is not to be done a second time."""
        end = s.w.now() + 9
        while (got := s.second()) is None and now and s.w.now() < end: s.w.nap(.02)
        if got is None and not now: return False
        s.second = None; s.things += got or []; s.number(s.things, s.front)
        if s.stands(('window', 'file', 'words', 'value', 'on', 'off')): s.after_all(); return True
        return False
    def may_come(s, o): return bool(s.acts and (s.acts[-1].moved or o.do == 'wait') and s.before) and all(m.kind not in ('change', 'stir', 'open') for m in o.must)   # can what this order has announced be recognized later as well?
    def stands(s, kinds):
        """Is that there by now which the last order had announced, and is it of these kinds? Words that were to go have gone when their program does not tell them any more. Of what was only painted nobody knows that without reading all of the picture."""
        try: return s.miss and all(m.kind in kinds and (not (m.no and m.kind == 'words') or s.knew(m.text)) and s.holds(m, s.miss[1]) for m in s.musts(s.miss[0]))
        except Wrong: return False   # what was meant by its number may be another thing by now: that is told like all the rest, and is no reason to end the job
    def other(s):
        """The model is still thinking about a screen that is another one by now: another window has come, or most of what is in it (a page that has loaded). Then it is told at once, three times at most."""
        t, times, f, nums = s.asked; s.asked = s.w.now(), times, f, nums
        if times >= 3 or not s.mind.busy: return
        s.glance()
        if s.stands(('window', 'file')): return s.after_all()
        s.loose = s.late_one
        try: s.at_home()   # one that has pushed itself in front is no news
        except Wrong: pass
        s.loose = None
        same = (s.front and s.front.id) == f or nums is None and s.front and s.front.id not in s.old; saw = s.w.mark(s.front)   # NUMS None: it was told that this one is just coming
        if same and (saw == s.saw or s.w.now() - s.known[2] < 3 * s.w.cost.get(s.front and s.front.id, 0)): return   # it looks the same: reading all of it now would only let the first order wait. And where that takes long it is not done for every tick of a clock
        s.saw = saw; s.look(); now = s.itself(); game = s.lively and s.w.moves(s.front); another = s.sight is not None and (game or s.w.blind(s.front, s.things)) and s.w.another(s.front, s.sight)   # a game tells nothing, or only its points and lives, which change all the time: there its picture says whether this is another screen
        if s.stands(('window', 'file', 'words', 'value', 'on', 'off')): return s.after_all()
        if same and (nums is None or not another and (game or len(now ^ nums) <= .5 * max(len(now), len(nums), 6))): return
        miss, look = s.miss, s.second; s.talk('The screen has changed since.'); s.miss, s.second = miss, look; s.asked = s.w.now(), times + 1, s.front and s.front.id, s.itself()
    def after_all(s):
        """What was announced has come, while the model still thinks about why it was not there: a page that needs two seconds, a file that is long. Then nothing has to be put right, and what was on hold goes on."""
        (o, was), a = s.miss, s.acts[-1]; s.mind.cut(); s.miss = s.second = s.asked = None; s.vain = 0; a.ok, a.why = True, ''; s.moved_on(o, was); s.good[-1:] = [g for g in s.good[-1:] if g.split(' =>')[0] != s.shown(o).split(' =>')[0]]; s.learned(o); s.say(f'{s.w.now() - s.t0:6.1f}  {s.shown(o)}   (it has come after all)'); s.went.append(f'({s.shown(o)}: that has come after all, only later.{" What was on hold was carried out." if s.follows else ""})')
        while (x := s.mind.next(0)) is not None:
            if x[0] == 'stop': raise Stop(x[1])
        if s.follows: s.queue.extend(s.held); s.held = []
    def hold(s):
        """Something is different: what the model has written so far waits. What waited before waits on, until the model has written something else in its place."""
        s.mind.cut(); rest = list(s.queue); s.queue.clear()
        while (x := s.mind.next(0)) is not None:
            if x[0] == 'stop': raise Stop(x[1])
            if x[0] == 'line': s.take(x[1]); rest += s.queue; s.queue.clear()   # go on brings along what waited before
        rest = [r for r in rest if r.do != 'unclear' or (O.AROUND.sub('', r.line).split() or [''])[0].rstrip(':').lower() in O.VERBS]   # an order that cannot be read is told when its turn comes, and not left out without a word
        s.block = s.part = None; s.follows = bool(rest); s.held = rest or s.held   # FOLLOWS: they stand behind the order that went wrong. Else they have waited longer, and the model has written another one in their place, without go on
    def given(s, e):
        """The person had taken over and has given the computer back. What they have done themselves is meant so, and the screen may be another one by now: the model sees it before anything else is pressed."""
        s.limit += e.secs; o, s.doing, s.idle, s.loose = s.doing, None, 0, None; a = s.acts[-1] if s.acts else None
        if not s.out.turns: return   # nothing has been asked yet: it begins now
        if o and a and a.moved and a.why == 'the person had taken over': s.went.append(f'(Interrupted, a part of it may have been done: {s.shown(o)})')
        elif o:
            s.queue.appendleft(o)   # its turn had only just come
            if a and a.moved is None and (o.do == 'done' or a.why == 'the person had taken over'): s.acts.pop()
        s.hold(); s.say(f'{s.w.now() - s.t0:6.1f}  (you had the computer for {e.secs:.0f} s)'); s.talk(f'The person had taken over for {e.secs:.0f} s and has given the computer back. What they have done themselves is meant so: leave it, and do not do it again. Go on with the job from what is there now.')
    def rounds(s):
        while True:
            if s.w.now() - s.t0 > s.limit: raise Stop(f'not done after {s.limit:.0f} s')
            s.doing = None; o = s.doing = s.next(); alone = o is not None and o.do == 'ask' and s.w.unasked(); s.idle = s.idle + 1 if o is None or o.do == 'look' or alone else 0
            if s.idle > STUCK: raise Stop('the model has no more orders, and the job is not done')
            if not (o and o.do in ('wait', 'open')) and s.paged() and s.acts[-1] is not s.reached: s.arrived()
            if o is None: s.talk('Went as you wrote.' + (f' This came of {s.unsure}' if s.unsure else '')); s.unsure = ''; continue
            with s.spend('checking') if o.when else contextlib.nullcontext(): goes = not o.when or s.so(o.when)
            if not goes: s.say(f'{s.w.now() - s.t0:6.1f}  {s.shown(o)}   (left out)'); s.went.append(f'(Left out, for that was not so: {s.shown(o)})'); s.idle = 0; continue
            more = o.do in ('look', 'read') and s.more_comes()
            if o.do == 'look' and not o.on and not more: s.hold(); s.see_it = True; s.talk('Here it is.'); continue
            if o.do in ENDS and s.kept: s.queue.appendleft(o); s.hold(); s.talk('Here it is.'); continue
            if o.do == 'stop': raise Stop(o.text)
            if alone: s.hold(); s.talk(ALONE); continue
            if o.do == 'ask':
                t = s.w.now(); said = s.w.ask(o.text, o.keys); s.limit += s.w.now() - t; s.hold()   # nobody has worked meanwhile
                if said is None: raise Stop(f'It needs an answer that nobody has given: {o.text}')
                s.talk(f'The person says: {said}'); continue
            try:
                if o.do in ('unclear', 'done'): s.acts.append(Act(s.hush(o.line), s.w.now(), ok=False))   # no movement, but when it has to be put right it counts as well
                if o.do == 'unclear': raise Wrong(f'cannot be read: {o.text}')
                if more: s.keep(o); continue
                if o.do == 'read': said = s.text(o); s.hold(); s.see_it = not s.reading[0]; s.talk(said, s.see_it); continue   # where nothing can be read it wants to look at it, always
                if o.do == 'look': s.glance(); s.see_it = s.w.around(s.front, s.ready(o.on)); s.hold(); s.talk('Here it is.'); continue
                if o.do == 'react': s.quick(o.text); s.queue or (s.hold(), s.talk('The program has ended.')); continue
                if o.do == 'done':
                    if o.must: s.see(o, dict(look=None, files=s.had, windows=[], titles={}, front=None, where=('', '')), 2 * LEAST)
                    s.acts.pop(); s.late and s.later(); s.out.done, s.out.said = True, o.text; break
                s.carry_out(o); s.wrong = 0; s.learned(o); s.unsure = o.line if o.open else ''; s.tried = s.tried or o.do == 'hold' or o.open and o.do in ('key', 'click')
                if o.line not in s.well: s.well.add(o.line); s.same.clear()   # something new has gone well: it gets on
            except Wrong as e:
                if isinstance(e, Missing) and s.needless(o): s.acts.pop(); s.say(f'{s.w.now() - s.t0:6.1f}  {s.shown(o)}   (not needed: that is so already)'); 'nothing was pressed' in str(e) and s.went.append(f'({s.shown(o)}: {e})'); continue
                if isinstance(e, Unseen) and (not s.acts[-1].moved or o.do == 'open' or o.do == 'key' and len(o.pressed) == 1): s.acts.pop(); s.queue.appendleft(o); s.hold(); s.talk('Here it is.'); continue
                if o.do in ('unclear', 'done'): s.acts[-1].why = s.hush(str(e)); s.acts[-1].ended = s.w.now()
                early = getattr(e, 'early', False)   # who only looks up from waiting has done nothing wrong
                k = s.shown(o), s.hush(str(e))[:80]; s.wrong += not early; s.same[k] += not early; s.say(f'{s.w.now() - s.t0:6.1f}  {k[0]}   <- {s.hush(str(e))[:200]}'); s.failed(o, str(e))
                if s.wrong > STUCK or s.same[k] > 2: raise Stop(f'{k[0]} went wrong again and again: {e}')
                s.hold(); s.talk(f'WRONG: {o.line}\nInstead: {flat(str(e))}'); s.miss = (o, s.before) if str(e).startswith('not there: ') and s.may_come(o) else None   # it may only be slow
                if s.miss and s.front and getattr(e, 'again', ''): s.second = s.w.second(s.front, s.things, e.again)
    def run(s):
        s.t0 = s.w.now(); s.out.began = s.asked_at or s.t0
        try:
            while True:
                try: s.out.turns or s.begin(); s.rounds(); break
                except Given as e: s.given(e)
        except Stop as e: s.out.said = str(e)
        finally:
            s.w.let_go(); s.out.ended = s.w.now(); s.out.person = s.w.waited(); s.out.said = s.hush(s.out.said)
            if s.ways:   # also when whoever called has gone in the middle of it: many an agent waits two minutes for a command and no longer, and what was learned in them would be lost
                if s.out.done or (not s.out.said or s.out.said.startswith('not done after')) and any(o.startswith('react\n') for o in s.good): s.ways.job(   # a game is learned, also when the time was over before somebody called it done
                   s.hush(s.job), s.places, s.good, s.out.ended - s.out.began, s.out.said)
                s.ways.close()
        return s.out

    # ---- what is remembered
    def titled(s): t = max(re.split(r'\.\.|#', W.form(s.front.title, s.front.kind)), key=len).strip(' ?') or s.front.title; return f'window "{t}"'   # as it can be announced the next time
    def learned(s, o):
        s.late and s.later(); (was, place, window, n), s.slow = s.slow or (None, '', '', 0), None
        if was and was is not o and ({m.text for m in was.must} & {o.on.name if o.on else '', *(m.text for m in o.must)}) - {''}: s.good[n:] = [s.shown(was)]; s.ways.step(place, window, s.shown(was), s.hush(', '.join(map(str, was.must))))   # what was missing after that one is what this one has waited for, or pressed: it leads there, only more slowly
        s.good.append(s.shown(o))
        if not s.ways or not s.front or not s.before: return
        place = s.w.place_of(s.home or s.front); s.places.append(place); came = [str(m) for m in o.must if m.kind not in ('open', 'file', 'value', 'stir')]
        a = s.acts[-1]; window, order, secs = s.before['where'][1], s.shown(o), a.ended - a.moved if a.moved else 0; keep = lambda came: s.ways.step(place, window, order, s.hush(', '.join(came)), secs=secs)
        if s.front.id not in s.before['windows']: came = [s.titled()]
        elif o.open: s.late = keep, s.before['windows'], dict(s.told.get(s.front.id, {})), a.rested or a.moved or 0, len(s.good) - 1; return   # what came of it is known when the window is read the next time
        keep(came)
    def later(s):
        """What came of an order with a ? behind it, now that the window has been read."""
        (keep, windows, was, at, i), s.late = s.late, None
        came = [s.titled()] if s.front and s.front.id not in windows else [] if not s.front or s.known[2] < at else [f'"{t.name}"' for t in s.things if t.name and t.number not in was and not t.read and t.role in ('button', 'field', 'list', 'box', 'tab', 'entry', 'link')][:8]
        if came: s.good[i] = s.good[i].split(' =>')[0] + ' => ' + s.hush(came[0])   # the next time it can be announced
        keep(came)
    def failed(s, o, why):
        """Only what was really done and led somewhere else is remembered. That a name was not to be found, or had two meanings, or that the person said no, says nothing about the next time."""
        a = s.acts[-1] if s.acts else None
        if not s.ways or not s.front or not s.before or o.do in ('done', 'unclear', 'react', 'wait', 'scroll') or not a or not a.moved or a.ok is not False: return
        came = s.titled() if s.front.id not in s.before['windows'] else 'change' if s.w.changed(s.front, s.before['look']) else ''
        s.slow = o, s.w.place_of(s.home or s.front), s.before['where'][1], len(s.good)   # it may only be slow: the next order that goes well tells (learned)
        if came: s.good.append(s.shown(o).split(' =>')[0] + ' => ' + came)   # it did its work, only another thing came of it than was announced: so it belongs to the job, with what really came
        s.ways.failed(s.w.place_of(s.home or s.front), s.before['where'][1], s.shown(o), s.hush(f'{came} came of it' if came else re.sub(r'"[^"]{40,}("|$)', '".."', why)))

def report(out):
    """From the request to the first movement, from one movement to the next, and the longest time in which nothing moved, with what it was spent on. While a quick program runs, something moves all the time."""
    played = out.played + [(a.moved, a.rested) for a in out.acts if a.rested and a.moved]   # while a key is held or a text is typed something moves as well
    t = sorted([a.moved for a in out.acts if a.moved is not None and a.order != 'react'] + [x for p in played for x in p]); inside = lambda a, b: any(p[0] <= a and b <= p[1] for p in played); whole = [out.began, *t, out.ended]
    still = max(((b - a, a, b) for a, b in zip(whole, whole[1:]) if not inside(a, b)), default=(0, 0, 0)); gaps = [b - a for a, b in zip(t, t[1:]) if not inside(a, b)]; over = lambda x, a, b: max(0, min(x[2], b) - max(x[1], a)); spent = collections.Counter(); why = collections.Counter()
    for x in out.spent: spent[x[0]] += x[2] - x[1]; why[x[0]] += over(x, *still[1:])
    return dict(done=out.done, seconds=round(out.ended - out.began, 2), first=round(t[0] - out.began, 2) if t else None, acts=sum(a.moved is not None for a in out.acts), wrong=sum(a.ok is False for a in out.acts), again=sum(a.again for a in out.acts),
                middle=round(statistics.median(gaps), 2) if gaps else None, still=round(still[0], 2), still_for=why.most_common(1)[0][0] if why and why.most_common(1)[0][1] > .3 * still[0] else '', turns=out.turns, person=round(out.person, 1), beats=out.beats, spent={k: round(v, 1) for k, v in spent.most_common()})
