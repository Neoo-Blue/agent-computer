"""Only a trial.  TRACE writes traces into the copy that gets installed.  MENUS SECS SEED: menus, a new folder, a date, an explanation, a drag with ctrl, again and again while another window comes up"""
import collections, os, pathlib, random, re, subprocess, sys, time
HOME = pathlib.Path.home(); how = sys.argv[1]; HERE = pathlib.Path(__file__).resolve().parent; sys.stdout.reconfigure(encoding='utf-8')
if how == 'trace':
    p = pathlib.Path('pc.py'); s = p.read_text('utf-8'); mark = "if __name__ == '__main__': start()"; assert s.count(mark) == 1
    s = s.replace(mark, r'''
def TR_(name, what=lambda a, r: ''):
    import functools; f = globals()[name]
    @functools.wraps(f)
    def g(*a, **k):
        t = time.time(); r = None
        try: r = f(*a, **k); return r
        except BaseException as e: r = repr(e)[:200]; raise
        finally:
            fg = H.U.GetForegroundWindow(); said = ''
            try: said = what(a, r)
            except Exception as e: said = repr(e)
            open(os.path.expanduser('~/trace.log'), 'a', encoding='utf-8').write(f'{t:.3f} {time.time():.3f} {os.getpid()} {name} {said} | front {H.cls(fg) if fg else 0} {(H.title(fg) if fg else "")[:24]!r} UNROLLED {UNROLLED[1]} {UNROLLED[3]} UNFOLDED {UNFOLDED[0]} {UNFOLDED[1]}\n')
    globals()[name] = g
P_ = lambda pid: [(H.cls(h)[:24], hex(h), [c.get('name') for c in E.tree(h, secs=.3) if c['role'] in ('menuitem', 'option', 'listitem')][:9]) for h in E.popups(pid)]
def short_(r): return repr(r)[:160]
TR_('told_open', lambda a, r: (short_(r), P_(a[0]['pid'])))
TR_('unroll', lambda a, r: (r, P_(a[0]['pid'])))
TR_('unrolled', lambda a, r: (a[0], a[2], P_(a[1]['pid'])))
TR_('take', lambda a, r: (a, short_(r)))
TR_('larger', lambda a, r: (a[1:], r is not None)); TR_('smaller'); TR_('all_shut', lambda a, r: P_(a[0]['pid'])); TR_('own_press', lambda a, r: (a[0], a[2].get('role'), a[2].get('name'), a[2].get('states'), a[2].get('bounds'), short_(r), P_(a[1]['pid'])))
''' + mark); p.write_text(s, 'utf-8', newline='\n'); sys.exit()
sys.path.insert(0, 'test'); sys.path.insert(0, str(HOME / '.pc' / 'app')); import pc as m; import basics as B; H = m.H; secs, seed = float(sys.argv[2]), sys.argv[3]; R = random.Random(sum(map(ord, seed)) if not seed.isdigit() else int(seed) + 5); log = HOME / f'intruder{seed}.log'; tr = HOME / 'trace.log'
PICS = pathlib.Path('pics'); PICS.mkdir(exist_ok=True); PICS_ = [0]
def picture(name):  # of the whole screen
    if PICS_[0] > 7: return
    PICS_[0] += 1
    from PIL import Image
    w, h = H.U.GetSystemMetrics(0), H.U.GetSystemMetrics(1); Image.frombuffer('RGB', (w, h), H.region(0, 0, w, h), 'raw', 'BGRX', 0, 1).save(PICS / f'{name}.png')
if how == 'orphan':  # a window of another program comes up just when the further menu has come. Is everything shut after two times escape, and does the next menu open?
    import ctypes as C, threading
    W = 'pcmenus'; f = HOME / W; f.mkdir(exist_ok=True); [(f / f'f{i:03}.txt').write_text(str(i)) for i in range(60)]; B.pc('open', f); B.until(lambda: W in B.pc('see'), 8); K = C.WinDLL('kernel32'); K.CreateEventW.restype = C.c_void_p; K.SetEvent.argtypes = [C.c_void_p]; ev = K.CreateEventW(None, False, False, 'pcintruder'); I = subprocess.Popen([sys.executable, str(HERE / 'intruder.py'), str(log), '1200', '1', 'call']); time.sleep(1.5)
    pid = next(v for v in m.windows() if W in v['title'])['pid']; names = lambda: [[c.get('name') for c in m.E.tree(h, secs=.4) if c['role'] == 'menuitem'][:3] for h in m.E.popups(pid)]; t0 = time.time(); n = 0; sums = collections.Counter(); again = 0
    while time.time() - t0 < secs:
        n += 1; d = [0, .02, .04, .06, .08, .1, .13, .17, .22, .3][n % 10]; t = time.time(); B.pc('click', W, 'Sort'); seen = []
        def comes():
            end = time.time() + 6
            while len(m.E.popups(pid)) < 2 and time.time() < end: time.sleep(.003)
            time.sleep(d); K.SetEvent(ev); time.sleep(.18); seen.append(len(m.E.popups(pid)))
        c = threading.Thread(target=comes); c.start(); r = B.pc('click', W, 'Group by'); c.join(); B.pc('key', W, 'escape'); B.pc('key', W, 'escape'); time.sleep(.35); left = names(); q = B.pc('click', W, 'New'); opens = 'open in it' in q and 'Folder' in q; B.pc('key', W, 'escape'); ok = 'Date created' in r, not left, opens
        sums['told'] += ok[0]; sums['shut'] += ok[1]; sums['next opens'] += ok[2]; sums['all'] += all(ok); sums['only the further one stayed'] += seen == [1]
        if all(ok): continue
        print('BAD ', n, f'{d * 1000:.0f} ms', 'open .18 s after it came:', seen, 'told, shut, the next one opens:', ok, 'left:', left, f'{time.time() - t:.1f} s', r.replace('\n', ' | ')[:300], flush=True)
        if not left and not names(): continue
        picture(f'left{n}'); what = ''
        for way, do_ in {'escape twice more': lambda: (B.pc('key', W, 'escape'), B.pc('key', W, 'escape')), 'a click on the list': lambda: B.pc('click', W, 'f003.txt'), 'both menus again, then escape': lambda: (B.pc('click', W, 'Sort'), B.pc('click', W, 'Group by'), B.pc('key', W, 'escape'), B.pc('key', W, 'escape')), 'small and back': lambda: [(H.U.ShowWindow(v['hwnd'], 6), time.sleep(.6), H.U.ShowWindow(v['hwnd'], 9)) for v in m.windows() if W in v['title']], 'closed and opened': lambda: (B.pc('close', W), time.sleep(1), B.pc('open', f), time.sleep(1.5))}.items():
            do_(); time.sleep(.4)
            if not names(): what = way; break
        print('     it went with:', what or 'nothing', flush=True); pid = next((v for v in m.windows() if W in v['title']), {'pid': pid})['pid']
    I.kill(); print('####', seed, n, 'rounds', dict(sums)); sys.exit()
if how == 'who':  # the menu of an entry was shut by a window of another program. What unfolds the further menu then, in a corner of the window?
    import ctypes as C
    W = 'pcmenus'; f = HOME / W; f.mkdir(exist_ok=True); [(f / f'f{i:03}.txt').write_text(str(i)) for i in range(60)]; B.pc('open', f); B.until(lambda: W in B.pc('see'), 8); K = C.WinDLL('kernel32'); K.CreateEventW.restype = C.c_void_p; K.SetEvent.argtypes = [C.c_void_p]; ev = K.CreateEventW(None, False, False, 'pcintruder'); I = subprocess.Popen([sys.executable, str(HERE / 'intruder.py'), str(log), '1200', '1', 'call']); time.sleep(1.5)
    w = next(v for v in m.windows() if W in v['title']); pid = w['pid']; E = m.E; t0 = time.time(); sums = collections.Counter()
    def hang(): return [(tuple(E.box(h).values()), [c.get('name') for c in E.tree(h, secs=.4) if c['role'] == 'menuitem'][:3]) for h in E.popups(pid) if [c for c in E.tree(h, secs=.4) if c['role'] == 'menuitem']]
    while time.time() - t0 < secs:
        for what in ('nothing', 'where', 'show', 'focus', 'hits', 'search', 'pointer'):
            B.pc('click', W, 'Sort'); time.sleep(.3); n = m.exact(w, 'Group by')
            if not n: sums[what, 'no entry'] += 1; B.pc('key', W, 'escape'); continue
            K.SetEvent(ev); time.sleep(.3); was = hang(); x = m.exact(w, 'Group by'); r = ''
            try: r = {'nothing': lambda: 0, 'where': lambda: [E.where(n['ref_id']) for _ in range(20)][-1], 'show': lambda: E.act(n['ref_id'], 'show'), 'focus': lambda: E.act(n['ref_id'], 'focus'), 'hits': lambda: E.hits(n['ref_id'], 500, 400), 'search': lambda: [bool(m.exact(w, 'Group by')) for _ in range(10)][-1], 'pointer': lambda: m.H.go(w['hwnd'], int(n['bounds']['x'] + 20), int(n['bounds']['y'] + 10))}[what]()
            except Exception as e: r = f'{type(e).__name__} {e}'[:80]
            time.sleep(.6); now = hang(); sums[what, 'open' if now else 'shut', 'was open' if was else 'was shut', 'still told' if x else 'not told'] += 1
            if now and sums[what, 'shown'] < 2: sums[what, 'shown'] += 1; print(what, 'said', r, 'before', was, 'now', now, 'entry', x and (x['states'], x['bounds']), flush=True); picture(f'{what}{sums[what, "shown"]}')
            B.pc('key', W, 'escape'); time.sleep(.3)
            if hang(): B.pc('click', W, 'Sort'); B.pc('click', W, 'Group by'); B.pc('key', W, 'escape'); B.pc('key', W, 'escape'); sums[what, 'left after escape'] += 1
    I.kill(); [print('####', seed, k, v) for k, v in sorted(sums.items(), key=str)]; sys.exit()
own = B.begin(); A = 'Basics Exam'; W = 'pcmenus'; f = HOME / W; f.mkdir(exist_ok=True); [(f / f'f{i:03}.txt').write_text(str(i)) for i in range(60)]; t0 = time.time(); right = collections.Counter(); shown = collections.Counter(); shells = []
B.pc('open', f); B.until(lambda: W in B.pc('see'), 8); B.pc('click', W, 'View'); B.pc('click', W, 'Details')
I = subprocess.Popen([sys.executable, str(HERE / 'intruder.py'), str(log), '1200', seed]) if seed != '0' else None
def shell(): return [(m.short(v), v['title'][:30]) for v in m.windows() if m.short(v) in ('searchhost', 'startmenuexperiencehost', 'wwahost', 'shellexperiencehost')]
def sort_():
    a = B.pc('click', W, 'Sort'); r = B.pc('click', W, 'Group by'); ok = 'open in it' in r and 'Date created' in r; B.pc('key', W, 'escape'); B.pc('key', W, 'escape'); return ok, [a, r]
def view_():
    a = B.pc('click', W, 'View'); r = B.pc('click', W, 'Show'); ok = 'open in it' in r and 'Hidden items' in r; B.pc('key', W, 'escape'); B.pc('key', W, 'escape'); return ok, [a, r]
def folder():
    a = B.pc('click', W, 'New'); r = B.pc('click', W, 'Folder'); ok = B.until(lambda: any(q.is_dir() for q in f.iterdir()), 2); q = '' if ok else B.pc('see', W, 'Folder'); B.pc('key', W, 'escape'); [q_.rmdir() for q_ in f.iterdir() if q_.is_dir()]; return ok, [a, r, q]
def forms(): r = B.do(f'click "{A}" File', f'click "{A}" Export', f'click "{A}" "As picture"'); ok = B.last('picture'); B.pc('key', A, 'escape') if not ok else None; return ok, [r]
def rests(): r = B.pc('hover', A, 'Press me', 2); return 'counts how often' in r, [r]
def date(): d = R.choice(['2027-03-14', '2026-11-02', '2028-07-30']); r = B.do(f'type "{A}" {d} Day'); return B.is_('date', d), [r]
def drag(): r = B.pc('drag', A, 'Drag me', 'Drop here', 'ctrl'); return 'ok (with' in r, [r]
KINDS = [sort_, view_, folder, forms, rests, date, drag, sort_, folder]; hung_ = False; still_ = []
while time.time() - t0 < secs:
    if not any(W in v['title'] for v in m.windows()): print('#### the folder is not open any more:', [v['title'][:30] for v in m.windows() if m.short(v) == 'explorer'], flush=True); B.pc('open', f); B.until(lambda: W in B.pc('see'), 8)
    k = KINDS[sum(right.values()) % len(KINDS)]; t = time.time()
    if (s := shell()) and s not in shells: shells.append(s); print('#### a window of Windows itself is there before', k.__name__, s, flush=True); B.pc('key', 'windows', 'escape')
    try: ok, said = k()
    except Exception as e: ok, said = False, [f'{type(e).__name__}: {e}']
    told = not ok and any('in the same moment' in q for q in said); right[k.__name__, 'told' if told else bool(ok)] += 1  # whoever is told that it may not have arrived looks, and does it again
    if hang := [h for v in m.windows() if W in v['title'] for h in m.E.open_menus(v['pid'])]: time.sleep(.5); still_ = [h for h in hang if h in {x for v in m.windows() if W in v['title'] for x in m.E.open_menus(v['pid'])}]; still_ and (print('#### a menu hangs open after', k.__name__, f'{time.time():.3f}', len(still_), flush=True), picture(f'hangs{sum(right.values())}'))
    if hang and still_ and not hung_: hung_ = True; [print('  ' + l[:560]) for l in sorted([*('   ** ' + x for x in (log.read_text('utf-8') if I else '').splitlines() if t - 1 < float(x.split(' ', 1)[0]) < time.time()), *('      ' + x for x in (tr.read_text('utf-8') if tr.exists() else '').splitlines() if re.match(r'\d+\.\d+ \d', x) and t - .1 < float(x.split(' ', 1)[0]) < time.time())], key=lambda x: x[6:20])[:60]]
    elif not (hang and still_): hung_ = False
    if not ok:
        shown[k.__name__] += 1; print('TOLD' if told else 'BAD ', k.__name__, f'{t:.3f} to {time.time():.3f}', flush=True)
        if shown[k.__name__] > 5: continue
        for q in said: print('     ', q.strip().replace('\n', ' | ')[:420])
        ev = [l for l in (log.read_text('utf-8') if I else '').splitlines() if t - 1 < float(l.split(' ', 1)[0]) < time.time()]; its = [l for l in (tr.read_text('utf-8') if tr.exists() else '').splitlines() if re.match(r'\d+\.\d+ \d', l) and t - .1 < float(l.split(' ', 1)[0]) < time.time()]
        for l in sorted([*('   ** ' + x for x in ev), *('      ' + x for x in its)], key=lambda x: x[6:20])[:44]: print(l[:620])
    tr.exists() and tr.stat().st_size > 3e6 and tr.unlink()
own.kill(); I and I.kill(); print('####', seed, {k: f'{right[k, True]} right, {right[k, False]} wrong, {right[k, "told"]} said so' for k in dict.fromkeys(x for x, _ in right)}, f'{time.time() - t0:.0f} s')
