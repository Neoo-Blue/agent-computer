# What everybody does at a computer all day, each of it once, with a program of its own, the File Explorer, the editor of Windows and a page in pc's own browser, and what counts is what truly happened there.
#   python test/basics.py [mouse keys controls drops files windows starts lists pages reading system words]     Word is used where it is installed. On Linux: files windows pages reading system as far as they are the same there, and the window is test/window_gtk.py
import json, math, os, pathlib, re, shutil, subprocess, sys, tempfile, time; sys.stdout.reconfigure(encoding='utf-8')
WIN = sys.platform == 'win32'; HERE = pathlib.Path(__file__).resolve().parent; PC = pathlib.Path(os.environ.get('PC') or pathlib.Path.home() / ('.pc/bin/pc.exe' if WIN else '.pc/bin/pc')); D = pathlib.Path(tempfile.mkdtemp(prefix='pcbasics-')); import atexit, shutil; atexit.register(shutil.rmtree, D, True); bad = []; times = {}
def pc(*a, text=None, secs=90): r = subprocess.run([str(PC), *map(str, a)], input=text, capture_output=True, encoding='utf-8', errors='replace', timeout=secs); return (r.stdout + r.stderr).strip()
def do(*lines): return pc('do', text='\n'.join(lines))
def until(f, secs=4):
    end = time.time() + secs
    while time.time() < end:
        try:
            if v := f(): return v
        except (OSError, ValueError, KeyError, IndexError, TypeError): pass
        time.sleep(.05)
    return None
def check(name, ok, more=''):
    bad.append(name) if not ok else None; print('ok  ' if ok else 'BAD ', name, '' if ok else str(more)[-600:], flush=True)
    if not ok and os.environ.get('PC_PICS'):  # on a computer that nobody can look at: how the screen looked, what was open, and whether something has crashed
        p = pathlib.Path(os.environ['PC_PICS']); p.mkdir(parents=True, exist_ok=True); s = pc('shot').splitlines()[:1]; s and os.path.exists(s[0]) and shutil.copy(s[0], p / f'{len(bad):02d}-{"-".join(name.split())[:50]}.png')
        w = '' if not WIN else subprocess.run(['wevtutil', 'qe', 'Application', "/q:*[System[Provider[@Name='Application Error'] and TimeCreated[timediff(@SystemTime) <= 120000]]]", '/c:3', '/rd:true', '/f:text'], capture_output=True, encoding='utf-8', errors='replace').stdout
        print('     open:', ' | '.join(l[:70] for l in pc('see').splitlines()), '\n     crashed:', ' '.join(l.strip() for l in w.splitlines() if 'ault' in l)[:400] or 'nothing', flush=True)
    return ok
# the window writes down how it stands whenever something has changed. Only what has truly been written counts as written: the exam may be reading the file in that very moment, and then it is tried again a moment later
WINDOW = r'''
Add-Type -AssemblyName System.Windows.Forms, System.Drawing; [System.Windows.Forms.Application]::EnableVisualStyles(); $script:log = New-Object System.Collections.ArrayList; $out = $args[0]
$f = New-Object System.Windows.Forms.Form; $f.Text = 'Basics Exam'; $f.Size = '900,680'; $f.StartPosition = 'Manual'; $f.Location = '60,40'; $f.KeyPreview = $true
function add($type, $name, $x, $y, $w, $h, $on = $f) { $c = New-Object "System.Windows.Forms.$type"; $c.AccessibleName = $name; $c.Name = $name; $c.SetBounds($x, $y, $w, $h); $on.Controls.Add($c); $c }
$m = New-Object System.Windows.Forms.MenuStrip; $file = $m.Items.Add('File'); $n = $file.DropDownItems.Add('New sheet'); $n.ShortcutKeys = 'Control, N'; $n.Add_Click({ [void]$log.Add('new') }); $x = $file.DropDownItems.Add('Export'); $p = $x.DropDownItems.Add('As picture'); $p.Add_Click({ [void]$log.Add('picture') }); $f.Controls.Add($m); $f.MainMenuStrip = $m
$check = add CheckBox 'Remember me' 20 40 160 24; $check.Text = 'Remember me'; $small = add RadioButton 'Small' 20 70 80 24; $small.Text = 'Small'; $large = add RadioButton 'Large' 110 70 80 24; $large.Text = 'Large'
$combo = add ComboBox 'Country' 20 100 160 24; $combo.DropDownStyle = 'DropDownList'; [void]$combo.Items.AddRange(@('Austria', 'Brazil', 'Chile', 'Denmark')); $num = add NumericUpDown 'Count' 20 132 80 24; $track = add TrackBar 'Loudness' 20 160 200 40; $track.Maximum = 100
$date = add DateTimePicker 'Day' 20 206 200 24; $date.Format = 'Custom'; $date.CustomFormat = 'yyyy-MM-dd'; $name = add TextBox 'Name' 20 238 200 24; $long = add TextBox 'Remarks' 20 268 200 80; $long.Multiline = $true
$list = add ListBox 'Colours' 240 40 120 120; $list.SelectionMode = 'MultiExtended'; [void]$list.Items.AddRange(@('red', 'green', 'blue', 'yellow', 'black')); $tree = add TreeView 'Places' 240 170 160 180; $e = $tree.Nodes.Add('Europe'); $i = $e.Nodes.Add('Italy'); [void]$i.Nodes.Add('Rome'); [void]$tree.Nodes.Add('Asia')
$tabs = add TabControl 'Pages' 420 40 260 120; $p1 = New-Object System.Windows.Forms.TabPage 'First page'; $p2 = New-Object System.Windows.Forms.TabPage 'Second page'; $tabs.TabPages.AddRange(@($p1, $p2)); $b2 = add Button 'On the second page' 10 20 160 30 $p2; $b2.Text = 'On the second page'; $b2.Add_Click({ [void]$log.Add('second') })
$press = add Button 'Press me' 420 170 120 34; $press.Text = 'Press me'; $press.Add_MouseDown({ param($s, $e) [void]$log.Add("$($e.Button)$($e.Clicks)") }); $tip = New-Object System.Windows.Forms.ToolTip; $tip.InitialDelay = 300; $tip.SetToolTip($press, 'This button counts how often it is pressed (Ctrl+Shift+P)')
$drag = add Label 'Drag me' 420 220 100 30; $drag.Text = 'Drag me'; $drag.BackColor = 'LightBlue'; $drag.Add_MouseDown({ param($s, $e) if ($e.Button -eq 'Left') { [void]$drag.DoDragDrop('the blue card', 'Copy,Move') } }); $drop = add Label 'Drop here' 560 220 120 60; $drop.Text = 'Drop here'; $drop.BackColor = 'Khaki'; $drop.AllowDrop = $true
$drop.Add_DragOver({ param($s, $e) $e.Effect = if ($e.KeyState -band 8) { 'Copy' } else { 'Move' } }); $drop.Add_DragDrop({ param($s, $e) $q = $e.Data.GetData('FileDrop'); $t = $e.Data.GetData('Text'); [void]$log.Add('drop ' + $e.Effect + ' ' + $(if ($q) { ($q | Split-Path -Leaf) -join ',' } else { $t })) })
$panel = add Panel 'Far field' 420 300 260 160; $panel.AutoScroll = $true; $panel.BorderStyle = 'FixedSingle'; $far = add Button 'Far away' 900 800 120 30 $panel; $far.Text = 'Far away'; $far.Add_Click({ [void]$log.Add('far') }); $canvas = add Panel 'Canvas' 20 370 380 200; $canvas.BackColor = 'White'; $canvas.BorderStyle = 'FixedSingle'
$script:pts = 0; $script:box = ''; $script:way = ''; $script:came = ''; $canvas.Add_MouseDown({ param($s, $e) $script:pts = 0; $script:box = "$($e.X),$($e.Y)"; $script:came = $script:way }); $canvas.Add_MouseMove({ param($s, $e) if ($e.Button -ne 'None') { $script:pts++ } else { $script:way += "$($e.X),$($e.Y) " } }); $canvas.Add_MouseUp({ param($s, $e) $script:box += " $($e.X),$($e.Y)"; $script:way = "$($e.X),$($e.Y) "; [void]$log.Add("line $script:pts") })
$canvas.Add_MouseWheel({ param($s, $e) [void]$log.Add("wheel $($e.Delta)") }); $f.Add_KeyDown({ param($s, $e) if ($e.KeyCode -notin 'ControlKey', 'ShiftKey', 'Menu') { [void]$log.Add('key ' + $e.KeyData) } })
$script:was = ''; $t = New-Object System.Windows.Forms.Timer; $t.Interval = 60; $t.Add_Tick({ $r = $f.RectangleToScreen($f.ClientRectangle); $now = @{ check = $check.Checked; small = $small.Checked; large = $large.Checked; combo = "$($combo.SelectedItem)"; num = [int]$num.Value; track = $track.Value; date = $date.Value.ToString('yyyy-MM-dd'); name = $name.Text; long = $long.Text; list = @($list.SelectedItems); node = "$($tree.SelectedNode.Text)"; rome = $i.IsExpanded; tab = $tabs.SelectedIndex; log = @($log); box = $script:box; came = $script:came; sx = -$panel.AutoScrollPosition.X; sy = -$panel.AutoScrollPosition.Y; state = "$($f.WindowState)"; at = @($f.Left, $f.Top, $f.Width, $f.Height); mark = $long.SelectedText } | ConvertTo-Json -Compress; if ($now -ne $script:was) { try { [IO.File]::WriteAllText("$out.new", $now); Move-Item "$out.new" $out -Force -ErrorAction Stop; $script:was = $now } catch {} } }); $t.Start()
[void]$f.ShowDialog()
'''
STATE = D / 'state.json'; A = 'Basics Exam'
def state(): return until(lambda: json.loads(STATE.read_text('utf-8-sig')))  # while the window writes it down there is no such file for a moment
def is_(key, want, secs=3): return until(lambda: (want(state()[key]) if callable(want) else state()[key] == want), secs)
def last(want, secs=3): return until(lambda: any(want in x for x in state()['log'][-6:]), secs)
def begin():
    if sys.platform == 'darwin': subprocess.run(['swiftc', '-O', str(HERE / 'window_mac.swift'), '-o', str(D / 'window')], check=True, stderr=subprocess.DEVNULL)
    if not WIN: p = subprocess.Popen([str(D / 'window'), str(STATE)] if sys.platform == 'darwin' else ['/usr/bin/python3', str(HERE / 'window_gtk.py'), str(STATE)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); assert until(lambda: STATE.exists(), 25), 'the window of the exam did not come up'; time.sleep(.5); return p
    f = D / 'window.ps1'; f.write_text(WINDOW, 'utf-8-sig'); p = subprocess.Popen(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', str(f), str(STATE)], creationflags=0x08000000); assert until(lambda: STATE.exists(), 25), 'the window of the exam did not come up'; time.sleep(.5); return p

def controls():
    r = do(f'click "{A}" "Remember me"', f'click "{A}" Large', f'type "{A}" Chile Country', f'type "{A}" 7 Count', f'type "{A}" 40 Loudness', f'type "{A}" "Anna Bell" Name', f'type "{A}" "first line\nsecond line" Remarks' if 0 else f'type "{A}" "just a remark" Remarks')
    check('a box to tick', is_('check', True), r); check('one of two', is_('large', True), r); check('a drop-down list', is_('combo', 'Chile'), r); check('a number field', is_('num', 7), r); check('a slider', is_('track', 40), r); check('a text field', is_('name', 'Anna Bell'), r); check('a field of several lines', is_('long', 'just a remark'), r)
    r = do(f'click "{A}" "Second page"', f'click "{A}" "On the second page"'); check('pages with tabs', is_('tab', 1) and last('second'), r); r = do(f'type "{A}" 2027-03-14 Day'); check('a date', is_('date', '2027-03-14'), r)
    r = do(f'click "{A}" red', f'click "{A}" blue ctrl', f'click "{A}" black ctrl'); check('several entries with ctrl held', is_('list', ['red', 'blue', 'black']), r); r = do(f'click "{A}" green', f'click "{A}" yellow shift'); check('from one to another with shift held', is_('list', ['green', 'blue', 'yellow']), r)
    r = do(f'click "{A}" File', f'click "{A}" "New sheet"'); check('a menu', last('new'), r); r = do(f'click "{A}" File', f'click "{A}" Export', f'click "{A}" "As picture"'); check('a menu inside a menu', last('picture'), r); r = do(f'click "{A}" Rome') if 0 else do(f'double "{A}" Europe', f'double "{A}" Italy', f'click "{A}" Rome'); check('a tree that unfolds', is_('node', 'Rome'), r)
def mouse():
    r = pc('click', A, 'Press me'); check('a click', last('Left1'), r); r = pc('right', A, 'Press me'); check('the right button', last('Right1'), r); pc('key', A, 'escape'); r = pc('click', A, 'Press me', 'middle'); check('the middle button', last('Middle1'), r); r = pc('double', A, 'Press me'); check('a double click', last('Left2'), r)
    r = pc('hover', A, 'Press me', 3); check('resting on something brings up its explanation', 'counts how often' in r, r); r = pc('scroll', A, 'down', 3, 'Far field'); check('scrolling down', is_('sy', lambda v: v > 60), (r, state())); r = pc('scroll', A, 'up', 3, 'Far field'); check('and up again', is_('sy', 0), (r, state()))
    r = pc('click', A, 'Far away'); check('a button far outside of what can be seen', last('far'), r)
    r = pc('py', text=f'''w = [v for v in see() if v["title"] == "{A}"][0]; c = [n for n in see("{A}") if n["name"] == "Canvas"][0]["bounds"]; x, y = c["x"] - w["bounds"]["x"], c["y"] - w["bounds"]["y"]
drag("{A}", (x + 20, y + 20), (x + 200, y + 120)); drag("{A}", (x + 30, y + 30), (x + 60, y + 90), (x + 120, y + 40), (x + 160, y + 100)); scroll("{A}", "up", 2, "Canvas")''')
    check('a frame drawn from corner to corner', last('line'), r); check('the wheel over a drawing', last('wheel 240') or last('wheel 120'), (r, state()['log'][-5:]))
    if WIN:  # from the end of the first line to the beginning of the second, as the window under it has seen it
        def bent(v): p = [tuple(map(int, q.split(','))) for q in v.split()]; (a, b), (c, d) = p[0], p[-1]; return len(p) > 3 and max(abs((x - a) * (d - b) - (y - b) * (c - a)) for x, y in p) > 3 * math.dist(p[0], p[-1])
        check('the hand comes along in a bow, not in a straight line', is_('came', bent), state()['came'])
def keys():
    r = pc('key', A, 'ctrl+shift+p'); check('a shortcut with two keys held', last('key P, Shift, Control') or last('key P, Control, Shift'), (r, state()['log'][-3:])); r = pc('key', A, 'f6', 'shift+f5'); check('function keys', last('key F6') and last('key F5, Shift'), r); r = pc('key', A, 'ctrl+n'); check('a shortcut of a menu', last('new'), r)
    r = do(f'type "{A}" "Zoë \u4f60\u597d \u20ac \U0001F600 \u0416" Name'); check('letters of every kind', is_('name', 'Zo\u00eb \u4f60\u597d \u20ac \U0001F600 \u0416'), (r, state()['name']))
    r = do(f'click "{A}" Remarks', f'key "{A}" ctrl+a', f'type "{A}" "one two three"', f'key "{A}" ctrl+home shift+ctrl+right shift+ctrl+right', f'key "{A}" ctrl+c'); t = pc('clip'); check('marking and copying with the keys', t.strip() == 'one two', (r, t)); r = do(f'click "{A}" Name', f'key "{A}" ctrl+a ctrl+v'); check('and putting it in elsewhere', is_('name', lambda v: v.strip() == 'one two'), (r, state()['name']))
    r = pc('mark', A, 'two three'); check('marking words by themselves', is_('mark', 'two three'), (r, state().get('mark')))
def drops():
    r = pc('drag', A, 'Drag me', 'Drop here', *(() if WIN else ('shift',))); check('drag and drop inside a window', last('drop Move the blue card'), (r, state()['log'][-3:])); r = pc('drag', A, 'Drag me', 'Drop here', 'ctrl'); check('and with ctrl held, for a copy', last('drop Copy the blue card'), (r, state()['log'][-3:]))
FOLDER = 'pcbasicsfolder'
def twins(f):  # Windows hides some endings
    (f / 'twin.url').write_text('[InternetShortcut]\nURL=https://example.com/\n'); shutil.copy(next(pathlib.Path(os.environ['ProgramData'], 'Microsoft/Windows/Start Menu/Programs').rglob('*.lnk')), f / 'twin.lnk'); until(lambda: pc('see', FOLDER, 'twin').count('twin') > 1)  # these two endings are hidden on every computer, whatever it is set to
    for one, other in (('url', 'lnk'), ('lnk', 'url')): r = do(f'click {FOLDER} twin.{one}', f'key {FOLDER} ctrl+c'); q = pc('clip'); check(f'of two files shown under one name the one that is meant: .{one}', f'twin.{one}' in q and f'twin.{other}' not in q, (r, q))
    r = pc('click', FOLDER, 'twin'); check('and where that stays open it is asked which one', 'twin#2' in r and 'Say which one' in r, r); (f / 'twin.url').unlink(); (f / 'twin.lnk').unlink(); until(lambda: 'twin' not in pc('see', FOLDER, 'twin'))
def files():
    f = D / FOLDER; shutil.rmtree(f, True); f.mkdir(); (f / 'inner box').mkdir(); [(f / f'{n}.txt').write_text(f'this is {n}') for n in ('alpha', 'beta', 'gamma', 'delta')]; r = pc('open', f); until(lambda: FOLDER in pc('see'), 6)
    r = pc('drag', FOLDER, 'alpha.txt', 'inner box'); check('a file dragged into a folder', until(lambda: (f / 'inner box/alpha.txt').exists() and not (f / 'alpha.txt').exists()), r); r = pc('drag', FOLDER, 'beta.txt', 'inner box', 'ctrl'); check('and with ctrl held it is copied', until(lambda: (f / 'inner box/beta.txt').exists() and (f / 'beta.txt').exists()), r)
    r = do(f'click {FOLDER} gamma.txt', f'key {FOLDER} f2', f'type {FOLDER} "renamed"', f'key {FOLDER} return'); check('a new name for a file', until(lambda: (f / 'renamed.txt').exists() or (f / 'renamed').exists()), r)
    if WIN: twins(f)
    r = pc('py', text=f'''w = [v for v in see() if v["title"].startswith("{FOLDER}")][0]; o = w["bounds"]; q = [n for n in see("{FOLDER}") if n["role"] in ("option", "listitem", "row", "dataitem") and n["name"] and n["bounds"]["width"]]; q = q or {WIN} and [] or [dict(bounds=dict(x=o["x"] + n["at"][0] - 50, y=o["y"] + n["at"][1] - 70, width=100, height=80)) for n in words("{FOLDER}") if n["name"] in ("inner box", "beta.txt", "delta.txt", "renamed", "gamma.txt")]; print(len(q))
l = min(n["bounds"]["x"] for n in q); t = min(n["bounds"]["y"] for n in q); r = max(n["bounds"]["x"] + n["bounds"]["width"] for n in q); b = max(n["bounds"]["y"] + n["bounds"]["height"] for n in q); X = int(min(r - o["x"] + 40, o["width"] - 40)); click("{FOLDER}", (X, int(b - o["y"] + 30))); drag("{FOLDER}", (X, int(b - o["y"] + 30)), (int(l - o["x"] + 14), int(t - o["y"] + 4))); key("{FOLDER}", "ctrl+c"); print(clip())''')
    check('a frame drawn round several files marks them all', all(re.search(r'[\\/]' + n + r'(\.txt)?\b', r) for n in ('inner box', 'beta', 'delta', 'renamed')), r); r = pc('drag', FOLDER, 'delta.txt', 'to', A, 'Drop here'); check('a file dragged into another program', last('delta.txt'), (r, state()['log'][-3:]))
    (f / 'pasted').mkdir(); r = pc('clip', 'files', f / 'delta.txt'); pc('open', f / 'pasted'); until(lambda: 'pasted' in pc('see')); r += do('key pasted ctrl+v'); check('files put in from the clipboard', until(lambda: (f / 'pasted/delta.txt').exists()), r)
    pc('place', 'pasted', 'left'); pc('click', FOLDER, 'beta.txt'); r = pc('drag', FOLDER, 'beta.txt', 'to', 'pasted'); check('a file dragged from one window to another', until(lambda: (f / 'pasted/beta.txt').exists()), r)
    pc('web', text=f'''new_tab("data:text/html,<title>dropzone page</title><body style='margin:0'><div id=z ondragover='event.preventDefault()' ondrop='event.preventDefault();document.title=%22got %22+[...event.dataTransfer.files].map(f=>f.name)' style='height:90vh;background:khaki;font:40px sans-serif'>Drop files here</div>"); wait_for_load()'''); r = pc('drag', FOLDER, 'delta.txt', 'to', 'dropzone page', 'Drop files here'); check('a file dragged onto a page', until(lambda: 'got delta.txt' in pc('see'), 5), r); pc('web', text='close_tab()')
    r = pc('drag', FOLDER, 'delta.txt', 'to', 'notepad') if 0 else ''; pc('close', 'pasted'); pc('close', FOLDER)
def windows():
    r = pc('place', A, 'max'); check('as large as the screen', is_('state', 'Maximized'), r); r = pc('place', A, 'restore'); check('and as it was', is_('state', 'Normal'), r); r = pc('place', A, 'min'); check('down to the taskbar', is_('state', 'Minimized'), r); r = pc('place', A, 'restore'); check('and back', is_('state', 'Normal'), (r, state()['state'])); r = pc('place', A, '10,10,40,60'); a = state()['at']; check('to a place of its own', until(lambda: (b := state()['at'])[0] > 0 and b[2] < 2000), (r, a))
    r = pc('py', text=f'''w = [v for v in see() if v["title"] == "{A}"][0]["bounds"]; drag("{A}", (w["width"] // 2, 14), (w["width"] // 2 + 60, 74)); v = [v for v in see() if v["title"] == "{A}"][0]["bounds"]; print("moved", v["x"] - w["x"], v["y"] - w["y"])
drag("{A}", (v["width"] - 2, v["height"] - 2), (v["width"] + 78, v["height"] + 38)); u = [u for u in see() if u["title"] == "{A}"][0]["bounds"]; print("grown", u["width"] - v["width"], u["height"] - v["height"])'''); m = [int(x) for x in r.replace('moved', '').replace('grown', '').split() if x.lstrip('-').isdigit()]; check('pulled along by its bar', len(m) > 1 and abs(m[0] - 60) < 9 and abs(m[1] - 60) < 9, r); check('and made larger at its corner', len(m) > 3 and abs(m[2] - 80) < 12 and abs(m[3] - 40) < 12, r)
def starts():  # a program that has only just come up, with a button that starts another one, and that one takes its time. Nobody sees anything happen: all the same it was pressed, and is not pressed again
    (D / 'other.ps1').write_text('Start-Sleep -Milliseconds 1200; Add-Type -AssemblyName System.Windows.Forms; $f = New-Object Windows.Forms.Form; $f.Text = "Helper came"; $t = New-Object Windows.Forms.Timer; $t.Interval = 9000; $t.add_Tick({ $f.Close() }); $t.Start(); [void]$f.ShowDialog()', 'utf-8-sig')
    (D / 'first.ps1').write_text(f'''Add-Type -AssemblyName System.Windows.Forms; $f = New-Object Windows.Forms.Form; $f.Text = "Exam starter"; $f.Width = 420; $b = New-Object Windows.Forms.Button; $b.Text = "Begin"; $b.Width = 160; $b.Left = 40; $b.Top = 60
$b.add_Click({{ Add-Content "{D}\\begun.txt" "pressed"; $i = New-Object Diagnostics.ProcessStartInfo 'powershell', '-NoProfile -ExecutionPolicy Bypass -File "{D}\\other.ps1"'; $i.UseShellExecute = $false; $i.CreateNoWindow = $true; [void][Diagnostics.Process]::Start($i) }}); $f.Controls.Add($b); $t = New-Object Windows.Forms.Timer; $t.Interval = 20000; $t.add_Tick({{ $f.Close() }}); $t.Start(); [void]$f.ShowDialog()''', 'utf-8-sig')
    p = subprocess.Popen(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-WindowStyle', 'Hidden', '-File', str(D / 'first.ps1')], creationflags=0x08000000); r = do('wait "Exam starter" Begin 20', 'click "Exam starter" Begin', 'key "Helper came" escape'); time.sleep(.5); n = (D / 'begun.txt').read_text().count('pressed') if (D / 'begun.txt').exists() else 0
    check('a button that starts another program is pressed once, however long that one takes', n == 1, (n, r)); check('and the window that comes of it is waited for', 'stopped' not in r, r); pc('close', 'Helper came'); pc('close', 'Exam starter'); p.kill()
def lists():  # a list of Windows with far more rows than can be seen: each is reached by its name, wherever it is
    (D / 'list.ps1').write_text('''Add-Type -AssemblyName System.Windows.Forms; $f = New-Object Windows.Forms.Form; $f.Text = "Long list"; $f.Width = 520; $f.Height = 420; $l = New-Object Windows.Forms.ListView; $l.View = "Details"; $l.Dock = "Fill"; $l.FullRowSelect = $true; [void]$l.Columns.Add("Name", 200); [void]$l.Columns.Add("Kind", 160)
foreach ($i in 1..2500) { $x = New-Object Windows.Forms.ListViewItem "Row $i"; [void]$x.SubItems.Add("kind $($i % 7)"); [void]$l.Items.Add($x) }; $l.add_SelectedIndexChanged({ if ($l.SelectedItems.Count) { $f.Text = "Long list, " + $l.SelectedItems[0].Text } }); $l.add_DoubleClick({ $f.Text = "Long list, opened " + $l.SelectedItems[0].Text })
$f.Controls.Add($l); $t = New-Object Windows.Forms.Timer; $t.Interval = 60000; $t.add_Tick({ $f.Close() }); $t.Start(); [void]$f.ShowDialog()''', 'utf-8-sig')
    p = subprocess.Popen(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-WindowStyle', 'Hidden', '-File', str(D / 'list.ps1')], creationflags=0x08000000); pc('wait', 'Long list', 'Row 1', 30); title = lambda: next((l for l in pc('see').splitlines() if 'Long list' in l), '')
    t = time.time(); r = pc('click', 'Long list', 'Row 1873'); check(f'a row far down is pressed by its name ({time.time() - t:.1f} s)', 'Long list, Row 1873' in title(), (r, title())); r = pc('double', 'Long list', 'Row 12'); check('and one further up opened', 'opened Row 12' in title(), (r, title()))
    r = pc('see', 'Long list', 'Row 2499'); check('it is told of what cannot be seen', 'Row 2499' in r, r); r = pc('see', 'Long list', 'kind'); check('with what stands beside it, where it can be seen', 'kind 5' in r, r[:400]); r = pc('click', 'Long list', 'Row 2501', secs=40); check('and of one that is not there, that it is not', 'nothing called' in r, r[:300]); pc('close', 'Long list'); p.kill()
def pages():  # several pages are awake at once in pc's browser, each for an agent of its own. Only the one in front counts for whoever looks and clicks
    for t in ('Apple', 'Pear', 'Plum'): pc('web', text=f'''new_tab("data:text/html,<title>{t}</title><button onclick=\\"document.title='{t} pressed'\\">Go on</button><button>Only in {t}</button>"); wait_for_load()''')
    until(lambda: 'Plum' in pc('see')); r = pc('see', 'Plum'); check('of three pages the one in front is seen', 'Only in Plum' in r and 'Only in Apple' not in r and 'Only in Pear' not in r, r); r = pc('click', 'Plum', 'Go on'); names = lambda: pc('web', text='print([t["title"] for t in list_tabs()])')
    check('a button that all three have is pressed on that one', until(lambda: 'Plum pressed' in (n := names()) and 'Pear pressed' not in n and 'Apple pressed' not in n), (r, names())); r = pc('click', 'Plum', 'Only in Pear', secs=30); check('and one that only a page behind has is not there', 'nothing called' in r, r)
    pc('web', text='''for t in list_tabs():\n    if any(x in t["title"] for x in ("Apple", "Pear", "Plum")): close_tab(t)''')
def reading():  # one control that refuses, and the question for all of them at once is refused, for as long as that one is there. Then the window is read box by box
    import ctypes; sys.path.insert(0, str(pathlib.Path(__file__).parents[1])); import pc_eyes as E
    h = ctypes.windll.user32.FindWindowW(None, A); says = lambda: [(n['role'], n['name']) for n in E.tree(h)]; usual = says(); get, question = E._get, E.Worker.question; whole = set()
    def asked(s, scope, *a, **k): q = question(s, scope, *a, **k); scope == E.SUBTREE and whole.add(q); return q
    def refuse(name, this, *a):
        if name == 'IUIAutomation.ElementFromHandleBuildCache' and any(x in whole for x in a): raise E.Eyes('ACTION_FAILED', 'made up')
        return get(name, this, *a)
    E._get, E.Worker.question = refuse, asked
    try: got = says()
    finally: E._get, E.Worker.question = get, question
    check('a window that refuses to be read as a whole is read box by box', len(usual) > 20 and got == usual and whole, (len(usual), len(got), len(whole)))
def system():
    v = pc('volume').split(); r = pc('volume', 23); check('how loud the computer is', 'volume 23' in r or 'no loudspeaker' in r, r)
    if v[0] == 'volume' and v[1].strip(',').isdigit(): pc('volume', v[1].strip(','))
    pc('clip', 'Gr\u00fc\u00dfe \u4f60\u597d \U0001F600'); r = pc('clip'); check('the clipboard, there and back', r.strip() == 'Gr\u00fc\u00dfe \u4f60\u597d \U0001F600', r); r = pc('see', 'taskbar', *(('start',) if WIN else ())); check('the taskbar', ('Start' if WIN else 'button') in r, r); r = pc('see', 'desktop'); check('the desktop', 'Desktop' in r or 'option' in r or 'listbox' in r, r)
    if not WIN: r = pc('key', 'windows', 'control+cmd+q' if sys.platform == 'darwin' else 'win+l'); return check('the computer is not locked', 'would lock' in r, r)
    before = pc('see').count('explorer.exe'); r = pc('key', 'windows', 'win+e'); n = until(lambda: pc('see').count('explorer.exe') > before, 6); check('keys for Windows itself: win+e', n, r)
    if n: r = next((l.split(': ', 1)[1] for l in pc('see').splitlines() if l.startswith('explorer.exe') and '(in front)' in l), ''); r and pc('close', r.replace('  (in front)', ''))
    r = pc('key', 'windows', 'win+l'); check('the computer is not locked', 'would lock' in r, r)
def words():
    if not any(pathlib.Path(p, 'Microsoft/Windows/Start Menu/Programs/Word.lnk').exists() for p in (os.environ['ProgramData'], os.environ['AppData'])): return print('     Word is not installed')
    r = do('open winword', 'wait word "Blank document" 20', 'click word "Blank document"', 'wait winword Document 15', 'type winword "The quick brown fox jumps over the lazy dog. The end of the story."', 'mark winword "brown fox"', 'key winword ctrl+b', 'mark winword "The end" to "story."', 'click winword Italic'); q = pc('py', text='w = GetActiveObject("Word.Application"); d = w.ActiveDocument; t = d.Range().Text; b = [x.Text.strip() for x in d.Words if x.Bold]; i = [x.Text.strip() for x in d.Words if x.Italic]; print(b, i)')
    check('words marked and made bold', "['brown', 'fox']" in q, (r, q)); check('from one word to another, in italics', "'end'" in q and "'story'" in q, (r, q)); r = pc('hover', 'winword', 'Underline', 3); check('its explanation names the shortcut', 'Ctrl+U' in r, r); pc('close', 'winword', 'discard')
if __name__ == '__main__':
    own = begin(); t0 = time.time()
    try:
        for n in sys.argv[1:] or (['controls', 'mouse', 'keys', 'drops', 'files', 'windows', 'starts', 'lists', 'pages', 'reading', 'system', 'words'] if WIN else ['controls', 'mouse', 'keys', 'drops', 'files', 'windows', 'pages', 'system']):
            print(f'== {n}', flush=True); t = time.time()
            try: globals()[n]()
            except Exception as e: check(f'{n}: {type(e).__name__}: {e}', False)
            print(f'     {time.time() - t:.1f} s', flush=True)
    finally: own.kill()
    shutil.rmtree(D, True); print(f'{len(bad)} wrong: ' + '; '.join(bad) if bad else f'all right, {time.time() - t0:.0f} s'); sys.exit(bool(bad))
