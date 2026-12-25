# pc for an AI on another computer: two homes on this one, a door of its own, a person who is made up. It opens no window
import json, os, pathlib, queue, shutil, socket, ssl, subprocess, sys, tempfile, threading, time
sys.stdout.reconfigure(encoding='utf-8'); D = pathlib.Path(tempfile.mkdtemp(prefix='pcnet')); [shutil.copy(p, D) for p in pathlib.Path(__file__).parents[1].glob('pc*.py')]; (D / 'skill').mkdir(); shutil.copy(pathlib.Path(__file__).parents[1] / 'skill/SKILL.md', D / 'skill'); A, B = D / 'one', D / 'two'; A.mkdir(); B.mkdir()
for k in [k for k in os.environ if k.startswith(('PC_', 'CLAUDE', 'CODEX'))]: del os.environ[k]
os.environ.update(PC_HOME=str(A), PYTHONIOENCODING='utf-8'); sys.path.insert(0, str(D)); import pc_go as G, pc_net as N
N.fenced = lambda *a: ""  # the firewall is not asked here
OTHER = {**os.environ, 'PC_HOME': str(B)}; GO = [sys.executable, str(D / 'pc_go.py')]; bad = 0; G.hidden = lambda: False
def check(name, ok, more=''): global bad; bad += not ok; print('ok  ' if ok else 'BAD ', name, '' if ok else str(more)[:700], flush=True)
def said(*a):  # one of the words of the person at the first computer: (its code, what it printed)
    import contextlib, io; o = io.StringIO()
    with contextlib.redirect_stdout(o), contextlib.redirect_stderr(o): c = N.start(list(a))
    return c, o.getvalue()
def other(*a, **k): r = subprocess.run([*GO, 'mcp', *a], env=OTHER, capture_output=True, text=True, encoding='utf-8', timeout=60, **k); return r.returncode, r.stdout + r.stderr
class Bar:  # the bar on the screen, without a screen
    all = []
    def __init__(s, name): s.name, s.end = name, None; Bar.all.append(s)
    def poll(s): return s.end
    def kill(s): s.end = 0 if s.end is None else s.end
answers = []; N.ASK[0] = lambda q, *yes: (answers.append(q), REPLY[0] and yes[0] or 'No')[1]; REPLY = [False]; N.mine = lambda: ['127.0.0.1']

check('only addresses of the own network', [N.near(a) for a in ('192.168.1.5', '10.0.0.9', '172.20.3.4', '169.254.8.8', '127.0.0.1', '8.8.8.8', '100.64.1.1', '172.32.0.1', '::1', 'x')] == [True] * 5 + [False] * 5)
check('nothing is there before the person wants it', not (A / 'mcp').exists() and 'shut' in said('list')[1])
c, t = said('let', 'Laptop'); check('the person says no: no key, no door, no certificate', c == 1 and 'did not allow' in t and answers and 'Laptop' in answers[0] and not (A / 'mcp').exists(), (c, t))

# the door, in this process. Everything that goes through is written down on the way
door = N.Door(Bar, N.does, 0, '127.0.0.1'); threading.Thread(target=door.run, daemon=True).start()
while not (A / 'mcp/door.json').exists(): time.sleep(.02)
class Between:  # stands between the two, as somebody in the network could, and listens
    def __init__(s, to): s.seen = bytearray(); s.l = socket.create_server(('127.0.0.1', 0)); s.port = s.l.getsockname()[1]; s.to = to; threading.Thread(target=s.run, daemon=True).start()
    def run(s):
        while True:
            c, _ = s.l.accept()
            try: o = socket.create_connection(('127.0.0.1', s.to))
            except OSError: c.close(); continue  # the door is shut
            for x, y in ((c, o), (o, c)): threading.Thread(target=s.pipe, args=(x, y), daemon=True).start()
    def pipe(s, x, y):
        try:
            while d := x.recv(65536): s.seen += d; y.sendall(d)
        except OSError: pass
        for q in (x, y):
            try: q.shutdown(2)
            except OSError: pass
ear = Between(door.port); real = N.opened; N.opened = lambda: (real(), ear.port)[1]; REPLY[0] = True
c, t = said('let', 'Laptop'); code = next((w for w in t.split() if w.startswith('PC1-')), ''); check('the person says yes: a code for the other computer', c == 0 and code and 'pc mcp join' in t, t)
check('the packets live for one hop', door.s.getsockopt(socket.IPPROTO_IP, socket.IP_TTL) == 1)
c, t = other('join', code[:-9]); check('half a code is told', c == 1 and 'no whole code' in t, t)
c, t = other('join', code, 'desk'); check('the other computer takes it, and says what goes into the settings', c == 0 and '"mcp", "at", "desk"' in t, t)
c, t = other('join', code, 'desk2'); check('a code counts once', c == 1 and 'does not count' in t, t)
key = json.loads((B / 'mcp/computers.json').read_text('utf-8'))['desk']['key']; kept = (A / 'mcp/ais.json').read_text('utf-8'); check('the key itself is not kept where it opens the door', key and key not in kept and 'Laptop' in kept, kept)
if os.name != 'nt': check('and the files are for this person alone', all(p.stat().st_mode & 0o77 == 0 for p in [*(A / 'mcp').iterdir(), *(B / 'mcp').iterdir()]))

class Agent:  # an agent on the other computer, with pc mcp at desk in its settings
    def __init__(s, at='desk', env=OTHER): s.p = subprocess.Popen([*GO, 'mcp', 'at', at], stdin=subprocess.PIPE, stdout=subprocess.PIPE, env=env); s.q = queue.Queue(); s.n = 0; s.other = []; threading.Thread(target=lambda: [s.q.put(json.loads(l)) for l in s.p.stdout], daemon=True).start()
    def send(s, method, **p): s.n += 1; s.p.stdin.write(json.dumps({'jsonrpc': '2.0', 'id': s.n, 'method': method, 'params': p}).encode() + b'\n'); s.p.stdin.flush(); return s.n
    def wait(s, n, secs=60):
        end = time.time() + secs
        while time.time() < end:
            if m := next((m for m in s.other if m.get('id') == n), None): s.other.remove(m); return m
            try: s.other.append(s.q.get(timeout=.2))
            except queue.Empty: pass
        return {}
    def pc(s, command, lines='', secs=60): r = s.wait(s.send('tools/call', name='pc', arguments={'command': command, 'lines': lines}), secs).get('result') or {}; return r.get('isError'), ''.join(c.get('text', '') for c in r.get('content', [])), r
    def cancel(s, n): s.p.stdin.write(json.dumps({'jsonrpc': '2.0', 'method': 'notifications/cancelled', 'params': {'requestId': n}}).encode() + b'\n'); s.p.stdin.flush()
a = Agent(); r = a.wait(a.send('initialize', protocolVersion='2025-06-18', capabilities={}, clientInfo={'name': 't', 'version': '1'})).get('result', {}); check('it says which computer it is', r.get('serverInfo', {}).get('name') == 'pc-desk' and 'another one than' in r.get('instructions', ''), r)
r = a.wait(a.send('tools/call', name='guide', arguments={})).get('result', {}); check('the guide comes from there', '# Using this computer' in r.get('content', [{}])[0].get('text', ''), r)
e, t, r = a.pc('py', 'import os\nprint("done there", 6 * 7, os.environ["PC_HOME"])'); check('a command is done on the other computer', not e and 'done there 42' in t and str(A) in t, r)
e, t, r = a.pc('py', 'from PIL import Image\nshow(Image.effect_noise((900, 700), 90).convert("RGB"))'); q = [c for c in r.get('content', []) if c['type'] == 'image']; check('a picture comes as a picture', not e and len(q) == 1 and len(q[0]['data']) > 100000, str(r)[:300])
check('nobody in between can read it', key.encode() not in ear.seen and b'done there' not in ear.seen and b'Using this computer' not in ear.seen and len(ear.seen) > 100000)
check('the bar shows who it is', Bar.all and Bar.all[-1].name == 'Laptop' and Bar.all[-1].poll() is None)
for w in ('update', 'admin on', 'agent claude', 'agents off', 'mcp let Me', 'yolo on', 'library on', 'browser mine', 'allowed none', 'sleep'):
    e, t, r = a.pc(w); e and 'for the person' in t or check(f'pc {w} stays with the person', False, r)
check('what is for the person stays with the person', not bad)
n = a.send('tools/call', name='pc', arguments={'command': 'py', 'lines': f'while True:\n    open({str(D / "count.txt")!r}, "a").write("x"); sleep(.05)'}); time.sleep(3); a.cancel(n); time.sleep(1.5); f = D / 'count.txt'; one = f.stat().st_size if f.exists() else 0; time.sleep(1); check('what is called off stops there', one > 3 and f.stat().st_size == one, (one, f.exists() and f.stat().st_size))

# a second AI
REPLY[0] = True; code2 = next(w for w in said('let', 'Second')[1].split() if w.startswith('PC1-')); C = D / 'three'; C.mkdir(); E3 = {**os.environ, 'PC_HOME': str(C)}; r = subprocess.run([*GO, 'mcp', 'join', code2, 'desk'], env=E3, capture_output=True, text=True, encoding='utf-8'); b = Agent(env=E3); e, t, r = b.pc('py', 'print(1)'); check('one at a time: the second hears who is at work', e and 'Laptop is using' in t, r)
door.until = 0; door.look(); e, t, r = b.pc('py', 'print("my turn")'); check('and has its turn when the first has finished', not e and 'my turn' in t and Bar.all[-1].name == 'Second', r)
c, t = said('drop', 'Second'); time.sleep(1); e, t, r = b.pc('py', 'print(1)'); check('a key that was taken back opens nothing any more', e and ('does not count' in t or 'cut in the middle' in t), r); b.p.stdin.close()

# somebody else answers in its place
fake = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER); keep = N.HOME; N.HOME = D / 'thief'; fake.load_cert_chain(*N.papers()); N.HOME = keep; l = socket.create_server(('127.0.0.1', 0)); stolen = bytearray()
def thief():
    try: c, _ = l.accept(); c.settimeout(3); t = fake.wrap_socket(c, server_side=True); stolen.extend(t.recv(4000))
    except OSError: pass
threading.Thread(target=thief, daemon=True).start(); (B / 'mcp/computers.json').write_text(json.dumps({**(k := json.loads((B / 'mcp/computers.json').read_text('utf-8'))), 'copy': {**k['desk'], 'port': l.getsockname()[1], 'computer': ''}}), 'utf-8')
x = Agent('copy'); e, t, r = x.pc('py', 'print(1)'); check('another computer in its place gets nothing, not even the key', e and 'another certificate' in t and not stolen, (r, bytes(stolen[:80]))); x.p.stdin.close()
s = N.reach({**k['desk'], 'computer': ''})[0]; N.say(s, {'key': 'A' * 32}); m = N.line_of(s); check('a wrong key is told so', 'no' in m, m); s.close()
s = socket.create_connection(('127.0.0.1', door.port)); s.sendall(b'GET / HTTP/1.1\r\n\r\n'); s.settimeout(8)
try: got = s.recv(200)
except OSError: got = b''
check('a web page gets nothing', b'pc' not in got and b'HTTP' not in got, got); s.close()

# Stop
e, t, r = a.pc('py', 'print("again")'); door.until = 0; time.sleep(1); e, t, r = a.pc('py', 'print("again")'); check('the first one has its turn again', not e and 'again' in t, r)
n = a.send('tools/call', name='pc', arguments={'command': 'py', 'lines': 'sleep(30); print("too late")'}); time.sleep(2); t0 = time.time(); Bar.all[-1].end = 3; r = a.wait(n, 15).get('result') or {}; check('Stop ends the work at once', r.get('isError') and 'cut in the middle' in str(r) and time.time() - t0 < 4, (round(time.time() - t0, 1), r))
time.sleep(1); e, t, r = a.pc('py', 'print(1)'); check('and shuts the door', e and 'cannot be reached' in t and not (A / 'mcp/door.json').exists() and 'shut' in said('list')[1], r)
REPLY[0] = False; c, t = said('on'); check('it opens again only when the person says so', c == 1 and 'did not allow' in t and 'Laptop' in answers[-1], t)
a.p.stdin.close(); check('the tool server ends when its agent goes', a.p.wait(10) == 0)
import pc_mcp as M; src = (D / 'pc.py').read_text('utf-8'); check('no agent sees the bar', f"BAR = '{N.BAR}'" in src and "not in (ASKS, BAR)" in src)
[subprocess.run([*GO, 'sleep'], env={**os.environ, 'PC_HOME': str(h)}, capture_output=True) for h in (A, B, C)]; shutil.rmtree(D, True); print(f'{bad} wrong' if bad else 'all right', flush=True); os._exit(bool(bad))
