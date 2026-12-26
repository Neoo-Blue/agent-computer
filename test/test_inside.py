"""What the files of a program tell, and the page that is made of all that is known: nothing is opened, nothing is pressed."""
import os, pathlib, sys, time; sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent)); import pc_inside as I, pc_learn as N
bad = []
def check(what, ok, more=''): print('ok   ' if ok else 'WRONG', what, more); ok or bad.append(what)
rows = [['Run Script'], ['Run Selection'], ['New Script'], ['Save Script'], ['Toggle Breakpoint'], ['Script Pane'], ['Zoom In']]
check('a rare word counts more than one that stands everywhere', ['Toggle Breakpoint'] in I.fits(rows, 'set a breakpoint and run the script')[:2], str(I.fits(rows, 'set a breakpoint and run the script')[:3]))
check('what does not fit is left out', ['Zoom In'] not in I.fits(rows, 'run a script'))
check('the sign & marks a letter, && is an ampersand, and (&N) belongs to neither', (I.plain('Save &As...'), I.plain('Cut && Paste'), I.plain('\u65b0\u5efa(&N)')) == ('Save As...', 'Cut & Paste', '\u65b0\u5efa'))
if sys.platform == 'win32':
    root = pathlib.Path(os.environ['SystemRoot']); t = time.time(); d = I.dialogs(str(root / 'System32' / 'charmap.exe')); took = time.time() - t
    has = {(k, n) for t_, r in d for k, n in r}; check('every dialog in the file of a program, with its fields', any(k == 'field' for k, _ in has) and len(d) > 1, f'{len(d)} dialogs in {took * 1000:.0f} ms')
    k = I.keys(str(root / 'regedit.exe')); check('its keys, with what they do', any(c == 'f5' for _, c in k), str(k[:3])); check('it is quick', took < 1)
    check('a program for the console is told from one with windows', I.console(root / 'System32' / 'cmd.exe') and not I.console(root / 'regedit.exe'))
    check('nothing is invented for a file that is not there', I.dialogs(r'C:\nowhere\nothing.exe') == [] and I.doors(r'C:\nowhere\nothing.exe') == [])
page = '<table><tr><th>Action</th><th>Keyboard shortcut</th><th>Use in</th></tr>' + ''.join(f'<tr><td>{a}</td><td>{b}</td><td>Script Pane</td></tr>' for a, b in (('Copy', 'Ctrl+C'), ('Find in Script', 'Ctrl+F'), ('Toggle Breakpoint', 'F9'), ('Go to Line', 'Ctrl+G'))) + '</table>'
check('of two columns of words the one that says what it does', ('Toggle Breakpoint', 'f9') in N.pairs(page), str(N.pairs(page)[:2]))
rows_ = [('Add to Archive', 'Archive format Enter password Encryption method'), ('Extract', 'Extract to Path mode Password'), ('Folders', 'Working folder'), ('Options', 'Associate files with 7-Zip')]; best_ = lambda want: [r[0] for r in I.fits(rows_, want, ' '.join, 2, '7-Zip File Manager')][:1]
check('somebody says it in other words than the program: encrypted zip is archive and password', best_('make an encrypted zip of a folder') == ['Add to Archive'], str(I.fits(rows_, 'make an encrypted zip of a folder', ' '.join, 3, '7-Zip File Manager')))
check('the name of the program itself says nothing', best_('unpack a 7-Zip archive') != ['Options'])
menu_ = [('Playback > Speed',), ('Video > Take Snapshot',), ('Media > Convert / Save...',), ('Subtitle > Add Subtitle File...',), ('Image > Resize and Skew',), ('Image > Flip',)]; first_ = lambda want: (I.fits(menu_, want, lambda r: r[0], 1) or [('',)])[0][0]; got_ = [first_(x) for x in ('play the film faster', 'take a picture of the film', 'turn it upside down', 'make it half as big')]
check('faster is the speed, a picture of the film is a snapshot, upside down is flipped', got_ == ['Playback > Speed', 'Video > Take Snapshot', 'Image > Flip', 'Image > Resize and Skew'], str(got_))
paint_ = [(x.split(' > ')[-1], x) for x in ('File > New...', 'File > Open...', 'File > Save', 'File > Export...', 'File > Export As...', 'Edit > Paste as > New Image', 'Edit > Fill with Color', 'Image > Scale Image...', 'Image > Canvas Size...', 'Image > Mode > Grayscale', 'Tools > Text', 'Filters > Artistic > Photocopy...', 'View > Fullscreen', 'Image', 'Text along Path')]; ways_ = lambda want, n=4: [w for _, w in I.places(paint_, want, lambda r: r[1], n)]
got_ = ways_('make a new image 800x600, fill it dark blue, add large white text, export as png'); check('a wish of four things: the best command for each comes first', got_ == ['File > New...', 'Edit > Fill with Color', 'Tools > Text', 'File > Export As...'], str(got_))
got_ = ways_('open the photo, make it black and white and show it in full screen', 3); check('as people say it, not as the menu does', got_ == ['File > Open...', 'Image > Mode > Grayscale', 'View > Fullscreen'], str(got_))
tools_ = [(x.split(' > ')[-1], x) for x in ('Create circles, ellipses, and arcs (E)', 'Create rectangles and squares (R)', 'Create spirals (I)', 'Create and edit text objects (T)', 'Edit > Create Guides Around the Page', 'Filters > Image Paint and Draw > Drawing...')]
got_ = [[w for _, w in I.places(tools_, x, lambda r: r[1], 2)] for x in ('draw a round badge with a word on it', 'a spiral')]; check('something round is drawn with the circle, and a round is not around', got_ == [['Create circles, ellipses, and arcs (E)', 'Create and edit text objects (T)'], ['Create spirals (I)']], str(got_))
check('a menu of the bar is no command, and nothing comes twice', 'Image' not in ways_('scale the image', 9) and len(set(ways_('scale the image', 9))) == len(ways_('scale the image', 9)), str(ways_('scale the image', 9)))
got_ = [w for _, w in I.places([('\u65b0\u5efa', '\u6587\u4ef6 > \u65b0\u5efa'), ('\u5bfc\u51fa', '\u6587\u4ef6 > \u5bfc\u51fa'), ('\u586b\u5145', '\u7f16\u8f91 > \u586b\u5145')], '\u65b0\u5efa\u56fe\u7247\uff0c\u586b\u5145\u84dd\u8272\uff0c\u5bfc\u51fa', lambda r: r[1], 3)]; check('in Chinese as well', [x[-2:] for x in got_] == ['\u65b0\u5efa', '\u586b\u5145', '\u5bfc\u51fa'], str(got_))
import plistlib, tempfile
with tempfile.TemporaryDirectory() as d_:
    def app_(name, *kinds): p = pathlib.Path(d_) / f'{name}.app' / 'Contents'; (p / 'MacOS').mkdir(parents=True); (p / 'Info.plist').write_bytes(plistlib.dumps({'CFBundleDocumentTypes': [{'CFBundleTypeExtensions': [*kinds]}]})); return ' '.join(I.doors_mac(p / 'MacOS' / name))
    got_ = app_('Sign Maker', 'svg', 'png'), app_('Photos', 'png', 'svg'), app_('Graph Maker', 'gv'), app_('Nothing'); check('a program whose own documents are plain text: how a whole one gets into it', 'draw "Sign Maker" "save=/path/name.svg" <<SVG' in got_[0] and 'open "Graph Maker" "/path/name.gv"' in got_[2] and got_[1::2] == ('', ''), str(got_))
    was_ = I.doors; I.doors = lambda exe: [got_[('sign', 'photos', 'graph').index(exe)]] if exe in ('sign', 'photos', 'graph') else []; check('which of them pc draw hands the SVG to', [I.takes_svg(x) for x in ('sign', 'photos', 'graph', '/usr/bin/inkscape', '/usr/bin/kate')] == [True, False, False, True, False]); I.doors = was_
print('all right' if not bad else f'{len(bad)} wrong: {bad}'); sys.exit(bool(bad))
