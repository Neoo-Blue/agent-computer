"""What has to go quicker than a model can think. Where something moves it writes a small program instead of single orders, and this runs it on every new picture of the screen, until it is
replaced by a better one.

  p = Program(text)          raises Unclear: which line, and what is not allowed in it
  p.step(words)              runs it once. WORDS: what it can see and do, by name (Eyes.words). Names keep their value from one picture to the next
  Eyes(size)                 things of a colour, things that move, with their speed: in the points of the picture that the model has seen

The program is written by a model that has just read a screen full of other people's words. So it can do nothing but look at the picture and press what is offered to it: no import, no
file, no attribute but the few that things and lists have, no loop without an end. No kind of game is known here."""
import ast, collections, copy, itertools, math, os, re, sys, textwrap, time

class Unclear(ValueError): pass
class Missing(Unclear):
    """In this one picture something is not there that the program counts on: no thing of that colour, no number. In the next one it may be there again."""
class Over(Exception):
    """return: that is all for this picture."""
def over(): raise Over
class Halt(Exception):
    """The program says itself that it is over."""

HAS = {'x', 'y', 'w', 'h', 'vx', 'vy', 'n', 'left', 'right', 'top', 'bottom'}                                                     # what a thing tells of itself
DOES = {'append', 'pop', 'extend', 'insert', 'remove', 'sort', 'reverse', 'index', 'count', 'clear', 'copy', 'add', 'discard', 'get', 'items', 'keys', 'values', 'setdefault', 'update', 'union', 'intersection', 'difference', 'issubset', 'join', 'split', 'strip', 'upper', 'lower', 'startswith', 'endswith', 'find', 'isdigit'}   # what lists, tables and texts can do. None makes much of little, but for join (joined)
NODES = (ast.Module, ast.Expr, ast.Assign, ast.AugAssign, ast.If, ast.For, ast.While, ast.Break, ast.Continue, ast.Pass, ast.BoolOp, ast.And, ast.Or, ast.BinOp, ast.Add, ast.Sub, ast.Mult, ast.Div, ast.FloorDiv, ast.Mod, ast.Pow,
         ast.UnaryOp, ast.USub, ast.UAdd, ast.Not, ast.Compare, ast.Eq, ast.NotEq, ast.Lt, ast.LtE, ast.Gt, ast.GtE, ast.Is, ast.IsNot, ast.In, ast.NotIn, ast.Call, ast.keyword, ast.IfExp, ast.Name, ast.Load, ast.Store,
         ast.Constant, ast.Tuple, ast.List, ast.Dict, ast.Set, ast.Subscript, ast.Slice, ast.Attribute, ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp, ast.comprehension, ast.Lambda, ast.arguments, ast.arg, ast.JoinedStr, ast.FormattedValue,
         ast.NamedExpr, ast.Starred, ast.Return, ast.Delete, ast.Del, ast.BitOr, ast.BitAnd, ast.BitXor)
ROUNDS, LARGE, LONG, ROOM = 2000000, 50000, .8, 2**30   # so many rounds all loops of one picture may take together, so much one name may hold, so many seconds one picture may take (to think about a whole board is worth that, and no hand is held up for longer), and so many bytes more than at its beginning
MUCH = 'something has grown beyond all measure'
def small(v):
    """What is kept or worked out may not grow beyond all measure."""
    if isinstance(v, int) and v.bit_length() > 2000 or isinstance(v, (str, list, tuple, dict, set, frozenset)) and len(v) > LARGE: raise Halt(MUCH)
    return v
def plus(a, b): v = a + b; return v if v.__class__ is float or v.__class__ is int else small(v)
def times(a, b):
    if a.__class__ is float or b.__class__ is float: return a * b
    n = max((len(v) for v in (a, b) if isinstance(v, (str, list, tuple))), default=0)
    if n and n * max((v for v in (a, b) if isinstance(v, int)), default=0) > LARGE: raise Halt(MUCH)
    return small(a * b)
def longer(a, b):
    """a *= b: a list grows where it is, for every name that has it."""
    v = times(a, b)
    if isinstance(a, list): a[:] = v; return a
    return v
def into(x, i, op, b): x[i] = op(x[i], b)   # x[i] *= b: what stands in the brackets is worked out once
def fits(v):
    """What goes into a list as a whole. An iterator is taken up before: one that runs over this same list would never end."""
    return v if isinstance(v, (int, float)) else small(v if hasattr(v, '__len__') else list(v))
def extended(a, them): a.extend(fits(them))
def spread(v):
    """f(*v), with what fits (visit_Starred): all that these hold is gone through at one go."""
    if sum(len(x) if hasattr(x, '__len__') else LARGE * hasattr(x, '__next__') for x in v) > 20 * LARGE: raise Halt(MUCH)
    return v
def joined(a, them):
    them = list(them)
    if sum(map(len, them)) + len(a) * max(len(them) - 1, 0) > LARGE: raise Halt(MUCH)
    return a.join(them)
def power(a, b, rest=None):
    if rest is not None: return pow(*map(small, (a, b, rest)))
    if isinstance(b, (int, float)) and abs(b) > 64: raise Halt(MUCH)
    return small(a ** b)
def few(*a):
    r = range(*a)
    if len(r) > LARGE: raise Halt(f'more than {LARGE} rounds in one picture')
    return r
def total(them, start=0):
    if isinstance(start, (int, float)): return sum(them, start)
    if len(start) + sum(map(len, them := list(them))) > LARGE: raise Halt(MUCH)
    return type(start)(itertools.chain(start, *them)) if type(start) in (list, tuple) and all(type(v) is type(start) for v in them) else sum(them, start)
def near(v, n=None): return round(v) if n is None else round(v, max(-99, min(n, 99)))   # to a place far away it would work out a number without an end
def texts(written):
    """What str is for one program: a kind of thing, as ever, that writes out no more than WRITTEN lets through."""
    class Kind(type): __instancecheck__ = lambda k, v: isinstance(v, str)
    class Text(str, metaclass=Kind): __new__ = lambda k, *a, **q: str(*map(written, a), **{n: written(v) for n, v in q.items()})
    return Text
if os.name == 'nt':
    import ctypes
    class Held(ctypes.Structure): _fields_ = [('size', ctypes.c_uint32), ('faults', ctypes.c_uint32), *((n, ctypes.c_size_t) for n in ('b1', 'b2', 'b3', 'b4', 'b5', 'b6', 'b7', 'most'))]
    def peak(q=Held()): ctypes.windll.kernel32.K32GetProcessMemoryInfo(ctypes.c_void_p(-1), ctypes.byref(q), ctypes.sizeof(q)); return q.most
else:
    import resource
    def peak(): return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform == 'darwin' else 1024)   # so many bytes this process has held at most
class Bounded(ast.NodeTransformer):
    """Every loop takes its rounds from one purse (Program.counted), whatever is nested in what, and while X: becomes such a loop. A lambda takes one each time it is used. So no program can hold up the hands."""
    def call(s, name, at, *a): return ast.copy_location(ast.Call(ast.copy_location(ast.Name(name, ast.Load()), at), list(a), []), at)
    def counted(s, n): s.generic_visit(n); n.iter = s.call('_counted', n.iter, n.iter); return n
    visit_For = visit_comprehension = counted
    def visit_FormattedValue(s, n): s.generic_visit(n); n.value = s.call('_written', n.value, n.value); return n
    def visit_keyword(s, n): s.generic_visit(n); n.value = s.call('_each', n.value, n.value) if n.arg == 'key' and isinstance(n.value, (ast.Name, ast.Attribute)) else n.value; return n
    def visit_Starred(s, n): s.generic_visit(n); n.value = s.call('_fits', n.value, n.value) if isinstance(n.ctx, ast.Load) else n.value; return n
    def visit_Call(s, n):
        s.generic_visit(n); f, a = n.func, n.args
        for q in a:
            if isinstance(q, ast.Starred): q.value = s.call('_spread', q, q.value)
        if isinstance(f, ast.Name) and f.id in ('map', 'filter') and a and isinstance(a[0], ast.Name): a[0] = s.call('_each', a[0], a[0])
        return s.call({'join': '_joined', 'extend': '_extended'}[f.attr], n, f.value, *a) if isinstance(f, ast.Attribute) and f.attr in ('join', 'extend') else n
    def visit_Lambda(s, n): s.generic_visit(n); n.body = ast.copy_location(ast.BoolOp(ast.Or(), [s.call('_used', n.body), n.body]), n.body); return n
    def visit_Return(s, n): return ast.copy_location(ast.Expr(s.call('_over', n)), n)
    OF = {ast.Add: '_plus', ast.Mult: '_times', ast.Mod: '_rest', ast.Pow: '_power'}
    def number(s, n): return isinstance(n, (ast.Attribute, ast.UnaryOp)) or isinstance(n, ast.Constant) and not isinstance(n.value, str) or isinstance(n, ast.BinOp) and (isinstance(n.op, (ast.Sub, ast.Div, ast.FloorDiv)) or isinstance(n.op, ast.Mult) and any(isinstance(q, ast.Attribute) for q in (n.left, n.right)))   # for sure: then the sum is one as well, or an error
    def visit_BinOp(s, n):
        free = isinstance(n.op, ast.Add) and (s.number(n.left) or s.number(n.right)); s.generic_visit(n); return n if free or type(n.op) not in s.OF else s.call(s.OF[type(n.op)], n, n.left, n.right)
    def visit_Assign(s, n):
        s.generic_visit(n); n.value = s.call('_fits', n.value, n.value) if isinstance(at := n.targets[0], ast.Subscript) and isinstance(at.slice, ast.Slice) else n.value; return n
    def visit_AugAssign(s, n):   # a *= b as a = longer(a, b)
        free = s.number(n.value); s.generic_visit(n); at = n.target; op = '_longer' if isinstance(n.op, ast.Mult) else s.OF.get(type(n.op))
        if op == '_plus': n.value = n.value if free else s.call('_fits', n.value, n.value); return n
        if not op: return n
        if isinstance(at, ast.Subscript) and not isinstance(at.slice, ast.Slice): return ast.copy_location(ast.Expr(s.call('_into', n, at.value, at.slice, ast.copy_location(ast.Name(op, ast.Load()), n), n.value)), n)
        old = copy.deepcopy(at); old.ctx = ast.Load(); return ast.copy_location(ast.Assign([at], s.call(op, n, old, n.value)), n)
    def visit_While(s, n):
        s.generic_visit(n); at = dict(lineno=n.lineno, col_offset=n.col_offset, end_lineno=n.lineno, end_col_offset=n.col_offset)
        stop = ast.If(ast.UnaryOp(ast.Not(), n.test, **at), [ast.Break(**at)], [], **at)
        return ast.For(ast.Name('_round', ast.Store(), **at), s.call('_counted', n.test, s.call('_rounds', n.test)), [stop, *n.body], n.orelse, **at)
PLAIN = dict(_over=over, _joined=joined, _rounds=lambda: iter(int, 1), _counted=None, _used=None, _written=None, _each=None, _plus=plus, _times=times, _longer=longer, _into=into, _fits=fits, _extended=extended, _spread=spread, _rest=None, _power=power, pow=power, set=set, frozenset=frozenset, isinstance=isinstance, chr=chr, ord=ord, dict=dict, tuple=tuple, abs=abs, min=min, max=max, len=len, int=int, float=float, round=near, sorted=sorted, sum=total, range=few, any=any, all=all, str=None, bool=bool, enumerate=enumerate, zip=zip, list=list, reversed=reversed, next=next, map=map, filter=filter, divmod=divmod,
             sqrt=lambda v: math.sqrt(max(v, 0)), sin=math.sin, cos=math.cos, tan=math.tan, atan=math.atan, atan2=math.atan2, hypot=math.hypot, floor=math.floor, ceil=math.ceil, exp=math.exp, pi=math.pi, None_=None)

def parts(text):
    """The program, and what of it is done only once, at its beginning (once: ..)."""
    first, rest, inside = [], [], False; rows = ['' if l.strip().startswith('```') else l for l in text.expandtabs(4).split('\n')]; aside = min((len(l) - len(l.lstrip()) for l in rows if l.strip()), default=0)   # the marks around a piece of code are none of it, and all of it may stand a little to the right
    for l in rows:
        l = l[aside:]; bare = l.strip()
        if inside and (not bare or l[:1] == ' '): first.append(l); rest.append(''); continue
        inside = False
        if bare.startswith('once:') and l[:1] != ' ':
            more = re.sub('^#.*', '', bare[5:].strip()); inside = not more; first.append(more); rest.append(''); continue
        first.append(''); rest.append(l)
    body = [l for l in first if l.strip()]; cut = min((len(l) - len(l.lstrip()) for l in body if l[:1] == ' '), default=0)
    return '\n'.join(l[cut:] if l[:1] == ' ' else l for l in first), '\n'.join(rest)

class Program:
    def __init__(s, text, words=(), last=None):
        s.text = text; s.names = {}; s.fresh = True; s.offered = set(words) | set(PLAIN); a, b = parts(text); s.lent = last.lends(a, b) if last else []; lent = '\n'.join(t for _, t, _ in s.lent); s.helps = s.helpers(f'{lent}\n{a}\n{b}'); s.offered |= s.helps
        s.str_ = texts(s.written); s.all_, s.first, s.body = s.made(lent), s.made(a), s.made(b); s.once = a, b
        if not s.body.co_code or not b.strip(): raise Unclear('the program is empty')
    def lends(s, a, b):
        """What a better one that takes its place (A: done once, B: on every picture) uses and does not say itself: helpers, tables, and what was done once at the beginning. [(names, line, once)], in their order."""
        names = lambda t, how: {n.id for n in ast.walk(t) if isinstance(n, ast.Name) and isinstance(n.ctx, how)}; inner = lambda t: {x for c in ast.walk(t) if isinstance(c, ast.comprehension) for x in names(c.target, ast.Store)}
        grown = lambda t: {n.value.id for n in ast.walk(t) if isinstance(n, (ast.Attribute, ast.Subscript)) and isinstance(n.value, ast.Name) and (getattr(n, 'attr', '') in DOES or isinstance(n.ctx, ast.Store))}   # a list that is filled in a line of its own
        has = lambda n: names(n, ast.Store) - inner(n) | grown(n); stays = lambda n: isinstance(n, ast.Assign) and (isinstance(n.value, ast.Lambda) or not names(n.value, ast.Load) - inner(n.value) - (set(PLAIN) - set(sets)))   # the same in every picture: a helper, a table of fixed numbers
        try: once, body, was, had = (ast.parse(t).body for t in (a, b, *s.once))
        except (SyntaxError, ValueError, RecursionError, MemoryError): return []   # that is told where it is translated
        soon = lambda t: {t.id} if isinstance(t, ast.Name) and isinstance(t.ctx, ast.Load) else set() if isinstance(t, ast.Lambda) else set().union(*map(soon, ast.iter_child_nodes(t)))   # what a line needs as soon as it is done. A lambda needs it only when it is called
        held = lambda t: [n.id for n in ast.walk(t) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)]; sets = collections.Counter(x for t in was + had for x in held(t)); sets.subtract(x for t in was + had for c in ast.walk(t) if isinstance(c, ast.comprehension) for x in held(c.target))
        mine = [(n, o) for _, t, o in s.lent for n in ast.parse(t).body] + [(n, True) for n in was] + [(n, False) for n in had if stays(n) and all(sets[x] == 1 for x in names(n, ast.Store) - inner(n))]   # step = 4 on its last line is no table, it is where it stands at the moment
        own, want = {x for n in once + body if stays(n) and isinstance(n.value, ast.Lambda) for x in names(n, ast.Store)}, set()
        for i, n in enumerate(once + body): want |= soon(n) - own; own |= names(n, ast.Store) if i < len(once) or stays(n) else set()   # its own is what it sets before it reads it
        need = lambda n: soon(n) | names(n, ast.Load) - own; want |= {x for n in once + body for x in names(n, ast.Load)} - own
        while more := {x for n, _ in mine if has(n) & want for x in need(n)} - want: want |= more
        return sorted(((frozenset(has(n)), ast.unparse(n), o) for n, o in mine if has(n) & want), key=lambda q: q[2])   # the helpers and tables first: they need nothing, and what is done once may need them
    @property
    def whole(s):
        """Its text together with what it has from those before it: so it can be started alone the next time."""
        if not s.lent: return s.text
        return '\n'.join(['once:', *('    ' + l for _, t, _ in s.lent for l in t.split('\n')), textwrap.dedent('\n'.join(l for l in s.text.expandtabs(4).split('\n') if not l.strip().startswith('```')))])
    def made(s, text):
        try: return s.checked(text)
        except SyntaxError as e: raise Unclear(f'line {e.lineno}: {e.msg}: {(e.text or "").strip()[:80]}')   # some of them come only when it is translated
        except (RecursionError, MemoryError) as e: raise Unclear(f'too long or too deeply nested: {type(e).__name__}')
    def helpers(s, text):
        """Names that never hold anything but a lambda: near = lambda a, b: .. These can be called, as long as none of them leads back to itself, for that would have no end (checked). TAKEN: words of the language that are names of its own here."""
        s.taken = set()
        try: all_ = list(ast.walk(ast.parse(text)))
        except (SyntaxError, ValueError, RecursionError, MemoryError): return set()   # that is told where it is translated
        own = [(n.targets[0].id, {x.id for x in ast.walk(n.value) if isinstance(x, ast.Name)}) for n in all_ if isinstance(n, ast.Assign) and isinstance(n.value, ast.Lambda) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name)]
        held = [n.id for n in all_ if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)] + [n.arg for n in all_ if isinstance(n, ast.arg)]; own = [(f, u) for f, u in own if f not in s.offered and held.count(f) == sum(f == g for g, _ in own)]; all_, good = {f for f, _ in own}, set()
        s.taken = set(held) & s.offered
        while new := {f for f in all_ - good if all(u & all_ <= good for g, u in own if g == f)}: good |= new   # first those that use no other one, then those that use only these
        return good
    def checked(s, text):
        tree = ast.parse(text)
        if tree.body: one = ast.parse('for _ in (0,): pass').body[0]; one.body = tree.body; tree.body = [one]   # so continue and break mean: that is all for this picture
        calls = {id(n.func) for n in ast.walk(tree) if isinstance(n, ast.Call)}; alone = {id(n.targets[0]) for n in ast.walk(tree) if isinstance(n, ast.Assign) and len(n.targets) == 1} | {id(n.target) for n in ast.walk(tree) if isinstance(n, ast.AugAssign)}
        for n in ast.walk(tree):   # a name of its own that is a word of the language as well is called something else from here on. Where it is called like a function the word is meant
            if isinstance(n, ast.Name) and n.id in s.taken and id(n) not in calls: n.id = f'{n.id}__'.lstrip('_')
            elif isinstance(n, ast.arg) and n.arg in s.taken: n.arg = f'{n.arg}__'.lstrip('_')
        for n in ast.walk(tree):
            where = f'line {getattr(n, "lineno", "?")}: '
            if isinstance(n, ast.keyword) and n.arg == 'key' and isinstance(n.value, ast.Attribute) and n.value.attr in ('get', 'index', 'count'): calls.add(id(n.value)); continue   # the smallest by a table
            given = n.value if isinstance(n, ast.keyword) and n.arg == 'key' else n.args[0] if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in ('map', 'filter') and n.args else None
            if isinstance(n, ast.keyword) and n.arg is None or given is not None and not (isinstance(given, ast.Lambda) or isinstance(given, ast.Constant) and given.value is None or isinstance(given, ast.Name) and given.id in s.offered - {'map', 'filter'}): raise Unclear(f'{where}what sorts, and what map and filter use, is a lambda that stands right there')   # nothing can call itself: in C that has no end but the end of the process

            if not isinstance(n, NODES): raise Unclear(f'{where}{type(n).__name__.lower()} is not allowed')
            if isinstance(n, ast.Name) and n.id.startswith('_') and n.id != '_': raise Unclear(f'{where}no names with _')

            if isinstance(n, ast.Attribute) and id(n) in calls and n.attr in DOES: continue
            if isinstance(n, ast.Attribute) and (n.attr not in HAS or not isinstance(n.ctx, ast.Load)): raise Unclear(f'{where}things have no .{n.attr}, only ' + ', '.join(sorted(HAS)))
            if isinstance(n, ast.Call) and not (isinstance(n.func, ast.Name) and n.func.id in s.offered or isinstance(n.func, ast.Attribute) and n.func.attr in DOES or isinstance(n.func, ast.Lambda) or isinstance(n.func, ast.IfExp) and all(isinstance(q, ast.Name) and q.id in s.offered - {'map', 'filter'} for q in (n.func.body, n.func.orelse))): raise Unclear(f'{where}there is no {ast.unparse(n.func)}()')   # a lambda that is used on the spot cannot lead back to itself, for what it is given is never called
            if isinstance(n, ast.Subscript) and isinstance(n.slice, ast.Slice) and isinstance(n.ctx, ast.Store) and id(n) not in alone: raise Unclear(f'{where}a part of a list is set on a line of its own')
            if isinstance(n, ast.Constant) and isinstance(n.value, (bytes, complex)): raise Unclear(f'{where}only numbers and texts')
            if isinstance(n, ast.FormattedValue) and n.format_spec and any(isinstance(x, ast.FormattedValue) or isinstance(x, ast.Constant) and re.search(r'\d{3}', str(x.value)) for x in ast.walk(n.format_spec)): raise Unclear(f'{where}no such formats')
        s.own |= {n.id for n in ast.walk(tree) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)}
        return compile(Bounded().visit(tree), '<react>', 'exec')
    own = passed = frozenset(); room = 0
    def after(s, last):
        """It goes on with what the last one has noted, and with what that one had from those before it."""
        s.passed = last.own | last.passed; s.names = {k: last.names[k] for k in s.passed if k in last.names}; s.room = last.room
    def used(s):
        """One round of a loop, or a lambda that is worked out once more. It gives nothing, so what stands behind the or counts."""
        s.left -= 1
        if s.left % 8: return
        s.measure()
        if s.left < 0 or time.perf_counter() > s.end: raise Halt(f'more than {LONG} seconds of thinking in one picture: spread it over several, a few rounds in each. blobs and moving look at all points in one word')
    def counted(s, it):
        for x in it: s.used(); yield x
    def written(s, v):
        """V, when it may be written out: all that stands in it takes a round from the same purse, however deep it lies, and a number none. A short list of the same long text can fill the memory."""
        todo = [v]
        while todo:
            x = todo.pop(); n = len(x) if hasattr(x, '__len__') else 0; s.left -= n
            if s.left < 0: raise Halt(MUCH)
            if n and not isinstance(x, str): todo.extend(x); todo.extend(x.values() if isinstance(x, dict) else ())
        return v
    def rest(s, a, b):
        if isinstance(a, str):
            if isinstance(b, dict) and '%(' in a or re.search(r'%[^a-zA-Z%]*(\*|\d{3})', re.sub(r'%[^a-zA-Z%(]*[hlL]?%', '', a)): raise ValueError('no such formats')   # "%999999999d" is a text without an end, and with %(name)s one value can be put in many times. %% is none
            s.written(b)
        return small(a % b)
    def each(s, f): return lambda *a: s.used() or f(*a)   # what map and sorted call by themselves, a list for example that copies each: one round for each
    def handed(s, f): return lambda *a, **k: f(*map(s.written, a), **{n: s.written(v) for n, v in k.items()})
    def measure(s):   # ponytail: what lies inside something else and is doubled there, or compared, is stopped only by the clock. To count it here would cost more than the thinking itself
        for k in s.own | s.passed: small(s.names.get(k))
        if peak() > s.room: raise Halt(MUCH)
    def run(s, code):
        try: exec(code, s.names)
        except Over: pass
    def step(s, words):
        s.left = ROUNDS; s.end = time.perf_counter() + LONG; s.room = s.room or peak() + ROOM; s.names.update(PLAIN, __builtins__={}, **{k: s.handed(f) if callable(f) else f for k, f in words.items()}, _counted=s.counted, _used=s.used, _written=s.written, _rest=s.rest, _each=s.each, str=s.str_)   # one room for its own names and for what is offered: the offered ones cannot be written over (made)
        try:
            late = False
            if s.fresh:
                try: s.run(s.made('\n'.join(t for f, t, _ in s.lent if f & s.helps or not f <= set(s.names))) if s.passed else s.all_); s.run(s.first); s.fresh = False   # one that goes on (after) has the tables as they are by now, but for those to which the last one never came. In another game they begin anew
                except NameError: late = True   # what is done once speaks of something that only the rest of the program finds: then behind it
            s.run(s.body)
            if late: s.run(s.first); s.fresh = False
            s.measure()
        except Halt: raise
        except Exception as e:
            s.measure(); line = next((t.tb_lineno for t in reversed(list(_frames(e.__traceback__))) if t.tb_frame.f_code.co_filename == '<react>'), 0); rows = s.text.split('\n')
            raise (Unclear if isinstance(e, NameError) and e.name not in s.own else Missing)(f'line {line}: {type(e).__name__}: {e}' + (f' in: {rows[line - 1].strip()[:90]}' if 0 < line <= len(rows) else ''))
def _frames(t):
    while t: yield t; t = t.tb_next

class Spot:
    """Something in the picture: its middle, its size, how quick it is (points a second)."""
    __slots__ = ('x', 'y', 'w', 'h', 'vx', 'vy', 'n', 't')
    def __init__(s, x, y, w, h, n, t=0): s.x, s.y, s.w, s.h, s.n, s.t = x, y, w, h, n, t; s.vx = s.vy = 0.0
    left = property(lambda s: s.x - s.w / 2); right = property(lambda s: s.x + s.w / 2); top = property(lambda s: s.y - s.h / 2); bottom = property(lambda s: s.y + s.h / 2)
    def __repr__(s): return f'({s.x:.0f},{s.y:.0f} {s.w:.0f}x{s.h:.0f} v {s.vx:.0f},{s.vy:.0f})'

def within(p, colour, near):
    """Which points have this colour, give or take NEAR. In bytes that run over at 255: one subtraction and one comparison for each, instead of a detour over larger numbers."""
    import numpy as np
    c = np.array(colour[:3], np.int16); low = np.clip(c - near, 0, 255); span = (np.clip(c + near, 0, 255) - low).astype(np.uint8); low = low.astype(np.uint8)
    return ((p[..., 0] - low[0]) <= span[0]) & ((p[..., 1] - low[1]) <= span[1]) & ((p[..., 2] - low[2]) <= span[2])
def pieces(mask, least=1):
    """What hangs together in a picture of yes and no: [(x, y, w, h, points)], the largest first. Looked at in squares of 4 points, so that a line of a point's width does not fall apart."""
    import numpy as np
    H, W = mask.shape; h, w = -(-H // 4), -(-W // 4)
    if (h * 4, w * 4) != (H, W): full = np.zeros((h * 4, w * 4), bool); full[:H, :W] = mask
    else: full = np.ascontiguousarray(mask)
    some = (full.view(np.uint32) != 0).reshape(h, 4, w).any(1); ys, xs = np.nonzero(some); out = []
    if len(ys) > 5000: return []   # everything is of this colour: that is no thing but the ground
    todo = set((ys * 65536 + xs).tolist())
    while todo:
        heap = [todo.pop()]; mine = list(heap)
        while heap:
            c = heap.pop()
            for q in (c - 65536, c + 65536, c - 1, c + 1, c - 65537, c - 65535, c + 65535, c + 65537):
                if q in todo: todo.remove(q); heap.append(q); mine.append(q)
        y, x = [c >> 16 for c in mine], [c & 65535 for c in mine]; a, b, l, r = min(y) * 4, max(y) * 4 + 4, min(x) * 4, max(x) * 4 + 4
        part = full[a:b, l:r]; n = int(np.count_nonzero(part)) if len(mine) * 16 >= .5 * part.size else int(sum(np.count_nonzero(full[v * 4:v * 4 + 4, u * 4:u * 4 + 4]) for v, u in zip(y, x)))
        if n < least: continue
        rows, cols = np.nonzero(part.any(1))[0], np.nonzero(part.any(0))[0]
        out.append((float(l + (cols[0] + cols[-1] + 1) / 2), float(a + (rows[0] + rows[-1] + 1) / 2), float(cols[-1] - cols[0] + 1), float(rows[-1] - rows[0] + 1), n))
    return sorted(out, key=lambda p: -p[4])

class Eyes:
    """What a program sees. All places are points of the picture that the model has seen; SCALE: so many of them is one point of the picture that is looked at, which may be a smaller one."""
    def __init__(s, scale=1.0): s.scale = scale; s.now = s.then = None; s.t = s.before = 0.0; s.known = {}; s.asked = {}; s.looked = {}   # LOOKED: the colours that were looked for, and whether there was ever anything of them
    def take(s, picture, t):
        import numpy as np
        s.then, s.before, s.now, s.t = s.now, s.t, picture, t; s.asked = {}; few = picture[::4, ::4, :3].astype(np.int16)
        if s.base is None or s.base.shape != few.shape or (np.abs(few - s.base).max(2) > 24).mean() > .1: s.base, s.stirred = few, t
    base, stirred = None, 0.0
    def still(s):
        """For so many seconds hardly anything has changed, no more than a corner: something is in the way, or nothing has begun yet."""
        return s.t - s.stirred
    def cut(s, area):
        H, W = s.now.shape[:2]
        if not area: return 0, 0, W, H
        l, t, r, b = (int(v / s.scale) for v in area); return max(0, min(l, W - 1)), max(0, min(t, H - 1)), max(1, min(r, W)), max(1, min(b, H))
    def moved(s, key, found):
        """How quick each of them is, by where the nearest one of the same kind was a moment ago."""
        was = s.known.get(key, []); out = []; free = list(was)
        for x, y, w, h, n in found:
            q = Spot(x, y, w, h, n, s.t); near = min(free, key=lambda p: (p.x + p.vx * (s.t - p.t) - x) ** 2 + (p.y + p.vy * (s.t - p.t) - y) ** 2, default=None); dt = s.t - near.t if near else 0
            if near and dt < .5 and math.hypot(near.x + near.vx * dt - x, near.y + near.vy * dt - y) < 60 + 3 * max(w, h):
                free.remove(near)
                if dt <= 0: q.vx, q.vy = near.vx, near.vy
                else:
                    vx, vy = (x - near.x) / dt, (y - near.y) / dt; turned = vx * near.vx < 0 or vy * near.vy < 0; k = 1 if turned or not (near.vx or near.vy) else .5; q.vx, q.vy = near.vx + (vx - near.vx) * k, near.vy + (vy - near.vy) * k
            out.append(q)
        s.known[key] = out; return out
    def found(s, key, mask, l, t, least):
        k = s.scale; return s.moved(key, [((x + l) * k, (y + t) * k, w * k, h * k, n * k * k) for x, y, w, h, n in pieces(mask, least / k / k)][:40])
    def blobs(s, colour, area=None, least=20, near=48):
        key = 'colour', tuple(colour[:3]), area and tuple(area), least, near
        if key not in s.asked: l, t, r, b = s.cut(area); s.asked[key] = s.found(key, within(s.now[t:b, l:r], colour, near), l, t, least)   # the same question twice in one picture costs nothing
        s.looked[key[1]] = s.looked.get(key[1]) or bool(s.asked[key]); return list(s.asked[key])
    def moving(s, area=None, least=20, near=30):
        import numpy as np
        if s.then is None or s.then.shape != s.now.shape: return []
        key = 'moving', area and tuple(area), least, near
        if key not in s.asked:
            l, t, r, b = s.cut(area); a, c = s.now[t:b, l:r, :3], s.then[t:b, l:r, :3]; far = np.maximum(a, c) - np.minimum(a, c); s.asked[key] = s.found(key, (far[..., 0] > near) | (far[..., 1] > near) | (far[..., 2] > near), l, t, least)
        return list(s.asked[key])
    def at(s, x, y): H, W = s.now.shape[:2]; return tuple(int(v) for v in s.now[max(0, min(int(y / s.scale), H - 1)), max(0, min(int(x / s.scale), W - 1)), :3])
