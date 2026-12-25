# The web helpers on pages of our own, in an invisible Chrome that is started and stopped here. Nobody notices it
import os, pathlib, re, subprocess, sys, tempfile, threading, time, functools, http.server
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); sys.stdout.reconfigure(encoding='utf-8'); import pc_web as W
T = pathlib.Path(tempfile.mkdtemp(prefix='pcweb')); import atexit, shutil; atexit.register(shutil.rmtree, T, True); bad = []
P = {'form.html': '''<title>Form</title><h1>Order</h1><form onsubmit="event.preventDefault();o.textContent=[n.value,c.value,q.value,g.checked,m.value,d.value].join('|')"><label>Your name <input id=n></label><label>Colour <select id=c><option>red<option>blue</select></label><label for=q>Quantity</label><input id=q type=number value=1><label><input id=g type=checkbox> Gift wrap</label><textarea id=m placeholder="Message"></textarea><label>Day <input id=d type=date></label><label>Secret <input type=password></label><button>Continue</button></form><p id=o></p>''',
     'react.html': '''<title>R</title><label>City <input id=i></label><p id=o></p><script>const d=Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value');let known='';Object.defineProperty(i,'value',{get(){return d.get.call(i)},set(v){known=v;d.set.call(i,v)}});i.addEventListener('input',()=>{const v=d.get.call(i);if(v!==known){known=v;o.textContent='state '+v}})</script>''',
     'shadow.html': '''<title>S</title><x-box></x-box><iframe srcdoc="<button onclick=&quot;parent.document.title='frame pressed'&quot;>Inside frame</button>" width=300 height=80></iframe><script>customElements.define('x-box',class extends HTMLElement{connectedCallback(){this.attachShadow({mode:'open'}).innerHTML='<button>Deep button</button>';this.shadowRoot.querySelector('button').onclick=()=>document.title='shadow pressed'}})</script>''',
     'cover.html': '''<title>C</title><div style="position:fixed;top:0;left:0;right:0;height:120px;background:#ccc">header</div><div style="height:1500px"></div><button onclick="this.textContent='was pressed'">Far below</button><div style="height:1500px"></div>''',
     'late.html': '''<title>L</title><script>setTimeout(()=>{document.body.innerHTML+='<button onclick="location.href=\\'form.html\\'">Came late</button>'},700)</script><body>wait</body>''',
     'talk.html': '''<title>T</title><button onclick="alert('hello');o.textContent='after alert'">Say</button><button onclick="o.textContent='answer '+confirm('Delete it?')">Question</button><a href="form.html" target=_blank>Other tab</a><p id=o></p>''',
     'cookie.html': '''<title>K</title><h1>Shop</h1><div role=dialog style="position:fixed;bottom:0;background:#fff">We use cookies <button onclick="document.title='accepted'">Accept all</button><button onclick="document.title='rejected';this.parentElement.remove()">Reject all</button></div>''',
     'twins.html': '<title>W</title>' + ''.join(f'<div>Person {i} <button onclick="document.title=\'edit {i}\'">Edit</button></div>' for i in range(1, 4)), 'many.html': '<title>M</title>' + ''.join(f'<a href="#{i}">Link number {i}</a> ' for i in range(500)) + '<div contenteditable=true aria-label="Note">old</div><button disabled>Not now</button>'}
P['names.html'] = '<title>N</title><p id=o></p>' + ''.join(f"""<button onclick="o.textContent+=this.textContent">{n}</button> """ for n in ("Don't save", "Don't allow", 'Turn off microphone (ctrl + d)', 'Row 10', 'Page 12', '不发送', 'Send later', 'Uninstall', 'Buy all', 'Save changes')) + '<label>Search mail <input id=i></label>'
for f, h in P.items(): (T / f).write_text('<!doctype html><meta charset=utf-8>' + h, 'utf-8')
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(s, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=str(T))); threading.Thread(target=srv.serve_forever, daemon=True).start(); U = f'http://127.0.0.1:{srv.server_port}/'
exe = next(str(p) for r in ('PROGRAMFILES', 'PROGRAMFILES(X86)', 'LOCALAPPDATA') for q in ('Google/Chrome/Application/chrome.exe', 'Microsoft/Edge/Application/msedge.exe') if os.environ.get(r) and (p := pathlib.Path(os.environ[r]) / q).exists()) if os.name == 'nt' else shutil.which('google-chrome') or shutil.which('chromium') or '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
c = subprocess.Popen([exe, '--headless=new', '--remote-debugging-port=0', f'--user-data-dir={T / "profile"}', '--no-first-run', '--window-size=1200,800', *(['--password-store=basic', '--use-mock-keychain'] if os.name != 'nt' else []), 'about:blank'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); a = T / 'profile/DevToolsActivePort'; end = time.time() + 15
if os.name == 'nt':  # it ends with this test, however that one ends: nobody sees such a browser, and thirty processes of them were found
    import ctypes, struct; K = ctypes.WinDLL('kernel32'); K.CreateJobObjectW.restype = ctypes.c_void_p; JOB = K.CreateJobObjectW(None, None); how = ctypes.create_string_buffer(144); struct.pack_into('<I', how, 16, 0x2000); K.SetInformationJobObject(ctypes.c_void_p(JOB), 9, how, 144); K.AssignProcessToJobObject(ctypes.c_void_p(JOB), ctypes.c_void_p(int(c._handle)))
else: atexit.register(lambda: c.poll() is None and c.kill())
while not (a.exists() and len(a.read_text().split()) > 1) and time.time() < end: time.sleep(.05)
port, path = a.read_text().split()[:2]; POP = "(()=>{const b=[...document.querySelectorAll('[role=dialog] button')].find(b=>/reject/i.test(b.innerText));if(b){b.click();return b.innerText}return ''})()"
b = W.Browser(int(port), path, tabfile=T / 'tab'); said = []
def go(code, name, want):
    said.clear(); t = time.perf_counter(); old = sys.stderr; import io; sys.stderr = io.StringIO()
    try: r = W.run(code, b, say=lambda *x: said.append(' '.join(map(str, x))), popups=POP, pictures=str(T)); err = sys.stderr.getvalue()
    finally: sys.stderr = old
    out = '\n'.join(said) + err; ok = re.search(want, out, re.S) is not None; ok or bad.append(name); print(f"{'ok  ' if ok else 'BAD '} {name} ({1000 * (time.perf_counter() - t):.0f} ms)" + ('' if ok else f'\n     {out[:600]!r}'))
ask = []
def code(f, s): return f'new_tab("{U}{f}")\nwait_for_load()\n' + s
real = W.helpers
def with_print(b_, say, *a): return real(b_, say, *a) | {'print': say}
W.helpers = with_print
go('print(1)', 'nothing to do', '^1$'); go(code('form.html', 'print(js("document.title"), js("return 1+1"), js("Promise.resolve(7)"), page_info()["w"])'), 'open, js, page_info', r'^Form 2 7 1\d\d\d')
go('print(fill("Your name","Mia Chen \u738b")); print(fill("Colour","blue")); print(fill("Quantity",3)); print(fill("Gift wrap",True)); print(fill("Message","two\\nlines")); print(fill("Day","2027-01-15"))\nprint(click("Continue"))\nprint(js("o.textContent"))', 'a whole form', 'Mia Chen \u738b\\|blue\\|3\\|true\\|two\nlines\\|2027-01-15')
go('fill("Secret","x")', 'a password is left to the person', 'the person types that'); go('print(see("quantity"))', 'see with a word', r'field "Quantity" = 3'); go('click("Nowhere")', 'a name that is not there tells what is', r'nothing called .Nowhere.*Continue')
go(code('react.html', 'fill("City","Berlin")\nprint(js("o.textContent"))'), 'a field that a framework watches', 'state Berlin'); go(code('shadow.html', 'print(click("Deep button"), js("document.title"))\nprint(click("Inside frame"), js("document.title"))'), 'shadow root and frame', 'shadow pressed.*frame pressed')
go(code('cover.html', 'click("Far below")\nprint(js("document.querySelector(\'button\').textContent"))'), 'under a fixed header, far below', 'was pressed'); go(code('late.html', 'print(click("Came late"))\nprint(js("document.title"))'), 'comes late, leads elsewhere', 'form.html.*Form')
go(code('talk.html', 'click("Say")\nprint(js("o.textContent"))\nclick("Question")\nprint(js("o.textContent"))'), 'alert and question do not hang', 'after alert.*answer false.*answered with cancel'); go('print(click("Other tab"))\nprint(js("document.title"))', 'a link that opens a tab', 'a new tab: .*form.html.*Form')
go(code('cookie.html', 'print(js("document.title"))'), 'cookies are refused', 'rejected'); go(code('twins.html', 'print(click("Edit"))\nprint(see())\nclick(2)\nprint(js("document.title"))'), 'three of the same name', 'there are 3 like it.*edit 2'); go(code('many.html', 'print(len(see().splitlines()))\nprint(click("Link number 377"))\nprint(fill("Note","new text"))\nprint(js("location.hash"))\nprint(click("Not now", 0.2))'), '500 links, an editor, a button that is off', '6\\d.*377.*new text.*#377.*switched off')
go('type_text("x")\npress_key("ctrl+a")\nscroll(300,300,-200)\nprint(capture_screenshot()[-4:])\nprint(wait_for_element("a"), wait_for("Link number 3"), len(list_tabs()))', 'keys, wheel, picture, waiting', r'\.png.*True True \d'); go('x = (\n', 'a mistake in the program', 'line 1|line 2'); go('raise ValueError("no")', 'an error in the program', r'line 1 \(raise ValueError.*ValueError: no')
go(code('late.html', 'print(there("Came late"))\nwait(1)\nprint(there("Came late"), there("Nothing of that name"))'), 'is it there yet', r'False\s+True False')
def tries(*names): return code('names.html', ''.join(f'''try: print("PRESSED", click({n!r}, 1))\nexcept Fail as e: print("none")\n''' for n in names))
go(tries('Allow', 'Turn on microphone', 'Row 1', 'Page 2', '发送', 'Install', 'Buy'), 'never the opposite, never another number', r'^(none\s*){7}$'); go(tries('Save'), 'a longer name, not the refusal', 'PRESSED.*Save changes'); go(tries("Don\u2019t save"), 'but the refusal when it is asked for', "PRESSED.*Don't save")
go('print(fill("Search", "lamps"))', 'says which field it was', r'the field is called "Search mail".*lamps'); go('raise SystemExit("not signed in")', 'why a program gave up', 'not signed in')
go(code('talk.html', 'click("Other tab")\nprint(page_info()["title"])\nclose_tab()\nprint(page_info()["title"])'), 'back to the tab before it', 'Form\\s+T')
def say_(name, ok, more=''): ok or bad.append(name); print('ok  ' if ok else 'BAD ', name, '' if ok else more)
# what has piled up while an agent was thinking, sixteen thousand messages of a page with advertisements: read at once
import json, socket, struct
a_, c_ = socket.socketpair(); w_ = W.Wire.__new__(W.Wire); w_.s, w_.rest, w_.i = c_, bytearray(), 0; pile = bytearray()
for i in range(16000): d_ = json.dumps({'method': ('Network.requestWillBeSent', 'Network.responseReceived', 'Network.dataReceived', 'Network.loadingFinished')[i % 4], 'params': {'requestId': str(i // 4), 'type': 'Fetch', 'request': 'x' * 1100}, 'sessionId': 'S'}, separators=(',', ':')).encode(); pile += struct.pack('>BBH', 129, 126, len(d_)) + d_
d_ = b'{"id":7,"result":{}}'; pile += struct.pack('>BB', 129, len(d_)) + d_; threading.Thread(target=lambda: a_.sendall(pile), daemon=True).start(); q_ = W.Browser.__new__(W.Browser); q_.w, q_.got, q_.sessions, q_.open, q_.tab = w_, {}, {}, {}, None; t_ = time.perf_counter()
while 7 not in q_.got and time.perf_counter() - t_ < 9: q_.pump(W.now() + 1)
t_ = time.perf_counter() - t_; say_(f'sixteen thousand messages that have piled up are read at once ({t_:.2f} s)', t_ < 1 and q_.open['S'] == {}); a_.close(); c_.close()
# two agents at the same time: each has a page of its own. A name without a folder means the folder of the agent, and a program ends when nobody waits for it any more
first = b; b = W.Browser(int(port), path); b.attach(b.make()); go(code('react.html', 'fill("City","Rome")\nprint(js("o.textContent"), page_info()["title"])'), 'another agent works in a page of its own', 'state Rome R'); second, b = b, first; go('print(page_info()["title"])', 'and the first one finds its page as it left it', '^T$')
(T / 'agent').mkdir(); (T / 'agent' / 'note.txt').write_text('hers'); W.run('open("out.txt", "w").write(open("note.txt").read()); capture_screenshot("page.png")', b, pictures=str(T), folder=str(T / 'agent')); say_('files go into the folder of the agent', (T / 'agent' / 'out.txt').exists() and (T / 'agent' / 'page.png').exists() and not pathlib.Path('out.txt').exists(), repr(([p.name for p in (T / 'agent').iterdir()], pathlib.Path('out.txt').exists())))
def nobody(): raise SystemExit(130)
threading.Timer(.4, lambda: W.STOP.__setitem__(0, nobody)).start(); t = time.time(); r = W.run('while True: js("1"); wait(.05)', b, pictures=str(T)); W.STOP[0] = lambda: None; say_('it stops when nobody waits for it any more', r == 130 and time.time() - t < 2, f'{r}, {time.time() - t:.1f} s')
threading.Timer(.4, lambda: W.STOP.__setitem__(0, nobody)).start(); t = time.time(); r = W.run('time.sleep(20); js("document.title=1")', b, pictures=str(T)); W.STOP[0] = lambda: None; say_('also in the middle of a sleep, and nothing more is sent', r == 130 and time.time() - t < 2, f'{r}, {time.time() - t:.1f} s')
go(code('form.html', 'print(js("document.title"))'), 'a page', 'Form'); t = time.time(); b.post('Page.crash', b.here()); go('wait_for_load()\nprint(js("document.title"))', 'a page that has broken down is there again by itself', '^Form$'); say_('and that is noticed at once', time.time() - t < 8, f'{time.time() - t:.1f} s')
many_ = [b.make() for _ in range(15)]; n_ = b.tidy(set(many_[:9])); say_('old pages are closed when there are many, but not those that somebody still needs', n_ <= 9 and len(b.tabs()) >= 12 and all(x in {q['targetId'] for q in b.tabs()} for x in many_[9:]), f'{n_}, {len(b.tabs())}')
second.shut_ = second.w.shut(); W.ALL.discard(second)
for q in b.tabs()[1:]: b.going.add(q['targetId']); b.call('Target.closeTarget', targetId=q['targetId'])
b.sessions.clear(); b.tab = None; b.here(); W.run('close_tab()', b, pictures=str(T)); say_('the last page is closed: another one stays, and with it the browser', len(b.tabs()) == 1)
say_('words are looked for as they stand', [('$500' in W.around('It costs $500 today', q)) for q in ('$500', 'costs (about|\\$)', 'price|\\$\\d+')] == [True, True, True] and W.around('a price here. ' + 'x ' * 400 + 'costing there', 'price|cost(s|ing)?', 20).count('- ') == 2 and 'more places' in W.around(' '.join(f'lamp {i} ' + 'x ' * 400 for i in range(25)), 'lamp'), repr(W.around('It costs $500 today', '$500')))
print('can:', W.can('new_tab("x"); js("1")'), W.can('solve_captcha()')); W.can('js("1")') and not W.can('solve_captcha()') or bad.append('can'); t = time.perf_counter(); [b.do('Runtime.evaluate', expression='1') for _ in range(50)]; print(f'one question to the page: {20 * (time.perf_counter() - t):.2f} ms')
try: b.call('Browser.close', secs=2)
except (W.Fail, OSError): pass
try: c.wait(8)
except subprocess.TimeoutExpired: pass
srv.shutdown(); print('\nFAILED: ' + ', '.join(bad) if bad else '\nall passed'); sys.exit(bool(bad))
