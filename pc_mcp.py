"""pc mcp: the same pc for an agent that has no shell on this computer, or keeps its shell away from the windows of the person, as a tool server of the Model Context Protocol (JSON, one message a line, on stdin and stdout).
Nothing here adds itself to an agent: the person writes it into the settings of theirs (docs/agents.md says where), and the agent asks before it uses a tool in the way it always does.
Two tools: guide (how to use pc) and pc (one command, with the lines that belong to it). A picture comes back as a picture."""
import json, os, pathlib, re, shlex, subprocess, sys, threading
import pc_go as G
SAYS = ('pc uses every program, game and web page on the computer of the person: it sees, clicks, types, drags, draws. Call the tool guide once before the first command.',
    'pc does whole jobs in any program, game or web page on the computer of the person. Give the whole job to the tool pc at once, with the command task: nothing has to be read or looked at before it.')   # without and with somebody who thinks here (pc_think)
def tools(quick):
    does = 'Do a whole job on this computer, in any program, game or web page, a game as well as a letter. COMMAND: task. LINES: the whole job in the words of the person, with all that it needs from your conversation (names, values, whole paths, the text to be written); what they have ordered is done without another question. Nothing has to be read or looked at before it. When the answer ends with STILL AT WORK, call COMMAND: go at once, and again until it is done; with QUESTION: go "the answer". COMMAND: look screen shows a picture.' if quick else 'Use any program, game or web page on this computer. COMMAND is what stands behind pc in the guide, such as: look word, study paint "draw a house", do, then do, py, web. LINES are the lines that belong to do, py, web, draw, in and again.'
    read = 'More about the tool pc. Not needed for a job: give that to pc at once.' if quick else 'How to use the tool pc. Read it once before the first command: with it a whole job goes out in one call.'
    return [{'name': 'pc', 'description': does, 'inputSchema': {'type': 'object', 'properties': {'command': {'type': 'string', 'description': 'for example: ' + ('task' if quick else 'look word')}, 'lines': {'type': 'string', 'description': ('for task: the whole job. ' if quick else '') + 'For do, py, web, draw, in, again: the steps or the program'}}, 'required': ['command']}, 'annotations': {'destructiveHint': True}},
        {'name': 'guide', 'description': read, 'inputSchema': {'type': 'object', 'properties': {}}, 'annotations': {'readOnlyHint': True}}]
OPEN = {}  # what is being done: {the number of the request: the process that does it}
def words(command):  # as a shell would part them, but a path of Windows keeps its strokes
    s = shlex.shlex(command.strip(), posix=True); s.whitespace_split = True; s.commenters = ''; s.escape = ''; a = list(s); return a[1:] if a and re.split(r'[\\/]', a[0])[-1] in ('pc', 'pc.exe') else a   # also as the guide writes it, with its whole path
def called(n, command, lines=''):  # -> (did it work, what the agent gets to see)
    a = words(command)
    if not a: return False, [{'type': 'text', 'text': 'which command? The tool guide tells'}]
    if a[0] in G.ALONE or a[0] == 'mcp': return False, [{'type': 'text', 'text': f'pc {a[0]} is for the person, in a terminal of their own'}]
    p = subprocess.Popen([sys.executable, str(pathlib.Path(__file__).with_name('pc_go.py')), *a], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env={'PC_TASK_WAIT': '45', **os.environ, 'PC_PICTURES': '1', 'PYTHONIOENCODING': 'utf-8'}, **({'creationflags': 0x08000000} if sys.platform == 'win32' else {})); OPEN[n] = p  # by the same way as from a shell: whoever ends it stops the work
    try: said = [x.decode('utf-8', 'replace').replace('\r\n', '\n') for x in p.communicate((lines or '').encode('utf-8'))]
    finally: OPEN.pop(n, None)
    pics = [{'type': 'image', 'mimeType': m[1], 'data': m[2]} for m in re.finditer(r'data:(image/\w+);base64,([A-Za-z0-9+/=]+)', said[0])]; text = '\n'.join(x for x in (re.sub(r'data:image/\w+;base64,[A-Za-z0-9+/=]+', '', x).strip() for x in said) if x)
    return p.returncode == 0, pics + ([{'type': 'text', 'text': text}] if text or not pics else [])
def guide(quick=False):
    t = next(f for n in (['SKILL.md'] if quick else []) + ['steps.md'] for f in (pathlib.Path(__file__).with_name('skill') / n, pathlib.Path(os.environ.get('PC_HOME') or pathlib.Path.home() / '.pc') / 'app' / n) if f.is_file()).read_text('utf-8')
    return 'Here the tool pc takes the place of the shell: COMMAND is what stands behind "pc", LINES is what stands between <<\'E\' and E, or <<\'JOB\' and JOB.\n\n' + t.split('---', 2)[-1].strip()
def serve():
    import pc_think; quick = pc_think.ready()
    if not any(os.environ.get(k) for k in ('AGENT_SESSION_ID', 'CLAUDE_CODE_SESSION_ID')): os.environ['AGENT_SESSION_ID'] = f'mcp-{os.getpid()}'  # one of these for each agent: what one has begun is not taken up by another
    o = sys.stdout.buffer; lock, turn = threading.Lock(), threading.Lock()
    def send(m):
        with lock: o.write(json.dumps({'jsonrpc': '2.0', **m}).encode() + b'\n'); o.flush()
    def do(n, p):
        try:
            if p.get('name') == 'guide': ok, c = True, [{'type': 'text', 'text': guide(quick)}]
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
        if k == 'initialize': send({'id': n, 'result': {'protocolVersion': p.get('protocolVersion') or '2025-06-18', 'capabilities': {'tools': {}}, 'serverInfo': {'name': 'pc', 'version': '1'}, 'instructions': SAYS[quick]}})
        elif k == 'tools/list': send({'id': n, 'result': {'tools': tools(quick)}})
        elif k == 'tools/call': threading.Thread(target=do, args=(n, p), daemon=True).start()
        elif k == 'ping': send({'id': n, 'result': {}})
        elif k == 'notifications/cancelled':  # the person has stopped it: the pc that is awake sees that nobody waits any more, and does nothing further
            if q := OPEN.get(p.get('requestId')): q.kill()
        elif n is not None: send({'id': n, 'error': {'code': -32601, 'message': f'{k} is not known here'}})
