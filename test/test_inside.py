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
print('all right' if not bad else f'{len(bad)} wrong: {bad}'); sys.exit(bool(bad))
