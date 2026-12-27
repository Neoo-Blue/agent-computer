"""One step for the whole of saving: pc save APP /path/name.ending. Every program here gets something into a new document, and then its files, of every kind it should know. The proof is what stands in the file.
saves.py [WORD ..]   only the programs with this word in their name.   -k   what is known of them stays known"""
import os, pathlib, re, shutil, subprocess, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent)); import pc_save as V
PC = shutil.which('pc') or str(pathlib.Path.home() / '.pc/bin/pc'); T = pathlib.Path('/tmp/pcsaves'); OUT = T / 'out'; DAY = T / 'home'
def pc(*a, text=None, secs=100):
    try: r = subprocess.run([PC, *a], input=text, capture_output=True, encoding='utf-8', errors='replace', timeout=secs, env={**os.environ, 'HOME': str(DAY)}); return r.returncode, r.stdout + r.stderr
    except subprocess.TimeoutExpired as e: return 1, (e.stdout or b'').decode(errors='replace') + f'no answer within {secs} s'
TONE = 'click audacity "Generate > Tone..."\nwait audacity Tone\n?click audacity Generate\n?click audacity OK\nwait audacity idle 10'
PROGRAMS = {  # its name for pc, how something gets into it, the files
 'GIMP': ('gimp', 'key gimp ctrl+n\nwait gimp "Create a New Image"\nclick gimp OK\nwait gimp Untitled', 'a.png a.jpg a.xcf'),
 'Inkscape': ('inkscape', 'key inkscape r\ndrag inkscape 500,300 700,420', 'a.svg a.png a.pdf'),
 'Gnumeric': ('gnumeric', 'table gnumeric "Month|Sales" "May|12" "June|30"', 'a.xlsx a.csv a.gnumeric a.ods'),
 'AbiWord': ('abiword', 'type abiword "Good morning"', 'a.docx a.odt a.rtf a.abw'),
 'Audacity': ('audacity', TONE, 'a.wav a.mp3 a.flac a.ogg'),
 'LibreOffice Writer': ('libreoffice-writer', 'type libreoffice-writer "Good morning"', 'a.odt a.docx a.pdf a.rtf'),
 'LibreOffice Calc': ('libreoffice-calc', 'table libreoffice-calc "Month|Sales" "May|12" "June|30"', 'a.ods a.xlsx a.pdf a.csv'),
 'LibreOffice Impress': ('libreoffice-impress', '?key libreoffice-impress escape', 'a.odp a.pptx a.pdf'),
 'LibreOffice Draw': ('libreoffice-draw', 'wait libreoffice-draw still', 'a.odg a.png a.svg'),
 'Kate': ('kate', 'key kate ctrl+n\ntype kate "Good morning"', 'a.txt a.html'),
 'Geany': ('geany', 'key geany ctrl+n\ntype geany "Good morning"', 'a.txt'),
 'Mousepad': ('mousepad', 'type mousepad "Good morning"', 'a.txt a.md'),
 'gedit': ('gedit', 'type gedit "Good morning"', 'a.txt'),
 'GNOME Text Editor': ('gnome-text-editor', 'type gnome-text-editor "Good morning"', 'a.txt'),
 'Scribus': ('scribus', '?click scribus OK\nkey scribus ctrl+n\nwait scribus "New Document"\nclick scribus OK\nwait scribus Document', 'a.sla a.pdf'),
 'Xournal++': ('xournalpp', 'drag xournalpp 500,300 700,420', 'a.xopp a.pdf a.png'),
 'Pinta': ('pinta', 'drag pinta 500,300 700,420', 'a.png a.jpg a.bmp'),
 'Dia': ('dia', 'wait dia still', 'a.dia a.png a.svg'),
 'Okular': ('okular', '', 'a.pdf'),
 'Evince': ('evince', '', 'a.pdf'),
 'Papers': ('papers', '', 'a.pdf'),
}
if __name__ == '__main__':
    want = [a.lower() for a in sys.argv[1:] if a != '-k']; keep = '-k' in sys.argv; T.mkdir(exist_ok=True); shutil.rmtree(OUT, ignore_errors=True); OUT.mkdir(parents=True)
    if not keep: subprocess.run([PC, 'sleep'], capture_output=True, env={**os.environ, 'HOME': str(DAY)}); shutil.rmtree(DAY, ignore_errors=True)
    DAY.mkdir(parents=True, exist_ok=True); (DAY / '.pc').mkdir(exist_ok=True); (DAY / '.pc/yolo').touch(); pc('library', 'off'); good = all_ = 0; took = []
    from PIL import Image
    Image.new('RGB', (400, 300), 'white').save(T / 'page.pdf')
    for name, (app, fill, files) in PROGRAMS.items():
        if want and not any(x in name.lower() for x in want): continue
        t = time.time(); r, said = pc('open', *((app, str(T / 'page.pdf')) if app in ('okular', 'evince', 'papers') else (app,))); opened = time.time() - t
        if fill: r, said = pc('do', text=fill); r and print(f'      {name}: ' + ' / '.join(said.splitlines())[:500])
        for f in files.split():
            p = OUT / f'{app}-{f}'; t = time.time(); r, said = pc('do', text=f'save {app} "{p}"'); s = time.time() - t; all_ += 1; ok = p.is_file() and p.stat().st_size > 0 and V.is_it(p) and 'written:' in said; good += ok; took += [s] * ok
            print(f'{"ok  " if ok else "BAD "}  {name} {f}: {s:.1f} s  ' + (re.search(r'written: \S+ (.*?)(: save|$)', said, re.M) or [said, ' / '.join(said[said.find('stopped:') + 1 and said.find('stopped:'):].splitlines())[:700]])[1][:600 if not ok else 200], flush=True)
        for w in range(3):
            if pc('close', app, 'discard')[0]: break
    print(f'{good} of {all_} files written' + (f', {sum(took) / len(took):.1f} s each on average, the longest {max(took):.1f} s' if took else '')); sys.exit(good < all_)
