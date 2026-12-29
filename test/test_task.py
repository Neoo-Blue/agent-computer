"""Whole jobs in a made-up computer with a made-up model: what is done, in which order, what is asked, and how long nothing moves. No screen, no model, no waiting."""
import pathlib, sys; sys.stdout.reconfigure(encoding='utf-8')
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent), str(pathlib.Path(__file__).resolve().parent)]; import pc_task as T, pc_ways, made, tempfile, shutil
bad = []; loud = '-v' in sys.argv
def check(what, ok, more=''): (ok or bad.append(what)); print('ok   ' if ok else 'WRONG', what, '' if ok and not loud else more[:900])
def job(c, answer, text='Write a note about tea and save it', **more):
    m = made.Writer(c, answer, **more.pop('mind', {})); t = T.Task(text, c, m, say=lambda *a: print('     ', *a) if loud else None, **more); out = t.run(); return out, m, T.report(out)
SAVE = '''open "notes" => window "Notes"
type "Tea" enter
type "It is made of leaves."
key ctrl+shift+s => window "Save as"
fill "File name:" = "C:\\tea.txt"
click "Save" => no window "Save as", file "C:\\tea.txt"
done "The note is saved." => file "C:\\tea.txt"'''

c = made.notes(made.Computer()); out, m, r = job(c, lambda n, t: SAVE)
check('a job that goes as it was foreseen needs the model once', out.done and len(m.heard) == 1 and c.doc.value == 'Tea\nIt is made of leaves.' and 'C:\\tea.txt' in c.files, str((out.said, len(m.heard), c.did)))
check('the hand moves while the model still writes', r['first'] < 1.1, str(r))
check('and nothing stands still for long', r['middle'] < 1 and r['still'] < 1.5, str(r))

c = made.notes(made.Computer(), lose='ctrl+shift+s'); out, m, r = job(c, lambda n, t: SAVE)
check('a key that got lost is pressed once more by the quick half alone', out.done and len(m.heard) == 1 and c.did.count(('key', 'ctrl+shift+s')) == 2, str((out.said, m.heard[1:], c.did)))

c = made.notes(made.Computer(), late=1.5); out, m, r = job(c, lambda n, t: 'open "notes" => window "Notes"\ntype "Tea"\nkey ctrl+shift+s => ?\ntype "/home/tea.txt" enter => no window "Save as"\ndone "saved" => file "*.txt/home/tea.txt"')
check('a path right behind a shortcut waits for the window that takes it, and does not land in the document', out.done and len(m.heard) == 1 and c.doc.value == 'Tea', str((out.said, m.heard[1:], c.did)))

c = made.notes(made.Computer(), save='Save a copy'); fix = lambda n, t: SAVE if n == 1 else 'wait => window "Save a copy"\ngo on' if n == 2 else 'done "saved" => file "C:\\tea.txt"'
out, m, r = job(c, fix)
check('something else came: only this step is put right, the others stay', out.done and c.did.count(('type', 'Tea')) == 1 and c.did.count(('open', 'notes')) == 1, str((out.said, m.heard[1:], c.did)))
check('the model is told which step it was, what is there, and what waits', 'WRONG: key ctrl+shift+s' in m.heard[1] and 'Save a copy' in m.heard[1] and 'ON HOLD: fill "File name:"' in m.heard[1], m.heard[1])

c = made.Computer(); made.notes(c); go = c.programs['notes']
def heavy(): p = c.window('Loading', 'notes'); p.busy = True; c.after(8, lambda: (c.close(p), go()))
c.programs['notes'] = heavy; out, m, r = job(c, lambda n, t: SAVE)
check('a program that takes long is waited for, and nobody is asked', out.done and len(m.heard) == 1, str((out.said, m.heard[1:], c.did)))

c = made.notes(made.Computer())
def popup(): p = c.window('A new version', 'notes', 'note'); p.add('button', 'Later'); p.add('button', 'Update')
c.after(1.6, popup); out, m, r = job(c, lambda n, t: SAVE)
check('a window that nobody has called is put off by rule', out.done and ('rule', 'Later') in c.did and len(m.heard) == 1, str((out.said, m.heard[1:], c.did)))

c = made.Computer(); w = c.window('Lamps'); w.add('button', 'Scenes', click=lambda: c.after(.2, lambda: (w.add('item', 'Reading'), w.add('button', '+', click=lambda: c.window('New scene', 'lamps', 'dialog').add('field', 'Name', value='')))))
out, m, r = job(c, lambda n, t: ['click "Scenes" => ?', 'click "+" => window "New scene"\nfill "Name" = "Evening"\ndone "made" => "Name" = "Evening"'][n - 1] if n < 3 else 'done "?" => "x"', 'make a scene')
check('where it cannot know what comes it says so, and is shown', out.done and len(m.heard) == 2 and 'item "Reading"' in m.heard[1] and 'button "+"' in m.heard[1], str((out.said, m.heard[1:], c.did)))
check('of a window it has seen already it is told only what is new', '"Scenes"' not in m.heard[1].split('SCREEN')[1], m.heard[1] if len(m.heard) > 1 else '')

c = made.notes(made.Computer()); out, m, r = job(c, lambda n, t: 'open "notes" => window "Notes"\nI will now type the text.\ntype "Tea"\ndone "ok" => "Tea"' if n == 1 else 'go on\ndone "ok" => "Tea"')
check('a sentence between the orders is left out, and costs no question', out.done and len(m.heard) == 1 and c.did.count(('type', 'Tea')) == 1, str((out.said, m.heard[1:], c.did)))
c = made.notes(made.Computer()); out, m, r = job(c, lambda n, t: 'open "notes" => window "Notes"\ntipe "Milk"\ntype "Tea"\ndone "ok" => "Tea"' if n == 1 else 'go on\ndone "ok" => "Tea"')
check('an order that cannot be read is told, and the others go on', out.done and 'cannot be read' in m.heard[1] and c.did.count(('type', 'Tea')) == 1, str((out.said, m.heard[1:], c.did)))
c = made.Computer(); w = c.window('Maze'); w.add('text', 'Level 1'); w.keys['enter'] = lambda: w.add('text', 'Level 2'); out, m, r = job(c, lambda n, t: 'Level done; on to the next.\nkey enter => ?' if n == 1 else 'done "ok" => "Level 2"'); check('it is told along with what came of the others', out.done and len(m.heard) == 2 and '("Level done; on to the next." is no order, and was left out.)' in m.heard[1], str((out.said, m.heard[1:])))

c = made.Computer(no=('Pay now',)); w = c.window('Shop'); w.add('button', 'Pay now', click=lambda: c.did.append('PAID')); out, m, r = job(c, lambda n, t: 'click "Pay now" => "Thank you"' if n == 1 else 'done "Not paid: you said no." => "Pay now"', 'buy it')
check('what the person has said no to is not pressed', 'PAID' not in c.did and ('click', 'Pay now') not in c.did and 'said no' in m.heard[1], str(c.did))

c = made.notes(made.Computer()); out, m, r = job(c, lambda n, t: 'open "notes" => window "Notes"\ndone "It is saved." => file "C:\\tea.txt"' if n == 1 else SAVE.split('\n', 1)[1])
check('done without its proof is not done', out.done and len(m.heard) == 2 and 'C:\\tea.txt' in c.files, str((out.said, m.heard[1:], c.did)))

c = made.Computer(); w = c.window('Team'); [w.add('text', n) and w.add('button', 'Edit', click=lambda n=n: c.did.append('edit ' + n)) for n in ('Anna', 'Tom')]
out, m, r = job(c, lambda n, t: 'click "Edit" => change' if n == 1 else 'done "x" => "Tom"', 'edit Tom'); check('two of one name are never guessed', '2 things are called "Edit"' in m.heard[1] and not [d for d in c.did if str(d).startswith('edit')] and out.acts[0].ended - out.acts[0].began < .6, str((m.heard[1:], c.did, out.acts[0])))
c = made.Computer(); w = c.window('Saving'); a = w.add('list', 'File name:', value=''); b = w.add('field', 'File name:', value=''); a.box, b.box = (100, 100, 300, 24), (104, 102, 270, 20); out, m, r = job(c, lambda n, t: 'fill "File name:" = "x.txt"\nclick "File name:" => "x.txt"\ndone "ok" => "x.txt"', 'fill it'); check('a line inside its own list, both called the same, is one thing', out.done and b.value == 'x.txt' and len(m.heard) == 1, str((m.heard[1:], c.did)))
c = made.Computer(); w = c.window('Boxes'); b = w.add('box', 'Wi-Fi', on=False); out, m, r = job(c, lambda n, t: 'set "Wi-Fi" on\nset "Wi-Fi" on\ndone "on" => "Wi-Fi" on', 'on'); check('a box that is on already is left alone', out.done and c.did.count(('click', 'Wi-Fi')) == 1 and b.on, str(c.did))
c = made.Computer(); w = c.window('Shop'); w.add('link', 'Lamps', click=lambda: c.after(1.3, lambda: [w.add('button', f'Lamp {i}') for i in range(9)])); out, m, r = job(c, lambda n, t: 'click "Lamps" => ?' if n == 1 else 'click "Lamp 3" => "Lamp 3"\ndone "ok" => "Lamp 3"' if 'Lamp 3' in t else 'done "nothing there" => "Lamps"', 'look for lamps')
check('the page came while the model was still thinking: it is told at once', out.done and ('click', 'Lamp 3') in c.did and any('The screen has changed since' in h for h in m.heard) and len(m.heard) == 3, str((out.said, m.heard[1:], c.did)))
c = made.Computer(); w = c.window('Clock'); w.add('text', 'x'); tick = lambda: (setattr(w, 'paint', w.paint + 1), c.after(.1, tick)); tick(); w.add('button', 'Go', click=lambda: None); out, m, r = job(c, lambda n, t: 'click "Go" => ?' if n == 1 else 'done "ok" => "x"', 'go'); check('what only ticks is no new screen', out.done and m.cuts == 0, str(m.heard[1:]))
def invaders(then, seen=True):
    """A game tells nothing of itself: the words off its picture are read a little differently each time."""
    c = made.Computer(); c.looked = c.looked if seen else lambda w: None; w = c.window('Invaders'); w.dumb = True; words = [w.add('text', n, drawn=True) for n in ('SCORE', 'LIVES', 'LEVEL', 'START', 'OPTIONS')]; n = [0]; names = [t.name for t in words]
    def tick(): n[0] += 1; [setattr(t, 'name', f'{a} {n[0]}') for t, a in zip(words, names)]; c.after(.1, tick)
    tick(); w.keys['enter'] = lambda: c.after(.9, lambda: then(w)); return job(c, lambda n, t: 'key enter => ?' if n == 1 else 'stop "seen"', 'play')
out, m, r = invaders(lambda w: None); check('words that are read a little differently off the picture of a game are no new screen', len(m.heard) == 2, str(m.heard[1:]))
out, m, r = invaders(lambda w: None, seen=False); check('nor is a screen of which there was no picture yet', len(m.heard) == 2, str(m.heard[1:]))
c = made.Computer(); w = c.window('Kapman'); w.add('text', 'Score'); c.after(3, lambda: c.close(w)); real = c.frame
def frame(w_, after):
    if c.pane(w_) is None: raise T.Wrong('that window is gone')
    return real(w_, after)
c.frame = frame; out, m, r = job(c, lambda n, t: 'react\npress("x")\nend' if n == 1 else 'stop "it has ended"', 'play'); check('a game that its own keys have ended is told as that', len(m.heard) == 2 and 'One of the keys may have ended it' in m.heard[1], str(m.heard[1:]))
c = made.Computer(); w = c.window('Kapman'); w.add('text', 'Score'); out, m, r = job(c, lambda n, t: 'react\npress("x")\nend' if n == 1 else 'Playing well.\ngo on' if n < 4 else 'done "ok" => "Score"', 'play'); check('a remark beside an order that is understood is no fault', out.done and len(m.heard) == 4 and not any('is no order' in h for h in m.heard), str(m.heard[1:]))
c = made.Computer(); w = c.window('Kapman'); w.add('text', 'Score'); out, m, r = job(c, lambda n, t: 'react\nonce: few = lambda a: a < 5\nif few(1): press("x")\nend' if n == 1 else 'key up => ?\nreact\nif few(2): press("y")\nend' if n == 2 else 'done "ok" => "Score"', 'play'); check('a program that begins later in the job knows the helpers of the one before', out.done and len(m.heard) == 3 and not any('few' in h for h in m.heard[1:]), str(m.heard[1:]))
c = made.Computer(); w = c.window('Kapman'); w.add('text', 'Score'); out, m, r = job(c, lambda n, t: 'react\npress("x")\nend' if n == 1 else 'Playing well.' if n == 2 else 'done "ok" => "Score"', 'play'); check('a remark alone is one', out.done and 'WRONG: "Playing well." is no order' in m.heard[2], str(m.heard[1:]))
def moves(c, until=1e9):   # a game in which something moves, until that moment
    import numpy as np; old = c.frame
    def frame(w, after): p, t = old(w, after); p = np.array(p); x = int(min(t, until) * 10) % 30; p[:, x:x + 5] = 200; return p, t
    c.frame = frame
def longer(*said, over=100, limit=60, until=1e9):
    """A program that needs no better one, and a job that takes longer than one usually may. SAID: the answers of the model. (is it done, when it was over, what the model heard)"""
    c = made.Computer(); w = c.window('Kapman'); w.add('text', 'Score'); moves(c, until); out, m, r = job(c, lambda n, t: said[n - 1].replace('PLAY', f'react\npress("x")\nif now > {over}: stop("over")\nend') if n <= len(said) else 'done "ok" => "Score"' if 'ended by itself' in t else 'go on', 'play', limit=limit); return out.done, out.ended, m.heard
d, t, h = longer('PLAY', 'go on 120'); check('a program may be left to itself for so many seconds: nobody is asked meanwhile, and the job has that much longer', d and t > 100 and len(h) == 3, (d, t, [x[-300:] for x in h[1:]]))
d, t, h = longer('PLAY\ngo on 2 min'); check('that may stand right behind it', d and t > 100 and len(h) == 2, (d, t, [x[-300:] for x in h[1:]]))
d, t, h = longer('PLAY', 'go on for 30 s', over=45); check('when that time is over it is shown how it goes, as before', d and 3 < len(h) < 8 and 'It has run for 3' in h[2], (d, t, [x[-300:] for x in h[1:]]))
d, t, h = longer('PLAY', over=500); check('without that a job is not longer than it may be', not d and t < 70, (d, t, len(h)))
d, t, h = longer('PLAY', 'react\nblob(\nend', 'go on 120'); check('a program that goes wrong is told at once all the same', d and 'cannot be used' in h[2] and len(h) == 4, (d, t, [x[-300:] for x in h[1:]]))
d, t, h = longer('PLAY', 'go on 120', 'done "over" => "Score"', until=30); check('when nothing moves any more it is over, or stuck: then it is asked all the same', d and 38 < t < 46 and 'Nothing has moved in it for' in h[2], (d, t, [x[-300:] for x in h[1:]]))
d, t, h = longer('PLAY', 'go on 120', 'go on', until=30); check('but only once, when it is to go on nevertheless', d and t > 100 and len(h) == 4, (d, t, [x[-300:] for x in h[1:]]))
def tells(**more):
    """What whoever follows the job gets to read while a program is left to itself: it says how many it has"""
    c = made.Computer(); w = c.window('Kapman'); w.add('text', 'Score'); moves(c); m = made.Writer(c, lambda n, t: 'react\nonce: n = 0\nn += 1\nif n % 600 == 0: say(f"{n // 600} caught")\nif now > 100: stop("over")\nend\ngo on 200' if n == 1 else 'done "ok" => "Score"'); told = []; out = T.Task('play', c, m, say=told.append, limit=60, **more).run(); return out.done, [x for x in told if 'it says' in x]
d, x = tells(); check('meanwhile whoever follows the job reads what it says, now and then', d and 3 <= len(x) <= 7 and 'it says: 1 caught' in x[0], (d, x))
def opens(what, title, want): c = made.Computer(); c.window('Desk'); c.programs[what] = lambda: c.window(title, 'allegro'); out, m, r = job(c, lambda n, t: f'open "{what}" => window "{want}"\ndone "ok" => window "{title}"' if n == 1 else 'stop "seen"', 'play'); return len(m.heard), out.ended
for what, title, want in (('open-invaders', 'open-invaders', 'Open Invaders'), ('wordwarvi', 'wordwarvi', 'Word War'), ('kobodl', 'Kobo', 'Kobo Deluxe')): check(f'a window that writes its name in another way is the one that was opened: {want}', (r := opens(what, title, want))[0] == 1 and r[1] < 3, r)
check('but Word is not WordPad', opens('wordproc', 'WordPad', 'Word')[0] == 2)
def waits(order, late=None, answer=None, every=0, **how):
    """How long it waits for a word on a screen on which something moves all the time, and what the model is told then. LATE: so long after its screen the word comes. EVERY: so often comes another title page."""
    c = made.Computer(); w = c.window('Invaders'); vars(w).update(dict(dumb=True) | how); w.add('text', 'Designed for Linux', drawn=True); n = [0]
    def title(): w.paint += 1; w.things.clear(); every and c.after(every, title); w.add('text', 'Press any key', drawn=True); star = w.add('text', 'star', drawn=True); late and c.after(late, lambda: w.add('text', 'Start', drawn=True)); tick(star)
    def tick(star): n[0] += 1; star.name = f'star {n[0]}'; c.after(.1, lambda: tick(star))
    c.after(2.5, title); out, m, r = job(c, lambda n, t: order if n == 1 else answer or 'stop "seen"', 'play', limit=90); return out.ended, m.heard[1:]
t, h = waits('wait => "Start"'); check('another screen that says something else is told, and not waited at until its time is over', t < 7 and 'another screen has come' in h[0] and 'Press any key' in h[0], (t, h))
t, h = waits('wait => "Start"\ndone "ok" => "Start"', 1.2); check('a word that comes a moment after the rest of its screen is waited for', not h, (t, h))
t, h = waits('wait => "Start"', dark=True); check('a line of text on a black page is another screen as well, though most of it is black as before', t < 7 and 'another screen has come' in h[0], (t, h))
t, h = waits('wait => "Start"', dark=True, dumb=False); check('but not where the program tells what is in it: a line more in a terminal is no new screen', 'another screen' not in h[0], (t, h))
t, h = waits('wait 20 => "Start"', answer='wait 20 => "Start"', every=6); check('who has seen three of them and waits on for the same word is left alone', sum('another screen has come' in x for x in h) == 3 < len(h), (t, [x[:90] for x in h]))
def lives(alive):
    """A game that tells its points and lives: one life less is most of what it tells."""
    c = made.Computer(); w = c.window('Kapman'); w.alive = alive; w.add('entry', 'Game'); told = [w.add('text', 'Lives: 3'), w.add('text', 'Score: 0')]
    w.keys['left'] = lambda: c.after(.9, lambda: [setattr(t, 'name', n) for t, n in zip(told, ('Lives: 2', 'Score: 40'))]); return job(c, lambda n, t: 'key left => ?' if n == 1 else 'stop "seen"', 'play')[1].heard
h = lives(True); check('a life less in a game is no new screen: the model is not cut off while it thinks', len(h) == 2, str(h[1:]))
h = lives(False); check('in a window that stands still as much that is new is one', len(h) == 3 and 'The screen has changed since' in h[2], str(h[1:]))
def learned(better, limit=900):
    """What the model is told of a game the second time. BETTER: the program that takes the place of the first one, after more than ten seconds."""
    room = tempfile.mkdtemp(prefix='pc-ways-'); play = lambda answer, **k: (c := made.Computer(), w := c.window('Kapman', 'kapman'), w.add('text', 'Score'), job(c, answer, 'Play Kapman for a minute', ways=pc_ways.Ways(room), **k))[-1]
    def first(n, t): return 'react\nonce: k = "first"\npress(k)\nend' if n == 1 else f'react\n{better}\nend' if better and 'has run for' in t and float(t.split('has run for ')[1].split()[0]) > 10 else 'go on' if 'has run for' in t else 'done "over" => "Score"'
    one, two = play(first, limit=limit), play(lambda n, t: 'done "ok" => "Score"'); shutil.rmtree(room, ignore_errors=True); return one[0], two[1].heard[0]
out, t = learned('press("second")\nstop("lost")'); check('a game was lost as soon as a better program had begun: the one before it is known the next time', out.done and 'react known' in t and 'press(k)' in t and 'second' not in t, t)
out, t = learned('', 30); check('and so is one that was still playing when the time was over', not out.done and 'react known' in t and 'press(k)' in t, out.said + t)
def cut_off():
    """The caller has gone while a game was being played. What the model is told the next time."""
    room = tempfile.mkdtemp(prefix='pc-ways-')
    def gone(): raise KeyboardInterrupt
    c = made.Computer(); w = c.window('Kapman', 'kapman'); w.add('text', 'Score'); c.after(15, gone)
    try: job(c, lambda n, t: 'react\npress("x")\nend' if n == 1 else 'go on', 'Play Kapman for a minute', ways=pc_ways.Ways(room)); return 'it went on'
    except KeyboardInterrupt: pass
    c = made.Computer(); w = c.window('Kapman', 'kapman'); w.add('text', 'Score'); t = job(c, lambda n, t: 'done "ok" => "Score"', 'Play Kapman for a minute', ways=pc_ways.Ways(room))[1].heard[0]; shutil.rmtree(room, ignore_errors=True); return t
t = cut_off(); check('and one that was cut off from outside', 'react known' in t and 'press("x")' in t, t)
def sized(then, inside=False):
    """The size of the window in which a remembered program runs. It was written in one of 1280 x 740. THEN: what the window has the next time. INSIDE: another program is running already."""
    room = tempfile.mkdtemp(prefix='pc-ways-'); at = []
    def play(size, answer): c = made.Computer(); w = c.window('Kapman', 'kapman'); w.size = size; w.add('text', 'Score'); m = job(c, answer, 'Play Kapman for a minute', ways=pc_ways.Ways(room))[1]; at.append(w.size); return m.heard[0]
    play((1280, 740), lambda n, t: 'react\npress("x")\nend' if n == 1 else 'go on' if 'has run for' in t and float(t.split('has run for ')[1].split()[0]) < 12 else 'done "over" => "Score"')
    for _ in range(2): t = play(then, lambda n, t: ('react\npress("y")\nend' if inside else 'react known') if n == 1 else 'react known' if inside and n == 2 else 'go on' if 'has run for' in t and float(t.split('has run for ')[1].split()[0]) < 25 else 'done "over" => "Score"')
    shutil.rmtree(room, ignore_errors=True); return at, t
at, t = sized((640, 400)); check('a remembered program gets a window of the size it was written for', at[1:] == [(1280, 740)] * 2 and t.count('# in a window of 1280 x 740') == 1, (at, t)); at, t = sized((640, 400), True); check('also when it takes the place of another one', at[1:] == [(1280, 740)] * 2, (at, t))
def beside():
    """One has played for a while in a small window when the remembered one takes its place, for which the window gets larger, and then the game is over. What is known of it the next time."""
    room = tempfile.mkdtemp(prefix='pc-ways-'); ran = lambda t: float(t.split('has run for ')[1].split()[0]) if 'has run for' in t else 0
    def play(size, answer): c = made.Computer(); w = c.window('Kapman', 'kapman'); w.size = size; w.add('text', 'Score'); return job(c, answer, 'Play Kapman for a minute', ways=pc_ways.Ways(room))[1].heard
    play((1280, 740), lambda n, t: 'react\npress("x")\nend' if n == 1 else 'go on' if ran(t) < 12 else 'done "over" => "Score"'); two = []
    play((640, 400), lambda n, t: 'react\npress("y")\nend' if n == 1 else 'go on' if ran(t) < 12 else 'done "over" => "Score"' if two else two.append(1) or 'react known'); t = play((640, 400), lambda n, t: 'done "ok" => "Score"')[0]; shutil.rmtree(room, ignore_errors=True); return t
t = beside(); check('it is remembered with the size of the window in which it has played', 'press("y")' in t and '# in a window of 640 x 400' in t, t)
out, m, r = invaders(lambda w: setattr(w, 'paint', 1)); check('another screen of a game is one', len(m.heard) == 3 and 'The screen has changed since' in m.heard[2], str(m.heard[1:]))
c = made.Computer(); w = c.window('Keys'); w.add('text', 'x'); out, m, r = job(c, lambda n, t: 'hold right 0.3 => ?\nhold left 0.3 => ?\nkey space => ?' if n == 1 else 'done "ok" => "x"', 'try the keys'); check('several tries in a row are made in one go, and shown together', out.done and len(m.heard) == 2 and len([d for d in c.did if d[0] in ('hold', 'key')]) == 3 and 'This came of' in m.heard[1], str((m.heard[1:], c.did)))
c = made.Computer(); w = c.window('Endless'); w.add('button', 'More', click=lambda: None); out, m, r = job(c, lambda n, t: 'click "Gone" => change', 'never'); check('what goes wrong again and again is given up, and said', not out.done and 'went wrong' in out.said and out.ended < 90, str((out.said, out.ended)))
c = made.Computer(); w = c.window('Ask'); w.add('button', 'A'); c.answers['Which one?'] = 'the first'; out, m, r = job(c, lambda n, t: 'ask "Which one?"' if n == 1 else 'done "ok" => "A"', 'ask'); check('a question goes to the person, and the answer to the model', out.done and 'The person says: the first' in m.heard[1], str(m.heard[1:]))
c = made.Computer(); w = c.window('Ask'); w.add('button', 'A'); c.answers['Which one?'] = 'the first'; c.late_answer = 400; out, m, r = job(c, lambda n, t: 'ask "Which one?"' if n == 1 else 'done "ok" => "A"', 'ask', limit=60); check('the time in which nobody answers is none of the job', out.done, str((out.said, m.heard[1:])))
c = made.Computer(); c.alone = True; w = c.window('Ask'); w.add('button', 'A'); out, m, r = job(c, lambda n, t: 'ask "Which one?"\nclick "A" => "A"' if n == 1 else 'done "I took the first." => "A"', 'ask')
check('who wants to be asked nothing is not asked, and nobody waits for an answer', out.done and not c.asked and len(m.heard) == 2 and 'WRONG' not in m.heard[1] and 'yourself' in m.heard[1], str((c.asked, m.heard[1:]))); check('and that is said at the beginning, so that it need not even ask', 'Nobody' in m.heard[0] and 'Nobody' not in job(made.Computer(), lambda n, t: 'stop "x"', 'ask')[1].heard[0], m.heard[0])
c = made.Computer(); c.alone = True; c.window('Ask').add('button', 'A'); out, m, r = job(c, lambda n, t: 'ask "Which one?"', 'ask'); check('and who asks all the same, again and again, comes to an end', not out.done and out.ended < 60, str((out.said, out.ended)))
c = made.notes(made.Computer()); c.knows = True; out, m, r = job(c, lambda n, t: SAVE, 'Write a note about tea in notes and save it')
check('what the job names is opened while the model still thinks, and only once', out.done and r['first'] < .3 and c.did.count(('open', 'notes')) == 1 and 'Being opened at this moment: "notes"' in m.heard[0], str((r, c.did)))
def surfed(answer, late=0.0, words='Play the game in http://here/catch'):   # another browser stands open, with nothing in it, and the page comes up in the usual one. LATE: so long nothing of it is to be seen
    c = made.Computer(); c.knows = True; c.window('about:blank - Globe', 'globe'); c.window('Letter', 'writer')
    def page():
        p = c.window('Orchard - Compass', 'compass'); p.blank = late > 0
        def drawn(): p.blank = False; p.paint += 1; p.add('button', 'Start', click=lambda: None)
        c.after(late, drawn)
    c.programs['http://here/catch'] = page; out, m, r = job(c, answer, words); return c, out, m, r
GUESS = 'wait 20 => window "Globe", no "about:blank"\nlook'
c, out, m, r = surfed(lambda n, t: 'wait 20 => window "Globe", "Start"\ndone "ok" => "Start"'); check('what else was announced with it is waited for all the same', out.done and len(m.heard) == 1 and r['seconds'] < 4, str((out.said, r['seconds'], m.heard[1:])))
c, out, m, r = surfed(lambda n, t: GUESS if n == 1 else 'click "Start" => ?\ndone "ok" => "Start"'); check('a page is not waited for by the name of another browser that happens to stand open', out.done and c.panes[0].title == 'Orchard - Compass' and not any(d[0] == 'front' for d in c.did) and len(m.heard) == 2 and r['seconds'] < 5, str((out.said, r['seconds'], m.heard[1:], c.did)))
check('the model is told that it need not wait for a page', 'nor wait for it' in m.heard[0], m.heard[0])
c, out, m, r = surfed(lambda n, t: 'look' if n == 1 else 'click "Start" => ?\ndone "ok" => "Start"', 2.5); check('what it writes is carried out when something is drawn in the page', out.done and len(m.heard) == 2 and '"Start"' in m.heard[1], str((out.said, m.heard[1:])))
c, out, m, r = surfed(lambda n, t: 'look' if n == 1 else 'done "ok" => "Letter"' if n == 2 else 'stop "no"', 60); check('a page that never comes is not waited for without an end', r['seconds'] < 12 and len(m.heard) > 1, str((r['seconds'], m.heard[1:])))
c, out, m, r = surfed(lambda n, t: 'open "http://here/catch" => window "Globe"\nclick "Start" => ?' if n == 1 else 'click "Start" => ?\ndone "ok" => "Start"', words='play'); check('nor is an older window of that name fetched when the model opens the page itself', out.done and ('front', 'about:blank - Globe') not in c.did and 'not there: window "Globe"' in m.heard[1] and 'In front: "Orchard - Compass"' in m.heard[1], str((out.said, m.heard[1:], c.did)))
c = made.notes(made.Computer())
def pushy(): p = c.window('Chat', 'chat'); p.add('field', 'Message', value='', cursor=True)
c.after(1.75, pushy); out, m, r = job(c, lambda n, t: SAVE); chat = next(p for p in c.panes if p.title == 'Chat')
check('another program pushes itself in front: it goes behind again, and nothing is typed into it', out.done and chat.things[0].value == '' and c.doc.value == 'Tea\nIt is made of leaves.' and len(m.heard) == 1, str((out.said, m.heard[1:], c.did, chat.things[0].value)))
c = made.Computer(); w = c.window('Mail', 'mail'); w.add('link', 'Open the page', click=lambda: c.after(.6, lambda: c.window('The page', 'browser').add('button', 'Buy')))
out, m, r = job(c, lambda n, t: 'click "Open the page" => window "The page"\nclick "Buy" => "Buy"\ndone "x" => window "The page"', 'open it'); check('a window of another program that was announced is worked in', out.done and ('click', 'Buy') in c.did, str((out.said, m.heard[1:], c.did)))
room = tempfile.mkdtemp(prefix='pc-task-')
c = made.notes(made.Computer(), save='Save a copy'); out, m, r = job(c, fix, 'Write a note about tea in Notes and save it as C:\\tea.txt', ways=pc_ways.Ways(room)); c = made.notes(made.Computer(), save='Save a copy'); m2 = made.Writer(c, lambda n, t: ''); T.Task('Write a note about coffee in Notes and save it as D:\\coffee.txt', c, m2, say=lambda *a: None, ways=pc_ways.Ways(room), limit=2).run(); shutil.rmtree(room, ignore_errors=True)
check('the next time it is told how it went, and what did not lead there', 'KNOWN: a job like this went so' in m2.heard[0] and 'wait => window "Save a copy"' in m2.heard[0] and 'NOT key ctrl+shift+s for window "Save as"' in m2.heard[0], m2.heard[0])
for a, b, w in (('Document', 'Document1 - Word', 1), ('Doc', 'Document1', 0), ('10', '100', 0), ('Save', "Don't save", 0), ('.csv', 'a.csv', 1), ('.csv', 'a.csvx', 0), ('Total:', 'Total: 10', 1), ('Book', 'Bookmark', 0), ('A1', 'A12', 0), ('30%', '30% of', 1), ('(3)', 'New (3) items', 1), ('5 \u20ac', '25 \u20ac', 0), ('\u4fdd\u5b58', '\u53e6\u5b58\u4e3a \u4fdd\u5b58\u6587\u4ef6', 1), ('\u00c4rzte', '\u00c4rzte im Dienst', 1)): check(f'{a!r} {"stands" if w else "does not stand"} in {b!r}', (T.alike(a, b) > 0) == bool(w), str(T.alike(a, b)))
check('a not in a text that somebody has written turns nothing round', T.alike('\u5510\u6709\u6885\u9999', '\u98ce\u4e0d\u505c / \u5510\u6709\u6885\u9999', True) > 0 and not T.alike('Save', "Don't save"))
c = made.Computer(); c.programs['Zipper File Manager'] = lambda: c.window('C:\\Users', 'zfm').add('button', 'Add', click=lambda: None); c.named = lambda job: 'Zipper File Manager'; out, m, r = job(c, lambda n, t: 'wait 20 => window "Zipper"\nclick "Add" => window "Users"\ndone "x" => "Add"', 'With Zipper pack it'); check('what was opened under a name may be called otherwise', out.done and out.ended - out.began < 3 and len(m.heard) == 1, str((out.said, m.heard[1:], out.acts)))
c = made.Computer(); w = c.window('Start page', 'browser'); w.add('button', 'New', click=lambda: c.after(.4, lambda: c.window('Members', 'browser').add('field', 'Name', value=''))); out, m, r = job(c, lambda n, t: 'click "New" => no window "Start page"\nfill "Name" = "Anna"\ndone "x" => "Name" = "Anna"' if n == 1 else 'done "x" => "x"', 'add Anna'); check('no window: of one that is no dialog it is enough that it lies behind', out.done and len(m.heard) == 1, str((out.said, m.heard[1:])))
print(f'{len(bad)} wrong' if bad else 'all right'); sys.exit(bool(bad))
