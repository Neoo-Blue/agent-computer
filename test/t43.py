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
sys.path.insert(0, 'test'); sys.path.insert(0, str(HOME / '.pc' / 'app')); import pc as m; import basics as B; H = m.H; secs, seed = float(sys.argv[2]), sys.argv[3]; R = random.Random(int(seed) + 5); log = HOME / f'intruder{seed}.log'; tr = HOME / 'trace.log'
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
KINDS = [sort_, view_, folder, forms, rests, date, drag, sort_, folder]
while time.time() - t0 < secs:
    k = KINDS[sum(right.values()) % len(KINDS)]; t = time.time()
    if (s := shell()) and s not in shells: shells.append(s); print('#### a window of Windows itself is there before', k.__name__, s, flush=True); B.pc('key', 'windows', 'escape')
    try: ok, said = k()
    except Exception as e: ok, said = False, [f'{type(e).__name__}: {e}']
    right[k.__name__, bool(ok)] += 1
    if not ok:
        shown[k.__name__] += 1; print('BAD ', k.__name__, f'{t:.3f} to {time.time():.3f}', flush=True)
        if shown[k.__name__] > 5: continue
        for q in said: print('     ', q.strip().replace('\n', ' | ')[:420])
        ev = [l for l in (log.read_text('utf-8') if I else '').splitlines() if t - 1 < float(l.split(' ', 1)[0]) < time.time()]; its = [l for l in (tr.read_text('utf-8') if tr.exists() else '').splitlines() if re.match(r'\d+\.\d+ \d', l) and t - .1 < float(l.split(' ', 1)[0]) < time.time()]
        for l in sorted([*('   ** ' + x for x in ev), *('      ' + x for x in its)], key=lambda x: x[6:20])[:44]: print(l[:620])
    tr.exists() and tr.stat().st_size > 3e6 and tr.unlink()
own.kill(); I and I.kill(); print('####', seed, {k: f'{right[k, True]} right, {right[k, False]} wrong' for k in dict.fromkeys(x for x, _ in right)}, f'{time.time() - t0:.0f} s')
