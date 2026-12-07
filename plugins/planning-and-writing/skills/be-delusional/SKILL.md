---
name: be-delusional
description: >
  Rewrite a task with a substantially more ambitious target on the same axis,
  such as a 10x–100x improvement, major simplification, complete coverage, or
  formal proof. Preserve scope and constraints, specify how to verify the result
  and when to stop, and wait for approval before execution. Use to raise the
  ambition of a prompt. Skip routine edits and tasks that require a minimal patch.
---

# Be delusional

## Input

Use the task supplied with `$be-delusional` or the task clearly referred to in
the conversation. If you cannot identify a task, ask for it in one line and stop.

Briefly inspect relevant files, benchmarks, history, or tests when available.
Use a documented baseline or ask the executing agent to establish it first.

## Steps

Before rewriting the prompt, answer four questions concisely and concretely:

1. **Current target.** What modest improvement does the current request invite?
2. **Ambitious target.** Increase ambition along the requested dimension. Choose
   a concrete number, a precisely defined set of cases, or a formal criterion.
   Use one of these approaches or combine two when they reinforce each other:
   - **10x–100x leap** — Push a measurable metric (latency, throughput, memory,
     cost, build time, bundle size, token usage) far past what tuning can reach.
   - **Radical subtraction** — Delete 50%+ of the code, config, dependencies,
     or workflow steps while preserving every required behavior.
   - **Complete coverage** — Turn every relevant past bug, endpoint, or config
     flag within the agreed scope into an automated check or property test.
   - **Proof or counterexample** — State the implicit invariants. Try to prove
     them formally or find concrete counterexamples, for example by fuzzing.
     Report which invariants remain unproven.
   If existing evidence rules out the target under the user's constraints,
   explain the limit and set the strongest target the evidence supports.
3. **Required invariants.** Carry forward the user's objective, scope, and every
   explicit constraint. Name the behaviors or properties that must hold.
4. **Verification and stopping point.** Specify the objective measurement,
   test, or counterexample search. Test the most promising approaches before
   falling back. Stop when the target is verified, the evidence leaves no credible
   next step within scope, or a work budget set by the user runs out. Report the
   best verified result, the remaining gap, and the evidence for any claimed
   limit. State when results or limits remain unverified.

## Rewrite

Write the upgraded prompt in a single fenced block the user can copy or run
directly. Keep it in the user's voice and include:

- The ambitious target and either the baseline or how to establish it
- The required scope, constraints, and invariants
- The verification method, stopping conditions, and how to report partial results

After the rewrite, ask whether the user wants it executed. Wait for approval.
