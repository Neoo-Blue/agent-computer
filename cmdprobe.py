import ctypes, os, signal, struct, subprocess, sys, time
import pc_mac as S
T0 = time.time()
def say(*a): print(f'{time.time() - T0:6.1f}', *a, flush=True)
def sh(*a, **k): r = subprocess.run(a, capture_output=True, text=True, **k); return (r.stdout + r.stderr).strip()
open('/tmp/note.txt', 'w').write('one\n'); sh('open', '-a', 'TextEdit', '/tmp/note.txt'); time.sleep(4); w = next(w for w in S.stack() if w.app == 'textedit'); P, W = w.pid, w.h; S.learn(); S.needs()
F = next((s.pid for s in S.stack() if s.app == 'finder'), 0) or int(sh('pgrep', '-x', 'Finder') or 0)
def dialog(): d = subprocess.Popen(['osascript', '-e', 'display dialog "a dialog of the system" with title "trial" buttons {"Stop"} giving up after 60'], start_new_session=True); time.sleep(1.8); return d
def gone(d): os.killpg(d.pid, signal.SIGKILL); time.sleep(.8)
def holds(): f = S.got(S.app(P), 'AXFocusedUIElement'); return S.got(f, 'AXValue') if isinstance(f, S.El) else f
def running(p): return S.msg('NSRunningApplication', 'runningApplicationWithProcessIdentifier:', p, t=(S.INT,))
def owner():
    try: a = S.msg(S.msg('NSWorkspace', 'sharedWorkspace'), 'menuBarOwningApplication'); return S.msg(a, 'processIdentifier', r=S.INT) if a else None
    except Exception as e: return repr(e)[:60]
def paste_item():
    m = S.got(S.app(P), 'AXMenuBar')
    for b in S.got(m, 'AXChildren') or []:
        if S.got(b, 'AXTitle') == 'Edit':
            for menu in S.got(b, 'AXChildren') or []:
                for i in S.got(menu, 'AXChildren') or []:
                    if S.got(i, 'AXTitle') == 'Paste': return i
def state():
    S.KEYED[0] = None; S.LIST[0] = None; a = S.app(P); m, f = S.got(a, 'AXMainWindow'), S.got(a, 'AXFocusedWindow'); i = paste_item()
    return dict(front=int(S.front_process() == P), says=int(S.got(a, 'AXFrontmost') is True), main=S.number_on(m) if isinstance(m, S.El) else m, keyed=S.number_on(f) if isinstance(f, S.El) else f, menubar='it' if owner() == P else owner(), paste=S.got(i, 'AXEnabled') if i else None, active=S.msg(running(P), 'isActive', r=S.BOOL))
def number(p): n = (ctypes.c_uint32 * 2)(); S.AX.GetProcessForPID(p, n); return n
def first(p=None, h=None): S.SL._SLPSSetFrontProcessWithOptions(number(p or P), W if h is None else h, 0x200)
def told():
    b = bytearray(248); b[4], b[58], b[32:48], b[60:64] = 248, 16, b'\xff' * 16, struct.pack('<I', W)
    for b[8] in (1, 2): S.SL.SLPSPostEventRecordTo(number(P), bytes(b))
def click(x, y): S.send([('move', x, y), ('button', 'left', 1), ('button', 'left', 0)])
def v(): k = S.layout('v', True)[0]; c = S.code('cmd'); S.send([('key', c, 1), ('key', k, 1), ('key', k, 0), ('key', c, 0)])
def act(o): S.msg(running(P), 'activateWithOptions:', o, r=S.BOOL, t=(S.ULONG,))
WAYS = {'nothing (no dialog)': None, 'bring': lambda: S.bring(W), 'first': first, 'first, all windows': lambda: first(P, 0), 'first+told': lambda: (first(), told()), 'AXFrontmost': lambda: S.put(S.app(P), 'AXFrontmost', True), 'activate 0': lambda: act(0), 'activate 2': lambda: act(2), 'activate 3': lambda: act(3), 'open -a': lambda: sh('open', '-a', 'TextEdit'), 'by way of the Finder': lambda: (first(F, 0), time.sleep(.05), first()), 'bring, click on its title': lambda: (S.bring(W), time.sleep(.1), click(w.x + w.w // 2 + 90, w.y + 14))}
for name, way in WAYS.items():
    sh('pbcopy', input='P'); d = dialog() if way else None; had = holds(); way and way(); time.sleep(.4); a = state(); v(); time.sleep(.5); s = holds(); ok = s != had
    say(f'{name:26} cmd+v {"ARRIVED" if ok else "lost   "}', a)
    if not ok:
        i = paste_item(); r = S.do(i, 'AXPress') if i else None; time.sleep(.5); t = holds(); say(f'{"":26} pressed in the menu: {r}, {"ARRIVED" if t != s else "lost"}'); v(); time.sleep(.5); say(f'{"":26} cmd+v once more: {"ARRIVED" if holds() != t else "lost"}', state())
    if d: gone(d)
    click(w.x + 200, w.y + 200); time.sleep(.4)
# what a chord that is no word of a menu does, and one that the text field knows by itself
for name, keys in (('ctrl+k (the field itself)', ('ctrl', 'k')), ('cmd+b (a menu)', ('cmd', 'b')), ('cmd+left (the field itself)', ('cmd', 'left'))):
    d = dialog(); S.bring(W); time.sleep(.4); f = S.got(S.app(P), 'AXFocusedUIElement'); had = holds(), str(S.got(f, 'AXSelectedTextRange')); c = S.code(keys[0]); k = S.code(keys[1]) or S.layout(keys[1], True)[0]; S.send([('key', c, 1), ('key', k, 1), ('key', k, 0), ('key', c, 0)]); time.sleep(.5); say(name, had, '->', (holds(), str(S.got(f, 'AXSelectedTextRange')))); gone(d); click(w.x + 200, w.y + 200); time.sleep(.3)
