"""pc save: which command writes a file of this kind, which entry of the list is meant, and what the windows after it want. The windows are real ones, as they were read from 25 programs; nothing is opened here."""
import pathlib, re, sys, tempfile, wave; sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent)); import pc_save as V
bad = []
def check(what, ok, more=''): print('ok   ' if ok else 'WRONG', what, more); ok or bad.append(what)
ROLES = {'field': 'textfield', 'list': 'combobox', 'text': 'statictext'}
def window(line):  # title | button Save [disabled] | field Name = x.txt [focused]
    title, *cs = line.split(' | '); out = []
    for c in cs: st = re.findall(r'\[(\w+)\]', c); role, _, c = re.sub(r' \[\w+\]', '', c).partition(' '); n, _, v = c.partition(' = '); out.append({'role': ROLES.get(role, role), 'name': n, 'value': v or None, 'states': st})
    return title, out
def ask(line, named=False): q = V.asks(*window(line), named); return q[0], q[1]['name'] if isinstance(q[1], dict) else q[1]
FILES = '''Save File As | button Save [disabled] | field Name [focused] | button Cancel | button Up Path | list Save file as type: = AbiWord (.abw, .zabw, abw.gz)
Export Audio | button Save | field Name = untitled.wav [focused] | button Cancel | button Up Path [disabled] | list Encoding: = Signed 16-bit PCM | button Help | list WAV (Microsoft)
Save | button Save | field Name = Untitled 2 [focused] | button Cancel | button Up Path | list ODF Spreadsheet (.ods)
Export Diagram | button Up Path | field Name: = Diagram1.dia [focused] | list All Files | list Determine file type: = By extension | button Save | button Cancel
Save As\u2026 | button Save | field Name = x.pdf [focused] | button Cancel | button Up Path | list PDF Documents
Save File | button Save | button Rename [disabled] | field Name = untitled [focused] | button Cancel | button Up Path
Save As | button Save | field Name = Untitled Document 1 [focused] | button Cancel | list Character Encoding: = Current Locale (UTF-8) | list Line Ending: = Unix/Linux | list All Text Files
Export Image | button Up Path | field Name: = Untitled.png [focused] | button Preview [disabled] | button Help | button Export | button Cancel
Save As | button GtkImage | button GtkMenuButton | list GtkDropDown | button Cancel Cancel | field Name [focused] | button Save Save
Save the current workbook as | button Save | field Name = Book1.gnumeric [focused] | button Cancel | button Up Path | list File type: = Gnumeric XML (*.gnumeric) | list Spreadsheets
New document 1 - Inkscape | button Save | button Export PNG Image... | list H: = mm | list Units: = mm | field Filename = /tmp/drawing.png | button Export | button Export As... | list Antialiasing = RGBA_8 | list Current layer = Layer 1
Export File as HTML \u2014 Kate | list Look in: = /tmp | button Back [disabled] | button Parent Directory | field File name: = Untitled (2) [focused] | button Save | button Cancel | list Files of type: = All Files (*)
Save As \u2014 Okular | list Look in: = /tmp | button Back | field File name: = x.pdf [focused] | button Save | button Cancel | list PDF document (*.pdf)
Save Image File | button Up Path | field Name: [focused] | list JPEG image (*.jpg, *.jpeg, *.JPG, *.JPEG) | button Save | button Cancel
Save As | list Look in: = /tmp | button Parent Directory | field File name: = Document-1.sla [focused] | list Documents | button OK | button Cancel
Export PDF | button Save | field Name = 2026-12-25-Note-12-18 [focused] | button Cancel | button Up Path | list PDF files
Save As | list Character Encoding: | list Line Ending: | list Select which types of files are shown | button Cancel | field Name | button Save [disabled]'''.splitlines()
wrong = [(x.split(' | ')[0], ask(x)) for x in FILES if ask(x)[0] != 'name' or not re.match('Name|File ?name', ask(x)[1])]; check(f'{len(FILES)} real windows for a file: each asks for the name, and where', not wrong, str(wrong))
kinds = lambda line: [str(c['value'] or c['name']) for c in window(line)[1] if V.list_of_kinds(c)]
check('the list of kinds is not the one of folders, encodings, line ends or units', [kinds(FILES[i]) for i in (1, 3, 6, 9, 10, 11)] == [['WAV (Microsoft)'], ['All Files', 'By extension'], ['All Text Files'], ['Gnumeric XML (*.gnumeric)', 'Spreadsheets'], [], ['All Files (*)']], str([kinds(FILES[i]) for i in (1, 3, 6, 9, 10, 11)]))
own = lambda i: V.only_writes((w := window(FILES[i])[1]), V.field_for(w)); check('a window that knows only the kind of the program itself, whatever ending is typed', [own(i) for i in (0, 1, 3, 6, 7, 9, 12, 14)] == ['', '', '', '', '', '', '', 'sla'] and V.only_writes((w := window('Save Diagram | field Name: = Diagram1.dia [focused] | button Save')[1]), V.field_for(w)) == 'dia', str([own(i) for i in (0, 1, 3, 6, 7, 9, 12, 14)]))
check('half drawn, with no field yet: "Save" would go into a file of the name the program thinks of', ask('Save the current workbook as | button Save | button Cancel | list Gnumeric XML (*.gnumeric)')[0] == 'wait')
check('a name that is asked for in another window is not the one of the file, as long as the cursor is not there', ask('New Layer | field Name | button OK | button Cancel')[0] != 'name')
check('options that come before the name', ask('PDF Options | field Pages: [disabled] | field Text: [disabled] | button Help | button Cancel | button Export') == ('press', 'Export'))
RANGE = 'PDF Options | radiobutton Selection/Selected sheet(s) [checked] | radiobutton Pages: | radiobutton All | button Export'
whole = lambda line: (V.all_of(window(line)[1]) or {}).get('name')
check('a chart is selected, and the window would write that alone: all of it is meant', [whole(x) for x in (RANGE, RANGE.replace(' [checked]', '').replace(' All', ' All [checked]'), 'Print | radiobutton Current page [checked] | radiobutton All pages', 'Export | radiobutton Selected Audio [checked] | radiobutton Entire Project', 'Options | radiobutton Selection [checked] | radiobutton Pages: | radiobutton Page')] == ['All', None, None, 'Entire Project', 'Page'], str(whole(RANGE)))
try: import pypdfium2
except ImportError: pypdfium2 = None; print('--   pages of a PDF: not looked at, pypdfium2 is missing here')
if pypdfium2:
    import pathlib, tempfile
    from PIL import Image
    with tempfile.TemporaryDirectory() as d:
        f = pathlib.Path(d) / 'two.pdf'; Image.new('RGB', (300, 200), 'red').save(f, save_all=True, append_images=[Image.new('RGB', (200, 300), 'blue')]); n, _, pages = V.pdf(f, 1, 6); hue = lambda p: 'red' if p.getpixel((9, 9))[0] > 200 else 'blue'; last = V.pdf(f, 2, 6)[2]
        check('a PDF tells how many pages it has, and shows them', (n, len(pages), [hue(p) for p in pages], len(last), hue(last[0]), V.told(f)) == (2, 2, ['red', 'blue'], 1, 'blue', '2 pages'), str((n, [p.size for p in pages], [hue(p) for p in pages], V.told(f))))
AFTER = (('Export Image as PNG | checkbox Interlacing | button Load Defaults | button Export | button Cancel', 'press', 'Export'),
         ('Edit Metadata Tags | button Add | button Load... | button Save... | button OK | button Cancel', 'press', 'OK'),  # Save... leads elsewhere
         ('Keep Current Format? | text This document may contain formatting or content that cannot be saved in the currently selected file format | button Keep Current Format! | button Use ODF Format!', 'press', 'Keep Current Format!'),
         ('Confirm File Format | text This document may contain formatting or content that cannot be saved in the currently selected file format | button Use Word 2007\u2013365 Format! | button Use ODF Format!', 'press', 'Use Word 2007\u2013365 Format!'),
         ("Question | text Selected file format doesn't support saving multiple sheets in one file. Do you want to save only current sheet? | button Yes | button No", 'press', 'Yes'),
         ('Question | text A file named "a.png" already exists. Do you want to replace it? | button Cancel | button Replace', 'over', 'Replace'),
         ('Export in progress | button Cancel', 'wait', 'Export in progress'),
         ('Error | text Could not write the file: Permission denied | button OK', 'says', 'Error Could not write the file: Permission denied'),
         ('Error | text There is no space left on the disk | button Save | button Cancel', 'says', 'Error There is no space left on the disk'))
wrong = [(x.split(' | ')[0], ask(x, True)) for x, *q in AFTER if ask(x, True) != tuple(q)]; check('what comes after the name: options are taken, what gets lost is agreed to, what went wrong is told', not wrong, str(wrong))
check('and what was lost by it is said', 'only current sheet' in V.asks(*window(AFTER[4][0]), True)[2])
LO = ['All Formats', 'ODF Text Document (.odt)', 'ODF Text Document Template (.ott)', 'Word 2007\u2013365 (.docx)', 'Word 2007\u2013365 Template (.dotx)', 'Word 97\u20132003 (.doc)', 'Rich Text (.rtf)', 'Text (.txt)', 'Text - Choose Encoding (.txt)']
GN = ['ECMA 376 1st edition (2006); [MS Excel\u2122 2007]', 'Gnumeric XML (*.gnumeric)', 'Gnumeric XML uncompressed (*.xml)', 'MS Excel\u2122 5.0/95', 'MS Excel\u2122 97/2000/XP', 'MultiPlan (SYLK)', 'ODF 1.2 extended conformance (*.ods)', 'ODF 1.2 strict conformance (*.ods)']
AB = ['Automatically Detected', 'AbiWord (.abw, .zabw, abw.gz)', 'Microsoft Word (.doc)', 'HTML/XHTML/PHTML/MHT (.html, .xhtml, .phtml, .mht)', 'Rich Text Format (.rtf)', 'Text (.txt, .text)', 'Portable Document Format (.pdf)', 'Office Open XML (.docx)']
PI = ['PNG image (*.png, *.PNG)', 'JPEG image (*.jpg, *.jpeg, *.JPG, *.JPEG)', 'BMP image (*.bmp, *.BMP)']; TX = ['Text Files', 'All Files']; WI = ['Word Document (*.docx)', 'Word Macro-Enabled Document (*.docm)', 'Word 97-2003 Document (*.doc)', 'PDF (*.pdf)', 'Plain Text (*.txt)']
KIND = ((LO, 1, 'docx', 'Word 2007\u2013365 (.docx)'), (LO, 1, 'odt', None), (LO, 0, 'doc', None), (LO, 3, 'txt', 'Text (.txt)'), (GN, 1, 'xlsx', GN[0]), (GN, 0, 'gnumeric', GN[1]), (GN, 1, 'ods', GN[6]), (GN, 1, 'xls', GN[4]), (AB, 1, 'docx', AB[7]), (AB, 0, 'pdf', None), (AB, 1, 'md', AB[0]),
        (PI, 1, 'png', PI[0]), (PI, 1, 'jpeg', None), (PI, 1, 'svg', ''), (TX, 0, 'py', None), (WI, 0, 'pdf', WI[3]), (WI, 0, 'doc', WI[2]), (['Xournal++ files'], 0, 'xopp', None), (['WAV (Microsoft)', 'FLAC Files', 'MP3 Files', 'Ogg Vorbis Files'], 0, 'flac', 'FLAC Files'))
wrong = [(es[now], e, V.kind_for(es, es[now], e)) for es, now, e, want in KIND if V.kind_for(es, es[now], e) != want]; check(f'{len(KIND)} times the entry for an ending, None: it may stay, empty: there is none', not wrong, str(wrong))
check('a list that names its kinds and not this one is the last to be tried', [V.names_no(x, e) for x, e in ((LO, 'svg'), (LO, 'docx'), (TX, 'svg'), (PI, 'jpeg'), (PI, 'svg'))] == [True, False, False, False, True])
COMMANDS = {'gimp': 'File > Save...|File > Save As...|File > Save a Copy...|File > Export...|File > Export As...|Select > Save to Channel|Image > Color Management > Save Color Profile to File...|Save Tool Preset...',
 'inkscape': 'Save|File > Save As...|File > Save a Copy...|File > Save Template...|Export PNG Image...|Extensions > Export > Export Layer Slices...|Extensions > Export > Plot...|Extensions > Export > Pre-Process File Save As...',
 'gnumeric': 'Save|File > Save As|Data > Export Data > Export as Text File...|Data > Export Data > Export as CSV File...|Data > Export Data > Export into Other Format...|Data > Export Data > Repeat Export',
 'audacity': 'File > Save Project > Save Project|File > Save Project > Save Project As...|File > Save Project > Save Lossless Copy of Project...|File > Export > Export as MP3|File > Export > Export as WAV|File > Export > Export as OGG|File > Export > Export Audio...|File > Export > Export Selected Audio...|File > Export > Export Labels...|File > Export > Export Multiple...|File > Export > Export MIDI...',
 'writer': 'File > Templates > Save as Template...|File > Save As...|File > Save Remote...|File > Save a Copy...|File > Save All|File > Export...|File > Export As > Export as PDF...|Export Directly as PDF|File > Export As > Export as EPUB...|File > Save|Format > Image > Save...|Save',
 'kate': 'File > Save|File > Save As...|File > Save As with Encoding...|File > Save Copy As...|File > Save All|File > Export as HTML...|Sessions > Save Session|Sessions > Save Session As...|Edit > Go to Line...|View > Show Line Numbers',
 'xournalpp': 'Save|File > Save As|File > Export as PDF|File > Export as...'}
WAY = {'gimp': 'png Export As... jpg Export As... xcf Save As...', 'inkscape': 'svg Save As... png Export PNG Image... pdf Save As...', 'gnumeric': 'xlsx Save As csv Export as CSV File...', 'audacity': 'wav Export as WAV mp3 Export as MP3 flac Export Audio...', 'writer': 'docx Save As... pdf Export as PDF... epub Export as EPUB...', 'kate': 'txt Save As... html Save As...', 'xournalpp': 'pdf Export as PDF png Export as... xopp Save As'}
got = {}
for app, want in WAY.items():
    rows = [(x.split(' > ')[-1], x.split(' > ')[:-1]) for x in COMMANDS[app].split('|')]
    for e, name in re.findall(r'\b([a-z0-9]+) ((?:Save|Export) .*?)(?= [a-z0-9]+ (?:Save|Export) |$)', want):
        w = V.ways(rows, e); w[0][-1] == name if w else False
        if not w or w[0][-1] != name: got[app, e] = w[:2]
check('the command that writes this kind comes first, in seven programs', not got, str(got))
all_ = [w[-1] for app in COMMANDS for e in ('txt', 'png', 'pdf') for w in V.ways([(x.split(' > ')[-1], x.split(' > ')[:-1]) for x in COMMANDS[app].split('|')], e)]; check('a session, a template or a palette is not the document', not any(re.search('Session|Template|Palette|Channel|Preset|Labels', x) for x in all_), str(set(all_)))
d = pathlib.Path(tempfile.mkdtemp()); (d / 'a.pdf').write_bytes(b'PK\3\4 not one'); (d / 'b.txt').write_bytes(b'PK\3\4\0\0'); (d / 'c.txt').write_text('one\ntwo\n'); (d / 'd.abc').write_bytes(b'\0\1')
with wave.open(str(d / 'e.wav'), 'wb') as w: w.setparams((1, 2, 8000, 0, 'NONE', '')); w.writeframes(b'\0\0' * 12000)
check('a file that holds another kind than its ending says', [V.is_it(d / x) for x in ('a.pdf', 'b.txt', 'c.txt', 'd.abc', 'e.wav')] == [False, False, True, True, True])
check('what is in it, for whoever would look again', (V.told(d / 'c.txt'), V.told(d / 'e.wav'), V.told(d / 'd.abc')) == ('2 lines', '1.5 s of sound', ''), str((V.told(d / 'c.txt'), V.told(d / 'e.wav'), V.told(d / 'd.abc'))))
c_ = lambda r, n, v='': V.list_of_kinds({'role': r, 'name': n, 'value': v, 'states': []})
check('in the windows of Windows: neither the heading of the column "Type" nor the names used last', [c_('menubutton', 'Type'), c_('menubutton', '\u7c7b\u578b'), c_('combobox', 'File name:', 'letter.docx'), c_('combobox', 'Save as type:', 'Word Document (*.docx)'), c_('menubutton', 'All Files', 'All Files')] == [False, False, False, True, True])
f_ = lambda r, n, v='', *s: {'role': r, 'name': n, 'value': v, 'states': list(s)}
name_ = f_('textfield', 'File Name:', 'untitled.wav'); folder_ = f_('textfield', 'Folder:', '/home/ann/Music')
check('a field of its own for the folder: only one that can be written in, and holds a whole path', [V.folder_for(x, name_) is folder_ for x in ([name_, folder_], [name_, f_('textfield', 'Folder:', '/home/ann', 'readonly')], [name_, f_('combobox', 'Folder:', 'Music')], [name_, f_('textfield', 'Comment', '/home/ann')])] == [True, False, False, False])
check('the field names this file, and nothing that the window has put before it meanwhile', [V.went_in(x, '/tmp/out/plan.txt', 'plan.txt', 'plan') for x in ('/tmp/out/plan.txt', 'plan.txt', 'plan', 'up.sh/tmp/out/plan.txt', '/home/ann/up.sh/tmp/out/plan.txt', 'untitled.txt')] == [True, True, True, False, False, False])
FILES = [f_('textfield', 'File Name', 'plan.txt'), f_('button', 'Cancel'), f_('button', 'Replace')]
check('a button that says Replace as soon as the name is there already stands for the question, but only once the name is given', [V.asks('Save a File', FILES, n)[0] for n in (False, True)] == ['name', 'over'])
check('a window that does not take what stands in the field for the name has its button switched off', [V.refused(x) for x in ([f_('button', 'Save', None, 'disabled')], [f_('button', 'Save')], [f_('button', 'Replace', None, 'disabled'), f_('button', 'Cancel')], [f_('button', 'Cancel', None, 'disabled')], [])] == [True, False, True, False, False])
rows = [(x.split(' > ')[-1], x.split(' > ')[:-1]) for x in 'File > Save Project > Save Project|File > Save Project > Save Project As...|File > Save Project > Backup Project...|File > Export Audio...|File > Export Other > Export Labels...|File > Export Other > Export MIDI...'.split('|')]
check('a sound is not saved as a project', [V.ways(rows, e)[0][-1] for e in ('wav', 'mp3', 'ogg')] == ['Export Audio...'] * 3 and not any('Project' in w[-1] for e in ('wav', 'mp3') for w in V.ways(rows, e)), str([V.ways(rows, e) for e in ('wav', 'mp3')]))

# ---- the whole way through that window, on a Mac made up here: about once in a hundred times Preview comes up broken, and then the button in it is switched off for good, in every window
import atexit, importlib.util, os, shutil, types; home = tempfile.mkdtemp(); atexit.register(shutil.rmtree, home, True); os.environ['PC_HOME'] = home; os.environ['PC_NATIVE'] = 'off'
s_ = importlib.util.spec_from_file_location('pc', str(pathlib.Path(V.__file__).with_name('pc.py'))); m = importlib.util.module_from_spec(s_); s_.loader.exec_module(m); m.SHARE.write_text('off'); m.WIN, m.MAC = False, True
def saving(broken):  # -> what was done, and what is said in the end
    did, over, shows, n = [], [], ['photo'], [0]; f = pathlib.Path(home) / f'new{broken}.png'; main = dict(id='w-1', title='photo.png', pid=7, hwnd=1, app_name='Preview', is_focused=True)
    def press(verb, app, what, *a): n[0] += 1; did.append(what); shows[0] = 'photo'; over[:] = [dict(main, id=f'w-{n[0] + 1}', hwnd=n[0] + 1, title='Export')]; return 'ok'
    def typing(i, text, name=None, *a):
        if broken: raise m.Fail('the button that saves stays switched off', 'OFF', sent=True)
        did.append('named'); shows[0] = pathlib.Path(text).name
    def one_key(w, k): did.append(k); raise m.Fail('nothing came of it', 'NO_EFFECT')
    def take(c, a, secs): did.append(a[1]); f.write_bytes(b'\x89PNG and the picture'); over.clear()
    m.H = types.SimpleNamespace(S=types.SimpleNamespace(), settle=lambda *a: None, press=lambda h, k: (did.append(k), over.clear()), nap=m.time.sleep, U=types.SimpleNamespace(IsWindowEnabled=lambda h: True)); m.press, m.typing, m.one_key, m.take = press, typing, one_key, take
    m.windows = lambda: [*over, main]; m.window = lambda app: m.windows()[0]; m.matching = lambda app, ws: ws; m.a_dialog = lambda v: v['id'] != 'w-1'; m.there_are = lambda had: {v['id'] for v in m.windows()}; m.late = lambda app: False; m.wanted = lambda *a: None; m.all_shut = lambda v: None; m.key_of = lambda v: 'preview'; m.map_of = lambda k: {}; m.commands_of = lambda k: [('Export as PNG...', ['File']), ('Save As...', ['File'])]
    m.controls = lambda v, *a: [dict(c, bounds={}) for c in ([f_('button', 'Save'), f_('button', 'Cancel'), f_('textfield', 'Export As', shows[0], 'focused')] if v['id'] != 'w-1' else [])]
    try: return did, m.saved('preview', str(f)).split(' (')[0].replace(str(f), 'the file')
    except m.Fail as e: return did, str(e)
got = saving(False); check('a picture is exported: the command, the name, return', got == (['File > Export as PNG...', 'named', 'return'], 'ok, written: the file'), str(got))
got = saving(True); check('.. where the button stays off that window is shut and it is told, and nothing else is tried: all of them bring up the same one', got == (['File > Export as PNG...', 'escape'], 'preview was not brought to write "newTrue.png". the button that saves stays switched off'), str(got))

print('all right' if not bad else f'{len(bad)} wrong: {bad}'); sys.exit(bool(bad))
