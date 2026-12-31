"""Programs that hold several documents in one window, as they do on Windows 11: Notepad, the File Explorer, the Terminal. And kinds of files that Windows knows no program for.
Only for a computer that nobody uses (GitHub): Notepad brings back whatever lay in it the last time, and here that is written into, shut and thrown away."""
import importlib.util, os, pathlib, re, shutil, subprocess, sys, tempfile, time; sys.stdout.reconfigure(encoding='utf-8', errors='replace')
if sys.platform != 'win32' or not os.environ.get('CI') and '--here' not in sys.argv: sys.exit(print('left out: this is for a computer that nobody uses'))
PC = os.environ.get('PC') or str(pathlib.Path.home() / '.pc/bin/pc.exe'); ROOT = pathlib.Path(__file__).resolve().parents[1]; PICS = os.environ.get('PC_PICS'); bad = []; sys.path.insert(0, str(ROOT)); sys.argv = sys.argv[:1]
s = importlib.util.spec_from_file_location('pc', str(ROOT / 'pc.py')); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); E, H = m.E, m.H  # only for looking, and for what the person does here
T = pathlib.Path(tempfile.mkdtemp()).resolve() / 'tabs here'; (T / 'other').mkdir(parents=True)
def pc(*a, text=None):
    t = time.time(); r = subprocess.run([PC, *map(str, a)], input=text, capture_output=True, encoding='utf-8', errors='replace', timeout=90); out = (r.stdout + r.stderr).strip(); print(f'  $ pc {" ".join(map(str, a))}  [{time.time() - t:.2f} s, exit {r.returncode}] ' + out[:300].replace('\n', ' / '), flush=True); return out
def check(name, ok, more=''):
    print('ok  ' if ok else 'BAD ', name, '' if ok else str(more)[-900:], flush=True)
    if not ok:
        bad.append(name); shot = PICS and re.search(r'[A-Z]:\\[^\n]+\.(?:jpg|png)', pc('shot'))  # how the screen looked
        if shot: os.makedirs(PICS, exist_ok=True); shutil.copy(shot[0], pathlib.Path(PICS) / f'{len(bad):02}{pathlib.Path(shot[0]).suffix}')
def until(f, secs=4):
    end = time.time() + secs
    while not (r := f()) and time.time() < end: time.sleep(.1)
    return r
def wins(app='notepad'): return [w for w in m.windows() if m.short(w) == app]
def tabs(app='notepad'): return [[m.of_tab(n) + (' <-' if 'selected' in n['states'] else '') for n in m.tabs_in(w)] for w in wins(app)]
def text(): return next((c.get('value') or '' for w in wins()[:1] for c in m.tree(w) if str(c.get('cls')).startswith('RichEdit')), None)
def away(): [H.U.PostMessageW(w['hwnd'], 16, 0, 0) for w in wins()]; until(lambda: not wins()); time.sleep(.5)  # as a person shuts it: all that lies in it comes back
def theirs(f): os.startfile(str(f)); until(lambda: f.name in str(tabs()), 15); time.sleep(.8)  # the person opens it, and not pc
for x in ('a.txt', 'second one.txt', 'other/a.txt', 'third.txt', 'x.toml', 'notes', 'theirs.txt'): (T / x).write_text(f'this is {x}', 'utf-8')
(T / 'data.qqq').write_bytes(bytes(range(256)) * 8)

print('== nothing lies in it yet', flush=True); r = pc('open', 'notepad'); until(wins, 60); time.sleep(1)  # the very first time it takes up to half a minute there
if not tabs()[0]: pc('close', 'notepad', 'discard'); sys.exit(print('left out: the Notepad of this Windows holds one document in each window'))
check('an empty Notepad is taken as it is', tabs() == [['Untitled <-']] and 'last time' not in r, tabs()); pc('type', 'notepad', 'hello'); r = pc('close', 'notepad'); check('what is not saved is asked about', 'is not saved' in r and len(wins()) == 1, r); check('.. and that question is gone again', not m.keeps_not(wins()[0]) and tabs() == [['hello <-']], tabs())
r = pc('close', 'notepad', 'discard'); check('it is thrown away when that is said', r.startswith('ok') and not wins(), (r, tabs())); pc('open', 'notepad'); check('.. and does not come back', tabs() == [['Untitled <-']] and not text(), (tabs(), text())); r = pc('close', 'notepad'); check('an empty one is just closed', r.startswith('ok') and not wins(), r)

print('== the person has left something in it', flush=True); theirs(T / 'theirs.txt'); theirs(T / 'a.txt'); w = wins()[0]; E.act(next(c for c in m.tree(w) if c.get('aid') == 'AddButton')['ref_id'], 'press'); time.sleep(.6); H.front(w['hwnd']); [H.press(w['hwnd'], c) for c in 'abc']; time.sleep(.6); print('   they have', tabs()); away()
r = pc('open', 'notepad'); now = tabs(); check('whoever opens it gets an empty page, and hears what has come back', bool(now) and now[0][-1] == 'Untitled <-' and not text() and 'brought back' in r and 'theirs.txt' in r, (r, now)); check('.. and nothing of theirs is lost', bool(now) and now[0][:-1] == ['theirs.txt', 'a.txt', 'abc'], now)
pc('type', 'notepad', 'a list of mine'); r = pc('see', 'theirs.txt'); check('one that lies behind goes by its name', 'this is theirs.txt' in r, r); r = pc('close', 'theirs.txt'); check('what is theirs is not closed', 'was open before' in r and len(tabs()[0]) == 4, (r, tabs())); r = pc('close', 'abc', 'discard'); check('.. and not thrown away', 'was open before' in r and len(tabs()[0]) == 4, (r, tabs()))
r = pc('close', 'notepad'); check('mine is asked about, though another one is in front', 'a list of mine' in r and 'is not saved' in r, r); r = pc('close', 'notepad', 'discard'); check('.. thrown away, and the window goes with it', r.startswith('ok') and not wins(), (r, tabs())); pc('open', 'notepad'); check('theirs is there again, mine is not', bool(tabs()) and [x.replace(' <-', '') for x in tabs()[0]] == ['theirs.txt', 'a.txt', 'abc', 'Untitled'], tabs()); pc('close', 'notepad')
r = pc('do', text=f'open notepad\ntype notepad "milk, bread"\nsave notepad "{T / "list.txt"}"\nclose notepad'); check('the usual job: in the file stands what was typed, and nothing else', until((T / 'list.txt').exists) and (T / 'list.txt').read_text('utf-8-sig').strip() == 'milk, bread', r)
wrong = []
for i in range(4):  # with four others that come back at the same moment
    f = T / f'pets{i}.txt'; f.write_text('cat one, cat two, category, a cat', 'utf-8'); r = pc('do', text=f'open "{f}"\nkey notepad ctrl+h\ntype notepad "cat" "Find"\ntype notepad "dog" "Replace"\nclick notepad "Replace all"\nkey notepad escape\nkey notepad ctrl+s'); until(lambda: f.read_text('utf-8-sig').startswith('dog one')) and f.read_text('utf-8-sig') == 'dog one, dog two, dogegory, a dog' or wrong.append(r); pc('close', f.name, 'discard'); away()
check('a shortcut right after a file was opened gets there', not wrong, wrong)

print('== their window is open', flush=True); theirs(T / 'third.txt'); m.store(m.FIRST, {'at': time.time(), 'ids': {f'w-{x}': 0 for x in E._handles()}}); m.written_down(); pc('sleep'); print('   they have', tabs())
pc('open', T / 'second one.txt'); pc('type', 'second one.txt', 'MORE '); r = pc('close', 'third.txt'); check('their tab in their window stays', 'was open before' in r, r); r = pc('close', 'second one.txt'); check('mine is asked about there as well', 'is not saved' in r, r); r = pc('close', 'second one.txt', 'discard'); check('.. and goes alone', r.startswith('ok') and len(wins()) == 1 and 'second one.txt' not in str(tabs()), (r, tabs())); check('.. and the file is as it was', (T / 'second one.txt').read_text() == 'this is second one.txt')
pc('open', T / 'second one.txt'); r = pc('close', 'notepad'); check('pc close notepad: only what was opened from here', r.startswith('ok: only') and len(wins()) == 1 and 'second one.txt' not in str(tabs()), (r, tabs())); r = pc('close', 'notepad'); check('.. and then nothing more', 'was open before' in r, r)
pc('open', T / 'other/a.txt'); E.act(next(n['ref_id'] for n in m.tabs_in(wins()[0]) if m.of_tab(n) == 'third.txt'), 'select'); time.sleep(.5); r = pc('see', 'a.txt'); check('two of one name are told apart', '#2' in r, r); away()

print('== a question over the text, in a window that is slow to tell what is in it', flush=True); pc('open', 'notepad'); w = wins()[0]; H.front(w['hwnd']); H.press(w['hwnd'], 'x'); time.sleep(.6); told = m.slow_to_tell; m.slow_to_tell = lambda *a: None; m.SLUGS.add(w['hwnd']); w = wins()[0]; m.tree(w); H.press(w['hwnd'], 'ctrl+w'); t = time.time()
no = until(lambda: m.keeps_not(next(v for v in m.windows() if v['id'] == w['id']))); check('it is seen, and not taken for a new text', bool(no), f'not within {time.time() - t:.1f} s'); no and E.act(no['ref_id'], 'press'); m.slow_to_tell = told; m.SLUGS.clear(); time.sleep(.6); away()

print('== kinds of files that Windows has no program for', flush=True)
for x in ('x.toml', 'notes'): r = pc('open', T / x); check(f'a plain text goes to Notepad: {x}', 'plain text' in r and x in str(tabs()), r)
r = pc('open', T / 'data.qqq'); check('for anything else the program has to be named', 'no program for .qqq files' in r and not wins('openwith'), r); r = pc('open', 'notepad', T / 'data.qqq'); check('.. and then it is opened with that', 'data.qqq' in str(tabs()), r); away()

print('== the File Explorer', flush=True); pc('open', T); w = wins('explorer')[0]; pc('key', w['id'], 'ctrl+t'); until(lambda: len((tabs('explorer') or [[]])[0]) == 2); time.sleep(.8); r = pc('see', 'tabs here', 'theirs'); check('a folder that lies behind goes by its name', 'theirs' in r and wins('explorer')[0]['title'].startswith('tabs here'), (r, tabs('explorer')))
r = pc('close', 'Home'); check('one folder is closed alone', r.startswith('ok') and tabs('explorer') == [['tabs here <-']], (r, tabs('explorer'))); r = pc('close', 'tabs here'); check('.. and the last one with its window', r.startswith('ok') and not wins('explorer'), r)

was = {w['id'] for w in wins('windowsterminal')}; here = lambda: [w['id'] for w in wins('windowsterminal') if w['id'] not in was and not re.search('wsl|HostedCompute', w['title'])]  # GitHub's computers have some of their own, and one of them comes and goes
print('== the Terminal', flush=True); r = pc('open', 'wt'); check('it is found by the name everybody uses', 'windowsterminal' in r, r); until(here); time.sleep(2); one = here(); pc('key', *one[:1], 'ctrl+shift+t'); time.sleep(3); r = pc('open', 'wt'); two = until(lambda: len(v := here()) > 1 and v) or here(); check('a second one while the first is open', 'windowsterminal' in r and len(one) == 1 and len(two) == 2, (r, one, two))
pc('close', 'wt'); check('the second one is closed, and the first one stays', until(lambda: here() == one), (here(), one)); r = pc('close', *one[:1]); check('closed with all its tabs', r.startswith('ok') and until(lambda: not here()), (r, tabs('windowsterminal')))
print(f'{len(bad)} wrong: {"; ".join(bad)}' if bad else 'all right'); sys.exit(bool(bad))
