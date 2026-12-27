"""The real screen of a whole job (pc_world) with stand-ins for eyes, hands and pc: what it asks of them, what it makes of their answers, and what it asks the person. Nothing is opened, nothing is pressed."""
import pathlib, re, sys, time, types; sys.stdout.reconfigure(encoding='utf-8'); sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent), str(pathlib.Path(__file__).resolve().parent)]
import numpy as np, pc_task as T, pc_world as W, pc_orders as O; N = types.SimpleNamespace; bad = []; did = []
def check(what, ok, more=''): (ok or bad.append(what)); print('ok   ' if ok else 'WRONG', what, '' if ok else str(more)[:700])
class Fail(Exception): pass
page = T.Window('w-1', 'Page', 'x', box=(0, 0, 800, 600))
def world(**k):
    w = W.World.__new__(W.World); w.home = 'w-1'; w.raw = {'w-1': dict(id='w-1', hwnd=1, pid=9, title='Page', app_name='x.exe', bounds=dict(x=0, y=0, width=800, height=600))}; w.pages = {}; w.boxes = {}; w.wrote = {}; w.cost = {}; w.born = {}; w.sought = {}; w.touched = 0.0; w.due = {}; w.legible = set(); w.went_on = True; w.titled = {}; w.tip = None; w.arrived = lambda r: None; w.home_ = lambda: page; w.load = {}; w.work = {}; w.reel = None; w.said = []; w.H = N(S=N(browses=lambda i: False)); w.__dict__.update(k); [setattr(w.H, n, f) for n, f in (('menus', lambda h: []), ('among', lambda k, those: k in those), ('pointer', lambda: None), ('floats', lambda h: False)) if hasattr(w, 'H') and not hasattr(w.H, n)]; hasattr(w, 'E') and not hasattr(w.E, 'popups') and setattr(w.E, 'popups', lambda q: []); hasattr(w, 'P') and hasattr(w.P, 'reads') and not hasattr(w.P, 'again_read') and setattr(w.P, 'again_read', lambda *a: []); [setattr(w.P, n, f) for n, f in (('LAST_KEY', [0, '', None]), ('takes_place', lambda *a: False), ('a_terminal', lambda r: False), ('command_of', lambda r, k: ''), ('is_file_of_program', lambda f: False), ('RUN_LINE', re.compile('krunner')), ('short', lambda r: 'x'), ('CALLED', [0, set()]), ('windows', lambda: [])) if hasattr(w, 'P') and not hasattr(w.P, n)]; return w

# 2. A button of a page, or enter, is pressed three times when the answer takes longer than a second
did.clear()
w = world(P=N(SENT=[False], ONCE_MORE=lambda k: k == 'ctrl+s')); check('enter is not sent twice, a shortcut that does no harm may be', not w.twice(['enter']) and w.twice(['ctrl+s'])); w.P.SENT[0] = True; check('and nothing any more once something was sent', not w.twice(['ctrl+s']))

# 5. The whole job dies with a TypeError as soon as the window it works in has closed and another one has come
did.clear()
w = world(P=N(Fail=Fail, windows=lambda: [dict(id='w-2', title='Step two')], popups=lambda app, target: did.append(app)), H=N(U=N(IsWindow=lambda h: False)), said=(('w-1', 'Step one'),)); w.surprises()
check('the window worked in has closed and another one has come: nobody asks for the popups of no window', did == [], str(did))

# 7. What was typed is called wrong as soon as enter has closed the window or sent the text, and when a cell shows 1.5 for 1.50
did.clear()
doc = dict(pid=9, ref_id='u1', role='document', states=[]); w = world(P=N(Fail=Fail, same_number=lambda a, b: (a, b) == ('1.5', '1.50'), told_by=lambda *a: False, reads=lambda *a: [], again_read=lambda *a: []), H=N(is_front=lambda h: False), E=N(focused=lambda *a: doc, text_of=lambda *a: 'what stood there before'), things=lambda w: [], nap=lambda s: None, changed=lambda *a: True)
check('the window for saving has closed on enter: the name need not be read in the text behind it', w.typed(page, ['tea.txt'], None) == ''); w.H.is_front = lambda h: True; w.things = lambda w: [T.Thing('cell', 'A1', '1.5')]; check('1.50 in a cell is 1.5', w.typed(page, ['1.50'], None) == '')

# 8. Letters are sent without the pause that the text fields of today's Windows need, and before a new window has the cursor
did.clear()
at = [7, 7, 1]; slow = [0, 0, 1, 1, 1]; H = N(front=lambda h: h, root=lambda h: h, focus=lambda: N(focus=at.pop(0) if len(at) > 1 else at[0]), cls=lambda h: 'NewerEdit', SLOW=('newer',), signs=lambda h, t, gap=0: did.append((t, gap)), ask=lambda h, m, ms: len(did) - (len(did) == 2 and slow.pop()))
world(P=N(Fail=Fail, hides=None), H=H, E=N(Eyes=Fail, focused=lambda *a: None)).type([('text', 'milk')]); check('letters come one after the other in a newer field, each when the last one has arrived', did == [(c, 0) for c in 'milk'] and not slow[1:], str((did, slow))); check('and only when the cursor has come into the new window', at == [1], str(at))

# 9. Words and pictures that a program tells cannot be clicked at all, and a file is pulled by the empty part of its row
did.clear()
H = N(front=lambda h: h, click=lambda h, x, y, *a: did.append((x, y)), carry=lambda h, a, g, b, sure=None: did.append((a, b))); w = world(P=N(Fail=Fail, ROWS=('option',), itself=lambda r, n: n, in_reach=lambda r, n, p: p, own_press=lambda *a: did.append('own_press')), H=H, E=N(Eyes=Fail, PRESSED=['']))
w.click(T.Thing('text', 'Read more', box=(50, 50, 90, 20), ref=dict(role='statictext', name='Read more', ref_id=None)), 'click'); check('words that a program tells without a reference are clicked with the mouse', did == [(95, 60)], str(did))
did.clear(); w.H.loose_pointer = lambda: False; w.H.is_front = lambda h: True; w.H.button = lambda which, up: (which, up); w.H.send = lambda *a: did.append(a); w.click(T.Thing('place', box=(300, 200, 1, 1)), 'click'); check('where the pointer is gone a click is the button alone: moving the mouse would turn the view', did == [(('left', 0),), (('left', 1),)], did); w.H.loose_pointer = lambda: True; did[:] = [0]
row = lambda y: T.Thing('item', 'a.jpg', box=(100, y, 640, 22), ref=dict(role='option', name='a.jpg', ref_id='u1')); w.drag([row(100), row(122)]); check('a row is taken where its name stands', did[1:] == [((137, 111), (137, 133))], str(did))
if sys.platform != 'win32':   # there the list of files is another one
    lies = {'a.jpg': 300, 'box': 344}; thing = lambda n, y: T.Thing('item', n, box=(100, y, 640, 22), ref=dict(role='option', name=n, ref_id=n, bounds=dict(x=100, y=y, width=640, height=22))); now = lambda n: {**n, 'bounds': {**n['bounds'], 'y': lies[n['name']]}}
    def carry(h, a, g, b, sure=None):
        if len(did) < 1: lies.update({k: v - 22 for k, v in lies.items()}); did.append(sure()); raise type('Moved', (Fail,), {'code': 'MOVED'})('something else lies there')   # the list moves up while the hand is on its way
        did.append((sure(), a, b))
    did.clear(); w = world(P=N(Fail=Fail, ROWS=('option',), itself=lambda r, n: now(n), lies_still=lambda n: now(n) == n, in_reach=lambda r, n, p: p), H=N(front=lambda h: h, carry=carry), E=N(Eyes=Fail, PRESSED=['']), nap=lambda s: None); w.drag([thing('a.jpg', 322), thing('box', 366)])
    check('a list that has moved since it was read, and once more while the hand is on its way: what was meant is taken where it lies by then, and put down where the other one lies by then', did == [False, (True, (137, 289), (137, 333))], str(did))

# 10. The question to the person: a yes to an entry of a menu is lost every time, and it is asked for every new line of a letter and for a tick that is taken away
did.clear()
def node(role, name, x, y, b, h, *states, **k): return dict(role=role, name=name, states=list(states), bounds=dict(x=x, y=y, width=b, height=h), available_actions=[], ref_id='u1', pid=9, hwnd=1, **k)
P = N(Fail=Fail, ONCE=set(), SENT=[False], PLAIN={'ok', 'yes'}, clean=str.lower, wanted=lambda: None, ask=N(), YOLO=pathlib.Path('no such file'), short=lambda r: 'x', unit=lambda r: 1, RISKY=re.compile('Send|Delete'), risk=lambda r, n: re.match('Send|Delete', n), own_press=lambda *a: None, THROWN=None, a_terminal=lambda r: False); P.permit = lambda r, n: P.risk(r, n) and (did.append(n), P.ONCE.add(n)); at = [None]; buttons = []
w = world(P=P, H=N(ask=lambda *a, **k: 0), E=N(Eyes=Fail, focused=lambda *a: at[0], kind=lambda h, **k: buttons)); entry = T.Thing('entry', 'Delete', ref=dict(ref_id='u1')); o = O.read('click "Delete" => no "a"')
w.refused(o, entry, [], page, list); w.refused(o, entry, [], page, list); check('a yes holds until it was really pressed: the question had closed the menu', did == ['Delete'], did); w.click(entry, 'click'); w.refused(o, entry, [], page, list); check('and only for this one press', len(did) == 2, did); did.clear()
buttons[:] = [node('button', 'Send', 10, 590, 70, 24)]; at[0] = node('textfield', 'Message', 10, 200, 700, 380); w.sure('enter', page, list); check('a new line in a letter does not send it', did == [], did)
at[0] = node('textfield', 'Message', 10, 560, 700, 26); w.yes = None; w.sure('enter', page, list); check('but return in the one line beside the button that sends is that button', did == ['Send'], did); did.clear()
w.yes = None; at[0] = node('textfield', 'Message', 10, 200, 700, 380); w.sure('ctrl+enter', page, list); check('and ctrl+return in the letter as well', did == ['Send'], did); did.clear()
buttons[:] = [node('button', 'Delete', 10, 30, 70, 24)]; w.yes = None; at[0] = node('textfield', 'Name', 10, 60, 200, 24); w.sure('enter', page, list); check('return beside a Delete in the bar of a window deletes nothing', did == [], did); did.clear()
w.yes = None; at[0] = node('listitem', 'a.jpg', 10, 60, 200, 24); w.sure('delete', page, list); check('the key delete on a thing in a list is asked', did == ['Delete a.jpg'], did); did.clear()
w.refused(O.read('set "Send me news" off'), T.Thing('box', 'Send me news', on=True), [], page, list); check('to take a tick away sends nothing', did == [], did)
at[0] = node('checkbox', 'Send', 10, 60, 20, 20, 'checked'); w.sure('space', page, list); check('nor does the key that takes it away', did == [], did)

# 11. A quick program brings the whole job down when another window comes to the front or the camera is off, and number() reads 0 for "Score 125"
did.clear()
import time, numpy as np; H = N(U=N(IsWindowEnabled=lambda h: not did), front=lambda h: None, listen=lambda: None, camera=lambda: None, is_front=lambda h: True, DOWN={}, EYE=[None, 9, 0, False], frame=lambda h: (0, 0, 800, 600)); w = world(P=N(Fail=Fail), H=H, E=N(Eyes=Fail), person=lambda: None, due={}, reel=N(saw=lambda *a: None), read_={}, shot=lambda w, n: np.zeros((300, 400, 3), np.uint8))
def gone(): raise Fail('another window came to the front')
H.DOWN = {'left': 1}; H.steady = gone
check('a window that pushes itself in front is sent back, and the program goes on', w.frame(page, None)[0] is not None); did.append('a box of its own')
try: w.frame(page, None); how = ''
except Exception as e: how = type(e).__name__
check('a box of its own that wants an answer is told, and does not end the job', how == 'Wrong', how); did.clear(); w.P.piece = lambda *a: None; w.P.words = lambda *a: [dict(name='Score 125')]; w.number(page, (0, 0, 90, 20)); time.sleep(.1); check('the number behind a word with an o in it', w.number(page, (0, 0, 90, 20)) == 125, str(w.read_))
H.DOWN = {}; check('a quick program goes on without the camera', w.frame(page, None)[0] is not None)

# A window that has only just come up has no size yet: its picture was empty, that broke the step off, and the path behind the shortcut that had called the window up was never typed (GNOME 50)
def take8(x, y, b, h, after=None, secs=0, level=0):
    if b < 1 or h < 1: raise ValueError("box can't be empty")
    return bytes(4 * (b >> level) * (h >> level)), 0
def eye8(box, drawn=None): return world(P=N(Fail=Fail, look=lambda r: drawn or gone()), H=N(**(H.__dict__ | dict(camera=lambda: N(screen=lambda x, y: N(at=(0, 0, 800, 600)), take=take8), frame=lambda h: box))), E=N(Eyes=Fail, clear=lambda *a: True), person=lambda: None, due={}, reel=N(saw=lambda *a: None))
from PIL import Image; new8, beyond8 = (T.Window('w-1', 'Save a File', 'files', 'window', box) for box in ((30, 40, 0, 0), (900, 40, 200, 100)))
check('a window without a size gives no picture and breaks nothing off', eye8((30, 40, 0, 0)).shot(new8) is None and eye8((0, 0, 0, 0)).frame(page, None)[0] is None and eye8(page.box).shot(page, 2) is not None and eye8(page.box).frame(page, None)[0] is not None)
check('and one that lies beyond the edge draws itself', getattr(eye8(beyond8.box, Image.new('RGB', (200, 100))).shot(beyond8), 'shape', None) == (50, 100, 3))

# 13. A new window of the program in which the agent sits is never seen
did.clear()
rows = [dict(id=i, hwnd=int(i[2:]), pid=5, title=i, app_name='terminal.exe', bounds=dict(x=0, y=0, width=9, height=9)) for i in ('w-7', 'w-8')]; w = world(P=N(windows=lambda: rows, blocks=lambda w: False, short=lambda w: 'terminal'), H=N(U=N(GetWindow=lambda h, k: 0)), hosts={5}, before={'w-7'}, used=set())
check('a new window of the program in which the agent sits is seen, its own is not', [x.id for x in w.windows()] == ['w-8'], str([x.id for x in w.windows()]))

# 14. 45 s of standstill for every wrong step in a program that never rests
did.clear()
w = world(H=N(hung=lambda h: False, please_wait=lambda: False), load={'w-1': .8}, work={'w-1': time.perf_counter() - 9}); check('one that never rests, a film or a game, is not waited for', w.settled(page)); w.work['w-1'] = time.perf_counter() - 1; check('one that has only just begun is', not w.settled(page))

# 15. What the job forbids is started first, and in a Chinese sentence no name is ever found
w = world(P=N(start_apps=lambda: [dict(name=n, id=n + ('.chm' if 'Help' in n else '.exe')) for n in ('Mail', 'Notes', 'Disk Cleanup', 'Zipper Help', 'Zipper File Manager', 'Slicer 2.9.3', 'Paper Mill', 'Paper Cut')], windows=lambda: []))
for text, want in (("Clean up my desktop, but don't run Disk Cleanup.", None), ('Do not open Mail. Write the list in Notes.', 'Notes'), ('在Notes里写三行字', 'Notes'), ('Open Mail and look for Anna', 'Mail'), ('Open Notes2 for me', None), ('With Zipper pack the folder', 'Zipper File Manager'), ('Open a.stl in Slicer, please', 'Slicer 2.9.3'), ('Use Paper for it', None), ('open the paper mill', 'Paper Mill'), ('with a slicer', None)): check(f'what is opened at once: {text}', w.named(text) == want, str(w.named(text)))

# 16. The hand of the person: seen also when an order took longer than a second, and only what they have pressed may have moved the cursor
P = N(wanted=lambda: None); H = N(BY_HAND=[], let_go=lambda **k: None); H.by_hand = lambda secs=1: secs > 1.6 and sum(n for at, n in H.BY_HAND if time.monotonic() - at < secs) >= 80
w = world(P=P, H=H, heard=time.monotonic() - 4, paused=0.0, touched=0.0); H.BY_HAND = [(time.monotonic() - 2.5, 90)]; check('a push of the mouse two seconds ago, during a long order', w.person() and not w.touched); w.heard -= 4; H.BY_HAND = [(time.monotonic() - 2.5, 100)]; check('and a click moves the cursor', w.person() and w.touched > 0)

# 17. Text that no control tells is read off the picture at once, and one field is asked before the whole window
did.clear(); at = [None]; w = world(home='w-1', P=N(Fail=Fail, same_number=lambda a, b: False, reads=lambda *a: [1], told_by=lambda *a: True), H=N(is_front=lambda h: True), E=N(focused=lambda *a: at[0], text_of=lambda *a: 'tea'), nap=lambda s: did.append('nap'), changed=lambda *a: True, things=lambda w: did.append('all') or [])
check('a program that tells nothing of its text', w.typed(page, ['tea'], None) == '' and 'nap' not in did, str(did)); did.clear(); w.went_on = False; at[0] = dict(pid=9, ref_id='u1', role='textfield', states=[]); check('the field with the cursor tells it', w.typed(page, ['tea'], None) == '' and not did, str(did))

# 18. A page: links that lead elsewhere say so, a line in pieces is one text, and a password only goes to the site that the job names
did.clear()
def leaf(role, name, x, y, b, value=None): return dict(role=role, name=name, value=value, states=[], bounds=dict(x=x, y=y, width=b, height=18), available_actions=[], ref_id='u1', pid=9, hwnd=1)
nodes = [dict(leaf('document', 'Tools', 0, 0, 800, 'https://www.tools.example/x'), bounds=dict(x=0, y=0, width=800, height=600)), leaf('statictext', 'Thank you, ', 10, 40, 80), leaf('statictext', 'Mira', 90, 40, 30), leaf('statictext', '!', 120, 40, 6), leaf('statictext', 'Price', 400, 40, 40), leaf('link', 'Download now', 10, 80, 120, 'https://ads.elsewhere.test/get'), leaf('statictext', 'Download', 12, 81, 60), leaf('link', 'Manual', 10, 120, 60, 'https://docs.tools.example/m')]
w = world(P=N(Fail=Fail, tree=lambda r: nodes), E=N(Eyes=Fail, popups=lambda pid: [], hints=lambda pid: []), arrived=lambda r: None); got = w.things(page); check('a line in several pieces is one text, and words on a link are not told twice', [t.name for t in got] == ['Tools', 'Thank you, Mira!', 'Price', 'Download now', 'Manual'], str([t.name for t in got]))
k = T.Task('x', w, None); k.front = page; w.spoken = lambda w, x, y: (x, y); k.number(got, page); check('a link that leads to another website says so, one to the same does not', k.line(got[3]).endswith('-> ads.elsewhere.test') and '->' not in k.line(got[4]) and 'http' not in k.line(got[4]), k.line(got[3]) + k.line(got[4]))
w.want = lambda q, yes, no, *a: did.append(q); w.job = 'Sign in on tools.example as anna'; w.may_sign_in(page); check('a password for the site that the job names', did == [], str(did)); w.job = 'Look at my tools'; w.may_sign_in(page); w.job = 'Sign in on tolls.example'; w.may_sign_in(page); check('for any other one the person is asked', len(did) == 1, str(did))

# 20. A line for commands that closes on return: what was typed there cannot be read again, and what stands in the text behind it says nothing
doc2, line2 = dict(pid=9, hwnd=1, ref_id='u2', role='document', name='Text', states=['focused']), dict(pid=9, hwnd=1, ref_id='u1', role='textfield', name='Command', states=['focused'])
for what, then, want in (('has closed', doc2, True), ('is still there, with something else in it', line2, False), ('was a cell, and the next one has the cursor', dict(line2, role='cell', name='A2'), False)):
    at = [line2]; has = {'u1': '', 'u2': 'Dear Anna'}; w = world(P=N(Fail=Fail, same_number=lambda a, b: False, told_by=lambda *a: False, reads=lambda *a: [], hides=lambda *a: None), H=N(is_front=lambda h: True, focus=lambda: N(focus=1), cls=lambda h: 'x', SLOW=('no',)), E=N(Eyes=Fail, focused=lambda *a: at[0], text_of=lambda ref, *a: has[ref]), things=lambda w: [], nap=lambda s: time.sleep(.004), changed=lambda *a: True, signs=lambda h, t: None, keys=lambda ks: at.__setitem__(0, then), typed_='')
    w.type([('text', 'sort by date'), ('key', 'enter')]); said3 = w.typed(page, ['sort by date'], None); check(f'typed, then return, and the line {what}', (said3 == '') == want, said3)

for shell in (True, False):
    w = world(P=N(Fail=Fail, same_number=lambda a, b: False, told_by=lambda *a: False, reads=lambda *a: [], a_terminal=lambda r: shell), H=N(is_front=lambda h: True), E=N(Eyes=Fail, focused=lambda *a: None, text_of=lambda *a: None), things=lambda w: [], nap=lambda s: time.sleep(.004), changed=lambda *a: True, went_on='enter', legible={'w-1'}); t = time.perf_counter(); said3 = w.typed(page, ['clear; make all of it'], None)
    check(f'a command that clears the screen {"has arrived in a terminal" if shell else "is missed anywhere else"}', (said3 == '' and time.perf_counter() - t < .5) == shell, (said3, time.perf_counter() - t))

# 19. A counter that has come to its end: it had moved all the time, so nobody looked there any more
def count(w, level=2): p = np.full((150, 200, 3), 240, np.uint8); p[40:56, 40:120] = (at[0] * 40 % 200, 90, 60) if at[0] < 20 else (0, 200, 0); return p
w = world(pics={}, shot=count); marks = []
for i in range(40): at[0] = i; marks.append(w.mark(page))
check('what moves all the time is no news, and that it stands still at last is', marks[8] == marks[19] < marks[39] == marks[34], str(marks))
def page_(*boxes): p = np.full((150, 200, 3), 0, np.uint8); p[:7] = 60; p[2:5, 60:90] = 250; [p[y:y + 8, x:x + n].__setitem__((slice(None), slice(None, None, 2)), 250) for x, y, n in boxes]; return p   # a black page with a title above it, and lines of text
for what7, rows7, bare7 in (('nothing but the bars of a browser: the page is on its way', range(0, 30), True), ('a line of a page below them', range(0, 60), False)):
    pic7 = np.full((200, 300, 3), 250, np.uint8)
    for y7 in rows7:
        if y7 % 4 == 0: pic7[y7, 20:200] = 20
    check(what7, world(shot=lambda w, level=2: pic7).bare(N(id=1)) == bare7)
def turned(was, now): w = world(pics={}, shot=lambda w, level=2: now); w.mark(page); return w.another(page, was), w.another(page, was, True)
logo, presents, credits = page_((40, 60, 110)), page_((80, 64, 40)), page_((40, 20, 110), (40, 40, 110), (80, 90, 40))
check('a black page with another line of text on it is another screen, a black page alone is none yet, and one line less of three is none either', [turned(*x) for x in ((logo, presents), (logo, page_()), (credits, page_((40, 20, 110), (40, 40, 110))), (page_(), logo), (logo, logo), (np.full((150, 200, 3), 9, np.uint8), np.full((150, 200, 3), 200, np.uint8)))] == [(False, True), (False, False), (False, False), (False, True), (False, False), (True, True)], [turned(*x) for x in ((logo, presents), (logo, page_()), (credits, page_((40, 20, 110), (40, 40, 110))), (page_(), logo), (logo, logo))])
def wander(w, level=2): i = min(at[0], 16); x, y = 8 + i * 11 % 170, 16 + i * 8 % 110; p = np.full((150, 200, 3), 20, np.uint8); p[y:y + 8, x:x + 8] = (250, 30, 30); return p
def tick(w, level=2): p = np.full((150, 200, 3), 20, np.uint8); p[8:24, 8:40] = at[0] // 3 * 60 % 240; return p
def life(shot):
    w = world(pics={}, shot=shot); out = []
    for i in range(40): at[0] = i; w.mark(page); out.append(w.moves(page))
    return out
a, b = life(wander), life(tick); check('a figure that wanders is life, here and there and never long in one place, and for a moment after it has stopped too. A clock is none', not a[1] and a[8] and a[16] and a[20] and not a[39] and not any(b), f'{a} {b}')

# 19. A word in a longer line is pressed where it stands, and not in the middle of the line. Pieces of a page that stand close together, and a line that was read off the picture
did.clear(); nodes = [leaf('statictext', 'Reply', 100, 300, 34), leaf('statictext', 'Share', 146, 300, 36), leaf('statictext', 'Report', 194, 300, 40)]
w = world(P=N(Fail=Fail, tree=lambda r: nodes, reads=lambda r, want=None: [dict(name='文件 编辑 查看', box=(20, 40, 140, 58), bits=[('文件', 20, 40, 34, 18), ('编辑', 62, 40, 34, 18), ('查看', 106, 40, 34, 18)])]), H=N(front=lambda h: h, click=lambda h, x, y, *a: did.append((x, y))), E=N(Eyes=Fail, popups=lambda pid: [], hints=lambda pid: [], PRESSED=['']))
k = T.Task('x', w, None); k.front = page; there = w.things(page, True)
for name in ('Reply', 'Report', '文件'): x = k.one(O.Target(name), (), there); w.click(x, 'click'); did[-1] += x.name,
check('the word that is meant is pressed, and asked about by its own name', did == [(117, 309, 'Reply'), (214, 309, 'Report'), (37, 49, '文件')], str(did))

# 20. A password goes without a question only to the site that the job names, not to every one that has the ending of the same country
w = world(P=N(Fail=Fail)); did.clear(); w.want = lambda q, yes, no, *a: did.append(w.pages['w-1'])
for host, text in (('login.other.co.uk', 'Sign in on bank.co.uk as anna'), ('other.com.cn', 'Sign in on https://bank.com.cn/login'), ('bank.example', 'Sign in on mybank.example'), ('login.bank.co.uk', 'Sign in on bank.co.uk as anna'), ('accounts.tools.example', 'Sign in on https://mail.tools.example/'), ('192.168.1.1', 'Sign in on http://192.168.1.1/ as admin')): w.pages = {'w-1': host}; w.job = text; w.may_sign_in(page)
check('the person is asked about any other site', did == ['login.other.co.uk', 'other.com.cn', 'bank.example'], str(did))

# The wheel at a place that the model names in its picture turned at that place of the screen, wherever the window was
did.clear(); w = world(P=N(Fail=Fail), E=N(Eyes=Fail), H=N(wheel=lambda h, x, y, n, side: did.append((x, y, n)))); w.home_ = lambda: T.Window('w-1', 'Page', 'x', box=(1000, 200, 2800, 2000)); o = O.read('scroll down 5 in 412,300 => ?'); w.scroll(T.Thing('place', box=(*o.on.at, 1, 1)), o.text, o.amount); w.scroll(T.Thing('list', box=(1100, 300, 200, 400)), 'up', 0); check('the wheel turns where the model has said', did == [(1825, 801, -5), (1200, 500, 5)], did)

# A program that tells nothing: once a typed line could be read in its picture, one that cannot be read has not arrived
path9 = "f = open(r'C:\\Temp\\folder\\of-mine\\squares.txt', 'w')"
for before, text9, want in ((set(), 'total = 5', True), ({'w-1'}, 'total = 5', False), ({'w-1'}, path9, True), ({'w-1'}, 'https://example.com/a/long/way/to/go?and=back', True), ({'w-1'}, 'see https://example.com/a/long/way/to/go for all the rest of it', False)): w = world(P=N(Fail=Fail, same_number=lambda a, b: False, told_by=lambda *a: False, reads=lambda *a: [], again_read=lambda *a: []), H=N(is_front=lambda h: True), E=N(focused=lambda *a: None, text_of=lambda *a: None), nap=lambda s: time.sleep(.004), changed=lambda *a: True, things=lambda w: [], legible=before, went_on='enter'); check(f'{text9[:30]!r} typed into a program that tells nothing, where a line could {"" if before else "not "}be read before', (w.typed(page, [text9], None) == '') == want)

# What was typed is looked for in the picture: in several lines, and a line of signs and paths although some of them were read as others. But not when it came out garbled
line9 = 'total = sum(n * n for n in range(1, 11))'; w = world(P=N(Fail=Fail, told_by=lambda *a: False, reads=lambda r, t: [dict(name=x) for x in seen9], again_read=lambda r, t: []))
for seen9, text9, want in ((['total = sum (n n', 'for', 'n in range (i, II))'], line9, True), (['Why the sea rises', 'and falls'], 'Why the sea rises and falls', True), (['Tea is aade tttttthe vvvves ff one plant.'], 'Tea is made from the leaves of one plant.', False), (['total = 5'], line9, False), (['something else'], 'tea', False), (['See', 'for the rest of the trip'], 'See https://example.com/a/long/way/to/go for the rest of the trip', True), (['海水为什么会涨落', '因为月亮的引力'], '海水为什么会涨落因为月亮的引力', True), (['海水为什么会', '太阳和风'], '海水为什么会涨落因为月亮的引力', False)): check(f'{text9[:24]!r} {"stands" if want else "does not stand"} in {seen9[0][:30]!r}', w.painted({}, [text9]) == want)

# A table, a dialog: there is no document in them, and whoever wanted to read them waited five seconds for one
for calm9, least9, most9 in ((True, 0, 1.3), (False, 4.5, 6)):
    w = world(P=N(Fail=Fail, unit=lambda r: 1), E=N(kind=lambda *a, **k: [], Eyes=Fail), nap=time.sleep, settled=lambda w: calm9, things=lambda w: [T.Thing('cell', 'A1', '5', None, True, False, (0, 0, 9, 9), None, False, 0, False), T.Thing('text', 'Sum', None, None, True, False, (0, 9, 9, 9), None, False, 0, False)])
    at9 = time.perf_counter(); got9 = w.text(page); took9 = time.perf_counter() - at9; check(f'a window without a document that is {"at rest" if calm9 else "at work"} is read after {took9:.1f} s', got9 == 'A1 = 5\nSum' and least9 <= took9 <= most9, (got9, took9))

# Newer programs go on working for a third of a second after they were read. That counted as work of their own, so they were read again, and what did not come was called missing after five seconds and not after one
for busy9 in (False, True):
    born9 = read9 = time.perf_counter(); saw9 = []
    w = world(P=N(Fail=Fail, tree=lambda r: [], nap=time.sleep), E=N(popups=lambda pid: [], hints=lambda pid: [], Eyes=Fail), H=N(worked=lambda p: time.perf_counter() - born9 if busy9 else min(time.perf_counter() - read9, .35), hung=lambda h: False, please_wait=lambda: False), naps={}, family=lambda pid: (9,), person=lambda: None); w.seen = w.raw['w-1']
    w.things(page); read9 = time.perf_counter()
    while time.perf_counter() - read9 < .9: w.nap(.03); saw9.append(w.settled(page))
    check(f'a program that {"is at work" if busy9 else "only works because it was read"} is {"seen to be, a moment after it was read" if busy9 else "at rest"}', (not saw9[-1]) if busy9 else all(saw9), saw9)

# A large document needs a second to look for one name, and was asked anew all the time: nothing else could be done meanwhile, not even look at the picture in which it stood long ago
for slow9 in (.15, .001):
    asked9 = []; w = world(P=N(Fail=Fail), E=N(popups=lambda pid: [], hints=lambda pid: [], find=lambda h, n, secs: (asked9.append(n), time.sleep(slow9), [])[2], Eyes=Fail)); t9 = time.perf_counter(); w.quick(page, 'Saved'); t9 = time.perf_counter() - t9; w.quick(page, 'Saved'); w.quick(page, 'Title'); one9 = len(asked9); time.sleep(5 * t9); w.quick(page, 'Saved')   # what it really took: a busy computer sleeps longer than it was told
    slow9 > .1 or check('a window that answers at once is no slow one', w.cost.get('w-1', 0) < .3, w.cost)
    check(f'a name that takes {slow9} s to look for is {"not asked for again at once" if slow9 > .1 else "asked for each time"}, another one is, and later it is again', (one9, len(asked9)) == ((2, 3) if slow9 > .1 else (3, 4)), (one9, len(asked9)))

# A label that is only painted, and a list without a name beside it: it was read twice in one place and could not be told apart, and a list beside a label could not be chosen from at all
for do9 in ('fill', 'pick'):
    w = world(P=N(Fail=Fail, by_sight=lambda app, text, field, at=None: did.append((text, field, at)), a_terminal=lambda r: False), E=N(Eyes=Fail), allowed=lambda *a: ''); did.clear(); getattr(w, do9)(T.Thing('text', 'Infill:', box=(100, 40, 60, 20), read=True), '30%'); check(f'{do9} with a label goes to what lies beside it, at its own place', did == [('30%', 'Infill:', (130, 50))], did)
w = world(P=N(Fail=Fail, by_sight=lambda *a, **k: did.append(a), a_terminal=lambda r: False), E=N(Eyes=Fail), allowed=lambda *a: 'the person said no'); did.clear()
try: w.pick(T.Thing('text', 'Camera', box=(100, 40, 60, 20), read=True), 'Allow'); no9 = ''
except T.Wrong as e: no9 = str(e)
check('and what the person has not allowed is not chosen there either', not did and 'no' in no9, (did, no9))

# A pane that unfolds by itself takes the keyboard out of the text that was clicked a moment before: what is typed then went into that pane
class Hands:   # 1 the window, 2 its page, 21 a piece of that page, 3 the pane, 9 another window
    hung = please_wait = staticmethod(lambda *a: False); U = N(IsWindowVisible=lambda h: True)
    def __init__(s, focus, bar, caret): s.f, s.bar, s.caret, s.given = focus, bar, caret, []
    def focus(s): return N(focus=s.f, caret=s.caret)
    def beam(s): return s.bar
    def belongs(s, a, b): return a == b or {a, b} == {2, 21}
    def root(s, h): return 9 if h == 9 else 1
    def give(s, h): s.given.append(h); s.f = h
    def worked(s, p): return 0
    def taken(s, h, most=0): s.waited = most; s.late and s.late()
    late = None
for clicked9, before9, caret9, after9, left9, beam9, want9, what9 in ((True, 21, 0, 3, 0, True, [21], 'goes back to the text that was clicked'), (True, 21, 0, 3, 0, False, [], 'stays where it is when no text was clicked'), (True, 21, 0, 2, 0, True, [], 'stays when it is still there'), (True, 21, 0, 9, 0, True, [], 'is not taken from another window'),
        (True, 3, 0, 3, 0, True, [], 'is not given to what never had it'), (False, 2, 2, 3, 2, True, [2], 'goes back after a key that stays in the text, when its cursor was left behind'), (False, 2, 2, 3, 3, True, [], 'stays when the key has taken the cursor to the next field'), (False, 2, 0, 3, 0, True, [], 'stays when there was no text')):
    h9 = Hands(before9, beam9, caret9); w = world(P=N(nap=lambda s: None), H=h9, naps={}, family=lambda pid: (9,), person=lambda: None); w.seen = w.raw['w-1']; w.bar = [2, None, False, clicked9]; w.nap(.01); h9.f = after9; h9.caret = left9; w.back(w.raw['w-1']); check(f'the keyboard {what9}', h9.given == want9, h9.given)
h9 = Hands(1, False, 0); w = world(P=N(nap=lambda s: None), H=h9, naps={}, family=lambda pid: (9,), person=lambda: None); w.seen = w.raw['w-1']; w.bar = [2, None, False, True]; w.nap(.01)   # it was busy: the click has done nothing so far
h9.late = lambda: (setattr(h9, 'f', 3), setattr(h9, 'caret', 21)); w.back(w.raw['w-1']); check('a program that was busy is waited for, and gets the keyboard back into the text where it has put the cursor meanwhile', h9.given == [21] and h9.waited >= 2, (h9.given, h9.waited))
check('keys that stay in a text, and others', [bool(W.STAYS.fullmatch(k)) for k in ('enter', 'ctrl+enter', 'shift+home', 'ctrl+shift+end', 'backspace', 'tab', 'ctrl+f', 'f6', 'alt+down', 'ctrl+m')] == [True] * 5 + [False] * 5)

# How long a program has been at work without a pause: what it does because it was read does not count, and a reading in between does not make a new beginning of it
for busy9 in (False, True):
    t9 = time.perf_counter(); on9 = [busy9]; w = world(P=N(Fail=Fail, tree=lambda r: [], nap=time.sleep), E=N(popups=lambda pid: [], hints=lambda pid: [], Eyes=Fail), H=N(worked=lambda p: time.perf_counter() - t9 if on9[0] else 0, hung=lambda h: False, please_wait=lambda: False), naps={}, family=lambda pid: (9,), person=lambda: None); w.seen = w.raw['w-1']
    while time.perf_counter() - t9 < .5: w.nap(.03)
    w.things(page); t8 = time.perf_counter()
    while time.perf_counter() - t8 < .5: w.nap(.03)
    on9[0] = True; t9 = t9 if busy9 else time.perf_counter()
    for _ in range(7): w.nap(.03)
    check(f'a program that was {"at work before it was read is so since then" if busy9 else "at rest before it was read has only just begun"}', (w.labours(page) > .9) if busy9 else (w.labours(page) < time.perf_counter() - t9 + .2), w.labours(page))   # measured against the time that has really passed: a slow computer sleeps longer than it was told

# "Open .. in Microsoft Edge": the address was opened in the usual browser before the model had said a word, and the job was done there
class Registry:
    HKEY_LOCAL_MACHINE, HKEY_CURRENT_USER = 1, 2; all = {'Google Chrome': r'"C:\P\chrome.exe"', 'MSEDGE': r'"C:\P\msedge.exe" --x', 'Firefox-3080': r'C:\P\firefox.exe'}; called = {'MSEDGE': 'Microsoft Edge', 'Firefox-3080': 'Mozilla Firefox'}
    class OpenKey:
        def __init__(s, root, path): s.root = root
        def __enter__(s):
            if s.root == 2: raise OSError('nothing there')
            return s
        def __exit__(s, *a): return False
    QueryInfoKey = lambda k: (3, 0, 0); EnumKey = lambda k, i: list(Registry.all)[i]; QueryValue = lambda k, q: Registry.all[q.split('\\')[0]] if '\\' in q else Registry.called.get(q, q)
import os; was9 = sys.modules.get('winreg'); sys.modules['winreg'] = Registry; w = world()
for say9, want in (('Open http://a.example/ in Microsoft Edge and ask for a place', 'msedge.exe'), ('Use Firefox to look up on https://a.example how high it is', 'firefox.exe'), ('\u7528 Edge \u6253\u5f00 https://a.example', 'msedge.exe'), ('Look up on https://a.example how high it is', None), ('Do not use Chrome. Look it up on https://a.example', None), ('In Word write about the edge of the wood', None), ('Open the edge of the picture', None)): os.name == 'nt' and check(f'the browser that is wanted: {say9[:44]}', (g9 := w.browser(say9)) == (want and 'C:\\P\\' + want), g9)
if os.name != 'nt':   # there the menu of programs tells which ones are browsers
    menu9 = [dict(name=n, id=n) for n in ('Firefox Web Browser', 'Google Chrome', 'Chrome Remote', 'Files', 'Firefox ESR')]; w.P, w.H = N(start_apps=lambda: menu9), N(S=N(browses=lambda i: i in ('Firefox Web Browser', 'Google Chrome', 'Firefox ESR')))
    for say9, want in (('Open http://a.example/ in Google Chrome and ask', 'Google Chrome'), ('Use firefox to look up how high it is', 'Firefox Web Browser'), ('Look it up in Chrome', 'Google Chrome'), ('A frame in chrome colours', None), ('Do not use Chrome. Look it up on https://a.example', None), ('Open Files and count them', None), ('\u7528 Chrome \u6253\u5f00 https://a.example', 'Google Chrome')): check(f'the browser that is wanted: {say9[:44]}', (g9 := w.browser(say9)) == want, g9)
sys.modules['winreg'] = was9; [did.clear(), setattr(w, 'P', N(PLAYING=[0], OPENED={}, within=lambda a: None, windows=lambda: [], started=lambda a, had: did.append(a)))]; w.used = set()
for go9 in (None, 'C:\\P\\msedge.exe'): w.go = go9; w.open('https://a.example/')
w.open('firefox https://a.example/b')
was9 = did[:]; did.clear(); w.P = N(Fail=Fail, PLAYING=[0], OPENED={}, opened=lambda a: did.append(a)); w.E = N(Eyes=Fail); room9 = str(pathlib.Path(__file__).resolve().parent); file9, gone9 = ('C:\\tmp\\a b.png', 'C:\\no\\such\\letter.txt') if os.name == 'nt' else ('/tmp/a b.png', '/no/such/letter.txt'); [w.open(x) for x in (f'gimp "{file9}"', 'Some Program C:\\x\\b.png', 'Firefox', room9)]
check('a program and its file in one order', did == [['gimp', file9], ['Some Program', 'C:\\x\\b.png'], ['Firefox'], [room9]], did); how9 = ''
try: w.open(gone9)
except T.Wrong as e: how9 = str(e)
check('a file that is not there is said to be missing, and not looked for among the programs', how9 == f'there is no file or folder {gone9}', how9); did.clear(); name9 = os.name
try: os.name = 'nt'; w.open(line9 := 'cmd /c del C:\\Users\\x\\a.txt')
finally: os.name = name9
check('on Windows a word of command that begins with a slash is no file', did == [[line9]], did); did[:] = was9
check('and every address of the job is opened in it', did == [['https://a.example/'], ['C:\\P\\msedge.exe', 'https://a.example/'], ['firefox', 'https://a.example/b']], did)

# fill for a list, as a person says it as well: nothing can be typed there, and three seconds went by until that was clear
for bar9, want in ((True, 'typed'), (False, 'picked')):
    w = world(P=N(Fail=Fail, a_terminal=lambda r: False, fill_=lambda *a: did.append('typed')), E=N(Eyes=Fail, inside=lambda r: []), H=N(front=lambda h: h, go=lambda *a: None, beam=lambda: bar9)); w.pick = lambda x, text: did.append('picked'); w.mid = lambda x: (5, 5); did.clear()
    w.fill(T.Thing('list', 'Day', 'Choose', box=(0, 0, 80, 20), ref=dict(role='combobox', ref_id=1, name='Day')), 'Friday'); check(f'fill for {"a line with proposals writes into it" if bar9 else "a list chooses from it"}', did == [want], did)

# open takes what the window for running something takes: a whole command line. Without that the model typed it into the address bar of a folder window, and a job of twelve seconds took thirty-eight
def opens8(what, job='', programs=('rundll32', 'cmd', 'env', 'notes')):
    did.clear(); asked8 = []; name8 = lambda t: os.path.basename(t).lower().removesuffix('.exe')
    def opened8(a): did.append(list(a)); (name8(a[0]) in programs) or (_ for _ in ()).throw(Fail(f'no program called "{a[0]}" here. Names that come near: none'))
    w = world(job=job, used=set(), go='', P=N(Fail=Fail, PLAYING=[False], OPENED={}, opened=opened8, clean=str.lower, SENT=[False], on_disk=lambda q: q in programs), E=N(Eyes=Fail), H=N(parts=lambda l: l.split(' ')))
    w.want = lambda q, yes, instead, w=None: (asked8.append(q), (_ for _ in ()).throw(T.Wrong(instead)))
    try: w.open(what); return did[1:], asked8
    except T.Wrong as e: return str(e), asked8
import os; got8 = opens8('rundll32.exe sysdm.cpl,EditEnvironmentVariables'); check('open takes a whole command line', got8 == ([['rundll32.exe', 'sysdm.cpl,EditEnvironmentVariables']], []), got8); got8 = opens8('Remove old things'); check('words that begin with no program are none, and nobody is asked', 'no program called "Remove old things"' in got8[0] and not got8[1], got8)
got8 = opens8('cmd /c del C:\\Users\\x\\a.txt' if os.name == 'nt' else 'env rm /home/x/a.txt'); check('one that deletes something is asked about, as in a terminal', got8[1] and re.search('del |rm ', got8[1][0]) and 'not started' in got8[0], got8); got8 = opens8('notes'); check('and a program is just opened', got8 == ([], []), got8)
import tempfile; room8 = tempfile.mkdtemp(); lines8 = os.path.join(room8, 'x.pl'); open(lines8, 'w').close(); got8 = opens8(f'perl -w {lines8}', programs=('perl',)); check('a file that the program carries out is asked about, whatever its ending', got8[1] and 'x.pl' in got8[1][0], got8); os.remove(lines8); os.rmdir(room8)

import pc_asks, pc_view; own9 = lambda c: {n for n in vars(c) if callable(getattr(c, n)) and not n.startswith('__')}; both9 = own9(W.World) & own9(pc_asks.Asks); check('nothing in the screen hides one of the questions', not both9, both9)
both9 = (own9(W.World) - {'stand'} | own9(pc_asks.Asks)) & own9(pc_view.Views); check('nor what a small program needs for turning a view', not both9, both9)   # STAND: there it is only told what the screen has to bring along

# A badge of another program, always on top of everything, came up after an order and was taken for the window that this order had called up: the work went on in it
def shown9(*rows): return [dict(id=i, hwnd=h, pid=p, title=t, bounds=dict(x=0, y=0, width=9, height=9)) for i, h, p, t in rows]
w = world(P=N(windows=lambda: shown9(('w-7', 7, 70, 'Badge'), ('w-1', 1, 9, 'Letter'), ('w-2', 2, 9, 'Styles'))), H=N(floats=lambda h: h in (7, 2))); w.used, w.before, w.home = set(), set(), 'w-1'; w.host = lambda: (); w.window = lambda r: T.Window(r['id'], r['title'], 'x', 'window')
check('what never takes the keyboard and belongs to another program is a mere note, behind all windows', [(v.title, v.kind) for v in w.windows()] == [('Letter', 'window'), ('Styles', 'window'), ('Badge', 'note')] and w.seen['id'] == 'w-1', [(v.title, v.kind) for v in w.windows()])
w.used.add('w-7'); check('unless the job has opened it', [v.kind for v in w.windows()][0] == 'window')

w = world(P=N(Fail=Fail, told_by=lambda seen, t: t in [x['name'] for x in seen], reads=lambda r, t: [dict(name='Kind')], again_read=lambda r, t: [dict(name='Kind'), dict(name='Height')])); check('a small word that a first look has missed is looked for a second time', w.painted({}, ['Height']) and not w.painted({}, ['Weight']))

# Two texts with a tab between them: the second one is told by the field with the cursor, the first one stands in the picture. Together they were not found in either
for first9, want in (('Birch', True), ('Beech', False)):
    w = world(P=N(Fail=Fail, same_number=lambda a, b: False, told_by=lambda seen, t: t in [x['name'] for x in seen], reads=lambda r, t: [dict(name='Birch'), dict(name='l8|')]), H=N(is_front=lambda h: True), E=N(focused=lambda *a: dict(pid=9, ref_id=1, role='cell', name='Height Row 2'), text_of=lambda *a: '18'), nap=lambda s: time.sleep(.004), changed=lambda *a: True, things=lambda w: [])
    check(f'two texts, one told and one painted: {first9} {"is" if want else "is not"} there', (w.typed(page, [first9, '18'], None) == '') == want)

# In Chinese the sentence goes on behind an address without a blank, and all of it was opened as one
for say9, want in (('用 Edge 打开 https://zh.wikipedia.org，查一下有多高（米）', 'https://zh.wikipedia.org'), ('打开https://a.example/x?y=1查一下', 'https://a.example/x?y=1查一下'), ('打开https://a.example查一下', 'https://a.example'), ('看 https://zh.wikipedia.org/wiki/珠穆朗玛峰。', 'https://zh.wikipedia.org/wiki/珠穆朗玛峰'), ('Open https://a.example/b.html, then stop.', 'https://a.example/b.html'), ('On http://127.0.0.1:8080/ add two', 'http://127.0.0.1:8080/')): w = world(P=N(start_apps=lambda: [], windows=lambda: [])); check(f'the address in {say9[:40]}', (g9 := w.named(say9)) == want, g9)
check('and the files', [T.FILES.findall(x) for x in (r'存为 C:\Temp\清单.txt，然后关掉', r'把数字写进C:\Temp\a.xlsx里', r'save it as C:\Temp\my list.txt, then close it')] == [[r'C:\Temp\清单.txt'], [r'C:\Temp\a.xlsx'], [r'C:\Temp\my list.txt']])
w = world(P=N(Fail=Fail, same_number=lambda a, b: False, told_by=lambda *a: False, reads=lambda *a: []), H=N(is_front=lambda h: True), E=N(focused=lambda *a: dict(pid=9, ref_id=1, role='textfield', name='Address'), text_of=lambda *a: 'zh.example/%E7%8F%A0'), nap=lambda s: time.sleep(.004), changed=lambda *a: True, things=lambda w: [], went_on='enter'); w.put = ('textfield', 'Address')
check('an address that the line shows in another way has arrived, a word that is not there has not', w.typed(page, ['https://zh.example/珠'], None) == '' and w.typed(page, ['tea'], None) != '')

# "if it is too low: press" is true in many pictures in a row. The key went down in the first of them and never up again: of a whole row of flaps, steps or shots the game saw one
down7 = []; H = N(U=N(IsWindowEnabled=lambda h: True), front=lambda h: None, listen=lambda: None, camera=lambda: None, is_front=lambda h: True, steady=lambda *a: None, DOWN={}, EYE=[None, 9, 0, False])
H.hold_down = lambda h, *ks: [(H.DOWN.__setitem__(k, 1), down7.append(k)) for k in ks if k not in H.DOWN]; H.let_go = lambda *ks, of=None: [H.DOWN.pop(k, None) for k in ks or list(H.DOWN)]
w = world(P=N(Fail=Fail), H=H, E=N(Eyes=Fail), person=lambda: None, due={}, play={}, reel=N(saw=lambda *a: None, did=lambda k: None), shot=lambda w, n: np.zeros((300, 400, 3), np.uint8)); eyes7 = N(blobs=None, moving=None, at=None)
for nap7 in (.012, .04):   # also where the pictures come slowly it is up in one of them before it goes down again
    up7 = 0; H.DOWN.clear(); w.due.clear(); down7.clear()
    for _ in range(round(.6 / nap7)): w.frame(page, None); w.words(page, eyes7, print)['press']('up'); up7 += not H.DOWN; time.sleep(nap7)
    check(f'a key that a small program presses in every picture goes up in between, and is pressed again: a picture every {nap7} s', len(down7) >= 3 and up7 >= len(down7) - 1, f'{len(down7)} times down in {round(.6 / nap7)} pictures, in {up7} of them up')
def pictures7(n): [(time.sleep(.012), w.frame(page, None)) for _ in range(n)]
H.DOWN.clear(); w.due.clear(); k7 = w.words(page, eyes7, print); k7['press']('up', float('nan')); pictures7(1); check('a time that is no number holds no key down', not H.DOWN, H.DOWN)
pictures7(5); k7['press']('up', 3); k7['free']('up'); k7['press']('up'); check('a key that was let go before its time stays up for a picture', not H.DOWN, H.DOWN); pictures7(5); k7['press']('up'); check('and can be pressed again then', list(H.DOWN) == ['up'], (H.DOWN, w.due))
pictures7(9); k7['press']('up', 3); k7['free'](); pictures7(5); k7['press']('up'); check('also when all of them were let go', list(H.DOWN) == ['up'], (H.DOWN, w.due))
pictures7(9); k7['press']('up', 3); hand7 = [True, False]; H.by_hand = lambda s: hand7.pop(0); H.BY_HAND = []; w.heard, w.paused = time.monotonic(), 0.0; w.P.wanted = lambda: None; W.World.person(w); check('and when the person had the mouse in between', not H.DOWN and not w.due, (H.DOWN, w.due))
said7 = []; k7 = w.words(page, N(blobs=None, moving=None, at=None), said7.append); H.DOWN.clear(); k7['hold']('up'); k7['hold']('alt'); k7['press']('alt'); check('a key that would leave the window is left out and told once, and the program goes on', list(H.DOWN) == ['up'] and len(said7) == 1 and said7[0].startswith('alt was left out'), (H.DOWN, said7))

# Left and then right, tried one after the other, bring a figure back to where it was, and in between something red falls by itself: what looks before and after finds nothing that has changed
def tried7(obeys):
    import pc_live as V; w = world(reel=V.Film(), scale=lambda w: 1); at, x, y = time.perf_counter() - 4, 300, 0
    for k, secs in ((None, .5), ('left', .3), (None, .3), ('right', .3), (None, .3), ('a', .3), (None, .2)):
        if k: w.tries += ((k, at, at + secs),)
        for _ in range(round(secs * 20)): x += {'left': -10, 'right': 10}.get(k, 0) * obeys; y = (y + 8) % 300; q = np.full((400, 600, 3), 30, np.uint8); q[340:370, x - 30:x + 30] = 240, 200, 20; q[y:y + 20, 100:120] = 220, 40, 40; w.reel.saw(q, at); at += .05
    return [w.obeys(N(box=(0, 0, 600, 400))) for _ in range(2)]
said7 = tried7(1); check('what goes where the keys point is told with its place, and once', re.fullmatch(r'What goes where the keys point: \(2\d\d, \d+, \d+\), \d+ x \d+, now at (29|30)\d,35\d\. left: [56]\d to the left, right: [56]\d to the right\. It did not move with: a\.', said7[0]) and said7[1] == '', said7)
check('.. and nothing is told when nothing does, whatever moves by itself', tried7(0) == ['', ''], tried7(0))

# A field for a password that tells no name, with the word beside it: what goes in there by that word was typed on any website, and nobody was asked
for name8, field8 in (('a field of that name', T.Thing('field', 'Password', '', secret=True, ref=dict(role='textfield', name='Password', ref_id='u1'))), ('the word beside a field without a name', T.Thing('text', 'Password:', box=(100, 40, 60, 20)))):
    did.clear(); w = world(P=N(Fail=Fail, by_sight=lambda app, text, field, at=None: did.append('typed'), fill_=lambda *a: did.append('typed'), a_terminal=lambda r: False), E=N(Eyes=Fail), pages={'w-1': 'tolls.example'}, job='Sign in on tools.example as anna', things=lambda w: []); w.want = lambda q, yes, no, *a: did.append('asked')
    w.fill(field8, 'blue-7'); check(f'a password on a website that the job does not name is asked about: {name8}', did == ['asked', 'typed'], did)

# The click into a text was remembered too long: the keyboard was taken back to it although the next order had filled another field (its tab and its return went into the first one), or although a full field had handed the cursor on to the next one by itself
class Form(Hands):   # 2, 3, 4 are fields, each a window of its own as in every classic form, 5 is a pane. FULL: so many signs fill a field. LEFT: the program leaves its cursor standing there
    SLOW = ('no',); front = lambda s, h: h; listen = lambda s: None; settle = lambda s, *a: None; pointer = lambda s: (5, 5); child = lambda s, x, y: s.f; cls = lambda s, h: 'pane' if h == 5 else 'edit'
    def __init__(s, full=99, left=0): super().__init__(2, True, 2); s.has = {i: '' for i in (2, 3, 4, 5)}; s.full, s.left = full, left
    def focus(s): return N(focus=s.f, caret=s.left or s.f)
    def signs(s, h, text, gap=0):
        for ch in text: s.has[s.f] += ch; s.f += len(s.has[s.f]) == s.full
    def press(s, h, k, mine=False): s.f += k == 'tab'; s.has[s.f] += '' if k == 'tab' else f'<{k}>'; return True
at9 = lambda i: T.Thing('field', f'F{i}', box=(10, 30 * i, 90, 20), ref=dict(role='textfield', name=f'F{i}', ref_id=f'u{i}', at=i))
def fill9(w): w.type([('text', 'Anna')]); w.nap(.01); w.fill(at9(3), 'Berlin'); w.keys(['tab']); w.type([('text', '10115')])
def size9(w): w.keys(['shift+end']); w.nap(.01); w.fill(at9(3), '24'); w.keys(['enter'])
def five9(w): [(w.type([('text', t)]), w.nap(.01)) for t in ('ABCDE', 'FGHIJ', 'KLM')]
def pane9(w): w.type([('text', 'one ')]); w.nap(.01); w.H.f = 5; w.type([('text', 'two')])
for what9, do9, h9, want9 in (('goes on from the field that was filled last', fill9, Form(), ('Anna', 'Berlin', '10115', '')), ('stays with the size that was filled, and return does not replace the line that was marked before', size9, Form(left=2), ('<shift+end>', '24<return>', '', '')), ('goes on where a full field has handed it to', five9, Form(5), ('ABCDE', 'FGHIJ', 'KLM', '')), ('still comes back from a pane that has unfolded by itself', pane9, Form(), ('one two', '', '', ''))):
    def filled9(r, n, text, *a, h=h9): h.has[n['at']] = text; h.f = n['at']   # as pc fills a field: the cursor belongs where the text went, so that return and tab go on from there
    w = world(P=N(Fail=Fail, nap=lambda s: None, fill_=filled9, own_press=lambda how, r, n, more, h=h9: setattr(h, 'f', n['at']), a_terminal=lambda r: False, latin_off=lambda: None, hides=lambda *a: None), H=h9, E=N(Eyes=Fail, focused=lambda *a: None, PRESSED=['']), naps={}, family=lambda pid: (9,), person=lambda: None, sure=lambda *a: None, typed_=''); w.seen = w.raw['w-1']
    w.click(at9(2), 'click'); w.nap(.01); do9(w); check(f'the keyboard {what9}', tuple(h9.has.values()) == want9, h9.has)

# A field that looks a sign up only when it comes to it, in a program that is stuck now and then for half a second: whatever was sent meanwhile all became the last sign. "the leaves of one" stood there as "eee eeeaves ff nne"
class Stuck:
    SLOW = ('richedit',); U = N(IsWindow=lambda h: True)
    def __init__(s, kind): s.kind, s.text, s.queue, s.last, s.began = kind, '', 0, '', time.perf_counter()
    def stuck(s): return (time.perf_counter() - s.began) % .6 > .02
    def work(s):   # it comes to what lies in its queue
        while s.queue and not s.stuck(): s.text += s.last; s.queue -= 1
    def signs(s, h, text, gap=0):
        for ch in text: s.work(); s.last = ch; s.queue += 1; time.sleep(gap)
    def ask(s, h, m, ms=200):
        end = time.perf_counter() + ms / 1000
        while s.stuck():
            if time.perf_counter() > end: return None
            time.sleep(.002)
        if m == 0xB0: s.asked = getattr(s, 'asked', 0) + 1; s.asked % 3 or s.work(); return len(s.text)   # a question is answered before what lies in the queue
        s.work(); return 0
    def taken(s, h, most=.3):
        n = 0; stop = time.perf_counter() + most
        while n < 4 and time.perf_counter() < stop: n += s.ask(h, 0, 100) is not None
    def front(s, h): return h
    def focus(s): return N(focus=5)
    def root(s, h): return 1
    def cls(s, h): return s.kind
    def press(s, h, k): s.text = s.text[:-1]
    def settle(s, *a): time.sleep(.01)
for kind9 in ('RichEditD2DPT', 'RichPane'):
    H9 = Stuck(kind9); H9.SLOW = ('richeditd2dpt', 'richpane'); w = world(P=N(Fail=Fail), H=H9, E=N(focused=lambda *a: dict(role='textfield'))); w.signs(1, 'the leaves of one plant'); time.sleep(.55); H9.work(); check(f'a sign that is typed stays that sign in a program that is stuck now and then: {kind9}', H9.text == 'the leaves of one plant', H9.text)

# In a classic window each field is a window of its own (2: a text, 3: a field). The keys behind a field that was filled went back into the text that had been clicked before it
class Fields(Hands):
    SLOW = ('no',); BY_HAND = []; pointer = lambda s: (9, 9); child = lambda s, x, y: 2; listen = settle = let_go = lambda s, *a, **k: None; front = lambda s, h: h; is_front = lambda s, h: True; cls = lambda s, h: 'edit'; press = lambda s, h, k, mine=False: (s.got.append((s.f, k)), True)[1]
    def __init__(s): super().__init__(1, True, 0); s.got = []
    def into(s, h): s.f = s.caret = h
    def pull(s, *a): s.into(3)
    def signs(s, h, t, gap=0): s.got.append((s.f, t)); t == '120' and s.BY_HAND.append((time.monotonic(), 100))   # and in the middle of a table the person clicks
    def by_hand(s, secs=1): return sum(n for at, n in s.BY_HAND if time.monotonic() - at < secs) >= 80
def fields(**k):
    h = Fields(); w = world(P=N(Fail=Fail, nap=lambda s: None, wanted=lambda: None, fill_=lambda *a: h.into(3), chosen=lambda *a: h.into(3), own_press=lambda *a: h.into(2), a_terminal=lambda r: False, latin_off=lambda: None, hides=lambda *a: None), H=h, E=N(Eyes=Fail, focused=lambda *a: None, PRESSED=[''], inside=lambda r: [], now=lambda r: None), naps={}, family=lambda pid: (9,), touched=0.0, paused=0.0, heard=time.monotonic(), sure=lambda *a: None, allowed=lambda *a: '', scale=lambda w: 1, **k); w.seen = w.raw['w-1']; return h, w
for do9 in ('fill', 'pick', 'drag'):
    h9, w = fields(person=lambda: None); x9 = T.Thing('list' if do9 == 'pick' else 'field', 'Search', box=(500, 20, 200, 24), ref=dict(role='combobox' if do9 == 'pick' else 'textfield', ref_id='u2', states=[])); w.click(T.Thing('document', 'Text', box=(50, 50, 300, 300), ref=dict(role='document', ref_id='u1')), 'click'); w.nap(.01)
    w.drag([T.Thing('place', box=(500, 20, 1, 1)), T.Thing('place', box=(600, 20, 1, 1))]) if do9 == 'drag' else getattr(w, do9)(x9, 'tea'); w.nap(.01); w.keys(['enter']); check(f'the key behind {do9} goes to where that was done, and not back into the text that was clicked before', h9.got == [(3, 'return')], (h9.got, h9.given))
h9, w = fields()
try: w.type(O.read('type "Month" tab "Sales" enter "Jan" tab "120" enter "Feb" tab "130" enter').keys); how9 = 'typed to the end'
except T.Wrong as e: how9 = str(e)
check('the person clicks elsewhere in the middle of a table: the rest of it is not typed there', h9.got[-1][1] == '120' and 'the person has used mouse' in how9, (how9, h9.got))

# What was written into another window before, without a return key behind it, was taken for the beginning of a command, and the person was asked about it
asked9 = []; two9 = {f'w-{i}': dict(id=f'w-{i}', hwnd=i, pid=i, title=t, app_name='x.exe', bounds=dict(x=0, y=0, width=800, height=600)) for i, t in ((1, 'Notes'), (2, 'Terminal'))}
w = world(raw=two9, P=N(Fail=Fail, hides=lambda *a: None, latin_off=lambda: None, came_up=lambda r: False, SENT=[False], CLAIMED={}, OF={}, a_terminal=lambda r: r['id'] == 'w-2'), H=N(is_front=lambda h: True, focus=lambda: N(focus=1), cls=lambda h: 'x', SLOW=('no',), listen=lambda: None, settle=lambda *a: None, press=lambda *a: True, taken=lambda *a: None, belongs=lambda a, b: a == b, beam=lambda: False), E=N(Eyes=Fail, focused=lambda *a: None, PRESSED=['']), used=set(), signs=lambda h, t: None, person=lambda: None, touched=0.0, want=lambda q, *a: asked9.append(q)); w.home_ = lambda: T.Window(w.home, two9[w.home]['title'], 'x', box=(0, 0, 800, 600))
for id9, order9 in (('w-1', 'type "How to remove stains"'), ('w-2', 'type "dir" enter'), ('w-2', 'type "del x.txt" enter')): w.to_front(T.Window(id9)); w.type(O.read(order9).keys)
check('a command is what was typed in its own window', len(asked9) == 1 and asked9[0].endswith('\n\ndel x.txt'), asked9)

# A new window came up, and the cursor stayed in the one before it for a while: four lines of a program were typed there and carried out, and nobody noticed
for where9, want in (('Shell', 'typed, but it went into the window "Shell"'), ('untitled', '')):
    shows9 = {1: [], 2: []}; shows9[1 if where9 == 'Shell' else 2] = [dict(name='total = 5')]; look9 = {'w-1': 'as it was' if where9 != 'Shell' else 'another', 'w-2': 'another'}
    w = world(P=N(Fail=Fail, same_number=lambda a, b: False, told_by=lambda seen, t: t in [x['name'] for x in seen], reads=lambda r, t: shows9[r['hwnd']] if where9 == 'Shell' or r['hwnd'] == 1 else []), H=N(is_front=lambda h: True), E=N(focused=lambda *a: None, text_of=lambda *a: None), nap=lambda s: time.sleep(.004), things=lambda w: [], went_on='enter')
    w.raw['w-2'] = {**w.raw['w-1'], 'id': 'w-2', 'hwnd': 2, 'title': 'untitled'}; w.raw['w-1']['title'] = 'Shell'; w.home = 'w-2'; w.side = ('w-1', 'as it was'); w.window = lambda r: T.Window(r['id'], r['title'], 'x'); w.changed = lambda v, was: look9[v.id] != was
    check(f'what was typed into a new window and stands in {"the one before it is missed at once" if want else "none of them that can be read is let pass"}', (g9 := w.typed(T.Window('w-2', 'untitled', 'x'), ['total = 5'], 'before')) == want, g9)

# A small window floats above the document that has the keyboard, or a film is kept on top of everything: it was taken for the window to work in
for rows9, want in (((('w-2', 2, 9, 'Styles'), ('w-1', 1, 9, 'Letter')), ['Letter', 'Styles']), ((('w-7', 7, 70, 'Film'), ('w-1', 1, 9, 'Letter')), ['Letter', 'Film']), ((('w-1', 1, 9, 'Letter'), ('w-7', 7, 70, 'Film')), ['Letter', 'Film'])):
    w = world(P=N(windows=lambda: [{**r, 'is_focused': r['title'] == 'Letter'} for r in shown9(*rows9)]), H=N()); w.used, w.before = set(), set(); w.host = lambda: (); w.window = lambda r: T.Window(r['id'], r['title'], 'x', 'window'); check(f'the window with the keyboard is the one in front, whatever lies above it: {rows9[0][3]}', [v.title for v in w.windows()] == want, [v.title for v in w.windows()])

# Behind a field and return the text went into that field once more, for the program handed the cursor on only a moment later
def hands9(leaves, holds='Title', name='Style:'):
    t0 = time.perf_counter(); w = world(P=N(Fail=Fail, hides=lambda *a: None, a_terminal=lambda r: False), E=N(Eyes=Fail, focused=lambda *a: dict(pid=9, ref_id=1, role='textfield', name=name) if time.perf_counter() - t0 < leaves else dict(pid=9, ref_id=2, role='document', name='Letter'), text_of=lambda *a: holds), H=N(focus=lambda: N(focus=1), cls=lambda h: '', SLOW=('x',), is_front=lambda h: True, taken=lambda *a: None), nap=time.sleep)
    w.typed_ = ''; w.filled = [T.Thing('field', 'Style:'), 'Title', True]; w.signs = lambda h, text: did.append((round(time.perf_counter() - t0, 1), text)); did.clear()
    try: w.type([('text', 'Dear Anna')]); return list(did), ''
    except T.Wrong as e: return list(did), str(e)
d9, e9 = hands9(.6); check('what is typed behind it waits until the cursor has left that field', len(d9) == 1 and .5 < d9[0][0] < 1.2, (d9, e9))
d9, e9 = hands9(9); check('and is not typed when it stays there', not d9 and 'still in "Style:"' in e9, (d9, e9))
d9, e9 = hands9(9, ''); check('a line for messages is empty by then: the next one goes in at once', len(d9) == 1 and d9[0][0] < .3, (d9, e9))
d9, e9 = hands9(9, name='Size:'); check('and so does the next cell of a table', len(d9) == 1 and d9[0][0] < .3, (d9, e9))

# Linux and Mac propose a name of which only the part before the ending is marked: a path typed there became /home/new.txt.txt. Pc's own rule tells, and it looks at the key before
w = world(P=N(Fail=Fail, hides=lambda *a: None, a_terminal=lambda r: False, latin_off=lambda: None, takes_place=lambda r, n, had, text: had == 'list.txt' and text[0] == '/' and w.P.LAST_KEY[1] != 'end'), E=N(Eyes=Fail, PRESSED=[''], focused=lambda *a: dict(pid=9, ref_id=1, role='textfield', name='Name:', value='list.txt')), person=lambda: None, sure=lambda *a: None, still_in=lambda: False, filled=None, typed_='', signs=lambda h, text: did.append(text),
    H=N(focus=lambda: N(focus=1), cls=lambda h: '', SLOW=('x',), taken=lambda *a: None, front=lambda h: h, belongs=lambda *a: True, listen=lambda: None, settle=lambda *a: None, press=lambda h, k, *a: did.append(k) or True))
did.clear(); w.type([('text', '/home/new.txt'), ('key', 'enter')]); w.type([('text', 'milk')]); w.type([('key', 'end'), ('text', '/a')]); w.type([('text', '/b')]); check('a path takes the place of the name that is proposed, all of it. Not a plain word, and nothing behind a key that puts the cursor somewhere', did == ['ctrl+a', '/home/new.txt', 'return', 'milk', 'end', '/a', '/b'], did)
w.H.corrects, w.H.paste, w.E.text_of = lambda: True, lambda h, v, arrived: did.append('pasted: ' + v) or True, lambda *a: None; w.H.insert = lambda h, v: None; did.clear(); w.type([('text', 'a new one')]); check('where the system corrects what is typed it is pasted, however short it is: TextEdit made A new one of it', did == ['pasted: a new one'], did)
if os.name != 'nt': w.H.insert = lambda h, v: v[0] == '/' and (did.append('to its folder: ' + v) or True); did.clear(); w.type([('text', '/home/new.txt')]); check('but a whole path is not: the window for saving takes only the name of it, and the file lay in another folder', did == ['to its folder: /home/new.txt'], did)

if os.name != 'nt':
    # GNOME shows all windows small after signing in, a window of its own shell in front of them: a job began in there, and its first click only closed it
    went = []; one = lambda i, title, kind='window': T.Window(f'w-{i}', title, 'x', kind, (0, 0, 800, 600)); w = world(H=N(S=N(SHELL=1)), raw={f'w-{i}': dict(id=f'w-{i}', hwnd=i) for i in (1, 7, 8)}, to_front=lambda v: went.append(v.id), things=lambda v, secs=None: [v.title])
    got = [w.start(v)[0].id for v in ([one(1, 'Overview'), one(8, 'badge', 'note'), one(7, 'Letter')], [one(7, 'Overview'), one(8, 'Letter')], [one(1, 'Overview')])]; check('a job begins in the window below the overview of all windows. One that is only called so, or has nothing below it, is left as it is', (got, went) == (['w-7', 'w-7', 'w-1'], ['w-7']), (got, went))
    # The title said other.txt, its text came a moment later: ctrl+a marked nothing, and the new text stood in front of the old one
    did.clear(); one = dict(id='w-1', hwnd=1, pid=9, title='New Document', is_focused=True); w = world(P=N(Fail=Fail, windows=lambda: [one]), H=N(floats=lambda h: False), host=lambda: set(), before=set(), used=set(), window=lambda v: page, settle=lambda v, secs: did.append(secs)); w.windows(); w.titled['w-1'] = 'New Document', 0
    w.loaded(); one['title'] = '* New Document'; w.windows(); w.loaded(); quiet = list(did); one['title'] = 'other.txt'; w.windows(); w.loaded(); w.loaded(); check('keys wait until a file that has just been opened stands in its window. Once, and not because a text was changed', (quiet, did) == ([], [.3]), (quiet, did))
    # On a Mac the menus of a program lie at the top of the screen, outside its window. What lies outside it otherwise belongs to nobody who looks
    n = lambda role, name, y: dict(role=role, name=name, ref_id=name, pid=9, hwnd=1, bounds=dict(x=117, y=y, width=42, height=24), states=[], available_actions=['Press']); its = [n('menuitem', 'File', -40), n('menu', 'Edit', -40), n('menu', '', -40), n('button', 'Far', -40), n('button', 'Near', 40)]
    w = world(P=N(Fail=Fail, tree=lambda r: its), E=N(Eyes=Fail, popups=lambda pid: [], hints=lambda pid: [], find=lambda h, name, secs: [x for x in its if x['name'] == name]), arrived=lambda r: None); got = [t.name for t in w.things(page)], [len(w.quick(page, x)) for x in ('File', 'Edit', 'Far', 'Near')]; check('the menus of a program are found where they lie, also outside its window', got == (['File', 'Edit', 'Near'], [1, 1, 0, 1]), got)
    # What a button explains of itself was read from the screen, and that took longer than anything else the hands do: 2 to 8 seconds
    at9 = [0, 0]; w = world(P=N(Fail=Fail, tree=lambda r: its[-1:]), H=N(front=lambda h: h, glide=lambda x, y: at9.__setitem__(slice(None), (x, y)), S=N(pointer=lambda: tuple(at9))), E=N(Eyes=Fail, popups=lambda pid: [], hints=lambda pid: [], at=lambda x, y: None, explains=lambda ref: 'counts how often'), arrived=lambda r: None, mid=lambda x: (130, 50)); near = w.things(page)[0]
    w.click(near, 'hover'); got = [[t.name for t in w.things(page)]]; at9[:] = 400, 300; got.append([t.name for t in w.things(page)]); w.E.hints = lambda pid: [7]; w.E.tree = lambda h, secs: [n('tooltip', 'Save (Ctrl+S)', 60)]; got.append([t.name for t in w.things(page)]); check('what the pointer rests on says what it is for, as long as it lies there, or its little window does', got == [['Near', 'counts how often'], ['Near'], ['Save (Ctrl+S)', 'Near']], got)

# A program showed a title only a second and a half after it was typed: it was called missing, and typed a second time
for late9, want in ((1.6, True), (9, False)):
    t9 = time.perf_counter(); w = world(P=N(Fail=Fail, same_number=lambda a, b: False, told_by=lambda seen, t: t in [x['name'] for x in seen], reads=lambda r, t: [dict(name='Why Bees Matter')] if time.perf_counter() - t9 > late9 else []), H=N(is_front=lambda h: True), E=N(focused=lambda *a: None, text_of=lambda *a: None), nap=time.sleep, changed=lambda *a: True, things=lambda w: [], legible={'w-1'}, went_on=False)
    g9 = w.typed(page, ['Why Bees Matter'], None); check(f'a text that is shown {"late has arrived" if want else "never has not"}', (g9 == '') == want and time.perf_counter() - t9 < 4, (g9, time.perf_counter() - t9))

# A large document that was just laid out anew showed a sentence late, and meanwhile it was asked again and again for all that is in it, three seconds each time
t9 = time.perf_counter(); all7 = []; w = world(P=N(Fail=Fail, same_number=lambda a, b: False, told_by=lambda seen, t: t in [x['name'] for x in seen], reads=lambda r, t: [dict(name='Join us in the garden.')] if time.perf_counter() - t9 > 1.9 else []), H=N(is_front=lambda h: True), E=N(focused=lambda *a: None, text_of=lambda *a: None), nap=time.sleep, changed=lambda *a: True, things=lambda w: (all7.append(1), time.sleep(.2), [])[2], legible={'w-1'}, went_on='enter', cost={'w-1': 2.0})
g9 = w.typed(page, ['Join us in the garden.'], None); check('a slow window is asked for everything once at most when a text is looked for', g9 == '' and len(all7) <= 1, (g9, len(all7), time.perf_counter() - t9))

# A small program for a game that is known from an earlier job knows the places of a window of some size: that size comes back before it runs
def fits(now, size, style=0x70000):
    """What is done to a window of this size on a screen of 1280 x 774, which begins 26 below its top."""
    did.clear(); box = [200, 100, *now]; H = N(frame=lambda h: tuple(box), room=lambda h: (0, 26, 1280, 774), lay=lambda h, *p: (did.append(p), box.__setitem__(slice(None), p)), U=N(GetWindowLongW=lambda h, i: style, ShowWindowAsync=lambda h, n: (did.append('large'), box.__setitem__(slice(None), (0, 26, 1280, 774)))))
    return world(P=N(Fail=Fail), H=H, E=N(Eyes=Fail)).fit(page, size), did[:]
check('a window gets the size it had, and stays where it is as far as it fits there', fits((640, 400), (900, 700)) == (True, [(200, 100, 900, 700)]) and fits((640, 400), (1200, 700)) == (True, [(80, 100, 1200, 700)]), (fits((640, 400), (900, 700)), fits((640, 400), (1200, 700))))
check('one that was as large as the screen is made so again, also when that was a larger screen', fits((640, 400), (1280, 774)) == fits((640, 400), (1920, 1050)) == (True, ['large']), (fits((640, 400), (1280, 774)), fits((640, 400), (1920, 1050))))
check('one that has that size already is left alone, and so is one that has only one size', fits((900, 700), (903, 698)) == fits((640, 400), (900, 700), 0xC80000) == (False, []))

print(f'{len(bad)} wrong' if bad else 'all right'); sys.exit(bool(bad))
