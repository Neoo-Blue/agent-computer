import os, signal, subprocess, sys, time
import pc_net as N, pc_mac as S
def sh(*a): r = subprocess.run(a, capture_output=True, text=True); return (r.stdout + r.stderr).strip()
T0 = time.time()
def say(*a): print(f'{time.time() - T0:5.1f}', *a, flush=True)
def now(what, n):
    S.forget and None; time.sleep(.2); sh('screencapture', '-x', f'pics/bar-{n}.png')
    say(what); say('   in front:', S.front(), '| windows:', [(w.app, w.title[:40], w.kind, w.box) for w in S.stack()][:6]); say('   osascript:', sh('pgrep', '-fl', 'osascript')[:300] or 'none')
open('/tmp/note.txt', 'w').write('one\n'); sh('open', '-a', 'TextEdit', '/tmp/note.txt'); time.sleep(4); now('before', 0)
b = N.Shown('Claude on Laptop'); time.sleep(3); now('the bar is up', 1)
say('typing while it is up:', sh('./pc', 'type', 'textedit', 'hello')[:400]); now('after typing', 2)
say('the bar says', b.poll()); b.kill(); time.sleep(2.5); now('2.5 s after kill()', 3); say('the bar says', b.poll())
sh('pkill', '-x', 'osascript'); time.sleep(1); now('osascript ended by hand', 4)
b = N.Shown('Claude on Laptop'); time.sleep(3); now('a second one', 5)
os.killpg(b.p.pid, signal.SIGKILL); time.sleep(1.5); now('1.5 s after its whole group was ended', 6)
say(sh('./pc', 'text', 'textedit')[:200])
