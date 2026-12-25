"""pc for other AIs in the same network. Off until the person switches it on, on each computer by itself.
  pc mcp let NAME       on the computer that is to be used: asks the person, and gives a code for one AI. The code counts once, for ten minutes
  pc mcp join CODE      on the computer where that AI runs: takes the code, and tells the line for the settings of the AI
  pc mcp at COMPUTER    that line: a tool server like pc mcp, for the other computer
  pc mcp drop NAME | list | off | on        takes a key back; who has one; shuts the door for all; opens it again
What goes between the two is TLS 1.3. The code holds the mark of the certificate, so nobody in between can pass for the computer. Every AI has a key of its own; only its hash is kept here.
Nothing gets out of the network: every packet is sent with a life of one hop, so the first router drops it, and whoever calls from an address of the internet is not answered.
One AI at a time. While one is at work a bar on the screen says which, with a button that stops it and shuts the door."""
import base64, hashlib, hmac, ipaddress, json, os, pathlib, secrets, select, socket, ssl, struct, subprocess, sys, threading, time
HOME = pathlib.Path(os.environ.get('PC_HOME') or pathlib.Path.home() / '.pc') / 'mcp'; PORT = 47292; CODE_FOR = 600; HOLD = 60  # so many seconds after its last call the computer still belongs to one AI
BAR = 'pc is being used from the network'  # the title of the bar. No agent sees it or can press it
WIN, MAC = sys.platform == 'win32', sys.platform == 'darwin'
class No(Exception): pass  # what the person or the agent is told

# ---- what is kept
def load(name):
    try: return json.loads((HOME / name).read_text('utf-8'))
    except (OSError, ValueError): return {}
def keep(name, d):  # for this person only, and never half a file
    HOME.mkdir(parents=True, exist_ok=True); t = HOME / f'{name}.{os.getpid()}-{threading.get_ident()}'; data = d if isinstance(d, bytes) else json.dumps(d, ensure_ascii=False, indent=1).encode('utf-8')
    with os.fdopen(os.open(t, os.O_CREAT | os.O_WRONLY | os.O_TRUNC, 0o600), 'wb') as f: f.write(data)
    for i in range(40):
        try: return os.replace(t, HOME / name)
        except PermissionError: time.sleep(.02)  # somebody reads it at this moment
    t.unlink(missing_ok=True); raise No(f'{name} is in use')
KEEPING = threading.Lock()
def change(name, f):  # reads, changes and keeps
    with KEEPING: d = load(name); r = f(d); keep(name, d); return r
b32 = lambda b: base64.b32encode(b).decode().rstrip('='); un32 = lambda s: base64.b32decode(s + '=' * (-len(s) % 8)); hashed = lambda s: hashlib.sha256(s.encode()).hexdigest()
def papers():  # the certificate of this computer and its key, made once. The name in it says nothing about the person
    c, k = HOME / 'cert.pem', HOME / 'key.pem'
    if not (c.is_file() and k.is_file()):
        import datetime as D
        from cryptography import x509
        from cryptography.hazmat.primitives import hashes, serialization as S
        from cryptography.hazmat.primitives.asymmetric import ec
        key = ec.generate_private_key(ec.SECP256R1()); who = x509.Name([x509.NameAttribute(x509.NameOID.COMMON_NAME, 'pc')]); t = D.datetime.now(D.timezone.utc)
        cert = x509.CertificateBuilder().subject_name(who).issuer_name(who).public_key(key.public_key()).serial_number(x509.random_serial_number()).not_valid_before(t - D.timedelta(days=2)).not_valid_after(t + D.timedelta(days=3650)).sign(key, hashes.SHA256())
        keep('key.pem', key.private_bytes(S.Encoding.PEM, S.PrivateFormat.PKCS8, S.NoEncryption())); keep('cert.pem', cert.public_bytes(S.Encoding.PEM))
    return str(c), str(k)
mark_of = lambda der: hashlib.sha256(der).digest()[:16]

# ---- the network
NEAR = [ipaddress.ip_network(n) for n in ('10.0.0.0/8', '172.16.0.0/12', '192.168.0.0/16', '169.254.0.0/16', '127.0.0.0/8')]
def near(a):  # is this an address of a network at home or in an office, and none of the internet?
    try: return any(ipaddress.ip_address(a) in n for n in NEAR)
    except ValueError: return False
def mine():  # the addresses of this computer in its network, the one that leads out first
    out = []
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        try: s.connect(('10.254.254.254', 1)); out.append(s.getsockname()[0])  # nothing is sent by that
        except OSError: pass
    try: out += socket.gethostbyname_ex(socket.gethostname())[2]
    except OSError: pass
    return [a for a in dict.fromkeys(out) if near(a) and not a.startswith('127.')][:4]
def one_hop(s): s.setsockopt(socket.IPPROTO_IP, socket.IP_TTL, 1); return s  # the first router on the way drops it: a door that somebody has opened in the router by mistake leads nowhere
class Wire:
    """Lines of JSON over TLS, both ways, in one thread: OpenSSL does not take two at the same connection"""
    MOST = 40_000_000
    def __init__(s, tls): s.s = tls; s.out = bytearray(); s.lock = threading.Lock(); s.bell, s.ring = socket.socketpair(); s.shut = False; tls.setblocking(False); s.bell.setblocking(False)
    def put(s, m):
        with s.lock: s.out += json.dumps(m, ensure_ascii=False).encode('utf-8') + b'\n'
        s.wake()
    def wake(s):
        try: s.ring.send(b'.')
        except OSError: pass
    def close(s): s.shut = True; s.wake()
    def run(s, heard):  # until one of the two goes. Every message goes to HEARD
        buf = bytearray(); wants = False
        try:
            while not s.shut:
                r, _, _ = select.select([s.s, s.bell], [s.s] if s.out or wants else [], [], 1) if not s.s.pending() else ([s.s], [], [])
                if s.bell in r:
                    try: s.bell.recv(4096)
                    except OSError: pass
                try:
                    while d := s.s.recv(65536):
                        buf += d
                        if len(buf) > s.MOST: return
                    return  # it has hung up
                except ssl.SSLWantReadError: wants = False
                except ssl.SSLWantWriteError: wants = True
                while (i := buf.find(b'\n')) >= 0:
                    l = bytes(buf[:i]); del buf[:i + 1]
                    try: m = json.loads(l)
                    except ValueError: return
                    if not isinstance(m, dict): return
                    heard(m)
                with s.lock: part = bytes(s.out[:262144])
                if part:
                    try: n = s.s.send(part)
                    except (ssl.SSLWantReadError, ssl.SSLWantWriteError): continue
                    with s.lock: del s.out[:n]
        except (OSError, ValueError): pass  # the other one has gone
        finally:
            s.shut = True
            for x in (s.s, s.bell, s.ring):
                try: x.close()
                except OSError: pass
def line_of(s, most=4000):  # the first line, before anything is known about whoever is there
    b = b''
    while not b.endswith(b'\n'):
        d = s.recv(1)
        if not d or len(b) > most: raise No('it has hung up')
        b += d
    m = json.loads(b)
    if not isinstance(m, dict): raise No('that is no message')
    return m
say = lambda s, m: s.sendall(json.dumps(m, ensure_ascii=False).encode('utf-8') + b'\n')

# ---- the computer that is used
class Door:
    """Lets those in who have a key, one after the other. SHOWS: bar(name) -> an object with .poll() (None while it lies there, 3 when Stop was pressed) and .kill()"""
    def __init__(s, shows, does, port=PORT, at=''):  # AT: '127.0.0.1' for a test, so that no firewall has to ask anybody
        s.shows, s.does = shows, does; s.live = {}; s.at = threading.RLock(); s.who = ''; s.until = 0; s.busy = 0; s.bar = None; s.over = False; s.trying = 0; s.here = set(mine()); s.asked = time.time(); c = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER); c.minimum_version = ssl.TLSVersion.TLSv1_3; c.load_cert_chain(*papers()); s.ctx = c
        for p in range(port, port + 6) if port else (0,):
            s.s = one_hop(socket.socket(socket.AF_INET, socket.SOCK_STREAM))
            if WIN: s.s.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
            try: s.s.bind((at, p)); break
            except OSError: s.s.close()
        else: raise No('no way in is free')
        s.s.listen(8); s.s.settimeout(.4); s.port = s.s.getsockname()[1]
    def open(s): return not s.over and load('door.json').get('port') == s.port
    def run(s):
        keep('door.json', {'port': s.port, 'pid': os.getpid(), 'since': time.time()})
        try:
            while s.open():
                s.look()
                try: c, a = s.s.accept()
                except TimeoutError: continue
                except OSError: break
                if not near(a[0]) or s.trying > 12: c.close(); continue
                threading.Thread(target=s.guest, args=(c,), daemon=True).start()
        finally: s.end()
    def look(s):  # now and then: whose key was taken back, who has finished, and whether Stop was pressed
        have = load('ais.json')
        if time.time() - s.asked > 15:
            s.asked = time.time(); now = set(mine())
            if s.here and now and not s.here & now: s.over = True  # carried into another network: nobody there was meant
        with s.at:
            for w, (name, k) in list(s.live.items()):
                if have.get(name, {}).get('key') != k: w.close()
            if s.bar and s.bar.poll() is not None: pressed = s.bar.poll() == 3; s.bar = None if not pressed else s.bar; s.over = s.over or pressed
            if s.who and not s.busy and time.time() > s.until: s.who = ''; s.bar and s.bar.kill(); s.bar = None
            elif s.who and not s.bar and not s.over: s.bar = s.shows(s.who)  # it was closed some other way: it comes back
    def end(s):
        s.over = True
        if load('door.json').get('port') == s.port: (HOME / 'door.json').unlink(missing_ok=True)
        for w in list(s.live): w.close()
        s.s.close(); s.bar and s.bar.kill()
    def turn(s, name):  # '' when it is the turn of this one, else why not
        with s.at:
            if s.over: return 'The person has stopped it'
            if s.who and s.who != name and (s.busy or time.time() < s.until): return f'{s.who} is using that computer at the moment. One at a time: try again in a minute'
            if s.who != name: s.bar and s.bar.kill(); s.bar = s.shows(name)
            s.who = name; s.busy += 1; return ''
    def guest(s, c):
        s.trying += 1; w = None
        try:
            one_hop(c).settimeout(6); t = s.ctx.wrap_socket(c, server_side=True); m = line_of(t)
            if 'code' in m: return s.joins(t, str(m['code']))
            k = hashed(str(m.get('key') or '')); name = next((n for n, x in load('ais.json').items() if hmac.compare_digest(x['key'], k)), '')
            if not name: time.sleep(1); return say(t, {'no': 'its key does not count here any more. The person can give it a new code: pc mcp let NAME'})
            say(t, {'ok': name}); c = None; w = Wire(t); s.trying -= 1
            with s.at: s.live[w] = name, k
            s.serves(w, name)
        except (OSError, ValueError, No): pass
        finally:
            with s.at: s.live.pop(w, None)
            if not w: s.trying -= 1; time.sleep(.05)
            try: c and c.close()
            except OSError: pass
    def joins(s, t, code):  # the code counts once
        h = hashed(code)
        def take(d):
            for k in [k for k, x in d.items() if x['until'] < time.time()]: d.pop(k)
            return d.pop(h, None)
        x = change('codes.json', take)
        if not x: time.sleep(1); return say(t, {'no': 'this code does not count: each one is good for one AI and for ten minutes. A new one: pc mcp let NAME'})
        key = b32(secrets.token_bytes(20)); change('ais.json', lambda d: d.__setitem__(x['name'], {'key': hashed(key), 'since': time.strftime('%Y-%m-%d'), 'last': ''})); say(t, {'key': key, 'name': x['name'], 'computer': socket.gethostname()})
    def serves(s, w, name):
        jobs = {}; one = threading.Lock()
        def do(m):
            n = m.get('n')
            try:
                if why := s.turn(name): return w.put({'n': n, 'ok': False, 'content': [{'type': 'text', 'text': why}]})
                try:
                    with one: ok, c = s.does(name, m, lambda p: jobs.__setitem__(n, p)) if not w.shut and not s.over else (False, [])
                finally:
                    jobs.pop(n, None)
                    with s.at: s.busy -= 1; s.until = time.time() + HOLD
                w.put({'n': n, 'ok': ok, 'content': c})
            except Exception as e: w.put({'n': n, 'ok': False, 'content': [{'type': 'text', 'text': f'{type(e).__name__}: {e}'}]})
        def heard(m):
            if 'cancel' in m: p = jobs.get(m['cancel']); p and p.kill()
            else: threading.Thread(target=do, args=(m,), daemon=True).start()
        change('ais.json', lambda d: name in d and d[name].update(last=time.strftime('%Y-%m-%d %H:%M'))); w.run(heard)
        for p in list(jobs.values()): p.kill()  # whoever has asked is gone: nothing goes on for them
FAR = ('yolo', 'allowed', 'library', 'browser', 'sleep', 'wake')  # besides what a tool server never does: these belong to the person at the computer
def does(name, m, begun):  # one call of the AI NAME, done here
    import pc_mcp as M
    if m.get('tool') == 'guide': return True, [{'type': 'text', 'text': M.guide()}]
    a = M.words(str(m.get('command') or ''))
    if a[:1] and a[0] in FAR: return False, [{'type': 'text', 'text': f'pc {a[0]} is for the person at that computer'}]
    return M.called(m.get('n'), str(m.get('command') or ''), str(m.get('lines') or ''), {**bare_env(), 'AGENT_SESSION_ID': 'net-' + name}, begun)
def bare_env(): return {k: v for k, v in os.environ.items() if not k.startswith(('PC_', 'CLAUDE', 'CODEX', 'AGENT_SESSION', 'GEMINI', 'CURSOR')) or k == 'PC_HOME'}  # not what the agent was given that happened to open the door
def apart(*a, **k):  # a process that goes on when this one ends
    return subprocess.Popen([sys.executable, str(pathlib.Path(__file__).resolve()), *a], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=bare_env(), cwd=str(pathlib.Path.home()), **({'creationflags': 0x08000008} if WIN else {'start_new_session': True}), **k)
class Shown:  # the bar, in a process of its own
    def __init__(s, name): s.p = apart('bar', name)
    def poll(s): return s.p.poll()
    def kill(s):
        try: s.p.kill()
        except OSError: pass
def bar(name):  # lies on the screen as long as somebody from the network is at work here. Its end: 3 when Stop was pressed
    text = f'"{name}" is using this computer from your network'
    if MAC:
        while True:
            r = subprocess.run(['osascript', '-e', 'on run a', '-e', f'display dialog (item 1 of a) with title "{BAR}" buttons {{"Stop"}} giving up after 3000', '-e', 'end run', text], capture_output=True, text=True)
            if 'Stop' in r.stdout and 'gave up:true' not in r.stdout: return 3
            if r.returncode: time.sleep(2)
    import tkinter as tk
    t = tk.Tk(); t.withdraw(); t.title(BAR); t.overrideredirect(True); t.attributes('-topmost', True); t.configure(bg='#d9480f'); out = [0]
    def stop(): out[0] = 3; t.destroy()
    tk.Label(t, text='\u25cf ' + text, bg='#d9480f', fg='white', font=('', 11), padx=14, pady=8).pack(side='left'); tk.Button(t, text='Stop', command=stop, font=('', 11, 'bold'), padx=14, takefocus=0).pack(side='left', padx=8, pady=5); t.update_idletasks()
    w, h = t.winfo_reqwidth(), t.winfo_reqheight(); t.geometry(f'{w}x{h}+{(t.winfo_screenwidth() - w) // 2}+{t.winfo_screenheight() - h - 70}'); t.deiconify()
    def up():  # nothing lies over it for long
        t.lift(); t.attributes('-topmost', True); t.after(1500, up)
    up(); t.mainloop(); return out[0]

# ---- the computer where the AI runs
def reach(x):  # a connection to the computer of whose code or note X was read, and proof that it is that one
    c = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT); c.minimum_version = ssl.TLSVersion.TLSv1_3; c.check_hostname = False; c.verify_mode = ssl.CERT_NONE; why = 'no answer'  # no authority knows this certificate: its mark, which came with the code, is what counts
    for a in [*x['at'], *([x['computer'] + '.local', x['computer']] if x.get('computer') else [])]:
        s = None
        try:
            ip = socket.gethostbyname(a)
            if not near(ip): continue
            s = one_hop(socket.socket(socket.AF_INET, socket.SOCK_STREAM)); s.settimeout(3); s.connect((ip, x['port'])); s.settimeout(8); t = c.wrap_socket(s)
            if not hmac.compare_digest(mark_of(t.getpeercert(True)), bytes.fromhex(x['mark'])): t.close(); why = 'another computer answers there, with another certificate. Nothing was sent to it'; continue
            return t, ip
        except OSError as e: why = why if 'certificate' in why else f'{type(e).__name__}: {e}'; s and s.close()
    raise No(f'it cannot be reached ({why}). Is it on, in the same network, and is the door open there: pc mcp on?')
class Far:
    """The other computer, for the tool server here: call(n, tool, command, lines) -> (did it work, what the agent gets to see). It connects when there is something to do, and again when the line was cut"""
    def __init__(s, name): s.name = name; s.wire = None; s.wait = {}; s.lock = threading.Lock()
    def line(s):
        with s.lock:
            if s.wire and not s.wire.shut: return s.wire
            x = load('computers.json').get(s.name)
            if not x: raise No(f'no computer called "{s.name}" is known here. pc mcp join CODE brings one')
            t, ip = reach(x); say(t, {'key': x['key']}); m = line_of(t)
            if 'ok' not in m: t.close(); raise No(f'{s.name} does not let it in: {m.get("no") or m}')
            if x['at'][:1] != [ip]: change('computers.json', lambda d: d[s.name].update(at=[ip, *[a for a in x['at'] if a != ip]][:5]))
            w = s.wire = Wire(t)
            def go():
                w.run(lambda m: (q := s.wait.pop(m.get('n'), None)) and (q.__setitem__(1, m), q[0].set()))
                for q in list(s.wait.values()): q[0].set()  # whoever waits hears that it is over
            threading.Thread(target=go, daemon=True).start(); return w
    def call(s, n, tool, command='', lines=''):
        try: w = s.line()
        except (No, OSError, ValueError) as e: return False, [{'type': 'text', 'text': f'{s.name}: {e}'}]
        q = s.wait[n] = [threading.Event(), None]; w.put({'n': n, 'tool': tool, 'command': command, 'lines': lines}); q[0].wait(); s.wait.pop(n, None)
        if q[1] is None: return False, [{'type': 'text', 'text': f'the line to {s.name} was cut in the middle: the person there has stopped it, or it was switched off. Look what is done before you repeat it'}]
        return bool(q[1].get('ok')), q[1].get('content') or []
    def cancel(s, n): s.wire and not s.wire.shut and s.wire.put({'cancel': n}); q = s.wait.get(n); q and q[0].set()

# ---- the words
def packed(port, at, mark, secret, computer): return 'PC1-' + b32(struct.pack('>HB', port, len(at)) + b''.join(ipaddress.ip_address(a).packed for a in at) + mark + secret + computer.encode('utf-8')[:40])
def unpacked(code):
    try:
        b = un32(re_(code).removeprefix('PC1')); port, n = struct.unpack('>HB', b[:3]); at = [str(ipaddress.ip_address(b[3 + 4 * i:7 + 4 * i])) for i in range(n)]; b = b[3 + 4 * n:]
        if len(b) < 32: raise ValueError
        return {'port': port, 'at': at, 'mark': b[:16].hex(), 'secret': b32(b[16:32]), 'computer': b[32:].decode('utf-8')}
    except (ValueError, struct.error): raise No('that is no whole code. It begins with PC1- and comes from "pc mcp let NAME" on the other computer') from None
re_ = lambda s: ''.join(c for c in s.upper() if c.isalnum())
ASK = [None]  # who asks the person: ask(question, *answers) -> the answer
def asked(q, yes):
    import pc_go as G
    if G.hidden(): raise No('nobody sees the desktop this runs on, so the person cannot be asked. They can do it in a terminal of their own')
    if not ASK[0]: import pc; ASK[0] = pc.ask
    if ASK[0](q, yes) != yes: raise No('the person did not allow it. Do not look for another way')
def opened():  # opens the door if it is shut -> its port
    d = load('door.json')
    if d:
        try: socket.create_connection(('127.0.0.1', d['port']), 1).close(); return d['port']
        except (OSError, KeyError): (HOME / 'door.json').unlink(missing_ok=True)  # it went with the last session
    papers(); apart('listen'); end = time.time() + 12
    while time.time() < end:
        if d := load('door.json'): return d['port']
        time.sleep(.05)
    raise No('the door could not be opened')
def program(): return os.path.realpath(getattr(sys, '_base_executable', None) or sys.executable)  # what the firewall sees: not the small file in the folder of the packages that starts it
def fenced(port=PORT):  # does the firewall of Windows keep the others away from this Python? 'blocks': there is a rule against it
    if not WIN: return ''
    try: import win32com.client as w; p = w.Dispatch('HNetCfg.FwPolicy2'); now = p.CurrentProfileTypes; rules = [r for r in p.Rules if r.Enabled and r.Direction == 1 and (r.ApplicationName or '').lower() == program().lower() and r.Profiles & now]
    except Exception: return ''  # it cannot be asked: then nothing is claimed
    if any(r.Action == 0 for r in rules): return 'blocks'
    if any(r.Action == 1 for r in rules): return ''
    return 'closed' if any(now & k and p.FirewallEnabled(k) and p.DefaultInboundAction(k) == 0 for k in (1, 2, 4)) else ''
def unfence():  # asks Windows to let the neighbours reach this one program at these ports, and nobody from further away. Windows asks the person
    import ctypes; e = program(); f = 'netsh advfirewall firewall'; ctypes.windll.shell32.ShellExecuteW(None, 'runas', 'cmd.exe', f'/c "{f} delete rule name=all dir=in program="{e}" & {f} add rule name="pc from the network" dir=in action=allow program="{e}" protocol=TCP localport={PORT}-{PORT + 5} remoteip=localsubnet profile=any"', None, 0); end = time.time() + 25
    while fenced() and time.time() < end: time.sleep(.5)
    return not fenced()
def through():  # what is to be said about the firewall, once the person has allowed the rest
    if not fenced() or unfence(): return ''
    return f'\n\nThe firewall of Windows still keeps the others away. Only you can change that: run this again and say yes when Windows asks, or let "{pathlib.Path(program()).name}" in {pathlib.Path(program()).parent} through under Windows Security, Firewall & network protection.'
def main(a):
    c, rest = (a[0], a[1:]) if a else ('', [])
    if c == 'let' and rest:
        name = ' '.join(' '.join(rest).split())[:40]; old = load('ais.json')
        asked(f'Let "{name}" use this computer from your network?\n\nIt can then do whatever you can do here, until you take that back. While it is at work a bar on the screen says so, with a button that stops it.' + ('\n\nWindows will then ask you whether its firewall may let your network reach pc.' if fenced() else '') + ('\n\nIt has a key already. A new one takes its place.' if name in old else ''), 'Let it in')
        port = opened(); secret = b32(secrets.token_bytes(16)); change('codes.json', lambda d: d.__setitem__(hashed(secret), {'name': name, 'until': time.time() + CODE_FOR})); der = ssl.PEM_cert_to_DER_cert((HOME / 'cert.pem').read_text()); at = mine()
        if not at: raise No('this computer is in no network at the moment')
        print(f'"{name}" may come in. On the computer where it runs, with pc installed there as well, within ten minutes:\n\npc mcp join {packed(port, at, mark_of(der), un32(secret), socket.gethostname())}\n\nThe code counts once. Give it to nobody else. Take the key back: pc mcp drop "{name}". Shut the door for all: pc mcp off. It also shuts when you sign out or take the computer to another network.{through()}')
    elif c == 'join' and rest:
        x = unpacked(rest[0]); t, ip = reach(x); say(t, {'code': x['secret']}); m = line_of(t); t.close()
        if 'key' not in m: raise No(m.get('no') or 'it was not taken')
        name = ' '.join(rest[1:]) or str(m['computer']).lower(); change('computers.json', lambda d: d.__setitem__(name, {'at': [ip, *[q for q in x['at'] if q != ip]], 'port': x['port'], 'mark': x['mark'], 'key': m['key'], 'computer': x['computer']}))
        exe = str(HOME.parent / 'bin' / ('pc.exe' if WIN else 'pc')); print(f'{name} is known here now, and knows this AI as "{m["name"]}". For the settings of the AI:\n\n' + json.dumps({'mcpServers': {f'pc-{name}': {'command': exe, 'args': ['mcp', 'at', name]}}}) + f'\n\nClaude Code: claude mcp add "pc-{name}" -- pc mcp at "{name}"')
    elif c == 'at' and rest:
        import pc_mcp as M; f = Far(' '.join(rest)); M.serve(lambda n, tool, command, lines: f.call(n, tool, command, lines), f.cancel, f.name)
    elif c == 'drop' and rest:
        name = ' '.join(rest); there = change('ais.json', lambda d: d.pop(name, None)); here = change('computers.json', lambda d: d.pop(name, None))
        if not there and not here: raise No(f'nobody is called "{name}" here. ' + known())
        print(f'"{name}" has no key any more' if there else f'{name} is forgotten here')
    elif c == 'off': (HOME / 'door.json').unlink(missing_ok=True); print('the door is shut: nobody in the network can use this computer')
    elif c == 'on':
        if not (n := load('ais.json')): raise No('nobody has a key yet: pc mcp let NAME')
        asked('Let these AIs in your network use this computer again?\n\n' + '\n'.join(n) + '\n\nThey can then do whatever you can do here.', 'Let them in'); opened(); print('the door is open for: ' + ', '.join(n) + '. Shut it: pc mcp off. It also shuts when you sign out or take the computer to another network.' + through())
    elif c == 'list': print(known())
    elif c == 'listen': Door(Shown, does).run()
    elif c == 'bar': return bar(' '.join(rest))
    else: raise No(__doc__.split('\n', 1)[1].rsplit('\nWhat goes', 1)[0])
    return 0
def known():
    d, n, x = load('door.json'), load('ais.json'), load('computers.json'); return '\n'.join([f'the door is {"open" if d else "shut"}: ' + ('these AIs can use this computer from the network' if d else 'nobody in the network can use this computer'), *(f'  {k}: since {v["since"]}, last here {v["last"] or "never"}' for k, v in n.items()), *(['computers that can be used from here:'] if x else []), *(f'  {k}: pc mcp at "{k}"' for k in x)])
def start(a):
    try: return main(a)
    except No as e: print(e, file=sys.stderr); return 1
if __name__ == '__main__': sys.exit(start(sys.argv[1:]))
