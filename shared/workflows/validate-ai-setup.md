---
name: validate-ai-setup
description: Check that the AI layer is correctly installed in this project.
---

# Workflow: Validate AI Setup

Check that the AI layer is correctly installed in this project.

## Usage

> "validate AI setup", "check AI setup", "is the AI layer installed correctly"

## Steps

1. Run from the project root. `<half>` is `code` or `vault`, as the project's `CLAUDE.md` names it:

```bash
bash $AI_LAYER/<half>/scripts/validate-ai-setup.sh
```

2. Present the output to the user as-is.

The script checks that `AI_LAYER` is set and that the boot file names the right `AI.md`. It also checks the target's own `_AI/` files, and warns about old `_AI/` layer symlinks and a missing `AI_PREFERENCES`.

3. If any required checks fail, stop — do not proceed with other workflows until the setup is valid. Optional items (marked `!`) are safe to skip.
