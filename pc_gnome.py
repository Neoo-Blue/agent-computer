"""GNOME on Wayland. There no program sees or touches the windows of others, only the desktop itself does. So a small extension of pc's lives in GNOME Shell and answers over the session bus: which windows there are and where, what they look like. It also takes mouse and keys.
What stands here takes the place of the words of the same name in pc_linux.py, for everything that stands on them. Controls still come over AT-SPI, and the clipboard goes over Xwayland, which GNOME keeps in step with its own.
GNOME reads its extensions when somebody signs in. So the first time this module puts it there, switches it on, and says that the person has to sign out and in once."""
import ctypes as C, functools, itertools, json, os, pathlib, re, subprocess, threading, time, zlib
import pc_linux as S

UUID = 'pc@agent-computer'; DESK = 'org.gnome.Shell', '/org/agentcomputer/Desk', 'org.agentcomputer.Desk'
NEW = "import Gio from 'gi://Gio'; import GLib from 'gi://GLib'; import Meta from 'gi://Meta'; import Shell from 'gi://Shell'; import Clutter from 'gi://Clutter';\nimport * as Main from 'resource:///org/gnome/shell/ui/main.js'; import * as Keyboard from 'resource:///org/gnome/shell/ui/status/keyboard.js';\n", 'export default Desk;\n'
OLD = 'const {Gio, GLib, Meta, Shell, Clutter} = imports.gi; const Main = imports.ui.main; const Keyboard = imports.ui.status.keyboard;\n', 'function init() { return new Desk(); }\n'  # before GNOME 45
BODY = r'''// The part of the pc command that lives in GNOME Shell: https://github.com/Neoo-Blue/agent-computer
const SAYS = `<node><interface name="org.agentcomputer.Desk">
<method name="Look"><arg type="s" direction="out"/></method>
<method name="Do"><arg type="t" direction="in"/><arg type="s" direction="in"/><arg type="ai" direction="in"/><arg type="b" direction="out"/></method>
<method name="Send"><arg type="s" direction="in"/><arg type="b" direction="out"/></method>
<method name="Text"><arg type="s" direction="in"/><arg type="b" direction="out"/></method>
<method name="Kept"><arg type="u" direction="in"/><arg type="u" direction="in"/><arg type="u" direction="out"/></method>
<method name="Shot"><arg type="t" direction="in"/><arg type="ai" direction="in"/><arg type="s" direction="in"/><arg type="s" direction="out"/></method>
<signal name="Rang"><arg type="s"/><arg type="t"/></signal>
</interface></node>`;
const MENU = [6, 9, 10, 13], now = () => GLib.get_monotonic_time(), list = r => [r.x, r.y, r.width, r.height];
class Desk {
    enable() {
        const all = global.stage.context && global.stage.context.get_backend ? global.stage.context.get_backend() : Clutter.get_default_backend();
        this.seat = all.get_default_seat(); this.mouse = this.seat.create_virtual_device(Clutter.InputDeviceType.POINTER_DEVICE); this.keys = this.seat.create_virtual_device(Clutter.InputDeviceType.KEYBOARD_DEVICE); this.away = [];
        this.bus = Gio.DBusExportedObject.wrapJSObject(SAYS, this); this.bus.export(Gio.DBus.session, '/org/agentcomputer/Desk'); this.ears = [];
        const on = (o, s, f) => { try { this.ears.push([o, o.connect(s, f)]); } catch (e) { console.log(`pc: ${s}: ${e}`); } };
        const ring = (what, w) => this.bus.emit_signal('Rang', new GLib.Variant('(st)', [what, w ? w.get_id() : 0]));
        const follow = w => { for (const [s, k] of [['notify::title', 'name'], ['notify::wm-class', 'name'], ['size-changed', 'moved'], ['position-changed', 'moved'], ['notify::minimized', 'state'], ['unmanaged', 'gone']]) on(w, s, () => ring(k, w)); };
        on(global.display, 'window-created', (d, w) => { follow(w); ring(MENU.includes(w.get_window_type()) ? 'menu' : 'came', w); });
        on(global.display, 'notify::focus-window', () => ring('front', global.display.focus_window)); on(global.display, 'restacked', () => ring('moved', null));
        on(global.workspace_manager, 'active-workspace-changed', () => ring('moved', null)); for (const s of ['showing', 'shown', 'hiding', 'hidden']) on(Main.overview, s, () => ring('front', null));
        on(global.display.get_selection(), 'owner-changed', (s, kind) => { if (kind === Meta.SelectionType.SELECTION_CLIPBOARD) ring('board', null); });
        for (const a of global.get_window_actors()) follow(a.meta_window);
    }
    disable() { for (const [o, n] of this.ears) { try { o.disconnect(n); } catch (e) {} } this.bus.unexport(); this.ears = this.bus = this.mouse = this.keys = this.seat = null; }
    find(h) { return global.get_window_actors().find(a => a.meta_window && a.meta_window.get_id() === h); }
    large(w) { return w.is_maximized ? w.is_maximized() : w.get_maximized() === 3; }
    kind(w) {  // a small window of the menu kind that takes no input is only a hint: at its middle the pointer meets what lies below
        const t = w.get_window_type(), r = w.get_frame_rect(); if (!MENU.includes(t)) return t;
        let a = global.stage.get_actor_at_pos(Clutter.PickMode.REACTIVE, r.x + r.width / 2, r.y + r.height / 2); while (a && !a.meta_window) a = a.get_parent();
        const all = global.get_window_actors(); return a && all.indexOf(a) >= all.indexOf(w.get_compositor_private()) ? t : 11;
    }
    sign() {  // how wide the pointer's picture is. A program that has taken the mouse shows none, or an empty one of a single point
        try { const all = global.backend, t = all && all.get_cursor_tracker ? all.get_cursor_tracker() : Meta.CursorTracker.get_for_display(global.display), p = t.get_sprite(); return p ? p.get_width() : 0; } catch (e) { return -1; }
    }
    Look() {
        const here = global.workspace_manager.get_active_workspace(), all = Shell.WindowTracker.get_default(), M = Main.layoutManager, [x, y, mods] = global.get_pointer(), f = global.display.focus_window, idle = global.backend && global.backend.get_core_idle_monitor ? global.backend.get_core_idle_monitor() : Meta.IdleMonitor.get_core();
        let keys = [], used = null; try { const m = Keyboard.getInputSourceManager(), k = s => [s.type, s.id, s.index]; used = m.currentSource ? k(m.currentSource) : null; keys = Object.values(m.inputSources).map(k); } catch (e) {}
        return JSON.stringify({made: MADE, size: [global.screen_width, global.screen_height], screens: M.monitors.map(list), rooms: M.monitors.map((m, i) => list(M.getWorkAreaForMonitor(i))), pointer: [x, y], sign: this.sign(), mods, front: f ? f.get_id() : 0, over: Main.overview.visible, modal: Main.modalCount, idle: idle.get_idletime(), caps: this.seat.get_keymap().get_caps_lock_state(), used, keys,
            windows: global.get_window_actors().map(a => a.meta_window).filter(w => w).reverse().map(w => { const up = w.get_transient_for(), app = all.get_window_app(w); return {h: w.get_id(), pid: w.get_pid(), title: w.get_title(), cls: w.get_wm_class(), app: app ? app.get_id() : null, kind: this.kind(w), box: list(w.get_frame_rect()), in: list(w.frame_rect_to_client_rect(w.get_frame_rect())), all: list(w.get_buffer_rect()), small: w.minimized, big: this.large(w) || w.is_fullscreen(), fixed: !w.allows_resize(), up: up ? up.get_id() : 0, here: w.located_on_workspace(here), x11: w.get_client_type ? w.get_client_type() === 1 : false, modal: w.get_window_type() === 4 || w.is_attached_dialog()}; })});
    }
    Do(h, what, n) {
        if (what === 'keys') { const s = Keyboard.getInputSourceManager().inputSources[n[0]]; if (s) s.activate(true); return !!s; }
        if (what === 'bare') { for (const w of this.away) { try { w.unminimize(); } catch (e) {} } this.away = n[0] ? global.get_window_actors().map(a => a.meta_window).filter(w => w.get_window_type() < 5 && w.get_window_type() !== 1 && w.get_window_type() !== 2 && !w.minimized && w.can_minimize()) : []; for (const w of this.away) w.minimize(); return true; }
        const a = this.find(h), w = a ? a.meta_window : null, old = !w || !w.is_maximized; if (!w) return false;
        if (what === 'front') Main.activateWindow(w); else if (what === 'shut') w.delete(global.get_current_time()); else if (what === 'small') w.minimize();
        else if (what === 'big') old ? w.maximize(3) : w.maximize(); else if (what === 'back') { if (w.minimized) w.unminimize(); else old ? w.unmaximize(3) : w.unmaximize(); }
        else if (what === 'place') { if (this.large(w)) old ? w.unmaximize(3) : w.unmaximize(); w.move_resize_frame(false, ...n); } else return false;
        return true;
    }
    Send(said) {
        const down = b => b ? Clutter.ButtonState.PRESSED : Clutter.ButtonState.RELEASED, held = b => b ? Clutter.KeyState.PRESSED : Clutter.KeyState.RELEASED, D = Clutter.ScrollDirection;
        for (const [k, a, b] of JSON.parse(said)) {
            if (k === 'move') this.mouse.notify_absolute_motion(now(), a, b); else if (k === 'by') this.mouse.notify_relative_motion(now(), a, b); else if (k === 'button') this.mouse.notify_button(now(), a, down(b)); else if (k === 'key') this.keys.notify_key(now(), a - 8, held(b));
            else if (k === 'wheel') for (const [n, more, less] of [[a, D.RIGHT, D.LEFT], [b, D.UP, D.DOWN]]) for (let i = 0; i < Math.abs(n); i++) this.mouse.notify_discrete_scroll(now(), n > 0 ? more : less, Clutter.ScrollSource.WHEEL);
        }
        return true;
    }
    TextAsync([s], call) {  // a moment before it for the keys that are still on their way, and one after it: the desktop hands a text to the program only then, and up to GNOME 44 the next key would be there first
        const m = Main.inputMethod, say = yes => call.return_value(new GLib.Variant('(b)', [yes])), soon = f => GLib.timeout_add(GLib.PRIORITY_DEFAULT_IDLE, 20, () => { f(); return false; });
        if (m && m.currentFocus) soon(() => { const yes = !!m.currentFocus; if (yes) m.commit(s); soon(() => say(yes)); }); else say(false);
    }
    Kept(code, mods) { return global.display.get_keybinding_action(code, mods); }
    ShotAsync([h, box, path], call) { this.shot(h, box, path).then(r => call.return_value(new GLib.Variant('(s)', [JSON.stringify(r)]))).catch(e => call.return_dbus_error('org.agentcomputer.Desk.No', `${e}`)); }
    async shot(h, box, path) {
        const out = Gio.File.new_for_path(path).replace(null, false, Gio.FileCreateFlags.PRIVATE, null), made = (go, end) => new Promise((ok, no) => go((o, r) => { try { ok(end(r)); } catch (e) { no(e); } })); let size = box.slice(2);
        if (h) { const t = this.find(h).paint_to_content(null).get_texture(); size = [t.get_width(), t.get_height()]; await made(f => Shell.Screenshot.composite_to_stream(t, 0, 0, -1, -1, 1, null, 0, 0, 1, out, f), r => Shell.Screenshot.composite_to_stream_finish(r)); }
        else { const s = new Shell.Screenshot(); await made(f => s.screenshot_area(...box, out, f), r => s.screenshot_area_finish(r)); }
        out.close(null); return size;
    }
}
'''
MADE = zlib.crc32(BODY.encode())  # which extension this is
def ask(word, sig='', *values, secs=3.0):  # a question to the extension
    r = S.session().ask([(*DESK, word, sig, values)], secs)[0]
    if r is None: raise OSError(f'GNOME does not answer: {word}')
    return json.loads(r[0]) if r and isinstance(r[0], str) else r[0] if r else None
def version():
    try: return int(re.search(r'\d+', subprocess.run(['gnome-shell', '--version'], capture_output=True, text=True, timeout=5).stdout)[0])
    except (OSError, TypeError, subprocess.SubprocessError): return 45
def files():  # what GNOME reads of the extension: {name: text}
    v = version(); head, end = NEW if v > 44 else OLD; about = {'uuid': UUID, 'name': 'pc', 'description': 'Lets the pc command see and use the windows of this desktop', 'shell-version': [str(x) for x in range(42, max(v, 50) + 11)], 'url': 'https://github.com/Neoo-Blue/agent-computer'}
    return {'extension.js': head + f'const MADE = {MADE};\n' + BODY + end, 'metadata.json': json.dumps(about, indent=1)}
def put(on=True):  # puts the extension where GNOME looks for it, and switches it ON
    d = pathlib.Path(os.environ.get('XDG_DATA_HOME') or '~/.local/share').expanduser() / 'gnome-shell/extensions' / UUID; d.mkdir(parents=True, exist_ok=True)
    for n, text in files().items():
        f = d / n
        if not f.is_file() or f.read_text(encoding='utf-8') != text: f.write_text(text, encoding='utf-8')
    if not on: return
    get = lambda k: subprocess.run(['gsettings', 'get', 'org.gnome.shell', k], capture_output=True, text=True, timeout=5).stdout.strip(); write_ = lambda k, v: subprocess.run(['gsettings', 'set', 'org.gnome.shell', k, v], capture_output=True, timeout=5)
    its = re.findall(r"'([^']*)'", get('enabled-extensions')); off = re.findall(r"'([^']*)'", get('disabled-extensions')); say = lambda names: '[' + ', '.join(f"'{x}'" for x in names) + ']'
    if UUID not in its: write_('enabled-extensions', say([*its, UUID]))
    if UUID in off: write_('disabled-extensions', say([x for x in off if x != UUID]))
    return get('disable-user-extensions') == 'true'  # somebody has switched off all of them: that stays as it is
def ready():  # does the extension answer? Otherwise it is put there, and an error says what the person has to do
    if 'org.gnome.Shell' not in S.names_on(): raise ImportError('this desktop runs on Wayland, which lets no program see or press what belongs to others. pc knows the way around that on GNOME and on KDE Plasma 6 so far. Choose a session "on Xorg" or "X11" when you sign in')
    try: made = ask('Look')['made']
    except (OSError, EOFError, TimeoutError, ValueError, KeyError): made = 0
    off = made != MADE and put(made == 0)  # an older one goes on working until the next time somebody signs in
    if not made: raise ImportError('this desktop is GNOME on Wayland, where only the desktop itself sees and moves the windows. pc has put a small extension into it (~/.local/share/gnome-shell/extensions/' + UUID + '). GNOME reads it when you sign in: sign out and in again once, then pc works' + ('. But all extensions are switched off on this computer, and pc leaves that to you: switch them on in the program "Extensions", or with gsettings set org.gnome.shell disable-user-extensions false' if off else ''))

# ---- what the desktop says
SEEN = [-1, 0.0, None]
def now(fresh=False):  # everything at this moment, asked again when the bell has rung, something was sent or a picture's time has gone by
    n = bell().tick; k, t, r = SEEN  # once: another thread may forget it at any moment
    if fresh or not r or k != n or time.monotonic() - t > .016: t = time.monotonic(); r = ask('Look'); r['all_'] = {d['h']: d for d in r['windows']}; r['wins'] = {}; SEEN[:] = n, t, r
    return r
KIND = {1: 'desktop', 2: 'dock', 3: 'dialog', 4: 'dialog', 5: 'tool', 6: 'menu', 7: 'tool', 8: 'splash', 9: 'menu', 10: 'menu', 11: 'hint', 12: 'tool', 13: 'menu', 14: 'hint', 15: 'menu'}
ASKING = set()  # windows that call themselves a dialog. The desktop does not hear of it when they belong to no other window, as the first one that Inkscape shows in KDE
MUTE, TOLD, QUIET = set(), set(), {}  # popups in which there is nothing to choose, those in which there is, and since when others have said nothing
BY_HAND = True  # a menu that no hand has opened is thrown away by the desktop, and its program goes on thinking that it is open
SHELL = 1; SHELL_PID = [0]  # the desktop itself: the bar at the top, the overview, its own questions. It is no window, and gets this number
def of(r, h):  # one window, from what was said about it
    if h in r['wins']: return r['wins'][h]
    d = r['all_'].get(h); me = SHELL and h == SHELL; s = S.Win() if d or me else None
    if me:
        if not SHELL_PID[0]: SHELL_PID[0] = (S.session().ask([(S.BUS, '/org/freedesktop/DBus', S.BUS, 'GetConnectionUnixProcessID', 's', ('org.gnome.Shell',))], 1)[0] or [0])[0]
        up = r['over'] or r['modal'] > 0; s.h = s.outer = h; s.pid, s.title, s.cls, s.app, s.kind = SHELL_PID[0], 'Overview' if r['over'] else 'GNOME Shell' if up else '', 'gnome-shell', 'gnome-shell', 'window' if up else 'dock'; s.owner, s.small, s.big, s.fixed, s.modal = 0, False, False, True, False; s.x, s.y, s.w, s.t = (0, 0, *r['size']) if up else (0, 0, r['size'][0], max(r['rooms'][0][1], 1) if r['rooms'] else 32)
    elif d:
        up = r['all_'].get(d['up']); s.h = s.outer = h; s.pid, s.title, s.owner, s.small, s.big, s.fixed, s.modal = d['pid'], d['title'] or '', d['up'] if up else 0, d['small'], d['big'], d['fixed'], d['modal']; s.x, s.y, s.w, s.t = d['box']; s.kind = 'hint' if h in MUTE else KIND.get(d['kind'], 'window'); s.cls = d['cls'] or (up and up['cls']) or ''; s.app = S.of_class(s.cls, s.pid)
        if (up or h in ASKING) and s.kind == 'window': s.kind = 'dialog'
        if up and up['pid'] == s.pid and (o := of(r, d['up'])) and o.app: s.app = o.app  # one program has one name, that of the window it all belongs to
        len(S.STAYS) > 800 and S.STAYS.clear(); S.STAYS[h] = s.pid, s.app, s.cls, s.kind, s.fixed
    r['wins'][h] = s; return s
def stack():
    r = now(); its = [of(r, d['h']) for d in r['windows'] if d['here'] or d['small']]; me = [of(r, SHELL)] if SHELL else []; its = [*me, *its] if me and me[0].kind == 'window' else [*its, *me]; return [s for s in its if not s.small] + [s for s in its if s.small]
def win(h): return of(now(), h) if h else None
def there(h): return win(h) is not None
shown = there
def small(h): return bool((s := win(h)) and s.small)
def big(h): return bool((s := win(h)) and s.big)
def title(h): return s.title if (s := win(h)) else ''
def owner(h): return s.owner if (s := win(h)) else 0
def pid(h): return s.pid if (s := win(h)) else 0
def core(h):  # the inside of a window, without the title that the desktop has put above it. What the program itself says is its inside may be larger than the window: with its shadow
    if not (s := win(h)): return None
    x, y, w, t = (now()['all_'].get(h) or {}).get('in') or s.box; a, b = max(x, s.x), max(y, s.y); return a, b, min(x + w, s.x + s.w) - a, min(y + t, s.y + s.t) - b
def front():  # a menu has the keys while it is open, and hangs on the window that is meant
    r = now(); h = r['front']
    if r['over'] or r['modal'] > 0: return SHELL
    while (d := r['all_'].get(h)) and KIND.get(d['kind']) in ('menu', 'hint') and d['up']: h = d['up']
    return h
def under(x, y): return next((s.h for s in stack() if not s.small and s.x <= x < s.x + s.w and s.y <= y < s.y + s.t), 0)
def do(h, what, *n): SEEN[2] = None; return ask('Do', 'tsai', h, what, tuple(int(x) for x in n))
def bring(h, hard=False):
    if h == SHELL: return
    do(h, 'front'); end = time.monotonic() + .1  # it has the keys a moment before it lies above the others
    while now(True) and (s := next((s for s in stack() if s.kind in ('window', 'dialog')), None)) and h not in (s.h, s.owner) and time.monotonic() < end: time.sleep(.004)
def shut(h): do(h, 'shut')
def bare(on=True): do(0, 'bare', on)
def show(h, how): do(h, how)
def place(h, x, y, w, t):  # the program answers in its own time, and may know better how large it wants to be
    s = win(h); do(h, 'place', x, y, w, t); end = time.monotonic() + .4
    while s and time.monotonic() < end and (n := now(True)['all_'].get(h)) and tuple(n['box']) != (x, y, w, t): time.sleep(.01)
def screen(): W, H = S.SIZE[:] = now()['size']; return 0, 0, W, H
def screens(): return [tuple(b) for b in now()['screens']] or [screen()]
def room(h=None):
    r = now(); s = win(h) if h else None
    return next((tuple(b) for a, b in zip(r['screens'], r['rooms']) if s and a[0] <= s.x + s.w // 2 < a[0] + a[2] and a[1] <= s.y + s.t // 2 < a[1] + a[3]), tuple(r['rooms'][0]) if r['rooms'] else screen())
def answers(h, secs):  # GNOME asks programs by itself whether they are alive, and tells nobody. What a program says of its controls comes from the same thread that takes its keys: it is asked for that, once the desktop has handed over what was sent
    time.sleep(max(0, S.SENT[0] + .017 - time.monotonic()))
    try:
        if not (t := S.TOPS.get(h) or S.tops(h, secs)): return None if there(h) else False
        S.ask([S.get(t[0], S.ACC, 'ChildCount')], secs); return True
    except TimeoutError: return False

# ---- the bell
RINGS = []  # who wants to hear it, also when it has been hung anew
class Bell(threading.Thread):  # the same words as that of X
    def __init__(s):
        super().__init__(name='bell', daemon=True); s.rings, s.open = RINGS, {}; s.tick = s.board = 0; s.b = S.Bus(os.environ.get('DBUS_SESSION_BUS_ADDRESS') or f'unix:path=/run/user/{os.getuid()}/bus'); s.b.ask([(S.BUS, '/org/freedesktop/DBus', S.BUS, 'AddMatch', 's', (f"type='signal',interface='{DESK[2]}'",))]); s.start()
    def run(s):
        while True:
            try: kind, _, _, name, _, k, body = s.b.next(time.monotonic() + 3600)
            except TimeoutError: continue
            except (OSError, EOFError): BELL[0] = None; return
            if kind != 4 or name != 'Rang': continue
            s.rang(*S.unpack(k, body))
    def rang(s, what, w):
        if what == 'board': s.board += 1; return
        if what == 'menu': s.open[w] = time.time(); what = 'came'
        elif what == 'gone': s.open.pop(w, None)
        s.tick += 1
        for f in list(s.rings):
            try: f(what, w)
            except Exception: pass  # whoever listens must not make it deaf
        if what == 'gone': S.forget(w)
BELL = [None]
def bell():
    with S.ONCE:
        if not BELL[0]: BELL[0] = Bell()
        return BELL[0]
def open_menus(): return [h for h in list(bell().open) if (s := win(h)) and s.kind == 'menu' and not mute(h)]
def mute(h):  # the desktop cannot tell the little explanations of a program from menus. The program can: Qt calls them so, and in those of GTK there is nothing to choose
    o = h; me = win(h)
    while (s := win(o)) and s.kind in ('menu', 'hint') and s.owner: o = s.owner
    if h in MUTE or h in TOLD or o == h: return h in MUTE
    try:
        k = S.kit(o); import pc_eyes_else as E; role = lambda t: S.ROLE.get((S.ask([(*t[0], S.ACC, 'GetRole', '', ())])[0] or [0])[0]) if t else None
        if k == 'Qt' and role(S.tops(h)) == 'tooltip': MUTE.add(h); return True
        if k not in ('gtk', 'GTK') or k == 'gtk' and me.t > 110 and 0 <= bell().open.get(h, 0) - PRESSED[0] < .35: TOLD.add(h); return False  # it came with a click or a key, and is higher than three lines
        t = S.tops(h)
        if role(t) == 'menu' or (t or k == 'gtk') and any(n['role'] in ('menu', 'menuitem', 'separator', 'option', 'treeitem', 'cell') or t and n['role'] not in ('statictext', 'image', 'group', 'heading') for n in E._menu(h, me, 4000, time.monotonic() + 1, False)): TOLD.add(h); return False
    except (OSError, EOFError, TimeoutError): return False  # it is busy
    len(QUIET) > 200 and QUIET.clear()
    if time.monotonic() - QUIET.setdefault(h, time.monotonic()) > .3: MUTE.add(h)  # one that has only just come up may still have to tell
    return True
def idle(): return now(True)['idle'] / 1000
def by_hand(ring, needed):  # the desktop does not say who has moved the mouse: whatever came after the last thing that was sent from here was the person. One that is busy drawing gets to that thing late: the first sign of life after it is its own echo
    def run():
        was, seen, echo, late = None, 0.0, 0.0, 0.0  # where the pointer was, and the last moment at which somebody had done something. What was before does not count. The last thing sent whose echo has come, and how late that was
        while needed():
            try: r = now(True)
            except (OSError, EOFError, TimeoutError): return
            p = r['pointer']; t = time.monotonic() - r['idle'] / 1000; sent = S.SENT[0]
            if was and t > max(sent, seen + .03):
                if sent > echo and t < sent + 1: echo, late = sent, t - sent
                elif t > sent + late + .12: ring(100 if was == p else abs(p[0] - was[0]) + abs(p[1] - was[1]))
            was, seen = p, max(seen, t); time.sleep(.15)
    t = threading.Thread(target=run, name='ear', daemon=True); t.start(); return t

# ---- mouse and keys
def pointer(): return tuple(now()['pointer'])
def cornered(x, y):  # GNOME's hot corner lies between two edges that let the pointer through only when it goes straight. Leaving it at a slant counts as a push against one, and a push of 100 points opens the overview. After signing in the pointer stands in there. Only on the edges themselves: sideways first from the title of an open menu would open the ones beside it
    return any(min(s, u) in (0, 1) and max(s, u) < 99 for a, b, w, h in now()['screens'] for s, u in [(min(x - a, a + w - 1 - x), y - b)])
DOWN = [0.0]; PRESSED = [0.0]  # when a button went down last, and when that or a key did by the clock on the wall
def send(events):
    its = [(e[0], S.BUTTON[e[1]], int(e[2])) if e[0] == 'button' else (e[0], int(e[1]), int(e[2])) for e in events]
    if any(e[0] == 'button' and e[2] for e in its):  # GTK 3 takes a press in a menu within half a second after the one that has opened it for the same press, and does nothing. Only on Wayland
        s = win(under(*next((e[1:] for e in reversed(its) if e[0] == 'move'), pointer())))
        if s and s.kind == 'menu':
            while s.kind == 'menu' and (up := win(s.owner)): s = up
            if S.kit(s.h) == 'gtk': time.sleep(max(0, DOWN[0] + .52 - time.monotonic()))
        DOWN[0] = time.monotonic()
    if any(e[0] in ('button', 'key') and e[2] for e in its): PRESSED[0] = time.time()
    if its and its[0][0] == 'move' and time.monotonic() - S.SENT[0] > .1 and cornered(*pointer()): its.insert(0, ('move', its[0][1], pointer()[1]))
    S.SENT[0] = time.monotonic()
    if not its: return
    SEEN[2] = None
    try: ask('Send', 's', json.dumps(its)); S.SENT[0] = time.monotonic()  # now the desktop has it
    except OSError:  # it does that all the same, only later, and then nobody lets go of what this has pressed
        try: (up := [(k, a, 0) for i, (k, a, b) in enumerate(its) if b and k in ('key', 'button') and (k, a, 0) not in its[i:]][::-1]) and ask('Send', 's', json.dumps(up))
        except OSError: pass
        raise
XKB = S.lib('libxkbcommon.so.0'); NAMES = 'rules', 'model', 'layout', 'variant', 'options'
class Names(C.Structure): _fields_ = [(n, C.c_char_p) for n in NAMES]
def learn(again=False):  # which sign lies on which key, from the name of the keyboard that is in use
    kind, name = (now()['used'] or ['xkb', 'us'])[:2]; name = name if kind == 'xkb' else 'us'
    if S.LAY[0] == name and not again: return
    a, _, b = name.partition('+'); S.sig(XKB.xkb_keymap_new_from_names, C.c_void_p, C.c_void_p, C.c_void_p, C.c_int); lays(lambda c: XKB.xkb_keymap_new_from_names(c, C.byref(Names(None, None, a.encode(), b.encode() or None, None)), 0)); S.LAY[0] = name
def lays(made, group=0):  # MADE makes the keyboard whose signs are written down
    P, U = C.c_void_p, C.c_uint32; S.sig(XKB.xkb_context_new, P, C.c_int); S.sig(XKB.xkb_keymap_key_get_syms_by_level, C.c_int, P, U, U, U, P); S.sig(XKB.xkb_keymap_num_levels_for_key, U, P, U, U); S.sig(XKB.xkb_keymap_num_layouts_for_key, U, P, U); S.sig(XKB.xkb_keymap_unref, None, P); S.sig(XKB.xkb_context_unref, None, P)
    c = XKB.xkb_context_new(0); m = made(c); S.KEYS.clear(); S.SPARE[:] = []; p = C.POINTER(U)()
    for k in range(8, 256) if m else ():
        g = group % max(1, XKB.xkb_keymap_num_layouts_for_key(m, k))
        for i in range(min(4, XKB.xkb_keymap_num_levels_for_key(m, k, g))):
            if XKB.xkb_keymap_key_get_syms_by_level(m, k, g, i, C.byref(p)) == 1: S.KEYS.setdefault(p[0], []).append((k, i & 1, i >> 1))
    [v.sort(key=lambda x: (x[2], x[1])) for v in S.KEYS.values()]; m and XKB.xkb_keymap_unref(m); XKB.xkb_context_unref(c)
MODS = (('shift', 1), ('ctrl', 4), ('alt', 8), ('win', 64))
def held(): m = now(True)['mods']; return {S.code(n) for n, b in MODS if m & b}
def capsed(): return bool(now()['caps'])
def grabbed(v, held_): return ask('Kept', 'uu', v, sum(b for n, b in MODS if S.code(n) in held_)) > 0
def handed_over(text): S.SENT[0] = time.monotonic(); r = ask('Text', 's', text); S.SENT[0] = time.monotonic(); return r  # to the desktop that is something done like a key: untold, it was taken for the person
def write(text, gap, look, taken):  # signs that are on no key are handed over as an input method does it, and where a program takes none of that, pasted. What stands with them in the line goes the same way: keys and such texts can overtake each other
    S.learn(); n = 0; mixed = not gap and any(S.layout(ch) is None for ch in text)
    for known, part in itertools.groupby(text, lambda ch: ch < ' ' if mixed else S.layout(ch) is not None):
        part = ''.join(part)
        for piece in [part] if known else [part[i:i + 300] for i in range(0, len(part), 300)]:  # a program that is sent more than 4 kB at once loses its desktop
            look(n)
            if known: BY_KEYS(piece, gap, lambda i, n=n: look(n + i), taken)
            elif taken() or not handed_over(piece):
                if (was := S.kept()) is None: raise OSError(f'{n} signs were typed, the next ones lie on no key. They could only be pasted, and what the person has on the clipboard cannot be kept meanwhile')
                S.lay({**S.as_text(piece), **S.SECRETLY}); c, v = S.code('ctrl'), S.layout('v', True)[0]; send([('key', c, 1), ('key', v, 1), ('key', v, 0), ('key', c, 0)]); taken(); time.sleep(.15); S.lay(was) if was else S.clear()
            n += len(piece)
def method():  # an input method that would turn letters into signs: the first plain keyboard in the person's list takes its place
    r = now(); used = r['used']; plain = next((k for k in r['keys'] if k[0] == 'xkb'), None)
    if not used or used[0] == 'xkb' or not plain: return None
    do(0, 'keys', plain[2]); return lambda: do(0, 'keys', used[2])
def cursor(): return 'none' if now().get('sign') in (0, 1) else ''  # of what the pointer looks like the desktop tells only the size. ponytail: a program that hides it behind an empty picture of 16 points, as GLFW does through X11, is not told; for that the points of the picture would have to be read
def handed(h): k = S.KEEPER[0]; return sum(k.taken.values()) if k else 0  # GNOME fetches it for whoever wants it

# ---- pictures
COUNT = itertools.count()
def shot(h, box):  # (width, height, a picture) of a window with its shadow, or of a piece of the screen
    from PIL import Image
    f = os.path.join(os.environ.get('XDG_RUNTIME_DIR') or f'/run/user/{os.getuid()}', f'pc-shot-{os.getpid()}-{next(COUNT)}.png')
    try:
        ask('Shot', 'tais', h, tuple(int(x) for x in box), f, secs=8)
        with Image.open(f) as im: return im.convert('RGBA')
    finally: pathlib.Path(f).unlink(missing_ok=True)
def points(im, w, t):  # as BGRX, in the measure of the desktop: a fine screen has more points than that
    if im.size != (w, t): im = im.resize((w, t))
    return im.tobytes('raw', 'BGRA')
def grab(x, y, w, t):  # what lies beyond the edge of the screen is black
    from PIL import Image
    W, H = now()['size']; a, b, c, d = max(x, 0), max(y, 0), min(x + w, W), min(y + t, H)
    if c <= a or d <= b: return bytes(4 * w * t)
    im = shot(0, (a, b, c - a, d - b))
    if (a, b, c, d) == (x, y, x + w, y + t): return points(im, w, t)
    out = Image.new('RGBA', (w, t), 'black'); out.paste(im if im.size == (c - a, d - b) else im.resize((c - a, d - b)), (a - x, b - y)); return points(out, w, t)
def picture(h):
    if h == SHELL: s = win(h); return s.w, s.t, grab(*s.box)
    s = win(h); d = now()['all_'].get(h)
    if not s or s.small or not d or not s.w or not s.t: return None  # one that has only just come up has no size yet
    try: im = shot(h, ())
    except OSError: return None
    k = im.width / max(1, d['all'][2]); x, y = s.x - d['all'][0], s.y - d['all'][1]; return s.w, s.t, points(im.crop([round(v * k) for v in (x, y, x + s.w, y + s.t)]), s.w, s.t)

# ---- controls. A program knows only where they lie in its own window
def as_large(s, b): d = now()['all_'].get(s.h); return bool(d) and (S.near(d['box'][2:], b[2:], 2) or S.near(d['all'][2:], b[2:], 2))  # with its shadow or without
def lies_there(s, k, b): return as_large(s, b) and not any(v[0] == k for h, v in S.TOPS.items() if h != s.h)  # of two windows with the same name each has a control of its own
def tops(h, secs=2.0):
    if h != SHELL:
        new = h not in S.TOPS; t = TOPS_(h, secs)
        if new and t and (s := win(h)) and s.kind == 'window' and S.ROLE.get((S.ask([(*t[0], S.ACC, 'GetRole', '', ())], secs)[0] or [0])[0]) == 'dialog': ASKING.add(h); SEEN[2] = None; [k.pop(h, None) for k in S.KNOWN if k is not S.TOPS]
        return t
    if h not in S.TOPS:
        with S.line_open() as b: S.TOPS[h] = next(([k, win(h).pid, 0, 0] for a in S.programs(b, secs).get(win(h).pid, []) for r in b.ask([(*a, S.ACC, 'GetChildren', '', ())], secs) if r for k in map(tuple, r[0]) if k[1] != S.NONE), None)
    return [S.TOPS[h][0]] if S.TOPS[h] else S.TOPS.pop(h) or []
def at(x, y, h, raw=False): return None if h == SHELL else AT_(x, y, h, raw)  # it names the first of its layers, which are all as large as the screen: nobody can tell then
@functools.cache
def fills(p):  # the shift of what stands in an open menu of this process, by its first and its last entry: the menu is a window, and together they are as large as it is
    def how(off, r):
        a, z = (x[0] if x else None for x in r) if len(r) == 2 else (None, None)
        if not a or not z: return off
        x = min(a[0], z[0]); w, t = max(a[0] + a[2], z[0] + z[2]) - x, z[1] + z[3] - a[1]; s = min((s for s in stack() if s.kind == 'menu' and s.pid == p), key=lambda s: abs(s.w - w) + abs(s.t - t), default=None)
        return (s.x + (s.w - w) // 2 - x, s.y + (s.t - t) // 2 - a[1]) if s and abs(s.w - w) < 40 and abs(s.t - t) < 40 else off
    return how
def heirs(e, kids, role=''):  # GTK 3 counts the entries of an open menu from a corner that nobody else knows
    p = S.PROGRAMS.get(e[0]); up = lambda: [(s.w, s.t) for s in stack() if s.kind == 'menu' and s.pid == p]; end = PRESSED[0] + .4
    if role != 'menu' or not kids or S.gtk4(e) or S.of_qt(e) or not up() and (time.time() > end or not any(b and b[0][2] > 0 and b[0][0] > -20000 for b in S.ask([*map(S.lies, {kids[0], kids[len(kids) // 2], kids[-1]})]))): return HEIRS_(e, kids)
    while True:  # the program has it open and the desktop shows it a few hundredths of a second later, or the other way round
        me, *r = S.ask([*map(S.lies, (e, *kids))]); its = [(k, b[0]) for k, b in zip(kids, r) if b and b[0][2] > 0 and b[0][0] > -20000]
        if not its: return HEIRS_(e, kids)
        (a, (x, y, w, _)), (z, (x2, y2, w2, t2)) = its[0], its[-1]; size = max(x + w, x2 + w2) - min(x, x2), y2 + t2 - y
        if (whole := bool(me) and any(S.near(me[0][2:], b, 3) for b in up())) or any(S.near(size, b, 39) for b in up()) or time.time() > end: break
        time.sleep(.015)
    S.ASTRAY.update(dict.fromkeys(kids, (e, e, fills(p)) if whole else (a, z, fills(p)))); return kids  # a long list opens scrolled, so that its entry of now lies over the button: the list itself is as large as its window then, and its entries are not
def offset(h, s, k, secs):
    b = (S.ask([S.lies(k)], secs)[0] or [(0, 0, 0, 0)])[0]; d = now()['all_'].get(h); t = S.TOPS.get(h) or [0, 0]
    if h == SHELL: t[2:] = 0, 0; return
    if not d or b[2] < 2: return
    (x, y, w, u), (X, Y, W, U) = d['box'], d['all']  # as far as it can be seen, and with its shadow
    if S.near((W, U), b[2:], 2): x, y = X, Y
    elif not S.near((w, u), b[2:], 2): x, y = x + (w - b[2]) // 2, y + u - b[3] - max(0, (w - b[2]) // 2)  # only its inside, without the title that it draws itself
    t[2:] = x - b[0], y - b[1]
def wake():  # a dark screen comes on. One that wants a password goes on wanting it
    for d in (3, -3): send([('by', d, 0)]); time.sleep(.05)
def missing():
    r = now(True); out = [x for x in WAS_MISSING() if x.startswith(('controls', 'programs made'))]; return [*out, f'GNOME on Wayland, through the extension {UUID}: ok, {len(r["windows"])} windows', *([] if r['made'] == MADE else ['a newer extension is in place: sign out and in once'])]
WORDS = 'stack win there shown small big title owner pid core front under bring shut bare show place screen screens room answers bell open_menus idle by_hand pointer send learn held capsed grabbed write method cursor handed grab picture as_large lies_there tops heirs offset wake missing mute BY_HAND SHELL at'.split()
def take_over():  # from now on these words mean what they mean here, also for all of pc_linux.py that stands on them
    global BY_KEYS, WAS_MISSING, TOPS_, HEIRS_, AT_
    ready(); BY_KEYS, WAS_MISSING, TOPS_, HEIRS_, AT_ = S.write, S.missing, S.tops, S.heirs, S.at; S.DPI = 96
    for n in WORDS: setattr(S, n, globals()[n])
    S.screen()
