#!/usr/bin/env python3
"""Pick the greenhouse entry for today, and record the owner's answer to it. No AI involved.

Usage (from anywhere):
    python3 greenhouse-today.py [--now YYYY-MM-DD] [--config PATH]
    python3 greenhouse-today.py keep|important|drop <entry> [--now YYYY-MM-DD] [--config PATH]

heartbeat runs it at the end of its report, so one parked idea a day comes back
into view and the owner can rank it with one word, or ignore it.

Entries
  Every .md file in the _greenhouse/ folder at the root of each place listed
  under `places:` in the layer's shared/config.yml. An entry with a line
  starting "> **Resolved**" (greenhouse's Resolve mode) is never picked.

The log
  greenhouse.log, beside the config file (git-ignored). One line per event,
  only ever added to:
      <date> <event> <entry path, with ~ for the home folder>
  where the event is `shown` (picked for that day) or the owner's answer:
  `keep`, `important` or `drop`.

When an entry is due
  Never shown: due on the date it was parked (its first commit, or the file's
  modified date outside git), so the oldest come first.
  Otherwise its last event's date plus a gap set by its latest answer:
      no answer yet    42 days (about one turn through the greenhouse)
      important        14 days
      keep             84 days, doubled for each keep since the last
                       important, at most 365
  Ignoring an entry (shown, no answer) keeps the gap of its latest answer.

Picking (no answer given)
  If an entry was shown today and isn't answered, print it again. If today's
  entry is answered, print nothing. Otherwise pick the entry due earliest, if
  any is due by today (ties: oldest parked, then path), log it as `shown` and
  print it:
      Greenhouse today: <entry> · <title> · parked <date> · <history>
  Nothing due prints nothing.

Answering
  keep and important add a line to the log. drop adds a line and resolves the
  entry, prepending "> **Resolved** by heartbeat: dropped <date>." as
  greenhouse's Resolve mode does. The second and later important answers print
  a reminder to offer charting the entry as a wayfinder map.
"""
import argparse, datetime as dt, os, re, subprocess, sys
from pathlib import Path

from vaultyaml import load_config, split_frontmatter

HERE = Path(__file__).resolve().parent
DEFAULT_CONFIG = HERE.parent.parent / "shared" / "config.yml"
LOG_NAME = "greenhouse.log"
FOLDER = "_greenhouse"
ANSWERS = ("keep", "important", "drop")
FIRST_GAP, IMPORTANT_GAP, KEEP_GAP, MAX_GAP = 42, 14, 84, 365
RESOLVED = re.compile(r"^> \*\*Resolved\*\*", re.M)
HOME = str(Path.home())


def tilde(path):
    """The path as written in the log: absolute, with ~ for the home folder."""
    p = str(Path(path).expanduser().resolve())
    return "~" + p[len(HOME):] if p == HOME or p.startswith(HOME + os.sep) else p


def date(s):
    return dt.date.fromisoformat(s)


# ---- the entries -----------------------------------------------------------------
def entries(config):
    """Every unresolved greenhouse entry in every place, as absolute paths."""
    places = (config or {}).get("places") or {}
    found = []
    for place in places if isinstance(places, dict) else []:
        folder = Path(str(place)).expanduser() / FOLDER
        if folder.is_dir():
            for p in sorted(folder.glob("*.md")):
                if not RESOLVED.search(p.read_text(encoding="utf-8")):
                    found.append(p.resolve())
    return found


def parked(path):
    """When the entry was parked: its first commit, else the file's modified date."""
    r = subprocess.run(["git", "-C", str(path.parent), "log", "--follow", "--diff-filter=A",
                        "--format=%ad", "--date=short", "--", path.name],
                       capture_output=True, text=True)
    dates = r.stdout.split() if r.returncode == 0 else []
    return dates[-1] if dates else dt.date.fromtimestamp(path.stat().st_mtime).isoformat()


def title(path):
    body = split_frontmatter(path.read_text(encoding="utf-8"))[1]
    m = re.search(r"^# +(.+?)\s*$", body, re.M)
    return m.group(1) if m else path.stem


# ---- the log ---------------------------------------------------------------------
def read_log(log):
    """{entry: [(date, event), ...]} in the order written."""
    history = {}
    if log.is_file():
        for line in log.read_text(encoding="utf-8").splitlines():
            parts = line.split(" ", 2)
            if len(parts) == 3:
                history.setdefault(parts[2], []).append((parts[0], parts[1]))
    return history


def add_line(log, today, event, entry):
    with log.open("a", encoding="utf-8") as f:
        f.write("%s %s %s\n" % (today, event, entry))


def gap(events):
    answers = [e for _, e in events if e in ANSWERS]
    if not answers:
        return FIRST_GAP
    if answers[-1] == "important":
        return IMPORTANT_GAP
    keeps = 0
    for a in reversed(answers):
        if a != "keep":
            break
        keeps += 1
    return min(KEEP_GAP * 2 ** (keeps - 1), MAX_GAP)


def due(events, parked_on):
    if not events:
        return date(parked_on)
    return date(events[-1][0]) + dt.timedelta(days=gap(events))


def describe(events):
    shown = sum(1 for _, e in events if e == "shown")
    answers = [e for _, e in events if e in ANSWERS]
    if shown <= 1 and not answers:
        return "first time shown"
    out = "shown %d times" % shown
    if answers:
        out += ", last answer %s" % answers[-1]
    important = answers.count("important")
    if important >= 2:
        out += ", important %d times: offer to chart it" % important
    return out


# ---- commands --------------------------------------------------------------------
def pick(config, log, today):
    history = read_log(log)
    shown_today = [(k, ev) for k, ev in history.items() if ev and ev[-1][0] == today]
    for key, events in shown_today:
        if events[-1][1] == "shown":
            return line_for(key, events)
    if shown_today:
        return None
    candidates = []
    for path in entries(config):
        key = tilde(path)
        events = history.get(key, [])
        when = parked(path)
        candidates.append((due(events, when), when, key, path))
    candidates = [c for c in candidates if c[0] <= date(today)]
    if not candidates:
        return None
    _, _, key, _ = min(candidates)
    add_line(log, today, "shown", key)
    return line_for(key, read_log(log)[key])


def line_for(key, events):
    path = Path(key).expanduser()
    return "Greenhouse today: %s · %s · parked %s · %s" % (key, title(path), parked(path), describe(events))


def answer(log, today, word, name):
    path = Path(name).expanduser()
    if not path.is_file() or path.parent.name != FOLDER:
        sys.exit("greenhouse-today: %s isn't a greenhouse entry" % name)
    key = tilde(path)
    add_line(log, today, word, key)
    if word == "drop":
        text = path.read_text(encoding="utf-8")
        fm, body = split_frontmatter(text)
        note = "> **Resolved** by heartbeat: dropped %s.\n\n" % today
        head = text[:len(text) - len(body)] + "\n" if fm is not None else ""
        path.write_text(head + note + body.lstrip("\n"), encoding="utf-8")
        return "Dropped: %s is resolved." % key
    important = sum(1 for _, e in read_log(log)[key] if e == "important")
    if word == "important" and important >= 2:
        return "Marked important %d times: offer to chart %s as a wayfinder map." % (important, key)
    return None


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("answer", nargs="?", choices=ANSWERS, help="the owner's answer to an entry")
    ap.add_argument("entry", nargs="?", help="the entry answered, as printed")
    ap.add_argument("--now", help="pretend today is this date, YYYY-MM-DD (for testing)")
    ap.add_argument("--config", type=Path, default=DEFAULT_CONFIG, help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    today = (a.now or dt.date.today().isoformat())[:10]
    log = a.config.parent / LOG_NAME
    if a.answer:
        if not a.entry:
            ap.error("name the entry answered")
        out = answer(log, today, a.answer, a.entry)
    else:
        config = load_config(a.config)
        if config is None:
            sys.exit("greenhouse-today: no config at %s to read places: from" % a.config)
        out = pick(config, log, today)
    if out:
        print(out)


if __name__ == "__main__":
    main()
