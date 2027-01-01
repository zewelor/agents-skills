# Open questions for `$learn`

## Herdr Spaces, local pickup and cleanup · 2027-01-01 · Open

**Problem.** The user likes parallel work and reviewing one change at a time.
They had to repeat where to bring the next change, ask which changes were
already published and remind the coordinator to start cleanup. Some Spaces
were correctly retained because a local commit had yet to reach its target.

**Hypothesis.** With [numbered pickup](../../plugins/engineering/skills/force-delegate/references/herdr.md#receive-packages-in-the-users-checkout),
`$engineering:force-delegate paczki 1 2`, then `next` and `commit` should
usually suffice for two independent local changes.
The coordinator shows what is ready here, what is waiting elsewhere and
[what still prevents cleanup](../../plugins/engineering/skills/force-delegate/references/herdr-cleanup.md).
The user can spend the conversation on the changes themselves.
The [decision replay](README.md#pickup-comparison-2027-01-01) only tested
what agents said they would do. Real use remains unmeasured.

### Questions for the next review

1. How often did the user have to repeat where, when or in what order to
   bring a change over? Did the first eligible change appear locally on time?
2. How often did the user have to remind the coordinator to start cleanup
   once delivery was verified and cleanup was safe? For retained Spaces,
   could the user tell what was blocking removal?
3. How often did the user need to reconstruct the queue or ask whether a
   local commit had actually reached the target? Check what the previous
   update made clear. “Co dalej?” can also mean choosing new work.
4. How many messages went to avoidable coordination versus technical
   decisions? Did the user still write the whole procedure at launch?
   Did longer updates or repeated reviews shift the effort elsewhere?

### How to judge the result

- Find batches by the work described, including requests that spell out
  the steps. If only long requests worked, distinguish a hard-to-discover
  shortcut from one the agent ignored.
- Start with two completed batches of at least two changes as a first
  look. Compare similar earlier batches within scope if available. Verify
  which version actually ran. A source change alone proves no rollout.
  Separate automatic pickup from `na sygnał` and local-only work from
  publication. Show unknown versions, outcomes and missing comparisons.
- Report affected batches / comparable completed batches and the number
  of reminders by cause. Count a batch once overall. For cleanup include
  only batches with a verified opportunity to act during an active session
  or on resumption. Separate mixed or unclear messages from clear evidence.
- Exclude required approvals, deliberate `next` or manual pickup, Sheprd
  confirmations and new requests from avoidable reminders. A question
  about the implementation is useful review. Silence alone proves nothing.
- Check that only the intended change reached review, approvals held and
  unrelated work survived. Flag any violation even if messages decreased.
  Ask which interruption still cost the user most. If pickup and cleanup
  worked, keep them. If reminders recur, isolate the missed decision before
  proposing a test. Keep uncertain questions open.

On request, append a dated finding with counts, a sanitized example,
counterevidence and the decision to keep, revise or close the question.
Link a regression case only once the failure can be reproduced.
