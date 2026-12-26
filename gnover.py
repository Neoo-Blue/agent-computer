# the first program after signing in: does it come out of the overview?
import contextlib, io, os, sys, time
sys.path.insert(0, '/src'); os.environ['PC_ALONE'] = '1'
import pc; H = pc.H; S = H.S
out = lambda *a: print(f'      {time.time() % 1000:8.3f}', *a, file=sys.__stdout__, flush=True)
def quiet(*a):
    f = io.StringIO(); t = time.time(); out('>>', *a)
    with contextlib.redirect_stdout(f):
        try: pc.main(list(a))
        except BaseException as x: print(type(x).__name__, str(x)[:300])
    out('<<', f'{time.time() - t:.2f} s', f.getvalue().replace('\n', ' / ')[:200])
bring = S.bring
def told(h, hard=False): out('bring', h % 1000, hard); r = bring(h, hard); out('brought, in front:', S.front() % 1000); return r
S.bring = told; front = H.front
def fronts(h, *a, **k):
    try: r = front(h, *a, **k); out('front', h and h % 1000, '->', r and r % 1000, 'S.front', S.front() % 1000); return r
    except pc.Fail as x: out('front', h, 'Fail', x); raise
H.front = fronts; app = 'gnome-text-editor'
send_ = S.send
def sent(events):
    e = list(events); out('send', len(e), e[:2], e[-1:], 'pointer', S.pointer()); return send_(e)
S.send = sent
quiet('open', app); time.sleep(1.5); quiet('type', app, 'Good morning'); time.sleep(.5); quiet('click', app, 'Save As...'); time.sleep(1.5); out([(w['app_name'], w['title']) for w in pc.windows()])
