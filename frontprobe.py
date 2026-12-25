import os, signal, subprocess, sys, time, struct, ctypes
import pc_mac as S
T0 = time.time()
def say(*a): print(f'{time.time() - T0:5.1f}', *a, flush=True)
def sh(*a): r = subprocess.run(a, capture_output=True, text=True); return (r.stdout + r.stderr).strip()
open('/tmp/note.txt', 'w').write('one\n'); sh('open', '-a', 'TextEdit', '/tmp/note.txt'); time.sleep(4); w = next(w for w in S.stack() if w.app == 'textedit'); P, W = w.pid, w.h; S.learn()
def dialog(): d = subprocess.Popen(['osascript', '-e', 'display dialog "a dialog of the system" with title "trial" buttons {"Stop"} giving up after 60'], start_new_session=True); time.sleep(2); return d
def gone(d): os.killpg(d.pid, signal.SIGKILL); time.sleep(1)
def holds():
    f = S.got(S.app(P), 'AXFocusedUIElement'); return S.got(f, 'AXValue') if isinstance(f, S.El) else f
def state():
    S.KEYED[0] = None; S.LIST[0] = None
    try: return int(S.front_process() == P), int(S.got(S.app(P), 'AXFrontmost') is True), int(S.front() == W)
    except Exception as e: return type(e).__name__,
def watch(t, secs=2.5):
    out = []; end = t + secs
    while time.monotonic() < end:
        s = state()
        if not out or out[-1][1] != s: out.append((round((time.monotonic() - t) * 1000), s))
        time.sleep(.01)
    return out
def number(): n = (ctypes.c_uint32 * 2)(); S.AX.GetProcessForPID(P, n); return n
def first(): S.SL._SLPSSetFrontProcessWithOptions(number(), W, 0x200)
def told():
    b = bytearray(248); b[4], b[58], b[32:48], b[60:64] = 248, 16, b'\xff' * 16, struct.pack('<I', W)
    for b[8] in (1, 2): S.SL.SLPSPostEventRecordTo(number(), bytes(b))
def frontmost(): S.put(S.app(P), 'AXFrontmost', True)
def app_(): S.needs(); S.msg(S.msg('NSRunningApplication', 'runningApplicationWithProcessIdentifier:', P, t=(S.INT,)), 'activateWithOptions:', 2, r=S.BOOL, t=(S.ULONG,))
def letter(c): k = S.layout(c, True)[0]; S.send([('key', k, 1), ('key', k, 0)])
WAYS = {'bring': lambda: S.bring(W), 'first': first, 'first+told': lambda: (first(), told()), 'first+frontmost': lambda: (first(), frontmost()), 'frontmost': frontmost, 'app': app_, 'first+told+frontmost': lambda: (first(), told(), frontmost())}
say('at rest', state(), repr(holds()))
for name, way in WAYS.items():
    for k in range(2):
        S.DEAF.clear(); d = dialog(); a = state(); t = time.monotonic(); way(); took = round((time.monotonic() - t) * 1000); say(f'{name:22} before {a}, took {took} ms:', watch(t)); gone(d)
for name, way in WAYS.items():
    S.DEAF.clear(); d = dialog(); had = holds(); way(); letter('x'); time.sleep(.6); s = holds(); say(f'{name:22} a letter at once: {"ARRIVED" if s != had else "lost"}', repr(s)[:60], state()); letter('y'); time.sleep(.4); say(f'{"":22} and another: {"ARRIVED" if holds() != s else "lost"}'); gone(d); S.bring(W); time.sleep(.5)
for k in range(2):
    d = dialog(); t = time.time(); r = sh('./pc', 'type', 'textedit', 'B'); say(f'pc type beside it, {time.time() - t:.1f} s:', r[:200]); gone(d); time.sleep(.5)
