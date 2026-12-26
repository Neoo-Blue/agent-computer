"""The three things that count, on Linux, with a stop watch (test/mastery.py is the same exam for Windows):
  learning    nothing is known of a program: how long until everything it can do is known, from the moment it is started
  afterwards  a whole job, from starting the program to the finished file, in one go, without looking or learning. The proof is in the file, not on the screen
jobs.py [WORD ..]   only the programs with this word in their name.   -k   what is known of them stays known: only the jobs"""
import csv, gzip, json, os, pathlib, re, shutil, sqlite3, subprocess, sys, time, wave, zipfile
PC = shutil.which('pc') or str(pathlib.Path.home() / '.pc/bin/pc'); T = pathlib.Path('/tmp/pcjobs'); OUT = T / 'out'
DAY = pathlib.Path('/tmp/pcjobs-home'); HOME = DAY / '.pc'  # a home as on the first day: every program shows what it shows somebody new. GIMP then has a list of 2127 entries that nobody sees, and once took 22 s to be learned
def pc(*a, text=None, secs=100):
    try: r = subprocess.run([PC, *a], input=text, capture_output=True, encoding='utf-8', errors='replace', timeout=secs, env={**os.environ, 'HOME': str(HOME.parent)}); return r.returncode, r.stdout + r.stderr
    except subprocess.TimeoutExpired as e: return 1, (e.stdout or b'').decode(errors='replace') + f'no answer within {secs} s'
def known(app):
    try: return json.loads((HOME / 'maps' / f'{app}.json').read_text('utf-8'))
    except (OSError, ValueError): return {}
def picture(p):
    from PIL import Image
    im = Image.open(p).convert('RGB'); return im.size, im.getpixel((im.width // 2, im.height // 2))
def tone(p, secs=2, hz=440):
    import math, struct
    with wave.open(str(p), 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(22050); w.writeframes(b''.join(struct.pack('<h', int(9000 * math.sin(i * hz * 6.2832 / 22050))) for i in range(22050 * secs)))
def rows(db): return sqlite3.connect(db).execute('select name, year from books order by year').fetchall()
JOBS = {  # what it is called, its map, what must be known afterwards (name, keys), the job, its proof
 'Geany (GTK 3, an editor)': ('Geany', 'geany', [('Replace', 'ctrl+h'), ('Save As...', ''), ('Close All', 'ctrl+shift+w')], f'''
open Geany
key geany ctrl+n
type geany <<END
one apple
two apples
three apples
END
key geany ctrl+h
wait geany Replace
type geany apple "Search for:"
type geany pear "Replace with:"
type geany on "Replace All"
click geany "In Document"
click geany "File > Save As..."
wait geany "Save File"
type geany "{OUT}/fruit.txt" "Name:"
key geany return
''', lambda: (OUT / 'fruit.txt').read_text().split() == 'one pear two pears three pears'.split()),
 'Gnumeric (GTK 3, a spreadsheet)': ('Gnumeric', 'gnumeric', [('Save As', 'ctrl+shift+s'), ('Print...', 'ctrl+p')], f'''
open Gnumeric
table gnumeric "Month|Sales" "January|12" "February|30" "Sum|=B2+B3"
key gnumeric ctrl+shift+s
wait gnumeric "Save"
type gnumeric "{OUT}/sales.gnumeric" "Name:"
key gnumeric return
''', lambda: '=B2+B3' in (x := gzip.open(OUT / 'sales.gnumeric', 'rt').read()) and 'February' in x),
 'GIMP (GTK 2, pictures)': ('GIMP', 'gimp', [('Export As...', 'ctrl+shift+e'), ('Fill with FG Color', 'ctrl+,'), ('Flatten Image', '')], f'''
open GIMP
key gimp ctrl+n
wait gimp "Create a New Image"
type gimp 640 "Width:"
type gimp 400 "Height:"
click gimp OK
click gimp "Edit > Fill with FG Color"
key gimp ctrl+shift+e
wait gimp "Export Image"
type gimp "{OUT}/black.png" "Name:"
key gimp return
wait gimp "Export Image as PNG"
click gimp Export
''', lambda: picture(OUT / 'black.png') == ((640, 400), (0, 0, 0))),
 'Inkscape (GTK 3, drawings)': ('Inkscape', 'inkscape', [('Save As...', 'ctrl+shift+s'), ('Group', 'ctrl+g'), ('Rotate 90\u00b0 CW', '')], f'''
open Inkscape
key inkscape ctrl+a
key inkscape r
drag inkscape 500,300 700,420
key inkscape ctrl+shift+s
wait inkscape "Select file to save to"
type inkscape "{OUT}/box.svg" "Name:"
key inkscape return
wait file "{OUT}/box.svg" 9
''', lambda: '<rect' in (OUT / 'box.svg').read_text()),
 'Audacity (wxWidgets, sound)': ('Audacity', 'audacity', [('All', 'ctrl+a'), ('Tone...', '')], lambda: f'''
open Audacity
click audacity "Generate > Tone..."
wait audacity Tone
click audacity {'Generate' if 'Export Other' in json.dumps(known('audacity')) else 'OK'}
wait audacity idle 20
save audacity "{OUT}/tone.wav"
''', lambda: (OUT / 'tone.wav').stat().st_size > 100000),
 'Kate (Qt, KDE)': ('Kate', 'kate', [('Save As...', 'ctrl+shift+s'), ('Replace...', 'ctrl+r')], f'''
open Kate
key kate ctrl+n
type kate <<END
red green
green blue
END
key kate ctrl+shift+s
wait kate "Save File"
type kate "{OUT}/colours.txt" "{'Name:' if 'KDE' in os.environ.get('XDG_CURRENT_DESKTOP', '') else 'File name:'}"
key kate return
''', lambda: (OUT / 'colours.txt').read_text().split() == 'red green green blue'.split()),
 'DB Browser for SQLite (Qt)': ('DB Browser for SQLite', 'db-browser-for-sqlite', [('New Database...', 'ctrl+n'), ('Write Changes', 'ctrl+s')], f'''
open "DB Browser for SQLite" "{T}/library.db"
click sqlitebrowser "Execute SQL"
type sqlitebrowser "insert into books values ('Walden', 1854);"
key sqlitebrowser ctrl+return
key sqlitebrowser ctrl+s
''', lambda: rows(T / 'library.db') == [('Emma', 1815), ('Walden', 1854)]),
 'Meld (GTK 3, two files side by side)': ('Meld', 'meld', [('Save', 'ctrl+s')], f'''
open Meld "{T}/a.txt" "{T}/b.txt"
key meld alt+left
click meld "File > Save All"
''', lambda: (T / 'a.txt').read_text() == (T / 'b.txt').read_text()),
}
def shut(app):  # everything of it, the dialogs first
    for _ in range(6):
        if 'no open window' in pc('close', app, 'discard')[1]: return
        time.sleep(.3)
def fresh(keep=False):
    if HOME.parent == DAY: pc('sleep'); time.sleep(1); keep or shutil.rmtree(DAY, True); HOME.mkdir(parents=True, exist_ok=True); (HOME / 'library-mode').write_text('off')
    shutil.rmtree(T, True); OUT.mkdir(parents=True); tone(T / 'tone.wav'); (T / 'a.txt').write_text('one\ntwo\nthree\n'); (T / 'b.txt').write_text('one\n2\nthree\n')
    d = sqlite3.connect(T / 'library.db'); d.execute('create table books (name text, year integer)'); d.execute("insert into books values ('Emma', 1815)"); d.commit(); d.close()
def exam(jobs):
    keep = '-k' in sys.argv; only = [a.lower() for a in sys.argv[1:] if a[0] != '-']; bad = 0; plain = lambda s: re.sub(r'\W+', ' ', s.lower()).strip(); fresh(keep); sums = []
    for name, (start, app, must, job, proof) in jobs.items():
        if only and not any(w in name.lower() for w in only): continue
        first = 0; miss = []; have = {}
        if not keep:
            for d in ('maps', 'know'): (HOME / d / f'{app}.json').unlink(missing_ok=True)
            t = time.time(); code, said = pc('study', *start.rsplit(' ', 1)) if start.endswith(' admin') else pc('study', start); first = time.time() - t; end = time.time() + 2
            while not known(app).get('items') and time.time() < end: time.sleep(.05)  # what was learned is written down after the answer
        def gaps(): have = {plain(e[0]): e[3] for e in known(app).get('items', {}).values()}; return have, [n for n, c in must if plain(n) not in have or c and any(have.values()) and have[plain(n)] != c]  # GIMP 3 tells the keys of none of its commands
        have, miss = gaps()
        if not keep: shut(app); time.sleep(1)
        job = job() if callable(job) else job
        t = time.time(); code2, said2 = pc('do', text=job.strip() + '\n'); end = time.time() + 5; ok = False; second = time.time() - t
        while not ok and time.time() < end:
            try: ok = bool(proof())
            except (OSError, ValueError, KeyError, sqlite3.Error, EOFError) as e: ok = False
            ok or time.sleep(.1); second = time.time() - t if ok else second
        while miss and time.time() < t + second + 5: time.sleep(.2); have, miss = gaps()  # Kate begins with a page of welcome: its menus hold more once a document is open, and that is learned after the answer
        n = len(re.findall(r'(?m)^\d+ ', said2)); fine = ok and code2 == 0 and not miss and first < 30; bad += not fine; sums.append((first, second, n))
        print(f'{"ok   " if fine else "WRONG"} {name}: ' + (f'learned in {first:.1f} s, ' if not keep else '') + f'{len(have)} commands{", missing " + str(miss) if miss else ""}; the job, {n} steps with the start, {second:.1f} s' + ('' if ok and code2 == 0 else ':\n' + '\n'.join('        ' + x[:300] for x in said2.strip().splitlines()[-14:])), flush=True)
        miss and not keep and print('\n'.join('      learning: ' + x[:200] for x in said.strip().splitlines()[:8]))
        slow = [x for x in said2.splitlines() if (m := re.search(r'\((\d+\.\d) s\)$', x)) and float(m[1]) > .9]; slow and print('      slow: ' + ' | '.join(x[:110] + ' ' + x[-7:] for x in slow))
        shut(app)
    print('all of them' if not bad else f'{bad} not yet', '' if not sums else f'| learning {sum(a for a, _, _ in sums) / len(sums):.1f} s, a job {sum(b for _, b, _ in sums) / len(sums):.1f} s, a step {sum(b for _, b, _ in sums) / max(1, sum(n for _, _, n in sums)):.2f} s on average'); return bool(bad)
if __name__ == '__main__': sys.exit(exam(JOBS))
