#!/usr/bin/env bash
set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
target_dir="${1:-$HOME/.gemini/config/skills/codex-designer}"

mkdir -p "$target_dir/scripts" "$target_dir/references" "$target_dir/examples"
cp "$repo_root/SKILL.md" "$target_dir/SKILL.md"
cp "$repo_root/references/"* "$target_dir/references/"
cp "$repo_root/examples/"* "$target_dir/examples/"
cp "$repo_root/scripts/codex_designer.py" "$target_dir/scripts/codex_designer.py"
cp "$repo_root/scripts/design_prompts.py" "$target_dir/scripts/design_prompts.py"
cp "$repo_root/scripts/codex-designer" "$target_dir/scripts/codex-designer"
chmod +x "$target_dir/scripts/codex-designer" "$target_dir/scripts/codex_designer.py"

echo "installed_skill=$target_dir"
python3 "$target_dir/scripts/codex_designer.py" doctor
