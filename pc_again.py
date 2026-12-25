"""A job that went well, to be done again with other content: whatever was written into it, names, texts, rows, places of files, is taken out and given a name. Who does it again sends only what changes.

  blanks(parts)          parts: [['py' or 'do', text]]. ({name: how it was written}, the parts with the names in place of what was written)
  filled(names, parts, new)   the parts again, with NEW (lines of name = value) in place of what was there"""
import ast, io, keyword, re, tokenize
DOES = re.compile(r'\b(Add\w*|Create\w*|Insert\w*|Execute\w*|Open\w*|New\w*|Save\w*|Set\w*|Append|Update|Delete|Rename|Run\w*|Close\w*|Quit|Copy\w*|Paste\w*|Apply\w*|Merge\w*|Import\w*|Export\w*|Transfer\w*|click|double|right|type|key|table|drag|draw|place|write|write_text|write_bytes)\s*\(')
STAYS = {'Dispatch', 'DispatchEx', 'GetActiveObject', 'EnsureDispatch', 'getattr', 'setattr', 'hasattr', 'strftime', 'strptime', '__import__', 'print', 'show', 'look', 'key', 'wait', 'press_key', 'there', 'see', 'text', 'wait_for', 'wait_for_element', 'js', 'dispatch_key'}
LOOKS = {'print', 'show', 'look', 'tour', 'see', 'names', 'words', 'wait', 'sleep', 'len', 'str', 'repr', 'text', 'page_info', 'capture_screenshot', 'list_tabs', 'current_tab', 'there'}
CODE = ('py', 'web')  # programs: for what is on the screen, and for the browser
def does_something(code):  # looking, counting and printing need not be done again
    if DOES.search(code): return True
    try:
        who = lambda f: f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else ''
        if any(isinstance(n, ast.Expr) and isinstance(n.value, ast.Call) and who(n.value.func) not in LOOKS for n in ast.walk(ast.parse(code))): return True  # a call whose answer nobody takes is there for what it does
        return any(isinstance(n, (ast.Assign, ast.AugAssign)) and any(isinstance(t, (ast.Attribute, ast.Subscript)) for t in (n.targets if isinstance(n, ast.Assign) else [n.target])) for n in ast.walk(ast.parse(code)))
    except SyntaxError: return True
def needed(parts):  # what only looked is left out, unless something later goes on with a name from it
    keep, used = [], set()
    for k, t in reversed(parts):
        if k == 'do' and '<<' not in t:  # looking is needed once, at the end
            ls = t.split('\n'); word = lambda l: l.split(' ', 1)[0].lstrip('?'); t = '\n'.join(l for i, l in enumerate(ls) if word(l) not in ('see', 'text', 'shot', 'look', 'tour') or word(l) == 'look' and not keep and i == len(ls) - 1)
            if not t.strip(): continue
        if k in CODE:
            try: tree = ast.parse(t)
            except SyntaxError: keep.append([k, t]); continue
            gives = {x.id for x in ast.walk(tree) if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Store)} | {x.name for x in ast.walk(tree) if isinstance(x, (ast.FunctionDef, ast.ClassDef))} | {(y.asname or y.name).split('.')[0] for x in ast.walk(tree) if isinstance(x, (ast.Import, ast.ImportFrom)) for y in x.names}
            if not does_something(t) and not gives & used: continue
            used |= {x.id for x in ast.walk(tree) if isinstance(x, ast.Name)}
        keep.append([k, t])
    return keep[::-1]
def plain_value(n):  # written out in full: numbers, texts, dates, and lists of them
    if isinstance(n, ast.Constant): return True
    if isinstance(n, ast.UnaryOp): return isinstance(n.operand, ast.Constant)
    if isinstance(n, (ast.List, ast.Tuple, ast.Set)): return all(map(plain_value, n.elts))
    if isinstance(n, ast.Dict): return all(k is not None and plain_value(k) for k in n.keys) and all(map(plain_value, n.values))
    if isinstance(n, ast.Call): f = n.func; return (isinstance(f, ast.Name) and f.id not in STAYS and f.id not in ('open', 'click', 'type', 'table', 'drag') or isinstance(f, ast.Attribute) and f.attr in ('date', 'datetime', 'timedelta')) and bool(n.args) and all(map(plain_value, n.args)) and all(plain_value(k.value) for k in n.keywords)  # date(2026, 11, 4), or a small function of its own: d("2026-11-04")
    if isinstance(n, ast.Name): return n.id in ('None', 'True', 'False')
    return False
def in_code(code, names, given, taken=()):  # takes them out of one program
    tree = ast.parse(code); rows = [l.encode() for l in code.split('\n')]; found = []
    def named(v, wish):
        s = ast.unparse(v)
        if s in given and KEPT_OUT not in s: return given[s]  # two passwords are two blanks
        said = str(v.value) if isinstance(v, ast.Constant) else ''; m = re.match(r'\s*(create table|select|insert into|update|alter table|delete from)\s+(?:.*?\bfrom\s+)?\[?(\w+)', said, re.I | re.S); word = m and m[1].split()[0].lower() + '_' + m[2] or re.search(r'[A-Za-z]', said) and '_'.join(re.findall(r'\w+', said)[:3])[:24]  # called by what it is
        base = re.sub(r'\W+', '_', wish or word and not re.match(r'\d', word) and not re.search(r'^[A-Za-z]:[\\/]', said) and word or ('rows' if isinstance(v, (ast.List, ast.Tuple, ast.Dict, ast.Set)) else 'path' if isinstance(v, ast.Constant) and re.search(r'^[A-Za-z]:[\\/]|[\\/]\w+\.\w{2,5}$', str(v.value)) else 'sql' if isinstance(v, ast.Constant) and re.match(r'(create|select|insert|update|alter)\s', str(v.value), re.I) else 'text')).strip('_').lower() or 'text'; n = base; i = 2
        while n in names or n in taken or keyword.iskeyword(n): n = f'{base}{i}'; i += 1
        names[n] = s; given[s] = n; return n
    taken = set(taken) | set(words_of(code))
    def walk(n, wish=''):
        if isinstance(n, ast.JoinedStr): return  # a text that is put together: its pieces belong to the program
        big = isinstance(n, (ast.List, ast.Tuple, ast.Dict)) and not isinstance(getattr(n, 'ctx', None), ast.Store) and len(n.elts if not isinstance(n, ast.Dict) else n.keys) > 1 and plain_value(n) and any(isinstance(x, ast.Constant) and isinstance(x.value, str) and len(x.value) > 1 for x in ast.walk(n))
        text = isinstance(n, ast.Constant) and isinstance(n.value, str) and (KEPT_OUT in n.value or len(n.value.strip()) > 1 and re.search(r'\w', n.value))
        if big or text: found.append((n.lineno, n.col_offset, n.end_lineno, n.end_col_offset, n, wish)); return
        if isinstance(n, ast.Call):
            f = n.func; who = f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else ''; walk(f)
            before = next((str(x.value) for x in n.args if isinstance(x, ast.Constant) and isinstance(x.value, str) and re.match(r'\w{2,24}$', x.value)), '')
            for i, x in enumerate(n.args):
                if before and isinstance(x, (ast.List, ast.Tuple, ast.Dict)): walk(x, 'rows_' + before); continue  # the rows that go with that name
                if who in STAYS or who == 'click' and i == 0 or who in ('type', 'table', 'drag', 'open', 'fill', 'fill_input', 'upload_file') and i == 0 and len(n.args) > 1: continue
                walk(x, 'page' if who in ('new_tab', 'goto_url') else slug(n.args[0].value) if i and who in ('fill', 'fill_input') and isinstance(n.args[0], ast.Constant) and isinstance(n.args[0].value, str) else '')  # called like the field it goes into
            for k in n.keywords: walk(k.value, k.arg or '')
            return
        if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name): walk(n.value, n.targets[0].id + '_'); return
        if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Attribute): walk(n.targets[0]); walk(n.value, n.targets[0].attr); return
        if isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant): return
        for c in ast.iter_child_nodes(n): walk(c)
    for n in tree.body: walk(n)
    found = [(*x[:4], named(x[4], x[5])) for x in sorted(found, key=lambda x: (x[0], x[1]))]
    for a, b, c, d, name in reversed(found):  # from the end, so that the places before it stay where they are
        first, last = rows[a - 1][:b], rows[c - 1][d:]; rows[a - 1:c] = [first + (b' ' if first[-1:].isalnum() else b'') + name.encode() + last]
    return '\n'.join(r.decode() for r in rows)
KEPT_OUT = '***'  # what goes into a field for a password is never kept: whoever does the job again gives it anew
SECRET = re.compile(r'pass ?(word|code|phrase|wor|wd)|\bpwd?\b|\bpin\b|secret|token|api.?key|kennwort|mot de passe|contrase|senha|wachtwoord|passord|l\u00f6senord|adgangskode|salasana|has\u0142o|heslo|jelsz|parola|\u0444\u0440\u0430\u0437\u0430|\u043f\u0430\u0440\u043e\u043b|\u30d1\u30b9\u30ef\u30fc\u30c9|\u6697\u8a3c|\ube44\ubc00\ubc88\ud638|\uc554\ud638|\u5bc6\u7801|\u5bc6\u78bc|\u53e3\u4ee4', re.I)
WORDS_ = {'password', 'passwort', 'passwd', 'passphrase', 'passcode', 'pwd', 'pw', 'pin', 'kennwort', 'secret', 'token', 'apikey', 'contrasena', 'senha'}
def secret_name(n): w = [x.lower() for x in re.findall(r'[A-Z]?[a-z]+|[A-Z]+(?![a-z])', n)]; return bool(WORDS_ & set(w)) or any(a + b == 'apikey' for a, b in zip(w, w[1:])) or not n.isascii() and SECRET.search(n) is not None  # WritePassword, api_key, but not passenger
def secrets_in(code):  # where in a program they stand: [(line, column, line, column)] of the texts
    out = []; text = lambda n: isinstance(n, ast.Constant) and isinstance(n.value, str) and n.value; called = lambda t: t.id if isinstance(t, ast.Name) else t.attr if isinstance(t, ast.Attribute) else t.slice.value if isinstance(t, ast.Subscript) and isinstance(t.slice, ast.Constant) and isinstance(t.slice.value, str) else ''
    def hit(name, v): name and secret_name(str(name)) and text(v) and out.append((v.lineno, v.col_offset, v.end_lineno, v.end_col_offset))
    for n in ast.walk(ast.parse(code)):
        if isinstance(n, ast.Assign):
            for t in n.targets:
                hit(called(t), n.value)
                if isinstance(t, (ast.Tuple, ast.List)) and isinstance(n.value, (ast.Tuple, ast.List)): [hit(called(x), y) for x, y in zip(t.elts, n.value.elts)]
        elif isinstance(n, ast.AnnAssign) and n.value: hit(called(n.target), n.value)
        elif isinstance(n, ast.keyword): hit(n.arg, n.value)
        elif isinstance(n, ast.Dict): [hit(k.value, v) for k, v in zip(n.keys, n.values) if text(k)]
        elif isinstance(n, ast.Call) and len(n.args) > 1 and text(n.args[-1]) and SECRET.search(n.args[-1].value) and called(n.func) in ('type', 'fill', 'send_keys', 'fill_input'): hit('password', n.args[-2] if called(n.func) == 'type' else n.args[-1]); called(n.func) == 'type' or out.pop()
        elif isinstance(n, ast.Call) and len(n.args) > 1 and called(n.func) in ('fill', 'fill_input') and text(n.args[0]) and SECRET.search(n.args[0].value): hit('password', n.args[1])
    return sorted(set(out))
def pieces(l): return [(m[0], m.start(), m.end()) for m in re.finditer(r'"(?:[^"]|"")*"|\S+', l)]
def plainly(s): return s[1:-1].replace('""', '"') if len(s) > 1 and s[0] == s[-1] == '"' else s
def quoted(s): return '"' + s.replace('"', '""') + '"'
def slug(s): s = re.sub(r'\W+', '_', s.lower()).strip('_')[:28].strip('_'); return s if re.match(r'[^\W\d]\w*$', s) and not keyword.iskeyword(s) else ''
def as_text(x):  # '' for rows, and for what has to be worked out first
    try: v = ast.literal_eval(x)
    except (ValueError, SyntaxError): return ''
    return v if isinstance(v, str) else ''
def in_steps(text, names, given, taken=()):  # and out of steps: what was typed, each called like the field it went into, which files were opened, and where these words stand once more
    out = []; block = ''; lines = text.split('\n'); i = 0; into = ''; path = lambda v: re.search(r'^[A-Za-z]:[\\/]|^~?/\w', v)
    def blank(value, base):
        s = repr(value)
        if s in given and value != KEPT_OUT and (not base or re.sub(r'\d+$', '', given[s]) == base): return given[s]  # another field is another blank, though the same stood in it
        n = base = base or (('file' if re.search(r'\.\w{1,6}$', value) else 'folder') if path(value) else 'text'); k = 2
        while n in names or n in taken: n = f'{base}{k}'; k += 1
        names[n] = s; given[s] = n; return n
    entry = False
    while i < len(lines):
        l = lines[i]; i += 1; p = pieces(l)
        if p and p[0][0] == '?': p = p[1:]
        if l.strip() == '# entry': entry = True; out.append(l); continue  # what follows was chosen in a list or a tree
        if m := re.fullmatch(r'\s*\[([^\]]+)\]\s*', l): block = '' if m[1].strip().lower() in ('end', '') else m[1].strip().lower(); out.append(l); continue
        v = p[0][0].lstrip('?').lower() if p else ''; k = 1 if block and not (len(p) > 2 and plainly(p[1][0]).lower() == block) else 2  # below [word] a line may say word all the same
        if v == 'type' and len(p) > k:
            s, a, b = p[k]; field = plainly(p[k + 1][0]) if len(p) > k + 1 else ''
            if re.fullmatch(r'<<\w+', s) and (j := next((j for j in range(i, len(lines)) if lines[j].strip() == s[2:]), None)): out += [l, '{' + blank('\n'.join(lines[i:j]), slug(field)) + '}', lines[j]]; i = j + 1; continue
            if not field and path(plainly(s)): field = plainly(p[1][0]) if k == 2 and ' ' in plainly(p[1][0]) else into  # the window that asks for it, or what was pressed last
            l = l[:a] + '{' + blank(plainly(s), slug(field)) + '}' + l[b:]
        elif v == 'save' and len(p) > k and path(plainly(p[k][0])): s, a, b = p[k]; l = l[:a] + '{' + blank(plainly(s), 'save_as') + '}' + l[b:]
        elif v == 'table':
            ns = [(a, b, blank(plainly(s), 'row')) for s, a, b in p[k:] if s[:1] == '"' or '|' in s]
            for a, b, n in reversed(ns): l = l[:a] + '{' + n + '}' + l[b:]
        elif v == 'open':
            for s, a, b in reversed(p[1:]): l = l[:a] + '{' + blank(plainly(s), 'open_file' if re.search(r'\.\w{1,6}$', plainly(s)) else 'open_folder') + '}' + l[b:] if path(plainly(s)) else l
        elif entry and v in ('click', 'double', 'right') and len(p) > k: s, a, b = p[k]; l = l[:a] + '{' + blank(plainly(s), 'entry') + '}' + l[b:]
        def same(w):  # does that word stand for something that has a blank: the text itself, or the name of its file?
            return len(w) > 2 and (next((n for n, x in names.items() if as_text(x) == w), '') or next((f'{n}.{how}' for n, x in names.items() if (f := as_text(x)) and path(f) for how in ('name', 'stem') if part(f, how) == w), ''))
        q = pieces(l); q = q[1:] if q and q[0][0] == '?' else q
        for s, a, b in reversed(q[k - 1:] if v in ('wait', 'click', 'double', 'right', 'look', 'close', 'drag', 'mark') else q[1:2] if v in ('key', 'type', 'table', 'scroll', 'place', 'hover') and not block else []):
            if not re.fullmatch(r'\{[\w.]+\}', s) and (n := same(plainly(s))): l = l[:a] + '{' + n + '}' + l[b:]
        if v in ('wait', 'click', 'double') and len(p) > k and plainly(p[k][0]).lower() not in ('still', 'idle') and plainly(p[1][0]).lower() != 'file': into = '' if path(plainly(p[k][0])) or re.search(r'\.\w{1,6}$|^\W*$', plainly(p[k][0])) else plainly(p[k][0])
        entry = False; out.append(l)
    return '\n'.join(out)
def rests(n): f = n.func if isinstance(n, ast.Call) else None; return isinstance(f, ast.Attribute) and f.attr == 'sleep' or isinstance(f, ast.Name) and f.id in ('sleep', 'wait')
def put(code, places):  # [(a piece of the program, what stands in its place)]
    rows = [l.encode() for l in code.split('\n')]
    for n, new in sorted(places, key=lambda x: (-x[0].lineno, -x[0].col_offset)):
        if n.lineno == n.end_lineno: i = n.lineno - 1; rows[i] = rows[i][:n.col_offset] + new.encode() + rows[i][n.end_col_offset:]
    return '\n'.join(r.decode() for r in rows)
def not_in_vain(code, slept):  # a loop that asked again and again and never got its answer: once is enough the next time. SLEPT: {line: how often it slept there}
    try: tree = ast.parse(code)
    except SyntaxError: return code
    out = []
    for n in ast.walk(tree):
        if isinstance(n, ast.For) and isinstance(n.iter, ast.Call) and getattr(n.iter.func, 'id', '') == 'range' and len(n.iter.args) == 1 and isinstance(n.iter.args[0], ast.Constant) and isinstance(n.iter.args[0].value, int) and any(isinstance(x, ast.Break) for x in ast.walk(n)):
            if any(rests(x) and slept.get(x.lineno, 0) >= n.iter.args[0].value > 1 for x in ast.walk(n)): out.append((n.iter.args[0], '1'))
    return put(code, out)
def brisk(code):  # what somebody has waited who had to think: only until the page is quiet. In a loop something is waited for that has its own time
    try: tree = ast.parse(code)
    except SyntaxError: return code
    inner = {id(x) for n in ast.walk(tree) if isinstance(n, (ast.For, ast.While, ast.FunctionDef, ast.Lambda, ast.ListComp, ast.GeneratorExp)) for x in ast.walk(n) if x is not n}
    return put(code, [(n.func, 'quiet') for n in ast.walk(tree) if isinstance(n, ast.Call) and rests(n) and id(n) not in inner and len(n.args) == 1])
def deeds(parts, most=6):  # what a job does, told by what is pressed in it, for one that nobody has given a name: "Edit > Rotate clockwise > Save as copy"
    out = []
    for k, t in parts:
        if k == 'do':
            entry = False
            for l in t.split('\n'):
                p = pieces(l.strip()); v = p[0][0].lstrip('?').lower() if p else ''
                if l.strip() == '# entry': entry = True; continue
                if v in ('click', 'double') and not entry and len(p) > 1: out.append(plainly(p[-1][0] if len(p) < 4 else p[2][0]))
                entry = False
        else: out += [a or b for _, a, b in re.findall(r"""\b(click|fill)\(\s*r?(?:"([^"\n]+)"|'([^'\n]+)')""", t)]
    out = [x for x in dict.fromkeys(re.sub(r'[\s:.\u2026]+$', '', x.split('#')[0]) for x in out) if len(x) > 1 and not re.search(r'[\\/]|\.\w{2,4}$|^[\d\s,.+#-]+$', x)]
    return ' > '.join(x[:32] for x in out[:most]) if len(out) > 1 else ''
def part(f, how): f = re.split(r'[\\/]', f.rstrip('\\/'))[-1]; return f if how == 'name' else re.sub(r'(?<=.)\.\w{1,6}$', '', f)
def without_secrets(kind, text):  # before a job is kept
    if kind != 'do':
        text = re.sub(r"""(?i)\b((?:pwd|password)\s*=\s*)(?![rbuf]?["'])[^;"'\s]+(?=[;"'])""", lambda m: m[1] + KEPT_OUT, text)  # inside a line for a database
        try: places = secrets_in(text)
        except (SyntaxError, ValueError): return re.sub(r"""(?i)(\b\w*(?:pass(?:word|wort|wd|phrase|code)|pwd|kennwort|secret|token)\d*\s*[=:]\s*r?)(["'])(?:(?!\2).)+\2""", lambda m: m[1] + m[2] + KEPT_OUT + m[2], text)
        rows = [l.encode() for l in text.split('\n')]
        for a, b, c, d in reversed(places): first, last = rows[a - 1][:b], rows[c - 1][d:]; rows[a - 1:c] = [first + repr(KEPT_OUT).encode() + last]
        return '\n'.join(r.decode() for r in rows)
    out = []; block = ''
    for l in text.split('\n'):
        p = pieces(l)
        if m := re.fullmatch(r'\s*\[([^\]]+)\]\s*', l): block = '' if m[1].strip().lower() in ('end', '') else m[1].strip().lower()
        if p and p[0][0] == '?': p = p[1:]
        k = 1 if block and not (len(p) > 3 and plainly(p[1][0]).lower() == block) else 2
        if p and p[0][0].lstrip('?').lower() == 'type' and len(p) > k + 1 and SECRET.search(plainly(p[k + 1][0])): l = l[:p[k][1]] + quoted(KEPT_OUT) + l[p[k][2]:]
        out.append(l)
    return '\n'.join(out)
def words_of(code):  # every name in it that means something to Python. What stands in a text is none: "sun" may well be the blank called sun
    try: tree = ast.parse(code)
    except SyntaxError: return re.findall(r'[^\W\d]\w*', code)
    return {w for n in ast.walk(tree) for f in ('id', 'attr', 'arg', 'name', 'asname', 'module') if isinstance(v := getattr(n, f, None), str) for w in v.split('.')} | {x for n in ast.walk(tree) if isinstance(n, (ast.Global, ast.Nonlocal)) for x in n.names} | set(keyword.kwlist)
def blanks(parts):
    names, given, out = {}, {}, []; taken = {x for k, t in parts if k in CODE for x in words_of(t)}  # no name that means something in any of its programs
    for k, t in needed(parts):
        if k in CODE:
            try: out.append([k, in_code(t, names, given, taken)])
            except (SyntaxError, ValueError): return {}, parts
        else: out.append([k, in_steps(t, names, given, taken)])
    order = sorted(names, key=lambda n: min((m.start() + 10 ** 6 * i for i, (k, t) in enumerate(out) if (m := re.search((r'\{' if k == 'do' else r'\b') + n + r'\b', t))), default=0)); return {n: names[n] for n in order}, out
def as_written(new):  # 'C:\Users\me' as everybody writes it: for Python that is no text at all, or another one (\n, \t). A place on the disk is taken as it stands
    rows = [f'{m[1]}{m[3]!r}' if (m := re.fullmatch(r"""(\s*\w+\s*=\s*)(['"])([A-Za-z]:\\(?!\\)[^'"]*)\2\s*""", l)) else l for l in new.split('\n')]
    def bare(l):  # name = lamp shop: text without quotes is text all the same
        m = re.fullmatch(r'\s*(\w+)\s*=\s*([^\s\'"\[{(].*?)\s*', l)
        if not m: return l
        try: ast.parse(m[2], mode='eval'); return l
        except SyntaxError: return f'{m[1]} = {m[2]!r}'
    rows = [bare(l) for l in rows]; new = '\n'.join(rows)
    try: found = [t for t in tokenize.generate_tokens(io.StringIO(new).readline) if t.type == tokenize.STRING and re.match(r"""(['"])[A-Za-z]:\\(?!\\)""", t.string) and t.start[0] == t.end[0]]
    except (tokenize.TokenError, IndentationError, SyntaxError): return new
    for t in reversed(found): i = t.start[0] - 1; rows[i] = rows[i][:t.start[1]] + repr(t.string[1:-1]) + rows[i][t.end[1]:]
    return '\n'.join(rows)
def in_place(t, use, now):  # what fills the blanks, where they stand in a program as names. What stands inside a text is none: a blank called s is not the s of "%s"
    try: q = [x for x in tokenize.generate_tokens(io.StringIO(t).readline)]
    except (tokenize.TokenError, SyntaxError): return re.sub(r'(?<![\w.])(' + '|'.join(sorted(map(re.escape, use), key=len, reverse=True)) + r')(?!\w)', lambda m: now[m[1]], t)
    at = [0]; [at.append(at[-1] + len(l)) for l in t.splitlines(True)]
    for i, x in reversed(list(enumerate(q))):
        if x.type == tokenize.NAME and x.string in use and not (i and q[i - 1].string == '.'): a = at[x.start[0] - 1] + x.start[1]; t = t[:a] + now[x.string] + t[a + len(x.string):]
    return t
def filled(names, parts, new):
    given = {}; change = {}; new = as_written(new)
    if new.strip():
        for n in ast.parse(new).body:
            if not isinstance(n, ast.Assign) or len(n.targets) != 1 or not isinstance(n.targets[0], ast.Name): raise ValueError(f'line {n.lineno}: only lines like name = value')
            if n.targets[0].id == 'change' and 'change' not in names: change = ast.literal_eval(n.value); continue  # {'old': 'new'}: a word that stands in it as it is
            if n.targets[0].id not in names: raise ValueError(f'there is no "{n.targets[0].id}" in it. It has: ' + ', '.join(names))
            given[n.targets[0].id] = ast.unparse(n.value)
            words = {x.id for x in ast.walk(n.value) if isinstance(x, ast.Name)}  # sun = idea: a word that the job does not know is meant as text
            if words and not any(re.search(rf'\b{w}\s*=(?!=)|\b(?:def|as|for|import)\b[^\n]*\b{w}\b', t) for w in words for k, t in parts if k in CODE): given[n.targets[0].id] = repr(ast.get_source_segment(new, n.value))
    if change and (not isinstance(change, dict) or not all(isinstance(x, str) for q in change.items() for x in q)): raise ValueError("change has to look like {'old': 'new'}")
    edge = lambda x: (r'(?<!\w)' if x[:1].isascii() else '') + re.escape(x) + (r'(?!\w)' if x[-1:].isascii() else '')  # Chinese has no gaps between words
    rx = re.compile('|'.join(edge(x) for x in sorted(change, key=len, reverse=True))) if change else None
    if change:
        if '' in change: raise ValueError("'' does not stand in it, as a word of its own")
        bare = [re.sub(r'\{\w+(\.\w+)?\}', ' ', t) if k == 'do' else t for k, t in parts]; used = set()
        def deep(v):  # the same word in what fills a blank: whoever says "this instead of that" means it wherever it stands
            if isinstance(v, str): used.update(rx.findall(v)); return rx.sub(lambda m: change[m[0]], v)
            if type(v) in (int, float) and str(v) in change:
                used.add(str(v)); s = change[str(v)]
                try: return type(v)(s)
                except ValueError: return s
            return type(v)(deep(x) for x in v) if isinstance(v, (list, tuple)) else {deep(k): deep(x) for k, x in v.items()} if isinstance(v, dict) else v
        for n, v in names.items():
            if KEPT_OUT in v: continue
            if n in given: used.update(rx.findall(v)); continue  # it has been told already what stands there from now on
            try: was = ast.literal_eval(v)
            except (ValueError, SyntaxError): continue
            if (new_ := deep(was)) != was: given[n] = repr(new_)
        lost = [x for x in change if x not in used and not any(re.search(edge(x), re.sub(r'\b(' + '|'.join(names) + r')\b', ' ', t) if k in CODE and x in names else t) for (k, _), t in zip(parts, bare))]
        for x in [x for x in lost if x in names]: given.setdefault(x, repr(change[x])); lost.remove(x)  # one of the blanks, called by its name
        if lost: raise ValueError(f'{", ".join(map(repr, lost))} does not stand in it, as a word of its own')
    if miss := [n for n, v in names.items() if KEPT_OUT in v and n not in given]: raise ValueError(f'{", ".join(miss)}: such a thing is never kept, so it has to be given')
    now = {**names, **given}; out = []
    if change:
        def turned(k, t):
            if k in CODE: return rx.sub(lambda m: m[0] if m[0] in names else change[m[0]], t)
            rows = []
            for l in t.split('\n'):
                for s, a, b in reversed(pieces(l)[1:]):
                    if not re.search(r'\{\w+(\.\w+)?\}', s) and (w := rx.sub(lambda m: change[m[0]], plainly(s))) != plainly(s): l = l[:a] + quoted(w) + l[b:]
                rows.append(l)
            return '\n'.join(rows)
        parts = [[k, turned(k, t)] for k, t in parts]
    for k, t in parts:
        if k in CODE:
            use = [n for n in now if re.search(rf'(?<![\w.]){n}(?!\w)', t)]; dates = 'from datetime import date, datetime, timedelta\n' if any(re.search(r'(?<![\w.])(date|datetime|timedelta)\(', given.get(n, '')) for n in use) else ''
            out.append([k, dates + (in_place(t, use, now) if use else t)])  # each back at its place: there everything that it needs is known already
        else:
            said = lambda n: str(ast.literal_eval(now[n])); lines = []; rows = t.split('\n')
            for i, l in enumerate(rows):
                if (m := re.fullmatch(r'\{(\w+)\}', l)) and m[1] in now:  # alone on its line: a text of several lines
                    v = said(m[1]); lines.append(v); old = rows[i + 1].strip() if i + 1 < len(rows) else ''; end = old
                    while old and any(x.strip() == end for x in v.split('\n')): end += 'X'  # the word that ends it stands in the text itself
                    if end != old: lines[-2] = re.sub(r'<<\w+$', '<<' + end, lines[-2]); rows[i + 1] = end
                    continue
                if (m := re.fullmatch(r'(\??\s?type \S+|\??\s?type "(?:[^"]|"")*") \{(\w+)\}', l)) and m[2] in now and '\n' in said(m[2]):
                    v = said(m[2]); end = 'END'
                    while any(x.strip() == end for x in v.split('\n')): end += 'X'
                    lines += [f'{m[1]} <<{end}', v, end]; continue
                def put(m):
                    if m[1] not in now: return m[0]
                    v = part(said(m[1]), m[2]) if m[2] else said(m[1])
                    if '\n' in v: raise ValueError(f'{m[1]} can only be one line there')
                    return quoted(v)
                lines.append(re.sub(r'\{(\w+)(?:\.(name|stem))?\}', put, l))
            out.append([k, '\n'.join(lines)])
    return out
