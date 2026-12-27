#!/bin/bash
# test_install.sh [INSTALLER]: what somebody new does: the installer, a new terminal, and a first job that ends with a file. INSTALLER: install.sh, or its address. Without a screen (in Linux) it makes one of its own, with xvfb, xfwm4 and mousepad
set -euo pipefail; it="${1:-$(cd "$(dirname "$0")/.." && pwd)/install.sh}"
if [ "$(uname -s)" = Linux ] && [ -z "${DISPLAY:-}" ]; then
  export DISPLAY=:93 XDG_SESSION_TYPE=x11; Xvfb :93 -screen 0 1280x800x24 > /dev/null 2>&1 & sleep 2
  exec dbus-run-session -- bash -c 'xfwm4 > /dev/null 2>&1 & sleep 2; exec bash "$@"' - "$0" "$it"
fi
case "$it" in http*) curl -fsSL "$it" | sh ;; *) sh "$it" ;; esac
export PATH="$HOME/.local/bin:$PATH"; command -v pc; cd "$(mktemp -d)"; file="$PWD/list.txt"
pc check | tee check.txt; ! grep 'NOT working' check.txt | grep -v '^browser'
if [ "$(uname -s)" = Darwin ]; then app=TextEdit; else app=mousepad; fi
s=$SECONDS; pc open "$app"; pc type "$app" 'milk, eggs and AT&T 100%'; pc wait "$app" 'AT&T 100%'
echo "$((SECONDS - s)) s until it was opened, learned and written into"
if [ "$app" = mousepad ]; then pc click mousepad 'File > Save As..'; pc type 'Save As' "$file"; pc key 'Save As' enter; for i in 1 2 3 4 5 6 7 8 9 10; do [ -s "$file" ] && break; sleep .5; done; cat "$file"; grep -q 'milk, eggs and AT&T 100%' "$file"; fi
pc close "$app" discard; pc agents; test -f "$HOME/.agents/skills/use-this-computer/SKILL.md"; pc guide > guide.txt; grep -q '^## Steps' guide.txt
PC_UPDATE=1 sh -c 'case "$1" in http*) curl -fsSL "$1" | sh ;; *) sh "$1" ;; esac' - "$it"; pc see; echo 'all right'
