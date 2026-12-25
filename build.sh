#!/bin/bash
# build.sh OUT FROM: the installer files with their checksums filled in. FROM is where the installer will find them.
set -euo pipefail; D="$(cd "$(dirname "$0")" && pwd)"; mkdir -p "$1"; cp "$D"/{pc,pc_go,pc_eyes,pc_hands,pc_draw,pc_web,pc_lanes,pc_show,pc_look,pc_tips,pc_system,pc_live,pc_learn,pc_play,pc_sight,pc_inside,pc_own,pc_again,pc_past,pc_board,pc_mind,pc_blocks,pc_eyes_else,pc_hands_else,pc_linux,pc_blender,pc_agents,pc_mcp}.py "$D/pyproject.toml" "$D/skill/SKILL.md" "$1/"
sum() { (sha256sum "$1" 2>/dev/null || shasum -a 256 "$1") | cut -d' ' -f1; }
S=""; for f in pc.py pc_go.py pc_eyes.py pc_hands.py pc_draw.py pc_web.py pc_lanes.py pc_show.py pc_look.py pc_tips.py pc_system.py pc_live.py pc_learn.py pc_play.py pc_sight.py pc_inside.py pc_own.py pc_again.py pc_past.py pc_board.py pc_mind.py pc_blocks.py pc_eyes_else.py pc_hands_else.py pc_linux.py pc_blender.py pc_agents.py pc_mcp.py pyproject.toml SKILL.md; do S="$S;$f=$(sum "$1/$f")"; done
sed -e "s|__FROM__|$2|" -e "s|__SUMS__|${S#;}|" "$D/install.ps1" > "$1/install.ps1"
