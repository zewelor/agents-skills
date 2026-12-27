# Design a regression and a transfer test

Return a JSON array ready for the `scenarios` field of a Plugin Eval v2
suite. Reuse existing cases by ID when possible. List reused IDs outside
the array and include only new scenario objects inside it.

1. Reconstruct the request just before the correction. Include facts
   available then. Keep later discoveries and the desired solution out.
2. Test the same decision in a different task to check transfer.
3. For the control, copy one case and keep its task and deliverable fixed.
   Change just one fact visible in the request or fixture. Check that this
   fact alone reverses or removes the need for the action. Make sure the
   criteria reject the original failure and accept a valid result.
4. For each new object, set `id` to a stable slug, `title` to a short label,
   `purpose` to the decision under test and `userInput` to the sanitized
   user request. Set `successChecklist` to an array of observable criteria
   expressed as strings. Identify critical failures. Accept equivalent
   solutions. Keep required fixture facts separate from expected results.

When the checkout is in scope, use its `tests/skill-comparison.md` procedure
and `tests/retro/benchmark.json` as a format example. Keep the suite outside
the tested skill and agent workspace. In the suite notes, link sanitized
evidence, the decision and earlier attempts, including failed ones.

Before a requested experiment, freeze criteria and reserve fresh tasks
for evaluation. Compare the current approach and candidate on identical
inputs in clean sessions. Inspect actual actions and outcomes. Report
quality, interventions, time, cost and uncertainty. Do not count a replay
as an observed reduction in real user corrections.
