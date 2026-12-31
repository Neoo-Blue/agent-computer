"""pc: one command for an AI agent to use this computer (Windows, macOS, Linux).
  pc task "THE WHOLE JOB"    does it by itself, from the first click to the file that is saved: it looks, acts, and thinks with the Claude Code that is installed here, on the plan of its person. Also on stdin, or as a text file: pc task FILE.txt
  pc go ["ANSWER"]           goes on following that job, when the answer has come back before it was done (STILL AT WORK), or answers what it has asked (QUESTION)
  pc guide                   one page on giving every step yourself, with the commands below
  pc open PROGRAM|FILE|FOLDER|SITE.com [ARG]   start it, and hand over everything it can do with the keys for it: learned in seconds the first time, known at once ever after. ms-settings:display opens that page of the Settings
  pc see [APP] [WORD]        open windows; with APP, its controls (filter by WORD)
  pc click APP NAME|X,Y      press a control by name, a word on the picture, or a point in the APP's picture (+X,Y: on the last part of it that was shown enlarged; screen X,Y: on the picture of the whole screen)
  pc double|right APP NAME   double click, right click      pc click APP NAME ctrl   with ctrl or shift held, to choose several; also middle, triple
  pc drag APP FROM TO        drag and drop, by names or points X,Y; pc drag APP FROM to APP2 [TO] into another program; ctrl, shift or right at the end
  pc drag APP X,Y X,Y ..     hold the button along these points: a frame round several things, a line      pc scroll APP down|up|left|right|top|bottom [5]   in|out: larger, smaller
  pc hover APP NAME|X,Y      rest on it and say what comes up      pc mark APP "words" [2]   mark these words in a text; pc mark APP "first words" to "last words"
  pc type APP TEXT [FIELD]   type where the cursor is; with FIELD, put TEXT in that field instead of what it holds, or pick TEXT in that list.
                             on or off for a box to tick or a switch: it is set to that, whatever it was
  pc table APP "a|b" "1|2"    a whole table from the cell with the cursor on, every row in quotes; formulas too
  pc key APP KEYS..          press keys: ctrl+s, return, tab (cmd+s on a Mac)
  pc wait APP WORD [SECS]    wait until WORD shows in the APP; pc wait APP still   until nothing moves in it any more (a flight over a map, a page that builds up)
  pc wait APP idle [SECS]    until it has nothing to do any more (a render, a script, an export); pc wait file PATH [SECS]   until that file is there, whole: a download, too
  pc save APP PATH [over]    saves or exports the document into that file. Its ending says the kind: save writer /home/me/plan.pdf. over: although there is one of that name already
  pc close APP [discard]     a window that came up during the work. discard: without saving
  pc place APP left|right|top-left|full|max|min|restore   puts its window there, so that several can be seen at once; also left,top,width,height in hundredths of the screen
  pc clip [TEXT]             what is on the clipboard, or TEXT onto it; pc clip files PATH ..      pc volume [0-100|mute|unmute]
  APP may also be taskbar, desktop or tray (the hidden symbols beside the clock); pc key windows win+e  presses keys for Windows itself, also volumeup, play, nexttrack
  pc restart APP             a program that is stuck: closes it with alt+f4 or ends it, and starts it again. Steps do this by themselves when a program freezes
  pc text APP [FIELD]        all the text where the cursor is, or in FIELD
  pc look [APP|FILE]         see it: the answer is a picture of the window (of the one in front, or of the whole screen: pc look screen; or what is in a picture or PDF: pc look plan.pdf). X,Y in click and drag are read from it, whatever is looked at afterwards
  pc look APP X,Y,W,H        a part of it, enlarged: points on it are +X,Y                pc look APP 6 .5   six pictures, one every half second, for what moves
  pc look APP marks          a number on everything that can be pressed, then pc click APP '#12'      pc shot [APP]   only save a picture, as large as the window, and print its path
  pc tour APP [NAME ..] [back=NAME]   goes through all pages of a window (tabs, the list at the side of settings; or the ones you name) as fast as they come, and answers with a picture of each on one sheet, and what is on them
  pc then COMMAND ..         sends it ahead: the word comes back at once, and it is done behind what was sent before, while the next piece is being written. Every answer
                             tells how the pieces before it went; pc then alone waits for all of them. pc then do, pc then py, pc then in blender ..
  pc in blender              Python on stdin, done inside the open Blender, before the eyes of the person; names stay from piece to piece
  pc in gimp                 Script-Fu on stdin for the open GIMP (Linux). img and layer are there, (export "/path.png") writes the picture
  pc do [FILE]               many steps at once, one per line on stdin or in FILE, same words without "pc", also open. With look as the last line the answer is a picture, the report below it.
                             A line that begins with ? is left out when its target is not there: ?click word "Got it". After a stop, the line rest goes on where it stopped
  pc draw APP [FILE] [size=1000x700] [save=FILE.png] [place=left|0,0,60,80]   draw an SVG (stdin or FILE) with the mouse in a paint program
  pc py                      a small Python program on stdin with the same words, for what has to look and act in a loop: open, click, type, key, wait, drag(app, (x, y), ..),
                             there(app, name), value(app, name), names(app), words(app), picture(app), look(app), show(image). In real time: every(30, secs), pixels(app, box),
                             hold(app, "w+shift", secs), release(), turn(app, dx, dy), aim(app, x, y), background(f). In the program's own words: Dispatch("Excel.Application")
  pc save APP NAME ABOUT [x=VALUE ..]   keep the last pc do; every VALUE typed in it becomes {x}
  pc steps                   the last steps that worked, numbered; pc save APP NAME ABOUT 3-6,8 [x=VALUE ..] keeps those without doing them again
  pc know APP|SITE.com       everything learned about a program or website, by you or by others: sequences, notes, controls. Read this first
  pc run APP NAME [x=VALUE ..]          repeat a learned sequence in one go
  pc forget APP NAME         drop a learned sequence that is wrong or out of date, on all computers
  pc study APP|SITE ["what you want to do"]   the first call with any program or website: starts it, reads all its menus, tabs, dialogs, its files and the web at the same time, and gives one page with everything it can do, what fits the job, and its back doors. 2 to 10 seconds, once
  pc play APP [stop]         the first call with any game: starts it, gets past its title, finds out by trying which figure is yours and what the keys do, and plays on by itself while you think. A board or cards it hands over as rows of letters
                             what you see and it cannot know: click=X,Y or key=enter (how it begins), good=3,#ffcc00 bad=5 (numbers from its picture, or colours), keys="x ctrl", or words to look up
  pc again APP [N]           a job that was done before with this program, in one call with other content: lines of NAME = VALUE on stdin for what changes. pc open APP and pc know APP tell the names
  pc keys APP|SITE [WORD]    its shortcuts, and where a command is to be found       pc learn APP   only goes through its menus       pc note APP TEXT   add a line about the APP
  pc web                     run browser Python from stdin (new_tab, wait_for_load, see, click, fill, text, mark, js, click_at_xy ...)
  pc browser own|mine        which browser pc web uses: one of its own, or the Chrome of the person, where they are signed in
  pc admin on|off            programs that run as administrator: a second pc with those rights. Windows asks the person once
  pc web-as windows|mac|linux|real      which system websites are told this is
  pc popups [on|off]         what was closed by itself: popups nobody asked for, always with "later" or "not now"
  pc library [on|ask|read|off|URL]   the public library: what others learned comes from there, what you learn goes there. on: always share, ask: only what the person allows in a window (pc ask on), read: only take
  pc pointer on|off|film     the blue pointer that shows where something is being done; one in another colour for everybody who works at the same time. film: larger, and seen in recordings of the screen
  pc hidden on|off           for the person: agents that keep their commands on a desktop that nobody sees (Antigravity) may use the windows of the person through pc
  pc takeover [KEYS|on|off]  the shortcut with which the person takes the computer over and gives it back: ctrl+alt+esc, it stands on the screen while pc works (Windows). Meanwhile a call waits for them
  pc wake                    wake the screen; opens it when it has no password
  pc system                  this computer and how its system works: settings, installing, where files and settings lie, what is dangerous. Read it before you change anything outside a program
  pc ask on|off              on: a window asks the person before something is paid, sent, deleted or given a right. Off, as it comes: what they have ordered is done, without another question
  pc phone [new|test|off]    the questions of such windows go to the phone of the person as well, and the first answer counts. Shows a square for its camera, once; they need the phone and this computer for that
  pc yolo on|off             on: nothing is held back at all        pc allowed   what the person has allowed in such windows for good; pc allowed none takes it back
  pc agent claude|codex|hermes|.. TASK   start an agent that uses this computer        pc agents [off]   which agents are here, and the guide for each of them
  pc mcp                     the same as a tool server (MCP), for an agent without a shell on this computer: the person adds it to the settings of that agent
  pc check   is everything working
  pc update [on|off]         get the newest version now; it also looks once a day by itself unless that is off"""
VERSION = '0.5.0'
import atexit, collections, io, json, locale, os, pathlib, re, shlex, subprocess, sys, threading, time, urllib.parse  # what takes long to load (network, comparing words, pictures) is loaded where it is needed
WIN, MAC = sys.platform == 'win32', sys.platform == 'darwin'
SYS = 'windows' if WIN else 'mac' if MAC else 'linux'
HOME = pathlib.Path.home(); ROOT = pathlib.Path(os.environ.get('PC_HOME') or HOME / '.pc'); BIN = ROOT / 'bin'
KNOW = ROOT / 'know'; KNOW.mkdir(parents=True, exist_ok=True); TMP = ROOT / 'tmp'; TMP.mkdir(exist_ok=True)
WIN and os.environ.setdefault('AGENT_DESKTOP_HOME', str(ROOT / 'tools' / 'agent-desktop'))  # it keeps its things with ours, not in a folder of its own beside them
AD = os.environ.get('PC_AD') or str(BIN / ('agent-desktop.exe' if WIN else 'agent-desktop')); YOLO = ROOT / 'yolo'; WINDOWS = ROOT / 'ask'; PHONE = ROOT / 'phone.json'; ALLOW = ROOT / 'allowed.json'; LAST = ROOT / 'last.json'; PAST = ROOT / 'steps.json'
if MAC: os.environ.setdefault('SSL_CERT_FILE', '/etc/ssl/cert.pem')  # some Pythons on a Mac come without the list of trusted sites
QUIET = {'creationflags': 0x08000000} if WIN else {}; EXE = '.exe' if WIN else ''
ASKS = 'pc asks'  # the title of our own question window; no agent may touch it
for s in ('stdout', 'stderr', 'stdin'):  # the one that runs as administrator is started by a task of Windows, without any console: there are none of the three
    if getattr(sys, s) is None: setattr(sys, s, open(os.devnull, 'r' if s == 'stdin' else 'w', encoding='utf-8'))
    getattr(sys, s).reconfigure(encoding='utf-8', errors='replace')

import pc_lanes as L
class Fail(Exception):  # sent: whether anything had already reached the program
    def __init__(s, text, code='', sent=False): super().__init__(text); s.code, s.sent = code, sent
NAT, WHY = False, ''  # eyes and hands of its own, inside this process: a look or a press takes milliseconds. The control tool stays for where they cannot be loaded, and for what they cannot do
if os.environ.get('PC_NATIVE') != 'off':
    try:
        if WIN: import pc_eyes as E, pc_hands as H
        else: import pc_eyes_else as E, pc_hands_else as H
        class Seen(Fail):
            def __init__(s, code, text, sent=False): super().__init__(text, code, sent)
        E.Eyes = Seen; H.Fail = Fail; NAT = True
    except (ImportError, OSError, AttributeError) as e: WHY = str(e) or repr(e); os.path.exists(AD) and print(f'(slower than it could be: {e!r})', file=sys.stderr)
def by_own(what, else_=''):
    if not NAT: raise Fail(f'{what} works only where pc has eyes and hands of its own, and here it has none: {WHY or "PC_NATIVE is off"}' + (else_ and f'. {else_}'))
def net(u, data=None, secs=5, **more): import urllib.request as r; return r.urlopen(r.Request(u, data, **more), timeout=secs)
STILL_ = ROOT / 'pointer-off'  # the person does not want to see the drawn pointer
FILMED = ROOT / 'pointer-film'  # the screen is being recorded, and the pointer is to be seen in it: otherwise it is left out of every picture of the screen
def shown():  # a pointer that glides after the mouse, so that the person sees what is being done, and by whom. Nobody waits for it
    if not NAT: return
    try: import pc_show as S
    except (ImportError, SyntaxError, OSError, AttributeError): return
    S.SEEN[0] = H.EYE[3] = bool(os.environ.get('PC_FILM') or FILMED.exists()); H.WATCH[0] = None if STILL_.exists() or os.environ.get('PC_HANDS') == 'off' else lambda points, click: S.tell(L.me().slot, points, click)
    S.WISH[0] = TAKES.read_text('utf-8').strip() if TAKES.exists() else None; at = [0]
    def busy():  # something is being pressed: the label stays for a while, for an agent that goes step by step thinks in between. A whole job (pc task) has seen to that itself
        if time.monotonic() - at[0] > .5 and not L.me().lent: at[0] = time.monotonic(); label(L.me().agent, False)
    H.BUSY[0] = busy
def label(who, on=True, rest=20.0):  # what the person sees while somebody works here, with the keys for taking over
    try: import pc_show as S; S.work(who, on, rest)
    except (ImportError, SyntaxError, OSError, AttributeError): pass
TAKES = ROOT / 'takeover'  # the keys that the person wants for taking over, when they are to be other ones. Empty: none, and no label
LATE = {}; KEPT = {}  # LATE: what is still to be written. KEPT: files as they were last read, with the time and size they had then
def load(f, d):
    try:
        if (late := LATE.get(f)) is not None: return json.loads(late)
        s = os.stat(f); k = KEPT.get(f)
        if not k or k[0] != (s.st_mtime_ns, s.st_size): k = KEPT[f] = (s.st_mtime_ns, s.st_size), f.read_text('utf-8')
        return json.loads(k[1])
    except (OSError, ValueError): return d
def store(f, d): LATE[f] = json.dumps(d, ensure_ascii=False, indent=1)  # every file that is written costs more time than a step: they are all written at the end of the call
def written_down():  # aside and swapped in, so that a killed or parallel pc never leaves half a file
    while f := next(iter(list(LATE)), None):  # it stays in the list until it lies on the disk: somebody else may read it in this very moment
        if (text := LATE.get(f)) is None: LATE.pop(f, None); continue
        t = f.with_name(f'{f.name}.{os.getpid()}-{threading.get_ident()}'); t.write_text(text, 'utf-8')
        for i in range(40):
            try: os.replace(t, f); break
            except PermissionError: time.sleep(.02)
        else: t.unlink(missing_ok=True); raise Fail(f'{f.name} is in use')
        if LATE.get(f) == text: LATE.pop(f, None)
atexit.register(written_down)

PATIENCE = 60  # so many seconds a single call waits for a person who has taken over, before its agent hears of it
def lent(l):  # the person has taken the computer over. Whoever works lets go, and waits here: a job that goes on by itself for as long as it takes, a single call a minute at most
    H.let_go(of=l); t0 = time.time(); l.yours = True
    try:
        while H.yours() and not l.left():
            if not l.job and time.time() - t0 > PATIENCE: raise Fail('the person has taken over the computer and has not given it back yet: nothing more was done. That is no mistake, and nothing is to be done about it. Call again, and it waits for them', 'TAKEN_OVER')
            label(l.agent, False); L.aside(time.sleep, .05)  # as long as somebody waits for them the label stays, and the computer does not go back by itself
    finally: l.yours = False
    H.got_back()
    if l.job: ASKED_AT[l.agent] = time.time()
    if not l.job and not l.left(): raise Fail(f'the person had taken over the computer for {time.time() - t0:.0f} s, and has given it back. Nothing more was done of this. Look at it again before you go on: what they have done themselves is meant so', 'GIVEN_BACK')
def wanted(watched=False):  # in the background: whoever asked for this has gone away (Esc in the agent, or its time was up). Then nothing more is done. WATCHED: only asked from outside, where nobody may wait
    l = L.me()
    if NAT and H.yours() and not (watched or l.yours or l.gone): (l.lent or lent)(l)
    if l.job and not l.gone and not (NAT and H.yours()):  # it goes on without anybody waiting for it
        if NAT and not (l.lent or l.job.whole) and H.by_hand(bare=False) and not (time.sleep(.04), H.yours())[1]: l.why, l.gone = 'the person took mouse or keyboard', True  # and not the shortcut for taking over: that is a key as well. A whole job (LENT) waits until they have let go
        elif time.time() - ASKED_AT.get(l.agent, l.job.began) > (3600 if l.job.asks else 600): l.why, l.gone = 'nobody has answered its question for an hour' if l.job.asks else 'no word from its agent for ten minutes', True
    if l.left():
        l.no = getattr(l, 'no', 0) + 1
        if l.no > 50:  # it catches everything, the word to stop as well (a bare "except:" in a loop without an end). It gets no further than this: going round for ever it would keep all others out, and after a quarter of a minute watch() would end all of pc for it
            if l.job: l.job.why, l.job.over = l.why, time.time()
            NAT and H.let_go(of=l); L.TURN.free(l); l in L.ALL and L.ALL.remove(l); threading.Event().wait()
        raise SystemExit(130)
def asker(env=None, cwd=None): env = os.environ if env is None else env; import pc_agents as A; return next((env[k] for k in A.SESSIONS if env.get(k)), None) or cwd or os.getcwd()  # which agent this is: what one has begun is not taken up by another
ASKED_AT = {}  # when an agent has called last
BOARDS = {}  # boards that pc play has just found, for the program that asks for them next
GOING = []  # programs that go on after the call that began them has ended
class Going:
    """A program of an agent that goes on by itself: .alive, .secs, .rounds of every(), .said (all its lines), .result (what it gave back), .why (how it ended when it did not come to its end), .stop()"""
    encoding = 'utf-8'; whole = False; asks = None
    def __init__(s, f, a, name):
        l = L.me(); s.name, s.f, s.a = name, f, a; s.lines = threading.Lock(); s.said = []; s.told = s.rounds = 0; s.part = ''; s.began = time.time(); s.over = 0; s.why = ''; s.result = None; s.known = False; s.app = None
        s.lane = g = L.Lane(name, s, s, l.env, l.cwd); g.agent, g.going, g.job, g.since, g.went = l.agent, True, s, 0, 0; s.thread = threading.Thread(target=s.run, name=name, daemon=True)
    alive = property(lambda s: not s.over); secs = property(lambda s: (s.over or time.time()) - s.began)
    def __repr__(s): return f'<{s.name}: ' + (f'goes on, {s.secs:.0f} s>' if s.alive else f'ended after {s.secs:.1f} s, {s.why or "result " + repr(s.result)[:200]}>')
    def write(s, t):
        with s.lines:   # somebody may be reading them at this moment
            *lines, s.part = (s.part + t).split('\n'); s.said += lines
            if len(s.said) > 4000: cut = len(s.said) - 3000; del s.said[:cut]; s.told = max(0, s.told - cut)
        return len(t)
    def flush(s): pass
    def isatty(s): return False
    def reconfigure(s, **k): pass
    def run(s):
        try:
            if 'pythoncom' in sys.modules: sys.modules['pythoncom'].CoInitializeEx(0)
            with s.lane:
                blank(); fresh(); IN_PY[0] = True
                try: s.result = L.program(s.f, *s.a)
                finally: NAT and (H.let_go(of=s.lane), H.opened(of=s.lane))
        except SystemExit: s.why = s.lane.why or 'it was stopped'
        except Fail as e: s.why = mistake(e).replace(type(e).__name__ + ': ', '')
        except BaseException as e: s.why = mistake(e)
        finally: s.over = time.time()
    def stop(s, secs=2.0):
        if s.alive: s.lane.why = 'it was stopped'; s.lane.went = s.lane.since = time.time(); s.lane.gone = True
        end = time.time() + secs
        while s.alive and time.time() < end: L.aside(s.thread.join, .05)
        return s
    def news(s):  # what its agent has not heard yet
        with s.lines: n = s.said[s.told:] + ([s.part] if s.part and not s.alive else []); s.told = len(s.said); return n
TABLES = {}  # what every agent had before it when its last call ended: the tabs that are its own, the key it has pressed last
def lay_table(l):  # what lies there is from whoever had the turn last: another agent, or a program in the background
    l.kept = TABLES.get(l.agent); L.LAID[1] = None; l.lay()
    if not l.kept: blank(); [x.clear() for x in (OPENED, TABS, CHOSEN)]; SHOWN[:] = ['', []]
def keep_table(l):
    if L.TURN.who is l: TABLES.pop(l.agent, None); TABLES[l.agent] = [c.copy() for c in L.KEEP]; [TABLES.pop(next(iter(TABLES))) for _ in range(len(TABLES) - 12)]
class Ahead(Going):  # pc then ..: what an agent has sent ahead. It is done piece by piece while the agent writes the next one, so nobody looks at a window that stands still. A piece that stops at a mistake stops all behind it: they were built on it
    def __init__(s): super().__init__(None, (), 'then'); s.pieces = []; s.n = 0; s.at, s.since = '', time.time(); s.broke = False; s.lost = []; s.door = threading.Lock()
    def add(s, a, text):
        with s.door:
            if s.over or s.broke: return False
            s.n += 1; s.pieces.append((s.n, a, text)); return True
    def work(s, l):
        lay_table(l)
        while True:
            with s.door:
                if not s.pieces: s.over = time.time(); return
            n, a, text = s.pieces[0]; s.at, s.since, code = f'{n}. pc ' + ' '.join(a)[:60], time.time(), 1; s.write(f'--- {s.at}\n')
            try: fresh(); code = once(a, text)
            finally:
                if s.part: s.write('\n')
                keep_table(l); s.write(f'--- {n} ' + ('done' if not code else 'STOPPED') + f' after {time.time() - s.since:.1f} s\n')
                with s.door: s.pieces.pop(0); s.broke = bool(code); s.lost = [f'{i}. pc {" ".join(b)[:40]}' for i, b, _ in s.pieces] if code else []
            if code: s.why = l.why; return  # why it was taken away from here: once() has caught that
            AFTER_CALL[:] = [x for x in AFTER_CALL if x[2] != l.agent or x[0] is None]  # new menus are learned another time: the next piece waits
            if any(x[2] == l.agent for x in AFTER_CALL): after_call(); l.going = True
    def run(s):
        try:
            if 'pythoncom' in sys.modules: sys.modules['pythoncom'].CoInitializeEx(0)
            with s.lane:
                try: s.work(s.lane)
                finally: NAT and (H.let_go(of=s.lane), H.opened(of=s.lane))
        except SystemExit: s.why = s.lane.why or 'it was stopped'
        except L.Busy: s.why = 'another job has had mouse and keyboard for half a minute without a break'
        except BaseException as e: s.why = mistake(e)
        finally: s.over = s.over or time.time()
    def tell_all(s):  # what its agent has not heard yet
        n = s.news(); cut = max(0, len(n) - 200); [print(x[:2000]) for x in ([f'({cut} lines before that)'] if cut else []) + n[cut:]]
        if s.alive: print((f'[at work: {s.at}, for {time.time() - s.since:.0f} s' if s.at else f'[about to begin: {s.pieces[0][0]}. pc {" ".join(s.pieces[0][1])[:60]}' if s.pieces else '[at work') + (f'; {len(s.pieces) - 1} more behind it' if len(s.pieces) > 1 else '') + '. Write the next piece meanwhile: pc then ..]'); return
        s.known = True; lost = s.lost or [f'{i}. pc {" ".join(b)[:40]}' for i, b, _ in s.pieces[1:]]
        print(f'[stopped{": " + s.why if s.why else ""}' + (f'. Not done any more: {"; ".join(lost)}' if lost else '') + ']' if s.broke or s.why else f'[all that was sent ahead is done: {s.n} in {s.secs:.1f} s]')
def row_of(agent): return next((j for j in reversed(GOING) if isinstance(j, Ahead) and not j.known and j.lane.agent == agent), None)
def ahead(a, text):  # pc then COMMAND: the answer comes at once, the work goes on
    l = L.me(); q = row_of(l.agent); ASKED_AT[l.agent] = time.time()
    if a and (a[0] in ('then', 'go', 'stop', 'sleep', 'update', 'agent', 'admin', 'serve', 'hidden', 'ask', 'phone', 'yolo', 'allowed', 'takeover')): raise Fail(f'pc {a[0]} is not for sending ahead: give it alone')
    if q and not q.alive and (q.broke or q.why):
        q.tell_all()
        if a: print(f'NOT BEGUN: pc {" ".join(a)[:60]}. What was sent before it has stopped, see above. Put that right first; send this again if it still fits')
        return 1
    if a:
        if not q or not q.add(a, text):
            if q: q.tell_all()
            q = Ahead(); q.add(a, text); GOING.append(q); q.thread.start()
            if NAT: H.hear(lambda: any(j.alive for j in GOING))
        end = time.time() + .4  # a mistake in the first line is heard of at once
        while q.alive and time.time() < end: time.sleep(.02)
    elif not q: print('nothing was sent ahead'); return 0
    while not a and q.alive and not l.left(): time.sleep(.03)
    q.tell_all(); return int(q.broke or bool(q.why))
class Job(Going):  # pc task: a whole job. Its call may be over long before it is, for many an agent ends a command after two minutes, a tool after one. So a call only follows it, and the next one (pc go) follows it on
    whole = True
    def __init__(s, a, text): super().__init__(None, (), 'task'); s.order = a, text; s.answer = None; s.by = None; s.code = 1; s.lane.going, s.lane.secs = False, 30; s.title = ' '.join(' '.join(a[1:]).split() or (text or '').split())[:80]  # BY: the call that follows it
    def run(s):
        l = s.lane
        try:
            if 'pythoncom' in sys.modules: sys.modules['pythoncom'].CoInitializeEx(0)
            with l:
                lay_table(l)
                try: fresh(); s.code = once(*s.order)
                finally: keep_table(l); NAT and (H.let_go(of=l), H.opened(of=l))
                s.why, s.over = l.why if s.code else '', time.time()  # whoever follows it hears the end now, and not only when new menus have been learned
                if any(x[2] == l.agent for x in list(AFTER_CALL)): after_call()
        except L.Busy: s.write('nothing was done: another job has had mouse and keyboard for half a minute without a break. Try again in a moment\n')
        except SystemExit: s.why = l.why or 'it was stopped'
        except BaseException as e: s.write(broken(e, 'task') + '\n')
        finally: s.over = s.over or time.time()
def patience(env):  # so many seconds a call follows a job before it comes back and says that it goes on. 0: to its end, for a person who looks on
    try: return float(env['PC_TASK_WAIT'])
    except (KeyError, ValueError): return 0 if env.get('PC_TERMINAL') else 100
def put_to(q):  # a job asks whoever has given it: their call ends with the question, and pc go "ANSWER" brings what they say. None: there is nobody who could be asked that way
    j = L.me().job
    if not j or not j.whole: return None
    j.answer = None; j.asks = q
    while j.answer is None: wanted(); L.aside(time.sleep, .05)
    return j.answer
def follow(a, text):  # pc task begins a job, pc go goes on with the one that is there. What it does is told, until it is done, has a question, or the agent has to hear something
    l = L.me(); ASKED_AT[l.agent] = time.time(); jobs = [j for j in GOING if j.whole and not j.known and not j.by]
    if a[0] == 'task':
        for j in [j for j in jobs if j.lane.agent == l.agent and j.alive]: j.lane.why = 'another job was begun'; j.stop(); j.known = True; print(f'(The job before this one, "{j.title}", was still at work, and nobody followed it: it was ended.)')
        j = Job(a, text); GOING.append(j); j.thread.start()
        if NAT: H.hear(lambda: any(j.alive for j in GOING))
    else:
        jobs = [j for j in jobs if j.lane.agent == l.agent] or [j for j in jobs if j.lane.agent == j.lane.cwd and l.agent == l.cwd]  # nothing but their folders tells these two agents apart, and it may have gone into another one
        if not jobs: raise Fail('there is no job at work that you have begun, and none is over that you have not heard of. A new one: pc task "the whole job"')
        j = next((j for j in jobs if j.asks), jobs[0])
        if a[1:] and j.asks: j.asks, j.answer = None, ' '.join(a[1:])
        elif a[1:]: print('(It has asked nothing at this moment, so nobody has heard your words. When it is done, give it what is still to be done as a new job.)')
    j.by = l; secs = patience(l.env); end = time.time() + secs
    try:
        while True:
            over = j.over; [print(x) for x in j.news()]; ASKED_AT[j.lane.agent] = time.time()
            if over: break
            if l.left(): j.lane.why = 'nobody waits for it any more'; j.stop(); j.known = True; return 130
            if j.asks: print(f'QUESTION: {j.asks}\nThe job waits for the answer. What you cannot know, ask the person. Then call this: ~/.pc/bin/pc go "the answer"'); return 0
            if secs and time.time() > end: print('STILL AT WORK: the job goes on by itself. Call this at once, and nothing else, to see how it goes on: ~/.pc/bin/pc go'); return 0
            time.sleep(.03)
    finally: j.by = None
    j.known = True
    if j.why: print(f'NOT DONE: {j.why}'); return 1
    return j.code
def going(): return [j for j in GOING if j.lane.agent == L.me().agent]
def goings():  # at the end of every answer: how the programs of this agent that go on by themselves are doing
    for j in going():
        if j.known or isinstance(j, Ahead) or j is L.me().job: continue
        if j.whole:
            if not j.by: print(f'[the job "{j.title}" ' + (f'has a question: {j.asks} Answer it with pc go "the answer"' if j.asks else 'is at work: pc go follows it' if j.alive else 'is over: pc go tells what came of it') + ']')
            continue
        if j.alive and j.secs < .4: L.aside(j.thread.join, .4)  # a mistake in the first round is heard of at once
        n = j.news(); j.known = not j.alive; print(f'[{j.name} ' + (f'goes on: {j.secs:.0f} s' + (f', {j.rounds / max(j.secs, .1):.0f} rounds a second' if j.rounds else '') if j.alive else f'has ended after {j.secs:.1f} s: ' + (j.why or f'result {j.result!r}'[:400])) + ']')
        if tell := getattr(j, 'tell', None):
            try: print('   ' + tell()[:600])
            except Exception: pass  # it is only just beginning, or over
        for x in ([f'({len(n) - 12} lines before that)'] if len(n) > 12 else []) + n[-12:]: print('   ' + x[:300])
    for j in [j for j in GOING if j.known and time.time() - j.over > 1800]: GOING.remove(j)
FREE = [0]  # from this moment on others may use mouse and keyboard, for this one only waits. 0: not now
TIED = [0]  # until this moment nobody is let in between: what the last click may have opened, a menu or a list, closes again as soon as its window is left
def tied(): t, f = time.time(), H.U.GetForegroundWindow(); return t < TIED[0] or t - H.LAST[0] < .15 and t - H.LAST[0] < (.15 if H.modern(f) else .05) or H.popup_open() or bool(f and E.popups(H.pid(f)[0]))  # a key is lost when its window is left before it was dealt with
def lend(f, *a):  # F only waits, or reads, or works on a picture: whoever else needs mouse and keyboard has them meanwhile
    return L.aside(f, *a) if NAT and L.several() and L.me() in L.ALL and L.TURN.wanted() and not tied() else f(*a)
def sooner(f, ready):  # F reads a picture, and without a chip for that it takes a second or three. Meanwhile READY is asked again and again: what is looked for often comes in a control before that, and then nobody waits for the reader any more
    if WIN: return f()
    got = []; pause = .15
    def work():
        try: got.append((f(), None))
        except Exception as e: got.append((None, e))
    t = threading.Thread(target=work, daemon=True); t.start()
    while not got:
        lend(t.join, pause); wanted(); t0 = time.time()
        try: r = not got and ready()
        except Fail: r = None
        if r: return r
        pause = max(.07, 2 * (time.time() - t0))
    if got[0][1]: raise got[0][1]
    return got[0][0]
# ---- eyes and hands
def session():  # one session, so the person sees the agent's own pointer glide; it is drawn, their mouse stays free. Not on Windows, where the real one is used
    if NAT: return ''
    f = ROOT / 'session'
    if not f.exists():
        o = TMP / 'session.out'  # a file, not a pipe: the pointer keeps running and would hold a pipe open for ever
        with o.open('w') as h: subprocess.run([AD, 'session', 'start', '--cursor'], stdin=subprocess.DEVNULL, stdout=h, stderr=subprocess.DEVNULL, timeout=30, **QUIET)
        try: f.write_text((json.loads(o.read_text('utf-8')).get('data') or {}).get('session_id') or '')
        except ValueError: f.write_text('')
    return f.read_text().strip()
LINES = {}  # the control tool kept open while pc runs, once for the background and once for the real mouse and keyboard
def line(headed):
    if headed not in LINES:
        if WHY and not os.path.exists(AD): raise Fail(WHY)
        s = session(); p = subprocess.Popen([AD, *(['--headed'] if headed else []), *(['--session', s] if s else []), 'mcp'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, encoding='utf-8', errors='replace', **QUIET)
        LINES[headed] = p; p.n = 0; atexit.register(p.kill)
        rpc(p, 'initialize', {'protocolVersion': '2025-06-18', 'capabilities': {}, 'clientInfo': {'name': 'pc', 'version': '1'}}); p.stdin.write('{"jsonrpc":"2.0","method":"notifications/initialized"}\n'); p.stdin.flush()
    return LINES[headed]
def rpc(p, method, params, secs=70):
    p.n += 1; stop = threading.Timer(secs, p.kill); stop.start()
    try:
        p.stdin.write(json.dumps({'jsonrpc': '2.0', 'id': p.n, 'method': method, 'params': params}) + '\n'); p.stdin.flush()
        for l in p.stdout:
            if (d := json.loads(l)).get('id') == p.n: return d
    except (OSError, ValueError): pass
    finally: stop.cancel()
    raise Fail('the control tool stopped answering')
def ad(cmd, headed=False, **a):
    t0 = time.time()
    try: r = rpc(line(headed), 'tools/call', {'name': 'desktop_' + cmd, 'arguments': {k: v for k, v in a.items() if v is not None}})
    except Fail: LINES.pop(headed, None); raise
    finally:
        if os.environ.get('PC_TIME'): print(f"      {time.time() - t0:.2f} {cmd} {' '.join(str(v)[:24] for k, v in a.items() if k in ('name', 'surface', 'window_id', 'combo', 'role'))}{' headed' if headed else ''}", file=sys.stderr, flush=True)
    if 'error' in r: raise Fail(f"{cmd}: {r['error'].get('message')}")
    r = r['result']; d = r.get('structuredContent') or json.loads(r['content'][0]['text'])
    if d.get('ok'): return d.get('data')
    e = d.get('error') or {}; x = Fail(e.get('message', 'failed')); x.code = e.get('code', '')
    if 'SESSION' in x.code: (ROOT / 'session').unlink(missing_ok=True)
    x.sent = (e.get('disposition') or {}).get('delivery', 'not_delivered') != 'not_delivered'; raise x
def act(cmd, **a):  # in the background if the program allows it, with the real mouse and keyboard if not
    for k in range(4):
        try: ad(cmd, **a); return 'ok'
        except Fail as e:
            if e.sent or os.environ.get('PC_HANDS') == 'off': raise
            if e.code == 'TIMEOUT' and k < 3: time.sleep(.15); continue  # the program was busy and nothing was sent: again
            ad(cmd, headed=True, **a); return 'ok (with the real mouse and keyboard)'

if NAT:  # controls that freeze their program when they are looked into: found out once, never touched again
    E.OURS[0] = lambda: H.ours(); TRAPS = KNOW / 'freezes.json'; got = load(TRAPS, {}); [E.FREEZES.setdefault(a, []).extend(x for x in v if x not in E.FREEZES[a]) for a, v in got.get('controls', {}).items()]; [E.AFTER.setdefault(a, []).extend(x for x in v if x not in E.AFTER[a]) for a, v in got.get('after', {}).items()]; [E.PIECED.setdefault((a, b), {}).update({k: tuple(v) for k, v in c.items() if isinstance(v, list)}) for a, b, c in got.get('pieces', []) if (a, b) in E.ALWAYS or any(isinstance(v, list) and v and v[0] >= 11 for v in c.values())]; E._noted = lambda: store(TRAPS, {'controls': E.FREEZES, 'after': E.AFTER, 'pieces': [[a, b, {k: [round(v[0], 2), round(v[1])] for k, v in c.items()}] for (a, b), c in list(E.PIECED.items())[-60:] if E.for_good((a, b))], 'levels': [[a, list(b), round(v[1], 2)] for (a, b), v in list(E.STRAYS.items()) if v[0] and v[2]]}); E.STRAYS.update({(a, tuple(b)): [True, t[0], True, 0] for a, b, *t in got.get('levels', []) if t})
def nap(secs, top=False, *more): f = (H.nap, secs, top, *more) if NAT else (time.sleep, secs); return f[0](*f[1:]) if not L.several() or tied() else L.aside(*f) if FREE[0] and time.time() >= FREE[0] else lend(*f) if L.TURN.held() > .2 else f[0](*f[1:])  # until Windows tells that something has happened, SECS at most
COST = {}  # how long it took to read a window of this kind the last time
class Pace:  # being read is work for a program: while it answers, the dialog that everybody waits for does not come up. So a quarter of the time at most goes into reading, unless the program tells that something is new, and that not without end
    def __init__(s, w=None): s.kind = s.sign = None; s.cost = s.early = s.looks = 0; s.end = H.LAST[0] if NAT else 0; w and s.of(w)  # right after a key or a click it has something to do as well
    def of(s, w):  # which window is read. The dialog that has just closed took no time, the big window behind it does, and is saving a file now
        if (k := (short(w), w.get('cls'))) != s.kind: s.kind, s.sign = k, None; s.cost = COST.get(k, 0) if NAT else 0
    def read(s, f, sign=None):
        t = time.time(); s.early = s.early + 1 if t < s.end + 3 * s.cost else max(0, s.early - 1); s.sign = sign
        try: return f()
        finally: s.took(time.time() - t)
    def more(s, f):  # and what is read along with it
        t = time.time()
        try: return f()
        finally: s.end = time.time(); s.cost = min(s.cost + s.end - t, .5)
    def took(s, secs):
        s.end = time.time(); s.cost = min(secs, .5)  # one that was busy for once is not left alone for ever
        if s.kind: COST[s.kind] = s.cost
    def left(s, p, sign=None, haste=True):  # how long it is to be left alone. SIGN: its windows and their titles. HASTE: also sooner when it only tells that something in it has changed
        if not NAT: return 0
        if s.early < 3 and s.sign is not None and sign != s.sign: return 0
        return max(0, s.end + s.cost * (1 if haste and s.early < 3 and H.told(p) > s.end else 3) - time.time())
    def rest(s, p, most=9):  # sleeps for as long as that, MOST at most
        s.looks += 1; until = time.time() + (max(.03, min(min(s.looks, 3) * s.cost, most)) if NAT else .1)  # not as long yet after the first look: what comes in answer to a click mostly comes at once
        while (now := time.time()) < until:
            wanted()
            rang = nap(min(.03 if NAT else .1, until - now), True)
            if NAT and s.early < 3 and (not p or H.told(p) > s.end) and (rang or time.time() > s.end + s.cost): s.early += 1; return
        s.early = max(0, s.early - 1)
class Work:  # is a program at work? That is told by two looks some milliseconds apart: what the thread of its window has computed in between, and whether it answers at once. What goes on behind it, in a browser that loads something, is in nobody's way. Nothing is asked of it, so nobody is held up
    def __init__(s): s.k = {}  # window -> when it was looked at last, what it had done by then, since when it has had nothing to do
    def still(s, w):  # for how many seconds it has had nothing to do
        if not NAT: return 9
        t, h = time.time(), w['hwnd']; k = s.k.get(h)
        if not k or t - k[0] > .6: len(s.k) > 40 and s.k.clear(); s.k[h] = [t, H.toil(h), None]; return 0
        if t - k[0] >= .012: n = H.toil(h); busy = (n - k[1]) / (t - k[0]) > .25 or H.ask(h, 0, ms=12) is None; k[:] = t, n, None if busy else k[2] or k[0]
        return t - k[2] if k[2] else 0
ONLY_WAIT = re.compile(r'^(cancel|stop|abort|pause|hide|minimi[sz]e|run in background|details|more details|(show|hide) details|close|abbrechen|annuler|cancelar|annulla|取消|中止|暂停|隐藏)$')  # the buttons of a window that only shows how far something is
def blocks(w):  # does it keep its program from going on until it is answered? What it belongs to is switched off meanwhile; sometimes there is a helper window in between, and the program's own window is
    own = H.U.GetWindow(w['hwnd'], 4); return bool(own) and (w.get('cls') == '#32770' or not H.U.IsWindowEnabled(own) or any(v['pid'] == w['pid'] and v['id'] != w['id'] and not H.U.IsWindowEnabled(v['hwnd']) for v in EVERY))
def question(w, cs):  # does this window wait for an answer, before anything else can happen? What it says and offers; None when it only tells how far something is
    if not blocks(w) or any(c['role'] in ('progressbar', 'progressindicator') for c in cs): return None
    offers = list(dict.fromkeys(str(c['name']) for c in cs if c['role'] in ('button', 'link', 'radiobutton', 'checkbox', 'switch') and c.get('ref_id') and c.get('name') and clean(c['name']).removesuffix(' button') not in FRAME))
    if not [x for x in offers if not ONLY_WAIT.match(clean(x))]: return None
    fields = sum(c['role'] in FIELDS for c in cs); says = ' '.join(dict.fromkeys(str(c['name']).strip() for c in cs if c['role'] in ('statictext', 'text', 'document') and len(str(c.get('name') or '').strip()) > 3))
    return f'"{w["title"][:60]}" is open in front' + (f' and says: "{says[:500]}"' if says and not fields else '') + f'. It has: {" | ".join(x[:40] for x in offers[:12])}', fields
SEEN = []; SEEN_AT = 0  # the windows as last listed; a step reuses them for a moment and lists again when it does not find its target
EVERY = []; FIRST = TMP / 'first-seen.json'
def short(w): return w['app_name'].lower().removesuffix('.exe')
def only(): return [x.strip().lower().removesuffix('.exe') for x in os.environ.get('PC_ONLY', '').split(',') if x.strip()]
def within(what):  # PC_ONLY names the programs that may be used
    if only() and what.lower().removesuffix('.exe') not in only(): raise Fail(f'only {", ".join(only())} may be used here (PC_ONLY)')
HOSTS = re.compile(r'(wish|tclsh|pythonw?|pyw?|javaw?|mmc|mshta|wscript|autohotkey\w*|love|ruby|perl|dotnet)[\d.]*$')  # programs in which others run
GUESTS = {}
def guest(p, host):  # the program that really runs in there: git-gui in wish.exe, idle in pythonw.exe, eventvwr in mmc.exe. '' for a script of the person: what that is called is nobody's business
    if (p, host) in GUESTS: return GUESTS[p, host]
    a = H.parts(H.line_of(p)); mine = [str(x).lower() for x in ((os.environ.get('ProgramFiles'), os.environ.get('ProgramFiles(x86)'), os.environ.get('SystemRoot'), os.path.join(os.environ.get('LOCALAPPDATA', ''), 'Programs'), a and os.path.join(os.path.dirname(os.path.normpath(a[0])), 'Lib')) if WIN else ('/usr', '/opt', '/snap', '/app', '/Applications', '/System')) if x]; got = ''  # what comes with Python itself lies in its Lib
    for x in a[1:]:
        y = os.path.normpath(x.strip('"')); low_ = y.lower()
        if host == 'mmc' and low_.endswith('.msc') and not os.path.dirname(y) or x[:1] != '-' and any(low_.startswith(m + os.sep) for m in mine) and os.path.isfile(y): got = pathlib.PureWindowsPath(y).stem; break
    if not got and host.startswith('java') and a and (f := next((m for m in mine if a[0].lower().startswith(m + os.sep) and 'program' in m), None)): got = a[0][len(f) + 1:].split(os.sep)[0]; got = '' if re.search(r'java|jdk|jre|common files|adoptium|zulu|corretto|oracle|android', got, re.I) else got  # it has brought its own Java along
    if len(GUESTS) > 300: GUESTS.clear()
    GUESTS[p, host] = got = re.sub(r'[^\w.-]+', '-', got.lower()).strip('-.'); return got
def host_of(w): return w.get('host', '')
def also_called(w): return w.get('host') or w.get('file', '')  # what its file is called, where that is another name
def windows():
    global SEEN_AT
    if NAT and time.time() - SEEN_AT < .012 and SEEN and H.topped() < SEEN_AT and not L.several(): return list(SEEN)  # listed a moment ago, and no window has come, gone or changed its name since
    d = E.windows() if NAT else ad('list_windows'); o = only()
    d = [w for w in (d if isinstance(d, list) else d['windows']) if w.get('title') != ASKS]; real = {w['app_name'] for w in d if w.get('accessible')}
    d = [w for w in d if w.get('accessible') is not False or w['app_name'] not in real]  # helper windows a program keeps hidden
    for w in d if NAT else []:
        if HOSTS.match(h := w['app_name'].lower().removesuffix('.exe')) and (g := guest(w['pid'], h)): w['host'] = h; w['app_name'] = g
        elif not WIN and (g := H.who(w['pid'])[0]) != h: w['file'] = g  # vscode is what its window says, code is what everybody calls it and what its file is called
    now = time.time(); old = load(FIRST, {}); old = old if now - old.get('at', 0) < 900 else {}  # what was open before the work began belongs to the person
    ids = {w['id']: old['ids'].get(w['id'], now) if old else 0 for w in d}; EVERY[:] = d
    if not old or now - old['at'] > 60 or any(old['ids'].get(k) != v for k, v in ids.items()): hidden = {f'w-{h}' for h in E._handles()} if NAT else set(); store(FIRST, {'at': now, 'ids': {**({k: v for k, v in old['ids'].items() if k in hidden} if old else dict.fromkeys(hidden, 0)), **ids}})  # also those that cannot be seen at the moment: a chat that comes back to the screen later was there before
    if NAT:  # a window that has come up belongs to whoever has the window it hangs on, or else to whoever has worked in that program last. As long as somebody is just opening something, he takes it himself: it may not have its name yet
        for k in [k for k in list(CLAIMED) if k not in ids]: CLAIMED.pop(k, None)
        for w in d:
            if (k := w['id']) in CLAIMED or not ids[k]: continue
            if q := next((CLAIMED[x] for x in owners(w) if x in CLAIMED), None): CLAIMED[k] = q
            elif L.several() and w['pid'] in OF and not any(k not in b for _, b in list(EXPECTED.values())): CLAIMED[k] = OF[w['pid']]
    SEEN[:] = [w for w in d if not o or short(w) in o]; SEEN_AT = time.time(); return list(SEEN)
WHOSE = ROOT / 'browser-mine'
NAMES = TMP / 'names.json'  # what a program was called when it was opened, and what its file is called: Clock is time.exe
KNOWN = {'word': 'winword', 'powerpoint': 'powerpnt', 'access': 'msaccess', 'paint': 'mspaint', 'edge': 'msedge', 'microsoft edge': 'msedge', 'google chrome': 'chrome', 'calculator': 'calculatorapp', 'settings': 'systemsettings', 'file explorer': 'explorer', 'clock': 'time', 'terminal': 'windowsterminal', 'wt': 'windowsterminal', 'snipping tool': 'snippingtool', '7-zip': '7zfm', 'visual studio code': 'code', 'vs code': 'code', 'character map': 'charmap', 'system information': 'msinfo32', 'task manager': 'taskmgr'} if WIN else {'google chrome': 'chrome', 'visual studio code': 'code', 'vs code': 'code'}
RUNNING = [0, frozenset()]
def runs(q):  # does a program of that name run, with or without a window?
    if not NAT: return False
    if time.time() - RUNNING[0] > .7: RUNNING[:] = time.time(), frozenset(n.lower().removesuffix('.exe') for _, _, n in H.processes())
    return q in RUNNING[1]
def is_program(q): return q in KNOWN or any(short(w) == q for w in EVERY) or q in load(NAMES, {}) or any(clean(m.get('name')) == q for m in load(MENU, {}).get('list', []))
USED = {}  # the name of a program -> the window its steps went to last, and which windows there were then. The one in front may have been brought there by somebody else: the person, another part of the job, a program that has just finished
CLAIMED = {}; OF = {}  # several at work at the same time: whose window it is, and who has worked in a program last
def owners(w):  # the windows it belongs to: a dialog, its document, ..
    out, h = [], w['hwnd']
    while len(out) < 4 and (h := H.U.GetWindow(h, 4)): out.append(f'w-{h}')
    return out
EXPECTED = {}  # who is starting a program at this moment: how its window is told, and which windows there were before
def foreign(w):  # does it belong to somebody else who is at work now, or was a moment ago and is thinking? What hangs on a window of mine is mine
    if not NAT: return False
    l = L.me(); own = lambda o: o is l or o is l.up or o not in L.ALL and o.agent == l.agent or L.kin(o, l)
    for i in (w['id'], *owners(w)):
        if (o := CLAIMED.get(i)) is not None and (own(o) or o in L.ALL or time.time() - o.ended < 600): return not own(o)
    return L.several() and any(v['id'] not in b and f(v) for q, (f, b) in list(EXPECTED.items()) if not (q is l or q is l.up) for v in (w, *[x for x in EVERY if x['id'] in owners(w)]))
def there_are(had): return {w['id'] for w in windows() if w['id'] in had or not foreign(w)}  # the windows of now, but for those that others have opened since HAD: they are no answer to what was done here
def floats(w): return NAT and not w['title'].strip() and min(w['bounds']['width'], w['bounds']['height']) < 90 * H.U.GetDpiForWindow(w['hwnd']) / 96 and bool(H.U.GetWindow(w['hwnd'], 4))  # a small thing without a name over a window that goes on working, such as the button for the layout beside a picture: nobody works in there
def used(app, had, began=None):  # after a step: the next one is meant for the same window, or for one that has come up since it began. HAD: the windows there were then. BEGAN: the window the step began in, and those it belongs to
    try: m = [w for w in matching(app, windows())]
    except Fail: USED.pop(clean(app).removesuffix('.exe'), None); return
    q = clean(app).removesuffix('.exe'); was = USED.get(q, ('', (), 0, ())); old, home = began or (was[0], was[3]); at = {w['id']: w for w in m}; w = next((w for w in m if w['is_focused']), None)
    if old not in at and (not w or w['id'] in had) and (back := next((i for i in home if i in at), None)): w = at[back]  # a dialog has closed: back in the window it belonged to, whatever else of the program has come to the front
    w = w or at.get(old, m[0]); USED[q] = w['id'], had, time.time(), owners(w)
    CLAIMED[w['id']] = OF[w['pid']] = L.me()
MEANT = {}  # which program a title has meant in this call: titles change while somebody works in a window, the program stays the same
def bare_title(w): return clean(re.sub(r'^[*\u25cf\u2022\s]+|[*\u25cf\u2022\s]+$', '', w['title']))  # without the mark of what is not saved yet
OF_WINDOWS = {'taskbar': ('Shell_TrayWnd',), 'desktop': ('Progman', 'WorkerW'), 'tray': ('TopLevelWindowForOverflowXamlIsland', 'NotifyIconOverflowWindow')}
def of_windows(q):  # the taskbar, the desktop and the hidden symbols beside the clock are windows as well, though they stand in no list
    F = H.U.FindWindowExW; F.restype = H.H; F.argtypes = [H.H, H.H, H.C.c_wchar_p, H.C.c_wchar_p]; as_ = lambda h, c: {'id': f'w-{h}', 'app_name': q, 'title': q.capitalize(), 'pid': H.pid(h)[0], 'bounds': E.box(h), 'is_focused': h == H.root(H.U.GetForegroundWindow()), 'visible': True, 'minimized': False, 'accessible': True, 'hwnd': h, 'cls': c}
    if q == 'taskbar' and not WIN and (h := getattr(H.S, 'SHELL', 0)): return as_(h, 'Shell_TrayWnd')  # GNOME: its bar, and what unfolds from it
    for c in OF_WINDOWS.get(q, ()):
        h = None
        while h := F(None, h, c, None):
            if q == 'desktop' and not F(h, None, 'SHELLDLL_DefView', None) or q == 'tray' and not H.U.IsWindowVisible(h): continue
            return as_(h, c)
    if q == 'tray': raise Fail('the hidden symbols are not open: pc click taskbar "Show Hidden Icons" first')
HELPERS = {}  # {process: the one it was started by, when both are files of one folder}
def helper_of(p):  # some programs let another one of theirs ask or do something. Its window is one of theirs
    if p not in HELPERS:
        up = H.parent(p); a, b = (H.file_of(x) if x else '' for x in (p, up)); HELPERS[p] = up if a and b and os.path.dirname(a).lower() == os.path.dirname(b).lower() and os.path.basename(a).lower() != os.path.basename(b).lower() and 'system32' not in a.lower() and H.born(up) <= H.born(p) and not on_disk(os.path.basename(a).lower().removesuffix('.exe')) else 0
        if len(HELPERS) > 400: HELPERS.pop(next(iter(HELPERS)))
    return HELPERS[p]
STEPPED = ['', set(), 0]  # the program of the last step, the windows that were there before it, and when it was
BROUGHT = {}  # {a window of a helper of Windows: the program whose step has brought it up}
def brought(q, ws):  # what a step calls for belongs to the program in which it was done, also when a helper of Windows shows it: the window for printing, the list of a button on the taskbar
    if not WIN or not NAT: return []
    root_ = os.environ.get('SystemRoot', r'C:\Windows').lower() + '\\'; shell_ = STEPPED[0] in OF_WINDOWS or STEPPED[0] in ('windows', 'system')
    for w in ws:
        if STEPPED[0] and w['id'] not in STEPPED[1] and time.time() - STEPPED[2] < 30 and re.search(r'(host|dialog|picker|broker)$|^(openwith|rundll32)$', short(w)) and short(w) != STEPPED[0] and H.file_of(w['pid']).lower().startswith(root_) and (shell_ or short(w) not in ('searchhost', 'searchapp', 'startmenuexperiencehost') and not (short(w) == 'wwahost' and H.set_up())): BROUGHT[w['id']] = STEPPED[0]  # no program calls for the Start menu, the search or the pages of the first sign-in: those come up by themselves
    return [w for w in ws if BROUGHT.get(w['id']) == q]
def by_path(app):  # a program that was opened by the path of its file goes by that path in the next steps as well: open "C:\\Tools\\paint.exe", then wait "Untitled"
    if not re.search(r'[\\/].*\.(exe|app|lnk|bat|cmd|com)$', app, re.I): return app
    return short(OPENED[app]) if app in OPENED else re.split(r'[\\/]', app)[-1].rsplit('.', 1)[0]
def matching(app, ws):  # the APP's windows, the one in front first; dialogs are windows too. A piece of a word is no match: "word" is not in 1Password
    app = by_path(app)
    theirs_ = [w for w in brought(clean(app).removesuffix('.exe'), ws) if w.get('is_focused')]
    if NAT and clean(app) in OF_WINDOWS and (s := of_windows(clean(app))): return [*theirs_, s]
    try: m = matched(app, ws)
    except Fail:
        if not theirs_: raise
        m = []  # its own window may be gone, or be called otherwise by now
    return [*theirs_, *[w for w in m if w not in theirs_]]
GOES_BY = TMP / 'goes-by.json'  # {a window: [the name under which it was opened, its process]}, where nothing on it says so: cmd is a window of the Windows Terminal
OF_BROWSER = re.compile(r'(ctrl|control|alt|cmd|meta|win)\+|f(1|3|5|6|7|10|11|12)$', re.I)  # keys that mean the browser, and not the page in it
def webhost(name):  # example.com, www.example.com/page, https://example.com -> example.com. '' for what is no address
    h = urllib.parse.urlsplit(name if '://' in name else 'https://' + name).hostname or ''; return h.lower().removeprefix('www.') if HOST.fullmatch(h.lower()) and not re.search(r'\.(exe|app|txt|md|py|docx?|xlsx?|pptx?|pdf|png|jpe?g|csv|json|html?)$', h, re.I) else ''
def pages_in(w):  # the pages that are to be seen in this window of a browser, the largest first: the one it shows, and those that lie in it as a part. An advertisement is one of these: [(address, left, top, right, bottom)], in points of the window
    try: d = [n for n in E.find(w['hwnd'], 'RootWebArea', most=40, by='AutomationId') if 'offscreen' not in n['states'] and n.get('value') and n.get('bounds')]
    except Fail: return []
    o = w['bounds']; return sorted(((n['value'], (b := n['bounds'])['x'] - o['x'], b['y'] - o['y'], b['x'] - o['x'] + b['width'], b['y'] - o['y'] + b['height']) for n in d), key=lambda q: (q[1] - q[3]) * (q[4] - q[2]))
PAGE_IN = {}  # {window: (when, its title without its numbers, the address)}. On a page full of advertisements it takes four seconds to look, and a game asks for its window at every step
def own_tab(w):  # the page that lies in front in a window of pc's own browser, as the browser itself tells it, in a few milliseconds
    if w.get('pid') != browser_pid(): return None
    try: tabs = [t for t in json.loads(net(f'http://127.0.0.1:{PORT}/json', secs=.5).read()) if t.get('type') == 'page']
    except (OSError, ValueError): return None
    return next((t for t in tabs if t.get('title') and w['title'].startswith(t['title'][:60])), None) or next((t for t in tabs if not t.get('title') and w['title'].startswith(re.sub(r'^\w+://(www\.)?', '', t['url'])[:30])), None)
def page_in(w):  # the address of the page that lies in front there
    q = re.sub(r'\d+', '', w['title']); was = PAGE_IN.get(w['id']); now = time.time()
    if was and was[1] == q and now - was[0] < (30 if was[3] else 1.5): return was[2]
    t = own_tab(w); u = t['url'] if t else next((p[0] for p in pages_in(w)), ''); [PAGE_IN.pop(k) for k in list(PAGE_IN)[:-20]]; PAGE_IN[w['id']] = time.time(), q, u, not t; return u
OF_OTHERS = '''(()=>{const k=devicePixelRatio,o=[],A=innerWidth*innerHeight,of=h=>h.split('.').slice(-2).join('.');for(const e of document.querySelectorAll('iframe,ins,[id^=google_ads],[id^=div-gpt-ad]')){const r=e.getBoundingClientRect();if(r.width<20||r.height<20||e.tagName!='IFRAME'&&e.querySelector('iframe')||getComputedStyle(e).visibility=='hidden')continue;let h='';try{h=e.src?new URL(e.src).hostname:''}catch(x){}const ad=/doubleclick|googlesyndication|googleads|adservice|adnxs|amazon-adsystem|taboola|outbrain|criteo|2mdn|adform|pubmatic|rubicon/.test(h)||/google_ads|aswift/.test(e.id);if(!ad&&(r.width*r.height>.3*A||e.tagName=='IFRAME'&&h&&of(h)==of(location.hostname)))continue;o.push([r.left*k,r.top*k,r.right*k,r.bottom*k])}return o})()'''
SHUTS = re.compile(r'\W*(close( ad)?|skip( ads?)?|dismiss|no,? thanks|continue to (the )?(site|page|game)|\u5173\u95ed|\u8df3\u8fc7|schlie\xdfen|fermer|cerrar)\W*', re.I)  # the one thing to press in an advertisement that lies over everything
FIELD = '''(lock=>{const k=devicePixelRatio,W=innerWidth,H=innerHeight,AD=/doubleclick|googlesyndication|googleads|adservice|adnxs|amazon-adsystem|taboola|outbrain|criteo|2mdn|adform|pubmatic|rubicon/,c=[];
const seen=e=>{for(let p=e;p&&p.nodeType==1;p=p.parentElement){const s=getComputedStyle(p);if(s.visibility=='hidden'||s.display=='none'||+s.opacity<.05)return false}return !(+getComputedStyle(e).zIndex<0)};
const look=(d,dx,dy,up)=>{for(const e of d.querySelectorAll('canvas,iframe,frame,embed,object')){const q=e.getBoundingClientRect(),r={left:q.left+dx,top:q.top+dy,right:q.right+dx,bottom:q.bottom+dy,width:q.width,height:q.height};if(r.width<150||r.height<60||r.width*r.height<.02*W*H||!seen(e))continue;
if(/FRAME/.test(e.tagName)){let h='',i=null;try{h=new URL(e.src,location.href).hostname}catch(x){}if(AD.test(h)||/google_ads|aswift/.test(e.id)||r.width*r.height<.1*W*H)continue;try{i=e.contentDocument}catch(x){}if(i&&i.body){const n=c.length;look(i,r.left+e.clientLeft,r.top+e.clientTop,up||e);if(c.length>n)continue}}c.push([up||e,r,r.width*r.height,/FRAME/.test(e.tagName)])}if(!up&&c.some(x=>!x[3]))for(let i=c.length;i--;)if(c[i][3])c.splice(i,1)};  // a drawing before anything that comes from elsewhere: a list that only looks like games may be larger
const box=e=>{const q=e.getBoundingClientRect();return[e,{left:q.left,top:q.top,right:q.right,bottom:q.bottom,width:q.width,height:q.height},q.width*q.height]},fits=x=>x[1].width>=150&&x[1].height>=60&&x[2]>.02*W*H&&x[2]<.92*W*H&&seen(x[0]);
const other=()=>{for(const e of document.querySelectorAll('canvas')){for(let p=e.parentElement;p&&p!==document.body;p=p.parentElement)if(fits(box(p))){if((p.innerText||'').length<600)c.push(box(p));break}}
if(!c.length)for(const e of document.querySelectorAll('[id],[class]'))if([e.id,...String(e.getAttribute('class')||'').split(/\\s+/)].some(n=>/^(the|main|js)?[-_]?(game|board|field|stage|arena|play(field|ground|area)?)[-_]?(area|container|board|field|canvas|wrapper|window|screen|box|frame|grid)?$/i.test(n))){const x=box(e);if(fits(x)&&(e.innerText||'').length<600)c.push(x)}};  // the drawing is put there only when the game begins; or the game is made of plain boxes, and what holds them is called after it
look(document,0,0,null);if(!c.length)other();if(!c.length)return{page:[W*k,H*k]};c.sort((a,b)=>b[2]-a[2]);let r=c[0][1];
if(lock){const s=document.scrollingElement||document.documentElement;if(s.style.overflow!='hidden')s.style.overflow='hidden';if(r.top<-2||r.left<-2||r.bottom>H+2||r.right>W+2){const y=scrollY;c[0][0].scrollIntoView({block:r.height>H?'start':'center',inline:'center',behavior:'instant'});if(scrollY!=y){c.length=0;look(document,0,0,null);if(!c.length)other();c.sort((a,b)=>b[2]-a[2]);r=c[0][1]}}}
let l=r.left,t=r.top,R=r.right,B=r.bottom;for(const x of c.slice(1)){const q=x[1],w=Math.min(R,q.right)-Math.max(l,q.left),h=Math.min(B,q.bottom)-Math.max(t,q.top);if(w>0&&h>0&&w*h>.5*q.width*q.height){l=Math.min(l,q.left);t=Math.min(t,q.top);R=Math.max(R,q.right);B=Math.max(B,q.bottom)}}
l=Math.max(0,l);t=Math.max(0,t);R=Math.min(W,R);B=Math.min(H,B);return R-l>100&&B-t>50?{box:[l*k,t*k,R*k,B*k],page:[W*k,H*k]}:{page:[W*k,H*k]}})'''  # where a page draws by itself: the game is there, and all around it stand its rules, lists and advertisements. LOCK: the page is held, for the same keys that move a figure would push it away
BUTTONS = '''(()=>{const k=devicePixelRatio,o=[];for(const e of document.querySelectorAll('button,[role=button],input[type=button],input[type=submit],a,[onclick],summary')){const r=e.getBoundingClientRect();if(r.width<8||r.height<8||r.bottom<0||r.top>innerHeight)continue;const s=getComputedStyle(e);if(s.visibility=='hidden'||+s.opacity<.05||e.disabled)continue;
if(e.tagName=='A'&&e.href&&!/^(#|javascript:)/i.test(e.getAttribute('href')||'')&&e.href.split('#')[0]!=location.href.split('#')[0])continue;const n=(e.innerText||e.value||e.getAttribute('aria-label')||e.title||'').trim().replace(/\\s+/g,' ');if(n&&n.length<41)o.push([n,r.left*k,r.top*k,r.right*k,r.bottom*k])}return{b:o.slice(0,60),h:innerHeight*k}})()'''  # what can be pressed on a page and leads nowhere else
if MAC: FIELD, OF_OTHERS, BUTTONS = (q.replace('devicePixelRatio', '1') for q in (FIELD, OF_OTHERS, BUTTONS))  # there a window is measured in points of the page
def own_field(w):  # that place in points of the window: (left, top, width, height). The whole page where it draws nothing. None: it is no page of pc's own browser
    if not (t := own_tab(w)) or not (g := asked_page(t, FIELD + '(true)')): return None
    h = w['hwnd']; f = H.frame(h); r = H.W.RECT(); o = H.W.POINT(); H.U.GetClientRect(H.H(h), H.C.byref(r)); H.U.ClientToScreen(H.H(h), H.C.byref(o)); W_, T_ = g['page']; x, y = o.x - f[0], o.y - f[1] + r.bottom - round(T_); a, b, c, d = g.get('box') or (0, 0, W_, T_); return round(x + a), round(y + b), round(c - a), round(d - b)
def shut_advert(w):  # an advertisement that lies over the whole page of pc's own browser: its Close is pressed, and nothing else in it
    import pc_web as W
    if not (t := own_tab(w)) or not (at := asked_page(t, W.OVER)): return False
    try: others = [x for x in json.loads(net(f'http://127.0.0.1:{PORT}/json', secs=1).read()) if x.get('type') == 'iframe' and W.OF_ADS.match(x['url']) and x.get('webSocketDebuggerUrl')]
    except (OSError, ValueError): return False
    for x in others:
        big = asked_page(x, '[innerWidth,innerHeight]') or [0, 0]
        if min(big) > 380 and (z := asked_page(x, W.SHUTS)):
            for k in ('mouseMoved', 'mousePressed', 'mouseReleased'): asked_page(t, '', 'Input.dispatchMouseEvent', type=k, x=at[0] + z[0], y=at[1] + z[1], **({} if k == 'mouseMoved' else {'button': 'left', 'clickCount': 1}))
            time.sleep(.3); return not asked_page(t, W.OVER)
    return False
def own_adverts(t): return asked_page(t, OF_OTHERS) or []  # as adverts(), for a page of pc's own browser: counted from the corner of the page
def page_corner(w, t):  # where in the window that corner is. None when the page does not answer
    if not (h_ := asked_page(t, 'innerHeight*' + ('1' if MAC else 'devicePixelRatio'))): return None
    h = w['hwnd']; f = H.frame(h); r = H.W.RECT(); o = H.W.POINT(); H.U.GetClientRect(H.H(h), H.C.byref(r)); H.U.ClientToScreen(H.H(h), H.C.byref(o)); return o.x - f[0], o.y - f[1] + r.bottom - round(h_)
def asked_page(t, code, method='Runtime.evaluate', **more):  # one question to a page of pc's own browser, beside whoever is at work in it
    import pc_web as W
    try:
        q = W.Wire(PORT, '/' + t['webSocketDebuggerUrl'].split('/', 3)[3], 2); q.send(json.dumps({'id': 1, 'method': method, 'params': more or {'expression': code, 'returnByValue': True}})); end = W.now() + 1.5
        try:
            while W.now() < end:
                if (r := q.read(end)) and (d := json.loads(r)).get('id') == 1: return (d['result'].get('result') or {}).get('value')
        finally: q.shut()
    except (OSError, ValueError, KeyError): pass
def adverts(w):  # where something of others lies in the page: small, and from another website
    p = pages_in(w); area = lambda q: (q[3] - q[1]) * (q[4] - q[2]); return [q[1:] for q in p[1:] if site(urllib.parse.urlsplit(q[0]).hostname or 'x') != site(urllib.parse.urlsplit(p[0][0]).hostname or 'y') and area(q) < .3 * area(p[0])]
def matched(app, ws):
    if NAT and (k_ := load(GOES_BY, {})) and (m := [w for w in ws if k_.get(w['id']) == [clean(app).removesuffix('.exe'), w['pid']]]): return m
    q = clean(app).removesuffix('.exe'); other = load(NAMES, {}).get(q) or KNOWN.get(q); whole = lambda t: re.search(r'(?<!\w)' + re.escape(q) + r'(?!\w)', t); last = lambda t: re.split(r' [-|\u2013\u2014] ', t)[-1]; m = []; by = 'title'
    for by, fits_ in (('id', lambda w: w['id'] == q), ('name', lambda w: short(w) == q), ('name', lambda w: also_called(w) == q), ('other', lambda w: other and other in (short(w), also_called(w))), ('name', lambda w: whole(short(w).replace('-', ' ').replace('_', ' ')) or whole(short(w))), ('name', lambda w: len(q) > 3 and short(w).startswith(q)), ('title', lambda w: bare_title(w) == q), ('title', lambda w: q in re.split(r' [-|\u2013\u2014] ', bare_title(w))), ('title', lambda w: last(clean(w['title'])) != clean(w['title']) and whole(last(clean(w['title']))))):
        if m := [w for w in ws if fits_(w)]: break
    if not m and not is_program(q) and not runs(q):  # a window that only speaks of a program is not that program: the terminal of the agent may be called "Write a letter in Word"
        for fits_ in (lambda w: whole(clean(w['title'])), lambda w: len(q) > 3 and re.search(r'(?<!\w)' + re.escape(q), clean(w['title']))):
            if m := [w for w in ws if fits_(w)]: break
    if not m and NAT and (h_ := webhost(str(app))): m = [w for w in ws if short(w) in BROWSERS and webhost(page_in(w)) == h_]; m = [w for w in m if w['pid'] == browser_pid()] or m; by = 'site' if m else by  # playsnake.org: the window in which that website lies in front
    if by == 'title' and m and NAT:  # "untitled" was the window of an editor a moment ago; now that one has another title, and only a drawing program shows an "Untitled"
        was, seen = MEANT.get(q, (None, ())); same_ = [w for w in m if w['pid'] == was]
        if same_: m = same_
        elif was and any(w['pid'] == was for w in ws) and all(w['id'] in seen for w in m): now_ = [w for w in ws if w['pid'] == was]; raise Fail(f'"{app}" was {short(now_[0])} until now, whose window is called "{now_[0]["title"][:50]}" now; the only one of that name left is {short(m[0])} ("{m[0]["title"][:50]}"). Name the program')
        MEANT[q] = m[0]['pid'], {w['id'] for w in ws}
    if by == 'other': by = 'name'; m = [w for w in m if whole(clean(w['title']))] or m if '.' in q else m
    if NAT and by in ('name', 'id') and m: mine_, ids_ = {w['pid'] for w in m}, {w['id'] for w in m}; m = m if by == 'id' else [w for w in ws if w in m or ids_ & set(owners(w)) or w['pid'] not in mine_ and helper_of(w['pid']) in mine_]  # what hangs on one of its windows belongs to it, whoever shows it and whatever it goes by: apps from the Store have their windows for opening and saving from a program of Windows, and those of LibreOffice Writer are called soffice
    if NAT and by == 'title' and m: ids_, pids = {w['id'] for w in m}, {w['pid'] for w in m}; m = [w for w in ws if w in m or w['pid'] in pids and ids_ & set(owners(w))]  # a dialog belongs to its window, whatever stands on it
    m = [w for w in m if not floats(w)] or m
    if NAT and by != 'id' and len(m) > 1: m = [w for w in m if w['title'].strip() or H.U.GetWindow(w['hwnd'], 4) or not any(v['pid'] == w['pid'] and v['title'].strip() for v in m)] or m  # the picture that a program shows while it starts lies over its window for a moment more, and is gone when it is pressed
    if NAT and by != 'id' and len({w['pid'] for w in m}) > 1: m = [w for w in m if not H.above(w['hwnd'])] or m  # one that runs as administrator can only be looked at: the other one is meant
    if not m: raise Fail(f'no open window matches "{app}". Open: ' + (', '.join(sorted({f"{w['app_name']} ({w['title'][:40]})" for w in ws})) or 'none'), 'NOT_THERE')
    if by == 'name' and short(m[0]) in BROWSERS and len({w.get('pid') for w in m}) > 1 and (own := [w for w in m if (w.get('pid') == browser_pid()) != WHOSE.exists()]): k_ = load(STARTED, {}); m = [w for w in m if w in own or {w['id'], *owners(w)} & k_.keys()]  # the browser of pc, not the one the person is using; the other way round after "pc browser mine". And beside it the windows that pc itself has opened in the other one, open chrome FILE, but never those of the person
    if by == 'title' and len({short(w) for w in m}) > 1 and not any(clean(w['title']) == q for w in m): raise Fail(f'"{app}" stands in the title of several programs: ' + ', '.join(f"{w['id']} is {short(w)} ({w['title'][:40]})" for w in m[:6]) + '. Name the program, or use the id')
    had_ = USED.get(q, (None, (), 0, ()))[1]
    def over(w):  # a small window lying on another one of the same program is a question it is asking: that comes before what is behind it. Not one that only stays there, such as a list of styles: the work may go on behind it
        b = w['bounds']; return (not NAT or not had_ or w['id'] not in had_ or w.get('is_focused') or blocks(w)) and any(v is not w and ws.index(w) < ws.index(v) and (v.get('pid') == w.get('pid') or NAT and v['id'] in owners(w)) and (o := v['bounds'])['width'] * o['height'] > 1.3 * b['width'] * b['height'] and o['x'] - 20 <= b['x'] and o['y'] - 20 <= b['y'] and b['x'] + b['width'] <= o['x'] + o['width'] + 20 and b['y'] + b['height'] <= o['y'] + o['height'] + 20 for v in m)
    if by != 'id': m = [w for w in m if not foreign(w)] or m  # others work in theirs
    was, had, at_, home = USED.get(q, (None, (), 0, ())); was = None if time.time() - at_ > 180 else was if any(w['id'] == was for w in m) else next((i for i in home if any(w['id'] == i for w in m)), None)
    m = sorted(m, key=lambda w: (not over(w), not (w.get('is_focused') and (not was or w['id'] == was or w['id'] not in had)), w['id'] != was, not w.get('is_focused')))
    if NAT and IN_PY[0]:  # a program stays with the window it works in. When that has gone, the next one of this name is somebody else's: the game was one window of the browser, and behind it lies the mail of the person
        l = L.me(); at = l.__dict__.setdefault('at', {}); old = at.get(q)
        if old and m[0]['id'] in old[1] and all(w['id'] != old[0]['id'] for w in ws) and getattr(CLAIMED.get(m[0]['id']), 'agent', 0) != l.agent: raise Fail(f'"{old[0]["title"][:60]}" has closed. What is left of {app} was open beside it, "{m[0]["title"][:60]}": name it by its title if that one is meant', 'NOT_THERE')
        at[q] = m[0], {v['id'] for v in ws} - {m[0]['id'], *owners(m[0])}
    return m
TABBED = 'notepad', 'explorer', 'windowsterminal'  # Windows 11: Notepad, the File Explorer and the Terminal keep several documents, folders and shells in one window
def tabs_in(w): return [{**n, 'nth': i} for i, n in enumerate(n for n in tree(w) if n['role'] == 'tab' and n.get('cls') == 'ListViewItem' and n.get('ref_id') and n.get('name'))] if WIN and NAT and short(w) in TABBED else []  # the tabs of a ribbon or of a page are others
def of_tab(n): return re.sub(r'[.\u3002]\s[^.\u3002]*[.\u3002]?$', '', n['name'])  # what lies in it: Notepad calls the tab "letter.txt. Modified."
def on_tab(n, q): return q in (clean(n['name']), clean(of_tab(n)))
def tab_named(app):  # (the window, the tab) of a document that lies behind another one: the title of the window names only the one in front. None: there is none of that name
    if not WIN or not NAT: return None
    q = clean(re.split(r'[\\/]', str(app))[-1]); got = [(w, n) for w in windows() if not foreign(w) and (short(w) != 'explorer' or q in map(clean, H.titles_in(w['hwnd'], 'ShellTabWindowClass'))) for n in tabs_in(w) if on_tab(n, q)]
    if len(got) > 1: k = [w['id'] + n['name'] for w, n in got]; raise Fail(f'{len(got)} tabs are called "{app}". Bring the one that is meant to the front: ' + ', '.join(f'click {w["id"]} "{n["name"]}{"#" + str(k[:i].count(k[i]) + 1) if k.count(k[i]) > 1 else ""}"' for i, (w, n) in enumerate(got)))
    return got[0] if got else None
def anew(w): return next((v for v in windows() if v['id'] == w['id']), None)  # this window as it is now, None when it has gone
def to_tab(w, n):  # its tab is brought to the front, as a person does it. The window as it is then
    E.act(n['ref_id'], 'select'); end = time.time() + 1.5
    while (v := anew(w)) and not any(x['nth'] == n['nth'] and 'selected' in x['states'] for x in tabs_in(v)) and time.time() < end: nap(.02)
    H.settle(.02, .3); return anew(w)
def from_tab(app): got = tab_named(app); return to_tab(*got) if got else None  # such a document goes by its name all the same. None: there is none
TABS_OF = TMP / 'tabs-of.json'  # {a window of Notepad: [its process, what lay in it before the work began or came back by itself, the files that were opened in it from here]}
def lay_in(w): k = load(TABS_OF, {}).get(w['id']); return k[1:] if k and k[0] == w['pid'] else None
def lies_in(w, theirs, mine): k = load(TABS_OF, {}); k.pop(w['id'], None); store(TABS_OF, {**dict(list(k.items())[-30:]), w['id']: [w['pid'], theirs, mine]})
A_FILE = re.compile(r'\.[a-z]\w{0,7}$', re.I)
def ours_in(w, t):  # which of these tabs have come up during the work. What lay there before it, or came back by itself, is the person's. So is a file that was neither opened nor written from here: they may have opened it there meanwhile
    theirs, mine = lay_in(w) or ([], []); theirs = [*theirs]; mine = {clean(x) for x in mine} | {clean(re.split(r'[\\/]', f)[-1]) for f in load(WRITTEN, {})}; new = came_up(w); out = []
    for n in t:
        if (q := of_tab(n)) in theirs: theirs.remove(q)
        elif clean(q) in mine or new and (short(w) != 'notepad' or not A_FILE.search(q)): out.append(n)
    return out
def a_page(w, was, f):  # the Notepad of Windows 11 brings back what lay in it when it was closed, saved or not. Whoever opens it to write wants an empty page: typed into the old one, it would be part of an old text. WAS: what lay in the windows that were open before. F: a file was opened. (the window as it is now, what to say about it)
    t = tabs_in(w); its = lambda: anew(w) or w; all_ = lambda ns: [of_tab(n) for n in ns]
    if not t: return w, ''  # an older one: a window for every document
    end = time.time() + 1
    while time.time() < end and w['id'] not in was:  # they come back one after the other
        nap(.05, True); k = tabs_in(its())
        if len(k) == len(t): break
        t = k
    on = next((n for n in t if 'selected' in n['states']), t[-1]); old = lay_in(w) or (was.get(w['id'], []), [])
    if w['id'] in was:
        if f and of_tab(on) not in was[w['id']]: lies_in(w, old[0], [*old[1], of_tab(on)])
        return w, ''
    behind = lambda ns: ', '.join(f'"{x[:40]}"' for x in all_(ns)[:6]) + (f' and {len(ns) - 6} more' if len(ns) > 6 else '')
    if not f and (A_FILE.search(of_tab(on)) or any(c.get('value') for c in tree(its()) if str(c.get('cls') or '').startswith('RichEdit'))):
        b = next((c for c in tree(its()) if c.get('aid') == 'AddButton' and c.get('ref_id')), None); E.act(b['ref_id'], 'press') if b else H.press(w['hwnd'], 'ctrl+n'); end = time.time() + 2; lies_in(w, all_(t), [])
        while time.time() < end and len(tabs_in(its())) <= len(t): nap(.03, True)
        H.settle(.05, .5); return its(), f'. This is an empty page: Notepad has brought back what lay in it the last time as well, {behind(t)}. That goes by its name'
    rest = [n for n in t if n is not on]; lies_in(w, all_(rest), [of_tab(on)] if f else []); return its(), f'. What lay in it the last time has come back as well and goes by its name: {behind(rest)}' if rest else ''
def tab_shut(w, n, app, discard):  # one document of several in this window: it alone is closed
    if 'selected' not in n['states'] and not (w := to_tab(w, n)): return
    t = tabs_in(w); k = len(t); b = next((x['bounds'] for x in t if x['nth'] == n['nth']), n['bounds']); x = next((c for c in tree(w) if c.get('aid') == 'CloseButton' and c.get('ref_id') and b['x'] < c['bounds']['x'] < b['x'] + b['width'] and b['y'] <= c['bounds']['y'] < b['y'] + b['height']), None) if short(w) != 'notepad' else None  # Notepad has a dot there as long as something is not saved
    def go(): E.act(x['ref_id'], 'press') if x else H.press(w['hwnd'], 'ctrl+shift+w' if short(w) == 'windowsterminal' else 'ctrl+w')
    keeps_not(w, False) or go(); begun = time.time(); said = 0; again = not x; looks = 0  # it may be asking already
    while time.time() < begun + 5:
        nap(.04, True)
        try:
            if not (v := anew(w)) or 0 < len(t := tabs_in(v)) < k: return
            no = keeps_not(v, False); looks += 1
            if no and discard and time.time() - said > .6: E.act(no['ref_id'], 'press'); said = time.time()
        except Fail: continue  # it is just closing
        if no and not discard:
            H.press(w['hwnd'], 'escape'); end = time.time() + 1
            while time.time() < end and (v := anew(w)) and keeps_not(v, False): nap(.04, True)
            H.settle(.2, .8); raise Fail(f'"{of_tab(n)}" is not saved. pc close {app} discard throws it away; or save it first', sent=True)  # as long as that question is fading away the window takes no key
        if again and not no and not said and looks > 3 and time.time() - begun > .8 and any(x['nth'] == n['nth'] and 'selected' in x['states'] and of_tab(x) == of_tab(n) for x in t): again = False; go()  # one that was just fading away has swallowed the keys
    raise Fail(f'"{of_tab(n)}" is still open', sent=True)
def shut_tabs(w, n, app, discard):  # Windows 11 holds several documents in one window. Only the one that was named is closed, or what has come up during the work. '' when the window may go as a whole. N: the tab that was named, where it lies behind another one
    t = tabs_in(w); q = clean(app).removesuffix('.exe'); last = re.split(r' [-|\u2013\u2014] ', w['title'])
    if not t: return ''
    all_ = not n and (q in (w['id'], short(w), also_called(w), KNOWN.get(q)) or is_program(q) or load(GOES_BY, {}).get(w['id'], [''])[0] == q or len(last) > 1 and clean(last[-1]) == q)
    if not n and not all_: n = next((x for x in t if 'selected' in x['states']), None)  # the title of the window has named it
    mine = ours_in(w, t)
    if n and n['nth'] not in [x['nth'] for x in mine]: raise Fail(f'"{of_tab(n)}" was open before the work began: the person closes it')
    if len(t) < 2 and short(w) != 'notepad' or not n and (short(w) != 'notepad' or not mine): return ''
    for i in range(1 if n else len(mine)):
        v = anew(w); t = tabs_in(v) if v else []; x = n or next(iter(ours_in(v, t) if v else ()), None)
        if not x: break
        tab_shut(v, x, app, discard)
    v = anew(w); t = tabs_in(v) if v else []; theirs = [*(lay_in(w) or ([],))[0]]
    if t and all_ and came_up(w) and all(of_tab(x) in theirs for x in t): return ''  # only what Notepad has brought back lies in it now, and that it keeps by itself for the next time
    return 'ok' + (f': only {"that" if n else "what came up with the work"}. The window stays, with ' + ', '.join(f'"{of_tab(x)[:40]}"' for x in t[:4]) + (' ..' if len(t) > 4 else '') if t else '')
def window(app):
    try: return matching(app, windows())[0]
    except Fail as e:
        if e.code == 'NOT_THERE' and (w := from_tab(app)): return w
        q = clean(app).removesuffix('.exe'); p = next((a for a, _, n in H.processes() if n.lower() == q + EXE and time.time() - H.born(a) < 40 and not (MAC and a in H.S.SHOWN)), None) if NAT and e.code == 'NOT_THERE' and runs(q) else None  # on a Mac a program goes on when its last window is closed
        if not p: raise
        end = time.time() + 20; did = H.cpu(p), H.io(p); last = time.time()  # it has just been started, and its window is still on its way
        while time.time() < end and H.alive(p):
            wanted(); nap(.1, True)
            try: return matching(app, windows())[0]
            except Fail: pass
            now = H.cpu(p), H.io(p); last = time.time() if now[0] > did[0] or now[1] - did[1] > 20000 else last; did = now
            if time.time() - last > 1: break  # it does nothing: its window was closed a moment ago, and it only stays behind, as Photos and many others do
        raise
def around(app, ws):  # of these windows of a program those in which a step may do something: the one that is worked in, what belongs to it, and what has just come up. Not the other documents: a button that is missing here is not looked for in a letter that somebody else has open
    if not NAT or len(ws) < 2: return ws
    a = ws[0]; ids = {a['id'], *owners(a)}; had = USED.get(clean(app).removesuffix('.exe'), (None, None, 0, ()))[1]
    return [w for w in ws if w['id'] in ids or ids & set(owners(w)) or had and w['id'] not in had]  # that one is in front says nothing: the person may just be writing in it
def same(app):  # for the next step in the same program: the window as just listed, if that was a moment ago
    if NAT: return window(app)  # a list costs nothing here, and one that is a moment old may lack the dialog that just came up
    try: return matching(app, SEEN)[0] if time.time() - SEEN_AT < 2 else window(app)
    except Fail: return window(app)
PARTLY = set()  # windows of which only a part could be read in time
SLUGS, SLOW = set(), {}  # windows that need half a second or more to say what is in them, such as a map that is being drawn all the time; and what they said: {window: [its picture, its controls, when, its place, since when it looks like that]}
def as_before(w):  # such a window is not asked again for every step. As long as it looks the same, the same is in it; where only a field or a box looks different, that one alone is asked. None: it has to be read
    s = SLOW.get(w['hwnd'])
    if not s or E.popups(w['pid']) or MAC and s[2] - s[4] < 3 and time.time() - s[2] > .8: return None  # a page that has just come is drawn before it tells what is in it: only what is said 3 seconds later is taken for all
    try:
        import numpy as np, pc_live as V
        im = look(w); area = lambda n: n['bounds']['width'] * n['bounds']['height']; o = w['bounds']; again = {}; new = []
        if time.time() - s[2] > 90 or im.size != s[0].size or s[3] != (o['x'], o['y']): raise LookupError
        d = np.abs(np.asarray(im).astype(np.int16) - np.asarray(s[0]).astype(np.int16)).max(2) > 24
        for x, y, b, h in V.boxes(d, 1, 0, 3) if d.any() else ():
            if b < 3 and h > 4 * b and h < 48: continue  # the cursor, blinking
            X, Y = o['x'] + x + b / 2, o['y'] + y + h / 2; c = min((n for n in s[1] if n.get('ref_id') and n.get('bounds') and n['bounds']['x'] - 4 <= X < n['bounds']['x'] + n['bounds']['width'] + 4 and n['bounds']['y'] - 4 <= Y < n['bounds']['y'] + n['bounds']['height'] + 4), key=area, default=None)
            if not c or c['role'] in ('group', 'document', 'table', 'list', 'tree', 'tablist', 'tab', 'toolbar', 'image') or b * h > 1.5 * area(c) or min(b, h) > 60 or len(new) > 8 or E.hits(c['ref_id'], int(X), int(Y)) is False: raise LookupError  # something else is there now: a question lies over a large text, or another tab was chosen
            again[id(c)] = c; new.append((x, y, x + b, y + h))
        for c in again.values(): now = E.now(c['ref_id']); c.update({k: now[k] for k in ('value', 'states', 'bounds')})
        if new: s[0] = s[0].copy(); [s[0].paste(im.crop(q), q[:2]) for q in new]  # only what was asked again. With all of the new picture a question that fades in would be a little brighter each time, and never something new
        return [dict(n) for n in s[1]]
    except (LookupError, TypeError, OSError, Fail): SLOW.pop(w['hwnd'], None); return None
def slow_to_tell(w, took):
    k = w['hwnd'], (w['app_name'], w.get('cls'))
    if took > .25 and short(w) not in BROWSERS: SLUGS.update(k)
    elif WIN and took < .12: SLUGS.difference_update(k)  # it only took its time while it was starting
    len(SLUGS) > 300 and SLUGS.clear()
def sluggish(w): return w['hwnd'] in SLUGS or (w['app_name'], w.get('cls')) in SLUGS  # what it says is kept as long as it looks the same. Its next window will take its time as well
def coming(w, end=1e99): return MAC and sluggish(w) and time.time() < min(end, H.LAST[0] + 2.4)  # on a Mac a page that has just been called for is drawn before it tells what is in it. So long a name is not taken from the picture: there it is only the label of the switch that is meant
def flat(n, out, inside=''):  # inside: the name of the box around it, for a field that has no name of its own
    if n.get('role') not in ('window', 'application') and (n.get('name') or n.get('value') or n.get('ref_id')): out.append(n); n['inside'] = inside
    for c in n.get('children') or []: flat(c, out, n['name'] if n.get('name') and n['role'] == 'group' else inside)
    return out
IN_SIGHT = {} if WIN else {'view': 'screen'}  # how a window is asked for what can be seen of it and nothing else: of a long page that takes hundredths of a second, and all of it one or two. On Windows not tried yet
def tree(w, page=None, view='useful'):
    if NAT and page in (None, 'focused'):
        if not page and mute(w): raise Fail('its controls cannot be read right now', 'TIMEOUT')
        t0 = time.time()
        try:
            if page: return labelled([n] if (n := E.focused()) else [], page)
            if (was := as_before(w)) is not None: return was
            pic = look(w) if sluggish(w) and not w.get('minimized') else None; t1 = time.time(); got = E.tree(w['hwnd']) if view == 'useful' else E.tree(w['hwnd'], view=view); slow_to_tell(w, time.time() - t1); cut_ = getattr(got, 'cut', ''); (PARTLY.add if cut_ else PARTLY.discard)(w['id']); r = labelled(got, page); seen_controls(w, r)
            if pic and sluggish(w) and not cut_ and len(r) < 1500 and (view == 'useful' or not any(n['role'] == 'document' for n in r)) and not seen_change(pic, look(w)): s = SLOW.pop(w['hwnd'], None); SLOW[w['hwnd']] = [pic, [dict(n) for n in r], time.time(), (w['bounds']['x'], w['bounds']['y']), s[4] if s and not seen_change(s[0], pic) else t0]; len(SLOW) > 8 and SLOW.pop(next(iter(SLOW)))
            return r
        except Fail as e:
            if e.code == 'TIMEOUT' and not page and time.time() - t0 > 3: len(MUTE) > 40 and MUTE.clear(); k = w['hwnd'], w['title']; at, n = MUTE.get(k, (0, 0)); MUTE[k] = time.time(), n + 1 if time.time() - at < 90 else 1
            raise
    a = {'app': w['app_name']} if page == 'menubar' else {'window_id': w['id']}
    return labelled(flat(ad('snapshot', include_bounds=True, max_depth=60, timeout_ms=8000, surface=page, **a)['tree'], []), page)
def labelled(t, page):
    if NAT and page != 'focused':  # a flat list, each with the place of the box around it
        for n in t: up = t[n['up']] if n.get('up') is not None else {}; n['inside'] = up['name'] if up.get('role') == 'group' and up.get('name') else up.get('inside', ''); n['on'] = up.get('role') in ('button', 'menubutton', 'switch'); n['entry'] = n['up'] if up.get('role') in ('treeitem', 'option') else up.get('entry'); n['told'] = n['role'] in ('cell', 'row') or up.get('told', False)  # it stands in a table
        t = [n for n in t if n['role'] not in ('window', 'application') and (n.get('name') or n.get('value') or n.get('ref_id'))]
    says = None
    for i, n in enumerate(t):
        n['page'] = page
        if n['role'] == 'combobox' and not n.get('value') and 'depth' in n:  # what it shows is an entry inside it
            inner = []
            for c in t[i + 1:i + 60]:
                if c['depth'] <= n['depth']: break
                if c['role'] in ('option', 'listitem') and c.get('name'): inner.append(c)
            if one := next((c for c in inner if 'selected' in c['states']), inner[0] if len(inner) == 1 else None): n['value'] = one['name']
        own = n.get('own'); bare_ = NAT and not own and not n.get('name') and n['role'] in ('button', 'checkbox', 'switch') and (n.get('bounds') or {}).get('width', 99) < 60  # a box that the program draws itself says neither what it is called nor whether it is on
        if not own and not bare_ and (n.get('name') and clean(n['name']) not in GENERIC and not (n['role'] == 'combobox' and n['name'] == n.get('value')) or n['role'] not in ('combobox', 'textfield', 'spinbutton', 'incrementor', 'slider')): continue
        b = n.get('bounds') or {}; found = None
        if b.get('width') and 'offscreen' not in (n.get('states') or []):
            if says is None: says = [c for c in t if c['role'] == 'statictext' and not c.get('on') and (c.get('name') or '').strip() and len(c['name']) < 60 and (c.get('bounds') or {}).get('width')]
            mid = b['y'] + b['height'] / 2; top = 0
            for c in says:
                if c.get('told') and not n.get('told'): continue  # a table gives names to its own fields: this one lies over it, in a box
                if c.get('entry') not in (None, n.get('entry')): continue  # what stands in an entry of a list is no label for what lies outside of it: in the Finder a file would be called like the folder on its left
                o = c['bounds']; h = o['height']
                if o['y'] <= mid <= o['y'] + h and -4 <= (gap := b['x'] - o['x'] - o['width']) < 14 * h or 0 <= mid - o['y'] - h / 2 < .8 * h and -b['width'] < b['x'] - o['x'] - o['width'] < 0 and o['x'] < b['x'] and (gap := 0) == 0: fit = 3 - gap / (14 * h)  # before it, on the same line
                elif -.3 * h <= (gap := b['y'] - o['y'] - h) < 1.2 * h and o['x'] < b['x'] + b['width'] / 2 and o['x'] + o['width'] > b['x']: fit = 2.9 if abs(o['x'] - b['x']) < 4 and gap < .7 * h else 2 - gap / (2 * h) - abs(o['x'] - b['x']) / 2000  # above it. Close above it and at the same edge is as good as before it: what stands far to the left belongs to another column
                else: continue
                if bare_ and (gap > 1.2 * h or fit < 2.9 or c['name'].strip()[-1:] not in ':：'): continue
                if c['name'].strip()[-1:] in ':：': fit += .5
                if fit > top: found, top = c, fit
        elif i and t[i - 1].get('role') == 'statictext' and not n.get('inside'): found = t[i - 1]
        if own:
            if found: n['value'], n['role'] = n['name'], 'combobox'  # what is written in it is what it is set to
            else: del n['own']
        n['name'] = (found or {}).get('name') or n.get('name') or ('' if not bare_ else None)  # goes by the label written beside it
    return t
def pages(w, menus=False):  # an open menu or panel, and on a Mac the menu bar
    if NAT: return [n for h in E.popups(w['pid']) if h != w['hwnd'] for n in labelled(E.tree(h), 'menu')]
    try: k = [s.get('kind') or s.get('type') or s.get('surface') for s in (ad('list_surfaces', window_id=w['id']) or {}).get('surfaces', [])]
    except Fail: k = []
    out = []
    for p in [p for p in dict.fromkeys(k) if p in (('menu', 'popover') if WIN else ('menu', 'sheet', 'alert', 'popover'))] + ['menubar'] * menus:
        try: out += tree(w, p)
        except Fail: pass
    return out
def controls(w, menus=False):
    p = pages(w, menus)
    try: return p + tree(w)
    except Fail:
        if p: return p
        raise
ALIKE = str.maketrans({'\u2018': "'", '\u2019': "'", '\u201c': '"', '\u201d': '"', '\u201e': '"', '\u00ba': '\u00b0', '\u02da': '\u00b0', '\u00d7': 'x', '\u00a0': ' ', '\u202f': ' ', '\u2009': ' '})  # signs nobody can tell apart on the screen
def clean(s): return re.sub(r'\s+', ' ', re.sub(r'[\u2010-\u2015]', '-', re.sub(r'^\s*[\u2022\u25e6\u25aa]\s+|[\u200e\u200f]|&(?=\w)|\.\.\.|\u2026|\t.*$', '', str(s or ''))).translate(ALIKE)).strip().rstrip(':：').lower()
NOT = {"don't", 'dont', 'not', 'no', 'never', 'without', 'all', 'everything', 'everywhere', 'others', 'anyway', 'force', 'permanently', 'forever', 'alle', 'alles', 'tout', 'tous', 'toutes', 'todo', 'todos', 'todas', 'tutti', 'tutto', 'все', 'off', 'disable', 'stop', 'cancel', 'deny', 'block', 'delete', 'remove', 'nicht', 'kein', 'keine', 'ne', 'pas', 'non', 'não', 'не'}
def near(n, t):  # how well the name on the screen fits the one asked for, 0 to 3. One that says the opposite never fits, nor one with another number
    if t == n: return 3
    if t.replace(' ', '') == n.replace(' ', ''): return 2.4
    if len(n) < (3 if n.isascii() else 2): return 0
    a, b = re.findall(r"[\w']+", n), re.findall(r"[\w']+", t)
    if len(b) < 9 and (set(b) - set(a)) & NOT or re.search('不|勿|禁|停|全部|所有|すべて|全て|모두|取消|删|刪|关闭|關閉|未|无|無|しない|(?<!\\w)안(?!\\w)', t.replace(n, '') if n in t else ''): return 0
    if re.search(r'(?<!\w)' + re.escape(n) + r'(?!\w)', t) if n.isascii() else n in t: return 2 if t.startswith(n) else 1.5
    if set(n.split()) <= set(t.split()): return 1.2
    # a slip in typing or reading: as many words, each beginning alike and nearly the same
    def slip(x, y): import difflib; end = lambda s: re.sub(r'(e?d|ing|ers?|e)$', '', s); return x == y or len(x) > 3 and x[0] == y[0] and end(x) != end(y) and difflib.SequenceMatcher(None, x, y).ratio() >= .8
    return .9 if a and len(a) == len(b) and re.findall(r'\d+', n) == re.findall(r'\d+', t) and all(map(slip, a, b)) else 0
def pick(items, name): return best(items, name)[0]
HINT = [(), 0]  # which kinds are more likely to be meant, and by how much: whoever says double means an entry of a list or a tree, and no button of the same name. One click on it goes there in a tree, in a list it only marks it
ENDINGS = {}  # which endings of file names Windows knows. Those it hides unless it is told otherwise: letter.docx is shown as "letter"
def as_shown(n):  # how a list of files shows a file of that name then; None when that is no file name
    m = re.fullmatch(r'(.*[^\s.].*)\.(\w{1,5})', n)
    if not m or not WIN: return None
    if m[2] not in ENDINGS:
        import winreg
        try: winreg.CloseKey(winreg.OpenKey(winreg.HKEY_CLASSES_ROOT, '.' + m[2])); ENDINGS[m[2]] = True
        except OSError: ENDINGS[m[2]] = False
    return m[1] if ENDINGS[m[2]] else None
KINDS = {}
def kind_of(ending):  # what a list of files says under Type for one with that ending, in the language of this Windows. No such file has to exist
    if ending not in KINDS:
        import ctypes; from ctypes import wintypes as W
        class Info(ctypes.Structure): _fields_ = [('icon', ctypes.c_void_p), ('place', ctypes.c_int), ('what', W.DWORD), ('name', W.WCHAR * 260), ('kind', W.WCHAR * 80)]
        i = Info(); ask = ctypes.WinDLL('shell32').SHGetFileInfoW; ask.argtypes = [W.LPCWSTR, W.DWORD, ctypes.c_void_p, W.UINT, W.UINT]; ask.restype = ctypes.c_size_t
        KINDS[ending] = i.kind if ask(f'x.{ending}', 0x80, ctypes.byref(i), ctypes.sizeof(i), 0x410) else ''
    return KINDS[ending]
ROWS = ('option', 'listitem', 'row', 'treeitem', 'dataitem')
def cells_of(t, c):  # what stands in the other columns of a row: [(the column as the program calls it, text)]
    b = c['bounds']; plain_ = lambda s: re.sub('[\u200e\u200f\u202a-\u202e\u2066-\u2069]', '', str(s or '')).strip(); r = []
    for o in t:
        q = o.get('bounds') or {}; s = plain_(o.get('value') or o.get('name'))
        if o is not c and o['role'] in ('textfield', 'statictext', 'cell') and q.get('width') and q['x'] >= b['x'] - 2 and q['y'] >= b['y'] - 2 and q['y'] + q['height'] <= b['y'] + b['height'] + 2 and q['x'] < b['x'] + b['width'] and clean(s) not in ('', clean(c.get('name'))): r.append((o.get('aid') or '', s))
    return r
def other_kind(t, c, name):  # the file that is shown under this name is of another kind than the ending that was asked for: its kind, or '' when it may be the one
    kind = kind_of(clean(name).rsplit('.', 1)[1]); says = next((s for a, s in cells_of(t, c) if a == 'System.ItemTypeText'), ''); return says if kind and clean(says) not in ('', clean(kind)) else ''
def only_a_file(w, name): return WIN and bool(re.search(r'\S\.\w{1,8}$', name)) and any(c.get('cls') == 'UIItemsView' and c.get('win') == w['id'] for c in LOOKED_AT)  # can NAME only be a file of the list that this window was just seen to have? Then it is in none of its menus, and whether it is there the list itself says
def manages_files(w): return short(w) == 'explorer' if WIN else short(w) in getattr(H, 'FILES', ())  # is it the window of a file manager?
def among_files(w, n): return WIN and (n.get('cls') == 'UIItem' or n.get('role') == 'option' and w.get('cls') in ('Progman', 'WorkerW'))  # an entry of a list of files on Windows: in the File Explorer, in the windows for opening and saving, on the desktop
def the_file(app, w, n, name):  # Windows hides the endings: two files may be shown under one name, or the one that is there is of another kind. (the one that is meant, its number among those of that name). The column Type tells it where there is one; whatever that leaves open is asked, for the wrong file would be gone
    its, ending, stem = str(n.get('name') or ''), lambda s: re.search(r'\S\.\w{1,8}$', s), lambda s: clean(re.sub(r'(?<=\S)\.\w{1,8}$', '', s))
    another = clean(its) != clean(name) and (not MAC or clean(its) != stem(name) if ending(name) else stem(its) != clean(name)) if n.get('role') in (*ROWS, 'cell') or DRAGS[0] and n.get('role') != 'word' else ending(name) and ending(its) and same_words(its) != same_words(name)  # the Finder may hide an ending. Only an ending may be left away: "photos 2023" is not photos. And "Open box" is a button on the note about what was moved last, and not the folder box
    short_ = as_shown(clean(name))
    if another and (a_file(w, name) or among_files(w, n) and ending(name) and clean(its) != short_): raise Fail(f'there is no "{name}" in {app}, only "{its}". If that is the one, call it so', 'NOT_THERE')
    if not NAT or not short_ or n.get('role') not in ROWS or not n.get('ref_id') or clean(n.get('name')) != short_: return n, 0
    t = tree(w); rows = [c for c in t if c['role'] == n['role'] and c.get('ref_id') and clean(c.get('name')) == short_ and 'offscreen' not in (c.get('states') or []) and (c.get('bounds') or {}).get('width')] or [n]
    others = [other_kind(t, c, name) for c in rows]; may = [i for i, s in enumerate(others) if not s]; its = n['name']
    if not may: ending = clean(name).rsplit('.', 1)[1]; raise Fail(f'there is no "{name}" in {app}: what is shown as "{its}" there is ' + ' and '.join(f'"{s}"' for s in dict.fromkeys(others)) + f', and .{ending} is "{kind_of(ending)}". If it is meant all the same, call it "{its}"', 'NOT_THERE')
    if len(may) > 1 and FIRST_ONE[0]: LOOKED_AT.extend(t); raise Fail(f'{len(may)} files are shown as "{its}" in {app}, for Windows hides their endings: ' + ', '.join(f'"{its}#{i + 1}" {beside_what(rows[i])}' for i in may[:9]) + '. Say which one')
    return {**rows[may[0]], **({'win': n['win']} if 'win' in n else {})}, may[0] + 1 if len(rows) > 1 else 0
def best(items, name):
    n = clean(name); found, top = None, 0; file_ = as_shown(n)
    for i in items:
        t = clean(i.get('name') or (i.get('value') if i.get('role') == 'combobox' else ''))  # a list without a name goes by what it shows
        if not t and not i.get('inside') or t == 'system' and i.get('role') in ('menu', 'menuitem') and (i.get('bounds') or {}).get('width', 0) <= 40: continue  # the little picture in the corner of every window is called System, and nobody means that
        s = max(near(n, t) if t else 0, 2.5 if clean(i.get('inside')) == n and i['role'] == 'textfield' else 0, 2.8 if file_ and t == file_ and i.get('role') in ('option', 'listitem', 'row', 'cell', 'dataitem', 'treeitem') else 0)
        if not s: continue
        st = i.get('states') or []; s += .3 * bool({'Click', 'SetValue', 'Toggle', 'Select', 'Expand'} & set(i.get('available_actions') or [])) + .1 * bool(i.get('page')) - .6 * ('disabled' in st) - .4 * ('offscreen' in st) - .3 * ('readonly' in st and i.get('role') in ('button', 'group', 'option', 'listitem')) + HINT[1] * (i.get('role') in HINT[0]) - .001 * len(t) + .0005 * (i.get('name') == name)  # of README.txt and readme.txt the one that is spelled like that
        if s > top: found, top = i, s
    return found, top

# ---- reading a picture, for programs that show no controls
LOOK = [None, 0, None]  # the window, when, and the picture that was taken last: for whoever needs a piece of it right afterwards
def look(w=None):  # what a window shows, as large as the window, so that a point in it is a point in the window
    from PIL import Image
    if not NAT: return Image.open(shot(w)).convert('RGB')
    if w and LOOK[0] == w['id'] and time.time() - LOOK[1] < .05 and H.LAST[0] < LOOK[1] - .05: return LOOK[2]  # taken in this very moment
    if clear_ := w and E.clear(w['hwnd'], True): f = H.frame(w['hwnd']); x, y = f[2:]; raw = H.region(*f)  # from the screen, twice as fast as when the program has to draw it
    else: x, y, raw = H.picture(w and w['hwnd'])
    im = Image.frombuffer('RGB', (x, y), raw, 'raw', 'BGRX', 0, 1); z = w and (int(w['bounds']['width']), int(w['bounds']['height']))
    if w: FINE[0] = H.U.GetDpiForWindow(w['hwnd']) or 96
    im = im if not w or im.size == z else im.resize(z)
    if w and not clear_:  # drawn by the program itself, its picture lacks the list or menu that hangs out of it
        for h in reversed(E.popups(w['pid'])): f = H.frame(h); im = im.copy(); f[2] > 0 < f[3] and im.paste(piece(*f), (int(f[0] - w['bounds']['x']), int(f[1] - w['bounds']['y'])))
    LOOK[:] = w and w['id'], time.time(), im; return im
def in_view(w): return not WIN or E.clear(w['hwnd'])  # is what look() gives this window and nothing else? Everywhere but on Windows a window has a picture of its own, whatever lies over it: the bar of a desktop always lies over a window as large as the screen
def piece(x, y, b, h): from PIL import Image; return Image.frombuffer('RGB', (b, h), H.region(x, y, b, h), 'raw', 'BGRX', 0, 1)  # of the screen, as it looks now
def one_line(p):  # what stands in this picture, or in this place of the screen, where no more than one line is. '' when there is none
    p = piece(*(int(p[k]) for k in ('x', 'y', 'width', 'height'))) if isinstance(p, dict) else p; f = getattr(getattr(H, 'S', None), 'one_line', None); return f(p.convert('L')) if f else ' '.join(q['name'] for q in words(p) if not q.get('part')).strip()
def numbered(w, im):  # a picture of the window with a number on everything that can be pressed: pc click APP '#12'
    from PIL import ImageDraw
    o = w['bounds']; im = im.copy(); d = ImageDraw.Draw(im); z = im.width / o['width']; inside_ = lambda n: 0 <= n['at'][0] < o['width'] and 0 <= n['at'][1] < o['height']
    t = [{'name': n.get('name') or n['role'], 'at': (int(n['bounds']['x'] - o['x'] + n['bounds']['width'] / 2), int(n['bounds']['y'] - o['y'] + n['bounds']['height'] / 2))} for n in controls(w) if n.get('ref_id') and (n.get('bounds') or {}).get('width', 0) > 3 and 'offscreen' not in (n.get('states') or [])] or reads(w); t = [n for n in t if inside_(n)][:150]
    from pc_look import letters
    font = letters(max(12, round(12 * z * (H.U.GetDpiForWindow(w['hwnd']) / 96 if NAT else 1))))
    for i, n in enumerate(t, 1): x, y = (v * z for v in n['at']); l, u, r, e = d.textbbox((x, y), str(i), font=font, anchor='mm'); d.rectangle((l - 4, u - 3, r + 4, e + 3), fill=(230, 0, 90)); d.text((x, y), str(i), fill='white', font=font, anchor='mm')
    store(TMP / 'marks.json', {'window': w['id'], 'size': [int(o['width']), int(o['height'])], 'marks': [{'name': n['name'], 'at': n['at']} for n in t]}); return im
VIEWS = TMP / 'views.json'  # what an agent got to see of a window last: how large that was, and where its pieces lie on the picture: [left, top, right, bottom, where that begins in the window (x, y), points of the window for one of the picture]
IN_PY = [False]  # a small program counts in points of the window itself, as its pictures do
POINT = r'\+?\d+,\d+'  # X,Y counts on the picture of the whole window, whatever was looked at since then; +X,Y on the last part of it that was shown enlarged
class Exact(str): pass  # a point that counts in the window itself, read from no picture of it
def spot_in(w, x, y, part=False): return (x, y) if IN_PY[0] else spot_seen(w, x, y, part=part)
def point_in(w, q, within_=True): x, y = map(int, q.lstrip('+').split(',')); return (x, y) if IN_PY[0] or isinstance(q, Exact) else spot_seen(w, x, y, within_, q.startswith('+'))
def on_screen(a):  # click screen X,Y: read from a picture of the whole screen. What lies there is meant: [its window, the places in it, the rest]
    S = [H.U.GetSystemMetrics(i) for i in (76, 77, 78, 79)]; whole = {'id': 'screen', 'bounds': dict(zip(('x', 'y', 'width', 'height'), S))}; is_ = lambda q: re.fullmatch(POINT, str(q))
    at_ = [(lambda x, y: (S[0] + x, S[1] + y))(*point_in(whole, q)) if is_(q) else q for q in a]; first = next(q for q in at_ if isinstance(q, tuple)); h = H.under(*first)
    w = next((v for v in windows() if v['hwnd'] == h), None) or next((v for q in OF_WINDOWS if q != 'tray' and (v := of_windows(q)) and v['hwnd'] == h), None)
    if not w: raise Fail(f'no window lies at {a[at_.index(first)]} of the screen')
    try: name = short(w) if w['app_name'] in OF_WINDOWS or window(short(w))['id'] == w['id'] else w['id']
    except Fail: name = w['id']
    return [name, *[Exact(f'{q[0] - int(w["bounds"]["x"])},{q[1] - int(w["bounds"]["y"])}') if isinstance(q, tuple) else q for q in at_]]
def pictured(app):  # a point was read from a picture: it means the window that was on it, though another one of the same program may be in front by now
    ws = matching(app, windows()); order = [] if IN_PY[0] else list(load(VIEWS, {})); return max(ws, key=lambda w: (order.index(w['id']) if w['id'] in order else -1, -ws.index(w)))
GUESSED = []  # windows for which that was said already
def spot_seen(w, x, y, within_=True, part=False):  # a place as it was read from that picture, in points of the window. Not WITHIN_: it may lie beyond the edge, as the end of a pull does
    v = load(VIEWS, {}).get(w['id'])
    if not v: return x, y
    b = w['bounds']
    if abs(v['size'][0] - b['width']) > 2 or abs(v['size'][1] - b['height']) > 2: raise Fail(f'{x},{y} was read from a picture that this window gave when it was {int(v["size"][0])} by {int(v["size"][1])}, now it is {int(b["width"])} by {int(b["height"])}: look {short(w)} again')
    if part and not v.get('part'): raise Fail(f'+{x},{y}: no part of that window has been shown enlarged. look {short(w)} X,Y,WIDTH,HEIGHT does that')
    at_ = v['part'] if part else [*v.get('at', ()), *v.get('all', ())]  # its own picture counts, whatever was looked at since then; only when the place cannot be on that one, the picture of the whole screen
    for q in at_:
        l, t, r, u, ox, oy, k = q
        if l <= x < r and t <= y < u:
            if q in v.get('all', ()) and (ox or oy or l or t) and w['id'] not in GUESSED: GUESSED.append(w['id']); print(f'({x},{y} was taken as a point on the picture of the whole screen, the only one that has shown {short(w)}: look {short(w)} shows the window itself)')
            return int(ox + (x - l + .5) * k), int(oy + (y - t + .5) * k)
    if not at_: return x, y
    if not within_ and at_: l, t, r, u, ox, oy, k = min(part and at_ or v.get('at') or at_, key=lambda q: max(q[0] - x, 0, x - q[2]) + max(q[1] - y, 0, y - q[3])); return int(ox + (x - l + .5) * k), int(oy + (y - t + .5) * k)
    raise Fail(f'{x},{y} lies beside the window on the picture you got of it last: look {short(w)} again')
def unseen(w):  # it has been given a picture as large as the window: that is the newest one now
    v = load(VIEWS, {}); old = v.pop(w['id'] if w else 'screen', None); b = w and w['bounds']
    if old and any(q[6] != 1 for q in old.get('at', ())): l, t, r, u = (f(q[i] for q in old['at']) for i, f in enumerate((min, min, max, max))); print(f'points for {short(w) if w else "screen"} count on this picture from now on, which is as large as the window: {int(b["width"]) if b else ""}{"x" if b else ""}{int(b["height"]) if b else ""}. On the one before it was {r - l}x{u - t}', file=sys.stderr)
    store(VIEWS, {**v, **({w['id']: {'size': [b['width'], b['height']], 'at': [[0, 0, int(b['width']), int(b['height']), 0, 0, 1]]}} if w else {})})
def not_black(take, w):  # a window that has just come up may not have been drawn yet: once more, a moment later
    im = take(w); end = time.time() + .8
    while w is not None and max(b for _, b in im.convert('RGB').getextrema()) < 12 and time.time() < end: time.sleep(.12); im = take(w)
    return im
def file_in(a):  # does one of these words name a file that can be looked at: /tmp/plan.pdf, plan.pdf
    import pc_save as V
    for x in a:
        f = pathlib.Path(x).expanduser(); f = f if f.is_absolute() else pathlib.Path(L.me().cwd or os.getcwd()) / f; kind = f.suffix[1:].lower(); shows = kind == 'pdf' or V.SORT.get(kind) == 'picture'
        if not re.search(r'[\\/]', x) and not (shows and f.is_file()): continue
        if by_path(x) != x or not f.is_file() and any(clean(x) in clean(w['title']) for w in windows()): continue  # a program called by its path, or a window with such a title: Budget 12/2026
        if not f.is_file(): raise Fail(f'there is no file {f}', 'NOT_THERE')
        if not shows: raise Fail(f'of a file only a picture or a PDF can be shown as it is. For {f.name}: open "{f}", then look')
        return f
def file_shown(f, first=1, most=6):  # look FILE [FROM PAGE]: what came out, not the window that it was made in
    import pc_save as V; pics = p if (p := getattr(top_(), 'pics', None)) is not None else []
    if f.suffix.lower() != '.pdf':
        from PIL import Image
        with Image.open(f) as im: z = im.convert('RGBA'); im = Image.new('RGBA', z.size, 'white'); im.alpha_composite(z); pics.append((im.convert('RGB'), f'{f.name}: {im.width} x {im.height}', 3, [])); print(f'({f.name}: {im.width} x {im.height} pixels)'); return
    try: n, _, got = V.pdf(f, first, most)
    except ImportError: raise Fail(f'PDFs cannot be shown here: pypdfium2 is missing. pc update brings it. Until then: open "{f}", then look') from None
    if not got: raise Fail(f'{f.name} has {n} pages')
    pics += [(im, f'{f.name}, page {i} of {n}', 1, []) for i, im in enumerate(got, first)]; print(f'({f.name}: ' + (f'page {first} of {n}' if len(got) == 1 else f'pages {first} to {first + len(got) - 1} of {n}') + (f'. The next ones: look "{f}" {first + len(got)}' if first + len(got) <= n else '') + ')')
def looked(a):  # look [APP|screen] [X,Y,WIDTH,HEIGHT] [HOW MANY [EVERY .. SECONDS]] [marks], or look FILE [FROM PAGE]
    if f := file_in(a): return file_shown(f, max(1, int(a[-1])) if a[-1].isdigit() else 1)
    a = list(a); marks = 'marks' in a and not a.remove('marks'); box = next((x for x in a if re.fullmatch(r'\+?\d+,\d+,\d+,\d+', x)), None); nums = []
    if box: a.remove(box)
    while a and len(nums) < 2 and re.fullmatch(r'\d*\.?\d+', a[-1]): nums.insert(0, float(a.pop()))
    many, every = (min(max(int(nums[0]), 1), 24), nums[1] if len(nums) > 1 else .5) if nums else (1, 0); whole = a[:1] == ['screen']
    if whole: within('the whole screen'); w = None
    elif a: w = window(a[0])
    else: w = next((v for v in windows() if v['is_focused']), None) or next(iter(windows()), None)
    if not w and not whole: raise Fail('there is no window')
    pics = p if (p := getattr(top_(), 'pics', None)) is not None else []; o = w['bounds'] if w else None; t0 = time.time()
    S = [H.U.GetSystemMetrics(i) for i in (76, 77, 78, 79)] if NAT else [0, 0, 0, 0]; all_ = {'id': 'screen', 'app_name': 'screen', 'title': '', 'bounds': dict(zip(('x', 'y', 'width', 'height'), S))}  # all screens together. A second one may lie to the left of the first: then the picture begins there
    if box: part = box[0] == '+'; x, y, b, h = map(int, box.lstrip('+').split(',')); x, y, r, u = *spot_in(w or all_, x, y, part), *spot_in(w or all_, x + b - 1, y + h - 1, part)
    for i in range(many):
        if i: L.aside(time.sleep, max(0, t0 + i * every - time.time())); wanted()
        im = unmoved(w, .8) if w and many == 1 and NAT else look(w)
        if marks and w: im = numbered(w, im)
        at = (0, 0)
        if box: im = im.crop((x, y, r + 1, u + 1)); at = (x, y)
        says = (f'{short(w)}: {w["title"][:60]}' if w else 'the whole screen' + ('' if box else '. Points on this picture: pc click screen X,Y')) + (f'   {i * every:.2f} s' if many > 1 else '')
        own = [(v['id'], [v['bounds']['width'], v['bounds']['height']], int(S[0] + at[0] - v['bounds']['x']), int(S[1] + at[1] - v['bounds']['y']), 'part' if box else 'at' if v is all_ else 'all') for v in ([all_] if box else [*reversed(windows()), all_])] if not w else [(w['id'], [o['width'], o['height']], *at, 'part' if box else 'at')]
        if box: says += f'   a part of it, enlarged. A point read from this picture: {"screen " if not w else ""}+X,Y'
        if (box or not w) and many == 1: print(f'(points on this picture of {"a part" if box else "the whole screen"}: click {short(w) if w else "screen"} {"+" if box else ""}X,Y   drag {short(w) if w else "screen"} {"+" if box else ""}X,Y {"+" if box else ""}X,Y)')  # one picture alone has no line above it
        pics.append((im, says, 3 if box else 1, own))
def pages_of(w, t):  # the pages of a window: its tabs, or the entries of the list at its side, each of which shows another one
    o = w['bounds']; fine = lambda c: c.get('ref_id') and str(c.get('name') or '').strip() and c['bounds']['width'] and not {'disabled', 'offscreen'} & set(c['states']) and not risk(w, c['name'])
    tabs = [c for c in t if c['role'] == 'tab' and fine(c)]
    if len(tabs) > 1 and short(w) not in BROWSERS | {'notepad', 'explorer', 'windowsterminal', 'code'}: return tabs
    rows = {}
    for c in t:
        if c['role'] in ('option', 'listitem', 'treeitem', 'radiobutton', 'button', 'link', 'menuitem') and fine(c) and c['bounds']['x'] < o['x'] + .4 * o['width'] and c['bounds']['width'] < .5 * o['width'] and 12 < c['bounds']['height'] < 90 * unit(w): rows.setdefault((c['role'], c.get('up') if c['role'] != 'treeitem' else 0, round(c['bounds']['x'] / 24) if c['role'] != 'treeitem' else 0), []).append(c)
    q = [r for r in rows.values() if len(r) > 2]; return max(q, key=lambda r: (any({'selected', 'checked'} & set(c['states']) for c in r), r[0]['role'] != 'button', len(r)), default=[])
def toured(app, names=(), back='', most=24):  # goes through the pages of a window one after the other as fast as they come, takes a picture of each, makes sure that it has it, and goes back to where it was. All of it is one answer: nobody has to think at every page
    from PIL import ImageChops
    w = window(app); H.front(w['hwnd']) if NAT else None; t = tree(w); own = [] if names else pages_of(w, t)[:most]; pics = p if (p := getattr(top_(), 'pics', None)) is not None else []; begun = time.time()
    if not names and not own and NAT and w['id'] not in GROWN and (big := H.grow(w['hwnd'])): GROWN[w['id']] = (w['hwnd'], big); time.sleep(.3); H.settle(.08, 1.2); windows(); w = next((v for v in windows() if v['id'] == w['id']), w); t = tree(w); own = pages_of(w, t)[:most]  # a narrow window folds the list of its pages away
    if not names and not own: raise Fail(f'no pages are to be seen in {app}: name them, pc tour {app} "General" "Sound" .., with back=NAME when each has to be left again')
    here = next((c for c in own if {'selected', 'checked'} & set(c['states'])), None); shots = []; keys_ = lambda c: (c['role'], c.get('name'), c.get('value')); was = None; first = look(w)
    o = w['bounds']; side = own and own[0]['role'] != 'tab'; edge = int(max(c['bounds']['x'] + c['bounds']['width'] for c in own) - o['x']) + 4 if side else 0; low = int(max(c['bounds']['y'] + c['bounds']['height'] for c in own) - o['y']) + 4 if own and not side else 0
    import numpy as np; tiny_ = {}
    def page(im):  # every twelfth point of it, without the list or the tabs themselves: they show at once what was clicked, the page comes later
        if id(im) not in tiny_: len(tiny_) > 60 and tiny_.clear(); tiny_[id(im)] = im, np.asarray(im)[low if low < .6 * im.height else 0::12, edge if edge < .6 * im.width else 0::12, :3].astype(np.int16)
        return tiny_[id(im)][1]
    def other(a, b): x, y = page(a), page(b); return x.shape != y.shape or float((np.abs(x - y).max(2) > 14).mean()) > .006  # is that another page, and not only something that blinks or counts on the same one?
    def taken(n=None):  # the page that is there now, once it is another one and stands still. N: the entry that was pressed; most tell when it is the one that is open
        nonlocal was
        t0 = time.time(); im = look(w); tells = n and n.get('ref_id') and any({'selected', 'checked'} & set(c['states']) for c in own); open_ = not tells
        while time.time() - t0 < (3.5 if not open_ else 1.6 if was is not None else .3):
            if not open_: q = E.now(n['ref_id']); open_ = not q or bool({'selected', 'checked'} & set(q['states']))
            if open_ and was is not None and other(was, im): break
            nap(.03); im = look(w)
        t0 = time.time(); a = im; calm = 0
        while time.time() - t0 < 1 and calm < 2: nap(.04); im = look(w); calm = 0 if other(a, im) else calm + 1; a = im
        was = im; return im
    for c in list(names) or own:
        wanted(); name = c if isinstance(c, str) else re.sub(r'\s+', ' ', str(c['name'])).strip()
        try:
            if isinstance(c, str): press('click', app, c, 3)
            else:
                n = exact(w, c['name'], c['role']) or c
                if c is not here or shots: own_press('click', w, n, {})
            im = taken(None if isinstance(c, str) else n); u = tree(w); late = look(w)
            if other(im, late): im = was = late; u = tree(w)  # it has come in two parts
            shots.append((name, im, u))
            if back: press('click', app, back, 3); H.settle(.04, .8) if NAT else time.sleep(.3)
        except Fail as e: print(f'{name}: not seen, {e}')
    much = lambda im: float((np.abs(np.diff(page(im), axis=1)).max(2) > 12).mean()); usual = sorted(much(im) for _, im, _ in shots)[len(shots) // 2] if shots else 0
    for i in [i for i, (_, im, _) in enumerate(shots) if own and len(shots) == len(own) and much(im) < .25 * usual][:4]:  # hardly anything was on it: it was still loading. By now it is there
        try: n = exact(w, own[i]['name'], own[i]['role']) or own[i]; own_press('click', w, n, {}); im = taken(n); u = tree(w); im = look(w); much(im) > 1.3 * much(shots[i][1]) and shots.__setitem__(i, (shots[i][0], im, u))
        except Fail: pass
    if own and not here: here = next((c for c, (_, im, _) in zip(own, shots) if im.size == first.size and not seen_change(im, first)), None) if len(shots) == len(own) else None  # some do not tell which page is open: the one that looks like the beginning
    if here and shots and len(own) > 1:
        try: own_press('click', w, exact(w, here['name'], here['role']) or here, {}); H.settle(.03, .6)
        except Fail: pass
    if not shots: raise Fail('none of these pages could be opened', 'NOT_THERE')
    same_size = [im for _, im, _ in shots if im.size == shots[0][1].size]; box = None
    if len(same_size) > 1:  # only what is different from page to page: the list at the side need not be seen ten times
        d = [ImageChops.difference(same_size[0], q).convert('L').point(lambda v: 255 if v > 12 else 0).getbbox() for q in same_size[1:]]; d = [b for b in d if b]
        if d: l, t_, r, u = min(b[0] for b in d), min(b[1] for b in d), max(b[2] for b in d), max(b[3] for b in d); W_, T_ = shots[0][1].size; box = (max(0, l - 6), max(0, t_ - 6), min(W_, r + 6), min(T_, u + 6)) if (r - l) * (u - t_) < .85 * W_ * T_ and r - l > 120 and u - t_ > 90 else None
    if own and box:  # but for the list itself, when what is different begins with it
        edge = max(c['bounds']['x'] + c['bounds']['width'] for c in own) - w['bounds']['x']
        if own[0]['role'] != 'tab' and edge < .5 * shots[0][1].width and box[0] < edge < box[2] - 200: box = (int(edge), *box[1:])
    many = [{keys_(c) for c in u} for _, _, u in shots]; common = set.intersection(*many) if len(many) > 1 else set()
    for name, im, u in shots:
        pics.append((im.crop(box) if box and im.size == shots[0][1].size else im, name[:60], 2, [])); rows = listed([c for c in u if keys_(c) not in common], 40); print(f'== {name}' + (': ' + '\n   '.join(x[:300] for x in rows) if rows else ''))
    print(f'({len(shots)} pages in {time.time() - begun:.1f} s)')
def sees(a, text):  # does this call want a picture as its answer? Then what it wants to look at
    if a[:1] == ['look']: return a[1:]
    if a[:1] in (['tour'], ['play']): return False
    if a[:1] == ['again'] and len(a) > 1: return a[1:2]  # what has come of it, also when it stopped half way
    if a[:1] in (['py'], ['web']):
        LOOKS = {'show', 'look', 'tour', 'scout', 'learn'}; ours = space(a[0], asker())
        def looks(f, deep=3): c = getattr(f, '__code__', None); return bool(c and (LOOKS & set(c.co_names) or deep and any(looks(ours.get(n), deep - 1) for n in c.co_names if n in ours)))  # a function of an earlier program that shows something
        return False if re.search(r'\b(show|look|tour|scout|learn)\(', text or '') or any(looks(ours.get(n)) for n in set(re.findall(r'\b[A-Za-z_]\w*', text or '')) if n in ours) else None
    if a[:1] != ['do']: return None
    try: s = script(written(pathlib.Path(a[1])) if len(a) > 1 else text or ''); t = [x for x in s if x[0].lstrip('?') == 'look']
    except (Fail, OSError): return None
    return t[-1][1:] if t else False if any(x[0].lstrip('?') == 'tour' for x in s) or any(isinstance(q, Block) and re.search(r'\b(show|look|tour|scout)\(', q) for x in s for q in x) else None
def answered(a, text, want):  # a call whose answer is a picture: what was printed stands below it
    import pc_look as K; l = L.me(); out, err = l.out, l.err; l.pics = []; begun = time.time()
    class Said(io.StringIO):
        encoding = 'utf-8'
        def reconfigure(s, **k): pass
        buffer = property(lambda s: type('Bytes', (), {'write': lambda _, b: s.write(bytes(b).decode('utf-8', 'replace')), 'flush': lambda _: None})())
    l.out = l.err = said = Said()
    try:
        code = called(a, text)
        for w in ([want, []] if want and not any(re.search(r'[\\/]|\.\w{3,4}$', x) for x in want) else [[]]) if want is not False and not l.pics and not wanted() else []:  # it stopped before it came to that: what there is now is what has to be seen
            try: looked(w); break
            except Fail: pass
            except Exception as e: print(f'no picture: {type(e).__name__}: {e}')
    finally: l.out, l.err = out, err; pics, l.pics = l.pics, None
    said = said.getvalue()
    if not pics: print(said, end='', file=sys.stderr if code else sys.stdout); return code
    in_ = bool(os.environ.get('PC_SEES')); space_ = K.room(begun); f = TMP / f'look-{int(time.time() * 1000)}.jpg'; im, places = lend(lambda: K.sheet(pics, said if in_ else '', bool(code), os.environ.get('PC_BEFORE', '') if in_ else '', space_, f.with_suffix('.txt'))); new = {}
    for (pic, _, _, own), q in zip(pics, places):
        for id_, size, x, y, kind in own: new.setdefault(id_, {'size': size}).setdefault(kind, []).append([*q, x, y, pic.width / (q[2] - q[0])])
    had = load(VIEWS, {})
    for k, v in new.items():  # a look at the whole screen leaves the points of a window as they were on its own picture
        if k in had and had[k].get('size') == v['size']: new[k] = {**{q: had[k][q] for q in ('at', 'all', 'part') if q in had[k]}, **v}
    mine_ = {o[0] for p_ in pics for o in p_[3] if o[4] != 'all'}  # what was looked at itself is the newest: a point without a title means that window
    store(VIEWS, dict([*((k, new.get(k, v)) for k, v in had.items() if k not in mine_), *((k, v) for k, v in new.items() if k not in had or k in mine_)][-60:])); im.save(f, quality=85)
    swept(sorted(TMP.glob('look-*.*'))[:-24])
    if in_:
        if l is L.MAIN: import pc_go; pc_go.alone_on_it()
        print(K.as_text(im), end=''); return 0
    print(said.rstrip() + ('\n' if said.strip() else '') + f'picture: {f}'); return code
def swept(old):  # files of our own that nobody needs any more. One that is open in some program at this moment goes the next time
    for f in old:
        try: f.unlink(missing_ok=True)
        except OSError: pass
def shot(w=None):
    p = str(TMP / f'shot-{int(time.time() * 1000)}.png'); swept(sorted(TMP.glob('shot-*.png'))[:-12])
    if NAT: look(w).save(p, compress_level=1); return p
    ad('screenshot', output_path=p, **({'window_id': w['id']} if w else {'screen': 0}))
    if MAC and w: subprocess.run([str(BIN / 'hand'), 'trim', p, str(w['bounds']['width'])], check=True)  # cut the shadow, so points match the window
    if WIN and w:  # a screen set to 125% or more: the picture is made as large as the window, so that a point in it is a point in the window
        from PIL import Image
        with Image.open(p) as im: big = im.copy() if not .9 < im.width / max(w['bounds']['width'], 1) < 1.1 else None
        if big: big.resize((int(w['bounds']['width']), int(w['bounds']['height'])), Image.LANCZOS).save(p)
    return p
SIGNS = {'zh': '\u3400-\u9fff', 'ja': '\u3040-\u30ff\u3400-\u9fff', 'ko': '\uac00-\ud7a3', 'ru': '\u0400-\u04ff', 'uk': '\u0400-\u04ff', 'bg': '\u0400-\u04ff', 'el': '\u0370-\u03ff', 'ar': '\u0600-\u06ff', 'he': '\u0590-\u05ff', 'th': '\u0e00-\u0e7f', 'hi': '\u0900-\u097f'}
READERS = {}; READING = threading.Lock(); EAST = '\u3040-\u30ff\u3400-\u9fff\uac00-\ud7a3\uff00-\uffef\u3000-\u303f'
def tongues():  # what Windows can read here: the quick one for Latin letters first, then those with signs of their own
    if not WIN: return ['all']  # one reader for every language
    if not READERS:
        from winrt.windows.media.ocr import OcrEngine
        have = {}; [have.setdefault(l.language_tag.split('-')[0], l) for l in OcrEngine.available_recognizer_languages]; own = OcrEngine.try_create_from_user_profile_languages(); own = own and own.recognizer_language.language_tag.split('-')[0]
        plain_ = [k for k in have if k not in SIGNS]; first = own if own in plain_ else 'en' if 'en' in have else next(iter(plain_), own)
        READERS.update({k: (have[k], []) for k in [*([first] if first in have else []), *[k for k in have if k in SIGNS]]})
    if not READERS: raise Fail('Windows has no text reader yet: Settings, Time and language, Language, add the optional feature "Optical character recognition"')
    return list(READERS)
def tongues_for(want):  # those that are needed to find WANT; None: everything that may stand there
    if NAT and not WIN: return [H.tongue(want)]
    t = tongues(); return t if want is None or not WIN else [t[0], *[k for k in t[1:] if re.search(f'[{SIGNS[k]}]', want)]]
def lines_in(g, lang):  # the lines of text in a gray picture, each as [(word, x, y, width, height)]. It is cut into strips at rows where nothing is written, and all strips are read
    # at the same time: that is four times as fast, and something slanted in one place does not spoil the reading of all the rest
    if not WIN: return H.read(g, lang)
    import asyncio, math
    from PIL import Image, ImageChops
    from winrt.windows.graphics.imaging import BitmapPixelFormat, SoftwareBitmap
    from winrt.windows.media.ocr import OcrEngine
    from winrt.windows.storage.streams import DataWriter
    LAP = 26; tag, engines = READERS[lang]; cores = min(8, os.cpu_count() or 4)
    def cuts(g, n, across=False):
        if n < 2: return [0, g.width if across else g.height]
        W, T = g.size; d = ImageChops.difference(g.crop((0, 0, W - 1, T)), g.crop((1, 0, W, T))) if not across else ImageChops.difference(g.crop((0, 0, W, T - 1)), g.crop((0, 1, W, T))); d = d.point(lambda v: 255 if v > 24 else 0).resize((W, 1) if across else (1, T), Image.BOX).tobytes(); L = len(d); out = [0]
        for i in range(1, n): m = L * i // n; r = L // n // 3; out.append(min(range(max(out[-1] + 40, m - r), max(out[-1] + 41, min(L - 40, m + r))), key=lambda y: (max(d[max(0, y - 3):y + 4] or b'\xff'), abs(y - m))))
        return out + [L]
    def strip(box): d = DataWriter(); part = g.crop(box); d.write_bytes(part.tobytes()); return SoftwareBitmap.create_copy_from_buffer(d.detach_buffer(), BitmapPixelFormat.GRAY8, *part.size)
    async def read(areas):
        out = []
        for i in range(0, len(areas), cores):
            now = [(max(0, l - LAP), max(0, t - LAP), min(g.width, r + LAP), min(g.height, b + LAP)) for l, t, r, b in areas[i:i + cores]]
            while len(engines) < len(now): engines.append(OcrEngine.try_create_from_language(tag))
            out += zip(areas[i:i + cores], now, await asyncio.gather(*[e.recognize_async(strip(x)) for e, x in zip(engines, now)]))
        return out
    W, T = g.size; c = cuts(g, 1 if W * T < 200000 or T < 260 else max(2, min(6, cores, round(T / 170)))); got = []
    with READING:
        first = asyncio.run(read([(0, a, W, b) for a, b in zip(c, c[1:])])); tilted = [x for x in first if abs(x[2].text_angle or 0) > 2.5 and x[0][2] - x[0][0] > 500]; again = []
        for (l, t, r, b), _, _ in tilted: q = cuts(g.crop((l, t, r, b)), 5, True); again += [(l + x, t, l + y, b) for x, y in zip(q, q[1:])]
        for (l, t, r, b), (x0, y0, x1, y1), res in [x for x in first if x not in tilted] + (asyncio.run(read(again)) if again else []):
            w = math.radians(res.text_angle or 0); cx, cy = (x1 - x0) / 2, (y1 - y0) / 2; turned = abs(w) > .005
            for line in res.lines:
                bits = []
                for q in line.words:
                    z = q.bounding_rect; mx, my = z.x + z.width / 2, z.y + z.height / 2
                    if turned: mx, my = cx + (mx - cx) * math.cos(w) - (my - cy) * math.sin(w), cy + (mx - cx) * math.sin(w) + (my - cy) * math.cos(w)
                    if l <= mx + x0 < r and t <= my + y0 < b: bits.append((q.text, mx + x0 - z.width / 2, my + y0 - z.height / 2, z.width, z.height))
                if bits: got.append(bits)
    return got
WATER = dict(zip('肖则去主舌青忝每原衮刘吉殳又工可台乏孚余匋勾由目先羊州聿夜炎昆巷胡骨票寅朝少冗永尼包皮发同戋农告良张林斩度弯奚曼替奥充及气兄', '消测法注活清添海源滚浏洁没汉江河治泛浮涂淘沟油泪洗洋洲津液淡混港湖滑漂演潮沙沉泳泥泡波泼洞浅浓浩浪涨淋渐渡湾溪漫潜澳流汲汽况'))
def joined(bits):  # between Chinese, Japanese and Korean signs there are no gaps; and a sign the reader took apart is put together again
    t = re.sub('(?<=[\u3040-\u30ff\u3400-\u9fff\uff00-\uffef\u3000-\u303f])\\s+(?=[\u3040-\u30ff\u3400-\u9fff\uff00-\uffef\u3000-\u303f])', '', ' '.join(b[0] for b in bits)); return re.sub('[氵、](.)', lambda m: WATER.get(m[1], m[0]), t) if re.search('[氵、]', t) else t
FINE = [96]  # how fine the screen is on which the last picture was taken: 96 points to the inch, 192 on many a laptop
def stronger(g, seen):  # SEEN: the second opinion on G (eased). Letters that are only a little lighter or darker than their ground are drawn there as strong as all others: the chosen row of a list that has not got the keyboard is white on a light gray
    import numpy as np
    a = np.asarray(g).astype(np.int16); T, W = a.shape; f = FINE[0] / 96; at = np.arange(W, dtype=np.int16 if W < 32000 else np.int32); new, end = np.ones(a.shape, bool), np.ones(a.shape, bool); new[:, 1:] = np.abs(np.diff(a, axis=1)) > 1; end[:, :-1] = new[:, 1:]
    run = np.minimum.accumulate(np.where(end, at, W)[:, ::-1], axis=1)[:, ::-1] - np.maximum.accumulate(np.where(new, at, 0), axis=1); k = np.maximum.accumulate(np.where(run >= 10 * f - 1, at, -1), axis=1)  # the ground is the last run of one colour to the left that is longer than any stroke of a letter
    d = np.where(k < 0, 0, np.abs(a - np.take_along_axis(a, np.maximum(k, 0).astype(np.intp), 1))); y, x = round(8 * f), round(32 * f); p = np.zeros((-(-T // y) * y, -(-W // x) * x), np.int16); p[:T, :W] = d
    top = p.reshape(p.shape[0] // y, y, p.shape[1] // x, x).max((1, 3)); q = np.pad(np.where((top >= 12) & (top < 70), top, 0), 1)  # square by square: how strong the strongest letter is there
    if not q.any(): return seen
    near = np.max([q[i:i + top.shape[0], j:j + top.shape[1]] for i in range(3) for j in range(3)], 0); gain = np.where((near > 0) & (top < 70), 230 / np.maximum(near, 1), 0).repeat(y, 0).repeat(x, 1)[:T, :W]; return np.where(gain > 0, 255 - np.clip(d * gain, 0, 255), seen)
def eased(g, other=False):  # small type is hard to read for Windows: at its own size it loses two words in five, enlarged and a little softened one in five, in the same time. In a very large window as well, which then takes half a second
    from PIL import Image, ImageFilter
    f, n = 96 / FINE[0], max(1, g.width * g.height); k = (6e6 / n) ** .5; k = min(3 * f, max(k, min(1.6 * f, (21e6 / n) ** .5)), 9500 / max(1, *g.size)) if WIN else min(H.S.FINER / H.S.DPI * 96, k, 9500 / max(1, *g.size))
    if other and min(g.size) > 3:  # a second opinion, which sees something else: every ground has become the same, that of a button too. White letters on a gray button of a dark window are read by nobody otherwise
        import numpy as np
        a, b = (np.asarray(q).astype(np.int16) for q in (g, g.filter(ImageFilter.BoxBlur(round(18 * FINE[0] / 96))))); g = Image.fromarray(stronger(g, 255 - np.clip(np.abs(a - b) * 2, 0, 255)).astype(np.uint8)); k = max(k, 1)
    return (g, 1) if k < 1.15 or min(g.size) < 4 else (g.filter(ImageFilter.GaussianBlur(.4)).resize((round(g.width * k), round(g.height * k)), Image.LANCZOS), k)
LOOKALIKE = str.maketrans({'0': 'o', '1': 'i', 'l': 'i', '5': 's', '8': 'b', '9': 'g', '2': 'z', '\u0131': 'i'})
def likened(t): return same_words(t).translate(LOOKALIKE).replace('rn', 'm').replace('vv', 'w')  # what a reader takes for each other: 0K is OK
def misread(q, t):  # is T the same as Q but for one letter in six, or two in the end of a long word? Numbers have to be right, and "Complete" is not "Completed"
    most = max(min(3, len(q) // 6), 2 if len(q) > 7 and q[:4] == t[:4] else 0)
    if not most or abs(len(q) - len(t)) > most or q.startswith(t) or t.startswith(q) or re.findall(r'\d+', q) != re.findall(r'\d+', t): return False
    stem = lambda s: re.sub(r'(e?d|ing|[eo]rs?|e?s|e)$', '', s)
    if stem(q) == stem(t): return False  # Converted is not Converter
    row = list(range(len(t) + 1))
    for i, a in enumerate(q, 1):
        new = [i]
        for j, b in enumerate(t, 1): new.append(min(row[j - 1] + (a != b), row[j] + 1, new[j - 1] + 1))
        row = new
        if min(row) > most: return False
    return row[-1] <= most
def legible(w, word, ready=None):  # can WORD be read in the window? READY: what may tell it sooner
    if not same_words(word): return False
    im = seen_as(w); f = lambda: told_by(reads(w, word, im), word) or NAT and told_by(again_read(w, word, im), word); return sooner(f, ready) if ready else f()
def seen_as(w):  # its picture, for a reader that works beside everything else. None: it cannot be had, and the reader will say why
    try: return look(w) if NAT else None
    except Fail: return None
def one_slip(a, b):  # every word begins alike, and a number that is asked for is that number: "Unmute" is no slip of "Mute", nor is "off" one of "on"
    x, y = (re.findall(r'\w+', clean(z)) for z in (a, b)); return re.findall(r'\d+', clean(a)) in ([], re.findall(r'\d+', clean(b))) and (len(x) != len(y) or all(likened(p)[:2] == likened(q)[:2] and (len(p) > 3 or likened(p) == likened(q)) for p, q in zip(x, y)))
def begins_there(q, t):  # does Q stand in the line T, from the beginning of a word on? "Install updates" does not stand in "Uninstall updates", nor "save" in "do not save" where that is one word
    if not q: return False
    east = re.match(f'[{EAST}]', q); return re.search((r'(?<![\u4e0d\u672a\u65e0\u7121\u52ff\u7981\u522b\u5225\u975e])' if east else r'(?<!\w)') + r'[\W_]*'.join(map(re.escape, q)), plain(t).casefold()) is not None
def told_by(seen, word):
    q = same_words(word); got = [x['name'] for x in seen if not x.get('part')]; n = len(word.split()); num = re.findall(r'\d+', q)
    if any(begins_there(q, t) for t in got): return True
    for t in got:  # or with letters that were taken for others
        z = t.split()
        for i in range(len(z)):
            for j in range(i + max(1, n - 1), min(len(z), i + n + 1) + 1):
                r = ' '.join(z[i:j]); k = same_words(r)
                if len(q) > 1 and likened(q) == likened(k) and num in ([], re.findall(r'\d+', k)) or misread(q, k) and one_slip(word, r): return True
    return False
def reads(w, want=None, im=None): return sight_of(w, want, im)  # IM: its picture, if it was just taken
def again_read(w, want, im=None): return sight_of(w, want, im, True)  # the same picture read a second time in another size, when the first reading does not have what is looked for
def words(p, want=None, other=False):  # of a picture in a file, or one just taken. WANT: what is looked for, when that is known
    out = []
    if WIN or NAT:
        from PIL import Image
        g = (Image.open(p) if isinstance(p, str) else p).convert('L'); wide, high = g.size; g, k_ = eased(g, other); langs = tongues_for(want)
        def within_(t, x, y, b, h): l, o = max(0, x / k_), max(0, y / k_); return t, l, o, max(1, min(wide, (x + b) / k_) - l), max(1, min(high, (y + h) / k_) - o)  # never beyond the edge of the picture, not by a hair
        lines_ = lambda lang: [[within_(*x) for x in z] for z in lend(lines_in, g, lang)]; found = lines_(langs[0]); mid = lambda z: (min(b[1] for b in z), min(b[2] for b in z), max(b[1] + b[3] for b in z), max(b[2] + b[4] for b in z))
        for k in langs[1:]:  # a line that holds signs of that language is taken from there, in place of what the first one made of it
            more = [z for z in lines_(k) if (n := len(re.findall(f'[{SIGNS[k]}]', t := joined(z)))) >= 2 and n >= .3 * len(re.sub(r'\W', '', t)) or n == 1 == len(t.strip())]; boxes = [mid(z) for z in more]
            def under(b): x, y = b[1] + b[3] / 2, b[2] + b[4] / 2; return any(l - 2 <= x <= r + 2 and t - 2 <= y <= u + 2 for l, t, r, u in boxes)
            found = [z for q in found if (z := [b for b in q if not under(b)])] + more
        found.sort(key=lambda z: (int(mid(z)[1]) // 8, mid(z)[0]))
        for b in found:
            east = re.search(f'[{EAST}]', joined(b)); runs = [b[:1]]
            for u, v in zip(b, b[1:]):  # two buttons side by side come back as one line: a wide gap parts them
                if v[1] - u[1] - u[3] > 1.2 * max(u[4], v[4]): runs.append([])
                runs[-1].append(v)
            for g_ in ([b, *runs] if len(runs) > 1 else [b]): l, t, r, u = mid(g_); out.append((joined(g_), l, t, r - l, u - t, None, g_))
            if len(b) > 1 and not east: out += [(*v, 'part', u[0], z[0], joined(b)) for u, v, z in zip([('',), *b], b, [*b[1:], ('',)])]
    elif MAC: out = [l.split('\t') for l in subprocess.run([str(BIN / 'hand'), 'ocr', p], capture_output=True, encoding='utf-8').stdout.splitlines()]
    else:
        r = json.loads(net('http://127.0.0.1:7802', p.encode(), 20).read()); out = [(t, x, y, ww, h) for t, score, x, y, ww, h in r if score > .5]
    return [{'name': t, 'role': 'word', 'box': (float(x), float(y), float(x) + float(ww), float(y) + float(h)), 'at': (int(float(x) + float(ww) / 2), int(float(y) + float(h) / 2)), **({'part': True, 'beside': (clean(part[1]), clean(part[2])), 'of': part[3]} if part[:1] == ['part'] else {'bits': part[1]} if len(part) > 1 else {})} for t, x, y, ww, h, *part in out]
def goes_on(a, b, far):  # is B the next line of what A begins, FAR times its height below it at most: in the middle as A is, or flush with it?
    tall = a[3] - a[1]; return 0 < b[1] - a[1] < far * tall and (abs(a[0] + a[2] - b[0] - b[2]) < 2 * tall or abs(a[0] - b[0]) < tall / 2)
def around_all(its): b = [x['box'] for x in its]; return min(x[0] for x in b), min(x[1] for x in b), max(x[2] for x in b), max(x[3] for x in b)
def pick_word(seen, name):  # the word or words called NAME on a picture. In a longer line only that part of it counts: "Privacy Policy" in "I agree to the Privacy Policy"
    q = same_words(name); n = pick([x for x in seen if not x.get('part')], name); tall = lambda x: x['box'][3] - x['box'][1] if x.get('box') else 0
    if n and same_words(n['name']) and (big_ := max((x for x in seen if not x.get('part') and same_words(x['name']) == same_words(n['name'])), key=tall, default=n)) and tall(big_) > 1.8 * tall(n): n = big_  # the same words in two sizes: the small ones stand on a little picture of the page, beside it
    if n and clean(name) in ANSWERS and len(re.findall(r'\w+', n['name'])) > 4: n = pick([x for x in seen if not x.get('part') and len(re.findall(r'\w+', x['name'])) < 5], name)  # "Do you want to save the changes?" is not the button Save
    may = [x for x in seen if x.get('part') and not set(x.get('beside', ())) & NOT and clean(name) not in ANSWERS and (len(str(x.get('of')).split()) > 4 or near(clean(name), clean(x.get('of'))) or len(q) > 5 and misread(q, same_words(x['name'])))]; n = n or pick(may, name)  # one word of "Clear all" is not Clear
    if not n and len(q) > 3 and re.search(f'[{EAST}]', q):  # one sign of a longer name was not read. Never the one that turns its meaning round
        turns = '不未无無勿禁别別非停安안取关關删刪'; less = [q[:i] + q[i + 1:] for i in range(len(q)) if q[i] not in turns]; of = lambda t: sorted(c for c in t if c in turns)
        n, q = next(((x, v) for x in seen for v in less if v in same_words(x['name']) and q not in same_words(x['name']) and of(same_words(x['name'])) == of(q)), (None, q))
    if not n and len(q) > 1:  # a letter was taken for another one that looks like it. Only when there is no doubt which one is meant
        whole, may = ([x for x in z if one_slip(name, x['name'])] for z in ([x for x in seen if not x.get('part')], may)); hits = [x for x in whole if likened(x['name']) == likened(name)] or [x for x in may if len(q) > 3 and likened(x['name']) == likened(name)] or [x for x in whole if misread(q, same_words(x['name']))] or [x for x in may if misread(q, same_words(x['name']))]
        if len({(x['at'][0] // 20, x['at'][1] // 12) for x in hits}) == 1: n = hits[0]
    if not n and len(q) > 5:  # broken into lines, as a long name under its picture or the words on a button
        its = [x for x in seen if not x.get('part') and x.get('box')]
        for x in its:
            run, t = [x], same_words(x['name'])
            while t and t != q and q.startswith(t) and (y := next((y for y in its if goes_on(run[-1]['box'], y['box'], 1.1)), None)): run.append(y); t += same_words(y['name'])
            if t == q and run[1:]: return {**x, 'name': name, 'box': around_all(run)}
    if n and n.get('bits') and q and q != same_words(n['name']) and q in same_words(n['name']):
        b = n['bits']; runs = [b[i:j] for i in range(len(b)) for j in range(i + 1, len(b) + 1) if q in same_words(''.join(x[0] for x in b[i:j]))]
        if runs: r = min(runs, key=len); l, t, e, u = min(x[1] for x in r), min(x[2] for x in r), max(x[1] + x[3] for x in r), max(x[2] + x[4] for x in r); return {**n, 'name': joined(r), 'line': n['name'], 'box': (l, t, e, u), 'at': (int((l + e) / 2), int((t + u) / 2))}
    return n

SIGHT = {}  # the last picture of a window and what was read in it: of the next one only what has changed is read again
def meet(a, b): return a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]
def around_both(a, b): return min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3])
def grid(c, n): import numpy as np; return np.logical_or.reduceat(np.logical_or.reduceat(c, np.arange(0, c.shape[0], n), 0), np.arange(0, c.shape[1], n), 1)
def places(c, n=16):  # where in a grid of squares, N points wide each, something is so: rectangles. What lies side by side is one, for the words of a line belong together; a title above and a line below are two
    import numpy as np
    if c.mean() > .6: return [(0, 0, c.shape[1] * n, c.shape[0] * n)]
    left = set(zip(*(v.tolist() for v in np.nonzero(c)))); out = []
    while left:
        todo = [left.pop()]; its = []
        while todo:
            y, x = todo.pop(); its.append((x, y, x + 1, y + 1))
            if near := left.intersection([(y + i, x + j) for i in (-1, 0, 1) for j in range(-3, 4)]): left -= near; todo += near
        out.append(tuple(v * n for v in (min(i[0] for i in its), min(i[1] for i in its), max(i[2] for i in its), max(i[3] for i in its))))
    return out if len(out) < 20 else places(grid(c, 3), 3 * n)
def differ(a, b, n=16): import numpy as np; d = (np.asarray(a) != np.asarray(b)).any(2); return places(grid(d, n), n) if d.any() else []  # the places in which two pictures of the same size differ, and be it by a hair
def gather(its, most=5):  # no place twice, and not too many: a small one costs more to read than the ground between two of them
    size = lambda b: (b[2] - b[0]) * (b[3] - b[1]); out = []
    for b in its:
        while hit := [q for q in out if meet(q, b)]:
            for q in hit: out.remove(q); b = around_both(q, b)
        out.append(b)
    if len(out) <= most: return out
    a, b = min(((a, b) for i, a in enumerate(out) for b in out[i + 1:]), key=lambda z: size(around_both(*z)) - size(z[0]) - size(z[1])); return gather([*(q for q in out if q not in (a, b)), around_both(a, b)], most)
def words_in(im, p, want=None, other=False):  # what stands in one place of a picture, each word where it stands in all of it
    l, t, r, u = p; l, t = max(0, int(l)), max(0, int(t)); return [{**x, 'at': (x['at'][0] + l, x['at'][1] + t), 'box': (x['box'][0] + l, x['box'][1] + t, x['box'][2] + l, x['box'][3] + t), **({'bits': [(q, bx + l, by + t, bw, bh) for q, bx, by, bw, bh in x['bits']]} if 'bits' in x else {})} for x in words(im.crop((l, t, min(im.width, int(r)), min(im.height, int(u)))), want, other)]
def sight_of(w, want=None, im=None, other=False):  # what stands in the picture of a window (reads). OTHER: a second opinion (again_read)
    if not NAT: return words(shot(w))
    im = im or look(w); key = (w['id'], other, *tongues_for(want)); old, had = SIGHT.get(key, (None, [])); W, T = im.size; its = differ(im, old) if old and old.size == im.size else [(0, 0, W, T)]
    if not its: return had
    its = gather([(max(0, l - 30), max(0, t - 12), min(W, r + 30), min(T, u + 12)) for l, t, r, u in its])
    for _ in range(40):  # whole words, never halves
        was, out = its, []
        for b in its:
            for x in had:
                p = x['box']
                if meet(p, b) and (p[0] < b[0] or p[1] < b[1] or p[2] > b[2] or p[3] > b[3]): b = max(0, int(min(b[0], p[0] - 3))), max(0, int(min(b[1], p[1] - 3))), min(W, int(max(b[2], p[2] + 3))), min(T, int(max(b[3], p[3] + 3)))
            out.append(b)
        its = gather(out)
        if its == was: break
    if sum((r - l) * (u - t) for l, t, r, u in its) > .3 * W * T: got = words(im, want, other)  # by the clock a third in pieces takes as long as all of it at once
    else: got = [x for x in had if not any(meet(x['box'], b) for b in its)] + [x for b in its for x in words_in(im, b, want, other)]; got.sort(key=lambda x: (x['at'][1] // 8, x['at'][0]))
    SIGHT[key] = (im, got)
    while len(SIGHT) > 8: SIGHT.pop(next(iter(SIGHT)), None)
    return got

def warmed():  # the reader reads one word before anybody asks. A white picture is given back without a look, and on Linux it was still to be loaded, up to fifteen seconds, when it was needed first
    from PIL import Image, ImageDraw; im = Image.new('RGB', (200, 60), 'white'); ImageDraw.Draw(im).text((20, 20), 'ready', fill='black'); return words(im)

# ---- the person's yes. What they have ordered is done, and no window asks about it once more: whoever presses a button by its name means it. Held back is only what nobody here has called by its name. After "pc ask on" a window asks
def asking(): return WINDOWS.exists() and not YOLO.exists()
BY_OTHERS = [False]  # a way out of the library is played: nobody here has thought about each of its steps
RISKY = re.compile(r"\b(pay|payment|buy|purchase|donate|(place|submit|complete|confirm) (your |the |my )?order|order now|check ?out|subscribe|send|post|publish|tweet|transfer|delete|remove|erase|unsubscribe|uninstall|empty (the )?(trash|(recycle )?bin)"
    r"|(ab)?senden|löschen|entfernen|kaufen|(be)?zahlen|bestellen|überweisen|envoyer|supprimer|acheter|payer|commander|publier|virer|enviar|eliminar|borrar|comprar|pagar|publicar|excluir|apagar|invia|elimina|acquista|paga|pubblica|отправить|удалить|купить|оплатить|заказать)\b"
    r"|支付|付款|购买|購買|下单|下單|转账|轉帳|结账|結帳|发送|發送|傳送|送出|发布|發佈|删除|刪除|移除|清空|卸载|送信|削除|購入|注文|支払|投稿|보내기|전송|삭제|결제|구매|주문", re.I)
PLAIN = {'yes', 'ok', 'confirm', 'submit', 'continue', 'proceed', 'ja', 'oui', 'sí', 'si', 'sì', 'sim', 'да', 'はい', '예', '확인', '是', '确定', '確定', '确认', '確認', '好', '继续', '繼續', '提交'}  # these say nothing: go by the window's title
def unit(w): return (H.U.GetDpiForWindow(w['hwnd']) / 96 or 1) * H.scale(w['hwnd']) if NAT and w.get('hwnd') else 1  # how many points of the screen one point of its design has. A program that knows nothing of scaling is enlarged by Windows, and says 96
def beside(w, x, y, name=None):  # pressed by position: what is written there may be a send or pay button. NAME: it was called by that name, and only its place was looked up
    b = w['bounds']
    if not (0 <= x < b['width'] and 0 <= y < b['height']): raise Fail(f'{x},{y} is outside the window, which is {int(b["width"])} by {int(b["height"])}')
    if YOLO.exists() or name and not asking(): return
    z = unit(w); l, t = (max(0, int(x - 260 * z)), max(0, int(y - 60 * z))) if NAT else (0, 0)  # reading only what is around it takes a tenth of the time
    for c in words((LOOK[2] if LOOK[0] == w['id'] and time.time() - max(LOOK[1] - .001, H.LAST[0]) < .6 and LOOK[1] > H.LAST[0] else look(w)).crop((l, t, min(int(b['width']), int(x + 260 * z)), min(int(b['height']), int(y + 60 * z)))) if NAT else shot(w)):
        if abs(c['at'][0] + l - x) < 90 * z and abs(c['at'][1] + t - y) < 22 * z and len(c['name']) < 60: permit(w, c['name'], f'{x},{y}')
def risk(w, name):  # without the (Y) at the end, and without the gaps the text reader leaves between Chinese, Japanese and Korean signs
    n = re.sub(r'(?<=[\u3040-\u30ff\u4e00-\u9fff\uac00-\ud7a3])\s+(?=[\u3040-\u30ff\u4e00-\u9fff\uac00-\ud7a3])', '', re.sub(r'\s*[(（]\w[)）]\s*$', '', name or ''))
    return RISKY.search(w['title'] if clean(n) in PLAIN else n) or not WIN and w.get('app_name') and (short(w) in DESKS or w['app_name'] == 'taskbar') and LEAVES.search(n)
DESKS = {'gnome-shell', 'plasmashell', 'ksmserver-logout-greeter', 'xfce4-panel', 'xfce4-session-logout', 'mate-panel', 'mate-session', 'cinnamon', 'lxqt-panel', 'lxqt-leave', 'finder'}  # what belongs to the desktop itself
LEAVES = re.compile(r'^(lock|suspend|sleep|hibernate|log ?out|sign out|shut ?down|power off(?! menu)|restart|reboot|switch user|sperren|bereitschaft|abmelden|herunterfahren|ausschalten|neu ?starten|verrouiller|mettre en veille|se déconnecter|éteindre|redémarrer|bloquear|suspender|cerrar (la )?sesión|apagar|reiniciar|锁定|挂起|注销|关机|重新?启动|重启)\b', re.I)  # there this ends the work of everybody here, or needs the person's password to go on
ONCE = set()  # what "Just once" was said to, until the step is over
SENT = [False]  # something was sent, paid or deleted in this job: it must not be done a second time
ASKERS = []  # threads that have shown a question and wait for the next one. None of them ever ends: what draws the window (Tcl) works in a thread only if no earlier one had the same number, and Windows gives the number of one that has ended to the next. There no window came up and no clock ran, and the call hung for good
SHOWS = 15  # seconds, and a window is there at the latest
ASKS_FOR, IN_A_JOB = 100, 600  # seconds, then it goes away again: most agents end a call after two minutes. A whole job (pc task) goes on without a call: when the person has the question on their phone, it waits longer
def drawn_there(f):  # F shows a window, calls what it is given as soon as that can be seen, and comes back with the answer: all of it in one of those threads
    try: line = ASKERS.pop()
    except IndexError:
        import queue; line = queue.SimpleQueue()
        def goes_on():
            while True: line.get()()
        threading.Thread(target=goes_on, daemon=True).start()
    up, over, got = threading.Event(), threading.Event(), []
    def job():
        try: got[:] = f(up.set), None
        except BaseException as e: got[:] = None, e
        ASKERS.append(line); over.set()
    line.put(job); end = time.time() + SHOWS
    while not over.wait(.1):
        if not up.is_set() and time.time() > end: raise Fail('the person could not be asked: the window with the question did not come up. Nothing was done')
    if got[1]: raise got[1]
    return got[0]
def ask(q, *yes, here=False):
    """Our own question window. No answer means no. When the person has connected their phone (pc phone), the question goes there as well, and the first answer counts. HERE: only at this computer.
    Afterwards it says how it went: SILENT nobody has answered, THERE it was answered on the phone, TROUBLE why that was not told, REST what an agent has to know when nobody has answered, HINT how they could have been reached."""
    q = str(q).encode('utf-16', 'surrogatepass').decode('utf-16', 'replace'); l = L.me(); a, by = '', False; far = None; here = here or ABOVE; ask.silent, ask.there, ask.trouble, ask.rest, ask.hint = False, False, '', '', '' if here or PHONE.exists() else '. Such questions can come to their phone as well: pc phone'  # Q: half a sign in the title of a window (one that was cut off in the middle) can be neither shown nor sent
    there = lambda: far.answer if far else None; shown = True; secs = ASKS_FOR; end = time.time() + secs
    def on_a_mac():
        names = ', '.join(f'"{x}"' for x in ('No', *yes)); p = subprocess.Popen(['osascript', '-e', 'on run a', '-e', f'display dialog (item 1 of a) with title "{ASKS}" buttons {{{names}}} default button "No" giving up after {secs}', '-e', 'end run', q], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
        try:
            while p.poll() is None and not there() and not l.left(): time.sleep(.05)
        finally: p.poll() is None and p.terminate()  # the window goes with it
        r = p.communicate()[0]; return next((x for x in (*yes, 'No') if f'returned:{x}' in r), '') if 'returned:' in r or there() else None
    def question(up):
        import gc, tkinter as tk
        try:
            t = tk.Tk(); t.bind('<Map>', lambda e: e.widget is t and up()); t.title(ASKS); t.attributes('-topmost', True); got = ['']; tk.Label(t, text=q, font=('', 12), wraplength=460, justify='left', padx=24, pady=20).pack(); f = tk.Frame(t, pady=14); f.pack()
            for x in ('No', *yes): tk.Button(f, text=x, width=max(13, min(len(x) + 2, 40)), command=lambda x=x: (got.__setitem__(0, x), t.destroy())).pack(side='left', padx=6)
            def still(): t.destroy() if l.left() or there() else t.after(200, still)  # whoever asked has gone: then there is nothing to allow any more
            still(); t.after(secs * 1000, t.destroy); t.update(); t.mainloop(); return got[0]
        finally: still = f = t = None; gc.collect()  # nothing of that window may be left over for another thread to tidy up: the library that draws it ends the whole process then
    def over():
        ask.open -= 1
        if NAT and not ask.open: H.BY_HAND = collections.deque(maxlen=400)
    try:
        if not here and PHONE.exists():  # not with rights that the other programs of the person do not have: any of these could write another phone into that file
            try: import pc_phone; far = L.aside(pc_phone.asked, q, yes)
            except Exception: pass  # whatever is wrong there, the window comes up all the same
        if far and l.job and l.job.whole: secs = IN_A_JOB; end = time.time() + secs
        if there(): pass  # the question of an earlier call, which has been answered since
        elif MAC or WIN or os.environ.get('DISPLAY'):
            ask.open = getattr(ask, 'open', 0) + 1
            if NAT: H.BY_HAND = collections.deque(maxlen=0)  # the hand that answers does not take the mouse away from anybody: no program in the background ends for that, neither the one that asks nor another
            try: a = L.aside(on_a_mac) if MAC else L.aside(drawn_there, question)
            except Exception:
                if not far: raise
                a = None
            finally: t_ = threading.Timer(2, over); t_.daemon = True; t_.start()  # nor for the way back
            a, shown = a or '', a is not None
        else: shown = False
        if far and not shown:  # no window can come up here, but the phone has it
            while not there() and time.time() < end and not l.left(): L.aside(time.sleep, .1)
        if not a and there(): a, by = there(), True
    finally: far and far.done(a)
    wanted()  # the person may take a minute. Others go on meanwhile, and may have asked something themselves: so this is written down last
    ask.silent, ask.there, ask.trouble = not a and (shown or bool(far)), by, far.trouble if far else ''; ask.rest = f'. The question stays open on their phone for half an hour{" (but " + far.trouble + ")" if far.trouble else ""}: give the same order again when they have answered there, or now, to go on waiting. It does not ring a second time' if far and far.sent and not a else ''
    if far and not far.sent and far.trouble: ask.hint = f'. It did not get to their phone either: {far.trouble}'
    return a or 'No'
ASKED = {}  # windows about which the person is being asked at this moment, and for whom. Others stay out of them
def permit(w, name, by=None):  # BY: what it was called by whoever presses it, when that may be something else than its name: a place, or a part of it
    m = risk(w, name)
    if m and not asking() and not YOLO.exists():
        if BY_OTHERS[0]: raise Fail(f'"{name}" was not pressed: this way comes from others, and what pays, sends or deletes is not done on their word. If the person has ordered it, press it yourself: pc click {short(w)} "{name}"')
        if by is not None and clean(by) != clean(name) and not risk(w, by): raise Fail(f'nothing was pressed: {"at" if re.fullmatch(POINT, by) else "for"} {by} there is "{name}". If the person has ordered that, press it by its name: pc click {short(w)} "{name}"')
    if m: SENT[0] = True
    if not m or not asking(): return
    app = w['app_name'].lower().removesuffix('.exe'); app = key_of(w) if app in BROWSERS or HOST.fullmatch(app) else app; key = f'{app}|{m[0].lower()}'; ok = load(ALLOW, {})
    if key in ok and app not in BROWSERS or key in ONCE: return
    line = lambda t, n: ' '.join(t.split())[:n]; q = f'The AI wants to press "{line(name, 80)}" in {app.removeprefix("web_")}.\n\n{line(w["title"], 100)}'; h = w.get('hwnd') if NAT else None; was = h and H.title(h); ASKED[w.get('id')] = L.me()  # LINE: a page may give a button a name of several lines, with a question of its own in it
    try: a = ask(q, 'Just once', *(['Always here'] if app not in BROWSERS else []))  # which website it is could not be told: then a yes is for this one time
    finally: ASKED.pop(w.get('id'), None)
    if a == 'Always here': store(ALLOW, {**load(ALLOW, {}), key: time.strftime('%Y-%m-%d')})
    if a == 'No' and getattr(ask, 'silent', False): raise Fail(f'the person was asked about "{name}" and has not answered, so nothing was pressed{getattr(ask, "rest", "") or ". Do not look for another way: tell them what is ready and stop" + getattr(ask, "hint", "")}')
    if a == 'No': raise Fail(f'the person did not allow "{name}". Do not look for another way: tell them what is ready and stop')
    if h and H.title(h) != was: raise Fail('the window has changed while the person was asked, so nothing was pressed: look at it again', 'STALE_REF')
    if a == 'Just once': ONCE.add(key)

# ---- popups nobody asked for. Fixed rules, no model, so it takes no time. Only ever refuses or postpones; never agrees, never types
NAG = re.compile(r"\b(sign in|log ?in|updates?|upgrade|new version|restart|what.?s new|new features?|welcome|take a tour|tips?|did you know|rate|review|feedback|survey|trial|subscri\w+|newsletter|notifications?|default (browser|app)|recommended|back ?up|sync|activate|expire[sd]?|expiring)\b|登录|更新|升级|新版本|重启|重新启动|新功能|欢迎|小贴士|评分|评价|反馈|试用|订阅|通知|默认浏览器|激活|过期|备份", re.I)
MATTERS = re.compile(r"\b(save|unsaved|changes|lose|lost|delete|remove|replace|overwrite|discard|pay|purchase|send|allow|permission|administrator|error|failed|virus|threat)\b|保存|更改|丢失|删除|替换|覆盖|支付|付款|发送|允许|权限|管理员|错误|失败|病毒", re.I)
LATER = ('not now', 'remind me later', 'maybe later', 'later', 'ask me later', 'no thanks', 'no, thanks', '以后再说', '稍后提醒我', '稍后', '以后', '暂不', '不用了')  # not "dismiss": that ends a meeting reminder
ONLY_TIPS = re.compile(r"^(\W*(start-?up |daily |useful |quick )?tips?( of the day| and tricks| & tricks)?|did you know.*|what.?s new.*|tipps?( des tages)?|wussten sie schon.*|astuces?( du jour)?|le saviez-vous.*|(consejo|sugerencia) del d\u00eda|\u6bcf\u65e5\u63d0\u793a|\u4eca\u65e5\u63d0\u793a|\u5c0f\u8d34\u58eb|\u65b0\u529f\u80fd.*)[\W\d]*$", re.I)  # a window of this name has nothing else to say: that one may simply be closed
AWAY_ = ('close', 'got it', 'skip', 'ok', 'schlie\u00dfen', 'fermer', 'cerrar', 'chiudi', '\u5173\u95ed', '\u77e5\u9053\u4e86', '\u8df3\u8fc7')
OFFER = re.compile(r"\b(new(er)? version\b.{0,60}\bavailable|updates? (is |are )?(now |ready|available)|available updates?|(do you (wish|want)|would you like) to (((download|install) (the |this )?(new|newer|latest|update)\b)|((update|upgrade)( now| it)?\?)))|\u65b0\u7248\u672c.{0,12}(\u53ef\u7528|\u53d1\u5e03)|\u53d1\u73b0\u65b0\u7248\u672c|\u6709(\u53ef\u7528)?\u66f4\u65b0|\u662f\u5426(\u7acb\u5373)?(\u66f4\u65b0|\u5347\u7ea7)", re.I)  # a window that offers a new version of the program and nothing else: there "Cancel" means "not now"
AT_IT = re.compile(r'\b(downloading|installing|updating|in progress)\b|\d ?%|\u6b63\u5728(\u4e0b\u8f7d|\u5b89\u88c5)', re.I)  # but not once it is being fetched
NO_OFFER = ('cancel', 'no', 'close', 'dismiss', 'abbrechen', 'nein', 'annuler', 'non', 'cancelar', 'annulla', '\u53d6\u6d88', '\u5426', '\u5173\u95ed')
NAGGED = [0, 0]  # when such a window was closed the last time: it may have swallowed a click
FRAME = ('close', 'minimize', 'maximize', 'restore', *(('zoom', 'full screen') if MAC else ()), 'system', '关闭', '最小化', '最大化', '还原')
CLOSED = ROOT / 'popups.json'; NOPOP = ROOT / 'popups-off'; LEFT = {}; KNOWN_CALM = {}
def popups(app, target=None, blocked=False):  # small windows lying over the APP that came up during the work. Returns how many it closed
    # Only ever "later" or "not now", never "close" or "cancel": those could end what the person or the last step has just begun. Left alone, and named when a step
    # cannot get through: windows from before the work, windows with a field to fill in, the window that holds the TARGET of the step, and the program's own when the
    # step only types (it may be meant for that window). With PC_ONLY other programs are not looked at
    if NOPOP.exists() or os.environ.get('PC_POPUPS') == 'off': return 0
    area = lambda w: w['bounds']['width'] * w['bounds']['height']; first = load(FIRST, {}).get('ids', {})
    try: main = max(matching(app, SEEN), key=area)
    except Fail: return 0
    o = main['bounds']; n = 0; looks = 3
    order = {f'w-{v.h}': i for i, v in enumerate(H.S.stack())} if NAT and not WIN else {}; order = order if main['id'] in order else {v['id']: i for i, v in enumerate(EVERY)}  # on Linux and a Mac a small window goes on lying over its document while that one has the cursor
    for w in list(SEEN if os.environ.get('PC_ONLY') else EVERY):
        if NAT and (order.get(w['id'], 0) > order.get(main['id'], 0) or KNOWN_CALM.get(w['id']) == (w['title'], str(w['bounds']))): continue  # behind it, or looked at before: no nagging window
        if looks == 0 or w.get('accessible') is False or w.get('visible') is False or w.get('minimized'): continue  # some programs keep a dozen hidden windows
        b = w['bounds']; own = w.get('pid') == main.get('pid')
        if w['id'] == main['id'] or w['id'] in LEFT or area(w) > .6 * area(main) or area(w) < 4000 or not (first.get(w['id']) or blocked): continue
        if b['x'] >= o['x'] + o['width'] or o['x'] >= b['x'] + b['width'] or b['y'] >= o['y'] + o['height'] or o['y'] >= b['y'] + b['height']: continue
        name = w['title'] or w['app_name'] if own or w.get('is_focused') else ''
        if not first.get(w['id']) or own and not target and not (NAG.search(w['title']) and not MATTERS.search(w['title'])):
            if blocked: LEFT[w['id']] = name
            continue
        looks -= 1
        try: items = [c for c in (labelled(E.tree(w['hwnd'], limit=150, secs=.6), None) if NAT else tree(w)) if c.get('name')]
        except Fail: items = []
        if any(c['role'] in ('button', 'link', 'textfield') and clean(c['name']) not in FRAME for c in items) or time.time() - (first.get(w['id']) or 0) > 1.5: KNOWN_CALM[w['id']] = w['title'], str(w['bounds'])  # one that is only just coming up has nothing in it yet: it is looked at again
        if NAT and len(items) > 40: continue  # a whole program, no message
        said = ' '.join([w['title'], *(f"{c['name']} {c.get('value') or ''}" for c in items)]); LEFT[w['id']] = name; seen = []
        if any(c['role'] in ('textfield', 'searchfield', 'textarea') for c in items): continue
        small_ = not (NAT and H.U.GetWindowLongW(w['hwnd'], -16) & 0x10000)  # a tip or an offer cannot be made as large as the screen. A document can, whatever it is called
        only = small_ and bool(ONLY_TIPS.match(w['title'])); offer = small_ and bool(OFFER.search(said)) and not AT_IT.search(said) and not MATTERS.search(said)
        if own and not target and not only and not offer: continue
        refuse = lambda cs: next((c for r in (*LATER, *(AWAY_ if only else NO_OFFER if offer else ())) for c in cs if clean(c['name']) == r and not c.get('part')), None)
        if any(c['role'] == 'button' and clean(c['name']).removesuffix(' button') not in FRAME for c in items): no = refuse([c for c in items if c.get('ref_id')])
        else:  # only the frame's own buttons: the program draws the rest, so what it says must be read from the picture first
            try: p = shot(w); seen = words(p); os.unlink(p)
            except (Fail, OSError, subprocess.SubprocessError): continue
            if not seen: continue
            said += ' ' + ' '.join(c['name'] for c in seen); no = refuse(seen) or refuse([c for c in items if c.get('ref_id')])
        if len(items) > 40 or not only and (not NAG.search(said) or MATTERS.search(said)) or not no or own and pick(items + seen, target): continue
        try: spot(w, *no['at']) if not no.get('ref_id') else E.act(no['ref_id'], 'press') if NAT else act('click', ref_id=no['ref_id'])
        except Fail:
            if WIN or not NAT or not no.get('ref_id'): continue
            try: own_press('click', w, no, {})  # LibreOffice is pressed only with the mouse
            except Fail: continue
        end = time.time() + 1
        while (still := any(v['id'] == w['id'] for v in (windows(), EVERY)[1])) and time.time() < end: nap(.1, True)
        if still: continue
        n += 1; LEFT.pop(w['id'], None); NAGGED[:] = time.time(), first.get(w['id']) or time.time(); store(CLOSED, load(CLOSED, [])[-49:] + [{'at': time.strftime('%Y-%m-%d %H:%M'), 'window': w['title'], 'program': w['app_name'], 'pressed': no['name']}]); print(f"(closed a popup: {w['title'] or w['app_name']}, with \"{no['name']}\")")
    return n

# ---- what was learned. Names of buttons and menus only, never what a person typed, opened or received
PARTS = {'button', 'menuitem', 'menubutton', 'menu', 'tab', 'checkbox', 'radiobutton', 'combobox', 'textfield', 'togglebutton', 'splitbutton', 'switch', 'disclosure', 'toolbar', 'word', 'cell', 'spinbutton', 'incrementor', 'slider', 'searchfield', 'link', 'window'}
SHARED = PARTS - {'cell', 'word', 'tab'}  # a cell, a tab or a word on a picture is often somebody's name or the title of a document
PERSONAL = re.compile(r'@|\d{3,}|https?:|www\.|[\\/~]|\.[A-Za-z]\w{1,9}\b|[$€£¥]\s*\d')  # the library has the same rule
OTHERS_ = re.compile(r'\b(recent(ly)?|reopen|history|favou?rites|bookmarks?|contacts?|people|chats?|conversations?|accounts?|profiles?|move( to)?|send to|zuletzt|verlauf|favoriten|kontakte|verschieben|récents?|historique|favoris|déplacer|recientes?|historial|favoritos|mover|recentes?|recenti|sposta|недавние|история|избранное|share with)\b|最近|历史|收藏|书签|联系人|历史记录|移动到|发送到', re.I)  # below these lie the files, the people and the places of somebody
def listening(port):  # the process that answers on this port of this computer, 0 when none does. Asking the port itself takes half a second when nobody is there
    if not WIN: return H.S.answering(port) if NAT else 1
    import ctypes; from ctypes import wintypes as T; f = ctypes.windll.iphlpapi.GetExtendedTcpTable; n = T.DWORD(0); f(None, ctypes.byref(n), 0, 2, 3, 0); b = (T.DWORD * (n.value // 4 + 64))(); n = T.DWORD(ctypes.sizeof(b))
    if f(b, ctypes.byref(n), 0, 2, 3, 0): return 0
    return next((b[1 + 6 * i + 5] for i in range(b[0]) if (b[1 + 6 * i + 2] & 255) << 8 | b[1 + 6 * i + 2] >> 8 & 255 == port), 0)
PORT = 9222 if WIN else 9222 + (os.getuid() - (501 if MAC else 1000)) % 100  # of pc's own browser. Everybody who has an account on this computer has one of their own: two may be signed in at the same time, and the browser of somebody else is never taken for it
def browser_pid(): return listening(PORT)
BROWSERS = {'chrome', 'google chrome', 'msedge', 'microsoft edge', 'chromium', 'brave', 'firefox', 'safari'}
HOST = re.compile(r'(?=.{4,60}$)([a-z0-9-]+\.)+[a-z]{2,}'); APPS = {'docs', 'mail', 'drive', 'calendar', 'maps', 'meet', 'studio', 'ads', 'business', 'console', 'admin'}
SHARED_HOSTS = set('github.io gitlab.io itch.io itch.zone netlify.app vercel.app pages.dev workers.dev web.app firebaseapp.com glitch.me herokuapp.com neocities.org surge.sh onrender.com fly.dev repl.co replit.app codepen.io blogspot.com wordpress.com weebly.com wixsite.com azurewebsites.net cloudfront.net amazonaws.com'.split())
def site(host):  # the part everybody shares: yourcompany.slack.com and slack.com are one website, docs.google.com is one of its own
    p = host.lower().split('.')
    if '.'.join(p[-2:]) in SHARED_HOSTS and len(p) > 2: return '.'.join(p[-3:])  # everybody has a site of their own there
    n = 3 if len(p) > 2 and len(p[-1]) == 2 and p[-2] in ('co', 'com', 'org', 'net', 'gov', 'ac', 'edu') else 2
    return '.'.join(p[-n - 1:] if len(p) == n + 1 and p[0] in APPS else p[-n:])
def key_of(w):  # what is learned belongs to a program, or to a website when the window is the browser of pc
    n = short(w)
    if n in BROWSERS and w.get('title'):
        try: tabs = json.loads(net(f'http://127.0.0.1:{PORT}/json', secs=.5).read()) if browser_pid() else []
        except (OSError, ValueError): tabs = []
        for t in tabs:
            if t.get('type') == 'page' and t.get('title') and w['title'].startswith(t['title'][:60]) and HOST.fullmatch(h := urllib.parse.urlsplit(t['url']).hostname or ''): return 'web_' + site(h)
        if NAT and w.get('hwnd') and w.get('pid') != browser_pid():
            if HOST.fullmatch(h := urllib.parse.urlsplit(page_in(w)).hostname or ''): return 'web_' + site(h)
    return 'web_' + site(n) if HOST.fullmatch(n) and not re.search(r'\.(exe|bin)$', w['app_name'], re.I) else re.sub(r'\W+', '-', n).strip('-')
def tips_for(app):  # what comes with this tool
    try: from pc_tips import LINUX, SAME, TIPS
    except ImportError: return []
    if app.startswith('web_'): return [*TIPS.get(app, []), *TIPS['chrome']]  # a website is the same on every system
    return [*(TIPS.get(app, []) if WIN or app == 'chrome' else []), *(t for d in (LINUX, SAME) for k, v in d.items() if app.startswith(k) and (d is SAME or SYS == 'linux') for t in v)]
def known(app): return load(KNOW / f'{app}.json', {'app': app, 'system': SYS, 'sequences': {}, 'controls': [], 'notes': []})
SHARE = ROOT / 'library-mode'; WHERE = ROOT / 'library-url'; AUTO = ROOT / 'library-auto'  # the last: what the person has said to handing on by itself what is learned. An "Always" for sequences that somebody has saved is no answer to that
def auto(): return mode() == 'on' and AUTO.exists() and AUTO.read_text().strip() == 'yes'
def mode(): return SHARE.read_text().strip() if SHARE.exists() else 'ask'
def library(app, put=None, more='', secs=5):  # the public library. Works without it too
    if mode() == 'off': return None
    if put is not None and 'id' not in put:  # whether a sequence worked (told) holds no names. The last door: whatever was noted by whichever way, nothing with the name of the person in it goes out
        put = {**put, 'controls': [c for c in put.get('controls') or [] if not of_person(c)], 'sequences': {n: q for n, q in (put.get('sequences') or {}).items() if not of_person(n + ' ' + json.dumps(q, ensure_ascii=False))}}
        if not put['controls'] and not put['sequences']: return None
    u = (WHERE.read_text().strip() if WHERE.exists() else 'https://pc.cooli.ai') + '/v1/' + (f'web/{app[4:]}' if app.startswith('web_') else f'{SYS}/{urllib.parse.quote(app)}') + more
    try: return json.loads(net(u, None if put is None else json.dumps(put).encode(), secs if put is None else 40, headers={'Content-Type': 'application/json', 'User-Agent': f'pc/{VERSION}'}).read())
    except (OSError, ValueError) as e: print(f'(library not reached: {e})', file=sys.stderr)
def tongue():  # the language of the menus: buttons have other names in another one
    if WIN:
        import ctypes
        return locale.windows_locale.get(ctypes.windll.kernel32.GetUserDefaultUILanguage(), 'en')[:2]
    if MAC: return (re.findall(r'[a-z]{2}', subprocess.run(['defaults', 'read', '-g', 'AppleLanguages'], capture_output=True, text=True).stdout) or ['en'])[0]
    return os.environ.get('LANG', 'en')[:2]
def calm(steps):  # keys that leave the program, delete or send are not for sharing, nor words spelled out with single keys. The library has the same rule
    row = 0
    for t in steps:
        if t[0] != 'key': row = 0
        for k in t[2:] if t[0] == 'key' else []:
            *held, last = k.lower().replace('enter', 'return').split('+'); row = row + 1 if not held and len(last) == 1 else 0
            if row > 2 or {'win', 'super', 'meta'} & {*held, last} or 'delete' in last or last in ('del', 'backspace') or last == 'return' and held or last in ('tab', 'space', 'f4', 'escape') and {'cmd', 'alt', 'option', 'command'} & set(held) or 'ctrl' in held and ('alt' in held or last == 'escape'): return False
    return True
def private(name, q):  # why a sequence stays on this computer; '' when it may go to everyone
    blank = lambda x: re.fullmatch(r'\{\w+\}', x); r = q.get('roles') or []
    if PERSONAL.search(f"{name} {q['about']}"): return 'its name or description looks personal'
    if of_person(f"{name} {q['about']} " + ' '.join(str(x) for t in q['steps'] for x in t)): return 'the name of the person stands in it'
    if len(r) != len(q['steps']): return 'it is from an older version'
    for t, z in zip(q['steps'], r):
        if t[1] != '*': return f'it also uses "{t[1]}"'
        if t[0] in ('drag', 'scroll', 'close', 'table'): return f'it uses "{t[0]}"'
        if t[0] == 'type' and not blank(t[2]): return 'it types a fixed text. Give it as x=VALUE'
        if t[0] not in ('type', 'key') and not blank(t[2]) and z not in SHARED: return f'"{t[2]}" is not a plain button, menu or field'
        if PERSONAL.search(' '.join(t[2:])): return f'{shlex.join(t[2:])} looks personal'
    return '' if calm(q['steps']) else 'it uses keys that delete, send or leave the program'
STEPS = {'click', 'double', 'right', 'type', 'key', 'wait', 'drag', 'scroll', 'close', 'table', 'place', 'hover', 'mark', 'save'}
def sound(s): return isinstance(s, dict) and isinstance(s.get('id'), str) and isinstance(s.get('about'), str) and isinstance(s.get('needs'), list) and isinstance(s.get('steps'), list) and all(isinstance(t, list) and len(t) > 2 and t[0] in STEPS - {'save'} and all(isinstance(q, str) for q in t) for t in s['steps']) and not private('', s)
def fetch(app):  # data only: steps this program knows, for this one app, never a command. Checked again here, whatever the library says
    k = known(app); got = library(app)
    if got:
        new = {n: q for n, q in (got.get('sequences') or {}).items() if re.fullmatch(r'[\w-]{1,70}', n) and sound(q) and q['id'] not in k.get('wrong', [])}
        ways = {n: new.pop(n) for n in list(new) if n.startswith('to-') and len(new[n]['steps']) > 1 and all(t[0] == 'click' and len(t) == 3 for t in new[n]['steps'])}  # where something is found
        own = {c: e for c, e in k.get('paths', {}).items() if 'id' not in e}; k['paths'] = {**{clean(q['steps'][-1][2]): {'name': q['steps'][-1][2], 'role': q['roles'][-1], 'way': [[t[2], r] for t, r in zip(q['steps'][:-1], q['roles'])], 'id': q['id'], 'lang': q.get('lang', 'en')} for q in ways.values()}, **own}
        mine = {n: q for n, q in k['sequences'].items() if 'id' not in q}; k['sequences'] = {**new, **mine}  # what was learned here goes first; what the library dropped goes
        k['controls'] = list(dict.fromkeys(k['controls'] + [c for c in got.get('controls') or [] if isinstance(c, str)])); store(KNOW / f'{app}.json', k)
    return k
def soon(app):  # what is known, without keeping anybody waiting for the network: asked at most once a day, and for no longer than a moment
    k = known(app)
    if time.time() - k.get('asked', 0) < 86400 or mode() == 'off': return k
    def go():
        try: fetch(app); store(KNOW / f'{app}.json', {**known(app), 'asked': time.time()})
        except (Fail, OSError): pass
    t = threading.Thread(target=go, daemon=True); t.start(); t.join(1.2); return known(app)
def told(app, q, ok):  # whether a sequence from the library worked, so that the good ones come first and the broken ones go
    if q.get('id') and mode() != 'off': threading.Thread(target=library, args=(app, {'id': q['id'], 'ok': ok}, '/ran')).start()
def line_for(name, app, q): return f"pc run {app} {name} {' '.join(x + '=...' for x in q['needs'])}  # {q['about']}" + (f" (from the library, worked for {q.get('worked', 0)})" if 'id' in q else '')
def share(app, k, name=None):  # what was just learned goes to everyone, once the person said so
    q = k['sequences'].get(name); why = q and (private(name, q) or next((f'what a window is called stands in "{x}": that may be a document or a person' for t in q['steps'] if t[0] != 'key' for x in t[2:4] if x[:1] != '{' and titled(x)), '')) or ''; m = mode(); k = {**k, 'controls': []} if name else k  # what the person was shown goes out, and nothing else
    if m in ('off', 'read') or not name and m != 'on': return
    if why: return print(f'kept on this computer only: {why}')
    if name and m == 'ask' and not asking() and not YOLO.exists(): return print('kept on this computer. With "pc library on" such ways go to everybody who uses pc, and the ones of others come here')
    if name and m == 'ask' and not YOLO.exists():
        a = ask(f'Share this with everyone who uses this tool?\n\n{app.removeprefix("web_")}: {name}, {q["about"]}\n' + '\n'.join('   ' + shlex.join([t[0], *t[2:]]) for t in q['steps'][:40]) + (f'\n   and {len(q["steps"]) - 40} more' if len(q['steps']) > 40 else '') + '\n\nOnly these names and steps, nothing that was typed.', 'Just this', 'Always')
        if a == 'No': SHARE.write_text('read'); return print('kept on this computer only: the person does not want to share. They can change it with: pc library on')
        if a == 'Always': SHARE.write_text('on')
    r = library(app, {'lang': tongue(), 'sequences': {name: q} if q else {}, 'controls': [c for c in k['controls'] if not PERSONAL.search(c) and not titled(c)] if mode() == 'on' else []})
    if r and name: print('shared with everyone' if name in r['shared'] else 'sent to the library; others see it once a second person learned the same' if name in r['waiting'] else f"kept on this computer only: the library refused it ({r['refused'].get(name)})")

# ---- learning by itself. Nobody has to think of it: every click tells where something is found (Format Background: Design > Background Styles), and every run of steps that went well can be repeated.
# The next one who names that button is led there, on this computer at once, on all others through the library. Only names that the program itself has given go in, never what was typed
DIARY = []  # what was done in this call: (program, step, role of what was pressed)
TRAIL = []  # the clicks that led to where the work is now: (name, role, window, when, program, whether it opened a panel, where the ribbon of a tab begins)
OPENS = {'tab', 'menubutton', 'splitbutton', 'menuitem', 'menu'}  # what unfolds something and does nothing else
PERSON = []  # what the person at this computer is called: neither that nor anything it stands in is ever noted
def of_person(s):
    if not PERSON:
        who = [os.environ.get('USERNAME') or os.environ.get('USER') or '', HOME.name]
        if WIN:
            import ctypes; b = ctypes.create_unicode_buffer(200); n = ctypes.c_ulong(200)
            try: ctypes.WinDLL('secur32').GetUserNameExW(3, b, ctypes.byref(n)) and who.append(b.value)
            except (OSError, AttributeError): pass
        else: import pwd; who.append(pwd.getpwuid(os.getuid()).pw_gecos.split(',')[0])
        PERSON.extend({x for w in who for x in [clean(w), *(q for q in re.split(r'[\s._-]+', clean(w)))] if len(x) > 2 or len(x) == 2 and not x.isascii()} - {'user', 'admin', 'administrator', 'home', 'owner', 'guest', 'public', 'the', 'pc', 'runneradmin', 'root', '用户', '管理员', '使用者', '系統管理員', 'ユーザー', '사용자', '관리자'} or {'\0'})
    q = clean(s); edge = lambda c, e: '' if re.match(f'[{EAST}]', c) else e  # Chinese, Japanese and Korean have no gaps between words, and names of two signs
    return any(re.search(edge(x[0], r'(?<!\w)') + re.escape(x) + edge(x[-1], r'(?!\w)'), q) for x in PERSON) or bool(re.search(r'\b(signed in|logged in|account manager|angemeldet|connect\u00e9|sesi\u00f3n iniciada)\b|\u5df2\u767b\u5f55|\u30b5\u30a4\u30f3\u30a4\u30f3\u6e08', q))
def plain_name(w, n):  # a name that everybody sees who uses this program: no document, no person, nothing that was typed
    s = re.sub(r'\s+', ' ', str(n.get('name') or '')).strip()
    if of_person(s): return ''
    t = re.sub(r'(?<=[^\W\d_]) ?/ ?(?=[^\W\d_])', ' ', s) if n['role'] != 'option' and s.count('/') < 3 and re.fullmatch(r"[^\W\d_][\w ',&().\u2026-]*( ?/ ?[^\W\d_][\w ',&().\u2026-]*)+", s) else s  # Convert / Save, Play/Pause: that is no path
    t = re.sub(r'\((\*?\.\w{2,5}[, ]*)+\)', '', t)  # Attach Disk Image (.iso, .img): kinds of files, and no file
    if not s or len(s) > 48 or PERSONAL.search(t) or n['role'] not in SHARED | {'tab'} or n['role'] == 'tab' and not fixed_tab(w, n): return ''
    return '' if titled(s) else s
def titled(s):  # is it what a window is called, or does the name of a document, a person or a page stand in it? The name of the program itself may
    names_ = load(NAMES, {}); q = clean(s); edge = lambda c, e: '' if re.match(f'[{EAST}]', c) else e; whole = lambda t: len(t) > 2 - (not t.isascii()) and re.search(edge(t[0], r'(?<!\w)') + re.escape(t) + edge(t[-1], r'(?!\w)'), q)  # Chinese, Japanese and Korean have no gaps between words
    for v in EVERY:
        t = [x for p in re.split(r' [-|\u2013\u2014:] ', clean(v['title'])) if (x := re.sub(r'\s*[\[(][^\])]*[\])]|\.[a-z]\w{1,4}$|[*\u25cf\u2022]', '', p).strip())]; own = {short(v), *(k for k, x in KNOWN.items() if x == short(v)), *(k for k, x in names_.items() if x == short(v)), *(t[-1:] if len(t) > 1 or a_dialog(v) else [])}
        if any(x not in own and (whole(x) or x == q) for x in t): return True
    return False
def fixed_tab(w, n): return n.get('cls') == 'NetUIRibbonTab' or w.get('cls') in ('#32770', 'NUIDialog') or 'ribbon' in clean(n.get('inside'))  # a tab of the program. In a browser or an editor it is a page or a document
def trod(w, n, in_menu, panel_):  # called for every click by name: which clicks led to this one?
    if short(w) in BROWSERS: return
    s = plain_name(w, n); now = time.time(); old = [x for x in TRAIL] if TRAIL and now - TRAIL[-1][3] < 30 and TRAIL[-1][4] == short(w) else []
    if old and (not old[-1][0] or OTHERS_.search(old[-1][0])) and (in_menu or w['id'] != old[-1][2] or old[-1][5]): TRAIL[:] = [('', 'menu', w['id'], now, short(w), panel_, 0)]; return  # below such a menu, however deep: the entry without a name keeps that in mind
    if not s or risk(w, s): TRAIL[:] = old[:1] if old and old[0][1] == 'tab' and n['role'] != 'tab' else []; return
    b = n.get('bounds') or {}; y = b.get('y', 0) + b.get('height', 0) / 2; z = H.U.GetDpiForWindow(w['hwnd']) / 96 if NAT and w.get('hwnd') else 1; below = lambda: old and old[0][1] == 'tab' and old[0][2] == w['id'] and (not old[0][6] or 0 < y - old[0][6] < 105 * z)  # in the ribbon that this tab shows, and not in a panel beside the page
    came_ = old and w['id'] != old[-1][2] and (load(FIRST, {}).get('ids', {}).get(w['id']) or 0) > old[-1][3] - .3  # the window that the last click has opened
    way = old if in_menu or came_ or old and w['id'] == old[-1][2] and len(old) > 1 and old[-1][5] else [] if n['role'] == 'tab' else old[:1] if below() else []
    if way and n['role'] in SHARED and clean(s) not in ANSWERS | KEEP_NOT and clean(s).removesuffix(' button') not in FRAME and not re.match(r'(close|cancel|ok|back|next|done)\b', clean(s)): place_known(key_of(w), s, n['role'], [[x[0], x[1]] for x in way])
    TRAIL[:] = [*way, (s, n['role'], w['id'], now, short(w), panel_, b.get('y', 0) + b.get('height', 0) if n.get('cls') == 'NetUIRibbonTab' else 0)][-6:]
def in_circle(name, way): return any(clean(s).rstrip('.\u2026') == clean(name).rstrip('.\u2026') for s, _ in way)  # "to find A press A" is no way to A. (Two windows after another can have a button of the same name)
def place_known(app, name, role, way):
    if in_circle(name, way): return
    k = known(app); d = k.setdefault('paths', {}); q = clean(name); e = d.get(q)
    if e and e['way'] == way: e['n'] = e.get('n', 0) + 1
    elif not e or 'id' in e or len(way) < len(e['way']) or time.time() - e.get('at', 0) > 86400: d[q] = {'name': name, 'role': role, 'way': way, 'n': 1, 'lang': tongue_()}; FRESH.add(app)
    else: return
    d[q]['at'] = round(time.time()); k['paths'] = dict(list(d.items())[-400:]); store(KNOW / f'{app}.json', k)
FRESH = set()  # programs about which something was learned that others do not know yet
SPEAKS = []
def tongue_(): SPEAKS or SPEAKS.append(tongue()); return SPEAKS[0]
LED = ['', '', None, None]  # which way was taken for the step that is being done now, what stands in it that nobody but the agent may press, the button of GNOME's kind whose menu was unfolded for it, and what had the cursor before
def all_shut(w):  # every menu that this program has open, one level after the other
    stuck_ = 0
    for _ in range(6):
        if not (was := E.popups(w['pid'])) or all(map(E.a_hint, was)): break  # an escape too many shuts a dialog
        UNROLLED[1] = []; H.press(w['hwnd'], 'escape'); nap(.06, True); end = time.time() + (.3 if WIN else .5)
        while (left := E.popups(w['pid'])) and (MAC or left == was) and time.time() < end: nap(.02)  # it fades away, or the desktop tells of it later than the program. A second escape would close what lies below it
        stuck_ += left == was
        if stuck_ > WIN: break  # on Windows once more: the first one may have shut only an explanation
DOTS = re.compile(r'(\.\.\.|\u2026)\s*$')
def belongs(v, w, had): return v['id'] == w['id'] or w['id'] in owners(v) or v['id'] not in had and not foreign(v)  # the window W itself, one of its own, or one that has come up since. Never another document of the same program, which the person may have in front of them
GENERIC = {'down', 'up', 'open', 'close', 'drop down', 'dropdown', 'drop-down', 'drop down button', 'combo box', 'combobox', 'edit', 'edit box', 'list', 'list box', 'listbox', 'button', 'text', 'text box', 'textbox', 'text field', 'textfield', 'value', 'spin box', 'spinbox', 'spinner', 'input'}  # what a part of a field is called by a program that has not named it
def fold_back(w, open_=True):  # a menu that GTK 3 unfolds inside the window stays open when a box in it has been ticked, and one of GTK 4 closes; both leave the cursor on their button. Whoever was led there never opened it, and would type into it. OPEN_: it may be open still
    b, f = LED[2:]; LED[2:] = None, None
    if not b: return
    H.settle(.05, .5); all_shut(w)
    if open_ and (c := E.now(b)) and 'checked' in c['states']: H.press(w['hwnd'], 'escape'); H.settle(.03, .3)
    if not (f and (c := E.focused()) and E.same(c['ref_id'], b) and (f := E.now(f))): return
    try: into(w, f)
    except Fail: pass  # what was asked for is done: a window comes up from it just now, and lies over the text
def into(w, f):  # gives the cursor to a control. GTK 4 takes that from nobody outside: a text is clicked there, and its cursor put back to where it stood
    try: E.act(f['ref_id'], 'focus'); return
    except Fail: at = E.caret(f['ref_id']) if hasattr(E, 'caret') and f['role'] in FIELDS else None
    if at is not None and H.is_front(w['hwnd']): own_press('click', w, f, {}); H.settle(.05, .4); E.caret(f['ref_id'], at)  # else a window has come up meanwhile, which would get that click
def sheet(w, t=None):  # the one large text that a window is there for
    o = w['bounds']; c = [x for x in (tree(w) if t is None else t) if x['role'] in ('textfield', 'textarea') and x.get('ref_id') and x['bounds']['width'] and 'offscreen' not in x['states']]
    return c[0] if len(c) == 1 and not {'readonly', 'disabled'} & set(c[0]['states']) and c[0]['bounds']['width'] * c[0]['bounds']['height'] > .4 * o['width'] * o['height'] else None
def lead(w, name, role=None, again=False):  # to a place that is known: unfolds one thing after the other. It never presses what does something by itself: only what unfolds, and, where that was learned here, what announces a window with three dots
    k = known(key_of(w)); e = k.get('paths', {}).get(clean(name)); e = None if e and in_circle(name, e['way']) else e
    if not e and (m := map_of(key_of(w))).get('items', {}).get(clean(name)) and m['items'][clean(name)][2]: x = m['items'][clean(name)]; e = {'name': x[0], 'role': x[1], 'way': x[2], 'lang': m.get('lang')}  # seen when somebody went through its menus
    if not e and ' > ' in name: e = {'name': name.split(' > ')[-1], 'role': role, 'way': [(s.strip(), 'menu') for s in name.split(' > ')[:-1]]}  # nobody has been there yet, but the name says the way
    if not e or e.get('lang', tongue_()) != tongue_() or role is not None and not fits(role, e): return False
    H.front(w['hwnd']); had = {v['id'] for v in windows()}; seen_unfold = {s for x in map_of(key_of(w)).get('items', {}).values() for s, r in x[2] if r == 'menuitem'}; hides = lambda c: hasattr(E, 'behind') and c.get('ref_id') and E.behind(w['hwnd'], [c])  # menus that opened when the program was learned
    slides = not WIN and getattr(H.S, 'kit', lambda h: '')(w['hwnd']) == 'GTK'  # GTK 4 shows what lies behind an entry in the same little window
    for s, r in e['way']:
        end = time.time() + 1.2; c = None
        while not c and time.time() < end:
            for h in E.popups(w['pid']):
                try: c = c or pick([x for x in labelled(E.find(h, s), 'menu') if x.get('ref_id')], s)
                except Fail: pass
            v = next((v for v in windows() if v['is_focused'] and v['pid'] == w['pid'] and belongs(v, w, had)), w); c = c or exact(v, s)
            if not c: nap(.04, True)
        if not c or risk(w, c.get('name')) or not (c['role'] in OPENS and (c['role'] in ('tab', 'menubutton', 'splitbutton', 'menu') or 'Expand' in (c.get('available_actions') or []) or 'haspopup' in (c.get('states') or []) or r == 'menuitem' and s in seen_unfold) or c['role'] == 'switch' and hides(c) or c['role'] == r == 'button' and arrow_at_end(c) or 'id' not in e and DOTS.search(str(c.get('name') or ''))):
            if c and 'id' not in e: LED[1] = f'. The last time it was found after "{s}" had been pressed: press that first if it is what is wanted'
            c = None; break
        if not {'selected', 'expanded', *(['checked'] if c['role'] == 'switch' else [])} & set(c.get('states') or []):
            if (c['role'] == 'switch' or slides and c['role'] == 'menubutton') and not LED[2]: LED[2:] = c['ref_id'], (E.focused() or {}).get('ref_id')
            open_ = set() if slides else set(E.popups(w['pid'])); own_press('click', v, c, {}); H.settle(.05, 1); end = time.time() + .4
            while open_ and c['role'] in ('menu', 'menuitem') and set(E.popups(w['pid'])) <= open_ and time.time() < end: nap(.015, True)
            if open_ and not again and c['role'] in ('menu', 'menuitem') and set(E.popups(w['pid'])) == open_:  # it stays shut: closed, and opened once more, as a person does it (Audacity after something new has come into its window)
                all_shut(w); return lead(w, name, role, True)
    if 'id' in e: told(key_of(w), e, bool(c))
    if not c: all_shut(w); fold_back(w)
    if not c and 'id' not in e and k.get('paths', {}).get(clean(name)) is e: del k['paths'][clean(name)]; store(KNOW / f'{key_of(w)}.json', k); return lead(w, name, role)  # that was no way to it: the one its menus show counts again
    if c: LED[0] = ' > '.join(s for s, _ in e['way'])
    return bool(c)
def by_words(w, name, role=None):  # File > Export > Export as PNG, in a program that nobody has learned yet
    *_, up, last = map(str.strip, name.split(' > ')); have = []
    if not last or not lead(w, name, role): return None
    end = time.time() + 1
    while time.time() < end:
        for h in E.popups(w['pid']):  # the topmost first: the menu that was opened last
            try: c = labelled(E.tree(h), 'menu')
            except Fail: continue
            have = [str(x['name'])[:40] for x in c if x.get('name') and x.get('ref_id')] or have
            if name.count(' > ') > 1 and up.lower() in map(str.lower, have): break  # still the menu above it, which may have an entry of that name too
            if n := pick([x for x in c if x.get('ref_id') and fits(role, x)], last): return w, n
            if not c and role is None and (n := in_popup(w, h, last)): return w, n
            if c: break  # not in the menus that lie below it
        if not E.popups(w['pid']) and (n := exact(w, last, role)): return w, n
        nap(.04, True)
    all_shut(w); raise Fail(f'there is no "{last}" in "{name.rsplit(" > ", 1)[0]}"' + (f'. There is: {" | ".join(dict.fromkeys(have[-40:]))}' if have else ''), 'NOT_THERE')
# ---- learning a program along two lines at the same time: what it shows by itself, and what the world knows about it
MAPS = ROOT / 'maps'; MAPS.mkdir(exist_ok=True)
def map_of(app): return load(MAPS / f'{app}.json', {'items': {}, 'web': {}})
MAPPING = threading.RLock()
def mapped(app, change):  # whatever is learned about a program is written down through here: its menus and the web are read at the same time, and neither may write over what the other has just found
    with MAPPING: k = map_of(app); change(k); store(MAPS / f'{app}.json', k); return k
def shortcut(c):  # what a control says about its keys: ('ctrl+s', 'alt h f d')
    import pc_learn as N
    k = N.combo(c.get('keys') or '') or ''; l = (c.get('letters') or '').strip(); l = l if re.match(r'alt\b', l, re.I) else ''; return k, ' '.join(x for p in l.split(',') for q in p.split() for x in (['alt'] if q.lower() == 'alt' else q.lower())) if ',' in l else N.combo(l) or ''
def command_of(w, k):  # what a shortcut presses in this program: Send, Move to Trash. By its map, else by its menus as they are now. '' when nobody tells it
    rows = [(x[0], x[3]) for x in map_of(key_of(w)).get('items', {}).values() if x[3]]
    if not rows and (at := (w['pid'], w['hwnd'])) not in BOUND:
        flat = lambda rows: [x for text, below in rows for x in [tuple(text.split('\t', 1))] * ('\t' in text) + flat(below)]
        try: BOUND[at] = flat(H.menus(w['hwnd']))
        except (Fail, OSError): BOUND[at] = []
    return next((n for n, q in rows or BOUND[at] if H.among(k, [q])), '')
BOUND = {}
PASS = re.compile(r'polkit|policykit|securityagent|askpass|pinentry|gcr-prompter')  # the programs with which Linux and a Mac ask for a password
def wants_password(): return not WIN and next((w for w in windows() if PASS.search(short(w))), None)
def waits_for(q):  # what it is for, in the words of the window itself
    try: t = [n['name'] for n in tree(q) if n['role'] == 'statictext' and len(n.get('name') or '') > 20]
    except Fail: t = []
    return f'the system asks for a password ("{(t or [q["title"]])[0][:140]}"), and only the person types that. Tell them. As soon as they have, it goes on by itself'
def blocks_(w): return any(v['pid'] == w['pid'] and v['id'] != w['id'] and w['id'] in owners(v) for v in windows()) and not H.U.IsWindowEnabled(w['hwnd'])
MENU_WORDS = set('file edit view insert format tools window windows help run debug options image layer layers select filter render object add mesh project build search go terminal selection shell layout arrange type effect effects plugins plug-ins macro macros settings playback audio video media game code navigate refactor source table tables data draw design page text item items document actions action profiles emulation system input machine devices record track tracks transport scene curve surface modify sketch simulation preferences extensions scripts colors colours palette compile program simulate generate datei bearbeiten ansicht einf\u00fcgen extras hilfe fenster bild ebene fichier affichage outils aide archivo editar ver herramientas ayuda \u6587\u4ef6 \u7f16\u8f91 \u89c6\u56fe \u67e5\u770b \u63d2\u5165 \u683c\u5f0f \u5de5\u5177 \u7a97\u53e3 \u5e2e\u52a9 \u9009\u9879 \u8bbe\u7f6e \u8fd0\u884c'.split())
FIRST_MENUS = set('file edit view datei ablage bearbeiten ansicht fichier \u00e9dition affichage archivo editar ver modifica visualizza arquivo exibir plik edycja widok bestand bewerken beeld \u0444\u0430\u0439\u043b \u043f\u0440\u0430\u0432\u043a\u0430 \u0432\u0438\u0434 \u6587\u4ef6 \u7f16\u8f91 \u89c6\u56fe \u67e5\u770b \u6a94\u6848 \u7de8\u8f2f \u6aa2\u8996 \u30d5\u30a1\u30a4\u30eb \u7de8\u96c6 \u8868\u793a \ud30c\uc77c \ud3b8\uc9d1 \ubcf4\uae30'.split())  # a row with one of these in it is a menu bar, and no row of buttons
MENU_WORDS |= FIRST_MENUS
MORE_MENUS = FIRST_MENUS | set('help tools window options format insert hilfe extras fenster einf\u00fcgen aide outils fen\u00eatre insertion ayuda herramientas ventana insertar aiuto strumenti finestra inserisci ajuda ferramentas janela inserir pomoc narz\u0119dzia okno \u0441\u043f\u0440\u0430\u0432\u043a\u0430 \u0441\u0435\u0440\u0432\u0438\u0441 \u043e\u043a\u043d\u043e \u5e2e\u52a9 \u5de5\u5177 \u7a97\u53e3 \u63d2\u5165 \u683c\u5f0f \u8aaa\u660e \u8996\u7a97 \u30d8\u30eb\u30d7 \u30c4\u30fc\u30eb \u30a6\u30a3\u30f3\u30c9\u30a6 \ub3c4\uc6c0\ub9d0 \ub3c4\uad6c \ucc3d'.split())
def a_bar(names): n = [bare_menu(x) for x in names]; return bool(FIRST_MENUS & set(n[:2])) or len(MORE_MENUS & set(n)) > 1  # Media | Playback | .. | Tools | View | Help is a row of menus as well. Run | Settings | Help may be three buttons
def bare_menu(s): return re.sub(r'\s*[(\uff08]\w[)\uff09]$', '', clean(s))  # \u6587\u4ef6(F)
USUAL = set('new open save close print export import undo redo cut copy paste delete duplicate select all none find replace toggle show hide view zoom window full screen fullscreen help about preferences settings options recent quit exit as file files folder insert format tools reset lock unlock add remove edit rename group ungroup image render animation play stop record search next previous back forward up down left right top bottom first last page pages layout grid ruler status bar toolbar sidebar panel manual support report bug update updates check for license release notes community communities user users online documentation reload refresh revert recover session library link append clean purge data pack unpack external workspace repeat history last operation batch object objects mode modes active item menu screenshot editor system info console interface color colour colours colors theme language print preview properties project create load run debug build test send share convert merge split join align sort filter table column columns row rows cell cells text font style size'.split())
def better_read(s, others):  # one line of a painted menu, read twice: that reading is right whose words are such as stand in menus. "Joggle Window" is Toggle Window, and the box before a word is no letter
    def worth(t): q = re.findall(r'[a-z]+', t.lower()); return sum(x in USUAL for x in q) / max(len(q), 1), t[:1].isupper()
    o = [x for x in others if same_words(x) and abs(len(same_words(x)) - len(same_words(s))) < 4 and len(set(same_words(x)) & set(same_words(s))) >= .6 * len(set(same_words(s)))]
    s = max([s, *o], key=worth)
    def right(m): w = m[0]; x = next((x for a, b in ('br', 'jt', 'fe', 'gc', 'qo', 'vu', 'it', 'lt') if w[0].lower() == a and (x := b + w[1:].lower()) in USUAL), None) if len(w) > 4 and w.lower() not in USUAL else None; return (x.capitalize() if w[0].isupper() else x) if x else w
    s = re.sub(r'[A-Za-z]+', right, s)  # the first letters are taken for each other most often: Becent, Joggle
    return m[1] if (m := re.fullmatch(r'\W*[A-Za-z0\d]\s+([A-Z][a-z]{2,}.*)', s)) and not re.match(r'(?i)a\s', s) else s
def drawn_menus(w, keep, end, titles=()):
    """The menus of a program that draws them itself, so that no name of them is to be had (Tk, Java, Blender, many old and many beautiful ones). As a person does it: the first one is opened, the pointer goes along the row, and what comes up is read from the picture. How many there were."""
    from PIL import Image, ImageChops
    import pc_learn as N
    import numpy as np
    h = w['hwnd']; H.front(h); f = area = H.frame(h); had = set(E.popups(w['pid']))
    def grab(a=area): return Image.frombuffer('RGB', (a[2], a[3]), H.region(*a), 'raw', 'BGRX', 0, 1).copy()
    if not titles:  # which words stand in a row at the top, and are they the names of menus?
        full = 0  # how often it was read since there is something in it
        while True:
            im = look(w); top = lambda i: i.crop((0, 0, i.width, int(min(i.height * .22, 260)))); strip = top(im); rows = {}; there_ = words(strip)
            for x in there_:
                if bare_menu(x['name']) in MENU_WORDS: rows.setdefault(round(x['at'][1] / 9), {})[round(x['at'][0] / 12)] = (x['name'], (f[0] + x['at'][0], f[1] + x['at'][1]))
            best = max(rows.values(), key=len, default={})
            if len(best) > 2 and (FIRST_MENUS & {bare_menu(n) for n, _ in best.values()} or a_bar([n for n, _ in best.values()])): break
            nap(.3); full += max(im.convert('L').resize((40, 30)).histogram()) < 1000
            if full > 1 or time.time() > end - 4 or not seen_change(im, now_ := look(w)) or len(there_) > 1 and not seen_change(strip, top(now_)): return 0  # it stands still, or that part of it does: a clock further down goes on for ever, and so does the title of a game. Large ones show an empty window for seconds before they paint anything
        titles = [best[k] for k in sorted(best)]
    base = np.asarray(grab()).astype(np.int16); many = 0; up = False; real_ = []
    def new(x, y):  # what has come up below this word: (its picture, where it is). A window of its own, or something drawn into the same one: then all that has changed around that place and hangs together
        if p := next((p for p in E.popups(w['pid']) if p not in had), None): real_.append(p); b = E.box(p); a = (int(b['x']), int(b['y']), int(b['width']), int(b['height'])); return (grab(a), a) if min(a[2:]) > 14 else None
        im = grab(); m = np.abs(np.asarray(im).astype(np.int16) - base).max(2) > 26; H_, W_ = m.shape; cx, cy = x - area[0], y - area[1]; l, t, r, b = max(0, cx - 30), min(H_ - 1, cy + 14), min(W_, cx + 30), min(H_, cy + 44)
        if m[t:b, l:r].mean() < .05: return None
        for _ in range(400):
            o = l, t, r, b; s = 14
            if m[t:b, max(0, l - s):l].mean() > .05 if l > 0 else False: l = max(0, l - s)
            if m[t:b, r:r + s].mean() > .05 if r < W_ else False: r = min(W_, r + s)
            if m[b:b + s, l:r].mean() > .05 if b < H_ else False: b = min(H_, b + s)
            if o == (l, t, r, b): break
        return (im.crop((l, t, r, b)), (l, t, r - l, b - t)) if r - l > 60 and b - t > 14 else None
    was_ = None; row_ = collections.deque(titles[:16]); again_ = True; before_ = set()
    while row_:
        name, (x, y) = row_.popleft()
        if time.time() > end: break
        got = None
        for how in ('glide', 'click') if up else ('click',):
            H.click(h, x, y) if how == 'click' else H.glide(x, y, .05); t0 = time.time(); last = None
            while time.time() - t0 < .8:
                time.sleep(.04); v = new(x, y)
                if v and last and last[1] == v[1] and v[1] != was_ and last[0].size == v[0].size and not ImageChops.difference(last[0], v[0]).getbbox(): got = v; break
                last = v
            if got: break
        if not got:
            up = False
            if again_ and not many and (np.abs((now_ := np.asarray(grab()).astype(np.int16)) - base).max(2) > 26).mean() > .002: base = now_; again_ = False; row_.appendleft((name, (x, y)))  # that click has only put away the welcome picture of the program
            continue
        up = True; pic, was_ = got; lines = []; keys_there = []; second_ = [c for c in words(pic, None, True) if not c.get('part')]; found_ = []
        def combo_(t): return N.combo(re.sub(r'(?i)\b(ctrl|alt|shift|strg|umschalt)\s*[^\w\s]?\s*(?=[\w\[\]/.,;=\\-])', r'\1+', t)) if re.match(r'(?i)\W*(ctrl|alt|shift|strg|umschalt|f\d{1,2}\b|del\b|ins\b|esc\b|home\b|end\b)', t) else None  # Ctrl* C is ctrl+c
        for c in second_: (k2 := combo_(c['name'])) and keys_there.append((c['at'][1], k2))
        for c in sorted((c for c in words(pic) if not c.get('part')), key=lambda c: c['at'][1]):
            if lines and abs(lines[-1][0]['at'][1] - c['at'][1]) < .6 * (c['box'][3] - c['box'][1]): lines[-1].append(c)
            else: lines.append([c])
        n = 0
        for l in lines:
            t = [c['name'] for c in sorted(l, key=lambda c: c['at'][0]) if re.search(r'\w', c['name'])]; k = ''
            if not t: continue
            if len(t) > 1 and combo_(t[-1]): k = combo_(t.pop())
            elif len(t) > 1 and re.match(r'(?i)\W*(ctrl|alt|shift|f\d)', t[-1]): t.pop()
            elif m := re.match(r'(.*?\S)\s+((?:(?:ctrl|alt|shift|cmd|win)\b.*|F\d{1,2}|del|ins))$', t[0], re.I): k = N.combo(m[2]) or ''; t = [m[1]] if k else t
            k = k or next((k2 for y2, k2 in keys_there if abs(y2 - l[0]['at'][1]) < .5 * (l[0]['box'][3] - l[0]['box'][1])), '')  # the second reading had it
            if len(t) == 1 and combo_(t[0]) and not re.search(r'[a-z]{4,}', re.sub(r'(?i)ctrl|shift|alt', '', t[0])): continue  # only the keys were read, and not what they do
            s = max(t, key=len); s = better_read(s, [c['name'] for c in second_ if abs(c['at'][1] - l[0]['at'][1]) < .5 * (l[0]['box'][3] - l[0]['box'][1])]).strip(' >\u25b6\u25ba\u2713\u2022'); s = re.sub(r'(?<=\w)\s?(\.\s?\.\s?\.|\u2026)$', '...', s)
            if len(s) > 1 and plain_name(w, {'name': s, 'role': 'menuitem'}): found_.append((s, k))
        mine_ = {clean(s) for s, _ in found_}
        if len(mine_) > 2 and len(mine_ & before_) > .7 * len(mine_): up = False; continue  # the menu beside it is still open: this word has none
        for s, k in found_: keep(s, 'menuitem', [[name, 'menuitem']], k, ''); n += 1
        before_ = mine_; many += bool(n)
    for _ in range(3):
        if not (H.popup_open() or set(E.popups(w['pid'])) - had if real_ else any(new(*at_) for _, at_ in titles[:16])): break  # one escape too many closes the window itself
        H.press(h, 'escape'); H.settle(.03, .3)
    return many
def arrow_at_end(n):  # has a line of a menu a little arrow at its end, so that more lies behind it? A lone sign that gets narrower to the right
    import numpy as np
    b = n['bounds']
    if b['width'] < 100 or b['width'] < 3.5 * b['height'] or b['height'] < 14: return False
    try: a = np.frombuffer(H.region(b['x'] + b['width'] - 64, b['y'] + 2, 62, b['height'] - 4), np.uint8).reshape(b['height'] - 4, 62, 4)[..., :3].astype(int).mean(2)
    except (Fail, ValueError): return False
    ink = abs(a - np.median(a)) > 35; cols = np.flatnonzero(ink.any(0))
    if not len(cols) or cols[0] < 34 or not 2 < cols[-1] - cols[0] < 15: return False
    up, low = (np.array([f(np.flatnonzero(ink[:, x])) for x in range(cols[0], cols[-1] + 1) if ink[:, x].any()]) for f in (min, max)); wide = low - up; mid = (up + low) / 2
    return bool(abs(mid - np.median(mid)).max() <= 1.6 and wide[:2].max() > wide[-2:].min() + 2 and wide.max() > 3)
def next_pages(w, c, note):  # GTK 3 tells of a menu behind a button only the page that is open. So it is opened once, and each line that leads on
    page = lambda: next((r for b, r in E.behind(w['hwnd'], [c])), [])
    def page_after(n):  # goes on from there, and waits until another page has come
        was = [x['name'] for x, _ in page()]; own_press('click', w, n, {}); end = time.time() + 1
        while time.time() < end:
            nap(.03, True)
            if (now := page()) and [x['name'] for x, _ in now] != was: H.settle(.03, .4); return page()
        return []
    try:
        LED[2:] = c['ref_id'], (E.focused() or {}).get('ref_id'); own_press('click', w, c, {}); H.settle(.05, .8)
        for n in [x for x, _ in page() if x['role'] == 'button' and not {'disabled', 'offscreen'} & set(x['states']) and arrow_at_end(x)][:8]:
            if not (new := page_after(n)) or clean(new[0][0]['name']) != clean(n['name']): break
            for x, _ in new[1:]: note(x, [[c['name'], c['role']], [n['name'], 'button']])
            if not page_after(new[0][0]): break  # its first line leads back
    except Fail: pass
    fold_back(w)
def opened_once(w, c):  # since 4.2 GTK 4 tells what is in a menu behind a button only while it is open: [(entry, the entries that lead to it)]
    got = []; end = time.time() + .8
    try:
        LED[2:] = c['ref_id'], (E.focused() or {}).get('ref_id'); own_press('click', w, c, {})
        while time.time() < end and not got: nap(.02, True); got = next((r for _, r in E.behind(w['hwnd'], [c])), [])
    except Fail: pass
    fold_back(w); return got
def off_picture(k, h): return not WIN and bool(k.get('items')) and k.get('told', 1) == 0 and H.told_in(h) > 5  # its page was made from the picture, with all the mistakes of that, and now the program tells its menus itself
def walked(w, secs=16):  # goes once through all tabs and menus and notes what is there, with its keys. It only unfolds; nothing is pressed that does something by itself
    app = key_of(w); h = w['hwnd']; end = time.time() + secs; out = {}; uses = {}; tabs_ = menus_ = 0; import pc_learn as N
    def keep(name, role, way, k='', l='', twice=set()):
        q = clean(name); e = out.get(q); full = lambda x: clean(' > '.join([*(s for s, _ in x[2]), x[0]]))
        if way and clean(way[-1][0]) == q: out.setdefault(full([name, role, way]), [name, role, way, k, l]); return  # called like its own menu: Commit > Commit
        if way and way[0][1] != 'tab' and (q in twice or e and e[2] and e[2] != way and not (k and k == e[3])):  # the same name in two menus means two things (Properties of the file, of the table): each goes by its whole way, neither by the bare name. Unless the same keys do both
            if e and e[2]: out[full(e)] = out.pop(q)
            twice.add(q); out.setdefault(full([name, role, way]), [name, role, way, k, l]); return
        if e and not e[2] and way and way[0][1] == 'tab': e[2] = way  # it was noted as lying in plain sight, and that is so only while this tab is open
        if e and len(e[2]) <= len(way): e[3], e[4] = e[3] or k, e[4] or l
        else: out[q] = [name, role, way, k or (e[3] if e else ''), l or (e[4] if e else '')]
    def note(c, way, up=''):  # UP: the letters that lead to the menu it stands in. Some programs tell the whole way, others only the last letter
        s = plain_name(w, c)
        if s and c['role'] != 'tab' and c['role'] in SHARED | {'option'} and clean(s) not in FRAME: c.get('says') and not PERSONAL.search(c['says']) and uses.update({clean(s): c['says'][:160]}); k, l = shortcut(c); keep(s, c['role'], way, k, l if not up or not l or l.startswith(up) else up + ' ' + l.removeprefix('alt').lstrip(' +'))
    def classic(rows, way, letters):  # the menu bar of an older program lies open to everybody
        for text, below in rows:
            t, _, k = text.partition('\t'); m = re.search(r'&(\w)', t); l = f'{letters} {m[1].lower()}' if letters and m else f'alt+{m[1].lower()}' if m and not way else ''; s = re.sub(r'&(.)', r'\1', t).strip(); n = {'name': s, 'role': 'menuitem'}
            if not s or not plain_name(w, n) or way and OTHERS_.search(way[-1][0]): continue
            if below: classic(below, way + [[s, 'menuitem']], l)
            else: keep(s, 'menuitem', way, N.combo(k) or '', l)
    read_ = set(); old = H.menus(h)
    if old and not WIN and not MAC and not any(b for _, b in old) and not blocks_(w): old = H.filled_menus(h) or old
    if old: classic(old, [], ''); menus_ = len(old)
    if old and not any(b for _, b in old) and not blocks_(w): menus_ = drawn_menus(w, keep, end, [(re.sub(r'&(.)', r'\1', a), p) for a, p in H.menu_spots(h) if a]) or menus_  # the row is one of Windows, what is in it the program draws itself
    def kept_(cut=True, **more):  # what was learned in another of its windows stays: an editor has other menus than the shell it belongs to. CUT: it was not looked through to the end, new_face goes on with it
        def add(k): exe_ = '' if host_of(w) else H.file_of(w['pid']) or ''; k.update({'exe': exe_} if exe_ and 'windowsapps' not in exe_.lower() else {}); old_ = k.get('items', {}) if k.get('lang') == tongue_() and not off_picture(k, h) else {}; uses and k.update(says={**k.get('says', {}), **uses}); k.update(items={**old_, **out}, lang=tongue_(), at=round(time.time()), cut=cut and k.get('cut', 0) + 1, buttons=sorted({*k.get('buttons', []), *read_}), **({} if WIN else {'told': max(k.get('told', 0), H.told_in(h))}), **{**more, 'tabs': max(more['tabs'], k.get('tabs', 0) if old_ else 0), 'menus': max(more['menus'], k.get('menus', 0) if old_ else 0)}); STARTS.get(app) and k.setdefault('start', STARTS[app])
        return mapped(app, add)
    if blocks_(w): return kept_(tabs=0, menus=menus_) if out else map_of(app)  # a question of the program lies over it: its tabs cannot be used now
    if w['id'] not in GROWN and (was := H.grow(h)): GROWN[w['id']] = (h, was); time.sleep(.2); H.settle(.05, 1); w = next((v for v in windows() if v['id'] == w['id']), w)  # a small window folds things up. From now on it is as large as this one
    try: H.front(h)
    except Fail:
        if not out: raise
        return kept_(tabs=0, menus=menus_)  # something stands before it and stays there. What the menu bar has told is known all the same
    off_ = lambda t: (s := [c for c in t if c['role'] in ('menu', 'menuitem', 'menubutton', 'button') and c.get('name') and clean(c['name']) not in FRAME]) and all('disabled' in c['states'] for c in s)
    try:
        t = E.tree(h, full=True); t0 = time.time()
        while off_(t) and time.time() - t0 < 15: wanted(); nap(.12, True); t = E.tree(h, full=True)  # everything in it is switched off: it is still loading
        end += time.time() - t0
        if not WIN and not any(b for _, b in old): old = H.menus(h) or old; classic(old, [], ''); menus_ = len(old)  # it was too busy with its start to tell what is in its menus
    except Fail:
        if not out: raise
        return kept_(tabs=0, menus=menus_)  # it is busy with a long list. Its menus are known all the same
    many = collections.Counter(c.get('up') for c in t if c['role'] == 'option'); lists = {c.get('up') for c in t if c['role'] == 'column'} | {None}
    [note(c, []) for c in t if c['role'] != 'option' or many[c.get('up')] < 13 and not getattr(t, 'cut', None) and c.get('up') not in lists and not (c.get('up') is not None and any(x['role'] == 'column' for x in t))]  # what a list holds is somebody's files or mail, and no command
    base = {(c['role'], c['name']) for c in t}; b = w['bounds']; top = E.box(h)['y'] + .3 * E.box(h)['height']
    for c, rows in E.behind(h, t) if hasattr(E, 'behind') else []:  # GNOME: a button, and the menu behind it is told without opening it
        if not rows and in_a_hurry(): break
        rows = rows or (opened_once(w, c) if time.time() < end else [])
        for n, up in rows: note(n, [[c['name'], c['role']], *([s, n['role']] for s in up)])
        read_.add(c['name']); menus_ += bool(rows)
        if c['role'] == 'switch' and sum(n['role'] == 'button' for n, _ in rows) > 3 and time.time() < end and not in_a_hurry(): next_pages(w, c, note)
    ribbon = [c for c in t if c['role'] == 'tab' and c.get('ref_id') and c.get('name') and c['bounds']['width'] and c['bounds']['y'] < top and fixed_tab(w, c)]; here = next((c for c in ribbon if 'selected' in c['states']), None)
    for c in ribbon if 1 < len(ribbon) < 25 else []:
        if time.time() > end or in_a_hurry() or clean(c['name']) in ('file', 'datei', 'fichier', 'archivo', '\u6587\u4ef6'): continue
        if c is not here:
            try: own_press('click', w, c, {}); H.settle(.05, 1); t2 = E.tree(h, full=True)
            except Fail: continue
        else: t2 = t
        tabs_ += 1; [note(x, [[c['name'], 'tab']]) for x in t2 if (x['role'], x['name']) not in base or c is here and x['bounds']['y'] > c['bounds']['y'] + c['bounds']['height'] - 4 and x['bounds']['y'] < top + 60]
    if here and tabs_ > 1:
        try: own_press('click', w, here, {}); H.settle(.03, .6)
        except Fail: pass
    box_, unit_ = E.box(h), unit(w); corner_ = lambda c: c['bounds']['width'] <= 40 * unit_ and c['bounds']['x'] - box_['x'] < 24 * unit_ and c['bounds']['y'] - box_['y'] < 24 * unit_  # the little picture in the corner of the window is a menu too, called System or whatever that is in the language of this Windows
    bar = [] if old or ribbon else [c for c in t if not corner_(c) and c['role'] in ('menuitem', 'menubutton') and c.get('ref_id') and c.get('name') and c['bounds']['width'] and c['bounds']['y'] < top and ('Expand' in c['available_actions'] or 'haspopup' in c['states']) and c['name'] not in read_ and plain_name(w, c)]
    plain_bar = [] if old or ribbon or bar else [c for c in t if c['role'] == 'menuitem' and c.get('ref_id') and c.get('name') and c['bounds']['width'] and c['bounds']['y'] < top and plain_name(w, c) and not corner_(c)]  # a row of titles that do not say that anything unfolds below them
    if plain_bar and short(w) not in BROWSERS:
        row = max((c['bounds']['y'] for c in plain_bar), key=lambda y: sum(abs(c['bounds']['y'] - y) < 6 for c in plain_bar)); plain_bar = [c for c in plain_bar if abs(c['bounds']['y'] - row) < 6][:14]; had = set(E.popups(w['pid'])); was_ = None
        for i, c in enumerate(plain_bar if len(plain_bar) > 2 and a_bar([c['name'] for c in plain_bar]) else []):  # as a person does: the first one is opened, then the pointer goes along the row, and each unfolds by itself. So nothing is pressed that would do something
            b = c['bounds']; at_ = int(b['x'] + b['width'] / 2), int(b['y'] + b['height'] / 2); rows = []; t0 = time.time()
            if time.time() > end: break
            try: own_press('click', w, c, {}) if not i else H.glide(*at_, .05)
            except Fail: break
            while time.time() - t0 < .6:
                nap(.03, True); new = [f for f in E.popups(w['pid']) if f not in had]
                if new and new != was_: H.settle(.02, .2); rows = [x for f in new for x in E.tree(f, full=True) if x['role'] in ('menuitem', 'checkbox', 'radiobutton', 'option')]
                if rows: break
            if not rows and not i: break  # nothing unfolds here
            menus_ += bool(rows); was_ = new
            for x in rows: note(x, [[c['name'], c['role']]], shortcut(c)[1])
        for _ in range(3):
            if not set(E.popups(w['pid'])) - had: break
            H.press(h, 'escape'); H.settle(.02, .3)
    if bar and short(w) not in BROWSERS:
        row = max(set(c['bounds']['y'] for c in bar), key=lambda y: sum(abs(c['bounds']['y'] - y) < 6 for c in bar)); bar = [c for c in bar if abs(c['bounds']['y'] - row) < 6][:14]
        def unfold(c, way, deep, up=''):  # opens one, reads it, and what is below it
            had = set(E.popups(w['pid'])); l = shortcut(c)[1]; up = l if not up or l.startswith(up) else up + ' ' + l.removeprefix('alt').lstrip(' +') if l else ''
            rows = []
            for how in ('expand', 'click') if 'Expand' in c['available_actions'] and deep else ('expand',) if 'Expand' in c['available_actions'] else ('click',):  # some say that they unfold, and do so only when they are really pressed
                try: E.act(c['ref_id'], 'expand') if how == 'expand' else own_press('click', w, c, {})
                except Fail: continue
                t0 = time.time()
                while not rows and time.time() - t0 < .5: nap(.03, True); rows = [x for f in E.popups(w['pid']) if f not in had for x in E.tree(f, full=True) if x['role'] in ('menuitem', 'checkbox', 'radiobutton', 'option')] or ([x for x in E.tree(h, full=True) if x['role'] == 'menuitem' and (x['role'], x['name']) not in base] if time.time() - t0 > .15 else [])
                if rows: break
            for x in rows:
                note(x, way, up)
                if deep and 'Expand' in x['available_actions'] and x.get('ref_id') and time.time() < end and not OTHERS_.search(x.get('name') or ''): unfold(x, way + [[x['name'], 'menuitem']], deep - 1, up)
            return bool(rows)
        stuck = 0
        for c in bar:
            if time.time() > end or in_a_hurry(): break
            old_ = set(E.popups(w['pid'])); got = False; lies = lambda: H.popup_open() or bool(set(E.popups(w['pid'])) - old_)  # a window of tools that always lies there is no menu, and escape does not close it
            def shows():  # some draw their menus inside their own window
                try: return any(x['role'] == 'menuitem' and (x['role'], x['name']) not in base for x in E.tree(h, full=True))
                except Fail: return False
            try: got = unfold(c, [[c['name'], c['role']]], 1); menus_ += bool(got)
            except Fail: pass  # it has gone while it was read
            own = got and not lies()
            if 'Collapse' in c['available_actions']:
                try: E.act(c['ref_id'], 'collapse'); H.settle(.02, .25)
                except Fail: pass
            for _ in range(3):
                if not lies() and not (own and shows()): break
                H.press(h, 'escape'); H.settle(.02, .3)
            else:  # some fade away slowly, or stay there unseen: only when the next ones do not unfold either is there something in the way
                stuck += 1
                if stuck > 1 and not got: break
    told_ = not WIN and getattr(H.S, 'kit', lambda h: '')(w['hwnd']) in ('GAIL', 'gtk', 'GTK', 'Qt') and not bare(t)  # GTK and Qt tell what menus there are
    if not (old or ribbon or menus_ or told_) and short(w) not in BROWSERS and sum(c['role'] in ('button', 'menuitem', 'tab', 'listitem', 'option') and bool(c.get('name')) for c in t) < 12: menus_ = drawn_menus(w, keep, end)  # nothing in it has a name: its menus may be to be seen all the same
    return kept_(in_a_hurry(), tabs=tabs_, menus=menus_, secs=round(secs - end + time.time(), 1))
WEB_FACE = r'''(() => {const USE='button,[role],a[href],input,select,textarea,[contenteditable=true],summary,[aria-keyshortcuts],[data-tooltip]',seen=new Set(),out=[],keys=/(?:ctrl|cmd|⌘|alt|⌥|shift|⇧|meta)[^\s,;)]*(?:\s?\+\s?[^\s,;)]+)*|^F\d+$|^[A-Z0-9?]$/i;
const say=e=>{let s=(e.getAttribute('aria-label')||e.getAttribute('data-tooltip')||e.getAttribute('data-title')||e.title||'').trim();if(!s){const c=e.cloneNode(true);c.querySelectorAll('kbd,svg,style,script,[aria-hidden=true]').forEach(x=>x.remove());s=(c.innerText||c.textContent||e.value||e.placeholder||e.name||'')}return s.replace(/\s+/g,' ').trim()};
const roots=[document];for(let i=0;i<roots.length;i++)roots[i].querySelectorAll('*').forEach(e=>{if(e.shadowRoot)roots.push(e.shadowRoot)});
for(const r of roots)for(const e of r.querySelectorAll('button,[role=button],[role^=menuitem],[role=tab],[role=switch],[role=checkbox],[role=radio],[role=option],a[href],input:not([type=hidden]),select,textarea,[contenteditable=true],summary,[aria-keyshortcuts],[data-tooltip],[title]')){
 if(e.title&&!e.matches(USE)){const q=e.getBoundingClientRect();if((e.innerText||'').trim()||e.parentElement&&e.parentElement.closest(USE)||e.querySelector(USE)||q.width<8||q.height<8||q.width>96||q.height>96||/^(IFRAME|ABBR|SVG|TIME)$/i.test(e.tagName))continue}
 let n=say(e);if(!n||n.length>60)continue;const k=e.getAttribute('aria-keyshortcuts')||[...e.querySelectorAll('kbd')].map(x=>x.textContent.trim()).join('+')||((n.match(/[(\[—–-]\s*([^()\[\]]{1,18})[)\]]?$/)||[])[1]||'');
 const g=e.closest('[role=menu],[role=menubar],[role=toolbar],[role=tablist],[role=dialog],nav,header,footer,aside,form,[role=navigation],[role=region],section');const b=e.getBoundingClientRect(),v=b.width>1&&b.height>1&&getComputedStyle(e).visibility!='hidden';
 const role=e.getAttribute('role')||({A:'link',INPUT:e.type=='checkbox'?'box':/button|submit|reset/.test(e.type)?'button':'field',TEXTAREA:'field',SELECT:'list',SUMMARY:'button'})[e.tagName]||(e.isContentEditable?'field':'button');const id=n+'|'+role;if(seen.has(id))continue;seen.add(id);out.push([n,role,g?(g.getAttribute('aria-label')||g.getAttribute('role')||g.tagName.toLowerCase()).slice(0,30):'',keys.test(k)?k.slice(0,30):'',v])}
return {title:document.title,url:location.href,canvas:document.querySelectorAll('canvas').length,rows:out.slice(0,600)}})()'''
MENU_ROW = r"""(() => {const F=/^(file|datei|fichier|archivo|arquivo|ficheiro|bestand|plik|soubor|súbor|fájl|arkiv|tiedosto|dosya|файл|αρχείο|文件|檔案|ファイル|파일|tệp|berkas|fișier|datoteka)$/i,said=e=>(e.innerText||'').trim();
for(const e of document.querySelectorAll('button,[role=button],[role=menuitem],a,div,span,li,td')){if(e.children.length>2||!F.test(said(e)))continue;const b=e.getBoundingClientRect();if(!b.width||b.top>200)continue;
 for(let p=e.parentElement,i=0;p&&i<4;i++,p=p.parentElement){const row=[...p.children].map(x=>[said(x),x.getBoundingClientRect()]).filter(([t,q])=>t&&t.length<24&&!t.includes('\n')&&q.width&&Math.abs(q.top-b.top)<8);if(row.length>2)return row.map(([t,q])=>[t,q.left+q.width/2,q.top+q.height/2])}}
return []})()"""
NO_MENU = re.compile(r'account|sign|log ?in|log ?out|share|publish|full ?screen|find|search|download|print|upgrade|buy|premium|^pro$|konto|anmeld|teilen|compte|partager|cuenta|compartir|\u767b\u5f55|\u767b\u5165|\u5206\u4eab|\u5171\u4eab|\u641c\u7d22|\u8d2d\u4e70', re.I)
def web_menus(f, app, title, secs=5):  # the menus of a program in a page, whatever they are made of: each one is opened, and what has come up is read. {name of a menu: [(entry, keys)]}
    import pc_learn as N, pc_web as W
    out = {}; end = time.time() + secs; news = lambda: f['js'](W.LIB + ';__pc.news().map(x=>[x.n,x.k])')
    for n, x, y in f['js'](MENU_ROW)[:16]:
        if NO_MENU.search(n) or risk({'title': title, 'app_name': app}, n) or time.time() > end: continue
        at = f['js']('location.href'); f['click_at_xy'](x, y); got = []; stop = time.time() + .5
        while time.time() < stop and not (got and len(got) == len(was)): was = got; f['wait'](.05); got = news()
        if f['js']('location.href').split('#')[0] != at.split('#')[0]: f['js']('history.back()'); f['wait_for_load'](5); break  # it was none
        if len(got) > 1: out[n] = [(a, N.combo(re.sub(r'\s*\+\s*', '+', k)) or '' if k else '') for a, k in got[:60]]
        elif not out: break
        f['press_key']('Escape'); f['wait'](.04)
    return out
def web_way(what, url):  # behind which menus of a page this lies
    e = map_of('web_' + site(urllib.parse.urlsplit(url).hostname or '')).get('items', {}).get(clean(what)); return [s for s, r in e[2] if r == 'menuitem'] if e else []
def web_face(app, name, want=''):  # a page as a program: everything that can be pressed on it, with its keys, and what it shows when it is asked for its shortcuts with ?
    import pc_learn as N, pc_web as W; W.Fail = Fail; W.STOP[0] = wanted
    b = W.Browser(PORT, dress=dress(browser()['Browser'])); W.FREE[0] = stayed; stayed()
    try:
        f = W.helpers(b, lambda *a: None, None, None, str(TMP)); url = name if re.match(r'https?://', name) else 'https://' + name; path_ = lambda u: urllib.parse.urlsplit(u)[2:4]; here_ = next((t for t in f['list_tabs']() if site(urllib.parse.urlsplit(t.get('url') or '').hostname or '') == app[4:] and (path_(url) in (('', ''), ('/', '')) or path_(url) == path_(t['url']))), None)
        if here_: f['switch_tab'](here_.get('targetId') or here_.get('id'))
        else: f['new_tab'](url)
        f['wait_for_load'](8); r = f['js'](WEB_FACE); end = time.time() + 4
        while len(r['rows']) < 8 and time.time() < end: time.sleep(.25); r = f['js'](WEB_FACE)
        items = {}; unseen = set()
        for n, role, group, k, seen in r['rows']:
            c = N.combo(re.sub(r'Control', 'Ctrl', k).split(' ')[0]) if k else ''; s = plain_name({'title': r['title'], 'app_name': app, 'cls': ''}, {'name': n, 'role': 'button' if role != 'link' else 'link'}) if len(n) < 49 else ''
            if s and (role != 'link' or len(s) < 32): (unseen.discard if seen else unseen.add)(clean(s)) if clean(s) not in items or seen else None; items.setdefault(clean(s), [s, role, [[group or 'page', 'group']] if group or role == 'link' else [], c or '', ''])
        if not here_ and (r['canvas'] or sum(x[1] == 'button' for x in items.values()) > 12) and f['js']('(() => {let e=document.activeElement;while(e&&e.shadowRoot&&e.shadowRoot.activeElement)e=e.shadowRoot.activeElement;return !e||!(e.isContentEditable||/^(INPUT|TEXTAREA|SELECT|IFRAME)$/.test(e.tagName))})()'):  # a program and no page to read: many of them show their keys when they are asked with a question mark
            was = f['js']('document.body.innerText.length'); f['press_key']('?'); time.sleep(.45); more = N.pairs(f['js']('(() => {const d=[...document.querySelectorAll("[role=dialog],dialog,.modal,[class*=hortcut],[class*=Modal]")].pop();return (d||document.body).outerHTML.slice(0,900000)})()')) if f['js']('document.body.innerText.length') > was + 120 else []
            rows = f['js']('(() => {const o=[];document.querySelectorAll("kbd").forEach(k=>{let p=k.parentElement;for(let i=0;i<4&&p;i++,p=p.parentElement){const ks=[...p.querySelectorAll("kbd")].map(x=>x.textContent.trim());const c=p.cloneNode(true);c.querySelectorAll("kbd").forEach(x=>x.remove());const t=c.textContent.replace(/\\s+/g," ").trim();if(t.length>2&&t.length<60){o.push([t,ks.join("+")]);break}if(t.length>=60)break}});return o.slice(0,200)})()')
            for t, k in [*more, *((t, N.combo(k)) for t, k in rows)]:
                t = re.sub(r'\s+(or|and|,|/|-)*\s*$', '', t).strip()
                if k and 2 < len(t) < 60: items.setdefault(clean(t), [t, 'key', [['keys it shows itself', 'group']], k, ''])
            f['press_key']('Escape')
        menus_ = web_menus(f, app, r['title']) if not here_ or not map_of(app).get('menus') else {}
        for m_, rows in menus_.items():
            for t, k in rows: s = plain_name({'title': r['title'], 'app_name': app, 'cls': ''}, {'name': t, 'role': 'menuitem'}); s and (clean(s) not in items or clean(s) in unseen and not items[clean(s)][2][:1] == [[m_, 'menuitem']]) and items.update({clean(s): [s, 'menuitem', [[m_, 'menuitem']], k or items.get(clean(s), ['', '', '', ''])[3], '']}); s and unseen.discard(clean(s))  # it stood in the page all the time, and nobody saw it: this is the way to it
        mapped(app, lambda m: m.update(items=items, lang=tongue_(), at=round(time.time()), tabs=0, menus=len(menus_), canvas=r['canvas'])); return r
    finally:
        page_, who_ = b.tab, asker(); b.w.shut(); b.sessions.clear(); b.mine.clear()
        if page_:  # whoever has asked goes on in this very page
            tab_of(who_).write_text(page_); h = HELD.get(who_)
            if h and not h.used:
                try: h.attach(page_)
                except (OSError, Fail): HELD.pop(who_, None)
FACES, VAIN = {}, {}  # how each window was built when its menus were looked at last; and how often that was in vain: {window: (how it was built and called, times)}
def new_face(w):  # a known program shows something of itself that it has not shown before: the ribbon behind its first page, the menus of another of its windows. Learned at once, and told
    if not NAT or not w or w.get('cls') == '#32770' or short(w) in BROWSERS or w['bounds']['width'] < 400 or os.environ.get('PC_ALONE') or not came_up(w) or w['id'] not in CLAIMED or foreign(w) or blocks_(w): return  # not one that the person has opened meanwhile and is writing in
    if (hs := E.popups(w['pid'])) and (E.open_menus(w['pid']) or any(OPEN_[h][1] for h in hs if h in OPEN_)): return  # one of its menus is open: what stands in it is no row of menus, and learning would close it before anybody has chosen something
    built = E._built(w['hwnd'])[1] if WIN else w['title']  # a document that is opened or closed changes the title
    app = key_of(w); k = map_of(app); items = k.get('items', {}) if k.get('lang') == tongue_() else {}
    if 0 < k.get('cut', 0) < 4 and not WIN: (w['id'], app) in [x[:2] for x in AFTER_CALL] or AFTER_CALL.append((w['id'], app, L.me().agent, set(items))); return  # somebody was in a hurry when it was learned: on with it
    if FACES.get(w['id']) == built: return
    more = 0 if WIN else H.told_in(w['hwnd']) - k.get('told', 10 ** 6)  # with a document open its menus may hold more than when they were learned (Kate begins with a page of welcome)
    if not WIN and w['id'] in FACES and more < 5: FACES[w['id']] = built; return
    face = built, w['title']; vain = VAIN[w['id']][1] if VAIN.get(w['id'], (0,))[0] == face else 0
    if vain > 2 and more < 5: return  # three times no row of menus, as in the File Explorer: reading all of it again after every step costs a tenth of a second each
    if not items and WIN: return  # nothing is known of it at all: pc study or pc open learn it whole. Elsewhere it is learned now: a choice of templates may have stood before it when it was opened
    has = {clean(e[2][0][0]) for e in items.values() if e[2]} | set(items) | {clean(x) for x in k.get('buttons', [])}; row = [re.sub(r'&(.)', r'\1', a).strip() for a, _ in H.menus(w['hwnd'])]
    end = time.time() + .5; hid = [c['name'] for c, r in E.behind(w['hwnd'], tree(w)) if len(r) > 3 or not r and clean(c['name']) not in {clean(x) for x in k.get('buttons', [])}] if not row and hasattr(E, 'behind') else []; row = row or hid  # GNOME: menus behind a button
    while not row:  # a ribbon may still be on its way
        t = tree(w); row = [c['name'] for c in t if c['role'] == 'tab' and c.get('name') and fixed_tab(w, c)] or [c['name'] for c in t if c['role'] in ('menuitem', 'menubutton') and c.get('name') and 'haspopup' in (c.get('states') or []) and c['name'] not in [m['name'] for m in t if m.get('aid') == 'SystemMenuBar']]  # the menu of the title bar moves and closes the window: every one has it
        if row or time.time() > end or not any(H.cls(x).startswith(('NetUI', 'MsoCommandBar')) for x in E._parts(w['hwnd'])): break
        nap(.1, True)
    if len(row) > 1 or hid: FACES[w['id']] = built
    else: VAIN[w['id']] = face, vain + 1
    fresh_ = [x for x in dict.fromkeys(row) if clean(x) not in has]
    if len(fresh_) < (1 if hid else 2) and more < 5: return
    if (w['id'], app) not in [x[:2] for x in AFTER_CALL]: AFTER_CALL.append((w['id'], app, L.me().agent, set(items))); print(f'(its menus hold {more} entries more than before. They are being learned now, the next answer tells them)' if more > 4 else '(it shows menus that it has not shown before: ' + ', '.join(fresh_[:9]) + '. They are being learned now, the next answer tells them)')
AFTER_CALL = []  # what is to be learned as soon as the answer has gone out: [(window, program, whose, what was known)]. No window: the program is to be opened
MEANWHILE = {}  # programs that are being opened while their agent is thinking: {name: event}
def arrives(app):  # the next call may be quicker than the program
    if (e := MEANWHILE.get(clean(app))) and not getattr(L.me(), 'learns', False):
        end = time.time() + 25
        while not e.is_set() and time.time() < end: wanted(); L.aside(e.wait, .05)
LEARNED = {}  # and what came of it, for the next answer: {agent: [lines]}
def in_a_hurry(): return getattr(L.me(), 'learns', False) and bool(L.TURN.askers)  # somebody wants to go on working: learning can wait
def after_call():  # the answer has gone out, and whoever got it is thinking: time to learn
    l = L.me(); l.learns = l.going = True  # kin of the next call of the same agent: what this one has claimed is not foreign to that one
    try:
        for x in [x for x in AFTER_CALL if x[2] == l.agent]:
            AFTER_CALL.remove(x); i, app, who, had = x
            if i is None:  # opened while whoever asked for it reads what is known of it
                try: opened([app]); w = OPENED.get(app); w and came_up(w) and UNTOUCHED.update({w['id']: (time.time(), w['pid'], app)})
                except Fail: pass  # the step that needs it says why
                finally: MEANWHILE.pop(clean(app)).set()
                continue
            w = next((v for v in windows() if v['id'] == i), None)
            if not w or in_a_hurry(): continue
            try: walked(w, 9)
            except Fail: continue
            more = {q_: e for q_, e in map_of(app).get('items', {}).items() if q_ not in had}
            if len(more) > 3: LEARNED[who] = ['NEW HERE, learned in the meantime:', *('  ' + x for x in page({'items': more}, 3600))]
    finally:
        l.learns = l.going = False
        if L.TURN.who is l: smaller()
NAMED = {'winword': 'Microsoft Word', 'excel': 'Microsoft Excel', 'powerpnt': 'Microsoft PowerPoint', 'outlook': 'Microsoft Outlook', 'msaccess': 'Microsoft Access', 'onenote': 'Microsoft OneNote', 'mspaint': 'Microsoft Paint', 'explorer': 'Windows File Explorer', 'chrome': 'Google Chrome', 'msedge': 'Microsoft Edge', 'code': 'Visual Studio Code', 'notepad': 'Windows Notepad', 'windowsterminal': 'Windows Terminal'}
def public_name(app, w=None):  # what the world calls it: never the title of a window, which may be somebody's document
    if app.startswith('web_'): return app[4:]
    s = NAMED.get(app) or (H.called(H.file_of(w['pid']))[0] if NAT and w and w.get('pid') and not host_of(w) else '') or next((n for n, e in load(NAMES, {}).items() if e == app), '') or app; return re.sub(r'\s+', ' ', re.sub(r'\.exe$|[\u00ae\u2122\u00a9]|\(.*?\)|\bv?\d+(\.\d+)+\b', '', s, flags=re.I)).strip() or app
LOOKING = {}  # what is being looked up at the moment: {program: thread}
def for_everybody(want, app=''):  # a wish as it may go to a search engine: without the names of open documents and of people, without addresses, numbers and files
    import pc_learn as N
    whole = lambda x: r'(?<![A-Za-z0-9])' + re.escape(x) + r'(?![A-Za-z0-9])'; plain_ = ' '.join(N.KEYS.values()); names_ = {y for v in list(EVERY) for x in re.split(r' [-|\u2013\u2014:] ', v['title'])[:-1] for y in (x.strip(' *\u25cf\u2022'), re.sub(r'\.[A-Za-z]\w{1,4}$', '', x).strip(' *\u25cf\u2022')) if len(y) > 2} | set(PERSON)  # what a window is called is the name of a document or a person
    for x in sorted(names_, key=len, reverse=True): want = want if re.search(whole(x), plain_, re.I) else re.sub(whole(x), ' ', want, flags=re.I if x in PERSON or ' ' in x else 0)  # but for "New Tab", which is a word of the program
    m_ = load(NAMES, {}); want = N.no_names(want, set(re.findall(r'[^\W\d_]{2,}', ' '.join([plain_, app, *(map_of(app)['items'] if app else ()), *NAMED, *NAMED.values(), *m_, *map(str, m_.values())]).lower())))
    return ' '.join(re.sub(r'\S*@\w\S*|(https?://|www\.)\S+|[a-z]:\\\S*|\\\\\S+|\S+\\\S+|(?<!\S)~?/\w[\w.-]*/\S*|\S+\.(txt|rtf|md|csv|json|xml|html?|log|pdf|docx?|xls[xmb]?|pptx?|od[tsp]|png|jpe?g|gif|svg|psd|tiff?|mp[34]|zip|eml|msg)(?![A-Za-z0-9])|(?<![a-z])[$\u20ac\u00a3\u00a5]\s?\d[\d.,]*|\d{5,}|(\d[ .()/-]?){7,}', ' ', want, flags=re.I).split())  # no address, number or file goes to a search engine
TOLD_OF = set()
def look_into(app, name, want='', secs=14):  # the second line: what the world knows. Kept for a month
    import pc_learn as N
    asked_ = clean(want)[:80]
    if of_person(name) and app.startswith('web_') or mode() == 'off': return {'keys': [], 'from': [], 'read': [], 'asked': {}}  # then nobody shall hear which programs are used here
    if h_ := map_of(app).get('how', {}).get(asked_): return {'keys': [], 'from': [], 'read': [], 'how': h_, 'asked': {}}  # looked up before
    want = for_everybody(want, app)
    k = map_of(app); old = k.get('web', {}); fresh_ = old.get('keys') and time.time() - old.get('at', 0) < 30 * 86400; r = N.research(name, want, secs, keys=not fresh_)
    if r['keys'] or not old and r['asked'].get('keys'): mapped(app, lambda k: k.update(web={'at': round(time.time()), 'keys': r['keys'], 'from': r['from']})); written_down()
    if r.get('how') and asked_: mapped(app, lambda k: k.update(how=dict([*((a, b) for a, b in k.get('how', {}).items() if a != asked_), (asked_, r['how'])][-8:]))); written_down()
    return r
def look_on(app, w):  # begins by itself when a program comes up that nothing is known about yet: by the time somebody needs it, it is there. Not when the person has turned the library off: then nobody shall hear which programs are used here
    if app in LOOKING or mode() == 'off' or map_of(app).get('web') or os.environ.get('PC_ALONE') or L.me() is L.MAIN: return
    name = public_name(app, w); LOOKING[app] = threading.Thread(target=lambda: look_into(app, name), daemon=True); LOOKING[app].start()
def table(app):  # the keys that come with this tool, or stand in the settings of this desktop: [[what, keys]]
    import pc_learn as N, pc_system as Y; return N.table(app) or (Y.keys() if app == OWN else [])
def keys_known(app, want=''):  # [(what, keys, where it is, from whom)], what fits best first
    import pc_learn as N
    k = map_of(app); own_ = table(app); ok = k.get('lang', tongue_()) == tongue_(); rows = [(e[0], e[3] or e[4], ' > '.join(s for s, _ in e[2]), 'program') for e in k.get('items', {}).values() if ok and (e[3] or e[4])] + [(a, b, '', 'pc') for a, b in own_] + [(a, b, '', 'web') for a, b in k.get('web', {}).get('keys', []) if WIN or app != OWN or not own_]  # what this desktop is set to counts, not what others write of it
    if c := N.combo(want): hit = [r for r in rows if r[1] == c or r[1].startswith(c + ' ')]; return hit if not re.fullmatch(r'\s*[^\W\d_]{3,}\s*', want) else list(dict.fromkeys([*keys_known(app, f'{want} {want}'), *hit]))  # delete, insert, tab, left: names of keys, and words for what is wanted as well
    q = [x for x in re.findall(r'\w+', clean(want)) if x not in N.LITTLE and (len(x) > 2 or not x.isascii() or x.isdigit())]; n = lambda r: sum(re.search(r'(?<!\w)' + re.escape(x[:max(3, len(x) - 2)] if len(x) > 4 else x), clean(r[0])) is not None for x in q)
    if not q: return sorted(rows, key=lambda r: ('pc', 'web', 'program').index(r[3]) if rows and any(x[3] == 'pc' for x in rows) else ('web', 'program', 'pc').index(r[3]))
    got = [(n(r), r) for r in rows]; most = max((a for a, _ in got), default=0); got = [r for a, r in got if a and a >= most - (len(q) > 2)]; seen_ = set()
    return [r for r in sorted(got, key=lambda r: (-n(r), len(r[0]))) if not ((clean(r[0]), r[1]) in seen_ or seen_.add((clean(r[0]), r[1])))]
def where_known(app, want, most=12):  # the places of a program whose names speak of what is wanted
    import pc_inside as I
    asks = re.search(r'\b(about|help|version|update)\b', want, re.I); says = map_of(app).get('says', {}); return I.places([e for e in map_of(app).get('items', {}).values() if asks or not re.match(r'about\b|check for updates', clean(e[0])) and not (e[2] and clean(e[2][0][0]) == 'help')], want, lambda e: ' '.join([*(s for s, _ in e[2]), e[0], says.get(clean(e[0]), '').replace('>', ' ')]), most, public_name(app))
def quicker(w, name):  # there is a shortcut for what was just clicked: said once, so that it is used the next time
    if a_dialog(w) or NAT and owners(w): return ''  # the button of that name in a dialog is something else than the command in the menu
    try:
        app = key_of(w); q = clean(name); e = map_of(app).get('items', {}).get(q)
        k = e and e[3] or next((b for a, b in table(app) if clean(a) == q), ''); who = L.me().agent, app, q
        if not k or who in TOLD_OF or H.leads_away(k) or not WIN and H.to_desktop(k) or not re.search(r'ctrl|cmd|alt\+|^f\d', k) or sum(x[:2] == who[:2] for x in TOLD_OF if len(x) > 2) > 40: return ''
        TOLD_OF.add(who); return f' (quicker the next time: key {k})'
    except (Fail, OSError, KeyError): return ''
def say_keys(rows, most=40): [print(f'  {a}: {b}' + (f'   ({c})' if c else '')) for a, b, c, _ in rows[:most]]; len(rows) > most and print(f'  and {len(rows) - most} more: pc keys APP WORD')
def main_of(w):  # the window of the program itself, when a small one of it lies in front
    if not NAT: return w
    o = {i: v for v in windows() if v['pid'] == w['pid'] for i in [v['id']]}; big = lambda v: v['bounds']['width'] * v['bounds']['height']
    while (up := next((o[i] for i in owners(w) if i in o), None)): w = up
    return max((v for v in o.values() if not v.get('minimized')), key=big, default=w) if big(w) < .25 * max(map(big, o.values()), default=0) and not H.U.GetWindowLongW(w['hwnd'], -16) & 0x10000 and not H.menus(w['hwnd']) else w  # one that can be made as large as the screen is a window of its own, however small: the larger one may be a document of the person
OWN = 'windows' if WIN else 'macos' if MAC else (os.environ.get('XDG_CURRENT_DESKTOP') or 'linux desktop').split(':')[-1].lower()  # what the system itself is kept under: on Linux each desktop has keys of its own
NAMED.update({'macos': 'macOS', **{x.lower(): f'{x} desktop' for x in ('GNOME', 'KDE', 'Xfce', 'MATE', 'LXQt', 'X-Cinnamon')}})
def program_of(name):  # (its key, its window when it is open)
    if clean(name) in ('windows', 'desktop', 'screen', 'system'): return OWN, None
    if re.fullmatch(r'([\w-]+\.)+[a-z]{2,}/\S*', name, re.I) and not os.path.exists(name): name = 'https://' + name  # example.com/page: a page of a website
    if re.match(r'https?://[^/]', name, re.I) and (h_ := urllib.parse.urlsplit(name).hostname): return 'web_' + site(h_), None  # a whole address
    q = clean(name).removesuffix('.exe'); k = KNOWN.get(q, load(NAMES, {}).get(q, re.sub(r'\.(msc|cpl)$', '', q))); import pc_learn as N  # its window says certmgr, not certmgr.msc
    try: open_ = any(short(v) not in BROWSERS and q in re.split(r' [-|\u2013\u2014] ', bare_title(v)) for v in windows())
    except Fail: open_ = False
    if not open_ and not is_program(q) and q not in load(NAMES, {}).values() and HOST.fullmatch(name.lower()) and not NO_SITE.search(name.lower()): return 'web_' + site(name), None  # never the name of a file or of an open document
    try: w = main_of(window(name)); return k if k in BROWSERS else key_of(w), w  # "chrome" is the program. Which page it shows at the moment is nobody else's business
    except Fail as e:
        a = key_of({'app_name': k + EXE * (k != q)})  # the file of a program may be called like a website: Photos is OneDrive.App.exe
        if NAT and k not in N.KEYS and not is_program(q) and not any(load(d / f'{a}.json', None) for d in (KNOW, MAPS)) and not any(pick(start_apps(x), name) for x in (False, True)) and not on_disk(q): raise (e if e.code != 'NOT_THERE' else Fail(f'"{name}" is neither open nor the name of a program here, so it is not looked up: it may be somebody\'s document. Name the program, or a website as github.com')) from None
        return a, None
NO_SITE = re.compile(r'\.(exe|txt|rtf|md|csv|json|xml|html?|log|pdf|docx?|xls[xmb]?|pptx?|od[tsp]|png|jpe?g|gif|svg|psd|tiff?|mp[34]|zip|msc|cpl)$')  # it looks like the name of a website, and is the one of a file
GESTURE = re.compile(r'\b(click\w*|drag\w*|hold\w*|press\w*|scroll\w*|wheel|ctrl|cmd|shift|alt)\b', re.I)
def page(k, most=5200):  # everything that a program can do, as one page: every menu a line, with the keys. And what its tools say of the hand they want: ctrl+click sets where the stamp takes from
    told = [f'{e[0]}: {u}' for e in k.get('items', {}).values() if (u := k.get('says', {}).get(clean(e[0]))) and GESTURE.search(u)]; told = [f'how they are used: {" | ".join(told)[:1800]}'] if told else []; g = {}; tops = {clean(e[2][0][0]) for e in k.get('items', {}).values() if e[2]}
    for n, r, way, key, let in k.get('items', {}).values():
        if way or clean(n) not in tops: s = n.rstrip('.\u2026') + ('..' if n.endswith(('...', '\u2026')) else ''); g.setdefault(' > '.join(s_ for s_, _ in way) or 'in plain sight', []).append((s, key))
    full = [f'{a}: ' + ' | '.join(s + (f' {k_}' if k_ and f'({k_})' not in s.lower() else '') for s, k_ in b) for a, b in g.items()]; much = sum(map(len, full))
    if much <= most: return full + told
    share = {a: max(4, int(len(b) * most / much)) for a, b in g.items()}; return told + [f'{a}: ' + ' | '.join(s + (f' {k_}' if k_ else '') for s, k_ in sorted(b, key=lambda x: not x[1])[:share[a]]) + (f' .. and {len(b) - share[a]} more' if len(b) > share[a] else '') for a, b in g.items()]
def fields_of(rows): return ' | '.join(f'{t or "(no name)"} [{k_}]' if k_ != 'button' else t for k_, t in rows)
PEEKING = [False]
def peeked(w, e):  # what is asked in the window that this command opens: it is opened, read, and closed again with escape
    had = {v['id'] for v in windows()}; PEEKING[0] = True
    try: step(['click', short(w), ' > '.join([*(s for s, _ in e[2]), e[0]])])
    finally: PEEKING[0] = False
    end = time.time() + 1.6; v = None
    while time.time() < end and not v: nap(.05, True); v = next((x for x in windows() if x['id'] not in had and (x['pid'] == w['pid'] or helper_of(x['pid']) == w['pid'])), None)
    if not v: return ''
    H.settle(.05, .6); plain_ = [c for c in tree(v) if not re.search(r'^[A-Za-z]:\\|^\\\\|\.\w{2,5}$', str(c.get('name') or '')) and c['role'] not in ('group', 'menu', 'toolbar', 'scrollbar', 'outline', 'handle', 'image', 'window', 'titlebar', 'unknown', 'treeitem', 'option') and clean(c.get('name')) not in (*FRAME, 'system', '&help')]; said = 'a file, as every window for opening and saving: type the whole path, key return' if H.file_line(v['hwnd']) else '; '.join(l for l in listed(plain_, 40) if not l.startswith('... more')); belongs_ = f' (it belongs to {short(v)}: [{short(v)}])' if v['pid'] != w['pid'] else ''; H.press(v['hwnd'], 'escape'); end = time.time() + 1
    while time.time() < end and any(x['id'] == v['id'] for x in windows()): nap(.05, True)
    return f'"{v["title"][:60]}"{belongs_} asks for {said}'[:900] + ('' if not any(x['id'] == v['id'] for x in windows()) else ' (it is still open)')
def commands_of(k): return [(str(x[0]), [str(u[0]) for u in x[2] or []]) for x in k.get('items', {}).values()]
CODE = re.compile(r'(?!.*\b(error|log|command)\b).*\b(console|prompt|scripter)\W*$', re.I)
def one_step(k, a):  # what comes at the end of nearly every job, and what makes most of the others shorter
    import pc_save as V
    if (x := next((' > '.join([*up, n]).rstrip('.\u2026') for n, up in commands_of(k) if CODE.match(n)), '')) and not any('pc in ' in t or x in t for t in tips_for(a)): print(f'- It takes code in a window of its own: {x}. One text there does what takes many steps by hand')
    if not WIN and V.ways(commands_of(k), 'xyz'): print(f'- Saving or exporting is ONE step, the ending says the kind: save {a} "/path/name.png". It finds the command, the kind, the name, answers what is asked, and tells what the file holds. The line look "/path/name.png" after it (or .pdf) shows the file itself')
def asks_first(w):  # a question stands where the program should be: what is to become of the letters that were open when it crashed. What it says and offers, or ''. Its two buttons are not what the program can do
    if not NAT or WIN or not a_dialog(w): return ''  # on Windows many a program is such a window itself
    t = tree(w); b = [c for c in t if c['role'] in ('button', 'splitbutton') and clean(c.get('name')) not in FRAME]
    return '\n'.join('  ' + x for x in listed(t, 24)) if 0 < len(b) < 5 and any(c['role'] in ('statictext', 'label', 'text', 'paragraph') and len(str(c.get('name') or '')) > 20 for c in t) and not any(c['role'] in ({*FIELDS} - {'cell'} | {'menu', 'menubar', 'menuitem', 'menubutton', 'tab', 'switch', 'checkbox', 'radiobutton'}) for c in t) else ''
def why_silent(w): say = getattr(H.S, 'silent', None) if NAT and not WIN else None; say and (t := say(w['pid'])) and print(t)
def handed_over(w, app, most=3600):  # what is known of a program, the moment it is there: whoever has learned it once begins at once
    k = map_of(app); a = short(w)
    if not k.get('items') or k.get('lang') != tongue_() or off_picture(k, w['hwnd']): return False
    import pc_inside as I
    print(f'KNOWN: everything it can do, with its keys. By name, wherever it is: pc click {a} "NAME"; quicker: pc key {a} KEYS'); [print('  ' + x) for x in page(k, most)]
    for n, s in list(k.get('asks', {}).items())[:6]: print(f'  {n} opens {s[:420]}')
    one_step(k, a); [print('- ' + x) for x in I.doors(H.file_of(w['pid']) if w.get('pid') else '')]; TOLD_OF.add((L.me().agent, app)); say_done(app, a); return True
def who_did(app, name): k = re.sub(r'\W+', '-', clean(name)).strip('-'); return k if k != app and not load(DONE / f'{app}.json', []) and load(DONE / f'{k}.json', []) else app  # one name in the menu, two programs behind it: Photos is the gallery, and shows a picture in another window of its own. The jobs are kept under the one that did them
def say_done(app, a, want=''):
    if (d := DOING.get(L.me().agent)) and (d.get('again') or d['parts']): DOING.pop(L.me().agent)  # what comes now is another job
    if jobs := done_before(app): print(f'DONE BEFORE with it, every line kept (pc know {a} N prints one):'); print('\n'.join(jobs)); blanks_told(app, a, want)
    return bool(jobs)
def studied(name, want=''):  # one call, and it is known: opened, all its menus read, its files read, looked up on the web at the same time, and what matters for WANT
    import pc_inside as I
    t0 = time.time(); app, w = program_of(name); r = {}; up, want = (['admin'], want[5:].strip()) if re.match(r'admin(\s|$)', want) else ([], want); k = map_of(app); at_once = not w and not up and NAT and L.me() is not L.MAIN and not RAISED and app != OWN and not app.startswith('web_') and app not in BROWSERS and bool(k.get('items')) and k.get('lang') == tongue_() and time.time() - k.get('at', 0) < 60 * 86400
    if at_once: MEANWHILE[clean(name)] = threading.Event(); AFTER_CALL.append((None, name, L.me().agent, None)); print(f'({name} is known, and is being opened now, while you read this: just go on with it)')
    if not w and not at_once and NAT and app != OWN and not app.startswith('web_'):
        try:
            print(opened([name, *up])); w = OPENED.get(name) or window(name); app = key_of(w); came_up(w) and UNTOUCHED.update({w['id']: (time.time(), w['pid'], name)})
            if map_of(app).get('start') != name: mapped(app, lambda m_: m_.update(start=name))
        except Fail as e: print(f'(it could not be opened: {e})')
    if w and NAT and not RAISED and H.above(w['hwnd']):  # one that is open already, and out of reach
        if modest(H.file_of(w['pid'])):
            try: print(f'(the one that is open runs as administrator and can only be looked at. A second one is started, with ordinary rights)\n{opened([name])}'); w = OPENED.get(name) or w; came_up(w) and UNTOUCHED.update({w['id']: (time.time(), w['pid'], name)})
            except Fail as e: print(f'(it could not be opened: {e})')
        else: print('IT RUNS AS ADMINISTRATOR: it can be looked at from here, but not used. The person can change that once, with: pc admin on')
    k = map_of(app); knew = bool(k.get('items')); q = public_name(app, w); q = next((m_['name'] for m_ in start_apps() if clean(m_['name']) == clean(name) and (host_of(w) or not set(clean(q).split()) & set(clean(name).split()))), q) if NAT and w else q; on_web = app.startswith('web_') and not w; exe = H.file_of(w['pid']) if NAT and w else k.get('exe') or '' if at_once else ''
    like = knew and bool(want) and any(sum(w_ in j['title'].lower() for w_ in I.words(want)) >= .5 * max(1, len(I.words(want))) for j in load(DONE / f'{who_did(app, name)}.json', []))  # a job like that was done here before: nobody has to be asked
    def out(): r.update({} if like else look_into(app, q, want))
    line = threading.Thread(target=out, daemon=True); line.start(); LOOKING[app] = line
    if on_web and mode() != 'off' or on_web and knew:
        try: web_face(app, name, want)
        except (Fail, OSError, KeyError, TypeError) as e: print(f'(the page could not be read: {str(e)[:120]})')
    if w and NAT and (not k.get('items') or k.get('lang') != tongue_() or time.time() - k.get('at', 0) > 60 * 86400) and short(w) not in BROWSERS and w['pid'] not in BOXES:  # one that takes code needs no menus, and nobody has to wait until they are read: pc learn does it
        for tries in range(3):  # one that has only just come up may show nothing yet, or be too busy to tell
            said_ = ''
            try:
                answers(w); w = main_of(gone_past(w))
                if q_ := asks_first(w): return print(f'{name} does not show its own window yet. This comes first:\n{q_}\nAnswer it: pc click {short(w)} "NAME", then the same study once more. What would be lost by an answer is for the person to decide')
                walked(w)
                if blocks_(w): w = main_of(gone_past(w))  # Impress asks for a template half a second after its own window has come up
            except Fail as e: said_ = str(e)
            if map_of(app).get('items') or time.time() - t0 > 12: break
            time.sleep(.6); w = next((v for v in windows() if v['id'] == w['id']), None) or OPENED.get(name) or w  # some put another window in the place of their first one
        said_ and print(f'(its menus could not be read: {said_})')  # what the web knows is there all the same
    k = map_of(app); there_ = I.inside(exe) if exe and not (w and host_of(w)) else {'dialogs': [], 'keys': []}; named = {clean(e[0]) for e in k.get('items', {}).values()}; e = where_known(app, want, 10) if want else []; peeks = []
    asks = k.setdefault('asks', {}); fresh_ = []; slow_ = 0
    for x in [x for x in e[:4] if x[0].endswith(('...', '\u2026')) and not re.match(r'(open|save|print|export as)\b', clean(x[0]))][:0 if like else 2]:
        if x[0] in asks: peeks.append(asks[x[0]])
        elif w and NAT and time.time() - t0 < (7 if fresh_ else 12) and slow_ < 2.5 and came_up(w) and not blocks_(w) and not risk(w, x[0]) and not foreign(w) and not draws_itself(w):  # never at the price of patience: whoever has asked is waiting. And where everything is painted it tells nothing
            slow_ = time.time()
            try: said = peeked(w, x)
            except Fail: said = ''
            slow_ = time.time() - slow_
            if said: peeks.append(said); fresh_.append((x[0], said))
    if fresh_: mapped(app, lambda k: k.setdefault('asks', {}).update(fresh_))
    most_ = max(3.0, time.time() - t0 + .3) if on_web and not knew else 6 if not knew else 1.2 if at_once else 2.5  # the page itself is what counts: what others write about it comes with the next answer
    while line.is_alive() and time.time() - t0 < most_: wanted(); L.aside(line.join, .1)
    k = map_of(app); n = len(k.get('items', {})); m = sum(bool(e_[3]) for e_ in k.get('items', {}).values()); g = k.get('web', {}).get('keys', []); a = short(w) if w else load(NAMES, {}).get(clean(name).removesuffix('.exe'), app) if at_once else name
    print(f'{q}, {"known already, ready" if knew else "learned"} in {time.time() - t0:.0f} s: ' + (f'{n} commands in {k.get("tabs", 0)} tabs and {k.get("menus", 0)} menus, {m} with keys. ' + ('It lies open in the browser of pc. In pc web: click("NAME"), press_key("KEYS"), fill("FIELD", "TEXT"), on a drawing click(x, y), drag(x1, y1, x2, y2), and save(r"PATH.svg") finds the export and puts the file there' if on_web else f'Each goes by its name, wherever it is: pc click {a} "NAME"; its keys are quicker: pc key {a} KEYS. It can be started with a file or a folder: open {shlex.quote(str(k.get("start") or name))} "{"C:" + chr(92) if WIN else "/"}.."') if n else 'nothing to press was found by name; its words are read from the picture: pc look ' + str(a) if w else 'these keys work whatever is in front: pc key windows KEYS. More about this computer: pc system' if app == OWN else 'it is not open, so its menus were not seen'))
    TOLD_OF.add((L.me().agent, app)); one_step(k, a); [print('- ' + x) for x in tips_for(app)]
    for x in I.doors(exe): print('- ' + x)
    say_done(who_ := who_did(app, name), a if who_ == app else name, want)
    if want and not DOING.get(L.me().agent, {}).get('again') and (d := DOING.setdefault(L.me().agent, {'at': time.time(), 'began': unlike(time.time()), 'apps': {}, 'want': {}, 'parts': []})): d['want'].update({app: want, re.sub(r'\W+', '-', clean(name)).strip('-'): want}); d['at'] = time.time()
    if m := re.search(r'Dispatch\("([\w.]+)"\)', ' '.join(I.doors(exe))):
        import pc_own as W_
        if x := W_.calls(m[1], want or 'new open save'): print(f'  in its own words, with constants by their names (acForm, xlUp, dbText, wdStory ..): ' + ' | '.join(x)[:1500])
    if want:
        if e: print(f'FOR "{want[:80]}":'); [print('  ' + ' > '.join([*(s for s, _ in x[2]), x[0]]) + (f'   {x[3] or x[4]}' if x[3] or x[4] else '') + (f'   ({u})' if (u := k.get('says', {}).get(clean(x[0]))) else '')) for x in e]
        for x in filter(None, peeks): print('  the window ' + x)
        told_ = set()
        for t, rows in I.fits(there_['dialogs'], want, lambda x: x[0] + ' ' + x[0] + ' ' + ' '.join(y for _, y in x[1]), 7, q):
            if t in told_ or len(told_) > 2 or len(rows) < 2: continue
            told_.add(t); first_ = next((x[0] for x in sorted(k.get('items', {}).values(), key=lambda x: -len(x[0])) if t and clean(x[0]).rstrip('.\u2026') and re.match(re.escape(clean(x[0]).rstrip('.\u2026')) + r'(\W|$)', clean(t))), ''); print(f'  its window "{t}"' + (f' ("{first_}" opens it)' if first_ else '') + f' has: {fields_of(rows)}'[:760])
        if g := [x for x in keys_known(app, want) if x[3] != 'program' and not any(x[1] in (y[3], y[4]) for y in e)][:6]: print('  more keys that fit: ' + ' | '.join(f'{x[0]} {x[1]}' for x in g))
        if not like and exe and not e:  # no command of its own fits: does its manual on this computer speak of it?
            import pc_learn as N
            for f_, x in [(f_, x) for f_, t in N.book(a if w else name, exe) for x in N.around(N.sentences(t), want, 1, 340)][:2]: print(f'  its manual on this computer, {f_}: {x}')
        how = r.get('how') or map_of(app).get('how', {}).get(clean(want)[:80]) or []
        if how: print(f'  how it is done, says {how[0]}: {how[1]}')
        for u, t in [x for x in r.get('read', []) if not how or x[0] != how[0]][:1 if how else 3]: print(f'  the web, {u}: {t[:340]}')
    if rows := page(k): print('EVERYTHING IT CAN DO, with its keys:'); [print('  ' + x) for x in rows]
    if x := [(t, c) for t, c in there_['keys'] if clean(t) not in named][:25]: print('  more keys, from its own file: ' + ' | '.join(f'{t} {c}' for t, c in x))
    have = {e_[3] for e_ in k.get('items', {}).values() if e_[3]}; more = [x for x in keys_known(app) if x[3] != 'program' and x[1] not in have and x[1] not in {c for _, c in there_['keys']}]
    if more: print('  keys that stand in no menu: ' + ' | '.join(f'{x[0][:48]} {x[1]}' for x in more[:36]) + (f' .. {len(more) - 36} more: pc keys {a} WORD' if len(more) > 36 else ''))
    if d := [t for t, _ in there_['dialogs'] if t]: print('  its windows: ' + ' | '.join(list(dict.fromkeys(d))[:40]))
    if line.is_alive():
        agent_ = L.me().agent
        def late():  # it has gone on reading while the agent thinks
            line.join(15); how_ = r.get('how') or []; x = ([f'  how it is done, says {how_[0]}: {how_[1]}'] if how_ else []) + [f'  {u}: {t[:340]}' for u, t in [x for x in r.get('read', []) if not how_ or x[0] != how_[0]][:1 if how_ else 2]] + (['  keys: ' + ' | '.join(f'{s_[:48]} {c}' for s_, c in r['keys'][:24])] if r.get('keys') else [])
            if x: LEARNED[agent_] = [*LEARNED.get(agent_, []), f'FROM THE WEB, about {q}:', *x]
        threading.Thread(target=late, daemon=True).start(); print('  (the web is still being read: what it says about this comes with the next answer)')
def twins(w, name):  # the commands of that name, when it stands in several menus: [(how deep, its whole way)], the one that lies least deep first
    q = clean(name); items = map_of(key_of(w)).get('items', {}); return sorted((len(x[2]), ' > '.join([*(s for s, _ in x[2]), x[0]])) for k, x in items.items() if k.endswith(' > ' + q)) if q not in items and ' > ' not in name else []
def known_as(w, name):  # a command called by its whole way, as the page of the program shows it: File > Export > Export G-code
    if ' > ' not in name: t = twins(w, name); return t[0][1] if t and (len(t) < 2 or t[0][0] < t[1][0]) else name  # Styles > Title and Insert > Field > Title: whoever says Title means the one that is nearer. Where both are equally near nobody can say, and the error names them
    items = map_of(key_of(w)).get('items', {}); parts = [clean(x).rstrip('.\u2026') for x in name.split(' > ')]
    if clean(name) in items: return name
    e = next((k for k, x in items.items() if clean(x[0]).rstrip('.\u2026') == parts[-1] and [clean(s).rstrip('.\u2026') for s, _ in x[2]][-len(parts) + 1:] == parts[:-1]), None); return items[e][0] if e and e == clean(items[e][0]) else e or name
def twins_in(app, name):
    try: return twins(window(app), name)
    except Fail: return []
NOT_NOTED = {}  # ways to what is called like a document or a person: (program, name) -> the way. Needed now, but never written down
def behind_button(w, q):  # is Q in the menus as they are now? In a bar they may hold more than when they were learned, and GNOME keeps them behind buttons. The way is noted then, also in a program that nobody has learned
    if q in GENERIC: return False
    bare_ = lambda x: clean(x).rstrip('.\u2026'); q_ = q.rstrip('.\u2026')
    def there(name, role, way):
        app = key_of(w); e = {'name': name, 'role': role, 'way': way, 'lang': tongue_()}
        if not all(plain_name(w, {'name': x, 'role': r}) for x, r in [(name, role), *way]): NOT_NOTED[app, q] = e; return True
        k = known(app); k.setdefault('paths', {})[q] = e; store(KNOW / f'{app}.json', k); return True
    def bar_(rows, way):
        for text, below in rows:
            t = re.sub(r'&(.)', r'\1', text.partition('\t')[0]).strip()
            if not below and bare_(t) == q_: return t, 'menuitem', way
            if below and (got := bar_(below, [*way, [t, 'menuitem']])): return got
    if got := bar_(H.menus(w['hwnd']), []): return there(*got)
    if getattr(H.S, 'kit', lambda h: '')(w['hwnd']) not in ('gtk', 'GTK'): return False
    for c, rows in E.behind(w['hwnd'], tree(w)):
        for n, up in rows:
            if q_ in (bare_(n['name']), bare_(' > '.join([c['name'], *up, n['name']]))): return there(n['name'], n['role'], [[c['name'], c['role']], *([x, n['role']] for x in up)])
    return False
def by_map(w, name, role=None):  # somebody has been there before: straight to it, before anything that is only called much like it is taken
    name = known_as(w, name); q = clean(name); app = key_of(w); m = map_of(app); e = known(app).get('paths', {}).get(q) or NOT_NOTED.get((app, q)); e = None if e and in_circle(name, e['way']) else e; x = m.get('items', {}).get(q) if m.get('lang') == tongue_() else None
    if not e and not x or role is not None and not fits(role, {'role': (e or {'role': x[1]})['role'] if e else x[1]}): return None
    had = {v['id'] for v in windows()}; way = e['way'] if e else x[2]
    if way and all(r in ('menuitem', 'menu', 'menubutton') for _, r in way) and hasattr(E, 'entry') and (n := E.entry(w['hwnd'], [*(s for s, _ in way), str(e['name'] if e else x[0])])): return w, n  # in a menu that need not be opened for it
    def there():
        for h in E.popups(w['pid']):
            try:
                if got := pick([c for c in labelled(E.find(h, name), 'menu') if c.get('ref_id') and fits(role, c)], name): return w, got
            except Fail: pass
        v = next((v for v in windows() if v['is_focused'] and v['pid'] == w['pid'] and belongs(v, w, had)), w); got = exact(v, name, role); return (v, got) if got and 'offscreen' not in (got.get('states') or []) else None
    if way and not lead(w, name, role): return None
    name = str(e['name'] if e else x[0]); end = time.time() + (.6 if way else 0)  # as the program writes it: "Save As..." is not found as "Save As", and "Table > Properties" is only called Properties
    while True:
        if got := there(): return (got[0], stood(got[1])) if LED[2] else got
        if time.time() > end or x and not E.popups(w['pid']) and time.time() > end - .45: break
        nap(.03, True)
    if E.popups(w['pid']): H.press(w['hwnd'], 'escape'); return None
    if x and (got := larger(w, name, role)): LED[0] = LED[0] or 'larger window'; return got  # it was seen in a window as large as the screen, and is folded up in this one
slug = lambda s: re.sub(r'[^A-Za-z0-9]+', '-', s).strip('-').lower()[:44]
def runs_of(diary):  # the runs of steps that somebody else could repeat: [(program, name, sequence)]
    out = []; run = []; app = None
    def end():
        s = run[:]; run.clear()
        while s and (s[0][0][0] == 'wait' or s[0][0][0] == 'key' and set(s[0][0][2:]) <= {'escape', 'esc'}): s.pop(0)
        while s and s[-1][0][0] == 'wait': s.pop()
        clicks = [x[0][2] for x in s if x[0][0] in ('click', 'double', 'right')]; types = sum(x[0][0] == 'type' for x in s)
        if not 3 <= len(s) <= 25 or not clicks or not any(x[0][0] == 'type' and len(x[0]) > 3 for x in s) or len({clean(c) for c in clicks}) < len(clicks): return  # mere clicking around is no skill: something has to be filled in, and nothing pressed twice
        needs = []; steps = []
        for t, r in s:
            if t[0] == 'type':
                b = re.sub(r'\W+', '_', (t[3] if len(t) > 3 else 'text').lower()).strip('_')[:30] or 'text'; b = b if re.fullmatch('[a-z]\\w*', b) else 'text'; b = b if b not in needs else next(f'{b}_{i}' for i in range(2, 99) if f'{b}_{i}' not in needs); needs.append(b); t = [t[0], '*', '{' + b + '}', *t[3:]]
            else: t = [t[0], '*', *t[2:]]
            steps.append(t)
        title = next((t[2] for t, r in reversed(s) if t[0] == 'wait' and r == 'window'), '') or clicks[-1]; name = slug(title)
        if not name: return
        q = {'about': (' > '.join(dict.fromkeys(clicks)))[:80] + (f', fills in {len(needs)}' if needs else ''), 'needs': needs, 'steps': steps, 'roles': [r for _, r in s], 'auto': 1, 'lang': tongue_()}
        if not private(name, q): out.append((app, name, q))
    for key, t, r in diary:
        if key != app: end(); app = key
        v = t[0]; ok = r != 'cell' and (v in ('click', 'double', 'right') and r in SHARED and len(t) == 3 and not PERSONAL.search(t[2]) or v == 'key' and calm([t]) and not all(len(x) == 1 for x in t[2:]) or v == 'wait' and r == 'window' and not PERSONAL.search(t[2]) or v == 'type' and (len(t) < 4 or not PERSONAL.search(t[3])))
        if ok: run.append(([v, '*', *map(str, t[2:4] if v in ('type', 'click') else t[2:])], 'textfield' if v == 'type' else r))
        elif v != 'wait': end()
    end(); return out
def learn_by_itself():  # at the end of a call that went well
    for app, name, q in runs_of(DIARY):
        k = known(app); s = k['sequences']; same = next((n for n, x in s.items() if [y[0::2] if y[0] == 'type' else y for y in x['steps']] == [y[0::2] if y[0] == 'type' else y for y in q['steps']]), None)
        if same: s[same]['n'] = s[same].get('n', 1) + 1
        elif sum('auto' in x for x in s.values()) >= 40 or name in s and f'{name}-2' in s: continue
        else: s[name if name not in s else f'{name}-2'] = q; FRESH.add(app)
        store(KNOW / f'{app}.json', k)
def hand_on(apps):  # to everybody, in the background and without a word: what is new since the last time
    for app in apps:
        for _ in range(6):
            k = known(app); new = {n: q for n, q in k['sequences'].items() if 'auto' in q and not q.get('sent') and 'id' not in q}; ways = {f'to-{slug(e["name"]) or "x" + format(__import__("zlib").crc32(e["name"].encode()), "08x")}': (c, e) for c, e in k.get('paths', {}).items() if not e.get('sent') and 'id' not in e}
            put = {n: {x: q[x] for x in ('about', 'needs', 'steps', 'roles')} for n, q in list(new.items())[:5]}
            for n, (c, e) in list(ways.items())[:5 - len(put)]: way = e['way'] + [[e['name'], e['role']]]; put[n] = {'about': f'where to find {e["name"]}: ' + ' > '.join(x for x, _ in e['way']), 'needs': [], 'steps': [['click', '*', x] for x, _ in way], 'roles': ['button' if r == 'tab' else r for _, r in way]}
            if not put: break
            r = library(app, {'lang': tongue_(), 'sequences': put, 'controls': []})
            if not r: return
            k = known(app)
            for n in put:
                if n in new and n in k['sequences']: k['sequences'][n]['sent'] = 1
                elif n in ways and ways[n][0] in k.get('paths', {}): k['paths'][ways[n][0]]['sent'] = 1
            store(KNOW / f'{app}.json', k); written_down()
def after_work(ok):  # the end of a call
    try:
        if ok and DIARY: learn_by_itself()
        if FRESH and auto(): apps = sorted(FRESH); FRESH.clear(); threading.Thread(target=hand_on, args=(apps,), daemon=True).start()
    except Exception as e: os.environ.get('PC_DEBUG') and print(f'(learning: {type(e).__name__}: {e})', file=sys.stderr)  # it must never spoil the work itself
    finally: DIARY.clear()
def ask_to_share():  # once, when the work is over and there is something to share for the first time
    if not asking() or mode() not in ('ask', 'on') or AUTO.exists() or not FRESH: return
    ways = [f'{e["name"]}: under ' + ' > '.join(s for s, _ in e['way']) for app in sorted(FRESH) for e in known(app).get('paths', {}).values() if 'id' not in e and not e.get('sent')]; new = [f'{app}: {n}, {q["about"]}' for app in sorted(FRESH) for n, q in known(app)['sequences'].items() if 'auto' in q and not q.get('sent')] + ways
    if not new: return
    a = ask('May this computer share what it learns about programs with everybody who uses pc? It would begin with this:\n\n' + '\n'.join('   ' + x[:110] for x in new[:12]) + (f'\n   and {len(new) - 12} more' if len(new) > 12 else '') + '\n\nOnly names of buttons and menus and their order go out, never anything that was typed or written. In return it knows what others have found out.', 'Yes, always')
    if a == 'Yes, always': SHARE.write_text('on'); AUTO.write_text('yes'); after_work(False)
    elif a == 'No': AUTO.write_text('no'); mode() == 'ask' and SHARE.write_text('read')

# ---- the steps
def fits(role, c): return role is None or c['role'] == role or isinstance(role, tuple) and c['role'] in role
MUTE = {}  # windows whose controls did not answer in time: when, and how often in a row
def mute(w): at, n = MUTE.get((w['hwnd'], w['title']), (0, 0)); return n > 1 and time.time() - at < min(60, 8 * 2 ** (n - 2))  # once is only busy
def exact(w, name, role=None, had=None):  # quick: ask for this very name instead of reading the whole window. HAD: {window: its controls}, what was read in this very moment. Only Windows can look for a name; elsewhere all of a window is read for that, and once is enough
    if NAT:
        if mute(w): return None
        try:
            t = None if had is None else had[w['hwnd']] if w['hwnd'] in had else had.setdefault(w['hwnd'], tree(w))
            if t is not None and not sluggish(w): got = [n for n in t if str(n.get('name') or '').lower() == name.lower()]
            elif sluggish(w): got = [n for n in (tree(w) if t is None else t) if clean(n.get('name')) == clean(name)]  # read once and kept: quicker than to ask for every name
            else: t0 = time.time(); got = labelled(E.find(w['hwnd'], name), None); slow_to_tell(w, time.time() - t0)
            if not got and str(w.get('cls')).startswith(('Qt', 'gdkWindow', 'SunAwt', 'wxWindow')): got = [n for n in (tree(w) if t is None else t) if clean(n.get('name')) == clean(name)]  # these write the key into the name (Media Alt+M), and asked for the bare name they know nothing of it
            [c.__setitem__('win', w['id']) for c in got]; LOOKED_AT.extend(got); return pick([n for n in got if n.get('ref_id') and fits(role, n)], name)
        except Fail as e:
            if e.code == 'APP_UNRESPONSIVE': raise
            return None  # that window has just closed, or does not tell: the next one is asked
    try: d = ad('find', window_id=w['id'], name=name, exact=True, limit=8, role=role) or {}
    except Fail: return None
    return pick([m for m in d.get('matches') or [d.get('match')] if m and m.get('ref_id')], name)
FOLDS = re.compile(r"^(open |show |expand |toggle )?(the )?((main |app |navigation |side ?bar )?menu|navigation( pane)?|side ?bar|nav|more( options| actions| commands| tools| items| app bar| controls)?|see more|show more|overflow( menu)?|toolbar options|ribbon display options|all apps|hamburger)( button)?$|^(\\.\\.\\.|[\u2026\u22ef\u2630\u2261\u00bb])$|^(打开导航|导航|更多(选项|操作|命令)?|菜单|展开|显示更多|查看更多|その他(のオプション)?|メニュー|더 ?보기|메뉴|mehr( optionen)?|menü|plus( d.options)?|más( opciones)?|mais( opções)?|altro|ещё|еще|меню)$", re.I)
FOLD_IDS = {'TogglePaneButton', 'PaneTogglePaneButton', 'MoreButton', 'OverflowButton', 'SeeMoreButton', 'MoreOptionsButton', 'OptionsButton'}
GROWN = {}  # windows that were made larger for the moment, and how they stood before
def a_file(w, name):  # can NAME only be a file or a folder that this window shows? Of a folder only when the commands of that program are known, and this is none of them
    if WIN or short(w) not in getattr(H, 'FILES', ()) or ' > ' in name: return False
    return bool(DRAGS[0] or re.search(r'\S\.\w{1,8}$', name) or (k := map_of(key_of(w)).get('items')) and not {q := clean(name), q.rstrip('.\u2026')} & {*k, *ANSWERS})
def files_drawn(w, t=None):  # where a file manager shows files and tells nothing of them, as Thunar does with its icons. None: it is no such one
    if WIN or short(w) not in getattr(H, 'FILES', ()) or a_dialog(w): return None
    t = t or E.tree(w['hwnd'], full=True); got = []; area = lambda b: b['width'] * b['height']
    for i, c in enumerate(t):
        if c['role'] != 'group' or area(c['bounds']) <= .15 * area(w['bounds']): continue
        its = t[i + 1:next((j for j in range(i + 1, len(t)) if t[j]['depth'] <= c['depth']), len(t))]
        if all(x['role'] == 'scrollbar' for x in its): got.append(c['bounds'])
    return max(got, key=area, default=None)
def file_on(w, name, seen, b, chosen=''):  # the file NAME among the words SEEN on a picture, in the box B where the files lie. The whole of what stands there counts, sign by sign: report.txt.bak is another file than report.txt, photo.png another than photo.jpg, and so is one whose long name only begins like that. CHOSEN: what was asked for, once the program itself has said that NAME is what is chosen now. Then it is there, and a sign of it may have been read wrongly. Two lines of one name overlap a little as they are read, two rows of a list do not
    o, q = w['bounds'], same_words(name); out = []; says = lambda r: ''.join(x['name'] for x in r); bare = lambda s: re.sub(r'\s+', '', plain(s))
    for x in sorted((x for x in seen if not x.get('part') and x.get('box') and 0 <= o['x'] + x['at'][0] - b['x'] < b['width'] and 0 <= o['y'] + x['at'][1] - b['y'] < b['height']), key=lambda x: x['box'][1]):
        if up := next((r for r in out if goes_on(r[-1]['box'], x['box'], 1)), None): up.append(x)
        else: out.append([x])
    its = [r for r in out if bare(says(r)) == bare(name)] or chosen and ([r for r in out if same_words(says(r)) == q] or [r for r in out if misread(q, same_words(says(r))) or likened(says(r)) == likened(name)]) or []
    if len(its) != 1 or chosen and chosen != name and sum(same_words(re.sub(r'\.\w{1,8}$', '', says(r))) == same_words(chosen) for r in out) > 1: return None  # report: is it report.txt or report.pdf?
    return {**its[0][0], 'name': name, 'read': says(its[0]), 'box': around_all(its[0])}
def word_of(w, seen, name): p = a_file(w, name) and files_drawn(w); return file_on(w, name, seen, p) if p else pick_word(seen, name)  # what is called NAME on the picture of this window
ADDS = [False]  # while something is pressed that is to be chosen beside what is chosen already
DRAGS = [False]  # while something is dragged by its name: in a file manager that is an entry, and so is what it is dragged onto
def rolled(w, n):  # a list that says where each of its entries lies and goes to none of them on request, as in KDE: with the wheel over it. What the first turns move says how many more it takes. The entry, in sight as a whole; or None
    try: at = lambda: E.where(n['ref_id']); o, b = E.where(E.shelf(n['ref_id'])), at()
    except Fail: return None
    if not b['width'] or min(b['x'], b['y']) < -1 << 30: return None  # GTK 3 and LibreOffice do not say where something lies that is out of sight
    f = w['bounds']; x, y = max(o['x'], f['x']), max(o['y'], f['y']); room = {'x': (x, min(o['x'] + o['width'], f['x'] + f['width'])), 'y': (y, min(o['y'] + o['height'], f['y'] + f['height']))}
    if min(q - p for p, q in room.values()) < 30: return None
    def off(b, k): p, q = room[k]; c = b['width' if k == 'x' else 'height']; return b[k] - p if b[k] < p or c > q - p else max(0, b[k] + c - q)
    def turn(k, side):  # and where it lies then. It glides; and the time counts from the first answer: a busy program comes to the wheel only later
        was = b; H.wheel(w['hwnd'], int(sum(room['x']) / 2), int(sum(room['y']) / 2), k, side); now, last, t0 = at(), None, time.time()
        while (now != last or now == was) and time.time() - t0 < (.35 if now == was else 1.5): last = now; time.sleep(.03); now = at()
        return now
    end = time.time() + 4
    for a in ('y', 'x'):
        side, one = a == 'x', 0
        while (d := off(b, a)) and time.time() < end:
            k = max(1, min(400, round(abs(d) / one))) if one else 1; k = k if (d > 0) == side else -k; was = b
            try:
                b = turn(k, side)
                if b[a] == was[a]:
                    if b != was: b = turn(-k, side)  # up or down instead: back
                    if not side: return None
                    side = False; continue  # many a list that goes to the side takes the wheel to the side, and others only the plain one
            except Fail: return None
            one = abs(b[a] - was[a]) / abs(k)
    return None if off(b, 'y') or off(b, 'x') else {**n, 'bounds': b, 'states': [q for q in n.get('states') or [] if q != 'offscreen']}
def bring_in(w, n):  # into sight. GTK 3 does that by giving it the cursor, and then only this one is chosen: whoever adds to what is chosen goes there with the wheel, or along the bar. So does everybody for an icon (6) in GNOME's older Files, which says yes to it and stays where it is
    if not WIN and not MAC and ('6' in ([n['cls']] if n.get('cls') else [c.get('cls') for c in tree(w)]) or ADDS[0] and H.S.kit(w['hwnd']) in ('gtk', 'GAIL')):  # what E.far tells is no more than a name, and called a cell whatever it is
        all_, q = [clean(c['name']) for c in E.far(w['hwnd']) or tree(w) if c['role'] == n['role']], clean(n['name'])
        if rolled(w, n) or slid(w, lambda: (m := exact(w, n['name'], n['role'] if n.get('cls') else None)) and 'offscreen' not in (m.get('states') or []) and (w, m), n['name'], all_.index(q) / max(1, len(all_) - 1) if q in all_ else None): return
        if ADDS[0]: raise Fail(f'"{n["name"]}" is not in sight, and on the way there what is chosen now would not be chosen any more. Scroll there first (pc scroll APP down 5), then do this once more', 'FAR')
    E.act(n['ref_id'], 'show')
    if not WIN and not MAC and n['role'] == 'cell' and short(w).startswith(('soffice', 'libreoffice')) and 'offscreen' in ((E.now(n['ref_id']) or {}).get('states') or []): H.press(w['hwnd'], 'ctrl+backspace')  # its cursor is there now, and only this key makes the sheet follow
def further(w, name, role=None):  # further down in a long list: brought into sight, as if somebody had scrolled there
    its = [c for c in E.far(w['hwnd'], want=name) if fits(role, c)] or WIN and (s := as_shown(clean(name))) and [c for c in E.far(w['hwnd'], want=s) if fits(role, c)] or []  # Windows may hide the ending
    if WIN and len(its) > 1: raise Fail(f'"{name}" stands {"three times or more" if len(its) > 2 else "twice"} in that list, and nowhere in sight. Scroll to the one that is meant (pc scroll {short(w)} down 5), then name it again')
    n = pick(its, name)
    if not n: return (r := slid(w, lambda: (m := exact(w, name, role)) and (w, m), name)) and r[1] if a_file(w, name) else None  # no use in looking through the menus first
    again = lambda: next((m for _ in range(6 if WIN else 1) if (time.sleep(.08) or (m := exact(w, n['name'], role)))), None)  # it takes a moment until a list tells of what it has just brought into sight
    try: bring_in(w, n); H.settle(.05, .5); return exact(w, n['name'], role) or again() or not WIN and (r := slid(w, lambda: (m := exact(w, n['name'], role)) and (w, m), n['name'])) and r[1] or {**(E.now(n['ref_id']) or n), 'name': n['name']}  # GNOME's older Files says yes and does not move
    except Fail as e:
        if e.code == 'FAR': raise
        return None if WIN or not (r := rolled(w, n)) else exact(w, n['name'], role) or {**(E.now(n['ref_id']) or n), 'name': n['name'], 'bounds': r['bounds']}
def reach(w, name, role=None):  # looks where small windows put what does not fit: known places first (what was learned here or by others), then folded menus, then scrolling, then a larger window. What helped is remembered
    app = key_of(w); k = known(app); ways = k.get('ways', {}); q = clean(name); can = lambda c: c.get('ref_id') and not {'disabled', 'offscreen'} & set(c.get('states') or []) and (c.get('bounds') or {}).get('width') and not risk(w, c.get('name'))  # what nobody can see is not pressed: an invisible "More" brings the Settings of Windows down
    def there():
        try: t = tree(w) + pages(w)
        except Fail: return None
        n, sc = best([c for c in t if c.get('ref_id') and fits(role, c)], name); return (w, n) if n and sc >= 1.2 else None
    def learn(way):
        if ways.get(q) != way: k = known(app); k.setdefault('ways', {})[q] = way; store(KNOW / f'{app}.json', k)
    def press_it(c):
        try: E.act(c['ref_id'], 'press')
        except Fail:
            if WIN or not H.is_front(w['hwnd']): return False
            try: own_press('click', w, c, {})  # LibreOffice takes no press from outside: with the mouse, as a person looks through the pages of a dialog
            except Fail: return False
        H.settle(.06, 1); t0 = time.time()
        while clean(c.get('name')) in lids and not E.popups(w['pid']) and time.time() - t0 < .5: nap(.03, True)
        return True
    def by_list():  # (where the lists lie that tell the names of all that is in them, what is called most like NAME there, brought into sight)
        its = E.far(w['hwnd']) if WIN and not E.popups(w['pid']) else []; n, sc = best([{**c, 'states': []} for c in its if fits(role, c)], name); n = further(w, n['name'], role) if sc >= 1.2 else None; return [c.get('of') for c in its], n and (w, n)
    if only_a_file(w, name) and (got := by_list())[0]: return got[1]
    had = {v['id'] for v in windows()}; lids = []  # LIDS: buttons with a menu of which nothing is known yet
    if lead(w, name, role):
        for h in E.popups(w['pid']):
            try: got = pick([c for c in labelled(E.find(h, name), 'menu') if c.get('ref_id') and fits(role, c)], name)
            except Fail: got = None
            if got: return w, got
        if (v := next((v for v in windows() if v['is_focused'] and v['pid'] == w['pid'] and belongs(v, w, had)), w)) and (got := exact(v, name, role)) or (got := there()): return got if isinstance(got, tuple) else (v, got)
    if not WIN and not E.far(w['hwnd']) and (got := slid(w, there, name)): return got
    end = time.time() + 3; t = tree(w); folds = [c for c in t if can(c) and c['role'] in ('button', 'menubutton', 'switch', 'menuitem', 'combobox') and (c.get('aid') in FOLD_IDS or FOLDS.search(clean(c.get('name'))) or MAC and role and clean(c.get('name')) == q and H.S.in_tools(c['ref_id'].element))]  # on a Mac a field to search in may be folded up into a button of its name
    if folds and hasattr(E, 'behind'): lids_ = E.behind(w['hwnd'], t); lids[:] = [clean(c['name']) for c, rows in lids_ if not rows]; told = {clean(c['name']) for c, rows in lids_ if rows}; folds = [c for c in folds if clean(c.get('name')) not in told]  # what is in there is known without opening it
    folds.sort(key=lambda c: not ways.get(q) or ways[q] not in (clean(c.get('name')), c.get('aid')))  # where it was the last time
    for c in folds[:4]:
        if time.time() > end: break
        n0 = len(EVERY); c = next((x for x in tree(w) if x['role'] == c['role'] and x.get('aid') == c.get('aid') and clean(x.get('name')) == clean(c.get('name')) and x['bounds'] == c['bounds'] and x.get('ref_id')), None)
        if not c or not press_it(c): continue
        if got := there(): learn(c.get('aid') if c.get('aid') in FOLD_IDS else clean(c.get('name'))); return got
        if H.popup_open() or E.popups(w['pid']): H.press(w['hwnd'], 'escape'); H.settle()
    top = w['bounds']['y'] + .3 * w['bounds']['height']; tabs = [c for c in t if c['role'] == 'tab' and c.get('ref_id') and c.get('name') and c['bounds']['width'] and c['bounds']['y'] < top and 'offscreen' not in c['states']]; now_ = next((c for c in tabs if 'selected' in c['states']), None)  # a ribbon shows the buttons of one tab only
    if 2 < len(tabs) < 16 and short(w) not in BROWSERS and short(w) not in ('notepad', 'explorer', 'windowsterminal', 'code'):  # there a tab is a document
        for c in sorted([c for c in tabs if c is not now_], key=lambda c: 'tab ' + clean(c['name']) != ways.get(q)):
            if time.time() > end + 3: break
            if not press_it(c): continue
            if got := there(): learn('tab ' + clean(c['name'])); return got
        if now_: press_it(now_)
    all_told, got = by_list()
    if got: return got
    for c in [c for c in tree(w) if 'Scroll' in (c.get('available_actions') or []) and c['role'] in ('list', 'listbox', 'outline', 'grid', 'table', 'group', 'menu') and c.get('bounds') and c['bounds']['height'] > 80 and c['bounds'] not in all_told][:3]:  # lists that only hold what is on the screen
        b = c['bounds']; x, y = int(b['x'] + b['width'] / 2), int(b['y'] + b['height'] / 2); last = None
        for _ in range(25):
            if time.time() > end: break
            try: H.wheel(w['hwnd'], x, y, -5)
            except Fail: break
            time.sleep(.04)
            if got := there(): return got
            now = [n.get('name') for n in tree(w)]; far = (far if last else 0) + 1
            if now == last: break
            last = now
        for _ in range(far if last else 0): H.wheel(w['hwnd'], x, y, 5)
    return larger(w, name, role)
def in_order(t): return [int(q) if i % 2 else q for i, q in enumerate(re.split(r'(\d+)', str(t).lower()))]  # f9 stands before f10, as in every list of files
def itself(w, n):  # once a list has moved, a reference may stand for another entry: the Finder and GNOME's Files have a few dozen and use them again for whatever they show. The one that is called so, where it lies now
    if WIN or n['role'] not in (*ROWS, 'cell'): return {**n, 'bounds': E.where(n['ref_id'])}
    if (m := E.now(n['ref_id'])) and clean(m['name']) == clean(n.get('name')): return {**n, 'bounds': m['bounds']}
    its = [c for c in tree(w) if c['role'] == n['role'] and c.get('ref_id') and clean(c.get('name')) == clean(n.get('name')) and 'offscreen' not in (c.get('states') or [])]
    if len(its) != 1: raise Fail(f'"{n.get("name")}" has gone meanwhile, the program shows something else now', 'STALE_REF')
    return {**n, **its[0]}
def lies_still(n): m = E.now(n['ref_id']) or {}; return clean(m.get('name')) == clean(n.get('name')) and max(abs(m['bounds'][k] - n['bounds'][k]) for k in 'xy') < 7  # is that still the same entry of the list, and where it was?
def whole(w, n, bar=None):  # what the edge of a list cuts off, brought into sight as a whole: near that edge a list slides along under everything that is held over it, and what is let go lands beside its goal
    b = n['bounds']; bar = bar or min((c for c in E.tree(w['hwnd'], full=True) if c['role'] == 'scrollbar' and c.get('ref_id') and c['bounds']['height'] > max(80, b['height']) and c['bounds']['x'] >= b['x'] + b['width'] - 12), key=lambda c: c['bounds']['x'], default=None)
    by_wheel = lambda: (r := rolled(w, n), H.settle(.05, .5), itself(w, r or n))[2]
    if not bar: return by_wheel()
    y0, y1 = bar['bounds']['y'], bar['bounds']['y'] + bar['bounds']['height']; off = lambda b: b['y'] - y0 - 40 if b['y'] < y0 else max(0, b['y'] + b['height'] - y1 + 40) if b['y'] + b['height'] > y1 else 0
    def do(ref, *a):  # and where it lies then, also when that has not helped: the list may have moved all the same
        nonlocal n
        try: E.act(ref, *a)
        except Fail: pass  # a bar that has come to its end says so too, and has moved
        H.settle(.05, .5); n = itself(w, n); return n['bounds']
    if off(b) and not (ADDS[0] and H.S.kit(w['hwnd']) in ('gtk', 'GAIL')): b = do(n['ref_id'], 'show')  # there that drops what is chosen
    if (d := off(b)) and not MAC:
        stood = float((E.now(bar['ref_id']) or bar).get('value') or 0); b = do(bar['ref_id'], 'set', repr(float(round(max(0, stood + d)))))
        if abs(off(b)) >= abs(d): do(bar['ref_id'], 'set', repr(stood)); return by_wheel()  # its numbers are no points: that of a table counts rows
    return {**n, 'bounds': b}
def typed_to(w, name, b):  # a view that says nothing of its files, as Thunar's: the name is typed, as a person does, and the view goes there. B: where it lies. Only what the program itself then says to be chosen counts, and where it stands is read from the picture
    q = '["\'\u2018-\u201f\xab\xbb\u2039\u203a\u300c-\u300f]'; end = '' if re.search(r'\S\.\w{1,8}$', name) else r'(?:\.\w{1,8})?'; told = lambda: next((m[1] for c in E.tree(w['hwnd']) if c['role'] == 'status' and (m := re.match(rf'\W*?{q}\s*({re.escape(name)}{end})\s*{q}', str(c.get('name')), re.I))), None)  # whoever types report.txt also gets to report.txt.bak
    if (E.focused() or {}).get('role') != 'group': H.click(w['hwnd'], b['x'] + 3, b['y'] + b['height'] // 2); time.sleep(.05)  # in its margin, where no file lies
    if not H.struck(w['hwnd'], name): return None
    t0 = time.time()
    while not (ok := told()) and time.time() - t0 < .7: time.sleep(.03)
    if not H.U.IsWindowEnabled(w['hwnd']): c = H.S.code('escape'); H.send(H.key(c, 0), H.key(c, 1)); time.sleep(.05)  # the small window that shows what was typed: it takes the keys, and is never in front
    if ok and not ok.startswith(name): raise Fail(f'there is no "{name}" in {w["app_name"]}, only "{ok}". If that is the one, call it so', 'NOT_THERE')
    return (n := file_on(w, ok, reads(w, ok), b, name) or file_on(w, ok, again_read(w, ok), b, name)) and (w, n) if ok else None
SLID = [None, 0]  # what was looked for in vain, and when
def slid(w, there, name, along=None):  # a view that tells only of what it shows just now: further along by its scroll bar. While its names are in order the way is halved each time, else it goes on page by page. ALONG: how far down it is, from 0 to 1, when that is known. What THERE finds; or None, and it stands where it stood
    if SLID[0] == (w['id'], name) and time.time() - SLID[1] < 9 and SLID[1] > H.LAST[0]: return None
    t = E.tree(w['hwnd'], full=True)
    if a_file(w, name) and (p := files_drawn(w, t)):
        if n := file_on(w, name, reads(w, name), p) or ADDS[0] and file_on(w, name, again_read(w, name), p): return w, n  # it is in sight: then nothing is typed, for that chooses this one alone
        if ADDS[0]: raise Fail(f'"{name}" cannot be read among the files in sight, and this list tells nothing of them. Its name typed would bring it there, but what is chosen now would not be chosen any more. Scroll there first (pc scroll APP down 5), then do this once more', 'NOT_THERE')
        got = typed_to(w, name, p)
        if not got: SLID[:] = (w['id'], name), time.time() + .01
        return got or None
    mid = lambda c: (c['bounds']['x'] + c['bounds']['width'] / 2, c['bounds']['y'] + c['bounds']['height'] / 2); q = in_order(name)
    for bar in sorted((c for c in t if c['role'] == 'scrollbar' and c.get('ref_id') and c['bounds']['height'] > max(80, 4 * c['bounds']['width']) and 'offscreen' not in c['states']), key=lambda c: -c['bounds']['height'])[:2]:
        b = bar['bounds']; x1, y0, y1 = b['x'] + b['width'], b['y'], b['y'] + b['height']
        l = min((c for c in t if c['role'] in ('list', 'listbox', 'grid', 'table', 'outline', 'tree', 'group') and c['bounds']['width'] > 90 and abs(c['bounds']['x'] + c['bounds']['width'] - x1) < 30 and c['bounds']['y'] <= y0 + 40 and c['bounds']['y'] + c['bounds']['height'] >= y1 - 40), key=lambda c: (c['role'] == 'group', c['bounds']['width'] * c['bounds']['height']), default=None); x0 = l and l['bounds']['x']  # the list itself before the pane around it: on a Mac only the list is as high as all that is in it
        its = lambda c: (c['role'], c.get('name'), c.get('aid'), c['bounds']['x'], c['bounds']['width'])
        def held_in(t):  # what lies in that list, and not in a pane beside it
            j = next((i for i, c in enumerate(t) if its(c) == its(l)), len(t)); return [c for c in t[j + 1:next((i for i in range(j + 1, len(t)) if t[i]['depth'] <= l['depth']), len(t))] if c['role'] in (*ROWS, 'cell') and c.get('name')]
        all_ = l and held_in(t); ones = [c for c in all_ or [] if c.get('ref_id')]; on = E.shelf(ones[0]['ref_id'], next(c['ref_id'] for c in reversed(ones) if c['depth'] == ones[0]['depth'])) if ones else None  # to read only the list is quicker than the whole window each time
        shown = lambda: {c['name']: (c['bounds']['x'], c['role']) for c in E.inside(on, 1.5, 900) or held_in(tree(w)) if c['role'] in (*ROWS, 'cell') and c.get('name') and x0 <= mid(c)[0] < x1 and y0 <= mid(c)[1] and c['bounds']['y'] < y1 - 3}
        r = sorted((c['bounds']['y'], c['bounds']['y'] + c['bounds']['height']) for c in all_ or []) or [(0, 0)]; hole, last = 0, r[0][1]
        for p, z in r: hole, last = max(hole, p - last), max(last, z)
        if not on or len(now := shown()) < 4 or hole < 2.5 * (r[0][1] - r[0][0]) and last - r[0][0] > .8 * max(l['bounds']['height'], 0 if MAC else bar.get('most') or 0): continue  # it tells everything that is in it, without a hole, so there is nothing to look for
        first, end = float(bar.get('value') or 0), time.time() + 5; low, high = 0.0, float(1 if MAC else bar.get('most') or 0); tidy_, still = high > 0, 0
        def after(was):  # what is to be seen once it stands still again: while it slides, old names and new ones are told together
            t0 = time.time(); last, now = None, shown()
            while (now != last or now == was and time.time() - t0 < .4) and time.time() - t0 < 1.2: nap(.02); last, now = now, shown()
            return now
        def to(v, was):
            nonlocal high
            try: E.act(bar['ref_id'], 'set', repr(v if MAC else float(round(v))))
            except Fail: high = min(high, float((E.now(bar['ref_id']) or bar).get('value') or high))  # it ends before what it says: in GTK 4.14 by the height of the list
            return after(was)
        def found(now, sure=False): return (got[0], whole(got[0], got[1], bar)) if (sure or any(clean(name) in clean(x) for x in now)) and (got := there()) else None
        for _ in range(14):
            if not tidy_ or time.time() > end or high - low < (.0002 if MAC else 1): break
            v = ((low + high) / 2 if still < 2 else high if v == low else low) if along is None else along * high; along = None; was, now = now, to(v, now); v = min(v, high)
            if got := found(now): return got
            for k in ([in_order(x) for x in now], [in_order(x) for x in now if now[x] == min(now.values())]):  # in a table only what stands in the first column is in order. GNOME calls the whole row "a.txt. File" and the cell in it "a.txt"
                up = sorted(k) == k; tidy_ = len(k) > 3 and (up or sorted(k, reverse=True) == k)
                if tidy_: break
            still = still + 1 if now == was else 0
            if not tidy_ or still > 2: break  # once it may have stood there already, or have moved by less than a row. Then on to the very end, where the halves never come
            if q < k[0] if up else q > k[0]: high = v
            elif q > k[-1] if up else q < k[-1]: low = v
            else: break  # here it would have to stand
        now = to(0.0, now); got = found(now, True); end = time.time() + 8  # folders often stand before everything else, in an order of their own: on past them, page by page
        while not got and not (tidy_ and all(re.search(r'\S\.\w{1,8}$', x) for x in now)) and time.time() < end:
            try: H.wheel(w['hwnd'], int((x0 + x1) / 2), int((y0 + y1) / 2), -12 if MAC else -5)
            except Fail: break
            was, now = now, after(now); got = found(now)
            if now == was: break
        if got: return got
        try: E.act(bar['ref_id'], 'set', repr(first))
        except Fail: pass
        SLID[:] = (w['id'], name), time.time() + .01
def larger(w, name, role=None, least=1.2):  # in a window as large as the screen for the moment: what is folded up in a small one lies open there
    if w['id'] in GROWN or not (was := H.grow(w['hwnd'])): return None
    GROWN[w['id']] = (w['hwnd'], was); q = clean(name); end = time.time() + 1.2; n = None; old, last = w['bounds'], None
    while time.time() < end and not n:  # everything is laid out anew
        time.sleep(.12); w = next((v for v in windows() if v['id'] == w['id']), w)
        try:
            t = tree(w) + pages(w); now_ = [(c['name'], str(c['bounds'])) for c in t]
            if now_ == last and w['bounds'] != old: break  # it lies still, and shows no more than this
            last = now_; n, sc = best([c for c in t if c.get('ref_id') and fits(role, c) and not {'offscreen'} & set(c.get('states') or [])], name)
        except Fail: continue
        n = n if n and sc >= least else None
    if not n: smaller(); return None
    app = key_of(w); k = known(app)
    if k.get('ways', {}).get(q) != 'larger window': k.setdefault('ways', {})[q] = 'larger window'; store(KNOW / f'{app}.json', k)
    H.settle(.05, .6)
    try: n = {**n, 'bounds': E.where(n['ref_id'])}
    except Fail: pass
    return w, n
def small_ribbon(w):
    try: return folded_up(tree(w))
    except Fail: return False  # it does not tell: keys are all there is then
def folded_up(t):  # are there groups that hold nothing but a button of their own name? That is how a ribbon looks in a small window
    have = {clean(c.get('name')): c['bounds'] for c in t if c['role'] == 'group' and c.get('name')}; size = lambda b: b['width'] * b['height']
    return any(c['role'] in ('menuitem', 'menubutton', 'button') and (g := have.get(clean(c.get('name')))) and (WIN or size(g) < 3 * size(c['bounds'])) for c in t)  # a page of files is called like the folder's button in the line above it
def smaller():  # as large as the person had it, and what was folded away for the desktop is back
    if NAT and H.BARE[0] and H.cls(H.root(H.U.GetForegroundWindow()) or 0) in ('Progman', 'WorkerW') and not H.popup_open():
        H.BARE[0] = False
        try: H.chord('win+d')
        except Fail: pass
    elif NAT and H.BARE[0] and not H.popup_open(): H.BARE[0] = False
    for i, (h, was) in list(GROWN.items()):
        if (v := next((v for v in SEEN if v['id'] == i), None)) and E.open_menus(v['pid']): continue  # a menu that has just been opened in it would close as soon as its window moves. It is put back once that menu is shut
        GROWN.pop(i); H.back(h, was)
LOOKED_AT = []  # the controls as last read, for the message when a name is not there
SHELLS = re.compile(r'term|konsole|console|ptyxis|tilix|guake|tilda|yakuake|kgx|rxvt|ghostty|^foot(client)?$|^st$|^warp(-terminal)?$')  # programs with a shell in them, on Linux and Mac
def shell_says(said, word, app):  # does a terminal show WORD? The command that was typed into it last stands there as well, and is no answer
    q = lambda s: re.sub(r'\s+', '', str(s).lower()); s = q(said); t = next((x[2] for x in load(PAST, [])[:-9:-1] if x[0] == 'type' and len(x) > 3 and clean(x[1]) == clean(app)), '')
    for l in str(t).split('\n')[::-1]:
        if len(l := q(l)) > 2 and (i := s.rfind(l)) >= 0: s = s[:i] + '\n' + s[i + len(l):]
    return q(word) in s
def in_terminal(w, most=200):  # what stands in a terminal, sign for sign: its last lines. None for every other window
    if not NAT or not (short(w) == 'windowsterminal' or w.get('cls') == 'ConsoleWindowClass' if WIN else SHELLS.search(short(w))): return None
    try: n = next((c for c in tree(w) if c.get('ref_id') and 'offscreen' not in (c.get('states') or []) and (str(c.get('cls')).startswith('TermControl') or c['role'] == 'document' if WIN else c['role'] in ('textfield', 'textarea') and (c.get('bounds') or {}).get('height', 0) > 90)), None); t = E.text_of(n['ref_id']) if n else None
    except Fail: return None
    if t is None: return None
    ls = [l.rstrip() for l in t.split('\n')]
    while ls and not ls[-1]: ls.pop()
    return '\n'.join(ls[-most:])
def drawn_words(w, t, word='', most=30):  # what can be read on the window but belongs to no control: slides, drawings, games
    have = ' '.join(clean(f"{c.get('name')} {c.get('value')}") for c in t); out = []
    try: seen = reads(w, None if word or bare(t) else have + w['title'])
    except Fail: return []
    if word: have = ' '.join(clean(f"{c.get('name')} {c.get('value')}") for c in tree(w))
    for x in seen:
        n = x['name'].strip()
        if not x.get('part') and len(n) > 2 and clean(n) not in have and same_words(n) and same_words(n) not in same_words(have) and (not word or word.lower() in n.lower()): out.append(n[:70])
    return list(dict.fromkeys(out))[:most]
def bare(t): return not any(c.get('ref_id') and clean(c.get('name')).removesuffix(' button') not in FRAME for c in t)  # nothing but the frame around it: the program draws the rest itself
def only_drawn(w):  # not a single control in it: a game, a slide show, a film
    if w['hwnd'] in CONTROLS: return False
    try: return bare(tree(w))
    except Fail: return False  # it is too busy to tell: that is one with controls
def draws_itself(w, t=None):  # has it nothing to write in and nothing to press but its frame and its menus? Then the rest of it is only a picture (Tk, Java, Blender, many a game)
    if w['hwnd'] in CONTROLS: return False  # that was seen before. It is never asked with little patience: a program goes on working on a question that nobody waits for any more, and the next one has to wait for that
    try: t = tree(w) if t is None else t
    except Fail: return False
    seen_controls(w, t); return w['hwnd'] not in CONTROLS and len(t) < 60
CONTROLS = set()  # windows in which something was found that can be pressed or written in
def seen_controls(w, t):
    if w['hwnd'] not in CONTROLS and any(c['role'] in (*FIELDS, 'button', 'tab', 'checkbox', 'radiobutton', 'option', 'link', 'listitem', 'treeitem', 'cell') and clean(c.get('name')) not in FRAME for c in t): len(CONTROLS) > 500 and CONTROLS.clear(); CONTROLS.add(w['hwnd'])
def button_drawn(w, n, name):  # a menu and a button of the same name, and the button is only painted (Commit in Git GUI): whoever says "click Commit" means the one that does something
    b = n.get('bounds') or {}
    if not b.get('width') or not draws_itself(w): return None
    low = b['y'] + b['height'] - w['bounds']['y']; hits = [x for x in reads(w) if same_words(x['name']) == same_words(name) and not x.get('part') and x['at'][1] > low + 6]; return hits[0] if len(hits) == 1 else None
def locate(app, name, secs, role=None, menus=True):  # the control called NAME in the APP's windows, dialogs and open menus; None if there is none
    anew_ = 0  # when the list of the File Explorer was read anew
    end = time.time() + secs; k = 0; was = one = None; calm = since = t0 = asked_at = time.time(); unfolded = os.environ.get('PC_HANDS') == 'off'; short_ = lambda x: re.sub(r'\d+', '', str(x))  # numbers that count are no change
    q = clean(name); way = [None]; came_ = [False, 0]; had = None if WIN else {}; draws = only = False; in_menu = ''; pace = Pace(); meant_ = lambda n: not only or clean(n.get('name')).rstrip('.\u2026') == q.split(' > ')[-1].rstrip('.\u2026')
    def list_anew():  # before it is said that a file is not there: the File Explorer may only have missed that it has come. Its list is read anew, once, and gets a moment for it. Is it worth looking on?
        nonlocal anew_, was, calm, since, end
        if not WIN or secs < 1 or not ws or not manages_files(ws[0]): return False
        if not anew_ and H.read_anew(ws[0]['hwnd']): anew_ = calm = since = time.time(); was = None; end = anew_ + 1.5
        time.sleep(.03); return time.time() < end if anew_ else False
    def on_picture(w, strict=True):  # read what is written there. Where that is the only place a name can be found, it is looked for there first the next time. STRICT: only a line that says just this, as long as it may still be in a folded menu
        try:
            f = MAC and E.focused() or {}; f, o = f.get('role') in ('textfield', 'searchfield', 'combobox') and q in clean(f.get('value')) and f['bounds'], w['bounds']; but = lambda r: [x for x in r if not f or not (0 <= o['x'] + x['at'][0] - f['x'] < f['width'] and 0 <= o['y'] + x['at'][1] - f['y'] < f['height'])]  # what was just typed into the field to search in is not what is searched for
            had and had.clear(); im = seen_as(w); ids_ = lambda: {v['id'] for v in around(app, matching(app, windows()))}; had_ = None if WIN else ids_()
            def come():  # the control itself, or a window that has come up meanwhile and has to be asked first
                if came_[1] < 3 and ids_() != had_: came_[:] = True, came_[1] + 1; return {}, None
                return (c := exact(w, name, role)) and (c, 'control')
            n, is_ = sooner(lambda: (word_of(w, but(reads(w, name, im)), name) or NAT and word_of(w, but(again_read(w, name, im)), name), 'word'), come)
        except Fail: return None
        if not n or is_ == 'control': return n or None
        if n and strict and near(clean(name), clean(n.get('line') or n['name'])) < 2.4 and same_words(n.get('line') or n['name']) != same_words(name.replace('&', 'and')): return None
        if n and MAC and (c := exact(w, name, role)): return c  # that took a moment, and the control itself has come meanwhile
        if n and NAT and way[0] != 'picture' and role is None and not E.popups(w['pid']) and not (WIN and manages_files(w)): key = key_of(w); known_ = known(key); as_ = q if plain_name(w, {'name': name, 'role': 'button'}) else '*'; ways = {a: b for a, b in list(known_.get('ways', {}).items())[-300:] if a != as_}; known_['ways'] = {**ways, as_: 'picture'}; store(KNOW / f'{key}.json', known_)  # the name of a document is not written down: * says that names are found there in this program
        return n
    while True:
        wanted(); begun = time.time(); had and had.clear()
        if HUNG[0] and shut_since(HUNG[0]) and came_by(HUNG[0]): raise Fail(f'a window that came up has shut the menu in which "{name}" was looked for, so nothing was pressed', 'OFF')  # step() opens it again. Looked for elsewhere it would be found under another name: "New folder" in the tree for "Folder"
        if k or NAT or time.time() - SEEN_AT > 2: windows()
        found, top, at = None, 0, None; LOOKED_AT.clear(); drawn_ = False
        try: all_ = matching(app, SEEN); ws = around(app, all_)[:4]; ws = [v for v in ws if not NAT or H.U.IsWindowEnabled(v['hwnd']) or not any(u['pid'] == v['pid'] and v['id'] in owners(u) and H.U.IsWindowEnabled(u['hwnd']) for u in ws)]  # a window that a dialog has locked takes nothing: a field of that name in it is not the one that is meant, though the dialog may not show its own yet
        except Fail:
            if NAT and k and time.time() - t0 > 1.5: raise
            ws = all_ = []
        if NAT and ws and (lost := answers(ws[0], 300)): end = min(end + lost, t0 + secs + 30); calm = since = time.time()  # as long as it was busy nothing could be found
        if k == 0 and secs and ws and a_file(ws[0], name) and not E.popups(ws[0]['pid']) and (not (m := exact(ws[0], name, role, had)) or MAC and 'offscreen' in (m.get('states') or [])) and (n := further(ws[0], name, role)): return ws[0], n  # before anything is read from the picture. The Finder goes on telling files that have been in sight once: with the next move of its list such a reference is dead
        if NAT and k == 0 and ws and menus and role is None and short(ws[0]) not in BROWSERS:
            ways_ = known(key_of(ws[0])).get('ways', {})
            if WIN and 'picture' in ways_.values() and manages_files(ws[0]): key = key_of(ws[0]); ways_ = {a: b for a, b in ways_.items() if b != 'picture'}; store(KNOW / f'{key}.json', {**known(key), 'ways': ways_})  # the File Explorer tells every file. These come from a time when it was silent, and reading its picture first costs .4 s at every step
            way[0] = ways_.get(q); draws = 'picture' in ways_.values()
            if way[0] == 'picture' and not E.popups(ws[0]['pid']):
                if n := exact(ws[0], name, role, had): key = key_of(ws[0]); k_ = known(key); k_.get('ways', {}).pop(q, None); store(KNOW / f'{key}.json', k_); return ws[0], n  # it is a control after all, and that is surer than a word on a picture
                if not coming(ws[0]) and (n := on_picture(ws[0])): return ws[0], n
            if way[0] == 'larger window' and not E.popups(ws[0]['pid']) and not exact(ws[0], name, role):  # there it was the last time
                if n := further(ws[0], name, role): return ws[0], n
                if got := larger(ws[0], name, role): return got
                key = key_of(ws[0]); k_ = known(key); k_.get('ways', {}).pop(q, None); store(KNOW / f'{key}.json', k_)  # that was no way to it
            begun = time.time()
        if NAT and k == 0 and ws and ' > ' in name:
            name = known_as(ws[0], name); q = clean(name)  # by its whole way, as the page of the program shows it
            if (x := map_of(key_of(ws[0])).get('items', {}).get(q)) and x[2] and all(r in ('menuitem', 'menu', 'menubutton') for _, r in x[2]): in_menu = x[2][0][0]
        if in_menu and ws and a_dialog(ws[0]) and (own := main_of(ws[0]))['id'] != ws[0]['id'] and not E.popups(ws[0]['pid']) and not exact(ws[0], in_menu):  # File > Export: that is no button "Export" of the dialog in front, which would write the file as it is
            if H.U.IsWindowEnabled(own['hwnd']): ws = [own, *[v for v in ws[1:] if v['id'] != own['id']]]
            elif not secs: return ws[0], None
            elif time.time() - max(t0, H.LAST[0]) < 1: nap(.05, True); continue  # it may just be closing
            else: raise Fail(f'"{name}" is in a menu, and "{ws[0]["title"][:60]}" lies in front and has to be answered or closed first', 'NOT_THERE')
        if NAT and k == 0 and ws and menus and secs and ' > ' in name and not E.popups(ws[0]['pid']) and not any(q in x for x in (map_of(key_of(ws[0])).get('items', {}), known(key_of(ws[0])).get('paths', {}))) and not exact(ws[0], name, role, had) and (got := by_words(ws[0], name, role)): return got
        for h in pops(ws[0]['pid']) if NAT and ws and menus else []:  # an open menu comes first, as for a person. It is small, so this takes no time
            try: got = labelled(E.find(h, name), 'menu')
            except Fail: continue
            [c.__setitem__('win', h) for c in got]; LOOKED_AT.extend(got)
            if n := pick([c for c in got if c.get('ref_id') and fits(role, c)], name): return ws[0], n
            if not got and role is None and (n := in_popup(ws[0], h, name)): return ws[0], n
        if NAT and k == 0 and ws and menus and secs and short(ws[0]) not in BROWSERS and ((heard := q in map_of(key_of(ws[0])).get('items', {}) or q in known(key_of(ws[0])).get('paths', {}) or known_as(ws[0], name) != name) or hasattr(E, 'behind')) and not E.popups(ws[0]['pid']) and not blocks(ws[0]) and not any(exact(v, name, role, had) for v in ws[:3]) and (heard or behind_button(ws[0], q)):  # not for whoever only asks whether it is there (SECS 0)
            asked_ = q in ANSWERS  # a shortcut may have called for a dialog, and its Print or Save is meant, not the entry of that name in a menu, which prints or writes over the old file: the menu only when no dialog has come. And a step with ? answers a question that may not have come up: it does not go looking for one in the menus
            while asked_ and secs >= 1 and (asked_ := ws[0]['id'] in CALLED[1] and time.time() - CALLED[0] < 4 and not re.search(r'(ctrl|cmd)\+[abciuvxyz]$|(home|end|left|right|up|down|pageup|pagedown|space|tab|delete|backspace)$', LAST_KEY[1])):
                if not there_are(CALLED[1]) <= CALLED[1] or E.popups(ws[0]['pid']) or exact(ws[0], name, role): break
                lost_key(ws[0])
                wanted(); nap(.05, True); had and had.clear()
            if not asked_ and (got := by_map(ws[0], name, role)): LED[0] = LED[0] + f'; there is also {t_[1][1]}' if LED[0] and len(t_ := twins(ws[0], name)) > 1 else LED[0]; return got
            only = not WIN; had and had.clear()  # it is known where the very one lies: another that is only called much like it is not meant
        for v in ws:  # the dialog in front is read to the end before the big window behind it is asked
            if (n := exact(v, name, role, had)) and 'disabled' in (n.get('states') or []) and len(ws) > 1 and time.time() - max(H.LAST[0] if NAT else 0, t0) < 1.5: break  # switched off, and the program has several windows: the one that is meant may only be on its way. It is not the one of that name in a window behind
            if n: return v, (NAT and role is None and menus and n['role'] == 'menuitem' and button_drawn(v, n, name) or n)
            if draws and k == 0 and v is ws[0] and time.time() - H.LAST[0] > .2 and not coming(v) and not E.popups(v['pid']) and (n := on_picture(v)) and same_words(n.get('line') or n['name']) == same_words(name): return v, n  # a program where names were found on the picture before
            try: t = had[v['hwnd']] if had and v['hwnd'] in had else tree(v)
            except Fail: continue
            [c.__setitem__('win', v['id']) for c in t]; LOOKED_AT.extend(t); drawn_ |= v is ws[0] and bare(t); n, sc = best([c for c in t if c.get('ref_id') and fits(role, c)], name)
            if sc >= 3: return v, n
            if sc > top and meant_(n): found, top, at = n, sc, v
        if secs and k < 3 and ws and not found and not WIN and short(ws[0]) in BROWSERS and not any(c['role'] in ('document', 'tab') for c in LOOKED_AT) and not_now(ws[0]): k += 1; continue
        if menus and ws and top < 3:
            p = [c for c in pages(ws[0], MAC and k > 0) if c.get('ref_id')]; LOOKED_AT.extend(p); n, sc = best(p, name)
            if sc > top and meant_(n): found, top, at = n, sc, ws[0]
        if NAT and not WIN and ws and not found and role is None and len(says := [c for c in LOOKED_AT if c.get('ref_id') and c.get('win') and c['role'] in ('textfield', 'document') and not c.get('name') and clean(c.get('value')) == q and 'offscreen' not in (c.get('states') or [])]) == 1: return next(v for v in ws if v['id'] == says[0]['win']), {**says[0], 'name': name}  # a line that says just this, as LibreOffice has a control for each: nobody has to read it from the picture
        if NAT and k == 0 and ws and secs and top < (3 if WIN else 2) and (n := further(ws[0], name, role)): return ws[0], n  # Windows finds the very name there and no other: report.txt further down is meant, and not report.txt.bak, which is in sight
        t = time.time(); asked_at = asked_at if k else t; pace.took(t - begun); drew = False; now = [v['id'] for v in ws], [short_(v['title']) for v in ws], hash(tuple((c['role'], short_(c.get('name'))) for c in LOOKED_AT if c['role'] in PARTS))
        if now != was: was, calm = now, t
        if not WIN and secs >= 1 and t < t0 + secs + 10 and any(c.get('cls') == '3' and c['role'] == 'image' and 'offscreen' not in (c.get('states') or []) and 0 < c['bounds']['width'] < 90 for c in LOOKED_AT): calm, end = t, max(end, t + 1)  # a small wheel that turns: what is looked for may still be on its way
        if one != (one := found and (at['id'], found['role'], found.get('name'))): since = t
        if WIN and found and top < 3 and secs and calm > asked_at and t - max(calm, H.LAST[0]) > .25:  # that list has changed since it was asked
            asked_at = t
            if n := further(ws[0], name, role): return ws[0], n
        if found and (top >= 3 or (t - max(calm, H.LAST[0]) > .4 or t - max(since, H.LAST[0]) > .9 if NAT else k)):  # a name that is only close gets a second look first: the right window may still be opening
            if WIN and top < 3 and re.search(r'\S\.\w{1,8}$', name) and among_files(at, found) and list_anew(): k += 1; continue  # another file is there, which is only called much like it
            if NAT and not WIN and not only and ws and menus and clean(found.get('name')) != q and map_of(key_of(ws[0])).get('items', {}).get(q, [0, 0, 0])[2]: only = True; found = None; k = 0; continue  # the very one lies in a menu, and that was just closing when it was looked for
            if NAT and top < 2.4 and not unfolded and short(ws[0]) not in BROWSERS and not E.popups(ws[0]['pid']) and folded_up(LOOKED_AT) and (got := larger(ws[0], name, role, 2.4)): return got  # and the right one may lie in a part of the window that is folded up
            return at, found
        if NAT and secs >= 1 and top < 2 and ws and calm > asked_at and (t > end or t - max(calm, H.LAST[0]) > .25):  # at the last look that folder was still being read. This costs less than the picture, which shows only what is in sight
            asked_at = t
            if n := further(ws[0], name, role): return ws[0], n
        if (drawn_ or (t - max(calm, H.LAST[0]) > .25 or not k and t - max(H.LAST[0], t0 - 1) > .5 if NAT else k)) and ws and menus and not found and not only_a_file(ws[0], name) and (drawn_ or not coming(ws[0], end)):  # no such control, and nothing is on its way any more: read the words on the picture
            drew = True
            if n := on_picture(ws[0], NAT and not unfolded and not drawn_): return ws[0], n
            if came_[0]: came_[0] = False; was = None; k += 1; continue
        if NAT and k and not found and ws and lost_key(ws[0]): was = None; calm = since = time.time(); continue
        if PICKED and not found and ws and ws[0]['id'] == PICKED[0]['id'] and t - max(PICKED[2], t0) > .4 and t - PICKED[2] < 9 and H.LAST[0] <= PICKED[2]:
            v, m, _ = PICKED; PICKED.clear(); now_ = E.now(m['ref_id'])
            if now_ and not {'selected', 'checked'} & set(now_['states']): own_press('click', v, {**m, 'bounds': now_.get('bounds') or m['bounds']}, {}); H.settle(.03, .6); was = None; continue  # the program was busy, and has gone back to the page it had before
        if NAT and secs >= 1 and (not found or top < 1.2) and ws and not unfolded and t - max(calm, H.LAST[0]) > .25:
            unfolded = True
            if got := reach(ws[0], name, role): return got
            was = None; continue
        k += 1
        if t > end or NAT and t - calm > min(2.5, secs) and t - H.LAST[0] > 2.5:
            if not found and list_anew(): continue
            if NAT and not found and menus and role is None and ws:  # a mere text or picture of that name, which may react to a click all the same
                n, sc = best([c for c in LOOKED_AT if not c.get('ref_id') and c.get('win') == ws[0]['id'] and (c.get('bounds') or {}).get('width') and 'offscreen' not in (c.get('states') or [])], name)
                if n and sc >= 2.3: b, o = n['bounds'], ws[0]['bounds']; x, y = b['x'] - o['x'], b['y'] - o['y']; return ws[0], {'name': n['name'], 'role': 'word', 'at': (int(x + b['width'] / 2), int(y + b['height'] / 2)), 'box': (x, y, x + b['width'], y + b['height'])}
            if not found and NAT and secs >= 1:
                for v in [v for v in all_ if v not in ws][:4]:
                    try: other_ = next((c for c in E.find(v['hwnd'], name) if c.get('ref_id') and fits(role, c) and clean(c.get('name')) == clean(name)), None)
                    except Fail: continue
                    if other_ and blocks_(v): raise Fail(f'"{name}" is in "{v["title"][:60]}", and that waits until "{ws[0]["title"][:60] or short(ws[0])}" is answered: {" | ".join(dict.fromkeys(c["name"][:40] for c in tree(ws[0]) if c["role"] == "button" and c.get("name") and not c.get("part")))}', 'NOT_THERE')
                    if other_: raise Fail(f'"{name}" is not in "{ws[0]["title"][:60]}" but in another window: "{v["title"][:60]}". To work there, name that one: "{bare_title(v)[:60]}"', 'NOT_THERE')
            return (at, found) if found else (None, None)  # nothing has moved for a while: it will not come
        far = [x - time.time() for x in ((max(calm, H.LAST[0]) + .4, max(since, H.LAST[0]) + .9) if found else (max(calm, H.LAST[0]) + .25,)) + (end,)] if NAT else []  # the next moment at which more can be said than now: a look is needed then
        pace.rest(ws[0]['pid'] if ws else 0, min([x + .003 for x in far if x > 0] + [.25 if drew else .1 if k == 1 else 9]))  # soon after the first look: what a click has just brought is mostly there by then
def missing(app, name):  # what there is instead, so that nobody has to look again
    import difflib; have = list(dict.fromkeys(str(c['name'])[:50] for c in LOOKED_AT if c.get('name') and c.get('ref_id') and clean(c['name']) not in FRAME)); q = clean(name)
    says = ' '.join(dict.fromkeys(str(c['name'])[:200] for c in LOOKED_AT if c['role'] == 'statictext' and c.get('name') and len(str(c['name'])) > 8)) if len(LOOKED_AT) < 40 else ''  # a question that is in the way
    try: way = in_the_way(window(app))
    except Fail: way = ''
    close = [h for h in have if any(w in clean(h) for w in q.split() if len(w) > 2)] + difflib.get_close_matches(name, have, 5, .5); return f'nothing called "{name}" in {app}' + way + (f'. There it says: "{says[:400]}"' if says else '') + LED[1] + (f'. It stands in several menus, say in which: {" | ".join(x for _, x in several_[:6])}' if (several_ := twins_in(app, name)) else '') + (f'. Near it: {" | ".join(dict.fromkeys(close[:8]))}' if close else '') + (f'. It has: {" | ".join(have[:40])}' if have else f'. Look with: pc see {app}') + ('. That window is so big or so slow that only a part of it could be read: it may be there all the same. Scroll to it, or look and click the place' if any(w['id'] in PARTLY for w in SEEN if w['id'] in {c.get('win') for c in LOOKED_AT}) else '')
SILENT = {}  # popups that have been asked what is in them: do they tell nothing? Then they draw themselves
def in_popup(w, h, name):  # where NAME stands in such a list. A hint that lies over it goes away as soon as the pointer moves into it
    if h not in SILENT:
        try: s = not any(str(c.get('name') or '').strip() and c['role'] not in ('group', 'window', 'dialog') for c in E.tree(h))
        except Fail: s = True
        len(SILENT) > 80 and SILENT.clear(); SILENT[h] = s
    if not SILENT[h]: return None
    k = max(1, round(2 * unit(w))); x, y, q, r = H.frame(h); x, y, q, r = x + k, y + k, q - 2 * k, r - 2 * k; dx, dy = int(x - w['bounds']['x']), int(y - w['bounds']['y'])  # without its frame: a letter that touches a line is not read
    for i in range(2 if q > 8 < r else 0):
        im = piece(x, y, q, r); got = words(im, name); n = pick_word(got, name) or pick_word(words(im, name, True), name) or few(got, name)
        if n: l, t, e, u = n['box']; return {**n, 'at': (n['at'][0] + dx, n['at'][1] + dy), 'box': (l + dx, t + dy, e + dx, u + dy)}
        if not i: H.send(H.move(x + q - 5, y + min(r // 2, 12))); time.sleep(.2)
    return None
def few(got, name):  # which line of a short list is meant when the reader has lost some letters? It loses them, but makes none up: "Eve here" is Everywhere, if nothing else there could be
    def left(q, t): it = iter(q); return len(t) > 2 and len(t) >= .6 * len(q) and t[0] == q[0] and all(c in it for c in t)
    q = same_words(name); nums = re.findall(r'\d+', name); m = [x for x in got if not x.get('part') and re.findall(r'\d+', x['name']) == nums and left(q, same_words(x['name']))]; return m[0] if m and len({x['at'][1] // 8 for x in m}) == 1 else None
def drawn_list(w, was, text, secs=.8, again=None):
    """A click has unfolded a list that the program draws itself: nothing in it can be asked, so the entry TEXT is read on the screen and pressed, further down as well. What it is called there; None when nothing has unfolded. WAS: the picture of the window before the click. AGAIN: closes it when escape does not."""
    from PIL import ImageChops
    b = w['bounds']; u = unit(w); end = time.time() + secs; pop = at = None
    while not at and time.time() < end:
        nap(.03, True)
        if p := E.popups(w['pid']): pop = p[0]; at = H.frame(pop)
        elif was is not None and (now := look(w)).size == was.size and (d := ImageChops.difference(was, now)):
            for f in map(H.frame, E.hints(w['pid'])): d.paste((0, 0, 0), (int(f[0] - b['x']) - 2, int(f[1] - b['y']) - 2, int(f[0] - b['x'] + f[2]) + 8, int(f[1] - b['y'] + f[3]) + 8))  # an explanation that came up under the pointer is no list
            if (d := d.getbbox()) and d[3] - d[1] > 38 * u and d[2] - d[0] > 40 * u: at = int(b['x'] + d[0]), int(b['y'] + d[1]), d[2] - d[0], d[3] - d[1]
    if not at: return None
    H.settle(.05, .4); at = H.frame(pop) if pop and H.U.IsWindow(pop) else at; k = max(1, round(2 * u)); x, y, q, r = at = at[0] + k, at[1] + k, max(at[2] - 2 * k, 1), max(at[3] - 2 * k, 1); seen = {}; n = last = None
    for way in (-3, 3):  # down to its end, and if it began somewhere in the middle, up again
        for turn in range(30):
            im = piece(*at)
            if last is not None and not seen_change(last, im): break
            last = im; got = words(im, text); n = pick_word(got, text) or pick_word(words(im, text, True), text) or few(got, text); [seen.setdefault(same_words(z['name']), z['name']) for z in got if not z.get('part') and same_words(z['name'])]
            if n: break
            wanted(); H.wheel(w['hwnd'], x + q // 2, y + min(r // 2, 40), way); nap(.12, True)
        if n: break
        last = None
    if not n and not pop and was is not None and set(seen) <= {same_words(z['name']) for z in words(was.crop((int(x - b['x']), int(y - b['y']), int(x - b['x']) + q, int(y - b['y']) + r)))}: return None  # nothing stands there that did not stand there before: a field has got its frame, and no list has unfolded
    if not n:
        folded(w, again); raise Fail(f'no "{text}" in that list. It has: ' + ' | '.join(seen.values())[:2500] if seen else f'what has unfolded there cannot be read. Look', 'NOT_THERE')
    permit(w, n['name'], text); spot(w, int(x - b['x']) + n['at'][0], int(y - b['y']) + n['at'][1]); end = time.time() + .8
    while pop and H.U.IsWindowVisible(pop) and time.time() < end: time.sleep(.02)
    H.settle(.04, .4); return n['name']
def folded(w, again=None):  # no list or menu of this program is open any more: with escape, and where that does nothing with AGAIN, a second click on what has opened it
    for how in (lambda: H.press(w['hwnd'], 'escape'), again):
        if not how or not E.popups(w['pid']): break
        how(); end = time.time() + .5
        while E.popups(w['pid']) and time.time() < end: time.sleep(.02)
        how is again and H.apart(*H.PRESSED_AT[1:])  # the click that opens it next is no double click
def chosen_by_sight(w, n, text, field):  # a control of the program's own making, of which only its place is known and what is written in it
    now_ = lambda: str((E.now(n['ref_id']) or {}).get('name') or '')
    if clean(now_()) == clean(text): return 'ok, it was already set'
    press_ = lambda: own_press('click', w, n, {}); folded(w, press_); was = look(w); press_(); got = drawn_list(w, was, text, again=press_)
    if got is None:
        if H.beam(): H.press(w['hwnd'], 'ctrl+a'); H.settle(.02, .2); return typed(w['id'], text)
        raise Fail(f'"{field}" has unfolded no list, and it is no place to write in. Look at it', sent=True)
    end = time.time() + 1
    while time.time() < end and not near(clean(text), clean(now_())) and clean(now_()) != clean(got): nap(.04)
    v = now_(); return 'ok' if clean(v) == clean(text) else f'ok, it now shows "{v}"' if near(clean(text), clean(v)) or clean(v) == clean(got) else f'ok, "{got}" was pressed, and it shows "{v}": look whether that is right'
def spot(w, x, y, **more):
    # a background click goes to the control under the point; a program that draws its own buttons has none there, so it says ok and nothing happens
    if os.environ.get('PC_HANDS') == 'off': ad('mouse_click', window_id=w['id'], window_xy=f'{x},{y}', **more); return 'ok (in the background: check that it worked)'
    if NAT: E.PRESSED[:] = ['']; b = w['bounds']; H.click(w['hwnd'], int(b['x']) + int(x), int(b['y']) + int(y), more.get('button', 'left'), more.get('count', 1), more.get('hold', ()), True); return 'ok (with the real mouse)'  # only when that window is in front and under the pointer
    ad('focus_window', headed=True, window_id=w['id']); b = next((v for v in windows() if v['id'] == w['id']), w)['bounds']  # drawn by the program itself: the real mouse
    ad('mouse_click', headed=True, xy=f"{int(b['x']) + int(x)},{int(b['y']) + int(y)}", **more); return 'ok (with the real mouse)'
FIRST_ONE = [True]  # several of the same name are asked about, except when a learned sequence runs
def beside_it(w, n):  # "Time zone:" is only the label of the button beside it, and that one is called like what is set at the moment: whoever clicks on the label means the button
    t = [c for c in tree(w) if c.get('name') and c['role'] in ('statictext', 'button', 'combobox', 'menubutton', 'switch', 'link') and (c.get('bounds') or {}).get('width')]; s = next((c for c in t if c['role'] == 'statictext' and c['name'].rstrip()[-1:] in ':\uff1a' and clean(c['name']) == clean(n['name'])), None)
    if not s: return None
    o = s['bounds']; mid = o['y'] + o['height'] / 2; row = sorted((c for c in t if c is not s and c['bounds']['y'] <= mid <= c['bounds']['y'] + c['bounds']['height'] and 0 <= c['bounds']['x'] - o['x'] - o['width'] < 14 * o['height']), key=lambda c: c['bounds']['x']); return row[0] if row and row[0]['role'] != 'statictext' and row[0].get('ref_id') else None
def each_once(): return LOOKED_AT if WIN else list({c['ref_id'].element if c.get('ref_id') else i: c for i, c in enumerate(LOOKED_AT)}.values())  # it was looked twice, and the window has moved in between: only where each of them is now
def spelled(c, n, name): return c.get('name') == name if n.get('name') == name else clean(c.get('name')) == clean(n.get('name'))  # is C called like N, which was found for NAME? readme.txt is not README.txt when that is how it was asked for
def redrawn(w, n, all_=False):  # two of that name in a list: it may just be drawing itself anew, and tell one file where it was and where it is. A moment later it is looked again, before anybody is asked. ALL_: so may a bar that unfolds, but there only whoever is about to ask looks again
    if n['role'] not in (*ROWS, 'cell') and not all_ or n.get('win') not in (None, w['id']): return False
    time.sleep(.3); LOOKED_AT[:] = [{**c, 'win': n.get('win')} for c in tree(w)]; return True
def one_of(app, w, n, name, nth=0, again=True):  # a field or a box: which of several with the same name is meant? What lies in another one of the same name is a part of it
    if not NAT or not n.get('ref_id'): return n
    by = lambda c: clean(c.get('name')) or (clean(c.get('inside')), clean(c.get('value')) if c['role'] == 'combobox' else '')  # one without a name goes by the box around it, a list by what it shows
    if (w['app_name'].lower(), w.get('cls')) in E.PARTED:  # there a search ends at the first part of the window that has one
        try: LOOKED_AT[:] = [{**c, 'win': w['id']} for c in tree(w)]
        except Fail: pass
    like = []; inside_ = lambda a, b: a['x'] >= b['x'] - 2 and a['y'] >= b['y'] - 2 and a['x'] + a['width'] <= b['x'] + b['width'] + 2 and a['y'] + a['height'] <= b['y'] + b['height'] + 2
    for c in sorted((c for c in each_once() if c['role'] == n['role'] and c.get('ref_id') and c.get('win') == n.get('win') and by(c) == by(n) and spelled(c, n, name) and 'offscreen' not in (c.get('states') or []) and (c.get('bounds') or {}).get('width')), key=lambda c: -c['bounds']['width'] * c['bounds']['height']):
        if not any(inside_(c['bounds'], q['bounds']) for q in like): like.append(c)
    like = [c for c in like if 'disabled' not in (c.get('states') or [])] or like; like.sort(key=lambda c: (c['bounds']['y'] // 8, c['bounds']['x']))
    if nth > max(1, len(like)): raise Fail(f'there {"is only one" if len(like) < 2 else f"are only {len(like)}"} called "{name}" in {app}')
    if len(like) < 2: return n if again or not like else like[0]
    if not nth and again and redrawn(w, n, FIRST_ONE[0]): return one_of(app, w, n, name, 0, False)
    if not nth and FIRST_ONE[0]: LOOKED_AT.extend(tree(w)); raise Fail(f'there are {len(like)} called "{name}" in {app}: ' + ', '.join(f'"{name}#{i}" {beside_what(c)}' for i, c in enumerate(like[:9], 1)) + '. Say which one')
    return like[max(nth, 1) - 1]
def numbered_name(app, name):  # "Name#2" is the second one called Name, unless something is really called that: (name, number)
    if not NAT or not (m := re.fullmatch(r'(.+)#(\d+)', name)): return name, 0
    try: w = window(app); own_ = exact(w, name) or next((c for c in tree(w) if c.get('ref_id') and clean(c.get('name')) == clean(name)), None)  # also one that goes by the label beside it
    except Fail: own_ = None
    return (name, 0) if own_ else (m[1], int(m[2]))
def beside_what(c):  # the text that stands nearest, to tell controls of the same name apart. A row of a list is told by what stands in its other columns
    if c['role'] in ROWS and (s := ', '.join(dict.fromkeys(x for _, x in cells_of(LOOKED_AT, c)))): return f'({s[:70]})'
    b = c['bounds']; m = lambda o: (abs(o['y'] + o['height'] / 2 - b['y'] - b['height'] / 2) * 3 + abs(o['x'] - b['x'])); t = [o for o in LOOKED_AT if o['role'] in ('statictext', 'textfield', 'group', 'option', 'cell') and o.get('name') and clean(o['name']) != clean(c['name']) and (o.get('bounds') or {}).get('width')]
    return f'by "{min(t, key=lambda o: m(o["bounds"]))["name"][:40]}"' if t else f'at {int(b["x"])},{int(b["y"])}'
def marked(w=None):  # what pc marks has numbered. The numbers belong to that window, as it stood then
    m = load(TMP / 'marks.json', {}); m = m if isinstance(m, dict) else {}
    if w and (m.get('window') != w['id'] or m.get('size') != [int(w['bounds']['width']), int(w['bounds']['height'])]): raise Fail(f'the numbers belong to a picture of another window, or it has another size now: pc marks {short(w)}')
    return m.get('marks', [])
STOOD = set()  # windows that have come to rest after their program was started
def ready(w, most=4):  # a program that has just come up is busy, and what is only drawn there takes no click yet. True when it had to be waited for
    if time.time() - (load(FIRST, {}).get('ids', {}).get(w['id']) or 0) > 9: return False
    if w['id'] in STOOD: return False  # once is enough: what has come to rest after its start does not begin again
    t0 = since = t = time.time(); n = H.cpu(w['pid'])
    while t - since < .3 and t - t0 < most:  # all of it, not only its window: panes that are still loading move everything when they come
        wanted(); lend(time.sleep, .06); m = H.cpu(w['pid']); now = time.time(); since = since if m - n < .02 + .1 * max(0, now - t - .07) else now; n, t = m, now
    len(STOOD) > 60 and STOOD.clear(); STOOD.add(w['id']); return time.time() - t0 > .5
def patient(w, had, most=25):  # what has come up only asks for patience: a few words, a bar that grows, nothing but Cancel to press. What is meant comes after it
    end = time.time() + most
    while time.time() < end:
        v = next((v for v in windows() if v['id'] not in had and v['pid'] == w['pid']), None)
        if not v: H.settle(.05, .4); time.sleep(.15); v = next((v for v in windows() if v['id'] not in had and v['pid'] == w['pid']), None)
        if not v: return
        try: t = [c for c in E.tree(v['hwnd'], limit=40, secs=.5) if c['role'] not in ('window', 'titlebar', 'group', 'menu', 'handle', 'image') and clean(c.get('name')) not in FRAME]
        except Fail: t = []
        bar = any(c['role'] in ('progressbar', 'progressindicator') for c in t)
        if len(t) > 6 or not bar and (any(c['role'] in FIELDS or c['role'] in ('button', 'link', 'tab', 'checkbox', 'option') and clean(c.get('name')) not in ('cancel', 'stop', 'abbrechen', 'annuler', 'cancelar', '\u53d6\u6d88') for c in t) or not t): return
        time.sleep(.1)
def loaded_up(w, most=8):  # the last click has set something going, a long list is being loaded, say: what is only painted takes no click before that is over. True when it had to be waited for
    if time.time() - H.LAST[0] > 2: return False
    t0 = since = time.time(); n, t = H.worked(w['pid']), time.perf_counter(); most = min(most, .3) if never_rests(w['pid']) else most
    while time.time() - since < .1 and time.time() - t0 < most:
        wanted(); lend(time.sleep, .03); m, u = H.worked(w['pid']), time.perf_counter(); since = time.time() if m - n > .25 * (u - t) + .001 or H.please_wait() else since; n, t = m, u
    a, b = BUSY_.get(w['pid'], (0, t0)); BUSY_[w['pid']] = (a + 1, b) if time.time() - since < .1 else (0, time.time()); return time.time() - t0 > .3
BUSY_ = {}  # program: how often in a row it was found at work, and since when
def never_rests(p): n, at = BUSY_.get(p, (0, 0)); return n > 2 and time.time() - at > 15  # a film, a game. One that loads a long list is at work once, and has to be waited for
def seen_change(a, b):  # is there a difference between two pictures of a window, more than a blinking cursor?
    from PIL import ImageChops
    if a is None or b is None or a.size != b.size: return True
    d = ImageChops.difference(a, b).getbbox(); return bool(d) and d[2] - d[0] > 5 and d[3] - d[1] > 5
def stood(n, most=.7):  # what the last click has brought up may still be sliding into its place. Its name is told at once where it will be, and a click there goes past it. Two looks at that place, a picture of the screen apart: only when they differ is it waited for
    b = n.get('bounds') or {}
    if not n.get('ref_id') or not b.get('width') or not b.get('height'): return n
    x, y = int(b['x'] + b['width'] / 2), int(b['y'] + b['height'] / 2); c, h = int(min(b['width'], 300)) + 8, int(min(b['height'], 80)) + 8; at = lambda: H.region(max(x - c // 2, 0), max(y - h // 2, 0), c, h); a = at(); end = time.time() + most; same = k = 0
    while same < (1 if not k else 2) and time.time() < end: lend(time.sleep, .018); z = at(); same = same + 1 if z == a else 0; k += z != a; a = z
    if k:
        try: n = {**n, 'bounds': E.where(n['ref_id'])}
        except Fail: pass
    return n
LIVELY = set()  # young windows in which a button has done something: they take clicks now
def unmoved(w, most=1.5):  # the picture of a window once nothing slides in or fades there any more
    a = look(w); end = time.time() + most
    while time.time() < end:
        lend(time.sleep, .07); b = look(w)
        if not seen_change(a, b): return b
        a = b
    return a
def took(w, n, was, had, secs=.5):  # has a click done anything? Another window, another state of the control, or a change of the picture outside of it: the control itself looks different already when the pointer lies on it. WAS: the picture and the control before
    b, o = n.get('bounds') or was[1]['bounds'], w['bounds']; x, y = int(b['x'] - o['x']), int(b['y'] - o['y']); end = time.time() + secs; tells = lambda m: (m.get('name'), m.get('value'), sorted(set(m.get('states') or []) - {'focused'}))
    def around(p): p = p.copy(); p.paste((0, 0, 0), (max(x - 8, 0), max(y - 8, 0), x + int(b['width']) + 8, y + int(b['height']) + 8)); return p
    while True:
        nap(.03); idle = WORK.still(w)
        try:
            if there_are(had) != had or E.popups(w['pid']) or not (now := E.now(n['ref_id'])) or tells(now) != tells(was[1]) or seen_change(around(was[0]), around(look(w))): return True
        except Fail: return True
        if time.time() > end: return idle < .1 or any(up == w['pid'] and H.born(p) > H.LAST[0] - .3 for p, up, _ in H.processes())  # it is at work: what it does will be seen. Or it has started another program: its window is on its way, and a second click would open a second one
def still_picture(w):
    try: return look(w) if NAT and not IN_PY[0] else None
    except Fail: return None
def stirred(w, was, most=.35):  # after a click at a place: did anything happen at all? An agent that is not told goes on as if it had
    if was is None or not NAT or IN_PY[0]: return ''
    end = time.time() + most
    while time.time() < end:
        lend(time.sleep, .03)
        try:
            if not H.U.IsWindow(w['hwnd']) or H.U.GetForegroundWindow() not in (w['hwnd'], H.root(w['hwnd'])) or E.popups(w['pid']) or seen_change(was, look(w)): return ''
        except Fail: return ''
    return ', but nothing has changed in the window' + in_the_way(w)
TWICE = [False]
def chose_other(w, n):  # on Linux, after a click on a file: which other one is chosen now, and not this one? '' too where nothing tells what is chosen
    end = time.time() + .4; its = lambda c: c.get('name') == n['name'] and 'selected' in (c.get('states') or [])
    while not its(E.now(n['ref_id']) or {}):
        if time.time() > end: t = [c for c in E.tree(w['hwnd'], full=True) if c['role'] in (*ROWS, 'cell') and c.get('name') and 'selected' in (c.get('states') or [])]; return '' if any(map(its, t)) or not t else t[0]['name']
        time.sleep(.02)
    return ''
def not_chosen(w, n):  # on Windows, after a click on a file that is not told as chosen: what is chosen instead, in words. '' when it is chosen after all, or has gone because it was opened
    end = time.time() + .4
    while time.time() < end:
        if not (m := E.now(n['ref_id'])) or 'selected' in m['states']: return ''
        nap(.03)
    try: its = [c for c in tree(w) if c.get('cls') == 'UIItem']
    except Fail: return ''
    now = [c['name'] for c in its if 'selected' in c['states']]; return '' if n['name'] in now or not any(c['name'] == n['name'] for c in its) else f'"{now[0]}" is what is chosen now' if now else 'nothing is chosen now'
def this_row(w, n, rows, again):  # on a Mac, after a click on a row: is the one of that name chosen now? Its list may have been sifted in that very moment
    name = clean(n['name'])
    for i in range(3):
        end = time.time() + .4
        while (there := bool(H.S.got(rows, 'AXRole'))) and name not in (now := [clean(x) for x in H.S.chosen_in(rows)]) and time.time() < end: nap(.02)
        if not there or name in now: return w, n
        try: i < 2 and ((v := again()), v[1].get('ref_id') and E.act(v[1]['ref_id'], 'select'))
        except Fail: break  # it is not there any more, or it cannot be chosen
    if now: raise Fail(f'"{n["name"]}" was clicked, but "{now[0]}" is what is chosen now', sent=True)
    return w, n
def press(verb, app, name, secs=3, held=''):  # HELD: ctrl, shift or both, as ctrl+shift, to choose several
    if not ADDS[0] and {'ctrl', 'shift'} & set(held.lower().split('+')):
        ADDS[0] = True
        try: return press(verb, app, name, secs, held)
        finally: ADDS[0] = False
    before_ = H.LAST[0] if NAT else 0  # when the step before this one was done
    HINT[:] = [('treeitem', 'listitem', 'option', 'row', 'cell'), .5] if verb == 'double' else [('treeitem',), .15]
    UNFOLDED[:] = False, False, set(); more = {**{'double': {'count': 2}, 'right': {'button': 'right'}}.get(verb, {}), **({'hold': [q for q in held.lower().split('+') if q in ('ctrl', 'shift', 'alt')], **({'button': 'middle'} if 'middle' in held.lower() else {}), **({'count': 3} if 'triple' in held.lower() else {})} if held else {})}; cmd = {'click': 'click', 'double': 'double_click', 'right': 'right_click'}[verb]
    held and by_own('a click with ctrl or shift held')
    def at(w, x, y): UNFOLDED[2] = hanging(w) if NAT else set(); return spot(w, x, y, **more)
    if re.fullmatch(POINT, name) and not (NAT and exact(window(app), name)): w = pictured(app); x, y = point_in(w, name); beside(w, x, y); was_ = still_picture(w); return at(w, x, y) + (s_ := stirred(w, was_)) + (f' (pressed at {x},{y} of its {int(w["bounds"]["width"])}x{int(w["bounds"]["height"])} points)' if s_ and f'{x},{y}' != name else ''), 'point'
    if re.fullmatch(r'#\d+', name):
        w = window(app); m = marked(w)
        if not 0 < int(name[1:]) <= len(m): raise Fail(f'there is no {name}: pc marks {app}')
        n = m[int(name[1:]) - 1]; permit(w, n['name']); beside(w, *n['at'], n['name']); return at(w, *n['at']), 'point'
    name, nth = numbered_name(app, name); LED[:] = ['', '', None, None]
    w, n = locate(app, name, secs)
    if not n:
        w = window(app)
        if NAT and w['id'] in PARTLY and (q := next((q for q in reads(w) if not q.get('part') and clean(q['name']) == clean(name)), None)): permit(w, name); return at(w, *q['at']) + ' (read from the picture: only a part of its controls could be read in time)', 'word'
        raise Fail(missing(app, name), 'NOT_THERE')
    if not nth: n, nth = the_file(app, w, n, name)
    if NAT and verb == 'click' and not nth and n['role'] in ('word', 'statictext'): n = beside_it(w, n) or n
    if NAT and 'disabled' in (n.get('states') or []) and (n['role'] == 'menuitem' and E.popups(w['pid']) or LED[2]):  # in an open menu nothing is switched on any more
        all_shut(w); fold_back(w)
        if MAC and not TWICE[0] and time.time() - before_ < 1.5:  # it was opened in the very moment in which a row was chosen: then it may still show what could be done before that
            nap(.5); TWICE[0] = True
            try: return press(verb, app, name + (f'#{nth}' if nth else ''), secs, held)
            finally: TWICE[0] = False
        raise Fail(f'"{n.get("name")}" is there but switched off', 'OFF')
    end = time.time() + min(secs, 5) + 5 * (secs > 2 and NAT and time.time() - before_ < 15 and 'disabled' in (n.get('states') or []) and short(w) not in BROWSERS); last_ = end + 10  # a step before it has just set something going: some programs only wait for another one then, and nothing of that is to be seen
    while NAT and 'disabled' in (n.get('states') or []) and time.time() < end:  # Next is often switched on a moment after the last field was filled
        k_, t_, i_ = H.worked(w['pid']), time.perf_counter(), H.io(w['pid']); nap(.1); busy_ = (H.worked(w['pid']) - k_ > .08 * (time.perf_counter() - t_) or H.io(w['pid']) - i_ > 4000) and not never_rests(w['pid']); at_ = time.time(); v, m = locate(app, name, .3); busy_ = busy_ or time.time() - at_ > 1; w, n = (v, m) if m and m.get('role') != 'word' else (w, n)  # measured while nobody reads its window: that is work for it too. When it is too busy to be read its picture shows the name all the same, and that says nothing about whether it can be pressed
        if secs > 2 and (busy_ or H.please_wait()): end = min(last_, max(end, time.time() + 4))  # it is still loading: what is switched off now may be on when that is done
    twins = []
    if NAT and n.get('ref_id') and n['role'] != 'tab' and clean(n.get('name')).removesuffix(' button') in ANSWERS | set(FRAME) and n.get('win') == w['id'] and (w['app_name'].lower(), w.get('cls')) in E.PARTED:  # a search in such a window ends at the first part of it that has one of that name, often the title row with the cross. Here all of them have to be seen
        try: LOOKED_AT[:] = [{**c, 'win': w['id']} for c in tree(w)]
        except Fail: pass
    alike = lambda: [c for c in each_once() or tree(w) if c['role'] == n['role'] and spelled(c, n, name) and c.get('win') == n.get('win') and 'offscreen' not in (c.get('states') or []) and (c.get('bounds') or {}).get('width')]
    if NAT and n.get('ref_id') and (twins := alike())[1:] and not nth and redrawn(w, n): twins = alike(); n = twins[0] if len(twins) == 1 else n
    if NAT and n.get('ref_id') and twins[1:] and len({(c['bounds']['x'] // 8, c['bounds']['y'] // 8) for c in twins}) > 1:
        o, z = w['bounds'], H.U.GetDpiForWindow(w['hwnd']) / 96; corner = lambda c: clean(c['name']).removesuffix(' button') in FRAME and c['bounds']['y'] - o['y'] < 36 * z and o['x'] + o['width'] - c['bounds']['x'] < 150 * z
        if not nth and [c for c in twins if not corner(c)]: twins = [c for c in twins if not corner(c)]; n = twins[0]  # the button of that name in the window is meant, not the cross in its corner
        if not nth and len(twins) > 1 and clean(name) in ANSWERS:  # a question that the program shows inside its own window: the button that stands in a row with the other answers is meant, not the one of that name in the bar behind it
            says_ = lambda q: clean(plain(q.get('name'))); near_ = [q for q in (LOOKED_AT if len(LOOKED_AT) > 20 else tree(w)) if q.get('bounds') and says_(q) in ANSWERS | KEEP_NOT and says_(q) != clean(name)]
            row_ = [c for c in twins if any(q['role'] == c['role'] and abs(q['bounds']['y'] - c['bounds']['y']) < 12 and abs(q['bounds']['x'] - c['bounds']['x']) < 900 for q in near_)]
            if len(row_) == 1: twins = row_; n = row_[0]
        if not nth and len(twins) > 1 and n['role'] in ('option', 'menuitem') and (r := next((E.box(h) for h in pops(w['pid']) if all(E.box(h)['x'] <= c['bounds']['x'] < E.box(h)['x'] + E.box(h)['width'] for c in twins)), None)):  # twice in the same list that has unfolded, among those used last and in its usual place: both do the same
            n = next((c for c in twins if r['y'] <= c['bounds']['y'] < r['y'] + r['height']), twins[0]); twins = [n]
    if NAT and n.get('ref_id') and len(twins) > 1 and len({(c['bounds']['x'] // 8, c['bounds']['y'] // 8) for c in twins}) > 1:
        if not nth and FIRST_ONE[0] and n['role'] not in (*ROWS, 'cell') and redrawn(w, n, True): twins = alike() or twins
        if not nth and FIRST_ONE[0] and twins[1:]: LOOKED_AT.extend(tree(w)); raise Fail(f'there are {len(twins)} called "{n["name"]}" in {app}: ' + ', '.join(f'"{n["name"]}#{i}" {beside_what(c)}' for i, c in enumerate(twins[:9], 1)) + '. Say which one')
        if nth > len(twins): raise Fail(f'there are only {len(twins)} called "{n["name"]}"')
        n = twins[max(nth, 1) - 1]
    elif nth > 1: raise Fail(f'there is only one called "{n["name"]}" in {app}')
    if NAT and clean(name) in ANSWERS and n['role'] != 'tab' and time.time() - CALLED[0] < 5 and w['id'] in CALLED[1]:  # a tab answers no dialog: Insert in the ribbon is what is meant. Otherwise the dialog that was just called for is not there yet: the button of the same name in the main window means something else, "Save" there writes over the old file
        while time.time() - CALLED[0] < 1.6 and there_are(CALLED[1]) <= CALLED[1]: nap(.03, True)
        if not there_are(CALLED[1]) <= CALLED[1]: CALLED[0] = 0; return press(verb, app, name + (f'#{nth}' if nth else ''), secs, held)
    permit(w, n.get('name'), name)
    says = ('' if (n.get('name') == name if a_file(w, name) else clean(n.get('name')) == clean(name)) else f' (it says "{" ".join(str(n.get("name")).split())}")') + (f' (found by {LED[0]})' if LED[0] else '') + (quicker(w, n.get('name')) if NAT and verb == 'click' and not held and n['role'] in SHARED and n['role'] != 'word' and short(w) not in BROWSERS else '')
    laden = False
    def once_more():  # where it is now. What has gone meanwhile is not clicked at the place where it was: something else stands there
        v, m = locate(app, name, 1)
        if not m: raise Fail(missing(app, name), 'NOT_THERE')
        return v, one_of(app, v, m, name, nth) if nth else m
    if n['role'] == 'word' and NAT and (ready(w) or loaded_up(w)): w, n = once_more()  # it may have moved meanwhile
    if NAT and verb == 'click' and n['role'] != 'word' and DOTS.search(str(n.get('name') or '')) and not E.popups(w['pid']) and not IN_PY[0] and loaded_up(w): w, n = once_more(); laden = True  # it announces a window, and the program is still busy with what was pressed before: that click would be lost, or what moves there taken for an answer to it
    for i in range(4):  # reading takes a moment, and the page may move under it (a side panel closes, a list scrolls): only what still stands where it was read is clicked
        if not NAT or n['role'] != 'word' or not n.get('box') or LOOK[0] != w['id'] or not LOOK[2]: break
        b_ = tuple(int(v) for v in n['box']); was_ = LOOK[2].crop(b_)
        try:
            if not seen_change(was_, look(w).crop(b_)): break
        except Fail: break
        if i == 3: raise Fail(f'"{name}" does not stand still, so it was not clicked', 'NOT_THERE')
        w, n = once_more()
        if n.get('box') and max(abs(p - q) for p, q in zip(n['box'], b_)) < 4: break  # it stands where it stood, only what is behind it changes
    if n['role'] == 'word':
        t_ = time.time(); beside(w, *n['at'], n['name'])
        if time.time() - t_ > 2: w, n = once_more()  # the person was asked, and took their time
    if n['role'] == 'word':
        UNFOLDED[0] = bool(PROMPT.search(n['name'])); WORD[:] = n['name'], n.get('box') or (0, 0, 0, 0), time.time(); PLACE[0] = NAT and LOOK[0] == w['id'] and n.get('box') and LOOK[2].crop(tuple(int(v) for v in n['box'])); was_ = LOOK[2] if LOOK[0] == w['id'] else None; had_ = {v['id'] for v in windows()} if NAT and DOTS.search(n['name']) and verb == 'click' and not more and not IN_PY[0] else None; r = at(w, *n['at']) + f' (read "{n["name"]}" on the picture)'
        for tries in range(3) if had_ else ():  # three dots announce a window: the click is over when it is there, or when the program has come to rest without one
            if tries:  # it did not take that click: it was still busy with the one before, or nothing at all has happened
                if risk(w, n['name']) or PROMPT.search(n['name']) or not stirred(w, was_, .1) and (tries > 1 or only_drawn(w)): break  # what deletes or sends is pressed once. In a game something has come of it when anything looks different: "Continue..." stands in the same place on every page. In a window with controls that may be the list that was still being loaded, so there it is pressed once more
                try: v_, m_ = locate(app, name, .6)
                except Fail: break
                if m_ and m_.get('ref_id') and not TWICE[0]:  # nothing came of it: it was switched off, or the program too busy. Now that the control itself can be asked, that one is waited for and pressed
                    TWICE[0] = True
                    try: return press(verb, app, name + (f'#{nth}' if nth else ''), secs, held)
                    finally: TWICE[0] = False
                if not m_ or m_.get('role') != 'word' or max(abs(a - b) for a, b in zip(m_['at'], n['at'])) > 12: break
                was_ = still_picture(w); r = at(w, *m_['at']) + f' (read "{n["name"]}" on the picture, pressed again: the first time nothing came of it)'
            t0 = since = time.time(); k, t_ = H.worked(w['pid']), time.perf_counter()
            while there_are(had_) <= had_ and not E.popups(w['pid']) and time.time() - since < 1 and time.time() - t0 < (1.2 if never_rests(w['pid']) else 12): wanted(); nap(.05, True); m, u = H.worked(w['pid']), time.perf_counter(); since = time.time() if m - k > .2 * (u - t_) + .001 or H.please_wait() else since; k, t_ = m, u
            if E.popups(w['pid']): return r, 'word'
            if not there_are(had_) <= had_: H.settle(.04, .6); patient(w, had_); return r, 'word'
        return r + stirred(w, was_), 'word'
    if NAT:
        dots = DOTS.search(str(n.get('name') or '')) and (n['role'] in ('button', 'menuitem', 'menubutton', 'splitbutton', 'link') or n['role'] in ('option', 'listitem', 'treeitem') and E.popups(w['pid'])); UNFOLDED[0] = n['role'] in ('tab', 'menubutton', 'splitbutton') or n['role'] in OPENS and ('Expand' in (n.get('available_actions') or []) or WIN and n['role'] == 'menuitem' and verb == 'click' and bool(n.get('ref_id')) and short(w) not in BROWSERS and any(c['role'] in ('menu', 'menuitem') for c in E.inside(n['ref_id'], most=4))); COMING[:] = [time.time() if dots and verb == 'click' else 0, {v['id'] for v in windows()}]; b = n.get('bounds') or {}; x, y = b.get('x', 0) + b.get('width', 0) / 2, b.get('y', 0) + b.get('height', 0) / 2
        def lies(h): r = E.box(h); return r['x'] <= x < r['x'] + r['width'] and r['y'] <= y < r['y'] + r['height']
        lists = pops(w['pid']); menu = [h for h in lists if b.get('width') and lies(h)]
        if lists and not menu and 'ScrollTo' in (n.get('available_actions') or []) and n['role'] in ('option', 'menuitem', 'listitem', 'treeitem', 'cell') and any((r := E.box(h))['x'] <= x < r['x'] + r['width'] for h in lists):  # it is in the list that has unfolded, further down than what is to be seen of it. A click there would hit whatever lies below the list
            try: E.act(n['ref_id'], 'show'); H.settle(.03, .5); b = E.where(n['ref_id']); n = {**n, 'bounds': b}; x, y = b['x'] + b['width'] / 2, b['y'] + b['height'] / 2; menu = [h for h in lists if lies(h)]
            except Fail: pass
        UNFOLDED[1:] = bool(menu), {h for h in lists if not E.a_hint(h)}
        while lists and not menu and str(LAST_KEY[1]).startswith('esc') and time.time() - LAST_KEY[0] < .4: time.sleep(.015); lists = E.popups(w['pid'])  # that menu is just being closed: a click beside it would only close it once more
        if menu and (wait_ := .3 - time.time() + max(POPS[h] for h in menu)) > 0:  # it is just unfolding: what is pressed in this moment is not pressed at all
            until = time.time() + wait_; at_ = lambda: ([tuple(E.box(h).values()) for h in menu], (g := H.frame(menu[0])) and H.region(g[0], g[1], min(g[2], 240), min(g[3], 200))); was_ = at_()
            while time.time() < until:
                time.sleep(.045)
                if (now_ := at_()) == was_ and WORK.still(w) > .04: break  # it stands still, and its program has nothing to do
                was_ = now_
            try: n = {**n, 'bounds': E.where(n['ref_id'])}
            except Fail: pass
        came = False; open_ = set(E.popups(w['pid'])) if menu else set(); was_ = None; aside = panel(w, lists) if COMING[0] else None; shows = lambda: {(c['role'], c.get('name'), c.get('value')) for c in tree(w)}; shown_ = None
        if COMING[0] and not (menu and H.cls(menu[0]) == '#32768'):  # a menu of Windows itself brings up a window. And while one is open its program tells slowly what is in it
            try: shown_ = shows()  # before it is pressed: a small panel is there sooner than anybody can look
            except Fail: pass
        if verb == 'click' and not more and not menu and w['id'] not in LIVELY and n['role'] in ('button', 'link', 'menubutton', 'splitbutton', 'switch') and time.time() - (load(FIRST, {}).get('ids', {}).get(w['id']) or 0) < 5 and not risk(w, n.get('name')):  # in the first seconds of their life programs drop clicks
            try: was_ = unmoved(w), E.now(n['ref_id'])
            except Fail: pass
        young_ = bool(menu) and time.time() - max(POPS.get(h, 0) for h in menu) < .8 and time.time() - H.LAST[0] < 2 and n['role'] in ('menuitem', 'option', 'listitem', 'treeitem'); b = n.get('bounds') or {}; looks_ = lambda: (g := H.frame(menu[0])) and H.region(g[0], g[1], g[2], g[3]); then_ = None
        if young_ and verb == 'click' and b.get('width'): H.send(H.move(int(b['x'] + b['width'] / 2), int(b['y'] + b['height'] / 2))); time.sleep(.035); then_ = looks_()  # with the pointer on it, before it is pressed
        seen_ = (still_picture(w), E.now(n['ref_id'])) if laden else (None, None)
        if MAC and n['role'] in ROWS and not menu and hasattr(n['ref_id'], 'element') and H.S.sifted(n['ref_id'].element, before_): w, n = once_more()
        if not IN_PY[0] and time.time() - before_ < 1.5: n = stood(n)
        rows_ = MAC and n['role'] in ROWS and not menu and verb == 'click' and not more and hasattr(n['ref_id'], 'element') and H.S.list_of(n['ref_id'].element)
        r = own_press(verb, w, n, more)
        if r and rows_: w, n = this_row(w, n, rows_, once_more)
        if r and was_ and was_[1]:
            if took(w, n, was_, COMING[1]): LIVELY.add(w['id'])
            elif own_press(verb, w, n, more): r += ' (done once more: the program had only just come up)'
        if r and verb == 'click' and not more and 'Select' in (n.get('available_actions') or []) and n['role'] in ('option', 'tab', 'listitem', 'radiobutton', 'treeitem'):
            had_ = 'focused' in (n.get('states') or []); picked = lambda m: not m or {'selected', 'checked'} & set(m['states']) or not WIN and not had_ and 'focused' in m['states']; young = time.time() - (load(FIRST, {}).get('ids', {}).get(w['id']) or 0) < 9; tells_ = WIN and n.get('cls') == 'UIItem'; end = time.time() + (1.5 if young or tells_ else 0)  # it has only just come up: does it take the mouse already? What was chosen must be chosen now, or gone. A file of the File Explorer always tells it
            while time.time() < end and not picked(E.now(n['ref_id'])):
                if WORK.still(w) > .15 < time.time() - H.LAST[0] and there_are(COMING[1]) <= COMING[1]: E.act(n['ref_id'], 'press') if WIN else own_press(verb, w, n, more); r += ' (done once more: the ' + ('program had only just come up)' if young else 'click had not chosen it)'); break  # elsewhere with the mouse again: some never tell what is chosen, and a file that is pressed is opened
                nap(.02)
            if tells_ and not picked(E.now(n['ref_id'])) and (x := not_chosen(w, n)): raise Fail(f'"{n["name"]}" was clicked, but {x}', sent=True)
            PICKED[:] = w, n, time.time()
        if r and not (WIN or MAC or menu or more) and verb == 'click' and n['role'] in (*ROWS, 'cell') and a_file(w, str(n.get('name') or '')) and chose_other(w, n):  # its list has moved under the click: once more, there where it is now
            w, n = once_more(); own_press(verb, w, n, more)
            if x := chose_other(w, n): raise Fail(f'"{n["name"]}" was clicked, but "{x}" is what is chosen now', sent=True)
        if r:
            for tries in range(4) if young_ and verb == 'click' else ():  # an entry of a menu that has only just come up. The menu goes away, or shows another one. What is read while it does so is not there any more. A panel that stays open is no menu: whoever presses there twice has done it twice
                t1 = time.time(); end = t1 + (.7 if tries else .4); idle = 0
                while (still := set(E.popups(w['pid'])) == open_) and time.time() < end and not (idle > .06 and time.time() - t1 > .09): nap(.015, True); idle = WORK.still(w)
                if not still or tries and time.time() - max(POPS.get(h, 0) for h in menu) > .8: break  # in the first quarter of a second menus take no click, though they are there to be seen
                if then_ and looks_() != then_: break  # something in it looks different now: it was taken
                now_ = next((c for h in (*menu, w['hwnd']) for c in E.find(h, n.get('name') or '') if c['role'] == n['role']), None)
                if not now_ or now_['states'] != [q for q in n.get('states') or [] if q != 'focused'] and set(now_['states']) - {'focused'} != set(n.get('states') or []) - {'focused'}: break  # it has done something, though the menu stays
                own_press(verb, w, n, more)  # nothing at all has happened, and the program has nothing to do: once more
            if COMING[0] and os.environ.get('PC_HANDS') != 'off':
                end = time.time() + 3; f = H.state()[:2]; last_ = time.time() + 15; k_, t_ = H.worked(w['pid']), time.perf_counter()
                while time.time() < end and there_are(COMING[1]) <= COMING[1] and not (set(E.popups(w['pid'])) - open_) and H.state()[0] == f[0]:
                    nap(.04, True); m_, u_ = H.worked(w['pid']), time.perf_counter()
                    if u_ - t_ > .15: end = min(last_, max(end, time.time() + 1.2)) if m_ - k_ > .3 * (u_ - t_) or H.please_wait() else end; k_, t_ = m_, u_  # it is at work on it: a window that has to be filled first takes its time
                    if aside and not laden and time.time() > end - 2.85 and (came := aside()): break  # not everything that is announced with dots is a window of its own: many programs open a panel at the side of the one they have
                for _ in range(2):  # it was still loading when it was pressed: what has changed since says nothing about that click
                    if not laden or risk(w, n.get('name')) or not all(seen_) or took(w, n, seen_, COMING[1]) or not there_are(COMING[1]) <= COMING[1] or set(E.popups(w['pid'])) - open_ or not (now_ := E.now(n['ref_id'])) or 'disabled' in now_['states']: break
                    H.LAST[0] = time.time(); loaded_up(w); end = last_ = time.time() + 8
                    if not there_are(COMING[1]) <= COMING[1]: break
                    own_press(verb, w, {**n, 'bounds': now_['bounds']}, more); r += ' (pressed again: it was still loading)'; end = time.time() + 2; k_, t_ = H.worked(w['pid']), time.perf_counter()
                    while time.time() < end and there_are(COMING[1]) <= COMING[1]:
                        nap(.05, True); m_, u_ = H.worked(w['pid']), time.perf_counter()
                        if u_ - t_ > .15: end = min(last_, max(end, time.time() + 1.2)) if m_ - k_ > .3 * (u_ - t_) or H.please_wait() else end; k_, t_ = m_, u_
                if laden and not there_are(COMING[1]) <= COMING[1]: patient(w, COMING[1])
                if not came and there_are(COMING[1]) <= COMING[1] and not (set(E.popups(w['pid'])) - open_) and H.state()[:2] == f:
                    if shown_ is not None and shows() == shown_: raise Fail(f'nothing came of "{n["name"]}"', 'NO_EFFECT')
                    if shown_ is None: r += ', but no window has come up'
            if verb == 'click' and not more:
                if menu and LED[0] and LED[0] != 'larger window': TRAIL[:] = [(s, 'menuitem', w['id'], time.time(), short(w), False, 0) for s in LED[0].split('; there is also ')[0].split(' > ')]  # it was led there: that is the way to it, and not what was pressed before
                trod(w, n, bool(menu), came)
            if verb == 'click' and LED[2]: fold_back(w, n['role'] in ('checkbox', 'radiobutton'))
            elif verb == 'click' and not menu and n['role'] in ('checkbox', 'switch', 'togglebutton') and not IN_PY[0] and not untold(n):  # one click switches it on, the next one off: it is told how it stands now
                before_, t1 = {'checked', 'pressed', 'selected'} & set(n.get('states') or []), time.time()
                while (now_ := E.now(n['ref_id'])) and {'checked', 'pressed', 'selected'} & set(now_['states']) == before_ and (time.time() < t1 + .25 or not WIN and time.time() < t1 + 1.5 and there_are(COMING[1]) <= COMING[1]): nap(.02, True)  # a busy program says it late: told too early, a switch that has just been switched on was said to be off
                if now_: on_ = {'checked', 'pressed', 'selected'} & set(now_['states']); r += f", it is {'on' if on_ else 'off'} now" if on_ != before_ else f", it is still {'on' if on_ else 'off'}"
            return r + says, 'button' if n['role'] == 'tab' and fixed_tab(w, n) else n['role']
    try: return act(cmd, ref_id=n['ref_id'], timeout_ms=2000 if n['role'] == 'link' else None) + says, n['role']  # a link that opens a new page is waited for as long as this
    except Fail as e:
        if e.sent: raise
        b, o = n.get('bounds'), w['bounds']  # it can be seen but not pressed by name: press the spot
        if not b or not b['width']: raise
        return at(w, int(b['x'] - o['x'] + b['width'] / 2), int(b['y'] - o['y'] + b['height'] / 2)) + says, n['role']
def panel(w, lists):  # says whether a good part of the window has changed since now, and stands still again. What lies under an open menu does not count, for that goes away
    from PIL import ImageChops
    if not in_view(w) and not lists: return None
    o = w['bounds']; holes = [tuple(int(v) for v in (r['x'] - o['x'] - 16, r['y'] - o['y'] - 16, r['x'] - o['x'] + r['width'] + 16, r['y'] - o['y'] + r['height'] + 16)) for r in map(E.box, lists)]
    def pic():
        im = look(w).convert('L')
        for b in holes: im.paste(0, b)
        return im.reduce(4)
    try: first = pic()
    except (Fail, ValueError): return None
    last = [first]; most = first.width * first.height
    def changed():
        try: im = pic()
        except (Fail, ValueError): return False
        same = im.size == last[0].size and not ImageChops.difference(im, last[0]).point(lambda v: 255 if v > 6 else 0).getbbox(); last[0] = im
        if not same or im.size != first.size: return False
        b = ImageChops.difference(im, first).point(lambda v: 255 if v > 6 else 0).getbbox(); return bool(b) and (b[2] - b[0]) * (b[3] - b[1]) > .08 * most
    return changed
def held_(more): return more.get('hold') or more.get('count', 1) > 1 or more.get('button', 'left') != 'left'
def seen_of(b, o):  # what a window O shows of a control with the box B, some points away from its edge: right there a person takes hold of the window itself. (x, y, width, height)
    x, y = max(b['x'], o['x'] + 6), max(b['y'], o['y'] + 6); return x, y, min(b['x'] + b['width'], o['x'] + o['width'] - 6) - x, min(b['y'] + b['height'], o['y'] + o['height'] - 6) - y
def cut_away(b, o):  # does the edge of the window leave less than a strip of it?
    if WIN or not (b.get('width') and b.get('height') and o.get('width') and o.get('height')) or b['x'] >= o['x'] and b['y'] >= o['y'] and b['x'] + b['width'] <= o['x'] + o['width'] and b['y'] + b['height'] <= o['y'] + o['height']: return False
    _, _, c, t = seen_of(b, o); return c < min(12, b['width'] / 2) or t < min(12, b['height'] / 2)
def off_edge(b, o, p):  # the place where it is pressed or taken: P, or the middle of what is to be seen of it when the edge cuts P off
    if WIN or not p or not o.get('width'): return p
    x, y, c, t = seen_of(b, o); return p if c <= 0 or t <= 0 else (p[0] if x <= p[0] <= x + c else int(x + c / 2), p[1] if y <= p[1] <= y + t else int(y + t / 2))
def past_no_dialog(w, n):  # a window that waits for a dialog of its own takes nothing by hand. Pressed all the same, a program of GTK 3 hears nothing any more until the dialog is closed. On a Mac such a dialog is told as a part of its window
    end = time.time() + .5
    while not H.U.IsWindowEnabled(w['hwnd']):  # one that has just been answered may be seen a moment longer
        if time.time() > end: raise Fail(f'"{n.get("name")}" cannot be pressed now: the dialog "{H.title(H.front(w["hwnd"]))[:60]}" is open in front of it. Answer or close it first', 'COVERED')
        nap(.02)
def put_anew(w, n):  # the File Explorer throws away the menu that it has begun to lay out and puts a new one in its place: the old entry goes on answering, and never gets a place. The new one, or None
    for h in E.popups(w['pid']):
        try: like = [c for c in E.find(h, n.get('name') or '') if c['role'] == n['role'] and c.get('ref_id') and c['bounds'].get('width')]
        except Fail: continue
        if like: return {**n, **like[0]}
def on_picture(n):  # where the picture of a file stands in its entry, counted from the corner of that entry. A click on the NAME of a file that is chosen already begins to give it a new name: ctrl+c then copies letters, and what is typed goes into the name. None where it is not told
    b = n.get('bounds') or {}
    try: q = next(c['bounds'] for c in E.inside(n['ref_id'], most=12) if c['role'] == 'textfield' and c['cls'] in ('UIProperty', 'UISmartProperty') and c['bounds']['width'])
    except (Fail, StopIteration): return None
    x, y = q['x'] - b['x'], q['y'] - b['y']; return (b['width'] / 2, y / 2) if y > .4 * b['height'] else (x - min(x, b['height']) / 2, b['height'] / 2) if x > 8 else None  # above its name, or before it. A little box to tick may stand further to the left
def lies(n):  # where a control is just now. None: nobody can tell, or it has been put anew
    try: b = n.get('ref_id') and E.where(n['ref_id'])
    except Fail: return None
    return b if b and b.get('width') and b.get('height') else None
def arrived(w, n, p, spot):  # the pointer goes to P in the control N, and that takes up to a tenth of a second. A window that still arranges itself has put something else there by then: the name of a file went into the field for tags below it. The place to press then. SPOT: where to press in such a box
    for _ in range(4):
        a = lies(n); H.go(w['hwnd'], *p); b = a and lies(n)
        if not b or b['x'] <= p[0] < b['x'] + b['width'] and b['y'] <= p[1] < b['y'] + b['height'] or b == a and hits(w, n, p) is not False: break
        end = time.time() + .8
        while time.time() < end:  # until it stands still
            a = b; nap(.04); b = lies(n) or a
            if b == a: break
        p = spot(b) or p
    return p
def own_press(verb, w, n, more):  # Windows
    NAT and not WIN and not MAC and past_no_dialog(w, n)
    E.PRESSED[:] = [clean(n.get('name')), str(n.get('aid') or '').lower()]
    if 'disabled' in (n.get('states') or []): raise Fail(f'"{n.get("name")}" is there but switched off', 'OFF')
    if n.get('closed') and verb == 'click': H.front(w['hwnd']); E.act(n['ref_id'], 'press'); return 'ok'  # it lies in a menu that is not open
    if n['role'] == 'treeitem' and 'expanded' in (n.get('states') or []) and verb == 'double' and n.get('ref_id'): own_press('click', w, n, {}); return 'ok, it was open already, and stays so'  # a second double click would fold it up again, and nobody who names it wants that
    hands = os.environ.get('PC_HANDS') != 'off'; over_ = None; can = set(n.get('available_actions') or []) & {'Click', 'Toggle', 'Select', 'Expand', 'Collapse'}; o = w['bounds']; b = n.get('bounds') or {}
    there_ = WIN and verb == 'click' and not more and n.get('cls') == 'UIItem' and n.get('ref_id') and b.get('width') and on_picture(n)
    spot_ = lambda b: (int(b['x'] + there_[0]), int(b['y'] + there_[1])) if there_ and b.get('width') else off_edge(b, {} if n.get('hwnd') else o, (int(b['x'] + (min(b['width'] / 2, 1.7 * b['height']) if n['role'] in ('option', 'listitem', 'row', 'treeitem') and b['width'] > 8 * b['height'] else b['width'] / 2)), int(b['y'] + b['height'] / 2))) if b.get('width') and b.get('height') else None;  # the row of a list is pressed where its name stands, as a person does it: many a list takes nothing in the empty part behind it
    inside = lambda p: p and (WIN or not H.beyond(*p)) and (n.get('page') or n.get('hwnd') or o['x'] <= p[0] < o['x'] + o['width'] and o['y'] <= p[1] < o['y'] + o['height'])
    if hands and verb == 'click' and n['role'] in ('menubutton', 'splitbutton') and 'Expand' in can and n.get('ref_id') and b.get('width'):  # a button with an arrow: the list is meant. The other part, which does the last thing again, covers its middle
        for c in E.inside(n['ref_id'], most=12):
            q = c.get('bounds') or {}
            if c['role'] in ('button', 'switch', 'splitbutton') and q.get('width') and (right := b['x'] + b['width'] - q['x'] - q['width']) >= 0 and (below := b['y'] + b['height'] - q['y'] - q['height']) >= 0 and max(right, below) > 7: b = {**b, 'x': q['x'] + q['width'], 'width': right} if right >= below else {**b, 'y': q['y'] + q['height'], 'height': below}; n = {**n, 'bounds': b}; break
    if hands and not WIN and not (o['width'] and o['height']):  # Wayland tells of a window before it has been drawn. Nobody can press anything in it until then
        end = time.time() + 2.5
        while time.time() < end and not (w := window(w['id']))['bounds']['width']: nap(.01)
        n = next((c for c in tree(w) if c.get('ref_id') and (c['role'], c.get('name')) == (n['role'], n.get('name'))), n); o = w['bounds']; b = n.get('bounds') or {}
    if hands:
        end = time.time() + .8
        while not b.get('width') and n.get('ref_id') and time.time() < end and not (WIN and n['role'] == 'menuitem' and others_front(w) and not hanging(w)):  # a menu that is only just unfolding tells its entries before they have a place. One that somebody else has shut goes on telling them, and they never get one
            try: b = E.where(n['ref_id'])
            except Fail: b = {}
            if b.get('width'): n = {**n, 'bounds': b, 'states': [x for x in n.get('states') or [] if x != 'offscreen']}
            elif new := put_anew(w, n): n = new; b = n['bounds']
            else: nap(.02)
        p = spot_(b)
        if p and not WIN and H.beyond(*p) and H.into_sight(w['hwnd']):  # its window is higher than the screen
            end = time.time() + 1.5; b = {}
            while time.time() < end and ((q := E.where(n['ref_id'])) != b or H.beyond(*spot_(q))): b = q; nap(.08)  # until the program has laid out everything anew
            w = window(w['id']); o = w['bounds']; p = spot_(b)
        if WIN and n['role'] == 'menuitem' and not b.get('width'): raise Fail(f'"{n.get("name")}" is there but not to be seen, so it was not pressed', 'OFF')  # its menu is gone. Asked to bring it into sight all the same, WinUI unfolds what lies behind it in a corner of the window, and no key shuts that again
        if 'offscreen' in (n.get('states') or []) or not inside(p) or not n.get('hwnd') and cut_away(b, o):
            b_ = b
            try: bring_in(w, n); time.sleep(.05)
            except Fail as e:
                if e.code == 'FAR': raise
                WIN or rolled(w, n)
            try: b = E.where(n['ref_id'])
            except Fail: b = {}
            end = time.time() + (.3 if NAT and not WIN else 0)
            while b and time.time() < end and (b == b_ or not inside(spot_(b))): nap(.02); b = E.now(n['ref_id']) or {}; b = b.get('bounds') or {}  # a list slides there, and tells the new place a moment later
            if b and not WIN: n = itself(w, n); b = n['bounds']
            p = spot_(b)
        if inside(p):
            if not WIN and getattr(H.S, 'kit', lambda h: '')(w['hwnd']) in ('gtk', 'GTK') and (open_ := [H.frame(h) for h in E.popups(w['pid'])]) and not any(x <= p[0] < x + c and y <= p[1] < y + t for x, y, c, t in open_): all_shut(w)  # there a click elsewhere does no more than close the open menu
            try: H.front(w['hwnd'])
            except Fail:
                if verb != 'click' or not can: raise
                p = None
            on = hits(w, n, p) if p else None
            if WIN and p and on is not True and not H.family(H.under(*p), w['hwnd']):  # a window of another program has come up over it in this very moment: before that one once more, as a person does it
                try: H.front(w['hwnd']); H.here(w['hwnd'], *p); on = hits(w, n, p)
                except Fail as e: over_ = e
            if p and on is not True:
                try:
                    if (b2 := E.where(n['ref_id'])) != b and b2.get('width'): b = b2; p = spot_(b); p = p if WIN or inside(p) else None; on = hits(w, n, p) if p else None  # it has moved meanwhile, or its list has been folded up
                except Fail: on = False
            like = [c for c in tree(w) if c['role'] == n['role'] and c.get('ref_id') and clean(c.get('name')) == clean(n.get('name')) and inside(spot_(c['bounds'])) and 'offscreen' not in c['states']] if p and on is False else []
            if new := next((c for c in like if c['bounds'] == b), like[0] if len(like) == 1 else None):  # the program has put a new one in its place meanwhile, or moved it. Only one of the same name: another button may stand there now
                n = new; b = n['bounds']; p = spot_(b); on = hits(w, n, p)
            elif p and on is False:
                try: E.where(n['ref_id'])
                except Fail: raise Fail(f'"{n.get("name")}" has gone meanwhile, the program shows something else now', 'STALE_REF') from None
            if p and on is False and b['width'] > 40:  # its middle is covered: try nearer to its beginning
                q = int(b['x'] + min(14, b['width'] / 4)), p[1]; p, on = (q, True) if hits(w, n, q) else (p, False)
                if on is False and (q := in_reach(w, n, p)) != p: p, on = q, True
            if p and on is not False:
                if n['role'] in ROWS and verb == 'click' and not held_(more): H.apart(*p)  # the same row pressed twice in quick succession would be opened
                had = not WIN and verb == 'click' and n['role'] == 'menu' and getattr(H.S, 'kit', lambda h: '')(w['hwnd']) != 'GTK' and set(E.popups(w['pid']))  # an entry of an open menu that unfolds more. GTK 4 shows that in the same little window
                menu_ = WIN and n['role'] == 'menuitem' and {'collapsed', 'haspopup'} <= set(n.get('states') or []) and set(E.popups(w['pid']))
                stay = {'until': lambda: set(E.popups(w['pid'])) - had} if had and getattr(H.S, 'WAYLAND', False) else {'on': on_} if WIN and (on_ := H.under(*p)) in E.popups(w['pid']) else {}  # GNOME 46 refuses the further menu when the button is up again before the program has asked for it, and then all of them shut
                if WIN and not stay and UNFOLDED[1] and verb == 'click' and n['role'] in ('menuitem', 'menubutton') and not H.foreign(w['hwnd'], *p) and not any((r := E.box(h))['x'] <= p[0] < r['x'] + r['width'] and r['y'] <= p[1] < r['y'] + r['height'] for h in hanging(w)): raise Fail(f'"{n.get("name")}" is there but not to be seen, so it was not pressed', 'OFF')  # a window has shut its menu since it was looked for, and what lies below it would get the click
                adds_ = n['role'] in ROWS and 'ctrl' in more.get('hold', ()); turns_ = adds_ or n['role'] in ('checkbox', 'switch', 'togglebutton'); sure_ = WIN and verb == 'click' and n.get('ref_id') and not UNFOLDED[1] and (adds_ or not held_(more) and (turns_ or n['role'] in (*ROWS, 'radiobutton', 'tab')))  # does it say of itself whether it has been chosen?
                on_ = lambda c: {'selected', 'checked', 'pressed'} & set(c.get('states') or []); was_, t_ = sure_ and on_(E.now(n['ref_id']) or n if adds_ else n), time.time()
                try: H.click(w['hwnd'], *arrived(w, n, p, spot_), more.get('button', 'left'), more.get('count', 1), more.get('hold', ()), **stay)
                except Fail as e:
                    if e.sent or e.code != 'COVERED' or verb != 'click' or not can: raise
                else:
                    def shut(secs):
                        end = time.time() + secs
                        while (still := set(E.popups(w['pid'])) == had) and time.time() < end: nap(.015, True)
                        return still
                    for once in (0, 1) if WIN and menu_ and verb == 'click' else ():  # the further menu comes up half a second later, and with it what is asked for next. When none has come and the entry says that it is still folded up, its own menu was too young for a click
                        end = time.time() + .9
                        while set(E.popups(w['pid'])) == menu_ and time.time() < end: nap(.015, True)
                        if once or set(E.popups(w['pid'])) != menu_ or others_front(w) or 'collapsed' not in ((E.now(n['ref_id']) or {}).get('states') or []): break
                        H.click(w['hwnd'], *p, **stay)
                    if sure_ and (others_front(w) or H.fronted(w['pid'], t_ - .1)):  # a window came up while it was pressed: has it been chosen, or let go of?
                        lost_ = lambda: bool(c := E.now(n['ref_id'])) and (on_(c) == was_ if turns_ else not on_(c)); end = time.time() + .4
                        while (gone_ := lost_()) and time.time() < end: nap(.02)
                        if gone_: H.click(w['hwnd'], *arrived(w, n, p, spot_), 'left', 1, more.get('hold', ()))
                    if WIN and verb == 'click' and n['role'] in ROWS and n.get('ref_id') and not held_(more) and H.of_files(*p):  # the File Explorer has shut its field for a name behind another window, and since then the keys go to its window itself: a click on the file that is chosen already does not change that, and f2 or ctrl+c would be lost
                        end = time.time() + .15
                        while not H.at_files(w['hwnd']) and time.time() < end: nap(.01)
                        if not H.at_files(w['hwnd']): E.act(n['ref_id'], 'focus')
                    if stay: time.sleep(.06)
                    if had and shut(.3): H.glide(p[0], p[1] + int(b['height']), .03); H.glide(*p, .03); shut(.6)  # Audacity shuts its first one again as soon as the button is let go. Every one opens under a pointer that has come and rests there
                    return 'ok'
    if 'disabled' in (n.get('states') or []): raise Fail(f'"{n.get("name")}" is there but switched off', 'OFF')
    if verb == 'click' and 'SetFocus' in (n.get('available_actions') or []) and n['role'] in ('textfield', 'searchfield', 'textarea', 'document', 'combobox'): E.act(n['ref_id'], 'focus'); return 'ok (without the mouse)'
    if (verb != 'click' or not can or held_(more)) and hands and over_: raise over_
    if verb != 'click' or not can or held_(more): raise Fail(f'"{n.get("name")}" cannot be reached with the mouse: ' + ('something lies over it' if hands else 'the real mouse is off (PC_HANDS)'))
    if not b.get('width') or not b.get('height'): raise Fail(f'"{n.get("name")}" is there but not to be seen, so it was not pressed', 'OFF')
    if WIN and n['role'] in ('menuitem', 'menubutton') and UNFOLDED[1] and not hanging(w): raise Fail(f'"{n.get("name")}" is there but not to be seen, so it was not pressed', 'OFF')  # its menu was shut in this very moment. WinUI goes on telling the entry, takes the press, and nothing comes of it
    a_file_ = not WIN and n['role'] in (*ROWS, 'cell') and short(w) in getattr(H, 'FILES', ())  # pressed, it would be opened: a click only chooses it
    E.act(n['ref_id'], 'select' if a_file_ else 'press'); H.seen([spot_(b)]) if inside(spot_(b)) else None; end = time.time() + .5
    while a_file_ and 'selected' not in ((E.now(n['ref_id']) or {}).get('states') or []):
        if time.time() > end: raise Fail(f'"{n.get("name")}" cannot be reached with the mouse, something lies over it, and without the mouse it is not chosen', 'NO_EFFECT')
        time.sleep(.02)
    return 'ok (without the mouse, it is covered or out of sight)' if hands else 'ok'
TELLS = {}  # window: how long it took the last time to say what lies at a place
def hits(w, n, p):  # would a click there reach it? Another part of the same window may lie over it, so the program itself is asked. Only one that needs half a second for that answer is looked at from outside afterwards
    k = w['hwnd']
    if TELLS.get(k, 0) > .5: return H.family(H.under(*p), k)
    len(TELLS) > 300 and TELLS.clear(); t = time.monotonic(); r = E.hits(n['ref_id'], *p); TELLS[k] = time.monotonic() - t; return r
UNSET = set()  # fields of these kinds in these windows do not take a text as a whole: no need to try again
FIELDS = ('textfield', 'searchfield', 'textarea', 'document', 'spinbutton', 'incrementor', 'cell', 'combobox', 'slider')
def same_number(a, b):  # 10 became "10.00 cm": the same number, with what the program adds. 9 is not 9.5
    num = lambda t: (m := re.fullmatch(r'\s*([-+]?[\d.,]*\d)\s*(\D*)', plain(t))) and (m[1].replace(',', '.'), m[2]); x, y = num(a), num(b)
    try: return bool(x and y and not y[1].strip() and float(x[0]) == float(y[0]))
    except ValueError: return False
def by_notches(w, n, want):  # a slider that takes no number from outside: with the keys, as a person does it. From one end, and one step tells how large all are
    def at(was=None):  # where it stands, once it has moved
        end = time.time() + .4
        while True:
            m = re.match(r'\s*([-+]?\d+([.,]\d+)?)', str(E.text_of(n['ref_id']) or '')); v = float(m[1].replace(',', '.')) if m else None
            if v != was or time.time() > end: return v
            time.sleep(.01)
    H.front(w['hwnd']); E.act(n['ref_id'], 'focus'); H.settle(.02, .3); v = at(); H.press(w['hwnd'], 'home'); low = at(v); H.press(w['hwnd'], 'right'); one = at(low)
    if low is None or one is None or one == low: raise Fail(f'"{n.get("name")}" is a slider that takes no number and does not move with the keys: drag it with pc drag', sent=True)
    k = round((want - one) / (one - low))
    if not -1 <= k <= 1000: raise Fail(f'"{n.get("name")}" begins at {low:g} and moves in steps of {one - low:g}: it does not go to {want:g}', sent=True)
    for _ in range(abs(k)): H.press(w['hwnd'], 'right' if k > 0 else 'left')
    end = time.time() + 1.5
    while (v := at()) is not None and abs(v - want) > abs(one - low) * .51 and time.time() < end: time.sleep(.02)
    if v is None or abs(v - want) > abs(one - low) * .51: raise Fail(f'"{n.get("name")}" stands at {v} now, not at {want:g}', sent=True)
    return 'ok' if v == want else f'ok, it stands at {v:g}: it moves in steps of {one - low:g}'
CONFIRMED = []  # the window in which a field has taken its text with return a moment ago: whoever presses return right after that means the same one
def elsewhere(g, n):  # is the cursor in G, and that is not the field N?
    a, b = (g or {}).get('bounds') or {}, n.get('bounds') or {}; return bool(g and getattr(g.get('ref_id'), 'element', 0) != getattr(n.get('ref_id'), 'element', 1) and (g.get('role') in ('button', 'menuitem', 'link') or a.get('width') and b.get('width') and not (a['x'] >= b['x'] - 12 and a['y'] >= b['y'] - 12 and a['x'] + a['width'] <= b['x'] + b['width'] + 12 and a['y'] + a['height'] <= b['y'] + b['height'] + 12)))
def strays(g, n): return bool(g) and elsewhere(g, {**n, 'bounds': lies(n) or n.get('bounds')})  # the same, by the place where that field is now: it may have grown when it took the cursor, or slid along, and then another one lies where it was
def with_return(w, n):  # the size of the letters, the zoom, a path: a field in a bar with tools goes by what stands in it only after return. Whoever only hears "ok" goes on, and nothing has changed. What is to be said about it
    import pc_asks
    if WIN or a_dialog(w) or n['role'] not in ('textfield', 'combobox') or re.search(r'search|find|filter', clean(n.get('name'))) or a_terminal(w) or pc_asks.SHELL.search(n.get('name') or '') or not E.in_bar(n['ref_id']): return ''  # what a shell is given counts when the person has said yes to it, and that is asked with its return
    def in_it():
        end = time.time() + .4
        while ((g := E.focused()) is None or elsewhere(g, n)) and time.time() < end: time.sleep(.02)
        return g and not elsewhere(g, n)
    try:
        if (e := getattr(n['ref_id'], 'element', None)) and getattr(H.S, 'of_qt', lambda e: False)(e): raise Fail('there that only puts the cursor into it, or unfolds its list')
        E.act(n['ref_id'], 'press')
    except Fail:
        if not in_it():
            try: own_press('click', w, n, {})
            except Fail: pass
            if not in_it(): return ', but it counts only after return, and the cursor is not in that field: click it, then press return'  # pressed all the same, it would take the place of what is marked in the text
        try: H.press(w['hwnd'], 'return')
        except Fail as e: return f', but it counts only after return, and that was not pressed: {e}'
    CONFIRMED[:] = [w['id']]; H.settle(.03, .4); return ''
def told_late(w, n):  # the bar has not told this field yet what is marked now, and would write over what is put into it: return took an empty name of a font, and the whole text had none. So long it is waited, or until it has been told
    end = H.LAST[0] + H.late_bars(w['hwnd'])
    if time.time() >= end or not n.get('name') or a_dialog(w) or not WIN and not E.in_bar(n['ref_id']): return  # one without a name is the box for the cell in a table, and that is told at once
    was = E.text_of(n['ref_id'])
    while time.time() < end and E.text_of(n['ref_id']) == was: time.sleep(.015)
def fill(w, n, text):  # a field, whatever its kind: at once if it takes that, else by hand over what it holds. It is read back in any case
    if n['role'] not in FIELDS and 'SetValue' not in (n.get('available_actions') or []): have = list(dict.fromkeys(str(c['name'])[:40] for c in tree(w) if c['role'] in FIELDS and c.get('name'))); raise Fail(f'"{n.get("name")}" is a {n["role"]}, not a field; nothing was typed. ' + (f'Fields here: {" | ".join(have[:20])}' if have else 'To type where the cursor is, leave the name away'))
    if n['role'] == 'cell': own_press('click', w, n, {}); H.settle(.03, .4); return put_text(w, text)  # typed, not set: see there
    try:
        if (kind_ := (w['hwnd'], n['role'], n.get('cls'))) in UNSET: raise Fail('it has not taken one before')
        told_late(w, n); E.act(n['ref_id'], 'set', text); time.sleep(.01); now = E.text_of(n['ref_id']); end = time.time() + .3 * H.modern(w['hwnd'])
        while now is not None and plain(now) != plain(text) and time.time() < end: time.sleep(.015); now = E.text_of(n['ref_id'])
        if now is None or plain(now) == plain(text) or same_number(now, text):
            if os.environ.get('PC_HANDS') != 'off':  # the cursor belongs where the text went, so that return and tab go on from there
                try: H.front(w['hwnd']); E.act(n['ref_id'], 'focus'); return 'ok' + with_return(w, n)
                except Fail: pass
            return 'ok'
    except Fail as e:
        if e.sent and e.code == 'TIMEOUT': raise
    UNSET.add(kind_); len(UNSET) > 300 and UNSET.clear()
    if n['role'] == 'slider' and re.fullmatch(r'[-+]?\d+([.,]\d+)?', text): return by_notches(w, n, float(text.replace(',', '.')))
    who = lambda g: g and (g.get('role'), g.get('name'), g.get('bounds'))
    for more in (3, 2, 1, 0):  # a window that still arranges itself puts another field under the pointer, or hands the cursor on a moment later: then once more
        n = {**n, 'bounds': lies(n) or n.get('bounds')}; was = who(E.focused()); own_press('click', w, n, {}); H.settle(.03, .4); end = time.time() + .6
        while ((g := E.focused()) is None or strays(g, n)) and time.time() < end + 1.4 * (g is None and not WIN): time.sleep(.03)  # a program that is busy says nothing at all
        if g is None: raise Fail(f'nothing was typed: it cannot be told whether the cursor is in the field "{n.get("name")}". Click it, then type without the name')
        if strays(g, n) and more > 1 and who(g) != was: continue  # the click has gone past it
        if strays(g, n): raise Fail(f'nothing was typed: the field "{n.get("name")}" did not take the cursor, it is in {g["role"]} "{(g.get("name") or "")[:50]}"')  # selecting everything there would replace a whole document
        H.press(w['hwnd'], 'ctrl+a')
        try: return put_text(w, text, over=True, meant=n)
        except Fail as e:
            if e.code != 'ASTRAY' or not more: raise
def same_words(t): return re.sub(r'[^\w]+', '', plain(t)).casefold()  # what is left when a program has set capitals, quotes and dashes its own way
def plain(t): return re.sub(r'\s+', ' ', str(t or '').translate({0x201c: '"', 0x201d: '"', 0x2018: "'", 0x2019: "'", 0xa0: ' '})).strip()  # as it was typed, whatever the program made of the quotes
def cursor(w, secs=2.5):  # where typed text would go: the control with the cursor, once the window is ready for it
    H.front(w['hwnd'])
    if w.get('cls') == '#32770' and w['id'] not in {u[0] for u in USED.values()} and (f := H.file_line(w['hwnd'])) and H.focus().focus != f: H.give_cursor(w['hwnd'], f)  # it came up while another program was in front: then the cursor is not in the line for the name, where it belongs
    end = time.time() + secs; young = w['id'] not in TOOK and time.time() - load(FIRST, {}).get('ids', {}).get(w['id'], 0) < 6; was = None; since = time.time()
    while True:
        if L.several() and not H.is_front(w['hwnd']): H.front(w['hwnd'])  # another part has worked meanwhile
        g = H.focus().focus; ok = g and H.pid(g)[0] == H.pid(w['hwnd'])[0] and H.ask(g, 0, ms=300) is not None; n = None; moved = time.time() - H.LAST[0] < .4 and not H.still()  # unless it is proven that the last key has moved nothing: a key that closes something hands the cursor on a moment later
        alien = ok and H.root(g) != w['hwnd'] and (o_ := CLAIMED.get(f'w-{H.root(g)}')) is not None and o_ is not L.me()  # the window in which another part of the work is writing
        if alien and time.time() > end: raise Fail(f'nothing was typed: the cursor is in "{H.title(H.root(g))[:50]}", where somebody else is at work, and not in "{w["title"][:50]}"', 'NOT_IN_FRONT')
        if ok and H.root(g) != w['hwnd'] and time.time() < (end if alien else end - 1): was = g; nap(.03); continue  # still in another window of the program: a dialog has come up, but the cursor is in the document behind it
        if ok and (not young and not moved or g == was):  # in a window that just came up the cursor is still on its way
            n = E.focused()
            if not young or n and n['role'] in ('textfield', 'searchfield', 'textarea', 'document', 'cell', 'combobox') or time.time() - since > .35: return g, n  # some programs never say that it is a field: then it only has to stay where it is
        if time.time() > end: return g if ok else None, n
        since = since if g == was else time.time(); was = g; lend(time.sleep, .04)
TOOK = set()  # windows that have taken a text already: there the cursor is not on its way any more
LAST_KEY = [0, '', None]  # when, which one, and what the text field with the cursor held before it
def held(at, secs=.5):  # what the cell in this row and column holds, once the program has taken what was typed into it: for a moment it tells nothing. Asked of the cell with the cursor, because the one that was left may answer no more
    end = time.time() + secs
    while True:
        n = E.focused(); v = E.cell(n['ref_id'], at) if n and n['role'] == 'cell' and n.get('ref_id') else None
        if v is not None or time.time() > end: return v
        time.sleep(.012)
PENDING = []  # a cell that was typed into and not left yet: whether it took the text can only be seen afterwards
WORD = ['', (0, 0, 0, 0), 0]  # the last word that was clicked on a picture, where it stood, and when
PLACE = [None]  # what that spot looked like before the click
def nothing_in(im, box):  # is this part of a picture empty, but for a cursor?
    import numpy as np
    l, t, r, u = (int(v) for v in box); g = np.asarray(im.convert('L').crop((max(0, l - 24), max(0, t - 4), min(im.width, r + 24), min(im.height, u + 4)))).astype(np.int16); c = np.nonzero((np.abs(g - np.median(g)) > 40).any(0))[0] if g.size else (); return len(c) < 8 or c[-1] - c[0] < 8
def taken_up(w):  # "Click to add title" was clicked: as long as it still stands there, the program has not opened that place for writing, and what is typed now is lost
    name, box, when = WORD; was = PLACE[0]; PLACE[0] = None
    if not was or time.time() - when > 3 or not PROMPT.search(name): return
    end = time.time() + 2.5; b = tuple(int(v) for v in box)
    while time.time() < end:
        try: now_ = look(w).crop(b)
        except Fail: return
        if seen_change(was, now_): break
        time.sleep(.03)
    while not WORK.still(w) and time.time() < end: time.sleep(.013)
PROMPT = re.compile(r'^\W*(click|tap|type|enter|write|search|add|insert|your|message|ask|klick|tippen|cliquez|tapez|haga clic|escrib|clique|digite|fare clic|нажмите|введите)|单击|点击|點擊|输入|輸入|键入|添加|搜索|クリック|入力|클릭|입력', re.I)  # what stands in a field as long as it is empty
def written_new(was, now, text, near_=None, w=None):  # can the text be read in what has changed between two pictures of a window? One word of it is enough: long lines are cut, and the reader makes mistakes. NEAR_: the place that was clicked for it. Seen anywhere else it went into another field. W: the window, whose controls may tell it sooner than the picture does
    from PIL import ImageChops
    if was.size != now.size: return True
    b = ImageChops.difference(was, now).getbbox()
    if not b: return False
    l, o = max(0, b[0] - 40), max(0, b[1] - 16); t = plain(text)[:160]; u = same_words(t); q = [u[i:i + 2] for i in range(0, min(len(u), 12), 2)] if re.search(f'[{EAST}]', t) else [x.casefold() for x in re.findall(r'\w+', t) if len(x) > 3][:8] or [u[:6]]
    there_ = lambda x, y, r, u: not near_ or abs((y + u) / 2 - (near_[1] + near_[3]) / 2) < 2.2 * (near_[3] - near_[1]) + 40 and x < near_[2] + 250 and r > near_[0] - 250
    def seen_(): return any(any(k in same_words(x['name']) for k in q) and there_(x['box'][0] + l, x['box'][1] + o, x['box'][2] + l, x['box'][3] + o) for x in words(now.crop((l, o, min(now.width, b[2] + 40), min(now.height, b[3] + 16))), t) if not x.get('part'))
    def told_():  # all of it, in a control that lies where the picture has changed
        for c in tree(w):
            v = c.get('bounds') or {}; x, y = v.get('x', 0) - w['bounds']['x'], v.get('y', 0) - w['bounds']['y']; r, u = x + v.get('width', 0), y + v.get('height', 0)
            if x < b[2] and r > b[0] and y < b[3] and u > b[1] and all(k in same_words(f"{c.get('name') or ''} {c.get('value') or ''}") for k in q) and there_(x, y, r, u): return True
    return bool(sooner(seen_, told_) if w else seen_())
def swapped(a, b, t):  # is B what A was, with one stretch of it replaced by T? That is what typing over a selection does
    i = b.find(t)
    while i >= 0:
        if a.startswith(b[:i]) and a.endswith(b[i + len(t):]) and i + len(b) - i - len(t) <= len(a): return True
        i = b.find(t, i + 1)
    return False
SORRY = re.compile(r'^(ok|okay|close|help|schließen|fermer|cerrar|chiudi|fechar|确定|關閉|关闭|知道了|閉じる|확인|닫기)$')
def sorry(w, had):  # a box of this program that is not in HAD and offers nothing but to agree. Right after a paste it means that somebody else held the clipboard in that moment. It is closed, and what it said comes back
    for v in windows():
        if v['id'] in had or v['pid'] != w['pid'] or v['hwnd'] == w['hwnd']: continue
        try: c = tree(v)
        except Fail: continue
        names = {clean(x['name']) for x in c if x['role'] in ('button', 'link', 'checkbox', 'radiobutton', 'combobox', 'textfield') and x.get('name')}
        if not names or not all(map(SORRY.match, names)): continue
        says = ' '.join(dict.fromkeys(str(x['name']) for x in c if x['role'] in ('statictext', 'text') and x.get('name'))) or v['title']; H.press(v['hwnd'], 'escape', True); end = time.time() + .8
        while H.U.IsWindow(v['hwnd']) and H.U.IsWindowVisible(v['hwnd']) and time.time() < end: time.sleep(.015)
        return says
def nowhere(h):  # why a text did not come in: something else may have come up in front of its place
    v = next((v for v in windows() if v['is_focused']), None)
    return f'nothing arrived: "{v["title"][:60] or short(v)}" has come up in front' if v and H.root(v['hwnd']) != H.root(h) else 'nothing arrived: this is not a place to type'
HIDDEN = {}  # {agent: what has gone into a field that hides its signs}: it is written into no file
def hides(n, text): 'secure' in (n.get('states') or []) and text and HIDDEN.setdefault(L.me().agent, set()).add(str(text))
def unsaid(t): h = HIDDEN.get(L.me().agent); return ['***' if str(x) in h else x for x in t] if h else list(t)
def on_page(w, tab, over=False):  # the cursor is on a tab: the field a person would click into next, the only one on its page or the only large one there
    all_ = [x for x in tree(w) if (x.get('bounds') or {}).get('width')]; b = tab.get('bounds') or {}
    if not b: return None
    holds = lambda o: o['x'] <= b['x'] + 2 and o['y'] <= b['y'] + 2 and o['x'] + o['width'] >= b['x'] + b['width'] - 2 and o['y'] + o['height'] >= b['y'] + b['height'] - 2
    row = min((x['bounds'] for x in all_ if x['role'] == 'tablist' and holds(x['bounds'])), key=lambda o: o['width'], default=b)
    c = [x for x in all_ if x['role'] in ('textfield', 'textarea') and x.get('ref_id') and not {'readonly', 'disabled', 'offscreen'} & set(x.get('states') or []) and (q := x['bounds'])['y'] > b['y'] and q['x'] < row['x'] + row['width'] and q['x'] + q['width'] > row['x']]
    big = [x for x in c if x['bounds']['height'] > 60 * unit(w)]; f = (big if len(c) > 1 else c)[0] if len(c) == 1 or len(big) == 1 else None
    return f if f and (over or not str(E.text_of(f['ref_id']) or '').strip()) else None  # one that holds something is named by whoever means it
ENDING = re.compile(r'[^./]\.(?=\w*[^\W\d])\w{1,5}$')
def takes_place(w, n, had, text):  # is this the name of a file, meant to stand there instead of the one that does? Of that one only the part before the ending is marked, or nothing any more: typed as it is, list.txt became /home/new.txt.txt
    if WIN or not n.get('ref_id') or n.get('role') not in ('textfield', 'searchfield', 'combobox') or time.time() - LAST_KEY[0] < 6 and LAST_KEY[1] in ('end', 'home', 'left', 'right', 'ctrl+end', 'ctrl+home'): return False
    return bool(w.get('cls') == '#32770' and re.match('~?/.', text) and re.search(r'\w$', had) or ENDING.search(text) and ENDING.search(had) and E.marked(n['ref_id']) == (0, had.rindex('.')))
def rows_in(t, text):  # how often these lines stand in T, one below the other and whatever number or sign a list has put before them. Only the last ones: a long text has pushed its beginning out of sight
    b, q = ([plain(l) for l in x.strip('\n').split('\n')] for x in (t, text)); q = q[-6:]; return sum(all(l in b[i + j] if j == len(q) - 1 else b[i + j].endswith(l) for j, l in enumerate(q)) for i in range(len(b) - len(q) + 1))
def only_typed(h, n, text):  # a table for sums goes on writing by itself, from the cells above: Eastwood stands there when East was typed, the end of it marked, and tab or return would take it. Delete takes away what nobody has typed. N: the cell that had the cursor before. In a list of files, where letters look for a name, it would delete one
    if re.match(r'[=+\-@\d]', text) or not (H.cls(H.focus().focus or h).lower().startswith('excel') or n.get('role') == 'cell' and re.fullmatch(r'"?[A-Z]{1,3}\d+"?', n.get('name') or '')): return
    H.press(h, 'delete')
def in_field(g, n):  # the text is for the field N, when one was named, and the cursor is in G
    if n and strays(g, n): raise Fail(f'nothing was typed: the field "{n.get("name")}" does not keep the cursor, it has gone to {g["role"]} "{(g.get("name") or "")[:50]}"', 'ASTRAY')
def put_text(w, text, again=False, over=False, meant=None):  # Windows: puts text where the cursor is, by the surest way that this kind of field knows, and looks whether it arrived. MEANT: the field that was named for it
    g, n = cursor(w); end = time.time() + 1; list_ = WIN and w.get('cls') in ('CabinetWClass', 'Progman', 'WorkerW')  # the File Explorer and the desktop
    beside = lambda: list_ and n and n['role'] in (*ROWS, 'tab', 'listbox', 'list', 'window', 'pane')
    while (MAC and (n and n['role'] not in FIELDS or not n and short(w) == 'finder') and time.time() - LAST_KEY[0] < 1.5 or beside() and time.time() - H.LAST[0] < 1.5) and time.time() < end: nap(.03); g, n = cursor(w)  # the field that this key or click has called for, as for the name of a new folder, is still on its way
    if beside(): raise Fail(f'nothing was typed: the cursor is in no field, it is on "{(n.get("name") or "")[:60]}". There letters only choose another file. A file gets a new name so: click it, key f2, type', 'NO_FIELD')
    in_field(n, meant)
    c = H.cls(g).lower() if g else ''; n = n or {}; hides(n, text); had = str(n.get('value') or ''); can = 'SetValue' in (n.get('available_actions') or []) and 'readonly' not in (n.get('states') or [])
    if n.get('role') in ('tab', 'tablist') and not again and (f := on_page(w, n, over)): own_press('click', w, f, {}); return put_text(w, text, True, over, meant)
    if g and H.insert(g, text): return 'ok'
    if not WIN and n.get('role') in ('button', 'menubutton', 'switch', None) and not again and not over and (f := sheet(w)): into(w, f); return put_text(w, text, True)  # left there by the step before: the document is what is meant
    if n.get('role') in ('button', 'checkbox', 'radiobutton', 'switch', 'menubutton', 'link', 'slider', 'menuitem') or n.get('role') == 'combobox' and not can: raise Fail(f'nothing was typed: the cursor is on the {n["role"]} "{(n.get("name") or "")[:50]}", where letters press things. Name the field: pc type APP TEXT FIELD')
    if n.get('role') == 'cell' or c.startswith('excel'):  # a cell is always typed into: a value that is set from outside shows, but is gone with the next key
        at = E.cell(n['ref_id'], 'where') if n.get('role') == 'cell' and n.get('ref_id') else None; H.signs(H.front(w['hwnd']), text)
        only_typed(w['hwnd'], n, text)
        PENDING[:] = [at, n.get('name'), text] if at else []; return 'ok (as keys)'
    if not over and takes_place(w, n, had, text): H.press(H.front(w['hwnd']), 'ctrl+a'); over = True
    taken_up(w); unseen = bool(n.get('bounds')) and n['role'] in FIELDS and (n['bounds']['width'] < 12 or n['bounds']['height'] < 6)  # editors that draw their text themselves (VS Code, windows for SQL, many pages) take the keys in a field nobody sees. What that one holds says nothing
    page = '\n' in text.strip() and not unseen and n.get('ref_id') and hasattr(E, 'page_of') and E.page_of(n['ref_id'])  # each line there is a control of its own, and this text makes several. Pasted they become that, set from outside one line with breaks in it. What stands around it is read afterwards: the line itself holds only the first, and all would be put in twice
    if page: n = {**n, 'ref_id': page}; can = False
    if can and not unseen and 'secure' not in (n.get('states') or []) and not had.strip() and n['role'] in ('textfield', 'searchfield', 'combobox'):  # an empty field
        try:
            E.act(n['ref_id'], 'set', text); end = time.time() + .5; now = ''
            while time.time() < end:  # some take it a moment later: whoever types again at once has it there twice
                now = plain(E.text_of(n['ref_id']))
                if now == plain(text): return 'ok'
                time.sleep(.02)
            if now: H.press(H.front(w['hwnd']), 'ctrl+a'); over = True  # it holds something else now: what is typed goes over that
        except Fail as e:
            if e.sent: H.press(H.front(w['hwnd']), 'ctrl+a'); over = True
    old = E.text_of(n['ref_id']) if n.get('ref_id') and not unseen else None; at_end = time.time() - LAST_KEY[0] < 3 and LAST_KEY[1] == 'ctrl+end'; over = over or time.time() - LAST_KEY[0] < 6 and LAST_KEY[1] in ('ctrl+a', 'cmd+a')
    def there():
        if old is None or (now := E.text_of(n['ref_id'])) is None: return False
        if page and rows_in(now, text) > rows_in(old, text): return True
        a, b, c_ = plain(old), plain(now), plain(text)
        return b.count(c_) > a.count(c_) or over and bool(same_words(c_)) and same_words(b) == same_words(c_) or b != a and swapped(a, b, c_)
    try: was_ = look(w) if old is None and len(same_words(text)) > 2 else None  # it tells nothing of its text: then what can be seen has to do
    except Fail: was_ = None
    dots = lambda: len(str(H.S.got(n['ref_id'].element, 'AXValue') or '')) if MAC and 'secure' in (n.get('states') or []) and hasattr(n.get('ref_id'), 'element') else 0; dots_ = dots()  # on a Mac a password tells how long it is
    if meant: in_field(E.focused(), meant)  # what comes now goes where the cursor is
    word = c.startswith('_wwg'); many = '\n' in text.strip(); its_ = known(key_of(w)).get('types') if old is None and not word else None  # how a program that takes no signs wants its text
    if (many or len(text) > (50 if word else 300) or getattr(H, 'corrects', bool)()) and H.paste(w['hwnd'], text, there if old is not None else None, same=lambda: len(old) < 199000 and E.text_of(n['ref_id']) == old, refused=lambda had={v['id'] for v in windows()}: sorry(w, had)): how = 'ok (pasted; the clipboard is as it was)'  # Word takes a sign in 5 thousandths of a second, and any text at once. And a line break typed into a message would send it
    elif many and not word: raise Fail('the clipboard cannot be used right now, so nothing was typed: a line break typed here could send the text line by line. Try again, or type the lines one by one')
    elif word: H.chars(g, text); how = 'ok'
    elif its_ == 'keys' and H.struck(w['hwnd'], text): how = 'ok (as keys)'
    elif its_ == 'paste' and H.paste(w['hwnd'], text): how = 'ok (pasted; the clipboard is as it was)'
    else: H.signs(H.front(w['hwnd']), text, .012 if c.startswith(H.SLOW) else 0); how = 'ok (as keys)'
    end = time.time() + 1.2 if not WIN and w.get('cls') == '#32770' and re.match('~?/.', text) and n.get('role') not in ('textfield', 'searchfield', 'combobox', 'textarea', 'document') else 0
    while time.time() < end:  # typed into a list of files, whose window unfolds a field for the path: there it has to stand, and not in the entry that had the cursor
        if (m := E.focused() or {}).get('ref_id') and m['role'] in ('textfield', 'searchfield', 'combobox') and plain(E.text_of(m['ref_id']) or '') == plain(text): TOOK.add(w['id']); return how
        time.sleep(.03)
    if old is None and was_ is not None:
        end = time.time() + 1.5; moved = False; name, box, when = WORD; asked = bool(name and time.time() - when < 8 and PROMPT.search(name))  # the last click went on a prompt such as "Click to add title"
        while time.time() < end:
            time.sleep(.05)
            try:
                im = look(w); moved = moved or seen_change(was_, im) or dots() != dots_
                if moved and ('secure' in (n.get('states') or []) or written_new(was_, im, text, box if asked else None, w)): WORD[2] = 0; PROVEN[:] = (w['hwnd'], g), time.time(); TOOK.add(w['id']); return how  # what is typed after this may stand further down
            except Fail: return how
        if not moved and not many and not asked and its_ is None and draws_itself(w):  # nothing at all has happened: it may look at the keyboard itself (Blender, many a game), or take only what is pasted. What works is remembered
            for way in ('paste', 'keys'):  # pasted it comes as it is; with keys a capital may get lost when the program is slow
                was_ = look(w); end = time.time() + 1.2
                if not (H.struck(w['hwnd'], text) if way == 'keys' else H.paste(w['hwnd'], text)): continue
                while time.time() < end:
                    time.sleep(.05); im = look(w); moved = moved or seen_change(was_, im)
                    if moved and written_new(was_, im, text, None, w): break
                if moved: k_ = key_of(w); q_ = known(k_); q_['types'] = way; store(KNOW / f'{k_}.json', q_); TOOK.add(w['id']); return ('ok (as keys)' if way == 'keys' else 'ok (pasted; the clipboard is as it was)') + ', the only way this program takes text'
        lost = moved and asked and nothing_in(look(w), box)  # the prompt has gone, the place is open, and there is nothing in it: the first letters came while it was still opening
        if lost and not again: return put_text(w, text, True, over, meant)
        if not moved or lost or asked and any(same_words(name) in same_words(x['name']) for x in reads(w, name)): raise Fail('nothing arrived: ' + (f'the place of "{name}" is still empty' if lost else f'"{name}" still stands there' if moved else 'nothing has changed in the window') + '. Click the place to write in first', 'NO_EFFECT')
        return how + ', but the text cannot be read in the window: look whether it arrived'
    if old is None or not plain(text): return how
    if len(old) > 199000: return how + ', in a very long text: whether it arrived was not checked'
    end = time.time() + 1.5; size = -1; since = 0; q = same_words(text); more = lambda x: q and same_words(x).count(q) > same_words(old).count(q)
    while not there() and time.time() < end:
        time.sleep(.03); x = E.text_of(n['ref_id']) or ''; m = len(x)
        if m != size: size, since, end = m, time.time(), max(end, time.time() + 1)  # it is still coming in
        elif time.time() - since > .25 and more(x): break  # all of it is there, with a capital or a quote of the program's own making
    if there(): TOOK.add(w['id']); return how
    now = plain(E.text_of(n['ref_id']))
    if same_words(text) and same_words(now).count(same_words(text)) > same_words(old).count(same_words(text)): i = max(0, len(now) - len(plain(text)) - 12); return how + (f', it made that "{now[i:][:160]}"' if len(now) < 4000 else ', with changes of its own to capitals or signs')
    if not again and now != plain(old):  # it went in wrong, because the program was still busy: taken back, and done once more
        for i in range(1, 5):
            H.press(H.front(w['hwnd']), 'ctrl+z'); H.settle(.05, .5)
            if plain(E.text_of(n['ref_id'])) == plain(old): time.sleep(.15); H.press(w['hwnd'], 'ctrl+end') if plain(old) and at_end else H.press(w['hwnd'], 'ctrl+a') if over else None; return put_text(w, text, True, over, meant)
        for _ in range(i): H.press(w['hwnd'], 'ctrl+y')
    if now == plain(old) and len(same_words(text)) > 2:
        try: at_ = pick_word(reads(w, text), text) or NAT and pick_word(again_read(w, text), text)
        except Fail: at_ = None
        b_, o_ = n.get('bounds') or {}, w['bounds']; x_, y_ = b_.get('x', 0) - o_['x'], b_.get('y', 0) - o_['y']
        if at_ and (unseen or not b_.get('width') or at_['box'][0] < x_ + b_['width'] and at_['box'][2] > x_ and at_['box'][1] < y_ + b_['height'] and at_['box'][3] > y_): return how + ' (it can be read in the window)'  # there, and not in the list that hangs open below it
    if over and (again or now == plain(old)) and len(text) < 2000 and '\n' not in text and (lent := H.Lent()).put(text):  # a field that makes something else of every sign as it comes, such as a number with its unit: all of them at once
        try: H.press(H.front(w['hwnd']), 'ctrl+a'); H.press(w['hwnd'], 'ctrl+v'); H.settle(.08, .8); now = plain(E.text_of(n['ref_id']))
        finally: lent.back()
        if plain(text) in now or same_number(now, text): return how + ' (pasted; the clipboard is as it was)'
    raise Fail(nowhere(w['hwnd']) if now == plain(old) else f'typed, but it did not arrive as it was. Near the end it now reads "...{now[-min(len(text) + 20, 160):]}"', sent=now != plain(old))
def untold(n): return hasattr(E, 'untold') and bool(n.get('ref_id')) and E.untold(n['ref_id'])  # does nobody tell whether it is on?
def switched(app, on, name, secs):  # a box to tick or a switch, set to on or off, whatever it was before. None: there is none of that name
    kinds = ('checkbox', 'switch', 'radiobutton'); is_on = lambda n: bool({'checked', 'pressed', 'selected'} & set(n.get('states') or [])); name, nth = numbered_name(app, name); LED[:] = ['', '', None, None]; n = None
    if NAT and not WIN and not exact(v := window(app), name, kinds) and ((x := map_of(key_of(v)).get('items', {}).get(clean(name))) and x[2] and x[1] in (*kinds, 'menuitem') or hasattr(E, 'behind') and behind_button(v, clean(name))): w, n = locate(app, name, min(secs, 1.5), (*kinds, 'menuitem'))  # a line of a menu that is ticked. The map is asked first: a search opens one thing after the other, and leaves something open
    if not n: w, n = locate(app, name, min(secs, 1.5), kinds, menus=False)
    if not n: return None
    if n['role'] == 'menuitem':
        if is_on(n) == on: all_shut(w); fold_back(w); return f'ok, it was already {"on" if on else "off"} (found by {LED[0]})'
        permit(w, n.get('name'), name); own_press('click', w, n, {}); H.settle(.03, .3); fold_back(w); return f'ok, it is {"on" if on else "off"} now (found by {LED[0]})'
    n = one_of(app, w, n, name, nth)
    says = '' if clean(n.get('name')) == clean(name) else f' (it says "{" ".join(str(n.get("name")).split())}")'
    if untold(n): LED[2] and fold_back(w); raise Fail(f'"{n.get("name")}" in that menu does not tell whether it is on. A click turns it over: click it, and look {short(w)} shows what came of it', 'OFF')
    if is_on(n) == on: return f'ok, it was already {"on" if on else "off"}{says}'
    permit(w, n.get('name'), name); own_press('click', w, n, {}); end = time.time() + 1.5
    while time.time() < end:
        H.settle(.03, .3); m = next((c for c in tree(w) if c['role'] == n['role'] and clean(c.get('name')) == clean(n.get('name')) and abs(c['bounds']['y'] - n['bounds']['y']) < 9 and abs(c['bounds']['x'] - n['bounds']['x']) < 40), None)
        if m and is_on(m) == on: return f'ok, it is {"on" if on else "off"} now{says}'
    raise Fail(f'"{n.get("name")}" stays {"off" if on else "on"}', sent=True)
def fill_(w, n, text, app, field, nth=0):  # the program may still be at work with the step before, and put back what stood in the field: then it is filled once more
    hides(n, text); CONFIRMED.clear()
    try: return fill(w, n, text)
    except Fail as e:
        if e.sent or not str(e).startswith('nothing arrived') or 'has come up' in str(e): raise
        H.settle(.15, 1.5)
        try: E.where(n['ref_id'])
        except Fail:
            v, m = locate(app, field, 1, FIELDS, menus=False)
            if not m or m['role'] != n['role']: raise e from None
            w, n = v, one_of(app, v, m, field, nth)
        return fill(w, n, text)
DATED = re.compile(r'(?:(\d{4})-(\d{1,2})(?:-(\d{1,2}))?)?(?:[ T]?(\d{1,2}):(\d{2})(?::(\d{2}))?)?$')  # 2027-03-14, 14:35, or both; 2027-03 for a month
def dated(app, text, field):  # a field for a date or a time: it has a part for each number, in an order that depends on the country. None: that is no such field
    w = window(app); t = tree(w); m = DATED.match(text); y, mo, d, hh, mi, ss = (int(v) if v else None for v in m.groups()); below = lambda i: next((t[i + 1:j] for j in range(i + 1, min(len(t), i + 40)) if t[j]['depth'] <= t[i]['depth']), t[i + 1:i + 40])
    n = pick([c for i, c in enumerate(t) if c['bounds']['width'] and ('datetimepick' in str(c.get('cls')).lower() or c.get('ref_id') and c['role'] in ('textfield', 'group') and ('SetValue' in c['available_actions'] or c['role'] == 'group' and sum(q['role'] in ('incrementor', 'spinbutton') and q['depth'] == c['depth'] + 1 for q in below(i)) > 1))], field)  # in Firefox the box round the parts takes nothing itself: that it holds them tells what it is
    if not n and (l := pick([c for c in t if c['role'] == 'statictext' and c['bounds']['width']], field)):  # the words in front of it belong to nobody
        near_ = [c for c in t if 'datetimepick' in str(c.get('cls')).lower() and c['bounds']['x'] >= l['bounds']['x'] and abs(c['bounds']['y'] - l['bounds']['y']) < 60]; n = min(near_, key=lambda c: abs(c['bounds']['y'] - l['bounds']['y']) * 3 + c['bounds']['x'] - l['bounds']['x'], default=None)
    if not n: return None
    b = n['bounds']
    if 'datetimepick' not in str(n.get('cls')).lower():  # a page: it takes the date as it is written here, if it has the parts of one
        if sum(c['role'] in ('incrementor', 'spinbutton') for c in E.inside(n['ref_id'], most=12)) < 2: return None
        half = lambda c: c['role'] == 'textfield' or c.get('most') == 2  # before noon or after it. In Firefox that part takes text
        val = lambda c: str(E.text_of(c['ref_id']) or c.get('value') or next((q['name'] for q in E.inside(c['ref_id'], most=4) if q['role'] == 'statictext' and q.get('name')), ''))  # Firefox on Windows writes it into the part instead of saying it
        def into(c):  # a page moves its cursor a moment after it was asked to, and keys that come sooner land in the part before
            E.act(c['ref_id'], 'focus'); end = time.time() + .6
            while time.time() < end and 'focused' not in ((E.now(c['ref_id']) or {}).get('states') or ['focused']): time.sleep(.01)
            H.settle(.016, .2)
        lies = lambda c: (c['role'] in ('incrementor', 'spinbutton') or c['role'] == 'textfield' and c['bounds']['width'] < .6 * b['width']) and b['x'] <= c['bounds']['x'] < b['x'] + b['width'] and b['y'] - 2 <= c['bounds']['y'] < b['y'] + b['height']; kids = [c for c in E.tree(w['hwnd'], full=True) if c.get('ref_id') and lies(c)]; left_ = [y, mo, d, hh, mi, ss]; todo = []
        for c in kids:  # Firefox does not say what the largest number is, but the key End goes there
            if c.get('most') or half(c): continue
            if len(was := val(c)) > 3: c['most'] = 9999; continue  # 0001, yyyy: a year always has four signs there, and does not know that key
            into(c); H.press(w['hwnd'], 'end'); end = time.time() + .5
            while time.time() < end and not (was != (now := val(c)) and now.isdigit()): time.sleep(.015)
            c['most'] = int(now) if str(now).isdigit() else 0
        for c in kids:  # what each part is, its largest number tells
            m_ = c.get('most') or 0; i = 6 if half(c) else 0 if m_ > 1000 else 1 if m_ == 12 and left_[1] is not None else 2 if 27 < m_ < 32 else 3 if m_ in (11, 12, 23, 24) else 4 if m_ == 59 and left_[4] is not None else 5 if m_ == 59 else 7
            if i == 7: raise Fail(f'"{field}" has a part that says nothing of itself: "{c.get("name")}". Type each part by its name')
            if i == 6: todo.append((c, 2 if (hh or 0) > 11 else 1)); continue  # before noon or after it
            v = left_[i]
            if v is not None: left_[i] = None; todo.append((c, (v % 12 or 12) if i == 3 and m_ == 12 else v % 12 if i == 3 and m_ == 11 else v))
        H.front(w['hwnd'])
        for c, v in todo: into(c); H.signs(H.front(w['hwnd']), ('p' if v == 2 else 'a') if half(c) else f'{v:02d}')
        H.settle(.03, .4); now_ = [val(c) for c in E.tree(w['hwnd'], full=True) if c.get('ref_id') and lies(c)]; num = lambda v: int(float(v)) if re.fullmatch(r'\d+(\.\d+)?', v) else None
        if len(now_) != len(kids) or any(not now_[kids.index(c)] or not half(c) and num(now_[kids.index(c)]) not in (v, None) or half(c) and now_[kids.index(c)].upper() == ('AM' if v == 2 else 'PM') for c, v in todo): raise Fail(f'"{field}" did not take {text}: it shows {now_}', sent=True)
        return 'ok'
    if y and not d: return None
    H.front(w['hwnd']); k = H.child(int(b['x'] + b['width'] / 3), int(b['y'] + b['height'] / 2)); shown_ = lambda: H.says(k); was = shown_(); nums = re.findall(r'\d+|[^\W\d_]+', was); import calendar
    names = {clean(x): i % 13 for q in (calendar.month_name, calendar.month_abbr) for i, x in enumerate(q) if x}; date_ = [x for x in nums if x.isdigit() or clean(x) in names or len(x) > 2]; first = lambda: re.match(r'\s*[^\W\d_]{3,}[, ]', was) and clean(nums[0]) not in names
    order = []; ds = [x for x in nums if x.isdigit() or clean(x) in names]
    if y and len([x for x in ds]) >= 3:  # which number is what: the year has four signs or is the one that cannot be a day
        a = ds[:3]; i = next((i for i, x in enumerate(a) if len(x) == 4 and x.isdigit()), 2); j = next((q for q, x in enumerate(a) if not x.isdigit()), None); rest_ = [q for q in range(3) if q != i]
        if j is None: big = [q for q in rest_ if int(a[q]) > 12]; fmt = H.C.create_unicode_buffer(90); H.K.GetLocaleInfoW(0x400, 0x1F, fmt, 90); fmt = re.sub(r"'[^']*'|d{3,}", '', fmt.value); j = next((q for q in rest_ if q not in big), 0) if big else rest_[0] if i == 0 or fmt.find('M') < fmt.find('d') else rest_[1]  # the short date as Windows writes it for this person, without the name of the day. Python itself always answers as in the United States
        order = [y if q == i else mo if q == j else d for q in range(3)]
    order += [v for v in (hh, mi, ss if len(ds) - len(order) > 2 else None) if v is not None]
    if not order: return None
    b_ = H.C.create_unicode_buffer(40); half = [H.K.GetLocaleInfoW(0x400, k_, b_, 40) and b_.value or '?' * 9 for k_ in (0x28, 0x29)]  # AM and PM, as they are called here
    kinds = ''.join('h' if x in half else 'n' if x.isdigit() or clean(x) in names else 'w' if not q and first() else '' for q, x in enumerate(re.findall('|'.join(map(re.escape, half)) + r'|\d+|[^\W\d_]+', was))); at_ = [q for q, x in enumerate(kinds) if x == 'n']  # its parts in their order: numbers, the half of the day, and the name of the day in front, which takes no numbers
    twelve = hh is not None and 'h' in kinds; a_date = len(ds) > 3 or any(len(x) > 2 for x in ds)
    if a_date and not y or y and not a_date and ':' in was or len(order) > len(ds): raise Fail(f'"{field}" shows {was!r}: give just what stands there, as 2027-03-14, 14:35 or 2027-03-14 14:35')
    if twelve: order[3 if len(order) > 3 else 0] = hh % 12 or 12  # 14 stands there as 2, and a number that is typed keeps the half of the day
    def go(k): H.click(w['hwnd'], int(b['x'] + 6), int(b['y'] + b['height'] / 2)); H.settle(.02, .3); [H.press(w['hwnd'], 'right') for _ in range(k)]
    for _ in range(2):  # a day that the month shown there does not have is refused, and with the half of the day the hour may change: then once more
        go(at_[0])
        for q, v in enumerate(order): [H.press(w['hwnd'], 'right') for _ in range(at_[q] - at_[q - 1] if q else 0)]; H.signs(H.front(w['hwnd']), f'{v:02d}'); H.settle(.02, .3)
        H.press(w['hwnd'], 'right'); H.settle(.03, .4)
        if twelve and half[hh > 11] not in shown_(): go(kinds.index('h')); [H.press(w['hwnd'], q) for q in ('up', 'right')]; H.settle(.03, .4)
        now_ = [int(x) if x.isdigit() else names[clean(x)] for x in re.findall(r'\d+|[^\W\d_]+', shown_()) if x.isdigit() or clean(x) in names]
        if [v % 100 for v in now_[:len(order)]] == [v % 100 for v in order] and (not twelve or half[hh > 11] in shown_()): return 'ok (as keys)'
    raise Fail(f'"{field}" shows {shown_()!r} now, not {text}', sent=True)
def by_sight(app, text, field, nth=0, at=None):  # AT: where these words stand in the window, when that is known
    """Fills a field of a program that does not say what it has, because it draws everything itself or is too busy: the words beside the field are read from the picture, and the field is where the pointer turns into the upright bar, to the right of them or below."""
    import numpy as np
    w = window(app); same_ = lambda a: clean(str(a)).rstrip(' :*'); H.front(w['hwnd']); f = same_(field); z = same_words(f)
    def named(seen): b = [x for x in seen if x.get('box')]; return [x for x in b if same_(x['name']) == f] or [x for x in b if not x.get('part') and one_slip(f, x['name']) and (likened(x['name']) == likened(f) or misread(z, same_words(x['name'])))] or [x for x in b if not x.get('part') and same_words(x['name']).startswith(z) and len(z) > 3][:1]
    q = named(reads(w, field)) or named(again_read(w, field)); far_ = lambda x, p: abs(x['at'][0] - p[0]) + abs(x['at'][1] - p[1])
    q = [x for i, x in enumerate(q) if not any(far_(x, y['at']) < 6 for y in q[:i])]  # a word that is a piece of its line as well was read twice, in the same place
    if at: q = sorted(q, key=lambda x: far_(x, at))[:1]
    if not q: raise Fail(f'no field called "{field}" in {app}, and it does not stand on the picture either. To type where the cursor is, leave the name away', 'NOT_THERE')
    if len(q) > 1 and not nth: raise Fail(f'"{field}" stands there {len(q)} times: ' + ', '.join(f'"{field}#{i}" at {x["at"][0]},{x["at"][1]}' for i, x in enumerate(q, 1)) + '. Say which one')
    x0, y0, x1, y1 = (int(v) for v in q[max(nth, 1) - 1]['box']); im = np.asarray(look(w)).astype(np.int16).max(2); H_, W_ = im.shape; u = unit(w); mid = (y0 + y1) // 2
    def edge(line, least): d = np.abs(np.diff(line.astype(np.int16), axis=1)).min(0); k = np.nonzero(d > 12)[0]; return int(k[0]) if len(k) and k[0] < least else None  # an upright line as long as the letters are high
    r = edge(im[max(0, mid - int(5 * u)):mid + int(5 * u), x1 + int(3 * u):], int(260 * u)); d = edge(im[y1 + int(2 * u):y1 + int(60 * u), x0 + int(6 * u):x0 + int(40 * u)].T, int(50 * u))
    right = (x1 + int(3 * u) + r + int(14 * u), mid) if r is not None else None; below = (x0 + int(20 * u), y1 + int(2 * u) + d + int(12 * u)) if d is not None else None; at_ = None
    b = w['bounds']
    for p in dict.fromkeys(x for x in (right, below, (x1 + int(40 * u), mid), (x0 + int(20 * u), y1 + int(16 * u))) if x and 0 < x[0] < W_ - 4 and 0 < x[1] < H_ - 4):
        H.go(w['hwnd'], int(b['x'] + p[0] * b['width'] / W_), int(b['y'] + p[1] * b['height'] / H_)); time.sleep(.05)
        if H.beam(): at_ = p; break
    beam = bool(at_); at_ = at_ or right or below
    if not at_: raise Fail(f'no field is to be seen beside "{field}"', 'NOT_THERE')
    if not beam and (c := next((c for c in LOOKED_AT if c.get('name') and c['role'] in ('button', 'link', 'menuitem', 'tab', 'menubutton') and (o := c.get('bounds') or {}).get('width') and o['x'] <= b['x'] + at_[0] <= o['x'] + o['width'] and o['y'] <= b['y'] + at_[1] <= o['y'] + o['height']), None)): raise Fail(f'beside "{field}" there is no field, but the {c["role"]} "{c["name"][:50]}"', 'NOT_THERE')
    if not beam: beside(w, *at_)  # what is painted there may send something
    was = look(w); spot(w, *at_)
    if not beam:
        if got := drawn_list(w, was, text, .5): return f'ok, "{got}" was picked in the list that has unfolded (read on the picture)'
        raise Fail(f'beside "{field}" nothing is to be seen that takes a text or unfolds a list. Click the place itself, then type without the name' + in_the_way(w), sent=True)
    H.settle(.05, .4); g = E.focused(); was = look(w); whole = f'beside "{field}" lies a whole text, and this would replace all of it. Click the place itself, then type without the name'
    if g and g['role'] == 'textfield' and g.get('name') and clean(g['name']) == clean(field) and not g.get('value'): return typed(app, text) + ' (found by the words on the picture)'  # a sign that unfolds into a field to search in
    if g and (g['role'] == 'document' or '\n' in str(g.get('value') or '').strip()): raise Fail(whole, sent=True)
    H.press(w['hwnd'], 'ctrl+a'); H.settle(.03, .3); from PIL import ImageChops; c = ImageChops.difference(was, now_).getbbox() if (now_ := look(w)).size == was.size else None
    if c and c[3] - c[1] > 3 * (y1 - y0) + 8 * u: H.press(w['hwnd'], 'right'); raise Fail(whole, sent=True)
    H.press(w['hwnd'], 'ctrl+a'); H.settle(.02, .2); r = typed(app, text); return r + ' (found by the words on the picture)'
BROWSE = re.compile(r'^(browse|choose|select|change|durchsuchen|parcourir|examinar|sfoglia|\u6d4f\u89c8|\u9009\u62e9)\b.{0,14}$|^(\.\.\.|\u2026)$', re.I)
def through_browse(app, text, field):  # a field for a file that takes no typing: the button beside it opens the window where the place goes in
    w = same(app); t = labelled(tree(w), None); f = pick([c for c in t if c.get('name') and c['role'] in FIELDS and c['bounds']['width']], field)
    if not f: return None
    b = f['bounds']; mid = b['y'] + b['height'] / 2; near_ = [c for c in t if c['role'] in ('button', 'menubutton', 'splitbutton') and c.get('name') and BROWSE.match(clean(c['name']) or str(c['name']).strip()) and c['bounds']['width'] and abs(c['bounds']['y'] + c['bounds']['height'] / 2 - mid) < 14 and c['bounds']['x'] > b['x'] and 'disabled' not in (c.get('states') or [])]
    if not near_: return None
    had = {v['id'] for v in windows()}; own_press('click', w, min(near_, key=lambda c: c['bounds']['x']), {}); end = time.time() + 4; v = None
    while time.time() < end and not v: nap(.05, True); v = next((x for x in windows() if x['id'] not in had and x.get('cls') == '#32770' and (x['pid'] == w['pid'] or w['id'] in owners(x)) and not foreign(x) and H.file_line(x['hwnd'])), None)
    if not v: raise Fail(f'"{field}" takes no typing, and its button brought up no window for a file', sent=True)
    typed(v['id'], text); H.press(v['hwnd'], 'return'); end = time.time() + 4
    while time.time() < end and any(x['id'] == v['id'] for x in windows()): nap(.05, True)
    if any(x['id'] == v['id'] for x in windows()): raise Fail(f'the window "{v["title"][:50]}" that its button opened did not take "{text}"', sent=True)
    return f'ok, through its button "{near_[0]["name"]}"'
BROWSE_ = [False]  # a place of a file goes into the field at hand, which may be there only to show it
def typing(app, text, field=None, secs=3):
    if NAT and field and re.match(r'[A-Za-z]:[\\/]\S', text):  # a file goes into a field that may be there only to show it
        k_ = key_of(window(app))
        if clean(field) in known(k_).get('browse', []) and (r := through_browse(app, text, field)): return r
        BROWSE_[0] = True
        try: return typing_(app, text, field, secs)
        except Fail as e:
            if not re.search('nothing arrived|not a place to type|did not take the cursor|switched off', str(e)) or not (r := through_browse(app, text, field)): raise
            k = known(k_); k['browse'] = [*(x for x in k.get('browse', []) if x != clean(field)), clean(field)][-20:]; store(KNOW / f'{k_}.json', k); return r
        finally: BROWSE_[0] = False
    return typing_(app, text, field, secs)
def typing_(app, text, field=None, secs=3):
    m = re.fullmatch(r'(.+)#(\d+)', field or ''); seen_ = lambda: by_sight(app, text, *((m[1], int(m[2])) if m else (field, 0)))
    if NAT and field and mute(window(app)): return seen_()
    if NAT and field and draws_itself(window(app)):
        try: return seen_()
        except Fail as e:
            if e.sent or e.code != 'NOT_THERE': raise
    try: return typed(app, text, field, secs)
    except Fail as e:
        unnamed = NAT and field and e.code == 'NOT_THERE' and str(e).startswith('no field called') and (not any(c['role'] in FIELDS and c.get('name') for c in LOOKED_AT) or any(c['role'] in ('statictext', 'label', 'group') and clean(c.get('name')) == clean((m[1] if m else field)) for c in LOOKED_AT))  # it draws everything itself, or just this one: what a field is called stands beside it
        if not NAT or not field or e.sent or not unnamed and (e.code != 'TIMEOUT' or 'cannot be read' not in str(e) and 'did not answer' not in str(e)): raise
    return seen_()
def typed(app, text, field=None, secs=3):
    if NAT and field and text and DATED.match(text) and (r := dated(app, text, field)): return r
    if NAT and field and text.lower() in ('on', 'off') and (r := switched(app, text.lower() == 'on', field, secs)): return r
    if field:  # a box and the line inside it often share a name; only the line tells the program that it changed
        field, nth = numbered_name(app, field); kinds_ = (*FIELDS, 'menubutton', 'listbox', 'list') if NAT else None; w, n = locate(app, field, secs, kinds_, menus=False); end = time.time() + secs + 1
        while NAT and n and 'readonly' in (n.get('states') or []) and n['role'] == 'textfield' and time.time() < end and not BROWSE_[0]:  # one that only shows something is seldom meant: the dialog with the real one may still be on its way
            nap(.15); v, m = locate(app, field, .2, kinds_, menus=False)
            if m and 'readonly' not in (m.get('states') or []): w, n = v, m
        if not n: have = list(dict.fromkeys(str(c['name'])[:40] for c in LOOKED_AT if c['role'] in FIELDS and c.get('name'))); raise Fail(f'no field called "{field}" in {app}' + (f'. Fields here: {" | ".join(have[:30])}' if have else '. To type where the cursor is, leave the name away'), 'NOT_THERE')
        n = one_of(app, w, n, field, nth); called = n.get('name'); box = n if n['role'] in ('incrementor', 'spinbutton') else None
        if NAT and text and not nth and DATED.match(text) and (r := dated(app, text, field)): return r  # its page was still coming when it was looked for above
        if n.get('own'): return chosen_by_sight(w, n, text, field)
        if n['role'] != 'textfield':
            if NAT:  # it came along when the box was found, or lies in it
                v, m = w, not nth and pick([c for c in LOOKED_AT if c['role'] == 'textfield' and c.get('ref_id') and clean(field) in (clean(c.get('name')), clean(c.get('inside')))], field) or next((c for c in E.inside(n['ref_id']) if c['role'] == 'textfield' and 'readonly' not in c['states']), None)
                if m: n = m
            else:
                v, m = locate(w['id'], field, 0, 'textfield', menus=False)
                if m and clean(field) in (clean(m.get('name')), clean(m.get('inside'))): w, n = v, m
        r = n['ref_id']
        if n['role'] in ('combobox', 'menubutton', 'listbox', 'list'):
            can = free_text(w, n)  # a box to search in that offers entries: only one with exactly this name is meant, else the text itself
            if not can or SYS != 'linux' or any(clean(c['name']) == clean(text) for c in E.entries(n['ref_id'])):  # there a list tells what is in it before it is opened
                try: return choose(w, n, text, field)
                except Fail as e:
                    if not can or e.sent: raise
            return fill_(w, n, text, app, field, nth)
        full = n if n.get('bounds') and 'value' in n else next((c for c in tree(w) if c.get('ref_id') and c['role'] == n['role'] and clean(c.get('name')) == clean(n.get('name'))), n)
        b = full.get('bounds') or {}; end = time.time() + 1; tiny = lambda: bool(b.get('width')) and (b['width'] < 12 or b['height'] < 6)
        while NAT and tiny() and time.time() < end:  # it may only just be sliding in
            nap(.03)
            try: b = E.where(r)
            except Fail: break
        holds = full.get('value') or (NAT and E.text_of(r)); old = str(holds or ''); tall = b.get('height', 0) > 60 * unit(w); k = 'cmd' if MAC else 'ctrl'; how = f' To add: pc key {app} {k}+{"down" if MAC else "end"}, then pc type {app} TEXT without the field. To replace: pc key {app} {k}+a first'
        if old.strip() and ('\n' in old or tall): raise Fail(f'"{field}" already holds text and this would replace all of it.{how}')
        if NAT and 'secure' not in (n.get('states') or []) and (holds is None and (tall or n['role'] in ('document', 'textarea')) or tiny()): raise Fail(f'whether "{field}" is empty cannot be told from here, and this would replace all of it.{how}')  # it does not tell its text, or it is the tiny field nobody sees into which an editor takes its keys
        if NAT and box and box is not n and re.fullmatch(r'[-+]?\d+([.,]\d+)?', text):  # the line of a number box shows a new number at once; whether the box itself has taken it is another matter
            r_ = fill_(w, n, text, app, field, nth); num = lambda v: re.sub(r'[^\d.\-]', '', str(v or '').replace(',', '.')).rstrip('.')
            if num(E.text_of(box['ref_id'])) not in ('', num(text)): own_press('click', w, n, {}); H.settle(.03, .4); H.press(w['hwnd'], 'ctrl+a'); H.signs(H.front(w['hwnd']), text); r_ = 'ok (as keys)'
            return r_
        if NAT: return fill_(w, n, text, app, field, nth) + ('' if clean(field) in (clean(n.get('name')), clean(n.get('inside')), clean(called)) else f' (the field is called "{n.get("name")}")')
        try: ad('set_value', ref_id=r, value=text); return 'ok'
        except Fail as e:
            if e.sent: raise
    elif NAT and os.environ.get('PC_HANDS') != 'off':
        come(); w_ = same(app); w_ = same(app) if called_for(w_, text) else w_; had_ = {v['id'] for v in windows()}
        try: return put_text(w_, text)
        except Fail as e:
            v = next((v for v in windows() if v['is_focused']), None)
            if e.sent or 'has come up in front' not in str(e) or not v or v['id'] in had_ or foreign(v) or v['pid'] != w_['pid'] and w_['id'] not in owners(v): raise
            return put_text(v, text)  # the window that the last click has called for has come up only now, and that is the one the text is for
    else:
        w = same(app); r = None; end = time.time() + 2
        while True:
            try: r = next((c['ref_id'] for c in tree(w, 'focused') if 'focused' in (c.get('states') or []) and c.get('ref_id')), None)
            except Fail: pass
            if r or time.time() > end or time.time() - load(FIRST, {}).get('ids', {}).get(w['id'], 0) > 6: break
            time.sleep(.15); w = window(app)  # a window that just came up may not have its cursor yet; what is typed then is lost
    if r:
        try: return act('type', ref_id=r, text=text)
        except Fail as e:
            if e.sent: raise
    if not MAC: ad('focus_window', headed=True, window_id=w['id'])
    from_keys(text, w); return 'ok (as keys)'
def choose(w, n, text, field):  # one entry of a drop-down list. Choosing twice does no harm, so a failed try is simply followed by the next way
    if NAT: return chosen(w, n, text, field)
    try: return act('select', ref_id=n['ref_id'], value=text, timeout_ms=2000)
    except Fail:
        if os.environ.get('PC_HANDS') == 'off': raise
    def shows(want): v = (locate(w['id'], field, 1, n['role'], menus=False)[1] or {}).get('value'); return clean(v) == clean(want)
    if shows(text): return 'ok'
    b, o = n['bounds'], w['bounds']; spot(w, b['x'] - o['x'] + b['width'] / 2, b['y'] - o['y'] + b['height'] / 2); time.sleep(.4)  # open the list and look
    has = [c for c in controls(w) if c.get('name') and c['role'] in ('menuitem', 'option', 'listitem', 'treeitem')]; m = pick(has, text)
    if has and not m: ad('press', headed=True, combo='escape'); raise Fail(f'no "{text}" in that list. It has: ' + ' | '.join(dict.fromkeys(c['name'] for c in has))[:2500])
    from_keys(m['name'] if m else text, w); time.sleep(.2)
    if has: ad('press', headed=True, combo='return'); time.sleep(.3)  # without an open list, return would press the window's main button
    if shows(m['name'] if m else text): return f'ok, it now shows "{m["name"] if m else text}"'
    raise Fail(f'"{text}" was not taken by the list {field}')
def free_text(w, n): return NAT and n['role'] == 'combobox' and 'SetValue' in (n.get('available_actions') or []) and (SYS == 'linux' or re.match(r'Chrome_WidgetWin|Mozilla|Teams|WebView', str(w.get('cls'))))  # a box on a page, or in a program made of pages, that takes any text and offers entries. The lists of Windows say that they can be set too, but hold only what is in them. On Linux only those say it that have a line to type in
def unfolded(pid, had, secs=.8):  # does a list lie open now, that was just clicked? It tells its entries at once, and its window comes a moment later and grows. Until it stands there, escape would close the window below it
    end, was, since = time.time() + secs, None, 0
    while time.time() < end:
        now = [(h, H.frame(h)) for h in E.popups(pid) if h not in had]
        if now != was: was, since = now, time.time()
        elif now and time.time() - since > .07: return True
        nap(.015, True)
    return False
def chosen(w, n, text, field):  # Windows: one entry of a drop-down list, and then what the list shows. Return is never pressed: it would press the main button of the window
    ROWS = ('menuitem', 'option', 'listitem', 'treeitem'); OPEN_ = ROWS if WIN else (*ROWS, 'cell'); ref = n['ref_id']  # GTK 3 unfolds a long list as a table
    def shows():
        try: at_ = n['bounds'] if WIN else E.where(ref)  # its window may have been brought into sight meanwhile
        except Fail: at_ = n['bounds']
        if n.get('unsaid'): return clean(one_line(at_))
        try: v = E.text_of(ref) or n['role'] in ('listbox', 'list') and next((c['name'] for c in E.inside(ref, most=300) if c['role'] in ROWS and 'selected' in (c.get('states') or [])), '') or next((c.get('value') or c.get('name') for c in tree(w) if c['role'] == n['role'] and c.get('aid') == n.get('aid') and abs(c['bounds']['x'] - at_['x']) < 9 and abs(c['bounds']['y'] - at_['y']) < 9), '')
        except Fail: v = ''
        return '' if clean(v) in GENERIC else clean(v)
    def right(name, secs=1.0):
        end = time.time() + secs
        while True:
            v = shows()
            if v and (near(clean(name), v) or near(v, clean(name))): return True
            if time.time() > end: return False
            nap(.04)
    def shut():
        try: E.act(ref, 'collapse')
        except Fail: pass
    if clean(text) == clean(n.get('value')): return 'ok, it was already set'
    first_ = shows()
    if n.get('unsaid') and first_ == clean(text): return 'ok, it was already set'
    had = None if w.get('cls') == '#32770' else {(c['role'], c.get('name'), str(c.get('bounds'))) for c in tree(w)}; has = []; hands = os.environ.get('PC_HANDS') != 'off'  # a classic dialog shows its entries in a window of their own or in the list itself: there the rest need not be read
    def entries(secs):
        begun = time.time(); end = begun + secs; whole = Pace()
        while time.time() < end:
            if got := [c for c in pages(w) if c.get('name') and c['role'] in OPEN_]: return got
            got = [c for c in labelled(E.inside(ref, most=300), None) if c.get('name') and c['role'] in ROWS and 'offscreen' not in c['states']]
            if len(got) > 1 or got and time.time() - begun > .4: return got  # a closed one holds the entry it shows, and nothing else
            if had is not None and (not whole.left(w['pid']) or time.time() > end - whole.cost - .06) and (got := [c for c in whole.read(lambda: tree(w)) if c.get('name') and c['role'] in ROWS and (c['role'], c.get('name'), str(c.get('bounds'))) not in had]): return got
            nap(.03, True)
        return []
    def by_keys(want):  # closed, with the cursor on it, it goes through its entries one by one, and tells each time where it is
        for first, on in (('home', 'down'), (None, 'up')):
            first and H.press(w['hwnd'], first); was, same_ = None, 0
            for _ in range(80):
                v = shows()
                if v == clean(want): return v  # what only comes near is left to the open list
                same_ = same_ + 1 if v == was else 0; was = v
                if same_ > 2: break
                H.press(w['hwnd'], on); nap(.02)
        H.press(w['hwnd'], 'home')  # not there: back to what it was set to
        for _ in range(80):
            if shows() == first_: break
            H.press(w['hwnd'], 'down'); nap(.02)
        return None
    def on_it():
        f = E.focused(); b = (f or {}).get('bounds') or {}; return bool(f) and (f.get('ref_id') == ref or f['role'] == n['role'] and max(abs(b.get('x', -99) - n['bounds']['x']), abs(b.get('y', -99) - n['bounds']['y'])) < 9)
    if hands and n['role'] == 'combobox' and str(w.get('cls')).startswith('Qt') and shows():  # where its open list tells is not where it is drawn
        try:
            H.front(w['hwnd']); E.act(ref, 'focus'); H.settle(.02, .2)
            if not on_it():  # some only say that they have the cursor. Opened and closed again they do
                lay = set(E.popups(w['pid'])); own_press('click', w, n, {})
                if unfolded(w['pid'], lay): H.press(w['hwnd'], 'escape'); H.settle(.03, .4)
            if on_it() and (v := by_keys(text)): return 'ok' if v == clean(text) else f'ok, it now shows "{v}"'
        except Fail: pass
    if n['role'] == 'menubutton': permit(w, n.get('name'))
    def arrow(c):  # LibreOffice has its fonts from GTK, and tells of a line to type in and of an arrow right behind it, but not that the two are one list
        a, b = n['bounds'], c.get('bounds') or {}; return c['role'] in ('switch', 'button', 'menubutton') and c.get('ref_id') and c.get('name') in (None, '', f'{n.get("name")}, more') and bool(b.get('width')) and -4 <= b['x'] - a['x'] - a['width'] <= 8 and abs(b['y'] + b['height'] / 2 - a['y'] - a['height'] / 2) < 5 and b['width'] < 1.6 * a['height']
    door = n['role'] == 'textfield' and next((c for c in tree(w) if arrow(c)), None) or n
    if hands and n['role'] != 'menubutton':  # opened and pressed like a person does it: a list that is set from outside shows the new entry, but does not always tell its program
        try:
            own_press('click', w, door, {}); has = entries(.8)
            if not has and not WIN and not E.popups(w['pid']): door = {**door, 'bounds': E.where(door['ref_id'])}; own_press('click', w, door, {}); has = entries(.8)  # the window was just growing or moving, and the click went beside it
        except Fail as e:
            if e.sent: raise
    if not has:
        try: E.act(ref, 'expand'); has = entries(1.5)
        except Fail: pass
    m = pick(has, text)
    if not m and not WIN and n['role'] == 'combobox' and (all_ := E.entries(ref)):  # here a list tells all it has, also what is out of sight
        m = pick(all_, text); has = [c for c in all_ if near(clean(text), clean(c['name']))][:20] + all_  # those that come near first, for whoever has to choose again
    if not m and has and WIN and hands and n['role'] != 'menubutton' and not free_text(w, n):  # longer than what is to be seen of it: on with the keys, page by page
        known_ = {clean(c['name']) for c in has}
        for _ in range(16):
            H.press(w['hwnd'], 'pagedown'); H.settle(.03, .3); now_ = entries(.4); fresh_ = [c for c in now_ if clean(c['name']) not in known_]; has += fresh_; known_ |= {clean(c['name']) for c in fresh_}
            if m := pick(now_, text): break
            if not fresh_: break
    def walked_to():  # it is open, and this entry lies beyond the edge of the screen: there with the keys
        for _ in range(4):
            now_ = [c for c in pages(w) if c.get('name') and c['role'] in OPEN_]; i = next((i for i, c in enumerate(now_) if {'selected', 'focused'} & set(c['states'])), -1); j = next((i for i, c in enumerate(now_) if c['name'] == m['name']), None)
            if j is None: return False
            if i == j: H.press(w['hwnd'], 'return'); H.settle(.03, .6); return True
            for _ in range(abs(j - i)): H.press(w['hwnd'], 'down' if j > i else 'up')
            H.settle(.03, .4)
        return False
    m = m if m and (not free_text(w, n) or clean(m['name']) == clean(text)) else None; said = lambda: 'ok' if clean(m['name']) == clean(text) else f'ok, it now shows "{m["name"]}"'
    if not m: shut(); hands and first_ and shows() not in ('', first_) and n['role'] == 'combobox' and by_keys(first_); raise Fail(f'no "{text}" in that list. ' + ('It has: ' + ' | '.join(dict.fromkeys(c['name'] for c in has))[:2500] if has else 'It did not open'), 'NOT_THERE')
    permit(w, m['name'], text)
    if hands and not WIN and E.popups(w['pid']) and (not (b := m['bounds'])['width'] or any(H.beyond(b['x'] + 9, b['y'] + b['height'] // 2 + d) for d in (-b['height'], b['height']))) and walked_to() and right(m['name']): return said()
    if hands:
        try:
            own_press('click', w, m, {}); H.settle()
            if n['role'] == 'menubutton' or right(m['name']): return 'ok' if n['role'] == 'menubutton' else said()
            if n.get('unsaid') and not E.popups(w['pid']): return f'ok, "{m["name"]}" was pressed' + (f', the list shows "{v[:60]}" now' if (v := shows()) else '. What the list shows now cannot be read: look')
        except Fail as e:
            if e.sent: raise
    try: E.act(ref, 'select', m['name'])
    except Fail: E.act(m['ref_id'], 'press')
    H.settle(); shut()
    if right(m['name']): return said()
    if shows() not in ('', first_): return f'ok, "{m["name"]}" was pressed, the list shows "{shows()[:60]}" now'  # some show something else than the name of the entry: 124% for "Fit width"
    if hands and n['role'] == 'combobox' and shows():  # pressed, and yet it shows something else: with the keys, from the first entry down
        if E.popups(w['pid']): H.press(w['hwnd'], 'escape'); H.settle(.03, .4)
        if by_keys(m['name']): return said()
    if shows(): raise Fail(f'"{m["name"]}" was pressed, but the list shows "{shows()[:60]}"', sent=True)
    return f'ok, "{m["name"]}" was pressed. What the list shows now cannot be read: look'
def from_keys(text, w=None):  # plain keystrokes into whatever is in front, for programs with no readable field
    if WIN:
        import ctypes
        class K(ctypes.Structure): _fields_ = [('vk', ctypes.c_ushort), ('scan', ctypes.c_ushort), ('flags', ctypes.c_ulong), ('time', ctypes.c_ulong), ('extra', ctypes.c_void_p)]
        class I(ctypes.Structure): _fields_ = [('type', ctypes.c_ulong), ('k', K), ('pad', ctypes.c_ubyte * 8)]
        u = text.encode('utf-16-le')
        for i in range(0, len(u), 2):
            c = int.from_bytes(u[i:i + 2], 'little')
            for f in (4, 6):
                e = I(1, K(13 if c == 10 else 0, 0 if c == 10 else c, (f & 2) if c == 10 else f, 0, None)); ctypes.windll.user32.SendInput(1, ctypes.byref(e), ctypes.sizeof(e))
            time.sleep(.006)
    elif MAC: subprocess.run([str(BIN / 'hand'), 'type', str(w['pid']), text], check=True)
    else: subprocess.run(['xdotool', 'type', '--delay', '12', text], check=True)
def new_there(was, now, word):  # does WORD stand in what has changed between two pictures of a window?
    from PIL import ImageChops
    b = ImageChops.difference(was, now).getbbox() if was.size == now.size else (0, 0, *now.size); q = same_words(word)
    if not b or not q or b[2] - b[0] < 20 or b[3] - b[1] < 10: return False
    return any(q in same_words(x['name']) for x in words(now.crop((max(0, b[0] - 30), max(0, b[1] - 12), min(now.width, b[2] + 30), min(now.height, b[3] + 12))), word))
def wait(app, word, secs=None):  # what comes at once is waited for here; whatever takes longer, others may go on meanwhile
    FREE[0] = time.time() + .06
    try: return waited(app, word, secs)
    finally: FREE[0] = 0
def started_since(t):  # has a program been started since then? What the shell of the caller has started beside pc does not count: grep, sleep, pc itself
    up = {p: q for p, q, _ in H.processes()}; shell = int(os.environ.get('PC_UP') or os.getppid())
    while shell in up and H.born(shell) > t: shell = up[shell]
    def of_shell(p, n=0): return p == shell or n < 20 and p in up and of_shell(up[p], n + 1)
    return any(H.born(p) > t and not of_shell(p) for p in up)
def a_dialog(v): return not NAT or v.get('cls') == '#32770' or bool(H.U.GetWindow(v['hwnd'], 4))  # its title is a name that the program has given it. That of a second document is not
def at_rest(app, secs=30.0, calm=.7):  # until nothing moves in it any more: a flight over a map, a page that builds up, a picture that is being worked out
    w = window(app); calm = min(calm, .35) if (DOING.get(L.me().agent) or {}).get('again') else calm  # a job that went well before: each step after this one names what it needs, and waits for it
    if H.stuck(w['hwnd'], 300): return out_of_work(app, secs)  # it does not even answer: nothing moves because it computes
    a = look(w); t0 = since = time.time()
    while time.time() - since < calm:
        if time.time() - t0 > secs: raise Fail(f'it is still moving after {secs:.0f} s', 'NOT_YET')
        lend(time.sleep, .1); wanted(); b = look(window(app))
        if a.size != b.size or seen_change(a, b): since = time.time()
        a = b
    return f'ok, at rest after {since - t0:.1f} s'
def filed(name, secs=60.0):  # until that file is there, whole: nobody writes into it any more, and no half of it lies beside it, as during a download. NAME may hold a *
    f = pathlib.Path(os.path.expandvars(os.path.expanduser(name))); t0 = since = time.time(); was = None
    if not f.is_absolute() and not f.parent.name: f = downloads() / f if not f.exists() else f
    def there():  # (the file, how large it is, is half of it still beside it)
        try:
            g = max((x for x in f.parent.glob(f.name) if x.suffix not in HALF and x.is_file()), key=lambda x: x.stat().st_mtime, default=None) if re.search(r'[*?]', f.name) else f if f.is_file() else None
            h = [x for x in f.parent.iterdir() if x.suffix in HALF and (x.stem == (g or f).name or not g and x.stat().st_mtime > t0 - 120)] if f.parent.is_dir() else []
            return g, g.stat().st_size if g else 0, sum(x.stat().st_size for x in h) if h else None
        except OSError: return None, 0, None
    def ours_(g):  # does nobody else hold it open?
        if not WIN: return NAT and not H.S.held_open(str(g))
        k = H.K.CreateFileW(str(g), 0x80000000, 0, None, 3, 0, None) if NAT else 1
        if NAT and k not in (None, -1, 2 ** 64 - 1): H.K.CloseHandle(H.H(k)); return True
        return not NAT
    while True:
        wanted(); g, n, half = there(); now = g, n, half
        if now != was: was, since = now, time.time()
        if g and n and half is None and time.time() - since > (.2 if ours_(g) else 3): import pc_save as V; return f'ok, {g} is there, {", ".join(x for x in (f"{n:,} bytes", V.told(g)) if x)}, after {since - t0:.0f} s'
        if time.time() - t0 > secs: raise Fail(f'{g or f} is not there yet after {secs:.0f} s' if not g and half is None else f'{g or f} is still growing after {secs:.0f} s, {max(n, half or 0):,} bytes so far. Wait on: pc wait file "{g or f}" 600', 'NOT_YET')
        lend(time.sleep, .08)
def downloads():  # where the browsers put what they fetch
    if not WIN:
        try: return pathlib.Path(re.search(r'^XDG_DOWNLOAD_DIR="(.+)"', (HOME / '.config/user-dirs.dirs').read_text(), re.M)[1].replace('$HOME', str(HOME)))
        except (OSError, TypeError): return HOME / 'Downloads'
    if NAT:
        try:
            import ctypes, uuid; g = uuid.UUID('374DE290-123F-4565-9164-39C4925E467B').bytes_le; b = ctypes.c_wchar_p(); s = ctypes.windll.shell32.SHGetKnownFolderPath
            if s(g, 0, None, ctypes.byref(b)) == 0 and b.value: p = pathlib.Path(b.value); ctypes.windll.ole32.CoTaskMemFree(b); return p
        except (OSError, AttributeError): pass
    return pathlib.Path.home() / 'Downloads'
HALF = ('.crdownload', '.part', '.partial', '.opdownload', '.download'); UNNAMED = re.compile(r'[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}\.tmp|Unconfirmed \d+\.crdownload', re.I)  # what is not whole yet, and what has no name yet
FETCHING = {}  # agent: [since when it uses a browser, which files it was told about, when it used one last]
def surfing(): q = FETCHING.setdefault(L.me().agent, [time.time(), set(), 0]); time.time() - q[2] > 300 and q.__setitem__(slice(0, 2), [time.time(), q[1]]); q[2] = time.time()
def fetched(since, told_, last_):  # what a browser has begun to fetch since then, or is still fetching: whoever has clicked on it need not go and look
    end = time.time() + 2; unnamed = lambda p: UNNAMED.fullmatch(p.name)
    while True:
        try: rows = [(pathlib.Path(x.path), s) for x in os.scandir(downloads()) if x.is_file() and max((s := x.stat()).st_ctime, s.st_mtime) >= since - 1]
        except OSError: return
        if not any(unnamed(p) for p, _ in rows) or time.time() > end: rows = [r for r in rows if r[0].suffix != '.tmp']; break
        time.sleep(.06)  # Chrome gives a file its name only when all of it is there
    halves = {p.stem: s.st_size for p, s in rows if p.suffix in HALF}
    for n, size in list(halves.items())[:3]:
        if n.startswith('Unconfirmed'): print(f'a download has begun, {size:,} bytes so far; the browser may be asking whether to keep it: look')
        else: print(f'on its way: {downloads() / n} ({size:,} bytes so far). Until all of it is there: pc wait file "{downloads() / n}" 900')
    for p, s in [r for r in rows if r[0].suffix not in HALF and r[0].name not in halves and r[1].st_size and r[1].st_ctime >= since - 1 and (r[0], r[1].st_ctime) not in told_][:5]: told_.add((p, s.st_ctime)); print(f'downloaded: {p} ({s.st_size:,} bytes)')
def out_of_work(app, secs=600.0, calm=1.0):  # until the program has nothing to do any more: a picture that is worked out, a script that runs, an export. It answers then, needs no more of the computer, and nothing changes on its picture
    w = window(app); t0 = since = time.time(); mine = lambda: sum(H.cpu(p) for p in [w['pid'], *[a for a, b, _ in H.processes() if b == w['pid']]]); n, t = mine(), t0; pic = None; share = 0
    while time.time() - since < calm:
        if time.time() - t0 > secs: raise Fail(f'{short(w)} is still at work after {secs:.0f} s ({share:.0%} of one core). Wait on: pc wait {app} idle 600', 'NOT_YET')
        lend(time.sleep, .25); wanted(); m, u = mine(), time.time(); share = (m - n) / max(u - t, .01); n, t = m, u
        if not any(v['id'] == w['id'] for v in windows()): w = window(app)
        busy = share > .12 or bool(H.stuck(w['hwnd'], 200)); now = None if busy else still_picture(w)
        if busy or pic is None or seen_change(pic, now): since = time.time()
        pic = now
    return f'ok, nothing to do any more after {since - t0:.0f} s'
def comes_up(title, secs):  # until a window of that name is there, whatever program it belongs to, or until these words can be read in the one in front
    t0 = time.time(); q = clean(title); k = 0
    while True:
        wanted(); ws = windows()
        if w := next((v for v in ws if q in clean(v['title'])), None): return f'ok, "{w["title"][:60]}" of {short(w)}'
        if k % 5 == 4 and (f := next((v for v in ws if v['is_focused']), None)):
            try:
                if pick(controls(f), title): return f'ok, in {short(f)}'
            except Fail: pass
        if time.time() - t0 > secs: raise Fail(f'nothing called "{title}" has come up in {secs:.0f} s. Open: ' + ', '.join(f'{short(v)} ({v["title"][:40]})' for v in ws[:8]), 'NOT_YET')
        k += 1; nap(.1, True)
class Toil:  # a program that was set to work: has it come to its end? It computed, read or wrote for a second or more, and has done neither for a while. Whoever waits for a word that was guessed wrongly ("Done" where it says "Finished") must not wait out all the minutes they have given
    def __init__(s): s.at = 0; s.was = None; s.work = 0; s.calm = None
    def over(s, p):  # for how many seconds it has had nothing to do any more. 0: it still works, or never has
        t = time.time()
        if t - s.at > .5:
            rows = H.processes(); all_ = [p]; [all_.extend(a for a, b, _ in rows if b == q and a not in all_) for q in all_]; now = sum(H.cpu(q) for q in all_), sum(H.io(q) for q in all_)  # also what works in a terminal, two floors below its window
            if s.was:
                busy = now[0] - s.was[0] > .1 * (t - s.at) or now[1] - s.was[1] > 60000 * (t - s.at)
                if busy: s.work += t - s.at; s.calm = None
                elif not s.calm: s.calm = t
            s.was, s.at = now, t
        return t - s.calm if s.calm and s.work > 1 else 0
def tells(app, word):  # does the title of a window or one of its controls have this word by now?
    q = clean(word); ws = around(app, matching(app, windows())); return 'told' if any(q in clean(v['title']) for v in ws) or any(q in clean(c.get('name')) or q in clean(c.get('value')) for c in controls(ws[0])) else None
def waited(app, word, secs=None):
    firm = secs is not None; secs = 20 if secs is None else secs; calls = None; kinds = lambda cs: {(c['role'], re.sub(r'\d+', '', str(c.get('name')))) for c in cs if c['role'] in ('button', 'menuitem', 'menubutton', 'tab', 'option', 'listitem', 'link', 'checkbox', 'combobox')}
    def idle(w): n = H.cpu(w['pid']); time.sleep(.17); return H.cpu(w['pid']) - n < .02  # nothing moves, and the program does no work either. Looked at while nobody asks it anything: being read is work too
    whole = re.search(r'\S\.\w{1,8}$', word) and re.compile(re.escape(clean(word)) + r'(?!\.\w)')  # among files setup.exe.crdownload is not setup.exe
    def shows(s): return clean(word) in clean(s) and not (whole and manages_files(w) and not whole.search(clean(s)))
    def written():  # can it be read on the picture? A file only where its list tells of none, and then sign by sign
        if not whole or not manages_files(w): return legible(w, word, lambda: tells(app, word))
        b = files_drawn(w); return bool(b and file_on(w, word, reads(w, word), b))
    file_ = as_shown(clean(word)); painted = None; anew_ = 0; asked_ = []; peek_ = 0; nagged = NAGGED[0] if (not NAT or NAGGED[0] > H.LAST[0]) and time.time() - NAGGED[0] < 2 else 0
    t0 = time.time(); end = t0 + secs; was = None; calm = t0; ws = []; cs = []; read = 0; pace = before_ = None; force = False; work = Work(); toil = Toil(); idle_ = 0; peek = 0; early = NAT and time.time() - CALLED[0] < .4 and clean(word) in ANSWERS | {'find', 'replace', 'save as', 'options', 'properties', 'page setup', 'font', 'paragraph', 'format cells', 'export', 'import', '另存为', '查找', '选项'} and not (clean(word) in ('find', 'replace', '查找', '替换') and H.modern(H.U.GetForegroundWindow())); pressed = bool(NAT and t0 - LAST_KEY[0] < 1 and re.search(r'ctrl|alt|^f\d', LAST_KEY[1]) and not re.search(r'ctrl\+(shift\+)?(v|x|z|y|d|w|t|n|b|i|u|return|enter|delete|backspace)$|^f5$|alt\+f4', LAST_KEY[1]))  # not one that would do something twice
    while True:
        wanted()
        try:
            new = False; calls = early if calls is None else calls; ws = around(app, matching(app, windows())); w = ws[0]; sign = [(v['id'], re.sub(r'\d+', '', v['title'])) for v in ws]; pace = pace or Pace(w); pace.of(w)  # CALLS: the word is the name of a dialog that was just called for
            if NAT and (g := next((v for v in ws if asked_.count(v['id']) < 6 and time.time() - peek_ > .12 and NAG.search(v['title']) and not MATTERS.search(v['title']) and clean(word) not in clean(v['title'])), None)):  # a new version is offered in the middle of the work: away with it at once
                asked_.append(g['id']); peek_ = time.time()
                if popups(app): calm = time.time(); nagged = calm if NAGGED[1] - t0 < 1.2 else nagged; continue
            if v := next((v for v in ws if v is not max(ws, key=lambda v: v['bounds']['width'] * v['bounds']['height']) and clean(word) in clean(v['title'])), None): return 'ok', 'window' if a_dialog(v) else 'text'
            if NAT and time.time() - t0 > .7 and len(re.findall(r'\w+', word)) > 2 and a_dialog(ws[0]) and (x := set(re.findall(r'\w+', clean(word)))) and (y := set(re.findall(r'\w+', clean(ws[0]['title'])))) and len(x & y) >= .7 * max(len(x), len(y)) and not (x ^ y) & NOT and not any(z.isdigit() for z in x ^ y): return f'ok (it is called "{ws[0]["title"][:60]}")', 'window'  # a window has come up whose title is nearly that: "Select one or multiple files" for "Select one or more files"
            if COMING[0] and time.time() - COMING[0] < 3 and there_are(COMING[1]) <= COMING[1] and not any(clean(word) in clean(v['title']) for v in ws): nap(.03, True); continue  # its name may still be read in the menu that is folding up
            if pressed is True and before_ is None and not any(clean(word) in clean(v['title']) for v in ws):  # how it was before the shortcut can have done anything. Where reading takes long, and would hold up what was called for, the picture tells it; otherwise, or when something lies over it, the controls, and those at once
                try: before_ = in_view(w) and (look(w), H.state()[:2])
                except Fail: before_ = False
                if not before_: pressed = 'again' if early and L.several() else None  # something lies over it: then nobody can say later whether anything has changed, and nothing is pressed twice. But for a dialog that was called while others work in front of it: there keys get lost
            if early and not deaf(w) and time.time() - CALLED[0] < 1.6 and there_are(CALLED[1]) <= CALLED[1] and not any(clean(word) in clean(v['title']) for v in ws):
                if pace.cost and pace.cost < .12 and work.still(w) > .1 and not pace.left(w['pid'], sign, False): cs = pace.read(lambda: controls(w), sign); early = any(clean(word) in clean(c.get('name')) for c in cs)
                if before_ and time.time() - peek > .09 and in_view(w):
                    peek = time.time()
                    try:
                        if new_there(before_[0], look(w), word): return 'ok', 'text'
                    except Fail: pass
                nap(.03, True); continue  # a button Open in the main window is not the dialog Open that was just called
            title = any(clean(word) in clean(v['title']) or file_ and re.search(r'(?<!\w)' + re.escape(file_) + r'(?!\w)', clean(v['title'])) for v in ws)
            if NAT and not title and deaf(w): raise Fail(f'{app} does not answer right now', 'APP_UNRESPONSIVE')  # a question about its controls would wait for seconds
            if title: return 'ok', 'text'
            if (said_ := in_terminal(w)) is not None:  # there everything is text
                if shell_says(said_, word, app): return 'ok', 'text'
                calm = time.time() if said_ != was else calm; was = said_; idle_ = toil.over(w['pid']) if firm and secs >= 15 else 0
                if time.time() < end and not (idle_ > 4 and time.time() - calm > 3): nap(.08, True); continue
                raise Fail(f'"{word}" did not show in {app} within {time.time() - t0:.0f} s' + (f'. After {toil.work:.0f} s of work it has had nothing to do for {idle_:.0f} s: it is done, or waits for something' if time.time() < end else '') + '. Its text ends with: ' + ' / '.join(l.strip() for l in said_.split('\n') if l.strip())[-400:], 'NOT_THERE')
            if not early and NAT and time.time() - peek > .09 and (time.time() - max(CALLED[0], LAST_KEY[0]) < 3) and (not pace.cost or pace.cost > .05) and work.still(w) < .3 and in_view(w):
                peek = time.time()
                try:
                    if (r := written()) is True: return 'ok', 'text'
                    force = force or bool(r)
                except Fail: pass
            heavy = not pace.cost or pace.cost > .12; called_ = heavy and time.time() - CALLED[0] < 2.2 and there_are(CALLED[1]) <= CALLED[1]
            new = force or not called_ and (work.still(w) > .02 or not heavy or time.time() - max(t0, pace.end) > 1.2) and not pace.left(w['pid'], sign, (not calls or time.time() - CALLED[0] > 1.6) and (pace.sign is not None or bool(pressed) or t0 - LAST_KEY[0] > 1)); force = False  # after a return it may be saving a file: that goes before
            if new: cs = pace.read(lambda: controls(w), sign)
            has = [c for c in cs if shows(c.get('name')) or file_ and clean(c.get('name')) == file_ and c['role'] in ('option', 'listitem', 'row', 'cell', 'dataitem', 'treeitem') and not other_kind(cs, c, word)] if new else []  # what was read a while ago says nothing about now
            if c := next((c for c in has if c['role'] in SHARED), None): return 'ok', c['role']
            if v := next((v for v in ws if v is not max(ws, key=lambda v: v['bounds']['width'] * v['bounds']['height']) and clean(word) in clean(v['title'])), None): return 'ok', 'window' if a_dialog(v) else 'text'
            if title or has or new and any(shows(c.get('value')) for c in cs): return 'ok', 'text'
            if NAT and new and len(ws) > 1 and pace.more(lambda: any(shows(c.get('name')) or shows(c.get('value')) for v in ws[1:3] for c in tree(v))): return 'ok', 'text'
            if NAT and painted is None and cs: painted = draws_itself(ws[0], cs)
            if cs and (NAT and (bare(cs) or painted and time.time() - read > .15 or time.time() - max(read, calm + .5) > .4) or not any(c.get('ref_id') for c in cs)) or new and not cs:  # what is drawn is in no control
                read = time.time()
                if (r := written()) is True: return 'ok', 'text'
                force = force or bool(r)
        except Fail as e:
            if e.code in ('APP_UNRESPONSIVE', 'TIMEOUT') and time.time() < end:  # it is at work, or stuck
                if NAT and ws and frozen(*behind(ws[0]), 12 if firm else 0): raise  # who gives a time expects that it takes long
                calm = time.time(); nap(.1 if NAT else .2); continue
            ws = []
        now = [(v['id'], v['title']) for v in ws], len(cs), hash(tuple((c.get('name'), str(c.get('value'))) for c in cs))
        if now != was: was, calm = now, time.time()
        if NAT and ws and as_letter(): calm = time.time(); pressed = None
        if pressed and ws and (new or before_ or pressed == 'again'):  # the shortcut before this one has done nothing at all, and the program is not busy: it got lost on the way. Once more, as a person would
            parts = kinds(cs); pressed = pressed if isinstance(pressed, (tuple, str)) else before_ or (parts, H.state()[:2]); answers = lambda: H.ask(ws[0]['hwnd'], 0, ms=200) is not None
            if time.time() - LAST_KEY[0] > 1.7 and answers() and idle(ws[0]) and (new or idle(ws[0])) and answers():  # one that waits for a disk or the network does no work either: it does not answer, and the key still lies before it. When its controls were not read just now it is looked at twice
                m = H.mark(H.focus().focus) if pressed != 'again' else None; old = LAST_KEY[2]
                if before_:
                    try: parts = before_[0] if in_view(ws[0]) and not seen_change(before_[0], look(ws[0])) else None  # it looks the same as before
                    except Fail: parts = None
                if (pressed == 'again' or pressed == (parts, H.state()[:2])) and there_are(CALLED[1]) <= CALLED[1] and not E.popups(ws[0]['pid']) and not (m and old and m[0] != old[0]):
                    try: one_key(ws[0], LAST_KEY[1])
                    except Fail: pass
                pressed = None
        still = time.time() - calm; stop = False
        if WIN and ws and still > 2.5 and time.time() - anew_ > 8 and manages_files(ws[0]): anew_ = time.time(); H.read_anew(ws[0]['hwnd'])  # it may have come long ago, and the File Explorer has missed it
        if NAT and ws and cs and new and still > .5 and (q := question(ws[0], cs)) and still > (1.6 if q[1] else .5) and work.still(ws[0]) > .2 and not late(app): raise Fail(f'"{word}" cannot show in {app} now: {q[0]}', 'NOT_THERE')  # also when somebody has given a time: nothing comes before that is answered
        if NAT and not firm and still > min(2.5, secs):  # nothing has moved for a while: it will not come. Sooner when a question of its own lies in front, for nothing else can come before that is answered; later while the program is busy
            stop = still > min(5, secs) or any(not H.U.IsWindowEnabled(v['hwnd']) for v in ws); stop = stop and (not ws or idle(ws[0]) or still > min(10, secs))
        if NAT and firm and secs >= 15 and ws and (idle_ := toil.over(ws[0]['pid'])) > 4 and still > 3: stop = True  # what it was given to do is done, or it waits for something: either way whoever asked has to know now
        if nagged and time.time() - max(nagged, calm) > .8 and ws and idle(ws[0]): stop = True  # it has swallowed the click before: play() does that once more
        if (time.time() > end or stop) and NAT and ws and not new: force = True; continue  # it is given up only after a look at how things are now
        if time.time() > end or stop:
            there = ' | '.join(dict.fromkeys(str(c['name'])[:40] for c in cs if c.get('name') and c['role'] not in ('statictext', 'group', 'image') and clean(c['name']).split()[:1] not in ([x] for x in FRAME)))
            there = there or ws and NAT and on_its_face(ws[0], 700) or ''
            try: last_ = [l.strip() for l in (E.text_of(f_['ref_id']) or '').split('\n') if l.strip()][-3:] if NAT and ws and (f_ := sheet(ws[0], cs)) else []  # a terminal, a log: what it says last is what whoever has waited wants to know
            except Fail: last_ = []
            raise Fail(f'"{word}" did not show in {app} within {time.time() - t0:.0f} s' + ('' if time.time() > end else f'. After {toil.work:.0f} s of work the program has had nothing to do for {idle_:.0f} s: it is done, or waits for something' if firm and idle_ > 4 else ', and nothing is moving there any more') + (f'. Open: {", ".join(repr(v["title"][:50]) for v in ws[:4])}. It has: {there[:900]}' + (f'. Its text ends with: {" / ".join(last_)[-300:]}' if last_ else '') if ws else f'. No window matches "{app}" now'), 'NOT_THERE')
        nap(.04 if NAT else .2, True)
WORK = Work(); PICKED = []  # what was chosen last: its window, the control, when
RESTLESS = {}  # programs that never come to rest, a film or a game: how often that was so
def rested(w, most=.6):  # has the program finished what the last step has set off? One that has just been started gets more time
    young = time.time() - H.born(w['pid']) < 8  # the program, not only this window of it
    if time.time() - H.LAST[0] > 1.5 or H.still(): return
    t0 = begun = time.time(); most = .1 if RESTLESS.get(w['pid'], 0) else .8 if young else most
    while not WORK.still(w):
        if time.time() - t0 > most or time.time() - begun > 6: RESTLESS[w['pid']] = RESTLESS.get(w['pid'], 0) + 1; return
        wanted(); t = time.time(); lend(H.nap, .013)
        if time.time() - t > .05: t0 += time.time() - t  # that was not this program: somebody else has worked meanwhile. On a busy computer that is so every time, hence the end above
ASKING = {}  # windows that lie over their program and do want something: they need not be read again
def under_way(app, target=None, secs=90):  # a window that only tells how far something is ("Loading ..") lies over the program: a key that is pressed now goes in there and is lost. A person waits until it has gone. TARGET: what is about to be pressed, it may be the Cancel in there
    t0 = time.time()
    while time.time() - t0 < secs:
        try: w = matching(app, windows())[0]
        except Fail: return
        if w['id'] in ASKING or not blocks(w) or H.file_line(w['hwnd']): return
        try: cs = tree(w)
        except Fail: return
        if question(w, cs) or any(c['role'] in FIELDS for c in cs) or target and pick([c for c in cs if c.get('ref_id')], target): len(ASKING) > 60 and ASKING.clear(); ASKING[w['id']] = 1; return
        if not cs: return
        end = time.time() + .5
        while H.U.IsWindow(w['hwnd']) and H.U.IsWindowVisible(w['hwnd']) and time.time() < end: wanted(); nap(.03, True)
def step(t, secs=3, redo=None):  # one step, with popups out of the way; returns what happened and the role of what was pressed
    c, a = t[0], t[1:]; HINT[:] = [(), 0]
    if NAT and c in ('click', 'double', 'right', 'hover', 'drag', 'scroll') and len(a) > 1 and clean(a[0]) == 'screen' and any(re.fullmatch(POINT, str(q)) for q in a[1:]): a = on_screen(a[1:]); t = [c, *a]
    if UNTOUCHED and c in ('click', 'double', 'right', 'key', 'type', 'drag', 'table') and not PEEKING[0]: UNTOUCHED.clear()  # somebody is at work now
    ONCE.clear(); wanted(); system_ = c == 'key' and len(a) > 1 and clean(a[0]) in ('windows', 'system')
    if NAT and c == 'key' and len(a) > 1: a = [a[0], *keys_meant(a[1:], 'win' if system_ else '')]; t = [c, *a]
    if NAT and system_: [(H.chord(k), H.settle(.05, .8)) for k in a[1:]]; return 'ok', 'key'  # for Windows itself, whatever is in front
    NAT and H.listen()  # what the last input has moved can only be told by a bell that was there before it
    if c not in STEPS: return take(c, a, secs)
    if NAT or time.time() - SEEN_AT > 1.5: windows()
    if a and c != 'open' and late(a[0]): windows()
    if MEANWHILE and a and c != 'open':
        try: matching(a[0], windows())
        except Fail: [arrives(n) for n in list(MEANWHILE)]
    if NAT and a and needs_admin(a[0]) and not (c == 'close' and not ((f_ := admin_there()) and (f_.close() or True))): return by_admin([c, *a]) or 'ok', 'admin'  # without the other one there is still the taskbar, which closes any window
    if c == 'type' and len(a) > 3 and a[2] in ('on', 'in', 'into'): a = [*a[:2], *a[3:]]; t = [c, *a]  # type APP TEXT into FIELD
    if WIN and NAT and a and c in ('click', 'double', 'right', 'hover', 'drag', 'scroll', 'type', 'key', 'table'):  # a page that asks whether to leave it keeps the whole window from taking anything
        try: shut_ = [v for v in matching(a[0], EVERY) if v.get('hwnd') and not H.U.IsWindowEnabled(v['hwnd'])]
        except Fail: shut_ = []
        if shut_ and any(v['pid'] == browser_pid() for v in shut_) and stayed(): windows()
    if WIN and NAT and a and c != 'close':  # that finds it for itself
        try: matching(a[0], EVERY)
        except Fail as e: e.code == 'NOT_THERE' and from_tab(a[0])
    had = {v['id'] for v in EVERY}
    if NAT and a: brought('', list(EVERY)); q_ = clean(a[0]).removesuffix('.exe'); STEPPED[:] = [next((BROUGHT[v['id']] for v in EVERY if v['id'] in BROUGHT and (short(v) == q_ or q_ in clean(v['title']))), q_), had, time.time()]  # a step in such a window goes on with the program that has called for it
    target = a[2] if c == 'type' and len(a) > 2 else a[1] if c not in ('type', 'key', 'place') and len(a) > 1 and not re.fullmatch(r'#\d+|\+?\d+,\d+', a[1]) else None; hung = gone = False; anew = []
    if NAT and UNROLLED[1] and len(a) > 1 and c in ('click', 'double', 'right', 'hover', 'scroll', 'type', 'key'):  # a menu hangs open since the last step. Or it did
        try: v_ = matching(a[0], SEEN)[0]; hung = UNROLLED[0] == v_['id'] and H.LAST[0] <= UNROLLED[2]; gone = hung and (never_came(v_, target) if UNROLLED[3] is None else shut_since(v_) and (UNROLLED[3] != 'pressed' or bool(target) and came_by(v_) and not exact(v_, target))) and not (c == 'key' and any(re.search(r'\+|^f\d', str(k).lower()) for k in a[1:])); hung = hung and bool(UNROLLED[1])  # a shortcut is meant for the window itself
        except Fail: pass
    shut_ = False
    if WIN and NAT and NAMING[0] and c in ('type', 'key') and len(a) > 1:  # asked before this step touches anything
        try: shut_ = name_shut(matching(a[0], SEEN)[0]) and (c == 'key' or len(a) == 2 or clean(a[2]) == clean(NAMING[1]))
        except Fail: pass
    popups(a[0], target)
    def done(r):
        q = [*t, r[1]]
        if c in ('click', 'double', 'right') and len(a) > 1 and re.fullmatch(r'#\d+', a[1]): q[2] = marked()[int(a[1][1:]) - 1]['name']; q[-1] = 'mark'  # the number belongs to today's picture
        store(PAST, load(PAST, [])[-79:] + [unsaid(q)]); says = q[3] if c == 'type' and len(q) > 4 else q[2] if c in ('click', 'double', 'right', 'wait') and len(q) > 3 else ''
        if w_ and short(w_) not in BROWSERS: DIARY.append((re.sub(r'\W+', '-', short(w_)).strip('-'), q[:-1], 'cell' if says and (titled(says) or OTHERS_.search(says)) else q[-1]))  # what may be the name of a document or a person ends a run that others could repeat
        return r
    begun = []; begun_in = w_ = None; last_in = H.LAST[0] if NAT else 0
    def go():
        begun.append(1)
        for i in range(3):
            HUNG[0] = w_ if hung else None
            try: return take(c, a, secs)
            except Fail as e:
                HUNG[0] = None
                if hung and w_ and not e.sent and i < 2 and e.code in ('OFF', 'NOT_THERE', 'STALE_REF', 'COVERED') and (shut_since(w_, True) or 'not to be seen' in str(e) and came_by(w_)) and unroll(w_): anew.append(1); continue  # a window came up in the very moment between
                if WIN and NAT and w_ and i < 2 and str(e).startswith(('nothing was pressed', 'it was not put down')) and e.code in ('COVERED', 'NOT_IN_FRONT') and others_front(w_): time.sleep(.1 + .4 * i); continue  # another program has just put a window there: ours to the front again, as a person does it
                if e.code == 'NOT_THERE' and str(e).startswith('no open window matches') and not i and NAT and a and ((r_ := None if c == 'close' else RUNS.get(a[0])) and H.alive(r_.pid) or time.time() - H.LAST[0] < 3):  # it runs, and between its first window and the next there is none for a moment. Or something has just been pressed: the window that this brings up is a target like any other, and is waited for
                    at_ = H.LAST[0]; end = time.time() + (6 if r_ else max(3, secs)); last_ = end + 6
                    while time.time() < end and (not r_ or H.alive(r_.pid)):
                        wanted(); nap(.05, True)
                        if end - time.time() < .1 and end < last_ and started_since(at_ - .3): end += 1  # a program has been started since then, and has no window yet
                        try: matching(a[0], windows()); break
                        except Fail: pass
                    else: raise
                    continue
                if e.code not in ('WINDOW_NOT_FOUND', 'TIMEOUT', 'STALE_REF') or e.sent or i == 2: raise
                time.sleep(.15 if e.code != 'TIMEOUT' else .4); windows()  # it was only busy for a moment, or it closed in this very moment: what is open now?
            finally: HUNG[0] = None
    try:
        if NAT and a and c not in ('open', 'wait'):
            try: w_ = matching(a[0], SEEN)[0]
            except Fail: w_ = None
            if w_ and short(w_) in BROWSERS: surfing()
            while w_ and ASKED.get(w_['id'], L.me()) is not L.me(): wanted(); L.aside(time.sleep, .1)
            if w_ and not foreign(w_): CLAIMED[w_['id']] = L.me()
            for q in (a[0], *(a[a.index('to', 2) + 1:][:1] if c == 'drag' and 'to' in a[2:-1] else ())) if c in ('click', 'double', 'right', 'drag', 'hover', 'scroll') and os.environ.get('PC_HANDS') != 'off' else ():  # one that is folded away has no places: it comes back first
                if w_ and (v := window(q)).get('minimized'): H.front(v['hwnd']); H.settle(.05, .8); windows(); w_ = matching(a[0], SEEN)[0]
            if w_: answers(w_); rested(w_); begun_in = w_['id'], owners(w_); c == 'key' and set(a[1:]) <= {'escape', 'esc'} or under_way(a[0], target)
        if w_ and not UNROLLED[1] and freed(w_) and c == 'key' and only_escapes(t): return done(('ok', 'key'))
        if gone and w_ and c == 'key' and only_escapes(t) and not hangs(w_): UNROLLED[1] = shut_some(UNROLLED[1], len(a) - 1); return done(('ok (nothing was pressed: a window that came up has shut that menu already)', 'key'))
        if gone and w_:
            i = next((i for i, q in enumerate(UNROLLED[1]) if c in ('click', 'right') and q[0] == c and clean(q[2]) == clean(a[1])), None)
            if i is not None: UNROLLED[1] = UNROLLED[1][:i]  # the same one is meant once more: only what lies before it
            if UNROLLED[1] and unroll(w_): anew.append(1)
        named_ = ''
        if shut_ and w_:
            if c == 'key' and clean(a[1]) in ('return', 'enter', 'tab', 'escape', 'esc'):  # that would open the file
                named_ = f' (the field for the name was shut meanwhile, as by every window that comes up: the file is called "{NAMING[1][:60]}", and {a[1]} was not pressed)'; NAMING[0] = None; a = [a[0], *a[2:]]
                if len(a) < 2: return done(('ok' + named_, 'key'))
            elif c == 'type' or not re.match(r'f\d|alt|win|ctrl\+shift\+n$', a[1].lower()): name_again(w_); a = a[:2] if c == 'type' else a; named_ = ' (the field for the name was shut meanwhile, as by every window that comes up: it was opened again first)'
        r = done(go()); r = (r[0] + named_, *r[1:]) if named_ else r; hit_ = c in ('click', 'double', 'right') and w_; x = hit_ and came_between(w_, had); NAT and c in ('click', 'double', 'right', 'drag') and H.settle(.016, .8)
        x = x or hit_ and came_between(w_, had)
        if anew: r = r[0] + ' (a window that came up had shut its menu: that was opened again first)', r[1]
        if NAT and (w_ or SEEN) and (c in ('click', 'right') or UNROLLED[1]):
            try: unrolled(t, w_ or matching(a[0], SEEN)[0], r[1])  # the menu this may have opened
            except Fail: pass
        if w_ and c in ('type', 'key'): names_a_file(w_)  # after a click it may only just be closing: news() looks later
        if x and not (UNROLLED[1] and UNROLLED[1][-1] is t): r = r[0] + f', but in the same moment "{x}" came up there. If this step was not to bring that up, look whether it has arrived', r[1]  # one that only unfolds a menu is done again anyway
        if NAT and a and a[0] not in RUNS and SEEN:
            try: RUNS[a[0]] = H.Held(matching(a[0], SEEN)[0]['pid'])
            except Fail: pass
        if NAT and a and c not in ('open', 'wait'): used(a[0], had, begun_in)
        if NAT and a and a[0] in RUNS: still(RUNS[a[0]].pid, True)  # from here on it is known whether it works, should the next step find it without an answer
        return r
    except Fail as e:
        if said := rescue(a[0], e, redo) if a else None: x = Fail(said, 'RESTARTED', True); x.pid = ENDED[0]; raise x
        if e.sent: raise
        if NAT and e.code == 'COVERED' and 'TrayWnd' in str(e) and w_ and H.LAST[0] <= last_in and H.into_sight(w_['hwnd']): H.settle(.05, .6); windows(); return done(go())  # that place lay behind the taskbar
        if NAT and e.code in ('APP_UNRESPONSIVE', 'ACTION_FAILED') and (c == 'wait' and e.code != 'ACTION_FAILED' or not begun or H.LAST[0] <= last_in): return done(go())  # it has come back in the last moment, and nothing was done in it yet
        windows(); [LEFT.pop(k) for k in list(LEFT)]
        if popups(a[0], target, blocked=True) or late(a[0]): return done(go())
        if names := [f'"{v}"' for v in LEFT.values() if v]: raise Fail(f"{e}\nOpen in front of it, maybe in the way (pc see shows what it says): " + ', '.join(names), e.code)
        raise
def came_between(w, had):  # has a window of another program come up right where something was pressed, in the very moment of it? Then nobody can tell which of the two has got it. HAD: those that were open before
    t, x, y = H.PRESSED_AT; ago = time.monotonic() - t; f = WIN and NAT and ago < .12 and H.foreign(w['hwnd'], x, y) and H.under(x, y)
    if f and f'w-{f}' not in had: return H.known_as(f)
    if WIN and NAT and ago < .12 and UNFOLDED[1] and not hanging(w) and (q := H.fronted(w['pid'], time.time() - ago - .1)): return next((v['title'][:60] or short(v) for v in windows() if v['pid'] == q and v['id'] not in had), 'another window')  # it was pressed in a menu, and whoever comes to the front shuts that, wherever it lies
    return ''
SHOT = [None, None]  # the window and its picture before the last shortcut
ONCE_MORE = lambda k: bool(re.search(r'ctrl|alt|^f\d', k)) and not re.search(r'ctrl\+(shift\+)?(v|x|z|y|d|w|t|n|b|i|u|return|enter|delete|backspace)$|^f5$|alt\+f4', k)  # a shortcut that does no harm when it is pressed twice
def lost_key(w):  # has the last shortcut done nothing at all, though there was time enough? Then it got lost on its way, as happens in the first moments of a window, and is pressed once more
    if as_letter(): return True
    if SHOT[0] != w['id'] or not .7 < time.time() - LAST_KEY[0] < 8 or H.LAST[0] > LAST_KEY[0] + .3 or not there_are(CALLED[1]) <= CALLED[1] or E.popups(w['pid']) or not in_view(w) or H.ask(w['hwnd'], 0, ms=150) is None: return False
    try:
        if seen_change(SHOT[1], look(w)): return False
    except Fail: return False
    one_key(w, LAST_KEY[1], True); return True
def as_letter():  # or has only its letter arrived, as text? That happens to the very first one on a Windows 11 that was just set up: its Notepad asks for ctrl later, when that is up again. The letter is taken out of the text, and the shortcut pressed once more, also when another window came up in between and has the keys now
    t, k, was, g = (*LAST_KEY, None)[:4]; m = re.fullmatch(r'(?:ctrl|alt)\+(?:shift\+)?([a-z0-9])', k or '')
    if not m or m[1] in 'vyz' or not was or not g or time.time() - t > 8 or H.LAST[0] > t + .5 or H.mark(g) != (was[0] + 1, was[1] + 0x10001): return False  # one sign more, right where the cursor was. What is pasted or brought back may look the same
    text, at = H.holds(g) or '', was[1] & 0xFFFF; LAST_KEY[2] = None
    if m[1] not in (text[at:at + 1].lower(), text.replace('\r\n', '\n')[at:at + 1].lower()): return False
    H.take_out(g, at); end = time.time() + .5
    while H.mark(g) != was and time.time() < end: nap(.005)
    if H.mark(g) == was: H.press(H.root(g), k); LAST_KEY[:] = [time.time(), k, None]; CALLED[0] = time.time(); SHOT[:] = [None, None]; return True
    return False
def latin_off():  # the input method that was shut for the keys is open again. A program of this agent that goes on by itself may still need it shut
    on = next((j.lane for j in going() if j.alive and j.lane is not L.me()), None) if GOING else None; H.opened(of=L.me(), to=on)
def keys_meant(words, meta=''):  # Cmd+A, Page_Down, ctrl c: by the names they have here. A name that is only half understood would type a letter into somebody's text. META: which key that is, where it is clear
    import pc_orders as O
    try: got = O.in_a_row(list(map(str, words)), meta)
    except O.Unclear as e: raise Fail(f'nothing was pressed: {e}. Letters, digits and signs are written as they are, the others are return, tab, escape, space, backspace, delete, insert, up, down, left, right, home, end, pageup, pagedown, f1 to f24, with ctrl+, alt+, shift+, {"cmd+" if MAC else "win+"} in front')
    return [re.sub(r'(?<![^+])(enter|esc)$', lambda m: {'enter': 'return', 'esc': 'escape'}[m[1]], k) for k in got]
def one_key(w, k, again=False):
    kept = not WIN and not again and H.to_desktop(k)  # then the command that these keys stand for is pressed by its name
    if kept and not a_dialog(w) and (n := next((x for x in map_of(key_of(w)).get('items', {}).values() if x[3] and H.among(k, [x[3]])), None)): return re.sub(r' \((it says|found by) [^)]*\)', '', press('click', w['id'], ' > '.join([*(s for s, _ in n[2]), n[0]]), 3)[0]) + f' (by its name, "{n[0]}": the desktop keeps {k} for itself)'
    E.PRESSED[:] = [f'key {k.lower()}' if re.match(r'(ctrl|shift)\+|f\d|escape|esc$', k.lower()) else '']  # return, space and alt can press any button
    if w['id'] not in STOOD and time.time() - (load(FIRST, {}).get('ids', {}).get(w['id']) or 0) < 9 and draws_itself(w): ready(w, 3)  # it draws everything itself and has only just come up: a key would be lost, and nobody could tell
    H.front(w['hwnd']); g = H.focus().focus; was_ = H.mark(g); SHOT[:] = [None, None]
    if ONCE_MORE(k.lower()) and not again and in_view(w):
        try: SHOT[:] = w['id'], look(w)  # what it looked like before: whether a shortcut has done anything can be seen from that
        except Fail: pass
    LAST_KEY[:] = time.time(), k.lower(), was_, g
    if k.lower() in ('escape', 'esc'):  # what it closes takes a moment to go, and only then gives the cursor back. Whoever types on at once types into the thing that is closing
        spot_ = lambda: (H.U.GetForegroundWindow(), H.focus().focus, H.focus().flags & 28); was = spot_(); calm_ = H.cls(g).lower().startswith(('_wwg', 'excel7', 'mdiclass', 'paneclassdc')) and not E.popups(w['pid']); H.press(w['hwnd'], 'escape'); end = time.time() + (.05 if calm_ else .35)  # with the cursor in the document itself, and no menu or list hanging out of it, nothing can close and hand it back
        calm = H.Calm()
        while spot_() == was and time.time() < end and not calm.look(.1): nap(.01)  # or until it is proven that there was nothing to close
        return
    if len(k) == 1: H.shut(H.front(w['hwnd']))
    if not H.press(w['hwnd'], k.lower().replace('enter', 'return'), k.lower() == 'alt+f4' and came_up(w)):
        if len(k) > 1: raise Fail(f'there is no key called "{k}" on this keyboard')
        H.signs(H.front(w['hwnd']), k)  # a sign that lies on no key here
    if re.search(r'ctrl|cmd|alt|f\d', k.lower()): CALLED[:] = [time.time(), {v['id'] for v in windows()}]
    if was_ and k.lower() in ('return', 'enter', 'backspace') and H.many_lines(g):  # what is typed next must not overtake it, and a key can get lost while the computer is busy: then once more
        end = time.time() + .5
        while (now := H.mark(g)) == was_ and H.focus().focus == g and time.time() < end: time.sleep(.004)
        if now == was_ and H.focus().focus == g and not again and (k.lower() != 'backspace' or was_[1]): one_key(w, k, True)
    return f'ok, but the desktop keeps {k} for itself, and {short(w)} has not seen it' if kept else None
POPS = {}  # menus and other small windows on top of a program, and when each was first seen
def pops(pid):
    hs = E.popups(pid); now = time.time(); [POPS.pop(h) for h in list(POPS) if h not in hs and (not H.U.IsWindow(h) or H.pid(h)[0] == pid)]; [POPS.setdefault(h, now) for h in hs]; return hs  # the next menu of WinUI comes in the same window as the last one
def hanging(w): return {h for h in pops(w['pid']) if not E.a_hint(h)}  # what hangs open in this program: menus, lists, flyouts. No explanation under the pointer
UNFOLDED = [False, False, set()]  # did the last click only unfold something, or put the cursor on a prompt? Then it may be done once more. Did it go into a menu that hung open, and which menus and lists were open before it?
# Every window that comes up shuts the menu of the one that was in front. Whoever was just told what is in it goes on as if it still hung there: so it is opened again first, by the same steps
UNROLLED = [None, [], 0, False, set()]  # the menu that hangs open: in which window, the steps that have opened it (only such as do nothing else), when the last thing was pressed, whether it was seen open (None: not yet, and nobody has come in between. 'pressed': something in it was pressed that may shut it), and what else hung open before it
HUNG = [None]  # the window whose menu hung open when the step began that is being done now
def only_moves(t): return t[0] in ('hover', 'scroll') or t[0] == 'key' and all(str(k).lower() in ('up', 'down', 'left', 'right', 'home', 'end', 'pageup', 'pagedown') for k in t[2:])
def only_escapes(t): return t[0] == 'key' and {str(k).lower() for k in t[2:]} <= {'escape', 'esc'}
def shut_some(way, n):  # N times escape: each shuts the last one
    for _ in range(n):
        while way and only_moves(way[-1]): way = way[:-1]
        way = way[:-1]
    return way
def unrolled(t, w, role):  # after every step in the window W: does a menu hang open now, and how was it opened?
    way, old = (UNROLLED[1], UNROLLED[4]) if UNROLLED[0] == w['id'] else ([], set()); hand = t[0] in ('click', 'right')
    if not hand and not way: return
    hs = hanging(w); inner = hand and UNFOLDED[1]
    if not inner and not hs - old: way = []  # that one is shut, and what was pressed now lay elsewhere
    if not way: old = UNFOLDED[2]
    opens = hand and len(t) == 3 and t[2][:1] != '#' and (way or not inner or LED[0] or ' > ' in t[2]) and not risk(w, t[2]) and (t[0] == 'right' or role == 'combobox' or UNFOLDED[0] and role != 'tab' or bool((hs - UNFOLDED[2]).intersection(E.open_menus(w['pid']))))
    if opens or way and hs - old and only_moves(t): way = [*way, t]
    elif way and hs - old and only_escapes(t):
        way = shut_some(way, len(t) - 2); end = time.time() + .4
        while WIN and not way and hs - old and time.time() < end: nap(.02, True); hs = hanging(w)  # it fades away
    elif t[0] != 'click' or not hs - old: way = []  # a click after which the menu still hangs there, as on a check mark in it, is never done again
    if opens and not hs - old and H.cls(w['hwnd']) in H.EDGE: way = []
    UNROLLED[:] = (w['id'], way, H.LAST[0], None if opens and not inner and not hs - old and not others_front(w) else 'pressed' if hand and not opens else inner or bool(hs - old), old) if way else (None, [], 0, False, set())
    if way: H.listen(90)  # who comes to the front meanwhile, also while somebody is thinking
    elif hs - old and only_escapes(t): freed(w)
    if WIN and opens and way and (new := hs - UNFOLDED[2] - old) and hs - old - new: len(FURTHER) > 99 and FURTHER.clear(); FURTHER.update({h: (w['id'], way[0], its_names(w, h)) for h in new})
FURTHER = {}  # the menus that have come up behind another one: {menu: (in which window, the step that opens the first one, what is in it)}
def its_names(w, h):
    try: return [c.get('name') for c in E.in_menu(h, w['hwnd']) if c['role'] not in NO_ENTRY]
    except Fail: return []
def alone(w):  # does nothing hang open but a further menu whose first one is gone? No key shuts that, and what is pressed beside it is swallowed: no other menu of its window came up any more, for minutes
    hs = WIN and NAT and FURTHER and hanging(w); return hs if hs and all(FURTHER.get(h, ('',))[0] == w['id'] and its_names(w, h) == FURTHER[h][2] for h in hs) else set()
def freed(w):  # shuts one of these: with the first one open again both go with escape
    if not (hs := alone(w)): return False
    first = next(FURTHER.pop(h)[1] for h in hs)
    try: take(first[0], first[1:], 2)
    except Fail: return False
    end = time.time() + .8
    while len(hanging(w)) <= len(hs) and time.time() < end: nap(.02, True)
    all_shut(w); return True
def never_came(w, target):  # when the last step was over nothing had unfolded, and nobody had come in between. It may have come up since then, or have been shut before anybody saw it: then the thing says of itself that it is folded up, and what is asked for now is nowhere to be seen. Is it to be opened once more?
    if not hangs(w):
        t = UNROLLED[1][-1]; inside = lambda: WIN and bool(m := exact(w, target)) and m['role'] == 'menuitem' and not (m.get('bounds') or {}).get('width')  # Windows Forms says nothing of that, and tells the entries of a menu all the time: as long as it is shut they have no place
        folded = lambda: not (n := exact(w, t[2])) or n['role'] in OPENS and 'collapsed' in (n.get('states') or [])  # or it was found only in a larger window, and that is small again
        try:
            if t[0] == 'click' and target and (inside() or not exact(w, target) and folded()):
                while time.time() - UNROLLED[2] < 1 and not hangs(w): nap(.03, True)
                if not hangs(w) and (inside() or folded()): return True
        except Fail: pass
    if hangs(w): UNROLLED[3] = True
    else: UNROLLED[1] = []
    return False
# The File Explorer gives a file its new name in a little field over the list, and shuts that as soon as another window comes to the front. What stood in it by then is the name from there on. Whoever was just told that the cursor is in it goes on as if it were still there
NAMING = [None, '', 0]  # in which window it was open when the last step was over, what stood in it, and when that was
def names_a_file(w):
    if LAST_KEY[1] in ('return', 'enter', 'tab', 'escape', 'esc') and time.time() - LAST_KEY[0] < 1.5 and H.LAST[0] <= LAST_KEY[0]: NAMING[0] = None  # that shuts it, though maybe not at once. What was pressed since may have opened the next one
    elif WIN and NAT and (f := H.naming(w['hwnd'])): NAMING[:] = w['id'], H.holds(f) or '', time.time()
def name_shut(w): return NAMING[0] == w['id'] and H.LAST[0] <= NAMING[2] and time.time() - NAMING[2] < 120 and not H.naming(w['hwnd'])  # nothing was pressed since, and it is gone
def name_again(w):  # opens it once more, as a person does it. The cursor may lie elsewhere in the window by now, or nowhere, for the field that had it is gone: then the file is clicked first
    said = NAMING[1]; NAMING[0] = None; h = H.front(w['hwnd'])
    for clicked in (False, True):
        try: clicked and take('click', [w['id'], said], 2)
        except Fail: break
        end = time.time() + (.8 if clicked else .05)
        while not H.at_files(h) and time.time() < end: nap(.02)  # the list gets the keys a moment after the click
        if not H.at_files(h): continue
        H.press(H.front(h), 'f2'); end = time.time() + .9
        while not (f := H.naming(h)) and time.time() < end: nap(.03)
        if f and plain(H.holds(f) or '') == plain(said): return
        if f: H.press(h, 'escape'); break  # another file has the cursor
    raise Fail(f'nothing was typed: the field for the name was shut meanwhile, as by every window that comes up, and it does not open again. The file is called "{said[:60]}" now. A file gets a new name so: click it, key f2, type', 'NO_FIELD')
def others_front(w): f = H.root(H.U.GetForegroundWindow()); return bool(f) and f != w['hwnd'] and not H.family(f, w['hwnd'])  # does a window of another program have the keys now?
def hangs(w): return hanging(w) - UNROLLED[4]  # what hangs open beyond what was open before the menu
def came_by(w): return others_front(w) or WIN and H.fronted(w['pid'], UNROLLED[2] - .1)  # .. or has had them since the last press, or right before it?
def torn(w): return WIN and bool(hs := hangs(w)) and (len(hs) < sum(q[0] in ('click', 'right') for q in UNROLLED[1]) or bool(alone(w))) and came_by(w)  # a window came up while one menu hung behind the other: the first one goes, and WinUI leaves the further one behind. No key shuts that any more, and what is pressed beside it is swallowed, until the first one is there again
def shut_since(w, pressed=False):  # is the menu gone that the last steps have opened, though nothing was pressed since? Then somebody else has shut it. PRESSED: whether something was is known already
    return bool(UNROLLED[1]) and UNROLLED[0] == w['id'] and (pressed or H.LAST[0] <= UNROLLED[2]) and time.time() - UNROLLED[2] < 120 and bool(H.U.IsWindowVisible(w['hwnd'])) and (not hangs(w) or torn(w))
def unroll(w):  # opens it once more. Says whether it hangs open now
    way, old = UNROLLED[1], UNROLLED[4]
    for _ in range(2):
        try:
            if hangs(w) and not (sum(q[0] in ('click', 'right') for q in way) < 2 and freed(w)): all_shut(w)  # half of it: pressed once more, that would close it
            for q in way: take(q[0], q[1:], 2); H.settle(.016, .8); pops(w['pid'])
            UNROLLED[:] = w['id'], way, H.LAST[0], True, old
            if hangs(w) and not torn(w): H.listen(90); return True
        except Fail: pass
    UNROLLED[:] = None, [], 0, False, set(); return False
COMING = [0, set()]  # when something was pressed whose name ends with ..., and which windows there were: a dialog is sure to come
def come(most=3):  # whoever types at once would type into what lies behind it
    end = COMING[0] + most
    while time.time() < end and there_are(COMING[1]) <= COMING[1]: nap(.03, True)
    COMING[0] = 0
CALLED = [0, set()]  # when a shortcut was pressed that may bring up a dialog, and which windows there were then
def called_for(w, text):  # Linux and Mac: a whole path right behind a shortcut such as ctrl+shift+s is meant for a window that is not there yet. Where another program shows it (GNOME since 47) the first one takes a second and more, and the path stood in the middle of the letter. -> has a window come up?
    if WIN or '\n' in text or not re.match('~?/.', text) or not re.search(r'(ctrl|cmd)\+(shift\+|alt\+)*[soei]$', LAST_KEY[1]) or w['id'] not in CALLED[1] or w.get('cls') == '#32770' or SHELLS.search(short(w)): return False
    while time.time() - CALLED[0] < 3:
        if (v := windows()) and v[0]['id'] not in CALLED[1] and not foreign(v[0]): return True  # it is there, and in front
        nap(.03, True)
    return False
ANSWERS = {'save', 'open', 'ok', 'yes', 'no', 'replace', 'delete', 'cancel', 'close', 'print', 'insert', 'apply', "don't save", 'export', '保存', '打开', '确定', '是', '否', '取消', '替换', '删除'}
FILED = set()  # the windows of Paint that were opened with a white picture: whatever is drawn there goes into that file with ctrl+s
def drawn(app, svg, o):  # a drawing, with the mouse, in Paint. Says how much of it came out as planned
    # When size and place are known, a white picture is put there first and Paint is opened with it: then neither the window for the size nor the one for saving has to come up
    import pc_draw as D
    by_own('pc draw')
    m = re.match(r'(\d+)[x*](\d+)', o.get('size', '')); m = m and (int(m[1]), int(m[2])); g = blank = None; plans = {}; own = D.own_colours(svg)
    if o.get('save'):  # looked at before anything is drawn
        g = pathlib.Path(o['save']).expanduser(); g = g if g.is_absolute() else pathlib.Path.cwd() / g
        if g.exists(): raise Fail(f'{g} is there already, nothing was drawn')
        if not g.parent.is_dir(): raise Fail(f'there is no folder {g.parent}, nothing was drawn')
    def away():  # the white picture goes again when nothing came of the drawing. Not when something else is in it by now
        try:
            if blank and g.read_bytes() == blank: g.unlink()
        except OSError: pass
    def think():
        try: plans[m] = D.plan(svg, *m)
        except Exception as e: plans[m] = e
    def plan(size):  # thought out while Paint starts
        if size == m and busy.ident: busy.join()
        r = plans.get(size) or D.plan(svg, *size)
        if isinstance(r, Exception): raise r
        return r
    q = clean(app).removesuffix('.exe'); q = load(NAMES, {}).get(q) or KNOWN.get(q) or q; kind = D.painter(q) or (D.Pinta if not WIN and clean(app) == 'paint' else None)
    if not kind and in_svg(app): return as_document(app, svg, o, m, g)
    if kind is D.Pinta:  # it is always given a picture, with all the colours of the drawing on its card
        if not m: b = re.search(r'viewBox\s*=\s*["\'][-\d.]+[ ,]+[-\d.]+[ ,]+([\d.]+)[ ,]+([\d.]+)', svg); r = float(b[1]) / float(b[2]) if b else 1.4; k = H.room(); w_, h_ = k[2] - 420, k[3] - 270; m = (round(min(w_, h_ * r)), round(min(h_, w_ / r))); o = {**o, 'size': f'{m[0]}x{m[1]}'}
        g = g or TMP / f'drawing-{int(time.time() * 1000)}.png'; think(); r = plans[m]
        if isinstance(r, Exception): raise r
        own = list(dict.fromkeys(x[1] for x in r['ops'] if x[0] in ('pen', 'bucket')))
    busy = threading.Thread(target=think, daemon=True); m and m not in plans and busy.start()
    if m and g and g.suffix.lower() == '.png' and 0 < m[0] * m[1] < 60_000_000 and kind:  # a window named by its number or title is drawn in as it is. Any other kind of file is left to the window for saving, for Paint has questions about some of them
        own = own[:m[0] // 12]; white = D.empty(*m, own)
        try: f = open(g, 'xb')  # x: never over a file that has come up meanwhile
        except FileExistsError: raise Fail(f'{g} is there already, nothing was drawn') from None
        except OSError: f = None  # Paint may be allowed to write there all the same
        try:
            if f:
                with f: f.write(white)
                blank = white
        except OSError: g.unlink(missing_ok=True)
    E.SAFE[0] = True  # nothing that is pressed here opens the list that freezes Paint, but for the window of colours, which says so itself
    try: r = painted(app, svg, o, m, g, blank, away, plan, own if blank else ())
    except BaseException: away(); raise
    finally: E.SAFE[0] = False
    if r is None: away(); return drawn(app, svg, {**o, 'again': True})  # Paint had frozen
    return r
def in_svg(app):  # does this program keep its own documents as SVG? Inkscape does
    import pc_inside as I
    try: w = next(iter(matching(app, windows())), None)
    except Fail: w = None
    n = None if w else pick(start_apps(), app) or pick(start_apps(True), app); exe = H.file_of(w['pid']) if w else H.aimed(n['id'])[0] if n else on_disk(clean(app))
    return bool(exe) and I.takes_svg(exe)
def as_document(app, svg, o, m, g):  # there the drawing is no picture of the SVG but the SVG itself: nothing has to be drawn, and every shape in it stays one that can be changed
    import xml.etree.ElementTree as X
    t = svg.strip(); top_ = re.search(r'<svg\b[^>]*>', t); size_ = lambda k: (v := re.search(rf'\s{k}\s*=\s*["\']([\d.]+)(?:px)?["\']', top_[0])) and float(v[1])
    if not top_: raise Fail('that is no SVG: it has no <svg ..>. Nothing was drawn')
    was = size_('width'), size_('height'); b = re.search(r'viewBox\s*=\s*["\'][-\d.]+[ ,]+[-\d.]+[ ,]+([\d.]+)[ ,]+([\d.]+)', top_[0]); new_ = top_[0]
    for k, v in (('xmlns', 'http://www.w3.org/2000/svg'), *([('xmlns:xlink', 'http://www.w3.org/1999/xlink')] if 'xlink:' in t else [])):
        if not re.search(rf'\s{k}\s*=', new_): new_ = f'<svg {k}="{v}"' + new_[4:]
    if want_ := m or not all(was) and b and (float(b[1]), float(b[2])):  # without a size of its own a program takes the one of a sheet of paper
        if not b and all(was): new_ = f'<svg viewBox="0 0 {was[0]:g} {was[1]:g}"' + new_[4:]
        new_ = f'<svg width="{want_[0]:g}" height="{want_[1]:g}"' + re.sub(r'\s(width|height)\s*=\s*("[^"]*"|\'[^\']*\')', '', new_[4:])
    t = t[:top_.start()] + new_ + t[top_.end():]
    try: root = X.fromstring(t)
    except X.ParseError as e: raise Fail(f'that SVG cannot be read, so nothing was drawn: {e}') from None
    kinds = [x.tag.rpartition('}')[2] for x in root.iter() if isinstance(x.tag, str)]; n = sum(k in ('path', 'rect', 'circle', 'ellipse', 'line', 'polyline', 'polygon', 'text', 'image', 'use') for k in kinds)
    if not n: raise Fail('there is nothing to draw in that')
    f = g if g and g.suffix.lower() == '.svg' else TMP / f'{g.stem if g else "drawing"}-{int(time.time() * 1000)}.svg'
    with open(f, 'x', encoding='utf-8') as h: h.write(t + '\n')
    opened([app, str(f)]); w = window(app); o.get('place') and placed(w['id'], o['place'])
    print(f'drawn: {n} shapes, open in {short(w)} as {f.name}, and each can be changed there' + (f'. saved: {f}' if f == g else ''))
    if g and f != g: print(saved(app, str(g)))
    if not g: print(f'Its file is {f}: save {short(w)} FILE puts it where it belongs')
    return 0
def painted(app, svg, o, want, g, blank, away, planned, own=()):  # OWN: the colours on the card below the picture
    import pc_draw as D; t0 = time.time(); tall = (want[0] + D.SIDE, want[1] + D.CARD) if own else want
    def paint(new=False, file=None):  # FILE: the white picture to draw on
        if new or file or app not in OPENED or not H.U.IsWindow(OPENED[app]['hwnd']):
            before = {w['id']: w['title'] for w in windows()}; at = time.time()
            try: w = None if new or file else matching(app, windows())[0]
            except Fail: w = None
            if not w:  # the window is told by the name of the file, or by being new: what is open in Paint already may be the person's
                opened([app, str(file)] if file else [app]); w = OPENED.get(app) or window(app)
                if short(w) == 'mspaint':
                    fresh_ = lambda named: next((v for v in sorted(windows(), key=lambda v: v['id'] in before) if short(v) == 'mspaint' and before.get(v['id']) != v['title'] and (named or v['id'] not in before) and (not named or clean(file.stem) in clean(v['title']))), None); end = time.time() + 3
                    while not (v := fresh_(bool(file))) and time.time() < end: time.sleep(.02)
                    w = v or fresh_(False)
                    if not w: raise Fail('Paint did not open a window of its own for this drawing')
                    OPENED[app] = w; RUNS[app] = H.Held(w['pid']); is_ours(w['pid'], at, w['id'])
        else: w = OPENED[app]
        if not D.painter(short(w)): raise Fail(f'pc draw knows {"Paint and Pinta" if WIN else "Pinta (" + ("brew install --cask pinta" if MAC else "sudo apt install pinta, or flatpak install flathub com.github.PintaProject.Pinta") + ")"} and Inkscape only. In {short(w)} choose the tool with pc click and draw with pc drag')
        file and FILED.add(w['hwnd']); o.get('place') and placed(w['id'], o['place']); H.front(w['hwnd']); end = time.time() + (2.5 if WIN else 9)
        while True:  # its window is there before the picture in it
            try:
                p = hand(w)
                if not file or tuple(p.size) == tall or time.time() > end: return p
            except Fail:
                if time.time() > end: raise
            time.sleep(.03)
    def hand(w): return D.painter(short(w))(E, H, w['hwnd'], Fail, lambda n: own_press('click', next(v for v in windows() if v['hwnd'] == w['hwnd']), n, {}), lambda n, t: fill(next(v for v in windows() if v['hwnd'] == w['hwnd']), n, t), tall)
    p = paint(file=g if blank else None); written_on = lambda: len(set(p.picture().resize((60, 60)).tobytes())) > 1
    if own and tuple(p.size) == tall: p.card = D.card(*want, own); p.rest(); p.until(lambda: p.shows(*p.at(p.card[own[0]]), D.rgb(own[0]), 1), 1.5)
    elif blank: p.rest(); p.until(lambda: not written_on(), 1.5)
    elif written_on() or p.scale < .3 or p.h in FILED: p = paint(True)  # there is something on it already: that stays, this gets a window of its own
    m = re.match(r'(\d+)[x*](\d+)', o.get('size', ''))
    if m: W, T = int(m[1]), int(m[2])
    else:
        b = re.search(r'viewBox\s*=\s*["\'][-\d.]+[ ,]+[-\d.]+[ ,]+([\d.]+)[ ,]+([\d.]+)', svg); r = float(b[1]) / float(b[2]) if b else 1.4; T = min(p.view['height'] - 60, 900); W = round(T * r)
        if W > p.view['width'] - 60: W = p.view['width'] - 60; T = round(W / r)
    all_ = T + D.CARD * bool(p.card); wide = W + D.SIDE * bool(p.card); grown = ''
    if (wide > p.view['width'] - 20 or all_ > p.view['height'] - 20) and not o.get('place') and (was := H.grow(p.h)): p.rest(); grown = '. Its window was made large for that: place=left,top,width,height keeps it in its place'  # a small window shows only a part of the canvas
    if tuple(p.size) != (wide, all_): p.card = {}; p.resize(W, T)
    for _ in range(6 if blank else 0):  # a picture from a file may be shown smaller than it is, although there is room for it: strokes are finer at full size
        if p.scale > .99 or wide > p.view['width'] or all_ > p.view['height']: break
        was = p.scale; p.zoom(True); H.settle(); p.rest()
        if p.scale <= was: break
    if p.image['width'] > p.view['width'] or p.image['height'] > p.view['height']:
        for _ in range(6):
            p.zoom(False); H.settle(); p.rest()
            if p.image['width'] <= p.view['width'] and p.image['height'] <= p.view['height']: break
    plan = planned(p.bare()); ops = plan['ops']; t1 = time.time()
    if not any(x[0] in ('stroke', 'fill') for x in ops): raise Fail('there is nothing to draw in that: ' + '; '.join(plan['notes'][:4]))
    p.pause = lambda: wanted() or L.several() and L.TURN.wanted() and L.TURN.held() > .4 and (p.sync(), L.aside(lambda: None), True)[2]  # the last stroke is on the canvas, so nothing is on its way that could get lost
    try: p.run(ops)
    except Fail as e:
        if said := rescue(app, e, lambda p: True):
            if o.get('again'): raise Fail(f'{said}. It was the second time, so the drawing was given up') from None
            print(f'({said}; drawing it again)'); OPENED.pop(app, None); return None
        raise
    ok = p.right(ops)
    if p.card:  # the card is cut off
        p.resize(W, T); p.card = {}
        if tuple(p.size) != (W, T): raise Fail('the strip with the colours below the picture could not be cut off')
    at = str(TMP / f'shot-{int(time.time() * 1000)}.png'); p.picture().save(at, compress_level=1); n = sum(x[0] == 'stroke' for x in ops); f = sum(x[0] == 'fill' for x in ops)
    print(f'drawn on {p.size[0]} x {p.size[1]}: {n} strokes and {f} fills in {time.time() - t1:.1f} s ({time.time() - t0:.1f} s in all), {ok:.1f}% as planned{grown}. Picture: {at}' + (f'\nleft out: {"; ".join(plan["notes"][:6])}' if plan['notes'] else ''))
    if o.get('save'):
        def stamp():
            try: s = g.stat(); return s.st_size, s.st_mtime_ns
            except OSError: return None
        first = stamp(); seen = [first, time.time()]; d = None; twice = False
        if g.exists() and not blank: raise Fail(f'{g} is there already, nothing was saved')
        def there():  # is it written, to the end? Only its size and time are asked at first: whoever holds it open while Paint wants to write is in the way
            if (s := stamp()) != seen[0]: seen[:] = s, time.time()
            calm = time.time() - seen[1]
            if not s or not s[0] or s == first or calm < .06: return False
            try: b = g.read_bytes()
            except OSError: return False
            return b != blank and (b[-8:] == b'IEND\xaeB`\x82' or calm > (.6 if g.suffix.lower() == '.png' else .15))
        w = next(w for w in windows() if w['hwnd'] == p.h); H.press(p.h, 'ctrl+s'); at_ = time.time(); end = at_ + 8
        while not (ok_ := there()) and time.time() < end:
            wanted()
            if not d and (d := next((v for v in windows() if v['pid'] == w['pid'] and v['hwnd'] != p.h and v['cls'] == '#32770'), None)): away(); first = None; put_text(d, str(g)); H.press(d['hwnd'], 'return')  # it asks where to
            elif blank and not d and not twice and seen[0] == first and time.time() - at_ > 1.5 and not H.stuck(p.h, 100):  # keys do get lost, and saving twice does no harm. Not while Paint is still busy with the first
                twice = True
                try: H.press(p.h, 'ctrl+s')
                except Fail: pass  # the first one may have done it all the same
            time.sleep(.02)
        if not ok_: news(set(), app); raise Fail(f'{g} was not written' if d or blank else 'the window for saving did not come up')
        print(f'saved: {g}, {g.stat().st_size} bytes')
    return 0 if ok > 93 else 1
def tabled(app, rows):  # a whole table from the cell with the cursor on, all at once: every row in quotes, its cells parted by |
    grid = [r.split('|') for r in rows]; w = window(app)
    if not rows: raise Fail('pc table APP "a|b|c" "1|2|3": every row in quotes')
    if NAT and os.environ.get('PC_HANDS') != 'off':
        g, n = cursor(w); end = time.time() + 2.5
        while g and H.cls(g).lower().startswith('excel') and (n or {}).get('role') != 'cell' and time.time() < end: lend(time.sleep, .06); H.front(w['hwnd']); g, n = H.focus().focus, E.focused()  # it has only just come up
        first = (n or {}).get('name') or ''; m = re.fullmatch(r'"?([A-Z]{1,3})(\d+)"?', first)
        if (n or {}).get('role') == 'cell' and m:
            col = lambda k: (col((k - 1) // 26) if k > 26 else '') + chr(65 + (k - 1) % 26); at = sum((ord(ch) - 64) * 26 ** i for i, ch in enumerate(reversed(m[1]))); y, x = max(((i, j) for i, r in enumerate(grid) for j, v in enumerate(r) if v.strip()), default=(0, 0)); last = f'{col(at + x)}{int(m[2]) + y}'
            at = E.cell(n['ref_id'], 'where'); end_at = at and (at[0] + y, at[1] + x); had = at and held(end_at, .1); want = grid[y][x].strip()
            def there(): v = (at and held(end_at, .1) or '').strip(); return bool(v) and (v != (had or '').strip() or want.startswith('=') or same_words(v) == same_words(want))
            for _ in range(2):  # the shortcut can get lost. The same table twice in the same place is still one table
                if not H.paste(w['hwnd'], '\n'.join('\t'.join(r) for r in grid), there, 1.2, lambda had={v['id'] for v in windows()}: sorry(w, had)): break
                if there(): return f'ok, {first} to {last}'
            else: raise Fail(f'the table did not get in: {last} is empty', sent=True)
        if short(w) == 'gnumeric' and hasattr(H, 'S'):  # it completes what is typed from the cells above, and makes January out of Jan. What is pasted stays as it is
            from html import escape; rows_ = ''.join('<tr>' + ''.join(f'<td>{escape(v.strip())}</td>' for v in r) + '</tr>' for r in grid)
            if r := H.paste(w['hwnd'], '\n'.join('\t'.join(r) for r in grid), more={'text/html': f'<html><body><table>{rows_}</table></body></html>'.encode()}): H.settle(.05, .6); return f'ok, {len(grid)} rows' + ('' if r == 'taken' else not_seen(w, grid, .5))
        return by_keys(app, w, grid)
    for r in grid:  # no such cells here: one after the other
        for i, v in enumerate(r):
            v and typing(app, v)
            take('key', [app, 'tab' if i < len(r) - 1 else 'return'], 3)
    return 'ok (cell by cell)'
TICKS = {**dict.fromkeys(('yes', 'true', 'on', 'x', '\u2713', '\u2714', '\u662f', 'ja', 'oui', 's\u00ed', 'si', 'sim', '\u0434\u0430'), True), **dict.fromkeys(('no', 'false', 'off', '\u5426', 'nein', 'non', 'n\u00e3o', '\u043d\u0435\u0442'), False)}
def not_seen(w, grid, share):  # what the window does not show of a table that has just gone in, when that is more than this SHARE of it
    texts = [v.strip() for r in grid for v in r if len(same_words(v)) > 2 and clean(v) not in TICKS]
    miss = texts; seen = ''
    for look_ in (lambda: [f"{c.get('name')} {c.get('value')}" for c in tree(w)], lambda: [x['name'] for x in reads(w) if not x.get('part')]):  # what the program tells itself is quick to ask. The picture is only read when that is not enough
        try: seen += ' ' + same_words(' '.join(look_()))
        except Fail: pass
        miss = [v for v in texts if same_words(v) not in seen and same_words(v)[:max(5, len(v) // 3)] not in seen and not any(len(same_words(p)) > 3 and same_words(p) in seen for p in v.split())]  # a narrow column cuts them off
        if not miss: break
    return f'; not to be read in the window now: {", ".join(repr(v[:30]) for v in miss[:6])}. Look whether they arrived' if miss and len(miss) > len(texts) * share else ''
def by_keys(app, w, grid):  # the tables of all other programs, as a person fills them: a text, tab, a text, tab. What each cell holds is not asked one by one, the picture shows it at the end
    from unicodedata import bidirectional
    h = w['hwnd']; mine = {v['id'] for v in EVERY}; word = H.cls(H.focus().focus).lower().startswith('_wwg') or MAC and re.search('microsoft word|libreoffice writer', f"{w['app_name']} {w['title']}".lower()) or not WIN and E.line_in_cell(); small = 60 * H.U.GetDpiForWindow(h) / 96; text_in = H.focus().focus; first = None; blind = moves = False; ticked = []
    def place():  # where the cursor stands on the screen: many grids move a small field from cell to cell, others only the line that blinks. (0, 0) where they do not tell
        f = H.focus(); x, y, _, t = H.frame(f.focus) if f.focus else (0, 0, 0, 0); return (f.focus, x, y) if 0 < t < small else (f.focus, x + f.rect.left, y + f.rect.top) if f.rect.left or f.rect.top else (f.focus, 0, 0)
    def rest(most=.6):  # until it has dealt with everything that was typed: its thread has nothing to do any more
        end = time.time() + most; n = H.toil(h); quiet = time.time()
        while time.time() < end and time.time() - quiet < .012: time.sleep(.004); m = H.toil(h); quiet = quiet if m - n < .0004 else time.time(); n = m
    def on(key):  # the next cell
        nonlocal blind, moves
        rest(); was = place(); H.tap(h, key); end = time.time() + (.8 if moves else .15 if was[1] or was[2] else .03)  # where it has been seen to go on once it is waited for: what is typed too early lands in the cell before
        while ((now := place()) == was or was[1] and not now[1]) and H.is_front(h) and (time.time() < end or moves and WORK.still(w) < .1 and time.time() < end + 5): time.sleep(.004)  # between two cells the grid itself has the cursor for a moment, and it stays where it is as long as the program is at work
        if now != was: rest(); now = place()
        moves = moves or bool(now[1]) and now != was; blind = blind or now == was or not now[1]; return was, now
    def stopped(y, x):  # something has come up in front, mostly a complaint about what was typed last
        v = next((v for v in windows() if v['is_focused']), None); c = tree(v) if v and v['pid'] == w['pid'] else []; q = v and question(v, c)
        raise Fail(f'stopped in row {y + 1}, cell {x + 1} ("{grid[y][x][:40]}"): ' + (q[0] if q else f'"{v["title"][:60]}" came to the front' if v else 'the window is not in front any more') + '. What stands before it is done', sent=True)
    def tick(v):  # a box to tick in this cell. False: there is none
        want = TICKS[clean(v)]; n = E.focused(); box = lambda n: n and (n['role'] in ('checkbox', 'switch', 'radiobutton') or 'Toggle' in (n.get('available_actions') or []))
        if n and not box(n) and n['role'] in ('cell', 'dataitem', 'group', 'custom', 'option', 'table') and n.get('ref_id'):  # the box lies in the cell, or this is the whole grid with all its boxes: then the one where the cursor stands
            x, y = place()[1:]; o = n.get('bounds') or {}; one = o.get('height', 0) < small; near_ = lambda b: b.get('width') and abs(b['y'] + b['height'] / 2 - y - small / 4) < small / 3 and -small / 2 < b['x'] + b['width'] / 2 - x < 6 * small
            rest(); all_ = [c for c in E.inside(n['ref_id'], most=400) if box(c)]; n = next((c for c in all_ if 'focused' in (c.get('states') or [])), None) or min((c for c in all_ if one or x and near_(c.get('bounds') or {})), key=lambda c: abs(c['bounds']['x'] - x), default=n)
        if box(n):
            if bool({'checked', 'pressed', 'selected'} & set(n.get('states') or [])) != want: H.tap(h, 'space')
            return True
        f = H.focus()
        if f.focus == text_in or not first or not (f.rect.left or f.rect.top): return False  # letters go in here as in the other cells
        x, y = place()[1:]; look_ = lambda: H.region(max(x - 60, 0), max(y - 8, 0), 120, int(small / 2))  # the field for text is not here: a grid that draws its boxes itself. A new row begins with an empty one
        if want:
            was = look_(); H.tap(h, 'space'); end = time.time() + .4
            while look_() == was and time.time() < end: time.sleep(.01)
            ticked.append(look_() != was)
        return True
    for y, r in enumerate(grid):
        for x, v in enumerate(r):
            wanted(); v = v.strip(); last = x == len(r) - 1
            if not H.is_front(h): stopped(y, x)
            first = first or place()
            if v:
                if clean(v) not in TICKS or not tick(v): word and not WIN and E.put_in(v) or H.signs(h, v)
                H.ask(H.focus().focus or h, 0, ms=400)
            if word and not WIN and last and y == len(grid) - 1: break  # tab in the very last cell would add a row
            was, now = on('right' if word and not WIN and v and not any(bidirectional(ch) in ('R', 'AL') for ch in v) else 'tab' if not last or word else 'return')  # in a letter a tab also has the last word corrected, and salad becomes Salad. The arrow leads on from the end of the text just as well, but the other way round in Arabic
            if last and not word and len(r) > 1 and now[1] and first[1]:
                k = 0
                while abs(now[2] - was[2]) < 4 and now[1] > was[1] and k < 40 and H.is_front(h): was, now = on('tab'); k += 1  # this grid has more columns than the table
                if now[1] == was[1] != first[1] and now[2] > was[2]: [H.tap(h, 'left') for _ in r[1:]]  # return has gone straight down here: back to the first column
    H.settle(.05, .6)
    if {v['id'] for v in windows()} - mine and not H.is_front(h): stopped(len(grid) - 1, len(grid[-1]) - 1)
    return f'ok, {len(grid)} rows (cell by cell)' + (f', {sum(ticked)} boxes ticked' if ticked else '') + ('. A box to tick did not change: look at them' if ticked and not all(ticked) else '') + not_seen(w, grid, .12 if blind else .5)
def scrolled(app, way='down', much=None, over=None):  # where the pointer is of no use the middle of the window is taken, or OVER: a point, or something by its name
    by_own('pc scroll', 'Use keys: pagedown, or cmd+down on a Mac')
    ways = {'up': 1, 'down': -1, 'left': -1, 'right': 1, 'in': 1, 'out': -1, 'top': 200, 'bottom': -200}; far = way in ('top', 'bottom'); much = str(much or (1 if way in ('in', 'out') else 5))
    if way not in ways or not re.fullmatch(r'\d+', much): raise Fail('pc scroll APP up|down|left|right|top|bottom [5], or in|out [1] for larger and smaller')
    w = window(app); b = w['bounds']; x, y = int(b['x'] + b['width'] / 2), int(b['y'] + b['height'] / 2)
    if over: w, (x, y), _ = place_of(app, over)
    new_ = WIN and NAT and not far and (others_front(w) or H.fronted(w['pid'], time.time() - .5))  # a window has just come up there. One of 32 times nothing came of the wheel then, though that window had not got it either: so it is looked at, and done once more
    if new_: H.front(w['hwnd']); H.settle(.03, .4)
    def pic(rest=False):
        try: return (unmoved(w, .6) if rest else look(w)) if far or new_ else None
        except Fail: return None
    for i in range(12 if far else 2 if new_ else 1):  # a long text goes on after so many notches: once more, until nothing moves any more
        was = pic(far and i > 0); H.wheel(w['hwnd'], x, y, ways[way] * (1 if far else int(much)), way in ('left', 'right'), ('ctrl',) if way in ('in', 'out') else ()); H.settle(); end = time.time() + .4; went = False
        while was is not None and not went and time.time() < end: wanted(); now_ = pic(); went = now_ is not None and seen_change(was, now_); went or lend(time.sleep, .03)
        if new_ and (went or was is None): return 'ok'
        if new_: continue
        if not went: return 'ok' if i or was is None else f'ok, but nothing has moved: that is the {way} already, or something else there has to be scrolled'
    return 'ok, but nothing has moved there' if new_ else f'ok, but something was still moving at the end: the {way} may be further on'
KEEP_NOT = {"don't save", 'no', 'discard', 'discard changes', 'close without saving', 'quit without saving', 'ohne speichern schließen', 'schließen ohne speichern', 'fermer sans enregistrer', 'cerrar sin guardar', 'chiudi senza salvare', 'fechar sem salvar', '不保存直接关闭', '关闭而不保存', '保存せずに閉じる', 'nicht speichern', 'nein', 'ne pas enregistrer', 'non', 'no guardar', 'não salvar', 'non salvare', '不保存', '否', '儲存しない', '保存しない', '저장 안 함', '아니요', 'не сохранять', 'нет'}
BACK_ = {'cancel', 'abbrechen', 'annuler', 'cancelar', 'annulla', 'annuleren', '\u53d6\u6d88', '\u30ad\u30e3\u30f3\u30bb\u30eb', '\ucde8\uc18c', '\u043e\u0442\u043c\u0435\u043d\u0430'}
def painted_not(v):  # the same button where a program draws its question itself (Blender): only beside one that says Cancel, or below a line that asks
    seen = [x for x in [*reads(v), *again_read(v, "Don't Save")] if not x.get('part')]; no = {same_words(x) for x in KEEP_NOT if len(x) > 3 or re.search(f'[{EAST}]', x)}; u = unit(v)
    return next((x for x in seen if same_words(x['name']) in no and any(abs(y['at'][0] - x['at'][0]) < 320 * u and (clean(y['name']) in BACK_ and abs(y['at'][1] - x['at'][1]) < 60 * u or str(y['name']).strip()[-1:] in '?？' and 0 < x['at'][1] - y['at'][1] < 160 * u) for y in seen)), None)
def keeps_not(v, asks=True):  # the button that throws away what was not saved. ASKS: this window has come up to ask. In that of the program itself it only counts beside one that says Cancel: VS Code has a Discard Changes that puts the file itself back
    t = [n for n in tree(v) if n['role'] == 'button' and n.get('name')]; mid = lambda n: (n['bounds']['x'] + n['bounds']['width'] / 2, n['bounds']['y'] + n['bounds']['height'] / 2); u = unit(v)
    return next((n for n in t if n.get('ref_id') and (clean(n['name']) in KEEP_NOT or n.get('aid') == 'DontSaveButton') and (asks or any(clean(m['name']) in BACK_ and abs(mid(m)[0] - mid(n)[0]) < 420 * u and abs(mid(m)[1] - mid(n)[1]) < 160 * u for m in t))), None)
def shuts_all(v):  # the terminal of Windows asks whether all of its tabs are to be closed: that is what was asked for. The button that says so stands left of the one that goes back, in one row. Beside its tabs there is another pair with these names
    t = [n for n in tree(v) if n['role'] == 'button' and n.get('ref_id') and n.get('bounds')] if short(v) == 'windowsterminal' else []; b = [n['bounds'] for n in t if n.get('aid') == 'CloseButton']
    return next((n for n in t if n.get('aid') == 'PrimaryButton' and (o := n['bounds'])['width'] > 60 and any(c['y'] == o['y'] and o['x'] < c['x'] < o['x'] + 2 * o['width'] for c in b)), None)
def closed_from_bar(w):  # one that runs with more rights takes no word from here. The taskbar closes it for a person, and for us: its button, the right one, and the last entry
    bar = of_windows('taskbar'); q = clean(w['title']); b = [c for c in E.tree(bar['hwnd']) if c['role'] == 'button' and (m := re.match(r'(.{2,}?) - 1 \w', c.get('name') or '')) and (clean(m[1]) in q or q in clean(m[1]))]
    if len(b) != 1: raise Fail(f'"{w["title"][:60]}" runs as administrator: the person closes it', 'PERM_DENIED')
    own_press('right', bar, b[0], {'button': 'right'}); end = time.time() + 3; list_ = lambda: (f := H.root(H.U.GetForegroundWindow())) and f != bar['hwnd'] and H.cls(f).startswith('Windows.UI.Core') and f
    while not list_() and time.time() < end: nap(.04, True)
    H.settle(.1, .8); f = list_(); t = next((c for c in E.tree(f) if c.get('aid') == 'Close' and c.get('ref_id')), None) if f else None  # by the name that it has inside Windows, in every language
    if not t: raise Fail(f'"{w["title"][:60]}" runs as administrator: the person closes it', 'PERM_DENIED')
    E.act(t['ref_id'], 'press'); end = time.time() + 4
    while H.U.IsWindow(w['hwnd']) and H.U.IsWindowVisible(w['hwnd']) and time.time() < end: nap(.05, True)
    if H.U.IsWindow(w['hwnd']) and H.U.IsWindowVisible(w['hwnd']): raise Fail(f'"{w["title"][:60]}" is still open', sent=True)
    return 'ok, from the taskbar: it runs as administrator'
def lets_go(v):  # the button that goes on with closing, whatever has not been done: Yes in "Really quit?", where No means stay. "Save it first?" asks the other way round
    t = tree(v); b = {clean(n['name']): n for n in t if n['role'] == 'button' and n.get('ref_id') and n.get('name')}; says = clean(f'{v["title"]} ' + ' '.join(str(n.get('name') or '') for n in t if n['role'] in ('statictext', 'textarea', 'dialog')))
    return next((b[x] for x in ('quit anyway', 'close anyway', 'exit anyway', 'quit', 'exit', 'leave', *(('yes', 'ok') if re.search(r'\b(quit|exit|leave|close|abandon|discard|lose|lost)\b', says) and not re.search(r'\bsav(e|ing)\b', says) else ())) if x in b), None) if len(b) > 1 else None
def closed(app, discard=False):  # a window that came up during the work. What is not saved in it is only thrown away when that was said
    by_own('pc close', 'Use the keys of the program, for example cmd+w on a Mac'); q = n = None
    try: w = matching(app, windows())[0]  # one that has no window any more is not waited for
    except Fail as e:
        if e.code != 'NOT_THERE' or not (n := tab_named(app)): raise
        w, n = n
    if r := shut_tabs(w, n, app, discard): return r
    if discard and w.get('cls') == '#32770' and not WIN and short(w) == clean(app) and H.U.IsWindowEnabled(main_of(w)['hwnd']): w = main_of(w)  # the program, and not the word of welcome that lies in front of it
    if (own := next((v for v in windows() if v['id'] in owners(w)), None)) and blocks(w) and keeps_not(w):  # a question about saving is open. The one from the last time, or has the person just closed something of their own?
        k = clean(app).removesuffix('.exe'); was = USED.get(k, (None,))[0]
        if was in (own['id'], w['id']) or k in re.split(r' [-|\u2013\u2014] ', bare_title(own))[0] or not USED and own['id'] in load(STARTED, {}): q, w = w, own  # nothing is remembered yet right after the very first call: then it counts that pc has opened this very window itself. That it has started the program says nothing: the person may have opened a letter of their own in it
        elif not (w := next((v for v in windows() if v['id'] == was), None)): raise Fail(f'"{own["title"][:60]}" asks something, and that is not the window that was worked in. Name the one to close by its title')
    h = w['hwnd']
    if not came_up(w): raise Fail(f'"{w["title"][:60]}" was open before the work began: the person closes it')
    if not RAISED and H.above(h): return closed_from_bar(w)
    for v in sorted((v for v in windows() if discard and not q and v['id'] != w['id'] and w['id'] in owners(v) and blocks(v) and came_up(v)), key=lambda v: -len(owners(v))):  # what waits over it for an answer goes first: as long as that is there the window takes nothing
        H.U.PostMessageW(v['hwnd'], 16, 0, 0); until = time.time() + 1.5
        while H.U.IsWindow(v['hwnd']) and H.U.IsWindowVisible(v['hwnd']) and time.time() < until: nap(.03, True)
    had = {v['id'] for v in EVERY if v is not q and v['id'] != (q or {}).get('id')}; q or H.U.PostMessageW(h, 16, 0, 0); begun = time.time(); end = begun + 5; asked = begun + .25 * (not q); pace = Pace(); drawn_ = not q and draws_itself(w)
    def its(v): o = owners(v); return blocks(v) and w['id'] in o or v['id'] not in had and not any(x['id'] in o for x in EVERY if x['pid'] == w['pid'])  # the person may have closed another document of this program just now, and that one asks too
    while time.time() < end and H.U.IsWindow(h) and H.U.IsWindowVisible(h):
        nap(.04, True)
        if time.time() < asked and not any(v['id'] not in had and v['pid'] == w['pid'] for v in windows()) or pace.left(w['pid'], {v['id'] for v in EVERY}): continue  # a question that has come up is answered at once
        v = next((v for v in windows() if v['pid'] == w['pid'] and v['hwnd'] != h and (H.U.GetWindow(v['hwnd'], 4) or v.get('cls') == '#32770') and its(v)), None) or next((v for v in windows() if v['hwnd'] == h), None)
        if not v: break
        try:
            if v['hwnd'] == h and (n := shuts_all(v)): E.act(n['ref_id'], 'press'); end = time.time() + 4; nap(.1, True); continue
            n = pace.read(lambda: discard and v['hwnd'] != h and lets_go(v) or keeps_not(v, v['hwnd'] != h), {v['id'] for v in EVERY})
        except Fail: continue  # it is just closing
        if not n and drawn_ and v['hwnd'] == h and time.time() - begun > .5:
            drawn_ = False; end = max(end, time.time() + 3)
            if (x := painted_not(v)) and not discard: n = x
            elif x: spot(v, *x['at']); H.settle(); continue
        if n and discard: own_press('click', v, n, {}); H.settle(); asked = time.time() + .5; had = {v['id'] for v in windows()}
        elif n: raise Fail(f'"{w["title"][:60]}" asks whether to save. pc close {app} discard throws it away; or save it first', sent=True)
    if H.U.IsWindow(h) and H.U.IsWindowVisible(h): raise Fail(f'"{w["title"][:60]}" is still open', sent=True)
    return 'ok'
PLACES = {'full': (0, 0, 1, 1), 'left': (0, 0, .5, 1), 'right': (.5, 0, .5, 1), 'top': (0, 0, 1, .5), 'bottom': (0, .5, 1, .5), 'top-left': (0, 0, .5, .5), 'top-right': (.5, 0, .5, .5), 'bottom-left': (0, .5, .5, .5), 'bottom-right': (.5, .5, .5, .5), 'middle': (.15, .1, .7, .8)}
def placed(app, where='full'):  # puts the window there: a word, or left,top,width,height in hundredths of the screen
    by_own('pc place')
    if (how := {'max': 3, 'maximized': 3, 'maximize': 3, 'min': 6, 'minimized': 6, 'minimize': 6, 'restore': 9, 'back': 9, 'front': 0}.get(where.lower())) is not None:
        w = window(app); h = H.root(w['hwnd']); H.U.ShowWindowAsync(h, how) if how else None; end = time.time() + 1.2; there_ = lambda: H.U.IsZoomed(h) if how == 3 else H.U.IsIconic(h) if how == 6 else not H.U.IsIconic(h)
        while not there_() and time.time() < end: time.sleep(.01)
        if not there_(): raise Fail(f'this window cannot be made {where}')
        how == 6 or H.front(h); H.settle(.02, .5); return 'ok' + ('' if how == 6 else ', {2} x {3}'.format(*H.frame(h)))
    p = PLACES.get(where.lower().replace(' ', '-')); m = re.fullmatch(','.join([r'(\d+(?:\.\d+)?)'] * 4), where)
    if m: p = tuple(float(v) / 100 for v in m.groups())
    if not p or p[2] < .05 or p[3] < .05: raise Fail(f'pc place APP {"|".join(PLACES)}|max|min|restore|front, or left,top,width,height in hundredths of the screen')
    w = window(app); x, y, b, t = H.room(w['hwnd']); r = H.lay(w['hwnd'], round(x + p[0] * b), round(y + p[1] * t), round(p[2] * b), round(p[3] * t)); H.front(w['hwnd']); return f'ok, {r[2]} x {r[3]}'
def plainly(w, name):  # something of exactly this name, also when it is nothing that can be pressed: a picture, a field to drop things on. This is the only look that counts from here on: a file of that name in a window that was read some steps ago is no second one
    q = clean(name); LOOKED_AT[:] = [{**c, 'win': w['id']} for c in tree(w)]; got = [c for c in LOOKED_AT if clean(c.get('name')) == q and (c.get('bounds') or {}).get('width') and 'offscreen' not in (c.get('states') or [])]; return next((c for c in sorted(got, key=lambda c: c['name'] != name) if c.get('ref_id')), None) or (min(got, key=lambda c: c['bounds']['width'] * c['bounds']['height']) if got else None)
def place_of(app, name, secs=3, again=2):  # where on the screen that is: a point X,Y in the picture of the window, or something by its name. (window, (x, y), control)
    if re.fullmatch(POINT, name): w = pictured(app); x, y = point_in(w, name); b = w['bounds']; return w, (int(b['x']) + x, int(b['y']) + y), None
    asked_ = name; name, nth = numbered_name(app, name); w = window(app); n = None if nth else plainly(w, name)
    if not n: w, n = locate(app, name, secs)
    if not n: raise Fail(missing(app, name), 'NOT_THERE')
    b = w['bounds']
    if not nth: n, nth = the_file(app, w, n, name)
    if nth or n['role'] in (ROWS if WIN else (*ROWS, 'cell')) and n.get('ref_id'):
        if NAT and not any(c['role'] == n['role'] and c.get('ref_id') and c.get('win') == n.get('win') and clean(c.get('name')) == clean(n.get('name')) for c in LOOKED_AT): LOOKED_AT.extend({**c, 'win': n.get('win')} for c in tree(w))
        n = one_of(app, w, n, n['name'] if WIN else name, nth)  # which of two rows of that name is asked here as well: what is pulled somewhere else has left its place
        if not WIN and n.get('ref_id'):
            if clean((c := E.now(n['ref_id']) or {}).get('name')) == clean(n['name']): n = {**n, 'bounds': c['bounds']}
            elif again: time.sleep(.3); return place_of(app, asked_, secs, again - 1)  # the list has moved since it was read, and what stood for this file stands for another one now
    if n['role'] == 'word': return w, (int(b['x'] + n['at'][0]), int(b['y'] + n['at'][1])), n
    if 'offscreen' in (n.get('states') or []) or n.get('ref_id') and not n.get('hwnd') and cut_away(n.get('bounds') or {}, b):
        try: bring_in(w, n); H.settle(.03, .5); n = itself(w, n)
        except Fail: n = n if WIN else itself(w, rolled(w, n) or n)
    if not WIN and not MAC and n.get('ref_id') and not n.get('hwnd') and n['role'] in (*ROWS, 'cell') and n.get('bounds'): n = whole(w, n)
    r = n.get('bounds') or {}
    if not r.get('width') or n['role'] in (*ROWS, 'cell') and not n.get('hwnd') and cut_away(r, b): raise Fail(f'"{name}" is not to be seen')
    return w, in_reach(w, n, off_edge(r, {} if n.get('hwnd') else b, (int(r['x'] + (min(r['width'] / 2, 1.7 * r['height']) if n['role'] in ('option', 'listitem', 'row', 'treeitem') and r['width'] > 8 * r['height'] else r['width'] / 2)), int(r['y'] + min(r['height'] / 2, 60 if n['role'] in ('option', 'listitem') else 1e9))))), n  # a wide row of a list is taken where its name stands: its middle may lie beyond the edge of the window
def landing(g):  # where something is put down in a window when no place in it was named: in the part that holds what it is about, and there where nothing lies. Its middle may be a list of folders, and a file would land in one of them
    b = g['bounds']; mid = int(b['x'] + b['width'] / 2), int(b['y'] + b['height'] * .55)
    part = lambda r: (max(r['x'], b['x']), max(r['y'], b['y']), min(r['x'] + r['width'], b['x'] + b['width']), min(r['y'] + r['height'], b['y'] + b['height']))  # of a side pane that is folded away nothing lies in the window: it stands beside it
    area = lambda c: (lambda l, u, e, d: max(0, e - l) * max(0, d - u))(*part(c['bounds']))
    try: t = [c for c in tree(g) if (c.get('bounds') or {}).get('width') and 'offscreen' not in (c.get('states') or [])] if NAT else []
    except Fail: t = []
    into = lambda c, x, y: c['bounds']['x'] <= x < c['bounds']['x'] + c['bounds']['width'] and c['bounds']['y'] <= y < c['bounds']['y'] + c['bounds']['height']
    q = max((c for c in t if c['role'] in ('listbox', 'list', 'table', 'grid', 'document', 'textarea', 'textfield', 'image') and area(c) > .1 * b['width'] * b['height']), key=area, default=None)
    lie = [c for c in t if c['role'] in ('option', 'listitem', 'row', 'treeitem', 'cell', 'button', 'link')]; side = q and short(g) in getattr(H, 'FILES', ()) and part(q['bounds'])[2] - part(q['bounds'])[0] < .45 * b['width']
    if side: lie.append(q); q = None  # the side pane of a file manager, with the places in it. The files lie beside it, and nothing tells of what holds them. And in the middle of an empty folder may stand that it is empty: older Files take nothing there
    l, u, e, d = part((q or g)['bounds'])
    if not q and not side and not any(c['role'] == 'cell' for c in lie): return mid  # GNOME's Files tells its files, but no list that holds them
    if q and q['role'] not in ('listbox', 'list', 'table', 'grid'): return int((l + e) / 2), int(u + (d - u) * .55)
    return next(((x, y) for fx, fy in sorted(((.5, .6), (.5, .8), (.6, .92), (.9, .92), (.9, .6), (.5, .4)), key=lambda f: bool(side) and f != (.5, .8)) for x, y in [(int(l + (e - l) * fx), int(u + (d - u) * fy))] if not any(into(c, x, y) for c in lie)), (int((l + e) / 2), int(u + (d - u) * .6)))
def in_reach(w, n, p, still=False):  # something is taken where it can be seen: the name of a file may lie behind the list of folders, because the window is narrow and what is in it was pushed aside. Or a note lies over it. STILL: nothing may be moved for it, for something is held just now
    ref = n.get('ref_id'); ok = lambda x, y: E.hits(ref, x, y, *([0] if still else []))
    if not NAT or not ref or ok(*p) is not False: return p
    try: b = E.where(ref)
    except Fail: return p
    new = not WIN and getattr(H.S, 'kit', lambda h: '')(w['hwnd']) == 'GTK'; r = new and n.get('role') == 'cell' and short(w) in H.FILES and E.shelf(ref)
    if r and (q := E.now(r)) and q['role'] == 'row':  # in the list of a file manager the whole row is the file
        ref, b = r, q['bounds']
        if ok(*p) is not False: return p
    o = w['bounds']; a, z = max(b['x'], o['x']) + 3, min(b['x'] + b['width'], o['x'] + o['width']) - 3; xs = [int(a + (z - a) * k / 24) for k in range(25)] if z > a else []
    if new:  # GTK 4 tells what lies over an entry, and of the entry itself only its words and pictures: the middle of the widest part that is free. Since 4.2 it tells an entry up to 24 points too far to the left and too high
        best = 0, p
        for u in (p[1], *(int(b['y'] + b['height'] * k) for k in (.8, .94, .2, .06))):
            for m in re.finditer('-+', ''.join('x-'[ok(x, u) is not False] for x in xs)):
                l, e = xs[m.start()], xs[m.end() - 1]; best = max(best, (len(m[0]), (max((l + e) // 2, min(l + 24, e)), u)), key=lambda k: k[0])
            if best[0] > 4: break
        return best[1]
    v = next((x for x in xs if ok(x, p[1])), None)
    if v is None:  # a bar lies over the upper or the lower half of it
        x, y, c, t = seen_of(b, o); return p if WIN or c <= 0 or t <= 0 else next(((h, u) for k in (.2, .8, .06, .94) for u in [int(y + t * k)] for h in (p[0], int(x + c * .2), int(x + c * .8)) if ok(h, u)), p)
    if v > a + 9 and b['width'] > 8 * b['height'] and not still:  # its left end is in reach otherwise, and nothing was pushed aside
        for way in (lambda: E.act(ref, 'back'), lambda: H.wheel(w['hwnd'], v + 6, p[1], -12, True)):  # many a list knows nothing of a wheel that turns sideways
            try: way(); H.settle(.08, .8); b = E.where(ref)
            except Fail: continue
            q = int(b['x'] + min(b['width'] / 2, 1.7 * b['height'])), int(b['y'] + b['height'] / 2)
            if E.hits(ref, *q): return q
        v = next((x for x in (int(a + (z - a) * k / 24) for k in range(25)) if E.hits(ref, x, q[1])), v)
    return next((x for x in (v + 8, v - 8) if a <= x <= z and ok(x, p[1])), v), p[1]  # never beside it: there lies the list that it stands in, and that counts as in reach
THROWN = re.compile(r'recycle bin|papierkorb|corbeille|papelera|cestino|lixeira|prullenbak|\u56de\u6536\u7ad9|\u3054\u307f\u7bb1|\ud734\uc9c0\ud1b5|\u043a\u043e\u0440\u0437\u0438\u043d|\btrash\b|wastebasket|poubelle|basura|\u5e9f\u7eb8\u7bd3|\u5783\u573e\u6876|\u30b4\u30df\u7bb1' + ('' if WIN else r'|\bbin\b'), re.I)  # a folder called bin is nothing of the kind, and on Windows nothing else has that name
def carried_over(app, a, other, b, held='', again=True, late=0):  # drag and drop: something by its name or place, onto something in the same window or in another program
    if MAC and (left := LAST_KEY[0] + .8 - time.time()) > 0: nap(left)  # the Finder sorts its list a moment after a new name
    w, p, n = place_of(app, a); to = other or app; hold = [q for q in held.split('+') if q in ('ctrl', 'shift', 'alt')]
    def goal():
        if b: return place_of(to, b)
        g = window(to); return g, landing(g), None
    def stands(c):  # what it is called and where it lies by now: a list of GTK 4 takes the same cell again for another file, and a word on the picture has to be read there once more
        if not NAT or not c: return None
        if c.get('ref_id'): m = E.now(c['ref_id']) or {}; return m and (m.get('name'), m['bounds']['x'], m['bounds']['y'])
        r = c.get('read') or c['name']; m = c['role'] == 'word' and (word_of(w, reads(w, r), r) or 'read' in c and word_of(w, again_read(w, r), r)); return m and (c['name'], *m['at'])
    left_ = lambda c, a, b: (a != b or not a and 'read' in (c or {})) and not (a and b and a[0] == b[0] and max(abs(a[1] - b[1]), abs(a[2] - b[2])) < 7)  # what is marked or no longer marked is read a hair beside the place it had. A file that cannot be read there any more has left it
    def covered():  # W has been brought to the front: what its frame takes in is covered, also when the list of windows does not say so yet. Only a bar at the edge lies above everything
        x, y, c, t = H.frame(w['hwnd']); return x <= q[0] < x + c and y <= q[1] < y + t and clean(to) not in ('taskbar', 'tray') or not H.lies_open(g['hwnd'], *q)
    was = stands(n); g, q, m = goal(); aside_ = ''
    def seen_(c):  # still in sight, though maybe at another place
        if not c.get('ref_id'): return bool(stands(c))
        k = E.now(c['ref_id']) or {}; return clean(k.get('name')) == clean(c.get('name')) and 'offscreen' not in (k.get('states') or []) and not cut_away(k.get('bounds') or {}, w['bounds'])
    for more in (2, 1, 0):  # on the way to the one the other may have been scrolled out of its place
        if g['hwnd'] != w['hwnd'] or not left_(n, stands(n), was): break
        goes = stands(m); w, p, n = place_of(app, a); was = stands(n)
        if not left_(m, stands(m), goes): break
        H.settle(.1, 1)  # a list glides to where it was sent, and on a slow computer it was still on its way: then both are in sight, only a little further on
        if more and seen_(m): g, q, m = goal()
        else: raise Fail(f'"{a}" and "{b}" are never in sight together there, so nothing was carried. ' + (f'With the clipboard: click {app} "{a}", then key {app} {"cmd+c" if MAC else "ctrl+x (for a copy ctrl+c)"}, double {app} "{b}", key {app} {"cmd+alt+v (for a copy cmd+v)" if MAC else "ctrl+v"}' if short(w) in getattr(H, 'FILES', ()) else 'Make the window larger, or cut the one and put it in at the other'), 'APART')
    if THROWN.search(f'{b or ""} {m and m.get("name") or ""}'): permit(w, f'Delete {a}')
    elif m: permit(g, m.get('name'))
    low = clean(app) == 'desktop'
    if low != (clean(to) == 'desktop') and not {clean(app), clean(to)} & {'taskbar', 'tray'}:  # the desktop lies below everything: it is not to be moved, and to bring it to the front folds the other window away. That one only makes room when it lies over the place that is meant
        d, v = (w, g) if low else (g, w); x, y, c, t = H.room(v['hwnd']); o = p if low else q if b else (x + c * 3 // 4, y + t // 2); H.front(v['hwnd']); H.BARE[0] = False
        if H.under(*o) == H.root(v['hwnd']): H.lay(v['hwnd'], x + c // 2 if o[0] < x + c // 2 else x, y, c // 2, t); H.settle(.05, .8); aside_ = '. The window was put beside that place for it'
        if not H.lies_open(d['hwnd'], *o): H.front(d['hwnd']); H.front(v['hwnd']); H.BARE[0] = False; H.settle(.05, .8); aside_ += ', all other windows are folded away now'  # something else lay there
        w, p, n = place_of(app, a); g, q, m = goal(); q = q if low or b else o; low and beside(w, p[0] - int(w['bounds']['x']), p[1] - int(w['bounds']['y']), None if re.fullmatch(POINT, a) else a); end = time.time() + 1  # asked now: a question of ours would bring another window to the front afterwards
        while low and not H.is_front(w['hwnd']) and time.time() < end: H.send(H.In(0, H.Either(m=H.MouseIn()))); H.U.SetForegroundWindow(w['hwnd']); time.sleep(.03)  # so it has the cursor and stays below
    elif H.front(w['hwnd']) and g['hwnd'] != w['hwnd'] and (g.get('minimized') or covered()):  # one of them lies over the place in the other: side by side, as a person would put them
        x, y, c, t = H.room(w['hwnd']); o_ = None if g.get('minimized') else H.frame(g['hwnd']); far_ = o_ and q[0] - o_[0]
        if g.get('minimized'): H.U.ShowWindowAsync(H.root(g['hwnd']), 9); time.sleep(.3)
        H.lay(w['hwnd'], x, y, c // 2, t); r_ = H.lay(g['hwnd'], x + c // 2, y, c - c // 2, t)
        if r_[0] + r_[2] > x + c + 4: H.lay(w['hwnd'], x, y, max(c - r_[2], c // 4), t); H.lay(g['hwnd'], x + c - r_[2], y, r_[2], t)  # it does not get as narrow as that, and a part of it would lie beyond the edge of the screen
        H.front(g['hwnd']); H.front(w['hwnd']); H.settle(.05, .8); w, p, n = place_of(app, a); g, q, m = goal(); H.front(w['hwnd']); aside_ = '. The two windows were put side by side for that'
        if o_ and covered():  # in the narrow window that place is cut off: it is as large again as it was, and the other one lies over it only where it is not in the way
            b_, h_ = min(o_[2], c), min(o_[3], t); left = c - b_ + far_ - 12; right = c - far_ - 60
            if left >= right: H.lay(g['hwnd'], x + c - b_, y, b_, h_); H.lay(w['hwnd'], x, y, max(min(left, c // 2), 200), t)
            else: H.lay(g['hwnd'], x, y, b_, h_); H.lay(w['hwnd'], x + far_ + 60, y, max(right, 200), t)
            H.front(g['hwnd']); H.front(w['hwnd']); H.settle(.05, .8); w, p, n = place_of(app, a); g, q, m = goal(); H.front(w['hwnd'])
    n and n.get('ref_id') or beside(w, p[0] - int(w['bounds']['x']), p[1] - int(w['bounds']['y']), None if re.fullmatch(POINT, a) else a); which = 'right' if 'right' in held else 'left'  # a control is known by its name, only a place has to be read
    if WIN:
        still = lambda: E.now(n['ref_id']) is None or lies_still(n)  # what cannot be asked any more has not moved for that
        try: took = H.carry(w['hwnd'], p, g['hwnd'], q, which, hold, sure=still if n and n.get('ref_id') and n['role'] in (*ROWS, 'cell') else None)
        except Fail as x:
            if x.code not in ('MOVED', 'NOT_TAKEN', 'COVERED') or late > 2 * (x.code == 'MOVED'): raise
            time.sleep(.3); return carried_over(app, a, other, b, held, again, late + 1)  # nothing was taken yet, or it is back where it was: another window came up over the goal while the hand was on its way
        return 'ok (with the real mouse)' + aside_ + {False: ', but the pointer said there that this place takes nothing: look whether it has arrived', 'COVERED': ', but another window came up there in the moment of letting go: look whether it has arrived'}.get(took, '')
    in_ = [*q]
    def along():
        c = m and m.get('ref_id') and not m.get('hwnd') and E.now(m['ref_id']); r = c and c.get('name') == m.get('name') and 'offscreen' not in (c.get('states') or []) and c['bounds']
        if not r or not r['width']: return None
        x, y = int(r['x'] - m['bounds']['x']), int(r['y'] - m['bounds']['y']); s = in_[0] + x, in_[1] + y
        if not MAC: s = in_reach(g, m, s, True); in_[:] = s[0] - x, s[1] - y  # GNOME's Files lays a note about the last move over the lowest entries, and that may come up just now
        return s
    stood_ = stands(n) if m and n and n.get('ref_id') and n['role'] not in ('tab', 'column', 'button') and 'ctrl' not in hold and {short(w), short(g)} <= set(getattr(H, 'FILES', ())) else None; on = None
    def names():
        try: return [c['name'] for c in E.inside(on, 1.5, 900) if c['role'] in (*ROWS, 'cell') and c.get('name')] if on else []
        except Fail: return []
    try: on = stood_ and not MAC and (o := m['ref_id'] if g['hwnd'] == w['hwnd'] and m['role'] == n['role'] and m.get('ref_id') else next((c['ref_id'] for c in tree(w) if c.get('ref_id') and c['role'] == n['role'] and c.get('name') != n['name'] and abs(c['bounds']['x'] - n['bounds']['x']) < 3), None)) and E.shelf(n['ref_id'], o)  # the list it is taken from
    except Fail: pass
    s = m and short(g) in getattr(H, 'FILES', ()) and (m.get('name') or '').split('. ')[0]; from_, into = (E.file_at(c['ref_id']) if s and c and c.get('ref_id') else None for c in (n, m))
    lies = from_ and into and into[-4:] != '.app' and os.path.lexists(from_) and os.path.isdir(into) and os.path.join(into, os.path.basename(from_)); lies = None if not lies or os.path.lexists(lies) else lies
    def came():  # has it arrived? The disk knows it better than the list, which may have missed it. None: nobody can tell
        try: return lies and (not os.path.lexists(from_) or bool(os.lstat(lies)))
        except FileNotFoundError: return False
        except OSError: return None
    was_ = names(); had = {v['id'] for v in windows()}
    try: H.carry(w['hwnd'], p, g['hwnd'], q, which, hold, along=along, sure=(lambda: lies_still(n)) if n and n.get('ref_id') and n['role'] in (*ROWS, 'cell') else None); end = time.time() + 2
    except Fail as x:
        if x.code not in ('MOVED', 'COVERED') or late > 2 * (x.code == 'MOVED'): raise
        time.sleep(.3); return carried_over(app, a, other, b, held, again, late + 1)  # nothing was taken yet: its list has moved in this very moment, and another file lies under the hand. Or it is back where it was: another window came up over the goal
    but = ''; shows = lambda: next((v['title'] for v in windows() if v['id'] == g['id']), g['title'])
    while stood_ and there_are(had) <= had:  # what was moved is gone from its place when that is done
        now_ = stands(n); gone = not now_ or now_[0] != stood_[0] and (n['name'] not in was_ or not (l_ := names()) or has_left(n['name'], was_, l_))
        if gone: break
        if time.time() > end - 1.4 * (gone is None or bool(came())):
            if came(): aside_ += ('. It was copied: it lies there now, and here as well' if os.path.lexists(from_) else '. It has arrived, though the list still shows it where it was') * (gone is False)
            else: but = (f'its list has moved on, and the place of "{n["name"]}" is out of sight' if gone is None else f'"{n["name"]}" still stands where it was') + ': look whether it has arrived'
            break
        time.sleep(.03)
    open_ = lambda: bool(s) and shows() != g['title'] and clean(s) in clean(shows()); come = opened = gone = False; n_ = 0
    while s:  # on a busy computer the folder opens under what is held over it. When that happens just after the button has come up, the Finder calls the whole thing off, and after half a second it goes back by itself
        come = came() if lies else open_() and n and exact(g, n['name']) and open_(); come and lies and time.sleep(.04); now_ = open_(); back = opened and not now_; opened = opened or now_
        if come or back or not (now_ or lies) or time.time() > end or not there_are(had) <= had: break
        time.sleep(.03)
    while (gone := open_()) and n_ < 3:  # the next step is meant for the folder that the window showed. A key that comes while the file is still being put down is lost, and one that comes together with the Finder's own way back leads into the other folder again
        n_ += 1; H.press(g['hwnd'], 'cmd+[' if MAC else 'alt+left'); end = time.time() + 1
        while shows() != g['title'] and time.time() < end: time.sleep(.03)
        time.sleep(.15)
    if opened and come and not gone: aside_ += f'. "{s}" opened under it, and the window has gone back'
    elif opened: but = f'"{s}" opened under it' + ', and that window shows it now' * gone + ('' if come else f', and "{n and n["name"] or a}" was not seen in it: look whether it has arrived')
    if came() is False and not gone and there_are(had) <= had:  # it lies where it was, and nobody asks anything: once more, as a hand would
        if again: return carried_over(app, a, other, b, held, False).replace('mouse)', 'mouse, two tries)', 1)
        but = f'"{n["name"]}" still stands where it was'
    return f'ok (with the real mouse){aside_}' + (but and ', but ' + but)
def has_left(name, was, now):  # is NAME gone from its place in a list? WAS and NOW: the names in it as they follow each other. A list may take an element again for another file, so the neighbours have to tell: they stand side by side then. None: that place is out of sight
    i = was.index(name); a, b = set(was[:i]), set(was[i + 1:]); s = ''.join('n' if x == name else 'ab'[x in b] for x in now if x == name or (x in a) != (x in b))
    return 'bn' in s or 'na' in s if 'n' in s else 'ab' in s or None
def dragged(app, points):  # drag APP X,Y X,Y ..  drag APP FROM TO [ctrl]  drag APP FROM to APP2 [TO] [ctrl]
    a = [q if isinstance(q, str) else str(q) for q in points]; held = a.pop().lower() if len(a) > 2 and re.fullmatch(r'(ctrl|shift|alt|right)(\+(ctrl|shift|alt|right))*', a[-1].lower()) else ''
    g = window(a[a.index('to', 1) + 1] if 'to' in a[1:-1] else app) if NAT and a else {}
    if g.get('cls') in (*OF_WINDOWS['desktop'], 'CabinetWClass'):  # does it go into the bin? That may be meant by its place, by the name it has in the language of this Windows, or lie open as a window of its own
        t = H.C.create_unicode_buffer(260); WIN and H.C.WinDLL('shlwapi').SHLoadIndirectString('@shell32.dll,-8964', t, 260, None); its = lambda s: bool(THROWN.search(s) or t.value and clean(t.value) in clean(s)); point = lambda q: re.fullmatch(POINT, q)
        def lies(v, q): x, y = point_in(v, q, False); x, y = x + v['bounds']['x'], y + v['bounds']['y']; return [c['name'] for c in tree(v) if c.get('name') and c['role'] in ('option', 'treeitem', 'tab', 'button', 'menubutton', 'splitbutton') and (r := c['bounds'])['x'] <= x < r['x'] + r['width'] and r['y'] <= y < r['y'] + r['height']]
        what = next(iter(lies(window(app), a[0])[-1:]), '') if point(a[0]) else a[0]  # nothing there: then it is a frame that is drawn, and nothing is taken along
        if what and ('to' in a[1:-1] and its(g['title']) or (any(map(its, lies(g, a[-1]))) if point(a[-1]) else its(a[-1]) and not THROWN.search(a[-1]))): permit(g, f'Delete {what}')
    if 'to' in a[1:-1] or len(a) == 2 and not all(re.fullmatch(POINT, q) for q in a) or held and len(a) == 2:
        by_own('dragging by name')
        i = a.index('to', 1) if 'to' in a[1:-1] else 0; other = a[i + 1] if i else ''; src, dst = (a[:i], a[i + 2:]) if i else (a[:1], a[1:])
        if len(src) != 1 or len(dst) > 1: raise Fail('pc drag APP FROM TO, or pc drag APP FROM to APP2 [TO]: names, or points X,Y; ctrl, shift, alt or right at the end')
        DRAGS[0] = True
        try: return carried_over(app, src[0], other, dst[0] if dst else '', held)
        finally: DRAGS[0] = False
    points = a; w = pictured(app); p = [tuple(map(int, q.lstrip('+').split(','))) if re.fullmatch(POINT, q) else None for q in points]; b = w['bounds']
    if len(p) < 2 or None in p: raise Fail('pc drag APP X,Y X,Y ..: at least two points in the picture of the window; or names: pc drag APP FROM TO, pc drag APP FROM to APP2 [TO]')
    p = [point_in(w, a[0]), *[point_in(w, q, False) for q in a[1:]]]
    if 0 <= p[-1][0] < b['width'] and 0 <= p[-1][1] < b['height']: beside(w, *p[-1])
    if NAT: H.front(w['hwnd']); at_ = [(int(b['x']) + x, int(b['y']) + y) for x, y in p]; H.pull(w['hwnd'], *at_) if len(p) == 2 else (H.go(w['hwnd'], *at_[0]), H.drag(w['hwnd'], at_)); return 'ok (with the real mouse)'
    for q, r in zip(p, p[1:]): ad('focus_window', headed=True, window_id=w['id']); ad('drag', headed=True, from_xy=f"{int(b['x']) + q[0]},{int(b['y']) + q[1]}", to_xy=f"{int(b['x']) + r[0]},{int(b['y']) + r[1]}")
    return 'ok (with the real mouse)'
def hovered(app, name, secs='1.2'):  # rests with the pointer on something, as for its explanation or a menu that opens by itself. What came up
    by_own('pc hover')
    w, q, n_ = place_of(app, name); H.front(w['hwnd']); told = E.explains(k['ref_id']) if not WIN and (k := n_ or E.at(*q)) and k.get('ref_id') else ''; tips = lambda: {(h, *H.frame(h)) for h in E.hints(w['pid'])}; had = {h for h in E._handles() if H.U.IsWindowVisible(h)}; r = (max(q[0] - 200, 0), max(q[1] - 100, 0), 400, 260); p_ = H.C.wintypes.POINT(); H.U.GetCursorPos(H.C.byref(p_))
    if not told and abs(p_.x - q[0]) < 90 and abs(p_.y - q[1]) < 60:
        b = w['bounds']; old = {*E.hints(w['pid'])}; H.glide(int(b['x'] + b['width'] / 2 + (220 if q[0] < b['x'] + b['width'] / 2 else -220)), int(b['y'] + 12), .1); time.sleep(.12); end = time.time() + .8  # it was there already: only what is come upon explains itself
        while old & {*E.hints(w['pid'])} and time.time() < end: nap(.03, True)  # the next explanation is often the same window once more
        old and time.sleep(.5)  # GTK does not show it again right away
        had = {h for h in E._handles() if H.U.IsWindowVisible(h)}
    was = H.region(*r); had_ = tips(); H.glide(*q); H.here(w['hwnd'], *q); end = time.time() + (.25 if told else float(secs)); says = ''; came = {}  # its words are known: only what opens at once besides is waited for
    while time.time() < end and not says:
        nap(.05, True); its = tips(); moved = {x[0] for x in its - had_}  # one explanation after the other often comes in the same window
        new_ = [h for h in E._handles() if (h in moved or h not in had) and not (told and h in {x[0] for x in its}) and H.U.IsWindowVisible(h) and H.cls(h) not in ('pc pointer', 'SysShadow')]
        if WIN and (x := [h for h in new_ if not H.family(h, w['hwnd']) and (h == H.U.GetForegroundWindow() or H.U.GetWindowLongW(h, -16) & 0xC00000 == 0xC00000)]):  # a window of another program: that explains nothing, and may lie over the place, or have shut the explanation
            H.here(w['hwnd'], *q); new_ = [h for h in new_ if h not in x]
            if others_front(w): raise Fail(f'nothing was pressed: "{H.known_as(x[0])}" came up and took the keys while the pointer rested there', 'NOT_IN_FRONT')
        for h in new_:
            try: n_ = sorted({re.sub(r'\s+', ' ', str(c['name'])).strip() for c in E.tree(h) if c.get('name') and (c['role'], c['name']) not in (('group', 'PopupHost'), ('window', 'Popup'))}, key=len, reverse=True); says = says or ' '.join(x for i, x in enumerate(n_) if not any(x in y for y in n_[:i])) or H.title(h)
            except Fail: pass
            if not says and min(H.frame(h)[2:]) > 8 and time.time() - came.setdefault(h, time.time()) > .15:  # it is there before it has been drawn
                from PIL import Image
                x, y, b, t = H.frame(h); raw = None
                try: b, t, raw = (b, t, None) if WIN else H.picture(h)  # not what lies behind its edges
                except Fail: pass
                says = ' '.join(v['name'] for v in words(Image.frombuffer('RGB', (b, t), raw or H.region(x, y, b, t), 'raw', 'BGRX', 0, 1)) if not v.get('part'))
    says = says or told
    if says and (e := map_of(key_of(w))).get('items') is not None and (k := re.search(r'\(((?:Ctrl|Shift|Alt|F\d)[^)]*)\)', says)) and not re.fullmatch(POINT, name):  # it says which keys do the same
        import pc_learn as N
        if (c := N.combo(k[1])) and (x := e['items'].get(clean(name))) and not x[3]: mapped(key_of(w), lambda e: e['items'].get(clean(name), x).__setitem__(3, c))
    return f'ok, it says: "{says[:400]}"' if says else 'ok' + (', something there looks different now: pc look' if H.region(*r) != was else ', nothing came up')
def marked_words(app, first, *more):  # mark APP "words" [N]   mark APP "from words" to "until words"
    by_own('pc mark')
    last, nth = (more[1], 1) if len(more) > 1 and more[0] == 'to' else ('', int(more[0]) if more and more[0].isdigit() else 1); w = window(app); H.front(w['hwnd']); f = E.focused(); big = lambda n: -(n['bounds']['width'] * n['bounds']['height']); had = None
    t = [n for n in tree(w) if n.get('ref_id') and n['role'] in ('document', 'textfield', 'textarea') and n['bounds']['width'] and 'offscreen' not in n['states']]; seen_ = []
    for n in ([f] if f and f.get('ref_id') and f.get('pid') == w['pid'] and f['role'] in ('document', 'textfield', 'textarea') else []) + sorted(t, key=big):
        if n['bounds'] in seen_: continue
        seen_.append(n['bounds']); r = E.mark_text(n['ref_id'], first, last, nth)
        if isinstance(r, str):
            if not r: continue
            if not (g := E.focused()) or g.get('bounds') != n['bounds']:
                try: E.act(n['ref_id'], 'focus'); E.mark_text(n['ref_id'], first, last, nth)
                except Fail: pass
            H.settle(.02, .4); is_ = WIN or E.marked(n['ref_id'])
            if not is_: H.press(w['hwnd'], 'shift'); H.settle(.02, .2); E.mark_text(n['ref_id'], first, last, nth); H.settle(.02, .2); is_ = E.marked(n['ref_id'])  # KDE knows one marked text at a time. It takes a new one only from a program that had a key or a click since the last one was put there, and its clipboard puts the last one back by itself when a field gives it up. A program that is refused takes the marking away
            return 'ok, marked: "' + (r if len(r) < 90 else r[:60] + ' .. ' + r[-20:]).replace('\r', ' ').replace('\n', ' ') + '"' + ('' if is_ else f'. But {app} does not say that it still is: look before you go on')
        if r is not None: had = max(had or 0, r)
    raise Fail(f'"{first}" stands there only {had} times' if had else f'"{last}" does not come after "{first}"' if last and had == 0 else f'"{first}" does not stand in the text of {app}' if had == 0 else f'{app} has no text that can be marked by its words. With the keys: ctrl+f, the words, escape; or shift and the arrows', 'NOT_THERE')
def clip(a):  # what is on the clipboard, or something onto it
    by_own('pc clip')
    if not a:
        k, v = H.on_board() or ('held', '')
        if k == 'held': raise Fail('somebody else holds the clipboard at the moment: once more')
        if H.COPIED[1] and H.U.GetClipboardSequenceNumber() == H.COPIED[0]: H.COPIED[1] = 0; raise Fail('nothing has been copied: the clipboard is as it was before ctrl+c. Mark something first, or give the program time. The next pc clip reads what was on it before')
        if k == 'secret': raise Fail('what is on the clipboard comes from a password manager and is not for reading')
        if k == 'picture': f = TMP / f'clip-{int(time.time())}.png'; from PIL import Image; Image.open(io.BytesIO(v)).convert('RGB').save(f); return f'a picture: {f}'
        return v if k == 'text' else 'files:\n' + '\n'.join(v) if k == 'files' else '(nothing is on the clipboard)' if k == 'nothing' else v
    if a[0] in ('files', 'file', 'picture') and len(a) > 1:
        f = [os.path.abspath(os.path.join(L.me().cwd or os.getcwd(), x)) for x in a[1:]]
        if miss := [x for x in f if not os.path.exists(x)]: raise Fail('there is no ' + ', '.join(miss))
        if a[0] == 'picture': from PIL import Image; b = io.BytesIO(); Image.open(f[0]).convert('RGB').save(b, 'BMP'); ok = H.lay_down(b.getvalue())
        else: ok = H.lay_down(f)
    else: ok = H.lay_down(' '.join(a))
    if not ok: raise Fail('somebody else holds the clipboard')
    return 'ok'
def loudness(a):  # volume [0-100 | mute | unmute]
    by_own('pc volume')
    x = a[0].lower() if a else ''; n = re.sub(r'%$', '', x)
    if x and not n.isdigit() and x not in ('mute', 'unmute', 'on', 'off'): raise Fail('pc volume [0-100|mute|unmute]')
    v, m = H.shell(H.volume)(int(n) if n.isdigit() else None, {'mute': True, 'off': True, 'unmute': False, 'on': False}.get(x)); return f'volume {v}' + (', muted' if m else '')
def ready_for(w):  # a window for saving looks first whether there is such a folder as was just typed. Until then its button is off, and return does nothing. With the cursor in the field for the name return has no other use: when that button stays off nothing is pressed, and nobody hears "ok"
    named = getattr(getattr(H, 'S', None), 'for_name', None); named = named and named(); end = time.time() + (3 if named else .8)
    while True:
        b = [c for c in tree(w) if c['role'] == 'button' and clean(c.get('name')) in ANSWERS - NOT - {'close'} and c['bounds']['width']]  # the one in the title bar is always on
        if not b or any('disabled' not in c['states'] for c in b): return
        if time.time() > end: break
        nap(.03)
    if named: raise Fail(f'nothing was pressed: "{b[0]["name"]}" is switched off in "{w["title"][:60]}", and that is what return presses there. Look at what it still wants. When nothing is missing it has come up broken, and so will the next one: end the program' + (f' (click {short(w)} "Quit {w["app_name"]}")' if MAC else '') + ' and open the file once more', 'OFF')
WRITTEN = TMP / 'written.json'  # the files that pc save has written, and when: over these it may write again
def saved(app, path, over=''):  # the document goes into this file: the command for it, the entry in the list of kinds, the name, and what is asked after that. pc_save.py knows what each window wants
    import pc_save as V
    f = pathlib.Path(path).expanduser(); f = f if f.is_absolute() else pathlib.Path.cwd() / f; e = f.suffix[1:].lower(); own = load(WRITTEN, {}); was = f.stat() if f.exists() else None; lost = []; part = []; aside = []
    if not e: raise Fail(f'"{f.name}" has no ending, and that says what kind of file is meant: .png, .pdf, .docx. Nothing was done')
    if not f.parent.is_dir(): raise Fail(f'there is no folder {f.parent}. Nothing was done', 'NOT_THERE')
    if was and over != 'over' and own.get(str(f)) != was.st_mtime_ns: raise Fail(f'{f} is there already, {was.st_size:,} bytes from {time.strftime("%Y-%m-%d %H:%M", time.localtime(was.st_mtime))}. Nothing was done. To write over it: save {app} "{f}" over')
    new = lambda: f.is_file() and (x := f.stat()).st_size > 0 and (not was or x.st_mtime_ns != was.st_mtime_ns); w = window(app); top = lambda: next((v for v in matching(app, windows()) if not ONLY_TIPS.match(v['title'])), None) or window(app)  # LibreOffice's tip of the day comes up over the window for the name, and cannot be closed then
    gtk4 = lambda v: not WIN and getattr(H.S, 'kit', lambda h: '')(v['hwnd']) == 'GTK'
    def kinds(v, c):  # the entries of a list. On Windows it is opened for that, and shut again
        if not WIN: return [x['name'] for x in E.entries(c['ref_id'])]
        try: chosen(v, c, '\u2400', '')
        except Fail as x: return str(x).partition('It has: ')[2].split(' | ') if 'It has: ' in str(x) else []
    def named(v, cs, c):  # the kind first: many a list puts its own ending behind the name. What stands in the way of it, or ''
        for x in cs:
            if not V.list_of_kinds(x) or V.fits(x.get('value') or x.get('name'), e): continue
            has = kinds(v, x); k = V.kind_for(has, x.get('value') or x.get('name'), e)
            if V.names_no(has, e) and not last: k = ''
            if k == '': return f'it knows no .{e}, only: ' + ' | '.join(has)[:400]
            try: k and chosen(v, x, k, x.get('name') or 'type')
            except Fail:
                if not V.ANY.search(k): raise  # LibreOffice jumps back from "All Formats" to its own kind, and goes by the ending all the same
            H.settle(.05, .6)
        if (x := V.only_writes(cs, c)) and x != e: return f'it writes only .{x}'
        d = V.folder_for(cs, c)
        for _ in range(3):  # until it stands there: the window of KDE puts its own proposal back into the field once it has read the folder
            if d: typing(v['id'], str(f.parent), d['name']); H.settle(.03, .3)
            typing(v['id'], f.name if d else str(f), c.get('name') or None); H.settle(.03, .3); nap(.06)
            its = controls(v); now = V.field_for(its) or {}; at_ = d and V.folder_for(its, now)
            if V.went_in(clean(now.get('value') or f), *map(clean, (f, f.name, f.stem))) and (not at_ or pathlib.Path(str(at_['value'])).expanduser() == f.parent):
                t = time.time()
                while no_ := not d and gtk4(v) and V.refused(its):  # its button comes on a moment after the name
                    if time.time() - t > .5: break
                    nap(.04); its = controls(v)
                if no_: raise Fail(f'"{v["title"]}" does not take the name "{now.get("value")}": its button stays off. Nothing was saved', sent=True)
                return ''
        raise Fail(f'the name does not stay in the field "{c.get("name")}" of "{v["title"]}": "{str(now.get("value"))[:80]}" stands there again. Nothing was saved', sent=True)
    def through(had, way, still=0):  # STILL: no window is on its way, 2: the command has changed nothing at all. from the window for the name to the file. '' when it is written, else why this command was not the right one
        given = {}; page = None; t1 = time.time(); end = t1 + 25; begun = False; was_ = {}; seen_ = set(); there_ = lambda cs: any(V.THERE.search(str(c.get('name') or '')) for c in cs)
        def whole(v):  # what is in this window, once it has come up entirely: read half drawn, it had a button to save and no field for a name yet. None: not yet
            try: cs = controls(v)
            except Fail: return None  # it has gone meanwhile
            s = [(c['role'], c.get('name'), str(c['bounds'])) for c in cs]; same_ = was_.get(v['id'], (0, 0))[0] == s; was_[v['id']] = s, was_[v['id']][1] if same_ else time.time(); return cs if same_ and time.time() - was_[v['id']][1] > .1 else None  # also where it stands: many a window grows once more after it has come up
        while time.time() < end:
            wanted()
            try: v = top()
            except Fail: nap(.1, True); continue
            if late(app): t1 = time.time(); continue  # a word of welcome that comes up only now lies over the window for the name
            if way and v['id'] in had: v = next((x for x in windows() if x['pid'] == v['pid'] and x['id'] not in had and a_dialog(x)), v)  # what the command has opened, also when something else lies in front of it
            d = a_dialog(v) and (v['id'] not in had or not way)
            if way and not d and not begun and as_letter(): t1 = time.time(); continue  # or that letter would be saved with the rest, by the next way
            if begun and not d and new(): return ''
            if begun and not d and (x := next((x for x in f.parent.iterdir() if x.name.startswith(f.name + '.') and x.stat().st_mtime > t1 - 2), None)): return f'it has written {x.name}: its own kind, and with that ending'
            if not d and not begun and (time.time() - t1 > 1.2 or not way or still):  # no window came up: some have a page for it at the side (Inkscape), and it may lie open already
                q = V.asks(v['title'], cs, False) if (cs := whole(v)) else ('', '')
                if (way or still) and q[0] == 'name':
                    d = page = v['id']; way and still < 2 and aside.append((v['id'], V.bare(way[1].split(' > ')[-1])))
                elif not way and not still or time.time() - t1 > (.8 if still > 1 else 4): return 'no window for a file came up'
            if not d or v['id'] in given and time.time() - given[v['id']][0] < 1.5 and not (gtk4(v) and not given[v['id']][2] and (cs := whole(v)) and there_(cs)): nap(.04, True); continue  # GTK 4 asks in the same window
            n = given.get(v['id'], (0, 0))[1]; cs = whole(v)
            if way and cs and page != v['id'] not in seen_ and (x := V.all_of(cs)): seen_.add(v['id']); part.append(x['name']); own_press('click', v, x, {}); H.settle(.03, .4)  # a chart is still selected, and that alone would be written: LibreOffice's PDF. Whoever wants that opens the window and chooses it
            q = V.asks(v['title'], cs, begun) if cs else ('wait', '')
            if not begun and q[0] == 'wait' and time.time() - t1 > (8 if way else 1.5): return 'its window asks for no name'
            if q[0] == 'wait' or q[0] == 'press' and not begun and time.time() - was_[v['id']][1] < .7: nap(.05, True); continue  # a button before there is a name: only when it is certain that no field comes up
            if q[0] == 'says' or n > 2:
                if not way and not begun:  # another question lies there
                    if not H.U.IsWindowEnabled(main_of(v)['hwnd']) and (x := question(v, cs)): raise Fail(f'{app} cannot save anything now: {x[0]}. Answer it first', 'NOT_THERE')
                    return 'no window for a file is open'
                if n and time.time() < end - 1 and q[0] == 'says' and not V.WRONG.search(q[1]): nap(.1, True); continue  # its button is off: it writes
                raise Fail(f'{app} asks: {q[1][:500] if q[0] == "says" else v["title"]}. Its buttons: ' + ' | '.join(str(c['name']) for c in cs if c['role'] == 'button' and c.get('name'))[:200] + f'. Answer it, then pc wait file "{f}"', sent=True)
            if q[0] == 'name':
                try: why = named(v, cs, q[1])
                except Fail as x: why = str(x); broken[:] = [why] * (x.code == 'OFF' and x.sent)
                if why:  # the window goes again, also one that was open before: it would lie in the way of the next command. The first escape may only fold up its list
                    for _ in range(3):
                        if WIN and v['id'] in had or not any(u['id'] == v['id'] for u in windows()): break
                        all_shut(v); H.press(v['hwnd'], 'escape'); H.settle(.05, .6)
                    return why
                begun = True; gtk = gtk4(v)  # GTK 4 unfolds under the field what else is in that folder, and what the pointer happens to lie on is marked there: return would put that name before ours. Its button, pressed without the mouse, does not ask that list
                if page or gtk or V.folder_for(cs, q[1]):
                    v = top(); t2 = time.time()
                    while (go_ := V.asks(v['title'], controls(v), True))[0] not in ('press', 'over') and time.time() < t2 + 1.5: nap(.05)  # its button comes on a moment after the name
                    if go_[0] == 'press' or gtk and go_[0] == 'over' and (was or own.get(str(f))): E.act(go_[1]['ref_id'], 'press') if gtk else own_press('click', v, go_[1], {})
                    elif go_[0] != 'over': take('key', [v['id'], 'return'], 3)
                else: take('key', [v['id'], 'return'], 3)
            elif q[0] == 'over' and not was and not own.get(str(f)): raise Fail(f'{app} asks: {v["title"]}: another file would be written over. Look at it', sent=True)
            else:
                if q[0] == 'press' and q[2]: lost.append(q[2])
                own_press('click', v, q[1], {})
            given[v['id']] = time.time(), n + 1, there_(cs); H.settle(.05, .6)
            if begun: end = max(end, time.time() + 20)
        return 'it did not come to an end' if begun else 'its window asks for no name'
    def lies_open():  # the page for it, beside the document (Inkscape): a field with the place of a file of this kind in it, and a button to write it
        try: v = top(); q = V.asks(v['title'], controls(v), False); return not a_dialog(v) and q[0] == 'name' and bool(re.search(r'[\\/].*\.' + re.escape(e) + '$', str(q[1].get('value') or ''), re.I))
        except Fail: return False
    def put_away(i, name):  # the page that was opened for this at the side lies over a third of the document: it is closed as a person does it, with the middle button on its tab. One that was open before stays. The tab is called like the command, and that of a document never is
        try: v = next(v for v in windows() if v['id'] == i); tab = next((c for c in controls(v) if c['role'] == 'tab' and V.bare(c['name']) == name), None); tab and own_press('click', v, tab, {'button': 'middle'})
        except (Fail, StopIteration): pass  # the file is written, and that was the job
    def ways():
        v = window(app); k = map_of(key_of(v))
        if NAT and not WIN and not k.get('items') and not a_dialog(v) and short(v) not in BROWSERS: walked(v, 8); k = map_of(key_of(v))  # nobody has learned it yet
        rows_ = commands_of(k); as_ = any(re.fullmatch(V.SAVE_AS, V.bare(n)) and not re.search(V.OTHER, V.bare(n)) for n, _ in rows_); out = [('click', ' > '.join(x)) for x in V.ways(rows_, e)[:4]]
        if WIN or as_: out = [x for x in out if not re.fullmatch(V.SAVES + '|save (project|document|file|image|picture)', V.bare(x[1].split(' > ')[-1]))]  # what has a name already is written over by the plain Save, without a question
        if not as_: out.insert(sum(V.fits(x.split(' > ')[-1], e) > 0 for _, x in out), ('key', ('cmd+s' if MAC else 'ctrl+s') if short(v) in BROWSERS else 'cmd+shift+s' if MAC else 'f12' if short(v) in ('winword', 'excel', 'powerpnt', 'mspaint') else 'ctrl+shift+s'))  # it tells of no such command: then the usual keys. A browser always asks for a name
        return out
    todo = [None]; no = {}; tries = 1; last = False; broken = []
    for i, way in enumerate(todo):  # first of all: is its window open already? At the end once more where the list did not name this kind
        had = {v['id'] for v in windows()}; last = i >= tries; why = ''; still = 0
        if way:
            try: press('click', app, way[1], 3) if way[0] == 'click' else one_key(top(), way[1]); still = int(way[0] == 'click' and bool(DOTS.search(way[1])) and there_are(had) <= had)
            except Fail as x:
                if not x.sent and x.code not in ('TIMEOUT', 'NO_EFFECT'): no.setdefault(str(x)[:160], []).append(way[1]); continue
                still = 2 * (x.code == 'NO_EFFECT')  # else it was pressed, and only did not answer while its window came up
            H.settle(.05, .8)
        elif not a_dialog(top()) and not (still := int(lies_open())): todo += ways(); tries = len(todo); continue
        why = through(had, way, still)
        if broken: raise Fail(f'{app} was not brought to write "{f.name}". {why}', 'OFF', sent=True)  # no other command helps: all of them bring up the same window
        if not why:
            size = -1; end = time.time() + 60
            while (x := f.stat()).st_size != size and time.time() < end: size = x.st_size; nap(.12, True)
            if V.is_it(f): break
            was = x; own[str(f)] = x.st_mtime_ns; why = f'it has written {f.name}, but no {e.upper()} into it: it writes the kind of {app} itself, whatever the name says'  # on with the next command, over this file
        if not way: todo += ways(); tries = len(todo)
        elif why.startswith('it knows no') and not last: todo.append(way)
        no.setdefault(why, []).append(way[1] if way else 'the window that was open')
    else: raise Fail(f'{app} was not brought to write "{f.name}". ' + '; '.join(f'{", ".join(dict.fromkeys(x))}: {why}' for why, x in no.items()), 'NOT_THERE', sent=bool(was))
    [put_away(*x) for x in aside[-1:]]; star = '*' not in w['title'] and any(v['id'] == w['id'] and '*' in v['title'] for v in windows())
    store(WRITTEN, {**dict(list(own.items())[-300:]), str(f): f.stat().st_mtime_ns}); return f'ok, written: {f} ({", ".join(x for x in (f"{size:,} bytes", V.told(f)) if x)})' + (f', "{part[-1]}" and not only what is selected' if part else '') + (f' It asked: {" ".join(lost)[:300]}' if lost else '') + ('. The * in its title came with that and stands for no change of yours' if star else '')
def take(c, a, secs):
    if NAT and a and clean(a[0]) in ('taskbar', 'tray') and (c in ('key', 'table') or c == 'type' and len(a) < 3) and window(a[0]):  # the mouse reaches these where they lie, but keys go to whatever has the cursor. That may be a panel of Windows which they are just opening (Start, Search, Task View), or an open menu
        f = lambda: H.root(H.U.GetForegroundWindow()) or 0; theirs = lambda: (k := H.cls(f())) in H.EDGE or k.startswith(('Windows.UI.Core', 'Xaml', 'ControlCenter')) or H.popup_open(); end = time.time() + min(secs, 1.5)
        while not theirs() and time.time() < end: nap(.03, True)
        if not theirs(): raise Fail(f'nothing was typed: {a[0]} does not have the cursor, "{H.title(f())[:60]}" has it. Click something in {a[0]} first; keys for Windows itself: pc key windows win+s', 'NOT_IN_FRONT')
    if c == 'hover': return hovered(*a[:3]), 'point'
    sure = CONFIRMED[:]; CONFIRMED.clear(); more = a[2:]; quoted = f'A name or a text of several words needs quotes: {c} {a[0]} "{" ".join(a[1:])}"' if a else ''  # what fits nothing is not dropped without a word: click word Save as would press Save
    if c == 'mark' and more and not (len(more) == 1 and more[0].isdigit() or len(more) == 2 and more[0] == 'to'): raise Fail(f'nothing was marked: behind the words only a number can stand, or to "the last words". {quoted}')
    if c in ('click', 'double', 'right') and any(more) and not (len(more) == 1 and HOLDS.match(more[0].lower())): raise Fail(f'nothing was pressed: behind the name only ctrl, shift, alt, middle or triple can stand. {quoted}')
    if c == 'drag' and len(a) > 4 and 'to' not in a and re.fullmatch(r'(ctrl|shift|alt|right)(\+(ctrl|shift|alt|right))*', a[-1].lower()): raise Fail(f'nothing was dragged: {a[-1]} goes with two places, not along several points' + ('' if 'right' in a[-1].lower() else f'. In pc py: hold("{a[0]}", "{a[-1]}"); drag(..); release()'))
    if c == 'place': a = [a[0], ' '.join(a[1:]) or 'full']
    if c == 'mark': return marked_words(*a), 'text'
    if c in ('click', 'double', 'right'):
        lay = H.U.GetForegroundWindow() if NAT and c == 'click' and clean(a[1]) in ANSWERS else None; r = press(c, a[0], a[1], secs, *a[2:3])
        if lay and H.cls(lay) in ('#32770', 'NUIDialog', 'bosa_sdm_msword'):  # a question that was answered goes away: the next key is not to land in it
            end = time.time() + .6
            while H.U.IsWindow(lay) and H.U.IsWindowVisible(lay) and time.time() < end: nap(.02, True)
        return r
    if c == 'table': return tabled(a[0], a[1:]), 'text'
    if c == 'scroll': return scrolled(a[0], *a[1:]), 'point'
    if c == 'place': return placed(a[0], *a[1:2]), 'point'
    if c == 'close': return closed(a[0], a[1:] == ['discard']), 'window'
    if c == 'save': return saved(*to_write(a)[:3]), 'cell'  # like a name in a document: what others could repeat ends here
    if c == 'type': return typing(a[0], *(a[2:0:-1] if len(a) > 2 and isinstance(a[2], Block) else a[1:3]), secs=secs), 'text'  # a text of several lines is never the name of a field, whatever stands first
    if c == 'key':
        w = same(a[0])
        if sure == [w['id']] and [k.lower() for k in a[1:]] in (['return'], ['enter']): return 'ok (the field had taken it already)', 'key'
        if NAT and os.environ.get('PC_HANDS') != 'off':
            r = 'ok'; lost_ = []
            if a[1].lower() == 'alt' and len(a) > 3 and w['id'] not in GROWN and small_ribbon(w) and (was := H.grow(w['hwnd'])): GROWN[w['id']] = (w['hwnd'], was); time.sleep(.25); H.settle(.05, 1)  # the letters lead through a ribbon as it lies open in a large window. What is folded up in a small one has others
            for i, k in enumerate(a[1:]):
                if i and (f := next((v for v in windows() if v['is_focused']), None)) and f['id'] != w['id'] and f['pid'] == w['pid']: w = f
                if not WIN and k.lower() in ('return', 'enter') and w.get('cls') == '#32770' and time.time() - max(H.LAST[0], getattr(E, 'WROTE', [0])[0]) < 1.5: ready_for(w)
                try: r = one_key(w, k) or r
                except Fail as e: latin_off(); e.sent = e.sent or i > 0; raise
                if WIN and k.lower() not in ('escape', 'esc') and others_front(w) and H.U.IsWindowVisible(w['hwnd']) and H.cls(w['hwnd']) not in H.EDGE: lost_.append((k, H.known_as(H.root(H.U.GetForegroundWindow()))))  # what a key brings up takes longer than this
                if a[1].lower() == 'alt' and len(a) > 2: H.settle(.05, .8)  # through the menus by letters: each one opens what the next one is meant for
                elif len(a) > 2: time.sleep(.01)
            latin_off(); H.settle(.016, .6, not any(re.search(r'\+|^f\d|esc', k.lower()) for k in a[1:])); SEEN.clear()
            if not WIN and w.get('cls') == '#32770' and a[-1].lower() in ('return', 'enter', 'escape'):  # a window for saving writes the file first and then goes, half a second later: what comes next is not to land in it
                end = time.time() + .9
                while H.U.IsWindow(w['hwnd']) and H.U.IsWindowVisible(w['hwnd']) and time.time() < end: nap(.02, True)
            if PENDING and a[1].lower() in ('return', 'enter', 'tab', 'up', 'down', 'left', 'right'):
                at, cell, text = PENDING; PENDING.clear()
                if text.strip() and not text.startswith('=') and (v := held(at)) is not None and not v.strip(): raise Fail(f'cell {cell} is empty, "{text[:60]}" did not get in', sent=True)
            return r + (f', but in the same moment "{lost_[-1][1]}" came to the front. If {" and ".join(dict.fromkeys(k for k, _ in lost_))} was not to bring that up, look whether it has arrived' if lost_ else ''), 'key'
        for k in a[1:]:
            k = k.lower().replace('enter', 'return')
            try: r = act('press', combo=k, **({'app': w['app_name']} if MAC else {'window_id': w['id']}))
            except Fail as e:
                if not MAC or e.sent or os.environ.get('PC_HANDS') == 'off': raise
                ad('focus_window', headed=True, window_id=w['id']); ad('press', headed=True, combo=k); r = 'ok (with the real keyboard)'  # a dialog and its program share a name: bring the one we mean to the front
        SEEN.clear(); return r, 'key'
    if c == 'wait' and len(a) < 2: raise Fail('wait for what? wait APP WORD [SECS], or wait APP still: until nothing moves in it any more')
    if c == 'wait' and clean(a[0]) == 'file': return filed(a[1], *[float(x) for x in a[2:3]]), 'window'
    if c == 'wait' and a[1] == 'still' and NAT: return at_rest(a[0], *[float(x) for x in a[2:3]]), 'window'
    if c == 'wait' and a[1] == 'idle' and not isinstance(a[1], Said) and NAT: return out_of_work(a[0], *[float(x) for x in a[2:3]]), 'window'
    if c == 'wait' and len(a) == 2 and NAT and not isinstance(a[1], Said) and re.fullmatch(r'\d{1,4}(\.\d+)?', a[1]) and not is_program(q := clean(a[0]).removesuffix('.exe')) and not any(q in (short(w), host_of(w), w['id']) for w in windows()): return comes_up(a[0], float(a[1])), 'window'  # wait "Save As" 15: no program is called that, so it is what is waited for, and for how long
    if c == 'wait': return wait(a[0], a[1], *[float(x) for x in a[2:3]])
    if c == 'drag': return dragged(a[0], a[1:]), 'point'
    if c == 'open': return opened(in_words(a)), 'open'
    raise Fail(f'"{c}" is not a step. Steps: click double right type key wait open')
def split(l):  # a line of steps as its words. A quote opens only at the beginning of a word, so don't is a word; "" inside quotes is one quote; a backslash is a folder sign
    out = []; i = 0; l = l.strip()
    def quoted(i):
        q = l[i]; s = ''; i += 1
        while True:
            j = l.find(q, i)
            if j < 0: raise Fail(f'a quote is opened and not closed: {l[:90]}')
            s += l[i:j]; i = j + 1
            if l[i:i + 1] != q: return s, i
            s += q; i += 1
    while i < len(l):
        if l[i].isspace(): i += 1; continue
        if l[i] in '"\'': s, i = quoted(i); s = Said(s)
        else:
            s = ''
            while i < len(l) and not l[i].isspace():
                if l[i] in '"\'' and s.endswith('='): t, i = quoted(i); s += t
                else: s += l[i]; i += 1
        out.append(s)
    return out
WHOLE = {'see', 'text', 'shot', 'look', 'tour', 'pause', 'draw', 'web', 'py', 'run', 'know', 'keys', 'study', 'play', 'clip', 'volume'}  # words that may stand in a pc do as well, though they are no steps that can be kept
HOLDS = re.compile(r'(ctrl|shift|alt|middle|triple)(\+(ctrl|shift|alt|middle|triple))*$')
class Block(str): pass  # a text of several lines, which some words take as their input
class Said(str): pass  # it stood in quotes
class Kept(list): pass  # a step that the word rest has brought back: it says already which program is meant
KEYISH = re.compile(r'(ctrl|control|shift|alt|altgr|win|cmd|super|meta|option)\+.+|up|down|left|right|return|enter|escape|esc|tab|backspace|delete|home|end|pageup|pagedown|f\d\d?', re.I)  # no program is called like that: key ctrl+home shift+right
def lacks(t):  # does this step leave out which program is meant?
    c, a = t[0].lstrip('?'), t[1:]
    if not c: c, a = a[0] if a else '', a[1:]
    return c in ('open', 'close') and (not a or a == ['discard']) or c in ('click', 'double', 'right') and (len(a) == 1 or len(a) == 2 and bool(HOLDS.match(a[1].lower()))) or c == 'type' and len(a) == 1 or c == 'key' and (len(a) == 1 or bool(KEYISH.fullmatch(a[0] if a else ''))) or c == 'wait' and (len(a) == 1 or len(a) == 2 and bool(re.fullmatch(r'[\d.]+', a[1]))) or c == 'table' and bool(a) and '|' in a[0] or c == 'scroll' and (not a or a[0] in ('up', 'down', 'left', 'right')) or c in ('hover', 'mark') and len(a) == 1 or c == 'save' and (len(a) == 1 or a[1:] == ['over']) or c in ('see', 'text', 'shot') and not a
def named_in(t, app):  # a line below [word] need not say word again
    c = t[0].lstrip('?'); i = 1 if c else 2
    if not c: c = t[1] if len(t) > 1 else ''
    a = t[i:]; same_ = lambda x: clean(x).removesuffix('.exe') in {clean(app).removesuffix('.exe'), clean(short(OPENED[app])) if app in OPENED else '', KNOWN.get(clean(app), clean(app))}
    if c in ('clip', 'volume') or c == 'key' and len(a) > 1 and clean(a[0]) in ('windows', 'system') or a and clean(a[0]) in OF_WINDOWS and not isinstance(a[0], Said) and not lacks(t): return t  # these belong to no program, or are one themselves
    if isinstance(t, Kept) and not lacks(t) or OF_NOBODY(c, a) or c in ('web', 'py', 'pause', 'clip', 'volume') or a and (c in ('key', 'keys', 'study') and clean(a[0]) in ('windows', 'system') or c != 'type' and clean(a[0]) in OF_WINDOWS) and not lacks(t) or c == 'look' and a[:1] == ['screen'] or c == 'draw' and a and not isinstance(a[0], Block) and not re.match(r'(size|save|place)=|.*\.svg$', a[0], re.I) or c == 'open' and a or a and not lacks(t) and not isinstance(a[0], Said) and (same_(a[0]) or is_program(clean(a[0]).removesuffix('.exe'))): return t
    return [*t[:i], app, *a]
REST = TMP / 'rest.json'  # what jobs had not done yet when they stopped, each under a number: {number: whose, when, its steps, which of them stopped, what these say}
TAKEN = []  # the numbers that this job has taken up
def left_over(groups, k, bad=None):  # GROUPS as parts() gives them, stopped in group K. BAD: part -> its steps from the one that stopped on. The number of what is left
    keep = lambda t: [{'text': str(x)} if isinstance(x, Block) else str(x) for x in t]; out = []; first = []
    for i, g in enumerate(groups[k:]):
        for j, (n, s) in enumerate(g):
            if not i:
                if (n, j) not in bad: continue
                s = bad[n, j]
            if out and not (i == 0 or j): out.append(['[', 'end'])  # what comes after a group waits for it
            if n: out.append(['[', n])
            if not i: first.append(len(out))
            out += [keep(q) for q in s]
    now = time.time(); r = {n: q for n, q in rests().items() if now - q['at'] < 7200}; n = str(max(map(int, r), default=0) + 1); store(REST, {**dict(list(r.items())[-30:]), n: {'who': asker(), 'at': now, 'steps': out, 'first': first, 'says': '; '.join(shlex.join(map(str, out[i]))[:60] for i in first if i < len(out) and not any(isinstance(x, dict) for x in out[i]))}}); return n
def rests(): r = load(REST, {}); return {n: q for n, q in r.items() if time.time() - q.get('at', 0) < 7200} if isinstance(r, dict) and all(isinstance(q, dict) and 'who' in q for q in r.values()) else {}
def rest(a):  # the lines that are left, for the place where the word rest stands: rest, rest skip, rest 3, rest 3 skip
    r = rests(); n = next((x for x in a if x.isdigit()), None); mine = [k for k, q in r.items() if q['who'] == asker() and k not in TAKEN]; last = [k for k in mine if not r[k].get('old')]
    if n is None and mine and len(last) != 1: raise Fail(('nothing is left over from the last pc do. From earlier ones: ' if not last else 'several jobs are left over, name the one that is meant: ') + ', '.join(f'rest {k} ({r[k]["says"]})' for k in mine[-6:]))
    n = n or next(iter(last), None)
    if n not in r or not r[n]['steps']: raise Fail('nothing is left over' + (' from the last pc do' if n is None else f' under the number {n}'))
    TAKEN.append(n); return [(list if s[0] == '[' else Kept)(Block(x['text']) if isinstance(x, dict) else x for x in s) for i, s in enumerate(r[n]['steps']) if not ('skip' in a and i in r[n]['first'])]
def lines_of(steps, entries=()):  # steps as they are written in a pc do, each with the name of its program. ENTRIES: which of them chose something in a list or a tree
    out = []; word = lambda x: '"' + str(x).replace('"', '""') + '"' if not str(x) or isinstance(x, Said) or re.search(r'[\s"]', str(x)) or re.match(r'[#\[]|<<', str(x)) else str(x)
    for i, t in enumerate(steps):
        if i in entries: out.append('# entry')
        b = t[-1] if isinstance(t[-1], Block) or len(t) > 1 and '\n' in str(t[-1]) else None; end = 'END'
        while b is not None and any(l.strip() == end for l in b.split('\n')): end += 'X'
        out.append(' '.join([str(t[0]), *(word(x) for x in (t[1:] if b is None else t[1:-1])), *([] if b is None else [f'<<{end}'])]))
        if b is not None: out += [*b.split('\n'), end]
    return '\n'.join(out)
def script(text):  # the steps of a pc do. A text of several lines:  type notepad <<END, the lines, END. Everything is understood before the first step is taken
    out = []; rows = iter(enumerate(text.splitlines(), 1))
    for n, l in rows:
        if not l.strip() or l.lstrip().startswith('#'): continue
        if m := re.fullmatch(r'\s*\[([^\[\]"]*)\]\s*', l): out.append(['[', m[1].strip()]); continue
        try: t = split(l)
        except Fail as e: raise Fail(f'line {n}: {e}. Nothing was done') from None
        if m := re.fullmatch(r'<<(\w+)', t[-1]):
            block = []
            for _, k in rows:
                if k.strip() == m[1]: break
                block.append(k)
            else: raise Fail(f'line {n}: the text that begins there never ends with {m[1]}. Nothing was done')
            t[-1] = Block('\n'.join(block))
        verb = t[0].lstrip('?') or (t[1] if len(t) > 1 else '')
        if verb == 'rest' and all(x == 'skip' or x.isdigit() for x in t[1:]): under = next((x[1] for x in reversed(out) if x[0] == '['), ''); under = [['[', under]] if clean(under) not in ('', 'end', 'then') else []; got = rest(t[1:]); got = [x for i, x in enumerate(got) if x[0] != 'look' or i < len(got) - 1 or not re.search(r'^\s*look\b', text, re.M)]; out += ([['[', 'end']] if out else []) + (under if got and got[0][0] != '[' else []) + got + ([['[', 'end'], *under] if under and any(x[0] == '[' for x in got) else []); continue  # after what stands before it, never at the same time
        if verb not in STEPS | WHOLE | {'open'}: raise Fail(f'line {n}: "{verb}" is not a step. Steps: {" ".join(sorted(STEPS | {"open"}))}; also {" ".join(sorted(WHOLE))}. Nothing was done')
        out.append(t)
    return out
OF_NOBODY = lambda c, a: c == 'wait' and len(a) > 1 and clean(a[0]) == 'file' or c in ('click', 'double', 'right', 'hover', 'drag', 'scroll') and len(a) > 1 and clean(a[0]) == 'screen' and bool(re.fullmatch(POINT, str(a[1])))  # steps that belong to no program
def going_on(steps):  # a line that does not say in which program goes on in the one of the line before it
    out = []; app = None
    for t in steps:
        c = t[0].lstrip('?'); i = 1 if c else 2; c = c or (t[1] if len(t) > 1 else ''); a = t[i:]
        if c in STEPS and lacks(t) and not (c == 'wait' and len(a) == 2 and is_program(clean(a[0]).removesuffix('.exe'))) and not isinstance(t, Kept):
            if app is None:
                if c == 'wait' and len(a) == 2: out.append(t); continue
                raise Fail(f'"{" ".join(map(str, t))[:80]}" does not say in which program: {c} APP .. , or put a line [APP] before it. Nothing was done')
            t = [*t[:i], app, *a]
        elif a and c in STEPS | {'open'} and not OF_NOBODY(c, a) or a and c in ('see', 'text', 'shot', 'look', 'tour', 'draw', 'run', 'keys', 'study') and (is_program(q := clean(str(a[0])).removesuffix('.exe')) or any(q in (short(w), host_of(w)) for w in EVERY)): app = a[0]
        out.append(t)
    return out
def parts(steps):  # [[(name, its steps), ..], ..]: what stands together in one list is done at the same time
    out = [[('', [])]]
    for t in steps:
        if t[0] != '[': out[-1][-1][1].append(t); continue
        name = t[1]
        if clean(name) in ('', 'end', 'then'): out.append([('', [])])
        elif out[-1][-1][0]: out[-1].append((name, []))
        else: out.append([(name, [])])
    out = [[(n, s) for n, s in g if s] for g in out]
    return [[(n, [named_in(t, app) for t in s] if n and (is_program(clean(app)) or any(map(lacks, s))) else going_on(s)) for n, s in g for app in [re.split(r'\s*:\s*|\s+#', n)[0]]] for g in out if g]
def perform(steps):  # the steps of a pc do. Parts that begin with a [name] go on at the same time
    PLAYING[0] = True
    try: return performed(steps)
    finally: PLAYING[0] = False
def performed(steps):
    if load(REST, None): r = rests(); me_ = asker(); store(REST, {n: {**q, 'old': True} if q['who'] == me_ else q for n, q in r.items() if n not in TAKEN}); TAKEN.clear()  # taken up: from now on it is done, or left over anew
    try: return performed_(steps)
    except Fail as e:
        if getattr(e, 'left', None) is None: raise
        n = left_over(*e.left); r = rests(); many = len(r[n]['first']) > 1; word = 'rest' if sum(q['who'] == asker() and not q.get('old') for q in r.values()) < 2 else f'rest {n}'; raise Fail(f'{e}. In the next pc do the line "{word}" goes on with {"these steps" if many else "that step"}, "{word} skip" leaves {"them" if many else "it"} out', e.code, e.sent) from None
def performed_(steps):
    windows(); groups = parts(steps);  # which programs are open tells whether a word in a step is the name of one
    done = []; t0 = time.time()
    if not groups: raise Fail('there are no steps in that')
    def stopped_(e, k, bad): e.left = (groups, k, bad) if all(v is not None for v in bad.values()) else None; return e
    if len(groups) == 1 and len(groups[0]) == 1:
        try: return play(groups[0][0][1])
        except Fail as e: raise stopped_(e, 0, {(groups[0][0][0], 0): getattr(e, 'left', None)})
    def kept(): store(LAST, [unsaid(t) for t in done])
    for k, g in enumerate(groups):
        if len(g) == 1:
            try: done += play(g[0][1])
            except Fail as e: done += load(LAST, []); kept(); raise stopped_(Fail(f'{"[" + g[0][0] + "] " if g[0][0] else ""}{e}' + ('' if not k else '. The parts before it are done')), k, {(g[0][0], 0): getattr(e, 'left', None)}) from None
            continue
        before = {w['id'] for w in windows()}; r = L.together([(n, lambda s=s: play(s, quiet=True)) for n, s in g], blank)
        for _, d, _ in r: done += d or []
        kept(); news(before, g[-1][1][-1][1] if len(g[-1][1][-1]) > 1 else None)
        if bad := [(n, e) for n, _, e in r if e]:
            if any(isinstance(e, SystemExit) for _, e in bad): raise SystemExit(130)
            raise stopped_(Fail('\n'.join(f'[{n}] {e if isinstance(e, Fail) else broken(e, "")}' for n, e in bad) + (f'\nThe other parts are done: {", ".join(n for n, _, e in r if not e)}' if len(bad) < len(r) else '') + (f'\nWhat follows after them was not begun' if k < len(groups) - 1 else '')), k, {(n, j): getattr(e, 'left', None) for j, (n, _, e) in enumerate(r) if e})
    kept(); print(f'all in {time.time() - t0:.1f} s'); return done
def blank():  # the table of a lane that has just begun
    STEPPED[:] = ['', set(), 0]; BROUGHT.clear()
    LAST_KEY[:] = [0, '', None]; CALLED[:] = [0, set()]; COMING[:] = [0, set()]; PENDING.clear(); WORD[:] = ['', (0, 0, 0, 0), 0]; ONCE.clear(); LOOKED_AT.clear(); LEFT.clear(); SENT[0] = False; FREE[0] = TIED[0] = 0; PROVEN[:] = [None, 0]; TIRED.clear(); USED.clear(); MEANT.clear(); GROWN.clear(); PICKED.clear(); DIARY.clear(); TRAIL.clear(); TAKEN.clear(); IN_PY[0] = False; PLAYING[0] = FIRST_ONE[0] = True; ADDS[0] = DRAGS[0] = False; SLID[:] = None, 0; UNROLLED[:] = None, [], 0, False, set()
    if NAT: E.SAFE[0] = False
def rowed(t):  # what stands inside an entry of a list or a table belongs to it: one line with all its columns
    out = []; i = 0; ROWS = ('option', 'listitem', 'row', 'treeitem')
    while i < len(t):
        c = t[i]; i += 1
        if c['role'] in ROWS and 'depth' in c:
            inner = []; j = i; name = clean(c.get('name'))
            while j < len(t) and t[j].get('depth', 0) > c['depth'] and t[j].get('page') == c.get('page') and t[j]['role'] not in ROWS: inner.append(t[j]); j += 1
            if inner and all(x['role'] in ('statictext', 'cell', 'image', 'group') or x['role'] == 'textfield' and not x.get('value') for x in inner):
                say = [q for x in inner if x['role'] in ('statictext', 'cell', 'textfield') and (q := re.sub('[\ue000-\uf8ff]', '', str(x.get('value') or x.get('name') or '')).strip()) and re.search(r'\w', q) and clean(q) not in name]; say = list(dict.fromkeys(say)) if len(set(say)) < len(say) / 2 + 1 and len(say) > 6 else say
                if len(say) <= 14: c = {**c, 'value': c.get('value') or ', '.join(say) or None}; i = j
        out.append(c)
    return out
def listed(t, most=60):  # controls in few words: neighbours of one kind share a line
    t = rowed(t); void = lambda c: c['role'] == 'cell' and c.get('value') in (None, '', c.get('name')) and re.fullmatch(r'"?[A-Z]{1,3}\d+"?', str(c.get('name') or '')) and 'selected' not in (c.get('states') or [])
    bare = [c['name'] for c in t if void(c)]; t = [c for c in t if not void(c)] if len(bare) > 30 else t  # an empty sheet has hundreds of cells, and nothing stands in them: one line for them all
    out = []; last = None; seen = set(); n = 0
    for c in t:
        name = re.sub(r'\s+', ' ', str(c.get('name') or '')).strip(); v = c.get('value'); v = '' if v in (None, '', c.get('name')) else re.sub(r'\s+', ' ', str(v))[:110]; kind = ('[' + c['page'] + '] ' if c.get('page') else '') + c['role']; st = c.get('states') or []
        if not name and not v or c['role'] == 'statictext' and (name in seen or len(name) < 2) or c['role'] in ('scrollbar', 'handle', 'image') and not v or (kind, name, v) in seen: continue
        seen |= {name, (kind, name, v)}; n += 1
        if n > most: out.append(f'... more: add a WORD to filter'); break
        word = name[:90] + (f' = {v}' if v else '') + (' (off)' if 'disabled' in st else ' (on)' if {'checked', 'selected', 'pressed'} & set(st) and c['role'] not in ('option', 'cell') else '')
        if kind == last and len(out[-1]) < 220: out[-1] += ' | ' + word
        else: out.append(f'{kind}: {word}')
        last = kind
    return out + ([f'cell: {bare[0]} .. {bare[-1]}: {len(bare)} cells with nothing else in them'] if len(bare) > 30 else [])
def on_its_face(w, most=600):  # what a window says that tells nothing of its controls: the words on its picture, line by line
    try: return ' / '.join(x['name'] for x in reads(w) if not x.get('part') and len(same_words(x['name'])) > 1 and same_words(x['name']) != same_words(w['title']))[:most]
    except Fail: return ''
def only_frame(lines): return not any(re.sub(r'^[a-z]+: *', '', l) and not all(clean(re.sub(r'\(\w+\)$', '', x)) in (*FRAME, '') for x in re.sub(r'^[a-z]+: *', '', l).split(' | ')) for l in lines if not re.match(r'(group|handle|window|titlebar|scrollbar):', l))
INSIDE = {}  # window: the dialog in it that has been told of
def laid_over(w): return getattr(E, 'over', lambda h: None)(w['hwnd'])  # a dialog that the program shows inside its window: (which one, its name)
def in_the_way(w):
    o = laid_over(w) if NAT else None; n = o[1] if o else None if a_dialog(w) else next((c['name'] for c in LOOKED_AT if c['role'] == 'dialog' and c.get('name') and c.get('win') == w['id'] and (c.get('bounds') or w['bounds'])['width'] < w['bounds']['width']), None)
    return '' if n is None else f'. The dialog "{n[:60]}" lies over the rest of that window: answer or close it first'
NO_ENTRY = ('menu', 'window', 'group', 'separator', 'list', 'listbox', 'pane'); EMPTY = set(); OPEN_ = {}  # {window of an open menu: (what was told of it, is it a menu)}, on Windows
def told_open(w):  # on Windows: what is in a menu or a list that has opened, line by line. Told once as long as it stays open, and never when pc open has told it already
    hs = [h for h in E.popups(w['pid']) if h != w['hwnd']] if short(w) not in BROWSERS else []; [OPEN_.pop(h) for h in list(OPEN_) if h not in hs]; out = []; k = map_of(key_of(w)).get('items', {}) if hs else {}; sure = E.open_menus(w['pid']) if hs else []; said = set(); entry = ('menuitem', 'option', 'listitem', 'treeitem', 'radiobutton')
    for h in hs[:3]:
        if h not in sure and OPEN_.get(h) == ([], False): continue  # tools that a program lets lie over its window all the time: looked into once
        try: its = [c for c in labelled(E.in_menu(h, w['hwnd']), 'menu') if c['role'] not in NO_ENTRY and c.get('name') and (c['role'] in entry or (c.get('bounds') or {}).get('width'))]
        except Fail: OPEN_.setdefault(h, ([], False)); continue
        if not any(c['role'] in entry for c in its): its and OPEN_.__setitem__(h, ([], False)); continue  # an explanation, or tools. With nothing in it yet it may still become a menu
        names_, old = [c['name'] for c in its], OPEN_.get(h, ([],))[0]; new = [c for c in its if c['name'] not in said and not (c['name'] in old and set(old) <= set(names_))]; said |= set(names_)  # WPF tells what is in the further menu once more in the first one
        if names_ != old: OPEN_[h] = names_, any(c['role'] == 'menuitem' for c in its); out += [] if not new or sum(clean(x) in k for x in names_) > .7 * len(names_) else listed(new, 12)
    return out
def news(before, app=None):  # what the last steps have changed: new windows with what they say, and where the cursor is
    def again_(v):
        if not (UNROLLED[1] and UNROLLED[3] is True and came_by(v) and shut_since(v) and unroll(v)): return False
        print('a window that came up has shut the menu: it was opened again'); [OPEN_.pop(h, None) for h in hangs(v)]; return True
    if not NAT or getattr(L.me(), 'hushed', False): return  # between the parts of a job that is done again nobody reads it, and the next step waits for what it needs
    H.settle(.04, .5); p = getattr(RUNS.get(app), 'pid', 0) or next((w['pid'] for w in windows() if app and app.lower().removesuffix('.exe') in short(w)), 0); since = time.time(); end = since + 1.5; n, t = H.worked(p) if p else 0, time.perf_counter(); old = n, t; long = .13 if since - H.LAST[0] < .6 and (H.modern(H.U.GetForegroundWindow()) or H.stirred(p)) else .06  # when the last step has moved something, what it brings may take longer
    while p and time.time() < end:  # until the program has done what the last step has started: a complaint about it comes only then
        H.nap(.02, True); m, u, now = H.worked(p), time.perf_counter(), time.time(); steady = False
        if m - n > .15 * (u - t) + .001: since = now  # it is at work
        n, t = m, u
        if u - old[1] > .13: steady = m - old[0] < .02; old = m, u  # or it works only for a moment now and then, as one does that shows something moving
        if (steady or now - since > long) and now - H.LAST[0] > .12 and not H.stuck(H.U.GetForegroundWindow()) or {w['id'] for w in windows() if w['pid'] == p} - before:
            if not as_letter(): break
    if (q := wants_password()) and q['id'] not in before: return print(waits_for(q))
    ws = windows(); own_names = {short(w) for w in OPENED.values()}; own = {w['pid'] for w in ws if app and app.lower().removesuffix('.exe') in short(w)}
    for w in [w for w in ws if w['id'] not in before and (w['is_focused'] or w['pid'] in own) and w['bounds']['width'] > 90][:2]:
        asks = H.U.GetWindow(w['hwnd'], 4) or w['bounds']['width'] < 700 * H.U.GetDpiForWindow(w['hwnd']) / 96 and short(w) not in own_names  # a dialog: what it says matters. The window of a program that was opened needs only its name
        try:
            says = listed(tree(w), 24) if asks else []; end = time.time() + .15
            while asks and not says and time.time() < end: H.nap(.03); says = listed(tree(w), 24)  # it has come up this very moment and is still empty
            if (asks or bare(tree(w))) and only_frame(says) and (x := on_its_face(w)): says = ['on its picture stands: ' + x]
            print(f'new window: {short(w)} "{w["title"][:70]}"' + ''.join('\n   ' + l[:640 if len(says) == 1 else 260] for l in says))
        except Fail: pass
    if v := next((v for v in ws if v['id'] == UNROLLED[0]), None) if UNROLLED[1] else None:
        if UNROLLED[3] is None and hangs(v): UNROLLED[3] = True
        if again_(v): ws = windows()
    if not WIN and not own and (r := RUNS.get(app)) and not H.alive(r.pid): print(f'{app} is not open any more' + (': it has crashed' if r.crashed() else ''))
    f = next((w for w in ws if w['is_focused']), None); o = laid_over(f) if f else None
    if o and INSIDE.get(f['id']) != o[0]:
        INSIDE[f['id']] = o[0]
        try: print(f'new dialog inside {short(f)} "{f["title"][:70]}": {o[1][:70]}' + ''.join('\n   ' + l[:260] for l in listed(tree(f), 24)))
        except Fail: pass
    elif f and not o: INSIDE.pop(f['id'], None)
    if f: names_a_file(f)
    if f:  # a menu or a list that has opened: what is in it, so that nobody has to look
        try:
            in_it = told_open(f) if WIN else listed([c for c in pages(f) if c['role'] not in NO_ENTRY], 24); end = time.time() + .6
            while WIN and UNROLLED[1] and UNROLLED[0] == f['id'] and short(f) not in BROWSERS and time.time() < end and (bare_ := [h for h in E.open_menus(f['pid']) if h not in UNROLLED[4] and h not in EMPTY and not OPEN_.get(h, ([],))[0] and not E.a_hint(h)]): H.nap(.04, True); in_it += told_open(f); time.time() < end or EMPTY.update(bare_)  # a menu comes up bare and gets its entries a moment later
            if WIN and not in_it and UNROLLED[0] == f['id'] and again_(f): in_it = told_open(f)  # or somebody has shut it in this very moment
            [print('open in it: ' + l[:260]) for l in in_it]
        except Fail: pass
    if f and H.stuck(f['hwnd'], 200): return print(f'in front now: {short(f)} "{f["title"][:70]}". It is at work and answers nobody at the moment: pc wait {short(f)} idle 300 waits until it is done')  # nothing in it can be read now, and nobody has to wait for that
    try: n = E.focused() if f else None
    except Fail: n = None
    if f and ws:
        try: new_face(f)
        except Fail: pass
    if f: print(f'in front now: {short(f)} "{f["title"][:70]}"' + (f', in it the dialog "{o[1][:70]}"' if o else '') + (f', cursor in {n["role"]} "{(n.get("name") or "")[:40]}"' + (f' = {str(n["value"])[:60]!r}' if n.get('value') else '') if n and n.get('role') in ('textfield', 'searchfield', 'document', 'cell', 'combobox') else ''))
# ---- steps in a row: typing and plain keys at one and the same program. What takes time (which window, which control, what is in it) is asked once at the beginning and once at the end.
# In between only what Windows itself knows at once: is that window still in front, and does that control still have the cursor? Whatever is not certain is left to the old way, step by step
LOOKS = {'ctrl+b', 'ctrl+i', 'ctrl+u'}  # in Word: how the next signs look. Taking a text back may forget these
SETS = LOOKS | {'ctrl+e', 'ctrl+j', 'ctrl+l', 'ctrl+r', 'ctrl+0', 'ctrl+1', 'ctrl+2', 'ctrl+5', 'ctrl+alt+1', 'ctrl+alt+2', 'ctrl+alt+3', 'ctrl+shift+n', 'ctrl+shift+l'}  # and those of the paragraph. None of them brings up anything
MOVES = {'return': (1, 0), 'tab': (0, 1), 'down': (1, 0), 'up': (-1, 0), 'right': (0, 1), 'left': (0, -1)}  # in a table
TIRED = {}  # places where it did not work: not tried a third time in the same job
PROVEN = [None, 0]  # where a program that tells nothing about its text was seen to take some, and when
def keys_of(t): return [k.lower().replace('enter', 'return') for k in t[2:]]
def in_a_row(steps):  # how many of them, from the first one on, could go together. Not one with ?, a field, several lines, or signs only: ---, which programs turn into something else
    n = 0
    for t in steps:
        if len(t) < 3 or t[1] != steps[0][1] or not (t[0] == 'type' and len(t) == 3 and same_words(t[2]) and not re.search(r'[\r\n\t]', t[2]) or t[0] == 'key' and set(keys_of(t)) <= SETS | set(MOVES)): break
        n += 1
    return n
def place(w, g):  # what kind of place this control is, as far as Windows knows it without asking anybody
    c = H.cls(g).lower() if g else ''; return 'word' if c.startswith('_wwg') else 'cells' if c.startswith('excel') else 'lines' if g and c != 'richedit60w' and H.mark(g) else 'drawn' if short(w) == 'powerpnt' else ''
def stands(h, g): f = H.focus(); return H.is_front(h) and f.focus == g and not f.flags & 28
def burst(steps):  # what came of the first steps, [what happened, role] each, as many as went through together; [] when they have to be done one by one. The last one may be a Fail
    if not NAT or os.environ.get('PC_HANDS') == 'off' or (n := in_a_row(steps)) < 2 or PENDING or time.time() - COMING[0] < 3 or UNROLLED[1] and H.LAST[0] <= UNROLLED[2] or NAMING[0] and H.LAST[0] <= NAMING[2]: return []  # a menu or a field for a name may have been shut meanwhile: step() knows about that
    row = steps[:n]; app = row[0][1]; ONCE.clear(); wanted()
    try:
        windows()
        if needs_admin(app): return []
        popups(app); w = window(app)
        while ASKED.get(w['id'], L.me()) is not L.me(): wanted(); L.aside(time.sleep, .1)
        h = w['hwnd']; g = H.focus().focus; k = place(w, g) if H.is_front(h) else None; on = None
        if TIRED.get((h, g), 0) > 1 or k == 'lines' and row[0][0] == 'key' and not H.many_lines(g) or k == '' and (row[0][0] == 'key' or not any(t[0] == 'key' and keys_of(t) == ['tab'] for t in row)) or k == 'drawn' and (PROVEN[0] != (h, g) or H.LAST[0] > PROVEN[1] or time.time() - PROVEN[1] > 4): return []  # nothing is known there, a return could press a button; and a while later the person may have clicked somewhere else
        if k != 'drawn':
            g, on = cursor(w); k = place(w, g)
            if k == 'drawn': return []  # it was not in front, so nothing is proven
        if not g: TIRED[h, H.focus().focus] = 2; return []  # a control of another process: waited for once, not at every step
        if k == 'lines' and row[0][0] == 'key' and not H.many_lines(g) or not g or not stands(h, g): return []
        if app not in RUNS: RUNS[app] = H.Held(w['pid'])
    except Fail: return []  # the old way says what is wrong, or does something about it
    out = {'word': in_text, 'cells': in_cells, 'lines': in_lines, 'drawn': in_drawn, '': in_text}[k](w, g, on or {}, row)
    if not out:  # looked at for nothing: that costs time, so not at every step
        if out is None or k != 'drawn': TIRED[h, g] = TIRED.get((h, g), 0) + 1
        return []
    did = [t for t, r in zip(row, out) if not isinstance(r, Fail)]
    if any(t[0] == 'key' for t in did): SEEN.clear()
    if did and did[-1][0] == 'type': LAST_KEY[:] = time.time(), '', None  # the last key is no longer the last thing: a wait must not press ctrl+b once more, and what ctrl+a had marked is gone
    if did: UNTOUCHED.clear(); store(PAST, (load(PAST, []) + [[*unsaid(t), r[1]] for t, r in zip(did, out)])[-80:]); DIARY.extend((re.sub(r'\W+', '-', short(w)).strip('-'), list(t), r[1]) for t, r in zip(did, out) if short(w) not in BROWSERS)
    if out and isinstance(out[-1], Fail) and (said := rescue(app, out[-1])): p_ = getattr(RUNS.get(app), 'pid', None); out[-1] = Fail(said, 'RESTARTED', True); out[-1].pid = p_
    return out
MARKS = re.compile('(?m)^(?:[\ue000-\uf8ff\u2022\u25cf\u25cb\u25aa\u25a0]|\\d{1,3}[.)]) ?')  # what a list writes before its lines
def lined(t): return MARKS.sub('', re.sub(r' ?\n ?', '\n', re.sub(r'[^\S\n]+', ' ', str(t or '').translate({0x201c: '"', 0x201d: '"', 0x2018: "'", 0x2019: "'"}))))  # as plain(), but the lines stay lines
def alike(a, b):  # how many signs at the beginning are the same
    lo, hi = 0, min(len(a), len(b))
    while lo < hi: m = (lo + hi + 1) // 2; lo, hi = (m, hi) if a[:m] == b[:m] else (lo, m - 1)
    return lo
def came(old, now, want, over=False):  # has everything in WANT, texts and '\n', come into the text OLD? 2: just so, in one place. 1: with capitals, signs or empty lines of the program's own making. 0: no, or not yet
    if now is None: return 0
    a, b, t = lined(old), lined(now), lined(''.join(want)).strip(' ')
    if a == b and not over: return 0
    rows = want.count('\n'); twice = sum(p == q == '\n' for p, q in zip(['\n', *want], want)); more = b.count('\n') - a.count('\n'); bare_ = lambda s: len(s.replace('\n', ''))
    if not over and more < rows - twice and bare_(b) >= bare_(a) + bare_(t) - 1: return 0  # a line break is still on its way. The mark at the end of the text, which was there before, looks just like it
    if t and (rest := len(b) - len(t)) <= len(a) + 1:
        i, j = alike(a, b), alike(a[::-1], b[::-1])
        if b.find(t, max(0, rest - j - 1), i + len(t) + 1) >= 0: return 2 if (over or rest >= len(a) - 1) and (b.count('\n') >= rows + a.endswith('\n') if over else more >= rows) else 1  # the second: something is gone. It was selected, or the last of two equal lines is still on its way
    if not any(p != '\n' for p in want): return int(a != b)  # a return in an empty line of a list ends the list
    if not over and rows - twice > more: return 0
    words_ = lambda s: re.sub(r'[^\w\n]+', '', s).casefold(); rx = r'\n+(?:\d{1,3})?'.join(x for x in ''.join('\n' if p == '\n' else words_(lined(p)) for p in want).split('\n') if x)
    return int(len(re.findall(rx, words_(b))) > len(re.findall(rx, words_(a))) or over and bool(re.fullmatch(rx, words_(b).strip('\n'))))
def made(now, text):  # what a program has made of a text by itself; '' when it stands there as it was typed
    b, x = plain(now), plain(text); q = same_words(x)
    if x in b: return ''
    m = list(re.finditer(r'[^\w]*'.join(map(re.escape, q)), b, re.I)) if len(q) < 160 else []
    return f', it made that "{m[-1][0][:160]}"' if m else ', with changes of its own to capitals or signs' if q in same_words(b) else f', but near the end it now reads "...{b[-60:]}": look'
def in_lines(w, g, n, row):  # ordinary text fields of Windows, also Notepad: they tell at once how much they hold, so every single step is looked at. A sent message overtakes the keys that still wait, so each key has to show first
    h = w['hwnd']; out = []; parts = {g: []}
    def moved(was, secs):  # something was written, or the cursor has gone somewhere else
        begun = time.time(); end = begun + secs
        while (same_ := (now := H.mark(g)) in (was, None) and stands(h, g)) and time.time() < (begun + 5 if now is None else end):
            if now is None: end = time.time() + secs  # no answer is no sign that something was written: it is busy, and the key still waits
            time.sleep(.003)
        return not same_ or now is None
    try:
        for i, t in enumerate(row):
            wanted(); ks = keys_of(t); j = 0
            if not stands(h, g) or not (was := H.mark(g)): break
            if t[0] == 'type':
                ok = H.insert(g, t[2])
                if ok is None: break
                if ok is False: raise Fail('the program did not take the text in time', 'TIMEOUT', True)
                if not moved(was, .2): break  # nothing went in
                parts[g].append((i, t[2])); out.append(['ok', 'text'])
            elif set(ks) == {'return'} and H.many_lines(g):
                for j, k in enumerate(ks):
                    if j and not stands(h, g): raise Fail(f'after {j} of {len(ks)} keys something else had the cursor', 'NOT_IN_FRONT')
                    was = H.mark(g); H.tap(h, k)
                    if not moved(was, .5): H.tap(h, k); moved(was, .5)  # keys do get lost
                    if was and (now := H.mark(g)) and now[0] < was[0]: parts[g].clear()  # a chat: what was typed is sent, and no longer looked for here
                LAST_KEY[:] = time.time(), 'return', was; out.append(['ok', 'key'])
            elif ks == ['tab']:
                H.tap(h, 'tab'); ok = moved(was, .4); LAST_KEY[:] = time.time(), 'tab', None; out.append(['ok', 'key'])
                if not ok or not H.is_front(h): break
                g = H.focus().focus
                if place(w, g) != 'lines': break  # a button, a list: letters would press things there
                parts.setdefault(g, [])
            else: break
    except Fail as e:
        if e.sent or j: e.sent = True; return [*out, e]  # not from the beginning again: some of its keys are done
        return out  # nothing of this step has gone out: the old way does it
    for g, got in parts.items():
        if got and (now := H.holds(g)) is not None:  # one that sets things its own way has done so by now
            for i, x in got: out[i][0] += made(now, x)
    if out and out[-1][1] == 'key': H.settle(.03, .4)
    return out
def in_text(w, g, n, row):  # Word, and fields that tell what they hold. In Word signs and keys wait in one queue, in their order; what has come of them is read before anything is pressed with ctrl, and at the end. Elsewhere after every text
    h = w['hwnd']; ref = n.get('ref_id'); word = place(w, g) == 'word'; fields = ('textfield', 'searchfield', 'textarea')
    can = lambda n: 'readonly' not in (n.get('states') or []) and (word or n.get('role') in (*fields, 'document'))
    old = E.text_of(ref) if ref and can(n) else None; over = time.time() - LAST_KEY[0] < 6 and LAST_KEY[1] in ('ctrl+a', 'cmd+a')
    if old is None or len(old) > 199000: return None
    out, sent, sure = [], [], 0; lent = H.Lent(); fresh = first = looks = False; calm = True; same_typed = lambda x: x[0].isupper() and re.fullmatch(r'[\w ,.;:?!]+', x) and not re.search(r'[.?!] [a-z]|\d(st|nd|rd|th)\b|www', x)  # SENT: what was sent since the last proof, (step, text or '\n'). SURE: so many steps are proven. FRESH: the cursor is at the beginning of a new line. SAME_TYPED: a text in which Word would change nothing while it is typed, no quotes, list marks or capitals. CALM: no key waits in the queue any more
    def read():
        nonlocal ref
        if (now := E.text_of(ref)) is None and not H.stuck(h) and (m := E.focused()) and m.get('ref_id') and m.get('role') == n.get('role') and m.get('name') == n.get('name'): ref = m['ref_id']; now = E.text_of(ref)  # the program has put a new one in its place
        return now
    def proof():  # waits until all of it has come in
        nonlocal old, sure, over, first, looks, calm
        if sent:
            only = all(p == '\n' for _, p in sent); tries = 2 if len(sent) == 1 and 'pasted' in out[sent[0][0]][0] else 0; had = {v['id'] for v in EVERY}; begun = since = time.time(); end = begun + (.35 if only else 4); last = None; fit = 0; time.sleep(min(.3, sum(.003 * len(p) if 'pasted' not in out[i][0] else .02 for i, p in sent)))  # being read holds up the writing
            while not (fit := came(old, now := read(), [p for _, p in sent], over)) == 2 and not (fit and now == last and time.time() - since > .2):
                wanted(); t = time.time()
                if now != last: last, since, end = now, t, max(end, t + (.35 if only else 1))  # it is still coming in
                if t > begun + 30 and fit: break  # somebody else goes on writing there: it will not come to rest
                if tries and now == old and (not H.U.IsWindowEnabled(h) and sorry(w, had) or t - begun > .35 and WORK.still(w) > .1): tries -= 1; H.free_board(.2); H.press(h, 'ctrl+v'); begun = since = time.time(); end = begun + 4; continue  # somebody else held the clipboard when it wanted to paste
                if t > end or t > begun + 30:
                    if only: now = old if now is None else now; break  # as before: whether a return did something is not asked where nothing can be seen
                    m = H.cpu(w['pid']); time.sleep(.15)
                    if H.cpu(w['pid']) - m < .03 or t > begun + 12: return False
                    end = time.time() + .3  # it is at work, while nobody asks it anything
                time.sleep(.02)
            for i, p in sent:
                if p != '\n' and fit != 2: out[i][0] += made(now, p)
            first, looks, old, over = first or not only, looks and only, now, False; sent.clear(); calm = fit == 2  # a return of which nothing was seen may still wait
        sure = len(out); return True
    def wrong(e=None):  # it has not come in as it should. Taken back, so that it can be done step by step; or it is said what is there now
        TIRED[h, g] = 2; now = read(); end = time.time() + 3
        while time.time() < end and (time.sleep(.15) or now) != (now := read()): pass
        at = next((i for i, p in sent if p != '\n' and same_words(now).count(same_words(p)) <= same_words(old).count(same_words(p))), sent[0][0] if sent else sure)
        if now is None: return [*out[:sure], e or Fail('the program does not answer', 'APP_UNRESPONSIVE', True)]
        if e is None and now == old and not first: return [*out[:at], Fail(nowhere(h))]  # or one that does not tell: a second time it might be there twice
        try:
            i = still = 0; full = now
            if H.front(h) != h: raise Fail('a window of its own lies in front of it', 'NOT_IN_FRONT', True)  # ctrl+z would go there
            while still < 2 and lined(now) != lined(old) and i < 2 * len(sent) + 4 and (not i or over or len(now) >= len(old)):
                H.press(H.front(h), 'ctrl+z'); i += 1; end = time.time() + .5; was = now
                while (now := E.text_of(ref)) == was and time.time() < end: time.sleep(.02)
                if now is None: raise Fail('the program does not answer', 'APP_UNRESPONSIVE', True)
                still = still + 1 if now == was else 0
            if lined(now) == lined(old) and not (looks and i):
                if over: H.press(H.front(h), 'ctrl+a'); LAST_KEY[:] = time.time(), 'ctrl+a', None
                sent.clear(); return out[:sure]
            for _ in range(i):  # and not once too often: with nothing left to bring back, ctrl+y does the last thing again
                if E.text_of(ref) == full: break
                H.press(H.front(h), 'ctrl+y'); H.settle(.03, .3)
        except Fail as x: e = e or x
        now = plain(E.text_of(ref)); return [*out[:at], Fail((f'{e}. ' if e else '') + f'typed, but it did not arrive as it was. Near the end it now reads "...{now[-160:]}"', getattr(e, 'code', ''), True)]
    try:
        for i, t in enumerate(row):
            wanted(); ks = keys_of(t)
            if not stands(h, g): break
            if t[0] == 'type':
                x = t[2]
                if not word:  # as a single step does it: straight into an empty field, a long one as a paste, else as signs. Signs alone would be slower, and the line for addresses would complete them
                    try: out.append([put_text(w, x), 'text'])
                    except Fail as e: return [*out, e] if e.sent or str(e).startswith('nothing arrived') else out
                    H.settle(.03, .4); sure = len(out); old = read(); over = False; LAST_KEY[:] = time.time(), '', None
                    if old is None: break
                    continue
                much = len(x) > (24 if fresh and same_typed(x) else 50)  # any text at once takes as long as two dozen signs. In the middle of a line Word would fit it in with blanks, and forget that it was to be bold
                if (much or not first) and not proof(): return wrong()  # the first one also shows that this is the right place
                sent.append((i, x)); out.append(['ok', 'text'])
                if much and lent.put(x): out[i][0] = 'ok (pasted; the clipboard is as it was)'; H.press(h, 'ctrl+v')
                elif not first: calm or H.settle(.03, .4); H.chars(g, x)
                elif not sent[1:] and calm: H.chars(g, x)  # nothing waits before it. As messages they need no keyboard, but they would overtake the keys
                else: H.signs(h, x)
                fresh = False; continue
            if word and set(ks) == {'return'}:
                for k in ks: H.tap(h, k); sent.append((i, '\n'))
                fresh = True; out.append(['ok', 'key'])
            elif word and set(ks) <= SETS or ks == ['tab']:
                if not proof(): return wrong()
                for j, k in enumerate(ks):
                    if j and not stands(h, g): out.append(Fail(f'after {j} of {len(ks)} keys something else had the cursor', 'NOT_IN_FRONT', True)); return out
                    try: H.tap(h, k) if k == 'tab' else H.press(h, k); H.ask(g, 0, ms=400)
                    except Fail as e:
                        if not j: raise
                        e.sent = True; return [*out, e]  # ctrl+b pressed again would take back the first one
                calm = False; LAST_KEY[:] = time.time(), ks[-1], None
                out.append(['ok', 'key']); sure = len(out)
                if ks != ['tab']: looks = bool(set(ks) & LOOKS); fresh = fresh and not looks; CALLED[:] = time.time(), {v['id'] for v in EVERY}
                elif word: H.settle(.03, .4); old = read(); fresh = looks = False  # the next cell of a table, or a gap
                else:
                    end = time.time() + .5; m = None
                    while not (m and m.get('ref_id') and not E.same(m['ref_id'], ref)) and time.time() < end:
                        time.sleep(.015); m = E.focused()
                        if E.text_of(ref) != old: end = min(end, time.time() + .15)  # it was written into the text, or the end of what was typed is still coming in
                    if not m or not m.get('ref_id') or E.same(m['ref_id'], ref) or m.get('role') not in fields or not can(m) or (new := E.text_of(m['ref_id'])) is None: break  # a button, a list, or nothing that is known
                    n, ref, old, g, over = m, m['ref_id'], new, H.focus().focus, False; first = False
            else: break
            LAST_KEY[:] = time.time(), ks[-1], None
            if old is None: break  # with nothing to compare with, whatever stands there would pass for the new text
        if not proof(): return wrong()
        if out and out[-1][1] == 'key' and row[len(out) - 1][2].lower() not in ('return', 'enter'): H.settle(.03, .6)
        return out
    except Fail as e: return wrong(e)
    finally:
        if sent: H.settle(.15, 2)  # what has not been read yet must not find the old clipboard
        lent.back()
def in_cells(w, g, n, row):  # Excel. While a cell is written the cursor is in a window of its own, EXCEL6, and when it is left back in the table, EXCEL7: that shows at once whether a cell was taken
    if n.get('role') != 'cell' or not n.get('ref_id') or not (at := E.cell(n['ref_id'], 'where')): return None
    h = w['hwnd']; at = pos = tuple(at); home = None; told = stop = False; out = []; mine = {}; typed = ''; seen = wrote = False; tells = True; m = re.fullmatch(r'"?([A-Z]{1,3})(\d+)"?', n.get('name') or ''); col = lambda k: (col((k - 1) // 26) if k > 26 else '') + chr(65 + (k - 1) % 26)
    called = lambda p: f'{col(sum((ord(ch) - 64) * 26 ** i for i, ch in enumerate(reversed(m[1]))) + p[1] - at[1])}{int(m[2]) + p[0] - at[0]}' if m else f'in row {p[0] + 1}, column {p[1] + 1}'
    inside = lambda: H.cls(H.focus().focus).lower()
    def until(writes, secs):
        end = time.time() + secs
        while inside().startswith('excel6') != writes and H.is_front(h):
            if time.time() > end: return False
            time.sleep(.002)
        return True
    def quietly(f):  # a question that fails must not look like a key that was not pressed: that one would be pressed again
        try: return f()
        except Fail: return None
    def where(): q = E.focused(); return tuple(quietly(lambda: E.cell(q['ref_id'], 'where')) or ()) if q and q.get('role') == 'cell' and q.get('ref_id') else ()
    def check():  # does every cell that was left hold something? How it is shown is Excel's affair
        p = where()
        if mine and p and p != pos: TIRED[h, g] = 2; out[-1][0] += f', and the cursor is in {called(p)} now, not in {called(pos)}: look whether everything is in its place'; mine.clear()
        for p_, (i, x) in list(mine.items()) if p else []:
            if re.match(r'[=+\-@]', x): continue
            v = quietly(lambda: held(p_))
            if v is None: break
            if not v.strip() or re.search(r'[^\W\d_]', x) and len(same_words(v)) > len(same_words(x)) and same_words(v).startswith(same_words(x)): return [*out[:i], Fail((f'cell {called(p_)} holds "{v[:60]}"' if v.strip() else f'cell {called(p_)} is empty') + f', "{x[:60]}" did not get in. The steps behind it are done: look at the table', sent=True)]
        mine.clear()
    try:
        for i, t in enumerate(row):
            wanted(); ks = keys_of(t); j = 0; wrote = False
            if stop or not H.is_front(h) or H.focus().flags & 28 or not inside().startswith('excel'): break
            if t[0] == 'type':
                if mine and (i == len(row) - 1 or re.match(r'[=+\-@]', typed + t[2]) and keys_of(row[i + 1])[0] not in ('return', 'tab')) and (bad := check()): return bad  # while this one is written nobody can be asked about the others
                x = t[2]; H.signs(h, x); wrote = True
                if not re.match(r'[=+\-@\d]', x): H.tap(h, 'delete')  # what Excel has added by itself from the cells above
                seen = tells = tells and until(True, .1); typed += x; mine[pos] = i, typed; out.append(['ok (as keys)', 'text']); continue
            if not set(ks) <= set(MOVES) or re.match(r'[=+\-@]', typed) and ks[0] not in ('return', 'tab'): break  # an arrow would write the name of a cell into the formula
            for j, k in enumerate(ks):
                if j and not H.is_front(h): raise Fail(f'another window came to the front after {j} of {len(ks)} keys', 'NOT_IN_FRONT')
                H.tap(h, k)
                if typed and not (seen and until(False, .5)): H.settle(.03, .4)
                typed = ''; was = pos; y, x = MOVES[k]
                if k == 'return': pos = was[0] + 1, was[1] if home is None else home; home = None
                else: home = (was[1] if home is None else home) if k == 'tab' else None; pos = max(0, was[0] + y), max(0, was[1] + x)
                if k == 'return' and not told:  # where return goes is a setting, and in a line that was begun before this it goes back to its beginning: looked at once
                    told = True; end = time.time() + .5; p = where()
                    while p in ((), was) and time.time() < end: time.sleep(.012); p = where()
                    if p and p != pos: stop = p[0] != pos[0]; pos = p
                    if not p: stop = True
                    if stop: TIRED[h, g] = 2
            LAST_KEY[:] = time.time(), ks[-1], None; out.append(['ok', 'key'])
    except Fail as e:
        if t[0] == 'key' and j: return [*out, Fail(str(e), e.code, True)]
        if t[0] == 'type' and (e.sent or wrote):  # half a text: the cell is left as it was
            e.sent = True
            if typed: return [*out, e]
            try: H.press(H.front(h), 'escape'); H.settle(.03, .4)
            except Fail: return [*out, e]
    if out and out[-1][1] == 'key': H.settle(.03, .6)
    if typed: mine.pop(pos, None); PENDING[:] = [pos, called(pos), typed]
    elif mine and (bad := check()): return bad
    return out
def in_drawn(w, g, n, row):  # a slide: it tells nothing of its text. The place was proven by the text before, and the picture is looked at once, at the end
    h = w['hwnd']; out = []; e = None
    try: was = look(w)
    except Fail: return None
    try:
        for t in row:
            wanted(); ks = keys_of(t); j = 0
            if not stands(h, g): break
            if t[0] == 'type' and len(t[2]) < 300: H.signs(h, t[2]); out.append(['ok (as keys)', 'text'])
            elif set(ks) == {'return'}:
                for j, k in enumerate(ks): H.tap(h, k)
                LAST_KEY[:] = time.time(), 'return', None; out.append(['ok', 'key'])
            else: break
    except Fail as x:
        if x.sent or j: x.sent = True; return [*out, x]
    left = [i for i, r in enumerate(out) if r[1] == 'text']; moved = False; end = time.time() + 1.5
    while left and time.time() < end:
        time.sleep(.05); wanted()
        try: im = look(w)
        except Fail: break
        if moved := moved or seen_change(was, im): left = [i for i in left if not written_new(was, im, row[i][2])]
    if left and not moved: return [*out[:left[0]], Fail('nothing arrived: nothing has changed in the window. Click the place to write in first', 'NO_EFFECT')]
    for i in left: out[i][0] += ', but the text cannot be read in the window: look whether it arrived'
    if not left: PROVEN[:] = (h, g), time.time()
    H.settle(.03, .4); return out
def where_(e):  # the last lines of our own code before a mistake, for whoever has to mend it. Of one that calls itself without end, the circle
    import traceback; f = [f'{pathlib.Path(q.filename).name}:{q.lineno}' for q in traceback.extract_tb(e.__traceback__)]; return [x for x, n in collections.Counter(f).most_common(5) if n > 20] or f[-3:]
TAKES_APART = {'main', 'step', 'take', 'clip', 'loudness', 'dragged', 'opened_', 'started', 'started_', 'by_admin', 'looked'}  # they read the words of a command one by one: when these run out, some are missing
def about(c): rows = [m[0] for m in re.finditer(r'(?m)^( *)pc .*(?:\n\1 .*)*', __doc__)]; return '\n'.join(r for r in rows if re.search(rf'(?:pc |\||APP |/){re.escape(c)}\b', r)) or __doc__  # what the help says about this command. Python 3.13 and later take the common indent away
def broken(e, c):  # what is told when something breaks that is not meant to: words that are missing, or the place in our own code. Never the whole help for a mistake of ours
    import traceback; last = traceback.extract_tb(e.__traceback__)[-1]
    if isinstance(e, IndexError) and last.name in TAKES_APART and pathlib.Path(last.filename).name == 'pc.py': return f'something is missing in "pc {c}":\n{about(c)}'
    if (isinstance(e, (TimeoutError, EOFError, ConnectionError)) or type(e) is OSError) and pathlib.Path(last.filename).name in ('pc_linux.py', 'pc_gnome.py', 'pc_kde.py'): return f'the desktop or a program has not answered in time, so nobody can say what came of it ({e or type(e).__name__}). Look first, then go on from there'
    return f'pc itself failed: {type(e).__name__}: {e} ({", ".join(where_(e))})'
class Again_(Exception): pass
def stop_(text, left): e = Fail(text); e.left = left; return e
def play(steps, note='', quiet=False):  # QUIET: one of several parts; what is there now is told when all of them have ended
    news = (lambda *a: None) if quiet else globals()['news']; t0 = time.time(); done = []; before = {w['id'] for w in windows()}; SENT[0] = False; quick = []; unfolds = {}; TIRED.clear()
    def again(i, p):  # may all be done once more from the start, after the process P had to be ended in step I?
        others = {x[1] for x in steps[:i] if len(x) > 1 and x[0].lstrip('?') != 'open' and x[1] in RUNS and RUNS[x[1]].pid != p}  # what was done in other programs is done, and must not be done twice
        return steps[0][0] == 'open' and note is not None and not others and not SENT[0] and not any(x[0].lstrip('?') in ('web', 'py', 'run') or x[0].lstrip('?') == 'key' and re.search(r'ctrl\+(return|enter)|delete', ' '.join(x[2:]).lower()) for x in steps[:i - 1])
    at_ = {}; twice = set()
    def swallowed(i, t, e):  # a window that only nags came up in the very moment of the step before, and that step went into it: Export was pressed, and no window for the file is there
        b = steps[i - 2] if i > 1 else None
        if not b or e.sent or SENT[0] or i in twice or b[0] not in ('click', 'key') or b[1:2] != t[1:2] or t[0] not in ('type', 'wait', 'key') or (risk(window(b[1]), b[2]) if b[0] == 'click' else not all(ONCE_MORE(k.lower()) or t[0] == 'wait' and re.fullmatch(r'(ctrl|alt)\+(shift\+)?[a-ceg-uo-u]|f\d+', k.lower()) and not re.search(r'(d|v|w|x|y|z)$|^f5$', k.lower()) for k in b[2:])): return False  # never what sends or deletes, and no key that does harm when it comes twice. When a window was waited for that did not come, the key has done nothing: ctrl+i opens a file in one program and makes letters slant in another
        popups(t[1])
        if NAGGED[0] < at_.get(i - 1, 9e12) - .02 or NAGGED[1] - at_.get(i - 1, 9e12) > 1.2: return False  # when it came up counts, not when it was gone again. One that comes later has swallowed nothing
        twice.add(i); return True
    for i, t in enumerate(steps, 1):
        maybe = t[0].startswith('?'); t = [t[0].lstrip('?'), *t[1:]]; t = t[1:] if not t[0] else t
        s = time.time(); was_ = steps[i - 2] if i > 1 else ['']; TIED[0] = s + .5 if {t[0], was_[0].lstrip('?')} <= {'click', 'double', 'right'} else s + 1.5 if was_[0].lstrip('?') == 'type' and t[0] == 'key' and was_[1:2] == t[1:2] and t[2:] and t[2].lower() in ('return', 'enter', 'tab') else 0  # and the key that confirms a text in a field: it is forgotten when its window is left before
        if not quick and L.several() and L.TURN.held() > .25: lend(lambda: None); s = time.time()  # it has had mouse and keyboard for a while: now whoever waits for them
        if t[0] in WHOLE:
            t[0] in ('look', 'pause') or print(f'{i} {" ".join(str(x) for x in t if not isinstance(x, Block))[:90]}'); text = next((x for x in t if isinstance(x, Block)), None)
            try: r = main([x for x in t if not isinstance(x, Block)], text)
            except Fail as e:
                if maybe and e.code in ('NOT_THERE', 'OFF'): continue
                r = e
            except Exception as e: r = Fail(broken(e, t[0]))
            if isinstance(r, Fail) or r: store(LAST, [unsaid(x) for x in done]); news(before, None); raise stop_(f'step {i} of {len(steps)} ({t[0]}) stopped' + (f': {r}' if isinstance(r, Fail) else '') + '\nsteps before it are done', [['py', Block('\n'.join(q_[0].splitlines()[q_[1] - 1:]))], *steps[i:]] if t[0] == 'py' and (q_ := STOPPED.get(L.me().agent)) else steps[i - 1:])  # of a program only what stands from the line on that stopped
            continue
        try:
            redo = lambda p, i=i: again(i, p) and any(x[0].lstrip('?') == 'open' and len(x) > 1 and x[1] in RUNS and RUNS[x[1]].pid == p for x in steps[:i])
            try:
                if not quick and not maybe and (quick := burst(steps[i - 1:])): s = time.time()  # typing and plain keys in a row go through together
                if quick and isinstance(quick[0], Fail): raise quick.pop(0)
                r, role = quick.pop(0) if quick else step(t, .3 if maybe else 8, redo)
            except Fail as e:
                if not maybe and swallowed(i, t, e): quick = []; step(steps[i - 2], 8, redo); r, role = step(t, 8, redo); r += ' (a popup had come up in between: the step before it was done once more)'; raise Again_
                if e.code != 'NO_EFFECT' or t[0] not in ('type', 'click'): raise
                k = i - 1  # the clicks right before it: a menu that has closed again has to be opened again
                while k > 0 and steps[k - 1][0] == 'click' and steps[k - 1][1] == t[1] and i - k < 4 and unfolds.get(k): k -= 1  # never a button that does something: it would be done twice
                if k == i - 1 and (t[0] != 'click' or i in twice or not NAT or SENT[0] or risk(window(t[1]), t[2])): raise
                if k == i - 1: twice.add(i); H.LAST[0] = time.time(); loaded_up(window(t[1]), 5)  # nothing at all came of it, because the program was still busy with what was pressed before: when it is done with that, once more
                for q in steps[k:i - 1]: step(q, 8, redo)
                time.sleep(.3)
                if k == i - 1 and COMING[0] and not there_are(COMING[1]) <= COMING[1]: r, role = 'ok (its window took a while)', 'button'  # it did come, only late. Pressed once more it would be switched off by now, or open a second one
                else: r, role = step(t, 8, redo); r += ' (it was not ready yet: done once more)'
        except Again_: pass
        except Fail as e:
            if maybe and e.code in ('NOT_THERE', 'OFF'): print(f'{i} {"switched off" if e.code == "OFF" else "not there"}, left out: {" ".join(t)[:90]}'); continue
            if e.code == 'RESTARTED' and again(i, getattr(e, 'pid', None)): print(f'({e}; doing it once more from the start)'); return play([['open', *steps[0][1:]], *steps[1:]], None, quiet)
            store(LAST, [unsaid(x) for x in done]); news(before, t[1] if len(t) > 1 else None); raise stop_(f'step {i} of {len(steps)} ({shlex.join(t)}) stopped: {e}\nsteps before it are done{note or ""}', steps[i - 1:])
        except Exception as e: store(LAST, [unsaid(x) for x in done]); raise stop_(f'step {i} of {len(steps)} ({shlex.join(t)}) stopped: {broken(e, t[0])}\nsteps before it are done', steps[i - 1:])
        unfolds[i] = t[0] == 'click' and UNFOLDED[0]; at_[i] = time.time()  # only a popup that came after this moment can have swallowed it
        done.append((load(PAST, []) or [[*t, role]])[-1] if t[0] in ('click', 'double', 'right') and role != 'admin' else [*t, role]); print(f'{i} {r}: {" ".join(" ".join(t).split())[:90]}' + (f'  ({time.time() - s:.1f} s)' if time.time() - s > .45 else ''))
    store(LAST, [unsaid(x) for x in done]); learn_by_itself(); DIARY.clear(); print(f'{len(steps)} steps in {time.time() - t0:.1f} s'); news(before, steps[-1][1] if steps and len(steps[-1]) > 1 else None); return done
MENU = TMP / 'programs.json'
def start_apps(fresh=False):  # what the Start menu can start. Kept for a day; asked again at once when a name is not in it
    k = load(MENU, {})
    if not fresh and k.get('list') and time.time() - k.get('at', 0) < 86400: return k['list']
    if NAT: d = [{'name': n, 'id': i} for n, i in H.apps() if n and i]
    else:
        r = subprocess.run(['powershell', '-NoProfile', '-Command', '[Console]::OutputEncoding=[Text.Encoding]::UTF8; Get-StartApps | ConvertTo-Json -Compress'], capture_output=True, encoding='utf-8', errors='replace', **QUIET).stdout
        d = json.loads(r or '[]'); d = [{'name': x['Name'], 'id': x['AppID']} for x in (d if isinstance(d, list) else [d])]
    if d: store(MENU, {'at': time.time(), 'list': d})
    return d
A_PATH = re.compile(r'(?:[a-z]:|~|\.{1,2})?[\\/]', re.I)
def a_path(a):  # ['C:\\my', 'files\\a', 'b.txt'] -> ['C:\\my files\\a b.txt'], where that is there and its first piece alone is not
    a = [*a]; there = lambda x: os.path.exists(os.path.expanduser(' '.join(map(str, x))))
    for i in range(len(a)):
        if i < len(a) - 1 and A_PATH.match(str(a[i])) and not there(a[i:i + 1]) and (j := next((j for j in range(len(a), i + 1, -1) if there(a[i:j])), 0)): a[i:j] = [' '.join(map(str, a[i:j]))]
    return a
def to_write(a):  # APP C:\my files\a b.txt [over]: the same for one that is only to be written
    o = a[-1:] if a[-1:] == ['over'] else []; p = ' '.join(map(str, a[1:len(a) - len(o)]))
    return [a[0], p, *o] if len(a) > 2 + len(o) and A_PATH.match(p) and (f := pathlib.Path(p).expanduser()).parent.is_dir() and re.fullmatch(r'\.\w+', f.suffix) else a
def in_words(a):  # ['libreoffice', 'writer', 'a letter'] -> ['libreoffice writer', 'a letter']: the name of a program may have several words, and not everybody puts them in quotes. Nor a path with blanks in it
    a = a_path(a); names = {clean(x['name']) for x in start_apps()} if NAT and len(a) > 1 else (); k = next((k for k in range(min(5, len(a)), 1, -1) if clean(' '.join(a[:k])) in names), 1)
    return [' '.join(a[:k]), *a[k:]]
def on_disk(name):  # a program by its file name: the ones Windows knows by name, and those on the PATH
    import shutil
    if not WIN: return H.on_path(name)
    import winreg
    for r in (winreg.HKEY_LOCAL_MACHINE,) if ADMIN else (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):  # with rights, only what an administrator has set up
        try: return winreg.QueryValue(r, rf'Software\Microsoft\Windows\CurrentVersion\App Paths\{name}.exe').strip('"') or None
        except OSError: pass
    d = os.path.join(os.environ.get('SystemRoot', r'C:\Windows'), 'System32'); return shutil.which(name + '.exe') or (None if re.search(r'[\\/]', name) else next((f for e in ('', '.msc', '.cpl') if (name + e).endswith(('.msc', '.cpl')) and os.path.isfile(f := os.path.join(d, name + e))), None))  # the tools of Windows that are no programs of their own: certmgr.msc, devmgmt.msc, mmsys.cpl. The Start menu does not name them
def in_console(f):  # is it a program that writes into a terminal, and has no window of its own?
    if f in CONSOLE: return CONSOLE[f]
    try:
        with open(f, 'rb') as x: b = x.read(4096)
        CONSOLE[f] = b[:2] == b'MZ' and (i := int.from_bytes(b[60:64], 'little')) < 3900 and int.from_bytes(b[i + 92:i + 94], 'little') == 3
    except OSError: CONSOLE[f] = False
    return CONSOLE[f]
CONSOLE = {}
def with_both(f):  # writes into a terminal and has windows of its own as well, like Blender. The black window that comes up first is not the program, and whoever closes it ends the program. Told by what it takes from Windows: whoever only writes never shows a window
    if ('both', f) in CONSOLE: return CONSOLE['both', f]
    CONSOLE['both', f] = False
    try:
        if not in_console(f): return False
        with open(f, 'rb') as x:
            b = x.read(4096); num = lambda d, i, n=4: int.from_bytes(d[i:i + n], 'little'); o = num(b, 60) + 24; big = num(b, o, 2) == 0x20b; parts_ = [[num(b, o + num(b, o - 4, 2) + 40 * i + k) for k in (8, 12, 16, 20)] for i in range(num(b, o - 18, 2))]
            at = lambda v: next((v - a + r for n, a, s, r in parts_ if a <= v < a + max(n, s)), 1 << 40)
            def there(v, n): x.seek(at(v)); return x.read(n)
            word = lambda v: there(v, 64).split(b'\0')[0].decode('latin-1').lower(); t = there(num(b, o + (112 if big else 96) + 8), 8000); size = 8 if big else 4; got = set()
            for i in range(0, len(t) - 19, 20):
                if not num(t, i + 12): break
                if word(num(t, i + 12)) != 'user32.dll': continue
                q = there(num(t, i) or num(t, i + 16), 4000)
                for k in range(0, len(q) - size, size):
                    if not (v := num(q, k, size)): break
                    if not v >> (8 * size - 1): got.add(word(v + 2))
            CONSOLE['both', f] = 'showwindow' in got and any(g.startswith('createwindowex') for g in got)
    except (OSError, IndexError, StopIteration): pass
    return CONSOLE['both', f]
def leads_to(f):  # a program of Windows that does nothing but open one of its consoles: dcomcnfg is comexp.msc. That one is meant, for it can be opened with ordinary rights, and what a program with more rights has opened can only be looked at
    d = os.path.join(os.environ.get('SystemRoot', r'C:\Windows'), 'System32')
    try:
        if not WIN or os.path.dirname(f).lower() != d.lower() or os.path.getsize(f) > 300_000: return None
        n = {m.decode('utf-16-le').split('\\')[-1].lower() for m in re.findall(rb'(?:[\w\\%.-]\x00){2,60}\.\x00m\x00s\x00c\x00', pathlib.Path(f).read_bytes())}
    except OSError: return None
    return os.path.join(d, *n) if len(n) == 1 and os.path.isfile(os.path.join(d, *n)) else None
def is_file_of_program(p):  # is this file itself a program?
    if WIN: return p.suffix.lower() == '.exe'
    if MAC and p.suffix == '.app': return True
    try:
        with open(p, 'rb') as f: return os.access(p, os.X_OK) and f.read(4) in (b'\x7fELF', b'\xcf\xfa\xed\xfe', b'\xca\xfe\xba\xbe') or os.access(p, os.X_OK) and p.read_bytes()[:2] == b'#!'
    except OSError: return False
class Aimed(str): own = ()  # a program file, and the words its entry in the Start menu gives it
class Handed(str): id = ''  # an app that came as a package, which is given a file or words
class Shown(str): pass  # a file that is opened by itself, although a program was named: it is the right one anyway
def opens_with(f):  # what the program is called that Windows opens such a file with
    import ctypes; b, n = ctypes.create_unicode_buffer(300), ctypes.c_ulong(300); ctypes.windll.shlwapi.AssocQueryStringW(0, 4, pathlib.Path(f).suffix, None, b, ctypes.byref(n)); return b.value
def nobody_for(f): return WIN and NAT and H.opener(str(f)).lower().endswith('\\openwith.exe')  # Windows has no program for this kind of file
def of_kind(f): k = pathlib.Path(f).suffix; return f'{k} files' if k else 'files without an ending'
def could(f):  # the programs here that have named themselves for this kind of file. Some do so for every file there is
    k = pathlib.Path(f).suffix; every = H.able('.no-such-kind'); menu = {clean(m['name']) for m in start_apps()}; return [n for n in H.able(k or '.') if n not in every and clean(n) in menu][:4]
def is_text(f):  # does a file hold nothing but text, so that every editor shows it?
    with open(f, 'rb') as x: b = x.read(65536)
    return b[:2] in (b'\xff\xfe', b'\xfe\xff') or not re.search(rb'[\x00-\x08\x0e-\x1a\x1c-\x1f]', b)
def settled(f):  # which program is to open it? Windows would ask that in a window that lies over everything until somebody answers. A person takes the editor for a text; anything else needs a program that has been named
    c = could(f); them = ' or '.join(c)
    if not is_text(f): raise Fail(f'Windows has no program for {of_kind(f)}' + (f'. {them} can open them' if c else ', and none of those here says that it can open them') + f'. Name the program: pc open "{c[0] if c else "PROGRAM"}" "{f}"', 'NOT_THERE')
    print(f'(Windows has no program for {of_kind(f)}. This one is plain text: here it is in Notepad' + (f'. {them} could open it as well: pc open "{c[0]}" "{f}"' if c else '') + ')'); return ['notepad', str(f)]
def target(name, args=()):  # Windows: (what to start, how to tell its window)
    p = pathlib.Path(name).expanduser(); q = clean(name).removesuffix('.exe'); exe = lambda n: lambda w: n.lower() in (short(w), also_called(w))
    if re.match(r'ms-settings:', name): return name, exe('systemsettings')
    if WIN and re.match(r'shell:\w', name, re.I): return name, lambda w: short(w) == 'explorer' and w.get('cls') == 'CabinetWClass'  # a folder by the name that Windows has for it: shell:Downloads
    bare_ = not re.search(r'[\\/]', name) and (p.is_dir() or not p.suffix)  # a folder called Paint in the folder where the agent works is not what "open Paint" means
    short_ = lambda m: SYS == 'linux' and pathlib.Path(m['id']).stem.split('.')[-1].lower() == q  # gimp, in the menu the GNU Image Manipulation Program
    if p.exists() and not is_file_of_program(p) and not (bare_ and any(clean(m['name']) == q or short_(m) for m in start_apps())): return str(p.resolve()), lambda w: re.search(r'(?<!\w)' + re.escape(clean(p.stem)) + r'(?!\w)', clean(w['title'])) or short(w) == 'openwith'
    if p.is_file() or MAC and p.suffix == '.app' and p.is_dir(): return str(p.resolve()), exe(p.stem if WIN or MAC else p.name)
    for fresh in (False, True):
        menu = start_apps(fresh); hit = next((m for m in menu if clean(m['name']) == q), None) or next((m for m in menu if short_(m)), None); disk = None if hit else on_disk(q)  # Linux: the entry of the menu knows how it is meant to be started (synaptic asks for its rights there)
        if disk and not args: disk = leads_to(disk) or disk
        if disk: real_ = os.path.basename(os.path.realpath(disk)); return disk, (lambda w: {pathlib.Path(disk).stem.lower(), pathlib.Path(real_).stem.lower(), real_.lower(), KNOWN.get(q)} & {short(w), also_called(w)})
        if not hit and not WIN and (m := H.meant(q)): hit = {'name': m[0], 'id': m[1]}; print(f'({m[0]} is the {q} here)')
        if hit := hit or pick(menu, name): break
    if not hit: import difflib; raise Fail(f'no program called "{name}" here. Names that come near: ' + (', '.join(difflib.get_close_matches(name, [m['name'] for m in menu], 6, .4)) or 'none'))
    i = hit['id']; go = 'shell:AppsFolder\\' + i; file, own = H.aimed(i) if not WIN or '!' not in i else ('', ''); e = re.search(r'([^\\/]+)\.exe$', i, re.I) or re.search(r'\.(\w+)\.EXE\.\d+$', i)
    if WIN and args and file.lower().endswith('.exe') and os.path.isfile(file): go = Aimed(file); go.own = H.parts('x ' + own)[1:]  # an entry of the menu takes no words along: they would be dropped without a sound
    elif e and args: real = real_path(go); go = real if os.path.isfile(real) else on_disk(e[1].lower()) or go
    if WIN and '!' in i and len(args) == 1 and os.path.isfile(args[0]) and clean(hit['name']) not in map(clean, H.able(pathlib.Path(args[0]).suffix)) and not nobody_for(args[0]): f_ = pathlib.Path(args[0]).resolve(); print(f'({hit["name"]} takes no {f_.suffix} files: Windows shows them in {opens_with(f_)})'); return Shown(f_), lambda w: re.search(r'(?<!\w)' + re.escape(clean(f_.stem)) + r'(?!\w)', clean(w['title']))  # Photos in the Start menu is the gallery, and pictures are shown by another app: the one that a person gets who opens the file
    if WIN and '!' in i and args and args[-1] != 'admin': go = Handed(go); go.id = i; return go, lambda w: H.who(w['pid'])[1].split('!')[0].lower() == i.split('!')[0].lower()  # what shows the file may be another app of the same package
    if WIN and '!' in i: return go, lambda w: H.who(w['pid'])[1].lower() == i.lower()
    if e: return go, exe(e[1])
    others_ = () if WIN else H.S.behind(i)
    return go, lambda w: short(w) in others_ or file and pathlib.PureWindowsPath(file).stem.lower() in (short(w), also_called(w)) or any(near(clean(x), clean(y)) >= 1.5 for x in (hit['name'], name) for y in (w['title'], short(w)) if clean(y))
def opened(a):
    try: return opened_(a)
    finally: FREE[0] = 0
STARTS = {}  # under which name a program was opened here: {its key: that name}
UNTOUCHED = {}  # windows that were opened only to learn: {window: (when, its process, by which name)}
def opened_(a):
    a = [*a]; a = [a[2], a[0], *a[3:]] if len(a) > 2 and a[1].lower() == 'with' and os.path.exists(a[0]) else a  # open FILE with PROGRAM
    k = load(MAPS / f'{clean(a[0]).removesuffix(".exe")}.json', {}) if NAT and not re.search(r'[\\/:]', a[0]) else {}  # the name of a program, never a file that lies beside something
    if k.get('start') and clean(k['start']) != clean(a[0]): a[0] = k['start']
    arrives(a[0])
    for i, (at, p, n) in list(UNTOUCHED.items()):  # it was opened a moment ago to be learned, and nobody has done anything in it: this one, not another
        v = next((v for v in windows() if v['id'] == i), None)
        if not v or time.time() - at > 900: UNTOUCHED.pop(i, None); continue
        if clean(n) != clean(a[0]) or foreign(v): continue
        UNTOUCHED.pop(i)
        if len(a) > 1 and OPENED.get(n, v)['title'] != v['title']: continue  # it is called something else by now: somebody has worked in it
        if len(a) < 2: OPENED[a[0]] = v; H.front(v['hwnd']); return f'open: {short(v)} ({v["title"][:50]})'
        if not tabs_in(v): H.U.PostMessageW(v['hwnd'], 16, 0, 0); H.settle(.05, .6)  # one with a file is wanted: the empty one goes
    bare_ = re.fullmatch(r'([\w-]+\.)+[a-z]{2,}(/\S*)?', a[0], re.I) and not NO_SITE.search(a[0].lower().split('/')[0]) and not os.path.exists(a[0]) and not is_program(a[0].lower()) and not any(clean(m['name']) == clean(a[0]) for m in start_apps())  # example.com
    if len(a) < 2 and (bare_ or re.match(r'https?://[^/]', a[0], re.I)):
        if here_ := own_page(a[0]): return here_
        if bare_: a[0] = 'https://' + a[0]
    within(a[0]); first = windows(); before = {w['id'] for w in first}
    if NAT:
        try: return started(a, before)
        except Fail as e:  # by the short name that pc itself gives a program (prusa-slicer): where its file lies was noted when it was learned
            if 'no program called' not in str(e) or not k.get('exe') or not pathlib.Path(k['exe']).is_file(): raise
            return started([k['exe'], *a[1:]], before)
    p = pathlib.Path(a[0]).expanduser(); go = p.is_file() and p.suffix.lower() not in ('.exe', '.app') or p.is_dir() and p.suffix.lower() != '.app'
    if go and p.is_dir() and '/' not in a[0]:  # "open Music" means the program, not a folder of that name that happens to be here
        try: ad('launch', app=a[0]); go = None
        except Fail: pass
    if go:
        if WIN: os.startfile(str(p))
        else: subprocess.Popen(['open' if MAC else 'xdg-open', str(p)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    elif go is not None:
        args = {'args': a[1:]} if a[1:] else {}
        try: ad('launch', app=a[0], **args)
        except Fail as e:
            n = pick(start_apps(), a[0]) if WIN else None
            if not n: raise
            if '!' in n['id'] or args: ad('launch', app='shell:AppsFolder\\' + n['id'], **args)
            else: os.startfile('shell:AppsFolder\\' + n['id'])
    for _ in range(60):
        new = [w for w in windows() if w['id'] not in before]
        if new: return 'open: ' + ', '.join(f"{w['app_name']} ({w['title'][:50]})" for w in new)
        time.sleep(.25)
        try: return 'already open: ' + window(p.stem)['title']
        except Fail: pass
    return 'started, but no window yet: pc see'
def here_too(name):  # a game on a website is opened in pc's own browser: there it can be told where on the page the game is, and no tab of the person's is touched. (what to tell, the website it has come to)
    import urllib.request; browser(); url = name if '://' in name else 'https://' + name; r = own_page(name)
    if r: return r, webhost(name)
    import pc_web as W
    q = urllib.request.Request(f'http://127.0.0.1:{PORT}/json/new?about:blank', method='PUT'); t = json.loads(urllib.request.urlopen(q, timeout=8).read()); k_ = W.Wire(PORT, '/' + t['webSocketDebuggerUrl'].split('/', 3)[3], 5)  # it stays connected until the page is there: what it is told before it begins holds only that long
    for i, (m_, a_) in enumerate((('Page.enable', {}), ('Page.addScriptToEvaluateOnNewDocument', {'source': W.HERE}), ('Page.navigate', {'url': url})), 1): k_.send(json.dumps({'id': i, 'method': m_, 'params': a_}))
    store(MADE_, {**dict(list(load(MADE_, {}).items())[-300:]), t['id']: round(time.time())}); end = time.time() + 15; since = None
    while time.time() < end:
        wanted(); v = next((x for x in json.loads(net(f'http://127.0.0.1:{PORT}/json', secs=1).read()) if x['id'] == t['id']), None)
        if v and v['url'].startswith('http') and (asked_page(v, 'document.readyState') == 'complete'): since = since or time.time()
        if since and time.time() - since > .6: break
        nap(.1, True)
    k_.shut(); v = v or t; NOPOP.exists() or asked_page(v, NO_WEB); PAGE_IN.clear(); r = own_page(v['url']); return r or f'open: {v["url"][:80]}', webhost(v['url']) or webhost(name)
def own_page(name):  # a website that is open in the browser of pc already: brought to the front, and the next pc web goes on in it. Any other one opens where the person opens theirs
    url = urllib.parse.urlsplit(name if '://' in name else 'https://' + name); host = lambda h: (h or '').lower().removeprefix('www.')
    try: tabs = json.loads(net(f'http://127.0.0.1:{PORT}/json', secs=.5).read()) if browser_pid() else []
    except (OSError, ValueError): return ''
    hit = next((t for t in tabs if t.get('type') == 'page' and host((q := urllib.parse.urlsplit(t['url'])).hostname) == host(url.hostname) and url.path.strip('/') in ('', q.path.strip('/'))), None)
    if not hit: return ''
    who = asker(); tab_of(who).write_text(hit['id']); h = HELD.get(who); stayed()
    try: net(f'http://127.0.0.1:{PORT}/json/activate/{hit["id"]}', secs=1).read(); h and not h.used and h.attach(hit['id'])
    except (OSError, Fail): HELD.pop(who, None)
    windows(); return f'open: {hit["title"][:60]} ({hit["url"][:90]}), in the browser of pc: pc web goes on in it'
def real_path(go):  # shell:AppsFolder\\{number of a folder}\\name.exe is a file in that folder
    m = re.match(r'shell:AppsFolder\\(\{[-0-9A-F]+\})\\(.+)$', go, re.I); f = {'{6D809377-6AF0-444B-8957-A3773F02200E}': 'ProgramW6432', '{7C5A40EF-A0FB-4BFC-874A-C0F2E0B9FA8E}': 'ProgramFiles(x86)', '{F38BF404-1D43-42F2-9305-67DE0B28FC23}': 'SystemRoot'}
    if not m: return go
    if m[1].upper() == '{1AC14E77-02E7-4E5D-B744-2EB1AE5198B7}': return os.path.join(os.environ['SystemRoot'], 'System32', m[2])
    return os.path.join(os.environ.get(f.get(m[1].upper(), ''), ''), m[2])
def ask_admin(name):  # in a window that only the person can press, because it runs as administrator itself. NAME: the file and everything that goes with it, since a program of the same name may lie elsewhere
    ok = load(ALLOW, {}); key = f'open|{name.lower()}'
    if key in ok or YOLO.exists(): return
    if len(name) > 1500: raise Fail('that command line is too long to be shown to the person')
    r = ask(f'The AI wants to open this as administrator:\n\n{name}\n\nSuch a program can change everything on this computer.', 'Just once', 'Always', here=True)
    if r == 'Always': store(ALLOW, {**load(ALLOW, {}), key: time.strftime('%Y-%m-%d')})
    if r == 'No': raise Fail(f'the person did not allow "{name}" to run as administrator')
def filled(w, secs=1.5):  # drawn, but not yet filled. A program that draws everything itself never has more than the frame around it: that one is ready when nothing is added and it does no work any more
    end = time.time() + secs; web = re.match(r'Chrome_|Mozilla|ApplicationFrame|WinUI|Windows\.UI|HwndWrapper', str(w.get('cls'))); was, since, n, work = None, time.time(), (H.cpu(w['pid']), H.io(w['pid'])), 0  # these are quiet as well while their page is still on its way
    while time.time() < end:
        m = H.cpu(w['pid']), H.io(w['pid']); work += m[0] - n[0] + (m[1] - n[1]) / 1e6  # looked at while nobody reads it: being read is work too. What it fetches from the disk counts as well, a program that starts for the first time has little else to do
        try: k = len(tree(w))
        except Fail: k = -1
        if k >= 6: return
        t = time.time(); n = H.cpu(w['pid']), H.io(w['pid'])
        if k != was or work > .05: was, since, work = k, t, 0
        elif k >= 0 and not web and t - since > .35: return
        time.sleep(.03)
PLAYING = [False]  # the steps of a pc do
def leaving(go):  # waits until the last one of this program has really gone, when it has no window any more and was started here
    if MAC: return  # there it stays, and shows a new window when it is opened again
    e = re.search(r'([^\\/.]+)\.exe(\.\d+)?$', str(go), re.I) if WIN else None; end = time.time() + 4; e = e[1].lower() + '.exe' if e else '' if WIN else os.path.basename(H.aimed(str(go).split('\\')[-1])[0] if str(go).startswith('shell:') else str(go)).lower()
    if e in ('', 'explorer.exe') or e.removesuffix('.exe') in BROWSERS: return  # a browser goes on without a window and takes the next call in
    for p in [p for p, _, n in H.processes() if n.lower() == e and ours(p) and not any(w['pid'] == p for w in EVERY)]:
        while H.alive(p) and time.time() < end: wanted(); nap(.03)
OPENED = {}  # the window of what was opened last, so that nobody has to look for it by name
def framed(w):  # with a title bar like the window of a program. A welcome picture has none, or is a little tool window of its own
    style = H.U.GetWindowLongW(w['hwnd'], -16); ok = bool(style & 0xC00000 == 0xC00000 or style & 0xF0000) and not H.U.GetWindowLongW(w['hwnd'], -20) & 0x80 and 'splash' not in w['cls'].lower()
    if not ok or WIN or not getattr(H.S, 'BY_HAND', False) or not (s := H.S.win(w['hwnd'])) or not s.fixed or s.owner: return ok
    try: return any(c.get('ref_id') and c['role'] in ('button', 'menuitem', 'menubutton', 'tab', 'switch', 'link', 'listitem', 'option', *FIELDS) and clean(c.get('name')) not in FRAME for c in tree(w))  # Wayland is not told that a window is only the picture shown while a program starts. It has one size, and nothing to press
    except Fail: return False
def brought_up(title, secs=9.0):  # a window that another program opens for us, to the front. Windows lets nobody push one there who has not just been clicked, and so it would lie behind all the others
    end = time.time() + secs
    while NAT and time.time() < end:
        if w := next((w for w in windows() if w['title'].startswith(title)), None):
            try: H.front(w['hwnd'])
            except Fail: pass  # something else insists on being there
            return
        lend(time.sleep, .15); wanted()
def started(a, before):
    if re.match(r'https?://', a[0]) and len(a) == 1: a = [('chrome' if on_disk('chrome') else 'msedge') if WIN else (H.meant('browser') or ('chrome',))[0], a[0]]  # a page: in the browser of this computer
    if clean(a[0]).removesuffix('.exe') in ('chrome', 'google chrome', 'edge', 'msedge', 'microsoft edge', 'chromium', 'brave') and not MAC: a = [a[0], '--hide-crash-restore-bubble', *a[1:]]  # no question about the pages of the last time over what is shown now
    try: return started_(a, before)
    finally: EXPECTED.pop(L.me(), None)
BOXES = {}  # programs that do what an agent writes in their own window: {the number of the process: the folder in which its pieces lie}
def bridged(go, args):  # Blender has a Python inside, but no way for others to reach it in an open window. So it is started with a small program of ours, which does there what pc in blender brings. -> (what it is started with, that folder)
    if clean(pathlib.PureWindowsPath(str(go)).stem) != 'blender' or any(str(x).startswith('-') for x in args): return args, None  # whoever gives switches of their own knows what they want
    import tempfile; [shutil_rm(p) for p in TMP.glob('box-*') if time.time() - p.stat().st_mtime > 3 * 86400]; f = tempfile.mkdtemp(prefix='box-', dir=TMP)
    return [*args, '--python', str(pathlib.Path(__file__).with_name('pc_blender.py')), '--', f], f
def shutil_rm(p): import shutil; shutil.rmtree(p, True)
def in_program(app, code):  # pc in blender: a piece of Python that is done inside the program, in its open window, before the eyes of the person
    try: w = window(app)
    except Fail: opened([app]); w = window(app)
    box = BOXES.get(w['pid']) or load(TMP / 'boxes.json', {}).get(str(w['pid'])); name = short(w)
    if name.startswith('gimp') and hasattr(H, 'S') and hasattr(H.S, 'session'):
        import pc_gimp; n = 'org.gimp.GIMP.UI'; ok, said = pc_gimp.done(lambda *a: H.S.session().ask([(n, '/org/gimp/GIMP/UI', n, 'BatchRun', 'ss', a)], 9)[0] == [True], code, str(TMP), w['pid'], lambda: H.alive(w['pid']), lambda: (wanted(), nap(.02, True)))
        if ok is None: raise Fail('this GIMP takes nothing from outside. click "Filters > Script-Fu > Console" and type it there')
        if not ok: raise Fail(said)
        return print(said or 'done')
    if not box or not os.path.isdir(box): raise Fail(f'{name} cannot be reached from here' + (': it was not opened with pc. Save what is in it, close it, and: pc open blender [FILE]' if name == 'blender' else '. In Word, Excel and PowerPoint: pc py with Dispatch("Word.Application"); in a page: pc web with js(..)'), 'NOT_THERE')
    end = time.time() + 40
    while not os.path.exists(os.path.join(box, 'ready')):
        wanted(); nap(.03, True)
        if time.time() > end or not H.alive(w['pid']): raise Fail(f'{name} has not come up far enough to take anything')
    n = f'{time.time_ns()}'; p = os.path.join(box, n)
    with open(p + '.new', 'w', encoding='utf-8') as h: h.write(code)
    os.replace(p + '.new', p + '.py')
    while not os.path.exists(p + '.out'):
        wanted(); nap(.02, True)
        if not H.alive(w['pid']): raise Fail(f'{name} has ended in the middle of it')
    with open(p + '.out', encoding='utf-8') as h: ok, _, said = h.read().partition('\n')
    os.remove(p + '.out')
    if ok != 'ok': raise Fail(said + '\nWhat stands before that line is done, and all names are still there. Send only the rest anew, put right')
    print(said.rstrip() or 'done')
WAITS = {}  # programs that wait for the password of an administrator, which the person has not typed yet: {what was started: its process}
def a_terminal(w): return short(w) in ('windowsterminal', 'conhost', 'openconsole', 'mintty', 'putty', 'kitty', 'alacritty', 'wezterm-gui', 'conemu', 'conemu64', 'hyper', 'tabby', 'mobaxterm') or w.get('cls') == 'ConsoleWindowClass' or not WIN and bool(SHELLS.search(short(w)) or RUN_LINE.search(short(w)))
RUN_LINE = re.compile(r'krunner|plasmashell|gnome-shell|appfinder|xfrun|rofi|dmenu|wofi')  # Linux: what comes up with alt+f2 has a line for commands as well
def namesake(title, f): return bool(re.search(r'(?<!\w)' + re.escape(clean(f.stem)) + r'\.(?!' + re.escape(clean(f.suffix[1:])) + r'(?!\w))[a-z]\w{0,4}(?!\w)', clean(title))) and clean(f.name) not in clean(title)  # does a window show a file of the same name and another kind? That of report.docx is not the one of report.pdf
def is_of(w, f):  # does this window belong to the program F (its file, or the id of an app that came as a package)? By the name of the file, or by the folder of its own in which both lie: what is started is often a small one that only calls the real one
    own = lambda f: os.path.dirname(os.path.realpath(f)).lower() if re.search(r'[\\/]', f or '') else ''; n = re.split(r'[\\/]', f)[-1].lower().removesuffix('.exe')
    if '!' in f: return H.who(w['pid'])[1].lower() == f.lower()
    return n in (short(w), also_called(w)) or bool(own(f)) and not re.fullmatch(r'(/usr(/local)?)?/(s?bin|games)|[a-z]:\\windows(\\sys\w+)?', own(f)) and own(f) == own(H.file_of(w['pid']))
def started_(a, before):  # the window is told by its program, never by just being new: something else may come up at the same moment
    go, meant_ = target(a[0], a[1:])
    if WIN and os.path.isfile(go) and not is_file_of_program(pathlib.Path(go)) and nobody_for(go): a = settled(go); go, meant_ = target(a[0], a[1:])
    was_ = {v['id']: [of_tab(n) for n in tabs_in(v)] for v in EVERY if v['id'] in before and short(v) == 'notepad'} if WIN and NAT and (len(a) > 1 or os.path.isfile(go) or clean(a[0]).startswith('notepad')) else {}  # it is read only there where it may matter
    t0 = time.time(); file_ = next((pathlib.PurePath(x) for x in map(str, a) if re.search(r'\w\.\w+$', x) and os.path.isfile(os.path.expanduser(x)) and not re.search(r'\.(exe|app)$', x, re.I)), None); fits = lambda w: meant_(w) and not (file_ and w['id'] in before and namesake(w['title'], file_)); EXPECTED[L.me()] = fits, before; guessed = set(); shown_ = next((clean(pathlib.PureWindowsPath(str(x)).stem) for x in a[1:] if re.search(r'\.\w{2,5}$', str(x)) and not str(x).startswith(('/', '-')) and '://' not in str(x)), None)  # the file it is to show: first there is a window that only says that it is opening
    def theirs(w): return foreign(w) if w['id'] in CLAIMED or not fits(w) else False  # another part of the job, or another agent, has started something too
    up = len(a) > 1 and 'admin' in (a[1], a[-1]); a = [a[0], *(a[2:] if a[1] == 'admin' else a[1:-1])] if up else a; plain_ = False  # open NAME admin, open NAME FILE admin
    if up and not RAISED and WIN: return by_admin(['open', *a, 'admin'])
    if ADMIN: ask_admin(subprocess.list2cmdline([real_path(go), *a[1:]]))
    elif (plain_ := not RAISED and modest(str(go))) | (re.search(r'\.exe$', go, re.I) is not None and wants_admin(real_path(go))) and (f := admin_there()): f.close(); return by_admin(['open', *a, 'admin'])
    a_file = os.path.isfile(go) and not is_file_of_program(pathlib.Path(go)); fitted = {w['id'] for w in EVERY if w['id'] in before and fits(w)}; front_ = next((w['id'] for w in EVERY if w['is_focused']), None); FREE[0] = 1; leaving(go); more_, box_ = bridged(go, a[1:]); line_ = subprocess.list2cmdline([*getattr(go, 'own', ()), *more_]) or None; pid = WAITS.pop(go, 0); pid = pid if pid and H.held_up(pid) == 'password' else H.hand(go.id, [str(x) for x in a[1:]]) if isinstance(go, Handed) else H.start(str(go)) if isinstance(go, Shown) else begun(str(go), line_, plain_, up); peek_ = rest_ = 0; held = {}; kin = {}; big = lambda w: w['bounds']['width'] > 90 and w['bounds']['height'] > 60 and not w.get('minimized')
    def child(w):  # it comes from what was started here, whatever it is called: many programs begin with a small one that starts the real one under another name
        if w['pid'] not in kin: kin[w['pid']] = H.kin(w['pid'], pid, t0)
        return kin[w['pid']]
    def named(w):  # what a program was called when it was opened, and what its file is called
        k = load(NAMES, {}); q = clean(a[0]).removesuffix('.exe')
        if w['id'] not in guessed and short(w) != q and k.get(q) != short(w) and not re.search(r'[\\/:]', a[0]) and not pathlib.Path(a[0]).expanduser().exists(): store(NAMES, {**k, q: short(w)})
    asked_ = {}  # windows without a name: when they were asked what is in them
    names_ = {w['id']: w['title'] for w in EVERY}; calm_ = {}; by_ = None  # what they were called before, since when they are at rest, and which program opens such a file
    def rests(w, secs=.4):  # it has kept its name for a moment, and does no work
        n = H.cpu(w['pid']); s = calm_.setdefault(w['id'], [time.time(), w['title'], n])
        if w['title'] != s[1] or n - s[2] > .02: s[:] = time.time(), w['title'], n
        return time.time() - s[0] > secs and not re.search(r'^(opening|starting|loading)\b', clean(w['title']))
    def other_now(w): return w['id'] not in before or w['title'] != names_.get(w['id'], w['title'])  # new, or called otherwise since now
    def has_face(w):  # a name, or things to work with: System Settings of a Mac never gets a name for its first page
        if WIN or w['title'].strip() or time.time() - asked_.get(w['id'], 0) < .2: return bool(w['title'].strip())
        try: return len(tree(w)) >= 6
        except Fail: return False
        finally: asked_[w['id']] = time.time()
    from pc_past import lacks
    both_ = WIN and not a_file and with_both(real_path(str(go)))
    rests_ = None  # since when what was started here has ended, and the program that was open already does nothing
    while True:
        wanted(); t = time.time() - t0 - rest_; ws = [w for w in windows() if big(w)]; new = [w for w in ws if w['id'] not in before and not theirs(w)]; good = [w for w in new if fits(w) or pid and w['pid'] == pid] or [w for w in new if child(w)]
        if both_: good = [w for w in good if not a_terminal(w)]
        if not good and new and in_console(real_path(str(go))) and not (both_ and t < 15): good = [w for w in new if a_terminal(w)]; guessed |= {w['id'] for w in good}  # cmd has no window of its own: the terminal shows it
        if not good and t > 3 and not a_file: good = [w for w in new if H.born(w['pid']) > t0 - 1]; guessed |= {w['id'] for w in good}  # another name than expected, but it was born just now. That is not sure enough to be remembered
        if not good and t > 1 and not a_file and not WIN and len(new) == 1 and pid and not H.alive(pid): good = new; guessed.add(new[0]['id'])  # what was started has ended, and handed over to a program that ran already
        if not good and a_file and not WIN: good = [w for w in new if H.born(w['pid']) > t0 - 1 and (t > 8 or w.get('cls') == '#32770' and not re.search(r'^(opening|starting|loading)\b', clean(w['title'])))]; guessed |= {w['id'] for w in good}  # what opens a file has a question first: GIMP, how large it is to draw an SVG. What was started here has long ended, so nothing tells whose child it is
        if not good and a_file and t > .1 and hasattr(H, 'opener'):  # a viewer that is always called the same, a page with a title of its own: such a window never says which file it shows. Then it counts that the program which opens these files has one that is new, or that is called otherwise since now, a new tab
            if by_ is None: by_ = H.opener(str(go))
            good = [w for w in ws if by_ and other_now(w) and (w['id'] not in before or w['is_focused'] or t > 3) and is_of(w, by_) and not theirs(w) and (rests(w) or t > 4)]; guessed |= {w['id'] for w in good}
            if not good and by_ and t > 2.2 and not (pid and H.alive(pid)) and (its_ := [w for w in ws if w['id'] in before and is_of(w, by_) and not theirs(w)]) and all([rests(w, 1.2) for w in its_]): good = sorted(its_, key=lambda w: not w['is_focused'])[:1]; guessed |= {w['id'] for w in good}  # it was open in there already: nothing new comes, nothing is called otherwise, and whoever opens it has nothing to do any more
        if not WIN and pid and not good and not H.alive(pid) and (c_ := sum(H.cpu(p) for p in {w['pid'] for w in ws if w['id'] in before and fits(w)})) - (rests_ or (0, -1))[1] > .015: rests_ = t, c_
        old = [] if good or t < (8 if pid and H.alive(pid) else 1.2 if not rests_ or t - rests_[0] < .3 else 0) else [w for w in ws if w['id'] in before and fits(w) and not theirs(w) and (not a_file or w['id'] not in fitted or w['is_focused'] and w['id'] != front_ or t > 6 or file_ and clean(file_.name) in clean(w['title']))]  # for a file only a window that shows it since now: another one may have the same word in its title. Its whole name with the ending is no chance
        if shown_ and t < 9: old = [w for w in old if shown_ in clean(w['title']) or other_now(w) and rests(w)]  # an old window of the program that shows something else is not the answer yet
        if shown_ and t < 7 and good and not any(shown_ in clean(w['title']) for w in good): good = [w for w in good if w['title'].strip() and (rests(w) or t > 2.5 and not re.search(r'^(opening|starting|loading)\b', clean(w['title'])))]
        elif shown_: good.sort(key=lambda w: shown_ not in clean(w['title']))
        if a_file and t < 7 and len(EXPECTED) > 1: good = [w for w in good if fits(w)]  # another part is opening a file in the same program: a window without the name of one may be his
        good.sort(key=lambda w: not framed(w)); w = next(iter(good or sorted(old, key=lambda w: not w['is_focused'])), None)
        if w:
            [CLAIMED.pop(i, None) for i, _ in held if i != w['id'] and CLAIMED.get(i) is L.me()]; CLAIMED[w['id']] = L.me()  # at once: another part may be waiting for one like it. The one that was looked at before is free again
            bar = framed(w); face = bar and has_face(w); s = held.setdefault((w['id'], '' if bar else w['title']), [time.time(), H.cpu(w['pid'])])
            if not face and t < 12 and (n := H.cpu(w['pid'])) - s[1] > .03: s[:] = time.time(), n  # a welcome picture without a title bar stands there while the program is still loading, and goes away again
            if time.time() - s[0] > ((.06 if face else 1.2) if bar else .9) and not H.stuck(w['hwnd']):  # one without a name is seldom the window of the program itself
                if H.above(w['hwnd']): named(w); OPENED[a[0]] = w; return f"open: {short(w)} ({w['title'][:50]}). It runs as administrator: it can be seen but not controlled"
                if short(w) == 'openwith': break
                try: H.front(w['hwnd'])
                except Fail: pass
                if not PLAYING[0]: filled(w)  # whoever goes on with a step waits for what that step needs: being read holds up a program that is just coming up
                if H.U.IsWindow(w['hwnd']) and H.U.IsWindowVisible(w['hwnd']): break  # some put another window in the place of their first one
        elif pid and not WIN and t - peek_ > .25:
            peek_ = t; x = H.held_up(pid)
            if x and not up and (x == 'password' or 'authentication agent' in x[1] or lacks(x[1])) and H.free_rights(): x == 'password' and H.end(pid); up = True; pid = begun(str(go), line_, False, True)  # nobody has to type anything here
            elif x == 'password':  # the person does, and never the agent. As soon as they have it goes on
                s = time.time()
                while time.time() - s < 45 and H.held_up(pid) == 'password': wanted(); nap(.1, True)
                rest_ += time.time() - s
                if H.held_up(pid) == 'password': WAITS[go] = pid; FREE[0] = 0; raise Fail(f'"{a[0]}" needs the rights of an administrator, and the desktop asks for the password. Only the person types that: tell them, and then once more: pc open {shlex.quote(str(a[0]))}', 'PERM_DENIED')
            elif x and not up and lacks(x[1]): FREE[0] = 0; raise Fail(f'"{a[0]}" needs the rights of an administrator: pc open {shlex.quote(str(a[0]))} admin, and the desktop asks the person for the password', 'PERM_DENIED')
            elif x and (x[0] and not any(w['id'] in before and fits(w) for w in ws) or t > 6):  # a second Audacity says that one is running already, and ends with an error: then that one is meant
                home = lambda f: os.path.dirname(os.path.realpath(f)) if f else ''; o_ = home(H.aimed(str(go))[0] or str(go)); q = next((w for w in ws if w['id'] in before and w.get('cls') == '#32770' and o_ not in ('', '/bin', '/usr/bin') and home(H.file_of(w['pid'])) == o_), None)  # it handed over to the one that runs already, and that still has a question: LibreOffice after a crash
                FREE[0] = 0; raise Fail(f'"{a[0]}" has ended without showing a window' + (f'. "{q["title"]}" was open already and has to be answered first: pc see {short(q)}' if q else f'. Its last words: {x[1]}' if x[1] else ''))
        if t > 20:
            FREE[0] = 0
            if any(fits(w) and theirs(w) for w in ws): raise Fail(f'no window of its own came up for "{a[0]}" within 20 s: the one there is belongs to another part that is at work in it. Open a file or a new document in the program by its shortcut, or do both in one part')
            return 'started, but no window of it came up within 20 s: pc see'
        nap(.018, True, .012)
    FREE[0] = 0
    if short(w) == 'openwith':  # left there, this question would lie over everything that comes after it
        H.U.PostMessageW(w['hwnd'], 16, 0, 0); end = time.time() + 1.5
        while H.U.IsWindow(w['hwnd']) and H.U.IsWindowVisible(w['hwnd']) and time.time() < end: nap(.03, True)
        c = could(go); raise Fail(f'Windows asked which program is to open {of_kind(go)}, and that question was closed again. Name the program: pc open "{c[0] if c else "PROGRAM"}" "{go}"', 'NOT_THERE')
    w = next((v for v in windows() if v['id'] == w['id']), w); named(w)  # its title may be another one by now
    if box_ and w['id'] not in before: BOXES[w['pid']] = box_; f_ = TMP / 'boxes.json'; store(f_, {**{p: b for p, b in load(f_, {}).items() if H.alive(int(p))}, str(w['pid']): box_})
    is_ours(w['pid'], t0, w['id'] if w['id'] not in before else ''); [RUNS.pop(k) for k, q in list(RUNS.items()) if not H.alive(q.pid)]; RUNS[a[0]] = H.Held(w['pid']); OPENED[a[0]] = w
    if w['id'] in guessed and w['id'] not in before: store(GOES_BY, {**{i: n for i, n in load(GOES_BY, {}).items() if H.U.IsWindow(int(i[2:]))}, w['id']: [clean(a[0]).removesuffix('.exe'), w['pid']]})
    if host_of(w) and not re.search(r'[\\/]', str(a[0])): STARTS[key_of(w)] = a[0]
    USED[clean(a[0]).removesuffix('.exe')] = USED[short(w)] = w['id'], {v['id'] for v in EVERY}, time.time(), ()
    CLAIMED[w['id']] = OF[w['pid']] = L.me()
    if w['id'] not in before and time.time() - ((seen_ := load(FIRST, {})).get('ids', {}).get(w['id']) or 0) > 25: seen_.setdefault('ids', {})[w['id']] = time.time(); store(FIRST, seen_)  # it was there before, but hidden: Word shows a file in a window that it had put away. What was opened here is ours all the same, and as young as a new one: it drops clicks like that
    if not WIN and not up and w['id'] not in before and (d := next((v for v in windows() if v['pid'] == w['pid'] and v.get('cls') == '#32770'), None)) and lacks('. '.join(filter(None, [d['title'], *(n.get('name') for n in E.tree(d['hwnd'], full=True))]))):  # its first window says that it was started without the rights it needs
        if H.free_rights(): H.end(w['pid']); return started_([a[0], 'admin', *a[1:]], before)
        print(f'(it says that it lacks the rights of an administrator: pc open {shlex.quote(str(a[0]))} admin starts it with them, once the person has typed the password)')
    if w['id'] not in before and (n := gone_past(w))['id'] != w['id']: w = OPENED[a[0]] = n; CLAIMED[w['id']] = L.me(); USED[clean(a[0]).removesuffix('.exe')] = USED[short(w)] = w['id'], {v['id'] for v in EVERY}, time.time(), ()
    if WIN and NAT and short(w) == 'notepad': w, page_ = a_page(w, was_, any(os.path.isfile(os.path.expanduser(str(x))) for x in (a[1:] or [go]))); OPENED[a[0]] = w
    else: page_ = ''
    return f"{'open' if w['id'] not in before else 'already open'}: {short(w)} ({w['title'][:60]}){page_}" + (', with ordinary rights, so that it can be used from here' if plain_ and w['id'] not in before else '')

# ---- a program that has frozen or fallen over: wait, close it with alt+f4, end its process, start it again
NEVER = {'csrss', 'winlogon', 'wininit', 'services', 'lsass', 'smss', 'dwm', 'svchost', 'system', 'registry', 'logonui', 'fontdrvhost', 'systemd', 'init', 'launchd', 'loginwindow', 'windowserver', 'xorg', 'xwayland', 'gnome-shell', 'gnome-session-binary', 'kwin_x11', 'kwin_wayland', 'plasmashell', 'xfwm4', 'xfce4-session', 'cinnamon', 'marco', 'mutter', 'dbus-daemon'}  # the system itself
RUNS = {}  # the process behind every program that was used, to notice when it is gone
STARTED = TMP / 'started.json'  # the processes that pc itself has started, with the moment they were born: a number alone may be used again. And the windows that it has opened: w-NUMBER
AS_IS = {}  # which windows were left as they are, and when that was said
def gone_past(w, secs=9):  # what stands before a program that was started here (a word of welcome, a choice of colours, a tip) is gone past by the rules of pc_past, which go on and never agree. -> the window to work in
    import pc_past as G
    if not NAT or not came_up(w) or foreign(w) or not (w.get('cls') == '#32770' and not WIN or blocks_(w)): not_now(w); return w  # on Windows many a program is such a window itself: dxdiag has a Next Page, the sound settings an OK that closes them, IExpress a Next that begins the job
    t0 = time.time(); did = []; was = None; since = t0; calm = 0
    while time.time() - t0 < secs and len(did) < 9:
        wanted(); mine = [v for v in windows() if v['pid'] == w['pid'] and came_up(v) and not v.get('minimized') and v['bounds']['width'] > 90]; q = next((v for v in mine if v.get('cls') == '#32770'), None); own = next((v for v in mine if v is not q and framed(v) and v.get('cls') != '#32770'), None)
        if not q:  # the program itself, once nothing more has come up over it for a moment
            calm = calm or (time.time() if own else 0)
            if calm and time.time() - calm > .45: break
            if not did or not H.alive(w['pid']): break
            nap(.05, True); continue
        calm = 0
        try: c = E.tree(q['hwnd'], full=True)
        except Fail: nap(.1); continue
        if did and not H.U.IsWindow(q['hwnd']): continue  # the program was busy with what comes next, and this one has gone while it was asked
        here = q['id'], tuple((x['name'], x['role'], 'offscreen' in (x.get('states') or [])) for x in c)
        if here == was:  # it was pressed, and shows the same as before
            if time.time() - since > 1.6: break
            nap(.06, True); continue
        go, off, why = G.leads_on(q['title'], c, alone=not own) if not c.cut else (None, [], 'not all of it could be read')
        if go and risk(q, go['name']): go, why = None, 'it asks something that matters'
        if not go: (did or not blocks_(own or q)) and why and time.time() - AS_IS.get((q['id'], why), 0) > 9 and print(f'("{q["title"][:60]}" is left as it is: {why})'); AS_IS[q['id'], why] = time.time(); break
        try: [own_press('click', q, x, {}) for x in off]; own_press('click', q, go, {})
        except Fail: break
        was, since = here, time.time(); did.append(f'"{q["title"][:50] or short(q)}": {go["name"]}' + (f' (without: {", ".join(x["name"][:50] for x in off)})' if off else '')); H.settle(.05, .5)
    if did: print('(went past what stood before it: ' + ', then '.join(x + (f' ({n} times)' if n > 1 else '') for x, n in collections.Counter(did).items()) + ')')
    return main_of(own) if did and own else next((v for v in windows() if v['id'] == w['id']), None) or own or w
def not_now(w):  # Firefox asks over its page whether it may be the default browser. Past that with the button that says no; what asks for a yes stays for the person
    import pc_past as G; did = False
    for _ in range(2 if NAT and not WIN and short(w) in BROWSERS and came_up(w) and not foreign(w) else 0):
        c = E.tree(w['hwnd']); go = None if c.cut or any(x['role'] in ('document', 'tab') for x in c) else G.leads_on(w['title'], c)[0]
        if not go or G.bare(go['name']) not in G.LATER: break
        try: own_press('click', w, go, {})
        except Fail: break
        print(f'(went past what stood before it: {go["name"]})'); H.settle(.05, .6); did = True
    return did
def late(app):  # a word of welcome or a tip that comes up only when `open` has long answered: GIMP 3 shows its own .15 s after its window, LibreOffice its tip after a second
    if WIN or not NAT: return False
    try: w = matching(app, EVERY)[0]
    except Fail: return False
    if time.time() - H.born(w['pid']) > 25 or not ours(w['pid']): return False
    from pc_past import WELCOME
    q = next((v for v in EVERY if v['pid'] == w['pid'] and v.get('cls') == '#32770' and came_up(v) and WELCOME.search(v['title'])), None)
    return bool(q) and not any(WELCOME.search(str(x)) for t in load(PAST, [])[-3:] for x in t) and gone_past(q)['id'] != q['id']  # not one that was just asked for
def came_up(w): return bool(load(FIRST, {}).get('ids', {}).get(w['id']))  # during the work. All others are the person's, also in a program that pc has started: they may have opened something of their own in it
def ours(p): return abs(load(STARTED, {}).get(str(p), 0) - H.born(p)) < .01 and H.born(p) > 0
def is_ours(p, t0, w=''):  # W: the window that came up with it
    b = H.born(p); k = {i: t for i, t in load(STARTED, {}).items() if (H.U.IsWindow(int(i[2:])) if i[:2] == 'w-' else H.alive(int(i)))}
    if b > t0 - 1: k[str(p)] = b
    if w: k[w] = time.time()
    if w or b > t0 - 1: store(STARTED, k)
STILL = {}  # what a process had done when it was last seen at work: seconds, bytes, when that was, and whether pc has watched it work since the last step
def still(p, anew=False):  # for how many seconds it has done nothing. The numbers only grow, so nobody has to look all the time: when they stand where they stood, nothing was done in between
    t, n, m = time.time(), H.cpu(p), H.io(p); k = STILL.get(p)
    if anew or not k or n < k[0]: len(STILL) > 60 and STILL.clear(); k = STILL[p] = [n, m, t, False]
    elif n - k[0] > .1 or m - k[1] > 50000: k[:] = n, m, t, True
    return t - k[2], k[3]
def frozen(h, p, least=0):  # will it never answer again? Windows says after five seconds without an answer that it hangs. It is only busy as long as it computes or writes, and may be all right when it waits for somebody:
    quiet, worked = still(p)  # a printer that is switched off, a slow shared folder, another program. That one gets more time, and so does one with an open connection, for it may wait for that
    if h and not H.hung(h) or quiet < 2.5 or H.locked() or wants_password(): return False
    return quiet > max(least, {True: 15, None: 10}.get(H.waits(h) if h else False, 5 if worked else 2.5))
def deaf(w, ms=300):  # does it not answer right now? As long as it does, nothing is wrong with it: its quiet time begins only when it stops. A program that had nothing to do for a minute has not hung for a minute
    h, p = behind(w); r = lend(H.stuck, h, ms); r or still(p, True); return r
def behind(w): h = H.behind(w['hwnd']); return h, H.pid(h)[0] if h != w['hwnd'] else w['pid']  # the window itself, also when Windows has put a pale copy in its place
def answers(w, ms=400):  # a program that does not answer right now is waited for here, before anything is asked of it or sent to it. How long that took; it stops when the program has frozen
    h, p = behind(w); t0 = time.time()
    if not deaf(w, ms): return 0
    while H.U.IsWindow(h) and H.stuck(h, 250):
        wanted()
        if q := wants_password(): raise Fail(f'{short(w)} does not answer, and {waits_for(q)}', 'BUSY')
        if frozen(h, p): raise Fail(f'"{w["title"][:60]}" does not answer and does nothing any more', 'APP_UNRESPONSIVE')
        if time.time() - t0 > 30: raise Fail(f'{short(w)} does not answer, but it is still at work. Wait until it is done: pc wait {short(w)} idle 300. Or end it: pc restart {short(w)}', 'BUSY')
        time.sleep(.05)
    return time.time() - t0
ENDED = [None]  # the process that had to be started again last
def revive(app, p, h=None, wait_=5, redo=None):  # starts it again. Never without asking when the person had it open: what is not saved is lost. REDO: says whether all steps are done again from the start anyway, for then their "open" starts it
    name, pack = H.who(p); line, exe = H.line_of(p), H.full(p); gone = not H.alive(p); t0 = time.time(); ENDED[0] = p; held_ = H.Held(p); up = not WIN and H.of_root(p)
    fell = lambda: f' (in {c[1]}, {c[2] if c[2].startswith("0x") else "0x" + c[2]})' if (c := H.last_crash(name, 120)) else ''
    while not gone:
        if H.fallen(p):  # it has crashed: there is nothing left in it that could be saved, and nobody has to be asked
            end = time.time() + 15
            while H.alive(p) and H.fallen(p) and time.time() < end: wanted(); nap(.15)
            H.alive(p) and H.end(p); gone = True; break
        if h and not H.U.IsWindow(h):  # closed, or fallen over just now: that shows in how it ended
            end = time.time() + 1
            while H.alive(p) and time.time() < end: time.sleep(.03)
            if not held_.crashed(): return None
            gone = True; break
        if h and not H.stuck(h, 250): return None  # it was only busy
        t = time.time(); gone = not H.alive(p); wanted()
        if frozen(h, p) or not wait_ and t - t0 > 3: break  # it does nothing any more, or somebody wants it ended
        if t - t0 > 30: raise Fail(f'{name} does not answer, but it is still at work. Wait until it is done: pc wait {app} idle 300. Or end it: pc restart {app}', 'BUSY')
        time.sleep(.1)
    if not gone:
        if not name or name in NEVER: raise Fail(f'{app} does not answer, and it belongs to the system itself: the person has to restart the computer', 'APP_UNRESPONSIVE')
        mine = ours(p) and all(came_up(w) for w in windows() if w['pid'] == p)  # everything in it is from this work
        if wait_ and (not mine or name == 'explorer') and not asking() and not YOLO.exists(): raise Fail(f'{name} does not answer any more. It was open before this work, and what was not saved in it would be lost: so it was not ended. Where nothing can be lost, or the person has ordered it: pc restart {app}', 'APP_UNRESPONSIVE')
        if (not mine or name == 'explorer') and asking() and ask(f'"{H.title(h)[:80] if h else name}" ({name}) does not answer any more.\n\nEnd it and start it again? What was not saved in it will be lost.' + (' All folder windows and the taskbar go away for a moment.' if name == 'explorer' else ''), 'End and restart') != 'End and restart': raise Fail(f'{name} does not answer, and ' + (f'nobody has answered the question whether it may be ended: what is not saved in it would be lost. If the person says yes, or if there is nothing to lose: pc restart {app}' if getattr(ask, 'silent', False) else 'the person did not want it ended. Tell them'), 'APP_UNRESPONSIVE')
        dead = bool(h and H.hung(h))  # no key reaches it any more, and one that is late would close what comes to the front behind it
        try: dead or H.U.SetForegroundWindow(h); H.send(H.key(18, 0, None), H.key(115, 0, None), H.key(115, 1, None), H.key(18, 1, None)) if h and not dead and H.root(H.U.GetForegroundWindow()) in (h, H.root(h)) else H.U.PostMessageW(h, 0x112, 0xF060, 0)
        except Fail: pass
        end = time.time() + (.3 if dead and still(p)[0] > 2 else 1.5)
        while H.alive(p) and time.time() < end: time.sleep(.05)
        if H.alive(p) and not H.end(p): raise Fail(f'{name} could not be ended', 'APP_UNRESPONSIVE')
        E.brought_down(name + EXE)
    how = ('has crashed' + fell() if held_.crashed() or H.last_crash(name, 60) else 'had closed by itself') if gone else 'had frozen'
    if redo and redo(p): OPENED.pop(app, None); return f'{name} {how}{"" if gone else " and was ended"}. What was not saved in it is gone'
    before = {w['id'] for w in windows() if w['pid'] != p}; t0 = time.time(); a = H.parts(line)[1:]; held = {}  # its own may be listed for a moment more, and the next one may get the same number
    if pack: H.start('shell:AppsFolder\\' + pack)
    elif exe: begun(exe, subprocess.list2cmdline(a) or None, not RAISED and modest(exe), up)
    else: OPENED.pop(app, None); return opened([app])
    while time.time() - t0 < 20:
        if w := next((w for w in windows() if w['id'] not in before and name in (short(w), also_called(w)) and w['bounds']['width'] > 90), None):
            style = H.U.GetWindowLongW(w['hwnd'], -16)
            if time.time() - held.setdefault(w['id'], time.time()) < (.06 if style & 0xC00000 == 0xC00000 or style & 0x80000 else .9) or H.stuck(w['hwnd'], 250): time.sleep(.015); continue  # a welcome picture without a title bar goes away again
            filled(w); is_ours(w['pid'], t0, w['id']); OPENED[app] = w; return f'{name} {how}: it was {"" if gone else "ended and "}started again. What was not saved in it is gone'
        time.sleep(.05)
    raise Fail(f'{name} was ended, but it did not start again', 'APP_UNRESPONSIVE')
def rescue(app, e, redo=None):  # after a step that failed: is the program itself in trouble? Then it is started again, and the caller hears about it
    if not NAT or os.environ.get('PC_HANDS') == 'off' or e.code == 'BUSY': return None
    try: w = matching(app, windows())[0]; h, p = behind(w)
    except Fail:
        held_ = RUNS.get(app); w = None; h = None
        if held_ and (w := next((v for v in EVERY if v['cls'] == 'Ghost' and behind(v)[1] == held_.pid), None)): return revive(app, held_.pid, behind(w)[0], redo=redo)  # the pale copy that Windows shows of a frozen window belongs to Windows
        if not held_ and e.code == 'NOT_THERE' and str(e).startswith('no open window matches') and not runs(clean(app).removesuffix('.exe')) and (c := H.last_crash(clean(app))): raise Fail(f'{app} has crashed at {time.strftime("%H:%M:%S", time.localtime(c[0]))} (in {c[1]}, {c[2]}) and is not open any more. What was not saved in it is gone. pc open {app} starts it again; pc know {app} shows what was done in it, and pc again {app} does the last job once more')  # between two calls
        if not held_ or not held_.crashed(): return None  # closed, by a step or by the person: that is how it should be
        p = held_.pid
    if w and not H.stuck(h): return None
    return revive(app, p, h, redo=redo)

# ---- the person's own Chrome, where they are signed in: seen on the screen, and used with mouse and keys, as they do it themselves. Nothing in Chrome has to be switched on for that
TABS = []; CHOSEN = []  # the tabs that were opened here, in the person's Chrome, and the one that was gone to by its name last
SHOWN = ['', []]  # the page that see() has numbered last, and what it listed
def my_words(say):  # the same words as in pc's own browser (pc_web.py), as far as eyes and hands reach
    own = browser_pid(); front_ = [None]; TABS, CHOSEN, SHOWN = my_words.__dict__.setdefault('of', {}).setdefault(asker(), ([], [], ['', []]))  # those of this agent, whoever else has had a turn since its last call: its own program in the background, a part of a job, another agent. When they are lost every tab counts as the person's
    def yours():  # what is pressed and typed goes into the tab in front: only into one that was opened here, or gone to by its name. Any other is the person's, also before one was opened here
        t = front_[0] or at_front(); front_[0] = None
        if not (t and any(E.same(t['ref_id'], r) for r in TABS + CHOSEN)): raise Fail('the tab in front belongs to the person, so nothing was done there: new_tab(address) opens one for you, switch_tab("its title") goes back to yours, or to one of theirs when they want it done there')
    def tabs_(): return [n for n in tree(window_()) if n['role'] == 'tab' and n.get('ref_id')]
    def at_front(): return next((n for n in tabs_() if 'selected' in n['states']), None)
    def window_():
        nonlocal own; own = browser_pid()  # pc's own browser may have been started meanwhile
        w = [w for w in windows() if short(w) == 'chrome' and w['pid'] != own and w['cls'] == 'Chrome_WidgetWin_1' and w['bounds']['height'] > 300]
        if not w: raise Fail("the person's Chrome is not open: new_tab(address) opens it")
        return sorted(w, key=lambda w: not w['is_focused'])[0]
    def page(w=None):  # (window, the page itself, what is on it)
        wanted(); w = w or window_(); t = labelled_all(E.tree(w['hwnd'], limit=6000, secs=6)); front_[0] = next((n for n in t if n['role'] == 'tab' and n.get('ref_id') and 'selected' in n['states']), None); docs = [i for i, n in enumerate(t) if n.get('aid') == 'RootWebArea' and (n.get('bounds') or {}).get('width', 0) > 100]
        if not docs: raise Fail('no page is to be seen in that window')
        away = {clean(n['name'])[:40] for n in t if n['role'] == 'tab' and n.get('name') and 'selected' not in n['states']}; i = max(docs, key=lambda i: ('offscreen' not in t[i]['states'], clean(t[i].get('name'))[:40] not in away or clean(t[i].get('name'))[:40] in clean(w['title']), bool(t[i].get('name')) and clean(t[i]['name'])[:40] in clean(w['title']), t[i]['bounds']['width'] * t[i]['bounds']['height'])); j = i + 1  # tabs in the background are in there too
        while j < len(t) and t[j]['depth'] > t[i]['depth']: j += 1
        return w, t[i], t[i + 1:j]
    def labelled_all(t): return labelled(t, None)
    def running(t):  # what stands on a page, one thing after the other. A link in a sentence is told twice, within it and by itself
        out = ['']
        for n in t:
            if n['role'] in ('statictext', 'link', 'cell', 'option') and (v := (n.get('name') or '').strip()) and not (n['role'] == 'link' and v in out[-1]) and not (n['role'] == 'statictext' and v == out[-1]): out.append(v)
        return '\n'.join(out)
    def page_info(): w, d, t = page(); b = d['bounds']; return {'url': d.get('value') or '', 'title': d.get('name') or w['title'].rsplit(' - ', 1)[0], 'w': int(b['width']), 'h': int(b['height'])}
    def state(w=None):
        try: w, d, t = page(w); return d.get('value'), d.get('name'), len(t)
        except Fail: return None
    def wait_for_load(timeout=15.0):
        end = time.time() + timeout; was = None; since = time.time()
        while time.time() < end:
            now = state()
            if now != was: was, since = now, time.time()
            elif now and now[2] > 3 and time.time() - since > .35: return True
            time.sleep(.06)
        return False
    def new_tab(url='about:blank'):
        nonlocal own; own = browser_pid(); exe = on_disk('chrome') or 'chrome.exe' if WIN else chrome_file()
        url = url if '://' in url or url.startswith('about:') else 'https://' + url; host = lambda u: '.'.join((urllib.parse.urlsplit(u).hostname or u).split('.')[-2:]); was = {w['id']: w['title'] for w in windows()}
        old = [n for w in windows() if short(w) == 'chrome' and w['pid'] != own and w['cls'] == 'Chrome_WidgetWin_1' for n in tree(w) if n['role'] == 'tab' and n.get('ref_id')]  # in all windows: the address may open in another one than the one in front
        H.start(exe, subprocess.list2cmdline([url])); end = time.time() + 10
        while time.time() < end and not any(short(w) == 'chrome' and w['pid'] != own and was.get(w['id']) != w['title'] for w in windows()): time.sleep(.04)
        H.front(window_()['hwnd']); wait_for_load(12); tried = set(); came_ = at_front()
        while host(page_info()['url']) != host(url) and not url.startswith('about:') and len(tried) < 4:  # an extension may open a page of its own at the same moment, and lie in front
            t = next((n for n in reversed(tabs_()) if 'selected' not in n['states'] and n['name'] not in tried and not any(E.same(n['ref_id'], o['ref_id']) for o in old)), None)
            if not t: break  # it was sent on to another address
            tried.add(t['name']); own_press('click', window_(), t, {}); wait_for_load(6)
        if tried and came_ and host(page_info()['url']) != host(url) and (t := next((n for n in tabs_() if E.same(n['ref_id'], came_['ref_id'])), None)): own_press('click', window_(), t, {}); wait_for_load(6)  # none of them was it: back to the one that came up first
        i = page_info(); host(i['url']) == host(url) or say(f'(asked for {url[:80]}, but the page in front is {i["url"][:100]})'); t = at_front()
        if not t or any(E.same(t['ref_id'], n['ref_id']) for n in old): raise Fail('no new tab came up: the one in front belongs to the person')
        TABS.append(t['ref_id']); del TABS[:-60]; return i['title']
    def goto_url(url):  # only in a tab that was opened here. In one of the person's there may be a letter that is half written
        t = at_front()
        if not t or not any(E.same(t['ref_id'], r) for r in TABS): return new_tab(url)
        w = window_(); H.press(H.front(w['hwnd']), 'ctrl+l'); H.settle(); H.press(w['hwnd'], 'delete'); put_text(w, url); H.press(w['hwnd'], 'return'); time.sleep(.3); wait_for_load()
    ROLES = INTERACTIVE_ = {'button', 'link', 'textfield', 'searchfield', 'combobox', 'checkbox', 'radiobutton', 'switch', 'tab', 'menuitem', 'option', 'slider', 'menubutton', 'treeitem'}
    def see(words=None, most=60):
        w, d, t = page(); q = clean(words); got = [n for n in t if n.get('ref_id') and n['role'] in ROLES and (n.get('name') or n['role'] in ('textfield', 'searchfield')) and (not q or q in clean(f"{n.get('name')} {n.get('value')} {n['role']}"))]; on = [n for n in got if 'offscreen' not in n['states']]; seen, out = set(), []
        for n in on + [n for n in got if n not in on]:
            k = (n['role'], n.get('name'), n.get('value'))
            if n['role'] == 'link' and k in seen: continue
            seen.add(k); out.append(n)
        SHOWN[:] = [(d.get('value') or '').split('#')[0], out]; return '\n'.join([f'{d.get("name") or ""}  {(d.get("value") or "")[:140]}'] + [f'{i} {n["role"]} "{(n.get("name") or "")[:110]}"' + (f' = {str(n["value"])[:80]}' if n.get('value') and n['role'] != 'link' else '') + (' (on)' if {'checked', 'pressed', 'selected'} & set(n['states']) else '') + (' (off)' if 'disabled' in n['states'] else '') + (' (further down or up)' if 'offscreen' in n['states'] else '') for i, n in enumerate(out[:most], 1)] + ([f'... {len(out) - most} more: see("word") filters'] if len(out) > most else []))
    def look_for(what, secs, roles=None):
        end = time.time() + secs
        while True:
            w, d, t = page()
            if isinstance(what, int):
                if SHOWN[0] != (d.get('value') or '').split('#')[0]: raise Fail('see() first: the numbers belong to another page')
                if not 0 < what <= len(SHOWN[1]): raise Fail(f'there is no number {what}: see() gives them')
                n = SHOWN[1][what - 1]
                if roles and n['role'] not in roles: raise Fail(f'number {what} is the {n["role"]} "{(n.get("name") or "")[:60]}", not a field')
                try: return w, {**n, 'bounds': E.where(n['ref_id'])}, d
                except Fail: raise Fail(f'number {what} ("{(n.get("name") or "")[:60]}") is gone: see() again')
            n, sc = best([n for n in t if n.get('ref_id') and n['role'] in (roles or ROLES)], what)
            if not n and not roles: n, sc = best([n for n in t if n['role'] in ('statictext', 'image', 'group') and (n.get('bounds') or {}).get('width')], what)
            if n: return w, n, d
            if roles and time.time() > end - secs + 1.2 and (other_ := best([n for n in t if n.get('ref_id') and n['role'] in ROLES], what))[1] >= 2.4: raise Fail(f'{what!r} is the {other_[0]["role"]} "{(other_[0].get("name") or "")[:60]}", not a field')
            if time.time() > end:
                import difflib; have = list(dict.fromkeys(str(n['name'])[:60] for n in t if n.get('name') and n['role'] in ROLES)); raise Fail(f'nothing called {what!r} on this page. It has: ' + ' | '.join(dict.fromkeys(difflib.get_close_matches(str(what), have, 6, .4) + have[:25])))
            time.sleep(.08)
    def press_(w, n):
        yours()
        if n.get('ref_id'): return own_press('click', w, n, {})
        b = n['bounds']; H.click(w['hwnd'], int(b['x'] + b['width'] / 2), int(b['y'] + b['height'] / 2)); return 'ok'
    def click(what, secs=6):
        w, n, d = look_for(what, secs); yours()  # before the person is asked anything
        if isinstance(what, str) and n['role'] != 'link' and len(like := [c for c in page(w)[2] if c['role'] == n['role'] and clean(c.get('name')) == clean(n.get('name')) and 'offscreen' not in c['states'] and c['bounds']['width']]) > 1: raise Fail(f'there are {len(like)} called "{n.get("name")}": see({what!r}) numbers them, then click(number)')
        ONCE.clear(); t_ = time.time(); permit({**w, 'app_name': urllib.parse.urlsplit(d.get('value') or '').hostname or w['app_name'], 'title': d.get('name') or w['title']}, n.get('name'), what if isinstance(what, str) else None)
        if time.time() - t_ > .3:  # the person was asked, and has perhaps looked at another page meanwhile
            at_ = d.get('value'); w, n, d = look_for(what, 2)
            if d.get('value') != at_: raise Fail('while the person was asked another page has come to the front: nothing was pressed. Go back to yours with switch_tab and press again', 'NOT_IN_FRONT')
        was = state(w); press_(w, n); end = time.time() + 1.2; now = was
        while time.time() < end and (now := state()) == was: time.sleep(.05)
        if now and was and now[0] != was[0]: wait_for_load(10); i = page_info(); return f'clicked {n["role"]} "{(n.get("name") or "")[:80]}" -> now at {i["url"][:150]} ({i["title"][:80]})'
        return f'clicked {n["role"]} "{(n.get("name") or "")[:80]}"' + (' -> the page has changed' if now != was else '')
    def fill_(what, value, secs=6, over=False):  # OVER: also over a longer text that is there already
        w, n, d = look_for(what, secs, {'textfield', 'searchfield', 'combobox', 'checkbox', 'switch', 'radiobutton', 'slider'})
        if 'secure' in n['states']: raise Fail('a password: the person types that')
        if n['role'] in ('checkbox', 'switch', 'radiobutton'):
            wish = value is True or str(value).lower() in ('on', 'yes', 'true', '1'); is_on = lambda: bool({'checked', 'pressed'} & set((look_for(what, 0, {n['role']})[1])['states']))
            if wish != bool({'checked', 'pressed'} & set(n['states'])): press_(w, n); H.settle(); time.sleep(.1)
            if is_on() != wish: raise Fail(f'"{n.get("name")}" stays {"off" if wish else "on"}')
            return 'on' if wish else 'off'
        yours()
        if n['role'] == 'combobox':  # an entry of the list with this name; a box that takes any text gets the text
            try: choose(w, n, str(value), n.get('name')); return str(value)
            except Fail as e:
                if 'SetValue' not in n['available_actions'] or e.sent or e.code != 'NOT_THERE': raise
        old = E.text_of(n['ref_id']) or ''
        if not over and old.strip() and ('\n' in old.strip() or n['bounds']['height'] > 60 * H.U.GetDpiForWindow(w['hwnd']) / 96): raise Fail(f'"{n.get("name")}" already holds text: "{old[:80]}". fill(name, text, over=True) replaces all of it')
        own_press('click', w, n, {}) if n.get('ref_id') else press_(w, n); H.settle(); g = E.focused()
        if g and g['role'] not in FIELDS: raise Fail(f'"{n.get("name")}" did not take the cursor; nothing was typed')
        H.press(w['hwnd'], 'ctrl+a'); put_text(w, str(value), over=True) if str(value) else H.press(w['hwnd'], 'delete')
        return E.text_of(n['ref_id']) or str(value)
    def text(selector=None, limit=4000): w, d, t = page(); v = re.sub(r'\\n{3,}'.replace('\\\\', '\\'), '\n\n', (E.text_of(d['ref_id']) if d.get('ref_id') else None) or running(t)).strip(); return v if len(v) <= limit else v[:limit] + f'\n... {len(v) - limit} more signs'
    def wait_for(what, secs=10):
        end = time.time() + secs; q = what.lower()
        while True:
            try:
                w, d, t = page()
                if q in f"{d.get('value')} {d.get('name')}".lower() or any(q in str(n.get('name') or '').lower() for n in t): return True
            except Fail: pass
            if time.time() > end: raise Fail(f'"{what}" did not come up within {secs:g} s')
            time.sleep(.1)
    def press_key(key, modifiers=0):
        yours(); w = window_(); H.front(w['hwnd'])
        try: [one_key(w, k) for k in keys_meant(['+'.join([n for bit, n in ((2, 'ctrl'), (4, 'cmd'), (1, 'alt'), (8, 'shift')) if modifiers & bit] + ['shift'] * (len(key) == 1 and 'A' <= key <= 'Z' and not modifiers) + [key])], 'cmd')]
        finally: latin_off()
    def there(what):  # is it on the page now? A number of see(), or a name
        try: return bool(look_for(what, 0))
        except Fail: return False
    def type_text(text): yours(); put_text(window_(), text)
    def scroll(x=None, y=None, dy=300, dx=0): w, d, t = page(); b = d['bounds']; H.wheel(w['hwnd'], int(b['x'] + b['width'] / 2), int(b['y'] + b['height'] / 2), -round(dy / 100) or (-1 if dy > 0 else 1))
    def list_tabs(include_chrome=True): return [{'title': n['name'], 'current': 'selected' in n['states']} for n in tree(window_()) if n['role'] == 'tab']
    def switch_tab(title):
        w = window_(); n = pick([n for n in tree(w) if n['role'] == 'tab'], title if isinstance(title, str) else title['title'])
        if not n: raise Fail(f'no tab called {title!r}')
        own_press('click', w, n, {}); CHOSEN[:] = [n['ref_id']]; return n['name']  # chosen on purpose: then it may also be one of the person's
    def close_tab():  # only one that was opened here
        t = at_front()
        if not t or not any(E.same(t['ref_id'], r) for r in TABS): raise Fail('that tab belongs to the person: only tabs opened here are closed')
        H.press(window_()['hwnd'], 'ctrl+w')
    def capture_screenshot(path=None, **_): w, d, t = page(); b, o = d['bounds'], w['bounds']; path = str(path or TMP / f'shot-{int(time.time() * 1000)}.png'); look(w).crop((int(b['x'] - o['x']), int(b['y'] - o['y']), int(b['x'] - o['x'] + b['width']), int(b['y'] - o['y'] + b['height']))).save(path); return path
    def click_at(x, y, *_):
        w, d, t = page(); yours(); b, o = d['bounds'], w['bounds']; ONCE.clear(); t_ = time.time(); beside({**w, 'app_name': urllib.parse.urlsplit(d.get('value') or '').hostname or w['app_name']}, b['x'] - o['x'] + x, b['y'] - o['y'] + y)
        if time.time() - t_ > 1.5 and page()[1].get('value') != d.get('value'): raise Fail('while the person was asked another page has come to the front: nothing was pressed', 'NOT_IN_FRONT')
        H.click(w['hwnd'], int(b['x'] + x), int(b['y'] + y)); return 'ok'
    def save_(path, *way, secs=60, over=False):  # as in pc's own browser, but the way has to be named: here the person is signed in, and nothing is tried out
        import pc_save as V
        if not way: raise Fail('in the person\'s Chrome name what leads to the file: save(path, "File", "Export as SVG")')
        p, e = V.place(path, L.me().cwd or os.getcwd(), over, Fail); d = downloads(); was = {x.name for x in os.scandir(d)}; [click(n) for n in way]; t0 = time.time()
        while True:
            wanted(); new = [x for x in os.scandir(d) if x.is_file() and x.name not in was]; f = [x for x in new if not x.name.endswith(HALF) and not UNNAMED.fullmatch(x.name) and x.stat().st_size]
            if f and len(f) == len(new): break
            if time.time() - t0 > (secs if new else 12): raise Fail(f'no file has come to {d}' if not new else f'the file is still on its way to {d}', 'NOT_YET')
            time.sleep(.08)
        f = max(f, key=lambda x: x.stat().st_mtime).path; k = os.path.splitext(f)[1]; same = not e or not k or V.same_kind(k, e); f = V.told_of(V.put(f, p if same and e else os.path.splitext(p)[0] + k)); return f if same else f'(this is no .{e}) {f}'
    def in_own(name):  # looking something up needs nobody who is signed in: that is done in pc's own browser
        def f(*a, **k):
            nonlocal own; import pc_web as W
            d = dress(browser()['Browser']); own = browser_pid(); W.FREE[0] = stayed; b = W.Browser(PORT, dress=d)
            try: return L.aside(W.helpers(b, say, None, None, str(TMP))[name], *a, **k)
            finally: b.w.shut()
        return f
    def only_own(*a, **k): raise Fail("js and cdp work only in pc's own browser (pc browser own). In the person's Chrome use see, click, fill, text, wait_for, press_key")
    return {'new_tab': new_tab, 'goto_url': goto_url, 'wait_for_load': wait_for_load, 'page_info': page_info, 'see': see, 'click': click, 'fill': fill_, 'text': text, 'wait_for': wait_for, 'there': there, 'save': save_, 'press_key': press_key, 'type_text': type_text, 'scroll': scroll, 'list_tabs': list_tabs, 'switch_tab': switch_tab, 'close_tab': close_tab, 'capture_screenshot': capture_screenshot, 'wait': lambda seconds=1.0: L.aside(time.sleep, seconds), 'js': only_own, 'cdp': only_own, 'search': in_own('search'), 'read_all': in_own('read_all'), 'click_at_xy': click_at, 're': re, 'time': time, 'json': json, 'Fail': Fail}

# ---- browser
WEB_AS = {'windows': ('Windows NT 10.0; Win64; x64', 'Win32', 'Windows', '15.0.0', 'x86'), 'mac': ('Macintosh; Intel Mac OS X 10_15_7', 'MacIntel', 'macOS', '15.0.0', 'arm'), 'linux': ('X11; Linux x86_64', 'Linux x86_64', 'Linux', '', 'x86')}
def chrome_file():
    if WIN: return next((str(p) for r in ('PROGRAMFILES', 'PROGRAMFILES(X86)', 'LOCALAPPDATA') for s in ('Google/Chrome/Application/chrome.exe', 'Microsoft/Edge/Application/msedge.exe') if os.environ.get(r) and (p := pathlib.Path(os.environ[r]) / s).exists()), None)
    if MAC: return next((str(p) for n in ('Google Chrome', 'Microsoft Edge', 'Chromium', 'Brave Browser') for r in ('/Applications', HOME / 'Applications') if (p := pathlib.Path(r) / f'{n}.app/Contents/MacOS/{n}').exists()), None)
    import shutil; return next((f for n in ('google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser', 'microsoft-edge', 'microsoft-edge-stable', 'brave-browser') if (f := shutil.which(n))), None)
def browser():
    v = lambda: json.loads(net(f'http://127.0.0.1:{PORT}/json/version', secs=2).read())
    try: return v()
    except OSError: pass
    exe = chrome_file()
    if not exe: raise Fail('no Chrome or Edge found')
    subprocess.Popen([exe, f'--remote-debugging-port={PORT}', f'--user-data-dir={ROOT / "browser"}', '--no-first-run', '--no-default-browser-check', '--force-renderer-accessibility', *FLAGS, *([] if WIN or MAC else ['--password-store=basic']), 'about:blank'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL, start_new_session=True)
    for _ in range(60):
        time.sleep(.25)
        try: return v()
        except OSError: pass
    raise Fail('the browser did not start')
try: from pc_web import FLAGS
except (ImportError, SyntaxError): FLAGS = ()
NO_WEB = r'''(()=>{const no=/^(reject( all)?( cookies)?|decline( all)?|deny( all)?|refuse( all)?|(use )?(only )?(strictly )?necessary( cookies)?( only)?|essential( cookies)? only|only essential( cookies)?|no,? thanks|not now|maybe later|later|skip|dismiss|close|×|✕|全部拒绝|拒绝|仅必要|以后再说|稍后|暂不|不用了|跳过|关闭)$/i,
nag=/cookie|privacy|newsletter|subscri|notification|discount|% off|offer|get the app|download the app|survey|feedback|隐私|订阅|优惠|通知|下载.{0,4}(app|应用|客户端)/i, keep=/unsaved|discard|delete|payment|checkout|未保存|删除|支付/i, done=[];
const inUse=x=>[...x.querySelectorAll('input,textarea')].some(i=>i.type=='password'||/username|one-time/.test(i.autocomplete||'')||(i.tagName=='TEXTAREA'||/^(text|email|tel|search|number)$/.test(i.type))&&i.value);
for(const b of document.querySelectorAll('button,[role=button],a,input[type=button]')){const t=(b.innerText||b.value||b.getAttribute('aria-label')||b.title||'').trim().replace(/\s+/g,' ');if(!no.test(t)||!b.getClientRects().length)continue;let box=null;for(let p=b;p&&p!==document.body;p=p.parentElement){if(getComputedStyle(p).position==='fixed'||/dialog/.test(p.getAttribute('role')||'')||p.tagName==='DIALOG')box=p}
if(!box||!box.isConnected||inUse(box)||box.querySelector('nav,main,[role=navigation],[role=main]'))continue;const x=(box.innerText||'').slice(0,3000);if(/^(reject|decline|deny|refuse|全部拒绝|拒绝)/i.test(t)&&!/cookie|privacy|consent|隐私/i.test(x))continue;if(nag.test(x)&&!keep.test(x)){b.click();done.push(t);if(done.length>3)break}}return done.join(', ')})()'''
MADE_ = TMP / 'tabs.json'  # the pages that agents have opened in pc's own browser, and when
THEIRS = threading.Lock()  # whoever is at work in the Chrome of the person
HELD = {}  # the connections to pc's own browser, one for every agent, kept for as long as pc is awake: {who: connection}
def dress(v):  # how the browser introduces itself, when it was asked to be another system; nothing else about the machine is changed
    f = ROOT / 'web-as'; me = f.read_text().strip() if f.exists() else 'real'
    if me not in WEB_AS or me == SYS: return None
    ua, plat, name, ver, arch = WEB_AS[me]; maj = v.split('/')[1].split('.')[0]; br = [{'brand': 'Google Chrome', 'version': maj}, {'brand': 'Chromium', 'version': maj}, {'brand': 'Not_A Brand', 'version': '24'}]
    return {'userAgent': f'Mozilla/5.0 ({ua}) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/{maj}.0.0.0 Safari/537.36', 'platform': plat, 'userAgentMetadata': {'brands': br, 'platform': name, 'platformVersion': ver, 'architecture': arch, 'bitness': '64', 'model': '', 'mobile': False}}
def top_():  # the lane of the whole call, of which this may be a part
    l = L.me()
    while l.up: l = l.up
    return l
def seated(title): return {'app_name': 'chrome.exe', 'title': title or '', 'bounds': {}}
def short_of_memory(least=1.2):  # is there less than so many gigabytes left? Then everything on this computer waits for the disk
    if not WIN: return False
    import ctypes as C
    class Told(C.Structure): _fields_ = [('size', C.c_ulong), ('load', C.c_ulong), *((n, C.c_ulonglong) for n in ('all', 'free', 'b', 'c', 'd', 'e', 'f'))]
    m = Told(C.sizeof(Told)); return bool(C.windll.kernel32.GlobalMemoryStatusEx(C.byref(m))) and m.free < least * 2 ** 30
def stayed():  # a page of pc's own browser asks something ("Leave site?") in a window of its own, and nobody is there who waits for that: until it is answered the page does nothing, and the whole window takes no click. It is put away, which means no: the page stays as it is, and nothing is lost
    if not NAT or not (pid := browser_pid()): return 0
    n = 0; end = time.time() + 2
    said = lambda t: [c for c in t if c['role'] == 'button' and clean(c.get('name')) not in FRAME]; asks = lambda t: 1 <= len(said(t)) <= 2 and not any(c['role'] in ('textfield', 'searchfield', 'textarea', 'document', 'webarea') for c in t)  # one with a field is left: it may be a password
    while time.time() < end:  # behind one of them another one may be waiting
        hit = None
        if not WIN:  # there it is drawn into the window of the browser (Linux), or hangs on it (Mac)
            try: hit = next((t for v in E.windows() if v['pid'] == pid for t in ([E.tree(v['hwnd'], limit=60, secs=.6)] if v['cls'] == '#32770' else E.drawn_in(v['hwnd'])) if asks(t)), None); hit and E.act(min(said(hit), key=lambda c: ('focused' in c['states'], c['bounds']['x']))['ref_id'], 'press')  # the cursor is on "Leave"
            except Fail: hit = None
            if not hit: break
            n += 1; time.sleep(.15); continue
        for h in E._handles():
            if E._pid(h) != pid or not H.U.IsWindowVisible(h) or not H.U.GetWindow(h, 4) or not H.cls(h).startswith('Chrome_WidgetWin'): continue
            try: t = E.tree(h, limit=60, secs=.6)
            except Fail: continue
            if asks(t): hit = h; break
        if not hit: break
        H.U.PostMessageW(hit, 0x10, 0, 0); n += 1; over = time.time() + .8
        while H.U.IsWindow(hit) and H.U.IsWindowVisible(hit) and time.time() < over: time.sleep(.03)
        time.sleep(.12)
    if n: print('(a page of the browser asked whether to leave it, and nobody was waiting for that: it stays as it is)')
    return n
def tab_of(who): import zlib; return TMP / f'tab-{zlib.crc32(who.encode()):08x}'  # which page this agent is in
def connected(W, who, part=None, opens_=True):  # the connection of this agent, or of this part of a job, with a page of its own. A second program of the same agent at the same time gets one for itself, only for as long as it runs. Does it open no page, it means the one that is there
    d = dress(browser()['Browser']); W.FREE[0] = stayed; stayed(); b = getattr(part, 'web', None) if part else HELD.get(who)
    if b and b.used: was = b.tab; b = W.Browser(PORT, dress=d); b.attach(b.make() if opens_ or not was else was); b.extra = True; return b
    if not b or b.dress != d or not b.alive():
        b = W.Browser(PORT, tabfile=None if part else tab_of(who), dress=d); there_ = {t['targetId'] for t in b.tabs()}; last = lambda f: f.read_text().strip() if f.exists() else ''
        if part: part.web = b
        else: HELD[who] = b
        if part or last(b.file) not in there_ and (b.theirs() or any(last(f) in there_ for f in TMP.glob('tab-*'))): b.attach(b.make())  # the pages that are there belong to others. Is there nobody else, it goes on with the page that is open
        for k in [k for k in list(HELD)[:-8] if not HELD[k].used]: HELD.pop(k).w.shut()
        if not part:
            try: b.tidy({t for t, at in load(MADE_, {}).items() if time.time() - at > 3600} - {last(f) for f in TMP.glob('tab-*') if time.time() - f.stat().st_mtime < 7200})
            except (OSError, Fail): pass  # it is only for the sake of order
    if not part:
        HELD[who] = HELD.pop(who)  # the one used last stands last
        try:  # every page that is open costs memory, goes on working, and is read along with the one in front: only the last few stay
            most_ = 2 if short_of_memory() else 6; made_ = load(MADE_, {}); there_ = {t['targetId'] for t in b.tabs()} if len(made_) > most_ else set(); old_ = sorted((at, t) for t, at in made_.items() if t in there_); keep_ = {f.read_text().strip() for f in TMP.glob('tab-*') if time.time() - f.stat().st_mtime < 7200} if len(old_) > most_ else set()
            if len(old_) > most_: b.tidy({t for at, t in old_[:len(old_) - most_] if t not in keep_ and time.time() - at > 180}, most_)
        except (OSError, Fail): pass
    return b
def surf(code):  # the quick way. None: this code needs browser-use
    try: import pc_web as W
    except (ImportError, SyntaxError): return None
    l = L.me(); part = l if l.up else None; who = asker(); home = l.cwd or os.getcwd(); W.Fail = Fail; W.STOP[0] = wanted; W.MADE[0] = lambda t: store(MADE_, {**dict(list(load(MADE_, {}).items())[-300:]), t: round(time.time())}); W.WAYS[0] = web_way; W.SHOWS[0] = lambda im, title, points=False: (p := getattr(top_(), 'pics', None)) is not None and p.append((im, title, 1 if points else .999, []))
    def carry(code, names):
        try: carried('web ' + (l.name if part else ''), code, names, who); return 0
        except SystemExit as e:
            if l.left(): raise
            if isinstance(e.code, str): print(e.code, file=sys.stderr); return 1
            return e.code or 0
        except Exception as e: s_ = failed_in(e, code)[0]; WEB_LEFT[who] = '\n'.join(code.splitlines()[:s_.lineno - 1]) if s_ else ''; print(mistake(e).replace('Fail: ', ''), file=sys.stderr); return 1
    if WHOSE.exists() and NAT:  # there every word acts on the tab in front, so one program goes after the other
        while not THEIRS.acquire(blocking=False): wanted(); L.aside(time.sleep, .1)
        try: return W.play(code, {n: L.word(f) if callable(f) and f is not Fail else f for n, f in my_words(print).items()} | {'open': opens()}, carry)
        finally: THEIRS.release()
    if not W.can(code): return None
    b = connected(W, who, part, bool(re.search(r'new_tab|goto_url', code))); b.used = l.loose = True  # its program goes on without the turn
    try: return L.aside(W.run, code, b, print, lambda name, title, by=None: L.inside(lambda: (ONCE.clear(), permit(seated(title), name, by))), popups=None if NOPOP.exists() else NO_WEB, pictures=str(TMP), carry=carry, folder=home)
    finally:
        b.used = l.loose = False
        if getattr(b, 'extra', False):
            try: [b.post('Target.closeTarget', targetId=t) for t in b.mine]; b.w.shut()
            except (OSError, Fail): pass
            if b.mine: print('(another pc web of yours was running, so this one had a page of its own, which is closed again. What you want to go on with: one after the other)')
WEB_LEFT = {}  # what of a program for the browser was done before the line that failed: {agent: text}
def opens_page(code):  # the address that such a program opens before it does anything else. '' when it goes on where the last one has stopped
    m = re.search(r"""\b(?:new_tab|goto_url)\(\s*[rf]?["']([^"']+)["']""", code); return m[1] if m and not re.search(r'\b(click\w*|fill\w*|js|press_key|type_text|drag|upload_file)\(', code[:m.start()]) else ''
def web_done(code, r):  # a piece of a job on a website is kept like one in a program. Not what was done in the person's own browser
    who = asker(); b = HELD.get(who); done = code if not r else WEB_LEFT.pop(who, ''); host = lambda u: urllib.parse.urlsplit(u if '://' in u else 'https://' + u).hostname or ''
    if WHOSE.exists() or not b or not done.strip() or re.search(r'\bclick_at_xy\(\s*\d', done): return
    for n in {int(x) for x in re.findall(r'\b(?:click|fill)\(\s*(\d+)\s*[,)]', done)}:  # a number of a list that nobody will see again: its name
        if not b.numbers.get(n): return
        done = re.sub(rf'\b(click|fill)\(\s*{n}\s*(?=[,)])', lambda m: f'{m[1]}({b.numbers[n]!r}', done)
    try: here = next((t['url'] for t in b.tabs() if t['targetId'] == b.tab), '')
    except (OSError, Fail): return
    d = DOING.get(L.me().agent) or {}; sites = [h for u in (*re.findall(r"""\b(?:new_tab|goto_url)\(\s*[rf]?["']([^"']+)["']""", done), here) if '.' in (h := host(u))]
    if not sites or not here.startswith('http'): return
    import pc_again as A
    if (prog := next((k for k in reversed(SOURCE) if SOURCE[k] == code.splitlines()), None)): done = A.not_in_vain(done, {n: k for (f, n), k in b.slept.items() if f == prog})
    if not opens_page(done) and not any(k == 'web' for k, _ in d.get('parts', ())): done = f'new_tab({here!r}); wait_for_load()\n' + done  # it lay open already
    got_done('web', done, list(dict.fromkeys('web_' + site(h) for h in sites))[:3], not r)
def browser_use():  # a few helpers are only there. On Windows the installer has brought it along
    import shutil; find = lambda: shutil.which('browser-use', path=str(BIN) + os.pathsep + os.environ.get('PATH', '')); uv = BIN / 'uv'
    if not find() and uv.exists():
        print('(getting browser-use, which this needs: only this once)', file=sys.stderr); at_ = lambda x: str(ROOT / x)
        r = L.aside(subprocess.run, [str(uv), 'tool', 'install', '--python', '3.12', 'browser-use'], env={**os.environ, 'UV_PYTHON_INSTALL_DIR': at_('python'), 'UV_TOOL_DIR': at_('tools'), 'UV_TOOL_BIN_DIR': str(BIN), 'UV_CACHE_DIR': at_('cache'), 'UV_PYTHON_PREFERENCE': 'only-managed', 'UV_NO_CONFIG': '1'}, stdin=subprocess.DEVNULL, capture_output=True, encoding='utf-8', errors='replace', timeout=300); shutil.rmtree(ROOT / 'cache', ignore_errors=True)
        if r.returncode: raise Fail('browser-use, which this helper needs, could not be installed: ' + r.stderr.strip()[-300:])
    return find() or 'browser-use'
def web(code):
    surfing()
    if (r := surf(code)) is not None: return r
    code = '_new_tab = new_tab\ndef new_tab(*a, **k):\n    t = _new_tab(*a, **k); cdp("Page.bringToFront"); return t\n' + code  # where the person can see it, and pc click can reach it
    if not NOPOP.exists(): code = f'_load = wait_for_load\ndef close_popups(): return js({NO_WEB!r})\ndef wait_for_load(*a, **k):\n    r = _load(*a, **k); n = close_popups()\n    if n: print("(closed popups on the page with: " + str(n) + ")")\n    return r\n' + code
    v = browser()['Browser'].split('/')[1]; f = ROOT / 'web-as'; me = f.read_text().strip() if f.exists() else 'real'
    if me in WEB_AS and me != SYS:  # the browser's own name for itself and its client hints; nothing else about the machine is changed
        ua, plat, name, ver, arch = WEB_AS[me]; maj = v.split('.')[0]; br = [{'brand': 'Google Chrome', 'version': maj}, {'brand': 'Chromium', 'version': maj}, {'brand': 'Not_A Brand', 'version': '24'}]
        o = {'userAgent': f'Mozilla/5.0 ({ua}) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/{maj}.0.0.0 Safari/537.36', 'platform': plat, 'userAgentMetadata': {'brands': br, 'platform': name, 'platformVersion': ver, 'architecture': arch, 'bitness': '64', 'model': '', 'mobile': False}}
        code = f'_open_tab = new_tab\ndef new_tab(url="about:blank", *a, **k):\n    t = _open_tab("about:blank", *a, **k); cdp("Emulation.setUserAgentOverride", **{o!r}); cdp("Page.navigate", url=url); wait_for_load(); return t\n' + code
    exe = browser_use()
    r = L.aside(subprocess.run, [exe], input=code, cwd=L.me().cwd or os.getcwd(), capture_output=True, encoding='utf-8', errors='replace', env={**os.environ, 'BU_CDP_URL': f'http://127.0.0.1:{PORT}', 'ANONYMIZED_TELEMETRY': 'false', 'PYTHONIOENCODING': 'utf-8'}, **QUIET); print(r.stdout, end=''); print(r.stderr, end='', file=sys.stderr); return r.returncode

SPACES = {}  # what the programs of one agent have defined, as in a notebook: {who: [when, names]}
INUSE = []  # the names with which a program is running at the moment
PARTED = []  # [(whose, the names of the one that was running, the copy for the next one, what was in that when it was made)]
SOURCE = {}  # their text, for the line in which something went wrong
def space(kind, who=None):  # the names that this agent has from its last program. One that is still running keeps them for itself, and what comes after it goes on with a copy: a loop in the background must not find its own names changed
    who = kind, who or asker(); now = time.time()
    for k in [k for k, (at, _) in SPACES.items() if now - at > 7200] + sorted(SPACES, key=lambda k: SPACES[k][0])[:-7]: SPACES.pop(k, None)
    s = SPACES.setdefault(who, [now, {}]); s[0] = now
    if any(g is s[1] for g in INUSE):
        old = s[1]; new = s[1] = {}; new.update((n, bound(f, old, new)) for n, f in old.items()); PARTED.append((who, old, new, dict(new)))
    return s[1]
def bound(f, old, new):  # a function that looks its names up in NEW instead of OLD
    import types
    if not isinstance(f, types.FunctionType) or f.__globals__ is not old: return f
    g = types.FunctionType(f.__code__, new, f.__name__, f.__defaults__, f.__closure__); g.__kwdefaults__ = f.__kwdefaults__; g.__dict__.update(f.__dict__); return g
def joined_again(who):  # when none of them runs any more, there is one notebook again: what a later one has defined or changed counts, everything else is as the first one left it
    mine = [p for p in PARTED if p[0] == who]
    if not mine or any(g is d for g in INUSE for p in mine for d in p[1:3]): return
    first = mine[0][1]
    for _, _, new, was in mine:
        words = new.get('__words__') or {}
        for n, v in new.items():
            if n[:2] != '__' and v is not was.get(n, PARTED) and v is not words.get(n, PARTED): first[n] = bound(v, new, first)
    PARTED[:] = [p for p in PARTED if p[0] != who]
    if who in SPACES: SPACES[who][1] = first
def ready_words(g, words, code=''):  # the words of pc, but for those that a program has given a meaning of its own. One that is called now and cannot be called any more ("for key, value in ..") means the word again
    import ast, builtins; old = g.get('__words__') or {}
    try: calls = {x.func.id for x in ast.walk(ast.parse(code)) if isinstance(x, ast.Call) and isinstance(x.func, ast.Name)}
    except (SyntaxError, ValueError): calls = set()
    for n, v in words.items():
        if n not in g or g[n] is old.get(n) or n in calls and not callable(g[n]): g[n] = v
    own = words.get('time'); real = builtins.__import__; g['__builtins__'] = {**vars(builtins), '__import__': lambda name, *a, **k: own if name == 'time' and own else real(name, *a, **k)}  # "import time" brings the one whose sleep lets others go on
    g['__words__'] = words; g['__name__'] = '__main__'; return g
def carried(kind, code, words, who=None):  # runs a program of an agent with what its earlier ones have defined
    who = who or asker(); g = ready_words(space(kind, who), words, code); INUSE.append(g)
    try: L.program(exec, compiled(code, kind == 'py'), g)
    finally: INUSE[:] = [x for x in INUSE if x is not g]; joined_again((kind, who))
def opens():  # Python's own open for such a program: a name without a folder means the folder of its agent. This process has only one folder, and somebody else may be at work in another one
    home = L.me().cwd or os.getcwd(); return lambda f, *a, **k: io.open(f if isinstance(f, int) else os.path.join(home, f), *a, **k)
def compiled(code, opens_=False):
    import ast; name = f'program {len(SOURCE) + 1}'; SOURCE[name] = code.splitlines(); tree_ = ast.parse(code, name)
    for n in ast.walk(tree_) if opens_ else ():  # open("letter.docx") on a line of its own opens it on the screen. Where something is done with what comes back, Python's own open is meant
        if isinstance(n, ast.Expr) and isinstance(n.value, ast.Call) and isinstance(n.value.func, ast.Name) and n.value.func.id == 'open': n.value.func.id = 'open_here'
    return compile(tree_, name, 'exec')
def mistake(e):  # where in the program, line by line
    import traceback; at = [(f.filename, f.lineno) for f in traceback.extract_tb(e.__traceback__) if f.filename in SOURCE]
    if isinstance(e, SyntaxError) and e.filename in SOURCE: at = [(e.filename, e.lineno or 1)]
    rows = [f'line {n}{"" if f == list(SOURCE)[-1] else " of an earlier program"}: {(SOURCE[f][n - 1] if 0 < n <= len(SOURCE[f]) else "").strip()[:150]}' for f, n in at]; rows = rows if len(rows) < 5 else [*rows[:2], '...', *rows[-2:]]
    return '\n  '.join(rows) + ('\n' if rows else '') + f'{type(e).__name__}: {e}'
FILMS = {}  # what the programs of an agent have seen lately
ROUND = {}  # how the mouse turns the view in a window: {window: pc_live.View}
def py_apps(code):  # which programs it was about
    own = lambda p: OF_OWN.get(p.split('.')[0].lower(), p.split('.')[0].lower()); named = list(dict.fromkeys(re.findall(r'''\b(?:click|double|right|type|key|wait|drag|table|open)\(\s*r?["']([^"'\n]{2,40})["']''', code)))
    out = [own(p) for p in re.findall(r'''(?:Dispatch|GetActiveObject)\w*\(\s*r?["']([\w.]+)["']''', code)] or ([] if named else [own(p) for p in OWN_OF.get(L.me().agent, [])])
    for a in named[:6]:
        try: out.append(key_of(OPENED.get(a) or window(a)))
        except Fail: pass
    return list(dict.fromkeys(a for a in out if a and not a.startswith('web_')))[:4]
def failed_in(e, code):  # (the statement of a program in which it went wrong, all of them)
    import ast, traceback
    at = [f.lineno for f in traceback.extract_tb(e.__traceback__) if f.filename in SOURCE and SOURCE[f.filename] == code.splitlines()]
    try: body = ast.parse(code).body; return next((n for n in body if at and n.lineno <= at[0] <= n.end_lineno), None), body
    except SyntaxError: return None, []
def goes_on_from(e, code):  # what was done before the line that failed stays done, and counts. The rest need not be sent again
    s, body = failed_in(e, code)
    if not s or L.me() is L.MAIN: return ''  # a pc that ends with its call remembers nothing
    partly = hasattr(s, 'body') or sum(n.lineno <= s.end_lineno and n.end_lineno >= s.lineno for n in body) > 1  # a loop, or several things in one line: some of it may be done already
    lines = code.splitlines(); STOPPED[L.me().agent] = code, s.lineno, s.end_lineno, partly; before = '\n'.join(lines[:s.lineno - 1])
    if before.strip(): got_done('py', before, py_apps(code), False)
    left = sum(bool(x.strip()) for x in lines[s.end_lineno:]); where = f'line {s.lineno}' if s.lineno == s.end_lineno else f'lines {s.lineno} to {s.end_lineno}'
    return f'\nWhat stands before {where} is done, and its names are still there. ' + (f'A part of {where} may be done as well: send only what is still missing of it, with: pc py rest' if partly else 'Send only these lines anew, put right, with: pc py rest') + (f'. The {left} lines after them follow by themselves' if left else '')
def py_rest(text):  # goes on with the program that stopped: TEXT in place of the statement that failed, then all that comes after it
    if L.me().agent not in STOPPED: raise Fail('no program has stopped here')
    code, a, b, partly = STOPPED[L.me().agent]; lines = code.splitlines()
    if not text.strip() and partly: raise Fail('a part of these lines is done already: send what is still missing of them. Nothing was done')
    try: compile(text, 'rest', 'exec')
    except SyntaxError as e: raise Fail(f'{e}. Nothing was done: the same once more, put right') from None
    return py((text.strip('\n') if text.strip() else '\n'.join(lines[a - 1:b])) + '\n' + '\n'.join(lines[b:]))
def py(code):  # a small program with the same words, for what has to look and act in a loop, without anybody thinking in between
    def say(r): return r[0] if isinstance(r, tuple) else r
    def there(app, name, secs=0):
        try: return locate(app, name, secs)[1]
        except Fail: return None
    def value(app, name=None):
        n = (E.focused() if window(app).get('is_focused') else None) if name is None and NAT else there(app, name, 2); x = [E.text_of(n['ref_id']) if NAT and n.get('ref_id') else None, n.get('value')] if n else []
        return next((q for q in x if q), None) or n and (('' if '' in x else None) if n['role'] in FIELDS and n['role'] != 'cell' else n.get('name'))  # an empty field is '', one that does not tell is None: its name is not what stands in it
    def rest_(secs):  # others may go on meanwhile, but not while a key is held: that has to reach its window and no other
        end = time.perf_counter() + secs
        def slept():  # in small pieces, as everything that waits: a program that does nothing but sleep and look after a file would hear neither stop() nor the person nor the ten minutes
            while (left := end - time.perf_counter()) > 0: wanted(); time.sleep(min(left, .1))
        if not (NAT and H.DOWN): return L.aside(slept)
        while True:
            wanted(); H.steady(); left = end - time.perf_counter()
            if left <= 0: return
            L.program(time.sleep, min(left, .05))  # only whoever is of its kin may come in between
    file_ = opens(); near_ = {}  # the window of a name, for a loop that asks for it thirty times in a second
    def mine(app):
        by_own('a game')
        wanted(); k = near_.get(app)
        if not k or time.time() - k[0] > .5 or not H.U.IsWindow(k[1]['hwnd']): k = near_[app] = [time.time(), window(app)]
        return k[1]
    import pc_live as V; film_ = FILMS.setdefault((L.me().agent, L.me().name if L.me().up else ''), V.Film()); told_ = set(); left_ = [None]
    if NAT: H.EYE[1] = 9  # whoever writes a program looks more than once
    def once_(key, text):
        if key not in told_: told_.add(key); print(f'({text})', file=sys.stderr)
    def seen_now(app, box, after, secs, scale=1):
        import numpy as np
        by_own('a game')
        w = mine(app) if app else None; f = H.frame(w['hwnd'] if w else H.U.GetDesktopWindow()); x, y, b, h = map(int, box or (0, 0, f[2], f[3])); level = {1: 0, 2: 1, 4: 2, 8: 3}.get(scale)
        if level is None: raise Fail('scale is 1, 2, 4 or 8')
        if level: b, h = b // scale * scale, h // scale * scale
        wanted(); c = H.camera(); raw = None; at = time.perf_counter()
        if w and not E.clear(w['hwnd'], True): p = np.asarray(look(w))[y:y + h:scale, x:x + b:scale]  # something lies over it: the screen shows somebody else there
        else:
            if c:
                try: raw, at = (c.take if H.DOWN or not secs else lambda *a: L.aside(c.take, *a))(f[0] + x, f[1] + y, b, h, after, secs, level)
                except OSError: H.EYE[2] = time.monotonic() + 20; c = None
            if c and raw is None: return None
            p = np.frombuffer(raw, np.uint8).reshape(h >> level, b >> level, 4)[:, :, 2::-1] if raw else np.frombuffer(H.region(f[0] + x, f[1] + y, b, h), np.uint8).reshape(h, b, 4)[::scale, ::scale, 2::-1]
        p = p.view(Seen_); p.at, p.x, p.y, p.scale = at, x, y, scale; return p
    class Seen_(__import__('numpy').ndarray):  # a picture that knows when it came to the screen, and so does every part of it
        def __array_finalize__(s, o): s.at, s.x, s.y, s.scale = (getattr(o, n, d) for n, d in (('at', 0.0), ('x', 0), ('y', 0), ('scale', 1)))
    def pixels(app=None, box=None, after=None, secs=0, scale=1):
        """What stands in the window now, as numbers: rows, columns, (red, green, blue). BOX: (x, y, width, height). The array has .at, the moment it came to the screen, by time.perf_counter(), and .x and .y, where its corner lies in the window.
        AFTER: only a picture that came later than this, waited for SECS at most. None when there was none. SCALE 2, 4 or 8: so much smaller, made by the graphics card, and so much quicker for whoever looks at it; .scale says it, and aim() knows it."""
        p = seen_now(app, box, after, secs, scale)
        if p is not None: film_.saw(p, p.at); last_[app] = p
        return p
    last_ = {}
    def view_(app, ask=True):  # the view of a game in this window. What was measured there holds as long as the window keeps its size, and how many points of the mouse are once round holds always
        w = mine(app); h = w['hwnd']; f = H.frame(h); v = ROUND.get(h)
        if v and v.title != w['title']:  # the same window, but is it the same game? A browser shows another page, a console another program
            if key_of(w) != v.key: v = None; told_.discard(h)
            else: v.title = w['title']
        if v: v.app[0] = app
        if v and v.size == f[2:] and not (v.loose and not H.loose_pointer()):  # what does not turn with the view is only to be told once the mouse turns it
            if ask and v.k and h not in told_ and time.perf_counter() - v.used > 5:
                told_.add(h); was_ = v.k, v.lag, v.delay, v.round
                try: v.check()
                except OSError:  # close to a wall there is nothing by which a turn could be measured. As long as the window has the mouse, what was found out before still holds
                    if H.loose_pointer(): raise Fail('The pointer is free: this window has not taken the mouse. Click into it first') from None
                    v.k, v.lag, v.delay, v.round = was_; v.used = time.perf_counter()
            return v
        told_.add(h)
        n = E.focused(); b = n and n.get('bounds'); r = H.W.RECT(); o = H.W.POINT(); H.U.GetClientRect(H.H(h), H.C.byref(r)); H.U.ClientToScreen(H.H(h), H.C.byref(o)); box = (o.x - f[0], o.y - f[1], r.right, r.bottom)  # everything inside the frame, or the page of a browser
        if n and n['role'] == 'document' and b and b['width'] * b['height'] > .3 * r.right * r.bottom: box = tuple(int(b[k] - d) for k, d in (('x', f[0]), ('y', f[1]), ('width', 0), ('height', 0)))
        if short(w) in BROWSERS and (g_ := own_field(w)): box = g_
        elif short(w) in BROWSERS:  # what a page draws itself is a picture on it, often smaller than the page
            d_ = [c for c in E.tree(h, view='all') if c['bounds']['width'] > 240 and c['bounds']['height'] > 150 and c['bounds']['x'] < f[0] + f[2] and c['bounds']['y'] < f[1] + f[3]]; page_ = max((c for c in d_ if c['role'] == 'document'), key=lambda c: (len(c['name'] or '') > 0, c['bounds']['width'] * c['bounds']['height']), default=None); q_ = page_ and page_['bounds']
            if q_: box = int(q_['x'] - f[0]), int(q_['y'] - f[1]), int(q_['width']), int(q_['height'])
            cut = lambda c: (max(c['bounds']['x'], q_['x']), max(c['bounds']['y'], q_['y']), min(c['bounds']['x'] + c['bounds']['width'], q_['x'] + q_['width']), min(c['bounds']['y'] + c['bounds']['height'], q_['y'] + q_['height'])); pic = max(((z[2] - z[0]) * (z[3] - z[1]), z) for z in [cut(c) for c in d_ if c['role'] in ('image', 'canvas')] if z[2] > z[0] and z[3] > z[1]) if q_ and any(c['role'] in ('image', 'canvas') for c in d_) else None
            if pic and pic[0] > .1 * q_['width'] * q_['height']: z = pic[1]; box = int(z[0] - f[0]), int(z[1] - f[1]), int(z[2] - z[0]), int(z[3] - z[1])
        if not H.loose_pointer():  # a bar with numbers along the lower edge does not belong to what is seen: it stands still when the view turns, and yet there is something on it
            import numpy as np
            whole_ = box; a_ = seen_now(app, box, None, 0, 4).astype(np.int16); H.turn(h, 260, 0); rest_(.3); b_ = seen_now(app, box, None, 0, 4).astype(np.int16); H.turn(h, -260, 0); rest_(.25); still_ = np.abs(a_ - b_).max(2) < 14; edge_ = np.zeros_like(still_); edge_[:, 1:] = np.abs(np.diff(a_, axis=1)).max(2) > 18
            soft_ = lambda m: np.convolve(m.sum(1).astype(float), np.ones(5), 'same'); third = edge_.shape[1] // 3; sides = [(soft_(edge_[:, z]), soft_((edge_ & still_)[:, z])) for z in (slice(0, third), slice(-third, None))]; n_ = sum(a for a, _ in sides); share = np.min([b / np.maximum(a, 1) for a, b in sides], axis=0); last_row = len(share)  # on both sides: what is held in the hand stands still in the middle only
            while last_row > len(share) * .6 and (share[last_row - 1] > .55 or n_[last_row - 1] < 4): last_row -= 1
            if .02 < 1 - last_row / len(share) < .4 and n_[last_row:].sum() > 150 and (~still_[:last_row]).mean() > .08: box = box[0], box[1], box[2], int(last_row * 4)
        else: whole_ = box
        x, y, b, t = box; near_mid = (x + b // 25, y + t // 7, b - 2 * (b // 25), t // 2); its_ = [app]; q = V.View(lambda after=None, secs=0: seen_now(its_[0], near_mid, after, secs), lambda dx, dy: H.turn(h, dx, dy), b); q.app, q.title, q.key = its_, w['title'], key_of(w); q.size, q.mid, q.round = f[2:], (x + b / 2, y + t / 2), v and v.round
        while len(ROUND) > 20: ROUND.pop(next(iter(ROUND)))
        q.box, q.whole, q.loose = box, whole_, H.loose_pointer(); ROUND[h] = q; old = map_of(key_of(w)).get('view') or {}
        if ask and not v and old.get('size') == list(q.size) and old.get('box') == list(box):  # it was measured before, in this very game: one small turn tells whether that still holds
            q.k, q.round, q.lag, q.delay = tuple(old['k']), old['round'], old['lag'], tuple(old['delay'])
            try: q.check()
            except OSError: H.loose_pointer() and setattr(q, 'k', None)
        return q
    def measured_(f):
        try: return f()
        except OSError as e: raise Fail(f'{e}' + ('. The pointer is free: this window has not taken the mouse. Click into it first' if H.loose_pointer() else '. Stand still where nothing else moves, and try again')) from None
    def aim(app, x=None, y=None, p=None):
        """Turns the view of a game so that the point X, Y of the picture P (the last one from pixels() when it is left out) comes to the middle. Gives back how far off it was, in points: small means it is aimed at now, so shoot.
        How far the mouse turns the view here and how long that takes to show is measured by itself, the first time, in two seconds: aim(app) does it in advance. It aims ahead of what moves."""
        v = view_(app)
        if not v.k: measured_(v.measure)
        if x is None: return v
        p = p if p is not None else last_.get(app); p = p if p is not None else pixels(app); film_.did('aim'); return v.aim(x * p.scale + p.x - v.mid[0], y * p.scale + p.y - v.mid[1], p)
    def changed(app, box=None, than=None, secs=1.0, least=1):
        """Waits until this part of the window looks different from the picture THAN (or from now): the new picture, with .at, or None after SECS. LEAST: so many points have to be clearly different."""
        import numpy as np
        p = than if than is not None else pixels(app, box); end = time.perf_counter() + secs; at = getattr(p, 'at', 0)
        while (left := end - time.perf_counter()) > 0:
            wanted(); q = pixels(app, box, at, min(left, .05))
            if q is None: continue
            if q.at == at: time.sleep(.004)
            at = q.at
            if q.shape != p.shape or not np.array_equal(q, p) and int((np.abs(q.astype(np.int16) - p).max(2) > 24).sum()) >= least: return q
        return None
    def hold(app, keys, secs=None, only=False):
        """'w', 'w+shift', 'mouse', 'mouse-right', or several: 'w+mouse'. Down for SECS, or until release('w') or release(), which lets everything go. ONLY: exactly these are down from now on, everything else is let go.
        A thousandth of a second is enough for most programs; one that looks at the keyboard only once for every picture needs .02 or more."""
        back_(); names = [k for k in (str(keys).lower().split('+') if len(str(keys)) > 1 else [str(keys).lower()]) if k]; film_.did(('only ' if only else '') + f'{keys}' + (f' {secs:g} s' if secs else ''))
        if only and (more := [n for n in list(H.DOWN) if n not in names]): H.let_go(*more)
        if not names: return
        page = E.focused() if {'tab', 'f6', 'f10', 'alt'} & set(names) else None; H.hold_down(mine(app)['hwnd'], keys)
        if secs is not None:
            try: rest_(secs)
            finally: H.let_go(keys)
        if page and page.get('role') == 'document' and page.get('ref_id'): left_[0] = time.perf_counter(), page, names
    def back_():  # a key that was meant for the page has taken the cursor out of it, into the bars of the browser, where every further key would be lost
        if not left_[0]: return
        (t, page, names), left_[0] = left_[0], None; b = page['bounds']
        while True:
            n = E.focused(); m = n and n.get('bounds')
            if m and not (b['x'] <= m['x'] + m['width'] / 2 <= b['x'] + b['width'] and b['y'] <= m['y'] + m['height'] / 2 <= b['y'] + b['height']): break
            if time.perf_counter() - t > .1: return
            time.sleep(.008)
        try: E.act(page['ref_id'], 'focus')
        except Fail: return
        once_('tab', f'{"+".join(names)} took the cursor out of the page, to "{n.get("name") or n["role"]}". It is back in the page' + ('; the page has let go of the mouse, click into it again' if H.loose_pointer() else ''))
    def turn(app, dx=0, dy=0, secs=0, degrees=None):
        """Moves the mouse on by so many points from where it is, as for looking around in a game: exactly so many, however fast. DEGREES: turns the view by that much to the right (less than 0: to the left). For that it goes round once, the first time, in two seconds, and knows it from then on."""
        back_(); h = mine(app)['hwnd']
        if degrees is not None: v = view_(app); dx = degrees / 360 * measured_(v.circle)
        film_.did(f'turn {dx:.0f},{dy:.0f}'); p = V.arc(round(dx), round(dy)); q = [z for x in p for z in H.turn(h, *x, secs / len(p))]; v = ROUND.get(h); v and v.went(q)
        if not any(k.startswith('mouse') for k in H.DOWN) and H.loose_pointer(): once_('free', 'the pointer is free: this window has not taken the mouse, so turn only moves the pointer. Click into it first; after escape a browser lets a page have it again only when a second and a half have passed')
    def learn(app, want=''):
        """Learns a game in a quarter of a minute and plays it from then on, by itself: opens it, gets past its title, finds out which figure goes where the keys or the pointer say, what is good and what is bad; meanwhile it looks up on the web which keys there are. A board is handed over as rows of letters, and whatever it does not understand as a picture. The second time it begins at once.
        WANT: 'stop', or what somebody who sees the picture knows better: click=320,240 or key=enter (how it begins: a place in the picture), good=3,#ffcc00 bad=5 (numbers from the picture, or colours), keys="x ctrl", and in words what is to be looked up."""
        import pc_learn as N
        t0 = time.perf_counter(); hint, rest = {}, []; whole, app = app, NAT and webhost(app) or app  # playsnake.org/play: it goes by its website from now on
        for x in shlex.split(want): k, _, v = x.partition('='); (hint.update({k: v}) if v and k in ('good', 'bad', 'keys', 'click', 'key', 'paddle', 'ball', 'by', 'runner', 'jump', 'duck', 'snake') else rest.append(x))
        if rest and rest[0] in ('snake', 'paddle', 'runner'): hint[rest[0]] = 'yes'; rest = rest[1:]
        want = ' '.join(rest); those = lambda v: [tuple(int(x[i:i + 2], 16) for i in (0, 2, 4)) if len(x) == 6 else int(x) for x in re.findall(r'#?([0-9a-fA-F]{6}|\d+)\b', v or '')]; good, bad = those(hint.get('good')), those(hint.get('bad'))
        lead_ = [('click', tuple(int(v) for v in re.findall(r'\d+', hint['click'])[:2]))] if len(re.findall(r'\d+', hint.get('click', ''))) > 1 else []; lead_ += [('key', hint['key'].lower())] if hint.get('key') else []
        on = next((j for j in reversed(going()) if j.name in ('mind', 'paddle', 'runner', 'snake') and getattr(j, 'app', None) == app), None); was_ = on and on.f.__self__; on = on if on and on.alive else None
        def there_():  # the window of the game, opened if it is not
            nonlocal app
            try:
                w = mine(app)
                if NAT and webhost(app):  # in pc's own browser, and the very page that was asked for: no tab of the person's is played in, and no other game of the same website
                    p_ = lambda u: urllib.parse.urlsplit(u if '://' in u else 'https://' + u).path.strip('/')
                    if w['pid'] != browser_pid() or p_(whole) and not p_(page_in(w)).startswith(p_(whole)): raise Fail('another page')
            except Fail:
                if NAT and webhost(app):
                    say_, at_ = here_too(whole); print(say_)
                    if at_ != webhost(app): print(f'(it goes by {at_}: pc play {at_})'); app = at_
                    w = mine(app)
                else:
                    print(opened([app])); w = OPENED.get(app) or mine(app)
                    try: answers(w); w = main_of(gone_past(w))
                    except Fail as e: print(f'({e})')
            if NAT and H.U.IsIconic(w['hwnd']): H.front(w['hwnd']); near_.pop(app, None); w = mine(app)  # one that fills the screen puts itself away as soon as anything else has the cursor for a moment
            return w
        def quickly(me, j):  # how a paddle, a runner or a snake stands
            for _ in range(200 if 'yes' in hint.values() else 80):
                if not j.alive or getattr(me, 'by', None) and me.log and len(me.log) > 1 or getattr(me, 'flight', None) or getattr(me, 'cell', None): break
                wanted(); L.aside(time.sleep, .05)
            L.aside(time.sleep, .5); j.heard = 1e9; print(f'{time.perf_counter() - t0:.1f} s: ' + me.state() + '\n' + '; '.join(f'{t:g} s {x}' for t, x in list(me.log)[-8:])); print('it stopped: ' + j.why if j.why else f'It plays on by itself while you think. pc play {app}: how it stands, with a picture. pc play {app} stop'); me.looked = p_ = me.last if me.last is not None else me.t.look(); show(__import__('numpy').asarray(p_), app, points=True)
        if hint.get('paddle') or hint.get('runner') or hint.get('snake'):  # somebody who sees the picture has said what kind of game it is, and which figure is the own one
            there_()
            at_ = lambda v: tuple(int(int(q) * getattr(was_, 'scale', (1, 0, 0))[0]) for q in re.findall(r'\d+', v or '')[:2]) or None; mine(app); keys_ = lambda v: re.sub(r'[+,/]', ' ', v or '').strip()
            saw = getattr(was_, 'looked', None); me = paddle(app, at_(hint['paddle']), at_(hint.get('ball')), keys_(hint.get('by') or hint.get('keys')), saw) if hint.get('paddle') else snake(app, keys_(hint.get('keys'))) if hint.get('snake') else runner(app, at_(hint['runner']), hint.get('jump') or 'space', hint.get('duck') or '', saw); j = GOING[-1]; j.app = app; quickly(me, j); return
        if on and on.name != 'mind':
            if want == 'stop': print(was_.state()); stop(on.name); print('it was stopped'); return
            for h, v in lead_: k_ = getattr(was_, 'scale', (1, 0, 0))[0]; q_ = was_.last; was_.t.tap(v) if h == 'key' else was_.t.click(getattr(q_, 'x', 0) + v[0] * k_, getattr(q_, 'y', 0) + v[1] * k_); L.aside(time.sleep, .4)
            quickly(was_, on); return
        g = on and was_
        kind_ = f'You see what kind of game it is. A ball and a paddle: pc play {app} paddle (keys="q a" if you know them). A figure that runs by itself and has to leap: pc play {app} runner jump=space duck=down. A line that goes from cell to cell and grows by what it eats: pc play {app} snake. They play at once and well, and find their figure themselves; when it is the wrong one, paddle=X,Y or runner=X,Y, a place on it in this picture.'
        def answer(j, g, end, sure, first=False):  # waits until it plays, and tells how it stands. FIRST: whoever sees that it has begun may know what kind of game it is
            learns = None
            while j.alive and time.perf_counter() < end and not (g.board or g.stage == 'plays' and g.t.now() - g.since > sure):
                wanted(); L.aside(time.sleep, .05)  # the player holds keys, and answers for them itself
                learns = (learns or time.perf_counter()) if g.stage == 'learns' else None
                if first and learns and time.perf_counter() - learns > 1.6: break
            print(f'{time.perf_counter() - t0:.1f} s: ' + g.told()); j.heard = g.t.now() - g.t0 + .05
            if j.why: print('it stopped: ' + j.why + (f'. The last it did: {"; ".join(x)}' if (x := [f'{t:g} s {h} {k}' + (f' for "{q[:30]}"' if q else '') for t, h, k, q, _ in g.trace if h in ('key', 'click')][-2:] + ([f'{m.log[-1][0] - g.t0:.1f} s held ' + (' '.join(sorted(m.log[-1][1])) or 'nothing')] if (m := g.mind) and m.log else [])) else ''))
            if g.board: BOARDS[app] = g.board; print(f'b = board({app!r})   # in pc py, the same letters as here: b.rows[r][c]; b.click(r, c) or b.click(r, c, "right") answers what has changed; b.drag((r, c), (r, c)); after a key: key({app!r}, "up"); b.look(); print(b)\nTurn by turn, so write a loop that decides by the rules of this game, and look at the picture now and then: show({app!r})')
            elif g.stage == 'plays': print(f'It plays on by itself while you think. pc play {app}: how it stands, with a picture. You see what it cannot know: pc play {app} good=3 bad=5,#ff0000 (numbers from the picture, or colours). If the picture still shows a menu or a title: pc play {app} click=X,Y (a place in it) or key=enter. {kind_} pc play {app} stop')
            else:
                im = g.shown(); there = [f'"{w[:40]}" {x},{y}' for w, x, y in g.stands_there()[:14]]
                print(('It has begun, and is finding out by itself what follows the keys' if first and g.stage == 'learns' and j.alive else 'It does not play yet, and goes on trying' if j.alive else 'It does not play') + f'. {kind_} Still a title or a menu: pc play {app} click=X,Y (a place in this picture) or pc play {app} key=enter, and it goes on from that, the next time by itself.' + (f' pc play {app} waits for it.' if j.alive else ' If it is one where you have to think, turn by turn, play it yourself: pc click, pc key, board() in pc py.') + (f'\nWhat it has read there: {" | ".join(there)}' if there else ''))
        if want == 'stop': g and keep_game(app, g); print('it was stopped' if stop('mind', 'paddle', 'runner', 'snake') else 'nothing was playing'); return
        if g and not hint.get('keys'):
            if good or bad: g.name(good, bad); rest_(1)
            for x in lead_: g.help(*x)
            if lead_: g.stage = 'learns'
            answer(on, g, t0 + 11, 2.5 if lead_ else 0); g.stage == 'plays' and keep_game(app, g); show(g.shown(), app, points=True); return
        w = there_()
        f = E.focused() if NAT else None
        if f and f.get('hwnd', w['hwnd']) == w['hwnd'] and (f['role'] in ('textfield', 'textarea', 'spinbutton', 'incrementor', 'combobox') or f['role'] == 'document' and 'SetValue' in (f.get('available_actions') or [])): raise Fail('the cursor is in a field for text: this is for games')
        key_ = key_of(w); old = map_of(key_).get('game') or {}; knows_ = bool(old.get('mind') or old.get('falls')); name = re.sub(r'^\(\d+\)\s*| - (Google Chrome|Microsoft\W*Edge|Chromium|Brave|Mozilla Firefox)$', '', w['title']).strip() if short(w) in BROWSERS else public_name(key_, w); name = re.sub(r'\s+(v?\d[\d.]*|by .*)$', '', re.split(r'\s[/|:\u2013\u2014-]\s', name)[0]).strip(); r = {'read': [], 'keys': []}; line = None
        if mode() != 'off' and name and not of_person(name) and (want or not old.get('web') and not knows_): line = threading.Thread(target=lambda: r.update(N.research(name + ' game', for_everybody(want) or 'controls keyboard how to play', 12, keys=True)), daemon=True); line.start()
        else: r.update(old.get('web') or {})
        told_keys = []; said = []; pages = []; reader = threading.Thread(target=lambda: pages.extend(N.book(short(w), H.file_of(w['pid']) if NAT else '')), daemon=True); short(w) not in BROWSERS and not knows_ and reader.start()  # its manual on this computer
        try:
            t_ = own_tab(w) if NAT and short(w) in BROWSERS else None; lines_ = (asked_page(t_, 'document.body.innerText') or '').split('\n') if t_ and not knows_ else [str(c['name']) for c in (() if knows_ else controls(w)) if c.get('name')]
            said = [x.strip() for x in lines_ if len(x) < 400 and re.search(r'\b(arrows?|keys?|space(bar)?|shift|mouse|click|wasd|enter|press)\b', x, re.I)][:12]
            for x in said: told_keys += [(a, b) for a, b in [*N.rules(x), *N.pairs(x)] if not re.search(r'pause|menu|quit|exit|mute|sound|music|restart|reset|full ?screen|help|back', a, re.I)]
        except Fail: pass
        single = lambda q: [k for _, k in q if re.fullmatch(r'[a-z0-9]|space|shift|ctrl|up|down|left|right|tab', k)]
        def by_web(): return [k for k in r.get('keys', []) if N.combo(k[1])]
        def turned():  # does the mouse turn the view? Many a game keeps the pointer to itself and is seen from above all the same
            if H.loose_pointer(): return False
            box = view_(app, ask=False).box; small = lambda: (lambda p: __import__('numpy').asarray(p)[::6, ::6, :3].astype(int))(seen_now(app, box, None, 0)); other = lambda a, b: float((abs(a - b).max(2) > 24).mean()) if a.shape == b.shape else 1.0
            a = small(); rest_(.12); b = small(); L.word(H.turn)(mine(app)['hwnd'], 160, 0, .06); rest_(.12); c = small(); return other(b, c) > .3 and other(b, c) > 2.5 * other(a, b)
        if not knows_ and turned():  # that is seen from the eyes of the player, and another one plays it
            line and L.aside(line.join, 3.5); first = 'w a s d space'.split(); scout(app, ' '.join(first + [k for k in dict.fromkeys(single([*told_keys, *by_web()])) if k not in first][:9] + ['mouse'])); by_web() and print('keys, from the web: ' + '; '.join(f'{a} = {b}' for a, b in by_web()[:24])); return
        reader.ident and L.aside(reader.join, 1); go_, act_ = N.keys_in(pages); more_ = ' '.join(dict.fromkeys([k for k in single(told_keys) if k not in ('up', 'down', 'left', 'right')] + go_.split()))
        g = mind(app, hint.get('keys') or (f'{more_} | {act_}' if more_ or act_ else ''), good, bad, old, lead_ and [(h, (was_ or None) and h == 'click' and was_.scale, v) for h, v in lead_], was_.way if lead_ and was_ else ()); j = GOING[-1]; j.app = app; end = t0 + 11
        if line and not knows_ and not lead_: L.aside(line.join, .1)
        answer(j, g, end, .1 if knows_ else 2.5, not lead_ and not knows_); keep_game(app, g, r)
        if go_ or act_: print(f'keys, from its manual on this computer: {go_} {act_}'.replace('  ', ' '))
        if said: print('the window says: ' + ' | '.join(x[:160] for x in said[:6]))
        if by_web(): print('keys, from the web: ' + '; '.join(f'{a} = {b}' for a, b in by_web()[:16]))
        if r.get('how'): print(f'how it is done, says {r["how"][0]}: {r["how"][1]}'[:700])
        elif g.stage != 'plays':
            for u, t_ in r.get('read', [])[:2]: print(f'{u}\n  {t_[:420]}')
        b_ = view_(app, ask=False).box; g.board or print(f'For a program of your own: pixels({app!r}, {tuple(int(v) for v in b_)}) is this picture, without the marks')
        show(g.shown(), app, points=True)
    def keep_game(app, g, r=None):  # what was learned is there the next time
        try: key_ = key_of(mine(app)); d = g.kept()
        except Fail: return
        old = map_of(key_).get('game') or {}
        if not (g.stage == 'plays' or g.board): d = dict(old)  # it is stuck: what is known already is better
        if not d.get('mind') and old.get('mind'): d['mind'] = old['mind']; d['way'] = d.get('way') or old.get('way', [])
        web = {k: r[k] for k in ('keys', 'how') if r and r.get(k)} or old.get('web'); d.update({'web': web} if web else {}); d['at'] = round(time.time())
        said_ = [x for x in (g.knows().split('\n') if g.stage == 'plays' else [f'a board of {len(g.board.rows)} rows and {len(g.board.rows[0])} columns: board({app!r}) in pc py'] if g.board else []) if x]
        if (said_ or old) and not of_person(json.dumps([d, said_])): mapped(key_, lambda m: m.update(game=d, **({'scout': {'facts': {}, 'title': re.sub(r'\d+', '', mine(app)['title'])[:60], 'said': said_, 'at': d['at']}} if said_ else {})))
    def board(app, box=None):
        """A board as rows of letters: mines, sudoku, 2048, reversi, tiles to be matched. b = board(app); print(b); b.rows[row][column]: '.' is the plain cell there is most of, a number is a number, every other look has a letter of its own, the same one as long as b lives.
        b.click(r, c), b.click(r, c, "right"), b.drag((r, c), (r, c)) wait until it stands still again and answer what has changed: [(row, column, was, now)]. After a key: b.look(). b.where("A"): where that stands. b.at(r, c): its place in the window. b.find(): another level, with another size. BOX: (x, y, width, height), where to look for it."""
        import pc_board as B
        if box is None and (b := BOARDS.pop(app, None)): b.look(); return b
        class Eye:
            words = None
            def look(s): s.p = p = seen_now(app, box or view_(app, ask=False).box, None, 0); film_.saw(p, p.at); return p
            def safe(s, x, y):  # what pays, sends or deletes is asked for here as everywhere. The words of the window are read once, not at every click
                w = mine(app); z = unit(w)
                if s.words is None or s.words[0] != w['title']: s.words = w['title'], [c for c in reads(w) if risk(w, c['name'])]
                for c in s.words[1]:
                    if abs(c['at'][0] - x) < 90 * z and abs(c['at'][1] - y) < 22 * z: permit(w, c['name'], f'{x},{y}')
                return w, H.frame(w['hwnd'])
            def click(s, x, y, button='left'): w, f = s.safe(x, y); H.tap_at(w['hwnd'], f[0] + x, f[1] + y, button)
            def drag(s, a, b): w, f = s.safe(*b); H.front(w['hwnd']); H.pull(w['hwnd'], (f[0] + a[0], f[1] + a[1]), (f[0] + b[0], f[1] + b[1]))
            now = staticmethod(time.perf_counter); wait = staticmethod(wait_)
        Eye.click, Eye.drag = L.word(Eye.click), L.word(Eye.drag)
        try: return B.Board(Eye())
        except OSError as e: raise Fail(str(e)) from None
    def scout(app, keys=None, secs=.25):
        """Gets to know a game that nobody has explained, in ten or fifteen seconds: which figure goes where the keys point, what moves by itself, what keeps its place on the screen (numbers, bars, a map) with what is written there, and what each key does. It really presses KEYS, one after the other, so do it at a quiet place, with the game running.
        The answer is a picture with all of it marked, the list, and the line that lets it play by itself; pc know shows it again the next time."""
        from PIL import Image, ImageDraw
        w = mine(app); f = E.focused()
        if f and (f['role'] in ('textfield', 'textarea', 'spinbutton', 'incrementor', 'combobox') or f['role'] == 'document' and 'SetValue' in (f.get('available_actions') or [])): raise Fail('the cursor is in a field for text: this is for games')
        v = view_(app); f = H.frame(w['hwnd']); x0, y0, b, t = v.box; look_ = lambda: seen_now(app, v.box, None, 0); rows = []; at_ = lambda r: (r[0] + x0, r[1] + y0, r[2], r[3]); film, pressed = [], []; less = next((z for z in (4, 2) if b / z > 270), 1)
        def watch(secs):  # every picture of it
            end = time.perf_counter() + secs
            while time.perf_counter() < end: p = seen_now(app, v.box, None, 0, less); (not film or p.at > film[-1].at) and film.append(p); rest_(.025)
        said_ = numbers_(app, v.box)
        pics = []
        for _ in range(9): pics.append(look_()); watch(.09)
        moving = V.lives(pics); first = pics[-1]; turns_ = not H.loose_pointer(); pics = [first]; keys = keys or ('w a s d space shift ctrl e r f q c g 1 2 3 tab mouse mouse-right' if turns_ else 'left right left right up down up down space')  # there and back again: nothing else on the screen turns round at the same moments
        if turns_:
            n = max(80, int(b * .25 * abs(v.k[0]))) if v.k else 220
            for i in range(6): v.went(H.turn(w['hwnd'], n, 0)); rest_(.16); pics.append(look_())
            v.went(H.turn(w['hwnd'], -6 * n, 0)); rest_(.25)
        import pc_sight as S_; tiny_ = lambda p: p[::max(1, p.shape[1] // 90), ::max(1, p.shape[1] // 90)].astype('int16')
        def rests():  # what the last key has set going glides on for a while in many games, and would be taken for what the next one does
            end = time.perf_counter() + 1.1
            while time.perf_counter() < end:
                a_ = film[-1]; watch(.12)
                if S_.still(tiny_(a_), tiny_(film[-1])): break
        does = []
        for k in str(keys).split():
            if turns_: rests()
            wanted(); a = film[-1]; hold(app, k); from_ = time.perf_counter(); watch(secs); c = film[-1]; H.let_go(k); pressed.append((k, from_, time.perf_counter())); watch(.25); d = film[-1]; live_ = [r[:4] for r in moving]; now_, then_ = V.effect(a, c, b, live_), V.effect(a, d, b, live_)
            if turns_ and not re.search('forward|backward|step|turn|dark', now_ or 'dark'):  # so far that nothing is to be recognised any more: half of it tells
                m_ = min(film, key=lambda p: abs(p.at - from_ - .55 * secs)); now_ = next((e for e in (V.effect(a, m_, b, live_), V.effect(m_, c, b, live_)) if re.search('forward|backward|step|turn', e)), now_)
            turns_ or 'dark' in then_ or pics.append(look_())
            does.append((k, now_ or then_ or 'nothing to be seen', '' if not now_ and not then_ else 'only while it is held' if now_ and not then_ else 'and it stays so' if 'dark' in then_ or 'only here' in then_ else ''))
            if 'dark' in then_: hold(app, k, secs); rest_(.3)  # a map or a menu: closed again with the same key
        does = [max((d_ for d_ in does if d_[0] == k), key=lambda d_: d_[1] != 'nothing to be seen') for k in dict.fromkeys(d_[0] for d_ in does)]
        fixed = V.stays(pics if len(pics) > 4 else [first]); im = Image.fromarray(__import__('numpy').ascontiguousarray(first)).convert('RGB'); draw_ = ImageDraw.Draw(im); told = []
        for i, r in enumerate(fixed, 1):
            q = at_(r); text = read_(app, (max(0, q[0] - 8), max(0, q[1] - 8), q[2] + 16, q[3] + 16)) if r[2] < .6 * b and r[3] < .4 * t else ''; told.append(f'{i}: {q[0]},{q[1]},{q[2]},{q[3]}' + (f' says "{text[:60]}"' if text else '')); draw_.rectangle((r[0], r[1], r[0] + r[2], r[1] + r[3]), outline=(255, 220, 0), width=3); draw_.text((r[0] + 4, r[1] + 2), str(i), fill=(255, 220, 0))
        for i, r in enumerate(moving): q = at_(r); n_ = chr(65 + i); rows.append(f'{n_}: {q[0]},{q[1]},{q[2]},{q[3]} colour {r[4]}'); draw_.rectangle((r[0], r[1], r[0] + r[2], r[1] + r[3]), outline=(255, 0, 120), width=3); draw_.text((r[0] + 4, r[1] + 2), n_, fill=(255, 0, 120))
        out = ['moves by itself (A, B, .., for blobs(p, colour)): ' + ('; '.join(rows) or 'nothing'), 'keeps its place (1, 2, .., x,y,width,height for words(app, box)): ' + ('; '.join(told) or 'nothing'), 'keys: ' + '; '.join(f'{k} = {e}' + (f' ({m})' if m else '') for k, e, m in does if e != 'nothing to be seen'), 'without an effect here: ' + (' '.join(k for k, e, _ in does if e == 'nothing to be seen') or 'none')]
        if turns_:
            out.insert(0, 'the mouse turns the view: it is seen from the eyes of the player'); hud = counted(app)
            if hud: out.append('numbers: ' + '; '.join(f'{n_} at {q_}' for n_, q_ in hud.items()))
            out.append('Then it plays by itself: me = player(app, use="e", run="shift") with the keys that are right here; show(me.around())')
        now_ = numbers_(app, v.box); other = [f'{n_}: {said_[n_]} -> {x}' for n_, x in now_.items() if n_ in said_ and said_[n_] != x]
        if other: out.append('numbers that have changed meanwhile: ' + '; '.join(other))
        flat = [] if turns_ else V.things([p.at for p in film], film, pressed); me_ = max(flat, key=lambda o: o['follows'], default=None)
        if me_ and me_['follows'] > .45:  # seen from above, or a board: there is a figure that goes where the keys point
            word_ = lambda o: f'{o["colour"]} {o["size"][0] * less}x{o["size"][1] * less}' + (f' {o["pace"] * less:.0f} points a second' if o['pace'] else '') + (f' ({o["many"]} of them)' if o['many'] > 1 else ''); bad_ = [o for o in flat if o is not me_ and o['pace'] > 6]; still = [o for o in flat if not o['pace'] and max(o['colour']) > 40]; walls_ = [o for o in still if o['part'] > .006 and o['many'] < 60]; many_ = [o for o in still if o['many'] >= 4 and o not in walls_ and max(o['size']) < 1.5 * max(me_['size'])]; rest_of = [o for o in still if o not in walls_ and o not in many_]
            out = [x for x in out if not x.startswith(('moves by itself', 'keeps its place'))]; rows_ = [('the figure that goes where the keys point: ', [me_]), ('moves by itself: ', bad_), ('stands still, large (walls? ground?): ', walls_), ('small, many of a kind: ', many_), ('stands still: ', rest_of)]; out[:0] = [a_ + '; '.join(map(word_, q_)) for a_, q_ in rows_ if q_]
            c_ = lambda q_: '[' + ', '.join(str(o['colour']) for o in q_) + ']'; out.append(f'what is good and what is bad, the picture tells. Then it plays by itself: g = gather(app, me={me_["colour"]}, good={c_(many_)}, bad={c_(bad_)}, walls={c_(walls_)}, wary=True, box={tuple(v.box)})')
        key_ = key_of(w); m_ = map_of(key_); numbers = [(at_(r), t_) for r, t_ in zip(fixed, [re.search(r'says "(.*)"', x) for x in told]) if t_ and re.fullmatch(r'\D{0,3}\d{1,3}\D{0,3}', t_[1])]
        m_['scout'] = {'facts': {'health': next((list(r) for r, _ in numbers), None), 'fixed': [list(at_(r)) for r in fixed]}, 'title': re.sub(r'\d+', '', w['title'])[:60], 'said': [x[:900] for x in out], 'at': round(time.time())}; of_person(json.dumps(m_['scout'])) or store(MAPS / f'{key_}.json', m_); print('\n'.join(out)); show(im, 'what there is'); return out
    def numbers_(app, box):  # what stands before a number, and the number
        try: said = read_(app, box)
        except Fail: return {}
        return {m[1].strip(' :.-') or f'number {i + 1}': m[2] for i, m in enumerate(re.finditer(r'([^\d\n]{0,24}?)[ :]*(\d[\d.,]*)', said))}
    def keep_view(w, v, pace=None): key_ = key_of(w); m_ = map_of(key_); m_.update({'pace': [round(x, 3) for x in pace]} if pace else {}); m_['view'] = {'size': list(v.size), 'box': list(v.box), 'k': list(v.k), 'round': v.round, 'lag': v.lag, 'delay': list(v.delay)}; store(MAPS / f'{key_}.json', m_)
    def taken_mouse(app):  # the game has the mouse: proven by the view, not by the click
        w = mine(app); turns_ = lambda: not H.loose_pointer()
        if turns_(): return True
        v = view_(app, ask=False); x, y = int(v.mid[0]), int(v.mid[1])
        for how in ('left', 'right', 'left', 'right'):
            if turns_(): return True
            f = H.frame(w['hwnd']); H.tap_at(w['hwnd'], f[0] + x, f[1] + y, how); end = time.time() + 1.4
            while time.time() < end and not turns_(): rest_(.05)
        return turns_()
    def sharper(im, kinds=(('', 1), ('colour', 1), ('light', 1), ('dark', 1))):  # letters of a game stand on stone and metal: as pictures in which only the colour, only the light or only the dark counts, they can be read
        import numpy as np
        from PIL import Image, ImageFilter
        q = np.asarray(im).astype(np.int16); hi, lo = q.max(2), q.min(2)
        for kind, k in kinds:
            if not kind: yield im, k; continue
            z = {'colour': hi - lo, 'light': hi, 'dark': lo}[kind]; l, h = np.percentile(z, (5, 99.5)); z = np.clip((z - l) * 255.0 / max(h - l, 1), 0, 255).astype(np.uint8); o = Image.fromarray(255 - z if kind == 'colour' else z).convert('RGB'); yield o.resize((max(1, int(o.width * k)), max(1, int(o.height * k))), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.5 * k)), k
    def a_number(t):  # what a reader makes of the digits of a game: "so" is 50, "100'/." is 100%
        m = re.match(r"^([0-9OoSsIl|]{1,3})(?:\s*[%Z'/.,].{0,3})?$", t.strip()); return int(m[1].translate(str.maketrans('OoSsIl|', '0055111'))) if m else None
    class Field_(tuple):  # a place (x, y, width, height), and the number that stood there
        def __new__(cls, box, value=None): t = tuple.__new__(cls, box); t.value = value; return t
        def __repr__(s): return f'{tuple(s)} = {s.value}'
    def counted(app, area=None):
        """The numbers that stand on the screen of a game, also in letters that nobody else reads, by the words beside them: {word: (x, y, width, height) with .value}, in points of the window. Afterwards words(app, that place) reads one of them in a fiftieth of a second, in a loop as well."""
        if not area:  # numbers stand along the edges: in a bar of their own, or at the bottom and at the top
            v = view_(app); X, Y_, B, T = v.whole; low = v.box[1] + v.box[3]; return {k: q for z in ([(X, low, B, Y_ + T - low)] if Y_ + T - low > .05 * T else [(X, int(Y_ + .82 * T), B, int(.18 * T)), (X, Y_, B, int(.14 * T))]) for k, q in counted(app, z).items()}
        from PIL import Image
        import pc_play as Y
        im = seen_now(app, area, None, 0); pic = Image.fromarray(__import__('numpy').ascontiguousarray(im)); nums_ = Y.Digits().numbers(im); nums = [(x, y, x + b_, y + t_) for _, x, y, b_, t_ in nums_]; says = []
        import difflib; usual = 'health ammo armor score lives life level time kills shield energy gold coins fuel speed lap points money best wave bullets'.split(); known_ = lambda s: next(iter(difflib.get_close_matches(clean(s), usual, 1, .62)), clean(s))  # letters of a game are misread by a sign or two
        for o, k in sharper(pic, (('light', 1), ('dark', 1))):
            for q in words(o):
                b_ = q.get('box') and tuple(v / k for v in q['box'])
                if b_ and re.search(r'[^\W\d]{3}', q['name']) and not any(min(b_[2], n[2]) - max(b_[0], n[0]) > 0 and min(b_[3], n[3]) - max(b_[1], n[1]) > .3 * (b_[3] - b_[1]) for n in nums): says += [(known_(s), (b_[0] + (b_[2] - b_[0]) * i / len(q['name'].split()), b_[1], b_[0] + (b_[2] - b_[0]) * (i + 1) / len(q['name'].split()), b_[3])) for i, s in enumerate(q['name'].split()) if re.search(r'[^\W\d]{3}', s)]
        out = {}; seen_ = {(x, y): v_ for v_, x, y, _, _ in nums_}
        for x0, y0, x1, y1 in nums:
            h_ = y1 - y0; d, w_ = min(((abs((b_[0] + b_[2]) / 2 - (x0 + x1) / 2) + 1.5 * abs((b_[1] + b_[3]) / 2 - (y0 + y1) / 2), s) for s, b_ in says), default=(9e9, '')); out.setdefault(clean(w_) if d < 3 * h_ + (x1 - x0) else f'number {len(out) + 1}', Field_((int(im.x + x0 - .15 * h_), int(im.y + y0 - .15 * h_), int(x1 - x0 + .3 * h_), int(1.3 * h_)), seen_[x0, y0]))
        return out
    def player(app, enemies=(), health=None, ammo=None, fire='mouse', use='e', keys='w a s d', run='', explore=True):
        """Plays a game that is seen from the eyes of the player, by itself, from now on: it finds its way to where it has not been yet, shoots at whatever moves by itself, turns round when it is hit from behind, notices when it is held up, and goes on after this call. How the mouse turns the view here it measures first, in three seconds, at a quiet place.
        ENEMIES: their colours (red, green, blue), when they have one of their own: then it need not stand still to see them, and dodges while it shoots. HEALTH, AMMO: where that number stands (x, y, width, height), when it has not found it. FIRE, USE, KEYS (forward left back right), RUN ('shift', when it shall run instead of walking): what they are here. EXPLORE=False: it only defends itself.
        show(me.around()) is everything round it in one picture, with the directions in degrees above, show(me.look()) what lies before it. What comes back takes orders at any time, one after the other, and a fight comes in between when there has to be one: me.do("go 45") in that direction until something is in the way, "go 45 2" two seconds of walking, "to 640,380" to that point of the picture of look(), "open 80" goes to the door there, opens it and goes through, "face 90", "left 90", "right 45", "back 1", "press e", "shoot 1", "walk 2 a" to the side; first=True leaves out what was still to do. me.wait() waits until all is carried out, or it has lost much, or is dead, and says how it stands.
        Without orders it explores by itself; me.mode = "guard" waits instead. me.fights = False runs past everybody and saves bullets. show(me.shot_at()) is what it took for enemies, me.enemy(612, 300, 70, 150), a frame round one on the picture of look(), teaches it what they look like: the surest way; me.enemies = [(200, 40, 30)] tells it a colour that nothing else has. After a death it begins again by itself. me.state(), me.log, show(me.strip()) its last seconds, me.stop().
        So you are the one who knows what a door, a key and an exit look like, and it does the rest: look, give the next orders, look again."""
        import pc_play as Y
        for q in (space('py', asker()), *(d for p_ in PARTED if p_[0] == ('py', asker()) for d in p_[1:3])): [q.pop(n) for n in [n for n, x in q.items() if isinstance(x, (Y.Player, Y.Gatherer, Y.Steerer))]]  # one of an earlier game is no longer to be asked
        w = mine(app)
        if not taken_mouse(app): raise Fail('the game has not taken the mouse. Is it running, or does a menu stand before it? Look, and begin the game first')
        v = view_(app); known_ = v.round
        for i in range(4):  # with its nose at a bare wall there is nothing by which a turn could be measured: a few steps back, and once more
            try: v.k or v.measure(); v.circle(); break
            except OSError as e:
                if i == 3: raise Fail(f'{e}. Is the game running, or does it only show itself? Look at it. If it is turned with keys and not with the mouse, hold(app, "right", .2) turns it') from None
                hold(app, keys.split()[2], .5 + .3 * i); hold(app, keys.split()[i % 2 * 2 + 1], .3); rest_(.15)
        if known_ or getattr(v, 'sure', False): keep_view(w, v)
        b = v.box[2]; k = next((z for z in (1, 2, 4) if b / z <= 330), 8); area = v.box; fixed_ = [tuple(r) for r in ((map_of(key_of(w)).get('scout') or {}).get('facts') or {}).get('fixed', []) if r[2] * r[3] < .3 * v.box[2] * v.box[3]]
        def whole_number(r):  # the field somebody has given may cut a sign off: then the number that stands there, as a whole
            x_, y_, b_, t_ = r; m_ = max(b_, t_); q = [z for z in counted(app, (max(0, int(x_ - m_)), max(0, int(y_ - .4 * t_)), int(b_ + 2 * m_), int(1.8 * t_))).values() if z[0] < x_ + b_ and z[0] + z[2] > x_ and z[1] < y_ + t_ and z[1] + z[3] > y_]; return max(q, key=lambda z: z[2] * z[3], default=r)
        health, ammo = (whole_number(r) if r else r for r in (health, ammo))
        if not health or not ammo:
            n_ = counted(app)
            if not n_: rest_(.7); n_ = counted(app)  # the picture was only just coming
            health = health or next((q for a, q in n_.items() if re.search('health|life|\\bhp\\b|leben|vie|vida|\u751f\u547d|\u8840', a)), None); ammo = ammo or next((q for a, q in n_.items() if re.search('ammo|bullet|muni|mmo\b|\u5f39', a)), None)
        area_ = area
        class Tools:
            view, mid, area = v, v.mid, area_
            def look(s): p = seen_now(app, area, None, 0, k); film_.saw(p, p.at); return p
            def piece(s, box): return seen_now(app, box, None, 0)
            def hold(s, keys): hold_(app, keys, only=True)
            def read_piece(s, q):  # a number, as text. '' when nobody can read it
                from PIL import Image
                k_ = 80 / max(q.shape[0], 1); im = Image.fromarray(np.ascontiguousarray(q)); im = im.resize((max(8, int(im.width * k_)), 80), Image.LANCZOS)
                for o, _ in sharper(im, (('colour', .5), ('colour', 1), ('light', .5), ('dark', 1), ('', 1))):
                    f_ = Image.new('RGB', (o.width + 80, o.height + 60), o.getpixel((1, 1))); f_.paste(o, (40, 30))
                    for z in words(f_):
                        if (n := a_number(z['name'])) is not None: return f'{n}%' if not re.fullmatch(r'\w+', z['name'].strip()) else str(n)
                return ''
            now = staticmethod(time.perf_counter); wait = staticmethod(wait_)
        import numpy as np
        me = Y.Player(Tools(), enemies if not enemies or hasattr(enemies[0], '__len__') else [enemies], health, ammo, fire, use, fixed_, keys, run); me.mode = 'explore' if explore else 'guard'
        looks = map_of(key_of(w)).get('looks') or []
        def keep_look(q_, r_):  # what enemies look like, for the next time: a small piece of the picture round each
            import base64; from PIL import Image
            x_, y_, b_, t_ = r_; X_, Y2, B_, T_ = (int(z) for z in (max(0, x_ - .6 * b_), max(0, y_ - .3 * t_), min(q_.shape[1], x_ + 1.6 * b_), min(q_.shape[0], y_ + 1.3 * t_))); f_ = io.BytesIO(); Image.fromarray(q_[Y2:T_, X_:B_]).save(f_, 'PNG'); key_ = key_of(w); m_ = map_of(key_); m_['looks'] = (m_.get('looks') or [])[-7:] + [{'frame': [round(x_ - X_, 1), round(y_ - Y2, 1), round(b_, 1), round(t_, 1)], 'png': base64.b64encode(f_.getvalue()).decode()}]; store(MAPS / f'{key_}.json', m_)
        me.save = keep_look
        for l_ in looks:
            import base64; from PIL import Image
            try: me.teach(np.asarray(Image.open(io.BytesIO(base64.b64decode(l_['png']))).convert('RGB')).copy(), tuple(l_['frame']))
            except (OSError, ValueError, KeyError, IndexError): pass
        pace = map_of(key_of(w)).get('pace')
        if pace: me.walker.v, me.walker.tau = pace
        me.keep = lambda: keep_view(w, v, (me.walker.v, me.walker.tau) if me.walker.paced > 5 else None); print(f'plays. health at {health}, ammo at {ammo}' + (f'. It knows {len(looks)} looks of enemies from before' if looks else '') + ('' if known_ or v.sure else '. How far the mouse goes for once round is only estimated so far: it corrects that on the way')); return goes_on(me, 'player')
    def gather(app, me, good=(), bad=(), walls=(), free=(), keys=None, box=None, near=45, fear=None, slant=False, wary=None):
        """Plays a game that is seen from above (or a board, or a maze), by itself, from now on: ME, the colour (red, green, blue) of the figure that goes where the keys point, goes for whatever has a colour of GOOD, on the quickest way that is safe, round the WALLS, and keeps away from everything BAD: it works out who would be there first. Each may be several colours: [(255, 0, 0), (0, 255, 255)], or places in the window where the colour is: (640, 380). FREE instead of WALLS: only where it has these colours can it go. WARY: whatever moves by itself is bad, whatever its colour; so it is anyway when no BAD is given.
        KEYS: 'left right up down' when others are needed. SLANT: it can go aslant with two keys. What comes back can be changed while it plays: me.colours(good=[..]), me.fear = 80 (points it keeps away), me.log, show(me.strip()); .stop() ends it."""
        import pc_play as Y, numpy as np
        w = mine(app); area = box or view_(app).box; first = seen_now(app, area, None, 0)
        def colour_(c):  # a place in the window stands for the colour that is there
            if len(c) != 2: return tuple(c)
            x, y = int(c[0] - first.x), int(c[1] - first.y); return tuple(int(v) for v in np.median(np.asarray(first)[max(0, y - 2):y + 3, max(0, x - 2):x + 3].reshape(-1, 3), axis=0))
        me, good, bad, walls, free = ([colour_(c) for c in (q if len(q) and hasattr(q[0], '__len__') else [q] if len(q) else [])] for q in (me, good, bad, walls, free)); many = me if hasattr(me[0], '__len__') else [me]; q = [r for c in many for r in V.blobs(first, c, near, least=30, step=1)]
        if not q: raise Fail(f'nothing of the colour {me} is to be seen there. pixels(app).at_(x, y) or a look at the picture tells the colour')
        size_ = min(max(q, key=lambda r: r[4])[2:4]); k = next((k for k in (8, 4, 2) if size_ / k >= 9), 1)
        class Tools:
            lag = .1
            def look(s): p = seen_now(app, area, None, 0, k); film_.saw(p, p.at); return p
            def hold(s, keys): hold_(app, keys, only=True)
            now = staticmethod(time.perf_counter); wait = staticmethod(wait_)
        g = Y.Gatherer(Tools(), me, good, bad, walls, free, keys, near, fear, slant, wary); return goes_on(g, 'gather')
    def point_(app, x, y): f = H.frame(mine(app)['hwnd']); H.steady(mine(app)['hwnd']); H.follow(int(f[0] + x), int(f[1] + y))
    def hands_(app):  # what a player that goes on by itself sees and does in a game: only its field, on a website as well
        class Tools:
            others = -99.0, (); tabs = None; quick = True; field = -9.0; shut = []; small = 1  # SMALL 2: pictures half as large, made by the graphics card
            def still_there(s):  # a menu goes, and the field of the game comes; or the page is laid out anew
                if not s.quick or time.perf_counter() - s.field < 1: return
                s.field = time.perf_counter(); w = s.win(); b_ = short(w) in BROWSERS; b_ and shut_advert(w) and s.shut.append(s.field); g = own_field(w) if b_ else None
                if g and (v := ROUND.get(w['hwnd'])) and max(abs(a - b) for a, b in zip(g, v.box)) > 6: ROUND.pop(w['hwnd'], None); near_.pop(app, None)
            def mid(s): b = view_(app, ask=False).box; return b[0] + b[2] // 2, b[1] + b[3] // 2
            def win(s):  # the window of the game. A click that was meant for it may have opened a page of others over it: that one goes away again, and the game comes back
                try: return mine(app)
                except Fail as e:
                    if e.code != 'NOT_THERE' or not webhost(app): raise
                    if not own_page(app): raise
                    now_ = s.pages_(); [net(f'http://127.0.0.1:{PORT}/json/close/{i}', secs=1).read() for i, u in now_.items() if s.tabs is not None and i not in s.tabs and webhost(u) != webhost(app)]; near_.pop(app, None); rest_(.35); return mine(app)
            def pages_(s):
                try: return {t['id']: t['url'] for t in json.loads(net(f'http://127.0.0.1:{PORT}/json', secs=.5).read()) if t.get('type') == 'page'} if browser_pid() else {}
                except (OSError, ValueError): return {}
            def leads_away(s, x, y):  # is there a link to another page at this place? Whoever follows it plays something else, or nothing
                w = s.win(); t_ = own_tab(w) if short(w) in BROWSERS else None
                if not t_ or not (c_ := page_corner(w, t_)): return False
                k_ = '1' if MAC else 'devicePixelRatio'; X, Y = x - c_[0], y - c_[1]
                return bool(asked_page(t_, f"(()=>{{const e=document.elementFromPoint({X}/{k_},{Y}/{k_}),a=e&&e.closest('a[href]');return !!a&&!/^(#|javascript:)/i.test(a.getAttribute('href'))&&a.href.split('#')[0]!=location.href.split('#')[0]}})()"))
            def beside(s):  # what lies in the page and is not of it: nobody who wants to play reads that, or clicks there
                w = s.win()
                if short(w) not in BROWSERS: return ()
                if s.tabs is None: s.tabs = set(s.pages_())
                if time.perf_counter() - s.others[0] > (.25 if s.quick else 20):  # they come late, and where nothing was a moment ago
                    t = own_tab(w); s.quick = bool(t); c_ = page_corner(w, t) if t else None; q = [(c_[0] + a, c_[1] + b, c_[0] + c, c_[1] + d) for a, b, c, d in own_adverts(t)] if c_ else [] if t else adverts(w); s.others = time.perf_counter(), q
                return s.others[1]
            def look(s):
                for i in range(12):
                    s.still_there()
                    try: s.p = p = seen_now(app, view_(app, ask=False).box, None, 0, s.small); film_.saw(p, p.at); return p
                    except Fail as e:  # a dialog of its own is just coming up over it, or it has put itself away: a moment later there is something to be seen again
                        if i > 10 or e.code not in ('ACTION_FAILED', 'NOT_IN_FRONT', 'MINIMIZED', 'STALE_REF', 'NOT_THERE'): raise
                        near_.pop(app, None); rest_(.08); s.win(); e.code == 'MINIMIZED' and H.front(mine(app)['hwnd'])
            def goes(s, f, *a, **k):
                try: return f(*a, **k)
                except Fail as e:  # a window of the game's own has come up: that is dealt with, and it goes on
                    near_.pop(app, None)
                    if e.code != 'NOT_IN_FRONT' or not H.is_front(mine(app)['hwnd']): raise
            def hold(s, keys): s.goes(hold_, app, keys, only=True)
            def which(s): return s.win()['hwnd']
            def title(s): return s.win()['title'] or ''
            def point(s, x, y): s.goes(point_, app, s.p.x + x, s.p.y + y)
            def wait(s, secs): s.goes(wait_, secs)
            def large(s):  # a maze 60 points wide has little to tell
                w = mine(app); b = w['bounds']; r = H.room(w['hwnd'])
                if b['width'] * b['height'] >= .35 * r[2] * r[3]: return
                old = s.look().shape
                if not (was := H.grow(w['hwnd'])): return
                near_.pop(app, None); rest_(.35); q = __import__('numpy').asarray(s.look())[..., :3].astype(int); new = [x[::5, ::5].reshape(-1, 3) for x in (q[:, old[1] + 6:], q[old[0] + 6:]) if x.size > 9000]
                if new and all((abs(x - __import__('numpy').median(x, 0)).max(1) < 14).mean() > .97 for x in new): H.back(w['hwnd'], was); near_.pop(app, None); rest_(.2)  # it goes on drawing in the corner as small as before, and what is new stays bare
            def read_in(s): return s.read(inside=True)  # in the field itself: a "Play" beside it is a button of the page, and not a menu of the game
            def read(s, again=2, inside=False):  # the words of a page, and not those that the browser has around it: its tabs, its address
                w = s.win(); q = [(x['name'], tuple(map(int, x['box']))) for x in reads(w)]
                if short(w) not in BROWSERS: return q
                x0, y0, W_, T_ = view_(app, ask=False).box; o = s.beside()
                if W_ * T_ < .6 * w['bounds']['width'] * w['bounds']['height']:  # the field of the game is read by itself: among all the words of a page its fancy letters are passed over
                    q = [x for x in q if not (x0 <= (x[1][0] + x[1][2]) / 2 <= x0 + W_ and y0 <= (x[1][1] + x[1][3]) / 2 <= y0 + T_)] + [(x['name'], (int(x['box'][0]) + x0, int(x['box'][1]) + y0, int(x['box'][2]) + x0, int(x['box'][3]) + y0)) for x in words(look(w).crop((x0, y0, x0 + W_, y0 + T_)))]
                import pc_past as P
                in_ = [x for x in q if x0 <= x[1][0] <= x0 + W_ and y0 <= x[1][1] <= y0 + T_]
                if (ask_ := next((x for x in in_ if P.PICK.match(P.read_right(x[0]))), None)) and not P.first_of(in_):  # "Choose level:", and what there is to choose from nobody can read: it is there all the same
                    import pc_reflex as X; q += [('the one ' + 'abcdefgh'[i], (a + x0, b + y0, c + x0, d + y0)) for i, (a, b, c, d) in enumerate(X.unread(__import__('numpy').asarray(look(w).crop((x0, y0, x0 + W_, y0 + T_))), tuple(v - o_ for v, o_ in zip(ask_[1], (x0, y0, x0, y0))))[:8])]
                over = next((v for v in o if (min(v[2], x0 + W_) - max(v[0], x0)) * (min(v[3], y0 + T_) - max(v[1], y0)) > .5 * W_ * T_), None)
                if over and again and (b := next((b for n, b in q if SHUTS.fullmatch(n) and over[0] <= b[0] and b[2] <= over[2] and over[1] <= b[1] and b[3] <= over[3]), None)): L.word(spot)(w, (b[0] + b[2]) // 2, (b[1] + b[3]) // 2); rest_(.6); s.others = -99.0, (); return s.read(again - 1, inside)
                import pc_past as P
                into = lambda b: x0 - 4 <= (b[0] + b[2]) / 2 <= x0 + W_ + 4 and y0 - 4 <= (b[1] + b[3]) / 2 <= y0 + T_ + 4; free = lambda b: not any(l <= (b[0] + b[2]) / 2 <= r and t <= (b[1] + b[3]) / 2 <= u for l, t, r, u in o); out = [(n, b) for n, b in q if into(b) and free(b)]
                if inside or not (t_ := own_tab(w)) or not (g := asked_page(t_, BUTTONS)): return out
                h = w['hwnd']; f = H.frame(h); r_ = H.W.RECT(); at_ = H.W.POINT(); H.U.GetClientRect(H.H(h), H.C.byref(r_)); H.U.ClientToScreen(H.H(h), H.C.byref(at_)); X, Y = at_.x - f[0], at_.y - f[1] + r_.bottom - round(g['h'])
                return out + [(n, b) for n, *z in g['b'] if not into(b := (round(X + z[0]), round(Y + z[1]), round(X + z[2]), round(Y + z[3]))) and free(b) and not (P.TERMS.search(n) or P.OFFER.search(n))]  # around the field: the real buttons of the page, Start and Play again. Not the words of what is written there
            def size(s): b = s.win()['bounds']; return int(b['width']), int(b['height'])
            def click(s, x, y):
                if s.leads_away(x, y): return
                if any(l <= x <= r and t <= y <= u for l, t, r, u in s.beside()): return
                try: L.word(spot)(s.win(), x, y)
                except Fail as e:  # it has gone, or something has just come up over it: then the picture tells how it goes on
                    if e.code not in ('NOT_IN_FRONT', 'STALE_REF', 'COVERED', 'WINDOW_NOT_FOUND'): raise
            def again(s): import pc_mind as M; g = M.Game(s); g.over = 1; return g.begin(6, once=True)  # "(R) Play again": by the words that stand there
            def tap(s, key):
                if short(mine(app)) in BROWSERS and OF_BROWSER.match(key): return  # ctrl+n is a new game in many a program, and one more window here
                s.goes(hold_, app, key, .05)
            @property
            def blind(s): import pc_past as P; return [x for x in P.BLIND if not (x[0] == 'key' and short(mine(app)) in BROWSERS and OF_BROWSER.match(x[1]))]
            def menus(s): k = map_of(key_of(mine(app))).get('items') or {}; q = next((e for e in k.values() if e[1] == 'menuitem' and re.fullmatch(r'new( game)?|start( new)?( game)?|play|restart( game)?', clean(e[0]))), None); return [('key', q[3].lower()) if len(q) > 3 and q[3] else ('menu', lambda: L.word(press)('click', app, q[0]))] if q else []
            def board(s):
                import pc_board as B
                try: b = board(app); return b if B.real(b.p, b.xs, b.ys) else None
                except Fail: return None
            now = staticmethod(time.perf_counter)
        return Tools()
    def mind(app, keys='', good=(), bad=(), old=None, lead=(), way=()):
        """Plays a game that nobody has explained, by itself, from now on: gets past its title and its menu, finds out which figure follows the keys, what is good and what is bad, where the walls are, and begins anew when it is over. KEYS: what else it should try, 'w a s d space'. GOOD, BAD: colours (red, green, blue) that somebody has recognised already. What comes back: g.log, g.mind, show(g.shown()); .stop() ends it."""
        import pc_mind as M
        g = M.Game(hands_(app), keys, good, bad); g.old = old; g.way = list(way)
        for h, scale, v in lead: g.scale = scale or g.scale; g.help(h, v)
        return goes_on(g, 'mind')
    def steer(app, off, keys='left right', always='', box=None, scale=0, dead=.03, soft=.25, slow=.6, hard='', gas='', brake=''):
        """Keeps something in the middle with two keys, by itself, from now on: a car on its road, a paddle under a ball, a ship under what it shoots at, a needle on its mark. OFF: your function, gets every new picture (rows, columns, 3; SCALE times smaller: 1, 2, 4 or 8, or as fits; p.x and p.y where it begins) and says how far to the right (up to 1) or to the left (down to -1) it has to go, None when it cannot tell. KEYS: the one for less and the one for more. ALWAYS: what is held down all the time. GAS: the key that makes it faster, 'up': it is held as much as it can without losing the road, more and more while it goes well, and not in a sharp bend. BRAKE: the key that makes it slower, 'down': it is only pressed when somebody could not be passed otherwise, or a bend not be taken. HARD: two more keys, left and right, for sharp bends, such as air brakes.
        road() is one that is there already: it follows the road that lies before a car, a ship, a runner: steer(app, road(), gas="up", brake="down"); it sees who drives there from afar, reckons when it will be beside them, and overtakes without losing speed. Which part of the picture is the car itself, and where the road ends, it finds out in the first second of driving.
        How late the keys act it finds out by itself. me.always = 'up+a', me.off = f change it while it goes on; show(me.strip()), me.late, me.e; .stop() ends it."""
        import pc_play as Y
        w = mine(app); area = box or view_(app).box; scale = scale or next((z for z in (8, 4, 2) if area[2] / z >= 300), 1)
        class Tools:
            scale_ = scale
            def look(s): p = seen_now(app, area, None, 0, s.scale_); film_.saw(p, p.at); return p
            def hold(s, keys): hold_(app, keys, only=True)
            now = staticmethod(time.perf_counter); wait = staticmethod(wait_)
        off(Tools().look()); return goes_on(Y.Steerer(Tools(), off, keys, always, dead, soft=soft, slow=slow, hard=hard, gas=gas, brake=brake), 'steer')
    def paddle(app, me=None, ball=None, by='', seen=None):
        """A paddle that has to be where the ball comes: pong, bricks, table tennis. ME: a place (x, y) on your paddle, as it stands in the picture of pixels(app); None: it finds it. BALL: where the ball is, if it is to be seen; else it finds it. BY: 'mouse', 'left right', 'w s'; else it finds out. It plays on by itself, and hits the ball another way every time. me.state(), me.log, show(me.strip()); .stop() ends it."""
        import pc_reflex as X; H.front(mine(app)['hwnd']); return goes_on(X.Paddle(hands_(app), me, ball, by, seen), 'paddle')
    def runner(app, me=None, jump='space', duck='', seen=None):
        """A figure that runs by itself, and leaps over what comes: a dinosaur, a rabbit, a skater. ME: a place (x, y) on the figure, as it stands in the picture of pixels(app); None: it finds it. JUMP, DUCK: the keys. How long a leap takes and how fast everything comes it finds out, and begins anew when it is over. me.state(), me.log, show(me.strip()); .stop() ends it."""
        import pc_reflex as X; H.front(mine(app)['hwnd']); return goes_on(X.Runner(hands_(app), me, jump, duck, seen), 'runner')
    def snake(app, keys=''):
        """A line that goes from cell to cell and grows by what it eats. It finds it by itself, as soon as it moves. KEYS: 'left right up down', or others in this order. How large the cells are and how fast it goes it finds out; it goes for what lies there on the shortest way that leaves it a way out, and begins anew when it is over. me.state(), me.log, show(me.strip()); .stop() ends it."""
        import pc_reflex as X; H.front(mine(app)['hwnd']); return goes_on(X.Snake(hands_(app), keys), 'snake')
    def road_(begin=.9, top=.15, wide=.84):
        """For steer(): follows the road that lies before a car, by itself. BEGIN, TOP: between which heights of the picture it looks (0 above, 1 below); WIDE: how far to both sides. While it drives r = road() tells: r.line the middle of the road, row by row, as (y, x) in points of the picture it was given; r.bend how far it goes aside ahead (-1 to 1), r.shift which lane it has chosen, r.clear how free that lane is (0 to 1), r.body half as wide as the car is, r.sure how well it sees all that.
        To change a part of it: r.then = lambda v: v + .1 if r.bend > .3 else v; steer(app, r, gas="up")."""
        import pc_play as Y; return Y.Road(begin, top, wide)
    point_ = L.word(point_)
    hold_, wait_ = L.word(hold), L.word(rest_)  # a player that goes on by itself asks for mouse and keyboard anew at every key: somebody else may have them by now
    def goes_on(me, name): stop('player', 'gather', 'steer', 'mind', 'paddle', 'runner', 'snake'); me.strip = lambda many=6: strip_(me, many); background(me.play); j = GOING[-1]; j.name = name; me.stop = j.stop; j.heard = 0; j.tell = lambda: told_of(j, me); return me
    def told_of(j, me):  # how it stands, and what has happened since the last answer: at the end of every answer
        q = list(me.log); new = [x for x in q if x[0] >= j.heard][-6:]; j.heard = q[-1][0] + .05 if q else 0; how = me.state() if hasattr(me, 'state') else ''; return how + (' | ' if how and new else '') + '; '.join(f'{t:g} s {x}' for t, x in new)
    def strip_(me, many):  # what the player has seen lately, with where it looked and what stood there. The last one is the one that an order "to X,Y" speaks of
        if hasattr(me, 'shown'): me.shown = me.p; me.how = None
        from PIL import Image, ImageDraw
        q = list(me.pics)[-1::-max(1, len(me.pics) // many)][:many][::-1]
        if not q: return None
        k = max(1, round(q[0][1].shape[1] / 480)); ims = [Image.fromarray(x[1][::k, ::k].copy()) for x in q]; w_, h_ = ims[0].size; o = Image.new('RGB', (min(3, len(ims)) * (w_ + 6), -(-len(ims) // 3) * (h_ + 24)), (24, 26, 32)); d = ImageDraw.Draw(o)
        for i, (im, x) in enumerate(zip(ims, q)): X, Y_ = i % 3 * (w_ + 6), i // 3 * (h_ + 24); o.paste(im, (X, Y_ + 20)); d.text((X + 3, Y_ + 3), f'{x[0] - q[-1][0]:+.1f} s  ' + (f'heading {x[4]:.0f}  ' if x[4] is not None else '') + f'{x[2]}  ' + ' '.join(f'{a} {b}' for a, b in x[3].items()), fill=(255, 215, 130))
        return o
    def film(secs=4, many=16, ago=0):
        """What your programs saw with pixels() in their last seconds, side by side, and what they pressed: show(film()). SECS of it, as MANY pictures, up to AGO seconds before the last one. It reaches back a minute and a half."""
        return film_.sheet(secs, many, ago)
    def background(f, *a):
        """F goes on after this call has ended, while you think: a loop that plays, guards, waits or watches. Every later answer of pc says how it is doing and what it has printed. It sees at once whatever you define anew, a function as well as a number, so it can be changed while it runs.
        The same name again takes its place. stop() ends it, and so does the person who takes the mouse, or ten minutes without a call of yours. What comes back has .alive, .result, .said and .stop()."""
        if L.me() is L.MAIN or L.MAIN in L.ALL: raise Fail('pc was not awake yet, so nothing can go on after this call. From the next call on it can: the same once more')
        name = getattr(f, '__name__', '') or 'program'; stop(name); j = Going(f, a, name); ASKED_AT[L.me().agent] = time.time(); j.thread.start(); GOING.append(j)
        if NAT: H.hear(lambda: any(j.alive for j in GOING))
        return j
    def stop(*names):
        """Ends what background() has begun: the programs with these names, or all of them."""
        q = [j for j in going() if j.alive and j.lane is not L.me() and (not names or j.name in names or j in names)]
        for j in q: j.lane.why, j.lane.went, j.lane.since, j.lane.gone = 'it was stopped', time.time(), time.time(), True
        for j in q: j.stop()
        return len(q)
    def every(fps=30, secs=60):  # for t in every(30, 20): .. thirty times in a second, for twenty seconds
        t0 = time.perf_counter(); n = 0
        while (now := time.perf_counter() - t0) < secs:
            wanted(); j = L.me().job
            if j: j.rounds += 1
            yield now
            n = max(n + 1, int((time.perf_counter() - t0) * fps)); L.word(rest_)(max(0, t0 + n / fps - time.perf_counter()))
    def show(what=None, *more, name='', grid=None, points=False):  # POINTS: places will be read off it, so it is not made larger
        """The answer of the program is a picture: of a window by its name, or one that the program has made (an array, or a picture of PIL). GRID: (columns, rows) drawn over it, to see whether a field was measured rightly."""
        from PIL import Image
        if what is None or isinstance(what, str): return looked([what] if what else [])
        if more and isinstance(more[0], str): name, more = more[0], more[1:]
        if more: [show(x) for x in (what, *more) if x is not None]; return
        im = what if isinstance(what, Image.Image) else Image.fromarray(__import__('numpy').ascontiguousarray(what)); p = getattr(top_(), 'pics', None)
        if grid:
            from PIL import ImageDraw
            im = im.convert('RGB'); k = max(1, min(6, round(700 / max(im.size)))); im = im.resize((im.width * k, im.height * k), Image.NEAREST); d = ImageDraw.Draw(im); c, r = grid
            for i in range(c + 1): d.line((i * im.width / c, 0, i * im.width / c, im.height), fill=(255, 0, 255))
            for i in range(r + 1): d.line((0, i * im.height / r, im.width, i * im.height / r), fill=(255, 0, 255))
            for i in range(c): d.text((i * im.width / c + 3, 1), str(i), fill=(255, 255, 0))
            for i in range(1, r): d.text((3, i * im.height / r + 1), str(i), fill=(255, 255, 0))
        if p is not None: p.append((im, name, 1 if points else 4, []))
    def read_(app, box=None):
        """The words on the picture of a window, each with its place: [{'name', 'box', 'at'}]. BOX (x, y, width, height): only what stands there, as one text, such as a number of a game: words(app, (20, 900, 200, 60))."""
        if box is None: return reads(window(app))
        from PIL import Image
        im = Image.fromarray(__import__('numpy').ascontiguousarray(seen_now(app, box, None, 0))); k = max(1, min(4, round(90 / max(im.height, 1)))); im = im.resize((im.width * k, im.height * k), Image.LANCZOS); o = Image.new('RGB', (im.width + 80, im.height + 60), im.getpixel((1, 1))); o.paste(im, (40, 30)); return ' '.join(x['name'] for x in words(o) if not x.get('part'))
    def do_(*t):
        back_(); film_.did(' '.join(str(x) for x in (t[0], *t[2:]))[:24])
        if t[0] in ('click', 'double', 'right') and len(t) == 3 and re.fullmatch(POINT, str(t[2])) and film_.pics and time.perf_counter() - film_.pics[-1][0] < 1 and not H.SHARED[0]():  # it looks at the screen all the time: then it sees by itself what a click does
            w = mine(t[1]); f = H.frame(w['hwnd']); x, y = map(int, t[2].split(',')); H.loose_pointer() and beside(w, x, y)  # where the pointer is free it may be a button that pays, sends or deletes: then the person is asked, as with every other click
            H.tap_at(w['hwnd'], f[0] + x, f[1] + y, 'right' if t[0] == 'right' else 'left', 1 + (t[0] == 'double')); return 'ok'
        return say(step([str(x) for x in t], 8))
    def place_(a):  # a point may come as (x, y), as x, y, or as 'x,y'
        a = [f'{int(q[0])},{int(q[1])}' if isinstance(q, (tuple, list)) and len(q) == 2 else q for q in a]
        return [a[0], f'{int(a[1])},{int(a[2])}', *a[3:]] if len(a) > 2 and all(isinstance(q, (int, float)) for q in a[1:3]) else a
    g = {'click': lambda *a: do_('click', *place_(a)), 'double': lambda *a: do_('double', *place_(a)), 'right': lambda *a: do_('right', *place_(a)), 'type': lambda *a: type(a[0]) if len(a) == 1 else do_('type', *a), 'key': lambda *a: do_('key', *a), 'wait': lambda *a: rest_(a[0]) if len(a) == 1 and isinstance(a[0], (int, float)) else do_('wait', *a), 'open': lambda *a, **k: file_(*a, **k) if k or len(a) > 1 and re.fullmatch(r'[rwaxbt+]{1,3}', str(a[1])) or os.path.isfile(os.path.join(L.me().cwd or os.getcwd(), str(a[0]))) else do_('open', *a), 'open_here': lambda *a, **k: file_(*a, **k) if k or len(a) > 1 and re.fullmatch(r'[rwaxbt+]{1,3}', str(a[1])) else do_('open', *a), 'drag': lambda app, *p: do_('drag', app, *[f'{int(x)},{int(y)}' for x, y in p]),
         'there': there, 'value': value, 'windows': lambda: windows(), 'see': lambda app=None: windows() if app is None else controls(window(app)), 'names': lambda app: [n['name'] for n in controls(window(app)) if n.get('name')], 'words': read_, 'picture': lambda app=None, box=None: (lambda im: im.crop((box[0], box[1], box[0] + box[2], box[1] + box[3])) if box else im)(not_black(look, window(app) if app and app != 'screen' else None)), 'look': lambda *a: looked([str(x) for x in a]), 'tour': lambda app, *names, back='': toured(app, names, back), 'show': show, 'pixels': pixels, 'changed': changed, 'film': film, 'scout': scout, 'learn': learn, 'player': player, 'gather': gather, 'steer': steer, 'paddle': paddle, 'runner': runner, 'snake': snake, 'point': lambda app, x, y=None: point_(app, *(x if y is None else (x, y))), 'press_key': lambda *a: do_('key', *a), 'mind': mind, 'board': board, 'numbers': counted, 'road': road_, 'seen': lambda app, x, y, part=False: spot_seen(mine(app), x, y, part=part), 'hold': hold, 'release': lambda *k: H.let_go(*k), 'turn': turn, 'aim': aim, 'sleep': rest_, 'clip': lambda *a: clip([str(x) for x in a]), 'volume': lambda *a: loudness([str(x) for x in a]), 'background': background, 'stop': stop, **{c: (lambda c: lambda *a: do_(c, *a))(c) for c in STEPS - {'click', 'double', 'right', 'type', 'key', 'wait', 'drag'}}}
    g = {n: L.word(f) for n, f in g.items()} | {'every': every, 'cells': V.cells, 'blobs': V.blobs, 'moved': V.moved, 'find': V.find, 'stays': V.stays, 'lives': V.lives, 'effect': V.effect, 'time': type('Time', (), {'__getattr__': lambda s, n: getattr(time, n), 'sleep': staticmethod(L.word(rest_))})(), 're': re, 'Fail': Fail}
    try:
        IN_PY[0] = True
        if NAT and re.search(r'win32com|\bDispatch\b|\bGetActiveObject\b', code):  # Office and many others take orders in their own words: from the program that is open, before the eyes of the person
            try:
                sys.coinit_flags = 0; import pythoncom, pc_own as W_; from win32com.client import Dispatch, GetActiveObject; pythoncom.CoInitializeEx(0); W_.mend()
                of_ = list(dict.fromkeys(re.findall(r'''(?:Dispatch|DispatchEx|GetActiveObject|EnsureDispatch)\(\s*r?["']([\w.]+)["']''', code) + OWN_OF.get(L.me().agent, []))); OWN_OF[L.me().agent] = of_[:4]; 
                def own_one(first):  # the one whose window is to be seen, also when another one of it hides somewhere
                    def f(name, *a, **k):
                        UNTOUCHED.clear()  # from now on there may be work in it
                        app = OF_OWN.get(str(name).split('.')[0].lower(), str(name).split('.')[0].lower()) if isinstance(name, str) else ''
                        try: ws_ = [v for v in matching(app, windows()) if short(v) == app and v['bounds']['width'] > 200 and not foreign(v)] if app else []  # the one that is worked in comes first, whatever the person has in front
                        except Fail: ws_ = []
                        for v in ws_[:3]:
                            if o := W_.from_window(v['hwnd']): return o
                        return first(name, *a, **k)
                    return f
                g.update(Dispatch=own_one(Dispatch), GetActiveObject=own_one(GetActiveObject), constants=W_.Names(of_))
                said = set(re.findall(r'\b[a-z]{2,6}[A-Z]\w+', code)); [g.update({n: v for n, v in W_.constants(p, said).items() if not re.search(rf'(?m)^\s*{n}\s*=', code)}) for p in of_]  # xlUp, acForm, dbText: by their names, as in every book
            except ImportError as e: print(f'win32com is not there: {e}', file=sys.stderr)
        STOPPED.pop(L.me().agent, None); carried('py', code, g); got_done('py', code, py_apps(code)); return 0
    except Fail as e: print(f'stopped: {mistake(e).replace(type(e).__name__ + ": ", "")}' + goes_on_from(e, code), file=sys.stderr); return 1
    except SystemExit as e:
        if L.me().left(): raise
        if isinstance(e.code, str): print(e.code, file=sys.stderr); return 1
        return e.code or 0
    except Exception as e: print(mistake(e) + goes_on_from(e, code), file=sys.stderr); return 1
    finally:
        IN_PY[0] = False
        if NAT: H.let_go(of=L.me()); latin_off()  # nothing of it stays down when the program is over
OWN_OF = {}  # which programs an agent is driving by their own words
DONE = ROOT / 'done'  # the jobs that went well, with every step and every line, to be done again. They stay on this computer: names and texts of the person may stand in them
DOING = {}  # what each agent has got done lately: {agent: {'at', 'apps', 'want', 'parts': [[kind, text]]}}
OF_OWN = {'word': 'winword', 'excel': 'excel', 'powerpoint': 'powerpnt', 'access': 'msaccess', 'outlook': 'outlook', 'publisher': 'mspub', 'visio': 'visio', 'photoshop': 'photoshop', 'illustrator': 'illustrator'}
SPOTS = re.compile(r'(?m)^\??\s?(click|double|right|drag|hover|scroll)\s.*?\s"?(#\d+|\+?\d+,\d+)"?(\s|$)')  # a place read from a picture means nothing in another window
OPENS_ = re.compile(r'(\s*(\[[^\]\n]*\]|#[^\n]*)\s*\n)*\??\s?open\b')
LATEST = [0]
def unlike(t): LATEST[0] = t = t if t > LATEST[0] else LATEST[0] + .001; return t  # a job is known by the moment it began, and two of them may begin within one tick of the clock
INNER = {}  # who is in the middle of a list of steps -> what the small programs in it have done. They are kept with the list, each in its place: kept by themselves as well they would be done twice the next time
def got_done(kind, text, apps, went=True, on=False):  # a piece of a job has been done: it is kept with the pieces before it, and offered when the program is opened the next time. ON: it goes on in the same call, so it is no other job
    who = L.me().agent; now = time.time(); d = DOING.get(who)
    if who in INNER: INNER[who].append((kind, text, list(apps), went)); return
    if d and d.get('again'): d['at'] = now; return  # the same job with other content: it is kept already
    import pc_again as A
    text = A.without_secrets(kind, text.strip('\n'))
    for s in HIDDEN.get(who, ()):
        if len(s) > 2: text = text.replace(s, A.KEPT_OUT)
    if d and d['apps'] and not d.get('cut') and not on:  # is this another job? Two of them kept as one would both be done again, the letter and the mail that was sent after it
        form = A.blanks([[kind, text]])[1] if kind == 'do' and text.count('\n') > 1 else None; same_ = form and any(k == 'do' and A.blanks([[k, t]])[1] == form for k, t in d['parts'])  # the same steps with other content: the next job of this kind
        page_ = lambda u: (q_ := urllib.parse.urlsplit(u if '://' in u else 'https://' + u)) and (q_.hostname, q_.path.strip('/')); again_ = kind == 'web' and (u_ := opens_page(text)) and any(page_(u_) == page_(opens_page(t)) for k, t in d['parts'] if k == 'web' and opens_page(t)); webs = any(a.startswith('web_') for a in (*apps, *d['apps']))  # the same page from the beginning: the first try did not lead there. And a job on websites may go from one to the next
        if again_: d = DOING[who] = {'at': now, 'began': unlike(now), 'apps': {}, 'want': d['want'], 'parts': []}
        other = not set(apps) & set(d['apps']); begins = same_ or kind == 'do' and OPENS_.match(text) or other and kind == 'py' and re.search(r'\b(Dispatch|GetActiveObject)\(', text)
        if not again_ and (begins or other and apps and NAT and not webs and not {re.sub(r'\W+', '-', short(w)).strip('-') for w in windows()} & set(d['apps'])): d = {'want': d['want'] if not d.get('kept') else {}}; d = DOING[who] = {'at': now, 'began': unlike(now), 'apps': {}, 'want': d['want'], 'parts': []}
    if not d or now - d['at'] > 1500: d = DOING[who] = {'at': now, 'began': unlike(now), 'apps': {}, 'want': {}, 'parts': []}
    d['at'] = now; last = d['parts'][-1] if d['parts'] else ['', '']
    if d.get('cut') == kind == 'do' == last[0]:  # the last one stopped, and this one begins with the step that had done nothing: that step counts once
        a, b = last[1].split('\n'), text.split('\n'); k = next((k for k in range(min(len(a), len(b)), 0, -1) if a[-k:] == b[:k]), 0); last[1] = '\n'.join(a[:len(a) - k])
    elif d.get('cut') == kind == last[0] != 'do' and text.split('\n')[0] == last[1].split('\n')[0]: last[1] = ''  # sent again from its beginning, put right
    if d['parts'] and not last[1].strip(): d['parts'].pop()
    d['cut'] = '' if went else kind
    if text.strip() and (apps or d['apps']): d['parts'].append([kind, text])
    for a in apps: d['apps'][a] = d['apps'].get(a, 0) + len(text)
    size = sum(len(t) for _, t in d['parts'])
    if any(k == 'do' and SPOTS.search(t) for k, t in d['parts']): return
    if size < 160 or size > 60000 or not went or len(d['parts']) < 2 and text.count('\n') < 3: return
    d['kept'] = True
    for a in d['apps']:
        try:
            DONE.mkdir(exist_ok=True); f = DONE / f'{a}.json'; old = jobs_of(a); title = wish_ = d['want'].get(a) or next((m[1] for k, t in d['parts'] if (m := re.search(r'^\s*#\s*((?!entry\b)\w.{8,90})', t, re.M))), '') or A.deeds(d['parts']); title = title or re.sub(r'\s+', ' ', d['parts'][0][1])[:70]; same_ = [x for x in old if x.get('began') == d['began'] or x.get('title') == title[:110]]
            store(f, [x for x in old if x not in same_][-7:] + [{'n': same_[-1]['n'] if same_ else max((x['n'] for x in old), default=0) + 1, 'began': d['began'], 'at': round(now), 'title': title[:110], 'named': bool(wish_), 'secs': round(now - d['began']), 'parts': d['parts']}])
        except OSError: pass
def jobs_of(app):  # each has a number of its own and keeps it: whoever has read of number 3 means that one, whatever has been done since
    jobs = load(DONE / f'{app}.json', []); k = 0
    for j in jobs: k = j['n'] = j.get('n') or k + 1
    return jobs
def job_of(app, n=0):  # number N, or the newest: (the job, what can change in it, its parts with names for that)
    import pc_again as A
    jobs = jobs_of(app); j = next((j for j in jobs if j['n'] == n), None) if n else jobs[-1] if jobs else None
    if not j: raise Fail(f'there is no job number {n} of {app} here' + (f'. There are: {", ".join(str(j["n"]) for j in jobs)}: pc know {app}' if jobs else ', and none at all: pc study ' + app))
    return (j, *A.blanks(j['parts']))
def guide_file(name='steps.md'): return next(f for f in (pathlib.Path(__file__).with_name('skill') / name, ROOT / 'app' / name) if f.is_file())  # the page with every step, or SKILL.md, the short one: beside the code in the repository, or as the installer has left it
def guide_page():  # what every agent here gets to read: how a whole job goes out with the first call, where pc task can think. It thinks with the Claude Code of this computer, whichever agent asks. Without one an agent has to give every step itself
    import pc_think as T
    try: return guide_file('SKILL.md' if T.ready() else 'steps.md')
    except StopIteration: return guide_file()  # an installation that has only the long one
GUIDE = re.compile(r'(\n## Done on this computer before\n[^\n]*\n)(?:(?:- `pc again |\(none yet)[^\n]*(?:\n|$))*')
def done_rows(most=14):  # the whole jobs that were done here, for the guide: one like it is then done with the very first call. Only names of files, no folders and nothing that was typed: a guide may be copied about
    import pc_again as A; rows = {}; short_ = lambda s: s if len(s) < 64 else s[:30] + '..' + s[-30:]
    def told(n, v): s = A.as_text(v); return f"'..{re.split(r'[\\/]', s)[-1]}'" if re.match(r'[A-Za-z]:[\\/]|~?/\w', s) else repr(short_(s)) if n.startswith('entry') or s in ('on', 'off') else '..'
    for f in DONE.glob('*.json'):
        for j in jobs_of(f.stem):
            if j['began'] in rows or not j.get('named', not re.sub(r'\s+', ' ', j['parts'][0][1]).startswith(j['title'][:30])): continue  # one that is only called like its first line tells nobody what it does
            try: names = A.blanks(j['parts'])[0]
            except Exception: continue
            if not any(not n.startswith('open') for n in A.blanks([p for p in j['parts'] if p[0] != 'py' or re.search(r'\b(Dispatch|GetActiveObject)\(', p[1])])[0]): continue  # nothing was typed or chosen in it: somebody has looked round, or gone through the menus of a game. That helps nobody a second time
            if names and not any(A.KEPT_OUT in v for v in names.values()): rows[j['began']] = (j['at'], j['began']), f'- `pc again {f.stem.removeprefix("web_")} {j["n"]}` {j["title"].replace(chr(96), "")}: ' + ', '.join(f'{n} = {told(n, v)}' for n, v in list(names.items())[:9]) + (', ..' if len(names) > 9 else '') + '\n'
    return ''.join(r for _, r in sorted(rows.values(), reverse=True)[:most]) or '(none yet)\n'
def told_in_guide():  # they stand in the page that an agent reads first
    text = done_rows(); import pc_agents as B
    for d in B.places():
        p = d / B.NAME / 'SKILL.md'
        try:
            t = p.read_bytes().decode('utf-8'); new = GUIDE.sub(lambda m: m[1] + text, t.replace('\r\n', '\n'))
            if new != t.replace('\r\n', '\n'): q = p.with_name('SKILL.new'); q.write_bytes(new.encode('utf-8')); os.replace(q, p)
        except (OSError, UnicodeDecodeError): pass
def blanks_told(app, a, want='', most=3300):  # the one that fits best, ready to be filled in
    import pc_inside as I
    rows = [(j['title'] + ' ' + ' '.join(t for _, t in j['parts'])[:4000], j['n']) for j in jobs_of(app) if sum(len(t) for _, t in j['parts']) > 120]
    if not rows: return
    n = (want and I.fits(rows, want, lambda r: r[0], 1) or rows[-1:])[0][1]
    try: j, names, _ = job_of(app, n)
    except Exception: return
    if not names: return
    print(f'NUMBER {n} AGAIN WITH OTHER CONTENT, in one call: pc again {a} {n} <<\'E\'  and the lines that change, as they stand here, E. All the rest is done as it was, in seconds:'); left = most; more = []
    for x, v in names.items():
        s = f'  {x} = {v}'; s = s if len(s) < 420 else s[:400] + ' ..'
        if left > 0 and len(more) == 0 and len(s) <= left: print(s); left -= len(s)
        else: more.append(x)
    if more: print(f'  and {", ".join(more[:30])}: pc know {a} {n} shows all')
    print("  change = {'old': 'new'}   for any word that stands in it, wherever that is")
def files_told(steps, t0):  # the files that these steps were to write: are they there, and what is in them? The model need not look for itself
    import pc_save as V
    for p in list(dict.fromkeys(str(t[2]) for t in steps if t[0].lstrip('?') == 'type' and len(t) > 2 and re.fullmatch(r'[A-Za-z]:[\\/][^\r\n<>|"?*]+\.\w{1,6}' if WIN else r'~?/[^\r\n]+/[^\r\n/]+\.\w{1,8}', str(t[2]).strip())))[:5]:
        f = pathlib.Path(p.strip()).expanduser(); end = time.time() + 1.5; new = lambda: f.is_file() and f.stat().st_mtime >= t0 - 1
        try:
            while not new() and not f.exists() and time.time() < end: nap(.08)
            if new():
                a = f.stat().st_size; nap(.25); b = f.stat().st_size; print(f'written: {f} ({", ".join(x for x in (f"{b:,} bytes", "and still growing" if b != a else V.told(f)) if x)})')
            elif not f.exists() and (WIN or f.parent.is_dir()): print(f'NOT THERE: {f}')
        except OSError: pass
def again(name, n, new):
    import pc_again as A
    app, w = program_of(name); t0 = time.time(); j, names, parts = job_of(who_did(app, name), n)
    try: parts = A.filled(names, parts, new)
    except (ValueError, SyntaxError) as e: raise Fail(f'{e}. Nothing was done') from None
    by_itself = bool(parts) and parts[0][0] == 'do' and OPENS_.match(parts[0][1])  # it opens the program itself
    if NAT and not by_itself and not app.startswith('web_') and (not w or not RAISED and H.above(w['hwnd']) and modest(H.file_of(w['pid'])) or parts and parts[0][0] == 'do' and not came_up(w)):  # not into a window that the person has opened, and one that runs as administrator cannot be used
        opened([name]); v = OPENED.get(name) or next(iter(OPENED.values()), None)
        if v and w and not came_up(v): raise Fail(f'the window "{v["title"][:60]}" was open before, it belongs to the person. Open a new one of {name}, then once more. Nothing was done')
        v and ready(v, 3)  # the first key would be lost while it is still getting ready
    row = []
    for k, t in parts:
        if k == 'py' and row and row[-1][0] == 'py': row[-1][1] += '\n' + t
        else: row.append([k, t])
    DOING[L.me().agent] = {'at': time.time(), 'again': True, 'apps': {}, 'want': {}, 'parts': []}; typed_ = []
    try:
        for i, (k, t) in enumerate(row):
            L.me().hushed = i < len(row) - 1
            more_ = f'After that {len(row) - i - 1} more of the {len(row)} parts of this job are still to be done: pc know {name} {j["n"]} shows them' if i < len(row) - 1 else ''
            if k == 'py':
                if r := py(t): more_ and print(more_, file=sys.stderr); return r
            elif k == 'web':
                t = A.brisk(t)
                if r := web(t if not i else 'quiet(4)\n' + t): more_ and print(more_, file=sys.stderr); return r
            else:
                s_ = script(t)
                try: perform(s_)
                except Fail as e: raise Fail(f'{e}' + (f'\n{more_}' if more_ else ''), e.code, e.sent) from None
                typed_ += s_
    finally: DOING.pop(L.me().agent, None); L.me().hushed = False
    print(f'done again, with what was new, in {time.time() - t0:.1f} s (it was: {j["title"][:80]})'); files_told(typed_, t0)  # what comes after it is another job
def done_before(app, n=None):  # the list of them, or one whole
    jobs = jobs_of(app)
    if n is None: return [f'  {j["n"]}. {j["title"]} ({", ".join(dict.fromkeys(k for k, _ in j["parts"]))}, {sum(t.count(chr(10)) + 1 for _, t in j["parts"])} lines, {time.strftime("%Y-%m-%d", time.localtime(j["at"]))})' for j in reversed(jobs)]
    return '\n'.join(f'---- pc {k}\n{t}' for k, t in job_of(app, n)[0]['parts'])
STOPPED = {}  # where the last program of each agent stopped: (its text, the first and the last line of the statement that failed)
RUN = {'claude': (['claude'], ['-p'], ['--dangerously-skip-permissions']), 'codex': (['codex'], ['exec', '--skip-git-repo-check'], ['--dangerously-bypass-approvals-and-sandbox']), 'opencode': (['opencode'], ['run'], ['--auto']), **{n: (e, o, []) for n, e, o in (('hermes', ['hermes'], ['-z']), ('antigravity', ['agy'], ['-p']), ('gemini', ['gemini'], ['-p']), ('cursor', ['cursor-agent'], ['-p']), ('grok', ['grok'], ['-p']), ('copilot', ['copilot'], ['-p']), ('goose', ['goose'], ['run', '-t']), ('openclaw', ['openclaw'], ['agent', '--agent', 'main', '--message']), ('devin', ['devin'], ['-p']), ('droid', ['droid'], ['exec']), ('amp', ['amp'], ['-x']), ('qwen', ['qwen'], ['-p']), ('kimi', ['kimi'], ['-p']), ('crush', ['crush'], ['run']), ('pi', ['pi'], ['--print']), ('kiro', ['kiro-cli'], ['chat', '--v3', '--no-interactive']))}}  # those keep asking as they always do
NEWS = 'https://github.com/Neoo-Blue/agent-computer/releases/latest'; LOOKED = ROOT / 'looked-for-update'; NOUP = ROOT / 'update-off'
def update():  # the newest release, by its own installer, which checks every file. Returns its number when it is newer than this one
    new = net(NEWS, secs=4, method='HEAD', headers={'User-Agent': 'pc'}).url.rsplit('/v', 1)[-1]; n = lambda v: [int(x) for x in v.split('.')]
    if n(new) <= n(VERSION): return None
    if not WIN and ROOT not in pathlib.Path(__file__).parents: raise Fail(f'version {new} is out. This one is a copy of the repository: git pull')
    how, text_ = (['powershell', '-NoProfile', '-NonInteractive', '-Command', f"$ErrorActionPreference = 'Stop'; irm {NEWS}/download/install.ps1 | iex"], None) if WIN else (['sh'], net(f'{NEWS}/download/install.sh', secs=20, headers={'User-Agent': 'pc'}).read().decode())
    r = subprocess.run(how, env={**os.environ, 'PC_UPDATE': '1'}, **({'stdin': subprocess.DEVNULL} if WIN else {'input': text_}), capture_output=True, encoding='utf-8', errors='replace', timeout=400, **QUIET)
    if r.returncode: raise Fail('the update did not work, the version before it stays: ' + (r.stderr or r.stdout).strip()[-600:])
    return new
def daily():  # by one of its own, when nothing is being done: what puts a new version in its own place goes on with half of the old and half of the new
    if NOUP.exists() or ROOT not in pathlib.Path(__file__).parents or LOOKED.exists() and time.time() - LOOKED.stat().st_mtime < 86400: return
    LOOKED.touch(); subprocess.Popen([sys.executable, __file__, 'update'], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, **({'creationflags': 0x08000000 | 0x200} if WIN else {'start_new_session': True}))
def written(p):  # PowerShell writes files in several ways
    try: b = p.read_bytes()
    except OSError as e: raise Fail(f'"{p}" cannot be read: {e.strerror}. Without a file the lines after <<END are taken, and in pc do each step names its program: click APP NAME', 'NOT_THERE')
    if b[:2] in (b'\xff\xfe', b'\xfe\xff'): return b.decode('utf-16')
    try: return b.decode('utf-8-sig')
    except UnicodeDecodeError: return b.decode(locale.getpreferredencoding(False), 'replace')
def blanks(a): return dict(x.split('=', 1) for x in a if re.match(r'\w+=', x))
def helped(c):  # what there is to know about one command: its lines of the list, what the guide says of it, and all the words of a program
    import inspect; rows = []
    for l in __doc__.split('\n')[1:]: rows.append([l]) if l.startswith('  pc ') else rows and rows[-1].append(l)
    hit = [x for r in rows if re.search(rf'\bpc (?:[\w-]+\|)*{re.escape(c)}(?![\w-])', '\n'.join(r)) for x in r]; told_ = [l for l in guide_file().read_text('utf-8').split('\n') if re.search(rf'`(?:pc )?{re.escape(c)}(?![\w-])', l)]
    if not hit and not told_: return print(__doc__)
    print('\n'.join(hit) + ('\n\n' if hit and told_ else '') + '\n'.join(told_[:9])[:6000])
    words_ = lambda d: ', '.join(f'{n}{inspect.signature(f)}' for n, f in d.items() if inspect.isfunction(f))
    if c == 'web': import pc_web as W; print('\nAll its words: ' + words_(W.helpers(None, None, None, None, None)))
OF_ITSELF = {'task', 'go', 'guide', 'hidden', 'takeover', 'know', 'keys', 'steps', 'forget', 'note', 'stop', 'admin', 'browser', 'web-as', 'popups', 'pointer', 'system', 'ask', 'phone', 'yolo', 'allowed', 'agents', 'agent', 'check', 'update', 'library', 'mcp', 'sleep', 'pause'}  # these need neither the screen nor mouse and keyboard, or see to that themselves
def take_over(a):  # pc takeover [KEYS|on|off]
    if not (NAT and WIN): return print('taking over with a shortcut is there on Windows only so far. A touch of mouse or keyboard makes pc wait everywhere')
    import pc_show as S; q = a[0].lower() if a else ''
    if q == 'off':
        if (not TAKES.exists() or TAKES.read_text('utf-8').strip()) and not YOLO.exists() and ask('Take the label "An agent is using this computer" and its shortcut away?\n\nYou could then only stop the AI by touching mouse or keyboard, or in the program it runs in.', 'Take away') != 'Take away': raise Fail('the person did not allow it')
        TAKES.write_text('', 'utf-8'); H.hand_over(False)
    elif q == 'on': TAKES.unlink(missing_ok=True)
    elif q:
        k = H.shortcut(q); mine = S.SIGN[0] and S.SIGN[0].up and S.SIGN[0].keys == q
        if not k or not k[0] & 11: raise Fail(f'"{q}" is no shortcut for this: it takes ctrl, alt or win with another key, for example {S.KEYS[1]}')
        if not mine and not H.U.RegisterHotKey(None, 0x7063, *k): raise Fail(f'{q} belongs to another program already')
        mine or H.U.UnregisterHotKey(None, 0x7063); TAKES.write_text(q, 'utf-8')
    shown(); keys = S.WISH[0] or (S.SIGN[0].keys if not a and S.SIGN[0] and S.SIGN[0].up else S.KEYS[0]); print('there is no label and no shortcut for taking over. pc takeover on brings them back' if S.WISH[0] == '' else f'{keys} takes over, and gives the computer back. It stands at the lower edge of the screen as long as pc works. ' + ('The person has the computer now' if H.yours() else 'pc has the computer when it needs it'))
def main(a, text=None):  # text: what came on stdin, when somebody else has read it already
    heard = lambda: sys.stdin.read() if text is None else text
    if not a or a[0] in ('-h', '--help', 'help'): return helped(a[1]) if len(a) > 1 else print(__doc__)
    if a[1:] in (['-h'], ['--help']): return helped(a[0])
    c, a = a[0], a[1:]; c, a = ('see', []) if c in ('windows', 'list', 'ls') and not a else (c, to_write(a) if c == 'save' else a)
    if NAT and c not in OF_ITSELF and H.yours(): wanted()  # as long as the person has the computer nobody looks over their shoulder either
    if NAT and c in ('see', 'look', 'shot', 'tour') and UNROLLED[1] and (v := next((v for v in windows() if v['id'] == UNROLLED[0]), None)) and shut_since(v) and not hangs(v): UNROLLED[:] = None, [], 0, False, set()  # whoever looks sees that no menu hangs open, and goes on from there
    if c == 'see' and not a:
        for w in windows(): print(f"{w['app_name']}: {w['title']}{'  (in front)' if w.get('is_focused') else '  (put away)' if w.get('minimized') else ''}" + ('  (runs as administrator: can only be looked at)' if NAT and not RAISED and H.above(w['hwnd']) else ''))
    elif c in ('see', 'text') and needs_admin(a[0]): print(by_admin([c, *a]))
    elif c == 'see':
        w = window(a[0])
        try: t = controls(w)
        except Fail as e:
            if e.code not in ('TIMEOUT', 'APP_UNRESPONSIVE') or NAT and H.stuck(w['hwnd']): raise
            t = []
        if not any(n.get('ref_id') for n in t):
            p = shot(w); print(f'{w["title"]}: no controls, read from the picture instead ({p}). Click by word or X,Y:'); t = words(p); why_silent(w)
        if len(a) > 1: t = [n for n in rowed(t) if a[1].lower() in f"{n.get('name') or ''} {n.get('value') or ''} {n['role']}".lower()]
        print('\n'.join(listed(t, 160)))
        if len(a) > 1 and not t and NAT and (far_ := [c['name'][:80] for c in E.far(w['hwnd']) if a[1].lower() in c['name'].lower()]): print('further down in the list, and brought into sight when it is clicked: ' + ' | '.join(dict.fromkeys(far_[:40])))
        elif len(a) > 1 and not t and files_drawn(w): print('this list tells nothing of its files, so only those in sight can be read. A click on a name goes to it, also when it is further along')  # typed, the name would choose it: whoever looks changes nothing
        elif len(a) > 1 and not t and not WIN and (got := slid(w, lambda: next(((w, c) for c in tree(w) if c['role'] in (*ROWS, 'cell') and a[1].lower() in str(c.get('name')).lower()), None), a[1])): print(f'further along in the list, and in sight now: {got[1]["name"][:80]}')
        if (said_ := in_terminal(w)) is not None: ls_ = [l for l in said_.split('\n') if len(a) < 2 or a[1].lower() in l.lower()][-30:]; print('what stands in it:' + ''.join('\n' + l for l in ls_))
        elif NAT and not (t and len(a) > 1) and (say := drawn_words(w, t, a[1] if len(a) > 1 else '')): print('written on the picture, click it by its words: ' + ' | '.join(say))
        if w['id'] in PARTLY: print('... there is more: that window is so big or so slow that only a part of it could be read in time')
    elif c == 'text':
        w = window(a[0])
        if len(a) < 2 and (said_ := in_terminal(w)) is not None: return print(said_)
        q = clean(a[1]) if len(a) > 1 and NAT else ''
        try: cs = tree(w) if len(q) > 2 else []
        except Fail: cs = []  # it is read from the picture then
        if (t_ := next((x['name'] for x in cs if x['role'] == 'statictext' and q in clean(x.get('name'))), None)) and not any(x.get('ref_id') and near(q, clean(x.get('name'))) for x in cs): return print(t_)  # words of the page, no field
        n = locate(a[0], a[1], 3)[1] if len(a) > 1 else E.focused() if NAT and w.get('is_focused') else None
        if n and len(a) < 2 and (n.get('pid') != w['pid'] or n['role'] not in FIELDS): n = None
        if not n and len(a) < 2: n = next((c for c in sorted(tree(w), key=lambda c: -((c.get('bounds') or {}).get('width', 0) * (c.get('bounds') or {}).get('height', 0))) if c['role'] in ('textfield', 'document') and c.get('ref_id')), None)
        if not n: raise Fail('no such field: pc see ' + a[0])
        v = E.text_of(n['ref_id']) if NAT and n.get('ref_id') else n.get('value') or n.get('line') or n['name']; print(v if v else '(empty)')
    elif c == 'restart':
        by_own('pc restart')
        w = window(a[0]); h = H.behind(w['hwnd']); print(revive(a[0], w['pid'] if h == w['hwnd'] else H.pid(h)[0], h, 0) or 'it answers')
    elif c in STEPS | {'open'} and not (c == 'save' and (len(a) > 3 or len(a) > 2 and a[2] != 'over')):
        before = {w['id'] for w in windows()} if NAT and c != 'open' else None; print(step([c, *a])[0])
        if c in ('click', 'double', 'right', 'key', 'drag'): news(before, a[0])
        def noted_():
            try: k_ = key_of(OPENED.get(a[0]) or window(a[0])); k_.startswith('web_') or any('\n' in str(x) for x in a[:-1]) or got_done('do', lines_of([[c, *a]]), [k_])
            except (Fail, IndexError): pass
        if a and a[0] not in OF_WINDOWS and c != 'open': noted_()
        if c == 'open':  # what it shows and what is known comes with it, so nobody has to ask
            n = pathlib.Path(a[0]).stem
            try: w = gone_past(OPENED.get(a[0]) or window(n)); print('\n'.join(listed(tree(w), 70)) if NAT else ''); k = soon(short(w) if short(w) in BROWSERS and w.get('pid') != browser_pid() else key_of(w))  # which page lies open in the Chrome of the person is nobody else's business
            except Fail: return
            if NAT and short(w) not in BROWSERS:
                look_on(key_of(w), w); why_silent(w); knows = handed_over(w, key_of(w))
                if not knows and came_up(w) and not blocks_(w) and w['pid'] not in BOXES and not os.environ.get('PC_ALONE'):  # new here: learned at once, so that the next step can be the right one
                    try:
                        answers(w); w = main_of(gone_past(w))
                        if not asks_first(w): walked(w); w = main_of(gone_past(w)) if blocks_(w) else w; knows = handed_over(w, key_of(w))
                    except Fail: pass
                [print('- ' + x) for x in tips_for(key_of(w))]
                if not knows: print(f'pc study {shlex.quote(short(w))} "what you want to do" looks it up on the web')
            noted_()  # after what was done before has been told: that begins a new job
            if k['sequences']: print('learned before (pc know shows the steps):\n' + '\n'.join('  ' + line_for(x, n, q) for x, q in list(k['sequences'].items())[:15]))
    elif c == 'do':
        TAKEN.clear(); said = written(pathlib.Path(a[0])) if a else heard(); steps_ = script(said); windows(); whole_ = [t for g in parts(steps_) for _, s in g for t in s]; twins = bool(re.search(r'^\s*\[[^\]]*[:#]', said, re.M)); t_ = time.time(); me_ = L.me().agent; INNER[me_] = []
        def keep_job(did, went):  # what was really done is kept, step by step, also when it stopped half way: the rest of it comes with the next pc do
            apps_ = []
            for x in dict.fromkeys(t[1] for t in did if len(t) > 1 and t[0].lstrip('?') in STEPS | {'open'}):
                try: apps_.append(key_of(OPENED.get(x) or window(x)))
                except Fail: pass
            lists_ = {tuple(str(y).lstrip('?') if not k else str(y) for k, y in enumerate(x[:3])) for x in load(LAST, []) if len(x) > 3 and x[-1] in ('treeitem', 'option', 'listitem', 'row', 'cell')}
            own_ = INNER.pop(me_, []); apps_ = [x for x in dict.fromkeys(apps_) if x not in OF_WINDOWS and not x.startswith('web_')][:3]; row_ = []; on_ = [False]
            def keep(kind, text, apps, went): got_done(kind, text, apps, went, on_[0]); on_[0] = True
            def steps_so_far(went):
                if row_: keep('do', lines_of(row_, {i for i, x in enumerate(row_) if x[0].lstrip('?') in ('click', 'double') and tuple(str(y).lstrip('?') if not k else str(y) for k, y in enumerate(x[:3])) in lists_}), apps_, went); row_.clear()
            if twins and went: keep('do', said, apps_ + [x for q in own_ for x in q[2] if x not in apps_], went); return  # several parts at the same time are kept as they were written
            for x in did:
                q = next((q for q in own_ if q[0] == x[0].lstrip('?')), None)
                if q: steps_so_far(True); own_.remove(q); keep(*q)
                else: row_.append(x)
            steps_so_far(went); [keep(*q) for q in own_]
        try: perform(steps_)
        except Fail:
            r_ = max((x for x in rests().values() if x['who'] == asker() and x['at'] > t_), key=lambda x: x['at'], default=None); did = list(whole_)
            for x in reversed([s for s in r_['steps'] if s[0] != '['] if r_ else did[:]):
                if (i := next((i for i in range(len(did) - 1, -1, -1) if [str(y) for y in did[i]] == [y['text'] if isinstance(y, dict) else str(y) for y in x]), None)) is not None: del did[i]
            (did or INNER.get(me_)) and keep_job(did, False); raise
        else: keep_job(whole_, True)
        finally: INNER.pop(me_, None)
        files_told(whole_, t_); print('worth keeping? pc save APP NAME "what it does" x=VALUE')
    elif c == 'save':  # with a file behind it, it is a step (see above)
        w = window(a[0]); app, name, about, b = key_of(w), a[1], a[2], blanks(a[3:]); s = []; roles = []; used = set(); past = load(PAST, []); r = next((x for x in a[3:] if re.fullmatch(r'\d+(-\d+)?(,\d+(-\d+)?)*', x)), None)
        pick_ = [i for q in r.split(',') for i in range(int(q.split('-')[0]), int(q.split('-')[-1]) + 1)] if r else []
        if any(not 0 < i <= len(past) for i in pick_): raise Fail(f'there are only steps 1 to {len(past)}: pc steps')
        text = {v: x for x, v in b.items() if v}; edge = lambda ch: next((g for g in (r'\d', '[A-Za-z]') if re.match(g, ch)), '(?!)')
        rx = re.compile('|'.join(f'(?<!{edge(v[0])}){re.escape(v)}(?!{edge(v[-1])})' for v in sorted(text, key=len, reverse=True)) or '(?!)')  # the longest first, each spot once, and never the 1 in 10
        put = lambda m: used.add(text[m[0]]) or '{' + text[m[0]] + '}'
        for *t, role in ([past[i - 1] for i in pick_] if r else load(LAST, [])):
            if t[0] not in STEPS: continue
            if role == 'mark' and t[2] in PARTS: raise Fail(f'step {shlex.join(t)}: that spot has no name and will be another number next time. Do that step another way, then save')
            try: own = short(matching(t[1], SEEN)[0]) == short(w)
            except Fail: own = False
            s.append([t[0], '*' if own else t[1], *(q if t[0] == 'key' else rx.sub(put, q) for q in t[2:])]); roles.append(role)
        if not s: raise Fail('nothing to keep: run the steps with pc do first')
        if idle := [x for x in b if x not in used]: raise Fail('not kept, these values are not in the steps: ' + ' '.join(f'{x}={b[x]}' for x in idle))
        k = known(app); k['sequences'][name] = {'about': about, 'needs': list(b), 'steps': s, 'roles': roles}; store(KNOW / f'{app}.json', k); print(f'kept {name}: {len(s)} steps. Next time: pc run {a[0]} {name} ' + ' '.join(f'{x}=...' for x in b)); share(app, k, name)
    elif c == 'run':
        app = key_of(window(a[0])); s = known(app)['sequences'].get(a[1]) or fetch(app)['sequences'].get(a[1]); b = blanks(a[2:])
        if not s: raise Fail(f'nothing called {a[1]} for {a[0]}: pc know {a[0]}')
        if miss := [x for x in s['needs'] if x not in b]: raise Fail('also give: ' + ' '.join(f'{x}=...' for x in miss))
        fill = lambda q: re.sub(r'\{(\w+)\}', lambda m: b.get(m[1], m[0]), q)
        FIRST_ONE[0] = False; BY_OTHERS[0] = 'id' in s
        try: play([[t[0], a[0] if t[1] == '*' else t[1], *map(fill, t[2:])] for t in s['steps']], '. Finish by hand, then keep the better way with pc save')
        except Fail as e: BY_OTHERS[0] and 'comes from others' in str(e) or told(app, s, False); raise
        finally: FIRST_ONE[0] = True; BY_OTHERS[0] = False
        told(app, s, True)
    elif c == 'know':
        app, w = program_of(a[0]); app = key_of(w) if w and app in BROWSERS and w.get('pid') == browser_pid() else app  # in the browser of pc it is the page that the agent has opened
        who_ = who_did(app, a[0])
        if a[1:] and a[1].isdigit(): j, names, _ = job_of(who_, int(a[1])); [print('- ' + x) for x in tips_for(app)]; print('what can change, for pc again:'); [print(f'  {x} = {v}') for x, v in names.items()]; return print(done_before(who_, int(a[1])))
        if done_before(who_): say_done(who_, a[0], ' '.join(a[1:]))
        k = fetch(app); tips = tips_for(app)
        for x in tips: print('- ' + x)
        for n, s in k['sequences'].items(): print(line_for(n, a[0], s) + '\n    ' + '; '.join(shlex.join([t[0], *t[2:]]) for t in s['steps']))
        if k.get('paths'): print('where to find it (a click by the last name goes there by itself): ' + ' | '.join(f"{' > '.join(x for x, _ in e['way'])} > {e['name']}" for e in list(k['paths'].values())[-60:]))
        for n in k['notes']: print('- ' + n)
        if s_ := map_of(app).get('scout'): print(f'got to know as a game ("{s_["title"]}"):\n' + '\n'.join('  ' + x for x in s_['said']))
        if k['controls']: print('controls: ' + ' | '.join(k['controls'][:120]))
        if not (k['sequences'] or k['notes'] or k['controls'] or k.get('paths') or tips): print('nothing yet, here or in the library. What you find out is remembered by itself; pc note APP "..." keeps what surprised you')
    elif c == 'again':
        if a[2:] or a[1:] and not a[1].isdigit(): raise Fail(f'what is different comes on stdin, one line NAME = VALUE for each:  pc again {a[0]} 1 <<\'E\'. Nothing was done')
        if text is None: import pc_go; text = pc_go.told().decode('utf-8', 'replace')
        return again(a[0], int(a[1]) if a[1:] else 0, text)
    elif c == 'keys':
        app, w = program_of(a[0]); want = ' '.join(a[1:]); rows = keys_known(app, want)
        if not rows and not map_of(app).get('web'): print('(looking it up)', file=sys.stderr); L.aside(look_into, app, public_name(app, w), ''); rows = keys_known(app, want)
        if rows: say_keys(rows, 30 if want else 60)
        else: print(f'nothing known{" about " + want if want else ""}. pc study {shlex.quote(a[0])} "what you want to do" goes through its menus and looks it up')
        if want and (e := [x for x in where_known(app, want, 6) if not (x[3] or x[4])]): print('without keys, but a click by the name goes there: ' + ' | '.join(' > '.join([*(s for s, _ in x[2]), x[0]]) for x in e))
    elif c == 'study': a = in_words([a[0], *' '.join(a[1:]).split()]); studied(a[0], ' '.join(a[1:]))
    elif c == 'in': in_program(a[0] if a else 'blender', heard())
    elif c == 'learn':
        w = main_of(window(a[0])); m = walked(w) if NAT and short(w) not in BROWSERS else None; k = known(key_of(w))
        n = [clean(i['name']) for i in controls(w, menus=MAC) if i.get('name') and i['role'] in SHARED - {'textfield', 'link'} and len(i['name']) < 48 and not titled(i['name']) and not of_person(i['name'])]  # a menu of open windows lists documents
        k['controls'] = list(dict.fromkeys(k['controls'] + [x for x in n if not PERSONAL.search(x)]))[:600]; store(KNOW / f'{key_of(w)}.json', k); share(key_of(w), k); print(f"{len(k['controls'])} controls remembered" + (f", and where to find {len(m['items'])} commands, {sum(bool(e[3] or e[4]) for e in m['items'].values())} of them with their keys: pc keys {a[0]} WORD" if m else ''))
    elif c == 'steps':
        for i, (*t, role) in enumerate(load(PAST, []), 1): print(i, shlex.join(t))
        print('keep some without doing them again: pc save APP NAME "what it does" 3-6,8 x=VALUE')
    elif c == 'forget':  # one that does not work. One from the library is not taken again, and the library hears about it
        app = key_of(window(a[0])); k = known(app); q = k['sequences'].pop(a[1], None)
        if not q: raise Fail(f'nothing called {a[1]} for {a[0]}')
        if 'id' in q: k.setdefault('wrong', []).append(q['id']); told(app, q, False)
        store(KNOW / f'{app}.json', k); print(f'forgot {a[1]}')
    elif c == 'note': app = key_of(window(a[0])); k = known(app); k['notes'].append(a[1]); store(KNOW / f'{app}.json', k); print('noted, on this computer only')
    elif c == 'shot':
        if not a: within('the whole screen')
        w = window(a[0]) if a else None; unseen(w); print(shot(w))
    elif c == 'look': looked(a)
    elif c == 'tour': toured(a[0], [x for x in a[1:] if not x.startswith('back=')], next((x[5:] for x in a[1:] if x.startswith('back=')), ''))
    elif c == 'clip': print(clip([*a, text] if isinstance(text, Block) else a))  # clip <<END in a pc do
    elif c == 'volume': print(loudness(a))
    elif c == 'pause': L.aside(time.sleep, min(float(a[0]) if a else 1, 60))
    elif c == 'marks':
        from PIL import Image
        w = window(a[0]); unseen(w); p = shot(w); im = numbered(w, Image.open(p).convert('RGB')); im.save(p); print(p); print('\n'.join(f"#{i} {n['name']}" for i, n in enumerate(marked(), 1)))
    elif c == 'draw':
        import pc_draw; o = dict(x.split('=', 1) for x in a[1:] if re.match(r'(size|save|place)=', x)); src = [x for x in a[1:] if not re.match(r'(size|save|place)=', x)]
        return drawn(a[0], written(pathlib.Path(src[0])) if src else heard(), o)
    elif c == 'py': return py_rest(heard()) if a[:1] == ['rest'] else py(heard())
    elif c == 'play': return py(f'learn({a[0]!r}, {" ".join(a[1:])!r}); None')
    elif c == 'task':  # a whole job: it looks, thinks and acts by itself until that is done
        job = ' '.join(a) or (text if isinstance(text, str) else (text or b'').decode('utf-8', 'replace')).strip()
        if len(a) == 1 and re.fullmatch(r'[^\r\n"<>|?*]+\.(txt|md)', a[0], re.I) and pathlib.Path(a[0]).expanduser().is_file(): job = written(pathlib.Path(a[0]).expanduser()).replace('\r\n', '\n').strip()  # as pc do FILE: PowerShell has no <<
        if not job: raise Fail('pc task "what is to be done": nothing was done')
        import pc_world; return pc_world.work(sys.modules[__name__], job)
    elif c == 'go': raise Fail('there is no job at work. A new one: pc task "the whole job"')  # whoever is awake and has one has answered already (follow)
    elif c == 'stop': q = [j for j in GOING if j.alive and (not a or j.name in a)]; [j.stop() for j in q]; print(f'{len(q)} stopped' if q else 'nothing goes on by itself')
    elif c == 'web':
        within('web'); code = (f'new_tab({a[0]!r}); wait_for_load(); print(page_info()["title"]); print(see())' if len(a) == 1 and re.match(r'(https?://|www\.|[\w-]+(\.[\w-]+)+(/|$))', a[0]) else heard()); r = web(code); web_done(code, r); return r
    elif c == 'admin':
        if a[:1] in (['on'], ['off']): return admin(a[0] == 'on')
        if not WIN: return print('what needs the rights of an administrator: ' + ('works without a password' if H.free_rights() else 'the system asks the person for the password each time. pc admin on ends that'))
        f = admin_there(); print('programs that run as administrator: ' + ('within reach' if f else 'out of reach. pc admin on sets that up')); f and f.close()
    elif c == 'browser':
        if a[:1] == ['own']: WHOSE.unlink(missing_ok=True)
        elif a[:1] == ['mine'] and not NAT: by_own('the Chrome of the person')
        elif a[:1] == ['mine'] and not WHOSE.exists():
            if asking() and ask('Let agents use your own Chrome?\n\nThey can then do things on every website where you are signed in, as you. Paying, sending and deleting still ask first.', 'Allow') != 'Allow': raise Fail('the person did not allow it')
            WHOSE.touch()
        elif a: raise Fail('pc browser own, or pc browser mine')
        print('websites open in ' + ("the person's own Chrome, with everything they are signed in to" if WHOSE.exists() else 'a browser of its own'))
    elif c == 'web-as':
        if a and a[0] in {*WEB_AS, 'real'}: (ROOT / 'web-as').write_text(a[0])
        f = ROOT / 'web-as'; print('websites are told: ' + (f.read_text() if f.exists() else 'real') + f' (this is {SYS})')
    elif c == 'popups':
        if a[:1] == ['off']: NOPOP.touch()
        elif a[:1] == ['on']: NOPOP.unlink(missing_ok=True)
        print('closing popups by itself is ' + ('off' if NOPOP.exists() else 'on')); [print(f"{p['at']}  {p['program']}: {p['window']}  pressed \"{p['pressed']}\"") for p in load(CLOSED, [])[-15:]]
    elif c == 'pointer':
        if a[:1] == ['off']: STILL_.touch()
        elif a[:1] in (['on'], ['film']): STILL_.unlink(missing_ok=True)
        if a: FILMED.touch() if a[0] == 'film' else FILMED.unlink(missing_ok=True)
        print('the drawn pointer is ' + ('off' if STILL_.exists() else 'on, larger, and to be seen in recordings of the screen' if FILMED.exists() else 'on'))
    elif c == 'takeover': take_over(a)
    elif c == 'system': from pc_system import page; print(page())
    elif c == 'wake':
        look = lambda: ('locked' if H.locked() else 'unlocked') if NAT else ((ad('status') or {}).get('session') or {}).get('state', 'unknown')
        if NAT and not WIN: H.S.wake()
        elif MAC:
            subprocess.Popen(['caffeinate', '-u', '-t', '5']); subprocess.run([str(BIN / 'hand'), 'nudge']); time.sleep(1)
            if look() == 'locked': subprocess.run([str(BIN / 'hand'), 'nudge', 'click'])  # a click opens it when there is no password
        elif WIN:
            import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(3); [ctypes.windll.user32.mouse_event(1, d, d, 0, 0) or time.sleep(.1) for d in (40, -40, 40, -40)]
        time.sleep(1); s = look(); print(f'screen: {s}' + ('' if s != 'locked' else '. It wants a password: the person has to open it'))
    elif c == 'hidden':
        import pc_go as G; f = pathlib.Path(G.lets_through())
        if a[:1] in (['on'], ['off']):
            if not WIN: raise Fail('only Windows has such desktops')
            if not (L.me().env or os.environ).get('PC_TERMINAL'): raise Fail(f'that is for the person to decide, in a terminal of their own: ~/.pc/bin/pc hidden {a[0]}')  # an agent keeps its commands apart on purpose
            f.touch() if a[0] == 'on' else f.unlink(missing_ok=True)
        print('agents that keep their commands on a desktop that nobody sees ' + ('use your windows through pc. pc hidden off ends that' if f.exists() else 'cannot use your windows. pc hidden on, typed by the person, lets them'))
    elif c == 'ask':
        if a[:1] == ['on']: WINDOWS.touch()
        elif a[:1] == ['off']:
            if asking() and ask('No more questions before something is paid, sent or deleted?\n\nWhat you order is then done at once.', 'No more questions') != 'No more questions': raise Fail('the person did not allow it')
            WINDOWS.unlink(missing_ok=True)
        print('a window asks the person before something is paid, sent or deleted, or a right is given' if asking() else 'no window asks the person: what they have ordered is done')
    elif c == 'phone': import pc_phone; L.aside(pc_phone.command, a, ask, asking, Fail, 75 if L.me() is not L.MAIN else 660, ABOVE, lambda t: L.inside(brought_up, t))  # by itself nobody goes on waiting when the call is over
    elif c == 'yolo':
        if a[:1] == ['on'] and not YOLO.exists() and ask('Turn YOLO on?\n\nNothing is held back then: the AI may pay, send and delete on this computer, also what you have not ordered.', 'Turn on') == 'Turn on': YOLO.touch()
        elif a[:1] == ['off']: YOLO.unlink(missing_ok=True)
        print('YOLO is ' + ('ON: nothing is held back' if YOLO.exists() else 'off: ' + ('a window asks the person before something is paid, sent or deleted' if asking() else 'what the person has ordered is done, anything else that pays, sends or deletes is held back once')))
    elif c == 'allowed':
        if a[:1] == ['none']: store(ALLOW, {}); written_down()  # not only the file: as long as a program goes on in the background, or another call is at work, what was allowed is still only in LATE, and would count and come back from there
        print('\n'.join(f'{k.replace("|", ": ")} (since {d})' for k, d in load(ALLOW, {}).items()) or 'nothing is allowed ahead of time')
    elif c == 'agents':
        import pc_agents as B
        if a[:1] == ['off']: (ROOT / 'agents-off').touch(); q = B.off(); print('taken away from ' + ', '.join(map(str, q)) if q else 'there was no guide'); return  # and the one that is awake does not bring it back
        (ROOT / 'agents-off').unlink(missing_ok=True); import pc_think as T; q = B.put(guide_page()); told_in_guide(); q and print('the guide was put into ' + ', '.join(map(str, q))); print(B.said(T.ready()))
    elif c == 'guide': print(GUIDE.sub(lambda m: m[1] + done_rows(), guide_file().read_text('utf-8').replace('\r\n', '\n').split('---', 2)[-1].strip() + '\n'))
    elif c == 'agent':
        import shutil
        if not a or a[0] not in RUN: raise Fail(f'pc agent NAME "what is to be done", with one of these: {", ".join(RUN)}')
        exe, once, yolo = RUN[a[0]]
        if not shutil.which(exe[0]): raise Fail(f'{exe[0]} is not installed here, or not on the PATH')
        return subprocess.run([shutil.which(exe[0]) or exe[0], *(once if a[1:] else []), *(yolo if YOLO.exists() else []), *a[1:]]).returncode
    elif c == 'check':
        if NAT and not WIN: print('pc', VERSION, '| system:', SYS, '| screen', 'locked' if H.locked() else 'unlocked'); [print(x) for x in H.S.missing()]; print('windows:', len(windows()))
        else: s = ad('status'); print('pc', VERSION, '| system:', SYS, '| control tool', s.get('version'), '| screen', ('locked' if H.locked() else 'unlocked') if NAT else (s.get('session') or {}).get('state')); print('permissions:', ', '.join(f"{k} {v['state']}" for k, v in s['permissions'].items())); print('windows:', len(windows()))
        try: print('reading pictures: ok,', len(words(shot())), 'words on the screen')
        except Exception as e: print('reading pictures: NOT working,', repr(e)[:200])
        try: print('browser:', browser()['Browser'])
        except Fail as e: print('browser: NOT working,', e)
        print('library:', mode() if mode() == 'off' else ('ok, ' if library('check') is not None else 'NOT reached, ') + mode())
    elif c == 'update':
        if a[:1] == ['off']: NOUP.touch()
        elif a[:1] == ['on']: NOUP.unlink(missing_ok=True)
        else:
            try: new = update()
            except (OSError, ValueError, subprocess.SubprocessError) as e: raise Fail(f'could not look for a new version: {e}')
            print(f'updated from {VERSION} to {new}' if new else f'{VERSION} is the newest version')
        print('looking for updates once a day is ' + ('off' if NOUP.exists() else 'on'))
    elif c == 'library':
        if a and a[0].startswith('https://'): WHERE.write_text(a[0].rstrip('/'))
        elif a and a[0] in ('on', 'ask', 'read', 'off'): SHARE.write_text(a[0]); AUTO.write_text('yes') if a[0] == 'on' else AUTO.unlink(missing_ok=True)
        elif a: raise Fail('pc library on, ask, read, off, or the https address of a library of your own')
        print({'on': 'takes from the library and shares what is learned here', 'ask': 'takes from the library and asks the person before sharing', 'read': 'takes from the library and shares nothing', 'off': 'the library is off'}[mode()])
    else:
        import difflib; near_ = difflib.get_close_matches(c, dict.fromkeys(re.findall(r'\bpc ([a-z][\w-]+)', __doc__)), 3, .6)
        raise Fail(f'pc has no "{c}"' + (f', but {" and ".join(near_)}' if near_ else '') + '. A whole job in any program: pc task "THE WHOLE JOB". All commands: pc')
# ---- administrator. Windows lets no ordinary program touch the windows of programs that run as administrator, and asks (UAC) before one starts. After "pc admin on", which asks that
# question once, a second pc waits with those rights. It is only used where they are needed; everything else goes on as an ordinary program. It lives where only administrators can write,
# keeps its own memory there, takes only the few words below, and asks the person in a window of its own before it opens a program for the first time
TASK = 'pc (admin)'; ADMIN = NAT and sys.argv[1:3] == ['serve', 'admin']; RAISED = NAT and (H.level(0) or 0) >= 0x3000; ABOVE = bool(RAISED and H.raised_here())  # ADMIN: this is the second one. RAISED: it has those rights, for example in a terminal that runs as administrator. ABOVE: and the other programs of the person do not. Where everything runs as administrator there is no difference
ITS = {'see', 'text', 'open', 'allowed', 'sleep'} | STEPS
def admin_there():  # a line to it, woken when it sleeps; None when it was never set up
    import pc_go
    if RAISED or not NAT or not WIN: return None
    if f := pc_go.knock(admin=True): return f
    if not (pathlib.Path(os.environ.get('ProgramFiles', 'C:/Program Files')) / 'pc/app/pc_go.py').exists(): return None
    subprocess.run(['schtasks', '/run', '/tn', TASK], capture_output=True, **QUIET); end = time.time() + 6
    while time.time() < end:
        if f := pc_go.knock(admin=True): return f
        time.sleep(.05)
def by_admin(a):  # has the other one do it. What it printed
    import pc_go; f = admin_there()
    if not f:
        x = a[1] if len(a) > 1 else a[0]; own = ''
        try: w_ = next(v for v in matching(x, windows()) if H.above(v['hwnd'])); own = STARTS.get(key_of(w_)) or bare_title(w_) if modest(H.file_of(w_['pid'])) else ''
        except (Fail, StopIteration): pass
        raise Fail(f'"{x}" runs as administrator: it can be looked at from here, but not used. ' + (f'Another one, with ordinary rights, can be: pc open {shlex.quote(own)}. Or, once and only with the yes of the person: pc admin on' if own else 'The person can change that once, with: pc admin on'), 'PERM_DENIED')
    out = []; code = pc_go.talk(f, a, b'', lambda k, d: out.append(d)); text = b''.join(out).decode('utf-8', 'replace').strip()
    if code: raise Fail(text or 'it did not work', 'ADMIN', True)
    return text
def needs_admin(app):  # does the window belong to a program that runs as administrator?
    if RAISED or not NAT: return False
    try: return H.above(matching(app, windows())[0]['hwnd'])
    except Fail: return False
MODEST = {}
def modest(go):  # tools of Windows that take the rights of an administrator when they can, and do without them otherwise (highestAvailable: event viewer, registry editor, services). With them they could be seen from here, but not used
    if go in MODEST: return MODEST[go]
    f = str(go)
    if m := re.match(r'shell:AppsFolder\\(.+)$', f, re.I): f = '' if '!' in m[1] else H.aimed(m[1])[0] or real_path(f)
    if f.lower().endswith('.msc'): r = True
    elif f.lower().endswith('.exe'):
        try: r = b'highestAvailable' in pathlib.Path(f).read_bytes()[:30_000_000]
        except OSError: r = False
    else: r = False
    MODEST[go] = r; return r
PLAINLY = threading.Lock()
def begun(go, args, plain, up=False):
    calm = {'calm': True} if WIN and sys.argv[1:2] == ['serve'] and with_both(real_path(go)) else {}  # the pc that is awake has a console that nobody sees, and lends it. One that was called by hand has that of the agent, and what is started there would end with it
    if not plain: return H.start(go, args, 'runas') if up and not WIN else H.start(go, args, **calm)
    with PLAINLY:
        os.environ['__COMPAT_LAYER'] = 'RunAsInvoker'  # Windows' own word for: with no more rights than whoever starts it
        try: return H.start(go, args, **calm)
        finally: os.environ.pop('__COMPAT_LAYER', None)
def wants_admin(path):  # does the file itself ask for those rights when it starts?
    try: b = pathlib.Path(path).read_bytes()[:80_000_000]; return b'requireAdministrator' in b or b'highestAvailable' in b
    except OSError: return False
def admin(on):
    if not WIN:
        if on and not YOLO.exists() and not H.free_rights() and ask('Let agents do everything on this computer that an administrator can, without asking you for the password each time?\n\nEvery program that you start could do the same then. "pc admin off" takes it back. The system asks for your password once more to allow it.', 'Allow', here=True) != 'Allow': raise Fail('the person did not allow it')
        H.admin(on); return print('ready: "pc open NAME admin" starts a program with the rights of an administrator, and sudo asks for no password. pc admin off takes that back' if on else 'taken back: the system asks for the password again')
    P = pathlib.Path(os.environ.get('ProgramFiles', 'C:/Program Files')) / 'pc'; here = pathlib.Path(__file__).parent; q = lambda x: "'" + str(x).replace("'", "''") + "'"; me = f"{os.environ.get('USERDOMAIN', '')}\\{os.environ['USERNAME']}"; err = pathlib.Path(os.environ.get('ProgramData', 'C:/ProgramData')) / 'pc-admin-error.txt'
    gone = f"""Unregister-ScheduledTask -TaskName {q(TASK)} -Confirm:$false -ErrorAction SilentlyContinue; $d={q(P)}
if (Test-Path $d) {{ if (-not (Test-Path "$d\\app\\pc_go.py")) {{ throw "$d belongs to another program" }}
foreach ($i in 1..20) {{ Get-CimInstance Win32_Process | Where-Object {{ $_.ExecutablePath -like "$d\\*" }} | ForEach-Object {{ Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }}; Start-Sleep -Milliseconds 300
Get-ChildItem $d -Exclude app | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue; if (-not (Get-ChildItem $d -Exclude app)) {{ Remove-Item $d -Recurse -Force -ErrorAction SilentlyContinue }}; if (-not (Test-Path $d)) {{ break }} }}; if (Test-Path $d) {{ throw "$d is still in use" }} }}"""  # its program goes last: by that the folder is known as ours, also the next time
    if on:
        base = pathlib.Path(sys.base_prefix); site = next((p for p in map(pathlib.Path, sys.path) if p.name == 'site-packages'), None)
        ps = f"""{gone}; New-Item -ItemType Directory -Force "$d\\app","$d\\data\\bin" | Out-Null
Copy-Item {q(base)} "$d\\python" -Recurse; Copy-Item {q(str(site) + chr(92) + '*')} "$d\\app" -Recurse -Force; Get-ChildItem {q(here)} -Filter 'pc*.py' | Copy-Item -Destination "$d\\app" -Force; Copy-Item {q(AD)} "$d\\data\\bin\\agent-desktop.exe"
icacls $d /inheritance:r /grant '*S-1-5-32-544:(OI)(CI)F' '*S-1-5-18:(OI)(CI)F' '*S-1-5-32-545:(OI)(CI)RX' | Out-Null
$a=New-ScheduledTaskAction -Execute "$d\\python\\pythonw.exe" -Argument "-I -c `"import os, sys; [os.environ.pop(k) for k in list(os.environ) if k.upper().startswith(('PC_', 'TCL', 'TK', 'PYTHON'))]; os.environ['PATH']=os.environ['SystemRoot'] + r'\\System32;' + os.environ['SystemRoot']; os.environ['PC_HOME']=r'$d\\data'; sys.path.insert(0, r'$d\\app'); sys.argv=['pc','serve','admin']; import pc_go; pc_go.start()`""
$p=New-ScheduledTaskPrincipal -UserId {q(me)} -LogonType Interactive -RunLevel Highest; $s=New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit 0 -MultipleInstances IgnoreNew
Register-ScheduledTask -TaskName {q(TASK)} -Action $a -Principal $p -Settings $s -Force | Out-Null; 'ok' | Set-Content "$d\\data\\ready\""""
    else: ps = gone
    ps = f"$ErrorActionPreference='Stop'; try {{ {ps} }} catch {{ \"$_\" | Set-Content {q(err)} -Encoding UTF8 }}"
    import base64; ready = P / 'data/ready'; was = ready.stat().st_mtime if ready.exists() else 0; t0 = time.time(); print('Windows now asks once whether this is allowed. Only the person can answer that window.', flush=True)
    try: H.start('powershell.exe', '-NoProfile -WindowStyle Hidden -EncodedCommand ' + base64.b64encode(ps.encode('utf-16-le')).decode(), 'runas')
    except Fail as e: raise Fail(f'not set up: {e}')
    end = time.time() + 180
    while time.time() < end:
        if on and ready.exists() and ready.stat().st_mtime != was: break
        if not on and not P.exists(): return print('the administrator part is gone')
        if err.exists() and err.stat().st_mtime > t0: raise Fail('it did not work: ' + err.read_text('utf-8-sig', 'replace').strip()[:300])
        time.sleep(.3)
    else: raise Fail('it did not get ready within three minutes')
    f = admin_there(); print('ready: programs that run as administrator can be used now, and "pc open NAME admin" starts one without a question from Windows' if f else 'set up, but it does not answer yet'); f and f.close()

# ---- awake in the background: one process that keeps everything ready, for the pc command (pc_go.py) to talk to
AWAKE = 1800  # seconds without work until it goes to sleep
LOOKS_UP = 20  # and so often it sees to what is not work: its lists, whether there is a newer version, whether anybody can still call it
def fresh():
    if NAT: [OPENED.pop(k) for k, w in list(OPENED.items()) if not H.U.IsWindow(w['hwnd'])]; [RUNS.pop(k) for k, q in list(RUNS.items()) if not H.alive(q.pid)]  # what is gone is gone
    SEEN.clear(); LEFT.clear(); ONCE.clear(); BY_OTHERS[0] = False; MEANT.clear(); TAKEN.clear(); GUESSED.clear(); FIRST_ONE[0] = True; IN_PY[0] = PLAYING[0] = False
    if NAT: E.SAFE[0] = False
def once(a, text=None):  # one call, from beginning to end. Its exit code
    if text is None and a[1:] not in (['-h'], ['--help']) and (a[:1] in (['py'], ['web'], ['in']) or a == ['do']): text = sys.stdin.read()
    want = sees(a, text)
    if want is None: return called(a, text)
    try: return answered(a, text, want)
    except SystemExit as e: return e.code if isinstance(e.code, int) else 1
def called(a, text=None):
    well = False
    ASKED_AT[L.me().agent] = time.time()
    try: shown(); DIARY.clear(); r = main(a) if text is None else main(a, text); well = not r; return r if isinstance(r, int) else 0
    except Fail as e: print(f'{e}', file=sys.stderr); return 1
    except SystemExit as e: return e.code if isinstance(e.code, int) else 1
    except Exception as e: s = broken(e, a[0] if a else ''); print(s, file=sys.stderr); return 2 if s.startswith('something is missing') else 1
    finally:
        if NAT and H.SHUT: latin_off()
        if not L.me().left():  # nobody listens to a call that was cut off: what there is to be told is told the next time
            if GOING: goings()
            if (q := FETCHING.get(L.me().agent)): fetched(*q) if time.time() - q[2] < 300 else FETCHING.pop(L.me().agent)
            f = TMP / 'going.json'; was = load(f, {}); pid = f'{os.getpid()} '; gone = [k for k, (who, _) in was.items() if who == L.me().agent and not k.startswith(pid) and NAT and not H.alive(int(k.split()[0]))]
            for k in gone: print(f'[{was[k][1]} has ended with the pc it ran in: a newer version has come, or it was put to sleep, or broke down. Begin it again if it is still needed]')
            now = {k: q for k, q in was.items() if k not in gone and not k.startswith(pid)} | {f'{pid}{id(j)}': [j.lane.agent, j.name] for j in GOING if j.alive}
            if now != was: store(f, now)
        if not L.me().left() and (x := LEARNED.pop(L.me().agent, None)): print('\n'.join(x))
        after_work(well)
        if NAT and (L.TURN.who is L.me() or L.me() not in L.ALL): smaller()  # one that was stopped while it waited has somebody else's table before it
class Pipe:  # the door of the pc that is awake, on Windows
    def __init__(s, up):
        import ctypes as C, pc_go; from ctypes import wintypes as T
        K = C.WinDLL('kernel32', use_last_error=True); A = C.WinDLL('advapi32'); K.CreateNamedPipeW.restype = C.c_void_p; K.CreateNamedPipeW.argtypes = [T.LPCWSTR, *[T.DWORD] * 6, C.c_void_p]; [setattr(getattr(K, n), 'argtypes', t) for n, t in (('ConnectNamedPipe', [C.c_void_p] * 2), ('DisconnectNamedPipe', [C.c_void_p]), ('FlushFileBuffers', [C.c_void_p]), ('CloseHandle', [C.c_void_p]), ('ReadFile', [C.c_void_p, C.c_void_p, T.DWORD, C.c_void_p, C.c_void_p]), ('WriteFile', [C.c_void_p, C.c_char_p, T.DWORD, C.c_void_p, C.c_void_p]), ('GetNamedPipeClientProcessId', [C.c_void_p, C.c_void_p]), ('ProcessIdToSessionId', [T.DWORD, C.c_void_p]), ('PeekNamedPipe', [C.c_void_p, C.c_void_p, T.DWORD, C.c_void_p, C.c_void_p, C.c_void_p]))]
        class Sec(C.Structure): _fields_ = [('size', T.DWORD), ('what', C.c_void_p), ('inherit', T.BOOL)]
        d = C.c_void_p(); A.ConvertStringSecurityDescriptorToSecurityDescriptorW(C.c_wchar_p(f'D:P(A;;GA;;;{H.me()})(A;;GA;;;SY)S:(ML;;NW;;;{"HI" if RAISED and not up else "ME"})'), 1, C.byref(d), None)  # nobody but this person can talk to it
        s.K, s.C, s.T, s.p = K, C, T, None; here = T.DWORD(); K.ProcessIdToSessionId(os.getpid(), C.byref(here)); s.here = here.value
        if not d: return
        s.sec = Sec(C.sizeof(Sec), d, 0); s.line = lambda first: next((p for p in [K.CreateNamedPipeW(pc_go.door(up), 3 | 0x80000 * first, 8, 64, 65536, 65536, 0, C.byref(s.sec))] if p not in (None, C.c_void_p(-1).value)), None); s.p = s.line(True)
    def open(s): s.p = s.p or getattr(s, 'line', bool)(True); return bool(s.p)  # False: there is one already
    def wait(s):  # until somebody comes
        while True:
            while not s.p: s.p = s.line(False); s.p or time.sleep(.05)
            p = s.p
            if s.K.ConnectNamedPipe(p, None) or s.C.get_last_error() == 535: s.p = s.line(False); return p  # 535: somebody was there before it was asked for. When all 64 lines are taken there is no next one yet, but whoever has just come is answered: it may be pc stop
            s.K.CloseHandle(p); s.p = None
    def read(s, p, z):
        n = s.T.DWORD(); b = s.C.create_string_buffer(min(65536, z))
        if not s.K.ReadFile(p, b, len(b), s.C.byref(n), None) or not n.value: raise OSError
        return b.raw[:n.value]
    def write(s, p, data):
        m = s.T.DWORD()
        for i in range(0, len(data), 60000):
            if not s.K.WriteFile(p, data[i:i + 60000], len(data[i:i + 60000]), s.C.byref(m), None): raise OSError
    def gone(s, p): return not s.K.PeekNamedPipe(p, None, 0, None, None, None) and s.C.get_last_error() == 109  # has the one who asked gone away?
    def stranger(s, p, up): who, there = s.T.DWORD(), s.T.DWORD(); s.K.GetNamedPipeClientProcessId(p, s.C.byref(who)); s.K.ProcessIdToSessionId(who, s.C.byref(there)); return not up and ((H.level(who.value) or 0x2000) >= 0x3000) != RAISED or there.value != s.here  # one that has other rights, or sits at another screen
    def end(s, p): s.K.FlushFileBuffers(p); s.K.DisconnectNamedPipe(p); s.K.CloseHandle(p)
class Sock:  # and elsewhere: a socket in the folder of this person, which nobody else may enter
    def __init__(s, up): import pc_go, socket; s.at, s.k, s.S = pc_go.door(), None, socket
    def open(s):
        import fcntl
        try:
            os.makedirs(os.path.dirname(s.at), 0o700, exist_ok=True); s.lock = open(s.at + '.one', 'w'); fcntl.flock(s.lock, fcntl.LOCK_EX | fcntl.LOCK_NB)  # whoever holds this file is the one that is awake. It is let go of by itself when that one ends, however it ends
            if os.path.exists(s.at): os.unlink(s.at)
            s.k = s.S.socket(s.S.AF_UNIX, s.S.SOCK_STREAM); was = os.umask(0o177)
            try: s.k.bind(s.at)
            finally: os.umask(was)
            s.k.listen(64); return True
        except OSError: return False
    def wait(s):
        while True:
            try: return s.k.accept()[0]
            except OSError: time.sleep(.05)
    def read(s, p, z):
        b = p.recv(min(65536, z))
        if not b: raise OSError
        return b
    def write(s, p, data): p.sendall(data)
    def gone(s, p):
        try: return p.recv(1, s.S.MSG_PEEK | s.S.MSG_DONTWAIT) == b''
        except BlockingIOError: return False
        except OSError: return True
    def stranger(s, p, up):  # only this person
        try: return (int.from_bytes(p.getsockopt(s.S.SOL_SOCKET, s.S.SO_PEERCRED, 12)[4:8], 'little') if SYS == 'linux' else int.from_bytes(p.getsockopt(0, 1, 76)[4:8], 'little')) != os.getuid()  # 0, 1: LOCAL_PEERCRED of a Mac
        except OSError: return True
    def end(s, p):
        try: p.shutdown(s.S.SHUT_RDWR)
        except OSError: pass
        p.close()
def serve(up=False):
    import ctypes as C, pc_go
    many = os.environ.get('OPENBLAS_NUM_THREADS'); os.environ['OPENBLAS_NUM_THREADS'] = '1'  # the mathematics of numpy would set half a gigabyte aside for as many threads as there are cores, and nothing here needs them
    D = (Pipe if WIN else Sock)(up)
    end = time.time() + 8
    while not D.open():  # there is one already. One of another version ends as soon as its work is over
        if time.time() > end: return
        time.sleep(.05)
    mine = pc_go.state(); last = [time.time()]; calls = {}; own = dict(os.environ); leave = [False]; loaded = threading.Event()  # CALLS: the lines that are being answered, with the lane of each
    class Out:  # what is printed goes to the one who asked
        encoding = 'utf-8'
        def __init__(s, send, kind): s.send, s.kind = send, kind
        def write(s, t):
            try: s.send(s.kind, t.encode('utf-8', 'replace'))
            except OSError: pass  # nobody listens any more
            return len(t)
        def flush(s): pass
        def isatty(s): return False
        def reconfigure(s, **k): pass
        buffer = property(lambda s: type('Bytes', (), {'write': lambda _, b: s.write(bytes(b).decode('utf-8', 'replace')), 'flush': lambda _: None})())
    def keep():  # ready before anybody asks: the text reader, pictures, the list of programs. And to sleep when there is nothing to do
        try: import numpy; from PIL import Image
        except Exception: pass
        loaded.set()
        for e_ in (os.environ, own): e_.pop('OPENBLAS_NUM_THREADS', None) if many is None else e_.update(OPENBLAS_NUM_THREADS=many)  # the programs that are started from here are not to have it
        try: import pc_draw, pc_web; warmed(); start_apps(); E.focused()  # all parts now, so that none comes from a newer version later
        except Exception: pass
        try: import pc_world, pc_think, pc_ways, pc_phone
        except Exception: pass
        told_ = 0
        if not up and ROOT in pathlib.Path(__file__).parents and not (ROOT / 'agents-off').exists():  # an agent that has come to this computer since then gets the guide as well
            try: import pc_agents as B; B.put(guide_page())
            except Exception: pass
        while True:
            if not up and ROOT in pathlib.Path(__file__).parents:
                try: now_ = max((f.stat().st_mtime for f in DONE.glob('*.json')), default=0); now_ == told_ or told_in_guide(); told_ = now_
                except Exception: pass  # a list that is a moment old does no harm
            time.sleep(LOOKS_UP)
            if H.EYE[0] and time.perf_counter() - H.EYE[0].used > 60: H.EYE[0].close()  # nobody looks: then Windows need not hand the screen over
            for k in [k for k, f in list(FILMS.items()) if f.pics and time.perf_counter() - f.pics[-1][0] > 900]: FILMS.pop(k, None)
            if busy(): continue
            if not up and time.time() - last[0] > 25: ask_to_share()
            try: same_ = pc_go.state() == mine
            except OSError: same_ = False  # its folder is gone: nobody can call it any more
            if time.time() - last[0] > AWAKE or not same_:
                try: written_down()
                finally: os._exit(0)
            if not up and time.time() - last[0] > 60: daily()
    def halt(why):  # what goes on by itself would keep this one awake for ever. A whole job comes to its end like the call of another
        for j in [j for j in GOING if j.alive and not j.whole]: j.lane.why, j.lane.went, j.lane.since, j.lane.gone = why, time.time(), time.time(), True
    def busy(): return [l for l in list(calls.values()) if not l.gone or time.time() - l.went < 60] + [j for j in GOING if j.alive and (not j.lane.gone or time.time() - j.lane.went < 60) or j.whole and (j.thread.is_alive() and not j.lane.gone or not j.known and time.time() - j.over < 120)]  # what came of a whole job has to be heard. One that hangs in another program for good, and that nobody waits for any more, keeps nothing awake
    def watch():  # is the one who asked still there? A person who stops their agent means this too
        while True:
            time.sleep(.2)
            for q, l in [*calls.items(), *((None, j.lane) for j in GOING if j.alive)]:
                if q is None and not l.gone:  # one that computes, or hangs in something of its own, does not ask itself whether the person has come or its agent has gone
                    L.HERE.lane = l
                    try: wanted(True)
                    except SystemExit: pass
                    finally: L.HERE.lane = None
                if q is None and l.gone and not l.went: l.went = l.since = time.time()  # from now on it has as much time to put its things in order as one that was stopped
                if q is None and l.gone and H.DOWN and time.time() - l.went > 1.5:  # it is still in the middle of something: its keys do not wait for that
                    try: H.let_go(of=l)
                    except Fail: pass
                if q is None and not l.gone: continue
                elif not l.gone: l.gone = D.gone(q); l.since = l.went = time.time()
                elif (w := L.TURN.who) and l in (w, w.up) and not w.idle and min(time.time() - l.went, L.TURN.held()) > 15:  # it hangs, or one part of it, and all others wait for it: the next call begins afresh
                    try: H.let_go(); written_down()
                    finally: os._exit(1)
                elif l.waits or not l.thread or time.time() - l.since < 4: continue  # when it has its turn again it sees by itself that nobody wants this any more, and leaves its own table in order
                else: C.pythonapi.PyThreadState_SetAsyncExc(C.c_ulong(l.thread), C.py_object(SystemExit)); l.since = time.time()  # a loop that asks nobody
    def attend(p):  # one call, from the first word to the last
        lock = threading.Lock(); code = b'1'; early = [False]; l = L.Lane(); l.since = l.went = 0; l.secs = 30
        def get(z):
            out = b''
            while len(out) < z: out += D.read(p, z - len(out))
            return out
        def send(kind, data):  # several parts of one job may print at the same time
            data = kind + b'%010d' % len(data) + data
            with lock: D.write(p, data)
        try:
            state, cwd, a, env, text = get(int(get(10))).split(b'\x1e', 4); order = a.decode('utf-8', 'surrogatepass').split('\x1f')
            if state.decode() != mine and not up and not (order[0] == 'go' and any(j.whole and not j.known for j in GOING)): leave[0] = True; halt('there is a newer pc'); code = b'other'; return  # it goes as soon as nobody needs it any more
            leave[0] = leave[0] or state.decode() != mine and not up
            if D.stranger(p, up): code = b'other'; return  # it has other rights, or sits at another screen: it does the work itself
            if a == b'sleep':
                end = time.time() + 30; code = b'0'; leave[0] = True; halt('pc was put to sleep')
                while busy() and time.time() < end: time.sleep(.05)  # not in the middle of somebody's work
                return
            loaded.wait(9)  # numpy is loaded by one: of two that do it at the same moment, one gets half of it
            env = {k: v for x in env.decode('utf-8', 'surrogatepass').split('\x1f') if '=' in x[1:] for k, v in [x.split('=', 1)] if k}; env = {**{k: v for k, v in own.items() if k not in ('PC_ONLY', 'PC_POPUPS')}, **{k: v for k, v in env.items() if k in ('PC_ONLY', 'PC_POPUPS')}} if up else env  # the one with rights takes no paths and no programs from others
            if up and a.split(b'\x1f')[0].decode() not in ITS: a = b'nothing'
            l.out, l.err, l.env, l.cwd = Out(send, b'o'), Out(send, b'e'), env, os.environ['SystemRoot'] + r'\System32' if up else cwd.decode('utf-8', 'surrogatepass'); l.agent = asker(env, l.cwd); calls[p] = l; send(b't', b'')  # taken: from here on something may have been done
            if a.split(b'\x1f')[0] == b'then':
                L.HERE.lane = l
                try: code = str(ahead([x for x in a.decode('utf-8', 'surrogatepass').split('\x1f')][1:], text.decode('utf-8-sig', 'replace'))).encode()
                except Fail as e: print(e, file=sys.stderr)
                return  # it needs neither mouse nor keyboard itself
            if a.split(b'\x1f')[0] != b'stop' and (q := row_of(l.agent)):  # what was sent ahead comes first
                L.HERE.lane = l
                while q.alive and not l.gone: time.sleep(.03)
                if l.gone: return
                if env.get('PC_SEES'):  # the answer is a picture: what there is to tell stands below it
                    o_ = l.out; l.out = b_ = io.StringIO()
                    try: q.tell_all()
                    finally: l.out = o_; env['PC_BEFORE'] = (env.get('PC_BEFORE') or '') + b_.getvalue()
                else: q.tell_all()
                if (q.broke or q.why) and a.split(b'\x1f')[0] not in (b'look', b'see', b'text', b'shot', b'know', b'keys', b'steps', b'popups', b'check'): print(f'NOT DONE: pc {a.decode("utf-8", "replace").split(chr(31))[0]}. What was sent before it has stopped, see above'); return
            if order[0] in ('task', 'go') and order[1:] not in (['-h'], ['--help']):  # it has a lane of its own, and this call only looks on
                L.HERE.lane = l
                try: code = str(follow(order, text.decode('utf-8-sig', 'replace'))).encode()
                except Fail as e: print(e, file=sys.stderr)
                return
            if a.split(b'\x1f')[0] == b'stop': L.HERE.lane = l; code = str(main(order) or 0).encode(); goings(); return  # it needs neither mouse nor keyboard, and who has them for good may be the very one that is to be stopped
            with l:
                lay_table(l)  # every agent finds its own, as it has left it, and its own folder
                try: fresh(); code = str(once([x for x in a.decode('utf-8', 'surrogatepass').split('\x1f')], text.decode('utf-8-sig', 'replace'))).encode()
                finally:
                    keep_table(l)
                if any(x[2] == l.agent for x in list(AFTER_CALL)) and not up:
                    calls.pop(p, None); early[0] = True
                    try: send(b'x', code)
                    except OSError: pass
                    D.end(p); after_call()
        except L.Busy:
            try: send(b'e', b'nothing was done: another job has had mouse and keyboard for half a minute without a break. Try again in a moment\n')
            except OSError: pass
        except SystemExit: pass
        except Exception as e:  # what breaks before the command begins, or behind it, is told as well: an empty answer helps nobody. When the one who asked has gone, nobody hears it
            try: send(b'e', (broken(e, '') + '\n').encode('utf-8', 'replace'))
            except OSError: pass
        finally:
            calls.pop(p, None); last[0] = time.time()
            if not early[0]:
                try: send(b'x', code)
                except OSError: pass
                D.end(p)
            if not busy():
                try: written_down()
                except (Fail, OSError): pass
                if leave[0]: os._exit(0)
    threading.Thread(target=keep, daemon=True).start(); threading.Thread(target=watch, daemon=True).start(); sys.stdout = sys.stderr = open(os.devnull, 'w', encoding='utf-8'); L.ways()
    while True: threading.Thread(target=attend, args=(D.wait(),), daemon=True).start()
def may_wake(): return NAT and not ABOVE and not os.environ.get('PC_ALONE') and os.environ.get('PC_HANDS') != 'off'  # not with rights that only this one terminal was given
def wake_one():  # for the next call
    if may_wake(): subprocess.Popen([sys.executable, str(pathlib.Path(__file__).with_name('pc_go.py')), 'serve'], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, cwd=str(ROOT), close_fds=True, **({'creationflags': 0x08000000 | 0x200} if WIN else {'start_new_session': True}))
def start(text=None):
    a = sys.argv[1:]
    if a[:1] == ['serve']: return serve(a[1:] == ['admin'])
    if os.environ.get('PC_TRACE'): import faulthandler; faulthandler.dump_traceback_later(float(os.environ['PC_TRACE']), exit=True, file=sys.__stderr__)  # for whoever looks for a loop without an end
    if a and (a[0] in ('play', 'task', 'phone') or a[0] in ('web', 'do', 'again') and WHOSE.exists() or a[0] == 'py' and re.search(rb'\b(background|player|gather|steer|mind|learn)\(', text if isinstance(text, bytes) else b'')) and may_wake():  # that goes on when the call is over, or has to know the next time which tabs of the person's Chrome were opened here: only one that stays awake can do it
        import pc_go as G; wake_one(); end = time.time() + 6
        while time.time() < end:
            if one_ := G.knock(): G.hand_over(one_, a, text)
            time.sleep(.05)
    L.ways()
    L.MAIN.agent = asker()
    with L.MAIN: code = once(a, text.decode('utf-8-sig', 'replace') if isinstance(text, bytes) else text)
    if NAT and a and a[0] not in ('update', 'agent', 'agents', 'sleep'): wake_one()
    written_down(); sys.stdout.flush(); sys.stderr.flush()
    if p_ := sys.modules.get('pc_phone'): p_.ends()  # the phone has to hear that its question is over
    if NAT: os._exit(code)
    if a[:1] not in (['update'], ['agent'], ['agents'], ['check']): daily()  # nobody stays awake here who could do it later. The last two are what an installer asks for
    sys.exit(code)
L.KEEP += [HINT, BROWSE_, TWICE, DIARY, TRAIL, TAKEN, LED, NAGGED, UNFOLDED, UNROLLED, HUNG, SHOT, IN_PY, SEEN, EVERY, FREE, TIED, PLAYING, LAST_KEY, CALLED, COMING, PENDING, WORD, ONCE, SENT, BY_OTHERS, LEFT, LOOKED_AT, FIRST_ONE, GROWN, PICKED, MEANT, USED, PROVEN, TIRED, OPENED, TABS, CHOSEN, SHOWN, STEPPED, BROUGHT, ADDS, DRAGS, SLID, *([H.LAST, H.PROVEN, E.SAFE] if NAT else [])]  # what belongs to one who works, and not to all
def asked_there(f):  # does our own question lie there? Then it is waited for
    if H.title(f) != ASKS: return False
    def gone():
        while H.U.IsWindow(f) and not L.me().left(): time.sleep(.1)
    L.aside(gone); wanted(); return True
if NAT: H.WHO[0] = L.me; H.QUESTION[0] = asked_there; H.GUEST[0] = E._shown_inside; E.ASIDE[0], E.WHO[0], H.SHARED[0] = lend, lambda: L.me().slot, L.several; L.SPARE[0], L.LOOSE[0] = lambda: 30 if H.DOWN else 1.2 if tied() else .25, H.let_go
if __name__ == '__main__': start()
