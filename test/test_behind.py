"""Menus that lie behind a button, as the programs of GNOME have them: what is in them is read without opening one, from trees made up here after gedit (GTK 3) and GNOME Text Editor (GTK 4).
And the arrow at the end of a line, the only sign that more lies behind it in GTK 3. Runs anywhere"""
import importlib.util, os, pathlib, sys, tempfile, types; sys.stdout.reconfigure(encoding='utf-8')
import numpy as np
from PIL import Image, ImageDraw
os.environ['PC_HOME'] = tempfile.mkdtemp(); os.environ['PC_NATIVE'] = 'off'; root = pathlib.Path(__file__).parents[1]; sys.path.insert(0, str(root)); bad = []
def check(name, ok, more=''): print('ok   ' if ok else 'WRONG', name, '' if ok else more); ok or bad.append(name)
way = check if os.name != 'nt' else lambda *a: None   # whole paths begin with / where this is used. On Windows they do not, and there is nothing to check
def tree(*rows):  # (depth, role, name) one below the other -> {element: (role, name, [its children])}
    all_, up = {}, []
    for i, (d, role, name) in enumerate(rows):
        all_[i] = role, name, []; del up[d:]
        if up: all_[up[-1]][2].append(i)
        up.append(i)
    return all_
FOUR = tree((0, 'window', 'Text Editor'), (1, 'button', 'Open'), (2, 'button', 'Open'), (1, 'button', ''), (2, 'button', 'View'), (3, 'menu', ''), (4, 'group', ''), (5, 'menuitem', 'Line Numbers'), (5, 'menuitem', 'Save As\u2026'), (6, 'statictext', 'Shift+Ctrl+S'), (5, 'menuitem', 'Spaces Per Tab'),
            (4, 'group', ''), (5, 'menuitem', 'Spaces Per Tab'), (5, 'menuitem', '2'), (5, 'menuitem', '4'))
THREE = tree((0, 'window', 'gedit'), (1, 'switch', 'Menu'), (1, 'group', ''), (2, 'button', 'New Window'), (2, 'button', 'View'), (1, 'button', 'New tab (Ctrl+T)'))
S = types.ModuleType('stand_in'); S.T = FOUR; S.FOLDS = {3: 5}
S.there = lambda h: True; S.shift = lambda h: (0, 0); S.folds = lambda h, es: {e: m for e, m in S.FOLDS.items() if e in es}
S.look = lambda es, *a, **k: [({'role': S.T[e][0], 'name': S.T[e][1], 'states': [], 'bounds': {'x': 0, 'y': 9 * e, 'width': 90, 'height': 9}, 'available_actions': [], 'value': None, 'cls': '95' if S.T[e][0] == 'document' else '0', 'n': len(S.T[e][2])}, S.T[e][2]) for e in es]; S.gtk4 = lambda e: False; S.kit = lambda h: 'GTK'; S.in_bar = lambda e, h: e == 7
sys.modules['pc_mac'] = sys.modules['pc_linux'] = S; import pc_eyes_else as E
def buttons(t): return [E._finish({'role': r, 'name': n or 'View', 'states': [], 'bounds': {'x': 0, 'y': 0, 'width': 30, 'height': 30}, 'ref_id': E._ref(e, 1)}, True) for e, (r, n, _) in t.items() if r in ('button', 'switch')]
got = E.behind(1, buttons(FOUR)); rows = [(n['name'], n['keys'], up) for n, up in got[0][1]] if got else []
check('what lies behind a button of GTK 4, with its keys and with the page behind one of its entries', rows == [('Line Numbers', None, []), ('Save As\u2026', 'Shift+Ctrl+S', []), ('Spaces Per Tab', None, []), ('2', None, ['Spaces Per Tab']), ('4', None, ['Spaces Per Tab'])], str(rows))
S.T, S.FOLDS = THREE, {1: 2}; bs = buttons(THREE); got = E.behind(1, bs); rows = [n['name'] for n, _ in got[0][1]] if got else []
check('and behind one of GTK 3', got and got[0][0]['name'] == 'Menu' and rows == ['New Window', 'View'], str(rows))
check('keys that stand in the name of a button', [(b['name'], b['keys']) for b in bs if b['name'].startswith('New tab')] == [('New tab', 'Ctrl+T')], str(bs))
def one(r, n, *states, **more): return {'role': r, 'name': n, 'value': None, 'states': [*states], 'available_actions': [], **more}
n = one('button', ''); E._whole(3, n, {4: one('button', 'View', available_actions=['Click'])}, {3: [4]}); check('a button in a button is one that unfolds something', (n['role'], n['name'], n['available_actions'], n['own']) == ('menubutton', 'View', ['Click'], 4), str(n))
n = one('button', 'Main Menu'); E._whole(3, n, {4: one('switch', 'Main Menu', 'haspopup', 'checked')}, {3: [4]}); check('.. and in a newer GTK 4 it is a switch that is in there', (n['role'], n['states'], n['own']) == ('menubutton', ['haspopup', 'expanded'], 4), str(n))
S.gtk4 = lambda e: True; n = one('option', None); E._whole(3, n, {4: one('group', None), 5: one('statictext', '5 minutes'), 6: one('statictext', 'short')}, {3: [4, 6], 4: [5]}); check('an entry of a list goes by the words in it', n['name'] == '5 minutes, short', str(n))
S.T, S.FOLDS = tree((0, 'window', 'Settings'), (1, 'switch', 'Blank'), (2, 'group', ''), (3, 'switch', 'Blank'), (1, 'switch', 'Delay'), (2, 'switch', 'Other')), {}; r = [n['name'] for n in E._walk([0], 1, 99, E.time.monotonic() + 9) if n['role'] == 'switch']; check('a switch in a line that is a switch of that name counts once', r == ['Blank', 'Delay', 'Other'], str(r))
S.T = tree((0, 'window', 'Sheet'), (1, 'group', 'Font Name'), (2, 'group', ''), (3, 'textfield', ''), (3, 'switch', ''), (1, 'group', 'Font Size'), (2, 'combobox', ''), (1, 'group', 'Margins'), (2, 'statictext', 'Left'), (2, 'textfield', ''), (1, 'group', 'Both'), (2, 'textfield', ''), (2, 'textfield', ''), (1, 'group', 'Name'), (2, 'textfield', 'First'), (1, 'group', 'Tools'), (2, 'switch', '')); r = [(n['role'], n['name'] or None) for n in E._walk([0], 1, 99, E.time.monotonic() + 9) if n['role'] in ('textfield', 'combobox', 'switch')]
check('a field without a name goes by that of the group in which it lies alone, and the arrow beside it unfolds its list. Where other words or a second field lie in it nobody knows', r == [('textfield', 'Font Name'), ('switch', 'Font Name, more'), ('combobox', 'Font Size'), ('textfield', None), ('textfield', None), ('textfield', None), ('textfield', 'First'), ('switch', None)], str(r))
S.T = tree((0, 'window', 'Slides'), (1, 'group', ''), (2, 'statictext', 'Format:'), (2, 'group', ''), (3, 'switch', ''), (2, 'statictext', 'Turned:'), (2, 'group', ''), (3, 'switch', ''), (2, 'statictext', 'Master:'), (2, 'group', ''), (3, 'switch', ''), (2, 'group', ''), (3, 'switch', ''), (2, 'group', ''), (3, 'switch', ''), (1, 'statictext', 'Far away')); look_ = S.look
AT = {2: (20, 10, 60, 20), 3: (120, 5, 190, 30), 4: (120, 5, 190, 30), 5: (20, 50, 60, 20), 6: (120, 45, 190, 30), 7: (120, 45, 190, 30), 8: (20, 90, 60, 20), 9: (20, 115, 190, 30), 10: (20, 115, 190, 30), 11: (20, 200, 190, 30), 12: (20, 200, 30, 30), 13: (20, 300, 190, 30), 14: (20, 300, 190, 30), 15: (0, 302, 15, 20)}
S.look = lambda es, *a, **k: [({**n, **({'bounds': dict(zip(('x', 'y', 'width', 'height'), AT[e]))} if e in AT else {}), 'n': 3 if n['role'] == 'group' and e != 13 else n['n'], **({'states': ['focused', 'checked'][:e - 5], 'available_actions': ['Click', 'Toggle']} if n['role'] == 'switch' else {})}, ks) for e, (n, ks) in zip(es, look_(es))]
its = [n for n in E._walk([0], 1, 99, E.time.monotonic() + 9) if n['role'] in ('combobox', 'switch')]; r = [(n['role'], n['name'] or None) for n in its]; S.look = look_
check('a list that unfolds is one also where LibreOffice tells of it only a button without a name, as large as what lies hidden behind it: it goes by the words before it in its row, or right above it. A small one, or one with nothing behind it, stays a button', r == [('combobox', 'Format:'), ('combobox', 'Turned:'), ('combobox', 'Master:'), ('switch', None), ('switch', None)], str(r))
r = [(n['states'], n['available_actions'], bool(n.get('unsaid'))) for n in its]; check('.. and such a list is folded up or hangs open, and is not on or off', r[:2] + r[3:4] == [(['focused', 'collapsed'], ['Click'], True), (['focused', 'expanded'], ['Click'], True), (['focused', 'checked'], ['Click', 'Toggle'], False)], str(r))
S.T = tree((0, 'window', 'Sheet'), (1, 'button', 'Save'), (1, 'table', 'Sheet1'), (2, 'cell', 'A1'), (2, 'cell', 'B2')); look_ = S.look; S.look = lambda es, *a, **k: [({**n, 'aid': None, 'long': True, 'n': 2 ** 31 - 1}, []) if n['role'] == 'table' else ({**n, 'aid': None}, ks) for n, ks in look_(es)]; asked_ = []
S.in_sight = lambda e, *a: asked_.append('all that shows') or [3, 4]; S.vast = lambda e, *a: e == 2; S.named_in = lambda e, secs=1, most=0, want='': asked_.append(want) or [(4, 'B2')] * (want.upper() == 'B2'); S.win, S.tops = lambda h: types.SimpleNamespace(kind='window', title='Sheet', box=(0, 0, 900, 700), cls=''), lambda h, *a: [0]
r = [[n['name'] for n in E.kind(1)], asked_[:]]; whole_ = [n['name'] for n in E.tree(1)]; asked_.clear(); r += [[(n['role'], n['name']) for n in E.find(1, x)] for x in ('b2', 'C9')] + [asked_[:], whole_]; S.look = look_; del S.in_sight, S.vast, S.named_in, S.win, S.tops; E.LONG.clear()
check('the cells of a sheet are no buttons, and one that is called by its name is asked for alone. Only when it is not to be seen all of them are read', r == [['Save'], [], [('cell', 'B2')], [], ['b2', 'C9', 'all that shows'], ['Sheet', 'Save', 'Sheet1', 'A1', 'B2']], str(r))
S.T = tree((0, 'window', 'Browser'), (1, 'document', 'A page'), (2, 'table', 'Prices')); r = [(n['name'], bool(n['ref_id'])) for n in E._walk([0], 1, 99, E.time.monotonic() + 9)]; check('a page can be asked for its text: a document has a reference as on Windows, what only holds something has none', r == [('Browser', False), ('A page', True), ('Prices', False)], str(r))
S.T = tree((0, 'window', 'Browser'), (1, 'document', 'Manual'), (2, 'group', 'Chapter 1'), (3, 'link', 'far 1'), (3, 'link', 'far 2'), (3, 'link', 'far 3'), (2, 'group', 'Chapter 2'), (3, 'group', 'Part'), (4, 'link', 'near')); S.sees = lambda e: {1: [6], 6: [7], 7: [8], 8: []}
r = [[n['name'] for n in E._walk([0], 1, limit, E.time.monotonic() + 9, sight=sight)] for limit, sight in ((6, False), (99, False), (99, True))]; whole = [n[1] for n in S.T.values()]; check('of a page with more parts than can be asked for, what can be seen is never missing. All of it comes in the order in which it stands there', 'near' in r[0] and len(r[0]) < 9 and r[1] == whole, str(r[:2]))
check('.. and when only that is wanted, nothing else is asked for', r[2] == ['Browser', 'Manual', 'Chapter 2', 'Part', 'near'], str(r[2])); del S.sees; r = [n['name'] for n in E._walk([0], 1, 99, E.time.monotonic() + 9, sight=True)]; check('where a page cannot be asked for that, all of it is read', r == whole, str(r))
tree_, views = E.tree, []; page9 = [{'ref_id': i, 'aid': '', 'name': n, 'cls': c, 'near': k} for i, (n, c, k) in enumerate((('Manual', '95', 1), ('Next', '88', 1), ('Next', '88', 0), ('Far', '88', 0)))]; E.tree = lambda h, secs=2, view='useful': views.append(view) or [n for n in page9 if n['near'] or view == 'useful']
r = [len(E.find(1, q)) for q in ('next', 'far', 'none')]; page9[0]['cls'] = '0'; r.append(len(E.find(1, 'far'))); E.tree = tree_; check('a name is looked for in what can be seen first, then in all of the page. In a window without a page it was all of it already', (r, views) == ([1, 1, 0, 0], ['screen', 'screen', 'useful', 'screen', 'useful', 'screen']), str((r, views)))
S.T = tree((0, 'window', 'Files'), (1, 'table', 'List View'), (2, 'cell', ''), (3, 'cell', ''), (3, 'cell', 'box'), (2, 'cell', '7 items')); r = [n['name'] for n in E._walk([0], 1, 99, E.time.monotonic() + 9) if n['role'] == 'cell'], E.now(E._ref(2, 1))['name']; check('a cell of a picture and a word goes by the word, also when it is asked alone: else nobody would know it again while its list slides', r == (['box', '7 items'], 'box'), str(r))
S.T = tree((0, 'window', 'Firefox'), (1, 'combobox', ''), (2, 'menu', 'Choose'), (3, 'menuitem', 'Climbing'), (1, 'list', ''), (2, 'menu', 'Far'), (3, 'menuitem', 'Away')); r = [n['name'] for n in E._walk([0], 1, 99, E.time.monotonic() + 9, menus=[(0, 18, 90, 9)]) if n['role'] == 'menuitem']; check('the open list of a page in Firefox hangs below a combobox of the browser', r == ['Climbing'], str(r))
S.T = tree((0, 'window', 'GIMP'), (1, 'group', ''), (2, 'group', ''), (3, 'switch', ''), (1, 'group', ''), (2, 'switch', ''), (2, 'switch', ''), (1, 'group', ''), (2, 'switch', 'Clone Stamp'), (1, 'button', '')); S.headed = lambda t: t.partition('\n')[::2]
told = {1: 'Paths Tool: Create and edit paths', 4: 'Undo the last action', 7: 'Clone Stamp\nShortcut key: L\n\nCtrl-left click to set origin, left click to paint.'}; S.remarks = lambda es: [told.get(e, '') for e in es]
r = [[(n['name'], n.get('keys'), n.get('says')) for n in E._walk([0], 1, 99, E.time.monotonic() + 9, full) if n['role'] in ('switch', 'button')] for full in (True, False)], E.now(E._ref(3, 1))['name']; del S.remarks
check('a tool goes by what explains it on the thing around its button, with its keys and its use: GIMP, Gnumeric, Pinta', r == ([[('Paths Tool', None, 'Create and edit paths'), ('Undo the last action', None, None), ('Undo the last action, more', None, None), ('Clone Stamp', 'L', 'Ctrl-left click to set origin, left click to paint'), ('', None, None)],
    [('Paths Tool', None, None), ('Undo the last action', None, None), ('Undo the last action, more', None, None), ('Clone Stamp', None, None), ('', None, None)]], 'Paths Tool'), str(r))
r = [m and (m[1] or m[2]) for m in map(E.KEY_TOLD.search, ('Create circles, ellipses, and arcs (E)', 'Zoom in or out (F3, Z)', 'Toggle snapping on/off (%)', 'Create a new document (Ctrl+N)', 'Rotate selection 90° (Ctrl+[)', 'Raise selection one step (Page Up)', 'Insert a formula (fx) here', 'Height (px)', 'Change the item grouping (hold down Option)'))]
check('.. and which keys an explanation names', r == ['E', 'F3', '%', 'Ctrl+N', 'Ctrl+[', 'Page Up', None, None, None], str(r))
at = lambda r, n, x, y, w, h, **more: one(r, n, bounds={'x': x, 'y': y, 'width': w, 'height': h}, **more); got = {1: at('statictext', 'Waveform:', 60, 50, 60, 20), 2: at('combobox', 'Waveform:', 130, 48, 90, 24, by=1), 3: at('statictext', 'Frequency (Hz):', 20, 90, 100, 20), 4: at('textfield', 'Waveform:', 130, 88, 90, 24, by=1), 5: at('textfield', 'Waveform:', 60, 120, 60, 24, by=1), 6: at('textfield', 'Waveform:', 330, 160, 60, 24, by=1)}
[E._called(n, got) for n in got.values() if 'by' in n]; r = [got[i]['name'] for i in (2, 4, 5, 6)]; check('a field that is said to belong to the words of another row goes by those right before it, one below its words or without any keeps its name', r == ['Waveform:', 'Frequency (Hz):', 'Waveform:', 'Waveform:'], str(r))
r = [E.in_bar(E._ref(7, 1)), E.in_bar(E._ref(8, 1))]; S.kit = lambda h: 'Gecko'; r.append(E.in_bar(E._ref(7, 1))); check('a field in a bar with tools, but not the one for the address of a browser', r == [True, False, False], str(r))

S.parent = {'titles': 'table', 'row 1': 'list', 'row 9': 'list', 'list': 'table', 'table': 'pane', 'file 1': 'group 1', 'group 1': 'list', 'file 9': 'group 9', 'group 9': 'list', 'pane': 'window', 'far away': None}.get
r = [(got := E.shelf(E._ref(a, 1), b and E._ref(b, 1))) and got.element for a, b in (('row 1', 'row 9'), ('file 1', 'file 9'), ('titles', 'row 9'), ('row 1', 'titles'), ('row 1', None), ('row 1', 'far away'))]; check('what holds two entries of a list, also when one of them lies deeper: the words over the columns lie beside the list in GTK 4', r == ['list', 'list', 'table', 'table', 'list', None], str(r)); del S.parent

was = S.gtk4; S.under, S.pid, S.gtk4, S.SENT, S.tops = lambda x, y: 1, lambda h: 7, lambda e: True, [0], lambda h, *a: []; S.parent = {'word': 'entry', 'entry': 'list', 'the one above': 'list', 'list': 'pane', 'note': 'pane', 'its button': 'note'}.get
BOX = {'word': (413, 630, 16, 18), 'entry': (375, 623, 662, 44), 'the one above': (375, 571, 662, 44), 'pane': (351, 141, 710, 550), 'note': (423, 621, 433, 46), 'its button': (660, 621, 101, 24)}; S.box = lambda e, off=None: BOX[e]
def over(what, y=645): S.at = lambda *a: what; return E.hits(E._ref('entry', 1), 718, y, 0)
win_ = getattr(S, 'win', None), S.under; S.under = lambda x, y: 2; r = []
for kind in ('tool', 'dialog', 'menu'): S.win = lambda h, k=kind: types.SimpleNamespace(h=h, kind=k); r.append(over('word'))
S.win, S.under = win_; S.unfolded_in = lambda h: [('popup', (700, 640, 90, 30))]; r2 = [over('word'), over('word', 633)]; S.unfolded_in = lambda h: [('list', (700, 640, 90, 30))]; r2.append(over('word')); del S.unfolded_in
check('another small window of the same program lies over it, such as the list of earlier entries that Firefox unfolds: covered. Of an open menu nobody can tell whether the entry is in it', r == [False, False, None], str(r))
check('.. on Wayland it is a part of the window, and Firefox alone tells of it. What stands in it is not covered by it', r2 == [False, True, True], str(r2))
r = [over(k) for k in ('word', 'pane', 'note', 'its button', 'the one above', None)], over('the one above', 614); check('the note that GNOME Files lays over an entry, and the button in it whose box GTK 4 tells too small', r == ([True, True, False, False, None, None], False), str(r)); S.gtk4 = was
S.gtk4 = lambda e: False; S.tops = lambda h, *a: ['window']; BOX.update(sizes=(303, 130, 101, 34), arrow=(368, 130, 36, 34), bold=(420, 130, 30, 34)); IN = {'sizes': ['its pane'], 'its pane': ['line', 'arrow'], 'window': [str(i) for i in range(40)]}; S.below = lambda es, *a: [IN.get(e, []) for e in es]
def on_(e, what): S.at = lambda *a: what; return E.hits(E._ref(e, 1), 380, 147, 0)
up_ = S.parent; S.parent = lambda e: up_(e) or {'deck': 'its frame', 'its frame': 'row', 'row': 'bar', 'bar': 'elsewhere'}.get(e); BOX.update(tabs=(360, 10, 48, 400), other=(360, 10, 48, 400), deck=(364, 130, 37, 35)); IN.update(tabs=['bar'], bar=['row'], row=[f'button {i}' for i in range(9)], other=['bar 2'])
r = on_('deck', 'tabs'), on_('deck', 'other'); check('.. so does its bar with nine buttons at the side, which all lie in the row that is told right below the group: nobody has to go through every one of them to see that', r == (True, False), str(r)); S.parent = up_
r = on_('arrow', 'sizes'), on_('arrow', 'bold'), on_('bold', 'sizes'); del S.below; check('the arrow of a list that LibreOffice has from GTK names another one as its parent than the group it lies in, and for its place the group is told: a click reaches it', r == (True, False, False), str(r))
BOX['window'] = (0, 0, 1850, 1053); r = [over(k) for k in ('window', 'the one above', 'word')]; S.gtk4 = was; check('as long as a bubble hangs in its window Chromium names the window itself for every place: that says nothing, and is no reason to do without the mouse', r == [None, False, True], str(r)); del S.parent, S.box, S.at, S.tops

W = lambda h, kind, *box: types.SimpleNamespace(h=h, kind=kind, pid=7, box=box, x=box[0], y=box[1], w=box[2], t=box[3]); real = E._walk, S.gtk4  # an open menu that is told as a part of its window, and lies over more than its own entries
S.stack = lambda: [W(5, 'menu', 40, 100, 200, 90), W(6, 'menu', 60, 300, 90, 20), W(1, 'window', 0, 0, 600, 200), W(8, 'hint', 0, 0, 9, 9)]; S.tops = lambda h, *a: [0] if h == 1 else []; S.owner = lambda h: 1; S.mute = lambda h: h == 6
rows = [at('window', 'Kate', 0, 0, 600, 200, up=None), at('group', None, 0, 0, 600, 200, up=0), at('menuitem', 'File', 45, 102, 40, 20, up=1), at('menu', None, 40, 100, 200, 90, up=2), at('menuitem', 'New', 42, 104, 190, 24, up=3), at('menuitem', 'Quit', 42, 130, 190, 24, up=3, states=['offscreen']), at('button', 'Output', 50, 160, 60, 20, up=1)]
E._walk = lambda *a, **k: E.Nodes(dict(n) for n in rows); got = E._menu(5, S.stack()[0], 99, E.time.monotonic() + 9, False); E._walk = real[0]; check('of what lies under an open menu nothing counts as its own, and its own is in sight, also where GTK 2 calls it hidden', [(n['name'], n['states']) for n in got] == [(None, []), ('New', []), ('Quit', [])], str([(n['role'], n['name'], n['states']) for n in got]))
check('a hint that the desktop takes for a menu is a hint', (E.popups(7), E.hints(7)) == ([5], [6, 8]), str((E.popups(7), E.hints(7))))
S.win = lambda h: next(s for s in S.stack() if s.h == h); S.mute = lambda h: not E._menu(h, S.win(h), 99, E.time.monotonic() + 9, False); got = [len(E.tree(h)) for h in (6, 8)]; check('whoever looks for entries to find out whether it is only an explanation gets an answer, and does not ask himself again and again', got == [0, 0], str(got)); del S.mute, S.win

S.NAME, S.SENT, S.KNOWN, S.code, S.leave = 'mac', [0], [], lambda n: None, lambda: None
import pc_hands_else as HE, time
kept, now, due, waited = {k: getattr(HE, k) for k in 'S time U cls title is_front locked shut loose send insert'.split()}, [0], [0], []; HE.S, HE.time, HE.U, HE.cls, HE.title = S, types.SimpleNamespace(monotonic=lambda: now[0], time=time.time, sleep=lambda s: now.__setitem__(0, now[0] + s)), types.SimpleNamespace(IsWindowEnabled=lambda h: True), lambda h: 'gedit', lambda h: 'gedit'
HE.is_front, HE.locked, HE.shut, HE.loose, HE.send, HE.insert = lambda h: True, lambda: False, lambda *a: None, lambda: [], lambda *a: None, lambda *a: None; S.there, S.small, S.write = lambda h: True, lambda h: False, lambda t, gap, look, took: due.__setitem__(0, now[0] + .025 * len(t))
def answers(h, secs): a = now[0]; now[0] = min(a + secs, max(a, due[0])); waited.append(now[0] - a); return now[0] >= due[0]
def next_step(text, frozen=0):
    HE.signs(1, text); due[0] += frozen; waited.clear()
    try: HE.front(1); return 'goes on', round(sum(waited), 1)
    except HE.Fail as e: return str(e), round(sum(waited), 1)
S.answers = answers; got = next_step('x' * 20), next_step('x' * 400), next_step('x' * 20, 99); check('a screen reader hears of every key first: the step after a long text waits until the window has taken it. One that is frozen is told as such', got == (('goes on', .5), ('goes on', 10.0), ('"gedit" does not answer right now', 3.0)), str(got))
for k, v in kept.items(): setattr(HE, k, v)
del S.there, S.small, S.write, S.answers
# a dialog that its window waits for, which has not got the keyboard: after a complaint has been answered, Xfce's window manager gives it to the window below
def row(h, title, up=0, modal=True, small=False): return types.SimpleNamespace(h=h, title=title, app='pack', pid=7, kind='dialog' if up else 'window', box=(0, 0, 9, 9), small=small, modal=modal and bool(up), owner=up)
def first(*rows): S.stack = lambda: [*rows]; S.owner = lambda h: next((s.owner for s in rows if s.h == h), 0); r = E.windows(); return r[0]['title'], sum(w['is_focused'] for w in r)
had_ = HE.cls; HE.cls = lambda h: 'pack'; S.front = lambda: 1; main = row(1, 'letters.zip'); got = first(row(2, 'Add files', 1), main), first(row(3, 'Sorry', 2), row(2, 'Add files', 1), main), first(row(2, 'Find', 1, False), main), first(row(2, 'Add files', 9), main), first(main, row(2, 'Add files', 1, small=True)), first(row(1, 'Add files', 4, False), row(2, 'Sorry', 4), row(4, 'letters.zip')), first(row(1, 'Sorry', 4), row(2, 'Add files', 4), row(4, 'letters.zip'))
check('a dialog that the window with the keyboard waits for is the one in front, over one in between as well. A box for searching is not, nor what belongs to another window or is put away. One that lies below its brother locks that as well, and of two that lock each other the upper one counts', got == (('Add files', 1), ('Sorry', 1), ('letters.zip', 1), ('letters.zip', 1), ('letters.zip', 1), ('Sorry', 1), ('Sorry', 1)), str(got)); HE.cls = had_
was_, sent, n = (HE.front, HE.here, HE.send, HE.is_front), [], [0]; HE.front, HE.here, HE.send, HE.is_front = lambda h: h, lambda *a: None, lambda *a: sent.extend((e[2], n[0]) for e in a if e[0] == 'button'), lambda h: True; S.one_of_several, S.pointer = lambda *a: False, lambda: (5, 5)
def looks(k): n[0] += 1; return 1 / 0 if k == 'breaks' else n[0] >= k
def pressed_until(k):
    sent.clear(); n[0] = 0; t = time.monotonic()
    try: HE.click(1, 5, 5, until=lambda: looks(k))
    except ZeroDivisionError: pass
    return [d for d, _ in sent] == [True, False], sent[1][1], time.monotonic() - t >= .3
got = pressed_until(3), pressed_until(999), pressed_until('breaks'); check('the button stays down until what it opens is there. When nothing comes, or the question for it fails, it comes up all the same', got[0][:2] == (True, 3) and got[1][::2] == (True, True) and got[2][:2] == (True, 1), str(got)); HE.front, HE.here, HE.send, HE.is_front = was_; del S.one_of_several, S.pointer
kept = {k: getattr(HE, k) for k in 'S HELD send front here is_front seen MAC taken go'.split()}; HE.taken = HE.go = lambda *a: None; HE.S, HE.HELD, HE.MAC, sent = S, {'shift': 50, 'ctrl': 37}, False, []; HE.send = lambda *e: sent.extend(e); HE.front = lambda h: h; HE.here = lambda *a: None; HE.is_front = lambda h: True; HE.seen = lambda *a: None  # a click into a page
def clicked(there, *hold): S.bubble = lambda h: there; sent.clear(); HE.click(1, 30, 40, 'left', 1, hold); return [e[0] if e[0] != 'key' else ('key', e[1], bool(e[2])) for e in sent if e[0] != 'move']
r = clicked(True), clicked(False), clicked(True, 'ctrl')[:1]; check('a bubble of Chromium takes the first key also when a click has closed it: it gets one that does nothing, before the click', r == ([('key', 50, True), ('key', 50, False), 'button', 'button'], ['button', 'button'], [('key', 37, True)]), str(r)); del S.bubble
for k, v in kept.items(): setattr(HE, k, v)
pressed = HE.press  # a whole path in the window for saving of a Mac
S.opening = lambda h, name='': None; HE.MAC, HE.S, keys, at, text = True, S, [], ['name', 1], {'name': 'photo', 'folder': '/old'}; HE.stuck = lambda h: False; HE.time = types.SimpleNamespace(monotonic=lambda: time.monotonic() * 60, sleep=lambda s: time.sleep(s / 60), time=time.time)
S.win = lambda h: types.SimpleNamespace(kind=h, app='preview'); told = []; S.write = lambda t, *a: told.append(t); HE.is_front = lambda h: True; HE.locked = lambda: False; HE.shut = lambda *a: None; HE.loose = lambda: []; HE.send = lambda *a: None
def in_line(): told.append('?'); r = said.pop(0); return r
def typed(h, text, *a): told.clear(); said[:] = a; HE.signs(h, text); return ''.join(told)
clock, now = HE.time, [0]; HE.time = types.SimpleNamespace(monotonic=lambda: now[0], sleep=lambda s: now.__setitem__(0, now[0] + max(s, .001)), time=time.time)  # one that only moves on when somebody sleeps
said = []; S.in_line = in_line; S.to_files = lambda h: False; got = typed('dialog', '/a/b.txt', False, False, False, True), typed('window', '/a/b.txt', False, True), typed('window', 'milk'), typed('dialog', 'milk', True), typed('dialog', 'x'), typed('window', '~/a', None); HE.time = clock
check('a path typed into a list of files: the first sign unfolds a field, and the rest waits until that is drawn', got == ('?/???a/b.txt', '?/?a/b.txt', 'milk', '?milk', 'x', '?~/a'), str(got))
S.to_files = lambda h: told.append('>') or True; S.focused = lambda: (5, 1); S.text = lambda f: held
def back(n, field, text='/a/b.txt'): global held; held = field; S.in_line = lambda: sum(len(x) == 1 and x in '/m' for x in told) >= n; told.clear(); HE.signs('dialog', text); return ''.join(told)
got = back(1, ''), back(2, '/'), back(1, '/'), back(1, '', 'milk'), back(1, '', '/'), back(2, '/', '/'); check('what was used last in GTK 2: from the list of files a / leads back, and only the second one may bring the field. What that has swallowed is typed again', got == ('>//a/b.txt', '>//a/b.txt', '>/a/b.txt', 'milk', '>//', '>//'), str(got)); del S.focused
del S.in_line, S.to_files, S.text; told = []
def ripe(h):
    told.append(h); r = said.pop(0)
    if r: raise r
    return r is not False
S.ripe = ripe; S.SENT[0] = HE.time.monotonic() + 5; said = [False, TimeoutError('busy'), False, None, False]; HE.ripen('dialog'); n = len(told); HE.ripen('window'); m = len(told); S.SENT[0] -= 9; HE.ripen('dialog')
check('return waits behind a name until the button it presses is switched on. Not elsewhere than in a dialog, and not when nothing was typed just now', (n, m, len(told)) == (4, 4, 4), str((n, m, len(told)))); del S.ripe
def press(h, k):
    keys.append(k)
    if k == 'cmd+shift+g' and len(keys) > 1: at[:] = 'folder', 2  # the first one got lost
    if k == 'return': at[:] = 'name', 1
HE.press = press; HE.paste = lambda *a: keys.append('pasted'); S.for_name = lambda: at[0] if at[0] == 'name' else None; S.focused = lambda: tuple(at); S.text = lambda e: text[e]; S.act = lambda e, what, v: text.update({e: v}) or True; S.there = lambda h: h == at[1]; S.saves_in = lambda e, folder: text['folder'] == folder; S.save_on = lambda e: lit.pop(0) if lit else None; lit = []
d = tempfile.gettempdir(); r = HE.insert(1, d + '/new.png'); way('the way to a folder: a shortcut that got lost is pressed again, and the path is set, not pasted', (r, keys, text) == (True, ['cmd+shift+g', 'cmd+shift+g', 'return'], {'name': 'new.png', 'folder': d}), str((r, keys, text)))
def lights(*l, mac=False):  # what the button that saves says, one look after the other
    lit[:] = l; keys.clear(); at[:] = 'name', 1; was, HE.MAC = HE.MAC, mac
    try: return HE.insert(1, d + '/new.png'), len(lit)
    except HE.Fail as e: return e.code, e.sent, 'open the file once more' in str(e), 'click preview "Quit preview"' in str(e)
    finally: HE.MAC = was
got = lights(True, 'not asked again'), lights(False, False, True), lights(None), lights(*[False] * 500), lights(*[False] * 500, mac=True); way('and that window is only done when its button is switched on. Where it stays off that is told, for return would do nothing', got == ((True, 1), (True, 0), (True, 0), ('OFF', True, True, False), ('OFF', True, True, True)), str(got))
f_ = pathlib.Path(d) / 'pc to open.txt'; f_.write_text('x'); keys.clear(); at[:] = 'list', 1; had_ = S.for_name; S.for_name = lambda: None; S.opening = lambda h, name='': bool(name) and at[0] != 'folder' and text['folder'] == str(f_) and name == f_.name; r = HE.insert(1, str(f_)); f_.unlink()
try: no = HE.insert(1, str(f_))
except HE.Fail as e: no = str(e)
way('the same in the window for opening, with the file behind the folder. One that is not there is told', (r, keys, text['folder']) == (True, ['cmd+shift+g', 'cmd+shift+g', 'return'], str(f_)) and 'there is no "pc to open.txt"' in str(no), str((r, keys, text, no))); S.for_name = had_; S.opening = lambda h, name='': None

class Files:  # the window of GNOME's Files, as programs save through it: its field for the name takes no path, and is shut as soon as the cursor leaves it
    at, folder, name, path, keys = 'name', '/old', 'proposed.txt', None, []
    def tree(s, h): return [dict(role=r, name=n, states=[], ref_id=n, bounds=dict(y=y)) for r, n, y in ([('textfield', None, 10)] if s.path is not None else [('button', x, 10) for x in s.folder.split('/')[1:]]) + [('button', s.name, 500)] * (s.at != 'name') + [('button', 'Save', 500)]]
    def act(s, ref, what, v=None):
        if what == 'press' and ref == s.name: s.at, s.path = 'name', None
        elif v and ref == s.at: setattr(s, s.at, v)
        return 'ok'
    def press(s, h, k):
        s.keys.append(k)
        if k == 'ctrl+l' and len(s.keys) > 1: s.at, s.path = 'path', s.folder  # the first one got lost
        if k == 'return' and s.at == 'path': s.at, s.folder, s.path = 'list', s.path, None
F = Files(); sys.modules['pc_eyes_else'] = F; HE.MAC, HE.press, S.act, S.focused, S.for_name = False, F.press, F.act, lambda: (F.at, 1), lambda: F.at if F.at == 'name' else None; S.text = lambda e: getattr(F, e); S.in_line = lambda: F.at != 'list'; S.box = lambda e, o: (0, 10, 100, 20); S.shift = lambda h: (0, 0)
def none(path):
    try: return saves(path)
    except HE.Fail as e: return 'no folder' if 'there is no folder' in str(e) else str(e)
def saves(path): F.keys.clear(); r = HE.insert(1, path); return r, F.folder, F.name, F.at, F.keys[:]
got = saves(d + '/new.txt'), saves(d + '/other.txt'), saves('milk'), none('/no/such/x.txt'); F.at = 'list'; got += saves(d + '/x.txt'),
way('a whole path typed into the window through which programs save since GNOME 47: the name, then the folder, and the cursor is back at the name', got[:3] == ((True, d, 'new.txt', 'name', ['ctrl+l', 'ctrl+l', 'return']), (True, d, 'other.txt', 'name', ['ctrl+l', 'ctrl+l']), (None, d, 'other.txt', 'name', [])) and got[3] == 'no folder' and got[4][0] is None, str(got))
had = HE.combo, HE.front, HE.paints, HE.ripen, HE.send, S.win, HE.key; HE.combo, HE.front, HE.paints, HE.ripen, HE.key = lambda c: ([], c), lambda h, *a: h, lambda h: False, lambda h: None, lambda v, up: up or v; S.win = lambda h: types.SimpleNamespace(kind='dialog', app='nautilus')
def chooses(path, name):  # GNOME's Files as the window for opening: return goes to the file and marks it, and only a second one takes it. A folder is only opened
    has = [{'role': 'textfield', 'value': str(path), 'hwnd': 1}]; sys.modules['pc_eyes_else'] = types.SimpleNamespace(focused=lambda: has[0]); sent = []
    def send(*its): sent.extend(x for x in its if x == 'return'); has[0] = {'role': 'cell', 'name': name, 'hwnd': 1}
    HE.send = send; pressed(1, 'return'); return len(sent)
f_.write_text('x'); got = chooses(f_, f_.name + '. File'), chooses(f_, 'another.txt'), chooses(d, 'x'), chooses('milk', 'milk'); f_.unlink(); way('a path typed into the window in which GNOME asks for a file: one return takes that file, never another one, and a folder is only opened', got == (2, 1, 1, 1), str(got))
HE.combo, HE.front, HE.paints, HE.ripen, HE.send, S.win, HE.key = had
del sys.modules['pc_eyes_else'], S.for_name, S.in_line; HE.MAC = True

s = importlib.util.spec_from_file_location('pc', str(root / 'pc.py')); pc = importlib.util.module_from_spec(s); s.loader.exec_module(pc)
def line(draw, w=220, h=30, back=250, ink=60):  # the last piece of a line of a menu, as the screen gives it
    im = Image.new('RGB', (w, h), (back,) * 3); draw(ImageDraw.Draw(im), w, h, (ink,) * 3)
    def region(x, y, a, b): return np.dstack([np.asarray(im)[y:y + b, x:x + a, ::-1], np.zeros((b, a), np.uint8)]).tobytes()
    pc.H = types.SimpleNamespace(region=region); return pc.arrow_at_end({'bounds': {'x': 0, 'y': 0, 'width': w, 'height': h}})
arrow = lambda d, w, h, c: d.polygon([(w - 18, h // 2 - 5), (w - 12, h // 2), (w - 18, h // 2 + 5)], fill=c); open_ = lambda d, w, h, c: d.line([(w - 18, h // 2 - 5), (w - 13, h // 2), (w - 18, h // 2 + 5)], fill=c, width=2)
SIGNS = {'a full arrow': (arrow, True), 'an open one': (open_, True), 'nothing': (lambda *a: None, False), 'its keys': (lambda d, w, h, c: d.text((w - 50, 8), 'Ctrl+S', fill=c), False), 'a box': (lambda d, w, h, c: d.rectangle([w - 22, 9, w - 11, 20], outline=c), False),
         'a tick': (lambda d, w, h, c: d.line([(w - 22, 15), (w - 18, 20), (w - 11, 9)], fill=c, width=2), False), 'an arrow that points down': (lambda d, w, h, c: d.polygon([(w - 24, 12), (w - 12, 12), (w - 18, 18)], fill=c), False), 'a long name': (lambda d, w, h, c: d.rectangle([20, 12, w - 8, 18], fill=c), False)}
wrong = [(k, b) for k, (f, want) in SIGNS.items() for b in (250, 40) if line(f, back=b, ink=60 if b > 99 else 230) != want]; check(f'the arrow at the end of a line, on light and on dark, and {len(SIGNS) - 2} other things that are none', not wrong, str(wrong))

# ---- LibreOffice under GTK: a closed list keeps the keys after a choice, and takes ctrl+s for an S: it chooses the next entry that begins with it, and nothing is saved. Tried on the functions of pc_linux.py, over a window made up here
import ast, contextlib
class Bus9:   # {thing: (role, does it say that it has the keys, its box, what lies in it)}
    def __init__(s, last): s.last, s.given = last, []; s.T = {0: (23, 0, (0, 0, 900, 700), (1, 2)), 1: (63, 0, (0, 30, 900, 30), (3,)), 2: (39, 0, (0, 60, 900, 640), (4, 5)), 3: (62, 1, (10, 32, 20, 20), ()), 4: (39, 0, (0, 60, 600, 640), (6, 11)), 5: (39, 0, (600, 60, 300, 640), (9,)), 6: (49, 0, (100, 60, 500, 640), (7,)),
                                                              7: (93, 0, (100, 60, 500, 640), (8,)), 8: (39, 1, (200, 90, 80, 80), ()), 9: (39, 0, (610, 90, 200, 24), (10,)), 10: (62, last == 10, (610, 90, 200, 24), ()), 11: (39, 0, (0, 60, 90, 640), (12,)), 12: (82, 0, (0, 60, 90, 640), ())}
    def ask(s, calls, secs=2):
        out = []
        for c in calls:
            i, what = int(c[1]), c[3]; role, has, box, kids = s.T[i]; prop = c[5][1] if what == 'Get' else ''
            out.append((role,) if what == 'GetRole' else (1 << 25 | bool(has) << 12,) if what == 'GetState' else ([('a', str(k)) for k in kids],) if what == 'GetChildren' else (len(kids),) if prop == 'ChildCount' else (next((('a', str(k)) for k, v in s.T.items() if i in v[3]), ('a', NONE9)),) if prop == 'Parent' else s.given.append(i) or (True,) if what == 'GrabFocus' else None)
        return out
NONE9 = '/org/a11y/atspi/null'; names9 = ('focused', 'in_bar', 'parent', 'inwards', 'page', 'list_keeps'); tree9 = ast.parse((root / 'pc_linux.py').read_text('utf-8')); fun9 = [n for n in tree9.body if isinstance(n, ast.FunctionDef) and n.name in names9]
def keys9(last, office=True, page=True):   # LAST: which of them the program has told last that it has the keys now. PAGE: a dialog has none. -> who has them, and is that such a list?
    b = Bus9(last); page or [b.T.pop(i) for i in (6, 7, 8, 11, 12)] and b.T.update({4: (39, 0, (0, 60, 600, 640), ())}); ns = dict(front=lambda: 1, tops=lambda h, *a: [('a', '0')], kit=lambda h: 'gtk', told_by=lambda *a: None, line_open=lambda: contextlib.nullcontext(b), FOCUS=[('a', str(last))], time=E.time, office=lambda h: office, still=lambda e, h, b: e, cursor_in=lambda e, st, b: e, state_of=lambda e, v: v, bits=lambda v: v, ask=b.ask, SOME=300, PAGES=(82, 92, 93, 94, 95), NONE=NONE9, ACC='acc', COMP='comp', SHOWING=25, FOCUSED=12,
        get=lambda e, i, n: (*e, 'props', 'Get', 'ss', (i, n)), the_one=lambda ks, b: ks[0], HOLDS={2, 16, 19, 20, 22, 23, 39, 69}, box=lambda e, off=(0, 0): b.T[int(e[1])][2], shift=lambda h: (0, 0), act=lambda e, what, value=None: b.ask([(*e, 'comp', 'GrabFocus', '', ())])[0] == (True,), win=lambda h: types.SimpleNamespace(kind='window'))
    exec(compile(ast.Module(fun9, []), 'pc_linux', 'exec'), ns); e = ns['focused']()[0]; r = ns['list_keeps'](1) if 'list_keeps' in ns else 'there is no such thing'; return e and int(e[1]), r
check('a closed list of LibreOffice that has the keys is told as such, though the page says that it has them too', keys9(10) == (10, True), str(keys9(10)))
check('.. but a button in a bar that was clicked says so without having them', keys9(3) == (8, False), str(keys9(3)))
check('.. and nothing of it goes for a dialog, where escape would close it, nor for another program', (keys9(10, page=False), keys9(10, False)[1]) == ((10, False), False), str((keys9(10, page=False), keys9(10, False))))
def in_bar9(roles, office=True, page=True):   # ROLES: what a field lies in, from the inside to its window
    ns = dict(parent=lambda e: (e[0] + 1, 'x') if e[0] < len(roles) else None, ask=lambda calls, *a: [(roles[c[0] - 1],) for c in calls], office=lambda h: office, page=lambda h: page and (9, 'p') or None, ACC='acc', PAGES=(82, 92, 93, 94, 95)); exec(compile(ast.Module([n for n in fun9 if n.name == 'in_bar'], []), 'pc_linux', 'exec'), ns)
    try: return ns['in_bar']((0, 'x'), 1)
    except TypeError as e: return str(e)
gtk9 = [20, 20, 39, 68, 49, 46, 23]; r = [in_bar9(gtk9), in_bar9([94, 49, 39, 46, 23]), in_bar9(gtk9, page=False), in_bar9(gtk9, False), in_bar9([20, 63, 23], False)]; check('the fields that LibreOffice gets from GTK hang below the window itself, and stand in a bar all the same: every one beside the page. Not a line of the page, not one in a dialog, and none of another program', r == [True, False, False, False, True], str(r))
press9 = next(n for n in ast.parse((root / 'pc_hands_else.py').read_text('utf-8')).body if isinstance(n, ast.FunctionDef) and n.name == 'press')
def sent9(c, keeps):   # KEEPS: so many times escape until the page has the keys. -> what is pressed
    out, left = [], [keeps]; code = lambda c: c.split('+')[-1]; held = lambda c: c.split('+')[:-1]
    def send(*its): out.extend(k for k, up in its if not up); left[0] -= any(k == 'escape' and not up for k, up in its)
    ns = dict(front=lambda h: h, combo=lambda c: (held(c), code(c)), among=lambda *a: False, NEVER=(), AWAY=(), FILES=(), S=types.SimpleNamespace(win=lambda h: None, number=lambda: 0, SENT=[0], list_keeps=lambda h: left[0] > 0), ripen=lambda h: None, only_shown=lambda h: None, COPIED=[], paints=lambda h: False, shut=lambda *a: None, send=send, loose=lambda: (), key=lambda k, up: (k, up), code=lambda k: k, taken=lambda *a: None, HELD={'ctrl': 'ctrl'}, MAC=False, re=re9, time=E.time)
    exec(compile(ast.Module([press9], []), 'pc_hands_else', 'exec'), ns); ns['press'](1, c); return out
import re as re9
r = [sent9('ctrl+s', 2), sent9('ctrl+s', 1), sent9('ctrl+s', 0), sent9('return', 2), sent9('down', 2)]; check('before a shortcut the page gets the keys back: escape leads out of the list, once to the head of its pane and once more to the page. Never without need, and not before keys that are meant for the list', r == [['escape', 'escape', 'ctrl', 's'], ['escape', 'ctrl', 's'], ['ctrl', 's'], ['return'], ['down']], str(r))
print('all right' if not bad else f'{len(bad)} wrong: {bad}'); sys.exit(bool(bad))
