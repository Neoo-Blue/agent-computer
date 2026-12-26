"""pc_save.py: a document goes into a file, in the kind that the ending of its name says. Which command of a program does that, which entry in its list of kinds is meant, what the windows after it want, and what has come of it. All of it is told by the words that stand there, never by the name of the program.
Nothing in here touches the computer: it is told what is to be seen, and says what a person would do next"""
import io, re, threading, zipfile

def bare(s):  # GTK 4 tells the name of a button and what it is for as one: Save Save
    s = re.sub(r'\s+', ' ', str(s or '').replace('&', '')).strip(' .\u2026:!*').lower(); return re.sub(r'^(.+) \1$', r'\1', s)
SORTS = {'picture': 'png jpg jpeg gif bmp webp tif tiff ico tga avif heic exr', 'sound': 'wav mp3 ogg flac m4a aac opus aiff aif wma', 'film': 'mp4 webm mkv avi mov mpg ogv', 'print': 'pdf ps eps xps', 'page': 'html htm epub', 'table': 'csv tsv'}
SORT = {e: k for k, v in SORTS.items() for e in v.split()}
MADE = {e for e, k in SORT.items() if k in ('picture', 'sound', 'film', 'print')} | {'epub', 'stl', 'obj', 'dxf', 'glb', 'fbx'}  # what comes out of a program, and is not what it keeps its own work in: such things are exported, where a program knows the difference
CALLED = {'picture': r'image|picture|graphics?|bitmap|photo', 'sound': r'audio|sound|song|music', 'film': r'video|movie|film|animation', 'print': r'document', 'table': r'data|table'}
KINDS = {  # an ending, and what programs call that kind besides
 'txt': r'\bplain text|\btext( file| document)?s?$|^text\b', 'csv': r'comma.separated', 'html': r'\bweb ?page|\bhtm\b', 'htm': r'\bweb ?page|\bhtml\b', 'md': 'markdown', 'rtf': r'\brich.?text', 'tex': 'latex',
 'docx': r'\bword\b.*\b(20(0[7-9]|[1-9]\d)|365)|\bword document$|office open xml( text|$)', 'doc': r'\bword\b.*\b(97|2000|2003)\b|microsoft word$', 'odt': r'\b(odf|open ?document) text( document)?$|^open ?document$',
 'xlsx': r'\bexcel\b.*\b(20(0[7-9]|[1-9]\d)|365)|\bexcel workbook$|office open xml spread|\b29500\b|\becma.?376\b', 'xls': r'\bexcel\b.*\b(97|2000|2003)\b', 'ods': r'\b(odf|open ?document) spreadsheet$',
 'pptx': r'\bpower ?point\b.*\b(20(0[7-9]|[1-9]\d)|365)|\bpowerpoint presentation$', 'ppt': r'\bpower ?point\b.*\b(97|2000|2003)\b', 'odp': r'\b(odf|open ?document) presentation$', 'odg': r'\b(odf|open ?document) drawing$',
 'jpg': r'\bjpe?g\b', 'jpeg': r'\bjpg\b', 'tif': r'\btiff\b', 'tiff': r'\btif\b', 'ps': r'\bpostscript', 'eps': r'\bencapsulated', 'svg': r'\bscalable vector', 'pdf': r'\bportable document', 'wav': r'\bwave\b', 'ogg': r'\bvorbis', 'm4a': r'\baac\b', 'mp4': r'mpeg.?4|\bh\.?264', 'xcf': r'\bgimp\b', 'kdbx': r'\bkeepass'}
ANY = re.compile(r'^(all|any) |\ball (files|formats|documents)\b|\bby (its |the )?(file )?extension\b|^auto(matic)?|\bautomatic(ally)?\b|^supported formats|^alle |^tous |^todos |\u6240\u6709|\u5168\u90e8', re.I)  # an entry that leaves it to the ending, or only says which files are listed
BY_ENDING = re.compile(r'\bby (its |the )?(file )?extension\b|^auto|\bautomatic(ally)?\b|\b(all|supported) formats\b', re.I)
PLAIN = set('txt csv tsv md html htm svg json xml py js css tex ini log'.split())
def fits(name, e):
    """How well a command or an entry goes with files that end in E: 10 when it says exactly that ending, 7 when it names it as a word, 5 when it calls the kind by its name. 0: not at all"""
    s = re.sub(r'[\u2122\xae]', '', bare(name)); ends = set(re.findall(r'(?<![\w.])\*?\.(\w{1,9})\b', s))
    if ends: return max(8.5, 10 - .1 * len(ends)) if e in ends else 0  # one that says others means those
    if re.search(rf'(?<![a-z0-9]){re.escape(e)}(?![a-z0-9])', s): return 7
    return 5 if e in KINDS and re.search(KINDS[e], s) else 0
def kind_for(entries, now, e):
    """Which entry of a list of kinds to choose for this ending. None: it may stay as it is. '': the list knows no such kind"""
    if fits(now, e) or len(entries) < 2 or BY_ENDING.search(str(now or '')): return None  # one entry is no choice: Xournal++ files
    best = max(entries, key=lambda x: fits(x, e))  # of several the first: the usual one stands in front of the special ones
    if fits(best, e): return best
    rest = next((x for x in entries if ANY.search(x)), ''); return None if ANY.search(str(now or '')) or rest and not any(re.search(r'\.\w{2,}', x) for x in entries) else rest  # Documents | All Files: that only sifts what is shown
def names_no(entries, e): return any(re.search(r'\.\w{2,}', x) for x in entries) and not any(fits(x, e) for x in entries)  # a list that names its kinds, and this one is not among them. "All Formats" may still take it, or write its own kind under that name: only when no other command is left
SAVE_AS = r'save( (the|a|this|your))?( \w+)? as|(speichern|sichern) unter|enregistrer sous|guardar como|salva con nome|salvar como|opslaan als|zapisz jako|\u0441\u043e\u0445\u0440\u0430\u043d\u0438\u0442\u044c \u043a\u0430\u043a|\u53e6\u5b58\u4e3a|\u53e6\u5b58\u65b0\u6a94|\u540d\u524d\u3092\u4ed8\u3051\u3066\u4fdd\u5b58'
EXPORT = r'export( (the|as|to))?( (?P<what>\w+))?( as| to)?|exportieren( als)?|exporter( sous)?|exportar( como)?|esporta|\u5bfc\u51fa(\u4e3a)?|\u532f\u51fa|\u30a8\u30af\u30b9\u30dd\u30fc\u30c8|\u044d\u043a\u0441\u043f\u043e\u0440\u0442'
BEGINS = re.compile(r'save|export|publish|download as|print to|speichern|sichern|enregistrer|exporter|exportieren|exportar|guardar|salva|esporta|opslaan|zapisz|\u0441\u043e\u0445\u0440|\u044d\u043a\u0441\u043f|\u53e6\u5b58|\u5bfc\u51fa|\u532f\u51fa|\u4fdd\u5b58|\u540d\u524d\u3092|\u30a8\u30af\u30b9')
OTHER = r'\b(session|template|palette|preset|layout|workspace|theme|profile|settings|selection|macro|style|channel|remote|encoding)s?\b'  # what can be saved as well, and is not the document
EDITOR = re.compile(r'^go ?to line|^(show )?line numbers|syntax highlight|^highlighting$', re.I)  # a program with such commands writes plain text: page.html is the text that stands there, not a coloured picture of it
ENDS = {*SORT, *KINDS, *MADE, 'midi', 'labels', 'selected'}
def ways(rows, e):
    """The commands that may write a file with this ending, the best first. ROWS: [(name, [the menus above it])] as they stand in the map of the program"""
    heads = {tuple(map(bare, up[:i + 1])) for _, up in rows for i in range(len(up))}; editor = e in PLAIN and any(EDITOR.search(bare(n)) for n, _ in rows); dots = any('...' in n or '\u2026' in n for n, _ in rows if re.match('save|export', bare(n))); out = []
    for i, (name, up) in enumerate(rows):
        s = bare(name); f = fits(name, e); p = 0; m = None; under = bool(up) and bool(re.fullmatch(f'{EXPORT}|{SAVE_AS}|convert( to)?', bare(up[-1])))  # Export > Plain Text...
        if (*map(bare, up), s) in heads or not under and not BEGINS.match(s): continue  # the title of one more menu. Inkscape has File > Export... and Extensions > Export > ..
        if re.search(OTHER, s) or e in MADE and re.match(r'save .*\bproject\b', s): continue  # a project is no sound
        if f: p = 90 + f if not editor else 70
        elif re.fullmatch(SAVE_AS, s): p = 80 if re.search(r'^save as$|^(?!save)', s) else 60
        elif m := re.fullmatch(EXPORT, s):
            what = m['what'] or ''; right = SORT.get(e) and re.fullmatch(CALLED.get(SORT[e], '(?!)'), what); p = (85 if e in MADE else 50) + (3 if right or re.search(r' (as|to)$', s) else 0 if not what else 1 if what in ('file', 'project') else -30 if what not in ENDS else -99)  # Export Labels is something else than Export Audio, and Export MP3 is no way to a FLAC
        elif re.fullmatch(r'save( a| as)? copy( as)?', s): p = 40
        elif re.fullmatch(r'save( (project|document|file|image|picture))?|speichern|sichern|enregistrer|guardar|salva|\u4fdd\u5b58', s): p = 30  # what has no name yet is asked for one here as well
        if p > 0: out.append((-p + 2 * len(up) + (9 if up else 5) * (dots and not re.search(r'\.\.\.|\u2026', name)), i, (*up, name)))  # a button never has dots. A line of a menu without them, though others have them: only the title of one more menu, which is filled when it opens, or it asks for no name
    return [x for _, _, x in sorted(out)]

NAME = re.compile(r'\b(file ?name|name|save as|export as|output( to)?( file)?|(to|destination) file|dateiname|nom( d[eu] fichier)?|nombre( d[eo]l? archivo)?|nome( (del )?file)?|bestandsnaam)$|\u6587\u4ef6\u540d|\u540d\u79f0|\u6a94\u540d|\u30d5\u30a1\u30a4\u30eb\u540d|\u540d\u524d|\u0438\u043c\u044f', re.I)
def field_for(items, title=''):
    """The field for the name of a file, if this is a window or a part of one that asks for it"""
    best = None, 2; sure = 2 + bool(re.match(f'{SAVE_AS}|{SAVES}', bare(title), re.I))  # in a window called "Save As" a field called "Name" is it, also when it is empty and the cursor stands elsewhere
    for c in items:
        st = c.get('states') or []
        if c['role'] not in ('textfield', 'searchfield', 'combobox') or 'disabled' in st or 'readonly' in st: continue
        s, v = bare(c.get('name')), str(c.get('value') or ''); has = bool(re.search(r'\w\.\w{2,5}$|^untitled', v, re.I)); n = sure * bool(NAME.search(s)) + has + ('focused' in st) - 3 * bool(re.search(r'search|look in|folder|filter|type|format', s)) - (c['role'] == 'combobox')
        if n > best[1]: best = c, n
    return best[0]
FOLDER = re.compile(r'\b(folder|directory|location|path|save in|ordner|verzeichnis|dossier|carpeta|cartella|pasta|map)\b|\u6587\u4ef6\u5939|\u76ee\u5f55|\u4f4d\u7f6e|\u8cc7\u6599\u593e|\u30d5\u30a9\u30eb\u30c0', re.I)
def folder_for(items, field):  # a field of its own for the folder, with a whole path in it: then the name alone goes into the other one. Audacity 3
    return next((c for c in items if c is not field and c['role'] in ('textfield', 'combobox') and not {'disabled', 'readonly'} & set(c.get('states') or []) and FOLDER.search(bare(c.get('name'))) and re.match(r'(/|~|[a-z]:[\\/]|\\\\)', str(c.get('value') or ''), re.I)), None)
def refused(items):  # the button that would save is there, and switched off: what stands in the field for the name does not do
    r = ['disabled' in (c.get('states') or []) for c in items if c['role'] == 'button' and re.fullmatch(f'{SAVES}|export|{INSTEAD}', bare(c.get('name')))]; return bool(r) and all(r)
def went_in(shows, path, name, stem):  # is it this file that the field names now? The name alone does as well, also without its ending. But GTK itself puts a name into that field once it has read the folder, and then the path stands behind that one: notes.txt/home/ann/plan.pdf
    return shows.endswith((name, stem)) and (shows == path or not shows.endswith(path))
def only_writes(items, field):  # no list of kinds, and a name of the program's own kind stands there, Diagram1.dia: whatever ending is typed, that is what it writes. A text is a text under every name, and what is exported goes by the ending
    m = re.search(r'\w\.(\w{2,9})$', str(field.get('value') or '')); x = m[1].lower() if m else ''
    return '' if x in MADE | PLAIN or any(list_of_kinds(c) and not only_sifts(c) for c in items) else x
def only_sifts(c): v = str(c.get('value') or c.get('name') or ''); return bool(re.search(r'^all files|^\w+ files?$|^documents$', v, re.I)) and not re.search(r'\.\w{2,}', v)
def list_of_kinds(c):  # may this be the list in which the kind of the file is chosen? One of folders, of encodings or of units is none
    if c['role'] not in ('combobox', 'menubutton') or 'disabled' in (c.get('states') or []): return False
    s, v = bare(c.get('name')), str(c.get('value') or c.get('name') or '')
    if c['role'] == 'menubutton' and not c.get('value') and re.fullmatch(r'(item |file )?types?|typ|tipo|\u7c7b\u578b|\u985e\u578b|\u7a2e\u985e|\uc720\ud615', s): return False  # the heading of a column in the list of files: Windows lets one sift by it
    if re.fullmatch(r'(file ?|object ?)?names?|dateiname|nom( (du|de) fichier)?|nombre( de (archivo|fichero))?|nome( (do arquivo|do ficheiro|file|del file))?|\u6587\u4ef6\u540d|\u6a94\u6848\u540d\u7a31|\u30d5\u30a1\u30a4\u30eb\u540d|\ud30c\uc77c \uc774\ub984', s): return False  # the names that were used last, each with its ending
    return not re.search(r'look in|save in|folder|places|encoding|line end|units?$|zoom', s) and bool(re.search(r'\b(type|format|kind|filter|dateityp|formato?|tipo)\b|\u7c7b\u578b|\u683c\u5f0f|\u5f62\u5f0f', s) or re.search(r'\*?\.\w{2,9}\b', v) or ANY.search(v) or re.search(r'\b(files|documents|graphics|image|microsoft|spreadsheets)\b', v, re.I))
PART = re.compile(r'((the|current|only|just) )*(selection|selected|marked|highlighted|auswahl|ausgew\xe4hlt|s\xe9lection|selecci|selezion)|\u9009\u4e2d|\u9009\u5b9a|\u6240\u9009|\u9078\u629e', re.I)
ALL = ('all|everything|alles?|tout|todo|tutto|\u5168\u90e8|\u6240\u6709|\u5168\u3066|\u3059\u3079\u3066', r'(all|every|(the )?(whole|entire)|complete|alle|tou(te)?s|tod[oa]s|tutt[ei]) .+', 'page|document|workbook|drawing')
def all_of(items):
    """Something is selected, a chart or two cells, and so this window would write that alone. The radio button for all of it, of the same group: the nearest one. None: it writes all"""
    r = [(bare(c.get('name')), c, bool({'checked', 'pressed', 'selected'} & set(c.get('states') or []))) for c in items if c['role'] == 'radiobutton' and 'disabled' not in (c.get('states') or [])]
    at = lambda c: (c.get('bounds') or {}).get('y', 0) + (c.get('bounds') or {}).get('x', 0)
    for s, c, on in r:
        for rx in ALL if on and PART.match(s) else ():
            if near := [x for t, x, on_ in r if not on_ and re.fullmatch(rx, t)]: return min(near, key=lambda x: abs(at(x) - at(c)))
LEAVES = {'cancel', 'stop', 'abort', 'pause', 'hide', 'abbrechen', 'annuler', 'cancelar', 'annulla', '\u53d6\u6d88'}
FRAME = {'close', 'minimize', 'maximize', 'restore', 'system', 'help', ''}
THERE = re.compile(r'already exists|exists already|\boverwrit|\breplace (it|the|this|existing)|existiert bereits|existe d\xe9j\xe0|ya existe|esiste gi\xe0|\u5df2\u5b58\u5728|\u8986\u76d6|\u65e2\u306b\u5b58\u5728', re.I)
INSTEAD = r'(yes, )?(replace|overwrite|write over)( (it|file|the file|existing file))?|ersetzen|\xfcberschreiben|remplacer|reemplazar|sovrascrivi|\u66ff\u6362|\u8986\u76d6'
OVER = INSTEAD + r'|yes|ja|oui|s\xed|\u662f'
MEANT = r'keep( current| this)?( format)?|keep using .*|use (?!odf|open ?document|default).*(format|document)|continue( in this format)?|(yes, )?save anyway'  # a kind that cannot keep everything: that is what was asked for
LESS = re.compile(r'keep using|text.only|\bonly (the )?(active|current|first|visible) (sheet|page|layer|slide)|in this format|(features|formatting|content|metadata|layers|characters|transparency|project)\b.{0,90}\b(not|lost|lose|cannot|merged|flatten|visible)|is for an? .{3,40} project', re.I)  # it says that something will be missing in the file
WRONG = re.compile(r"\b(error|fail(ed|ure)|cannot|can't|could ?n[o']t|unable|not (possible|permitted|allowed|supported|found|exist|match)|denied|invalid|no space|read.only)\b|fehler|erreur|errore|\u9519\u8bef|\u5931\u8d25|\u65e0\u6cd5", re.I)
SAVES = r'save|speichern|sichern|enregistrer|guardar|salva|\u4fdd\u5b58'
GOES = ('export', 'save', 'ok', 'create', 'write', 'convert', 'continue', 'exportieren', 'speichern', 'sichern', 'exporter', 'enregistrer', 'exportar', 'guardar', 'esporta', 'salva', 'aceptar', '\u5bfc\u51fa', '\u4fdd\u5b58', '\u786e\u5b9a', '\u66f8\u304d\u51fa\u3059')
def asks(title, items, named):
    """What a window wants that has come up while a document is being saved. NAMED: it has been given its name already. ->
    ('name', the field) | ('over', the button that writes over what is there) | ('press', the button that goes on, what is lost by it or '') | ('wait', its text): it is at work | ('says', its text): somebody has to decide"""
    said = ' '.join(dict.fromkeys(re.sub(r'\s+', ' ', str(x)).strip() for x in [title, *(c.get('name') or c.get('value') or '' for c in items if c['role'] in ('statictext', 'label', 'text', 'heading', 'paragraph', 'document'))] if x))
    able = [(bare(c.get('name')), c) for c in items if c['role'] in ('button', 'splitbutton') and 'disabled' not in (c.get('states') or []) and bare(c.get('name')) not in FRAME]
    first = lambda rx: next((c for s, c in able if re.fullmatch(rx, s)), None); f = field_for(items, title)
    if named and (b := first(OVER if THERE.search(said) else INSTEAD)): return 'over', b  # GNOME Files writes Replace on its button as soon as a name is there already, and asks only after that
    if named and (b := first(MEANT)): return 'press', b, said
    if f and not named and any(s in GOES or re.fullmatch(INSTEAD, s) for s, _ in able + [(bare(c.get('name')), c) for c in items if c['role'] == 'button']): return 'name', f
    main = next((c for g in GOES for s, c in able if s == g and not re.search(r'\.\.\.|\u2026', c['name'])), None)  # "Save..." with its dots leads to one more window: Audacity's tags have that beside the OK
    if not named and main and re.match(SAVES, bare(main['name'])): return 'wait', said  # it would go into a file of the name that the program thinks of
    if LESS.search(said) and (b := main or first('yes|ja|oui|s\xed|\u662f')): return 'press', b, said
    if not WRONG.search(said) and not main and all(s in LEAVES for s, _ in able) and not f: return 'wait', said  # "Export in progress": nothing to answer, it writes
    if WRONG.search(said) or not main: return 'says', said
    return 'press', main, ''

BEGIN = {'pdf': (b'%PDF',), 'png': (b'\x89PNG',), 'jpg': (b'\xff\xd8',), 'jpeg': (b'\xff\xd8',), 'gif': (b'GIF8',), 'bmp': (b'BM',), 'tif': (b'II', b'MM'), 'tiff': (b'II', b'MM'), 'webp': (b'RIFF',), 'wav': (b'RIFF', b'RF64'), 'ogg': (b'OggS',), 'flac': (b'fLaC',), 'ps': (b'%!',), 'eps': (b'%!', b'\xc5\xd0'), 'rtf': (b'{\\rtf',), 'xcf': (b'gimp xcf',), 'doc': (b'\xd0\xcf',), 'xls': (b'\xd0\xcf', b'\t'), 'ppt': (b'\xd0\xcf',), **dict.fromkeys('docx xlsx pptx odt ods odp odg epub'.split(), (b'PK',))}
def is_it(f):  # is there in it what its ending says? A program that knows no PDF writes its own kind under the name x.pdf
    b = BEGIN.get(f.suffix[1:].lower())
    with open(f, 'rb') as x: s = x.read(4096); return s.startswith(b) if b else f.suffix[1:].lower() not in PLAIN or b'\0' not in s and not s.startswith(b'PK\x03\x04')
ONE = threading.Lock()  # that library does one thing at a time
def pdf(f, first=1, most=0):  # how many pages, the words on the first one, and pictures of so many from there on
    from pypdfium2 import PdfDocument
    with ONE:
        d = PdfDocument(f.read_bytes()); n = len(d)  # its bytes, so that the file is free again at once
        try: return n, ' '.join(d[0].get_textpage().get_text_range().split()) if n else '', [d[i].render(scale=min(1500 / max(d[i].get_size()), 4)).to_pil().convert('RGB') for i in range(first - 1, min(first - 1 + most, n))]
        finally: d.close()
def told(f):
    """What this file holds, in a few words, for whoever would open it once more only to look: 800 x 600 pixels. '' when nothing is known of such files"""
    e = f.suffix[1:].lower(); some = lambda n, word: f'{n} {word}{"s" * (n != 1)}'
    try:
        if SORT.get(e) == 'picture':
            from PIL import Image
            with Image.open(f) as im: return f'{im.width} x {im.height} pixels'
        if e == 'pdf':
            try: n, s, _ = pdf(f)
            except ImportError: n, s = len(re.findall(rb'/Type\s*/Page(?![a-zA-Z])', f.read_bytes())), ''
            return some(n, 'page') * bool(n) + (f': "{s[:97] + "..." if len(s) > 100 else s}"' if s else '')
        if e == 'wav':
            import wave
            with wave.open(str(f)) as w: return f'{w.getnframes() / w.getframerate():.1f} s of sound'
        if e in ('txt', 'csv', 'tsv', 'md') and f.stat().st_size < 2e7: return some(len(f.read_text('utf-8', 'replace').splitlines()), 'line')
        if zipfile.is_zipfile(f):
            with zipfile.ZipFile(f) as z:
                names = z.namelist(); n = lambda rx: sum(bool(re.search(rx, x)) for x in names); x = z.read('content.xml').decode('utf-8', 'replace') if 'content.xml' in names else ''; k = lambda rx: len(re.findall(rx, x))
                return ', '.join(some(m, word) for m, word in ((n(r'worksheets/sheet[^/]*\.xml$') or k(r'<table:table[ >]') * (e == 'ods'), 'sheet'), (n(r'slides/slide\d+\.xml$') or k(r'<draw:page[ >]'), 'slide' if e != 'odg' else 'page'), (n(r'charts/chart\d+\.xml$') or n(r'^Object \d+/$|^Object \d+/content\.xml$') * (e == 'ods'), 'chart'), (n(r'media/|^Pictures/.'), 'picture')) if m)
    except Exception: pass  # only something to say besides: the file is there
    return ''
