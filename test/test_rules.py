# The rules on made-up windows: which button fits a name, what asks the person, which popups may be closed and, more important, which may not,
# and what is kept and shared. Runs anywhere, no screen needed
import importlib.util, io, os, pathlib, sys, tempfile; sys.stdout.reconfigure(encoding='utf-8')
os.environ['PC_HOME'] = tempfile.mkdtemp(); import atexit, shutil; atexit.register(shutil.rmtree, os.environ['PC_HOME'], True); os.environ['PC_NATIVE'] = 'off'; [os.environ.pop(k, None) for k in ('PC_ONLY', 'PC_POPUPS')]  # without the real eyes and hands, also where they are installed: those are tested in test_steps.py
sys.path.insert(0, str(pathlib.Path(__file__).parents[1])); s = importlib.util.spec_from_file_location('pc', str(pathlib.Path(__file__).parents[1] / 'pc.py')); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); m.SHARE.write_text('off')
bad = 0
def check(name, got, want):
    global bad; ok = got == want; bad += not ok; print('ok  ' if ok else 'BAD ', name, got if ok else f'{got!r}, not {want!r}')
B = lambda x, y, w, h: {'x': x, 'y': y, 'width': w, 'height': h}
W = lambda i, app, pid, b, focus=False, title='': {'id': i, 'app_name': app, 'pid': pid, 'bounds': b, 'is_focused': focus, 'title': title or app}

# names
P = lambda want, *names: (m.pick([{'name': n, 'role': 'menuitem'} for n in names], want) or {}).get('name')
for want, names, right in [
    ('Excel 2010-365 (.xlsx)', ('Excel 2007 (.xlsx)', 'Excel 2010\u2013365 Spreadsheet (.xlsx)'), 'Excel 2010\u2013365 Spreadsheet (.xlsx)'), ('Sheet1', ('Sheet2',), None), ('File type', ('File name', 'File type:'), 'File type:'),
    ('Save', ('Save As...', 'Save'), 'Save'), ('Save', ("Don't save", 'Cancel'), None), ('Save', ('Don\u2019t Save',), None), ('Setings', ('Settings',), 'Settings'), ('Install', ('Uninstall',), None), ('Turn on', ('Turn off',), None), ('Mute', ('Unmute',), None),
    ('Allow', ("Don't allow",), None), ('Enable', ('Disable',), None), ('Insert above', ('Insert below',), None), ('Lock', ('Unlock',), None), ('发送', ('不发送', '取消发送'), None), ('保存', ('不保存', '保存(S)'), '保存(S)'), ('Row 1', ('Row 10',), None), ('Speichern', ('Nicht speichern',), None), ('Enregistrer', ('Ne pas enregistrer',), None), ('保存', ('保存しない(N)',), None), ('Salvar', ('Não salvar',), None), ('저장', ('저장 안 함',), None), ('저장', ('저장(S)',), '저장(S)')]: check(f'name: {want}', P(want, *names), right)

for want, names, right in [('Close', ('Close all tabs',), None), ('Yes', ('Yes to all',), None), ('Replace', ('Replace All',), None), ('Clear', ('Clear all',), None), ('Quit', ('Force quit',), None), ('Follow', ('Following',), None), ('Save', ('Saved',), None), ('Mute', ('Muted',), None), ('Adress', ('Address',), 'Address'), ('Mars rover', ('Mars rover finds no water on the red planet after all',), 'Mars rover finds no water on the red planet after all'), ('Bluetooth & devices', ('Bluetooth devices settings',), None), ('File', ('&File',), '&File'), ('Rotate 90°', ('Rotate 90º',), 'Rotate 90º')]: check(f'a name that means more: {want}', P(want, *names), right)
# the lines of pc do
for line, words in [("type notepad don't", ['type', 'notepad', "don't"]), ('type notepad "say ""hi"" to them"', ['type', 'notepad', 'say "hi" to them']), ('type app "C:\\my files\\"', ['type', 'app', 'C:\\my files\\']), ("click app 'a \"b\" c'", ['click', 'app', 'a "b" c']), ('type app ""', ['type', 'app', '']), ('open x path="a b"', ['open', 'x', 'path=a b'])]: check('line: ' + line, m.split(line), words)
check('a text of several lines', m.script('type app <<END\n  one\ntwo\nEND\nkey app tab'), [['type', 'app', '  one\ntwo'], ['key', 'app', 'tab']])
for bad_line in ('type app "open', 'jump app', 'type app <<END\nno end'):
    try: m.script(bad_line); check('refused: ' + bad_line, 'taken', 'refused')
    except m.Fail as e: check('refused: ' + bad_line, 'refused' if 'Nothing was done' in str(e) else str(e), 'refused')
# which program is meant
WS = [W('1', '1Password.exe', 1, B(0, 0, 9, 9), title='1Password'), W('2', 'chrome.exe', 2, B(0, 0, 9, 9), title='How to use Word - Google Chrome'), W('3', 'WINWORD.EXE', 3, B(0, 0, 9, 9), title='Letter - Word'), W('4', 'notepad.exe', 4, B(0, 0, 9, 9), title='sales.txt - Notepad')]
for app, right in [('word', '3'), ('winword', '3'), ('sales.txt', '4'), ('1password', '1')]: check('program: ' + app, m.matching(app, WS)[0]['id'], right)
for app, ws in [('word', WS[:1]), ('pass', WS[2:])]:
    try: check('no such program: ' + app, m.matching(app, ws)[0]['title'], 'refused')
    except m.Fail: check('no such program: ' + app, 'refused', 'refused')
m.store(m.MENU, {'at': 0, 'list': [{'name': 'Camera', 'id': 'x'}]}); check('a folder with the name of a program', m.matching('camera', [W('5', 'explorer.exe', 5, B(0, 0, 9, 9), title='camera - File Explorer')])[0]['id'], '5')
for title in ('A camera for the garden', 'Write about the camera'):
    try: check('not what only speaks of it: ' + title, m.matching('camera', [W('6', 'chrome.exe', 6, B(0, 0, 9, 9), title=title)])[0]['title'], 'refused')
    except m.Fail: check('not what only speaks of it: ' + title, 'refused', 'refused')
m.LATE.clear(); m.MENU.unlink(missing_ok=True)
big, little = W('b', 'App', 7, B(0, 0, 900, 700)), W('l', 'App', 7, B(100, 100, 200, 100)); check('a small window in front is asked first', m.matching('App', [little, big])[0]['id'], 'l'); check('but not one that is hidden behind', m.matching('App', [big, little])[0]['id'], 'b')

# which word of the menu bar an open menu hangs on, and which entry a submenu: told by the place, for GTK 2 stops saying it as soon as a submenu is open (GIMP, its numbers)
import ast
f_ = next(n for n in ast.parse((pathlib.Path(m.__file__).with_name('pc_eyes_else.py')).read_text('utf-8')).body if getattr(n, 'name', '') == '_opened_by'); env_ = {'S': type('S', (), {'screen': staticmethod(lambda: (0, 0, 1280, 800))})}; exec(compile(ast.Module([f_], []), 'pc_eyes_else.py', 'exec'), env_)
hangs_ = lambda menu, **words: [n for n, b in words.items() if env_['_opened_by'](B(*b), menu)]; bar_ = {'View': (336, 56, 45, 25), 'Image': (381, 56, 57, 25), 'Layer': (438, 56, 52, 25), 'Colors': (490, 56, 58, 25)}
check('an open menu hangs on the word it lies below', hangs_((381, 81, 309, 645), **bar_), ['Image']); check('a submenu on the entry it lies beside', hangs_((688, 175, 252, 169), Guides=(381, 453, 309, 25), Color=(381, 178, 309, 25), **bar_), ['Color']); check('also to the left of it', hangs_((130, 175, 252, 169), Color=(381, 178, 309, 25)), ['Color'])
check('one that the edge of the screen has pushed aside', hangs_((980, 81, 300, 200), Tools=(900, 56, 60, 25), Help=(1100, 56, 50, 25)), ['Help']); check('and never on something without a place', hangs_((0, 0, 200, 200), Nothing=(0, 0, 0, 0)), []); check('Qt tells of the open menu itself, with its entries in it', hangs_((381, 81, 309, 645), Itself=(381, 81, 309, 645), New=(383, 83, 305, 25)), ["Itself"])
# what is read from a picture: only the words that are meant, not the whole line they stand in
L = lambda y, *bits: {'name': m.joined([(t, x, y, w, 20) for t, x, w in bits]), 'role': 'word', 'at': (300, y + 10), 'box': (bits[0][1], y, bits[-1][1] + bits[-1][2], y + 20), 'bits': [(t, x, y, w, 20) for t, x, w in bits]}
read = [L(10, ('I', 0, 10), ('agree', 20, 60), ('to', 90, 20), ('the', 120, 30), ('Privacy', 160, 70), ('Policy', 240, 60)), L(50, ('用', 0, 20), ('户', 20, 20), ('协', 40, 20), ('议', 60, 20), ('和', 80, 20), ('私', 100, 20), ('政', 120, 20), ('策', 140, 20)), L(90, ('取', 0, 20), ('氵', 20, 8), ('肖', 28, 14))]
for want, at in [('Privacy Policy', (230, 20)), ('用户协议', (40, 60)), ('隐私政策', (130, 60)), ('取消', None), ('Terms', None)]: n = m.pick_word(read, want); check('on a picture: ' + want, n and (n['at'] if at else 'found'), at or ('found' if want == '取消' else None))
more = [L(130, ('Clear', 0, 50), ('all', 60, 30)), {'name': 'Clear', 'role': 'word', 'at': (25, 140), 'box': (0, 130, 50, 150), 'part': True, 'beside': ('', 'all'), 'of': 'Clear all'}, L(170, ('不', 0, 20), ('保', 20, 20), ('存', 40, 20), ('文', 60, 20), ('件', 80, 20)), L(200, ('Do', 0, 20), ('you', 30, 30), ('want', 70, 40), ('to', 120, 20), ('save', 150, 40), ('the', 200, 30), ('changes?', 240, 80)), L(230, ('저장', 0, 40), ('안', 50, 20), ('함', 80, 20))]
for want in ('Clear', '保存文件', '发送邮件', 'Save', '저장'): check('not on the picture: ' + want, m.pick_word(more, want), None)
rows_ = lambda high, far, *its: [{'name': x, 'role': 'word', 'at': (60, 20 + far * i), 'box': (10, 20 + far * i - high // 2, 110, 20 + far * i + high // 2)} for i, x in enumerate(its)]
check('two rows of a list are no name in two lines, and the lines of one name overlap as they are read', (m.pick_word(rows_(14, 22, 'Open', 'Recent'), 'Open Recent'), (m.pick_word(rows_(20, 17, 'Download', 'everything'), 'Download everything') or {}).get('box')), (None, (10, 10, 110, 47)))
# a table is read line by line, and a list tells what it shows
T_ = lambda depth, role, name, value=None, b=None, **more: {'depth': depth, 'role': role, 'name': name, 'value': value, 'states': [], 'bounds': b or B(0, 0, 0, 0), **more}
check('a line of a table with all its columns', m.listed([T_(1, 'option', 'Maker'), T_(2, 'statictext', 'Maker'), T_(2, 'statictext', 'LENOVO'), T_(1, 'option', 'Model'), T_(2, 'statictext', 'Model'), T_(2, 'statictext', 'LENOVO')]), ['option: Maker = LENOVO | Model = LENOVO'])
lab = lambda *t: [(n['name'], n.get('value')) for n in m.labelled(list(t), 'focused') if n['role'] in ('textfield', 'combobox')]
check('a list shows its entry', lab(T_(1, 'combobox', 'Scale'), T_(2, 'option', '150%')), [('Scale', '150%')])
check('a field goes by the label before it, wherever that comes in the list', lab(T_(1, 'textfield', None, '15%', B(100, 50, 80, 25)), T_(1, 'statictext', 'Infill: ', None, B(50, 50, 45, 25)), T_(1, 'statictext', 'Brim: ', None, B(200, 50, 45, 25))), [('Infill: ', '15%')])
check('or by the one above it', lab(T_(1, 'statictext', 'Street', None, B(100, 20, 60, 20)), T_(1, 'statictext', 'far away', None, B(700, 48, 60, 20)), T_(1, 'textfield', None, None, B(100, 45, 300, 28))), [('Street', None)])

# what asks the person
main = W('m', 'Editor', 1, B(0, 0, 1000, 800))
for title, name, asks in [('Mail', 'Send', 1), ('Mail', 'Send message', 1), ('Shop', 'Place your order', 1), ('Shop', 'Pay $12.00', 1), ('Mail', 'Senden', 1), ('Mail', 'Enviar', 1), ('信', '发送', 1), ('Photos', '削除', 1), ('Delete File', 'Yes', 1), ('Delete File', 'No', 0), ('删除文件', '是(Y)', 1), ('ファイルの削除', 'はい(Y)', 1), ('파일 삭제', '예(Y)', 1), ('Elimina file', 'Sì', 1), ('信', '发 送', 1), ('メール', '送 信', 1), ('另存为', '是(Y)', 0),
    ('Save As', 'Yes', 0), ('Editor', 'Save', 0), ('Editor', 'Sender', 0), ('Editor', 'Postpone', 0), ('Editor', 'Paste', 0)]: check(f'asks: {name} in {title}', bool(m.risk(W('x', 'App', 1, B(0, 0, 9, 9), title=title), name)), bool(asks))
try: m.beside(main, 1200, 5); check('a point outside the window', 'pressed', 'refused')
except m.Fail: check('a point outside the window', 'refused', 'refused')

# what is kept and what is shared
m.window = lambda a: main; m.windows = lambda: [main]; m.EVERY[:] = [main]
def save(steps, *blanks):
    m.store(m.LAST, steps)
    try: m.main(['save', 'editor', 'one', 'does it', *blanks]); q = m.known('editor')['sequences']['one']; return [t[2:] for t in q['steps']], q['needs'], not m.private('one', q)
    except m.Fail as e: return 'refused'
m.SEEN[:] = [main]
check('values become blanks', save([['type', 'editor', 'ann', 'Name', 'text'], ['type', 'editor', 'ann lee', 'text'], ['key', 'editor', 'ctrl+a', 'key'], ['click', 'editor', 'Save', 'button']], 'x=ann', 'y=ann lee', 'z=a') , 'refused')
check('the longest value first', save([['type', 'editor', 'ann', 'Name', 'text'], ['type', 'editor', 'ann lee', 'text'], ['key', 'editor', 'ctrl+a', 'key'], ['click', 'editor', 'Save', 'button']], 'x=ann', 'y=ann lee'), ([['{x}', 'Name'], ['{y}'], ['ctrl+a'], ['Save']], ['x', 'y'], True))
check('typed text stays here', save([['type', 'editor', 'ann', 'text']]), ([['ann']], [], False))
check('1 is not part of 10', save([['type', 'editor', '10', 'text'], ['type', 'editor', '1', 'text']], 'n=1'), ([['10'], ['{n}']], ['n'], False))
check("somebody's name in a list stays here", save([['click', 'editor', 'Ann Lee', 'cell']]), ([['Ann Lee']], [], False))
check('a word on a picture stays here', save([['click', 'editor', 'Ann Lee', 'word']]), ([['Ann Lee']], [], False))
check('text waited for stays here', save([['wait', 'editor', 'Ann Lee', 'text']]), ([['Ann Lee']], [], False))
check('a window called by its title stays here', save([['click', 'Ann Lee', 'Save', 'button']]), ([['Save']], [], False)); check('a personal name for the steps', bool(m.private('mail-20261222', m.known('editor')['sequences']['one'])), True)
check('a spot without a name', save([['click', 'editor', 'button', 'mark']]), 'refused')
check('a value never used', save([['click', 'editor', 'Save', 'button']], 'x=ann'), 'refused')
os.environ['PC_ONLY'] = 'Editor.exe'
for a in (['open', 'notepad'], ['web'], ['shot']):
    try: m.within(a[1]) if a[0] == 'open' else m.main(a); check(f'PC_ONLY: {a[0]}', 'allowed', 'refused')
    except m.Fail as e: check(f'PC_ONLY: {a[0]}', 'refused' if 'PC_ONLY' in str(e) else str(e), 'refused')
os.environ.pop('PC_ONLY')

# keys that are not for sharing
for keys, plain in [('ctrl+s', 1), ('b', 1), ('b v', 1), ('p w d', 0), ('win+r', 0), ('ctrl+enter', 0), ('return', 1), ('delete', 0), ('alt+f4', 0), ('ctrl+alt+t', 0), ('shift+tab', 1), ('ctrl++', 1), ('cmd+space', 0)]: check('keys: ' + keys, m.calm([['key', '*', *keys.split()]]), bool(plain))
# whose knowledge it is
for name, key in [('Notepad.exe', 'notepad'), ('facebook.com', 'web_facebook.com'), ('acme.slack.com', 'web_slack.com'), ('docs.google.com', 'web_docs.google.com'), ('shop.example.co.uk', 'web_example.co.uk'), ('Microsoft Word', 'microsoft-word')]: check('key: ' + name, m.key_of({'app_name': name}), key)
# what comes from the library is checked again
good = {'id': 'a', 'about': 'save it', 'needs': ['x'], 'steps': [['type', '*', '{x}'], ['click', '*', 'Save']], 'roles': ['text', 'button']}
for name, change, right in [('plain', {}, 1), ('fixed text', {'steps': [['type', '*', 'rm all'], ['click', '*', 'Save']]}, 0), ('another program', {'steps': [['type', 'terminal', '{x}'], ['click', '*', 'Save']]}, 0), ('a command', {'steps': [['open', '*', 'cmd'], ['click', '*', 'Save']]}, 0), ('win+r', {'steps': [['key', '*', 'win+r'], ['click', '*', 'Save']]}, 0), ('no steps', {'steps': None}, 0)]: check('from the library: ' + name, bool(m.sound({**good, **change})), bool(right))

# one question per step, for who wants a window that asks
asked = []; m.ask = lambda q, *yes: asked.append(q) or 'Just once'; m.WINDOWS.touch(); m.permit(main, 'Send'); m.permit(main, 'Send'); check('one question', len(asked), 1); m.ONCE.clear(); m.permit(main, 'Send'); check('and again in the next step', len(asked), 2)
m.YOLO.touch(); m.ONCE.clear(); m.permit(main, 'Send'); check('who wants to be asked nothing at all is not asked', (len(asked), m.asking()), (2, False)); m.YOLO.unlink(); m.WINDOWS.unlink(); m.ONCE.clear(); asked.clear()
# without that nobody is asked: whoever presses a button by its name means it. What was called by its place or by something else is named first, and the word of a stranger is no order
def pressing(name, by=None, others=False):
    m.SENT[0] = False; m.BY_OTHERS[0] = others
    try: m.permit(main, name, by); return 'pressed' + ', counts as sent' * m.SENT[0]
    except m.Fail as e: return str(e)
    finally: m.BY_OTHERS[0] = False
for what, a, want in [('by its name', ('Send',), 'pressed, counts as sent'), ('by its name, written otherwise', ('Send', 'send...'), 'pressed, counts as sent'), ('by a part of it that sends as well', ('Send now', 'Send'), 'pressed, counts as sent'), ('a harmless one at a place', ('Bold', '30,40'), 'pressed'), ('a harmless one of others', ('Bold', None, True), 'pressed')]: check('no window: ' + what, pressing(*a), want)
r = pressing('Send', '30,40'); check('no window: at a place there is one that sends', [q in r for q in ('nothing was pressed', 'at 30,40', '"Send"', 'pc click editor "Send"')], [True] * 4)
r = pressing('Delete all', 'All'); check('no window: under a harmless name there is one that deletes', [q in r for q in ('nothing was pressed', 'for All', '"Delete all"')], [True] * 3)
r = pressing('Send', None, True); check('no window: a way that comes from others sends nothing', [q in r for q in ('comes from others', 'was not pressed', 'pc click editor "Send"')], [True] * 3); check('and nobody was asked about any of it', asked, [])
# pc ask: on by whoever wants it, off again only with a yes of the person
def told_(*a):
    out, sys.stdout = sys.stdout, io.StringIO()
    try: m.main(['ask', *a]); return sys.stdout.getvalue()
    except m.Fail as e: return 'STOP ' + str(e)
    finally: sys.stdout = out
r = [told_()[:13], told_('on')[:13], m.asking(), told_('off')[:4], m.asking(), len(asked)]; m.ask = lambda q, *yes: asked.append(q) or yes[0]; r += [told_('off')[:13], m.asking(), len(asked)]
check('pc ask: off as it comes, on at once, off again with a yes', r, ['no window ask', 'a window asks', True, 'STOP', True, 1, 'no window ask', False, 2])
# files written by PowerShell
f = m.TMP / 'steps'
for code in ('utf-8', 'utf-8-sig', 'utf-16'): f.write_bytes('click 保存'.encode(code)); check('steps in ' + code, m.written(f), 'click 保存')

# popups
btn = lambda n: {'role': 'button', 'name': n, 'ref_id': n}; txt = lambda t: {'role': 'statictext', 'name': t}; small = B(100, 100, 400, 200)
def run(w, items, new, target=None, blocked=False, only=None):
    if only: os.environ['PC_ONLY'] = only
    m.EVERY[:] = [main, w]; m.SEEN[:] = [main] if only else [main, w]; m.LEFT.clear(); pressed = []
    m.load = lambda f, d=None: {'ids': {w['id']: 1 if new else 0}} if f == m.FIRST else d
    m.store = lambda *a: None; m.tree = lambda v, page=None: items; m.windows = lambda: list(m.EVERY)
    m.act = lambda c, ref_id=None, **a: (pressed.append(ref_id), m.EVERY.__setitem__(slice(None), [main]))[0] or 'ok'
    m.popups('Editor', target, blocked); os.environ.pop('PC_ONLY', None); return pressed
up = [txt('A new version is available'), btn('Install'), btn('Not now'), btn('Close')]; login = [txt('Log in to listen'), btn('Log in'), btn('Cancel'), btn('Close')]
other, own = W('p', 'Upd', 2, small), W('p', 'Editor', 1, small)
for name, w, items, new, more, want in [
    ('another program, new', other, up, 1, {}, ['Not now']), ('another program, open before the work', other, up, 0, {'blocked': True}, []), ('another program, sign-in', W('p', 'Music', 2, small, True), login, 1, {'blocked': True}, []),
    ('a system notice with only cancel', W('p', 'UserNotificationCenter', 3, small, True), login, 1, {}, []), ('with a field to fill in', other, [*up, {'role': 'textfield', 'name': 'Mail', 'ref_id': 'f'}], 1, {}, []),
    ('a meeting reminder', other, [txt('1 Reminder: Weekly sync'), btn('Dismiss'), btn('Snooze')], 1, {}, []), ('about unsaved work', other, [txt('Update now? You have unsaved changes'), btn('Restart'), btn('Later')], 1, {}, []), ('PC_ONLY names another program', other, up, 1, {'only': 'editor'}, []),
    ('its own, new, the step wants something behind it', own, up, 1, {'target': 'Bold'}, ['Not now']), ('its own, the step wants it', own, up, 1, {'target': 'Install'}, []), ('its own, the step only types', own, up, 1, {}, []), ('its own, open before the work', own, up, 0, {'target': 'Bold', 'blocked': True}, []),
    ('its own, about saving', own, [txt('Save changes before the update?'), btn('Save'), btn('Later')], 1, {'target': 'Bold', 'blocked': True}, [])]: check('popup: ' + name, run(w, items, new, **more), want)
# the name of a file goes over the one that stands there, whatever is marked of it; and return waits for the button of the window for saving, not for the cross in its title bar
was_ = m.WIN, getattr(m, 'E', None), m.tree, m.nap, m.LAST_KEY[:]; m.WIN = False; field_ = {'role': 'textfield', 'ref_id': 'r'}
for name, cls_, had, marked_, text, last, want in [('a path over a name', '#32770', 'list.txt', (0, 4), '/home/new.txt', '', True), ('over one of which nothing is marked', '#32770', 'list.txt', None, '~/new.txt', '', True), ('a name with its ending', 'Gtk', 'list.txt', (0, 4), 'new.md', '', True), ('a name without one keeps the old ending', '#32770', 'list.txt', (0, 4), 'new', '', False),
        ('v1.2 has no ending', '#32770', 'v1.1.txt', (0, 4), 'v1.2', '', False), ('a folder is added at the end', '#32770', '/home', None, '/new', 'end', False), ('a file behind a command', '#32770', 'cat ', None, '/home/new.txt', '', False), ('a word in the middle of a text', 'Gtk', 'see list.txt', None, 'new.txt', '', False), ('an empty field', '#32770', '', None, '/home/new.txt', '', False)]:
    m.E = type('E', (), {'marked': staticmethod(lambda r: marked_)}); m.LAST_KEY[:] = m.time.time(), last, None; check('the name of a file: ' + name, m.takes_place({'cls': cls_}, field_, had, text), want)
asked_ = []; m.nap = lambda *a: None; m.tree = lambda w: asked_.append(1) or [{'role': 'button', 'name': n, 'bounds': B(0, 0, 9, 9), 'states': s} for n, s in (('Close', []), ('Cancel', []), ('Save', ['disabled'] if len(asked_) < 3 else []))]
cursor_in = lambda f: setattr(m, 'H', type('H', (), {'S': type('S', (), {'for_name': staticmethod(lambda: f)})})); cursor_in('its name'); m.ready_for({}); check('return waits until Save is on', len(asked_), 3)
off_ = lambda w: [{'role': 'button', 'name': n, 'bounds': B(0, 0, 9, 9), 'states': s} for n, s in (('Close', []), ('Cancel', []), ('Save', ['disabled']))]; m.tree = off_; clock_ = m.time; ticks_ = [0]; m.time = type('T', (), {'time': staticmethod(lambda: ticks_.__setitem__(0, ticks_[0] + .1) or ticks_[0])}); said_ = []
for field_ in ('its name', None):  # Preview's window for exporting kept Save switched off for good, return did nothing, and pc said ok
    cursor_in(field_)
    try: said_.append(m.ready_for({'title': 'Export', 'app_name': 'Preview'}))
    except m.Fail as e: said_.append((e.code, str(e)[:59]))
check('.. and when it stays off, with the cursor in the field for the name, nothing is pressed and that is said', said_, [('OFF', 'nothing was pressed: "Save" is switched off in "Export", an'), None]); m.time = clock_; del m.H; m.WIN, m.E, m.tree, m.nap, m.LAST_KEY[:] = was_
# what goes to a search engine: no people, no companies, no numbers, no files; but every word of the program and all that everybody knows
for w_, want_ in [('write to Maria Novak, 0171 5550199, about C:\\clients\\offer 2026.docx and play tetris', 'write to , about and play tetris'), ('Send Maria the invoice as PDF', 'Send the invoice as PDF'), ('write a letter to Mr. Novak about the rent', 'write a letter to about the rent'), ('make a table for Acme Holdings GmbH with sums', 'make a table for with sums'), ('invite J. Smith to the meeting on Monday', 'invite to the meeting on Monday'), ('a biography of Ludwig van Beethoven with pictures', 'a biography of with pictures'), ('Maria Novak gets a birthday card', 'gets a birthday card'), ('type "Dear Anna, see you soon" and make it bold', 'type and make it bold'), ('给王小明写一封信，并导出为PDF', '给 写一封信，并导出为PDF'), ('mail offer@example.com a price of $4,500', 'mail a price of'), ('把合同.pdf转成图片', '转成图片'), ('open report.pdf and turn a page', 'open and turn a page'),
    *[(x, x) for x in ('export to PDF', 'translate the page to German', 'insert a Gantt chart', 'use the Solver to find the best price', 'Export a trusted root certificate as DER file', 'draw a picture from an SVG with the mouse and save as png', 'record a macro with Python', 'convert Celsius to Fahrenheit', 'open Google Drive', '给高级选项加边框', '把文档导出为PDF', 'Create a new sheet. Then Format it as currency', 'mail merge for Excel')]]: check(f'to a search engine: {w_[:50]}', m.for_everybody(w_), want_)
# one name in several menus: the nearer one is meant, and where two are equally near nobody can say
was_ = m.map_of, m.key_of; it_ = lambda n, *up: [n, 'menuitem', [[u, 'menuitem'] for u in up], '', '']; m.key_of = lambda w: 'letters'
m.map_of = lambda k: {'items': {'styles > title': it_('Title', 'Styles'), 'insert > field > title': it_('Title', 'Insert', 'Field'), 'table > rows': it_('Rows', 'Table'), 'select > rows': it_('Rows', 'Select'), 'bold': it_('Bold', 'Format')}}
for n_, want_ in (('Title', 'Styles > Title'), ('Insert > Field > Title', 'Insert > Field > Title'), ('Rows', 'Rows'), ('Bold', 'Bold'), ('Italic', 'Italic')): check(f'"{n_}" means', m.known_as({}, n_), want_)
m.map_of, m.key_of = was_
# the name of a program may have several words, and not everybody puts them in quotes
was_ = m.start_apps, m.NAT; m.start_apps, m.NAT = lambda *a: [{'name': n} for n in ('LibreOffice Writer', 'LibreOffice', 'Files', 'Google Chrome')], True
with tempfile.TemporaryDirectory() as d_:  # a path with blanks in it, written without quotes
    d_ = pathlib.Path(d_).resolve() / 'my own files'; d_.mkdir(); (d_ / 'a b.txt').write_text('x'); (d_.parent / 'my').mkdir(); p_ = str(d_ / 'a b.txt'); q_ = p_.split(' '); n_ = str(d_ / 'new one.txt')
    check('a path with blanks comes in pieces', (m.in_words(q_), m.in_words(['gimp', *q_, 'more']), m.in_words([str(d_.parent / 'no'), 'such.txt'])), ([q_[0]] + q_[1:], ['gimp'] + q_ + ['more'], [str(d_.parent / 'no'), 'such.txt']))  # its first piece is a folder of its own: then nobody knows
    (d_.parent / 'my').rmdir(); check('.. and is put together where it is there', (m.in_words(q_), m.in_words(['gimp', *q_, 'more']), m.in_words([p_, 'x'])), ([p_], ['gimp', p_, 'more'], [p_, 'x']))
    check('.. and where a file is to be written', (m.to_write(['word', *n_.split(' ')]), m.to_write(['word', *n_.split(' '), 'over']), m.to_write(['word', n_, 'over']), m.to_write(['word', 'save-as', 'save it as', 'x=1']), m.to_write(['word', n_, 'what it does']), m.to_write(['word'])), (['word', n_], ['word', n_, 'over'], ['word', n_, 'over'], ['word', 'save-as', 'save it as', 'x=1'], ['word', n_, 'what it does'], ['word']))
for a_, want_ in ((['libreoffice', 'writer', 'a', 'title'], ['libreoffice writer', 'a', 'title']), (['Google', 'Chrome'], ['Google Chrome']), (['libreoffice', 'write', 'a', 'letter'], ['libreoffice', 'write', 'a', 'letter']), (['files', 'copy'], ['files', 'copy']), (['gimp'], ['gimp'])): check(' '.join(a_), m.in_words(a_), want_)
m.start_apps, m.NAT = was_
# code for the open GIMP: what is wrong is told with its place, and what a piece has named is there for the next one
import json, pc_gimp as G_, tempfile
for c_, want_ in (('(a (b))', None), ('(a "(" #\\) ; )\n)', None), ('(a\n(b)', '1 closing bracket missing: the one that was opened in line 1 is never closed'), ('(a)\n)', 'one closing bracket too many in line 2'), ('(a)\n(b "c)', 'the text that begins in line 2 has no closing "')): check('brackets of ' + c_.replace('\n', ' '), G_.level(c_), want_)
check('its expressions one by one', G_.pieces("(a b) 'c (d \"e)\") ; f\n(g)"), ['(a b)', "'c", '(d "e)")', '(g)'])
def gimp_(end, names='', said='', sent=[]):  # what GIMP would write
    def send(way, code): p = code.split('open-input-file "')[1].split('.scm"')[0]; sent.append(open(p + '.scm').read()); [open(p + x, 'w').write(t) for x, t in (('.said', said), ('.names', '(define x \'3)\n' * G_.OWN + names), ('.end', end + '\n'))]; return True
    return send
box_ = tempfile.mkdtemp(); go_ = lambda code, *a: G_.done(gimp_(*a), code, box_, 7, lambda: True, lambda: None); before_ = G_.count(G_.FIRST)
check('what it says and the value', go_('(define a 5) (list a)', '(5)', "(define a '5)\n(define f #<port>)\n", 'hello\n'), (True, 'hello\n(5)')); check('the names go along', go_('(b)', '#t'), (True, '')); check('they stand before the next piece', "(define a '5)" in gimp_.__defaults__[2][1] and '#<' not in gimp_.__defaults__[2][1], True)
check('the third expression was wrong', go_('(a)\n(b)\n(c 1)', f'("pc-no" {before_ + 3} "eval: unbound variable:" c)'), (False, 'expression 3 ("(c 1)"): eval: unbound variable: c\nWhat stands before it is done, and all names are still there. Send only the rest anew, put right'))
check('one that takes nothing', G_.done(lambda *a: False, '(a)', box_, 7, lambda: True, lambda: None), (None, ''))
# notes come with the programs that they are for, wherever these run
was_ = m.SYS, m.WIN
for s_, app_, want_ in (('linux', 'gimp', 'pc in gimp'), ('linux', 'gimp-2.10', 'pc in gimp'), ('mac', 'gimp', ''), ('mac', 'libreoffice-writer', 'Default Table Style'), ('linux', 'excel', ''), ('windows', 'excel', 'Whole tables')): m.SYS, m.WIN = s_, s_ == 'windows'; t_ = ' '.join(m.tips_for(app_)); check(f'notes for {app_} on {s_}', want_ in t_ and bool(t_) == bool(want_), True)
m.SYS, m.WIN = was_
# names of files stand in the order in which a person counts them. And what the edge of a window cuts off is pressed where it is to be seen
check('in the order of a list of files', sorted(['f10.txt', 'F9.txt', 'box', 'f100.txt'], key=m.in_order), ['box', 'F9.txt', 'f10.txt', 'f100.txt'])
was_, m.WIN = m.WIN, False; O_ = dict(x=100, y=50, width=400, height=300); b_ = lambda x, y, w, h: dict(x=x, y=y, width=w, height=h)
for n_, box_, want_ in (('in the middle of it', b_(200, 100, 80, 20), (False, (240, 110))), ('half below its edge', b_(200, 330, 80, 60), (False, (240, 337))), ('all but a hair below it', b_(200, 341, 80, 60), (True, (240, 342))), ('beside it', b_(900, 100, 80, 20), (True, (940, 110))), ('small, and at its edge', b_(484, 100, 10, 10), (False, (489, 105)))):
    check(f'something {n_}: cut off?, and where it is pressed', (m.cut_away(box_, O_), m.off_edge(box_, O_, (box_['x'] + box_['width'] // 2, box_['y'] + box_['height'] // 2))), want_)
m.WIN = was_
# the second function of a name takes the place of the first one without a word
import ast, collections, pathlib as _p
for f_ in sorted(_p.Path(__file__).resolve().parent.parent.glob('pc*.py')):
    body_ = ast.parse(f_.read_text('utf-8')).body; names_ = [n.name for n in body_ if isinstance(n, (ast.FunctionDef, ast.ClassDef))] + [x.id for n in body_ if isinstance(n, ast.Assign) for y in n.targets for x in (y.elts if isinstance(y, ast.Tuple) else [y]) if isinstance(x, ast.Name)]
    twice_ = [k for k, v in collections.Counter(names_).items() if v > 1]; check(f'every name in {f_.name} stands for one thing', twice_, [])
import re
takes_ = {k: {n.name: len(n.args.args) for n in ast.parse(pathlib.Path(m.__file__).with_name(k + '.py').read_text('utf-8')).body if isinstance(n, ast.FunctionDef)} for k in ('pc_linux', 'pc_gnome', 'pc_kde')}; words_ = lambda k: re.search(r"^WORDS = '([^']+)'", pathlib.Path(m.__file__).with_name(k + '.py').read_text('utf-8'), re.M)[1].split()
check('what GNOME and KDE put in the place of a function takes as much as that function', [(k, w) for k in ('pc_gnome', 'pc_kde') for w in words_(k) if takes_['pc_linux'].get(w, takes_[k].get(w)) != takes_[k].get(w, takes_['pc_linux'].get(w))], [])
# functions of the layers that end up calling themselves: no trial here shows that, for none of them has a desktop. GNOME's mute read a popup as a menu, and that asked mute again. Those that stand here have been looked at and come to an end
def circles_(way):
    tops_ = {k: {n.name: n for n in ast.parse((_p.Path(m.__file__).with_name(k + '.py')).read_text('utf-8')).body if isinstance(n, ast.FunctionDef)} for k in ('pc_eyes_else', 'pc_hands_else', 'pc_gnome', *way)}; of = lambda x: next((k for k in reversed(way) if x in tops_[k] and (k == way[0] or x in words_(k))), None)
    def goes(k, f):
        for n in (c.func for c in ast.walk(tops_[k][f]) if isinstance(c, ast.Call)):
            if isinstance(n, ast.Name) and n.id in tops_[k]: yield of(n.id) if k == way[0] else k, n.id
            elif isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and (t := {'S': of(n.attr), 'E': 'pc_eyes_else', 'H': 'pc_hands_else', 'G': 'pc_gnome'}.get(n.value.id)) and n.attr in tops_[t]: yield t, n.attr
    g = {(k, f): {*goes(k, f)} - {(k, f)} for k in tops_ for f in tops_[k]}
    def back(n):
        seen, new = set(), {n}
        while new: new = {y for x in new for y in g[x]} - seen; seen |= new
        return seen
    r = {n: back(n) for n in g}; return sorted({' '.join(sorted(f for k, f in s if n in r[k, f])) for n, s in r.items() if n in s})
for way_, known_ in ((['pc_linux'], ['kit tops unfolded']), (['pc_linux', 'pc_gnome'], []), (['pc_linux', 'pc_gnome', 'pc_kde'], []), (['pc_mac'], ['describe look_around one room stack'])): check(f'no function of {way_[-1]}.py and what stands on it goes round in a circle', circles_(way_), known_)
# a part that no installer brings is missing on every computer but this one
parts_ = sorted(f_.stem for f_ in _p.Path(__file__).resolve().parent.parent.glob('pc*.py'))
for f_, n_ in (('install.ps1', 1), ('pyproject.toml', 1)):  # build.sh and install.sh take them from pyproject.toml
    text_ = (_p.Path(__file__).resolve().parent.parent / f_).read_text('utf-8'); check(f'{f_} names every part', [p for p in parts_ if len(re.findall(rf'(?<![\w-]){p}(?!\w)', text_)) < n_], [])
# a pc that goes to sleep in the very moment somebody knocks: nothing is done yet, so the call goes on by itself. One that had taken the work and then ended is told
import pc_go
in9, sys.stdin = sys.stdin, io.StringIO()   # the empty input of Windows calls itself a terminal, and at one of those nobody is waited for
check('whose words are read before the call goes out: a whole job may come on stdin too', [pc_go.reads(x.split()) for x in ('task', 'task open_word', 'do', 'do steps.txt', 'py', 'web', 'again word 1', 'draw paint size=9x9', 'draw paint a.svg', 'look', 'see word', '')], [True, False, True, False, True, True, True, True, False, False, False, False]); sys.stdin = in9
class Line:
    def __init__(s, said): s.said = said
    def write(s, d): return len(d)
    def read(s, n): d, s.said = s.said[:n], s.said[n:]; return d
def called_(said):
    got = []
    try: return pc_go.talk(Line(said), ['see'], b'', lambda k, d: got.append(d)), got
    except EOFError: return 'broke off', got
one_ = lambda k, d: k + b'%010d' % len(d) + d
for name, said, want in [('it sleeps before it has taken the work', b'', (None, [])), ('another version', one_(b'x', b'other'), (None, [])), ('it ends in the middle', one_(b't', b'') + one_(b'o', b'a'), ('broke off', [b'a'])), ('it has done it', one_(b't', b'') + one_(b'o', b'a') + one_(b'x', b'0'), (0, [b'a']))]: check('a call: ' + name, called_(said), want)

# The hands and the eyes are written twice, for Windows and for the others, and nobody can try both on one computer. So whatever a shared file asks of them is there in both layers. What only one has stands here by its name, and is only used behind a question about the system
ONLY = {'pc_hands': 'FILES S admin among beyond filled_menus free_rights meant of_root on_path read to_desktop told_in', 'pc_eyes': 'behind caret drawn_in entries entry explains far file_at in_bar line_in_cell marked page_of put_in shelf untold',
        'pc_hands_else': 'able at_files foreign fronted hand known_as naming of_files set_up shortcut titles_in K.CreateFileW U.GetDlgItem U.RegisterHotKey U.UnregisterHotKey', 'pc_eyes_else': '_pid in_menu'}
def has_(f):  # what stands at the top of a file, and what its classes U and K hold
    out = set()
    def tops(body, up=''):
        for n in body:
            if isinstance(n, (ast.FunctionDef, ast.ClassDef)): out.add(up + n.name); isinstance(n, ast.ClassDef) and not up and tops(n.body, n.name + '.')
            elif isinstance(n, (ast.Import, ast.ImportFrom)): out.update(up + (a.asname or a.name).split('.')[0] for a in n.names)
            else: out.update(up + x.id for x in ast.walk(n) if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Store)); [tops([x], up) for x in ast.walk(n) if isinstance(x, (ast.FunctionDef, ast.ClassDef, ast.Import, ast.ImportFrom))]
    tops(ast.parse(f.read_text('utf-8')).body); return out
root_ = pathlib.Path(m.__file__).parent; shared_ = [p.read_text('utf-8').split('\n') for p in sorted(root_.glob('pc*.py')) if p.stem not in {*ONLY, 'pc_linux', 'pc_mac', 'pc_gnome', 'pc_kde', 'pc_play', 'pc_sight'}]  # in the last two E is something else
for f, only in ONLY.items():
    have_ = has_(root_ / (f + '.py')); asked_ = {x if x[0] not in 'UK' or f != 'pc_hands_else' or not x[1] else (f'{x[0]}.{x[1]}', '') for t in shared_ for l in t for x in re.findall(r'(?<![\w.])(?:s\.P\.|s\.|self\.|P\.|pc\.)?' + ('H' if 'hands' in f else 'E') + r'\.([A-Za-z_]\w*)(?:\.([A-Za-z_]\w*))?', l.split('  #')[0])}
    check(f'{f}: whatever is asked of it is there', sorted({x[0] for x in asked_} - have_ - set(only.split())), [])
def own_(f, c):  # what a class calls its own: functions, but for those that only say what another part does for it, and all else that it keeps
    it = next(n for n in ast.parse((root_ / f).read_text('utf-8')).body if isinstance(n, ast.ClassDef) and n.name == c); does = {n.name for n in it.body if isinstance(n, ast.FunctionDef) and not (len(n.body) == 1 and isinstance(n.body[0], ast.Expr) and isinstance(n.body[0].value, ast.Constant))}
    return does, {x.id for n in it.body if isinstance(n, ast.Assign) for t in n.targets for x in ast.walk(t) if isinstance(x, ast.Name)} | {x.attr for x in ast.walk(it) if isinstance(x, ast.Attribute) and isinstance(x.ctx, ast.Store) and isinstance(x.value, ast.Name) and x.value.id == 's'}
parts_ = [own_('pc_world.py', 'World'), own_('pc_asks.py', 'Asks'), own_('pc_view.py', 'Views')]  # the screen of a job is made of three parts, each in a file of its own, and Python lets the word of one take the place of another's without a word: so a view in three dimensions once got a picture where it wanted its eyes
check('no part of the world has a word that is one of another', sorted({x for i, (does, _) in enumerate(parts_) for j, (d, k) in enumerate(parts_) for x in does & ((d if i < j else set()) | k)}), [])
cams_ = [{d.name for n in ast.parse((root_ / f).read_text('utf-8')).body if isinstance(n, ast.ClassDef) and n.name == 'Camera' for d in n.body if isinstance(d, ast.FunctionDef)} for f in ('pc_hands_else.py', 'pc_live.py')]; check('and the camera of both knows the same words', cams_[0], cams_[1])

# Some programs tell more once they hear that a screen reader is running. But on GNOME to say so starts one: the computer reads everything aloud, also after the next sign-in
check('nobody says that a screen reader is running', [f.name for f in sorted(root_.glob('pc*.py')) if re.search(r'''['"]ScreenReaderEnabled''', f.read_text('utf-8'))], [])

# A new version is fetched once a day. A call that puts it in its own place goes on with half of the old and half of the new: the installer of a copy of the repository asked for its agents, and got the release before it instead
def day_(*a, again=False):  # what one call does, in its order, where nobody stays awake for the next
    import subprocess as sp; went = []; day = pathlib.Path(os.environ['PC_HOME']) / 'day'; again or day.unlink(True); was = m.once, m.written_down, m.L.ways, m.ROOT, m.LOOKED, m.update, sp.Popen, sys.argv
    m.once, m.written_down, m.L.ways, m.ROOT, m.LOOKED, m.update, sp.Popen, sys.argv = lambda *x: went.append('the call') or 0, lambda: None, lambda: None, pathlib.Path(m.__file__).parent, day, lambda: went.append('a new version in its own place'), lambda c, **k: went.append(f'one of its own: {c[-1]}'), ['pc', *a]
    try: m.start()
    except SystemExit: pass
    finally: m.once, m.written_down, m.L.ways, m.ROOT, m.LOOKED, m.update, sp.Popen, sys.argv = was
    return went
check('a new version is fetched after the call, by one of its own', day_('see'), ['the call', 'one of its own: update'])
check('once a day', day_('see', again=True), ['the call'])
check('and not while an installer is at work', [day_('agents'), day_('check')], [['the call']] * 2)

# Somebody wants only the first lines (| head) and has closed the pipe: the work goes on all the same, also where the call does it itself
import pc_lanes
class Shut_:
    def write(s, t): raise BrokenPipeError(32, 'Broken pipe')
    def flush(s): s.write('')
def shut_():
    was = pc_lanes.MAIN.out; pc_lanes.MAIN.out = Shut_(); w = pc_lanes.Way('out')
    try: print('one more line', file=w, flush=True); return 'goes on'
    except OSError as e: return repr(e)
    finally: pc_lanes.MAIN.out = was
check('nobody reads any more what is printed', shut_(), 'goes on')

print(f'{bad} wrong' if bad else 'all right'); sys.exit(bool(bad))
