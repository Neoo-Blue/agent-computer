"""pc_past.py: what stands before a program or a game when it starts: a word of welcome, a choice of colours, a tip, a title picture, "press space to start". One way past all of it, told by the words that stand there and never by the name of the program.
It goes on, and it never agrees: no terms are accepted, nobody is signed in, nothing is bought, no field is filled in, and what is ticked beforehand to send something about the person is unticked first. Where only that would lead on, it stops and says so.
Nothing in here touches the computer: it is told what is to be seen, and says what a person would do next"""
import difflib, re

bare = lambda s: re.sub(r'\s+', ' ', re.sub(r'\s*[(\uff08][&_]?\w[)\uff09]', '', str(s or '').replace('&', '').replace('\u2019', "'"))).strip(' .\u2026!:;>\u00bb\u2192\u25b6*"').lower()

# ---- a window with controls
TERMS = re.compile(r"\b(licen[cs]e|user|service) agreement\b|\bterms (of|and)\b|\beula\b|\b(agree|accept)\w*\b.{0,60}\b(terms|licen[cs]e|conditions|agreement|policy)\b|\bby (clicking|continuing|using|pressing|selecting|choosing|installing)\b|lizenzvereinbarung|nutzungsbedingungen|conditions (d'utilisation|g\u00e9n\u00e9rales)|contrat de licence|t\u00e9rminos (y|de)|acuerdo de licencia|termini (e|di)|\u8bb8\u53ef\u534f\u8bae|\u670d\u52a1\u6761\u6b3e|\u7528\u6237\u534f\u8bae|\u4f7f\u7528\u6761\u6b3e|\u5229\u7528\u898f\u7d04", re.I)
WEIGHS = re.compile(r"\b(unsaved|save (the |your )?changes|will be lost|lose|delete|remove|erase|overwrite|replace|discard|format|pay|payment|purchase|buy|(place|your) order|price|password|passwort|administrator|root|recover(y)?)\b|\u672a\u4fdd\u5b58|\u4e22\u5931|\u5220\u9664|\u8986\u76d6|\u652f\u4ed8|\u8d2d\u4e70|\u5bc6\u7801|\u7ba1\u7406\u5458", re.I)  # there somebody has to think
GIVES = re.compile(r"\b(agree|accept|consent|allow|buy|purchase|order|subscribe|upgrade|pay|donate|register|sign ?(in|up)|log ?in|create (an |your )?account|activate|install|download|send|share|enable|turn on|connect|yes)\b|zustimm|akzeptier|annehmen|accepter|aceptar|accett|\u540c\u610f|\u63a5\u53d7|\u5141\u8bb8|\u8d2d\u4e70|\u6ce8\u518c|\u767b\u5f55|\u6fc0\u6d3b|\u5b89\u88c5|\u53d1\u9001", re.I)
TELLS = re.compile(r"\b(send|share|report(s|ing)?|statistics?|telemetry|usage|analytics|crash|anonym\w*|metadata|collect\w*|improve|newsletter|e-?mails?|personal|diagnos\w*|offers?|tracking)\b|senden|statistik|envoyer|enviar|\u53d1\u9001|\u7edf\u8ba1|\u6536\u96c6|\u5206\u4eab|\u9065\u6d4b", re.I)  # ticked beforehand, and something about the person goes out
WELCOME = re.compile(r"\b(welcome|first (start|run|time|launch)|quick ?(setup|start)|set ?up|getting started|get started|start (page|screen|cent(er|re))|tips?|did you know|what'?s new|introduc\w*|tour|wizard|assistant|configur\w*|personali[sz]e|choose (a|your)|appearance|theme)\b|willkommen|einrichtung|bienvenue|bienvenid|benvenut|\u6b22\u8fce|\u9996\u6b21|\u5411\u5bfc|\u8bbe\u7f6e", re.I)
OUT = re.compile(r"\b(stop|quit|exit|abort|cancel|back|previous|restart|uninstall|delete|remove|reset|clear|import|browse|open|load|more|learn|help|website|forum|report|debug|backtrace|donate|details?)\b|abbrechen|zur\u00fcck|beenden|annuler|quitter|cancelar|salir|\u53d6\u6d88|\u9000\u51fa|\u4e0a\u4e00\u6b65|\u8fd4\u56de", re.I)
LATER = ('not now', 'maybe later', 'remind me later', 'ask me later', 'later', 'skip', 'skip for now', 'skip setup', 'skip tour', 'skip intro', 'no thanks', 'no, thanks', 'without an account', 'stay offline', 'work offline', 'sp\u00e4ter', '\u00fcberspringen', 'plus tard', 'passer', 'ignorer', 'm\u00e1s tarde', 'omitir', 'dopo', 'salta', '\u8df3\u8fc7', '\u4ee5\u540e\u518d\u8bf4', '\u7a0d\u540e', '\u6682\u4e0d', '\u4e0d\u7528\u4e86', '\u30b9\u30ad\u30c3\u30d7')
ON = {**dict.fromkeys(LATER, 10), **{w: 9 for w in ('continue', 'next', 'go on', 'proceed', 'weiter', 'fortfahren', 'continuer', 'suivant', 'continuar', 'siguiente', 'avanti', 'continua', '\u7ee7\u7eed', '\u4e0b\u4e00\u6b65', '\u6b21\u3078', '\u7d9a\u884c')}, **{w: 8 for w in ('got it', 'i understand', 'understood', 'done', 'finish', 'thanks', 'thank you', 'ok, got it', 'verstanden', 'fertig', 'terminer', 'compris', 'entendido', 'finalizar', 'fine', '\u77e5\u9053\u4e86', '\u5b8c\u6210', '\u6211\u77e5\u9053\u4e86')}, **{w: 7 for w in ('ok', 'okay', 'ignore', 'dismiss', 'close', 'schlie\u00dfen', 'fermer', 'cerrar', 'chiudi', '\u786e\u5b9a', '\u5173\u95ed', '\u9589\u3058\u308b')}}
ON_FIRST = {'get started': 9, "let's go": 9, "let's get started": 9, 'start using': 9, 'start': 8, 'begin': 8, 'save': 6, 'apply': 6, 'new document': 5, 'new': 5, 'blank': 5, 'blank document': 5, 'empty project': 5, 'new project': 4, 'los geht\'s': 9, 'commencer': 9, 'comenzar': 9, 'empezar': 9, '\u5f00\u59cb': 9, '\u5f00\u59cb\u4f7f\u7528': 9}  # these only in a window that says welcome: "Start" in the window of the program itself may write over a disk
FRAME = {'close', 'minimize', 'maximize', 'restore', 'system'}

def leads_on(title, items, alone=False):
    """The button that leads past this window. ITEMS: its controls as {name, role, states}. ALONE: the program shows nothing else yet, so what closes this window may end it. ->
    (button or None, [boxes to be unticked before], why not)"""
    said = ' . '.join([str(title or ''), *(str(c.get('name') or '') for c in items)]); states = lambda c: c.get('states') or []; able = [c for c in items if c.get('name') and 'disabled' not in states(c) and 'offscreen' not in states(c)]
    fields = [c for c in items if c['role'] in ('textfield', 'searchfield', 'textarea', 'spinbutton', 'incrementor') and 'readonly' not in states(c)]; first = bool(WELCOME.search(said)); best = []
    for i, c in enumerate(able):
        if c['role'] not in ('button', 'link', 'splitbutton', 'switch'): continue
        s = bare(c['name']); n = ON.get(s) or first and ON_FIRST.get(s) or 0
        if not n and len(s) < 40 and not OUT.search(s): n = max([v - 1.5 for k, v in {**ON, **(ON_FIRST if first else {})}.items() if k.isascii() and len(k) > 3 and re.match(re.escape(k) + r'\b', s) and k not in ('close', 'ignore', 'done', 'save', 'apply', 'new')], default=0)  # "Continue to ..", "Start using .."
        if not n or GIVES.search(s) or s == 'close' and (alone or c.get('part')): continue
        best.append((n + .5 * ('focused' in states(c) or 'default' in states(c)) - .4 * (c['role'] == 'link'), i, c))
    top = max(best, key=lambda b: b[:2])[2] if best else None; soft = top is not None and bare(top['name']) in LATER
    if not soft and TERMS.search(said): return None, [], 'it asks to agree to its terms: that is for the person to decide'
    if not soft and fields: return None, [], 'it asks for something to be filled in'
    if not soft and WEIGHS.search(said): return None, [], 'it asks something that matters'
    if not top:
        one = [c for c in able if c['role'] == 'button']
        if len(one) != 1 or bare(one[0]['name']) in FRAME or re.search(r'\bstart\b', one[0]['name'], re.I) or GIVES.search(one[0]['name']) or OUT.search(one[0]['name']): return None, [], 'no button in it plainly leads on'
        top = one[0]  # in whatever language: there is nothing else to choose
    return top, [c for c in able if c['role'] in ('checkbox', 'switch') and 'checked' in states(c) and TELLS.search(c['name'])], ''

# ---- a picture with words on it: the title of a game
WORDS = set('start starts new game games none play playing begin continue resume story arcade normal quick single player players one two three solo easy medium hard beginner classic level levels skip ok yes no next local campaign adventure mission puzzle practice training press hit push space spacebar enter return key keys any button fire click mouse left anywhere quit exit options option setup settings config configure configuration preferences help about credits score scores highscore highscores hiscore hiscores high load save info news connect server client host join network online multiplayer editor leave controls control graphics audio sound music fullscreen screen resolution edit define joystick name hall fame top version copyright custom create creator demo tutorial instructions to the a against computer versus cooperative tactic time lives points bonus ready go get set let lets attack fight battle race tour championship tennis last your turn hint undo redo pause paused statistics language profile user change select choose difficulty mode freeplay survival endless same came home menu main back rank date records record serve ball direction arrow'.split())
BAD = re.compile(r"\b(quit|exit|options?|setup|settings?|config\w*|preferences|help|about|credits|scores?|highscores?|hiscores?|load|save|info|news|connect|server|client|host|join|network|online|multiplayer|editor|leave|controls?|graphics|audio|sound|music|fullscreen|resolution|edit|define|joystick|name|hall|fame|version|copyright|custom|creator?|statistics|language|profile|user|undo|redo|pause[d]?|records?|rank|two|three|2|3|4|players|last|again|back|demo|tutorial|instructions|versus|vs|duel|restart)\b")
NUMB = str.maketrans('1|!05', 'lllos')
def read_right(line):  # what the reader of pictures has mistaken: P1ay, START CAME, Piayer. Each word goes to the one it is nearest to, of those that stand in titles
    out = []
    for w in re.findall(r"[^\W_]+(?:'[a-z]+)?|[^\w\s]", line.lower().replace('\u2019', "'")):
        q = w.replace("'", ''); m = q if q in WORDS or q.isdigit() or len(q) < 3 else next((x for x in (q.translate(NUMB), q.translate(NUMB).replace('l', 'i')) if x in WORDS), None) or next(iter(difflib.get_close_matches(q.translate(NUMB), WORDS, 1, .8 if len(q) > 4 else .74)), q)
        out.append(m)
    return ' '.join(out)
KEY = r'(?P<key>space ?bar|space|enter|return|any key|any button|a key|fire|f ?\d{1,2}|direction keys?|arrow keys?|cursor keys?|[a-z0-9])'
GO = r'(start|begin|play|continue|new game|go|serve|launch|fire|single player|one player|1 player|skip)'
TOLD = [re.compile(r'\b(press|hit|push|tap|use|strike)\b[^a-z0-9]*(the |a |any of )?(your )?(" ?|\' ?|< ?|\[ ?)?' + KEY + r'\b.{0,16}?\b(to|for)\b.{0,14}?\b' + GO + r'\b'), re.compile(r'^\W*' + KEY + r' ?(key|bar)?\W* (to|for)\W* ' + GO + r'\b'), re.compile(r'^\W*(?P<key>[a-z0-9]|f ?\d{1,2})\W* ?[-=:)\]]\W* (the |a )?(new game|start|play|begin|single player|one player|1 player)\b'), re.compile(r'\b' + GO + r'\W+(press|hit|push)\W+(the )?' + KEY + r'\b')]
HAND = re.compile(r'\b(click|mouse button|left button|tap)\b.{0,30}?\b(to|for)\b.{0,12}?\b' + GO + r'\b|\bclick (here|anywhere)\b')
def said_keys(k): k = re.sub(r'\s+', '', k); return {'spacebar': 'space', 'return': 'enter', 'anykey': 'space', 'akey': 'space', 'anybutton': 'space', 'fire': 'space'}.get(k, 'up' if k.endswith(('key', 'keys')) else k)
def worth(s):  # how much a line of a title looks like the way into the game. S: as read_right gives it
    q = re.sub(r"[^\w\s\u00d7]", ' ', s); q = ' '.join(q.split()); n = len(q.split())
    if not q or n > 5 or s.rstrip().endswith('?'): return 0
    if m := re.fullmatch(r'(\d+) ?[x\u00d7] ?(\d+)', q): return 5 - min(int(m[1]) * int(m[2]), 9999) / 1e4  # the smallest board
    if re.search(r'\b(one|1|single) player\b|^solo\b|^one$|\bsingle game\b', q) and not re.search(r'\b(two|2|network|editor)\b', q): return 9.2 if n < 4 else 7
    if BAD.search(q): return 0
    for p, v in ((r'(start |begin |play )?(a |the )?new game|start (the |a )?game|play (the |a )?game|begin game|lets play|start new', 10), (r'start\b.*|begin\b.*', 9.5), (r'play( \w+){0,2}|new', 9), (r'(\w+ )?(normal|quick|arcade|classic|local|story|easy) game|new \w+ game', 8), (r'continue( \w+)?|resume', 6.5), (r'story|campaign|adventure|arcade|classic|local', 7), (r'skip( \w+)?', 6), (r'(very )?easy|beginner|normal', 5), (r'ok|yes|go|next|enter|ready|attack|fight|battle|race', 5), (r'(level|stage|mission|world|puzzle) (1|one)', 4), (r'game|file', 3.6)):
        if re.fullmatch(p, q): return v
    return 0
HUD = re.compile(r'\b(score|lives|lines|time left|level|points|moves|removed)\b\W*\d')
def begins(lines, size, done=()):
    """What a person would do in front of this title: [(how good, 'key' or 'click', which key or where, the words that say so)], the best first. LINES: [(text, (left, top, right, bottom))]. DONE: what was tried on this very picture and changed nothing"""
    out = []; tall = sorted(b[3] - b[1] for _, b in lines) or [1]; mid_ = tall[len(tall) // 2]; runs = any(HUD.search(t.lower()) for t, _ in lines)  # it is counting already: "next" and "easy" are signs now, not buttons
    for t, b in lines:
        s = read_right(t); at = (b[0] + b[2]) // 2, (b[1] + b[3]) // 2
        if m := next((m for r in TOLD if (m := r.search(s))), None): out.append((12, 'key', said_keys(m['key']), t)); continue
        if HAND.search(s): out.append((11.5, 'click', (size[0] // 2, size[1] // 2) if len(t) > 40 or b[1] > .9 * size[1] else at, t)); continue
        if n := worth(s) - 3 * (runs and not re.search(r'\b(new|start|play)\b', s)): n > 0 and out.append((n + .3 * (b[3] - b[1] > 1.3 * mid_) - .5 * (b[1] < .05 * size[1]), 'click', at, t))
    out.sort(key=lambda x: -x[0]); return [x for x in out if (x[1], x[2]) not in done and (x[1], x[3]) not in done]
BLIND = [('click', None), ('key', 'enter'), ('key', 'space'), ('key', 'f2'), ('key', 'ctrl+n'), ('key', '1')]  # when no word says anything: what most games begin with. None: the middle

if __name__ == '__main__':
    b = lambda n, r='button', *s: {'name': n, 'role': r, 'states': list(s)}; go = lambda t, *i, **k: (lambda x: (x[0] and x[0]['name'], [u['name'] for u in x[1]], x[2]))(leads_on(t, list(i), **k))
    assert go('Privacy and Network Access Policy', b('In order to protect your privacy VLC is able to automatically retrieve information. The developers require your express consent', 'statictext'), b('Allow metadata network access', 'checkbox', 'checked'), b('Continue', 'button', 'focused')) == ('Continue', ['Allow metadata network access'], '')
    assert go('audacity', b('An assertion failed!', 'statictext'), b('Stop'), b('Continue'), b('Show this dialog the next time', 'checkbox', 'checked'), alone=True)[:2] == ('Continue', [])
    assert go('Welcome to FileZilla', b('Asking questions in the FileZilla Forums'), b('Further documentation'), b('OK'))[0] == 'OK'
    assert go('Inkscape 1.1', b('Quick Setup', 'tab'), b('Set to dark theme', 'switch'), b('light', 'combobox'), b('Save'), alone=True)[0] == 'Save'
    assert go('Setup', b('By clicking Next you accept the terms of the licence', 'statictext'), b('Next'))[0] is None and go('Setup', b('Licence Agreement', 'statictext'), b('I Agree'), b('Cancel'))[0] is None
    assert go('Sign in', b('E-mail', 'textfield'), b('Sign in'), b('Skip for now'))[0] == 'Skip for now' and go('Sign in', b('E-mail', 'textfield'), b('Next'))[0] is None
    assert go('Rufus', b('Device', 'statictext'), b('START'), b('CLOSE'), alone=True)[0] is None and go('Recovery', b('Recover unsaved work?', 'statictext'), b('OK'))[0] is None and go('x', b('Zamknij to okno'))[0] == 'Zamknij to okno'
    f = lambda *l: (lambda o: o and o[0][1:3])(begins([(t, (10, 50 + 30 * i, 110, 70 + 30 * i)) for i, t in enumerate(l)], (400, 300)))
    assert f('SPACE to start, Escape to quit') == ('key', 'space') and f('Press any of your direction keys to start!') == ('key', 'up') and f('- single player', 'Quit') and f('S - single player') == ('key', 's') and f('Press "F2" to begin') == ('key', 'f2')
    assert f('LEVEL CREATOR', 'START CAME', 'SETUP') == ('click', (60, 90)) and f('Options', 'P1ay', 'Exit') == ('click', (60, 90)) and f('Name', 'Score', 'Quit') == [] and f('30 \u00d7 16', '8 \u00d7 8') == ('click', (60, 90)) and f('Press Space to fire the ball') == ('key', 'space') and f('PRESS THE LEFT MOUSE BUTTON TO SERVE THE BALL.')[0] == 'click'
    print('all right')
