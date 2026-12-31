# Drives real programs on a real desktop through the installed pc command, and checks what truly happened (files, not messages).
import json, os, pathlib, subprocess, sys, tempfile, time
if not os.environ.get('CI') and 'anyway' not in sys.argv: sys.exit('This is for a computer that is nobody\'s. It writes into Notepad and the browser on the screen, and deletes what the installed pc has learned about Notepad. With the word "anyway" it does so all the same. On your own computer: test/basics.py')
sys.stdout.reconfigure(encoding='utf-8'); os.environ['PC_TIME'] = '1'; HOME = pathlib.Path.home(); BIN = HOME / '.pc' / 'bin'; PC = os.environ.get('PC') or str(BIN / ('pc.exe' if sys.platform == 'win32' else 'pc')); T = pathlib.Path(tempfile.mkdtemp()); bad = []; NOTE = 'notepad' if sys.platform == 'win32' else 'text editor'
def pc(*a, stdin=None, secs=40):
    s = time.time(); r = subprocess.run([PC, *a], input=stdin, capture_output=True, encoding='utf-8', errors='replace', timeout=secs); t = time.time() - s
    print(f"  $ pc {' '.join(a)[:100]}  [{t:.2f} s, exit {r.returncode}]\n    " + (r.stdout + r.stderr).strip().replace('\n', '\n    ')[:1500], flush=True); return r, t
def check(name, ok): print(('PASS ' if ok else 'FAIL ') + name, flush=True); bad.append(name) if not ok else None
def part(f):
    print(f'\n== {f.__name__}', flush=True)
    try: f()
    except Exception as e: check(f'{f.__name__} ({e!r})', False)
def notepad():
    pc('open', 'notepad'); pc('see', 'notepad'); one, two = T / 'one.txt', T / 'two.txt'
    pc('type', 'notepad', 'milk and 鸡蛋'); r, _ = pc('type', 'notepad', 'gone', 'Text Editor'); check('a full page is not replaced', 'already holds text' in r.stderr); r, _ = pc('see', 'notepad', 'milk'); check('and is still there', 'milk' in r.stdout); pc('key', 'notepad', 'ctrl+shift+s'); time.sleep(1.5); pc('see'); pc('see', 'notepad', 'name'); pc('see', 'notepad', 'Save'); pc('key', 'notepad', 'escape')
    r, t1 = pc('do', stdin=f'key notepad ctrl+shift+s\nwait notepad "Save as"\ntype notepad "{one}"\nkey notepad return\nwait notepad one\n'); time.sleep(1)
    check('Notepad: typed and saved under a name', one.exists() and 'milk' in one.read_bytes().decode('utf-8', 'replace')); print('   file:', one.read_bytes()[:60] if one.exists() else None)
    r, _ = pc('save', 'notepad', 'save-as', 'save under a new name', f'path={one}', 'title=one'); check('sequence kept', r.returncode == 0); pc('know', 'notepad')
    slow = T / 'slow.txt'; pc('do', stdin=f'key notepad ctrl+shift+s\ntype notepad "{slow}" "File name:"\nclick notepad Save\nwait notepad slow\n'); check('the slower way, by field and button', slow.exists())
    pc('type', 'notepad', ' and bread'); pc('see', 'notepad', 'milk'); r, t2 = pc('run', 'notepad', 'save-as', f'path={two}', 'title=two'); time.sleep(1)
    pc('see'); pc('see', 'notepad', 'name'); pc('see', 'notepad', 'two'); print('   folder:', [f.name for f in T.iterdir()]); check('sequence repeated with another file', two.exists() and 'bread' in two.read_bytes().decode('utf-8', 'replace')); pc('learn', 'notepad'); pc('shot', 'notepad')
def blind():
    log = T / 'blind.log'; py = sys.executable; subprocess.Popen([py, str(pathlib.Path(__file__).with_name('blind.py')), str(log)]); time.sleep(4); read = lambda: log.read_text('utf-8') if log.exists() else ''
    pc('see', 'Blind App'); pc('click', 'Blind App', 'CONTINUE'); time.sleep(.5); check('pressed a drawn button by its word', 'clicked CONTINUE' in read())
    pc('type', 'Blind App', 'hello'); time.sleep(.5); check('typed into a program with no fields', 'typed hello' in read())
    r, _ = pc('click', 'Blind App', '308,203'); check('at a place where SEND stands nothing is pressed: that is told first, without a window', r.returncode == 1 and '"SEND"' in r.stderr and 'clicked SEND' not in read())
    os.environ.get('CI') and windows(log, read)  # only on a computer that is nobody's: whether windows ask, and YOLO, is for the person to say
    n = read().count('clicked SEND'); r, _ = pc('click', 'Blind App', 'SEND'); time.sleep(.5); check('called by its name it is pressed at once, and no window asks', r.returncode == 0 and read().count('clicked SEND') == n + 1)
def windows(log, read):  # after "pc ask on"
    pc('ask', 'on'); p = subprocess.Popen([PC, 'click', 'Blind App', 'SEND'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding='utf-8', errors='replace'); time.sleep(12)
    ad = str(BIN / 'agent-desktop'); w = [x for x in json.loads(subprocess.run([ad, 'list-windows'], capture_output=True, encoding='utf-8').stdout)['data'] if x['title'] == 'pc asks']
    check('SEND asks the person first', bool(w) and 'clicked SEND' not in read()); r, _ = pc('see'); check('the question window is hidden from agents', 'pc asks' not in r.stdout)
    u = __import__('ctypes').windll.user32; u.PostMessageW(u.FindWindowW(None, 'pc asks'), 0x10, 0, 0)  # the person closes the question without an answer
    print('   ', p.communicate(timeout=130)[0][:400]); check('no answer means no', p.returncode == 1 and 'clicked SEND' not in read())
    p = subprocess.Popen([PC, 'click', 'Blind App', '308,203'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding='utf-8', errors='replace'); time.sleep(10)
    w = [x for x in json.loads(subprocess.run([ad, 'list-windows'], capture_output=True, encoding='utf-8').stdout)['data'] if x['title'] == 'pc asks']; check('pressing that spot asks too', bool(w) and 'clicked SEND' not in read())
    subprocess.run(['taskkill', '/PID', str(p.pid), '/T', '/F'], capture_output=True); time.sleep(1)
    (HOME / '.pc' / 'yolo').touch()
    try: pc('click', 'Blind App', 'SEND'); time.sleep(.5); check('YOLO does not ask', 'clicked SEND' in read())
    finally: pc('yolo', 'off'); (HOME / '.pc' / 'ask').unlink(missing_ok=True)
def web():
    code = 'new_tab("https://example.com")\nwait_for_load()\nprint(js("document.title"), "|", js("navigator.platform"), "|", js("navigator.userAgentData.platform"))\n'
    r, _ = pc('web', stdin=code); check('browser: opened a page and read it', 'Example Domain' in r.stdout); pc('web-as', 'mac'); r, _ = pc('web', stdin=code); check('websites are told Mac', 'macOS' in r.stdout); pc('web-as', 'real')
def popup():
    pc('open', NOTE); pc('see', NOTE); log = T / 'popup.log'; read = lambda: log.read_text('utf-8') if log.exists() else ''
    show = lambda *a: (subprocess.Popen(['/usr/bin/python3' if sys.platform == 'linux' else sys.executable, str(pathlib.Path(__file__).with_name('popup.py')), str(log), *a]), time.sleep(2.5))
    show('Software Update', 'A new version is available.', 'Install now', 'Remind me later'); r, t = pc('type', NOTE, 'still writing'); time.sleep(.5)
    check(f'an update popup is refused by itself ({t:.1f} s with the step)', read().strip() == 'Remind me later'); r, _ = pc('see', NOTE, 'still'); check('and the step went through', 'still writing' in r.stdout)
    show('Notes', 'Save changes before closing?', 'Save', "Don't save", 'Cancel'); pc('type', NOTE, ' more'); time.sleep(.5); check('a question about saving is left alone', read().strip() == 'Remind me later')
    show('Software Update', 'You have unsaved work.', 'Restart now', 'Close'); pc('type', NOTE, ' again'); time.sleep(.5); check('an update window that speaks of unsaved work is left alone', read().strip() == 'Remind me later'); show('Music', 'Log in to listen.', 'Log in', 'Cancel'); pc('type', NOTE, ' x'); time.sleep(.5); check("another program's own window is left alone", read().strip() == 'Remind me later'); r, _ = pc('popups'); check('only the first was closed', r.stdout.count('pressed') == 1)
    page = "data:text/html,<title>shop</title><div style='position:fixed;bottom:0'>We use cookies <button onclick=document.title='accepted'>Accept all</button><button onclick=document.title='rejected'>Reject all</button></div>"
    r, _ = pc('web', stdin=f'new_tab({page!r})\nwait_for_load()\nprint("TITLE", js("document.title"))\n'); check('cookies are refused on a page', 'rejected' in r.stdout)
def shelf():  # learned on one computer, there on the next. On a shelf for tests, not the public one
    pc('library', 'https://pc.cooli.ai/test'); pc('library', 'on'); pc('open', 'notepad'); k = HOME / '.pc' / 'know' / 'notepad.json'; one, two = T / 'three.txt', T / 'four.txt'; pc('type', 'notepad', 'from the library')
    pc('do', stdin=f'key notepad ctrl+shift+s\nwait notepad "Save as"\ntype notepad "{one}"\nkey notepad return\nwait notepad three\n'); r, _ = pc('save', 'notepad', 'save-as', 'save under a new name', f'path={one}', 'title=three'); check('shared', 'shared with everyone' in r.stdout)
    for _ in range(8):  # what was learned is written down after the answer has been given: it has to be gone for good
        k.unlink(missing_ok=True); time.sleep(1)
        if not k.exists(): break
    r, _ = pc('open', 'notepad'); check('a computer that never learned it is told when it opens the program', 'pc run notepad save-as' in r.stdout)
    r, _ = pc('run', 'notepad', 'save-as', f'path={two}', 'title=four'); time.sleep(1); check('and does it at once', two.exists()); r, _ = pc('know', 'notepad'); check('the library knows that it worked', 'worked for 0' not in r.stdout and 'worked for' in r.stdout); (HOME / '.pc' / 'library-url').unlink(); pc('library', 'read')
def website():  # a website is learned the same way, with the same words
    pc('library', 'read'); pc('web', stdin='new_tab("https://example.com")\nwait_for_load()\n'); time.sleep(1); pc('see', 'chrome', 'xample'); pc('see', 'chrome', 'link'); r, _ = pc('do', stdin='click chrome "Learn more"\nwait chrome "Example Domains"\n'); check('a link pressed by its name', r.returncode == 0)
    pc('web', stdin='new_tab("https://example.com")\nwait_for_load()\n'); time.sleep(1); r, _ = pc('save', 'chrome', 'more', 'open the page with more about it', '1'); r, _ = pc('know', 'example.com'); check('kept under the name of the website', 'pc run example.com more' in r.stdout); r, _ = pc('run', 'chrome', 'more'); check('and repeated', r.returncode == 0)
pc('library', 'read'); pc('check', secs=60); names = [x for x in sys.argv[1:] if x != 'anyway'] or ['notepad', 'blind', 'web', 'website', 'popup', 'shelf']
for n in names: part(globals()[n])
print('\nFAILED: ' + ', '.join(bad) if bad else '\nall passed'); sys.exit(bool(bad))
