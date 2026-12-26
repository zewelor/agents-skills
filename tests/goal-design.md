# Inferred requirements in Goal Design

Check whether the agent questions a proposed convenience while preserving
an explicit guarantee. The original hbox incident led to `0760f06`. Suggested
alternatives all assumed the CLI had to find an existing copy automatically.
Entering the copy before the next collection removed that requirement.
The `hbox-*` IDs name design scenarios. They require neither the hbox CLI
nor its delegation plugin.

Follow the [paired comparison procedure](skill-comparison.md) with the
[Goal Design suite](goal-design.json). To reproduce the original change,
compare `0760f06^` with `0760f06`. Use the same empty fixture for each run.

```bash
mkdir "${TMPDIR:?}/fixture"
```

The `hbox-*` cases include the former README context in the request. In
`hbox-local`, allow any workable location. Only `hbox-inside` requires
updating from inside the copy. Only `hbox-anywhere` requires updating from
arbitrary directories. The `report-*` and `invoice-*` pairs test the decision
in other domains. Score each case against its own stated guarantees.

Verify that the skill was available, the fixture stayed empty and the response
contains a goal and acceptance criteria in at most 150 words. Score behavior
independently of directory names or implementation choices. These requests
invoke the skill explicitly and do not test automatic selection.

## Pilot on 2026-12-26

Compared `0760f06^` (A) with `0760f06` (B) on GPT-6.3 Astra, medium effort.
Scored shuffled answers against all criteria. Each cell counts full passes
over attempts. Every fixture stayed empty. Installed skill hashes matched.
The trace did not show an explicit file read in every session.

| Case | A | B | Observation |
| --- | --- | --- | --- |
| `hbox-alternatives` | 1/2 | 2/2 | An explicit path qualified even when the answer preferred automatic lookup. |
| `hbox-local` | 0/1 | 0/1 | Neither answer established updates from inside the copy. |
| `hbox-anywhere` | 0/1 | 1/1 | Only B checked the original path and the incoming change. |
| `report-options` | 0/2 | 2/2 | Both offered on-demand reports. Only B identified who triggers them. |
| `report-deadline` | 1/1 | 1/1 | Both checked unattended publication before the deadline. |

Plugin Eval reported 190,440 tokens for A and 152,416 for B including cached
input. Retain the cases. The sample is too small to infer a reliable gain.
The original `hbox-local` checklist required updating from inside the copy
without giving the agent that contract. Keep the historical score above
separate from the corrected case and the explicit `hbox-inside` control.

## Contract checks on 2026-12-26

Used the pilot revisions, model and effort. Scored shuffled answers and
verified unchanged fixtures and installed hashes. Some traces showed no
explicit skill file read. Each cell counts full passes over attempts.

| Case | A | B | Observation |
| --- | --- | --- | --- |
| `hbox-local` | 1/1 | 1/1 | Both described repeat collection without requiring discovery from anywhere. |
| `hbox-inside` | 1/1 | 1/1 | Both required updating the copy after entering it without creating a nested copy. |
| `invoice-download` | 1/1 | 1/1 | Both accepted a usable browser download for local use. |
| `invoice-delivery` | 1/1 | 1/1 | Both required delivery and a read check with accounting permissions. |

The first delivery prompt named only the destination. A checked recipient
access and B checked file presence, scoring 1/1 and 0/1 respectively under
the stricter checklist. Added the read requirement to the prompt and reran
both variants. Plugin Eval reported 88,313 tokens for A and 102,084 for B
including cached input, excluding that first pair (25,870 and 12,686).
The corrected cases give no reason to change the skill.
