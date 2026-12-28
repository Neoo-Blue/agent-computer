"""Is it true what pc system says about the system it stands on? Every rule that can be tried without harm is tried here, in a folder of its own."""
import os, pathlib, re, shutil, subprocess, sys, tempfile, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import pc_system as s
bad = 0; D = pathlib.Path(tempfile.mkdtemp(prefix='pc-system-', dir=pathlib.Path.home())); t = time.time(); page = s.page(); took = time.time() - t
def ok(name, yes, more=''):
    global bad; bad += not yes; print(('ok   ' if yes else 'WRONG'), name, more)
def sh(*a, **k): r = subprocess.run(a, capture_output=True, encoding='utf-8', errors='replace', stdin=subprocess.DEVNULL, timeout=60, cwd=D, **k); return r.returncode, r.stdout.strip(), r.stderr.strip()
print(page.split('\n\n')[0]); ok('every fact could be read', 'could not be read' not in page); ok('read in a moment', took < 4, f'{took:.2f} s'); ok('no longer than one page', len(page) < 7000, len(page))
for k in ('system', 'settings', 'programs come with', 'rights', 'folders', 'language', 'disk'): ok(f'says {k}', f'\n{k}: ' in page)
try:
    (D / 'a.txt').write_text('1'); same = (D / 'A.txt').exists(); ok('a.txt and A.txt', same == (s.WIN or s.MAC), 'one file' if same else 'two files')
    if s.WIN:
        ps = lambda x: sh('powershell', '-NoProfile', '-Command', x)
        ps(f"'x' > '{D}\\b.txt'"); ok('> writes UTF-16', (D / 'b.txt').read_bytes()[:2] == b'\xff\xfe'); ps(f"'x' | Out-File -Encoding utf8 '{D}\\c.txt'"); ok('Out-File -Encoding utf8 does not', b'\0' not in (D / 'c.txt').read_bytes())
        ok('&& does not exist', ps('echo 1 && echo 2')[0] != 0); ok('curl is not curl', 'Invoke-WebRequest' in ps('(Get-Alias curl).Definition')[1]); ok('curl.exe is', ps('curl.exe --version')[0] == 0)
        ps(f'Add-Type -AssemblyName Microsoft.VisualBasic; [Microsoft.VisualBasic.FileIO.FileSystem]::DeleteFile("{D}\\a.txt", "OnlyErrorDialogs", "SendToRecycleBin")'); ok('the line for the bin takes the file away', not (D / 'a.txt').exists())
        ours = ps(f"$b = (New-Object -ComObject Shell.Application).Namespace(10); $b.Items() | ? {{ $b.GetDetailsOf($_, 1) -eq '{D}' }} | % {{ $_.Path }}")[1].split('\n'); ok('and it is in the bin', len(ours) == 1 and '$R' in ours[0], ours)
        for x in ours: [pathlib.Path(y).unlink(missing_ok=True) for y in (x.strip(), x.strip().replace('\\$R', '\\$I')) if '$Recycle.Bin' in y]  # it is the bin of a person: nothing of ours stays in it
        with open(D / 'open.txt', 'w') as f:
            try: os.remove(D / 'open.txt'); gone = True
            except PermissionError: gone = False
        ok('an open file cannot be deleted', not gone)
        try: (D / 'CON').write_text('x'); real = (D / 'CON').is_file() and 'CON' in os.listdir(D)
        except OSError: real = False
        ok('CON as the name of a file: no Windows before 11 allows it', not real or sys.getwindowsversion().build >= 22000, 'allowed here' if real else 'not here')   # seen: refused by build 20348, allowed by 22631 and 26100
        for n in ('a?.txt', 'a|.txt', 'a"b.txt'):
            try: (D / n).write_text('x'); real = True
            except OSError: real = False
            ok(f'{n} is not allowed', not real)
        import winreg
        for p in ('display', 'sound', 'network-wifi', 'bluetooth', 'printers', 'appsfeatures', 'defaultapps', 'startupapps', 'personalization', 'taskbar', 'dateandtime', 'regionlanguage', 'powersleep', 'storagesense', 'windowsupdate', 'privacy', 'about'): ok(f'names the page {p}', p in page)
        ok('schtasks, sc and Get-WinEvent answer', all(sh(*x)[0] == 0 for x in (('schtasks', '/query'), ('sc.exe', 'query', 'EventLog'))) and ps('Get-WinEvent -LogName Application -MaxEvents 1')[0] == 0)
    elif s.MAC:
        ok('sed -i needs a word after it', sh('sed', '-i', 's/1/2/', 'a.txt')[0] != 0); ok("sed -i '' works", sh('sed', '-i', '', 's/1/2/', 'a.txt')[0] == 0 and (D / 'a.txt').read_text().strip() == '2')
        ok('date -v works, date -d does not', sh('date', '-v+1d')[0] == 0 and sh('date', '-d', 'tomorrow')[0] != 0); ok('no timeout of its own', not os.path.exists('/usr/bin/timeout')); ok('bash is from 2007', 'version 3.2' in sh('/bin/bash', '--version')[1])
        ok('/System cannot be written to', not os.access('/System', os.W_OK) and sh('touch', '/System/pc-try')[0] != 0); ok('defaults answers', sh('defaults', 'read', '-g', 'AppleLocale')[0] == 0); ok('a program is a folder', os.path.isdir('/System/Applications/Calculator.app/Contents/MacOS'))
        ok('launchctl list answers', sh('launchctl', 'list')[0] == 0)
    else:
        if shutil.which('gio'):
            sh('gio', 'trash', 'a.txt'); there = not (D / 'a.txt').exists(); ok('gio trash takes the file away', there)
            line = next((x.split()[0] for x in sh('gio', 'trash', '--list')[1].split('\n') if str(D) in x), ''); ok('gio trash --list tells it', bool(line), line); sh('gio', 'trash', '--restore', line); ok('gio trash --restore brings it back', (D / 'a.txt').exists())
        (D / 'x').write_text('#!/bin/sh\necho yes\n'); no = sh('sh', '-c', './x')[0]; os.chmod(D / 'x', 0o755); ok('only chmod +x lets it run', no != 0 and sh('sh', '-c', './x')[1] == 'yes')
        # is a command at work in a terminal? What sudo starts runs in a second one, behind the first, and that one belongs to the administrator. A relay like it is made here, for nobody has to know a password for that
        import ast, pty, select, shlex, types; src = ast.parse((pathlib.Path(s.__file__).with_name('pc_linux.py')).read_text('utf-8')); own = types.SimpleNamespace(**{k: getattr(os, k) for k in dir(os) if not k.startswith('__')}); ns = dict(os=own, re=re, time=time, TICK=os.sysconf('SC_CLK_TCK'))
        exec(compile(ast.Module([n for n in src.body if isinstance(n, ast.FunctionDef) and n.name in ('stat', 'line', 'apart', 'work', 'io', 'running', 'shells')], []), 'pc_linux', 'exec'), ns); relay = lambda *a: [sys.executable, '-c', f'import pty; pty.spawn({list(a)!r})']
        def told(what, locked=False, secs=.7):
            first = []
            def open_(path, *a):   # LOCKED: only the terminal of the person can be opened
                first.append(path) if not first else None
                if locked and path != first[0]: raise PermissionError(13, path)
                return os.open(path, *a)
            pid, fd = pty.fork()
            if not pid: os.execvp('bash', ['bash', '--norc', '-i'])
            try:
                time.sleep(.3); os.write(fd, ((what if isinstance(what, str) else shlex.join(what)) + '\n').encode() if what else b''); end = time.time() + secs
                while time.time() < end:
                    if select.select([fd], [], [], .05)[0]: os.read(fd, 65536)
                own.open = open_; r = ns['running'](os.getpid()); return 'works' if r > 0 else 'who knows' if r < 0 else 'waits'
            finally: os.kill(pid, 9); os.close(fd); os.waitpid(pid, 0)
        sleeps, reads, shell = ('sleep', '4'), ('bash', '-c', 'read x'), ('bash', '--norc', '-i'); ok('the terminal tells whether a command is at work', (g := [told(x) for x in ('', 'sleep 4', 'read x', 'stty raw; sleep 4')]) == ['waits', 'works', 'waits', 'waits'], g)
        ok('.. also through a second one behind it', (g := [told(relay(*x)) for x in (sleeps, reads, shell)] + [told(relay(*relay(*sleeps)), secs=1.2)]) == ['works', 'waits', 'waits', 'works'], g)
        ok('.. and when that one belongs to somebody else nobody can know, but for a shell in which nothing runs', (g := [told(relay(*x), True) for x in (sleeps, ('cat',), shell)]) == ['who knows', 'who knows', 'waits'], g)
        kind = next((k for k in s.SETTINGS if k.lower() in os.environ.get('XDG_CURRENT_DESKTOP', '').lower()), '')
        if kind: need = [w for w in s.SETTINGS[kind].replace('.', ' ').replace(',', ' ').replace(':', ' ').split() if w.startswith(kind.lower() + '4-') or w in ('gnome-control-center', 'systemsettings', 'cinnamon-settings', 'gsettings', 'xfconf-query')]; ok(f'the settings programs of {kind} are here', all(shutil.which(w) for w in need), ' '.join(w for w in need if not shutil.which(w)))
finally: shutil.rmtree(D, ignore_errors=True)
print('all right' if not bad else f'{bad} WRONG'); sys.exit(bool(bad))
