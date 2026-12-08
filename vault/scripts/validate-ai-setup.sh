#!/usr/bin/env bash

# Run from the root of the vault.

PASS="✓"
FAIL="✗"
WARN="!"
errors=0
warnings=0

check() {
  local label="$1"
  local result="$2"
  local fix="$3"
  if [ "$result" = "ok" ]; then
    echo "  $PASS $label"
  else
    echo "  $FAIL $label"
    echo "    → $fix"
    errors=$((errors + 1))
  fi
}

warn() {
  local label="$1"
  local result="$2"
  local note="$3"
  if [ "$result" = "ok" ]; then
    echo "  $PASS $label"
  else
    echo "  $WARN $label (optional)"
    echo "    → $note"
    warnings=$((warnings + 1))
  fi
}

echo ""
echo "AI layer setup check"
echo "--------------------"

# The layer, found from this script's own location
LAYER="$(cd "$(dirname "$0")/../.." && pwd)"
CONFIG="$LAYER/shared/config.yml"

# Layer variables (set once per machine in ~/.zshenv)
[ -n "$AI_LAYER" ] && r="ok" || r="fail"
check "AI_LAYER is set" "$r" "Add to ~/.zshenv: export AI_LAYER=\"\$HOME/Dev/ai-layer\", then open a new shell"

[ -n "$AI_LAYER" ] && [ -f "$AI_LAYER/vault/AI.md" ] && r="ok" || r="fail"
check "\$AI_LAYER/vault/AI.md exists" "$r" "Point AI_LAYER in ~/.zshenv at the ai-layer repo"

old=""
for l in local shared docs preferences; do [ -L "_AI/$l" ] && old="$old _AI/$l"; done
[ -z "$old" ] && r="ok" || r="missing"
warn "No old _AI/ layer symlinks" "$r" "The layer is found through AI_LAYER now. Remove:$old"

# Required directories
[ -d "_AI/chats" ] && r="ok" || r="fail"
check "_AI/chats/ directory exists" "$r" "Run: mkdir -p _AI/chats"

[ -d "_AI/logs" ] && r="ok" || r="fail"
check "_AI/logs/ directory exists" "$r" "Run: mkdir -p _AI/logs"

# GOALS.md
[ -f "_AI/GOALS.md" ] && r="ok" || r="fail"
check "_AI/GOALS.md exists" "$r" "Create _AI/GOALS.md describing the goals and focus areas for this vault"

# CONVENTIONS.md (optional)
[ -f "_AI/CONVENTIONS.md" ] && r="ok" || r="missing"
warn "_AI/CONVENTIONS.md exists" "$r" "Create _AI/CONVENTIONS.md to document vault-specific operating conventions"

# AI boot file
boot_found=""
boot_wired=""
for f in CLAUDE.md AGENTS.md .cursorrules; do
  if [ -f "$f" ]; then
    boot_found="$f"
    grep -qF '$AI_LAYER/vault/AI.md' "$f" && boot_wired="ok"
    break
  fi
done

[ -n "$boot_found" ] && r="ok" || r="fail"
check "AI boot file exists (CLAUDE.md / AGENTS.md / .cursorrules)" "$r" "Create a boot file (e.g. CLAUDE.md) containing: Everything starts at \$AI_LAYER/vault/AI.md"

if [ -n "$boot_found" ]; then
  [ -n "$boot_wired" ] && r="ok" || r="fail"
  check "$boot_found names \$AI_LAYER/vault/AI.md" "$r" "Add the line: Everything starts at \$AI_LAYER/vault/AI.md"
fi

# Pre-commit sensitivity hook
hook=".git/hooks/pre-commit"
if [ -f "$hook" ] && [ -x "$hook" ]; then
  r="ok"
else
  r="fail"
fi
check "Pre-commit sensitivity hook installed" "$r" "Run: ln -sf \"\$AI_LAYER/vault/scripts/pre-commit-sensitivity-check.sh\" .git/hooks/pre-commit"

# AI_PREFERENCES and places: (optional)
[ -n "$AI_PREFERENCES" ] && [ -d "$AI_PREFERENCES" ] && r="ok" || r="missing"
warn "AI_PREFERENCES is set to a folder" "$r" "Add to ~/.zshenv: export AI_PREFERENCES=\"\$HOME/Dev/ai-preferences\", then open a new shell"

if [ -f "$CONFIG" ]; then
  here="${PWD/#"$HOME"/$(printf '~')}"
  awk '/^places:/ { p = 1; next } p && !/^  / { p = 0 } p' "$CONFIG" | grep -qF "  $here:" && r="ok" || r="missing"
  warn "This target is listed in places:" "$r" "Add '  $here: <what it holds>' under places: in $CONFIG"
fi

# heartbeat config (only when this machine has a config)
if [ -f "$CONFIG" ]; then
  while IFS= read -r problem; do
    [ -n "$problem" ] || continue
    warn "heartbeat config — $problem" "problem" "Fix the heartbeat: entry in $CONFIG (example in $LAYER/shared/config.example.yml)"
  done <<EOF
$(python3 "$LAYER/vault/scripts/heartbeat.py" --check-config --config "$CONFIG" 2>&1)
EOF
fi

# Verdict
echo ""
if [ "$errors" -eq 0 ] && [ "$warnings" -eq 0 ]; then
  echo "All checks passed — AI layer is correctly installed."
elif [ "$errors" -eq 0 ]; then
  echo "Required checks passed. $warnings optional item(s) not set up (see ! above)."
else
  echo "$errors issue(s) found — fix the above before using AI workflows."
  [ "$warnings" -gt 0 ] && echo "$warnings optional item(s) also not set up (see ! above)."
fi
echo ""

exit $errors
