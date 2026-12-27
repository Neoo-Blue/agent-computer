"""The core in real windows, with a model that only reads out what stands here: so no model is needed, and what is looked at is the eyes and the hands. Real mouse, real keyboard: for a computer that nobody uses.

  python test/task_told.py [NAME ..] [-v]     -v: also what the model was told"""
import http.server, json, os, pathlib, re, shutil, sys, tempfile, threading, time; sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent)); import pc, pc_think
T = pathlib.Path(tempfile.mkdtemp(prefix='pc-told-')); bad = []; LOUD = '-v' in sys.argv; ONLY = [a for a in sys.argv[1:] if a[0] != '-']
def check(what, ok, more=''): (ok or bad.append(what)); print('  ok   ' if ok else '  WRONG', what, '' if ok else str(more)[:1500], flush=True)
class Told:
    """Stands in for the model. ANSWER(which turn it is, what it is told) gives its lines. A line PAUSE 3 is time to think."""
    answer = None; last = None
    def __init__(s, guide, model=None, effort=None, log=None, note=None): s.q = []; s.heard = []; s.turns = []; s.busy = False; Told.last = s
    def say(s, text, picture=None):
        s.heard.append(text); at = time.perf_counter() + .3; s.q = []; s.busy = True; LOUD and print('    ' + text.replace('\n', '\n    '), flush=True)
        for l in Told.answer(len(s.heard), text).strip().splitlines():
            if l.startswith('PAUSE'): at += float(l.split()[1]); continue
            s.q.append((at, 'line', l.strip())); at += .05
        s.q.append((at, 'end', 'success'))
    def next(s, secs=None):
        if s.q and s.q[0][0] <= time.perf_counter(): _, kind, what = s.q.pop(0); s.busy = s.busy and kind != 'end'; return kind, what
        time.sleep(min(secs or 0, .02)); return None
    @property
    def more(s): return any(k == 'line' and at <= time.perf_counter() for at, k, _ in s.q)
    def cut(s): s.q = []; s.busy = False
    def close(s): pass
pc_think.Mind = Told
def run(job, answer):
    """The job, done by the core as the person would start it: how it ended, what the model was told, and how long it took."""
    Told.answer = staticmethod(answer); t = time.perf_counter()
    try: code = pc.main(['task', job])
    except SystemExit as e: code = e.code
    return code in (0, None), Told.last.heard, time.perf_counter() - t
turns = lambda *a: lambda n, text: a[min(n, len(a)) - 1]
until = lambda f, secs=4: next((v for v in iter(lambda: (time.sleep(.05), f())[1], object()) if v or time.time() > until.end), None) if not setattr(until, 'end', time.time() + secs) else None

# a list of prices, longer than what is to be seen of it
def prices():
    rows = [f'Item {i:03d}   {i * 3 + 1}.90' for i in range(120)]; a, b = T / 'prices_2026.txt', T / 'prices_2027.txt'; a.write_text('\n'.join(rows), encoding='utf-8'); rows[100] = 'Item 100   555.50'; b.write_text('\n'.join(rows), encoding='utf-8')
    ok, heard, secs = run('Which price is another one in 2027?', turns(f'open "notepad.exe {a}" => window "prices_2026"\nwait 1 => ?', f'open "notepad.exe {b}" => window "prices_2027"\nwait 1 => ?', 'done "Item 100" => window "prices_2027"'))
    check('a text is told as a whole when it comes up', ok and any('| Item 119   358.90' in h for h in heard[1:2]), [h[-700:] for h in heard[1:]]); check('and so is the second one', any('| Item 100   555.50' in h for h in heard[2:3]), [h[-700:] for h in heard[2:]]); print(f'  ({secs:.1f} s)')

# a name for the file is asked for, or it is not
def saved():
    f = T / 'tea.txt'; ok, heard, secs = run('Write a note', turns(f'open "notepad"\ntype "Tea is made of leaves."\nkey ctrl+s => window "Save as" or file "{f}"\nif window "Save as" fill "File name:" = "{f}" enter => file "{f}"\nif window "Tip of the Day" click "OK"\ndone "x" => file "{f}"', 'stop "it had to ask"'))
    check('either of two things may come, and nobody is asked', ok and len(heard) == 1 and until(lambda: f.exists() and 'leaves' in f.read_text(encoding='utf-8')), (heard[1:], f.exists())); print(f'  ({secs:.1f} s)')

# what the window for running something takes
def started():
    ok, heard, secs = run('Look at the variables', turns('open "rundll32.exe sysdm.cpl,EditEnvironmentVariables" => window "Environment Variables"\nkey esc => no window "Environment Variables"\nopen "shell:Downloads" => window "Downloads"\nkey alt+f4 => no window "Downloads"\ndone "x" => no window "Downloads"', 'stop "it had to ask"'))
    check('a whole command line, and a folder by the name that Windows has for it', ok and len(heard) == 1, heard[1:]); print(f'  ({secs:.1f} s)')

# a page with a box over it: the labels belong to no field, as far as the page says, the fields are filled already, and some of the words stand behind the box as well. The word that it is saved goes away after three seconds
PAGE = '''<!doctype html><html><head><meta charset="utf-8"><title>Team list</title><style>body{font:15px Segoe UI;margin:24px}td,th{border-bottom:1px solid #ddd;padding:8px 14px;text-align:left}label{display:block;font-weight:600;margin-bottom:4px}
.f{margin-bottom:12px}.f input,.f select{width:100%;padding:8px;box-sizing:border-box}#bg{position:fixed;inset:0;background:#0007;display:none;align-items:center;justify-content:center}#box{background:#fff;width:420px;padding:20px;border-radius:9px}#note{display:none;background:#dfd;padding:8px}</style></head><body>
<h1>Team list</h1><div id="note"></div><table><thead><tr><th>Name</th><th>Job Title</th><th>Office</th><th>Access Group</th><th></th></tr></thead><tbody id="b"></tbody></table>
<div id="bg"><div id="box"><h2 id="h"></h2><div class="f"><label>Job Title</label><input id="t"></div><div class="f"><label>Office</label><select id="o"><option>Austin<option>Seattle<option>Remote</select></div><div class="f"><label>Access Group</label><input id="g"></div><button onclick="save()">Save Changes</button> <button onclick="shut()">Cancel</button></div></div>
<script>let q=[['Elena Alvarez','Analyst','Austin','fin-austin'],['Marcus Chen','Engineer','Seattle','eng-seattle'],['Priya Nair','Planner','Remote','ops-remote']],at=0,$=i=>document.getElementById(i);
function draw(){$('b').innerHTML=q.map((r,i)=>'<tr>'+r.map(c=>'<td>'+c+'</td>').join('')+'<td><button onclick="edit('+i+')">Edit</button></td></tr>').join('');fetch('/state',{method:'POST',body:JSON.stringify(q)})}
function edit(i){at=i;$('h').textContent='Edit '+q[i][0];$('t').value=q[i][1];$('o').value=q[i][2];$('g').value=q[i][3];$('bg').style.display='flex'}function shut(){$('bg').style.display='none'}
function save(){q[at]=[q[at][0],$('t').value,$('o').value,$('g').value];shut();draw();$('note').textContent='Updated '+q[at][0];$('note').style.display='block';setTimeout(()=>$('note').style.display='none',3000)}draw()</script></body></html>'''
def page():
    state = []; first = pathlib.Path(os.environ['LOCALAPPDATA']) / 'Google/Chrome/User Data/First Run'; first.exists() or (first.parent.mkdir(parents=True, exist_ok=True), first.touch())   # a browser that nobody has used yet asks who one is
    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(s): b = PAGE.encode(); s.send_response(200); s.send_header('Content-Type', 'text/html; charset=utf-8'); s.send_header('Content-Length', str(len(b))); s.end_headers(); s.wfile.write(b)
        def do_POST(s): state.append(json.loads(s.rfile.read(int(s.headers['Content-Length'])))); s.send_response(204); s.end_headers()
        def log_message(s, *a): pass
    v = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=v.serve_forever, daemon=True).start(); url = f'http://127.0.0.1:{v.server_port}/'
    ok, heard, secs = run('Elena Alvarez is now Senior Analyst in Seattle, access group fin-seattle', turns(f'open "{url}" => window "Team list"\nclick "Edit" beside "Elena Alvarez" => "Save Changes"\nfill "Job Title" = "Senior Analyst"\npick "Office" = "Seattle"\nfill "Access Group" = "fin-seattle"\nclick "Save Changes" or "Save" => no "Save Changes"\nwait .5 => ?',
        'PAUSE 3.5\ndone "It is done." => "Updated Elena Alvarez"', 'stop "it had to ask"'))
    check('the fields of a box over a page are filled by the words beside them', state and state[-1][0] == ['Elena Alvarez', 'Senior Analyst', 'Seattle', 'fin-seattle'], (state[-1:], [h[:1400] for h in heard[1:]])); check('and what was to be seen for a moment proves it', ok and len(heard) == 2, [h[:900] for h in heard[2:]]); print(f'  ({secs:.1f} s)'); v.shutdown()

# the person takes over while a long text is being typed, writes something themselves, and gives the computer back. Their hand is another process here, which presses the same keys that a person would
PERSON = r'''
import ctypes as C, sys, time; sys.path.insert(0, sys.argv[1]); import pc_hands as H; U = H.U; H.yours = lambda: False
def key(v, up): x = H.key(v, up, None); x.k.extra = 0x7064; U.SendInput(1, C.byref(x), C.sizeof(H.In))   # not with the mark of pc, so it is a hand for pc. Whoever watches over this computer while tests run can tell it from a real one by this number
def tap(*vs): [key(v, 0) for v in vs]; time.sleep(.03); [key(v, 1) for v in reversed(vs)]; time.sleep(.03)
def field():
    out = []; h = U.GetForegroundWindow(); U.EnumChildWindows(h, C.WINFUNCTYPE(C.c_bool, C.c_void_p, C.c_void_p)(lambda c, _: (H.cls(c).lower().startswith(('richedit', 'edit')) and out.append(c), True)[1]), 0); return out[0] if out else None
def text(): f = field(); return (H.holds(f) or '') if f else ''
end = time.time() + 20
while text().count('row') < 3 and time.time() < end: time.sleep(.01)
tap(17, 18, 27); time.sleep(.5); a = text(); time.sleep(3); b = text(); print(len(a), len(b), a == b, a.count('row'), sep='|')   # is nothing written meanwhile?
tap(17, 35); tap(13); [tap(v) for v in b'MINE']; tap(13); time.sleep(.3); print('mine' in text().lower()); tap(17, 18, 27)
'''
def given():
    import subprocess; rows = [f'This is row {i} of a longer note, written by the agent.' for i in range(1, 25)]; f = T / 'person.py'; f.write_text(PERSON, encoding='utf-8'); told = {}
    q = subprocess.Popen([sys.executable, str(f), str(pathlib.Path(pc.__file__).parent)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    def answer(n, text):
        if n == 1: return 'open "notepad" => window "Notepad"\n' + '\n'.join(f'type "{r}" enter' for r in rows) + '\ndone "x" => "row 24"'
        there = [int(x) for x in re.findall(r'This is row (\d+) of a longer note, written by the agent\.', text)]; told.setdefault('first', text); m = max(there or [0]); return 'key ctrl+end enter\n' + '\n'.join(f'type "{r}" enter' for r in rows[m:]) + '\ndone "x" => "row 24"'
    ok, heard, secs = run('Write a long note', answer); said = q.communicate(timeout=20)[0].split(); w = next((x for x in pc.windows() if 'notepad' in x['app_name'].lower()), None); has = pc.E.text_of(pc.E.focused()['ref_id']) if w else ''
    check('the person takes over in the middle of a text with the keys on the label, and nothing is written as long as they have it', said and said[0].split('|')[2:3] == ['True'], said); check('what they write themselves arrives', said[1:2] == ['True'], said)
    check('then the model hears of it, sees how it is now, and goes on', ok and 'The person had taken over for' in told.get('first', '') and 'mine' in told.get('first', '').lower(), (ok, heard[1:])); check('and all of it stands there once, theirs too', all(has.count(r) == 1 for r in rows) and 'mine' in has.lower(), has); print(f'  ({secs:.1f} s)')

for f in (prices, saved, started, given, page):
    if ONLY and f.__name__ not in ONLY: continue
    print(f.__name__, flush=True)
    try: f()
    except Exception as e: import traceback; traceback.print_exc(); check(f.__name__ + ' ran to its end', False, e)
shutil.rmtree(T, True); print(f'{len(bad)} wrong' if bad else 'all right'); sys.exit(1 if bad else 0)
