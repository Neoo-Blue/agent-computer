# A whole job outlives the call that has begun it. Many an agent ends a command after two minutes, a tool even after one, and with it went the work of all that time. A copy of the code, a home and a door of its own; the
# job itself is made up, so nothing here needs a window, a mouse or a model
import os, pathlib, re, shutil, subprocess, sys, tempfile, time
sys.stdout.reconfigure(encoding='utf-8'); D = pathlib.Path(tempfile.mkdtemp(prefix='pcjob')); import atexit; atexit.register(shutil.rmtree, D, True); [shutil.copy(p, D) for p in pathlib.Path(__file__).parents[1].glob('pc*.py')]; (D / 'home').mkdir()
sys.path.insert(0, str(D)); os.environ['PC_HOME'] = str(D / 'home'); import pc_go
ENV = {**{k: v for k, v in os.environ.items() if not k.startswith('PC_') and k not in pc_go.AGENTS}, 'PC_HOME': str(D / 'home'), 'PYTHONIOENCODING': 'utf-8'}; GO = [sys.executable, str(D / 'pc_go.py')]; HIDE = {'creationflags': 0x08000000} if sys.platform == 'win32' else {}; bad = 0
def check(name, ok, more=''): global bad; bad += not ok; print('ok  ' if ok else 'BAD ', name, '' if ok else repr(more)[:900], flush=True)
def pc(*a, text=None, who='one', wait=None, cwd=None, **env): return subprocess.run([*GO, *a], input=text if text is not None else '', capture_output=True, encoding='utf-8', errors='replace', env={**ENV, **({'CLAUDE_CODE_SESSION_ID': who} if who else {}), **({'PC_TASK_WAIT': str(wait)} if wait else {}), **env}, timeout=60, cwd=cwd, **HIDE)
def timed(*a, **k): t = time.perf_counter(); r = pc(*a, **k); return r, time.perf_counter() - t
awake = subprocess.Popen([*GO, 'serve'], env=ENV, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, **HIDE); atexit.register(awake.kill)
for _ in range(100):
    if pc('py', text='print("up")').stdout.strip() == 'up': break
    time.sleep(.1)
# the job that is played: SECS, and a word for what happens in it
r = pc('py', text='''
import sys, threading, time
P_, L_ = sys.modules["pc"], sys.modules["pc_lanes"]; W_ = __import__("pc_world"); nap_ = threading.Event().wait
def work(P, job, L_=L_, nap_=nap_, clock=time.time, FILE=FILE):
    secs, t, n = float(job.split()[0]), clock(), 0; print("0.1  begun")
    if "ahead" in job: L_.me().lent = lambda l: None   # as the real one does: it waits for the person itself
    while clock() - t < secs:
        P.wanted(); L_.aside(nap_, .05); n += 1; print(f"step {n} of {job.split()[-1]}")
        with open(FILE, "a") as f: f.write("x")
    if "flood" in job: [print(f"line {i}") for i in range(3000)]
    if "asks" in job: print("it was told:", P.put_to("Which colour?"))
    if "breaks" in job: 1 / 0
    if "fails" in job: print("NOT DONE: no such thing"); return 1
    print("made: " + job); return 0
W_.work = work; print("ready")'''.replace('FILE=FILE', 'FILE=' + repr(str(D / 'count.txt')))); check('the job that is played', r.stdout.strip() == 'ready', (r.stdout, r.stderr))
count = lambda: len((D / 'count.txt').read_text()) if (D / 'count.txt').exists() else 0
steps = lambda *rs: [int(x) for r in rs for x in re.findall(r'^step (\d+) ', r.stdout, re.M)]

# ---- in one call, and in several
r = pc('task', '.3 short'); check('a short job is done in one call', r.returncode == 0 and r.stdout.startswith('0.1  begun') and r.stdout.strip().endswith('made: .3 short') and 'STILL' not in r.stdout, (r.returncode, r.stdout, r.stderr))
r = pc('task', '.1 fails'); check('one that is not done says so with its exit code as well', r.returncode == 1 and 'NOT DONE: no such thing' in r.stdout, (r.returncode, r.stdout)); r = pc('task'); check('without a job there is none', r.returncode != 0 and 'made' not in r.stdout, (r.returncode, r.stdout, r.stderr))
r, t = timed('task', '2.4 long', wait=1); check('a long one: the call comes back when the patience of its agent is over, and says what to call', r.returncode == 0 and .9 < t < 2 and r.stdout.strip().splitlines()[-1].startswith('STILL AT WORK') and '~/.pc/bin/pc go' in r.stdout.splitlines()[-1], (r.returncode, t, r.stdout[-300:], r.stderr)); time.sleep(.3)
goes = [pc('go', wait=1)]
while 'STILL AT WORK' in goes[-1].stdout and len(goes) < 9: goes.append(pc('go', wait=1))  # once or twice, as busy as the computer is
check('pc go follows it, as often as it takes, to its end', goes[-1].stdout.strip().endswith('made: 2.4 long') and goes[-1].returncode == 0, [(x.stdout[-200:], x.stderr) for x in goes]); s = steps(r, *goes); check('and every line is told once, in its order', s == list(range(1, len(s) + 1)) and len(s) > 20, s)
r = pc('go'); check('when it is over and told there is nothing left to follow', r.returncode == 1 and 'no job' in r.stderr, (r.returncode, r.stdout, r.stderr))
r = pc('task', '.2 flood'); n = [int(x) for x in re.findall(r'^line (\d+)$', r.stdout, re.M)]; check('of thousands of lines none is lost, and none comes twice', n == list(range(3000)) and 'made' in r.stdout, (len(n), r.stdout[-200:]))
r = pc('task', '1.5 heredoc'.encode().decode(), wait=9); check('the patience is no longer than the job', r.returncode == 0 and 'STILL' not in r.stdout, r.stdout[-200:]); r = pc('task', text='.1 written on stdin\n'); check('a job on stdin', 'made: .1 written on stdin' in r.stdout, (r.stdout, r.stderr))
(D / 'my job.txt').write_text('.1 out of a file', 'utf-8'); r = pc('task', str(D / 'my job.txt')); check('and one in a file', 'made: .1 out of a file' in r.stdout, (r.stdout, r.stderr)); r = pc('task', '.1 breaks'); check('a mistake in it is told', r.returncode == 1 and 'ZeroDivisionError' in r.stdout + r.stderr, (r.returncode, r.stdout, r.stderr))

# ---- a question goes to whoever has given the job. No window comes up for it
r = pc('task', '.2 asks'); check('it asks: its call ends with the question, and says how it is answered', r.returncode == 0 and 'QUESTION: Which colour?' in r.stdout and 'pc go "' in r.stdout, (r.returncode, r.stdout, r.stderr)); r = pc('go'); check('asked without an answer it says the question once more', 'QUESTION: Which colour?' in r.stdout, r.stdout)
r = pc('py', text='print("something else")'); check('another call hears that a question is open', 'something else' in r.stdout and 'Which colour?' in r.stdout and 'pc go' in r.stdout, r.stdout); r = pc('go', 'dark', 'red'); check('and the answer arrives', 'it was told: dark red' in r.stdout and r.stdout.strip().endswith('made: .2 asks') and r.returncode == 0, (r.stdout, r.stderr))
pc('task', '.8 plain', wait=.3); r = pc('go', 'an answer that nobody has asked for'); check('words to a job that asks nothing are not lost without a word', 'asked nothing' in r.stdout and 'made: .8 plain' in r.stdout, r.stdout)

# ---- whose job it is
pc('task', '1.6 mine', wait=.4); r = pc('go', who='two'); check('the job of one agent is not followed by another', r.returncode == 1 and 'no job' in r.stderr, (r.stdout, r.stderr)); r = pc('py', text='print("other")', who='two'); check('nor does that one hear of it', r.stdout.strip() == 'other', r.stdout)
r = pc('py', text='print("own")'); check('its own agent does', 'own' in r.stdout and '1.6 mine' in r.stdout and 'pc go' in r.stdout, r.stdout); time.sleep(1.6); r = pc('py', text='print("later")'); check('also when it is over', 'is over' in r.stdout and 'pc go' in r.stdout, r.stdout); r = pc('go'); check('what came of it is told whenever it is asked for', r.stdout.strip().endswith('made: 1.6 mine') and r.returncode == 0, (r.stdout, r.stderr))
(D / 'a').mkdir(); (D / 'b').mkdir(); pc('task', '1.2 folder', who=None, wait=.4, cwd=str(D / 'a')); r = pc('go', who=None, cwd=str(D / 'b')); check('an agent that nothing tells apart but its folder finds its job from another folder as well', 'made: 1.2 folder' in r.stdout, (r.stdout, r.stderr))
pc('task', '9 forgotten', wait=.3); r = pc('task', '.2 next'); check('a new job ends an older one that nobody follows, and says so', 'forgotten' in r.stdout and 'was ended' in r.stdout and r.stdout.strip().endswith('made: .2 next'), r.stdout); r = pc('go'); check('then that one is gone', r.returncode == 1, (r.stdout, r.stderr))
def begun(*a, who='one', **env): return subprocess.Popen([*GO, *a], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env={**ENV, 'CLAUDE_CODE_SESSION_ID': who, **env}, **HIDE)
p = begun('task', '1.5 first'); time.sleep(.5); r = pc('task', '.2 second'); o = p.communicate()[0].decode(); check('two that are both followed go on side by side', 'made: 1.5 first' in o and 'made: .2 second' in r.stdout and 'was ended' not in r.stdout, (o[-200:], r.stdout))

# ---- how it ends before its time
def still(): a = count(); time.sleep(.7); return count() == a
p = begun('task', '30 cut'); time.sleep(1); going_ = not still(); p.kill(); time.sleep(.8); check('Esc in the agent ends its command, and with that the job', going_ and still(), going_); r = pc('go'); check('nothing is left of it', r.returncode == 1, (r.stdout, r.stderr))
pc('task', '30 cut later', wait=.3); check('between two calls it goes on', not still()); p = begun('go'); time.sleep(.6); p.kill(); time.sleep(.8); check('and the same with a later call', still())
pc('task', '30 stopped', wait=.3); r = pc('stop'); check('pc stop ends it', '1 stopped' in r.stdout and still(), r.stdout); r = pc('go'); check('and it is told as not done', r.returncode == 1 and 'NOT DONE' in r.stdout and 'stopped' in r.stdout, (r.stdout, r.stderr))
pc('task', '.1 asks', wait=5); r = pc('stop'); check('one that waits for an answer is stopped as well', '1 stopped' in r.stdout, r.stdout); pc('go')

# ---- what does not end it
r = pc('py', text='import sys\nP_ = sys.modules["pc"]; hand_ = P_.H.by_hand; P_.H.by_hand = lambda *a, **k: True; print("touched")'); r = pc('task', '.6 touched'); check('a touch of the mouse ends no whole job: that one waits for the person itself', 'made: .6 touched' in r.stdout, (r.stdout, r.stderr))
r = pc('then', 'task', '.6 ahead'); r = pc('then'); check('nor one that was sent ahead', 'made: .6 ahead' in r.stdout and 'the person took' not in r.stdout, r.stdout); pc('py', text='import sys\nsys.modules["pc"].H.by_hand = hand_')
f = D / 'pc_orders.py'; pc('task', '1.4 newer', wait=.3); f.write_bytes(f.read_bytes() + b'\n# newer\n'); r = pc('go', wait=9); check('a newer version comes in the middle of it: it is followed to its end all the same', 'made: 1.4 newer' in r.stdout and r.returncode == 0, (r.stdout[-300:], r.stderr)); end = time.time() + 8
while awake.poll() is None and time.time() < end: time.sleep(.1)
check('and then the old one makes way', awake.poll() is not None)

# ---- how long a call follows
import pc
check('the patience: a hundred seconds, what was set, and no end for a person in a terminal', (pc.patience({}), pc.patience({'PC_TASK_WAIT': '45'}), pc.patience({'PC_TERMINAL': '1'}), pc.patience({'PC_TERMINAL': '1', 'PC_TASK_WAIT': '7'}), pc.patience({'PC_TASK_WAIT': 'x'})) == (100, 45, 0, 7, 100), pc.patience({}))
check('a person: a terminal, and no sign of an agent', (pc_go.by_a_person({}, True), pc_go.by_a_person({}, False), *(pc_go.by_a_person({k: '1'}, True) for k in ('CLAUDECODE', 'GROK_AGENT', 'GEMINI_CLI', 'ANTIGRAVITY_CONVERSATION_ID', 'CODEX_THREAD_ID', 'CURSOR_AGENT'))) == (True, *[False] * 7))
print('all right' if not bad else f'{bad} WRONG'); os._exit(bool(bad))
