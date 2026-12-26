# trial: writes down in /tmp/acts.log what pc does to a program, and when. Put behind the modules of /src, before pc is installed
import pathlib
CODE = '''
# ---- trial
import time as _t
def _log(name, f):
    def g(*a, **k):
        t0 = _t.time(); r, e = None, ''
        try: r = f(*a, **k); return r
        except BaseException as x: e = f' !! {type(x).__name__} {str(x)[:90]}'; raise
        finally:
            with open('/tmp/acts.log', 'a') as o: o.write(f'{t0 % 1000:8.3f} +{_t.time() - t0:.3f} {name} {str(a)[:190]} {k or ""} -> {str(r)[:110]}{e}\\n')
    return g
'''
for f, names in (('pc_eyes_else.py', ('act', 'text_of', 'focused')), ('pc_hands_else.py', ('press', 'signs', 'struck', 'paste', 'click', 'front'))):
    p = pathlib.Path('/src', f); p.write_text(p.read_text() + CODE + ''.join(f"{n} = _log('{n}', {n})\n" for n in names))
print('put in')
