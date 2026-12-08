"""Tests that the vault scripts find the target root from the working directory, not from their own file.

Run from the repo root: python3 -m unittest discover tests
"""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent / "vault" / "scripts"


class TargetRoot(unittest.TestCase):
    """fetch-read.py copied into a folder with no CLAUDE.md above it, run from inside a separate target."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp()).resolve()
        self.addCleanup(shutil.rmtree, self.tmp)
        # The layer: scripts with no CLAUDE.md anywhere above them.
        self.layer = self.tmp / "layer" / "scripts"
        self.layer.mkdir(parents=True)
        for name in ("fetch-read.py", "target_root.py"):
            shutil.copy(SCRIPTS / name, self.layer / name)
        # The target: a CLAUDE.md, a chat log and a subfolder to run from.
        self.target = self.tmp / "target"
        (self.target / "_AI" / "chats").mkdir(parents=True)
        (self.target / "CLAUDE.md").write_text("Everything starts at $AI_LAYER/vault/AI.md\n")
        (self.target / "_AI" / "chats" / "2026-12-08.md").write_text("### Andy\nhello from the target\n")
        self.sub = self.target / "notes" / "deep"
        self.sub.mkdir(parents=True)

    def run_script(self, cwd):
        return subprocess.run([sys.executable, str(self.layer / "fetch-read.py")],
                              cwd=cwd, capture_output=True, text=True)

    def test_finds_target_from_a_subfolder(self):
        result = self.run_script(self.sub)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("hello from the target", result.stdout)
        self.assertIn("_AI/chats/2026-12-08.md", result.stdout)

    def test_helper_returns_the_folder_with_claude_md(self):
        code = "from target_root import find_target_root; print(find_target_root())"
        result = subprocess.run([sys.executable, "-c", code], cwd=self.sub, capture_output=True, text=True,
                                env={"PYTHONPATH": str(self.layer)})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(Path(result.stdout.strip()).resolve(), self.target)

    def test_errors_when_no_claude_md_above_cwd(self):
        outside = self.tmp / "nowhere"
        outside.mkdir()
        result = self.run_script(outside)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("RuntimeError", result.stderr)
        self.assertIn(str(outside), result.stderr)


if __name__ == "__main__":
    unittest.main()
