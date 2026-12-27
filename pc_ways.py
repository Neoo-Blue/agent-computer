"""What was learned by doing it: in this window, this order, that came of it. Kept for each program and each website, on this computer only, and never believed without a look: whoever uses a
step again announces what has to come of it, and it is checked like any other.

  w = Ways(folder)
  w.step(place, window, order, came)        something was done and this came of it
  w.failed(place, window, order, instead)   this does not lead there. Said the next time, so that nobody tries it again
  w.job(sentence, places, orders, secs)     a whole job that was done, step by step as it went in the end. Of a game also what it came to
  w.known(sentence, places)                 what is worth knowing before such a job, in the language of the orders

PLACE: the program, or the website: whose window it is. What was typed is kept only with whole jobs, and what went into a field for a password not at all."""
import json, os, re, threading, time

STEPS, JOBS, LINES = 400, 40, 60    # so much is kept of one program, and so many lines the model is told at most
MOVES = 'left|right|up|down|home|end|pageup|pagedown|backspace|delete|space'
SECRET = re.compile(r'pass(?:w|phrase|code)|kennwort|passwort|mot de passe|contrase|senha|parola|\bpin\b|密码|口令|パスワード|암호|пароль', re.I)

def secrets(job):
    """What the job itself calls a password: what stands behind that word and a sign (password: x), and without a sign only what is no plain word (password blue-7, not password manager). It is told and kept nowhere, whether it ever gets into a field or not."""
    out = set()
    for m in re.finditer(rf'(?:{SECRET.pattern})\w*(\s*(?:[:=：是为為]|\b(?:is|ist|lautet|est|es)\b)\s*|\s*(?=["“„«])|\s+|(?<=[\u4e00-\u9fff])(?=[!-~]))(?:["“„«]([^"“”»]+)|(\S+))', job, re.I):
        w = m[2] or re.split(r'[，。；、]', m[3])[0].rstrip('.,;:!?)'); out |= {w} if m[2] or m[1].strip() or re.search(r'[\W\d_]', w) else set()
    return out
def form(title, kind='window'):
    """What stays of a title when the document in it is another one: the part behind the last dash of a window, the words of a dialog without its numbers and names of files."""
    t = re.sub(r'^[*\u25cf\u2022\s]+', '', title or ''); t = re.split(r'\s[-\u2013\u2014|]\s', t)[-1] if kind == 'window' else t
    t = re.sub(r'"[^"]*"|\S+\.[a-z0-9]{2,5}\b|\S*[\\/]\S*', '..', t, flags=re.I); return re.sub(r'\d+', '#', t).strip()[:80]
def bare(order):
    """An order without what was written into it."""
    if re.match(r'(type)\b', order): return None
    return re.sub(r'^((?:fill|pick)\s.*?=\s*)(?!>)(?:".*"|.*?(?=\s*=>|$))', r'\1".."', order)   # the keys behind it belong to the step
def words(s):
    s = re.sub(r'"[^"]*"|\S*[\\/]\S*|\d+', ' ', s.casefold()); out = {w for w in re.findall(r'[^\W\d_]{3,}', s) if w.isascii()}
    for run in re.findall(r'[^\x00-\u2e7f\s]{2,}', s): out |= {run[i:i + 2] for i in range(len(run) - 1)}   # Chinese has no gaps between its words: two signs at a time
    return out - {'the', 'and', 'with', 'into', 'that', 'this', 'from', 'then', 'for', 'its', 'open', 'please'}
def like(a, b):
    """How much one job is like another one: by its words, and less when both name an address and it is another one."""
    at = lambda s: (m := re.search(r'https?://([^\s/:"]+)[^\s/"]*(/[^\s?#"]*)?', s)) and (m[1].casefold().removeprefix('www.'), (m[2] or '').strip('/.,').casefold()); p, q = at(a), at(b); k = 1 if not p or not q or p == q else .6 if p[0] == q[0] else .3
    a, b = words(a), words(b); return k * 2 * len(a & b) / (len(a) + len(b)) if a and b else 0

class Ways:
    def __init__(s, folder): s.program = ''; s.folder = folder; s.lock = threading.Lock(); s.books = {}; s.fresh = set()   # FRESH: of whom something was learned here. Only that is written: another job may have learned something about the others meanwhile
    def file(s, place): return os.path.join(s.folder, re.sub(r'[^\w.-]+', '_', place.casefold())[:80] + '.json')
    def book(s, place):
        if place not in s.books:
            try:
                with open(s.file(place), encoding='utf-8') as f: b = json.load(f)
                if not isinstance(b.get('steps'), dict) or not isinstance(b.get('jobs'), list): raise ValueError
            except (OSError, ValueError, AttributeError): b = dict(place=place, steps={}, jobs=[])
            s.books[place] = b
        return s.books[place]
    def save(s, place):
        os.makedirs(s.folder, exist_ok=True); p = s.file(place); t = f'{p}.{os.getpid()}.new'
        with open(t, 'w', encoding='utf-8') as f: json.dump(s.books[place], f, ensure_ascii=False, indent=0)
        for wait in (0, .05, .2):   # somebody else may just be reading it
            time.sleep(wait)
            try: os.replace(t, p); return
            except PermissionError: pass
        os.remove(t)
    def step(s, place, window, order, came, ok=True, secs=0):
        o = bare(order.split('=>')[0].strip()); came = ' '.join(came.split())   # a line of its own among what is KNOWN could say anything
        if not place or not o or re.search(r'\d+,\s*\d+|^\w+ \[?\d+\]?$', o) or re.fullmatch(rf'(key|hold)(\s+(\w+\+)*({MOVES}|[\d.]+s?|x\d+))+', o): return   # a place in a picture, a number in a list: tomorrow it is something else. And that keys move the cursor everybody knows
        with s.lock:
            s.fresh.add(place); b = s.book(place); k = f'{window}|{o}'; e = b['steps'].setdefault(k, dict(window=window, order=o, came='', ok=0, bad=0, secs=0)); e['last'] = round(time.time())
            if ok: e['ok'] += 1; e['came'] = came or e['came']; e['secs'] = round(max(secs, e['secs'] * .7), 1); e.pop('instead', None)
            else: e['bad'] += 1; e['instead'] = came[:160]; e['aim'] = order.split('=>', 1)[1].strip()[:120] if '=>' in order else ''
            if len(b['steps']) > STEPS:
                for old in sorted(b['steps'], key=lambda k: (b['steps'][k]['ok'] > 0, b['steps'][k]['last']))[:STEPS // 10]: del b['steps'][old]
    def failed(s, place, window, order, instead): s.step(place, window, order, instead, ok=False)
    def job(s, sentence, places, orders, secs, said=''):
        """ORDERS: the lines that went well, in their order. What stands behind a field for a password is left out."""
        kept = [re.sub(r'=\s*(?!>)".*?"(?=\s*=>|$)', '= ".."', o) if SECRET.search(o.split('=')[0]) else o for o in orders]
        kept = [re.sub(r'^(click|double|right|hover|fill|pick|set|scroll) \[?\d+\]?(?=\s|$)', r'\1 (a thing without a name)', o) for o in kept]   # its number is another one tomorrow
        with s.lock:
            for place in dict.fromkeys(p for p in places if p):
                s.fresh.add(place); b = s.book(place); same = next((j for j in b['jobs'] if j['job'] == sentence), None); n = (same or {}).get('times', 0) + 1
                if same: b['jobs'].remove(same)
                b['jobs'].append(dict(job=sentence, orders=kept[:120], places=[p for p in dict.fromkeys(places) if p], secs=round(secs, 1), times=n, last=round(time.time()), **(dict(said=' '.join(said.split())[:300]) if said and any(o.startswith('react\n') for o in kept) else {}))); b['jobs'] = b['jobs'][-JOBS:]
    def close(s):
        with s.lock:
            for p in s.fresh: s.save(p)
    def every(s):
        try: names = [f for f in os.listdir(s.folder) if f.endswith('.json')]
        except OSError: names = []
        for f in names:
            try:
                with open(os.path.join(s.folder, f), encoding='utf-8') as h: b = json.load(h)
                if isinstance(b['steps'], dict) and isinstance(b['jobs'], list): s.books.setdefault(b['place'], b)
            except (OSError, ValueError, KeyError, TypeError): pass
        return list(s.books.values())
    def lines(s, place, most=LINES):
        """What each step in the windows of a program has led to: what worked, and what did not."""
        steps = sorted(s.book(place)['steps'].values(), key=lambda e: (-e['ok'], -e['last'])); out = {}
        for e in steps:
            if e['came'] and (e['ok'] > e['bad'] or 'instead' not in e): out.setdefault(e['window'], []).append(f'{e["order"]} => {e["came"]}' + (f'   (takes {e["secs"]:.0f} s)' if e['secs'] > 3 else ''))
            elif e['bad'] and 'instead' in e: out.setdefault(e['window'], []).append(f'NOT {e["order"]}' + (f' for {e["aim"]}' if e.get('aim') else '') + f': {e["instead"]}')
        rows = []
        for w, ls in out.items(): rows.append(f'in "{w}":'); rows += ['  ' + l for l in ls[:14]]
        return rows[:most]
    def known(s, sentence, places=()):
        books = s.every(); jobs = {}
        for b in books:
            for j in b['jobs']:
                f = like(sentence, j['job'])
                if f > .35: jobs[j['job']] = max(jobs.get(j['job'], (0,))[0], f), j
        top = max((f for f, _ in jobs.values()), default=0); best = [j for f, j in sorted(jobs.values(), key=lambda x: (-x[0], -x[1]['last']))[:2] if f > .75 * top]; out = []
        for j in best:
            out.append(f'KNOWN: a job like this went so, in {j["secs"]:.0f} s: {j["job"]}')
            best_ = next((o for o in reversed(j['orders']) if o.startswith('react\n')), '')   # the last one of a job was written by somebody who knew the most
            for o in j['orders'][:LINES]:
                if not o.startswith('react\n'): out.append('  ' + o)
                elif not s.program: s.program = best_[6:].removesuffix('\nend'); out += ['  react known'] + ['  | ' + l for l in s.program.split('\n')]   # it can be started as it is, without being written once more
                else: out.append('  react known' if o[6:].removesuffix('\nend') == s.program else '  react (another program)')
            if j.get('said'): out.append(f'  It came to this: {j["said"]}')   # a program that got nowhere is written anew, and the easy level is chosen: it cannot be seen from the program itself
        named = [b['place'] for b in books if len(b['place']) > 3 and re.search(rf'(?<!\w){re.escape(b["place"].removeprefix("web_"))}(?!\w)', sentence, re.I)]   # the job itself speaks of this program or website
        for p in dict.fromkeys([p for j in best for p in j.get('places', [])] + named + [p for p in places if p]):
            rows = s.lines(p, LINES - min(len(out), LINES - 15))
            if rows: out += [f'KNOWN of {p}, each step was seen to do this:'] + rows
        return '\n'.join(out)
