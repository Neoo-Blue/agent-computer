# pc as a tool server, asked as an agent asks it: a copy of the code, a home and a door of its own. It opens no window
import base64, json, os, pathlib, queue, shutil, subprocess, sys, tempfile, threading, time
sys.stdout.reconfigure(encoding='utf-8'); D = pathlib.Path(tempfile.mkdtemp(prefix='pcmcp')); import atexit; atexit.register(shutil.rmtree, D, True); [shutil.copy(p, D) for p in pathlib.Path(__file__).parents[1].glob('pc*.py')]; (D / 'home').mkdir(); shutil.copytree(pathlib.Path(__file__).parents[1] / 'skill', D / 'skill')
ENV = {'PC_CLAUDE': 'nowhere/claude', **{k: v for k, v in os.environ.items() if not k.startswith(('PC_', 'CLAUDE', 'CODEX'))}, 'PC_HOME': str(D / 'home'), 'PYTHONIOENCODING': 'utf-8'}; GO = [sys.executable, str(D / 'pc_go.py')]; bad = 0
def check(name, ok, more=''): global bad; bad += not ok; print('ok  ' if ok else 'BAD ', name, '' if ok else str(more)[:600])
s = subprocess.Popen([*GO, 'mcp'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=ENV); got = queue.Queue(); threading.Thread(target=lambda: [got.put(json.loads(l)) for l in s.stdout], daemon=True).start(); count = [0]
def send(method, wait=60, **p):
    count[0] += 1; n = count[0]; s.stdin.write(json.dumps({'jsonrpc': '2.0', 'id': n, 'method': method, 'params': p}).encode() + b'\n'); s.stdin.flush()
    return n if not wait else answer(n, wait)
def answer(n, secs=60):
    end = time.time() + secs; other = []
    while time.time() < end:
        try: m = got.get(timeout=.2)
        except queue.Empty: continue
        if m.get('id') == n: [got.put(x) for x in other]; return m
        other.append(m)
    [got.put(x) for x in other]; return {}
def pc(command, lines='', wait=60): r = send('tools/call', wait, name='pc', arguments={'command': command, 'lines': lines}); return r if not wait else ((r.get('result') or {}).get('isError'), ''.join(c.get('text', '') for c in (r.get('result') or {}).get('content', [])), r)
r = send('initialize', protocolVersion='2025-06-18', capabilities={}, clientInfo={'name': 'test', 'version': '1'})['result']; check('it says who it is', r['serverInfo']['name'] == 'pc' and r['protocolVersion'] == '2025-06-18' and 'tools' in r['capabilities'], r)
s.stdin.write(b'{"jsonrpc": "2.0", "method": "notifications/initialized"}\nno message at all\n'); s.stdin.flush()
r = send('tools/list')['result']['tools']; check('and what it can do: a whole job with the first call, and how it goes on when that takes long', [t['name'] for t in r] == ['pc', 'guide'] and all(w in r[0]['description'] for w in ('COMMAND: task', 'STILL AT WORK', 'COMMAND: go', 'QUESTION')), r); r = send('something/else'); check('what it does not know it says', r.get('error', {}).get('code') == -32601, r)
r = send('tools/call', name='guide', arguments={})['result']; t = r['content'][0]['text']; check('the guide, the same page that all agents get here', '# Using this computer' in t and '## Steps' not in t and '~/.pc/bin/pc task' in t and 'name: use-this' not in t, t[:300])
e, t, r = pc('py', 'print("\u4f60\u597d", 6 * 7)'); check('a command with its lines; nobody was awake, so one is woken', not e and t == '\u4f60\u597d 42', r)
e, t, r = pc('pc py', '1 / 0'); check('a mistake is a mistake', e and 'ZeroDivisionError' in t, r); e, t, r = pc('jump'); check('and so is a word it does not know', e and 'pc has no "jump"' in t, t[:200])
e, t, r = pc('update'); check('what is for the person stays with the person', e and 'for the person' in t, r)
e, t, r = pc('py', 'x = 5'); e, t, r = pc('py', 'print(x + 1)'); check('names stay from call to call', t == '6', r)
e, t, r = pc('then py', 'sleep(1); print("sent ahead")'); check('work is sent ahead', not e and 'sent ahead' not in t.split('---')[-1] and ('at work' in t or 'about to begin' in t), t); e, t, r = pc('then'); check('and comes to its end', 'sent ahead' in t and 'is done: 1' in t, t)
e, t, r = pc('py', 'from PIL import Image\nshow(Image.new("RGB", (40, 30), "red"))'); q = [c for c in r['result']['content'] if c['type'] == 'image']; check('a picture comes as a picture', not e and len(q) == 1 and q[0]['mimeType'].startswith('image/') and len(base64.b64decode(q[0]['data'])) > 200, str(r)[:300])
f = D / 'count.txt'; f.write_text(''); n = pc('py', f'while True:\n    open({str(f)!r}, "a").write("x"); sleep(.05)', wait=0); time.sleep(1.5); s.stdin.write(json.dumps({'jsonrpc': '2.0', 'method': 'notifications/cancelled', 'params': {'requestId': n}}).encode() + b'\n'); s.stdin.flush(); time.sleep(1.5); a = f.stat().st_size; time.sleep(.7); check('what the person stops, stops', a > 5 and f.stat().st_size == a, (a, f.stat().st_size))
e, t, r = pc('py', 'print("goes on")'); check('and it is ready for the next one', t == 'goes on', r)
import importlib.util as U; sys.path.insert(0, str(D)); import pc_mcp as M; t = M.guide(); check('where nobody can think the guide has every step', '# Using this computer' in t and '## Steps' in t and 'name: use-this' not in t and M.tools(False)[0]['name'] == 'pc' and 'COMMAND: task' not in M.tools(False)[0]['description'] and 'guide' in M.SAYS[False], t[:300]); check('a command as the guide writes it, with its whole path', M.words('~/.pc/bin/pc go "the second one"') == ['go', 'the second one'] == M.words('C:\\Users\\me\\.pc\\bin\\pc.exe go "the second one"'), M.words('~/.pc/bin/pc go "the second one"')); check('paths and quotes', M.words('pc open "C:\\My Tools\\paint.exe" C:\\x.png') == ['open', 'C:\\My Tools\\paint.exe', 'C:\\x.png'], M.words('pc open "C:\\My Tools\\paint.exe" C:\\x.png'))
s.stdin.close(); check('it ends when the agent goes', s.wait(10) == 0); [(subprocess.run([*GO, 'sleep'], env=ENV), time.sleep(.6)) for _ in range(2)]; print(f'{bad} wrong' if bad else 'all right', flush=True); os._exit(bool(bad))
