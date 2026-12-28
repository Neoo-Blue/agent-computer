"""The person takes over in the middle of a job, and gives the computer back: nothing is done meanwhile, and then the job goes on. First in a made-up computer, then, on Windows, the switch, the keys and the label
themselves. Nothing is pressed, no model is asked."""
import pathlib, subprocess, sys, time; sys.stdout.reconfigure(encoding='utf-8')
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parent), str(HERE)]; import pc_task as T, made
bad = []; loud = '-v' in sys.argv
def check(what, ok, more=''): (ok or bad.append(what)); print('ok   ' if ok else 'WRONG', what, '' if ok and not loud else str(more)[:900], flush=True)
def job(c, answer, text='Write a note about tea and save it', **more): m = made.Writer(c, answer); t = T.Task(text, c, m, say=lambda *a: print('     ', *a) if loud else None, **more); out = t.run(); return out, m, T.report(out)
SAVE = '''open "notes" => window "Notes"
type "Tea" enter
type "It is made of leaves."
key ctrl+shift+s => window "Save as"
fill "File name:" = "C:\\tea.txt"
click "Save" => no window "Save as", file "C:\\tea.txt"
done "The note is saved." => file "C:\\tea.txt"'''
rest = lambda n, t: SAVE if n == 1 else 'go on'

c = made.notes(made.Computer()); had = []; c.after(1.7, lambda: c.takes(42, lambda: had.append(len(c.did)))); out, m, r = job(c, rest)
check('while the person has the computer nothing is done', had and len(c.did) > had[0] and c.gave_at - c.took_at >= 42 and not [t for t in c.did_at if c.took_at < t < c.gave_at], (had, c.did, c.did_at, c.took_at, c.gave_at))
check('then the job goes on where it was, and is done once', out.done and c.doc.value == 'Tea\nIt is made of leaves.' and 'C:\\tea.txt' in c.files, (out.said, c.doc.value, c.did))
check('the model hears that they had it, for how long, how it looks now, and what waits', len(m.heard) == 2 and 'The person had taken over for 42 s' in m.heard[1] and 'SCREEN' in m.heard[1] and 'ON HOLD: ' in m.heard[1], m.heard[1:])
check('it counts as time of the person', 42 <= r['person'] < 44, r)

c = made.notes(made.Computer()); c.after(1.7, lambda: c.takes(2000)); out, m, r = job(c, rest, limit=60); check('however long they need, the time of the job does not run out', out.done, out.said)

def other(): w = c.window('Sign in', 'browser'); w.add('text', 'Welcome back')   # a program of their own: which one it is the model hears, what stands in it is not its business. The job goes on in its own window
c = made.notes(made.Computer()); c.after(1.7, lambda: c.takes(30, other)); out, m, r = job(c, rest)
check('a window that they have opened themselves is told, and the job goes on in its own', out.done and '"Sign in"' in m.heard[1] and c.doc.value == 'Tea\nIt is made of leaves.', (out.said, m.heard[1:], c.did))
def more(): c.doc.value += ' (black)'; w = c.window('Spelling', 'notes'); w.add('text', 'No mistakes were found'); w.add('button', 'Fine', click=lambda: c.close(w))
c = made.notes(made.Computer()); job(c, rest); at = c.did_at[c.did.index(('key', 'enter'))]   # while it is still writing
c = made.notes(made.Computer()); c.after(at, lambda: c.takes(30, more)); out, m, r = job(c, lambda n, t: SAVE if n == 1 else 'click "Fine"\ngo on' if 'No mistakes' in t else 'go on')
check('what they have done in the program of the job is seen before anything else is pressed, and stays', out.done and 'No mistakes were found' in m.heard[1] and c.doc.value.startswith('Tea (black)'), (out.said, c.doc.value, m.heard[1:], c.did))

c = made.notes(made.Computer()); c.after(.4, lambda: c.takes(20)); out, m, r = job(c, lambda n, t: SAVE); check('also while the model is still thinking', out.done and len(m.heard) == 2 and m.cuts == 1 and c.doc.value == 'Tea\nIt is made of leaves.', (out.said, m.heard[1:], m.cuts, c.did))
c = made.notes(made.Computer()); c.takes(5); out, m, r = job(c, lambda n, t: SAVE); check('and before it has begun', out.done and c.doc.value == 'Tea\nIt is made of leaves.', (out.said, m.heard[1:], c.did))
c = made.notes(made.Computer()); c.after(1.7, lambda: c.takes(9)); c.after(11.2, lambda: c.takes(9)); out, m, r = job(c, rest); check('and twice in one job', out.done and 18 <= r['person'] < 20 and c.doc.value == 'Tea\nIt is made of leaves.', (out.said, r, m.heard[1:], c.did))

# a small program that plays: it waits, and goes on by itself. Nobody has to be asked how a game goes on that was only held up
if hasattr(made, 'Game'):
    c = made.Game(); c.after(4, lambda: c.takes(15)); out, m, r = job(c, lambda n, t: 'react\npress("space")\nend\ndone "played"' if n == 1 else 'go on' if c.t < 40 else 'done "played"', 'Play the game')
    between = [t for t in c.did_at if c.took_at < t < c.gave_at]; after = [t for t in c.did_at if c.gave_at <= t < c.gave_at + 1]
    check('a program that plays stops, and goes on by itself the moment they give it back', not between and after and not any('had taken over' in h and 'SCREEN' in h for h in m.heard), (len(between), len(after), m.heard[1:3]))
else: check('a program that plays can be tried in the made-up computer', False)

if sys.platform == 'win32':
    import os, tempfile, threading; os.environ['PC_HOME'] = tempfile.mkdtemp(prefix='pcyours')
    import ctypes as C, pc as P, pc_hands as H, pc_lanes as L, pc_show as S; U = C.windll.user32; L.ways()
    check('nobody has taken over at first', not H.yours()); H.hand_over(True); check('the person takes over', H.yours())
    q = subprocess.run([sys.executable, '-c', 'import sys; sys.path.insert(0, sys.argv[1]); import pc_hands as H; print(H.yours()); H.hand_over(False)', str(HERE.parent)], capture_output=True, text=True); check('every pc on this desktop knows it, and any of them can take it back', q.stdout.strip() == 'True' and not H.yours(), q.stdout + q.stderr)
    until = lambda f, secs=4: next((v for v in iter(lambda: (time.sleep(.03), f())[1], object()) if v or time.time() > until.end), None) if not setattr(until, 'end', time.time() + secs) else None
    sign = lambda: S.SIGN[0]; front = U.GetForegroundWindow(); check('no label as long as nobody works', not (sign() and sign().up)); S.work('test')
    check('a job begins: the label comes up', until(lambda: sign() and sign().up)); s = sign(); print('     ', s.said(), s.place)
    check('it says which keys take over', s.keys and all(p.lower() in s.said().lower() for p in s.keys.split('+')) and 'take over' in s.said().lower(), s.said())
    ex = U.GetWindowLongW(H.H(s.h), -20); check('it lies on top, takes no cursor, lets every click through, and stands in no list of windows', ex & 0x8 and ex & 0x08000000 and ex & 0x20 and ex & 0x80 and not U.GetWindowTextLengthW(H.H(s.h)) and U.GetForegroundWindow() == front, hex(ex))
    a = C.c_uint(); U.GetWindowDisplayAffinity(H.H(s.h), C.byref(a)); check('no picture of the screen shows it, so it is in nobody\'s way when a window is read', a.value == 0x11, a.value)
    l, t, w, u = s.place; r = H.room(front); check('it stands at the lower edge of the screen, above the taskbar, whole', r[0] <= l and l + w <= r[0] + r[2] and r[1] + r[3] * .8 < t and t + u <= r[1] + r[3], (s.place, r))
    check('its keys are taken only while it is to be seen', not U.RegisterHotKey(None, 77, *H.shortcut(s.keys)))
    U.PostMessageW(H.H(s.h), 0x312, 1, 0); check('the keys hand it to the person', until(H.yours)); check('and the label says so, and how it goes back', until(lambda: 'you have taken over' in s.said().lower() and 'hand back' in s.said().lower()), s.said())
    S.work('test', False, 0); time.sleep(.5); check('it stays as long as they have it, also when the job is over', s.up and H.yours())
    U.PostMessageW(H.H(s.h), 0x312, 1, 0); check('the same keys give it back', until(lambda: not H.yours())); check('and nobody works any more: the label goes', until(lambda: not s.up, 5))
    ok = U.RegisterHotKey(None, 77, *H.shortcut(s.keys)); U.UnregisterHotKey(None, 77); check('then its keys are free for others again', ok)
    try: H.press(front, s.keys); check('nobody but the person presses these keys', False)
    except H.Fail as e: check('nobody but the person presses these keys', 'person' in str(e), e)
    # the hands: nothing goes out as long as the person has the computer, but for what is held here, and that goes up
    out = []; real = H.U.SendInput; H.U.SendInput = lambda n, e, z: (out.extend((x.k.vk, bool(x.k.flags & 2)) if x.type else ('mouse', x.m.flags) for x in e), n)[1]; key = lambda v, up: H.key(v, up, None)  # what would be sent is only written down
    def tried(f):
        out.clear()
        try: f(); return ''
        except H.Fail as e: return e.code
    H.send(key(0x57, 0)); H.DOWN['w'] = key(0x57, 1), None; out.clear(); H.hand_over(True); check('the moment they take over, what is held down goes up', out == [(0x57, True)] and not H.DOWN, out)
    check('and nothing else is sent: no key, no sign, no click, no movement', all(tried(lambda: H.send(*e)) == 'TAKEN_OVER' and not out for e in ([key(65, 0), key(65, 1)], [H.In(1, H.Either(k=H.KeyIn(0, 65, 4, 0, 0)))], [H.button('left', 0), H.button('left', 1)], [H.move(5, 5)])), out)
    H.hand_over(False); H.send(H.button('left', 0)); H.hand_over(True); code = tried(lambda: H.send(H.move(9, 9), H.button('left', 1))); check('a button that is down in the middle of a pull goes up where it is', code == 'TAKEN_OVER' and out == [('mouse', 4)], (code, out))
    check('a key that the person holds themselves stays down', tried(lambda: H.send(key(17, 1))) == 'TAKEN_OVER' and not out, out); check('and no window is brought to the front', tried(lambda: H.front(front)) == 'TAKEN_OVER')
    # one call of an agent
    def call(f, back=None):
        t = time.time(); back and threading.Timer(back, H.hand_over, (False,)).start(); code = 0
        try: f(); said = ''
        except P.Fail as e: code, said = e.code, str(e)
        except SystemExit as e: code, said = 'exit', str(e)
        return code, said, time.time() - t
    code, said, secs = call(P.wanted, .5); check('a call of an agent waits for them, does nothing more, and says that it has to look again', code == 'GIVEN_BACK' and secs >= .45 and 'Look at it again' in said and not H.yours(), (code, said, secs))
    check('and after that it goes on as ever', call(P.wanted)[0] == 0); H.hand_over(True); P.PATIENCE, was = .3, P.PATIENCE; code, said, secs = call(P.wanted); check('it does not wait for ever: after a minute the agent hears that they have it', code == 'TAKEN_OVER' and .3 <= secs < 1 and 'no mistake' in said, (code, said, secs))
    check('nobody looks over their shoulder either', call(lambda: P.main(['see']))[0] == 'TAKEN_OVER'); check('what needs no screen is answered', call(lambda: P.main(['takeover']))[0] == 0); P.PATIENCE = was
    check('meanwhile the label is up, for somebody waits', until(lambda: sign() and sign().up and 'you have taken over' in sign().said().lower())); H.hand_over(False)
    # a program that goes on by itself, in a lane of its own
    job_ = L.Lane('job'); job_.job = type('Job', (), dict(began=time.time(), whole=False, asks=None))(); job_.agent = 'x'; P.ASKED_AT['x'] = time.time(); L.HERE.lane = job_; hand = lambda n: H.BY_HAND.append((time.monotonic(), n))
    H.hand_over(True); code, said, secs = call(P.wanted, .4); check('a program in the background waits as long as it takes, and goes on by itself', code == 0 and .35 <= secs < 1.5 and not job_.gone, (code, said, secs, job_.why))
    hand(90); code = call(P.wanted)[0]; check('ctrl or alt alone does not end it: that may become the shortcut', code == 0 and not job_.gone, job_.why)
    hand(100); H.hand_over(True); code = call(P.wanted, .2)[0]; check('nor does the shortcut itself', code == 0 and not job_.gone, job_.why); H.DEAF[0] = 0
    H.hand_over(True); threading.Timer(.2, lambda: (hand(90), hand(90), hand(100), H.K.ResetEvent(H.switch()))).start(); code = call(P.wanted)[0]; check('.. also when the label belongs to another pc on this desktop, and this one only hears the keys', code == 0 and not job_.gone and not H.by_hand(), (code, job_.why, list(H.BY_HAND))); H.DEAF[0] = 0; job_.gone = False; H.BY_HAND.clear()
    hand(100); code = call(P.wanted)[0]; check('any other key does, as ever', code == 'exit' and job_.gone and 'mouse or keyboard' in job_.why, (code, job_.why)); L.HERE.lane = None; H.BY_HAND.clear()
    # keys of their own
    P.take_over(['ctrl+alt+f11']); check('they can have other keys', P.TAKES.read_text() == 'ctrl+alt+f11' and S.WISH[0] == 'ctrl+alt+f11'); S.work('other'); check('and the label says them', until(lambda: sign().up and sign().keys == 'ctrl+alt+f11', 25), sign().keys); S.work('other', False, 0)
    check('a letter alone is no such shortcut', call(lambda: P.take_over(['q']))[0] is not None and 'no shortcut' in call(lambda: P.take_over(['q']))[1]); ask, P.ask = P.ask, lambda q, *yes: 'No'
    check('no agent takes it away without the yes of the person', 'did not allow' in call(lambda: P.take_over(['off']))[1] and P.TAKES.read_text()); P.ask = lambda q, *yes: yes[0]; P.take_over(['off']); S.WORK.clear(); until(lambda: not sign().up); S.work('third'); time.sleep(1.3); check('with it there is no label any more', S.WISH[0] == '' and not sign().up); P.take_over(['on']); check('and it comes back', S.WISH[0] is None and until(lambda: sign().up)); S.work('third', False, 0); P.ask = ask
    H.U.SendInput = real; H.DOWN_HERE.clear(); import shutil; shutil.rmtree(os.environ['PC_HOME'], True)
print(f'{len(bad)} wrong: {bad}' if bad else 'all right'); sys.stdout.flush(); os._exit(bool(bad)) if sys.platform == 'win32' else sys.exit(bool(bad))
