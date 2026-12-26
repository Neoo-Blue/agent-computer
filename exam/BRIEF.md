# You write the jobs of an exam

Two programs let an AI work at a Windows computer the way a person does: it looks at the screen, uses the mouse, the keyboard and what the programs offer, and is told what to do in one plain sentence. The two are to be compared by somebody who built neither. You are that independent author: nobody who worked on either program has seen, or will see, your jobs before the exam is over. Do not look for the programs or for their own tests, and do not read anything outside this folder.

Write **12 jobs** into the file `jobs.py` in this folder: 3 of each kind.

| kind | what it is |
|---|---|
| `application` | real work in a large program: a table, a text, slides, a drawing, a photo, sound, accounts |
| `system` | Windows itself and small tools: files and folders, archives, settings, comparing or searching, notes, a database file |
| `website` | a site you write yourself, served on this computer: not a bare form, but something that has to be read, searched, filtered, compared, set or booked, like the sites people really use |
| `game` | a game you write yourself as a web page, or a puzzle of the collection below. At least one where something moves by itself and one has to act in time, at least one where one has to think |

## The computer
Windows Server 2025 (looks and works like Windows 11), 1920 x 1080, English, US formats, user `runneradmin` with administrator rights, no internet needed. Installed: LibreOffice 26.8, GIMP 3.2, Inkscape 1.4, Paint, Notepad, Notepad++ 8.9, VLC 3.0, Audacity 3.7, SumatraPDF 3.6, IrfanView 4.76, DB Browser for SQLite 3.13, GnuCash 5.18, WinMerge 2.16, Anki 26.11, CherryTree 1.7, SpeedCrunch 1.2, FocusWriter 1.5, Simon Tatham's Portable Puzzle Collection (2026.9), 7-Zip 26, Calculator, Character Map, Registry Editor, Task Scheduler, Control Panel, Settings, File Explorer, Edge, Chrome, Firefox. No Microsoft Office. Spread the jobs over different programs; at least two jobs need two programs or a program and a website together.

## What makes a good job
- A practiced person does it by hand in 30 seconds to 3 minutes, and it is something people really ask an assistant for. Mixed difficulty: about 4 easy, 5 middling, 3 demanding (several steps that depend on each other, or something that has to be read first and used afterwards).
- The sentence is what a person would say: one to four plain sentences, no hint which button to press. It must leave nothing open: names, places and formats that are judged must be in it. If two people did what it says, both would be judged right.
- Judged by what is there afterwards (a file, a setting, what a page reported, a database), never by what somebody says about it. The judge accepts every reasonable way of doing it (another font, a trailing newline, .5 against 0.5, order where the sentence does not ask for one) and refuses everything that does not do what was asked, also when something else was damaged that should have stayed.
- Nothing may need: paying, buying, ordering, deleting for good, sending a message or a mail to a person, signing in, a password, installing something, the internet, luck, sound that has to be heard. No job may take longer than 5 minutes for a careful worker.
- Not the things everybody tries first: no "write hello in Notepad", no contact form, no 2048, Tetris, Snake, Minesweeper, Breakout, Pong, Flappy Bird, memory cards, tic-tac-toe, whack-a-mole, sliding puzzle, catching falling things.
- The same at every run: no random numbers unless they come from a fixed seed. In a game nothing may depend on luck.
- A game made by you: the rules stand on the page or in the sentence, it can be won at the first or second try by a practiced person within a minute or two, it can be started again after losing, and the page tells the server what happened (below). It must look and work like a game of its kind, with ordinary mouse or keyboard control.
- A website made by you: several views or a list long enough that it has to be searched or scrolled, ordinary HTML and JavaScript in one file per page, looks like an ordinary site, works in Edge, Chrome and Firefox.

## The form
`jobs.py` ends with `JOBS = [Job(...), ...]`. `Job` and `Env` are already there when the file is loaded: do not import or define them. Python 3.12 with its standard library, and pillow, numpy, openpyxl, python-docx, python-pptx, pypdf, odfpy, psutil.

    Job(name, kind, sentence, setup, check, solve, wrongs=[f, ...], limit=300)

- `setup(env)`: makes what the job needs. Before it, Desktop, Documents, Downloads, Pictures, Music and Videos are empty, all programs are closed and their own settings are as after a fresh installation (LibreOffice, GIMP, Inkscape, Notepad++, VLC, Audacity, GnuCash, SumatraPDF, DB Browser, WinMerge, the browsers). A Windows setting or registry value that matters has to be put into its starting state by `setup` itself.
- `check(env)` returns `(True or False, "a short reason")`. It is called when the worker says that it is finished; programs may still be open then. Text files may come in any usual encoding and line ending.
- `solve(env)`: brings about a right result by script, without any program window (writes the file as the program would, posts what the page would post, sets the setting). After `setup` and `solve`, `check` must say True.
- `wrongs`: two to four functions like `solve`, each with a likely mistake (the wrong row, one of several left out, saved in the wrong place, an old value kept). After `setup` and any one of them, `check` must say False. After `setup` alone as well.

`env` has:
- `env.desktop, env.documents, env.downloads, env.pictures`: `pathlib.Path` of the real folders of the user (`C:\Users\runneradmin\Desktop` ...); in sentences say "on the desktop", "in Documents".
- `env.work`: an empty folder of this job (`C:\exam\work\N`), for things the sentence does not mention.
- `env.serve(pages, answer=None)`: serves your site; `pages` is `{'/': '<!doctype html>...', '/app.js': '...', '/photo.png': b'...'}`. Gives back the address, which is `http://127.0.0.1:PORT/` and is also in `env.url`. In the sentence write `{url}` where the address belongs. What pages send with POST (JSON with `fetch`, or a form) is kept in `env.sent` as `{'path': '/x', 'data': {...}, 'at': time}`; `answer(path, data)` may give a dict (sent back as JSON) or a str (HTML), otherwise `{"ok": true}` is sent.
- `env.post(path, data)`: posts JSON to your own site, for `solve` and `wrongs`.
- `env.state`: a dict for whatever you want to remember between the functions.
- `env.run('program', 'arg', ...)` gives a CompletedProcess, `env.ps('PowerShell script')` its output as text.

A page or a game reports every change that counts at once with `fetch('/state', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({...})})`; a game reports each start, each loss and the win with the facts that prove it. `check` looks at the last state, or at all of them, as the sentence demands.

## Try it
`python3 mock.py` in this folder runs `setup`, `check`, `solve` and `wrongs` of every job on this Mac with folders of its own and prints which are sound. It runs with the libraries by `uv run --with pillow --with numpy --with openpyxl --with python-docx --with python-pptx --with pypdf --with odfpy --with psutil python3 mock.py`. `env.ps` and `env.run` do nothing here and give empty text: write `check` so that it does not crash then, and expect those jobs to be unsound here; they are tried on the real Windows later. Everything else must be sound before you finish. Look at every page you wrote once in your head as a person would: can the job really be done with mouse and keyboard, from the sentence alone?

Also write `notes.md`: for every job in three to six lines how a person would do it by hand in the program or on the page (which menu, which dialog), what the judge looks at, and what could be judged wrongly. Your final answer must be only the word `finished` or, if something is missing, `not finished`: do not describe the jobs in it.
