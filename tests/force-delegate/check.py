"""Reproduce the Git operations used to reconcile a delivered pickup."""

import os
from pathlib import Path
import subprocess
import tempfile
import unittest


class PickupChecks(unittest.TestCase):
    def setUp(self):
        fixture = tempfile.TemporaryDirectory(prefix="pickup-")
        self.addCleanup(fixture.cleanup)
        self.repo = Path(fixture.name) / "receiver"
        self.repo.mkdir()
        self.source = self.repo.parent / "source"
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
        self.git("init", "--quiet", "--template=", "--initial-branch=dev")
        self.git("config", "user.name", "Pickup fixture")
        self.git("config", "user.email", "fixture@example.invalid")
        (self.repo / "old").write_bytes(b"old")
        (self.repo / "notes").write_bytes(b"tracked")
        self.git("add", "old", "notes")
        self.git("commit", "-qm", "Base")
        self.base = self.git("rev-parse", "HEAD")
        self.git("worktree", "add", "-qb", "task", str(self.source))
        (self.source / "old").unlink()
        (self.source / "new test").write_bytes(b"new")
        self.worker("add", "-A")

    def git(self, *args, cwd=None, data=None):
        return subprocess.run(
            ["git", "--no-pager", *args], cwd=cwd or self.repo, env=self.env,
            input=data, capture_output=True, check=True,
        ).stdout

    def worker(self, *args):
        return self.git(*args, cwd=self.source)

    def deliver(self):
        self.git("apply", "--index", data=self.worker("diff", "--cached", "--binary"))
        self.git("commit", "-qm", "Accept task")
        self.accepted = self.git("rev-parse", "HEAD").decode().strip()

    def test_matching_base(self):
        self.deliver()
        self.assert_reconciled()

    def test_earlier_package_advanced_base(self):
        (self.repo / "earlier").write_bytes(b"independent package")
        self.git("add", "earlier")
        self.git("commit", "-qm", "Earlier package")
        self.deliver()
        self.assertNotEqual(self.worker("write-tree"), self.git("rev-parse", "HEAD^{tree}"))
        self.assert_reconciled()

    def assert_reconciled(self):
        raw = ("diff", "--raw", "--no-abbrev", "--no-renames", "-z")
        self.assertEqual(self.worker(*raw, "--cached", "HEAD"),
                         self.git(*raw, "HEAD^", "HEAD"))
        self.assertTrue(self.worker("status", "--porcelain"))
        self.worker("switch", "--detach", "--no-overwrite-ignore", self.accepted)
        self.assertEqual(self.worker("status", "--porcelain"), b"")
        self.assertEqual(self.worker("rev-parse", "HEAD"), self.git("rev-parse", "HEAD"))
        self.worker("switch", "--no-guess", "--no-overwrite-ignore", "--", "task")
        self.assertEqual(self.worker("branch", "--show-current"), b"task\n")
        self.assertEqual(self.worker("rev-parse", "HEAD"), self.base)
        self.assertEqual(self.worker("status", "--porcelain"), b"")
        self.assertEqual((self.repo / "new test").read_bytes(), b"new")

    def test_matching_index_does_not_cover_extra_files(self):
        self.deliver()
        (self.source / "note").write_bytes(b"keep")
        self.assertEqual(self.worker("write-tree"), self.git("rev-parse", "HEAD^{tree}"))
        self.assertIn(b"?? note", self.worker("status", "--porcelain", "-z").split(b"\0"))

    def test_skip_worktree_hides_edits_even_after_switching(self):
        self.deliver()
        self.worker("update-index", "--skip-worktree", "notes")
        (self.source / "notes").write_bytes(b"local edit")
        self.assertIn(b"S notes", self.worker("ls-files", "-v", "-z").split(b"\0"))
        self.assert_reconciled()
        self.assertEqual((self.source / "notes").read_bytes(), b"local edit")

    def test_assume_unchanged_hides_edits_from_status(self):
        self.worker("update-index", "--assume-unchanged", "notes")
        (self.source / "notes").write_bytes(b"local edit")
        self.assertNotIn(b"notes", self.worker("status", "--porcelain", "-z"))
        self.assertIn(b"h notes", self.worker("ls-files", "-v", "-z").split(b"\0"))


if __name__ == "__main__":
    unittest.main()
