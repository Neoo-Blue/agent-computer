# why is an entry of a menu off though a row is chosen, and when does the Finder sort its list?
from probe_t import *
import threading
AM = 'activity monitor'; ENDED = 'pkill -f "^sleep 98765"'
def light(h): f = S.got(S.app(S.pid(h)), 'AXFocusedUIElement'); return f and (S.got(f, 'AXRole'), S.got(f, 'AXValue') if S.got(f, 'AXRole') == 'AXTextField' else None)
def able(h): return bool(E.entry(h, ['View', 'Quit Process']))
def state(h, o): r = (S.got(o, 'AXRows') or []) if o else []; return light(h), len(r), [S.first_words(x) for x in r[:2]], S.chosen_in(o) if o else None, 'on' if able(h) else 'off'
def trace():  # the job, step by step, as the exam does it
    pc('study', 'Activity Monitor')
    for i in range(5):
        if i in (1, 3): sh('killall "Activity Monitor"'); time.sleep(1)
        else: pc('close', AM, 'discard')
        sh(ENDED); subprocess.Popen(['sleep', '98765']); stop = threading.Event(); seen = []; t0 = time.time()
        def look():
            o = None; h0 = 0
            while not stop.is_set():
                try:
                    h = of(AM)
                    if h:
                        if h != h0 or o is None: h0 = h; o = outline(h)
                        keep(seen, state(h, o), t0)
                except Exception as x: keep(seen, type(x).__name__, t0)
                time.sleep(.03)
        th = threading.Thread(target=look); i < 4 and th.start()
        r = pc('do', text='open "Activity Monitor"\ntype "activity monitor" sleep Search\nclick "activity monitor" sleep\nclick "activity monitor" "View > Quit Process"\nclick "activity monitor" "Force Quit"', secs=60); t = time.time() - t0
        end = time.time() + 1.5
        while time.time() < end and sh('pgrep -f "^sleep 98765"'): time.sleep(.1)
        ok = not sh('pgrep -f "^sleep 98765"'); ok or pic(f'trace{i}'); stop.set(); print(f'trace {i} ({"started anew" if i in (1, 3) else "was running"}): {t:.1f} s', 'RIGHT' if ok else 'WRONG', r[-900:].replace('\n', '\n    '), *seen, sep='\n      ', flush=True)
    pc('close', AM, 'discard')
def menus_():  # the menu opened so long after a row was chosen: is the entry on?
    sh(ENDED); pc('open', 'Activity Monitor'); time.sleep(7); h = of(AM); o = outline(h)
    for wait_ in (0, .03, .06, .1, .2, .4, .8, 0, .06, .2):
        rows_ = [r for r in (S.got(o, 'AXRows') or [])[:12] if S.box(r)]; r = rows_[len(rows_) // 2]; S.put(o, 'AXSelectedRows', []); time.sleep(.6); x, y, c, d = S.box(r); H.click(h, int(x + 1.7 * d), int(y + d / 2)); t = time.time()
        while not S.chosen_in(o) and time.time() - t < 2: time.sleep(.004)
        t1 = time.time() - t; closed = able(h); time.sleep(wait_); m = next(e for e, n in H.bar(h) if n['name'] == 'View'); S.act(m, 'press'); t2 = time.time() - t; seen = []
        while time.time() - t - t2 < .9:
            n = next((n for p in E.popups(S.pid(h)) for n in E.find(p, 'Quit Process')), None); keep(seen, n and ('off' if 'disabled' in n['states'] else 'on'), t); time.sleep(.02)
        H.press(h, 'escape'); t3 = time.time()
        while E.popups(S.pid(h)) and time.time() - t3 < 2: time.sleep(.01)
        print(f'chosen after {t1:.3f} s, closed menu then {"on" if closed else "off"}; menu opened after {t2:.2f}:', *seen, f'| gone {time.time() - t3:.2f} s after escape', 'still chosen:', len(S.chosen_in(o)), flush=True); time.sleep(.3)
    pc('close', AM, 'discard')
def sorted_():  # the list of the Finder after a new name, and things dragged in it
    for i in range(7):
        f = JT / f'List{i}'; f.mkdir(parents=True); [(f / q).write_text(q) for q in ('a.txt', 'b.txt', 'm.txt', 'z.txt')]; pc('open', str(f)); time.sleep(.8); h = of('finder', f'List{i}'); H.press(h, 'cmd+2'); time.sleep(1)
        o = max((l for l in {S.list_of(n['ref_id'].element) for n in E.tree(h) if n['role'] == 'treeitem' and n.get('ref_id')} if l), key=lambda l: (S.box(l) or (0, 0, 0))[2]); names = lambda: [S.first_words(r) for r in (S.got(o, 'AXRows') or [])[:8]]
        if i < 2:
            pc('do', text='key finder cmd+shift+n\ntype finder Letters'); print('before', names()); H.press(h, 'return'); t = time.time(); seen = []
            while time.time() - t < 1.6: keep(seen, names(), t); time.sleep(.01)
            print(f'after return {i}:', *seen, flush=True)
        else:
            r = pc('do', text='key finder cmd+shift+n\ntype finder Letters\nkey finder return\ndrag finder a.txt to finder Letters'); time.sleep(.6); ok = (f / 'Letters/a.txt').exists(); print(f'drag {i}:', 'RIGHT' if ok else 'WRONG', sorted(os.listdir(f)), '' if ok else r[-500:].replace('\n', ' / '), flush=True); ok or pic(f'list{i}')
        for _ in range(3):
            if 'no open window' in pc('close', 'finder', 'discard'): break
if __name__ == '__main__':
    os.makedirs('pics', exist_ok=True)
    for n in sys.argv[1:]: step(globals()[n])
