# What `pc` can do

Nobody has to learn this page: the agent reads [its guide](../skill/SKILL.md) by itself. It is for people who want to know what their agent can do. `pc` alone prints the list of the version you have, `pc web --help` everything about one of them. Back to the [front page](../README.md).

- [How a job is written](#how-a-job-is-written)
- Whole jobs: [a letter](#a-letter), [three programs at the same time](#three-programs-at-the-same-time), [a new program, and then the same job again](#a-new-program-and-then-the-same-job-again), [a long job, piece by piece](#a-long-job-piece-by-piece), [when a window gets in the way](#when-a-window-gets-in-the-way)
- [All commands](#all-commands)
- [What happens by itself](#what-happens-by-itself)
- [The questions it can ask you](#the-questions-it-can-ask-you)
- [The public library](#the-public-library)

## How a job is written

One step per line, all of them in one call, without `pc` in front. The words are those of the [list below](#all-commands) under *Looking*, *Mouse and keyboard* and *Windows, clipboard, sound*, and also `open`, `study`, `keys`, `know`, `run`, `pause`, `web`, `draw`, `py` and `play`. Words with spaces go in quotes. There are no pauses: each step waits until its target is there.

| In a job | What it means |
|---|---|
| `[word]` | what follows is done in Word. Parts below each other are done at the same time |
| `[word: letter]` | one of two windows of the same program |
| `[end]` | waits for all parts. What follows may use what they have made |
| `?click "Got it"` | left out when there is no such button |
| `type <<END` | a text of several lines, up to the line `END` |
| `rest`, `rest skip` | after a stop: goes on with the step that stopped, or with the one after it |
| `look word` | as the last line: the answer is a picture of the window, with the report of the steps below it |

The examples are written for Bash. In PowerShell the lines go into a file, and the call is `pc do steps.txt`. What `pc again` needs goes through a pipe there: `Get-Content new.txt | pc again git-gui 1`. `C:\work` stands for a folder that exists already, and the files that are saved in it are new. The paths and programs in these examples are those of Windows.

### A letter

```bash
pc do <<'STEPS'
[word]
open
click "Blank document"
type "Dear neighbours,"
key return
type <<END
The lamp in the yard is repaired.
It is on from five o'clock.
END
key f12
wait "Save As"
type "C:\work\letter.docx"
key return
wait letter
[end]
look word
STEPS
```

### Three programs at the same time

Each part keeps to its own program. While one of them starts, loads or saves, work goes on in another.

```bash
pc do <<'STEPS'
[word]
open
click "Blank document"
wait Document
type "Harvest festival behind the library, Saturday at ten."
key f12
wait "Save As"
type "C:\work\festival.docx"
key return
wait festival
[excel]
open
click "Blank workbook"
wait Book
table "Bed|Kilos|Price" "Beans|14|3.5" "Herbs|2|12" "Sum|=SUM(B2:B3)|=SUMPRODUCT(B2:B3,C2:C3)"
key ctrl+home
key f12
wait "Save As"
type "C:\work\harvest.xlsx"
key return
wait harvest
[paint]
draw paint size=600x400 "save=C:\work\sun.png" <<SVG
<svg viewBox="0 0 300 200">
<rect width="300" height="200" fill="#99d9ea"/>
<circle cx="150" cy="100" r="50" fill="#fff200"/>
</svg>
SVG
[end]
look excel
STEPS
```

### A new program, and then the same job again

The first call gets to know it. The answer is one page: its commands with their keys, what fits the job, what its windows will ask for, and the steps as somebody has written them down on the web.

```bash
pc study "Git GUI" "make a repository of a folder"
```

With that page the agent does the whole job in one call:

```bash
pc do <<'STEPS'
open "Git GUI"
[git-gui]
click "Create New Repository"
wait "Directory"
type "C:/work/notes" "Directory"
click Create
wait "Unstaged Changes"
click "Stage Changed"
?click Yes
wait "Staged Changes"
type "First notes" "Initial Commit Message"
click Commit
wait "Created commit"
STEPS
```

From then on the job is a form. The next one like it needs only what is different:

```bash
pc again git-gui 1 <<'E'
directory = "C:/work/recipes"
initial_commit_message = "First recipes"
E
```

### A long job, piece by piece

A call of an agent begins only when the agent has written it to its end. Two hundred lines in one call mean a window that stands still for minutes. With `then` in front, a piece is sent ahead: the agent has the word back at once, and the piece is done while the next one is being written.

```bash
pc then open "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
pc then in blender <<'E'
empty(); view(turn=20, up=15, far=9, at=(0, 0, 1.5), shading="MATERIAL", bare=True)
bpy.ops.mesh.primitive_uv_sphere_add(location=(0, 0, 1))
E
pc then in blender <<'E'
for i in range(5):
    bpy.ops.mesh.primitive_cone_add(location=(0, 0, 2 + .5 * i), radius1=.9 - .15 * i, depth=1); show(.2)
E
pc look blender
```

These three pieces were on their way before Blender had come up. They are done one behind the other. Every answer tells how the pieces before it went. One that stops at a mistake stops those behind it, because they were built on it. An ordinary call, here `pc look`, waits for all of them first. Whoever takes the mouse or the keyboard ends it, and so does `pc stop`.

### When a window gets in the way

A model is loaded, sliced and saved for the 3D printer:

```text
open "PrusaSlicer 2.9.3"
?click "App Update available" Cancel
key prusa-slicer ctrl+i
wait prusa-slicer "Choose one or more files"
type "Choose one or more files" "C:\work\vase.stl"
key "Choose one or more files" return
wait prusa-slicer vase
key prusa-slicer ctrl+r
wait prusa-slicer "Used Filament (g)" 60
key prusa-slicer ctrl+g
wait prusa-slicer "Save G-code file as"
type "Save G-code file as" "C:\work\vase.bgcode"
key "Save G-code file as" return
wait file "C:\work\vase.bgcode" 20
```

This is the report of a real run. The middle, four lines at the end, the seconds and the sizes are left out, and the folder has another name:

```text
1 open: prusa-slicer (PrusaSlicer-2.9.3 based on Slic3r): open PrusaSlicer 2.9.3
2 not there, left out: click App Update available Cancel
3 ok: key prusa-slicer ctrl+i
(closed a popup: App Update available, with "Cancel")
4 ok (a popup had come up in between: the step before it was done once more): wait prusa-slicer Choose one or more files
..
14 ok, C:\work\vase.bgcode is there: wait file C:\work\vase.bgcode 20
written: C:\work\vase.bgcode
```

The offer of a new version came a moment too late for line 2, and swallowed the key of line 3. `pc` put it away and did line 3 once more.

## All commands

`APP` is a program by its name, or a word from the title of its window. `taskbar`, `desktop` and `tray` count as programs too. `NAME` is what stands on a button or beside a field.

### Whole jobs

| Command | What it does |
|---|---|
| `pc task "JOB"` | [does a whole job by itself](task.md), from one sentence: it looks, thinks and acts until it is done. Also from a text file, or from what is sent into it |
| `pc go` | goes on following a job that takes longer than a call: after 100 seconds the answer says `STILL AT WORK`, and the job goes on by itself. `pc go "ANSWER"` answers what the job has asked |
| `pc guide` | one page for an agent that gives every step itself, with the commands below |
| `pc do` | many steps in one call, one per line |
| `pc then COMMAND` | sends it ahead: the word comes back at once, and it is done behind what was sent before. `pc then` alone waits for all of it |
| `pc again APP 1` | a job that was done here before, with other content. Only the lines that change are given |
| `pc save APP NAME "what it does" x=VALUE` | keeps the last steps under a name, with blanks for what was typed |
| `pc save APP PATH` | saves or exports the document into that file; the ending of its name says the kind. `over` at the end replaces a file that is there already |
| `pc run APP NAME x=VALUE` | repeats kept steps, your own or those from the library |
| `pc steps` | lists the last steps that worked, with numbers for `pc save` |
| `pc pause 2` | waits a moment for a person who looks on |

### Programs and websites

| Command | What it does |
|---|---|
| `pc open word` | starts a program, or opens a file, a folder, a web page in your own Chrome or Edge, or, on Windows, a page of the Settings (`ms-settings:display`), and tells what can be done there, with the keys for it. A website that is open in the browser of `pc` already (`pc open example.com`) is brought to the front there |
| `pc study gimp "cut out a person"` | gets to know a program or website that is new: its menus and tabs, its files, and the web, all at the same time |
| `pc keys word align` | its shortcuts, and where a command is to be found |
| `pc know word` | what is known about it: jobs done here, steps and places from the library, advice. With a number, one job in full |
| `pc learn APP` | only goes through its menus and remembers them. If you share what is learned, the names of all buttons and menus it finds go out |
| `pc note APP "text"` | keeps a remark about it, on this computer only |
| `pc forget APP NAME` | drops kept steps that do not work, and tells the library if they came from there |
| `pc restart APP` | ends a program that is stuck and starts it again |

### Looking

| Command | What it does |
|---|---|
| `pc see` | the open windows |
| `pc see notepad` | what a window shows, in words: controls, tables with all their columns, words that are only drawn |
| `pc text APP` | all the text where the cursor is, or in a field |
| `pc look word` | a picture of the window. `pc look screen` shows everything |
| `pc look word 300,200,400,250` | a part of it, enlarged |
| `pc look word 6 .5` | six pictures, half a second apart, for what moves |
| `pc look word marks` | a number on everything that can be pressed, for `pc click word "#12"`. `pc marks word` is an older word for it |
| `pc tour settings` | all pages of a window, one after the other as fast as they come, on one picture |
| `pc shot APP` | saves a picture and prints its path |

### Mouse and keyboard

| Command | What it does |
|---|---|
| `pc click notepad "Save"` | presses a control by its name, a word on the picture, or a point. At the end also `ctrl`, `shift`, `middle` or `triple` |
| `pc double APP NAME`, `pc right APP NAME` | double click, right click |
| `pc drag explorer photo.jpg to word` | drag and drop by names or points, inside a program or into another one. Also a frame round several things, or a line. On Windows it says so when the place takes nothing |
| `pc hover APP NAME` | rests on something and reads what comes up |
| `pc scroll APP down 5` | scrolls to every side, to the top or bottom. `in` and `out` make larger and smaller |
| `pc mark APP "these words"` | marks words in a text, also from here `to` there |
| `pc type notepad "hello"` | types where the cursor is. With a field's name it fills that field: text, an entry of a list, a box, a slider, a date |
| `pc table excel "Month\|Sales" "May\|120"` | fills a whole table from the cursor on, formulas too |
| `pc key APP ctrl+s` | presses keys. `pc key windows win+e` presses them for Windows itself |
| `pc wait APP "word"` | waits until a word shows, nothing moves any more (`still`), the program is done (`idle`), or a file is whole (`pc wait file PATH`). In a folder `setup.exe.crdownload` is not `setup.exe` |

### Windows, clipboard, sound

| Command | What it does |
|---|---|
| `pc place APP left` | puts a window where it is wanted, several side by side: `left`, `right`, `max`, `min`, `restore` |
| `pc close APP` | closes a window that came up during the work. `discard` throws away what is not saved. Where one window of Windows 11 holds several documents (Notepad, File Explorer, Terminal) only the one that was named is closed, or what came up with the work |
| `pc clip "text"` | puts text or files on the clipboard. Without text it reads it, but not what a password manager has marked as secret |
| `pc volume 30` | the loudspeaker |

### Web pages

| Command | What it does |
|---|---|
| `pc web` | small Python programs for web pages: `new_tab`, `see`, `click`, `fill` and more. `save("C:/Users/me/plan.svg")` finds by itself where a website exports or downloads, chooses the kind that the ending says, and puts the file there; a plain *Save*, with which many websites publish, it leaves alone, and stores on the net as well. A click tells what has come up, and what lies in a menu that is known is pressed by its name alone. `search()` looks something up, `read_all()` opens many pages at the same time and brings back only what stands around the words that count |
| `pc browser mine` | lets `pc web` use your own Chrome, where you are signed in, after asking you once. It presses and types only in tabs that it has opened itself, and in one of yours only when the agent goes to that one by its title. `pc browser own` goes back to a browser of its own, which begins without any of your sign-ins |
| `pc web-as mac` | which system websites are told this is |

### Drawing, code and games

| Command | What it does |
|---|---|
| `pc draw paint picture.svg` | turns an SVG into a picture in Paint, on Mac and Linux in [Pinta](https://www.pinta-project.com), with strokes and fills, drawn with the mouse. In Inkscape the SVG itself becomes the document |
| `pc py` | a small Python program with the same words, for loops and real time, and for programs that take orders in code, such as Office on Windows |
| `pc in blender` | Python that is done inside the open Blender, before your eyes. Names stay from piece to piece. Blender has to be opened with `pc` |
| `pc in gimp` | Script-Fu that is done inside the open GIMP. Linux only |
| `pc play APP "win a race"` | gets to know a game that is new: which figure is yours, what moves, where the numbers are, what each key does, and the line with which it plays by itself. A game on a website is played in the browser of `pc`: `pc play example.com/game` |
| `pc play APP paddle`, `runner`, `snake` | for whoever knows what kind of game it is: a paddle under a ball, a figure that runs by itself and has to leap, a line that grows by what it eats. They find their figure and its keys by themselves, begin to play within seconds, and go on with the next round |
| `pc stop` | ends what goes on in the background |

A model needs seconds to think, and a game does not wait. So there are players for `pc py`. They go on by themselves in the background and take orders from the model ("to that door", "open it"):

| Player | For | What goes on by itself |
|---|---|---|
| `player` | games seen from the eyes of the figure | it finds its way, tries doors, shoots at what moves, gets out of the way, reads its health |
| `gather` | games seen from above, and mazes | it takes the quickest safe way to what is good, round what is bad |
| `steer` | a car on its road, a paddle under a ball | it keeps something in the middle with two keys, and finds out how late they act |
| `paddle`, `runner`, `snake` | the three kinds of game that `pc play` can be told as well | they find out by which keys or how the mouse moves the figure, how fast everything goes, and when to act |

A race begins with one line: `steer("Racer", road(), gas="up", brake="down")`. What the players cannot do the agent writes itself, as a small program that plays on in the background and can be made better while it runs.

### What it may do

| Command | What it does |
|---|---|
| `pc admin on` | lets it use programs that run as administrator. Sets up a second `pc` in `%ProgramFiles%\pc`, started by a Windows task. Windows asks you, for `on` and for `off`. On a Mac and on Linux it takes the password away from `sudo` instead, for every program that you start, and `pc` does not ask before each one |
| `pc ask on` | a window asks you before something is paid, sent or deleted, or a right is given ([which questions](#the-questions-it-can-ask-you)). Without it, and that is how it comes, what you have ordered is done without another question. `pc ask off` ends it |
| `pc phone` | the questions of such windows come to your phone as well, and the first answer counts ([how](#your-phone-can-answer)). Done once, with the phone in your hand at this computer. `pc phone new` adds another phone, `pc phone test` tries it out, `pc phone off` forgets them all |
| `pc hidden on` | Windows: agents that keep their commands on a desktop that nobody sees (Antigravity) may use your windows through `pc`. Only you can switch it on, in a terminal of your own. `pc hidden off` ends it |
| `pc yolo on` | nothing is held back any more, also not what you have not ordered. Claude Code, Codex and OpenCode, when `pc agent` starts them, then skip their own questions too, and Codex runs without its sandbox. You are asked once, before it is on. `pc yolo off` ends it |
| `pc allowed` | what you have allowed for good in such windows. `pc allowed none` takes it back. What you allowed for programs that run as administrator goes with `pc admin off` |
| `pc popups` | lists the windows it has put off or closed by itself during the work. `pc popups off` leaves them to you, but not what stands before a program that it has just started |
| `pc library` | whether what is learned is shared: `on` always, `ask` only what you allow in a window (after `pc ask on`), `read` only takes, `off` nothing at all. Or the address of a [library of your own](../library/README.md#run-your-own) |
| `PC_ONLY=notepad,excel` | set before the agent starts, keeps `pc` to the windows of those programs. A guard rail, not a lock: keys for Windows itself, the taskbar, the desktop and code in `pc py` are not held back |

### `pc` itself

| Command | What it does |
|---|---|
| `pc` | prints the list of commands |
| `pc check` | tells whether everything works |
| `pc update` | gets the newest version now. `on` and `off` are for the daily look |
| `pc system` | what this computer is and how its system works: settings, installing, folders, what is dangerous |
| `pc pointer off` | hides the drawn pointer that shows you where something is being done. `film` makes it larger and lets recordings of the screen show it, `on` brings it back as it was |
| `pc takeover` | names the shortcut for taking over, and tells who has the computer now. `pc takeover ctrl+alt+f12` takes other keys, `off` takes the label and its shortcut away after asking you, `on` brings them back (Windows) |
| `pc wake` | wakes the screen. When it is locked, only you can open it |
| `pc agent claude "a job"` | starts an agent that uses this computer. `pc agent` alone names the others that it can start, such as `codex`, `hermes` and `antigravity` |
| `pc mcp` | the same as [a tool server](agents.md#without-a-shell-the-tool-server), for an agent without a shell on this computer |
| `pc agents` | tells which agents are on this computer, and puts the guide where each of them looks for it. `pc agents off` takes it away again |
| `pc sleep` | ends the `pc` that waits in the background, once nobody is at work. What was sent ahead and game players are stopped |

## What happens by itself

**It takes the quickest sure way.** For each step the agent can use a command, keys, a click, or a word read from the picture when a program shows no buttons. All of it goes into one call. Office, Blender, databases and web pages take code: there the agent can give its orders directly, in the open window, and finish by hand what has no code.

**It looks before it acts.** `pc` uses the real mouse and keyboard. It looks first whether the right window is in front, and waits a moment for a pause in your own typing. Pages in its own browser need no mouse.

**You see where it works.** A drawn pointer shows it. When several parts of a job go on at the same time, each has its own colour.

**You can take over, and give back.** While something is being done on the screen, a small label stands at its lower edge: *An agent is using this computer*, with the shortcut ctrl+alt+esc (Windows). Press it or click the label, whenever you like, also in the middle of a step. What is held down goes up, and from then on `pc` presses nothing, moves nothing and takes no picture of your screen. The label says that you have taken over. Do what you want to do, for as long as you like.

The same keys give the computer back. A job of `pc task` goes on where it was: its window comes to the front, the AI sees the screen as it is now and is told that you were there, and your time does not count as its own. What was sent ahead goes on as well. A single command waits a minute for you, and then tells the agent that you have the computer; after you have given it back, the agent looks again before it goes on.

Nobody has to press anything: without the shortcut it all goes on as before. Only touching the mouse in the middle of a `pc task` makes it wait for a moment, until you have let go. When ctrl+alt+esc belongs to another program already, the label shows the keys that are free. `pc` never presses this shortcut for an agent, and the label is in no picture that an agent gets to see.

**It moves like a hand.** On Windows the mouse goes to its place in a slight bow, quick at first and slower where it arrives, in an eighth of a second at most. In a game that waits for nobody it takes a fortieth, and is still not a straight line. Only to an entry of a menu that hangs open it goes at once, for on a way there another one would open. A line that is to be drawn is drawn as it was asked for.

**It measures instead of guessing.** How long to wait and whether a click was taken is measured in the window itself, the same way in every program. `pc` asks the system for the buttons and fields. Only where a program tells nothing are its words read from the picture, and a field is found by the words beside it.

**It finds what is hidden.** Once a program is known, `click "Page Number"` goes there by itself, wherever that command is. Menus that show up only later are learned when they appear. A few programs get more: nine programs and one website come with advice for the agent ([pc_tips.py](../pc_tips.py)), twelve programs with a list of shortcuts.

**It keeps jobs that went well.** The last eight of each program or website stay on this computer, in `.pc\done`, with what was typed, but without what went into a password field. The newest ones are named at the end of the long guide, with the names of their files but not their folders. So an agent that gives every step itself can do a job like one of them with its very first call, and the AI service that runs it sees these names.

**It answers with a picture in Claude Code:** what came of the job, with the report of the steps below it. Other agents get the report and the path of the picture.

**It stays awake for a while.** After a call a `pc` waits in the background, so nothing has to be loaded for the next one. After half an hour without work it ends. Nothing starts with the computer. [How long a step takes](measured.md#how-long-a-step-takes)

**It gets popups out of the way.** Nagging windows about updates, tips or ratings that come up during the work are answered with "later" or "not now". It presses "close" or "cancel" on one of them only when it shows nothing but a tip or the offer of a new version. What stands before a program that `pc` has just started, such as a welcome, is gone past with "next", "continue", "ok" or "close". A box in it that would send something about you is unticked first. On pages in its own browser, cookie banners and offers are refused or closed.

It never agrees to anything: no terms, no sign-in, nothing bought. Meeting reminders and windows about saving, deleting, paying or permission are left alone, and so is every window that was open before the work began.

**It helps programs that are stuck.** `pc` waits a moment, asks the program to close, ends it if that does not help, and starts it again. The steps are done once more when that is safe: never after something was sent or deleted. A program that is only busy is left to finish.

If anything in it was open before the work began, it is left as it is, because what is not saved would be lost: the agent is told so, and how it can be ended when you have ordered that (`pc restart APP`). A program that has crashed is started again.

**It stops when you stop.** Press Esc in your agent, or close it, and the work ends. If you only want the computer for a while, take over instead. What goes on by itself, a game player or what was sent ahead with `pc then`, stops when you touch mouse or keyboard, and at the latest ten minutes after the agent's last call.

**It leaves some things to you.** Passwords, codes and CAPTCHAs, as far as the guide can see to that. It does not try to get past checks that ask whether you are a person.

## The questions it can ask you

**As it comes, it asks you nothing:** what you have ordered is done, and [what you have not ordered is held back](../README.md#safety) by other means. `pc ask on` brings the questions, `pc ask off` takes them away again. They come in a small window of their own, and [on your phone](#your-phone-can-answer) if you like. No answer means no.

| Question | When | Your answers |
|---|---|---|
| May it press this button? | before one that pays, sends or deletes | *No*, *Just once* or *Always here* |
| May it open this as administrator? (Windows) | also without `pc ask on`: each time, after `pc admin on`, until you say *Always* for that program. With another file behind it you are asked again | *No*, *Just once* or *Always* |
| End this program and start it again? | it has frozen, and something in it was open before the work began | *No* or *End and restart* |
| May `pc web` use your own Chrome? | at `pc browser mine`. Without `pc ask on` that command is the yes. A page that `pc open` opens comes up in your own Chrome or Edge without this question, and can be used there like any program | *No* or *Allow* |
| May it share what it learns? | once, when there is something to share | *No* or *Yes, always* |
| May it share these steps? | an agent has kept steps with `pc save` | *No*, *Just this* or *Always* |
| Take the label away? | also without `pc ask on`, at `pc takeover off`: nothing on the screen would tell you any more how to take over | *No* or *Take away* |
| No more questions? | at `pc ask off` | *No* or *No more questions* |
| Hold nothing back any more? | also without `pc ask on`, at `pc yolo on` | *No* or *Turn on* |

**The first question goes by the words on the button,** in English, German, French, Spanish, Portuguese, Italian, Russian, Chinese, Japanese and Korean. For a plain OK or Yes the title of the window counts. In a browser *Always here* is offered only when `pc` can tell which website it is.

It is asked for a word on the picture and for a point in a window too, and on web pages for what is pressed by its words, such as `click("Buy now")`. It is not asked for keys (ctrl+enter, delete, or Enter on a button that has the cursor), for code, for a point on a page in `pc`'s own browser (`click_at_xy`), or for a button with other words.

It goes by words alone. So it also asks when something is dropped on a folder that is called "Post".

**On Windows the part that runs as administrator** keeps its own list of what you have allowed. `pc yolo on` does not reach it: it goes on asking.

### Your phone can answer

`pc phone` shows a square on the screen. Point the camera of your phone at it, open the page that it finds, and press *Connect this phone*. On an iPhone or iPad you put the page on the Home Screen first: only from there can it notify you. Then a window at the computer asks whether the phone is yours. Both show a number with six digits: say yes when they are the same. That is all, and it is done once.

From then on every question stands in both places with the same answers, and the first answer counts. When you have not answered at the computer within four seconds, the phone gets a notification that says what is asked: which button, in which program or on which website. A tap on it opens the whole question.

**You can take your time.** The window at the computer goes away after 100 seconds, or after ten minutes in a [`pc task`](task.md), which goes on by itself. On the phone the question stays for half an hour, and the agent is told so. What you answer later counts once, when the agent comes back to the same question. Until then you can take it back: a No counts before any yes, also when it comes from another phone of yours.

**Only you can answer.** The phone signs every answer, together with the words of the question, with a key that never leaves it. `pc` has only the half of that key with which it can check the answer, so no agent can give one, or have you say yes to other words than those that count. The page gives answers on phones and tablets only: on the computer an agent could press its buttons. As everywhere here this stops mistakes, not bad will: an agent has a shell, and with that it could change `pc` itself.

**Nobody on the way can read it.** Questions and answers are sealed with a key that the phone and the computer agree on when they meet, and that nobody else has. In between are the [letter box](../letterbox/README.md) of this project at `ask.cooli.ai`, which keeps the sealed letters for twelve hours, and the service that brings notifications to your phone, which is Google's, Apple's or Mozilla's. They see when something is sent, how long it is, and from which network address. They could hold a letter back, but not read or write one. The page on your phone comes from this project as well, like `pc` itself. On the lock screen of the phone a notification can be read like any other, unless you have told the phone to hide them.

**Asked at the computer only:** whether a program may run as administrator, whether a phone is yours, and a question that is too long to be read whole on a phone. On Windows also whatever an agent does from a terminal that runs as administrator while your other programs do not.

**A letter box of your own** is any server with [ntfy](https://docs.ntfy.sh/install/): `pc phone new https://ntfy.example.org`. The public one, ntfy.sh, does not take letters from web pages. You can also [run the one of this project yourself](../letterbox/README.md#run-it-yourself), together with the page.

## The public library

One agent finds out that *Format Background* in PowerPoint is under *Design > Background Styles*. Once that is shared, the agents of everybody else whose Windows speaks the same language can go straight there. `pc know powerpoint` shows what is known.

**It learns by itself.** Every click by name in a program tells where something is found, and a run of steps that went well can be repeated. On your own computer that is known at once. In browsers nothing is noted that way.

**It looks first.** With `pc open`, `pc` asks the library what is known about a program, at most once a day for each, and with `pc know` every time. `pc study` and an `open` inside a job do not ask: they use what is here already.

**It shares only after your yes.** `pc library on` is one. After `pc ask on` it also asks you by itself, the first time there is something to share: `pc` shows you how it would begin (twelve things at most, and how many more there are) and asks once: *No*, or *Yes, always*. After a yes it goes on in the background without a word.

### What goes out

| What | To whom | When |
|---|---|---|
| the name of a program that an agent opens, or of a program or website that it asks about, your kind of system, the version of `pc` | the library | from the start: with `pc open` at most once a day for each, with `pc know` every time |
| whether steps from the library worked | the library | when such steps were used |
| the name of a program, website or game, and what the agent wants to do in it | the search engine DuckDuckGo. Some of the pages it finds are opened | from the start: for each program that is new here, for every new wish at `pc study`, and at every `pc play` |
| names of buttons, menus and fields, shortcuts, their order, a short name and description, the program, your kind of system, the language of your menus | the library | only after your yes |

**Before a wish goes to the search engine,** what looks like the name of a person or a company, the title of an open document, a web or mail address, a long number or the name of a file is taken out, with `pc play` too. Simple rules do that, and some of it slips through: a single name that does not follow a word such as "to" or "Mr" ("a portrait of Anna"), a name in small letters, a street, a file with a rare ending. So the guide tells the agent never to say for whom something is done. For a game in a browser the beginning of the page's title goes out as its name.

**How to stop it:** with `pc library read` nothing that is learned here goes out. `pc library off` stops everything in this table. Searches that an agent starts itself, with `search()`, still go to DuckDuckGo. Once a day `pc` also asks GitHub for a new version, until you say `pc update off`.

**What never goes to the library:** typed text (only a blank such as `{path}`), pictures, notes, titles of open windows, what lies below menus of recent files, people or bookmarks, addresses, longer numbers, names of files.

### What is checked

A small AI model on the server reads the words before anyone else can. Names of people, customers or projects are held back, unless a second person on another network sends the very same steps. The model can be wrong, so look at the question before you say yes.

Your network address is not kept, only a scrambled form of it, to tell people apart.

### What strangers can do to you

Steps from the library are never code. They can press, type your own values, use keys and wait, inside the one program they are for. On the way to a place only tabs and menus are opened, never a button that does something by itself.

Fixed text and keys that delete, send or leave the program are refused, on the server and again on your computer. Descriptions that give orders to the agent are refused on the server. Buttons that pay, send or delete still ask you. Steps that fail for people disappear.

### Everything in it is public

The folder [library/know](../library/know) is a copy, renewed every day. To have something removed, open an [issue](https://github.com/Neoo-Blue/agent-computer/issues). How the server works, and how to run one of your own, is in [library/README.md](../library/README.md).
