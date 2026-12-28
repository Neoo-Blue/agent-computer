"""What a line for a shell of Linux or of a Mac does: heavy(line) says whether it deletes, sends, installs or ends something, or gives a right away. Then the person is asked first (pc_asks).

The line is taken apart as a shell does it (test_shell compares that with bash and zsh themselves), and a word counts only where it is an order: "man reboot" reads about it, and git commit -m "remove this"
removes nothing. Of a command that is not known here any word may be the order, so it is rather asked about once too often. What a script or a program in another language does is not looked into."""
import re

PLAIN, QUOTED = re.compile(r"""[^\s\\"'`;&|()<>$#]+"""), re.compile(r'[^\\"$`]+'); SINGLE = re.compile(r"'([^']*)'?|\$'((?:[^'\\]|\\.)*)'?", re.S); TICKS = re.compile(r'`((?:[^`\\]|\\.)*)`?', re.S)
SIGN = re.compile(r'&>>?|<<<|<<-?|[<>]\(|[<>]+[&|]?|\|[|&]?|[\n;&()]'); LOADS = re.compile(r'(?:.*/)?(?:curl|wget|fetch|aria2c)'); LOADED = re.compile(r'(?:\$\(|`)(?:[^)`]*[\s/|;&])?(?:curl|wget|fetch|aria2c)(?![\w.-])')   # what comes from the internet, put into the line
SHELL = re.compile(r'(?:ba|z|da|k|fi|a|c|tc)?sh|pwsh|powershell'); RUNS = re.compile(SHELL.pattern + r'|eval|source|\.|python[\d.]*|perl|ruby|node|php|osascript|wine\d*|mono')   # they carry out what they are given to read
BEFORE = {'then', 'do', 'else', 'elif', 'if', 'while', 'until', '!', 'coproc'}
WRAPS = re.compile(r'env|command|builtin|exec|nohup|time|nice|ionice|chrt|taskset|g?timeout|setsid|stdbuf|xargs|caffeinate|arch|noglob|chroot|unshare|busybox|sshpass|xvfb-run|systemd-run|systemd-inhibit|flatpak-spawn|python[\d.]*')   # what stands behind them is the command
ALWAYS = set('''rm rmdir unlink shred srm rmtrash gvfs-trash del delete erase remove purge drop destroy truncate flushall flushdb dropdb dropuser dd mke2fs wipefs blkdiscard
 mail mailx mutt sendmail msmtp swaks scp sftp ftp lftp publish push install uninstall upgrade installer msiexec iex ssh-copy-id sudo doas pkexec su runuser passwd chpasswd visudo
 useradd usermod userdel adduser deluser addgroup groupadd reboot poweroff halt shutdown killall killall5 pkill skill xkill'''.split())
KINDS = re.compile(r'trash(?!-list)(?:-\w+)?|(?:mkfs|newfs)\S*|(?:remove|uninstall|clear(?!-host$)|stop|send|restart)-\w+')   # the same, by how they are called
READS = set('''cat bat less more head tail ls ll la l dir eza exa tree file stat wc grep egrep fgrep zgrep rg ag ack man info help tldr apropos whatis which whereis type hash diff cmp cksum md5 md5sum shasum sha1sum sha256sum sha512sum
 du df cd pushd popd pwd echo printf say espeak history test [ [[ sort uniq cut tr awk gawk jq yq strings xxd od hexdump basename dirname realpath readlink for case select function alias export set unset read declare local let sleep date ps pgrep dmesg'''.split())
PUTS = set('cp mv mkdir touch ln sed tar zip unzip gzip gunzip vi vim nvim nano emacs pico open xdg-open pytest'.split())   # what they are given are names
ADDS = r'(?:(?:pip|tool|global|self) )?(?:(?:re|un)?install|add|require|rm|remove|unlink|del(?:ete)?|purge|erase|zap|(?:dist-|full-|safe-|system-)?upgrade|auto-?(?:remove|purge)|(?:un)?publish|purchase|lucky|refresh|override)'
KNOWN = [(re.compile(names), verbs and re.compile(f'(?:{verbs})(?= |$)'), more and re.compile(more)) for names, verbs, more in (   # what they are told to do is their first word, or it stands among the rest
    ('git', r'push|rm|send-email|filter-(?:branch|repo)|clean(?!(?: \S+)* (?:-\w*n|--dry-run))|reset(?: \S+)* --hard|branch(?: \S+)* (?:-[^\sD-]*D\S*|--delete)|stash (?:drop|clear)|checkout(?: \S+)* (?:-f|--force|--|\.)|restore(?! --staged(?: |$))|(?:remote|worktree|submodule|notes) (?:rm|remove|prune)|tag(?: \S+)* (?:-d|--delete)|reflog (?:expire|delete)', ''),
    ('gh|glab', r'(?!auth|config|extension)\S+ (?:create|new|delete|merge|close|reopen|comment|note|review|approve|edit|update|upload|set|remove|transfer|rename|archive|sync|fork|run|rerun|cancel|add|lock|unlock|ready)|api(?: \S+)* (?:(?:-X|--method)(?![ =]?GET)|-[fF]|--(?:raw-)?field|--input)\S*', ''),
    ('npm|pnpm|yarn|bun|yum|dnf5?|flatpak|conda|mamba|gem', ADDS + '|i|ci|un|up(?:date)?', ''),
    (r'apt|apt-get|aptitude|nala|zypper|apk|opkg|brew|port|mas|pip[\d.]*|pipx|uv|poetry|pdm|composer|bundle|cargo|rustup|go|snap|mise|asdf|winget|choco|scoop', ADDS + '|services (?:stop|kill)', ''),
    ('pacman|yay|paru', '', r' -(?:R|U|S(?!\w*[sigl]))\w*(?= |$)| --(?:remove|sync|upgrade)(?= |$)'), ('dpkg', '', r' (?:-[irP]|--(?:install|remove|purge|unpack))(?= |$)'), ('rpm', '', r' (?:-[iUFe]\w*|--(?:install|upgrade|erase|import))(?= |$)'),
    ('systemctl|loginctl', r'stop|disable|mask|kill|isolate|clean|revert|exit|(?:soft-)?reboot|poweroff|halt|kexec|suspend\S*|hibernate|hybrid-sleep|rescue|emergency|set-default|(?:terminate|kill)-\S+', ''), ('service|rc-service', '', ' stop$'),
    ('launchctl', 'remove|unload|bootout|disable|kill|stop|reboot', ''), ('softwareupdate', '', r' (?:-[^\si-]*i|--install)'), ('tmutil', r'(?:delete|disable|remove)\w*', ''), ('security', r'(?:delete|set|dump)-\S+|\S+-trusted-cert|authorizationdb', ''),
    ('diskutil', '', r'(?i) (?:erase|partition|reformat|zero|secure|random|delete|merge|split|resize)\w*(?= |$)'), ('(?:[sc]f|f|s?g)disk|parted', '', r'^(?!.* (?:-l|--list|-p|print)(?= |$))'), ('journalctl', '', ' --vacuum'), ('spctl', '', ' --(?:add|enable|disable|(?:master|global)-disable)(?= |$)'), ('xattr', '', r' -\w*[cd]'),
    ('crontab', '', r'^(?!.* -\w*[leh](?= |$))'), ('kill', '', r' \S+ -1$'), ('gio', r'trash(?! --list)|remove', ''), ('cp|mv|ln|tee', '', r'authorized_keys| /dev/(?:r?disk|sd|hd|nvme|mmcblk|vd)|/(?:\.|\.local/share/)Trash(?:/| |$)'),
    ('chmod', '', r'^(?: -\S+)*+ (?:[0-7]*[2367]|0*[2-7][0-7]{3}|\S{0,60}[oa][ugoa]*[+=][rwxXst]*w\S*|\S{0,60}[+=][rwxXt]*s\S*)(?= |$)'),   # everybody may write, or it runs with the rights of its owner
    ('curl', '', r' (?:-[aBfgGiIjJklLMnNOpqRsSvVZ#0-46]*(?:[dFT]|X ?(?!GET|HEAD|OPTIONS)\w)|--(?:data|json|form|upload-file|mail-)|--request[ =](?!GET|HEAD|OPTIONS)\w)'), ('wget', '', r' --(?:post|body)-| --method[ =](?!GET|HEAD)\w'), ('https?|xhs?', '(?i:post|put|patch|delete)', ''),
    ('rsync', '', r' (?:[^\s/:-][^\s/:]*:|rsync://)| --(?:delete|remove)'), ('psql|mysql|mariadb|sqlite3?|duckdb|mongo(?:sh)?|redis-cli', '', r'(?i)\b(?:drop|delete|truncate|flush(?:all|db)|dropdatabase|delete(?:one|many))\b'))]
KEY = re.compile(r'(?i)rmi?|rmdir|unlink|shred|del|delete|erase|remove|purge|prune|drop|destroy|truncate|wipe|(?:un)?install|upgrade|publish|push|upload|(?:re)?deploy|reboot|poweroff|shutdown|sudo|pkill|killall|--?(?:delete|remove|purge|destroy|unregister|(?:un)?install(?:-\w+)?)|/(?:delete|uninstall|purge|add|mir|grant|quiet)|(?:delete|remove|destroy|terminate|kill)-\w[\w-]*|\w+:(?:delete|remove|destroy)')
DOWN = re.compile(r' down(?: \S+)* (?:-v|--volumes)(?= |$)')   # what the containers have kept goes with them
APPLE = re.compile(r'(?i)\b(?:shut down|restart|log out|delete|empty (?:the )?trash|send|with administrator privileges)\b')
WRITES = re.compile(r'>(?:/dev/(?:tcp|udp|r?disk|sd|hd|nvme|mmcblk|vd)|.*authorized_keys)')

def commands(line, note=True):
    """Every single command in it, also those inside $(..), `..` and <(..): [its words without the quotes, '|' when another one tells it what to read and '<' when a file does, the files with < or > before their names, or
    instead the text itself where that stands in the line]. NOTE: does # begin a remark? In bash it does, what a person types into the shell of a Mac goes on as words."""
    # ponytail: between (( and )) bash runs a $(..) even where it stands between two ', and refuses the sum afterwards. That one is not seen here
    line = re.sub(r'\r\n?', '\n', line); out, left, i, loads = [], [], 0, 0
    def put(c): nonlocal loads; loads += any(LOADS.fullmatch(w) for w in c[0]); out.append(c)
    def group(fed=''): nonlocal i; n = loads; run(')', fed); return f"$({'curl' * (loads > n)})"
    def part(quoted=False):
        """What comes next of a word, without the quotes."""
        nonlocal i; c, two = line[i], line[i:i + 2]; m = None
        if c == '\\': i += 2; return '' if two[1:] == '\n' else two if quoted and two[1:] not in '"\\$`' else two[1:] or c
        if two == '$(': i += 2; return group()
        if c == '`':
            m, n = TICKS.match(line, i), loads; i = m.end(); [put(q) for q in commands(re.sub(r'\\([\\$`])', r'\1', m[1]), note)]; return f"$({'curl' * (loads > n)})"
        if not quoted and (c == '"' or two == '$"'):
            i = line.index('"', i) + 1; t = ''
            while line[i:i + 1] not in ('"', ''): t += part(True)
            i += 1; return t
        if not quoted and (m := SINGLE.match(line, i)): i = m.end(); return re.sub(r'\\([\\\'"?])', r'\1', m[2]) if m[1] is None else m[1]
        m = (QUOTED if quoted else PLAIN).match(line, i); i = m.end() if m else i + 1; return m[0] if m else c
    def run(end='', fed=''):
        nonlocal i, left; feds, texts = [fed], []; now, word, at, to = [[], fed, []], None, 0, ''
        while True:
            c = line[i:i + 1]; m = SIGN.match(line, i); s = m[0] if m else ''
            if word is not None and (s or not c.strip()):   # the word has ended
                raw = line[at:i]
                if to in ('<<', '<<-'): texts.append((now[2], word, raw == word, to)); to = ''
                elif to: now[2].append(to[0] + word); to = ''
                elif raw in ('{', '}'): put(now); feds.append(now[1]) if raw == '{' else feds[1:] and feds.pop(); now = [[], feds[-1], []]
                elif not (s[:1] in ('<', '>') and raw.isdigit()): now[0].append(word)   # 2>file
                word = None
            if not c: put(now); return
            if not s:
                if c.isspace(): i += 1
                elif word is None and line.startswith('\\\n', i): i += 2   # the line goes on
                elif word is None and note and c == '#': i = line.find('\n', i) % (len(line) + 1)
                else:
                    if word is None: word, at = '', i
                    word += part()
                continue
            i = m.end()
            if s[-1] == '(': now[0].append(group('|' if s[0] == '>' else now[1] * (s == '('))); texts += left * (s == '(')
            elif s[0] in '<>' or s[:2] == '&>':
                to = s if s[:2] == '<<' else '<' if s[0] == '<' else '>'
                if s[0] == '<': now[1] = now[1] or '<'
            else:
                if s != '\n' or now[0] or now[2] or now[1] != '|': put(now); now, to = [[], '|' if s in ('|', '|&') else feds[-1], []], ''   # a | at the end of a line waits for the next one
                if s == ')' == end: left = texts; return
                for files, last, runs, how in texts * (s == '\n'):   # the text begins on this line and goes as far as its last word
                    e = re.compile('^' + '\t*' * (how == '<<-') + re.escape(last) + '$', re.M).search(line, i); stop = e.start() if e else len(line); files.append('<' + line[i:stop])
                    while runs and i < stop: part(True)
                    i = e.end() if e else stop
                if s == '\n': texts.clear()
    run(); return out
def waits(line):
    """Does the shell wait for more of it, for the end of a text for example? Then what is typed next is no line of its own."""
    return any(commands(line + '\nx', note)[-1] != [['x'], '', []] for note in (True, False))
def nexts(q, i):
    """Where behind Q[i] the order may stand: the first word that is no option, no number and sets nothing. Right behind an option it may also be what belongs to that: then the one after it as well."""
    out = []
    for j in range(i + 1, len(q)):
        if re.match(r'-|\w+=|\d|\{\}', q[j]): continue
        out.append(j)
        if q[j - 1][:1] != '-': break
    return out
def heavy(line, deep=0):
    try: return deep > 4 or any(weighs(*c, deep) for note in (True, False)[:1 + ('#' in line)] for c in commands(line, note))
    except RecursionError: return True   # who packs so many brackets or shells into each other is asked about
def weighs(q, fed, files, deep):
    """Is this one, of commands, to be asked about?"""
    if any(WRITES.match(f) for f in files): return True
    at, been = [(0, fed)], set(); told = ''.join(' ' + f[1:] for f in files if f[0] == '<')
    while at:
        i, fed = at.pop()
        if i in been or i >= len(q): continue
        been.add(i); w, own = q[i], q[i + 1:]
        if len(been) > 50: return True
        if w in BEFORE or re.match(r'\w+=', w): at.append((i + 1, fed)); continue
        if re.match('!.', w): return True   # what was given before is given again, and nobody sees here what that was
        name = w.rsplit('/', 1)[-1].lower(); rest = ''.join(' ' + re.sub(r'\s', '\1', x) for x in own); known = next((k for k in KNOWN if k[0].fullmatch(name)), None)
        if own[:1] in (['--help'], ['--version']) or name == 'command' and re.match(r' -\w*[vV]', rest): continue   # it tells about itself, or where something lies
        if name in ALWAYS or KINDS.fullmatch(name): return True
        if known:
            if known[1] and any(known[1].match(rest, sum(len(x) + 1 for x in q[i + 1:j]) + 1) for j in nexts(q, i)) or known[2] and known[2].search(rest + told): return True
            continue
        if name in READS: continue
        if 'authorized_keys' in rest: return True
        if name in PUTS: continue
        plain = [x for x in own if x[:1] != '-']; shell = SHELL.fullmatch(name)
        if RUNS.fullmatch(name) and (any(LOADED.search(x) for x in own) or fed == '|' and (shell or not plain)): return True
        if shell and any(heavy(x, deep + 1) for x in plain * any(re.fullmatch(r'(?i)-\w*c|-command', x) for x in own) + [f[1:] for f in files if f[0] == '<']): return True
        if name in ('eval', 'watch', 'parallel') and heavy(' '.join(own), deep + 1): return True
        if name in ('ssh', 'nc', 'ncat', 'netcat', 'socat', 'telnet') and fed and '</dev/null' not in files: return True   # what it reads it sends
        if name == 'ssh':
            j = 0
            while j < len(own) and own[j][:1] == '-': j += 2 if re.fullmatch(r'-[46AaCfGgKkMNnqsTtVvXxYy]*[bcDEeFIiJLlmOopQRSWw]', own[j]) else 1   # an option that has something behind it
            if heavy(' '.join(own[j + 1:]), deep + 1): return True
        elif name == 'osascript':
            says = ' '.join(own) + told
            if APPLE.search(says) or any(heavy(x, deep + 1) for x in re.findall(r'do shell script "((?:[^"\\]|\\.)*)', says)): return True
        elif name in ('find', 'fd', 'fdfind'):
            if ' -delete' in rest: return True
            at += [(i + 2 + j, '') for j, x in enumerate(own) if re.fullmatch(r'-(?:exec|ok)(?:dir)?|-[xX]|--exec(?:-batch)?', x)]
        elif WRAPS.fullmatch(name): at += [(j, '' if name == 'xargs' else fed) for j in nexts(q, i)]
        elif not shell:
            if DOWN.search(rest) or any(KEY.fullmatch(x) or re.search(r'\s', x) and heavy(x, deep + 1) for x in own): return True
            at += [(i + 1 + j, '') for j, x in enumerate(own) if SHELL.fullmatch(x.rsplit('/', 1)[-1]) or x in ('ssh', 'eval')]   # what runs in a container, or as somebody else
    return False
