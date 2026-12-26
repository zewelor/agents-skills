# Trace repeated CI on update branches

- For several green runs for the same update, map the runs to their head SHAs
  and compare commit parents and patches. If the patch is unchanged and the
  parent advances, check when each branch update was pushed against the
  effective `schedule` and `timezone`. Inspect the resolved
  `updateNotScheduled` (default `true`) and automerge mode before changing policy.
- Consider `updateNotScheduled: false` for updates whose branch processing must
  stay inside the schedule. Allow time for CI queueing and execution and, with
  `automergeType: branch`, for another Renovate run to observe success and
  merge. Verify whether the deployed version's update gate already defers
  branch automerge before adding a separate `automergeSchedule`. If the bot
  misses the window, the merge may wait for the next one. Base changes inside a
  window can still cause rebases.
