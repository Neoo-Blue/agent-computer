# the menu of the system: not among what is learned, not pressed for a row of that name, and found by its whole way
from probe_y import *
def apple_():
    print(pc('study', 'Activity Monitor')[:200]); import pc as P
    i = P.map_of('activity-monitor')['items']; up = [e[0] for e in i.values() if e[2] and e[2][0][0] == 'Apple']; print(len(i), 'commands, of the system:', up[:5], '| sleep' in str(i).lower(), [k for k in i if 'sleep' in k or 'restart' in k or 'log out' in k])
    pc('open', 'Activity Monitor'); time.sleep(6); r = timed('click', AM, 'About This Mac'); print('RIGHT' if 'nothing called' in r else 'WRONG', 'nothing of that name in the program, and the menu of the system is not taken for it')
    was = {s.h for s in S.stack()}; r = timed('click', AM, 'Apple > About This Mac'); new = wait(lambda: [(s.app, s.title, s.box) for s in S.stack() if s.h not in was and s.kind in ('window', 'dialog')], 20); print('RIGHT' if new else 'WRONG', 'by its whole way', new); pic('about')
    for a in {x[0] for x in new or []}: timed('close', a, 'discard')
    pc('close', AM, 'discard')
def area(e, deep=0):  # the page in a window of Chrome, and how many were asked on the way
    n = 1; r = S.got(e, 'AXRole')
    if r == 'AXWebArea': return e, n
    if deep > 14 or r in ('AXToolbar', 'AXTabGroup', 'AXButton', 'AXTextField', 'AXPopUpButton', 'AXMenuBar'): return None, n
    for k in S.got(e, 'AXChildren') or []:
        f, m = area(k, deep + 1); n += m
        if f: return f, n
    return None, n
def page_():  # a page that has just come to the front: when does Chrome tell what is in it?
    for t in ('Apple', 'Pear', 'Plum', 'Kiwi', 'Lime', 'Fig'):
        stop = threading.Event(); seen = []; cost = []; t0 = time.time()
        def look():
            while not stop.is_set():
                try:
                    h = of('chrome')
                    if h:
                        a = time.perf_counter(); w, n = area(S.tops(h)[0]); cost.append((round(1000 * (time.perf_counter() - a), 1), n)); keep(seen, (S.win(h).title[:14], w and (S.got(w, 'AXTitle'), str(S.got(w, 'AXURL'))[-12:], len(S.got(w, 'AXChildren') or []), S.got(w, 'AXLoaded'), S.got(w, 'AXLoadingProgress'))), t0)
                except Exception as x: keep(seen, repr(x)[:80], t0)
                time.sleep(.015)
        th = threading.Thread(target=look); th.start(); pc('web', text=f'''new_tab("data:text/html,<title>{t}</title><button>Go on</button><button>Only in {t}</button>"); wait_for_load()'''); t1 = time.time() - t0
        r = pc('see', t); t2 = time.time() - t0; time.sleep(1.2); stop.set(); th.join(); print(t, f'opened {t1:.2f}, looked until {t2:.2f}:', 'RIGHT' if f'Only in {t}' in r else 'WRONG', '| to find it (ms, asked):', sorted(cost)[len(cost) // 2], max(cost), *seen, sep='\n    ', flush=True)
if __name__ == '__main__':
    os.makedirs('pics', exist_ok=True)
    for n in sys.argv[1:]: step(globals()[n])
