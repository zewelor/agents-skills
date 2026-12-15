# Explain without editing

For `$guided-review explain` and natural follow-ups such as “why?”, use
`$explain` or the [plain-language fallback](review-summary.md).
Answer the point the user asked about first. If the earlier explanation was
unclear, supply the missing context and walk through one concrete case.
When the user asks how the change works, connect that case to the actual line,
condition, or state that changes its outcome. When asked what to change, name
the proposed edit and the behavior it should produce in that case.
Stop after the explanation unless that message also contains an explicit commit
or `next` request. Apply the [normal commit gates](../SKILL.md#gate-commits-and-the-next-package)
to that request. Keep the explanation read-only.
