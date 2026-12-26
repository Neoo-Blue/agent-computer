"""Trouble: situations that a review has thought up, in the made-up computer with the made-up model. Each of them went wrong once. No screen, no model, no waiting."""
import json, pathlib, queue, re, shutil, sys, tempfile; sys.stdout.reconfigure(encoding='utf-8')
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent), str(pathlib.Path(__file__).resolve().parent)]; import pc_task as T, pc_ways, pc_think, made; pl = pathlib
bad = []
def check(what, ok, more=''): (ok or bad.append(what)); print('ok   ' if ok else 'WRONG', what, '' if ok else str(more)[:900])
def job(c, answer, text='Write a note about tea and save it', **more):
    m = made.Writer(c, answer, **more.pop('mind', {})); t = T.Task(text, c, m, say=lambda *a: None, **more); out = t.run(); return out, m, T.report(out)
SAVE = '''open "notes" => window "Notes"
type "Tea" enter
type "It is made of leaves."
key ctrl+shift+s => window "Save as"
fill "File name:" = "C:\\tea.txt"
click "Save" => no window "Save as", file "C:\\tea.txt"
done "The note is saved." => file "C:\\tea.txt"'''
fix = lambda n, t: SAVE if n == 1 else 'wait => window "Save a copy"\ngo on' if n == 2 else 'done "saved" => file "C:\\tea.txt"'

# 1. Keys, text and clicks go into the wrong window as soon as a second program is involved
c = made.Computer(); w = c.window('Mail', 'mail'); body = w.add('field', 'Body', value='', cursor=True); w.add('link', 'Open the page', click=lambda: c.after(.6, lambda: c.window('The page', 'browser').add('field', 'Search', value='', cursor=True)))
out, m, r = job(c, lambda n, t: 'click "Open the page" => window "The page"\ntype "tea"\ndone "x" => "tea"' if n == 1 else 'done "x" => "x"', 'look for tea'); check('what is typed goes into the window that was announced, also when it is one of another program', out.done and body.value == '' and ('front', 'Mail') not in c.did, str((out.said, m.heard[1:], c.did)))
c = made.Computer(); w = c.window('Letter', 'writer'); w.add('document', 'Text', value='', cursor=True); w.keys['enter'] = lambda: c.did.append('RETURN IN THE LETTER')
def broker(): d = c.window('Security', 'broker', 'dialog'); d.add('text', 'Open it?'); d.keys['enter'] = lambda: c.close(d)
w.keys['ctrl+o'] = lambda: c.after(.2, broker); out, m, r = job(c, lambda n, t: 'key ctrl+o => window "Open"' if n == 1 else 'key enter => no window "Security"\ndone "x" => window "Letter"', 'open it')
check('a window of another program came of an order, and the model answers it: the key goes there', out.done and 'RETURN IN THE LETTER' not in c.did, str((out.said, m.heard[1:], c.did)))
c = made.notes(made.Computer()); typing1 = c.type
def push_in(): p = c.window('Chat', 'chat'); p.add('button', 'Save as', click=lambda: c.did.append('PRESSED IN THE CHAT')); p.add('field', 'Message', value='', cursor=True)
c.type = lambda keys: (typing1(keys), push_in()); out, m, r = job(c, lambda n, t: 'open "notes" => window "Notes"\ntype "Tea"\nclick "Save as" => window "Save as"\ndone "x" => window "Save as"' if n == 1 else 'done "x" => "x"')
check('a window that has pushed itself in front has a button of the same name: it is not that one', out.done and 'PRESSED IN THE CHAT' not in c.did, str((out.said, m.heard[1:], c.did)))
c = made.notes(made.Computer()); f = c.window('Chat', 'chat').add('field', 'Message', value='', cursor=True); typing2 = c.type; c.type = lambda keys: (typing2(keys), c.close(c.notes)); out, m, r = job(c, lambda n, t: SAVE if n == 1 else 'done "x" => "x"')
check('the program has closed itself: nothing is typed into what lies there instead', f.value == '' and 'is not there' in m.heard[1], str((f.value, m.heard[1:], c.did)))
c = made.Computer(); w = c.window('Team', 'team'); w.add('button', 'Remove', click=lambda: c.did.append('REMOVE BEHIND'))
def edit(): d = c.window('Edit', 'team', 'dialog'); [d.add('text', n) and d.add('button', 'Remove') for n in ('Phone', 'Mail')]
w.add('button', 'Edit', click=edit); out, m, r = job(c, lambda n, t: 'click "Edit" => change\nclick "Remove" => change' if n == 1 else 'done "x" => "Phone"', 'remove a number'); check('two of a name in the dialog: the one in the window behind it is not taken instead', 'REMOVE BEHIND' not in c.did and '2 things are called' in m.heard[1], str((m.heard[1:], c.did)))

# 2. An announced window that is blocked by its own dialog: a loop without an end. And done is believed while a question of the program is still open
c = made.Computer(); w = c.window('Report', 'writer'); d = c.window('Tip', 'writer', 'dialog'); d.add('button', 'Close', click=lambda: c.close(d))
def calls(x):   # as the real one (pc_hands.front): whoever calls a window that waits for the answer to its own dialog gets the dialog, and no word about it
    c.did.append('called'); c.pass_(.01)
    if c.did.count('called') > 60: raise T.Stop('it goes round and round')
c.to_front = calls; out, m, r = job(c, lambda n, t: 'wait => window "Report"\ndone "x" => window "Report"' if n == 1 else 'click "Close" => no window "Tip"\ngo on', 'read it'); check('a window that is blocked by a dialog of its own is called once, and then the model is asked', out.done and len(m.heard) == 2, str((out.said, m.heard[1:], len(c.did))))
c = made.Computer(); w = c.window('tea.txt - Notes', 'notes'); w.add('document', 'Text', value='Tea'); w.keys['ctrl+s'] = lambda: c.window('Replace?', 'notes', 'dialog').add('button', 'Yes', click=lambda: c.write('C:\\tea.txt'))
out, m, r = job(c, lambda n, t: 'key ctrl+s => change\ndone "It is saved." => window "Notes"' if n == 1 else 'click "Yes" => file "C:\\tea.txt"\ndone "x" => file "C:\\tea.txt"', 'save it'); check('it is not done while a question of the program is still open', 'C:\\tea.txt' in c.files, str((out.said, m.heard[1:], c.did)))
c = made.Computer(); c.window('Page').add('button', 'A'); out, m, r = job(c, lambda n, t: 'look', 'x', limit=60); check('who only looks and looks is stopped', len(m.heard) < 12, str((out.said, len(m.heard))))

# 3. Clicks, typed text and keys are sent again after one second without a visible sign
c = made.Computer(); w = c.window('Shop'); cart = w.add('link', 'Cart (0)'); n1 = []; w.add('button', 'Add', click=lambda: (n1.append(1), c.after(1.6, lambda k=len(n1): setattr(cart, 'name', f'Cart ({k})'))))
out, m, r = job(c, lambda k, t: 'click "Add" => "Cart (1)"\ndone "x" => "Cart (1)"' if k == 1 else 'wait => "Cart (1)"\ngo on', 'one mug'); check('a server that answers after 1.6 s: the button is pressed once', out.done and len(n1) == 1, str((len(n1), out.said, m.heard[1:], c.did)))
c = made.Computer(); w = c.window('Letter'); d = w.add('document', 'Text', value='', cursor=True); c.type = lambda keys: c.after(1.5, lambda: setattr(d, 'value', d.value + ''.join(v for k, v in keys)))
out, m, r = job(c, lambda k, t: 'type "Dear Anna"' if k == 1 else 'wait => "Dear Anna"\ndone "x" => "Dear Anna"', 'write'); c.pass_(9); check('a program that is slow gets the text once', d.value == 'Dear Anna', d.value)
c = made.Computer(); w = c.window('Pages'); w.keys['ctrl+w'] = lambda: c.did.append('CLOSED ONE'); w.add('text', 'x'); out, m, r = job(c, lambda k, t: 'key ctrl+w => no window "Pages"' if k == 1 else 'done "x" => "x"', 'close the page'); check('a key that does harm twice is pressed once', c.did.count('CLOSED ONE') == 1, str(c.did))

# 4. Orders on hold vanish without a word, and any line that begins with "Go" sets them off
for first in ('look', 'I will wait for it.', 'click "Cancel"#7 => change\nGo on', 'key tab => ?'):
    c = made.notes(made.Computer(), save='Save a copy'); out, m, r = job(c, lambda n, t: SAVE if n == 1 else first if n == 2 else 'wait => window "Save a copy"\ngo on' if n == 3 else 'done "x" => "x"')
    check(f'what is on hold waits on when the repair begins with {first[:24]!r}', out.done and len(m.heard) == 3 and 'ON HOLD' in m.heard[2] and 'C:\\tea.txt' in c.files, str((out.said, m.heard[2:], c.did)))
c = made.notes(made.Computer(), save='Save a copy'); out, m, r = job(c, lambda n, t: SAVE if n == 1 else 'Go back to the text first.' if n == 2 else 'key esc => no window "Save a copy"\ndone "Not saved." => "Tea"'); check('a sentence that begins with Go sets nothing off', out.said == 'Not saved.' and 'C:\\tea.txt' not in c.files, str((out.said, m.heard[2:], c.did)))
class Late: stdout = [json.dumps(dict(type='result', subtype='error_during_execution', is_error=True)).encode()]; wait = lambda s: 0
m = pc_think.Mind.__new__(pc_think.Mind); m.q, m.p, m.asked, m.ended, m.cut_at, m.began, m.turns, m.log = queue.Queue(), Late(), 2, 0, 1, 0, [], print; m.listen(); x = m.next(0); check('the late end of a turn that was broken off is not the end of the next one', x[0] == 'stop', str(x))

# 5. react among other orders: the next line ends the program after a few pictures, the loop can wait 900 s for an end it has already heard, a forgotten end drops the program, and a bet
def seen(c):   # the made-up computer has moving pictures as well
    import numpy as np; born = []; c.grain = lambda w: 1.0; c.film = lambda w: None; c.frame = lambda w, last: (c.pass_(.02), (np.zeros((40, 60, 3), np.uint8), c.t))[1]
    def stop(text=''): raise T.R.Halt(text)
    c.words = lambda w, eyes, say: dict(now=c.t - (born or born.append(c.t) or born)[0], press=lambda k: c.did.append('press ' + k), stop=stop, say=say); w = c.window('Field'); w.add('picture', 'x'); [w.add('button', n, click=lambda: setattr(w, 'paint', w.paint + 1)) for n in ('Start', 'Again')]; return c
c = seen(made.Computer()); out, m, r = job(c, lambda n, t: 'react\npress("space")\nif now > 2: stop("over")\nend\nclick "Again" => change\ndone "x" => "Again"' if n == 1 else 'done "x" => "x"', 'play'); check('a program in the middle of other orders runs until it ends itself, and then they follow', out.done and sum(b - a for a, b in out.played) > 1.9 and ('click', 'Again') in c.did, str((out.said, out.played, m.heard[1:])))
c = seen(made.Computer()); out, m, r = job(c, lambda n, t: 'click "Begin" => change\nreact\nif now > 2: stop("over")\nend\nclick "Again" => change' if n == 1 else 'click "Start" => change\ngo on' if n == 2 else 'done "x" => "Again"', 'play', mind=dict(pace=.001)); check('the end of a turn that was heard while a program ran is not waited for a second time', out.done and out.ended < 60, str((out.said, out.ended)))
c = seen(made.Computer()); out, m, r = job(c, lambda n, t: 'react\npress("space")' if n == 1 else 'click "Again" => change\ndone "x" => "Again"', 'play'); check('a program whose last line was forgotten runs all the same', 'press space' in c.did, str((out.said, m.heard[1:])))
c = seen(made.Computer()); out, m, r = job(c, lambda n, t: ['react\npress("space")\nend', 'react\nimport os\nend', 'react\npress("up")\nx = nothing\nend', 'click "Again" => change\ndone "x" => "Again"'][n - 1], 'play'); check('a better program that cannot be used takes nothing away from the one that runs', out.done and len(out.played) == 1 and 'import is not allowed' in m.heard[2] and 'nothing' in m.heard[3] and c.did[c.did.index('press up') + 1] == 'press space', str((out.said, out.played, m.heard[2:])))
c = seen(made.Computer()); out, m, r = job(c, lambda n, t: 'react\nimport os\nend' if n == 1 else 'done "x" => "Again"', 'play'); check('a program that could not be read is no movement, and it went wrong', r['first'] is None and r['wrong'] == 1, str(r))

# 6. set on a box that is on already crashes the job, and orders without => count as done although nobody has looked
room = tempfile.mkdtemp(prefix='pc-task-'); c = made.Computer(); w = c.window('Settings'); w.add('box', 'Wi-Fi', on=True)
try: out, m, r = job(c, lambda n, t: 'set "Wi-Fi" on\ndone "x" => "Wi-Fi" on', 'switch it on', ways=pc_ways.Ways(room)); ok = out.done
except AttributeError as e: ok = False
shutil.rmtree(room, ignore_errors=True); check('a box that is on already, as the very first order of a job', ok)
c = made.Computer(); w = c.window('Settings'); w.add('box', 'Wi-Fi', on=True); out, m, r = job(c, lambda n, t: 'set "Wi-Fi" on => "Connected"\ndone "x" => "Wi-Fi" on' if n == 1 else 'done "Not connected." => "Wi-Fi" on', 'connect'); check('and what was announced for it is looked for all the same', out.said == 'Not connected.', str((out.said, m.heard[1:])))
c = made.Computer(); w = c.window('Notes'); w.add('button', 'Save', click=lambda: c.write('C:\\tea.txt')); w.lose = 'Save'; out, m, r = job(c, lambda n, t: 'click "Save"\ndone "It is saved."' if n == 1 else 'click "Save" => file "C:\\tea.txt"\ndone "x" => file "C:\\tea.txt"', 'save it'); check('an order that announces nothing is not taken as done', len(m.heard) > 1 and 'not there: change' in m.heard[1] and 'C:\\tea.txt' in c.files, str((out.said, m.heard[1:], c.files)))

# 7. Jobs that go well are given up: wait has 2.5 s of patience, and the third equal failure in the whole job ends it
c = made.Computer(); w = c.window('Report'); w.add('button', 'Make', click=lambda: c.after(12, lambda: w.add('text', 'Finished'))); out, m, r = job(c, lambda n, t: 'click "Make" => ?\nwait 60 => "Finished"\ndone "x" => "Finished"', 'make it'); check('what takes twelve seconds without a sign can be waited for', out.done and len(m.heard) == 1, str((out.said, out.ended, m.heard[1:])))
c = made.Computer(); w = c.window('Team'); f = w.add('field', 'Name', value=''); w.add('button', 'Add', click=lambda: w.add('item', f.value)); five = 'Anna Berta Clara Dora Emil'.split()
out, m, r = job(c, lambda n, t: '\n'.join(f'fill "Name" = "{x}"\nclick "Add" => "Member added"' for x in five) + '\ndone "x" => "Emil"' if n == 1 else 'go on', 'five people', mind=dict(pace=.02)); check('the same small mistake for the third time is no reason to give up a job that gets on', out.done, str((out.said, [t.name for t in w.things])))

# 8. pick on a button that unfolds a list only presses the button, and is reported as right
c = made.Computer(); w = c.window('Form'); w.add('button', 'Department', click=lambda: w.add('entry', 'Sales')); out, m, r = job(c, lambda n, t: 'pick "Department" = "Sales"\ndone "x" => "Department"', 'choose'); check('a button that unfolds a list: the entry is chosen, and not only the button pressed', ('pick', 'Department', 'Sales') in c.did, str(c.did))
c = made.Computer(); w = c.window('Form'); w.add('text', 'Payment'); w.add('choice', 'Invoice', on=False); out, m, r = job(c, lambda n, t: 'pick "Payment" = "Invoice"\ndone "x" => "Payment"' if n == 1 else 'done "Not chosen." => "Payment"', 'choose'); check('and where nothing can be picked the model hears it', out.said == 'Not chosen.' and 'is no list' in m.heard[1], str((out.said, c.did)))

# 9. The wrong one of several is taken: "name"#2, beside, numbers, and names in other languages
c = made.Computer(); w = c.window('List'); [w.add('button', 'Edit', click=lambda n=n: c.did.append('EDIT ' + n), enabled=n != 'Anna') for n in ('Anna', 'Berta', 'Clara')]; out, m, r = job(c, lambda n, t: 'click "Edit"#2 => change' if n == 1 else 'done "x" => "Edit"', 'edit Berta'); check('the second one is the second, also when the first is switched off', 'EDIT Berta' in c.did and 'EDIT Clara' not in c.did, str(c.did))
c = made.Computer(); w = c.window('Rules'); w.add('box', 'Enabled', on=True); b = w.add('box', 'Enabled', on=False); w.lose = 'Enabled'; out, m, r = job(c, lambda n, t: 'set "Enabled"#2 on\ndone "x" => "Enabled"#2 on', 'rule B'); check('and it is the second one that is looked at afterwards', out.done and b.on, str((out.said, b.on, m.heard[1:])))
c = made.Computer(); w = c.window('Shop')
def shelf(y, *cells): [setattr(w.add(k, n, click=lambda n=n: c.did.append(f'{n} {y}')), 'box', (40 + 130 * i, y, 120, 20)) for i, (k, n) in enumerate(cells)]
shelf(40, ('button', 'Add')); shelf(100, ('text', 'Red mug'), ('text', '14.00'), ('button', 'Add to list'), ('button', 'Add')); shelf(140, ('text', 'Blue mug'), ('text', '14.00'), ('button', 'Add to list'), ('button', 'Add')); shelf(180, ('text', 'Cup'), ('button', 'Add to list'))
out, m, r = job(c, lambda n, t: ['click "Add" beside "Blue mug" => change', 'click "Add" beside "Cup" => change', 'click "Add" beside "14.00" => change', 'done "x" => "Add"'][min(n, 4) - 1], 'the blue one'); check('beside: what stands in the same row, and there the name that fits best', {d for d in c.did if isinstance(d, str)} == {'Add 140', 'Add to list 180'}, str(c.did))
check('beside something that is there twice: nobody guesses', '2 things are called' in m.heard[3], str(m.heard[3:]))
c = made.Computer(); w = c.window('Tabs')
for x in ('Anna', 'Berta', 'Clara', 'Dora'): t1 = w.add('button', ''); t1.click = lambda t1=t1, x=x: (w.things.remove(t1), c.did.append('closed ' + x))
out, m, r = job(c, lambda n, t: 'click 1 => change\nclick 2 => change' if n == 1 else 'done "x" => change', 'close Anna and Berta'); check('a number is not used for the one that has moved up into its place', 'closed Clara' not in c.did and 'may be another thing by now' in m.heard[1], str((c.did, m.heard[1:])))
check('names with a letter behind them, and with a no in front, in other languages', [T.alike(*x) for x in (('保存', '保存(S)'), ('保存', '不保存(N)'), ('Speichern', 'Nicht speichern'), ('Save', "Don't save"))] == [2, 0, 0, 0])
try: x = str(T.O.read('set "A" on, "B" off').on)
except T.O.Unclear: x = ''
check('two boxes on one line are not read as one', x == '', x)

# 10. Passwords are printed and kept in clear

def sign_in(plan, **more):
    c = made.Computer(); w = c.window('Sign in'); w.add('field', 'Password', value='', cursor=True, secret=True); w.add('button', 'Go', click=lambda: w.add('text', 'Welcome')); w.keys['enter'] = lambda: w.add('text', 'Welcome');
    for k, v in more.items(): setattr(c, k, v)
    said1 = []; room = tempfile.mkdtemp(prefix='pc-task-'); t = T.Task('sign in', c, made.Writer(c, lambda n, x: plan), say=said1.append, ways=pc_ways.Ways(room)); out = t.run(); kept = ''.join(f.read_text('utf-8') for f in pl.Path(room).glob('*')); shutil.rmtree(room, ignore_errors=True); return str((said1, out.said, [(a.order, a.why) for a in out.acts], kept))
def refuses(x, text): raise T.Wrong('nothing arrived in the field')
for what, plan, more in (('that is typed', 'type "blue-7" enter => "Welcome"\ndone "x" => "Welcome"', {}), ('that is announced', 'fill "Password" = "blue-7" => "Password" = "blue-7"\nclick "Go" => "Welcome"\ndone "x" => "Welcome"', {}), ('that did not arrive', 'fill "Password" = "blue-7" => "Password" = "blue-7"', dict(fill=refuses))): k1 = sign_in(plan, **more); check(f'a password {what} is told nobody and kept nowhere', 'blue-7' not in k1, k1)

# 11. The same address is never opened a second time, a program that was closed meanwhile not always
c = made.Computer(); pages = []
def site():
    if not pages: pages.append(c.window('First page', 'browser')); pages[0].add('link', 'Next', click=lambda: setattr(pages[0], 'title', 'Second page'))
    pages[0].title = 'First page'
c.programs['https://a.example/'] = site; out, m, r = job(c, lambda n, t: 'open "https://a.example/" => window "First page"\nclick "Next" => window "Second page"\nopen "https://a.example/" => window "First page"\ndone "x" => window "First page"', 'look at it twice'); check('an address whose window shows another page by now is opened again', out.done and len(m.heard) == 1, str((out.said, m.heard[1:], c.did)))
c = made.notes(made.Computer()); c.after(1.5, lambda: c.close(c.notes)); out, m, r = job(c, lambda n, t: 'open "notes" => window "Notes"\nwait => no window "Notes"\nopen "notes" => window "Notes"\ndone "x" => window "Notes"', 'open it, wait until it is closed, open it again'); check('and a program that has been closed since, too', out.done and c.did.count(('open', 'notes')) == 2, str((out.said, m.heard[1:], c.did)))

# 12. type .. enter is called wrong when return closes the window or leads to another one
c = made.Computer(); w = c.window('Untitled', 'notes'); w.add('document', 'Text', value='Tea', cursor=True); w.keys['ctrl+s'] = lambda: ask1()
def ask1(): d = c.window('Save as', 'notes', 'dialog'); f = d.add('field', 'File name:', value='', cursor=True); d.keys['enter'] = lambda: (c.write(f.value), c.close(d))
out, m, r = job(c, lambda n, t: 'key ctrl+s => window "Save as"\ntype "C:\\tea.txt" enter => no window "Save as", file "C:\\tea.txt"\ndone "x" => file "C:\\tea.txt"' if n == 1 else 'go on', 'save it'); check('typed, and return closes the window: what was announced has come, and nobody looks for the text', out.done and len(m.heard) == 1, str((out.said, m.heard[1:], c.did)))
c = made.Computer(); w = c.window('Letter'); d = w.add('document', 'Text', value='', cursor=True); w.busy = True; c.after(3, lambda: setattr(w, 'busy', False)); c.type = lambda keys: c.after(max(0, 3 - c.t), lambda: setattr(d, 'value', keys[0][1])); out, m, r = job(c, lambda n, t: 'type "Dear Anna"\ndone "x" => "Dear Anna"' if n == 1 else 'done "x" => "x"', 'write'); check('a program that is at work is given time before it is said that the text has not arrived', out.done and len(m.heard) == 1, str((out.said, m.heard[1:])))

# 13. What is remembered leaves out the step that did it, calls the right key wrong, files it under the wrong window, and is written over by a second job

def kept(answer, sentence, again, c): room = tempfile.mkdtemp(prefix='pc-task-'); job(c, answer, sentence, ways=pc_ways.Ways(room)); k = pc_ways.Ways(room).known(again, ['pages']); shutil.rmtree(room, ignore_errors=True); return k
k = kept(fix, 'Write a note about tea in Notes', 'Write a note about coffee in Notes', made.notes(made.Computer(), save='Save a copy')); check('an order after which something else came than was announced belongs to the job, with what came', '  key ctrl+shift+s => window "Save a copy"\n' in k, k); check('and it is remembered for the window in which it was done', 'in "Notes":\n  NOT key ctrl+shift+s for window "Save as": window "Save a copy" came of it' in k, k)
for name in ('', 'Next'):
    c = made.Computer(); w = c.window('Pages'); w.add('button', name, click=lambda: c.window('Page 3 of 12', 'pages', 'dialog').add('text', 'three')); k = kept(lambda n, t: f'click {name and chr(34) + name + chr(34) or 1} => ?\ndone "x" => "three"', 'turn the page', 'turn the page', c)
    check('a title is remembered so that it can be announced' if name else 'a number in the list is not handed on to the next job', 'click "Next" => window "Page"' in k if name else 'click 1' not in k and 'click (a thing' in k, k)
room = tempfile.mkdtemp(prefix='pc-task-'); b1 = pc_ways.Ways(room); b1.step('two', 'Two', 'click "New" => "x"', '"x"'); b1.close(); a1, b1 = pc_ways.Ways(room), pc_ways.Ways(room); a1.known('x'); b1.step('two', 'Two', 'click "Newer" => "x"', '"x"'); b1.close(); a1.step('three', 'Three', 'click "Z" => "z"', '"z"'); a1.close(); check('two jobs at the same time do not write over what the other one has learned', 'Newer' in str(pc_ways.Ways(room).book('two')))
v = pc_ways.Ways(room); v.failed('once', 'Once', 'click "A" => "b"', 'nothing'); v.step('once', 'Once', 'click "A" => "a"', '"a"'); check('what has gone well after a mistake is told', 'click "A" => "a"' in v.known('x', ['once']), v.known('x', ['once'])); shutil.rmtree(room, ignore_errors=True)

# 14. Standstill: a window with a clock in it holds every order that cannot come true up for 45 s, and report() counts held keys as standstill
c = made.Computer(); w = c.window('Page'); w.add('button', 'A'); beat = lambda: (setattr(w, 'paint', w.paint + 1), c.after(.9, beat)); beat(); out, m, r = job(c, lambda n, t: 'click "Next" => "B"' if n == 1 else 'done "x" => "A"', 'x'); check('a clock in the window: what cannot come is not waited for three quarters of a minute', out.done and out.ended < 12, str((out.ended, m.heard[1:])))
c = made.Computer(); c.window('Field').add('text', 'x'); out, m, r = job(c, lambda n, t: 'hold right 4\nhold left 4\ndone "x" => "x"', 'x'); check('while a key is held down nothing stands still', r['still'] < 1.5 and r['middle'] < .5, str(r))
c = made.Computer(); c.window('Page').add('text', 'x'); out, m, r = job(c, lambda n, t: 'I will look.\ndone "x" => "y"' if n < 3 else 'done "x" => "x"', 'x'); check('what had to be put right is counted, also when it was no movement', r['wrong'] == 2, str(r))

print(f'{len(bad)} wrong' if bad else 'all right'); sys.exit(bool(bad))
