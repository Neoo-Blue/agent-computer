"""Stands in for Claude Code on a computer where nobody is signed in: it hands on what it is told, and says what comes back. Two calls are known: the one of the new core (questions and answers as JSON lines, no
tools) and the one of the old way (one sentence for an agent that may use pc)."""
import json, os, pathlib, socket, sys, threading
def main():
    a = sys.argv[1:]; get = lambda n: a[a.index(n) + 1] if n in a else ''
    s = socket.create_connection((os.environ.get('FAR_HOST', '127.0.0.1'), int(os.environ.get('FAR_PORT', '8766')))); s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1); lock = threading.Lock()
    def say(d):
        with lock: s.sendall((json.dumps(d) + '\n').encode())
    if '--version' in a: print('2.1.358 (Claude Code)'); return
    if '--input-format' in a: say({'think': {'model': get('--model'), 'effort': get('--effort'), 'guide': open(get('--system-prompt-file'), encoding='utf-8').read()}})
    else:  # the guide as it stands on this computer now: the installed pc writes into it what it has learned
        d = pathlib.Path.home() / '.claude/skills/use-this-computer'
        say({'agent': {'sentence': get('-p'), 'model': get('--model'), 'effort': get('--effort'), 'guide': {f.relative_to(d).as_posix(): f.read_bytes().decode('utf-8') for f in d.rglob('*') if f.is_file()}}})
    def up():
        for l in sys.stdin.buffer: say({'in': l.decode('utf-8')})
        say({'eof': 1})
    if '--input-format' in a: threading.Thread(target=up, daemon=True).start()
    out = sys.stdout.buffer
    for l in s.makefile('r', encoding='utf-8'):
        m = json.loads(l)
        if 'out' in m: out.write(m['out'].encode('utf-8')); out.flush()
        if 'end' in m: os._exit(m['end'] or 0)
    os._exit(1)
if __name__ == '__main__': main()
