# agent-computer

Lets an AI agent such as Claude Code, Codex or OpenCode use the programs on your computer: see what is on the screen, click, type, open and save, in any program and on any web page. What one computer has learned about a program or a website, every other computer can use at once: there is one public library for everybody.

It is one command, `pc`, plus a one-page guide that the agent reads by itself. No virtual machine is needed.

中文说明在[下面](#中文)。

## Install on Windows

In PowerShell:

```powershell
irm https://github.com/Neoo-Blue/agent-computer/releases/latest/download/install.ps1 | iex
```

Then open a **new** terminal, start `claude`, and say what you want, for example:

> Use this computer: open Notepad, write a shopping list and save it to my Documents.

It keeps itself up to date: once a day, at the start of a call, it looks for a new release here and installs it, which takes a few seconds. `pc update` does it now, `pc update off` stops it.

Everything goes into `%USERPROFILE%\.pc`, plus the guide in `.claude\skills\pc` and `.agents\skills\pc`, and one entry in your user PATH. Delete those to remove it. No administrator rights are needed. `pc check` tells you whether everything works.

You need Windows 10 or 11 and, for web pages, Chrome or Edge.

## What it does

| | |
|---|---|
| `pc see notepad` | lists the buttons, fields and text of a program |
| `pc click notepad "Save"` | presses a control by its name, or a word on the picture if the program draws its own buttons |
| `pc type notepad "hello"` | types where the cursor is; with a field's name it fills that field, or picks from that drop-down list |
| `pc do` | many steps in one go |
| `pc save` / `pc run` | keeps those steps with blanks for what was typed, and repeats them later |
| `pc web` | drives a browser of its own, where you sign in once |
| `pc library` | whether what is learned is shared: on, ask, read (only take) or off |
| `pc popups` | lists the popups it dealt with |
| `pc update` | gets the newest version |

Run `pc` alone for the full list.

**Commands, keyboard and mouse work together.** For each step the agent takes what is fastest and sure: a command to look something up or check a file, keys for shortcuts and typing, a click for a dialog, words read from the picture when a program shows no buttons. All of it can go into one call. Many steps run in the background; some need the real mouse and the window in front.

**Popups.** Nagging windows that appear during the work (updates, tips, ratings) are answered with "later" or "not now". On web pages, cookie banners and offers are refused or closed. It never agrees to anything, and never presses "close" or "cancel" on a program's window. Meeting reminders and windows about saving, deleting, paying or permission are left alone, and so are all windows that were open before the work began. `pc popups off` turns it off.

## One library for everybody

Somebody's agent works out how to export a picture in Photoshop. It keeps the steps, and from then on every computer with this tool knows them.

1. **Look first.** When an agent opens a program, `pc` asks the [public library](library) what is known about it. `pc know photoshop` or `pc know facebook.com` shows the steps.
2. **Learn if there is nothing.** The agent works it out once and keeps the steps with `pc save`.
3. **Give it back.** `pc` asks you, once: No, Just this, or Always. After Always it is automatic. `pc library off` turns the library off.

**What is sent:** the names of the buttons, menus and fields that were pressed, the order of the steps, their short name and description, and the language of your menus. Typed text is never sent, only a blank such as `{path}`. Neither are pictures, notes, window titles of documents, or anything that looks like an address, a longer number or a file name.

**What is checked:** a small AI model on the server reads the words before anyone else can. Names of people, customers or projects ("Message Maria") are held back, unless a second person on another network sends the very same steps. Your network address is not kept, only a scrambled form of it, to tell people apart. The model can be wrong, so look at the question window before you choose Always.

**What strangers can do to you:** steps from the library are never code. They can only press, type your own values, use keys and wait, inside the one program they are for. Fixed text, keys that delete, send or leave the program, and descriptions that give orders to the agent are refused, on the server and again on your computer. Buttons that pay, send or delete still ask you. Steps that fail for people disappear.

Everything in it is public: the folder [library/know](library/know) here is a copy, renewed every day. To have something removed, open an issue.

## Safety

- Before pressing a button that pays, sends or deletes in a program, a window asks you: No, Just once, or Always here. It goes by the words on the button, in English, Chinese, Japanese, Korean, Russian, German, French, Spanish, Portuguese and Italian. **It does not cover keyboard shortcuts such as ctrl+enter, nor what an agent does on web pages with `pc web`.** There only the guide tells the agent to ask you first.
- `pc yolo on` turns those questions off, after asking you once. An agent can then do anything you can do. Use it on a computer where that is acceptable.
- These questions protect against mistakes, not against an agent that wants to get around them: it has a shell and runs with your rights.
- Passwords, codes and CAPTCHAs are left to you. It does not try to get past checks that ask whether you are a person.
- `PC_ONLY=notepad,excel`, set before the agent starts, keeps `pc` to those programs. It is a guard rail against mistakes, not a lock: an agent with a shell can still do other things there.
- What an agent reads on the screen goes to the AI service that runs the agent.

## How far it is tested

Learning pays off. The same task three times on a Mac, each time by a fresh Claude Code (open a table in LibreOffice, add averages, save it as Excel, check the file): 375 seconds, then 232 with what the first run had learned, then 145 after the guide changed to mixing commands, keys and clicks and the program was fixed where the agent had got stuck. One run each, so take it as an example and not as a benchmark. All three files were correct. A fourth run, between the last two, was stopped after about six and a half minutes without being faster.

Every change is tested on Windows Server 2022 and 2025 with real programs: Notepad, a program that draws its own buttons, web pages and popups. The tests check the files that were written, not the messages.

- **Windows 10 and 11:** not tested yet. They use the same parts, so please report what fails. The tools are not signed, so Windows or a virus scanner may warn about them, and Smart App Control may block them.
- **Windows on ARM:** the installer supports it, not tested.
- **Mac:** works with LibreOffice and Calculator, but there is no installer yet. See [AGENTS.md](AGENTS.md).
- **Linux:** runs, but some programs crash when a button is pressed by name. No installer yet.
- **The library** is new and nearly empty. In a test, the check for personal words let none of 25 names and projects through, and held back at most 1 of 60 ordinary button names.
- A locked Windows screen, and programs that run as administrator, cannot be controlled.

## Built on

[agent-desktop](https://github.com/vercel-labs/agent-desktop) for controls, [browser-use](https://github.com/browser-use/browser-use) for web pages, [uv](https://github.com/astral-sh/uv) for the installation, and the text reader built into Windows and macOS.

Apache-2.0.

## 中文

让 Claude Code、Codex 或 OpenCode 直接使用你电脑上的程序：看屏幕、点击、打字、打开和保存，任何程序、任何网页都行。学会一次之后，下次一口气做完。不需要虚拟机。

在 PowerShell 里运行：

```powershell
irm https://github.com/Neoo-Blue/agent-computer/releases/latest/download/install.ps1 | iex
```

然后**新开**一个终端，启动 `claude`，直接说要做什么，比如：

> 用这台电脑：打开记事本，写一个购物清单，存到我的文档里。

**公开知识库：** 有人教会了一个程序或网站，所有人的电脑就都会了。打开程序时它先去[公开库](library)里找，没有才自己学，学会后问你一次要不要分享给大家（选“总是”以后就自动）。只分享按钮名和步骤顺序，你输入的内容不会上传。

它每天自动检查更新，也可以用 `pc update` 立即更新。

按付款、发送、删除的按钮之前会先弹窗问你。快捷键和网页不在内，那里只靠说明书要求 agent 先问。`pc yolo on` 可以关掉所有询问。密码、验证码由你自己来。
