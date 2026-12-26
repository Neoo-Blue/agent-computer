"""KDE Plasma on Wayland: the two languages pc_kde.py speaks with KWin, tried on stand-ins. Wayland's own, for mouse, keys and the clipboard, and the orders that a script inside KWin comes to fetch. Runs on Linux, on any desktop and on none"""
import json, os, pathlib, queue, socket, struct, sys, tempfile, threading, time, types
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

# ---- all of it together: what pc_linux says from then on
os.environ['XDG_DATA_HOME'] = D; os.environ['KDE_SESSION_VERSION'] = '6'; its, G.BELL[0] = S.method, None; threading.Thread(target=lambda n=len(LINES): (until(lambda: len(LINES) > n), kwin(LINES[n])), daemon=True).start(); K.take_over()
check('KDE takes over: the screen, the pointer and the file by which KWin lets pc in', (S.screen(), S.pointer(), 'org_kde_kwin_fake_input' in next(pathlib.Path(D, 'applications').glob('agent-computer-*.desktop')).read_text()), ((0, 0, 1280, 800), (5, 6), True)); check('an input method is switched off as on X11: KWin does not say that there is one', S.method is its, True)
h = K.way().hands; h.busy, h.last = True, time.monotonic() - 9; r = S.idle(); h.busy = False; check('somebody who goes on moving the mouse is at it, though KWin has only said that they have begun', (r < .1, 8 < S.idle() < 10), (True, True))
w = K.way(); K.WAY[0] = None; w2 = K.way(); w.k.shutdown(socket.SHUT_RDWR); until(lambda: not w.is_alive()); check('an old line that ends takes only itself away', K.WAY[0] is w2, True)
print('all right' if not bad else f'{bad} wrong'); sys.stdout.flush(); os._exit(bool(bad))
