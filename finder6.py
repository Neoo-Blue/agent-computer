# why a click on a file in the Finder sometimes chooses nothing: small steps, cmd+c, or whether anybody asked what lies there
import contextlib, io, os, pathlib, subprocess, sys, time
os.environ['PC_ALONE'] = '1'
import pc; H = pc.H; E = pc.E; S = H.S; PICS = pathlib.Path(os.environ.get('PC_PICS', '/tmp/pics')); PICS.mkdir(exist_ok=True)
def folder():
    global w, h, o, name, bar
    d = pathlib.Path('/tmp/md') / f'six{time.time_ns() % 10 ** 8}'; (d / 'box').mkdir(parents=True); [(d / f'f{i:03}.txt').write_text(str(i)) for i in range(300)]; name = d.name; quiet('open', str(d)); time.sleep(1.5)
    w = pc.window(name); h = w['hwnd']; o = w['bounds']; bar = max((n for n in E.tree(h, full=True) if n['role'] == 'scrollbar'), key=lambda b: b['bounds']['x']); return d
def quiet(*a):
    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        try: pc.main(list(a))
        except BaseException as x: print(type(x).__name__, str(x)[:160])
    return f.getvalue().replace('\n', ' / ')[:170]
def tree(): return E.tree(h, full=True)
def file(n): return next((c for c in tree() if c['name'] == n and c['role'] == 'option'), None)
def chosen(): return [n['name'] for n in tree() if n['role'] == 'option' and 'selected' in n['states']]
def to(*vs):
    for v in vs: E.act(bar['ref_id'], 'set', repr(v)); time.sleep(.05); tree(); tree()
def click(n, ask=False, wait=0):
    c = file(n)
    if not c: return 'not told'
    b = c['bounds']; x, y = b['x'] + 32, b['y'] + 32; time.sleep(wait)
    if ask: E.hits(c['ref_id'], x, y); E.at(x, y)
    H.click(h, x, y); time.sleep(.6); r = chosen(); return f'{"ok " if r == [n] else "BAD"} at {(x, y)} chosen {r}'
small = (.5, .25, .125, .0625, .03125, .015625)
folder(); print('the folder', o)
for k in range(2):
    print('small steps, nobody asked   ', (to(.8125), to(*small), click('f007.txt'))[-1], flush=True)
    print('small steps, asked          ', (to(.8125), to(*small), click('f007.txt', True))[-1], flush=True)
    print('small steps, a second later ', (to(.8125), to(*small), click('f007.txt', False, 1))[-1], flush=True)
    print('one jump, nobody asked      ', (to(.8125), to(.015625), click('f007.txt'))[-1], flush=True)
    print('one jump down, nobody asked ', (to(.015625), to(.8125), click('f250.txt'))[-1], flush=True)
print('cmd+c', quiet('key', name, 'cmd+c')); 
for k in range(2):
    print('after cmd+c: small steps    ', (to(.8125), to(*small), click('f007.txt'))[-1], flush=True)
    print('after cmd+c: one jump down  ', (to(.8125), click('f250.txt'))[-1], flush=True)
print('clip', quiet('clip')); print('after clip: one jump         ', (to(.015625), click('f007.txt'))[-1], flush=True); print('and down                     ', (to(.8125), click('f250.txt'))[-1], flush=True)
print('-- through pc, a new folder'); folder()
for n in ('f250.txt', 'f007.txt', 'f120.txt', 'f030.txt', 'f280.txt', 'f003.txt'): r = quiet('click', name, n); time.sleep(.5); c = chosen(); print('ok ' if c == [n] else 'BAD', n, r, c, flush=True)
print('-- the same with cmd+c behind each'); folder()
for n in ('f250.txt', 'f007.txt', 'f120.txt', 'f030.txt', 'f280.txt', 'f003.txt'):
    r = quiet('click', name, n); time.sleep(.5); c = chosen(); print('ok ' if c == [n] else 'BAD', n, r, c, flush=True)
    if c != [n]:
        subprocess.run(['screencapture', '-x', str(PICS / f'bad-{n[:4]}.png')]); q = file(n); print('    it lies at', q and q['bounds'], '; a click once more:', click(n)); print('    and a second later:', click(n, wait=1)); quiet('key', name, 'escape'); print('    after escape:', click(n))
    print('      cmd+c:', quiet('key', name, 'cmd+c'))
