"""Several programs at once. There is one mouse and one keyboard, so only one lane acts at a time, in whole steps. But most of the time of a job is waiting: a program starts, a page
loads, a file is written, something is computed. Whoever waits steps aside meanwhile, and the others go on. A lane is one part of a pc do, or the call of another agent.

  KEEP            the lists, sets and dicts of pc that belong to one lane only: put away when it steps aside, laid out again when it is its turn
  Lane            its name, where its output goes, its folder and surroundings, and whether somebody still waits for it
  aside(f, ..)    does F, which touches nothing of a lane, while others may act. Alone it is just F
  inside(f, ..)   and from in there, for a moment, something that does need its turn
  word(f)         F as a word for a program that an agent has written. Between two words that program has the turn only as long as nobody else needs it: it may be computing, or be waiting for a
                  program whose own question is still open, and somebody has to be able to answer that
  together(..)    several pieces of work at the same time, each in a lane of its own
  going           a lane that goes on after its call has ended (background() in a program). It and the calls of the same agent let each other in between any two words, also with keys held:
                  they are two hands of one player"""
import collections, functools, os, sys, threading, time

KEEP = []; ALL = []; HERE = threading.local(); DOOR = threading.Lock()
SPARE = [lambda: .25]; LOOSE = [lambda: None]  # for how long a program may do without any word of pc before others get its turn, and what has to be let go then
class Busy(Exception): pass  # its first turn did not come in time

class Turn:  # who may act: first come, first served
    def __init__(s): s.c = threading.Condition(); s.line = collections.deque(); s.who = None; s.since = 0; s.askers = {}
    def take(s, lane, first=False):  # FIRST: it begins only now. One whose agent has gone does not begin any more, but one that comes back has to put its own table in order
        t = object(); end = first and lane.secs and time.monotonic() + lane.secs; got = False; lane.waits = not first
        with s.c:
            s.line.append(t); s.askers[t] = lane
            try:
                t0 = time.monotonic(); old = lambda: getattr(s, 'last', None); near = lambda: old() in (None, lane) or kin(old(), lane)  # OLD: who had the turn last
                while s.who is not None or s.line[0] is not t or not near() and SPARE[0]() > 9 and (first or time.monotonic() - t0 < 30):  # that one, or its kin, has keys down. They have to reach their window and no other, so strangers wait although the turn is free
                    if s.who is None and old() and near() and SPARE[0]() > 9: break  # and those whose keys they are go first
                    if (w := s.who) and w.idle and (kin(w, lane) or s.line[0] is t and time.monotonic() - w.idle > SPARE[0]()): w.put(); w.idle = 0; w.loose = True; got = not kin(w, lane); s.who = None; break
                    if first and lane.left(): raise SystemExit(130)
                    if end and time.monotonic() > end: raise Busy
                    s.c.wait(.05 if s.who and s.who.idle else .2)
            except BaseException: s.line.remove(t); s.c.notify_all(); raise
            finally: lane.waits = False; s.askers.pop(t, None)
            got = got or not near(); s.line.remove(t); s.who = s.last = lane; s.since = time.monotonic(); lane.idle = 0; lane.loose = False
        if got:
            try: LOOSE[0]()
            except Exception: pass  # the screen is locked, for example. The turn must not be lost over it
    def free(s, lane):
        with s.c:
            if s.who is not lane: return  # it was stopped while it waited: the turn belongs to somebody else
            s.who = None
            if not s.line and (l := next((l for l in reversed(ALL) if l.loose), None)): l.place()  # a program that goes on without the turn finds its own folder again
            s.c.notify_all()
    def wanted(s): return bool(s.line)
    def rests(s, lane):  # between two words: whoever is of its kin may come in at once
        lane.idle = time.monotonic()
        if s.line:
            with s.c:
                s.c.notify_all()
                if s.who is lane and s.line and (a := s.askers.get(s.line[0])) and kin(lane, a): s.c.wait(.05)  # a program that hardly ever pauses would never let its own agent have a word: here it really makes way
    def held(s): return time.monotonic() - s.since  # for how many seconds whoever acts has been acting
TURN = Turn()
def kin(a, b): return bool(a.agent and a.agent == b.agent and (a.going or b.going))

class Lane:
    def __init__(s, name='', out=None, err=None, env=None, cwd=None, up=None):
        s.name, s.up = name, up; s.out, s.err = out or (up.out if up else sys.__stdout__), err or (up.err if up else sys.__stderr__); s.env, s.cwd = env if env is not None or not up else up.env, cwd or (up.cwd if up else None); s.kept = None; s.gone = False; s.thread = None; s.slot = 0; s.secs = 0; s.idle = 0; s.loose = s.waits = False; s.agent = up.agent if up else None; s.ended = 0; s.going = up.going if up else False; s.why = ''; s.job = None; s.lent = None; s.yours = False  # LENT: what it does when the person takes the computer over. YOURS: it is waiting for that to end. SLOT: a small number of its own, for the colour of its pointer. SECS: how long it waits for its first turn at most. IDLE: since when its program has used no word of pc. LOOSE: it goes on without the turn. WAITS: for its turn to come back. AGENT: whose call it is. ENDED: when it was over
    def left(s): return s.gone or bool(s.up and s.up.left())  # nobody waits for this any more
    def put(s): s.kept = [c.copy() for c in KEEP]
    def lay(s):
        for c, k in zip(KEEP, s.kept or [None] * len(KEEP)):
            if isinstance(c, list): c[:] = k if k is not None else c
            else:
                k = k if k is not None else c.copy(); c.clear(); c.update(k)
        s.place()
    def place(s):  # its surroundings and its folder: this process has only one of each
        if s.env is not None and LAID[0] is not s.env:
            [os.environ.pop(k, None) for k in list(os.environ) if k not in s.env]; os.environ.update((k, v) for k, v in s.env.items() if os.environ.get(k) != v); LAID[0] = s.env
        if s.cwd and LAID[1] != s.cwd:
            try: os.chdir(s.cwd); LAID[1] = s.cwd
            except OSError: pass
    def number(s):
        with DOOR: s.slot = next(i for i in range(99) if i not in {l.slot for l in ALL if l is not s.up}); ALL.append(s)
    def __enter__(s):
        s.was = getattr(HERE, 'lane', None); HERE.lane = s; s.thread = threading.get_ident(); s.number()
        try: TURN.take(s, True); s.lay(); return s
        except BaseException: ALL.remove(s); TURN.free(s); HERE.lane = s.was; raise
    def __exit__(s, *e):
        if TURN.who is s: s.put()
        s.loose = False; s.ended = time.time(); ALL.remove(s); TURN.free(s); HERE.lane = s.was
LAID = [None, None]  # whose surroundings and folder this process has at the moment
MAIN = Lane()
def me(): return getattr(HERE, 'lane', None) or MAIN
def several(): return len(ALL) > 1

def aside(f, *a, **k):
    l = me()
    if l not in ALL or TURN.who is not l: return f(*a, **k)  # it has stepped aside already, or never came in. Whether there are others is not asked: one may come while F is being done
    l.put(); TURN.free(l)
    try: return f(*a, **k)
    finally: TURN.take(l); l.lay()

def inside(f, *a):  # the other way round: for a moment it is its turn again, while F is being done aside
    l = me()
    if l not in ALL or TURN.who is l: return f(*a)
    was = l.loose; TURN.take(l); l.lay()
    try: return f(*a)
    finally: l.put(); l.loose = was; TURN.free(l)

def word(f):
    @functools.wraps(f)
    def g(*a, **k):
        l = me()
        if l not in ALL: return f(*a, **k)
        with TURN.c: mine = TURN.who is l; was, l.idle = l.idle, 0
        if not mine: TURN.take(l); l.lay()
        try: return f(*a, **k)
        finally:
            if was or not mine: TURN.rests(l)  # a word inside another one leaves that to the other one
            else: l.idle = 0
    return g
def program(f, *a):  # what an agent has written: between its words the turn is only borrowed
    l = me()
    if l not in ALL or TURN.who is not l: return f(*a)
    TURN.rests(l)
    try: return f(*a)
    finally: word(lambda: None)(); l.idle = 0

class Way:  # what is printed goes to the lane that prints it
    def __init__(s, which): s.__dict__['which'] = which
    def write(s, t):
        try: return getattr(me(), s.which).write(t)
        except OSError: return len(t)  # somebody wanted only the first lines (| head) and has gone: the work goes on all the same
    def flush(s):
        try: getattr(me(), s.which).flush()
        except OSError: pass
    def __getattr__(s, n): return getattr(getattr(me(), s.which), n)
class Named:  # several parts print at the same time: every line says which one it belongs to
    def __init__(s, out, name): s.out, s.name, s.new = out, name, True
    def write(s, t):
        r = ''.join((f'[{s.name}] ' if (s.new if not i else True) and l else '') + l for i, l in enumerate(t.splitlines(True))); s.new = t.endswith('\n') if t else s.new; s.out.write(r); return len(t)
    def __getattr__(s, n): return getattr(s.out, n)
def ways():
    if not isinstance(sys.stdout, Way): MAIN.out, MAIN.err = sys.stdout, sys.stderr; sys.stdout, sys.stderr = Way('out'), Way('err')

def together(jobs, state=None):
    """JOBS: [(name, f)]. Each F runs in a lane of its own; what was laid out before is laid out again at the end. [(name, result or None, mistake or None)] in the same order.
    STATE is called at the beginning of each lane, to begin with a clean table."""
    up = me(); ways(); out = [(n, None, None) for n, _ in jobs]
    def work(i, name, f):
        l = Lane(name, up=up); l.out, l.err = Named(up.out, name), Named(up.err, name)
        try:
            with l:
                state and state()
                try: out[i] = name, f(), None
                except BaseException as e: out[i] = name, None, e
        except BaseException as e: out[i] = name, None, out[i][2] or e
    ts = [threading.Thread(target=work, args=(i, n, f), daemon=True) for i, (n, f) in enumerate(jobs)]
    def wait():
        for t in ts: t.start(); time.sleep(.001)  # in the order they were written down
        for t in ts:
            while t.is_alive(): t.join(.2)
    mine = up in ALL; up.put()  # it steps aside for as long as they work
    try: mine and TURN.free(up); wait()
    finally: mine and TURN.take(up); up.lay()
    return out
