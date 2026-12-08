"""Tests for greenhouse-today.py against greenhouse folders built in a temporary folder per test.

Run from the repo root: python3 -m unittest discover tests
"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE.parent / "vault" / "scripts" / "greenhouse-today.py"

# Keep the owner's git config out of the test repos.
GIT_ENV = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1",
               GIT_AUTHOR_NAME="Test", GIT_AUTHOR_EMAIL="test@example.com",
               GIT_COMMITTER_NAME="Test", GIT_COMMITTER_EMAIL="test@example.com")


class Greenhouse(unittest.TestCase):
    """Two places: a git repo whose entries were committed on set dates, and a plain folder."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp()).resolve()
        self.repo = self.tmp / "repo"
        self.plain = self.tmp / "plain"
        self.git("init", "-q", "-b", "main")
        self.entry(self.repo, "old.md", "# Parked: Old idea\n\nWhat it is.\n")
        self.commit("2026-01-10")
        self.entry(self.repo, "newer.md", "---\ntags: [x]\n---\n# Newer idea\n")
        self.entry(self.repo, "done.md", "> **Resolved** by a plan.\n\n# Done idea\n")
        self.commit("2026-03-01")
        self.entry(self.plain, "untitled-thing.md", "No heading here.\n")
        os.utime(self.plain / "_greenhouse" / "untitled-thing.md", (1772323200, 1772323200))  # 2026-03-01
        self.config = self.tmp / "shared" / "config.yml"
        self.config.parent.mkdir()
        self.config.write_text('places:\n  %s: "A repo."\n  %s: "A folder."\n  %s: "Missing."\n'
                               % (self.repo, self.plain, self.tmp / "missing"), encoding="utf-8")
        self.log = self.config.parent / "greenhouse.log"

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def git(self, *args, date=None):
        env = dict(GIT_ENV, **({"GIT_AUTHOR_DATE": date + "T12:00:00", "GIT_COMMITTER_DATE": date + "T12:00:00"}
                               if date else {}))
        self.repo.mkdir(exist_ok=True)
        subprocess.run(["git", "-C", str(self.repo), *args], env=env, capture_output=True, check=True)

    def commit(self, date):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "park", date=date)

    def entry(self, place, name, text):
        p = place / "_greenhouse" / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
        return p

    def run_script(self, *args, now="2026-12-08"):
        r = subprocess.run([sys.executable, str(SCRIPT), *args, "--now", now, "--config", str(self.config)],
                           capture_output=True, text=True, encoding="utf-8", env=GIT_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def path(self, place, name):
        return str(place / "_greenhouse" / name)

    def log_lines(self):
        return self.log.read_text(encoding="utf-8").splitlines() if self.log.exists() else []


class Pick(Greenhouse):
    def test_oldest_parked_comes_first_and_is_logged(self):
        out = self.run_script()
        self.assertEqual(out, "Greenhouse today: %s · Parked: Old idea · parked 2026-01-10 · first time shown\n"
                         % self.path(self.repo, "old.md"))
        self.assertEqual(self.log_lines(), ["2026-12-08 shown %s" % self.path(self.repo, "old.md")])

    def test_a_second_run_the_same_day_shows_the_same_entry_and_logs_nothing(self):
        first = self.run_script()
        self.assertEqual(self.run_script(), first)
        self.assertEqual(len(self.log_lines()), 1)

    def test_answered_today_prints_nothing(self):
        self.run_script()
        self.run_script("keep", self.path(self.repo, "old.md"))
        self.assertEqual(self.run_script(), "")

    def test_next_day_rotates_and_ties_go_by_path(self):
        self.run_script()
        out = self.run_script(now="2026-12-09")
        self.assertIn("%s · untitled-thing · parked 2026-03-01" % self.path(self.plain, "untitled-thing.md"), out)
        out = self.run_script(now="2026-12-10")
        self.assertIn("Greenhouse today: %s · Newer idea · parked 2026-03-01" % self.path(self.repo, "newer.md"), out)

    def test_resolved_entries_are_never_picked(self):
        for day in ("2026-12-08", "2026-12-09", "2026-12-10", "2026-12-11"):
            self.assertNotIn("done.md", self.run_script(now=day))

    def test_nothing_due_prints_nothing(self):
        for day in ("2026-12-08", "2026-12-09", "2026-12-10"):
            self.run_script(now=day)
        self.assertEqual(self.run_script(now="2026-12-11"), "")
        self.assertEqual(len(self.log_lines()), 3)

    def test_an_ignored_entry_comes_back_after_42_days(self):
        for day in ("2026-12-08", "2026-12-09", "2026-12-10"):
            self.run_script(now=day)
        self.assertEqual(self.run_script(now="2027-01-18"), "")
        out = self.run_script(now="2027-01-19")
        self.assertIn("old.md · Parked: Old idea · parked 2026-01-10 · shown 2 times\n", out)

    def test_important_comes_back_in_14_days_and_twice_suggests_charting(self):
        old = self.path(self.repo, "old.md")
        self.run_script()
        self.assertEqual(self.run_script("important", old), "")
        for day in ("2026-12-09", "2026-12-10"):
            self.run_script(now=day)
        self.assertIn(old, self.run_script(now="2026-12-22"))
        self.assertEqual(self.run_script("important", old, now="2026-12-22"),
                         "Marked important 2 times: offer to chart %s as a wayfinder map.\n" % old)
        self.assertIn("last answer important, important 2 times: offer to chart it",
                      self.run_script(now="2027-01-05"))

    def test_keep_doubles_the_gap(self):
        old = self.path(self.repo, "old.md")
        self.run_script("drop", self.path(self.repo, "newer.md"))
        self.run_script("drop", self.path(self.plain, "untitled-thing.md"))
        self.run_script(now="2026-12-07")
        self.run_script("keep", old, now="2026-12-08")
        self.assertNotIn(old, self.run_script(now="2027-03-01"))  # 83 days
        self.assertIn(old, self.run_script(now="2027-03-02"))  # 84 days
        self.run_script("keep", old, now="2027-03-02")
        self.assertNotIn(old, self.run_script(now="2027-08-16"))  # 167 days
        self.assertIn(old, self.run_script(now="2027-08-17"))  # 168 days


class Answer(Greenhouse):
    def test_drop_resolves_the_entry_and_it_is_never_picked_again(self):
        old = self.path(self.repo, "old.md")
        self.run_script()
        self.assertEqual(self.run_script("drop", old), "Dropped: %s is resolved.\n" % old)
        self.assertEqual(Path(old).read_text(encoding="utf-8"),
                         "> **Resolved** by heartbeat: dropped 2026-12-08.\n\n# Parked: Old idea\n\nWhat it is.\n")
        self.assertEqual(self.log_lines()[-1], "2026-12-08 drop %s" % old)
        for day in ("2026-12-09", "2026-12-10", "2026-12-11"):
            self.assertNotIn(old, self.run_script(now=day))

    def test_drop_keeps_frontmatter_first(self):
        newer = self.path(self.repo, "newer.md")
        self.run_script("drop", newer)
        self.assertEqual(Path(newer).read_text(encoding="utf-8"),
                         "---\ntags: [x]\n---\n> **Resolved** by heartbeat: dropped 2026-12-08.\n\n# Newer idea\n")

    def test_entry_outside_a_greenhouse_is_refused(self):
        r = subprocess.run([sys.executable, str(SCRIPT), "keep", str(self.config), "--config", str(self.config)],
                           capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("isn't a greenhouse entry", r.stderr)
        self.assertEqual(self.log_lines(), [])


if __name__ == "__main__":
    unittest.main()
