"""What the person is asked before it is done: whatever pays, sends, deletes, gives a right away or starts a strange program. Which words count and how the question looks is decided by pc (risk,
permit, ask). In here stands what an order is about to press, whichever way: by its name, by a place in the picture, with a key, at the end of a pull. It is asked about by that name, at the
moment when it is pressed.

A small program (pc_react) asks nobody: where such a thing stands it ends, and says that this needs an order."""
import os, re, time
import pc_lanes as L
from pc_task import Thing, Wrong, plain

PRESSED = ('button', 'link', 'entry', 'tab', 'box', 'choice', 'item')
GRANTS = re.compile(r'\b(allow|grant|authori[sz]e|permit|give (access|control|permission)|trust|install|run anyway|run as administrator|run this (file|program|app|software|script)|enable (content|macros)|zulassen|erlauben|gewähren|installieren|vertrauen|autoriser|accorder|installer|permitir|autorizar|conceder|instalar|consenti|autorizza|installa)\b'
                    r'|разрешить|установить|доверять|允许|授权|授予|信任|安装|允許|授權|安裝|許可|インストール|信頼|허용|설치|신뢰', re.I)
REFUSES = re.compile(r'\b(don.?t|do not|not|never|no|without|cancel|nicht|nie|kein\w*|ne|pas|non|nunca|não|mai|не|нет)\b|不|别|勿|取消|拒|禁', re.I)
AFTER = re.compile(r'\s*(しない|しません|하지|안| cent(er|re)\b)', re.I)                         # where the no stands behind the word. And a Trust Center is a place
YES = re.compile(r'(yes|ok|always|download|ja|immer|oui|toujours|sí|si|siempre|sì|sempre|sim)\b|是(?!否)|好|总是|始终|下载|はい|常に|예|항상', re.I)   # with this in front it is no title: Yes, allow. Download and install
AGREES = re.compile(r'(i )?(accept|agree|run|enable|turn on)\b|akzeptieren|zustimmen|ausführen|accepter|exécuter|aceptar|ejecutar|accett|esegui|aceitar|executar|принять|запустить|同意|接受|运行|執行|実行|동의|수락|실행', re.I)   # beside the plain ones of pc (yes, ok, continue)
THROWS = re.compile(r'delet|remov|eras|uninstall|empty|lösch|entfern|deinstall|supprim|effac|désinstall|elimin|borrar|quitar|desinstal|exclu|apag|rimuov|cancell|disinstall|удал|очист|删除|刪除|移除|清空|卸载|削除|삭제|제거', re.I)   # what takes something away
ALSO = re.compile(r'\b(move to (the )?(trash|(recycle )?bin)|place (a |my |your )?bid|deinstallieren|désinstaller|desinstalar|disinstalla|papierkorb leeren|in den papierkorb|(vider|vers|à) la corbeille|(vaciar|a) la papelera|svuota (il )?cestino|veröffentlichen|kostenpflichtig \w+en|zur kasse|abonnieren|abbestellen|(complete|confirm|finish) (your |my |the )?(booking|reservation)|(passer|valider|confirmer|finaliser) (la |ma |votre )?commande|(realizar|tramitar|confirmar|finalizar) (el |mi |su |tu )?(pedido|compra|reserva)|(effettua|conferma|completa) (l.)?(il |la )?(ordine|acquisto|prenotazione))\b|确认订单|確認訂單|^(beitrag |jetzt )?posten$|(移|放|扔|丢)\S{0,3}(回收站|废纸篓|垃圾桶|垃圾箱)|提交订单|提交訂單|去结算|去結算|立即抢购|(?<!已)发表|(?<!已)發表|^(立即)?(订阅|訂閱)$', re.I)   # the same as the words of pc, where it knows them only in another language
TELLS = re.compile(r'(how|why|what|when|where|wie|warum|wann|comment|pourquoi|cómo|come|perché|как|почему)\b|如何|怎么|怎樣|怎样|为什么|為什麼', re.I)   # it explains something
SEEKS = re.compile(r'search|find|filter|such|recherch|busc|cerca|поиск|搜|查找|検索|검색', re.I)
ENDS = 'exe com scr msi msix appx bat cmd vbs vbe js jse wsf hta jar py pyw'.split(); RUNS = re.compile(rf'\.({"|".join(ENDS)})$', re.I)
SHELL = re.compile(r'\b(terminal|console|shell|command line|eingabeaufforderung)\b|终端|控制台|命令行|ターミナル|터미널', re.I)   # a terminal inside another program, an editor for example, is a field that is called so
COMMAND = re.compile(r'(?<![\w.\\-])(rm|ri|scp|destroy|truncate|drop\s+(?:table|database|schema|view|index|user)|restart-computer|del|delete|remove|purge|prune|upgrade|msiexec|add-appx\w*|erase|rd|rmdir|unlink|shred|format|mkfs\S*|dd|shutdown|clear-(?!host\b)\w+|remove-\w+|uninstall-\w+|send-\w+|stop-\w+|iex|invoke-expression|runas|sudo|push|publish|install|uninstall)(?![\w.-])|/quiet\b|(?<!\S)--?delete\b|\bgit\s+(clean|reset\s+--hard|branch\s+-D|stash\s+drop)\b|(?<!\S)--unregister\b|\bnet\s+user\s.*/add\b|\bicacls\s.*/grant\b|\bset-executionpolicy\b|(?<!\S)/(mir|purge)\b|\bcurl\s.*(?<!\S)(-F|-T|--upload-file|--form)\b|\bp?npm\s+i\b|\|\s*(ba|z)?sh\b', re.I)   # what deletes, sends or installs when it is a command

class Asks:
    """A part of the World (pc_world), which has the windows, the eyes, the hands and pc."""
    asked = 0.0        # so many seconds the person was asked
    yes = None         # (what they said yes to, when): it holds until that was really pressed, for our question may have closed the menu in which it stood
    denied = ()        # {what they have said no to, or not answered: what was told then}
    boxes = {}         # {window: [(where, name)]}: the questions that are drawn into it, as pages do it
    job = typed_ = ''  # what the person has ordered, and what was typed since the last return key

    def question(s, w, name, things):
        """What is asked where this button stands, '' when it answers no question. The question may have a window of its own, or be drawn into a page."""
        there = things(); t = next((t for t in there if t.name == name), None); own = w.kind == 'dialog'
        if own and not any(x.role == 'text' for x in there): there = [*there, *s.written(w, there)]   # it tells nothing of what it asks: then that is read off its picture
        box = (w.box, s.raw[w.id]['title']) if own else min((b for b in s.boxes.get(w.id, ()) if t and s.within(t.box, b[0])), key=lambda b: b[0][2] * b[0][3], default=None)
        return f'{box[1]} ' + ' '.join(t.name for t in there if t.role == 'text' and not any(x.role != 'text' and plain(x.name) == plain(t.name) for x in there) and (own or s.within(t.box, box[0])))[:300] if box else ''
    @staticmethod
    def whole(there):
        """What a page says that is nothing but a question: there is little to press on it, and one thing refuses. So a sign-in asks whether a stranger may read and change what is yours, with a Continue below it. Else ''."""
        return ' '.join(t.name for t in there if t.role == 'text')[:900] if sum(t.role in PRESSED for t in there) < 13 and any(t.role in ('button', 'link') and REFUSES.match(t.name) for t in there) else ''
    @staticmethod
    def called(name, role):
        """Is this only what something is called: a page of a window, a file, a message, a hit of a search? To open it does nothing of what its name says."""
        return role == 'tab' or role in ('item', 'row', 'cell', 'link') and bool(TELLS.match(name)) or role in ('item', 'row', 'cell') and (len(name) > 40 or len(name.split()) > 5 or '@' not in name and bool(re.search(r'\w\.(?!(com|org|net|info|shop|store|app)$)[a-z]\w{1,4}$', name, re.I)))
    def risk(s, r, name):
        """What pays, buys, sends, publishes or deletes, by the words of pc and those that it lacks."""
        return s.P.risk(r, name) or ALSO.search(r['title'] if s.P.clean(name) in s.P.PLAIN else name)
    def grants(s, name, asks='', role=''):
        """Does pressing this give a right away, or install something? By its own words, unless they refuse it or are only the title of something: a hit of a search, a file. And in a question that speaks of a right, by whatever agrees to it."""
        if 'cookie' in f'{name} {asks}'.lower(): return False
        m = GRANTS.search(name)
        if m and (REFUSES.search(name[:m.start()]) or AFTER.match(name, m.end())): return False
        title = m and s.called(name, role) or m and role in ('link', 'item', 'tab', 'row', 'cell', 'text', 'picture') and (m.start() > 0 and not (role in ('text', 'picture') and (YES.match(name) or AGREES.match(name))) or len(name.split()) > (6 if role in ('text', 'picture') else 3) or len(name) > 40)
        return bool(m and not title or asks and (s.P.clean(name) in s.P.PLAIN or AGREES.match(name)) and GRANTS.search(asks))
    def allowed(s, w, name, things=list, role=''):
        """'' when this may be pressed, else why not. A bare Yes or OK says nothing by itself: there the question counts that it answers."""
        P = s.P; name = name or ''; r = s.raw[w.id]; have = []; once = lambda: have or (have.extend(things()), have)[1]; bare = P.clean(name) in P.PLAIN or AGREES.match(name); asks = s.question(w, name, once) if bare else ''
        if asks: r = {**r, 'title': asks}
        risk = s.risk(r, name)
        if bare and not asks and not risk and s.pages.get(w.id) and (asks := s.whole(once())): r = {**r, 'title': asks}
        if not risk and not s.grants(name, asks, role): return ''
        P.SENT[0] = True; this = P.short(r), plain(name), asks; t = time.perf_counter()   # from here on nothing is done a second time by itself
        if this in s.denied: return s.denied[this]
        if P.YOLO.exists() or s.yes and s.yes[0] == this and t - s.yes[1] < 60: return ''
        print(f'        (you are asked about "{name[:80]}")', flush=True)
        try:
            P.ONCE.clear(); P.wanted()
            if P.risk(r, name) and risk: P.permit(r, name)
            else: s.want(f'The AI wants to press "{name[:80]}" in {P.short(r)}.\n\n{r["title"][:160]}', 'Just once', f'"{name}" was not pressed', w)
            s.yes = this, time.perf_counter()
        except (P.Fail, Wrong) as e:
            no = f'the person was asked about "{name}" and has not answered, so it was not done. Do not ask again: stop, and tell them what is ready' if isinstance(e, P.Fail) and getattr(P.ask, 'silent', False) else str(e)
            if getattr(e, 'code', '') != 'STALE_REF': s.denied = {**dict(s.denied), this: no}   # it is not asked again
            return no
        finally: s.asked += (d := time.perf_counter() - t) * (d > .5) * bool(risk and P.risk(r, name))
        return ''
    def want(s, question, yes, instead, w=None):
        """A question of our own. Raises Wrong when the answer is no, or when there is none."""
        P = s.P
        if P.YOLO.exists(): return
        if question in s.denied: raise Wrong(s.denied[question])
        t = time.perf_counter()
        if w: P.ASKED[w.id] = L.me()
        try: a = P.ask(question, yes)
        finally: s.asked += time.perf_counter() - t; w and P.ASKED.pop(w.id, None)
        if a != yes:
            no = ('the person was asked and has not answered: ' if getattr(P.ask, 'silent', False) else 'the person did not allow it: ') + instead + '. Do not ask again, and do not look for another way: stop, and tell them what is ready'
            s.denied = {**dict(s.denied), question: no}; raise Wrong(no)

    # ---- with the mouse
    def near(s, w, x, y):
        """What is written around a place, in points of the screen: as far as pc looks as well before it presses there (beside)."""
        P = s.P; z = P.unit(s.raw[w.id]); l, t = int(max(w.box[0], x - 130 * z)), int(max(w.box[1], y - 30 * z)); b, h = int(min(260 * z, w.box[0] + w.box[2] - l)), int(min(60 * z, w.box[1] + w.box[3] - t))
        try: return [q['name'] for q in P.words(P.piece(l, t, b, h)) if not q.get('part') and len(q['name']) < 60 and abs(q['at'][0] + l - x) < 90 * z and abs(q['at'][1] + t - y) < 22 * z] if b > 8 and h > 8 else []
        except P.Fail: return []
    def met(s, w, spot):
        """[(name, kind)] of what a press there meets. What the program tells by name is that itself. A place, words that were only read, a thing without a name: the control that lies there, and what is written around it."""
        if spot.role != 'place' and spot.name and not spot.read: return [(spot.name, spot.role)] if spot.role in PRESSED or spot.role in ('text', 'picture', 'cell', 'row') and len(spot.name) < 60 else []   # a click into the field Post code sends nothing by post
        x, y = s.place(w, spot.box) if spot.role == 'place' else (spot.box[0] + spot.box[2] // 2, spot.box[1] + spot.box[3] // 2)
        if not (w.box[0] <= x < w.box[0] + w.box[2] and w.box[1] <= y < w.box[1] + w.box[3]): raise Wrong(f'{spot.box[0]},{spot.box[1]} is outside the window')
        n = s.told(s.E.at(x, y, secs=.4), w)
        if n and n.role == 'field' and spot.role == 'place': return []
        own = [(n.name, n.role)] if n and n.name and (n.role in PRESSED or n.role in ('text', 'picture', 'cell', 'row') and len(n.name) < 60) else []
        return ([(spot.name, 'text')] if spot.name else []) + own + [(q, 'text') for q in s.near(w, x, y)]
    def refused(s, o, spot, spots, w, things):
        """'' or why this order is not carried out, for all that ends with a press of the mouse. Keys are asked about when they are pressed (sure): one before them may have moved the cursor."""
        P = s.P; r = s.raw[w.id]
        if o.do == 'drag':
            a, b = spots[0], spots[-1]; end = s.met(w, b)
            if any(P.THROWN.search(n) for n, _ in end): return s.allowed(w, 'Delete ' + (s.met(w, a) or [(str(o.points[0]), '')])[0][0], things)
            if a.role == b.role == 'place' and abs(a.box[0] - b.box[0]) + abs(a.box[1] - b.box[1]) >= 12: return ''   # a line is drawn. One that ends where it began is a click
            spot, names = b, end   # what is pulled is not pressed: a card "Buy nails" buys nothing. Where it is let go counts
        elif o.do in ('click', 'double', 'set') and o.text != 'off' or o.do == 'right' and spot.role == 'place' or o.do == 'pick' and spot.role not in ('list', 'field') or o.do == 'fill' and spot.ref is None: names = s.met(w, spot)
        else: return ''
        if o.do == 'double' and spot.role in ('item', 'row', 'cell', 'place'): s.may_open(w, things, '' if spot.role == 'place' else spot.name, spot)
        had, yes = set(), set()
        for n, role in names:
            word = (m := s.risk(r, n)) and m[0].lower(); t = s.asked
            if word and word in had: continue   # one question for one press
            if no := s.allowed(w, n, things, role): return no
            had.add(word)
            if s.asked > t: yes.add(plain(n))
        if yes and (spot.role == 'place' or spot.read) and not yes <= {plain(n) for n, _ in s.met(w, spot)}: return 'the person was asked, and something else stands there by now: look at it again'
        return ''

    # ---- with a key
    def buttons(s, w):
        """All the buttons in a window. One that is too busy to tell them, or takes seconds for it: then every word in its picture may be one that stands alone or among few others. A sentence is no button."""
        r = s.raw[w.id]; X, Y = w.box[:2]
        try: return [s.thing(n) for n in s.E.kind(r['hwnd'], whole=False) if n.get('name') and not {'disabled', 'offscreen'} & set(n.get('states') or [])]
        except (s.E.Eyes, s.P.Fail): pass
        try: seen = s.P.reads(r)
        except s.P.Fail: return []
        long_ = [q['box'] for q in seen if not q.get('part') and len(q['name'].split()) > 5]; box = lambda q: (int(X + q['box'][0]), int(Y + q['box'][1]), int(q['box'][2] - q['box'][0]), int(q['box'][3] - q['box'][1]))
        return [Thing('button', q['name'].strip(), box=box(q), read=True) for q in seen if q['name'].strip() and not any(l <= (q['box'][0] + q['box'][2]) / 2 <= m and t <= (q['box'][1] + q['box'][3]) / 2 <= u for l, t, m, u in long_)]
    def by_key(s, k, w, things, secs=2):
        """[(name, kind)] of what this key presses at this moment. On something that can be pressed enter and space press that. In a line to write in, enter presses the button that takes what was written: the one that a dialog
        names itself, any that a question has, else one that sends and stands behind the line or close below it. In a field as high as a letter it makes a new line. With ctrl it sends from everywhere. Alt and a letter: the
        buttons that begin with it. Delete throws away the file, message or entry that is chosen. No other key throws anything away, unless the question is about that."""
        *held, last = k.split('+'); alt = 'alt' in held and 'ctrl' not in held and len(last) == 1; letter = not held and len(last) == 1 and w.kind == 'dialog'
        if last not in ('enter', 'space', 'delete') and not alt and not letter: return []
        r = s.raw[w.id]; g = None if alt else s.E.focused(.4) or (s.E.focused(secs) if secs else None); c = s.told(g, w)   # who is at work answers a little later. SECS 0: a small program has no time for that
        if letter: return [] if c and c.role not in PRESSED else [(t.name, 'button') for t in s.buttons(w) if t.name[:1].lower() == last]   # in a box in which nothing is written a letter alone presses the button that begins with it: Yes, No
        if last == 'delete':
            if c and c.role not in ('item', 'row', 'box', 'choice', 'link', 'list'): return []
            all_ = [t for t in things() if t.on and t.role in ('item', 'row')] or [c] * bool(c and c.role != 'list')
            return [('Delete ' + (all_[0].name if len(all_) < 2 else f'{len(all_)} at once, "{all_[0].name}" is one of them'), 'button')] if all_ else []   # who says yes to one has not said yes to forty
        if c and c.role in (*PRESSED, 'text', 'picture') and not held: return [] if c.role == 'box' and c.on else [(c.name, c.role)]
        if last == 'space' or held == ['shift']: return []
        z = s.P.unit(r)
        if not held and w.kind != 'dialog' and (g or not secs) and (not c or c.role == 'cell' or c.box[3] > 130 * z and c.role in ('field', 'document') or SEEKS.search(f'{c.name} {c.value}')): return []   # there it only makes a new line, goes on to the next cell, or looks for something
        all_ = [t for t in s.buttons(w) if (not alt or t.name[:1].lower() == last) and (s.risk(r, t.name) or 'ctrl' not in held and s.grants(t.name))]   # ctrl and return send, they never install or allow anything
        b = (g or {}).get('bounds') or {}; at = c.box if c else (b['x'], b['y'], b['width'], b['height']) if b.get('width') else None; gap = lambda t: (max(t.box[0] - at[0] - at[2], at[0] - t.box[0] - t.box[2], 0), max(t.box[1] - at[1] - at[3], 0))
        if 'ctrl' in held and at: all_ = [t for t in all_ if gap(t)[0] < 60 * z]   # it sends what is written there: its button stands above or below that text or at its end, not in another part of the window
        if not alt and not held and r.get('cls') == '#32770' and (d := s.H.ask(r['hwnd'], 0x400, ms=300) or 0) >> 16 == 0x534B: return [(s.H.title(s.H.U.GetDlgItem(r['hwnd'], d & 0xffff) or 0).replace('&', ''), 'button')]   # a dialog of Windows itself says which button return presses
        elif not alt and not held and w.kind != 'dialog' and not c: return [(t.name, 'button') for t in all_ if not THROWS.search(t.name)]   # it does not tell what has the cursor: then it may be the line beside any of them
        elif not alt and not held and w.kind != 'dialog':
            box = lambda: any(s.within(c.box, b[0]) for b in s.boxes.get(w.id, ())) and s.question(w, c.name, lambda: [c, *there])   # is it a line in a question that is drawn into the page?
            all_ = [t for t in all_ if gap(t)[0] < 260 * z and gap(t)[1] < 100 * z and t.box[0] > c.box[0] - 20 * z and t.box[1] + t.box[3] > c.box[1]]; there = things() if any(THROWS.search(t.name) for t in all_) else ()
            return [(t.name, 'button') for t in all_ if not THROWS.search(t.name) or THROWS.search(box() or '')]
        about = s.raw[w.id]['title'] + ' '.join(t.name for t in things() if t.role == 'text') if w.kind == 'dialog' and any(THROWS.search(t.name) for t in all_) else ''
        return [(t.name, 'button') for t in all_ if not THROWS.search(t.name) or THROWS.search(about)]
    def sure(s, k, w, things):
        """Before a key goes down: raises Wrong when the person does not want what it presses."""
        if k == 'win+r': raise Wrong('programs, files and addresses are started with open')
        if k in ('ctrl+v', 'ctrl+shift+v', 'shift+insert') and s.P.a_terminal(s.raw[w.id]) and (q := s.H.on_board()) and q[0] == 'text': return s.may_command(w, q[1])   # a command that was copied somewhere, from a page for example
        if k == 'enter':
            said, s.typed_ = s.typed_, ''
            if s.P.a_terminal(s.raw[w.id]) or (c := s.told(s.E.focused(.4), w)) and SHELL.search(c.name): return s.may_command(w, said)
        for name, role in s.by_key(k, w, things):
            if k == 'enter' and role in ('item', 'row', 'cell'): s.may_open(w, things, name)
            if no := s.allowed(w, name, things, role): raise Wrong(no)
            if s.yes: return   # one key presses one thing: one question
    def alone(s, w, names):
        """For a small program: the first of these that the person would have to be asked about, '' when there is none."""
        asks = lambda n: s.question(w, n, lambda: s.things(w)) if s.P.clean(n) in s.P.PLAIN or AGREES.match(n) else ''   # what does a bare Yes or OK answer there?
        return '' if s.P.YOLO.exists() else next((n for n, role in names if s.risk({**s.raw[w.id], 'title': (q := asks(n)) or s.raw[w.id]['title']}, n) or s.grants(n, q, role)), '')

    def may_sign_in(s, w):
        """A password goes to a website only when the job names that site, or when the person says so: a page can look like any other one."""
        page = (s.pages.get(w.id) or '').casefold(); name = page.split('.')[-2:][0]; sites = [h.removeprefix('www.') for h in re.findall(r'(?<![\w-])(?:[\w-]+\.)+[^\W_]+', s.job.casefold(), re.A)]   # login.bank.co.uk belongs to bank.co.uk, other.co.uk does not
        if page and not any(page == h or page.endswith('.' + h) for h in sites) and not (len(name) > 3 and re.search(rf'(?<!\w){re.escape(name)}(?!\w)', s.job, re.I)): s.want(f'The AI wants to type a password on the website {page}, which your job does not name.', 'Just once', 'the password was not typed')

    # ---- programs and commands
    def may_open(s, w, things, name='', spot=None):
        """What a double click or the return key opens in a list of files may be a program: the one of this name, or the one at this place. Windows hides the endings unless it is told otherwise: then the column with the kind of each file says it."""
        if RUNS.search(name): return s.may_run(name)
        there = things() if s.cost.get(w.id, 0) < .3 else (); x, y = (0, 0) if not spot else s.place(w, spot.box) if spot.role == 'place' else (spot.box[0] + spot.box[2] // 2, spot.box[1] + spot.box[3] // 2)
        for t in there:
            if t.name and t.role in ('item', 'row', 'cell') and (s.within((x, y, 1, 1), t.box) if spot else t.name == name):
                says = {plain(q.value or q.name) for q in there if q is not t and s.within(q.box, t.box)} - {''}; end = next((e for e in ENDS if plain(s.P.kind_of(e)) in says), '') if says and os.name == 'nt' and not RUNS.search(t.name) else ''
                if RUNS.search(t.name) or end and t.name.casefold() not in s.job.casefold(): return s.may_run(t.name + ('.' + end) * bool(end))   # who does not see the endings names it without
    def may_run(s, what):
        """A program or a script that is not installed here and that the job does not name is started only with a yes: many a file from a folder for downloads installs something without another word."""
        f = os.path.abspath(os.path.expandvars(os.path.expanduser(what or ''))); own = [os.environ.get(k) for k in ('ProgramFiles', 'ProgramFiles(x86)', 'ProgramW6432', 'SystemRoot')]
        if RUNS.search(what or '') and os.path.basename(f).casefold() not in s.job.casefold() and not any(d and f.casefold().startswith(d.casefold() + os.sep) for d in own): s.want(f'The AI wants to start this program:\n\n{what[:300]}', 'Just once', f'"{what}" was not started')
    def may_command(s, w, said):
        """A command that deletes, sends or installs is asked about like a button that does."""
        if COMMAND.search(said): s.P.SENT[0] = True; s.want(f'The AI wants to give this command in "{s.raw[w.id]["title"][:80]}":\n\n{said[:300]}', 'Just once', 'the command was not given')
