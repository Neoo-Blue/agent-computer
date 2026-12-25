#!/bin/sh
# Sets up pc on Linux and macOS: lets an AI agent on this computer use its programs. Everything goes into ~/.pc, and the command into ~/.local/bin
# Remove it again: pc agents off (takes the guide away from your agents), pc sleep, then delete ~/.pc and ~/.local/bin/pc
set -eu
from='__FROM__'; sums='__SUMS__'
root="$HOME/.pc"; bin="$root/bin"; app="$root/app"; py="$root/py/bin/python"; log="$root/install.log"; here="$HOME/.local/bin"
stop() { printf '%s\n' "$*" >&2; exit 1; }
load() { if [ -f "$1" ]; then cp "$1" "$2"; elif command -v curl >/dev/null; then curl -fsSL --retry 3 -o "$2" "$1"; elif command -v wget >/dev/null; then wget -q -O "$2" "$1"; else stop 'This needs curl or wget.'; fi; }
sum() { { sha256sum "$1" 2>/dev/null || shasum -a 256 "$1"; } | cut -d' ' -f1; }
get() { load "$1" "$3" || stop "$1 could not be loaded."; [ -z "$2" ] || [ "$(sum "$3")" = "$2" ] || { rm -f "$3"; stop "The download of $1 is not the expected file. Nothing was installed from it."; }; }
run() { "$@" >> "$log" 2>&1 || { tail -n 15 "$log" >&2; stop "This has failed: $*"; }; }
main() {  # read to its end before any of it is done: a download that breaks off does nothing
  [ -z "${SUDO_USER:-}" ] || stop 'Run this as yourself, without sudo: it is for your own desktop.'
  case "$(uname -s) $(uname -m)" in
    'Linux x86_64') cpu=x86_64-unknown-linux-gnu; sha=5ef099434875a9c9178db4c6d058b829f9b0619aaf9258ee38dec848acc216b9 ;;
    'Linux aarch64' | 'Linux arm64') cpu=aarch64-unknown-linux-gnu; sha=8c02faed8eca1fba99194a9ee56c4795ff78d894bb28559cc2898257d7a88fef ;;
    'Darwin arm64') cpu=aarch64-apple-darwin; sha=9f29a3f22aff771cb5695eb5e3f77e359177e6d09ea0278b0aa3928ec6b63fb1 ;;
    'Darwin x86_64') cpu=x86_64-apple-darwin; sha=07fdb9ee2c47f75a690aa112499a47795d16f4d4c6003e1fb039d129a7f75f45
      [ "$(sysctl -n sysctl.proc_translated 2>/dev/null)" != 1 ] || { cpu=aarch64-apple-darwin; sha=9f29a3f22aff771cb5695eb5e3f77e359177e6d09ea0278b0aa3928ec6b63fb1; } ;;  # a terminal that runs translated
    *) stop "pc runs on Linux and macOS with a 64 bit Intel, AMD or ARM processor, not on $(uname -sm). For Windows there is install.ps1." ;;
  esac
  case "$(ldd --version 2>&1 || true)" in *musl*) stop 'This Linux is built on musl, for which the part that reads pictures does not exist.' ;; esac
  # Python, its packages and the downloads stay inside .pc, and packages are taken as they were on this day
  export UV_PYTHON_INSTALL_DIR="$root/python" UV_TOOL_DIR="$root/tools" UV_TOOL_BIN_DIR="$bin" UV_CACHE_DIR="$root/cache" UV_PYTHON_PREFERENCE=only-managed UV_NO_CONFIG=1 UV_EXCLUDE_NEWER=2026-12-23T00:00:00Z
  have="uv 0.14.0, packages of $UV_EXCLUDE_NEWER"; mkdir -p "$bin" "$here"; : > "$log"
  if [ ! -x "$py" ] || [ "$(cat "$root/tools.txt" 2>/dev/null)" != "$have" ]; then  # an update mostly changes pc alone
    echo '1/3 tools'; rm -rf "$root/new"; mkdir "$root/new"
    get "https://github.com/astral-sh/uv/releases/download/0.14.0/uv-$cpu.tar.gz" "$sha" "$root/new/uv.tgz"; tar -xzf "$root/new/uv.tgz" -C "$root/new"; mv -f "$root/new/uv-$cpu/uv" "$bin/uv"; rm -rf "$root/new"
  fi
  echo '2/3 the pc command and its guide'
  rm -rf "$app"; mkdir "$app"
  case "$from" in
    __*) d=$(cd "$(dirname "$0")" && pwd); [ -f "$d/pc_go.py" ] || stop 'Run it from a copy of the repository: sh agent-computer/install.sh'; cp "$d"/pc*.py "$d/pyproject.toml" "$d/skill/SKILL.md" "$app/" ;;
    *) for f in $(echo "$sums" | tr ';' ' '); do get "$from/${f%%=*}" "${f#*=}" "$app/${f%%=*}"; done ;;
  esac
  [ -x "$py" ] || run "$bin/uv" venv --python 3.12 "$root/py"
  echo 'opencv-python; sys_platform == "never"' > "$app/instead.txt"; [ "$(uname -s)" = Darwin ] && eyes='' || eyes=opencv-python-headless  # the twin without windows of its own needs nothing from the system
  run "$bin/uv" pip install --python "$py" --override "$app/instead.txt" --reinstall-package agent-computer "$app" $eyes
  echo "$have" > "$root/tools.txt"; rm -rf "$root/cache"
  ln -sf "$root/py/bin/pc" "$bin/pc"; other=''; [ -n "${PC_UPDATE:-}" ] || [ "$(uname -s)" = Darwin ] || needs
  if [ -e "$here/pc" ] && [ "$(readlink "$here/pc" || true)" != "$bin/pc" ]; then other="There is another program called pc: $here/pc. It was left alone; this one is $bin/pc"; else ln -sf "$bin/pc" "$here/pc"; fi
  said=$("$bin/pc" agents 2>&1) || stop "The guide could not be put in its place: $said"  # where each agent on this computer looks for guides
  [ -z "${PC_UPDATE:-}" ] || return 0
  case ":$PATH:" in *":$here:"*) new='' ;; *) paths; new='Open a NEW terminal, start' ;; esac
  echo '3/3 check'; "$bin/pc" check || true
  printf '\n%s\n\n%s\n  %s\n' "$said" "Ready. ${new:-Start} your agent, and say for example:" "Use this computer: open a text editor, write a shopping list and save it to my Documents."
  [ -z "$other" ] || printf '\n%s\n' "$other"
}
paths() {  # the shells of this person find pc
  line='export PATH="$HOME/.local/bin:$PATH"  # for pc'
  case "${SHELL:-}" in */zsh) touch "${ZDOTDIR:-$HOME}/.zshrc" ;; */bash) [ "$(uname -s)" = Darwin ] && touch "$HOME/.bash_profile" || touch "$HOME/.bashrc" ;; */fish) mkdir -p "$HOME/.config/fish/conf.d"; echo 'fish_add_path ~/.local/bin  # for pc' > "$HOME/.config/fish/conf.d/pc.fish" ;; esac
  for f in "${ZDOTDIR:-$HOME}/.zshrc" "$HOME/.bashrc" "$HOME/.bash_profile" "$HOME/.profile"; do if [ -f "$f" ] && ! grep -q '\.local/bin' "$f"; then printf '\n%s\n' "$line" >> "$f"; echo "  $f: $here is on the PATH now"; fi; done
}
needs() {  # what pc stands on in Linux, and most desktops have already
  lacks=''; lib() { "$py" -c "import ctypes; ctypes.CDLL('$1')" 2>/dev/null; }
  [ -e /usr/share/dbus-1/services/org.a11y.Bus.service ] || lacks="$lacks at-spi2-core"
  lib libXtst.so.6 || lacks="$lacks xtst"; lib libXcomposite.so.1 || lacks="$lacks xcomposite"
  if lib libgtk-x11-2.0.so.0 && ! ls /usr/lib/gtk-2.0/modules/libatk-bridge.so /usr/lib64/gtk-2.0/modules/libatk-bridge.so /usr/lib/*/gtk-2.0/modules/libatk-bridge.so 2>/dev/null | grep -q .; then lacks="$lacks gtk2"; fi
  if [ -n "$lacks" ]; then
    if command -v apt-get >/dev/null; then how='apt-get install -y'; names='xtst=libxtst6 xcomposite=libxcomposite1 gtk2=libatk-adaptor'
    elif command -v dnf >/dev/null; then how='dnf install -y'; names='xtst=libXtst xcomposite=libXcomposite gtk2=at-spi2-atk'
    elif command -v pacman >/dev/null; then how='pacman -S --noconfirm --needed'; names='xtst=libxtst xcomposite=libxcomposite gtk2=at-spi2-core'
    elif command -v zypper >/dev/null; then how='zypper install -y'; names='xtst=libXtst6 xcomposite=libXcomposite1 gtk2=at-spi2-atk-gtk2'
    else how=''; names=''; fi
    want=''; for x in $lacks; do y=$x; for n in $names; do [ "${n%%=*}" != "$x" ] || y=${n#*=}; done; want="$want $y"; done
    [ -z "$how" ] || want=" sudo $how$want"
    if [ -n "$how" ] && { [ "$(id -u)" = 0 ] || sudo -n true 2>/dev/null; }; then echo " $want"; [ "$(id -u)" != 0 ] || want="${want# sudo}"; run $want
    else printf '\nSome packages of your system are still missing. Install them, then log in again:\n %s\n\n' "$want"; fi
  fi
  if [ "${XDG_SESSION_TYPE:-}" = wayland ]; then printf '\nThis desktop runs on Wayland, where pc sees only the programs that still use X. To let it see all of them, log in to a session on X11: the login screen lists it as "Xorg" or "X11", or install one, for example Xfce.\n\n'; fi
}
main "$@"
