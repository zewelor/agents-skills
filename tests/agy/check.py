"""Exercise the AGY launchers offline with synthetic CLI responses."""

import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time
import unittest


RUNNER = Path(__file__).resolve().parents[2] / "skills/agy/scripts/agy-isolated.sh"
DELEGATE = RUNNER.with_name("agy-delegate.sh")
REVIEW = RUNNER.with_name("agy-review.sh")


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
if [[ ${USER:-} == review ]]; then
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
else
  cat >/dev/null
fi
while [[ $# -gt 0 && $1 != --settings ]]; do shift; done
settings=$2
if [[ ${AGY_MODE:-review} == edit ]]; then
  jq -e '.permissions.deny | index("write_file(*)") == null and index("command(*)") != null' <<< "$settings" >/dev/null
else
  jq -e '.permissions.deny | index("write_file(*)") != null' <<< "$settings" >/dev/null
fi
if [[ -f expired ]]; then echo "authentication expired" >&2; exit 9; fi
if [[ -f print_timeout_rc3 ]]; then echo '{"status":"ERROR","finished_reason":"print_timeout","response":"partial"}'; exit 3; fi
if [[ -f denied_rc1 ]]; then echo '{"status":"ERROR","denied_actions":["command(pytest)"]}'; exit 1; fi
if [[ -f killed_124 ]]; then exit 124; fi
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

    def test_nonzero_timeout_and_denied_actions(self):
        (self.root / "print_timeout_rc3").touch()
        result = self.invoke("review", runner=DELEGATE)
        self.assertEqual(result.returncode, 3)
        self.assertIn("AGY timed out", result.stderr)
        (self.root / "print_timeout_rc3").unlink()

        (self.root / "denied_rc1").touch()
        result = self.invoke("review", runner=DELEGATE)
        self.assertEqual(result.returncode, 1)
        self.assertIn("AGY tool denied", result.stderr)
        self.assertIn("command(pytest)", result.stderr)
        (self.root / "denied_rc1").unlink()

        (self.root / "killed_124").touch()
        result = self.invoke("review", runner=DELEGATE)
        self.assertEqual(result.returncode, 124)
        self.assertIn("AGY timed out", result.stderr)

    def test_edit_mode_permissions(self):
        self.env["AGY_MODE"] = "edit"
        self.agy.write_text(
            self.agy.read_text().replace(
                "while [[ $# -gt 0 && $1 != --settings ]]; do shift; done\n",
                'args="$*"\ntest "$args" != "${args/--mode accept-edits --sandbox/}"\n'
                "while [[ $# -gt 0 && $1 != --settings ]]; do shift; done\n",
            )
        )
        result = self.invoke("edit", runner=DELEGATE)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "reviewed")


class StdinReview(unittest.TestCase):
    brief = "--- a/demo\n+++ b/demo\n@@ -1 +1 @@\n-old\n+new\n"
    xdg = ("XDG_CONFIG_HOME", "XDG_DATA_HOME", "XDG_CACHE_HOME", "XDG_STATE_HOME")

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.scratch = self.root / "scratch"
        self.scratch.mkdir()
        self.agy = self.root / "agy"
        self.invocation = self.root / "invocation.json"
        self.env = dict(HOME=str(self.root), PATH=f"{self.root}:/usr/bin", TMPDIR=str(self.scratch))
        self.env.update({key: str(self.root / key) for key in self.xdg})

    def stream(self, *, agent="review", status="SUCCESS", response="reviewed\nsecond line"):
        cid = "synthetic-review"
        return [
            dict(event="init", conversation_id=cid, init=dict(
                agent=agent, model="gemini-4-neon-high", permission_mode="request-review",
                tools=["ask_custom_permission", "read_file", "write_to_file"],
            )),
            dict(event="step_update", step_update=dict(
                step_type="user_input", conversation_id=cid, step_index=0, state="DONE",
            )),
            dict(event="step_update", step_update=dict(
                step_type="agent_response", conversation_id=cid, step_index=1,
                state="ACTIVE", text_delta=response[:5],
            )),
            dict(event="step_update", step_update=dict(
                step_type="agent_response", conversation_id=cid, step_index=1,
                state="DONE", text_delta=response[5:],
            )),
            dict(event="result", result=dict(
                conversation_id=cid, status=status, response=response, num_turns=1,
            )),
        ]

    def invoke(self, records, *, brief=brief, status=0, stderr=""):
        self.invocation.unlink(missing_ok=True)
        self.agy.write_text(f"""#!{sys.executable}
import json, os, sys
from pathlib import Path

args = sys.argv[1:]
gemini = next((arg.split("=", 1)[1] for arg in args if arg.startswith("--gemini_dir=")), "")
agent = Path(gemini) / "config/agents/review/agent.md"
cwd = Path.cwd()
Path({str(self.invocation)!r}).write_text(json.dumps(dict(
    args=args, cwd=str(cwd), entries=sorted(p.name for p in cwd.iterdir()),
    brief=sys.stdin.read(), env={{k: os.getenv(k) for k in ("HOME", *{self.xdg!r})}},
    agent=agent.read_text() if agent.is_file() else "",
)))
for record in {records!r}:
    if isinstance(record, dict) and record.get("event") == "init":
        record["init"].setdefault("cwd", str(cwd))
    print(record if isinstance(record, str) else json.dumps(record))
sys.stderr.write({stderr!r})
raise SystemExit({status!r})
""")
        self.agy.chmod(0o700)
        result = subprocess.run(
            ["/bin/bash", REVIEW], env=self.env, cwd=self.root, input=brief,
            capture_output=True, text=True, timeout=15,
        )
        self.assertEqual(list(self.scratch.iterdir()), [], "review left temporary files")
        return result

    def test_clean_review_uses_fresh_config_and_workspace(self):
        previous = set()
        for _ in range(2):
            records = self.stream()
            result = self.invoke(records)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout, records[-1]["result"]["response"] + "\n")
            self.assertEqual(result.stderr, "")
            run = json.loads(self.invocation.read_text())
            self.assertEqual(run["brief"], self.brief)
            self.assertEqual(run["env"]["HOME"], str(self.root))
            self.assertEqual(run["entries"], [])
            args = run["args"]
            for flag in ("--agent=review", "--no-server", "--sandbox", "--disable-slash-commands"):
                self.assertIn(flag, args)
            expected = {"--model": "gemini-4-neon-high", "--effort": "high", "--output-format": "stream-json"}
            for flag, value in expected.items():
                with self.subTest(flag=flag):
                    self.assertIn(flag, args)
                    self.assertEqual(args[args.index(flag) + 1], value)
            settings = json.loads(args[args.index("--settings") + 1])
            self.assertIs(settings["allowNonWorkspaceAccess"], False)
            self.assertEqual(settings["toolPermission"], "request-review")
            self.assertCountEqual(settings["permissions"]["deny"], [
                "read_file(*)", "write_file(*)", "command(*)", "mcp(*)", "read_url(*)", "execute_url(*)",
            ])
            for line in ("mainAgent: true", "subagent: false", "tools: []", "excludeDefaultComponents: true",
                         "inheritMcp: false", "inheritCustomizations: false"):
                self.assertIn(line, run["agent"].splitlines())

            gemini = next(arg.removeprefix("--gemini_dir=") for arg in args if arg.startswith("--gemini_dir="))
            app_data = next(arg.removeprefix("--app_data_dir=") for arg in args if arg.startswith("--app_data_dir="))
            self.assertTrue(app_data and "/" not in app_data and app_data not in (".", ".."), app_data)
            paths = [gemini, run["cwd"], *(run["env"][key] for key in self.xdg)]
            for path in map(Path, paths):
                self.assertTrue(path.is_absolute(), path)
                self.assertTrue(path.is_relative_to(self.scratch), path)
                self.assertFalse(path.exists(), f"review left {path}")
            self.assertTrue(previous.isdisjoint(paths), "review reused paths")
            previous.update(paths)

    def test_failed_reviews_never_publish_the_response(self):
        clean = self.stream()
        denied = dict(event="step_update", step_update=dict(
            step_type="tool", conversation_id="synthetic-review", step_index=2,
            state="ERROR", tool_name="read_file",
            tool_info=dict(name="read_file", parameters={"path": "demo"}, error="Denied by policy"),
        ))
        before_tool = dict(event="step_update", step_update=dict(
            step_type="agent_response", conversation_id="synthetic-review", step_index=1, state="DONE",
        ))
        tool_active = dict(event="step_update", step_update=dict(
            denied["step_update"], state="ACTIVE", tool_info=dict(name="read_file", parameters={"path": "demo"}),
        ))
        after_denial = [
            dict(event="step_update", step_update=dict(event["step_update"], step_index=3))
            for event in clean[2:-1]
        ]
        denied_stream = [*clean[:2], before_tool, tool_active, denied, *after_denial, clean[-1]]
        wrong_cwd = self.stream()
        wrong_cwd[0]["init"]["cwd"] = str(self.root)
        wrong_id = self.stream()
        wrong_id[2]["step_update"]["conversation_id"] = "other"
        wrong_text = self.stream()
        wrong_text[-1]["result"]["response"] = "substituted"
        cases = {
            "mismatched session": (wrong_id, {}),
            "mismatched text": (wrong_text, {}),
            "denied then success": (denied_stream, {}),
            "diagnostic": (clean, {"stderr": "warning\n"}),
            "error event": (clean[:-1] + [dict(event="error", error="startup failed")], {}),
            "failed result": (self.stream(status="ERROR"), {}),
            "missing result": (clean[:-1], {}),
            "invalid JSON": (clean + ["{bad json"], {}),
            "wrong agent": (self.stream(agent="default"), {}),
            "wrong working directory": (wrong_cwd, {}),
            "blank response": (self.stream(response=" \n"), {}),
            "nonzero exit": (clean, {"status": 9}),
            "timeout": (clean, {"status": 124}),
        }
        for name, (records, kwargs) in cases.items():
            with self.subTest(name=name):
                result = self.invoke(records, **kwargs)
                self.assertTrue(self.invocation.exists(), result.stderr)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, "")
                self.assertTrue(result.stderr.strip())
                if name == "timeout":
                    self.assertIn("timed out", result.stderr.lower())

    def test_malformed_result_keeps_rejected_text_private(self):
        stream = self.stream()
        stream[-1]["result"] = "PRIVATE_MARKER_SYNTHETIC"
        result = self.invoke(stream)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertTrue(result.stderr.strip())
        self.assertNotIn("PRIVATE", result.stderr)

    def test_cancellation_stops_cli_before_cleanup(self):
        self.agy.write_text(f"""#!{sys.executable}
import os, time
from pathlib import Path
Path("pid").write_text(str(os.getpid()))
Path("pid").rename({str(self.invocation)!r})
time.sleep(15)
""")
        self.agy.chmod(0o700)
        for sig in (signal.SIGTERM, signal.SIGINT):
            with self.subTest(signal=sig):
                self.invocation.unlink(missing_ok=True)
                with subprocess.Popen(
                    ["/bin/bash", REVIEW], cwd=self.root, env=self.env,
                    stdin=subprocess.PIPE, start_new_session=True,
                ) as proc:
                    pid = None
                    try:
                        proc.stdin.write(self.brief.encode())
                        proc.stdin.close()
                        deadline = time.monotonic() + 5
                        while not self.invocation.exists():
                            self.assertIsNone(proc.poll())
                            self.assertLess(time.monotonic(), deadline)
                            time.sleep(0.01)
                        pid = int(self.invocation.read_text())
                        os.killpg(proc.pid, sig)
                        self.assertNotEqual(proc.wait(timeout=3), 0)
                        self.assertEqual(list(self.scratch.iterdir()), [])
                        with self.assertRaises(ProcessLookupError):
                            os.kill(pid, 0)
                    finally:
                        if pid is not None:
                            try:
                                os.kill(pid, signal.SIGKILL)
                            except ProcessLookupError:
                                pass
                        if proc.poll() is None:
                            proc.kill()

    def test_incompatible_timeout_stops_before_launch(self):
        timeout = self.root / "timeout"
        timeout.write_text("#!/bin/sh\nexit 99\n")
        timeout.chmod(0o700)
        result = self.invoke(self.stream())
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("timeout", result.stderr)
        self.assertFalse(self.invocation.exists())

    def test_blank_brief_is_rejected_before_launch(self):
        result = self.invoke(self.stream(), brief=" \t\n")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertTrue(result.stderr.strip())
        self.assertFalse(self.invocation.exists())


if __name__ == "__main__":
    unittest.main()
