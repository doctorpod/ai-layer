"""Find the target (vault or repo) the session is working in.

The layer's scripts live in $AI_LAYER, not inside the target, so they cannot
walk up from their own file: that would find ai-layer's CLAUDE.md. They walk up
from the working directory instead, which is always inside the target.
"""
from pathlib import Path


def find_target_root():
    """Return the first folder at or above the working directory that holds CLAUDE.md."""
    cwd = Path.cwd()
    for d in (cwd, *cwd.parents):
        if (d / "CLAUDE.md").exists():
            return d
    raise RuntimeError(f"Could not find the target root: no CLAUDE.md at or above {cwd}")
