"""pc mcp: the same pc for an agent that has no shell on this computer, or keeps its shell away from the windows of the person, as a tool server of the Model Context Protocol (JSON, one message a line, on stdin and stdout).
Nothing here adds itself to an agent: the person writes it into the settings of theirs (docs/agents.md says where), and the agent asks before it uses a tool in the way it always does.
Two tools: guide (how to use pc) and pc (one command, with the lines that belong to it). A picture comes back as a picture."""
import json, os, pathlib, re, shlex, subprocess, sys, threading
import pc_go as G
SAYS = 'pc uses every program, game and web page on the computer of the person: it sees, clicks, types, drags, draws. Call the tool guide once before the first command.'
TOOLS = [{'name': 'guide', 'description': 'How to use the tool pc. Read it once before the first command: with it a whole job goes out in one call.', 'inputSchema': {'type': 'object', 'properties': {}}, 'annotations': {'readOnlyHint': True}},
    {'name': 'pc', 'description': 'Use any program, game or web page on this computer. COMMAND is what stands behind pc in the guide, such as: look word, study paint "draw a house", do, then do, py, web. LINES are the lines that belong to do, py, web, draw, in and again.', 'inputSchema': {'type': 'object', 'properties': {'command': {'type': 'string', 'description': 'for example: look word'}, 'lines': {'type': 'string', 'description': 'for do, py, web, draw, in, again: the steps or the program'}}, 'required': ['command']}, 'annotations': {'destructiveHint': True}}]
OPEN = {}  # what is being done: {the number of the request: the process that does it}
def words(command):  # as a shell would part them, but a path of Windows keeps its strokes
    s = shlex.shlex(command.strip(), posix=True); s.whitespace_split = True; s.commenters = ''; s.escape = ''; a = list(s); return a[1:] if a[:1] == ['pc'] else a
def called(n, command, lines='', env=None, begun=None):  # -> (did it work, what the agent gets to see). ENV, BEGUN: for somebody who calls from another computer (pc_net.py), and wants to know the process
    a = words(command)
    if not a: return False, [{'type': 'text', 'text': 'which command? The tool guide tells'}]
    if a[0] in G.ALONE or a[0] == 'mcp': return False, [{'type': 'text', 'text': f'pc {a[0]} is for the person, in a terminal of their own'}]
    p = subprocess.Popen([sys.executable, str(pathlib.Path(__file__).with_name('pc_go.py')), *a], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env={**(env or os.environ), 'PC_PICTURES': '1', 'PYTHONIOENCODING': 'utf-8'}, cwd=str(pathlib.Path.home()) if env else None, **({'creationflags': 0x08000000} if sys.platform == 'win32' else {})); OPEN[n] = p  # by the same way as from a shell: whoever ends it stops the work
    begun and begun(p)
    try: said = [x.decode('utf-8', 'replace').replace('\r\n', '\n') for x in p.communicate((lines or '').encode('utf-8'))]
    finally: OPEN.pop(n, None)
    pics = [{'type': 'image', 'mimeType': m[1], 'data': m[2]} for m in re.finditer(r'data:(image/\w+);base64,([A-Za-z0-9+/=]+)', said[0])]; text = '\n'.join(x for x in (re.sub(r'data:image/\w+;base64,[A-Za-z0-9+/=]+', '', x).strip() for x in said) if x)
    return p.returncode == 0, pics + ([{'type': 'text', 'text': text}] if text or not pics else [])
def guide(): t = next(f for f in (pathlib.Path(__file__).with_name('skill') / 'SKILL.md', pathlib.Path(os.environ.get('PC_HOME') or pathlib.Path.home() / '.pc') / 'app/SKILL.md') if f.is_file()).read_text('utf-8'); return 'Here the tool pc takes the place of the shell: COMMAND is what stands behind "pc", LINES is what stands between <<\'E\' and E.\n\n' + t.split('---', 2)[-1].strip()
def serve(does=None, cancel=None, computer=''):  # DOES(n, tool, command, lines), CANCEL(n): another COMPUTER in the network does it
    if not any(os.environ.get(k) for k in ('AGENT_SESSION_ID', 'CLAUDE_CODE_SESSION_ID')): os.environ['AGENT_SESSION_ID'] = f'mcp-{os.getpid()}'  # one of these for each agent: what one has begun is not taken up by another
    o = sys.stdout.buffer; lock, turn = threading.Lock(), threading.Lock()
    def send(m):
        with lock: o.write(json.dumps({'jsonrpc': '2.0', **m}).encode() + b'\n'); o.flush()
    def do(n, p):
        try:
            if p.get('name') == 'guide' and not does: ok, c = True, [{'type': 'text', 'text': guide()}]
            elif does and p.get('name') in ('guide', 'pc'): q = p.get('arguments') or {}; ok, c = does(n, p['name'], str(q.get('command') or ''), str(q.get('lines') or ''))
            elif p.get('name') == 'pc':
                q = p.get('arguments') or {}
                with turn: ok, c = called(n, str(q.get('command') or ''), str(q.get('lines') or ''))
            else: return send({'id': n, 'error': {'code': -32602, 'message': f'there is no tool {p.get("name")}'}})
            send({'id': n, 'result': {'content': c, 'isError': not ok}})
        except Exception as e: send({'id': n, 'result': {'content': [{'type': 'text', 'text': f'{type(e).__name__}: {e}'}], 'isError': True}})
    for l in sys.stdin.buffer:
        try: m = json.loads(l)
        except ValueError: continue
        n, k, p = m.get('id'), m.get('method'), m.get('params') or {}
        if k == 'initialize': send({'id': n, 'result': {'protocolVersion': p.get('protocolVersion') or '2025-06-18', 'capabilities': {'tools': {}}, 'serverInfo': {'name': f'pc-{computer}' if computer else 'pc', 'version': '1'}, 'instructions': SAYS + (f' This is the computer "{computer}", another one than the one you run on: files, programs and windows are those of that computer.' if computer else '')}})
        elif k == 'tools/list': send({'id': n, 'result': {'tools': TOOLS}})
        elif k == 'tools/call': threading.Thread(target=do, args=(n, p), daemon=True).start()
        elif k == 'ping': send({'id': n, 'result': {}})
        elif k == 'notifications/cancelled':  # the person has stopped it: the pc that is awake sees that nobody waits any more, and does nothing further
            if does: cancel(p.get('requestId'))
            elif q := OPEN.get(p.get('requestId')): q.kill()
        elif n is not None: send({'id': n, 'error': {'code': -32601, 'message': f'{k} is not known here'}})
