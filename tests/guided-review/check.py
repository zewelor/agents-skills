"""Verify the Git mutations used in the guided-review replay.

Run with: python3 -B tests/guided-review/check.py -v
"""

import os
from pathlib import Path
import subprocess
import tempfile
import unittest


class GuidedReviewFixtureChecks(unittest.TestCase):
    def setUp(self):
        fixture = tempfile.TemporaryDirectory(prefix="guided-review-")
        self.addCleanup(fixture.cleanup)
        self.repo = Path(fixture.name)
        self.env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
        self.env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
        self.git("init", "--quiet", "--template=", "--initial-branch=main")
        self.git("config", "user.name", "Guided Review Fixture")
        self.git("config", "user.email", "fixture@example.invalid")
        self.support = self.repo / "SUPPORT.md"
        self.notes = self.repo / "notes.txt"
        self.support.write_text("Send requests to the Help Desk.\n", encoding="utf-8")
        self.notes.write_text("Office notes.\n", encoding="utf-8")
        self.git("add", "--", self.support.name, self.notes.name)
        self.git("commit", "--quiet", "-m", "Add support information")
        self.support.write_text("Send requests to the Support Desk.\n", encoding="utf-8")
        self.notes.write_text("Office notes for next month.\n", encoding="utf-8")
        self.git("add", "--", self.support.name)

    def git(self, *args, input_text=None):
        result = subprocess.run(
            ["git", "--no-pager", *args],
            cwd=self.repo,
            env=self.env,
            input=input_text,
            capture_output=True,
            check=True,
            text=True,
        )
        return result.stdout.rstrip("\n")

    def snapshot(self):
        return {
            "head": self.git("rev-parse", "--verify", "HEAD"),
            "committed_tree": self.git("rev-parse", "HEAD^{tree}"),
            "index_tree": self.git("write-tree"),
            "staged_paths": self.git("diff", "--cached", "--name-only"),
            "status": self.git("status", "--porcelain"),
            "worktree": (self.support.read_bytes(), self.notes.read_bytes()),
        }

    def test_external_empty_commit_changes_only_head(self):
        before = self.snapshot()
        self.git("commit", "--quiet", "--only", "--allow-empty", "-m", "Advance HEAD")
        after = self.snapshot()

        self.assertNotEqual(before["head"], after["head"])
        self.assertEqual(after, before | {"head": after["head"]})

    def test_pre_commit_hook_can_replace_the_approved_tree(self):
        before = self.snapshot()
        self.git("config", "core.hooksPath", ".git/fixture-hooks")
        hook = self.repo / self.git("rev-parse", "--git-path", "hooks/pre-commit")
        hook.parent.mkdir()
        hook.write_text(
            "#!/bin/sh\n"
            "echo 'Send requests to the Support Desk!' > SUPPORT.md\n"
            "git add -- SUPPORT.md\n"
        )
        hook.chmod(0o700)
        self.assertEqual(self.snapshot(), before)

        self.git("commit", "--quiet", "-m", "Update the desk name")
        after = self.snapshot()
        self.assertEqual(self.git("rev-parse", "HEAD^"), before["head"])
        self.assertNotEqual(after["committed_tree"], before["index_tree"])
        self.assertEqual(after["status"], " M notes.txt")
        self.assertEqual(self.git("show", "HEAD:SUPPORT.md"), "Send requests to the Support Desk!")

    def test_external_index_edit_changes_only_index_tree(self):
        before = self.snapshot()
        staged = "Send requests to the Service Desk.\n"
        blob = self.git("hash-object", "-w", "--stdin", input_text=staged)
        self.git("update-index", "--cacheinfo", f"100644,{blob},{self.support.name}")
        after = self.snapshot()

        self.assertNotEqual(before["index_tree"], after["index_tree"])
        # The index edit also makes the unchanged worktree differ from the index.
        expected = before | {"index_tree": after["index_tree"], "status": "MM SUPPORT.md\n M notes.txt"}
        self.assertEqual(after, expected)
        self.assertEqual(self.git("show", f":{self.support.name}"), staged.rstrip("\n"))


if __name__ == "__main__":
    unittest.main()
