"""pc web: Python for web pages, straight over the DevTools port of a running Chrome or Edge. No second program is loaded, so a call starts in milliseconds.

  can(code)            True when every helper the code uses is here; otherwise browser-use has to run it
  Browser(port, path)  a connection, for one call or for as long as pc is awake
  run(code, browser)   runs the code with the helpers below as global names. Its exit code

By what the page says:   see(words)  click("text" or number)  fill("label" or number, value)  text(selector)  wait_for("text", secs)  save(path)
As agents know them:     new_tab  goto_url  wait_for_load  wait_for_element  wait_for_network_idle  wait  page_info  js  click_at_xy  type_text  press_key  scroll
                         fill_input  list_tabs  current_tab  switch_tab  activate_tab  close_tab  ensure_real_tab  capture_screenshot  upload_file  dispatch_key  http_get  cdp"""
import ast, base64, io, json, os, re, socket, struct, sys, time, weakref
import pc_orders as O

FLAGS = ('--disable-features=CalculateNativeWinOcclusion', '--disable-backgrounding-occluded-windows', '--disable-renderer-backgrounding', '--disable-background-timer-throttling', '--hide-crash-restore-bubble')  # a page in a window that is covered stays awake
ELSEWHERE = {'drain_events', 'release_tabs', 'list_browsers', 'use_browser', 'name_session', 'mark_tab', 'iframe_target', 'solve_captcha', 'captcha_note'}  # helpers only browser-use has
BLANK = ('about:blank', 'chrome://newtab/', 'chrome://new-tab-page/')
MADE = [lambda t: None]  # hears of every page that was opened here
FREE = [lambda: 0]  # a page that does not answer: is there a question in the way that nobody waits for? How many of them were put away
STOP = [lambda: None]  # asked again and again while something is waited for: raises when nobody wants the answer any more
now = time.monotonic
class Fail(RuntimeError):  # pc puts its own in this place
    def __init__(s, text, code='', sent=False): super().__init__(text); s.code, s.sent = code, sent
def can(code):
    try: return not {n.id for n in ast.walk(ast.parse(code)) if isinstance(n, ast.Name)} & ELSEWHERE
    except SyntaxError: return True  # it is told where the mistake is


# ---- the wire: a WebSocket, as much of it as DevTools needs
class Wire:
    def __init__(s, port, path, secs=5):
        s.s = socket.create_connection(('127.0.0.1', port), min(secs, 5)); s.s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1); s.s.settimeout(secs)
        s.s.sendall(f'GET {path} HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: {base64.b64encode(os.urandom(16)).decode()}\r\nSec-WebSocket-Version: 13\r\n\r\n'.encode()); b = b''
        while b'\r\n\r\n' not in b:
            if not (d := s.s.recv(65536)): raise OSError('the browser closed the connection')
            b += d
        head, b = b.split(b'\r\n\r\n', 1); s.rest, s.i = bytearray(b), 0  # what has come and is not read yet, and up to where it is read
        if b' 101' not in head.split(b'\r\n')[0]: raise OSError('the browser refused: ' + head.split(b'\r\n')[0].decode('latin-1'))
    def send(s, text):
        d = text.encode(); n = len(d); m = os.urandom(4); k = int.from_bytes((m * (n // 4 + 1))[:n], 'big'); d = (int.from_bytes(d, 'big') ^ k).to_bytes(n, 'big')
        s.s.settimeout(20); s.s.sendall((struct.pack('>BB', 129, 128 | n) if n < 126 else struct.pack('>BBH', 129, 254, n) if n < 65536 else struct.pack('>BBQ', 129, 255, n)) + m + d)
    def take(s, n, end):
        while len(s.rest) - s.i < n:
            s.s.settimeout(max(end - now(), .001))
            if not (d := s.s.recv(1 << 20)): raise OSError('the browser is gone')
            s.rest += d
        s.i += n; return bytes(s.rest[s.i - n:s.i])  # nothing is moved for that: thousands of messages may lie there, and to push the rest forward for each of them took twenty seconds
    def read(s, end):  # one message, None when none comes in time
        if s.i == len(s.rest) or s.i > 4 << 20: del s.rest[:s.i]; s.i = 0
        out = b''; keep = s.i
        while True:
            try:
                a, b = s.take(2, end); end_ = end if not out else now() + 20; n = b & 127
                if n > 125: n = int.from_bytes(s.take(2 if n == 126 else 8, max(end_, now() + 5)), 'big')
                d = s.take(n, max(end_, now() + 20))
            except TimeoutError: s.i = keep; return None  # the beginning of it is read again the next time
            if a & 15 == 8: raise OSError('the browser closed the connection')
            if a & 15 in (9, 10): keep = keep if out else s.i; continue
            out += d
            if a & 128: return out
    def shut(s):
        try: s.s.close()
        except OSError: pass


# ---- the browser
IDLE = re.compile(rb'\{"method":"Network\.(?!requestWillBeSent"|loadingFinished"|loadingFailed"|requestServedFromCache")')  # what nobody here asks for, and what most of the messages of a busy page are: they are not even taken apart
HERE = 'for(const n of["showSaveFilePicker","showOpenFilePicker","showDirectoryPicker"])delete window[n];try{Object.defineProperty(Navigator.prototype,"maxTouchPoints",{get:()=>0,configurable:true});for(const o of[window,Window.prototype,Document.prototype,HTMLElement.prototype])for(const n of["ontouchstart","ontouchend","ontouchmove","ontouchcancel"])delete o[n]}catch(e){}'  # what every page is told about this browser before it begins. No touching: on a laptop with a touch screen some take nothing but a finger, and here only the mouse and the keys are used. No windows for files, all of them: many ask for the one that opens to find out whether there is one that saves. a website that may choose a place on the disk asks in a window of Windows, where no program for a page gets to. Without it all of them give the file as a download, as they do in every other browser
OF_ADS = re.compile(r'^https?://([\w-]+\.)*(doubleclick\.net|googlesyndication\.com|adnxs\.com|amazon-adsystem\.com|taboola\.com|outbrain\.com|criteo\.(com|net)|2mdn\.net|adform\.net|pubmatic\.com|rubiconproject\.com)/')
OVER = "(()=>{for(const e of document.querySelectorAll('iframe')){const r=e.getBoundingClientRect(),s=getComputedStyle(e);if(r.width>.8*innerWidth&&r.height>.8*innerHeight&&s.visibility!='hidden'&&+s.opacity>.1&&/doubleclick|googlesyndication|google_ads|aswift|adnxs|taboola|outbrain/.test(e.src+' '+e.id+' '+e.name))return[r.left,r.top]}return null})()"  # does an advertisement lie over the whole page, and where does it begin?
SHUTS = "(()=>{const R=/^\\s*(close( ad)?|skip( ads?)?|dismiss|\\u00d7|\\u2715|continue to (the )?(site|page|game)|schlie\\u00dfen|fermer|cerrar|\\u5173\\u95ed|\\u8df3\\u8fc7)\\s*$/i;const look=(d,x,y)=>{for(const e of d.querySelectorAll('[id^=dismiss-button],[id^=close-button],[aria-label],button,[role=button],div,span')){const r=e.getBoundingClientRect();if(r.width<6||r.height<6||r.width>260||getComputedStyle(e).visibility=='hidden')continue;const n=e.getAttribute('aria-label')||(e.childElementCount?'':e.textContent)||'';if(/^(dismiss|close)-button/.test(e.id)||R.test(n))return[x+r.left+r.width/2,y+r.top+r.height/2]}for(const f of d.querySelectorAll('iframe')){try{if(f.contentDocument){const r=f.getBoundingClientRect(),z=look(f.contentDocument,x+r.left,y+r.top);if(z)return z}}catch(e){}}return null};return look(document,0,0)})()"  # the one thing in it that is pressed: Close
ALL = weakref.WeakSet()  # the connections there are. Each belongs to one agent, or to one part of a job, and has a current tab of its own
class Browser:
    def __init__(s, port=9222, path=None, secs=5, own=True, tabfile=None, dress=None):
        """PATH: of the browser itself, when it does not tell (a Chrome the person uses). OWN: every tab is ours; otherwise only those we have opened."""
        if not path: path = '/' + json.loads(web_get(f'http://127.0.0.1:{port}/json/version', secs=3))['webSocketDebuggerUrl'].split('/', 3)[3]
        s.w = Wire(port, path, secs); s.n = 0; s.got, s.sessions, s.open, s.fresh, s.notes = {}, {}, {}, [], []; s.own, s.file, s.dress, s.tab, s.mine = own, tabfile, dress, None, set(); s.used = False; s.going = set(); s.blank, s.broken, s.falls, s.deaf = set(), {}, {}, set(); s.at, s.pulled = {}, None; s.loads, s.answer, s.saved = {}, None, {}; ALL.add(s); s.call('Target.setDiscoverTargets', discover=True)
    def theirs(s): return {t for b in list(ALL) if b is not s for t in (*b.sessions, *b.mine)}  # the tabs of the others
    def call(s, method, session=None, secs=30, **params):
        STOP[0](); i = s.post(method, session, **params); begun = now(); end = begun + secs; looked = secs < 3
        while i not in s.got:
            if not looked and now() - begun > 1.5: looked = True; end += 1 if FREE[0]() else 0
            if session in s.broken and method.startswith('Runtime.'): raise Fail('the page broke down (a fault of the browser). It is being loaded again, and what was typed into it is gone: wait_for_load(), then once more', 'CRASHED')
            if not s.pump(min(end, now() + .5)) and now() > end: raise Fail(f'the page did not answer within {secs:g} s ({method})', 'TIMEOUT')
        r = s.got.pop(i)
        if 'error' in r: raise Fail(f"{method}: {r['error'].get('message')}", str(r['error'].get('code')))
        return r.get('result') or {}
    def post(s, method, session=None, **params): s.n += 1; s.w.send(json.dumps({'id': s.n, 'method': method, 'params': params, **({'sessionId': session} if session else {})})); return s.n
    def pump(s, end):
        STOP[0]()
        if (m := s.w.read(end)) is None: return False
        if IDLE.match(m): return True
        d = json.loads(m.decode('utf-8', 'replace'))
        if 'id' in d: s.got[d['id']] = d
        else: s.heard(d.get('method'), d.get('params') or {}, d.get('sessionId'))
        return True
    def heard(s, m, p, sid):
        if m == 'Input.dragIntercepted': s.pulled = p.get('data'); return
        if m == 'Target.attachedToTarget': s.at[p['sessionId']] = p['targetInfo'].get('url') or ''  # the address of every page: what has broken down is fetched from there
        elif m == 'Page.frameNavigated' and not p.get('frame', {}).get('parentId'): s.at[sid] = p['frame'].get('url') or ''
        o = s.open.setdefault(sid, {})
        if m == 'Network.requestWillBeSent' and p.get('type') not in ('EventSource', 'WebSocket', 'Ping', 'Media', 'Other', 'Manifest', 'Prefetch'): o[p['requestId']] = now()
        elif m in ('Network.loadingFinished', 'Network.loadingFailed', 'Network.requestServedFromCache'): o.pop(p.get('requestId'), None)
        elif m in ('Browser.downloadProgress', 'Browser.downloadWillBegin'): s.loads.setdefault(p['guid'], {}).update(p)
        elif m == 'Page.javascriptDialogOpening' and p.get('type') == 'prompt' and s.answer: s.post('Page.handleJavaScriptDialog', sid, accept=True, promptText=s.answer)  # what the file is to be called
        elif m == 'Page.javascriptDialogOpening':  # nobody is there to answer: a notice is closed, a question gets no, and leaving a page is allowed
            yes = p.get('type') in ('alert', 'beforeunload'); s.post('Page.handleJavaScriptDialog', sid, accept=yes); s.notes.append(f'(the page said: "{p.get("message", "")[:200]}"' + (')' if yes else ', answered with cancel)'))
        elif m == 'Target.attachedToTarget' and p['targetInfo'].get('url', '') in ('', *BLANK): s.blank.add(p['sessionId'])
        elif m == 'Page.frameNavigated' and not p.get('frame', {}).get('parentId'): s.broken.pop(sid, None)
        elif m == 'Page.domContentEventFired' and sid in s.blank: s.blank.discard(sid); s.post('Emulation.setFocusEmulationEnabled', sid, enabled=True)
        elif m == 'Inspector.targetCrashed':  # nothing in it answers any more, and nobody would tell
            s.broken[sid] = now(); s.falls[sid] = s.falls.get(sid, 0) + 1; s.falls[sid] < 5 and s.at.get(sid, '').startswith('http') and s.post('Page.navigate', sid, url=s.at[sid])  # not Page.reload: that would send a form a second time
        elif m == 'Target.targetCreated' and p['targetInfo'].get('type') == 'page' and p['targetInfo'].get('openerId') in s.sessions: s.fresh.append(p['targetInfo']['targetId'])
        elif m in ('Target.targetDestroyed', 'Target.detachedFromTarget'):
            for t in [t for t, x in s.sessions.items() if t == p.get('targetId') or x == p.get('sessionId')]: s.sessions.pop(t)
            if s.tab and s.tab not in s.sessions: s.tab = next(reversed(s.sessions), None)  # back to the tab before it
    def alive(s):
        try: s.call('Browser.getVersion', secs=3); return True
        except (OSError, Fail, ValueError): return False
    # tabs
    def tabs(s): return [t for t in s.call('Target.getTargets')['targetInfos'] if t['type'] == 'page' and not t['url'].startswith('devtools://') and t['targetId'] not in s.going]  # GOING: they are just being closed
    def attach(s, tid):
        if tid not in s.sessions:
            x = s.sessions[tid] = s.call('Target.attachToTarget', targetId=tid, flatten=True)['sessionId']; s.post('Page.enable', x); s.post('Network.enable', x)
            if x not in s.blank: s.post('Emulation.setFocusEmulationEnabled', x, enabled=True)  # it behaves as if it were in front, although others may be. An empty page gets that when something has come into it: Chrome 159 breaks down when it is told so just before
            if s.dress: s.post('Emulation.setUserAgentOverride', x, **s.dress)
            if s.own: s.post('Page.addScriptToEvaluateOnNewDocument', x, source=HERE); s.post('Runtime.evaluate', x, expression=HERE)
        if (x := s.sessions[tid]) in s.deaf: s.deaf.discard(x); s.post('Network.enable', x)
        s.tab = tid; s.sessions[tid] = s.sessions.pop(tid)  # the one used last stands last
        if s.file:
            try: s.file.write_text(tid)
            except OSError: pass
        return s.sessions[tid]
    def rest(s):  # the program is over, and whoever has sent it is thinking: pages with games and advertisements tell thousands of things in that time, which the next call would have to read first. So they are asked to keep quiet, but for one that is still loading
        for x in s.sessions.values():
            if x not in s.deaf and not any(now() - t < 8 for t in s.open.get(x, {}).values()): s.post('Network.disable', x); s.deaf.add(x); s.open[x] = {}
    def here(s):  # the session of the current tab: the one used last, else any of ours, else a new one
        if s.tab in s.sessions: return s.sessions[s.tab]
        t = s.tabs(); last = s.file.read_text().strip() if s.file and s.file.exists() else None; away = s.theirs()
        pick = next((x for x in t if x['targetId'] == last), None) or next((x for x in t if s.own and not away and not x['url'].startswith('chrome')), None) or next((x for x in t if s.own and x['url'] in BLANK and x['targetId'] not in away), None)
        try: return s.attach(pick['targetId'] if pick else s.make())
        except Fail:
            if not pick: raise
            s.going.add(pick['targetId']); return s.here()  # that one was just closing
    def make(s): t = s.call('Target.createTarget', url='about:blank')['targetId']; s.mine.add(t); MADE[0](t); return t
    def tidy(s, old, most=12):  # closes pages that agents have opened long ago (OLD: their numbers) and that nobody is at work in, when there are many. Never one that somebody has in front
        t = s.tabs(); away = s.theirs() | set(s.sessions); n = 0
        for x in t:
            if len(t) - n <= most: break
            if x['targetId'] in old and x['targetId'] not in away:
                try:
                    q = s.call('Target.attachToTarget', targetId=x['targetId'], flatten=True, secs=3)['sessionId']
                    if (s.call('Runtime.evaluate', q, 3, expression='document.visibilityState+document.hasFocus()').get('result') or {}).get('value') != 'visibletrue': s.going.add(x['targetId']); s.post('Target.closeTarget', targetId=x['targetId']); n += 1
                    else: s.post('Target.detachFromTarget', sessionId=q)
                except Fail: pass
        return n
    def do(s, method, secs=30, **p): return s.call(method, s.here(), secs, **p)


def web_get(url, headers=None, secs=20.0):
    from urllib.request import Request, urlopen
    with urlopen(Request(url, headers={'User-Agent': 'Mozilla/5.0', 'Accept-Encoding': 'identity', **(headers or {})}), timeout=secs) as r: return r.read().decode(r.headers.get_content_charset() or 'utf-8', 'replace')

# ---- inside the page. What can be used on it, what it is called, and where it is; also in open shadow roots and in frames of the same site
LIB = r'''(()=>{if(window.__pc&&window.__pc.v==19)return;const P=window.__pc={v:19,list:[]};
const norm=s=>(s||'').replace(/[\u2018\u2019]/g,"'").replace(/[\u201c\u201d]/g,'"').replace(/\s+/g,' ').trim();P.norm=norm;
P.ADS='ins.adsbygoogle,[data-google-query-id],[data-ad-client],[data-ad-slot],[id^=google_ads],[id^=div-gpt-ad],[id^=taboola-],[class*=ezoic-ad],#carbonads,iframe[src*="doubleclick.net"],iframe[src*="googlesyndication.com"],iframe[title="Advertisement" i],[aria-label="Advertisement" i]';
P.all=function*(sel,root,dx,dy){root=root||document;dx=dx||0;dy=dy||0;const ads=[...root.querySelectorAll(P.ADS)];for(const e of root.querySelectorAll('*')){if(ads.length&&ads.some(a=>a.contains(e)))continue;if(e.matches(sel))yield[e,dx,dy];if(e.shadowRoot)yield*P.all(sel,e.shadowRoot,dx,dy);if(e.tagName=='IFRAME'||e.tagName=='FRAME'){let d=null;try{d=e.contentDocument}catch(x){}if(d){const r=e.getBoundingClientRect();yield*P.all(sel,d,dx+r.left+e.clientLeft,dy+r.top+e.clientTop)}}}};
P.shown=e=>{const r=e.getBoundingClientRect();if(r.width<2||r.height<2)return e.type=='checkbox'||e.type=='radio'?P.label(e)!=null:false;const s=getComputedStyle(e);return s.visibility!='hidden'&&s.display!='none'&&+s.opacity>.02&&!e.closest('[aria-hidden=true],[inert]')};
P.label=e=>{const l=e.labels&&e.labels[0]||e.closest('label');return l&&l!==e?l:null};
const words=e=>{let s=(e.innerText||'').slice(0,200);if(!/[a-z]_[a-z]|^\s*[a-z]{3,20}\s*$/m.test(s))return s.trim()?s:'';for(const x of[e,...e.querySelectorAll('i,span,mat-icon')])if(!x.childElementCount&&/material|icon|symbol/i.test(getComputedStyle(x).fontFamily))s=s.replace((x.innerText||'').trim(),' ');return norm(s)};  // a letter font that draws a picture for a word: <i class="material-icons">file_download</i> is a picture, and nobody reads that word
P.guess=e=>{if(!e.matches||!e.matches(P.USE))return'';const d=e.dataset,q=s=>e.querySelector(s),LIB=/(?:^|\s)(?:fa[srlb]?|icon|bi|mdi|ri|lucide|tabler-icon|glyphicon|codicon|ti|la|ico|svg-icon)[-_]+([a-z][a-z0-9_-]{2,30})/gi,DOES=/menu|close|save|download|export|open|search|setting|play|pause|stop|next|prev|back|add|plus|delete|remove|trash|edit|undo|redo|share|upload|file|print|zoom|full-?screen|help|more|copy|paste|cut|refresh|reload|filter|sort|expand|collapse|mute|volume|send/i;let s=d.testid||d.test||d.cy||d.action||d.command||d.tool||'';
if(!s){const i=q('[data-icon]'),u=q('use'),g=q('img[src]');s=i&&i.dataset.icon||u&&(u.getAttribute('href')||u.getAttribute('xlink:href')||'').split('#')[1]||g&&!/^(data|blob):/.test(g.getAttribute('src'))&&(g.src.split(/[?#]/)[0].split('/').pop()||'').replace(/\.\w+$/,'')||''}
if(!s)for(const x of[e,...[...e.querySelectorAll('i,span,svg')].slice(0,4)]){const c=[...String(x.getAttribute('class')||'').matchAll(LIB)].map(m=>m[1]).find(c=>!/^(lg|sm|xs|fw|spin|solid|regular|only|button|wrapper|container|small|large|\d*x)$/i.test(c));if(c){s=c;break}}
if(!s&&/^[a-z][a-z_-]{3,40}$/i.test(e.id)&&DOES.test(e.id))s=e.id;if(!s)s=String(e.getAttribute('class')||'').split(/\s+/).find(c=>/^[a-z][a-z_-]{3,40}$/i.test(c)&&DOES.test(c))||'';
s=s.replace(/([a-z])([A-Z])/g,'$1 $2').replace(/[-_.:/]+/g,' ').toLowerCase().split(' ').filter(w=>w&&!/^(btn|button|icons?|ico|svg|img|trigger|toggle|wrapper|container|component|solid|regular|outline|outlined|fill|filled|item|el|js|css|ui|test|id)$|\d{3}/.test(w)).slice(0,5).join(' ');if(e.getAttribute('aria-haspopup')=='menu'&&!/menu/.test(s))s=(s+' menu').trim();
return s.length>2&&s.length<44?'('+s+')':''};  // a button without a word on it: what those who wrote the page call it. In brackets, because it is a guess
P.name=e=>{const by=(e.getAttribute('aria-labelledby')||'').split(/\s+/).map(i=>i&&(e.getRootNode().getElementById||(()=>null)).call(e.getRootNode(),i)).filter(Boolean).map(x=>x.innerText).join(' ');const field=/^(INPUT|SELECT|TEXTAREA)$/.test(e.tagName)&&!/^(button|submit|reset|image)$/.test(e.type);
let l=P.label(e),lt='';if(l){const c=l.cloneNode(true);c.querySelectorAll('input,select,textarea,option,script,style').forEach(x=>x.remove());lt=c.textContent}
let near='';if(field&&!lt&&!by&&!e.getAttribute('aria-label')&&!e.placeholder&&!e.title){let p=e.previousElementSibling||e.parentElement&&e.parentElement.previousElementSibling;near=p?(p.innerText||'').slice(0,60):''}
const n=norm(e.getAttribute('aria-label')||by||lt||(field?'':words(e)||(e.type&&e.value)||'')||e.placeholder||P.hint(e).slice(0,110)||e.alt||(e.querySelector&&(e.querySelector('img[alt],svg title')||{}).alt||'')||near||(field?e.name||e.id:(e.innerText||'').slice(0,60).replace(/_/g,' '))||(P.sw&&P.sw.get(e))||(field?'':P.guess(e))||'');const h=field||/\s/.test(n)?'':P.hint(e);return n&&h.length>n.length&&h.length<=60&&h.toLowerCase().includes(n.toLowerCase())?h:n};  // "save", and its tip says "Save output to file": that says more
P.role=e=>{const r=e.getAttribute('role');if(r)return r;const t=e.tagName;return t=='A'?'link':t=='SELECT'?'list':t=='TEXTAREA'||e.isContentEditable?'field':t=='INPUT'?(/^(button|submit|reset|image)$/.test(e.type)?'button':/^(checkbox|radio|file|range)$/.test(e.type)?e.type:'field'):/^H\d$/.test(t)?'heading':t=='VIDEO'||t=='AUDIO'?t.toLowerCase():'button'};
P.value=e=>e.tagName=='SELECT'?norm((e.selectedOptions[0]||{}).text):/^(checkbox|radio)$/.test(e.type)?(e.checked?'on':'off'):e.type=='password'?(e.value?'(filled)':''):e.isContentEditable?norm(e.innerText).slice(0,120):'value'in e&&P.role(e)!='button'?String(e.value).slice(0,120):e.getAttribute('aria-checked')||e.getAttribute('aria-selected')||e.getAttribute('aria-pressed')||'';
P.USE='a[href],button,input:not([type=hidden]),select,textarea,summary,[role=button],[role=link],[role=tab],[role=menuitem],[role=menuitemradio],[role=menuitemcheckbox],[role=checkbox],[role=switch],[role=radio],[role=option],[role=combobox],[role=textbox],[role=searchbox],[role=slider],[onclick],[contenteditable=""],[contenteditable=true],video';P.ANY=P.USE+',[title],[data-tooltip],[data-original-title],[data-bs-original-title],[data-tippy-content],[data-title],[data-tip],[tooltip]';
P.hint=e=>{let s=e.title;for(const a of ['data-tooltip','data-original-title','data-bs-original-title','data-tippy-content','data-title','data-tip','tooltip'])s=s||e.getAttribute(a);return s&&/</.test(s)?norm(new DOMParser().parseFromString(s.replace(/<\/?(div|p|br|li)[^>]*>/g,' '),'text/html').body.textContent):norm(s)};  // libraries for tips take the title away and keep it under a name of their own
P.tip=e=>{if(!P.hint(e)||/^(IFRAME|FRAME|ABBR|HTML|BODY|LINK|STYLE|SVG|OPTION|TD|TH|TR|TABLE|TIME)$/i.test(e.tagName)||(e.innerText||'').trim()||e.parentElement&&e.parentElement.closest(P.USE)||e.querySelector(P.USE))return false;const r=e.getBoundingClientRect();return r.width>7&&r.height>7&&r.width<=96&&r.height<=96};P.can=e=>e.matches(P.USE)||P.tip(e);  // a small picture that says what it is when the pointer rests on it is there to be pressed, whatever it is made of
const KEYS=/^(?:(?:ctrl|control|alt|option|shift|cmd|command|meta|strg|umschalt|[\u2318\u2325\u21e7\u2303])\s*\+?\s*)+(?:\S{1,9}|page ?up|page ?down)$|^F\d{1,2}$/i;
const own=e=>{let s='';for(const c of e.childNodes)if(c.nodeType==3)s+=c.data;return norm(s)};const there=e=>e.getClientRects().length>0&&(e.checkVisibility?e.checkVisibility({opacityProperty:true,visibilityProperty:true}):P.shown(e));
const whole=e=>{const s=norm(e.innerText);return s.length<=80&&[...e.children].every(c=>/^(U|B|I|EM|STRONG|SMALL|SUP|SUB|FONT|MARK|SPAN)$/.test(c.tagName)&&!P.can(c)&&!KEYS.test(norm(c.innerText)))?s:''};  // <u>B</u>asic colours: one word, of which one letter is marked
const said=function*(){const cov=new Set();for(const[e]of P.all('*')){if(/^(SCRIPT|STYLE|NOSCRIPT|TEMPLATE|OPTION|HTML|HEAD|BODY)$/.test(e.tagName))continue;if(cov.has(e.parentElement)){cov.add(e);continue}const u=P.can(e);let t=own(e);if(t&&e.children.length){const w=whole(e);if(w){t=w;cov.add(e)}}t=t||(u?norm(e.textContent).slice(0,80)||P.name(e):'');if(t&&there(e))yield[e,t.slice(0,80),u]}};
P.snap=()=>{P.was=new WeakMap();for(const[e,t]of said())P.was.set(e,t)};
P.news=()=>{const o=[];if(!P.was)return o;const have=new Map();for(const[e,t,u]of said()){if(P.was.get(e)===t||!u&&e.parentElement&&e.parentElement.closest(P.USE))continue;const n=u?P.name(e).slice(0,110):t;if(!n)continue;const l=o[o.length-1];if(!u&&KEYS.test(n)){if(l&&!l.k&&l.e.parentElement&&l.e.parentElement.contains(e))l.k=n;continue}if(!u&&(n.length>60||!/[\p{L}\p{N}]/u.test(n)))continue;const x={e,n,u,k:''},h=have.get(n);if(h){if(u&&!h.u)Object.assign(h,x);continue}have.set(n,x);o.push(x)}return o};
P.see=(words,most)=>{const q=norm(words).toLowerCase(),out=[],seen=new Set();P.list=[];let more=0,fresh=0;for(const x of P.news()){if(q&&!x.n.toLowerCase().includes(q)||fresh>=40)continue;P.list.push(x.e);seen.add(x.e);fresh=P.list.length;out.push([fresh,x.u?P.role(x.e):'entry',x.n,x.u?P.value(x.e):x.k,!!x.e.disabled||x.e.getAttribute('aria-disabled')=='true'])}
for(const[e]of P.all(P.ANY+',h1,h2,h3')){if(seen.has(e)||!P.shown(e)||!P.can(e)&&!/^H[123]$/.test(e.tagName))continue;const n=P.name(e).slice(0,110),r=P.role(e),v=P.value(e);if(!n&&!v&&r!='field')continue;if(q&&!(n+' '+v+' '+r).toLowerCase().includes(q))continue;const k=r+'|'+n+'|'+v;if(r=='heading'||r=='link'){if(seen.has(k))continue;seen.add(k)}if(out.length>=most){more++;continue}P.list.push(e);out.push([P.list.length,r,n,v,e.disabled||e.getAttribute('aria-disabled')=='true'])}const boards=[];for(const[e,dx,dy]of P.all('canvas,svg')){const r=e.getBoundingClientRect();if(r.width>=180&&r.height>=120&&r.bottom>0&&r.right>0&&r.top<innerHeight&&r.left<innerWidth&&there(e)&&!boards.some(b=>Math.abs(b[0]-r.left-dx)+Math.abs(b[1]-r.top-dy)+Math.abs(b[2]-r.width)+Math.abs(b[3]-r.height)<8))boards.push([r.left+dx,r.top+dy,r.width,r.height,e.width&&typeof e.width=='number'?e.width:0,e.height&&typeof e.height=='number'?e.height:0].map(Math.round))}
return{out,more,fresh,boards:q?[]:boards.slice(0,4),paints:q||more>400?[]:[...new Set(P.paints().values())].slice(0,60)}};
P.NOT=new Set("don't dont not no never without all everything everywhere others anyway force permanently forever alle alles tout tous toutes todo todos todas tutti tutto все off disable stop cancel deny block delete remove nicht kein keine ne pas non não не".split(' '));P.ANTI=/不|勿|禁|停|全部|所有|すべて|全て|모두|取消|删|刪|关闭|關閉|未|无|無|しない/;
P.words=s=>s.match(/[\p{L}\p{N}_']+/gu)||[];
P.fit=(q,n)=>{n=n.toLowerCase().replace(/[\u2018\u2019]/g,"'");q=q.replace(/[\u2018\u2019]/g,"'");if(!n)return 0;if(n==q)return 100;const a=P.words(q),b=P.words(n);if(b.length<9&&b.some(x=>P.NOT.has(x)&&!a.includes(x))||P.ANTI.test(n.split(q).join(' '))&&!P.ANTI.test(q))return 0;const esc=q.replace(/[.*+?^${}()|[\]\\]/g,'\\$&'),w=/^[\x00-\x7f]*$/.test(q)?new RegExp('(^|[^\\w])'+esc+'($|[^\\w])'):new RegExp(esc);if(w.test(n))return(n.startsWith(q)?70:50)-Math.min(30,(n.length-q.length)/6);return a.length>1&&a.every(x=>b.includes(x))?25-Math.min(15,n.length/20):0};
P.lid=()=>{const w=innerWidth,h=innerHeight,big=e=>{const s=getComputedStyle(e),r=e.getBoundingClientRect();return(s.position=='fixed'||s.position=='absolute')&&r.width>=w*.9&&r.height>=h*.9},up=(x,y)=>{for(let p=document.elementFromPoint(x,y);p&&p!==document.body&&p!==document.documentElement;p=p.parentElement)if(big(p))return p;return null};
const c=[[9,9],[w-30,9],[9,h-9],[w-30,h-9]].map(q=>up(...q));if(!c[0]||c.some(x=>x!==c[0]))return null;let d=c[0],under=0;for(const[e]of P.all(P.USE)){if(d.contains(e)||!P.shown(e))continue;const r=e.getBoundingClientRect(),x=r.left+r.width/2,y=r.top+r.height/2;if(x<0||y<0||x>w||y>h)continue;if(d.contains(document.elementFromPoint(x,y))&&++under>2)break}if(under<3)return null;
if(![...d.querySelectorAll(P.USE)].some(P.shown)){let t=null;for(let p=document.elementFromPoint(w/2,h/2);p&&p!==document.body&&p!==document.documentElement;p=p.parentElement)if(!d.contains(p)&&/fixed|absolute/.test(getComputedStyle(p).position))t=p;d=t}return d};  // a window that nobody has marked as one: a layer over the whole page, with things under it that can no longer be pressed
P.dialog=()=>{let d=null;for(const[e]of P.all('dialog[open],[role=dialog],[role=alertdialog],[aria-modal=true]'))if(there(e)&&e.getBoundingClientRect().width>60)d=e;return d||P.lid()};  // what lies open over the page: whoever names a button that is there twice means the one in it
P.find=(what,fields)=>{if(typeof what=='number')return P.list[what-1]&&P.list[what-1].isConnected?{e:P.list[what-1],s:100,twins:1}:null;let q=norm(what).toLowerCase(),nth=0;const m=q.match(/^(.+)#(\d{1,2})$/);if(m){q=m[1].trim();nth=+m[2]}const all=[],D=P.dialog();let best=null,top=0,twins=0;const F=/^(field|list|checkbox|radio|file|range|combobox|textbox|searchbox|switch|slider)$/;
for(const[e]of P.all(fields?P.USE:P.ANY+',label,[role=heading],img[alt],[tabindex],li,span,div,td')){if(!P.shown(e))continue;const use=P.can(e),r=P.role(e);if(fields&&!F.test(r))continue;let n=use?P.name(e):norm(e.innerText).length>120?'':norm(e.innerText||e.alt);let s=P.fit(q,n);if(use&&s<100&&norm(e.getAttribute('aria-label')).toLowerCase()==q)s=100;if(!s&&use)s=Math.max(P.fit(q,norm(e.placeholder)),P.fit(q,P.hint(e)),P.fit(q,norm(e.name)),r=='button'||r=='link'?0:P.fit(q,norm(P.value(e))))*.9;if(!s)continue;const b=e.getBoundingClientRect(),y=b.top+b.height/2;s+=use?20:0;s+=y>=0&&y<=innerHeight?6:0;s-=e.disabled?30:0;if(!use)s-=Math.min(9,b.width*b.height/2e5);if(D&&D!==e&&D.contains(e))s+=12;if(nth)all.push([s,e]);if(Math.abs(s-top)<.01)twins++;if(s>top+.01){top=s;best=e;twins=1}}
if(nth){const l=all.filter(x=>x[0]>top-22&&P.fit(q,(P.can(x[1])?P.name(x[1]):norm(x[1].innerText)).toLowerCase())>=70&&!all.some(y=>y[1]!==x[1]&&x[1].contains(y[1])&&y[0]>=x[0]-1));return l[nth-1]?{e:l[nth-1][1],s:100,twins:1}:null}  // Add#2: the second one of that name, in the order of the page
if(!best&&!fields&&typeof what=='string'){const c=P.colour(what);if(c)return{e:c,s:60,twins:1}}return best?{e:best,s:top,twins}:null};
P.near=what=>{const q=norm(what).toLowerCase().split(' '),o=[];for(const[e]of P.all(P.ANY)){if(!P.shown(e)||!P.can(e))continue;const n=P.name(e).slice(0,60);if(n&&!o.includes(n))o.push(n)}o.sort((a,b)=>q.filter(x=>b.toLowerCase().includes(x)).length-q.filter(x=>a.toLowerCase().includes(x)).length);return o.slice(0,25)};
P.spot=(e,still)=>{if(!still)e.scrollIntoView({block:'center',inline:'center',behavior:'instant'});let dx=0,dy=0,w=e.ownerDocument.defaultView;while(w&&w!==window&&w.frameElement){const r=w.frameElement.getBoundingClientRect();dx+=r.left+w.frameElement.clientLeft;dy+=r.top+w.frameElement.clientTop;w=w.parent}
let b=e.getBoundingClientRect();if((b.width<2||b.height<2)&&P.label(e)){e=P.label(e);b=e.getBoundingClientRect()}const top=(x,y)=>{let h=e.ownerDocument.elementFromPoint(x,y);while(h&&h.shadowRoot){const i=h.shadowRoot.elementFromPoint(x,y);if(!i||i===h)break;h=i}return h},ok=h=>{for(let x=h;x;x=x.parentNode||x.host)if(x===e)return true;return h&&h.contains&&h.contains(e)&&false};
for(const[fx,fy]of[[.5,.5],[.25,.5],[.75,.5],[.5,.25],[.5,.75],[.1,.5],[.9,.5]]){const x=b.left+b.width*fx,y=b.top+b.height*fy;if(ok(top(x,y)))return[x+dx,y+dy]}return null};
P.hex=c=>{const x=P.cx||(P.cx=document.createElement('canvas').getContext('2d'));x.fillStyle='#010203';x.fillStyle=String(c||'');const h=x.fillStyle;return h=='#010203'||h[0]!='#'?'':h};
P.paints=()=>{const g=new Map(),ids=new WeakMap();let n=0;const id=x=>x?ids.get(x)||(ids.set(x,++n),n):0;for(const[e]of P.all('*')){if(e.childElementCount>2||/^(SCRIPT|STYLE|OPTION|HTML|HEAD|BODY|INPUT|IMG|SVG)$/i.test(e.tagName))continue;const r=e.getBoundingClientRect();if(r.width<7||r.height<7||r.width>48||r.height>48||(e.textContent||'').trim()||!there(e))continue;const d=e.dataset||{};let c=P.hex(d.rgb||d.color||d.colour||d.hex||'');if(!c){const s=getComputedStyle(e).backgroundColor;c=/^rgba\(.*, ?0\)$/.test(s)?'':P.hex(s)}if(!c)continue;const k=Math.round(r.width)+'x'+Math.round(r.height)+'|'+id(e.parentElement&&e.parentElement.parentElement);(g.get(k)||g.set(k,[]).get(k)).push([e,c])}
P.sw=new Map();for(const l of g.values())if(new Set(l.map(x=>x[1])).size>=5)for(const[e,c]of l)P.sw.set(e,c);return P.sw};  // many small boxes of one size without a word, each in another colour: there a colour is chosen
P.colour=q=>{const h=P.hex(q.trim());if(!h)return null;const v=s=>[1,3,5].map(i=>parseInt(s.slice(i,i+2),16)),a=v(h);let best=null,d=80;for(const[e,c]of P.paints()){const b=v(c),k=Math.hypot(...a.map((x,i)=>x-b[i]));if(k<d){d=k;best=e}}return best};
P.set=(e,v)=>{e.focus();if(e.tagName=='SELECT'){const q=norm(v).toLowerCase(),o=[...e.options],f=o.find(x=>norm(x.text).toLowerCase()==q)||o.find(x=>x.value.toLowerCase()==q)||o.find(x=>norm(x.text).toLowerCase().includes(q));if(!f)return'no such entry. It has: '+o.map(x=>norm(x.text)).slice(0,40).join(' | ');e.value=f.value;f.selected=true}else{const p=e.tagName=='TEXTAREA'?HTMLTextAreaElement:HTMLInputElement;Object.getOwnPropertyDescriptor(p.prototype,'value').set.call(e,v)}e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}));return''};
P.shuts=D=>{let n=0,free=0;for(const[e]of P.all(P.USE)){if(n>11)break;if(e.ownerDocument!==document||D.contains(e)||!P.shown(e))continue;const r=e.getBoundingClientRect(),t=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);if(!t)continue;n++;if(e===t||e.contains(t)||t.contains(e))free++}return free<n/2||!n};  // is it over all the rest? Many a list of colours calls itself a dialog, and the menu around it can still be pressed
P.behind=rx=>{const R=new RegExp(rx,'i'),seen=[...P.all(P.ANY)].map(x=>x[0]).filter(e=>P.shown(e)&&P.can(e)),o=[];for(const[e]of P.all(P.USE+',[title]')){if(o.length>30||P.shown(e))continue;const n=P.name(e);if(!n||n.length>90||!R.test(n.replace(/([a-z])([A-Z])/g,'$1 $2').replace(/_/g,' ')))continue;let d=null;
for(let p=e.parentElement,k=0;p&&p!==document.body&&k<7&&!d;p=p.parentElement,k++){d=p.id&&seen.find(v=>[v.getAttribute('aria-controls'),v.dataset.bsTarget,v.dataset.target].some(x=>x&&x.replace('#','')==p.id))||null;if(!d){const l=seen.filter(v=>p.contains(v)&&v.compareDocumentPosition(e)&4);d=l[l.length-1]||null}}if(d)o.push([e,n,d])}return o};  // what is on the page and not to be seen tells what lies behind a button: the last one that stands before it opens it
P.offers=rx=>{const D=P.dialog(),o=[],flat=s=>s.toLowerCase().replace(/[^\p{L}\p{N}]/gu,''),here=(location.host+location.pathname).split(/[./]/).map(flat).filter(x=>x.length>3),f=new Map(P.news().map(x=>[x.e,x.n])),add=(e,r,n)=>{let a=false;if(e.tagName=='A'&&e.href&&!e.hasAttribute('download'))a=!/^(#|javascript:|blob:|data:|$)/i.test(e.getAttribute('href')||'')&&e.href.split('#')[0]!==location.href.split('#')[0];
P.list.push(e);o.push({i:P.list.length,role:r,name:n.slice(0,110),value:P.value(e),off:!!e.disabled||e.getAttribute('aria-disabled')=='true',self:here.includes(flat(n.replace(/^\s*(download|install|get)\s/i,''))),new:f.has(e),in:!!(D&&D.contains(e)),opts:e.tagName=='SELECT'?[...e.options].map(x=>norm(x.text)).slice(0,80):[],away:a})};P.list=[];
for(const[e,t,u]of said()){if(u||f.has(e)||t.length>60||e.closest(P.USE)||getComputedStyle(e).cursor!='pointer')continue;add(e,'entry',t);f.delete(e)}
for(const[e]of P.all(P.ANY))if(P.shown(e)&&P.can(e)){add(e,P.role(e),P.name(e));f.delete(e)}for(const[e,n]of f)if(!e.closest(P.USE))add(e,'entry',n);if(rx)for(const[e,n,d]of P.behind(rx)){const k=P.list.indexOf(d)+1;if(k)o.push({i:k,role:P.role(e),name:n.slice(0,110),value:'',off:false,self:false,new:false,in:!!(D&&D.contains(e)),opts:[],away:false,door:o[k-1].name,shut:o[k-1].away||o[k-1].off})}return{rows:o,open:!!D&&P.shuts(D),turns:[...P.all('progress,[role=progressbar],[aria-busy=true],[class*=spinner i],[class*=loader i]')].filter(([e])=>P.shown(e)&&e.getBoundingClientRect().width<innerWidth*.9).length,says:norm((D||{}).innerText||'').slice(0,600)+' '+[...P.news()].slice(0,30).map(x=>x.n).join(' ')}};
P.state=()=>[location.href,document.title,(document.body||{}).innerText?document.body.innerText.length:0,document.querySelectorAll('*').length,!!document.querySelector('dialog[open],[role=dialog],[aria-modal=true]')];})()'''

KEYS = {'enter': ('Enter', 13, '\r'), 'return': ('Enter', 13, '\r'), 'tab': ('Tab', 9, ''), 'escape': ('Escape', 27, ''), 'esc': ('Escape', 27, ''), 'backspace': ('Backspace', 8, ''), 'delete': ('Delete', 46, ''), 'space': (' ', 32, ' '), ' ': (' ', 32, ' '), 'arrowleft': ('ArrowLeft', 37, ''), 'arrowup': ('ArrowUp', 38, ''), 'arrowright': ('ArrowRight', 39, ''),
        'arrowdown': ('ArrowDown', 40, ''), 'left': ('ArrowLeft', 37, ''), 'up': ('ArrowUp', 38, ''), 'right': ('ArrowRight', 39, ''), 'down': ('ArrowDown', 40, ''), 'home': ('Home', 36, ''), 'end': ('End', 35, ''), 'pageup': ('PageUp', 33, ''), 'pagedown': ('PageDown', 34, ''), 'insert': ('Insert', 45, ''), 'menu': ('ContextMenu', 93, ''), 'apps': ('ContextMenu', 93, ''), 'capslock': ('CapsLock', 20, ''), 'numlock': ('NumLock', 144, ''), 'scrolllock': ('ScrollLock', 145, ''), 'pause': ('Pause', 19, ''), 'printscreen': ('PrintScreen', 44, ''),
        'ctrl': ('Control', 17, ''), 'control': ('Control', 17, ''), 'alt': ('Alt', 18, ''), 'shift': ('Shift', 16, ''), 'win': ('Meta', 91, ''), 'cmd': ('Meta', 91, ''), 'volumeup': ('AudioVolumeUp', 175, ''), 'volumedown': ('AudioVolumeDown', 174, ''), 'mute': ('AudioVolumeMute', 173, ''), 'playpause': ('MediaPlayPause', 179, ''), 'nexttrack': ('MediaTrackNext', 176, ''), 'prevtrack': ('MediaTrackPrevious', 177, ''), 'stoptrack': ('MediaStop', 178, ''),
        'browserback': ('BrowserBack', 166, ''), 'browserforward': ('BrowserForward', 167, ''), **{f'f{i}': (f'F{i}', 111 + i, '') for i in range(1, 25)}, **{f'numpad{n}': (c, vk, c) for n, c, vk in (*((i, str(i), 96 + i) for i in range(10)), ('multiply', '*', 106), ('plus', '+', 107), ('minus', '-', 109), ('period', '.', 110), ('divide', '/', 111))}}
PLACES = {'space': 'Space', 'ctrl': 'ControlLeft', 'control': 'ControlLeft', 'alt': 'AltLeft', 'shift': 'ShiftLeft', 'win': 'MetaLeft', 'cmd': 'MetaLeft', **{f'numpad{i}': f'Numpad{i}' for i in range(10)}, 'numpadmultiply': 'NumpadMultiply', 'numpadplus': 'NumpadAdd', 'numpadminus': 'NumpadSubtract', 'numpadperiod': 'NumpadDecimal', 'numpaddivide': 'NumpadDivide'}  # where a key lies, when that is not its name
BITS = {'alt': 1, 'ctrl': 4, 'cmd': 4, 'win': 4, 'control': 2, 'shift': 8} if O.MAC else {'alt': 1, 'ctrl': 2, 'win': 4, 'shift': 8}
EDITING = {'cmd+a': 'selectAll', **({'cmd+c': 'copy', 'cmd+x': 'cut', 'cmd+v': 'paste', 'cmd+z': 'undo', 'cmd+shift+z': 'redo'} if O.MAC else {})}  # on a Mac the system does these, and it never hears of a key that is sent to a page alone

SIGNS = {';': (186, 'Semicolon'), '=': (187, 'Equal'), ',': (188, 'Comma'), '-': (189, 'Minus'), '.': (190, 'Period'), '/': (191, 'Slash'), '`': (192, 'Backquote'), '[': (219, 'BracketLeft'), '\\': (220, 'Backslash'), ']': (221, 'BracketRight'), "'": (222, 'Quote')}
SHIFTED = dict(zip(')!@#$%^&*(:+<_>?~{|}"', "0123456789;=,-./`[\\]'")); ABOVE = {v: k for k, v in SHIFTED.items()}  # what stands above a key: the page is told the key, and that shift is held
def key_for(c):  # one sign as a keyboard sends it: (number of the key, its name, shift). The number is not the one of the sign: 40 is the key down, and also the sign (
    k = SHIFTED.get(c, c); up = c in SHIFTED or c.isalpha() and c.isupper() and c.isascii()
    if k in SIGNS: return *SIGNS[k], up
    if k == ' ': return 32, 'Space', False
    return (ord(k.upper()), ('Digit' if k.isdigit() else 'Key') + k.upper(), up) if k.isascii() and k.isalnum() else (0, '', up)
SHOWS = [lambda im, title, points=False: None]  # who takes the pictures that a program wants to show. POINTS: they are those of the page, and should stay so
WAYS = [lambda what, url: []]  # behind which menus something lies that is not in sight: known from when the page was learned
def around(text, words, near=240, most=10):  # the places of a long text that speak of these words: several with | between them, each as it stands there; what does not stand there is taken for a pattern
    t = re.sub(r'[ \t\xa0]+', ' ', text); spots = []; found = []; more = 0; cut_ = False
    for q in [x for x in words.split('|') if x.strip()]:
        hits = list(re.finditer(re.escape(q.strip()), t, re.I))
        try: hits = hits or [m for m in re.finditer(q, t, re.I) if m.group()]
        except re.error: cut_ = True  # the | stood inside a group: then the whole of it is one pattern
        found += hits
    if (cut_ or not found) and '|' in words:
        try: found += [m for m in re.finditer(words, t, re.I) if m.group()]
        except re.error: pass
    for m in sorted(found, key=lambda m: m.start()):
        a, z = max(0, m.start() - near), min(len(t), m.end() + near)
        if spots and a <= spots[-1][1]: spots[-1][1] = max(z, spots[-1][1])
        elif len(spots) < most: spots.append([a, z])
        else: more += 1
    cut = lambda a, z: re.sub(r'\s+', ' ', t[a:z]).strip(); return '\n'.join([f'- {"..." if a else ""}{cut(a, z)}{"..." if z < len(t) else ""}' for a, z in spots] + ([f'... and {more} more places'] if more else [])) or f'(nothing about {words} in {len(t)} signs)'

MARK = r"""want=>{const low=s=>s.toLowerCase(),want_=low(want).replace(/\s+/g,' ').trim();if(!want_||!document.body)return '';let s='',o='',at=[],block=null;
const roomy=e=>{while(e&&/^(inline|contents)/.test(getComputedStyle(e).display))e=e.parentElement;return e},put=(c,n,i)=>{if(/\s/.test(c)){if(!s||s.endsWith(' '))return;c=' '}s+=low(c)[0]||c;o+=c;at.push([n,i])};
const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT,{acceptNode:n=>n.parentElement&&!/^(SCRIPT|STYLE|NOSCRIPT|TEMPLATE|TEXTAREA)$/.test(n.parentElement.tagName)&&n.parentElement.getClientRects().length?1:2});
for(let n;n=w.nextNode();){const e=roomy(n.parentElement);if(e!==block&&s)put(' ',n,0);block=e;for(let i=0;i<n.data.length;i++)put(n.data[i],n,i)}
for(let k=-1;(k=s.indexOf(want_,k+1))>=0;){const r=document.createRange(),z=at[k+want_.length-1];r.setStart(...at[k]);r.setEnd(z[0],z[1]+1);const q=r.getBoundingClientRect();if(!q.width||!q.height)continue;
if(window.Highlight&&CSS.highlights){if(!CSS.highlights.has('pc')){CSS.highlights.set('pc',new Highlight());const c=new CSSStyleSheet();c.replaceSync('::highlight(pc){background-color:#ffd400;color:#000}');document.adoptedStyleSheets=[...document.adoptedStyleSheets,c]}CSS.highlights.get('pc').add(r)}else{const g=getSelection();g.removeAllRanges();g.addRange(r)}
window.__pcM=r;let e=r.startContainer.parentElement;while(e&&e!==document.body&&!(/auto|scroll/.test(getComputedStyle(e).overflowY)&&e.scrollHeight>e.clientHeight+4))e=e.parentElement;
if(e&&e!==document.body&&e!==document.documentElement)r.startContainer.parentElement.scrollIntoView({block:'center',behavior:'smooth'});else scrollBy({top:q.top-innerHeight*.38,behavior:'smooth'});
return o.slice(Math.max(0,k-140),k)+o.slice(k,k+want_.length+160)}return ''}"""
def helpers(b, say, ask_first, popups, pictures, folder='.'):  # FOLDER: where the agent is at work. A name without a folder means that one
    in_folder = lambda p: os.path.abspath(os.path.join(folder, str(p)))
    def open(file, *a, **k): return io.open(file if isinstance(file, int) else in_folder(file), *a, **k)
    def raw(expression, secs=30, value=True):
        r = b.do('Runtime.evaluate', secs, expression=expression, returnByValue=value, awaitPromise=True, userGesture=True)
        if x := r.get('exceptionDetails'):
            d = (x.get('exception') or {}).get('description') or x.get('text') or 'error'; raise Fail(f'JavaScript evaluation failed at line {x.get("lineNumber", 0)}, column {x.get("columnNumber", 0)}: {d[:600]}')
        v = r['result']; u = v.get('unserializableValue'); return v.get('value') if u is None else float(u.replace('Infinity', 'inf')) if not u.endswith('n') else int(u[:-1])
    def js(expression, target_id=None):
        try: return raw(expression)
        except Fail as e:
            if 'Illegal return' in str(e): return raw('(()=>{' + expression + '\n})()')
            raise
    def page(code):  # with our own words in it
        for _ in range(3):
            try: return raw(LIB + ';' + code)
            except Fail as e:
                if not re.search('context was destroyed|Cannot find context|navigated', str(e)): raise
                wait_for_load(5)
        return raw(LIB + ';' + code)
    def cdp(method, session_id=None, **p): return b.call(method, session_id or (None if method.startswith(('Browser.', 'Target.')) else b.here()), **p)
    def new_tab(url='about:blank'):
        t = b.tabs(); cur = next((x for x in t if x['targetId'] == b.tab), None); away = b.theirs()
        if not cur and b.own: cur = next((x for x in t if x['url'] in BLANK and x['targetId'] not in away), None)
        tid = cur['targetId'] if cur and cur['url'] in BLANK else b.make(); b.attach(tid); b.do('Page.bringToFront')
        if url != 'about:blank': goto_url(url)
        return tid
    def goto_url(url):
        if '://' not in url and not url.startswith(('about:', 'data:', 'file:')): url = 'https://' + url
        b.open[b.here()] = {}; r = b.do('Page.navigate', 45, url=url)
        if r.get('errorText') and 'ERR_ABORTED' not in r['errorText']: raise Fail(f'{url} did not open: {r["errorText"]}')
        return r
    def wait(seconds=1.0):
        end = now() + seconds
        while now() < end: b.pump(min(end, now() + .5))
    def slept(seconds=1.0):  # time.sleep of a program. In which of its lines, and how often: a loop that has waited in vain to its end need not wait the next time
        f = sys._getframe(1); k = f.f_code.co_filename, f.f_lineno; b.slept[k] = b.slept.get(k, 0) + 1; wait(seconds)
    def wait_for_load(timeout=15.0):  # the document is there and nothing has been fetched for a moment
        end = now() + timeout; quiet = done = None; s = b.here()
        while now() < end:
            try: ready = raw('document.readyState', 5)
            except Fail: ready = ''; done = None if s in b.broken else done
            t = now(); o = {k: v for k, v in b.open.get(s, {}).items() if t - v < 8}; b.open[s] = o
            if ready == 'complete': done = done or t
            quiet = (quiet or t) if ready == 'complete' and not o else None
            if quiet and t - quiet > .08 or done and t - done > 1.5: break
            b.pump(now() + .02)
        if popups and done:
            try:
                if n := raw(popups, 5): say(f'(closed popups on the page with: {n})')
                if n := shut_advert(): say(n)
            except Fail: pass
        return bool(done)
    def shut_advert():  # one that lies over the whole page is closed, and nothing else in it is touched
        if not b.own or not (at := raw(OVER, 5)): return ''
        for t in b.call('Target.getTargets')['targetInfos']:
            if t['type'] != 'iframe' or not OF_ADS.match(t['url']): continue
            try:
                x = b.call('Target.attachToTarget', targetId=t['targetId'], flatten=True, secs=3)['sessionId']; big = (b.call('Runtime.evaluate', x, 3, expression='[innerWidth,innerHeight]', returnByValue=True).get('result') or {}).get('value') or [0, 0]; z = (b.call('Runtime.evaluate', x, 3, expression=SHUTS, returnByValue=True).get('result') or {}).get('value') if min(big) > 380 else None; b.post('Target.detachFromTarget', sessionId=x)
            except Fail: continue
            if z:
                for k in ('mouseMoved', 'mousePressed', 'mouseReleased'): b.do('Input.dispatchMouseEvent', type=k, x=at[0] + z[0], y=at[1] + z[1], **({} if k == 'mouseMoved' else {'button': 'left', 'clickCount': 1}))
                wait(.25); return '' if raw(OVER, 5) else '(closed an advertisement that lay over the whole page)'
        return ''
    def page_info(): return raw('(()=>{const d=document.documentElement;return{url:location.href,title:document.title,w:innerWidth,h:innerHeight,sx:scrollX,sy:scrollY,pw:d.scrollWidth,ph:d.scrollHeight}})()')
    def click_at_xy(x, y, button='left', clicks=1):
        try: page('__pc.snap()')  # so that what comes up now can be told from what was there
        except Fail: pass
        b.do('Input.dispatchMouseEvent', type='mouseMoved', x=x, y=y)
        for i in range(1, clicks + 1): b.do('Input.dispatchMouseEvent', type='mousePressed', x=x, y=y, button=button, clickCount=i); b.do('Input.dispatchMouseEvent', type='mouseReleased', x=x, y=y, button=button, clickCount=i)
    def places(whats):  # points as they are, and the middle of what is called by a name. All are found first and measured together at the end: looking for the second one moves the page, and the first one with it
        names = []; page('(()=>{window.__pcD=[]})()')
        for q in whats:
            if isinstance(q, (tuple, list)): names.append(None); continue
            names.append(look_for(q, False, 6)['name']); page('(()=>{__pcD.push(__pcE)})()')
        at = page("(()=>{const r=__pcD.map(e=>e.getBoundingClientRect());if(r.length==1)return[__pc.spot(__pcD[0])];if(r.length)scrollBy({top:(Math.min(...r.map(x=>x.top))+Math.max(...r.map(x=>x.bottom))-innerHeight)/2,behavior:'instant'});return __pcD.map(e=>__pc.spot(e,1))})()") if any(names) else []
        if not all(at): raise Fail('these cannot be seen on the screen at the same time: ' + ' and '.join(repr(n) for n in names if n))
        at = iter(at); return [tuple(q) if n is None else tuple(next(at)) for q, n in zip(whats, names)], names
    def drag(start, *to, secs=.3, button='left', modifiers=0):  # pulls from one place to the next ones, as a hand does: points (x, y) or names. It draws, moves, marks, pulls a slider or an edge, and drops things where the page takes them
        if len(to) > 2 and len(to) % 2 and all(isinstance(q, (int, float)) for q in (start, *to)): q = (start, *to); start, *to = zip(q[::2], q[1::2])  # drag(10, 20, 300, 40)
        pts, names = places([start, *to]); s_ = b.here(); last = pts[0]; down = done = False; n = max(4, round(secs / .02 / max(1, len(pts) - 1))); at_ = lambda p: dict(x=p[0], y=p[1], modifiers=modifiers)
        if ask_first:
            t = raw('document.title'); [ask_first(q, t) for q in names if q]
            if names[-1] and re.search(r'\btrash\b|recycle|\bbin\b|papierkorb|corbeille|papelera|cestino|lixeira|\u56de\u6536\u7ad9|\u5e9f\u7eb8\u7bd3|\u5783\u573e|\u3054\u307f\u7bb1', names[-1], re.I): ask_first(f'Delete {names[0] or "this"}', t)
        b.pulled = None
        try: b.do('Input.setInterceptDrags', enabled=True)  # else the browser hands what is pulled to Windows, and it never arrives
        except Fail as e:
            if e.code != '-32601' and 'found' not in str(e): raise
        try:
            b.do('Input.dispatchMouseEvent', type='mouseMoved', **at_(last)); down = True; b.do('Input.dispatchMouseEvent', type='mousePressed', button=button, buttons=1 if button == 'left' else 2, clickCount=1, **at_(last))
            for a, z in zip(pts, pts[1:]):
                for i in range(1, n + 1):
                    last = (a[0] + (z[0] - a[0]) * i / n, a[1] + (z[1] - a[1]) * i / n)
                    if b.pulled is None: b.do('Input.dispatchMouseEvent', type='mouseMoved', button=button, buttons=1 if button == 'left' else 2, **at_(last))
                    else: b.do('Input.dispatchDragEvent', type='dragOver', data=b.pulled, **at_(last))
                    b.pump(now() + secs / (n * (len(pts) - 1)))
            if b.pulled: [b.do('Input.dispatchDragEvent', type=t, data=b.pulled, **at_(last)) for t in ('dragEnter', 'dragOver', 'drop')]
            done = True
        finally:  # also when somebody has cut it off: only sent, never asked, or the button would stay down for good
            if b.pulled and not done: b.post('Input.dispatchDragEvent', s_, type='dragCancel', data=b.pulled, **at_(last))
            if down: b.post('Input.dispatchMouseEvent', s_, type='mouseReleased', button=button, clickCount=1, **at_(last))
            b.post('Input.setInterceptDrags', s_, enabled=False)
        wait(.03); return f'pulled to {last[0]:.0f},{last[1]:.0f}' + (', and dropped there' if b.pulled else '')
    def type_text(text):  # into a field all at once. A line for something that only listens to the keys (a formula, a drawing board, a sheet) sign by sign, as from a keyboard
        plain = len(text) > 400 or '\n' in text or raw("(()=>{let e=document.activeElement;while(e&&(e.shadowRoot&&e.shadowRoot.activeElement||e.tagName=='IFRAME'&&(()=>{try{return e.contentDocument&&e.contentDocument.activeElement}catch(x){}})()))e=e.shadowRoot?e.shadowRoot.activeElement:e.contentDocument.activeElement;if(!e||e.tagName=='IFRAME')return true;const r=e.getBoundingClientRect(),s=getComputedStyle(e);return(/^(INPUT|TEXTAREA)$/.test(e.tagName)||e.isContentEditable)&&r.width>12&&r.height>8&&s.visibility!='hidden'&&+s.opacity>.02&&r.right>0&&r.bottom>0})()")
        if plain: return b.do('Input.insertText', text=text) and None
        for c in text: press_key(c); b.pump(now() + .012)  # such a page works on each of them before it takes the next
    def press_key(key, modifiers=0):  # by whatever name an agent knows it: Cmd+A, Control+Shift+ArrowRight, ctrl+enter. One that is not there types nothing: a letter would be left of it, in the middle of a text
        c = ''; key = str(key)
        if len(key) != 1 or modifiers:
            try: c = O.chord('+'.join([n for bit, n in ((1, 'alt'), (2, 'ctrl'), (4, 'cmd'), (8, 'shift')) if modifiers & bit] + [key]), 'cmd')
            except O.Unclear as e: raise Fail(f'{e}. Nothing was pressed' + (f'. type_text({json.dumps(key, ensure_ascii=False)}) types a text' if '+' not in key else ''))
            key = '+' if c[-1:] == '+' else c.split('+')[-1]; modifiers = sum({BITS[h] for h in c[:-len(key)].split('+') if h in BITS}); key = ABOVE.get(key, key.upper()) if modifiers & 8 and len(key) == 1 else key
        vk, code, up = key_for(key) if len(key) == 1 else (0, PLACES.get(key, ''), False); modifiers |= 8 if up else 0
        k, vk, t = KEYS[key] if len(key) > 1 else (key, vk, key); t = '' if modifiers & 7 else t; q = dict(key=k, windowsVirtualKeyCode=vk, nativeVirtualKeyCode=vk, code=code or k, modifiers=modifiers, isKeypad=key.startswith('numpad'))
        extra = {'commands': [EDITING[e]]} if (e := re.sub(r'^ctrl', 'cmd', c)) in EDITING else {}; b.do('Input.dispatchKeyEvent', type='keyDown' if t else 'rawKeyDown', **q, **({'text': t} if t else {}), **extra); b.do('Input.dispatchKeyEvent', type='keyUp', **q)
    def scroll(x, y, dy=-300, dx=0): b.do('Input.dispatchMouseEvent', type='mouseWheel', x=x, y=y, deltaX=dx, deltaY=dy)
    def wait_for_element(selector, timeout=10.0, visible=False):
        end = now() + timeout; q = json.dumps(selector); c = f'(()=>{{const e=document.querySelector({q});return !!e' + ('&&!!(e.offsetWidth||e.getClientRects().length)' if visible else '') + '})()'
        while not raw(c):
            if now() > end: return False
            wait(.05)
        return True
    def wait_for_network_idle(timeout=10.0, idle_ms=500):
        end = now() + timeout; q = now(); s = b.here()
        while now() < end:
            if b.open.get(s): q = now()
            if now() - q > idle_ms / 1000: return True
            b.pump(now() + .03)
        return False
    def fill_input(selector, text, clear_first=True, timeout=0.0):
        if timeout and not wait_for_element(selector, timeout): raise Fail(f'no element fits {selector}')
        page(f'(()=>{{const e=document.querySelector({json.dumps(selector)});if(!e)throw Error("no element fits");e.focus();{"e.select&&e.select();" if clear_first else ""}}})()'); type_text(text); raw(f'(()=>{{const e=document.querySelector({json.dumps(selector)});e.dispatchEvent(new Event("change",{{bubbles:true}}))}})()')
    def dispatch_key(selector, key='Enter', event='keypress'): raw(f'document.querySelector({json.dumps(selector)}).dispatchEvent(new KeyboardEvent({json.dumps(event)},{{key:{json.dumps(key)},keyCode:{KEYS.get(key.lower(), (0, 0))[1]},bubbles:true}}))')
    def capture_screenshot(path=None, full=False, max_dim=None):
        z = {}
        if full: i = page_info(); z = dict(captureBeyondViewport=True, clip=dict(x=0, y=0, width=i['pw'], height=min(i['ph'], 16000), scale=1))
        d = base64.b64decode(b.do('Page.captureScreenshot', 60, format='png', **z)['data']); path = in_folder(path) if path else os.path.join(pictures, f'web-{int(time.time() * 1000)}.png'); io.open(path, 'wb').write(d)
        if max_dim:
            from PIL import Image
            im = Image.open(path); im.thumbnail((max_dim, max_dim)); im.save(path)
        return path
    def show(full=False):  # the answer is a picture of the page, whether or not its window can be seen. Its points are those of the page, on every screen: what is read off it is right for click(x, y) and drag
        from PIL import Image
        im = Image.open(capture_screenshot(full=full)).convert('RGB'); i = page_info(); size = (i['w'], i['h'])
        if not full and im.size != size and min(size) > 0: im = im.resize(size, Image.LANCZOS)  # a screen that is set to 150 %
        SHOWS[0](im, i['title'], not full)
    def list_tabs(include_chrome=True): return [{'targetId': t['targetId'], 'target_id': t['targetId'], 'title': t['title'], 'url': t['url'], 'owner': 'you' if b.own or t['targetId'] in b.mine else None} for t in b.tabs() if include_chrome or not t['url'].startswith('chrome')]
    def tid(t): return t.get('targetId') or t.get('target_id') if isinstance(t, dict) else t
    def current_tab(): b.here(); return next((t for t in list_tabs() if t['targetId'] == b.tab), None)
    def switch_tab(target, activate=True): b.attach(tid(target)); activate and b.do('Page.bringToFront'); return tid(target)
    def activate_tab(target): b.call('Target.activateTarget', targetId=tid(target))
    def close_tab(target=None):
        t = tid(target) if target else b.tab or (b.here(), b.tab)[1]
        if not b.own and t not in b.mine: raise Fail('that tab belongs to the person: only tabs opened here are closed')
        away = b.theirs()
        if all(x['targetId'] == t or x['targetId'] in away for x in b.tabs()): b.make()  # a browser goes with its last tab, and with it everything that somebody has signed in to. The pages of others do not count: they may be closing theirs in this very moment
        b.call('Target.closeTarget', targetId=t); end = now() + 2
        while t in b.sessions and now() < end: b.pump(now() + .05)
        if b.tab in b.sessions: b.attach(b.tab)
    def ensure_real_tab(): b.here(); return current_tab()
    def upload_file(target, path):
        paths = [in_folder(p) for p in (path if isinstance(path, (list, tuple)) else [path])]; miss = [p for p in paths if not os.path.exists(p)]
        if miss: raise Fail('no such file: ' + ', '.join(miss))
        if isinstance(target, int): return b.do('DOM.setFileInputFiles', backendNodeId=target, files=paths)
        r = b.do('Runtime.evaluate', expression=f'document.querySelector({json.dumps(target)})'); o = r['result'].get('objectId')
        if not o: raise Fail(f'no element fits {target}')
        b.do('DOM.setFileInputFiles', objectId=o, files=paths)
    def http_get(url, headers=None, timeout=20.0): return web_get(url, headers, timeout)

    # by what the page says
    def see(words=None, most=60):
        r = page(f'__pc.see({json.dumps(words or "")},{most})'); new = r.get('fresh') or 0; i = raw('[document.title,location.href,scrollY+innerHeight<document.documentElement.scrollHeight-40]'); out = [f'{i[0][:90]}  {i[1][:140]}'] + [f'{n} {role} "{name}"' + (f' = {v}' if v else '') + (' (off)' if off else '') for n, role, name, v, off in r['out']]
        if new: out.insert(1, 'came up at the last click:'); out[new + 2:new + 2] = ['besides that:'] if len(out) > new + 2 else []
        for x, y, w, h, pw, ph in r.get('boards') or []: out.append(f'a drawing or board from {x},{y} to {x + w},{y + h}' + (f', {pw} x {ph} points of its own' if pw and (pw, ph) != (w, h) else ''))  # for click_at_xy and drag
        if r.get('paints'): out.append('colours to choose, click("#ffff00") or click("yellow") takes the nearest: ' + ' '.join(r['paints']))
        return '\n'.join(out + ([f'... {r["more"]} more: see("word") filters'] if r['more'] else []))
    bare = lambda t: re.sub(r'[\s:*\u2026.]+$', '', re.sub(r'\s+', ' ', str(t)).replace('\u2019', "'")).strip().lower()
    def look_for(what, fields, secs):
        end = now() + secs; was = since = None; way = None
        while True:
            r = page(f'(()=>{{const f=__pc.find({json.dumps(what)},{json.dumps(fields)});if(!f)return null;window.__pcE=f.e;return{{role:__pc.role(f.e),name:__pc.name(f.e).slice(0,120),type:f.e.type||"",tag:f.e.tagName,off:!!f.e.disabled||f.e.getAttribute("aria-disabled")=="true",value:__pc.value(f.e),edit:!!f.e.isContentEditable,s:f.s,twins:f.twins}}}})()')
            if r and (r['role'], r['name']) != was: was, since = (r['role'], r['name']), now()
            if r: r['close'] = isinstance(what, str) and bare(r['name']) != bare(what)
            if r and not r['off'] and (not r['close'] or now() - since > .35 and way is not None) or now() > end: break  # a name that is only close is looked at twice: the right one may still be on its way
            if way is None and secs > .5 and isinstance(what, str) and now() > end - secs + .3:  # not in sight: it may lie in a menu
                way = [] if fields else WAYS[0](what, raw('location.href'))
                if way: [click(x, .4) for x in way]; end = max(end, now() + 2); was = since = None; continue
            b.pump(now() + .08)
        if not r: raise Fail(f'nothing called {what!r} on this page' + (' that can be filled' if fields else '') + '. It has: ' + ' | '.join(page(f'__pc.near({json.dumps(str(what))})')))
        if r['off']: raise Fail(f'"{r["name"]}" is switched off')
        if isinstance(what, int):  # a number counts only on the list it was read from. For whoever does the same again later: the name that leads to the same thing, None when there is none
            name = next((n for n in (r['name'], *(f'{r["name"]}#{k}' for k in range(1, 9))) if r['name'] and page(f'(()=>{{const g=__pc.find({json.dumps(n)},{json.dumps(fields)});return !!g&&g.e===window.__pcE}})()')), None); b.numbers[what] = name if b.numbers.get(what, name) == name else None
        return r
    def there(what):  # can something with this name be pressed right now?
        try: return bool(look_for(what, False, 0))
        except Fail: return False
    def after(was, secs=.6):  # what a step has changed: a new tab, a new address, more text
        end = now() + secs; q = None
        while now() < end and not b.loads:  # a file that comes is what was wanted
            b.pump(now() + .03)
            if b.fresh: t = b.fresh.pop(); b.attach(t); wait_for_load(10); return f' -> a new tab: {page_info()["url"][:150]}'
            try: s = page('__pc.state()')
            except Fail: s = None
            if not s or s[0] != was[0]:
                if s and s[0].endswith('#google_vignette') and (n := shut_advert()): return f' {n}. What was pressed may have to be pressed once more'
                if s and s[0].split('#')[0] == was[0].split('#')[0]: return f' -> now at {s[0][:150]}'
                wait_for_load(12); i = page_info(); return f' -> now at {i["url"][:150]} ({i["title"][:80]})'
            if s != q: q, end = s, max(end, now() + .12) if s != was else end
            elif s != was: break
        if not q or q == was: return ''
        try: new = page('__pc.news().map(x=>x.n)')
        except Fail: new = []
        n = 0; row = []
        for x in new:
            if n + len(x) > 700: break
            row.append(x); n += len(x) + 3
        return ' -> ' + ('a dialog opened' if q[4] and not was[4] else 'the page has changed' if not row else 'came up') + (': ' + ' | '.join(row) + (f' .. and {len(new) - len(row)} more' if len(row) < len(new) else '') if row else '')
    def click(what, secs=6):
        if type(what) in (int, float) and type(secs) in (int, float) and (type(what) is float or type(secs) is float or secs > 30): click_at_xy(what, secs); wait(.05); return f'clicked at {what:.0f},{secs:.0f}'  # click(300, 420) means the point, and not number 300 of the list within 420 seconds
        r = look_for(what, False, secs); ask_first and ask_first(r['name'], raw('document.title'), what if isinstance(what, str) else None); was = page('__pc.state()'); p = page('__pc.spot(__pcE)')
        if p: wait(.02); p = page('__pc.spot(__pcE)') or p; click_at_xy(*p)
        else: page('__pc.snap();__pcE.click()')  # something lies over all of it
        return f'clicked {r["role"]} "{r["name"][:80]}"' + after(was) + ('' if r['twins'] < 2 else f' (there are {r["twins"]} like it, this was the first: see() numbers them)')
    def fill(what, value, secs=6):
        r = look_for(what, True, secs); e = '__pcE'
        if r['tag'] not in ('INPUT', 'SELECT', 'TEXTAREA') and not r['edit'] and r['role'] not in ('field', 'list', 'checkbox', 'radio', 'switch', 'slider', 'textbox', 'searchbox', 'combobox') or r['type'] in ('button', 'submit', 'reset', 'image'): raise Fail(f'{"number " + str(what) if isinstance(what, int) else what!r} is the {r["role"]} "{r["name"][:60]}", not a field')
        if r['close']: say(f'(the field is called "{r["name"][:80]}")')
        if r['type'] == 'password': raise Fail('a password: the person types that')
        if r['role'] in ('checkbox', 'radio', 'switch'):
            on = value if isinstance(value, bool) else str(value).lower() in ('on', 'yes', 'true', '1')
            if (r['value'] in ('on', 'true')) != on:
                p = page('__pc.spot(__pcE)'); click_at_xy(*p) if p else raw('__pcE.click()'); wait(.03)
            v = page('__pc.value(__pcE)')
            if (v in ('on', 'true')) != on: raise Fail(f'"{r["name"]}" stays {v}')
            return v
        if r['type'] == 'file':
            value = in_folder(value)
            if not os.path.exists(value): raise Fail(f'no such file: {value}')
            return b.do('DOM.setFileInputFiles', objectId=b.do('Runtime.evaluate', expression=e)['result']['objectId'], files=[str(value)]) or str(value)
        value = str(value)
        if r['tag'] == 'SELECT' or r['type'] in ('date', 'time', 'datetime-local', 'month', 'week', 'color', 'range'):
            if bad := page(f'__pc.set({e},{json.dumps(value)})'): raise Fail(f'"{r["name"]}": {bad}')
        else:
            p = page('__pc.spot(__pcE)'); click_at_xy(*p) if p else None; page(f'(()=>{{const e={e};e.focus();if(e.isContentEditable){{const s=getSelection();s.selectAllChildren(e)}}else e.select&&e.select()}})()')
            if value: type_text(value)
            else: press_key('Backspace')
            raw(f'{e}.dispatchEvent(new Event("change",{{bubbles:true}}))')
        v = raw(f'(()=>{{const e={e};return e.tagName=="SELECT"?(e.selectedOptions[0]||{{}}).text:e.isContentEditable?e.innerText:e.value}})()') or ''; same = lambda a, c: re.sub(r'\s+', ' ', a).strip().lower() == re.sub(r'\s+', ' ', c).strip().lower()
        if not same(v, value) and r['tag'] in ('INPUT', 'TEXTAREA'): page(f'__pc.set({e},{json.dumps(value)})'); v = raw(f'{e}.value') or ''
        if not same(v, value) and value.lower() not in v.lower(): raise Fail(f'"{r["name"]}" now holds "{v[:80]}", not "{value[:80]}"')
        return v
    def save(path, *way, secs=60, over=False):  # what was made on this page goes into this file, in the kind that its ending says. Where that is done (Export, Download, a menu, a window with kinds) it finds by itself. WAY: names to go along first
        import pc_save as V
        p, e = V.place(path, folder, over or b.saved.get(os.path.normcase(in_folder(path)), 0) == (os.path.exists(in_folder(path)) and os.stat(in_folder(path)).st_mtime_ns), Fail); stem = os.path.splitext(p)[0]; end = now() + secs; seen_ = set(); wrong = []; home = b.tab; away = b.theirs()  # what the page of another agent gives is not ours
        def came(most):
            until = now() + most
            while True:
                for g, d in list(b.loads.items()):
                    if g in seen_ or d.get('frameId') in away: continue
                    if d.get('state') in (None, 'inProgress'):  # first it is only told that one will begin
                        until = end
                        if now() > end: raise Fail(f'the file is on its way, {d.get("receivedBytes", 0):,.0f} of {d.get("totalBytes") or 0:,.0f} bytes so far. It goes to the folder for downloads')
                        break
                    seen_.add(g)
                    if d.get('state') == 'completed' and d.get('filePath'): return d['filePath']
                if b.tab != home or not raw('/html/.test(document.contentType)'):  # the page shows it instead: a picture or a text in a tab of its own
                    k = {'image/svg+xml': 'svg', 'image/png': 'png', 'image/jpeg': 'jpg', 'image/webp': 'webp', 'image/gif': 'gif', 'application/pdf': 'pdf', 'application/json': 'json', 'text/plain': 'txt', 'text/csv': 'csv', 'text/xml': 'xml', 'application/xml': 'xml'}.get(raw('document.contentType'))
                    if k and (not e or V.same_kind(k, e) or k == 'txt' and e in V.PLAIN):
                        d = base64.b64decode(raw("fetch(location.href).then(r=>r.arrayBuffer()).then(a=>{let s='';const u=new Uint8Array(a);for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode(...u.subarray(i,i+32768));return btoa(s)})", 60)); f = os.path.join(pictures, f'page-{int(time.time() * 1000)}.{e or k}')
                        with io.open(f, 'wb') as h: h.write(d)
                        back(); return f
                    back()
                if now() > until: return None
                b.pump(min(until, now() + .05))
        def back():  # to the page where the work is
            if b.tab != home and home in b.sessions: close_tab(); b.attach(home)
            elif b.tab == home: raw('history.back()'); wait_for_load(5)
        def right(f): k = os.path.splitext(f)[1][1:].lower(); return not e or not k or V.same_kind(k, e) or k == 'txt' and e in V.PLAIN or wrong.append(f)
        last = [{}, None]
        def offers(): last[0] = r = page(f'__pc.offers({json.dumps(V.FETCH.pattern)})'); last[1] = r['turns'] if last[1] is None else min(last[1], r['turns']); return r['rows'], r['open']
        def busy(): return (bool(V.WORKS.search(last[0].get('says') or '')) or last[0]['turns'] > last[1]) and not any(r['in'] and not r['off'] and r['role'] != 'entry' and r['name'] and not V.OUT.fullmatch(V.bare(r['name']).strip('()')) and not V.AWAY.search(r['name']) for r in last[0]['rows'])  # it says so, or something turns that did not before, and it does not ask for anything at the same time. An invitation to sign up beside it is no question
        def do(step):
            if step[0] == 'choose': fill(step[1]['i'], step[2])
            elif step[0] == 'fill': fill(step[1]['i'], os.path.basename(stem))
            elif step[0] == 'press': click(step[1]['i'])
            elif step[1]: click(step[1]['i'])
            else: press_key('Escape')
        try:
            b.loads.clear(); b.answer = os.path.basename(p); b.call('Browser.setDownloadBehavior', behavior='default', eventsEnabled=True)
            for n in way: click(n)
            f, steps = V.hunt(e, end, offers, do, came, busy, right, way)
        finally:
            b.answer = None; b.loads.clear(); b.post('Browser.setDownloadBehavior', behavior='default', eventsEnabled=False)
        by = f', by {" > ".join(steps)}' if steps else ''
        if f: [os.path.exists(x) and os.remove(x) for x in wrong]; f = V.put(f, p if e else p + os.path.splitext(f)[1]); b.saved[os.path.normcase(f)] = os.stat(f).st_mtime_ns; return V.told_of(f) + by  # what this agent has saved there itself, and nobody has touched since, it may save once more
        if wrong: f = V.put(wrong[-1], stem + os.path.splitext(wrong[-1])[1]); [os.path.exists(x) and os.remove(x) for x in wrong]; raise Fail(f'no .{e} came out of this page, only {V.told_of(f)}{by}')
        if e == 'pdf' and not steps:
            with io.open(p, 'wb') as h: h.write(base64.b64decode(b.do('Page.printToPDF', 60, printBackground=True)['data']))
            b.saved[os.path.normcase(p)] = os.stat(p).st_mtime_ns; return V.told_of(p) + ', the page itself as it would be printed: it has no export of its own'
        raise Fail(f'no file came out of this page{by}. ' + ('"Save" here may keep it with the website, for others to see too: save(path, "Save") presses it. ' if any(re.fullmatch('save( \\w+)?', V.bare(r['name'])) and not r['off'] for r in last[0].get('rows') or []) else '') + 'Go to where it is done yourself, then save(path) again, or save(path, "NAME", "NAME") along the names')
    def read_all(urls, about='', limit=3500, secs=20):  # several pages at the same time, each in a tab of its own that nobody sees and that goes away again. For each its title, address and text; with ABOUT only what stands around these words
        urls = [urls] if isinstance(urls, str) else list(urls); was = b.tab; tabs = []; done = {}; seen_ = {}; out = []
        def ask(s, code):
            r = b.call('Runtime.evaluate', s, 8, expression=code, returnByValue=True, awaitPromise=True); return (r.get('result') or {}).get('value')
        try:
            for u in urls: t = b.call('Target.createTarget', url='about:blank', background=True)['targetId']; b.mine.add(t); s = b.attach(t); b.post('Page.navigate', s, url=u if '://' in u else 'https://' + u); tabs.append((u, t, s))
            end = now() + secs
            while now() < end and len(done) < len(tabs):
                for u, t, s in tabs:
                    if t in done: continue
                    try: state, size, at = ask(s, '[document.readyState,((document.body||{}).innerText||"").length,location.href]') or ('', 0, '')
                    except Fail: continue
                    if at != 'about:blank' and size > 150 and state != 'loading' and seen_.get(t, (0, 0))[0] == size and now() - seen_[t][1] > (.4 if state == 'complete' else 1.5): done[t] = True
                    elif seen_.get(t, (0, 0))[0] != size: seen_[t] = size, now()
                b.pump(now() + .1)
            for u, t, s in tabs:
                try: title, at, body = ask(s, '[document.title,location.href,((document.querySelector("main,article,[role=main]")||document.body).innerText||"").length>400?(document.querySelector("main,article,[role=main]")||document.body).innerText:document.body.innerText]')
                except (Fail, TypeError): title, at, body = '', u, ''
                body = re.sub(r'\n{3,}', '\n\n', body or '').strip(); say_ = (f'(only {len(body)} signs came. Such a page may want to see a person first: open it with new_tab and look)\n' if len(body) < 700 else '') + around(body, about) if about and body else body[:limit] + (f'\n... {len(body) - limit} more signs' if len(body) > limit else ''); out.append(f'== {title or "(did not load)"}  {at}\n{say_}')
        finally:
            for u, t, s in tabs: b.sessions.pop(t, None); b.going.add(t); b.post('Target.closeTarget', targetId=t)  # also when nobody waits for the answer any more
            if was in b.sessions: b.attach(was)
        return out
    def search(words, most=10):  # looked up in a search engine: title, address and what is said about it, one below the other
        from urllib.parse import quote
        was = b.tab; t = b.call('Target.createTarget', url='about:blank', background=True)['targetId']; b.mine.add(t); s = b.attach(t); b.post('Page.navigate', s, url='https://duckduckgo.com/?q=' + quote(words)); end = now() + 10; r = []; n = since = 0; code = """(()=>{const own=location.hostname.split('.').slice(-2).join('.'),o=[],seen=new Set();for(const a of document.querySelectorAll('a[href]')){let u;try{u=new URL(a.href)}catch(e){continue}if(!/^http/.test(u.protocol)||u.hostname.endsWith(own)||a.closest('footer,nav,header,[role=navigation],[role=contentinfo],[role=dialog]'))continue;const t=a.innerText.replace(/\\s+/g,' ').trim();if(t.length<12||/^https?:|›/.test(t)||seen.has(u.href))continue;let p=a,x='';for(let i=0;i<7&&p.parentElement;i++){p=p.parentElement;x=p.innerText.replace(/\\s+/g,' ').trim();if(x.length>t.length+90)break}seen.add(u.href);o.push([t,u.href,x.replace(t,'').slice(0,260)])}return o})()"""
        try:
            while now() < end and len(r) < 5 and not (r and now() - since > 2.5):  # a rare thing has only a few
                b.pump(now() + .15)
                try: r = (b.call('Runtime.evaluate', s, 8, expression=code, returnByValue=True).get('result') or {}).get('value') or []
                except Fail: pass
                if len(r) != n: n, since = len(r), now()
            if not r:  # there may really be nothing. But a page that did not load, or wants to know whether a person is there, looks the same from here
                try: i = b.call('Runtime.evaluate', s, 8, expression='[document.title,location.href,((document.body||{}).innerText||"").replace(/\\s+/g," ").slice(0,300)]', returnByValue=True)['result']['value']
                except (Fail, KeyError): i = ['', '', '']
                return f'(no results came. The page is "{i[0]}" {i[1][:120]} and says: {i[2] or "nothing"})'
        finally:
            b.sessions.pop(t, None); b.going.add(t); b.post('Target.closeTarget', targetId=t)
            if was in b.sessions: b.attach(was)
        return '\n'.join(f'{i}. {t}\n   {u}\n   {x}' for i, (t, u, x) in enumerate(r[:most], 1))
    def text(selector=None, limit=4000, about=''):
        what = f'document.querySelector({json.dumps(selector)})' if selector else 'document.querySelector("main,article,[role=main]")||document.body'
        t = raw('(()=>{const e=' + what + ';return e?(e.innerText||e.value||""):null})()')
        if t is None: raise Fail(f'no element fits {selector}')
        t = re.sub(r'\n{3,}', '\n\n', t).strip()
        if about: return around(t, about)
        return t if len(t) <= limit else t[:limit] + f'\n... {len(t) - limit} more signs'
    def mark(words):  # shows a person where that stands: the page moves there, and the words are marked in yellow, over the borders of its parts. Its answer is what stands around them, '' when they do not stand there. Nothing in the page is changed
        r = raw('(' + MARK + ')(' + json.dumps(str(words)) + ')')
        if not r: say(f'(not on this page: "{str(words)[:80]}")'); return ''
        was = None; end = now() + 1.6; where = lambda: raw('(q=>[Math.round(q.top),q.top>=0&&q.bottom<=innerHeight])(__pcM.getBoundingClientRect())')
        while (at := where()) != was or not at[1]:  # until it has come to rest where it can be seen. A page that is slow, or that does not glide at all, goes there at once
            if now() > end: raw('__pcM.startContainer.parentElement.scrollIntoView({block:"center",behavior:"instant"})'); break
            was = at; b.pump(now() + .1)
        return re.sub(r'\s+', ' ', r).strip()
    def quiet(secs=3.0):  # until nothing is added to the page any more. For whoever does again, without thinking in between, what somebody else has done with pauses
        end = now() + secs
        try: wait_for_load(min(secs, 8)); raw('new Promise(r=>{let t=performance.now(),l=t;const o=new MutationObserver(()=>{l=performance.now()});o.observe(document,{subtree:true,childList:true,characterData:true});const f=()=>{const n=performance.now();if(n-l>280||n-t>' + str(int(max(end - now(), .3) * 1000)) + '){o.disconnect();r(1)}else setTimeout(f,40)};f()})', secs + 3)
        except Fail: pass
    def wait_for(what, secs=10):
        end = now() + secs; q = json.dumps(what.lower())
        while True:
            try:
                if raw(f'((document.body||{{}}).innerText||"").toLowerCase().includes({q})||location.href.toLowerCase().includes({q})||document.title.toLowerCase().includes({q})'): return True
            except Fail: pass
            if now() > end: raise Fail(f'"{what}" did not come up within {secs:g} s. The page is {page_info()["title"][:80]!r}')
            b.pump(now() + .06)
    return {k: v for k, v in locals().items() if callable(v) and k not in ('say', 'ask_first', 'raw', 'page', 'shut_advert', 'tid', 'look_for', 'after', 'bare', 'in_folder', 'places', 'slept')} | {'json': json, 're': re, 'time': type('Time', (), {'__getattr__': lambda s, n: getattr(time, n), 'sleep': staticmethod(slept)})(), 'Fail': Fail}

def run(code, b, say=print, ask_first=None, popups=None, pictures='.', carry=None, folder='.'):
    b.numbers, b.slept = {}, {}; b.notes.clear(); b.fresh.clear(); b.tab in b.sessions and b.attach(b.tab)
    try: r = play(code, helpers(b, say, ask_first, popups, pictures, folder), carry); [say(n) for n in b.notes]; return r
    finally:
        try: b.rest()
        except OSError: pass
def play(code, names, carry=None):  # a program with these words. Its exit code; a mistake is told with its line. CARRY(code, names) runs it with what earlier programs have defined
    if carry: return carry(code, names)
    try: exec(compile(code, 'your program', 'exec'), {'__name__': '__main__', **names}); return 0
    except SyntaxError as e: print(f'line {e.lineno}: {e.msg}: {(e.text or "").strip()}', file=sys.stderr); return 1
    except SystemExit as e:
        if isinstance(e.code, str): print(e.code, file=sys.stderr); return 1
        return e.code or 0
    except Exception as e:
        import traceback
        l = [f.lineno for f in traceback.extract_tb(e.__traceback__) if f.filename == 'your program']; src = code.splitlines(); print(f'line {l[-1] if l else "?"}' + (f' ({src[l[-1] - 1].strip()[:100]})' if l and l[-1] <= len(src) else '') + f': {"" if isinstance(e, Fail) else type(e).__name__ + ": "}{e}', file=sys.stderr); return 1
