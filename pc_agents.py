"""Which AI agents are on this computer, and where each of them looks for a guide. One table for the installer, for "pc agents" and for the tests: what changes in an agent is changed here and nowhere else.
Looked up in the source code or the documentation of each of them on 25 December 2026. Most read ~/.agents/skills by themselves, so they need nothing of their own.
What an agent allows its commands to do is not touched here: that is for the person to decide, and docs/agents.md tells them what there is to be set."""
import os, pathlib, shutil, sys
NAME = 'use-this-computer'; OLD = 'pc'  # some (Codex) show their model nothing of a guide but its name, so the name has to say what it is for. It was called pc before
WIN = sys.platform == 'win32'; LOCAL = '~/AppData/Local' if WIN else '~/.local/share'; ROAM = '~/AppData/Roaming' if WIN else '~/.config'
AGENTS = [  # its name; what shows that it is here: folders and files, or programs; its own folder for guides, None when it reads ~/.agents/skills. NAME|FOLDER: the variable that may have moved it
    ('Claude Code', ['CLAUDE_CONFIG_DIR|~/.claude.json', '~/.claude/projects', 'claude'], 'CLAUDE_CONFIG_DIR|~/.claude/skills'),
    ('Codex, also in the ChatGPT app', ['CODEX_HOME|~/.codex', 'codex'], None),
    ('Antigravity', ['~/.gemini/antigravity', '~/.gemini/antigravity-cli', '~/.gemini/antigravity-ide', 'agy'], '~/.gemini/config/skills'),
    ('Hermes Agent', [f'HERMES_HOME|{LOCAL}/hermes' if WIN else 'HERMES_HOME|~/.hermes', 'hermes'], f'HERMES_HOME|{LOCAL}/hermes/skills' if WIN else 'HERMES_HOME|~/.hermes/skills'),
    ('Kiro', ['KIRO_HOME|~/.kiro', 'kiro-cli'], 'KIRO_HOME|~/.kiro/skills'), ('TRAE', ['~/.trae'], '~/.trae/skills'), ('TRAE CN', ['~/.trae-cn'], '~/.trae-cn/skills'), ('Qoder', ['~/.qoder'], '~/.qoder/skills'), ('Lingma', ['~/.lingma'], '~/.lingma/skills'),
    ('Gemini CLI', ['gemini'], None), ('Grok Build, once Cursor', ['~/.cursor', 'cursor-agent', 'GROK_HOME|~/.grok', 'grok'], None), ('GitHub Copilot', ['copilot', 'COPILOT_HOME|~/.copilot'], None),
    ('Devin, once Windsurf', ['~/.codeium/windsurf', f'{ROAM}/devin', 'devin'], None), ('OpenCode', ['~/.config/opencode', 'opencode'], None), ('OpenClaw', ['OPENCLAW_STATE_DIR|~/.openclaw', 'openclaw'], 'OPENCLAW_STATE_DIR|~/.openclaw/skills'),
    ('Goose', [f'{ROAM}/Block/goose' if WIN else '~/.config/goose', 'goose'], None), ('Amp', ['~/.config/amp', 'amp'], None), ('Factory Droid', ['~/.factory', 'droid'], None), ('Cline', ['~/.cline', 'cline'], None),
    ('Kilo Code', ['~/.kilo', '~/.config/kilo', 'kilo'], None), ('Augment', ['~/.augment', 'auggie'], None), ('Junie', ['~/.junie', 'junie'], None), ('Qwen Code', ['~/.qwen', 'qwen'], None), ('Kimi Code', ['~/.kimi-code', 'kimi'], None),
    ('Mistral Vibe', ['~/.vibe', 'vibe'], None), ('Crush', [f'{LOCAL}/crush', '~/.config/crush', 'crush'], None), ('Zed', [f'{ROAM}/Zed' if WIN else '~/.config/zed', 'zed'], None), ('Warp', [f'{LOCAL}/warp', 'warp'], None),
    ('Pi', ['~/.pi/agent', 'pi'], None), ('OpenHands', ['~/.openhands', 'openhands'], None)]
SESSIONS = ('CLAUDE_CODE_SESSION_ID', 'CODEX_THREAD_ID', 'ANTIGRAVITY_CONVERSATION_ID', 'HERMES_SESSION_ID', 'OPENCODE_SESSION_ID', 'AGENT_SESSION_ID', 'COPILOT_AGENT_SESSION_ID', 'KIMI_CODE_SESSION_ID', 'QWEN_CODE_SESSION_ID', 'PI_SESSION_ID')  # by these a command knows for which conversation it works: what one has begun is not taken up by another
def at(p):
    var, _, rest = p.rpartition('|'); home = str(pathlib.Path.home()); moved = var and os.environ.get(var)
    if moved: q = rest.split('/', 2); rest = moved + ('/skills' if rest.endswith('/skills') else ''); return pathlib.Path(rest)
    return pathlib.Path(home + rest[1:]) if rest.startswith('~') else pathlib.Path(rest)
def here(signs): return any(at(s).exists() if '/' in s else shutil.which(s) for s in signs)
def found(): return [(n, at(own) if own else None) for n, signs, own in AGENTS if here(signs)]
def places():  # all folders in which the guide has to lie: the two that most agents read, and those that some want for themselves
    both = [at('CLAUDE_CONFIG_DIR|~/.claude/skills'), at('~/.agents/skills')]; own = [p for _, p in found() if p]
    for h in [p.parent for p in own if p.parent.name in ('hermes', '.hermes')]: own += [q / 'skills' for q in sorted(h.glob('profiles/*')) if any((q / f).exists() for f in ('config.yaml', '.env', 'SOUL.md'))]  # each profile of Hermes sees only its own
    return list(dict.fromkeys(both + own))
def ours(f):  # is this the guide of pc, and not something that somebody else has called the same?
    try: t = f.read_text('utf-8')
    except (OSError, UnicodeDecodeError): return False
    return '# Using this computer' in t and '`pc`' in t
def plain(t): import re; return re.sub(r'(\n## Done on this computer before\n).*', r'\1', t.replace('\r\n', '\n'), flags=re.S)  # without what is told there about the jobs of this computer
def put(guide):  # the guide into every place where it is missing or older, the same page for all of them. -> the folders where something was changed
    new = pathlib.Path(guide).read_text('utf-8'); done = []
    for d in places():
        f = d / NAME / 'SKILL.md'
        try:
            if not f.exists() or plain(f.read_text('utf-8')) != plain(new): f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes(new.encode('utf-8')); done.append(d)
            gone(d / OLD)
        except (OSError, UnicodeDecodeError) as e: print(f'(not in {d}: {e})', file=sys.stderr)
    return done
def gone(d):  # one folder of the guide, if there is nothing in it but the guide
    f = d / 'SKILL.md'
    if not ours(f): return False
    f.unlink()
    try: d.rmdir()
    except OSError: pass
    return True
def off(): return [d for d in dict.fromkeys(places() + [at(own) for _, _, own in AGENTS if own]) for n in (NAME, OLD) if gone(d / n)]
def said(quick=False):  # for pc agents, and the last words of the installer. QUICK: pc task finds Claude Code to think with
    rows = found(); short = lambda p: str(p).replace(str(pathlib.Path.home()), '~').replace('\\', '/'); lies = lambda p: ours(p / NAME / 'SKILL.md')
    out = [f'{len(rows)} agents on this computer that pc knows:'] + [f'  {n:32} ' + (lambda p: ('guide in ' if lies(p) else 'NO GUIDE in ') + short(p))(own or at('~/.agents/skills')) for n, own in rows]
    if WIN and any(n == 'Antigravity' for n, _ in rows) and not (pathlib.Path(os.environ.get('PC_HOME') or '~/.pc').expanduser() / 'hidden').exists(): out.append('  Antigravity keeps its commands on a desktop that nobody sees. It can use your windows once you have typed this in a terminal of your own: ~/.pc/bin/pc hidden on')
    return '\n'.join(out + ['Any other agent that reads ~/.agents/skills or ~/.claude/skills finds it as well. Some keep their commands in a sandbox, from where no window can be seen: https://github.com/Neoo-Blue/agent-computer/blob/main/docs/agents.md tells the person what they can allow',
        'For an agent that was open before the installation, also the one that has just done it. It needs no new start, and nothing has to be read or tried first: ' + ('one call does a whole job: ~/.pc/bin/pc task "the job, in the words of the person"' if quick else '~/.pc/bin/pc guide prints how a job is done')])
