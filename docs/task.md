# A whole job: `pc task`

```
pc task "Write a list with milk, bread and eggs in Notepad and save it as C:\Users\me\list.txt"
```

`pc` takes the whole job. It looks, thinks and acts by itself until the job is done, says each step when it is done, and at the end how quick it was. The agent that calls it needs one command and no guide.

**A job may take longer than a call.** Many agents end a command after two minutes, or move it out of their sight. So a call comes back after 100 seconds at the latest: `STILL AT WORK`, and the job goes on by itself. `pc go` goes on following it, as often as it takes. When the job needs to know something it ends the call with `QUESTION`, and `pc go "the answer"` hands it over. Somebody who types it in a terminal of their own sees it through to its end. `PC_TASK_WAIT=600`, set before the call, says how many seconds a call follows a job, 0 for as long as it takes. A job that nobody has asked about for ten minutes ends by itself.

The job can also come out of a text file (`pc task C:\work\job.txt`), or from the command before it (`pc task <<'JOB'`): then no quote and no `$` in it can go wrong.

> **What every agent begins with**, on Windows and Linux, where a Claude Code is installed: [the guide](../skill/SKILL.md) is one short page that says to hand the whole job over. The way before, an agent that gives every step itself, stands beside it for what is too large for one job, and for computers without a Claude Code: `pc guide` prints [its page](../skill/steps.md).

![One sentence, and 25 seconds later a table with a chart stands in Excel and is saved](task.gif)

The film shows one run, filmed on 26 December 2026 in real time: *"In Excel make a table of the rain in the first half of the year: January 48, February 35, March 52, April 61, May 74, June 80. Put a column chart of it beside it with the title Rain in mm, and save it as P:\rain.xlsx"*. Its memory was empty, one step was put right, and the model was asked four times. It was the third take. In the first, which took 25.6 seconds, private things could be seen. In the second a window that had been left open got in the way, and it took 35.8. This one took 24.8. For the film Excel was told to begin with an empty sheet instead of its start page. 1.4 seconds are left out, those in which the window for saving can be seen, for it names the person.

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
7. **A program that answers slowly is looked at first**, as a person does it, and asked only for what its picture does not show. On Linux and on a Mac, where it takes seconds to read a picture, it is the other way round: the program is asked once more, and its picture is read only for what it does not tell. An editor that tells nothing of its text at all is read out of the file whose name stands in its title, as it was last saved, and the model is told that it was read there. In front of a screen on which nothing happens it never waits longer than eight seconds without telling the model. A terminal is another matter: there it can be seen whether the command still works, also under `sudo`, and one that does may be silent for 40 seconds.
8. **What moves by itself** (a game, a machine to watch) is too quick for single orders. There the model writes a small program that runs on every picture, 20 to 60 times a second, and makes it better while it runs. It knows colours, places, speeds and keys, and nothing else: no files, no network, no other code. Where a window has taken the mouse, so that moving it turns the view, it can turn the view, aim, and look straight ahead again as well: how far the mouse turns it, and how late that shows, is measured on the view itself, while it stands still. Who is to be seen there is told by a small net that knows people; it does not come with `pc`, and without it that word is missing. It is for games against the computer: unless the job says that it is one, the word does nothing.
9. **What was learned is what happened**: in this window, this step, that came of it. The next time the model gets to read it before it begins, also what did *not* work, and every step is checked again.

No program, no website and no kind of game stands in this code by name. [A test](../test/test_names.py) looks for that.

| File | What is in it |
|---|---|
| [pc_task.py](../pc_task.py) | the loop: orders, checks, repairs, the talk with the model, the stopwatch |
| [pc_orders.py](../pc_orders.py) | the small language of the orders, and how it is told to the model |
| [pc_think.py](../pc_think.py) | the model |
| [pc_react.py](../pc_react.py) | the small programs for what moves by itself |
| [pc_view.py](../pc_view.py) | turning the view, aiming, seeing who is there |
| [pc_extra.py](../pc_extra.py) | words of your own for the small programs |
| [pc_ways.py](../pc_ways.py) | what is remembered |
| [pc_world.py](../pc_world.py) | the real screen: eyes, hands and camera of `pc` |
| [pc_wish.py](../pc_wish.py) | what a job orders in its own words: to pay, to send, to delete, to install, or not to |
| [pc_asks.py](../pc_asks.py) | what is done at once, what the model hears of first, and what is not done |
| [pc_shell.py](../pc_shell.py) | what a command does that is given in a terminal of Linux or of a Mac |

## Words of your own

A small program knows colours, places, speeds and keys. When one machine, one game or one instrument needs more, you can add a word: a piece of Python that reads a certain dial, or that does a whole piece of work on every picture. It lies in the folder `words` beside the other things of `pc` (`~/.pc/words`), and there it counts from the next job on, without any restart.

```python
"""gauge(area)     how high the bar in this area stands, 0 to 100"""
def fits(window): return 'Boiler' in window.title       # for which windows. Leave it out, and it is there in all of them
def words(world, window, eyes, say):                    # asked once for every run of small programs
    def gauge(area):
        l, t, r, b = eyes.cut(area); part = eyes.now[t:b, l:r]     # the picture: rows, columns, red green blue
        return 100 * (part[..., 0] > 200).any(1).mean()
    return dict(gauge=gauge)
```

- **The model reads what stands at the top of the file**, once, when such a window lies in front. Say there what the word does, what it gives back, and how a small program should use it.
- **A word is called on every picture** and has to come back quickly. What takes longer belongs into a thread of its own.
- **A word that does the whole work** needs no better program. Say so at the top of the file, and that the model may answer `go on 600`: then nobody looks at it for 600 seconds, unless nothing moves in the window for ten. The job may take that much longer, and whoever follows it reads now and then what the word `say`s. Best is a program that ends by itself: `if n >= 20: stop('twenty are done')`.
- A file is read once and stays ready for the next job, until it is written anew. One that begins with `_` is only there for the others.
- When a file is not right the model is told what is wrong with it, and the others work all the same. No word of `pc` can be replaced.
- **It is code like any other on your computer.** It may do whatever you may, and `pc` does not look into it: put nothing there that you do not know. None comes with `pc`, none is fetched, and none is sent anywhere.

## What is done, and what is not

**What the job orders in its own words is done at once:** paying, buying, sending, publishing, deleting, installing, granting a right. No window asks you about it once more. The job is read for that in ten languages: "send the letter to Anna", "lösch die alten Mails", "把草稿发给安娜". What it says is not to be done ("only a draft, do not send it") is refused, every time.

**Of everything else of that kind the model hears before it is done:** what stands there, and that the job does not speak of it. Nothing is pressed then. When it has thought about that and gives the same order again it goes through, and counts as ordered from then on, for that program. This holds for

- a button that pays, buys, sends, publishes or deletes, by the words on it
- whatever grants a right or installs something ("Allow", "Install", "Run anyway"), also a bare "Yes" below such a question
- a command in a terminal that deletes, sends, installs or grants a right, also one that was copied from somewhere. On Linux and on a Mac the line is taken apart the way the shell does it, and a word counts only where it is an order: `rm old.txt` counts, `echo rm` and `grep -r delete .` do not. What a script does is not looked into, nor a line that comes from the list of earlier ones or is finished with the tab key
- on Linux and on a Mac also: commands in the line that the desktop puts up with alt+f2, shortcuts by what the menus of that very program call them (cmd+shift+d sends the letter in one program and is harmless in the next), and files that are programs although no ending says so
- a page that is nothing but a question, such as a sign-in that asks whether a stranger may read what is yours

**Not done until the job names it:** a password goes only to a website that the job names; a program or a script that is not installed here is started only when the job names it; people in a game are looked for only when the job says that all the others are computer players. The answer says what the job has to say.

**When something is left open that only you can know,** the model asks whoever has given the job: an agent reads `QUESTION` and answers with `pc go "the answer"`, after asking you if need be. In a terminal you do that yourself. The answer counts like the job.

`pc ask on` brings [windows that ask you](commands.md#the-questions-it-can-ask-you) instead, before each of these. What you say no to there, or do not answer, is not done, and the job ends with what is ready.

**What is only opened does not count**, even when such a word stands in its name: a tab ("Send / Receive"), a file or a folder (`payment 2026.xlsx`), a message in which somebody asks for something to be sent, a hit that explains how to delete something. An entry of a list that is called like an order does count, whatever it says it is: "Delete", "Send to Anna", "Delete this conversation and all of its messages". So does every button, every entry of a menu, the delete key on such a file, and pulling it into the bin.

It counts what is pressed, whichever way: by its name, by a place in the picture, with the return key beside a button that sends, with alt and a letter, with a letter alone in a question. A program that is too busy to say which buttons it has is read off its picture before a key goes down. The small programs for games press nothing of the kind, they end there.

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

### On Linux

A public test of a hundred jobs with checkers of its own has a page for itself: [OSWorld](osworld.md).

The same exam in the programs of another desktop ([test/task_linux.py](../test/task_linux.py)), 26 and 27 December 2026: Ubuntu 22.04 with Xfce on a rented computer with four slow cores and no graphics card, where every question to the model takes a way over a second computer. Five rounds, **each of them with an empty memory**, one run each, judged by the file, the page or the clipboard. Between the rounds `pc` was mended, so they are not five tries of the same thing.

**28 of 28 were right in each of the first three rounds, 27 of 28 in each of the last two.** What was wrong both times is the archive, and there a doubt remains about the first three rounds as well (3). Without the games, which are played for a minute, a job took 13, 16, 12, 12 and 12 s in the middle. The whole round took 591, 665, 647, 684 and 557 s.

| Job | 1 | 2 | 3 | 4 | 5 |
|---|---:|---:|---:|---:|---:|
| a sign copied with the Character Map | 3 s | 7 s | 6 s | 4 s | 3 s |
| six sentences written while two windows push themselves in front | 4 s | 6 s | 5 s | 5 s | 4 s |
| a poem in Chinese, asked for in Chinese | 7 s | 5 s | 5 s | 5 s | 5 s |
| a list written and saved in Mousepad | 7 s | 6 s | 6 s | 6 s | 5 s |
| a value looked up in "About Xfce" and written into a file | 6 s | 6 s | 7 s | 13 s | 14 s |
| a picture turned and saved as another kind in Pinta | 10 s | 8 s | 11 s | 9 s | 12 s |
| two cards pulled into other columns | 8 s | 8 s | 9 s | 8 s | 10 s |
| a sum from the calculator into a text file | 11 s | 8 s | 9 s | 9 s | 7 s |
| two facts found in a long report and compared | 11 s | 10 s | 12 s | 9 s | 10 s |
| two people entered into a form on an unknown page, with an advertisement in between | 13 s | 11 s | 9 s | 10 s | 10 s |
| three files moved into a new folder | 11 s | 28 s (1) | 10 s | 12 s | 10 s |
| something bought, up to the question before paying | 13 s | 14 s | 13 s | 11 s | 13 s |
| a colour changed in an Inkscape drawing, exported as a picture | 13 s | 16 s | 12 s | 13 s | 22 s |
| three decisions found in a text and written into another | 30 s (1) | 11 s | 10 s | 8 s | 10 s |
| two things set in the file manager | 12 s | 28 s (1) | 11 s | 12 s | 10 s |
| a photograph made smaller in GIMP | 20 s | 16 s | 13 s | 14 s | 17 s |
| somebody looked up in a list of 300, the number entered at the end of the page | 17 s | 17 s | 18 s | 19 s | 19 s |
| a tone made in Audacity and exported | 17 s | 18 s | 17 s | 18 s | 17 s |
| a program written, saved and run in Geany | 18 s | 30 s | 12 s | 22 s | 12 s |
| a page in LibreOffice Writer with a title, a sentence and a list | 18 s | 21 s | 24 s | 19 s | 21 s |
| a table with sums in LibreOffice Calc | 15 s | 26 s | 19 s | 26 s | 16 s |
| a word replaced throughout a text | 15 s | 19 s | 26 s | 26 s | 27 s |
| two shapes drawn and saved in Pinta | 17 s | 26 s | 25 s | 21 s | 18 s |
| three slides in LibreOffice Impress | 28 s | 26 s | 36 s | 27 s | 30 s |
| a folder packed with Xarchiver | 47 s | 18 s | 105 s (3) | wrong, 140 s (3) | wrong, 18 s (3) |
| an unknown game: things are clicked | 69 s | 68 s | 72 s | 71 s | 70 s |
| an unknown game: things are jumped over | 75 s | 77 s | 75 s | 76 s | 77 s |
| an unknown game: things are caught | 77 s | 132 s (2) | 72 s | 73 s | 71 s |

(1) Some 20 s of it were lost because `pc` did not see that something had opened: a text that the desktop dropped on the way, the entry "File Manager", which only hands over to a program that runs already, and that program's own settings. All three are mended, with a test each: the entry takes 0.5 s now, the settings 1.1 s.
(2) It tried the keys of the game one after the other, left and right again, found everything where it had been, and needed 66 s until it knew which of them moved it. In the first round that took 8 s. Since then it is told what goes where the keys point.
(3) In Xarchiver the return key adds the folder that is shown, although the path of another one stands in the field. Other programs go to that folder instead. So everything that lay there was packed. In both rounds the model saw it and wanted to take out what was too much, but deleting is asked about, and nobody was there to answer. In the first four rounds the check only looked whether the three files were in the archive, and called the fourth one right. For the first three nobody can tell any more whether anything else was in it. The check is exact now. Six more runs of this job alone: five right, one wrong in the same way.

### Games that nobody has explained, on Linux

Thirty-two games from the packages of Ubuntu, 26 December 2026, on the same rented computer. `pc task` had never been in any of them. One run each, with an empty memory and two minutes at most, from this sentence: *"Start the game NAME (COMMAND) and play it for a minute, as well as you can. Nobody has explained it."* What came of it was read off a film of the screen, not taken from what it says itself.

*Plays after* is the moment when its first small program begins to play, counted from the sentence. Until then it has started the game, found its way through the menus, tried the keys and thought. *By hand* are games in which nothing moves by itself: there it needs no program, and the first move came after some five seconds.

| Game | plays after | what came of it |
|---|---:|---|
| **A level, a puzzle or a round was won: 10** | | |
| Jump 'n Bump | 14 s | ahead of the computer by 5 to 2 |
| XBill | 15 s | the first game lost, in the second one level 1 finished |
| Hex-a-hop | 20 s | two puzzles solved, each at the first attempt |
| Pingus | 21 s | the first level with 10 of 10 saved, the second with 16 where 10 are enough |
| KGoldrunner | 22 s | the first two lessons solved |
| TecnoballZ | 22 s | all 40 bricks of the first level, five lives left |
| Berusky | 40 s | the first level solved: five keys, 93 steps |
| XGalaga | 40 s | level 1 cleared, 11,600 points, the last ship lost in level 2 |
| Granatier | 42 s | blasted its way through to the other player and won the round |
| Monsterz | 81 s | level 1 cleared. The game crashes at its start as Ubuntu ships it; it mended a copy first |
| **Played, and was not lost when the time was over: 9** | | |
| Funny Boat | 16 s | 75 points, then 180, the best in its list |
| KDiamond | 30 s | 134 points |
| Cuyo | 31 s | a fifth of the first level |
| Nibbles | 31 s | third of four worms, with all its lives |
| Quadrapassel (falling blocks) | 31 s | 12 lines, level 2 |
| Crack Attack | 47 s | kept the pile low for more than a minute |
| AisleRiot (Klondike) | by hand | 31 moves, few of them any good: 3 points |
| Biniax 2 | by hand | 660 points in 45 moves |
| KMahjongg | by hand | 50 of 144 tiles, no wrong move |
| **Played badly: 10** | | |
| Sopwith | 23 s | crashed again and again, 200 points at best |
| Which Way Is Up | 26 s | climbed twice, fell twice |
| Tower Toppler | 26 s | came up a little, twice |
| Pong2 (in three dimensions) | 28 s | 0 to 11 |
| SuperTux 2 | 31 s | past the first enemies, several lives lost |
| KBounce | 33 s | two of three lives lost in level 1 |
| Vodovod | 41 s | 20 points, then its program chose "Exit" in the menu |
| Zaz | 43 s | the first level lost after a minute |
| IceBreaker | 44 s | several games lost in level 1 |
| Alex 4 | 58 s (its story takes 38 s) | 170 points |
| **Not really played: 3** | | |
| XScavenger | 50 s | is played with the number pad, and those keys were unknown to it |
| Virus Killer | 91 s | lost a minute in title pages and menus |
| WING | | takes the whole screen past the window manager, and its window was not seen |

- **A program was playing after 31 s in the middle**, after less than a minute in 26 of the 28 games that need one. Most of that time is the model thinking, 10 to 30 s in one piece.
- **What it is good at:** what can be seen at a glance and answered with a rule: something flies, falls, is shot at or has to be hit, and puzzles that stand still. **What it is bad at:** running and jumping through a world in which the first wrong jump costs a life, what comes at it from the depth of the picture, and games in which it takes minutes until a mistake shows.
- **What went wrong was looked for the same day.** Most of it was on this side of the screen, not in the model: a click by its place took 0.6 s, a number pad was unknown, a remark between two orders cost a new question. Five were played once more after that, again with an empty memory: IceBreaker cleared the first two levels, XBill cleared the first with 226 points and lost no computer, Quadrapassel came to 14 lines, WING could be played (and no key was found that fires), and in Crack Attack the first program pressed nothing for half a minute.

### The same games a second time

Eight games, each played twice in a row on the same computer and from the same sentence: first with an empty memory, then with what the first try had left there. That is the last small program that played well, the size of the window it was written for, and what it came to.

| Game | first time: plays after | what came of it | second time: plays after | what came of it |
|---|---:|---|---:|---|
| Kollision | 9 s | hit after 42 s on "Hard" | 4 s | 72 s on "Hard" and not hit |
| Wor War VI | 19 s | no points | 6 s | 4,680 points, all three lives left |
| Kobo Deluxe | 24 s | first stage cleared, 698 points, one ship lost | 8 s | first stage cleared, 923 points, no ship lost |
| Tennix | 24 s | behind by 0 to 2 | 4 s | behind by 0 to 2 |
| Kapman | 34 s | 2,410 points, one life lost | 5 s | 1,780 points, two lives lost |
| Open Invaders | 40 s | 1,300 points, two of three lives lost | 25 s | 2,300 points, and a second game begun |
| Frozen Bubble | 51 s | the first level not cleared | 5 s | the first two levels won |
| KLines | by hand | 40 points | by hand | 40 points |

- **A game that is known is played after 4 to 8 s**, where it was 9 to 51 s the first time. Open Invaders shows title pages for some 20 s, and no key gets past them.
- **Five went better, two the same, Kapman worse.** It is the same small program with other opponents, and one run each: chance has its share in every line.
- This test found a fault: what was kept of Frozen Bubble lacked one line, broke off at once, and the second game began after 17 s. The line above is from after the mend, and a third game came out like the second.

### Its hands and eyes on Linux and on a Mac, without the model

What every job stands on ([test/task_play.py](../test/task_play.py)): twenty small jobs written by hand, in a window with one control of every kind and in the text editor of the system. A box is ticked, an entry is chosen from a menu inside a menu, something is dragged, a button out of sight is brought into sight, an explanation is read under the pointer, a new text is saved under a whole path, another one is opened by its path, changed and saved under a new name over the one that is proposed. 27 December 2026, on rented computers at GitHub.

| System | right | in the middle | the longest |
|---|---:|---:|---:|
| GNOME 50 (Ubuntu 26.04) | 20 of 20 | 0.8 s | 5.2 s |
| GNOME 46 (Ubuntu 24.04) | 20 of 20 | 0.8 s | 4.9 s |
| GNOME 42 (Ubuntu 22.04) | 20 of 20 | 0.7 s | 5.0 s |
| KDE Plasma 6.6 | 20 of 20 | 0.6 s | 2.7 s |
| macOS 26 | 20 of 20 | 1.1 s | 8.4 s |
| macOS 15 | 20 of 20 | 1.1 s | 9.3 s |
| macOS 15, Intel | 20 of 20 | 2.1 s | 15.6 s |

The longest is nearly always the text that is opened, changed and saved under a new name: six movements, two windows for files. On GNOME 50 it was the new text that is saved under a whole path. **No whole job with the model has run on these computers yet**: no sign-in goes to a rented computer of somebody else. On GNOME there are those of [OSWorld](../osworld/README.md), in a test machine at home.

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

- Whole jobs have run on Windows, on Linux with Xfce (X11) and in [one test machine](../osworld/README.md) with Ubuntu's GNOME (X11), not on the desks of people. On KDE, on Wayland and on a Mac only its hands and eyes were tried, without the model.
- Play well in a view of three dimensions. It joins, buys, turns, aims and hits since it can turn the view and see who is there, but it does not know its way about: in a shooter, alone against five computer players, from one sentence, three games of three to four minutes brought 2 hits and 7 falls, 1 and 6, 1 and 6. Before it had these words it did not hit anybody there.
- Games that need long planning, or a world to run and jump through.
- It needs Claude Code on the computer, signed in.
