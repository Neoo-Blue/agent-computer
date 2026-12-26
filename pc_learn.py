"""Learning a program quickly, along two lines at the same time: what it shows and tells by itself (walked() in pc.py goes through its menus and tabs), and what the world knows about it (here,
in the background and without a browser: a search engine, the pages that fit best, and out of them the tables of shortcuts and the places that speak of what is wanted).

  combo(text)              'Ctrl + Shift + S' -> 'ctrl+shift+s', 'Alt+H, A, C' -> 'alt+h a c', as pc key takes it. None: that is no key
  pairs(html)              what a page says about keys: [(what it does, keys)]
  look_up(words)           a search engine: [(title, address)]
  research(name, want)     {'keys': [[what, keys]], 'from': [addresses], 'read': [(address, what it says about WANT)]}
  KEYS                     the shortcuts of what nearly everybody uses, in our own words: {program: 'what: keys | what: keys'}

Data only: a page is read for its tables and its text, nothing in it is ever done."""
import html.parser, re, sys, threading, time, urllib.parse
MAC = sys.platform == 'darwin'

SAME = {'control': 'ctrl', 'ctl': 'ctrl', 'strg': 'ctrl', 'umschalt': 'shift', 'command': 'cmd', '\u2318': 'cmd', 'option': 'alt', 'opt': 'alt', '\u2325': 'alt', '\u21e7': 'shift', '\u2303': 'ctrl', 'windows logo key': 'win', 'windows logo': 'win', 'windows key': 'win', 'win key': 'win', 'windows': 'win', 'super': 'win', 'winkey': 'win',
        'esc': 'escape', 'enter': 'return', 'spacebar': 'space', 'space bar': 'space', 'space key': 'space', 'del': 'delete', 'ins': 'insert', 'bksp': 'backspace', 'backspace key': 'backspace', 'pgup': 'pageup', 'page up': 'pageup', 'pg up': 'pageup', 'pgdn': 'pagedown', 'page down': 'pagedown', 'pg dn': 'pagedown', 'pgdown': 'pagedown', 'prtscn': 'printscreen', 'print screen': 'printscreen', 'prtsc': 'printscreen',
        'up arrow': 'up', 'down arrow': 'down', 'left arrow': 'left', 'right arrow': 'right', 'arrow up': 'up', 'arrow down': 'down', 'arrow left': 'left', 'arrow right': 'right', '\u2191': 'up', '\u2193': 'down', '\u2190': 'left', '\u2192': 'right', 'cursor up': 'up', 'cursor down': 'down',
        'plus sign': 'plus', 'plus': 'plus', '+': 'plus', 'minus sign': 'minus', 'minus': 'minus', 'hyphen': 'minus', '-': 'minus', '\u2013': 'minus', 'equal sign': '=', 'equals sign': '=', 'equals': '=', 'equal': '=', 'comma': ',', 'period': '.', 'full stop': '.', 'dot': '.', 'slash': '/', 'forward slash': '/', 'backslash': '\\', 'semicolon': ';', 'apostrophe': "'", 'quote': "'", 'grave accent': '`', 'backtick': '`',
        'left bracket': '[', 'left square bracket': '[', 'opening bracket': '[', 'right bracket': ']', 'right square bracket': ']', 'closing bracket': ']', 'tilde': '`', 'asterisk': '*', 'menu key': 'apps', 'application key': 'apps'}
ALONE = {'escape', 'return', 'tab', 'space', 'delete', 'backspace', 'insert', 'home', 'end', 'pageup', 'pagedown', 'up', 'down', 'left', 'right', 'plus', 'minus', 'printscreen', 'apps', *(f'f{i}' for i in range(1, 25))}
HELD = ('win', 'cmd', 'ctrl', 'alt', 'shift')
def one(s):  # one key by any of its names. None: no key
    s = re.sub(r'\s+', ' ', s.strip().lower()); s = re.sub(r'^(?:the |press )|(?: key| keys|\.)$', '', s) if len(s) > 1 else s; m = re.fullmatch(r'(.+?) \((.)\)', s); s = m[1] if m else s
    s = SAME.get(s, s); return s if s in ALONE or s in HELD or len(s) == 1 and (s.isalnum() or s in '[]\\/;,.\'`=*') and s.isascii() else None
ALONE |= {'numpadplus', 'numpadminus', *(f'numpad{i}' for i in range(10))}  # in Word ctrl with the minus of the number pad makes a dash, with the other minus a hyphen that nobody sees
def combo(text):  # several ways are given: the first one
    text = re.sub(r'\b(plus|minus|\d)\b(?: sign| key)?(?: \(\S\))?,? ?\(?(?:on|of) the num(?:eric|ber)? ?(?:key)?pad\)?', r'numpad\1', text or '', flags=re.I)
    t = re.sub(r'(?<=\w)\s*\((\S)\)', '', re.sub(r'[\u200b\u00ad\ufeff]', '', text or '')).replace('\u00a0', ' ').replace('\uff0b', '+').replace('\u2011', '-').strip(' \u2022\t\r\n'); t = t if re.search(r'(^|[+\s])[.:;]$', t) else t.strip(' .:;'); t = re.sub(r'\(([^()]{2,})\)\s*$', '', t).strip()  # what stands in brackets is the sign itself, or a remark
    if not t or len(t) > 70: return None
    for way in re.split(r'\s+or\s+|\s*\|\s*|\s+/\s+|\n+', t, flags=re.I):
        out = []; parts = re.split(r'\s*,\s*(?:then\s+)?|\s+then\s+|\s*>\s*', way.strip()) if not re.search(r'\+\s*,$|comma', way, re.I) else [way.strip()]
        for i, p in enumerate(parts):
            p = re.sub(r'\+\s*\+$', '+plus', p.strip()); p = re.sub(r'(?<=[a-z0-9])\s*-\s*(?=[a-z0-9\[\]/])', '+', p, flags=re.I) if '+' not in p and re.match(r'(ctrl|control|shift|alt|cmd|command|win)\b', p, re.I) else p
            if '+' not in p and re.match(r'(?:(?:ctrl|control|shift|alt|cmd|command|option|win)\s+)+\S+$', p, re.I): p = re.sub(r'\s+', '+', p)
            k = [one(x) for x in re.split(r'\s*\+\s*', p)] if p != '+' else ['plus']
            if None in k or not k or any(x in HELD for x in k[1 if len(k) < 2 else len(k):]): k = None; break
            if i and len(p) > 1 and '+' not in p and p.isalpha() and one(p) is None: k = None; break
            held = sorted({x for x in k if x in HELD}, key=HELD.index); last = [x for x in k if x not in HELD]
            if len(last) > 1 or not last and (len(held) < 2 and held != ['alt'] or len(held) > 1): k = None; break
            out.append('+'.join([h for h in ('ctrl', 'cmd', 'win', 'alt', 'shift') if h in held] + last))
        else:
            if out and (MAC or not any('cmd' in x.split('+') for x in out)): return ' '.join(out)
    return None

class Page(html.parser.HTMLParser):  # its tables, its single lines, and its text
    BLOCK = {'p', 'div', 'li', 'tr', 'br', 'h1', 'h2', 'h3', 'h4', 'h5', 'table', 'section', 'ul', 'ol', 'dt', 'dd', 'article', 'pre'}; OFF = {'script', 'style', 'noscript', 'svg', 'template', 'nav', 'footer', 'header', 'aside', 'form', 'button', 'select'}
    def __init__(s): super().__init__(convert_charrefs=True); s.tables = []; s.open = []; s.lines = []; s.now = ''; s.off = 0; s.cell = None; s.title = ''; s.in_title = False
    def flush(s):
        t = re.sub(r'[ \t\r\n\u00a0]+', ' ', s.now).strip(); s.now = ''
        if t: s.lines.append(t)
    def handle_starttag(s, t, a):
        if t in s.OFF: s.off += 1; return
        if t == 'title': s.in_title = True
        if t == 'table': s.open.append([])
        elif t == 'tr' and s.open: s.open[-1].append([])
        elif t in ('td', 'th') and s.open: s.open[-1] or s.open[-1].append([]); s.cell = ['', t == 'th']; s.open[-1][-1].append(s.cell)
        elif t == 'br' and s.cell: s.cell[0] += '\n'
        elif t == 'kbd' and s.cell and s.cell[0][-1:].isalnum(): s.cell[0] += ' '
        if t in s.BLOCK and not s.cell: s.flush()
        elif t in s.BLOCK and t not in ('tr', 'table') and s.cell[0].strip(): s.cell[0] += '\n'  # a name and below it what it is
    def handle_startendtag(s, t, a):
        if t == 'br': s.handle_starttag(t, a)  # <br/> is <br>: a new line, in a cell as well
    def handle_endtag(s, t):
        if t in s.OFF: s.off = max(0, s.off - 1); return
        if t == 'title': s.in_title = False
        if t in ('td', 'th'): s.cell = None; s.now += ' | '
        if t == 'table' and s.open: s.tables.append(s.open.pop())
        if t in s.BLOCK and not s.cell: s.flush()
    def handle_data(s, d):
        if s.in_title: s.title += d
        elif not s.off:
            s.now += d
            if s.cell: s.cell[0] += d
def read_page(text):
    p = Page()
    try: p.feed(text); p.close()
    except (AssertionError, ValueError): pass  # half a page is better than none
    p.flush(); p.tables += p.open; return p
def pairs(text):  # [(what it does, keys)], in the order of the page
    p = read_page(text) if isinstance(text, str) else text; out = []; plain = lambda s: re.sub(r'\s+', ' ', s).strip(' .:;\u2022|')
    for t in p.tables:
        rows = [[c for c in r] for r in t if r]; wide = max((len(r) for r in rows), default=0)
        if wide < 2 or len(rows) < 2: continue
        head = [plain(c[0]).lower() for c in rows[0]] if all(c[1] for c in rows[0]) or not any(combo(c[0]) for c in rows[0]) else []; body = rows[1:] if head else rows; keys = []
        for i in range(wide):
            q = [plain(r[i][0]) for r in body if len(r) > i and plain(r[i][0])]
            if len(q) > 3 and max(map([x.lower() for x in q].count, {x.lower() for x in q})) > .5 * len(q): continue  # the same in most of its rows: a cross that says where it works, and no key
            if q and (re.search(r'\bkey|short|press|taste|touche|tecla', ''.join(head[i:i + 1])) or not all(re.fullmatch(r'\W*\d+\W*', x) for x in q)) and sum(combo(r[i][0]) is not None for r in body if len(r) > i and plain(r[i][0])) >= .55 * len(q): keys.append(i)
        if not keys: continue
        of = lambda i: head[i] if len(head) > i else ''; mac_ = [i for i in keys if re.search(r'\bmac|os x|apple', of(i))]; here = mac_ if MAC and mac_ else [i for i in keys if i not in mac_] or ([] if len(keys) > 1 or mac_ else keys); here = [i for i in here if re.search(r'win|\bpc\b', of(i))] or here
        if not here: continue
        first = lambda x: next((plain(l) for l in x.split('\n') if len(plain(l)) > 2), plain(x)); held = lambda i: sum('+' in (combo(r[i][0]) or '') for r in body if len(r) > i); k = max(here, key=lambda i: (held(i) > 1.5 * held(here[0]), -i)); rest = [i for i in range(wide) if i not in keys]  # "A" in one column and "Ctrl + A" in the next: the second one is what is pressed
        if not rest: continue
        said = lambda i: [plain(r[i][0]).lower() for r in body if len(r) > i and plain(r[i][0])]
        what = max(rest, key=lambda i: (bool(re.search(r'action|command|function|descri|task|to do|result|what|does|purpose|operation', of(i))), len(set(said(i))) > .6 * len(said(i)), sum(min(60, len(x)) for x in said(i)) - 5 * i))  # what it does is another thing in every row. Where it can be used is the same in many
        for r in body:
            if len(r) > max(k, what) and (c := combo(r[k][0])) and 2 < len(first(r[what][0])) < 160: out.append((first(r[what][0]), c))
    for l in p.lines:  # lists: "Ctrl+S: save the file", "Save the file - Ctrl+S"
        if len(l) > 160 or '|' in l: continue
        m = re.fullmatch(r'(.{1,45}?)\s*(?::|\u2013|\u2014|\s-\s|=)\s*(.{3,120})', l) or re.fullmatch(r'(.{3,110}?)\s*\((.{2,40})\)', l)
        if not m: continue
        a, b = m.groups(); c = combo(a); d = combo(b)
        if c and not d and (len(c) > 1): out.append((plain(b), c))
        elif d and not c and len(d) > 1: out.append((plain(a), d))
    seen = set(); return [x for x in out if not (x in seen or seen.add(x))]

_KEY = r'(?:the )?["\'\u201c<\[]?(space ?bar|space|enter|return|shift|ctrl|control|tab|(?:left|right|up|down)(?:(?: ?(?:/|and|or|,) ?)(?:left|right|up|down))*(?:[ -]arrows?)?|arrow keys|cursor keys|arrows|wasd|[a-z]|\u2191|\u2193|\u2190|\u2192)["\'\u201d>\]]?(?: ?(?:bar|keys?))?'
_DOES = r'(jump|duck|crouch|shoot|fire|rotate|turn|move|steer|walk|run|drop|flap|fly|accelerate|speed up|brake|slow down|thrust|attack|dash|slide|boost|launch|bounce|control|serve|hyperspace|climb|dig|kick|punch|block|swing|switch|change|flip|throw|swim|pause|mute|restart|quit)'
_SAYS = [re.compile(r'\b(?:press|use|using|hit|tap|push|hold|pressing)\b (?:down )?' + _KEY + r'(?: ?(?:/|or|and|,) ?(?:' + _KEY[:-1] + r')|(?: or| /)(?: the)? (?:tap|click|mouse|swipe)\w*)?,? (?:to|for|and) (?:make \w+ \w+ )?' + _DOES), re.compile(r'(?:^|[.,;:!\u2022\u00b7]|\band\b)\s*' + _KEY + r' ?(?:=|-|\u2013|\u2014|:|to|for) ?' + _DOES), re.compile(_DOES + r'(?: \w+){0,3}? (?:with|using|by pressing)(?: the)? ' + _KEY), re.compile(_DOES + r' ?(?::|=|-|\u2013|\u2014) ?' + _KEY + r'(?=$|[ .,;)])')]
def rules(text):
    """What a sentence on the page of a game says about its keys: 'Press Space to jump; hold Down to duck' -> [('jump', 'space'), ('duck', 'down')]. Arrow keys are 'left right up down', one after the other"""
    s = ' '.join(re.sub(r'[\u200b\u00a0]', ' ', text).lower().split()); out = []
    for i, p in enumerate(_SAYS):
        for m in p.finditer(s):
            g = [x for x in m.groups() if x]; does = next((x for x in g if re.fullmatch(_DOES, x)), ''); keys = [x for x in g if x != does]
            for k in keys:
                for q in ('left right up down'.split() if re.match(r'arrow|cursor', k) else list('wasd') if k == 'wasd' else [SAME.get(x, x) for x in re.findall(r'left|right|up|down', k)] if re.match(r'(left|right|up|down)\b', k) else [SAME.get(k, k)]):
                    if (does, q) not in out and (len(q) > 1 or i != 1 or q in s): out.append((does, 'enter' if q == 'return' else q))
    return out

AGENT = {'User-Agent': 'Mozilla/5.0 (compatible; pc)', 'Accept-Language': 'en;q=0.9,*;q=0.5', 'Accept': 'text/html,application/xhtml+xml'}
def get(url, secs=7, most=3_000_000):  # (address in the end, text). '' when there is no page of text there
    import gzip, urllib.request as r
    with r.urlopen(r.Request(url, headers={**AGENT, 'Accept-Encoding': 'gzip'}), timeout=secs) as q:
        kind = q.headers.get('Content-Type', ''); raw = q.read(most)
        if 'html' not in kind and 'text' not in kind and 'xml' not in kind or q.status != 200: return q.url, ''
        if q.headers.get('Content-Encoding') == 'gzip':
            import zlib; raw = zlib.decompressobj(31).decompress(raw)
    m = re.search(r'charset=["\']?([\w-]+)', kind) or re.search(rb'charset=["\']?([\w-]+)', raw[:3000]); m = m and (m[1] if isinstance(m[1], str) else m[1].decode())
    try: return q.url, raw.decode(m or 'utf-8', 'replace')
    except LookupError: return q.url, raw.decode('utf-8', 'replace')
NOT_THERE = re.compile(r'(^|\.)(youtube|youtu|pinterest|facebook|instagram|tiktok|amazon|ebay|reddit|quora|scribd|x|twitter|linkedin|udemy)\.(com|be|de)$|^(www\.)?(google|bing|duckduckgo)\.')
OFFICIAL = re.compile(r'^(support|help|helpx|docs?|manual|learn|wiki|developer|code)\.|/(docs?|help|manual|support|documentation|reference)/')
TO_SOMEBODY = set('to for dear hi hello hey mr mrs ms miss dr prof sir herr herrn frau an lieber liebe hallo monsieur madame mme mlle sr sra señor señora write mail email call invite send ask tell text message remind phone thank meet pay'.split())
OF_ALL = set('english german french spanish italian portuguese dutch polish russian ukrainian turkish arabic hebrew hindi japanese korean chinese mandarin latin greek swedish danish norwegian finnish czech hungarian vietnamese thai celsius fahrenheit euro dollar unicode python java javascript google microsoft apple windows mac macos linux android iphone wikipedia youtube facebook instagram whatsapp telegram github internet bluetooth monday tuesday wednesday thursday friday saturday sunday january february march april may june july august september october november december'.split())
OF_A_NAME = set('van von der den de la le da di del dos el al bin ibn zu y'.split()); CHINESE = re.compile('(?<=[给向跟找约请叫])(?:[王李张刘陈杨黄赵吴周徐孙马朱胡郭何高林罗郑梁谢宋唐许韩冯邓曹彭曾肖田董袁潘蒋蔡余杜叶程苏魏吕丁任沈姚卢姜崔钟谭陆汪范金石廖贾夏韦付方白邹孟熊秦邱江尹薛闫段雷侯龙史陶黎贺顾毛郝龚邵万钱严覃武戴莫孔向汤]|欧阳|司马|诸葛|上官)[\u4e00-\u9fff]{1,2}?(?=发|写|打|寄|回|说|讲|看|的|转|留|送|付|来|去|做|开|[，。、,.\\s]|$|先生|女士|小姐|老师|经理|同学|医生|总)')
def no_names(want, known=()):  # people and companies do not go to a search engine: what stands in quotes, two or more words with a capital beside each other, and one after "to", "Mr" or "write", unless the program knows the word, or everybody
    mine = lambda x: x.lower() in known or x.lower() in OF_ALL or 1 < len(x) < 6 and x.isupper(); bare = lambda x: re.sub(r"^\W+|(['’]s)?\W*$", '', x)
    w = CHINESE.sub(' ', re.sub('["“„«「『]([^"“”„»」』]{1,400})["“”»」』]', lambda m: m[1] if all(map(mine, map(bare, m[1].split()))) else ' ', want)).split(); b = [bare(x) for x in w]; cap = [x[:1].isupper() and not mine(x) for x in b]; first = [not i or w[i - 1][-1] in '.:;!?' and len(b[i - 1]) > 2 for i in range(len(w))]; out = set(); i = 0
    while i < len(w):
        j = i + 1
        if cap[i]:
            if first[i] and b[i].lower() in TO_SOMEBODY: i = j; continue
            while j < len(w) and not first[j] and (cap[j] or b[j].lower() in OF_A_NAME and any(cap[k] for k in range(j, min(j + 3, len(w))) if all(b[q].lower() in OF_A_NAME for q in range(j, k)))): j += 1
            if j > i + 1 or i and b[i - 1].lower() in TO_SOMEBODY: out.update(range(i, j))
        i = j
    return ' '.join(x for i, x in enumerate(w) if i not in out)
def look_up(words, most=8, secs=7):  # [(title, address)] of a search engine that answers without a browser. [] when it does not want to
    try: _, t = get('https://lite.duckduckgo.com/lite/?q=' + urllib.parse.quote_plus(words), secs)
    except (OSError, ValueError): return []
    out = []
    for m in re.finditer(r'<a\b([^>]*class=[\'"]result-link[\'"][^>]*)>(.*?)</a>', t, re.S):
        h = re.search(r'href="([^"]+)"', m[1])
        if not h: continue
        u = html.unescape(h[1]); q = urllib.parse.parse_qs(urllib.parse.urlsplit(u).query); u = q['uddg'][0] if 'uddg' in q else ('https:' + u if u.startswith('//') else u); host = urllib.parse.urlsplit(u).hostname or ''
        if u.startswith('http') and not NOT_THERE.search(host) and 'ad_domain' not in q and u not in [x[1] for x in out]: out.append((re.sub(r'<[^>]+>', '', m[2]).strip(), u))
    return out[:most]
def around(lines, want, most=3, size=520):  # the places of a page that speak of what is wanted. A line that says something, with what stands below it
    words = [w for w in re.findall(r'\w{3,}', want.lower()) if w not in LITTLE]
    if not words: return []
    has = lambda l: sum(re.search(r'(?<!\w)' + re.escape(w[:max(4, len(w) - 2)] if len(w) > 4 else w), l) is not None for w in words); low = [l.lower() for l in lines]; hit = [has(l) for l in low]; got = []; used = set()
    def worth(i): below = max(hit[i + 1:i + 4], default=0) if len(lines[i]) < 60 else 0; return hit[i] * 10 + below * 4 + min(len(lines[i]), 300) / 60 - (12 if len(lines[i]) < 60 and max((len(x) for x in lines[i + 1:i + 4]), default=0) < 60 else 0)
    for i in sorted((i for i in range(len(lines)) if hit[i] >= min(2, len(words))), key=lambda i: -worth(i)):
        if len(got) >= most or worth(i) < 10 * min(2, len(words)) - 1: break
        b = i + 1
        while b < len(lines) and sum(len(x) for x in lines[i:b + 1]) < size and b < i + 6: b += 1
        if not used & set(range(i, b)): used |= set(range(i, b)); got.append((i, ' / '.join(lines[i:b])[:size]))
    return [t for _, t in sorted(got)]
DO = re.compile(r"^\W*(step )?(\d{1,2}\W{1,3})?((now|then|next|first|finally|please|just|simply|so|and|also|again|second|third|lastly|to|in|under|on|from|once|when|after|if|with|at|inside|within|for|here)\b[^,.:]{0,90}[,:] ?|(now|then|next|first|finally|please|just|simply|you can|you need to|you will need to|you'll need to|start by|begin by)\b,? ?){0,4}(re)?(-?left[- ]|right[- ]|double[- ])?(click|select|choos|go(ing)? (to|back)|open|press|navigat|tap|enter|typ(e|ing)|check|tick|untick|uncheck|drag|pick|set|brows|hit|launch|start|add|insert|nam(e|ing)|sav(e|ing)|expand|scroll|switch|use the|giv(e|ing)|chang|highlight|hold|creat|import|export|load|mov(e|ing)|run|download|head|locat|find|specify|adjust|turn|tweak|confirm|repeat)", re.I)
SURE = re.compile(r'(?<!\w)(click|select|choose|go to|press|navigate|tap|drag|right-click|double-click|type|tick|check|open)\b', re.I)  # a line with one of these is an instruction even without a full stop; "Create a form" alone is a heading
def steps(lines, want, title='', most=950):  # (how good they are, the instructions of a page for WANT, in their order): Click Add. Choose the file. Click Convert ..
    words = [re.compile(r'(?<!\w)' + re.escape(w[:max(4, len(w) - 2)] if len(w) > 4 else w), re.I) for w in re.findall(r'\w{3,}', want.lower()) if w not in LITTLE]; is_ = [bool(DO.match(l)) and 12 < len(l) < 700 and (l.rstrip()[-1:] in '.!:;)' and len(l) > 30 or SURE.search(l) is not None) for l in lines]; best = 0, ''; k = 0
    while k < len(lines):
        if not is_[k]: k += 1; continue
        run = [k]; j = k + 1
        while j < len(lines) and j - run[-1] < 5: is_[j] and run.append(j); j += 1
        head = ' '.join(lines[max(0, k - 3):k]); text = ''; n = 0
        for x in run:
            l = re.split(r'(?<=[.!?]) (?=[A-Z])', lines[x]); l = ' '.join(l[:3])[:260]
            if len(text) + len(l) > most: break
            text += (' / ' if text else '') + l; n += 1
        about = sum(bool(w.search(head) or w.search(text)) for w in words); names = len(re.findall(r'["\u201c\u201d][^"\u201c\u201d]{2,40}["\u201c\u201d]|>|\u2192|(?<=[a-z] )[A-Z][\w/]+(?: [A-Z][\w/]+)*', text)); score = min(n, 8) + min(names, 12) / 2 + 7 * about / max(1, len(words)) + 7 * sum(bool(w.search(title)) for w in words) / max(1, len(words))
        if n > 1 and about and score > best[0]: best = score, text
        k = run[-1] + 1
    return best
LITTLE = {'the', 'and', 'for', 'with', 'how', 'into', 'from', 'that', 'this', 'you', 'your', 'can', 'use', 'using', 'make', 'get', 'set', 'all', 'one', 'two', 'its', 'are', 'was', 'has', 'have', 'then', 'them'}
def speaks_of(name, title, url):  # is that page about this program, and not about another one with a longer name (Notepad is not Notepad++, Code is not Code::Blocks)?
    p = name.lower().split('.') if re.fullmatch(r'(?!(?:paint|asp|vb|ado)\.net$)(?:[\w-]+\.)+[a-z]{2,}', name.lower()) else []; p = [x for x in reversed(p[:-2] if len(p) > 2 and p[-2] in ('co', 'com', 'org', 'gov', 'ac', 'edu') else p[:-1]) if x not in ('www', 'web', 'app')]  # a website goes by what stands before .com: hardly a page about it writes the whole address
    w = p or [x for x in re.findall(r'\w[\w.+#-]*', name.lower()) if not x.isdigit() and x not in ('microsoft', 'windows', 'google', 'adobe', 'apple', 'the', 'app', 'desktop', 'for')] or name.lower().split(); w = len(w) > 2 and [x for x in w if x not in ('file', 'manager', 'media', 'player', 'gui', 'client', 'viewer', 'program', 'application')] or w; t = f'{title} {urllib.parse.unquote(url)}'.lower(); short = ''.join(x[0] for x in w[:-1])
    says = lambda x: re.search(r'(?<![\w+])' + r'[\W_]?'.join(map(re.escape, re.sub(r'[^\w+#]|_', '', x) or x)) + r'(?![\w+]|:{2}|%2b|\.net\b|[-_ ]?plus)', t) if x.isascii() else x in t  # as a word of its own, also written apart (Prusa Slicer, 7zip): Word is not WordPress
    return (len(w) > 2 or len(p) > 1) and re.search(rf'(?<!\w){re.escape(short)}[ -]?{re.escape(w[-1])}(?![\w+])', t) is not None or len(w) > 1 and ''.join(w) in re.sub(r'[\W_]+', '', t) or all(says(x) for x in w)
def research(name, want='', secs=14, keys=True):  # both questions at the same time, and all pages at the same time. As much as has come when the time is up
    end = time.monotonic() + secs; pages = {}; ts = []; lock = threading.Lock(); order = []
    def fetch(kind, i, u):
        try: u2, t = get(u, max(2, min(8, end - time.monotonic())))
        except (OSError, ValueError, EOFError): return
        if t and speaks_of(name, (p := read_page(t)).title, u2): q = pairs(p) if kind == 'keys' else []; got = around(p.lines, want) if want else []; how = steps(p.lines, want, p.title) if want and kind == 'want' else (0, ''); pages[kind, i] = (u2, q, got, p.title.strip(), how)
    def ask(kind, words, many):
        r = look_up(words); r.sort(key=lambda x: not OFFICIAL.search(x[1].split('://', 1)[-1])); mine = [threading.Thread(target=fetch, args=(kind, i, u), daemon=True) for i, (_, u) in enumerate(r[:many])]
        with lock: order.append((kind, len(r)))
        [t.start() for t in mine]; [t.join(max(0, end - time.monotonic())) for t in mine]
    if keys: ts.append(threading.Thread(target=ask, args=('keys', f'{name} keyboard shortcuts', 5), daemon=True))
    if want: ts.append(threading.Thread(target=ask, args=('want', f'{name} {want}', 6), daemon=True))
    for i, t in enumerate(ts): i and time.sleep(.3); t.start()
    [t.join(max(0, end - time.monotonic())) for t in ts]
    got = sorted(pages.items(), key=lambda x: (x[0][0] != 'want', x[0][1])); tables = [(u, q) for (k, _), (u, q, _, _, _) in got if k == 'keys' and len(q) > 7]; out = {}; best = max((len(q) for _, q in tables), default=0)
    tables.sort(key=lambda x: (not OFFICIAL.search(x[0].split('://', 1)[-1]) or len(x[1]) < .3 * best, -len(x[1])))
    for u, q in tables[:3]:
        for what, k in q: out.setdefault((k, what.lower()[:40]), [what[:120], k])
    u, how = max(((v[0], v[4]) for v in pages.values()), key=lambda x: x[1][0], default=('', (0, '')))
    return {'keys': list(out.values())[:400], 'from': [u for u, _ in tables[:3]], 'read': told(got), 'how': [u, how[1]] if how[0] > 7 else [], 'asked': dict(order)}

def told(got, most=5):  # what the pages say about it, each thing once
    out = []; seen = set()
    for _, (u, _, r, _, _) in got:
        for t in r[:2]:
            words = set(re.findall(r'\w{4,}', t.lower()))
            if len(out) < most and words and not any(len(words & w) > .5 * min(len(words), len(w)) for w in seen): seen.add(frozenset(words)); out.append((u, t))
    return out
# ---- what the computer itself has to read about a program: its manual, its handbook, the file that says "read me"
READ_ME = re.compile(r'(read\W?me|manual|hand\W?book|help|keys|controls|usage|guide|index|faq|how\W?to|\.(page|docbook)$)', re.I); NO_BOOK = re.compile(r'(copying|copyright|licen[cs]e|change|news|authors|credits|thanks|todo|bugs|install|hacking|debian$|\.(jpe?g|png|gif|svg|css|js|c|h|py|so|dll|exe)(\.gz)?$)', re.I)
def book(name, exe='', secs=.8):  # [(which page, its text)], the most telling ones first. NAME: as it is started. EXE: its file
    import bz2, glob, gzip, os, subprocess
    end = time.monotonic() + secs; name = re.sub(r'\.(exe|app)$', '', os.path.basename(name or ''), flags=re.I); out = []; near = []
    if sys.platform != 'win32' and re.fullmatch(r'[\w.+-]+', name):
        try: t = re.sub('.\x08', '', subprocess.run(['man', '-P', 'cat', name], capture_output=True, text=True, errors='replace', timeout=2, stdin=subprocess.DEVNULL, env={**os.environ, 'MANWIDTH': '200', 'MANPAGER': 'cat', 'LC_ALL': 'C.UTF-8'}).stdout); out += [(f'man {name}', t)] if len(t) > 300 else []
        except (OSError, subprocess.SubprocessError): pass
        near = [f'/usr/share/doc/{name}*', f'/usr/share/help/C/{name}', f'/usr/share/doc/HTML/en/{name}']
    if '.app/' in exe: near.append(glob.escape(exe.split('.app/')[0]) + '.app/Contents/Resources/*.help')
    elif sys.platform == 'win32' and exe and not re.search(r'\\windows\\', exe, re.I): near.append(glob.escape(os.path.dirname(exe)))
    files = [f for d in near if name for p in ('/*', '/*/*', '/*/*/*/*.htm*')[:3 if exe.count('.app/') else 2] for f in glob.glob(d + p) if READ_ME.search(os.path.basename(f)) and not NO_BOOK.search(os.path.basename(f))]
    for f in sorted(dict.fromkeys(files), key=lambda f: (re.search(r'keys|controls', f, re.I) is None, re.search(r'read\W?me|manual', f, re.I) is None, f.count('/')))[:40]:
        if time.monotonic() > end: break
        try:
            with (gzip if f.endswith('.gz') else bz2 if f.endswith('.bz2') else __import__('builtins')).open(f, 'rb') as g: out.append((f, g.read(200_000).decode('utf-8', 'replace')))
        except (OSError, EOFError): pass
    return out
def sentences(t):  # a page of a manual in pieces that say one thing each. In a table every line stands for itself
    if re.search(r'<\w+[^>]*>', t[:3000]): p = read_page(re.sub(r'</?(?:para|title|listitem|varlistentry|term|section|item|note|td|p|page)\b[^>]*>', '<br>', t)); t = '\n\n'.join([*p.lines, *('\n'.join('  '.join(c[0].strip() for c in r) for r in q) for q in p.tables)])
    out = []
    for para in re.split(r'\n\s*\n', t.translate({0x2018: "'", 0x2019: "'", 0x201c: '"', 0x201d: '"'}).replace('\u2010\n', '')):
        l = para.split('\n'); table = sum(bool(re.match(r'\s*\S+(?: \S+){0,3}(?:\s{2,}|\t| *[-:=] +)\S', x)) for x in l) > .5 * len(l)
        out += [x.strip() for x in l] if table else re.split(r'(?<=[.;!?])\s+|,\s+(?=to\b)|\s+(?=\* )', re.sub(r'\s*\n\s*', ' ', para))
    return [x.strip() for x in out if 3 < len(x.strip()) < 400]
KEY_ = r'space[- ]?bar|space|(?:left |right )?(?:ctrl|control|shift|alt)|return|enter|tab|backspace'
ACT = r'fir(?:e|es|ing)|shoot\w*|jump\w*|bombs?|throw\w*|launch\w*|cannon|laser|missiles?|pepper'
ACT_ = ACT + r'|shots?|hit(?:s|ting)?|kick\w*|dig\w*|drop\w*|lay\w*|thrust\w*|accelerat\w*|boost|special|weapons?|turn\w*|rotat\w*|flip\w*|serve|grab\w*|attack|pick\w*|swap\w*|push\w*|blast\w*|guns?'
GO_ = r'mov\w+|left|right|up|down|directions?|steer\w*|walk\w*|run|fly|climb\w*|duck|player'
ELSE_ = r'quit|exit|abort|paus\w*|resum\w*|menus?|sav(?:e|es|ing)|load\w*|screen ?shots?|full ?screen|windowed|sound|music|volume|editor|toggle\w*|configur\w*|options?|title|restart\w*|help|undo|redo|name|highscore\w*|hall of fame|cheat\w*|debug|start(?:s|ing)? (?:the |a )?game|new game|select\w*|choos\w*|navigat\w*|zoom\w*|network|default:'
def keys_told(t):  # {key: 'act' or 'go'}: with which keys a game is played, out of its manual. The arrows are left out: they are tried in any case
    out = {}
    for c in sentences(t):
        m = re.match(r"""[\["'<]?([A-Za-z0-9,./;])[\]"'>]?(\s{2,}|\t|\s*[-:=]\s+|\s+key\W+)(.+)""", c); m = m if m and not (m[1] in 'aAiI' and not m[2].strip() and m[3].count(' ') > 3) else None; ks = [m[1].lower()] if m else []; l = (m[3] if m else c).lower()
        act, go = re.search(rf'\b({ACT_})\b', l), re.search(rf'\b({GO_})\b', l)
        if not act and not go or re.search(rf'\b({ELSE_})\b', l) and not re.search(rf'\b({ACT})\b', l): continue
        if not ks and not re.search(r'\b(keys?|press\w*|hold\w*|hit|use[sd]?|using|controls?|player ?\d?|keyboard|bar)\b', l) and not re.match(rf'\W*({KEY_})\b\W', l): continue
        if not ks or len(l) < 60:
            q = [x.lower() for m in re.finditer(r'\b[A-Za-z]\b(?:\s*(?:,\s*and|,\s*or|,|/|and|or)\s*[A-Za-z]\b)+', c) for y in [re.findall(r'\b[A-Za-z]\b', re.sub(r'\b(and|or)\b', ',', m[0]))] if not {z.lower() for z in y} <= {'a', 'i'} for x in y]
            q += [m[1].lower() for m in re.finditer(r"""["'\[<(]([A-Za-z])["'\]>)]""", c)] + [(m[1] or m[2]).lower() for m in re.finditer(r'\b([B-HJ-Zb-hj-z]) key\b|\bkey ([B-HJ-Z])\b', c)]
            for m in re.finditer(rf'\b({KEY_})\b(?!\s*\+|-\w)', l):
                k = re.sub(r'^(left|right) ', '', m[0]); after, before = l[m.end():], l[:m.start()]
                if 'bar' in k or k in ('ctrl', 'alt') or re.match(r"""\W{0,3}(keys?|bar|button|to|for|or|and)\b|\s*[-:=,\]"']|\s{2,}|$""", after) and not re.search(r'\b(a|of|in|outer|white)\s+$', before) or re.search(r'(\b(press|key|hit|use|with|hold|or|and)|,)\W{1,3}(the )?$', before): q.append({'control': 'ctrl', 'return': 'enter'}.get(k, 'space' if k.startswith('space') else k))
            ks += q
        for k in ks: k in out and out[k] == 'act' or out.__setitem__(k, 'act' if act else 'go')
    return out
def keys_in(pages):  # of all the pages: ('z c', 'shift'), what moves and what does something else
    out = {}
    for _, t in pages:
        for k, v in keys_told(t).items(): out[k] = 'act' if 'act' in (v, out.get(k)) else v
    return ' '.join(k for k, v in out.items() if v == 'go' and k not in ('enter', 'tab', 'backspace', 'q')), ' '.join(k for k, v in out.items() if v == 'act' and k not in ('q', 'p', 'tab', 'backspace'))
KEYS = {  # in our own words, for when there is no network, and because they are needed all the time
 'windows': 'show the desktop: win+d | open the File Explorer: win+e | Settings: win+i | search: win+s | run a command: win+r | history of the clipboard: win+v | all windows and desktops: win+tab | go to another window: alt+tab | half of the screen, left: win+left | half of the screen, right: win+right | full screen: win+up | smaller, or down to the taskbar: win+down | choose a layout for the window: win+z | picture of a part of the screen: win+shift+s | picture of the whole screen into a file: win+printscreen | quick settings (wifi, sound, brightness): win+a | notifications and calendar: win+n | emoji and signs: win+. | menu of the start button: win+x | new virtual desktop: win+ctrl+d | next virtual desktop: win+ctrl+right | close the virtual desktop: win+ctrl+f4 | second screen: win+p | cast to a screen: win+k | window to the next screen: win+shift+right | magnifier: win+plus | magnifier off: win+escape | Task Manager: ctrl+shift+escape | close the window: alt+f4 | menu of the window: alt+space | context menu: shift+f10 | record the screen: win+shift+r | speak instead of typing: win+h',
 'macos': 'find everything, start a program (Spotlight): cmd+space | go to another program: cmd+tab | next window of this program: cmd+` | close the window: cmd+w | end the program: cmd+q | hide the program: cmd+h | hide all others: cmd+alt+h | window into the Dock: cmd+m | settings of the program: cmd+, | full screen: ctrl+cmd+f | all windows (Mission Control): ctrl+up | windows of this program: ctrl+down | desktop to the left: ctrl+left | desktop to the right: ctrl+right | show the desktop: f11 | picture of the screen into a file: cmd+shift+3 | picture of a part of the screen: cmd+shift+4 | picture of the screen on the clipboard: ctrl+cmd+shift+3 | film the screen, choices for pictures: cmd+shift+5 | lock the screen: ctrl+cmd+q | log out: cmd+shift+q | force a program to end: cmd+alt+escape | emoji and signs: ctrl+cmd+space | the menu bar by keys: ctrl+f2 | the Dock by keys: ctrl+f3 | symbols on the right of the menu bar: ctrl+f8 | show or hide the Dock: cmd+alt+d | find a command in the menus (Help): cmd+shift+/ | go to a folder by its path: cmd+shift+g | show hidden files: cmd+shift+. | into the bin: cmd+backspace | empty the bin: cmd+shift+backspace | paste without its looks: cmd+alt+shift+v | language of the keyboard: ctrl+space',
 'explorer': 'new folder: ctrl+shift+n | rename: f2 | new tab: ctrl+t | new window: ctrl+n | close the tab: ctrl+w | address bar: alt+d | search: ctrl+f | one folder up: alt+up | back: alt+left | forward: alt+right | properties: alt+return | delete to the recycle bin: delete | refresh: f5 | select all: ctrl+a | full screen: f11 | preview pane: alt+p | details pane: alt+shift+p | copy the path: ctrl+shift+c | large symbols: ctrl+shift+2 | list: ctrl+shift+5 | details: ctrl+shift+6 | next pane: f6 | choose one more with space held: ctrl+space | copy: ctrl+c | cut: ctrl+x | paste: ctrl+v | undo: ctrl+z',
 'winword': 'copy: ctrl+c | cut: ctrl+x | paste: ctrl+v | undo: ctrl+z | redo: ctrl+y | select all: ctrl+a | find: ctrl+f | save: ctrl+s | open a file: ctrl+o | new: ctrl+n | print: ctrl+p | save as: f12 | close the document: ctrl+w | bold: ctrl+b | italic: ctrl+i | underline: ctrl+u | replace: ctrl+h | go to: ctrl+g | insert a link: ctrl+k | repeat the last action: f4 | check spelling: f7 | paste only the text: ctrl+shift+v | search for a command (Tell me): alt+q | fold or unfold the ribbon: ctrl+f1 | align left: ctrl+l | centre: ctrl+e | align right: ctrl+r | justify: ctrl+j | heading 1: ctrl+alt+1 | heading 2: ctrl+alt+2 | heading 3: ctrl+alt+3 | normal text: ctrl+shift+n | larger type: ctrl+shift+. | smaller type: ctrl+shift+, | one point larger: ctrl+] | one point smaller: ctrl+[ | window for the font: ctrl+d | bulleted list: ctrl+shift+l | indent: ctrl+m | indent less: ctrl+shift+m | hanging indent: ctrl+t | single line spacing: ctrl+1 | double line spacing: ctrl+2 | one and a half line spacing: ctrl+5 | page break: ctrl+return | line break: shift+return | section and column break, column: ctrl+shift+return | footnote: ctrl+alt+f | endnote: ctrl+alt+d | comment: ctrl+alt+m | track changes: ctrl+shift+e | superscript: ctrl+shift+plus | subscript: ctrl+= | all capitals: ctrl+shift+a | small capitals: ctrl+shift+k | change case: shift+f3 | clear the format of letters: ctrl+space | clear the format of the paragraph: ctrl+q | styles: ctrl+shift+s | pane of styles: ctrl+alt+shift+s | mark an entry for the table of contents: alt+shift+o | update fields: f9 | equation: alt+= | date as a field: alt+shift+d | page number as a field: alt+shift+p | show hidden signs: ctrl+shift+8 | print layout: ctrl+alt+p | outline: ctrl+alt+o | paragraph up: alt+shift+up | paragraph down: alt+shift+down | to the beginning: ctrl+home | to the end: ctrl+end | select to the end: ctrl+shift+end | en dash: ctrl+numpadminus | optional hyphen: ctrl+minus | non-breaking space: ctrl+shift+space | copy the format: ctrl+alt+c | paste the format: ctrl+alt+v',
 'excel': "copy: ctrl+c | cut: ctrl+x | paste: ctrl+v | undo: ctrl+z | redo: ctrl+y | select all: ctrl+a | find: ctrl+f | save: ctrl+s | open a file: ctrl+o | new: ctrl+n | print: ctrl+p | save as: f12 | close the document: ctrl+w | bold: ctrl+b | italic: ctrl+i | underline: ctrl+u | replace: ctrl+h | go to: ctrl+g | insert a link: ctrl+k | repeat the last action: f4 | check spelling: f7 | paste only the text: ctrl+shift+v | search for a command (Tell me): alt+q | fold or unfold the ribbon: ctrl+f1 | edit the cell: f2 | new line in a cell: alt+return | fill the marked cells with the entry: ctrl+return | sum: alt+= | table: ctrl+t | filter on or off: ctrl+shift+l | chart beside the cells: alt+f1 | chart on its own sheet: f11 | format cells: ctrl+1 | number format: ctrl+shift+1 | time format: ctrl+shift+2 | date format: ctrl+shift+3 | currency format: ctrl+shift+4 | percent format: ctrl+shift+5 | general format: ctrl+shift+` | border round it: ctrl+shift+7 | no borders: ctrl+shift+minus | fill down: ctrl+d | fill right: ctrl+r | flash fill: ctrl+e | today's date: ctrl+; | the time now: ctrl+shift+; | insert cells, rows, columns: ctrl+shift+plus | delete cells, rows, columns: ctrl+minus | whole row: shift+space | whole column: ctrl+space | hide rows: ctrl+9 | hide columns: ctrl+0 | show rows again: ctrl+shift+9 | edge of the data, down: ctrl+down | mark to the edge of the data: ctrl+shift+down | mark all of the data: ctrl+a | last used cell: ctrl+end | first cell: ctrl+home | next sheet: ctrl+pagedown | sheet before: ctrl+pageup | new sheet: shift+f11 | make a reference fixed ($): f4 | show formulas: ctrl+` | paste special: ctrl+alt+v | insert a function: shift+f3 | name a range: ctrl+f3 | recalculate: f9 | group rows: alt+shift+right | ungroup: alt+shift+left | note: shift+f2 | strike through: ctrl+5 | quick analysis: ctrl+q | open the list of a cell: alt+down",
 'powerpnt': 'copy: ctrl+c | cut: ctrl+x | paste: ctrl+v | undo: ctrl+z | redo: ctrl+y | select all: ctrl+a | find: ctrl+f | save: ctrl+s | open a file: ctrl+o | new: ctrl+n | print: ctrl+p | save as: f12 | close the document: ctrl+w | bold: ctrl+b | italic: ctrl+i | underline: ctrl+u | replace: ctrl+h | insert a link: ctrl+k | repeat the last action: f4 | check spelling: f7 | paste only the text: alt h v t | copy the format: ctrl+shift+c | paste the format: ctrl+shift+v | search for a command (Tell me): alt+q | fold or unfold the ribbon: ctrl+f1 | new slide: ctrl+m | copy of what is marked, or of the slide: ctrl+d | start the show: f5 | show from this slide on: shift+f5 | group: ctrl+g | ungroup: ctrl+shift+g | to the front: ctrl+shift+] | to the back: ctrl+shift+[ | one step to the front: ctrl+] | one step to the back: ctrl+[ | selection pane: alt+f10 | align left: ctrl+l | centre: ctrl+e | align right: ctrl+r | larger type: ctrl+shift+. | smaller type: ctrl+shift+, | window for the font: ctrl+t | larger shape: shift+up | wider shape: shift+right | turn right: alt+right | turn left: alt+left | move by a little: ctrl+right | next text box: ctrl+return | guides: alt+f9 | grid: shift+f9 | end the show: escape | black screen in the show: b | laser pointer in the show: ctrl+l | pen in the show: ctrl+p | presenter view: alt+f5 | paste special: ctrl+alt+v',
 'outlook': 'new mail: ctrl+n | reply: ctrl+r | reply to all: ctrl+shift+r | forward: ctrl+f | mail: ctrl+1 | calendar: ctrl+2 | people: ctrl+3 | search: ctrl+e | mark as read: ctrl+q | mark as unread: ctrl+u | delete: delete | new appointment: ctrl+shift+a | new meeting: ctrl+shift+q | new contact: ctrl+shift+c | save: ctrl+s | check the names: ctrl+k',
 'mspaint': 'copy: ctrl+c | cut: ctrl+x | paste: ctrl+v | undo: ctrl+z | redo: ctrl+y | select all: ctrl+a | save: ctrl+s | open a file: ctrl+o | new: ctrl+n | print: ctrl+p | save as: f12 | size of the picture (resize and skew): ctrl+w | properties of the picture: ctrl+e | clear the picture: ctrl+shift+n | crop to what is marked: ctrl+shift+x | thicker line: ctrl+plus | thinner line: ctrl+minus | larger view: ctrl+pageup | smaller view: ctrl+pagedown | rulers: ctrl+r | grid: ctrl+g | invert the colours: ctrl+shift+i | full screen: f11 | delete what is marked: delete',
 'photoshop': "copy: ctrl+c | cut: ctrl+x | paste: ctrl+v | undo: ctrl+z | redo: ctrl+shift+z | select all: ctrl+a | find: ctrl+f | save: ctrl+s | open a file: ctrl+o | new: ctrl+n | print: ctrl+p | save as: ctrl+shift+s | save a copy: ctrl+alt+s | export as: ctrl+alt+shift+w | step back: ctrl+z | step forward: ctrl+shift+z | free transform: ctrl+t | new layer: ctrl+shift+n | layer from what is marked, or copy of the layer: ctrl+j | merge down: ctrl+e | merge all visible layers: ctrl+shift+e | everything visible on a new layer: ctrl+alt+shift+e | group layers: ctrl+g | ungroup layers: ctrl+shift+g | clipping mask: ctrl+alt+g | layer up: ctrl+] | layer down: ctrl+[ | layer to the top: ctrl+shift+] | layer to the bottom: ctrl+shift+[ | mark nothing: ctrl+d | mark again: ctrl+shift+d | invert the selection: ctrl+shift+i | select and mask: ctrl+alt+r | feather: shift+f6 | fill: shift+f5 | fill with the foreground colour: alt+backspace | fill with the background colour: ctrl+backspace | levels: ctrl+l | curves: ctrl+m | hue and saturation: ctrl+u | colour balance: ctrl+b | black and white: ctrl+alt+shift+b | desaturate: ctrl+shift+u | invert the colours: ctrl+i | auto tone: ctrl+shift+l | auto contrast: ctrl+alt+shift+l | auto colour: ctrl+shift+b | camera raw: ctrl+shift+a | liquify: ctrl+shift+x | last filter again: ctrl+alt+f | size of the image: ctrl+alt+i | size of the canvas: ctrl+alt+c | fit on the screen: ctrl+0 | actual size: ctrl+1 | larger view: ctrl+plus | smaller view: ctrl+minus | rulers: ctrl+r | guides: ctrl+; | grid: ctrl+' | preferences: ctrl+k | move tool: v | marquee tool: m | lasso: l | object, quick selection and magic wand: w | crop: c | eyedropper: i | healing brush: j | brush: b | clone stamp: s | history brush: y | eraser: e | gradient and paint bucket: g | dodge and burn: o | pen: p | text: t | select paths: a | shapes: u | hand: h | turn the view: r | zoom: z | black and white as colours: d | swap the colours: x | larger brush: ] | smaller brush: [ | quick mask: q | change the look of the screen: f | hide the panels: tab",
 'chrome': 'new tab: ctrl+t | new window: ctrl+n | private window: ctrl+shift+n | close the tab: ctrl+w | open the closed tab again: ctrl+shift+t | next tab: ctrl+tab | tab before: ctrl+shift+tab | first tab: ctrl+1 | last tab: ctrl+9 | search the tabs: ctrl+shift+a | address bar: ctrl+l | back: alt+left | forward: alt+right | reload: ctrl+r | reload everything: ctrl+shift+r | find on the page: ctrl+f | next hit: ctrl+g | larger: ctrl+plus | smaller: ctrl+minus | normal size: ctrl+0 | full screen: f11 | bookmark: ctrl+d | bar of bookmarks: ctrl+shift+b | bookmarks: ctrl+shift+o | history: ctrl+h | downloads: ctrl+j | print: ctrl+p | save the page: ctrl+s | source of the page: ctrl+u | developer tools: f12 | console: ctrl+shift+j | delete browsing data: ctrl+shift+delete | down one screen: space | to the top: home | to the end: end',
 'code': 'all commands: ctrl+shift+p | open a file by name: ctrl+p | open a folder: ctrl+k ctrl+o | save: ctrl+s | save all: ctrl+k s | new file: ctrl+n | close the tab: ctrl+f4 | find: ctrl+f | replace: ctrl+h | find in all files: ctrl+shift+f | replace in all files: ctrl+shift+h | terminal: ctrl+` | side bar: ctrl+b | files: ctrl+shift+e | source control: ctrl+shift+g | extensions: ctrl+shift+x | problems: ctrl+shift+m | go to a line: ctrl+g | go to a symbol: ctrl+shift+o | go to the definition: f12 | rename everywhere: f2 | quick fix: ctrl+. | format the document: alt+shift+f | comment on or off: ctrl+/ | move the line up: alt+up | move the line down: alt+down | copy the line down: alt+shift+down | delete the line: ctrl+shift+k | mark the next one like it: ctrl+d | mark all like it: ctrl+shift+l | cursor below: ctrl+alt+down | fold: ctrl+shift+[ | unfold: ctrl+shift+] | split the editor: ctrl+\\ | settings: ctrl+, | run and debug: f5 | run without debugging: ctrl+f5 | breakpoint: f9 | step over: f10 | step into: f11 | zen mode: ctrl+k z',
 'blender': 'add an object: shift+a | move: g | rotate: r | scale: s | delete: x | copy: shift+d | linked copy: alt+d | edit mode on or off: tab | select all: a | select nothing: alt+a | box select: b | circle select: c | extrude: e | inset faces: i | bevel: ctrl+b | loop cut: ctrl+r | knife: k | make a face: f | merge: m | separate: p | join objects: ctrl+j | apply location, rotation, scale: ctrl+a | parent: ctrl+p | subdivision level 2: ctrl+2 | recalculate normals: shift+n | smooth by proportional editing: o | hide: h | show all: alt+h | side panel: n | tool bar: t | search for a command: f3 | render: f12 | render the animation: ctrl+f12 | save: ctrl+s | save as: ctrl+shift+s | undo: ctrl+z | redo: ctrl+shift+z | last operation, change it: f9 | insert a keyframe: i | play: space | full area: ctrl+space | view of the camera: numpad0 | shading menu: z | snapping menu: shift+s | vertices, edges, faces: 1',
 'vlc': 'open files: ctrl+o | open an address: ctrl+n | playlist: ctrl+l | save the playlist: ctrl+y | play or pause: space | stop: s | next: n | before: p | full screen: f | ten seconds on: alt+right | ten seconds back: alt+left | louder: ctrl+up | quieter: ctrl+down | without sound: m | faster: ] | slower: [ | normal speed: = | picture of the film: shift+s | subtitles: v | effects: ctrl+e | convert or save: ctrl+r | preferences: ctrl+p | quit: ctrl+q',
 'msedge': 'new tab: ctrl+t | new window: ctrl+n | private window: ctrl+shift+n | close the tab: ctrl+w | open the closed tab again: ctrl+shift+t | next tab: ctrl+tab | tab before: ctrl+shift+tab | first tab: ctrl+1 | last tab: ctrl+9 | search the tabs: ctrl+shift+a | address bar: ctrl+l | back: alt+left | forward: alt+right | reload: ctrl+r | reload everything: ctrl+shift+r | find on the page: ctrl+f | next hit: ctrl+g | larger: ctrl+plus | smaller: ctrl+minus | normal size: ctrl+0 | full screen: f11 | bookmark: ctrl+d | bar of bookmarks: ctrl+shift+b | bookmarks: ctrl+shift+o | history: ctrl+h | downloads: ctrl+j | print: ctrl+p | save the page: ctrl+s | source of the page: ctrl+u | developer tools: f12 | console: ctrl+shift+j | delete browsing data: ctrl+shift+delete | down one screen: space | to the top: home | to the end: end',
}
def table(app):  # [[what, keys]] of a program that comes with this tool
    return [[w.strip(), k.strip()] for x in KEYS.get(app, '').split(' | ') for w, _, k in [x.rpartition(': ')] if w]
