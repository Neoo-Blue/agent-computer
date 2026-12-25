"""The exam of test/jobs.py with programs that come with every Mac: learned from nothing, then a whole job in one go, with its proof in a file or from the system itself.
For a Mac that nobody uses: the look of the system is changed and put back, and what lies on the clipboard goes.
jobs_mac.py [WORD ..]   only the programs with this word in their name.   -k   what is known of them stays known: only the jobs"""
import http.server, socketserver, subprocess, sys, threading, urllib.parse
from jobs import T, OUT, exam, known, picture
def sh(line): return subprocess.run(line, shell=True, capture_output=True, text=True).stdout.strip()
def save_as(app, field, name): return f'key {app} cmd+shift+g\ntype {app} {OUT}\nkey {app} return\nwait {app} "{field}"\ntype {app} {name} "{field}"\nkey {app} return\n'  # into another folder, as a person does it
SENT = []; PAGE = b'<!doctype html><title>Lamp orders</title><form action=/sent><p><label>Name <input name=name></label><p><label>Lamp <select name=lamp><option>Desk<option>Floor<option>Ceiling</select></label><p><label>Day <input type=date name=day></label><p><label><input type=checkbox name=gift> Gift</label><p><button>Send order</button></form>'
class Page(http.server.BaseHTTPRequestHandler):  # a shop of this exam
    def log_message(s, *a): pass
    def do_GET(s): u = urllib.parse.urlparse(s.path); u.path == '/sent' and SENT.append(dict(urllib.parse.parse_qsl(u.query))); s.send_response(200); s.send_header('Content-Type', 'text/html'); s.end_headers(); s.wfile.write(PAGE if u.path == '/' else b'<title>Thank you</title><p>Thank you')
class Shop(http.server.ThreadingHTTPServer): server_bind = socketserver.TCPServer.server_bind  # without asking the network for its own name first
def photo(): from PIL import Image; Image.new('RGB', (640, 400), (200, 60, 40)).save(T / 'photo.png'); return f'''
open Preview {T}/photo.png
click preview "Tools > Adjust Size..."
wait preview "Width:"
click preview inches
click preview pixels
type preview 320 "Width:"
click preview OK
click preview "File > Export..."
wait preview "Export As:"
type preview JPEG "Format:"
{save_as('preview', 'Export As:', 'small')}'''
def count(): sh('printf nothing | pbcopy'); return '''
open Calculator
type calculator "1234*5678"
key calculator return
key calculator cmd+c
'''
def helper(): subprocess.Popen(['sleep', '98765']); return '''
open "Activity Monitor"
type "activity monitor" sleep Search
click "activity monitor" sleep
click "activity monitor" "View > Quit Process"
click "activity monitor" "Force Quit"
'''
def order(): SENT.clear(); return f'''
open Safari http://127.0.0.1:{SHOP.server_address[1]}/
wait safari "Send order" 20
type safari "Ann Miller" Name
type safari Floor Lamp
type safari 2027-03-14 Day
type safari on Gift
click safari "Send order"
wait safari "Thank you"
'''
JOBS = {  # what it is called, its map, what must be known afterwards (name, keys), the job, its proof
 'TextEdit': ('TextEdit', 'textedit', [('Make Plain Text', 'shift+cmd+t'), ('Export as PDF...', '')], f'''
open TextEdit
key textedit cmd+n
key textedit shift+cmd+t
type textedit <<END
one apple
two apples
three apples
END
key textedit alt+cmd+f
type textedit apple Find
type textedit pear Replace
click textedit All
key textedit cmd+s
wait textedit "Save As:"
{save_as('textedit', 'Save As:', 'fruit')}''', lambda: (OUT / 'fruit.txt').read_text().split() == 'one pear two pears three pears'.split()),
 'Preview': ('Preview', 'preview', [('Export...', ''), ('Rotate Right', 'cmd+r')], photo, lambda: picture(next(OUT.glob('small.jp*'), 0))[0] == (320, 200)),
 'Calculator': ('Calculator', 'calculator', [('Copy', 'cmd+c')], count, lambda: sh('pbpaste') == '7006652'),
 'Finder': ('Finder', 'finder', [('New Folder', 'shift+cmd+n'), ('Compress', '')], f'''
open {T}
key finder cmd+shift+n
type finder Letters
key finder return
drag finder a.txt to finder Letters
click finder b.txt
click finder "File > Compress"
wait file {T}/b.txt.zip 9
''', lambda: (T / 'Letters/a.txt').read_text().startswith('one') and (T / 'b.txt.zip').stat().st_size > 50),
 'System Settings': ('System Settings', 'system-settings', [('Appearance', ''), ('Bluetooth', '')], '''
open "System Settings"
click "system settings" Appearance
click "system settings" Dark
click "system settings" "Desktop & Dock"
click "system settings" "Automatically hide and show the Dock"
''', lambda: sh('defaults read -g AppleInterfaceStyle') == 'Dark' and sh('defaults read com.apple.dock autohide') == '1'),
 'Safari (a page nobody has seen)': ('Safari', 'safari', [('New Tab', 'cmd+t'), ('Export as PDF...', '')], order, lambda: SENT[-1:] == [{'name': 'Ann Miller', 'lamp': 'Floor', 'day': '2027-03-14', 'gift': 'on'}]),
 'Disk Utility': ('Disk Utility', 'disk-utility', [('Blank Image...', 'cmd+n'), ('First Aid...', '')], f'''
open "Disk Utility"
key "disk utility" cmd+n
wait "disk utility" "Save As:"
type "disk utility" ARCHIVE "Name:"
type "disk utility" "20 MB" "Size:"
{save_as('"disk utility"', 'Save As:', 'archive')}wait "disk utility" Done 40
click "disk utility" Done
''', lambda: 'ARCHIVE' in sh('ls /Volumes') and 'archive.dmg' in sh('hdiutil info')),
 'Activity Monitor': ('Activity Monitor', 'activity-monitor', [('Quit Process', 'alt+cmd+q')], helper, lambda: not sh('pgrep -f "^sleep 9876[5]"')),
}
if __name__ == '__main__':
    if sys.platform != 'darwin': sys.exit(print('left out: this is for a Mac'))
    SHOP = Shop(('127.0.0.1', 0), Page); threading.Thread(target=SHOP.serve_forever, daemon=True).start()
    try: bad = exam(JOBS)
    finally: sh('hdiutil detach /Volumes/ARCHIVE -force; pkill -f "^sleep 9876[5]"; defaults delete -g AppleInterfaceStyle; defaults write com.apple.dock autohide -bool false; killall Dock')
    for _, app, *_ in JOBS.values(): (i := known(app).get('items', {})) and print(f'  {app}: {len(i)} commands, {sum(bool(e[3]) for e in i.values())} with their keys')
    sys.exit(bad)
