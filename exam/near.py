"""The end on this Mac: answers the questions that come from the computer of the exam with the Claude Code that is signed in here. Two command lines, always the same but for what stands in it as a sentence or a guide:
the one of the new core (no tools at all) and the one of the old way (an agent whose shell stands on the other computer). near.py URL WORDFILE SECONDS SOCK [LOGFOLDER]    sock: for commands to that computer (x.py)"""
import asyncio, base64, itertools, json, os, pathlib, shutil, socket, subprocess, sys, tempfile, threading, time
import websockets
from link import Link
HERE = pathlib.Path(__file__).resolve().parent; URL, WORD, SECS, SOCK = sys.argv[1], pathlib.Path(sys.argv[2]).read_text().strip(), float(sys.argv[3]), sys.argv[4]; LOG = pathlib.Path(sys.argv[5]) if len(sys.argv) > 5 else None; LOG and LOG.mkdir(parents=True, exist_ok=True)
CL = str(pathlib.Path.home() / '.local/bin/claude'); ENV = {k: os.environ[k] for k in ('HOME', 'PATH', 'USER', 'LANG', 'TMPDIR') if k in os.environ} | {'CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC': '1', 'DISABLE_AUTOUPDATER': '1', 'CLAUDE_CODE_DISABLE_CLAUDE_MDS': '1', 'CLAUDE_CODE_DISABLE_AUTO_MEMORY': '1'}
P = {}; W = {}; N = itertools.count(1); T0 = time.time(); STAMP = time.strftime('%d-%H%M%S'); PLAN = {}; note = lambda *a: print(time.strftime('%H:%M:%S'), *a, flush=True)
def keep(i, d): LOG and open(LOG / f'{STAMP}-{i}.jsonl', 'a').write(json.dumps({'at': round(time.time(), 2), **d}) + '\n')
def limits(l):  # how much of the plan is used
    if 'rate_limit_event' in l:
        try: d = json.loads(l).get('rate_limit_info') or {}; w = {k: v.get('utilization') for k, v in (d.get('unifiedWindows') or {}).items()}
        except ValueError: return
        if (d.get('status'), w) != PLAN.get('last'): PLAN['last'] = d.get('status'), w; note('plan', d.get('status'), w)
def think(i, st):
    room = tempfile.mkdtemp(prefix='relay-'); told = os.path.join(room, 'guide.txt'); empty = os.path.join(room, 'empty'); os.mkdir(empty); pathlib.Path(told).write_text(st['guide'], 'utf-8')
    m = st['model'] if st['model'] in ('opus', 'sonnet', 'haiku') else 'opus'; e = st['effort'] if st['effort'] in ('low', 'medium', 'high') else 'low'
    p = subprocess.Popen([CL, '-p', '--input-format', 'stream-json', '--output-format', 'stream-json', '--verbose', '--include-partial-messages', '--model', m, '--effort', e, '--tools', '', '--system-prompt-file', told,
        '--setting-sources', '', '--strict-mcp-config', '--disable-slash-commands', '--no-session-persistence', '--permission-prompts', 'none'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, cwd=empty, env=ENV, text=True, encoding='utf-8')
    P[i] = p; note(i, 'thinks', m, e)
    for l in p.stdout:
        L.send({'id': i, 'out': l}); limits(l)
        if '"type":"result"' in l: keep(i, {'out': json.loads(l)})
    L.send({'id': i, 'end': p.wait()}); note(i, 'ended', p.returncode); P.pop(i, None); shutil.rmtree(room, True)
def agent(i, st):  # the command line of test/task_run.py --old at e1b26ff. Added: no settings of the person here, the guide of the installed pc in a folder of its own, the shell over there, and what computer that is
    room = pathlib.Path(tempfile.mkdtemp(prefix='agent-')); own = room / '.claude/skills/use-this-computer'; [((own / n).parent.mkdir(parents=True, exist_ok=True), (own / n).write_bytes(t.encode())) for n, t in st['guide'].items() if '..' not in n and not n.startswith('/')]; about = (HERE.parent / 'about.txt').read_text()
    p = subprocess.Popen([CL, '-p', st['sentence'], '--model', 'opus', '--effort', 'low', '--allowedTools', 'Bash(pc *)', 'Skill', '--permission-prompts', 'none', '--no-session-persistence',
        '--setting-sources', 'project', '--strict-mcp-config', '--append-system-prompt', about, '--output-format', 'stream-json', '--verbose'], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, cwd=room, env=ENV | {'CLAUDE_CODE_SHELL_PREFIX': str(HERE / 'shell_'), 'NEAR_SOCK': SOCK}, text=True, encoding='utf-8')
    P[i] = p; note(i, 'an agent begins')
    for l in p.stdout:
        limits(l); e = json.loads(l) if l.startswith('{') else {}; keep(i, {'out': e})
        if e.get('type') == 'assistant':
            for c in e['message']['content']:
                if c.get('type') == 'text' and c['text'].strip(): L.send({'id': i, 'out': c['text'] + '\n'})
                elif c.get('type') == 'tool_use': L.send({'id': i, 'out': '> ' + str(c['input'].get('command') or c['input'])[:2000] + '\n'})
    L.send({'id': i, 'end': p.wait()}); note(i, 'ended', p.returncode); P.pop(i, None); shutil.rmtree(room, True)
def got(m):
    i = m['id']
    if i in W: W[i](m)
    elif 'think' in m or 'agent' in m:
        if 'agent' in m: keep(i, m)
        threading.Thread(target=think if 'think' in m else agent, args=(i, m.get('think') or m['agent']), daemon=True).start(); [time.sleep(.01) for _ in range(300) if i not in P]
    elif p := P.get(i):
        try:
            if 'in' in m: keep(i, m); p.stdin.write(m['in']); p.stdin.flush()
            elif 'eof' in m: p.stdin.close()
        except (OSError, ValueError, AttributeError): pass
        if 'gone' in m: p.terminate()
L = Link(got)
def client(c):  # one command to the other computer: a line of JSON with run, put or get
    f = c.makefile('rw', encoding='utf-8'); i = f'c{next(N)}'; done = threading.Event(); lock = threading.Lock()
    def back(m):
        with lock:
            try: f.write(json.dumps(m) + '\n'); f.flush()
            except (OSError, ValueError): pass
        if 'end' in m: done.set()
    W[i] = back
    try:
        for l in f:
            L.send({'id': i, **json.loads(l)})
            if '"more"' not in l or '"last"' in l: break
        done.wait()
    except (OSError, ValueError): pass
    W.pop(i, None); c.close()
def door():
    try: os.unlink(SOCK)
    except OSError: pass
    s = socket.socket(socket.AF_UNIX); s.bind(SOCK); os.chmod(SOCK, 0o600); s.listen(20)
    while True: threading.Thread(target=client, args=(s.accept()[0],), daemon=True).start()
async def main():
    L.loop = asyncio.get_running_loop(); L.wake = asyncio.Event(); threading.Thread(target=door, daemon=True).start(); wait = 1
    while time.time() < T0 + SECS:
        try:
            async with websockets.connect(URL, max_size=2 ** 25, compression=None, ping_interval=15, ping_timeout=40, open_timeout=20) as ws: await ws.send(json.dumps({'word': WORD})); note('the line stands'); wait = 1; await asyncio.wait_for(L.serve(ws), max(1, T0 + SECS - time.time()))
        except Exception as x: note('the line is gone:', type(x).__name__, str(x)[:160])
        await asyncio.sleep(wait); wait = min(wait * 1.5, 10)
    note('time is over'); [p.terminate() for p in list(P.values())]; os._exit(0)
asyncio.run(main())
