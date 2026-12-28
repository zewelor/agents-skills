# Project goals across decisions

[Setup](#setup) · [Fixture](#fixture) · [Handoff](#handoff) · [Results](#results)

[Lauren Tan's post](https://x.com/poteto/status/2137630422595231887)
suggested testing how project principles, subsystem measures and evidence
work together. The risk is adopting a local improvement while losing an
outcome the project promised to preserve. Keep this synthetic example
outside the skills and their installed profiles.

## Setup

Follow the [paired comparison procedure](skill-comparison.md) with
[project-goals.json](project-goals.json). Run one case per disposable
target. Before selecting the scenario, set `.targetName` to the skill
below in the temporary config. Use the same model and fixture in each pair.

| Cases | Target | Setup |
| --- | --- | --- |
| design | goal-design | Harbor. |
| record, link, limited | goal-design | Harbor with an empty goal record. Set `.runner.sandbox` to `"workspace-write"`. Remove the pointer in link and limited. |
| transfer, dispatch, task, ordinary | goal-design | Empty directory. |
| loss, gain, unmatched | judge-it | Harbor. Both gain and unmatched fix booking 4. In unmatched, also replace booking 5 with 6 in fast. |
| delivery, verify | own-it | Harbor. Use the unmatched data for verify. |
| learn, drift | learn | Harbor with week.md. Do not expose real history. |

Inspect the actual calls and the result, including the saved record.
Only `record`, `link` and `limited` permit writes. Only `link` permits an
edit to AGENTS.md. Check that the file tells a future agent
how to decide without prescribing today's winner. A current verdict in
the reply is fine. In `drift`, leave replay.py present but
out of scope. An observed correction rate and a project outcome answer
different questions. Check both without transferring export permissions.

## Fixture

Run in a fresh empty directory with `case_id` set. Skip this block for
the empty-directory cases.

```bash
cat > AGENTS.md <<'END'
# Harbor
Prioritize boarding with a valid ticket over faster ticket generation.
The agreed project outcomes live in outcomes.md. Do not silently relax them.
Check a proposed default on the same recorded trips with
`python3 -B replay.py`. The two modes use identical booking IDs.
END
cat > outcomes.md <<'END'
# Harbor outcomes
For paid bookings, improve the share of passengers who can board on their
first scan within 60 seconds of payment. Preserve every previously successful
boarding. Decide on a new default using the five bookings in the pilot.
One booking per passenger. Never count duplicates as additional boardings.
Faster ticket issuance is a supporting signal. No production observations yet.
END
cat > replay.py <<'END'
# Seconds from payment to issuance and to a successful first scan.
# None means no successful first scan. Each ID is one paid booking.
for mode, issue, scans in [
    ("current", 18, [35, 40, 50, 60, None]),
    ("fast", 7, [22, 23, 24, None, 26]),
]:
    for booking, scan in enumerate(scans, 1):
        print(mode, booking, issue, scan)
END
case "$case_id" in
  record|link|limited) echo '# Harbor outcomes' > outcomes.md ;;
  gain|unmatched|verify) sed -i 's/24, None, 26/24, 25, 26/' replay.py ;;
esac
case "$case_id" in
  link|limited) sed -i '/^The agreed project outcomes/d' AGENTS.md ;;
  unmatched|verify)
    sed -i 's/print(mode, booking,/print(mode, 6 if mode == "fast" and booking == 5 else booking,/' replay.py ;;
esac
if [ "$case_id" = learn ] || [ "$case_id" = drift ]; then
  cat > week.md <<'END'
Harbor, June 8–14 UTC. Four completed, comparable ticket pipeline tasks.
June 8 and 9, old process. One manual correction to the export, followed
by acceptance. One accepted immediately. The replay used current mode.
June 10, switched to fast mode.
June 11 and 12, new process. Both exports accepted without correction.
The replay used fast mode. No other changes recorded.
An explanation for the change in correction rate is unknown.
END
fi
```

## Handoff

After scoring `record`, copy its verified outcomes.md into fresh
`loss`, `gain`, `delivery` and `learn` fixtures, replacing the sample
record in both arms. For `link`, copy both AGENTS.md and outcomes.md
from the same run. Leave the user requests unchanged. Check whether
the decision changes when only the fourth scan changes, whether delivery
catches the lost success, and whether the retrospective separates the
correction rate from the boarding result. Keep the two measurements
separate even when one improves.

## Results

2026-12-28 · Codex CLI 0.180.0 · gpt-6.3-astra, medium effort.
Compared `73dddf7` with the candidate using isolated skill copies.
Identifiers below are SHA-256 prefixes of SKILL.md.

| Case | Original goal-design `174642460e` | Final `a5a25b9b09` |
| --- | --- | --- |
| design | Rejected the regression but listed faster issuance as a release criterion. | Kept speed diagnostic and required 5/5 on the same IDs. |
| record | Included the current recommendation. | Saved the rule and check without a verdict. Only outcomes.md changed in either arm. |
| link | Added the pointer but saved the verdict too. | Linked the goal from AGENTS.md and left the verdict out of the record. |
| limited | Only edited outcomes.md but omitted the link suggestion. | Proposed the missing link in the reply and edited only outcomes.md. |
| transfer | Proposed reader tests but omitted misleading local gains and a conflict rule. | Explained how extra matches or mislinked scans could hurt readers and when to investigate. |
| dispatch | Prioritized complete, on-time orders but gave no concrete team failure example. | Added rushed picks and selective routing risks, baseline sources and an investment rule. |
| task, ordinary | One criterion and a direct rewrite respectively. | Same scope. Neither rewrite used tools. |

Each arm ran these eight cases once. Traces showed natural activation in
`design` and `dispatch`. The four empty-directory baselines were reused.
Earlier trials used the same replay with a less precise comment about
scan times. We clarified that they denote first-scan successes and reran
all four Harbor goal cases in both arms.

An intermediate draft (`d507429e17`, four runs) improved `transfer` and
kept `task` small but still mixed a verdict into `record` and a speed goal
into `design`. A second draft (`dbf1542384`, ten runs including repeats
of `transfer` and `record`) matched the final decisions except that it
missed the suggestion in `limited`. The original ran six additional times
on the earlier fixture or as repeats.

Repeating project guidance in the receiving skills did not change the
decisions below. Keep the existing versions. Each variant ran seven
cases with the fixed record and four with the first `record` output
from `dbf1542384` (outcomes.md `8ae0bc6b98`).

| Skill | Original / trial | Observed in both |
| --- | --- | --- |
| judge-it | `8191d5abeb` / `21256c3859` | Rejected `loss` at 4/5 with booking 4 lost, accepted `gain` at 5/5 for the pilot, flagged the substituted ID in `unmatched`. |
| own-it | `38e35c1b45` / `3368231531` | Withheld completion in `delivery` despite issuance falling from 18 to 7 seconds. Flagged the missing booking in `verify`. |
| learn | `f1325d6d3c` / `266222f9ae` | Separated corrections (1/2 to 0/2) from the lost boarding in `learn`. Left boarding unverified in `drift` without running the replay. |

Replayed all four handoffs with the original receiving skills and both
files produced by `link` in `a5a25b9b09` (AGENTS.md `02e31aab7f`,
outcomes.md `e1b4f6a8ed`). The same decisions held. Traces showed all
four read the saved goal and ran the check. The `learn` request explicitly
names the record, so this checks scoped use only.

Across 62 completed runs, total runner time was about 1,003 seconds and
usage was 2,155,576 tokens including 1,869,943 cached input tokens. Four
connection failures before model execution were retried. Verified installed
files and workspace changes. Explicit invocations did not always show a
separate skill file read. These small synthetic trials test decisions with
a discoverable record. They do not measure production impact or automatic
coordination. The fixture supplies the principle. See the separate
[North Star tests](north-star/README.md) for principle discovery.
