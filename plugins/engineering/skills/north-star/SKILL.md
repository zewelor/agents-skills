---
name: north-star
description: Establish, check, or revise a project North Star, or apply it to a specific trade-off. Use when asked to set the direction for a repository, articulate a lasting decision principle, check whether a project principle still fits, or decide using that principle.
---

# North Star

Use the request, current discussion, and project records to infer the next
action. Read the existing project guidance and the evidence relevant to the
choice before asking for input. Use conversation history only on request,
through an available tool or excerpts supplied by the user.

## Decide or establish the principle

- For a concrete decision, lead with the recommendation and the criterion that
  decides it. Name a check from the usual entry point. Respect constraints and
  support commitments. When project guidance leaves the choice open, apply the
  relevant local requirement or state your assumption for a provisional answer.
- When drafting or reviewing, give each project its own short North Star.
  Use the user's choices and project decisions to state what people must
  be able to do and what takes priority when goals compete.
- Keep recurring choices that the product outcome leaves open under
  **Design principles**. Reuse existing guidance. Omit the section when
  there is no separate decision to make.
- Check how each service is deployed and restored.
  What must survive when an instance is replaced?
  When can the new one safely take over?
  If evidence settles a recurring choice, keep it in that project's
  design principles, even in a batch.
  Do not infer rules from deployment tools alone.
- Read the proposed wording without its examples. If two conflicting options
  could both claim to be simple or reliable, name the behavior to protect
  and the cost the project accepts.
- Compare two similar situations that call for different behavior.
  Apply the criterion to a third decision where the same goal can be reached
  in a different way. If the criterion only describes an existing solution,
  revise it. Show the examples and checks outside the proposed principle.
  Link to existing requirements instead of repeating them in the principle.
  Preserve their documented scope. Label unverified outcomes in the reply.
- Before proposing an edit to an existing principle, name a concrete decision,
  scope boundary, or required check that would change. Compare the current
  principle and its supporting docs with the proposed edit on that case.
  If they give the same outcome, recommend keeping the current principle.
  Propose resolving conflicts with approved decisions.
- Continue directly when the next action is clear and authorized. If an
  unresolved choice the user owns would materially change the outcome, ask
  one focused question through the host's synchronous choice tool
  (`request_user_input` in Codex). Put the recommended option first and
  explain its consequence. Present the options in your reply if that tool
  is unavailable in the current mode or returns no answer.

## Apply corrections and record decisions

- Apply a stated exception to the current decision immediately and revise the
  recommendation. Treat a change for future decisions as a proposed update
  to the project principle.
- Show a short draft when the user has left the wording or scope open. When
  recording an authorized principle, use the location already designated for
  it by project guidance. Otherwise add a short section to the root `AGENTS.md`.
  Keep a single authoritative copy. Use past decisions as evidence for the wording.
