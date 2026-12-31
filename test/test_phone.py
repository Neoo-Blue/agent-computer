# The answer from the phone: the sealing against the examples of the standards, the letters with a made-up phone, the window and the phone at the same time, and the page itself in an invisible Chrome.
# The letter box and the service for notifications are servers of our own in here: nothing leaves this computer, and no window comes up. "python test_phone.py page" does only the page, "window" only the real window of this computer: that one comes up three times for some seconds, and nobody has to press anything.
# PC_TEST_BOX=http://127.0.0.1:8787/box tries it with the real letter box (letterbox/README.md says how to run that one here)
import base64, collections, contextlib, hashlib, http.server, io, json, os, pathlib, re, shutil, subprocess, sys, tempfile, threading, time, types, urllib.parse
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); sys.stdout.reconfigure(encoding='utf-8'); T = pathlib.Path(tempfile.mkdtemp(prefix='pcphone')); import atexit; atexit.register(shutil.rmtree, T, True); os.environ['PC_HOME'] = str(T); os.environ['PC_ALONE'] = '1'
import pc_phone as P
bad = 0; ONLY = sys.argv[1:]
def check(name, got, want=True): global bad; ok = got == want; bad += not ok; print('ok  ' if ok else 'BAD ', name, '' if ok else f'\n     got  {got!r}\n     want {want!r}', flush=True)
def until(f, secs=6):
    end = time.time() + secs
    while not (r := f()) and time.time() < end: time.sleep(.02)
    return r
PHONE_DIR = pathlib.Path(__file__).resolve().parents[1] / 'phone'

# ---- the letter box, as ntfy has it, the service for notifications, and the page
class Here(http.server.BaseHTTPRequestHandler):
    kept = collections.defaultdict(list); bell = threading.Condition(); rung = []; codes = {}; down = False; lines = 0
    def log_message(s, *a): pass
    def gives(s, body, kind='application/json', code=200):
        s.send_response(code); s.send_header('Content-Type', kind); s.send_header('Content-Length', str(len(body))); s.send_header('Access-Control-Allow-Origin', '*'); s.end_headers(); s.wfile.write(body)
    def do_POST(s):
        b = s.rfile.read(int(s.headers['Content-Length'])); w = Here
        if w.down: return s.gives(b'', code=503)
        if s.path.startswith('/push/'):
            if (c := w.codes.get(s.path, 201)) == 201: w.rung.append((s.path, {k.lower(): v for k, v in s.headers.items()}, b))
            return s.gives(b'', code=c)
        topic = s.path.removeprefix('/box/'); m = {'id': os.urandom(6).hex(), 'time': int(time.time()), 'event': 'message', 'topic': topic, 'message': b.decode()}
        with w.bell: w.kept[topic].append(m); w.bell.notify_all()
        s.gives(json.dumps(m).encode())
    def do_GET(s):
        w = Here; path, _, q = s.path.partition('?'); q = dict(urllib.parse.parse_qsl(q))
        if w.down: return s.gives(b'', code=503)
        if path.startswith('/phone/'):
            f = PHONE_DIR / (path[7:] or 'index.html')
            if f.parent != PHONE_DIR or not f.is_file(): return s.gives(b'', code=404)
            return s.gives(f.read_bytes().replace(b'connect-src https: wss:', b'connect-src https: wss: http://127.0.0.1:* ws://127.0.0.1:*').replace(b'SLOW = 7000', b'SLOW = 700'), {'.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.png': 'image/png', '.webmanifest': 'application/manifest+json'}[f.suffix])
        topic, _, kind = path.removeprefix('/box/').partition('/'); since = q.get('since', '0'); since = float(since) if re.fullmatch(r'\d+', since) else 0; old = lambda: [m for m in w.kept[topic] if m['time'] >= since]
        if kind not in ('json', 'ws'): return s.gives(b'', code=404)
        if q.get('poll'): return s.gives(b''.join(json.dumps(m).encode() + b'\n' for m in old()), 'application/x-ndjson')
        gone = threading.Event(); told = set(); w.lines += 1
        if kind == 'ws':  # a letter in a frame of its own
            s.wfile.write(b'HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: ' + base64.b64encode(hashlib.sha1(s.headers['Sec-WebSocket-Key'].encode() + b'258EAFA5-E914-47DA-95CA-C5AB0DC85B11').digest()) + b'\r\n\r\n'); lock = threading.Lock()
            def send(b):
                with lock: s.wfile.write(b'\x81' + (bytes([len(b)]) if len(b) < 126 else b'\x7e' + len(b).to_bytes(2)) + b)
            def hears():
                with contextlib.suppress(OSError, ValueError):
                    while len(h := s.rfile.read(2)) == 2 and h[0] & 15 != 8:
                        mask = s.rfile.read(4); text = bytes(x ^ mask[i % 4] for i, x in enumerate(s.rfile.read(h[1] & 127))); text == b'ping' and send(b'pong')
                gone.set()
            threading.Thread(target=hears, daemon=True).start()
        else: s.send_response(200); s.send_header('Content-Type', 'application/x-ndjson'); s.end_headers(); send = lambda b: s.wfile.write(b + b'\n')
        say = lambda **m: send(json.dumps({'id': 'x', 'time': int(time.time()), 'topic': topic, **m}).encode())
        try:
            say(event='open')
            while not w.down and not gone.is_set():
                with w.bell: new = [m for m in old() if m['id'] not in told] or w.bell.wait(.5) and [] or []
                for m in new: told.add(m['id']); say(**m)
                if not new and kind == 'json': say(event='keepalive')
        except OSError: pass
        w.lines -= 1
        with contextlib.suppress(OSError): s.connection.shutdown(2)  # or whoever still reads there would hold it open
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Here); srv.daemon_threads = True; srv.handle_error = lambda *a: None; threading.Thread(target=srv.serve_forever, daemon=True).start(); U = f'http://127.0.0.1:{srv.server_port}'; BOX = os.environ.get('PC_TEST_BOX') or U + '/box'; OURS = BOX.startswith(U)

class Phone:  # what the page does, in Python
    def __init__(s, name='Pixel 8', rings=True):
        s.name, s.d, s.e, s.v, s.auth = name, 7919 + int.from_bytes(os.urandom(16)), 104729 + int.from_bytes(os.urandom(16)), 1299709 + int.from_bytes(os.urandom(16)), os.urandom(16); s.sign = P.flat(P.times(s.d)); s.key = os.urandom(32); s.topic = s.number = None; s.at = f'/push/{os.urandom(4).hex()}'; s.rings = rings
    def push(s): return {'endpoint': U + s.at, 'p256dh': P.b64(P.flat(P.times(s.e))), 'auth': P.b64(s.auth), 'd': P.b64(s.v.to_bytes(32))} if s.rings else None
    def comes(s, code, wait=True):
        topic, key = P.by_code(code); s.number = P.number(s.sign, s.key); P.post(BOX, topic, P.closed(key, {'name': s.name, 'sign': P.b64(s.sign), 'key': P.b64(s.key), 'push': s.push()}, 'meet')); m = until(lambda: next((d for x in P.lying(BOX, topic, 0) if (d := P.opened(key, x, 'met'))), None)) if wait else None
        if m and m.get('ok'): s.topic = m['topic']; s.computer = m['n']
        return m
    def letter(s, what, key=None, d=None): t = json.dumps(what); return P.closed(key or s.key, {'d': t, 's': P.b64(P.signed(d or s.d, b'pc answer 1\n' + t.encode()))}, 'answer')
    def writes(s, what, **k): P.post(BOX, s.topic + 'a', s.letter(what, **k))
    def has(s): return [d for x in P.lying(BOX, s.topic, 0) if (d := P.opened(s.key, x, 'question'))]
    def asked(s, q=None): return until(lambda: next((d for d in reversed(s.has()) if 'q' in d and (q is None or q in (d['q'], d['id']))), None))
    def questions(s): return sum('q' in d for d in s.has())
    def says(s, d, a, **more): s.writes({'id': d['id'], 'h': P.its(d['q'], d['a']), 'a': a, **more})
    def told(s):  # its notifications, opened as its browser does it
        out = []
        for at, h, b in Here.rung:
            if at != s.at: continue
            mine = P.flat(P.times(s.e)); salt, theirs = b[:16], b[21:86]; ikm = P.hkdf(s.auth, P.times(s.e, P.point(theirs))[0].to_bytes(32), b'WebPush: info\0' + mine + theirs, 32); text = P.gcm(P.hkdf(salt, ikm, b'Content-Encoding: aes128gcm\0', 16), P.hkdf(salt, ikm, b'Content-Encoding: nonce\0', 12), b[86:], opens=True); assert text[-1:] == b'\2'; out.append((json.loads(text[:-1]), h))
        return out
def meets(phone, yes=True, **k):
    said = []; m = P.Meeting(lambda q, *a: (said.append(q), 'Yes, it is mine' if yes else 'No')[1], page=U + '/phone/', box=BOX, **k); r = phone.comes(m.code); m.over.wait(5); return m, said, r
def forget_all(): P.KEPT.unlink(missing_ok=True); P.OPEN.unlink(missing_ok=True); Here.rung.clear(); Here.codes.clear(); P.CALM = .05; P.AGAIN = .15, .15, .15

if not ONLY:
    h = bytes.fromhex; text = h('d9313225f88406e5a55909c5aff5269a86a7a9531534f7da2e4c303d8a318a721c3c0c95956809532fcf0e2449a6b525b16aedf5aa0de657ba637b39'); more = h('feedfacedeadbeeffeedfacedeadbeefabaddad2'); iv = h('cafebabefacedbaddecaf888'); k = 'feffe9928665731c6d6a8f9467308308'
    for key, want in ((k, '42831ec2217774244b7221b784d0d49ce3aa212f2c02a4e035c17e2329aca12e21d514b25466931c7d8f6a5aac84aa051ba30b396a0aac973d58e0915bc94fbc3221a5db94fae95ae7121a47'), (k * 2, '522dc1f099567d07f47f37a32a84427d643a8cdcbfe5c0c97598a2bd2555d1aa8cb08e48590dbb3da7b08b1056828838c5f61e6393ba7a0abcc9f66276fc6ece0f4e1768cddf8853bb2d551b')):
        c = P.gcm(h(key), iv, text, more); check(f'AES-GCM with {len(key) * 4} bits, as in its standard', (c.hex(), P.gcm(h(key), iv, c, more, True)), (want, text))
    def refused(f):
        try: f(); return False
        except ValueError: return True
    check('one bit changed, in the text, the seal or what goes with it: the letter is refused', [refused(lambda: P.gcm(h(k), iv, x, m, True)) for x, m in ((bytes([c[0] ^ 1]) + c[1:], more), (c[:-1] + bytes([c[-1] ^ 1]), more), (c, more[:-1]), (b'', more))], [True] * 4)
    U_ = h('0460FED4BA255A9D31C961EB74C6356D68C049B8923B61FA6CE669622E60F29FB67903FE1008B8BC99A41AE9E95628BC64F2F1B20C2D7E9F5177A3C294D4462299'); d_ = 0xC9AFA9D845BA75166B5C215767B1D6934E50C3DB36E89B127B8A622B120F6721; s1 = h('EFD48B2AACB6A8FD1140DD9CD45E81D69D2C877B56AAF991C34D0EA84EAF3716F7CB1C942D657C41D436C7A1B6E29F65F3E900DBB9AFF4064DC4AB2F843ACDA8')
    check('signatures, as in RFC 6979', (P.flat(P.times(d_)) == U_, P.is_signed(U_, b'sample', s1), P.is_signed(U_, b'samplf', s1), P.is_signed(U_, b'sample', s1[:-1] + b'\0'), P.is_signed(U_, b'sample', bytes(64)), P.is_signed(U_, b'x', P.signed(d_, b'x'))), (True, True, False, False, False, True))
    check('a point beside the curve is no key', refused(lambda: P.point(U_[:-1] + bytes([U_[-1] ^ 1]))) and refused(lambda: P.point(b'\4' + bytes(64))) and refused(lambda: P.point(U_[:-1])), True)
    got = {}; real = P.ask_net, P.secrets, P.json; as_ = int.from_bytes(P.raw('yfWPiYE-n46HLnH0KqZOF1fJJU3MYrct3AELtAQ-oRw')); P.secrets = types.SimpleNamespace(randbelow=lambda n: as_ - 1, token_bytes=lambda n: P.raw('DGv6ra1nlYgDCS1FRnbzlw')); P.json = types.SimpleNamespace(dumps=lambda w, **k_: w if isinstance(w, str) else json.dumps(w, **k_))
    P.ask_net = lambda url, data=None, secs=0, **k_: got.update(body=data, **k_) or contextlib.nullcontext(types.SimpleNamespace(status=201))
    P.ring({'endpoint': 'https://push.example.net/push/JzLQ3raZJfFBR0aqvOMsLrt54w4rJUsV', 'p256dh': 'BCVxsr7N_eNgVRqvHtD0zTZsEc6-VV-JvLexhqUzORcxaOzi6-AYWXvTBHm4bjyPjs7Vd8pZGH6SRpkNtoIAiw4', 'auth': 'BTBZMqHH6r4Tts7J_aSIgg', 'd': P.b64(d_.to_bytes(32))}, 'When I grow up, I want to be a watermelon'); P.ask_net, P.secrets, P.json = real
    check('a notification, as in RFC 8291', P.b64(got['body']), 'DGv6ra1nlYgDCS1FRnbzlwAAEABBBP4z9KsN6nGRTbVYI_c7VJSPQTBtkgcy27mlmlMoZIIgDll6e3vCYLocInmYWAmS6TlzAC8wEqKK6PBru3jl7A_yl95bQpu6cVPTpK4Mqgkf1CXztLVBSt2Ks3oZwbuwXPXLWyouBWLVWGNWQexSgSxsj_Qulcy4a-fN')
    # the square: these two were read by OpenCV, and are the same as those of another program (segno)
    sq = lambda t: P.sha(''.join('01'[c] for r in P.square(t) for c in r).encode()).hex()[:16]; check('the square for the camera', (sq('https://neoo-blue.github.io/agent-computer/phone/#ABCDE-FGHJK'), sq('x' * 106), P.square('x' * 107), len(P.square('https://neoo-blue.github.io/agent-computer/phone/#ABCDE-FGHJK'))), ('da3d2d9f3d106dde', '7c10b09ae528505d', None, 33))

    # ---- the first meeting
    forget_all(); a = Phone(); m, said, r = meets(a); kept = P.phones()
    check('a phone that has the code is asked about, with the number that it shows itself', (len(said), a.name in said[0], a.number in said[0], m.how, r['ok'], r['n'] == P.here()), (1, True, True, '', True, True))
    check('and written down: only the open half of the key that signs', ([x['name'] for x in kept], P.raw(kept[0]['sign']) == a.sign, a.topic == kept[0]['topic'], P.b64(a.d.to_bytes(32)) in P.KEPT.read_text()), (['Pixel 8'], True, True, False))
    check('the link says where the page is, the code, and another letter box than the usual one', (m.link, P.Meeting(lambda *q: 'No', box='https://ntfy.example.org/').link.split('#')[1][11:]), (f'{U}/phone/#{m.code}&{BOX}', '&https://ntfy.example.org'))
    b_ = Phone('Other'); m, said, r = meets(b_, yes=False); check('not theirs: nothing is written down, and the phone hears it', (r, 'did not say' in m.how, [x['name'] for x in P.phones()]), ({'no': True}, True, ['Pixel 8']))
    m = P.Meeting(lambda *q: said.append(q) or 'Yes, it is mine', page=U + '/phone/', box=BOX); said.clear(); t_ = P.by_code(m.code)[0]; P.post(BOX, t_, P.closed(os.urandom(32), {'name': 'x', 'sign': P.b64(a.sign), 'key': P.b64(a.key)}, 'meet')); P.post(BOX, t_, 'nonsense'); time.sleep(.4); check('a letter that was not sealed with the code is no phone', (said, m.over.is_set()), ([], False)); c = Phone('Third', rings=False); c.comes(m.code); m.over.wait(5); check('and the right one after it is', [x['name'] for x in P.phones()], ['Pixel 8', 'Third'])
    was = a.topic; m, said, r = meets(a); check('the same phone once more: it is there once, in the same box, with a new key', ([x['name'] for x in P.phones()], a.topic == was), (['Third', 'Pixel 8'], True)); P.keep({'sign': P.b64(c.sign)}); check('one is forgotten, the other stays', [x['name'] for x in P.phones()], ['Pixel 8'])

    d_ = Phone('Slow'); d_.rings = False; meets(d_); d_.rings = True; d_.writes({'push': d_.push()}); check('where its notifications go may come after the meeting', until(lambda: next((x['push'] for x in P.phones() if x['name'] == 'Slow'), None)), d_.push()); P.keep({'sign': P.b64(d_.sign)})

    # ---- a question
    Q = 'The AI wants to press "Publish" in shop.example.\n\nNew page “Ä 书”'; W = 'Just once', 'Always here'
    x = P.asked(Q, W); d = a.asked(); check('the question is there, whole', (d['q'], d['a'], d['n'], until(lambda: x.sent), x.late), (Q, list(W), P.here(), True, False)); lies = json.dumps(P.lying(BOX, a.topic, 0)); check('and nobody in between can read it', [w in lies or P.b64(w.encode())[2:-3] in lies for w in ('Publish', 'shop.example', P.here())], [False] * 3)
    until(lambda: a.told()); (n, head), = a.told(); t_, k_ = re.fullmatch(r'vapid t=(\S+), k=(\S+)', head['authorization']).groups(); claim = json.loads(P.raw(t_.split('.')[1])); note = n['notification']
    check('the phone is told: what is asked, where, and which page', (n['web_push'], note['title'], note['body'], note['navigate'], note['tag'] == d['id']), (8030, f'pc asks: {P.here()}', Q, U + '/phone/', True)); check('as the service wants it: signed for that phone, for some hours, in a hurry', (P.is_signed(P.raw(k_), t_.rsplit('.', 1)[0].encode(), P.raw(t_.rsplit('.', 1)[1])), P.raw(k_) == P.flat(P.times(a.v)), claim['aud'], 0 < claim['exp'] - time.time() < 86400, head['urgency'], head['ttl'], head['content-encoding']), (True, True, U, True, 'high', '1800', 'aes128gcm'))
    e = Phone('Thief'); e.topic, e.key = a.topic, a.key
    for name, f in (('with another key', lambda: e.says(d, 'Just once')), ('to another question', lambda: a.writes({'id': P.b64(os.urandom(16)), 'h': P.its(Q, W), 'a': 'Just once'})), ('to other words', lambda: a.writes({'id': d['id'], 'h': P.its(Q + '!', W), 'a': 'Just once'})), ('that nobody has offered', lambda: a.says(d, 'Always')), ('without a signature', lambda: P.post(BOX, a.topic + 'a', P.closed(a.key, {'d': json.dumps({'id': d['id'], 'h': P.its(Q, W), 'a': 'Just once'})}, 'answer'))), ('that is a question itself', lambda: P.post(BOX, a.topic + 'a', P.closed(a.key, {'d': '1', 's': ''}, 'question')))): f(); time.sleep(.15); check(f'an answer {name} is none', x.answer, None)
    t0 = time.time(); a.says(d, 'Just once'); until(lambda: x.answer); check('the answer of the phone', (x.answer, time.time() - t0 < 1.5), ('Just once', True)); x.done(x.answer); over = until(lambda: next((q for q in a.has() if 'over' in q), None)); check('and the phone hears that it has arrived', (over['id'] == d['id'], over['over'], over['here']), (True, 'Just once', False))
    time.sleep(.3); check('nobody goes on listening', threading.active_count() < 25, True)
    y = P.asked(Q, W); time.sleep(.4); check('the next time it is another question: the old answer does not count for it', (y.late, y.id != x.id, y.answer), (False, True, None))
    # nobody answers at first
    y.done(); a.says(a.asked(y.id), 'Just once'); time.sleep(.1); z = P.asked(Q, W); check('an answer that came late counts for the same question, at once', (z.late, z.id == y.id, z.answer), (True, True, 'Just once')); z.done(z.answer); z = P.asked(Q, W); time.sleep(.3); check('and only once', (z.late, z.answer), (False, None))
    n = len(a.told()); z.done(); u = P.asked(Q, W); time.sleep(.5); check('asked again while it is open: it does not ring once more, and there is no second question', (u.late, u.id == z.id, len(a.told()) - n, sum(q.get('id') == z.id for q in a.has())), (True, True, 0, 1)); a.says(a.asked(u.id), 'No'); until(lambda: u.answer); check('and an answer still comes', u.answer, 'No'); u.done('No')
    z = P.asked(Q, W); d = a.asked(z.id); z.done(); a.says(d, 'Just once'); a.says(d, 'No'); z = P.asked(Q, W); check('whoever thinks again before it was heard is heard with the last word', z.answer, 'No'); z.done('No')
    z = P.asked(Q, W); until(lambda: z.sent); z.done(); s_, P.STAYS = P.STAYS, 0; time.sleep(.05); a.says(a.asked(z.id), 'Just once'); z = P.asked(Q, W); P.STAYS = s_; time.sleep(.3); check('after its time an answer does not count any more', (z.late, z.answer), (False, None)); z.done('No')
    P.CALM = .8; n = len(a.told()); z = P.asked('Quick?', ('Yes',)); a.asked('Quick?'); z.done('Yes'); time.sleep(1.1); check('answered at the computer within a moment: the phone does not ring', len(a.told()) - n, 0); check('but it knows', until(lambda: next(((q['over'], q['here']) for q in a.has() if q.get('id') == z.id and 'over' in q), None)), ('Yes', True)); P.CALM = .05
    check('too long to be read there: only at the computer', P.asked('x' * 1500, ('Yes',)), None)
    # its notifications have moved, or ended
    Here.codes[a.at] = 410; z = P.asked('One', ('Yes',)); until(lambda: z.trouble); check('its notifications have ended: that is told', 'notifications have ended' in z.trouble, True); z.done('No'); a.at = '/push/new'; a.writes({'push': a.push()}); time.sleep(.1); z = P.asked('Two', ('Yes',)); until(lambda: a.told()); check('they go elsewhere now, and the phone has said so: they arrive there', (len(a.told()), z.trouble, P.phones()[0]['push']['endpoint']), (1, '', U + '/push/new')); z.done('No')
    n = len(a.told()); Here.codes[a.at] = 410; z = P.asked('New there?', ('Yes',)); threading.Timer(.25, Here.codes.clear).start(); until(lambda: len(a.told()) > n); check('not every server of the service knows a new address at once: it is rung again', (len(a.told()) - n, z.trouble), (1, '')); z.done('No')
    Here.codes['/push/new'] = 429; z = P.asked('Three', ('Yes',)); until(lambda: z.trouble); check('the service has enough of us: told as well', '429' in z.trouble, True); a.at = '/push/third'; a.says(a.asked('Three'), 'Yes', push=a.push()); until(lambda: z.answer); check('an answer can bring the new address along', (z.answer, until(lambda: P.phones()[0]['push']['endpoint'] == U + '/push/third')), ('Yes', True)); z.done('Yes')
    b_ = Phone('Tablet'); meets(b_); z = P.asked('Both?', ('Yes',)); d = b_.asked('Both?'); check('two phones: both are asked', a.asked('Both?')['id'] == d['id'], True); b_.says(d, 'Yes'); until(lambda: z.answer); check('and the first answer counts', z.answer, 'Yes'); z.done('Yes'); check('the other one hears of it', until(lambda: next((q['over'] for q in a.has() if q.get('id') == d['id'] and 'over' in q), None)), 'Yes')
    Here.codes[b_.at] = 410; b_.writes({'gone': True}); z = P.asked('Still?', ('Yes',)); until(lambda: 'does not answer' in z.trouble); check('one that has forgotten this computer is not asked again', [x['name'] for x in P.phones()], ['Pixel 8']); b_.at = '/push/late'; b_.writes({'push': b_.push()}); time.sleep(.3); check('and does not come back with a late letter', [x['name'] for x in P.phones()], ['Pixel 8']); z.done('No')
    if OURS: Here.down = True; t0 = time.time(); z = P.asked('Down?', ('Yes',)); until(lambda: z.trouble); check('no way to the letter box: told, and nobody waits for it', ('was not reached' in z.trouble, z.sent, time.time() - t0 < 3), (True, False, True)); z.done('No'); Here.down = False

    # ---- the window and the phone at the same time
    import pc
    class Part:
        def __init__(s, up, text='', command=None, **k): s.top = up.top; command and s.top.buttons.update({text: command})
        def pack(s, **k): pass
    class Top:
        def __init__(s): s.top = s; s.buttons, s.told, s.over = {}, {}, threading.Event(); shown.append(s)
        def bind(s, what, f): s.told[what] = f
        def update(s): [f(types.SimpleNamespace(widget=s)) for f in s.told.values()]
        def after(s, ms, f): t = threading.Timer(ms / 1000, lambda: s.over.is_set() or f()); t.daemon = True; t.start()
        def mainloop(s): s.over.wait(9)
        def destroy(s): s.over.set()
        def __getattr__(s, n): return lambda *a, **k: None
    shown = []; real = sys.modules.get('tkinter'), pc.MAC, os.environ.get('DISPLAY'), pc.asking, pc.RAISED; sys.modules['tkinter'] = type(sys)('tkinter'); vars(sys.modules['tkinter']).update(Tk=Top, Label=Part, Frame=Part, Button=Part); os.environ['DISPLAY'] = ':0'; pc.MAC = False; pc.ASKS_FOR = 2
    def asks(q, *yes, **k): out = []; t = threading.Thread(target=lambda: out.append((pc.ask(q, *yes, **k), pc.ask.silent, pc.ask.there)), daemon=True); t.start(); return out, t
    n = len(shown); out, t = asks('Phone first', 'Just once'); d = a.asked('Phone first'); until(lambda: len(shown) > n); a.says(d, 'Just once'); t.join(5); check('answered on the phone: the window goes away by itself', (out, shown[-1].over.is_set()), ([('Just once', False, True)], True))
    n = len(shown); out, t = asks('Window first', 'Just once'); d = a.asked('Window first'); until(lambda: len(shown) > n and shown[-1].buttons); shown[-1].buttons['Just once'](); t.join(5); check('answered in the window: that counts, and the phone hears it', (out, until(lambda: next(((q['over'], q['here']) for q in a.has() if q.get('id') == d['id'] and 'over' in q), None))), ([('Just once', False, False)], ('Just once', True)))
    out, t = asks('Nobody', 'Just once'); t.join(6); check('nobody answers: no, and the agent is told that it stays open on the phone', (out, 'stays open on their phone' in pc.ask.rest), ([('No', True, False)], True)); n = len(shown); a.says(a.asked('Nobody'), 'Just once'); time.sleep(.1); out, t = asks('Nobody', 'Just once'); t.join(5); check('answered since: the same order goes through, without a window', (out, len(shown) - n), ([('Just once', False, True)], 0))
    check('without a phone the agent hears that there could be one, and with one it does not', (pc.ask.hint, (forget_ := pc.PHONE) and setattr(pc, 'PHONE', T / 'none'), asks('Alone', 'Yes')[1].join(6), pc.ask.rest, 'pc phone' in pc.ask.hint, setattr(pc, 'PHONE', forget_)), ('', None, None, '', True, None))
    pc.IN_A_JOB, pc.L.MAIN.job = 6, types.SimpleNamespace(whole=True, asks=None, began=time.time()); out, t = asks('In a job', 'Just once'); d = a.asked('In a job'); time.sleep(2.8); still = t.is_alive(); a.says(d, 'Just once'); t.join(5); pc.L.MAIN.job = None; check('a whole job goes on without a call: it waits longer for the phone', (still, out), (True, [('Just once', False, True)]))
    n = a.questions(); out, t = asks('Only here', 'Allow', here=True); until(lambda: shown[-1].buttons.get('Allow') and not shown[-1].over.is_set()); shown[-1].buttons['No'](); t.join(5); check('what gives rights is asked at the computer only', (out, a.questions() - n), ([('No', False, False)], 0)); pc.RAISED = True; out, t = asks('As administrator', 'Allow'); until(lambda: not shown[-1].over.is_set()); shown[-1].buttons['No'](); t.join(5); pc.RAISED = real[4]; check('and whatever runs as administrator asks nowhere else', (out, a.questions() - n), ([('No', False, False)], 0))
    if not pc.WIN:
        os.environ.pop('DISPLAY'); out, t = asks('No screen', 'Just once'); a.says(a.asked('No screen'), 'Just once'); t.join(5); check('a computer without a screen: the phone answers', out, [('Just once', False, True)]); forget_, P.KEPT = P.KEPT, T / 'none'; pc.PHONE = T / 'none'; check('and without one the answer is no, as before', (pc.ask('x', 'Yes'), pc.ask.silent), ('No', False)); P.KEPT = pc.PHONE = forget_
    w = {'app_name': 'mail.exe', 'title': 'Mail', 'id': 'w1', 'bounds': {'x': 0, 'y': 0, 'width': 9, 'height': 9}}; pc.asking = lambda: True; why = []
    def order():
        try: pc.ONCE.clear(); pc.permit(w, 'Send'); return 'pressed'
        except pc.Fail as e: return str(e)
    r = order(); check('a button that sends: nothing is pressed without an answer, and the agent knows how to go on', ('has not answered' in r, 'give the same order again' in r, 'did not allow' in r), (True, True, False)); a.says(a.asked(), 'Just once'); time.sleep(.1); check('and with one it is', (order(), a.asked()['q']), ('pressed', 'The AI wants to press "Send" in mail.\n\nMail')); t = threading.Thread(target=lambda: why.append(order())); t.start(); time.sleep(.3); a.says(a.asked(), 'No'); t.join(5); check('a no is a no', 'did not allow' in why[0], True)
    pc.asking = real[3]; sys.modules.pop('tkinter'); real[0] and sys.modules.__setitem__('tkinter', real[0]); pc.MAC = real[1]; os.environ.pop('DISPLAY', None) if real[2] is None else os.environ.__setitem__('DISPLAY', real[2])

    # ---- the command
    def runs(*args, ask=lambda q, *yes, **k: yes[0], **k):
        with contextlib.redirect_stdout(io.StringIO()) as o:
            try: P.command(list(args), ask, lambda: False, pc.Fail, **k)
            except pc.Fail as e: print('FAIL', e)
        return o.getvalue()
    sheets = []; P.shown, shown_ = lambda link, code: sheets.append((link, code)), P.shown; r = runs(); check('pc phone tells which phones there are', ('Pixel 8' in r, 'pc ask on' in r, sheets), (True, True, [])); r = runs('new', BOX, patience=.2, page=U + '/phone/'); check('another one: the link, and it does not keep the agent waiting', (sheets[0][0] in r, 'No phone has come yet' in r), (True, True)); f_ = Phone('Second'); threading.Timer(.2, f_.comes, (sheets[0][1],)).start(); r = runs(patience=5); check('asked again it tells how it went', (r.startswith('Second can answer'), [x['name'] for x in P.phones()], len(sheets)), (True, ['Pixel 8', 'Second'], 1))
    r = runs('new', BOX, patience=.1, page=U + '/phone/', ask=None); threading.Timer(.2, f_.comes, (sheets[1][1],)).start(); r = runs(patience=5); check('a mistake in between is told', r.startswith('FAIL it did not work'), True); r = runs('new', BOX, patience=.1, page=U + '/phone/', ask=lambda *q, **k: 'No'); f_.comes(sheets[2][1]); r = runs(patience=5); check('and so is a no', ('did not say that this phone is theirs' in r, 'Once more: pc phone' in r), (True, True))
    check('what is no letter box is refused', [runs('new', x)[:4] for x in ('http://ntfy.example.org', 'https://a b', 'https://x/"')], ['FAIL'] * 3); check('and another word too', runs('of')[:4], 'FAIL'); a.at, z = '/push/x', runs('off'); check('off: they are gone, and hear it', ('no phone answers' in z, P.phones(), any('gone' in q for q in a.has()), runs('test')[:27]), (True, [], True, 'FAIL there is no phone yet:'))
    page_ = P.sheet('https://neoo-blue.github.io/agent-computer/phone/#ABCDE-FGHJK', 'ABCDE-FGHJK'); check('the page with the square', ('<svg' in page_, page_.count('ABCDE-FGHJK'), 'http://' in page_), (True, 2, False)); P.shown = shown_

if 'window' in ONLY:  # ---- the real window of this computer
    import pc; forget_all(); a = Phone(); meets(a); out = []; there = lambda: bool(subprocess.run(['pgrep', '-f', 'display dialog'], capture_output=True).stdout) if sys.platform == 'darwin' else any(w['title'] == pc.ASKS for w in pc.E.windows())
    def asks(q, secs=20): pc.ASKS_FOR = secs; t = threading.Thread(target=lambda: out.append((pc.ask(q, 'Just once', 'Always here'), pc.ask.silent, pc.ask.there)), daemon=True); t.start(); return t
    t = asks('The AI wants to press "Send" in mail.\n\nThis is only a test'); d = a.asked(); check('the window comes up', bool(until(there, 15))); time.sleep(1.5)
    if (f := os.environ.get('PC_PICS')) and sys.platform == 'darwin': subprocess.run(['screencapture', '-x', f'{f}/ask.png'])
    t0 = time.time(); a.says(d, 'Just once'); t.join(8); check('the phone answers: the window goes by itself, at once', (out, until(lambda: not there(), 2), time.time() - t0 < 3), ([('Just once', False, True)], True, True)); out.clear()
    t = asks('Nobody?', 3); until(there, 15); t.join(15); check('nobody answers: it goes after its time, and the question stays open on the phone', (out, until(lambda: not there(), 2), 'stays open' in pc.ask.rest), ([('No', True, False)], True, True)); out.clear()
    a.says(a.asked('Nobody?'), 'Always here'); time.sleep(.3); t = asks('Nobody?'); time.sleep(.5); check('answered there since: no window any more', (there(), t.join(8), out), (False, None, [('Always here', False, True)])); out.clear()
    P.KEPT.unlink(); t = asks('Without a phone?', 3); until(there, 15); t.join(15); check('without a phone it is as it always was', (out, pc.ask.rest), ([('No', True, False)], ''))

# ---- the page itself, in an invisible Chrome that says it is a phone
exe = next((str(p) for r in ('PROGRAMFILES', 'PROGRAMFILES(X86)', 'LOCALAPPDATA') for q in ('Google/Chrome/Application/chrome.exe', 'Microsoft/Edge/Application/msedge.exe') if os.environ.get(r) and (p := pathlib.Path(os.environ[r]) / q).exists()), None) if os.name == 'nt' else shutil.which('google-chrome') or shutil.which('chromium') or next((p for p in ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'] if os.path.exists(p)), None)
if not exe: print('     (no Chrome here: the page itself was not tried)')
elif 'window' not in ONLY:
    import pc_web as W
    forget_all(); c = subprocess.Popen([exe, '--headless=new', '--remote-debugging-port=0', f'--user-data-dir={T / "profile"}', '--no-first-run', '--lang=en-US', '--window-size=420,860', *(['--password-store=basic', '--use-mock-keychain'] if os.name != 'nt' else []), 'about:blank'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); at = T / 'profile/DevToolsActivePort'; atexit.register(lambda: c.poll() is None and c.kill())
    if os.name == 'nt': import ctypes, struct; K = ctypes.WinDLL('kernel32'); K.CreateJobObjectW.restype = ctypes.c_void_p; JOB = K.CreateJobObjectW(None, None); how = ctypes.create_string_buffer(144); struct.pack_into('<I', how, 16, 0x2000); K.SetInformationJobObject(ctypes.c_void_p(JOB), 9, how, 144); K.AssignProcessToJobObject(ctypes.c_void_p(JOB), ctypes.c_void_p(int(c._handle)))  # it ends with this test, however that one ends
    until(lambda: at.exists() and len(at.read_text().split()) > 1, 15); port, path = at.read_text().split()[:2]; b = W.Browser(int(port), path); b.attach(b.make()); b.do('Runtime.enable'); wrong = []; heard = b.heard
    def listens(m, p, sid): m == 'Runtime.exceptionThrown' and wrong.append(str(p['exceptionDetails'].get('exception', {}).get('description') or p['exceptionDetails'])[:400]); heard(m, p, sid)
    b.heard = listens; ANDROID = 'Mozilla/5.0 (Linux; Android 16; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Mobile Safari/537.36'
    def like(ua, lang='en-US', platform='Android', mobile=True): b.do('Emulation.setUserAgentOverride', userAgent=ua, acceptLanguage=lang, platform='Linux armv8l' if platform == 'Android' else platform, **({'userAgentMetadata': {'platform': platform, 'platformVersion': '16', 'architecture': '', 'model': 'Pixel 8', 'mobile': mobile}} if platform == 'Android' else {})); b.do('Emulation.setLocaleOverride', locale=lang.replace('-', '_'))
    def js(x):
        r = b.do('Runtime.evaluate', expression=x, awaitPromise=True, returnByValue=True)
        if 'exceptionDetails' in r: raise RuntimeError(r['exceptionDetails'].get('exception', {}).get('description') or r)
        return r['result'].get('value')
    words = lambda: js('document.body?.innerText||""'); sees = lambda *w, secs=6: bool(until(lambda: all(x in words() for x in w), secs)); press = lambda w: js(f'(()=>{{const b=[...document.querySelectorAll("button")].find(b=>b.textContent=={json.dumps(w)}&&!b.disabled);if(!b)return false;b.click();return true}})()'); presses = lambda w: bool(until(lambda: press(w), 4))
    def picture(name):
        if d := os.environ.get('PC_PICS'): pathlib.Path(d).mkdir(exist_ok=True); (pathlib.Path(d) / f'{name}.png').write_bytes(base64.b64decode(b.do('Page.captureScreenshot', format='png')['data']))
    b.do('Emulation.setDeviceMetricsOverride', width=393, height=852, deviceScaleFactor=2, mobile=True)
    goes = lambda link: (b.do('Page.navigate', url='about:blank'), b.do('Page.navigate', url=link))
    goes(U + '/phone/#ABCDE-FGHJK'); check('on a computer the page does not answer: an agent could press its buttons', sees('This page is for your phone') and not js('document.querySelectorAll("button").length'), True); like(ANDROID); goes(U + '/phone/'); check('without a code it says how to get one', sees('pc phone', 'type the code'), True); picture('typed')
    types = lambda t: (js(f'document.getElementById("code").value={json.dumps(t)}'), presses('Go on'))[1]; check('what is no code is told', types('ABCDE-FGH') and sees('ten letters and numbers'), True); check('a code typed as people type it', (types('abcde fghjk ' + BOX), sees('Connect this phone'), js('location.hash')), (True, True, '#ABCDE-FGHJK&' + BOX))
    said = []; m = P.Meeting(lambda q, *a: (said.append(q), time.sleep(.6), 'Yes, it is mine')[2], page=U + '/phone/', box=BOX); goes(m.link); check('with one it offers to connect', sees('Answer pc from this phone') and presses('Connect this phone'), True); check('both show the same number', sees('Compare the numbers') and until(lambda: said) and re.search(r'\d{3} \d{3}', said[0])[0] in words(), True); picture('number')
    check('connected, and the code has left the address', (sees('Connected', P.here()), js('location.hash'), m.how, m.over.wait(3)), (True, '', '', True)); p = (P.phones() or [{}])[0]; check('the computer knows it by its name', (p.get('name'), len(P.raw(p.get('sign', '')))), ('Pixel 8', 65)); picture('connected'); check('a code is good for one time', presses('Connect another computer') and types(m.code) and sees('has been used') and presses('Back') and sees('Forget'), True)
    q = 'The AI wants to press "Place your order" in shop.example.com.\n\nYour basket'; x = P.asked(q, ('Just once', 'Always here')); check('a question comes up while the page is open', sees('The AI wants to press "Place your order" in shop.example.com.', 'Your basket', 'Just once', 'Always here', P.here()), True); check('for a moment nobody can press it: it has just come up under the finger', js('[...document.querySelectorAll(".answers button")].map(b=>b.disabled)'), [True] * 3); time.sleep(.7); picture('question')
    check('the answer reaches the computer', (presses('Just once'), until(lambda: x.answer)), (True, 'Just once')); x.done(x.answer); check('and the page says so', sees('Done: Just once', 'Nothing to decide'), True); picture('done')
    x = P.asked('Second?\n\n<img src=x onerror="document.title=1"> <b>bold</b>', ('Yes',)); check('what stands in a question stays words', (sees('<img src=x', '<b>bold</b>'), js('document.title'), js('document.querySelectorAll("main img, main b").length')), (True, 'pc asks', 0)); x.done('No'); check('answered at the computer: the buttons go', (sees('Answered at the computer: No'), js('document.querySelectorAll(".answers").length')), (True, 0))
    x = P.asked('Third?', ('Yes',)); until(lambda: x.sent); x.done(); check('a question that the computer does not wait for any more', sees('Third?') and presses('Yes') and sees('The computer is not waiting at the moment', 'Take it back', secs=9), True); picture('late'); goes(U + '/phone/'); check('after a reload the page still knows what was said', sees('Third?', 'Take it back'), True); check('and it can be taken back', presses('Take it back') and sees('No'), True); time.sleep(.4); y = P.asked('Third?', ('Yes',)); check('the last word counts', (y.late, y.answer), (True, 'No')); y.done('No'); sees('Done: No')
    if OURS: Here.down = True; x = None; check('without a connection it says so', sees('No connection', secs=9), True); Here.down = False; x = P.asked('Fourth?', ('Yes',)); check('and comes back by itself', sees('Fourth?', secs=14), True); Here.down = True; time.sleep(.7); check('an answer that did not get out can be given again', presses('Yes') and sees('Not sent', secs=9), True); Here.down = False; until(lambda: js('fetch(location.href).then(r=>r.ok)'), 5); check('and then it arrives', presses('Yes') and until(lambda: x.answer, 25), 'Yes'); x.done('Yes')
    # Chinese, dark, an iPhone in Safari
    x = P.asked(q, ('Just once', 'Always here')); until(lambda: x.sent); like(ANDROID, 'zh-CN'); goes(U + '/phone/'); b.do('Emulation.setEmulatedMedia', features=[{'name': 'prefers-color-scheme', 'value': 'dark'}]); check('in Chinese', sees('AI 想在 shop.example.com 里按下“Place your order”', '不允许', '只这一次', '在这里总是允许'), True); time.sleep(.7); picture('chinese'); check('and what goes back is the answer as the computer knows it', (presses('在这里总是允许'), until(lambda: x.answer)), (True, 'Always here')); x.done(x.answer)
    IPHONE = 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.5 Mobile/15E148 Safari/604.1'; like(IPHONE, 'en-US', 'iPhone'); goes(U + '/phone/#BCDEF-GHJKM'); check('an iPhone has to put it on its Home Screen first, and is told the code', sees('First put it on your Home Screen', 'BCDEF-GHJKM'), True); picture('iphone'); check('or goes on without notifications', presses('Go on without notifications') and sees('Connect this phone'), True)
    like(ANDROID + ' MicroMessenger/8.0', 'zh-CN'); goes(U + '/phone/#BCDEF-GHJKM'); check('inside of another app it says how to get out', sees('在浏览器打开'), True); like(ANDROID); goes(U + '/phone/'); sees('Forget'); check('forget this computer: asked once, then gone', presses('Forget') and sees(f'Forget {P.here()}?') and presses('Yes') and sees('type the code'), True); check('and the computer finds a letter about it', bool(until(lambda: any((P.said(p, z) or {}).get('gone') for z in P.lying(BOX, p['topic'] + 'a', 0)))), True)
    # a notification: Chrome is told that one has come
    try:
        b.call('Browser.grantPermissions', origin=U, permissions=['notifications']); ids = []; heard2 = b.heard; b.heard = lambda m, p, sid: (m == 'ServiceWorker.workerRegistrationUpdated' and ids.extend(r['registrationId'] for r in p['registrations'] if not r['isDeleted'] and r['scopeURL'].startswith(U)), heard2(m, p, sid)); b.do('ServiceWorker.enable'); js('navigator.serviceWorker.ready.then(()=>1)'); until(lambda: (b.pump(time.monotonic() + .1), ids)[1]); b.do('Page.navigate', url='about:blank'); t_ = b.make(); b.do('ServiceWorker.deliverPushMessage', origin=U, registrationId=ids[-1], data=json.dumps({'web_push': 8030, 'notification': {'title': 'pc asks: here', 'body': 'Press "Send"?', 'navigate': 'https://elsewhere.example', 'tag': 'abc'}})); b.do('Page.navigate', url=U + '/phone/'); ns = until(lambda: js('navigator.serviceWorker.ready.then(r=>r.getNotifications()).then(n=>n.map(x=>[x.title,x.body,x.tag]))'), 15); check('a notification is shown as it came', ns, [['pc asks: here', 'Press "Send"?', 'abc']]) if ns or sys.platform != 'darwin' else print('     (this Mac lets Chrome show no notifications)')
    except W.Fail as e: print(f'     (this Chrome cannot be told of a notification: {e})')
    # a place from where the service for notifications cannot be reached: nothing there says so
    b.do('Page.addScriptToEvaluateOnNewDocument', source='PushManager.prototype.getSubscription=async()=>window.sub||null;PushManager.prototype.subscribe=()=>new Promise(()=>{})'); m = P.Meeting(lambda q, *a: 'Yes, it is mine', page=U + '/phone/', box=BOX); goes(m.link); check('no word from the service for notifications: the phone is connected all the same', (sees('Connect this phone') and presses('Connect this phone'), m.over.wait(6), m.how, sees('Connected'), [x['push'] for x in P.phones()]), (True, True, '', True, [None]))
    x = P.asked('Fifth?', ('Yes',)); t0 = time.time(); check('and a question does not wait for it', sees('Fifth?') and time.time() - t0 < 1, True); x.done('No')
    js("(async()=>{const j=await kept('bell');window.sub={options:{applicationServerKey:join(Uint8Array.of(4),raw(j.x),raw(j.y)).buffer},toJSON:()=>({endpoint:'https://push.example/1',keys:{p256dh:'x',auth:'y'}})};tellBell(computers,await bell())})()"); check('when it answers in the end, the computer hears of it', (until(lambda: P.phones()[0]['push'], 9) or {}).get('endpoint'), 'https://push.example/1')
    check('no mistake in the page all the while', wrong, []); c.kill()
print(f'{bad} wrong' if bad else 'all right'); sys.stdout.flush(); os._exit(bool(bad))
