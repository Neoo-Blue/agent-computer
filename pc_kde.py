"""KDE Plasma on Wayland. What pc_gnome.py asks its extension for is answered here in KDE's own ways, and all that stands on those answers stays as it is there:
  windows      a small script inside KWin tells of every change and takes orders. KWin gets it when pc starts, and nobody has to sign out for it
  mouse, keys  KWin's door for programs that work for the person (org_kde_kwin_fake_input)
  pictures     org.kde.KWin.ScreenShot2
  clipboard    the way clipboard managers have (ext_data_control)
KWin opens the second and the third only to a program whose .desktop file asks for them. pc writes one for its own Python, and KDE takes notice of it within a second."""
import array, collections, ctypes as C, itertools, json, os, pathlib, select, socket, struct, subprocess, sys, threading, time, zlib
import pc_linux as S
import pc_gnome as G

KWIN = 'org.kde.KWin'; DESK = 'org.agentcomputer.Desk'; SHOTS = 'org.kde.KWin.ScreenShot2'; RUN = pathlib.Path(os.environ.get('XDG_RUNTIME_DIR') or f'/run/user/{os.getuid()}')
SCRIPT = r'''// The part of the pc command that lives in KWin while pc runs: https://github.com/Neoo-Blue/agent-computer
const box = r => [r.x, r.y, r.width, r.height].map(Math.round), id = w => '' + w.internalId, MENU = [6, 9, 10, 13];
let heard = Date.now();  // pc speaks every 20 seconds at least. When it has gone nothing is said any more
const tell = (word, ...more) => { if (Date.now() - heard < 60000) callDBus('NAME', '/pc', 'org.agentcomputer.Desk', word, ...more); };
const kind = w => w.desktopWindow ? 1 : w.dock ? 2 : w.tooltip ? 11 : w.notification || w.criticalNotification || w.onScreenDisplay ? 14 : w.splash ? 8 : w.dropdownMenu ? 9 : w.popupMenu ? 10 : w.comboBox ? 13 : w.menu ? 6 : w.toolbar ? 5 : w.utility ? 7 : w.modal ? 4 : w.dialog ? 3 : w.popupWindow ? 9 : 0;
const win = w => { const up = w.transientFor; return {id: id(w), pid: w.pid, title: w.caption, cls: '' + (w.resourceClass || w.resourceName), app: w.desktopFileName || null, kind: kind(w), box: box(w.frameGeometry), in: box(w.clientGeometry), all: box(w.bufferGeometry), small: w.minimized, big: w.fullScreen || w.maximizeMode === 3, fixed: !w.resizeable, up: up ? id(up) : '', here: w.onAllDesktops || w.desktops.includes(workspace.currentDesktop), modal: w.modal}; };
function act(word, which, how, n) {
    if (word === 'Look') { const f = workspace.activeWindow, s = workspace.virtualScreenSize, p = workspace.cursorPos; return {size: [s.width, s.height], screens: workspace.screens.map(o => box(o.geometry)), rooms: workspace.screens.map(o => box(workspace.clientArea(KWin.MaximizeArea, o, workspace.currentDesktop))), pointer: [Math.round(p.x), Math.round(p.y)], front: f ? id(f) : '', windows: [...workspace.stackingOrder].reverse().filter(w => !w.deleted).map(win)}; }
    const w = workspace.stackingOrder.find(x => id(x) === which); if (!w) return false;
    if (how === 'front') { if (w.minimized) w.minimized = false; workspace.activeWindow = w; workspace.raiseWindow(w); } else if (how === 'shut') w.closeWindow(); else if (how === 'small') w.minimized = true; else if (how === 'big') w.setMaximize(true, true);
    else if (how === 'back') { if (w.minimized) w.minimized = false; else if (w.fullScreen) w.fullScreen = false; else w.setMaximize(false, false); }
    else if (how === 'place') { if (w.fullScreen) w.fullScreen = false; if (w.maximizeMode) w.setMaximize(false, false); w.frameGeometry = {x: n[0], y: n[1], width: n[2], height: n[3]}; } else return false;
    return true;
}
function next(said) { callDBus('NAME', '/pc', 'org.agentcomputer.Desk', 'Next', JSON.stringify(said), orders => { heard = Date.now(); next(JSON.parse(orders).map(([n, ...o]) => { try { return [n, act(...o)]; } catch (e) { return [n, null, '' + e]; } })); }); }
const follow = w => { for (const [s, k] of [['captionChanged', 'name'], ['windowClassChanged', 'name'], ['desktopFileNameChanged', 'name'], ['frameGeometryChanged', 'moved'], ['stackingOrderChanged', 'moved'], ['minimizedChanged', 'state']]) if (w[s]) w[s].connect(() => tell('Rang', k, id(w))); };
workspace.windowAdded.connect(w => { follow(w); tell('Rang', MENU.includes(kind(w)) ? 'menu' : 'came', id(w)); }); workspace.windowRemoved.connect(w => tell('Rang', 'gone', id(w)));
workspace.windowActivated.connect(w => tell('Rang', 'front', w ? id(w) : '')); workspace.currentDesktopChanged.connect(() => tell('Rang', 'moved', ''));
for (const w of workspace.stackingOrder) follow(w);
next([]);
'''
IDS = {}  # the number of a window here -> its name in KWin
def number_of(k):
    if not k: return 0
    n = int(k.strip('{}').replace('-', '')[:12], 16); IDS[n] = k; return n
def letter(kind, n, fields, sig='', body=b''):  # one message for the bus: 1 a question, 2 an answer
    b = S.pack('yyyyuua(yv)', (108, kind, 0, 1, len(body), n, [*fields, *([(8, ('g', sig))] if sig else [])])); return b + bytes(-len(b) % 8) + body
class Desk(G.Bell):  # the bell of pc_gnome, rung by the script in KWin, and the way to give that its orders: they are the answers to its question what to do next
    def __init__(s):
        s.orders, s.waits, s.free, s.n, s.lock, s.up = [], {}, None, 0, threading.Lock(), threading.Event(); threading.Thread.__init__(s, name='bell', daemon=True); s.rings, s.open = G.RINGS, {}; s.tick = s.board = 0
        s.b = S.Bus(os.environ.get('DBUS_SESSION_BUS_ADDRESS') or f'unix:path={RUN}/bus'); s.late = time.monotonic() + 15; s.start(); ask_ = lambda path, iface, *c: S.session().ask([(KWIN, path, iface, *c)], 3)[0]
        try: s.move_in(ask_)
        except OSError: s.b.k.shutdown(socket.SHUT_RDWR); raise  # its line and its thread go with it
    def move_in(s, ask_):
        for f in RUN.glob('pc-kwin-*.js'):  # what a pc has left there that is not running any more
            if not S.alive(int(f.stem.split('-')[2])): ask_('/Scripting', 'org.kde.kwin.Scripting', 'unloadScript', 's', (f.stem,)); f.unlink(missing_ok=True)
        f = RUN / f'pc-kwin-{os.getpid()}.js'; f.write_text(SCRIPT.replace('NAME', s.b.name)); ask_('/Scripting', 'org.kde.kwin.Scripting', 'unloadScript', 's', (f.stem,)); r = ask_('/Scripting', 'org.kde.kwin.Scripting', 'loadScript', 'ss', (str(f), f.stem))
        if r and r[0] >= 0: ask_('/Scripting', 'org.kde.kwin.Scripting', 'start', '', ())  # all that are not running yet. By its number it would not do: KWin takes how many there are, and once one has gone two have the same
        if not s.up.wait(5): raise OSError('KWin does not run the script that pc has given to it')
    def run(s):
        try:
            while True:
                if time.monotonic() > s.late: s.hand(True)  # KWin waits 25 seconds for an answer, however much it has to tell meanwhile: so its question gets one before, with nothing to do
                try: kind, _, _, word, who, k, body = s.b.next(s.late)
                except TimeoutError: continue
                if kind != 1: continue
                if word == 'Next':
                    for n, r, *no in json.loads(S.unpack(k, body)[0]):
                        if w := s.waits.pop(n, None): w(r, no)
                    with s.lock: s.free, s.late = (who, s.b.this), time.monotonic() + 15
                    s.up.set(); s.hand(); continue
                if word == 'Rang': what, w = S.unpack(k, body); s.rang(what, number_of(w))
                with s.lock: s.say(who, s.b.this)  # each of these calls waits for an answer too. The bus keeps those that got none, goes through all of them every time, and at 50000 it takes no more
        except (OSError, EOFError):
            if G.BELL[0] is s: G.BELL[0] = None
    def say(s, who, n, sig='', body=b''): s.b.n += 1; s.b.k.sendall(letter(2, s.b.n, [(5, ('u', n)), (6, ('s', who))], sig, body))
    def hand(s, even=False):
        with s.lock:
            if even: s.late = time.monotonic() + 15
            if not s.free or not (s.orders or even): return
            (who, n), s.free, its, s.orders = s.free, None, s.orders, []; s.say(who, n, 's', S.pack('s', (json.dumps(its),)))
    def order(s, *o, secs=3.0):
        got, e = [], threading.Event()
        with s.lock: s.n += 1; n = s.n; s.waits[n] = lambda *r: (got.append(r), e.set()); s.orders.append([n, *o])
        s.hand()
        if not e.wait(secs):  # that script hears nothing any more. The next question goes to a new one
            if G.BELL[0] is s: G.BELL[0] = None
            s.waits.pop(n, None); s.b.k.shutdown(socket.SHUT_RDWR); raise TimeoutError
        if got[0][1]: raise OSError(got[0][1][0])
        return got[0][0]

# ---- Wayland itself: the line that every program of the desktop has
class Way(threading.Thread):
    def __init__(s):
        super().__init__(name='way', daemon=True); p = os.environ.get('WAYLAND_DISPLAY') or 'wayland-0'; s.k = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM); s.k.connect(p if p[0] == '/' else str(RUN / p)); s.n, s.old, s.on, s.has, s.lock, s.no = 1, [], {1: s.own}, {}, threading.RLock(), None
        s.registry = s.call(1, 1, 'n', on=s.offered); s.start()
        try: s.sync()
        except OSError: s.end(); raise
    def own(s, op, body, fds):  # of the display: 0 an error, 1 a number that is free again
        if op == 0: s.no = body[12:].rstrip(b'\0').decode('utf-8', 'replace')
        else: n = struct.unpack('<I', body)[0]; s.on.pop(n, None); s.old.append(n)
    def offered(s, op, body, fds):
        if op == 0: n, l = struct.unpack_from('<II', body); s.has[body[8:7 + l].decode()] = n, struct.unpack_from('<I', body, 8 + l + -l % 4)[0]
    def call(s, o, op, sig='', *a, on=None):  # a request. n: a new object, whose number comes back; what it tells goes to ON
        a = list(a); fds, new, body = [], None, b''
        with s.lock:
            for k in sig:
                if k == 'n':
                    if s.old: new = s.old.pop()
                    else: s.n += 1; new = s.n
                    s.on[new] = on; body += struct.pack('<I', new)
                elif k == 'h': fds.append(a.pop(0))
                elif k == 's': d = a.pop(0).encode() + b'\0'; body += struct.pack('<I', len(d)) + d + bytes(-len(d) % 4)
                else: v = a.pop(0); body += struct.pack('<i', round(v * 256)) if k == 'f' else struct.pack('<I', v)
            s.k.sendmsg([struct.pack('<II', o, len(body) + 8 << 16 | op) + body], [(socket.SOL_SOCKET, socket.SCM_RIGHTS, array.array('i', fds))] if fds else [])
        return new
    def bind(s, name, most, on=None):  # (the object, its version), or None when this desktop has no such thing for us
        if name not in s.has: return None
        n, v = s.has[name]; v = min(v, most); return s.call(s.registry, 0, 'usun', n, name, v, on=on), v
    def sync(s, secs=3.0):  # everything that was said so far has been done
        e = threading.Event(); s.call(1, 0, 'n', on=lambda *_: e.set())
        if not e.wait(secs) or s.no: raise OSError(f'the desktop does not take it: {s.no or "no answer"}')
    def end(s):  # its thread as well: that sits there until something comes
        try: s.k.shutdown(socket.SHUT_RDWR)
        except OSError: pass  # KWin was quicker
        s.k.close()
    def run(s):
        b, fds = b'', collections.deque()
        while True:
            while len(b) < 8 or len(b) < struct.unpack_from('<I', b, 4)[0] >> 16:
                try: d, more, _, _ = s.k.recvmsg(1 << 16, socket.CMSG_SPACE(28 * 4))
                except OSError: d = b''
                if not d:
                    if WAY[0] is s: WAY[0] = None
                    return
                b += d
                for _, _, c in more: x = array.array('i'); x.frombytes(c[:len(c) // 4 * 4]); fds.extend(x)
            o, w = struct.unpack_from('<II', b); body, b = b[8:w >> 16], b[w >> 16:]
            if f := s.on.get(o):
                try: f(w & 65535, body, fds)
                except Exception: pass  # one that listens must not make it deaf
WAY = [None]
def way():
    with S.ONCE:
        if not WAY[0]:
            w = Way()
            try: Hands(w)
            except OSError: w.end(); raise
            WAY[0] = w
        return WAY[0]
class Hands:  # mouse, keys, and what the person does with them
    def __init__(s, w):
        w.hands = s; s.w, s.states, s.map, s.last, s.busy = w, {}, None, time.monotonic(), False; s.began = s.last; s.seat = w.bind('wl_seat', 5)[0]; s.keys = w.call(s.seat, 1, 'n', on=s.keyed); s.fake = w.bind('org_kde_kwin_fake_input', 6)
        if s.fake: w.call(s.fake[0], 0, 'ss', 'pc', 'uses this computer for the person')
        if k := w.bind('org_kde_kwin_keystate', 5, lambda op, b, f: s.states.__setitem__(*struct.unpack('<II', b))): w.call(k[0], 0); s.states_ = k[0]
        if i := w.bind('ext_idle_notifier_v1', 2): s.busy = True; w.call(i[0], 2 if i[1] > 1 else 1, 'nuu', 50, s.seat, on=s.rests)
        w.sync()
    def rests(s, op, body, fds):  # 0: nothing for 50 ms, 1: something again. As long as it goes on there is no word of it
        now = time.monotonic(); s.busy = op == 1
        if s.busy: s.began = now
        s.last = s.began if now - s.began < .5 else now - .05  # a KWin that is drawing tells of the end late: what was short counts from its beginning
    def keyed(s, op, body, fds):  # 0: the keyboard as it is now, with every sign on it
        if op: return
        f = fds.popleft(); n = struct.unpack('<II', body)[1]
        with os.fdopen(f, 'rb') as q:
            import mmap
            with mmap.mmap(q.fileno(), n, mmap.MAP_PRIVATE, mmap.PROT_READ) as m: s.map = m[:n]
    def send(s, its):
        if not s.fake: raise OSError('KWin does not take mouse and keys from pc')
        o, w = s.fake[0], s.w
        with w.lock:
            for k, a, b in its:
                if k == 'move': w.call(o, 9, 'ff', a, b)
                elif k == 'by': w.call(o, 1, 'ff', a, b)
                elif k == 'button': w.call(o, 2, 'uu', {1: 0x110, 2: 0x112, 3: 0x111}[a], b)
                elif k == 'key': w.call(o, 10, 'uu', a - 8, b)
                elif k == 'sign': w.call(o, 12, 'uu', a, 1); w.call(o, 12, 'uu', a, 0)
                elif k == 'wheel':
                    for n, axis, sign in ((a, 1, 1), (b, 0, -1)): [w.call(o, 3, 'uf', axis, sign * (10 if n > 0 else -10)) for _ in range(abs(n))]  # programs take 10 for one click of the wheel
        w.sync()
class Board:  # the clipboard. The same words as those of the keeper in pc_linux, which holds what we put there
    def __init__(s, w):
        s.w, s.things, s.has, s.taken, s.offers, s.now, s.mine = w, {}, False, {}, {}, 0, 0; m = w.bind('ext_data_control_manager_v1', 1) or w.bind('zwlr_data_control_manager_v1', 1)
        if not m: raise OSError('this desktop lets no program at its clipboard')
        s.made = m[0]; s.dev = w.call(s.made, 1, 'nu', w.hands.seat, on=s.told); w.sync()
    def told(s, op, body, fds):  # 0: something new is being offered, 1: it is what lies there now
        if op > 1: return
        n = struct.unpack('<I', body)[0]
        if op == 0: k = s.offers[n] = []; s.w.on[n] = lambda op, b, f: op == 0 and k.append(b[4:].rstrip(b'\0').decode('utf-8', 'replace')); return
        old, s.now = s.now, n
        for x in [x for x in s.offers if x != n]: s.offers.pop(x); s.w.on.pop(x, None); s.w.call(x, 1)
        if G.BELL[0]: G.BELL[0].board += 1
    def kinds(s): return list(s.offers.get(s.now, ()))
    def fetch(s, name, secs=1.0):
        if s.has: return s.things.get(name)
        if name not in s.kinds(): return None
        r, w = os.pipe(); out, end = [], time.monotonic() + secs
        try:
            try: s.w.call(s.now, 0, 'sh', name, w)
            finally: os.close(w)
            while select.select([r], [], [], max(0, end - time.monotonic()))[0]:
                if not (d := os.read(r, 1 << 16)): return b''.join(out)
                out.append(d)
            return None
        finally: os.close(r)
    def lay(s, things):
        s.things, s.taken = things, {}; me = []
        def on(op, body, fds):  # 0: somebody wants it, 1: something else lies there now. KDE's list of what was copied asks only whether it is a secret
            if op == 0: k = body[4:].rstrip(b'\0').decode(); f = fds.popleft(); s.taken[0] = s.taken.get(0, 0) + (k not in S.SECRETLY); threading.Thread(target=give, args=(f, things.get(k, b'')), daemon=True).start()
            elif me: n = me.pop(); s.has = s.has and n != s.mine; s.w.call(n, 1)  # KWin says so twice when the clipboard is emptied
        def give(f, b):
            try:
                with os.fdopen(f, 'wb') as q: q.write(b)
            except OSError: pass
        with s.w.lock: s.mine = n = s.w.call(s.made, 0, 'n', on=on); me.append(n); s.has = True; [s.w.call(n, 0, 's', k) for k in things]; s.w.call(s.dev, 0, 'u', n)
        s.w.sync(); return True
def keeper():
    with S.ONCE:
        if not S.KEEPER[0] or S.KEEPER[0].w is not way(): S.KEEPER[0] = Board(way())  # KWin may have cut the line meanwhile
        return S.KEEPER[0]
def kinds(): return keeper().kinds()
def fetch(name, secs=1.0): return keeper().fetch(name, secs)
def clear(): k = keeper(); k.has = False; k.w.call(k.dev, 0, 'u', 0); k.w.sync(); return True
def leave(): S.leave_with(__file__)

# ---- what pc_gnome asks
LAYOUT = [0, 0.0]
def grab_(code, mods):  # does the desktop keep this key? Its list is in the numbers of Qt
    sym = next((k for k, v in S.KEYS.items() if any(c == code and not (s or g) for c, s, g in v)), 0); q = QT.get(sym) or (0x01000030 + sym - 0xffbe if 0xffbe <= sym <= 0xffe0 else ord(chr(sym).upper()) if 0x20 <= sym < 0x7f else 0)
    if not q: return 0
    r = S.session().ask([('org.kde.kglobalaccel', '/kglobalaccel', 'org.kde.KGlobalAccel', 'getGlobalShortcutsByKey', 'i', (q | sum(v for k, v in {1: 1 << 25, 4: 1 << 26, 8: 1 << 27, 64: 1 << 28}.items() if mods & k),))], 1)[0]; return len(r[0]) if r else 0
QT = {0xff1b: 0x01000000, 0xff09: 0x01000001, 0xff08: 0x01000003, 0xff0d: 0x01000004, 0xff63: 0x01000006, 0xffff: 0x01000007, 0xff61: 0x01000009, 0xff50: 0x01000010, 0xff57: 0x01000011, 0xff51: 0x01000012, 0xff52: 0x01000013, 0xff53: 0x01000014, 0xff54: 0x01000015, 0xff55: 0x01000016, 0xff56: 0x01000017}
def order(*o, secs):
    try: return G.bell().order(*o, secs=secs)
    except TimeoutError:
        if o[0] != 'Look': raise  # it may have been carried out all the same, only late: 'back' twice makes a window small again
        return G.bell().order(*o, secs=secs)
def ask(word, sig='', *v, secs=3.0):
    if word == 'Look':
        r, h = order('Look', secs=secs), way().hands; r['front'] = number_of(r['front']); on = lambda k: h.states.get(k, 0)
        for d in r['windows']: d['h'], d['up'] = number_of(d['id']), number_of(d['up'])
        return {**r, 'made': G.MADE, 'over': False, 'modal': 0, 'used': ['xkb', ''], 'keys': [], 'idle': 50 if h.busy and time.monotonic() - h.began > .5 else 1000 * (time.monotonic() - h.last), 'caps': on(0) == 2, 'mods': sum(b for k, b in ((5, 1), (4, 4), (3, 8), (6, 64)) if on(k) == 3)}
    if word == 'Send': way().hands.send(json.loads(v[0])); return True
    if word == 'Text':  # signs that lie on no key
        h = way().hands
        if not h.fake or h.fake[1] < 6: return False
        h.send([('sign', S.keysym(c), 0) for c in v[0]]); return True
    if word == 'Kept': return grab_(*v)
    h, what, n = v
    if what == 'bare': S.session().ask([(KWIN, '/KWin', KWIN, 'showDesktop', 'b', (bool(n[0]),))], secs); return True
    return order('Do', IDS.get(h, ''), what, list(n), secs=secs)
def learn(again=False):  # which sign lies on which key: KWin gives every program the keyboard as it is
    if time.monotonic() - LAYOUT[1] > .5: r = S.session().ask([('org.kde.keyboard', '/Layouts', 'org.kde.KeyboardLayouts', 'getLayout', '', ())], 1)[0]; LAYOUT[:] = r[0] if r else 0, time.monotonic()
    m = way().hands.map; name = zlib.crc32(m or b''), LAYOUT[0]
    if S.LAY[0] == name and not again: return
    P = C.c_void_p; S.sig(G.XKB.xkb_keymap_new_from_string, P, P, C.c_char_p, C.c_int, C.c_int); G.lays(lambda c: G.XKB.xkb_keymap_new_from_string(c, m, 1, 0), LAYOUT[0]); S.LAY[0] = name
COUNT = itertools.count(1); PICS = threading.local()
def shot(h, box, pointer=False):  # a window without its shadow, or a piece of the screen
    from PIL import Image
    if getattr(PICS, 'b', None) is None: PICS.b = S.Bus(os.environ.get('DBUS_SESSION_BUS_ADDRESS') or f'unix:path={RUN}/bus', fds=True)
    b = PICS.b; r, w = os.pipe(); word, sig, a = ('CaptureWindow', 's', (IDS.get(h, ''),)) if h else ('CaptureArea', 'iiuu', tuple(box)); end = time.monotonic() + 8
    try:
        try:
            b.n += 1; n = b.n; body = S.pack(sig + 'a{sv}h', (*a, {'include-decoration': ('b', True), 'include-shadow': ('b', False), 'include-cursor': ('b', pointer), 'native-resolution': ('b', False)}, 0))
            b.k.sendmsg([letter(1, n, [(1, ('o', '/org/kde/KWin/ScreenShot2')), (2, ('s', SHOTS)), (3, ('s', word)), (6, ('s', KWIN)), (9, ('u', 1))], sig + 'a{sv}h', body)], [(socket.SOL_SOCKET, socket.SCM_RIGHTS, array.array('i', [w]))])
        finally: os.close(w)
        while True:
            kind, to, _, _, _, k, body = b.next(end)
            if to == n: break
        if kind != 2: raise OSError(f'KWin gives no picture: {" ".join(map(str, S.unpack(k, body)))}')
        d = S.unpack(k, body)[0]; size = d['stride'] * d['height']; out = bytearray()
        while len(out) < size and select.select([r], [], [], max(0, end - time.monotonic()))[0] and (x := os.read(r, 1 << 20)): out += x
        if len(out) < size: raise OSError('KWin has sent only a part of the picture')
        return Image.frombuffer('RGBA', (d['width'], d['height']), bytes(out), 'raw', 'BGRA', d['stride'], 1)
    except (EOFError, TimeoutError): PICS.b = None; raise
    finally: os.close(r)
SIGN = [-9.0, None, True]
def loose():  # is the pointer to be seen, so that no program has taken the mouse? KWin does not say, but it takes pictures with the pointer and without: where both are the same there is none
    import numpy as np
    t = time.monotonic(); p = G.pointer()
    if t - SIGN[0] < (1 if p == SIGN[1] else .3): return SIGN[2]
    for _ in range(3):
        a, b, c = (np.asarray(shot(0, (int(p[0]) - 16, int(p[1]) - 16, 48, 48), k), np.int16)[:, :, :3] for k in (False, True, False)); still = np.abs(a - c).max(2) < 12
        if still.mean() > .5: SIGN[2] = bool((np.abs(a - b).max(2)[still] > 40).sum() > 12); break  # what moves there by itself says nothing
    SIGN[:2] = t, p; return SIGN[2]
def picture(h):
    s = G.win(h)
    if not s or s.small or not s.w or not s.t: return None
    try: return s.w, s.t, G.points(shot(h, ()), s.w, s.t)
    except OSError: return None

def door():  # the .desktop file through which KWin lets this Python in
    exe = os.path.realpath(sys.executable); d = pathlib.Path(os.environ.get('XDG_DATA_HOME') or '~/.local/share').expanduser() / 'applications'; f = d / f'agent-computer-{zlib.crc32(exe.encode()):08x}.desktop'
    text = f'[Desktop Entry]\nType=Application\nName=pc\nComment=Lets the pc command use this desktop: https://github.com/Neoo-Blue/agent-computer\nExec={exe}\nNoDisplay=true\nX-KDE-Wayland-Interfaces=org_kde_kwin_fake_input\nX-KDE-DBUS-Restricted-Interfaces={SHOTS}\n'
    if not f.is_file() or f.read_text(encoding='utf-8') != text: d.mkdir(parents=True, exist_ok=True); f.write_text(text, encoding='utf-8')
def ready():
    if os.environ.get('KDE_SESSION_VERSION', '6') < '6': raise ImportError('this desktop is KDE Plasma 5 on Wayland. pc knows the way from Plasma 6 on: choose the session "Plasma (X11)" when you sign in')
    door(); end = time.monotonic() + 6
    while not (w := way()).hands.fake:  # KDE has to notice the file first
        if time.monotonic() > end: raise ImportError('this desktop is KDE Plasma on Wayland, and KWin does not let pc use mouse and keys, though ~/.local/share/applications has a file of pc that asks for them. Sign out and in again once. If that does not help, choose a session "on X11" when you sign in')
        WAY[0] = None; w.end(); time.sleep(.2)
    G.bell()
def missing():
    r = G.now(True); return [*(x for x in WAS_MISSING() if x.startswith(('controls', 'programs made'))), f'KDE Plasma on Wayland, through a script in KWin: ok, {len(r["windows"])} windows']
WORDS = 'keeper kinds fetch clear leave learn picture loose missing'.split()
def take_over():
    global WAS_MISSING
    WAS_MISSING, method = S.missing, S.method; G.ask, G.ready, G.Bell, G.SHELL, G.shot = ask, ready, Desk, 0, shot; G.take_over()
    for n in WORDS: setattr(S, n, globals()[n])
    S.method = method  # KWin does not say that one is on, and hands it our keys as well: it is asked itself, as on X11
if __name__ == '__main__': S.keeper = keeper; S.keep()  # what is on the clipboard after pc has ended
