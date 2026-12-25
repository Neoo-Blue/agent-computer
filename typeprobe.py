import os, signal, subprocess, sys, time
os.environ['PC_ALONE'] = '1'
import pc; H = pc.H; E = pc.E; S = H.S
T0 = time.time(); DEEP = [0]
def say(*a): print(f'{time.time() - T0:6.2f}', '  ' * DEEP[0], *a, flush=True)
def sh(*a, **k): r = subprocess.run(a, capture_output=True, text=True, **k); return (r.stdout + r.stderr).strip()
open('/tmp/note.txt', 'w').write('one\n'); sh('open', '-a', 'TextEdit', '/tmp/note.txt'); time.sleep(4); w = next(w for w in S.stack() if w.app == 'textedit'); P, W = w.pid, w.h; S.learn()
def dialog(): d = subprocess.Popen(['osascript', '-e', 'display dialog "a dialog of the system" with title "trial" buttons {"Stop"} giving up after 60'], start_new_session=True); time.sleep(2); return d
def gone(d): os.killpg(d.pid, signal.SIGKILL); time.sleep(1)
def holds(): f = S.got(S.app(P), 'AXFocusedUIElement'); return S.got(f, 'AXValue') if isinstance(f, S.El) else f
def state():
    S.KEYED[0] = None; S.LIST[0] = None
    try: return int(S.front_process() == P), int(S.got(S.app(P), 'AXFrontmost') is True), int(S.front() == W)
    except Exception as e: return type(e).__name__,
def log(name, f):
    def g(*a, **k):
        t = time.monotonic(); DEEP[0] += 1
        try: r = f(*a, **k); out = repr(r)[:140]; return r
        except BaseException as e: out = 'RAISED ' + repr(e)[:200]; raise
        finally: DEEP[0] -= 1; say(name, repr(a)[:150], '->', out, f'{(time.monotonic() - t) * 1000:.0f} ms', state())
    return g
def v(): k = S.layout('v', True)[0]; c = S.code('cmd'); S.send([('key', c, 1), ('key', k, 1), ('key', k, 0), ('key', c, 0)])
for wait in (0, .1, .3, 1):
    sh('pbcopy', input=f'P{wait} '); d = dialog(); S.bring(W); time.sleep(wait); had = holds(); v(); time.sleep(.8); s = holds(); say(f'cmd+v {wait} s after bring:', 'ARRIVED' if s != had else 'lost', repr(s)[:60], state()); gone(d); S.bring(W); time.sleep(.5)
for k in range(4):
    sh('pbcopy', input=f'X{k} '); d = dialog(); had = holds(); S.bring(W); v(); time.sleep(.6); s = holds(); say('cmd+v right after bring, once more:', 'ARRIVED' if s != had else 'lost', state()); gone(d); S.bring(W); time.sleep(.3)
sh('pbcopy', input='Q '); d = dialog(); S.bring(W); had = holds(); H.press(W, 'ctrl+v'); time.sleep(.8); s = holds(); say('H.press ctrl+v after bring:', 'ARRIVED' if s != had else 'lost', repr(s)[:60]); gone(d); S.bring(W); time.sleep(.5)
d = dialog(); had = holds(); r = H.paste(W, 'R '); time.sleep(.5); s = holds(); say('H.paste:', r, 'ARRIVED' if s != had else 'lost', repr(s)[:60]); gone(d); S.bring(W); time.sleep(.5)
for m, names in ((H, ('front', 'press', 'paste', 'signs', 'settle', 'polite', 'shut', 'corrects')), (S, ('bring', 'send', 'lay', 'handed', 'focused')), (E, ('focused', 'text_of')), (pc, ('cursor', 'window', 'takes_place', 'nowhere', 'sheet'))):
    for n in names:
        if hasattr(m, n): setattr(m, n, log(n, getattr(m, n)))
for k in range(2):
    d = dialog(); say('--- pc type textedit B', repr(holds())[:60], state())
    try: pc.main(['type', 'textedit', 'B'])
    except BaseException as e: say('ENDED', type(e).__name__, str(e)[:200])
    say('--- it holds', repr(holds())[:60]); gone(d); time.sleep(.5)
