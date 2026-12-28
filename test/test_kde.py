"""KDE Plasma on Wayland: the two languages pc_kde.py speaks with KWin, tried on stand-ins. Wayland's own, for mouse, keys and the clipboard, and the orders that a script inside KWin comes to fetch. Runs on Linux, on any desktop and on none"""
import contextlib, io, json, os, pathlib, queue, socket, struct, sys, tempfile, threading, time, types
if sys.platform != 'linux': print('only on Linux'); sys.exit()
D = tempfile.mkdtemp(); [os.environ.pop(k, None) for k in ('WAYLAND_DISPLAY', 'XDG_SESSION_TYPE')]; os.environ['XDG_RUNTIME_DIR'] = D; sys.path.insert(0, str(pathlib.Path(__file__).parents[1])); bad = 0
import pc_linux as S, pc_gnome as G, pc_kde as K
def check(name, got, want):
    global bad; ok = got == want; bad += not ok; print('ok  ' if ok else 'BAD ', name, '' if ok else f': {got!r}, not {want!r}', flush=True)
def until(f, secs=2):
    end = time.time() + secs
    while not f() and time.time() < end: time.sleep(.005)
    return bool(f())

# ---- a compositor that offers five things, answers when it is asked whether it has done all, and notes down everything else
HAS = ['wl_seat', 'org_kde_kwin_fake_input', 'org_kde_kwin_keystate', 'ext_idle_notifier_v1', 'ext_data_control_manager_v1']; said, lines = [], []
def desktop(k):
    def tell(o, op, body): k.sendall(struct.pack('<II', o, len(body) + 8 << 16 | op) + body)
    b = b''
    while True:
        try: d = k.recv(1 << 16)
        except OSError: return
        if not d: return
        b += d
        while len(b) >= 8 and len(b) >= (n := struct.unpack_from('<I', b, 4)[0] >> 16):
            (o, w), body, b = struct.unpack_from('<II', b), b[8:n], b[n:]
            if (o, w & 65535) == (1, 1): [tell(struct.unpack('<I', body)[0], 0, struct.pack('<II', i, len(x) + 1) + x.encode() + bytes(4 - len(x) % 4) + struct.pack('<I', 9)) for i, x in enumerate(HAS, 1)]
            elif (o, w & 65535) == (1, 0): tell(struct.unpack('<I', body)[0], 0, bytes(4)); tell(1, 1, body)
            else: said.append((o, w & 65535, body))
door = socket.socket(socket.AF_UNIX); door.bind(f'{D}/wayland-9'); door.listen(); os.environ['WAYLAND_DISPLAY'] = 'wayland-9'
def open_():
    while True: k, _ = door.accept(); lines.append(k); threading.Thread(target=desktop, args=(k,), daemon=True).start()
threading.Thread(target=open_, daemon=True).start()
w = K.way(); fake = w.hands.fake; check('KWin offers more than one version of a thing: the newest that pc knows is taken', (fake[1], w.bind('wl_seat', 5)[1], w.bind('wl_nothing', 1)), (6, 5, None))
said.clear(); w.hands.send([('move', 100.5, 20), ('button', 1, 1), ('button', 3, 0), ('key', 38, 1), ('sign', 0x20ac, 0), ('wheel', 0, -2), ('wheel', 1, 0)])
check('mouse, keys, a sign that lies on no key, and the wheel, down and to the right', [(op, struct.unpack('<ii', b)) for o, op, b in said if o == fake[0]], [(9, (25728, 5120)), (2, (0x110, 1)), (2, (0x111, 0)), (10, (30, 1)), (12, (0x20ac, 1)), (12, (0x20ac, 0)), (3, (0, 2560)), (3, (0, 2560)), (3, (1, 2560))])
k = K.keeper(); said.clear(); k.lay({'text/plain': b'two words'}); check('what is laid on the clipboard: a new source, its kinds, and that it lies there now', ([(o == k.made, op) for o, op, _ in said][:1], said[1][2][4:14], (said[2][0] == k.dev, struct.unpack('<I', said[2][2])[0] == k.mine)), ([(True, 0)], b'text/plain', (True, True)))
lines[-1].shutdown(socket.SHUT_RDWR); until(lambda: not K.WAY[0]); check('KWin has cut the line: hands and clipboard get a new one', (K.way() is not w, K.keeper() is not k, K.keeper().w is K.way()), (True, True, True))

# ---- the menu of Xfce has a "File Manager" that only hands over to the one that the person prefers
m_ = pathlib.Path(tempfile.mkdtemp()) / 'applications'; m_.mkdir(); had_ = {k: os.environ.get(k) for k in ('XDG_DATA_HOME', 'XDG_DATA_DIRS')}; os.environ.update(XDG_DATA_HOME=str(m_.parent), XDG_DATA_DIRS=str(m_.parent))
for n, e, c in (('xfce4-file-manager', 'exo-open --launch FileManager %u', 'Utility;X-XFCE;'), ('xfce4-mail-reader', 'exo-open --launch MailReader %u', 'Network;X-XFCE;'), ('shelf', '/opt/shelf/Shelf %F', 'System;FileManager;'), ('post', 'post %u', 'Network;Email;'), ('paint', 'paint', 'Graphics;')): (m_ / f'{n}.desktop').write_text(f'[Desktop Entry]\nType=Application\nName={n}\nExec={e}\nCategories={c}\n')
check('what may come up instead of an entry that only hands over', [S.behind(str(m_ / f'{n}.desktop')) for n in ('xfce4-file-manager', 'xfce4-mail-reader', 'shelf', 'paint')], [{'shelf'}, {'post'}, set(), set()])
for k, v in had_.items(): os.environ.pop(k, None) if v is None else os.environ.update({k: v})

# ---- Chrome sleeps until it is asked what only readers ask, and its page comes after its window
real, calls, w_, none_ = S.page_in, [], types.SimpleNamespace(kind='window', pid=7), [[(':1.9', S.NONE)] * 2]
S.page_in = lambda e, secs: calls.append(e) or len(calls) > 3; S.awake(w_, 'e', none_, 2); woke = len(calls); S.awake(w_, 'e', [[(':1.9', '/a/1')]], 2); up = len(calls)
S.page_in = lambda e, secs: calls.append(e); S.awake(w_, 'e', none_, .1); once = len(calls); S.awake(w_, 'e', none_, .1); S.page_in = real; S.NAPS.clear()
check('what sleeps is looked at until its page is there, what is awake not at all, and what sleeps on is waited for once', (woke, up, once > up, len(calls) == once), (4, 4, True, True))
check('the question that wakes it is asked with every look at its window', [q[3] for q in S.rouse((':1.9', '/a/1'))], ['GetChildren', 'GetAttributes'])

# ---- the text of a page: a browser writes one sign wherever something lies in a text. Chrome also counts its plain words among what lies there, and Firefox does not
PAGE = {1: (95, '\ufffc' * 6, [2, 3, 6, 20, 21, 22]), 2: (83, 'K2', []), 3: (73, 'The \ufffc is 8,611 m\ufffc \ufffc.', [30, 4, 31, 5, 35, 36, 32]), 4: (88, 'mountain', [33]), 5: (120, '\ufffc', [34]), 6: (55, None, [7, 8]), 7: (90, '\ufffc\ufffc', [9, 10]), 8: (90, '\ufffc\ufffc', [12, 13]), 9: (56, 'Elevation', []), 10: (56, '\ufffc', [11]),
        11: (85, '8,611 m', []), 12: (56, 'Listing', []), 13: (56, 'Eight-thousander', []), 20: (40, 'secret', []), 21: (27, None, []), 22: (85, 'def f():\n    return 1', []), 30: (116, 'The ', []), 31: (116, ' is 8,611 m', []), 32: (116, '.', []), 35: (116, ' ', []), 36: (116, 'high', [37], 'inline'), 37: (116, 'high', []), 33: (116, 'mountain', []), 34: (88, '[1]', []), 40: (94, None, [2, 6, 41, 22]), 60: (95, '\ufffc' * 4, [61, 62, 63, 68]), 61: (88, 'Home', [], 'block'), 62: (88, 'Shop', [], 'block'),
        63: (85, 'High: 8,611\ufffc m', [64], 'flex'), 64: (85, '\ufffca\ufffc', [65, 66, 67], 'inline'), 65: (85, '[', [], 'inline'), 66: (116, 'a', []), 67: (85, ']', [], 'inline'), 68: (31, '\ufffc\ufffc\ufffc', [69, 70, 71], 'block'), 69: (32, 'Read', [], 'inline-block'), 70: (32, 'Edit', [], 'inline-block'), 71: (11, '\ufffc' * 200, [72] * 200, 'inline-block'), 72: (35, 'Norway', []),
        # a page of which little can be seen: its head, one line of the text, and a bar that belongs to a foot far below. Number 84 lies down there too, and Chrome says that it shows
        80: (95, None, [81, 83, 88]), 81: (110, None, [82]), 82: (88, None, []), 83: (85, None, [85, 87]), 85: (73, None, [86, 89]), 86: (116, None, []), 87: (73, None, [90]), 88: (85, None, [91, 92, 84]), 89: (88, None, []), 90: (116, None, []), 91: (73, None, []), 92: (85, None, [93]), 93: (43, None, []), 84: (85, None, []), 41: (73, '', []), 50: (92, None, [51]), 51: (55, None, range(1 << 31))}
def page_(qs, secs=2):
    def one(q):
        if q[3] == 'GetMatches': return knows and [[('a', f'/{k}') for k in (81, 82, 83, 85, 89, 92, 93, 84)]]
        role, text, kids, *laid = PAGE[int(q[1][1:])]; what = q[5][1] if q[3] == 'Get' else q[3]
        if what == 'GetText': return None if text is None else [text]
        if what == 'Parent': return [next((('a', f'/{p}') for p, x in PAGE.items() if p >= 80 and int(q[1][1:]) in x[2]), ('a', S.NONE))]
        if what == 'GetExtents': return [(0, 5000, 90, 20) if q[1] == '/84' else (0, 0, 1000, 700) if q[1] == '/80' else (800, 650, 150, 40)]
        if what == 'GetChildren': return [[('a', f'/{k}') for k in kids]] if len(kids) < 9 else 1 / 0
        if what == 'GetAttributes': return [{'display': laid[0], 'tag': 'x'}] if laid else [{}]
        return [{'GetRole': role, 'GetInterfaces': [S.ACC, *[S.TEXT] * (text is not None)], 'CharacterCount': len(text or ''), 'ChildCount': len(kids)}[what]]
    return [one(q) for q in qs]
ask_, S.ask = S.ask, page_; told = 'K2\nThe mountain is 8,611 m[1] high.\nElevation\t8,611 m\nListing\tEight-thousander\ndef f():\n    return 1'
check('the text of a page is all that stands on it: lines, the cells of a row, what is raised, and no password', S.text(('a', '/1')), told)
check('a document of paragraphs keeps its empty lines, and what stands in its tables is told too', S.text(('a', '/40')), 'K2\nElevation\t8,611 m\nListing\tEight-thousander\n\ndef f():\n    return 1')
check('how a page has laid out its parts it says itself: links that stand below each other, a span within a line, and no list of all countries', S.text(('a', '/60')), 'Home\nShop\nHigh: 8,611[a] m\n Read  Edit')
knows = True; r = S.sees(('a', '/80')); r = {int(k[1][1:]): [int(x[1][1:]) for x in v] for k, v in r.items()}; check('what can be seen of a page: with the words in its lines, with a bar that hangs over it and belongs to a part far below, and without what only seems to show', r, {80: [81, 83, 88], 81: [82], 82: [], 83: [85], 85: [86, 89], 86: [], 88: [92], 89: [], 92: [93], 93: []})
knows = None; check('a program that does not know the question', S.sees(('a', '/80')), None)
check('a sheet is not asked for its two thousand million cells', S.text(('a', '/50')), None); S.ask = ask_

# ---- what Firefox has unfolded over its page: a part of its window, of which no desktop on Wayland tells
was_ = {n: getattr(S, n) for n in ('kit', 'tops', 'all_in', 'shift', 'ask')}; on, off = (1 << S.SHOWING, 0), (0, 0); its = {('a', '/1'): (on, (10, 20, 90, 60), {'tag': 'panel'}), ('a', '/2'): (off, (-1, -1, -1, -1), {'tag': 'panel'}), ('a', '/3'): (on, (0, 0, 900, 40), {'tag': 'toolbar'}), ('a', '/4'): (on, (5, 5, 30, 90), {'tag': 'menupopup'})}
S.kit, S.tops, S.all_in, S.shift, S.ask = lambda h: 'Gecko', lambda h, *a: [('a', '/0')], lambda e, *a: [*its], lambda h: (100, 200), lambda qs, *a: [[its[q[:2]][{'GetState': 0, 'GetExtents': 1, 'GetAttributes': 2}[q[3]]]] for q in qs]
r = [S.unfolded_in(1)]; S.kit = lambda h: 'Chromium'; r.append(S.unfolded_in(1)); [setattr(S, n, f) for n, f in was_.items()]
check('what Firefox has unfolded over its page: its open lists and menus, and where they lie on the screen', r, [[(('a', '/1'), (110, 220, 90, 60)), (('a', '/4'), (105, 205, 30, 90))], []])

# ---- a program that tells nothing of its controls: why, and what helps
was_ = {n: getattr(S, n) for n in ('programs', 'family', 'line_open')}; S.line_open, S.programs, S.family = contextlib.nullcontext, lambda b, *a: {8: ['x']}, lambda p: [p, 8] if p == 3 else [p]
FILES = {1: ('libQt5Gui.so.5', b'HOME=/root'), 2: ('libQt5Gui.so.5', b'QT_LINUX_ACCESSIBILITY_ALWAYS_ON=1'), 3: ('libatk-bridge-2.0.so.0', b''), 4: ('libatk-bridge-2.0.so.0', b''), 5: ('libSDL2-2.0.so.0', b'')}
S.open = lambda f, how='r': io.BytesIO(FILES[int(f.split('/')[2])][1]) if how == 'rb' else io.StringIO(FILES[int(f.split('/')[2])][0]); r = [bool(S.silent(p)) for p in FILES]; del S.open; [setattr(S, n, f) for n, f in was_.items()]
check('one that ran before pc came has to be started again. Not one that pc has started, one that tells by another process of its own, nor a game that draws everything itself', r, [True, False, False, True, False])

# ---- a file goes to its program by gio, which stays until that has come up. KDE has a way of its own
was_ = {n: getattr(S, n) for n in ('run', 'listening', 'shutil_which')}; desk_ = os.environ.get('XDG_CURRENT_DESKTOP'); ran, f_ = [], os.path.join(D, 'note.txt'); open(f_, 'w').close(); S.run = lambda a, folder=None: ran.append([*a]) or 7; S.listening = lambda: ''; S.shutil_which = lambda n: f'/usr/bin/{n}' if n == 'gio' else None; r = []
for desk in ('XFCE', 'KDE'): os.environ['XDG_CURRENT_DESKTOP'] = desk; r.append(S.start(f_))
r.append(S.start('http://127.0.0.1/')); [setattr(S, n, f) for n, f in was_.items()]; os.environ.pop('XDG_CURRENT_DESKTOP'); desk_ and os.environ.__setitem__('XDG_CURRENT_DESKTOP', desk_)
check('a file is opened by gio, on KDE and for an address by the way of the desktop', (r, ran), ([7, 0, 0], [['/usr/bin/gio', 'open', f_], ['xdg-open', f_], ['xdg-open', 'http://127.0.0.1/']]))
def ended(code, *a): S.SAID[-5] = '', types.SimpleNamespace(returncode=code, args=[*a], poll=lambda: code); r = S.held_up(-5); S.SAID.pop(-5, None); return r
check('when it ends it has done its work, unless it says that it could not. Any other program that has ended shows nothing more', [ended(0, 'gio', 'open', 'a.txt'), ended(2, 'gio', 'open', 'a.xyz'), ended(None, 'gio', 'open', 'a.txt'), ended(0, 'viewer', 'a.txt'), ended(None, 'viewer', 'a.txt')], [None, (2, ''), None, (0, ''), None])

# ---- X11: a game may take the whole screen past the window manager. Nobody tells its name, nor that it has the keys
now_ = {n: getattr(S, n) for n in ('ROOT', 'attr', 'prop', 'tree_of', 'spot', 'owner_told', 'alive', 'of_process', 'fixed', 'bell', 'atom_name')}; size_ = list(S.SIZE); S.SIZE[:] = 1280, 800
GAME, PANE, MENU, TEXT, FRAME_, SHADE = 0x2a00001, 0x600020, 0x3200050, 0x3200001, 0x600010, 0x3400001; kids = [FRAME_, PANE, GAME, MENU]
at_ = {GAME: (0, 0, 1280, 800), PANE: (0, 0, 1280, 800), MENU: (40, 60, 200, 300), TEXT: (100, 60, 800, 600), FRAME_: (100, 60, 800, 600), SHADE: (0, 0, 1280, 800)}
has = {(1, '_NET_ACTIVE_WINDOW'): [TEXT], (1, '_NET_CLIENT_LIST'): [TEXT], (1, '_NET_SUPPORTING_WM_CHECK'): [0x600001], (TEXT, '_NET_WM_NAME'): b'Letter\0', (TEXT, 'WM_CLASS'): b'editor\0Editor\0'}
S.ROOT = 1; S.attr = lambda w: w in at_ and types.SimpleNamespace(**dict(zip('xywh', at_[w])), state=2, override=int(w not in (TEXT, FRAME_)), kind=1); S.prop = lambda w, n, c=1: has.get((w, n)); S.spot = lambda w, x=0, y=0: (*at_[w][:2], 0); S.fixed = lambda w: False; S.atom_name = str
S.tree_of = lambda w: (0, list(kids)) if w == 1 else (FRAME_, []) if w == TEXT else (1, [TEXT] if w == FRAME_ else []); S.owner_told = lambda w: 0 if w == PANE else w >> 21; S.alive = bool; S.of_process = lambda p: {GAME >> 21: 'wing'}.get(p, 'editor')
b = types.SimpleNamespace(open={}, wide={}); [S.Bell.menu(b, w) for w in kids]; S.bell = lambda: b; seen = lambda: [(s.h, s.kind, s.title, s.app) for s in S.look_around()]
check('a game that has taken the whole screen is a window and is called like its program. The glass pane of the window manager is none', (seen(), list(b.wide), list(b.open)), ([(MENU, 'menu', '', 'editor'), (GAME, 'window', 'wing', 'wing'), (TEXT, 'window', 'Letter', 'editor')], [GAME], [MENU]))
check('what covers the whole screen has the keys, and its size is not to be changed', (S.front(), S.win(GAME).big, S.win(GAME).fixed), (GAME, True, True)); kids[:] = [PANE, GAME, FRAME_]; check('but not when another window lies on top of it', S.front(), TEXT); kids[:] = [FRAME_]; check('nor when it has gone', S.front(), TEXT); kids[:] = [FRAME_, GAME]; b.wide = {GAME: 1, 0x3f: 1}; check('nor is it the pane of a compositor, which came later and lies nowhere', S.front(), GAME)
kids[:] = [FRAME_, SHADE]; at_[SHADE] = at_[GAME]; b.wide = {SHADE: 1}; has[1, '_NET_CLIENT_LIST'] = [TEXT, SHADE + 1]; at_[SHADE + 1] = (0, 0, 4, 4); check('an older one also has a window that the manager knows: that one is meant', S.front(), SHADE + 1)
[setattr(S, n, f) for n, f in now_.items()]; S.SIZE[:] = size_; [k.clear() for k in S.KNOWN]; S.OWNERS.clear()

# ---- the script in KWin. Its orders are the answers to its question what to do next
class Line:  # to the bus. What comes in is laid there by the test
    def __init__(s, *a, **k): s.name, s.n, s.this, s.came, s.sent = ':1.9', 0, 0, queue.Queue(), []; s.k = types.SimpleNamespace(sendall=lambda b: s.sent.append((time.monotonic(), b)), shutdown=lambda how: s.came.put(None)); LINES.append(s)
    def next(s, end):
        try: m = s.came.get(timeout=max(0, end - time.monotonic()))
        except queue.Empty: raise TimeoutError from None
        if not m: raise EOFError
        s.this += 1; return m
    def said(s, word, sig, *v): s.came.put((1, 0, '/pc', word, ':1.5', sig, S.pack(sig, v)))
    def orders(s): return [(t, *(lambda h, z: (dict(h[6]).get(5), dict(h[6]).get(6), json.loads(S.unpack('s', b[-z:])[0])))(S.unpack('yyyyuua(yv)', b), S.unpack('yyyyu', b)[4])) for t, b in s.sent if S.unpack('yyyyu', b)[4]]
    def heard(s): return [dict(S.unpack('yyyyuua(yv)', b)[6]).get(5) for t, b in s.sent if not S.unpack('yyyyu', b)[4]]  # what was answered without a word
LINES, ASKED = [], []; S.Bus = Line; S.session = lambda: types.SimpleNamespace(ask=lambda its, secs=1: [ASKED.append(i[3]) or ([3] if i[3] == 'loadScript' else [True]) for i in its]); G.Bell = K.Desk
DESK_ = {'size': [1280, 800], 'screens': [[0, 0, 1280, 800]], 'rooms': [[0, 0, 1280, 756]], 'pointer': [5, 6], 'front': '', 'windows': []}
def kwin(b, deaf=False):  # does what it is told, and comes back with what became of it
    def run():
        n = 0; b.said('Next', 's', '[]')
        while not deaf:
            if len(b.orders()) > n: its = b.orders()[n][3]; n += 1; b.said('Next', 's', json.dumps([[i, None, 'no such word'] if o[0] == 'Bad' else [i, DESK_] if o == ['Look'] else [i, {'did': o}] for i, *o in its]))
            time.sleep(.002)
    threading.Thread(target=run, daemon=True).start()
def desk(deaf=False): threading.Thread(target=lambda n=len(LINES): (until(lambda: len(LINES) > n), kwin(LINES[n], deaf)), daemon=True).start(); return G.bell()
b = desk(); check('KWin runs the script by being told to start all that wait, and not by a number that two may have', (ASKED[-2:], 'run' in ASKED), (['loadScript', 'start'], False))
check('an order, and what became of it', b.order('Do', 'x', 'front', []), {'did': ['Do', 'x', 'front', []]}); r = LINES[0].orders()[0]; check('it goes to the one who asked, as the answer to that question', r[1:3], (1, ':1.5'))
try: b.order('Bad'); r = 'nothing'
except OSError as e: r = str(e)
check('what the script could not do is an error here, with its words', r, 'no such word')
r = []; [threading.Thread(target=lambda i=i: r.append(b.order('Do', str(i))['did'][1] == str(i))).start() for i in range(20)]; until(lambda: len(r) == 20); check('twenty at once: each gets its own answer', r, [True] * 20)
n = len(LINES[0].orders()); t0 = time.monotonic(); b.late = t0 + .15; stop = [0]; threading.Thread(target=lambda: [LINES[0].said('Rang', 'ss', 'moved', '{0a1b2c3d-4e5f-6071-8293-a4b5c6d7e8f9}') or time.sleep(.01) for _ in range(60) if not stop[0]], daemon=True).start()
until(lambda: len(LINES[0].orders()) > n); r = LINES[0].orders()[n]; stop[0] = 1; check('a desk on which something is always moving: the question is answered in time all the same, with nothing to do', (r[3], .1 < r[0] - t0 < .5), ([], True)); check('the number of a window, and its name in KWin', K.IDS.get(0x0a1b2c3d4e5f), '{0a1b2c3d-4e5f-6071-8293-a4b5c6d7e8f9}')
until(lambda: len(LINES[0].heard()) > 9); r = LINES[0].heard(); check('what KWin only tells is answered as well: the bus keeps every call that waits for an answer, and in the end takes no more', (len(r) > 9, len(set(r)) == len(r)), (True, True))
rung = []; b.rings.append(lambda what, h: rung.append(what)); G.BELL[0] = None; b = desk(deaf=True); n = len(LINES); threading.Thread(target=lambda: (until(lambda: len(LINES) > n), kwin(LINES[n])), daemon=True).start(); t0 = time.monotonic(); r = K.order('Look', secs=.3)
check('a script that hears nothing any more: a new one is asked', (r, G.BELL[0] is not b, not until(b.is_alive, .05), time.monotonic() - t0 < 2), (DESK_, True, True, True))
LINES[-1].said('Rang', 'ss', 'came', '{0a1b2c3d-4e5f-6071-8293-a4b5c6d7e8f9}'); check('and whoever has listened to the old one hears the new one', until(lambda: 'came' in rung), True)
G.BELL[0] = None; b = desk(deaf=True); n = len(LINES)
try: r = K.order('Do', 'x', 'back', [], secs=.3)
except TimeoutError: r = 'no answer'
check('an order that nobody has answered is not given twice: it may only have been carried out late, and a window that was made as before would be made small', (r, len(LINES)), ('no answer', n))

# ---- a sheet of LibreOffice says that it has 2^31 - 1 cells, and makes an object of each for whoever asks for all of them: until the computer has no memory left
real_, asked_ = S.ask, []
def sheet(qs, secs=1.0):
    def one(q):
        e, what, a = q[:2], q[3], q[5]; asked_.append(what); cell = e[1].split('/')[2:]
        if what == 'GetAccessibleAt': return [(e[0], f'/cell/{a[0]}/{a[1]}')]
        if what == 'GetChildren': return [[(e[0], f'/entry/{i}') for i in range(3)]] if e[1] == '/list' else []
        return {'ChildCount': [3 if e[1] == '/list' else 2147483647], 'Name': [('ABCDEFGHIJKLMNOPQRSTUVWXYZ'[int(cell[1])] if len(cell) > 1 and int(cell[1]) < 26 else 'AB') + str(int(cell[0]) + 1) if cell else '']}.get(a[1], [])
    return [one(q) for q in qs]
S.ask = sheet; e = (':1.7', '/table'); r = [S.named_in(e, want=x) for x in ('B60', 'ab1500', 'Total', 'A0')], S.all_in(e); S.ask = real_
check('a spreadsheet: only the cell that is wanted is asked for, by its row and column, and never all of them', (r, asked_.count('GetChildren')), (([[((':1.7', '/cell/59/1'), 'B60')], [((':1.7', '/cell/1499/27'), 'AB1500')], [], []], []), 0))
S.ask = sheet; r = S.all_in((':1.7', '/list')); S.ask = real_; check('.. and a list of a few is asked for all it has', len(r), 3)
# ---- after a change of its size the inner pane of LibreOffice forgets the menu bar, and what it paints itself is told too high. The fields in its bars are GTK's own and told right: they were moved down with the rest, and a click on the field for the cell went beside it
LAID = {'/holder': (39, 64, 1016, ['/pane']), '/pane': (46, 39, 1016, ['/bar']), '/bar': (63, 142, 39, ['/field', '/tool']), '/tool': (43, 144, 34, []), '/field': (61, 169, 34, [])}
def office(qs, secs=1.0):
    def one(q):
        role, y, h, kids = LAID[q[1]]; what = q[5][1] if q[3] == 'Get' else q[3]
        return {'GetRole': [role], 'GetState': [[1 << S.SHOWING | 1 << S.VISIBLE | 1 << S.SENSITIVE, 0]], 'Name': [''], 'GetInterfaces': [[]], 'ChildCount': [len(kids)], 'GetExtents': [(70, y, 900, h)], 'GetChildren': [[(':1.5', k) for k in kids]], 'GetAttributes': [{'toolkit': 'gtk'} if q[1] == '/field' else {}]}.get(what)
    return [one(q) for q in qs]
kept = S.gtk4, S.of_qt, S.kit; S.gtk4 = S.of_qt = lambda e: False; S.ask = office; its_ = [(':1.5', x) for x in ('/holder', '/pane', '/bar', '/tool', '/field')]
r = [S.look([e], b=types.SimpleNamespace(ask=office))[0][0]['bounds']['y'] for e in its_][2:], [S.box(e)[1] for e in its_[2:]], [S.aside(e, (0, 0)) for e in its_[2:]]; S.gtk4, S.of_qt, S.kit = kept; S.ask = real_; S.ASTRAY.clear(); S.ALONE.clear()
check('what LibreOffice paints itself is told too high for a while, the fields that it has from GTK are not', r, ([167, 169, 169], [167, 169, 169], [(0, 25), (0, 25), (0, 0)]))

# ---- GTK 4 also names what a list has put aside for later: its parent does not count it among its children
kin = {'/row/1': ('/table', 0), '/row/2': ('/table', 1), '/aside': ('/table', 2), '/hidden': ('/table', 1), '/word': ('/aside', 0), '/top': ('/table', None)}; kids = {'/table': ['/row/1', '/row/2']}
def tree_(qs, secs=1.0):
    def one(q):
        path, what, a = q[1], q[3], q[5]
        if what == 'GetIndexInParent': i = kin[path][1]; return None if i is None else [i]
        if what == 'GetChildAtIndex': its = kids.get(path, []); return [(':1.7', its[a[0]])] if a[0] < len(its) else None
        return [(':1.7', kin[path][0])]
    return [one(q) for q in qs]
S.ask = tree_; r = [S.ghost((':1.7', x)) for x in ('/row/1', '/row/2', '/aside', '/hidden', '/word', '/top')]; S.ask = real_
check('what lies unseen over the entry that is shown is no proof that something covers it', r, [False, False, True, True, True, False])

# ---- a desktop that answers too late does all the same what it was told: no key stays down, and the person's clipboard is left as it is
sent_, had = [], (G.ask, S.kept, S.lay, S.learn, S.layout)
def late(word, sig='', *v, secs=3.0): sent_.append(json.loads(v[0])); raise TimeoutError
G.ask = late
try: G.send([('key', 37, 1), ('key', 54, 1), ('key', 54, 0), ('move', 5, 5)]); r = 'nothing'
except TimeoutError: r = 'told'
check('what was pressed is let go of, and the fault is told', (r, sent_[1:]), ('told', [[['key', 37, 0]]]))
G.ask, S.kept, S.learn, S.layout = lambda *a, **k: False, lambda: None, lambda: None, lambda ch, plain=False: None; laid = []; S.lay = laid.append
S.SENT[0] = 0; way_ = []; key_ = lambda ch, plain=False: None if ch > '~' else (9, False, False); G.BY_KEYS, S.layout, G.ask = lambda t, *a: way_.append(('keys', t)), key_, lambda word, sig, t, **k: way_.append((word, t)) or True
for t_, gap_ in (('Zoe is here', 0), ('Zo\u00eb \u4f60\u597d\tok\n\u20ac 5', 0), ('a\u20ac', .01), ('\u4f60' * 301, 0)): way_.append('|'); G.write(t_, gap_, lambda n: None, lambda: None)
check('and that counts as done from here: a text was taken for a key of the person, and what stood behind it was not typed', time.monotonic() - S.SENT[0] < 1, True)
check('a line with signs that lie on no key is handed over as one, only its end and a tab are keys, and never more at once than a program can take', way_, ['|', ('keys', 'Zoe is here'), '|', ('Text', 'Zo\u00eb \u4f60\u597d'), ('keys', '\t'), ('Text', 'ok'), ('keys', '\n'), ('Text', '\u20ac 5'), '|', ('keys', 'a'), ('Text', '\u20ac'), '|', ('Text', '\u4f60' * 300), ('Text', '\u4f60')])
said_, had_ = [True, False], (S.kept, S.lay, G.send); S.kept, G.send, G.ask = lambda: {'x': b''}, lambda ev: None, lambda word, *a, **k: said_.pop(0); laid_ = []; S.lay = laid_.append; G.write('\u4f60' * 301, 0, lambda n: None, lambda: None); S.kept, S.lay, G.send = had_
check('of a long one only what a program has not taken is pasted', (laid_[0] == {**S.as_text('\u4f60'), **S.SECRETLY}, laid_[1:]), (True, [{'x': b''}]))
G.ask, S.layout = lambda *a, **k: False, lambda ch, plain=False: None
try: G.write('\u20ac', 0, lambda n: None, lambda: False); r = 'nothing'
except OSError as e: r = str(e)
G.ask, S.kept, S.lay, S.learn, S.layout = had; had = G.ask, G.now; G.ask = lambda word, *a, **k: sent_.append(json.loads(a[1]))
def from_(x, y): sent_.clear(); S.SENT[0] = 0.0; G.now = lambda fresh=False: {'pointer': [x, y], 'screens': [[0, 0, 1280, 800]]}; G.send([('move', 846, 173), ('button', 'left', True)] if x < 1 else [('move', 846, 173)]); return [tuple(e[1:]) for e in sent_[0] if e[0] == 'move']
under_ = G.under; G.under = lambda x, y: 0; check("who leaves GNOME's hot corner at a slant opens the overview: sideways first, and straight from everywhere else", [from_(0, 0), from_(0, 20), from_(20, 0), from_(640, 0), from_(0, 400), from_(20, 80), from_(5, 5)], [[(846, 0), (846, 173)], [(846, 20), (846, 173)], [(846, 0), (846, 173)], *[[(846, 173)]] * 4]); G.under = under_; G.ask, G.now = had
check('signs that can only be pasted, while what lies on the clipboard cannot be kept: they are not, and that is told', ('cannot be kept' in r, laid), (True, []))

# ---- what does not come about leaves nothing behind: no thread, no line, no open file
def breaks(*a, **k): raise OSError('no answer')
def left(): return sum(t.name in ('way', 'bell') for t in threading.enumerate()), len(os.listdir('/proc/self/fd'))
def tried(f):
    try: f()
    except OSError: return True
b = K.keeper(); was = K.WAY[0], K.Hands, b.w, b.has, dict(b.offers); time.sleep(.1); n = left(); K.WAY[0] = None; K.Hands = breaks; r = [tried(K.way)]; K.WAY[0], K.Hands = was[:2]
b.w, b.has, b.offers = types.SimpleNamespace(call=breaks), False, {b.now: ['text/plain']}; r += [tried(lambda: b.fetch('text/plain'))]; b.w, b.has, b.offers = was[2:]
ses = S.session; S.session = lambda: types.SimpleNamespace(ask=breaks); r += [tried(K.Desk)]; S.session = ses
until(lambda: left()[0] <= n[0]); lines.pop().close(); check('hands that KWin refuses, a clipboard and a script that fail: nothing of them stays', (r, left()), ([True] * 3, n))

# ---- has a program taken the mouse? KWin does not say so: a picture with the pointer and one without
import numpy as np
real_ = K.shot, G.pointer; shows, stirs, n = [True], [False], [0]
def shot_(h, box, pointer=False):
    n[0] += 1; p = np.full((48, 48, 4), 40 * n[0] % 250 if stirs[0] else 90, np.uint8)
    if pointer and shows[0]: p[16:32, 16:26] = 255
    return p
def asked_(shown, moving=False): shows[0], stirs[0], K.SIGN[0] = shown, moving, -9.0; return K.loose()
K.shot, G.pointer = shot_, lambda: (100, 100); r = [asked_(True), asked_(False), asked_(True, True), asked_(True), asked_(False, True)]; n[0] = 0; r += [K.loose(), n[0]]; K.shot, G.pointer = real_
check('the pointer is to be seen, a program has hidden it, or everything moves there: then what was known before still holds. And it is not asked for every picture', r, [True, False, False, True, True, True, 0])
real_ = G.now; r = []
for s_ in (24, 1, 0, -1, None): G.now = lambda: {'sign': s_}; r.append(G.cursor())
check('GNOME tells how large the picture of the pointer is: none, or one of a single point, is a hidden one', r, ['', 'none', 'none', '', ''])
its_ = G.win; G.win = lambda h: types.SimpleNamespace(x=100, y=100, w=800, t=637, box=(100, 100, 800, 637)); r = []
for in_ in ([100, 137, 800, 600], [74, 74, 852, 689], None): G.now = lambda: {'all_': {5: {'in': in_}}}; r.append(G.core(5))
G.win, G.now = its_, real_; check('the inside of a window: without its title, not with its own shadow, and all of it where nothing is told', r, [(100, 137, 800, 600), (100, 100, 800, 637), (100, 100, 800, 637)])

check('a window is put where its frame is to be seen, whichever point its program means', [S.meant_at(g, (95, 31, 210, 234), (100, 60, 200, 200)) for g in (1, 10, 9, 5)], [(95, 31), (100, 60), (105, 65), (100, 48)])
# ---- all of it together: what pc_linux says from then on
os.environ['XDG_DATA_HOME'] = D; os.environ['KDE_SESSION_VERSION'] = '6'; its, G.BELL[0] = S.method, None; threading.Thread(target=lambda n=len(LINES): (until(lambda: len(LINES) > n), kwin(LINES[n])), daemon=True).start(); K.take_over()
check('KDE takes over: the screen, the pointer and the file by which KWin lets pc in', (S.screen(), S.pointer(), 'org_kde_kwin_fake_input' in next(pathlib.Path(D, 'applications').glob('agent-computer-*.desktop')).read_text()), ((0, 0, 1280, 800), (5, 6), True)); check('an input method is switched off as on X11: KWin does not say that there is one', S.method is its, True)
h = K.way().hands; h.busy, h.last = True, time.monotonic() - 9; h.began = h.last; r = S.idle(); h.busy = False; check('somebody who goes on moving the mouse is at it, though KWin has only said that they have begun', (r < .1, 8 < S.idle() < 10), (True, True))
h.rests(0, b'', None); h.rests(1, b'', None); time.sleep(.2); r = S.idle(); h.rests(0, b'', None); check('one key counts from its beginning, however late a KWin that is drawing says that nothing follows', (.19 < r < .4, .19 < S.idle() < .4), (True, True))
def rings(*told):  # what the desktop tells look by look: (how long ago something was sent, how long ago somebody has done something, where the pointer is)
    its, out = list(told), []; now_, sent_ = G.now, S.SENT[0]
    def now(fresh=False): a, b, x = its.pop(0); a is not None and S.SENT.__setitem__(0, time.monotonic() - a); return {'idle': 1000 * b, 'pointer': [x, 0]}
    G.now = now; G.by_hand(out.append, lambda: bool(its)).join(5); G.now = now_; S.SENT[0] = sent_; return out
check('the echo of what was sent from here is no person, also when the desktop was busy and gets to it late', (rings((9, 9, 0), (.4, 9, 0), (None, .1, 0), (None, .25, 0)), rings((9, 9, 0), (.01, .005, 0), (None, .15, 0))), ([], []))
check('.. but what comes after that is one: a key, and a mouse that is moved', (rings((9, 9, 0), (.01, .005, 0), (None, .15, 0), (None, .01, 0)), rings((9, 9, 0), (None, .01, 90), (None, .01, 150))), ([100], [90, 60]))
kept = S.ask, S.for_name; S.ask = lambda its, secs=1: [[True] if i[3] == 'SetTextContents' else None for i in its]; S.for_name = lambda: ('a', '/1'); check("a whole path is not set in the field for a name of GNOME's own window. A plain name is, and a path elsewhere", (S.act(('a', '/1'), 'set', '/tmp/new.txt'), S.act(('a', '/1'), 'set', 'new.txt'), S.act(('a', '/2'), 'set', '/tmp/new.txt')), (False, True, True)); S.ask, S.for_name = kept
kept = S.ask, S.of_qt; S.of_qt = lambda e: e[1] == 'Kate'; UP = {'picture': ('', 'button'), 'button': ('', 'tool'), 'tool': (' Open a file ', 'bar'), 'spray': ('None', 'window'), 'bar': ('all the tools', 'window'), 'window': ('', None), 'new': ('Create a new sheet', 'tool')}; S.ask = lambda its, secs=1: [[UP[i[1]][0]] if i[5][1] == 'Description' else [('a', UP[i[1]][1] or S.NONE)] for i in its]
check('what a control explains of itself, or the tool around it', [S.explains(('a', x)) for x in ('new', 'picture', 'button', 'bar', 'window', 'Kate', 'spray')], ['Create a new sheet', 'Open a file', 'Open a file', 'all the tools', '', '', '']); S.ask, S.of_qt = kept
w = K.way(); K.WAY[0] = None; w2 = K.way(); w.k.shutdown(socket.SHUT_RDWR); until(lambda: not w.is_alive()); check('an old line that ends takes only itself away', K.WAY[0] is w2, True)
print('all right' if not bad else f'{bad} wrong'); sys.stdout.flush(); os._exit(bool(bad))
