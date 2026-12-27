"""The pc command. A pc that is already awake in the background does the work, so nothing has to be loaded and every call starts at once.
Nobody there yet: this one does it alone, and wakes one for the next time. Only what Python has loaded anyway is used here: every import would cost more than the whole way there and back."""
import os, sys
HERE = os.path.dirname(os.path.realpath(__file__)); ALONE = ('agent', 'agents', 'update', 'serve', 'admin')  # these start programs of their own, or replace this one. The real folder: Python itself follows links when it loads a module, and the one that is awake would listen at another door
def door(admin=False):
    if sys.platform != 'win32':  # a socket in the folder of pc, which only this person may enter. One for each screen, and for each copy of the program
        import binascii; return os.path.join(os.environ.get('PC_HOME') or os.path.expanduser('~/.pc'), 'run', '%08x' % binascii.crc32(f"{HERE} {os.environ.get('DISPLAY', '')}".encode()))
    return r'\\.\pipe\pc-' + ('admin-' + ''.join(c for c in os.environ.get('USERNAME', '') if c.isalnum()) if admin else ''.join(c for c in os.environ.get('USERNAME', '') + '-' + os.path.normcase(os.environ.get('PC_HOME') or HERE) if c.isalnum() or c == '-')[-120:])  # the second one runs as administrator and is only there after "pc admin on"
def state(): return '-'.join(str(os.stat(os.path.join(HERE, f)).st_mtime_ns) for f in sorted(os.listdir(HERE)) if f.startswith('pc') and f.endswith('.py'))  # another version than the one that is awake
class Busy(Exception): pass
def out_file():  # which file the output goes into
    if sys.platform == 'win32':
        import ctypes, msvcrt; b = ctypes.create_unicode_buffer(1024); f = ctypes.WinDLL('kernel32').GetFinalPathNameByHandleW; f.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_uint, ctypes.c_uint]
        return b.value if 0 < f(msvcrt.get_osfhandle(1), b, 1024, 0) < 1024 else ''
    if sys.platform == 'darwin': import fcntl; return fcntl.fcntl(1, 50, bytes(1024)).split(b'\0')[0].decode()  # F_GETPATH
    return os.readlink('/proc/self/fd/1')
def eyes(a, text):  # Claude Code takes a command whose whole output is a picture for a picture. Only when it goes into the file of Claude Code itself: any other file belongs to somebody who wants the words. What commands before this one have printed in the same call would stand before it: it goes into the picture instead
    os.environ['PC_SEES'] = os.environ['PC_BEFORE'] = ''
    if not (a[:1] in (['look'], ['do'], ['play'], ['tour']) or a[:1] in (['py'], ['web']) and any(w in (text or b'look(') for w in (b'look(', b'show('))): return
    if os.environ.get('PC_PICTURES'): os.environ['PC_SEES'] = '1'; return  # pc mcp hands a picture on as a picture
    if not os.environ.get('CLAUDECODE'): return
    try:
        o = os.fstat(1)
        if o.st_mode & 0o170000 != 0o100000 or o.st_size > 30000: return
        p = out_file(); q = p.replace('\\', '/').split('/')
        if len(q) < 3 or q[-2] != 'tasks' or not q[-1].endswith('.output'): return
        if o.st_size:
            with open(p, 'rb') as g: d = g.read()
            if b'data:image/' in d: return
            os.environ['PC_BEFORE'] = d.decode('utf-8', 'replace').replace('\x1e', ' ').replace('\x1f', ' ').replace('\0', '')
        os.environ['PC_SEES'] = '1'
    except (OSError, AttributeError, ValueError): pass
def alone_on_it():  # and is taken away where it stood, so that nothing but the picture is there
    if os.environ.get('PC_BEFORE'):
        try: os.ftruncate(1, 0); os.lseek(1, 0, 0)
        except OSError: pass
def knock(tries=1500, admin=False):  # it does one thing after the other: while it works for somebody else, wait
    import time
    for i in range(tries):
        try:
            if sys.platform == 'win32': return open(door(admin), 'r+b', 0)
            import _socket; k = _socket.socket(_socket.AF_UNIX, _socket.SOCK_STREAM); k.connect(door()); return open(k.detach(), 'r+b', 0)
        except (FileNotFoundError, PermissionError, ConnectionRefusedError): return None  # nobody there, or one with other rights
        except OSError: time.sleep(.02)
    raise Busy('pc is busy with another job. Nothing was done; try again when that is over')
UNSEEN = """This command runs on a desktop that nobody sees: the agent keeps its commands apart from the windows of the person, as Antigravity and the sandbox of Codex do on Windows. There is no window here, so nothing was done.
Only the person can change that, and it is for them to decide. Tell them that this page says what there is to be set: https://github.com/Neoo-Blue/agent-computer/blob/main/docs/agents.md"""
def hidden():  # is this such a desktop?
    if sys.platform != 'win32': return False
    import ctypes; U, K = ctypes.WinDLL('user32'), ctypes.WinDLL('kernel32'); U.GetThreadDesktop.restype = ctypes.c_void_p; b = ctypes.create_unicode_buffer(256)
    return bool(U.GetUserObjectInformationW(ctypes.c_void_p(U.GetThreadDesktop(K.GetCurrentThreadId())), 2, b, 512, None)) and b.value.lower() != 'default'
def told(secs=1.5, rest=20):  # what is written to this call. Many who start a program leave a line open on which nothing is ever said: a call that can do without does not wait for it
    import threading; got = []
    def hear():
        while x := os.read(0, 65536): got.append(x)
    t = threading.Thread(target=hear, daemon=True); t.start(); t.join(secs)
    if got: t.join(rest)
    return b''.join(got)
def reads(b):  # does this command take lines from stdin? What is to be done is read before the line is taken: whoever writes it may need pc too
    return bool(b) and (b[0] in ('web', 'py', 'in') or b[0] == 'again' and not (sys.stdin and sys.stdin.isatty()) or b[0] in ('do', 'task') and len(b) < 2 or b[0] == 'draw' and all(x.startswith(('size=', 'save=', 'place=')) for x in b[2:]))
def start():
    if sys.argv[1:2] == ['mcp']: import pc_mcp; return pc_mcp.serve()
    os.environ['PC_UP'] = str(os.getppid())
    os.environ['PC_CALLER'] = str(os.getpid())  # by this pc task knows the window of whoever has called it, and leaves that one alone
    a = sys.argv[1:]; b = a[1:] if a[:1] == ['then'] else a; alone = not a or a[0] in ALONE or os.environ.get('PC_ALONE') or os.environ.get('PC_NATIVE') == 'off'; text = None
    asks = b[1:] in (['-h'], ['--help'])  # what a command does: nothing is read for that
    if asks: a = b
    if not alone and not asks and reads(b):
        text = b'' if not sys.stdin else told() if b[0] == 'again' else told(30, None)
        if not text.strip() and b[0] in ('web', 'py', 'in', 'do', 'task') and b[1:2] != ['rest']: print(f"nothing came on stdin: pc {b[0]}{' blender' if b[0] == 'in' else ''} <<'E', the lines, and E. What it can do: pc {b[0]} --help", file=sys.stderr); sys.exit(2)
        if text[:2] in (b'\xff\xfe', b'\xfe\xff'): text = text.decode('utf-16').encode()
    eyes(a, text)
    try: f = None if alone else knock()
    except Busy as e: print(e, file=sys.stderr); sys.exit(1)  # two of them would type on one keyboard
    if not f and not alone and a[:1] != ['sleep'] and hidden(): print(UNSEEN, file=sys.stderr); sys.exit(1)
    if not f and a[:1] == ['then'] and not alone:  # somebody has to be there who does it after this call has ended
        import pc, time; pc.wake_one()
        for _ in range(250):
            if f := knock(): break
            time.sleep(.02)
    if f: hand_over(f, a, text)
    if a[:1] == ['sleep']: return
    if a[:1] == ['then'] and a[1:]: sys.argv[1:2] = []  # nobody can stay awake here: then it is done right now
    import pc; return pc.start(text)  # nobody there, or one of another version, which goes to sleep: this one does the work
def hand_over(f, a, text):  # comes back only when that one is of another version
    shut = []
    def hear(k, d):  # what it prints. Somebody may want only the first lines (| head): the work goes on all the same
        o = sys.stdout if k == b'o' else sys.stderr
        if k == b'o' and d[:11] == b'data:image/': alone_on_it()
        try: k in shut or (o.buffer.write(d), o.buffer.flush())
        except OSError: shut.append(k)
    try:
        code = talk(f, a, text, hear)
        if code is None: return
        os._exit(code)
    except (EOFError, OSError): print('pc stopped in the middle of its work. Look what is done before you repeat it: pc see', file=sys.stderr); sys.exit(1)
def talk(f, a, text, hear):  # one call to a pc that is awake: what it prints goes to HEAR. Its exit code, None when it is another version, or has gone to sleep before it took this call: then nothing is done yet
    said = '\x1e'.join([state(), os.getcwd(), '\x1f'.join(a), '\x1f'.join(f'{k}={v}' for k, v in os.environ.items())]).encode('utf-8', 'surrogatepass') + b'\x1e' + (text or b''); said = memoryview(b'%010d' % len(said) + said)
    try:
        while said: said = said[f.write(said):]
    except OSError: return None  # it begins only when it has heard everything
    def get(n):
        d = b''
        while len(d) < n:
            if not (p := f.read(n - len(d))): raise EOFError
            d += p
        return d
    taken = False
    while True:
        try: h = get(11); d = get(int(h[1:]))
        except (EOFError, OSError):
            if taken: raise
            return None
        if h[:1] == b'x': return None if d == b'other' else int(d)
        taken = True; h[:1] == b't' or hear(h[:1], d)
if __name__ == '__main__': start()
