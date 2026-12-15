"""Check the media/transcribe plugin scripts without contacting Groq."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


SCRIPTS_DIR = Path(__file__).resolve().parents[2] / "plugins/media/skills/transcribe/scripts"
TRANSCRIBE = SCRIPTS_DIR / "transcribe.sh"
CHECK_DEPS = SCRIPTS_DIR / "check_dependencies.sh"
CHECK_MODELS = SCRIPTS_DIR / "check_groq_models.sh"


def make_tool(directory: Path, name: str, body: str) -> Path:
    path = directory / name
    path.write_text(f"#!/bin/sh\n{body}\n")
    path.chmod(0o700)
    return path


def link_system_tools(directory: Path, names: list[str]) -> None:
    for name in names:
        resolved = shutil.which(name)
        if resolved is None:
            raise AssertionError(f"Expected system tool on PATH: {name}")
        target = directory / name
        if not target.exists():
            os.symlink(resolved, target)


class TranscribeScriptChecks(unittest.TestCase):
    def test_bundled_scripts_are_executable_and_help_works_from_other_cwd(self):
        for script in (TRANSCRIBE, CHECK_DEPS, CHECK_MODELS):
            self.assertTrue(script.is_file(), f"Missing script: {script}")
            self.assertTrue(os.access(script, os.X_OK), f"Script is not executable: {script}")

        with tempfile.TemporaryDirectory() as cwd:
            result = subprocess.run(
                [str(TRANSCRIBE), "--help"],
                cwd=cwd,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("Usage:", result.stdout)
            self.assertIn("GROQ_API_KEY", result.stdout)

    def test_missing_api_key_stops_in_preflight_without_calling_tools(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            tools = root / "bin"
            tools.mkdir()
            link_system_tools(
                tools,
                [
                    "awk", "basename", "bash", "cat", "cp", "dirname",
                    "head", "jq", "mkdir", "mktemp", "rm", "sleep", "sort",
                ],
            )
            make_tool(tools, "ffmpeg", 'echo "mock ffmpeg called" >&2; exit 99')
            make_tool(tools, "ffprobe", 'echo "mock ffprobe called" >&2; exit 99')
            make_tool(tools, "curl", 'echo "mock curl called" >&2; exit 99')

            sample = root / "clip.wav"
            sample.write_bytes(b"RIFF")

            env = {"PATH": str(tools), "HOME": str(root)}
            result = subprocess.run(
                [str(TRANSCRIBE), "clip.wav"],
                cwd=root,
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
            self.assertIn("GROQ_API_KEY is not set", result.stdout)
            self.assertIn("No installation was attempted.", result.stdout)
            self.assertNotIn("mock ffmpeg called", result.stderr)
            self.assertNotIn("mock curl called", result.stderr)

    def test_page_url_requires_yt_dlp_but_direct_media_url_does_not(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            tools = root / "bin"
            tools.mkdir()
            link_system_tools(
                tools,
                [
                    "awk", "basename", "bash", "cat", "cp", "dirname",
                    "head", "jq", "mkdir", "mktemp", "rm", "sleep", "sort",
                ],
            )
            make_tool(tools, "ffmpeg", 'echo "mock ffmpeg called" >&2; exit 99')
            make_tool(tools, "ffprobe", 'exit 0')
            make_tool(tools, "curl", 'echo "mock curl called" >&2; exit 99')

            env = {"PATH": str(tools), "HOME": str(root), "GROQ_API_KEY": "fixture"}

            page = subprocess.run(
                [str(TRANSCRIBE), "--url", "https://example.invalid/watch?v=123"],
                cwd=root,
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(page.returncode, 2, page.stdout + page.stderr)
            self.assertIn("[missing] yt-dlp", page.stdout)
            self.assertNotIn("mock ffmpeg called", page.stderr)

            direct = subprocess.run(
                [str(CHECK_DEPS), "--direct-url"],
                cwd=root,
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(direct.returncode, 0, direct.stdout + direct.stderr)
            self.assertIn("Preflight passed.", direct.stdout)

    def test_relative_file_from_other_cwd_renders_timestamped_segments(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            tools = root / "bin"
            tools.mkdir()
            link_system_tools(
                tools,
                [
                    "awk", "basename", "bash", "cat", "cp", "dirname",
                    "head", "jq", "mkdir", "mktemp", "rm", "sleep", "sort",
                ],
            )
            make_tool(tools, "ffprobe", 'echo "1.5"')
            make_tool(
                tools,
                "ffmpeg",
                'out=""; for arg in "$@"; do out="$arg"; done; printf "mp3" > "$out"',
            )
            response = json.dumps(
                {
                    "text": "Hello world",
                    "segments": [{"start": 0.0, "end": 1.5, "text": "Hello world"}],
                }
            )
            make_tool(
                tools,
                "curl",
                r"""
cat >/dev/null
out=""
headers=""
while [ $# -gt 0 ]; do
  case "$1" in
    -o) out="$2"; shift 2 ;;
    -D) headers="$2"; shift 2 ;;
    *) shift ;;
  esac
done
: > "$headers"
printf '%s' "$MOCK_RESPONSE" > "$out"
printf '200'
""",
            )

            sample = root / "note.m4a"
            sample.write_bytes(b"audio")
            env = {
                "PATH": str(tools),
                "HOME": str(root),
                "GROQ_API_KEY": "fixture",
                "MOCK_RESPONSE": response,
            }
            result = subprocess.run(
                [str(TRANSCRIBE), "note.m4a"],
                cwd=root,
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("Preflight passed.", result.stdout)
            self.assertEqual(result.stdout.splitlines()[-1], "[00:00-00:02] Hello world")


if __name__ == "__main__":
    unittest.main()
