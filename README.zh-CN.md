<h1><picture><source media="(prefers-color-scheme: dark)" srcset="docs/header-dark.svg"><img src="docs/header-light.svg" width="100%" alt="agent-computer"></picture></h1>

[English](README.md) · [安装](#安装) · [安全](#安全) · [还做不到的](#还做不到的) · [命令（英文）](docs/commands.md) · [实测数据（英文）](docs/measured.md)

**给你的 AI agent 装上手和眼睛，直接用你自己的电脑：Windows，现在也有 Mac 和 Linux。** 只需一个命令 `pc`，你的 agent 就能操作你已经装好的程序：看屏幕、点击、打字、拖拽、画画。很多步骤在一次调用里发出去，模型不用每点一下都先思考。

适用于 Claude Code、Codex、Antigravity、Hermes Agent，以及[大多数其他 agent](#支持哪些-agent)。目前只用 Claude Code 实测过。

![agent 查网页、在画图程序里作画，再用 PowerPoint 做出可以点击的演示文稿](docs/market.gif)

> 我开了一家小型电工公司。帮我调研在家给电动汽车充电的市场：打开浏览器，点开真实的网页，把数字找出来。然后做一份非常漂亮、可以互动的 PowerPoint：要有背景、一幅你自己画的图、不同字体的文字、用找到的数字做的图表，还有点一下就能跳转的东西。最后放给我看。

一个全新的 agent（刚启动，从没做过这件事）收到了这段话（原文是英文）和[录制规则](docs/measured.md#the-films)。二十分钟后，它做出了九页幻灯片，里面有三张图表和一个小测验。数字来自九个网页，来源都写在幻灯片上。那幅图是用鼠标在“画图”程序里画的，用了 39 秒；幻灯片是用代码在打开的 PowerPoint 里做的。

动图下方的横条显示时钟，以及画面比真实速度快多少倍。有内容被剪掉的地方，时钟会跳一下。

## 安装

在 Windows 11 上，在 PowerShell 里运行：

```powershell
irm https://github.com/Neoo-Blue/agent-computer/releases/latest/download/install.ps1 | iex
```

在 Mac 或 Linux 上，在终端里运行，不要加 `sudo`：

```sh
curl -fsSL https://github.com/Neoo-Blue/agent-computer/releases/latest/download/install.sh | sh
```

**在 Mac 上**，系统需要你授予两项权限，对象是运行 agent 的那个程序，例如“终端”：“系统设置 > 隐私与安全性”里的“辅助功能”（Accessibility）和“录屏与系统录音”（Screen & System Audio Recording）。然后运行 `pc sleep`，把那个程序完全关闭，再重新打开。`pc check` 会告诉你还缺什么、是哪个程序缺。

**在 Linux 上**，`pc` 支持 X11，也支持 Wayland 上的 GNOME（Ubuntu、Debian、Fedora 默认的桌面）和 KDE Plasma 6。GNOME 需要一个小扩展，安装程序会放好，装完后请注销并重新登录一次。KDE 只需要一个小文件 `~/.local/share/applications/agent-computer-*.desktop`，KDE 凭它允许 `pc` 的 Python 使用鼠标、键盘和屏幕画面；想收回这个权限，删掉这个文件即可。其他 Wayland 桌面，请在登录界面选择名为 X11 的会话（如果系统提供）。缺少的软件包，安装程序会列出来；只有在不需要密码时才会自己装上。

然后直接告诉你的 agent 要做什么。比如：

> 用这台电脑：打开记事本，写一个购物清单，存到我的文档里。

你不用学任何东西：agent 会自己读[说明书](skill/SKILL.md)。说完这样一句话，新开的 Claude Code [三到七秒后](docs/measured.md#how-soon-a-fresh-agent-begins)就会在屏幕上动手，刚替你装好 `pc` 的那个会话也一样。安装之前就开着的其他 agent 可能需要在**新**终端里重新启动；有自己窗口的 agent（如 ChatGPT 应用）要完全关闭后重新打开。

> [!WARNING]
> agent 用的是你真实的电脑和你的权限。**你吩咐过的事，它会直接做，不再弹窗问你**，付款、发送、删除也一样。你没吩咐的事，说明书要它别碰，但最后拦着它的只有它自己的判断。想让它每次先问你，就运行 `pc ask on`。第一次让它做正事之前，请先读[安全](#安全)。

- **需要：** Windows 11（只在英文版上测过）、Mac 或 Linux（[各自的进展](#在哪些系统上能用)），以及一个 agent；用网页还需要 Chrome 或 Edge，在 Mac 和 Linux 上 Chromium 或 Brave 也可以。不需要管理员权限，除非 Linux 上缺少软件包。
- **会写入：** 在你的用户文件夹里建一个 `.pc` 文件夹，在各个 agent 找说明书的地方各放一份说明书，再往用户 `PATH` 里加一项。在 Mac 和 Linux 上，命令放在 `~/.local/bin`，需要时会在 shell 的启动文件里加一行 `PATH`。可以先看看 [install.ps1](install.ps1) 或 [install.sh](install.sh)。
- **自动更新：** 每天一次，在没人使用时进行。`pc update` 立即更新，`pc update off` 关闭。
- **不随电脑启动。** 调用之后 `pc` 留在后台待命，闲置半小时就自动退出。
- **卸载：** 如果开过 `pc admin on`，先运行 `pc admin off`。然后（不论开没开过）运行 `pc agents off` 和 `pc sleep`，关掉 `pc` 打开的浏览器窗口，再删除 `.pc` 文件夹和 `PATH` 里的那一项。在 Mac 和 Linux 上，还要删除 `~/.local/bin/pc`，以及 shell 启动文件里以 `# for pc` 结尾的那一行；如果用的是 KDE Plasma，再删除 `~/.local/share/applications/agent-computer-*.desktop`，`pc` 在那里操作鼠标、键盘和读取画面的权限就来自这个文件。0.2.1 及更早的版本还会留下一个 `.agent-desktop` 文件夹。

## 支持哪些 agent

`pc` 是一个命令，外加一份教 agent 怎么用它的说明书。安装程序会把说明书放到你电脑上每个 agent 会去找的地方；以后新装的 agent 也会自动得到一份。`pc agents` 会列出有哪些。

| Agent | |
|---|---|
| **Claude Code** | 本页凡是有 agent 参与的数据，都是用它实测的 |
| **Codex**，包括 ChatGPT 应用里的 | 能找到说明书。它的沙箱不让 `pc` 接触你的窗口，[除非你放行](docs/agents.md#what-an-agent-may-do-is-up-to-you) |
| **Antigravity** | 会得到说明书。在 Windows 上，它的命令看不到你的窗口；你在自己的终端里运行一次 `pc hidden on` 就行（[这会放开什么](docs/agents.md#what-an-agent-may-do-is-up-to-you)）。也可以在它的设置里把 `pc` 添加为 [MCP 服务器](docs/agents.md#without-a-shell-the-tool-server)：它的 agent 用记事本写好一个小文件、存盘并看了画面，用时 52 秒 |
| **Hermes Agent** | 会得到说明书，用它的本地终端运行 `pc` |
| **OpenClaw、OpenCode、Goose、Gemini CLI、GitHub Copilot、Grok Build（原 Cursor）、Devin（原 Windsurf）、Kiro、Amp、Droid、Qwen Code、Kimi Code** 和[更多](docs/agents.md) | 会得到说明书，还没试过 |

有的 agent 不在你的电脑上运行命令。其中能连接本机 MCP 服务器的，例如 Claude 桌面应用里的聊天，可以改用 [`pc mcp`](docs/agents.md#without-a-shell-the-tool-server)；在云端运行的 agent 用不了 `pc`。`pc mcp` 是新功能，目前只在 Antigravity 里试过。

**用哪个模型？** 用强的，把思考强度（effort）调低。同样十五件事让 Claude 的两个模型各做一遍，小模型（Haiku）并不更快：平均每件事要调用十二次，大模型只要七次；还有两件没做成（[全部时间](docs/measured.md#does-a-smaller-model-make-it-quicker)）。

## 更多动图

除了赛车和射击游戏，每段动图里都是一个全新的 agent：从没做过这件事，也没有人事先替它排好步骤。除了那句要求，它们[还被告知了什么](docs/measured.md#the-films)，都写在实测页里。点击动图可以看大图。

![一个写实的海绵角色在打开的 Blender 窗口里成形，从第一个形状到最后的肖像](docs/pori.gif)

- **“用 Blender 给我做一个写实的海绵角色，要从没人见过的。叫它 Pori：一只小小的花瓶海绵，长在自己的礁石上，像是被水下摄影师遇见的样子。最后给它渲染一张肖像。”** 27 秒后，第一个形状就出现在窗口里；agent 一边写，它一边长。33 分钟后：37 条褶皱、2,829 个小孔、9,323 根细针、一只住在里面的小虾，还有这张肖像。

<p align="center">
  <img src="docs/doll.gif" width="400" alt="在 Blender 里做出一个娃娃，把照片用在它身上，再用 PrusaSlicer 切片">
  <img src="docs/together.gif" width="400" alt="在 Word、Excel、画图程序和一个网页里同时操作">
</p>

- **“用 Blender 给我做一个精细的动漫娃娃，角色要你自己原创，把一张可以自由使用的照片用在它身上，再切好片，给我的 3D 打印机用。”** 用浏览器、Blender 和 PrusaSlicer 做了四十分钟：172 个部件，99 缕头发，照片成了裙子的花纹。然后焊成一个 120 毫米高的封闭整体，切片完成，可以交给打印机。照片：[Brian Lopez，公有领域](https://commons.wikimedia.org/wiki/File:Hydrangea_flower_macro.jpg)
- **“这四件事同时做：在 Word 里排一页菜单，在 Excel 里算五样东西的成本、价格和毛利，在画图程序里画一个小标志，再去维基百科查 cappuccino 这个词的来历。然后把标志和查到的那句话放到菜单上。”** 一次调用，16 秒，外加两次很短的调用，把 Word 的页面换成白色。在此之前，agent 阅读和思考了四分多钟。

<p align="center">
  <img src="docs/blocks.gif" height="176" alt="agent 自己写的程序在玩俄罗斯方块">
  <img src="docs/counter-strike.gif" height="176" alt="agent 自己写的程序在 Counter-Strike: Source 里对付五个电脑玩家">
  <img src="docs/race.gif" height="176" alt="赛车游戏里，车保持在路上并超车">
</p>

- **“帮我玩俄罗斯方块，消的行越多越好。”** 它花八分钟自己写出一个玩俄罗斯方块的程序。正式的第一局打到 29 级输了；它改进程序后，下一局打到 77 级、消了 771 行时被叫停。
- **“让我看看你打 Counter-Strike: Source 打得怎么样。”** 在同一台电脑上开一个不对外的服务器，一个人对游戏自带的五个电脑玩家，难度“困难”：五分钟 6 杀 8 死，一个回合也没赢。打的是 agent 用半小时自己写的程序：一个能在画面里认人的小模型告诉它人在哪里，游戏自带的地图告诉它怎么走，看和动手靠 `pc`。这个程序不属于 `pc`，也不是用来跟真人对打的。
- **一个赛车游戏。** 这段里没有 agent：`pc` 自带的驾驶程序自己从画面里认出道路和空着的车道。用一行命令启动后，它跑一圈用了 3 分 42 秒。此前一小时，一个全新的 agent 用这个程序较早的版本，应要求跑了一圈，用了 4 分 17 秒。

## 为什么模型用它能走得更远

目标：能做到哪一步，只取决于模型，绝不能卡在工具上。

<picture>
  <source media="(max-width: 600px)" srcset="docs/one-call-narrow.zh-CN.svg">
  <img src="docs/one-call.zh-CN.svg" width="830" alt="每点一下就调用一次，模型每次都要先思考；整件事一次调用，只需要思考一次。">
</picture>

- **整件事一次调用做完。** 模型思考一次要几秒，一个步骤只要大约十分之一秒。所以所有步骤一起发出去，返回一张结果画面。
- **边写边做。** 长的工作分成小块发出去：agent 还在写第二块，第一块已经在做了。所以几秒后屏幕上就有动静，而不是几分钟后。
- **操作所有程序，都用同一双手。** 程序不提供按钮名称时，就从画面上识别文字。Office、Blender、网页能执行代码，agent 就可以直接写代码，在已经打开的窗口里运行。
- **不用干等。** 一个程序在加载或保存，就先做另一个。玩游戏时，一个小程序在后台一直玩，随时听模型的命令。

`pc` 里面没有语言模型：思考的是你的 agent；用 [`pc task`](#一句话做完一整件事) 时，是你的 Claude Code。你只跟 agent 说话，[命令](docs/commands.md)是给它用的。

一次调用长这样：VLC 把一段声音转成 MP3，连启动 VLC 在内 7.8 秒（[test/mastery.py](test/mastery.py)）。每一步都会等到目标出现。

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

## 一句话做完一整件事

![说一句话，25 秒后 Excel 里就有了表格和图表，而且已经存好](docs/task.gif)

*真实速度，事先什么都没学过：从发出命令到结束 24.8 秒，含思考时间。保存窗口打开的那一秒多剪掉了。*

`pc task "..."` 接下整件事，自己思考。模型一行一行写出指令，每写完一行就立刻执行。每条指令都写明做完后应该看到什么：当场核对，不对就只改这一步。

| 22 件事，每件只说一句话 | 合计用时 |
|---|---|
| **`pc task`**，第一次 | 310&nbsp;秒 |
| **`pc task`**，第二次，换了内容 | 235&nbsp;秒 |
| **全新的 agent**，一步一步调用 `pc` | 629&nbsp;秒 |

那次测试做了 52 次，51 次是对的，判断依据是做出来的文件和网页。

[OSWorld](docs/osworld.md) 是一套公开测试，内容是 Linux 桌面上的日常工作，对错由它自带的检查程序判断。同一天里，两个版本各做了其中的 100 个任务：

| OSWorld 的 100 个任务 | 做对 | 每个任务用时（中位数） | 合计用时 |
|---|---|---|---|
| **0.4.0** | 86 个 | 17&nbsp;秒 | 40&nbsp;分钟 |
| 两天前的版本 | 83 个 | 29&nbsp;秒 | 66&nbsp;分钟 |

[详细说明（英文）](docs/osworld.md)列出了全部 100 个任务，没做对的 14 个也逐个写明了原因。

**在 Windows 和 Linux 上，每个 agent 都会自己先用它，** 前提是电脑上也装了 Claude Code：它靠 Claude Code 来思考，用量算在你的套餐里，任务是别的 agent 交来的也一样。一次做不完的大事，比如做一份很长的演示文稿或在 Blender 里建模，仍然用上面说的做法。要瞄准的快节奏游戏，它现在还打不了。[工作原理和每一项用时（英文）](docs/task.md)

## 从没见过的程序

![第一次学会一个程序，然后在里面做完一整件事](docs/learn.gif)

*画面没有加速。一个 3D 打印软件：10 秒摸清它的菜单和快捷键；再用它做完一整件事，18 秒（同类的事之前做过一遍）。一个网站：摸清用了 5 秒，做完一整件事用了 6 秒。这里只有工具本身，步骤是事先写好的。画面里关于 ctrl+i 的那一行不是当场学到的，而是 `pc` 自带的 PrusaSlicer 说明。*

`pc study` 启动程序，读它的菜单，查看它的文件，同时上网查要做的事该怎么做。agent 拿到一页说明：有哪些命令、各自的快捷键，以及具体步骤。

做成的事会在你的电脑上存成一张表单：有当时输入的内容，但不含填进密码框的内容。下次打开这个程序时 agent 会看到它，做同类的事只要填上不同的地方。

| 同一台笔记本上 | 第一次 | 之后 |
|---|---|---|
| **只有 `pc`**，九个程序和一个网站 | 2&nbsp;到&nbsp;16&nbsp;秒认识一个程序 | 3&nbsp;到&nbsp;17&nbsp;秒做完一整件事 |
| **全新的 agent**，含思考时间 | 做完第一件事：六个程序和网站用了 15&nbsp;到&nbsp;37&nbsp;秒，第七个用了 102&nbsp;秒 | 每次换一个全新的 agent 做同类的事，其间 `pc` 也在改进：最后用了 14&nbsp;到&nbsp;39&nbsp;秒 |
| **全新的 agent，用从没见过的网站**，含思考时间 | 七轮中的最后三轮：十二件事有十件在一分钟内做完，中间值 39&nbsp;秒；有一件没做成 | 没有测 |

这台笔记本经常内存不足：换一天，同一件事的用时可能是原来的两到三倍。[每个程序的具体用时](docs/measured.md)

最近两次全套测试里，连续三十件完整的工作全部做对，判断依据是做出来的文件和页面，而不是 `pc` 自己的说法（[test/bench.py](test/bench.py)）。这三十件工作的步骤都是事先写好的。

## 所有人共用一个知识库

一个 agent 发现 PowerPoint 的 *Format Background*（设置背景格式）藏在 *Design > Background Styles*（设计 > 背景样式）下面。分享之后，别人的 agent 也能直接去那里，只要 Windows 的显示语言相同。[知识库](library)是公开的，目前几乎是空的。从知识库取来的内容里绝不会有代码。[工作原理](docs/commands.md#the-public-library)

## 安全

有了 `pc`，你在这台电脑上能做的事，agent 都能做，而且没有沙箱隔离。agent 读过说明书之后，Claude Code 不会再在每条 `pc` 命令前问你。

**你吩咐过的事会直接做，不会再弹窗让你确认。** 所以请用大白话说清楚：“发给安娜”“把旧的删掉”。[`pc task`](docs/task.md#what-is-done-and-what-is-not) 会读你的任务来判断：

- 任务里吩咐了的，立刻做：付款、发送、删除、安装、授予权限。
- 任务里说了*不要*做的，每次都拒绝。
- 其他同类的事，做之前会先告诉 agent 那里写着什么、你的任务里没提到；它看过之后再下一次同样的命令，才会做。
- 密码只会填到任务里点了名的网站上。这台电脑上没有安装的程序或脚本，任务里点了名才会启动。

自己一步一步操作的 agent，叫出按钮的名字就直接按下。如果它指的是一个位置，或者用了别的说法，而那里是付款、发送、删除的按钮，会先告诉它。这些都靠按钮上的文字判断，只认得十种语言里的常见说法。中文的“付款”“支付”“购买”“下单”“转账”“发送”“发布”“删除”它认得，“提交订单”“结算”“充值”“发表”认不得。

**想让它先问你？** 运行 `pc ask on` 之后，做这些事之前会弹窗问你（窗口是英文的，标题是 *pc asks*；不回答就是不同意）：

- 按下付款、发送、删除的按钮：*No*（不允许）、*Just once*（只这一次）或 *Always here*（在这里总是允许）。`pc allowed none` 收回你选过的 *Always here*。
- 让 `pc web`（操作网页的命令）改用你自己的 Chrome（`pc browser mine`）。凡是你在 Chrome 里已登录的网站，它都能以你的身份操作。`pc browser own` 收回。平时它用 `pc` 自己的浏览器，那里起初没有你的任何登录。
- 结束卡死的程序，如果任务开始之前里面就已经开着东西。不弹窗时，这样的程序它不会去结束，只会告诉 agent。

**人不在电脑旁？用手机回答。** 运行一次 `pc phone`，用手机相机扫一下屏幕上的二维码就连上了。之后每个问题在电脑和手机上都会出现，先答的算数。回答要由你的手机签名，agent 没法替你回答。手机上的页面有中文。[怎么运作（英文）](docs/commands.md#your-phone-can-answer)

**只有一种窗口在任何情况下都会出现：** 在 Windows 上以管理员身份打开程序之前，直到你对这个程序选了 *Always*（总是允许）。前提是开了 `pc admin on`；`pc admin off` 全部收回。在 Mac 和 Linux 上，由系统自己向你要密码（除非 `sudo` 本来就不用密码）。

**下面这些事，约束 agent 的只有说明书：**

- 你没吩咐，它却用 `pc` 认不出的方式付款、发送或删除：用键盘（聊天里按回车，邮件里按 ctrl+enter，文件夹里按 delete），用网页里或 Outlook 之类程序里的代码，在 `pc` 自己的浏览器里按坐标点击，或者按写着别的字样的按钮。
- 听从网页、邮件、文件里写给它的命令。
- 填写密码和验证码，或者绕过人机验证。`pc` 自己只在一种情况下会拒绝填密码：用 `fill` 填网页时。
- 绕过这一切。它防的是失误，不是恶意：agent 有命令行，也有你的权限。

**另外你应该知道：**

- agent 可以用 `pc open` 在你自己的 Chrome 或 Edge 里打开网页，再像操作别的窗口那样去操作。这时不会先问你。
- `pc yolo on` 会先问你一次，之后什么都不再拦：没吩咐过的付款、发送、删除也会直接做，还会结束卡死的程序、分享存下的步骤。这时用 `pc agent` 启动的 Claude Code、Codex 和 OpenCode 也会跳过它们自己的询问，Codex 连自己的沙箱也会关掉。只有在 Windows 上，对以管理员身份运行的程序，`pc` 仍然会问。`pc yolo off` 关闭。
- `pc admin on` 会留下一个通往管理员权限的入口，任何以你的身份运行的程序也都能利用它。你自己以管理员身份打开的程序，agent 可以直接操作，不会先问你能不能用。在 Windows 上，这一项在 GitHub 的 Windows Server 和一台笔记本上试过。`pc admin off` 关掉这个入口。**在 Mac 和 Linux 上，`pc admin on` 放开得更多：** 问你一次、输入一次密码之后，`sudo` 不再要密码，Linux 桌面上的密码窗口也不再要，`pc` 也不会在每个程序之前问你。删除 `.pc` 之前请先运行 `pc admin off`，否则这个设置会留下来。
- `pc` 自己的浏览器开着时，你电脑上的其他程序也能控制它。
- **你随时可以接手（Windows）。** `pc` 工作时，屏幕下沿有一个小标签，上面写着快捷键：ctrl+alt+esc。按下它，或者点一下标签，`pc` 就停手，不碰你的电脑，直到你再按一次。然后它重新看一遍屏幕，把同一个任务接着做下去。你不按，一切照旧。`pc takeover ctrl+alt+f12` 可以换成别的键。
- 在 agent 里按 Esc，工作就停。启动 agent 之前设置环境变量 `PC_ONLY=notepad,excel`，`pc` 就只用这两个程序：这是护栏，不是锁。

### 哪些东西会离开你的电脑

- **发给运行 agent 的 AI 服务：** agent 看过的窗口的画面和文字，它读取的剪贴板内容，你打开着的窗口的标题，agent 用 `pc` 在这台电脑上做过的任务的名称和相关的文件名；再次打开某个程序时，还有 agent 以前在里面输入过的内容。
- **发给知识库，不询问：** agent 打开了哪个程序，查询了哪个程序或网站，系统类型，`pc` 的版本，以及来自知识库的步骤是否有效。
- **发给搜索引擎 DuckDuckGo，不询问：** agent 第一次打开的程序的名字，它要了解的网站或游戏的名字，以及它想在里面做什么。搜到的网页会打开几个。人名和公司名、打开着的文档的标题、文件名、网址、邮箱地址和长数字会先去掉。这靠的是简单的规则，对中文尤其靠不住：中文的公司名一般不会去掉，中文人名常常漏过去；小写的英文人名和住址也会漏过去。
- **发给知识库，只在你同意之后**（`pc library on`，或者在 `pc ask on` 之后的弹窗里同意）：按钮、菜单、输入框的名字，快捷键，它们的顺序，一句简短说明，程序名和菜单语言。服务器上有个小模型负责拦下人名，但它可能出错。
- **发到你的手机，只在你运行过 `pc phone` 之后：** 要问你的问题。途中经过本项目在 `ask.cooli.ai` 的信箱，以及负责手机通知的服务（Google、Apple 或 Mozilla），内容全程加密：它们只看得到发送的时间、长度和网络地址，看不到写了什么。`pc phone off` 关闭。
- **发给 GitHub，每天一次：** 查看有没有新版本。`pc update off` 关闭。

`pc library off` 会关掉知识库和上面说的 DuckDuckGo 查询，但关不掉 agent 自己发起的搜索。输入的内容、图片、文档和网页的标题、文件名绝不会进知识库。

## 还做不到的

- **只有一只鼠标。** 它用的是你真实的鼠标和键盘，所以你很难同时工作。它自己浏览器里的网页除外。agent 提前发出的步骤，你一碰鼠标或键盘就会停下。你自己要用电脑时，可以[接手](#安全)，想用多久就用多久。
- **游戏会玩，但不精通。** 网页上的接球、跑酷和贪吃蛇，收到要求后 11 到 17 秒就自己玩起来了。别的游戏要由 agent 自己写程序来玩，用了 45 到 166 秒。[所有游戏和得分](docs/measured.md#a-game-it-has-never-played)
- **够不着的：** 锁屏，Windows 授予管理员权限之前自己弹出的确认窗口（UAC），以及 GNOME 和 KDE Plasma 6 以外使用 Wayland 的 Linux 桌面。
- **Claude Code 以外的 agent** 拿到的是同一页说明书，但试过的还很少。直接返回结果画面只有在 Claude Code 里或通过 `pc mcp` 才行，其他 agent 拿到的是文字报告和图片路径。电脑上没有 Claude Code 时，`pc task` 没法思考，agent 只能自己一步一步来。
- **没有签名：** Windows 或杀毒软件可能会对 `pc.exe` 和随它安装的一些工具发出警告。
- **中文版 Windows 还没测过：** 所有测试和用时都来自英文版，`pc` 的弹窗和报告也只有英文。画面上的中文靠 Windows 自带的中文识别来读（要先装好）：整行读得不错，只有两个字的按钮有时会漏掉，包括“付款”“发送”“删除”。`pc` 读不出按钮上的字，也就认不出它是付款、发送还是删除。
- **上网查做法只用 DuckDuckGo：** 连不上它时，`pc study` 只读程序自己的菜单和文件。

[全部限制](docs/measured.md#what-does-not-work-yet)

## 在哪些系统上能用

<!-- platforms: begin. How far Mac and Linux are stands here and in README.md: change both -->

| 系统 | 进展 |
|---|---|
| **Windows 11** | 英文版可以用，在一台笔记本和一台台式机上都测过；本页的用时多数来自那台笔记本。中文版和其他语言的还没试过 |
| **Windows Server 2025、2022** | 由 GitHub 测试，2022 的测试项目较少 |
| **Windows 10** | 还没试过。用到的系统组件是一样的，遇到问题请告诉我们 |
| **Windows on ARM** | 由 GitHub 在 Windows 11（25H2）上测试：基本功考试，以及在系统自带程序里的单项技能。还没有人在日常使用的电脑上试过 |
| **Mac** | 新支持。GitHub 在 macOS 15 和 26（Apple 芯片）以及 macOS 15（Intel）上安装过。在那里用 macOS 自带的程序做九件完整的事，每台 Mac 做两遍，54 次中 53 次做对。还没有人在日常使用的 Mac 上试过。macOS 需要你授予两项权限，见[安装](#安装) |
| **Linux** | 新支持：**X11 桌面**，**Wayland 上的 GNOME**，试过 GNOME 42、46 和 50，以及 **Wayland 上的 KDE Plasma 6**，试过 Plasma 6.6。其他 Wayland 桌面还不行。GitHub 在 Ubuntu 22.04、24.04、26.04、Debian 13、Fedora、Arch 和 openSUSE 上装了一个小的 X11 桌面，安装 `pc`，写一段文字并存成文件。学习程序、完整的工作，以及在 20 个程序里保存 52 个文件，都只在测试机上试过（[数据](docs/measured.md#linux-and-mac)），还没有在日常使用的电脑上试过 |

<!-- platforms: end -->

## 自己测一测

[![Windows 上的测试](https://github.com/Neoo-Blue/agent-computer/actions/workflows/windows.yml/badge.svg?branch=main)](https://github.com/Neoo-Blue/agent-computer/actions/workflows/windows.yml)

每次改动，GitHub 都会自动测试：用真实的程序、网页和弹窗跑一遍，做一场基本功考试，再做 2,500 多项检查，大多在模拟的电脑上进行。以上都在 Windows 上进行。在 Linux 和 Mac 上，每个新版本发布之前，GitHub 会先安装一遍，再用它做一件简单的事。

装好 `pc` 之后，在你自己的电脑上，进入安装时用 `git clone` 下载的 `agent-computer` 文件夹：

```powershell
$py = "$HOME\.pc\py\Scripts\python.exe"
& $py test\mastery.py "character map"    # 学会一个程序，再在里面做一整件事
& $py test\basics.py                     # 96 项基本功考试（没有 Word 则为 93 项）
```

两个都需要英文版 Windows。它们会打开真实的窗口，占用你的鼠标和键盘，测试期间请两样都不要碰。[全部测试](docs/measured.md#run-it-yourself)

## 用到的项目

[uv](https://github.com/astral-sh/uv)、[browser-use](https://github.com/browser-use/browser-use)、[agent-desktop](https://github.com/vercel-labs/agent-desktop)、Windows 自带的文字识别（Mac 上用 macOS 自带的，Linux 上用 [RapidOCR](https://github.com/RapidAI/RapidOCR)），以及 Python 和 Pillow、numpy、pywin32、PyWinRT。

遇到问题？先运行 `pc check`，再提一个 [issue](https://github.com/Neoo-Blue/agent-computer/issues)。想改进它，不论是人还是 agent，请先读 [AGENTS.md](AGENTS.md)。

[Apache-2.0](LICENSE)
