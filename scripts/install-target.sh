#!/usr/bin/env bash
set -e

REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"

usage() {
  echo "Usage: bash $0 [--code|--vault] [--no-places]"
  echo ""
  echo "Run from the root of the target project. It:"
  echo "  - checks that AI_LAYER and AI_PREFERENCES are set (see ~/.zshenv)"
  echo "  - creates _AI/ for the target's own files"
  echo "  - writes the boot line into CLAUDE.md, if there is no CLAUDE.md yet"
  echo "  - adds the target to places: in shared/config.yml, unless --no-places"
  echo "    is given (use it for throwaway installs, such as a smoke test)"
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

# The layer is found through two variables, set once per machine in ~/.zshenv.
if [[ -z "$AI_LAYER" || -z "$AI_PREFERENCES" ]]; then
  echo "ERROR: AI_LAYER and AI_PREFERENCES must both be set. Add these lines to ~/.zshenv,"
  echo "then open a new shell and re-run:"
  echo "  export AI_LAYER=\"\$HOME/Dev/ai-layer\""
  echo "  export AI_PREFERENCES=\"\$HOME/Dev/ai-preferences\""
  exit 1
fi

mkdir -p _AI

# The boot line names the layer half, so the session reads the right AI.md.
BOOT_LINE="Everything starts at \$AI_LAYER/$CONTEXT/AI.md"
if [[ -e "CLAUDE.md" ]]; then
  echo "Kept: CLAUDE.md exists. Make sure it holds this line:"
  echo "  $BOOT_LINE"
else
  echo "$BOOT_LINE" > CLAUDE.md
  echo "Wrote: CLAUDE.md"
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
if [[ "$CONTEXT" == "code" ]]; then
  echo "  1. Create _AI/OVERVIEW.md — project description, architecture, key files, anti-patterns."
  echo "  2. Create _AI/VALIDATION.md — commands to run at each validation gate."
  echo "  3. Set up _AI/delivery — a symlink into your vault or a gitignored folder (see \$AI_LAYER/code/README.md)."
else
  echo "  1. Create _AI/GOALS.md — vault purpose and focus areas."
fi
