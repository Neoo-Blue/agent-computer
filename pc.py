"""pc: one command for an AI agent to use this computer (Windows, macOS, Linux).
  pc see [APP] [WORD]        open windows; with APP, its controls (filter by WORD)
  pc click APP NAME|X,Y      press a control by name, a word on the picture, or a point in the APP's picture
  pc double|right APP NAME   double click, right click
  pc type APP TEXT [FIELD]   type where the cursor is; with FIELD, put TEXT in that field instead of what it holds, or pick TEXT in that list
  pc key APP KEYS..          press keys: ctrl+s, return, tab (cmd+s on a Mac)
  pc wait APP WORD           wait until WORD shows in the APP
  pc shot [APP]              save a picture, print its path        pc marks APP   picture with numbers, then pc click APP '#12'
  pc open PROGRAM|FILE [ARG] start a program by its name, or open a file
  pc do [FILE]               many steps at once, one per line on stdin or in FILE, same words without "pc". Much faster than one at a time
  pc save APP NAME ABOUT [x=VALUE ..]   keep the last pc do; every VALUE typed in it becomes {x}
  pc steps                   the last steps that worked, numbered; pc save APP NAME ABOUT 3-6,8 [x=VALUE ..] keeps those without doing them again
  pc know APP|SITE.com       everything learned about a program or website, by you or by others: sequences, notes, controls. Read this first
  pc run APP NAME [x=VALUE ..]          repeat a learned sequence in one go
  pc forget APP NAME         drop a learned sequence that is wrong or out of date, on all computers
  pc learn APP               remember the names of its controls and menus       pc note APP TEXT   add a line about the APP
  pc web                     run browser Python from stdin (new_tab, wait_for_load, page_info, js, click_at_xy ...)
  pc web-as windows|mac|linux|real      which system websites are told this is
  pc popups [on|off]         what was closed by itself: popups nobody asked for, always with "later" or "not now"
  pc library [on|ask|read|off|URL]   the public library: what others learned comes from there, what you learn goes there. on: always share, ask: ask the person, read: only take
  pc wake                    wake the screen; opens it when it has no password
  pc yolo on|off             on: nothing asks the person        pc allowed   what the person has allowed; pc allowed none takes it back
  pc agent claude|codex|opencode TASK   start an agent that uses this computer        pc check   is everything working
  pc update [on|off]         get the newest version now; it also looks once a day by itself unless that is off"""
VERSION = '0.2.0'
import atexit, difflib, json, locale, os, pathlib, re, shlex, shutil, subprocess, sys, threading, time, urllib.error, urllib.parse, urllib.request
WIN, MAC = sys.platform == 'win32', sys.platform == 'darwin'
SYS = 'windows' if WIN else 'mac' if MAC else 'linux'
HOME = pathlib.Path.home(); ROOT = pathlib.Path(os.environ.get('PC_HOME') or HOME / '.pc'); BIN = ROOT / 'bin'
KNOW = ROOT / 'know'; KNOW.mkdir(parents=True, exist_ok=True); TMP = ROOT / 'tmp'; TMP.mkdir(exist_ok=True)
AD = os.environ.get('PC_AD') or str(BIN / ('agent-desktop.exe' if WIN else 'agent-desktop')); YOLO = ROOT / 'yolo'; ALLOW = ROOT / 'allowed.json'; LAST = ROOT / 'last.json'; PAST = ROOT / 'steps.json'
if MAC: os.environ.setdefault('SSL_CERT_FILE', '/etc/ssl/cert.pem')  # some Pythons on a Mac come without the list of trusted sites
QUIET = {'creationflags': 0x08000000} if WIN else {}
ASKS = 'pc asks'  # the title of our own question window; no agent may touch it
for s in (sys.stdout, sys.stderr, sys.stdin): s.reconfigure(encoding='utf-8', errors='replace')

class Fail(Exception):
    code = ''; sent = False
def load(f, d):
    try: return json.loads(f.read_text('utf-8'))
    except (OSError, ValueError): return d
def store(f, d):  # written aside and swapped in, so that a killed or parallel pc never leaves half a file
    t = f.with_name(f'{f.name}.{os.getpid()}'); t.write_text(json.dumps(d, ensure_ascii=False, indent=1), 'utf-8')
    for i in range(40):
        try: return os.replace(t, f)
        except PermissionError: time.sleep(.02)
    t.unlink(missing_ok=True); raise Fail(f'{f.name} is in use')

# ---- eyes and hands
def session():  # one session, so the person sees the agent's own pointer glide; it is drawn, their mouse stays free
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

SEEN = []; SEEN_AT = 0  # the windows as last listed; a step reuses them for a moment and lists again when it does not find its target
EVERY = []; FIRST = TMP / 'first-seen.json'
def short(w): return w['app_name'].lower().removesuffix('.exe')
def only(): return [x.strip().lower().removesuffix('.exe') for x in os.environ.get('PC_ONLY', '').split(',') if x.strip()]
def within(what):  # PC_ONLY names the programs that may be used
    if only() and what.lower().removesuffix('.exe') not in only(): raise Fail(f'only {", ".join(only())} may be used here (PC_ONLY)')
def windows():
    d = ad('list_windows'); o = only()
    d = [w for w in (d if isinstance(d, list) else d['windows']) if w.get('title') != ASKS]; real = {w['app_name'] for w in d if w.get('accessible')}
    d = [w for w in d if w.get('accessible') is not False or w['app_name'] not in real]  # helper windows a program keeps hidden
    now = time.time(); old = load(FIRST, {}); old = old if now - old.get('at', 0) < 900 else {}  # what was open before the work began belongs to the person
    store(FIRST, {'at': now, 'ids': {w['id']: old['ids'].get(w['id'], now) if old else 0 for w in d}}); EVERY[:] = d
    global SEEN_AT; SEEN[:] = [w for w in d if not o or short(w) in o]; SEEN_AT = time.time(); return list(SEEN)
def matching(app, ws):  # the APP's windows, the one in front first; dialogs are windows too
    q = app.lower().removesuffix('.exe')
    m = [w for w in ws if w['id'] == q] or [w for w in ws if short(w) == q] or [w for w in ws if q in short(w)] or [w for w in ws if q in w['title'].lower()]
    if not m: raise Fail(f'no open window matches "{app}". Open: ' + (', '.join(sorted({f"{w['app_name']} ({w['title'][:40]})" for w in ws})) or 'none'))
    def over(w):  # a small window lying on another one of the same program is a question it is asking: that comes before what is behind it
        b = w['bounds']; return any(v is not w and v.get('pid') == w.get('pid') and (o := v['bounds'])['width'] * o['height'] > 1.3 * b['width'] * b['height'] and o['x'] - 20 <= b['x'] and o['y'] - 20 <= b['y'] and b['x'] + b['width'] <= o['x'] + o['width'] + 20 and b['y'] + b['height'] <= o['y'] + o['height'] + 20 for v in m)
    return sorted(m, key=lambda w: (not over(w), not w.get('is_focused')))
def window(app): return matching(app, windows())[0]
def same(app):  # for the next step in the same program: the window as just listed, if that was a moment ago
    try: return matching(app, SEEN)[0] if time.time() - SEEN_AT < 2 else window(app)
    except Fail: return window(app)
def flat(n, out, inside=''):  # inside: the name of the box around it, for a field that has no name of its own
    if n.get('role') not in ('window', 'application') and (n.get('name') or n.get('value') or n.get('ref_id')): out.append(n); n['inside'] = inside
    for c in n.get('children') or []: flat(c, out, n['name'] if n.get('name') and n['role'] == 'group' else inside)
    return out
def tree(w, page=None):
    a = {'app': w['app_name']} if page == 'menubar' else {'window_id': w['id']}
    t = flat(ad('snapshot', include_bounds=True, max_depth=60, timeout_ms=8000, surface=page, **a)['tree'], [])
    for before, n in zip([{}, *t], t):
        n['page'] = page
        if not n.get('name') and n['role'] in ('combobox', 'textfield', 'spinbutton', 'slider') and before.get('role') == 'statictext' and not n.get('inside'): n['name'] = before.get('name') or ''  # goes by the label written before it
    return t
def pages(w, menus=False):  # an open menu or panel, and on a Mac the menu bar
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
def clean(s): return re.sub(r'\s+', ' ', re.sub(r'[\u2010-\u2015]', '-', re.sub(r'[\u200e\u200f&]|\.\.\.|\u2026|\t.*$', '', str(s or ''))).replace('\u2019', "'")).strip().rstrip(':：').lower()
NOT = {"don't", 'dont', 'not', 'no', 'never', 'without', 'off', 'disable', 'stop', 'cancel', 'deny', 'block', 'delete', 'remove', 'nicht', 'kein', 'keine', 'ne', 'pas', 'non', 'não', 'не'}
def near(n, t):  # how well the name on the screen fits the one asked for, 0 to 3. One that says the opposite never fits, nor one with another number
    if t == n: return 3
    if t.replace(' ', '') == n.replace(' ', ''): return 2.4
    if len(n) < (3 if n.isascii() else 2): return 0
    a, b = re.findall(r"[\w']+", n), re.findall(r"[\w']+", t)
    if (set(b) - set(a)) & NOT or re.search('不|勿|禁|停|取消|删|刪|关闭|關閉|未|无|無|しない|(?<!\\w)안(?!\\w)', t.replace(n, '') if n in t else ''): return 0
    if re.search(r'(?<!\w)' + re.escape(n) + r'(?!\w)', t) if n.isascii() else n in t: return 2 if t.startswith(n) else 1.5
    if set(n.split()) <= set(t.split()): return 1.2
    # a slip in typing or reading: as many words, each beginning alike and nearly the same
    slip = lambda x, y: x == y or len(x) > 3 and x[0] == y[0] and difflib.SequenceMatcher(None, x, y).ratio() >= .8
    return .9 if a and len(a) == len(b) and re.findall(r'\d+', n) == re.findall(r'\d+', t) and all(map(slip, a, b)) else 0
def pick(items, name): return best(items, name)[0]
def best(items, name):
    n = clean(name); found, top = None, 0
    for i in items:
        t = clean(i.get('name') or (i.get('value') if i.get('role') == 'combobox' else ''))  # a list without a name goes by what it shows
        if not t and not i.get('inside'): continue
        s = max(near(n, t) if t else 0, 2.5 if clean(i.get('inside')) == n and i['role'] == 'textfield' else 0)
        if not s: continue
        st = i.get('states') or []; s += .3 * bool({'Click', 'SetValue', 'Toggle', 'Select', 'Expand'} & set(i.get('available_actions') or [])) + .1 * bool(i.get('page')) - .6 * ('disabled' in st) - .4 * ('offscreen' in st) - .001 * len(t)
        if s > top: found, top = i, s
    return found, top

# ---- reading a picture, for programs that show no controls
def shot(w=None):
    p = str(TMP / f'shot-{int(time.time() * 1000)}.png')
    for old in sorted(TMP.glob('shot-*.png'))[:-12]: old.unlink(missing_ok=True)
    ad('screenshot', output_path=p, **({'window_id': w['id']} if w else {'screen': 0}))
    if MAC and w: subprocess.run([str(BIN / 'hand'), 'trim', p, str(w['bounds']['width'])], check=True)  # cut the shadow, so points match the window
    if WIN and w:  # a screen set to 125% or more: the picture is made as large as the window, so that a point in it is a point in the window
        from PIL import Image
        with Image.open(p) as im: big = im.copy() if not .9 < im.width / max(w['bounds']['width'], 1) < 1.1 else None
        if big: big.resize((int(w['bounds']['width']), int(w['bounds']['height'])), Image.LANCZOS).save(p)
    return p
def words(p):
    out = []
    if WIN:
        import asyncio
        from winrt.windows.graphics.imaging import BitmapDecoder
        from winrt.windows.media.ocr import OcrEngine
        from winrt.windows.storage import FileAccessMode, StorageFile
        async def go():
            s = await (await StorageFile.get_file_from_path_async(p)).open_async(FileAccessMode.READ)
            return await OcrEngine.try_create_from_user_profile_languages().recognize_async(await (await BitmapDecoder.create_async(s)).get_software_bitmap_async())
        for l in asyncio.run(go()).lines:
            b = [(q.text, q.bounding_rect) for q in l.words]; runs = [b[:1]]
            for (t0, r0), (t, r) in zip(b, b[1:]):  # two buttons side by side come back as one line: a wide gap parts them
                if r.x - r0.x - r0.width > 1.2 * max(r0.height, r.height): runs.append([])
                runs[-1].append((t, r))
            for i, g in enumerate([b, *runs] if len(runs) > 1 else [b]):
                x, y = min(r.x for _, r in g), min(r.y for _, r in g); whole = l.text if i == 0 else ' '.join(t for t, _ in g)
                out.append((whole, x, y, max(r.x + r.width for _, r in g) - x, max(r.y + r.height for _, r in g) - y))
            if len(b) > 1: out += [(t, r.x, r.y, r.width, r.height, 'part') for t, r in b]
    elif MAC: out = [l.split('\t') for l in subprocess.run([str(BIN / 'hand'), 'ocr', p], capture_output=True, encoding='utf-8').stdout.splitlines()]
    else:
        r = json.loads(urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:7802', p.encode()), timeout=20).read()); out = [(t, x, y, ww, h) for t, score, x, y, ww, h in r if score > .5]
    return [{'name': t, 'role': 'word', 'at': (int(float(x) + float(ww) / 2), int(float(y) + float(h) / 2)), **({'part': True} if part else {})} for t, x, y, ww, h, *part in out]

# ---- the person's yes: paying, sending and deleting ask once, unless they already allowed it
RISKY = re.compile(r"\b(pay|payment|buy|purchase|donate|(place|submit|complete|confirm) (your |the |my )?order|order now|check ?out|subscribe|send|post|publish|tweet|transfer|delete|remove|erase|unsubscribe|uninstall|empty (the )?(trash|(recycle )?bin)"
    r"|(ab)?senden|löschen|entfernen|kaufen|(be)?zahlen|bestellen|überweisen|envoyer|supprimer|acheter|payer|commander|publier|virer|enviar|eliminar|borrar|comprar|pagar|publicar|excluir|apagar|invia|elimina|acquista|paga|pubblica|отправить|удалить|купить|оплатить|заказать)\b"
    r"|支付|付款|购买|購買|下单|下單|转账|轉帳|结账|結帳|发送|發送|傳送|送出|发布|發佈|删除|刪除|移除|清空|卸载|送信|削除|購入|注文|支払|投稿|보내기|전송|삭제|결제|구매|주문", re.I)
PLAIN = {'yes', 'ok', 'confirm', 'submit', 'continue', 'proceed', 'ja', 'oui', 'sí', 'si', 'sì', 'sim', 'да', 'はい', '예', '확인', '是', '确定', '確定', '确认', '確認', '好', '继续', '繼續', '提交'}  # these say nothing: go by the window's title
def beside(w, x, y):  # pressed by position: what is written there may be a send or pay button
    b = w['bounds']
    if not (0 <= x < b['width'] and 0 <= y < b['height']): raise Fail(f'{x},{y} is outside the window, which is {int(b["width"])} by {int(b["height"])}')
    if YOLO.exists(): return
    for c in words(shot(w)):
        if abs(c['at'][0] - x) < 90 and abs(c['at'][1] - y) < 22 and len(c['name']) < 60: permit(w, c['name'])
def risk(w, name):  # without the (Y) at the end, and without the gaps the text reader leaves between Chinese, Japanese and Korean signs
    n = re.sub(r'(?<=[\u3040-\u30ff\u4e00-\u9fff\uac00-\ud7a3])\s+(?=[\u3040-\u30ff\u4e00-\u9fff\uac00-\ud7a3])', '', re.sub(r'\s*[(（]\w[)）]\s*$', '', name or ''))
    return RISKY.search(w['title'] if clean(n) in PLAIN else n)
ONCE = set()  # what "Just once" was said to, until the step is over
def ask(q, *yes):  # our own question window; no answer means no
    a = 'No'
    if MAC:
        names = ', '.join(f'"{x}"' for x in ('No', *yes)); r = subprocess.run(['osascript', '-e', 'on run a', '-e', f'display dialog (item 1 of a) with title "{ASKS}" buttons {{{names}}} default button "No" giving up after 100', '-e', 'end run', q], capture_output=True, text=True).stdout
        a = next((x for x in yes if f'returned:{x}' in r), 'No')
    elif WIN or os.environ.get('DISPLAY'):
        import tkinter as tk
        t = tk.Tk(); t.title(ASKS); t.attributes('-topmost', True); got = ['No']; tk.Label(t, text=q, font=('', 12), wraplength=460, justify='left', padx=24, pady=20).pack(); f = tk.Frame(t, pady=14); f.pack()
        for x in ('No', *yes): tk.Button(f, text=x, width=13, command=lambda x=x: (got.__setitem__(0, x), t.destroy())).pack(side='left', padx=6)
        t.after(100000, t.destroy); t.mainloop(); a = got[0]
    return a
def permit(w, name):
    m = risk(w, name)
    if not m or YOLO.exists(): return
    app = w['app_name'].lower().removesuffix('.exe'); key = f'{app}|{m[0].lower()}'; ok = load(ALLOW, {})
    if key in ok or key in ONCE: return
    q = f'The AI wants to press "{name[:80]}" in {w["app_name"]}.\n\n{w["title"][:100]}'; a = ask(q, 'Just once', 'Always here')
    if a == 'Always here': ok[key] = time.strftime('%Y-%m-%d'); store(ALLOW, ok)
    if a == 'Just once': ONCE.add(key)
    if a == 'No': raise Fail(f'the person did not allow "{name}". Do not look for another way: tell them what is ready and stop')

# ---- popups nobody asked for. Fixed rules, no model, so it takes no time. Only ever refuses or postpones; never agrees, never types
NAG = re.compile(r"\b(sign in|log ?in|updates?|upgrade|new version|restart|what.?s new|new features?|welcome|take a tour|tips?|did you know|rate|review|feedback|survey|trial|subscri\w+|newsletter|notifications?|default (browser|app)|recommended|back ?up|sync|activate|expire[sd]?|expiring)\b|登录|更新|升级|新版本|重启|重新启动|新功能|欢迎|小贴士|评分|评价|反馈|试用|订阅|通知|默认浏览器|激活|过期|备份", re.I)
MATTERS = re.compile(r"\b(save|unsaved|changes|lose|lost|delete|remove|replace|overwrite|discard|pay|purchase|send|allow|permission|administrator|error|failed|virus|threat)\b|保存|更改|丢失|删除|替换|覆盖|支付|付款|发送|允许|权限|管理员|错误|失败|病毒", re.I)
LATER = ('not now', 'remind me later', 'maybe later', 'later', 'ask me later', 'no thanks', 'no, thanks', '以后再说', '稍后提醒我', '稍后', '以后', '暂不', '不用了')  # not "dismiss": that ends a meeting reminder
FRAME = ('close', 'minimize', 'maximize', 'restore', 'zoom', 'full screen', 'system', '关闭', '最小化', '最大化', '还原')
CLOSED = ROOT / 'popups.json'; NOPOP = ROOT / 'popups-off'; LEFT = {}
def popups(app, target=None, blocked=False):  # small windows lying over the APP that came up during the work. Returns how many it closed
    # Only ever "later" or "not now", never "close" or "cancel": those could end what the person or the last step has just begun. Left alone, and named when a step
    # cannot get through: windows from before the work, windows with a field to fill in, the window that holds the TARGET of the step, and the program's own when the
    # step only types (it may be meant for that window). With PC_ONLY other programs are not looked at
    if NOPOP.exists() or os.environ.get('PC_POPUPS') == 'off': return 0
    area = lambda w: w['bounds']['width'] * w['bounds']['height']; first = load(FIRST, {}).get('ids', {})
    try: main = max(matching(app, SEEN), key=area)
    except Fail: return 0
    o = main['bounds']; n = 0; looks = 3
    for w in list(SEEN if os.environ.get('PC_ONLY') else EVERY):
        if looks == 0 or w.get('accessible') is False or w.get('visible') is False or w.get('minimized'): continue  # some programs keep a dozen hidden windows
        b = w['bounds']; own = w.get('pid') == main.get('pid')
        if w['id'] == main['id'] or w['id'] in LEFT or area(w) > .6 * area(main) or area(w) < 4000 or not (first.get(w['id']) or blocked): continue
        if b['x'] >= o['x'] + o['width'] or o['x'] >= b['x'] + b['width'] or b['y'] >= o['y'] + o['height'] or o['y'] >= b['y'] + b['height']: continue
        name = w['title'] or w['app_name'] if own or w.get('is_focused') else ''
        if not first.get(w['id']) or own and not target:
            if blocked: LEFT[w['id']] = name
            continue
        looks -= 1
        try: items = [c for c in tree(w) if c.get('name')]
        except Fail: items = []
        said = ' '.join([w['title'], *(f"{c['name']} {c.get('value') or ''}" for c in items)]); LEFT[w['id']] = name; seen = []
        if any(c['role'] in ('textfield', 'searchfield', 'textarea') for c in items): continue
        refuse = lambda cs: next((c for r in LATER for c in cs if clean(c['name']) == r and not c.get('part')), None)
        if any(c['role'] == 'button' and clean(c['name']).removesuffix(' button') not in FRAME for c in items): no = refuse([c for c in items if c.get('ref_id')])
        else:  # only the frame's own buttons: the program draws the rest, so what it says must be read from the picture first
            try: p = shot(w); seen = words(p); os.unlink(p)
            except (Fail, OSError, subprocess.SubprocessError): continue
            if not seen: continue
            said += ' ' + ' '.join(c['name'] for c in seen); no = refuse(seen) or refuse([c for c in items if c.get('ref_id')])
        if len(items) > 40 or not NAG.search(said) or MATTERS.search(said) or not no or own and pick(items + seen, target): continue
        try: act('click', ref_id=no['ref_id']) if no.get('ref_id') else spot(w, *no['at'])
        except Fail: continue
        end = time.time() + 1
        while (still := any(v['id'] == w['id'] for v in (windows(), EVERY)[1])) and time.time() < end: time.sleep(.1)
        if still: continue
        n += 1; LEFT.pop(w['id'], None); store(CLOSED, load(CLOSED, [])[-49:] + [{'at': time.strftime('%Y-%m-%d %H:%M'), 'window': w['title'], 'program': w['app_name'], 'pressed': no['name']}]); print(f"(closed a popup: {w['title'] or w['app_name']}, with \"{no['name']}\")")
    return n

# ---- what was learned. Names of buttons and menus only, never what a person typed, opened or received
PARTS = {'button', 'menuitem', 'menubutton', 'menu', 'tab', 'checkbox', 'radiobutton', 'combobox', 'textfield', 'togglebutton', 'splitbutton', 'switch', 'disclosure', 'toolbar', 'word', 'cell', 'spinbutton', 'incrementor', 'slider', 'searchfield', 'link', 'window'}
SHARED = PARTS - {'cell', 'word', 'tab'}  # a cell, a tab or a word on a picture is often somebody's name or the title of a document
PERSONAL = re.compile(r'@|\d{3,}|https?:|www\.|[\\/~]|\.[A-Za-z]{2,4}\b|[$€£¥]\s*\d')
BROWSERS = {'chrome', 'google chrome', 'msedge', 'microsoft edge', 'chromium', 'brave', 'firefox', 'safari'}
HOST = re.compile(r'(?=.{4,60}$)([a-z0-9-]+\.)+[a-z]{2,}'); APPS = {'docs', 'mail', 'drive', 'calendar', 'maps', 'meet', 'studio', 'ads', 'business', 'console', 'admin'}
def site(host):  # the part everybody shares: yourcompany.slack.com and slack.com are one website, docs.google.com is one of its own
    p = host.lower().split('.'); n = 3 if len(p) > 2 and len(p[-1]) == 2 and p[-2] in ('co', 'com', 'org', 'net', 'gov', 'ac', 'edu') else 2
    return '.'.join(p[-n - 1:] if len(p) == n + 1 and p[0] in APPS else p[-n:])
def key_of(w):  # what is learned belongs to a program, or to a website when the window is the browser of pc
    n = short(w)
    if n in BROWSERS and w.get('title'):
        try: tabs = json.loads(urllib.request.urlopen('http://127.0.0.1:9222/json', timeout=.5).read())
        except (OSError, ValueError): tabs = []
        for t in tabs:
            if t.get('type') == 'page' and t.get('title') and w['title'].startswith(t['title'][:60]) and HOST.fullmatch(h := urllib.parse.urlsplit(t['url']).hostname or ''): return 'web_' + site(h)
    return 'web_' + site(n) if HOST.fullmatch(n) else re.sub(r'\W+', '-', n).strip('-')
def known(app): return load(KNOW / f'{app}.json', {'app': app, 'system': SYS, 'sequences': {}, 'controls': [], 'notes': []})
SHARE = ROOT / 'library-mode'; WHERE = ROOT / 'library-url'
def mode(): return SHARE.read_text().strip() if SHARE.exists() else 'ask'
def library(app, put=None, more=''):  # the public library. Works without it too
    if mode() == 'off': return None
    u = (WHERE.read_text().strip() if WHERE.exists() else 'https://pc.cooli.ai') + '/v1/' + (f'web/{app[4:]}' if app.startswith('web_') else f'{SYS}/{urllib.parse.quote(app)}') + more
    try: return json.loads(urllib.request.urlopen(urllib.request.Request(u, None if put is None else json.dumps(put).encode(), {'Content-Type': 'application/json', 'User-Agent': f'pc/{VERSION}'}), timeout=5 if put is None else 40).read())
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
            if row > 2 or {'win', 'super', 'meta'} & {*held, last} or last in ('delete', 'del', 'backspace') or last == 'return' and held or last in ('tab', 'space', 'f4', 'escape') and {'cmd', 'alt', 'option', 'command'} & set(held) or 'ctrl' in held and ('alt' in held or last == 'escape'): return False
    return True
def private(name, q):  # why a sequence stays on this computer; '' when it may go to everyone
    blank = lambda x: re.fullmatch(r'\{\w+\}', x); r = q.get('roles') or []
    if PERSONAL.search(f"{name} {q['about']}"): return 'its name or description looks personal'
    if len(r) != len(q['steps']): return 'it is from an older version'
    for t, z in zip(q['steps'], r):
        if t[1] != '*': return f'it also uses "{t[1]}"'
        if t[0] == 'type' and not blank(t[2]): return 'it types a fixed text. Give it as x=VALUE'
        if t[0] not in ('type', 'key') and not blank(t[2]) and z not in SHARED: return f'"{t[2]}" is not a plain button, menu or field'
        if PERSONAL.search(' '.join(t[2:])): return f'{shlex.join(t[2:])} looks personal'
    return '' if calm(q['steps']) else 'it uses keys that delete, send or leave the program'
STEPS = {'click', 'double', 'right', 'type', 'key', 'wait'}
def sound(s): return isinstance(s, dict) and isinstance(s.get('id'), str) and isinstance(s.get('about'), str) and isinstance(s.get('needs'), list) and isinstance(s.get('steps'), list) and all(isinstance(t, list) and len(t) > 2 and t[0] in STEPS and all(isinstance(q, str) for q in t) for t in s['steps']) and not private('', s)
def fetch(app):  # data only: steps this program knows, for this one app, never a command. Checked again here, whatever the library says
    k = known(app); got = library(app)
    if got:
        new = {n: q for n, q in (got.get('sequences') or {}).items() if re.fullmatch(r'[\w-]{1,70}', n) and sound(q) and q['id'] not in k.get('wrong', [])}
        mine = {n: q for n, q in k['sequences'].items() if 'id' not in q}; k['sequences'] = {**new, **mine}  # what was learned here goes first; what the library dropped goes
        k['controls'] = list(dict.fromkeys(k['controls'] + [c for c in got.get('controls') or [] if isinstance(c, str)])); store(KNOW / f'{app}.json', k)
    return k
def told(app, q, ok):  # whether a sequence from the library worked, so that the good ones come first and the broken ones go
    if q.get('id') and mode() != 'off': threading.Thread(target=library, args=(app, {'id': q['id'], 'ok': ok}, '/ran')).start()
def line_for(name, app, q): return f"pc run {app} {name} {' '.join(x + '=...' for x in q['needs'])}  # {q['about']}" + (f" (from the library, worked for {q.get('worked', 0)})" if 'id' in q else '')
def share(app, k, name=None):  # what was just learned goes to everyone, once the person said so
    q = k['sequences'].get(name); why = private(name, q) if q else ''; m = mode()
    if m in ('off', 'read') or not name and m != 'on': return
    if why: return print(f'kept on this computer only: {why}')
    if name and m == 'ask' and not YOLO.exists():
        a = ask(f'Share this with everyone who uses this tool?\n\n{app.removeprefix("web_")}: {name}, {q["about"]}\n' + '\n'.join('   ' + shlex.join([t[0], *t[2:]]) for t in q['steps'][:14]) + '\n\nOnly these names and steps, nothing that was typed.', 'Just this', 'Always')
        if a == 'No': SHARE.write_text('read'); return print('kept on this computer only: the person does not want to share. They can change it with: pc library on')
        if a == 'Always': SHARE.write_text('on')
    r = library(app, {'lang': tongue(), 'sequences': {name: q} if q else {}, 'controls': [c for c in k['controls'] if not PERSONAL.search(c)] if mode() == 'on' else []})
    if r and name: print('shared with everyone' if name in r['shared'] else 'sent to the library; others see it once a second person learned the same' if name in r['waiting'] else f"kept on this computer only: the library refused it ({r['refused'].get(name)})")

# ---- the steps
def exact(w, name, role=None):  # quick: ask for this very name instead of reading the whole window
    try: d = ad('find', window_id=w['id'], name=name, exact=True, limit=8, role=role) or {}
    except Fail: return None
    return pick([m for m in d.get('matches') or [d.get('match')] if m and m.get('ref_id')], name)
def locate(app, name, secs, role=None, menus=True):  # the control called NAME in the APP's windows, dialogs and open menus; None if there is none
    end = time.time() + secs; k = 0
    while True:
        if k or time.time() - SEEN_AT > 2: windows()
        found, top, at = None, 0, None
        try: ws = matching(app, SEEN)[:4]
        except Fail: ws = []
        for v in ws:  # the dialog in front is read to the end before the big window behind it is asked
            if n := exact(v, name, role): return v, n
            try: n, sc = best([c for c in tree(v) if c.get('ref_id') and role in (None, c['role'])], name)
            except Fail: continue
            if sc >= 3: return v, n
            if sc > top: found, top, at = n, sc, v
        if menus and ws and top < 3:
            n, sc = best([c for c in pages(ws[0], MAC and k > 0) if c.get('ref_id')], name)
            if sc > top: found, top, at = n, sc, ws[0]
        if found and (top >= 3 or k): return at, found  # a name that is only close gets a second look first: the right window may still be opening
        if k and ws and menus:  # no such control: read the words on the picture
            try: n = pick(words(shot(ws[0])), name)
            except Fail: n = None
            if n: return ws[0], n
        k += 1
        if time.time() > end: return (at, found) if found else (None, None)
        time.sleep(.1)
def spot(w, x, y, **more):
    # a background click goes to the control under the point; a program that draws its own buttons has none there, so it says ok and nothing happens
    if os.environ.get('PC_HANDS') == 'off': ad('mouse_click', window_id=w['id'], window_xy=f'{x},{y}', **more); return 'ok (in the background: check that it worked)'
    ad('focus_window', headed=True, window_id=w['id']); b = next((v for v in windows() if v['id'] == w['id']), w)['bounds']  # drawn by the program itself: the real mouse
    ad('mouse_click', headed=True, xy=f"{int(b['x']) + int(x)},{int(b['y']) + int(y)}", **more); return 'ok (with the real mouse)'
def press(verb, app, name, secs=3):
    more = {'double': {'count': 2}, 'right': {'button': 'right'}}.get(verb, {}); cmd = {'click': 'click', 'double': 'double_click', 'right': 'right_click'}[verb]
    def at(w, x, y): return spot(w, x, y, **more)
    if re.fullmatch(r'\d+,\d+', name): w = window(app); x, y = map(int, name.split(',')); beside(w, x, y); return at(w, x, y), 'point'
    if re.fullmatch(r'#\d+', name):
        w = window(app); m = load(TMP / 'marks.json', [])
        if not 0 < int(name[1:]) <= len(m): raise Fail(f'there is no {name}: pc marks {app}')
        n = m[int(name[1:]) - 1]; permit(w, n['name']); beside(w, *n['at']); return at(w, *n['at']), 'point'
    w, n = locate(app, name, secs)
    if not n: window(app); raise Fail(f'nothing called "{name}" in {app}. Look with: pc see {app}')
    permit(w, n.get('name'))
    says = '' if clean(n.get('name')) == clean(name) else f' (it says "{n.get("name")}")'
    if n['role'] == 'word': beside(w, *n['at']); return at(w, *n['at']) + f' (read "{n["name"]}" on the picture)', 'word'
    try: return act(cmd, ref_id=n['ref_id'], timeout_ms=2000 if n['role'] == 'link' else None) + says, n['role']  # a link that opens a new page is waited for as long as this
    except Fail as e:
        if e.sent: raise
        b, o = n.get('bounds'), w['bounds']  # it can be seen but not pressed by name: press the spot
        if not b or not b['width']: raise
        return at(w, int(b['x'] - o['x'] + b['width'] / 2), int(b['y'] - o['y'] + b['height'] / 2)) + says, n['role']
def typing(app, text, field=None, secs=3):
    if field:  # a box and the line inside it often share a name; only the line tells the program that it changed
        w, n = locate(app, field, secs, menus=False)
        if not n: raise Fail(f'no field called "{field}" in {app}')
        if n['role'] != 'textfield':
            v, m = locate(w['id'], field, 0, 'textfield', menus=False)
            if m and clean(field) in (clean(m.get('name')), clean(m.get('inside'))): w, n = v, m
        r = n['ref_id']
        if n['role'] in ('combobox', 'menubutton'): return choose(w, n, text, field)
        full = n if n.get('bounds') and 'value' in n else next((c for c in tree(w) if c.get('ref_id') and c['role'] == n['role'] and clean(c.get('name')) == clean(n.get('name'))), n)
        if (old := str(full.get('value') or '')).strip() and ('\n' in old or (full.get('bounds') or {}).get('height', 0) > 60):
            k = 'cmd' if MAC else 'ctrl'; raise Fail(f'"{field}" already holds text and this would replace all of it. To add: pc key {app} {k}+{"down" if MAC else "end"}, then pc type {app} TEXT without the field. To replace: pc key {app} {k}+a first')
        try: ad('set_value', ref_id=r, value=text); return 'ok'
        except Fail as e:
            if e.sent: raise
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
def wait(app, word, secs=20):
    end = time.time() + secs
    while True:
        try:
            ws = matching(app, windows()); w = ws[0]
            title = any(clean(word) in clean(v['title']) for v in ws); cs = controls(w); has = [c for c in cs if clean(word) in clean(c.get('name'))]
            if c := next((c for c in has if c['role'] in SHARED), None): return 'ok', c['role']
            if any(clean(word) in clean(v['title']) for v in ws if v is not max(ws, key=lambda v: v['bounds']['width'] * v['bounds']['height'])): return 'ok', 'window'  # the title of a dialog
            if title or has or any(clean(word) in clean(c.get('value')) for c in cs): return 'ok', 'text'
            if not cs and pick(words(shot(w)), word): return 'ok', 'text'
        except Fail: pass
        if time.time() > end: raise Fail(f'"{word}" did not show in {app} within {secs} s')
        time.sleep(.2)
def step(t, secs=3):  # one step, with popups out of the way; returns what happened and the role of what was pressed
    c, a = t[0], t[1:]
    ONCE.clear()
    if c not in STEPS: return take(c, a, secs)
    if time.time() - SEEN_AT > 1.5: windows()
    target = a[2] if c == 'type' and len(a) > 2 else a[1] if c not in ('type', 'key') and len(a) > 1 and not re.fullmatch(r'#\d+|\d+,\d+', a[1]) else None
    popups(a[0], target)
    def done(r):
        q = [*t, r[1]]
        if len(a) > 1 and re.fullmatch(r'#\d+', a[1]): q[2] = load(TMP / 'marks.json', [])[int(a[1][1:]) - 1]['name']; q[-1] = 'mark'  # the number belongs to today's picture
        store(PAST, load(PAST, [])[-79:] + [q]); return r
    try: return done(take(c, a, secs))
    except Fail as e:
        if e.sent: raise
        windows(); [LEFT.pop(k) for k in list(LEFT)]
        if popups(a[0], target, blocked=True): return done(take(c, a, secs))
        if names := [f'"{v}"' for v in LEFT.values() if v]: raise Fail(f"{e}\nOpen in front of it, maybe in the way (pc see shows what it says): " + ', '.join(names))
        raise
def take(c, a, secs):
    if c in ('click', 'double', 'right'): return press(c, a[0], a[1], secs)
    if c == 'type': return typing(a[0], a[1], *a[2:3], secs=secs), 'text'
    if c == 'key':
        w = same(a[0])
        for k in a[1:]:
            k = k.lower().replace('enter', 'return')
            try: r = act('press', combo=k, **({'app': w['app_name']} if MAC else {'window_id': w['id']}))
            except Fail as e:
                if not MAC or e.sent or os.environ.get('PC_HANDS') == 'off': raise
                ad('focus_window', headed=True, window_id=w['id']); ad('press', headed=True, combo=k); r = 'ok (with the real keyboard)'  # a dialog and its program share a name: bring the one we mean to the front
        SEEN.clear(); return r, 'key'
    if c == 'wait': return wait(a[0], a[1])
    if c == 'open': return opened(a), 'open'
    raise Fail(f'"{c}" is not a step. Steps: click double right type key wait open')
def split(l): s = shlex.shlex(l, posix=True); s.whitespace_split = True; s.escape = s.commenters = ''; return list(s)  # a backslash is a folder sign, not an escape
def play(steps, note=''):
    t0 = time.time(); done = []
    for i, t in enumerate(steps, 1):
        try: r, role = step(t, 8)
        except Fail as e:
            store(LAST, done); raise Fail(f'step {i} of {len(steps)} ({shlex.join(t)}) stopped: {e}\nsteps before it are done{note}')
        done.append(load(PAST, [])[-1] if t[0] in STEPS else [*t, role]); print(f'{i} {r}: {" ".join(t)[:90]}')
    store(LAST, done); print(f'{len(steps)} steps in {time.time() - t0:.1f} s'); return done
def start_apps():
    r = subprocess.run(['powershell', '-NoProfile', '-Command', '[Console]::OutputEncoding=[Text.Encoding]::UTF8; Get-StartApps | ConvertTo-Json -Compress'], capture_output=True, encoding='utf-8', errors='replace', **QUIET).stdout
    d = json.loads(r or '[]'); return [{'name': x['Name'], 'id': x['AppID']} for x in (d if isinstance(d, list) else [d])]
def opened(a):
    within(a[0])
    p = pathlib.Path(a[0]).expanduser(); before = {w['id'] for w in windows()}
    if p.is_file() and p.suffix.lower() not in ('.exe', '.app'):
        if WIN: os.startfile(str(p))
        else: subprocess.Popen(['open' if MAC else 'xdg-open', str(p)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    else:
        args = {'args': a[1:]} if a[1:] else {}
        try: ad('launch', app=a[0], **args)
        except Fail as e:
            n = pick(start_apps(), a[0]) if WIN else None
            if not n: raise
            ad('launch', app='shell:AppsFolder\\' + n['id'], **args)
    for _ in range(60):
        new = [w for w in windows() if w['id'] not in before]
        if new: return 'open: ' + ', '.join(f"{w['app_name']} ({w['title'][:50]})" for w in new)
        time.sleep(.25)
        try: return 'already open: ' + window(p.stem)['title']
        except Fail: pass
    return 'started, but no window yet: pc see'

# ---- browser
WEB_AS = {'windows': ('Windows NT 10.0; Win64; x64', 'Win32', 'Windows', '15.0.0', 'x86'), 'mac': ('Macintosh; Intel Mac OS X 10_15_7', 'MacIntel', 'macOS', '15.0.0', 'arm'), 'linux': ('X11; Linux x86_64', 'Linux x86_64', 'Linux', '', 'x86')}
def browser():
    v = lambda: json.loads(urllib.request.urlopen('http://127.0.0.1:9222/json/version', timeout=2).read())
    try: return v()
    except OSError: pass
    if WIN: exe = next((str(p) for r in ('PROGRAMFILES', 'PROGRAMFILES(X86)', 'LOCALAPPDATA') for s in ('Google/Chrome/Application/chrome.exe', 'Microsoft/Edge/Application/msedge.exe') if os.environ.get(r) and (p := pathlib.Path(os.environ[r]) / s).exists()), None)
    elif MAC: exe = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
    else: exe = shutil.which('google-chrome') or shutil.which('chromium')
    if not exe: raise Fail('no Chrome or Edge found')
    subprocess.Popen([exe, '--remote-debugging-port=9222', f'--user-data-dir={ROOT / "browser"}', '--no-first-run', '--no-default-browser-check', '--force-renderer-accessibility', *([] if WIN or MAC else ['--password-store=basic']), 'about:blank'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL, start_new_session=True)
    for _ in range(60):
        time.sleep(.25)
        try: return v()
        except OSError: pass
    raise Fail('the browser did not start')
NO_WEB = r'''(()=>{const no=/^(reject( all)?( cookies)?|decline( all)?|deny( all)?|refuse( all)?|(use )?(only )?(strictly )?necessary( cookies)?( only)?|essential( cookies)? only|only essential( cookies)?|no,? thanks|not now|maybe later|later|skip|dismiss|close|×|✕|全部拒绝|拒绝|仅必要|以后再说|稍后|暂不|不用了|跳过|关闭)$/i,
nag=/cookie|privacy|newsletter|subscri|notification|discount|% off|offer|get the app|download the app|survey|feedback|隐私|订阅|优惠|通知|下载.{0,4}(app|应用|客户端)/i, keep=/unsaved|discard|delete|payment|checkout|未保存|删除|支付/i, done=[];
const inUse=x=>[...x.querySelectorAll('input,textarea')].some(i=>i.type=='password'||/username|one-time/.test(i.autocomplete||'')||(i.tagName=='TEXTAREA'||/^(text|email|tel|search|number)$/.test(i.type))&&i.value);
for(const b of document.querySelectorAll('button,[role=button],a,input[type=button]')){const t=(b.innerText||b.value||b.getAttribute('aria-label')||b.title||'').trim().replace(/\s+/g,' ');if(!no.test(t)||!b.getClientRects().length)continue;let box=null;for(let p=b;p&&p!==document.body;p=p.parentElement){if(getComputedStyle(p).position==='fixed'||/dialog/.test(p.getAttribute('role')||'')||p.tagName==='DIALOG')box=p}
if(!box||!box.isConnected||inUse(box)||box.querySelector('nav,main,[role=navigation],[role=main]'))continue;const x=(box.innerText||'').slice(0,3000);if(/^(reject|decline|deny|refuse|全部拒绝|拒绝)/i.test(t)&&!/cookie|privacy|consent|隐私/i.test(x))continue;if(nag.test(x)&&!keep.test(x)){b.click();done.push(t);if(done.length>3)break}}return done.join(', ')})()'''
def web(code):
    code = '_new_tab = new_tab\ndef new_tab(*a, **k):\n    t = _new_tab(*a, **k); cdp("Page.bringToFront"); return t\n' + code  # where the person can see it, and pc click can reach it
    if not NOPOP.exists(): code = f'_load = wait_for_load\ndef close_popups(): return js({NO_WEB!r})\ndef wait_for_load(*a, **k):\n    r = _load(*a, **k); n = close_popups()\n    if n: print("(closed popups on the page with: " + str(n) + ")")\n    return r\n' + code
    v = browser()['Browser'].split('/')[1]; f = ROOT / 'web-as'; me = f.read_text().strip() if f.exists() else 'real'
    if me in WEB_AS and me != SYS:  # the browser's own name for itself and its client hints; nothing else about the machine is changed
        ua, plat, name, ver, arch = WEB_AS[me]; maj = v.split('.')[0]; br = [{'brand': 'Google Chrome', 'version': maj}, {'brand': 'Chromium', 'version': maj}, {'brand': 'Not_A Brand', 'version': '24'}]
        o = {'userAgent': f'Mozilla/5.0 ({ua}) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/{maj}.0.0.0 Safari/537.36', 'platform': plat, 'userAgentMetadata': {'brands': br, 'platform': name, 'platformVersion': ver, 'architecture': arch, 'bitness': '64', 'model': '', 'mobile': False}}
        code = f'_open_tab = new_tab\ndef new_tab(url="about:blank", *a, **k):\n    t = _open_tab("about:blank", *a, **k); cdp("Emulation.setUserAgentOverride", **{o!r}); cdp("Page.navigate", url=url); wait_for_load(); return t\n' + code
    exe = shutil.which('browser-use', path=str(BIN) + os.pathsep + os.environ.get('PATH', '')) or 'browser-use'
    return subprocess.run([exe], input=code, encoding='utf-8', env={**os.environ, 'BU_CDP_URL': 'http://127.0.0.1:9222', 'ANONYMIZED_TELEMETRY': 'false', 'PYTHONIOENCODING': 'utf-8'}).returncode

RUN = {'claude': (['claude'], ['-p'], ['--dangerously-skip-permissions']), 'codex': (['codex'], ['exec', '--skip-git-repo-check'], ['--dangerously-bypass-approvals-and-sandbox']), 'opencode': (['opencode'], ['run'], ['--auto'])}
NEWS = 'https://github.com/Neoo-Blue/agent-computer/releases/latest'; LOOKED = ROOT / 'looked-for-update'; NOUP = ROOT / 'update-off'
def update():  # the newest release, by its own installer, which checks every file. Returns its number when it is newer than this one
    new = urllib.request.urlopen(urllib.request.Request(NEWS, method='HEAD', headers={'User-Agent': 'pc'}), timeout=4).url.rsplit('/v', 1)[-1]; n = lambda v: [int(x) for x in v.split('.')]
    if n(new) <= n(VERSION): return None
    if not WIN: raise Fail(f'version {new} is out. Here: git pull')
    r = subprocess.run(['powershell', '-NoProfile', '-NonInteractive', '-Command', f"$ErrorActionPreference = 'Stop'; irm {NEWS}/download/install.ps1 | iex"], env={**os.environ, 'PC_UPDATE': '1'}, stdin=subprocess.DEVNULL, capture_output=True, encoding='utf-8', errors='replace', timeout=400, **QUIET)
    if r.returncode: raise Fail('the update did not work, the version before it stays: ' + (r.stderr or r.stdout).strip()[-600:])
    return new
def daily():  # at the start of a call, never in the middle of one
    if not WIN or NOUP.exists() or ROOT not in pathlib.Path(__file__).parents or LOOKED.exists() and time.time() - LOOKED.stat().st_mtime < 86400: return
    LOOKED.touch()
    try:
        if new := update(): print(f'(pc is now version {new})', file=sys.stderr)
    except (Fail, OSError, ValueError, subprocess.SubprocessError): pass  # no network, for example: tomorrow again
def written(p):  # PowerShell writes files in several ways
    b = p.read_bytes()
    if b[:2] in (b'\xff\xfe', b'\xfe\xff'): return b.decode('utf-16')
    try: return b.decode('utf-8-sig')
    except UnicodeDecodeError: return b.decode(locale.getpreferredencoding(False), 'replace')
def blanks(a): return dict(x.split('=', 1) for x in a if re.match(r'\w+=', x))
def main(a):
    if not a or a[0] in ('-h', '--help', 'help'): return print(__doc__)
    c, a = a[0], a[1:]
    if c == 'see' and not a:
        for w in windows(): print(f"{w['app_name']}: {w['title']}{'  (in front)' if w.get('is_focused') else ''}")
    elif c == 'see':
        w = window(a[0]); t = controls(w)
        if not any(n.get('ref_id') for n in t):
            p = shot(w); print(f'{w["title"]}: no controls, read from the picture instead ({p}). Click by word or X,Y:'); t = words(p)
        if len(a) > 1: t = [n for n in t if a[1].lower() in f"{n.get('name') or ''} {n.get('value') or ''} {n['role']}".lower()]
        for n in t[:90]: print((f"[{n['page']}] " if n.get('page') else '') + f"{n['role']}: {n.get('name') or ''}" + (f" = {str(n['value'])[:80]}" if n.get('value') not in (None, '', n.get('name')) else '') + (' (off)' if 'disabled' in (n.get('states') or []) else ''))
        if len(t) > 90: print(f'... {len(t) - 90} more, add a WORD to filter')
    elif c in STEPS | {'open'}:
        print(step([c, *a])[0])
        if c == 'open':  # what is known comes with it, so nobody has to ask
            n = pathlib.Path(a[0]).stem
            try: k = fetch(key_of(window(n)))
            except Fail: return
            if k['sequences']: print('learned before (pc know shows the steps):\n' + '\n'.join('  ' + line_for(x, n, q) for x, q in list(k['sequences'].items())[:15]))
    elif c == 'do': play([split(l) for l in (written(pathlib.Path(a[0])) if a else sys.stdin.read()).splitlines() if l.strip() and not l.startswith('#')]); print('worth keeping? pc save APP NAME "what it does" x=VALUE')
    elif c == 'save':
        w = window(a[0]); app, name, about, b = key_of(w), a[1], a[2], blanks(a[3:]); s = []; roles = []; used = set(); past = load(PAST, []); r = next((x for x in a[3:] if re.fullmatch(r'\d+(-\d+)?(,\d+(-\d+)?)*', x)), None)
        pick_ = [i for q in r.split(',') for i in range(int(q.split('-')[0]), int(q.split('-')[-1]) + 1)] if r else []
        if any(not 0 < i <= len(past) for i in pick_): raise Fail(f'there are only steps 1 to {len(past)}: pc steps')
        text = {v: x for x, v in b.items() if v}; edge = lambda ch: next((g for g in (r'\d', '[A-Za-z]') if re.match(g, ch)), '(?!)')
        rx = re.compile('|'.join(f'(?<!{edge(v[0])}){re.escape(v)}(?!{edge(v[-1])})' for v in sorted(text, key=len, reverse=True)) or '(?!)')  # the longest first, each spot once, and never the 1 in 10
        put = lambda m: used.add(text[m[0]]) or '{' + text[m[0]] + '}'
        for *t, role in ([past[i - 1] for i in pick_] if r else load(LAST, [])):
            if t[0] == 'open': continue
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
        try: play([[t[0], a[0] if t[1] == '*' else t[1], *map(fill, t[2:])] for t in s['steps']], '. Finish by hand, then keep the better way with pc save')
        except Fail: told(app, s, False); raise
        told(app, s, True)
    elif c == 'know':
        try: app = key_of(window(a[0]))
        except Fail: app = key_of({'app_name': a[0]})  # not open yet: go by the name given
        k = fetch(app)
        for n, s in k['sequences'].items(): print(line_for(n, a[0], s) + '\n    ' + '; '.join(shlex.join([t[0], *t[2:]]) for t in s['steps']))
        for n in k['notes']: print('- ' + n)
        if k['controls']: print('controls: ' + ' | '.join(k['controls'][:120]))
        if not (k['sequences'] or k['notes'] or k['controls']): print(f'nothing yet, here or in the library. Work it out, then: pc learn {a[0]}, pc save, pc note')
    elif c == 'learn':
        w = window(a[0]); k = known(key_of(w)); titles = {q for v in EVERY for q in [clean(v['title']), *re.split(r' [-|] ', clean(v['title']))]}
        n = [clean(i['name']) for i in controls(w, menus=MAC) if i.get('name') and i['role'] in SHARED - {'textfield', 'link'} and len(i['name']) < 48 and clean(i['name']) not in titles]  # a menu of open windows lists documents
        k['controls'] = list(dict.fromkeys(k['controls'] + [x for x in n if not PERSONAL.search(x)]))[:600]; store(KNOW / f'{key_of(w)}.json', k); share(key_of(w), k); print(f"{len(k['controls'])} controls remembered")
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
        print(shot(window(a[0]) if a else None))
    elif c == 'marks':
        from PIL import Image, ImageDraw
        w = window(a[0]); p = shot(w); o = w['bounds']; im = Image.open(p).convert('RGB'); d = ImageDraw.Draw(im); z = im.width / o['width']
        t = [{'name': n.get('name') or n['role'], 'at': (int(n['bounds']['x'] - o['x'] + n['bounds']['width'] / 2), int(n['bounds']['y'] - o['y'] + n['bounds']['height'] / 2))} for n in controls(w) if n.get('ref_id') and (n.get('bounds') or {}).get('width', 0) > 3 and 'offscreen' not in (n.get('states') or [])] or words(p)
        for i, n in enumerate(t[:150], 1): x, y = (v * z for v in n['at']); d.rectangle((x - 9, y - 7, x + 9 + 3 * len(str(i)), y + 7), fill=(230, 0, 90)); d.text((x - 6, y - 6), str(i), fill='white')
        store(TMP / 'marks.json', t[:150]); im.save(p); print(p); print('\n'.join(f"#{i} {n['name']}" for i, n in enumerate(t[:150], 1)))
    elif c == 'web': within('web'); return web(sys.stdin.read())
    elif c == 'web-as':
        if a and a[0] in {*WEB_AS, 'real'}: (ROOT / 'web-as').write_text(a[0])
        f = ROOT / 'web-as'; print('websites are told: ' + (f.read_text() if f.exists() else 'real') + f' (this is {SYS})')
    elif c == 'popups':
        if a[:1] == ['off']: NOPOP.touch()
        elif a[:1] == ['on']: NOPOP.unlink(missing_ok=True)
        print('closing popups by itself is ' + ('off' if NOPOP.exists() else 'on')); [print(f"{p['at']}  {p['program']}: {p['window']}  pressed \"{p['pressed']}\"") for p in load(CLOSED, [])[-15:]]
    elif c == 'wake':
        look = lambda: ((ad('status') or {}).get('session') or {}).get('state', 'unknown')
        if MAC:
            subprocess.Popen(['caffeinate', '-u', '-t', '5']); subprocess.run([str(BIN / 'hand'), 'nudge']); time.sleep(1)
            if look() == 'locked': subprocess.run([str(BIN / 'hand'), 'nudge', 'click'])  # a click opens it when there is no password
        elif WIN:
            import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(3); [ctypes.windll.user32.mouse_event(1, d, d, 0, 0) or time.sleep(.1) for d in (40, -40, 40, -40)]
        time.sleep(1); s = look(); print(f'screen: {s}' + ('' if s != 'locked' else '. It wants a password: the person has to open it'))
    elif c == 'yolo':
        if a[:1] == ['on'] and not YOLO.exists() and ask('Turn YOLO on?\n\nThe AI will then pay, send and delete on this computer without asking you.', 'Turn on') == 'Turn on': YOLO.touch()
        elif a[:1] == ['off']: YOLO.unlink(missing_ok=True)
        print('YOLO is ' + ('ON: nothing asks the person' if YOLO.exists() else 'off: paying, sending and deleting ask once'))
    elif c == 'allowed':
        if a[:1] == ['none']: ALLOW.unlink(missing_ok=True)
        print('\n'.join(f'{k.replace("|", ": ")} (since {d})' for k, d in load(ALLOW, {}).items()) or 'nothing is allowed ahead of time')
    elif c == 'agent':
        exe, once, yolo = RUN[a[0]]; return subprocess.run([shutil.which(exe[0]) or exe[0], *(once if a[1:] else []), *(yolo if YOLO.exists() else []), *a[1:]]).returncode
    elif c == 'check':
        s = ad('status'); print('pc', VERSION, '| system:', SYS, '| control tool', s.get('version'), '| screen', (s.get('session') or {}).get('state')); print('permissions:', ', '.join(f"{k} {v['state']}" for k, v in s['permissions'].items())); print('windows:', len(windows()))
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
        elif a and a[0] in ('on', 'ask', 'read', 'off'): SHARE.write_text(a[0])
        elif a: raise Fail('pc library on, ask, read, off, or the https address of a library of your own')
        print({'on': 'takes from the library and shares what is learned here', 'ask': 'takes from the library and asks the person before sharing', 'read': 'takes from the library and shares nothing', 'off': 'the library is off'}[mode()])
    else: raise Fail(f'pc has no "{c}".\n{__doc__}')
def start():
    if sys.argv[1:2] not in (['update'], ['agent']): daily()
    try: sys.exit(main(sys.argv[1:]))
    except Fail as e: print(f'{e}', file=sys.stderr); sys.exit(1)
    except IndexError: print(__doc__, file=sys.stderr); sys.exit(2)
if __name__ == '__main__': start()
