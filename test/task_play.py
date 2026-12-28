"""pc task without its model: what it would write is written down here as a play, so nobody has to be signed in. What counts is what truly happened. For Linux and Mac; the real jobs are in task_jobs.py.

  python test/task_play.py [window editor path] [--show]

A small program stands in for Claude Code (PC_CLAUDE): it answers with the next piece of the play, and when an order went wrong with "go on", so that the others have their turn as well."""
import json, os, pathlib, re, shutil, subprocess, sys, tempfile, time
if '--system-prompt-file' in sys.argv:   # called as the model
    play = pathlib.Path(os.environ['PC_PLAY']); pieces = play.read_text('utf-8').split('\n---\n'); told = open(f'{play}.told', 'a', encoding='utf-8')
    def out(**d): sys.stdout.write(json.dumps(d) + '\n'); sys.stdout.flush()
    for line in sys.stdin:
        m = json.loads(line)
        if m['type'] == 'control_request': m['request']['subtype'] == 'initialize' and out(type='control_response', response=dict(request_id=m['request_id'], subtype='success', response=dict(account=dict(apiProvider='firstParty')))); continue
        text = ' '.join(p['text'] for p in m['message']['content'] if p['type'] == 'text'); told.write(text + '\n====\n'); told.flush(); wrong = text.startswith('WRONG'); more = 'ON HOLD:' in text
        for l in ('go on' if wrong and more else pieces.pop(0) if pieces else 'stop "the play is over"').split('\n'): out(type='stream_event', event=dict(delta=dict(type='text_delta', text=l + '\n'))); time.sleep(.02)
        out(type='result', subtype='success', usage={})
    sys.exit()
import basics as B
MAC = sys.platform == 'darwin'; D = B.D; SHOW = '--show' in sys.argv; desk = os.environ.get('XDG_CURRENT_DESKTOP', ''); CMD = 'cmd' if MAC else 'ctrl'; HERE = pathlib.Path(__file__).resolve()
def play(name, *orders, secs=150):
    """-> (what went wrong, seconds)"""
    f = D / f'{name}.play'; f.write_text('\n'.join(orders), 'utf-8'); me = D / 'model'; me.write_text(f'#!/bin/sh\nexec "{sys.executable}" "{HERE}" "$@"\n'); me.chmod(0o755)
    t = time.time(); r = subprocess.run([str(B.PC), 'task', f'The play {name}'], capture_output=True, encoding='utf-8', errors='replace', timeout=secs, env={**os.environ, 'PC_CLAUDE': str(me), 'PC_PLAY': str(f), 'PC_TASK_WAIT': '0'}); said = r.stdout + r.stderr
    if SHOW: print(re.sub(r'(?m)^', '     ', said.strip())[:9000], flush=True)
    return [l.strip()[:260] for l in said.splitlines() if '<-' in l], time.time() - t
def window():
    A = B.A; p = B.begin(); lines = {
        'a box to tick': ('click "Remember me" => "Remember me" on', lambda: B.is_('check', True)), 'one of two': ('click "Large" => "Large" on', lambda: B.is_('large', True)), 'a drop-down list': ('pick "Country" = "Chile"', lambda: B.is_('combo', 'Chile')),
        'a number field': ('fill "Count" = "7"', lambda: B.is_('num', 7)), 'a text field': ('fill "Name" = "Anna Bell"', lambda: B.is_('name', 'Anna Bell')), 'a field of several lines': ('fill "Remarks" = "just a remark"', lambda: B.is_('long', 'just a remark')),
        'a page with a tab': ('click "Second page" => "On the second page"\nclick "On the second page" => ?', lambda: B.last('second')), 'a list': ('click "green" => ?', lambda: B.is_('list', ['green'])), 'a menu': ('click "File" => "New sheet"\nclick "New sheet" => ?', lambda: B.last('new')),
        'a menu inside a menu': ('click "File" => "Export"\nclick "Export" => "As picture"\nclick "As picture" => ?', lambda: B.last('picture')), 'a double click': ('double "Press me" => ?', lambda: B.last('Left2')), 'the right button': ('right "Press me" => ?', lambda: B.last('Right1')),
        'a shortcut': (f'key {CMD}+n => ?', lambda: B.last('new')), 'dragged and dropped': ('drag "Drag me" -> "Drop here" => ?', lambda: B.last('blue card')), 'a button out of sight': ('scroll "Far away" => ?\nclick "Far away" => ?', lambda: B.last('far')),
        'words that are typed where the cursor is': (f'click "Name" => ?\nkey {CMD}+a => ?\ntype "Zoë 你好 €"', lambda: B.is_('name', 'Zoë 你好 €')), 'an explanation under the pointer': ('hover "Press me" => "counts how often"', None)}
    for what, (orders, proof) in lines.items():
        no, secs = play('window', orders); B.check(f'{what} ({secs:.1f} s)', not no if proof is None else proof(), (no, B.state()['log'][-4:]))
        if proof and no: print('     but it was told:', no)
    p.kill()
def editor():
    """A new text, saved under a whole path that is typed into the window for saving, then opened again by such a path"""
    o = D / 'out'; o.mkdir(); (o / 'other.txt').write_text('an old one\n'); name = 'TextEdit' if MAC else 'kate' if 'KDE' in desk else 'gnome-text-editor' if 'GNOME' in desk else 'mousepad'; new = [f'key {CMD}+n => ?'] if MAC or name == 'kate' else []; first = 'list.rtf' if MAC else 'list.txt'; save = 'key cmd+s => ?' if MAC else 'key ctrl+shift+s => window "Save"'
    no, secs = play('new', f'open "{name}" => ?', *new, 'type "Buy milk and bread"', save, f'type "{o}/{first}" enter => file "{o}/{first}"'); f = o / first; B.check(f'a new text is saved under a whole path ({secs:.1f} s)', B.until(lambda: 'Buy milk and bread' in f.read_text()), (no, [x.name for x in o.iterdir()]))
    no, secs = play('again', f'open "{name}" => ?', f'key {CMD}+o => ?', f'type "{o}/other.txt" enter => window "other"', f'key {CMD}+a => ?', 'type "a new one"', f'key {CMD}+s => ?'); B.check(f'one that is there is opened by its path, and changed ({secs:.1f} s)', B.until(lambda: (o / 'other.txt').read_text().strip() == 'a new one'), (no, (o / 'other.txt').read_text()))
    no, secs = play('under another name', 'key cmd+alt+shift+s => ?' if MAC else save, f'type "{o}/third.txt" enter => file "{o}/third.txt"'); B.check(f'and saved under another path, over the name that is proposed ({secs:.1f} s)', B.until(lambda: (o / 'third.txt').read_text().strip() == 'a new one'), (no, {x.name: x.read_bytes()[-60:] for x in o.iterdir()}))
if __name__ == '__main__':
    for f in (window, editor):
        if not [a for a in sys.argv[1:] if a[0] != '-'] or f.__name__ in sys.argv: print('==', f.__name__); f()
    print(f'\nBAD {len(B.bad)}: {B.bad}' if B.bad else '\nall right'); sys.exit(bool(B.bad))
