"""The end on the computer of the exam: connects outwards to a meeting point (EXAM_DOOR, its address), and does what the computer says where somebody is signed in. Who does not know the word whose SHA-256 is DOOR is not listened to.
far.py PORT DOOR    PORT: where the stand-ins of Claude Code (standin.py) report. Nothing here knows a sign-in."""
import asyncio, base64, hashlib, hmac, itertools, json, os, pathlib, socket, subprocess, sys, threading, time
import websockets
from link import Link
PORT, DOOR = int(sys.argv[1]), sys.argv[2]; WIN = os.name == 'nt'; C = {}; P = {}; N = itertools.count(1); T0 = time.time()
note = lambda *a: print(f'{time.time() - T0:8.2f}', *a, flush=True)
BASH = next((p for p in (r'C:\Program Files\Git\bin\bash.exe',) if os.path.exists(p)), 'bash')
def run(i, m):  # a command, as the shell of an agent would run it: what it says goes into a file, and from there back
    folder = pathlib.Path(m.get('folder') or pathlib.Path.home() / 'agent'); (folder / 'tasks').mkdir(parents=True, exist_ok=True); f = folder / 'tasks' / f'{i}.output'.replace(':', '-'); env = {**os.environ, **(m.get('env') or {})}
    cmd = [BASH, '-c', m['run']] if m.get('shell', 'bash') == 'bash' else ['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-Command', m['run']] if m['shell'] == 'ps' else [sys.executable, '-u', '-X', 'utf8', '-c', m['run']]
    with open(f, 'wb') as o:
        try: p = subprocess.Popen(cmd, stdin=subprocess.PIPE if m.get('stdin') is not None else subprocess.DEVNULL, stdout=o, stderr=subprocess.STDOUT, env=env, cwd=m.get('cwd') or str(folder)); P[i] = p
        except OSError as x: L.send({'id': i, 'out': base64.b64encode(str(x).encode()).decode()}); L.send({'id': i, 'end': 127}); return
        if m.get('stdin') is not None:
            try: p.stdin.write(m['stdin'].encode()); p.stdin.close()
            except OSError: pass
        try: code = p.wait(m.get('timeout') or 600)
        except subprocess.TimeoutExpired: subprocess.run(['taskkill', '/T', '/F', '/PID', str(p.pid)], capture_output=True) if WIN else p.kill(); code = 124
    d = f.read_bytes(); P.pop(i, None)
    for k in range(0, len(d), 600000): L.send({'id': i, 'out': base64.b64encode(d[k:k + 600000]).decode()})
    L.send({'id': i, 'end': code}); f.unlink(missing_ok=True)
def got(m):
    i = m.get('id')
    if 'run' in m: threading.Thread(target=run, args=(i, m), daemon=True).start()
    elif 'put' in m:
        p = pathlib.Path(os.path.expandvars(os.path.expanduser(m['put']))); p.parent.mkdir(parents=True, exist_ok=True)
        with open(p, 'ab' if m.get('more') else 'wb') as f: f.write(base64.b64decode(m['data']))
        if m.get('last'): L.send({'id': i, 'end': 0})
    elif 'get' in m:
        try:
            d = pathlib.Path(os.path.expandvars(os.path.expanduser(m['get']))).read_bytes()
            for k in range(0, len(d), 600000): L.send({'id': i, 'out': base64.b64encode(d[k:k + 600000]).decode()})
            L.send({'id': i, 'end': 0})
        except OSError as x: L.send({'id': i, 'out': base64.b64encode(str(x).encode()).decode()}); L.send({'id': i, 'end': 1})
    elif i in C:  # for a stand-in of Claude Code
        try: C[i].sendall((json.dumps(m) + '\n').encode())
        except OSError: pass
L = Link(got)
def standin(c):  # what a stand-in says goes to the other end, and what comes from there to it
    i = f'm{next(N)}'; C[i] = c; c.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1); f = c.makefile('r', encoding='utf-8'); note(i, 'asks')
    try:
        for l in f: L.send({'id': i, **json.loads(l)})
    except (OSError, ValueError): pass
    L.send({'id': i, 'gone': 1}); note(i, 'has gone'); C.pop(i, None); c.close()
def door():
    s = socket.socket(); s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1); s.bind((os.environ.get('FAR_BIND', '127.0.0.1'), PORT)); s.listen(20)
    while True: threading.Thread(target=standin, args=(s.accept()[0],), daemon=True).start()
async def main():
    L.loop = asyncio.get_running_loop(); L.wake = asyncio.Event(); threading.Thread(target=door, daemon=True).start(); note('stands')
    while not os.path.exists(r'C:\exam\done' if WIN else '/tmp/exam-done'):
        try:
            async with websockets.connect(os.environ['EXAM_DOOR'], max_size=2 ** 25, compression=None, ping_interval=15, ping_timeout=40, open_timeout=20) as ws:
                word = json.loads(await ws.recv()).get('word', '')
                if hmac.compare_digest(hashlib.sha256(word.encode()).hexdigest(), DOOR): note('the other end is here'); await L.serve(ws)
                else: note('somebody without the word'); await asyncio.sleep(5)
        except Exception as x: note('the line is gone:', type(x).__name__)
        await asyncio.sleep(1)
asyncio.run(main())
