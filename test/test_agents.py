# The guide in its place for every agent: a made-up person with a folder of their own, nothing of the real one is touched
import os, pathlib, shutil, sys, tempfile
sys.stdout.reconfigure(encoding='utf-8'); sys.path.insert(0, str(pathlib.Path(__file__).parents[1])); import pc_agents as A
bad = 0; H = pathlib.Path(tempfile.mkdtemp(prefix='pcagents')); import atexit; atexit.register(shutil.rmtree, H, True)
def check(name, ok, more=''): global bad; bad += not ok; print('ok  ' if ok else 'BAD ', name, '' if ok else more)
pathlib.Path.home = classmethod(lambda c: H); A.shutil = type('Nothing', (), {'which': staticmethod(lambda n: None)}); [os.environ.pop(k, None) for k in {p.split('|')[0] for _, s, o in A.AGENTS for p in [*s, o or ''] if '|' in p}]
rel = lambda ps: sorted(str(p.relative_to(H)).replace('\\', '/') for p in ps); G = pathlib.Path(__file__).parents[1] / 'skill/SKILL.md'; f = lambda d: H / d / A.NAME / 'SKILL.md'
check('the name in the guide is that of its folder', f'\nname: {A.NAME}\n' in G.read_text('utf-8').replace('\r\n', '\n'))
check('nobody there: the two folders that most agents read', rel(A.places()) == ['.agents/skills', '.claude/skills'] and A.found() == [], (rel(A.places()), A.found()))
hermes = 'AppData/Local/hermes' if sys.platform == 'win32' else '.hermes'
for d in ('.codex', '.gemini/antigravity', '.kiro', f'{hermes}/profiles/work', f'{hermes}/profiles/empty'): (H / d).mkdir(parents=True)
(H / hermes / 'profiles/work/config.yaml').write_text('x')
check('who is there', [n for n, _ in A.found()] == ['Codex, also in the ChatGPT app', 'Antigravity', 'Hermes Agent', 'Kiro'], A.found())
want = sorted(['.agents/skills', '.claude/skills', '.gemini/config/skills', f'{hermes}/skills', f'{hermes}/profiles/work/skills', '.kiro/skills']); done = A.put(G)
check('each gets it where it looks, a profile of Hermes too, and nobody else', rel(done) == want and all(f(d).exists() for d in want) and not (H / '.codex/skills').exists() and not (H / '.trae').exists(), rel(done)); check('the second time there is nothing to do', A.put(G) == [])
f('.claude/skills').write_text(G.read_text('utf-8').replace('(none yet)', "- `pc again word 1` a letter: name = '..'"), 'utf-8'); check('what stands there about jobs of this computer is no difference', A.put(G) == [])
f('.kiro/skills').write_text('---\nname: use-this-computer\n---\nan older one', 'utf-8'); check('an older one is renewed', rel(A.put(G)) == ['.kiro/skills'])
old = H / '.agents/skills/pc/SKILL.md'; old.parent.mkdir(); old.write_text('---\nname: pc\n---\n# Using this computer\n`pc` sees and uses every program', 'utf-8'); other = H / '.claude/skills/pc/SKILL.md'; other.parent.mkdir(); other.write_text('---\nname: pc\n---\n# Personal computers\nsomething of the person', 'utf-8'); A.put(G)
check('the guide under its old name goes, and something of the person that is called the same stays', not old.parent.exists() and other.exists())
os.environ['HERMES_HOME'] = str(H / 'elsewhere'); (H / 'elsewhere').mkdir(); check('a folder that a variable has moved', 'elsewhere/skills' in rel(A.places()) and f'{hermes}/skills' not in rel(A.places()), rel(A.places())); os.environ.pop('HERMES_HOME')
t = A.said(); check('what it tells', '4 agents on this computer' in t and 'guide in ~/.gemini/config/skills' in t and 'NO GUIDE' not in t, t)
q = A.off(); check('taken away again everywhere, but for what is not ours', sorted(set(rel(q))) == want and not any(f(d).exists() for d in want) and other.exists(), rel(q)); check('and nothing is left of it', not list(H.rglob(A.NAME)))
print(f'{bad} wrong' if bad else 'all right'); sys.exit(bool(bad))
