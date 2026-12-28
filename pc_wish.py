"""What has the person ordered? What they have said is done without another question, whatever it is: reply to Anna, buy two tickets, delete the old ones.

Pressing a button that pays, sends, deletes or gives a right away is one of six KINDS of thing that cannot be taken back. says(text, kind) looks for it in the words of the job:
  True    it is ordered there, in any words that mean it, in any of the languages that pc knows
  None    it is said there that this is not to be done: write the mail, but do not send it
  False   nothing is said of it

Where words speak for both, what is wished counts: "delete the old ones, but do not delete the photos" is an order to delete, and which ones is for whoever carries it out to know."""
import re

PAY, SEND, THROW, GRANT, LEAVE, JOIN = 'pay', 'send', 'throw', 'grant', 'leave', 'join'
WHY = {PAY: 'it pays or orders something', SEND: 'it sends or publishes something', THROW: 'it takes something away', GRANT: 'it gives a right away or installs something', LEAVE: 'it ends what is at work on this computer', JOIN: 'it subscribes to something'}

# which kind it is, by the word that was found on what is to be pressed. The first one that fits; what fits none of them sends something
KINDS = [(k, re.compile(x, re.I)) for k, x in (
    (JOIN, r'^subscribe|abonnier|^\W*(立即)?(订阅|訂閱)'),
    (THROW, r'delet|remov|eras|uninstall|unsubscribe|empty|trash|bin\b|lösch|entfern|deinstall|papierkorb|abbestell|supprim|effac|désinstall|corbeille|elimin|borrar|quitar|desinstal|papelera|exclu|apag|rimuov|cancell|disinstall|cestino|удал|очист|删除|刪除|移除|清空|卸载|回收站|废纸篓|垃圾|削除|삭제|제거'),
    (PAY, r'pay|buy|purchas|donat|order|check ?out|transfer|\bbid\b|booking|reserv|kauf|zahl|bestell|überweis|pflichtig|zur kasse|achet|command|virer|compra|pagar?|pedido|acquist|ordine|prenotaz|купить|оплат|заказ|支付|付款|购买|購買|下单|下單|转账|轉帳|结账|結帳|订单|訂單|结算|結算|抢购|購入|注文|支払|결제|구매|주문'))]
def kind_of(word): return next((k for k, r in KINDS if r.search(word)), SEND)

W = r'(?:\w+ )'   # a word in between
def table(t): return {k: re.compile('|'.join(x.strip() for x in v.replace('{{', '\0').replace('}}', '\1').replace('{W}', W).replace('\0', '{').replace('\1', '}').split('\n')), re.I) for k, v in t.items()}
DO = table({   # what means the very thing. A line for each language: en, de, fr, es, it, pt, ru, zh, ja, ko
    SEND: r"""\b(?:send(?:s|ing)?|sent|(?<!the )(?<!a )(?<!this )(?<!that )(?<!my )(?<!our )(?<!his )(?<!her )(?<!blog )(?<!new )(?<!last )(?<!next )(?<!old )(?<!oldest )(?<!first )(?<!guest )post(?:s|ing|ed)?|publish\w*|tweet\w*|submit\w*|shar(?:e|es|ing)|upload\w*|forward\w*|hand (?:it |them )?in|turn (?:it |them )?in|broadcast\w*|deliver\w*|deploy\w*|push(?:es|ing)?)\b
        \b(?:send(?:e|en|est|et)|(?:ab|ver|zu)send\w*|(?:ab|ver|zu)?schick\w*|(?:ab|ver)?gesendet|geschickt|(?:ab|ver|zu)zu(?:schicken|senden)|post(?:e|en|est)|veröffentlich\w*|(?:hoch|ein|weiter)(?:zu)?(?:laden|reichen|leiten)|teil(?:e|en) mit)\b
        \b(?:envo[iy]\w*|expédi\w*|publi(?:e|er|ez|ons)|post(?:er|ez)|partag\w*|transmet\w*|transfér\w*|télévers\w*|soumet\w*)\b
        \b(?:env[ií](?!o\b)\w*|m[aá]nd(?:a|ar|e|en|al[eao]s?|ar[lsm]\w*|[aá]\w*)|publi(?:ca|que|car|quen)\w*|compart\w*|reenv[ií]\w*|entreg(?:a|ar|ue)\w*)\b
        \b(?:invi(?:a|are|ate|ar\w+|al[aeio]|agli|ami)|mand(?:are|ate|agli|ale)|spedi(?:sci|re|te|r\w+)|pubblic(?:a|are|h\w+|al\w)|condivid\w*|inoltr\w*)\b
        \b(?:envi(?:e|em|ar|á-l\w+)|compartilh\w*|partilh\w*|encaminh\w*|submet\w*)\b
        \b(?:отправ\w*|отошл\w*|отсыла\w*|пошл\w*|посла\w*|присла\w*|опублик\w*|публик\w*|вылож\w*|размест\w*|перешл\w*|подел\w*|загруз\w*)\b
        发(?:送|出|给|布|表|帖|推|微|邮|消息|信息|短信|一|个|封|张|份|条(?=.?[消信短微评朋推动语])|了|吧|过去|到|朋友圈|$|(?=[，。；！？、,.;!?\s]))|(?<![邮快])寄(?!件人|存|宿)|提交|上传|上傳|分享|转发|轉發|公布|群发|送出|傳送|传送|發(?:送|出|給|佈|布|表|帖|$)
        送(?:信|っ|り|る|付|れ|ろ|ら)|投稿|公開|シェア|共有|アップロード|提出|転送|発信|ツイート
        보내|보낼|보낸|전송|발송|게시|올려|올리|공유|업로드|제출""",
    PAY: r"""\b(?:pay(?:s|ing)?|paid|buy(?:s|ing)?|bought|purchas\w*|(?<!in )order(?:s|ing)?(?! (?:of|by|to)\b)|(?<!the )(?<!a )check(?:ing)? ?out|book(?:ing)?(?= (?:an?|the|me|us|my|our|it|this|that|two|three|four|\d+|seats?|tickets?|rooms?|tables?|flights?|hotels?)\b)|reserv(?:e|es|ing)|donat\w*|rent(?:ing)?|renew\w*|transfer\w*|top up|bid|spend)\b
        \b(?:(?:ein)?kauf\w*|(?:ein)?zukaufen|bezahl\w*|zahl(?:e|t)|bestell\w*|buch(?:e|en|st|t)|reservier\w*|überweis\w*|spend(?:e|en|est)|miet(?:e|en)|verlänger\w*|auflad\w*)\b
        \b(?:achet\w*|achèt\w*|pay(?:er|ez|ons)|paie\w*|command(?:e|er|ez)|réserv\w*|vir(?:e|er|ez)|virement\w*|louer|loue|renouvel\w*)\b
        \b(?:compr(?:a|ar|e|en|es|ar\w+|al\w+)|pag(?:a|ar|ue|uen|ues|al\w+)|pid(?:e|a)|pedir|encarg\w*|reserv(?:a|ar|e|en)|transfier\w*|transferir|alquil\w*|renuev\w*|renovar)\b
        \b(?:compr(?:are|ate|ami|al\w+)|acquist\w*|pag(?:are|hi|ate|al\w+)|ordin(?:a|are|ate|al\w+)|prenot\w*|trasferi\w*|noleggi\w*|rinnov\w*)\b
        \b(?:pag(?:ue|uem)|encomend\w*|transfir\w*|alug\w*|renov(?:e|ar))\b
        \b(?:куп(?:и|ить|ите|ишь)|покуп\w*|оплат\w*|заплат\w*|закаж\w*|заказать|заброни\w*|переведи\w*|перевести|пожертв\w*|продли\w*)\b
        买|買|购(?:买|入|票|物(?!车|車))|購(?:買|入)|付(?:款|钱|費|费|掉|账|了|清)|支付|缴费|交费|下单|下單|订(?!阅|閱|书机|正)|訂(?!閱)|预约|转账|轉帳|汇款|打钱|充值|续费|捐(?:款|赠|钱)|打赏|租(?:一|个|辆|车|房)|抢(?:票|购)|拍下|结账|結帳|结算
        買(?:っ|い|う|え|わ|お)|購入|注文|支払|払(?:っ|い|う|え|わ)|予約|振り?込|送金|寄付|課金
        구매|구입|사\s?(?:줘|주세요)|결제|주문|예약|예매|송금|이체|기부""",
    THROW: r"""\b(?:delet\w*|remov\w*|eras(?:e|es|ing)|empt(?:y|ies|ying)|clear(?:s|ing)?|clean(?:s|ing)?|uninstall\w*|throw\w* {W}{{0,3}}(?:away|out)|trash(?:es|ing)?|discard\w*|cancel\w*|unsubscrib\w*|wip(?:e|es|ing)|tid(?:y|ies|ying)|get\w* rid of|purg(?:e|es|ing)|prun(?:e|es|ing)|drop(?:s|ping)?|replac\w*|overwrit\w*|reset\w*|revok\w*|format (?:the |my |this )?(?:disk|drive|stick|card|usb))\b
        \b(?:(?:zu)?lösch\w*|gelöscht|entfern(?:e|en|st|t)|leer(?:e|en|st)|deinstallier\w*|wegwerf\w*|wegzuwerfen|wirf\w* {W}{{0,5}}weg|aufräum\w*|aufzuräumen|räum\w* {W}{{0,5}}auf|bereinig\w*|stornier\w*|kündig\w*|abbestell\w*|verwerf\w*|verwirf|zurücksetz\w*|ersetz\w*|überschreib\w*)\b
        \b(?:supprim\w*|effac\w*|enlev\w*|enlèv\w*|vid(?:e|er|ez)|désinstall\w*|jet(?:te|er|ez)|annul\w*|résili\w*|désabonn\w*|nettoy\w*|nettoi\w*|retir(?:e|er|ez)|réinitialis\w*|remplac\w*)\b
        \b(?:elimin\w*|b[oó]rr\w*|quit(?:a|ar|e)\w*|vac[ií]\w*|desinstal\w*|cancel\w*|anul\w*|limpi\w*|descart\w*|restable\w*|reemplaz\w*|sustitu\w*)\b
        \b(?:cancell\w*|rimuov\w*|svuot\w*|disinstall\w*|butt\w* via|puli(?:sci|re|te)\w*|annull\w*|disdi\w*|scart\w*|sostitu\w*)\b
        \b(?:exclu\w*|apag\w*|remov\w*|esvazi\w*|limp(?:e|ar|a)|substitu\w*)\b
        \b(?:удал\w*|очист\w*|сотри\w*|стере\w*|стира\w*|убер\w*|убрать|выброс\w*|отмен\w*|отпиш\w*|отписа\w*|сброс\w*|замен\w*)\b
        删|刪|移除|清(?:空|理|除|掉)|卸载|扔|丢(?:掉|弃|进|到)|去掉|去除|抹掉|擦除|取消|退订|退掉|撤销|重置|替换|覆盖|格式化
        削除|消(?:し|す|せ|そ|さ|去)|捨て|取り除|除去|空に|アンインストール|片付け|キャンセル|解除|解約|初期化|置き?換え
        삭제|지워|지우|제거|비워|비우|버려|버리|취소|해지|초기화""",
    GRANT: r"""\b(?:allow\w*|grant\w*|permit\w*|permission\w*|authori[sz]\w*|trust\w*|install\w*|set(?:ting)? {W}{{0,3}}up|setup|enabl\w*|accept\w*|agree\w*|activat\w*|(?:turn|switch)\w* {W}{{0,3}}on|connect\w*|pair(?:s|ing)?|sign(?:ing)? {W}?in|log(?:ging)? ?{W}?in|login|sign {W}?up|regist\w+|updat\w*|upgrad\w*|run(?:s|ning)?|execut\w*)\b
        \b(?:erlaub\w*|gewähr\w*|zulass\w*|zuzulassen|vertrau\w*|installier\w*|einricht\w*|einzurichten|richt\w* {W}{{0,5}}ein|aktivier\w*|einschalt\w*|einzuschalten|schalt\w* {W}{{0,5}}(?:ein|an)|akzeptier\w*|zustimm\w*|stimm\w* {W}{{0,5}}zu|verbind\w*|anmeld\w*|anzumelden|meld\w* {W}{{0,5}}an|einlogg\w*|aktualisier\w*|ausführ\w*|auszuführen|führ\w* {W}{{0,5}}aus)\b
        \b(?:autoris\w*|accord(?:e|er|ez)|permet\w*|activ(?:e|er|ez)|connect\w*|confiance|configur\w*|mets? {W}{{0,4}}à jour|mett\w* {W}{{0,4}}à jour|exécut\w*)\b
        \b(?:permit\w*|autoriz\w*|conced\w*|instal(?:a|ar|es?|al\w+)|activ(?:a|ar|al\w+)|acept\w*|con[eé]ct\w*|configur\w*|actualiz\w*|ejecut\w*|inici\w* sesión|habilit\w*)\b
        \b(?:consent\w*|autorizz\w*|permett\w*|install(?:a|are|ate|al\w+)|attiv\w*|accett\w*|connett\w*|colleg\w*|aggiorn\w*|esegui\w*|abilit\w*)\b
        \b(?:ativ(?:e|ar|a)|aceit\w*|atualiz\w*|execut\w*)\b
        \b(?:разреш\w*|позвол\w*|предостав\w*|установи\w*|доверя\w*|доверь\w*|включ\w*|прими\w*|принять|соглас\w*|подключ\w*|войди\w*|войти|обнови\w*|запуст\w*|активир\w*)\b
        允许|允許|准许|授权|授權|授予|信任|安装|安裝|装(?:上|好|一|个|完|到)|启用|开启|激活|同意|接受|连接|连上|配对|登录|登陆|登入|注册|更新|升级|运行|执行
        許可|承認|信頼|インストール|有効に|同意|接続|ログイン|サインイン|アップデート|実行
        허용|권한|승인|신뢰|설치|활성화|동의|연결|로그인|업데이트|실행""",
    LEAVE: r"""\b(?:lock(?:s|ing)?|suspend\w*|sleep|hibernat\w*|log(?:ging)? ?{W}?(?:out|off)|sign(?:ing)? {W}?out|shut\w* ?{W}{{0,3}}down|power\w* ?{W}{{0,3}}(?:off|down)|turn\w* {W}{{0,3}}off|restart\w*|reboot\w*|switch user|kill\w*|stop(?:s|ping)?|terminat\w*|end (?:the |this |that )?(?:process|task|program|service))\b
        \b(?:sperr\w*|abmeld\w*|abzumelden|meld\w* {W}{{0,5}}ab|(?:he)?runterfahr\w*|(?:he)?runterzufahren|fahr\w* {W}{{0,5}}(?:he)?runter|ausschalt\w*|auszuschalten|schalt\w* {W}{{0,5}}aus|neu ?(?:zu)?start\w*|start\w* {W}{{0,5}}neu|ruhezustand|bereitschaft|beend\w*|stopp\w*)\b
        \b(?:verrouill\w*|en veille|déconnect\w*|étein\w*|étei\w*|redémarr\w*|arrêt\w*)\b
        \b(?:bloque\w*|suspend\w*|cerr\w* (?:la )?sesión|apag\w*|reinici\w*|det[eé]n\w*)\b
        \b(?:blocc\w*|sospend\w*|disconnett\w*|spegn\w*|riavvi\w*|arrest\w*)\b
        \b(?:encerr\w*|deslig\w*|reinici\w*)\b
        \b(?:заблокир\w*|спящ\w*|выйти|выйди\w*|выключ\w*|перезагруз\w*|перезапуст\w*|останов\w*|заверши\w*)\b
        锁(?:屏|定|上|住)|挂起|睡眠|休眠|注销|登出|退出登录|关机|關機|关(?:掉|闭)?(?:电脑|计算机)|重启|重新?启动|停止|停掉|结束(?:进程|程序|任务)|切换用户
        ロック|スリープ|休止|ログアウト|サインアウト|シャットダウン|電源|再起動|停止
        잠[그가]|절전|로그아웃|종료|재시작|재부팅|전원|중지""",
    JOIN: r"""\b(?:subscri(?:b|p)\w*|follow(?:s|ing)?|join(?:s|ing)?|sign {W}?up|regist\w+|enrol\w*)\b
        \b(?:abonnier\w*|abo|anmeld\w*|anzumelden|registrier\w*|beitret\w*|beizutreten)\b
        \b(?:abonn\w*|inscri\w*|rejoin\w*)\b
        \b(?:suscr[ií]\w*|únete|unirse|regístr\w*|registrar\w*)\b
        \b(?:abbon\w*|iscriv\w*|registra\w*)\b
        \b(?:assin(?:e|ar|a)|inscrev\w*)\b
        \b(?:подпиш\w*|подписа\w*|зарегистрир\w*|вступ\w*)\b
        订阅|訂閱|关注|加入|报名|注册
        登録|購読|フォロー|参加
        구독|가입|등록|팔로우"""})
MEANT = table({SEND: r"""\b(?:repl(?:y|ies|ying)|respond\w*|answer\w*|notif(?:y|ies|ying)|contact(?:s|ing)?|(?:remind|inform|tell|ask|thank|message|text|e-?mail|warn|invite|write|let)(?:s|ing)?(?= (?!me\b|us\b|it\b|him\b in\b)(?:to |the |my |our |his |her |their |them|him|her|all |every|(?-i:[A-Z]))(?!\w* in (?:the|a)\b))|(?:writ(?:e|es|ing)|compos\w+|leav(?:e|ing)|make) {W}{{0,4}}(?:e-?mails?|mails?|messages?|letters? to|sms|texts? to|comments?|reviews?|repl(?:y|ies)|posts?|tweets?|invitations?)|congratulat\w*|comment(?:s|ing)? (?:on|under|below)|vote\w*|rsvp|apply|regist\w+)\b
        \b(?:(?:be)?antwort(?:e|en|est)|schreib\w* (?!mir\b|uns\b|in\b|auf\b|den text\b|das\b)|benachrichtig\w*|informier\w* (?!mich|uns)|sag\w* (?!mir\b|uns\b)(?-i:[A-ZÄÖÜ]|ihm|ihr|ihnen|dem|der)|frag\w* (?!mich\b|uns\b)|erinner\w* (?!mich\b|uns\b)|lad\w* {W}{{0,5}}(?:ein|hoch)|leit\w* {W}{{0,5}}weiter|reich\w* {W}{{0,5}}ein|bedank\w*|bewert(?:e|en))\b
        \b(?:répond\w*|écri\w* (?:à|au|aux|lui|leur|un mail|un message|une lettre)|écris-(?:lui|leur)|di(?:s|tes|re) (?:à|au|aux)|demand\w* (?:à|au|aux)|prév(?:iens|en)\w*|inform(?:e|er|ez)|invit(?:e|er|ez)|remerci\w*)\b
        \b(?:respond(?:e|er|a|el\w+)|contest(?:a|ar|e|al\w+)|escrib\w* (?:a|al|un correo|un mensaje)|escríb\w*|dile\w*|avis(?:a|ar|al\w+)|pregúnt\w*|invit(?:a|ar|al\w+)|agradec\w*)\b
        \b(?:rispond\w*|scriv\w* (?:a|al|alla|un messaggio|una mail)|scrivi(?:gli|le)|di(?:gli|lle)|avvis\w*|invit(?:are|al\w+)|ringrazi\w*)\b
        \b(?:respond(?:a|am)|escrev\w* (?:para|ao|à|um email|uma mensagem)|avise\w*|convid\w*|agradeç\w*)\b
        \b(?:ответ(?:ь|ить|ьте)\w*|напиш\w*|написать|сообщи\w*|пригла\w*|поблагодар\w*|скажи (?!мне|нам))
        回复|回覆|回信|答复|回(?:他|她|它|一?[封条个])|(?:给|給|跟|对|對|向)(?!我)[^，。；！？,.;!?\n]{{1,14}}?(?:写|寫|留言|说|說|讲|打招呼|道歉|道谢|问好)|告诉(?!我)|告訴(?!我)|通知(?!我)|联系|聯絡|邀请|邀請|评论|評論|留言|感谢|提醒(?!我)|私信|写(?:一?封|个)?(?:信|邮件|郵件|评论|评价)
        返信|返事|返答|答えて|伝えて|知らせて|連絡|招待|コメント
        답장|답변|회신|알려(?! ?줘)|전해|초대|댓글|연락"""})   # what comes to the same: whoever writes to somebody wants it to arrive
DRAFT = re.compile(r'\b(drafts?|entw(u|ü)rf\w*|brouillons?|borrador\w*|bozz[ae]|rascunhos?|черновик\w*)\b|草稿|下書き|초안', re.I)   # a mail that is to be a draft is written, and that is all

# A no belongs to a word when it stands in the same part of the sentence before it, with nothing but small words in between: do not click the send button. With others in between it may belong to them:
# do not close it send it. Then neither is sure. And a no that means something else is none: do not forget to send, if it does not work delete it
def lines(t): return re.compile(''.join(x.strip() for x in t.split('\n')), re.I)
SMALL = """(?:(?:should|must|may|might|can|could|will|would|is|are|was|were|been|being|gets?|ever|yet|even|just|really|actually|automatically|simply|also|want|need|have|allowed|supposed|going|to|you|it|them|him|her|me|anything|be|get|let|make|do|try|go|press|hit|click|tap|use|choose|select|on|the|a|an|any|that|this|button|accidentally|immediately|now|already|directly|for|by|mistake
    |automatisch|sofort|gleich|jetzt|schon|noch|sie|ihn|es|die|der|das|den|dem|zu|auf|einfach|drücken|le|la|les|lui|leur|encore|de|tout|suite|automatiquement|lo|los|las|se|nos|te|todavía|aún|ya|li|gli|ancora|mi|ti|ci|di|o|os|as|lhe|ainda|его|её|ее|их|пока|ещё|еще|сразу|надо|нужно|мне|ему|ей)[\\s"'“”„«»-]+){0,5}["'“„«]?"""
NOT = r"""(?:\b(?:do|does|did|must|should|shall|will|would|can|could|may|need|is|are|be)(?:n.?t| not|not)|\bwon.?t|\bdont|\bnot(?! only)|\bnever|\bwithout|\bnothing|\bavoid|\brefrain from|\binstead of|\brather than|\bunder no circumstances
    |\bnicht(?! nur)|\bnie(?:mals)?|\bohne|\bkein\w*|\bnichts|\b(?:an)?statt|\bauf keinen fall|\bunter keinen umständen
    |\bn['’]|\bne|\bpas|\bjamais|\bsans|\bau lieu de|\brien
    |\bno(?= (?:(?:me|te|se|nos|le|les|lo|la|los|las) ){0,2}[^\s]*$)|\bnunca|\bjam[aá]s|\bsin|\ben (?:vez|lugar) de
    |\bnon|\bmai|\bsenza|\binvece di|\bnão|\bnao|\bsem|\bem vez de
    |\bне(?! только)|\bнельзя|\bбез|\bникогда|\bвместо|\bни в коем случае)[\s-]*"""
SURE, FAR = lines(NOT + SMALL + '$'), lines(NOT + SMALL + r'(?:[^\s,;:.!?()]+[\s-]+){0,3}' + SMALL + '$')
FIRST = lines(r"""\b(?:(?:stop|halt|pause|wait)(?: \w+){0,3}|ask(?: me)?(?: \w+){0,2}|(?:check|confirm) with me(?: \w+){0,2}|(?:show|tell)(?: \w+)? me(?: \w+){0,3}|let me (?:see|check|look|confirm|know)(?: \w+){0,3}|(?:show|tell) me(?: \w+){0,3}) (?:before|until I)\b(?:(?!\b(?:and|then)\b)[^,.;]){0,30}$
    |\b(?:stopp?\w*|halt\w*|warte\w*|frag\w* mich|zeig\w* (?:mir|es mir|sie mir))(?: \w+){0,3},? bevor\b[^,.;]{0,30}$|\b(?:arrête\w*|attends?|demande\w*-moi|montre\w*-moi)[^,.;]{0,30} avant (?:de|d['’])[^,.;]{0,20}$|\b(?:para|detente|espera|pregúntame|muéstrame)[^,.;]{0,30} antes de[^,.;]{0,20}$|\b(?:fermati|aspetta|chiedimi|mostrami)[^,.;]{0,30} prima di[^,.;]{0,20}$""")   # stop before you pay, ask me before sending it
BARE = re.compile(r'\bno[\s-]+$', re.I)   # no sending, no payment. But: if there are no tickets left send me a mail
VOID = re.compile(r"forget|fail to|hesitat|afraid|vergiss|vergess|vergiß|zöger|oubli|hésit|olvid|dimentic|esque[cç]|забу|忘|\bonly\b|\bnur\b|seulement|\bsólo\b|\bsolo\b|только", re.I)
WHEN = re.compile(r"\b(if|when|whenever|unless|where|wenn|falls|sobald|si|quand|lorsque|cuando|se|quando|если|когда|which|who|die|der|das|qui|que|которы\w*)\b|\bthat (is|are|was|were|do|does|did|I|we|you)\b|如果|若|要是|当", re.I)
AFTER = lines(r"""\s*(?:(?:is|are|was|were)(?: not|n.?t)\b|(?:\w+ )?(?:nothing|nobody|no one|none|neither)\b|no (?!later|longer|more than|matter)\w+|(?:\w+ ){0,4}nicht(?=\s*(?:$|[.!?,;\n]|(?:ab|weg|an|ein|aus|auf|zu|hoch|neu|weiter|runter|herunter|zurück|mit)\b))(?![^.!?]*\bsondern\b)|(?:\w+ )?(?:nichts|niemand\w*|kein\w*)\b|(?:pas|rien|jamais|personne|aucun\w*)\b|(?:nada|nadie|ningun\w*|niente|nulla|nessun\w*)\b)
    |[しせさらわかがばまきぎ]{0,2}(?:ない|ません|ず(?:に|$)|なく)|(?:する|す|う|る)?(?:な(?!い|ら|ど|が)|のはやめ|のはだめ)|하?지\s?(?:마|말|않)
    |(?:它|他|她|了)?(?:之|以)?前[^。！？.!?\n]{0,8}(?:停|等|问|確認|确认|告诉|让我|给我看|先)|[^，。；！？,.;!?\n]{0,6}(?:那一步|那步|页面)?(?:就停|停下|停住|为止)|(?:する)?前に[^。！？\n]{0,8}(?:止|聞|確認|見せ|待)""")
NOBODY = re.compile(r'\s*(nothing|nobody|no one|none|(\w+ )?(nicht|nichts|niemand\w*)(?=\s*($|[.!?,;\n]))|pas\b|rien\b|personne\b|nada\b|nadie\b|niente\b|nessuno\b|ない|ません|지\s?(마|말|않))', re.I)   # tell nobody. But: tell Anna that nothing has changed
WITHIN = re.compile(r'\b(not|nicht|nichts|kein\w*|niemals|nie)\b', re.I)   # Starte den Computer nicht neu
CJK_NO = r"(?:不要|不用|不必|不能|不可以?|不准|不许|不許|不得|不想|别|別|勿|禁止|切勿|无需|无须|不(?!同|错|少|一样|明|良|过|论|管|仅|但|光|只|断|久|如|料|好意思)|没有?(?!用)|暂不|避免|以免)(?:真的?|现在就|马上就|直接|自动|随便)?"; CJK_STOP = '就|再|然后|而是|而且|并且|之后|以后|后|的|但|只是|忘|直接|马上|立刻|立即|尽快'
CJK_SURE = re.compile(CJK_NO + r'(?:(?:把|将|將)[^，。；！？,.;!?\n]{1,20}?|(?:(?!' + CJK_STOP + r')[^，。；！？,.;!?\s]){0,3}?)["“”‘’「」『』《》]?$|(?:안|못)\s?$'); CJK_FAR = re.compile(CJK_NO + r'(?:(?!' + CJK_STOP + r')[^，。；！？,.;!?\s]){0,8}?$')
BREAK = re.compile(r"[.!?](?=\s|$)|[;:\n。；：！？()（）,，、]|\b(?:but|then|and|und|aber|dann|et|mais|puis|y|pero|luego|ma|poi|e|mas|depois|и|но|а|потом|sondern|sino|sinon)\b", re.I)
ASIDE = re.compile(r"\b(not|never|n.t|nicht|niemals|nie|no|non|não|не)\s*,[^,.;:!?\n]{1,40},", re.I)   # do not, under any circumstances, send it

def says(text, kind, name=''):
    """Is this to be done? NAME: what stands on the button, for a job may name it itself: press "Go live"."""
    text = ASIDE.sub(r'\1', re.sub(r'\s+', lambda m: '\n' if '\n' in m[0] else ' ', text or '')); own = re.compile(r'(?<!\w)' + re.escape(name.strip()) + r'(?!\w)', re.I) if len(name.strip()) > 3 else None
    def found(nobody, *of):
        """The best that is said with any of these words: 2 it is wished, 0 it is not to be, 1 there is a no that may belong to something else. None: they are not there."""
        best = None
        for r in of:
            for m in r.finditer(text) if r else ():
                best = max(best or 0, 2 - denied(text, m, nobody))
                if best == 2: return 2
        return best
    sure = found(AFTER, DO.get(kind), own)
    if sure is not None: return {2: True, 1: False, 0: None}[sure]   # answer the mail, but do not send the answer: the very word counts more than what only means the same
    meant = found(NOBODY, MEANT.get(kind)); return None if meant == 0 else meant == 2 and not DRAFT.search(text)
def denied(text, m, nobody):
    """Is there a no that belongs to this word? 2 yes, 1 perhaps, 0 no."""
    start = max((b.end() for b in BREAK.finditer(text, 0, m.start())), default=0); before = text[start:m.start()]
    if nobody.match(text, m.end()) or WITHIN.search(m[0]) and not re.match(r'[^.!?\n]*\bsondern\b', text[m.end():]): return 2
    if VOID.search(before[-60:]): return 0
    whole = text[max((b.end() for b in re.finditer(r'[.!?](?=\s|$)|[;\n。；！？]', text[:m.start()])), default=0):m.start()]   # stop, before you send it: a comma may stand in there
    if f := FIRST.search(whole): return 0 if re.search(r"(n.t|\b(not|never|without|no need to|nicht|nie|ohne|sans|sin|senza))\b[^,.;]{0,20}$", whole[:f.start()], re.I) else 2
    for r, much in ((CJK_SURE, 2), (SURE, 2), (BARE, 2), (CJK_FAR, 1), (FAR, 1)):
        if n := r.search(before): return 0 if WHEN.search(before[:n.start()]) else much
    return 0
