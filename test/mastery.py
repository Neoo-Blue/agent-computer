"""Is a program mastered? For each of them, with a stop watch:
  the first time   nothing is known of it: how long until everything it can do is known, from the moment it is started, and is it really everything
  the second time  from the moment it is started a whole job is done, in one go, without looking or learning anything. The result is checked in the file, not on the screen
mastery.py [WORD ..]   only those with this word. 30 seconds is the limit for the first time; the second time nothing may be learned any more."""
import json, os, pathlib, re, shutil, subprocess, sys, tempfile, time
HOME = pathlib.Path.home() / '.pc'; PC = str(HOME / 'bin' / 'pc.exe'); T = pathlib.Path(tempfile.mkdtemp(prefix='pcmastery')); import atexit, shutil; atexit.register(shutil.rmtree, T, True); (T / 'pack').mkdir(); [(T / 'pack' / f'note{i}.txt').write_text('hello ' * 50) for i in range(3)]
def pc(*a, text=None, secs=90): r = subprocess.run([PC, *a], input=text, capture_output=True, encoding='utf-8', errors='replace', timeout=secs, env={**os.environ, 'PYTHONIOENCODING': 'utf-8'}); return r.returncode, r.stdout + r.stderr
def clip(): return pc('clip')[1].strip()
out = T / 'out'; out.mkdir(); q = lambda p: str(p)
def known(app):
    for _ in range(20):  # it may be written at this very moment
        try: return json.loads((HOME / 'maps' / f'{app}.json').read_text('utf-8'))
        except (OSError, ValueError): time.sleep(.1)
    return {}
def tables(p):
    r = subprocess.run([str(HOME / 'py' / 'Scripts' / 'python.exe'), '-c', f"import win32com.client as c; d = c.Dispatch('DAO.DBEngine.120').OpenDatabase(r'{p}', False, True); print([t.Name for t in d.TableDefs])"], capture_output=True, encoding='utf-8'); return 'Books' in r.stdout
def cube(p, a=20):  # twelve triangles
    v = [(x, y, z) for x in (0, a) for y in (0, a) for z in (0, a)]; f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]; t = [(q[0], q[1], q[2]) for q in f] + [(q[0], q[2], q[3]) for q in f]
    p.write_text('solid c\n' + ''.join('facet normal 0 0 0\nouter loop\n' + ''.join('vertex %g %g %g\n' % v[i] for i in q) + 'endloop\nendfacet\n' for q in t) + 'endsolid c\n')
cube(T / 'cube.stl')
JOBS = {  # how it is called, its map, what must be known afterwards (name, keys), the job, its proof, what to close
 '7-Zip (Windows itself)': ('7-Zip File Manager', '7zfm', [('Properties', 'alt+return'), ('Copy To...', 'f5'), ('Select All', ''), ('Add', ''), ('Extract', '')], f'''
open "7-Zip File Manager" "{T / 'pack'}"
[7zfm]
key ctrl+a
click Add
wait "Add to Archive"
type "{out / 'pack.zip'}" Archive
type zip "Archive format"
type blue-lamp-7 "Enter password"
type blue-lamp-7 "Reenter password"
click OK
''', lambda: (out / 'pack.zip').exists() and (out / 'pack.zip').read_bytes()[6] & 1 == 1, '7zfm'),
 'IDLE (draws its menus itself)': ('IDLE (Python 3.13 64-bit)', 'idle', [('New File', 'ctrl+n'), ('Save As...', 'ctrl+shift+s'), ('Find...', 'ctrl+f')], f'''
open "IDLE (Python 3.13 64-bit)"
key idle ctrl+n
wait idle untitled
type untitled "open(r'{out / 'idle.txt'}', 'w').write(str(6 * 7))"
key untitled ctrl+s
wait idle "Save As"
type "Save As" "{T / 'job.py'}"
key "Save As" return
wait idle job.py
key job.py f5
''', lambda: (out / 'idle.txt').exists() and (out / 'idle.txt').read_text() == '42', 'IDLE Shell'),
 'PowerShell ISE (WPF)': ('Windows PowerShell ISE 5.1', 'powershell_ise', [('Toggle Breakpoint', 'f9'), ('Save As...', ''), ('New', 'ctrl+n'), ('Step Over', 'f10')], f'''
open "Windows PowerShell ISE 5.1"
key powershell_ise ctrl+n
key powershell_ise ctrl+i
type powershell_ise "Set-Content -Path '{out / 'ise.txt'}' -Value (6 * 7)"
key powershell_ise ctrl+s
wait powershell_ise "Save As"
type "Save As" "{T / 'job.ps1'}"
key "Save As" return
wait powershell_ise job.ps1
key powershell_ise f5
''', lambda: (out / 'ise.txt').exists() and (out / 'ise.txt').read_text().strip() == '42', 'powershell_ise'),
 'Character Map (one dialog)': ('Character Map', 'charmap', [('Copy', ''), ('Select', ''), ('Advanced view', '')], '''
open "Character Map"
type charmap on "Advanced view"
type charmap 20AC "Go to Unicode"
click charmap Select
click charmap Copy
''', lambda: '\u20ac' in clip(), 'charmap'),
 'Access (Office, with a first page before the real one)': ('Access', 'msaccess', [('Table Design', ''), ('Query Design', ''), ('Relationships', ''), ('Form Wizard', '')], f'''
open Access
click msaccess "Blank database"
wait msaccess "File New Database"
type "File New Database" "{T / 'lib.accdb'}"
key "File New Database" return
wait msaccess "Click to Add"
key msaccess ctrl+s
wait msaccess "Table Name"
type msaccess Books "Table Name:"
key msaccess return
''', lambda: (pc('close', 'msaccess'), tables(T / 'lib.accdb'))[1], 'msaccess', f'''
click msaccess "Blank database"
wait msaccess "File New Database"
type "File New Database" "{T / 'first.accdb'}"
key "File New Database" return
wait msaccess "Click to Add"
'''),
 'PrusaSlicer (wxWidgets)': ('PrusaSlicer 2.9.3', 'prusa-slicer', [('Export G-code...', 'ctrl+g'), ('(Re)Slice Now', 'ctrl+r'), ('Preferences', 'ctrl+p')], f'''
open "PrusaSlicer 2.9.3"
?click "App Update available" Cancel
key prusa-slicer ctrl+i
wait prusa-slicer "Choose one or more files"
type "Choose one or more files" "{T / 'cube.stl'}"
key "Choose one or more files" return
wait prusa-slicer cube
key prusa-slicer ctrl+r
wait prusa-slicer "Used Filament (g)" 60
key prusa-slicer ctrl+g
wait prusa-slicer "Save G-code file as"
type "Save G-code file as" "{out / 'cube.bgcode'}"
key "Save G-code file as" return
''', lambda: (out / 'cube.bgcode').exists() and (out / 'cube.bgcode').stat().st_size > 9000, 'prusa-slicer'),
 'VLC (Qt)': ('VLC media player', 'vlc', [('Convert / Save...', 'ctrl+r'), ('Media Information', 'ctrl+i'), ('Preferences', 'ctrl+p')], f'''
open "VLC media player"
[vlc]
key ctrl+r
wait "Open Media"
click "Add..."
wait "Select one or multiple files"
type "C:\\Windows\\Media\\Alarm01.wav"
key return
click "Convert / Save"
wait "Convert"
type "Audio - MP3" "Profile"
type "{out / 'alarm.mp3'}" "Destination file"
click Start
''', lambda: (out / 'alarm.mp3').exists() and (out / 'alarm.mp3').stat().st_size > 40000, 'VLC media player'),
 'Git GUI (Tk: nothing in it has a name)': ('Git GUI', 'git-gui', [('New...', 'ctrl+n'), ('Quit', 'ctrl+q')], f'''
open "Git GUI"
[git-gui]
click "Create New Repository"
wait "Directory"
type "{(T / 'pack').as_posix()}" "Directory"
click Create
wait "Unstaged Changes"
click "Stage Changed"
?click Yes
wait "Staged Changes"
type "Three notes" "Initial Commit Message"
click Commit
wait "Created commit"
''', lambda: 'Three notes' in subprocess.run(['git', '-C', str(T / 'pack'), 'log', '--format=%s'], capture_output=True, encoding='utf-8').stdout, 'git-gui'),
 'Event Viewer (runs in another program, a list of tens of thousands)': ('Event Viewer', 'eventvwr', [('Refresh', ''), ('Create Custom View...', '')], f'''
open "Event Viewer"
[eventvwr]
double "Windows Logs"
click Setup
click "Filter Current Log..."
type "Last 30 days" "Logged:"
click "Information"
click OK
click "Save Filtered Log File As..."
type "{out / 'setup.evtx'}"
key return
?wait "Display Information" 3
?click OK
''', lambda: (out / 'setup.evtx').exists() and (out / 'setup.evtx').stat().st_size > 60000, 'eventvwr'),
}
WEB = ('Excalidraw (a drawing program on the web)', 'excalidraw.com', 'web_excalidraw.com', [('Rectangle', ''), ('Zoom to fit all elements', 'shift+1'), ('Copy to clipboard as PNG', 'alt+shift+c')], '''
new_tab("https://excalidraw.com"); wait_for_load()
shapes_ = lambda: js("JSON.parse(localStorage.excalidraw || '[]').filter(x => !x.isDeleted).map(x => x.type)") or []
was = shapes_()
press_key("r"); drag((900, 420), (1200, 560)); press_key("Escape")
press_key("o"); drag((1350, 420), (1600, 560)); press_key("Escape")
press_key("a"); drag((1210, 490), (1340, 490)); press_key("Escape")
for _ in range(40):  # it writes down what was drawn a moment later
    if len(shapes_()) >= len(was) + 3: break
    wait(.1)
print("shapes", ",".join(sorted(shapes_()[len(was):])))
''', 'arrow,ellipse,rectangle')
only = [a.lower() for a in sys.argv[1:]]; bad = 0; rows = []
for name, (start, app, must, job, proof, close, *more) in JOBS.items():
    if only and not any(w in name.lower() for w in only): continue
    (HOME / 'maps' / f'{app}.json').unlink(missing_ok=True); t = time.time(); code, said = pc('study', start); more and pc('do', text=more[0].strip() + '\n'); first = time.time() - t
    while True:  # what the program shows only behind its first page is learned after the answer has gone out
        have = {re.sub(r'\W+', ' ', e[0].lower()).strip(): e[3] for e in known(app).get('items', {}).values()}
        miss = [n for n, c in must if re.sub(r'\W+', ' ', n.lower()).strip() not in have or c and have[re.sub(r'\W+', ' ', n.lower()).strip()] != c]
        if not miss or time.time() - t > 30: break
        time.sleep(.2); first = time.time() - t
    pc('close', close); time.sleep(1.2); pc('clip', 'nothing yet') if app == 'charmap' else None
    t = time.time(); code2, said2 = pc('do', text=job.strip() + '\n'); end = time.time() + 6; ok = code2 == 0
    second = time.time() - t
    while proof and not (done := proof()) and time.time() < end: time.sleep(.1); second = time.time() - t
    ok = ok and (proof is None or done); fine = ok and first < 30 and not miss; bad += not fine
    print(f'{"ok   " if fine else "WRONG"} {name}: first time {first:.1f} s, {len(have)} commands{", missing " + str(miss) if miss else ""}; second time, from start to finished job {second:.1f} s{"" if ok else ": " + said2.strip()[-300:]}', flush=True)
    for x in {'idle': ['job.py', 'untitled'], 'prusa-slicer': ['prusa-slicer']}.get(app, []) + [close]: pc('close', x, 'discard')  # only what the exam has opened itself: pc closes nothing else
if not only or any(w in WEB[0].lower() for w in only):
    name, start, app, must, job, want = WEB; (HOME / 'maps' / f'{app}.json').unlink(missing_ok=True); pc('web', text='for t in list_tabs(): "excalidraw.com" in str(t.get("url")) and cdp("Target.closeTarget", targetId=t.get("targetId") or t.get("id"))'); t = time.time(); pc('study', start); first = time.time() - t; have = {re.sub(r'\W+', ' ', e[0].lower()).strip(): e[3] for e in known(app).get('items', {}).values()}
    miss = [n for n, c in must if re.sub(r'\W+', ' ', n.lower()).strip() not in have or c and have[re.sub(r'\W+', ' ', n.lower()).strip()] != c]
    t = time.time(); code2, said2 = pc('web', text=job); second = time.time() - t; ok = want in said2; fine = ok and first < 30 and not miss; bad += not fine
    print(f'{"ok   " if fine else "WRONG"} {name}: first time {first:.1f} s, {len(have)} commands{", missing " + str(miss) if miss else ""}; second time, from start to finished job {second:.1f} s{"" if ok else ": " + said2.strip()[-300:]}', flush=True)
def rid(f, p, _):  # what git has written cannot be deleted before it may be written to
    try: os.chmod(p, 0o700); f(p)
    except OSError: pass
shutil.rmtree(T, onerror=rid)
print('all of them mastered' if not bad else f'{bad} not yet'); sys.exit(bool(bad))
