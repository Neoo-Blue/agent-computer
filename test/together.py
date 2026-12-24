# Several programs at the same time. Every job here is done twice, its parts one after the other and then all at once, and both times each part must be right.
#   python test/together.py [NAME ..] [--dev | --pc C:/old/pc.py] [--show]      as in parts.py
import bench as B; from bench import *; from PIL import Image
JOBS = []
def job(f): JOBS.append(f); return f
def saved(path, key='f12', window='Save As'): return f'key {key}\nwait "{window}"\ntype "{path}"\nkey return\nwait "{pathlib.Path(path).stem}"\n'  # below a [name] the program need not be said
COUNT = [0]
def new(name): COUNT[0] += 1; p = pathlib.Path(name); return T / f'{p.stem}-{COUNT[0]}{p.suffix}'  # no two jobs save under the same name
def written(*text): return ''.join(f'type "{t}"\nkey return\n' if t else 'key return\n' for t in text)
def both(parts, end='', last=None):
    """PARTS: {name: (steps for a file with this ending, the check)}. END: steps that need what the parts have made."""
    out = []
    for way in ('after', 'once'):
        made = {n: f(way) for n, f in parts.items()}; t = time.perf_counter()
        if way == 'after': ok = all([bool(do(f'[{n}]\n{s}[end]\n')) for n, (s, _) in made.items()])
        else: ok = bool(do(''.join(f'[{n}]\n{s}' for n, (s, _) in made.items()) + '[end]\n'))
        secs = time.perf_counter() - t; right = {n: bool(until(c, 6)) for n, (_, c) in made.items()}; out.append((secs, right)); B.P.tidy(BEFORE)
        if not all(right.values()): print(f'   {way}: wrong: {", ".join(n for n, r in right.items() if not r)}')
    print(f'   one after the other {out[0][0]:.1f} s, at the same time {out[1][0]:.1f} s'); return all(all(r.values()) for _, r in out)
BEFORE = {w["id"] for w in E.windows()}

def letter(way):
    f = new('letter.docx'); t = ['The garden behind the library', 'Since spring eleven neighbours have looked after the beds behind the library. They grow beans, herbs and far too many courgettes.', 'Whoever wants to help comes on Saturday at ten. Gloves are there.']
    return 'open Word\nclick "Blank document"\nwait Document\nkey ctrl+alt+1\n' + written(*t) + saved(f), lambda: [p for p in words(f) if p] == t and 'Heading1' in xml(f)
def harvest(way):
    f = new('harvest.xlsx')
    return f'open Excel\nclick "Blank workbook"\nwait Book\ntable "Bed|Kilos|Price" "Beans|14|3.5" "Herbs|2|12" "Courgettes|31|1.8" "Sum|=SUM(B2:B4)|=SUMPRODUCT(B2:B4,C2:C4)"\nkey ctrl+home\n' + saved(f), lambda: (c := cells(f))['A4'] == 'Courgettes' and float(c['B5']) == 47 and abs(float(c['C5']) - 128.8) < .01
def slides(way):
    f = new('talk.pptx')
    def right():
        z = zipfile.ZipFile(f); s = ['|'.join(re.findall(r'<a:t>([^<]*)', z.read(n).decode())) for n in sorted(z.namelist()) if re.fullmatch(r'ppt/slides/slide\d+\.xml', n)]
        return len(s) == 2 and 'A garden for all' in s[0] and 'What grows there' in s[1] and 'Beans' in s[1]
    return 'open PowerPoint\nclick "Blank Presentation"\nwait Presentation\nclick "Click to add title"\ntype "A garden for all"\nkey ctrl+return\ntype "Behind the library"\nkey ctrl+m\nclick "Click to add title"\ntype "What grows there"\nkey ctrl+return\ntype "Beans"\nkey return\ntype "Herbs"\nkey escape\n' + saved(f), right
def drawing(way):
    f = new('garden.png')
    def right():
        im = Image.open(f).convert('RGB'); return im.size == (600, 400) and im.getpixel((300, 40)) == (153, 217, 234) and im.getpixel((300, 380)) == (34, 177, 76)
    return f'draw paint size=600x400 "save={f}" <<SVG\n<svg viewBox="0 0 300 200"><rect width="300" height="200" fill="#99d9ea"/><path d="M0 150 Q75 130 150 150 T300 150 V200 H0 Z" fill="#22b14c" stroke="black" stroke-width="3"/><circle cx="235" cy="45" r="24" fill="#fff200" stroke="#ff7f27" stroke-width="4"/><path d="M110 150 L110 95 L160 65 L210 95 L210 150 Z" fill="#ed1c24" stroke="black" stroke-width="3"/><rect x="148" y="112" width="24" height="38" fill="#ffffff" stroke="black" stroke-width="3"/></svg>\nSVG\n', right
def notes(way):
    f = new('notes.txt'); t = ['Saturday', '- water the herbs', '- bring the ladder']
    return 'open notepad\nkey ctrl+n\n' + written(*t) + saved(f, 'ctrl+shift+s', 'Save as'), lambda: [l for l in f.read_text('utf-8-sig').splitlines() if l] == t
def page(way):  # a page that needs its time, as those of a shop do
    f = new('seeds.txt'); h = T / 'seeds.html'
    h.write_text('<!doctype html><title>Seeds</title><h1>Seeds</h1><label>What <input id=q></label> <button onclick="setTimeout(()=>{o.textContent=q.value+\' 2.40 a bag, 17 left\'},1500)">Look</button><p id=o></p>', 'utf-8')
    return f'web <<END\nnew_tab(r"{h.as_uri()}"); wait_for_load(); fill("What", "Beans"); click("Look"); wait_for("17 left")\nopen(r"{f}", "w").write(js("o.textContent"))\nEND\n', lambda: f.read_text() == 'Beans 2.40 a bag, 17 left'
@job
def three_offices(): return both({'word': letter, 'excel': harvest, 'powerpoint': slides})
@job
def all_kinds(): return both({'word': letter, 'excel': harvest, 'paint': drawing, 'notepad': notes, 'web': page})
@job
def two_windows():  # two windows of one program: each part keeps to its own
    def one(way): return notes(way)
    def two(way):
        f = new('other.txt'); t = ['Sunday', '- nothing at all']; return 'open notepad\nkey ctrl+n\n' + written(*t) + saved(f, 'ctrl+shift+s', 'Save as'), lambda: [l for l in f.read_text('utf-8-sig').splitlines() if l] == t
    return both({'notepad: one': one, 'notepad: two': two})
if __name__ == '__main__':

    sys.exit(run(JOBS, 'together'))
