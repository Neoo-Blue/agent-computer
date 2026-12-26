# the installed pc as it was before the list view was mended, and with a log of what it clicks and moves: only to find a fault
import pathlib, sys
at = next(pathlib.Path.home().joinpath('.pc').rglob('pc_eyes_else.py')).parent; print('installed in', at)
f = at / 'pc_eyes_else.py'; t = f.read_text(); a = "        if not other: return _ref(p, h) if (p := asked(S.parent, e)) else None\n"; assert t.count(a) == 1; t = t.replace(a, a + "        return None\n")
t += '''
def _log(*a):
    with open('/tmp/pclog.txt', 'a') as g: g.write(f'{time.time() % 1000:7.2f} ' + ' '.join(str(x)[:300] for x in a) + chr(10))
def _told(name, show):
    f = globals()[name]
    def g(*a, **k):
        try: r = f(*a, **k)
        except BaseException as e: _log(name, show(a), type(e).__name__, str(e)[:80]); raise
        _log(name, show(a), '->', r if not isinstance(r, list) else len(r)); return r
    globals()[name] = g
def _name(ref):
    try: m = now(ref); return m and (m['name'], tuple(m['bounds'].values()), m['states'])
    except BaseException as e: return repr(e)[:60]
_told('act', lambda a: (_name(a[0]), a[1:])); _told('hits', lambda a: (_name(a[0]), a[1:]))
'''
f.write_text(t); f = at / 'pc_hands_else.py'; t = f.read_text() + '''
import pc_eyes_else as _E
def _told(name):
    f = globals()[name]
    def g(*a, **k):
        r = f(*a, **k); _E._log(name, a, k, '->', r); return r
    globals()[name] = g
for _n in ('click', 'grow', 'lay', 'press'): _told(_n)
'''; f.write_text(t); print('patched')
