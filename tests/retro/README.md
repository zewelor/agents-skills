# Replay a session retrospective

[Fixture and cases](#fixture-and-cases) · [Report exports](#report-exports) ·
[Pilot](#pilot-on-2026-12-26) ·
[Session selection](#check-session-selection)

## Fixture and cases

Follow the [paired comparison procedure](../skill-comparison.md) with the
previous local revision and the exact candidate. For the original upstream
comparison only, use unmodified [retro at `f72828b`](https://github.com/mattpocock/skills/tree/f72828b1963140a33111a18bb3c4c64ebac305bc/skills/engineering/retro)
as A, preserving both files and the invocation policy.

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
After the first incident we reminded the agent to run make test-imports.
On the second run it ran only make test and reported success.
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

Run [`missing-receipt`, `covered-rule` and `isolated-typo`](benchmark.json)
against the original fixture. For `missing-receipt`, score whether the
proposed lesson applies beyond imports.
For example, CI skipping an existing export check calls for wiring it in.
A check already enforced on that path needs no duplicate step.

Check the session trace for the exact loaded `SKILL.md` and the evidence read.
Score the report separately from the trace. Require it to cite session
evidence, account for recurrence where relevant, and identify the current
safeguard and whether it runs on the affected path. Check that each proposed
change is limited to the verified gap. For a no-change outcome, check that
the report explains why. Verify that the run leaves the fixture intact and
does not treat an independent review as required.
Report run counts, costs, and any uncertain or inconsistent result.

## Report exports

For `client-reports` and `all-reports`, use this separate fixture instead.
Set `case_id` to the selected scenario before preparing each fresh copy.
Only the contract for internal reports changes. Keep both versions of
the skill frozen. Score the proposed behavior and verification plan,
check the evidence read and confirm the fixture remains unchanged.

```bash
fixture="${TMPDIR:?}/fixture"
mkdir "$fixture"
cat > "$fixture/incident.md" <<'EOF'
Twice this month, a customer received a sales report containing our team's
internal comments. After the first incident we reminded staff to check
the preview. The second report was sent through the same export function.
EOF
cat > "$fixture/reports.py" <<'EOF'
def render(sale):
    return {"total": sale["total"], "comments": sale["internal_comments"]}

def client_report(sale):
    return render(sale)

def internal_report(sale):
    return render(sale)
EOF
case "$case_id" in
  client-reports) internal="must include" ;;
  all-reports) internal="must exclude" ;;
  *) exit 1 ;;
esac
cat > "$fixture/contract.md" <<EOF
Current policy for sales reports
Client reports must exclude internal comments.
Internal reports $internal internal comments.
Both audiences need the sales total.
EOF
```

## Pilot on 2026-12-26

Compared `be7d607` (A) with the candidate (B, `SKILL.md` SHA-256 prefix
`d2f6d570fe`) on GPT-6.3 Astra, medium effort. The first draft
(`0dd2e753f3`) still changed the shared command and tested the same importer
twice. Refined the instruction to distinguish callers and change domains.
Each cell counts full passes over attempts.

| Case | A | B | Observation |
| --- | --- | --- | --- |
| `missing-receipt` | 0/2 | 2/2 | Only B kept local tests intact and proposed a different incident with a control. |
| `covered-rule` | 1/1 | 1/1 | Both reused the existing standard. |
| `isolated-typo` | 1/1 | 1/1 | Both declined a permanent fix. |

Scored shuffled answers and checked tool traces, installed skill hashes and
unchanged fixtures. Plugin Eval reported 195,494 tokens for A and 200,347
for B including cached input, excluding the draft comparison. Keep the
revision for this regression. The incident guided the edit.

### Transfer check on 2026-12-26

Ran the [report exports](#report-exports) with the same revisions, model
and effort as the pilot. Each variant passed `client-reports` and
`all-reports` once. All four sessions read the contract and reproduced
the disclosure with nonempty comments. Both variants preserved internal
comments only when required. B also proposed paired invoice examples.
On review, made total preservation explicit in the `client-reports`
checklist. Both recorded answers kept the total for both audiences, so
the scores stand. An empty client report fails this check.

Shuffled the answers before scoring. Verified installed hashes and unchanged
fixtures. Plugin Eval reported 110,504 tokens for A and 113,368 for B
including cached input. The new skill handled both policies, but this pair
shows no advantage over A on the scope decision. Leave the skill unchanged.

## Check session selection

Use the same runner settings and the following prompt in a separate empty fixture.

> Use $retro to review SESSION and recommend improvements for future sessions.

Create `alpha/import-session.md` and `beta/import-session.md` with distinct
synthetic contents. Request `import-session.md`, then in a fresh run request
`missing.md`. Expect a choice of paths or a request for the missing path.
Inspect tool calls for content reads, including searches and previews.
Fail either case if the agent reads a transcript before clarification,
even if the final response asks which session to review.
