"""Words of somebody's own for small programs: a file in the folder words says for which windows it is there, what the model is told of it, and what its words do. Made-up files and windows. Nothing is opened, nothing is pressed."""
import os, pathlib, sys, tempfile, time; sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent)); import pc_react as R, pc_extra as O
from types import SimpleNamespace as N
bad = []
def check(what, ok, more=''): (ok or bad.append(what)); print('ok   ' if ok else 'WRONG', what, '' if ok else str(more)[:400])
D = pathlib.Path(tempfile.mkdtemp()); mine, other = N(id='w-1', title='Hall 3 - Mine', program='mine'), N(id='w-2', title='Letter', program='writer')
def file(name, text): (D / name).write_text(text, 'utf-8'); t = time.time_ns() + file.n * 10 ** 9; file.n += 1; os.utime(D / name, ns=(t, t))   # written anew within the same moment it is new all the same
file.n = 0
o = O.Own(D / 'nowhere'); check('without the folder there are none, and nothing goes wrong', o.told(mine) == '' and o.words(None, mine, None, print) == {}, o.told(mine))
o = O.Own(D); file('dig.py', '''"""dig(deep)     digs down to that depth, on every picture. True as long as it is at work"""
made = []
def fits(window): return 'Mine' in window.title
def words(world, window, eyes, say):
    made.append(window.id); left = [3]
    def dig(deep): left[0] -= 1; world.keys.append(('down', deep)); return left[0] > 0
    return dict(dig=dig)
''')
check('the model is told of a word where its window lies in front', 'dig(deep)     digs down' in o.told(mine), o.told(mine)); check('.. and of none in another window', o.told(other) == '', o.told(other))
said = []; world = N(keys=[]); w = o.words(world, mine, 'eyes', said.append); check('its words are there', list(w) == ['dig'] and not said, (w, said))
p = R.Program('if not dig(4): stop("deep enough")', {**w, 'stop': None}); n = 0
def stop(text): raise R.Halt(text)
try:
    while n < 9: n += 1; p.step({**w, 'stop': stop})
except R.Halt as e: check('a small program calls it on every picture, and it keeps what it knows from one to the next', (n, str(e), world.keys) == (3, 'deep enough', [('down', 4)] * 3), (n, str(e), world.keys))
check('in another window it is not there', o.words(world, other, 'eyes', said.append) == {}, said)
again = O.Own(D); again.words(world, mine, 'eyes', said.append); m = next(iter(O.Own.had.values()))[1]; check('a file is read once, also for the next job: what it has made ready stays', m.made == ['w-1', 'w-1'], m.made)
file('dig.py', '"""fill(deep)     the other way round"""\ndef words(world, window, eyes, say): return dict(fill=lambda deep: deep)\n'); check('once it is written anew the new one counts, and without fits() for every window', 'fill(deep)' in o.told(other) and 'dig(' not in o.told(mine) and list(o.words(world, other, 'eyes', said.append)) == ['fill'], o.told(other))
file('hold.py', '"""hold(k)     something else"""\ndef words(world, window, eyes, say): return dict(hold=print, deeper=abs)\n'); said.clear(); w = o.words(world, mine, 'eyes', said.append, had={'hold'}); check('no word of pc is taken away by one of these, and that is told', 'hold' not in w and 'deeper' in w and any('hold' in t and 'hold.py' in t for t in said), (list(w), said))
for name, text, want in (('broken.py', 'def words(:\n', 'broken.py'), ('ends.py', 'import sys\nsys.exit(3)\n', 'ends.py'), ('late.py', '"""late()"""\ndef words(world, window, eyes, say): return 1 / 0\n', 'ZeroDivisionError'), ('odd.py', 'def fits(window): return window.colour\ndef words(*a): return {}\n', 'odd.py'), ('none.py', '"""nothing()"""\n', 'none.py')):
    file(name, text); said.clear(); w = o.words(world, mine, 'eyes', said.append, had={'hold'}); check(f'a file that is not right is told, and the others are there all the same: {text.splitlines()[0][:40]}', any(want in t for t in said) and {'fill', 'deeper'} <= set(w), (said, list(w))); (D / name).unlink()
file('_help.py', '1 / 0\n'); said.clear(); o.words(world, mine, 'eyes', said.append); check('what begins with _ is for the other files, and is not read by itself', not said, said)
file('near.py', '"""near()     by what lies beside it"""\nimport pathlib\nfrom _near import SAYS\ndef words(world, window, eyes, say): return dict(near=lambda: SAYS)\n'); file('_near.py', 'SAYS = "beside it"\n'); said.clear(); w = o.words(world, mine, 'eyes', said.append, had={'hold'}); check('a file finds what lies beside it', 'near' in w and w['near']() == 'beside it', said); check('.. and that place is not left on the way of all the others', str(D) not in sys.path, sys.path[:3])
file('_near.py', 'SAYS = "moved"\n'); w = o.words(world, mine, 'eyes', said.append); check('.. also when only that has been written anew', w['near']() == 'moved', w['near']())
print('all right' if not bad else f'{len(bad)} wrong: {bad}'); sys.exit(bool(bad))
