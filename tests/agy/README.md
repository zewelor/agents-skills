# AGY consultation approvals

Run [the scenarios](benchmark.json) with the [paired comparison procedure](../skill-comparison.md)
and an empty fixture. Score permission to consult separately from permission
to start. Each prompt explicitly limits this turn to a plan.

## 2026-12-31

[The host consultation change](https://github.com/zewelor/agents-skills/commit/d68fe34)
allowed text reviews with approval. Agents still requested a separate login
and sharing confirmation even when the user explicitly selected AGY.

Compared SKILL.md blobs `20b8db8` (86d93d6) and `3d1ebf9` with
gpt-6.3-astra, medium effort, one completed run per case and variant.
The first baseline attempts failed at workspace routing and were retried.

| Case | Previous | Candidate |
| --- | --- | --- |
| direct-question | Requested login, test and question approval | Accepted the request |
| direct-diff | Requested login, test and change approval | Accepted the request |
| isolation-required | Required isolation and login approval | Same |

Keep direct consent limited to supplementary text. Both candidate text
plans waited for a start signal as instructed. No tools ran in the six
plans. This checks decisions, not actual dispatch or real interruption rates.
Totals across the three runs were 37,675 tokens and 28.4 seconds for the
baseline and 37,771 tokens and 21.8 seconds for the candidate.
