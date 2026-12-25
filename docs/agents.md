# `pc` with your agent

`pc` is a command, and [a guide](../skill/SKILL.md) that tells an agent how to use it. So it can work with any agent that

1. runs commands **on your own computer**, not in the cloud and not in a container, and
2. reads guides ("skills") from a folder, or can be told to read a file.

The installer looks which agents are here and puts the guide where each of them looks for it. An agent that you install later gets it when a new `pc` starts in the background, or at once with `pc agents`, which also shows for which ones. `pc agents off` takes the guide away from all of them. Back to the [front page](../README.md).

> Only Claude Code has been measured with it so far. For all others this page says what stands in their own documentation or source code, looked up on 25 December 2026. Only the folders of TRAE CN and Lingma come from the table of [another project](https://github.com/vercel-labs/skills), and the hidden desktop of Antigravity from [reports of its users](https://github.com/google-antigravity/antigravity-cli/issues/1099). Agents change quickly: if something here is no longer right, please open an [issue](https://github.com/Neoo-Blue/agent-computer/issues).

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
| Gemini CLI, Grok Build (once Cursor), GitHub Copilot, Devin (once Windsurf), OpenCode, Goose, Amp, Factory Droid, Cline, Kilo Code, Augment, Junie, Qwen Code, Kimi Code, Mistral Vibe, Crush, Zed, Warp, Pi, OpenHands | `~/.agents/skills` |

`~` is your user folder. For an agent that reads no guides, give it the file: "Read `~/.agents/skills/use-this-computer/SKILL.md` and then ...".

**The command cannot work** where an agent does not run its commands on your computer: in the chat of the Claude app, in any agent's cloud, in Docker, and in an agent that is reached over SSH. For some of them there is [the tool server](#without-a-shell-the-tool-server). An agent inside WSL reaches the `pc` of Windows as `pc.exe`, when Windows programs may be started from there. It does not find the guide by itself: tell it to read `/mnt/c/Users/YOU/.agents/skills/use-this-computer/SKILL.md`, and to write `pc.exe` for `pc`.

## What an agent may do is up to you

Many agents ask you before they run a command, and offer to allow it from then on. Goose, OpenCode, OpenClaw, Amp and Pi do not ask unless you set them to, and Hermes asks only before commands that it finds dangerous. With `pc` allowed, what asks you is [`pc` itself](../README.md#safety).

Some keep their commands in a sandbox. That is a good thing, and it also keeps them from your windows: `pc` then finds no window, or is not found at all. Whether `pc` may run outside of it is for you to decide, not for the agent. The guide tells agents to ask you, and never to change such a setting themselves.

**On a Mac** the system gives the two permissions that `pc` needs, *Accessibility* and *Screen & System Audio Recording*, to the program that starts it: Terminal, your editor, or the app of the agent. Each of them has to be allowed on its own. Then run `pc sleep`, close that program completely and start it again. If something is still missing, `pc check`, run by the agent, names the program and the permission.

| Agent | What stands between `pc` and your windows | What you can set, if you want to |
|---|---|---|
| **Codex** and the ChatGPT app | Its sandbox is on | A file `~/.codex/rules/pc.rules` with the line `prefix_rule(pattern = [["pc", "pc.exe"]], decision = "allow")`, then start it again. Plain lines that begin with `pc`, such as `pc do steps.txt`, then run outside the sandbox without a question; a line with `<<`, `>` or a variable does not count as plain. **This in effect lifts the sandbox:** through `pc` an agent can run any program and any code, with your rights. Without this line it can ask you each time |
| **Antigravity** on Windows | Every command runs on a hidden desktop of its own, also without its sandbox | Nothing in its settings changes that today. Either add [the tool server](#without-a-shell-the-tool-server), or type `pc see` once in a terminal of your own: the `pc` that stays awake there answers its calls too, until half an hour after the last one. For this second way the agent also has to ask to run `pc` outside its sandbox, which is on unless you chose *Turbo* |
| **Antigravity** on Mac and Linux | A sandbox, unless you chose *Turbo* | `command(pc)` under *Permissions*, and the agent has to ask to run it outside the sandbox |
| **Zed** | Its sandbox is on | It can ask you to run a command, or a whole thread, without the sandbox |
| **TRAE** | Its sandbox is on in both usual modes | `"pc"` and `"pc *"`, each with `{"approval": "allow", "execEnv": "host"}`, under `customProfiles.defaultCustomProfile.approval.commandRules` in `~/.trae/permission/global.json` |
| **OpenClaw**, set up by its Windows app | It runs in a Windows session or a Linux of its own, where neither your windows nor the guide are | Nothing there changes that. For `pc` take OpenClaw from npm or its install script, started on your own desktop |
| **Claude Code, Hermes, OpenCode, Goose, Gemini CLI, Copilot, Devin, Kiro, Kimi Code, Qwen Code** and most others | Nothing by default. A sandbox that you turn on keeps `pc` from them too | Many ask before each command and offer to allow `pc` from then on |

On a hidden desktop, as in Antigravity and the older sandboxes of Codex on Windows, `pc` says so instead of showing an empty list. In the newest sandbox of Codex, which the ChatGPT app prefers, it does not notice: there clicks and keys simply do nothing.

## Without a shell: the tool server

`pc mcp` is the same `pc` as a tool server of the [Model Context Protocol](https://modelcontextprotocol.io). It is for agents that have no shell on your computer, or keep it away from your windows. You add it to the settings of the agent yourself; the installer does not. **It runs outside the agent's sandbox and with your rights,** so through it the agent can do whatever you can do on this computer. The agent then has two tools, `guide` and `pc`, and asks you before it uses them in the way it always does. `pc update`, `pc admin` and `pc agent` are not to be had there.

| Agent | Where it goes |
|---|---|
| Claude app | *Settings > Developer > Edit Config*, file `claude_desktop_config.json` |
| Antigravity | `~/.gemini/config/mcp_config.json` |
| Codex | `codex mcp add pc -- pc mcp` |

```json
{ "mcpServers": { "pc": { "command": "C:\\Users\\YOU\\.pc\\bin\\pc.exe", "args": ["mcp"] } } }
```

On a Mac the command is `/Users/YOU/.pc/bin/pc`, on Linux `/home/YOU/.pc/bin/pc`. The agent reads this file when it starts: close it completely afterwards and open it again.

It is new. [A test](../test/test_mcp.py) speaks to it as an agent would, with every change. In a real program it was tried once, in Antigravity 2.43.1 on Windows: under *Plugins > Installed > MCP Servers* it then says "pc, 2 tools enabled". Its agent, with Gemini, opened Notepad, wrote three lines, saved the file and looked at the window, all in 52 seconds. In the Claude app and in Codex it has not been tried yet.

## An AI on another computer in your network

An AI can also use a computer that it does not run on: the agent on your laptop works on the PC in the next room. **This is off until you switch it on,** on each computer by itself. Both computers need `pc`, and both have to be in the same network.

1. On the computer that is to be used, in a terminal: `pc mcp let "Claude on the laptop"`. A window asks you. After your yes it gives you a code for this one AI. The code counts once, for ten minutes.
2. On the other computer: `pc mcp join PC1-...`. It says what goes into the settings of the AI, such as `claude mcp add "pc-desk" -- pc mcp at "desk"`.

| On the computer that is used | |
|---|---|
| `pc mcp list` | who has a key, and when each of them was last here |
| `pc mcp drop "Claude on the laptop"` | takes the key back, and cuts the line if it is open |
| `pc mcp off` | shuts the door for all. It also shuts when you sign out or restart. `pc mcp on` opens it again, after asking you |

- **What you allow:** the AI can do on that computer whatever you can do there. Before it pays, sends or deletes, `pc` asks on the screen of that computer. `pc update`, `pc admin`, `pc agent`, `pc yolo`, `pc allowed`, `pc library` and `pc browser` are not to be had this way. That keeps mistakes out, not malice: whoever has a key can also run programs there. So give one only to an AI that you trust.
- **While it is at work** a bar on the screen says which AI it is, with a button *Stop*. It ends the work at once and shuts the door. One AI at a time: the next one has its turn a minute after the last call.
- **On the way** everything is encrypted (TLS 1.3). The code holds the mark of the certificate, so no other computer can pass for yours. Every AI has a key of its own. The packets do not get past the first router: nobody outside your network reaches this, not even when your router lets them in.
- **Windows** may ask whether Python may be reached from your network. Only you can answer that. Private networks are enough.

It is new. [A test](../test/test_net.py) plays both computers with every change. Between two real computers it has not been tried yet.

## Pictures

Only in Claude Code, and through the tool server, is the answer of `pc look` the picture itself. All others get the report and the path of the picture, and open that file with their own tool for pictures.

## A job from the terminal

`pc agent NAME "a job"` starts one of these agents with a job: `claude`, `codex`, `opencode`, `hermes`, `antigravity`, `gemini`, `cursor`, `grok`, `copilot`, `goose`, `openclaw`, `devin`, `droid`, `amp`, `qwen`, `kimi`, `crush`, `pi`, `kiro`. It has to be installed. With a job it runs once, and nobody can be asked meanwhile: some then refuse whatever you have not allowed before, `pc` too (Gemini CLI, Qwen Code, Droid, Kiro, Antigravity), others do everything without a question (Goose, OpenCode, OpenClaw, Amp, Crush, Kimi Code, Pi). Without a job it opens as usual.
