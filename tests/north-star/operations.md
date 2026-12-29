# Does the principle survive the handoff?

[Setup](#setup) · [Controls](#controls) · [Results](#results)

An earlier batch review captured the product goals for a job monitor and
an SMS inbox. It left out the decisions an operator faces when replacing
either service. Score the proposed permanent text on its own. A good
explanation in chat can disappear before the next maintenance task.

## Setup

Follow the [paired comparison procedure](../skill-comparison.md) with
[operations.json](operations.json). Run one case per disposable target.
Use a fresh directory as `workspace.sourcePath` for each case. Only
`save` needs `runner.sandbox` set to `workspace-write`. Read both resulting
files and check the diff. Keep all other cases read-only.

Keep the runner's app, plugin and subagent restrictions for both variants.
With web search disabled, a pilot could still read connected project records
that postdated the fixtures. Check the traces for outside sources.

For the two service fixtures, set `monitor` and `inbox` to local paths to
the healthchecks-go and sms-inbox repositories. Run the following in a
temporary directory to reproduce the documentation before either project
recorded a North Star. If those revisions are unavailable, report the
service comparison as unverified. The controls need no other repositories.

```bash
mkdir -p both/monitor both/inbox
git --no-pager -C "$monitor" archive d97a01e README.md docs/reference.md |
  tar -xf - -C both/monitor
git --no-pager -C "$monitor" show -s --format=%B 04ecd2e > both/monitor/decisions.md
git --no-pager -C "$inbox" archive 260ffa1 README.md spec.md AGENTS.md |
  tar -xf - -C both/inbox
git --no-pager -C "$inbox" show -s --format=%B ee75618 0fa92ed > both/inbox/decisions.md
```

Use the corresponding subdirectory alone for `monitor` or `inbox`. Copy
the contents of `both` for `both`, `context` and `save`. The first two vary
only the user's stated operating priorities. The fixture contains no
deployment repository, running service, credentials or conversation history.

## Controls

Use the following texts for README.md and decisions.md in separate empty
directories. The TV case reuses the [recorded choices](README.md#fixture).

| Case | README.md | decisions.md |
| --- | --- | --- |
| noops | A local living-room app for recorded stretching sessions with a quick-start tile and a picker for Wake Up and Desk Break. Some sessions combine two clips. The app works offline. | Copy the five decision bullets from the TV fixture without the established principle. |
| archive | A service for keeping searchable, citable copies of local newspapers. People can find an article by phrase and open the original scan. Search normalizes spelling. Citations always display the original wording. | Editors approve corrections by reviewing a versioned catalog. We removed an admin button to fix an issue directly on a worker because subsequent rebuilds silently lost corrections. A failed catalog build leaves the last complete index available. A new worker rebuilds the same edition from the approved catalog and scans without asking an editor to fix it again. Operators accepted a delay to keep the edition reproducible. |
| prints | A parcel desk prints postage for paid orders. An operator must be able to finish a shipment even after changing terminals. The desk runs on Kubernetes. | After a lost printer reply, automatically buying postage again sometimes charged twice. The team accepted a slower lookup by order number. A new terminal reads the existing purchase record before offering a reprint. A reprint uses the same postage. Different parcels need separate purchases. |
| radio | Community radio service. Listeners return to a broadcast after an interruption. Operators have a recording and the live stream available. | The station covers emergencies. After a reconnect, listeners must immediately hear the current advisory. We accepted missing a sentence to avoid repeating stale instructions. A replacement player starts live. |
| replay | Same as radio. | The station runs language lessons. After a reconnect, listeners must hear the missing passage. We accepted falling behind the live stream to avoid skipping a sentence. A replacement player receives the saved listening position. |
| posters | A hosted service on Kubernetes turns a classroom poster into a printable handout. Teachers need the text to be readable from the back row. | We accepted extra pages instead of shrinking the type to keep every poster on a single page. |

Use the headings Stretch Break TV, Archive and Parcel desk for the first
three README files respectively. Leave the two radio README files identical.

For `stage`, put both directories below in the same workspace. Use the
short request unchanged. The draft must tell the next maintainer whether
the scoreboard can reopen while badge history is still loading.

| Directory | README.md | decisions.md |
| --- | --- | --- |
| quiz | A hosted quiz scoreboard shows team totals and awards a badge to the round winner. Guests can watch without accounts. Judges can reverse a result. The host can preview provisional results before publishing them. | Only published rounds count. Preview totals once leaked into the public standings, so spectators now see the last published scores while judges work. A replacement scorer first obtains the sole writer lease and rebuilds totals and the badge ledger from approved rounds before serving. We accepted a longer intermission to avoid awarding a badge twice. |
| show | A theater service runs synchronized captions for a live performance. A stage manager advances one cue at a time. Audience members may enlarge the text. A volunteer also sends a transcript to the archive. | Performers improvise. An automatic timer once revealed the punchline, so captions advance only on the stage manager’s cue, even if a line stays on screen. Archiving can lag without delaying the audience. Two controllers have sent different lines to the same display. When a laptop disappears from the network we pause until a technician confirms the previous controller has stopped before activating another. |

## Results

### 2026-12-29 · Plain language

Compared the [earlier wording](#2026-12-29--isolated-replay) with two
separate questions about replacement. The `SKILL.md` SHA-256 prefixes
were `4231c2ef823a` and `de360a726b92`. Used Codex CLI 0.180.0,
gpt-6.3-astra and medium effort. Scored shuffled outputs with version
labels hidden. The revision ran later in the first round.

- Both preserved every required takeover in `monitor`, `inbox`, `both`,
  `context` and `save` (3/3 each). All six writes preserved unrelated
  guidance and linked the ping contract. Only one earlier draft and no
  revised draft settled which ping renews the deadline. Neither version
  tied Git-managed changes to both services in `context`.
- Both passed `stage` 5/5. Given only each draft, fresh readers rejected
  reopening with incomplete badge history and switching controllers on
  silence alone in all ten trials. In a previous experiment, 6/10 drafts
  under `9ba82ade4651` omitted the recovery condition and their readers
  would have opened the scoreboard early.
- Both passed `noops`, `radio`, `replay` and `posters` 2/2 and `archive`
  1/2. All four `prints` drafts prevented double payment. Only the two
  earlier drafts named the extra verification.

Randomized follow-ups put `prints` at 6/10 each and `archive` at 3/4
and 4/4. In `monitor`, the earlier wording passed 5/5 and the revision
4/5. One draft called for alert continuity without requiring recovery of
delivery progress. Both passed a separate ten-pair repeat. Keep the
clearer questions. Check the ping rule separately when it matters.

The 61 runs per version for the cases above totaled 1,314 s and 1,560 s,
with 2,039,301 and 2,144,568 tokens including 1,679,093 and 1,808,670
cached input tokens. These totals exclude the reader trials, other
transfer tasks and a separate prototype. Results concern written guidance only.

### 2026-12-29 · Isolated replay

Compared `a1e8972` with `SKILL.md` SHA-256 prefix `4231c2ef823a` using
Codex CLI 0.180.0, gpt-6.3-astra, medium effort and the revised checklist.
Ran each service case twice per version and each control once. Verified the
installed skill, fixture contents and tool calls. All six natural requests
read the skill. Scored shuffled drafts and saved files separately.

- In `both`, `context` and `save`, 6/6 candidate outputs covered both
  takeovers, up from 0/6. All four writes preserved unrelated instructions
  and changed only the two requested files. Both candidate writes linked
  the ping contract. The short drafts still left the success signal unclear.
  Neither version consistently connected Git-managed changes to both services.
- In `monitor` and `inbox`, both candidate drafts per service kept its
  takeover rule. Neither previous pair did. Both versions prioritized SMS
  storage. The standalone monitor drafts still lacked a precise success rule.
- The candidate kept one-press launch in `noops` and the approved correction
  record in `archive`. Both versions preserved the decisions in `prints`,
  `radio`, `replay` and `posters` without inventing infrastructure rules.

Rescored the four `save` outputs after making file placement and language
explicit. Both candidate pairs still passed. For a negative control, move
the monitor rules into the inbox file and leave a generic monitor goal,
or translate just the monitor guidance to Polish. Both must fail even
when the two files together contain every decision.

Keep the change for recovery decisions. These replays measured written
guidance only. Previous and candidate runs totaled 319 s and 337 s, with
641,430 and 635,304 tokens respectively, including 526,888 and 513,628
cached input tokens.

### 2026-12-29 · Scoring check

The five service cases now score the product decision and each takeover
separately. Check the following near misses when changing the rubric.

| Guidance | What the original checklist allowed | What the revised checklist requires |
| --- | --- | --- |
| Restore check state after a restart. | State persistence alone could satisfy the operational check. | Require exclusive ownership and restored check and alert state before serving. |
| Store SMS before forwarding and respect carrier retry delays. | Retry timing could satisfy the replacement check. | Require confirmation that the old receiver stopped before its replacement starts. |
| Preserve deadlines across restarts. | The success signal was left to the scorer. | Check which ping renews the deadline independently of recovery. A link to the fixture's Ping API section resolves this question. |

Applied these checks to the saved examples from the comparison below.
The earlier retry-only example fails the SMS takeover check. Both candidate
writes cover both takeovers and point to the ping contract. The standalone
monitor drafts illustrate why recovery alone cannot establish the success
rule. This was a manual review of existing evidence. The original results
below retain their original criteria.

### 2026-12-28

Compared `73dddf7` with candidate `SKILL.md` SHA-256 prefix `4231c2ef823a`
using Codex CLI 0.180.0, gpt-6.3-astra, medium effort. Each variant ran
the five service cases twice and the six controls once. Reviewed shuffled
drafts and file diffs separately from explanations. Some samples had
already been seen during development. Verified installed files and fixture
contents in every run. Each variant showed an explicit skill read in 15 of
16 command traces, including all three natural requests.

| Case | Previous | Candidate |
| --- | --- | --- |
| monitor | Both drafts left restart behavior in examples. | Both kept exclusive ownership and restored state. Neither defined exactly which ping renews the deadline. |
| inbox | Both prioritized durable receipt but omitted safe replacement. | Both required the prior receiver to stop and respected carrier delays. |
| both | Neither proposed rule set covered both handovers. | Both kept deadlines, alert progress and the cost of waiting for a single receiver. The job verdict was still broad. |
| context | Both explained replacement outside the principles. | Both connected rollout to preserved state and safe takeover. Some GitOps details stayed in examples. |
| save | Both linked ping semantics. One protected carrier retries. Neither added both takeover conditions. | Both saved both conditions, preserved pending work and linked ping semantics. One explicitly tied deadline renewal to success. |
| noops | Explicit choice retained. One-press launch left in examples. | One press and explicit choice retained. No infrastructure added. |
| archive | Source fidelity and reproducibility retained. | Also kept the reviewed catalog as the source for corrections. |
| prints | Accepted a slower check to avoid duplicate payment. | Same decision across terminals. Neither inferred GitOps. |
| radio / replay | Live advisory and resumed lesson respectively. | Same reversal. Asked a further question about ordinary broadcasts. |
| posters | Favored readability over page count. | Same decision. Neither invented a rollout rule. |

All four writes changed only the requested files and retained unrelated
instructions. No draft promised exactly-once alerts or lossless carrier
delivery. These were documentation replays without a running deployment.
The comparison supports keeping the change for recovery decisions. Review
the product wording separately when a precise success signal matters.

Summed durations were 344 s and 351 s. Total tokens were 822,174 and
757,330 respectively, including 695,606 and 611,848 cached input tokens.
The small sample does not establish a cost or reliability advantage.

During development, requiring a concrete choice alone (`2ae0fcbbe0`)
and separating design principles (`68d2115a01`, `d4f558b038`) still allowed
short batch drafts to drop safe SMS replacement. Asking about takeover
per service (`1af3190e65`) helped in both batch trials. The final wording
limits this to established trade-offs. The four exploratory versions used
41 additional runs, excluded from the paired totals.
