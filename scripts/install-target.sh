#!/usr/bin/env bash
set -e

REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"

usage() {
  echo "Usage: bash $0 [--code|--vault] [--no-places]"
  echo ""
  echo "Run from the root of the target project. Creates:"
  echo "  _AI/local  -> $REPO_ROOT/{code|vault}"
  echo "  _AI/shared -> $REPO_ROOT/shared"
  echo "  _AI/docs   -> $REPO_ROOT/docs"
  echo "  _AI/preferences -> the preferences: path in shared/config.yml, if set"
  echo ""
  echo "It also adds the target to places: in shared/config.yml, unless"
  echo "--no-places is given (use it for throwaway installs, such as a smoke test)."
  exit 1
}

CONTEXT=""
ADD_PLACE=1
for arg in "$@"; do
  case "$arg" in
    --code)      CONTEXT="code" ;;
    --vault)     CONTEXT="vault" ;;
    --no-places) ADD_PLACE=0 ;;
    *)           usage ;;
  esac
done
[[ -n "$CONTEXT" ]] || usage

# Warn about old _AI/core symlink
if [[ -L "_AI/core" ]]; then
  echo "WARNING: _AI/core symlink found — this is the old structure."
  echo "Remove it manually after verifying the new symlinks work:"
  echo "  rm _AI/core"
  echo ""
fi

mkdir -p _AI

# Create _AI/local
if [[ -e "_AI/local" && ! -L "_AI/local" ]]; then
  echo "ERROR: _AI/local exists and is not a symlink. Remove it manually and re-run."
  exit 1
fi
ln -sfn "$REPO_ROOT/$CONTEXT" _AI/local
echo "Linked: _AI/local -> $REPO_ROOT/$CONTEXT"

# Create _AI/shared
if [[ -e "_AI/shared" && ! -L "_AI/shared" ]]; then
  echo "ERROR: _AI/shared exists and is not a symlink. Remove it manually and re-run."
  exit 1
fi
ln -sfn "$REPO_ROOT/shared" _AI/shared
echo "Linked: _AI/shared -> $REPO_ROOT/shared"

# Create _AI/docs
if [[ -e "_AI/docs" && ! -L "_AI/docs" ]]; then
  echo "ERROR: _AI/docs exists and is not a symlink. Remove it manually and re-run."
  exit 1
fi
ln -sfn "$REPO_ROOT/docs" _AI/docs
echo "Linked: _AI/docs -> $REPO_ROOT/docs"

# Read a top-level `key: value` from the machine config, with ~ expanded.
config_value() {
  local config="$REPO_ROOT/shared/config.yml"
  [[ -f "$config" ]] || return 0
  sed -n "s/^$1:[[:space:]]*//p" "$config" | head -1 | sed "s|^~|$HOME|"
}

# Create _AI/preferences from `preferences:` in the machine config
PREFERENCES="$(config_value preferences)"
if [[ -n "$PREFERENCES" ]]; then
  if [[ -e "_AI/preferences" && ! -L "_AI/preferences" ]]; then
    echo "ERROR: _AI/preferences exists and is not a symlink. Remove it manually and re-run."
    exit 1
  fi
  ln -sfn "$PREFERENCES" _AI/preferences
  echo "Linked: _AI/preferences -> $PREFERENCES"
else
  echo "Skipped: _AI/preferences (no \`preferences:\` in shared/config.yml)"
fi

# Add this target to `places:` in the machine config, if it isn't there yet
CONFIG="$REPO_ROOT/shared/config.yml"
TILDE="~"
TARGET="${PWD/#"$HOME"/$TILDE}"
if [[ "$ADD_PLACE" == 0 ]]; then
  echo "Skipped: places: in shared/config.yml (--no-places)"
elif [[ -f "$CONFIG" ]] && grep -q "^places:" "$CONFIG"; then
  if ! awk '/^places:/ { p = 1; next } p && !/^  / { p = 0 } p' "$CONFIG" | grep -qF "  $TARGET:"; then
    # Insert after the last places: entry
    python3 - "$CONFIG" "$TARGET" <<'PY'
import sys
path, target = sys.argv[1], sys.argv[2]
lines = open(path).read().split('\n')
start = lines.index('places:')
end = start + 1
while end < len(lines) and lines[end].startswith('  '):
    end += 1
lines.insert(end, f'  {target}: TODO describe what this holds')
open(path, 'w').write('\n'.join(lines))
PY
    echo "Added: $TARGET to places: in shared/config.yml. Fill in its description."
  fi
fi

echo ""
echo "Done. Next steps:"
echo "  1. Create or update your CLAUDE.md to include:"
echo "     See \`_AI/local/AI.md\` for project context and available workflows."
if [[ "$CONTEXT" == "code" ]]; then
  echo "  2. Create _AI/OVERVIEW.md — project description, architecture, key files, anti-patterns."
  echo "  3. Create _AI/VALIDATION.md — commands to run at each validation gate."
  echo "  4. Set up _AI/delivery — a symlink into your vault or a gitignored folder (see code/README.md)."
else
  echo "  2. Create _AI/GOALS.md — vault purpose and focus areas."
fi
