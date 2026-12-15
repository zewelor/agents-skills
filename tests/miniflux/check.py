"""Check the read CLI against synthetic responses without contacting Miniflux."""

import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


CLI = Path(__file__).resolve().parents[2] / "skills/miniflux/scripts/miniflux-read"


class MinifluxChecks(unittest.TestCase):
    def test_only_filtered_reads_require_jq(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            curl = 'cat >/dev/null\necho "mock curl called" >&2\nprintf "%s" "$RESPONSE"'
            for name, command in (("jq", "exit 3"), ("curl", curl)):
                tool = root / name
                tool.write_text(f"#!/bin/sh\n{command}\n")
                tool.chmod(0o700)

            env = {
                "PATH": f"{root}:{os.environ['PATH']}",
                "MINIFLUX_URL": "https://example.invalid",
                "MINIFLUX_API_KEY": "fixture",
            }
            for args in [
                ["feeds"], ["unread"], ["category", "1"],
                ["starred"], ["search", "news"], ["entry", "1"],
            ]:
                with self.subTest(operation=args[0]):
                    result = subprocess.run(
                        [CLI, *args], env=env, capture_output=True, text=True,
                    )
                    self.assertNotIn("mock curl called", result.stderr)
                    self.assertEqual(result.returncode, 2)
                    self.assertIn("jq 1.6", result.stderr)

            for operation, response in [
                ("categories", '[{"id":1}]'),
                ("counters", '{"unreads":{"1":3}}'),
            ]:
                with self.subTest(operation=operation):
                    result = subprocess.run(
                        [CLI, operation], env=env | {"RESPONSE": response},
                        capture_output=True, text=True,
                    )
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(result.stdout, response)

    def test_subscription_credentials_stay_out_of_results(self):
        subscription = "https://example.invalid/rss?key=private"
        feed = {"title": "News", "site_url": "https://example.invalid", "feed_url": subscription}
        entry = {"feed": feed, "url": "https://example.invalid/story", "content": "Story"}
        fallback = {"feed_url": subscription, "site_url": subscription, "title": subscription}
        missing_link = {"feed": fallback, "title": subscription, "url": subscription}
        with tempfile.TemporaryDirectory() as directory:
            curl = Path(directory) / "curl"
            curl.write_text('#!/bin/sh\ncat >/dev/null\nprintf "%s" "$RESPONSE"\n')
            curl.chmod(0o700)
            for args, response in [
                (["feeds"], [feed, fallback]),
                (["unread"], {"total": 2, "entries": [entry, missing_link]}),
                (["entry", "1"], entry | {"feed": feed | {"site_url": subscription}}),
            ]:
                with self.subTest(operation=args[0]):
                    result = subprocess.run(
                        [CLI, *args], check=True, capture_output=True, text=True,
                        env={
                            "PATH": f"{directory}:{os.environ['PATH']}",
                            "MINIFLUX_URL": "https://example.invalid",
                            "MINIFLUX_API_KEY": "fixture",
                            "RESPONSE": json.dumps(response),
                        },
                    )
                    self.assertNotIn("private", result.stdout + result.stderr)
                    data = json.loads(result.stdout)
                    if args[0] == "feeds":
                        self.assertEqual(data[0]["title"], feed["title"])
                        self.assertEqual(data[0]["site_url"], feed["site_url"])
                        self.assertEqual(len(data), 2)
                    else:
                        if args[0] == "unread":
                            self.assertEqual(len(data["entries"]), 2)
                        item = data["entries"][0] if args[0] == "unread" else data
                        self.assertEqual(item["feed"]["title"], feed["title"])
                        self.assertEqual(item["url"], entry["url"])
                        self.assertEqual(item.get("content"), "Story" if args[0] == "entry" else None)


if __name__ == "__main__":
    unittest.main()
