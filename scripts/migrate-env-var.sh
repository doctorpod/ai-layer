#!/usr/bin/env bash
# One-off: move every target in places: from the four _AI/ layer symlinks to AI_LAYER.
# For each target with an _AI/local link it removes the four layer links, rewrites
# the boot line in CLAUDE.md to name the half, and relinks a copied pre-commit hook.
# Usage: bash scripts/migrate-env-var.sh [--dry-run]
set -e

REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
CONFIG="$REPO_ROOT/shared/config.yml"
HOOK_SRC="$REPO_ROOT/vault/scripts/pre-commit-sensitivity-check.sh"
DRY=0
[[ "$1" == "--dry-run" ]] && DRY=1

do_it() {  # print a change, and make it unless --dry-run
  echo "    $1"
  [[ "$DRY" == 1 ]] || eval "$2"
}

awk '/^places:/ { p = 1; next } p && !/^  / { p = 0 } p { sub(/^  /, ""); sub(/:.*/, ""); print }' "$CONFIG" |
while IFS= read -r place; do
  dir="${place/#\~/$HOME}"
  if [[ ! -L "$dir/_AI/local" ]]; then
    echo "Skip: $place (no _AI/local link)"
    continue
  fi
  half="$(basename "$(readlink "$dir/_AI/local")")"
  if [[ "$half" != "code" && "$half" != "vault" ]]; then
    echo "Skip: $place (_AI/local points at '$half', not code or vault)"
    continue
  fi
  echo "Target: $place ($half)"
  for l in local shared docs preferences; do
    [[ -L "$dir/_AI/$l" ]] && do_it "remove link _AI/$l" "rm \"\$dir/_AI/$l\""
  done

  boot="Everything starts at \$AI_LAYER/$half/AI.md"
  if [[ ! -f "$dir/CLAUDE.md" ]]; then
    echo "    no CLAUDE.md: add the line '$boot' if this target should boot into the layer"
  elif grep -qE '_AI/local|See  for' "$dir/CLAUDE.md"; then
    do_it "CLAUDE.md: replace '$(grep -m1 -E '_AI/local|See  for' "$dir/CLAUDE.md")' with '$boot'" \
      "BOOT=\"\$boot\" perl -i -pe 'if (/_AI\\/local|See  for/) { \$_ = \"\$ENV{BOOT}\\n\" }' \"\$dir/CLAUDE.md\""
  else
    echo "    CLAUDE.md has no old boot line: check it holds '$boot'"
  fi

  hook="$dir/.git/hooks/pre-commit"
  if [[ -f "$hook" && ! -L "$hook" ]] && grep -qF "_AI/local/scripts/sensitive-patterns.conf" "$hook"; then
    do_it "relink the copied pre-commit hook to the layer" "ln -sf \"\$HOOK_SRC\" \"\$hook\""
  fi
done
