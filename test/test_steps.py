# A made-up computer: windows, controls, a cursor, a keyboard. What is really pressed, typed, closed, ended and repeated by the steps on Windows, without a screen. Runs anywhere.
# Every check here was a mistake once, found by using it or by reviewers.
import importlib.util, io, os, pathlib, re, sys, tempfile, threading, time, types
os.environ['PC_HOME'] = tempfile.mkdtemp(); import atexit, shutil; atexit.register(shutil.rmtree, os.environ['PC_HOME'], True); os.environ['PC_NATIVE'] = 'off'; [os.environ.pop(k, None) for k in ('PC_ONLY', 'PC_POPUPS', 'PC_HANDS')]; sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, str(pathlib.Path(__file__).parents[1])); s = importlib.util.spec_from_file_location('pc', str(pathlib.Path(__file__).parents[1] / 'pc.py')); pc = importlib.util.module_from_spec(s); s.loader.exec_module(pc); pc.SHARE.write_text('off'); Fail = pc.Fail
bad = 0
def check(name, got, want):
    global bad; ok = got == want; bad += not ok; print('ok  ' if ok else 'BAD ', name, '' if ok else f': {got!r}, not {want!r}')
B = lambda x, y, w, h: {'x': x, 'y': y, 'width': w, 'height': h}
CAN = {'button': ['Click'], 'option': ['Click', 'Select'], 'tab': ['Click', 'Select'], 'textfield': ['SetValue', 'TypeText', 'SetFocus'], 'document': ['TypeText', 'SetFocus'], 'combobox': ['Expand', 'Collapse', 'Select', 'Click'], 'menubutton': ['Expand', 'Click'], 'link': ['Click'], 'checkbox': ['Toggle', 'Click']}

class Control:
    n = 0
    def __init__(s, role, name, y, value=None, x=10, w=200, h=30, press=None, takes=True, entries=(), form=None): Control.n += 1; s.ref = f'r{Control.n}'; s.role, s.name, s.value, s.b, s.on, s.takes, s.entries, s.form, s.gone = role, name, value, B(x, y, w, h), press, takes, list(entries), form, False
    def node(s): return {'ref_id': s.ref if s.role in CAN else None, 'role': s.role, 'name': s.name, 'value': s.value, 'states': [], 'bounds': dict(s.b), 'available_actions': [a for a in CAN.get(s.role, []) if a != 'SetValue' or s.takes], 'aid': getattr(s, 'aid', None), 'cls': getattr(s, 'cls', ''), 'depth': 1, 'up': None, 'hwnd': None}
class Window:
    n = 0
    def __init__(s, app, title, *controls, pid=None, b=None, cls='App'): Window.n += 1; s.h = 100 + Window.n; s.app, s.title, s.c, s.pid, s.b, s.cls, s.open = app, title, list(controls), pid or 1000 + Window.n, b or B(0, 0, 900, 700), cls, True
    def row(s): return {'id': f'w-{s.h}', 'hwnd': s.h, 'app_name': s.app, 'title': s.title, 'pid': s.pid, 'bounds': dict(s.b), 'is_focused': PC.front is s, 'cls': s.cls, 'accessible': True, 'visible': True, 'minimized': False}
if not pc.WIN: pc.KNOWN.update(word='winword', paint='mspaint', powerpoint='powerpnt', access='msaccess', calculator='calculatorapp', settings='systemsettings')  # the computer that is made up here is one with Windows
class PC:  # the state of the made-up computer, and everything that was done on it
    windows = []; off = set(); front = None; cursor = None; marked = False; did = []; alive = {}; hung = set(); asked = []; answer = 'No'
def reset(*w, seen=1):
    pc.SLUGS.clear(); pc.SLOW.clear(); pc.CONTROLS.clear()  # another computer: what the windows before were like says nothing about these
    PC.windows = list(w); PC.front = w[0] if w else None; PC.cursor = None; PC.marked = False; PC.did.clear(); PC.asked.clear(); PC.answer = 'No'; PC.alive = {x.pid: 1 for x in w}; PC.hung = set(); pc.OPENED.clear(); pc.RUNS.clear(); pc.LOOKED_AT.clear(); pc.LEFT.clear(); pc.KNOWN_CALM.clear(); pc.LAST_KEY[:] = [0, '', None]; pc.CALLED[:] = [0, set()]; pc.COMING[:] = [0, set()]; pc.ALLOW.unlink(missing_ok=True); pc.NAMES.unlink(missing_ok=True); pc.STARTED.unlink(missing_ok=True)
    pc.store(pc.FIRST, {'at': time.time(), 'ids': {f'w-{x.h}': time.time() - 60 if seen else 0 for x in w}}); [f.unlink() for f in pc.KNOW.glob('*.json')]
def win(h): return next((w for w in PC.windows if w.h == h and w.open), None)
def by_ref(r): return next(((w, c) for w in PC.windows if w.open for c in w.c if c.ref == r and not c.gone), (None, None))
def at(w, x, y): return next((c for c in reversed(w.c) if not c.gone and c.b['x'] <= x < c.b['x'] + c.b['width'] and c.b['y'] <= y < c.b['y'] + c.b['height']), None)
def hit(w, c):
    PC.did.append(f'press {c.name}'); PC.marked = False; c.hits = getattr(c, 'hits', 0) + (not getattr(c, 'deaf', False))
    if c.role in ('textfield', 'document'): PC.cursor = w.cursor = c
    if c.on: c.on()
def write(t):
    c = PC.cursor
    if not c: PC.did.append(f'lost {t}'); return
    c.value = t if PC.marked else (c.value or '') + t; PC.marked = False
    if c.form: c.value = c.form(c.value)
class Nodes(list): cut = False  # all of it could be read
class E:
    FREEZES = {}; PARTED = {}; PIECED = {}
    def _built(h): return '', ('made up',)
    def _parts(h): return []
    def _long(h, many=300): return []
    def line_in_cell(): return False
    def put_in(text): return False
    def drawn_in(h): return []
    def in_bar(ref): return False
    SAFE = [False]; PRESSED = ['']; AFTER = {}; OURS = [lambda: True]
    def now(ref, secs=1.0): w, c = by_ref(ref); return {**c.node(), 'value': f'{c.value} {getattr(c, "hits", 0)}'} if c else None  # what was pressed looks different afterwards, unless it is deaf
    def _handles(): return [w.h for w in PC.windows if w.open]
    def windows(): return [w.row() for w in PC.windows if w.open and w.cls != 'menu']
    def tree(h, limit=4000, secs=4.0, view='useful', full=False):
        w = win(h)
        if not w: raise Fail('that window is closed', 'WINDOW_NOT_FOUND')
        return Nodes(c.node() for c in w.c if not c.gone)
    def find(h, name, secs=2.0, most=12): return [n for n in E.tree(h) if (n['name'] or '').lower() == name.lower()]
    def far(h, secs=2.0, want=''): return []
    def entries(ref, *a): return []
    def in_menu(h, home): return E.tree(h)
    def popups(pid): return [w.h for w in PC.windows if w.open and w.pid == pid and w.cls in ('menu', 'tools')]
    def open_menus(pid): return [w.h for w in PC.windows if w.open and w.pid == pid and w.cls == 'menu']  # TOOLS lie there all the time
    def hints(pid): return []
    def a_hint(h): return getattr(win(h), 'hint', False)
    def box(h): return dict(win(h).b)
    def inside(ref, secs=1.0, most=80): return getattr(by_ref(ref)[1], 'has', [])
    def shelf(ref): return None
    def file_at(ref): return None
    def focused(secs=1.0): c = PC.cursor; w = next((w for w in PC.windows if c in w.c), None); return {**c.node(), 'pid': w.pid, 'hwnd': w.h} if c and w else None
    def text_of(ref, secs=2.0): return by_ref(ref)[1].value if by_ref(ref)[1] else None
    def where(ref, secs=1.0):
        if not by_ref(ref)[1]: raise Fail('that control is gone', 'STALE_REF')
        return dict(by_ref(ref)[1].b)
    def hits(ref, x, y, secs=1.0): w, c = by_ref(ref); return at(w, x, y) is c if c else None
    def same(a, b, secs=1.0): return a == b
    def clear(h, own=False): return False
    def act(ref, what, value=None, secs=2.0):
        w, c = by_ref(ref)
        if not c: raise Fail('that control is gone', 'STALE_REF')
        if what == 'set':
            if not c.takes: raise Fail('it cannot', 'ACTION_NOT_SUPPORTED')
            c.value = c.form(value) if c.form else value
        elif what == 'press': hit(w, c)
        elif what == 'focus': PC.cursor = c
    def brought_down(app): pass
class Held:
    def __init__(s, p): s.pid = p
    def crashed(s): return PC.alive.get(s.pid) == 'crashed'
class H:
    import ctypes as C
    LAST = [0]; SLOW = ()
    if sys.platform != 'win32': import pc_hands_else as real_; S = real_.S; read = staticmethod(real_.read)  # the text reader is the true one
    DOWN = {}; WHO = [lambda: None]; SHARED = [lambda: False]; BARE = [False]
    def let_go(*names, of=None): PC.did.append('let go')
    def loose_pointer(): return False
    def of_root(p): return False
    def on_path(n): return None
    def by_hand(secs=1.0, bare=True): return False
    def yours(): return False
    def hear(needed): pass
    def tap_at(h, x, y, which='left', count=1, secs=.02): PC.did.append(f'tap {x},{y}')
    def seen(points, click=True): pass
    def menus(h, deep=3): return []
    def told_in(h): return 0
    def to_desktop(c): return False
    @staticmethod
    def leads_away(c): return c.lower() in ('alt+f4', 'cmd+q')
    def among(c, those): return c.lower() in those
    def chord(c): PC.did.append(f'chord {c}')
    def carry(h, a, g, b, which='left', hold=(), secs=.3, along=None, sure=None): PC.did.append(f'carry {at(win(h), *a).name} to {(at(win(g), *b) or win(g)).name if at(win(g), *b) else win(g).title}' + (' with ' + '+'.join(hold) if hold else ''))
    def lies_open(g, x, y): return True
    def room(h): return 0, 0, 1800, 700
    def lay(h, x, y, w, t): v = win(h); dx, dy = x - v.b['x'], y - v.b['y']; [c.b.update(x=c.b['x'] + dx, y=c.b['y'] + dy) for c in v.c]; v.b.update(x=x, y=y, width=w, height=t); PC.did.append(f'{v.title} at {x}'); return x, y, w, t
    def file_of(p): return ''
    def line_of(p): return ''
    def parts(l): return []
    def beam(): return False
    def wheel(h, x, y, n): PC.did.append(f'wheel {n}')
    PRESSED_AT = [0.0, 0, 0]
    def processes(): return []
    def fallen(p): return False
    def last_crash(name, secs=600): return None
    def apart(x, y): pass
    def please_wait(): return False
    def parent(p): return 0
    def menu_spots(h): return []
    def called(f): return '', ''
    def hold_down(h, *names): PC.did.append(f'{" ".join(names)} down in {win(h).title}')
    def turn(h, dx, dy=0, secs=0): PC.did.append(f'turn {dx},{dy}'); return [(time.perf_counter(), dx, dy)]
    def root(h): return h
    def family(a, b): return True
    def under(x, y): return PC.front.h if PC.front else 0
    def foreign(g, x, y): return False
    def known_as(h): return win(h).title
    def toil(h): return 0
    def topped(): return 9e9
    def read_anew(h): return False
    def frame(h): b = win(h).b; return b['x'], b['y'], b['width'], b['height']
    def region(*a): return b''
    def picture(h=None): raise Fail('nothing is drawn on this computer', 'MINIMIZED')
    U = types.SimpleNamespace(IsWindow=lambda h: bool(win(h)), IsWindowVisible=lambda h: bool(win(h)), GetForegroundWindow=lambda: PC.front.h if PC.front else 0, IsWindowEnabled=lambda h: h not in PC.off, GetDpiForWindow=lambda h: 96, GetWindowLongW=lambda h, i: 0, GetWindow=lambda h, k: OWNER.get(h, 0), PostMessageW=lambda h, m, a, b: H.closing(win(h)), SetForegroundWindow=lambda h: 1, GetSystemMetrics=lambda i: {76: 0, 77: 0, 78: 2560, 79: 1600}.get(i, 0))
    Held = Held
    def closing(w): PC.did.append(f'close {w.title}'); w.open = False; PC.alive[w.pid] = 0
    def front(h):  # each window has its cursor where it was left, as with Windows
        w = win(h)
        if w and w is not PC.front and getattr(w, 'cursor', None): PC.cursor = w.cursor
        PC.front = w; return h
    def click(h, x, y, which='left', count=1, hold=(), calm=False, until=None):
        H.go(h, x, y); w = win(h); c = at(w, x, y); PC.did.append('click on nothing') if not c else hit(w, c); until and PC.did.append('up when it is there' if until() else 'up after a while')
    def press(h, c, mine=False):
        PC.did.append(f'key {c}')
        if c == 'ctrl+a': PC.marked = True
        elif c == 'delete' and PC.marked and PC.cursor: PC.cursor.value = ''; PC.marked = False
        elif c == 'ctrl+z' and PC.cursor: PC.cursor.value = PC.cursor.old
        elif c == 'alt+f4': H.closing(win(h))
        return True
    def tongue(want): return 'all'
    EDGE = ()
    def is_front(h): return bool(PC.front) and PC.front.h == h
    def tap(h, c): H.press(h, c)
    class Lent:
        def put(s, t): s.t = t; return False
        def back(s): pass
    def signs(h, t, gap=0):
        if PC.cursor: PC.cursor.old = PC.cursor.value
        write(t)
    def paste(h, t, arrived=None, secs=.8, refused=None, same=None): H.signs(h, t); return True
    def steady(h=None): pass
    EYE = [None, 0, 0, False]; QUESTION = [lambda f: False]
    def move(x, y): return 0
    def camera(): return None
    def scale(h): return 1
    def insert(g, t): return None
    def chars(g, t): H.signs(g, t)
    def cls(h): return ''
    def title(h): return win(h).title if win(h) else ''
    def focus(): return types.SimpleNamespace(focus=1 if PC.cursor else 0, flags=0)
    def pid(h): w = next((w for w in PC.windows if w.h == h), PC.front); return (w.pid if w else 0, 1)
    def root(h): return PC.front.h if PC.front else h
    def state(h=None): return (PC.front.h if PC.front else 0, id(PC.cursor), 0, 0)
    def ask(h, m, w=0, l=None, ms=1000): return 0
    def settle(quiet=.05, secs=1.0, plain=False): return True
    RANG = {}  # when a program has last told that something in it is new. In most checks it never tells: then everything has to work by looking again, as with programs that do not ring
    def listen(secs=0): pass
    FRONTS = []  # (when, the window of which program came to the front by itself)
    def fronted(p, since): return next((q for t, q in H.FRONTS if t > since and q != p), 0)
    def told(p): return H.RANG.get(p, 0)
    def naming(h): return None
    def at_files(h): return None
    def of_files(x, y): return False
    def holds(h): return None
    def nap(secs, top=False, least=.004): time.sleep(min(secs, .01)); return False
    def still(): return False
    def modern(h): return False
    def stirred(p): return False
    def worked(p): return 0
    class Calm:
        def look(s, secs=.007): return False
    def mark(h): return None
    def many_lines(h): return False
    SHUT = {}
    def shut(h, often=0): pass
    def opened(of=None, to=None): pass
    def cpu(p): return 0
    def io(p): return 0
    def stuck(h, ms=1500): return h in PC.hung
    def hung(h): return h in PC.hung
    def late_bars(h): return 0
    def waits(h): return False
    def locked(): return False
    def behind(h): return h
    def beyond(x, y): return False
    def alive(p): return PC.alive.get(p) == 1
    def born(p): return 1000.0 + p
    def who(p): return next((w.app.lower().removesuffix('.exe') for w in PC.windows if w.pid == p), ''), ''
    def line_of(p): return ''
    def full(p): return f'C:\\{H.who(p)[0]}.exe'
    def parts(l): return []
    def end(p): PC.did.append(f'end {H.who(p)[0]}'); PC.alive[p] = 0; [setattr(w, 'open', False) for w in PC.windows if w.pid == p]; return True
    def send(*a): pass
    def go(*a): pass
    def follow(*a): pass
    def key(*a): return 0
    def start(what, args=None, verb=None): PC.did.append(f'start {pathlib.PureWindowsPath(what).name}'); again = AGAIN.pop(0) if AGAIN else None; again and (PC.windows.insert(0, again), PC.alive.__setitem__(again.pid, 1), setattr(PC, 'front', again)); return again.pid if again else 0
    def above(h): return False
    def grow(h): return None
    def back(h, p): pass
    def popup_open(): return False
    def file_line(h): return None
    def give_cursor(h, c): return False
    def free_board(most=.04): pass
    SHARED = [lambda: False]
OWNER = {}; AGAIN = []; ASKS_ = pc.ask; pc.NAT = True; pc.E = E; pc.H = H; pc.each_once = lambda: pc.LOOKED_AT; pc.reads = lambda w, want=None, im=None: []; pc.ask = lambda q, *yes: PC.asked.append(q) or (PC.answer if PC.answer in yes else 'No'); pc.library = lambda *a, **k: None; pc.beside = lambda *a: None
def step(*t, secs=.4):
    out, sys.stdout = sys.stdout, io.StringIO()
    try: return pc.step(list(t), secs)[0]
    except Fail as e: return 'STOP ' + str(e)
    finally: sys.stdout = out
def do(text):
    out, sys.stdout = sys.stdout, io.StringIO()
    try: pc.play(pc.script(text)); return sys.stdout.getvalue()
    except Fail as e: return 'STOP ' + str(e)
    finally: sys.stdout = out
presses = lambda: [d[6:] for d in PC.did if d.startswith('press ')]

# ---- typing
doc = Control('document', 'Page', 200, 'two pages of text', h=400); reset(Window('word.exe', 'Report - Word', Control('option', 'Title', 10), doc)); PC.cursor = doc
r = step('type', 'word', 'Quarterly report', 'Title'); check('a name that is no field: the document stays as it is', (r[:4], doc.value), ('STOP', 'two pages of text'))
box = Control('textfield', 'Post text', 60, ''); reset(Window('chat.exe', 'Chat', box, Control('button', 'Post', 100))); r = step('type', 'chat', 'Hello', 'Post'); check('the box with nearly that name, not the button, and it says so', (r, box.value, presses()), ('ok (the field is called "Post text")', 'Hello', []))
do('type chat "Post text" <<END\none\ntwo\nEND'); check('a text of several lines is the text, also behind the name of the field', box.value, 'one\ntwo')
reset(Window('chat.exe', 'Chat', Control('button', 'Post', 100))); r = step('type', 'chat', 'Hello', 'Post'); check('only a button of that name: nothing is pressed', (r[:4], presses()), ('STOP', []))
a, b = Control('textfield', 'Title', 10, 'Summer party', takes=False), Control('combobox', None, 60, 'A4', takes=False); reset(Window('print.exe', 'Print', a, Control('statictext', 'Paper size', 60, x=10, w=90), b)); b.b = B(110, 60, 200, 30); PC.cursor = a
step('type', 'print', 'A3', 'Paper size'); check('the label beside a list is not the list: the field before it keeps its text', a.value, 'Summer party')
f = Control('textfield', 'City', 10, 'Berlin', takes=False); reset(Window('form.exe', 'Form', f)); check('the same text once more', (step('type', 'form', 'Berlin', 'City'), f.value), ('ok (as keys)', 'Berlin'))
f = Control('textfield', 'Greeting', 10, 'Dear Ms. Novak, your lamp is ready.', takes=False); reset(Window('form.exe', 'Form', f)); PC.cursor = f; step('key', 'form', 'ctrl+a'); r = step('type', 'form', 'Dear Ms. Novak'); check('a shorter text over the old one', (r[:2], f.value), ('ok', 'Dear Ms. Novak'))
f = Control('textfield', 'Count', 10, '10', takes=False); reset(Window('form.exe', 'Form', f)); step('type', 'form', '1', 'Count'); check('1 over 10', f.value, '1')
f = Control('textfield', 'Phone', 10, '', form=lambda v: f'({v[:3]}) {v[3:]}' if v.isdigit() and len(v) > 3 else v); reset(Window('form.exe', 'Form', f)); step('type', 'form', '5551234', 'Phone'); check('a field that writes a number its own way', f.value, '(555) 1234')
box = Control('combobox', 'Search', 10, '', takes=True); CAN['combobox'].append('SetValue'); reset(Window('teams.exe', 'Teams', box, cls='Chrome_WidgetWin_1')); r = step('type', 'teams', 'Maria', 'Search'); CAN['combobox'].remove('SetValue'); check('a search box that is a list takes any text', (r, box.value), ('ok', 'Maria'))
f = Control('textfield', 'Find', 10, ''); reset(Window('shop.exe', 'Shop', f)); r = step('type', 'shop', '#123', 'Find'); check('a text that begins with #', (r, f.value), ('ok', '#123'))

doc = Control('document', 'Page', 200, 'my text', h=400); w = Window('word.exe', 'Letter - Word', Control('button', 'This Device...', 10), doc); reset(w); PC.cursor = doc; path = Control('textfield', 'File name:', 10, ''); late = Window('word.exe', 'Insert Picture', path, pid=w.pid, b=B(100, 100, 500, 400), cls='#32770')
import threading; w.c[0].on = lambda: threading.Timer(.5, lambda: (PC.windows.insert(0, late), setattr(PC, 'front', late), setattr(PC, 'cursor', path))).start()
step('click', 'word', 'This Device...'); step('type', 'word', 'C:\\sun.png'); check('a name with dots brings a dialog: the text waits for it', (doc.value, path.value), ('my text', 'C:\\sun.png'))
box = Control('combobox', 'Save as type:', 10, 'PNG (*.png)', takes=True); CAN['combobox'].append('SetValue'); jpg = Control('option', 'JPEG (*.jpg;*.jpeg)', 60, press=lambda: setattr(box, 'value', 'JPEG (*.jpg;*.jpeg)')); node = box.node; box.node = lambda: {**node(), 'cls': 'ComboBox'}; reset(Window('paint.exe', 'Save as', box, cls='#32770')); real = E.inside; E.inside = lambda ref, secs=1, most=80: [jpg.node(), Control('option', 'GIF (*.gif)', 90).node()] if ref == box.ref else []; PC.windows[0].c.append(jpg)
r = step('type', 'paint', 'JPEG', 'Save as type:', secs=1); E.inside = real; CAN['combobox'].remove('SetValue'); check('a classic list: the entry that begins like that', (r, box.value), ('ok, it now shows "JPEG (*.jpg;*.jpeg)"', 'JPEG (*.jpg;*.jpeg)') if pc.SYS != 'linux' else ('ok', 'JPEG'))  # there only a list that takes any text says that its text can be set

f = Control('document', 'Page', 10, 'hello there', takes=False); reset(Window('app.exe', 'App', f)); PC.cursor = f; real = H.signs; H.signs = lambda h, t, gap=0: real(h, t[:1]); r = step('type', 'app', ' hello'); H.signs = real; check('a word that stood there before does not count as arrived', r[:4], 'STOP')
check('typed over a part that was selected', (pc.swapped('one two three', 'one 2 three', '2'), pc.swapped('hello ', 'hello h', 'hello'), pc.swapped('cat dog', 'cat dog ct', 'cat')), (True, False, False))

box = Control('checkbox', 'Open file after publishing', 10); box.ticked = True; box.on = lambda: setattr(box, 'ticked', not box.ticked); node3 = box.node; box.node = lambda: {**node3(), 'states': ['checked'] if box.ticked else []}; reset(Window('word.exe', 'Save As', box)); r = step('type', 'word', 'off', 'Open file after publishing'), step('type', 'word', 'off', 'Open file after publishing'); check('off is off, however often it is said', (r, box.ticked, len(presses())), (('ok, it is off now', 'ok, it was already off'), False, 1))
f = Control('textfield', 'Status', 10, ''); reset(Window('form.exe', 'Form', f)); step('type', 'form', 'on', 'Status', secs=1); check('and a field simply takes the word', f.value, 'on')

# ---- pressing
reset(Window('mail.exe', 'Save changes?', Control('button', "Don't save", 10), Control('button', 'Cancel', 60))); r = step('click', 'mail', 'Save'); check('Save is not Don\'t save', (r[:4], presses()), ('STOP', []))
reset(Window('shop.exe', 'Orders', Control('button', 'Order #1041', 10), Control('button', 'Order #1042', 60))); step('click', 'shop', 'Order #1042'); check('a name with a number behind #', presses(), ['Order #1042'])
reset(Window('files.exe', 'Files', Control('button', 'Edit', 10), Control('button', 'Edit', 60))); r = step('click', 'files', 'Edit'); check('two of one name: which one is asked', ('there are 2' in r, presses()), (True, []))
x = [Control('button', 'Edit', 10), Control('button', 'Edit', 60)]; reset(Window('files.exe', 'Files', *x)); x[1].on = lambda: PC.did.append('the second'); step('click', 'files', 'Edit#2'); check('the second of two', 'the second' in PC.did, True)
w = Window('files.exe', 'Files', Control('button', 'Sort by', 10)); reset(w); r = step('click', 'files', 'Sort by#2'); check('the second where there is only one', (r[:4], presses()), ('STOP', []))
def swap(new):  # the page changes in the moment the window is brought to the front
    old = H.front
    def front(h): H.front = old; [setattr(c, 'gone', True) for c in win(h).c]; win(h).c.extend(new); return old(h)
    H.front = front
reset(Window('shop.exe', 'Shop', Control('button', 'Next', 10))); swap([Control('button', 'Place order', 10)]); r = step('click', 'shop', 'Next'); check('another button now stands in the same place: not pressed', (r[:4], presses()), ('STOP', []))
reset(Window('chat.exe', 'Chat', Control('option', 'Anna', 10), Control('option', 'Boss', 40))); swap([Control('option', 'Boss', 10), Control('option', 'Anna', 40)]); step('click', 'chat', 'Anna'); check('the list has moved: the same name is pressed where it is now', presses(), ['Anna'])

main = Window('word.exe', 'Letter - Word', Control('document', 'Page', 300, '')); item = Control('option', 'From a file', 40); menu = Window('word.exe', '', item, pid=main.pid, b=B(0, 0, 300, 200), cls='menu'); reset(main, menu); PC.front = main; tries = []
item.on = lambda: tries.append(1) or (len(tries) > 1 and setattr(menu, 'open', False)); front_ = H.front; H.front = lambda h: h; click_ = H.click; H.click = lambda h, x, y, *a: click_(menu.h if menu.open else h, x, y, *a); H.LAST[0] = time.time(); step('click', 'word', 'From a file', secs=1); check('a menu that was still unfolding: pressed once more', (len(tries), menu.open), (2, False))
tries.clear(); menu.open = True; pc.POPS.clear(); H.LAST[0] = time.time() - 30; step('click', 'word', 'From a file', secs=1); check('one that has been open for long, and stays open: only once', len(tries), 1); H.front, H.click = front_, click_; H.LAST[0] = 0

hidden = Control('button', 'More', 0, w=0, h=0); reset(Window('set.exe', 'Set', hidden, Control('button', 'Home', 10))); r = step('click', 'set', 'More'); step('click', 'set', 'Bluetooth', secs=1.2); check('what nobody can see is not pressed, neither when it is asked for nor on the way to something else', (r[:4], presses()), ('STOP', []))

# ---- asking the person: only where they want a window for it (pc ask on)
def mine_too(windows):
    reset(); pc.WHOSE.unlink(missing_ok=True); windows and pc.WINDOWS.touch(); out, sys.stdout = sys.stdout, io.StringIO()
    try: pc.main(['browser', 'mine'])
    except Fail as e: print('STOP', e)
    finally: said, sys.stdout = sys.stdout.getvalue(), out; pc.WINDOWS.unlink(missing_ok=True); was = pc.WHOSE.exists(); pc.WHOSE.unlink(missing_ok=True)
    return was, len(PC.asked), "the person's own Chrome" in said
check('whoever is to work in the Chrome of the person says so, and no window asks about it. With windows it waits for a yes', (mine_too(False), mine_too(True)), ((True, 0, True), (False, 1, False)))
reset(Window('mail.exe', 'Mail', Control('button', 'Send', 10))); r = step('click', 'mail', 'Send'); check('what is ordered by its name is done, and no window asks about it once more', (r, PC.asked, presses()), ('ok', [], ['Send']))
pc.WINDOWS.touch(); reset(Window('mail.exe', 'Mail', Control('button', 'Send', 10))); r = step('click', 'mail', 'Send'); check('sending asks, and no answer means no', (len(PC.asked), presses(), 'did not allow' in r), (1, [], True))
reset(Window('mail.exe', 'Mail', Control('button', 'Send', 10))); r = do('?click mail Send\nkey mail tab'); check('a refusal stops the job, also in a step that may be left out', (r[:4], 'key tab' in PC.did), ('STOP', False)); pc.WINDOWS.unlink()
reset(Window('note.exe', 'Note', Control('button', 'Bold', 10))); r = do('?click note "Got it"\nclick note Bold'); check('what is not there is left out', ('left out' in r, presses()), (True, ['Bold']))
reset(Window('files.exe', 'Files', Control('button', 'Edit', 10), Control('button', 'Edit', 60))); r = do('?click files Edit'); check('two of one name are not "not there"', r[:4], 'STOP')

w = Window('clock.exe', 'Clock', Control('button', 'Reset', 10), Control('button', 'Start', 60)); node = w.c[0].node; w.c[0].node = lambda: {**node(), 'states': ['disabled']}; reset(w); r = do('?click clock Reset\nclick clock Start'); check('nor what is switched off', ('left out' in r, presses()), (True, ['Start']))

w = Window('setup.exe', 'Setup', Control('button', 'Next', 10)); node2 = w.c[0].node; on_at = time.time() + .4; w.c[0].node = lambda: {**node2(), 'states': ['disabled'] if time.time() < on_at else []}; reset(w); step('click', 'setup', 'Next', secs=3); check('a button that is switched on a moment later', presses(), ['Next'])

def nag(title, text, *names, behind=False):  # a small window over the program, or behind it
    main = Window('editor.exe', 'Editor', Control('button', 'Bold', 10)); up = Window('upd.exe', title, Control('statictext', text, 10), *[Control('button', n, 50 + 40 * i) for i, n in enumerate(names)], b=B(100, 100, 400, 200)); [setattr(c, 'on', lambda up=up: setattr(up, 'open', False)) for c in up.c]
    reset(*((main, up) if behind else (up, main))); PC.front = main; step('click', 'editor', 'Bold'); return presses()
check('an update window gets "not now"', nag('Software Update', 'A new version is available.', 'Install now', 'Not now'), ['Not now', 'Bold']); check('one that speaks of unsaved work is left alone', nag('Software Update', 'You have unsaved changes. A new version is available.', 'Install now', 'Not now'), ['Bold'])
check('a question about saving too', nag('Editor', 'Save changes before closing?', 'Save', "Don't save", 'Cancel'), ['Bold']); check('and one that lies behind is not in the way', nag('Software Update', 'A new version is available.', 'Install now', 'Not now', behind=True), ['Bold'])

# ---- which window
body, field = Control('document', 'Page', 200, 'Dear Ms. Novak', h=300), Control('textfield', 'File name:', 10, ''); w = Window('office.exe', 'Letter - Word', Control('button', 'Open', 10), body); reset(w); PC.cursor = body; late = Window('office.exe', 'Open', field, pid=w.pid, b=B(100, 100, 500, 400), cls='#32770'); key_ = H.press
def called(h, c, mine=False):
    if c == 'ctrl+o': threading.Timer(.5, lambda: (PC.windows.insert(0, late), setattr(PC, 'front', late), setattr(PC, 'cursor', field))).start()
    return key_(h, c, mine)
H.press = called; do('key office ctrl+o\nwait office Open\ntype office "C:\\plan.odt"'); H.press = key_; check('the dialog Open, not the button Open that was there before', (body.value, field.value), ('Dear Ms. Novak', 'C:\\plan.odt'))
if not pc.WIN:
    def called(h, c, mine=False):
        if c == 'ctrl+shift+s': threading.Timer(.7, lambda: (PC.windows.insert(0, late), setattr(PC, 'front', late), setattr(PC, 'cursor', field))).start()
        return key_(h, c, mine)
    def saves(text): body.value = 'Dear Ann'; field.value = ''; PC.windows[:] = [w]; PC.front = w; PC.cursor = body; H.press = called; t0 = time.time(); do(f'key office ctrl+shift+s\ntype office "{text}"'); H.press = key_; return body.value, field.value, time.time() - t0 < .6
    late.cls = '#32770'; reset(w); check('a whole path right behind ctrl+shift+s waits for the window that is meant to take it', saves('/tmp/new.txt'), ('Dear Ann', '/tmp/new.txt', False)); check('.. a plain word does not', saves(' hello'), ('Dear Ann hello', '', True)); time.sleep(.8)
    files, place = [Control('option', n, 40 + 30 * i, n) for i, n in enumerate(('a.txt', 'b.txt'))], Control('textfield', 'Location:', 200, ''); reset(Window('office.exe', 'Open', *files, place, b=B(100, 100, 500, 400), cls='#32770')); PC.cursor = files[0]; signs_ = H.signs
    def unfolds(h, t, gap=0): PC.cursor = place; signs_(h, t, gap)
    H.signs = unfolds; t0 = time.time(); r = step('type', 'office', '/tmp/new.txt'); H.signs = signs_; check('a path typed into a list of files stands in the field that has unfolded for it', (r, place.value, time.time() - t0 < 1), ('ok (as keys)', '/tmp/new.txt', True))
main, dialog = Window('winword.exe', 'Letter - Word', Control('document', 'Page', 10, '')), Window('winword.exe', 'Save As', field, b=B(100, 100, 400, 300)); dialog.pid = main.pid; reset(dialog, main); check('a program by its name, also in a dialog that does not say it', pc.window('word')['title'], 'Save As')
note, term = Window('notepad.exe', 'list.txt - Notepad', Control('textfield', 'Text editor', 10, 'milk\nbread', h=400)), Window('WindowsTerminal.exe', 'agent', Control('document', 'Terminal', 10, 'my own words')); reset(term, note); PC.cursor = term.c[0]; out, sys.stdout = sys.stdout, io.StringIO(); pc.main(['text', 'notepad']); said, sys.stdout = sys.stdout.getvalue(), out; check('the text of the program that was named, not of the one in front', said.strip(), 'milk\nbread')
reset(Window('WindowsTerminal.exe', 'Write a letter in Word', Control('document', 'Terminal', 10, ''))); r = step('type', 'word', 'Dear Ms. Novak,'); check('a window that only speaks of Word is not Word', ('no open window' in r, PC.windows[0].c[0].value), (True, ''))
one, two = Window('notepad.exe', 'second.txt - Notepad', pid=7), Window('notepad.exe', 'first.txt - Notepad', pid=7); reset(one, two); pc.store(pc.NAMES, {'first.txt': 'notepad'}); check('a document by its name, though its program is known by that name too', pc.window('first.txt')['title'], 'first.txt - Notepad')

# ---- closing, ending, repeating
w = Window('word.exe', 'thesis.docx - Word'); reset(w, seen=0); pc.store(pc.STARTED, {str(w.pid): H.born(w.pid)}); r = step('close', 'word', 'discard'); check("the person's document in a program that pc has started stays open", (r[:4], w.open), ('STOP', True))
r = step('key', 'word', 'alt+f4'); w2 = Window('word.exe', 'mine - Word'); reset(w2); r = step('close', 'word'); check('what came up during the work is closed', (r, w2.open), ('ok', False))
def stuck(patience, windows=False):  # PATIENCE 0: pc restart was given
    w = Window('word.exe', 'thesis.docx - Word'); reset(w, seen=0); pc.store(pc.STARTED, {str(w.pid): H.born(w.pid)}); PC.hung = {w.h}; windows and pc.WINDOWS.touch(); AGAIN[:] = [Window('word.exe', 'Word')]; said = ''
    try: pc.revive('word', w.pid, w.h, patience)
    except Fail as e: said = str(e)
    finally: pc.WINDOWS.unlink(missing_ok=True)
    return 'left alone' if said else 'ended', len(PC.asked), PC.alive.get(w.pid) == 1, 'pc restart word' in said
check('nor is it ended without a question when it hangs, where windows ask', stuck(0, True)[:3], ('left alone', 1, True)); check('where none asks it is left alone by itself, and it is told how it is ended', stuck(.2), ('left alone', 0, True, True)); check('and pc restart ends it: that is an order', stuck(0), ('ended', 0, False, False))
w = Window('editor.exe', 'Editor', Control('button', 'Hand in', 10)); reset(w); r = do('click editor "Hand in"\nkey editor alt+f4\n?click editor "Don\'t save"'); check('a program that was closed on purpose is not started again, and nothing is done twice', (presses(), [d for d in PC.did if d.startswith('start')]), (['Hand in'], []))
a = Window('editor.exe', 'Editor', Control('button', 'One', 10), Control('button', 'Two', 60)); reset(a); a.c[0].on = lambda: (PC.alive.__setitem__(a.pid, 'crashed'), setattr(a, 'open', False)) if PC.alive.get(a.pid) == 1 and len(presses()) < 2 else None; AGAIN[:] = [Window('editor.exe', 'Editor', Control('button', 'One', 10), Control('button', 'Two', 60))]; pc.RUNS['editor'] = Held(a.pid)
r = step('click', 'editor', 'One'); r = step('click', 'editor', 'Two'); check('one that has crashed is started again', ('started again' in r, any(d.startswith('start') for d in PC.did)), (True, True))
def falls(w, name):  # the program falls over right after that button was pressed
    c = next(c for c in w.c if c.name == name); c.on = lambda: (PC.alive.__setitem__(w.pid, 'crashed'), setattr(w, 'open', False))
def mail(): return Window('mail.exe', 'Mail', Control('textfield', 'Message', 10, ''), Control('button', 'Send', 60), Control('button', 'Bold', 110))
for name, again in (('Send', 0), ('Bold', 1)):  # what was sent is not sent a second time; anything else is simply done again
    w = mail(); reset(w); PC.answer = 'Just once'; falls(w, name); AGAIN[:] = [mail(), mail()]; pc.OPENED['mail'] = w.row(); real = pc.opened; pc.opened = lambda a: any(x.open for x in PC.windows) or H.start('mail.exe') and 0 or 'open: mail'
    r = do(f'open mail\ntype mail "Dear Ann" Message\nclick mail {name}\nclick mail Bold'); pc.opened = real; check(f'the program falls over after {name}: ' + ('all is done once more' if again else 'nothing is sent twice'), (presses().count('Send') if name == 'Send' else presses().count('Bold') > 1, len(PC.asked)), (1 if name == 'Send' else True, 0))

# ---- waiting: a program that takes long to read is busy as long as it is read
class Slow:  # reading the window H takes SECS. What was read and when
    def __init__(s, h, secs): s.h, s.secs, s.at = h, secs, []; s.real = E.tree
    def __enter__(s):
        def tree(h, *a, **k):
            if h == s.h: s.at.append(time.time()); time.sleep(s.secs)
            return s.real(h, *a, **k)
        E.tree = tree; E.find = lambda h, name, secs=2.0, most=12: [n for n in s.real(h) if (n['name'] or '').lower() == name.lower()]; return s
    def __exit__(s, *a): E.tree = s.real; E.find = lambda h, name, secs=2.0, most=12: [n for n in E.tree(h) if (n['name'] or '').lower() == name.lower()]
def timed(*t, **k): t0 = time.time(); r = step(*t, **k); return r, time.time() - t0
def later(secs, f): threading.Timer(secs, f).start()
def office(*c): w = Window('winword.exe', 'Letter - Word', *(c or (Control('button', 'Bold', 10),))); reset(w); pc.COST.clear(); pc.COST['winword', 'App'] = .2; return w
def f12(change=None, after=.05):  # F12 is pressed, and what it does
    old = H.press
    def press(h, c, mine=False): H.LAST[0] = time.time(); r = old(h, c, mine); c == 'f12' and change and later(after, change); return r
    H.press = press; step('key', 'winword', 'f12'); H.LAST[0] = time.time(); return lambda: setattr(H, 'press', old)
from PIL import Image; PICTURE = [Image.new('RGB', (300, 200), 'white')]; pc.look = lambda w=None: PICTURE[0]; pc.E.clear = lambda h: True  # what it looks like on the screen
w = office(); save = Window('winword.exe', 'Save As', pid=w.pid, b=B(100, 100, 400, 300), cls='#32770'); end_ = f12(lambda: PC.windows.insert(0, save), .5)
with Slow(w.h, .2) as s_: r, d = timed('wait', 'winword', 'Save As')
end_(); check('a dialog that was called for: seen at once, and the program is left alone until then', (r, d < .75, len(s_.at)), ('ok', True, 0))
w = office(); H.LAST[0] = time.time(); step('key', 'winword', 'return'); H.RANG[w.pid] = time.time() + 99; later(.4, lambda: setattr(w, 'title', 'plan - Word'))
with Slow(w.h, .2) as s_: r, d = timed('wait', 'winword', 'plan')
H.RANG.clear(); check('and so is one that is saving a file', (r, d < .9 or round(d, 2), len(s_.at)), ('ok', True, 0))
w = office(); pc.COST.clear()
with Slow(w.h, .1) as s_: later(1.6, lambda: w.c.append(Control('button', 'Finished', 60))); r, d = timed('wait', 'winword', 'Finished')
check('no more than a quarter of the time goes into reading', (r, len(s_.at) <= 6, d < 2.3), ('ok', True, True))
w = office(); pc.COST.clear()
with Slow(w.h, .3) as s_: later(.5, lambda: (w.c.append(Control('button', 'Finished', 60)), H.RANG.__setitem__(w.pid, time.time()))); r, d = timed('wait', 'winword', 'Finished')
H.RANG.clear(); check('sooner when it tells that something is new', (r, d < 1.15), ('ok', True))
w = office(); pc.COST.clear(); H.RANG[w.pid] = time.time() + 99
with Slow(w.h, .1) as s_: r, d = timed('wait', 'winword', 'Nothing', '2')
H.RANG.clear(); check('but not without end when it never stops telling', (r[:4], len(s_.at) <= 9), ('STOP', True))
w = office(); pc.COST.clear()
with Slow(w.h, .2) as s_: later(.55, lambda: w.c.append(Control('button', 'Finished', 60))); r, d = timed('wait', 'winword', 'Finished', '.6')
check('given up only after a look at how things are now', r, 'ok')
w = office(); keys = lambda: PC.did.count('key f12'); end_ = f12(); PICTURE[:] = [Image.new('RGB', (300, 200), 'white')]
with Slow(w.h, .2) as s_: later(2.4, lambda: PC.windows.insert(0, Window('winword.exe', 'Save As', pid=w.pid, b=B(100, 100, 400, 300)))); r = step('wait', 'winword', 'Save As')
end_(); check('a shortcut that got lost is pressed once more, once', (r, keys()), ('ok', 2))
w = office(); im = Image.new('RGB', (300, 200), 'white'); im.paste('gray', (100, 0, 300, 200)); end_ = f12(lambda: PICTURE.__setitem__(0, im), .4)
with Slow(w.h, .2) as s_: r = step('wait', 'winword', 'Save As', '2.6')
end_(); check('one that has changed something is not', (r[:4], keys()), ('STOP', 1)); pc.E.clear = lambda h: False; in_view_ = pc.in_view; pc.in_view = lambda w: False  # from here on there is no picture to go by
w = office(); end_ = f12(lambda: w.c.append(Control('button', 'Pane', 60)), .9)
with Slow(w.h, .05) as s_: pc.COST.clear(); r = step('wait', 'winword', 'Save As', '2.6')
end_(); check('nor where that shows only among the controls', (r[:4], keys()), ('STOP', 1))
w = office(); pc.COST['winword', 'App'] = .06; end_ = f12(lambda: w.c.append(Control('button', 'Pane', 60)), .1)
with Slow(w.h, .06) as s_: r = step('wait', 'winword', 'Save As', '2.6')
end_(); check('nor where that shows a tenth of a second after the key', (r[:4], keys()), ('STOP', 1)); pc.in_view = in_view_
w = office(); pc.E.clear = lambda h: True; PICTURE[:] = [Image.new('RGB', (300, 200), 'white')]; end_ = f12(); ask_ = H.ask; H.ask = lambda h, m, w=0, l=None, ms=1000: None if ms == 200 else 0; r = step('wait', 'winword', 'Save As', '2.6'); H.ask = ask_; end_(); check('nor in a program that does not answer: the key still lies before it', (r[:4], keys()), ('STOP', 1)); pc.E.clear = lambda h: False
w = office(); save = Window('winword.exe', 'Save As', Control('button', 'Save', 10), pid=w.pid, b=B(100, 100, 400, 300), cls='#32770'); PC.windows.insert(0, save); PC.front = save; H.LAST[0] = time.time(); step('key', 'winword', 'return'); later(.2, lambda: (setattr(save, 'open', False), setattr(PC, 'front', w))); later(.6, lambda: setattr(w, 'title', 'plan - Word'))
with Slow(w.h, .2) as s_: E.tree(save.h); r, d = timed('wait', 'winword', 'plan')
check('the dialog has closed and the file is being saved: the big window is left alone', (r, d < .8, len([t for t in s_.at if t > 0]) <= 1), ('ok', True, True))
w = Window('winword.exe', 'mine - Word'); reset(w); before = {w.row()['id']}; q = Window('winword.exe', 'Oops', pid=w.pid, b=B(100, 100, 300, 200)); PC.windows.insert(0, q); PC.front = q; later(.05, lambda: q.c.append(Control('button', 'Path not found', 10))); out = io.StringIO(); real = sys.stdout; sys.stdout = out; pc.news(before, 'winword'); sys.stdout = real; check('what a window says that has come up this very moment', 'Path not found' in out.getvalue(), True)
w = Window('winword.exe', 'mine - Word'); reset(w); n_ = [0]; H.worked = lambda p: (n_.__setitem__(0, n_[0] + 1), n_[0] // 5 * .0045)[1]; t0 = time.time(); sys.stdout = io.StringIO(); pc.news({w.row()['id']}, 'winword'); sys.stdout = real; H.worked = lambda p: 0; check('something that moves without end is not waited for', time.time() - t0 < .6, True)
w = office(Control('tab', 'Insert', 10)); end_ = f12(); r, d = timed('click', 'winword', 'Insert'); end_(); check('a tab is no answer to a dialog: pressed at once', (r, presses(), d < .5), ('ok', ['Insert'], True))
w = office(Control('button', 'Insert', 10)); end_ = f12(); r, d = timed('click', 'winword', 'Insert'); end_(); check('a button may be one: the dialog gets its time', (presses(), d > 1.2), (['Insert'], True))
w = office(Control('button', 'Close all windows', 10))
with Slow(w.h, .3) as s_: r, d = timed('click', 'winword', 'All windows', secs=8)
check('a name that is only close: a second look, but no long one because reading takes long', (presses(), d < 1.7), (['Close all windows'], True))
box = Control('combobox', 'Size', 10, 'A5'); a4 = Control('option', 'A4', 60, press=lambda: setattr(box, 'value', 'A4')); w = office(box); box.on = lambda: later(.25, lambda: w.c.extend([a4, Control('option', 'A3', 90)]))
with Slow(w.h, .2) as s_: r = step('type', 'winword', 'A4', 'Size', secs=1)
check('a list that unfolds late in a program that is slow to read', (r, box.value), ('ok', 'A4'))
# a menu that is only just unfolding tells its entries before they have a place, and a quick computer is there with its click before that
late_, asked_ = Control('button', 'Compress to...', 0, x=0, w=0, h=0, press=lambda: PC.windows.insert(0, Window('files.exe', 'Compress', pid=w.pid, b=B(100, 100, 300, 200)))), [0]; w = Window('files.exe', 'Files', late_); reset(w); where_ = E.where
def unfolds(ref, secs=1.0): asked_[0] += 1; asked_[0] > 5 and late_.b.update(B(10, 40, 200, 30)); return where_(ref, secs)
E.where = unfolds; r = step('click', 'files', 'Compress to...'); E.where = where_; check('an entry of a menu that is only just unfolding is pressed as soon as it has its place', (r, presses()), ('ok', ['Compress to...']))
# the File Explorer throws the menu away that it had begun to lay out and puts a new one in its place. The old entry goes on answering, and never gets a place
CAN['menuitem'] = ['Click']; first_, asked_ = Control('menuitem', 'Compress to...', 0, x=0, w=0, h=0), [0]; second_ = Control('menuitem', 'Compress to...', 40, x=30); w = Window('files.exe', 'Files', Control('option', 'Letters', 300)); pop_ = Window('files.exe', '', first_, pid=w.pid, b=B(20, 20, 300, 200), cls='menu'); second_.on = lambda: (setattr(pop_, 'open', False), PC.windows.insert(0, Window('files.exe', 'Compress', pid=w.pid, b=B(100, 100, 300, 200)))); reset(w, pop_); PC.front = w
def anew(ref, secs=1.0):
    if ref != first_.ref: return where_(ref, secs)
    asked_[0] += 1; asked_[0] == 2 and pop_.c.__setitem__(slice(None), [second_]); return dict(first_.b)
click_ = H.click; H.click = lambda h, x, y, *a: click_(pop_.h if pop_.open else h, x, y, *a); E.where = anew; r = step('click', 'files', 'Compress to...'); E.where = where_; H.click = click_; del CAN['menuitem']; check('.. and when the program has put a new menu in the place of the first, the entry there is pressed', (r, presses(), getattr(second_, 'hits', 0)), ('ok', ['Compress to...'], 1))
# a list of a program made with Qt takes no cursor from outside, though it says that it has done so, and its keys went into the field that had it. Ten of its entries show, and the one that is wanted is the eleventh. It tells them as soon as it is clicked, its window only comes a moment later, and an escape before that closes the dialog itself
names_ = [f'Video {i}' for i in range(1, 11)] + ['Audio - MP3', 'Audio - CD']; astray_ = []; from_, kinds_ = Control('textfield', 'Source', 10, 'C:/a.wav'), Control('combobox', 'Profile', 60, names_[0]); rows_ = [Control('option', n, 90 + 13 * i, h=13) for i, n in enumerate(names_[:10])]; w = Window('player.exe', 'Convert', from_, kinds_, cls='Qt5QWindowIcon'); list_ = Window('player.exe', '', pid=w.pid, b=B(10, 90, 200, 130), cls='menu'); list_.open = False; reset(w, list_); PC.front = w; PC.cursor = w.cursor = from_
act_, press_ = E.act, H.press; E.act = lambda ref, what, value=None, secs=2.0: None if what == 'focus' else act_(ref, what, value, secs); kinds_.on = lambda: (w.c.extend(r_ for r_ in rows_ if r_ not in w.c), setattr(PC, 'cursor', kinds_), setattr(w, 'cursor', kinds_), later(.15, lambda: setattr(list_, 'open', True)))
def press9(h, *ks):
    for k in ks:
        i = names_.index(kinds_.value)
        if PC.cursor is not kinds_: astray_.append(k)
        elif rows_[0] in w.c:   # open, or just unfolding: what is marked in it is not told outside
            if k in ('escape', 'return'): w.open = list_.open; list_.open = False; [w.c.remove(r_) for r_ in rows_]
        else: kinds_.value = names_[{'home': 0, 'end': len(names_) - 1, 'down': min(i + 1, len(names_) - 1), 'up': max(i - 1, 0)}.get(k, i)]
H.press = press9
try: r = pc.chosen(w.row(), kinds_.node(), 'Audio - MP3', 'Profile')
except Fail as e: r = str(e)
E.act, H.press = act_, press_; check('a list of Qt that takes no cursor from outside gets it when it is opened and closed again, and then its keys find every entry', (r, kinds_.value, astray_, from_.value), ('ok', 'Audio - MP3', [], 'C:/a.wav'))
size_, more_, bold_, half_ = Control('textfield', 'Font Size', 10, '10 pt', x=10, w=65), Control('switch', None, 10, x=75, w=30), Control('switch', None, 10, x=140, w=30), Control('option', '10.5 pt', 60); CAN['switch'] = ['Toggle']; w = office(size_, more_, bold_); more_.on = lambda: w.c.extend([half_, Control('option', '12 pt', 90, press=lambda: setattr(size_, 'value', '12 pt'))])
t_ = time.time()
try: r = pc.chosen(w.row(), size_.node(), '12 pt', 'Font Size')
except Fail as e: r = str(e)
check('a line to type in with an arrow beside it, each told as a thing of its own: the list hangs on the arrow, and that is pressed at once', (r, size_.value, presses(), time.time() - t_ < .7), ('ok', '12 pt', ['None', '12 pt'], True)); del CAN['switch']
def turns(shows, text, legible=True):  # a list of LibreOffice, which tells what is in it but not what it shows: that is read off its place on the screen. LEGIBLE: can that be read?
    now9 = [shows]; list9 = Control('combobox', 'Turned:', 10); ups = [Control('option', x, 60 + 30 * i, press=lambda x=x: (now9.__setitem__(0, x), [w9.c.remove(c) for c in ups])) for i, x in enumerate(('Portrait', 'Landscape'))]; w9 = office(list9); list9.on = lambda: w9.c.extend(ups)
    line9 = getattr(pc, 'one_line', None); pc.one_line = lambda b: now9[0] if legible else ''; t = time.time()
    try: r = pc.chosen(w9.row(), {**list9.node(), 'unsaid': True}, text, 'Turned')
    except Fail as e: r = f'Fail: {e}'
    pc.one_line = line9; return r, now9[0], presses(), time.time() - t < 1.5
r = turns('Landscape', 'Portrait'), turns('Portrait', 'Portrait'), turns('Landscape', 'Portrait', False); check('a list that keeps to itself what it shows is read there, and is right when the entry stands there. Where nothing can be read the click has to do', r, (('ok', 'Portrait', ['Turned:', 'Portrait'], True), ('ok, it was already set', 'Portrait', [], True), ('ok, "Portrait" was pressed. What the list shows now cannot be read: look', 'Portrait', ['Turned:', 'Portrait'], True)))
w = Window('winword.exe', 'mine - Word'); reset(w); q = Window('winword.exe', 'Word', Control('button', "Don't save", 110, x=110), pid=w.pid, b=B(100, 100, 300, 200)); closing = H.closing; own_ = H.U.GetWindow; H.U.GetWindow = lambda h, k: w.h if h == q.h else 0
H.closing = lambda x: later(.02, lambda: (PC.windows.insert(0, q), PC.off.add(w.h), setattr(PC, 'front', q))); q.c[0].on = lambda: (PC.did.append('thrown away'), later(.2, lambda: (setattr(q, 'open', False), setattr(w, 'open', False)))); r, d = timed('close', 'winword', 'discard'); H.closing = closing; H.U.GetWindow = own_; PC.off.clear()
check('the question about saving is answered as soon as it is there, and only once', (r, PC.did.count('thrown away'), d < .45), ('ok', 1, True))
# the person has just closed a letter of their own in the same program, and that one asks too
w, letter_ = Window('winword.exe', 'report - Word'), Window('winword.exe', 'letter - Word'); letter_.pid = w.pid; q = Window('winword.exe', 'Word', Control('button', "Don't save", 10), pid=w.pid, b=B(100, 100, 300, 200)); reset(q, w, letter_); PC.off.add(letter_.h); H.U.GetWindow = lambda h, k: letter_.h if h == q.h else 0; q.c[0].on = lambda: PC.did.append('the letter is lost'); H.closing = lambda x: setattr(x, 'open', False)
pc.USED['winword'] = w.row()['id'], {w.row()['id'], letter_.row()['id']}, time.time(), (); r = step('close', 'winword', 'discard'); check('the question of another document is left to the person', (r, PC.did.count('the letter is lost'), w.open, letter_.open), ('ok', 0, False, True)); H.closing = closing; H.U.GetWindow = own_; PC.off.clear(); pc.USED.clear()

# ---- a program without an answer: busy, frozen, or waiting for somebody
def busy(w, secs, works=True, waits=False):  # it does not answer for so long. How long the step took, and what became of it
    mine_(w); PC.hung = {w.h}; t0 = time.time(); real = H.cpu, H.waits; H.waits = lambda h: waits; H.cpu = lambda p: time.time() - t0 if works else 0; threading.Timer(secs, PC.hung.clear).start(); AGAIN[:] = []; pc.STILL.clear()
    try: r = step('click', 'editor', 'One', secs=2)
    finally: H.cpu, H.waits = real
    return r, time.time() - t0
mine_ = lambda w: (reset(w), pc.store(pc.STARTED, {str(w.pid): H.born(w.pid)}))
editor = lambda: Window('editor.exe', 'Editor', Control('button', 'One', 10), Control('button', 'Two', 60))
w = editor(); r, t = busy(w, 4); check('one that is only busy is waited for, longer than the step itself has time, and then the step is done', (r, presses(), w.open, t < 5), ('ok', ['One'], True, True))
w = editor(); r, t = busy(w, 4, works=False, waits=True); check('one that waits for a printer or another program is not ended either', (r, presses(), w.open), ('ok', ['One'], True))
w = editor(); mine_(w); PC.hung = {w.h}; AGAIN[:] = [editor()]; pc.STILL.clear(); t0 = time.time(); r = step('click', 'editor', 'One'); t = time.time() - t0; check('one that has frozen is ended and started again, in less than five seconds', ('had frozen' in r and 'started again' in r, w.open, PC.did[-1], t < 5), (True, False, 'start editor.exe', True)); print(f'     ({t:.1f} s)')
w = editor(); mine_(w); step('click', 'editor', 'One'); pc.STILL[w.pid][2] -= 6; PC.hung = {w.h}; AGAIN[:] = [editor()]; t0 = time.time(); r = step('click', 'editor', 'Two'); t = time.time() - t0; check('nothing done since the last step: nobody has to watch it once more', ('started again' in r, t < 2.6), (True, True)); print(f'     ({t:.1f} s)')
w = editor(); reset(w, seen=0); PC.hung = {w.h}; pc.STILL.clear(); r = step('click', 'editor', 'One'); check("the person's own stays, and it is told how it is ended", ('was not ended' in r and 'pc restart editor' in r, len(PC.asked), w.open), (True, 0, True))
pc.WINDOWS.touch(); w = editor(); reset(w, seen=0); PC.hung = {w.h}; pc.STILL.clear(); r = step('click', 'editor', 'One'); check('where windows ask it is asked about, and stays when nobody says yes', ('did not want' in r, len(PC.asked), w.open), (True, 1, True)); pc.WINDOWS.unlink()
w = editor(); reset(w); pc.STILL[w.pid] = [0, 0, time.time() - 11, False]; PC.hung = {w.h}; look_ = lambda **k: (setattr(H, 'waits', lambda h: k.get('waits', False)), setattr(H, 'locked', lambda: k.get('locked', False)), pc.frozen(w.h, w.pid, k.get('least', 0)))[2]
check('eleven quiet seconds: frozen; not when it waits for somebody, when a time was given, or while Windows asks for the rights of an administrator', (look_(), look_(waits=None), look_(waits=True), look_(least=12), look_(locked=True)), (True, True, False, False, False)); H.waits = lambda h: False; H.locked = lambda: False
PC.hung = set(); check('nor one that answers', pc.frozen(w.h, w.pid), False); pc.STILL[w.pid][:] = [50, 0, time.time() - 9, False]; check('another process with the same number begins anew', pc.still(w.pid)[0] < 1, True)
a = editor(); reset(a); real = pc.opened; starts = []
def opened_(l): a_ = editor(); starts.append(1); PC.windows.insert(0, a_); PC.alive[a_.pid] = 1; PC.front = a_; pc.store(pc.STARTED, {str(a_.pid): H.born(a_.pid)}); a_.c[1].on = lambda: PC.hung.add(a_.h) if len(starts) < 2 else None; pc.OPENED['editor'] = a_.row(); pc.RUNS['editor'] = Held(a_.pid); return 'open: editor'
a.open = False; PC.hung = set(); pc.opened = opened_; AGAIN[:] = []; t0 = time.time(); r = do('open editor\nclick editor One\nclick editor Two\nclick editor One'); t = time.time() - t0; pc.opened = real
check('frozen in the middle of a job: its own open starts it again, once', ('once more from the start' in r, len(starts), [d for d in PC.did if d.startswith('start')], presses(), t < 8), (True, 2, [], ['One', 'Two', 'One', 'Two', 'One'], True)); print(f'     ({t:.1f} s)')
w = editor(); reset(w); PC.hung = {w.h}; threading.Timer(1, lambda: (w.c.append(Control('statictext', 'DONE', 200)), PC.hung.clear())).start(); pc.STILL.clear(); check('a wait goes on when a program answers again', (step('wait', 'editor', 'DONE'), w.open), ('ok', True))
w = editor(); w.c = w.c[:1]; reset(w); real = E.tree; E.tree = lambda h, *a_, **k: PC.did.append('read') or real(h, *a_, **k); t0 = time.time(); pc.filled(w.row()); t = time.time() - t0; w.cls = 'Chrome_WidgetWin_1'; t0 = time.time(); pc.filled(w.row()); E.tree = real; check('a window with few controls is ready when nothing is added; that of a browser gets its time', (t < .8, time.time() - t0 > 1.4), (True, True))
w = editor(); mine_(w); step('click', 'editor', 'One'); pc.STILL[w.pid][2] -= 60; real = H.waits; H.waits = lambda h: True; threading.Timer(.4, lambda: PC.hung.add(w.h)).start(); threading.Timer(2.5, lambda: (w.c.append(Control('statictext', 'DONE', 200)), PC.hung.clear())).start()
check('a minute without work, then two seconds held up by a printer while it is waited for: that minute does not count', (step('wait', 'editor', 'DONE'), w.open), ('ok', True))
w = editor(); mine_(w); step('click', 'editor', 'One'); pc.STILL[w.pid][2] -= 60; w.c[1].on = lambda: (PC.hung.add(w.h), threading.Timer(2, PC.hung.clear).start(), (_ for _ in ()).throw(Fail('no answer', 'TIMEOUT', True))); r = step('click', 'editor', 'Two'); H.waits = real; check('nor when a click has set it off', (r, w.open, presses()), ('STOP no answer', True, ['One', 'Two']))
for how, again in (('crashed', True), (0, False)):  # its window goes away while it is watched
    w = editor(); mine_(w); PC.hung = {w.h}; pc.STILL.clear(); AGAIN[:] = [editor()]; threading.Timer(.4, lambda: (setattr(w, 'open', False), PC.alive.__setitem__(w.pid, how))).start(); r = pc.revive('editor', w.pid, w.h); check('it falls over while it is watched: started again' if again else 'it closes while it is watched: that is how it should be', (r and 'has crashed' in r, [d for d in PC.did if d.startswith(('start', 'end'))]), (True, ['start editor.exe']) if again else (None, []))
if sys.platform == 'win32':  # whom a thread waits for, asked of Windows itself, about threads of this very test
    s = importlib.util.spec_from_file_location('hands', str(pathlib.Path(__file__).parents[1] / 'pc_hands.py')); hands = importlib.util.module_from_spec(s); s.loader.exec_module(hands); inn, out_ = os.pipe(); tids = {}
    for name, f in (('asleep', lambda: time.sleep(9)), ('at a pipe', lambda: os.read(inn, 1))): threading.Thread(target=lambda name=name, f=f: (tids.__setitem__(name, threading.get_native_id()), f()), daemon=True).start()
    time.sleep(.3); check('a thread that sleeps waits for nobody, one that reads from a pipe waits for whoever writes', {k: hands.waiting(v, os.getpid()) for k, v in tids.items()}, {'asleep': False, 'at a pipe': True}); os.write(out_, b'x')
    import socket; me_ = os.getpid(); r = [hands.reasons(me_).get(tids['asleep']) is not None, hands.talks(me_)]; one, two = socket.socketpair(); n = hands.io(me_); threading.Thread(target=lambda: [one.sendall(b'x' * 50000) for _ in range(20)], daemon=True).start(); got = 0
    while got < 1000000: got += len(two.recv(65536))
    check('a connection is seen, and what comes over it counts as work', r + [hands.talks(me_), hands.io(me_) - n > 50000], [True, False, True, True]); check('with an open connection it may wait for that: Windows does not say', hands.held_up(tids['asleep'], me_), None); one.close(); two.close()
    hands.reasons = lambda p: {1: 6, 2: 17}; check('a helper that waits for the print service holds the window up', hands.held_up(1, me_), True)

# ---- drawing
try: from PIL import Image
except ImportError: Image = None
if Image:
    sys.path.insert(0, str(pathlib.Path(__file__).parents[1])); import pc_draw as D; T = pathlib.Path(tempfile.mkdtemp()); import atexit, shutil; atexit.register(shutil.rmtree, T, True); SVG = '<svg viewBox="0 0 30 20"><rect width="30" height="20" fill="#ed1c24"/></svg>'; E.SAFE = [False]
    class Paint(D.Paint):  # the hand, with a canvas that belongs to the made-up window
        def look(s): s.w = win(s.h); s.size = s.w.canvas; s.image = {'x': 0, 'y': 0, 'width': s.size[0], 'height': s.size[1]}; s.view = {'width': 1400, 'height': 1000}; s.scale = 1
        def resize(s, *z): PC.did.append(f'size {z}'); s.w.canvas = z; s.look()
        def picture(s): im = Image.new('RGB', s.size, 'white'); s.w.ink and im.paste((200, 0, 0), (0, 0, s.size[0] // 2, s.size[1])); return im
        def run(s, ops): PC.did.append('draw'); s.w.ink = True; TROUBLE and TROUBLE.pop(0)(s.w)
        def right(s, ops): return 100.0
    def paint_window(path=None, title=None, ink=False): w = Window('mspaint.exe', title or (f'{path.name} - Paint' if path else 'Untitled - Paint')); w.file = path; w.canvas = Image.open(path).size if path else (1000, 600); w.ink = ink; return w
    def open_paint(a): f = pathlib.Path(a[1]) if len(a) > 1 else None; w = paint_window(f); PC.did.append('open ' + (f.name if f else 'empty')); PC.windows.insert(0, w); PC.front = w; PC.alive[w.pid] = 1; pc.OPENED[a[0]] = w.row(); return 'open'
    def written(f): Image.new('RGB', (30, 20), 'red').save(f, 'PNG')
    def keys(h, c, mine=False):
        w = win(h); PC.did.append(f'key {c}')
        if c == 'ctrl+s' and LOST: LOST.pop()
        elif c == 'ctrl+s' and w.file: written(w.file)
        elif c == 'ctrl+s': d = Window('mspaint.exe', 'Save as', Control('textfield', 'File name:', 10, ''), pid=w.pid, b=B(50, 50, 400, 300), cls='#32770'); d.over = w; PC.windows.insert(0, d); PC.front = d; PC.cursor = d.c[0]
        elif c == 'return' and w.cls == '#32770': w.over.file = pathlib.Path(w.c[0].value); written(w.over.file); w.open = False
    real = pc.opened, H.press, D.Paint; pc.opened, H.press, D.Paint = open_paint, keys, Paint; TROUBLE, LOST = [], []
    def draw(*w, **o):
        reset(*w); PC.hung = set(); pc.YOLO.touch(); out, sys.stdout = sys.stdout, io.StringIO()
        try: r = pc.drawn('paint', SVG, o); return r if 'saved' in sys.stdout.getvalue() or 'save' not in o else 'not saved'
        except Fail as e: return 'STOP ' + str(e)
        finally: sys.stdout = out; pc.YOLO.unlink()  # so that a Paint of the made-up computer may be ended without a question
    f = T / 'sun.png'; r = draw(size='300x200', save=str(f)); check('a drawing with a size and a place: Paint opens the white picture, no window for the size, none for saving', (r, PC.did, f.read_bytes() == D.empty(300, 200), E.SAFE), (0, ['open sun.png', 'draw', 'key ctrl+s'], False, [False]))
    im = Image.open(io.BytesIO(D.empty(300, 200))); check('the white picture has the right size and nothing transparent', (im.size, im.mode, im.getcolors()), ((300, 200), 'RGB', [(60000, (255, 255, 255))]))
    f.write_bytes(b'mine'); r = draw(size='300x200', save=str(f)); check('a file that is there already is refused before anything is drawn, and stays', (r[:4], PC.did, f.read_bytes()), ('STOP', [], b'mine'))
    r = draw(size='300x200', save=str(T / 'no' / 'a.png')); check('a folder that is not there too', (r[:4], PC.did), ('STOP', []))
    f = T / 'half.png'; TROUBLE[:] = [lambda w: (_ for _ in ()).throw(Fail('something is in the way'))]; r = draw(size='300x200', save=str(f)); check('the drawing fails: the white picture goes away again', (r, f.exists()), ('STOP something is in the way', False))
    TROUBLE[:] = [lambda w: (_ for _ in ()).throw(SystemExit(130))]
    try: draw(size='300x200', save=str(f)); r = 'went on'
    except SystemExit: r = 'stopped'
    check('whoever asked has gone: it goes away as well', (r, f.exists(), E.SAFE), ('stopped', False, [False]))
    def theirs(w): f.write_bytes(b'saved by hand'); raise Fail('something is in the way')
    TROUBLE[:] = [theirs]; draw(size='300x200', save=str(f)); check('but not when the person has saved something in it meanwhile', f.read_bytes(), b'saved by hand')
    mine = paint_window(title='tree.jpg - Paint', ink=True); g = T / 'tree.png'; r = draw(mine, size='300x200', save=str(g)); check('Paint is open with a picture of the person that has nearly the same name: that one is not touched', (r, mine.canvas, PC.did, g.exists()), (0, (1000, 600), ['open tree.png', 'draw', 'key ctrl+s'], True))
    r = draw(size='300x200'); check('nothing is to be saved: a picture without a name, as before, so that ctrl+s still asks where to', (r, PC.did), (0, ['open empty', 'size (300, 200)', 'draw']))
    g = T / 'sun.jpg'; r = draw(size='300x200', save=str(g)); check('another kind of file goes through the window for saving', (r, PC.did, g.exists()), (0, ['open empty', 'size (300, 200)', 'draw', 'key ctrl+s', 'key return'], True))
    kept_ = SVG, Paint.shows if hasattr(Paint, 'shows') else None; SVG = SVG.replace('#ed1c24', '#123456'); Paint.shows = lambda s, *a: True; g = T / 'card.png'; r = draw(size='300x200', save=str(g)); SVG = kept_[0]; check('colours that Paint does not have lie on a card below the picture, and it is cut off before saving', (r, PC.did), (0, ['open card.png', 'draw', 'size (300, 200)', 'key ctrl+s']))
    im = Image.open(io.BytesIO(D.empty(300, 200, ['#123456', '#654321']))).convert('RGB'); at_ = D.card(300, 200, ['#123456', '#654321']); check('every colour lies where it is looked for, behind a bar', (im.size, [im.getpixel(at_[c]) for c in at_], im.getpixel((150, 210)), im.getpixel((299, 199))), ((308, 244), [(18, 52, 86), (101, 67, 33)], (90, 90, 90), (255, 255, 255)))
    check('which colours those are', D.own_colours('<svg><rect fill="#ED1C24"/><rect fill="#123"/><rect style="fill:rgb(1, 99,200)"/><rect stroke="#112233"/></svg>'), ['#112233', '#0163c8'])
    LOST[:] = [1]; g = T / 'lost.png'; r = draw(size='300x200', save=str(g)); check('a ctrl+s that gets lost is pressed once more', (r, PC.did.count('key ctrl+s'), g.exists()), (0, 2, True))
    def hangs(w): PC.hung.add(w.h); pc.STILL[w.pid] = [0, 0, time.time() - 9, False]; raise Fail('Paint does not answer', 'APP_UNRESPONSIVE')
    TROUBLE[:] = [hangs]; g = T / 'again.png'; r = draw(size='300x200', save=str(g)); check('Paint freezes: ended, and drawn again on a new white picture', (r, [d for d in PC.did if d.startswith(('open', 'start', 'draw', 'key'))], g.exists()), (0, ['open again.png', 'draw', 'open again.png', 'draw', 'key ctrl+s'], True))
    TROUBLE[:] = [hangs, hangs]; g = T / 'never.png'; r = draw(size='300x200', save=str(g)); check('twice: given up, and nothing is left behind', ('second time' in r, g.exists(), PC.did.count('draw')), (True, False, 2))
    asks = Window('mspaint.exe', 'x'); g = T / 'odd.png'; old_open = pc.opened; pc.opened = lambda a: (old_open(a), setattr(PC.windows[0], 'file', None))[0]; r = draw(size='300x200', save=str(g)); pc.opened = old_open; check('Paint asks where to save after all: it is told, and there is no file in the way', (r, PC.did[-2:], g.exists()), (0, ['key ctrl+s', 'key return'], True))
    def open_doc(a): f = pathlib.Path(a[1]); PC.did.append(re.sub(r'-\d+', '', f'open {f.name}')); w = Window('inkscape.exe', f'{f.name} - Inkscape'); w.text = f.read_text(encoding='utf-8'); PC.windows.insert(0, w); PC.front = w; pc.OPENED[a[0]] = w.row(); return 'open'
    was_ = pc.opened, pc.in_svg, pc.saved; pc.opened, pc.in_svg, pc.saved = open_doc, lambda a: a == 'inkscape', lambda a, p: PC.did.append(f'save {pathlib.Path(p).name}') or 'ok'
    def handed(svg=SVG, **o):
        reset(); out, sys.stdout = sys.stdout, io.StringIO()
        try: return pc.drawn('inkscape', svg, o), PC.did, PC.windows and PC.windows[0].text.strip()
        except Fail as e: return 'STOP ' + str(e), PC.did, ''
        finally: sys.stdout = out
    head = lambda w, h: SVG.replace('<svg', f'<svg width="{w}" height="{h}" xmlns="http://www.w3.org/2000/svg"'); f = T / 'logo.svg'; r = handed(save=str(f)); check('a program whose own documents are SVG gets the drawing itself, with what was left out of its first line', (r, f.read_text(encoding='utf-8').strip()), ((0, ['open logo.svg'], head(30, 20)), head(30, 20)))
    r = handed(size='300x200', save=str(T / 'logo.png')); check('as a picture, and in another size', r, (0, ['open logo.svg', 'save logo.png'], head(300, 200)))
    r = handed(SVG.replace('viewBox="0 0 30 20"', 'width="30px" height="20"'), size='60x40'); check('a size without a frame of its own: what is in it grows with it', r[2], '<svg width="60" height="40" viewBox="0 0 30 20" xmlns="http://www.w3.org/2000/svg"><rect width="30" height="20" fill="#ed1c24"/></svg>')
    f = T / 'broken.svg'; r = handed(SVG.replace('/>', '>'), save=str(f)); check('a drawing that breaks off is not even opened', (r[0][:26], r[1], f.exists()), ('STOP that SVG cannot be re', [], False)); pc.opened, pc.in_svg, pc.saved = was_
    f = T / 'gone.png'; TROUBLE[:] = [lambda w: (_ for _ in ()).throw(Fail('something is in the way'))]; draw(size='300x200', save=str(f)); left = PC.windows[0]; left.ink = False; keep_ = dict(pc.OPENED)
    def next_(**o): PC.did.clear(); pc.OPENED.update(keep_); out, sys.stdout = sys.stdout, io.StringIO(); r = pc.drawn('paint', SVG, o); sys.stdout = out; return r
    r = next_(size='300x200'); check('what is drawn next does not land in the window that still has the name of the picture that failed', (r, PC.did[:1], left.ink), (0, ['open empty'], False))
    w = paint_window(); reset(w); PC.did.clear(); g = T / 'number.png'; out, sys.stdout = sys.stdout, io.StringIO(); r = pc.drawn(f'w-{w.h}', SVG, {'size': '300x200', 'save': str(g)}); sys.stdout = out; check('a window of Paint that is named by its number is drawn in as it is', (r, PC.did[0], w.ink, g.exists()), (0, 'size (300, 200)', True, True))
    def slow(h, c, mine=False):
        if h in PC.hung: raise Fail('it does not answer right now', 'APP_UNRESPONSIVE')
        w = win(h); PC.did.append(f'key {c}'); c == 'ctrl+s' and (PC.hung.add(h), threading.Timer(2.2, lambda: (written(w.file), PC.hung.clear())).start())
    H.press = slow; g = T / 'slow.png'; r = draw(size='300x200', save=str(g)); H.press = keys; check('Paint takes two seconds to save and does not answer meanwhile: it is not disturbed', (r, PC.did.count('key ctrl+s')), (0, 1))
    pc.opened, H.press, D.Paint = real
    class Mix:  # the window for own colours: how often everything was read to find it, and where it was asked for
        SAFE = [True]; at_ = (0, 0); reads = 0; there = False
        def tree(h): Mix.reads += 1; return [{'ref_id': 'x', 'aid': a, 'role': 'button', 'value': '', 'bounds': B(Mix.at_[0] + x, Mix.at_[1] + 300, 40, 20)} for a, x in (('HexTextBox', 100), ('PrimaryButton', 200))] if Mix.there else []
        def at(x, y, aid): return next((n for n in Mix.tree(0) if n['aid'] == aid and abs(n['bounds']['x'] + 20 - x) < 9 and abs(n['bounds']['y'] + 10 - y) < 9), None)
    class Move: frame = lambda h: (*Mix.at_, 900, 700); settle = lambda *a: True
    def mixing(where):
        p = D.Paint.__new__(D.Paint); Mix.at_ = where; p.E, p.H, p.h, p.Fail, p.held, p.own, p.card, p.colours, p.now, p.edit = Mix, Move, 1, Fail, [None] * 3, {}, {}, [], None, 'edit'; p.look = lambda: None; p.fill = lambda n, v: None
        p.press = lambda n: setattr(Mix, 'there', n == 'edit'); t0 = time.time(); p.colour('#123456'); return time.time() - t0, p.held[1], Mix.SAFE
    D.MIXER.clear(); a, b = mixing((0, 0)), mixing((500, 200)); check('the window for own colours is found again where it was the last time, also when Paint stands elsewhere', (a[0] > .3, b[0] < .1, a[1:], b[1:]), (True, True, ('#123456', [True]), ('#123456', [True])))

# ---- steps in a row. Here the keys wait in a queue until the program gets to them, as on a real computer, and what is sent as a message overtakes them
real_H, real_E = dict(vars(H)), dict(vars(E)); FAST = ('is_front', 'focus', 'cls', 'mark', 'many_lines', 'insert', 'holds', 'tap', 'signs', 'chars', 'press', 'Lent', 'units', 'root', 'pid', 'cpu')
class Q:  # the queue; how long the program needs for one event; what was done to the clipboard; what happens at the n-th event
    wait = []; lag = .0005; ready = 0; clip = None; clips = []; at = {}; n = 0; looks = 0; steps = []
def later(*e): Q.ready = max(Q.ready, time.time()) + Q.lag; Q.wait.append((Q.ready, e))
def pump():
    while Q.wait and Q.wait[0][0] <= time.time():
        e = Q.wait.pop(0)[1]; Q.n += 1; Q.at.pop(Q.n, lambda: None)(); c = PC.cursor
        if not c: PC.did.append(f'lost {e}'); continue
        c.took(*e)
class Text(Control):  # a control that takes signs and keys: Word, Notepad, a field of a dialog, a chat
    def __init__(s, cls, role='document', value='', y=10, form=None, **k): super().__init__(role, k.pop('name', 'Page'), y, value, form=form, **k); s.cls = cls; s.past = []; s.all = False; s.tell = True; s.next = None; s.enter = None; s.deaf = 0; s.last = 'key'
    def took(s, kind, x):
        if s.deaf: s.deaf -= 1; return
        if x == 'ctrl+z': s.value = s.past.pop() if s.past else s.value; return
        if x == 'ctrl+a': s.all = True; return
        if kind == 'key' and x == 'tab' and s.next: PC.cursor = s.next; s.next.all = bool(s.next.value); return
        if kind == 'key' and x == 'return' and s.enter: s.enter(); return
        if kind == 'key' and x not in ('return', 'tab', 'ctrl+v'): PC.did.append(f'format {x} at {len(s.value)}'); return
        s.past += [s.value] if kind == 'key' or s.last == 'key' else []; s.last = kind; s.value = ('' if s.all else s.value) + (Q.clip if x == 'ctrl+v' else {'return': '\n', 'tab': '\t'}.get(x, x) if kind == 'key' else x); s.all = False
        if s.form: s.value = s.form(s.value)
class Sheet(Control):  # Excel
    def __init__(s, cells=(), row=0, col=0, right=False): super().__init__('cell', '', 10); s.g = dict(cells); s.p = row, col; s.write = None; s.home = None; s.right = right; s.cls = ''; s.no = set()
    def name_(s): return f'{chr(65 + s.p[1])}{s.p[0] + 1}'
    def node(s): return {**Control.node(s), 'ref_id': s.ref, 'role': 'cell' if s.write is None else 'textfield', 'name': s.name_()}
    def took(s, kind, x):
        if kind == 'sign':
            s.write = (s.write or '') + x; s.more = next((v for (r, c), v in s.g.items() if c == s.p[1] and s.write.isalpha() and v.startswith(s.write) and v != s.write), ''); return
        if x == 'delete' and s.write is not None: s.more = ''; return
        if x not in pc.MOVES: PC.did.append(f'cell key {x}'); return
        if s.write is not None and s.p not in s.no: s.g[s.p] = s.more or s.write
        s.write = None; r, c = s.p; y, z = pc.MOVES[x]
        if x == 'return': s.p = (r, c + 1) if s.right else (r + 1, c if s.home is None else s.home); s.home = None
        else: s.home = (c if s.home is None else s.home) if x == 'tab' else None; s.p = max(0, r + y), max(0, c + z)
def number(c): return 5000 + Control.n * 0 + int(c.ref[1:]) if c else 0
def by_number(h): pump(); return next((c for w in PC.windows for c in w.c if number(c) == h), None)
def kind_of(h):
    c = by_number(h); return '' if not c else ('EXCEL7' if c.write is None else 'EXCEL6') if isinstance(c, Sheet) else getattr(c, 'cls', '')
class Lent:
    def __init__(s): s.had = False
    def put(s, t):
        if Q.clip == 'full': return False
        s.had = True; Q.clip = t; Q.clips.append(t); return True
    def back(s):
        if s.had: Q.clips.append('back'); Q.clip = 'the person\'s own'
def front_then(f): return f() if PC.front else None
def insert(h, t):
    c = by_number(h)
    if not kind_of(h).lower().startswith(('edit', 'richedit')): return None
    c.past.append(c.value); c.value = (t if c.all else c.value + t) if not c.deaf else c.value; c.deaf = max(0, c.deaf - 1); c.all = False; c.value = c.form(c.value) if c.form else c.value; return True
def signs(h, t, gap=0):
    for i, ch in enumerate(t):
        if not H.is_front(h): raise Fail(f'another window came to the front after {i} of {len(t)} signs', 'NOT_IN_FRONT', i > 0)
        later('sign', ch); pump()
def tap(h, k):
    pump()
    if not H.is_front(h): raise Fail('another window came to the front', 'NOT_IN_FRONT')
    later('key', k)
def drained(quiet=.05, secs=1.0, *more, **else_):  # what is still in the queue gets done, as on a computer that is at rest
    end = time.time() + secs
    while Q.wait and time.time() < end: pump(); time.sleep(.0005)
    return not Q.wait
def said(c): pump(); Q.looks += 1; return c.value if isinstance(c, Text) and c.tell else None
def fast():
    for k, v in dict(is_front=lambda h: (pump(), bool(PC.front) and PC.front.h == h)[1], focus=lambda: (pump(), types.SimpleNamespace(focus=number(PC.cursor), flags=0))[1], cls=kind_of, mark=lambda h: (len(by_number(h).value), 0) if kind_of(h).lower().startswith(('edit', 'richedit')) else None,
        many_lines=lambda h: kind_of(h).startswith('Rich'), insert=insert, holds=lambda h: by_number(h).value, tap=tap, signs=signs, chars=lambda h, t: [by_number(h).took('sign', ch) for ch in t], press=lambda h, k, mine=False: (setattr(PC, 'front', win(h)), later('key', k), True)[2], Lent=Lent, settle=drained, pid=lambda h: (PC.front.pid if PC.front else 0, 1)).items(): setattr(H, k, staticmethod(v))
    E.text_of = staticmethod(lambda ref, secs=2: said(by_ref(ref)[1])); focused_ = real_E['focused']; E.focused = staticmethod(lambda secs=1: (pump(), focused_())[1])
    def cell(ref, at=None, down=0, right=0, secs=1): pump(); c = by_ref(ref)[1]; return None if not isinstance(c, Sheet) else c.p if at == 'where' else c.g.get(tuple(at), '')
    E.cell = staticmethod(cell)
def desk(w, c, lag=.0005, at=None): reset(w); PC.cursor = c; Q.wait.clear(); Q.lag = lag; Q.ready = 0; Q.clip = 'the person\'s own'; Q.clips = []; Q.at = at or {}; Q.n = Q.looks = 0; pc.store(pc.PAST, []); pc.PENDING.clear(); pc.PROVEN[:] = None, 0; Q.steps = []
def row_(app, *x): return '\n'.join(f'key {app} {k[1:]}' if k[:1] == '+' else f'type {app} "{k}"' for k in x)
old_step = pc.step
def one_step(t, *a, **k): Q.steps.append(' '.join(t)); return old_step(t, *a, **k)
pc.step = one_step; fast()
def word(value='', **k): c = Text('_WwG', value=value, **k); return Window('winword.exe', 'Letter - Word', c), c

w, c = word(); desk(w, c); r = do(row_('word', 'Dear Ann,', '+return', '+return', 'the lamp is ready.', '+return', 'Bye')); check('Word: a run of texts and returns goes through together', (c.value, Q.steps, [l.split(':')[0] for l in r.splitlines()[:6]]), ('Dear Ann,\n\nthe lamp is ready.\nBye', [], ['1 ok', '2 ok', '3 ok', '4 ok', '5 ok', '6 ok']))
check('and every step is written down, to be kept', (pc.load(pc.PAST, []) == pc.load(pc.LAST, []), len(pc.load(pc.LAST, [])), pc.load(pc.LAST, [])[1]), (True, 6, ['key', 'word', 'return', 'key'])); check('with few questions to the program', Q.looks < 40, True)
long = 'A patch of ground between two parking lots does not look like much, but it is.'; w, c = word(); desk(w, c, lag=.004); do(row_('word', 'Title', '+return', long, '+return', long.upper(), '+return', 'end')); check('long texts are pasted one after the other, each when the one before is in, and the clipboard comes back once', (c.value, Q.clips), (f'Title\n{long}\n{long.upper()}\nend', [long, long.upper(), 'back']))
w, c = word(); desk(w, c); Q.clip = 'full'; do(row_('word', long, '+return', 'end')); check('a clipboard that cannot be kept is not touched: typed', (c.value, Q.clips), (long + '\nend', []))
w, c = word(); desk(w, c, lag=.003); do(row_('word', 'Plain', '+return', '+ctrl+b', 'Bold', '+return', '+ctrl+b ctrl+e', 'x')); check('what is set for the next signs comes after all that was typed before it', ([d for d in PC.did if d.startswith('format')], c.value), (['format ctrl+b at 6', 'format ctrl+b at 11', 'format ctrl+e at 11'], 'Plain\nBold\nx'))
cap = lambda v: re_.sub(r'(^|\n)([a-z])', lambda m: m[1] + '\uf0b7 ' + m[2].upper(), v)
import re as re_; w, c = word(form=cap); desk(w, c); t0 = time.time(); r = do(row_('word', 'buy chairs', '+return', 'meet again')); check('capitals and points of a list made by Word: taken, and said', (c.value, 'it made that "Buy chairs"' in r, 'it made that "Meet again"' in r, time.time() - t0 < 1.3, Q.steps), ('\uf0b7 Buy chairs\n\uf0b7 Meet again', True, True, True, []))
w, c = word('Hello. ', form=lambda v: v.replace('. our', '. Our')); desk(w, c); t0 = time.time(); r = step('type', 'word', 'our garden needs it'); check('one text alone with a capital made by Word: taken without waiting for more', ('it made that' in r, time.time() - t0 < 1.2), (True, True))
w, c = word('Old text. '); desk(w, c); c.deaf = 3; r = do(row_('word', 'Dear Ann', '+return', 'Bye now')); check('the first signs were lost: taken back and done step by step', (c.value, r[:4] != 'STOP', Q.steps[:1]), ('Old text. Dear Ann\nBye now', True, ['type word Dear Ann']))
w, c = word(); desk(w, c); do(row_('word', 'one')); real_took = c.took; full = [3]; c.took = lambda k, x: full.__setitem__(0, full[0] - 1) if k == 'sign' and full[0] and 'Heading' in c.value else real_took(k, x); r = do(row_('word', '+return', 'Heading', '+return', 'centre me', '+return', '+ctrl+e', 'more')); check('signs lost in the middle: what is set comes once, behind the right text', (c.value, [d for d in PC.did if d.startswith('format') and 'ctrl+e' in d], 'STOP' in r), ('one\nHeading\ncentre me\nmore', ['format ctrl+e at 22'], False))
w, c = word('secret'); desk(w, c); c.took = lambda *e: None; r = do(row_('word', 'Dear Ann', '+return', 'Bye')); check('nothing arrives: said at the step where it was seen, and not typed a second time', (r.splitlines()[0][:44], 'nothing arrived' in r, Q.steps, c.value), ('STOP step 1 of 3 (type word \'Dear Ann\') stopped'[:44], True, [], 'secret'))
w, c = word(); up = Window('upd.exe', 'News', Text('Edit', 'textfield')); desk(w, c); real_front = H.front
Q.at = {15: lambda: (PC.windows.insert(0, up), setattr(PC, 'front', up))}; r = do(row_('word', 'Dear Ann', '+return', 'the lamp is ready', '+return', 'Bye')); check('a window that comes up in the middle gets nothing, the text is whole', (c.value, up.c[0].value, 'STOP' in r), ('Dear Ann\nthe lamp is ready\nBye', '', False))
w, c = word('one two'); desk(w, c); do(row_('word', '+ctrl+a', 'three', '+return', 'four')); check('typed over everything', c.value, 'three\nfour')
w, c = word(); desk(w, c); do('type word "a"\n?type word "b"\nkey word return\ntype word "---"\nkey word return\ntype word "c"'); check('a step with ?, and signs that Word turns into a line, are done alone', ([s for s in Q.steps], c.value), (['type word a', 'type word b', 'key word return', 'type word ---'], 'ab\n---\nc'))

n = Text('RichEditD2DPT', name='Text editor'); w = Window('notepad.exe', 'list.txt - Notepad', n); desk(w, n, lag=.006); r = do(row_('notepad', '[ ] milk', '+return', '[ ] bread \u9e21\u86cb', '+return', '+return', 'end')); check('Notepad: a message never overtakes the return before it', (n.value, Q.steps, 'STOP' in r), ('[ ] milk\n[ ] bread \u9e21\u86cb\n\nend', [], False))
n = Text('RichEditD2DPT', name='Text editor'); w = Window('notepad.exe', 'list.txt - Notepad', n); desk(w, n); n.deaf = 0; real_took = n.took; lost = [1]; n.took = lambda k, x: lost.pop() and None if x == 'return' and lost else real_took(k, x); do(row_('notepad', 'a', '+return', 'b')); check('a return that got lost is pressed once more', n.value, 'a\nb')
# The very first shortcut on a Windows 11 that was just set up: Notepad asks for ctrl only when that is up again, and an h stands in the text. The box for finding never came, and pc looked for it in the menus
def first(keys, letter='h', at=0, value='the cat', late=.04, more='', over=False):  # KEYS: the steps. LETTER: what the first shortcut writes AT this place of the text, LATE seconds later. MORE: what is written there as well. OVER: another window comes up at the same moment, and gets the keys
    n = Text('RichEditD2DPT', name='Text editor', value=value); box = Text('Edit', 'textfield', y=60, name='Find'); box.gone = True; w = Window('notepad.exe', 'list.txt - Notepad', n, box); desk(w, n); n.at = at; got = []; real_took = n.took
    def write_(t):
        n.value = n.value[:n.at] + t + n.value[n.at:]; n.at += len(t)
        if over and t != 'cat': PC.windows.insert(0, news); PC.front, PC.cursor = news, news.c[0]
    def out_(h, i): n.value, n.at = n.value[:i] + n.value[i + 1:], i; got.append('out'); return True
    news = Window('news.exe', 'News', Text('Edit', 'textfield', name='Search'))
    def took(kind, x):
        if kind == 'sign': return write_(x)
        got.append(x)
        if len([k for k in got if k == x]) < 2 and letter: threading.Timer(late, write_, (letter + more,)).start()
        elif x == 'ctrl+h': box.gone = False; PC.cursor = box
    n.took = took; had = H.mark, H.root, H.press; H.take_out = staticmethod(out_); H.mark = staticmethod(lambda h: (len(c.value), c.at * 0x10001) if (c := by_number(h)) is n else had[0](h)); H.root = staticmethod(lambda h: w.h); H.press = staticmethod(lambda h, k, mine=False: (setattr(PC, 'front', w), took('key', k), H.LAST.__setitem__(0, time.time())) and True)
    try: r = do(keys)
    finally: H.mark, H.root, H.press = map(staticmethod, had)
    return n.value, box.value, got, r.split('\n')[0][:6] if not news.c[0].value else news.c[0].value
FIND = 'key notepad ctrl+h\ntype notepad "cat" "Find"'
check('only the letter of a shortcut has come, as text: it is taken out, and the shortcut pressed once more', [first(FIND), first(FIND, at=4), first(FIND, 'H', at=7, late=.4)], [('the cat', 'cat', ['ctrl+h', 'out', 'ctrl+h'], '1 ok: ')] * 3)
check('.. and when another window has come up in that very moment, and has the keys now', first(FIND, over=True), ('the cat', 'cat', ['ctrl+h', 'out', 'ctrl+h'], '1 ok: '))
check('.. also when it is the last step', first('key notepad ctrl+n', 'n')[::2], ('the cat', ['ctrl+n', 'out', 'ctrl+n']))
check('.. never anything else: another letter, more than one, or what was pasted', [first('key notepad ctrl+h', 'x')[::2], first('key notepad ctrl+h', 'h', more='i')[::2], first('key notepad ctrl+v', 'v')[::2]], [('xthe cat', ['ctrl+h']), ('hithe cat', ['ctrl+h']), ('vthe cat', ['ctrl+v'])])
f, g_ = Text('Edit', 'textfield', name='Name'), Text('Edit', 'textfield', 'old', y=60, name='Street'); ok = Control('button', 'OK', 110); f.next = g_; w = Window('form.exe', 'Form', f, g_, ok); f.enter = lambda: hit(w, ok); g_.enter = lambda: hit(w, ok); desk(w, f, lag=.01); do(row_('form', 'Mia', '+tab', '4 Mill Lane')); check('fields of a dialog, one after the other', (f.value, g_.value, presses()), ('Mia', '4 Mill Lane', []))
f = Text('Edit', 'textfield', name='Name'); ok = Control('button', 'OK', 110); w = Window('form.exe', 'Form', f, ok); f.next = ok; ok.took = lambda k, x: hit(w, ok); desk(w, f); r = do(row_('form', 'Mia', '+tab', 'yes')); check('no letters for a button', (f.value, presses(), 'the cursor is on the button' in r), ('Mia', [], True))
sent = []; f = Text('Chrome_RenderWidgetHostHWND', 'textfield', name='Message'); w = Window('chat.exe', 'Chat', f, cls='Chrome_WidgetWin_1'); f.enter = lambda: (sent.append(f.value), setattr(f, 'value', '')); desk(w, f); do(row_('chat', 'Hello', '+return', 'how are you', '+return')); check('a chat: every message is whole before it is sent', (sent, f.value), (['Hello', 'how are you'], ''))
f, g_ = Text('Chrome_RenderWidgetHostHWND', 'textfield', name='A', form=lambda v: f'({v[:3]}) {v[3:]}' if v.isdigit() and len(v) > 5 else v), Text('Chrome_RenderWidgetHostHWND', 'textfield', 'old', y=60, name='B'); f.next = g_; w = Window('page.exe', 'Page', f, g_); desk(w, f, lag=.003); r = do(row_('page', '555123', '+tab', 'Bristol')); check('fields of a page, one of them with a way of its own to write numbers', (f.value, g_.value, Q.steps), ('(555) 123', 'Bristol', []))

def excel(**k): s = Sheet(**k); return Window('excel.exe', 'Book1 - Excel', s), s
w, s = excel(); desk(w, s, lag=.003); r = do(row_('excel', 'Region', '+tab', 'Sum', '+return', 'North', '+tab', '=B1*2', '+return', 'South', '+down', 'West', '+right')); check('cells: every text in its place', (s.g, Q.steps, 'STOP' in r), ({(0, 0): 'Region', (0, 1): 'Sum', (1, 0): 'North', (1, 1): '=B1*2', (2, 0): 'South', (3, 0): 'West'}, [], False))
w, s = excel(cells={(0, 0): 'South America'}, row=1); desk(w, s); do(row_('excel', 'South', '+return', 'North', '+return')); check('cells: what Excel adds from above is not taken', (s.g[1, 0], s.g[2, 0]), ('South', 'North'))
keys_ = []; was_ = H.press, H.cls, H.focus; H.press = lambda h, k, *a: keys_.append(k); H.cls = lambda h: 'SALFRAME'; H.focus = lambda: type('F', (), {'focus': 0})
for n_, t_ in (('C12', 'East'), ('"C12"', 'East'), ('Report.docx', 'Rep'), ('C12', '=SUM(A1:A3)'), ('C12', '1240'), ('C12', '-5')): pc.only_typed(1, dict(role='cell', name=n_), t_); keys_.append('|')
H.press, H.cls, H.focus = was_; check('cells: nor in any other table for sums. Where letters look for a file nothing is deleted', ''.join(keys_), 'delete|delete|||||')
w, s = excel(row=2, col=3); s.home = 1; desk(w, s, lag=.002); r = do(row_('excel', 'a', '+return', 'b', '+tab', 'c', '+return', 'd', '+return')); check('cells: a line that was begun before', (s.g, 'STOP' in r, 'look whether' in r), ({(2, 3): 'a', (3, 1): 'b', (3, 2): 'c', (4, 1): 'd'}, False, False))
w, s = excel(right=True); desk(w, s); r = do(row_('excel', 'a', '+return', 'b', '+return', 'c', '+return')); check('cells: return goes to the right in this Excel', (s.g, 'STOP' in r, len(Q.steps) > 2), ({(0, 0): 'a', (0, 1): 'b', (0, 2): 'c'}, False, True))
w, s = excel(); s.no = {(1, 0)}; desk(w, s); r = do(row_('excel', 'a', '+return', 'b', '+return', 'c', '+return')); check('cells: one that took nothing is named', ('cell A2 is empty, "b" did not get in' in r, r[:14]), (True, 'STOP step 3 of'))
w, s = excel(); desk(w, s); do(row_('excel', 'a', '+tab', 'b') + '\nkey excel return'); check('cells: the last one is looked at when it is left', (s.g, pc.PENDING), ({(0, 0): 'a', (0, 1): 'b'}, []))
ask_ = Window('excel.exe', 'Microsoft Excel', Control('button', 'OK', 10)); w, s = excel(); ask_.pid = w.pid; desk(w, s, lag=.003); took_ = s.took; s.took = lambda k, x: (PC.windows.insert(0, ask_), setattr(PC, 'front', ask_), setattr(PC, 'cursor', ask_.c[0])) if x == 'return' and s.write == '=1+' and PC.front is w else took_(k, x); ask_.c[0].took = lambda k, x: PC.did.append(f'into the message: {x}'); r = do(row_('excel', 'one', '+return', '=1+', '+return', 'next', '+return', 'more')); check('cells: a complaint of Excel gets no letters', ([d for d in PC.did if d.startswith('into')], 'STOP step 5' in r), ([], True))

sl = Text('mdiClass', name='Slide'); sl.tell = False; sl.node = lambda: {**Control.node(sl), 'ref_id': None, 'role': 'group'}; w = Window('powerpnt.exe', 'Talk - PowerPoint', sl); desk(w, sl); real_look, real_new, real_seen = pc.look, pc.written_new, pc.seen_change
pc.look = lambda w=None: (pump(), Q.steps.append('look') if 0 else None, sl.value)[2]; pc.seen_change = lambda a, b: a != b; pc.written_new = lambda a, b, t, near_=None, w=None: t in b and t not in a; r = do(row_('powerpnt', 'Drills', '+return', 'Cake tins', '+return', 'Tents')); check('a slide: the first text proves the place, the rest follows together', (sl.value, Q.steps, 'STOP' in r), ('Drills\nCake tins\nTents', ['type powerpnt Drills'], False))
desk(w, sl); sl.value = ''; r = do('key powerpnt return\n' + row_('powerpnt', 'x', '+return')); check('and without that proof nothing goes together', Q.steps[:2], ['key powerpnt return', 'type powerpnt x']); pc.look, pc.written_new, pc.seen_change = real_look, real_new, real_seen

# found by looking for ways to break it
class Marked(Text):  # Word tells the mark at the end of the last line too, as if somebody had pressed return there
    end = '\n'
said_ = E.text_of; E.text_of = staticmethod(lambda ref, secs=2: None if (v := said_(ref)) is None else v + getattr(by_ref(ref)[1], 'end', ''))
c = Marked('_WwG'); w = Window('winword.exe', 'Letter - Word', c); desk(w, c); real_took = c.took; tap_ = H.tap
def late(h, k): Q.ready = max(Q.ready, time.time() + .25); tap_(h, k)  # Word is slow with returns
H.tap = staticmethod(late); r = do(row_('word', 'one', '+return', 'two', '+return', '+ctrl+e', 'three')); H.tap = staticmethod(tap_); check('the mark at the end of a text is not taken for the return that is still on its way', (c.value, Q.steps, 'STOP' in r), ('one\ntwo\nthree', [], False))
check('as said by came() itself', (pc.came('\n', 'abc\n', ['abc', '\n']), pc.came('\n', 'abc\n\n', ['abc', '\n']), pc.came('x\n', 'x\nabc\n', ['\n', 'abc', '\n']), pc.came('old\n', 'abc\n', ['abc'], True), pc.came('Hello world', 'Hello\nworld', ['\n'])), (0, 2, 1, 2, 2))
n = Text('RichEditD2DPT', name='Text editor'); w = Window('notepad.exe', 'list.txt - Notepad', n); desk(w, n); mark_, dumb = H.mark, []
def busy(h, k): tap_(h, k); Q.wait[-1] = (time.time() + .12, Q.wait[-1][1]); dumb.append(1)
H.tap = staticmethod(busy); H.mark = staticmethod(lambda h: None if dumb and dumb.pop() else mark_(h)); r = do(row_('notepad', 'a', '+return', 'b', '+return', 'c')); H.tap, H.mark = staticmethod(tap_), staticmethod(mark_); check('Notepad that is too busy to answer has not taken the return yet', (n.value, 'STOP' in r), ('a\nb\nc', False))
w, c = word(); desk(w, c); do(row_('word', 'one', '+return', '+ctrl+b', 'two')); check('a wait after a burst does not press the last shortcut once more', pc.LAST_KEY[1], '')
f = Text('Chrome_RenderWidgetHostHWND', 'textfield', '', name='Address'); g_ = Text('Chrome_RenderWidgetHostHWND', 'textfield', '', y=60, name='Note'); f.next = g_; real_took = f.took; f.took = lambda k, x: (real_took(k, x), setattr(f, 'value', 'news.com/old') if k == 'sign' and f.value == 'news.com' else None); w = Window('page.exe', 'Page', f, g_); desk(w, f); do(row_('page', 'news.com', '+tab', 'x' * 400)); check('an empty field of a page is filled at once, so nothing is completed', (f.value, g_.value), ('news.com', 'x' * 400))
w, c = word('Page. '); desk(w, c); n_ = [0]
def grows(ref, secs=2): n_[0] += 1; return said_(ref) + ' other' * n_[0]
E_was, E.text_of = E.text_of, staticmethod(grows); real_time = time.time; skew = [0]; time.time = lambda: real_time() + skew[0]; real_sleep = time.sleep; time.sleep = lambda s: (skew.__setitem__(0, skew[0] + 5 * s), real_sleep(min(s, .02)))[1]; t0 = real_time(); r = do(row_('word', 'mine', '+return', 'too')); time.time, time.sleep = real_time, real_sleep; E.text_of = E_was; Q.wait.clear(); check('a text in which somebody else goes on writing does not hold it up for ever', real_time() - t0 < 25, True)
w, c = word('kept'); desk(w, c); do(row_('word', 'a b c')); press_ = H.press; again_ = []; H.press = staticmethod(lambda h, k, mine=False: again_.append(k) if k in ('ctrl+z', 'ctrl+y') else press_(h, k)); c.deaf = 2; c.took_ = c.took; r = do(row_('word', '+return', 'word two', '+return')); H.press = staticmethod(press_); check('with nothing to take back ctrl+z is not pressed on and on, and ctrl+y not at all', (again_.count('ctrl+z') < 7, 'ctrl+y' in again_), (True, False))
w, c = word(); desk(w, c); do(row_('word', 'one', '+return', 'A plain heading of thirty signs', '+return', '- a point with "quotes" in a list', '+return', 'x')); check('and the others are typed', Q.clips, ['A plain heading of thirty signs', 'back'])

n = Text('RichEditD2DPT', name='Text editor'); w = Window('notepad.exe', 'list.txt - Notepad', n); up = Window('upd.exe', 'News', Text('Edit', 'textfield')); desk(w, n); real_took = n.took; n.took = lambda k, x: (real_took(k, x), PC.windows.insert(0, up), setattr(PC, 'front', up)) if n.value == 'a' and x == 'return' else real_took(k, x); r = do('type notepad a\nkey notepad return return\ntype notepad b'); check('a window comes up between two keys of one step: the first is not pressed once more', (n.value, up.c[0].value, 'STOP step 2' in r), ('a\n', '', True))
w, c = word('x'); desk(w, c); press_ = H.press; no_ = [1]
def cut(h, k, mine=False):
    if k == 'ctrl+e' and no_: no_.pop(); raise Fail('it could not be brought to the front', 'NOT_IN_FRONT')
    return press_(h, k)
H.press = staticmethod(cut); r = do('type word a\nkey word ctrl+b ctrl+e\ntype word b'); H.press = staticmethod(press_); check('nor is it in Word, where that would take it back', ([d for d in PC.did if d.startswith('format')], 'STOP step 2' in r), (['format ctrl+b at 2'], True))
sent = []; n = Text('RichEdit20W', name='Message'); n.enter = lambda: (sent.append(n.value), setattr(n, 'value', '')); w = Window('talk.exe', 'Talk', n); desk(w, n); r = do(row_('talk', 'Hello', '+return', 'how are you', '+return')); check('a chat with an ordinary field: what was sent is not said to be missing', (sent, 'look' in r), (['Hello', 'how are you'], False))
w, s = excel(); desk(w, s); cell_ = E.cell; E.cell = staticmethod(lambda ref, at=None, down=0, right=0, secs=1: cell_(ref, at) if not s.g else (_ for _ in ()).throw(Fail('that control is gone', 'STALE_REF'))); do(row_('excel', 'a', '+return') + '\ntype excel b'); E.cell = staticmethod(cell_); check('cells: a question that fails does not press return twice', s.p, (1, 0))
sl = Text('mdiClass', name='Slide'); sl.tell = False; sl.node = lambda: {**Control.node(sl), 'ref_id': None, 'role': 'group'}; w = Window('powerpnt.exe', 'Talk - PowerPoint', sl); v = Window('other.exe', 'Other', Text('Edit', 'textfield')); desk(v, v.c[0]); PC.windows.append(w); PC.cursor = sl; foc = E.focused; E.focused = staticmethod(lambda secs=1: None); front_ = H.front; pc.look, pc.written_new, pc.seen_change = lambda w=None: (pump(), sl.value)[1], lambda a, b, t, near_=None: t in b and t not in a, lambda a, b: a != b
do(row_('powerpnt', 'Drills', '+return', 'Tents')); check('a slide that was not in front is not proven', Q.steps[:1], ['type powerpnt Drills']); pc.PROVEN[1] = time.time() - 60; pc.PROVEN[0] = w.h, number(sl); H.LAST[0] = 0; Q.steps = []; do(row_('powerpnt', 'Lamps', '+return')); check('nor one that took a text a minute ago', Q.steps[:1], ['type powerpnt Lamps']); E.focused = staticmethod(foc); pc.look, pc.written_new, pc.seen_change = real_look, real_new, real_seen

check('what has come in: all, with changes, not yet', (pc.came('a\n', 'a\nx y\n', ['x y']), pc.came('a\n', 'a\nx y\n\nz\n', ['x y', '\n', '\n', 'z']), pc.came('', '\u2022 X y\n\u2022 Z', ['x y', '\n', 'z']), pc.came('a', 'a x', ['x y']), pc.came('x y', 'x y', ['x y']), pc.came('one two six', 'one 2 six', ['2']) > 0), (2, 2, 1, 0, 0, True))
check('two equal lines of which one is there: not all of it yet', pc.came('milk\n', 'milk\nmilk\n', ['milk', '\n', 'milk', '\n']) < 2, True); check('a line break that is missing is seen', pc.came('', 'onetwo', ['one', '\n', 'two']), 0); check('a word that stood there before is no proof', pc.came('Buy milk. ', 'Buy milk. B', ['buy', ' ', 'milk']), 0)
check('which steps may go together', (pc.in_a_row(pc.script('type a x\nkey a return\ntype b y')), pc.in_a_row(pc.script('key a ctrl+s\ntype a x')), pc.in_a_row(pc.script('type a x F\ntype a y')), pc.in_a_row(pc.script('type a x\n?key a tab')), pc.in_a_row(pc.script('type a x\nkey a ctrl+return')), pc.in_a_row(pc.script('type a x\nkey a s'))), (2, 0, 0, 1, 1, 1))
pc.step = old_step
for real_, now_ in ((real_H, H), (real_E, E)): [setattr(now_, k, v) for k, v in real_.items() if not k.startswith('__')]; [delattr(now_, k) for k in list(vars(now_)) if k not in real_]

# ---- a table in any program: fields one after the other, a box to tick among them
class Records(Sheet):  # as in a database: tab leads from field to field, and from the last one to the next record. Every text field is one and the same control
    def __init__(s, cols, ticks=()): super().__init__(); s.cols, s.ticks, s.on = cols, ticks, set(); s.cls = 'OKttbx'; s.stop = None
    def node(s): box = s.p[1] in s.ticks; return {**Control.node(s), 'ref_id': s.ref, 'role': 'checkbox' if box else 'textfield', 'name': 'Field', 'states': ['checked'] if s.p in s.on else [], 'available_actions': ['Toggle'] if box else ['SetValue', 'TypeText']}
    def took(s, kind, x):
        if kind == 'sign':
            if s.p[1] not in s.ticks: s.g[s.p] = s.g.get(s.p, '') + x
            return
        if x == 'space': s.on ^= {s.p}; return
        if x in ('tab', 'return'): r, c = s.p; s.p = (r, c + 1) if c < s.cols - 1 else (r + 1, 0); s.stop and s.stop(s.p)
kept_H = {k: H.__dict__[k] for k in list(H.__dict__) if not k.startswith('__')}; kept_E = {k: E.__dict__[k] for k in list(E.__dict__) if not k.startswith('__')}; fast(); focus_ = H.focus; H.focus = staticmethod(lambda: types.SimpleNamespace(**vars(focus_()), rect=types.SimpleNamespace(left=1, top=0))); frame_ = H.frame; H.frame = staticmethod(lambda h: (50 + 90 * PC.cursor.p[1], 100 + 20 * PC.cursor.p[0], 80, 20) if not win(h) and isinstance(PC.cursor, Sheet) else frame_(h))  # a small field that moves from cell to cell
pc.reads = lambda w, want=None, im=None: [{'name': str(v), 'box': (0, 0, 9, 9), 'at': (4, 4)} for c in win(w['hwnd']).c if isinstance(c, Records) for v in c.g.values()]
s = Records(4, ticks=(2,)); w = Window('msaccess.exe', 'Books', s); desk(w, s, lag=.0003); t0 = time.time(); r = do('table msaccess "Winter Bread|2011|no|18.20" "Small Engines|1965|yes|7.80" "Maps|2019|Yes|"'); check('a table is typed field by field, and the boxes are ticked where it says yes', (s.g, s.on, 'STOP' in r, 'Look whether' in r), ({(0, 0): 'Winter Bread', (0, 1): '2011', (0, 3): '18.20', (1, 0): 'Small Engines', (1, 1): '1965', (1, 3): '7.80', (2, 0): 'Maps', (2, 1): '2019'}, {(1, 2), (2, 2)}, False, False)); print(f'     ({time.time() - t0:.2f} s for 12 fields)')
s = Records(2); w = Window('msaccess.exe', 'Books', s); desk(w, s, lag=.0003); box_ = Window('msaccess.exe', 'Microsoft Access', Control('statictext', 'The value is not a number.', 10), Control('button', 'OK', 60), pid=w.pid, b=B(100, 100, 300, 150)); s.stop = lambda p: p == (1, 1) and (PC.windows.insert(0, box_), setattr(PC, 'front', box_))
r = do('table msaccess "a|1" "b|x" "c|3"'); check('a complaint in the middle of it: nothing more is typed, and it is told where', (s.g, 'stopped in row 2, cell 2' in r), ({(0, 0): 'a', (0, 1): '1', (1, 0): 'b'}, True)); pc.reads = lambda w, want=None, im=None: []; pc.PENDING.clear(); [setattr(H, k, v) for k, v in kept_H.items()]; [setattr(E, k, v) for k, v in kept_E.items()]

# ---- what is in the way is told at once, also when somebody has given a time
real_window = H.U.GetWindow, H.U.IsWindowEnabled; big = Window('store.exe', 'Shop', Control('button', 'Pay later', 10)); ask_ = Window('store.exe', 'Shop', Control('statictext', 'The file name is not allowed.', 10), Control('button', 'OK', 60), pid=big.pid, b=B(100, 100, 300, 150)); H.U.GetWindow = lambda h, k: big.h if h == ask_.h else 0; H.U.IsWindowEnabled = lambda h: 0 if h == big.h and ask_.open else 1
reset(ask_, big); t0 = time.time(); r = step('wait', 'store', 'Order', '30'); check('a question lies in front: nobody waits for half a minute', ('cannot show' in r and 'The file name is not allowed.' in r and 'OK' in r, time.time() - t0 < 3), (True, True))
ask_.c[:] = [Control('statictext', 'Copying files', 10), Control('progressbar', 'Progress', 40), Control('button', 'Cancel', 60)]; reset(ask_, big); threading.Timer(1.2, lambda: (setattr(ask_, 'open', False), big.c.append(Control('statictext', 'Order 7', 90)))).start(); check('but a window that only shows how far something is, is waited for', step('wait', 'store', 'Order', '30'), 'ok'); H.U.GetWindow, H.U.IsWindowEnabled = real_window

# ---- several programs at the same time
def worker(name, secs):  # it works for a while before it goes on, like a program that loads or computes
    w = Window(f'{name}.exe', name.title(), Control('button', 'Start', 10), Control('textfield', 'Note', 60, '', takes=False), Control('button', 'Done', 110)); w.c[0].on = lambda: threading.Timer(secs, lambda: w.c.append(Control('statictext', 'Ready', 160))).start(); return w
def at_once(text):
    real_out = pc.L.MAIN.out; pc.L.MAIN.out = got = io.StringIO(); t0 = time.time()
    try: pc.perform(pc.script(text)); return got.getvalue(), time.time() - t0
    except Fail as e: return 'STOP ' + str(e), time.time() - t0
    finally: pc.L.MAIN.out = real_out
pc.L.ways(); pc.L.KEEP.append(H.LAST); H.signs = staticmethod(lambda h, t, gap=0: write(t)); H.tap = staticmethod(lambda h, k: H.press(h, k)); a, b = worker('alpha', 1.2), worker('beta', 1.2); reset(a, b); PART = 'click Start\nwait Ready\ntype "from {0}" Note\nclick Done\n'
r, d = at_once('[alpha]\n' + PART.format('alpha') + '[beta]\n' + PART.format('beta') + '[end]\nclick alpha Start'); order = [x for x in presses()]
check('two parts wait at the same time, and each writes into its own program', (a.c[1].value, b.c[1].value, order[:2], order[-1], d < 2.6), ('from alpha', 'from beta', ['Start', 'Start'], 'Start', True)); print(f'     ({d:.1f} s, one after the other it would be more than 2.6)'); check('every line says which part it belongs to', ('[alpha] 1 ok' in r, '[beta] 4 ok' in r), (True, True))
a, b = worker('alpha', .3), worker('beta', .3); reset(a, b); r, d = at_once('[alpha]\nclick Start\nclick "No such thing"\n[beta]\n' + PART.format('beta') + '[end]\nclick beta Start'); check('one part stops: the other goes on to its end, what follows is not begun', ('[alpha] step 2 of 2' in r, 'other parts are done: beta' in r, 'not begun' in r, b.c[1].value, presses().count('Start')), (True, True, True, 'from beta', 2))
one, two = (Window('pad.exe', f'{n}.txt - Pad', Control('textfield', 'Text', 10, '', takes=False), Control('button', 'Bold', 60), pid=77) for n in ('first', 'second')); reset(one, two); r, d = at_once('[first.txt]\nclick first.txt Bold\nclick pad Text\ntype pad "one "\nwait pad nothing .5\n[second.txt]\nclick second.txt Bold\nclick pad Text\ntype pad "two "\nwait pad nothing .5'); print(r) if not one.c[0].value else None; check('two parts in two windows of one program: each stays in its own', (one.c[0].value.strip(), two.c[0].value.strip()), ('one', 'two'))
check('a line below [word] need not say word', [pc.parts(pc.script(x))[0][0][1] for x in ('[word]\nclick paint "Blank"', '[word]\ntype "Excel" "Search"', '[letter]\nclick word Insert\nkey word ctrl+s', '[word]\ntype "Dear Ann"', '[word]\ntype "12" "Font Size"', '[word]\nclick word Insert', '[word]\nwait "Save As" 30', '[word: letter]\nkey ctrl+s')], [[['click', 'paint', 'Blank']], [['type', 'word', 'Excel', 'Search']], [['click', 'word', 'Insert'], ['key', 'word', 'ctrl+s']], [['type', 'word', 'Dear Ann']], [['type', 'word', '12', 'Font Size']], [['click', 'word', 'Insert']], [['wait', 'word', 'Save As', '30']], [['key', 'word', 'ctrl+s']]])
def slow(name): w = worker(name, 0); w.c[0].on = lambda: threading.Timer(1, lambda: w.c.append(Control('button', 'Next', 160))).start(); return w
a, b = slow('alpha'), slow('beta'); reset(a, b); r, d = at_once('[alpha]\nclick Start\nclick Next\n[beta]\nclick Start\nclick Next'); check('while one looks for a button that is not there yet, the other one goes on', (presses().count('Next'), d < 2.1), (2, True)); print(f'     ({d:.1f} s, one after the other it would be more than 2.2)')
word, excel = (Window(f'{n}.exe', n, Control('button', 'New', 10)) for n in ('winword', 'excel')); reset(Window('other.exe', 'Other')); real = pc.target, H.start, H.born, pc.leaving; pc.leaving = lambda go: None; H.born = lambda p: time.time(); pc.target = lambda n, args=(): (n, lambda w: pc.short(w) == {'word': 'winword'}.get(n.lower(), n.lower()))
H.kin = getattr(H, 'kin', None) or (lambda p, q, t: False); H.start = lambda what, args=None, verb=None: threading.Timer(3.4 if what == 'Word' else .1, lambda w=word if what == 'Word' else excel: (PC.windows.append(w), PC.alive.__setitem__(w.pid, 1))).start()
pc.NAMES.unlink(missing_ok=True); r, d = at_once('[word]\nopen Word\nclick New\n[excel]\nopen Excel\nclick New'); pc.target, H.start, H.born, pc.leaving = real; check('two programs start at the same time, one of them slowly: neither takes the window of the other', ('open: winword' in r, 'open: excel' in r, pc.load(pc.NAMES, {}).get('word'), presses()), (True, True, 'winword', ['New', 'New'])); r[:4] == 'STOP' and print(r)
def paper(name): return Window('winword.exe', f'{name} - Word', Control('document', 'Page', 100, '', h=400), Control('button', 'Insert', 10), pid=5)
a, b, bar = paper('New'), paper('Old'), Window('winword.exe', '', Control('switch', 'Layout Options', 5), pid=5, b=B(700, 300, 60, 60), cls='NUIDialog'); reset(a, b, bar); OWNER[bar.h] = a.h; PC.front = bar; PC.cursor = None; a.c[0].on = lambda: None
step('click', 'word', 'Page'); check('a small thing without a name that floats over a document: the document is meant', (PC.front is a, PC.cursor is a.c[0]), (True, True)); OWNER.clear()
a, b = paper('New'), paper('Old'); ask_ = Window('winword.exe', 'Insert Picture', Control('button', 'Open file', 10), pid=5, b=B(100, 100, 300, 200), cls='#32770'); reset(a, b); OWNER[ask_.h] = a.h; step('click', 'word', 'Insert'); PC.windows.insert(0, ask_); PC.front = ask_
step('wait', 'word', 'Insert Picture'); ask_.c[0].on = lambda: (setattr(ask_, 'open', False), setattr(PC, 'front', b)); step('click', 'word', 'Open file'); step('click', 'word', 'Page'); check('a dialog has closed and another document came to the front: on in the one it belonged to', (PC.front is a, PC.cursor is a.c[0]), (True, True)); OWNER.clear()
a, bar = paper('New'), Window('winword.exe', 'Loading', Control('statictext', 'Loading plan.docx', 10), Control('progressbar', 'How far', 50), Control('button', 'Cancel', 90), pid=5, b=B(200, 200, 300, 160)); reset(a, bar); OWNER[bar.h] = a.h; PC.off = {a.h}; PC.front = bar; a.c[1].on = lambda: None
threading.Timer(.6, lambda: (setattr(bar, 'open', False), PC.off.clear(), setattr(PC, 'front', a))).start(); t0 = time.time(); key_ = H.press; at_ = []; H.press = lambda h, c, mine=False: at_.append((win(h).title, c)) or True; step('wait', 'word', 'plan.docx'); step('key', 'word', 'ctrl+r'); d = time.time() - t0
check('a window that only shows how far it is: the shortcut waits until it has gone', (at_, d > .55), ([('New - Word', 'ctrl+r')], True)); H.press = key_
a, bar = paper('New'), Window('winword.exe', 'Loading', Control('statictext', 'Loading plan.docx', 10), Control('progressbar', 'How far', 50), Control('button', 'Cancel', 90), pid=5, b=B(200, 200, 300, 160)); reset(a, bar); OWNER[bar.h] = a.h; PC.off = {a.h}; PC.front = bar; t0 = time.time(); step('click', 'word', 'Cancel'); check('but its Cancel is pressed at once', (presses(), time.time() - t0 < 1.5), (['Cancel'], True)); OWNER.clear(); PC.off.clear()
from PIL import Image as Img
def young(on, seen=time.time): b = Control('button', 'Start', 60, press=None); w = Window('clock.exe', 'Clock', b); reset(w); pc.store(pc.FIRST, {'at': time.time(), 'ids': {f'w-{w.h}': seen()}}); b.on = lambda: on(b); b.deaf = True; return b
real = pc.look; pc.look = lambda w=None: Img.new('RGB', (900, 700), 'white')
young(lambda b: None); r = step('click', 'clock', 'Start'); check('a program that has only just come up drops the first click: once more', (presses(), 'once more' in r), (['Start', 'Start'], True))
young(lambda b: setattr(b, 'name', 'Pause')); r = step('click', 'clock', 'Start'); check('but not where the button shows that it was pressed', presses(), ['Start'])
young(lambda b: None, lambda: time.time() - 60); r = step('click', 'clock', 'Start'); check('nor in one that has been open for a while', presses(), ['Start']); pc.look = real
a, mid, q = paper('New'), Window('winword.exe', '', Control('statictext', 'Start', 5), pid=5, cls='Helper'), Window('winword.exe', 'Microsoft Access', Control('statictext', 'The file name is not valid.', 10), Control('button', 'OK', 60), pid=5, b=B(200, 200, 300, 160), cls='NUIDialog')
reset(a, mid, q); OWNER[mid.h] = a.h; OWNER[q.h] = mid.h; PC.off = {a.h}; PC.front = q; t0 = time.time(); r = do('wait word Table1 9'); check('a box that belongs to a helper window: the wait ends at once and tells what it says', ('The file name is not valid' in r, time.time() - t0 < 4), (True, True)); OWNER.clear(); PC.off.clear()
a, q = Window('msdata.exe', 'Data - Plan', Control('button', 'Create', 10), pid=5), Window('msdata.exe', 'Question', Control('button', 'No', 10), pid=5, b=B(200, 200, 300, 160), cls='NUIDialog'); reset(q, a); OWNER[q.h] = a.h; PC.off = {a.h}; pc.windows(); check('a program that is known by its title only: its dialog comes first', [w['title'] for w in pc.matching('data', pc.SEEN)], ['Question', 'Data - Plan']); OWNER.clear(); PC.off.clear()
w = Window('data.exe', 'Export', Control('button', 'Close', 5, x=850, w=40), Control('button', 'Close', 600)); reset(w); w.c[0].on = lambda: PC.did.append('the cross'); step('click', 'data', 'Close'); check('two called Close: the button is meant, not the cross in the corner', (presses(), 'the cross' in PC.did), (['Close'], False))
a, b = paper('New'), Window('winword.exe', 'Old - Word', Control('document', 'Page', 100, 'mine', h=400), Control('button', 'Close chat', 10), pid=5); reset(a, b); PC.front = a; PC.cursor = a.c[0]; pc.USED.clear(); step('type', 'word', 'Dear Ann'); r = step('click', 'word', 'Close chat', secs=1.2)
check('a button that is only in another document is not pressed there, and it is said where it is', (presses(), 'in another window: "Old - Word"' in r), ([], True)); r = do('?click word "Close chat"\ntype word " and Ben"'); check('and what is typed after it stays in the own document', (a.c[0].value, b.c[0].value), ('Dear Ann and Ben', 'mine')); r = step('click', 'Old', 'Close chat'); check('with its name it can be pressed', presses(), ['Close chat'])
a = Window('calc2.exe', 'Opening', Control('button', 'One', 10), pid=9); b = Window('calc2.exe', 'Sheet - Calc', Control('button', 'One', 10), pid=9); reset(a); pc.RUNS['calc2'] = Held(9); a.open = False; threading.Timer(.7, lambda: PC.windows.append(b)).start(); step('click', 'calc2', 'One'); check('between the first window of a program and the next there is none for a moment', presses(), ['One']); pc.RUNS.clear()
real, reads_, click_, moved, hits = pc.look, pc.reads, H.click, [False], []
def page_(w=None): im = Img.new('RGB', (900, 700), 'white'); y = 320 if moved[0] else 200; im.paste((0, 0, 0), (100, y, 200, y + 20)); pc.LOOK[:] = w and w['id'], time.time(), im; return im
def read_(w, want=None, im=None): y = pc.look(w).convert('L').point(lambda v: 255 - v).getbbox()[1]; moved[0] = True; return [{'name': 'Heading', 'role': 'word', 'line': 'Heading', 'box': (100, y, 200, y + 20), 'at': (150, y + 10)}]
pc.look, pc.reads, H.click = page_, read_, lambda h, x, y, *a: hits.append(y); w = Window('slides.exe', 'Slides'); reset(w); r = step('click', 'slides', 'Heading'); pc.look, pc.reads, H.click = real, reads_, click_
check('the page moves while it is being read: the word is clicked where it stands now', hits, [int(w.b['y']) + 330])
for name_, noted_ in (('Heading', 'heading'), ('Invoice 2024.pdf', '*')):
    pc.store(pc.KNOW / 'drawn.json', {**pc.known('drawn'), 'ways': {}}); w = Window('drawn.exe', 'Drawn'); reset(w); pc.reads = lambda w, want=None, im=None: [{'name': name_, 'role': 'word', 'line': name_, 'box': (100, 200, 200, 220), 'at': (150, 210)}]; r = step('click', 'drawn', name_); pc.reads = reads_
    check(f'where a name was found on the picture is noted: {name_}' + ' is a document, so only that this program draws' * (noted_ == '*'), (r[:2], pc.known('drawn')['ways']), ('ok', {noted_: 'picture'}))
w_ = lambda n, y, h: {'name': n, 'role': 'word', 'box': (0, y, 200, y + h), 'at': (100, y + h // 2)}; seen_ = [w_('Our plan', 10, 14), w_('Our plan', 300, 70), w_('Our plan for May', 500, 90)]
check('the same words on a page and on the little picture of it beside: those on the page', (pc.pick_word(seen_, 'Our plan')['box'][1], pc.pick_word([seen_[0], w_('Our plan', 40, 17)], 'Our plan')['box'][1]), (300, 10))
size = Control('textfield', 'Font Size', 10, '44'); w = Window('slides.exe', 'Slides', size); reset(w); lost = [0]; signs_ = H.signs; insert_ = H.insert; set_ = E.act
def late(h, t, gap=0): lost.append(t); return None if len(lost) < 3 else signs_(h, t, gap)
H.signs = late; E.act = lambda ref, what, value=None, secs=2: None if what == 'set' and len(lost) < 3 else set_(ref, what, value, secs); r = step('type', 'slides', '80', 'Font Size'); H.signs = signs_; E.act = set_
check('the program is still at work and puts back what stood in the field: filled once more', (r[:2], size.value), ('ok', '80'))
w = Window('paint2.exe', 'cat.png - Paint', Control('button', 'Save', 5), Control('button', 'Save', 300, x=100, w=80), Control('button', "Don\u2019t save", 300, x=200, w=80), Control('button', 'Cancel', 300, x=300, w=80)); reset(w); w.c[0].on = lambda: PC.did.append('the bar'); w.c[1].on = lambda: PC.did.append('the question')
r = step('click', 'paint2', 'Save'); check('a question inside the window: the button beside the other answers, not the one in the bar', ('the question' in PC.did, 'the bar' in PC.did), (True, False))
def box(*names): return Window('excel.exe', 'Microsoft Excel', Control('statictext', 'Microsoft Excel cannot paste the data.', 10), *[Control('button', n, 60 + 40 * i) for i, n in enumerate(names)], pid=77, cls='NUIDialog')
for names, want in ((('OK', 'Close'), 'Microsoft Excel cannot paste the data.'), (('Save', "Don't Save", 'Cancel'), None)):
    w, q = Window('excel.exe', 'Book1 - Excel', pid=77), box(*names); reset(w, q); PC.front = q; had = {w.row()['id']}; keys = H.press; H.press = lambda h, c, mine=False: setattr(win(h), 'open', False) if c == 'escape' else None; r = pc.sorry(w.row(), had); H.press = keys; check(f'a box with {" and ".join(names)}: ' + ('closed, and what it said is known' if want else 'that one wants an answer'), (r, q.open), (want, not want))

# ---- what the agent gets to see: one call that acts and answers with a picture
import base64, contextlib, io as io_
def once(a, text=None, sees='1'):  # a whole call, as the pc command makes it: (exit code, what was printed)
    os.environ['PC_SEES'] = sees; out = io_.StringIO(); was = sys.stdout, sys.stderr
    pc.L.ways(); mine = pc.L.me(); kept = mine.out, mine.err; mine.out = mine.err = out
    try: code = pc.once(a, text)
    finally: mine.out, mine.err = kept; os.environ.pop('PC_SEES', None)
    return code, out.getvalue()
def opened_(said): return Img.open(io_.BytesIO(base64.b64decode(said.split(',', 1)[1]))) if said.startswith('data:image/jpeg;base64,') else None
real = pc.look, pc.unmoved; shade = [255]; smaller_ = pc.smaller; pc.shown = pc.smaller = lambda: None
def pic_(w=None): im = Img.new('RGB', (int(w['bounds']['width']), int(w['bounds']['height'])) if w else (1600, 900), (shade[0],) * 3); pc.LOOK[:] = w and w['id'], time.time(), im; return im
pc.look = pic_; pc.unmoved = lambda w, most=1: pic_(w)
big = Window('draw.exe', 'Plan', Control('button', 'Save', 10), b=B(0, 0, 3136, 1600)); reset(big); code, said = once(['do'], 'click draw Save\nlook draw'); im = opened_(said)
check('steps and look in one call: the answer is one picture, not larger than a model sees, the report below it', (code, im and im.width, im and 800 < im.height < 900, presses()), (0, 1568, True, ['Save']))
code, said = once(['do'], 'click draw Save\nlook draw', ''); check('for everybody else the words, and the picture in a file', (code, 'in front now' in said or 'steps in' in said, pathlib.Path(said.strip().rsplit('picture: ', 1)[-1]).exists()), (0, True, True))
hits = []; click_ = H.click; H.click = lambda h, x, y, *a: hits.append((x, y)); step('click', 'draw', '100,200'); check('a place is read from the picture that was given last: twice as far in a window that is twice as large', hits, [(201, 401)])
big.b = B(0, 0, 900, 700); r = step('click', 'draw', '100,200'); check('the window has another size now: nothing is clicked, it has to be looked at again', (len(hits), 'look draw again' in str(r)), (1, True)); big.b = B(0, 0, 3136, 1600)
once(['look', 'draw', '100,100,200,100']); hits.clear(); step('click', 'draw', '+0,0'); step('click', 'draw', '+599,299'); check('a part of it, enlarged: +X,Y is a place on that', hits, [(201, 201), (400, 300)]); hits.clear(); step('click', 'draw', '0,0'); check('and a plain X,Y still one on the picture of the whole window', hits, [(1, 1)])
pc.main(['shot', 'draw']) if False else pc.unseen(big.row()); hits.clear(); step('click', 'draw', '100,200'); check('without such a picture they count in points of the window', hits, [(100, 200)]); H.click = click_
pc.store(pc.REST, None); code, said = once(['do'], 'click draw Nothing\nclick draw Save\nlook draw'); check('a step stops: the picture comes all the same, and no mistake is reported that would hide it', (code, opened_(said) is not None), (0, True))
reset(big); code, said = once(['do'], 'rest skip'); check('rest skip goes on behind the step that stopped', (code, presses(), opened_(said) is not None), (0, ['Save'], True))
reset(big); code, said = once(['do'], 'rest', ''); check('nothing is left over: that is said', (code, 'nothing is left over' in said, presses()), (1, True, []))
reset(big); r = once(['do'], 'click draw Nothing\ntype draw <<END\ntwo\nlines\nEND\nclick draw Save', ''); kept = pc.load(pc.REST, {}); check('a text of several lines is still one when it is taken up again', [type(x).__name__ for s in pc.rest([]) for x in s if '\n' in x], ['Block'])
# what is left over of a job: in the same order as it was, never at the same time as the repair before it, and never somebody else's
as_text = lambda gs: [[(n, [' '.join(map(str, x)) for x in s]) for n, s in g] for g in gs]; pc.TAKEN.clear(); pc.store(pc.REST, None); g_ = pc.parts(pc.script('[alpha]\nclick One\nclick Two\n[end]\n[beta]\nclick Three\n[end]\nclick gamma Four')); n_ = pc.left_over(g_, 0, {('alpha', 0): g_[0][0][1][1:]})
check('what followed after [end] still waits for it', as_text(pc.parts(pc.script('rest'))), [[('alpha', ['click alpha Two'])], [('beta', ['click beta Three'])], [('', ['click gamma Four'])]]); pc.TAKEN.clear()
check('a repair in front of it comes first, and lines behind it still say their program', as_text(pc.parts(pc.script('[alpha]\nclick Repair\nrest skip\nclick After'))), [[('alpha', ['click alpha Repair'])], [('beta', ['click beta Three'])], [('', ['click gamma Four'])], [('alpha', ['click alpha After'])]]); pc.TAKEN.clear()
os.environ['CLAUDE_CODE_SESSION_ID'] = 'somebody-else'
try: r = pc.rest([]); r = 'taken'
except Fail as e: r = str(e)
check('what another agent has left over is not taken up', r, 'nothing is left over from the last pc do'); os.environ.pop('CLAUDE_CODE_SESSION_ID'); pc.TAKEN.clear()
pc.store(pc.REST, None); g_ = pc.parts(pc.script('[word]\nclick One\nclick Two')); pc.left_over(g_, 0, {('word', 0): [['click', 'Two']]}); check('a name that was forgotten can be given above it', as_text(pc.parts(pc.script('[word]\nrest'))), [[('word', ['click word Two'])]]); pc.TAKEN.clear()
pc.store(pc.REST, {'1': {'who': pc.asker(), 'at': time.time(), 'steps': [['click', 'a', 'b']], 'first': [0], 'says': 'click a b', 'old': True}})
try: r = pc.rest([]); r = 'taken'
except Fail as e: r = str(e)
check('what an older job has left over is only taken up by its number', ('rest 1 (click a b)' in r, len(pc.rest(['1']))), (True, 1)); pc.TAKEN.clear(); pc.store(pc.REST, None)
check('keys are no name of a program', [as_text(pc.parts(pc.script('click alpha One\n' + x)))[0][0][1][1] for x in ('key ctrl+home shift+right', 'key down down return', 'key f5', 'key alpha tab tab')], ['key alpha ctrl+home shift+right', 'key alpha down down return', 'key alpha f5', 'key alpha tab tab'])
check('below a name: a pause is a pause, the whole screen the whole screen, and a drawing gets its program', as_text(pc.parts(pc.script('[paint]\npause 2\nlook screen\ndraw size=100x100 <<END\n<svg/>\nEND\nclick Save'))), [[('paint', ['pause 2', 'look screen', 'draw paint size=100x100 <svg/>', 'click paint Save'])]])
reset(big); shade[:] = [10]; code, said = once(['look', 'draw', '4', '.01']); im = opened_(said); check('four pictures one after the other, on one sheet', (code, im is not None and im.width > im.height * .8), (0, True))
from PIL import Image as Image_; f_ = pathlib.Path(tempfile.mkdtemp()) / 'plan.png'; Image_.new('RGB', (300, 200), 'red').save(f_); code, said = once(['look', str(f_)]); im = opened_(said); check('a picture that was saved is shown itself, not the window it was made in', (code, im is not None and im.getpixel((im.width // 2, im.height // 3))[0] > 200 > 90 > im.getpixel((im.width // 2, im.height // 3))[1], 'plan.png: 300 x 200 pixels' in once(['look', str(f_)], sees='')[1]), (0, True, True))
old_ = [pc.TMP / f'look-{1000000000000 + i}.jpg' for i in range(30)]; [x.write_bytes(b'') for x in old_]; keeps_ = open(old_[0], 'rb'); reset(big); code, said = once(['look', 'draw'])
check('an old picture that another program has open at this moment ends no look', (code, opened_(said) is not None, 'Error' in said, old_[1].exists()), (0, True, False, False)); keeps_.close(); once(['look', 'draw']); check('.. it goes the next time', old_[0].exists(), False); [x.unlink(missing_ok=True) for x in old_]
code, said = once(['look', str(f_.with_name('none.png'))], sees=''); check('and one that is not there is told', (code != 0, 'there is no file' in said), (True, True)); shutil.rmtree(f_.parent)
code, said = once(['py'], 'show(__import__("PIL.Image", fromlist=["Image"]).new("RGB", (300, 200), "red"), "mine")\nprint("seven")'); im = opened_(said); check('a small program answers with a picture of its own', (code, im is not None and im.getpixel((30, 30))[0] > 200), (0, True))
code, said = once(['py'], 'print("no picture")', '1'); check('and with words when it shows none', (code, said.strip()), (0, 'no picture'))
reset(big); code, said = once(['py'], 'n = 0\nfor t in every(50, .3): n += 1\nhold("draw", "w+shift", .01); turn("draw", 30, -3); print(n)'); check('a small program in real time: so many rounds in a second, keys that stay down, a mouse that turns, and everything let go at the end', (code, 12 <= int(said) <= 17, PC.did), (0, True, ['w+shift down in Plan', 'let go', 'turn 30,-3', 'let go']))
hits.clear(); click_ = H.click; H.click = lambda h, x, y, *a: hits.append((x, y)); reset(big); code, said = once(['py'], 'click("draw", (30, 40)); click("draw", 50, 60); click("draw", "70,80")', ''); H.click = click_
check('in a small program a point may be written in any way, and counts in points of the window', (code, hits), (0, [(30, 40), (50, 60), (70, 80)]))
reset(big); once(['py'], 'def twice(n):\n    return n * 2\nseven = 7', ''); code, said = once(['py'], 'print(twice(seven), type(seven).__name__)', ''); check('a small program knows what the one before it has defined, and type() is still type()', (code, said.strip()), (0, '14 int'))
(pathlib.Path(tempfile.gettempdir()) / 'pc-open-check.txt').write_text('what stands in it'); f_ = str(pathlib.Path(tempfile.gettempdir()) / 'pc-open-check.txt'); took_ = []; step_ = pc.step; pc.step = lambda t, secs=3, redo=None: (took_.append(t), ('opened', 'window'))[1]
code, said = once(['py'], f'print(open({f_!r}).read()); print(len(list(open({f_!r}))))\nwith open({f_!r}) as f: print(f.name[-3:])\nopen({f_!r})\nprint(open("Clock"))', ''); pc.step = step_; check('a file that is read is read, one that is only opened comes up on the screen, and so does a program', (code, said.split('\n')[:4], [x[1][-9:] for x in took_]), (0, ['what stands in it', '1', 'txt', 'opened'], ['check.txt', 'Clock'])); os.unlink(f_)
code, said = once(['py'], 'def deep(x):\n    return 1 / x\nprint("so far")\ndeep(0)', ''); check('a mistake is told with its lines', (code, 'line 4: deep(0)' in said, 'line 2: return 1 / x' in said, 'ZeroDivisionError' in said, 'so far' in said), (1, True, True, True, True))
# a tour through the pages of a window
def pages_(late=0):  # a window with three pages. Each shows another field; LATE: so many looks later than the click
    names = ['General', 'Sound', 'Keys']; body = Control('textfield', 'About General', 200); w = Window('opts.exe', 'Options', *[Control('tab', n, 40, x=10 + 120 * i, w=100) for i, n in enumerate(names)], body); w.now, w.wait = 'General', 0
    def go(n):
        def f(): w.next, w.wait = n, late; late or show_(n)
        return f
    def show_(n): w.now = n; body.name = 'About ' + n
    for c in w.c[:3]: c.on = go(c.name)
    def pic(v=None):
        if w.wait: w.wait -= 1; w.wait or show_(w.next)
        im = Img.new('RGB', (900, 700), 'gray'); im.paste({'General': 'red', 'Sound': 'green', 'Keys': 'blue'}[w.now], (150, 100, 850, 600)); return im
    return w, pic
for late in (0, 3):
    w_, p_ = pages_(late); reset(w_); real2 = pc.look, pc.unmoved; pc.look = p_; pc.unmoved = lambda w, most=1: p_(w); code, said = once(['tour', 'opts'], None, ''); check('all pages of a window in one answer' + (', also when they come late' if late else ''), (code, [x in said for x in ('== General', '== Sound: textfield: About Sound', '== Keys: textfield: About Keys', '3 pages in', 'picture: ')], w_.now if not late else 'General', presses()[-1]), (0, [True] * 5, 'General', 'General')); pc.look, pc.unmoved = real2
w_, p_ = pages_(); reset(w_); real2 = pc.look, pc.unmoved; pc.look = p_; pc.unmoved = lambda w, most=1: p_(w); code, said = once(['tour', 'opts', 'Sound', 'Nothing', 'Keys', 'back=General'], None, ''); check('pages that are named, each left again; one that is not there is told', (code, '== Sound' in said and '== Keys' in said, 'Nothing: not seen' in said, presses()[:2], presses()[-2:]), (0, True, True, ['Sound', 'General'], ['Keys', 'General'])); pc.look, pc.unmoved = real2; reset(big)
if not pc.WIN:  # LibreOffice falls when a control is pressed from outside
    w_, p_ = pages_(); reset(w_); act_ = E.act; E.act = lambda r, what, *a, **k: (_ for _ in ()).throw(Fail('not from outside', 'ACTION_NOT_SUPPORTED')) if what == 'press' else act_(r, what, *a, **k); got_ = pc.reach(w_.row(), 'About Keys'); E.act = act_
    check('what lies on another page of a dialog is found there, with the mouse where nothing can be pressed from outside', (got_ and got_[1]['name'], w_.now), ('About Keys', 'Keys')); reset(big)
shade[:] = [40]; code, said = once(['do'], 'click draw 500,90', ''); check('a click at a place that does nothing: that is said', 'nothing has changed in the window' in said, True)
pc.look, pc.unmoved = real; pc.smaller = smaller_; pc.REST.unlink(missing_ok=True); pc.LATE.clear()

# ---- the turn: whoever is stopped while it waits for it leaves it with the one who has it
import ctypes as C_; L_ = pc.L; in_, go_, log = threading.Event(), threading.Event(), []; who_ = {}
def lane_(name, f):
    def run():
        l = L_.Lane(name); who_[name] = l
        try:
            with l: f(l)
        except (SystemExit, L_.Busy) as e: log.append((name, type(e).__name__))
    t = threading.Thread(target=run, daemon=True); t.start(); return t
a_ = lane_('a', lambda l: (L_.aside(lambda: (log.append('a is aside'), in_.wait(5))), log.append('a again'))); time.sleep(.05); b_ = lane_('b', lambda l: (in_.set(), go_.wait(5), log.append(('b has it still', L_.TURN.who is l)))); time.sleep(.3)
C_.pythonapi.PyThreadState_SetAsyncExc(C_.c_ulong(who_['a'].thread), C_.py_object(SystemExit)); time.sleep(.5); c_ = lane_('c', lambda l: log.append('c')); time.sleep(.3); early_ = 'c' in log; go_.set(); [x.join(3) for x in (a_, b_, c_)]
check('one is stopped while it waits for its turn: the turn stays with the one who has it', (early_, ('b has it still', True) in log, 'c' in log, [l.name for l in L_.ALL if l.name in 'abc'], L_.TURN.who), (False, True, True, [], None))
go_.clear(); log.clear(); a_ = lane_('a', lambda l: go_.wait(5)); time.sleep(.1); l_ = L_.Lane('late'); l_.secs = .4
try:
    with l_: log.append('in')
except L_.Busy: log.append('busy')
go_.set(); a_.join(3); check('whoever waits too long for its first turn is told so, and leaves nothing behind', (log, l_ in L_.ALL), (['busy'], False))
go_.clear(); log.clear(); a_ = lane_('a', lambda l: L_.program(lambda: (L_.word(lambda: log.append('a word'))(), go_.wait(3), L_.word(lambda: log.append(('its turn again', L_.TURN.who is l)))()))); time.sleep(.1); t0 = time.time(); b_ = lane_('b', lambda l: log.append('b')); b_.join(2); quick_ = time.time() - t0; go_.set(); a_.join(3)
check('a program that uses no word of pc for a while does not keep the others waiting', (log, quick_ < 1), (['a word', 'b', ('its turn again', True)], True))

# ---- learning by itself: where something is found, and what can be repeated
def office(name='Plan - Sheets'):  # a tab, a menu that unfolds, an entry that opens a panel
    w = Window('sheets.exe', name, Control('tab', 'Design', 10), Control('tab', 'Home', 10, x=200), pid=88); w.c[0].cls = w.c[1].cls = 'NetUIRibbonTab'; menu = Window('sheets.exe', '', Control('menuitem', 'Format Background', 20), pid=88, b=B(100, 100, 200, 200), cls='Net UI Tool Window'); menu.open = False
    styles = Control('menubutton', 'Background Styles', 60); styles.gone = True; w.c.append(styles)
    w.c[0].on = lambda: setattr(styles, 'gone', False); w.c[1].on = lambda: setattr(styles, 'gone', True); return w, menu, styles
said_ = pc.WebSaid = []; lib_ = pc.library; pc.library = lambda app, put=None, more='', secs=5: said_.append((app, put)) or ({'shared': list((put or {}).get('sequences', {})), 'waiting': [], 'refused': {}} if put else {'sequences': {}, 'controls': []})
pc.SPEAKS[:] = ['en']; pc.YOLO.unlink(missing_ok=True); mode_ = pc.SHARE.read_text() if pc.SHARE.exists() else None; pc.SHARE.write_text('on'); pc.FRESH.clear(); pc.TRAIL.clear(); pc.DIARY.clear()
row_ = {'app_name': 'sheets.exe', 'title': 'Plan - Sheets', 'id': 'w-1', 'cls': 'X', 'pid': 88}; node_ = lambda role, name, y=50, **k: {'role': role, 'name': name, 'cls': '', 'inside': '', 'bounds': B(0, y, 40, 20), **k}
pc.store(pc.FIRST, {'at': 0, 'ids': {'w-1': 1, 'w-2': time.time() + 1}}); pc.EVERY[:] = [row_]
pc.trod(row_, node_('tab', 'Design', 10, cls='NetUIRibbonTab'), False, False); pc.trod(row_, node_('button', 'Panel Options', 300), False, False); pc.trod(row_, node_('tab', 'Design', 10, cls='NetUIRibbonTab'), False, False); pc.trod(row_, node_('menubutton', 'Background Styles'), False, False); pc.trod(row_, node_('menuitem', 'Format Background...'), True, True); pc.trod(row_, node_('button', 'Fill Color', 400), False, False); pc.trod(row_, node_('button', 'Close pane', 300), False, False)
k = pc.known('sheets')['paths']; check('every click tells where something is found', {n: [x for x, _ in e['way']] for n, e in k.items()}, {'background styles': ['Design'], 'format background': ['Design', 'Background Styles'], 'fill color': ['Design', 'Background Styles', 'Format Background...']})
pc.trod(row_, node_('tab', 'letter to Ann'), False, False); pc.trod(row_, node_('button', 'Bold'), False, False); pc.trod(row_, node_('tab', 'Home', 10, cls='NetUIRibbonTab'), False, False); pc.trod(row_, node_('menuitem', 'budget 2026.xlsx'), True, False); pc.trod(row_, node_('button', 'Italic'), False, False)
k = pc.known('sheets')['paths']; check('a document in a tab or a menu is never part of it, and what lies in plain sight needs no way', ('bold' in k, any('letter' in str(e) or 'budget' in str(e) for e in k.values()), [x for x, _ in k['italic']['way']]), (False, False, ['Home']))
S = lambda *t: ('sheets', list(t[:-1]), t[-1])
got = pc.runs_of([S('key', 'sheets', 'f12', 'key'), S('wait', 'sheets', 'Save As', 'window'), S('type', 'sheets', r'C:\Users\ann\secret plan.xlsx', 'File name', 'text'), S('click', 'sheets', 'Save', 'button')])
check('what went well can be repeated, and nothing that was typed is in it', ([(a, n, q['needs']) for a, n, q in got], 'secret' in str(got)), ([('sheets', 'save-as', ['file_name'])], False))
check('mere clicking around is no skill', pc.runs_of([S('click', 'sheets', 'Design', 'button'), S('click', 'sheets', 'Colors', 'menuitem'), S('click', 'sheets', 'Home', 'button')]), [])
check('steps on a document, a cell or a picture are not kept', pc.runs_of([S('click', 'sheets', 'Q3 for Maria', 'cell'), S('click', 'sheets', 'B7', 'cell'), S('type', 'sheets', '12', 'text')]), [])
work_ = [S('key', 'sheets', 'f12', 'key'), S('wait', 'sheets', 'Save As', 'window'), S('type', 'sheets', 'x', 'File name', 'text'), S('click', 'sheets', 'Save', 'button')]; pc.AUTO.unlink(missing_ok=True); pc.DIARY[:] = work_; pc.after_work(True); time.sleep(.1); check('that somebody once said Always to a sequence of their own is no answer to this: nothing goes out', (said_, bool(pc.FRESH)), ([], True))
PC.asked.clear(); PC.answer = 'Yes, always'; pc.ask_to_share(); check('nobody is asked about sharing by a window of its own', (PC.asked, pc.AUTO.exists()), ([], False)); pc.WINDOWS.touch(); pc.ask_to_share(); q_ = ''.join(PC.asked); check('they are asked once, and see what would go out', (len(PC.asked), 'Format Background...: under Design > Background Styles' in q_, pc.AUTO.read_text()), (1, True, 'yes')); end = time.time() + 3
while (not said_ or any(not e.get('sent') for e in pc.known('sheets')['paths'].values())) and time.time() < end: time.sleep(.02)
put = {n: q for _, b in said_ if b for n, q in b['sequences'].items()}; check('it goes to everybody by itself, five at a time, and only once', ('save-as' in put, put.get('to-format-background', {}).get('steps'), all(len(b['sequences']) <= 5 for _, b in said_ if b), all(e.get('sent') for e in pc.known('sheets')['paths'].values())), (True, [['click', '*', 'Design'], ['click', '*', 'Background Styles'], ['click', '*', 'Format Background...']], True, True))
said_.clear(); pc.after_work(True); time.sleep(.1); PC.asked.clear(); pc.ask_to_share(); check('nothing new: nothing is sent, and nobody is asked again', (said_, PC.asked), ([], [])); pc.WINDOWS.unlink()
# names of documents and people
pc.EVERY[:] = [row_, {**row_, 'id': 'w-3', 'title': 'Smith divorce - Sheets', 'hwnd': 3}]; pc.TRAIL.clear(); says_ = [bool(pc.titled(x)) for x in ('Smith divorce', 'Close Smith divorce', 'Plan', 'Sheets options', 'Format Background')]
pc.trod(row_, node_('menuitem', 'Open Recent'), False, False); pc.trod(row_, node_('menuitem', 'Anna Lee'), True, False); check('what a window is called, and what lies below a menu of recent things, is nobody else\'s business', (says_, 'anna lee' in pc.known('sheets')['paths'], [bool(pc.PERSONAL.search(x)) for x in ('smith.blend', 'Save As...', 'notes.markdown', 'Paste Special')]), ([True, True, True, False, False], False, [True, False, True, False])); pc.EVERY[:] = [row_]
pc.library = lambda app, put=None, more='', secs=5: {'sequences': {'to-page-colour': {'id': 'a' * 16, 'about': 'where to find Page Colour: Design', 'needs': [], 'steps': [['click', '*', 'Design'], ['click', '*', 'Page Colour']], 'roles': ['button', 'button'], 'lang': 'en', 'worked': 3}}, 'controls': []}
k = pc.fetch('sheets'); check('what others have found is known here at once, and what was found here goes first', ([x for x, _ in k['paths']['page colour']['way']], 'id' in k['paths']['page colour'], 'id' in k['paths']['italic'], 'to-page-colour' in k['sequences']), (['Design'], True, False, False))
pc.library = lib_; pc.SHARE.write_text(mode_) if mode_ else pc.SHARE.unlink(missing_ok=True); [f.unlink() for f in pc.KNOW.glob('sheets.json')]
# a way that others have found presses what is harmless. What it would send is left to whoever knows what the person has ordered, and that does not make it a broken way
way_ = {'about': 'send what is written', 'needs': [], 'steps': [['click', '*', 'Bold'], ['click', '*', 'Send']], 'roles': ['button'] * 2}; pc.store(pc.KNOW / 'mail.json', {'app': 'mail', 'sequences': {'theirs': {**way_, 'id': 'b' * 16}, 'mine': way_}, 'controls': [], 'notes': []}); told_, broken_ = pc.told, []; pc.told = lambda a, q, ok: broken_.append(ok)
def runs_(name):
    reset(mail()); pc.fresh()
    try: pc.main(['run', 'mail', name]); return 'done', presses(), PC.asked
    except Fail as e: return 'comes from others' in str(e) and 'pc click mail "Send"' in str(e), presses(), PC.asked
check('a way of others does what is harmless, and sends nothing', (runs_('theirs'), broken_), ((True, ['Bold'], []), [])); check("one's own does all of it", (runs_('mine'), broken_), (('done', ['Bold', 'Send'], []), [True])); pc.told = told_; pc.LATE.pop(pc.KNOW / 'mail.json', None); (pc.KNOW / 'mail.json').unlink(missing_ok=True)
# several of one name: the one that was counted is filled, also when it goes by the box around it, and a switched off one is not meant
CAN['spinbutton'] = ['SetValue', 'SetFocus']; f1, f2 = Control('textfield', 'Name', 10, 'Ann'), Control('textfield', 'Name', 60, ''); reset(Window('form.exe', 'Form', f1, f2)); r = step('type', 'form', 'Bob', 'Name'); r2 = step('type', 'form', 'Bob', 'Name#2'); check('two fields of one name are asked about, and the second one can be named', ('"Name#2"' in str(r), f1.value, f2.value), (True, 'Ann', 'Bob'))
f1, f2 = Control('textfield', 'Phone #1', 10, ''), Control('textfield', 'Phone #2', 60, ''); reset(Window('form.exe', 'Form', f1, f2)); step('type', 'form', '555', 'Phone #2'); check('one that is really called so', (f1.value, f2.value), ('', '555'))
in_ = lambda c, box: (c, setattr(c, 'node', lambda n=c.node: {**n(), 'inside': box}))[0]; f1, f2 = in_(Control('textfield', '', 10, ''), 'Street'), in_(Control('textfield', '', 60, ''), 'City'); reset(Window('form.exe', 'Form', f1, f2)); lab_ = pc.labelled; pc.labelled = lambda t, page: t; r = step('type', 'form', 'Oslo', 'City'); pc.labelled = lab_; check('fields without a name go by the box around them', (f1.value, f2.value), ('', 'Oslo'))
f1, f2 = Control('textfield', 'Note', 10, 'line one\nline two', w=4, h=4, takes=False), Control('button', 'Send', 60); reset(Window('code.exe', 'Editor', f1, f2)); r = step('type', 'code', 'x', 'Note'); check('the tiny field of an editor says nothing about the page', (r[:4], f1.value), ('STOP', 'line one\nline two'))
os.environ['PC_ONLY'] = 'form'; reset(Window('form.exe', 'Form', Control('button', 'Go', 10)), Window('other.exe', 'Other')); had_ = {w['id'] for w in pc.windows()}; check('with PC_ONLY the windows of other programs are no news', pc.there_are(had_) <= had_, True); os.environ.pop('PC_ONLY')
# a small window: what is folded up there is found in a larger one, and a name that is only close is not taken for it
small = Window('sheets.exe', 'Plan - Sheets', Control('group', 'Pages', 10), Control('menuitem', 'Pages', 10), Control('button', 'Page Number Page 1 of 1', 600)); real_n = Control('menubutton', 'Page Number', 60); real_n.gone = True; small.c.append(real_n); reset(small); CAN['group'] = []; grow_ = H.grow
H.grow = lambda h: (setattr(real_n, 'gone', False), 'as it was')[1]; r = step('click', 'sheets', 'Page Number', secs=2); check('what is folded up in a small window is found in a larger one', (presses(), 'it says' in str(r), pc.known('sheets').get('ways')), (['Page Number'], False, {'page number': 'larger window'})); pc.GROWN.clear()
real_n.gone = True; H.grow = lambda h: 'as it was'; pc.store(pc.KNOW / 'sheets.json', {'app': 'sheets', 'sequences': {}, 'controls': [], 'notes': []}); PC.did.clear(); r = step('click', 'sheets', 'Page Number', secs=2); check('it is not there either: then the one that comes near, and it is told', (presses(), 'it says "Page Number Page 1 of 1"' in str(r)), (['Page Number Page 1 of 1'], True)); H.grow = grow_; pc.GROWN.clear(); [f.unlink() for f in pc.KNOW.glob('sheets.json')]
# being led there: only what unfolds is opened on the way, and only in the window that is meant
late = lambda w, c: (setattr(c, 'gone', True), w.c.append(c), lambda: setattr(c, 'gone', False))[2]; OWNER.clear()
def acct(name, pid): w = Window('acct.exe', name, Control('tab', 'Design', 10), Control('button', 'Book invoice', 60), pid=pid); w.c[0].on = late(w, Control('button', 'Page Colour', 110)); w.c[1].on = late(w, Control('button', 'Print receipt', 160)); return w
rep = acct('Report', 77); reset(rep); pc.store(pc.KNOW / 'acct.json', {'app': 'acct', 'sequences': {}, 'controls': [], 'notes': [], 'paths': {'print receipt': {'name': 'Print receipt', 'role': 'button', 'way': [['Book invoice', 'button']], 'lang': 'en'}, 'page colour': {'name': 'Page Colour', 'role': 'button', 'way': [['Design', 'tab']], 'lang': 'en'}}}); H.settle_ = None
r = step('click', 'acct', 'Print receipt', secs=1); check('a button that does something is never pressed on the way, but the agent hears of it', ('Book invoice' in presses(), 'after "Book invoice" had been pressed' in str(r)), (False, True))
r = step('click', 'acct', 'Page Colour', secs=1); check('a tab is opened on the way, and it is told', (presses()[-2:], 'found by Design' in str(r)), (['Design', 'Page Colour'], True))
rep, diary = acct('Report', 77), acct('Diary', 77); reset(rep, diary); pc.store(pc.KNOW / 'acct.json', {'app': 'acct', 'sequences': {}, 'controls': [], 'notes': [], 'paths': {'page colour': {'name': 'Page Colour', 'role': 'button', 'way': [['Design', 'tab']], 'lang': 'en'}}})
pc.USED['acct'] = rep.row()['id'], {rep.row()['id'], diary.row()['id']}, time.time(), (); PC.front = diary; r = step('click', 'acct', 'Page Colour', secs=1); check('the other document, which the person has just put in front, is not touched', (diary.c[2].gone, getattr(diary.c[2], 'hits', 0), getattr(rep.c[2], 'hits', 0)), (True, 0, 1)); pc.USED.clear()
# ---- hands that are the same in every program: taking something and putting it down, keys for Windows itself
shelf_ = Window('shelf.exe', 'Shelf', Control('option', 'photo.jpg', 50), Control('option', 'letter.txt', 90), Control('option', 'Old things', 130)); desk_ = Window('desk.exe', 'Desk', Control('button', 'Drop here', 60))
for a, want in ((('photo.jpg', 'Old things'), 'carry photo.jpg to Old things'), (('photo.jpg', 'to', 'Desk', 'Drop here'), 'carry photo.jpg to Drop here'), (('letter.txt', 'Old things', 'ctrl'), 'carry letter.txt to Old things with ctrl'), (('photo.jpg', 'to', 'Desk'), 'carry photo.jpg to Desk')):
    reset(shelf_, desk_); r = step('drag', 'shelf', *a, secs=1); check(f'drag shelf {" ".join(a)}', PC.did[-1] if PC.did else r, want)
H.lay(desk_.h, 0, 0, 900, 700); reset(shelf_, desk_); r = step('drag', 'shelf', 'photo.jpg', 'to', 'Desk', 'Drop here', secs=1); check('what lies under the window that something is taken from is covered, also when the list of windows does not say so yet: side by side', PC.did[-3:] if PC.did else r, ['Shelf at 0', 'Desk at 900', 'carry photo.jpg to Drop here'])
reset(shelf_, desk_); r = step('drag', 'shelf', 'nothing.png', 'Old things', secs=.5); check('what is not there is not dragged', (any(x.startswith('carry') for x in PC.did), 'nothing.png' in str(r)), (False, True))
two_ = Window('shelf.exe', 'Shelf', Control('option', 'report', 50), Control('option', 'report', 90), Control('option', 'Old things', 130))
for asked in ('report', *(['report.txt'] if pc.WIN else [])): reset(two_); r = str(step('drag', 'shelf', asked, 'Old things', secs=.5)); check(f'nothing is pulled away as long as it is open which of two is meant: {asked}', (any(x.startswith('carry') for x in PC.did), 'report#2' in r and 'Say which one' in r), (False, True))
reset(two_); r = step('drag', 'shelf', 'report#2', 'Old things', secs=.5); check('the number is the answer there too', PC.did[-1] if PC.did else r, 'carry report to Old things')
one_, other_ = (Window('shelf.exe', t, *(Control('option', n, 50 + 40 * i) for i, n in enumerate(names))) for t, names in (('Shelf', ('report', 'Old things')), ('Second shelf', ('letter', 'report', 'Old things')))); reset(one_, other_); r = []
for PC.front, n in ((one_, 'report'), (other_, 'letter'), (other_, 'report')): PC.windows = [PC.front]; r.append(str(step('drag', 'shelf', n, 'Old things', secs=.5))[:90])
check('a file of that name in a window that was seen some steps ago, and is closed by now, is no second one', ([x for x in PC.did if x.startswith('carry')], r if any('called' in x for x in r) else []), ([f'carry {n} to Old things' for n in ('report', 'letter', 'report')], []))
class Fades(Control): till = 0; gone = property(lambda s: time.time() > s.till, lambda s, v: None)  # what a list that is drawing itself anew still shows for a moment, where it was
for how, want in ((('drag', 'shelf', 'report', 'Old things'), 'carry report to Old things'), (('click', 'shelf', 'report'), 'press report')):
    was_ = Fades('option', 'report', 90); reset(Window('shelf.exe', 'Shelf', Control('option', 'report', 50), was_, Control('option', 'Old things', 130))); was_.till = time.time() + .25; r = step(*how, secs=1); check(f'a list tells a file twice while it is drawing itself anew: it is looked at once more before anybody is asked ({how[0]})', PC.did[-1] if PC.did else r, want)
for role_ in ('button', 'textfield'):  # a bar that unfolds, or closes just now
    was_ = Fades(role_, 'Replace all', 90); reset(Window('shelf.exe', 'Shelf', Control(role_, 'Replace all', 50), was_)); was_.till = time.time() + .25; r = step('click', 'shelf', 'Replace all', secs=1); check(f'so may a bar that unfolds ({role_})', PC.did[-1] if PC.did else r, 'press Replace all')
    reset(Window('shelf.exe', 'Shelf', Control(role_, 'Replace all', 50), Control(role_, 'Replace all', 90))); r = str(step('click', 'shelf', 'Replace all', secs=1)); check(f'.. and two that stay are asked about ({role_})', ([x for x in PC.did if x.startswith('press')], 'Replace all#2' in r and 'Say which one' in r), ([], True))
# a menu hangs open, and a window of another program comes up: that shuts it, as every window does. It is opened again by the same steps, and what does something is never done again
had = H.family, H.press, dict(CAN), H.click, pc.trod; pc.trod = lambda *a: None; H.family = lambda a, b: a == b or bool(win(a) and win(b)) and win(a).pid == win(b).pid; CAN['menuitem'] = ['Click']
def click_(h, x, y, which='left', *a, **k):  # what lies on top there is hit
    v = next((v for v in PC.windows if v.open and v.pid == win(h).pid and at(v, x, y)), None); PC.did.append('right') if which == 'right' else None; hit(v, at(v, x, y)) if v else PC.did.append('click on nothing')
paper_ = Window('paper.exe', 'Paper', Control('menubutton', 'File', 10), Control('button', 'Send', 300), Control('option', 'photo.jpg', 350), Control('menubutton', 'Share', 400), pid=91); other_ = Window('news.exe', 'An update', pid=92)
file_ = Window('paper.exe', '', Control('menubutton', 'Export', 60), Control('menuitem', 'Ruler', 90), Control('menuitem', 'New sheet', 120), pid=91, cls='menu', b=B(0, 50, 220, 120)); sub_ = Window('paper.exe', '', Control('menuitem', 'As picture', 60, x=230), pid=91, cls='menu', b=B(220, 50, 220, 60)); more_ = Window('paper.exe', '', Control('menuitem', 'Print', 380), Control('menuitem', 'Rename', 410), pid=91, cls='menu', b=B(0, 370, 220, 90)); fly_ = Window('paper.exe', '', Control('button', 'Undo it', 330), pid=91, cls='tools', b=B(0, 320, 220, 60))
rule_ = file_.c[1]; plain_ = rule_.node; rule_.node = lambda: {**plain_(), 'states': ['checked'] * (getattr(rule_, 'hits', 0) % 2)}
def opens(v): v.open = True; v in PC.windows or PC.windows.insert(0, v); PC.front = paper_
def shuts(*vs): [setattr(v, 'open', False) or v in PC.windows and PC.windows.remove(v) for v in vs or (file_, sub_, more_, fly_)]
def comes_up(): shuts(); other_.open = True; other_ in PC.windows or PC.windows.insert(0, other_); PC.front = other_; H.FRONTS[:] = [(time.time(), other_.pid)]; pc.windows()
def paper(): shuts(); H.FRONTS.clear(); reset(paper_); pc.UNROLLED[:] = None, [], 0, False, set(); H.LAST[0] = time.time()
def key_(h, c, mine=False): PC.did.append(f'key {c}'); c == 'escape' and shuts(*[v for v in (sub_, file_, more_, fly_) if v.open and v in PC.windows][:1]); return True
paper_.c[0].on = lambda: opens(file_); paper_.c[1].on = lambda: opens(fly_); paper_.c[2].on = lambda: opens(more_); file_.c[0].on = lambda: opens(sub_); file_.c[2].on = sub_.c[0].on = more_.c[0].on = more_.c[1].on = shuts; H.press = key_; H.click = click_; S_ = lambda *a, **k: str(step(a[0], 'paper', *a[1:], **k)); again_ = 'opened again first'
paper(); S_('click', 'File'); comes_up(); r = S_('click', 'New sheet'); check('a window that comes up has shut the menu: it is opened again, and then the entry is pressed', (presses(), again_ in r), (['File', 'File', 'New sheet'], True))
paper(); S_('click', 'File'); S_('click', 'Export'); comes_up(); r = S_('click', 'As picture'); check('.. a menu in a menu too, by both steps', (presses(), again_ in r), (['File', 'Export', 'File', 'Export', 'As picture'], True))
paper(); S_('click', 'File'); comes_up(); S_('click', 'Export'); comes_up(); S_('click', 'As picture'); check('.. and once more, when another one comes up', presses(), ['File', 'File', 'Export', 'File', 'Export', 'As picture'])
paper(); S_('click', 'File'); r = S_('click', 'New sheet'); check('where nobody comes in between nothing is done twice', (presses(), again_ in r), (['File', 'New sheet'], False))
paper(); S_('click', 'File'); comes_up(); S_('click', 'File'); check('the same button once more opens it, and does not shut it again', (presses(), file_.open), (['File', 'File'], True))
paper(); S_('click', 'File'); S_('click', 'Ruler'); comes_up(); S_('click', 'New sheet'); check('an entry after which the menu stays open has done something: that one is not pressed again', presses(), ['File', 'Ruler', 'File', 'New sheet'])
paper(); S_('click', 'File'); S_('key', 'escape'); r = S_('click', 'New sheet'); check('a menu that was shut by ourselves stays shut', (r[:4], presses()), ('STOP', ['File'])); paper(); S_('click', 'File'); comes_up(); H.LAST[0] += 1; r = S_('click', 'New sheet'); check('and one after which something else was pressed', (r[:4], presses()), ('STOP', ['File']))
paper(); S_('click', 'Send'); comes_up(); r = S_('click', 'Undo it'); check('what a button has brought up that does something is not brought up again', (r[:4], presses()), ('STOP', ['Send']))
paper(); S_('right', 'photo.jpg'); S_('key', 'down'); comes_up(); PC.did.clear(); S_('key', 'return'); check('the menu of the right button, and the keys that move in it', [x for x in PC.did if x != 'press photo.jpg'], ['right', 'key down', 'key return'])
paper(); S_('right', 'photo.jpg'); comes_up(); PC.did.clear(); r = S_('key', 'escape'); r2 = S_('key', 'ctrl+s'); check('escape would go to the window behind the menu, and shut that: nothing is pressed. A shortcut is meant for the window', ('nothing was pressed' in r, r2[:2], PC.did), (True, 'ok', ['key ctrl+s']))
paper(); S_('click', 'File'); had_ = pc.rested; pc.rested = lambda w: (setattr(pc, 'rested', had_), comes_up()); r = S_('click', 'New sheet'); pc.rested = had_; check('it comes up in the very moment before the entry is pressed', (presses(), again_ in r), (['File', 'File', 'New sheet'], True))
paper(); once_ = [1]; file_.c[0].on = lambda: comes_up() if once_ and once_.pop() else opens(sub_); r = do('click paper File\nclick paper Export'); file_.c[0].on = lambda: opens(sub_); check('the last step has opened a menu that was shut at once: it is opened again, and what is in it is told', (presses(), 'it was opened again' in r, not pc.WIN or 'As picture' in r[r.find('open in it'):]), (['File', 'Export', 'File', 'Export'], True, True))
paper(); paper_.c[3].on = comes_up; r = do('click paper Share'); check('the window of another program may be what the button was to bring up: it is not pressed again', (presses(), 'opened again' in r), (['Share'], False))
folds_ = paper_.c[0]; bare_ = folds_.node; folds_.node = lambda: {**bare_(), 'states': ['expanded' if file_.open and file_ in PC.windows else 'collapsed']}
paper(); folds_.on = lambda: threading.Timer(.25, lambda: opens(file_)).start(); S_('click', 'File'); r = S_('click', 'New sheet'); check('a menu that comes up only after the step is over is waited for, and its button is not pressed again', (presses(), again_ in r), (['File', 'New sheet'], False))
paper(); once_ = [1]; folds_.on = lambda: None if once_ and once_.pop() else opens(file_); S_('click', 'File'); r = S_('click', 'New sheet'); check('one that was shut before anybody could see it: its button says that it is folded up, and is pressed once more', (presses(), again_ in r), (['File', 'File', 'New sheet'], True))
paper(); once_ = [1]; S_('click', 'File'); r = S_('click', 'Send'); check('.. but not when the next step has nothing to do with it', presses(), ['File', 'Send'])
folds_.node = lambda: {**bare_(), 'states': ['expanded']}; paper(); folds_.on = None; S_('click', 'File'); r = S_('click', 'New sheet'); check('and not where it says that it has unfolded, as a panel inside the window does', (r[:4], presses()), ('STOP', ['File'])); folds_.node, folds_.on = bare_, lambda: opens(file_)
paper(); names_, file_.c = file_.c, []; folds_.on = lambda: (opens(file_), threading.Timer(.2, lambda: setattr(file_, 'c', names_)).start()); r = do('click paper File'); file_.c = names_; check('a menu that comes up bare: what is in it is told all the same', 'New sheet' in r[r.find('open in it'):] and 'open in it' in r or not pc.WIN, True); folds_.on = lambda: opens(file_)
if pc.WIN:  # WinUI shows one menu after the other in the same window, and no menu takes a click in its first moments
    was_ = file_.c[2].on, H.U.IsWindow; born_, done_ = [0], []; hides = lambda: setattr(file_, 'open', False); H.U.IsWindow = lambda h: True; folds_.on = lambda: (opens(file_), born_.__setitem__(0, time.time())); file_.c[2].on = lambda: time.time() - born_[0] > .2 and (done_.append(1), hides())
    paper(); S_('click', 'File'); time.sleep(.5); hides(); other_.open = True; PC.windows.insert(0, other_); PC.front = other_; pc.windows(); S_('click', 'New sheet'); check('the next menu comes in the window of the last one: it is a new one all the same, and an entry in it is not pressed too early', (done_, file_.open), ([1], False)); PC.windows.remove(file_); (file_.c[2].on, H.U.IsWindow), folds_.on = was_, lambda: opens(file_)
    # one menu behind the other: the first one goes, the further one stays, and no key shuts it as long as it hangs there alone
    def alone_(h, c, mine=False): PC.did.append(f'key {c}'); c == 'escape' and (file_.open or not sub_.open) and shuts(*[v for v in (sub_, file_, more_, fly_) if v.open and v in PC.windows][:1]); return True
    def tears(): shuts(file_); other_.open = True; other_ in PC.windows or PC.windows.insert(0, other_); PC.front = other_; H.FRONTS[:] = [(time.time(), other_.pid)]; pc.windows()
    H.press = alone_; paper(); once_ = [1]; file_.c[0].on = lambda: (opens(sub_), once_ and once_.pop() and tears()); pc.OPEN_[sub_.h] = ['As picture'], True; r = do('click paper File\nclick paper Export'); file_.c[0].on = lambda: opens(sub_); check('of two menus only the further one is left: both are opened again, and what is in them is told once more', (presses(), 'it was opened again' in r, 'As picture' in r[r.find('open in it'):]), (['File', 'Export', 'File', 'Export'], True, True))
    paper(); S_('click', 'File'); S_('click', 'Export'); tears(); S_('key', 'escape'); check('.. escape would not shut that one alone: it finds both of them, and shuts the further one', (presses(), file_.open, sub_.open), (['File', 'Export', 'File', 'Export'], True, False))
    paper(); S_('click', 'File'); S_('click', 'Export'); tears(); other_.open = False; PC.windows.remove(other_); PC.front = paper_; r = S_('click', 'As picture'); check('.. also when the other window has gone again since', (presses(), again_ in r), (['File', 'Export', 'File', 'Export', 'As picture'], True)); H.press = key_
    # its entry is told all the same, without a place, and what lies behind it hangs there alone
    ghost_ = Control('menuitem', 'Export', 0); ghost_.b = B(0, 0, 0, 0); shown_, act_ = [], E.act; E.act = lambda ref, what, *a, **k: (what == 'show' and shown_.append(ref), act_(ref, what, *a, **k))[1]; had_ = pc.rested
    def leaves(): comes_up(); opens(sub_); PC.front = other_; paper_.c.append(ghost_)
    folds_.on = lambda: (ghost_ in paper_.c and paper_.c.remove(ghost_), opens(file_)); H.press = alone_; paper(); S_('click', 'File'); pc.rested = lambda w: (setattr(pc, 'rested', had_), leaves()); t0 = time.time(); r = S_('click', 'Export'); pc.rested, E.act, H.press = had_, act_, key_; ghost_ in paper_.c and paper_.c.remove(ghost_); folds_.on = lambda: opens(file_); check('the menu went in the very moment before, and its entry is still told: it is not asked to come into sight, and the menu is opened again: once so that the further one goes, and once for the entry', (presses(), again_ in r, shown_), (['File', 'File', 'File', 'Export'], True, []))
    # an explanation is no menu, though WinUI shows it in the same kind of window
    tip_ = Window('paper.exe', '', Control('statictext', 'Hands it to somebody', 300), pid=91, cls='menu', b=B(0, 470, 200, 40)); tip_.hint = True
    plus_ = Control('button', 'Plus', 440); plus_.on = lambda: opens(tip_); paper_.c.append(plus_); paper(); S_('click', 'Plus'); shuts(tip_); comes_up(); r = S_('click', 'New sheet'); paper_.c.remove(plus_); check('an explanation has come up under the pointer while something was pressed: that has opened no menu, and is not pressed again', (r[:4], presses()), ('STOP', ['Plus']))
    paper(); S_('click', 'File'); comes_up(); opens(tip_); PC.front = other_; r = S_('click', 'New sheet'); check('.. and one that is there still does not mean that the menu hangs there still', (presses(), again_ in r), (['File', 'File', 'New sheet'], True))
    PC.did.clear(); pc.all_shut(pc.window('paper')); check('.. nor is escape pressed for it, which would shut a dialog', (tip_.open, PC.did), (True, [])); shuts(tip_)
    # older programs do not say of an entry that it unfolds more: what lies in it does
    exp_ = file_.c[0]; exp_.role = 'menuitem'; exp_.has = [{'role': 'menuitem', 'name': 'As picture'}]; once_ = [1]; exp_.on = lambda: comes_up() if once_ and once_.pop() else opens(sub_); paper(); S_('click', 'File'); r = S_('click', 'Export'); r2 = S_('click', 'As picture'); check('an entry that unfolds more and does not say so: a window came up while it was pressed, and both menus are opened again', (presses(), 'in the same moment' in r, again_ in r2), (['File', 'Export', 'File', 'Export', 'As picture'], False, True)); exp_.role, exp_.on, exp_.has = 'menubutton', lambda: opens(sub_), []
    # in the very moment in which the button goes down
    had_ = H.under; H.under = lambda x, y: next((v.h for v in PC.windows if v.open and v.cls == 'menu' and at(v, x, y)), paper_.h); ons_, once_ = [], [1]
    def gone_(h, x, y, *a, **k):
        ons_.append(k.get('on'))
        if k.get('on') and once_ and once_.pop(): comes_up(); raise Fail('nothing was pressed: the menu in which it lies was shut in this very moment', 'STALE_REF')
        click_(h, x, y, *a, **k)
    H.click = gone_; paper(); S_('click', 'File'); r = S_('click', 'New sheet'); H.click, H.under = click_, had_; check('the hand is told in which menu the entry lies, and when that has gone before the button is down the menu is opened again', (presses(), again_ in r, ons_), (['File', 'File', 'New sheet'], True, [None, file_.h, None, file_.h]))
    once_ = [1]  # .. or between the last look at the entry and the click, and ours is in front again by then
    def gone_(x, y):
        if at(file_, x, y) is file_.c[2] and once_ and once_.pop(): comes_up(); other_.open = False; PC.windows.remove(other_); PC.front = paper_
        return next((v.h for v in PC.windows if v.open and v.cls == 'menu' and at(v, x, y)), paper_.h)
    H.under = gone_; paper(); S_('click', 'File'); r = S_('click', 'New sheet'); H.under = had_; check('.. and what lies below it does not get the click when that was right before', (presses(), again_ in r, 'click on nothing' in PC.did), (['File', 'File', 'New sheet'], True, False))
    # .. or while the entry is looked for: something that is only called much like it is not meant
    find_, once_, near_ = E.find, [1], Control('option', 'Ruler guide', 500); E.find = lambda h, name, *a, **k: (h == file_.h and once_ and once_.pop() and comes_up(), find_(h, name, *a, **k))[1]; paper_.c.append(near_); paper(); S_('click', 'File'); r = S_('click', 'Ruler'); E.find = find_; paper_.c.remove(near_); check('a window shuts the menu while an entry is looked for in it: it is opened again, and nothing of another name is pressed', (presses(), again_ in r), (['File', 'File', 'Ruler'], True))
    # Windows Forms tells what is in a menu that is shut, and says nowhere that it is
    ghost_ = Control('menuitem', 'Export', 0); ghost_.b = B(0, 0, 0, 0); once_ = [1]; folds_.on = lambda: None if once_ and once_.pop() else (ghost_ in paper_.c and paper_.c.remove(ghost_), opens(file_)); paper(); paper_.c.append(ghost_); S_('click', 'File'); r = S_('click', 'Export'); folds_.on = lambda: opens(file_); ghost_ in paper_.c and paper_.c.remove(ghost_); check('a menu of an older program that was shut before anybody could see it: its entry has no place, and it is opened once more', (presses(), again_ in r), (['File', 'File', 'Export'], True))
    was_ = file_.c[2].on; file_.c[2].on = lambda: (comes_up(), H.PRESSED_AT.__setitem__(slice(None), [time.monotonic(), 50, 120])); paper(); S_('click', 'File'); r = S_('click', 'New sheet'); file_.c[2].on = lambda: (shuts(), H.PRESSED_AT.__setitem__(slice(None), [time.monotonic(), 50, 120])); paper(); S_('click', 'File'); r2 = S_('click', 'New sheet'); file_.c[2].on = was_; check('a window comes up elsewhere while an entry is pressed: that shuts the menu too, and nobody knows what was first', ('in the same moment "An update" came up there' in r, 'in the same moment' in r2), (True, False))
    tells_, once_ = pc.told_open, [1]; pc.told_open = lambda w: (once_.pop(), comes_up(), [])[2] if once_ else tells_(w); paper(); r = do('click paper File'); pc.told_open = tells_; check('it is shut while somebody looks what is in it: it is opened again, and then told', (presses(), 'it was opened again' in r, 'New sheet' in r[r.find('open in it'):]), (['File', 'File'], True, True))
    was_ = file_.c[2].on; file_.c[2].on = lambda: threading.Timer(.25, shuts).start(); paper(); S_('click', 'File'); time.sleep(.9); S_('click', 'New sheet'); time.sleep(.4); S_('click', 'Send'); check('a menu that goes only a moment after its entry was pressed was shut by nobody else: it stays shut', presses(), ['File', 'New sheet', 'Send']); file_.c[2].on = was_
if pc.WIN:  # another window right where the mouse is pressed
    had_ = H.foreign, H.under; H.foreign = lambda h, x, y: other_.open and other_ in PC.windows; H.under = lambda x, y: other_.h; paper(); paper_.c[1].on = lambda: (comes_up(), H.PRESSED_AT.__setitem__(slice(None), [time.monotonic(), 50, 310])); r = S_('click', 'Send'); r2 = S_('click', 'Send'); check('a window that comes up right where something was pressed: that nobody knows who has got it is told, and only of one that was not there before', ('in the same moment "An update" came up there' in r, 'in the same moment' in r2), (True, False))
    paper(); times_ = [2]; clicked_ = H.click
    def covered_(h, x, y, *a, **k):
        if times_[0]: times_[0] -= 1; comes_up(); raise Fail('nothing was pressed: at that spot "An update" lies over "Paper"', 'COVERED')
        clicked_(h, x, y, *a, **k)
    def told_(n): times_[0] = n; paper(); r = S_('double', 'photo.jpg'); return r[:4], presses(), times_[0]
    H.click = covered_; r = told_(2), told_(9); H.click = clicked_; check('a window comes up over the place in the moment before something is pressed there: ours to the front once more, twice at most', r, (('ok', ['photo.jpg'], 0), ('STOP', [], 6)))
    H.foreign, H.under = had_; paper_.c[1].on = lambda: opens(fly_)
    # one key after the other, and one of them goes to somebody else
    def pressed_(*comes):  # after so many of them a window comes up
        paper(); H.press = lambda h, c, mine=False: (setattr(PC, 'front', paper_), PC.did.append(f'key {c}'), len([x for x in PC.did if x.startswith('key')]) in comes and comes_up())[0] or True; r = S_('key', 'ctrl+home', 'shift+ctrl+right', 'ctrl+c'); H.press = key_; return 'in the same moment "An update"' in r, 'If ctrl+shift+right was not' in r, 'If ctrl+c was not' in r
    check('a window comes to the front while one key is pressed after the other: which of them it may have got is told', [pressed_(), pressed_(2), pressed_(3)], [(False, False, False), (True, True, False), (True, False, True)])
    paper(); H.press = lambda h, c, mine=False: (PC.did.append(f'key {c}'), comes_up()); r = S_('key', 'escape'); H.press = key_; check('.. but not of escape: what lies behind comes to the front then', 'in the same moment' in r, False)
    # a menu that is too young takes no click, also when its entry looks pressed
    exp_ = file_.c[0]; kept_ = exp_.role, exp_.node, exp_.on, H.region, H.click; exp_.role = 'menuitem'; node_ = exp_.node; exp_.node = lambda: {**node_(), 'states': ['expanded' if sub_.open and sub_ in PC.windows else 'collapsed', 'haspopup'], 'available_actions': ['Click', 'Expand']}; once_ = [1]; exp_.on = lambda: None if once_ and once_.pop() else opens(sub_); H.region = lambda *a: str(len(PC.did)).encode()
    paper(); S_('click', 'File'); S_('click', 'Export'); check('the further menu does not come, and its entry says that it is still folded up: once more', (presses(), sub_.open), (['File', 'Export', 'Export'], True)); paper(); once_[:] = []; S_('click', 'File'); S_('click', 'Export'); check('.. and where it comes the entry is pressed once', presses(), ['File', 'Export']); exp_.role, exp_.node, exp_.on, H.region, H.click = kept_
    # it comes up a moment before the click, gets it, and is gone again when anybody looks
    once_ = [1]; file_.c[0].on = lambda: (comes_up(), setattr(other_, 'open', False), PC.windows.remove(other_), setattr(PC, 'front', paper_), H.LAST.__setitem__(0, H.FRONTS[0][0] + .01)) if once_ and once_.pop() else opens(sub_); paper(); r = do('click paper File\nclick paper Export'); file_.c[0].on = lambda: opens(sub_); check('a window came up a moment before the click on an entry, and has gone again since: the menus are opened again', (presses(), 'it was opened again' in r, 'As picture' in r[r.find('open in it'):]), (['File', 'Export', 'File', 'Export'], True, True))
    # or it lies over the entry, and that can be pressed without the mouse as well: its menu has gone all the same
    kept_ = H.click, E.act; silent_, once_ = [], [1]
    def lies_over_(h, x, y, *a, **k):
        if at(file_, x, y) is file_.c[0] and once_ and once_.pop(): comes_up(); raise Fail('nothing was pressed: at that spot "An update" lies over "Paper"', 'COVERED')
        click_(h, x, y, *a, **k)
    H.click = lies_over_; E.act = lambda ref, what, *a, **k: silent_.append(what) if what == 'press' else kept_[1](ref, what, *a, **k); paper(); S_('click', 'File'); r = S_('click', 'Export'); H.click, E.act = kept_; check('a window lies over the entry, whose menu it has shut: it is not pressed without the mouse either, and the menu is opened again', (silent_, presses(), again_ in r, sub_.open), ([], ['File', 'File', 'Export'], True, True))
    # the last escape finds the first menu gone and the further one alone
    H.press = lambda h, c, mine=False: (PC.did.append(f'key {c}'), torn_ and torn_.pop() and (shuts(file_), None) or c == 'escape' and (file_.open or not sub_.open) and shuts(*[v for v in (sub_, file_) if v.open and v in PC.windows][:1])) and True
    torn_ = [1]; paper(); S_('click', 'File'); S_('click', 'Export'); S_('key', 'escape', 'escape'); check('escape has shut the first menu, and the further one is left alone: the first one is opened for it, and then both are shut', (presses(), file_.open, sub_.open), (['File', 'Export', 'File'], False, False)); H.press = alone_
    def orphan_(*a): paper(); S_('click', 'File'); S_('click', 'Export'); tears(); other_.open = False; PC.windows.remove(other_); PC.front = paper_; pc.UNROLLED[:] = None, [], 0, False, set(); PC.did.clear(); r = S_(*a); return r[:2], [q for q in PC.did if q != 'key escape'], PC.did.count('key escape'), file_.open, sub_.open
    r = orphan_('click', 'Send'), orphan_('key', 'escape'), orphan_('click', 'File'); shuts(); check('a further menu that hangs there alone, and nobody knows since when: it is shut before anything else is done in that window', r, (('ok', ['press File', 'press Send'], 2, False, False), ('ok', ['press File'], 2, False, False), ('ok', ['press File', 'press File'], 2, True, False)))
    torn_ = [1]; paper(); S_('click', 'File'); S_('click', 'Export'); H.press = lambda h, c, mine=False: (torn_ and torn_.pop() and (tears(), opens(sub_)), alone_(h, c))[1]; S_('key', 'escape'); H.press = alone_; S_('key', 'escape'); check('.. also when that has happened between two times escape', (presses(), file_.open, sub_.open), (['File', 'Export', 'File', 'File'], False, False))
    paper(); S_('click', 'File'); opens(sub_); pc.UNROLLED[:] = None, [], 0, False, set(); PC.did.clear(); S_('click', 'Send'); check('.. but not where its first one is there', PC.did, ['press Send']); H.press = key_
    # one more is to be chosen, with ctrl held
    row_ = paper_.c[2]; kept_ = row_.node, row_.on; node_ = row_.node; marked_ = [False]; row_.node = lambda: {**node_(), 'states': ['selected'] * marked_[0]}
    for how_, on_, want_ in (('the click was lost', lambda: comes_up() if len(presses()) < 2 else marked_.__setitem__(0, True), (['photo.jpg'] * 2, True)), ('the click has arrived', lambda: (marked_.__setitem__(0, not marked_[0]), comes_up()), (['photo.jpg'], True))): marked_[0] = False; row_.on = on_; paper(); S_('click', 'photo.jpg', 'ctrl'); check(f'a window comes up while one more is chosen with ctrl held: {how_}', (presses(), marked_[0]), want_)
    for how_, on_, want_ in (('the click was lost', lambda: comes_up() if len(presses()) < 2 else marked_.__setitem__(0, True), 2), ('the click has arrived', lambda: (marked_.__setitem__(0, True), comes_up()), 1)): marked_[0] = False; row_.on = on_; paper(); S_('click', 'photo.jpg'); check(f'.. and while one is chosen: {how_}', (len(presses()), marked_[0]), (want_, True))
    row_.node, row_.on = kept_; tick_ = Control('checkbox', 'Keep', 440); node_ = tick_.node; tick_.node = lambda: {**node_(), 'states': ['checked'] * marked_[0]}; paper_.c.append(tick_)
    for how_, on_, want_ in (('the click was lost', lambda: comes_up() if len(presses()) < 2 else marked_.__setitem__(0, not marked_[0]), 2), ('the click has arrived', lambda: (marked_.__setitem__(0, not marked_[0]), comes_up()), 1)): marked_[0] = False; tick_.on = on_; paper(); r = S_('click', 'Keep'); check(f'.. and a box to tick: {how_}', (len(presses()), 'it is on now' in r), (want_, True))
    paper_.c.remove(tick_)
    # and the wheel
    look_, wheel_, turned_ = pc.look, H.wheel, []; from PIL import Image; pics_ = [Image.new('RGB', (60, 60), c) for c in ('white', 'grey')]
    def turns_(lost, came=True): turned_.clear(); paper(); came and H.FRONTS.append((time.time(), other_.pid)); H.wheel = lambda *a, **k: turned_.append(1); pc.look = lambda w: (seen_.append(1), pics_[len(turned_) > lost])[1]; seen_ = []; r = S_('scroll', 'down', '3'); return len(turned_), 'nothing has moved' in r, bool(seen_)
    r = [turns_(0), turns_(1), turns_(9), turns_(0, False)]; pc.look, H.wheel = look_, wheel_; check('the wheel right after a window came up: looked at, and turned once more when nothing has moved. Without one nobody looks', r, [(1, False, True), (2, False, True), (2, True, True), (1, False, False)])
    # the little field in which a file gets its name: every window that comes up shuts it
    kept_ = H.front, H.signs, CAN['option']; new_ = Control('option', 'New folder', 50); old_ = Control('option', 'report.txt', 90); bar_ = Control('tab', 'Things', 5); things_ = Window('explorer.exe', 'Things', bar_, new_, old_, pid=93, cls='CabinetWClass'); field_ = Control('textfield', 'Name', 300); its_ = [new_]; H.naming = lambda h: 7 if h == things_.h and field_ in things_.c else None; H.holds = lambda f: field_.value; H.at_files = lambda h: 7 if PC.cursor in (new_, old_, field_) else None; H.of_files = lambda x, y: True
    def ends_(): field_ in things_.c and (things_.c.remove(field_), setattr(its_[0], 'name', field_.value)); PC.cursor = things_.cursor = its_[0]
    def keys_(h, c, mine=False):
        PC.did.append(f'key {c}'); H.LAST[0] = time.time()
        if c == 'f2' and PC.cursor in (new_, old_): its_[:] = [PC.cursor]; field_.value = PC.cursor.name; PC.marked = True; things_.c.append(field_); PC.cursor = things_.cursor = field_
        elif c == 'escape' and field_ in things_.c: field_.value = its_[0].name; ends_()
        elif c == 'return': PC.did.append('opens ' + its_[0].name) if field_ not in things_.c else ends_()
        return True
    def begins_(name='New folder', cursor=None): things_.c[:] = [bar_, new_, old_]; new_.name = name; old_.name = 'report.txt'; shuts(); H.FRONTS.clear(); reset(things_); PC.cursor = things_.cursor = new_; pc.NAMING[:] = None, '', 0; T_('key', 'f2')
    def T_(*a): r = str(step(a[0], 'things', *a[1:])); time.sleep(.01); return r
    def away_(on=None): ends_(); on and setattr(things_, 'cursor', on); other_.open = True; other_ in PC.windows or PC.windows.append(other_); PC.front = other_; PC.cursor = None; pc.windows()
    new_.on = lambda: setattr(things_, 'cursor', new_) or setattr(PC, 'cursor', new_); old_.on = lambda: setattr(things_, 'cursor', old_) or setattr(PC, 'cursor', old_); H.press = keys_; H.signs = lambda h, t, gap=0: (kept_[1](h, t), setattr(H, 'LAST', [time.time()]))
    begins_(); away_(); r = T_('type', 'Invoices'); away_(); r2 = T_('key', 'return'); check('a window has shut the field for the name of a file: it is opened again for the text, and return would open the folder afterwards', (new_.name, 'opened again first' in r, 'return was not pressed' in r2, PC.did), ('Invoices', True, True, ['key f2', 'key f2']))
    begins_(); away_(); had_ = pc.rested; pc.rested = lambda w: H.LAST.__setitem__(0, time.time()); r = T_('type', 'Invoices'); pc.rested = had_; check('.. also when that window is still in front, and ours is fetched back first', (new_.name, field_.value, 'opened again first' in r), ('New folder', 'Invoices', True))
    begins_(); away_(bar_); r = T_('type', 'Invoices'); T_('key', 'return'); check('.. the cursor lies elsewhere by then: the file is clicked first', (new_.name, PC.did), ('Invoices', ['key f2', 'press New folder', 'key f2', 'key return']))
    begins_(); away_(); things_.cursor = None; T_('type', 'Invoices'); T_('key', 'return'); check('.. or nowhere, and then no key does anything there either', (new_.name, PC.did), ('Invoices', ['key f2', 'press New folder', 'key f2', 'key return']))
    begins_(); away_(); things_.cursor = None; on_, new_.on = new_.on, None; T_('type', 'Invoices'); T_('key', 'return'); check('.. and the click alone does not give the keys to its list, for that file is chosen already', (new_.name, PC.did), ('Invoices', ['key f2', 'press New folder', 'key f2', 'key return'])); new_.on = on_
    begins_(); T_('type', 'Invoices'); T_('key', 'return'); keys_(things_.h, 'f2'); pc.names_a_file(pc.window('things')); check('.. and the field that has opened right after a return counts as well', pc.NAMING[:2], [f'w-{things_.h}', 'Invoices'])
    begins_(); away_(); it_ = PC.cursor = Control('window', 'Things', 5); things_.c.append(it_); things_.cursor = it_; pc.NAMING[0] = None; r = T_('type', 'Invoices'); check('.. where nobody knows of a field, and the keys go to the window itself, nothing is typed either', (r[:4], 'in no field' in r), ('STOP', True))
    begins_(); away_(old_); r = T_('type', 'Invoices'); check('.. and on another file: that one does not get the name', (r[:4], 'The file is called "New folder" now' in r, new_.name, old_.name, field_ in things_.c), ('STOP', True, 'New folder', 'report.txt', False))
    begins_(); away_(); T_('key', 'delete'); check('.. a key that was meant for the text in it', PC.did, ['key f2', 'key f2', 'key delete']); begins_(); away_(); T_('key', 'f5'); check('.. and one that was not', PC.did, ['key f2', 'key f5'])
    begins_(); T_('type', 'Invoices'); T_('key', 'return'); r = T_('type', 'x'); check('a name that we have finished ourselves stays as it is', (r[:4], new_.name, PC.did), ('STOP', 'Invoices', ['key f2', 'key return'])); begins_(); away_(); H.LAST[0] = time.time() + 1; r = T_('type', 'x'); check('.. and one after which something else was pressed', (r[:4], PC.did), ('STOP', ['key f2']))
    H.front, H.signs, CAN['option'] = kept_; H.press = key_; H.LAST = [0]; H.naming = H.at_files = lambda h: None; H.of_files = lambda x, y: False; paper()
def seen_(what):
    out, sys.stdout = sys.stdout, io.StringIO()
    try: pc.main(['see', what])
    finally: sys.stdout = out
paper(); S_('click', 'File'); comes_up(); seen_('paper'); r = S_('click', 'New sheet'); check('whoever has looked since knows that it is shut', (r[:4], presses()), ('STOP', ['File']))
paper(); H.family, H.press, H.click, pc.trod = had[0], had[1], had[3], had[4]; CAN.clear(); CAN.update(had[2]); H.LAST[0] = 0
class Glides(Control): way = 0; b = property(lambda s: B(10, s.y0 + Glides.way, 200, 30), lambda s, v: setattr(s, 'y0', v['y']))  # an entry of a list that is still gliding to where it was sent
had = E.now, H.settle, H.carry; reset(Window('shelf.exe', 'Shelf', *(Glides('option', n, 50 + 40 * i) for i, n in enumerate(('report', 'letter', 'photo', 'Old things')))))
def on_its_way(ref, *a): Glides.way = min(Glides.way + 20, 120); return had[0](ref, *a)
def at_rest(*a): Glides.way = 120; return True
E.now, H.settle = on_its_way, at_rest; r = step('drag', 'shelf', 'report', 'Old things', secs=1); E.now, H.settle = had[:2]; check('a list that is still gliding when both are looked for: that one of them lies elsewhere a moment later does not mean that they are never in sight together', PC.did[-1] if PC.did else r, 'carry report to Old things')
def comes_up(*a, **k):  # another window, over the goal, while the hand is on its way
    if comes: comes.pop(); PC.did.append('back'); raise Fail('it was not put down: over that place lies "An update"', 'COVERED')
    had[2](*a, **k)
r = []; H.carry = comes_up
for comes in ([1], [1, 1, 1]): reset(shelf_); r.append(((step('drag', 'shelf', 'photo.jpg', 'Old things', secs=1) or '')[:4], PC.did[:]))
H.carry = had[2]; check('a window that came up over the goal in the last moment: it is carried there once more, and when that does not help it is told', r, [('ok (', ['back', 'carry photo.jpg to Old things']), ('STOP', ['back', 'back'])])
if pc.WIN:
    news_ = Window('news.exe', 'News'); had = E.hits, H.family; H.family = lambda a, b: a == b
    def hits_(ref, x, y, secs=1.0):  # it comes up between two looks
        if comes: comes.pop(); PC.front = news_
        return not stays and PC.front is shelf_ and had[0](ref, x, y, secs)
    def here_(h, x, y):
        if PC.front is not win(h) or stays: raise Fail('nothing was pressed: at that spot "News" lies over "Shelf"', 'COVERED')
    r = []; E.hits, H.here = hits_, here_
    for comes, stays in (([1], False), ([1], True)): reset(shelf_, news_); r.append(((step('double', 'shelf', 'letter.txt', secs=1) or '')[:60], presses()))
    E.hits, H.family = had; del H.here; check('a window that comes up over a file in the very moment it is to be opened: before that one once more. One that stays there is named', r, [('ok', ['letter.txt']), ('STOP nothing was pressed: at that spot "News" lies over "Shelf"'[:60], [])])
reset(shelf_); step('key', 'windows', 'win+e', 'volumeup'); check('keys for Windows itself go to no window', PC.did, ['chord win+e', 'chord volumeup'])
main_ = 'cmd' if pc.MAC else 'ctrl'  # what agents call the keys, wherever they have learned it: never a letter that lands in a text
for names_, want_ in ((['cmd+a'], [main_ + '+a']), (['Command+S', 'Enter'], [main_ + '+s', 'return']), (['ctrl', 'c'], ['ctrl+c']), (['Page_Down', 'Esc'], ['pagedown', 'escape']), (['ArrowLeft'], ['left']), (['alt', 'h', '1'], ['alt', 'h', '1'])):
    reset(shelf_); r = step('key', 'shelf', *names_); check(f'pc key shelf {" ".join(names_)}', ([d for d in PC.did if d.startswith('key')], str(r)[:2]), ([f'key {k}' for k in want_], 'ok'))
press_ = H.press; H.press = lambda h, c, mine=False: press_(h, c, mine) if c.split('+')[-1] != 'numlock' else False; H.known = set()
for names_ in (['banana+a'], ['a', 'ctrl+banana'], ['numlock']): reset(shelf_); r = step('key', 'shelf', *names_); check(f'pc key shelf {" ".join(names_)}: no such key, and nothing is pressed', ('no' in str(r) and 'key' in str(r) and names_[-1].split('+')[-1 if names_[0] == 'a' else 0] in str(r), [d for d in PC.did if d != 'key a' or names_ != ['a', 'ctrl+banana']]), (True, []))
H.press = press_; reset(shelf_); step('key', 'windows', 'Meta+E'); check('for the system itself Meta is the key of Windows', PC.did, ['chord cmd+e' if pc.MAC else 'chord win+e'])
# ---- what is known about a program: from itself, from the web, from what comes with the tool
reset(shelf_); pc.store(pc.MAPS / 'shelf.json', {'lang': pc.tongue_(), 'items': {'page number': ['Page Number', 'button', [['Insert', 'tab']], '', 'alt n n u'], 'bold': ['Bold', 'switch', [['Home', 'tab']], 'ctrl+b', 'alt h 1'], 'recent': ['Recent', 'button', [], '', '']}, 'web': {'keys': [['Turn the photo to the left', 'ctrl+l'], ['Make it bold', 'ctrl+b']]}})
check('shortcuts by a word, from the program and from the web', [(a, b) for a, b, _, _ in pc.keys_known('shelf', 'bold')], [('Bold', 'ctrl+b'), ('Make it bold', 'ctrl+b')]); check('what a shortcut does', [a for a, *_ in pc.keys_known('shelf', 'ctrl+l')], ['Turn the photo to the left']); check('the letters that lead there, and where it is', pc.keys_known('shelf', 'page numbers')[0][:3], ('Page Number', 'alt n n u', 'Insert')); check('nothing is made up', pc.keys_known('shelf', 'submarine'), [])
check('a name that says who is at work here is never noted', (pc.PERSON.append('annabell') or pc.plain_name(shelf_.row(), {'name': 'Signed in as Annabell', 'role': 'button'}), pc.plain_name(shelf_.row(), {'name': 'Sign in', 'role': 'button'}), pc.library('shelf', {'controls': ['photo of annabell'], 'sequences': {}})), ('', 'Sign in', None)); pc.PERSON.pop()

# ---- what the exams with programs that nobody had touched before have shown
def slicer():  # a new version is offered in the very moment of a click, and swallows it
    line = Control('textfield', 'File name:', 60, ''); main = Window('slicer.exe', 'Cube - Slicer', Control('button', 'Export', 10), pid=601); save = Window('slicer.exe', 'Save the file', line, pid=601, b=B(150, 150, 400, 200)); save.open = False
    offer = Window('slicer.exe', 'App Update available', Control('statictext', 'New version of Slicer is available. Do you wish to download it?', 10), Control('button', 'Next', 60), Control('button', 'Cancel', 110), pid=601, b=B(200, 200, 300, 200)); offer.open = False
    def export():
        if not offer.c[0].gone: offer.open = True; offer.c[0].gone = False; PC.front = offer; offer.seen = True
        else: save.open = True; PC.front = save; PC.cursor = line
    def away(): offer.open = False; offer.c[0].gone = True; PC.front = main
    main.c[0].on = export; offer.c[2].on = away; return main, offer, save, line
main, offer, save, line = slicer(); reset(main); PC.windows[:0] = [offer, save]; r = do('click slicer Export\ntype slicer "cube.gcode"'); check('an offer of a new version is refused, and the click that it has swallowed is done once more', (presses(), line.value), (['Export', 'Cancel', 'Export'], 'cube.gcode'))
save = Window('slicer.exe', 'Save the file', Control('textfield', 'File name:', 60, ''), pid=601, b=B(150, 150, 400, 200)); save.open = False; main = Window('slicer.exe', 'Cube - Slicer', Control('button', 'Export...', 10), pid=601); node_l = main.c[0].node; main.c[0].node = lambda: {**node_l(), 'states': ['disabled'] if save.open else []}; reset(main); PC.windows.insert(0, save); loads_ = pc.loaded_up  # Preview on a slow Mac
pc.loaded_up = lambda *a: bool(presses()) and (setattr(save, 'open', True), setattr(PC, 'front', save)) and True; r = do('click slicer Export...'); pc.loaded_up = loads_; check('a window that comes later than anybody waits for it has come all the same: what called for it is not pressed again', (presses(), 'its window took a while' in r, 'STOP' in r), (['Export...'], True, False))
ask_ = Window('slicer.exe', 'Add-in', Control('statictext', 'Do you want to install this add-in?', 10), Control('button', 'Install', 60), Control('button', 'Cancel', 110), pid=601, b=B(200, 200, 300, 200)); main = Window('slicer.exe', 'Cube - Slicer', Control('textfield', 'Name', 60, ''), pid=601); reset(main); PC.windows.insert(0, ask_); PC.front = main; do('type slicer "x" "Name"'); check('a question about something else is left to whoever has asked for it', presses().count('Cancel'), 0)
one, two = Control('checkbox', 'Error', 10), Control('checkbox', 'Warning', 60); CAN['checkbox'] = ['Click', 'Toggle']; w = Window('logs.exe', 'Filter', one, two); reset(w); state_ = {'on': set()}
def node_(c, old=Control.node):
    if time.time() > state_.get('due', 1e99): state_['due'] = 1e99; state_['on'] ^= {one}
    n = old(c); n['states'] = ['checked'] if c in state_['on'] else []; return n
Control.node = node_; one.on = lambda: state_['on'].symmetric_difference_update({one}); now_, E.now = E.now, lambda ref, secs=1.0: (by_ref(ref)[1].node() if by_ref(ref)[1] else None)
r1, r2 = step('click', 'logs', 'Error'), step('click', 'logs', 'Error'); check('a click on a box says whether it is on or off now', ('it is on now' in r1, 'it is off now' in r2), (True, True)); r3 = step('click', 'logs', 'Warning'); one.on = lambda: state_.update(due=time.time() + .6); r4 = step('click', 'logs', 'Error'); check('.. that it still is as it was, when nothing has changed; and a busy program that says it late is waited for', ('it is still off' in r3, pc.WIN or 'it is on now' in r4), (True, True)); E.now = now_; del Control.node; Control.node = node_.__defaults__[0]
shown = Control('textfield', 'Logged:', 60, '12/10/2026'); shown_node = shown.node; shown.node = lambda: {**shown_node(), 'states': ['readonly']}; real = Control('textfield', 'Logged:', 60, ''); main, dlg = Window('logs.exe', 'Logs', shown, pid=77), Window('logs.exe', 'Filter', real, pid=77, b=B(100, 100, 400, 300)); dlg.open = False; reset(main); PC.windows.insert(0, dlg)
later_ = threading.Timer(.8, lambda: (setattr(dlg, 'open', True), setattr(PC, 'front', dlg))); later_.start(); r = step('type', 'logs', 'Last 30 days', 'Logged:'); check('a field that only shows something is not the one that is meant: the dialog with the real one is on its way', (real.value, shown.value), ('Last 30 days', '12/10/2026'))
check('steps are kept as they are written, with their quotes and their lines', pc.script(pc.lines_of(pc.script('open "My App"\nclick app "Save ""as"""\ntype app <<END\none\ntwo\nEND'))), pc.script('open "My App"\nclick app "Save ""as"""\ntype app <<END\none\ntwo\nEND'))

# ---- jobs that are kept to be done again
word_, mail_ = Window('winword.exe', 'Letter - Word', Control('textfield', 'Name', 60, '')), Window('mail.exe', 'Mail', Control('button', 'Send', 10)); reset(word_, mail_); pc.DOING.clear(); pc.HIDDEN.clear(); long_ = ' and some more words, so that it is long enough to be kept' * 3
pc.got_done('do', f'open word\ntype winword "Dear Ann,{long_}"\nkey winword ctrl+s\nwait winword letter', ['winword']); pc.got_done('py', f'app = Dispatch("Outlook.Application")\nm = app.CreateItem(0)\nm.Body = "{long_}"\nm.Send()', ['mail'])
kept_ = lambda a: pc.load(pc.DONE / f'{a}.json', []); check('a letter and the mail after it are two jobs', (len(kept_('winword')), 'Send' in str(kept_('winword')), len(kept_('mail'))), (1, False, 1))
pc.got_done('do', f'open word\ntype winword "Dear Ben,{long_}"\nkey winword ctrl+s\nwait winword second', ['winword']); check('and so are two letters', (len(kept_('winword')), [len(j['parts']) for j in kept_('winword')]), (2, [1, 1]))
pc.DOING.clear(); pc.DOING[pc.L.me().agent] = {'at': time.time(), 'began': pc.unlike(time.time()), 'apps': {}, 'want': {'gallery-app': 'turn a picture', 'photos': 'turn a picture'}, 'parts': []}; pc.got_done('do', f'open photos lamp.png\nclick photos Edit\nwait photos "{long_}"\nclick photos Turn', ['photos']); check('a job is called by what was wanted, also when another program has done it than the one that was opened', [j['title'] for j in kept_('photos')], ['turn a picture']); check('and is found by the name that the person uses', (pc.who_did('gallery-app', 'Photos'), pc.who_did('winword', 'Word')), ('photos', 'winword'))
pc.DOING.clear(); pc.got_done('py', f'x = 1\nws.Range("A1").Value = "{long_}"', ['excel'], False); pc.got_done('py', f'x = 1\nws.Range("A1").Value = "{long_}"\nws.Range("A2").Value = 2\nprint(x)', ['excel']); check('a program that was sent again from its beginning counts once', [len(j['parts']) for j in kept_('excel')], [1])
hid = Control('textfield', 'Passwort', 60, ''); hid_node = hid.node; hid.node = lambda: {**hid_node(), 'states': ['secure']}; w = Window('login.exe', 'Log in', hid, Control('button', 'Next', 110)); reset(w); pc.DOING.clear(); do('type login hunter2-secret "Passwort"\nclick login Next')
check('what went into a field that hides its signs stands in no file', [p.name for p in pathlib.Path(os.environ['PC_HOME']).rglob('*.json') if 'hunter2-secret' in p.read_text('utf-8')], [])
pc.got_done('do', 'open login\ntype login hunter2-secret\nclick login Next\nwait login "Welcome to this place, it is nice to see you again"\nwait login "And one more line, so that it is long enough to be kept"', ['login']); check('also when the step does not name the field', ('hunter2' in str(kept_('login')), '***' in str(kept_('login'))), (False, True)); pc.HIDDEN.clear(); pc.DOING.clear()

w = Window('bank.exe', 'Bank', Control('textfield', 'To', 60, ''), Control('textfield', 'Purpose of it', 100, ''), Control('button', 'Hand over', 150)); reset(w); pc.DOING.clear()
for who in ('Ann', 'Ben', 'Cid'): time.sleep(.03); pc.got_done('do', f'type bank "{who} Miller from the third floor of the house" To\ntype bank "For the lamp that you have mended, {who}{long_}" "Purpose of it"\nclick bank "Hand over"\nwait bank "It is done"', ['bank'])
check('the same steps for three people are three jobs, and doing one again does one', ([len(j['parts']) for j in kept_('bank')], [who in str(kept_('bank')[-1]) for who in ('Ann', 'Ben', 'Cid')]), ([1, 1, 1], [False, False, True]))
pc.DOING.clear(); pc.got_done('do', f'type plan "Some words{long_}" Name\nclick plan 700,300\nkey plan ctrl+s\nwait plan saved', ['plan']); check('a job with a place read from a picture is not kept', len(kept_('plan')), 0)
rows = [Control('option', f'Row {n}', 60 + 30 * n) for n in range(4)]; w = Window('list.exe', 'List', Control('button', 'Delete...', 10), *rows); w.c[0].on = lambda: setattr(next(r for r in rows if not r.gone), 'gone', True); reset(w); PC.answer = 'Just once'; do('click list "Delete..."'); check('what deletes is pressed once, whatever came of it', sum(r.gone for r in rows) <= 1, True); PC.answer = 'No'
pc.DOING.clear(); pc.store(pc.REST, {'1': {'who': 'x', 'at': time.time() - 9000, 'steps': [['type', 'a', 'blue-lamp-7', 'Password']], 'first': [0], 'says': 'x'}}); w = Window('editor.exe', 'Text', Control('button', 'Next', 10)); reset(w); pc.perform(pc.script('click editor Next')); check('what was left over long ago goes, and the password in it', 'blue-lamp' in str(pc.load(pc.REST, {})), False)
check('one call with two lines can be read back', pc.script(pc.lines_of([['type', 'editor', 'Dear Ann,\nyour lamp is ready.']])), [['type', 'editor', 'Dear Ann,\nyour lamp is ready.']])

# ---- what the doll has shown: 75 minutes of a fresh agent with Blender and PrusaSlicer
w = Window('bake.exe', 'Bakery', Control('button', 'Oven', 10), Control('textfield', 'Loaves', 60, '')); reset(w); pc.perform(pc.script('type bake "12" Loaves\nclick Oven\nkey ctrl+s')); check('a line without a program goes on in the one of the line before it', (w.c[1].value, presses(), [d for d in PC.did if 'ctrl+s' in d][:1] != []), ('12', ['Oven'], True))
try: pc.parts(pc.script('click "Oven"')); r = ''
except Fail as e: r = str(e)
check('the first line has to name one', 'does not say in which program' in r, True)
check('what belongs to no program gets none', [pc.named_in(t, 'bake') for t in (['wait', 'file', r'C:\x\film.mp4', '60'], ['click', 'screen', '300,200'], ['wait', 'done', '5'])], [['wait', 'file', r'C:\x\film.mp4', '60'], ['click', 'screen', '300,200'], ['wait', 'bake', 'done', '5']])
import tempfile as _t, threading; f_ = pathlib.Path(_t.mkdtemp()) / 'film.mp4'; atexit.register(shutil.rmtree, f_.parent, True)
threading.Timer(.3, lambda: f_.with_name('film.mp4.crdownload').write_bytes(b'x' * 50)).start(); threading.Timer(.9, lambda: (f_.write_bytes(b'x' * 100), f_.with_name('film.mp4.crdownload').unlink())).start(); ours_ = pc.H.K if hasattr(pc.H, 'K') else None
pc.H.H = int; pc.H.K = types.SimpleNamespace(CreateFileW=lambda *a: 5, CloseHandle=lambda h: 1); t0 = time.time(); r = pc.filed(str(f_), 8); check('a file is waited for until it is whole', ('100 bytes' in r, time.time() - t0 > .8), (True, True))
try: pc.filed(str(f_.with_name('never.txt')), .5); r = ''
except Fail as e: r = str(e)
check('and one that does not come is told', 'not there yet' in r, True)
pc.store(pc.VIEWS, {'w-1': {'size': [1000, 800], 'at': [[0, 0, 500, 400, 0, 0, 2.0]], 'all': [[100, 100, 350, 300, 0, 0, 4.0]]}}); w1 = {'id': 'w-1', 'bounds': B(0, 0, 1000, 800), 'app_name': 'x.exe', 'title': ''}
check('a point counts on the own picture of its window, whatever was looked at since then', pc.spot_seen(w1, 300, 200), (601, 401))
pc.store(pc.VIEWS, {'w-1': {'size': [1000, 800], 'all': [[100, 100, 350, 300, 0, 0, 4.0]]}}); check('and on the picture of the whole screen when there is no other', pc.spot_seen(w1, 110, 120), (42, 82))
word_ = lambda t, y: {'name': t, 'role': 'word', 'at': (50, y), 'box': (0, y - 8, 100, y + 8)}; lines = [word_('None', 10), word_('For su ort enforcers on', 30), word_('Eve here', 50)]
check('in a short list a line that has lost letters is still found, but never one with others', [(pc.few(lines, n) or {}).get('name') for n in ('Everywhere', 'For support enforcers only', 'Nonsense', 'Elsewhere')], ['Eve here', 'For su ort enforcers on', None, None])
t = [{'role': 'group', 'name': 'Everywhere', 'value': None, 'own': True, 'states': [], 'bounds': B(100, 40, 300, 24), 'ref_id': 'a', 'up': None}, {'role': 'statictext', 'name': 'Supports:', 'value': None, 'states': [], 'bounds': B(40, 44, 54, 16), 'ref_id': None, 'up': None}, {'role': 'button', 'name': None, 'value': None, 'states': [], 'bounds': B(100, 80, 16, 20), 'ref_id': 'b', 'up': None}, {'role': 'statictext', 'name': 'Brim:', 'value': None, 'states': [], 'bounds': B(66, 82, 32, 16), 'ref_id': None, 'up': None}]
at_ = lambda role, name, x, up, value=None, y=50: dict(role=role, name=name, value=value, up=up, ref_id=None, states=[], bounds=dict(x=x, y=y, width=60, height=18))
for up_, want_ in ((1, ''), (None, 'Applications')): r = pc.labelled([at_('outline', 'sidebar', 0, None), at_('treeitem', 'Applications', 10, 0), at_('statictext', 'Applications', 20, up_), at_('treeitem', 'beta.txt', 200, 0), at_('textfield', '', 220, 3, 'beta.txt')], None); check('the words in an entry of a list are no label for a field outside of it, others are', [n['name'] for n in r if n['role'] == 'textfield'], [want_])
r = pc.labelled([dict(n) for n in t], None); check('a list and a box that a program draws itself go by the words beside them', [(n['role'], n['name'], n.get('value')) for n in r if n['ref_id']], [('combobox', 'Supports:', 'Everywhere'), ('button', 'Brim:', None)])
n_ = lambda role, name, up, b, ref=None: {'role': role, 'name': name, 'value': None, 'states': [], 'bounds': B(*b), 'ref_id': ref, 'up': up}
behind = [n_('document', 'Team', None, (0, 0, 990, 690)), n_('table', None, 0, (20, 240, 700, 160)), n_('cell', 'Remote', 1, (230, 340, 66, 36)), n_('statictext', 'Remote', 2, (240, 348, 50, 18)), n_('statictext', 'Job Title', 0, (300, 318, 60, 18)), n_('textfield', None, 0, (300, 340, 380, 34), 'f')]
names = lambda q: [n['name'] for n in pc.labelled([dict(n) for n in q], None) if n['role'] == 'textfield']; check('a table behind a box gives no names to the fields in it', names(behind), ['Job Title'])
form = [n_('document', 'Order', None, (0, 0, 990, 690)), n_('table', None, 0, (20, 20, 700, 160)), n_('cell', 'Street', 1, (20, 40, 100, 36)), n_('statictext', 'Street', 2, (30, 48, 50, 18)), n_('cell', None, 1, (130, 40, 400, 36)), n_('textfield', None, 4, (140, 44, 300, 28), 'f')]; check('but a form that is laid out as a table does', names(form), ['Street'])
w = Window('book.exe', 'Book', Control('button', 'Delete...', 10), Control('button', 'Other', 50)); n_ = [0]; w.c[0].on = lambda: n_.__setitem__(0, n_[0] + 1); reset(w); PC.answer = 'Just once'; do('click book Other\nclick book "Delete..."'); check('one yes, one press', n_[0] <= 1, True); PC.answer = 'No'
check('waiting for step 2 of 3 is not over at step 1 of 3', pc.misread('converted', 'converter') or pc.misread('installed', 'installer'), False)

if pc.WIN:  # a text for a name whose field is not there
    a_, f_ = Control('option', 'New folder', 60), Control('textfield', 'New folder', 60, ''); w = Window('explorer.exe', 'papers - File Explorer', a_, cls='CabinetWClass'); reset(w); PC.cursor = a_; r = str(step('type', 'explorer', 'made here')); r2 = [x for x in PC.did if x.startswith('lost')], a_.value
    H.LAST[0] = time.time(); threading.Timer(.3, lambda: (w.c.append(f_), setattr(PC, 'cursor', f_))).start(); r3 = step('type', 'explorer', 'made here'); H.LAST[0] = 0; check('in its list letters would only choose another file: nothing is typed there, and the field for a new name is waited for', (r[:4], 'in no field' in r, r2, r3[:2], f_.value), ('STOP', True, ([], None), 'ok', 'made here'))
w = Window('explorer.exe', 'papers - File Explorer', Control('option', 'letter', 60), Control('option', 'list', 100), cls='CabinetWClass'); reset(w)
if pc.WIN: check('a file goes by its whole name also where Windows does not show the ending', (step('click', 'explorer', 'letter.docx')[:2], presses(), step('wait', 'explorer', 'list.txt', '1')[:2]), ('ok', ['letter'], 'ok'))

if pc.WIN:
    def shelf_of(*files):  # a list of files as Windows shows it, without the endings: (name, what stands under Type)
        c = []
        for i, (n, kind) in enumerate(files):
            c.append(Control('option', n, 60 + 40 * i, w=600))
            if kind: k = Control('textfield', 'Type', 62 + 40 * i, value=kind, x=300, w=150, h=24); k.aid = 'System.ItemTypeText'; c.append(k)
        return Window('explorer.exe', 'papers - File Explorer', *c, cls='CabinetWClass')
    text, link = pc.kind_of('txt'), pc.kind_of('url'); check('Windows tells what it calls a kind of file', bool(text and link and text != link), True)
    for files, asked, y in (((('report', text), ('report', link)), 'report.txt', 0), ((('report', text), ('report', link)), 'report.url', 1), ((('report', link), ('report', text)), 'report.txt', 1)):
        w = shelf_of(*files); reset(w); r = step('click', 'explorer', asked); check(f'of two files shown as "report" the one that is meant: {asked} is number {y + 1}', (r[:2], presses()), ('ok', [files[y][0]]))
    w = shelf_of(('report', ''), ('report', '')); reset(w); r = str(step('click', 'explorer', 'report.txt')); check('where nothing tells them apart it is asked which one', (presses(), 'report#1' in r, 'report#2' in r, 'Say which one' in r), ([], True, True, True))
    w = shelf_of(('report', text), ('report', text)); reset(w); r = str(step('click', 'explorer', 'report')); check('and by the name that is shown as well', (presses(), 'report#2' in r, 'Say which one' in r), ([], True, True))
    r = step('click', 'explorer', 'report#2'); check('the number is the answer', r[:2], 'ok')
    w = shelf_of(('only one', link)); reset(w); r = str(step('click', 'explorer', 'only one.txt', secs=.5)); check('one of another kind is not taken for it', (presses(), link in r, text in r), ([], True, True))
    r = step('click', 'explorer', 'only one.url'); check('the right one is', r[:2], 'ok')
    check('nor is it what is waited for', 'ok' == step('wait', 'explorer', 'only one.txt', '1')[:2], False)
    class Long(Window):  # the File Explorer of today: it tells only of the files in sight, yet its list finds each of them by its name, and brings it into sight
        late = 0  # so many seconds pass until it shows, and tells of, what it was to bring into sight
        lost = 0; picked = None  # so many clicks get lost; the file that is chosen
        def __init__(s, *names, sight=6, app='explorer.exe'):
            s.its = [Control('option', n, 0, w=600) for n in names]; s.sight = sight; super().__init__(app, 'papers - File Explorer', Control('listbox', 'Items View', 50, w=700, h=40 * sight), *s.its, cls='CabinetWClass'); s.c[0].cls = 'UIItemsView'; [(setattr(c, 'cls', 'UIItem'), setattr(c, 'on', lambda c=c: s.pick(c)), setattr(c, 'node', lambda c=c, n=c.node: {**n(), 'states': ['selected'] if s.picked is c else []})) for c in s.its]; s.to(0)
        def pick(s, c): s.lost, s.picked = s.lost - 1, s.picked if s.lost > 0 else c
        def to(s, at): at = max(0, min(at, len(s.its) - s.sight)); [(setattr(c, 'gone', not at <= i < at + s.sight), c.b.update(y=55 + 40 * (i - at))) for i, c in enumerate(s.its)]
    def far(h, secs=.6, want=''): got = [{**c.node(), 'ref_id': f'far {c.ref}', 'states': ['offscreen'], 'available_actions': ['ScrollTo'], 'bounds': B(0, 0, 0, 0)} for c in getattr(win(h), 'its', []) if not want or c.name.lower() == want.lower()]; PC.did.append(f'asked for {want or "all"}'); return got[:3] if want else got
    def act(ref, what, *a, **k):
        if not str(ref).startswith('far '): return act_(ref, what, *a, **k)
        w, i = next((w, i) for w in PC.windows for i, c in enumerate(getattr(w, 'its', [])) if c.ref == ref[4:]); threading.Timer(w.late, w.to, [i - 2]).start() if w.late else w.to(i - 2); PC.did.append(f'show {w.its[i].name}')
    far_, act_, E.far, E.act = E.far, E.act, far, act; many = [f'f{i:03}.txt' for i in range(90)]; wheels = lambda: [x for x in PC.did if x.startswith('wheel')]
    w = Long('box', *many); reset(w); r = step('click', 'explorer', 'f070.txt'); check('a file far down in a folder of today: its list is asked for it by name, and shows it', (r, presses(), [x for x in PC.did if x.startswith(('show', 'wheel'))]), ('ok', ['f070.txt'], ['show f070.txt']))
    w = Long('box', *many); w.late = .25; reset(w); r = step('click', 'explorer', 'f070.txt', 'ctrl'); check('.. also when the list needs a moment until it tells of what it has brought into sight', (r, presses()), ('ok', ['f070.txt']))
    w = Long('report.txt.bak', 'old report.txt', *many, 'report.txt'); reset(w); r = step('click', 'explorer', 'report.txt'); check('one that is called much like it lies in sight, and the very one far down: that one is meant', (r, presses()), ('ok', ['report.txt']))
    for names in (('report.txt.bak', *many), (*many, 'report.txt.bak'), ('old report.txt', *many)):
        w = Long(*names); reset(w); t = time.time(); r = step('click', 'explorer', 'report.txt', secs=1.2); q = 'old report.txt' if 'old report.txt' in names else 'report.txt.bak'; check(f'where only {q} is, {"in sight" if names[0] == q else "far down"}, there is no report.txt: that is said, and nothing is pressed', (r[:41], f'only "{q}"' in r, presses(), wheels(), time.time() - t < 4), ('STOP there is no "report.txt" in explorer', True, [], [], True))
        r = step('wait', 'explorer', 'report.txt', '1'); q.endswith('.bak') and check('.. and it has not come yet for whoever waits for it', r[:4], 'STOP')
    w = Long('setup.exe.crdownload', 'notes.txt'); reset(w); r = step('wait', 'explorer', 'setup.exe', '1')[:4]; w.its[0].name = 'setup.exe'; check('half a download is not what is waited for, and the whole of it is', (r, step('wait', 'explorer', 'setup.exe', '1')[:2]), ('STOP', 'ok'))
    w = Long(*many, 'a.txt', 'letter'); reset(w); r = step('click', 'explorer', 'letter.docx'); check('Windows hides the ending of one far down: it is found all the same', (r[:2], presses()), ('ok', ['letter']))
    w = Long(*many, 'plan.txt', 'plan.txt'); reset(w); r = step('click', 'explorer', 'plan.txt'); check('two of one name, and both out of sight: nobody can say which is meant, and nothing is pressed', ('stands twice in that list' in r, presses()), (True, []))
    w = Long(*many, 'Invoice 2024.pdf'); reset(w); r = step('click', 'explorer', 'Invoice', secs=1.2); check('half a name is enough far down as well, and nobody scrolls for it', (r, presses(), wheels()), ('ok (it says "Invoice 2024.pdf")', ['Invoice 2024.pdf'], []))
    w = Long(*many); reset(w); r = step('click', 'explorer', 'f777.txt', secs=1.2); check('and one that is not there at all is not looked for in the menus, nor with the wheel', ('nothing called "f777.txt"' in r, presses(), wheels()), (True, [], []))
    def misses(*names, new): w = Long(*names, *new); w.new, w.its = w.its[len(names):], w.its[:len(names)]; [setattr(c, 'gone', True) for c in w.new]; reset(w); told.clear(); return w  # NEW has come, and the File Explorer has not noticed it
    def anew(h): told.append(h); w = win(h); [setattr(c, 'gone', False) for c in getattr(w, 'new', [])]; w.its += [c for c in getattr(w, 'new', []) if c not in w.its]; return True
    told, anew_, H.read_anew = [], H.read_anew, anew
    for names in (['a.txt'], ['report.txt.bak', 'old report.txt']): w = misses(*names, new=['report.txt']); t = time.time(); r = step('click', 'explorer', 'report.txt', secs=3); check(f'the File Explorer has missed that a file has come (it shows {names}): its list is read anew before it is said that there is none', (r, presses(), len(told), time.time() - t < 6), ('ok', ['report.txt'], 1, True))
    w = misses('box', new=['report.txt']); r = step('drag', 'explorer', 'report.txt', 'box'); check('.. also for one that is to be taken somewhere', (r[:4], [x for x in PC.did if x.startswith('carry')], len(told)), ('ok (', ['carry report.txt to box'], 1))
    w = misses('a.txt', new=['report.txt']); t = time.time(); r = step('wait', 'explorer', 'report.txt', '9'); check('.. and for whoever waits for it', (r, len(told), time.time() - t < 5), ('ok', 1, True))
    w = misses('a.txt', new=[]); r = step('click', 'explorer', 'report.txt', secs=1.2); check('one that truly is not there is looked for once more, and not again and again', ('nothing called "report.txt"' in r, presses(), len(told)), (True, [], 1)); H.read_anew = anew_
    w = Long('version 2.5', *many); reset(w); r = step('click', 'explorer', 'version 2.5'); check('a dot in the name of a folder does no harm', (r, presses()), ('ok', ['version 2.5']))
    # a click on a file: where it goes, and whether it has chosen the file
    spots, click_, inside_ = [], H.click, E.inside; H.click = lambda h, x, y, *a, **k: (spots.append((x, y)), click_(h, x, y, *a, **k))[1]
    name_at = lambda x, y, w, h: lambda ref, secs=1.0, most=80: [{'role': 'textfield', 'name': 'Name', 'cls': 'UIProperty', 'bounds': B(by_ref(ref)[1].b['x'] + x, by_ref(ref)[1].b['y'] + y, w, h)}]
    for where_, size_, name_, want_ in (('in a list, before its name', (600, 30), (60, 4, 200, 20), (45, 15)), ('under its picture', (100, 90), (10, 60, 80, 20), (50, 30)), ('and where its name is not told, as ever', (600, 30), None, (51, 15))):
        w = Long('box', 'a.txt', 'b.txt'); w.its[1].b.update(width=size_[0], height=size_[1]); reset(w); spots.clear(); E.inside = name_at(*name_) if name_ else inside_; r = step('click', 'explorer', 'a.txt'); b_ = w.its[1].b
        check(f'a file is clicked on its picture, for a click on the name of one that is chosen already begins to rename it: {where_}', (r, [(x - b_['x'], y - b_['y']) for x, y in spots]), ('ok', [want_]))
    H.click, E.inside = click_, inside_
    for lost_, before_, want_ in ((0, None, 'ok'), (1, None, 'ok (done once more: the click had not chosen it)'), (9, None, 'STOP "b.txt" was clicked, but nothing is chosen now'), (9, 1, 'STOP "b.txt" was clicked, but "a.txt" is what is chosen now')):
        w = Long('box', 'a.txt', 'b.txt'); w.lost = lost_; w.picked = before_ and w.its[before_]; reset(w); r = step('click', 'explorer', 'b.txt'); check(f'a click on a file of which {min(lost_, 2)} get lost{", while another one is chosen" if before_ else ""}: it is only ok when the file is chosen', r, want_)
    w = Long('box', 'a.txt', 'b.txt'); w.lost = 9; reset(w); r = step('click', 'explorer', 'b.txt', 'ctrl'); check('.. one that is added to others is not looked at that way', r, 'ok')
    w = Long('box', 'a.txt'); reset(w); n_ = w.its[1].node(); hits_ = E.hits; E.hits = lambda ref, x, y, *a: x < 15; r = pc.in_reach(w.row(), n_, (60, 100)); E.hits = hits_; check('where nearly all of a row is covered it is taken at its first points, never beside it: there lies the list it stands in, and that would take the click', r, (13, 100))
    E.far, E.act = far_, act_
    import pc_eyes as Eyes, ctypes.wintypes as WT
    def hushed(*rows, parts=((0, 40, 900, 600), (0, 0, 900, 40))):  # what a window of the size 900 x 640 tells: (class, depth, states, where, role) -> the parts that are read in its place
        had, box = (Eyes._parts, Eyes._rect), lambda b: WT.RECT(b[0], b[1], b[0] + b[2], b[1] + b[3]); Eyes._parts, Eyes._rect = lambda h: list(range(len(parts))), lambda k: box(parts[k])
        try: return Eyes._hushed(1, [{'cls': c, 'depth': d, 'states': list(s), 'bounds': B(*b), 'role': (*r, 'group')[0]} for c, d, s, b, *r in rows])
        finally: Eyes._parts, Eyes._rect = had
    all_ = ('CabinetWClass', 0, (), (0, 0, 900, 640)); bar = ('', 1, (), (0, 0, 900, 30)); host = (Eyes.BRIDGE, 1, (), (0, 0, 0, 0)); tip = ('ToolTip', 2, (), (50, 60, 90, 20)); entry = ('MenuItem', 3, ('modal',), (50, 90, 200, 30)); files_ = ('UIItemsView', 2, (), (0, 40, 900, 600))
    check('the File Explorer has shown an explanation and tells of nothing else any more: then its parts are read', hushed(all_, bar, host, tip), [0, 1]); check('.. not while a menu is open, which is what counts then', hushed(all_, bar, host, entry), [])
    check('.. also while Windows explains the file under the pointer', hushed(all_, ('tooltips_class32', 1, (), (300, 200, 200, 50), 'tooltip'), host, bar), [0, 1])
    check('.. nor as long as it tells of its files', (hushed(all_, bar, host, tip, ('', 1, (), (0, 40, 900, 600)), files_), hushed(all_, bar, ('', 1, (), (0, 40, 900, 600)), files_)), ([], []))
    # the menus of the File Explorer: SORT is open, and behind its last entry comes a further one
    bar_ = [Control('menuitem', n, 10, x=10 + 210 * i) for i, n in enumerate(('Sort', 'View', 'System'))]; title_ = Control('menu', 'System', 10, x=430); title_.aid = 'SystemMenuBar'; w = Window('explorer.exe', 'papers - File Explorer', title_, *bar_, cls='CabinetWClass')
    sort_, sub_, tip_ = Window('explorer.exe', '', Control('menuitem', 'Name', 60), Control('menuitem', 'Group by', 100), pid=w.pid, cls='menu'), Window('explorer.exe', '', Control('menuitem', 'Size', 100, x=300), pid=w.pid, cls='menu'), Window('explorer.exe', '', Control('statictext', 'Sorts what is in this folder', 60), pid=w.pid, cls='menu')
    for c in (*bar_, sort_.c[1]): c.node = lambda n=c.node: {**n(), 'states': ['collapsed', 'haspopup']}
    def only_open(*those): [setattr(x, 'open', x in those) for x in (sort_, sub_, tip_)]
    def told(): return pc.told_open(w.row())
    reset(w, sort_, sub_, tip_); r = []
    for those in ((sort_,), (sort_,), (sort_, sub_), (), (sort_,), (tip_,)): only_open(*those); r.append(told())
    check('what is in a menu that has opened is told once, then only what is new, and again when it is opened again. An explanation is no menu', r, [['[menu] menuitem: Name | Group by'], [], ['[menu] menuitem: Size'], [], ['[menu] menuitem: Name | Group by'], []])
    know_ = lambda **k: pc.store(pc.MAPS / 'explorer.json', {'lang': pc.tongue_(), 'items': {a: [a, 'menuitem', [[b, 'menuitem']], '', ''] for a, b in k.items()}}); only_open(); told(); know_(name='Sort', **{'group by': 'Sort'}); only_open(sort_); check('.. nor is told what pc open has told already', told(), [])
    import contextlib
    def learns(known_, *those):
        know_(**known_); only_open(*those); pc.CLAIMED[w.row()['id']] = pc.L.me(); pc.FACES.clear(); pc.AFTER_CALL.clear()
        with contextlib.redirect_stdout(io.StringIO()): pc.new_face(w.row())
        return len(pc.AFTER_CALL)
    check('new menus are learned, but never while one is open: learning closes it before anybody has chosen something. The menu that every title bar has is none of them', (learns({'quit': 'File'}), learns({'quit': 'File'}, sort_), learns({'name': 'Sort'})), (1, 0, 0))
    tools_, own_ = Window('explorer.exe', '', Control('button', 'Brush', 60), pid=w.pid, cls='tools'), Window('explorer.exe', '', pid=w.pid, cls='tools'); reset(w, tools_, own_); own_.open = False; tree_, looked_ = E.tree, []; E.tree = lambda h, *a, **k: looked_.append(h) or tree_(h, *a, **k)
    r = [told() for _ in range(3)], looked_.count(tools_.h), learns({'quit': 'File'}); check('tools that lie over a window all the time are looked into once, are told as no menu, and keep nobody from learning', r, ([[], [], []], 1, 1))
    own_.open = True; r = [told()]; own_.c += [Control('menuitem', 'Crop', 60), Control('menuitem', 'Turn', 100)]; r += [told(), learns({'quit': 'File'})]; E.tree = tree_; check('a menu that a program draws in a window of its own kind is one as soon as there is something in it', r, [[], ['[menu] menuitem: Crop | Turn'], 0])
    more_ = Window('explorer.exe', '', Control('menuitem', 'Left', 100, x=300), Control('menuitem', 'Right', 140, x=300), pid=w.pid, cls='tools'); up_ = Control('button', 'Turn', 0); up_.b.update(width=0, height=0); PC.windows.insert(0, more_); own_.c += [Control('menuitem', 'Left', 100, x=300), Control('menuitem', 'Right', 140, x=300), up_]
    check('WPF tells the entries of a further menu in the first one as well, and names nameless buttons: they are told once', told(), ['[menu] menuitem: Left | Right']); reset(w, sort_, sub_, tip_)
    pc.AFTER_CALL.clear(); pc.CLAIMED.pop(w.row()['id']); pc.LATE.pop(pc.MAPS / 'explorer.json', None); (pc.MAPS / 'explorer.json').unlink(missing_ok=True)
    plain_ = Window('explorer.exe', 'papers - File Explorer', title_, bar_[2], cls='CabinetWClass'); reset(plain_); know_(quit='File'); pc.CLAIMED[plain_.row()['id']] = pc.L.me(); pc.VAIN.clear(); tree_, looked_ = pc.tree, []; pc.tree = lambda *a, **k: looked_.append(1) or tree_(*a, **k)
    def after(n): looked_.clear(); [pc.new_face(plain_.row()) for _ in range(n)]; return len(looked_)
    r = after(6); plain_.title = 'box - File Explorer'; check('a window that has no row of menus is read for one three times, not after every step, and again when it shows something else', (r, after(6), after(6)), (3, 3, 0)); pc.tree = tree_; pc.CLAIMED.pop(plain_.row()['id']); pc.LATE.pop(pc.MAPS / 'explorer.json', None); (pc.MAPS / 'explorer.json').unlink(missing_ok=True)
    pc.store(pc.KNOW / 'explorer.json', {**pc.known('explorer'), 'ways': {'letter': 'picture', 'view': 'larger window'}}); w_ = Window('explorer.exe', 'papers - File Explorer', Control('option', 'letter', 60), Control('option', 'notes', 100), cls='CabinetWClass'); reset(w_); reads_, seen_ = pc.reads, []; pc.reads = lambda w, want=None, im=None: seen_.append(want) or []
    r = step('click', 'explorer', 'notes'); pc.reads = reads_; check('names that were read from the picture of the File Explorer while it was silent are forgotten: it tells every file, and nobody reads its picture first', (r, seen_, pc.known('explorer')['ways']), ('ok', [], {'view': 'larger window'})); pc.LATE.pop(pc.KNOW / 'explorer.json', None); (pc.KNOW / 'explorer.json').unlink(missing_ok=True)
    reset(w, sort_, sub_, tip_); back_, back = H.back, []; H.back = lambda h, p: back.append(h); only_open(sort_); pc.windows(); pc.GROWN[w.row()['id']] = w.h, 'as it was'; pc.smaller(); r = back[:]; only_open(); pc.smaller(); H.back = back_; check('a window that was made larger for the moment is not put back while its menu is open, which would close it', (r, back), ([], [w.h]))
    reset(w, sort_, sub_, tip_); only_open(sort_); can_, CAN['menuitem'] = CAN.get('menuitem'), ['Click', 'Expand']; click_, H.click = H.click, lambda h, x, y, *a, **k: click_(sort_.h if at(sort_, x, y) else h, x, y, *a, **k); sort_.c[1].on = lambda: threading.Timer(.3, only_open, [sort_, sub_]).start(); r = step('click', 'explorer', 'Group by'); check('an entry behind which a further menu comes up half a second later: the click is over when that is there', (r, sub_.open), ('ok', True)); H.click = click_; CAN['menuitem'] = can_; can_ or CAN.pop('menuitem')

# ---- one rule for every system: what looks like something else on another one is told apart here
shelf_ = Window('shelf.exe', 'Shelf', Control('option', 'photo.jpg', 50), Control('option', 'bin', 90), Control('option', 'firmware.bin', 130), Control('option', 'Recycle Bin', 170))
if pc.WIN:
    for to_ in ('bin', 'firmware.bin'): reset(shelf_); r = step('drag', 'shelf', 'photo.jpg', to_, secs=1); check(f'a folder or file called {to_} is no recycle bin: nobody is asked', (PC.did[-1] if PC.did else r, PC.asked), (f'carry photo.jpg to {to_}', []))
    w = Window('explorer.exe', 'bin - File Explorer', Control('option', 'notes', 60), cls='CabinetWClass'); reset(shelf_, w); r = step('drag', 'shelf', 'photo.jpg', 'to', 'explorer', secs=1); check('nor is the window of such a folder', (PC.did[-1] if PC.did else r, PC.asked), ('carry photo.jpg to bin - File Explorer', []))
reset(shelf_); pc.WINDOWS.touch(); r = step('drag', 'shelf', 'photo.jpg', 'Recycle Bin', secs=1); check('into the real one it is asked first, where windows ask', (any(x.startswith('carry') for x in PC.did), len(PC.asked)), (False, 1)); pc.WINDOWS.unlink()
reset(shelf_); r = step('drag', 'shelf', 'photo.jpg', 'Recycle Bin', secs=1); check('and otherwise it is done', (any(x.startswith('carry') for x in PC.did), PC.asked), (True, []))
# the person closes a letter of their own in a program that pc has started, and pc remembers nothing yet: a new agent, or a pc that has just woken up
for opened_it in (False, True):
    w, letter_ = Window('winword.exe', 'report - Word'), Window('winword.exe', 'letter - Word'); letter_.pid = w.pid; q = Window('winword.exe', 'Word', Control('button', "Don't save", 10), pid=w.pid, b=B(100, 100, 300, 200)); reset(q, w, letter_); PC.off.add(letter_.h); own_ = H.U.GetWindow; H.U.GetWindow = lambda h, k: letter_.h if h == q.h else 0; q.c[0].on = lambda: (PC.did.append('the letter is gone'), setattr(q, 'open', False), setattr(letter_, 'open', False)); pc.USED.clear()
    pc.store(pc.STARTED, {str(w.pid): H.born(w.pid), **({f'w-{letter_.h}': 1.0} if opened_it else {})}); r = step('close', 'winword', 'discard'); check('what pc has opened itself may be thrown away' if opened_it else 'a letter that pc has not opened is not thrown away, although pc has started the program', (r[:4], PC.did.count('the letter is gone')), ('ok', 1) if opened_it else ('STOP', 0)); H.U.GetWindow = own_; PC.off.clear(); pc.USED.clear()
pc.store(pc.STARTED, {'1': 5.0, 'w-999999': 1.0}); w = Window('new.exe', 'New'); reset(w); pc.is_ours(w.pid, H.born(w.pid), w.row()['id']); check('a window and its program are written down, what is gone is forgotten', pc.load(pc.STARTED, {}).keys(), {str(w.pid), w.row()['id']})
# a button of that name in the program itself, which asks nothing: only slow to go
for how in ((), ('discard',)):
    w = Window('code.exe', 'a.py - Editor', Control('button', 'Discard Changes', 60), Control('button', 'Commit', 100)); reset(w); w.c[0].on = lambda: PC.did.append('the file was put back'); closing = H.closing; H.closing = lambda x: threading.Timer(.6, lambda: setattr(w, 'open', False)).start(); r = step('close', 'code', *how); H.closing = closing; check(f'Discard Changes in the window of an editor is no question about saving{" (discard)" if how else ""}', (r, 'the file was put back' in PC.did), ('ok', False))
w = Window('note.exe', 'x - Note', Control('button', 'Save', 300, x=100, w=80), Control('button', "Don't save", 300, x=200, w=80), Control('button', 'Cancel', 300, x=300, w=80)); reset(w); w.c[1].on = lambda: (PC.did.append('thrown away'), setattr(w, 'open', False)); closing = H.closing; H.closing = lambda x: None; r = step('close', 'note', 'discard'); H.closing = closing; check('a question that is drawn inside the window is answered', (r[:2], PC.did.count('thrown away')), ('ok', 1))
# a list in which several can be chosen says nothing of itself: what is chosen in it counts
CAN['listbox'] = ['Select', 'SetFocus', 'SetValue', 'TypeText']; picked = ['']; ones = [Control('option', n, 40 + 30 * i, press=lambda n=n: picked.__setitem__(0, n)) for i, n in enumerate(('one', 'two', 'three'))]; box = Control('listbox', 'Many', 10, h=24); w = Window('form.exe', 'Form', box, *ones); reset(w); inside_ = E.inside
for c in ones: c.node = lambda c=c, n=c.node: {**n(), 'states': ['selected'] if picked[0] == c.name else []}
E.inside = lambda ref, secs=1.0, most=80: [c.node() for c in ones] if ref == box.ref else []; r = step('type', 'form', 'two', 'Many', secs=1); check('one of a list in which several can be chosen', (r, picked[0]), ('ok', 'two')); E.inside = inside_
# hundreds of cells with nothing in them are one line, and nothing is kept quiet
cells = lambda names, v=None: [{'role': 'cell', 'name': n, 'value': v, 'states': [], 'bounds': B(0, 0, 9, 9), 'up': None, 'depth': 1} for n in names]; out = pc.listed(cells([f'{a}{i}' for a in 'RC' for i in range(1, 21)]) + cells(['B2'], '17')); check('empty cells are counted in one line, a full one is told', (out[-1], any('B2 = 17' in l for l in out)), ('cell: R1 .. C20: 40 cells with nothing else in them', True)); check('a few of them are named', '| B1' in pc.listed(cells(['A1', 'B1', 'C1']))[0], True)
# a browser lives on without a window: nobody waits for its end before it is opened again
w = Window('msedge.exe', 'Edge'); reset(w); pc.store(pc.STARTED, {str(w.pid): H.born(w.pid)}); w.open = False; every_ = pc.EVERY[:]; pc.EVERY[:] = []; procs = H.processes; H.processes = staticmethod(lambda: [(w.pid, 0, 'msedge.exe')]); t0 = time.time(); pc.WIN and pc.leaving('C:\\x\\msedge.exe'); H.processes = procs; pc.EVERY[:] = every_; check('nobody waits for a browser to be gone', time.time() - t0 < .5, True)

# a window that the last click brings up is waited for like any other target, also when its program has only just been started
z = Window('7zFM.exe', 'pack', Control('button', 'Add', 60)); d_ = Window('7zG.exe', 'Add to Archive', Control('textfield', 'Archive:', 60, 'x.zip'), Control('button', 'OK', 300)); reset(z); z.c[0].on = lambda: threading.Timer(1.3, lambda: (PC.windows.insert(0, d_), PC.alive.__setitem__(d_.pid, 1), setattr(PC, 'front', d_))).start(); procs = H.processes; H.processes = staticmethod(lambda: [(d_.pid, z.pid, '7zg.exe')])
step('click', '7zfm', 'Add'); H.LAST[0] = time.time(); r = step('type', 'Add to Archive', 'new.zip', 'Archive:', secs=4); check('the window that a click brings up is waited for', (r, d_.c[0].value), ('ok', 'new.zip')); H.processes = procs
reset(z); H.LAST[0] = time.time() - 60; t0 = time.time(); r = step('type', 'No such window', 'x', 'Name', secs=4); check('one that nothing brings up is told at once', (r[:9], time.time() - t0 < 1), ('STOP no o', True)); H.LAST[0] = 0

# the window for saving of an app from the Store belongs to a program of Windows, but hangs on the window of the app: it is the one that is meant
ph = Window('photos.exe', 'lamp.png', Control('button', 'Edit', 60)); pk = Window('pickerhost.exe', 'Save As', Control('textfield', 'File name:', 60, 'lamp.png'), Control('button', 'Save', 300), cls='#32770'); reset(pk, ph); OWNER[pk.h] = ph.h
check('a window that hangs on that of an app belongs to it', [w['app_name'] for w in pc.matching('photos', pc.windows())], ['pickerhost.exe', 'photos.exe']); r = step('type', 'photos', 'C:\\x\\new.png', 'File name:'); check('and is written in under the name of the app', (r[:2], pk.c[0].value), ('ok', 'C:\\x\\new.png')); OWNER.clear()

# a program that is one single dialog is no welcome that has to be gone past
if pc.WIN:
    w = Window('dxdiag.exe', 'DirectX Diagnostic Tool', Control('button', 'Next Page', 60), Control('button', 'Save All Information...', 100), Control('button', 'Exit', 140), cls='#32770'); reset(w); pc.gone_past(w.row(), 2); check('nothing is pressed in a program that is a dialog itself', presses(), [])
    w = Window('rundll32.exe', 'Sound', Control('button', 'OK', 60), Control('button', 'Cancel', 100), cls='#32770'); reset(w); pc.gone_past(w.row(), 2); check('and its OK does not close it', (presses(), w.open), ([], True))

# what is known is told at once, and the program is opened while it is read
import contextlib; reset(); H.apps = staticmethod(lambda: [('Sheets', 'sheets')]); pc.MAPS.mkdir(exist_ok=True); pc.store(pc.MAPS / 'sheets.json', {'items': {'save': ['Save', 'menuitem', [['File', 'menu']], 'ctrl+s', ''], 'print': ['Print...', 'menuitem', [['File', 'menu']], 'ctrl+p', '']}, 'lang': pc.tongue_(), 'at': time.time(), 'tabs': 0, 'menus': 1, 'exe': str(pathlib.Path(sys.executable))}); pc.L.HERE.lane = pc.L.Lane(); out = io.StringIO(); t0 = time.time(); said = ''
try:
    with contextlib.redirect_stdout(out): pc.studied('sheets', 'save under a new name')
except Exception as e: said = f'{type(e).__name__}: {e}'
finally: pc.L.HERE.lane = None
check('a program that is known is told at once', (said, 'is being opened now' in out.getvalue(), 'Save' in out.getvalue(), time.time() - t0 < 3, [x[1] for x in pc.AFTER_CALL if x[0] is None]), ('', True, True, True, ['sheets'])); pc.AFTER_CALL.clear(); pc.MEANWHILE.clear(); pc.store(pc.MAPS / 'sheets.json', {}); pc.MENU.unlink(missing_ok=True)

# a slider that takes no number from outside is moved with the keys, step by step
CAN['slider'] = ['SetFocus', 'SetValue', 'TypeText']; sl = Control('slider', 'Volume', 10, '10', takes=False); w = Window('tune.exe', 'Tune', sl); press_ = H.press
def notch(h, c, mine=False): v = int(sl.value); sl.value = str({'home': 0, 'end': 50, 'right': min(50, v + 2), 'left': max(0, v - 2)}.get(c, v)); return True
H.press = staticmethod(notch)
for to_, want in (('26', ('ok', '26')), ('0', ('ok', '0')), ('50', ('ok', '50')), ('25', ('ok, it stands at 26: it moves in steps of 2', '26'))): reset(w); r = step('type', 'tune', to_, 'Volume', secs=1); check(f'a slider with the keys: {to_}', (r, sl.value), want)
reset(w); r = step('type', 'tune', '90', 'Volume', secs=1); check('and not further than it goes', r[:4], 'STOP'); H.press = press_

# what is typed into a field that takes nothing has not arrived because the same word stands somewhere else in the window
fr = Control('textfield', 'Fruit', 100, 'Apple', takes=False); fr.form = lambda v: 'Apple'; w = Window('shop.exe', 'Shop', fr, Control('text', 'Pear', 300)); reads_ = pc.reads
for y_, want in ((310, 'STOP'), (110, 'ok (')): reset(w); pc.reads = lambda w, want=None, im=None: [{'name': 'Pear', 'box': (12, y_ - 8, 50, y_ + 8), 'at': (31, y_)}]; check(f'the word is read at {y_}, the field lies at 100 to 130', step('type', 'shop', 'Pear', 'Fruit', secs=1)[:4], want)
pc.reads = reads_

# Firefox tells the dot before an entry of a list as part of its name
check('the dot of a list is not part of a name', (pc.clean('\u2022 Pear'), pc.clean('\u25aa Two words'), pc.clean('\u2022\u2022\u2022'), pc.clean('a \u2022 b')), ('pear', 'two words', '\u2022\u2022\u2022', 'a \u2022 b'))

# a job keeps its number, whatever is done after it, and the guide names it
pc.DOING.clear(); me_ = pc.L.me().agent
def job_(want, app, text): pc.DOING[me_] = {'at': time.time(), 'began': pc.unlike(time.time()), 'apps': {}, 'want': {app: want} if want else {}, 'parts': []}; pc.got_done('do', text, [app])
turn = lambda a, b: f'open lamps "C:\\in\\{a}.png"\nclick lamps "Turn it to the right"\nclick lamps "Save as copy"\nwait lamps "Save As"\ntype lamps "C:\\out\\{b}.png"\nkey lamps return\nwait lamps {b}'
job_('turn a picture', 'lamps', turn('a', 'b')); job_('', 'lamps', 'open lamps\nclick lamps "Something nobody has given a name"\nclick lamps "And something else that is long enough to be kept"\nclick lamps "Third"\nclick lamps "Fourth"'); job_('make it grey', 'lamps', turn('c', 'grey').replace('Turn it to the right', 'Take the colours out of it'))
check('three jobs, three numbers', [(j['n'], j['title'][:14]) for j in pc.jobs_of('lamps')], [(1, 'turn a picture'), (2, 'Something nobo'), (3, 'make it grey')]); job_('turn a picture', 'lamps', turn('x', 'y'))
check('done once more it keeps its number, and is the newest', ([j['n'] for j in pc.jobs_of('lamps')], pc.job_of('lamps')[1], pc.job_of('lamps', 3)[0]['title']), ([2, 3, 1], {'open_file': repr('C:\\in\\x.png'), 'save_as': repr('C:\\out\\y.png')}, 'make it grey'))
# a table in a letter: return would only begin a new line in the cell, so tab leads on, also to the next row. After the last cell nothing more is pressed, a tab there adds a row
def filled_(letter, rows=3, cols=2):
    cells = [[''] * cols for _ in range(rows)]; at_ = [0, 0]; w = Window('pages', 'Plan', Control('document', 'text', 60)); reset(w); PC.cursor = w.c[0]; kept_ = pc.WIN, {n: H.__dict__[n] for n in ('focus', 'frame', 'tap', 'signs')}
    def tap(h, k):
        if k == 'return' and letter: cells[at_[0]][at_[1]] += '|'; return
        if k == 'tab' and letter: cells[at_[0]][at_[1]] = cells[at_[0]][at_[1]].capitalize()  # it corrects what was typed
        at_[:] = (at_[0] + 1, 0) if k == 'return' or at_[1] == cols - 1 else (at_[0], at_[1] + 1)
        if at_[0] == len(cells): cells.append([''] * cols)
    def signs(h, t, gap=0): cells[at_[0]][at_[1]] += t
    H.focus, H.frame, H.tap, H.signs = staticmethod(lambda: types.SimpleNamespace(focus=1, flags=0, rect=types.SimpleNamespace(left=100 + 80 * at_[1], top=100 + 20 * at_[0]))), staticmethod(lambda h: (0, 0, 0, 0)), staticmethod(tap), staticmethod(signs)
    pc.WIN = False; E.line_in_cell = staticmethod(lambda: letter)
    try: pc.by_keys('pages', w.row(), [['Day', 'Hours'], ['anna', 'salad'], ['Ben', '']])
    finally: pc.WIN = kept_[0]; E.line_in_cell = staticmethod(lambda: False); [setattr(H, n, v) for n, v in kept_[1].items()]
    return [r for r in cells if any(r)], len(cells)
check('a table in a letter', filled_(True), ([['Day', 'Hours'], ['anna', 'salad'], ['Ben', '']], 3)); check('and in a sheet', filled_(False)[0], [['Day', 'Hours'], ['anna', 'salad'], ['Ben', '']])
check('several lines have arrived when they stand one below the other, whatever a list has put before them', [pc.rows_in(t, 'Passau\nLinz\nVienna') for t in ('1. Passau\n2. Linz\n3. Vienna', 'Before\nPassau\nLinz\nVienna\nAfter', 'Passau Linz Vienna', 'Passau\nVienna', 'Passau\nLinz\nVienna\nPassau\nLinz\nVienna')], [1, 1, 0, 0, 2])
import pc_past; past_ = lambda title, *cs: ((r := pc_past.leads_on(title, [{'name': n, 'role': k, 'states': []} for k, n in cs]))[0] or {}).get('name') or r[2]
check('a field to search with is nothing that has to be filled in, one for a name is', [past_('Select a Template', ('textfield', 'Search...'), ('button', 'Open'), ('button', 'Close')), past_('Welcome', ('textfield', 'Your name'), ('button', 'Continue'))], ['Close', 'it asks for something to be filled in'])
if sys.platform != 'win32':  # what stands before the program is a question, and its two buttons are not what the program can do
    def ask_(*more): reset(Window('office', 'Document Recovery', Control('button', 'Start', 300), Control('button', 'Discard', 340), *more, cls='#32770')); return pc.asks_first(pc.window('office'))
    said_ = lambda: Control('statictext', 'The files you were working on can be brought back. Click Start to begin', 40)
    check('a question before the program is told as one, the window of a small program is not', [bool(ask_(said_())), 'Start' in ask_(said_()), bool(ask_(said_(), Control('cell', 'letter.odt', 90))), bool(ask_()), bool(ask_(said_(), Control('textfield', 'Name', 90)))], [True, True, True, False, False])
if sys.platform != 'win32':  # a sheet that completes what is typed makes January out of Jan when January stands above it: it gets the table whole
    w_ = Window('gnumeric', 'Book', Control('document', 'sheet', 60)); reset(w_); got_ = []; kept_ = H.__dict__['paste']; H.paste = staticmethod(lambda h, t, *a, **k: got_.append((t, k['more']['text/html'].decode())) or 'taken')
    try: check('a sheet that completes what is typed', (pc.tabled('gnumeric', ['Month|Sales', 'Jan|<5>']), got_[0][0], '<td>Jan</td><td>&lt;5&gt;</td>' in got_[0][1]), ('ok, 2 rows', 'Month\tSales\nJan\t<5>', True))
    finally: H.paste = kept_
# keys that the desktop keeps for itself never reach a window: the command is pressed by its name, and when nobody knows one that is said
w_ = Window('pages', 'Letter', Control('document', 'text', 60)); reset(w_); kept_ = pc.WIN, pc.map_of, pc.press, pc.quicker; pc.WIN = False; H.to_desktop = staticmethod(lambda k: k.lower() in ('ctrl+f12', 'ctrl+f11')); by_name_ = []
pc.map_of = lambda k: {'items': {'insert table...': ['Insert Table...', 'menuitem', [['Table', 'menuitem']], 'ctrl+f12', ''], 'bold': ['Bold', 'menuitem', [['Format', 'menuitem']], 'ctrl+b', ''], 'quit pages': ['Quit Pages', 'menuitem', [['Pages', 'menuitem']], 'cmd+q', '']}}; pc.press = lambda verb, app, name, *a: by_name_.append(name) or ('ok (it says "Insert Table...") (found by Table)', 'menu')
try:
    r_ = [pc.one_key(w_.row(), k) for k in ('Ctrl+F12', 'ctrl+f11', 'ctrl+b')]; check('by its name, or said', (by_name_, r_, [x for x in PC.did if x.startswith('key')]), (['Table > Insert Table...'], ['ok (by its name, "Insert Table...": the desktop keeps Ctrl+F12 for itself)', 'ok, but the desktop keeps ctrl+f11 for itself, and pages has not seen it', None], ['key ctrl+f11', 'key ctrl+b']))
    pc.TOLD_OF.clear(); check('and nobody is told to use such keys, nor those that are refused because they end the program', [bool(pc.quicker(w_.row(), n)) for n in ('Insert Table...', 'Bold', 'Quit Pages')], [False, True, False])
finally: pc.WIN, pc.map_of, pc.press, pc.quicker = kept_; H.to_desktop = staticmethod(lambda c: False)
# a page that asks "Leave site?" in the window of the browser itself: the answer that has not the cursor is the one that loses nothing
b_ = Window('chrome', 'Shop'); reset(b_); q_ = [[{'role': 'button', 'name': n, 'states': s, 'bounds': B(x, 0, 60, 20), 'ref_id': n} for n, s, x in (('Leave', ['focused'], 200), ('Cancel', [], 100))]]; pressed_ = []; kept_ = pc.WIN, pc.NAT, pc.browser_pid, E.__dict__['act']
pc.WIN, pc.NAT, pc.browser_pid = False, True, lambda: b_.pid; E.drawn_in = staticmethod(lambda h: [*q_]); E.act = staticmethod(lambda ref, what, *a: (pressed_.append((ref, what)), q_.clear()))
try: check('a question of the page is put away', (pc.stayed(), pressed_), (1, [('Cancel', 'press')])); q_.append([{'role': 'button', 'name': 'Sign in', 'states': [], 'bounds': B(0, 0, 9, 9), 'ref_id': 'x'}, {'role': 'textfield', 'name': 'Password', 'states': [], 'bounds': B(0, 0, 9, 9), 'ref_id': 'y'}]); check('one with a field is left for the person', (pc.stayed(), len(pressed_)), (0, 1))
finally: pc.WIN, pc.NAT, pc.browser_pid, E.act = kept_; E.drawn_in = staticmethod(lambda h: [])
# a program that was set to work and has come to its end is not waited for any longer, whatever word was expected
clock_ = [0.0]; did_ = {'cpu': 0.0, 'io': 0}; kept_ = pc.time.time, H.__dict__.get('cpu'), H.__dict__.get('io'), H.__dict__.get('processes'); H.cpu, H.io, H.processes = staticmethod(lambda p: did_['cpu'] if p == works_[0] else 0), staticmethod(lambda p: did_['io'] if p == works_[0] else 0), staticmethod(lambda: [(7, 1, 'a'), (9, 8, 'what it runs'), (8, 7, 'its helper')]); works_ = [7]
def toils_(plan):  # PLAN: (seconds, share of a core, bytes a second) ..  -> for how long it is said to be over, after each part
    clock_[0] = 100.0; q = pc.Toil(); out = []; pc.time = type('T', (), {'time': staticmethod(lambda: clock_[0]), '__getattr__': lambda s, n: getattr(time, n)})()
    try:
        for secs, share, bytes_ in plan:
            for _ in range(int(secs * 4)): clock_[0] += .25; did_['cpu'] += share * .25; did_['io'] += bytes_ * .25; r = q.over(7)
            out.append(round(r))
    finally: pc.time = time
    return out
check('at work, then nothing more to do', toils_([(6, .9, 0), (6, 0, 0)]), [0, 5]); check('it only writes for a while', toils_([(4, .02, 900000), (5, .01, 100)]), [0, 4]); check('a pause in between is no end', toils_([(3, .9, 0), (2, 0, 0), (3, .9, 0), (5, 0, 0)]), [0, 1, 0, 4]); check('one that has never worked is waited for as long as was said', toils_([(20, .01, 0)]), [0]); works_[0] = 9; check('the work is done two floors below, as in a terminal', toils_([(6, .9, 0), (6, 0, 0)]), [0, 5])
[setattr(H, n, staticmethod(v.__func__) if isinstance(v, staticmethod) else v) if v is not None else delattr(H, n) for n, v in zip(('cpu', 'io', 'processes'), kept_[1:])]

pc.DOING.clear(); pc.got_done('do', 'open "C:\\Games\\hall.exe"\nclick hall "Find a game"\nclick hall "Stop looking"\nclick hall "Close the list of games"', ['hall']); pc.got_done('py', '# the rows of the list with their names, the title bar left out\nrows = names("hall")\nfor r in rows[2:]:\n    print(r)', ['hall']); check('what only looked round is kept', [len(j['parts']) for j in pc.jobs_of('hall')], [2]); pc.DOING.clear()
home_ = pathlib.Path(os.environ['PC_HOME']) / 'person'; g_ = home_ / '.claude/skills/use-this-computer/SKILL.md'; g_.parent.mkdir(parents=True); pages_ = pathlib.Path(__file__).parents[1] / 'skill'; src_ = (pages_ / 'steps.md').read_text('utf-8') if 'only_new' not in __file__ else 'x\n\n## Done on this computer before\nWhole jobs.\n(none yet)\n'; g_.write_text(src_, 'utf-8'); real_ = pathlib.Path.home; pathlib.Path.home = classmethod(lambda c: home_)
try: pc.written_down(); pc.told_in_guide(); t_ = g_.read_text('utf-8'); pc.told_in_guide(); t2_ = g_.read_text('utf-8'); g_.write_text((pages_ / 'SKILL.md').read_text('utf-8'), 'utf-8'); pc.told_in_guide(); short_ = g_.read_text('utf-8'); all_ = io.StringIO(); contextlib.redirect_stdout(all_).__enter__(); pc.main(['guide'])
finally: pathlib.Path.home = real_; sys.stdout = sys.__stdout__
check('the short page stays as it is', short_ == (pages_ / 'SKILL.md').read_text('utf-8'), True)
def page_(path, mac=False):  # which page is handed out where Claude Code lies at PATH, or nowhere
    import pc_think as T_; was_ = T_.program, T_.sys.platform
    def lies_():
        if not path: raise OSError('not here')
        return path
    T_.program = lies_; T_.sys.platform = 'darwin' if mac else 'win32'
    try: return pc.guide_page().name
    finally: T_.program, T_.sys.platform = was_
check('every agent gets the short page where there is somebody to think with, else the long one; on a Mac that has not been tried yet', (page_('/x/claude'), page_(''), page_('/x/claude', True)), ('SKILL.md', 'steps.md', 'steps.md'))
import pc_world as PW_; kept_ = PW_.work; got_ = []; PW_.work = lambda P, job: got_.append(job) or 0; sys.modules['pc'] = pc; f_ = pathlib.Path(os.environ['PC_HOME']) / 'my job.txt'; f_.write_text('Write "a" and $b\nin two lines\n', 'utf-16')
try: [pc.main(x, t) for x, t in ((['task', str(f_)], None), (['task'], 'said on stdin\n'), (['task', 'read', 'my job.txt'], None), (['task', 'no such file.txt'], None))]
finally: PW_.work = kept_; sys.modules.pop('pc')
check('a whole job comes from a file, as PowerShell writes one, on stdin, or in words', got_, ['Write "a" and $b\nin two lines', 'said on stdin', 'read my job.txt', 'no such file.txt'])
check('pc guide prints the page with every step, with the jobs of this computer in it and without its head', (all_.getvalue()[:21], '## Steps' in all_.getvalue(), '- `pc again lamps 3`' in all_.getvalue(), 'allowed-tools' in all_.getvalue()), ('# Using this computer', True, True, False))
rows_ = [l for l in t_.split('\n') if l.startswith('- `pc again lamps')]; check('the guide tells of both that have a name, the newest first, and of no folder', rows_, ["- `pc again lamps 1` turn a picture: open_file = '..x.png', save_as = '..y.png'", "- `pc again lamps 3` make it grey: open_file = '..c.png', save_as = '..grey.png'"])
check('and of none that only looked round: that helps nobody a second time', 'pc again hall' in t_, False)
check('the rest of it stays as it is, also the second time', (t_.split('## Done on this')[0] == src_.split('## Done on this')[0], t2_ == t_, '(none yet)' in t_), (True, True, False)); pc.DOING.clear()

# a job on a website is kept like one in a program: numbers of a list become names, and the page that lay open is opened first
class Br:
    tab = 'T'; numbers = {}; url = 'https://shop.example.com/form'
    def tabs(s): return [{'targetId': 'T', 'url': s.url}]
br = Br(); pc.HELD[pc.asker()] = br; pc.DOING.clear(); web_ = lambda: pc.load(pc.DONE / 'web_example.com.json', []); wish_ = lambda t: pc.DOING.__setitem__(pc.L.me().agent, {'at': time.time(), 'began': pc.unlike(time.time()), 'apps': {}, 'want': {'web_example.com': t}, 'parts': []})
long_web = 'fill("Name", "Ann Field")\nclick(8)\nfill(3, "555 0100")\nfill("What to bring", "Three lamps and a ladder, and somebody who can hold both of them")\nprint(see())\nx = [1, 2]\nclick("Next part of the form")'
wish_('fill in the form'); br.numbers = {8: 'Cheese', 3: 'Telephone:'}; pc.web_done(long_web, 0); j = web_(); t_ = j[0]['parts'][0][1] if j else ''; check('a job on a website is kept, its numbers as names', (len(j), t_.startswith("new_tab('https://shop.example.com/form')"), "click('Cheese')" in t_, "fill('Telephone:', \"555 0100\")" in t_), (1, True, True, True))
import pc_again as A_; names_, form_ = A_.blanks(j[0]['parts']); check('each field a blank of its own name', [n for n in names_], ['page', 'name', 'telephone', 'what_to_bring']); check('filled in it is a program again', "fill('Telephone:', '1')" in A_.filled(names_, form_, "telephone = '1'")[0][1] or 'fill(\'Telephone:\', "1")' in A_.filled(names_, form_, 'telephone = "1"')[0][1], True)
wish_('fill in the form'); br.numbers = {8: None, 3: 'Telephone:'}; pc.DONE.joinpath('web_example.com.json').unlink(missing_ok=True); pc.store(pc.DONE / 'web_example.com.json', []); pc.web_done(long_web, 0); check('a number that leads to nothing by its name: not kept', len(web_()), 0)
wish_('fill in the form'); br.numbers = {}; one_ = 'new_tab("https://example.com/a"); wait_for_load()\n' + long_web.replace('click(8)\n', '').replace('fill(3, ', 'fill("Phone", '); pc.web_done(one_, 0); pc.web_done('click("Wrong way")\nclick("Back to the start of it")', 0); pc.web_done(one_.replace('Ann Field', 'Ben Moor').replace('example.com/a"', 'example.com/a/#step=1"'), 0); j = web_()
check('begun anew on the same page: only the last way counts', (len(j), [len(x['parts']) for x in j], 'Ben Moor' in str(j), 'Wrong way' in str(j), j[0]['title']), (1, [1], True, False, 'fill in the form'))
pc.WEB_LEFT[pc.asker()] = 'fill("Name", "Cy")'; pc.DOING.clear(); pc.web_done('fill("Name", "Cy")\nclick("Nowhere")', 1); check('of a program that stopped, what was done before that counts', pc.DOING[pc.L.me().agent]['parts'], [['web', "new_tab('https://shop.example.com/form'); wait_for_load()\nfill(\"Name\", \"Cy\")"]]); pc.DOING.clear(); pc.HELD.clear()
check('a page of a website by its address', [pc.program_of(n)[0] for n in ('example.com/form/a?b=1', 'https://example.com')], ['web_example.com', 'web_example.com'])

# what a step calls for belongs to the program in which it was done, also when a helper of Windows shows it
if pc.WIN:
    note_ = Window('notepad.exe', 'plan.txt - Notepad', Control('document', 'Text editor', 60, 'A plan')); prt = Window('PrintDialog.exe', 'Notepad - Print', Control('combobox', 'Printer', 60, 'Office'), Control('button', 'Print', 300)); prt.open = False; reset(note_, prt); file_of_ = H.file_of; H.file_of = staticmethod(lambda p: r'C:\Windows\PrintDialog\PrintDialog.exe' if p == prt.pid else file_of_(p))
    pc.windows(); step('key', 'notepad', 'ctrl+p'); prt.open = True; PC.front = prt; r = step('click', 'notepad', 'Print'); check('the window for printing belongs to the program that prints', (r, presses()), ('ok', ['Print']))
    other_ = Window('PrintDialog.exe', 'Notepad - Print', Control('button', 'Print', 300)); reset(note_, other_); pc.STEPPED[:] = ['', set(), 0]; pc.BROUGHT.clear(); H.file_of = staticmethod(lambda p: r'C:\Windows\PrintDialog\PrintDialog.exe' if p == other_.pid else file_of_(p)); pc.windows(); step('key', 'notepad', 'home'); check('one that was there before does not', [w['app_name'] for w in pc.matching('notepad', pc.windows())], ['notepad.exe'])
    for app_, said_, asks_, want_ in (('SearchHost.exe', 'Search', '', 'notepad.exe'), ('StartMenuExperienceHost.exe', 'Start', '', 'notepad.exe'), ('WWAHost.exe', 'Microsoft account', ': Windows itself asks', 'notepad.exe'), ('WWAHost.exe', 'Sign in', '', 'WWAHost.exe')):
        own_ = Window(app_, said_, Control('textfield', 'Search box', 60, '')); own_.open = False; reset(note_, own_); pc.STEPPED[:] = ['', set(), 0]; pc.BROUGHT.clear(); H.file_of = staticmethod(lambda p: 'C:\\Windows\\SystemApps\\' + app_ if p == own_.pid else file_of_(p)); H.set_up = lambda: asks_
        pc.windows(); step('key', 'notepad', 'home'); own_.open = True; PC.front = own_; got_ = pc.matching('notepad', pc.windows())[0]['app_name']; check(f'{said_}, which has come up during a step: ' + ('that may belong to the program' if want_ == app_ else 'no program calls for that, and the next step goes on in its own window'), got_, want_)
    del H.set_up; H.file_of = file_of_; pc.STEPPED[:] = ['', set(), 0]; pc.BROUGHT.clear()

# the tools of Windows go by their own names, and are no websites
if pc.WIN:
    for n, f in (('certmgr', 'certmgr.msc'), ('certmgr.msc', 'certmgr.msc'), ('mmsys.cpl', 'mmsys.cpl')): check(f'{n} is a tool of Windows', (str(pc.on_disk(n)).lower().endswith('system32\\' + f), pc.on_disk('..\\' + n)), (True, None))
    sys32 = os.path.join(os.environ['SystemRoot'], 'System32'); check('which of them have windows of their own as well', [pc.with_both(os.path.join(sys32, n)) for n in ('cmd.exe', 'cscript.exe', 'notepad.exe', 'nothing.exe')], [False] * 4); check('which programs live in a terminal', [pc.in_console(os.path.join(sys32, n)) for n in ('cmd.exe', 'where.exe', 'notepad.exe', 'mmc.exe', 'nothing.exe')], [True, True, False, False, False]); check('one that only opens a console: the console is meant', [str(pc.leads_to(os.path.join(sys32, n))).lower().split('\\')[-1] for n in ('dcomcnfg.exe', 'control.exe', 'notepad.exe', 'mmc.exe')], ['comexp.msc', 'none', 'none', 'none'])
    reset(); H.apps = staticmethod(lambda: [('Notes', 'notes')]); check('and no website', pc.program_of('certmgr.msc')[0], 'certmgr'); pc.store(pc.NAMES, {'photos': 'onedrive.app'}); check('nor is a program whose file is called like one', pc.program_of('photos')[0], 'onedrive-app'); pc.NAMES.unlink(missing_ok=True); pc.MENU.unlink(missing_ok=True)

# small programs inside a list of steps are kept once, each between the steps around it: kept by themselves as well, a drawing on a website was drawn twice the next time
pc.DOING.clear(); reset(Window('notes.exe', 'list - Notes', Control('document', 'Text', 60, 'x'))); was_ = pc.perform
def inner_(steps): pc.got_done('web', 'new_tab("https://shop.example/a"); wait_for_load()\nfill("Name", "Ann Miller from the third floor of the house")', ['web_shop.example']); pc.got_done('py', 'ws = 1\nprint("and a line that is long enough to be kept")', [])
pc.perform = inner_; text_ = 'open notes\ntype notes "one line that is long enough to be kept with the others"\nweb <<END\nnew_tab("https://shop.example/a"); wait_for_load()\nfill(3, "Ann Miller from the third floor of the house")\nEND\nkey notes ctrl+s\npy <<END\nws = 1\nprint("and a line that is long enough to be kept")\nEND\nwait notes saved'; pc.main(['do'], text_)
d_ = pc.DOING[pc.L.me().agent]; check('steps, a page, steps, a program, steps', ([k for k, _ in d_['parts']], 'fill("Name"' in d_['parts'][1][1], 'web <<' in str(d_['parts']), 'web_shop.example' in d_['apps'], pc.INNER), (['do', 'web', 'do', 'py', 'do'], True, False, True, {}))
def broke_(steps): inner_(steps); raise pc.Fail('step 3 of 4 stopped')
pc.DOING.clear(); pc.perform = broke_
try: pc.main(['do'], text_)
except pc.Fail: pass
check('what a program in it had done is kept when it stops half way', ([k for k, _ in pc.DOING[pc.L.me().agent]['parts']], pc.INNER), (['web', 'py'], {})); pc.perform = was_; pc.DOING.clear()

# the person's own Chrome (pc browser mine): pressed and typed is only in a tab that was opened here, or that was gone to by its name. Whatever else lies in front is the person's: before anything was opened here too, and when the list was lost with the process that kept it
class Node(Control):
    def __init__(s, *a, depth=1, aid=None, **k): super().__init__(*a, **k); s.deep, s.aid, s.front = depth, aid, False
    def node(s): return {**super().node(), 'depth': s.deep, 'states': ['selected'] if s.front else []}
def chrome_(*names):
    page = Node('document', '', 100, w=800, h=500, aid='RootWebArea'); w = Window('chrome.exe', '', cls='Chrome_WidgetWin_1')
    def tab(name, url):
        t = Node('tab', name, 0, x=10 + 100 * len([c for c in w.c if c.role == 'tab']), w=90)
        def on():
            for c in w.c: c.front = c is t
            page.name, page.value, w.title = name, url, f'{name} - Google Chrome'
        t.on = on; w.c.insert(0, t); on()
    w.c = [page] + [Node(r, n, 150 + 40 * i, v, depth=2) for i, (r, n, v) in enumerate((('button', 'Next', None), ('button', 'Send', None), ('button', 'Help', None), ('textfield', 'Name', ''), ('statictext', 'Hello', None)))]
    for n in names: tab(n, f'https://{n.lower()}.example/')
    reset(w); PC.did.clear(); return w, tab
was_, pc.browser_pid = pc.browser_pid, lambda: None; start_ = H.start; w, tab = chrome_('Mail', 'Bank'); H.start = lambda exe, args: tab('Lamps', args); pc.my_words.__dict__.pop('of', None); me_ = pc.my_words(print)
def tried_(f, *a):
    try: f(*a); return 'done'
    except Fail as e: return 'the person' if 'belongs to the person' in str(e) else str(e)
hands_ = (('click', 'Next'), ('click', 'Send'), ('fill', 'Name', 'Ann'), ('press_key', 'Enter'), ('type_text', 'Ann'), ('click_at_xy', 20, 60))
check('nothing was opened here: the tab in front is the person\'s', ([tried_(me_[n], *a) for n, *a in hands_], PC.did, PC.asked, w.c[-2].value), (['the person'] * 6, [], [], ''))
check('and may be read', (me_['page_info']()['title'], 'Next' in me_['see']()), ('Bank', True))
me_['switch_tab']('Mail'); PC.did.clear(); check('one that was gone to by its name', (tried_(me_['click'], 'Next'), PC.did), ('done', ['press Next']))
next(c for c in w.c if c.name == 'Bank').on(); PC.did.clear(); check('the person has gone to another one', (tried_(me_['click'], 'Next'), PC.did), ('the person', []))
me_['new_tab']('https://lamps.example/'); PC.did.clear(); check('one that was opened here', (tried_(me_['click'], 'Next'), PC.did), ('done', ['press Next']))
for key_, bits_, want_ in (('a', 4, main_ + '+a'), ('Command+A', 0, main_ + '+a'), ('Meta+a', 0, main_ + '+a'), ('Ctrl+C', 0, 'ctrl+c'), ('ArrowDown', 8, 'shift+down'), ('Enter', 0, 'return'), ('A', 0, 'shift+a'), ('/', 0, '/')): PC.did.clear(); check(f'press_key in the person\'s browser: {key_} {bits_ or ""}', (tried_(me_['press_key'], key_, bits_), PC.did), ('done', [f'key {want_}']))
PC.did.clear(); check('and one that does not exist types nothing there', ('banana' in tried_(me_['press_key'], 'Banana+a'), PC.did), (True, []))
pc.my_words.__dict__.pop('of', None); me_ = pc.my_words(print); PC.did.clear(); check('the list was lost', (tried_(me_['click'], 'Next'), PC.did), ('the person', [])); pc.browser_pid = was_; H.start = start_

# what breaks is told as what it is: words that are missing with the lines of the help about this command, a mistake of our own with its place. Never the whole help
import re
def told_(f, c):
    try: f(); return ''
    except Exception as e: return str(e) if isinstance(e, pc.Fail) else pc.broken(e, c)
s_ = told_(lambda: pc.main(['click']), 'click'); check('a word is missing', ('missing in "pc click"' in s_, 'pc click APP NAME' in s_, 'pc library' in s_), (True, True, False))
def breaks_(*a): return [][3]
was_ = pc.drawn; pc.drawn = breaks_; reset(); s_ = told_(lambda: pc.main(['draw', 'paint'], '<svg/>'), 'draw'); check('our own mistake', ('itself failed: IndexError' in s_, bool(re.search(r'\w\.py:\d', s_)), 'pc library' in s_), (True, True, False))
s_ = told_(lambda: pc.play([['draw', 'paint', pc.Block('<svg/>')]]), 'do'); check('and the step it happened in', ('step 1 of 1 (draw) stopped' in s_, 'itself failed: IndexError' in s_, 'pc library' in s_), (True, True, False)); pc.drawn = was_

# what holds on Linux and Mac only
if not pc.WIN:
    import contextlib, threading; soon_ = lambda secs, f: threading.Timer(secs, f).start()
    shell_ = lambda title, app='gnome-shell': {'title': title, 'app_name': app, 'hwnd': 1}
    check('what ends the work of everybody here is asked for in the windows of the desktop, and nowhere else', [bool(pc.risk(shell_('GNOME Shell'), n)) for n in ('Restart...', 'Log Out', 'Power Off', '\u5173\u673a', 'Power Off Menu', 'Lockdown', 'Screenshot')] + [bool(pc.risk(shell_('Song', 'player'), 'Restart'))], [True] * 4 + [False] * 4)
    pc.store(pc.PAST, [['type', 'xterm', 'sleep 3; echo ready now', '']]); check('the command that was typed is no answer of the terminal', [pc.shell_says(x, 'ready now', 'xterm') for x in ('$ sleep 3; echo ready now', '$ sleep 3; echo ready now\nready now\n$', 'ready now')], [False, True, True]); pc.store(pc.PAST, [])
    kept_ = H.processes, H.__dict__.get('born'), os.environ.get('PC_UP'); os.environ['PC_UP'] = '50'; up_ = [(1, 0, 'init'), (40, 1, 'terminal'), (50, 40, 'sh'), (60, 50, 'grep')]; H.processes = staticmethod(lambda: up_); H.born = staticmethod(lambda p: {60: 200.0, 70: 210.0, 50: 150.0}.get(p, 5.0)); r = [pc.started_since(100)]; up_.append((70, 1, 'gimp')); r.append(pc.started_since(100))
    H.processes, H.born = staticmethod(kept_[0]), staticmethod(kept_[1].__func__ if isinstance(kept_[1], staticmethod) else kept_[1]); os.environ.pop('PC_UP') if kept_[2] is None else os.environ.__setitem__('PC_UP', kept_[2]); check('what the caller has started beside pc is no new program', r, [False, True])

    w_ = Window('gimp', 'Untitled - GIMP', Control('button', 'New', 10)); hi_ = Window('gimp', 'Welcome to GIMP', Control('button', 'Close', 60), pid=w_.pid, b=B(200, 100, 400, 300), cls='#32770'); hi_.open = False; hi_.c[0].on = lambda: H.closing(hi_); reset(w_, hi_, seen=0); w_.open = True; kept_ = H.born, pc.ours, H.U.GetWindowLongW; H.U.GetWindowLongW = lambda h, i: 0xC00000 * (i == -16); H.born = staticmethod(lambda p: time.time() - 3); pc.ours = lambda p: True; pc.windows(); r = [pc.late('gimp')]; hi_.open = True; PC.front = hi_; OWNER[hi_.h] = w_.h; pc.store(pc.FIRST, {'at': time.time(), 'ids': {f'w-{x.h}': time.time() for x in (w_, hi_)}}); pc.windows(); PC.alive[w_.pid] = 1; r += [pc.late('gimp'), hi_.open]; OWNER.clear(); H.born, pc.ours, H.U.GetWindowLongW = staticmethod(kept_[0]), *kept_[1:]; check('a word of welcome that comes late is closed as well', r, [False, True, False])

    gone_ = []; menus_ = [Window('app', '', pid=77, cls='menu') for _ in range(2)]; w_ = Window('app', 'Drawing', Control('button', 'File', 10), pid=77); reset(w_, *menus_); kept_ = H.press; H.press = staticmethod(lambda h, c: (gone_.append(c), soon_(.12, lambda: setattr(next(m for m in reversed(menus_) if m.open), 'open', False)))); pc.all_shut(w_.row()); H.press = staticmethod(kept_); check('one escape for each open menu, though they go late', (gone_, [m.open for m in menus_]), (['escape'] * 2, [False] * 2))

    f_ = Control('textfield', None, 60, 'Click to add Title'); g_ = Control('textfield', 'Notes', 160, 'Click to add Title too'); w_ = Window('soffice', 'Untitled 1', f_, g_); reset(w_); step('click', 'soffice', 'Click to add Title'); check('a field without a name goes by what stands in it', PC.cursor is f_, True)

    b_ = Control('button', 'Discard', 60); w_ = Window('soffice', 'Save Document?', b_); reset(w_); full_ = dict(w_.b); w_.b = B(0, 0, 0, 0); node_ = b_.node(); node_['bounds'] = B(0, 0, 0, 0); soon_(.15, lambda: w_.b.update(full_)); pc.own_press('click', w_.row(), node_, {}); check('a window that has no size yet is waited for', presses(), ['Discard'])

    w_ = Window('gimp', 'GIMP', Control('button', 'New', 10)); hi_ = Window('gimp', 'Tip', Control('button', 'Close', 60), pid=w_.pid, b=B(200, 100, 400, 300), cls='#32770'); reset(hi_, w_, seen=0); pc.store(pc.FIRST, {'at': time.time(), 'ids': {f'w-{x.h}': time.time() for x in (w_, hi_)}}); OWNER[hi_.h] = w_.h; H.closing_ = H.closing; r = pc.closed('gimp', True); OWNER.clear(); check('the program is closed, and not the tip in front of it', (r, w_.open), ('ok', False))
    w_ = Window('app', 'Garden', Control('button', 'Water', 10)); reset(w_); kept_ = E.__dict__.get('over'); E.over = staticmethod(lambda h: ('d', 'Add plant')); r = pc.in_the_way(w_.row()); E.over = staticmethod(lambda h: None); r2 = pc.in_the_way(w_.row()); (setattr(E, 'over', kept_) if kept_ else delattr(E, 'over')); check('a dialog that is drawn inside the window is named', (r, r2), ('. The dialog "Add plant" lies over the rest of that window: answer or close it first', ''))

    # Kate begins with a page of welcome, and its menus hold more once a document is open
    w_ = Window('kate', 'Welcome', Control('button', 'New', 10)); reset(w_); pc.store(pc.MAPS / 'kate.json', {'lang': pc.tongue_(), 'told': 9, 'items': {'quit': ['Quit', 'menuitem', [['File', 'menuitem']], '', '']}}); kept_ = H.__dict__.get('menus'), H.__dict__.get('told_in'); many_ = [9]
    H.menus = staticmethod(lambda h: [('File', [('Save As...\tCtrl+Shift+S', []), ('Quit', [])]), ('Edit', [('Find', [('Next', [])])])]); H.told_in = staticmethod(lambda h: many_[0]); row_ = w_.row(); pc.CLAIMED[row_['id']] = pc.L.me(); asked_ = []
    for title_, n_ in (('Welcome', 9), ('a.txt', 12), ('b.txt', 30), ('b.txt', 60)):
        many_[0] = n_; row_['title'] = title_; pc.AFTER_CALL.clear(); out_ = io.StringIO()
        with contextlib.redirect_stdout(out_): pc.new_face(row_)
        asked_.append((len(pc.AFTER_CALL), 'hold 21 entries more' in out_.getvalue()))
    check('menus that have grown with a document are learned again, once', asked_, [(0, False), (0, False), (1, True), (0, False)]); pc.AFTER_CALL.clear()
    check('a name that nobody has learned is found in the menus of the bar as they are now, and its way is noted', (pc.behind_button(row_, 'save as...'), pc.known('kate')['paths']['save as...']['way'], pc.behind_button(row_, 'next'), pc.known('kate')['paths']['next']['way'], pc.behind_button(row_, 'find'), pc.behind_button(row_, 'nowhere')), (True, [['File', 'menuitem']], True, [['Edit', 'menuitem'], ['Find', 'menuitem']], False, False))
    [setattr(H, n, f) if f else delattr(H, n) for n, f in zip(('menus', 'told_in'), kept_)]; pc.CLAIMED.pop(row_['id']); [pc.LATE.pop(x / 'kate.json', None) for x in (pc.MAPS, pc.KNOW)]

    # the size of the letters in the bar of a drawing program counts only after return: pc presses that itself, and the return that follows is not pressed a second time
    f_ = Control('textfield', 'Font size (pt)', 10, '12'); w_ = Window('draw', 'Sign', f_); reset(w_); E.in_bar = staticmethod(lambda ref: True); r = [step('type', 'draw', '36', 'Font size (pt)'), step('key', 'draw', 'return'), step('key', 'draw', 'return')]
    check('a field in a bar with tools takes its text at once, and its return is pressed once', (r, f_.value, presses(), PC.did.count('key return')), (['ok', 'ok (the field had taken it already)', 'ok'], '36', ['Font size (pt)'], 1))
    f_.name = 'Search'; reset(w_); step('type', 'draw', 'x', 'Search'); r = presses(); step('type', 'draw', 'y', 'Search'); step('key', 'draw', 'tab'); step('key', 'draw', 'return'); check('one to search in is left alone', (r, PC.did.count('key return')), ([], 1))
    f_ = Control('textfield', 'Command', 10, ''); reset(Window('konsole', 'me@home: ~', f_)); r = pc.fill(PC.windows[0].row(), f_.node(), 'rm -rf x'); check('.. and never one in a window that takes commands: its return is asked about', (r, f_.value, presses(), PC.did.count('key return')), ('ok', 'rm -rf x', [], 0))
    # LibreOffice tells its bars a third of a second later what is marked now, and writes over what was put into one of their fields meanwhile: return took an empty name, and the whole text had none
    for late_, what_ in ((.3, 'is not filled before its program has told it what is marked now'), (0, '.. and in any other program at once')):
        f_ = Control('textfield', 'Font Name', 10, 'Georgia'); reset(Window('writer', 'Letter', f_)); H.late_bars = staticmethod(lambda h: late_); H.LAST[0] = t0_ = time.time(); late_ and threading.Timer(.12, lambda: setattr(f_, 'value', '')).start(); r = pc.fill(PC.windows[0].row(), f_.node(), 'Times New Roman'); took_ = time.time() - t0_; time.sleep(.15); check(f'a field in a bar {what_}', (r, f_.value, .1 < took_ < .3 if late_ else took_ < .1), ('ok', 'Times New Roman', True))
    f_ = Control('textfield', 'Font Name', 10, 'Georgia'); reset(Window('writer', 'Letter', f_)); H.late_bars = staticmethod(lambda h: .3); H.LAST[0] = t0_ = time.time() - 5; pc.fill(PC.windows[0].row(), f_.node(), 'Arial'); check('.. nor is it waited when nothing was pressed for long', (f_.value, time.time() - t0_ < 5.1), ('Arial', True)); H.late_bars = staticmethod(lambda h: 0)
    if not pc.WIN:
        def zoom(comes, qt=False, fails=False):  # a field that says yes to the cursor and does not take it. COMES: a click brings it there
            d_ = Control('document', 'Text', 200, 'Dear all'); f_ = Control('textfield', 'Zoom', 10, '100%'); reset(Window('okular', 'Report', f_, d_)); PC.cursor = d_; act_, own_, focused_, went = E.act, pc.own_press, E.focused, []; press_ = H.press
            def refuses(h, c, mine=False): raise Fail('another window came to the front', 'NOT_IN_FRONT')
            def act(ref, what, value=None, secs=2.0):
                if ref == f_.ref and what == 'press' and not qt: raise Fail('it cannot', 'ACTION_NOT_SUPPORTED')
                if what == 'press': went.append('list unfolded')
                elif what != 'focus': act_(ref, what, value, secs)
            E.act = staticmethod(act); H.press = staticmethod(lambda h, c, mine=False: went.append((c, PC.cursor.name)) or True); H.press = staticmethod(refuses) if fails else H.press; f_.on = lambda: comes or setattr(PC, 'cursor', d_); ref = type('R', (str,), {'element': ('a', '/b/2147483700')}); f_.ref = ref(f_.ref); H.S.of_qt, had = lambda e: qt, getattr(H.S, 'of_qt', None)
            try: return step('type', 'okular', '75%', 'Zoom'), went
            finally: E.act, H.press = staticmethod(act_), staticmethod(press_); had and setattr(H.S, 'of_qt', had) or had or delattr(H.S, 'of_qt')
        r = zoom(True); check('return is pressed where the text went: the cursor stood in the letter, so the field is clicked first', r, ('ok', [('return', 'Zoom')])); r = zoom(True, True); check('.. a field of Qt only takes the cursor by that, or unfolds its list: there return counts', r, ('ok', [('return', 'Zoom')]))
        r = zoom(False); check('.. and when it does not get there nothing is pressed, and that is said', ('counts only after return' in r[0], r[1]), (True, [])); r = zoom(True, True, True); check('.. nor is it said to be done when the return itself could not be pressed', ('was not pressed: another window' in r[0], r[1]), (True, []))
        try: exec(compile('def ask(): raise TimeoutError("no answer")\nask()', 'pc_kde.py', 'exec'), {})
        except TimeoutError as e: r = pc.broken(e, 'click')
        check('a desktop that does not answer is no fault of pc, and what came of it has to be looked at', ('pc itself' in r, 'Look first' in r), (False, True))
    E.in_bar = staticmethod(lambda ref: False)

# what only Windows has: looked at on every system
import contextlib, io, shutil, tempfile
# Windows 11: several documents in one window, a tab for each. The title names only the one in front, and Notepad brings back what lay in it when it was closed
class Tab(Control):
    def __init__(s, up, name, text='', saved=True): super().__init__('tab', '', 10, x=10 + 100 * len(up.tabs), w=98); s.up, s.doc, s.text, s.saved, s.cls = up, name, text, saved, 'ListViewItem'
    def node(s): return {**super().node(), 'name': s.doc + (f'. {"Unmodified" if s.saved else "Modified"}.' if s.up.app == 'notepad' else ''), 'states': ['selected'] * (s.up.on is s)}
class Tabbed(Window):
    def __init__(s, app, *tabs):
        super().__init__(app, ''); s.tabs = []; s.asks = []; s.deaf = 0; s.page = Control('textfield', 'Text editor', 60); s.page.cls = 'RichEditD2DPT'; s.add = Control('button', 'Add New Tab', 10, x=700, w=30, press=lambda: s.new('Untitled')); s.add.aid = 'AddButton'; s.shuts = {}; [s.new(*x) if isinstance(x, tuple) else s.new(x) for x in tabs]; s.on = s.tabs[0]
    def new(s, name, text='', saved=True): t = Tab(s, name, text, saved); s.tabs.append(t); s.on = t; x = s.shuts[t] = Control('button', 'Close Tab', 12, x=t.b['x'] + 60, w=20, h=20, press=lambda: s.gone(t)); x.aid = 'CloseButton'; return t
    def gone(s, t): s.asks = []; i = s.tabs.index(t); s.tabs.remove(t); s.on = s.on if s.on in s.tabs else s.tabs[max(0, i - 1)] if s.tabs else None; s.open = bool(s.tabs)
    def key(s, c):  # as long as the question is fading away it swallows every key
        if c == 'escape': s.deaf = time.time() + .25 if s.asks else 0; s.asks = []
        elif time.time() < s.deaf: PC.did.append('swallowed')
        elif c == 'ctrl+w' and s.on.saved: s.gone(s.on)
        elif c == 'ctrl+w': t = s.on; s.asks = [Control('button', n, 300, x=100 * i, w=90, press=p) for i, (n, p) in enumerate((('Save', None), ("Don't save", lambda: s.gone(t)), ('Cancel', lambda: s.asks.clear())))]
    title = property(lambda s: ('*' * (not s.on.saved) + s.on.doc + {'notepad': ' - Notepad', 'explorer': ' - File Explorer'}.get(s.app, '')) if s.__dict__.get('on') else '', lambda s, v: None)
    c = property(lambda s: s.all_(), lambda s, v: None)
    def all_(s): s.page.value = s.on.text if s.__dict__.get('on') else ''; return [*s.tabs, *([s.page, s.add] if s.app == 'notepad' else [s.shuts[t] for t in s.tabs]), *s.asks]
kept_ = pc.WIN, E.act, H.press, pc.is_program; pc.WIN = True; pc.is_program = lambda q: q in ('notepad', 'file explorer', 'explorer', 'windowsterminal', 'terminal')
def act_(ref, what, *a): w, c = by_ref(ref); return setattr(w, 'on', c) if what == 'select' and isinstance(c, Tab) else kept_[1](ref, what, *a)
E.act = staticmethod(act_); H.press = staticmethod(lambda h, c, mine=False: (PC.did.append(f'key {c}'), win(h).key(c)) if isinstance(win(h), Tabbed) else kept_[2](h, c, mine)); H.titles_in = staticmethod(lambda h, kind: [t.doc for t in win(h).tabs] if isinstance(win(h), Tabbed) and win(h).app == 'explorer' else [])
names_ = lambda w: [t.doc for t in w.tabs]
def tried_(f, *a):
    try: return str(f(*a))
    except Fail as e: return 'FAIL ' + str(e)
try:
    n_ = Tabbed('notepad', ('a.txt', 'one'), ('b.txt', 'two')); reset(n_); check('a document behind another one goes by its name', (pc.window('b.txt')['title'], n_.on.doc, tried_(pc.window, 'c.txt')[:32]), ('b.txt - Notepad', 'b.txt', 'FAIL no open window matches "c.txt"'[:32]))
    n_.on = n_.tabs[0]; r = step('click', 'b.txt', 'Text editor'); check('.. in every step', (r, n_.on.doc, presses()), ('ok', 'b.txt', ['Text editor']))
    r = tried_(pc.closed, 'b.txt'), tried_(pc.closed, 'a.txt', True); check('a file that nobody has opened from here is not closed', (['was open before' in x for x in r], names_(n_)), ([True] * 2, ['a.txt', 'b.txt']))
    pc.lies_in(n_.row(), ['a.txt'], ['b.txt']); n_.on = n_.tabs[0]; check('one that was goes alone', (tried_(pc.closed, 'b.txt'), names_(n_), n_.open), ('ok: only that. The window stays, with "a.txt"', ['a.txt'], True))
    n_ = Tabbed('notepad', ('mine.txt', 'x', False), ('their.txt', 'y', False)); reset(n_); pc.lies_in(n_.row(), ['their.txt'], ['mine.txt']); r = tried_(pc.closed, 'mine.txt'); check('what is not saved is asked about, and nothing is left lying over the page', ('is not saved. pc close mine.txt discard' in r, names_(n_), n_.asks), (True, ['mine.txt', 'their.txt'], []))
    n_.deaf = time.time() + .4; r = tried_(pc.closed, 'notepad', True); check('keys that a question swallowed while it was fading away are pressed once more', PC.did.count('swallowed'), 1); check('thrown away when that is said, and only what is ours: Notepad keeps the rest by itself', (r, names_(n_), n_.open, PC.did[-1]), ('ok', ['their.txt'], False, 'close *their.txt - Notepad'))
    n_ = Tabbed('notepad', ('their.txt', 'y', False)); reset(n_, seen=0); pc.lies_in(n_.row(), ['their.txt'], ['more.txt']); n_.new('more.txt', 'z'); n_.new('new of theirs.txt', 'z', False); r = tried_(pc.closed, 'notepad', True), tried_(pc.closed, 'notepad', True)
    check('in a window of the person only what was opened from here', (r[0], 'was open before' in r[1], names_(n_), n_.open), ('ok: only what came up with the work. The window stays, with "their.txt", "new of theirs.txt"', True, ['their.txt', 'new of theirs.txt'], True))
    n_ = Tabbed('notepad', 'Shopping list', ('v1.2', '', False)); reset(n_); r = tried_(pc.closed, 'notepad', True); check('a text without a file is ours in a window of ours, also when its first line has a dot in it', (r, n_.open), ('ok', False))
    n_ = Tabbed('notepad', ('a.txt', 'one'), ('last week', 'old', False)); reset(n_); w_, r = pc.a_page(n_.row(), {}, None); check('whoever opens Notepad gets an empty page, and hears what has come back', (n_.on.doc, w_['title'], 'an empty page' in r and '"a.txt", "last week"' in r, pc.lay_in(w_)), ('Untitled', 'Untitled - Notepad', True, [['a.txt', 'last week'], []]))
    r = tried_(pc.closed, 'last week', True); n_.on.text, n_.on.saved, n_.on.doc = 'milk', False, 'milk'; r2 = tried_(pc.closed, 'notepad'), tried_(pc.closed, 'notepad', True); check('.. and what has come back stays', ('was open before' in r, 'is not saved' in r2[0], r2[1], names_(n_)), (True, True, 'ok', ['a.txt', 'last week']))
    n_ = Tabbed('notepad', 'Untitled'); reset(n_); r = pc.a_page(n_.row(), {}, None); check('an empty one is taken as it is', (names_(n_), r[1]), (['Untitled'], ''))
    n_ = Tabbed('notepad', ('a.txt', 'one'), ('b.txt', 'two')); reset(n_, seen=0); n_.on = n_.tabs[1]; r = pc.a_page(n_.row(), {n_.row()['id']: ['a.txt']}, 'b.txt'); check('a file that was opened in a window of the person is noted as ours', (r[1], pc.lay_in(n_.row()), names_(n_)), ('', [['a.txt'], ['b.txt']], ['a.txt', 'b.txt']))
    n_ = Tabbed('notepad', 'x.txt', 'a.txt', 'a.txt'); reset(n_); n_.on = n_.tabs[0]; r = tried_(pc.window, 'a.txt'); check('two of one name are told apart', ('2 tabs are called "a.txt"' in r, '"a.txt. Unmodified.#1"' in r and '"a.txt. Unmodified.#2"' in r), (True, True))
    n_ = Tabbed('explorer', 'Home', 'Pictures'); reset(n_); r = tried_(pc.closed, 'Pictures'), names_(n_), tried_(pc.closed, 'Home'), n_.open; check('a folder among several is closed alone, the last one with its window', r, ('ok: only that. The window stays, with "Home"', ['Home'], 'ok', False))
    n_ = Tabbed('explorer', 'Home', 'Pictures'); reset(n_); r = tried_(pc.closed, 'explorer'), names_(n_), n_.open; check('the program closes with all of them', r, ('ok', ['Home', 'Pictures'], False))
    n_ = Tabbed('windowsterminal', 'PowerShell', 'cmd'); reset(n_); plus_ = Control('button', '+', 10, x=300, w=31); plus_.aid = 'PrimaryButton'; more_ = [Control('button', n, 300, x=x, w=130, press=p) for n, x, p in (('Close all', 100, lambda: setattr(n_, 'open', False)), ('Cancel', 240, None))]; more_[0].aid, more_[1].aid = 'PrimaryButton', 'CloseButton'
    kept2_ = H.U.PostMessageW; H.U.PostMessageW = lambda h, *a: n_.asks.extend(more_); n_.shuts[n_.tabs[0]].b['x'] = 400; n_.all_ = lambda: [*Tabbed.all_(n_), plus_]
    try: r = tried_(pc.closed, 'windowsterminal'), n_.open, presses()
    finally: H.U.PostMessageW = kept2_
    check('the terminal asks whether all of its tabs are meant: yes', r, ('ok', False, ['Close all']))
finally: pc.WIN, E.act, H.press, pc.is_program = kept_; pc.TABS_OF.unlink(missing_ok=True)

# a kind of file for which Windows has no program: it would ask in a window that lies over everything
kept_ = pc.WIN, pc.start_apps, H.__dict__.get('opener'), H.__dict__.get('able'); pc.WIN = True; pc.start_apps = lambda fresh=False: [{'name': n, 'id': n} for n in ('Notepad', 'WinRAR', 'Calendar')]; H.opener = staticmethod(lambda f: 'C:\\WINDOWS\\system32\\OpenWith.exe'); H.able = staticmethod(lambda k: [*{'.7z': ['WinRAR', 'Office XML Handler'], '.ics': ['Calendar']}.get(k, []), 'Notepad', 'Adobe Acrobat'])
d_ = pathlib.Path(tempfile.mkdtemp()); [(d_ / n).write_bytes(b) for n, b in (('a.toml', b'x = 1\r\n'), ('b.7z', b'7z\xbc\xaf\x27\x1c\x00\x04'), ('c.ics', 'BEGIN:\u00fc'.encode()), ('d', b''), ('e.qqq', b'\x00\x01'), ('f.txt', 'h\u00e9'.encode('utf-16')), ('g.log', 'gr\u00fc\u00df'.encode('latin-1')))]
try:
    out_ = io.StringIO()
    with contextlib.redirect_stdout(out_): r = [tried_(pc.settled, d_ / n) for n in ('a.toml', 'c.ics', 'd', 'b.7z', 'e.qqq')]
    check('a plain text goes to Notepad', ([eval(x)[0] for x in r[:3]], 'no program for .toml files. This one is plain text' in out_.getvalue(), 'Calendar could open it as well' in out_.getvalue(), 'files without an ending' in out_.getvalue()), (['notepad'] * 3, True, True, True))
    check('for anything else the program has to be named, with those that can', ('no program for .7z files. WinRAR can open them' in r[3] and f'pc open "WinRAR" "{d_ / "b.7z"}"' in r[3], 'Handler' in r[3], 'none of those here says' in r[4] and 'pc open "PROGRAM"' in r[4]), (True, False, True))
    check('what is text, and what is not', [pc.is_text(d_ / n) for n in ('a.toml', 'b.7z', 'c.ics', 'd', 'e.qqq', 'f.txt', 'g.log')], [True, False, True, True, False, True, True])
finally: pc.WIN, pc.start_apps = kept_[:2]; [setattr(H, n, f) if f else delattr(H, n) for n, f in zip(('opener', 'able'), kept_[2:])]; shutil.rmtree(d_, True)

# a window that takes its time to tell what is in it is not asked again as long as it looks the same. What comes up in it is seen all the same: a question of Notepad lay over the page for five seconds, and was taken for a new text in it
from PIL import Image, ImageDraw
page_ = Control('textfield', 'Page', 60, x=10, w=560, h=300, value='old'); s_ = Window('slowly', 'Slowly', Control('tab', 'a.txt', 10, x=10, w=90), Control('textfield', 'Name', 35, x=10, w=200), page_); reset(s_); marks_ = []; many_ = [0]; kept_ = pc.look, E.tree, pc.slow_to_tell; o_ = s_.b
def drawn_(w=None): im = Image.new('RGB', (600, 400), 'white'); d = ImageDraw.Draw(im); [d.rectangle((x, y, x + b - 1, y + h - 1), fill=(c,) * 3) for x, y, b, h, c in marks_]; return im
def told_(h, *a, **k): many_[0] += 1; return kept_[1](h, *a, **k)
def shown_(marks, *more, value=None):  # how often it was asked for all of it once it looks like that, and what it tells
    s_.c[3:] = []; marks_.clear(); page_.value = 'old'; pc.SLOW.clear(); pc.SLUGS.add(s_.h); pc.tree(s_.row()); many_[0] = 0; s_.c.extend(more); s_.c[1].value = value; page_.value = 'new'; got = [marks_.__setitem__(slice(None), m) or pc.tree(s_.row()) for m in marks][-1]; return many_[0], [n['name'] for n in got][3:], str(next(n for n in got if n['name'] == 'Name')['value'])[:4], str(next(n for n in got if n['name'] == 'Page')['value'])[:3]
pc.look = drawn_; E.tree = staticmethod(told_); pc.slow_to_tell = lambda *a: None; at_ = lambda x, y, b, h, c: (x - o_['x'], y - o_['y'], b, h, c)
try:
    check('a slow window that looks the same is not asked', shown_([[]])[:2], (0, []))
    check('.. nor for a cursor that blinks', shown_([[at_(40, 64, 1, 16, 0)]])[:2], (0, []))
    check('.. and where only a field looks different that one alone', shown_([[at_(20, 40, 60, 10, 0)]], value='Anna'), (0, [], 'Anna', 'old'))
    check('a question that lies over a large text is seen', shown_([[(0, 0, 600, 400, 170), (180, 100, 260, 160, 255)]], Control('button', "Don't save", 200, x=300, w=90)), (1, ["Don't save"], 'None', 'new'))
    check('.. also one that fades in', shown_([[(0, 0, 600, 400, 255 - 14 * i)] for i in range(7)], Control('button', "Don't save", 200, x=300, w=90))[1], ["Don't save"])
    check('.. and a small list over it', shown_([[at_(60, 100, 90, 18, 120)]], Control('option', 'Paste', 100, x=60, w=90))[:2], (1, ['Paste']))
    check('with another tab everything is another one', shown_([[at_(20, 14, 40, 8, 90), at_(20, 66, 40, 10, 0)]])[::3], (1, 'new'))
finally: pc.look, E.tree, pc.slow_to_tell = kept_[0], staticmethod(kept_[1]), kept_[2]; pc.SLOW.clear(); pc.SLUGS.clear()
was_ = pc.WIN; pc.WIN = True; r = s_.row(); pc.slow_to_tell(r, 1.2); a_ = pc.sluggish(r), pc.sluggish({**r, 'hwnd': 5}); pc.slow_to_tell(r, .2); b_ = pc.sluggish(r); pc.slow_to_tell(r, .05); check('one that only took its time while it was starting is asked every time', (a_, b_, pc.sluggish(r), pc.sluggish({**r, 'hwnd': 5})), ((True, True), True, False, False)); pc.WIN = was_; pc.SLUGS.clear()


# Preview hands the cursor on from the name to the tags, right after the kind of file was chosen: the whole path became a tag, and pc said ok
def wanders(times, after='ctrl+a', grows=False):  # a field that takes no text from outside. Right after it was marked the cursor is in the next one, so many times
    name_ = Control('textfield', 'Export As:', 10, 'photo', takes=False); tags_ = Control('textfield', 'Tags:', 60, 'red'); reset(Window('preview', 'Export', name_, tags_)); left_ = [times]; press_, focused_ = H.press, E.focused; asked_ = [0]
    def away(): left_[0] -= 1; PC.cursor = tags_
    def press(h, c, mine=False): r = press_(h, c, mine); c == after and left_[0] > 0 and away(); return r
    def focused(secs=1.0):  # LATE: only once it was asked who has the cursor
        n = focused_(); asked_[0] += 1; after == 'late' and PC.marked and left_[0] > 0 and away(); return n
    if grows: name_.on = lambda: name_.b.update(x=0, y=100, width=600)
    H.press, E.focused = staticmethod(press), staticmethod(focused)
    try: return step('type', 'preview', 'small', 'Export As:'), name_.value, tags_.value, len(presses())
    finally: H.press, E.focused = staticmethod(press_), staticmethod(focused_)
check('a field that is named gets the text, also when the cursor has gone on to the next one meanwhile: it is fetched back', wanders(2), ('ok (as keys)', 'small', 'red', 3))
check('.. also when it goes only at the last moment', wanders(1, 'late'), ('ok (as keys)', 'small', 'red', 2))
r = wanders(99); check('.. and when it never stays there nothing is typed, and that is said', ('nothing was typed: the field "Export As:" does not keep the cursor, it has gone to textfield "Tags:"' in r[0], *r[1:]), (True, 'photo', 'red', 4))
check('.. a field that grows or moves when it takes the cursor is still the same one', wanders(0, grows=True), ('ok (as keys)', 'small', 'red', 1))
def slides(when, steps=1, what='type'):  # Preview's window grows when another kind of file is chosen, and all in it slides up by a row, WHEN: while the pointer is on its way, or just before
    name_ = Control('textfield', 'Export As:', 110, 'photo', takes=False); tags_ = Control('textfield', 'Tags:', 150, 'red'); ok_ = Control('button', 'Save', 230); no_ = Control('button', 'Delete', 270); reset(Window('preview', 'Export', name_, tags_, ok_, no_)); left_ = [steps]; go_, front_ = H.go, H.front
    def slide(): left_[0] -= 1; [c.b.update(y=c.b['y'] - 40) for c in (name_, tags_, ok_, no_)]
    def go(h, x, y, *a): when == 'on the way' and left_[0] > 0 and slide(); return go_(h, x, y, *a)
    def front(h): when == 'before' and left_[0] > 0 and slide(); return front_(h)
    H.go, H.front = staticmethod(go), staticmethod(front)
    try: return (step('type', 'preview', 'small', 'Export As:'), name_.value, tags_.value) if what == 'type' else (step('click', 'preview', 'Save'), presses())
    finally: H.go, H.front = staticmethod(go_), staticmethod(front_)
check('a field that slides away while the pointer is on its way is clicked where it is then, and not what lies there now', [slides(k, n) for k in ('on the way', 'before') for n in (1, 2)], [('ok (as keys)', 'small', 'red')] * 4)
check('.. and so is a button', [slides('on the way', n, 'click') for n in (1, 2)], [('ok', ['Save'])] * 2)

# what a program can do with one text is said when it is studied
def said_(name, app='x'):
    out_ = io.StringIO()
    with contextlib.redirect_stdout(out_): pc.one_step({'items': {'a': [name, 'menuitem', [['Tools', 'menu']], '', '']}}, app)
    return f'its own: Tools > {name.rstrip(".")}. One' in out_.getvalue()
check('a program that takes code in a window of its own', [said_(n) for n in ('Nyquist Prompt...', 'Python Console', 'Error Console', 'Command Prompt', 'Prompt before closing')], [True, True, False, False, False])

# the page for saving lies open beside the drawing (Inkscape): nothing is looked for in the menus. And a command that changes nothing at all is not waited for
folder_ = pathlib.Path(tempfile.mkdtemp()); atexit.register(shutil.rmtree, folder_, True); f_ = Control('textfield', 'Filename', 60, str(folder_ / 'old.png')); b_ = Control('button', 'Save', 100, press=lambda: (pathlib.Path(f_.value).write_bytes(b'\x89PNG\r\n' + bytes(9)), setattr(w_, 'title', '*Sign'))); w_ = Window('draw', 'Sign', Control('tab', 'Export', 20), f_, b_); reset(w_); press_ = pc.press; asked_ = []
def nothing_(*a, **k): asked_.append(a[2]); raise Fail('nothing came of it', 'NO_EFFECT')
pc.press = nothing_; r = step('save', 'draw', str(folder_ / 'new.png')); check('saving goes through a page that is open already', (r[:11], presses(), asked_, sorted(x.name for x in folder_.iterdir())), ('ok, written', ['Save'], [], ['new.png'])); check('.. and tells what the star in the title is', 'stands for no change of yours' in r, True)
k_ = {'lang': pc.tongue_(), 'items': {'clone stamp': ['Clone Stamp', 'switch', [], 'l', ''], 'pan': ['Pan', 'switch', [], 'h', ''], 'save': ['Save', 'menuitem', [['File', 'menuitem']], 'ctrl+s', '']}, 'says': {'clone stamp': 'Ctrl-left click to set origin, left click to paint', 'pan': 'Moves the view'}}
pc.MAPS.mkdir(exist_ok=True); pc.store(pc.MAPS / 'stamps.json', k_); r = pc.page(k_), pc.page(k_, 10)[0], [e[0] for e in pc.where_known('stamps', 'paint over a spot')], [e[0] for e in pc.where_known('stamps', 'save it')]; used_ = 'how they are used: Clone Stamp: Ctrl-left click to set origin, left click to paint'
check('what a tool says of the hand it wants stands on the page of its program, and it is found by what it is for', r, (['in plain sight: Clone Stamp l | Pan h', 'File: Save ctrl+s', used_], used_, ['Clone Stamp'], ['Save']))
w_ = Window('draw', 'Sign', Control('button', 'Fill', 60)); tab_ = Control('tab', 'Export', 20, press=lambda: w_.c.__delitem__(slice(1, None))); pc.press = lambda *a, **k: w_.c.extend([Control('tab', 'Sign', 5), tab_, f_, b_]); reset(w_); pc.MAPS.mkdir(exist_ok=True); pc.store(pc.MAPS / 'draw.json', {'lang': pc.tongue_(), 'items': {'export': ['Export...', 'menuitem', [['File', 'menu']], '', '']}})
r = step('save', 'draw', str(folder_ / 'side.png')); check('a page that only came up for this goes again, by its tab', (r[:11], presses(), [c.name for c in w_.c]), ('ok, written', ['Save', 'Export'], ['Fill'])); pc.press = nothing_
if not pc.WIN:
    e_ = Control('textfield', 'Name', 60, 'Good morning.txt'); v_ = Window('editor', 'Save a File', e_, Control('button', 'Cancel', 80), Control('button', 'Save', 100, press=lambda: (pathlib.Path(e_.value).write_bytes(b'Dear all'), setattr(v_, 'open', False))), cls='#32770'); w_ = Window('editor', 'Good morning', Control('button', 'Main Menu', 20)); v_.pid = w_.pid; reset(w_); had = H.press, getattr(H.S, 'kit', None); H.S.kit = lambda h: 'GTK'
    H.press = staticmethod(lambda h, c, mine=False: setattr(e_, 'value', 'up.sh' + e_.value) if c == 'return' else had[0](h, c)); pc.press = lambda *a, **k: (PC.windows.insert(0, v_), setattr(PC, 'front', v_)); pc.store(pc.MAPS / 'editor.json', {'lang': pc.tongue_(), 'items': {'save as': ['Save As...', 'menuitem', [['Main Menu', 'switch']], '', '']}})
    r = step('save', 'editor', str(folder_ / 'notes.txt')); check("GTK 4's window for saving: its list of what lies in that folder would take the return key and put a name of its own before the path", (r[:11], e_.value, presses()), ('ok, written', str(folder_ / 'notes.txt'), ['Save'])); H.press, H.S.kit = staticmethod(had[0]), had[1]; had[1] or delattr(H.S, 'kit'); pc.press = nothing_
    class Off(Control):  # a button that is switched off now and then, and called otherwise
        def node(s): return {**super().node(), 'name': s.says() if hasattr(s, 'says') else s.name, 'states': ['disabled'] if s.off() else []}
    def files_(editor, tried):  # GNOME Files as the window for saving: its field takes a name and no path, and the layer goes to the folder for whoever types one (test_behind). A name that is there already makes Save a Replace, and is asked about in the same window
        v = Window('editor', 'Save a File', cls='#32770'); v.pid = editor.pid; v.at = v.first = pathlib.Path('/home/ann'); e = Control('textfield', 'File Name', 600, 'Good morning.txt', takes=False)
        def written(): (v.at / e.value).write_bytes(b'Dear all, once more'); v.open = False
        def asked(): v.c = [Control('statictext', f'“{e.value}” already exists in “{v.at.name}”. Saving will replace or overwrite its contents.', 200), Control('button', 'Cancel', 300), Control('button', 'Replace', 340, press=written)]
        back = Off('button', 'Back', 10); back.off = lambda: v.at == v.first; here_ = Off('button', '', 10, x=300); here_.off, here_.says = lambda: False, lambda: v.at.name; go = Off('button', 'Save', 650, press=lambda: asked() if (v.at / e.value).exists() else written()); go.off, go.says = lambda: '/' in e.value, lambda: 'Replace' if (v.at / e.value).exists() else 'Save'; v.c = [back, here_, e, go]
        def insert(g, x): x = pathlib.Path(x); tried.append(str(x)); v.at, e.value = x.parent, x.name; return True
        return v, insert
    w_ = Window('editor', 'Good morning', Control('button', 'Main Menu', 20)); reset(w_); had = H.insert, getattr(H.S, 'kit', None); H.S.kit = lambda h: 'GTK'; pc.store(pc.MAPS / 'editor.json', {'lang': pc.tongue_(), 'items': {'save as': ['Save As...', 'menuitem', [['Main Menu', 'switch']], '', '']}}); r = []
    def opens_(*a, **k): v, put_ = files_(w_, tried_); H.insert = staticmethod(put_); PC.windows.insert(0, v); PC.front = v
    pc.press = opens_
    for n_, over_ in (('list.txt', ()), ('plan.txt', ()), ('old.txt', ('over',))):
        n_ == 'old.txt' and (folder_ / n_).write_text('from last week'); tried_ = []; PC.did.clear(); x = step('save', 'editor', str(folder_ / n_), *over_); r.append((x[:11], tried_, [d for d in PC.did if d.startswith('press S') or d.startswith('press R')], (folder_ / n_).read_text() if (folder_ / n_).exists() else None))
    check('a window for saving that takes only a name: the whole path is typed there all the same, and the layer goes to the folder. What is there already is written over only when that was said', r, [('ok, written', [str(folder_ / 'list.txt')], ['press Save'], 'Dear all, once more'), ('ok, written', [str(folder_ / 'plan.txt')], ['press Save'], 'Dear all, once more'), ('ok, written', [str(folder_ / 'old.txt')], ['press Save', 'press Replace'], 'Dear all, once more')])
    H.insert, H.S.kit = staticmethod(had[0]), had[1]; had[1] or delattr(H.S, 'kit'); pc.press = nothing_
    d_ = Control('textfield', 'Page', 200, 'one two three', h=400); w_ = Window('editor', 'Letter', d_); reset(w_); PC.cursor = d_; had, went, r = (getattr(E, 'mark_text', None), getattr(E, 'marked', None)), [], []; E.mark_text, E.marked = staticmethod(lambda *a: went.append(a[1]) or 'two three'), staticmethod(lambda ref: (4, 13) if len(went) > late_ else None)
    for late_ in (0, 1, 2): went.clear(); PC.did.clear(); r.append((step('mark', 'editor', 'two three'), len(went), PC.did.count('key shift')))
    E.mark_text, E.marked = staticmethod(had[0]), staticmethod(had[1]); check('words that were marked and are not a moment later are marked once more, after a key that does nothing. When the program does not say so even then, that is told', r, [('ok, marked: "two three"', 1, 0), ('ok, marked: "two three"', 2, 1), ('ok, marked: "two three". But editor does not say that it still is: look before you go on', 2, 1)])
    d_ = Control('textfield', 'Page', 200, 'Dear all', h=400); w_, v_ = Window('editor', 'Letter', d_), Window('editor', 'Save a File', Control('button', 'Cancel', 200, h=400), cls='#32770'); v_.pid = w_.pid; had = E.act, getattr(E, 'caret', None); E.caret = staticmethod(lambda ref, to=None: 3)
    def refuses(ref, what, value=None, secs=2.0): raise Fail('that control cannot do this', 'ACTION_NOT_SUPPORTED')
    E.act = staticmethod(refuses); reset(w_); pc.into(w_.row(), d_.node()); r = presses(); PC.windows.insert(0, v_); PC.front = v_; pc.into(w_.row(), d_.node()); check('the cursor goes back into the text by a click, but not when a window lies over it by now', (r, presses()), (['Page'], ['Page']))
    b_ = Control('button', 'Main Menu', 20); w_.c.append(b_); reset(w_); PC.cursor = b_; pc.LED[2:] = b_.node()['ref_id'], d_.node()['ref_id']; own_, tried_ = pc.own_press, []
    def comes(*a): tried_.append(a[2]['name']); raise Fail('"Page" has gone meanwhile, the program shows something else now', 'STALE_REF')
    pc.own_press = comes
    try: pc.fold_back(w_.row()); r = 'quiet'
    except Fail as x: r = str(x)
    pc.own_press = own_; check('.. and when the window comes up in that very moment, that is no error of what has brought it up', (r, tried_), ('quiet', ['Page'])); E.act = staticmethod(had[0]); had[1] or delattr(E, 'caret')
reset(Window('draw', 'Sign', Control('button', 'Fill', 60))); pc.MAPS.mkdir(exist_ok=True); pc.store(pc.MAPS / 'draw.json', {'lang': pc.tongue_(), 'items': {pc.clean(n): [n, 'menuitem', [['File', 'menu']], '', ''] for n in ('Export...', 'Save As...', 'Save a Copy...')}}); t0 = time.time(); r = step('save', 'draw', str(folder_ / 'x.png')); pc.press = press_
check('what holds for all commands is said once, and soon', (len(asked_) > 1, r.count('no window for a file came up'), all(n in r for n in asked_), time.time() - t0 < 2 * len(asked_) + 2), (True, 1, True, True)); pc.LATE.pop(pc.MAPS / 'draw.json', None)
if pc.WIN:
    d_ = Control('document', 'Page', 200, 'Dear all', h=400); e_ = Control('textfield', 'File name:', 60, 'Untitled.txt'); b_ = Control('button', 'Save', 100, press=lambda: (pathlib.Path(e_.value).write_text(d_.value), setattr(v_, 'open', False))); w_, v_ = Window('scribe', 'Letter', d_), Window('scribe', 'Save As', e_, b_, cls='#32770'); v_.pid = w_.pid; reset(w_); PC.cursor = d_; got_ = []; names_ = 'press', 'mark', 'holds', 'root', 'focus', 'take_out'; had = {n: vars(H).get(n) for n in names_}
    def press(h, c, mine=False):
        got_.append(c); H.LAST[0] = time.time()
        if c == 'return': hit(v_, b_)
        elif got_.count(c) < 2: threading.Timer(.1, lambda: setattr(d_, 'value', d_.value + 'S')).start()
        else: PC.windows.insert(0, v_); PC.front, PC.cursor = v_, e_
        return True
    def out_(h, i): got_.append('out'); d_.value = d_.value[:i] + d_.value[i + 1:]; return True
    for n, f in zip(names_, (press, lambda h: (len(d_.value), len(d_.value) * 0x10001) if h == 5 else None, lambda h: d_.value, lambda h: w_.h, lambda: types.SimpleNamespace(focus=5 if PC.cursor is d_ else 6, flags=0, menu=0), out_)): setattr(H, n, staticmethod(f))
    r = step('save', 'scribe', str(folder_ / 'letter.txt')); [setattr(H, n, f) for n, f in had.items()]; check('when the shortcut for saving has come as its letter, that is not saved with the rest', (r[:11], got_[:3], (folder_ / 'letter.txt').read_text()), ('ok, written', ['ctrl+shift+s', 'out', 'ctrl+shift+s'], 'Dear all'))

# a field that only gets its frame when it is clicked has unfolded no list, whatever can be read in it
from PIL import Image; kept_ = pc.look, pc.piece, pc.words; was_ = Image.new('RGB', (900, 700), 'white'); was_.paste('red', (120, 120, 160, 130)); now_ = [None]; pc.look = lambda w=None: now_[0]; pc.piece = lambda x, y, b, h: now_[0].crop((x, y, x + b, y + h)); pc.words = lambda im, *a: [{'name': n, 'at': (9, 9), 'box': (5, 5, 20, 14)} for c, n in (((255, 0, 0), 'Arial'), ((0, 0, 255), 'Bold')) if any(q == c for _, q in im.getcolors(9999))]
r = []; w_ = Window('draw', 'Sign'); reset(w_)
for more_ in (0, 1):
    now_[0] = was_.copy(); now_[0].paste('gray', (100, 100, 300, 104)); now_[0].paste('gray', (100, 160, 300, 164)); more_ and now_[0].paste('blue', (120, 140, 160, 150))
    try: r.append(pc.drawn_list(w_.row(), was_, 'Italic', secs=.3))
    except Fail as e: r.append(str(e).split('. ')[0])
pc.look, pc.piece, pc.words = kept_; check('a frame is no list, new words in it make one', r, [None, 'no "Italic" in that list'])
check('elsewhere than on Windows the picture of a window is its own, also when the bar of the desktop lies over it', pc.in_view({'hwnd': 1}), not pc.WIN)

# File > Export is no button "Export" of the dialog that lies in front: pressing that wrote a file under another name in another folder
entry_ = Control('menuitem', 'Export...', 40); drop_ = Window('photo', '', entry_, pid=88, cls='menu', b=B(0, 40, 200, 100)); drop_.open = False; CAN['menuitem'] = ['Click', 'Expand']; main_ = Window('photo', 'Untitled - Photo', Control('menuitem', 'File', 0), pid=88); main_.c[0].on = lambda: (setattr(drop_, 'open', True), PC.windows.insert(0, drop_)); ask_ = Window('photo', 'Export Image', Control('textfield', 'Name', 10, 'Untitled.png'), Control('button', 'Export', 60), pid=88, b=B(200, 100, 400, 300), cls='#32770')
known_ = lambda: (pc.MAPS.mkdir(exist_ok=True), pc.store(pc.MAPS / 'photo.json', {'lang': pc.tongue_(), 'items': {pc.clean('Export...'): ['Export...', 'menuitem', [['File', 'menuitem']], '', '']}}))
reset(ask_, main_); known_(); OWNER[ask_.h] = main_.h; PC.off.add(main_.h); r = step('click', 'photo', 'File > Export...', secs=2); check('while the dialog has to be answered nothing is pressed, and that is said', (r[:4], 'lies in front' in r, presses()), ('STOP', True, []))
PC.off.clear(); reset(ask_, main_); known_(); step('click', 'photo', 'File > Export...', secs=2); check('and one that blocks nothing is left alone: the menu is opened', presses(), ['File']); OWNER.clear(); pc.LATE.pop(pc.MAPS / 'photo.json', None); CAN.pop('menuitem')

# an entry that unfolds more, clicked, and nothing comes: Audacity shuts its first menu of that kind again at once
if not pc.WIN:
    more_ = Control('menu', 'Export', 40); drop_ = Window('sound', '', more_, pid=89, cls='menu', b=B(0, 40, 200, 100)); sub_ = Window('sound', '', Control('menuitem', 'Export as WAV', 10), pid=89, cls='menu', b=B(200, 40, 200, 100)); main_ = Window('sound', 'Sound', Control('button', 'Play', 300), pid=89); moves_ = []; CAN['menu'] = ['Click']; H.glide = staticmethod(lambda x, y, secs=0: PC.did.append(f'to {y}'))
    for comes in (True, False): reset(drop_, main_); sub_.open = True; more_.on = (lambda: PC.windows.insert(0, sub_)) if comes else None; PC.did.clear(); pc.own_press('click', drop_.row(), more_.node(), {}); moves_.append(PC.did[:])
    check('when a further menu stays shut after a click the pointer leaves the entry and comes back, and only then', moves_, [['press Export'], ['press Export', 'to 85', 'to 55']])
    way_ = getattr(H.S, 'WAYLAND', None); H.S.WAYLAND = True; moves_.clear(); click_ = H.click; H.click = staticmethod(lambda *a, **k: (click_(*a, **k), comes == 'goes' and setattr(sub_, 'open', False)))
    for comes in ('stays', 'goes', None): reset(drop_, main_); sub_.open = True; more_.on = (lambda: PC.windows.insert(0, sub_)) if comes else None; PC.did.clear(); pc.own_press('click', drop_.row(), more_.node(), {}); moves_.append(PC.did[:])
    reset(drop_, main_); PC.did.clear(); plain_ = Control('button', 'Close', 70); drop_.c.append(plain_); pc.own_press('click', drop_.row(), plain_.node(), {}); moves_.append(PC.did[:]); drop_.c.remove(plain_)
    check('on Wayland the button stays down until the further menu is there: GNOME 46 shuts all of them for one that is up again sooner. Also seen is one that goes again with the button. Every other entry is pressed as ever', moves_, [['press Export', 'up when it is there'], ['press Export', 'up when it is there', 'to 85', 'to 55'], ['press Export', 'up after a while', 'to 85', 'to 55'], ['press Close']])
    H.click = staticmethod(click_)
    if way_ is None: del H.S.WAYLAND
    else: H.S.WAYLAND = way_
    CAN.pop('menu'); del H.glide

# two of the same browser: the one of the person and the one of pc
theirs_, file_, own_ = Window('chrome', 'Mail', pid=71), Window('chrome', 'report.html', pid=71), Window('chrome', 'about:blank', pid=72); reset(theirs_, own_); kept_ = pc.browser_pid; pc.browser_pid = lambda: own_.pid; which_ = lambda: pc.matching('chrome', pc.windows())[0]['title']; pc.LATE.pop(pc.STARTED, None); first_ = which_()
pc.store(pc.STARTED, {own_.row()['id']: time.time()}); second_ = which_(); reset(file_, theirs_, own_); pc.store(pc.STARTED, {file_.row()['id']: time.time()}); third_ = which_(); PC.windows[:] = [theirs_, file_, own_]
check('the browser of pc is meant, and beside it a window that pc has opened in the other one, but never one of the person', (first_, second_, third_, which_()), ('about:blank', 'about:blank', 'report.html', 'report.html')); pc.browser_pid = kept_; pc.LATE.pop(pc.STARTED, None)

# a file is opened, and the window that shows it does not say so: a viewer that is always called the same, a page with a title of its own in a browser that runs already
import threading; kept_ = {n: H.__dict__.get(n) for n in ('start', 'opener', 'kin', 'held_up', 'cpu', 'file_of')}; was_ = pc.target, pc.leaving, pc.framed; pc.framed = lambda w: True; pc.leaving = lambda go: None; H.kin = staticmethod(lambda p, q, t: False); H.held_up = staticmethod(lambda p, *a: None); H.opener = staticmethod(lambda f: 'viewer')
png_ = pathlib.Path(tempfile.mkdtemp()) / 'beach.png'; png_.write_bytes(b'x'); pc.target = lambda n, args=(): (n, lambda w: 'beach' in w['title'])
def shows_(there, *then):  # THEN: (after how many seconds, what happens)
    reset(*there); H.start = staticmethod(lambda what, args=None, verb=None: [threading.Timer(t, f).start() for t, f in then] and 0); t0 = time.time(); r = step('open', str(png_)); return r.split('\n')[0], time.time() - t0
def comes_(w): return lambda: (PC.windows.append(w), PC.alive.__setitem__(w.pid, 1))
def names_(w, title): return lambda: (setattr(w, 'title', title), setattr(PC, 'front', w))
r, t = shows_([Window('other', 'Other')], (.1, comes_(Window('viewer', 'Image Viewer', Control('button', 'Next', 20))))); check('a viewer that is always called the same', (r, t < 2), ('open: viewer (Image Viewer)', True)); print(f'     ({t:.2f} s)')
r, t = shows_([Window('other', 'Other'), Window('viewer', 'Image Viewer', pid=71)], (.1, comes_(Window('viewer', 'Image Viewer', Control('button', 'Next', 20), pid=71)))); check('.. also when it was running before: the window that is new', (r, t < 2), ('open: viewer (Image Viewer)', True))
page_ = Window('viewer', 'Mail - Viewer', Control('button', 'Next', 20), pid=71); r, t = shows_([Window('other', 'Other'), page_], (.2, names_(page_, 'Prices of today - Viewer'))); check('a page in a window that was there before: it is called otherwise since now', (r, t < 2), ('already open: viewer (Prices of today - Viewer)', True))
r, t = shows_([Window('other', 'Other')], (.1, comes_(Window('chat', 'New message', Control('button', 'Answer', 20)))), (.7, comes_(Window('viewer', 'Image Viewer', Control('button', 'Next', 20))))); check('what comes up at the same time and opens no such files is not taken for it', (r, t < 2.6), ('open: viewer (Image Viewer)', True))
busy_ = Window('viewer', 'Viewer', Control('button', 'Next', 20)); H.cpu = staticmethod(lambda p: time.time() if busy_.title == 'Viewer' else 9e9); r, t = shows_([Window('other', 'Other')], (.1, comes_(busy_)), (1.3, names_(busy_, 'beach.png - Viewer'))); check('one that is still at work is given the time to say what it shows', (r, t < 2.6), ('open: viewer (beach.png - Viewer)', True)); H.cpu = staticmethod(kept_['cpu'])
lone_ = Window('viewer', 'Image Viewer', Control('button', 'Next', 20), pid=71); r, t = shows_([Window('other', 'Other'), lone_]); check('a file that lies open already in a viewer that does not say so: nothing new comes, and nobody waits twenty seconds for it', (r, 2 < t < 4.5), ('already open: viewer (Image Viewer)', True)); print(f'     ({t:.2f} s)')
late_ = Window('viewer', 'Image Viewer', Control('button', 'Next', 20), pid=71); H.cpu = staticmethod(lambda p: time.time() if late_ not in PC.windows else 9e9); r, t = shows_([Window('other', 'Other'), lone_], (3.6, comes_(late_))); check('but one that is still at work gets the time for its new window', (r, 3.6 < t < 5.5), ('open: viewer (Image Viewer)', True)); H.cpu = staticmethod(kept_['cpu'])
one_ = Window('viewer', 'beach.png - Viewer', Control('button', 'Next', 20)); r, t = shows_([one_]); check('a file that lies open in front already, by its whole name', (r, t < 2.6), ('already open: viewer (beach.png - Viewer)', True)); print(f'     ({t:.2f} s)')
H.opener = staticmethod(lambda f: '/opt/viewer/run-viewer'); H.file_of = staticmethod(lambda p: '/opt/viewer/view.bin'); r, t = shows_([Window('other', 'Other')], (.1, comes_(Window('view.bin', 'Pictures', Control('button', 'Next', 20))))); check('a program whose file is called otherwise, by the folder of its own in which both lie', (r, t < 2), ('open: view.bin (Pictures)', True))
for n, f_ in kept_.items(): setattr(H, n, staticmethod(f_)) if f_ else delattr(H, n)
pc.target, pc.leaving, pc.framed = was_

# where a file is put down when only the window was named: not in the side pane, which stands beside the window when it is folded away, and on no other file
folder_ = Window('files', 'inner', Control('list', 'Sidebar', 40, x=-240, w=240, h=660), Control('cell', 'delta.txt', 96, x=20, w=144, h=132)); reset(folder_); one_ = pc.landing(folder_.row())
folder_.c.append(Control('cell', 'big.txt', 300, x=300, w=300, h=300)); check('a file is put down in the window that was named, where nothing lies', (one_, pc.landing(folder_.row())), ((450, 420), (540, 644)))
folder_ = Window('nautilus', 'inner', Control('list', 'Places', 40, x=0, w=240, h=660)); reset(folder_); H.FILES = {'nautilus'}
check('nor among the places at its side, when the folder is empty, nor where that is written', pc.landing(folder_.row()), (450, 560)); del H.FILES

# a page made from the picture, before the program could tell its menus, goes as soon as it does. One of a program that tells none stays
H.told_in = staticmethod(lambda h: 40); check('a page read from the picture is made anew when the program tells its menus', [pc.off_picture(k, 1) for k in ({'items': {'a': []}, 'told': 0}, {'items': {'a': []}, 'told': 40}, {'items': {'a': []}}, {})], [not pc.WIN, False, False, False])
H.told_in = staticmethod(lambda h: 0); check('and stays when it tells none', pc.off_picture({'items': {'a': []}, 'told': 0}, 1), False)

# reading a picture takes seconds on a computer without a chip for it: whatever tells the same sooner is not kept waiting
if not pc.WIN:
    t0 = time.time(); r = [pc.sooner(lambda: time.sleep(1.5), lambda: 'told'), pc.sooner(lambda: 'read', lambda: None)]; check('what a control says comes before the reader is through, and otherwise the reader counts', (r, time.time() - t0 < 1), (['told', 'read'], True))
    def broken_(): raise Fail('no reader here')
    try: r = pc.sooner(broken_, lambda: None)
    except Fail as e: r = str(e)
    check('.. and what goes wrong in it is heard', r, 'no reader here')
    kept_ = pc.reads, pc.again_read; read_ = []; slow_ = lambda w, want=None, im=None: read_.append(want) or time.sleep(1.5) or []; pc.reads = pc.again_read = slow_
    w_ = Window('monitor', 'Monitor', Control('button', 'Stop', 20)); reset(w_); threading.Timer(.4, lambda: w_.c.append(Control('option', 'sleep', 80))).start(); t0 = time.time(); r = step('click', 'monitor', 'sleep'); check('a row that comes while the picture is read is pressed at once', (r[:2], presses(), time.time() - t0 < 1.3), ('ok', ['sleep'], True))
    w_ = Window('monitor', 'Monitor', Control('button', 'Stop', 20)); reset(w_); threading.Timer(1.3, lambda: w_.c.append(Control('statictext', 'Save As:', 80))).start(); t0 = time.time(); r = step('wait', 'monitor', 'Save As:', '5'); check('and so is a word that is waited for', (r[:2], bool(read_), time.time() - t0 < 2.3), ('ok', True, True)); pc.reads, pc.again_read = kept_
    w_ = Window('monitor', 'Monitor', Control('button', 'Stop', 20)); reset(w_); real_ = E.tree; asked_ = []; E.tree = staticmethod(lambda h, *a, **k: asked_.append(h) or real_(h, *a, **k)); pc.locate('monitor', 'Nothing here', 0, menus=False); E.tree = staticmethod(real_); check('one round of a search reads a window once', len(asked_), 1)
    kept_ = pc.target, H.start, H.__dict__.get('born'), pc.leaving, H.__dict__.get('kin'), pc.framed; pc.framed = lambda w: True; pc.leaving = lambda go: None; H.born = staticmethod(lambda p: time.time()); H.kin = staticmethod(lambda p, q, t: False); pc.target = lambda n, args=(): (n, lambda w: pc.short(w) == n.lower())
    def opens_(w): reset(Window('other', 'Other')); H.start = staticmethod(lambda what, args=None, verb=None: PC.windows.append(w) or PC.alive.__setitem__(w.pid, 1)); t0 = time.time(); r = step('open', w.app); return r[:2], time.time() - t0
    full_ = opens_(Window('settings', '', *(Control('button', f'Page {i}', 20 * i) for i in range(1, 8)))); bare_ = opens_(Window('viewer', '', Control('button', 'Stop', 20)))
    held_ = H.__dict__.get('held_up'); reset(Window('audacity', 'Audacity', Control('button', 'Play', 20))); H.start = staticmethod(lambda what, args=None, verb=None: 4711); H.held_up = staticmethod(lambda p, *a: (255, 'Audacity is already running')); t0 = time.time(); r = step('open', 'audacity'); check('a program that suffers no second one of itself: the one that runs is meant', (r[:22], time.time() - t0 < 4), ('already open: audacity', True)); H.held_up = held_
    had_ = {n: H.__dict__.get(n) for n in ('born', 'held_up', 'start')}; H.born = staticmethod(lambda p: 1.0); H.held_up = staticmethod(lambda p, *a: None); reset(Window('other', 'Other')); H.start = staticmethod(lambda what, args=None, verb=None: PC.windows.append(Window('shelf', 'home', Control('button', 'Up', 20))) or 4711); t0 = time.time(); r = step('open', 'files')
    check('what was started has ended and handed over to a program that ran before: the window that is new is the one', (r[:15], time.time() - t0 < 2.5), ('open: shelf (ho', True))
    for n, f_ in had_.items(): setattr(H, n, f_) if f_ else delattr(H, n)
    had_ = {n: H.__dict__.get(n) for n in ('aimed', 'file_of', 'held_up')}; H.aimed = staticmethod(lambda i: ('/opt/office/bin/office', '')); H.held_up = staticmethod(lambda p, *a: (0, '')); r = []
    for f_ in ('/opt/office/bin/office.bin', '/opt/other/other'): H.file_of = staticmethod(lambda p: f_); reset(Window('soffice', 'Document Recovery', Control('button', 'Discard', 20), cls='#32770')); r.append(step('open', 'writer'))
    check('a program that has ended because the one that runs still has a question: that is said', r, ['STOP "writer" has ended without showing a window. "Document Recovery" was open already and has to be answered first: pc see soffice', 'STOP "writer" has ended without showing a window'])
    for n, f_ in had_.items(): setattr(H, n, f_) if f_ else delattr(H, n)
    was_ = pc.start_apps, pc.SYS, H.__dict__.get('aimed'), os.getcwd(); pc.start_apps = lambda fresh=False: [{'name': 'GNU Image Manipulation Program', 'id': '/usr/share/applications/gimp.desktop'}]; pc.SYS = 'linux'; H.aimed = staticmethod(lambda i: ('/usr/bin/gimp', '')); d_ = tempfile.mkdtemp(); [os.mkdir(os.path.join(d_, n)) for n in ('gimp', 'letters')]; os.chdir(d_)
    try: got = [os.path.basename(kept_[0](n)[0]) for n in ('gimp', './gimp', 'letters')]
    finally: os.chdir(was_[3]); pc.start_apps, pc.SYS = was_[:2]; setattr(H, 'aimed', was_[2]) if was_[2] else delattr(H, 'aimed')
    check('a folder in the way that is called like a program: the program is meant, unless it is written as a path', got, ['gimp.desktop', 'gimp', 'letters'])
    check('which windows show a file of the same name and another kind', [n for n in ('report.docx - Writer', 'report.pdf - Viewer', 'report - Viewer', 'my report. Draft', 'report.docx and report.pdf', 'reports.docx', 'report.d') if pc.namesake(n, pathlib.PurePath('/tmp/Report.pdf'))], ['report.docx - Writer', 'report.d'])
    pdf_ = pathlib.Path(tempfile.mkdtemp()) / 'badge.pdf'; pdf_.write_text('x'); pc.target = lambda n, args=(): (n, lambda w: 'badge' in w['title']); reset(Window('writer', 'badge.odt - Writer')); H.start = staticmethod(lambda *a, **k: 4711); had_ = {n: H.__dict__.get(n) for n in ('aimed', 'held_up')}; H.aimed = staticmethod(lambda i: ('', '')); H.held_up = staticmethod(lambda p, *a: (2, 'no program for it')); t0 = time.time(); r = step('open', str(pdf_)); check('nothing opens a file, and another one of that name is open: it is not taken for this one', (r.startswith('STOP'), r.endswith('Its last words: no program for it'), time.time() - t0 < 3), (True, True, True))
    for n, f_ in had_.items(): setattr(H, n, f_) if f_ else delattr(H, n)
    svg_ = pathlib.Path(tempfile.mkdtemp()) / 'badge.svg'; svg_.write_text('<svg/>'); pc.target = lambda n, args=(): (n, lambda w: 'badge' in w['title'])
    def opens_file(w, later=None): reset(Window('other', 'Other')); H.start = staticmethod(lambda what, args=None, verb=None: PC.windows.append(w) or PC.alive.__setitem__(w.pid, 1)); later and threading.Timer(.6, lambda: setattr(w, 'title', later)).start(); t0 = time.time(); r = step('open', str(svg_)); return r.split('\n')[0], time.time() - t0 < 4
    got = opens_file(Window('gimp', 'Render Scalable Vector Graphics', Control('button', 'OK', 20), cls='#32770')), opens_file(Window('gimp', 'GNU Image Manipulation Program', Control('button', 'Tools', 20)), 'badge.svg - GIMP'); check('a file is opened, and its program has a question first: that window is the answer. Its main window is it only once it shows the file', got, (('open: gimp (Render Scalable Vector Graphics)', True), ('open: gimp (badge.svg - GIMP)', True)))
    pc.target, H.start, H.born, pc.leaving, H.kin, pc.framed = kept_; check('a window without a name is ready as soon as there is something to work with in it, and else it is given a moment', (full_[0], full_[1] < .6, bare_[0], bare_[1] > 1.1), ('op', True, 'op', True)); print(f'     ({full_[1]:.2f} and {bare_[1]:.2f} s)')

import threading; from PIL import Image; look_ = pc.look  # a page was chosen in a window that has been open for long, and the busy program goes back to the one it had before
def pages(back):
    ones = [Control('option', n, 40 + 30 * i) for i, n in enumerate(('Look', 'Desk'))]; hide = Control('checkbox', 'Hide the bar', 200); hide.gone = True; on = ['Look']; w = Window('settings.exe', 'Settings', *ones, hide); reset(w); pc.PICKED.clear(); left = [back]; pc.look = lambda w=None: Image.new('RGB', (300, 200), 'white' if on[0] == 'Look' else 'gray')  # each page looks different: on a slow computer what was read last counts for as long as it looks the same
    def choose(n):
        on[0] = n; hide.gone = n != 'Desk'
        if n == 'Desk' and left[0]: left[0] = 0; threading.Timer(.25, lambda: choose('Look')).start()
    for c in ones: c.on = lambda n=c.name: choose(n); c.node = lambda c=c, n=c.node: {**n(), 'states': ['selected'] if on[0] == c.name else []}
    step('click', 'settings', 'Desk'); end = time.time() + 3
    while on[0] == 'Desk' and time.time() < end: time.sleep(.02)  # on a busy computer it goes back later
    time.sleep(.1); return on
had_ = H.LAST[0]; on = pages(1); r = step('click', 'settings', 'Hide the bar', secs=4); check('a page that the program has left again by itself is chosen once more', (on[0], presses()), ('Desk', ['Desk', 'Desk', 'Hide the bar']))
on = pages(1); H.LAST[0] = time.time(); r = step('click', 'settings', 'Hide the bar', secs=1.5); check('.. but not when something else was done since', (on[0], presses(), r.startswith('STOP')), ('Look', ['Desk'], True)); H.LAST[0] = had_; pc.look = look_

# a folder with more files than its window shows. The view tells only of those it shows just now, or of none at all: nothing was found then, or another file was taken along
class Folder(Window):  # rows of 30 behind a hole of 500
    def __init__(s, names): super().__init__('nautilus', 'crowd'); s.names, s.at, s.moves, s.did, s.most, s.once, s.keeps = names, 0.0, 0, [], 30.0 * len(names) - 500, set(), pc.MAC; s.chosen, s.takes = None, True
    def rows(s): i = int(s.at // 30); return [dict(ref_id=(r := f'c{(i + k) % 20}'), role='cell', name=n, value=None, states=['selected'] if r == s.chosen else [], depth=2, aid=None, available_actions=['Click', 'Select'], bounds=B(0, int(100 + 30 * (i + k) - s.at), 880, 30)) for k, n in enumerate(s.names[i:i + 18]) if 100 + 30 * (i + k) - s.at < 600]  # twenty cells for all files: one that has left the view is taken again for another file, as in GTK 4
    def nodes(s):
        base = dict(value=None, states=[], aid=None, available_actions=[]); bar = {**base, 'ref_id': 'bar', 'role': 'scrollbar', 'name': None, 'value': str(s.at / (s.most if pc.MAC else 1)), 'most': s.most, 'depth': 2, 'bounds': B(880, 100, 16, 500)}
        if pc.MAC: return [{**base, 'ref_id': None, 'role': 'group', 'name': None, 'depth': 1, 'bounds': B(0, 100, 896, 500)}, {**base, 'ref_id': 'view', 'role': 'list', 'name': None, 'depth': 2, 'bounds': B(0, int(100 - s.at), 880, 30 * len(s.names))}, *({**c, 'depth': 3} for c in sorted([*s.rows(), *s.old()], key=lambda c: c['bounds']['y'])), bar]  # there a list is as high as all that is in it, and the pane around it is not. And what has been in sight once is still told, though its reference is dead
        return [{**base, 'ref_id': 'view', 'role': 'table', 'name': None, 'depth': 1, 'bounds': B(0, 100, 880, 500)}, *s.rows(), {**bar, 'depth': 1}]
    def to(s, y): s.once |= {c['name'] for c in s.rows()} if s.keeps else set(); s.at = min(max(0.0, y), s.most); s.moves += 1
    def old(s): own = {c['name'] for c in s.rows()}; return [dict(ref_id=f'dead {n}', role='cell', name=n, value=None, states=['offscreen'], depth=2, aid=None, available_actions=['Click', 'Select'], bounds=B(0, int(100 + 30 * i - s.at), 880, 30)) for i, n in enumerate(s.names) if n in s.once - own]
    def wheel(s, h, x, y, n, *a): s.to(s.at - 30 * n)
    def type_(s, h, t): return False
    def act(s, ref, what, value=None, secs=2.0):
        s.did.append(what); b = next((c['bounds']['y'] for c in s.rows() if c['ref_id'] == ref), None); s.chosen = ref if what == 'select' and s.takes else s.chosen
        if ref == 'bar': s.to(float(value) * (s.most if pc.MAC else 1))  # a Mac counts from 0 to 1
        elif str(ref).startswith('dead'): what == 'show' and s.to(s.at + s.most / 4)  # it goes somewhere, and the file is not there
        elif what == 'show' and pc.MAC and not 100 <= b <= 570: s.to(s.at + b - 300)  # and there this works. GNOME's older Files says yes to it and does not move
class Cells(Folder):  # a table of LibreOffice: every cell says where it lies, and the bar counts rows
    def rows(s): return [dict(ref_id=f'c{i}', role='cell', name=n, value=None, states=[] if 70 < 100 + 30 * i - s.at < 600 else ['offscreen'], depth=2, aid=None, available_actions=['Click', 'Select'], bounds=B(0, int(100 + 30 * i - s.at), 880, 30)) for i, n in enumerate(s.names)]
    def nodes(s): return [{**c, 'value': str(s.at / 30), 'most': s.most / 30} if c['role'] == 'scrollbar' else c for c in super().nodes()]
    def act(s, ref, what, value=None, secs=2.0): s.did.append(what); ref == 'bar' and s.to(30 * float(value))
    def wheel(s, h, x, y, n, *a): s.to(s.at - 90 * n)
class Older(Cells):  # GNOME's older Files with no more than 300 of them: all are told, those out of sight lie nowhere, and none comes into sight on request, though it says yes to that
    def rows(s): return [{**c, 'role': 'option', 'cls': '6', 'bounds': B(-2147483674, -2147483639, 68, 71) if c['states'] else c['bounds']} for c in super().rows()]
    def nodes(s): return [{**c, 'value': str(s.at), 'most': s.most} if c['role'] == 'scrollbar' else c for c in Folder.nodes(s)]
    def act(s, ref, what, value=None, secs=2.0): s.did.append(what); ref == 'bar' and s.to(float(value))
class Many(Older):  # the same with more of them: only those in sight are told, and all of them by name
    def nodes(s): return [c for c in super().nodes() if not c['states']]
    def far(s, h, secs=2.0, want=''): return [{**c, 'role': 'cell', 'cls': '', 'states': ['offscreen'], 'bounds': B(0, 0, 0, 0)} for c in s.rows()]
class Lines(Folder):  # the list view of GNOME's Files: a row for each file, named with its kind, and its cells in it. Over them the titles of the columns, a row of its own
    def rows(s): return [dict(ref_id=None, role='row', name='Name Size Modified', value=None, states=[], depth=2, aid=None, available_actions=[], bounds=B(0, 70, 880, 30)), *(x for c in super().rows() for x in ({**c, 'role': 'row', 'name': c['name'] + '. File', 'ref_id': 'r' + c['ref_id']}, {**c, 'bounds': {**c['bounds'], 'width': 500}}, {**c, 'name': '8 bytes', 'ref_id': 's' + c['ref_id'], 'bounds': {**c['bounds'], 'x': 500, 'width': 90}}))]
class Ends(Folder):  # GTK 4.14: its bar says that it goes further down than it does, and says no to whoever sends it there
    noes = 0
    def nodes(s): return [{**c, 'most': s.most + 500} if c['role'] == 'scrollbar' else c for c in super().nodes()]
    def act(s, ref, what, value=None, secs=2.0):
        super().act(ref, what, value)
        if ref == 'bar' and float(value) > s.most: s.noes += 1; raise Fail('that control cannot do this', 'ACTION_NOT_SUPPORTED')
class Low(Folder):  # the list view of macOS 26: it goes on for nearly a row below the end of its bar
    def nodes(s): return [{**c, 'bounds': {**c['bounds'], 'height': 475}} if c['role'] == 'scrollbar' else c for c in super().nodes()]
class Noted(Folder):  # GNOME's Files: a note about the last move lies over the lowest entries, with a button on it that is called after the folder. A file that is moved leaves the list, and its cell is taken again for the next one. LATE: the note comes up only while something is held
    note = late = cell = x = disk = till = None; springs = leads = stale = False; deaf = off = 0  # DISK: where these files lie, as the Finder tells it. STALE: the list misses that one has left, or it was only copied. OFF: so many times the folder opens just after the file was let go, and then nothing is moved and the window goes back by itself. CELL: the name is a cell of this width, and the rest of the row belongs to others. LEADS: a key leads back to the folder before, and once more to the one before that. DEAF: so many keys are lost first
    def rows(s): return [{**c, 'bounds': {**c['bounds'], 'width': s.cell or 880}} for c in super().rows()]
    def lies(s, x, y): return bool(s.note) and s.note[0] <= x < s.note[0] + s.note[2] and s.note[1] <= y < s.note[1] + s.note[3]
    def nodes(s): return [*super().nodes(), *([dict(ref_id='open', role='button', name='Open box', value=None, states=[], depth=1, aid=None, available_actions=['Click'], bounds=B(*s.note))] if s.note else [])]
    def hits(s, ref, x, y, wait=0): return False if s.lies(x, y) or s.cell and x >= s.cell and ref[:3] != 'row' else True if 0 <= x < 40 else None  # nobody can tell what lies in the empty part of a row
    def carry(s, h, a, g, b, *o, along=None, sure=None):
        s.note = s.late or s.note; at = lambda y: next((c['name'] for c in s.rows() if c['bounds']['y'] <= y < c['bounds']['y'] + 30), None); one, (x, y) = at(a[1]), along and along() or b; to = 'the note' if s.lies(x, y) else at(y); s.did.append((one, to)); s.to(s.at + s.slides); s.x = x
        if to == 'box' and s.off: s.off -= 1; s.was, s.names, s.title, s.till = (s.names, s.title), ['x.txt'], 'box', time.time() + .3; return
        if to == 'box': s.stale or s.names.remove(one); s.disk and (shutil.copy if s.stale == 'copy' else os.rename)(s.disk / one, s.disk / 'box' / one)
        if s.springs: s.was, s.names, s.title = (s.names, s.title), ['x.txt', *[one] * (s.springs != 'lost')], 'box'
    title = property(lambda s: s.own_way() or s.called, lambda s, v: setattr(s, 'called', v))
    def own_way(s):
        if s.till and time.time() > s.till: s.till = None; s.names, s.title = s.was
    def back(s, h, c, mine=False):
        PC.did.append(f'key {c}')
        if s.leads and c == 'alt+left':
            if s.deaf: s.deaf -= 1
            else: (s.names, s.title), s.was = s.was, (['old.txt'], 'an older one')
class Redrawn(Folder):  # a list that is just being drawn anew after a move: for a moment it tells a file twice, first where it was
    till = 0
    def nodes(s): r = super().nodes(); s.till = s.till or time.time() + .2; return r if time.time() > s.till else [*({**c, 'ref_id': 'gone', 'bounds': {**c['bounds'], 'y': c['bounds']['y'] + 60}} for c in s.rows() if c['name'] == 'f005.txt'), *r]
class Shifts(Folder):  # the Finder: after every move each of its elements stands for another file
    def rows(s): return [{**c, 'ref_id': f"c{(int(c['ref_id'][1:]) + s.moves) % 20}"} for c in super().rows()]
class Goes(Cells):  # the same, but all are told, and one out of sight comes into sight on request
    def rows(s): return [{**c, 'ref_id': f"c{(int(c['ref_id'][1:]) + s.moves) % len(s.names)}"} for c in super().rows()]
    def act(s, ref, what, value=None, secs=2.0): y = next((c['bounds']['y'] for c in s.rows() if c['ref_id'] == ref), 0); super().act(ref, what, value); what == 'show' and s.to(s.at + y - 300)
class Reads(Goes):  # one that is still being read when it is looked at first, as after a change of the view
    def nodes(s): base = dict(value=None, states=[], aid=None, available_actions=[], depth=1); return [c for c in super().nodes() if not c['states']] if s.there() else [{**base, 'ref_id': 'view', 'role': 'table', 'name': None, 'bounds': B(0, 100, 880, 500)}, {**base, 'ref_id': None, 'role': 'image', 'cls': '3', 'name': 'Spinner', 'bounds': B(800, 560, 16, 16)}]  # a wheel that turns, and nothing else changes
    def there(s): s.t0 = getattr(s, 't0', None) or time.time(); return time.time() - s.t0 > 1.6
    def far(s, h, secs=2.0, want=''): return [{**c, 'role': 'cell', 'cls': '', 'states': ['offscreen'], 'bounds': B(0, 0, 0, 0)} for c in s.rows()] if s.there() else []
class Late(Reads):  # the same without a wheel, as in GNOME's older Files the first time it shows a list
    after = .6
    def nodes(s): return [c for c in super().nodes() if c['role'] != 'image']
    def there(s): s.t0 = getattr(s, 't0', None) or time.time(); return time.time() - s.t0 > s.after
class Sheet(Cells):  # Calc: only the cells in sight are told. Whichever is asked for by name is there and lies nowhere, and to show it only moves the cursor there. A key makes the sheet follow
    def __init__(s): super().__init__([f'A{i + 1}' for i in range(300)]); s.app, s.cursor = 'libreoffice-calc', 0
    def rows(s): return [{**c, 'bounds': B(0, 0, 0, 0)} if c['states'] else c for c in super().rows()]
    def nodes(s): return [c for c in super().nodes() if not c['states']]
    def far(s, h, secs=2.0, want=''): return [{**c, 'cls': '', 'states': ['offscreen']} for c in s.rows() if c['name'] == want]
    def act(s, ref, what, value=None, secs=2.0): super().act(ref, what, value); s.cursor = int(ref[1:]) if what == 'show' else s.cursor
    def key(s, h, c, mine=False): s.did.append(c); c == 'ctrl+backspace' and s.to(30 * s.cursor - 240)
class Side(Window):  # KDE's Dolphin: columns of twelve that go on to the side. Every file says where it lies, in sight or not, but only those in sight are told, and none comes into sight on request. SIDE: only the wheel to the side moves it. None: nothing does. TALL: so many in a column that the plain wheel goes down in it. BUSY: a question that follows the wheel is answered late, and from before
    def __init__(s, names, side=False, tall=12, busy=False): super().__init__('dolphin', 'crowd'); s.names, s.at, s.down, s.side, s.tall, s.busy, s.due, s.moves, s.did = names, 0, 0, side, tall, busy, (0, 0), 0, []
    def rows(s): return [dict(ref_id=f'k{i}', role='listitem', name=n, value=None, states=[], depth=2, aid=None, available_actions=['Select', 'ScrollTo'], bounds=B(10 + 154 * (i // s.tall) - s.at, 110 + 40 * (i % s.tall) - s.down, 140, 38)) for i, n in enumerate(s.names)]
    def nodes(s): return [dict(ref_id='view', role='list', name='crowd', value=None, states=[], depth=1, aid=None, available_actions=[], bounds=B(0, 100, 880, 500)), *(c for c in s.rows() if -140 < c['bounds']['x'] < 880 and 62 < c['bounds']['y'] < 600)]
    def far(s, h, secs=2.0, want=''): seen = {c['ref_id'] for c in s.nodes()}; return [{**c, 'role': 'cell', 'states': ['offscreen'], 'bounds': B(0, 0, 0, 0)} for c in s.rows() if c['ref_id'] not in seen]
    def wheel(s, h, x, y, n, side=False, *a): s.moves += 1; v = 122 * (n if side else -n); s.due = (0, v) if s.tall > 12 and not side else (v, 0) if side == s.side else (0, 0); s.busy or s.go()
    def go(s): (x, y), s.due = s.due, (0, 0); s.at = min(max(0, s.at + x), max(0, 154 * (len(s.names) // s.tall + 1) - 880)); s.down = min(max(0, s.down + y), 40 * s.tall - 480)
    def where(s, ref, secs=1.0):
        b = next(c['bounds'] for c in [*s.rows(), *s.nodes()] if c['ref_id'] == ref)
        if any(s.due): time.sleep(.4); s.go()
        return b
    def act(s, ref, what, value=None, secs=2.0):
        s.did.append(what)
        if what in ('show', 'focus'): raise Fail('that control cannot do this', 'ACTION_NOT_SUPPORTED')
    def type_(s, h, t): return False
class Icons(Window):  # Xfce's Thunar: it tells nothing of its files, goes where a name is typed, and only the bar at the bottom says which one is chosen then. A long name stands in several lines under its picture, and there is only something to scroll with when not all of them fit
    def __init__(s, *names): super().__init__('nautilus', 'crowd'); s.names, s.at, s.chosen, s.did, s.typed, s.slips = names, 0, '', [], [], {}
    def rows(s): return [dict(ref_id=None, name=n, role='icon', bounds=B(10 + 110 * (i % 8), 100 + 100 * (i // 8) - s.at, 100, 95)) for i, n in enumerate(s.names)]
    def says(s): return f'"{s.chosen}": 4 bytes' if s.chosen else f'{len(s.names)} files'
    def nodes(s): base = dict(ref_id=None, name=None, value=None, states=[], aid=None, available_actions=[]); return [{**base, 'role': 'group', 'name': 'Icon view', 'depth': 1, 'bounds': B(0, 100, 896, 500)}, *([{**base, 'ref_id': 'bar', 'role': 'scrollbar', 'depth': 2, 'bounds': B(0, 590, 880, 10)}] if len(s.names) > 40 else []), {**base, 'role': 'status', 'name': s.says(), 'depth': 1, 'bounds': B(0, 610, 900, 20)}]
    def words(s, w=None, want=None, im=None, slips=None):  # SLIPS: what the reader takes a word for
        def lines(n): i = max(n.rfind(c, 0, 15) for c in '- _') + 1 if len(n) > 15 else 0; return [n[:i].strip(), *lines(n[i:])] if i else [n]
        line = lambda t, x, y: dict(name=(s.slips if slips is None else slips).get(t, t), role='word', at=(x, y), box=(x - 3 * len(t), y - 10, x + 3 * len(t), y + 10)); return [*(line(t, c['bounds']['x'] + 50, c['bounds']['y'] + 45 + 17 * k) for c in s.rows() if 100 <= c['bounds']['y'] < 560 for k, t in enumerate(lines(c['name']))), line(s.says(), 150, 620)]
    def wheel(s, h, x, y, n, *a): s.at = max(0, s.at - 30 * n)
    def type_(s, h, t):
        s.typed.append(t); i = next((i for i, n in enumerate(s.names) if n.lower().startswith(t.lower())), None); s.chosen = '' if i is None else s.names[i]
        if i is not None and len(s.names) > 40: s.at = max(0, 100 * (i // 8) - 200)
        return True
    def act(s, *a): raise Fail('it cannot', 'ACTION_NOT_SUPPORTED')
if not pc.WIN:
    kept_ = {k: E.__dict__.get(k) for k in ('tree', 'act', 'where', 'now', 'inside', 'shelf', 'focused', 'far')}, {k: H.__dict__.get(k) for k in ('wheel', 'struck', 'carry', 'click', 'FILES')}, pc.reads, pc.again_read
    def folder(names=(), f=None):
        def carry(h, a, g, b, *o, along=None, sure=None):
            if f.first: go_, f.first = f.first, None; go_()  # what happens while the hand is on its way
            if sure and not sure(): raise Fail('something else lies there now', 'MOVED')
            one_ = taken(*a); f.slides and f.to(f.at + f.slides); f.did.append((one_, taken(*(along and along() or b)))); f.gone = one_ if f.lets else None
        f = f or Folder(names); reset(f); f.gone, f.slides, f.lets, f.first = None, 0, True, None; one = lambda ref: next((c for c in [*f.rows(), *f.nodes()] if c['ref_id'] == ref), None); taken = lambda x, y: next((c['name'] for c in f.rows() if c['bounds']['x'] <= x < c['bounds']['x'] + c['bounds']['width'] and c['bounds']['y'] <= y < c['bounds']['y'] + c['bounds']['height']), None); pc.SLID[:] = None, 0
        for k, v in dict(tree=lambda h, *a, **o: Nodes(f.nodes()), act=f.act, where=getattr(f, 'where', lambda ref, secs=1.0: one(ref)['bounds']), now=lambda ref, secs=1.0: None if (c := one(ref)) and c['name'] and c['name'] == f.gone else c, inside=lambda ref, secs=1.0, most=80: f.rows() if ref == 'view' else [], shelf=lambda ref, other=None: 'view' if not pc.MAC or isinstance(f, (Side, Cells)) or other else f'group of {ref}', focused=lambda secs=1.0: {'role': 'group'}, far=getattr(f, 'far', lambda h, secs=2.0, want='': [])).items(): setattr(E, k, staticmethod(v))
        for k, v in dict(wheel=f.wheel, struck=f.type_, carry=carry, click=lambda h, x, y, which='left', count=1, hold=(), calm=False: f.did.append(' '.join(('click', str(taken(x, y)), *hold))), FILES={'nautilus', 'dolphin'}).items(): setattr(H, k, staticmethod(v) if callable(v) else v)
        pc.reads = pc.again_read = getattr(f, 'words', lambda w, want=None, im=None: []); pc.store(pc.MAPS / 'nautilus.json', {'lang': pc.tongue_(), 'items': {'rename': ['Rename...', 'menuitem', [['File', 'menuitem']], '', '']}}); return f
    files_ = [f'f{i:03}.txt' for i in range(300)]; import random; mixed_ = files_[:]; random.Random(7).shuffle(mixed_); pc.MAPS.mkdir(exist_ok=True)
    def finds(f, name): t0 = time.time(); w, n = pc.locate('crowd', name, 1); b = (n or {}).get('bounds') or {}; return n and n['name'], bool(b) and 100 <= b['y'] <= 570
    f = folder(['box', *files_]); r = finds(f, 'f250.txt'); check('a file far down in a view that tells only what it shows is found by halves, and lies in sight as a whole', (r, f.moves < 14), (('f250.txt', True), True))
    w = pc.window('crowd'); check('what is no command of a file manager is a file or a folder', [bool(pc.a_file(w, x)) for x in ('f250.txt', 'box', 'Rename...', 'File > Rename...', 'OK')], [True, True, False, False, False])
    r = finds(f, 'box'); check('and so is a folder, whose name has no ending', r, ('box', True)); r = finds(f, 'f250.txt'), finds(f, 'f007.txt'), finds(f, 'f249.txt'); check('there and back again: the Finder still tells what has been in sight once, and that is not where it says', r, (('f250.txt', True), ('f007.txt', True), ('f249.txt', True))); f = folder(['box', *files_[::-1]]); check('also when the last one stands first', finds(f, 'f020.txt'), ('f020.txt', True))
    f = folder(mixed_[:120]); check('where the names are in no order it goes on page by page', finds(f, mixed_[100]), (mixed_[100], True)); f = folder(files_); f.to(900); r = finds(f, 'g777.txt'); check('what is not there is not found, and the view stands where it stood', (r[0], f.at), (None, 900.0)); check('.. and that is seen soon', f.moves < 17, True)
    f = folder(files_); f.to(f.most / 2); r = finds(f, 'f299.txt'), finds(f, 'f000.txt'); f.to(f.most / 2); r += finds(f, 'f290.txt'), finds(f, 'f298.txt'); check('the last file and the first, also when the bar stands in the middle already', r, (('f299.txt', True), ('f000.txt', True), ('f290.txt', True), ('f298.txt', True)))
    f = folder([*(f'z{i:02}' for i in range(40)), *files_]); r = finds(f, 'z31'), finds(f, 'f222.txt'); check('folders stand before the files, in an order of their own, and may go on beyond the first page', r, (('z31', True), ('f222.txt', True)))
    f = folder(files_, Lines(files_)); r = finds(f, 'f199.txt'), finds(f, 'f011.txt'); check('the list view of the same, where a row is called "f199.txt. File" and has cells of its own: by halves too', (r, f.moves < 13), ((("f199.txt", True), ("f011.txt", True)), True))
    f = folder(files_, Low(files_)); r = finds(f, 'f299.txt'), finds(f, 'f000.txt'), finds(f, 'f298.txt'); check('the last file where the bar ends above it, and only the very end of the way shows it', r, (('f299.txt', True), ('f000.txt', True), ('f298.txt', True)))
    if pc.MAC:
        check('cmd+delete is the key that Apple calls Delete, delete alone is the other one', ([H.real_.combo(q) for q in ('cmd+delete', 'command+delete', 'shift+cmd+delete')] == [H.real_.combo(q) for q in ('cmd+backspace', 'cmd+backspace', 'cmd+shift+backspace')], H.real_.among('cmd+delete', ['cmd+backspace']), H.real_.combo('delete') == H.real_.combo('backspace')), (True, True, False))
        import pc_mac as M_; had, rows_, read_ = (M_.get, M_.first_words), ['Name', 'box', *files_, 'f777.txt.bak', 'Minutes of the meeting.txt'], []; M_.get = lambda e, what: rows_; M_.first_words = lambda k: read_.append(k) or k
        its_ = lambda name: ([n for _, n in M_.named_in('list', want=name)], len(read_), read_.clear())[:2]; r = [its_(x) for x in ('Minutes of the meeting.txt', 'f120', 'box')], len(its_('f120.txt.old')[0]); rows_[:] = mixed_; r += its_(mixed_[250])[0].count(mixed_[250]),; M_.get, M_.first_words = had
        check('a list of 304 names on a Mac: the way to one is halved, and only when it does not stand there all of them are read', ([x[0] for x in r[0]], max(x[1] for x in r[0]) < 20, r[1:]), ([['Minutes of the meeting.txt'], ['f120.txt'], ['box']], True, (304, 1)))
        row_, cell_, words_ = (M_.El(M_.cs(x)) for x in ('row', 'cell', 'words')); y_, had = [0], M_.several; fact_ = {row_: ('AXRow', 'AXOutlineRow', (263, 0), (693, 20), [cell_]), cell_: ('AXCell', None, (263, 0), (283, 20), [words_]), words_: ('AXTextField', None, (283, 1), (52, 18), None)}; M_.CAME[row_] = M_.From('outline', (0, 0, 2000, 2000), False, ''); r = []
        M_.several = lambda e, names: [{'AXRole': fact_[e][0], 'AXSubrole': fact_[e][1], 'AXPosition': (fact_[e][2][0], fact_[e][2][1] + y_[0]), 'AXSize': fact_[e][3], 'AXChildren': fact_[e][4], 'AXValue': 'f010.txt' if e == words_ else None}.get(n) for n in names]
        for y_[0] in (324, 397): n = M_.look([row_])[0][0]; r.append((n['name'], n['bounds']['y']))
        M_.several = had; check('a file in a list that has moved lies where it lies now, not where it lay a second ago', r, [('f010.txt', 325), ('f010.txt', 398)])
        list_, row_, icon_, words_ = (M_.El(M_.cs(x)) for x in ('files', 'file', 'icon', 'called')); had = M_.several; fact_ = {list_: ('AXList', (0, 0), (232, 371), [row_]), row_: ('AXGroup', (16, 6), (192, 23), [icon_, words_]), icon_: ('AXImage', (16, 9), (16, 16), None), words_: ('AXTextField', (36, 8), (59, 18), None)}; M_.CAME[list_] = M_.From('scrollbar', (0, 0, 2000, 2000), False, '')
        M_.several = lambda e, names: [{**dict(zip(('AXRole', 'AXPosition', 'AXSize', 'AXChildren'), fact_[e])), 'AXValue': 'alpha.txt' if e == words_ else None, 'AXSelected': e == words_ or None}.get(n) for n in names]
        r = [(n['role'], n['name'], 'selected' in n['states'], len(k)) for e in (list_, row_) for n, k in M_.look([e])]; M_.several = had; check('a file in a column of the Finder is one entry with its name, and whether it is chosen', r[1:], [('option', 'alpha.txt', True, 0)])
        pane_, list_, head_, name_, bar_ = (M_.El(M_.cs(x)) for x in ('pane', 'list', 'head', 'name', 'bar')); had = M_.several, M_.get, M_.put; at_ = [23]; up_ = {row_: list_, cell_: row_, words_: cell_, list_: pane_, head_: list_, name_: head_}  # the list view of the Finder as macOS 15 tells it, scrolled down by 23 points
        def fact(e, n):
            y = -at_[0]; role, spot, size, kids = {pane_: ('AXScrollArea', (208, 139), (764, 384), [list_]), list_: ('AXOutline', (207, 138 + y), (751, 6065), [row_, head_]), head_: ('AXGroup', (208, 139), (749, 0), [name_]), name_: ('AXButton', (218, 139), (330, 28), None), row_: ('AXRow', (208, 172 + y), (749, 20), [cell_]), cell_: ('AXCell', (234, 172 + y), (314, 20), [words_]), words_: ('AXTextField', (254, 173 + y), (28, 18), None), bar_: ('AXScrollBar', (956, 166), (17, 358), None)}[e]
            return {'AXRole': role, 'AXSubrole': 'AXOutlineRow' if e == row_ else None, 'AXPosition': spot, 'AXSize': size, 'AXChildren': kids, 'AXParent': up_.get(e), 'AXHeader': head_ if e == list_ else None, 'AXVerticalScrollBar': bar_ if e == pane_ else None, 'AXTitle': 'Name' if e == name_ else None, 'AXValue': 'box' if e == words_ else at_[0] / 5681 if e == bar_ else None}.get(n)
        def moves_(e, n, v): at_[0] = round(v * 5681); return True
        M_.several, M_.get, M_.put = lambda e, names: [fact(e, n) for n in names], fact, moves_; hid_ = lambda *es: ['offscreen' in M_.look([e])[0][0]['states'] for e in es]; M_.CAME.clear(); alone = hid_(row_, name_); M_.CAME.clear(); M_.look([list_]); r = alone, hid_(row_, name_), M_.act(row_, 'show'), at_[0], hid_(row_, name_)
        M_.several, M_.get, M_.put = had; M_.CAME.clear(); check('what has moved under the titles of the columns cannot be seen, though the list tells its place, and is brought out from under them; the titles themselves can', r, ([True, False], [True, False], True, 0, [False, False]))
        had = M_.several, M_.get; rows_ = [M_.El(M_.cs(f'row {i}')) for i in range(200)]
        def is_long(n, columns):
            M_.several, M_.get = lambda e, names: [{'AXRole': 'AXOutline', 'AXPosition': (0, 0), 'AXSize': (900, 500), 'AXChildren': rows_[:n]}.get(x) for x in names], lambda e, x: rows_[:columns] if x == 'AXColumns' else None
            M_.CAME.clear(); return M_.look([list_])[0][0].get('long', False)
        r = is_long(200, 9), is_long(200, 1), is_long(30, 4); M_.several, M_.get = had; M_.CAME.clear(); check('a list on a Mac counts by its cells: of 200 rows with nine columns only those in sight are told, of 200 with one and of 30 with four all', r, (True, False, False))
        def is_long(n, kind):
            M_.several = lambda e, names: [{'AXRole': kind if e in rows_ else 'AXList', 'AXPosition': (0, 0), 'AXSize': (900, 500), 'AXChildren': None if e in rows_ else rows_[:n]}.get(x) for x in names]; M_.CAME.clear(); return M_.look([list_])[0][0].get('long', False)
        r = is_long(140, 'AXGroup'), is_long(90, 'AXGroup'), is_long(140, 'AXImage'); M_.several = had[0]; M_.CAME.clear(); check('and so does a column of the Finder, where each file is asked for three times: 140 are too many, 90 are not, nor are 140 pictures', r, (True, False, False))
        had = {k: getattr(M_, k) for k in ('win', 'same_window', 'hit', 'app', 'pointer', 'grab', 'read')}; drawn_ = ['Show sidebar']; reads_ = []; M_.win = lambda h: types.SimpleNamespace(h=h, kind='hint', pid=7, x=0, y=0, w=40, t=10, box=(0, 0, 40, 10)); M_.same_window = lambda *a: None; M_.hit = lambda *a: None; M_.app = lambda p: None; M_.pointer = lambda: (0, 0)
        M_.grab = lambda *b: drawn_[0].encode().ljust(1600, b' '); M_.read = lambda im, lang='all': reads_.append(1) or [[(drawn_[0], 0, 0, 9, 9)]]; r = []
        for drawn_[0] in ('Show sidebar', 'Show sidebar', 'New tab'): r += [x.text for x in M_.tops(987654)]
        [setattr(M_, k, v) for k, v in had.items()]; M_.HINTS.pop(987654, None); check('one window shows one explanation after the other: each is read, and the same one only once', (r, len(reads_)), (['Show sidebar', 'Show sidebar', 'New tab'], 2))
    if not pc.MAC: f = folder(files_, Ends(files_)); r = finds(f, 'f299.txt'), f.noes, finds(f, 'g777.txt')[0], f.noes; check('a bar that ends before what it says is sent beyond its end once in a search, no more', (r[0], r[1] < 2, r[2], r[3] - r[1] < 2), (('f299.txt', True), True, None, True))
    if not pc.MAC: f = folder(files_, Reads(files_)); check('a folder that is still being read at the first look, with a wheel that turns, is waited for and asked once more', finds(f, 'f199.txt'), ('f199.txt', True))
    if not pc.MAC:
        def no_picture(w): seen_.append(f.there()); raise Fail('nothing is drawn here')
        as_, seen_, r = pc.seen_as, [], []; pc.seen_as = no_picture
        for Late.after in (.6, .97): f = folder(files_, Late(files_)); r.append(finds(f, 'f199.txt'))
        pc.seen_as = as_; check('without such a wheel too: once its files have come the list is asked, before any picture is read, also at the very end', (r, set(seen_)), ([('f199.txt', True)] * 2, {False}))
    for kind_ in (Shifts, Goes): f = folder(files_, kind_(files_)); r = [step(*x)[:2] for x in (('click', 'crowd', 'f299.txt'), ('click', 'crowd', 'f003.txt'), ('click', 'crowd', 'f150.txt'), ('drag', 'crowd', 'f299.txt', 'f290.txt'))]; check('a list that uses its elements again for other files whenever it moves: the name counts, not the reference', (r, [x for x in f.did if isinstance(x, tuple) or 'click' in x]), (['ok'] * 4, ['click f299.txt', 'click f003.txt', 'click f150.txt', ('f299.txt', 'f290.txt')]))
    f = folder(['box', *files_]); r = step('drag', 'crowd', 'f250.txt', 'box'); check('two that are never in sight together: nothing is carried, and that is said', (r[:4], 'never in sight together' in r, [x for x in f.did if isinstance(x, tuple)]), ('STOP', True, []))
    r = step('drag', 'crowd', 'f003.txt', 'box'); check('two that are: the right one goes to the right place', (r[:2], [x for x in f.did if isinstance(x, tuple)]), ('ok', [('f003.txt', 'box')]))
    r = [(f := folder(['box', *files_[:12]], Redrawn(['box', *files_[:12]]))) and (step(*x)[:2], [x for x in f.did if isinstance(x, tuple) or 'click' in x]) for x in (('drag', 'crowd', 'f005.txt', 'box'), ('click', 'crowd', 'f005.txt'))]; check('a list that is just being drawn anew tells a file twice, where it was and where it is: nobody is asked which one is meant, a moment later there is only one', r, [('ok', [('f005.txt', 'box')]), ('ok', ['click f005.txt'])])
    f = folder(['box', *files_[:12]]); f.first = lambda: f.names.remove('f001.txt'); r = step('drag', 'crowd', 'f003.txt', 'box'); check('the list moves up while the hand is on its way to a file: the next one lies there now, and it is not taken', (r[:2], [x for x in f.did if isinstance(x, tuple)]), ('ok', [('f003.txt', 'box')]))
    f = folder(['box', *files_]); step('drag', 'crowd', 'f003.txt', 'box'); hits_ = E.hits; E.hits = staticmethod(lambda *a: False); f.did.clear(); f.gone = None; r = step('click', 'crowd', 'f003.txt'); check('a click chooses a file, and never opens it', (r[:2], 'press' in f.did, 'select' in f.did), ('ok', False, True)); f.takes, f.chosen = False, None; r = step('click', 'crowd', 'f004.txt'); check('.. and when neither the mouse nor anything else has chosen it, that is said', (r[:4], 'is not chosen' in r, 'press' in f.did), ('STOP', True, False)); f.takes = True; f.did.clear(); r = [step('click', 'crowd', 'f004.txt', x)[:4] for x in ('ctrl', 'alt', 'middle')], [x for x in f.did if x in ('press', 'select')]; check('.. and with ctrl or alt held, or the middle button, it is not tried without the mouse', r, (['STOP'] * 3, [])); E.hits = staticmethod(hits_)
    f = folder([*files_[:10], 'box', *files_[10:]]); f.slides = 60; r = step('drag', 'crowd', 'f003.txt', 'box'); check('a list slides on by itself while something is held near its edge: it is let go on the folder, where that is by then', (r[:2], [x for x in f.did if isinstance(x, tuple)]), ('ok', [('f003.txt', 'box')]))
    f.slides, f.lets = 0, False; f.did.clear(); r = step('drag', 'crowd', 'f005.txt', 'box'); check('.. and when the file still stands where it was afterwards, that is said', (r[:2], '"f005.txt" still stands where it was' in r, [x for x in f.did if isinstance(x, tuple)]), ('ok', True, [('f005.txt', 'box')]))
    if not pc.MAC:
        def noted(names, at=0, known=True, slides=0, **k):  # what was dragged where, and what is said of it
            f = folder(names, Noted(names)); f.slides = slides; [setattr(f, a, b) for a, b in k.items()]; f.disk = f.disk and pathlib.Path(tempfile.mkdtemp()); f.disk and [(f.disk / 'box').mkdir(), (f.disk / 'f005.txt').touch()]; E.file_at = staticmethod(lambda ref: f.disk and str(f.disk / next(c['name'] for c in f.rows() if c['ref_id'] == ref))); f.to(at); H.carry, E.hits, press_ = staticmethod(f.carry), staticmethod(f.hits), H.press; H.press = staticmethod(f.back); had = getattr(H.S, 'kit', None), E.shelf, E.now; H.S.kit = lambda h: 'GTK'; E.shelf = lambda ref, *a: f'row {ref}' if f.cell and not a else had[1](ref, *a); E.now = lambda ref, *a: (c := had[2](ref[4:], *a)) and {**c, 'role': 'row', 'bounds': {**c['bounds'], 'width': 880}} if ref[:3] == 'row' else had[2](ref, *a)
            known or pc.store(pc.MAPS / 'nautilus.json', {}); r = step('drag', 'crowd', 'f005.txt', 'box'); E.hits, H.S.kit, E.shelf, E.now = staticmethod(hits_), had[0], *map(staticmethod, had[1:]); H.press = staticmethod(press_); E.file_at = staticmethod(lambda ref: None); noted.x, noted.shows, noted.lies = f.x, (f.title, len(f.names)), f.disk and (f.disk / 'box/f005.txt').exists(); f.disk and shutil.rmtree(f.disk); return [x for x in f.did if isinstance(x, tuple)], r.split(' / ')[0].partition(', but ')[::2]
        low_ = lambda: [*files_[:12], 'box', *files_[12:80]]; good = [('f005.txt', 'box')], ('ok (with the real mouse)', '')
        check('a note lies over the folder and leaves only a strip of it free: it is let go there', noted(low_(), note=(8, 455, 700, 40)), good); check('.. well inside it, for GTK 4 tells it too far to the left', (noted(low_(), note=(40, 455, 840, 40)), 24 <= noted.x < 40), (good, True)); check('.. and when all of its name is covered, beside it in the same row', (noted(low_(), note=(0, 455, 300, 40), cell=240), noted.x > 300), (good, True)); check('.. also when the note comes up only while the file is held', noted(low_(), late=(8, 455, 872, 40)), good)
        check('the folder is out of sight, and on that note is a button "Open box": that is not the folder', noted(['box', *files_[:60]], at=120, known=False, note=(300, 560, 200, 30)), good)
        check('.. and when nothing of it is free, it is said that the file still stands where it was', noted(low_(), note=(0, 455, 880, 40)), ([('f005.txt', 'the note')], ('ok (with the real mouse)', '"f005.txt" still stands where it was: look whether it has arrived')))
        was_ = noted(low_()), noted.shows; check('the folder has opened under what was held over it, for the computer was busy: the window goes back to the folder it showed', (noted(low_(), springs=True, leads=True), noted.shows), ((good[0], ('ok (with the real mouse). "box" opened under it, and the window has gone back', '')), was_[1]))
        check('.. also when the first key for that is lost, because the file was still being put down', (noted(low_(), springs=True, leads=True, deaf=1), noted.shows), ((good[0], ('ok (with the real mouse). "box" opened under it, and the window has gone back', '')), was_[1]))
        check('.. where that cannot be done, it is said', noted(low_(), springs=True), (good[0], ('ok (with the real mouse)', '"box" opened under it, and that window shows it now')))
        check('.. and when the file is not in it, that too', (noted(low_(), springs='lost', leads=True), noted.shows), ((good[0], ('ok (with the real mouse)', '"box" opened under it, and "f005.txt" was not seen in it: look whether it has arrived')), was_[1]))
        check('the disk says that it has arrived, the list missed it: that is believed, and said', noted(low_(), disk=True, stale=True), (good[0], ('ok (with the real mouse). It has arrived, though the list still shows it where it was', '')))
        check('.. and a copy stays here as well', noted(low_(), disk=True, stale='copy'), (good[0], ('ok (with the real mouse). It was copied: it lies there now, and here as well', '')))
        check('the folder opens just after the file was let go, nothing is moved and the window goes back by itself: it is carried once more, and no key is pressed', (noted(low_(), disk=True, off=1), noted.lies, noted.shows, [x for x in PC.did if x.startswith('key')]), ((good[0] * 2, ('ok (with the real mouse, two tries)', '')), True, ('crowd', 80), []))
        check('.. and no third time', (noted(low_(), disk=True, off=2), noted.lies), ((good[0] * 2, ('ok (with the real mouse, two tries)', '"f005.txt" still stands where it was')), False))
        check('.. and where nobody tells where a file lies, that is not called done', noted(low_(), off=1), (good[0], ('ok (with the real mouse)', '"box" opened under it, and "f005.txt" was not seen in it: look whether it has arrived')))
        check('the list has slid on, and the cell of the file is taken for another one: nobody can tell whether it has left, and that is said', noted(low_(), slides=600, note=(0, 455, 880, 40)), ([('f005.txt', 'the note')], ('ok (with the real mouse)', 'its list has moved on, and the place of "f005.txt" is out of sight: look whether it has arrived')))
    check('whether a file has left a list is told by its neighbours', [pc.has_left('c', list(was), list(now)) for was, now in (('abcde', 'abde'), ('abcde', 'abcde'), ('abcde', 'de'), ('abcde', 'ab'), ('abcde', 'abdce'), ('a8b8c8d8', 'a8b8d8'), ('abcde', 'ae'), ('abcde', 'xabxdex'))], [True, False, None, None, True, True, True, True])
    def slips(times):  # its list moves just as it is clicked, so many times
        f = folder(files_); left = [times]
        def click(h, x, y, *a): left[0] -= 1; left[0] >= 0 and f.to(f.at + 90); f.chosen = next(c['ref_id'] for c in f.rows() if c['bounds']['y'] <= y < c['bounds']['y'] + 30)
        H.click = staticmethod(click); r = step('click', 'crowd', 'f007.txt'); return r[:4], next((c['name'] for c in f.rows() if c['ref_id'] == f.chosen), None), 'is what is chosen now' in r
    if not pc.MAC: r = slips(0), slips(1), slips(9); check('another file was hit, for the list moved under the click: that is seen, it is clicked once more, and then it is said', r, (('ok', 'f007.txt', False), ('ok', 'f007.txt', False), ('STOP', 'f010.txt', True)))
    f = folder(['report.txt.bak', 'old report.txt', 'Invoice 2024.pdf', 'a.txt']); r = [step(*x) for x in (('click', 'crowd', 'report.txt'), ('drag', 'crowd', 'report.txt', 'a.txt'), ('click', 'crowd', 'Invoice 2024'))]; check('a file of another name is not taken for the one that is not there', ([x[:22] for x in r[:2]], r[2][:2], [x for x in f.did if isinstance(x, tuple) or 'click' in x]), (['STOP there is no "repo'] * 2, 'ok', ['click Invoice 2024.pdf']))
    f = folder(['photos 2023', 'report final.pdf', 'report.txt~', 'C++.txt', 'a.txt']); r = [step('click', 'crowd', x)[:4] for x in ('photos', 'report', 'report.txt', 'C.txt')], [x for x in f.did if 'click' in x], step('click', 'crowd', 'report final'), step('click', 'crowd', 'A.txt'); check('.. nor one that only begins like it or has another sign in it. An ending may be left away, and other capitals are told', r, (['STOP'] * 4, [], 'ok (it says "report final.pdf")', 'ok (it says "a.txt")'))
    f = folder(['README.txt', 'readme.txt', 'a.txt']); r = [step(*x)[:2] for x in (('drag', 'crowd', 'readme.txt', 'a.txt'), ('drag', 'crowd', 'README.txt', 'a.txt'), ('click', 'crowd', 'readme.txt'))], [step(*x)[:15] for x in (('drag', 'crowd', 'Readme.txt', 'a.txt'), ('click', 'crowd', 'Readme.txt'))], [x for x in f.did if isinstance(x, tuple) or 'click' in x]; check('two that differ only in their capitals: the one that is spelled like that, and otherwise it is asked which', r, (['ok'] * 3, ['STOP there are '] * 2, [('readme.txt', 'a.txt'), ('README.txt', 'a.txt'), 'click readme.txt']))
    f = folder(files_, Cells(files_)); f.to(20); r = step('drag', 'crowd', 'f010.txt', 'f017.txt'); check('a bar that counts rows and no points: what the edge cuts off is brought into sight with the wheel, and the bar is not left far away', (r[:2], [x for x in f.did if isinstance(x, tuple)], f.at < 300), ('ok', [('f010.txt', 'f017.txt')], True))
    if not pc.MAC: f = folder(files_, Cells(files_)); had = H.S.kit; H.S.kit = lambda h: 'gtk'; r = step('click', 'crowd', 'f003.txt'), step('click', 'crowd', 'f100.txt', 'ctrl'), f.did; H.S.kit = had; check('.. and one that is added from further down comes into sight with the wheel: the cursor would drop what is chosen', ([x[:2] for x in r[:2]], r[2]), (['ok', 'ok'], ['click f003.txt', 'click f100.txt ctrl']))
    if not pc.MAC:
        had, r = H.S.kit, []; H.S.kit = lambda h: 'gtk'
        for adds in (False, True): f = folder(files_, Cells(files_)); f.to(20); v = pc.window('crowd'); n = pc.exact(v, 'f000.txt'); pc.ADDS[0] = adds; m = pc.whole(v, n); pc.ADDS[0] = False; r.append(('show' in f.did, m['bounds']['y'] >= 100))
        H.S.kit = had; check('.. nor is it given the cursor when the edge only cuts it off', r, [(True, True), (False, True)])
    if not pc.MAC:
        f = folder(f=Sheet()); had = H.S.kit, H.press; H.S.kit = lambda h: 'gtk'; H.press = staticmethod(f.key); r = [step(*x) for x in (('click', 'calc', 'A250'), ('click', 'calc', 'A3'), ('click', 'calc', 'A200', 'ctrl'), ('click', 'calc', 'A999'))]; H.S.kit, H.press = had[0], staticmethod(had[1])
        check('a cell far down in a sheet: the cursor goes there and a key makes the sheet follow. With ctrl held that would drop what is chosen: nothing is done, and it is said why', ([x[:2] for x in r[:2]], 'Scroll there first' in r[2], r[3][:12], [x for x in f.did if x != 'select']), (['ok', 'ok'], True, 'STOP nothing', ['show', 'ctrl+backspace', 'click A250', 'show', 'ctrl+backspace', 'click A3']))
    for kind_ in () if pc.MAC else (Older, Many): f = folder(files_[:200], kind_(files_[:200])); r = [step(*x)[:2] for x in (('click', 'crowd', 'f150.txt'), ('click', 'crowd', 'f003.txt'), ('drag', 'crowd', 'f190.txt', 'f185.txt'))], [x for x in f.did if isinstance(x, tuple) or 'click' in x], f.moves; check('a file that is told of, lies nowhere and only says yes when it is to come into sight: the bar brings it, in one go', (r[0], r[1], r[2] < 8), (['ok'] * 3, ['click f150.txt', 'click f003.txt', ('f190.txt', 'f185.txt')], True))
    names_ = ['holiday-photo-2024.jpg', 'Screenshot from 2026-12-26 03-30-33.png', 'minutes of the meeting in March.odt', 'zebra_crossing_final_version_2.docx', 'report.txt.bak', 'Invoice 2024.pdf', 'a.txt', 'b.txt', 'Archive', 'report 7.txt', 'report 7.pdf']
    def hits_file(f, name): n = pc.locate('crowd', name, 1)[1]; return n and next((c['name'] for c in f.rows() if 0 <= n['at'][0] - c['bounds']['x'] < 100 and 0 <= n['at'][1] - c['bounds']['y'] < 95 and n['at'][1] < 600), 'beside')
    f = folder(f=Icons(*names_)); r = [hits_file(f, n) for n in names_]; check('a view that tells nothing of its files: names in one line, in two and in three are found on the picture', (r, f.typed), (names_, []))
    r = [hits_file(f, n) for n in ('report.txt', 'Invoice', 'Invoice 2024', 'holiday-photo', 'report 7')]; check('.. report.txt.bak is not report.txt, half a name is none, only its ending may be left away, and of two that fit none is taken', r, [None, None, 'Invoice 2024.pdf', None, None])
    f.typed.clear(); r = step('click', 'crowd', 'a.txt'), step('click', 'crowd', 'b.txt', 'ctrl'); check('.. one more is chosen beside the first', ([x[:2] for x in r], f.did, f.typed), (['ok', 'ok'], ['click a.txt', 'click b.txt ctrl'], []))
    f = folder(f=Icons('contract-unsigned.pdf', 'photo.png', '1.5.txt', 'report_b.txt', 'README.txt')); r = [hits_file(f, n) for n in ('contract-signed.pdf', 'photo.jpg', '15.txt', 'report_a.txt')], step('click', 'crowd', 'readme.txt'), f.did; check('.. nor is one taken that is only nearly called so. Of one with other capitals the real name is told', (r[0], r[1][:4], 'only "README.txt"' in r[1], r[2]), ([None] * 4, 'STOP', True, []))
    f = folder(f=Icons(*names_)); f.slips = {'holiday-photo-': 'holjday-photo-'}; r = step('click', 'crowd', 'holiday-photo-2024.jpg', 'ctrl')[:4], f.typed[:], step('click', 'crowd', 'holiday-photo-2024.jpg')[:2], step('drag', 'crowd', 'holiday-photo-2024.jpg', 'Archive')[:2], f.did
    check('a name of which a sign was read wrongly: the program is asked, by typing it, whether that is the one. Not when it is to be chosen beside others', r, ('STOP', [], 'ok', 'ok', ['click holiday-photo-2024.jpg', ('holiday-photo-2024.jpg', 'Archive')]))
    f = folder(f=Icons(*names_, *files_)); f.slips = {'Archive': 'Arohlve'}; pc.again_read = lambda w, want=None, im=None: f.words(slips={}); r = step('drag', 'crowd', 'Archive', 'f250.txt'); check('what only the second reader can read has left its place as well when the view has jumped: no other file is carried in place of it', (r[:4], 'never in sight together' in r, [x for x in f.did if isinstance(x, tuple)]), ('STOP', True, []))
    f = folder(f=Icons(*names_, *files_)); r = [hits_file(f, n) for n in ('f250.txt', 'holiday-photo-2024.jpg', 'f280.txt', 'Archive', 'f777.txt', 'report.txt')], f.typed; check('.. one out of sight: its name is typed, what the program says to be chosen counts, and the words in the bar at the bottom are not the file', r, (['f250.txt', 'holiday-photo-2024.jpg', 'f280.txt', 'Archive', None, None], ['f250.txt', 'holiday-photo-2024.jpg', 'f280.txt', 'Archive', 'f777.txt', 'report.txt']))
    f = folder(f=Icons(*names_, *files_)); r = step('click', 'crowd', 'f250.txt', 'ctrl'); check('.. but not when it is to be chosen beside others, for typing drops those: that is said', (r[:4], 'Scroll there first' in r, f.typed, f.did), ('STOP', True, [], []))
    out, sys.stdout = sys.stdout, io.StringIO()
    try: pc.main(['see', 'crowd', 'f250.txt']); r = sys.stdout.getvalue()
    finally: sys.stdout = out
    check('.. and whoever only looks types nothing', ('tells nothing of its files' in r, f.typed), (True, []))
    pc.SLID[:] = None, 0; r = step('drag', 'crowd', 'f250.txt', 'Archive'); check('.. and what was read from the picture is read again before it is taken along', (r[:4], 'never in sight together' in r, [x for x in f.did if isinstance(x, tuple)]), ('STOP', True, []))
    lies = lambda f, name: next(0 <= c['bounds']['x'] and c['bounds']['x'] + 140 <= 880 and 100 <= c['bounds']['y'] and c['bounds']['y'] + 38 <= 600 for c in f.rows() if c['name'] == name)
    for side in (False, True): f = folder(files_, f=Side(files_, side)); r = [(w_ := pc.locate('crowd', q, 1)[1]) and (w_['name'], lies(f, q), f.moves < 9 * k) for k, q in enumerate(('f250.txt', 'f007.txt', 'f131.txt'), 1)]; check('a view that goes to the side and shows no file on request: with the wheel, there and back, until all of it is in sight' + (', and some want the wheel to the side' if side else ''), r, [('f250.txt', True, True), ('f007.txt', True, True), ('f131.txt', True, True)])
    f = folder(files_, Side(files_, True, 30)); r = [(w_ := pc.locate('crowd', q, 1)[1]) and (w_['name'], lies(f, q)) for q in ('f241.txt', 'f299.txt', 'f000.txt', 'f029.txt')]; check('one that goes both ways: down with the wheel and to the side with the wheel to the side, and neither undoes the other', r, [('f241.txt', True), ('f299.txt', True), ('f000.txt', True), ('f029.txt', True)])
    f = folder(files_, Side(files_, False, 300, True)); r = step('drag', 'crowd', 'f004.txt', 'f012.txt'); check('a busy program that answers late and slides only then: it is let go on the right one', (r[:2], [x for x in f.did if isinstance(x, tuple)]), ('ok', [('f004.txt', 'f012.txt')]))
    f = folder(files_, f=Side(files_, None)); t0 = time.time(); r = pc.locate('crowd', 'f250.txt', 1)[1]; check('one that nothing moves: that is seen after two tries, and nothing is said to be there', (r and r['name'], f.moves < 8, time.time() - t0 < 5), (None, True, True))
    f = folder(files_, f=Side(['box', *files_])); r = step('drag', 'crowd', 'f250.txt', 'box'); check('.. and two that are never in sight together are not carried there either', (r[:4], [x for x in f.did if isinstance(x, tuple)]), ('STOP', []))
    for o, k in zip((E, H), kept_[:2]): [setattr(o, a, b) if b is not None else a in o.__dict__ and delattr(o, a) for a, b in k.items()]
    pc.reads, pc.again_read = kept_[2:]; pc.LATE.pop(pc.MAPS / 'nautilus.json', None)

# a line of a list that has only just come up. Its program tells a moment after the click that it is chosen, some only that the cursor is in it, and one that slept through the click says nothing
def tells_late(after, how='selected'):
    c = Control('option', 'f007', 60); w = Window('files.exe', 'Files', c); reset(w); pc.store(pc.FIRST, {'at': time.time(), 'ids': {f'w-{w.h}': time.time()}}); t = []; c.on = lambda: (t.append(time.time()), H.LAST.__setitem__(0, time.time())); c.node = lambda n=c.node: {**n(), 'states': [how] if t and time.time() - t[0] > after else []}
    r = step('click', 'files', 'f007'); return presses().count('f007'), 'once more' in r
had_ = H.LAST[0]; check('a click that is told as chosen some hundredths of a second later is not done again', tells_late(.08), (1, False)); check('.. one that changes nothing is', tells_late(99), (2, True)); pc.WIN or check('.. and one after which the cursor is there is not', tells_late(.02, 'focused'), (1, False)); H.LAST[0] = had_
# an entry of a list that has folded up under the hand: GTK then says that it lies nowhere, at -2147483648
if not pc.WIN:
    c = Control('option', 'CSV (*.csv)', 60); w = Window('sheet.exe', 'Sheet', c); reset(w); n = c.node(); real_ = E.where, E.hits, H.click; clicks = []; E.where = staticmethod(lambda ref, secs=1.0: B(-2147483648, -2147483648, 200, 30)); E.hits = staticmethod(lambda *a: False); H.click = staticmethod(lambda h, x, y, *a: clicks.append((x, y)))
    r = pc.own_press('click', w.row(), n, {}); check('a place that is nowhere is not clicked at: the entry is pressed without the mouse', (r[:2], clicks, presses()), ('ok', [], ['CSV (*.csv)'])); E.where, E.hits, H.click = map(staticmethod, real_)

# a dialog lies over the window, and what is named stands under it: pressed past the dialog, a program of GTK 3 heard nothing any more until that was closed
if not pc.WIN:
    mac_, pc.MAC = pc.MAC, False; real_ = E.hits, H.front, H.U.IsWindowEnabled; E.hits = staticmethod(lambda *a: False); main_ = Window('pack.exe', 'letters.zip', Control('button', 'Add', 60)); dialog_ = Window('pack.exe', 'Add files', Control('button', 'Cancel', 60), pid=main_.pid); H.front = staticmethod(lambda h, *a: dialog_.h if dialog_.open else h); H.U.IsWindowEnabled = lambda h: h != main_.h or not dialog_.open; got = []
    for lies in ({}, {'closed': True}):  # a button, and an entry of a menu that is not open
        reset(dialog_, main_)
        try: got.append(pc.own_press('click', main_.row(), {**main_.c[0].node(), **lies}, {}))
        except pc.Fail as e: got.append('Add files' in str(e))
    check('nothing is pressed past a dialog that its window waits for: it is named', (got, presses()), ([True, True], []))
    dialog_.open = False; reset(main_); r = pc.own_press('click', main_.row(), main_.c[0].node(), {}); check('.. and without it, it is', (r[:2], presses()), ('ok', ['Add'])); E.hits, H.front = map(staticmethod, real_[:2]); H.U.IsWindowEnabled = real_[2]; pc.MAC = mac_

# the little explanation under the pointer: read from the screen it took two seconds, with its words in disorder, and that of the next button was missed, because it came in the same window
new_, open_ = Control('button', 'New', 20), Control('button', 'Open', 20, x=400); w = Window('sheet.exe', 'Sheet', new_, open_); tip = Window('sheet.exe', 'Create a new workbook', cls='tooltips_class32'); tip.pid = w.pid; reset(w, tip); real_ = [(k, n, vars(k).get(n)) for k, n in ((E, 'hints'), (E, 'at'), (E, 'explains'), (H, 'glide'), (H, 'here'), (H.U, 'GetCursorPos'))]; H.here = staticmethod(lambda h, x, y: None); H.U.GetCursorPos = lambda p: 1; E.hints = staticmethod(lambda pid: [tip.h]); E.at = staticmethod(lambda x, y, *a: None); told = ['']; E.explains = staticmethod(lambda ref: told[0])
def glide(x, y, secs=0): tip.b['x'] = x; setattr(tip, 'title', 'Create a new workbook' if x < 300 else 'Open a file') if y > 15 else None
H.glide = staticmethod(glide); tip.b['x'] = 9; r = [step('hover', 'sheet', n) for n in ('New', 'Open')]; check('one explanation after the other, in the same small window', r, ['ok, it says: "Create a new workbook"', 'ok, it says: "Open a file"'])
if pc.WIN:  # and a window of another program is none
    up_ = Window('news.exe', 'An update', Control('button', 'Later', 20)); once_ = [1]; moves_ = [0]; was_ = H.glide, H.family, H.U.GetWindowLongW; H.family = lambda a, b: a == b or bool(win(a) and win(b)) and win(a).pid == win(b).pid; H.U.GetWindowLongW = lambda h, i: 0xC00000 if h == up_.h and i == -16 else 0
    def glide2(x, y, secs=0): glide(x, y); moves_[0] += 1; tip.b['y'] = moves_[0]; y > 15 and once_ and once_.pop() and (PC.windows.insert(0, up_), setattr(PC, 'front', up_))
    H.glide = staticmethod(glide2); r = step('hover', 'sheet', 'New'); check('a window of another program that comes up meanwhile explains nothing: the pointer rests there once more', r, 'ok, it says: "Create a new workbook"'); H.glide, H.family, H.U.GetWindowLongW = staticmethod(was_[0]), was_[1], was_[2]; PC.windows.remove(up_)
if not pc.WIN: told[0] = 'Open an existing file (Ctrl+O)'; t0 = time.time(); r = step('hover', 'sheet', 'Open'); check('and what its program tells of it needs neither waiting nor reading', (r, time.time() - t0 < .9), ('ok, it says: "Open an existing file (Ctrl+O)"', True))
for k, n, f_ in real_: setattr(k, n, f_) if f_ else delattr(k, n)

if pc.WIN:  # a menu of Windows Forms is a bare window of no known kind, tells nothing itself, and says of nearly all its entries that they are out of sight
    import pc_eyes as X
    had_ = {n: getattr(X, n) for n in ('_handles', '_pid', '_shown', '_class', '_style', 'user32', 'tree', 'box')}; forms_ = lambda n: f'WindowsForms10.Window.{n}.app.0.1e61203_r9_ad1'
    WS = {1: (forms_('20808'), -0x6A000000, 0x10008, ''), 2: (forms_('8'), 0x16CF0000, 0x50100, 'Orders'), 3: (forms_('8'), -0x6A000000, 0x10008, ''), 4: (forms_('20808'), 0x16CF0000, 8, ''), 5: (forms_('20808'), -0x6A000000, 0x10008, 'Welcome'), 6: ('#32768', -0x6A000000, 0x188, '')}; row_ = lambda role, name, up, y, *st, x=74: {'role': role, 'name': name, 'value': None, 'states': [*st], 'available_actions': [], 'bounds': B(x, y, 172, 22), 'up': up}
    rows_ = [row_('window', 'Orders', None, 0), row_('menuitem', 'File', 0, 70), row_('menuitem', 'New sheet', 1, 94), row_('menuitem', 'Export', 1, 116, 'offscreen'), row_('menuitem', 'As picture', 3, 116, 'offscreen', x=246), row_('checkbox', 'Remember me', 0, 111), row_('menu', 'FileDropDown', 0, 92)]
    X._handles = lambda: list(WS); X._pid = lambda h: 7; X._shown = lambda h: True; X._class = lambda h: WS[h][0]; X._style = lambda h: WS[h][2]; X.user32 = types.SimpleNamespace(GetWindowLongW=lambda h, i: WS[h][1], GetWindowTextLengthW=lambda h: len(WS[h][3]), IsHungAppWindow=lambda h: 0); X.box = lambda h: B(74, 92, 173, 48); X.tree = lambda h, **k: rows_ if h == 2 else [row_('menu', 'FileDropDown', None, 92)]
    try: r = X.popups(7), X.open_menus(7), [(c['name'], c['states']) for c in pc.labelled(X.in_menu(1, 2), 'menu')], [c['name'] for c in X.in_menu(6, 2)]
    finally: [setattr(X, n, v) for n, v in had_.items()]
    had_ = {n: getattr(X, n) for n in ('_class', 'tree', 'box')}; asked_ = []; at_, in_ = [(0, 0, 60, 40)], [['group', 'window']]; X._class = lambda h: X.BRIDGE if h == 1 else '#32768'; X.box = lambda h: dict(zip(('x', 'y', 'width', 'height'), at_[0])); X.tree = lambda h, **k: (asked_.append(h), [{'role': q} for q in in_[0]])[1]; r2 = [X.a_hint(1)]; in_[0] = ['group', 'window', 'tooltip', 'statictext']; r2 += [X.a_hint(1), X.a_hint(1)]; at_[0], in_[0] = (0, 0, 170, 250), ['group', 'window', 'menu', 'menuitem']; r2 += [X.a_hint(1), X.a_hint(1), X.a_hint(6)]; [setattr(X, n, v) for n, v in had_.items()]
    check('an explanation of WinUI is told from a menu by what is in it, also when both come in the same window, and is asked once', (r2, asked_), ([False, True, True, False, False, False], [1, 1, 1]))
    check('a menu of Windows Forms is known as one, and what is in it is found in the window of its program', r, ([1, 6], [1, 6], [('New sheet', []), ('Export', [])], ['FileDropDown']))

# two agents at one computer: what the one adds to its choice, and has looked for in vain, says nothing about the other
pc.ADDS[0], pc.SLID[:] = True, ((1, 'a.txt'), time.time()); r = [any(x is y for y in pc.L.KEEP) for x in (pc.ADDS, pc.SLID)]; pc.blank(); check('who begins has chosen nothing yet', (r, pc.ADDS, pc.SLID), ([True, True], [False], [None, 0]))

# the window with a question to the person. What draws it (Tcl) works in a thread only when no earlier one had the same number, and Windows gives the number of one that has ended to the next: nothing came up there, no clock ran, and the
# call hung for good. In the pc that runs as administrator that was one question in sixteen
class Part_:
    def __init__(s, up, text='', command=None, **k): s.top = up.top; command and s.top.buttons.update({text: command})
    def pack(s, **k): pass
class Top_:
    def __init__(s): s.top = s; s.buttons, s.told, s.over, s.who = {}, {}, threading.Event(), threading.current_thread(); shown_.append(s)
    def bind(s, what, f): s.told[what] = f
    def update(s): none_[0] or [f(types.SimpleNamespace(widget=s)) for f in s.told.values()]
    def mainloop(s): s.over.wait(3)
    def destroy(s): s.over.set()
    def __getattr__(s, n): return lambda *a, **k: None
if sys.platform != 'darwin':  # there the system shows it
    shown_, none_, said_ = [], [False], []; was_ = {k: sys.modules.get(k) for k in ('tkinter',)}, os.environ.get('DISPLAY'); sys.modules['tkinter'] = type(sys)('tkinter'); vars(sys.modules['tkinter']).update(Tk=Top_, Label=Part_, Frame=Part_, Button=Part_); os.environ['DISPLAY'] = ':0'
    def asks_(q): t = threading.Thread(target=lambda: said_.append((q, ASKS_(q, 'Just once')))); t.start(); return t
    def there_(n, end=5): t0 = time.time(); [time.sleep(.01) for _ in iter(lambda: len(shown_) < n and time.time() - t0 < end, False)]; return len(shown_) >= n
    for i in range(3): t_ = asks_(i); there_(i + 1) and shown_[i].buttons['Just once'](), shown_[i].destroy(); t_.join(5)
    check('three questions one after the other are answered', said_, [(i, 'Just once') for i in range(3)])
    check('.. from a thread that has not ended since: in a new one with the number of an earlier one no window comes up', ([x.who.is_alive() for x in shown_], len({x.who for x in shown_})), ([True] * 3, 1))
    two_ = asks_('one'), asks_('two'); there_(5); check('two agents ask at the same time: both windows are there', (len(shown_), [x.over.is_set() for x in shown_[3:]]), (5, [False, False])); [x.buttons['No']() for x in shown_[3:]]; [t.join(5) for t in two_]; check('.. and both are answered', sorted(said_[3:]), [('one', 'No'), ('two', 'No')])
    none_[0] = True; pc.SHOWS = .3; t0 = time.time()
    try: how_ = ASKS_('three', 'Just once')
    except pc.Fail as e: how_ = str(e)
    check('a window that does not come up is told at once, and is no answer', ('did not come up' in how_, time.time() - t0 < 2), (True, True)); shown_[-1].destroy(); none_[0] = False
    [sys.modules.pop(k) if v is None else sys.modules.__setitem__(k, v) for k, v in was_[0].items()]; os.environ.pop('DISPLAY') if was_[1] is None else os.environ.__setitem__('DISPLAY', was_[1])

print(f'{bad} wrong' if bad else 'all right'); sys.exit(bool(bad))
