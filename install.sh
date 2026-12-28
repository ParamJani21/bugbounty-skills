#!/usr/bin/env bash
# Link the central skills into each agent's skills folder. Usage: install.sh [--uninstall]
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)/skills"

# Every finished skill in skills/. book-to-skill is only the maker, so it is not linked.
SKILLS=()
for f in "$ROOT"/*/SKILL.md; do
  SKILLS+=("$(basename "$(dirname "$f")")")
done

# Add one line here for a new agent.
DIRS=(
  "$HOME/.agents/skills"
  "$HOME/.claude/skills"
  "$HOME/.codex/skills"
  "$HOME/.pi/agent/skills"
  "$HOME/.gemini/config/skills"
)

mode="${1:-install}"
case "$mode" in install|--uninstall) ;; *) echo "Usage: $0 [--uninstall]" >&2; exit 2 ;; esac
status=0
for name in "${SKILLS[@]}"; do
  src="$ROOT/$name"
  [[ -f "$src/SKILL.md" ]] || { echo "Missing $src/SKILL.md" >&2; status=1; continue; }
  for dir in "${DIRS[@]}"; do
    link="$dir/$name"
    if [[ -L "$link" && "$(readlink "$link")" == "$src" ]]; then
      if [[ "$mode" == --uninstall ]]; then rm -- "$link"; echo "removed  $link"; else echo "ok       $link"; fi
    elif [[ -e "$link" || -L "$link" ]]; then
      echo "SKIPPED  $link (exists and is not ours)" >&2; status=1
    elif [[ "$mode" == install ]]; then
      if [[ -d "$dir" ]]; then ln -s -- "$src" "$link"; echo "linked   $link"
      else echo "skipped  $dir (agent folder not found)"; fi
    fi
  done
done
exit "$status"
