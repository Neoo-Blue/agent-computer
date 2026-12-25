# `pc` with your agent

`pc` is a command, and [a guide](../skill/SKILL.md) that tells an agent how to use it. So it works with every agent that

1. runs commands **on your own computer**, not in the cloud and not in a container, and
2. reads guides ("skills") from a folder, or can be told to read a file.

The installer looks which agents are here and puts the guide where each of them looks for it. An agent that you install later gets it the next time `pc` is used. `pc agents` shows for which ones, `pc agents off` takes the guide away again. Back to the [front page](../README.md).

> Only Claude Code has been measured with it so far. For all others this page says what stands in their own documentation or source code, looked up on 25 December 2026. Agents change quickly: if something here is no longer right, please open an [issue](https://github.com/Neoo-Blue/agent-computer/issues).

## Who finds the guide

| Agent | Where the guide lies for it |
|---|---|
| Claude Code, in the terminal, the editor and the desktop app | `~/.claude/skills` |
| Codex, in the terminal, the editor and the ChatGPT app | `~/.agents/skills` |
| Antigravity: app, editor and `agy` | `~/.gemini/config/skills` |
| Hermes Agent | `~/.hermes/skills`, on Windows `%LOCALAPPDATA%\hermes\skills`, and in each profile |
| Kiro | `~/.kiro/skills` |
| TRAE, TRAE CN, Qoder, Lingma | `~/.trae/skills`, `~/.trae-cn/skills`, `~/.qoder/skills`, `~/.lingma/skills` |
| OpenClaw | `~/.openclaw/skills`, and it reads `~/.agents/skills` as well |
| Gemini CLI, Cursor, Grok Build, GitHub Copilot, Devin (once Windsurf), OpenCode, Goose, Amp, Factory Droid, Cline, Kilo Code, Augment, Junie, Qwen Code, Kimi Code, Mistral Vibe, Crush, Zed, Warp, Pi, OpenHands | `~/.agents/skills` |

`~` is your user folder. For an agent that reads no guides, give it the file: "Read `~/.agents/skills/use-this-computer/SKILL.md` and then ...".

**It cannot work** where the commands do not run on your computer: in the chat of the Claude app and in Cowork, in any agent's cloud, in Docker, and in an agent that is reached over SSH. An agent inside WSL reaches the `pc` of Windows as `pc.exe`, when Windows programs may be started from there.

## What an agent may do is up to you

Most agents ask you before they run a command, and offer to allow it from then on. With `pc` allowed, what asks you is [`pc` itself](../README.md#safety).

Some keep their commands in a sandbox. That is a good thing, and it also keeps them from your windows: `pc` then finds no window, or is not found at all. Whether `pc` may run outside of it is for you to decide, not for the agent. The guide tells agents to ask you, and never to change such a setting themselves.

| Agent | What stands between `pc` and your windows | What you can set, if you want to |
|---|---|---|
| **Codex** and the ChatGPT app | Its sandbox is on | A file `~/.codex/rules/pc.rules` with the line `prefix_rule(pattern = [["pc", "pc.exe"]], decision = "allow")`, then start it again. Commands that begin with `pc` then run outside the sandbox without a question, all others as before. Without this line it can ask you each time |
| **Antigravity** on Windows | Every command runs on a hidden desktop of its own, also without its sandbox | Nothing in its settings changes that today. Type `pc see` once in a terminal of your own: the `pc` that stays awake there answers its calls too, until half an hour after the last one. In its settings under *Permissions*, `command(regex:pc( .*)?)` spares you the questions |
| **Antigravity** on Mac and Linux | A sandbox, unless you chose *Turbo* | `command(pc)` under *Permissions*, and the agent has to ask to run it outside the sandbox |
| **Zed** | Its sandbox is on | It can ask you to run a command, or a whole thread, without the sandbox |
| **TRAE** | Its sandbox is on in both usual modes | `"pc"` and `"pc *"` with `"approval": "allow", "execEnv": "host"` in `~/.trae/permission/global.json` |
| **Claude Code, Hermes, OpenCode, Goose, Gemini CLI, Copilot, Devin, Kiro, Kimi Code, Qwen Code** and most others | Nothing by default. A sandbox that you turn on keeps `pc` from them too | Many ask before each command and offer to allow `pc` from then on |

`pc` says so when it runs where there are no windows, instead of showing an empty list.

## Pictures

Only in Claude Code is the answer of `pc look` the picture itself. All others get the report and the path of the picture, and open that file with their own tool for pictures.

## A job from the terminal

`pc agent NAME "a job"` starts one of these agents with a job: `claude`, `codex`, `opencode`, `hermes`, `antigravity`, `gemini`, `cursor`, `grok`, `copilot`, `goose`, `openclaw`, `devin`, `droid`, `amp`, `qwen`, `kimi`, `crush`, `pi`, `kiro`. It has to be installed, and it goes on asking you as it always does.
