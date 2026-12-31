"""Only a trial.  PATCH writes traces into the copy that gets installed.  FAKE: only the letter of ctrl+h arrives, and another window takes the front in the same moment.  LETTER: the tabs, and "Replace all" told twice.  SHOWS: when does the File Explorer show a new file.  EXAM SEED: the usual exam while another window comes up again and again"""
import collections, json, os, pathlib, random, re, subprocess, sys, threading, time
HOME = pathlib.Path.home(); how = sys.argv[1]; HERE = pathlib.Path(__file__).resolve().parent; sys.stdout.reconfigure(encoding='utf-8')
def put(p, pairs):
    s = pathlib.Path(p).read_text('utf-8')
    for a, b in pairs: assert s.count(a) == 1, (p, s.count(a), a[:80]); s = s.replace(a, b)
    pathlib.Path(p).write_text(s, 'utf-8', newline='\n')
if how == 'patch':
    put('pc.py', [("    LAST_KEY[:] = time.time(), k.lower(), was_, g\n", "    LAST_KEY[:] = time.time(), k.lower(), was_, g\n    if k.lower() == 'ctrl+h': LOG_('KEY', k, 'again', again, 'was', was_, 'g', g, g and H.cls(g), 'title', H.title(w['hwnd']), 'holds', repr((g and was_ and H.holds(g) or '')[:40]))\n"),
        ("    if not H.press(w['hwnd'], k.lower().replace('enter', 'return'),", "    if not fake_(g, k, again) and not H.press(w['hwnd'], k.lower().replace('enter', 'return'),"),
        ("    t, k, was, g = (*LAST_KEY, None)[:4]; m = re.fullmatch(", "    t, k, was, g = (*LAST_KEY, None)[:4]\n    if k == 'ctrl+h': f_ = H.focus().focus; LOG_('ASK', f'{time.time() - t:.3f} s later', 'last input', round(H.LAST[0] - t, 3), 'focus', f_, f_ and H.cls(f_), 'same', f_ == g, 'mark of g', g and H.mark(g), 'holds', repr((g and H.mark(g) and H.holds(g) or '')[:40]), 'title', H.title(H.U.GetForegroundWindow()))\n    m = re.fullmatch("),
        ("        if not nth and FIRST_ONE[0] and n['role'] not in (*ROWS, 'cell') and redrawn(w, n, True): twins = alike() or twins\n",
         "        more_ = lambda q: [(c['role'], c.get('name'), c.get('cls'), c.get('aid'), c['bounds'], c.get('states'), c.get('available_actions')) for c in q]; not nth and FIRST_ONE[0] and LOG_('TWINS', more_(twins), 'win', n.get('win'), w['id'])\n        if not nth and FIRST_ONE[0] and n['role'] not in (*ROWS, 'cell') and redrawn(w, n, True): twins = alike() or twins; LOG_('TWINS a moment later', more_(twins))\n"),
        ("def as_letter():", """def LOG_(*a): open(os.path.expanduser('~/letter.log'), 'a', encoding='utf-8').write(f'{time.time():.3f} ' + ' '.join(map(str, a)) + '\\n')
def fake_(g, k, again):
    p = os.path.expanduser('~/fake')
    if k.lower() != 'ctrl+h' or again or not os.path.exists(p): return False
    how = open(p).read().strip(); os.remove(p); LOG_('FAKE', how); H.U.PostMessageW(g, 0x102, ord('h'), 1); open(os.path.expanduser('~/fake_now'), 'w').write(how); return True
def as_letter():""")]); sys.exit()
sys.path.insert(0, 'test')
def note(name): p = HOME / name; return p.read_text('utf-8', 'replace') if p.exists() else ''
if how == 'fake':
    sys.path.insert(0, str(HOME / '.pc' / 'app')); import ctypes as C; U = C.WinDLL('user32'); import tkinter as tk
    PC = str(HOME / '.pc' / 'bin' / 'pc.exe'); D = HOME / 'fakes'; D.mkdir(exist_ok=True); U.SystemParametersInfoW(0x2001, 0, None, 0); got = []
    root = tk.Tk(); root.title('An update'); root.geometry('420x200+500+300'); box = tk.Entry(root); box.pack(); root.bind('<Key>', lambda e: got.append(e.keysym)); root.withdraw(); state = {'front': []}; stop = []
    def look():
        p = HOME / 'fake_now'
        if p.exists():
            try: k = p.read_text(); p.unlink()
            except OSError: return root.after(2, look)
            if k == 'front':
                root.deiconify(); root.update(); h = U.GetAncestor(root.winfo_id(), 2); r = U.SetForegroundWindow(h); box.focus_force(); state['front'].append(U.GetForegroundWindow() == h); root.after(1500, root.withdraw)
        if stop: return root.destroy()
        root.after(2, look)
    def work():
        right = collections.Counter()
        for i in range(24):
            k = ('front', 'plain', 'none')[i % 3]; at = i // 3 % 3; f = D / f'let{i}.txt'; text = ['cat one, cat two, category, a cat', 'one\r\ntwo cats\r\nthree cat', ''][at]; f.write_bytes(text.encode()); (HOME / 'fake_now').unlink(missing_ok=True); n0 = len(got)
            r = subprocess.run([PC, 'open', str(f)], capture_output=True, encoding='utf-8', errors='replace').stdout; k != 'none' and (HOME / 'fake').write_text(k); t = time.time()
            lines = [f'key notepad {("ctrl+end", "ctrl+home", "ctrl+home")[i % 2 if at < 2 else 2]}', 'key notepad ctrl+h', *(['type notepad "cat" "Find"', 'type notepad "dog" "Replace"', 'click notepad "Replace all"'] if text else ['wait notepad "Replace all" 5']), 'key notepad escape', *(['key notepad ctrl+s'] if text else [])]
            r = subprocess.run([PC, 'do'], input='\n'.join(lines), capture_output=True, encoding='utf-8', errors='replace').stdout; secs = time.time() - t; time.sleep(.6); want = text.replace('cat', 'dog').encode(); ok = f.read_bytes() == want
            if not text: ok = 'STOP' not in r
            right[k, ok] += 1; print('ok  ' if ok else 'BAD ', k, at, f'{secs:.1f} s', '' if ok else (r.strip().replace('\n', ' | ')[:500], f.read_bytes()[:80]), 'keys in the other window:', got[n0:], flush=True); subprocess.run([PC, 'close', 'notepad', 'discard'], capture_output=True)
        print('####', dict(right), 'the other window truly was in front:', collections.Counter(state['front'])); stop.append(1)
    threading.Thread(target=work, daemon=True).start(); look(); root.mainloop(); print('#### the trace'); print(note('letter.log'))
if how == 'letter':
    r = subprocess.run([sys.executable, '-X', 'utf8', 'test/test_tabs.py'], capture_output=True, encoding='utf-8', errors='replace', timeout=300); out = r.stdout + r.stderr; print('\n'.join(l[:900] for l in out.splitlines() if l.startswith(('BAD', 'WRONG', 'Trace')) or 'wrong' in l or 'gets there' in l or 'all right' in l))
    print('#### the trace'); print(note('letter.log') or 'none')
if how == 'shows':
    sys.path.insert(0, str(HOME / '.pc' / 'app')); import pc as m; H, E = m.H, m.E; d = HOME / 'showing'; d.mkdir(exist_ok=True); t0 = time.time(); subprocess.Popen(['explorer', str(d)]); R = random.Random(int(sys.argv[3])); times = []; late = []; i = 0
    def win(): return next((w for w in m.windows() if m.short(w) == 'explorer' and 'showing' in w['title']), None)
    while not win() and time.time() - t0 < 30: time.sleep(.2)
    w = win(); print('window after', round(time.time() - t0, 1), w and w['title'], flush=True); names = lambda: {str(c.get('name')) for c in m.tree(w) if c['role'] in ('option', 'listitem', 'row', 'cell')}
    seen = lambda s: any(n == s or n.startswith(s + '.') for n in names())
    def kids(h):
        import ctypes as C; got = []; P = C.WINFUNCTYPE(C.c_bool, C.c_void_p, C.c_void_p); C.windll.user32.EnumChildWindows(C.c_void_p(h), P(lambda x, _: (H.cls(x) == 'SHELLDLL_DefView' and H.U.IsWindowVisible(x) and got.append(x), True)[1]), 0); return got
    def until(s, secs):
        t = time.time()
        while time.time() - t < secs:
            if seen(s): return time.time() - t
            time.sleep(.05)
    while time.time() - t0 < float(sys.argv[2]):
        i += 1; n = f'n{i}'; k = R.choice(['.txt', '.url', '.lnk', '.bat', '']); f = d / (n + k); f.mkdir() if not k else f.write_text('[InternetShortcut]\nURL=https://example.com\n' if k == '.url' else 'x', 'utf-8'); s = until(n, 4)
        if s is None:
            way = ('by itself', 'key f5', 'command')[len(late) % 3]; there = f.exists(); others = len(names()); view = kids(w['hwnd'])
            if way == 'key f5': H.front(w['hwnd']); H.press(w['hwnd'], 'f5')
            if way == 'command': [H.U.PostMessageW(h, 0x111, 28931, 0) for h in view]
            s2 = until(n, 12); late.append((n + k, way, s2 and round(s2, 2), f'{i % 12} after the clearing')); print(*late[-1], 'on the disk:', there, 'others shown:', others, 'views:', len(view), 'front:', H.title(H.U.GetForegroundWindow()), flush=True)
        else: times.append(s)
        if i % 12 == 0: [(q.rmdir() if q.is_dir() else q.unlink()) for q in d.iterdir()]
        time.sleep(R.choice([0, .1, .5, 1.5]))
    times.sort(); print('####', i, 'files, shown within', [round(times[int(len(times) * q)], 2) for q in (0, .5, .9, .99)], round(times[-1], 2), 'later than 4 s:', len(late), late)
if how == 'vanish':  # the File Explorer's window went away in the middle of its menus: did the program fall over, and after what
    sys.path.insert(0, str(HOME / '.pc' / 'app')); import pc as m; import basics as B; H = m.H; seed = sys.argv[3]; log = HOME / f'intruder{seed}.log'; I = subprocess.Popen([sys.executable, str(HERE / 'intruder.py'), str(log), '900', seed]) if seed != '0' else None
    shells = lambda: sorted(p for p, _, n in H.processes() if n == 'explorer.exe'); did = []; t0 = time.time(); rounds = gone = 0; print('explorer at the beginning', shells(), flush=True)
    def there(n): return any(n in v['title'] for v in m.windows() if m.short(v) == 'explorer')
    def crash():
        r = subprocess.run(['wevtutil', 'qe', 'Application', "/q:*[System[(Level=1 or Level=2) and TimeCreated[timediff(@SystemTime) <= 90000]]]", '/c:4', '/rd:true', '/f:text'], capture_output=True, encoding='utf-8', errors='replace').stdout
        return [l.strip() for l in r.splitlines() if l.strip() and not l.strip().startswith(('Event[', 'Log Name', 'Task', 'Opcode', 'Keyword', 'User', 'Computer'))][:40]
    while time.time() - t0 < float(sys.argv[2]):
        rounds += 1; f = HOME / f'vanish{rounds}'; W = f.name; (f / 'box').mkdir(parents=True); [(f / f'f{i:03}.txt').write_text(str(i)) for i in range(120)]; before = shells(); did.clear(); B.pc('open', f)
        if not B.until(lambda: there(W), 8): print('round', rounds, 'the window did not come'); continue
        for a in (('click', W, 'View'), ('click', W, 'Details'), ('click', W, 'New'), ('key', W, 'escape'), ('click', W, 'Sort'), ('click', W, 'Group by'), ('key', W, 'escape'), ('key', W, 'escape'), ('click', W, 'Sort'), ('click', W, 'Descending'), ('click', W, 'f020.txt'), ('right', W, 'f020.txt'), ('key', W, 'escape'), ('click', W, 'Sort'), ('click', W, 'Ascending')):
            t = time.time(); r = B.pc(*a); did.append((t, time.time(), a, r)); now = shells()
            if now != before or not there(W):
                gone += 1; print(f'#### round {rounds}: after {a} the window is', 'there' if there(W) else 'GONE', 'explorer', before, '->', now, flush=True); ev = [(float(l.split(' ', 1)[0]), l.split(' ', 1)[1]) for l in (log.read_text('utf-8') if I else '').splitlines() if ' ' in l]
                for x, y, c, r in did[-6:]: print(f'  -- {x:.3f} to {y:.3f}', c, r.replace('\n', ' | ')[:300]); [print(f'        {q:.3f} {e}') for q, e in ev if x - .6 <= q <= y + .1]
                time.sleep(3); print('  the log of Windows:'); [print('     ', l) for l in crash()]; break
        if there(W): B.pc('close', W)
        time.sleep(.3)
    I and I.kill(); print(f'#### {rounds} rounds in {time.time() - t0:.0f} s, the window went {gone} times')
if how == 'errand':  # the same with the whole small job, and with what is typed when the menu was gone before the new folder came: twice the window had vanished after that
    sys.path.insert(0, str(HOME / '.pc' / 'app')); import pc as m; import basics as B; H = m.H; seed = sys.argv[3]; R = random.Random(int(seed) + 77); log = HOME / f'intruder{seed}.log'; I = subprocess.Popen([sys.executable, str(HERE / 'intruder.py'), str(log), '900', seed]) if seed != '0' else None
    shells = lambda: sorted(p for p, _, n in H.processes() if n == 'explorer.exe'); did = []; t0 = time.time(); rounds = gone = 0; print('explorer at the beginning', shells(), flush=True); kinds = collections.Counter()
    def there(*names): return any(n in v['title'] for v in m.windows() if m.short(v) == 'explorer' for n in names)
    def crash():
        r = subprocess.run(['wevtutil', 'qe', 'Application', "/q:*[System[(Level=1 or Level=2) and TimeCreated[timediff(@SystemTime) <= 90000]]]", '/c:4', '/rd:true', '/f:text'], capture_output=True, encoding='utf-8', errors='replace').stdout
        return [l.strip() for l in r.splitlines() if l.strip() and not l.strip().startswith(('Event[', 'Log Name', 'Task', 'Opcode', 'Keyword', 'User', 'Computer'))][:40]
    while time.time() - t0 < float(sys.argv[2]):
        rounds += 1; f = HOME / f'errand{rounds}'; W = f.name; (f / 'box').mkdir(parents=True); [(f / f'f{i:03}.txt').write_text(str(i)) for i in range(300)]; before = shells(); did.clear(); B.pc('open', f); kind = R.choice(['typed', 'typed and return', 'as usual']); kinds[kind] += 1
        if not B.until(lambda: there(W), 8): print('round', rounds, 'the window did not come'); continue
        for a in (('click', W, 'View'), ('click', W, 'Details'), ('do', f'click {W} f250.txt\nkey {W} f2\ntype {W} renamed\nkey {W} return'), ('click', W, 'New'), *([('click', W, 'Folder')] if kind == 'as usual' else [('key', W, 'escape')]), ('do', f'type {W} "made here"' + (f'\nkey {W} return' if kind != 'typed' else '')), ('click', W, 'Sort'), ('click', W, 'Group by'), ('key', W, 'escape'), ('key', W, 'escape'), ('click', W, 'Sort'), ('click', W, 'Descending'), ('click', W, 'f120.txt'), ('key', W, 'ctrl+x'), ('double', W, 'box'), ('key', 'box', 'ctrl+v')):
            t = time.time(); r = B.pc(*a) if a[0] != 'do' else B.pc('do', text=a[1]); did.append((t, time.time(), a, r)); now = shells()
            if now != before or not there(W, 'box'):
                gone += 1; print(f'#### round {rounds} ({kind}): after {a} the window is', 'there' if there(W, 'box') else 'GONE', 'explorer', before, '->', now, [v['title'][:60] for v in m.windows()], flush=True); ev = [(float(l.split(' ', 1)[0]), l.split(' ', 1)[1]) for l in (log.read_text('utf-8') if I else '').splitlines() if ' ' in l]
                for x, y, c, r in did[-9:]: print(f'  -- {x:.3f} to {y:.3f}', c, r.replace('\n', ' | ')[:300]); [print(f'        {q:.3f} {e}') for q, e in ev if x - .6 <= q <= y + .1]
                time.sleep(3); print('  the log of Windows:'); [print('     ', l) for l in crash()]; break
        for n in ('box', W): there(n) and B.pc('close', n)
        time.sleep(.3)
    I and I.kill(); print(f'#### {rounds} rounds in {time.time() - t0:.0f} s, the window went {gone} times', dict(kinds))
if how == 'exam':
    seed = sys.argv[2]; groups = sys.argv[3:]; log = HOME / f'intruder{seed}.log'; I = subprocess.Popen([sys.executable, str(HERE / 'intruder.py'), str(log), '900', seed]) if seed != '0' else None; import basics as B; real = B.pc; did = []; out = []
    def pc(*a, text=None, **k): t = time.time(); r = real(*a, text=text, **k); did.append((t, time.time(), a, text, r)); return r
    def check(name, ok, more=''): out.append((time.time(), name, bool(ok), len(did))); not ok and B.bad.append(name); print('ok  ' if ok else 'BAD ', name, '' if ok else '\n        ' + '\n        '.join(str(more)[-700:].split('\n')), flush=True); return ok
    B.pc, B.check = pc, check; own = B.begin(); t0 = time.time()
    try:
        for n in groups:
            print('==', n, flush=True); t = time.time()
            try: getattr(B, n)()
            except Exception as e: check(f'{n}: {type(e).__name__}: {e}', False)
            print(f'     {time.time() - t:.1f} s', flush=True)
    finally: own.kill(); I and I.kill()
    ev = [(float(l.split(' ', 1)[0]), l.split(' ', 1)[1]) for l in (log.read_text('utf-8') if I else '').splitlines() if ' ' in l]; hurts = [(t, e) for t, e in ev if e.startswith('GOT') and not re.match(r'GOT (alt )?key (16|17|18|232|91|162|163|160|161|164|165) ', e)]
    print(f'#### {seed}: {len(out)} checks, {len(B.bad)} wrong, {time.time() - t0:.0f} s; it came up {sum(e.startswith("up") for _, e in ev)} times, {sum("in front" in e and e.startswith("up") for _, e in ev)} in front; {len(hurts)} keys or clicks went to it'); print('#### wrong:', B.bad)
    for t, e in hurts: c = next((d for d in did if d[0] <= t <= d[1]), None); print(f'  {t:.3f}', e, '<-', c and (c[2], (c[3] or '')[:300]))
    print('#### around what was wrong'); last_ = 0
    for t, name, ok, k in out:
        if not ok:
            for a, b, c, text, r in did[max(last_, k - 3):k]:
                print(f'  -- {a:.3f} to {b:.3f}', c, (text or '').replace('\n', ' | ')[:500]); print('       ', r.replace('\n', '\n        ')[:900]); [print(f'        {q:.3f} {e}') for q, e in ev if a - 1 <= q <= b + .2]
        last_ = k
