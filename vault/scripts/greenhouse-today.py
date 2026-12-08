#!/usr/bin/env python3
"""Pick a vault's greenhouse entry for today, and record the owner's answer to it. No AI involved.

Usage (from anywhere):
    python3 greenhouse-today.py <vault> [--now YYYY-MM-DD] [--config PATH]
    python3 greenhouse-today.py keep|important|drop <entry> [--now YYYY-MM-DD]

heartbeat runs it at the end of its report, so one parked idea a day comes back
into view and the owner can rank it with one word, or ignore it.

Entries
  Every .md file in the vault's own _greenhouse/ and in the _greenhouse/ of
  each code base in its heartbeat entry's `repos:` (folder names looked up in
  `places:`; see heartbeat.py). An entry with a line starting "> **Resolved**"
  (greenhouse's Resolve mode) is never picked.

State, in each entry's frontmatter
  surfaced  the last day it was shown
  due       the day it comes back
  rating    the owner's latest answer: keep or important
  Showing an entry sets surfaced to today and due to today plus its gap, so an
  ignored entry comes back after the same gap. The gap is 42 days before any
  answer, then whatever its latest answer set. An answer sets a new due:
      important   today + 14 days
      keep        today + 84 days, or twice the last gap if the latest
                  answer was keep too, at most 365
      drop        no due: the entry is resolved, prepending
                  "> **Resolved** by heartbeat: dropped <date>." as
                  greenhouse's Resolve mode does
  A second important in a row prints a reminder to offer charting the entry
  as a wayfinder map.

Picking
  At most one entry a day per vault: if any entry in scope was surfaced today,
  print nothing. Otherwise pick the entry due earliest, if any is due by today.
  An entry never shown is due on the date it was parked (its first commit, or
  the file's modified date outside git), so the oldest come first. Ties go to
  the oldest parked, then the path. Print it:
      Greenhouse today: <entry> · <title> · parked <date> · <rating or "never rated">
"""
import argparse, datetime as dt, re, subprocess, sys
from pathlib import Path

from heartbeat import DEFAULT_CONFIG, repo_paths, vault_entry
from vaultyaml import read_note, set_field, split_frontmatter

FOLDER = "_greenhouse"
ANSWERS = ("keep", "important", "drop")
FIRST_GAP, IMPORTANT_GAP, KEEP_GAP, MAX_GAP = 42, 14, 84, 365
RESOLVED = re.compile(r"^> \*\*Resolved\*\*", re.M)


def as_date(value):
    try:
        return dt.date.fromisoformat(str(value or "")[:10])
    except ValueError:
        return None


def days(n):
    return dt.timedelta(days=n)


# ---- the entries -----------------------------------------------------------------
def entries(root, config, entry):
    """Every unresolved greenhouse entry in the vault and its repos, as absolute paths."""
    found = []
    for place in [root] + repo_paths(config, entry)[0]:
        folder = place / FOLDER
        if folder.is_dir():
            found += [p.resolve() for p in sorted(folder.glob("*.md"))
                      if not RESOLVED.search(p.read_text(encoding="utf-8"))]
    return found


def parked(path):
    """When the entry was parked: its first commit, else the file's modified date."""
    r = subprocess.run(["git", "-C", str(path.parent), "log", "--follow", "--diff-filter=A",
                        "--format=%ad", "--date=short", "--", path.name],
                       capture_output=True, text=True)
    dates = r.stdout.split() if r.returncode == 0 else []
    return as_date(dates[-1]) if dates else dt.date.fromtimestamp(path.stat().st_mtime)


def title(path):
    body = split_frontmatter(path.read_text(encoding="utf-8"))[1]
    m = re.search(r"^# +(.+?)\s*$", body, re.M)
    return m.group(1) if m else path.stem


def gap(fm):
    """The gap the entry's latest answer set, or FIRST_GAP before any answer."""
    surfaced, due = as_date(fm.get("surfaced")), as_date(fm.get("due"))
    if fm.get("rating") in ("keep", "important") and surfaced and due and due > surfaced:
        return (due - surfaced).days
    return FIRST_GAP


def write(path, **fields):
    text = path.read_text(encoding="utf-8")
    for key, value in fields.items():
        text = set_field(text, key, value)
    path.write_text(text, encoding="utf-8")


# ---- commands --------------------------------------------------------------------
def pick(root, config, entry, today):
    candidates = []
    for path in entries(root, config, entry):
        fm = read_note(path)[0]
        if as_date(fm.get("surfaced")) == today:
            return None
        when = parked(path)
        candidates.append((as_date(fm.get("due")) or when, when, str(path), path, fm))
    due = [c for c in candidates if c[0] <= today]
    if not due:
        return None
    _, when, _, path, fm = min(due, key=lambda c: c[:3])
    write(path, surfaced=today.isoformat(), due=(today + days(gap(fm))).isoformat())
    return "Greenhouse today: %s · %s · parked %s · %s" % (
        path, title(path), when, ("rated " + fm["rating"]) if fm.get("rating") else "never rated")


def answer(today, word, name):
    path = Path(name).expanduser()
    if not path.is_file() or path.parent.name != FOLDER:
        sys.exit("greenhouse-today: %s isn't a greenhouse entry" % name)
    fm = read_note(path)[0]
    if word == "drop":
        text = path.read_text(encoding="utf-8")
        raw, body = split_frontmatter(text)
        head = text[:len(text) - len(body)] + "\n" if raw is not None else ""
        path.write_text(head + "> **Resolved** by heartbeat: dropped %s.\n\n" % today + body.lstrip("\n"),
                        encoding="utf-8")
        return "Dropped: %s is resolved." % path
    if word == "important":
        new_gap = IMPORTANT_GAP
    elif fm.get("rating") == "keep":
        new_gap = min(2 * gap(fm), MAX_GAP)
    else:
        new_gap = KEEP_GAP
    write(path, rating=word, due=(today + days(new_gap)).isoformat())
    if word == "important" and fm.get("rating") == "important":
        return "Marked important again: offer to chart %s as a wayfinder map." % path
    return None


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    if argv and argv[0] in ANSWERS:
        ap.add_argument("answer", choices=ANSWERS, help="the owner's answer to an entry")
        ap.add_argument("entry", help="the entry answered, as printed")
    else:
        ap.add_argument("vault", help="the vault's root folder")
        ap.add_argument("--config", type=Path, default=DEFAULT_CONFIG, help=argparse.SUPPRESS)
    ap.add_argument("--now", help="pretend today is this date, YYYY-MM-DD (for testing)")
    a = ap.parse_args(argv)
    today = as_date(a.now) or dt.date.today()
    if getattr(a, "answer", None):
        out = answer(today, a.answer, a.entry)
    else:
        root, config, entry = vault_entry(a.vault, a.config)
        out = pick(root, config, entry, today)
    if out:
        print(out)


if __name__ == "__main__":
    main()
