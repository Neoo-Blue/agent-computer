"""The new core knows no program, no website and no kind of game by name, and nothing in it does something else because of what a window is called. Reads the files, runs nothing."""
import ast, io, pathlib, re, sys, tokenize
NAMES = set('''winword excel powerpnt powerpoint outlook onenote msaccess mspub visio libreoffice openoffice soffice gnumeric notepad wordpad mspaint pinta photoshop illustrator acrobat gimp krita inkscape
 blender freecad cura prusaslicer autocad godot explorer chrome msedge firefox mozilla brave vivaldi safari chromium electron thunderbird vscode codium audacity vlc spotify itunes kdenlive slack discord telegram
 whatsapp wechat skype obsidian evernote figma canva photopea excalidraw filezilla putty keepass steam regedit taskmgr mmc conhost windowsterminal xterm konsole nautilus thunar dolphin nemo textedit autohotkey tclsh
 opusapp wwg xlmain pptframeclass paneclassdc mdiclass omain netui nuidialog bosa msocommandbar cabinetwclass widgetwin scintilla sunawt gdkwindow customcolorgrid
 google youtube facebook instagram tiktok twitter linkedin pinterest reddit quora wikipedia amazon ebay github gitlab gmail dropbox onedrive icloud duckduckgo bing taobao alipay
 tetris tetromino pong breakout arkanoid solitaire freecell minesweeper sudoku chess checkers reversi mahjong pacman doom quake minecraft roblox asteroids invaders shooter platformer roguelike dinosaur racer paddle'''.split())
PROSE = {'Word', 'Access', 'Paint', 'Edge', 'Teams', 'Zoom', 'Opera', 'Finder', 'Snake', 'Runner'}  # words of every day too: they count only with a capital in the middle of a text
OTHER = re.compile(r'(?i)\b[\w-]+\.(?:exe|msc|cpl)\b|\b(?:[a-z0-9-]+\.)+(?:com|org|net|io|tv|gg)\b|微信|钉钉|抖音|淘宝|支付宝|俄罗斯方块|贪吃蛇|扫雷|象棋|数独|打砖块')
MAY = {'pc_eyes', 'pc_hands', 'pc_live', 'pc_lanes', 'pc_look', 'pc_show', 'pc_shell'}  # of the old files only these. And pc_shell, which knows the commands of a shell by name
SYSTEM = {'#32768', '#32770', 'Shell_TrayWnd', 'Progman', 'WorkerW'}  # windows of Windows itself. Whoever adds one writes down why
ASKS = re.compile(r"\bcls\(|_class\(|_program\(|\bwho\(|file_of\(|(?:\[|\.get\()'(?:cls|aid|app_name|url|title)'")
def said(s): return [w for w in re.findall(r'[a-z]+', re.sub(r'(?<=[a-z])(?=[A-Z])', ' ', s).lower()) if w in NAMES] + [m[0] for m in OTHER.finditer(s)] + [m for m in re.findall(r'(?<=[a-z,] )([A-Z][a-z]+)\b', s) if m in PROSE]
def names(src, new=()):  # of a Python file: [(line, the name, why it counts)]. Identifiers, texts, comments, imports, and every place that asks what a window is called
    out = {(t.start[0], w, 'comment') for t in tokenize.generate_tokens(io.StringIO(src).readline) if t.type == tokenize.COMMENT for w in said(t.string)}
    for n in ast.walk(ast.parse(src)):
        l = getattr(n, 'lineno', 0); out |= {(l, w, 'text or identifier') for x in (getattr(n, k, None) for k in ('id', 'attr', 'name', 'arg', 'asname', 'value')) if isinstance(x, (str, bytes)) for w in said(x if isinstance(x, str) else x.decode('latin-1'))}
        for m in [n.module or ''] if isinstance(n, ast.ImportFrom) else [x.name for x in n.names] if isinstance(n, ast.Import) else []:
            if m.split('.')[0].startswith('pc') and m not in MAY | set(new): out.add((l, m, 'an old file full of names'))
        side = [n.left, *n.comparators] if isinstance(n, ast.Compare) else [n.func.value, *n.args] if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in ('startswith', 'endswith', 'match', 'search', 'fullmatch') else []
        k = {c.value for x in side for c in ast.walk(x) if isinstance(c, ast.Constant) and isinstance(c.value, str) and len(c.value) > 1} - {'cls', 'aid', 'app_name', 'url', 'title'} - SYSTEM
        if k and any(ASKS.search(ast.unparse(x)) for x in side): out.add((l, ', '.join(sorted(k))[:50], 'does something else because of what a window is called'))
    return sorted(out)
def check(files):  # texts for the model (.md, .txt, .json) count as well
    new = [pathlib.Path(f).stem for f in files]; bad = [(pathlib.Path(f).name, *x) for f in files for t in [pathlib.Path(f).read_text('utf-8')] for x in (names(t, new) if f.endswith('.py') else [(i, w, 'text') for i, r in enumerate(t.split('\n'), 1) for w in said(r)])]
    print('\n'.join('%s:%d: %s   <- %s' % b for b in bad) or 'no names'); return not bad
if __name__ == '__main__':
    assert {x[0] for x in names("a = 'excel'\nis_chrome = 1\nif w['cls'] == 'Foo': pass\nimport pc_tips\n# as in Word\nb = 'https://example.com'\nc = b'gimp xcf'\n")} == {1, 2, 3, 4, 5, 6, 7}, 'it finds nothing, so it proves nothing'
    here = pathlib.Path(__file__).resolve().parent.parent; sys.exit(not check(sys.argv[1:] or [str(here / f'{n}.py') for n in ('pc_task', 'pc_orders', 'pc_think', 'pc_react', 'pc_ways', 'pc_world', 'pc_asks', 'pc_wish', 'pc_view', 'pc_extra')]))
