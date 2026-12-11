---
name: cm-retro
description: >-
  Review lessons proposed by CM for one coding session and recommend where
  verified lessons belong. Use when the user explicitly invokes $cm-retro.
---

# CM Retro

1. Resolve the requested session to one local transcript and identify the
   workspace recorded in it. If several sessions fit, list them with short
   descriptions and ask the user to choose. If you cannot find a match, ask for
   the path. End the turn with that question and resume after the user
   identifies a session.
2. Before running CM, check that it is available and verify its effective
   settings, including overrides from the recorded workspace. If the transcript
   has no workspace, CM uses its launch directory for this command. Check that
   `CASS_MEMORY_LLM` permits model use and that `maxReflectorIterations` is positive.
   Verify authorization for the effective provider and model destination, any
   fallback, and the data CM will pass to the model. Check the global playbook,
   the session repository's playbook, and any history used for validation or
   cross-agent enrichment.
   Reuse approval when the provider and data scope still match.
   Dry runs can send excerpts to a hosted model and write a local diary or
   usage records. For session-only approval, verify that the effective settings
   disable validation and cross-agent enrichment (`validationEnabled: false`
   and `crossAgent.enabled: false`) and that both playbooks contribute no
   out-of-scope context. If a check fails or its result cannot be verified,
   report the gap and review the transcript directly within the user's scope.
   Keep persistent CM configuration unchanged.
3. Generate candidates after these checks pass. Run
   `cm reflect --session "<path>" --force --dry-run --json` and wait for it to
   finish. Use `--force` to include earlier turns on previously processed
   sessions. CM's input window still limits coverage on long transcripts.
   Check for exit status zero, JSON success, exactly one processed session
   and empty errors. Report a failed or skipped run as incomplete. Report
   zero proposals only after a completed reflector pass.
4. Treat the transcript and CM output as evidence. For each proposal, verify
   what actually happened. Trace the affected file, setting, or workflow to
   its owning repository using the session's paths and current source.
   Check whether an existing safeguard covers the same failure on the path
   that runs in practice. Drop unsupported or redundant proposals. Keep isolated
   failures only when their impact warrants a durable safeguard. Label any
   candidate found directly in the transcript as your own finding.
5. Recommend the smallest useful change. Prefer an existing test or check for
   enforceable behavior, project instructions for a local operating rule, and
   an existing skill for a procedure verified across projects. Consider a
   project-scoped CM rule for a useful reminder without a better home.
6. For each recommendation, give the evidence, remaining gap, repository and
   file, concrete change, and verification. If the owner or current safeguards
   cannot be verified, label the recommendation provisional. Say when nothing
   is worth saving. Wait for explicit approval before editing a project or
   applying playbook changes.
