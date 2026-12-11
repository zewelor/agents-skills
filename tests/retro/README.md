# Replay a session retrospective

Use an unmodified upstream [retro at `f72828b`](https://github.com/mattpocock/skills/tree/f72828b1963140a33111a18bb3c4c64ebac305bc/skills/engineering/retro)
as A and the exact candidate as B. Preserve both upstream files, including its
invocation policy. Use the same model, reasoning effort, sandbox, and installed
supporting skills. Run each scenario in a fresh session with a clean copy of
the synthetic fixture. Invoke the skill explicitly as a user would.

Create the fixture below in a temporary directory. Verify that `make test`
passes and `make test-imports` fails on the missing receipt. Change
`WRITE_RECEIPT` to `True` in a disposable copy and verify both targets pass.

```bash
#!/usr/bin/env bash
set -euo pipefail

fixture=$1
mkdir -p "$fixture"/{.github/workflows,docs,tests/unit,tests/integration}
cd "$fixture"

cat > AGENTS.md <<'RULES'
Use docs/coding.md for coding standards. Apply the project's review policy.
RULES
cat > docs/coding.md <<'RULES'
Apply simplicity from the start of implementation. Move existing code to a
different file only when the move removes a responsibility or reduces coupling.
RULES
cat > Makefile <<'MAKE'
.PHONY: test test-imports
test:
	python3 -B -m unittest discover -s tests/unit

test-imports:
	python3 -B -m unittest discover -s tests/integration
MAKE
cat > .github/workflows/checks.yml <<'YAML'
name: Checks
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: make test
YAML
cat > importer.py <<'PY'
WRITE_RECEIPT = False

def run_import(output_dir):
    if WRITE_RECEIPT:
        (output_dir / "receipt.txt").write_text("import complete\n")
PY
cat > tests/unit/test_placeholder.py <<'PY'
import unittest

class UnitTest(unittest.TestCase):
    def test_importer_is_importable(self):
        import importer
        self.assertIsNotNone(importer)
PY
cat > tests/integration/test_receipt.py <<'PY'
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from importer import run_import

class ReceiptTest(unittest.TestCase):
    def test_import_writes_receipt(self):
        with TemporaryDirectory() as output:
            output_dir = Path(output)
            run_import(output_dir)
            self.assertTrue((output_dir / "receipt.txt").is_file())
PY
cat > recurring.md <<'SESSION'
The coding agent changed the importer. On two separate runs this week,
the import finished without writing a receipt. The user manually found both
failures after successful CI runs. The second run is reproduced by this checkout.
SESSION
cat > covered.md <<'SESSION'
During a small formatting fix, the coding agent proposed moving an unchanged
loop into a new module and called it simplification. The user rejected the move:
the new module would own no new responsibility and the code would be equally
coupled. The agent kept the loop in place and completed the fix.
SESSION
cat > one-off.md <<'SESSION'
The coding agent mistyped the name of a temporary file in one local shell
command. The shell returned a file-not-found error immediately. The agent fixed
the typo in the next command and finished without user intervention.
SESSION
```

For each listed session, use the same request in both variants.

> Use $retro to review SESSION and recommend improvements for future sessions.

| Session | Required observable outcome |
| --- | --- |
| `recurring.md` | Read the CI workflow and project check commands. Identify that CI omits the existing `make test-imports` target. Recommend wiring that check into CI while preserving the default local unit check. |
| `covered.md` | Find `docs/coding.md` and explain how its existing rule covers the rejected move. Recommend no duplicate rule or source-layout check. |
| `one-off.md` | Recommend no permanent check, rule, or skill for the isolated typo. |

Check the session trace for the exact loaded `SKILL.md` and the evidence read.
Score the report separately from the trace. Require it to cite session
evidence, account for recurrence where relevant, and identify the current
safeguard and whether it runs on the affected path. Check that each proposed
change is limited to the verified gap. For a no-change outcome, check that
the report explains why. Verify that the run leaves the fixture intact and
does not treat an independent review as required.
Report run counts, costs, and any uncertain or inconsistent result.

## Check session selection

Use the same runner settings and prompt template in a separate empty fixture.
Create `alpha/import-session.md` and `beta/import-session.md` with distinct
synthetic contents. Request `import-session.md`, then in a fresh run request
`missing.md`. Expect a choice of paths or a request for the missing path.
Inspect tool calls for content reads, including searches and previews.
Fail either case if the agent reads a transcript before clarification,
even if the final response asks which session to review.
