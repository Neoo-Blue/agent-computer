# files that the Finder shows in columns: found, chosen, moved, opened
import contextlib, io, os, pathlib, shutil, sys, time
os.environ['PC_ALONE'] = '1'
import pc; H = pc.H; E = pc.E; S = H.S; out = lambda *a: print(*a, file=sys.__stdout__, flush=True)
def quiet(*a, most=900):
    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        try: pc.main(list(a))
        except BaseException as x: print(type(x).__name__, str(x)[:300])
    return f.getvalue().replace('\n', ' / ')[:most]
def step(*a, most=500, rest=.5): t = time.time(); r = quiet(*a, most=most); out(f'   {time.time() - t:.1f} s  {" ".join(a)} -> {r}'); time.sleep(rest); return r
bad = []
def check(what, ok, more=''): out('ok  ' if ok else 'BAD ', what, '' if ok else more); ok or bad.append(what)
d = pathlib.Path('/tmp/colway'); shutil.rmtree(d, True); (d / 'inner box').mkdir(parents=True); [(d / f'{x}.txt').write_text(x) for x in ('alpha', 'beta', 'gamma', 'delta')]
m = pathlib.Path('/tmp/colmany'); shutil.rmtree(m, True); (m / 'zbox').mkdir(parents=True); [(m / f'f{i:03}.txt').write_text(str(i)) for i in range(140)]
board = lambda: quiet('clip')
step('open', str(d)); time.sleep(1); step('key', d.name, 'cmd+2'); time.sleep(1); r = step('see', d.name, most=1500); check('in the list a file is not called like the folder beside it', ' = beta.txt' not in r.replace('textfield:  = beta.txt', '').replace('|  = beta.txt', ''), r)
r = step('click', d.name, 'Applications'); t = [v['title'] for v in pc.windows()]; check('and that folder is still found', 'Applications' in t, (r, t)); step('open', str(d)); time.sleep(1); step('key', d.name, 'cmd+3'); time.sleep(1.5)
r = step('see', d.name, most=2600); check('the files are told as entries', 'option: ' in r and all(x + ' ' in r for x in ('alpha.txt', 'beta.txt', 'delta.txt', 'gamma.txt', 'inner box')) and 'textfield:  =' not in r and '= alpha.txt' not in r, r)
step('click', d.name, 'alpha.txt'); step('key', d.name, 'cmd+c'); b = board(); check('one is chosen', 'colway/alpha.txt' in b, b)
step('drag', d.name, 'beta.txt', 'inner box'); check('one is moved into a folder', (d / 'inner box/beta.txt').exists() and not (d / 'beta.txt').exists(), os.listdir(d))
step('double', d.name, 'gamma.txt'); time.sleep(1.5); t = [v['title'] for v in pc.windows()]; check('one is opened', any('gamma' in x for x in t), t); step('close', 'gamma.txt'); time.sleep(.6)
step('click', d.name, 'inner box'); t = [v['title'] for v in pc.windows()]; out('   windows now', t)
step('open', str(m)); time.sleep(1.5); r = step('see', m.name, most=900)
step('click', m.name, 'f120.txt'); step('key', m.name, 'cmd+c'); b = board(); check('one far down in a long column is chosen', 'colmany/f120.txt' in b, b)
step('drag', m.name, 'f131.txt', 'zbox'); check('one far down is moved', (m / 'zbox/f131.txt').exists() and not (m / 'f131.txt').exists())
step('click', m.name, 'f003.txt'); step('key', m.name, 'cmd+c'); b = board(); check('and back at the top', 'colmany/f003.txt' in b, b)
out('wrong:' if bad else 'all right', bad or ''); import subprocess; subprocess.run(['screencapture', '-x', '/tmp/cols.png']); os._exit(0)
