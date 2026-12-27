#!/bin/bash
# build.sh OUT FROM: the installer files with their checksums filled in. FROM is where the installers will find them. Which parts there are stands in pyproject.toml
set -euo pipefail; D="$(cd "$(dirname "$0")" && pwd)"; mkdir -p "$1"; cp "$D/pyproject.toml" "$D/skill/SKILL.md" "$D/skill/steps.md" "$1/"; parts=$(grep '^py-modules' "$D/pyproject.toml" | grep -o '"pc[a-z_]*"' | tr -d '"')
sum() { (sha256sum "$1" 2>/dev/null || shasum -a 256 "$1") | cut -d' ' -f1; }
S=""; for p in $parts; do cp "$D/$p.py" "$1/"; S="$S;$p.py=$(sum "$1/$p.py")"; done
for f in pyproject.toml SKILL.md steps.md; do S="$S;$f=$(sum "$1/$f")"; done
for i in install.ps1 install.sh; do sed -e "s|__FROM__|$2|" -e "s|__SUMS__|${S#;}|" "$D/$i" > "$1/$i"; done
