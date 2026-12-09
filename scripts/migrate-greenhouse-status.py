#!/usr/bin/env python3
"""One-off: move greenhouse entries to categories: and status: frontmatter.

Usage (from anywhere):
    python3 migrate-greenhouse-status.py [--dry-run] [--config PATH] [place ...]

With no place, it works through every place in the config's `places:`. In each
place's _greenhouse/ it gives every entry the fields in greenhouse.md's Note
format:
  - categories: ["[[Greenhouse]]"], unless the entry has categories already
    (an entry whose categories leave out Greenhouse is listed, not changed)
  - status: resolved, if the entry has an old "> **Resolved** ..." blockquote.
    The blockquote is removed and its text moves to a "## Resolved" section at
    the end of the body.
  - status: parked otherwise, unless the entry has a status already
It prints each change, and makes it unless --dry-run. A second run finds
nothing to do. Delete this script once every place is migrated.
"""
import argparse, re, sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "vault" / "scripts"))
from vaultyaml import load_config, parse_yaml, set_field, split_frontmatter  # noqa: E402

CATEGORY = '["[[Greenhouse]]"]'
OLD = re.compile(r"^> \*\*Resolved\*\*[ \t]*")


def lift_blockquote(body):
    """(body without the old Resolved blockquote, its text), or (body, None) if there's none."""
    lines = body.splitlines(keepends=True)
    start = next((i for i, l in enumerate(lines) if OLD.match(l)), None)
    if start is None:
        return body, None
    end = start
    while end < len(lines) and lines[end].startswith(">"):
        end += 1
    text = " ".join(l[1:].strip() for l in lines[start:end])
    text = OLD.sub("", "> " + text).strip()
    text = text[:1].upper() + text[1:]
    while end < len(lines) and not lines[end].strip():
        end += 1  # the blank lines after it
    return "".join(lines[:start] + lines[end:]), text


def migrate(path):
    """(the entry's new text, a list of its changes). No changes means it's migrated already."""
    text = path.read_text(encoding="utf-8")
    raw, body = split_frontmatter(text)
    fm = parse_yaml(raw) if raw is not None else {}
    changes = []
    new_body, why = lift_blockquote(body)
    if why is not None:
        head = text[:len(text) - len(body)]
        text = head + ("\n" if head else "") + new_body.lstrip("\n").rstrip("\n") + "\n\n## Resolved\n\n" + why + "\n"
        text = set_field(text, "status", "resolved")
        changes.append("status: resolved, blockquote moved to ## Resolved")
    elif not fm.get("status"):
        text = set_field(text, "status", "parked")
        changes.append("status: parked")
    cats = fm.get("categories")
    if not cats:
        # categories first, so a new frontmatter reads in the order greenhouse.md gives
        raw2, body2 = split_frontmatter(text)
        lines = raw2.strip("\n").splitlines()
        text = "---\ncategories: %s\n%s\n---%s" % (CATEGORY, "\n".join(lines), body2)
        changes.append("categories: [[Greenhouse]]")
    elif "Greenhouse" not in str(cats):
        changes.append("CHECK: categories leave out [[Greenhouse]]; not changed")
    return text, changes


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("places", nargs="*", help="folders holding a _greenhouse/ (default: every place in the config)")
    ap.add_argument("--dry-run", action="store_true", help="print the changes without making them")
    ap.add_argument("--config", type=Path, default=REPO_ROOT / "shared" / "config.yml")
    a = ap.parse_args(argv)
    places = a.places
    if not places:
        config = load_config(a.config) or {}
        places = [str(k) for k in (config.get("places") or {})]
    for place in places:
        folder = Path(place).expanduser() / "_greenhouse"
        if not folder.is_dir():
            continue
        print("Place: %s" % place)
        for path in sorted(folder.glob("*.md")):
            text, changes = migrate(path)
            if not changes:
                continue
            print("    %s: %s" % (path.name, "; ".join(changes)))
            if not a.dry_run and not all(c.startswith("CHECK") for c in changes):
                path.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
