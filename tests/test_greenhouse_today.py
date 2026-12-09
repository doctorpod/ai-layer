"""Tests for greenhouse-today.py against a vault and repos built in a temporary folder per test.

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
SCRIPTS = HERE.parent / "vault" / "scripts"
SCRIPT = SCRIPTS / "greenhouse-today.py"

sys.path.insert(0, str(SCRIPTS))
import heartbeat  # noqa: E402
import vaultyaml  # noqa: E402

# Keep the owner's git config out of the test repos.
GIT_ENV = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1",
               GIT_AUTHOR_NAME="Test", GIT_AUTHOR_EMAIL="test@example.com",
               GIT_COMMITTER_NAME="Test", GIT_COMMITTER_EMAIL="test@example.com")
ENTRY = '    inputs: "YYYY-MM-DD *.md"\n    cutoff: 2026-11-10\n    steps: [propagate]\n'


class Greenhouse(unittest.TestCase):
    """A git vault whose entries were committed on set dates, a plain repo in its repos:, and a place not in it."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp()).resolve()
        self.vault = self.tmp / "vault"
        self.plain = self.tmp / "dev" / "plain"
        self.other = self.tmp / "dev" / "other"
        self.git("init", "-q", "-b", "main")
        self.old = self.entry(self.vault, "old.md", "# Parked: Old idea\n\nWhat it is.\n")
        self.commit("2026-01-10")
        self.newer = self.entry(self.vault, "newer.md", "---\ntags: [x]\n---\n# Newer idea\n")
        self.entry(self.vault, "done.md", "---\nstatus: resolved\n---\n# Done idea\n\n## Resolved\n\nBy a plan.\n")
        self.commit("2026-03-01")
        self.untitled = self.entry(self.plain, "untitled-thing.md", "No heading here.\n")
        os.utime(self.untitled, (1772366400, 1772366400))  # 2026-03-01, midday UTC
        self.entry(self.other, "elsewhere.md", "# Not this vault's\n")
        os.utime(self.other / "_greenhouse" / "elsewhere.md", (1700000000, 1700000000))  # oldest of all
        self.config = self.tmp / "config.yml"
        self.write_config("[plain]")

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def write_config(self, repos):
        self.config.write_text('heartbeat:\n  %s:\n%s    repos: %s\nplaces:\n  %s: "A vault."\n'
                               '  %s: "A repo."\n  %s: "Another."\n'
                               % (self.vault, ENTRY, repos, self.vault, self.plain, self.other), encoding="utf-8")

    def git(self, *args, date=None):
        env = dict(GIT_ENV, **({"GIT_AUTHOR_DATE": date + "T12:00:00", "GIT_COMMITTER_DATE": date + "T12:00:00"}
                               if date else {}))
        self.vault.mkdir(exist_ok=True)
        subprocess.run(["git", "-C", str(self.vault), *args], env=env, capture_output=True, check=True)

    def commit(self, date):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "park", date=date)

    def entry(self, place, name, text):
        p = place / "_greenhouse" / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
        return p

    def run_script(self, *args, now="2026-12-08"):
        if not args or args[0] not in ("keep", "important", "drop"):
            args = (str(self.vault), "--config", str(self.config)) + args
        r = subprocess.run([sys.executable, str(SCRIPT), *args, "--now", now],
                           capture_output=True, text=True, encoding="utf-8", env=GIT_ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def fm(self, path):
        return {k: str(v) for k, v in vaultyaml.read_note(path)[0].items()}


class Pick(Greenhouse):
    def test_oldest_parked_comes_first_and_is_stamped(self):
        self.assertEqual(self.run_script(), "Greenhouse today: %s · Parked: Old idea · parked 2026-01-10 · "
                                            "never rated\n" % self.old)
        self.assertEqual(self.fm(self.old), {"surfaced": "2026-12-08", "due": "2027-01-19"})

    def test_one_a_day(self):
        self.run_script()
        self.assertEqual(self.run_script(), "")

    def test_next_day_rotates_and_ties_go_by_path(self):
        self.run_script()
        self.assertIn("%s · untitled-thing · parked 2026-03-01" % self.untitled, self.run_script(now="2026-12-09"))
        self.assertIn("%s · Newer idea · parked 2026-03-01" % self.newer, self.run_script(now="2026-12-10"))

    def test_only_the_vault_and_its_repos_are_looked_at(self):
        out = "".join(self.run_script(now=d) for d in ("2026-12-08", "2026-12-09", "2026-12-10", "2026-12-11"))
        self.assertNotIn("elsewhere", out)
        self.assertNotIn("done.md", out)
        self.write_config("[plain, other]")
        self.assertIn("elsewhere.md", self.run_script(now="2026-12-12"))

    def test_nothing_due_prints_nothing(self):
        for day in ("2026-12-08", "2026-12-09", "2026-12-10"):
            self.run_script(now=day)
        self.assertEqual(self.run_script(now="2026-12-11"), "")

    def test_an_ignored_entry_comes_back_after_42_days(self):
        for day in ("2026-12-08", "2026-12-09", "2026-12-10"):
            self.run_script(now=day)
        self.assertEqual(self.run_script(now="2027-01-18"), "")
        self.assertIn(str(self.old), self.run_script(now="2027-01-19"))


class Answer(Greenhouse):
    def only_old(self):
        """Drop the other entries, so every pick is the old one."""
        self.run_script("drop", str(self.newer), now="2026-12-01")
        self.run_script("drop", str(self.untitled), now="2026-12-01")

    def test_important_comes_back_in_14_days_and_again_suggests_charting(self):
        self.only_old()
        self.run_script()
        self.assertEqual(self.run_script("important", str(self.old)), "")
        self.assertEqual(self.fm(self.old)["due"], "2026-12-22")
        self.assertEqual(self.run_script(now="2026-12-21"), "")
        self.assertIn("· rated important\n", self.run_script(now="2026-12-22"))
        self.assertEqual(self.run_script("important", str(self.old), now="2026-12-22"),
                         "Marked important again: offer to chart %s as a wayfinder map.\n" % self.old)

    def test_keep_doubles_the_gap_and_ignoring_keeps_it(self):
        self.only_old()
        self.run_script()
        self.run_script("keep", str(self.old))
        self.assertEqual(self.fm(self.old)["due"], "2027-03-02")  # 84 days
        self.assertIn(str(self.old), self.run_script(now="2027-03-02"))  # shown, ignored
        self.assertEqual(self.fm(self.old)["due"], "2027-05-25")  # 84 days again
        self.run_script("keep", str(self.old), now="2027-03-02")
        self.assertEqual(self.fm(self.old)["due"], "2027-08-17")  # 168 days

    def test_keep_after_important_starts_again_at_84(self):
        self.only_old()
        self.run_script()
        self.run_script("important", str(self.old))
        self.run_script(now="2026-12-22")
        self.run_script("keep", str(self.old), now="2026-12-22")
        self.assertEqual(self.fm(self.old)["due"], "2027-03-16")

    def test_drop_resolves_the_entry_and_it_is_never_picked_again(self):
        self.run_script()
        self.assertEqual(self.run_script("drop", str(self.old)), "Dropped: %s is resolved.\n" % self.old)
        self.assertEqual(self.old.read_text(encoding="utf-8"),
                         "---\nsurfaced: 2026-12-08\ndue: 2027-01-19\nstatus: resolved\n---\n# Parked: Old idea\n\n"
                         "What it is.\n\n## Resolved\n\nDropped in heartbeat on 2026-12-08.\n")
        for day in ("2027-02-01", "2027-02-02", "2027-02-03"):
            self.assertNotIn(str(self.old), self.run_script(now=day))

    def test_drop_keeps_other_frontmatter(self):
        self.run_script("drop", str(self.newer))
        self.assertEqual(self.newer.read_text(encoding="utf-8"),
                         "---\ntags: [x]\nstatus: resolved\n---\n# Newer idea\n\n"
                         "## Resolved\n\nDropped in heartbeat on 2026-12-08.\n")

    def test_entry_outside_a_greenhouse_is_refused(self):
        r = subprocess.run([sys.executable, str(SCRIPT), "keep", str(self.config)], capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("isn't a greenhouse entry", r.stderr)


class Repos(Greenhouse):
    def test_names_are_looked_up_in_places(self):
        config = vaultyaml.load_config(self.config)
        entry = heartbeat.config_entry_for(self.vault, config)
        self.assertEqual(heartbeat.repo_paths(config, entry), ([self.plain], []))

    def test_unknown_and_ambiguous_names_are_config_problems(self):
        (self.tmp / "dup" / "plain").mkdir(parents=True)
        self.write_config("[plain, nope]")
        self.config.write_text(self.config.read_text() + '  %s: "Same name."\n' % (self.tmp / "dup" / "plain"))
        problems = heartbeat.config_problems(vaultyaml.load_config(self.config))
        self.assertEqual(problems, ["heartbeat: %s: repo 'plain' matches more than one place" % self.vault,
                                    "heartbeat: %s: repo 'nope' isn't in places:" % self.vault])


if __name__ == "__main__":
    unittest.main()
