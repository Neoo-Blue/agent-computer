"""What an agent has to know about the system it works on before it changes anything there: pc system.
The first part is read from this computer at that moment, never guessed. The second is what holds for every computer of that kind, and is only what costs somebody time or files when it is not known.
python pc_system.py prints it without the rest of pc."""
import os, pathlib, platform, re, shutil, subprocess, sys
WIN, MAC = sys.platform == 'win32', sys.platform == 'darwin'
def said(*a, secs=4):  # what a command prints. '' when there is none of that name, or it does not answer
    try: return subprocess.run(a, stdin=subprocess.DEVNULL, capture_output=True, encoding='utf-8', errors='replace', timeout=secs, **({'creationflags': 0x08000000} if WIN else {})).stdout.strip()
    except (OSError, subprocess.SubprocessError): return ''
def there(*names): return [n for n in names if shutil.which(n)]
def free(p):
    try: d = shutil.disk_usage(p); return f'{d.free / 1e9:.0f} of {d.total / 1e9:.0f} GB free'
    except OSError: return ''

# ---- Linux
SETTINGS = {'XFCE': 'pc open xfce4-settings-manager. One page: xfce4-display-settings, xfce4-keyboard-settings, xfce4-mouse-settings, xfce4-appearance-settings, xfce4-power-manager-settings. In the shell: xfconf-query -l, then xfconf-query -c xsettings -lv',
            'GNOME': 'pc open gnome-control-center. One page: gnome-control-center display (wifi, network, bluetooth, sound, power, keyboard, mouse, printers, applications, privacy, region, info-overview). In the shell: gsettings list-recursively org.gnome.desktop.interface',
            'KDE': 'pc open systemsettings. One page: systemsettings kcm_kscreen (kcm_networkmanagement, kcm_pulseaudio, kcm_keyboard, kcm_users). In the shell: kreadconfig6 and kwriteconfig6',
            'X-Cinnamon': 'pc open cinnamon-settings. One page: cinnamon-settings display. In the shell: gsettings', 'MATE': 'pc open mate-control-center. In the shell: gsettings', 'LXQt': 'pc open lxqt-config'}
HOLDS = {'primary': 'ctrl', 'control': 'ctrl', 'ctrl': 'ctrl', 'alt': 'alt', 'mod1': 'alt', 'shift': 'shift', 'super': 'win', 'meta': 'win', 'mod4': 'win'}
CALLED = {'page_up': 'pageup', 'prior': 'pageup', 'pgup': 'pageup', 'page_down': 'pagedown', 'next': 'pagedown', 'pgdown': 'pagedown', 'print': 'printscreen', 'menu': 'apps', 'grave': '`', 'above_tab': '`', 'comma': ',', 'period': '.', 'slash': '/', 'backslash': '\\', 'semicolon': ';', 'apostrophe': "'", 'bracketleft': '[', 'bracketright': ']', 'equal': '=', 'ins': 'insert', 'del': 'delete', 'esc': 'escape', 'enter': 'return', 'super_l': 'win'}
DOES = {'xflock4': 'lock the screen', 'xkill': 'end a program by a click on its window', 'xfce4-session-logout': 'log out, restart, shut down', 'xfce4-appfinder': 'find and start a program', 'xfce4-appfinder --collapsed': 'run a command', 'xfce4-appfinder -c': 'run a command', 'xfdesktop --menu': 'menu of the desktop', 'xfce4-popup-applicationsmenu': 'menu of programs', 'xfce4-popup-whiskermenu': 'menu of programs', 'xfce4-screenshooter': 'picture of the screen', 'xfce4-screenshooter -w': 'picture of the window', 'xfce4-screenshooter -r': 'picture of a part of the screen', 'xfce4-taskmanager': 'Task Manager', 'xfce4-display-settings --minimal': 'second screen', 'thunar': 'open the file manager',
        'close': 'close the window', 'minimize': 'hide the window', 'maximize': 'maximize the window', 'panel run dialog': 'run a command', 'screensaver': 'lock the screen', 'home': 'open the file manager', 'terminal': 'open the terminal', 'www': 'open the browser', 'overlay key': 'overview, and find a program', 'show screenshot ui': 'picture of a part of the screen, or film it', 'screenshot': 'picture of the screen', 'cycle windows': 'go to another window', 'popup menu': 'menu of the window', 'activate window menu': 'menu of the window'}
def combo(s):  # <Primary><Alt>t or Meta+Shift+T, as pc writes it: ctrl+alt+t. '' for what a usual keyboard does not have
    *held, k = [x.strip().lower() for x in re.findall(r'[^<>+]+|\+$', s)] or ['']; k = CALLED.get(k, 'plus' if k == '+' else re.sub(r'^kp_(?=\d$)', 'numpad', k)); held = {HOLDS.get(x) for x in held}
    return '' if None in held or not re.fullmatch(r"[a-z0-9`,./;'\[\]\\=]|f\d\d?|numpad\d|win|up|down|left|right|home|end|page(up|down)|tab|space|escape|return|delete|insert|backspace|plus|minus|printscreen|apps", k) else '+'.join([*(x for x in ('ctrl', 'win', 'alt', 'shift') if x in held), k])
def keys():  # [[what, keys]]: what this desktop does by itself when they are pressed, read from its own settings, so that what the person has changed counts
    desk = os.environ.get('XDG_CURRENT_DESKTOP', '').lower(); rows = []
    if WIN or MAC: return rows
    if 'xfce' in desk:
        t = [x for x in re.findall(r'^/(commands|xfwm4)/(custom|default)/(\S+)\s+(.+)$', said('xfconf-query', '-c', 'xfce4-keyboard-shortcuts', '-lv'), re.M)]; own = {a for a, b, k, _ in t if b == 'custom' and k == 'override'}
        rows = [(re.sub(r'^exo-open --launch (\w+)', lambda m: 'open the ' + re.sub(r'(?<=[a-z])(?=[A-Z])', ' ', m[1]).lower(), re.sub(r'_key$', '', what).replace('_', ' ') if a == 'xfwm4' else what), k) for a, b, k, what in t if (b == 'custom') == (a in own)]
    elif 'kde' in desk:
        f = pathlib.Path(os.environ.get('XDG_CONFIG_HOME') or pathlib.Path.home() / '.config') / 'kglobalshortcutsrc'
        rows = [(v[-1], v[0].split('\\t')[0]) for v in (x.split(',') for x in re.findall(r'^[^=\n]+=(.+)$', f.read_text(errors='replace') if f.exists() else '', re.M)) if len(v) > 2 and v[0] != 'none']
    else:
        own = 'org.gnome.settings-daemon.plugins.media-keys'; names = ('org.cinnamon.desktop.keybindings', 'org.cinnamon.desktop.keybindings.wm', 'org.cinnamon.desktop.keybindings.media-keys') if 'cinnamon' in desk else ('org.mate.Marco.global-keybindings', 'org.mate.Marco.window-keybindings', 'org.mate.SettingsDaemon.plugins.media-keys') if 'mate' in desk else (own, 'org.gnome.shell.keybindings', 'org.gnome.mutter', 'org.gnome.mutter.keybindings', 'org.gnome.desktop.wm.keybindings')
        rows = [(n.replace('-', ' '), k) for name in names for n, v in re.findall(r'^\S+ (\S+) (.*)$', said('gsettings', 'list-recursively', name), re.M) for k in [next((k for k in re.findall(r"'([^']*)'", v) if combo(k)), '')]]
        for p in re.findall(r"'(/[^']+/)'", said('gsettings', 'get', own, 'custom-keybindings') if own in names else '')[:12]: g = lambda k: said('gsettings', 'get', f'{own}.custom-keybinding:{p}', k).strip("'"); rows.insert(0, (g('name'), g('binding')))
    return [[DOES.get(a.strip(), a.strip()), c] for a, k in rows if (c := combo(k)) and a.strip() and not re.search(r'workspace (?:[2-9]|1\d)$|application [2-9]$|^(up|down|left|right|cancel)$', a)]
def linux():
    rel = dict(re.findall(r'^(\w+)="?([^"\n]*)', pathlib.Path('/etc/os-release').read_text(errors='replace') if os.path.exists('/etc/os-release') else '', re.M)); desk = os.environ.get('XDG_CURRENT_DESKTOP', ''); kind = next((k for k in SETTINGS if k.lower() in desk.lower()), '')
    yield 'system', f"{rel.get('PRETTY_NAME', 'Linux')}, kernel {platform.release()}, {platform.machine()}"
    yield 'desktop', f"{desk or 'not named'} on {os.environ.get('XDG_SESSION_TYPE') or ('Wayland' if os.environ.get('WAYLAND_DISPLAY') else 'X11')}"
    yield 'settings', SETTINGS.get(kind, 'not known for this desktop: pc see taskbar, or the menu of programs')
    by = {'apt': 'sudo apt install NAME', 'dnf': 'sudo dnf install NAME', 'pacman': 'sudo pacman -S NAME', 'zypper': 'sudo zypper install NAME', 'apk': 'sudo apk add NAME', 'snap': 'sudo snap install NAME', 'flatpak': 'flatpak install flathub ID', 'nix-env': 'nix-env -iA nixpkgs.NAME', 'brew': 'brew install NAME'}
    yield 'programs come with', '; '.join(by[n] for n in there(*by)) or 'no package manager found'
    yield 'rights', 'you are root: nothing here stops a wrong command' if os.getuid() == 0 else 'sudo works without a password, and pc open NAME admin starts a program with these rights' if subprocess.run(['sudo', '-n', 'true'], capture_output=True).returncode == 0 else 'sudo asks for a password, which only the person types. pc admin on asks them once, and from then on it works without' if there('sudo') else 'no sudo here'
    lie = [pathlib.Path(d) / 'applications' for d in ((os.environ.get('XDG_DATA_HOME') or os.path.expanduser('~/.local/share')) + ':' + (os.environ.get('XDG_DATA_DIRS') or '/usr/local/share:/usr/share') + ':/var/lib/snapd/desktop:/var/lib/flatpak/exports/share').split(':')]
    what = lambda *a: next((v.removesuffix('.desktop') for v in [said(*a)] if v and any((d / v).exists() for d in lie)), '')  # some are named there that are not installed
    yield 'opens with', ', '.join(f'{n}: {v}' for n, t in (('web', 'text/html'), ('folders', 'inode/directory'), ('text', 'text/plain'), ('PDF', 'application/pdf'), ('pictures', 'image/png')) if (v := what('xdg-mime', 'query', 'default', t))) or 'nothing is set (xdg-mime query default TYPE)'
    f = pathlib.Path(os.environ.get('XDG_CONFIG_HOME') or pathlib.Path.home() / '.config') / 'user-dirs.dirs'; d = dict(re.findall(r'^XDG_(\w+)_DIR="([^"]+)"', f.read_text(errors='replace') if f.exists() else '', re.M))
    yield 'folders', ', '.join(f'{k.lower()} {os.path.expandvars(v)}' for k, v in d.items() if k in ('DESKTOP', 'DOWNLOAD', 'DOCUMENTS', 'PICTURES')) or f'{pathlib.Path.home()} (this desktop has named no others)'
    k = dict(re.findall(r'(\w+):\s*(\S+)', said('setxkbmap', '-query'))); yield 'keyboard', k.get('layout', '') + (f" ({k['variant']})" if k.get('variant') else '')
    yield 'language', os.environ.get('LC_ALL') or os.environ.get('LC_MESSAGES') or os.environ.get('LANG') or 'C'
    yield 'services', 'systemd: systemctl status NAME, systemctl --user, journalctl -u NAME -n 50' if os.path.isdir('/run/systemd/system') else 'no systemd runs here: service NAME status, or the processes themselves'
    yield 'disk', free(pathlib.Path.home())
LINUX = '''Names of files: a.txt and A.txt are two files. A name that begins with a dot is hidden (ls -a, ctrl+h in most file managers). Nothing is run by its ending: what counts is chmod +x.
rm deletes for good. Into the bin: gio trash FILE (gio trash --list tells what is in it, gio trash --restore trash:///NAME brings it back). In a window the key delete goes to the bin, shift+delete does not.
A program keeps its settings in ~/.config/NAME, its data in ~/.local/share/NAME, what it can make again in ~/.cache/NAME. One that came as a flatpak has them all in ~/.var/app/ID, one from snap in ~/snap/NAME, and both see only a part of the files: /tmp of a snap is not your /tmp.
Settings for the whole system are text files in /etc. Before you change one: cp FILE FILE.bak. A mistake in /etc/fstab, /etc/sudoers (only with visudo) or the network settings can lock the person out.
Marking text with the mouse copies it already, the middle button pastes that. This is another clipboard than ctrl+c. In a terminal copy and paste are ctrl+shift+c and ctrl+shift+v, ctrl+c ends the program.
Programs are started by their entry in /usr/share/applications, ~/.local/share/applications (files NAME.desktop). At login start those in ~/.config/autostart.
A server without a window: systemctl, never by closing a terminal. What was started in a terminal ends with it: nohup, tmux or systemctl --user.
Updates change the whole system (apt upgrade, dnf upgrade): only when the person asked for them. Never end a package manager while it works.
Ask the person before: rm -r outside of what you made, dd, mkfs, fdisk, parted, chmod -R or chown -R from / or ~, removing packages that others need, a new kernel or driver, anything about the bootloader.'''

# ---- Windows
def reg(root, path, name):
    import winreg
    try:
        with winreg.OpenKey(getattr(winreg, root), path) as k: return winreg.QueryValueEx(k, name)[0]
    except OSError: return ''
def windows():
    import ctypes; v = r'SOFTWARE\Microsoft\Windows NT\CurrentVersion'; n = int(reg('HKEY_LOCAL_MACHINE', v, 'CurrentBuildNumber') or 0); name = str(reg('HKEY_LOCAL_MACHINE', v, 'ProductName'))
    yield 'system', f"{name.replace('Windows 10', 'Windows 11') if n >= 22000 else name} {reg('HKEY_LOCAL_MACHINE', v, 'DisplayVersion')}, build {n}, {platform.machine()}"  # the registry goes on calling 11 by the name of 10
    yield 'settings', 'pc open ms-settings:PAGE with display, sound, network-wifi, bluetooth, printers, appsfeatures, defaultapps, startupapps, personalization, taskbar, dateandtime, regionlanguage, powersleep, storagesense, windowsupdate, privacy, about. The old ones: pc open control, or control.exe /name Microsoft.PowerOptions'
    own = os.path.join(os.environ.get('LOCALAPPDATA', ''), r'Microsoft\WindowsApps\winget.exe'); g = 'winget' if there('winget') else own if os.path.lexists(own) else ''  # not every PATH has the folder in which it lies
    yield 'programs come with', f'{g} install --id ID --exact ({"winget" if g == "winget" else "the same with"} search NAME tells the ID)' if g else 'winget is not here: the installer from the maker, or the Store'
    yield 'rights', 'this runs as administrator: nothing here stops a wrong command' if ctypes.windll.shell32.IsUserAnAdmin() else 'ordinary rights. What needs more asks in a window that only the person can answer'
    f = r'Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders'; g = lambda k: os.path.expandvars(str(reg('HKEY_CURRENT_USER', f, k)))
    yield 'folders', f"documents {g('Personal')}, desktop {g('Desktop')}, pictures {g('My Pictures')}, download {g('{374DE290-123F-4565-9164-39C4925E467B}') or pathlib.Path.home() / 'Downloads'}" + ('. They lie in OneDrive: what is deleted there is gone on all computers of the person' if 'onedrive' in g('Personal').lower() + g('Desktop').lower() else '')
    b = ctypes.create_unicode_buffer(300); n = ctypes.c_ulong(300); ctypes.windll.shlwapi.AssocQueryStringW(0x1000, 4, 'https', None, b, ctypes.byref(n)); yield 'opens with', f"web: {b.value or 'not chosen'}"  # asked of Windows itself: the place in the registry has moved in Windows 11, and the old one is still there
    b = ctypes.create_unicode_buffer(90); ctypes.windll.kernel32.GetUserDefaultLocaleName(b, 90); u = ctypes.windll.kernel32.GetUserDefaultUILanguage(); import locale
    yield 'language', f'menus {locale.windows_locale.get(u, hex(u))}, dates and numbers {b.value}'
    yield 'shell', 'PowerShell ' + str(reg('HKEY_LOCAL_MACHINE', r'SOFTWARE\Microsoft\PowerShell\3\PowerShellEngine', 'PowerShellVersion') or '5.1') + (', and a newer one as pwsh' if there('pwsh') else '')
    yield 'long paths', 'allowed' if reg('HKEY_LOCAL_MACHINE', r'SYSTEM\CurrentControlSet\Control\FileSystem', 'LongPathsEnabled') == 1 else 'end at 260 signs'
    yield 'disk', free(os.environ.get('SystemDrive', 'C:') + '\\')
WINDOWS = r'''Names of files: a.txt and A.txt are the same file. Not allowed in a name: < > : " / \ | ? *, a dot or a space at the end, and on all but the newest Windows the names CON, PRN, AUX, NUL, COM1, LPT1. The ending says what opens a file, and Explorer hides it: a file shown as "letter" may be letter.docx.
A file that a program has open cannot be replaced, moved or deleted. Close it there first, and never end the program for it while something is not saved.
Remove-Item and del delete for good. Into the bin: select it in Explorer and press delete, or in PowerShell: Add-Type -AssemblyName Microsoft.VisualBasic; [Microsoft.VisualBasic.FileIO.FileSystem]::DeleteFile("WHOLE PATH", "OnlyErrorDialogs", "SendToRecycleBin"). A network drive or a USB stick has no bin: there this deletes for good as well, without a question.
A program keeps its settings in %APPDATA%\NAME or %LOCALAPPDATA%\NAME, those for all people in C:\ProgramData, and many in the registry: HKCU for this person, HKLM for all (needs administrator). Before a change there: reg export KEY file.reg.
PowerShell 5.1, the one that is always there: > writes UTF-16, so use Out-File -Encoding utf8 or Set-Content -Encoding utf8; && does not exist, use ; or if ($?) { }; curl is not curl, write curl.exe; "$name" in double quotes is filled in, in single quotes it is not.
A program from the Store lies in a folder that nobody may write to, and is started by its entry in the menu: pc open NAME.
Services: Get-Service, sc.exe query NAME. What starts by itself: the folder shell:startup, the page startupapps of the settings, schtasks /query. What went wrong: Get-WinEvent -LogName Application -MaxEvents 20.
win+e folders, win+i settings, win+shift+s a part of the screen, win+v what was on the clipboard before, win+tab all windows, alt+f4 closes a program, ctrl+shift+escape the task manager. win+l locks the screen: then nothing works until the person is back.
A restart for updates closes everything. Never start one without asking.
Ask the person before: anything in HKLM or C:\Windows, diskpart, format, bcdedit, removing programs, switching off Defender or the firewall, BitLocker (without its key all files are lost), changes to accounts.'''

# ---- macOS
def mac():
    yield 'system', f"macOS {said('sw_vers', '-productVersion')} ({said('sw_vers', '-buildVersion')}), {'Apple chip' if platform.machine() == 'arm64' or said('sysctl', '-n', 'sysctl.proc_translated') == '1' else 'Intel'}"
    yield 'settings', 'pc open "System Settings", then its search field. In the shell: defaults read DOMAIN, defaults write DOMAIN KEY VALUE (the program has to be closed, and reads it when it starts)'
    yield 'programs come with', '; '.join({'brew': 'brew install NAME, brew install --cask PROGRAM', 'port': 'sudo port install NAME', 'mas': 'mas install NUMBER (App Store)'}[n] for n in there('brew', 'port', 'mas')) or 'a .dmg or .pkg from the maker, or the App Store: Homebrew is not here'
    yield 'rights', 'you are root: nothing here stops a wrong command' if os.getuid() == 0 else ('this person is an administrator' if ' admin ' in f" {said('id', '-Gn')} " else 'this person is no administrator') + ': sudo asks for a password, which only they type'
    yield 'folders', f'{pathlib.Path.home()} with Desktop, Documents, Downloads, Pictures' + ('. Desktop and Documents lie in iCloud: what is deleted there is gone on all devices of the person' if (pathlib.Path.home() / 'Library/Mobile Documents/com~apple~CloudDocs/Desktop').exists() else '')
    l = re.findall(r'"?([\w-]+)"?', said('defaults', 'read', '-g', 'AppleLanguages')); yield 'language', f"menus {l[0] if l else '?'}, dates and numbers {said('defaults', 'read', '-g', 'AppleLocale')}"
    yield 'disk', free('/System/Volumes/Data' if os.path.isdir('/System/Volumes/Data') else '/')
MACOS = '''Names of files: a.txt and A.txt are the same file on almost every Mac. A name that begins with a dot is hidden (cmd+shift+. in the Finder). A program is a folder, NAME.app: its real file is in Contents/MacOS.
rm deletes for good. Into the bin: select it in the Finder and press cmd+delete.
cmd does what ctrl does elsewhere: cmd+c, cmd+v, cmd+s, cmd+q ends a program, cmd+w closes only the window: a program without a window still runs. cmd+space finds everything, cmd+tab changes the program, cmd+` its window, cmd+shift+g in an open or save window takes a whole path. ctrl+cmd+q locks the screen: then nothing works until the person is back.
return in the Finder changes the name of a file, cmd+down or cmd+o opens it.
A program keeps its settings in ~/Library/Preferences (read them with defaults, not as files), its data in ~/Library/Application Support/NAME, one from the App Store in ~/Library/Containers/ID.
The person decides in System Settings, Privacy & Security, which program may see the screen, press keys, or read Desktop, Documents and Downloads. The right belongs to the program that runs you (Terminal, iTerm, the editor), and counts only after that one was started again. "Operation not permitted" on a file that is there means this, not the rights of the file, and sudo does not help.
The system itself cannot be written to: /System and most of /usr are sealed. Your own things go to /usr/local or /opt/homebrew.
The tools of the shell are those of BSD: sed -i '' instead of sed -i, no timeout, date -v+1d instead of date -d. bash is from 2007, the shell of the person is zsh.
A program from the web that "cannot be opened" is held back by Gatekeeper. Whether it may run is for the person to say.
What starts by itself: launchctl list, ~/Library/LaunchAgents, and Login Items in the settings. What went wrong: log show --last 5m --predicate 'process == "NAME"', ~/Library/Logs/DiagnosticReports.
Ask the person before: diskutil erase or partition, tmutil delete, csrutil, spctl, FileVault, removing programs, changes to accounts, softwareupdate (it restarts the Mac).'''

def page():
    facts, rules = (windows, WINDOWS) if WIN else (mac, MACOS) if MAC else (linux, LINUX); out = []
    try:
        for k, v in facts():
            if str(v).strip(): out.append(f'{k}: {v}')
    except Exception as e: out.append(f'the rest could not be read ({type(e).__name__}: {e})')  # the rules below are worth more than one fact that is missing
    return 'THIS COMPUTER\n' + '\n'.join(out) + '\n\nHOW ITS SYSTEM WORKS\n' + '\n'.join('- ' + x for x in rules.split('\n'))
if __name__ == '__main__': sys.stdout.reconfigure(encoding='utf-8'); print(page())
