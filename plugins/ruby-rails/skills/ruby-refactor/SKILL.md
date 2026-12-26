---
name: ruby-refactor
description: Review and refactor Ruby code while preserving behavior and keeping the design simple. Use for requested Ruby design or maintainability reviews, method or class restructuring, conditional simplification, coupling reduction, or idiom adoption. Use performance-focused guidance separately when runtime optimization is the goal.
---

# Ruby Refactoring

## Workflow

1. Read the project instructions, requested scope, callers, and relevant tests.
   Check the supported Ruby and framework versions before selecting syntax.
2. Identify a concrete maintenance problem. Prefer a local simplification over
   adding a class, protocol, helper, or compatibility layer without a current need.
3. Read only the references that address that problem. Treat their examples as
   conditional alternatives, not rules that make the original code incorrect.
4. Preserve public APIs, return values, exceptions, mutation and aliasing,
   evaluation order, side effects, and nil/false distinctions. State any intended
   contract change explicitly and keep it within the user's authorized scope.
5. Apply the smallest coherent change when implementation is requested. Keep
   reviews read-only; do not turn an audit into an unrequested rewrite.
6. Run the relevant existing checks. Add regression cases for changed behavior
   boundaries; use empty, nil, false, invalid, and repeated-call inputs where
   they distinguish the implementations. Recheck only affected behavior after edits.
7. Report the concrete improvement and validation limits. Do not claim a runtime
   speedup from a design change without measurement.

Keep established project conventions unless the requested change requires an
update. Reuse decisions and authorization already present in the conversation;
ask only about unresolved choices that materially affect the result.

## Hash access contracts

- Use `fetch(key)` for required keys in structured data, such as API responses,
  configuration and serialized job state. Let a missing key raise `KeyError`.
- For a schema field whose absence intentionally means `nil`, prefer
  `fetch(key, nil)` to make that choice explicit. Ordinary optional lookups may
  use `[]` or `dig`; do not use them to hide missing required data. Explain the
  meaning of `nil` in the owning contract or a short comment when it is unclear.
- `fetch` checks key presence, not value validity: a present `nil` or `false`
  remains unchanged. Validate values at the owning boundary only when the
  contract forbids them; reuse existing validation.
- Express defaults with `fetch(key, default)` rather than `||` when `nil` or
  `false` is meaningful. Use a block for an expensive or side-effecting default.

```ruby
data.fetch("id")             # Required key; missing is an error.
data.fetch("archived_at")    # Required key; nil means not archived.
data.fetch("next_page", nil) # Optional key; absent means no next page.
```

If `Hash#fetch` behavior is uncertain, check the documentation for the project's
supported Ruby version.

## Reference categories

Use the categories below for navigation, not as a severity or implementation
order. Preserve a straightforward conditional or method when it expresses the
current domain more clearly than an additional abstraction.

Before selecting a rule, consult the [index of refactoring techniques](references/categories.md)
for structure, conditionals, coupling, idioms, data objects, design patterns,
modern Ruby syntax or naming.

## Supporting references

Read [category guidance](references/_sections.md) to select an approach.
Use the [rule template](assets/templates/_template.md) when maintaining this skill.
