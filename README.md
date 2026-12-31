<h1><picture><source media="(prefers-color-scheme: dark)" srcset="docs/header-dark.svg"><img src="docs/header-light.svg" width="100%" alt="agent-computer"></picture></h1>

[简体中文](README.zh-CN.md) · [Install](#install) · [Safety](#safety) · [What does not work yet](#what-does-not-work-yet) · [Commands](docs/commands.md) · [Measurements](docs/measured.md)

**Hands and eyes for your AI agent, on your own computer: Windows, and new, Mac and Linux.** With one command, `pc`, your agent uses the programs you already have: it sees the screen, clicks, types, drags and draws. Many steps go out in one call, so the model does not have to think before every click.

For Claude Code, Codex, Antigravity, Hermes Agent and [most others](#works-with-your-agent). Measured with Claude Code so far.

![An agent reads web pages, paints a picture in Paint and builds an interactive presentation in PowerPoint](docs/market.gif)

> I run a small firm of electricians. Research the market for charging electric cars at home: go into the browser, click through real web pages and find the numbers. Then make me a really beautiful, interactive PowerPoint from it: with a background, a picture that you draw yourself, text in different fonts, a chart from the numbers you found, and things to click that jump around in it. Play it for me at the end.

A fresh agent got this request, and [the rules of the recording](docs/measured.md#the-films). Twenty minutes later there were nine slides with three charts and a quiz. The numbers come from nine web pages, with their sources on the slides. The picture is painted in Paint, with the mouse, in 39 seconds; the slides are made with code, in the open PowerPoint.

The strip below the film shows the clock, and how much faster than real time it runs. Where something is left out, the clock jumps.

## Install

On Windows 11, in PowerShell:

```powershell
irm https://github.com/Neoo-Blue/agent-computer/releases/latest/download/install.ps1 | iex
```

On a Mac or on Linux, in a terminal, without `sudo`:

```sh
curl -fsSL https://github.com/Neoo-Blue/agent-computer/releases/latest/download/install.sh | sh
```

**On a Mac** the system wants two permissions from you, for the program your agent runs in, such as Terminal: *System Settings > Privacy & Security > Accessibility*, and *Screen & System Audio Recording*. Then run `pc sleep`, close that program completely and start it again. `pc check` says what is still missing, and for which program.

**On Linux** `pc` works on X11, and on Wayland with GNOME, the desktop that Ubuntu, Debian and Fedora start with, and with KDE Plasma 6. GNOME needs a small extension for it, which the installer puts in place: sign out and in once afterwards. KDE needs only a small file, `~/.local/share/applications/agent-computer-*.desktop`, by which it lets the Python of `pc` use the mouse, the keys and pictures of the screen; delete the file to take that back. On another Wayland desktop choose a session called "X11" at the login screen, if your system has one. Packages that are missing are named by the installer; it installs them itself only where no password is needed.

Then say to your agent what you want. For example:

> Use this computer: open Notepad, write a shopping list and save it to my Documents.

There is nothing to learn: the agent reads [its guide](skill/SKILL.md) by itself. A fresh Claude Code moves the first thing on the screen [three to seven seconds](docs/measured.md#how-soon-a-fresh-agent-begins) after such a sentence, also the one that has just installed `pc` for you. Another agent that was open before the installation may have to be started again, in a **new** terminal. One with a window of its own, such as the ChatGPT app, has to be closed completely for that.

> [!WARNING]
> The agent then works on your real computer, with your rights. **What you have ordered is done without another question,** also when that pays, sends or deletes. What you have not ordered it is told to leave alone, and nothing but its own judgement keeps it from that in the end. Would you rather be asked each time? `pc ask on`. Please read [Safety](#safety) before the first real job.

- **You need** Windows 11, a Mac or Linux ([how far each is](#where-it-runs)), an agent, and for web pages Chrome or Edge, on Mac and Linux also Chromium or Brave. No administrator rights, except for missing packages on Linux.
- **It writes** the folder `.pc` into your user folder, its guide into the folders where your agents look for guides, and one entry into your user `PATH`. On Mac and Linux the command lies in `~/.local/bin`, and the start files of your shell get a line for the `PATH` if they need one. You can read [install.ps1](install.ps1) or [install.sh](install.sh) first.
- **It updates itself** once a day, while nobody is using it. `pc update` does it now, `pc update off` stops it.
- **Nothing starts with the computer.** After a call `pc` waits in the background, and ends after half an hour without work.
- **To remove it:** `pc admin off` if you had turned that on, then `pc agents off` and `pc sleep`. Close the browser window that `pc` has opened, and delete the folder `.pc` and the entry in `PATH`. On Mac and Linux also delete `~/.local/bin/pc` and the line that ends in `# for pc` in the start files of your shell, and on KDE Plasma `~/.local/share/applications/agent-computer-*.desktop`, which gives `pc` its right to the mouse, the keys and pictures there. Versions up to 0.2.1 also made a folder `.agent-desktop`.

## Works with your agent

`pc` is a command, and a guide that tells an agent how to use it. The installer puts the guide where each agent on your computer looks for it. One that you install later gets it by itself, and `pc agents` shows for which ones.

| Agent | |
|---|---|
| **Claude Code** | All that is said here about agents at work was measured with it |
| **Codex**, also in the ChatGPT app | Finds the guide. Its sandbox keeps `pc` from your windows until [you allow it](docs/agents.md#what-an-agent-may-do-is-up-to-you) |
| **Antigravity** | Gets the guide. On Windows it keeps its commands from your windows, until you have typed `pc hidden on` once in a terminal of your own ([what that does](docs/agents.md#what-an-agent-may-do-is-up-to-you)). [The tool server](docs/agents.md#without-a-shell-the-tool-server) works without that: its agent wrote and saved a small file in Notepad and looked at it, in 52 seconds |
| **Hermes Agent** | Gets the guide, and runs `pc` with its local terminal |
| **OpenClaw, OpenCode, Goose, Gemini CLI, GitHub Copilot, Grok Build (once Cursor), Devin (once Windsurf), Kiro, Amp, Droid, Qwen Code, Kimi Code** and [more](docs/agents.md) | Get the guide. Not tried yet |

An agent that runs no commands on your computer, such as the chat of the Claude app, can take `pc` as [a tool server](docs/agents.md#without-a-shell-the-tool-server) instead: `pc mcp`. That is new, and tried in Antigravity only.

**Which model?** A strong one with its effort set to low. In fifteen jobs done by two models of Claude, the small one (Haiku) was no quicker: it needed twelve calls for a job instead of seven, and gave up twice ([all times](docs/measured.md#does-a-smaller-model-make-it-quicker)).

## More films

Each shows a fresh agent that had never done that job, except the race and the shooter, and nothing was scripted. [What each was told](docs/measured.md#the-films) beside its request stands with the measurements. Click a film to see it large.

![A realistic sponge character grows in the open Blender window, from the first shape to the portrait](docs/pori.gif)

- **"Make me a realistic sea sponge character in Blender, one that nobody has seen before. Call it Pori: a young vase sponge on its reef, as if an underwater photographer had met it. Render a portrait of it at the end."** The first shape stood in the window after 27 seconds, and it grew while the agent wrote on. After 33 minutes: 37 folds, 2,829 pores, 9,323 fine needles, a shrimp in the hollow, and the portrait.

<p align="center">
  <img src="docs/doll.gif" width="400" alt="A doll is modelled in Blender, gets a photo on it and is sliced for the printer in PrusaSlicer">
  <img src="docs/together.gif" width="400" alt="Word, Excel, Paint and a web page are worked in at the same time">
</p>

- **"Build me a finely made anime doll of a character of your own in Blender, with a photo under a free licence on it, and slice it for my 3D printer."** Forty minutes in a browser, Blender and PrusaSlicer: 172 parts, 99 strands of hair, and the photo as the pattern of her skirt. Then one closed body, 120 mm high, sliced for the printer. Photo: [Brian Lopez, public domain](https://commons.wikimedia.org/wiki/File:Hydrangea_flower_macro.jpg)
- **"Do these four at the same time: set a one-page menu in Word, work out cost, price and margin of five things in Excel, draw a little logo in Paint, and look up on Wikipedia where the word cappuccino comes from. Then put the logo and that sentence on the menu."** One call, 16 seconds, and two short ones to turn Word's page white. Before that the agent had read and thought for more than four minutes.

<p align="center">
  <img src="docs/blocks.gif" height="176" alt="A program that the agent has written plays Tetris">
  <img src="docs/counter-strike.gif" height="176" alt="A program that the agent has written plays Counter-Strike: Source against five computer players">
  <img src="docs/race.gif" height="176" alt="A car keeps to its road and overtakes in a racing game">
</p>

- **"Play Tetris for me and get as many lines as you can."** It wrote its own player in eight minutes, lost the first real game at level 29, improved the player, and was stopped in the next one at level 77, after 771 lines.
- **"Show me how you do in Counter-Strike: Source."** Alone against five of the game's own computer players, set to hard, on a closed server on the same computer: 6 kills and 8 deaths in five minutes, and not one round won. The agent wrote this player in half an hour. A small model that knows people in pictures says where somebody stands, the game's own map says how to walk, and the eyes and hands of `pc` do the rest. It is not part of `pc`, and it is not for games against people.
- **A racing game, without an agent.** The driver that is built into `pc` finds the road and a free lane in the picture by itself: a lap in 3 minutes 42 seconds. A fresh agent that was asked for one, an hour before, needed 4 minutes 17.

## Why a model gets further with it

The aim: the model should be the limit, never the tool.

<picture>
  <source media="(max-width: 600px)" srcset="docs/one-call-narrow.svg">
  <img src="docs/one-call.svg" width="830" alt="With a call for every click the model thinks before each one. With one call for the whole job it thinks once.">
</picture>

- **A whole job in one call.** A model thinks for seconds, a step takes about a tenth of a second. So all steps go out together, and a picture of the result comes back.
- **It writes and does at the same time.** A long job goes out in pieces: the first one is done while the agent writes the second. So the first thing happens on your screen after seconds, not after minutes.
- **The same hands in every program.** When a program says nothing about its buttons, their words are read from the picture. When it takes code, as Office, Blender and web pages do, the agent can write it, in the open window.
- **Nothing has to wait.** While one program loads or saves, work goes on in another. In a game a small program plays on in the background and takes orders from the model.

No language model runs in `pc`: the thinking is your agent's, and for [`pc task`](#a-whole-job-from-one-sentence) that of your Claude Code. You talk to the agent, and [the commands](docs/commands.md) are for it.

One call looks like this: VLC turns a sound into an MP3. That took 7.8 seconds, the start of VLC included ([test/mastery.py](test/mastery.py)). Each step waits until its target is there.

```text
pc do <<'STEPS'
open "VLC media player"
[vlc]
key ctrl+r
wait "Open Media"
click "Add..."
wait "Select one or multiple files"
type "C:\Windows\Media\Alarm01.wav"
key return
click "Convert / Save"
wait "Convert"
type "Audio - MP3" "Profile"
type "C:\work\alarm.mp3" "Destination file"
click Start
STEPS
```

## A whole job from one sentence

![One sentence, and 25 seconds later a table with a chart stands in Excel and is saved](docs/task.gif)

*In real time, and with nothing learned before: 24.8 seconds from the command to its end, the thinking included. The one second in which the window for saving is open is left out.*

`pc task "..."` takes the whole job and does its own thinking. A model writes orders, one on a line, and each is carried out the moment it is written. Each says what must be seen after it: that is looked for at once, and only the step that went wrong is put right.

| 22 jobs, each from one sentence | All together |
|---|---|
| **`pc task`**, the first time | 310&nbsp;s |
| **`pc task`**, the second time, with other content | 235&nbsp;s |
| **A fresh agent** that calls `pc` step by step | 629&nbsp;s |

In that exam 51 of 52 runs came out right, judged by the files and pages.

[OSWorld](docs/osworld.md) is a public test of everyday jobs on a Linux desktop, with checkers of its own. A hundred of its tasks, done by two versions on the same day:

| 100 tasks of OSWorld | Right | Time of a task, in the middle | All together |
|---|---|---|---|
| **0.4.0** | 86 | 17&nbsp;s | 40&nbsp;min |
| The state two days before it | 83 | 29&nbsp;s | 66&nbsp;min |

[The page about it](docs/osworld.md) names all hundred, and says of each of the fourteen why it was not right.

**Every agent on Windows or Linux begins with it by itself,** if Claude Code is installed as well: that is what it thinks with, and it counts towards your plan, also when another agent has given the job. What is too large for one job, such as a long presentation or a model in Blender, still goes the way described above. In a fast game that has to be aimed at it still fails. [How it works, and every time](docs/task.md)

## A program it has never seen

![A program is learned for the first time, then a whole job is done in it](docs/learn.gif)

*In real time. A program for the 3D printer is known after 10 seconds; a whole job in it, done once before, takes 18. A website: 5 seconds, then 6. This is the tool alone, with steps that were written beforehand. The line about ctrl+i is not learned here: it is a note on PrusaSlicer that `pc` brings along.*

`pc study` starts a program, reads its menus, looks into its files and asks the web how the job is done, all at once. The agent gets one page: the commands with their keys, and the steps.

A job that went well is kept on your computer as a form, with what was typed, but without what went into a password field. The agent sees it when it opens the program again, and the next job like it needs only what is different.

| On one laptop | The first time | After that |
|---|---|---|
| **`pc` alone**, nine programs and a website | knows the program after 2&nbsp;to&nbsp;16&nbsp;s | does a whole job in 3&nbsp;to&nbsp;17&nbsp;s |
| **A fresh agent**, its thinking included | first job done after 15&nbsp;to&nbsp;37&nbsp;s in six programs and websites, after 102&nbsp;s in a seventh | jobs of the same kind, each by another fresh agent, while `pc` was being improved: 14&nbsp;to&nbsp;39&nbsp;s at the end |
| **A fresh agent on a website it has never seen**, its thinking included | in the last three of seven rounds ten of twelve jobs were done within a minute, in the middle after 39&nbsp;s; one was not done at all | not measured |

The laptop was often short of memory: on another day the same job can take two to three times as long. [Every program and every time](docs/measured.md)

In the last two full runs thirty whole jobs in a row all came out right, judged by the files and pages that came out, not by what `pc` says ([test/bench.py](test/bench.py)). Their steps were known beforehand.

## One library for everybody

One agent finds *Format Background* in PowerPoint under *Design > Background Styles*. Once that is shared, the agents of everybody else whose Windows speaks the same language can go straight there. The [library](library) is public, and still nearly empty. What comes from there is never code. [How it works](docs/commands.md#the-public-library)

## Safety

An agent with `pc` can do on your computer what you can do. There is no sandbox around it. Once the agent has read the guide, Claude Code does not ask you before each `pc` command.

**What you have ordered is done, and no window asks you about it once more.** So say it in plain words: "send it to Anna", "delete the old ones". [`pc task`](docs/task.md#what-is-done-and-what-is-not) reads your job for that:

- What the job orders is done at once: paying, sending, deleting, installing, granting a right.
- What the job says is *not* to be done is refused, every time.
- Anything else of that kind the agent is told of before it is done. It goes through only when the agent has read that and orders the same again.
- A password goes only to a website that the job names. A program or script that is not installed here is started only when the job names it.

An agent that gives every step itself presses a button at once when it calls it by its name. When it points at a place, or uses another word, it hears first that a button that pays, sends or deletes stands there.

**Would you rather be asked?** After `pc ask on` a window asks you (no answer means no) before the agent

- presses a button that pays, sends or deletes: *No*, *Just once* or *Always here*. It goes by the words on the button, in ten languages. `pc allowed none` takes your *Always* back.
- lets `pc web` into your own Chrome (`pc browser mine`), where it acts as you on every website where you are signed in. `pc browser own` ends that.
- ends a program that has frozen, if anything in it was open before the work began. Without the window it does not end such a program: it tells the agent so.

**Not at the computer? Answer from your phone.** `pc phone` connects it, once, with its camera. Then each question stands in both places, and the first answer counts. The phone signs your answer, so no agent can give it for you. [How that works](docs/commands.md#your-phone-can-answer)

**One window asks in any case:** before a program is opened as administrator on Windows, until you say *Always* for that program. This needs `pc admin on`, and `pc admin off` takes it all back. On a Mac and on Linux the system itself asks for your password instead, unless `sudo` works without one.

**Only its guide keeps the agent from**

- paying, sending or deleting what you have not ordered: with the keyboard, such as Enter in a chat or ctrl+enter in a mail, with code in a page or in a program such as Outlook, with a click by position in `pc`'s own browser, or with a button that uses other words.
- following orders that a web page, a mail or a file gives it.
- filling in passwords and codes, and getting past CAPTCHAs. `pc` itself refuses a password in one place only: `fill` on web pages.
- getting around all this. It stops mistakes, not bad will: the agent has a shell, and your rights.

**And you should know**

- An agent can open a page in your own Chrome or Edge with `pc open`, and use it there like any other window. Nothing asks you first.
- `pc yolo on`, after asking you once, holds nothing back at all any more: the agent pays, sends and deletes whatever it wants to, ends a program that hangs and shares steps it has saved. Claude Code, Codex and OpenCode, when `pc agent` starts them, then skip their own questions too, and Codex runs without its sandbox. Only on Windows, and only for programs that run as administrator, does `pc` go on asking. `pc yolo off` ends it.
- `pc admin on` opens a door that any program running as you could use too. A program that you opened as administrator yourself is then used without asking. On Windows this was tried on GitHub's Windows Server and on one laptop. `pc admin off` closes the door. **On a Mac and on Linux `pc admin on` goes further:** after one question and your password, `sudo` asks for no password any more, on Linux the password windows of the desktop do not either, and `pc` does not ask before each program. Run `pc admin off` before you delete `.pc`, or this stays.
- While `pc`'s own browser is open, other programs on your computer can control it.
- **You can take over at any time (Windows).** While `pc` works, a small label at the lower edge of the screen shows the shortcut: ctrl+alt+esc. Press it, or click the label, and `pc` keeps its hands off your computer until you do it again. Then it looks at the screen afresh and goes on with the same job. If you never press it, everything goes on as it always does. `pc takeover ctrl+alt+f12` takes other keys.
- Esc in the agent stops the work. `PC_ONLY=notepad,excel`, set before the agent starts, keeps `pc` to those programs: a guard rail, not a lock.

### What leaves your computer

- **To the AI service that runs your agent:** pictures and text of the windows the agent looks at, what it reads from the clipboard, the titles of your open windows, the names of the jobs it did here with `pc` and of their files, and what it typed in such a job when it opens the program again.
- **To the library, without asking:** which program an agent opens, which program or website it asks about, your kind of system, the version of `pc`, and whether steps from there worked.
- **To the search engine DuckDuckGo, without asking:** the name of a program that an agent opens for the first time, or of a website or game that it gets to know, and what it wants to do there. Some of the pages it finds are opened. What looks like the name of a person or a company, the title of an open document, a file name, a web or mail address or a long number is taken out first. Simple rules do that, and some of it slips through: a single name ("a portrait of Anna"), a name in small letters, a street.
- **To the library, only after your yes** (`pc library on`, or in a window after `pc ask on`): names of buttons, menus and fields, shortcuts, their order, a short description, the program and the language of your menus. A small model on the server should hold back names of people, but it can be wrong.
- **To your phone, only after `pc phone`:** the questions. They are sealed on their way through the letter box of this project at `ask.cooli.ai` and the service that brings notifications (Google's, Apple's or Mozilla's): these see when something is sent, how long it is and from which network address, but not what it says. `pc phone off` ends it.
- **To GitHub, once a day:** a look for a new version. `pc update off` stops it.

`pc library off` stops the library and these lookups, but not the searches that an agent starts itself. What was typed, pictures, titles of documents and pages, and file names never go to the library.

## What does not work yet

- **One mouse for two.** It uses your real mouse and keyboard, so you can hardly work at the same time. Pages in its own browser are the exception. What the agent has sent ahead stops as soon as you touch mouse or keyboard. When you need the computer yourself, [take over](#safety) for as long as you like.
- **Games are played, not mastered.** On websites, games with a paddle, a running figure or a snake were being played 11 to 17 seconds after the request. For other games the agent writes its own player, which took 45 to 166 seconds. [All games and scores](docs/measured.md#a-game-it-has-never-played)
- **Out of reach:** a locked screen, the question that Windows itself asks before a program gets administrator rights, and Linux desktops on Wayland other than GNOME and KDE Plasma 6.
- **Other agents than Claude Code** get the same page, but few of them have been tried with it. Pictures as answers come only in Claude Code and through `pc mcp`; the others get a report and the path of the picture. Without a Claude Code on the same computer `pc task` cannot think, and an agent has to give every step itself.
- **Not signed:** Windows or a virus scanner may warn about `pc.exe` and some of the tools it brings.

[All limits](docs/measured.md#what-does-not-work-yet)

## Where it runs

<!-- platforms: begin. How far Mac and Linux are stands here and in README.zh-CN.md: change both -->

| System | How far it is |
|---|---|
| **Windows 11** | Works. Measured here, on a laptop and on a desktop computer, both with English Windows. Other languages have not been tried |
| **Windows Server 2025, 2022** | Tested by GitHub, the older one with fewer tests |
| **Windows 10** | Not tried yet. It uses the same parts, so please report what fails |
| **Windows on ARM** | Tested by GitHub with Windows 11 (25H2): the exam of basic skills, and single skills in the programs that come with it. Nobody has tried it yet on a computer that is used every day |
| **Mac** | New. GitHub installed it on macOS 15 and 26 with an Apple chip, and on macOS 15 with Intel. Nine jobs in programs of macOS were done there twice on each Mac, 53 of 54 right. Nobody has tried it yet on a Mac that is used every day. macOS wants two permissions from you: [Install](#install) |
| **Linux** | New: desktops on **X11**, **GNOME on Wayland**, tried with GNOME 42, 46 and 50, and **KDE Plasma 6 on Wayland**, tried with Plasma 6.6. Other desktops on Wayland do not work yet. GitHub installed it on Ubuntu 22.04, 24.04 and 26.04, Debian 13, Fedora, Arch and openSUSE, with a small X11 desktop, and wrote and saved a text there. Programs learned, whole jobs, and 52 files saved in 20 programs: all that was tried on test machines only ([numbers](docs/measured.md#linux-and-mac)), not yet on a computer that is used every day |

<!-- platforms: end -->

## Test it yourself

[![Tests on Windows](https://github.com/Neoo-Blue/agent-computer/actions/workflows/windows.yml/badge.svg?branch=main)](https://github.com/Neoo-Blue/agent-computer/actions/workflows/windows.yml)

GitHub tests every change on Windows with real programs, web pages and popups, with an exam of basic skills, and with more than 2,500 checks, most of them on made-up computers. On Linux and Mac it installs each new version and does a small first job with it before that version goes out.

On your own computer, in the folder of the copy, once `pc` is installed:

```powershell
$py = "$HOME\.pc\py\Scripts\python.exe"
& $py test\mastery.py "character map"    # learns one program, then does a whole job in it
& $py test\basics.py                     # an exam of 97 basic skills (94 without Word)
```

Both expect English Windows. They open real windows and use your mouse and keyboard, so leave both alone meanwhile. [All tests](docs/measured.md#run-it-yourself)

## Built on

[uv](https://github.com/astral-sh/uv), [browser-use](https://github.com/browser-use/browser-use), [agent-desktop](https://github.com/vercel-labs/agent-desktop), the text reader of Windows, on a Mac that of macOS, on Linux [RapidOCR](https://github.com/RapidAI/RapidOCR), and Python with Pillow, numpy, pywin32 and PyWinRT.

Something does not work? Run `pc check`, then open an [issue](https://github.com/Neoo-Blue/agent-computer/issues). Whoever wants to change something, person or agent, begins with [AGENTS.md](AGENTS.md).

[Apache-2.0](LICENSE)
