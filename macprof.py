# where the time of the slow steps goes on a Mac: what pc is doing, looked at every 8 ms
import collections, os, subprocess, sys, threading, time
os.environ['PC_ALONE'] = '1'
import pc; H = pc.H; E = pc.E; S = H.S
from PIL import Image
T0 = time.time()
def sh(*a, **k): r = subprocess.run(a, capture_output=True, text=True, **k); return (r.stdout + r.stderr).strip()
CALLS = collections.Counter(); SPENT = collections.Counter()
def count(name, f):  # how often the system is asked, and how long that takes
    def g(*a):
        t = time.perf_counter()
        try: return f(*a)
        finally: CALLS[name] += 1; SPENT[name] += time.perf_counter() - t
    return g
class Seen:  # the library with every call counted
    def __init__(s, lib, tag): s.__dict__.update(lib=lib, tag=tag, had={})
    def __getattr__(s, n):
        if n not in s.had: s.had[n] = count(f'{s.tag}.{n}', getattr(s.lib, n))
        return s.had[n]
for tag in ('AX', 'SL', 'CG'):
    if hasattr(S, tag): setattr(S, tag, Seen(getattr(S, tag), tag))
def step(*words):
    main = threading.get_ident(); got = collections.Counter(); names = collections.Counter(); stop = []; n = [0]
    def look():
        while not stop:
            n[0] += 1
            for t, f in sys._current_frames().items():
                if t == threading.get_ident(): continue
                st = []
                while f:
                    b = os.path.basename(f.f_code.co_filename)
                    if b.startswith('pc') and b != 'pc_go.py': st.append(f'{b[:-3].replace("pc_", "")}.{f.f_code.co_name}:{f.f_lineno}')
                    f = f.f_back
                if st: got[t, ' < '.join(st[:7])] += 1; [names.update([(t, x)]) for x in {q.rsplit(':', 1)[0] for q in st}]
            time.sleep(.008)
    CALLS.clear(); SPENT.clear(); k = threading.Thread(target=look, daemon=True); k.start(); t = time.time()
    try: pc.main(list(words)); r = 'ok'
    except BaseException as e: r = f'{type(e).__name__} {str(e)[:150]}'
    secs = time.time() - t; stop.append(1); k.join(); per = secs / max(n[0], 1)
    print(f'\n##### {time.time() - T0:.1f} {" ".join(words)[:90]}: {secs:.2f} s {r}', flush=True)
    if secs < .7: return
    print('   the system was asked: ' + ', '.join(f'{a} {CALLS[a]} x {SPENT[a]:.2f} s' for a, _ in SPENT.most_common(5)))
    idle = {t for (t, x), c in got.items() if c > .97 * n[0]}  # who only sleeps
    print('   within: ' + ', '.join(f'{x} {c * per:.2f}' for (t, x), c in names.most_common(60) if t not in idle)[:900])
    for (t, x), c in [q for q in got.most_common(14) if q[0][0] not in idle][:7]: print(f'   {c * per:5.2f} s  {x[:330]}')
def out(what): print('\n==========', what, flush=True)
os.makedirs('/tmp/mp', exist_ok=True); Image.new('RGB', (640, 400), (200, 60, 40)).save('/tmp/mp/photo.png')
want = sys.argv[1:] or ['calculator', 'textedit', 'settings', 'preview', 'monitor', 'disk', 'safari']
def learn(n, w): out(n); step('study', n); step('close', w); time.sleep(1)
if 'calculator' in want: learn('Calculator', 'calculator'); step('open', 'Calculator'); step('type', 'calculator', '1234*5678'); step('key', 'calculator', 'return'); step('key', 'calculator', 'cmd+c'); step('close', 'calculator')
if 'textedit' in want: learn('TextEdit', 'textedit'); open('/tmp/mp/n.txt', 'w').write('one\n'); step('open', 'TextEdit', '/tmp/mp/n.txt'); step('key', 'textedit', 'cmd+alt+shift+s'); step('wait', 'textedit', 'Save As:'); step('type', 'textedit', '/tmp/mp/m', 'Save As:'); step('key', 'textedit', 'return'); step('close', 'textedit', 'discard')
if 'settings' in want:
    learn('System Settings', 'system settings'); step('open', 'System Settings'); step('click', 'system settings', 'Appearance'); step('click', 'system settings', 'Dark#1'); step('click', 'system settings', 'Desktop & Dock'); step('click', 'system settings', 'Automatically hide and show the Dock'); step('click', 'system settings', 'Automatically hide and show the Dock'); step('click', 'system settings', 'Appearance'); step('click', 'system settings', 'Light#1'); step('close', 'system settings')
if 'preview' in want:
    learn('Preview', 'preview'); step('open', 'Preview', '/tmp/mp/photo.png'); step('key', 'preview', 'cmd+r'); step('click', 'preview', 'File > Export...'); step('wait', 'preview', 'Export As:'); step('type', 'preview', 'JPEG', 'Format:'); step('type', 'preview', '/tmp/mp/small', 'Export As:'); step('key', 'preview', 'return'); time.sleep(.5); print('   there now:', sorted(os.listdir('/tmp/mp'))); step('close', 'preview', 'discard')
if 'disk' in want:
    learn('Disk Utility', 'disk utility'); step('open', 'Disk Utility'); step('key', 'disk utility', 'cmd+n'); step('wait', 'disk utility', 'Save As:'); step('type', 'disk utility', 'ARCHIVE', 'Name:'); step('type', 'disk utility', '20 MB', 'Size:'); step('type', 'disk utility', '/tmp/mp/archive', 'Save As:'); step('key', 'disk utility', 'return'); step('wait', 'disk utility', 'Done', '40'); step('click', 'disk utility', 'Done'); step('close', 'disk utility')
if 'monitor' in want:
    subprocess.Popen(['sleep', '98765']); learn('Activity Monitor', 'activity monitor'); step('open', 'Activity Monitor'); step('type', 'activity monitor', 'sleep', 'Search'); step('click', 'activity monitor', 'sleep'); step('click', 'activity monitor', 'View > Quit Process'); step('click', 'activity monitor', 'Force Quit'); step('close', 'activity monitor')
if 'safari' in want: out('Safari'); step('study', 'Safari'); step('close', 'safari')
