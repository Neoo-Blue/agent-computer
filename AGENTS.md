# For the agent that continues this work

`pc.py` is the whole program (Python standard library, plus Pillow and Windows' own text reader through winrt). `pyproject.toml` makes it the `pc` command. `hand.m` is a small Mac helper. `skill/SKILL.md` is the guide agents read; keep it to one page. `install.ps1` installs from a release, or from this folder when run as a file. `library/` is the server of the public library (a Cloudflare Worker with a database at pc.cooli.ai), and `library/know` a daily copy of what is in it.

## Try a change
- Windows: `powershell -ExecutionPolicy Bypass -File install.ps1`, then `~\.pc\py\Scripts\python.exe test\test_real.py notepad` (also `blind`, `web`, `website`, `popup`, `shelf`). It opens real windows; do not touch the mouse meanwhile.
- Anywhere: `python test/test_rules.py` checks the rules on made-up windows: which button fits a name, what asks the person, which popups may be closed, what is kept and shared. Add a line there for every new rule. Do not try popup rules on a desktop somebody is using.
- A new version: change `VERSION` in `pc.py` and push the same number as a tag, `v0.2.0`. Computers with an older one take it within a day. The release workflow builds the files with their checksums and installs them on a clean Windows.

## Rules that came from mistakes
- "ok" from the control tool is not proof. A background click on a window that draws its own buttons reports success and does nothing, so those get the real mouse. Check the file, the control or the picture.
- In a Save window type the whole path and press return (on a Mac the name only). Writing into the outer "File name" box once saved over the old file.
- Popups: only "later" and "not now", never "Close" or "Cancel", and never a window that was open before the work, has a field to fill in, or holds what the step is looking for. An early version closed windows the person was using.
- Read a popup's whole text, from the picture if needed, before closing it. The title alone is not enough.
- Saved steps never hold positions or picture numbers, only names. Those change.
- A near match may differ by a slip in spelling, never in numbers or meaning: "Sheet1" is not almost "Sheet2", "Install" is not almost "Uninstall", and "Save" is not in "Don't save". When a list has no such entry, answer with the entries it has; an agent that only hears "failed" tries again and again.
- Never press return unless the list is really open: it would press the window's main button.
- Filling a field by name replaces what it holds, so a page that already holds text is refused.
- No `.cmd` file as the command: `cmd` cuts text at `&` and `%`.
- Nothing personal in learned steps: typed text must be a `{blank}`, and names of cells, tabs and words on a picture stay on the computer. `private()` checks it here and the library checks it again. The rules for keys (`calm`) are in both `pc.py` and `library/src/index.js`: change them together.
- No getting around CAPTCHAs, bot checks or sign-ins.

## Mac by hand
`clang -O2 -fobjc-arc hand.m -o ~/.pc/bin/hand -framework AppKit -framework Vision`, put agent-desktop 1.4.1 in `~/.pc/bin`, `uv tool install browser-use`, and a `pc` script on the PATH that runs `python3 pc.py "$@"`. The terminal needs Accessibility and Screen Recording permission.

## Not done yet
Installers for Mac and Linux. Pressing buttons on Linux without crashing LibreOffice. A home screen that asks "How can I help you?" by voice. An Android phone as one more screen. Optional stricter checks for personal information on the computer itself.
