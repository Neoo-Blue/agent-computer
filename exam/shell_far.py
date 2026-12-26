import base64, json, os, re, shlex, socket, subprocess, sys
t = sys.argv[1]; here = os.path.dirname(os.path.abspath(__file__))
i = t.rfind('&& eval '); words = shlex.split(t[i + 8:].rsplit(' && pwd -P >|', 1)[0]) if i >= 0 else [t]
cmd = ' '.join(words[:words.index('<')] if '<' in words else words)   # eval joins its words with blanks. Nothing comes in there anyway
s = socket.socket(socket.AF_UNIX); s.connect(os.environ.get('NEAR_SOCK') or os.path.join(here, 'near.sock')); f = s.makefile('rw', encoding='utf-8')
env = {k: os.environ[k] for k in ('CLAUDECODE', 'CLAUDE_CODE_SESSION_ID', 'CLAUDE_CODE_ENTRYPOINT') if k in os.environ}
f.write(json.dumps({'run': cmd, 'shell': 'bash', 'env': env, 'timeout': 590}) + '\n'); f.flush(); code = 1
for l in f:
    m = json.loads(l)
    if 'out' in m: sys.stdout.buffer.write(base64.b64decode(m['out'])); sys.stdout.buffer.flush()
    if 'end' in m: code = m['end']; break
m = re.search(r'&& pwd -P >\| (\S+)', t); m and subprocess.run(['/bin/sh', '-c', f'pwd -P > {m[1]}'])
sys.exit(code if 0 <= code < 256 else 1)
