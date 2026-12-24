# Programs pc has never met, made with ten different kits: each does one whole job. Nothing is known about any of them: pc begins with an empty memory (PC_HOME is a new folder).
#   python test/new.py [NAME ..] [--dev | --pc C:/old/pc.py] [--show]      as in parts.py
# What is not installed is left out. Every program that keeps a profile gets one of its own, so that nothing of the person's is opened.
import os, pathlib, shutil, sys, tempfile
NEW = tempfile.mkdtemp(prefix='pcbenchhome'); REAL = pathlib.Path.home() / '.pc'; os.environ['PC_AD'] = str(REAL / 'bin/agent-desktop.exe'); os.environ['PC_HOME'] = NEW; (pathlib.Path(NEW) / 'library').write_text('off'); (pathlib.Path(NEW) / 'tmp').mkdir(); m = REAL / 'tmp' / 'programs.json'; m.exists() and shutil.copy(m, pathlib.Path(NEW) / 'tmp')  # what the Start menu holds is known: the programs are new, not the computer
import parts as P; from parts import *
JOBS = []; W, L_, F86 = os.environ['SystemRoot'], os.environ['LOCALAPPDATA'], os.environ['ProgramFiles']
def job(needs):
    def add(f): JOBS.append(f) if not needs or any(pathlib.Path(n).exists() for n in needs) else print(f'{f.__name__:24}not installed'); return f
    return add
def save(app, path, key='ctrl+s', window='Save As'): return f'key {app} {key}\nwait {app} "{window}"\ntype {app} "{path}"\nkey {app} return\n'

@job([W + r'\System32\mstsc.exe'])
def remote_desktop():  # a classic dialog with tabs: a connection is set up and kept in a file
    f = T / 'lab.rdp'
    do(f'open mstsc\nclick mstsc "Show Options"\ntype mstsc "lab-7.example.net" "Computer:"\nclick mstsc Display\ntype mstsc off "Display the connection bar when I use the full screen"\nclick mstsc Experience\nclick mstsc General\nclick mstsc "Save As..."\nwait mstsc "Save As"\ntype mstsc "{f}"\nkey mstsc return\nwait mstsc "Remote Desktop"')
    return until(lambda: (t := f.read_text('utf-16')) and 'full address:s:lab-7.example.net' in t and 'displayconnectionbar:i:0' in t)
@job([r'C:\Python313\Lib\idlelib\idle.pyw'])
def idle_program():  # Tk, which tells nothing about what stands in its windows: a program is written, saved and run
    f, o = T / 'squares.py', T / 'squares.txt'
    do(f'open "IDLE (Python 3.13 64-bit)"\nkey pythonw ctrl+n\nwait pythonw untitled\ntype pythonw "total = sum(n * n for n in range(1, 11))"\nkey pythonw return\ntype pythonw "print(total, file=open(r\'{o}\', \'w\'))"\n' + save('pythonw', f) + 'wait pythonw squares\nkey pythonw f5')
    return until(lambda: o.read_text().strip() == '385', 6)
@job([W + r'\System32\WindowsPowerShell\v1.0\powershell_ise.exe'])
def script_editor():  # WPF: a script is written in a new tab and saved
    f = T / 'cubes.ps1'; x = "(1..5 | ForEach-Object { $_ * $_ * $_ }) -join ';'"
    do(f'open powershell_ise\nwait powershell_ise "PS C:" 25\nkey powershell_ise ctrl+n\nclick powershell_ise "Text Editor"\ntype powershell_ise "{x}"\nkey powershell_ise return\ntype powershell_ise "Get-Date"\n' + save('powershell_ise', f) + 'wait powershell_ise cubes')
    return until(lambda: f.read_text('utf-8-sig').split('\n') == [x, 'Get-Date'] or f.read_text('utf-8-sig').replace('\r', '').strip().split('\n') == [x, 'Get-Date'], 8)
@job([F86 + r'\Git\git-bash.exe'])
def terminal():  # mintty, a terminal that draws everything itself
    o = T / 'words.txt'; do(f'open "Git Bash"\ntype mintty "cd \'{T.as_posix()}\'"\nkey mintty return\ntype mintty "printf \'pear\\nfig\\nplum\\nfig\\n\' | sort | uniq -c | sort -rn | head -1 > words.txt"\nkey mintty return')
    return until(lambda: o.read_text().split() == ['2', 'fig'])
@job([W + r'\System32\msinfo32.exe'])
def system_report():  # a classic program with a tree and a menu: one part of what it knows about the computer goes into a file
    o = T / 'components.txt'; do(f'open msinfo32\nclick msinfo32 Components\nclick msinfo32 File\nclick msinfo32 "Export..."\nwait msinfo32 "Export As"\ntype msinfo32 "{o}"\nkey msinfo32 return')
    return until(lambda: 'System Information report' in (t := o.read_bytes().decode('utf-16', 'ignore')) and '[Components]' in t, 25)
@job([L_ + r'\Programs\Microsoft VS Code\Code.exe', F86 + r'\Microsoft VS Code\Code.exe'])
def code_editor():  # Electron: a program is changed in three places
    exe = next(p for p in (L_ + r'\Programs\Microsoft VS Code\Code.exe', F86 + r'\Microsoft VS Code\Code.exe') if os.path.exists(p)); d = T / 'code'; f = T / 'pets.py'; f.write_text('pets = ["ann", "bob"]\nfor p in pets:\n    print(p)\n', 'utf-8'); (d / 'User').mkdir(parents=True); (d / 'User' / 'settings.json').write_text(json.dumps({'workbench.startupEditor': 'none', 'security.workspace.trust.enabled': False, 'telemetry.telemetryLevel': 'off', 'update.mode': 'none', 'chat.disableAIFeatures': True}))
    do(f'open "{exe}" --user-data-dir "{d}" --extensions-dir "{T / "ext"}" --disable-workspace-trust --disable-updates --skip-welcome -n "{f}"\nwait code pets.py\nkey code ctrl+h\nwait code Replace\ntype code "pets" "Find"\ntype code "animals" "Replace"\nkey code ctrl+alt+return\nkey code escape escape\nkey code ctrl+end\ntype code "print(len(animals))"\nkey code ctrl+s')
    return until(lambda: f.read_text('utf-8') == 'animals = ["ann", "bob"]\nfor p in animals:\n    print(p)\nprint(len(animals))')
@job([F86 + r'\Mozilla Firefox\firefox.exe'])
def other_browser():  # Gecko: a form on a page is filled in and sent
    d = T / 'firefox'; d.mkdir(); (d / 'user.js').write_text(''.join(f'user_pref("{k}", {json.dumps(v)});\n' for k, v in {'browser.aboutwelcome.enabled': False, 'datareporting.policy.dataSubmissionEnabled': False, 'browser.shell.checkDefaultBrowser': False, 'app.update.auto': False, 'browser.startup.homepage_override.mstone': 'ignore', 'trailhead.firstrun.didSeeAboutWelcome': True, 'termsofuse.acceptedVersion': 99, 'termsofuse.bypassNotification': True, 'browser.preonboarding.enabled': False}.items()))
    p = T / 'club.html'; p.write_text('''<!doctype html><meta charset=utf-8><title>Rowing club</title><h1>Join the rowing club</h1><form onsubmit="event.preventDefault();document.title='Welcome '+n.value+' '+b.value+' '+(s.checked?'swims':'sinks');this.outerHTML='<p>Thank you, '+n.value+'!</p>'">
<label>Full name <input id=n></label><p><label>Boat <select id=b><option>Single<option>Double<option>Eight</select></label><p><label><input type=checkbox id=s> I can swim</label><p><button>Join now</button></form>''', 'utf-8')
    do(f'open "{F86}\\Mozilla Firefox\\firefox.exe" -no-remote -profile "{d}" "{p.as_uri()}"\nwait firefox "Rowing club"\ntype firefox "Mira Olsen" "Full name"\ntype firefox Eight Boat\ntype firefox on "I can swim"\nclick firefox "Join now"\nwait firefox "Thank you"')
    return until(lambda: any('Welcome Mira Olsen Eight swims' in w['title'] for w in of('firefox')))
@job([F86 + r'\Prusa3D\PrusaSlicer\prusa-gcodeviewer.exe'])
def print_preview():  # wxWidgets and OpenGL: a print is loaded and written out as a model
    v = [(x, y, z) for x in (0, 18) for y in (0, 18) for z in (0, 6)]; F = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]; stl = T / 'tile.stl'; g = T / 'tile.gcode'; o = T / 'tile.obj'
    stl.write_bytes(b'\0' * 80 + struct.pack('<I', 12) + b''.join(struct.pack('<12fH', 0, 0, 0, *v[a], *v[b], *v[c], 0) for q in F for a, b, c in ((q[0], q[1], q[2]), (q[0], q[2], q[3])))); subprocess.run([F86 + r'\Prusa3D\PrusaSlicer\prusa-slicer-console.exe', '--export-gcode', '-o', str(g), str(stl)], capture_output=True, timeout=60)
    do(f'open "Prusa G-code Viewer" "{g}"\nwait prusa-gcodeviewer tile 30\nclick prusa-gcodeviewer File\nclick prusa-gcodeviewer "Export toolpaths as OBJ..."\nwait prusa-gcodeviewer "Export OBJ file"\ntype prusa-gcodeviewer "{o}"\nkey prusa-gcodeviewer return')
    return until(lambda: o.stat().st_size > 1000, 8)
@job([F86 + r'\Microsoft Office\root\Office16\MSACCESS.EXE'])
def database():  # two grids: one with more columns than are filled in, one with boxes to tick
    f = T / 'books.accdb'; rows = [('The Quiet Harbor', '1931', '12.50', 'Yes'), ('Stones and Rivers', '1947', '9.90', 'No'), ('Winter Bread', '2011', '18.20', 'No'), ('Small Engines', '1965', '7.80', 'Yes')]
    do(f'open access\nclick access "Blank database"\nclick access "Browse for a location to put your database"\nwait access "File New Database"\ntype access "{f}"\nkey access return\nclick access Create\nwait access Table1\nclick access Create\nclick access "Table Design"\ntable access "Title|Short Text" "PubYear|Number" "Price|Currency" "Lent|Yes/No"\nkey access ctrl+s\nwait access "Save As"\ntype access Books\nkey access return\nclick access No\nclick access View\nclick access "Datasheet View"\ntable access ' + ' '.join('"' + '|'.join(r) + '"' for r in rows) + '\nclose access')
    def right():  # read by Windows itself, not by the program
        r = subprocess.run(['powershell', '-NoProfile', '-Command', f"$c = New-Object System.Data.OleDb.OleDbConnection 'Provider=Microsoft.ACE.OLEDB.16.0;Data Source={f};Mode=Share Deny None'; $c.Open(); $m = $c.CreateCommand(); $m.CommandText = 'SELECT Title, PubYear, Price, Lent FROM Books'; $d = $m.ExecuteReader(); while ($d.Read()) {{ '{{0}}|{{1}}|{{2:0.00}}|{{3}}' -f $d[0], $d[1], $d[2], $d[3] }}; $c.Close()"], capture_output=True, text=True, timeout=30).stdout.split('\n')
        return sorted(l.strip() for l in r if l.strip()) == sorted('|'.join((*r_[:3], str(r_[3] == 'Yes'))) for r_ in rows)
    return until(right, 8)

if __name__ == '__main__': run(JOBS, 'never seen before')
