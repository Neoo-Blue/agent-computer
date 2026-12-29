"""The language of the orders: what the model writes is understood as it was meant, or refused. Nothing is opened, nothing is pressed."""
import pathlib, sys; sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent)); import pc_orders as O
bad = []
def check(what, ok, more=''): (ok or bad.append(what)); print('ok   ' if ok else 'WRONG', what, '' if ok else more)
def same(line, **want):
    try: o = O.read(line)
    except O.Unclear as e: return check(line, False, 'refused: ' + str(e))
    got = {k: [str(m) for m in o.must] if k == 'must' else str(getattr(o, k)) if k in ('on', 'to') else [str(p) for p in o.points] if k == 'points' else getattr(o, k) for k in want}
    check(line, got == want, str(got))
def refused(line, why):
    try: o = O.read(line); check('refused: ' + line, False, str(o))
    except O.Unclear as e: check('refused: ' + line, why in str(e), str(e))
same('click "Save" => no window "Save as", file "C:\\Users\\Public\\tea.txt"', do='click', on='"Save"', must=['no window "Save as"', 'file "C:\\Users\\Public\\tea.txt"'])
same('click "Edit"#2 => ?', on='"Edit"#2', must=['?'])
same('click "Edit" beside "Anna Berg" => window "Edit"', on='"Edit" beside "Anna Berg"')
same('click tab "数据" => ?', do='click', on='tab "数据"')
same('click the "Save" => change', on='"Save"')
same('click 12 => "Scenes"', on='12', must=['"Scenes"'])
same('click [12] => change', on='12', must=['change'])
same('double 412, 300 => change', do='double', on='412,300')
same('click Save => change', on='"Save"')
same('click Save as => window "Save as"', on='"Save as"')
same('open "https://a.example/x?y=1&z=2" => window "A"', do='open', text='https://a.example/x?y=1&z=2')
same('open C:\\work\\list.txt => window "list"', text='C:\\work\\list.txt')
same('type "North" tab "120" enter', do='type', keys=[('text', 'North'), ('key', 'tab'), ('text', '120'), ('key', 'enter')], must=[])
same('type "He said "hi" to me" enter', keys=[('text', 'He said "hi" to me'), ('key', 'enter')])
same('type "He said ""hi"" to me"', keys=[('text', 'He said "hi" to me')])
same('type "Press "enter" now"', keys=[('text', 'Press "enter" now')])
same('type "a => b"', keys=[('text', 'a => b')])
same('type "x = "1", y = "2""', do='type')
same('type "C:\\new\\table.txt"', keys=[('text', 'C:\\new\\table.txt')])
same('type enter enter "Tea"', keys=[('key', 'enter'), ('key', 'enter'), ('text', 'Tea')])
same('type ""', keys=[('text', '')])
same('fill "File name:" = "C:\\Users\\Public\\tea.txt"', do='fill', on='"File name:"', text='C:\\Users\\Public\\tea.txt')
same('fill "Amount" = 12.5 => "Total" = "25"', on='"Amount"', text='12.5', must=['"Total" = "25"'])
same('fill "Full name" = "" => "Full name" = ""', text='', must=['"Full name" = ""'])
same('pick "Department" = "Sales"', do='pick', on='"Department"', text='Sales')
same('set "Send an invitation" off', do='set', on='"Send an invitation"', text='off')
same('set "Wi-Fi" = on', do='set', on='"Wi-Fi"', text='on')
same('set 7 on => 7 on', on='7', text='on', must=['7 on'])
same('key ctrl+shift+s => window "Save as"', do='key', keys=['ctrl+shift+s'])
same('key down down Return => no "Menu"', keys=['down', 'down', 'enter'], must=['no "Menu"'])
same('key down x5 => change', keys=['down'] * 5)
same('key ctrl++ => change', keys=['ctrl++'])
same('hold right 1.5', do='hold', keys=['right'], amount=1.5)
same('key kp_right numpad4 KP_8 num_5 kp_add numlock kp_enter', keys=['numpad6', 'numpad4', 'numpad8', 'numpad5', 'numpadplus', 'numlock', 'enter'])
same('scroll down => ?', do='scroll', text='down')
same('scroll down 5 => change', text='down', amount=5.0)
same('scroll "Privacy" => "Privacy"', do='scroll', on='"Privacy"')
same('scroll down in "Files" => change', text='down', on='"Files"')
same('drag 100,200 -> 300,250 => change', do='drag', points=['100,200', '300,250'])
same('drag 1,2 -> 3,4 -> 5,6 => change', points=['1,2', '3,4', '5,6'])
same('drag from "A1" to "B1" => "Name" = "A1"', points=['"A1"', '"B1"'])
same('drag "a.txt" -> "Archive" => no "a.txt"', points=['"a.txt"', '"Archive"'])
same('wait => "Finished", no "Loading"', do='wait', must=['"Finished"', 'no "Loading"'])
same('wait => "Up on" on', must=['"Up on" on'])
same('look', do='look'); same('go on', do='go')
same('ask "Which of the two "Post" folders?"', do='ask', text='Which of the two "Post" folders?')
same('done "It is saved as "tea"." => file "C:\\tea.txt"', do='done', text='It is saved as "tea".', must=['file "C:\\tea.txt"'])
same('click "OK" => window "Report" closed', must=['no window "Report"'])
same('click "Name" => cursor "Name"', must=['cursor "Name"'])
refused('Sure, I will click on Save', 'no such order'); refused('', 'an empty line'); refused('wait', 'wait for what'); refused('key ctrl+banana', 'no such key'); refused('fill "Name" "Anna"', 'the = is missing')
refused('click "Save" => the file is saved', 'cannot be checked'); refused('type "never ends', 'without an end'); refused('drag 1,2', 'from where to where'); refused('set "box"', 'on or off')
# More than one way: it writes on although it cannot be sure what a thing is called, or whether a question comes
same('click "Save" or "Keep" => no window "Save as"', do='click', on='"Save" or "Keep"', must=['no window "Save as"']); same('click tab "Data" or "Table"#2 or "Values" beside "Sheet"', on='tab "Data" or "Table"#2 or "Values" beside "Sheet"'); same('fill "Name" or "Full name" = "Anna or Mira" enter', on='"Name" or "Full name"', text='Anna or Mira', keys=['enter']); same('click "Save or discard"', on='"Save or discard"'); same('set "Wi-Fi" or "WLAN" on', on='"Wi-Fi" or "WLAN"', text='on')
same('key ctrl+s => window "Save as" or file "C:\\tea.txt", no "Saving"', keys=['ctrl+s'], must=['window "Save as" or file "C:\\tea.txt"', 'no "Saving"']); same('wait => "Done" or no "Loading" or "Mode" = "new"', must=['"Done" or no "Loading" or "Mode" = "new"'])
def when(line, cond, rest):
    o = O.read(line); q = O.read(rest); check(f'{line} is understood', ([str(m) for m in o.when], o.do, str(o.on), o.text, o.keys, [str(m) for m in o.must]) == (cond, q.do, str(q.on), q.text, q.keys, [str(m) for m in q.must]) and o.line == line, (o.when, o))
when('if window "Tip" click "OK" => no window "Tip"', ['window "Tip"'], 'click "OK" => no window "Tip"'); when('if no window "Save as": type "Tea" enter', ['no window "Save as"'], 'type "Tea" enter'); when('if "Replace it?" then key enter => file "C:\\a.txt"', ['"Replace it?"'], 'key enter => file "C:\\a.txt"')
when('if "Wi-Fi" off, set "Wi-Fi" on', ['"Wi-Fi" off'], 'set "Wi-Fi" on'); when('if window "Error" or "not found" stop "The file is not there."', ['window "Error" or "not found"'], 'stop "The file is not there."'); when('If window "Open the file" fill "File name:" = "if all goes well" enter', ['window "Open the file"'], 'fill "File name:" = "if all goes well" enter')
refused('if window "Tip"', 'what is to be done then'); refused('if click "OK"', 'what has to be so'); refused('if it works click "OK"', 'cannot be checked')
# A sentence is no order that went wrong. But a word that is none may well have been meant as one
def remark(line):
    try: O.read(line); return None
    except O.Unclear as e: return isinstance(e, O.Remark)
for line, want in (('Mouse does not work in the menu, so keys.', True), ('Level done; on to the next.', True), ('Red at 472,412 completes the column.', True), ('Now the first level:', True), ('5♥ goes on the 6♣.', True), ('Hover works but the click did not; again.', True), ('Wait for it to end.', True), ('Press "OK" now.', False), ('Press enter.', False), ('press the enter key', False), ('Click the red ball => ?', None), ('Click on the red ball.', None), ('Done with it => the end.', False)): check(f'{"a remark" if want else "an order" if want is None else "an order that cannot be read"}: {line}', remark(line) is want, remark(line))
# As people say it: double click, right-click
for line, do, on in (('double click 1138,193 => ?', 'double', (1138, 193)), ('double click "Reports"', 'double', 'Reports'), ('double-click "Reports"', 'double', 'Reports'), ('right-click "Reports" => "Rename"', 'right', 'Reports'), ('Right click 5,6', 'right', (5, 6)), ('click 200,440 right => ?', 'right', (200, 440)), ('click 5,6 twice', 'double', (5, 6)), ('click right 150,150 => ?', 'right', (150, 150)), ('click double "Reports"', 'double', 'Reports'), ('click Right', 'click', 'Right'), ('click 5,6 left => change', 'click', (5, 6)), ('click "click"', 'click', 'click'), ('click the button "Fill"', 'click', 'Fill'), ('double click the "Fill"', 'double', 'Fill')):
    o = O.read(line); check(f'{line} is understood', o.do == do and (o.on.at or o.on.name) == on, (o.do, o.on))

# What recorded jobs held and nobody could read: a question to the model each time
for line, do, on, text, keys in (('fill "Name Box" or click 55,120 = "A12" enter', 'fill', '"Name Box" or 55,120', 'A12', ['enter']), ('click "OK" or 300,200 => ?', 'click', '"OK" or 300,200', '', []), ('click "OK" or 12 => ?', 'click', '"OK" or 12', '', []), ('click "OK" or click "Yes" => ?', 'click', '"OK" or "Yes"', '', []),
                                 ('key ctrl+grave => ?', 'key', 'None', '', ['ctrl+`']), ('"/tmp/a b.png" => window "a b.png"', 'open', 'None', '/tmp/a b.png', []), ('"https://a.example/x" => ?', 'open', 'None', 'https://a.example/x', [])):
    try: o = O.read(line); r = o.do, str(o.on), o.text, o.keys
    except O.Unclear as e: r = str(e)
    check(f'{line} is understood', r == (do, on, text, keys), r)
refused('"Save" => window "Save as"', 'no such order')

o = O.read('ask "Which one?" "red" "blue" "green" "grey"'); check('a question with four answers keeps them all', (o.text, o.keys) == ('Which one?', ['red', 'blue', 'green', 'grey']), (o.text, o.keys)); refused('ask "Which?" "1" "2" "3" "4" "5" "6"', 'at most five')

# what a key is called depends on where somebody has learned it: the cmd of a Mac is the ctrl of the others. A name that is only half understood types a letter into the middle of a text
def keys(line):
    try: return O.read(line).keys
    except O.Unclear as e: return str(e)
had = O.MAC
for O.MAC, main in ((False, 'ctrl'), (True, 'cmd')):
    on = 'on a Mac' if O.MAC else 'elsewhere'; both = lambda what, line, want: check(f'{what} {on}: {line}', keys(line) == want, keys(line))
    for k in ('cmd+a', 'Cmd+A', 'Command+a', '\u2318A', '\u2318+a', 'cmd-a', 'cmd a', 'Cmd + A', 'CommandOrControl+A', 'ControlOrMeta+a', 'mod+a'): both('everything is marked', f'key {k}', [main + '+a'])
    both('several are held, in one order', 'key shift+command+s', [main + '+shift+s']); both('the signs of a Mac', 'key \u21e7\u2318\u2325V', [main + '+alt+shift+v']); both('option', 'key option+f', ['alt+f']); both('the real one', 'key control+a', ['control+a' if O.MAC else 'ctrl+a'])
    both('ctrl alone in front of a key belongs to it', 'key ctrl c', ['ctrl+c']); both('and two of them', 'key ctrl shift s', ['ctrl+shift+s']); both('also shift', 'key shift tab', ['shift+tab']); both('and between texts', 'type ctrl a "Tea" enter', [('key', 'ctrl+a'), ('text', 'Tea'), ('key', 'enter')]); both('and behind a field', 'fill "Note" = "Tea" Command+Enter', [main + '+enter'])
    both('alt goes to the menus, and letters lead through them', 'key alt h a c', ['alt', 'h', 'a', 'c']); both('twice the same is meant so', 'key shift shift', ['shift', 'shift']); both('alone it stays alone', 'key down ctrl', ['down', 'ctrl']); both('larger', 'key ctrl +', ['ctrl++']); both('held down they are held together anyway', 'hold ctrl w 1', ['ctrl', 'w'])
    both('to the program before', 'key cmd+tab', ['cmd+tab' if O.MAC else 'alt+tab']); both('no such key', 'key banana+a', 'no such key: banana')
O.MAC = True; check('meta is the cmd of a Mac', keys('key meta+a') == ['cmd+a'], keys('key meta+a')); check('there it is so for the system itself as well', O.chord('Meta+E', 'win') == 'cmd+e', O.chord('Meta+E', 'win')); check('and back and forward, which have no key of their own there, are what they are in every window', (keys('key browserback'), keys('key browserforward')) == (['cmd+['], ['cmd+]']), (keys('key browserback'), keys('key browserforward'))); O.MAC = False; r = keys('key meta+a'); check('and elsewhere it may be two keys: both are named', 'ctrl+a' in r and 'win+a' in r, r)
r = keys('key ctrl+cmd+f'); check('ctrl and cmd together are one and the same key there: refused', 'same key' in r, r); check('for the system itself, and on a web page, it is clear which one is meant', (O.chord('Meta+E', 'win'), O.chord('Meta+a', 'cmd')) == ('win+e', 'ctrl+a')); O.MAC = had

print(f'{len(bad)} wrong' if bad else 'all right'); sys.exit(bool(bad))
