"""Only a trial: the drop on a place that takes nothing, again and again; a file carried in a long list; the first ctrl+h in a Notepad with other tabs. PATCH writes the traces into the copy that gets installed"""
import collections, os, pathlib, re, subprocess, sys, time
HOME = pathlib.Path.home(); how = sys.argv[1]
def put(p, pairs):
    s = pathlib.Path(p).read_text('utf-8')
    for a, b in pairs: assert s.count(a) == 1, (p, s.count(a), a[:80]); s = s.replace(a, b)
    pathlib.Path(p).write_text(s, 'utf-8', newline='\n')
if how == 'patch':
    put('pc.py', [("    LAST_KEY[:] = time.time(), k.lower(), was_, g\n", "    LAST_KEY[:] = time.time(), k.lower(), was_, g\n    if k.lower() == 'ctrl+h': LOG_('KEY', k, 'again', again, 'was', was_, 'g', g, g and H.cls(g), 'title', H.title(w['hwnd']), 'holds', repr((g and was_ and H.holds(g) or '')[:40]))\n"),
        ("    t, k, was, g = (*LAST_KEY, None)[:4]; m = re.fullmatch(", "    t, k, was, g = (*LAST_KEY, None)[:4]\n    if k == 'ctrl+h': f_ = H.focus().focus; LOG_('ASK', f'{time.time() - t:.3f} s later', 'last input', round(H.LAST[0] - t, 3), 'focus', f_, f_ and H.cls(f_), 'same', f_ == g, 'mark of g', g and H.mark(g), 'mark of it', f_ and H.mark(f_), 'holds', repr((f_ and H.mark(f_) and H.holds(f_) or '')[:40]), 'title', H.title(H.U.GetForegroundWindow()))\n    m = re.fullmatch("),
        ("def as_letter():", "def LOG_(*a): open(os.path.expanduser('~/letter.log'), 'a', encoding='utf-8').write(f'{time.time():.3f} ' + ' '.join(map(str, a)) + '\\n')\ndef as_letter():")])
    put('pc_hands.py', [("        while i < 9 or late(): send(move(b[0] + (i % 2) * 2, b[1])); time.sleep(.03); i += 1\n        send(move(*b)); time.sleep(.02); no = carrying(its) and refused()\n",
        "        T_ = []; say_ = lambda: (lambda c: (U.GetCursorInfo(C.byref(c)), T_.append((round(time.monotonic() - PRESSED_, 3), 'carrying' if carrying(its) else '-', c.flags, c.cur, 'NO' if forbids(c.cur) else '-', {U.LoadCursorW(None, q): q for q in (32512, 32513, 32514, 32648, 32649, 32650)}.get(c.cur, '?')))))(Cursor(C.sizeof(Cursor)))\n        while i < 9 or late(): send(move(b[0] + (i % 2) * 2, b[1])); time.sleep(.03); i += 1; say_()\n        send(move(*b)); time.sleep(.02); no = carrying(its) and refused(); say_(); open(__import__('os').path.expanduser('~/carry.log'), 'a', encoding='utf-8').write(f'{time.time():.3f} no={no} same={root(g) == root(h)} taken={TAKEN_:.3f} {T_}\\n')\n"),
        ("its = carriers(h, *a); files = sure and of_files(*a); send(move(*a), button(which, 0)); down = []; no = False\n", "its = carriers(h, *a); files = sure and of_files(*a); send(move(*a), button(which, 0)); down = []; no = False; PRESSED_ = time.monotonic()\n"),
        ("        taken(h, 3); t0 = time.monotonic()  # it may have been busy until now\n", "        t_ = time.monotonic(); taken(h, 3); t0 = time.monotonic(); TAKEN_ = t0 - t_  # it may have been busy until now\n")]); sys.exit()
sys.path.insert(0, 'test')
if how == 'drop':
    import basics as B
    own = B.begin(); said = collections.Counter(); t0 = time.time()
    try:
        for i in range(400):
            if time.time() - t0 > float(sys.argv[2]): break
            n = len(B.state()['log']); goal = 'Not here' if i % 2 else 'Drop here'; r = B.pc('drag', B.A, 'Drag me', goal); time.sleep(.15); new = B.state()['log'][n:]
            ok = ('takes nothing' in r and not new) if i % 2 else new == ['drop Move the blue card']
            said[goal, ok] += 1; ok or print(f'{time.time():.3f} WRONG', goal, r.split('\n')[0], new, flush=True)
    finally: own.kill()
    print('####', dict(said)); l = (HOME / 'carry.log').read_text('utf-8').splitlines(); print(*l[:6], sep='\n'); print('...'); [print(x) for x in l if 'no=False' in x and "'NO'" in x or "'-', " in x.split('[')[-1].split(')')[0] and False]
    print('#### times until the program had it, late ones:'); late = [(re.findall(r"\(([\d.]+), 'carrying'", x) or ['never'])[0] for x in l]; print(collections.Counter(late).most_common(12)); [print(x) for x in l if 'carrying' not in x][:20]
if how == 'list':
    import basics as B
    own = B.begin(); t0 = time.time(); k = 0
    try:
        while time.time() - t0 < float(sys.argv[2]):
            k += 1
            for n in ('crowd', 'files'):
                try: getattr(B, n)()
                except Exception as e: B.check(f'{n}: {type(e).__name__}: {e}', False)
    finally: own.kill()
    print(f'#### {k} rounds, {len(B.bad)} wrong:', B.bad)
if how == 'letter':
    r = subprocess.run([sys.executable, '-X', 'utf8', 'test/test_tabs.py'], capture_output=True, encoding='utf-8', errors='replace', timeout=240); out = r.stdout + r.stderr; print('\n'.join(l[:900] for l in out.splitlines() if l.startswith(('BAD', 'WRONG', 'Trace')) or 'wrong' in l or 'gets there' in l or 'all right' in l))
    print('#### the trace'); print((HOME / 'letter.log').read_text('utf-8') if (HOME / 'letter.log').exists() else 'none')
