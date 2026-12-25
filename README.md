# agent-computer

**Hands and eyes for an AI model, on your own computer.** Claude Code, Codex, OpenCode and others get one command, `pc`, and with it every program you have: they see what is on the screen, click, drag, type and draw, learn a program they have never seen in a few seconds, play in real time, and work in several windows at once. It is built so that the model is the limit, never the tool.

No virtual machine, no setup: one line to install, one page of guide that the agent reads by itself.

中文说明在[下面](#中文)。

![An agent researches a market and builds a presentation](docs/market.gif)

**"I run a small firm of electricians. Research the market for charging electric cars at home. Then make me a really beautiful, interactive PowerPoint from it: with a background, a picture that you draw yourself, a chart from the numbers you found, and things to click that jump around in it."**

Twenty minutes later it was there: numbers from eight web pages, every one with its source on the slide; a picture painted in Paint with the mouse, in 78 colours, in one minute; twelve slides with charts, a quiz, a light switch and a string of lights as navigation; and the agent plays it by clicking through. (Paint is shown six times as fast and PowerPoint eight times; the clock shows the real time.)

## One sentence each

Every recording here is a fresh agent that got one sentence and had never done that job before. Nothing was prepared, nothing scripted. The pictures run at real speed; the time the model spends thinking between two calls is cut out of them and stands beside them.

| | |
|---|---|
| ![Playing a falling-blocks game](docs/blocks.gif) | **"Play Tetris for me and get as many lines as you can."** By looking and pressing keys, without reading the game's memory. It looked at the page, wrote its own player in eight minutes, lost the first real game at level 29 after 293 lines, mended its program, and was stopped in the next one at level 77 after 771 lines and 1.3 million points, with the pile never higher than eight rows. |
| ![Playing a first-person shooter](docs/shooter.gif) | **"Play DOOM for me."** 31 seconds after its first call the figure was walking. In the next six minutes it went through the first level as far as the second big door, brought down at least five soldiers and died twice. The model gives the orders ("to that door", "open it"); walking, aiming, shooting and getting out of the way goes on by itself while it thinks. |
| ![Driving a race](docs/race.gif) | **"Drive a lap of this racing game."** Nobody tells `pc` what a road looks like. In every picture it finds the two edges of the road and a lane that is free, it finds out on the way how late the keys act and how fast it may go, and it overtakes. One lap with no help at all: 3 minutes 42 seconds. An agent starts this with one line: `steer("Racer", road(), gas="up")`. |
| ![From Blender to the 3D printer](docs/doll.gif) | **"Build a finely made anime doll of a character of your own, with a photo under a free licence on it, and slice it for the 3D printer."** Blender was not even installed. A fresh agent fetched it from blender.org, found cherry blossoms on Wikimedia Commons ([photo: Simon Launay, CC0](https://commons.wikimedia.org/wiki/File:Cherry_Blossom_%28Unsplash%29.jpg)), modelled the doll in the open window in Blender's own language, looked at it from all sides, mended what it did not like and rendered it. Then it made one watertight body of it, 120 mm high, and sliced that in PrusaSlicer: 998 layers, twelve hours to print. 75 minutes in all, and nobody helped. (The film runs faster; how much stands in its corner.) |
| ![Four programs at the same time](docs/together.gif) | **Four programs at the same time.** A menu is set in Word, prices are calculated in Excel, a logo is drawn in Paint and a web page is read, all in one call: 23 seconds. Each part has a pointer in its own colour. (This one was written down beforehand, to show the parts side by side.) |

## Why a model gets further with it

- **One call acts and sees.** A model needs seconds to think and `pc` needs a tenth of a second for a step. So a whole job goes into one call, and its answer is a picture of what came of it, with the report below. In an earlier version half of all calls were only there to look.
- **It learns a program in seconds, along several lines at once, and only once.** `pc study inkscape "join two shapes"` starts it, goes through all its tabs and menus and notes where everything is and which keys do it; it looks into the files of the program for windows and shortcuts that are shown nowhere; and meanwhile it reads on the web how the job is done. PowerPoint: 234 commands, 210 of them with their keys, 347 more shortcuts and the right pages of its help, in seven seconds. After that `click "Page Number"` goes there by itself, wherever it is hidden. The same for a website. And a job that went well once is a form with blanks from then on ([more below](#a-program-it-has-never-seen)). `pc tour` photographs all pages of a settings window first and thinks afterwards: thirteen pages of Word's options in eleven seconds, on one sheet.
- **The same hands in every program.** Drag and drop, also from one program into another; a frame round several things; resting on something to read what it explains; marking words; scrolling to every side; dates, sliders, lists; the clipboard, windows, taskbar and tray. None of these is written for one program only, and an [exam](test/basics.py) checks each of them by what truly happened.
- **Real time.** Nothing waits while a model thinks. So players are built in that go on by themselves and take orders from the model: one for games seen from the eyes (it finds its way, shoots at what moves, reads its health, tries doors), one for games seen from above (the quickest safe way to what is good, round what is bad), one that keeps something in the middle with two keys (a car on its road). `pc play` gets to know a game that nobody has explained, in a quarter of a minute: which figure is yours, what moves, where the numbers are, what every key does. And whatever they cannot do the model writes itself, as a small program that plays on in the background and is made better while it runs.
- **Programs in their own words.** Office, Blender, databases, web pages: where a program takes code, the model can speak to it directly, in the open window, and finish with the mouse what has no code.
- **Several programs at once.** While one of them starts, loads or saves, another one is worked in.
- **Research in seconds.** `search()` looks something up, `read_all()` reads a dozen pages at the same time and brings back only what stands around the words that count.
- **Drawing.** An SVG with any number of colours becomes a picture in Paint, stroke by stroke, with the mouse.
- **No program is special.** How long to wait, whether a click was taken, where a question came up: all that is measured in the window itself. A program that nobody has used with it before is worked in as fast as Word, also when it draws everything itself and tells the name of not a single button: then the words are read from the picture, the small ones too, and a field is found by the words beside it.
- **One library for everybody.** What one agent has worked out about a program or a website, all others know from then on.

## A program it has never seen

An agent that meets a program for the first time says one thing: `pc study "Git GUI" "make a repository of a folder"`. The program is started, every menu, tab and dialog of it is read, its files are looked into for windows and shortcuts that it does not show, and the web is asked at the same time how it is done. A few seconds later the answer is one page: everything the program can do with the keys for it, what fits the job, what its windows will ask for, and the steps as somebody has written them down. Then the whole job goes into one call.

The second time there is nothing to learn. The same line brings back the job that was done as a form with blanks: `folder = ..`, `initial_commit_message = ..`. The agent sends back only what is different (passwords are never kept), and everything runs from the start of the program to the finished file.

![Git GUI is learned in seconds, then three programs do whole jobs the second time](docs/learn.gif)

*In real time, nothing cut out: Git GUI for the first time, then whole jobs the second time, from the start of the program to the finished file.*

With a stop watch, on one computer ([test/mastery.py](test/mastery.py) does it again on yours):

| | the first time: started, and everything it can do is known | the second time: from the start of the program to the finished job |
|---|---|---|
| 7-Zip (Windows itself) | 6.9 s, 72 commands | a folder packed with a password: 3.4 s |
| IDLE (draws its menus itself) | 4.3 s, 53 commands | a program written, saved and run: 6.6 s |
| PowerShell ISE (WPF) | 6.2 s, 92 commands | a script written, saved and run: 6.7 s |
| Character Map (one dialog) | 2.4 s, 16 commands | a sign looked up and copied: 2.5 s |
| Access (Office, with a first page before the real one) | 17.7 s, 159 commands | a database with a table: 10.7 s |
| PrusaSlicer (wxWidgets) | 7.7 s, 89 commands | a model loaded, sliced and saved for the printer: 12.0 s |
| VLC (Qt) | 3.3 s, 75 commands | a sound turned into an MP3: 8.5 s |
| Git GUI (Tk: nothing in it has a name) | 2.9 s, 9 commands | a repository made, three files committed: 9.9 s |
| Event Viewer (runs in another program, a list of tens of thousands) | 5.2 s, 27 commands | a log filtered and saved: 19.1 s |
| Excalidraw (a drawing program on the web) | 2.3 s, 67 commands | two shapes and an arrow drawn: 3.3 s |

None of them has steps of its own in the code; three (Access, VLC, PrusaSlicer) come with a line or two of advice for the agent. They are here because they are so different: Git GUI does not tell the name of a single button, the Event Viewer runs inside another program and shows a list of thirty thousand lines, IDLE draws its menus itself.

**How long does it take with a real agent, thinking included?** A fresh one, who knew nothing, got three jobs in three programs that nobody had ever used here: put a folder under version control in Git GUI, save the errors of the last day from the Event Viewer, turn a sound into an MP3 with VLC. All three came out right, in 222 seconds. Then another fresh agent got jobs of the same kind with other content: 116 seconds. The MP3 was there 17 seconds after its first call for it, the errors after 23.

## Install on Windows

In PowerShell:

```powershell
irm https://github.com/Neoo-Blue/agent-computer/releases/latest/download/install.ps1 | iex
```

Then open a **new** terminal, start `claude`, and say what you want, for example:

> Use this computer: open Notepad, write a shopping list and save it to my Documents.

It keeps itself up to date: once a day, in the background when nobody is using it, it looks for a new release here and installs it. `pc update` does it now, `pc update off` stops it.

Everything goes into `%USERPROFILE%\.pc`, plus the guide in `.claude\skills\pc` and `.agents\skills\pc`, and one entry in your user PATH. Delete those to remove it. No administrator rights are needed. `pc check` tells you whether everything works.

You need Windows 10 or 11 and, for web pages, Chrome or Edge.

## What it does

| | |
|---|---|
| `pc do` | a whole job in one go: open, click, type, key, wait, one step per line, several programs at the same time. A step takes about a tenth of a second |
| `pc look word` | the answer is a picture of the window. As the last line of `pc do` it shows what came of the job, with the report below |
| `pc open word` | starts a program and lists its buttons and fields |
| `pc see notepad` | what a program shows, in words: controls, tables with all their columns, and words that are only drawn |
| `pc study gimp "cut out a person"` | a program or website that is new: starts it, goes through its menus, looks into its files and reads on the web how that is done, all at the same time |
| `pc again gimp 1` | a job that was done before, with other content: only what is different has to be said |
| `pc play APP "win a race"` | a game that is new: which figure is yours, what moves, where the numbers are, what each key does, and the line with which it plays by itself |
| `pc tour settings` | all pages of a window, one after the other as fast as they come, on one picture |
| `pc keys word align` | its shortcuts, and where a command is to be found |
| `pc click notepad "Save"` | presses a control by its name, or a word on the picture if the program draws its own buttons; also double, right, middle, with ctrl or shift held |
| `pc drag explorer photo.jpg to word` | drag and drop by names or points, inside a program or into another one |
| `pc hover`, `pc mark`, `pc scroll` | reads what comes up under the pointer, marks words in a text, scrolls and zooms |
| `pc type notepad "hello"` | types where the cursor is; with a field's name it fills that field, or picks from that drop-down list |
| `pc table excel "Month\|Sales" "May\|120"` | a whole table at once |
| `pc place`, `pc clip`, `pc volume`, `pc key windows win+e` | windows side by side, large or away; the clipboard; the loudspeaker; keys for Windows itself |
| `pc draw paint` | draws an SVG with the mouse, in seconds |
| `pc py` | a small Python program with the same words, for what goes on by itself (games, videos, machines), and for programs that take orders in their own words (Office) |
| `pc web` | web pages: in a browser of its own, or, after `pc browser mine`, in your Chrome with everything you are signed in to |
| `pc know word` | what others have found out about a program: where things are, what works, what does not |
| `pc save` / `pc run` | keeps steps with blanks for what was typed, and repeats them later |
| `pc restart` | ends a program that is stuck and starts it again; steps do that by themselves |
| `pc admin on` | also use programs that run as administrator. Windows asks you once |
| `pc library` | whether what is learned is shared: on, ask, read (only take) or off |
| `pc popups` | lists the popups it dealt with |
| `pc update` | gets the newest version |

Run `pc` alone for the full list.

**Commands, keyboard and mouse work together.** For each step the agent takes what is fastest and sure: a command to look something up or check a file, keys for shortcuts and typing, a click for a dialog, words read from the picture when a program shows no buttons. All of it can go into one call. On Windows it uses the real mouse and keyboard, as a person would, and looks first whether the right window is in front; it waits for a pause in your own typing.

**Fast.** On Windows `pc` stays awake in the background, so nothing has to be loaded: a call takes a tenth of a second, finding a button 20 to 40 thousandths. It asks Windows itself what is on the screen, and reads pictures only where a program tells nothing: a full screen in about a tenth of a second, and afterwards only what has changed. It needs about 100 MB of memory and goes to sleep after half an hour without work.

**Stuck programs.** When a program does not answer, `pc` waits a moment, closes it with alt+f4 or ends it, starts it again and does the steps once more, unless something was sent or deleted already. A program that is only busy is left to finish. If anything in it was open before the work began, you are asked first, because what is not saved is lost.

**It stops when you stop.** Press Esc in your agent, or close it, and the work ends at once; nothing goes on in the background.

**Popups.** Nagging windows that appear during the work (updates, tips, ratings) are answered with "later" or "not now". On web pages, cookie banners and offers are refused or closed. It never agrees to anything, and never presses "close" or "cancel" on a program's window. Meeting reminders and windows about saving, deleting, paying or permission are left alone, and so are all windows that were open before the work began. `pc popups off` turns it off.

## One library for everybody

Somebody's agent finds out that "Format Background" in PowerPoint is found under Design > Background Styles. From then on the agents of everybody else go straight there.

1. **It learns by itself.** Nobody has to think of it, neither you nor the agent. Every click by name tells where something is found, and a run of steps that went well can be repeated. On your own computer that is known at once.
2. **It gives by itself.** When there is something to share for the first time, `pc` shows you what would go out and asks once: *No*, or *Yes, always*. After that it goes on in the background, without a word. `pc library off` turns the library off, `pc library read` only takes.
3. **It looks first.** When an agent works in a program, `pc` asks the [public library](library) what is known about it. `pc know photoshop` or `pc know facebook.com` shows it.

**What is sent:** the names of buttons, menus and fields that were pressed, their order, a short name and description, and the language of your menus. Typed text is never sent, only a blank such as `{path}`. Neither are pictures, notes, what stands in the title of an open window, what lies below a menu of recent files, people or bookmarks, or anything that looks like an address, a longer number or a file name.

**What is checked:** a small AI model on the server reads the words before anyone else can. Names of people, customers or projects ("Message Maria") are held back, unless a second person on another network sends the very same steps. Your network address is not kept, only a scrambled form of it, to tell people apart. The model can be wrong, so look at the question window before you say yes.

**What strangers can do to you:** steps from the library are never code. They can only press, type your own values, use keys and wait, inside the one program they are for. On the way to a place only tabs and menus are opened, never a button that does something by itself. Fixed text and keys that delete, send or leave the program are refused, on the server and again on your computer; descriptions that give orders to the agent are refused on the server. Buttons that pay, send or delete still ask you. Steps that fail for people disappear.

Everything in it is public: the folder [library/know](library/know) here is a copy, renewed every day. To have something removed, open an issue.

## Safety

- Before pressing a button that pays, sends or deletes in a program, a window asks you: No, Just once, or Always here. It goes by the words on the button, in English, Chinese, Japanese, Korean, Russian, German, French, Spanish, Portuguese and Italian. On web pages it covers what is pressed by its words (`click("Buy now")`). **It does not cover keyboard shortcuts such as ctrl+enter, nor scripts that an agent runs in a page.** There only the guide tells the agent to ask you first.
- `pc yolo on` turns those questions off, after asking you once. An agent can then do anything you can do. Use it on a computer where that is acceptable.
- `pc browser mine` lets agents use your own Chrome, as you, on every website where you are signed in. You are asked once; `pc browser own` takes it back.
- `pc admin on` sets up a second `pc` with administrator rights, started by a Windows task, after you said yes to Windows' own question. From then on agents can use programs that run as administrator without that question, and `pc` asks you itself, once for each program it opens that way. Any program that runs as you could use that door too, so only turn it on where you need it. `pc admin off` removes it.
- These questions protect against mistakes, not against an agent that wants to get around them: it has a shell and runs with your rights.
- Passwords, codes and CAPTCHAs are left to you. It does not try to get past checks that ask whether you are a person.
- `PC_ONLY=notepad,excel`, set before the agent starts, keeps `pc` to those programs. It is a guard rail against mistakes, not a lock: an agent with a shell can still do other things there.
- What an agent reads on the screen goes to the AI service that runs the agent.

## How far it is tested

**On Windows 11**, version 0.3.0 did thirty whole jobs in a row, each from the empty screen to the finished file, and all thirty came out right: 402 seconds in all, thirteen on average (297 on a day when Windows had less to do beside it). An article written, laid out and saved as Word and PDF took 37 seconds, a table with formulas and a chart 13, a letter for two customers 26, four slides 15, a drawing five to eight, a YouTube video found, played and skipped forward 25, and a program that freezes in the middle of its work, was ended, started again and finished, 14 with everything around it. That was one computer (a laptop with an Intel i7, English Windows), on which a lot else was running, and steps that were known beforehand: the time an agent needs to think comes on top. The jobs are in [test/bench.py](test/bench.py), so you can run them yourself.

**Fresh agents** did the jobs in the pictures above. Each one got its sentence, the rules of the test (which windows to leave alone, where to keep its files) and nothing else, and was asked afterwards what had held it back. That is how most of this version came about: a look at the screen takes half a thousandth of a second instead of seventeen because the one that played Tetris complained about it.

**What belongs to no program** is asked for by [test/everyday.py](test/everyday.py): printing to a PDF, a folder made, filled and packed by its menus, a file made read only, a piece cut out of the screen, the Run window, the Start menu, a symbol, a terminal, a second desktop. Nine of nine, 49 seconds in all.

**The basic skills** have an exam of their own, [test/basics.py](test/basics.py): 55 things everybody does at a computer, from a slider to a file dragged onto a web page, in a window made for it, in the File Explorer, in Word and on a page. **Aiming** has a [shooting range](test/range.py): twelve things that stand, walk or run were all hit, in four, six and seven seconds, and twenty circles clicked in two.

**Reviewed three times** by several agents reading the code; the last time six of them brought 84 findings, each with a case that shows it. All were gone through, what was right was mended, and what can be learned from them is in the rules of [AGENTS.md](AGENTS.md) and in the tests.

Every change is tested on Windows Server 2022 and 2025 with real programs: Notepad, a program that draws its own buttons, web pages and popups, and on a made-up computer with more than two hundred and fifty checks of what is really pressed, typed and closed. The tests check the files that were written, not the messages.

- **Windows 10:** not tested yet. It uses the same parts, so please report what fails. The tools are not signed, so Windows or a virus scanner may warn about them, and Smart App Control may block them.
- **Windows on ARM:** the installer supports it, not tested.
- **Mac:** works with LibreOffice and Calculator, the slower way of the versions before and without `close`, `scroll`, `table`, `draw`, `restart` and the pictures as answers. No installer yet. See [AGENTS.md](AGENTS.md).
- **Linux:** the same, and some programs crash when a button is pressed by name. No installer yet.
- **`pc admin on`** has not been tried on a real computer yet.
- **Pictures as answers** come in Claude Code. Other agents get the words and the path of the picture.
- **Pictures with Chinese, Japanese or Korean words** are read with Windows' own reader for that language, if it is installed. Whole lines come out well, single buttons of two signs are sometimes missed.
- **The library** is new and nearly empty. In a test, the check for personal words let none of 25 names and projects through, and held back at most 1 of 60 ordinary button names.
- A locked Windows screen cannot be controlled, nor the question Windows itself asks before a program gets administrator rights.

## Built on

[agent-desktop](https://github.com/vercel-labs/agent-desktop) for controls, [browser-use](https://github.com/browser-use/browser-use) for web pages, [uv](https://github.com/astral-sh/uv) for the installation, and the text reader built into Windows and macOS.

Apache-2.0.

## 中文

**给 AI 模型装上眼睛和手，直接用你自己的电脑。** Claude Code、Codex、OpenCode 只多了一个命令 `pc`，就能使用你装的每一个程序：看屏幕、点击、打字、画画、同时操作好几个窗口，还能自己写程序实时玩游戏。目标只有一个：限制能力的只能是模型，绝不能是工具。不需要虚拟机。

上面的动图都是真实录像：每次都是一个全新的 agent，只给它一句话，事先什么都没准备。其中一个从零开始：电脑上连 Blender 都没有，它自己去官网下载、找一张可自由使用的照片、建模出一个原创动漫娃娃（97 缕头发），再放进 PrusaSlicer 切成 998 层，全程 75 分钟没人帮忙。

在 PowerShell 里运行：

```powershell
irm https://github.com/Neoo-Blue/agent-computer/releases/latest/download/install.ps1 | iex
```

然后**新开**一个终端，启动 `claude`，直接说要做什么，比如：

> 用这台电脑：打开记事本，写一个购物清单，存到我的文档里。

**为什么模型能走得更远：**

- **一次调用，做完并看到结果。** 模型思考一次要几秒，`pc` 一步只要十分之一秒左右。所以整件事一口气做完，返回的就是一张结果画面，步骤报告写在下面。
- **几秒学会一个新程序，两条线并行。** `pc study 程序 "想做什么"`：一边把打开的窗口里所有标签页和菜单走一遍，记下每个功能在哪、快捷键是什么；一边在后台上网查快捷键和做法。PowerPoint 实测 7 秒：234 个命令，其中 210 个带快捷键，外加网上的 347 条快捷键和官方教程里对应的几段。网站也一样。`pc tour` 把一个设置窗口的所有页面先全部拍下来再看：Word 选项 13 页，11 秒，拼成一张图。
- **第二次打开就直接干活。** 做过一次的事会自动存成一张带空格的“表单”：下次只要说不同的内容，`pc again 程序` 一次调用从启动程序做到存好文件，几秒到十几秒。没有一个程序是写死在代码里的：Git GUI 一个按钮名字都不告诉你，事件查看器有三万行的列表，照样能学会（[计时表](#a-program-it-has-never-seen)，用 [test/mastery.py](test/mastery.py) 可以在你电脑上重测）。
- **一套动作，所有程序通用。** 拖放（包括拖到另一个程序）、框选、悬停看说明、按文字选中、各方向滚动、日期、滑块、列表、剪贴板、窗口、任务栏和托盘。没有一样是只为某个程序写的，[考试](test/basics.py)逐项核对真实结果。
- **真正的实时。** 模型思考的时候世界不会等它。所以工具里自带会自己玩的“玩家”，在后台一直玩，模型随时下命令：第一人称游戏（自己认路、开门、瞄准移动的目标、看血量和弹药），俯视游戏和迷宫（走最快又安全的路去吃好的、躲开坏的），赛车一类（自己看出路往哪拐，把车保持在路中间）。鼠标灵敏度、延迟、视野角度全由它自己现场量出来。`pc play 游戏` 用十几秒认识一个没人讲解过的游戏：哪个是你、什么在动、血量在哪、每个键有什么用。自带的做不到的，模型自己写个小程序，边跑边改。
- **直接跟程序对话。** Office、Blender、数据库、网页能接受代码的，就在打开的窗口里直接下指令；没有代码的地方用鼠标补完。
- **几个程序同时干活。** 一个在启动、加载、保存的时候，另一个继续做。
- **几秒查完资料。** 同时读十几个网页，只带回有用的那几段。
- **没有哪个程序是特例。** 等多久、点没点中、哪里弹出了问题，都在窗口里现场量出来，所以没见过的程序也一样快。

**公开知识库，全自动：** 一个 agent 找到了某个功能藏在哪里，所有人的 agent 从此直接去。学习不需要任何人操心；第一次有东西可以分享时，会给你看具体内容并问一次，选“是，以后都分享”之后就在后台自动进行。只分享按钮、菜单的名字和顺序，你输入的内容、窗口标题、文件名、人名都不会上传。`pc library off` 可以关掉。

它每天自动检查更新，也可以用 `pc update` 立即更新。

按付款、发送、删除的按钮之前会先弹窗问你。快捷键和网页里的脚本不在内，那里只靠说明书要求 agent 先问。`pc yolo on` 可以关掉所有询问。密码、验证码由你自己来。
