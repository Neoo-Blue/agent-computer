"""The eyes of pc on Linux and Mac: what pc_eyes.py is on Windows, under the same names: which windows there are, which controls are in them, where the cursor is, and what can be done with a control without the mouse.
The system itself is asked in pc_linux.py or pc_mac.py. An element there is anything that can be compared; here it gets a name to hold on to (Ref)."""
import re, sys, threading, time
if sys.platform == 'darwin': import pc_mac as S
else: import pc_linux as S

class Eyes(Exception):
    def __init__(self, code, text, sent=False): super().__init__(text); self.code, self.sent = code, sent
SAYS = {'TIMEOUT': 'the program did not answer in time', 'STALE_REF': 'that control is gone, look again', 'WINDOW_NOT_FOUND': 'that window is gone', 'ACTION_NOT_SUPPORTED': 'that control cannot do this'}
ASIDE = [lambda f, *a: f(*a)]; WHO = [lambda: 0]  # what others may do while an answer is waited for, and who asks
SAFE = [False]; OURS = [lambda: False]; PRESSED = ['']; FREEZES, AFTER, PIECED, STRAYS, PARTED, ALWAYS = {}, {}, {}, {}, {}, set()  # what pc keeps about programs of Windows that must be read with care. Here there are none so far
def _noted(): pass
def for_good(k): return False
def brought_down(app): pass
def _built(h): return S.pid(h), ()
def _parts(h): return []
def _shown_inside(top, home): return False
def get_ready(): S.listening()
def asked(f, *a):  # a question to a program, with the errors that pc knows
    try: return ASIDE[0](f, *a)
    except TimeoutError: raise Eyes('TIMEOUT', SAYS['TIMEOUT']) from None
    except (OSError, EOFError) as e: raise Eyes('ACTION_FAILED', f'what this system tells about controls cannot be reached: {e}') from None

# ---- windows
def _box(b): return {'x': b[0], 'y': b[1], 'width': max(b[2], 0), 'height': max(b[3], 0)}
def _handles(): return [s.h for s in S.stack()]  # from the top of the stack down
def box(h): s = S.win(h); return _box(s.box if s else (0, 0, 0, 0))
def windows():
    """The windows a person means: the front one first, then from the top of the stack down."""
    import pc_hands_else as H; front, out = S.front(), []
    front = H.dialog_over(front) or front  # a dialog that this window waits for: the next answer is for that one, also when the keys still go to the window below. After a complaint has been answered, Xfce gives them back to the wrong one
    for s in S.stack():
        if s.kind not in ('window', 'dialog') and not (s.kind == 'tool' and (s.title or s.h == front)): continue
        out.append({'id': f'w-{s.h}', 'app_name': s.app, 'title': s.title, 'pid': s.pid, 'bounds': _box(s.box), 'is_focused': s.h == front, 'visible': True, 'minimized': s.small, 'accessible': True, 'hwnd': s.h, 'cls': H.cls(s.h)})
    return sorted(out, key=lambda w: not w['is_focused'])
def drawn_in(h): return [list(_walk([e], h, 60, time.monotonic() + .6)) for e in getattr(S, 'inner', lambda h: [])(h)]  # what stands in the dialogs that are drawn into this window
def _hint(s): return s.kind == 'hint' or s.kind == 'menu' and hasattr(S, 'mute') and S.mute(s.h)
def popups(pid): return [s.h for s in S.stack() if s.kind == 'menu' and s.pid == pid and not _hint(s)]  # open menus and drop-down lists of a process, the topmost first
def open_menus(pid): return popups(pid)  # on Windows popups() tells floating tools as well
def hints(pid): return [s.h for s in S.stack() if s.pid == pid and _hint(s)]  # the little explanations that come up under the pointer
def a_hint(h): return False  # popups() leaves them out
def _belongs(k, h):  # was the window K called up by the window H?
    for _ in range(5):
        if not k or k == h: return bool(k)
        k = S.owner(k)
    return False
def clear(h, own=False):  # nothing lies over it and all of it is on the screen: what the screen shows there is this window. OWN: with whatever belongs to it and lies on it, a menu, a dialog
    X, Y, W, T = S.screen(); me = S.win(h)
    if not me or me.small or me.x < X or me.y < Y or me.x + me.w > X + W or me.y + me.t > Y + T: return False
    for s in S.stack():
        if s.h == h: return True
        if s.small or s.kind == 'hint' or own and (s.pid == me.pid and s.kind == 'menu' or _belongs(s.h, h)): continue
        w, t = min(me.x + me.w, s.x + s.w) - max(me.x, s.x), min(me.y + me.t, s.y + s.t) - max(me.y, s.y)
        if w > 0 and t > 0 and w * t > 200: return False
    return False

# ---- reading a whole window
class Nodes(list):
    took = 0  # seconds that the reading needed
    cut = ''  # 'limit' or 'time' when there is more than what was read
    strays = False
    long = ()  # lists so long that only what is in sight was read of them
class Ref(str):  # a name for a control that holds on to the control itself
    def __new__(cls, name, element, window): r = super().__new__(cls, name); r.element, r.window = element, window; return r
COUNT = [0]
def _ref(e, h): COUNT[0] += 1; return Ref(f'u{COUNT[0]}', e, h)
def _find(ref):
    if not isinstance(ref, Ref): raise Eyes('INVALID_ARGS', f'"{str(ref)[:40]}" is not a reference from tree(), find() or focused()')
    return ref.element, ref.window
def _handle(hwnd):  # 123 or 'w-123'
    n = str(hwnd).removeprefix('w-')
    if not n.isdecimal() or not int(n): raise Eyes('INVALID_ARGS', f'"{str(hwnd)[:40]}" is not a window')
    if not S.there(int(n)): raise Eyes('WINDOW_NOT_FOUND', SAYS['WINDOW_NOT_FOUND'])
    return int(n)
INTERACTIVE = {'button', 'cell', 'checkbox', 'combobox', 'incrementor', 'link', 'listbox', 'menubutton', 'menuitem', 'option', 'radiobutton', 'slider', 'switch', 'tab', 'textfield', 'treeitem', 'menu'}
MEMORY = re.compile(r' - [^-]{4,30} - [\d.,]+ [KMG]B$')  # Chrome says behind the name of a tab how much memory it takes
KEYS_BEHIND = re.compile(r'(.*\S)\s+((?:(?:Ctrl|Strg|Alt|Shift|Umschalt|Meta)\+)+[^\s+]+|F\d\d?|Del|Ins|Esc|Backspace|PgUp|PgDown)$')
KEY_TOLD = re.compile(r'(?:^|\n)\s*Shortcut(?: keys?)?:\s*([^\n]{1,24})|[(\[]((?:(?:Ctrl|Strg|Alt|Shift|Umschalt|Super|Meta)\+)+\S|(?:(?:Ctrl|Strg|Alt|Shift|Umschalt|Super|Meta)\+)*(?:[A-Z]|[^\w\s()\[\]]|\d|F\d\d?|Space|Home|End|Tab|Page[_ ]?(?:Up|Down)|Ins(?:ert)?|Del(?:ete)?|Esc(?:ape)?|Backspace|Return|Enter))(?:, [^()\n]{1,24})?[)\]]\s*(?:$|\n)')  # how the explanation of a tool names its keys
KEYS_IN = re.compile(r'(.*\w)\s*[(\[]((?:(?:Ctrl|Strg|Alt|Shift|Umschalt|Super)\+)+[^\s+]+|F\d\d?|Del(?:ete)?|Esc(?:ape)?|Backspace)[)\]]$')  # New tab (Ctrl+T)
def _finish(n, full):  # what only this side knows: which shortcut stands in the name, and the words that pc expects
    if n['role'] == 'tab' and n['name']: n['name'] = MEMORY.sub('', n['name'])
    if n['role'] == 'menuitem' and (m := KEYS_BEHIND.match(n['name'] or '')) or n['role'] in ('button', 'switch', 'menubutton') and (m := KEYS_IN.match(n['name'] or '')): n['name'] = m[1]; full and n.update(keys=n.get('keys') or m[2])
    if n['role'] == 'switch' and {'collapsed', 'expanded'} & set(n['states']) and n['name'] and (b := n['bounds'])['width'] > 8 * b['height'] > 0: b['width'] = min(b['width'], int((1.5 + .5 * len(n['name'])) * b['height']))  # a part that folds out: only its arrow and its words take a click, not the empty line behind them
    t = n.pop('says', None)
    if full: n.setdefault('keys', None); n.setdefault('letters', None); n.setdefault('most', None)
    if full and n['role'] in TOOLS and (t or n['name']):
        plain = lambda s: re.sub(r'\W+', ' ', s or '').lower().strip(); m = KEY_TOLD.search(t or '') or KEY_TOLD.search(n['name'] or ''); n['keys'] = n['keys'] or m and (m[1] or m[2]); t = re.sub(r'\s+', ' ', KEY_TOLD.sub(' ', t or '')).strip(' .')
        if n['name'] and t.lower().startswith(n['name'].lower()): t = t[len(n['name']):].strip(' .:')
        if t and plain(t) not in plain(n['name']): n['says'] = t[:200]  # what it is there for, and how it is used
    return n
def _useful(n): return n['role'] in INTERACTIVE or bool(set(n['available_actions']) - {'ScrollTo', 'SetFocus', 'Scroll'})
VAST = lambda n: not 0 <= n <= 40000  # so many things lie only in a spreadsheet
def _walk(tops, h, limit, end, full=False, everything=False, menus=False, keep=lambda n: True, sight=False, cells=True):
    """All that lies below these elements, asked level by level and written down in reading order. Of a page what can be seen comes first, for a long one has far more parts than LIMIT. SIGHT: nothing else of it. CELLS False: not those of a spreadsheet"""
    off = S.shift(h); got = {}; under = {}; panes = set(); level = list(tops); out = Nodes(); seen = set(level); shows, later = {}, []; drops = set()  # DROPS: on Wayland Firefox paints an open list into its own window
    while level:
        left = end - time.monotonic()
        if left <= .02 or len(got) >= limit: out.cut = 'time' if left <= .02 else 'limit'; break
        try: r = S.look(level, full, left, off, bool(menus), panes=panes)
        except TimeoutError:
            if not got: raise
            out.cut = 'time'; break
        deeper = []; open_ = [n['bounds'] for n, _ in r if n and n['cls'] == '28' and 'offscreen' not in n['states']]
        for e, (n, kids) in zip(level, r):
            if not n or n['cls'] == '28' and 'offscreen' in n['states'] and n['bounds'] in open_: continue  # a tab of Firefox behind the one that is open: it lies in the same place
            lists = isinstance(menus, list) and n['role'] in ('document', 'table', 'list', 'listbox', 'tree', 'canvas', 'textfield', 'dialog') and e not in tops  # no menu bar in there. But the open list of a page in Firefox hangs below a combobox
            if n['cls'] == '95' and e not in shows and not lists and hasattr(S, 'sees'): shows.update(S.sees(e) or {})
            first = shows.get(e)
            if n.pop('long', False): out.long += e,; kids = first if first is not None else [] if lists or 'offscreen' in n['states'] or not cells and VAST(n['n']) else S.in_sight(e, off, min(.8, max(.1, end - time.monotonic())))  # of thousands only those that can be seen. GIMP needs a second to tell the 2127 of a list that nobody sees
            if n['role'] == 'combobox' and hasattr(S, 'SHELL') and S.kit(h) == 'Gecko': drops.update(kids)
            if n['role'] in ('menu', 'menuitem') and e not in tops and e not in drops and (not menus or isinstance(menus, list) and not {'selected', 'expanded', 'focused'} & {*n['states']} and not any(_opened_by(n['bounds'], b) for b in menus)): kids = []
            if lists: kids = []  # what is in a closed menu nobody sees, though some say it can be seen. An open one is a window of its own
            got[e] = n; under[e] = kids = [k for k in kids if k not in seen]; seen.update(kids); first = kids if first is None else {*first}; deeper += [k for k in kids if k in first] if first is not kids else kids; later += [k for k in kids if k not in first] if first is not kids and not sight else []
            if n['cls'] == '49' and 'offscreen' not in n['states'] or e in panes and n['role'] not in ('tab', 'tablist'): panes.update(kids)
        level = deeper[:limit]
        if not level: level, later = later[:limit], []
    bars = [e for e, n in got.items() if n['role'] == 'menubar']; hidden = [e for e in bars if 'offscreen' in got[e]['states']]  # LibreOffice tells of its menu bar twice: as GTK shows it, and as it would paint it itself, which nobody sees
    if len(hidden) < len(bars): got = {e: n for e, n in got.items() if e not in hidden}
    if hasattr(S, 'cut_off') and not menus: S.cut_off(got, under)
    _flow(got, under, off, max(.05, min(1, end - time.monotonic())))
    if hasattr(S, 'remarks'): _tools(got, under, full)
    for e, n in got.items(): n['role'] == 'group' and n['name'] and _alone(e, n['name'], got, under)
    _unfolding(got, under)
    for e, n in got.items():
        _whole(e, n, got, under); n.get('by') in got and _called(n, got)
        if n['cls'] == '12' and n['name']:  # the parts of a date. In Chrome each is called "Month Birthday", in Firefox only "Month"
            row = list(under.get(e, ()))
            for k in row:
                if k in got: row += under.get(k, ()); q = got[k]; q['role'] in ('incrementor', 'textfield') and q['name'] and n['name'] not in q['name'] and q.update(name=f"{q['name']} {n['name']}")
        if n['role'] != 'cell': continue
        if n['value'] == n['name']: n['value'] = None
        some = [k for k in under.get(e, ()) if k in got and got[k]['role'] == 'cell' and got[k]['name']]  # a cell of several parts, a picture and a word: one thing for whoever looks
        if len(some) == 1 and (not n['name'] or n['name'] == got[some[0]]['name']): n['name'] = got[some[0]]['name']; n['value'] = got[some[0]]['value'] if got[some[0]]['value'] != n['name'] else None; under[e] = [k for k in under[e] if k in got and got[k]['role'] != 'cell']
        elif some: under[e] = [k for k in under[e] if k in some or k in got and got[k]['role'] != 'cell']
    stack = [(e, 0, None) for e in reversed(tops)]
    while stack:
        e, depth, up = stack.pop(); n = got.get(e)
        if not n: continue
        use = _useful(n); p = up if n['role'] in ('switch', 'button', 'checkbox') and n['name'] else None
        while p is not None and (out[p]['role'], out[p]['name']) != (n['role'], n['name']): p = out[p]['up']
        if (use or everything or n['value'] or n['name'] or n['role'] == 'window') and p is None and keep(n):  # the switch in a line of that name, which is a switch itself: one thing
            [n.pop(k, None) for k in ('ifs', 'n', 'by')]; n.update(ref_id=_ref(n.pop('own', e), h) if use or n['role'] == 'document' or full and n['role'] == 'scrollbar' else None, depth=depth, up=up); out.append(_finish(n, full)); up, depth = len(out) - 1, depth + 1
        stack += [(k, depth, up) for k in reversed(under.get(e, ()))]
    return out
TOOLS = ('button', 'switch', 'menubutton', 'radiobutton', 'checkbox'); GIVEN = {}  # a control without a name -> how the tool around it is called
def _tools(got, under, full=False):  # GTK 2 and 3 write what explains a tool on the thing around its button. In GIMP and Gnumeric that is the only name such a button has, and in Pinta it says how the tool is used
    up = {k: e for e, ks in under.items() for k in ks}; way = {}
    for e, n in got.items():
        k = e; ps = []
        while (not n['name'] or full and not n.get('says')) and n['role'] in TOOLS and n['bounds']['width'] and 'offscreen' not in n['states'] and len(ps) < 3 and (q := up.get(k)) in got and got[q]['role'] == 'group' and got[q]['n'] < 3: ps.append((q, under[q].index(k))); k = q
        if ps: way[e] = ps
    if not way: return
    all_ = list({q for ps in way.values() for q, _ in ps})
    try: said = dict(zip(all_, S.remarks(all_)))
    except TimeoutError: return
    len(GIVEN) > 5000 and GIVEN.clear()
    for e, ps in way.items():
        j = next((j for j, (q, _) in enumerate(ps) if said[q]), None)
        if j is None: continue
        n = got[e]; a, b = S.headed(said[ps[j][0]]); x, _, y = a.partition(': ')
        if n['name']: n['says'] = said[ps[j][0]]; continue
        if y.count(' ') > 1 and len(x) < 40: a, b = x, f'{y}\n{b}'  # Move Tool: Move layers, selections, and other objects
        n['name'] = GIVEN[e] = f'{a}, more' if any(i for _, i in ps[:j + 1]) else a; n['says'] = b  # the second button of such a tool is the arrow that unfolds the rest of it
def _alone(e, name, got, under):  # a field without a name in a group that has one, and nothing else in there but the arrow that unfolds its list: LibreOffice's fonts and their size
    row, its = [*under.get(e, ())], []
    while row and len(its) < 3:
        if q := got.get(k := row.pop()): row += under.get(k, ()); (q['name'] or q['role'] in INTERACTIVE) and its.append(q)
    fields = [q for q in its if q['role'] in ('textfield', 'combobox', 'incrementor')]
    if len(fields) == 1 and len(its) < 3 and not any(q['name'] for q in its): [q.update(name=name if q is fields[0] else f'{name}, more') for q in its]
def _unfolding(got, under):  # the lists of LibreOffice are made of a button that stays down and a line to type in, which most of the time lies hidden behind it. It tells only the button, without a name: the words before it in its row are its name, or those right above it
    its = [e for e, n in got.items() if n['role'] == 'switch' and not n['name'] and not under.get(e) and n['bounds']['width'] > 2.5 * n['bounds']['height'] > 0]
    if not its: return
    up = {k: e for e, ks in under.items() for k in ks}
    for e in its:
        n = got[e]; b = n['bounds']; p = up.get(e); q = got.get(p)
        if not q or q['role'] != 'group' or q['name'] or q['n'] < 2 or q['bounds'] != b: continue
        n['role'] = 'combobox'; n['unsaid'] = True; n['states'] = [x for x in n['states'] if x != 'checked'] + ['expanded' if 'checked' in n['states'] else 'collapsed']; n['available_actions'] = [a for a in n['available_actions'] if a != 'Toggle']
        near = [got[k] for j in under.get(up.get(p), ()) for k in (j, *under.get(j, ())) if k in got and got[k]['bounds']['width'] and 'offscreen' not in got[k]['states'] and (got[k]['name'] or got[k]['role'] in INTERACTIVE)]
        row = [(b['x'] - o['x'] - o['width'], c) for c in near for o in (c['bounds'],) if o['y'] <= b['y'] + b['height'] / 2 < o['y'] + o['height'] and o['x'] + o['width'] <= b['x'] + 2]; over = [(b['y'] - o['y'] - o['height'], c) for c in near for o in (c['bounds'],) if abs(o['x'] - b['x']) < 20 and -2 <= b['y'] - o['y'] - o['height'] < b['height']]
        n['name'] = next((c['name'] for ones in (row, over) if ones for _, c in [min(ones, key=lambda x: x[0])] if c['role'] == 'statictext'), None)
def _called(n, got):  # Audacity 2.4 says of a field that the words one row higher belong to it. What stands neither in its row nor in its column is not its name: then the words right before it are
    a, b = n['bounds'], got[n['by']]['bounds']; one = lambda p, q, k, s: p[k] < q[k] + q[s] and q[k] < p[k] + p[s]
    if not a['width'] or not b['width'] or one(a, b, 'y', 'height') or one(a, b, 'x', 'width'): return
    own = [q for q in got.values() if q['role'] == 'statictext' and q['name'] and one(a, q['bounds'], 'y', 'height') and 0 <= a['x'] - q['bounds']['x'] - q['bounds']['width'] < 60]
    if own: n['name'] = max(own, key=lambda q: q['bounds']['x'])['name']
KEYS = re.compile(r'((Ctrl|Strg|Alt|Shift|Umschalt|Super|Meta)\+)+\S.{0,9}|F\d\d?|Del(ete)?|Ins(ert)?|Backspace|Menu')
def _whole(e, n, got, under):  # what GTK 4 tells in pieces: a button that unfolds something has the true one in it, and an entry of a menu a label with its keys
    ks = [k for k in under.get(e, ()) if k in got]
    if n['role'] == 'button' and ks and ((i := got[ks[0]])['role'] == 'button' or i['role'] == 'switch' and 'haspopup' in i['states']): n['role'] = 'menubutton'; n['name'] = n['name'] or i['name']; n['states'] = [*dict.fromkeys(n['states'] + ['expanded' if x == 'checked' else x for x in i['states']])]; n['available_actions'] = [*dict.fromkeys(n['available_actions'] + got[ks[0]]['available_actions'])]; n['own'] = ks[0]; under[e] = [*under.get(ks[0], ()), *ks[1:]]
    if n['role'] in ('option', 'treeitem') and not n['name'] and not n['value'] and ks and hasattr(S, 'gtk4') and S.gtk4(e):  # an entry of a list goes by the words in it
        row, says = list(ks), []
        while row and len(says) < 3:
            q = got.get(k := row.pop(0)); row = [*under.get(k, ()), *row]
            if q and q['role'] == 'statictext' and q['name']: says.append(q['name'])
        n['name'] = ', '.join(says) or None
    if n['role'] == 'menuitem' and (k := next((k for k in ks if got[k]['role'] == 'statictext' and KEYS.fullmatch(got[k]['name'] or '')), None)): n['keys'] = got[k]['name']; under[e] = [x for x in ks if x != k]
def untold(ref_id):  # does nobody tell whether this box is ticked? GTK 3 keeps it to itself for every line of a menu behind a button
    e, h = _find(ref_id)
    def work():
        x = e
        for _ in range(14 if hasattr(S, 'folds') and S.kit(h) == 'gtk' else 0):
            if not (x := S.parent(x)): return False
            if (n := S.look([x], False, 1, (0, 0), True)[0][0]) and n['role'] in ('switch', 'window'): return n['role'] == 'switch'
        return False
    try: return asked(work)
    except Eyes: return False
def behind(hwnd, nodes, secs=1.5):
    """The menus that lie behind a button of the window, as the programs of GNOME have them, without opening one: [(the button, one of NODES; [(entry, [the entries of the same menu that lead to it])])]"""
    if not hasattr(S, 'folds'): return []
    h = _handle(hwnd); own = {n['ref_id'].element: n for n in nodes if n.get('ref_id') and n['role'] in ('button', 'switch', 'menubutton', 'splitbutton') and n['name']}; end = time.monotonic() + secs
    def work():
        out = []
        for e, m in S.folds(h, list(own)).items():
            if e not in own: continue  # it belongs to a part of the window that is not to be seen now
            got, under, level = {}, {}, [m]
            while level and (left := end - time.monotonic()) > .02:
                r = S.look(level, True, left, S.shift(h), True); [(got.__setitem__(x, n), under.__setitem__(x, [k for k in ks if k not in got])) for x, (n, ks) in zip(level, r) if n]; level = [k for x in level for k in under.get(x, ())]
            def rows(x, way):
                rs, had = [], {}
                for k in under.get(x, ()):
                    if not (n := got.get(k)): continue
                    if n['role'] in INTERACTIVE and n['name']: _whole(k, n, got, under); [n.pop(q, None) for q in ('ifs', 'n', 'long', 'flow', 'own')]; n.update(ref_id=_ref(k, h), depth=0, up=None, letters=None, keys=n.get('keys') if n['role'] == 'menuitem' else None); new = [(n, way)]
                    elif (new := rows(k, way)) and new[0][0]['name'] in had and len(new) > 1: head = new[0][0]['name']; new = [(a, [*had[head], head, *w[len(way):]]) for a, w in new[1:]]  # a page of its own, on which the first line leads back to the entry of that name
                    rs += new; [had.setdefault(a['name'], w) for a, w in new]
                return rs
            out.append((own[e], [(_finish(n, True), way) for n, way in rows(m, [])]))
        return out
    try: return asked(work)
    except Eyes: return []
WORDS = ('statictext', 'link', 'button', 'cell', 'column', 'option', 'switch', 'tab', 'checkbox', 'radiobutton', 'menubutton', 'menuitem', 'treeitem')
def _flow(got, under, off=(0, 0), secs=1.0):
    """A sentence with links in it: one text with the names of the links where they stand, and each link once more by itself, for it can be pressed. What only repeats the words of the thing it lies in is left out.
    With a field or a button in it the pieces stay as they are, each in its own place: the words beside a field are its name."""
    mixed = set(); plain = lambda t: ' '.join((t or '').split()); loose = []; within = lambda k: got[k]['name'] or ' '.join(filter(None, (within(x) for x in under.get(k, ()) if x in got and x != k)))  # words in a font of their own are a thing of their own
    for e in reversed(list(got)):
        n = got[e]; flow = n.pop('flow', None); ks = [k for k in under.get(e, ()) if k in got]
        if not ks: continue
        if any(k in mixed or got[k]['role'] not in ('link', 'statictext', 'image') for k in ks): mixed.add(e)
        if flow:
            own = [k for k in under[e] if k not in got or got[k]['cls'] != '116']; parts = flow.split('\ufffc')
            if e in mixed and len(own) == len(under[e]) == len(parts) - 1: loose += [(e, i, len('\ufffc'.join(parts[:i])) + bool(i) + len(p) - len(p.lstrip()), p.strip()) for i, p in enumerate(parts) if p.strip()]  # Firefox does not tell the words between the fields one by one
            if e in mixed or not flow.strip('\ufffc \n\xa0\u2022'): n['name'] = None
            elif len(own) == len(parts) - 1: n['name'] = plain(''.join(a + b for a, b in zip(parts, [*(within(k) if k in got else '' for k in own), ''])))[:2048].strip(' \u2022') or None
        if n['name'] and e not in mixed and (flow or n['role'] in WORDS): name = plain(n['name']); under[e] = [k for k in under[e] if k in got and not (got[k]['role'] == 'statictext' and not any(x in got for x in under.get(k, ())) and plain(got[k]['name']) in name)]
    more = {}
    for (e, i, a, t), b in zip(loose, S.pieces([(e, a, a + len(t)) for e, _, a, t in loose], off, secs) if loose else ()):
        if b and b[2] > 0: k = e[0], f'{e[1]}#{i}'; got[k] = {'role': 'statictext', 'name': plain(t), 'value': None, 'states': [], 'bounds': _box(b), 'available_actions': [], 'aid': None, 'cls': '116'}; more.setdefault(e, {})[i] = k
    for e, ks in more.items(): old = under[e]; under[e] = [x for i in range(len(old) + 1) for x in (ks.get(i), old[i] if i < len(old) else None) if x]
def _hollow(nodes):  # browsers build the tree of a page only once somebody asks, and answer meanwhile with a page that has no name, no address and nothing in it
    pages = [i for i, n in enumerate(nodes) if n['aid'] == 'RootWebArea']; return bool(pages) and not any(nodes[i]['name'] or nodes[i]['value'] or any(n['up'] == i for n in nodes) for i in pages)
def _opened_by(b, m):  # does the open menu M hang on this word or entry, or is it that menu itself? A word in a GTK 2 bar says that it is open only until something opens beyond its menu
    x, y, r, u = b['x'], b['y'], b['x'] + b['width'], b['y'] + b['height']; l, t, w, k = m
    return b['width'] > 0 and (max(abs(x - l), abs(y - t), abs(b['width'] - w), abs(b['height'] - k)) < 4 or abs(t - u) < 8 and (abs(l - x) < 4 or l < x and l + w > sum(S.screen()[::2]) - 8) or min(abs(l - r), abs(l + w - x)) < 12 and t - 12 < y < t + k)
def _menu(h, s, limit, end, full):  # a menu tells its entries as part of the window it belongs to: those that lie where it lies
    tops = S.tops(h)
    if tops: four = hasattr(S, 'gtk4') and S.gtk4(tops[0]); return _walk(tops, h, limit, end, full, menus=True, keep=lambda n: n['role'] != 'window' and not (four and 'offscreen' in n['states']))  # GTK 4 tells of all its pages
    out = Nodes(); l, t, r, u = s.x - 2, s.y - 2, s.x + s.w + 2, s.y + s.t + 2; lies = lambda n: (b := n['bounds'])['width'] > 0 and l <= b['x'] and t <= b['y'] and b['x'] + b['width'] <= r and b['y'] + b['height'] <= u
    own = S.owner(h); all_ = [v for v in S.stack() if v.pid == s.pid and v.kind in ('window', 'dialog', 'tool')]; all_ = [v for v in all_ if v.h == own] or all_
    boxes = [v.box for v in S.stack() if v.pid == s.pid and v.kind == 'menu']
    def its(ns):  # what the menu merely covers does not hang on it: the words of the bar when it has opened upwards, the buttons at the foot of the window
        def hangs(n):
            while n['up'] is not None:
                n = ns[n['up']]
                if n['role'] in ('menu', 'menuitem') or lies(n) and n['bounds']['width'] * n['bounds']['height'] > .5 * s.w * s.t: return True
        a = [i for i, n in enumerate(ns) if n['role'] in roles and lies(n) and (n['role'] == 'menu' or hangs(n))]; new = {i: j for j, i in enumerate(a)}; r = Nodes(ns[i] for i in a); r.cut, r.long = ns.cut, ns.long
        for n in r:
            n['states'] = [q for q in n['states'] if q != 'offscreen']  # it lies on a menu that hangs open: seen, whatever its program says. GTK 2 calls every entry hidden
            while n['up'] is not None and n['up'] not in new: n['up'] = ns[n['up']]['up']
            n['up'] = new.get(n['up']); n['depth'] = 0 if n['up'] is None else r[n['up']]['depth'] + 1
        return r
    for roles in (('menu', 'menuitem', 'separator'), ('menu', 'menuitem', 'option', 'treeitem', 'cell', 'separator', 'button', 'textfield')):  # GTK keeps the entries of an open menu below the word that opened it. Only without any the rest counts, for a toolbar may lie under the menu
        for v in all_:
            if not (tops := S.tops(v.h)): continue
            some = its(_walk(tops, v.h, limit, end, full, True, menus=boxes if len(roles) == 3 else False))
            if len(some) > len(out): out = some
        if any(n['role'] != 'separator' for n in out): break
    return out
def tree(hwnd, limit=4000, secs=4.0, view='useful', full=False):
    """The controls of a window: ref_id, role, name, value, states, bounds, available_actions, depth, aid, cls, up (place of the parent in the list).
    VIEW 'useful' leaves out layout without a name, a value or anything to do with it. FULL also asks for the shortcut of each (keys, letters). The list has .cut = 'limit' or 'time' when there is more."""
    if view not in ('useful', 'all', 'control', 'screen', 'buttons'): raise Eyes('INVALID_ARGS', f'there is no view "{view}"')
    h = _handle(hwnd); start = time.monotonic(); end = start + secs; s = S.win(h)
    if not s: raise Eyes('WINDOW_NOT_FOUND', SAYS['WINDOW_NOT_FOUND'])
    def work():
        if s.kind in ('menu', 'hint'): return _menu(h, s, limit, end, full) if S.tops(h) or not _hint(s) else Nodes()  # a little explanation has no entries. Not asked in _menu: GNOME finds out by that which of the two it is
        pause = .04
        while True:
            tops = S.tops(h, max(.1, end - time.monotonic())); o = hasattr(S, 'over') and S.over(h); r = _walk([o[0]] if o else tops, h, limit, end, full, view == 'all', keep=lambda n: n['role'] != 'group' or h != getattr(S, 'SHELL', 0), sight=view == 'screen', cells=view != 'buttons')  # what such a dialog covers can neither be read nor pressed
            if not _hollow(r) or time.monotonic() + pause > min(end - .3, start + 3.5): return r
            time.sleep(pause); pause *= 1.5
    r = asked(work)
    if not r and s.kind not in ('menu', 'hint'): r.append(_finish({'ref_id': None, 'role': 'window', 'name': s.title or None, 'value': None, 'states': [], 'bounds': _box(s.box), 'available_actions': [], 'aid': None, 'cls': s.cls, 'depth': 0, 'up': None}, full))  # it tells nothing of its controls
    if r and r[0]['role'] in ('window', 'dialog') and r[0]['depth'] == 0: r[0]['bounds'] = _box(s.box)  # without the shadow that some count in
    r.took = time.monotonic() - start; len(LONG) > 200 and LONG.clear(); LONG[h] = r.long; return r

def over(hwnd):  # the dialog that a program shows inside its window, over everything else there: (which one, its name), or None
    try: return hasattr(S, 'over') and asked(S.over, _handle(hwnd)) or None
    except Eyes: return None
# ---- one control
def _node(e, h, full=False, secs=1.0):
    r = S.look([e], full, secs, S.shift(h), True)
    if not r or not r[0][0]: return None
    n = r[0][0]; [n.pop(k, None) for k in ('ifs', 'n', 'long', 'by')]
    if not n['name'] and n['role'] in ('cell', 'option', 'treeitem') and (t := _walk([e], h, 40, time.monotonic() + secs)): n.update(name=t[0]['name'], value=t[0]['value'])  # it goes by the words in it, as in tree(): a file in the list of GNOME 42
    if not n['name'] and n['role'] in TOOLS: n['name'] = GIVEN.get(e)
    n.update(ref_id=_ref(e, h), depth=0, up=None); return _finish(n, full)
def focused(secs=1.0):
    """The control that has the keyboard: a node as in tree(), always with a ref_id, and with pid and hwnd (the window in front). None when nothing has it."""
    def work():
        e, h = S.focused(); n = _node(e, h, True, secs) if e else None
        if n and n['role'] == 'cell' and 'focused' not in n['states']: n['states'].append('focused')
        return n and {**n, 'pid': S.pid(h), 'hwnd': h}
    try: return asked(work)
    except Eyes: return None
def text_of(ref_id, secs=2.0):  # all the text in a control. '' when it is empty, None when it has none to give or hides it
    try: t = asked(S.text, _find(ref_id)[0]); return None if t is None else t.replace('\r\n', '\n').replace('\r', '\n')
    except Eyes: return None
def beginning(ref_id, most, secs=.4): t = text_of(ref_id, secs); return t and t[:most]
NO_PRESS = ('soffice', 'libreoffice')  # these fell when a control was pressed from outside: only with the mouse
WROTE = [0]  # when a text was last put into a field, which no key has done
def act(ref_id, what, value=None, secs=2.0):
    """press, set (needs VALUE), focus, select (with VALUE: the entry of that name), expand, collapse, show, back. 'ok' once the program took it, or an Eyes error. That is not yet proof that anything happened"""
    if what not in ('press', 'set', 'focus', 'select', 'expand', 'collapse', 'show', 'back'): raise Eyes('INVALID_ARGS', f'"{str(what)[:40]}" is not something to do: press set focus select expand collapse show back')
    if what == 'set' and value is None: raise Eyes('INVALID_ARGS', 'set needs a value')
    e, h = _find(ref_id); s = S.win(h); value = None if value is None else str(value)
    if s and time.monotonic() - S.SENT[0] < .5 and S.answers(h, .5): time.sleep(.02)  # what is done to a control goes another way than keys, and would overtake them
    def work():
        n = S.look([e], False, secs, (0, 0), True)[0][0]
        if not n: raise Eyes('STALE_REF', SAYS['STALE_REF'])
        if what in ('expand', 'collapse') and (what == 'expand' and 'expanded' or 'collapsed') in n['states']: return True
        if what in ('press', 'expand', 'collapse', 'select') and s and s.app.startswith(NO_PRESS): return False
        if what in ('press', 'expand') and getattr(S, 'BY_HAND', False) and (n['role'] in ('menubutton', 'combobox') or 'haspopup' in n['states'] or n['role'] == 'switch' and S.folds(h, [e]).get(e)): return False
        if what in ('press', 'set', 'select') and 'disabled' in n['states']: raise Eyes('ACTION_FAILED', 'that control is switched off right now')
        if what == 'select' and value is not None and n['name'] != value:
            for k in _walk([e], h, 800, time.monotonic() + secs, menus=True):
                if k['name'] == value and k['ref_id'] and k['ref_id'].element != e: return S.act(k['ref_id'].element, 'select') or S.act(k['ref_id'].element, 'press')
            raise Eyes('ELEMENT_NOT_FOUND', 'that list has no such entry')
        return S.act(e, what, value)
    if not asked(work): raise Eyes('ACTION_NOT_SUPPORTED', SAYS['ACTION_NOT_SUPPORTED'])
    if what == 'set': WROTE[0] = time.time()
    return 'ok'
def in_bar(ref_id):  # does this field stand in a bar with tools? Not one of a browser, where return leads somewhere
    e, h = _find(ref_id)
    try: return hasattr(S, 'in_bar') and S.kit(h) not in ('Gecko', 'Chromium') and asked(S.in_bar, e, h)
    except Eyes: return False
def page_of(ref_id):  # of a line of text that is a control of its own: the one that holds it and its neighbours. None: this is the whole text
    e, h = _find(ref_id)
    try: p = hasattr(S, 'page_of') and asked(S.page_of, e); return _ref(p, h) if p else None
    except Eyes: return None
def mark_text(ref_id, first, last='', nth=1, secs=3.0):
    """Marks these words in a text, the NTH place where they stand; with LAST everything from FIRST to there. The marked text. None: this control has no text that can be marked; a number: only so often do they stand there."""
    e, _ = _find(ref_id); t = asked(S.text, e)
    if t is None: return None
    a = z = -1
    for i in range(nth):
        m = re.compile(re.escape(first), re.I).search(t, a + 1)
        if not m: return i
        a, z = m.span()
    if last:
        if not (m := re.compile(re.escape(last), re.I).search(t, z)): return 0
        z = m.end()
    return t[a:z] if asked(S.marks, e, a, z) else None
def marked(ref_id):  # from where to where the text in it is marked, or None
    try: return asked(S.marked, _find(ref_id)[0])
    except Eyes: return None
if sys.platform != 'darwin':
    def caret(ref_id, to=None):  # where the cursor stands in a text, or puts it there
        try: r = asked(S.caret, _find(ref_id)[0], to); return r and r[1] if to is None else r
        except Eyes: return None
def cell(ref_id, at=None, down=0, right=0, secs=1.0):
    """What one cell of a table holds: the one in row and column AT, or the one so many rows further down and columns further right of this one. With at='where' the (row, column) of this one. None when that cannot be told"""
    try: return asked(S.cell, _find(ref_id)[0], at, down, right)
    except Eyes: return None
def line_in_cell():  # is the cursor in a line of text that lies in a cell, as in the table of a letter? Return makes a new line there, and only tab leads on
    n = focused()
    try: e = n and n['ref_id'] and asked(S.parent, n['ref_id'].element); return bool(e and n['role'] in ('textfield', 'textarea') and (r := asked(lambda: S.look([e], False, .5, (0, 0), True))[0][0]) and r['role'] == 'cell')
    except Eyes: return False
def put_in(text):  # into the line of text that has the cursor, as one piece: typed, a program that corrects makes Fruit salad of fruit salad. False: that is not possible there
    n = focused()
    try: return bool(n and n['ref_id'] and asked(S.insert, n['ref_id'].element, text))
    except Eyes: return False
def kind(hwnd, number=50000, secs=1.0, most=80, whole=True):  # the buttons or the documents of a window. For the buttons all of it is read; what lies in a document is no part of the answer
    h = _handle(hwnd); t = tree(h, secs=secs, view='buttons') if number != 50030 else asked(lambda: _walk(S.tops(h), h, 4000, time.monotonic() + secs, menus=[])); return [n for n in t if n['role'] == ('document' if number == 50030 else 'button')][:most]
def inside(ref_id, secs=1.0, most=80):  # what lies in a control: the line to type into of a list, the entries of an open one
    e, h = _find(ref_id)
    try: r = asked(lambda: _walk([e], h, max(most, 200), time.monotonic() + secs, everything=True, menus=True))
    except Eyes: return []
    return [n for n in r if not n['ref_id'] or n['ref_id'].element != e][:most]
def file_at(ref_id):  # where the file or folder lies for which an entry of a list stands. None: that is not told. Only the Finder does
    try: return S.file_of(_find(ref_id)[0]) if hasattr(S, 'file_of') else None
    except (Eyes, TimeoutError): return None
def shelf(ref_id, other=None):  # what holds a control: the list of a file. With OTHER the nearest that holds both, whichever of them lies deeper: in the Finder every file lies in a small group of its own, and in GNOME's Files the row over the columns lies beside the list
    (e, h), o = _find(ref_id), other and _find(other)[0]
    try:
        if not other: return _ref(p, h) if (p := asked(S.parent, e)) else None
        a, b = [e], [o]
        for _ in range(6):
            for up, down in ((a, b), (b, a)):
                up.append(p := up[-1] and asked(S.parent, up[-1]))
                if p and p in down: return _ref(p, h)
    except Eyes: pass
def entries(ref_id, secs=2.0):  # all the entries of a drop-down list, open or not and however many. Each can be pressed as it is, also far out of sight
    e, h = _find(ref_id); end = time.monotonic() + secs
    def work():
        level, out = [e], []
        for _ in range(4):
            r = S.look(level, False, max(.05, end - time.monotonic()), (0, 0), True); kids = []
            for x, (n, ks) in zip(level, r):
                if n and x != e and n['role'] in ('menuitem', 'option', 'listitem', 'treeitem', 'cell') and n['name']: out.append((x, n))
                elif n: kids += S.all_in(x) if n.get('long') and n.get('n', 0) < 5000 and hasattr(S, 'all_in') else ks
            level = kids
            if not level: break
        return out
    try: r = asked(work)
    except Eyes: return []
    for x, n in r: [n.pop(k, None) for k in ('ifs', 'n', 'long', 'flow')]; n.update(ref_id=_ref(x, h), depth=0, up=None, closed=True, bounds=_box((0, 0, 0, 0)), states=[s for s in n['states'] if s != 'offscreen']); _finish(n, False)
    return [n for _, n in r]
LONG = {}  # the long lists of each window, as they were met when it was read last
def far(hwnd, secs=2.0, want=''):  # what lies in the long lists of a window that was just read, out of sight as well: [node]. act(ref, 'show') brings one into sight. Of a spreadsheet only the cell WANT
    if not hasattr(S, 'named_in'): return []
    h = _handle(hwnd)
    try: return [{'ref_id': _ref(x, h), 'role': 'cell', 'name': n[:2048], 'value': None, 'states': ['offscreen'], 'bounds': _box((0, 0, 0, 0)), 'available_actions': ['ScrollTo'], 'aid': None, 'cls': '', 'depth': 0, 'up': None} for e in LONG.get(h, ())[:3] for x, n in asked(S.named_in, e, secs * (2 if want else 1), 6000, want)]
    except Eyes: return []
CELL = re.compile(r'[A-Za-z]{1,3}[1-9]\d{0,6}')
def _cell(h, name, secs):  # a cell that can be seen, by its name: the spreadsheet that was met when the window was read last gives it at once, and the hundreds beside it need not be asked
    if not CELL.fullmatch(name) or not hasattr(S, 'vast'): return []
    try: its = asked(lambda: [_node(x, h, False, secs) for e in LONG.get(h, ())[:3] if S.vast(e) for x, _ in S.named_in(e, secs, 1, name)])
    except Eyes: return []
    return [n for n in its if n and 'offscreen' not in n['states'] and n['bounds']['width']]
def find(hwnd, name, secs=2.0, most=12, by='Name'):  # the controls of a window with exactly this name, upper and lower case alike
    if by == 'Name' and (its := _cell(_handle(hwnd), name, secs)): return its
    q = name.lower(); of = lambda t: [{**n, 'up': None, 'depth': 0} for n in t if (n['ref_id'] or n['aid'] == 'RootWebArea') and (n['name' if by == 'Name' else 'aid'] or '').lower() == q][:most]
    t = tree(hwnd, secs=secs, view='screen'); return of(t) or (of(tree(hwnd, secs=secs)) if any(n['cls'] == '95' for n in t) else [])  # of a page what can be seen is told at once. All the rest of it only when the name is not there
def entry(hwnd, names, secs=1.5):
    """The entry of a menu that nobody has opened: NAMES from the word in the bar down to its own. Programs here let it be pressed as it is, which takes neither the mouse nor any unfolding. None when there is no such thing, or when it is switched off: many a program looks only when the menu is opened at what can be used now"""
    import pc_hands_else as hands
    h = _handle(hwnd); bare = lambda s: (m[1] if (m := KEYS_BEHIND.match(s or '')) else s or '').lower().rstrip(' .\u2026')
    def work():
        if not getattr(S, 'presses', lambda h: True)(h): return None
        at = next((e for e, n in hands.bar(h) if bare(n['name']) == bare(names[0])), None); n = None
        for name in names[1:]:
            kids = S.look([at], False, secs, (0, 0), True)[0][1] if at else []; at = None
            for _ in range(2):  # some put another one in between that has no name
                r = S.look(kids, False, secs, (0, 0), True) if kids else []; hit = next(((e, m) for e, (m, _) in zip(kids, r) if m and m['role'] != 'separator' and bare(m['name']) == bare(name)), None)
                if hit: at, n = hit; break
                kids = [k for m, ks in r if m and not m['name'] for k in ks]
            if not at: return None
        return at, n
    try: got = asked(work)
    except Eyes: return None
    if not got or not got[1] or 'disabled' in got[1]['states'] or not got[1]['available_actions']: return None
    e, n = got; n.pop('ifs', None); n.pop('n', None); n.pop('long', None); n.pop('flow', None); n.update(ref_id=_ref(e, h), depth=0, up=None, closed=True, bounds=_box((0, 0, 0, 0))); return _finish(n, False)
def where(ref_id, secs=1.0):
    e, h = _find(ref_id); b = asked(S.box, e, S.shift(h))
    if not b: raise Eyes('STALE_REF', SAYS['STALE_REF'])
    return _box(b)
def at(x, y, aid=None, secs=1.0):  # the control under a point of the screen, with a reference; None when there is none. With AID the first one from there outwards that is called this
    def work():
        h = S.under(x, y); e = S.at(x, y, h) if h else None
        for _ in range(5):
            if not e: return None
            n = _node(e, h, False, secs)
            if n and (aid is None or n['aid'] == aid): return n
            e = S.parent(e)
    try: return asked(work)
    except Eyes: return None
def explains(ref_id):  # what comes up when the pointer rests on it, told by its program: nobody has to wait for that, nor to read it from the screen. '' when it does not tell it
    try: return asked(S.explains, _find(ref_id)[0])
    except Eyes: return ''
def now(ref_id, secs=1.0):  # how a control is at this moment, without looking for it again. None when it is gone
    try: e, h = _find(ref_id); return asked(_node, e, h, False, secs)
    except Eyes: return None
def same(a, b, secs=1.0): return isinstance(a, Ref) and isinstance(b, Ref) and a.element == b.element
def hits(ref_id, x, y, wait=.4):
    """Would a click at this point reach the control? Yes when it, something in it, or the box it lies in is there; no when something else lies over it. None when nobody can tell."""
    e, h = _find(ref_id)
    def climbs(a, b, levels):
        for _ in range(levels):
            if a == b: return True
            a = S.parent(a)
            if not a: return False
        return False
    def holds(k):  # what LibreOffice has from GTK, its fonts and their size, names another one as its parent than the group in which it lies
        row = [k] if hasattr(S, 'below') else []; ups = [e]
        while row and len(ups) < 12 and (p := S.parent(ups[-1])): ups.append(p)  # it is enough to come upon something that it lies in: its bar at the side has nine buttons, and each of them several parts
        for _ in range(8):
            row = [q for ks in S.below(row) for q in ks] if 0 < len(row) < 9 else []
            if any(q in ups for q in row): return True
        return False
    def work():
        u = S.under(x, y)
        if u and S.pid(u) != S.pid(h): return False
        if u != h: return False if u and (s := S.win(u)) and s.kind != 'menu' else None  # a menu on top of it, or in the place of it: nobody can tell. Any other window of this program covers it, such as the list of earlier entries that Firefox unfolds under a field
        if any(b[0] <= x < b[0] + b[2] and b[1] <= y < b[1] + b[3] and not climbs(e, k, 60) for k, b in getattr(S, 'unfolded_in', lambda h: [])(h)): return False
        f = S.at(x, y, h); new = hasattr(S, 'gtk4') and S.gtk4(e); f = f or new and S.at(x, y, h, True)
        if not f: return None
        if climbs(f, e, 9) or climbs(e, f, 5): return True
        if f in S.tops(h): return None  # the window itself: as long as a bubble hangs in it Chromium names that for every place of its page
        if new:  # GTK 4 tells of what lies around the whole list, and at times of another entry than the one that is there: that says nothing. Something small apart from it does, such as the note about the last move that GNOME's Files lays over its entries, as large as one of them
            a, b = (S.box(k, S.shift(h)) for k in (f, e))
            if not a or not b or a[0] <= b[0] and a[1] <= b[1] and a[0] + a[2] >= b[0] + b[2] and a[1] + a[3] >= b[1] + b[3]: return None
            m = 20 if a[0] < b[0] + b[2] and b[0] < a[0] + a[2] and a[1] < b[1] + b[3] and b[1] < a[1] + a[3] else 0; return False if a[0] - m <= x < a[0] + a[2] + m and a[1] - m <= y < a[1] + a[3] + m else None  # since 4.2 a box is told without the margins in it, up to 19 points. Another entry never lies over this one
        a, b = S.box(f), S.box(e)
        if not a or not b: return None
        both = max(min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0]), 0) * max(min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1]), 0); return b[2] * b[3] > 0 and both > .6 * b[2] * b[3] and (a[2] * a[3] < 2.5 * b[2] * b[3] or holds(f))
    try:
        while (r := asked(work)) is False and hasattr(S, 'SHELL') and time.monotonic() - S.SENT[0] < wait: time.sleep(.02)  # GNOME tells of a menu some hundredths of a second after the program that has opened it
        return r
    except Eyes: return None
