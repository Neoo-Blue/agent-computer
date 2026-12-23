# The rules on made-up windows: which button fits a name, what asks the person, which popups may be closed and, more important, which may not,
# and what is kept and shared. Runs anywhere, no screen needed
import importlib.util, os, pathlib, sys, tempfile
os.environ['PC_HOME'] = tempfile.mkdtemp(); [os.environ.pop(k, None) for k in ('PC_ONLY', 'PC_POPUPS')]
s = importlib.util.spec_from_file_location('pc', str(pathlib.Path(__file__).parents[1] / 'pc.py')); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); m.SHARE.write_text('off')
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

# one question per step
asked = []; m.ask = lambda q, *yes: asked.append(q) or 'Just once'; m.permit(main, 'Send'); m.permit(main, 'Send'); check('one question', len(asked), 1); m.ONCE.clear(); m.permit(main, 'Send'); check('and again in the next step', len(asked), 2)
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
print(f'{bad} wrong' if bad else 'all right'); sys.exit(bool(bad))
