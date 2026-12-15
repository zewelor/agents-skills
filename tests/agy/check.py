"""Run the review entry point with real Bubblewrap and a synthetic AGY."""

import os
from pathlib import Path
import subprocess
import tempfile
import unittest


RUNNER = Path(__file__).resolve().parents[2] / "skills/agy/scripts/agy-isolated.sh"
DELEGATE = RUNNER.with_name("agy-delegate.sh")


class IsolatedReview(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = root = Path(tmp.name)
        self.workspace = root / "approved files"
        self.workspace.mkdir()
        (self.workspace / "marker").write_text("approved")
        self.token = root / ".gemini/antigravity-cli/antigravity-oauth-token"
        self.token.parent.mkdir(parents=True)
        self.token.write_text("synthetic")
        (self.token.parent / "settings.json").write_text("{}")
        (root / ".gemini/GEMINI.md").write_text("unapproved")
        (root / "excluded").write_text("private")
        self.env = dict(HOME=str(root), PATH=f"{root}:/usr/bin", HOST_ONLY="private")
        self.agy = root / "agy"
        self.agy.write_text(r"""#!/bin/bash
set -eu
token=$HOME/.gemini/antigravity-cli/antigravity-oauth-token
test "$(cat "$token")" = synthetic
test ! -w "$token"
test ! -e "$HOME/.gemini/GEMINI.md"
test ! -e "${token%/*}/settings.json"
test ! -e "$HOME/previous"
touch "$HOME/previous"
test -z "${HOST_ONLY+x}"
excluded=$(cat)
test -n "$excluded"
test ! -e "$excluded"
test ! -w .
test "$(cat marker)" = approved
while [[ $# -gt 0 && $1 != --settings ]]; do shift; done
jq -e '.permissions.deny | index("write_file(*)") != null' <<< "$2" >/dev/null
if [[ -f expired ]]; then echo "authentication expired" >&2; exit 9; fi
echo '{"status":"SUCCESS","response":"reviewed"}'
""")
        self.agy.chmod(0o700)

    def invoke(self, *args, runner=RUNNER):
        return subprocess.run(
            ["/bin/bash", runner, *args], env=self.env, cwd=self.root,
            input=str(self.root / "excluded"), capture_output=True,
            text=True, timeout=15,
        )

    def test_isolated_review_and_auth_failure(self):
        result = self.invoke(self.workspace)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "reviewed")
        (self.workspace / "expired").touch()
        result = self.invoke(self.workspace)
        self.assertEqual(result.returncode, 9, result.stderr)
        self.assertIn("authentication expired", result.stderr)
        self.assertEqual(self.token.read_text(), "synthetic")

    def test_missing_login(self):
        self.token.unlink()
        result = self.invoke(self.workspace)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(str(self.token), result.stderr)
        self.assertIn("agy login", result.stderr)

    def test_missing_bubblewrap(self):
        for tool in ("realpath", "find", "dirname", "id"):
            (self.root / tool).symlink_to(Path("/usr/bin") / tool)
        self.env["PATH"] = str(self.root)
        result = self.invoke(self.workspace)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Bubblewrap", result.stderr)
        self.assertIn("bwrap", result.stderr)

    def test_missing_runtime_tools(self):
        tools = ("jq", "timeout", "agy", "mktemp", "cat", "rm", "true")
        for tool in ("jq", "timeout", "agy"):
            with self.subTest(tool=tool):
                bindir = self.root / f"without-{tool}"
                bindir.mkdir()
                for name in tools:
                    if name != tool:
                        (bindir / name).symlink_to(self.agy if name == "agy" else Path("/usr/bin") / name)
                self.env["PATH"] = str(bindir)
                result = self.invoke("review", runner=DELEGATE)
                self.assertEqual(result.returncode, 127)
                self.assertIn(tool, result.stderr)
                self.assertIn("PATH", result.stderr)
                self.assertNotIn("AGY exited", result.stderr)

    def test_incompatible_timeout(self):
        timeout = self.root / "timeout"
        timeout.write_text("#!/bin/sh\necho 'unsupported option' >&2\nexit 1\n")
        timeout.chmod(0o700)
        result = self.invoke("review", runner=DELEGATE)
        self.assertEqual(result.returncode, 127)
        self.assertIn("GNU-compatible timeout", result.stderr)
        self.assertNotIn("AGY exited", result.stderr)

    def test_workspace_link_cannot_expose_profile(self):
        (self.workspace / "link").symlink_to("/profile/.gemini")
        result = self.invoke(self.workspace)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("symlink", result.stderr)


if __name__ == "__main__":
    unittest.main()
