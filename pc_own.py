"""The own words of a program (Word, Excel, Access, Photoshop and many others can be driven by them, see Dispatch in pc py): which there are, what they take, and their constants by name, read from the library that every such program brings along. And three things put right that cost everybody time.

  constants(program, names)   {name: value} of those that stand in NAMES: acTextBox, xlUp, wdStory, dbText
  calls(program, want)        ['Application.CreateControl(FormName, ControlType, Section, ..)']: what fits WANT, the best first
  mend()                      Visible = True is taken by a program that is open already; a property with an argument works without being a call"""
import json, pathlib, re, sys, time
WIN = sys.platform == 'win32'; KEPT = pathlib.Path.home() / '.pc' / 'own'; READ = {}
WITH = {'access.application': ['DAO.DBEngine.120', 'DAO.DBEngine.160']}  # what belongs to it as well
def library(program):  # {'const': {name: value}, 'calls': [[class, name, [arguments]]]}, kept from then on
    k = re.sub(r'\W+', '-', program.lower())
    if k in READ: return READ[k]
    f = KEPT / f'{k}.json'
    try: READ[k] = json.loads(f.read_text('utf-8')); return READ[k]
    except (OSError, ValueError): pass
    out = {'const': {}, 'calls': []}
    if WIN:
        for name in [program, *WITH.get(program.lower(), [])]:
            if t := lib_of(name): read(t, out)
        if out['calls'] or out['const']:
            try: KEPT.mkdir(parents=True, exist_ok=True); f.write_text(json.dumps(out, separators=(',', ':')), 'utf-8')
            except OSError: pass
    READ[k] = out; return out
def lib_of(name):  # its library: registered, or in its own file, or in one that lies beside it
    import pythoncom as P, winreg as R; key = lambda k: R.QueryValue(R.HKEY_CLASSES_ROOT, k); file = ''
    try: c = key(name + r'\CLSID')
    except OSError: return None
    for root in (R'CLSID', R'WOW6432Node\CLSID'):
        try:
            lib = key(rf'{root}\{c}\TypeLib'); top = R.OpenKey(R.HKEY_CLASSES_ROOT, rf'TypeLib\{lib}'); v = max((R.EnumKey(top, i) for i in range(R.QueryInfoKey(top)[0])), key=lambda x: [int(y, 16) for y in x.split('.')]); return P.LoadRegTypeLib(lib, *[int(y, 16) for y in v.split('.')], 0)
        except (OSError, ValueError, P.com_error): pass
        for s in ('LocalServer32', 'InprocServer32'):
            try: file = file or re.match(r'\s*"?(.+?\.(?:exe|dll|ocx))', key(rf'{root}\{c}\{s}'), re.I)[1]
            except (OSError, TypeError): pass
    if not file: return None
    f = pathlib.Path(file); want = name.split('.')[0].lower(); near = [f] if f.exists() else []
    try: near += [p for p in f.parent.iterdir() if p.suffix.lower() in ('.olb', '.tlb')][:30]
    except OSError: pass
    for p in near:
        try: t = P.LoadTypeLib(str(p))
        except P.com_error: continue
        if p == f and p.suffix.lower() == '.dll' or t.GetDocumentation(-1)[0].lower() == want: return t
    return None
def read(t, out):
    import pythoncom as P; seen = set()
    for i in range(t.GetTypeInfoCount()):
        try:
            info = t.GetTypeInfo(i); a = info.GetTypeAttr(); kind = a.typekind; name = t.GetDocumentation(i)[0]
            if kind in (P.TKIND_ENUM, P.TKIND_MODULE):
                for j in range(a.cVars):
                    v = info.GetVarDesc(j)
                    if v.varkind == P.VAR_CONST and isinstance(v.value, (int, float, str)): out['const'][info.GetNames(v.memid)[0]] = v.value
            elif kind in (P.TKIND_DISPATCH, P.TKIND_INTERFACE) and not name.endswith('Events'):
                for j in range(a.cFuncs):
                    d = info.GetFuncDesc(j)
                    if d.wFuncFlags & 0x41: continue  # not meant for people
                    n = info.GetNames(d.memid); key = name.lstrip('_'), n[0]
                    if n[0].startswith('_') or key in seen or n[0] in ('QueryInterface', 'AddRef', 'Release', 'GetTypeInfoCount', 'GetTypeInfo', 'GetIDsOfNames', 'Invoke', 'Application', 'Creator', 'Parent'): continue
                    seen.add(key); out['calls'].append([key[0], n[0], list(n[1:])])
        except P.com_error: continue
def constants(program, names):
    c = library(program)['const']; return {n: c[n] for n in names if n in c}
def calls(program, want, most=12):
    import pc_inside as I; rows = library(program)['calls']; many = {}; got = []
    for c, *_ in rows: many[c] = many.get(c, 0) + 1
    def worth(r, stem):  # does it make or change what is meant, in one of the main things of the program?
        c, n, x = r; low = n.lower(); parts = re.findall(r'[A-Z][a-z]+|[A-Z]+(?![a-z])|[a-z]+', n)
        if not any(p.lower().startswith(stem) for p in parts): return 0
        return 3 + 4 * bool(re.match(r'create|add|new|insert', low)) + 2 * bool(re.match(r'open|save|run|export|import|append|set|convert|merge', low)) + 2 * (c in ('Application', 'DoCmd')) + 1.5 * bool(x) - .8 * (len(parts) - 2) - 3 * bool(re.search(r'\d$|Events|^I[A-Z]', c)) - 2 * bool(re.match(r'before|after|on[A-Z]', n)) + min(many[c], 80) / 80
    for w in I.words(want)[:9]:
        stem = w[:max(4, int(len(w) * .65))] if len(w) > 4 else w; best = sorted(((worth(r, stem), -i) for i, r in enumerate(rows)), reverse=True)[:4]; got += [rows[-i] for v, i in best if v > 4]
    first = [r for r in rows if r[0] == 'Application' and re.match(r'(New|Open|Current)[A-Z]\w*(Database|Db|Document|Workbook|Presentation|File)$|CurrentDb$', r[1])][:4]; seen = set()
    return [f'{a}.{b}' + (f'({", ".join(x)})' if x else '') for a, b, x in first + got if not ((a, b) in seen or seen.add((a, b)))][:most + 4]
class Names:  # constants.xlUp, whichever program it belongs to
    def __init__(s, programs): s._of = programs
    def __getattr__(s, n):
        for p in s._of:
            if n in (c := library(p)['const']): return c[n]
        raise AttributeError(f'no constant is called {n} in ' + ', '.join(s._of))
def even(x):  # a date goes over as it stands: without this pywin32 moves it by the hours between here and Greenwich, and the 14th becomes the 13th
    import datetime as T
    if isinstance(x, T.datetime): return x if x.tzinfo else x.replace(tzinfo=T.timezone.utc)
    if isinstance(x, T.date): return T.datetime(x.year, x.month, x.day, tzinfo=T.timezone.utc)
    if isinstance(x, (tuple, list)): return type(x)(even(y) for y in x) if any(isinstance(y, (T.date, tuple, list)) for y in x) else x
    return x
BUSY = {-2147417846, -2147418111}  # it is at work and has not taken the call: a show that is just beginning, a window for colours that is open
def patient(f, *a, **k):  # says it again until the program has time for it. Nothing is done twice: a call that was refused has done nothing
    import pywintypes as W, time; end = time.time() + 15
    while True:
        try: return f(*a, **k)
        except W.com_error as e:
            if e.hresult not in BUSY or time.time() > end: raise
            time.sleep(.06)
def mend():
    from win32com.client import dynamic as D
    if getattr(D.CDispatch, 'mended', 0): return
    import pywintypes as W, types; plain = D.CDispatch.__getattr__, D.CDispatch.__setattr__, D.CDispatch.__call__; get, put, call = (lambda *a, f_=f, **k: patient(f_, *a, **k) for f in plain)
    def look(s, n):
        r = get(s, n)
        if not isinstance(r, types.MethodType) or n.startswith('_'): return r
        def do(*a, **k):
            a = tuple(map(even, a)); k = {x: even(y) for x, y in k.items()}
            try: return patient(r, *a, **k)
            except W.com_error as e:
                if e.hresult != -2147352573 or not a or k: raise
                return s._get_good_object_(s._oleobj_.Invoke(s._oleobj_.GetIDsOfNames(0, n), 0, 2, True, *a), n)  # a property that takes an argument, and no call: Form.Section(1)
        return do
    def assign(s, n, v):
        if n.startswith('_'): return put(s, n, v)
        try: put(s, n, even(v))
        except W.com_error:
            if n not in ('Visible', 'UserControl') or not v or not get(s, n): raise  # it is to be seen already
    D.CDispatch.__getattr__ = look; D.CDispatch.__setattr__ = assign; D.CDispatch.__call__ = lambda s, *a: call(s, *map(even, a)); D.CDispatch.mended = 1
def from_window(h):  # the program whose window this is, as it speaks of itself. Several may be running, and one of them may be hidden: the one that is to be seen is meant
    import ctypes as C, pythoncom as P; from ctypes import wintypes as T
    U, A = C.WinDLL('user32'), C.WinDLL('oleacc'); I = P.IID_IDispatch; iid = (C.c_byte * 16).from_buffer_copy(bytes(memoryview(I))); hs = [h]; F = C.WINFUNCTYPE(T.BOOL, T.HWND, T.LPARAM); U.EnumChildWindows.argtypes = [T.HWND, F, T.LPARAM]; A.AccessibleObjectFromWindow.argtypes = [T.HWND, T.DWORD, C.c_void_p, C.c_void_p]
    U.EnumChildWindows(h, F(lambda c, _: (hs.append(c), len(hs) < 90)[1]), 0); b = C.create_unicode_buffer(64)
    first = lambda c: (U.GetClassNameW(c, b, 64), b.value not in ('OMain', 'EXCEL7', '_WwG', 'mdiClass', 'paneClassDC', 'rctrl_renwnd32'))[1]
    for c in sorted(hs, key=first):
        p = C.c_void_p()
        if A.AccessibleObjectFromWindow(c, 0xFFFFFFF0, iid, C.byref(p)) != 0 or not p.value: continue
        try: from win32com.client import Dispatch; o = Dispatch(P.ObjectFromAddress(p.value, I)); return getattr(o, 'Application', o)
        except (P.com_error, AttributeError): continue
    return None
