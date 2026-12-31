# How it was measured, and how far it is tested

Most times come from **one laptop** with an Intel Core i7, 14 GB of memory and English Windows 11. Those for administrator programs come from GitHub's servers, those for [Linux and Mac](#linux-and-mac) and for [how soon a fresh agent begins](#how-soon-a-fresh-agent-begins) from the computers named there, and a part of the tests was repeated [on a stronger computer](#on-a-stronger-computer). The times in the tables are of 24 December 2026, those of the [two models](#does-a-smaller-model-make-it-quicker) of the day after. Back to the [front page](../README.md).

A lot else was running on that laptop, and it was often short of memory. The same job can take two to three times as long there from one day to the next. A time is a single run, not an average, unless something else is said.

**The tool alone** means: without the thinking of a model, with steps that were known beforehand. **An agent** means Claude Code, with all its thinking. No agent of another maker has been measured yet, only [an imitation of one](#an-agent-of-another-maker).

**A job is right** when the right thing came out: the file, the page, the setting of Windows. What `pc` says about itself does not count. Only where reading itself is tested does the test look at what `pc` has read.

- [OSWorld: a hundred everyday jobs, before and now](osworld.md), on a page of its own
- [A program it has never seen](#a-program-it-has-never-seen)
- [A real agent, its thinking included](#a-real-agent-its-thinking-included)
- [How soon a fresh agent begins](#how-soon-a-fresh-agent-begins)
- [An agent of another maker](#an-agent-of-another-maker)
- [Does a smaller model make it quicker?](#does-a-smaller-model-make-it-quicker)
- [A website it has never seen](#a-website-it-has-never-seen)
- [A game it has never played](#a-game-it-has-never-played)
- [Whole jobs and single skills](#whole-jobs-and-single-skills)
- [On a stronger computer](#on-a-stronger-computer)
- [How long a step takes](#how-long-a-step-takes)
- [Programs that run as administrator](#programs-that-run-as-administrator)
- [Linux and Mac](#linux-and-mac)
- [On GitHub, with every change](#on-github-with-every-change)
- [The films](#the-films)
- [What the numbers do not show](#what-the-numbers-do-not-show)
- [What does not work yet](#what-does-not-work-yet)
- [Run it yourself](#run-it-yourself)

## A program it has never seen

[test/mastery.py](../test/mastery.py) throws away what `pc` knows of the menus of a program, learns them anew with a stopwatch, and then does a whole job in it. This is the tool alone.

| Program | Known after | Commands | Then a whole job | Done after |
|---|---:|---:|---|---:|
| 7-Zip | 3.3 s | 87 | a folder packed with a password | 3.8 s |
| IDLE | 7.1 s | 53 | a program written, saved and run | 6.7 s |
| PowerShell ISE | 9.5 s | 92 | a script written, saved and run | 6.9 s |
| Character Map | 2.2 s | 16 | a character looked up and copied | 2.6 s |
| Access | 15.5 s | 159 | a database with a table | 12.9 s |
| PrusaSlicer | 9.4 s | 85 | a model loaded, sliced and saved for the printer | 12.7 s |
| VLC | 3.6 s | 75 | a sound turned into an MP3 | 7.8 s |
| Git GUI | 6.8 s | 8 | a repository made, three files committed | 9.1 s |
| Event Viewer | 4.7 s | 27 | a log filtered and saved | 17.0 s |
| Excalidraw, a website | 1.9 s | 67 | two shapes and an arrow drawn | 3.2 s |

- **Known after:** from the start of the program until its menus and tabs are read and its keys are noted. The test then looks whether certain commands are among them, with the right keys.
- **Commands:** how many of them it knows then, wherever they are hidden.
- **Done after:** from the start of the program to the finished job, all in one call. This is another thing than learning, so it may well take longer.

They were chosen because they are so different:

| Program | What is special about it | How the result is checked |
|---|---|---|
| 7-Zip | Windows' own controls | the packed file is there and marked as encrypted |
| IDLE | draws its menus itself | the program has run, and its result is in a file |
| PowerShell ISE | made with WPF | the script has run, and its result is in a file |
| Character Map | a single dialog | the euro sign is on the clipboard |
| Access | Office, with a first page before the real one | the database is opened by other means, and the table is in it |
| PrusaSlicer | made with wxWidgets | the file for the printer is there and not too small |
| VLC | made with Qt | the MP3 is there and not too small |
| Git GUI | made with Tk: it tells the name of no button | git itself knows the commit |
| Event Viewer | runs inside another program, with a list of tens of thousands of lines | the saved log is there and not too small |
| Excalidraw | a website that draws everything itself | the page itself holds the two shapes and the arrow |

None of the ten has steps of its own in the code. Three come with advice for the agent ([pc_tips.py](../pc_tips.py)): a few lines for VLC and PrusaSlicer, a worked example for Access. VLC also comes with a list of its shortcuts.

"Known" does not mean everything. What a program shows only later, such as the menus of another window, is learned when it appears.

## A real agent, its thinking included

A fresh agent got one job, in a sentence, in a program that it had never used. The time runs from the request to its answer, with all its thinking. Then **other** fresh agents did jobs of the same kind, one after the other, with other content, on the same computer, while `pc` was being improved.

| Program | Job | First time | Later runs, in their order |
|---|---|---:|---|
| Desmos, a website | two curves drawn. Where they meet, the agent worked out beside it | 15 s | |
| Settings | which update came last | 19 s | |
| diagrams.net, a website | a flow chart | 23 s | 18 s |
| DirectX Diagnostic Tool | the report saved | 28 s | 26, 24, 23 s |
| Certificate manager | a certificate exported | 31 s | 23, 26, 22, 21, 18, 17 s |
| Photos | a picture turned, a copy saved | 37 s | 43, 35, 30, 21, 20, 22, 16 s |
| Photopea, a website | a shape and a word, saved as PNG | 102 s | 108, 116, 136, 92, 106, 62, 80, 41, 39 s |
| System Information | a list saved as a file | not timed | 18, 19, 14 s |

- **Photopea:** only the agents of the last two runs saw a note for this website ([pc_tips.py](../pc_tips.py)), written from the tries before.
- **The DirectX Diagnostic Tool** gains little, because most of its time goes into gathering the report.
- **Games:** 2048 and Breakout played by themselves 55 to 60 s after the request. The agents did not master them.
- **The agents** were Claude Code with Claude Opus 5.6, its effort set to low. With high effort two of the first jobs took about as long: 27 s with the DirectX Diagnostic Tool, 33 s with the certificate manager.
- **Not in the table:** four runs that did not end with the job done in that program. One with the certificate manager was stopped after 209 s, because a window with more rights lay in front (mended since). One was asked for a certificate that was not on the laptop, and said so. The window of Component Services has no command for what was wanted. 7-Zip asked for a password, and the agent left that to the person. Two more agents did not need `pc` at all, because IExpress and VLC have a command line.
- There is no script for this in the repository.

## How soon a fresh agent begins

Somebody installs `pc`, says one sentence, and waits. Until 27 December 2026 Claude Code then read a long guide about single steps, and often looked at the screen before it did anything. In the session that had just installed `pc`, nothing at all moved for 23 seconds. Now it reads [one short page](../skill/SKILL.md) with one command in it: hand the whole job over to [`pc task`](task.md).

| One sentence | First movement, before | Done, before | First movement, now | Done, now |
|---|---:|---:|---:|---:|
| a list written and saved in Notepad, by the session that had just installed `pc` | none | given up after 23 s | 4.1 s | 8.6 s |
| the same, by one that finds no guide and has only the last line of the installer | not tried | | 2.3 s | 7.8 s |
| a list written and saved in Notepad | 6.2 s | 11.4 s | 5.6 s | 9.5 s |
| a sum in the Calculator | 3.2 s | 10.3 s | 3.9 s | 8.4 s |
| a sign copied with the Character Map | 4.3 s | 15.0 s | 4.6 s | 12.7 s |
| a program written, saved and run in IDLE | not tried | | 5.1 s | 17.2 s |
| something looked up in the Event Viewer and written into a file | not tried | | 6.6 s | 34.8 s |

- **First movement:** from the sentence until a watch outside sees the first new window or the pointer move. **Done:** the last word of the agent. One run each, judged by the file, or by what the program showed. All were right, but for the one that was given up.
- **The agent** was Claude Code with Claude Opus 5.6, as it comes, with 153 guides and 234 tools for other things beside this one. `pc` was asleep, and it knew nothing of any program.
- **The computer** was not the laptop but a desktop with an Intel Core i7 of 24 threads, 64 GB of memory and Windows 11.
- **What is left is the model:** it takes two answers, one to read the page and one to give the command. `pc` itself needs about one second when it is asleep, and less than half a second when it is awake.
- **With 0.4.1, on 28 December 2026,** three of them were done once more, this time with `pc` awake: the list after 3.8 seconds and done after 7.9, a sum after 2.9 and 5.7, the sign after 2.9 and 9.6.
- **Only Claude Code on Windows was measured here.** Since 0.4.1 every other agent gets the same page, on Windows and on Linux, where a Claude Code is installed for it to think with.

## An agent of another maker

With 0.4.0 only Claude Code got the short page. All others got the long one about single steps. Grok Build and Antigravity read it, never called `pc task`, and pressed one button a call. Since 0.4.1 they all get the short page.

What that changes was measured with an imitation: Claude Sonnet 5.6 with medium effort, and nothing but a shell as those agents have it. A command is ended after 120 seconds, 10,000 characters of an answer are shown, and the guide lies in `~/.agents/skills`, where such agents look for it. It was given twelve tasks of [OSWorld](../osworld/README.md), the same ones for both pages, four machines at once, on 28 December 2026.

| Twelve tasks | 0.4.0, the long page | 0.4.1, the short page |
|---|---:|---:|
| right | 11 | 11 |
| time for a task, in the middle | 42.5 s | 30.7 s |
| time for a task, on average | 97.6 s | 49.3 s |
| the longest | 505 s | 258 s |
| commands for a task | 15.8 | 3.2 |
| commands that failed, all together | 13 | 0 |

- **The three commands** are: read the page, hand the job over, and for a job that takes longer than 100 seconds `pc go` once or twice more.
- **These twelve tasks were used for practising** while `pc` was being made. How it does with tasks that it has not seen stands [on the page about OSWorld](osworld.md).
- **It is an imitation.** The real ones think at their own speed and have habits of their own.

## Does a smaller model make it quicker?

Not here. Fifteen jobs were done twice by fresh agents (Claude Code, effort low): once with Claude Opus 5.6, once with Claude Haiku 5.5, one after the other, with the same request. Before each of them `pc` was put back to what it had known at the beginning. The time runs from the moment when everything was ready until the last word of the agent. A job counts when the file that came out was right.

| Job | Opus 5.6 | Haiku 5.5 |
|---|---:|---:|
| **Programs in which `pc` had done such a job before** | | |
| Certificate manager: a certificate exported | 19 s, 15 s | 10 s ¹, 23 s |
| Photos: a picture turned, a copy saved | 18 s, 21 s | 39 s, 26 s |
| System Information: a list saved as a file | 17 s, 14 s | 68 s, 33 s |
| Photopea, a website: a square and a word, saved as PNG | 33 s, 185 s ² | 35 s, given up after 41 s |
| PrusaSlicer and Notepad: a model sliced and saved, time and weight written down | 31 s | 37 s |
| **Programs of which `pc` knew nothing** | | |
| 7-Zip: two files packed, best compression | 36 s | 47 s |
| VLC: a playlist of two sounds | 27 s | 37 s |
| GeoGebra, a website: a circle, a line, where they cross | 254 s ³, then 66 s | 139 s, then 117 s |
| JS Paint, a website: moon, meadow or field, a word | 101 s ⁴, then 112 s | given up after 36 s ⁴, then 315 s |

¹ With a command of the shell instead of the program. ² 120 s of it: `pc web --help` waited for an input that never came. ³ 120 s of it: the word `python` of this Windows is only a door to the Store, and hung. ⁴ A page asked "Leave site?" and held up the browser: 30 s for one, the end for the other. The second times of the last two rows are of the same day, after the mends below, with another drawing.

- **Right:** Opus fifteen of fifteen, Haiku thirteen.
- **Quicker:** Opus in eleven of the thirteen that both did.
- **Why:** an answer of Haiku did not come sooner. For each call it thought 2.5 s, Opus 2.4 s. And it needed more of them, twelve for a job instead of seven.
- **Haiku first, Opus when it is stuck,** was not tried as such. By these numbers it is no gain: what Haiku has spent until it gives up, 36 and 41 s, comes on top.
- **Left out:** a sixteenth job, given to Haiku only. It asked for a print setting that this printer does not have, and Haiku rightly said so.
- **So for speed:** the stronger model with its effort set to low. The price was not compared. Each job was done once or twice by each, on a busy laptop, so a few seconds mean nothing.

What the two stumbled over was put right on the same day. Measured with the tool alone:

| What was in the way | Before | After |
|---|---:|---:|
| a page asks "Leave site?" and nobody waits for that: every call to the browser hung | over 60 s | 0.9 s |
| `pc web --help` waited for an input | 120 s | 0.2 s |
| a program whose window was closed a moment ago was taken for one that is just starting: the next job in Photos | 31 s | 13 to 18 s |
| signs like `(` were sent as other keys, and a page that listens to the keys got no text: circle, line and crossing points in GeoGebra | not possible | 3.9 s |
| menus made of plain words were not seen: commands known of Photopea | 81 | 226 |
| a wait for a word that never comes, behind a slicing of 11 s, with a limit of 120 s | 120 s | 21 s |

**Behind something that takes long** nobody has to notice that it is over: the next steps are sent along at once. In PrusaSlicer the model was loaded, sliced and saved in one call, in 15 s with Opus and 20 s with Haiku. In the films `pc` went on 0.3 and 1.6 s after the slicing was done; the longer pause that could be seen there, 12.5 s, was the model looking and thinking.

## A website it has never seen

Twenty-seven jobs on twenty-six websites, on 25 December 2026, each by a fresh agent (Claude Opus 5.6, effort low), with `pc` knowing nothing of the website. The time runs from the request to the answer, all thinking included. In between `pc` was improved, so the rounds are not of the same version.

| Round | Website and job | Time |
|---|---|---:|
| 1 | mermaid.live: a diagram as SVG | 31 s |
| | sqliteonline.com: a sum over a table as CSV | 49 s |
| | piskelapp.com: a drawing of single points as PNG | 64 s |
| | SVG-Edit: a drawing as SVG | 79 s ¹ |
| 2 | regex101.com: an expression tried out | 25 s |
| | kleki.com: a picture painted, as PNG | 63 s |
| | vectorpea.com: a shape as SVG | 77 s |
| 3 | timeanddate.com: days between two dates | 26 s |
| | jasondavies.com: a word cloud as SVG | 55 s |
| | jsoneditoronline.org: a list sorted, as JSON | 57 s |
| | onlinegantt.com: a plan of three tasks | 88 s |
| 4 | CyberChef: a text turned twice, as a file | 19 s |
| | tldraw.com: two boxes and an arrow as SVG | 30 s |
| | dillinger.io: a page of Markdown as HTML | 31 s |
| | rawgraphs.io: a bar chart as SVG | 63 s |
| | **From here on with `save(path)` and pictures of the page in its own size** | |
| 5 | tableconvert.com: a table as Markdown | 16 s |
| | carbon.now.sh: a picture of code as SVG | 19 s |
| | diagrams.net: a flow chart as SVG | 40 s |
| | sketch.io: a circle and a line as PNG | 52 s |
| 6 | Google Maps: a way on foot | 13 s |
| | ikea.com: the three cheapest floor lamps | 18 s |
| | photopea.com: a word in a picture as PNG | 39 s |
| | excalidraw.com: a triangle of circles as PNG | 78 s ² |
| 7 | desmos.com: two graphs as PNG | 17 s |
| | excalidraw.com once more | 40 s |
| | qrcode-monkey.com: a QR code as PNG | 41 s |
| | tablesgenerator.com: a table as LaTeX | not done ³ |

¹ About 15 s of it because the address in the request was wrong. ² About 35 s of it by a mistake of that version: the website could not hand its file over. Mended before round 7. ³ It wanted to press *Remove* for a column too many. `pc` asked the person at the computer, nobody was there, and it stopped.

- **Within a minute:** nine of fifteen in the first four rounds, ten of twelve in the last three. In the middle 55 s before, 39 s after.
- **What was made was looked at** or checked in the file: all of it was right.
- **What took the time** in the first rounds: finding where a website saves, waiting for the file and putting it into its place (six of eight jobs), and places read off a picture that was smaller than the page (three of eight).

`save(path)` alone, without an agent, on seventeen of these websites right after they were opened: the file was there after 0.2 to 3.6 s, in the middle after 1.0 s, on all seventeen.

## A game it has never played

Fourteen times a game on a website, on the same day, each by a fresh agent (Claude Opus 5.6, effort low), with `pc` knowing nothing of the game. Each was asked for as many points as it could get in about a minute of play. *Played after* is the time from the request until something played well, *in all* the time to the answer, the minute of play included.

| Round | Game | Played after | In all | The game showed | Played by |
|---|---|---:|---:|---|---|
| 1 | a running dinosaur (chromedino.com) | 69 s | 145 s | 713 points | a program the agent wrote |
| | Pong (ponggame.org) | 166 s | 267 s | won 10 to 0 | the same |
| | Breakout (jakesgordon.com) | 45 s | 128 s | 2,550 points | the same |
| | 2048 (play2048.co) | 65 s | 140 s | 5,384 points | the same |
| 2 | Pong (jakesgordon.com) | 50 s | 135 s | 1 to 1 | a program the agent wrote |
| | the dinosaur (elgoog.im) | 75 s | 154 s | 779 points | the same |
| | Snake (playsnake.org) | 70 s | 160 s | 1,290 points | the same |
| | Space Invaders (freeinvaders.org) | 57 s | 137 s | 2,270 points | the same |
| | **From here on with players that find their own figure** | | | | |
| 3 | Pong (jakesgordon.com) | 17 s | 82 s | 1 to 6 ¹ | `pc play .. paddle` |
| | the dinosaur (elgoog.im) | 11 s | 87 s | 382 points | `pc play .. runner` |
| | Breakout (jakesgordon.com) | 16 s | 90 s | 4,325 points | `pc play .. paddle` |
| | Snake (patorjk.com) | 64 s | 227 s | 61 long ² | a program the agent wrote |
| 4 | Pong (jakesgordon.com) | 17 s | 83 s | 1 to 0 | `pc play .. paddle` |
| | Snake (patorjk.com) | 14 s | 79 s | 56 long, still alive | `pc play .. snake` |

¹ It lost sight of the ball behind the net, whose dashes look just like it. Mended before round 4. ² The player of `pc` was too slow for a field that fills the whole page. Mended before round 4.

- **Without a program of its own:** the five games of the last two rounds in which a player of `pc` played were being played 11 to 17 s after the request. In the first two rounds it had taken 45 to 166 s.
- **Not better in everything:** with the dinosaur the agents' own programs got further (713 and 779 points) than the player (382).
- **Only three kinds of game** have such a player: a paddle, a runner, a snake. For all others the agent still writes its own program, or `pc` finds out by itself what follows the keys, which works for simple games only.
- **In made-up games** of the same kinds ([test/test_reflex.py](../test/test_reflex.py)), six different ones each: the paddle lost less than one ball in 45 s, the runner fell less than once in a minute, the snake ate about 30 in a minute and did not run into anything.

## Whole jobs and single skills

**Thirty whole jobs in a row** ([test/bench.py](../test/bench.py)), each from the empty screen to the finished result: 30 of 30 right in the last run, with 459 s of work in `pc`, about 15 s each, while the laptop was busy. The run before it, in the morning of the same day, also had all thirty right, in 402 s. The quickest one with all right took 297 s, the day before. Others, while `pc` was being built, had 25 to 29 right.

The checking of the results is not in these times. The steps were known beforehand: the time an agent needs to think comes on top.

| Kind | The jobs |
|---|---|
| Documents | an article with headings, a list and page numbers, saved for Word and as a PDF; one letter for two customers; minutes made of notes; a poster with a drawing; slides |
| Tables | sales with sums and a chart; an invoice with tax; a file from elsewhere turned into a workbook; a sum looked up for a letter; sums from the calculator |
| Texts | a to-do list, closed, opened and changed; opening hours in two languages; a log cleaned up and saved under a new name |
| Files | files sorted into folders; a folder packed and unpacked; photos renamed; a project with its first commit |
| Pictures | a clock, a pig and a boat drawn in Paint with the mouse; a photo made smaller, turned, and saved as another kind of file |
| Things and sounds | a cube sliced for the 3D printer; a playlist kept |
| The computer itself | its maker and processor, the settings of its screen, and the laps of a stopwatch, each written into a file |
| Web pages | an order in a made-up shop with the cookies refused; a film found on YouTube, played and skipped forward; heights of mountains from Wikipedia in a table |
| Trouble | a text written while two windows push themselves in front, then a program that freezes in the middle of its work |

**Nine everyday things that belong to no program** ([test/everyday.py](../test/everyday.py)): printing to a PDF, a folder made, filled and packed by its menus, a file made read only, a piece cut out of the screen, the Run window, the Start menu, a symbol, a terminal, a second desktop. 9 of 9 were right, in 49 s. Six of them had failed when the test was new.

**An exam of basic skills** ([test/basics.py](../test/basics.py)) with 97 checks: what everybody does at a computer, each once, in the window, the folder or the page. Three of them need Word. GitHub runs the other 94.

| Part | Checks | For example |
|---|---:|---|
| Controls | 15 | a drop-down list, a slider, a date, a menu inside a menu |
| Mouse | 11 | the right and the middle button, resting on something, a button far outside of what can be seen |
| Keys | 7 | shortcuts, letters of every kind, marking and copying |
| Drag and drop | 4 | inside a window, and as a copy with ctrl held |
| Files | 12 | a file dragged into a folder, into another program, onto a web page |
| A folder with 300 files | 13 | one far down is chosen, and carried into a folder at the top |
| The menus of the File Explorer | 7 | another view, a new name, a new folder, a file cut out and put into it |
| Windows | 7 | large, small, away and back, moved and pulled larger |
| Programs that start others | 2 | the button is pressed only once, however long it takes |
| Long lists | 5 | a row far down is pressed by its name |
| Pages | 3 | of three pages the one in front is meant |
| Reading | 2 | a window that refuses to be read as a whole is read box by box |
| Windows itself | 6 | the loudspeaker, the clipboard, the taskbar, the desktop |
| Word | 3 | words marked and made bold |

**Aiming** has a [shooting range](../test/range.py) of its own: twelve things that stand, walk or run, and twenty circles to click. [test/parts.py](../test/parts.py) goes through 31 single skills in real programs. In the last full run 29 were right. The other two were right when they were done again, one of them after it had been mended.

**A made-up computer** ([test/test_steps.py](../test/test_steps.py)): more than 340 checks of what is really pressed, typed, closed and repeated, without opening a window. Every mistake that is found gets a line there, so that it does not come back.

## On a stronger computer

On 27 December 2026 a part of these tests was repeated on a desktop computer: an Intel Core i7 with 24 threads, 64 GB of memory, a screen of 3440 x 1440, English Windows 11. Somebody's own work lay open on it, so whatever starts Office or the usual browser was left out there.

| Program | Known after, laptop | Known after, desktop | Commands, laptop | Commands, desktop | Whole job, laptop | Whole job, desktop |
|---|---:|---:|---:|---:|---:|---:|
| IDLE | 7.1 s | 3.5 s | 53 | 53 | 6.7 s | 4.5 s |
| PowerShell ISE | 9.5 s | 5.5 s | 92 | 97 | 6.9 s | 5.8 s |
| Character Map | 2.2 s | 3.0 s | 16 | 16 | 2.6 s | 1.9 s |
| PrusaSlicer | 9.4 s | 6.1 s | 85 | 85 | 12.7 s | 10.9 s |
| VLC | 3.6 s | 3.1 s | 75 | 76 | 7.8 s | 8.4 s |
| Git GUI | 6.8 s | 2.7 s | 8 | 10 | 9.1 s | 14.1 s |

- **All six jobs came out right.** So did 9 of 9 whole jobs of [test/bench.py](../test/bench.py) in 50 s, 19 of 19 single skills of [test/parts.py](../test/parts.py) in 46 s, and 6 of 6 everyday things in 16 s.
- **Four times the threads do not make it four times as quick.** Most of a job is the time that programs need to open a window or to write a file. The job in Git GUI even took longer there. Nobody has found out why yet.
- **A small job in the File Explorer** (31 December 2026): in a folder with 300 files another view is chosen, a file far down gets a new name, a folder is made, the order is turned round, and one more file is cut out and put into that folder, all by the menus of Windows 11. All five came out right, in 12.1 and 11.9 s. Version 0.5.0 got one of the five done, in 120.0 and 72.3 s: once one of its menus has been open, the File Explorer tells other programs nothing of its files any more. The first of each two runs began with nothing learned.

## How long a step takes

| What | Time |
|---|---|
| one step | about a tenth of a second |
| finding a button | 20 to 40 thousandths of a second |
| a full screen read as text | about a tenth of a second, and afterwards only what has changed |
| the names of 4836 files in a folder | a third of a second |
| a form of six fields on a website, the second time | 1.8 s |

There is no script for these in `test/`: take them as an order of magnitude.

## Programs that run as administrator

[test/test_admin.py](../test/test_admin.py) sets the administrator part up with the full rights that GitHub's servers have, so the question of Windows itself never comes up there. Then a `pc` with ordinary rights makes a key in the registry editor (2.3 s) and changes the way a service starts (1.8 to 2.4 s). At the end that part is taken away again. The test plays the person who answers the questions of `pc`.

This runs on GitHub's Windows Server with every change. On a laptop with Windows 11 it was tried once: Windows asked its question, and Character Map was then opened as administrator, written into, read and closed.

## Linux and Mac

These numbers come from other computers than the rest of this page, and nobody sat at any of them. **On a Linux computer or a Mac that is used every day nothing was tried yet.** The times are of 24 to 26 December 2026, single runs unless something else is said.

| Name in the tables | What it was |
|---|---|
| X11 | Ubuntu 22.04 with the desktop Xfce, on a rented virtual computer with 4 cores, 8 GB and no graphics card |
| GNOME | Ubuntu 26.04 with GNOME 50 on Wayland, in a container on such a computer, with the desktop's own window for saving as everybody has it. The older GNOME 46 and 42 have [a table of their own](#older-versions-of-gnome) |
| KDE | Ubuntu 26.04 with KDE Plasma 6.6 on Wayland, on one of GitHub's computers. They are not all equally fast: the same six jobs took 5.3 s on average in one round and 7.7 s in the last |
| Mac | GitHub's computers: macOS 15 and 26 with an Apple chip, macOS 15 with an Intel processor. Reading a word from a picture takes 1 to 3.4 s there, and 0.1 to 0.5 s on a real Mac with an M1 |

**How far it reaches**

| | X11 | GNOME | KDE | Mac |
|---|---|---|---|---|
| The exam of basic skills, without what only Windows has ([test/basics.py](../test/basics.py)) | 66 of 67, in 68 s | 65 of 65, in 77 s | 65 of 65, in 61 s | 67 of 67 on macOS 15 (101 s), on macOS 26 (114 s) and with Intel (171 s) |
| Files saved in kinds that a person would ask for ([test/saves.py](../test/saves.py)) | 52 of 52 in 20 programs, 2.6 s each | 19 of 19 in 7 programs, 2.9 s each | 15 of 15 in 6 programs, 2.9 s each | not tried |
| Work that needs an administrator ([test/admin.py](../test/admin.py)): a disk formatted, a package, a new person, the time zone, a process ended, a file of the system, a printer | 7 of 7, 6.3 s each | not tried | not tried | a process ended in Activity Monitor |

- **X11, the one that is wrong:** the taskbar of Xfce tells nothing about its buttons there. `pc` reads it from the picture.
- **A folder with 300 files:** a file manager shows some twenty of them, and most tell `pc` only of those. Choosing one by its name takes, as icons and as a list: 0.9 to 1.5 s for both on X11 (Thunar), 0.4 to 0.5 and 0.5 to 0.6 s on GNOME 42, 2.4 to 3.7 and 2.3 to 3.7 s on GNOME 46, 0.7 to 2.2 and 1.4 to 3.6 s on GNOME 50, 0.6 to 0.8 s for both on KDE, 2.0 to 4.7 and 1.0 to 2.2 s on the Macs, and on Windows 11 0.7 to 0.8 and 0.6 to 0.7 s. Thunar tells of no file at all while it shows icons. There `pc` types the name.
- **Copying with the mouse on macOS 26:** a file dragged with ctrl held was moved now and then instead of copied. The Finder looks at the keys only when it deals with what was dropped, a moment after the mouse was let go. `pc` holds them until then. After that 36 of 36 were right.
- **A window for saving whose button stays off:** about once in a hundred starts Preview on macOS 15 comes up broken. Its window for exporting opens and takes everything that is filled in, but the button that saves stays switched off: 22 of about 2,650 times. Return does nothing then, and a second window of the same Preview is no better, 0 of 9. `pc save` used to say ok. Now it says so, and what helps: end the program and open the file once more. That was right 15 of 15 times.
- **Words that are only painted, on Linux:** the text reader enlarged every picture there until its short side had 736 points, so a line around the pointer (260 x 60 points) took longer than a whole screen. Now it takes 0.09 s instead of 0.85 on a computer with 4 cores that does nothing else, and 0.14 instead of 0.64 on X11 as above. Of the words in 36 such lines 97 of 100 are read, before it were 89.
- **The window for saving on GNOME 47 and later:** since then the desktop itself puts it up for every newer program, and it takes no path in the field for the name. `pc` goes to the folder first, as a person does it with ctrl+l. The older numbers for GNOME were taken without that window.

**A program it has never seen.** As in the [table for Windows](#a-program-it-has-never-seen), by the tool alone: what `pc` knew of the menus was thrown away, and every program showed what it shows somebody who starts it for the first time. Then came a whole job, from the start of the program to the finished file ([test/jobs.py](../test/jobs.py)). The proof is what stands in the file.

| Program | The job | X11 | GNOME | KDE |
|---|---|---|---|---|
| GIMP | a picture made, filled and exported | 5.7 s, 571, 5.9 s | 7.2 s, 583, 12.0 s | 8.1 s, 583, 13.2 s |
| Inkscape | a rectangle drawn with the mouse | 2.8 s, 704, 5.7 s | 4.4 s, 714, 6.7 s | 6.7 s, 714, 14.1 s |
| Audacity | a tone made and saved as WAV | 7.8 s, 244, 10.9 s | 2.7 s, 246, 5.9 s | 4.8 s, 245, 7.0 s |
| Gnumeric | a table with a sum | 1.2 s, 225, 2.5 s | 1.2 s, 227, 2.6 s | 3.0 s, 227, 3.2 s |
| Kate | two lines written and saved | 2.5 s, 265, 1.8 s | 0.7 s, 360, 1.5 s | 2.6 s, 360, 3.8 s |
| Geany | a word replaced in three lines | 1.4 s, 313, 3.7 s | not tried | 4.3 s, 329, 5.0 s |
| DB Browser for SQLite | a line added to a database | 1.1 s, 83, 1.1 s | not tried | not tried |
| Meld | two files made equal | 2.3 s, 34, 2.1 s | not tried | not tried |
| LibreOffice Calc ¹ | a table with a sum and a pie chart, also as PDF | 11.4 s | 7 s, 652, 11.8 s | not tried |
| LibreOffice Impress ¹ | three slides, one with a list | 6.6 s | 5 s, 599, 7.2 s | not tried |

In each field stands when the program was known, how many commands were found, and when the whole job was done. On X11 every program came fresh from the disk this time, as after switching the computer on. On average a program was known after 3.1 s on X11, 3.2 s on GNOME and 4.9 s on KDE, a whole job done after 4.2, 5.7 and 7.7 s, and one step of it took 0.48, 0.62 and 0.77 s.

¹ This job began with the program open already.

The programs are not of the same age everywhere: GIMP is 2.10 on X11 and 3.2 on GNOME and KDE. GNOME's own programs hide their commands behind a button. Settings, Text Editor, Files, Calculator and System Monitor were known after 1.8 to 6.2 s.

### Older versions of GNOME

The same exams on the two Ubuntu versions before, also on Wayland and in containers. Behind each program stands the same as above.

| | GNOME 46 (Ubuntu 24.04) | GNOME 42 (Ubuntu 22.04) |
|---|---|---|
| The exam of basic skills | 65 of 65, in 111 s | 65 of 65, in 57 s |
| Files saved | 19 of 19 in 7 programs, 2.9 s each | 19 of 19 in 7 programs, 2.7 s each |
| GIMP 2.10 | 3.2 s, 572, 3.8 s | 4.5 s, 571, 4.6 s |
| Gnumeric | 1.0 s, 227, 2.4 s | 1.3 s, 225, 2.6 s |
| Kate | 0.9 s, 311, 1.8 s | 1.3 s, 268, 2.2 s |
| Inkscape | 2.9 s, 695, 5.8 s | 2.9 s, 695, 6.8 s |
| Audacity | 2.5 s, 246, 6.8 s | 3.0 s, 244, 8.5 s |

| Program on the Mac | Known after: macOS 26, 15, 15 with Intel | Commands | The job | Job done after |
|---|---|---:|---|---|
| TextEdit | 2.7, 2.6, 3.9 s | 154 to 162 | a word replaced in three lines, saved | 7.1, 6.5, 10.4 s |
| Preview | 4.3, 4.1, 4.4 s | 147, 148 | a picture turned and saved as another kind | 6.5, 6.5, 9.9 s |
| Calculator | 1.8, 1.7, 3.4 s | 69 to 72 | two numbers multiplied, the result copied | 2.6, 2.7, 3.4 s |
| Finder | 2.3, 1.5, 2.2 s | 158 | a folder made, a file dragged into it, another one packed | 8.3, 7.3, 6.2 s |
| System Settings | 7.4, 5.5, 8.3 s | 88 | the dark look, and a Dock that hides itself | 10.8, 7.1, 14.2 s |
| Disk Utility | 2.4, 2.2, 2.9 s | 93 | a disk image made | 8.6, 7.1, 7.5 s |
| Activity Monitor | 1.5, 1.4, 2.3 s | 114, 115 | a process found and ended | 6.9, 5.8, 6.0 s |
| Safari | 7.5, 3.5, 5.0 s |  | a form filled in and sent, on a page nobody has seen | 4.3, 5.7, 9.1 s |

These jobs stand in [test/jobs_mac.py](../test/jobs_mac.py). On average a program was known after 3.7 s on macOS 26, 2.8 s on macOS 15 and 4.0 s with Intel, a job done after 6.9, 6.1 and 8.3 s, and one step of it took 0.83, 0.74 and 1.01 s. These computers do not always work at the same pace: the same disk image on macOS 26 took 5 s in one earlier run and 30 s in another.

A ninth job, a process of the system ended in Activity Monitor that runs as administrator, was done after 10 s on macOS 15, after 8 s with Intel and after 9 s on macOS 26. In an earlier round it had failed on macOS 26: the list of all processes took more time than there was, and so the window never told of its search field. Long lists are read by what can be seen of them now.

Of all other programs that come with a Mac, 32 were opened for the first time on macOS 15 and on macOS 26 and 21 with Intel. All but one were learned, half of them within 4 to 9 s, the slowest after 22 s.

**An agent, its thinking included.** A fresh agent (Claude Code) got one sentence on X11, in a home as on the first day. Later ones got other sentences of the same kind, while `pc` was being improved. The time runs from its start to its answer, and every result was looked at.

| Program | Job | First time | Later runs, in their order |
|---|---|---:|---|
| LibreOffice Writer | a notice with a table, later a sign-up sheet | 221 s | 93, 79, 99 s |
| GIMP | a banner with words, as PNG | 174 s | 114, 98, 49 ¹, 47 s |
| LibreOffice Calc | what was spent in a week, with a chart, also as PDF | 142 s | 104 s |
| Gnumeric | sales of four months with a sum and a chart | 141 s | 88 s |
| LibreOffice Impress | a few slides | 122 s | 58 s |
| Inkscape | a logo, a badge or a road sign, as PNG | 256 s | 159, 106 s |
| Audacity | a tone, later a jingle of three notes | 80 s | 52 s |
| Pinta | a ring and a word drawn into a picture | 102 s | |
| Xournal++ | a PDF form filled in, a word marked, exported | 90 s | |

¹ This agent read a note that was too close to its own job. It was made general before the last run.

So the goal, a program mastered within 30 to 60 seconds, is met by the tool. A whole job by an agent that thinks is still slower than that with most of these programs.

**Games.** On X11 [`pc play`](commands.md) was let loose on 72 games that come with Ubuntu, 45 seconds each. It played 20 of them by itself, 7 to 29 s after the start, and read the board of 10 more. With the other 42 it asked for help, mistook something else for the game, or gave up. "Played" means that it steers with sense, not that it wins.

**Not tried:**

- GNOME and KDE on a real computer, with a graphics card, a second screen or enlarged displays. GNOME 43 to 45 and 47 to 49, and KDE Plasma 6.0 to 6.5.
- KDE Plasma, Cinnamon, MATE and other desktops on X11. Single programs of KDE were.
- Other desktops on Wayland, such as Sway and Hyprland. `pc` cannot use them yet, and says so. On KDE Plasma 5 the session "Plasma (X11)" has to be chosen when signing in.
- macOS 13 and 14, macOS 26 with an Intel processor.
- Several screens, enlarged displays, and languages other than English.

## On GitHub, with every change

[windows.yml](../.github/workflows/windows.yml) has thirteen jobs: ten on Windows Server 2025, two on Windows Server 2022, and one on Windows 11 with an ARM processor. They run for every pull request and for every change that reaches `main`. Each installs `pc` first, from the copy that is tested.

| Job | What it does | Windows |
|---|---|---|
| real-desktop, seven times | Notepad; a program that draws its own buttons; web pages; a website that is learned; popups; the library, on a shelf of its own for tests | Server 2025, Notepad also on Server 2022 |
| basics | the exam of basic skills without Word: 94 checks, on the older one 87 | Server 2025 and 2022 |
| windows-11 | the same 94 checks; documents in tabs, and kinds of files without a program; 17 single skills in the programs that come with it | 11, on ARM |
| skills | the made-up computer and the other tests that open no visible window; single skills in real programs; Character Map learned and used with a stopwatch | Server 2025 |
| admin | programs that run as administrator | Server 2025 |
| over-an-old-one | the installer over the first version, while its files are in use | Server 2025 |

Before a new version goes out, [release.yml](../.github/workflows/release.yml) installs it on a clean Windows with the line from the front page, and uses Notepad with it, from Git Bash and from PowerShell. It also installs it on Ubuntu 24.04 (Intel/AMD and ARM) and on macOS 15 (Apple chip and Intel), and writes a text there. Only then does it become the newest one. After that it checks that a copy which calls itself 0.0.1 updates itself.

## The films

The first five are 960 x 576: the screen, and below it a strip with what is being done, the clock, and how much faster than real time the film runs. Pori's is made of single moments, so its strip names no speed. The games are smaller, and all of them run at real speed. In the older ones a small label in the corner says what is being done, for Tetris and the race with the clock; Counter-Strike has the strip. Where something is left out, the clock jumps. What came of each job stands beside it on the [front page](../README.md#more-films).

**What the agents were told.** Each was a fresh one that had never done the job, and there was no script. The one in Counter-Strike is the exception, see there. Two films show no agent: [learn.gif](learn.gif) the tool alone, and [race.gif](race.gif) the driver that is built into `pc`. Before the first four films what `pc` had learned on this computer was put aside, but not all of it. A few kept lists of steps for Word, Paint and PowerPoint could still be seen, and in two of them the guide still ended with a line about an earlier job. For the market that line came from the take before, with names such as `iea_global_ev` and `more_than_43`. What `pc` brings along stayed as well: its guide and its advice ([pc_tips.py](../pc_tips.py)), which the first agent used for its charts and for playing the show. Besides its request each agent got the rules of the recording: on which part of the screen to work, that the work should be seen, where to save, and which windows to leave alone. The one in DOOM was told the keys of the game and to use the player that is built in, the one in Tetris to improve its program after a bad game, five games at most. All of them were Claude Code with Claude Opus 5.6.

- **The market** ([market.gif](market.gif)): 1,187 seconds from the first call to the last. About 330 went into searching, reading and showing the pages, 540 into the slides, which were made with code in the open PowerPoint, and 68 into playing them with the mouse. It marked 19 passages on nine web pages before it used their numbers. The picture took 228 strokes and 78 fills in 38.9 seconds, 52.4 with everything around them, and is the background of every slide. A second painting of it, beside other work, was not used. The agent was also told to show each page it takes a number from, at the place where the number stands, to paint in Paint, to put the source of every number on the slide, and to build the slides where they can be seen. This was the fourth take: in the first the pointer could not be seen, and the next two were stopped because of mistakes in `pc draw`, which are mended.
- **The doll** ([doll.gif](doll.gif)): 2,399 seconds. The photo was chosen and Blender open after 273, the doll complete for the first time after 986. Everything was built with Python in the open Blender window, through a small bridge that the agent wrote itself. After the first slicing it measured the walls, found tips of hair and frills thinner than 1.2 mm, made them thicker and sliced again. The body for the printer: 62.6 x 62.6 x 120 mm, 748,888 triangles without an open edge, 51 g, nine and a half hours to print. About 0.2 percent of its surface is still thinner than 1.2 mm, and nobody has printed it. Blender and PrusaSlicer had been installed before. The agent got a page in all. It also says what a good doll needs (eyes with lids, hair of single strands, clothes with folds and buttons, a natural pose) and what the printer needs (one closed body, its height, how thick its walls have to be).
- **Pori** ([pori.gif](pori.gif)): 1,990 seconds, about 600 of them rendering. The first shape stood in the window after 27 seconds, the body after 5 minutes, the eyes after 10, the first portrait after 24. The scene has 1,318,037 triangles, of which the body has 798,400; the folds, pores and needles were counted by the agent. It worked in the open window with `pc then in blender`, so most pieces were done while it was writing the next one. Still, the window stood still twelve times for 37 to 97 seconds while it thought and wrote, the longest time right after the first shape. The agent got a page about how Pori should look: the body after a real vase sponge, the colours, the eyes, the arms of coral, the shrimp, the light. It was also told that something has to happen on the screen within its first seconds, and to aim at half an hour at most. By its own report the light patterns are hardly to be seen, the shrimp is more white than clear, and the folds on the forehead are a little too even. An earlier take was stopped after four minutes: Blender stood open, but nothing had been built in it yet. That is why `pc then` exists.
- **Four programs at the same time** ([together.gif](together.gif)): the one call took 15.9 seconds. Word and Excel were filled with code, slowly enough to be seen, and the logo was drawn with the mouse. While it was being drawn, the page was read, and Word and Excel were starting. The sentence on the menu is the agent's own, written beforehand; the call looked whether the article says the same. Before it the agent had read the guide and the code of `pc`, and thought, for 261 seconds. Afterwards it needed two more calls to turn Word's page white. It had also been told which quarter of the screen each window gets, that the logo is small and the page white, that speed counts most, and to think about the whole job first and then do as much as possible in one call. Costs and prices are made up.
- **Learning a program** ([learn.gif](learn.gif)): the tool alone, in real time, with steps that were written beforehand. The terminal below shows what was said to `pc` and the beginning of what it answered. PrusaSlicer 10.1 and 17.8 seconds, excalidraw.com 4.7 and 5.6. Between the first and the second time each job was done once with other content, which the film leaves out. What `pc` had learned of them, the menus and the kept jobs, had been put aside before. The line about ctrl+i in its first answer was not learned in the film: it is a note on PrusaSlicer that `pc` brings along ([pc_tips.py](../pc_tips.py)). The clock stops when a call has ended. The film runs on for a moment, so that the result can be seen.
- **Tetris** ([blocks.gif](blocks.gif)): played by looking and pressing keys, without reading the game's memory. The agent wrote its own player in eight minutes. It lost the first real game at level 29, after 293 lines, and improved the player. In the next game it was stopped at level 77, after 771 lines and 1.3 million points, with the pile never higher than eight rows.
- **DOOM** ([shooter.gif](shooter.gif)): the figure was walking 31 seconds after the agent's first call. In the next six minutes it got as far as the second big door of the first level and died twice. At least five soldiers fell; the game shows no count, and some may have shot each other. The model gave the orders ("to that door", "open it", "shoot"). Walking, aiming and getting out of the way went on by itself, and two of the soldiers were shot while the model was thinking.
- **Counter-Strike: Source** ([counter-strike.gif](counter-strike.gif), 26 December 2026): the map de_dust2, alone against five computer players, on a server on the same computer that nobody else can join. The game was started with `-insecure`, the switch of its maker that keeps it out of servers with cheat protection. Nothing of this is meant for games against people, and the program is not in this repository.
  - *What came of it,* by the game's own log, five minutes each: 6 kills and 8 deaths against hard ones in the match that is filmed, 7:8 and 6:12 in two others (in the last one a second copy of the program, started by mistake, pulled at the same mouse for some seconds); 7:7 and 11:8 against normal ones, the second after two faults had been mended. It never won a round: that takes all five in one life, or the bomb made safe in time, and of the bomb it knows nothing.
  - *How it was made:* not by a fresh agent, but by the one that was building on `pc` at the time, with notes of an earlier one about this game (how far the mouse turns the view, where the game shows health and hits). From the start of the game to the first match it took 25 minutes and four trial runs, and half an hour until the two faults were mended. [YOLOX tiny](https://github.com/Megvii-BaseDetection/YOLOX), a model that knows people in general, looks at the picture 14 times a second on the processor. The game itself says where one stands (`cl_showpos`), its files say where one can walk, and how the gun kicks was measured on a wall.
  - *Without such a program,* when the model had to give every single order itself, it came to 0 kills and 14 deaths in five minutes, against normal ones: no model answers fast enough to aim.
  - *The film* shows four of the six kills of one match; between them the clock jumps. The corner in which the game writes names is blurred for a moment.
- **The race** ([race.gif](race.gif)): no agent plays here. The driver that is built into `pc` was started with one line and drove alone. Before that it had been improved in about ten runs of this same game. In every picture it finds the two edges of the road and a lane that is free. It finds out on the way how late the keys act and how fast it may go, and it overtakes. The lap took 3 minutes 42 seconds. A fresh agent that was asked for a lap an hour earlier, with an earlier state of that driver, had needed 4 minutes 17. The `3.00.0` in the picture is the game's own record, not this lap.

## What the numbers do not show

- **How it is on your computer.** Everything for Windows but the administrator programs was timed on one laptop. GitHub's servers repeat only what needs no Office and no other installed program.
- **How long an agent takes,** except where it says so. The tests know their steps beforehand, an agent has to think of them, and it can go wrong.
- **How it does with jobs of your choice.** These were chosen by the makers of `pc`.
- **Other agents than Claude Code.** [Many others](agents.md) get the same command and guide, but nothing was measured with them. That Codex finds the guide was checked on one computer, without a model.
- **Windows in other languages.** The laptop and the servers were in English.

## What does not work yet

How far Windows 10, ARM, Mac and Linux are stands [on the front page](../README.md#where-it-runs).

- **There is only one mouse.** `pc` works with the real mouse and keyboard, so you and it get in each other's way when both work at the same time. Pages in its own browser are the exception. What the agent has sent ahead with `pc then` stops as soon as you touch mouse or keyboard. On Windows you can take over with a shortcut that stands on the screen, and give the computer back.
- **A locked screen** cannot be controlled, nor the question Windows itself asks before a program gets administrator rights. Neither can a Linux desktop on Wayland, except GNOME and KDE Plasma 6.
- **Games are not mastered.** The players that are built in find their way, but they do not know what a door, a key or an exit is. The model has to tell them.
- **Other agents than Claude Code** get the report and the path of a picture, not the picture itself, unless they use `pc mcp`.
- **`pc admin on`** has never been tried on a computer that somebody uses every day.
- **Files without a signature:** `pc.exe` and some of the tools it brings are not signed, so Windows or a virus scanner may warn about them. Smart App Control may block them. Nobody has tried that.
- **The words by which it knows** what pays, sends or deletes are those of ten languages. A button in another language, or with other words, is not recognised. What else they do not cover stands under [Safety](../README.md#safety).
- **A folder or file called like such a word,** "Post" for example, counts as if it were a button that posts when something is dropped on it.
- **Pictures with Chinese, Japanese or Korean words** are read with Windows' own reader for that language, if it is installed. Whole lines come out well, single buttons with only two characters are sometimes missed.
- **In Firefox** a field called "Month" beside a date field is not found, because a part of the date field is called Month too.
- **Printing** was examined with Paint only.
- **The library** is new and still nearly empty.

## Run it yourself

Tests that open windows use the real mouse and keyboard, so leave both alone meanwhile. They close only what they have opened themselves. They are written for English Windows. For Linux there are `basics.py`, `jobs.py`, `saves.py` and `admin.py`, for a Mac `basics.py` and `jobs_mac.py`: on both the Python to run them with is `~/.pc/py/bin/python`.

```powershell
git clone https://github.com/Neoo-Blue/agent-computer; cd agent-computer
powershell -ExecutionPolicy Bypass -File install.ps1    # installs what lies in this folder
$py = "$HOME\.pc\py\Scripts\python.exe"
& $py test\test_steps.py                 # the made-up computer: opens no window
& $py test\mastery.py "character map"    # one program learned and used; all ten without a name
& $py test\basics.py                     # the exam of basic skills
& $py test\bench.py article invoice      # two of the thirty whole jobs; all of them without a name
```

| Test | What it does | What it needs |
|---|---|---|
| [mastery.py](../test/mastery.py) | a program learned and used, with a stopwatch. What `pc` knew of its menus is thrown away first | the ten programs, some in the version that is named in the file. What is missing counts as wrong, so name the ones you have |
| [bench.py](../test/bench.py) | the thirty whole jobs | Word, Excel, PowerPoint, Paint, PrusaSlicer, VLC, Git, 7-Zip, an internet connection |
| [everyday.py](../test/everyday.py) | the nine everyday things | Windows 11 |
| [basics.py](../test/basics.py) | the exam of basic skills. Names of parts after it run only those | Chrome or Edge, and Word for the last three checks |
| [range.py](../test/range.py) | aiming and clicking | Chrome or Edge |
| [parts.py](../test/parts.py) | 31 single skills, one short job each | the same programs as `bench.py` |
| [together.py](../test/together.py) | the parts of a job one after the other, then all at the same time | Office, Paint, Chrome or Edge |
| [new.py](../test/new.py) | whole jobs in programs of which nothing is known | leaves out what is not installed |
| [test_real.py](../test/test_real.py) | what GitHub runs in real programs: `notepad`, `blind`, `web`, `website`, `popup`, `shelf` | Chrome or Edge. It sets `pc library` to `read`. `shelf` shares steps for Notepad on a shelf for tests, and forgets the address of a library of your own |
| [test_form.py](../test/test_form.py) | a web form with every kind of field, twice | the browser that is named after it, `chrome` if none is |
| [test_steps.py](../test/test_steps.py), [test_rules.py](../test/test_rules.py) and the other `test_*.py` | the parts on their own: what is really pressed, what asks you, what is shared, the web helpers, the players in made-up worlds | nothing, but Chrome or Edge for `test_web.py`. They open no window that you see |
| [test_tabs.py](../test/test_tabs.py) | documents in tabs of the new Notepad, and kinds of files without a program | GitHub. On any other computer it runs only with `--here`: it opens and closes documents in Notepad, where yours may lie |
| [test_admin.py](../test/test_admin.py) | programs that run as administrator | GitHub. On any other computer it stops by itself |

`bench.py`, `everyday.py`, `parts.py`, `together.py` and `new.py` take `--dev` to try the code of this folder without installing it.

**How mistakes are found:** a fresh agent gets one sentence and is asked afterwards what held it back. That is mended in a way that holds for every program, and becomes a check in `test/`. What was learned from it stands in [AGENTS.md](../AGENTS.md).
