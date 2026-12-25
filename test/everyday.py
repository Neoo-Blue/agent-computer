# What everybody does at a computer with Windows, and what no program is asked for: the window for printing, a folder made, filled and packed by its menus, the properties of a file, a piece cut out of the screen, the Run window,
# the Start menu, a symbol, a terminal, a second desktop. Judged by what comes out, never by what pc says about itself.
#   python test/everyday.py [NAME ..] [--dev | --pc C:/old/pc.py]      as in parts.py
import winreg; import parts as P; from parts import *
JOBS = []
def job(f): JOBS.append(f); return f
@job
def print_to_pdf():
    from PIL import Image, ImageDraw
    n, out = T / 'plan.png', T / 'plan.pdf'; im = Image.new('RGB', (600, 400), 'white'); ImageDraw.Draw(im).rectangle((40, 40, 300, 300), fill=(200, 40, 40)); im.save(n)
    do(f'open "{n}" with paint\nwait mspaint plan.png\nkey mspaint ctrl+p\nwait mspaint Printer 20\ntype mspaint "Microsoft Print to PDF" "Printer"\nclick mspaint Print\nwait "Save Print Output As" "File name" 20\ntype "Save Print Output As" "{out}"\nkey "Save Print Output As" return\nwait file "{out}" 30\nclose plan.png discard'); return until(lambda: out.read_bytes()[:4] == b'%PDF')
@job
def folder_by_menu():  # made and named, a file moved in, and packed, all of it in the File Explorer
    d = T / 'desk'; d.mkdir(); (d / 'letter.txt').write_text('Dear Ann'); do(f'open "{d}"\nwait desk letter\nkey desk ctrl+shift+n\npause .3\ntype desk "Letters"\nkey desk return\nwait desk Letters\ndrag desk letter to desk Letters')
    if not until(lambda: (d / 'Letters/letter.txt').exists()): return False
    do('right desk Letters\nclick desk "Compress to..."\nclick desk "ZIP File"'); ok = until(lambda: any('letter.txt' in x for x in zipfile.ZipFile(next(d.glob('*.zip'))).namelist()), 8); do('?key desk escape\nclose desk'); return ok
@job
def properties():  # a file is made read only in the window of its properties
    d = T / 'props'; d.mkdir(); f = d / 'rules.txt'; f.write_text('Quiet after ten'); do(f'open "{d}"\nclick props rules\nkey props alt+return\nwait "rules" "Read-only"\ntype "rules.txt Properties" on "Read-only"\nclick "rules.txt Properties" OK\nclose props')
    ok = until(lambda: f.stat().st_file_attributes & 1); os.chmod(f, 0o666); return ok
@job
def snip():  # a piece of the screen lies on the clipboard
    pc('clip', 'nothing yet'); do('key windows win+shift+s\npause .9'); pc('py', stdin='import time\ndrag("screen", (300, 300), (700, 600))\ntime.sleep(1.2)')
    s = subprocess.run(['powershell', '-NoProfile', '-STA', '-Command', 'Add-Type -AssemblyName System.Windows.Forms; $i = [Windows.Forms.Clipboard]::GetImage(); if ($i) { "$($i.Width)x$($i.Height)" }'], capture_output=True, text=True).stdout.strip(); return s and abs(int(s.split('x')[0]) - 400) < 60
@job
def run_window(): f = T / 'ran.txt'; do(f'key windows win+r\nwait Run Open\ntype Run "cmd /c echo hello> {f}"\nkey Run return'); return until(f.exists)
@job
def start_menu(): do('key windows win\nwait searchhost "Search box" 5\ntype searchhost "character map"\nwait searchhost "Character Map" 8\nkey searchhost return'); ok = until(lambda: of('charmap'), 8); do('close charmap'); return ok
@job
def symbol():  # from the panel that comes up with win+.
    n = T / 'mood.txt'; n.write_text('', 'utf-8'); do(f'open "{n}"\nkey notepad ctrl+end\nkey windows win+.\npause 1.2'); pc('py', stdin='type("smile")\nimport time\ntime.sleep(1.2)'); do('key windows return\nkey windows escape\nkey notepad ctrl+s\npause .5\nclose mood'); return any(ord(c) > 0x2000 for c in n.read_text('utf-8-sig'))
@job
def terminal(): do('open cmd\ntype cmd "echo %OS%-%PROCESSOR_ARCHITECTURE%"\nkey cmd return\nwait cmd "Windows_NT-"'); said = pc('text', 'cmd'); do('type cmd exit\nkey cmd return'); return 'Windows_NT-A' in said
@job
def second_desktop():  # and back to the one the person was on
    def has():
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Software\Microsoft\Windows\CurrentVersion\Explorer\VirtualDesktops') as k: ids, now = (winreg.QueryValueEx(k, n)[0] for n in ('VirtualDesktopIDs', 'CurrentVirtualDesktop')); n = [ids[i:i + 16] for i in range(0, len(ids), 16)]; return len(n), n.index(now)
    many, at = has(); pc('key', 'windows', 'win+ctrl+d'); ok = until(lambda: has()[0] == many + 1); pc('key', 'windows', 'win+ctrl+f4'); ok = until(lambda: has()[0] == many) and ok
    while has()[1] > at: pc('key', 'windows', 'win+ctrl+left'); time.sleep(.5)
    return ok and has() == (many, at)
if __name__ == '__main__': sys.exit(run(JOBS, 'everyday'))
