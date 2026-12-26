# A whole job: `pc task`

```
pc task "Write a list with milk, bread and eggs in Notepad and save it as C:\Users\me\list.txt"
```

`pc` takes the whole job. It looks, thinks and acts by itself until the job is done, says each step when it is done, and at the end how quick it was. The agent that calls it needs one command and no guide.

> **A first sample.** The way it was done before (an agent that calls `pc` step by step) is untouched and stays the usual one until this has won against it.

## How it works

Two halves work at the same time.

| | the slow half | the quick half |
|---|---|---|
| what it is | a language model | code on this computer |
| what it does | plans, and puts right what went wrong | presses, types, looks, waits, repeats what got lost, deals with what comes up |
| how long it needs | a second or more for each answer | thousandths to tenths of a second |

1. **The model writes while the hands work.** It answers with orders, one on a line, as far ahead as it can foresee. Each line is carried out the moment it is written. A program that the job calls by its name is opened before the model has said a word.
2. **Every step says what must be seen after it.** `click "Save" => no window "Save as", file "C:\list.txt"`. That is looked for at once: a window, words, what a field holds, a box that is ticked, a file.
3. **Only the step that went wrong is put right.** The model hears which one it was and what is there instead. It writes what is missing and then `go on`: the steps behind it are done as they were written.
4. **What gets in the way is dealt with on the spot**, by rules that hold for every program: windows that nag are put off with "later"; a program that pushes itself in front goes behind again; what lies out of sight is brought into sight; a letter that a busy program has swallowed is typed again. A shortcut or a turn of the wheel of which nothing came is done once more, a click or a whole text never: a server that answers after two seconds shows nothing in the first one.
5. **When the screen becomes another one while the model thinks**, it is told at once and thinks anew.
6. **The work goes on in one window.** What is typed never goes into another one that happens to lie in front, nor to where the cursor is after you have used the mouse yourself.
7. **What moves by itself** (a game, a machine to watch) is too quick for single orders. There the model writes a small program that runs on every picture, 20 to 60 times a second, and makes it better while it runs. It knows colours, places, speeds and keys, and nothing else: no files, no network, no other code.
8. **What was learned is what happened**: in this window, this step, that came of it. The next time the model gets to read it before it begins, also what did *not* work, and every step is checked again.

No program, no website and no kind of game stands in this code by name. [A test](../test/test_names.py) looks for that.

| File | What is in it |
|---|---|
| [pc_task.py](../pc_task.py) | the loop: orders, checks, repairs, the talk with the model, the stopwatch |
| [pc_orders.py](../pc_orders.py) | the small language of the orders, and how it is told to the model |
| [pc_think.py](../pc_think.py) | the model |
| [pc_react.py](../pc_react.py) | the small programs for what moves by itself |
| [pc_ways.py](../pc_ways.py) | what is remembered |
| [pc_world.py](../pc_world.py) | the real screen: eyes, hands and camera of `pc` |
| [pc_asks.py](../pc_asks.py) | what you are asked before it is done |

## What asks you

Paying, buying, deleting, sending and publishing, by the [rules](../README.md#safety) that `pc` has had all along. New here:

- whatever grants a right or installs something ("Allow", "Install", "Run anyway"), also a bare "Yes" below such a question
- a password on a website that the job does not name: it goes only to the one that was meant
- a program or a script that is not installed here and that the job does not name
- a command in a terminal that deletes, sends or installs something. Other commands are given without a question, as before
- more words for what has been asked all along: into the trash, uninstall, order, subscribe, publish, also in German, French, Spanish, Italian and Chinese

It counts what is pressed, whichever way: by its name, by a place in the picture, with the return key beside a button that sends, with alt and a letter. The small programs for games press nothing of the kind, they end there. What you have said no to, or not answered, is not done; it is not asked again, and the job ends with what is ready.

Move the mouse and it stops until you have let go. Esc in your agent, or ctrl+c, ends it.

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
| a list written and saved in Notepad | 4 s | 4 s |  | 0.6 s |  |
| a sum from the Calculator into a text file | 7 s | 7 s |  | 1.5 s |  |
| three files moved into a new folder | 12 s | 13 s |  | 3.0 s |  |
| two people entered into a form on an unknown page, with an advertisement in between | 11 s | 6 s |  | 2.9 s |  |
| two shapes drawn and saved in Paint | 15 s | 10 s |  | 4.3 s |  |
| a sign copied with the Character Map | 5 s | 6 s |  | 2.3 s |  |
| two cards pulled into other columns | 6 s | 5 s |  | 3.0 s |  |
| somebody looked up in a list of 300, the number entered at the end of the page | 12 s | 10 s |  | 4.5 s |  |
| something bought, up to the question before paying | 8 s | 10 s |  | 5.1 s |  |
| six sentences written while two windows push themselves in front | 11 s | 10 s |  | 2.4 s |  |
| a poem in Chinese, asked for in Chinese | 10 s | 7 s |  | 4.6 s |  |
| a picture turned and saved as another kind | 11 s | 8 s |  | 3.7 s |  |
| a table with sums in Excel | 15 s | 16 s | wrong | 2.6 s | 16.3 s |
| a connection set up in the Remote Desktop dialog and saved | 6 s | 6 s |  | 2.0 s |  |
| a program written, saved and run in IDLE | 12 s | 16 s |  | 3.1 s |  |
| a folder packed with 7-Zip | 11 s | 33 s |  | 5.8 s |  |
| a word replaced throughout a text | 7 s | 7 s | 24 s | 2.1 s | 10.9 s |
| something looked up in the Windows settings and written down | 16 s | 10 s |  | 4.1 s |  |
| a page in Word with a title, a sentence and a list | wrong | 16 s |  | 2.2 s |  |
| three slides in PowerPoint | wrong | 39 s |  | 105.5 s |  |
| a model sliced in PrusaSlicer with another infill | 46 s | 29 s |  | 6.5 s |  |
| an unknown game: things are caught | 74 s | 73 s | 228 s | 0.6 s | 10.1 s |
| an unknown game: things are jumped over | 67 s | 76 s | 83 s | 7.2 s | 9.0 s |
| an unknown game: things are clicked | 69 s | 69 s |  | 4.5 s |  |
| two facts found in a long report and compared | 19 s |  |  | 5.0 s |  |

- **The first movement** came after 0.0 to 0.5 s where the job names a program or an address, and after 1.5 s where it does not. **Between two movements** there were 0.6 s in the middle.
- **Wrong the first time:** the page in Word was right but for the capitals that Word puts in front by itself, and the judge did not know that. The slides failed: `ctrl+enter` asked the person because of a button "Allow editing", nobody was there, and it stopped. Both are mended, and the times are from after that.
- **What takes the time:** nearly every standstill of more than two seconds is the model that thinks about a screen it did not expect.

### On public websites

Never seen before, one run each. The times beside them are those of the old way [the day before](measured.md#a-website-it-has-never-seen), for jobs that were alike but not the same.

| Website and job | new | the old way |
|---|---:|---:|
| timeanddate.com: days between two dates | 26 s | 26 s |
| regex101.com: an expression tried out | 12 s | 25 s |
| CyberChef: a text as Base64 | 8 s | 19 s |
| ikea.com: the three cheapest floor lamps | 9 s | 18 s |
| Google Maps: a way on foot | 11 s | 13 s |
| desmos.com: two graphs, and where they cross | 7 s | 17 s |
| tldraw.com: two boxes with words and an arrow | 14 s | 30 s |
| Wikipedia: three heights on three pages | 19 s | |

| Game | how it went | the old way |
|---|---|---|
| Snake (playsnake.org) | the first time it learned in three short games and got 1,030 points in the fourth, 185 s in all; the second time 960 points; the third time it played after 3 s and got 985 points. Both times it was still alive after the minute | 1,290 points, 160 s in all |
| Breakout (jakesgordon.com) | played after 5 s, 1,805 points, 79 s in all | 2,550 points in 128 s; with a player made for such games 4,325 points in 90 s |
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

- Only Windows has been tried. Mac and Linux have the same eyes and hands, but no job has run there.
- Games that need more than colours, places and speeds: a view in three dimensions, long planning.
- It needs Claude Code on the computer, signed in.
