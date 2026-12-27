# trial: writes down in /tmp/acts.log what pc does to a program, and when. Put behind the modules of /src, before pc is installed
import pathlib
CODE = '''
# ---- trial
import time as _t
def _log(name, f):
    def g(*a, **k):
        t0 = _t.time(); r, e = None, ''
        try: r = f(*a, **k); return r
        except BaseException as x:
            e = f' !! {type(x).__name__} {str(x)[:90]}'
            if name == 'act' and getattr(x, 'code', '') == 'ACTION_NOT_SUPPORTED':
                for i in range(6):
                    try:
                        el, h_ = _find(a[0]); e += f'\\n      after {_t.time() - t0:.3f}: now {str(now(a[0]))[:300]} actions {S.ask([S.get(el, S.ACT, "NActions"), (*el, S.ACT, "GetName", "i", (0,)), (*el, S.ACC, "GetState", "", ())])} popups {S.tops(h_) and [S.win(q).box for q in popups.__wrapped__(S.win(h_).pid)]}'
                    except BaseException as y: e += f'\\n      after {_t.time() - t0:.3f}: {type(y).__name__} {str(y)[:100]}'
                    _t.sleep(.08)
            raise
        finally:
            with open('/tmp/acts.log', 'a') as o: o.write(f'{t0 % 1000:8.3f} +{_t.time() - t0:.3f} {name} {str(a)[:190]} {k or ""} -> {str(r)[:110]}{e}\\n')
    g.__wrapped__ = f; return g
'''
for f, names in (('pc_eyes_else.py', ('act', 'where', 'hits', 'popups', 'focused')), ('pc_hands_else.py', ('press', 'signs', 'struck', 'paste', 'click', 'front'))):
    p = pathlib.Path('/src', f); p.write_text(p.read_text() + CODE + ''.join(f"{n} = _log('{n}', {n})\n" for n in names))
print('put in')
