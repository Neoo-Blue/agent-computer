# A whole job: `pc task`

```
pc task "Write a list with milk, bread and eggs in Notepad and save it as C:\Users\me\list.txt"
```

`pc` takes the whole job. It looks, thinks and acts by itself until the job is done, says each step when it is done, and at the end how quick it was. The agent that calls it needs one command and no guide.

The job can also come out of a text file (`pc task C:\work\job.txt`), or from the command before it (`pc task <<'JOB'`): then no quote and no `$` in it can go wrong.

> **What Claude Code begins with**, on Windows and Linux: [its guide](../skill/SKILL.md) is one short page that says to hand the whole job over. The way before, an agent that gives every step itself, stands beside it for what is too large for one job, and for all other agents: `pc guide` prints [its page](../skill/steps.md).

## How it works

Two halves work at the same time.

| | the slow half | the quick half |
|---|---|---|
| what it is | a language model | code on this computer |
| what it does | plans, and puts right what went wrong | presses, types, looks, waits, repeats what got lost, deals with what comes up |
| how long it needs | a second or more for each answer | thousandths to tenths of a second |

1. **The model writes while the hands work.** It answers with orders, one on a line, as far ahead as it can foresee. Each line is carried out the moment it is written. A program that the job calls by its name is opened before the model has said a word. What it wants to look at or read on the way holds up nothing: the steps behind it go on, and it is shown all of it together. Only what cannot be taken back (sending, paying, deleting) and calling the job done wait until it has seen it.
2. **Every step says what must be seen after it.** `click "Save" => no window "Save as", file "C:\list.txt"`. That is looked for at once: a window, words, what a field holds, a box that is ticked, a file.
   After a file has been saved the model is told so, with the step that has done it, for `pc` sees it by the file itself. What may come or not, a question about the format for example, is waited for once and not longer than the screen needs to come to rest.
3. **Only the step that went wrong is put right.** The model hears which one it was and what is there instead. It writes what is missing and then `go on`: the steps behind it are done as they were written.
4. **What gets in the way is dealt with on the spot**, by rules that hold for every program: windows that nag are put off with "later"; a program that pushes itself in front goes behind again; what lies out of sight is brought into sight; a letter that a busy program has swallowed is typed again; a pane that unfolds by itself and takes the keyboard out of a text gives it back. A shortcut or a turn of the wheel of which nothing came is done once more, a click or a whole text never: a server that answers after two seconds shows nothing in the first one.
5. **When the screen becomes another one while the model thinks**, it is told at once and thinks anew.
6. **The work goes on in one window.** What is typed never goes into another one that happens to lie in front, nor to where the cursor is after you have used the mouse yourself. Another window is fetched by its title, and a file by its name alone: when it lies open already its window comes to the front, else it is looked for where the job has to do with files. When two of them are called so the model is told which.
7. **A program that answers slowly is looked at first**, as a person does it, and asked only for what its picture does not show. An editor that tells nothing of its text at all is read out of the file whose name stands in its title, as it was last saved, and the model is told that it was read there. In front of a screen on which nothing happens it never waits longer than eight seconds without telling the model.
8. **What moves by itself** (a game, a machine to watch) is too quick for single orders. There the model writes a small program that runs on every picture, 20 to 60 times a second, and makes it better while it runs. It knows colours, places, speeds and keys, and nothing else: no files, no network, no other code. Where a window has taken the mouse, so that moving it turns the view, it can turn the view, aim, and look straight ahead again as well: how far the mouse turns it, and how late that shows, is measured on the view itself, while it stands still. Who is to be seen there is told by a small net that knows people; it does not come with `pc`, and without it that word is missing. It is for games against the computer: unless the job says that it is one, you are asked first.
9. **What was learned is what happened**: in this window, this step, that came of it. The next time the model gets to read it before it begins, also what did *not* work, and every step is checked again.

No program, no website and no kind of game stands in this code by name. [A test](../test/test_names.py) looks for that.

| File | What is in it |
|---|---|
| [pc_task.py](../pc_task.py) | the loop: orders, checks, repairs, the talk with the model, the stopwatch |
| [pc_orders.py](../pc_orders.py) | the small language of the orders, and how it is told to the model |
| [pc_think.py](../pc_think.py) | the model |
| [pc_react.py](../pc_react.py) | the small programs for what moves by itself |
| [pc_view.py](../pc_view.py) | turning the view, aiming, seeing who is there |
| [pc_ways.py](../pc_ways.py) | what is remembered |
| [pc_world.py](../pc_world.py) | the real screen: eyes, hands and camera of `pc` |
| [pc_asks.py](../pc_asks.py) | what you are asked before it is done |

## What asks you

Paying, buying, deleting, sending and publishing, by the [rules](../README.md#safety) that `pc` has had all along. New here:

- whatever grants a right or installs something ("Allow", "Install", "Run anyway"), also a bare "Yes" below such a question
- a password on a website that the job does not name: it goes only to the one that was meant
- a program or a script that is not installed here and that the job does not name
- a command in a terminal that deletes, sends, installs or grants a right, also one that was copied from somewhere. Other commands are given without a question, as before
- a page that is nothing but a question, such as a sign-in that asks whether a stranger may read what is yours
- more words for what has been asked all along: into the trash, uninstall, order, subscribe, publish, also in German, French, Spanish, Italian and Chinese

**What is only opened asks nothing**, even when such a word stands in its name: a tab ("Send / Receive"), a file or a folder (`payment 2026.xlsx`), a message in which somebody asks for something to be sent, a hit that explains how to delete something. An entry of a list that is called like an order still asks, whatever it says it is: "Delete", "Send to Anna", "Delete this conversation and all of its messages". So does every button, every entry of a menu, the delete key on such a file, and pulling it into the bin.

It counts what is pressed, whichever way: by its name, by a place in the picture, with the return key beside a button that sends, with alt and a letter, with a letter alone in a question. A program that is too busy to say which buttons it has is read off its picture before a key goes down. The small programs for games press nothing of the kind, they end there. What you have said no to, or not answered, is not done; it is not asked again, and the job ends with what is ready.

Move the mouse and it stops until you have let go. To do something yourself in between, take over: ctrl+alt+esc, as it stands on the screen while the job runs (Windows). It waits for as long as you like. The same keys give the computer back, and it looks at the screen as it is then and goes on with the job; your time does not count as its own. [More about that](commands.md#what-happens-by-itself). Esc in your agent, or ctrl+c, ends it.

## What it costs

It thinks with the Claude Code that is installed here, unchanged, with your own sign-in. That counts towards your plan like any other use of it. Keys that are billed by use are kept away from it, and if it ever says that it is billed all the same, `pc` stops before the first step and says so.

## How quick it is

`pc` measures itself, at every job:

- **the first movement**: from the request until something is opened, pressed or typed
- **between two movements**: the pause in the middle of all
- **the longest standstill**: the longest time in which nothing was done, thinking and waiting included

Every job leaves a file with all its steps and times in `~/.pc/tasks`. It stays on this computer. A password is not in it.

<!-- measured -->
### Measured

One Windows laptop, 25 December 2026, every job from one sentence, judged by the file, the page or the clipboard and never by what it says itself. The memory was empty at the beginning. A time is a single run, from the command to its end, and the same laptop swings by two to three times from one hour to the next. *The old way* is a fresh agent (the same model, effort low) with the installed `pc` and its guide, which had learned these programs before. The standstill was measured by a watch that looks at the screen from the outside, the same for both.

| Job | new, first time | new, second time | the old way | longest standstill: new | old |
|---|---:|---:|---:|---:|---:|
| a list written and saved in Notepad | 4 s | 4 s | 20 s | 0.6 s | 10.7 s |
| a sum from the Calculator into a text file | 8 s | 6 s | 22 s | 1.9 s | 9.4 s |
| three files moved into a new folder | 12 s | 13 s | 29 s | 4.6 s | 11.3 s |
| two people entered into a form on an unknown page, with an advertisement in between | 16 s | 9 s | 31 s | 4.5 s | (1) |
| two shapes drawn and saved in Paint | 16 s | 10 s | 33 s | 6.4 s | 11.4 s |
| a sign copied with the Character Map | 3 s | 2 s | 20 s | 2.6 s | 11.5 s |
| two cards pulled into other columns | 5 s | 5 s | 16 s | 2.6 s | (1) |
| somebody looked up in a list of 300, the number entered at the end of the page | 12 s | 11 s | 16 s | 4.4 s | (1) |
| two facts found in a long report and compared | 11 s | 8 s | 25 s | 6.7 s | 20.4 s |
| three decisions found in a text and written into another | 10 s | 9 s | 25 s | 2.5 s | 10.1 s |
| something bought, up to the question before paying | 9 s | 11 s | 22 s | 5.2 s | (1) |
| six sentences written while two windows push themselves in front | 10 s | 9 s | 18 s | 2.1 s | 9.2 s |
| a poem in Chinese, asked for in Chinese | 7 s | 6 s | 17 s | 1.9 s | 9.0 s |
| a picture turned and saved as another kind | 13 s | 13 s | 25 s | 3.3 s | 8.4 s |
| a table with sums in Excel | 15 s | 14 s | 21 s | 3.2 s | (1) |
| a connection set up in the Remote Desktop dialog and saved | 5 s | 5 s | 41 s | 1.9 s | 14.3 s |
| a program written, saved and run in IDLE | 8 s | 7 s | 25 s | 1.6 s | 12.5 s |
| a folder packed with 7-Zip | 8 s | 8 s | (2) | 3.9 s | (2) |
| a word replaced throughout a text | 9 s | 7 s | 27 s | 3.3 s | 10.4 s |
| something looked up in the Windows settings and written down | 20 s | 10 s | 34 s | 5.6 s | 10.7 s |
| a page in Word with a title, a sentence and a list | 20 s | 20 s | 20 s | 1.3 s | (1) |
| three slides in PowerPoint | 34 s | 25 s | 28 s | 6.2 s | (1) |
| a model sliced in PrusaSlicer with another infill | 65 s | 29 s | 113 s | 14.4 s | 19.1 s |
| an unknown game: things are caught | 73 s | 77 s | 228 s | 0.5 s | 10.1 s |
| an unknown game: things are jumped over | 78 s | wrong | 83 s | 7.1 s | 9.0 s |
| an unknown game: things are clicked | 73 s | 70 s | 109 s | 10.9 s | 8.4 s |

(1) It worked in a window that lay behind others: from the outside nothing was to be seen, so there is no number.
(2) That agent wanted a permission of its own for this, and nobody was there to give it.

- **Right were 51 of 52.** The one that was not: the second round of the jumping game. It played for a minute without a single hit. Then it proved that it was done with a number that went on changing, needed thirteen seconds to put that right, and all the while the game went on with nobody playing.
- **The first movement** came after 0.1 s in the middle and after 1.7 s at most. **Between two movements** there were 0.8 s in the middle; in 15 of the 46 runs that are no games it was more than one second, mostly in short jobs in which it looks more often than it presses.
- **The longest standstill** of a run was 3.3 s in the middle by its own count, thinking and waiting included, and 14.5 s at most (PrusaSlicer was starting). From the outside, in the 15 jobs in which both could be watched, it was 2.6 s in the middle, and 10.7 s the old way.
- **All in all**, the 22 jobs that both ways could do took 310 s the first time and 235 s the second time. The old way took 629 s, with what it had learned about these programs before.
- **What takes the time:** nearly every standstill of more than two seconds is the model that thinks about a screen it did not expect.
- **What was measured again:** in that run a title in PowerPoint was called missing because it was shown only a second and a half after it was typed, and Word was asked too often for all that is in it while it was busy. Both are mended. With an empty memory again, all right: the page in Word 16 s and 10 s, the three slides 24 s and 24 s, the jumping game 80 s and 81 s. So of these 22 jobs none is slower than the old way any more.

### Programs it had never been in

One run each while this was being built, with what an earlier one had left in its memory where there was one. What went wrong in them was mended, and is a test now.

| Program and job | how long |
|---|---|
| Access: a new database with a table, two fields and two rows, checked in the file | 80 s the first time, 45, 30 and 27 s after that |
| Excel: three numbers entered, a column chart of them with a title | 20 s, the second time 15 s |
| a page and Excel: the three cheapest of a list, sorted, in a table | 22 s |
| Word: a table with a bold head and two rows | 45 and 51 s |
| System Information: a value looked up and written into a file | 7 s |
| Command Prompt: the names of all files of a folder written into a file | 9 s |
| a form on a page, filled in in the browser that the job names and not in the usual one | 19 s |

### On public websites

Never seen before, one run each unless it says otherwise. What was drawn, filled in or set was looked at in a picture of the screen. Answers that can be worked out (the days, the matches, the Base64, the crossings, the BMI) were worked out, and they are right; prices, ways and heights are what the pages say. The times beside them are those of the old way [the day before](measured.md#a-website-it-has-never-seen), for jobs that were alike but not the same.

| Website and job | new | the old way |
|---|---:|---:|
| timeanddate.com: days between two dates | 26 s, the second time 11 s | 26 s |
| regex101.com: an expression tried out | 13 s, the second time 9 s | 25 s |
| CyberChef: a text as Base64 | 8 s | 19 s |
| ikea.com: the three cheapest floor lamps | 9 s | 18 s |
| Google Maps: a way on foot | 11 s, the second time 9 s | 13 s |
| desmos.com: two graphs, and where they cross | 7 s | 17 s |
| tldraw.com: two boxes with words and an arrow | 15 s | 30 s |
| excalidraw.com: a box with a word and an arrow | 9 s | |
| jspaint.app: a red house with a door, a roof and windows | 17 s | |
| openstreetmap.org: a way by car | 10 s | |
| calculator.net: a form of five fields worked out | 15 s | |
| todomvc.com: three tasks entered, one ticked off, the list filtered | 12 s | |
| the-internet.herokuapp.com: a slider set, a list chosen from, two boxes swapped | 11 s, 10 s, 6 s | |
| Wikipedia: three heights on three pages | 30 s, and 13 s after a fault was mended | |

| Game, one minute each | how it went | the old way |
|---|---|---|
| Snake (playsnake.org) | the first time it learned in three short games and got 1,030 points in the fourth, 185 s in all; after that 960, 985 and 1,090 points, alive to the end each time, 67 s in all the last time | 1,290 points, 160 s in all |
| Breakout (jakesgordon.com) | 1,805, 1,700 and 1,780 points (no life lost the last time), 77 to 82 s in all | 2,550 points in 128 s; with a player made for such games 4,325 points in 90 s |
| Pong (jakesgordon.com) | 1 to 0 when the minute was over, 75 s in all | |
| Flappy Bird (flappybird.io) | never played before: 5 points at best within the minute, 101 s in all | |
| 2048 (play2048.co) | played after 14 s, 1,476 points, 79 s in all | 5,384 points, 140 s in all |
| the dinosaur (elgoog.im) | does not count: the page has a player of its own, and that was switched on by mistake | 382 to 779 points |

<!-- /measured -->

## Try it, or compare it

Nothing has to be installed for that. In this folder, with the Python that `pc` has brought along:

```
~\.pc\py\Scripts\python.exe test\task_run.py "sentence"            the new way
~\.pc\py\Scripts\python.exe test\task_run.py "sentence" --old      a fresh agent with the installed pc, as before
~\.pc\py\Scripts\python.exe test\task_run.py --forget              the new way forgets what it has learned
```

The last line is the same for both: seconds, and what a [watch](../test/task_watch.py) saw that looks at the screen from the outside. The new way keeps what it learns in a home of its own, `~/.pc-new`.

## What it cannot do yet

- On Linux it has worked in [one test machine](../osworld/README.md) with Ubuntu, not on the desks of people. On a Mac no job has run yet.
- Play well in a view of three dimensions. It joins, buys, turns, aims and hits since it can turn the view and see who is there, but it does not know its way about: in a shooter, alone against five computer players, from one sentence, three games of three to four minutes brought 2 hits and 7 falls, 1 and 6, 1 and 6. Before it had these words it did not hit anybody there.
- Games that need long planning.
- It needs Claude Code on the computer, signed in.
