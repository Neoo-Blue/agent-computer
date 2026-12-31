"""The person's answer from their phone. What pc asks in its window (ask in pc.py) goes to their phone as well, and the first answer counts.

The phone shows a page of this project (the folder phone, on GitHub's servers), and gets a notification for each question. "pc phone" brings the two together, once: the person opens the page with the
phone, and says at this computer that it is theirs.

  Nobody else can answer    the phone signs every answer with a key that never leaves it: over the words of the question, its number, and the answer. This computer has only the other half of that key,
                            so no agent can give an answer or make one up. As everywhere in pc this stops mistakes, not bad will: whoever has a shell here could change pc itself.
  Nobody else can read it   what goes between the two is sealed with a key that only they have. In between lies a letter box (the one of this project, in the folder letterbox, or an ntfy server of your own),
                            which keeps a letter for twelve hours, and the service through which the maker of the phone sends notifications. Neither can read a question or make up an answer.

A question stays open on the phone for half an hour, also when the window has long gone. An answer that comes late counts for the same question, once, when the agent comes back to it.
What runs as administrator asks at the computer only: any program of the person could put another phone into phone.json."""
import base64, hashlib, hmac, json, os, pathlib, platform, re, secrets, subprocess, sys, threading, time, urllib.error, urllib.parse, urllib.request

ROOT = pathlib.Path(os.environ.get('PC_HOME') or pathlib.Path.home() / '.pc'); KEPT = ROOT / 'phone.json'; OPEN = ROOT / 'phone-asked.json'
PAGE = 'https://neoo-blue.github.io/agent-computer/phone/'; BOX = 'https://pc.cooli.ai/box'
STAYS = 1800  # so many seconds a question stays open on the phone
CALM = 4  # so many seconds later the phone rings: whoever sits at the computer has answered in the window by then
MOST = 1400  # so many bytes of a question go there. What is longer could not be read whole, and nobody should say yes to that: it is asked at the computer only
WAITS = 600  # so long the first meeting waits for the phone
AGAIN = 3, 10, 30  # so many seconds after each other the phone is rung again when its service does not know it
SIGNS = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789'  # without those that look like others
b64 = lambda b: base64.urlsafe_b64encode(b).rstrip(b'=').decode()
raw = lambda s: base64.urlsafe_b64decode(s + '=' * (-len(s) % 4))
sha = lambda b: hashlib.sha256(b).digest()

# ---- the sealing: the common ways (P-256, AES-GCM, HKDF), written out so that nothing has to be installed for them. test_phone.py holds them against the examples of the standards and against a browser
Q = 0xffffffff00000001000000000000000000000000ffffffffffffffffffffffff; N = 0xffffffff00000000ffffffffffffffffbce6faada7179e84f3b9cac2fc632551; B = 0x5ac635d8aa3a93e7b3ebbd55769886bc651d06b0cc53b0f63bce3c3e27d2604b
G = 0x6b17d1f2e12c4247f8bce6e563a440f277037d812deb33a0f4a13945d898c296, 0x4fe342e2fe1a7f9b8ee7eb4a7c0f9e162bce33576b315ececbb6406837bf51f5
def add(a, b):
    if not a or not b: return a or b
    if a[0] == b[0] and (a[1] + b[1]) % Q == 0: return None
    m = (3 * a[0] * a[0] - 3) * pow(2 * a[1], -1, Q) if a == b else (b[1] - a[1]) * pow(b[0] - a[0], -1, Q); x = (m * m - a[0] - b[0]) % Q
    return x, (m * (a[0] - x) - a[1]) % Q
def times(k, p=G):
    r = None
    while k: r = add(r, p) if k & 1 else r; p = add(p, p); k >>= 1
    return r
def point(b):  # one that does not lie on the curve would give a secret away
    x, y = int.from_bytes(b[1:33]), int.from_bytes(b[33:])
    if len(b) != 65 or b[0] != 4 or x >= Q or y >= Q or (y * y - x * x * x + 3 * x - B) % Q: raise ValueError('that is no key')
    return x, y
flat = lambda p: b'\4' + p[0].to_bytes(32) + p[1].to_bytes(32)
def signed(d, what): k = 1 + secrets.randbelow(N - 1); r = times(k)[0] % N; return r.to_bytes(32) + (pow(k, -1, N) * (int.from_bytes(sha(what)) + r * d) % N).to_bytes(32)
def is_signed(key, what, by):
    r, s = int.from_bytes(by[:32]), int.from_bytes(by[32:])
    if len(by) != 64 or not 0 < r < N or not 0 < s < N: return False
    w = pow(s, -1, N); p = add(times(int.from_bytes(sha(what)) * w % N), times(r * w % N, point(key))); return bool(p) and p[0] % N == r
def boxes():
    s = [0x63] * 256; p = q = 1
    while True:
        p = (p ^ p << 1 ^ (0x11b if p & 128 else 0)) & 255; q ^= q << 1; q ^= q << 2; q ^= q << 4; q &= 255; q ^= 9 if q & 128 else 0
        s[p] = q ^ (q << 1 | q >> 7) & 255 ^ (q << 2 | q >> 6) & 255 ^ (q << 3 | q >> 5) & 255 ^ (q << 4 | q >> 4) & 255 ^ 0x63
        if p == 1: return s
SB = boxes(); X2 = [(x << 1 ^ (0x11b if x & 128 else 0)) for x in range(256)]; ROW = [(i + 4 * (i % 4)) % 16 for i in range(16)]; COL = [[i // 4 * 4 + (i + j) % 4 for j in range(4)] for i in range(16)]
def cipher(key):  # AES: what turns one block into another
    w = [list(key[i:i + 4]) for i in range(0, len(key), 4)]; k = len(w); c = 1
    for i in range(k, 4 * (k + 7)):
        t = w[-1]
        if i % k == 0: t = [SB[t[1]] ^ c, SB[t[2]], SB[t[3]], SB[t[0]]]; c = X2[c]
        elif k > 6 and i % k == 4: t = [SB[x] for x in t]
        w.append([a ^ b for a, b in zip(w[i - k], t)])
    keys = [sum(w[i:i + 4], []) for i in range(0, len(w), 4)]
    def block(b):
        s = [x ^ y for x, y in zip(b, keys[0])]
        for r in keys[1:-1]: s = [SB[s[i]] for i in ROW]; s = [X2[s[a]] ^ X2[s[b_]] ^ s[b_] ^ s[c_] ^ s[d] ^ r[i] for i, (a, b_, c_, d) in enumerate(COL)]
        return bytes(SB[s[i]] ^ x for i, x in zip(ROW, keys[-1]))
    return block
def gcm(key, iv, data, more=b'', opens=False):  # AES-GCM, with the seal behind what is sealed. OPENS: the way back; raises ValueError when the seal is broken
    e = cipher(key); h = int.from_bytes(e(bytes(16)))
    def by_h(x):
        z, v = 0, h
        for i in range(127, -1, -1): z ^= v if x >> i & 1 else 0; v = v >> 1 ^ (0xe1 << 120 if v & 1 else 0)
        return z
    def seal(c):
        y = 0
        for part in (more, c):
            for i in range(0, len(part), 16): y = by_h(y ^ int.from_bytes(part[i:i + 16].ljust(16, b'\0')))
        return (by_h(y ^ (len(more) << 67 | len(c) << 3)) ^ int.from_bytes(e(iv + b'\0\0\0\1'))).to_bytes(16)
    run = lambda d: bytes(x ^ y for i in range(0, len(d), 16) for x, y in zip(d[i:i + 16], e(iv + (i // 16 + 2).to_bytes(4))))
    if not opens: c = run(data); return c + seal(c)
    if len(data) < 16 or not hmac.compare_digest(seal(data[:-16]), data[-16:]): raise ValueError('the seal is broken')
    return run(data[:-16])
def hkdf(salt, secret, info, n): return hmac.digest(hmac.digest(salt, secret, 'sha256'), info + b'\1', 'sha256')[:n]
def closed(key, what, kind): iv = secrets.token_bytes(12); return b64(iv + gcm(key, iv, json.dumps(what, ensure_ascii=False).encode(), kind.encode()))  # a letter. KIND: what it is, so that none can be passed off as another
def opened(key, text, kind):  # None: not for us, or not from them
    try: b = raw(text); return json.loads(gcm(key, b[:12], b[12:], kind.encode(), True))
    except (ValueError, TypeError): return None

# ---- the letter box (letterbox/src/index.js, or a server of one's own with ntfy: its words are the same), and the bell of the phone
def ask_net(url, data=None, secs=12, **head): return urllib.request.urlopen(urllib.request.Request(url, data, {'User-Agent': 'pc', **{k.replace('_', '-'): v for k, v in head.items()}}), timeout=secs)
def post(box, topic, text): return json.loads(ask_net(f'{box}/{topic}', text.encode()).read()).get('time') or int(time.time())  # when it came there, by the clock of the letter box
def lying(box, topic, since):  # what is in the box already. SINCE: a time by its clock, or 12h
    with ask_net(f'{box}/{topic}/json?poll=1&since={since}') as r: return [d.get('message') or '' for d in map(json.loads, r) if d.get('event') == 'message']
def letters(box, topic, since, over):
    """What lies in the box since then, and what comes in, until OVER is set. A line that breaks is taken up again."""
    seen = set(); wait = .3
    while not over.is_set():
        try:
            with ask_net(f'{box}/{topic}/json?since={since}', secs=70) as r:   # ours ends the line after a minute, ntfy sends something without a letter every 45 s
                for line in r:
                    if over.is_set(): return
                    d = json.loads(line); wait = .3
                    if d.get('event') == 'message' and d['id'] not in seen: seen.add(d['id']); yield d.get('message') or ''
        except (OSError, ValueError): wait = min(wait * 2, 20)
        over.wait(wait)
def ring(push, what):
    """A notification for the phone, sealed for it alone (RFC 8291, 8292). Its own maker carries it there."""
    d = 1 + secrets.randbelow(N - 1); mine = flat(times(d)); theirs = raw(push['p256dh']); salt = secrets.token_bytes(16); u = urllib.parse.urlsplit(push['endpoint'])
    if u.scheme != 'https' and u.hostname not in ('localhost', '127.0.0.1'): raise ValueError('that is no address for notifications')
    ikm = hkdf(raw(push['auth']), times(d, point(theirs))[0].to_bytes(32), b'WebPush: info\0' + theirs + mine, 32); body = salt + (4096).to_bytes(4) + bytes([65]) + mine + gcm(hkdf(salt, ikm, b'Content-Encoding: aes128gcm\0', 16), hkdf(salt, ikm, b'Content-Encoding: nonce\0', 12), json.dumps(what, ensure_ascii=False).encode() + b'\2')
    t = '.'.join(b64(json.dumps(q).encode()) for q in ({'typ': 'JWT', 'alg': 'ES256'}, {'aud': f'{u.scheme}://{u.netloc}', 'exp': int(time.time()) + 36000, 'sub': 'mailto:pc@example.com'})); k = int.from_bytes(raw(push['d']))  # SUB: Apple wants an address there. This one belongs to nobody
    with ask_net(push['endpoint'], body, Authorization=f'vapid t={t}.{b64(signed(k, t.encode()))}, k={b64(flat(times(k)))}', TTL=str(STAYS), Urgency='high', Content_Encoding='aes128gcm', Content_Type='application/octet-stream') as r: return r.status

# ---- which phones there are
LOCK = threading.RLock()
def load(f, d):
    try: return json.loads(f.read_text('utf-8'))
    except (OSError, ValueError): return d
def store(f, d): ROOT.mkdir(parents=True, exist_ok=True); t = f.with_name(f.name + '.new'); t.write_text(json.dumps(d, ensure_ascii=False, indent=1), 'utf-8'); os.replace(t, f)
def phones(): return load(KEPT, {}).get('phones') or []
def keep(p, new=None, only=False):  # NEW: how this phone is written down from now on; without it, not at all any more. ONLY: when it is still there: one that was forgotten meanwhile does not come back with a late letter
    with LOCK:
        had = phones(); rest = [x for x in had if x['sign'] != p['sign']]
        if only and not any(x['key'] == p['key'] for x in had): return
        if new or rest: store(KEPT, {'phones': rest + ([new] if new else [])})
        else: KEPT.unlink(missing_ok=True)
def here(): return (platform.node() or 'computer').split('.')[0][:40]  # what the phone calls this computer
def said(p, text):
    """What the phone says in this letter. None: it is not from there. Only what it has signed counts."""
    d = opened(raw(p['key']), text, 'answer')
    try:
        if not d or not is_signed(raw(p['sign']), b'pc answer 1\n' + d['d'].encode(), raw(d['s'])): return None
        d = json.loads(d['d']); push = d.get('push')
    except (ValueError, KeyError, TypeError, AttributeError): return None
    if push and push != p.get('push'): p['push'] = push; keep(p, p, True)   # its notifications go elsewhere now
    return d
def bell(p):  # by which the phone sees whether its notifications still go to the right place
    return b64(sha(p['push']['endpoint'].encode()))[:12] if p.get('push') else ''
def rings(p, what, over):
    """'' when the phone is told, else why not. The address of a phone that has only just been connected is not known to all servers of its service yet: for some seconds one says that it has ended, and the next one takes the letter. So nothing is believed at the first try."""
    for wait in (*AGAIN, None):
        was = p.get('push'); why = 'gets no notifications: the question only stands on the page there'
        try:
            if was: ring(was, what); return ''
        except urllib.error.HTTPError as e: why = 'was not told: its notifications have ended. They come back when the page is opened there' if e.code in (404, 410) else f'was not told ({e.code})'
        except (OSError, ValueError) as e: why = f'was not told ({e})'
        its_ = [said(p, x) or {} for x in lying(p['box'], p['topic'] + 'a', '12h')]   # it may have told meanwhile where they go now, or that it does not want to know of this computer any more
        if any('gone' in d for d in its_): keep(p); return f'{p["name"]} does not answer for this computer any more: the person has ended that there'
        if p.get('push') == was and (not was or wait is None or over.wait(wait)): break
    return f'{p["name"]} {why}'

# ---- a question
def its(q, yes): return b64(sha('\n'.join((q, *yes)).encode()))  # by which the same question is known again, and what the phone signs: nobody can be shown other words than those that count
class Asked:
    """One question on its way to the phones. ANSWER: what was said there, as soon as it is. LATE: it had been asked before and is still open. SENT: it is there. TROUBLE: why somebody was not told."""
    def __init__(s, q, yes, to):
        s.q, s.yes, s.to, s.hash = q, [str(y) for y in yes], to, its(q, yes); s.answer = None; s.over = threading.Event(); s.trouble = ''; read = [threading.Event() for _ in to]
        with LOCK: had = load(OPEN, {}).get(s.hash) or {}
        s.late = s.sent = time.time() - had.get('t', 0) < STAYS; s.id = had['id'] if s.late else b64(secrets.token_bytes(16)); s.since = had.get('since')
        for p, r in zip(to, read): threading.Thread(target=s.goes, args=(p, r), daemon=True).start()
        end = time.time() + 2.5
        while s.late and not s.answer and time.time() < end and not all(r.is_set() for r in read): time.sleep(.02)   # it may have been answered meanwhile: then no window has to come up at all
    def goes(s, p, read):
        try:
            if s.late: since = s.since; got = [a for x in lying(p['box'], p['topic'] + 'a', since) if (a := s.right(p, x))]; got and s.takes(got[-1]); read.set()   # nobody was there to hear it, so they could still think again: the last word counts
            else:
                since = post(p['box'], p['topic'], closed(raw(p['key']), {'v': 1, 'id': s.id, 'n': here(), 'q': s.q, 'a': s.yes, 'u': STAYS, 'e': bell(p)}, 'question')) - 2; s.sent = True
                with LOCK: s.since = min(s.since or since, since); store(OPEN, {**{k: v for k, v in load(OPEN, {}).items() if time.time() - v['t'] < STAYS}, s.hash: {'id': s.id, 't': time.time(), 'since': s.since}})
                threading.Thread(target=s.rings, args=(p,), daemon=True).start()
            for x in letters(p['box'], p['topic'] + 'a', since, s.over): (a := s.right(p, x)) and s.takes(a)
        except (OSError, ValueError, KeyError, TypeError) as e: s.trouble = f'{p.get("name", "the phone")} was not reached ({e})'
        finally: read.set()
    def rings(s, p):
        if s.over.wait(CALM): return
        try: s.trouble = rings(p, {'web_push': 8030, 'notification': {'title': f'pc asks: {here()}', 'body': s.q[:300], 'navigate': p.get('page') or PAGE, 'tag': s.id}}, s.over) or s.trouble
        except (OSError, ValueError) as e: s.trouble = f'{p["name"]} was not told ({e})'
    def right(s, p, text):  # the answer in this letter, when it is one to this question
        d = said(p, text); return d['a'] if d and d.get('id') == s.id and d.get('h') == s.hash and d.get('a') in ('No', *s.yes) else None
    def takes(s, a):
        if not s.over.is_set(): s.answer = a; s.over.set()
    def done(s, how=''):
        """HOW it was answered in the end, here or there. Without that nobody has: then it stays open on the phone."""
        s.over.set()
        if not how: return
        with LOCK: store(OPEN, {k: v for k, v in load(OPEN, {}).items() if k != s.hash})
        for p in s.to: threading.Thread(target=tell, args=(p, {'v': 1, 'id': s.id, 'over': how, 'here': how != s.answer}), daemon=True).start()
def tell(p, what, tries=(0, 2, 10)):
    for wait in tries:
        time.sleep(wait)
        try: return post(p['box'], p['topic'], closed(raw(p['key']), what, 'question'))
        except (OSError, ValueError, KeyError): pass
def asked(q, yes):
    """The same question for the phones. None: there is none, or it is too long to be read there."""
    to = phones(); return Asked(q, yes, to) if to and len(q.encode()) <= MOST else None

# ---- the first meeting
def by_code(code): k = hashlib.pbkdf2_hmac('sha256', re.sub(r'[^A-Z0-9]', '', code.upper()).encode(), b'pc phone 1', 300000, 64); return 'pc' + k[:16].hex(), k[32:]  # where the two meet, and what seals it. Slow on purpose: whoever has a letter has to try all codes
def number(sign, key): n = int.from_bytes(sha(sign + key)[:4]) % 1000000; return f'{n // 1000:03} {n % 1000:03}'  # stands on both: whoever came in between would have another one
def for_(secs): e = threading.Event(); t = threading.Timer(secs, e.set); t.daemon = True; t.start(); return e  # is set after that time
class Meeting:
    """Waits for a phone that has opened the page with this code, and asks the person at this computer whether it is theirs. HOW: '' when it is, else what went wrong."""
    def __init__(s, ask, page=PAGE, box=BOX):
        s.code = '-'.join(''.join(secrets.choice(SIGNS) for _ in range(5)) for _ in range(2)); s.page, s.box, s.ask = page, box.rstrip('/'), ask; s.link = page + '#' + s.code + ('' if s.box == BOX else '&' + s.box); s.over = threading.Event(); s.how = s.name = ''; threading.Thread(target=s.goes, daemon=True).start()
    def goes(s):
        try: s.how = s.met()
        except Exception as e: s.how = f'it did not work: {e}'
        finally: s.over.set()
    def met(s):
        topic, key = by_code(s.code)
        for text in letters(s.box, topic, '10m', for_(WAITS)):
            d = opened(key, text, 'meet')
            if not d: continue
            sign, k = raw(d['sign']), raw(d['key']); point(sign); s.name = re.sub(r'[^\w .\-]', '', str(d.get('name') or 'phone'))[:40]
            if len(k) != 32: raise ValueError('the phone has sent a key that is none')
            if s.ask(f'A phone wants to answer the questions of pc for you: {s.name}\n\nDoes it show the number {number(sign, k)}? If it shows another one, or if you do not know of any phone, say No.', 'Yes, it is mine') != 'Yes, it is mine': post(s.box, topic, closed(key, {'no': True}, 'met')); return 'the person did not say that this phone is theirs'
            topic_ = next((x['topic'] for x in phones() if x['sign'] == d['sign']), 'pc' + secrets.token_hex(16))   # one that was here before keeps its box: then it does not know this computer twice
            post(s.box, topic, closed(key, {'ok': True, 'n': here(), 'topic': topic_}, 'met')); p = {'name': s.name, 'sign': d['sign'], 'key': d['key'], 'box': s.box, 'page': s.page, 'topic': topic_, 'push': d.get('push'), 'since': time.strftime('%Y-%m-%d')}; keep(p, p)
            if not p['push']: threading.Thread(target=s.later, args=(p,), daemon=True).start()
            return ''
        return 'no phone has come within ten minutes'
    def later(s, p):  # where its notifications go may take the phone longer to find out than the meeting
        end = for_(120)
        for x in letters(p['box'], p['topic'] + 'a', '10m', end): said(p, x) and p.get('push') and end.set()

# ---- the square to point the camera at
def square(text):
    """A QR code (bytes, level M, as small as it goes, up to version 6): rows of True where it is dark. None when the text is too long."""
    data = text.encode(); v = next((v for v in range(1, 7) if len(data) + 2 <= ((16 * v + 128) * v + 64 - 25 * (v > 1)) // 8 - (10, 16, 26, 36, 48, 64)[v - 1]), 0)
    if not v: return None
    per, many = ((10, 1), (16, 1), (26, 1), (18, 2), (24, 2), (16, 4))[v - 1]; room = ((16 * v + 128) * v + 64 - 25 * (v > 1)) // 8 - per * many; z = 17 + 4 * v
    bits = f'0100{len(data):08b}' + ''.join(f'{x:08b}' for x in data) + '0000'; by = [int(bits[i:i + 8].ljust(8, '0'), 2) for i in range(0, len(bits), 8)][:room]; by += [(0xec, 0x11)[i % 2] for i in range(room - len(by))]
    def mul(a, b):
        r = 0
        for i in range(7, -1, -1): r = r << 1 ^ (0x11d if r & 128 else 0); r ^= a if b >> i & 1 else 0
        return r
    gen = [0] * (per - 1) + [1]; root = 1
    for _ in range(per): gen = [mul(g, root) ^ (gen[i + 1] if i + 1 < per else 0) for i, g in enumerate(gen)]; root = mul(root, 2)
    def rest(d):
        r = [0] * per
        for x in d: f = x ^ r[0]; r = [a ^ mul(g, f) for a, g in zip(r[1:] + [0], gen)]
        return r
    parts = [by[i:i + room // many] for i in range(0, room, room // many)]; ends = [rest(d) for d in parts]; whole = ''.join(f'{x:08b}' for col in (*zip(*parts), *zip(*ends)) for x in col)
    m = [[None] * z for _ in range(z)]
    def put(x, y, dark): m[y][x] = bool(dark)
    for i in range(z): put(6, i, i % 2 == 0); put(i, 6, i % 2 == 0)
    for cx, cy in ((3, 3), (z - 4, 3), (3, z - 4)):
        for dy in range(-4, 5):
            for dx in range(-4, 5): 0 <= cx + dx < z and 0 <= cy + dy < z and put(cx + dx, cy + dy, max(abs(dx), abs(dy)) not in (2, 4))
    if v > 1: [put(z - 7 + dx, z - 7 + dy, max(abs(dx), abs(dy)) != 1) for dy in range(-2, 3) for dx in range(-2, 3)]
    def form(mask):  # which mask, written twice
        r = mask
        for _ in range(10): r = r << 1 ^ (r >> 9) * 0x537
        f = (mask << 10 | r) ^ 0x5412; bit = lambda i: f >> i & 1
        for i in range(6): put(8, i, bit(i))
        put(8, 7, bit(6)); put(8, 8, bit(7)); put(7, 8, bit(8))
        for i in range(9, 15): put(14 - i, 8, bit(i))
        for i in range(8): put(z - 1 - i, 8, bit(i))
        for i in range(8, 15): put(8, z - 15 + i, bit(i))
        put(8, z - 8, True)
    form(0); free = [(x, y) for i, right in enumerate(r - (r <= 6) for r in range(z - 1, 0, -2)) for y in (range(z - 1, -1, -1) if (right + 1) & 2 == 0 else range(z)) for x in (right, right - 1) if m[y][x] is None]
    masks = (lambda x, y: (x + y) % 2, lambda x, y: y % 2, lambda x, y: x % 3, lambda x, y: (x + y) % 3, lambda x, y: (x // 3 + y // 2) % 2, lambda x, y: x * y % 2 + x * y % 3, lambda x, y: (x * y % 2 + x * y % 3) % 2, lambda x, y: ((x + y) % 2 + x * y % 3) % 2)
    def ugly():
        lines = [''.join('01'[c] for c in r) for r in (*m, *zip(*m))]; dark = sum(map(sum, m))
        return sum(len(g[0]) - 2 for l in lines for g in re.finditer(r'0{5,}|1{5,}', l)) + 40 * sum(len(re.findall(r'(?=10111010000|00001011101)', l)) for l in lines) + 3 * sum(m[y][x] == m[y][x + 1] == m[y + 1][x] == m[y + 1][x + 1] for y in range(z - 1) for x in range(z - 1)) + 10 * int(abs(dark * 20 - z * z * 10) / (z * z))
    best = None
    for k, f in enumerate(masks):
        form(k); [put(x, y, (whole[i] == '1' if i < len(whole) else False) != (f(x, y) == 0)) for i, (x, y) in enumerate(free)]; u = ugly()
        if best is None or u < best[0]: best = u, [r[:] for r in m]
    return best[1]
def sheet(link, code):
    """The page for the screen of this computer: the square, and what is to be done with it."""
    s = square(link); z = len(s) if s else 0; art = f'<svg viewBox="-4 -4 {z + 8} {z + 8}" role="img" aria-label="QR code"><path fill="#fff" d="M-4-4h{z + 8}v{z + 8}h-{z + 8}z"/><path fill="#000" d="{"".join(f"M{x} {y}h1v1h-1z" for y in range(z) for x in range(z) if s[y][x])}"/></svg>' if s else ''
    shown = link.split('#')[0].removeprefix('https://')
    return f'''<!doctype html><meta charset="utf-8"><title>pc phone</title><style>:root{{color-scheme:light dark;font:18px/1.5 system-ui,sans-serif}}body{{max-width:46rem;margin:6vh auto;padding:0 1.5rem;display:flex;gap:2.5rem;flex-wrap:wrap;align-items:flex-start}}svg{{width:19rem;border-radius:12px;shape-rendering:crispEdges}}main{{flex:1 1 18rem}}h1{{font-size:1.5rem;margin:.2rem 0 1rem}}li{{margin:.5rem 0}}b{{font-size:1.35rem;letter-spacing:.06em;white-space:nowrap}}small{{opacity:.7;overflow-wrap:anywhere}}[lang=zh]{{display:none}}.zh [lang=zh]{{display:block}}.zh [lang=en]{{display:none}}</style>
<body>{art}<main lang="en"><h1>Answer pc from your phone</h1><ol><li>Point the camera of your phone at the square, and open what it finds.</li><li>Do what the page says there. On an iPhone it goes to the Home Screen first. If it asks for a code: <b>{code}</b></li><li>Then this computer asks whether the phone is yours. Compare the numbers.</li></ol><p><small>Without a camera: open {shown} there and type the code. This waits for ten minutes.</small></p></main>
<main lang="zh"><h1>用手机回答 pc 的问题</h1><ol><li>用手机相机对准左边的方块，打开它找到的网页。</li><li>按网页上说的做。iPhone 要先把它添加到主屏幕。如果要填代码：<b>{code}</b></li><li>然后这台电脑会问这是不是你的手机，请核对两边的数字。</li></ol><p><small>没有相机：在手机上打开 {shown}，输入代码。这里会等十分钟。</small></p></main>
<script>if(/^zh/i.test(navigator.language))document.body.className="zh"</script>'''
def shown(link, code):
    f = ROOT / 'tmp' / 'phone.html'; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(sheet(link, code), 'utf-8')
    if sys.platform == 'win32': os.startfile(f)
    else: subprocess.Popen(['open' if sys.platform == 'darwin' else 'xdg-open', str(f)], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

# ---- pc phone
MEETS = []  # the meeting that is waiting at the moment
def command(a, ask, asking, fail, page=None, patience=75):
    """pc phone [new|test|off] [https://BOX]. ASK: the window of pc. PATIENCE: many agents end a call after two minutes, so it does not wait for the phone longer than that where the meeting goes on without it."""
    have = phones(); box = next((x for x in a if '://' in x), ''); what = next((x.lower() for x in a if '://' not in x), 'new' if box else ''); hint = '' if asking() else '\nAs it is now hardly any question comes: what the person has ordered is done without one. They can have it otherwise with pc ask on'
    if box and not re.fullmatch(r'https://[\w.-]+(:\d+)?(/[\w./-]*)?|http://(localhost|127\.0\.0\.1):\d+(/[\w./-]*)?', box): raise fail(f'{box} is no address of a letter box: https:// and the name of the server')
    if what == 'off':
        for p in have: tell(p, {'v': 1, 'gone': True}, (0,))
        KEPT.unlink(missing_ok=True); OPEN.unlink(missing_ok=True); return print('no phone answers for the person any more' if have else 'there was no phone')
    if what == 'test':
        if not have: raise fail('there is no phone yet: pc phone')
        t = time.time(); r = ask(f'This is only a test of pc phone, at {time.strftime("%H:%M:%S")}. Nothing hangs on it.\n\nDid this question reach your phone?', 'Yes'); return print(f'nobody has answered. {getattr(ask, "trouble", "")}'.strip() if getattr(ask, 'silent', False) else f'the answer after {time.time() - t:.0f} s, given {"on the phone" if getattr(ask, "there", False) else "at this computer"}: {r}')
    if what not in ('', 'new'): raise fail('pc phone: a phone of the person can answer the questions of pc from now on. pc phone new adds another one, pc phone test tries it out, pc phone off forgets them all')
    m = MEETS[-1] if MEETS else None
    if not m and have and not what: return print('the questions of pc also go to ' + ', '.join(f'{p["name"]} (since {p["since"]}{"" if p.get("push") else ", without notifications"})' for p in have) + '. pc phone new adds another one, pc phone test tries it out, pc phone off forgets them all' + hint)
    if not m or m.over.is_set() and what: m = Meeting(lambda *q: ask(*q, here=True), page or PAGE, box or BOX); MEETS[:] = [m]; shown(m.link, m.code); print(f'On the screen of this computer there is a square now. The person points the camera of their phone at it, or opens this on the phone: {m.link}', flush=True)
    if not m.over.wait(patience): return print(f'No phone has come yet. This goes on waiting, ten minutes in all, and pc phone tells how it went. The person needs both, the phone and this computer: a window here asks whether the phone is theirs. The link once more: {m.link}')
    MEETS.clear()
    if m.how: raise fail(f'{m.how}. Once more: pc phone')
    print(f'{m.name} can answer the questions of pc from now on. pc phone test tries it out' + hint)
