#!/usr/bin/env bash
set -e

REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SKILLS_DEST="$HOME/.claude/skills"

mkdir -p "$SKILLS_DEST"

# Collect code and vault workflow names (space-padded for whole-word matching)
code_names=""
for src in "$REPO_ROOT/code/workflows"/*.md; do
  [[ -e "$src" ]] || continue
  code_names="$code_names $(basename "$src" .md) "
done

vault_names=""
for src in "$REPO_ROOT/vault/workflows"/*.md; do
  [[ -e "$src" ]] || continue
  vault_names="$vault_names $(basename "$src" .md) "
done

# Error on any name that appears in both code and vault
for src in "$REPO_ROOT/vault/workflows"/*.md; do
  [[ -e "$src" ]] || continue
  name=$(basename "$src" .md)
  if [[ "$code_names" == *" $name "* ]]; then
    echo "ERROR: workflow name collision — '$name' exists in both code/workflows/ and vault/workflows/"
    echo "Move it to shared/workflows/ if it's context-independent, or rename one copy."
    exit 1
  fi
done

# Write a skill stub file, embedding name/description from the workflow's front matter
write_skill() {
  local name="$1"
  local src="$2"
  local stub="$3"

  local description
  description=$(awk '/^---/{if(++c==1)next; if(c==2)exit} c==1 && /^description:/{sub(/^description: */, ""); print}' "$src")

  mkdir -p "$SKILLS_DEST/$name"
  rm -f "$SKILLS_DEST/$name/SKILL.md"

  if [[ -n "$description" ]]; then
    printf -- '---\nname: %s\ndescription: %s\n---\n\n%s\n' \
      "$name" "$description" "$stub" > "$SKILLS_DEST/$name/SKILL.md"
  else
    printf '%s\n' "$stub" > "$SKILLS_DEST/$name/SKILL.md"
  fi

  installed_names="$installed_names $name "
  echo "Synced: $name"
}

installed_names=""

for src in "$REPO_ROOT/code/workflows"/*.md; do
  [[ -e "$src" ]] || continue
  name=$(basename "$src" .md)
  write_skill "$name" "$src" "Read and follow \`$REPO_ROOT/code/workflows/$name.md\`."
done

for src in "$REPO_ROOT/vault/workflows"/*.md; do
  [[ -e "$src" ]] || continue
  name=$(basename "$src" .md)
  write_skill "$name" "$src" "Read and follow \`$REPO_ROOT/vault/workflows/$name.md\`."
done

for src in "$REPO_ROOT/shared/workflows"/*.md; do
  [[ -e "$src" ]] || continue
  name=$(basename "$src" .md)
  write_skill "$name" "$src" "Read and follow \`$REPO_ROOT/shared/workflows/$name.md\`."
done

# Remove stale skills: SKILL.md references our paths but name not in current install set
for dir in "$SKILLS_DEST"/*/; do
  name=$(basename "$dir")
  skill_file="$dir/SKILL.md"
  [[ -f "$skill_file" ]] || continue
  if grep -qF "$REPO_ROOT/" "$skill_file" 2>/dev/null; then
    if [[ "$installed_names" != *" $name "* ]]; then
      rm -rf "$dir"
      echo "Removed: $name"
    fi
  fi
done

# Global instruction file: a stub that loads the owner's reading rules from the
# preferences repo (AI_PREFERENCES, set in ~/.zshenv). The source stays in
# that repo; this file is only ever an installed pointer, so it's overwritten
# only when it is one of ours. The harness does not expand variables in an
# import, so the stub holds the path itself, with ~ for the home folder.
GLOBAL_STUB="$HOME/.claude/CLAUDE.md"
STUB_MARK="<!-- Installed by ai-layer/scripts/install-skills.sh. Edit the source it loads, not this file. -->"
TILDE="~"
PREFERENCES="${AI_PREFERENCES/#"$HOME"/$TILDE}"
if [[ -z "$PREFERENCES" ]]; then
  echo "Skipped: $GLOBAL_STUB (AI_PREFERENCES is not set; see ~/.zshenv)"
elif [[ -f "$GLOBAL_STUB" ]] && ! grep -qF "$STUB_MARK" "$GLOBAL_STUB"; then
  echo "Skipped: $GLOBAL_STUB exists and wasn't written by this script. Add this line to it by hand:"
  echo "  @$PREFERENCES/READING.md"
else
  printf '%s\n@%s/READING.md\n' "$STUB_MARK" "$PREFERENCES" > "$GLOBAL_STUB"
  echo "Synced: $GLOBAL_STUB"
fi
