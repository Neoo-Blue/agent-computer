"""The slow half of a job: a language model that is listened to while it writes. It plans and puts right, the hands do the rest.

  m = Mind(guide)            starts it (a third of a second). GUIDE is what it is told once and for all
  m.say(text, picture)       a turn begins. What it is still writing is broken off first
  m.next(secs)               what came: ('line', text), ('end', why), ('stop', why). None when nothing came in that time
  m.cut()                    breaks off what it is writing, at once
  m.close()

It is the Claude Code of the person, unchanged, with their own sign-in: nothing here ever sees a password or a key. What it needs counts towards their plan like any other use of
it. It must never cost anything beside that: keys that are billed by use are taken out of its surroundings, and when it says that it is billed all the same, it is stopped ('stop')
and the person decides."""
import base64, json, os, queue, shutil, subprocess, sys, tempfile, threading, time

MODEL, EFFORT = 'opus', 'low'   # PC_TASK_MODEL and PC_TASK_EFFORT say otherwise
WITHOUT = 'pc task thinks with the Claude Code of this computer. As long as that cannot think, you give every step yourself: ~/.pc/bin/pc guide prints how'
BILLED = 'This would be billed by use, beside the plan. Not without the yes of the person. ' + WITHOUT

def program():
    p = os.environ.get('PC_CLAUDE') or shutil.which('claude') or next((q for q in (os.path.expanduser('~/.local/bin/claude' + ('.exe' if sys.platform == 'win32' else '')), os.environ.get('CLAUDE_CODE_EXECPATH')) if q and os.path.exists(q)), None)   # the last one: where the Claude Code lies that has called us. The one in its app stands on no path
    if not p: raise OSError('Claude Code is not installed, or not to be found')
    return p
def ready():
    """Is there somebody to think with, so that whole jobs can be given away here? On a Mac that has not been tried yet."""
    try: return sys.platform != 'darwin' and bool(program())
    except OSError: return False
def surroundings():
    """What the child gets to know: nothing of a Claude Code that may have called us, and no key that is billed by use."""
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith(('CLAUDE', 'ANTHROPIC')) or k.upper() == 'CLAUDE_CONFIG_DIR'}
    env.update(CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC='1', DISABLE_AUTOUPDATER='1'); return env

def tied(p):
    """The child ends with this process, however that one ends: also when it is killed in the middle of an answer."""
    if sys.platform != 'win32': return None
    import ctypes as C, struct
    K = C.WinDLL('kernel32'); K.CreateJobObjectW.restype = C.c_void_p; job = K.CreateJobObjectW(None, None); how = C.create_string_buffer(144); struct.pack_into('<I', how, 16, 0x2000)
    K.SetInformationJobObject(C.c_void_p(job), 9, how, 144); K.AssignProcessToJobObject(C.c_void_p(job), C.c_void_p(int(p._handle))); return lambda: K.CloseHandle(C.c_void_p(job))
class Mind:
    def __init__(s, guide, model=None, effort=None, log=None, note=None):
        """NOTE: a file in which it is noted that this sign-in belongs to a plan. Without that the first question waits until the account has been told, for no turn may be billed."""
        s.note = note; s.told = threading.Event(); s.q = queue.Queue(); s.log = log or (lambda *a: None); s.asked = s.ended = 0; s.cut_at = 0; s.dead = None; s.turns = []; s.lock = threading.Lock()
        s.room = tempfile.mkdtemp(prefix='pc-think-'); told = os.path.join(s.room, 'guide.txt'); empty = os.path.join(s.room, 'empty'); os.mkdir(empty)
        with open(told, 'w', encoding='utf-8') as f: f.write(guide)
        s.p = s.free = None; s.up = threading.Event()
        try: it = program()
        except OSError as e: s.dead = -1; s.halt(str(e)); s.told.set(); s.up.set(); return
        cmd, env = [it, '-p', '--input-format', 'stream-json', '--output-format', 'stream-json', '--verbose', '--include-partial-messages',
            '--model', model or os.environ.get('PC_TASK_MODEL') or MODEL, '--effort', effort or os.environ.get('PC_TASK_EFFORT') or EFFORT, '--tools', '', '--system-prompt-file', told,
            '--setting-sources', '', '--strict-mcp-config', '--disable-slash-commands', '--no-session-persistence', '--permission-prompts', 'none'], surroundings()
        threading.Thread(target=s.listen, args=(cmd, dict(cwd=empty, env=env)), daemon=True).start()   # Windows needs a third of a second to start it: the screen is looked at meanwhile
    def halt(s, why, at=None): s.q.put((at or time.perf_counter(), 'stop', why if WITHOUT in why else f'{why}{"" if why.endswith(".") else "."} {WITHOUT}'))   # there is no thinking any more: whoever asked hears how it goes without
    def listen(s, cmd, where):
        try: s.p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0), **where); s.free = tied(s.p)
        except OSError as e: s.dead = -1; s.halt(f'Claude Code cannot be started: {e}'); s.told.set(); return
        finally: s.up.set()
        s.send({'type': 'control_request', 'request_id': 'account', 'request': {'subtype': 'initialize'}}); s.hear()
    def account(s, a):
        """Whose sign-in is it? Known before the first question costs anything."""
        if a.get('apiKeySource') not in (None, 'none') or a.get('apiProvider') not in (None, 'firstParty'): s.halt(BILLED); s.note and os.path.exists(s.note) and os.remove(s.note)
        elif s.note and a:
            with open(s.note, 'w') as f: f.write('yes')
        s.told.set()
    def sure(s): return s.note and os.path.exists(s.note) and time.time() - os.path.getmtime(s.note) < 30 * 86400
    def hear(s):
        text = ''; born = None
        for raw in s.p.stdout:
            now = time.perf_counter()
            try: e = json.loads(raw)
            except ValueError: continue
            k = e.get('type'); live = s.ended + 1 != s.cut_at   # of a turn that was broken off nothing counts any more
            if k == 'control_response' and (e.get('response') or {}).get('request_id') == 'account': s.account(((e['response'].get('response') or {}).get('account')) or {})
            elif k == 'stream_event':
                d = e['event'].get('delta') or {}; new = d['text'] if d.get('type') == 'text_delta' else '\n' if text and e['event'].get('type') == 'content_block_stop' else ''   # an answer may come in several pieces with nothing between them: a remark and the order behind it stood in one line then, and were neither
                if not new: continue
                if born is None: born = now
                text += new
                while '\n' in text:
                    line, text = text.split('\n', 1)
                    if line.strip() and live: s.q.put((now, 'line', line.rstrip()))
            elif k == 'result':
                if text.strip() and live: s.q.put((now, 'line', text.rstrip()))
                u = e.get('usage') or {}; s.turns.append(dict(first=born and born - s.began, whole=now - s.began, read=u.get('cache_read_input_tokens', 0) + u.get('cache_creation_input_tokens', 0) + u.get('input_tokens', 0), wrote=u.get('output_tokens', 0), cut=not live))
                text = ''; born = None
                if e.get('is_error') and live and e.get('subtype') == 'success': s.halt(str(e.get('result') or 'the model gave no answer'), now)   # not signed in, limit reached, no connection
                elif live: s.q.put((now, 'end', e.get('subtype') or ''))   # nobody waits for the end of a turn that was broken off: coming late it would be taken for the end of the next one
                s.ended += 1   # only now: who hears that it is not busy any more finds all that it has written
            elif k == 'system' and e.get('subtype') == 'init':
                if e.get('apiKeySource') not in (None, 'none'): s.halt(BILLED, now)
            elif k == 'rate_limit_event':
                i = e.get('rate_limit_info') or {}; s.log('plan', i)
                if i.get('isUsingOverage'): s.halt(BILLED, now)
                elif i.get('status') == 'rejected': s.halt('The limit of the plan is reached' + (time.strftime(' until %H:%M', time.localtime(i['resetsAt'])) if i.get('resetsAt') else ''), now)
        s.dead = s.p.wait(); s.halt('the model has gone')
    def send(s, o):
        s.up.wait()
        if s.p is None: return   # it could not be started, and that has been said (listen)
        with s.lock:
            try: s.p.stdin.write((json.dumps(o) + '\n').encode()); s.p.stdin.flush()
            except (OSError, ValueError): s.halt('the model has gone')
    @property
    def busy(s): return s.asked > s.ended
    @property
    def more(s): return any(x[1] == 'line' for x in list(s.q.queue))   # lines that nobody has taken yet
    def say(s, text, picture=None):
        """PICTURE: a JPEG. Only one turn at a time, so that every line belongs to the question it answers."""
        if s.busy:
            s.cut(); end = time.perf_counter() + 5
            while s.busy and time.perf_counter() < end and s.dead is None: time.sleep(.002)
        if not s.asked and not s.sure(): s.told.wait(4)
        s.began = time.perf_counter()
        if s.clear(): return   # it has to stop: nothing more is asked of it, for each turn costs
        s.asked += 1
        parts = [{'type': 'image', 'source': {'type': 'base64', 'media_type': 'image/jpeg', 'data': base64.b64encode(p).decode()}} for p in ([picture] if isinstance(picture, bytes) else picture or [])]
        s.send({'type': 'user', 'message': {'role': 'user', 'content': parts + [{'type': 'text', 'text': text}]}, 'parent_tool_use_id': None})
    def clear(s):   # what is left of an older turn. A reason to stop stays
        kept = []
        while True:
            try: x = s.q.get_nowait()
            except queue.Empty: break
            if x[1] == 'stop': kept.append(x)
        for x in kept: s.q.put(x)
        return bool(kept)
    def next(s, secs=None):
        try: t, kind, what = s.q.get(timeout=secs) if secs is None or secs > 0 else s.q.get_nowait()
        except queue.Empty: return None
        return kind, what
    def cut(s):
        if s.busy and s.cut_at != s.asked: s.cut_at = s.asked; s.send({'type': 'control_request', 'request_id': f'cut{s.asked}', 'request': {'subtype': 'interrupt'}})
    def close(s):
        s.up.wait()
        if s.p is None: shutil.rmtree(s.room, ignore_errors=True); return
        try: s.p.stdin.close()
        except OSError: pass
        try: s.p.wait(1)
        except subprocess.TimeoutExpired: s.p.kill(); s.p.wait(5)
        s.free and s.free(); s.free = None
        shutil.rmtree(s.room, ignore_errors=True)
