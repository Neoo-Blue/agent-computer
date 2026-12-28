"""Programs that run as administrator, used by a pc that has ordinary rights only: pc admin on, and then everything goes through to them.
Only for a computer that nobody uses (GitHub), and there with the rights of an administrator: it sets up a task of Windows and takes it away again. The pc under test is started with ordinary rights, as an agent has them."""
import ctypes as C, ctypes.wintypes as W, json, os, pathlib, subprocess, sys, tempfile, threading, time; sys.stdout.reconfigure(encoding='utf-8')
PC = str(pathlib.Path.home() / '.pc/bin/pc.exe'); bad = []
if sys.argv[1:2] == ['inner']:  # this one has ordinary rights
    a = json.loads(sys.argv[2]); r = subprocess.run(a['cmd'], input=a.get('text'), capture_output=True, encoding='utf-8', errors='replace', timeout=a['secs']); pathlib.Path(sys.argv[3]).write_text(json.dumps([r.returncode, r.stdout + r.stderr]), 'utf-8'); sys.exit()
if sys.platform != 'win32' or not os.environ.get('CI') and '--here' not in sys.argv: sys.exit(print('left out: this is for a computer that nobody uses'))
K, A = C.WinDLL('kernel32', use_last_error=True), C.WinDLL('advapi32', use_last_error=True); H = C.c_void_p; K.CloseHandle.argtypes = [H]; A.SaferCloseLevel.argtypes = [H]
class Start(C.Structure): _fields_ = [('cb', W.DWORD), ('a', W.LPWSTR), ('desk', W.LPWSTR), ('title', W.LPWSTR), *((n, W.DWORD) for n in 'x y w h cw ch fill flags'.split()), ('show', W.WORD), ('b', W.WORD), ('c', H), ('i', H), ('o', H), ('e', H)]
class Info(C.Structure): _fields_ = [('proc', H), ('thread', H), ('pid', W.DWORD), ('tid', W.DWORD)]
class Label(C.Structure): _fields_ = [('sid', H), ('attr', W.DWORD)]
for f, *t in ((A.SaferCreateLevel, W.DWORD, W.DWORD, W.DWORD, C.POINTER(H), H), (A.SaferComputeTokenFromLevel, H, H, C.POINTER(H), W.DWORD, H), (A.ConvertStringSidToSidW, W.LPCWSTR, C.POINTER(H)), (A.SetTokenInformation, H, C.c_int, H, W.DWORD), (A.CreateProcessAsUserW, H, W.LPCWSTR, W.LPWSTR, H, H, W.BOOL, W.DWORD, H, W.LPCWSTR, C.POINTER(Start), C.POINTER(Info)), (K.WaitForSingleObject, H, W.DWORD), (K.CloseHandle, H)): f.argtypes = t
def need(ok, what): ok or sys.exit(f'{what} failed: {C.WinError(C.get_last_error())}')
def plain(*cmd, text=None, secs=60):  # a command with the rights of an ordinary user: the same person, but no administrator
    lv, tok, sid = H(), H(), H(); need(A.SaferCreateLevel(2, 0x20000, 1, C.byref(lv), None), 'SaferCreateLevel'); need(A.SaferComputeTokenFromLevel(lv, None, C.byref(tok), 0, None), 'SaferComputeTokenFromLevel')
    need(A.ConvertStringSidToSidW('S-1-16-8192', C.byref(sid)), 'the level'); need(A.SetTokenInformation(tok, 25, C.byref(Label(sid, 0x20)), C.sizeof(Label) + 12), 'SetTokenInformation')
    out = pathlib.Path(tempfile.mktemp(suffix='.json')); line = subprocess.list2cmdline([sys.executable, __file__, 'inner', json.dumps({'cmd': cmd, 'text': text, 'secs': secs}), str(out)]); s, i = Start(cb=C.sizeof(Start)), Info()
    need(A.CreateProcessAsUserW(tok, None, C.create_unicode_buffer(line), None, None, False, 0x08000000, None, None, C.byref(s), C.byref(i)), 'CreateProcessAsUser'); K.WaitForSingleObject(i.proc, (secs + 10) * 1000)
    [K.CloseHandle(q) for q in (i.proc, i.thread, tok)]; A.SaferCloseLevel(lv)  # after ninety calls Windows had none left
    code, said = json.loads(out.read_text('utf-8')) if out.exists() else (-1, 'nothing came back'); out.unlink(missing_ok=True); return code, said.strip()
def check(name, ok, more=''): ok or bad.append(name); print('ok  ' if ok else 'BAD ', name, '' if ok else str(more)[-900:], flush=True)
def pc(*a, text=None, secs=60): return plain(PC, *a, text=text, secs=secs)
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import pc_hands as hands, winreg
asked = []; shuts = [False]
def person():  # somebody who sits there and says "Just once", the button in the middle, whenever pc asks. SHUTS: they shut the window at once, which is a no
    while True:
        if (h := hands.U.FindWindowW(None, 'pc asks')) and hands.U.IsWindowVisible(h):
            if shuts[0]: asked.append(time.time()); hands.U.PostMessageW(h, 0x10, 0, 0); time.sleep(.2); continue
            time.sleep(.6); x, y, w, t = hands.frame(h); asked.append(time.time()); hands.click(h, x + w // 2, y + t - 30); time.sleep(1.5)
        time.sleep(.02 if shuts[0] else .1)
threading.Thread(target=person, daemon=True).start()
def level_of(name): p = [p for p, _, n in hands.processes() if n == name]; return max((hands.level(q) or 0 for q in p), default=0)

code, said = plain('whoami', '/groups'); check('the pc under test has ordinary rights', 'S-1-16-8192' in said and hands.level(0) >= 0x3000, (hands.level(0), said))
code, said = pc('open', 'regedit', 'admin'); check('before it is set up it says what the person can do', code != 0 and 'pc admin on' in said, (code, said))
r = subprocess.run([PC, 'admin', 'on'], capture_output=True, encoding='utf-8', errors='replace', timeout=240); print('     ' + (r.stdout + r.stderr).strip().replace('\n', '\n     ')[:600]); err = pathlib.Path(os.environ['ProgramData'], 'pc-admin-error.txt'); check('it is set up', (pathlib.Path(os.environ['ProgramFiles']) / 'pc/data/ready').exists(), err.read_text('utf-8', 'replace') if err.exists() else '')
was = 0
def why():  # when it does not answer: what became of the task, and what runs
    print('     the task, asked by an ordinary user:', plain('schtasks', '/run', '/tn', 'pc (admin)')); time.sleep(4); print('     ' + subprocess.run('schtasks /query /tn "pc (admin)" /v /fo list', shell=True, capture_output=True, encoding='utf-8', errors='replace').stdout.strip().replace('\n', '\n     ')[:1800])
    print('     pythonw:', [(p, hex(hands.level(p) or 0), hands.line_of(p)[-200:]) for p, _, n in hands.processes() if n == 'pythonw.exe']); print('     pipes:', [p for p in os.listdir(r'\\.\pipe\\') if p.startswith('pc-')])
    P = pathlib.Path(os.environ['ProgramFiles']) / 'pc'; r = subprocess.run([str(P / 'python/python.exe'), '-I', '-c', f"import sys; sys.path.insert(0, r'{P / 'app'}'); sys.argv = ['pc', 'serve', 'admin']; import pc; print('loads', pc.NAT, pc.RAISED, pc.ADMIN)"], capture_output=True, encoding='utf-8', errors='replace', timeout=60); print('     its program:', (r.stdout + r.stderr).strip()[-900:])
try:
    t = time.time(); code, said = pc('open', 'regedit', 'admin'); code and why(); check(f'a program is opened as administrator, without a question from Windows ({time.time() - t:.1f} s)', code == 0 and 'regedit' in said.lower(), (code, said)); check('and the person was asked by pc, once', len(asked) == 1, asked); check('and that is what it runs as', level_of('regedit.exe') >= 0x3000, hex(level_of('regedit.exe')))
    code, said = pc('see', 'regedit'); check('it is read', 'HKEY_CURRENT_USER' in said, said)
    t = time.time(); code, said = pc('do', text='[regedit]\ndouble HKEY_CURRENT_USER\nwait Software\nclick Software\nkey alt e n k\nwait "New Key"\ntype "pc-exam"\nkey return\n'); time.sleep(.5)
    try: winreg.CloseKey(winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Software\pc-exam')); made = True
    except OSError: made = False
    check(f'a whole job is done in it: a new key in the registry ({time.time() - t:.1f} s)', made, said)
    code, said = pc('look', 'regedit'); check('and it is looked at', code == 0, said); code, said = pc('close', 'regedit'); check('and closed', level_of('regedit.exe') == 0, said)
    # a service of Windows is switched off in its window, and on again: another kind of program, a list, a dialog, a drop-down list
    def begins():
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r'SYSTEM\CurrentControlSet\Services\Spooler') as k: return winreg.QueryValueEx(k, 'Start')[0]
    was = begins(); code, said = pc('open', 'services.msc'); check('a tool of Windows is opened with those rights by itself, now that they are there', code == 0 and level_of('mmc.exe') >= 0x3000, (hex(level_of('mmc.exe')), said[:300]))
    for how, want in (('Disabled', 4), ('Manual', 3)):
        t = time.time(); code, said = pc('do', text=f'[services]\ndouble "Print Spooler"\nwait "Print Spooler Properties"\ntype "{how}" "Startup type:"\nclick OK\n'); time.sleep(.5); check(f'the service is set to {how} ({time.time() - t:.1f} s)', begins() == want, (begins(), said))
    code, said = pc('see', 'services', 'Print Spooler'); check('and its list tells it', 'Manual' in said, said)
    code, said = pc('scroll', 'services', 'down', '3'); check('the wheel turns there', code == 0, said); code, said = pc('place', 'services', 'left'); check('and the window can be put to the left', code == 0, said); code, said = pc('close', 'services'); end = time.time() + 5
    while level_of('mmc.exe') and time.time() < end: time.sleep(.1)
    check('closed as well', level_of('mmc.exe') == 0, said)
    n = len(asked); shuts[0] = True; t = time.time(); out = [pc('open', 'regedit', 'admin', secs=30) for _ in range(30)]; shuts[0] = False   # one of sixteen never came up, and the call hung
    check(f'thirty questions one after the other: each comes up, and a no is a no ({time.time() - t:.0f} s)', len(asked) - n == 30 and all('did not allow' in x[1] for x in out) and not level_of('regedit.exe'), (len(asked) - n, [x for x in out if 'did not allow' not in x[1]]))
    code, said = pc('open', 'notepad'); check('ordinary programs keep ordinary rights', code == 0 and level_of('notepad.exe') < 0x3000, (hex(level_of('notepad.exe')), said[:300]))
finally:
    was and subprocess.run(['sc', 'config', 'Spooler', 'start=', {2: 'auto', 3: 'demand', 4: 'disabled'}[was]], capture_output=True)
    try: winreg.DeleteKey(winreg.HKEY_CURRENT_USER, r'Software\pc-exam')
    except OSError: pass
    r = subprocess.run([PC, 'admin', 'off'], capture_output=True, encoding='utf-8', errors='replace', timeout=240); check('it is taken away again', not (pathlib.Path(os.environ['ProgramFiles']) / 'pc').exists(), r.stdout + r.stderr)
print('all right' if not bad else f'{len(bad)} wrong: ' + '; '.join(bad)); sys.exit(bool(bad))
