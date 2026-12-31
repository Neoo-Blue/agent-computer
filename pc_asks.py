"""What is thought about before it is done: whatever pays, sends, deletes, gives a right away or starts a strange program. In here stands what an order is about to press, whichever way: by its
name, by a place in the picture, with a key, at the end of a pull. It is judged by that name, at the moment when it is pressed. Which words count is decided by pc (risk).

What the person has ordered in their own words is done, and nobody asks them once more (pc_wish). What they have said is not to be done is not done. Of anything else the model is told, once: when it
gives the same order again, then it has thought about it. No window comes up for any of that, unless they want it so: after "pc ask on" a window of pc asks them (permit, ask).

A small program (pc_react) thinks about nothing: where such a thing stands that has not been ordered it ends, and says that this needs an order."""
import os, pathlib, re, sys, time
import pc_lanes as L, pc_orders as O, pc_wish as Y
from pc_shell import heavy, waits
from pc_task import Thing, Unseen, Wrong, plain

PRESSED = ('button', 'link', 'entry', 'tab', 'box', 'choice', 'item')
GRANTS = re.compile(r'\b(allow|grant|authori[sz]e|permit|give (access|control|permission)|trust|install|(run|open|launch) anyway|run in terminal|(mark|make) (as )?(secure|trusted|executable)|run as administrator|run this (file|program|app|software|script)|enable (content|macros)|zulassen|erlauben|gewähren|installieren|vertrauen|autoriser|accorder|installer|permitir|autorizar|conceder|instalar|consenti|autorizza|installa)\b'
                    r'|разрешить|установить|доверять|允许|授权|授予|信任|安装|允許|授權|安裝|許可|インストール|信頼|허용|설치|신뢰', re.I)
REFUSES = re.compile(r'\b(don.?t|do not|not|never|no|without|cancel|nicht|nie|kein\w*|ne|pas|non|nunca|não|mai|не|нет)\b|不|别|勿|取消|拒|禁', re.I)
AFTER = re.compile(r'\s*(しない|しません|하지|안| cent(er|re)\b)', re.I)                         # where the no stands behind the word. And a Trust Center is a place
NAY = re.compile(r'\W*(no|nope|never|don.?t|do not|nein|nicht|non|pas|não|nunca|нет|не надо|不|不要|不用|不行|不可以|别|否|いいえ|だめ|やめて|아니요?|안\s?돼요?)(\W+(thanks|thank you|please|do(n.?t)?( do)? (that|it)|danke|bitte|merci|gracias|grazie|obrigad[oa]|спасибо|谢谢|了))*\W*', re.I)   # an answer that is a no and nothing else
YES = re.compile(r'(yes|ok|always|download|ja|immer|oui|toujours|sí|si|siempre|sì|sempre|sim)\b|是(?!否)|好|总是|始终|下载|はい|常に|예|항상', re.I)   # with this in front it is no title: Yes, allow. Download and install
AGREES = re.compile(r'(i )?(accept|agree|run|enable|turn on)\b|akzeptieren|zustimmen|ausführen|accepter|exécuter|aceptar|ejecutar|accett|esegui|aceitar|executar|принять|запустить|同意|接受|运行|執行|実行|동의|수락|실행', re.I)   # beside the plain ones of pc (yes, ok, continue)
THROWS = re.compile(r'delet|remov|eras|uninstall|empty|lösch|entfern|deinstall|supprim|effac|désinstall|elimin|borrar|quitar|desinstal|exclu|apag|rimuov|cancell|disinstall|удал|очист|删除|刪除|移除|清空|卸载|削除|삭제|제거', re.I)   # what takes something away
ALSO = re.compile(r'\b(move to (the )?(trash|(recycle )?bin)|place (a |my |your )?bid|deinstallieren|désinstaller|desinstalar|disinstalla|papierkorb leeren|in den papierkorb|(vider|vers|à) la corbeille|(vaciar|a) la papelera|svuota (il )?cestino|veröffentlichen|kostenpflichtig \w+en|zur kasse|abonnieren|abbestellen|(complete|confirm|finish) (your |my |the )?(booking|reservation)|(passer|valider|confirmer|finaliser) (la |ma |votre )?commande|(realizar|tramitar|confirmar|finalizar) (el |mi |su |tu )?(pedido|compra|reserva)|(effettua|conferma|completa) (l.)?(il |la )?(ordine|acquisto|prenotazione))\b|确认订单|確認訂單|^(beitrag |jetzt )?posten$|(移|放|扔|丢)\S{0,3}(回收站|废纸篓|垃圾桶|垃圾箱)|提交订单|提交訂單|去结算|去結算|立即抢购|(?<!已)发表|(?<!已)發表|^(立即)?(订阅|訂閱)$', re.I)   # the same as the words of pc, where it knows them only in another language
TELLS = re.compile(r'(how|why|what|when|where|wie|warum|wann|comment|pourquoi|cómo|come|perché|как|почему)\b|如何|怎么|怎樣|怎样|为什么|為什麼', re.I)   # it explains something
THINGS = ('item', 'row', 'cell', 'branch')   # what lists and trees consist of: files, folders, messages, hits. BRANCH: an entry of a tree
FILE = re.compile(r'\w\.(docx?|docm|dotx?|xls[xmb]?|csv|tsv|ppt[xm]?|pps[xm]?|pdf|txt|rtf|md|od[tspg]|pages|numbers|key|epub|mobi|tex|log|json|xml|ya?ml|toml|ini|cfg|sql|db|sqlite|html?|css|jsx?|tsx?|php|pyw?|ipynb|java|c|cpp|h|cs|go|rs|rb|sh|lua|png|jpe?g|gif|bmp|webp|heic|tiff?|svg|ico|psd|eps|raw|mp[34]|m4[av]|wav|flac|ogg|mov|avi|mkv|webm|wmv|zip|rar|7z|t?gz|tar|iso|eml|msg|ics|vcf|dwg|dxf|stl|3mf|obj|step|stp|lnk|url|ttf|otf)(\W+\d.*)?$', re.I)   # it ends like a file. How big it is and from when may stand behind it
NOUN = re.compile(r'^\W*payment\b|^\W*(已经?|未|待|最近|被)(发送|發送|传送|傳送|送出|发布|發佈|发表|發表|删除|刪除|移除|清空|卸载|支付|付款|购买|購買|下单|下單|转账|轉帳|结账|結帳)|(送信|削除|購入|注文|支払い?|投稿|전송|삭제|결제|구매|주문)(済み?|된|한)|(支付|付款|购买|購買|購入|注文|支払い?|결제|구매|주문)\s?(记录|記錄|方式|方法|通知|设置|設定|凭证|明细|明細|历史|歷史|履歴|日期|计划|条款|내역|방법|정보)', re.I)   # it tells what something is, or what has been done with it: Payment 2026, 已删除, 付款记录
LEADS = re.compile(r'\W*((yes|ok|now|also|jetzt|endgültig|\w+(ly|ment|mente))\W+)*[\u3040-\u9fff]{0,3}', re.I)   # what may stand in front of an order: Permanently delete, 永久删除
STARTS = re.compile(r'\W*(yes|ok|confirm|continue|proceed|click|tap|press|select|choose|save|review|accept|agree|make|complete|submit|start|go|use)\b', re.I)   # or it begins with another one: Confirm and pay
ONLY = re.compile(r'[\W_]*(all|now|it|this|them|everything|forever|permanently|jetzt|alles?|tout|todo|tutto)?[\W_]*', re.I)   # what is left of a bare order without its word: Pay now
LAST = re.compile(r'(する|します|하기|합니다)?\W*')   # many a language has the word of an order at its end: Alle Nachrichten löschen
SEEKS = re.compile(r'search|find|filter|such|recherch|busc|cerca|поиск|搜|查找|検索|검색', re.I)
ENDS = 'exe com scr msi msix appx bat cmd vbs vbe js jse wsf hta jar py pyw'.split() + ([] if os.name == 'nt' else 'desktop appimage run command app pkg mpkg workflow deb rpm flatpakref sh bash zsh tool terminal'.split()); RUNS = re.compile(rf'\.({"|".join(ENDS)})$', re.I)
SHELL = re.compile(r'\b(terminal|console|shell|command line|eingabeaufforderung)\b|终端|控制台|命令行|ターミナル|터미널', re.I)   # a terminal inside another program, an editor for example, is a field that is called so
COMMAND = re.compile(r'(?<![\w.\\-])(rm|ri|scp|destroy|truncate|drop\s+(?:table|database|schema|view|index|user)|restart-computer|del|delete|remove|purge|prune|upgrade|msiexec|add-appx\w*|erase|rd|rmdir|unlink|shred|format|mkfs\S*|dd|shutdown|clear-(?!host\b)\w+|remove-\w+|uninstall-\w+|send-\w+|stop-\w+|iex|invoke-expression|runas|sudo|push|publish|install|uninstall)(?![\w.-])|/quiet\b|(?<!\S)--?delete\b|\bgit\s+(clean|reset\s+--hard|branch\s+-D|stash\s+drop)\b|(?<!\S)--unregister\b|\bnet\s+user\s.*/add\b|\bicacls\s.*/grant\b|\bset-executionpolicy\b|(?<!\S)/(mir|purge)\b|\bcurl\s.*(?<!\S)(-F|-T|--upload-file|--form)\b|\bp?npm\s+i\b|\|\s*(ba|z)?sh\b', re.I)   # what deletes, sends or installs when it is a command
COMMANDS = [(k, re.compile(x, re.I)) for k, x in ((Y.THROW, r'(?<![\w.\\-])(rm|ri|del|delete|remove|purge|prune|erase|rd|rmdir|unlink|shred|trash|truncate|drop|format|mkfs\S*|dd|uninstall|clear-\w+|remove-\w+|uninstall-\w+|erasedisk)(?![\w.-])|--?delete\b|--unregister\b|/(mir|purge)\b|\bgit\s+(clean|reset|branch|stash)\b|\bcrontab\s+-r'),
            (Y.SEND, r'(?<![\w.\\-])(push|publish|scp|send-\w+|mail|sendmail|mutt|rsync)(?![\w.-])|\bcurl\b(?!.*\|)'), (Y.LEAVE, r'(?<![\w.\\-])(shutdown|reboot|poweroff|halt|restart-computer|stop-\w+|p?kill(all)?|systemctl)(?![\w.-])'),
            (Y.GRANT, r'(?<![\w.\\-])(install|upgrade|msiexec|add-appx\w*|sudo|runas|iex|invoke-expression|chmod|softwareupdate)(?![\w.-])|/(quiet|add|grant)\b|-executionpolicy\b|\|\s*(ba|z)?sh\b'))]   # what such a command does. One that is in none of them gives a right away
GENERIC = re.compile(r'set ?up|install(er|ation)?|update[rs]?|upgrade|win(dows)?|mac(os)?|linux|darwin|amd|arm|intel|universal|portable|free|full|app|file|program|tool|bin|new|latest|stable|release|beta|version|online|offline|web|user|download(er)?|exe|the|and|for', re.I)   # these say nothing about which program it is
def is_heavy(said): return bool(COMMAND.search(said)) if os.name == 'nt' else heavy(said)   # Linux and a Mac: the line is read as their shells read it
GIVES = re.compile(r'(.+\+)?enter|ctrl\+(shift\+)?[mjo]'); GOES = re.compile(r'home|left|up|down|(ctrl|alt)\+(left|[abpr])')   # the keys that give a shell its line, and those that take its cursor to where something else stands
PASTING = 'ctrl+v', 'ctrl+shift+v', 'shift+insert', 'cmd+v'; PASTES = re.compile(r'\W*((paste|einfügen|coller|pegar|incolla|colar|вставить)\b|粘贴|貼上|贴上|ペースト|貼り付け|붙여넣)', re.I)   # the keys, and the entry of a menu, that hand over what was copied
KNOWN_KEYS = re.compile(r'(ctrl|cmd)\+([acfinopstvwxyz\d]|shift\+[nstvz])$|((ctrl|cmd|alt|shift)\+)+(home|end|left|right|up|down|pageup|pagedown|tab|plus|minus|space|f\d+)$|shift\+(?!delete$|backspace$)[^\s+]+$')   # what these do is the same nearly everywhere, and none of it sends or throws anything away

class Asks:
    """A part of the World (pc_world), which has the windows, the eyes, the hands and pc."""
    asked = 0.0        # so many seconds the person was asked
    yes = None         # (what they said yes to, when): it holds until that was really pressed, for our question may have closed the menu in which it stood
    unseen = False     # the model wanted to look at something, has written on, and has not been shown it yet
    denied = ()        # {what they have said no to, or not answered: what was told then}
    boxes = {}         # {window: [(where, name)]}: the questions that are drawn into it, as pages do it
    job = typed_ = line_ = ''  # what the person has ordered, what was typed since the last return key, and the same with what was pasted in between
    known_ = ()        # {what the model was told that the job does not say: when it orders that again it is done}
    answers = ()       # ((what the model has asked, what was answered), ..)
    vouched = ()       # {(program, kind)}: what was ordered there. A small program may press such a thing as well
    agreed = None      # the very line (LINE_) that they have said yes to while something was pasted: return asks no second time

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
    def risk(s, r, name, role='', how=''):
        """What pays, buys, sends, publishes or deletes, by the words of pc and those that it lacks. None where such a word only stands in the name of what is opened."""
        bare = s.P.clean(name) in s.P.PLAIN; m = s.P.risk(r, name) or ALSO.search(r['title'] if bare else name)
        return None if m and not bare and s.opens(name, role, how) else m
    def opens(s, name, role, how=''):
        """Is it a page of a window, a file, a folder, a message, a hit of a search, that has such a word in its name? To open it does nothing of what that word says: payment 2026.xlsx, a tab Send / Receive, a message in which somebody asks for something to be sent.
        What is called like an order may be one, whatever kind of thing it says it is: Delete, Send to Anna, Delete this conversation and all of its messages. A double click opens, and so does a click in a tree, unless the name is nothing but the order."""
        free = lambda t: not (s.P.risk({'title': ''}, t) or ALSO.search(t)); file = FILE.search(name); m = s.P.RISKY.search(name) or ALSO.search(name)
        if role == 'tab' or not m: return role == 'tab'   # NOT M: it is found only without the gaps that a reader of pictures leaves between the signs
        if file and (re.fullmatch(r'[^\s\u3040-\u9fff\uac00-\ud7a3]+', name) or free(NOUN.sub(' ', re.sub(r'(?i)\bpayment\b', ' ', name)))): return True   # a file of one word, send.py, is no order. Neither is a payment
        if role not in (*THINGS, 'link', 'text', 'picture'): return False
        if TELLS.match(name) or role in (*THINGS, 'link') and free(NOUN.sub(' ', name)): return True
        before = name[:m.start()]; led = LEADS.fullmatch(before); other = STARTS.match(name); end = max(x.end() for q in (s.P.RISKY, ALSO) for x in q.finditer(name))
        if file: return role in ('item', 'row', 'branch') or how == 'double' or not (led or other)
        if role in THINGS and (how == 'double' or role == 'branch'): return not (ONLY.fullmatch(before + name[m.end():]) or other or led and before.strip())
        return role in THINGS and not (led or other or LAST.fullmatch(name[end:])) and (len(name) > 40 or len(re.findall(r'[\u3040-\u9fff]{1,3}|[^\s\u3040-\u9fff]+', name)) > 5)   # in a script without blanks three signs are a word
    def grants(s, name, asks='', role=''):
        """Does pressing this give a right away, or install something? By its own words, unless they refuse it or are only the title of something: a hit of a search, a file. And in a question that speaks of a right, by whatever agrees to it."""
        if 'cookie' in f'{name} {asks}'.lower(): return False
        if role == 'branch': role = 'item'
        m = GRANTS.search(name)
        if m and (REFUSES.search(name[:m.start()]) or AFTER.match(name, m.end())): return False
        title = m and s.called(name, role) or m and role in ('link', 'item', 'tab', 'row', 'cell', 'text', 'picture') and (m.start() > 0 and not (role in ('text', 'picture') and (YES.match(name) or AGREES.match(name))) or len(name.split()) > (6 if role in ('text', 'picture') else 3) or len(name) > 40)
        return bool(m and not title or asks and (s.P.clean(name) in s.P.PLAIN or AGREES.match(name)) and GRANTS.search(asks))
    def allowed(s, w, name, things=list, role='', how=''):
        """'' when this may be pressed, else why not. A bare Yes or OK says nothing by itself: there the question counts that it answers. HOW: with a double click, for example."""
        P = s.P; name = name or ''; r = s.raw[w.id]; have = []; once = lambda: have or (have.extend(things()), have)[1]; bare = P.clean(name) in P.PLAIN or AGREES.match(name); asks = s.question(w, name, once) if bare else ''
        if asks: r = {**r, 'title': asks}
        risk = s.risk(r, name, role, how)
        if bare and not asks and not risk and s.pages.get(w.id) and (asks := s.whole(once())): r = {**r, 'title': asks}
        this = P.short(r), plain(name), asks
        if this in s.denied: return s.denied[this]   # a click on it was refused: then a double click does not get through either
        if not risk and not s.grants(name, asks, role) and not (P.short(r) == 'coreservicesuiagent' and plain(name) == 'open'): return ''   # a Mac asks about what came from the internet: are you sure you want to open it?
        s.shown_first(f'"{name}" was not pressed'); t = time.perf_counter()
        if no := s.unwished(r, [s.kind(risk)], this, f'"{name}" was not pressed', name): return no
        P.SENT[0] = True   # from here on nothing is done a second time by itself
        if not P.asking(): s.yes = this, t; return ''
        if P.YOLO.exists() or s.yes and s.yes[0] == this and t - s.yes[1] < 60: return ''
        print(f'        (you are asked about "{name[:80]}")', flush=True)
        try:
            P.ONCE.clear(); P.wanted()
            if P.risk(r, name) and risk: P.permit(r, name)
            else: s.want(f'The AI wants to press "{name[:80]}" in {P.short(r)}.\n\n{r["title"][:160]}', 'Just once', f'"{name}" was not pressed', w)
            s.yes = this, time.perf_counter()
        except (P.Fail, Wrong) as e:
            silent = isinstance(e, P.Fail) and getattr(P.ask, 'silent', False); rest = silent and getattr(P.ask, 'rest', '')   # REST: they still have the question on their phone
            no = f'the person was asked about "{name}" and has not answered, so it was not done{rest or ". Do not ask again: stop, and tell them what is ready" + getattr(P.ask, "hint", "")}' if silent else str(e)
            if getattr(e, 'code', '') != 'STALE_REF' and not rest: s.denied = {**dict(s.denied), this: no}   # it is not asked again
            return no
        finally: s.asked += (d := time.perf_counter() - t) * (d > .5) * bool(risk and P.risk(r, name))
        return ''
    def whole_job(s): return '\n'.join([s.job, *(f'{q} {a}' for q, a in s.answers if not NAY.fullmatch(a))])   # with all that was said in answers
    def wills(s, kind, name=''):
        """Is it ordered? True, None or False, as pc_wish has it. The newest word counts: an answer goes before the job. Yes says what was asked, a bare no takes that back."""
        for q, a in reversed(s.answers):
            its = Y.says(a, kind, name)
            if its is not False: return its
            if Y.says(q, kind, name): return None if NAY.fullmatch(a) else True
        return Y.says(s.job, kind, name)
    def kind(s, risk): return Y.GRANT if not risk else Y.LEAVE if risk.re is s.P.LEAVES else Y.kind_of(risk[0])
    def unwished(s, r, kinds, this, instead, name='', how='give this order once more, and it is done'):
        """Where no window asks: '' when this is to be done, else what the model is told. THIS: what it is known by, when it is ordered again."""
        if s.P.asking() or s.P.YOLO.exists(): return ''
        says = {k: s.wills(k, name) for k in kinds}
        if None in says.values(): return f'{instead}: the job says that this is not to be done. Leave it out, do not look for another way, and say at the end what is ready'
        if not all(says.values()) and this not in s.known_: s.known_ = {*s.known_, this}; return f'{instead}: {" and ".join(Y.WHY[k] for k in says if not says[k])}, and the job does not say in so many words that this is wanted. If it is, {how}. If not, leave it out, and say at the end what is ready'
        s.vouched = {*s.vouched, *((s.P.short(r) if r else '', k) for k in kinds)}; return ''
    def shown_first(s, instead):
        """Before anything that cannot be taken back. Whoever wanted to look at something first wanted to be sure of it, whether the person is asked or not."""
        if s.unseen: raise Unseen(f'{instead}: it cannot be taken back, and what you wanted to see before it you had not been shown yet. Here it is. If all is right, finish it now')
    def want(s, question, yes, instead, w=None, no=''):
        """A question of our own. Raises Wrong when the answer is no, or when there is none. NO: what the model is told where no window asks, and nothing in the job allows it."""
        s.shown_first(instead); P = s.P
        if P.YOLO.exists(): return
        if not P.asking(): raise Wrong(f'{instead}: {no}. Do not look for another way: leave it out, and say at the end what is missing')
        if question in s.denied: raise Wrong(s.denied[question])
        t = time.perf_counter()
        if w: P.ASKED[w.id] = L.me()
        try: a = P.ask(question, yes)
        finally: s.asked += time.perf_counter() - t; w and P.ASKED.pop(w.id, None)
        if a != yes:
            silent = getattr(P.ask, 'silent', False); rest = silent and getattr(P.ask, 'rest', '')
            no = ('the person was asked and has not answered: ' if silent else 'the person did not allow it: ') + instead + (rest or '. Do not ask again, and do not look for another way: stop, and tell them what is ready' + (getattr(P.ask, 'hint', '') if silent else ''))
            if not rest: s.denied = {**dict(s.denied), question: no}
            raise Wrong(no)

    # ---- with the mouse
    def near(s, w, x, y, box=None):
        """What is written around a place, in points of the screen: as far as pc looks as well before it presses there (beside). BOX: only what stands in there."""
        P = s.P; z = P.unit(s.raw[w.id]); l, t = int(max(w.box[0], x - 130 * z)), int(max(w.box[1], y - 30 * z)); b, h = int(min(260 * z, w.box[0] + w.box[2] - l)), int(min(60 * z, w.box[1] + w.box[3] - t))
        try: return [q['name'] for q in P.words(P.piece(l, t, b, h)) if not q.get('part') and len(q['name']) < 60 and abs(q['at'][0] + l - x) < 90 * z and abs(q['at'][1] + t - y) < 22 * z and (not box or s.within((q['at'][0] + l, q['at'][1] + t, 1, 1), box))] if b > 8 and h > 8 else []
        except P.Fail: return []
    def met(s, w, spot):
        """[(name, kind)] of what a press there meets. What the program tells by name is that itself. A place, words that were only read, a thing without a name: the control that lies there, and what is written around it.
        On an entry of a list only what is written on that entry, and its own name is no button on it."""
        if spot.role != 'place' and spot.name and not spot.read: return [(spot.name, s.sort(spot))] if spot.role in PRESSED or spot.role in ('text', 'picture', 'cell', 'row') and len(spot.name) < 60 else []   # a click into the field Post code sends nothing by post
        x, y = s.place(w, spot.box) if spot.role == 'place' else (spot.box[0] + spot.box[2] // 2, spot.box[1] + spot.box[3] // 2)
        if not (w.box[0] <= x < w.box[0] + w.box[2] and w.box[1] <= y < w.box[1] + w.box[3]): raise Wrong(f'{spot.box[0]},{spot.box[1]} is outside the window')
        n = s.told(s.E.at(x, y, secs=.4), w)
        if spot.role == 'field' and not spot.read: return [(n.name, s.sort(n))] if n and n.name and n.role in PRESSED else []   # it only sets the cursor there, whatever the text says. A button may lie on it
        if n and n.role == 'field' and spot.role == 'place': return []
        own = [(n.name, s.sort(n))] if n and n.name and (n.role in PRESSED or n.role in ('text', 'picture', 'cell', 'row') and len(n.name) < 60) else []
        def rest(t):   # what a line that is painted there says besides the name of the thing itself, or of a whole line of it
            a, b = plain(t), plain(own[0][0]) if own else ''
            return t if not b or a not in b and b not in a else re.sub(rf'(?<!\w){re.escape(b)}(?!\w)', ' ', a).strip() if b in a else '' if len(a.split()) > 3 else t
        return [(q, 'text') for q in [rest(spot.name)] if q] + own + [(q, 'text') for t in s.near(w, x, y, n.box if own and n.role in (*THINGS, 'tab', 'link', 'entry') else None) if (q := rest(t))]
    @staticmethod
    def sort(t): return 'branch' if t.ref and t.ref.get('role') == 'treeitem' else t.role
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
        if paste := next((n for n, _ in names if PASTES.match(n)), ''): s.pasted(paste, w, lambda said: s.may_command(w, said))
        if o.do == 'double' and spot.role in ('item', 'row', 'cell', 'place'): s.may_open(w, things, '' if spot.role == 'place' else spot.name, spot)
        had, yes = set(), set()
        for n, role in names:
            word = (m := s.risk(r, n, role, o.do)) and m[0].lower(); t = s.asked
            if word and word in had: continue   # one question for one press
            if no := s.allowed(w, n, things, role, o.do): return no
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
        *held, last = k.split('+'); last = 'delete' if last == 'backspace' and sys.platform == 'darwin' else last   # there this is the key that throws away
        if held and os.name != 'nt' and not KNOWN_KEYS.match('+'.join([*sorted(held), last])) and (name := s.P.command_of(s.raw[w.id], k)) and s.risk(s.raw[w.id], name, 'entry') and not (THROWS.search(name) and (c := s.told(s.E.focused(.4), w)) and s.a_text(c)): return [(name, 'entry')]   # in a text it deletes a word or a line
        alt = 'alt' in held and 'ctrl' not in held and len(last) == 1; letter = not held and len(last) == 1 and w.kind == 'dialog'
        if last not in ('enter', 'space', 'delete') and not alt and not letter: return []
        r = s.raw[w.id]; g = None if alt else s.E.focused(.4) or (s.E.focused(secs) if secs else None); c = s.told(g, w)   # who is at work answers a little later. SECS 0: a small program has no time for that
        if letter: return [] if c and c.role not in PRESSED else [(t.name, 'button') for t in s.buttons(w) if t.name[:1].lower() == last]   # in a box in which nothing is written a letter alone presses the button that begins with it: Yes, No
        if last == 'delete':
            if c and c.role not in ('item', 'row', 'box', 'choice', 'link', 'list') and (c.role != 'document' or s.a_text(c)): return []   # while a message is read the key throws away the one that is chosen
            all_ = [t for t in things() if t.on and t.role in ('item', 'row') and (not c or (s.sort(t) == 'branch') == (s.sort(c) == 'branch'))] or [c] * bool(c and c.role not in ('list', 'document'))   # the folder that is chosen in the tree beside the files is none of them
            return [('Delete ' + (all_[0].name if len(all_) < 2 else f'{len(all_)} at once, "{all_[0].name}" is one of them'), 'button')] if all_ else []   # who says yes to one has not said yes to forty
        if c and c.role in (*PRESSED, 'text', 'picture') and not held: return [] if c.role == 'box' and c.on else [(c.name, s.sort(c))]
        if last == 'space' or held == ['shift']: return []
        if not held and sys.platform == 'darwin' and s.P.short(r) == 'messages' and c and c.role == 'field' and not SEEKS.search(c.name): return [('Send', 'button')]   # it has no button for that
        z = s.P.unit(r); sends = 'ctrl' in held or 'cmd' in held
        if not held and w.kind != 'dialog' and (g or not secs) and (not c or c.role == 'cell' or c.box[3] > 130 * z and c.role in ('field', 'document') or SEEKS.search(f'{c.name} {c.value}')): return []   # there it only makes a new line, goes on to the next cell, or looks for something
        all_ = [t for t in s.buttons(w) if (not alt or t.name[:1].lower() == last) and (s.risk(r, t.name) or not sends and s.grants(t.name))]   # ctrl and return send, they never install or allow anything
        b = (g or {}).get('bounds') or {}; at = c.box if c else (b['x'], b['y'], b['width'], b['height']) if b.get('width') else None; gap = lambda t: (max(t.box[0] - at[0] - at[2], at[0] - t.box[0] - t.box[2], 0), max(t.box[1] - at[1] - at[3], 0))
        if sends and at: all_ = [t for t in all_ if gap(t)[0] < 60 * z]   # it sends what is written there: its button stands above or below that text or at its end, not in another part of the window
        if not alt and not held and r.get('cls') == '#32770' and (d := s.H.ask(r['hwnd'], 0x400, ms=300) or 0) >> 16 == 0x534B: return [(s.H.title(s.H.U.GetDlgItem(r['hwnd'], d & 0xffff) or 0).replace('&', ''), 'button')]   # a dialog of Windows itself says which button return presses
        elif not alt and not held and w.kind != 'dialog' and not c: return [(t.name, 'button') for t in all_ if not THROWS.search(t.name)]   # it does not tell what has the cursor: then it may be the line beside any of them
        elif not alt and not held and w.kind != 'dialog':
            box = lambda: any(s.within(c.box, b[0]) for b in s.boxes.get(w.id, ())) and s.question(w, c.name, lambda: [c, *there])   # is it a line in a question that is drawn into the page?
            all_ = [t for t in all_ if gap(t)[0] < 260 * z and gap(t)[1] < 100 * z and t.box[0] > c.box[0] - 20 * z and t.box[1] + t.box[3] > c.box[1]]; there = things() if any(THROWS.search(t.name) for t in all_) else ()
            return [(t.name, 'button') for t in all_ if not THROWS.search(t.name) or THROWS.search(box() or '')]
        about = s.raw[w.id]['title'] + ' '.join(t.name for t in things() if t.role == 'text') if w.kind == 'dialog' and any(THROWS.search(t.name) for t in all_) else ''
        return [(t.name, 'button') for t in all_ if not THROWS.search(t.name) or THROWS.search(about)]
    def a_text(s, c): return c.role == 'field' or c.role == 'document' and not re.match(r'[\w-]+:', c.value or '')   # one with an address is a page or a message: there one reads
    def a_shell(s, w): return s.P.a_terminal(s.raw[w.id]) or bool((c := s.told(s.E.focused(.4), w)) and SHELL.search(c.name))   # does what is typed go to a shell? An editor for example has a terminal in it
    @staticmethod
    def at_once(ks):
        """What it does to hold these together, as the shortcuts that the questions know: ctrl, and then return while it is down, is ctrl+enter."""
        all_ = [O.called(p) for k in ks for p in ([k] if k[-1:] == '+' else k.split('+'))]; held = sorted({p for p in all_ if p in O.HELD}); return ['+'.join([*held, p]) for p in all_ if p not in O.HELD and not p.startswith('mouse')]
    def counts(s, k):
        """What is typed key by key is a part of the line as well. Where the cursor is taken elsewhere something new begins: a sudo in front of it is an order."""
        sign = ' ' if k == 'space' else k if len(k) == 1 else k[-1].upper() if re.fullmatch(r'shift\+.', k) else '\n' if GIVES.fullmatch(k) or GOES.fullmatch(k) else ''
        def then(t): new = t.rfind('\n') + 1; return t[:new] if k == 'ctrl+u' and os.name != 'nt' else t[:max(new, len(t) - 1)] if k == 'backspace' else (t + sign)[-5000:]
        s.typed_, s.line_ = then(s.typed_), then(s.line_)
    def weighty(s):
        """What stands in the line of a shell and has to be asked about, '' when nothing does. With what was pasted, and without it: nobody sees whether a key has really pasted something, and an echo that is not there would make a word of the order behind it."""
        return '' if s.line_ is s.agreed else next((t for t in (s.line_, s.typed_) if is_heavy(t)), '')
    def given(s, k, w, stop):
        """Does this key give a shell its line? One that has to be asked about goes to STOP first. After a no it still stands there, so it counts until it was given."""
        if k == 'ctrl+c' and os.name != 'nt' and s.line_ and s.a_shell(w): s.typed_ = s.line_ = ''   # the line is empty now. On Windows the key may only have copied something
        if not GIVES.fullmatch(k) or not s.a_shell(w): return False
        if said := s.weighty(): stop(said)
        if os.name == 'nt' or not waits(s.typed_) and not waits(s.line_): s.typed_ = s.line_ = ''
        return True
    def pasted(s, how, w, stop):
        """What was copied goes to a shell as if it were typed there: it is judged together with the line that is there already, and stays a part of it. HOW: the key, or the name of the entry."""
        if not s.a_shell(w): return
        if sys.platform == 'linux' and re.search('insert|selection', how, re.I): raise Wrong('here that pastes what is marked somewhere, not what was copied. Use ctrl+shift+v')
        q = s.H.on_board()
        if not q or q[0] != 'text': return
        whole = s.line_ + q[1]
        if said := next((t for t in (whole, s.typed_ + q[1]) if is_heavy(t)), ''): stop(said); s.agreed = whole
        s.line_ = whole
    def sure(s, k, w, things):
        """Before a key goes down: raises Wrong when the person does not want what it presses."""
        k = (s.at_once([k]) or [k])[0]   # shift+ctrl+v is ctrl+shift+v
        if k == 'win+r': raise Wrong('programs, files and addresses are started with open')
        stop = lambda said: s.may_command(w, said)
        if k in PASTING and s.a_shell(w): return s.pasted(k, w, stop)   # a command that was copied somewhere, from a page for example
        if k in ('enter', 'space') and s.E.popups(s.raw[w.id]['pid']) and (c := s.told(s.E.focused(.4), w)) and PASTES.match(c.name): s.pasted(c.name, w, stop)   # in the menu that hangs open over it
        if s.given(k, w, stop):
            if not s.P.RUN_LINE.search(s.P.short(s.raw[w.id])): return   # the desktop has a line for commands, and buttons as well: Power Off
        elif k == 'enter': s.typed_ = s.line_ = ''
        if s.P.YOLO.exists() and not s.unseen: return   # nobody is to be asked: then it need not be known either what this key would press
        for name, role in s.by_key(k, w, things):
            if k == 'enter' and role in THINGS: s.may_open(w, things, name)
            if no := s.allowed(w, name, things, role): raise Wrong(no)
            if s.yes: return   # one key presses one thing: one question
    def alone(s, w, names):
        """For a small program: the first of these that the person would have to be asked about, '' when there is none."""
        asks = lambda n: s.question(w, n, lambda: s.things(w)) if s.P.clean(n) in s.P.PLAIN or AGREES.match(n) else ''   # what does a bare Yes or OK answer there?
        if s.P.YOLO.exists(): return ''
        for n, role in names:
            q = asks(n); r = s.raw[w.id]; risk = s.risk({**r, 'title': q or r['title']}, n, role)
            if PASTES.match(n) and s.a_shell(w): return n
            if not risk and not s.grants(n, q, role): continue
            if s.P.asking(): return n
            wish = s.wills(s.kind(risk), n)
            if wish is None or not wish and (s.P.short(r), s.kind(risk)) not in s.vouched: return n
            s.P.SENT[0] = True   # it buys a hundred towers, for that is what was ordered
        return ''

    def may_sign_in(s, w):
        """A password goes to a website only when the job names that site, or when the person says so: a page can look like any other one."""
        page = (s.pages.get(w.id) or '').casefold(); name = page.split('.')[-2:][0]; sites = [h.removeprefix('www.') for h in re.findall(r'(?<![\w-])(?:[\w-]+\.)+[^\W_]+', s.whole_job().casefold(), re.A)]   # login.bank.co.uk belongs to bank.co.uk, other.co.uk does not
        if page and not any(page == h or page.endswith('.' + h) for h in sites) and not (len(name) > 3 and re.search(rf'(?<!\w){re.escape(name)}(?!\w)', s.whole_job(), re.I)): s.want(f'The AI wants to type a password on the website {page}, which your job does not name.', 'Just once', 'the password was not typed', no=f'the job does not name the website {page}, and a page can look like any other one. If that is where it belongs, the job has to say so')

    # ---- programs and commands
    def may_open(s, w, things, name='', spot=None):
        """What a double click or the return key opens in a list of files may be a program: the one of this name, or the one at this place. Windows hides the endings unless it is told otherwise: then the column with the kind of each file says it."""
        if RUNS.search(name): return s.may_run(name)
        there = things() if s.cost.get(w.id, 0) < .3 else (); x, y = (0, 0) if not spot else s.place(w, spot.box) if spot.role == 'place' else (spot.box[0] + spot.box[2] // 2, spot.box[1] + spot.box[3] // 2)
        for t in there:
            if t.name and t.role in ('item', 'row', 'cell') and (s.within((x, y, 1, 1), t.box) if spot else t.name == name):
                says = {plain(q.value or q.name) for q in there if q is not t and s.within(q.box, t.box)} - {''}; end = next((e for e in ENDS if plain(s.P.kind_of(e)) in says), '') if says and os.name == 'nt' and not RUNS.search(t.name) else ''
                if RUNS.search(t.name) or end and t.name.casefold() not in s.job.casefold(): return s.may_run(t.name + ('.' + end) * bool(end))   # who does not see the endings names it without
    def may_run(s, what, read=False):
        """A program or a script that is not installed here and that the job does not name is started only with a yes: many a file from a folder for downloads installs something without another word. READ: it is given to something that carries out whatever it is given, so its ending tells nothing."""
        f = os.path.abspath(os.path.expandvars(os.path.expanduser(what or ''))); own = [os.environ.get(k) for k in ('ProgramFiles', 'ProgramFiles(x86)', 'ProgramW6432', 'SystemRoot')] if os.name == 'nt' else ['/usr', '/bin', '/sbin', '/opt', '/snap', '/nix', '/var/lib/flatpak', '/System', '/Applications']
        if not (read or RUNS.search(what or '') or os.name != 'nt' and s.P.is_file_of_program(pathlib.Path(f))) or os.path.basename(f).casefold() in s.whole_job().casefold() or any(d and f.casefold().startswith(d.casefold() + os.sep) for d in own): return
        if s.P.asking() or not s.speaks_of(f): s.want(f'The AI wants to start this program:\n\n{what[:300]}', 'Just once', f'"{what}" was not started', no='the job does not name this program, and it is none that is installed here. If it is to be started, the job has to name it')
    def speaks_of(s, f):
        """Does the job mean this program, or say that something is to be installed? A job names it without the version, the system and the ending that stand in the name of its file."""
        stem = re.sub(r'\.\w+$', '', os.path.basename(f)); words = {re.sub(r'[\W\d_]+', ' ', stem).strip(), *(w for w in re.findall(r'[^\W\d_]{3,}', re.sub(r'(?<=[a-z])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])', ' ', stem)))}
        return any(len(w) > 1 and not GENERIC.fullmatch(w) and re.search(rf'(?<![a-zà-ÿа-я]){re.escape(w.casefold())}(?![a-zà-ÿа-я])', s.whole_job().casefold()) for w in words) or s.wills(Y.GRANT) is True
    def may_start(s, what, line, reads=False):
        """A whole command line: judged as in a terminal, and the files in it as when they are opened. READS: its program carries out what it is given to read."""
        if is_heavy(what): s.may_give(None, what, f'The AI wants to start this:\n\n{what[:300]}', 'it was not started')
        for n, f in enumerate(line): os.path.isfile(f) and (not n or os.name == 'nt' or reads) and s.may_run(f, bool(n) and reads)
    def may_command(s, w, said):
        """A command that deletes, sends or installs is asked about like a button that does."""
        if is_heavy(said): s.may_give(w, said, 'The AI wants to give this command' + (f' in "{s.raw[w.id]["title"][:80]}"' if w else '') + f':\n\n{said[:300]}', 'the command was not given')
    def may_give(s, w, said, question, instead):
        P = s.P; s.shown_first(instead); flat = lambda t: ' '.join(t.split()).casefold()
        if P.asking() or P.YOLO.exists(): P.SENT[0] = True; return s.want(question, 'Just once', instead)
        how = 'it still stands in the line, and the return key once more gives it' if said in (s.line_, s.typed_) else 'give this order once more, and it is done'
        if flat(said) not in flat(s.whole_job()) and (no := s.unwished(s.raw[w.id] if w else None, [k for k, x in COMMANDS if x.search(said)] or [Y.GRANT], ('command', said), instead, how=how)): raise Wrong(no)   # run npm i tool: there the job says the very command
        P.SENT[0] = True
