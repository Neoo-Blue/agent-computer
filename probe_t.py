# the mends of the last round, and what is still to be measured
from probe_base import *
import re
JT = pathlib.Path('/tmp/pcjobs'); OUT = JT / 'out'; OUT.mkdir(parents=True, exist_ok=True); Image.new('RGB', (640, 400), (200, 60, 40)).save(JT / 'photo.png')
def timed(*a, text=None, secs=90, n=900):
    t = time.time()
    try: r = pc(*a, text=text, secs=secs)
    except subprocess.TimeoutExpired as e: r = 'NO ANSWER ' + str((e.stdout or b'')[-1500:])
    print('>', ' '.join(a) if not text else text.strip().replace('\n', ' / '), f'({time.time() - t:.1f} s)', r[:n].replace('\n', '\n    '), flush=True); return r
def sh(c): return subprocess.run(c, shell=True, capture_output=True, text=True).stdout.strip()
def shown(app): return [(s.h, s.kind, s.title, s.box) for s in S.stack() if s.app == app]
def question():
    import http.server; http.server.ThreadingHTTPServer(('127.0.0.1', 0), http.server.BaseHTTPRequestHandler); h = wait(lambda: next((s.h for s in S.stack() if s.app == 'usernotificationcenter'), 0), 8); print('asks:', h)
    if h: timed('click', 'usernotificationcenter', "Don't Allow"); time.sleep(.5); print('still there:', shown('usernotificationcenter'))
def line(n): b = n['bounds']; return f"{n['role']} {(n['name'] or '')[:40]!r}" + (f" = {str(n['value'])[:20]!r}" if n['value'] else '') + f" {','.join(n['states'])} ({b['x']},{b['y']} {b['width']}x{b['height']}) {n['aid'] or ''} {'/'.join(n['available_actions'][:4])}"
def bar(h): return [n for n in E.tree(h) if n['bounds']['y'] < S.win(h).y + 70 and n['role'] in ('button', 'textfield', 'searchfield', 'menubutton', 'combobox')]
def outline(h):
    def down(e, deep=0):
        if S.get(e, 'AXRole') in ('AXOutline', 'AXTable'): return e
        return next((x for k in (S.get(e, 'AXChildren') or []) if deep < 7 and (x := down(k, deep + 1))), None)
    return down(S.tops(h)[0])
def rows_of(o):
    try: r = S.get(o, 'AXRows') or []; return len(r), [(i, S.first_words(k), (S.box(k) or (0, 0))[1], S.get(k, 'AXSelected')) for i, k in enumerate(r[:14])] if len(r) < 15 else [(i, S.get(k, 'AXSelected')) for i, k in enumerate(r) if S.get(k, 'AXSelected')][:3]
    except Exception as x: return repr(x)[:90]
def follow(f, secs, every=.05):
    t = time.time(); last = None
    while time.time() - t < secs:
        now = f()
        if now != last: print(f'    {time.time() - t:.2f}', now, flush=True); last = now
        time.sleep(every)
def keep(seen, now, t0):  # only what is new, with its time
    if not seen or seen[-1][1] != now: seen.append((round(time.time() - t0, 2), now))
def quiet(h, still=.12, most=1.5):  # until its picture stays the same
    s = S.win(h); t = time.time(); was = None; since = t
    while time.time() - t < most:
        now = bytes(S.grab(s.x, s.y, s.w, s.t))
        if now != was: was, since = now, time.time()
        if time.time() - since > still: break
        time.sleep(.02)
    return time.time() - t
def young():  # a key for a new folder, soon after its window has come: is its name open to be written?
    pc('open', str(JT)); time.sleep(1)
    for i, d in enumerate((0, 0, .1, .2, .3, .5, .8, 'quiet', 0, .1, .2, .3, .5, .8, 'quiet')):
        f = JT / f'Young{i}'; f.mkdir(parents=True); (f / 'a.txt').write_text('a'); t = time.time(); S.start(str(f)); h = wait(lambda: of('finder', f'Young{i}'), 10); t1 = time.time() - t; gap = quiet(h) if d == 'quiet' else time.sleep(d) or d; H.press(h, 'cmd+shift+n'); t = time.time(); seen = []
        while time.time() - t < 2.2: g = E.focused(); keep(seen, (g and (g['role'], g['value']), sorted(os.listdir(f)), S.front() == h, S.focused()[1] == h), t); time.sleep(.02)
        print(f'window after {t1:.2f}, waited {gap:.2f} ({d}):', *seen, sep='\n      ', flush=True); H.press(h, 'escape'); time.sleep(.2); H.press(S.front(), 'cmd+w'); time.sleep(.4)
def made():  # the same through pc, in one go, with another folder open and without
    for i in range(8):
        f = JT / f'Made{i}'; f.mkdir(parents=True); (f / 'a.txt').write_text('a')
        if i in (4, 6): pc('open', str(JT / 'Young1')); time.sleep(1)
        t = time.time(); r = pc('do', text=f'open {f}\nkey finder cmd+shift+n\ntype finder Letters\nkey finder return'); t = time.time() - t; time.sleep(.5); ok = sorted(os.listdir(f)); g = E.focused()
        print(f'{i}: {t:.1f} s', 'RIGHT' if 'Letters' in ok else 'WRONG', ok, '' if 'Letters' in ok else (r[-500:].replace('\n', ' / '), g and line(g), shown('finder'), sorted(os.listdir(JT / 'Young1')), [x[0] for k, v in S.menus(of('finder')) if k == 'File' for x in v][:4]), flush=True)
        if 'Letters' not in ok: pic(f'made{i}')
        for _ in range(4):
            if 'no open window' in pc('close', 'finder', 'discard'): break
def folded():  # the field to search in of Activity Monitor: a button at first, in a narrow window. And is its list right after the window was closed and opened again?
    gone_ = lambda: sh('pkill -f "^sleep 98765"'); gone_(); subprocess.Popen(['sleep', '98765']); timed('open', 'Activity Monitor', n=60); time.sleep(1); h = of('activity monitor'); print([line(n) for n in bar(h) if clean(n['name']) == 'search']); pic('folded')
    b = next((n for n in bar(h) if clean(n['name']) == 'search' and n['role'] == 'button'), None)
    if b:
        print('in the bar of tools:', S.in_tools(b['ref_id'].element), 'pressed from outside:', E.act(b['ref_id'], 'press')); t = time.time(); seen = []
        while time.time() - t < 1.5: g = E.focused(); keep(seen, (g and line(g), [line(n) for n in bar(h) if clean(n['name']) == 'search']), t); time.sleep(.02)
        print(*seen, sep='\n      '); H.press(h, 'escape'); time.sleep(.5); print('after escape', [line(n) for n in bar(h) if clean(n['name']) == 'search'])
    for i in range(2):
        timed('close', 'activity monitor', 'discard', n=60); print(f'opened once more, {i + 1}'); subprocess.Popen(['sleep', '98765']) if sh('pgrep -f "^sleep 98765"') == '' else None
        r = timed('do', text='open "Activity Monitor"\ntype "activity monitor" sleep Search\nclick "activity monitor" sleep\nclick "activity monitor" "View > Quit Process"\nclick "activity monitor" "Force Quit"'); time.sleep(.5); print('  gone:', not sh('pgrep -f "^sleep 98765"')); pic(f'folded{i}')
    for _ in range(3): pc('close', 'activity monitor', 'discard')
    gone_()
clean = lambda s: re.sub(r'\W+', ' ', str(s or '').lower()).strip()
SURVEY = 'Automator|Books|Calendar|Chess|Clock|Contacts|Dictionary|Font Book|Freeform|Image Capture|Maps|Music|Notes|Passwords|Photo Booth|Photos|Podcasts|QuickTime Player|Reminders|Shortcuts|Stickies|Stocks|TV|Voice Memos|Weather|Audio MIDI Setup|ColorSync Utility|Console|Digital Color Meter|Grapher|System Information|Bluetooth File Exchange'.split('|')
def survey(most=230):  # programs that nobody has opened there before: from the start until all they can do is known
    begun = time.time(); got = []
    for app in SURVEY:
        if time.time() - begun > most: print('no time left for', app); break
        t = time.time()
        try: r = pc('study', app, secs=70)
        except subprocess.TimeoutExpired: r = 'NO ANSWER'
        t = time.time() - t; m = re.search(r'(\d+) commands in .*?, (\d+) with keys', r); w = [(s.kind, s.title[:40]) for s in S.stack() if s.pid in {p for p in S.everybody() if f'/{app}.app/' in S.file(p) or app == 'Voice Memos' and 'VoiceMemos' in S.file(p)}]
        got.append((app, t, m and int(m[1]), m and int(m[2]))); print(f'  {app}: {t:.1f} s, ' + (f'{m[1]} commands, {m[2]} with keys' if m else 'NOTHING LEARNED: ' + r[:300].replace('\n', ' / ')), w[:3], flush=True); m or pic('survey-' + app.replace(' ', '-')); sh(f'killall "{app}"'); time.sleep(.5)
    ok = sorted(t for _, t, n, _ in got if n); print(f'learned {len(ok)} of {len(got)}; the middle one {ok[len(ok) // 2]:.1f} s, the longest {ok[-1]:.1f} s; {sum(t < 30 for t in ok)} within 30 s')
if __name__ == '__main__':
    os.makedirs('pics', exist_ok=True)
    for n in sys.argv[1:]: step(globals()[n])
