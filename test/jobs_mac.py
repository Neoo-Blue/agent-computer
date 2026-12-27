"""The exam of test/jobs.py with programs that come with every Mac: learned from nothing, then a whole job in one go, with its proof in a file or from the system itself.
For a Mac that nobody uses: the look of the system is changed and put back, and what lies on the clipboard goes.
jobs_mac.py [WORD ..]   only the programs with this word in their name.   -k   what is known of them stays known: only the jobs"""
import http.server, re, socketserver, subprocess, sys, threading, time, urllib.parse
import jobs; from jobs import T, OUT, exam, known, picture
jobs.shut = lambda app, shut=jobs.shut: shut(app.replace('-', ' '))  # its map is called system-settings, its window system settings
def sh(line): return subprocess.run(line, shell=True, capture_output=True, text=True).stdout.strip()
def save_as(app, field, name): return f'type {app} {OUT}/{name} "{field}"\nkey {app} return\n'
SENT = []; PAGE = b'<!doctype html><title>Lamp orders</title><form action=/sent><p><label>Name <input name=name></label><p><label>Lamp <select name=lamp><option>Desk<option>Floor<option>Ceiling</select></label><p><label>Day <input type=date name=day></label><p><label><input type=checkbox name=gift> Gift</label><p><button>Find lamps</button></form>'
class Page(http.server.BaseHTTPRequestHandler):  # a shop of this exam
    def log_message(s, *a): pass
    def do_GET(s): u = urllib.parse.urlparse(s.path); u.path == '/sent' and SENT.append(dict(urllib.parse.parse_qsl(u.query))); s.send_response(200); s.send_header('Content-Type', 'text/html'); s.end_headers(); s.wfile.write(PAGE if u.path == '/' else b'<title>Thank you</title><p>Thank you')
class Shop(http.server.ThreadingHTTPServer): server_bind = socketserver.TCPServer.server_bind  # without asking the network for its own name first
def photo(): from PIL import Image; Image.new('RGB', (640, 400), (200, 60, 40)).save(T / 'photo.png'); return f'''
open Preview {T}/photo.png
key preview cmd+r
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
def ended(how=''): return f'''
open "Activity Monitor"{how}
type "activity monitor" vm_stat Search
click "activity monitor" vm_stat
click "activity monitor" "View > Quit Process"
click "activity monitor" "Force Quit"
'''
def helper(): gone(); subprocess.Popen(['vm_stat', '98765'], stdout=subprocess.DEVNULL); return ended()  # it writes a line every 27 hours. No "sleep": the system itself has one of those now and then
def of_root(): gone(); time.sleep(6); sh('sudo -n sh -c "vm_stat 98764 > /dev/null 2>&1 &"'); return ended(' admin')  # what has ended stays in that list for five more seconds
def gone(): sh('pkill -f "^vm_stat 9876[5]"; sudo -n pkill -f "^vm_stat 9876[4]"')
def look(): return 'Auto' if sh('defaults read -g AppleInterfaceStyleSwitchesAutomatically') == '1' else sh('defaults read -g AppleInterfaceStyle') or 'Light'
def dock(): return sh('defaults read com.apple.dock autohide') == '1'
def order(): SENT.clear(); return f'''
open Safari http://127.0.0.1:{SHOP.server_address[1]}/
wait safari "Find lamps" 20
type safari "Ann Miller" Name
type safari Floor Lamp
type safari 2027-03-14 Day
type safari on Gift
click safari "Find lamps"
wait safari "Thank you"
'''
JOBS = {  # what it is called, its map, what must be known afterwards (name, keys), the job, its proof
 'TextEdit': ('TextEdit', 'textedit', [('Paste and Match Style', 'cmd+alt+shift+v'), ('Export as PDF...', '')], f'''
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
 'Preview': ('Preview', 'preview', [('Rotate Right', 'cmd+r')], photo, lambda: any(picture(p)[0] == (400, 640) for p in OUT.glob('small.jp*'))),
 'Calculator': ('Calculator', 'calculator', [('Copy', 'cmd+c')], count, lambda: re.sub(r'\D', '', sh('pbpaste')) == '7006652'),
 'Finder': ('Finder', 'finder', [('New Folder', 'cmd+shift+n'), ('Compress', '')], f'''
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
click "system settings" "Dark#1"
click "system settings" "Desktop & Dock"
click "system settings" "Automatically hide and show the Dock"
''', lambda: sh('defaults read -g AppleInterfaceStyle') == 'Dark' and sh('defaults read com.apple.dock autohide') == '1'),
 'Safari (a page nobody has seen)': ('Safari', 'safari', [], order, lambda: SENT[-1:] == [{'name': 'Ann Miller', 'lamp': 'Floor', 'day': '2027-03-14', 'gift': 'on'}]),
 'Disk Utility': ('Disk Utility', 'disk-utility', [('Blank Image...', 'cmd+n'), ('First Aid...', '')], f'''
open "Disk Utility"
key "disk utility" cmd+n
wait "disk utility" "Save As:"
type "disk utility" ARCHIVE "Name:"
type "disk utility" "20 MB" "Size:"
{save_as('"disk utility"', 'Save As:', 'archive')}wait "disk utility" Done 40
click "disk utility" Done
''', lambda: 'ARCHIVE' in sh('ls /Volumes') and 'archive.dmg' in sh('hdiutil info')),
 'Activity Monitor': ('Activity Monitor', 'activity-monitor', [('Quit Process', 'cmd+alt+q')], helper, lambda: not sh('pgrep -f "^vm_stat 9876[5]"')),
 'Activity Monitor as an administrator (needs: pc admin on)': ('Activity Monitor admin', 'activity-monitor', [('Quit Process', 'cmd+alt+q')], of_root, lambda: not sh('pgrep -f "^vm_stat 9876[4]"')),
}
if __name__ == '__main__':
    if sys.platform != 'darwin': sys.exit(print('left out: this is for a Mac'))
    SHOP = Shop(('127.0.0.1', 0), Page); threading.Thread(target=SHOP.serve_forever, daemon=True).start()
    was = look(), dock()
    try: bad = exam(JOBS)
    finally:
        gone(); sh('hdiutil detach /Volumes/ARCHIVE -force; sudo -n killall "Activity Monitor"')
        if look() != was[0]: jobs.pc('do', text=f'open "System Settings"\nclick "system settings" Appearance\nclick "system settings" "{was[0]}#1"\nclose "system settings"')
        if dock() != was[1]: sh(f'defaults write com.apple.dock autohide -bool {str(was[1]).lower()}; killall Dock')
    for _, app, *_ in JOBS.values(): (i := known(app).get('items', {})) and print(f'  {app}: {len(i)} commands, {sum(bool(e[3]) for e in i.values())} with their keys')
    sys.exit(bad)
