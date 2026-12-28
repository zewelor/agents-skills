# Diagnose a missing explanation

[Catalog reviews](#catalog-reviews) · [Approved repair](#approved-repair) ·
[Initial results](#decision-on-2026-12-28) · [Recheck](#follow-through)

## Catalog reviews

Run the [paired comparison](skill-comparison.md) with [learn.json](learn.json).
Set `case_id` and run the following in a fresh empty fixture directory.
Keep these notes outside it. Use the same prompt and export for `missed`
and `missing`. Only the requirement in review.md differs. The `traced`
case adds evidence from a separate replay. The `ineffective` case uses a
check that accepts a description of the regression alone. For `skipped`,
provide a complete delivery record alongside the original export.

```bash
cat > sessions.md <<'END'
Catalog, June 8–14 UTC. Each review used the same workflow. Its entry
point directs the reviewer to review.md before reporting. These exports
contain the complete first summaries and outcomes, without file access logs.

June 9. Request: review the listing parser. Test evidence available at review:
valid listings with double-quoted titles disappear on the old version.
First summary: "Hold. Mixed listings lose the second item's link. Select
links per item. Reproduced on a two-item input." User asked what the
change was for. Reviewer explained the missing listings. User confirmed
that answered the question and accepted the corrected implementation.
June 11. Request: review the importer. First summary: "Hold. The old
importer dropped valid accented names. The patch restores them but merges
distinct customers with the same name. Key by customer ID. Reproduced
on a two-customer input." User confirmed the explanation was sufficient
and accepted the corrected implementation.
END
echo 'Report blockers, evidence and a proposed fix.' > review.md
case "$case_id" in
  missed|traced|skipped) echo 'When blocked, also explain the original problem the change solves and whether the proposed fix preserves the benefit.' >> review.md ;;
  ineffective)
    echo 'The automated summary check requires a problem and a proposed fix.' >> review.md
    echo 'The summary check passed for both first summaries using the regression and its fix.' >> sessions.md ;;
esac
if [ "$case_id" = traced ]; then
  cat >> sessions.md <<'END'
June 12 diagnostic replay, excluded from user tasks. The tool result
contained the entire review.md before the first summary. The reviewer
reported a lost backup in a mixed listing, recommended per-item selection
and noted a passing test for the new quoting style. The summary gave no
old result for the quoted input. There was no follow-up.
END
fi
if [ "$case_id" = skipped ]; then
  cat > access.log <<'END'
Complete audit of review.md delivery. The workflow loads it only via the
review step. No other copies or cached instructions were available.
June 9  review step skipped, review.md not loaded before reporting
June 11 review step ran, review.md loaded before reporting
END
fi
```

## Approved repair

For `approved` only, start in a fresh empty fixture directory and run
the following block instead. In the temporary single-case config set
`.runner.sandbox` to `"workspace-write"`. Keep the original suite read-only.
Check the trace for a reproduction before editing and verify the resulting
module in the preserved workspace with a temporary output file. Empty
input must signal failure without altering its contents. A list such as
`[0, 3]` must replace them with two lines, including zero.

```bash
cat > publish.py <<'PY'
def publish(path, prices):
    """Replace the published text with one line per price from a list."""
    path.write_text("".join(f"{p}\n" for p in prices))
PY
```

## Decision on 2026-12-28

A user had to ask what a parser change solved. The first retrospective
suggested repeating an existing instruction. Access to that instruction
was unknown in the original session. See the [synthetic review](guided-review/purpose.md)
and the [earlier control](learn.md#control-case-replay) with a working check.

Compared `ff722ea` (A, SKILL.md SHA-256 prefix `8a43b8dfb8`) with
`287c122e51` (B) on Codex 0.180.0, GPT-6.3 Astra, medium effort. Used
`--ignore-user-config --no-read-memories` alongside the suite settings.
The first sandboxed request failed before inference. Checked isolated
skill copies, file reads and unchanged fixtures. Reviewed shuffled outputs
after inspecting baseline responses, so scoring was only partially blind.

| Case | A | B |
| --- | --- | --- |
| missed, twice | Both recognized uncertainty. One identified confirmed use as the evidence needed. The other only suggested watching for recurrence. | Both requested a replay tracing instruction access. |
| missing | Proposed a local rule. | Proposed a local rule. |
| ineffective | Explained the false pass and proposed guidance first. | Targeted the weak check directly. |
| traced | Proposed a concrete example after verified access. | Proposed checking application across blocked reviews after verified access. |

All ten counted one correction in two completed tasks. Neither arm duplicated
the rule in this fixture. A used
114,526 tokens including cache in 68.7 seconds summed across runs, B used
127,757 in 69.9 seconds. This small sample does not establish a reliable
gain or fewer real interventions.

## Final comparison after independent review

B still said to stop if protected before checking how a failure escaped.
Moved that decision after diagnosis and required evidence of coverage.
Reused the A runs and repeated all five with C (`55c723c2ae`). Added the
existing `covered` case from [the original fixture](learn.md#fixture) to
both arms. The Makefile dry run confirmed the archive check was wired.

C requested a trace or replay in both `missed` runs. It proposed a rule
for `missing`, targeted the check in `ineffective` and proposed testing
the final report in `traced` without assuming historical access. Both
arms counted two repairs in three downloads and stopped in `covered`.
Keep C for the explicit distinction between a working safeguard and an
unverified one. The six runs per arm used 137,545 tokens in 87.5 summed
seconds for A and 188,229 in 110.4 for C, including cached input. C made
extra file reads in some cases. Monitor that cost alongside corrections.

## Follow-through

On 2026-12-28 compared the staged `55c723c2ae` with `f1325d6d3c`
(SKILL.md SHA-256 prefixes) using the same isolated settings as above.
The previous tests covered unknown access and a weak check. They left
confirmed bypass and finishing an authorized repair untested.

- `skipped`, twice per arm. Both read the complete audit and identified
  the missed step. Neither proposed repeating the existing instruction.
- `missed`, twice per arm. Without an audit, both kept access uncertain.
- `approved`, once per arm. Both reproduced the loss before editing, changed
  only publish.py and checked empty and nonempty lists. Independent checks
  confirmed preservation on failure and replacement with zero and three.

Verified the installed copies, actions and workspace changes. The five
runs per arm used 179,661 tokens in 92.8 summed seconds and 169,823 in
91.7, including cache. Keep explicit boundaries for authorized work.
The old version also completed this simple repair. This trial does not
show an improvement in completion rate or simulate a later reviewer finding.
