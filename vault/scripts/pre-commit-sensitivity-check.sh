#!/bin/bash
# pre-commit-sensitivity-check.sh
# Git pre-commit hook. Scans staged markdown files for sensitive content.
# Patterns are loaded from sensitive-patterns.conf beside this script in the layer.
# Blocks the commit if potential issues are found.
#
# Installation (run once from vault root), as a link so layer updates reach the hook:
#   ln -sf "$AI_LAYER/vault/scripts/pre-commit-sensitivity-check.sh" .git/hooks/pre-commit

# Git runs the hook as .git/hooks/pre-commit, so $0 alone does not point into the layer.
# Follow the link to the layer file first. A copied hook has no link to follow, so it
# falls back to $AI_LAYER, which git inherits from the shell that ran it.
SELF="$0"
[ -L "$SELF" ] && SELF="$(readlink "$SELF")"
PATTERNS_FILE="$(cd "$(dirname "$SELF")" && pwd)/sensitive-patterns.conf"
[ -f "$PATTERNS_FILE" ] || PATTERNS_FILE="${AI_LAYER:-}/vault/scripts/sensitive-patterns.conf"

if [ ! -f "$PATTERNS_FILE" ]; then
    echo "Warning: sensitivity patterns file not found at $PATTERNS_FILE — skipping check."
    exit 0
fi

# Build combined pattern from conf file
PATTERN=$(grep -v '^\s*#' "$PATTERNS_FILE" | grep -v '^\s*$' | tr '\n' '|' | sed 's/|$//')

if [ -z "$PATTERN" ]; then
    exit 0
fi

FOUND=0

# Null-separated so paths with spaces are scanned as whole filenames
while IFS= read -r -d '' file; do
    [[ "$file" == *.md ]] || continue
    [[ "$file" == *.excalidraw.md ]] && continue
    # Skip _AI/ folder (config files, not content)
    [[ "$file" == _AI/* ]] && continue

    result=$(grep -i -n -E "$PATTERN" "$file" 2>/dev/null | grep -iv 'noscan')

    if [ -n "$result" ]; then
        echo "⚠️  Possible sensitive content in: $file"
        echo "$result"
        echo ""
        FOUND=1
    fi
done < <(git diff --cached --name-only -z --diff-filter=ACM)

if [ "$FOUND" -eq 1 ]; then
    echo "Commit blocked — review the above, edit the files, re-stage, then commit again."
    echo "To update the pattern list, edit $PATTERNS_FILE."
    exit 1
fi

exit 0
