import os, signal, subprocess, sys, time
import pc_net as N, pc_mac as S
def sh(*a): r = subprocess.run(a, capture_output=True, text=True); return (r.stdout + r.stderr).strip()
T0 = time.time()
def say(*a): print(f'{time.time() - T0:5.1f}', *a, flush=True)
def shot(n): sh('screencapture', '-x', f'pics/bar-{n}.png')
def name(p): return sh('ps', '-o', 'comm=', '-p', str(p)).split('/')[-1]
def who(note):
    try:
        S.KEYED[0] = None; S.LIST[0] = None; on = S.front_process(); e = S.several(S.app(P), ('AXFocusedWindow', 'AXFrontmost', 'AXFocusedUIElement')) or (None,) * 3; f = S.got(S.ALL, 'AXFocusedUIElement'); a = S.got(S.ALL, 'AXFocusedApplication')
        say(note, '| in front:', on, name(on), '| textedit', P, 'says', [S.number_on(e[0]) if isinstance(e[0], S.El) else e[0], e[1], S.got(e[2], 'AXRole') if isinstance(e[2], S.El) else e[2]], '| the system says', S.process_of(a) if isinstance(a, S.El) else a, S.got(f, 'AXRole') if isinstance(f, S.El) else f, '| front()', S.front(), 'keyed', S.keyed(P), '| top', [(w.h, w.app, w.title[:30], w.kind, w.box) for w in S.stack() if w.kind != 'dock'][:3])
    except Exception as x: say(note, 'WRONG', type(x).__name__, x)
def typed(w): r = sh('./pc', 'type', 'textedit', w)[:300]; time.sleep(.3); say('  type', w, '->', r, '| it holds', repr(sh('./pc', 'text', 'textedit')[-60:]))
open('/tmp/note.txt', 'w').write('one\n'); sh('open', '-a', 'TextEdit', '/tmp/note.txt'); time.sleep(4)
for _ in range(60):
    w = next((w for w in S.stack() if w.app == 'textedit' and w.kind == 'window'), None)
    if w: break
    time.sleep(.5)
else: say('no window of TextEdit', [(w.h, w.app, w.title, w.kind) for w in S.stack()]); shot('none'); sys.exit(1)
P, H = w.pid, w.h; who('before'); typed('A'); who('after A')
d = subprocess.Popen(['osascript', '-e', 'display dialog "a dialog of the system" with title "trial" buttons {"Stop"} giving up after 3000'], start_new_session=True); time.sleep(2.5); shot(0); who('dialog up'); typed('B'); shot(1); who('after B')
S.bring(H); who('bring'); S.bring(H, True); who('bring hard'); shot(2)
x, y = w.x + 200, w.y + 200; S.send([('move', x, y), ('button', 'left', 1), ('button', 'left', 0)]); time.sleep(.5); who('a click into it'); typed('C'); shot(3)
d.kill(); time.sleep(1); who('dialog gone'); typed('D'); shot(4)
b = N.Shown('Claude on Laptop'); time.sleep(3); who('the new bar'); shot(5); typed('E'); who('after E'); shot(6); say('the bar says', b.poll())
q = next((w for w in S.stack() if w.title == N.BAR or w.pid == b.p.pid), None); say('it lies at', q and (q.app, q.title, q.kind, q.box))
if q: S.send([('move', q.x + q.w - 32, q.y + q.t // 2), ('button', 'left', 1), ('button', 'left', 0)]); time.sleep(1); say('Stop pressed, the bar says', b.poll()); who('after Stop'); shot(7)
if b.poll() is None: b.kill()
b = N.Shown('Claude on Laptop'); time.sleep(2.5); say('a second one', b.poll()); b.kill(); time.sleep(1); who('after kill()'); shot(8); say('the bar says', b.poll())
r = subprocess.run([sys.executable, 'pc_net.py', 'bar', 'x'], capture_output=True, text=True, timeout=4) if '--err' in sys.argv else None
