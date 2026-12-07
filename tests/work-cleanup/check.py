"""Reproduce the Git behavior behind work-cleanup's safety checks.

Run on demand with: python3 -B tests/work-cleanup/check.py -v
All branches, remotes, and worktrees used here live in temporary directories.
"""

import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
REMOTE_BRANCH = ROOT / "skills/work-cleanup/scripts/remote-branch"
GIT = shutil.which("git")


@unittest.skipUnless(GIT, "Git is required")
class WorkCleanupChecks(unittest.TestCase):
    def setUp(self):
        fixture = tempfile.TemporaryDirectory(prefix="work-cleanup-")
        self.addCleanup(fixture.cleanup)
        self.fixture = Path(fixture.name)
        self.repo = self.fixture / "repo"
        self.repo.mkdir()
        self.env = {
            key: value for key, value in os.environ.items()
            if not key.startswith("GIT_")
        }
        self.env.update(
            GIT_CONFIG_GLOBAL=os.devnull,
            GIT_CONFIG_NOSYSTEM="1",
            GIT_NO_LAZY_FETCH="1",
            GIT_OPTIONAL_LOCKS="0",
            LC_ALL="C",
        )
        self.git("init", "--quiet", "--initial-branch=main")
        self.git("config", "user.name", "Work cleanup fixture")
        self.git("config", "user.email", "fixture@example.invalid")

    def git(self, *args, cwd=None, check=True):
        return subprocess.run(
            [GIT, "--no-pager", *args],
            cwd=cwd or self.repo,
            env=self.env,
            check=check,
            text=True,
            capture_output=True,
        )

    def output(self, *args, cwd=None):
        return self.git(*args, cwd=cwd).stdout.strip()

    def test_primary_checkout_cannot_switch_to_occupied_destination(self):
        self.git("commit", "--allow-empty", "--quiet", "-m", "Landed task")
        self.git("switch", "--quiet", "-c", "feature")
        other = self.fixture / "other"
        self.git("worktree", "add", "--quiet", str(other), "main")
        self.git("merge-base", "--is-ancestor", "feature", "main")

        before = self.output("worktree", "list", "--porcelain")
        self.assertIn(f"worktree {other}\n", before)
        self.assertIn("branch refs/heads/main", before)

        result = self.git(
            "switch", "--no-guess", "--no-overwrite-ignore", "--", "main",
            check=False,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("already used by worktree", result.stderr)
        self.assertEqual(self.output("worktree", "list", "--porcelain"), before)
        self.assertEqual(self.output("branch", "--show-current"), "feature")

    def test_split_index_is_visible_without_refreshing_its_timestamp(self):
        (self.repo / "tracked").write_text("fixture\n")
        self.git("add", "tracked")
        self.git("update-index", "--split-index")

        directories = self.output(
            "rev-parse", "--path-format=absolute", "--absolute-git-dir",
            "--git-common-dir",
        ).splitlines()
        shared = {
            file for directory in directories
            for file in Path(directory).glob("sharedindex.*")
        }
        self.assertTrue(shared, "The fixture must have a split index")
        for file in shared:
            os.utime(file, (946684800, 946684800))
        before = {file: file.stat().st_mtime_ns for file in shared}
        index = Path(self.output("rev-parse", "--path-format=absolute", "--git-path", "index"))
        index_bytes = index.read_bytes()

        self.git("rev-parse", "--path-format=absolute", "--absolute-git-dir", "--git-common-dir")
        self.assertEqual({file: file.stat().st_mtime_ns for file in shared}, before)
        self.assertEqual(index.read_bytes(), index_bytes)

        self.git("--no-optional-locks", "-c", "core.fsmonitor=false", "status", "--porcelain")
        after = {file: file.stat().st_mtime_ns for file in shared}
        if after == before:
            self.skipTest("This Git did not reproduce split-index timestamp refresh")
        self.assertEqual(index.read_bytes(), index_bytes)

    def test_remote_branch_preserves_tip_changed_between_read_and_push(self):
        remote = self.fixture / "origin.git"
        self.git("init", "--bare", "--quiet", "--initial-branch=main", str(remote))
        self.git("commit", "--allow-empty", "--quiet", "-m", "Verified tip")
        verified = self.output("rev-parse", "HEAD")
        self.git("commit", "--allow-empty", "--quiet", "-m", "Concurrent tip")
        moved = self.output("rev-parse", "HEAD")
        self.git("push", "--quiet", str(remote), f"{verified}:refs/heads/feature",
                 "HEAD:refs/heads/main")

        # Move the exact ref after the helper's ls-remote and before its push.
        tools = self.fixture / "bin"
        tools.mkdir()
        wrapper = tools / "git"
        wrapper.write_text(
            '#!/bin/sh\n'
            'for arg do\n'
            '    if [ "$arg" = push ]; then\n'
            '        "$FIXTURE_GIT" -C "$FIXTURE_REMOTE" update-ref refs/heads/feature "$FIXTURE_NEW_TIP" || exit\n'
            '        break\n'
            '    fi\n'
            'done\n'
            'exec "$FIXTURE_GIT" "$@"\n'
        )
        wrapper.chmod(0o700)
        result = subprocess.run(
            [REMOTE_BRANCH, "delete", str(remote), "refs/heads/feature", verified],
            cwd=self.repo,
            env={
                **self.env,
                "PATH": f"{tools}{os.pathsep}{self.env['PATH']}",
                "FIXTURE_GIT": GIT,
                "FIXTURE_REMOTE": str(remote),
                "FIXTURE_NEW_TIP": moved,
            },
            text=True,
            capture_output=True,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("stale info", result.stderr)
        self.assertEqual(self.output("rev-parse", "refs/heads/feature", cwd=remote), moved)
        self.assertEqual(self.output("rev-parse", "refs/heads/main", cwd=remote), moved)

        # With the new tip verified, retry without moving it during the push.
        retry = subprocess.run(
            [REMOTE_BRANCH, "delete", str(remote), "refs/heads/feature", moved],
            cwd=self.repo,
            env=self.env,
            text=True,
            capture_output=True,
        )
        self.assertEqual(retry.returncode, 0, retry.stderr)
        self.assertEqual(self.output("ls-remote", str(remote), "refs/heads/feature"), "")
        self.assertEqual(self.output("rev-parse", "refs/heads/main", cwd=remote), moved)


if __name__ == "__main__":
    unittest.main()
