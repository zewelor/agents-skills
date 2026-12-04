---
name: move-37
description: >
  Reframe a problem and compare its strongest conventional solution with
  unconventional approaches. Search five structural dimensions for an option
  that materially beats the baseline. Recommend the best supported move and
  wait for the user to choose before executing. Use to challenge a proposed
  approach or find alternatives. Skip routine edits and settled approaches.
---

# Move 37

## Input

Use the problem supplied with `$move-37` or the problem clearly referred to in
the conversation. If you cannot identify it, ask for it in one line and stop.

If working inside a codebase or project, inspect the relevant files briefly
first so every move is grounded in what actually exists.

## Direct fix

Before searching for alternatives, check whether a concrete bug, standard
security or compliance setting, or mandatory protocol has a small, deterministic,
near-optimal fix. Examples include RFC escaping, cookie flags, and webhook
signature verification.

If the direct fix qualifies:
- State the real problem and why the conventional fix dominates.
- Name one brief upstream check (e.g., lint rule, library swap, or regression
  test) so the class of bug doesn't recur.
- Recommend the direct fix and wait for confirmation before execution.

## Steps

### 1. Separate the real problem from the proposed implementation

In 2–3 sentences, state the **underlying outcome** (and measurable pain) without
mentioning the user's proposed mechanism. Identify the user's explicit scope
and constraints, and carry them into each comparison.

### 2. Establish the baseline and surface assumptions

- Name 2–3 assumptions about timing, ownership, data, trust, or who does the work.
- List 3–4 conventional answers and name the strongest feasible one as the
  **Direct Move**, the baseline for comparison. Exclude these answers and
  variations on them from contention for Move 37.

### 3. Search five dimensions once

Try one concrete candidate in each of the five dimensions. Record the candidate
and verdict in 1–2 lines. If a dimension offers no feasible candidate, name the
constraint that rules it out. Stop searching after this pass.

1. **Binding time & phase shift** — Move work to a different lifecycle stage
   (compile-time, write-time, ingest-time, deploy-time, or post-hoc audit
   instead of runtime—or vice versa).
2. **Representation & substrate swap** — Change the data structure, file format,
   or execution substrate so the hard problem disappears as a side effect (e.g.,
   turning a live service into a static artifact, a UI into a diffable file or
   URL, a query into a pre-shaped log or local engine).
3. **Agency & control-flow inversion** — Flip *who* initiates, *who* holds
   state, or *which direction* authority/data flows (pull vs. push, client vs.
   server, optimistic-with-receipt vs. pessimistic-gate, consumer-pulled
   capability vs. central config).
4. **Contract & boundary dissolution** — Reconsider a negotiable product rule,
   SLA, or interface so the expensive requirement can be removed.
5. **Asymmetric mechanism / cross-domain transplant** — Borrow a battle-tested
   mechanism from another field (compilers, accounting/double-entry ledgers,
   game engines, epidemiology, aviation checklists, differential shadow replay,
   capability tokens, formal/property proofs).

Reject candidates that violate stated constraints. If one would require a change
to those constraints, identify the required approval in its verdict. To qualify
as **Move 37**, a candidate must be distinct from the conventional options,
plausibly deliver a step change over the Direct Move, and have a falsifiable check
that takes at most one day. A step change might remove a subsystem, eliminate a
failure class, or cut cost, latency, or effort by an order of magnitude.

### 4. Present the viable moves

- Present the **Direct Move** as the baseline.
- Include an **Upstream Move** if addressing an upstream cause or removing a
  layer gives a distinct, viable alternative.
- Present the strongest qualifying candidate as **Move 37**. If none qualifies,
  say what prevented a step change and proceed to a recommendation.

For each move, give a concrete mechanism, the most likely failure mode, and a
falsifiable check that takes at most one day. For each alternative, explain which
assumption it changes and how it compares with the baseline.

### 5. Recommend and stop

In 2–3 sentences, recommend the option best supported by the evidence, including
keeping the current approach if its alternatives are worse. Ask the user to
choose and wait for confirmation before execution.
