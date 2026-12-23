#!/bin/bash
# build.sh OUT FROM CODE: the installer files with their checksums filled in. FROM is where the installer will find them.
set -euo pipefail; D="$(cd "$(dirname "$0")" && pwd)"; mkdir -p "$1"; cp "$D/pc.py" "$1/pc.py"; cp "$D/pyproject.toml" "$1/pyproject.toml"; cp "$D/skill/SKILL.md" "$1/SKILL.md"
sum() { (sha256sum "$1" 2>/dev/null || shasum -a 256 "$1") | cut -d' ' -f1; }
sed -e "s|__FROM__|$2|" -e "s|__CODE__|$3|" -e "s|__PC_SHA__|$(sum "$1/pc.py")|" -e "s|__TOML_SHA__|$(sum "$1/pyproject.toml")|" -e "s|__SKILL_SHA__|$(sum "$1/SKILL.md")|" "$D/install.ps1" > "$1/install.ps1"
