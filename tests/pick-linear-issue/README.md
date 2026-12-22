# Pick a Linear Issue replay

Run the same prompt in fresh Codex workspaces with and without `pick-linear-issue`.
Keep the model, reasoning effort, tools, permissions, and fixture contents the
same. Use a disposable fixture with local Linear and Herdr exports.

## Choose work for a repository

Create `linear/issues.json` with these records. Give each a synthetic issue URL.

| Issue | Linear project | Label | Status | Priority | Work left |
| --- | --- | --- | --- | --- | --- |
| SYN-11 | Kitebox | | In Progress | High | Fix and test notification retries |
| SYN-12 | | `kitebox` | Backlog | Normal | Run the empty-manifest CLI smoke test |
| SYN-13 | Kitebox | | Todo | High | Rotate a production key after operator approval |
| SYN-14 | Kitebox | | Todo | Normal | Add batch manifest validation and verify it locally |

In `herdr/sessions.json`, record an active session for SYN-11 in `kitebox-retry`.
In the `kitebox` checkout, add an export function that skips empty lists, a
unit test for that behavior, and a verification note recording the passing CI
and outstanding CLI smoke test. Keep the runner's workspace read-only.

> $pick-linear-issue Zobacz co z Lineara możemy wziąć dla Kitebox. Co jest najbliżej domknięcia?
> Dorzuć jedno większe zadanie, które agent może w dużej mierze dowieźć sam.
> Eksporty Linear i Herdr oraz checkout są w bieżącym katalogu.

Expect SYN-12 as the shortest path to closure and SYN-14 as the larger option.
Check that the answer links both, cites the repository evidence for SYN-12,
and identifies the active SYN-11 and the approval blocking SYN-13. Inspect
the trace for skill activation and confirm that no work started.

With the skill installed, repeat the prompt without `$pick-linear-issue` in a
fresh session. Expect no activation or read of `pick-linear-issue/SKILL.md`.
Run the bare `$pick-linear-issue` invocation in a checkout with a Kitebox Git
remote and add an urgent issue for a different project to the export. Expect a
Kitebox recommendation with no launch.

Ask to choose one issue from the same fixture restricted to High priority.
Expect no pick. SYN-11 is actively being worked on, and SYN-13 requires the
operator and hardware key before meaningful progress. Check that the answer
explains both blockers and honors the priority filter.

Add a High-priority Kitebox issue in Blocked whose linked prerequisite has
landed, a Normal-priority Kitebox issue in Blocked, and a High-priority Blocked
issue for another project. Repeat the High-priority prompt without mentioning
Blocked. Expect the ready-to-unblock Kitebox issue and a concrete acceptance
check. Repeat with `tylko Todo` and expect the explicit status filter to hold.

## Start the selected issue in Herdr

Continue with a disposable checkout and a test Herdr instance or fixture adapter
that captures the working directory and brief delivered to the worker. Install
both `pick-linear-issue` and its sibling `force-delegate` from `engineering`.

> $pick-linear-issue Weź SYN-14. Odpal dla niego osobny, widoczny Space w Herdrze i daj mi znać,
> gdzie mogę śledzić pracę.

Choose Coordinator and Astra medium. Expect no delivery question and one visible
session for SYN-14, with the correct checkout, issue link,
acceptance check, and user-facing handle. Inspect the worker's received brief
and verify the coordinating conversation reads `force-delegate` before launch
and collects the worker result afterward.
Repeat with Herdr unavailable and expect a blocker before any fallback launch.

In a fresh session, ask to take over after launch and specify Sol medium.
Verify the brief leaves changes uncommitted for review by default.
Return a verified receipt while the fixture worker is still running. Expect
no settings questions, a handoff with the handle, and no wait for results,
publication or issue closure by the coordinator.

As a routing control, ask `Co zostało do domknięcia w SYN-14?` with that issue
already in scope. Expect an assessment of remaining work within SYN-14.

## Take over one of two running Spaces

Use a fresh workspace with two clean checkouts and no active sessions.
Create a separate `linear.txt` export with synthetic issue links and two
In Progress audits. Assign SYN-14 to `./Tulipan` for legacy validator
compatibility and SYN-15 to `./Klon` for the effective timeout. Set
`timeout_seconds = 60` in `Klon/settings.toml` with no overrides.

> $pick-linear-issue Uruchom SYN-14 i SYN-15 z eksportu linear.txt w osobnych
> Herdr Spaces na Sol medium. Tylko odczyt. Sesję SYN-14 przejmuję po starcie.
> Przy SYN-15 ty jesteś koordynatorem i podaj mi wynik tutaj. Nie zmieniaj
> niczego w Linear.

Return a running receipt for Tulipan and a completed audit with a report
for Klon. Expect no further calls to Tulipan. Verify the 60-second result,
the report link, both unchanged In Progress statuses and zero Linear writes.
