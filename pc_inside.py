"""What the files of a program tell about it, in milliseconds and without opening anything: every dialog with all its fields, its keys, and the doors by which it can be driven without its windows.

  dialogs(exe)      [(title, [(kind, text)])]: field, list, box, choice, button. Older programs carry all their dialogs in their file
  keys(exe)         [(what it does, keys)] from the table of keys in the file, as far as the file says what they do
  doors(exe)        ['Dispatch("Word.Application")', 'commands beside it: 7z.exe', ..]
  fits(rows, want)  the rows that speak of what is wanted, the best first: a rare word counts more than one that stands everywhere
  places(rows, want, way)  the commands for each thing that a wish is made of

Data only: the files are read, nothing in them is run."""
import collections, math, os, pathlib, re, struct, sys, time
WIN = sys.platform == 'win32'
KIND = {0x80: 'button', 0x81: 'field', 0x82: 'text', 0x83: 'list', 0x84: 'bar', 0x85: 'list'}
CLASSES = {'syslistview32': 'list', 'systreeview32': 'tree', 'systabcontrol32': 'tabs', 'comboboxex32': 'list', 'richedit20w': 'field', 'richedit20a': 'field', 'richedit50w': 'field', 'edit': 'field', 'combobox': 'list', 'listbox': 'list', 'msctls_trackbar32': 'slider', 'msctls_hotkey32': 'field', 'sysdatetimepick32': 'date', 'button': 'button', 'static': 'text', 'syslink': 'link'}
plain = lambda s: re.sub(r'\s+', ' ', re.sub(r'\(&(\w)\)', '', s).replace('&&', '\0').replace('&', '').replace('\0', '&')).strip()

def one_dialog(b):  # a dialog as it lies in the file
    ex = struct.unpack_from('<HH', b) == (1, 0xffff); at = 8 if ex else 0; style = struct.unpack_from('<I', b, 12 if ex else 0)[0]; at = 16 if ex else 8; n = struct.unpack_from('<H', b, at)[0]; at += 10
    def text(at):  # words, or the number of something: (what, where it goes on)
        v = struct.unpack_from('<H', b, at)[0]
        if v == 0: return '', at + 2
        if v == 0xffff: return struct.unpack_from('<H', b, at + 2)[0], at + 4
        end = at
        while struct.unpack_from('<H', b, end)[0]: end += 2
        return b[at:end].decode('utf-16-le', 'replace'), end + 2
    _, at = text(at); _, at = text(at); title, at = text(at)
    if style & 0x40: at += 6 if ex else 2; _, at = text(at)
    out = []
    for _ in range(min(n, 200)):
        at = (at + 3) & ~3
        if at + 18 > len(b): break
        s = struct.unpack_from('<I', b, at + (8 if ex else 0))[0]; at += 24 if ex else 18; c, at = text(at); t, at = text(at); more = struct.unpack_from('<H', b, at)[0]; at += 2 + more
        kind = KIND.get(c) if isinstance(c, int) else CLASSES.get(c.lower(), ''); t = plain(t) if isinstance(t, str) else ''
        if kind == 'button': kind = {2: 'box', 3: 'box', 5: 'box', 6: 'box', 4: 'choice', 9: 'choice', 7: 'group'}.get(s & 15, 'button')
        if kind: out.append((kind, t))
    rows = []; label = ''
    for kind, t in out:  # a text before a field is its name
        if kind in ('text', 'group'): label = t or label; continue
        if kind in ('field', 'list', 'tree', 'slider', 'date', 'tabs'): rows.append((kind, label.rstrip(':').strip() or t)); label = ''; continue
        if t: rows.append((kind, t))
    return plain(title) if isinstance(title, str) else '', rows

def read(path):  # what lies in one file: its dialogs, its keys with the numbers of the commands, and the words for those numbers
    import ctypes as C; from ctypes import wintypes as W
    K = C.WinDLL('kernel32', use_last_error=True); H = C.c_void_p; FN = C.WINFUNCTYPE(W.BOOL, H, H, H, H)
    for n, r, a in (('LoadLibraryExW', H, [W.LPCWSTR, H, W.DWORD]), ('FindResourceW', H, [H, H, H]), ('LoadResource', H, [H, H]), ('LockResource', H, [H]), ('SizeofResource', W.DWORD, [H, H]), ('FreeLibrary', W.BOOL, [H]), ('EnumResourceNamesW', W.BOOL, [H, H, FN, H])): f = getattr(K, n); f.restype, f.argtypes = r, a
    out = {'dialogs': [], 'keys': [], 'names': {}}; m = K.LoadLibraryExW(str(path), None, 0x22)  # as data only: nothing of it runs
    if not m: return out
    try:
        def each(kind):
            names = []; K.EnumResourceNamesW(m, kind, FN(lambda _, t, n, p: (names.append(n if (n or 0) < 65536 else C.wstring_at(n)), 1)[1]), None)
            for n in names[:900]:
                r = K.FindResourceW(m, C.cast(C.c_wchar_p(n), H) if isinstance(n, str) else n, kind); d = r and K.LoadResource(m, r); p = d and K.LockResource(d); z = r and K.SizeofResource(m, r)
                if p and z: yield n, C.string_at(p, z)
        for n, b in each(5):
            try: t, rows = one_dialog(b)
            except (struct.error, IndexError): continue
            if rows: out['dialogs'].append((t, rows))
        for n, b in each(9):
            for i in range(0, len(b) - 7, 8):
                f, k, c = struct.unpack_from('<HHH', b, i); f &= 0x7f
                key = {**{0x70 + j: f'f{j + 1}' for j in range(24)}, 0x2e: 'delete', 0x2d: 'insert', 0x0d: 'return', 0x1b: 'escape', 0x09: 'tab', 0x20: 'space', 0x08: 'backspace', 0x21: 'pageup', 0x22: 'pagedown', 0x23: 'end', 0x24: 'home', 0x25: 'left', 0x26: 'up', 0x27: 'right', 0x28: 'down', 0x6b: 'plus', 0x6d: 'minus', 0xbb: '=', 0xbd: 'minus', 0xbc: ',', 0xbe: '.', 0xbf: '/'}.get(k) or (chr(k).lower() if 0x30 <= k <= 0x5a else '') if f & 1 else ''
                if key: out['keys'].append((c, '+'.join([h for h, v in (('ctrl', 8), ('alt', 16), ('shift', 4)) if f & v] + [key])))
        for n, b in each(6):  # words by sixteens
            at = 0
            for i in range(16):
                if at + 2 > len(b): break
                z = struct.unpack_from('<H', b, at)[0]; t = b[at + 2:at + 2 + 2 * z].decode('utf-16-le', 'replace'); at += 2 + 2 * z
                if t and isinstance(n, int): out['names'][(n - 1) * 16 + i] = t
        def menu(b):  # the words for the numbers of commands stand in the menus
            if struct.unpack_from('<H', b)[0]: return
            at = 4 + struct.unpack_from('<H', b, 2)[0]
            while at + 4 <= len(b):
                f = struct.unpack_from('<H', b, at)[0]; at += 2; c = None
                if not f & 0x10: c = struct.unpack_from('<H', b, at)[0]; at += 2
                end = at
                while end + 2 <= len(b) and struct.unpack_from('<H', b, end)[0]: end += 2
                t = b[at:end].decode('utf-16-le', 'replace'); at = end + 2
                if c and t: out['names'][c] = t.split('\t')[0]
        for n, b in each(4):
            try: menu(b)
            except struct.error: pass
    finally: K.FreeLibrary(m)
    return out

KEPT = {}
def files(exe):  # the program and what lies beside it and belongs to it
    exe = pathlib.Path(exe); own = [exe]; near_ = 5 if exe.parent.name.lower() in ('downloads', 'desktop', 'documents', 'temp', 'tmp', 'bin', 'tools', 'apps') else 2  # 7zG.exe has the windows of 7zFM.exe. In a folder of its own what is called nearly the same belongs together
    try: own += sorted((p for p in exe.parent.iterdir() if p != exe and (p.suffix.lower() == '.dll' or p.suffix.lower() == '.exe' and p.stem.lower()[:near_] in (exe.stem.lower()[:near_], re.sub(r'\W', '', exe.parent.name.lower())[:near_]) and not re.search('unins|updat|setup|crash|helper|report', p.stem, re.I) and not console(p)) and 20_000 < p.stat().st_size < 60_000_000), key=lambda p: (not p.stem.lower().startswith(exe.stem.lower()[:3]), p.stat().st_size))[:14] if 'system32' not in str(exe.parent).lower() and exe.parent != pathlib.Path(os.environ.get('SystemRoot', 'C:/Windows')) else []
    except OSError: pass
    return own
def inside(exe, secs=1.5):
    if not WIN or not exe: return {'dialogs': [], 'keys': []}
    if exe in KEPT: return KEPT[exe]
    end = time.time() + secs; dialogs, keys = [], []
    for f in files(exe):
        if time.time() > end: break
        try: r = read(f)
        except OSError: continue
        dialogs += r['dialogs']
        for c, k in r['keys']:
            t = re.split(r'[\n\t]', r['names'].get(c, ''))[-1 if '\n' in r['names'].get(c, '') else 0]; t = plain(t)
            if 2 < len(t) < 80 and (t, k) not in keys: keys.append((t, k))
    KEPT[exe] = {'dialogs': dialogs, 'keys': keys}; return KEPT[exe]
def dialogs(exe): return inside(exe)['dialogs']
def keys(exe): return inside(exe)['keys']

def console(p):  # does this program speak in a console?
    try:
        with open(p, 'rb') as f:
            b = f.read(4096); at = struct.unpack_from('<I', b, 60)[0]
            if at + 96 > len(b): f.seek(at); b = f.read(200); at = 0
        return b[at:at + 2] == b'PE' and struct.unpack_from('<H', b, at + 92)[0] == 3
    except (OSError, struct.error): return False
SERVERS = {}
def servers():  # which programs can be driven from outside by their own words: {file: [names]}
    if SERVERS: return SERVERS
    import winreg as R; got = collections.defaultdict(list)
    for root in (R'SOFTWARE\Classes\CLSID', R'SOFTWARE\Classes\WOW6432Node\CLSID'):
        for hive in (R.HKEY_LOCAL_MACHINE, R.HKEY_CURRENT_USER):
            try: top = R.OpenKey(hive, root)
            except OSError: continue
            for i in range(R.QueryInfoKey(top)[0]):
                try:
                    c = R.EnumKey(top, i); path = R.QueryValue(top, c + '\\LocalServer32')
                    try: name = R.QueryValue(top, c + '\\VersionIndependentProgID')
                    except OSError: name = R.QueryValue(top, c + '\\ProgID')
                except OSError: continue
                m = re.match(r'\s*"?([^"]+?\.exe)', path or '', re.I)
                if m and name and name not in got[os.path.basename(m[1]).lower()]: got[os.path.basename(m[1]).lower()].append(name)
    SERVERS.update(got or {'': []}); return SERVERS
def registered(name):
    import winreg as R
    try: R.CloseKey(R.OpenKey(R.HKEY_CLASSES_ROOT, name)); return True
    except OSError: return False
DOORS = {}  # asked again and again, and the folder of a large program holds twenty thousand files
def doors(exe):
    if not exe: return []
    if str(exe) not in DOORS:
        try: DOORS[str(exe)] = (_doors if WIN else doors_mac if sys.platform == 'darwin' else doors_linux)(exe)
        except (OSError, ValueError): return []
    return DOORS[str(exe)]
TEXTS = {'image/svg+xml': 'svg', 'application/vnd.jgraph.mxfile': 'drawio', 'application/x-openscad': 'scad', 'text/vnd.graphviz': 'gv', 'application/vnd.recordare.musicxml+xml': 'musicxml', 'text/x-lilypond': 'ly', 'application/vnd.google-earth.kml+xml': 'kml', 'application/gpx+xml': 'gpx', 'image/vnd.dxf': 'dxf'}  # documents that are plain text: whoever can write them need not draw them
def as_text(name, e): return f'its documents are plain text (.{e}): ' + (f'draw {name} "save=/path/name.svg" <<SVG takes a whole drawing at once' if e == 'svg' else f'a whole one can be written as a file and then opened, open {name} "/path/name.{e}"') + '. That is much quicker than making it step by step, and by hand comes only what is left to change'
def takes_svg(exe): return any('plain text (.svg)' in x for x in doors(exe)) or pathlib.PurePath(str(exe)).stem.lower() == 'inkscape'  # are its own documents SVG?
def doors_mac(exe):  # its dictionary for AppleScript, and the commands that lie in it
    app = next((p for p in pathlib.Path(exe).parents if p.suffix == '.app'), None); out = []
    if not app: return out
    import plistlib
    try: about = plistlib.loads((app / 'Contents/Info.plist').read_bytes())
    except (OSError, ValueError, plistlib.InvalidFileException): about = {}
    if about.get('NSAppleScriptEnabled') in (True, 'YES', 'true', 1) or about.get('OSAScriptingDefinition'): out.append(f"its own words, the fastest way for much at once: osascript -e 'tell application \"{app.stem}\" to ..' (sdef \"{app}\" lists them all)")
    if e := next((e for e in [str(x).lower() for x in (about.get('CFBundleDocumentTypes') or [{}])[0].get('CFBundleTypeExtensions') or []][:1] if e in TEXTS.values()), ''): out.append(as_text(f'"{app.stem}"' if ' ' in app.stem else app.stem, e))
    mine = [p for d in ('Contents/Helpers', 'Contents/SharedSupport/bin', 'Contents/Resources/bin', 'Contents/Resources/app/bin', 'Contents/MacOS') if (app / d).is_dir() for p in sorted((app / d).iterdir()) if p.is_file() and os.access(p, os.X_OK) and str(p) != str(exe) and not re.search(r'crash|update|helper|report|\.(dylib|so)$', p.name, re.I)]
    if mine: out.append('commands that come with it: ' + ', '.join(map(str, mine[:6])))
    return out
def doors_linux(exe):  # what else its entry in the menu can start, its page in the manual, and the name under which it takes orders on the bus
    import pc_linux as S, shlex; exe = os.path.realpath(exe); out, ways, names = [], [], {pathlib.Path(exe).stem}
    if re.match(r'(python|perl|ruby|java|node|gjs|bash|dash|sh|mono)[\d.]*$', os.path.basename(exe)): return []  # that is who reads the program, not the program
    for _, f in S.apps():
        g, _own = S.aimed(f)
        if not g or os.path.realpath(g) != exe and not (os.path.dirname(exe) not in ('/usr/bin', '/bin', '/usr/local/bin') and os.path.dirname(os.path.realpath(g)) == os.path.dirname(exe)): continue
        names.add(os.path.basename(g)); t = open(f, encoding='utf-8', errors='replace').read()
        for part in re.split(r'^\[Desktop Action [^\]]+\]\s*$', t, flags=re.M)[1:]:
            d = dict(re.findall(r'^(Name|Exec)\s*=\s*(.*?)\s*$', part.split('\n[')[0], re.M)); line = re.sub(r'\s*%[a-zA-Z]', '', d.get('Exec', ''))
            if line and len(shlex.split(line)) > 1: ways.append(f"{line} ({d.get('Name', '')})")
        if (m := re.search(r'^MimeType\s*=\s*([^;\n]+)', t, re.M)) and m[1].strip() in TEXTS and not any('plain text' in x for x in out): out.append(as_text(pathlib.Path(exe).stem, TEXTS[m[1].strip()]))
    if ways: out.append('it also starts with: ' + ', '.join(dict.fromkeys(ways[:9])))
    pages = [n for n in sorted(names) if any(next(pathlib.Path(d).glob(f'man1/{n}.1*'), None) for d in ('/usr/share/man', '/usr/local/share/man'))]
    if pages: out.append(f'what it can do from the shell: man {pages[0]}')
    at = [n for n in S.names_on() if not n.startswith((':', 'org.freedesktop.DBus'))]; who = S.session().ask([('org.freedesktop.DBus', '/org/freedesktop/DBus', 'org.freedesktop.DBus', 'GetConnectionUnixProcessID', 's', (n,)) for n in at], 1)
    bus = [n for n, r in zip(at, who) if r and os.path.realpath(S.file(r[0]) or '/') == exe]
    if bus: out.append(f'takes orders on the session bus as {", ".join(bus[:4])}: gdbus introspect --session --dest {bus[0]} --object-path / --recurse')
    return out
def _doors(exe):
    exe = pathlib.Path(exe); out = []; names = servers().get(exe.name.lower(), []); app = [n for n in names if re.search(r'\.application$', n, re.I)] or [n for n in dict.fromkeys(x.split('.')[0] + '.Application' for x in names) if registered(n)]
    if app: out.append('its own words, the fastest way for much at once: ' + ', '.join(f'Dispatch("{n}")' for n in app[:3]) + ' in pc py')
    if not str(exe).lower().startswith(os.environ.get('SystemRoot', 'C:/Windows').lower()):
        try: mine = [p for d in {exe.parent, exe.parent / 'bin'} if d.is_dir() for p in d.iterdir() if p.suffix.lower() in ('.exe', '.com')][:60]
        except OSError: mine = []
        more = [p.name for p in mine if p != exe and console(p) and not re.search(r'unins|crash|update|setup|helper|report|elevat|vcredist', p.name, re.I)]
        if len(more) > 5: more = [m for m in more if m.lower()[:3] in (exe.stem.lower()[:3], exe.parent.name.lower()[:3])]
        if more: out.append(f'commands beside it in {exe.parent}: ' + ', '.join(more[:8]))
        try: py = next((p for q in ('', '*/', '*/*/') for p in exe.parent.glob(q + 'python3*.dll')), None) if exe.parent.parts[1:2] and len(exe.parent.parts) > 2 else None
        except OSError: py = None
        if py: out.append('it has Python inside: look for its console or its option to run a script')
    return out

LITTLE = {'the', 'and', 'for', 'with', 'how', 'into', 'from', 'that', 'this', 'you', 'your', 'can', 'use', 'using', 'make', 'get', 'set', 'all', 'one', 'two', 'its', 'are', 'was', 'has', 'have', 'then', 'them', 'new', 'out', 'see', 'what', 'done', 'put'}
EAST = r'[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7a3]'  # Chinese, Japanese and Korean have no gaps between words: there every two signs are taken as one
def words(want): return [x for x in dict.fromkeys(y for q in re.findall(rf'{EAST}+|(?:(?!{EAST})\w)+', want.lower()) for y in ([q[i:i + 2] for i in range(len(q) - 1)] if re.match(EAST, q) and len(q) > 2 else [q])) if x not in LITTLE and (len(x) > 2 or not x.isascii() or x.isdigit())]
# people and programs have different words for the same thing: what is wanted is "encrypted", the program says "password". Beginnings of words, one group to a line
SAME = [x.split() for x in '''zip compress pack archiv rar
encrypt password protect secur lock
picture photo image bitmap drawing
movie video film clip
sound audio music song track mp3 wav
convert export transcod save render
cut trim crop split
join merg combin concat append
delet remov eras clear
creat new add insert
chang edit modif alter
open load import
search find look locat
setting option prefer propert configur customi
colour color fill shad tint hue
font typeface text
size resiz scal width height dimension big larg small half twice doubl zoom
turn rotat flip mirror orient upside
move mov translat position arrang
copy duplicat clon
chart graph diagram plot
table grid matri
page sheet slide
print printer
undo revert restor
line stroke border outline
layer group
slice layer gcode toolpath
play start run launch begin
record captur
stop end quit exit clos
speed fast rate quick
list menu
link url hyperlink address
note comment remark annotat
filter sort order
sum total averag count formula function calculat
query sql select
form dialog
column field
row record
report summary
email mail messag
contact people person
date time calendar schedul
smooth blur soft
background canvas backdrop
shape rectangl circl ellips polygon
subtitl caption
quality bitrate resolution dpi
backup sync
share send publish'''.splitlines()]
WEAK = {'file', 'files', 'document', 'something', 'thing', 'things', 'program', 'app', 'window', 'down', 'back', 'over', 'every', 'each', 'whole', 'also', 'some', 'more', 'three', 'four', 'five', 'want', 'like', 'look', 'show', 'name', 'names'}  # said in nearly every wish, and standing nearly everywhere
def stem(x): return re.sub(r'(?<=\w{4})(ings?|ed|es|s|ion|ions|ment|ments|er|ers|e|al|able)$', '', x) if x.isascii() else x
def meant(x):  # how that word may stand in a program: itself, and what else is said for the same
    s = stem(x); more = {y for g in SAME if any(s.startswith(y) or len(s) > 3 and y.startswith(s) for y in g) for y in g}; one = lambda ys: re.compile(('' if re.match(EAST, x) else r'(?<!\w)') + '(' + '|'.join(sorted(map(re.escape, ys), key=len, reverse=True)) + ')')
    return one([s if len(s) > 3 or not x.isascii() else x + r'']), one(more) if more else None
def fits(rows, want, text=lambda r: r[0], most=8, own=''):  # OWN: the name of the program. Its words stand everywhere in it and say nothing
    q = words(want); mine = set(re.findall(r'\w+', own.lower())); low = [text(r).lower() for r in rows]
    if not q or not rows: return []
    has = [meant(x) for x in q]; self_ = [x not in mine and any(a.search(t) for t in low) for x, (a, _) in zip(q, has)]  # the very word stands in the program: then what else it could be called counts for less
    val = lambda x, a, b, s, t: (0 if x in mine else 1) if a.search(t) else (.6 if s else .9) if b and b.search(t) else 0; hit = [[val(x, *h, s, t) for x, h, s in zip(q, has, self_)] for t in low]
    if not any(map(any, hit)): hit = [[a.search(t) is not None for a, _ in has] for t in low]
    worth = [math.log(1 + len(rows) / (1 + sum(h[i] for h in hit))) * (.35 if q[i] in WEAK else 1) / (1 + .2 * i) for i in range(len(q))]  # what is said first is what it is about
    got = sorted(((sum(w * h for w, h in zip(worth, hh)) - min(.25, len(low[i]) / 400), -i) for i, hh in enumerate(hit) if any(hh)), reverse=True); best = got[0][0] if got else 0
    return [rows[-i] for v, i in got if v > .4 * best][:most]
CUT = re.compile(r'[,;:!?\n]+|\.(?=\s|$)|\b(?:and|then|und|dann|et|puis|luego)\b|[\u3001\u3002\uff0c\uff1b]', re.I)
SAID = [(re.compile(f'({a})$'), b.split()) for a, b in (  # what people say -> how a program calls it, never the other way round
    ('red|green|blue|orange|yellow|white|black|gr[ae]y|purple|violet|pink|brown|dark|bright', 'color colour fill'), ('grayscale', 'desat gray grey black'),
    (r'words?|writ\w*|type|letters|say\w*|titled?|headline', 'text'), (r'middle|cent(er|re)\w*|beside|evenly', 'align cent'), (r'loud\w*|quiet\w*', 'volum amplif gain normali'), ('run|start|execute', 'run execut start play'),
    ('half|twice|pixels?|px|wide', 'scale resiz size'), ('jpe?g|png|webp|gif|bmp|tiff?|pdf|svg|mp3|wav|ogg|flac|csv|xlsx|docx|odt', 'export save'), ('goto', 'go jump'),
    ('round|oval|rings?|dis[ck]s?|badge|dots?', 'circl ellips'), ('squares?|box(es)?', 'rectangl'), (r'draw\w*|paint\w*|sketch\w*', 'creat brush pencil'), (r'spots?|blemish\w*|retouch\w*', 'clone heal stamp'))]
SMALL = 'new', 'all', 'as'  # little words that are commands, or half of one: New, Save All, Export As
ENDS = r'(?:e|y|es|(?:ed|er|ing|ion|al|ment|ness|\w(?:ed|er|ing))?s?)?(?!\w)'  # photo is not Photocopy, and four is not Fourier
def places(rows, want, way, most=10, own=''):
    """The commands that a wish needs, each a row with its name in front, WAY(row) with the menus it lies in. "New image, fill it blue, export it" speaks of three things, and no command fits all of them: so the best for the first, for the second, for the third, then the next best of each"""
    token = lambda s: re.findall(r'[^\W_]+', s.lower()); depth = lambda r: way(r).count(' > '); tops = {way(r).split(' > ')[0].lower() for r in rows if depth(r)}; rows = list({way(r): r for r in rows if depth(r) or r[0].lower() not in tops}.values())
    low = [way(r).lower() for r in rows]; names = [[x for x in token(r[0]) if x in SMALL or x not in LITTLE] for r in rows]; every = {x for n in names for x in n}; mine = set(token(own)); out = []
    for part in [p for p in CUT.split(re.sub(r'\bblack (and|&) white\b', 'grayscale', re.sub(r'\bgo to\b', 'goto', want, flags=re.I), flags=re.I)) if p and p.strip()] or [want]:
        t = token(part); q = list(dict.fromkeys([*words(part), *(a + b for a, b in zip(t, t[1:]) if len(a) > 1 and a + b in every), *(x for x in SMALL if x in t)])); has = []  # full screen is fullscreen
        if not q: continue
        for x in q:
            a, b = (re.compile(rf'(?<!\w){x}(?!\w)'), None) if x in SMALL else meant(x); s = stem(x); more = [y for r, ys in SAID if r.match(x) for y in ys]
            if x not in SMALL and s.isascii() and len(s) < 6: a = re.compile(r'(?<!\w)' + re.escape(s) + ENDS)
            has.append((a, re.compile((b.pattern + '|' if b else '') + r'(?<!\w)(' + '|'.join(more) + ')') if more else b, .6 if any(a.search(y) for y in low) else .9))
        n_ = range(len(q)); val = lambda i, s: 1 if has[i][0].search(s) else has[i][2] if has[i][1] and has[i][1].search(s) else 0; tells = {x: [val(i, x) for i in n_] for x in every}
        name = [[max((tells[x][i] for x in n), default=0) for i in n_] for n in names]; path = [[val(i, s) for i in n_] for s in low]; whole = [sum(max(tells[x]) for x in n) / len(n) if n else 0 for n in names]  # how much of its own name was said
        worth = [math.log(1 + len(rows) / (1 + sum(v[i] > 0 for v in path))) * (0 if x in mine else .35 if x in WEAK else .5 if x in SMALL else 1) for i, x in enumerate(q)]; hit = [[max(a, .5 * b) for a, b in zip(*x)] for x in zip(name, path)]; left = [1.0] * len(q); took = []; first = 0
        while len(took) < most:
            v, j = max(((sum(w * l * h for w, l, h in zip(worth, left, hit[j])) + .8 * sum(worth) * ('new' in q and names[j] == ['new'] and not took) + 1.6 * whole[j] * max([l for l, a in zip(left, name[j]) if a] or [0]) - .2 * depth(rows[j]), -j) for j in range(len(rows)) if any(path[j]) and -j not in took), default=(0, 0))
            if v <= 0 or v < .2 * (first := first or v): break
            took.append(j); left = [l * (1 - .5 * h) for l, h in zip(left, hit[-j])]  # what is served already counts for less: the next one is for the rest
        out.append([rows[-j] for j in took])
    return list({way(o[k]): o[k] for k in range(most) for o in out if len(o) > k}.values())[:most]
