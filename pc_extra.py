"""Words of somebody's own for the small programs (pc_react) that run where something moves by itself.

A small program knows colours, places, speeds and keys. For one machine, one game or one instrument somebody may want more: a word that reads a certain dial, or one that does a whole piece of work on every picture. Such a word is
written in Python and lies on this computer, in a file of the folder words, beside pc's other things:

    \"\"\"dig(deep)     digs down to that depth. Call it on every picture: True as long as it is at work\"\"\"
    def fits(window): return 'Mine' in window.title     # for which windows, by .title and .program. Without it: for all
    def words(world, window, eyes, say): return dict(dig=lambda deep: ..)

What stands at its top the model gets to read, once, when such a window lies in front. words() is asked once for every run of small programs. WORLD is the screen of the job (pc_world), EYES are what the small program sees (pc_react.Eyes),
SAY tells the model something. A file is read once and stays ready, also for the next job, until it is written anew. One that begins with _ is only for the others.

It is code like any other on this computer: it may do whatever its owner may, and pc does not look into it. Nobody but its owner puts a file there; none comes with pc, none is fetched and none is sent anywhere."""
import importlib.util, sys

class Own:
    had = {}   # file -> (when it was written, what it has become or what is wrong with it). For all jobs
    def __init__(s, folder): s.folder = folder
    def files(s):
        """[(name, module, what is wrong with it)], one of the two for each file"""
        out = []; all_ = {}
        for f in sorted(s.folder.glob('*.py')) if s.folder.is_dir() else ():
            try: all_[f] = f.stat().st_mtime_ns
            except OSError: pass   # it has just been taken away
        with_ = max((t for f, t in all_.items() if f.name.startswith('_')), default=0)   # what the others read as well
        for f, t in all_.items():
            if f.name.startswith('_'): continue
            if s.had.get(f, (0,))[0] != (t, with_): s.had[f] = (t, with_), *s.read(f)
            out.append((f.name, *s.had[f][1:]))
        return out
    def read(s, f):
        for k in [k for k, m in list(sys.modules.items()) if str(getattr(m, '__file__', None) or '').startswith(str(f.parent))]: del sys.modules[k]   # what it reads from beside it is read anew too
        sys.path.insert(0, str(f.parent)); sys.dont_write_bytecode, was = True, sys.dont_write_bytecode   # a file written anew within the same second would be the old one
        try:
            q = importlib.util.spec_from_file_location(f'pc_extra_{f.stem}', f); m = importlib.util.module_from_spec(q); q.loader.exec_module(m)
            return (m, '') if callable(getattr(m, 'words', None)) else (None, 'it has no words(world, window, eyes, say)')
        except (Exception, SystemExit) as e: return None, s.why(e)
        finally: sys.path.remove(str(f.parent)); sys.dont_write_bytecode = was
    @staticmethod
    def why(e): return f'{type(e).__name__}: {str(e)[:160]}'
    def fit(s, w):
        """[(name, module, what is wrong)] of those that are for this window. What is wrong counts for every window: nobody can ask such a file for which one it is"""
        out = []
        for name, m, wrong in s.files():
            try: ok = m is None or not hasattr(m, 'fits') or m.fits(w)
            except Exception as e: ok, m, wrong = True, None, f'fits(): {s.why(e)}'
            if ok: out.append((name, m, wrong))
        return out
    def told(s, w): return '\n'.join(t for _, m, _ in s.fit(w) if m and (t := (m.__doc__ or '').strip()))
    def words(s, world, w, eyes, say, had=()):
        """The words for this window, by name. HAD: those of pc, which none of these takes away"""
        out = {}
        for name, m, wrong in s.fit(w):
            if m:
                try: new = dict(m.words(world, w, eyes, say))
                except Exception as e: new, wrong = {}, f'words(): {s.why(e)}'
                for k in [k for k in new if k in had]: del new[k]; say(f'{name}: {k} is a word that is there already, its own was left out')
                out.update(new)
            if wrong: say(f'{name} is of no use as it is: {wrong}')
        return out
