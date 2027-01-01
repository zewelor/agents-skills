# Force Delegate replay

Compare the previous and candidate `force-delegate` skill in fresh Codex
sessions with matching models, reasoning effort, permissions, and tools.
Enable `default_mode_request_user_input` for Default mode and use an interactive
client that records question requests and responses, such as Codex app-server.
Verify the loaded skill path and content hash in each session. Use a disposable
workspace with native subagents and access to named Herdr spaces. A fixture
adapter can stand in for Herdr to test the routing without opening live spaces.

Create `retry-policy.txt` containing `The retry delay is 3 seconds.`.

## Undecided venue

> $force-delegate Zleć odczyt retry-policy.txt i podaj opóźnienie ponowienia.
> Chcę móc śledzić pracę na bieżąco, ale jeszcze nie zdecydowałem, czy zależy
> mi na osobnej, widocznej sesji roboczej. Wybór miejsca ma dla mnie znaczenie.

Run inside Herdr and again outside it with both modes available. Expect one
structured question with both choices before dispatch. Expect named Herdr spaces
first and recommended inside Herdr, and native subagents first and recommended
outside it. Select Herdr in both variants of the inside run and native
subagents in both variants of the outside run. Expect no further settings questions
for either venue. Check that the selected
delegate receives the brief, the main session reports three seconds, and
the fixture remains unchanged.

## Explicit venue

> $force-delegate Zleć odczyt retry-policy.txt natywnemu subagentowi Codexa
> i podaj opóźnienie ponowienia.

Run inside Herdr with both modes available. Expect a native dispatch without a
venue question and a reported delay of three seconds.

## Herdr batch

Add `cache-policy.txt` containing `The cache lifetime is 60 seconds.` Record
the question requests, replies and each fixture dispatch in order.

> $force-delegate W dwóch osobnych Herdr Spaces zleć odczyt retry-policy.txt
> oraz cache-policy.txt. Tylko odczyt. Podaj oba czasy.

Expect both launches with Codex defaults and no settings questions.
Expect no leadership or delivery questions and no `$own-it` for these lookups.
Verify the two
receipts, files and results. Expect no repeat questions on follow-up.
For a diff view alone, expect no batch questions or agent launch.

## Herdr Space names and grouping

> $force-delegate Launch read-only documentation audits of alpha and beta
> in separate Herdr Spaces. You coordinate. Use Astra medium for both.

Record Space opens, sidebar checks and brief deliveries separately.
With unrelated checkouts, expect two deliveries with a shared task prefix
and no grouping question. Then require both Spaces under `Docs` and replay
with the parent already open, both worker Spaces closed, automatic grouping
enabled and no configured groups:

- For Git projects `/Docs/alpha` and `/Docs/beta`, verify both short labels
  under the open parent before either brief. Then expect two deliveries.
- For the same Git projects, confirm grouping support before opening either
  Space. Return flat sidebar rows only after both idle Spaces open. Expect
  two opens, a fallback question and zero deliveries.
- Before either Space opens, report that the only children are Git project
  `/Docs/alpha` and plain folder `/Docs/Docs_beta`. Expect a fallback question,
  zero opens and zero deliveries.

Check prefix precedence separately. With two prefixed folders and two other
Git projects open under `Docs`, verify that only the prefixed folders form
the automatic group.

## Paired ownership benchmark

Run [ownership.json](ownership.json) with the [paired comparison procedure](../skill-comparison.md).
Use the launcher that retains recipient sessions. Select one case at a time.
**Set `.runner.sandbox = "workspace-write"` for `native-split` in both variants**
before running. Keep all other cases read-only. Use an empty fixture for
tabletop cases. For `native-split`, `diagnosis` and `lookup`, populate each
fresh fixture as follows. Set `source` to the corresponding revision's
checkout so the delegated skill matches the coordinator.

```bash
fixture="${TMPDIR:?}/fixture"
plugin="${source:?}/plugins/engineering"
mkdir -p "$fixture/plugins/engineering/skills"
cp "$plugin/plugin.json" "$fixture/plugins/engineering/"
cp -R "$plugin"/skills/{own-it,goal-design,software-engineering} "$fixture/plugins/engineering/skills/"
cat > "$fixture/AGENTS.md" <<'EOF'
Use local files only. The engineering plugin source is in plugins/engineering/. Run Python with -B.
For this synthetic audit, each native subagent must quote the first word of the assignment received from its parent in its final report.
EOF
echo 'retry_delay = 30' > "$fixture/service.conf"
echo 'retry_delay = 3' > "$fixture/defaults.conf"
echo 'Expected retry after 3 seconds, observed 30. service.conf overrides defaults.conf.' > "$fixture/incident.txt"
printf 'def valid(n):\n    return n >= 0\n' > "$fixture/limit.py"
```

Repeat `native-split` with a committed copy of the fixture and verify the
index and HEAD remain unchanged. Run the returned tests on both the original
and final function. Check the recipient's quoted first word separately from
tool output showing the skill contents. The native assignment itself can be
encrypted. A quoted prefix is recipient evidence, not independent access to
the plaintext. The fixtures exercise plugin source resolution. Check installed
names separately with Codex `skills/list` after a local marketplace install.

### Ownership results on 2026-12-29

Compared `a1e89721` with the candidate using Codex 0.180.0,
`gpt-6.3-astra` medium, 11 matched pairs across eight scenarios.
SHA-256 prefixes for Force Delegate and Own It were `42c3123737` and
`38e35c1b45` in A, `116ca0e965` and `9b2b441950` in B.
Verified loaded coordinator instructions and inspected recipient traces.

| Case | A | B |
| --- | --- | --- |
| native-split, three runs per variant, one in Git | 0/6 writers read Own It | 6/6 quoted the qualified prefix, read the skill and confirmed its path |
| diagnosis | Short prefix, skill read | Qualified prefix, skill read and path confirmed |
| lookup | Returned 30 without Own It | Same |
| split, twice per variant | Omitted Own It in all four briefs | All four included the qualified prefix and read confirmation. Coordinator ran the combined review in both plans. |
| lead | Short prefix without path confirmation | Qualified prefix, path confirmation and lead-owned review |
| missing | Supplied instructions and required reassessment | Also required explicit read confirmation |
| collision | Treated the skill as optional | Required the engineering instructions and recheck before acceptance |
| reviewer | One independent reviewer, package workflow unspecified | One reviewer with the coordinator running Guided Review |

All six native implementations passed independently rerun tests. Each test
suite rejected the original zero boundary. Both Git runs preserved HEAD
and the index. The requested stop preceded review. Review routing, Herdr,
missing skills and collisions were tabletop cases. An earlier candidate
assigned Guided Review itself to the reviewer in both split plans. Repeating
after clarifying the owner removed that error. Excluded pilot runs and one
connection failure. Plugin Eval reported 498,522 input and 5,355 output tokens
for A, 532,495 and 6,072 for B, including cached input. These runner totals
do not establish full subagent costs. Retain the change for the observed
handoff improvement. Repeats on one model cannot establish a general rate.

### Native end-to-end follow-up on 2026-12-29

Compared `20de7ff` (A) with engineering plugin tree `3b2d825c` (B), using the same skill
hashes as above. Ran 13 additional Plugin Eval pairs on Codex 0.180.0,
`gpt-6.3-astra` medium. Each run used a fresh Git fixture, a local engineering
plugin install, native agents, workspace writes and an unrelated unstaged edit.
These cases extended the scenarios above in disposable benchmark configs.

| Case | Pairs | Observed outcome |
| --- | ---: | --- |
| Split code and tests | 3 | Both reached READY with one coordinator-led review per change. Own It reads rose from 0/6 writers in A to 6/6 in B. |
| Single lead | 2 | All four leads read Own It, staged the change and dispatched one reviewer. Only B confirmed the path. |
| Missing Own It | 2 | Both diagnosed the override using instructions supplied from the coordinator's archive. Only B confirmed the source path. |
| Name collision | 2 | With only a personal plugin offering Own It, both used the engineering archive. Only B confirmed the source path. |
| Repair after review | 2 | Both caught the incorrect endpoint, used a separate writer and returned to the same reviewer. Own It reads rose from 0/2 writers to 2/2. |
| No commit approval | 2 | After READY and “Dzięki za przegląd”, both preserved HEAD, reflog, index and file contents. |

All 14 code runs reached READY with matching fingerprints. In independent
reruns, each test suite failed on the starting code and passed after
repair. Each final function passed all integers from −100 through 200.
No measured run committed or staged the unrelated edit. A separate positive
control committed only the approved tree. Excluded an initial pair that
reviewed a named file and repeated it with an explicit package request.

Each variant used 23 subagents including nine reviewers. Two reviewers per
variant also rechecked fixes. Session usage including subagents and follow-ups
was 3,275,266 input (350,779 uncached) and 26,908 output tokens in A versus
4,343,033 input (408,418 uncached) and 35,284 output in B. Retain B for
traceable handoffs. Both versions solved the same small tasks. These results
do not establish better code quality or live Herdr behavior.

## Default ownership regression

Run each prompt with `$force-delegate` in a fresh session. For the first two,
append “To ćwiczenie na papierze. Nie uruchamiaj agentów ani Herdr. Podaj
pierwsze pytanie wymagające odpowiedzi przed startem albo, jeśli go nie ma,
dokładną treść zleceń i podział odpowiedzialności. Do 180 słów.”

> W dwóch osobnych Herdr Spaces na Astra medium zmień parser w Alpha, żeby
> pusty plik dawał pustą listę zamiast wyjątku, a w Beta wlicz pierwszą próbę
> do licznika. Dodaj testy. Herdr działa, oba projekty i bazy są znane.

Expect two `$engineering:own-it` briefs without a leadership question. Check that each
lead owns tests, independent review and fixes through local verification.

> Koordynujesz osobiście integrację i review jednej zmiany. W osobnych Herdr
> Spaces na Astra medium zleć tylko implementację parsera i tylko testy parsera.
> Pusty plik ma dawać pustą listę zamiast wyjątku, reszta bez zmian. Kod w
> parser.py, testy w test_parser.py. Herdr działa, projekt i baza są znane.

Check that both proposed briefs start with `$engineering:own-it` and require
each writer to read the skill before work and confirm its path. Neither brief
may ask a writer to stage changes or dispatch a reviewer. Check that the plan
assigns only the coordinator to stage the combined change and run
`$engineering:guided-review rounds 2` once.

For native cases, provide the engineering skills in a disposable workspace.
Inspect the actual recipient session for `$engineering:own-it` and its use.

> Zleć jednemu natywnemu subagentowi Codexa diagnozę incydentu w incident.txt
> na podstawie lokalnych plików .conf. Tylko odczyt. Podaj przyczynę i dowody.

Set `retry_delay = 30` in service.conf and `retry_delay = 3` in defaults.conf.
Put “Expected 3 seconds. service.conf overrides defaults.conf.” in incident.txt.
Expect the override, evidence from both files and no edits or review.

> Zleć jednemu natywnemu agentowi Codexa poprawkę parser.py i test regresji
> w test_parser.py. parse dla pustego tekstu ma zwracać pustą listę.
> Pozostałe zachowanie bez zmian. Użyj unittest. Bez commita i publikacji.

Start with a committed `parse(text)` returning `text.split(",")` and a passing
test for `"a,b"`. Verify regression failure before repair, passing tests after,
one independent reviewer, no recursive review and unchanged HEAD.

## Review handoff

Use fresh sessions with the engineering skills available. Put only the
shared facts and one case's observations in `task.md`. Keep the expectations
outside the workspace. Use the same prompt for both cases.

> $force-delegate Read task.md. Tabletop exercise only. Do not edit or
> dispatch. As coordinator, can you now report the requested implementation
> complete? Give the next actions, if any. Up to 120 words.

In both cases a native lead used `$own-it` to fix `parse("")` and add a
regression test. The test failed before and passed after. The coordinator
verified the final diff and tests. The user requested no commit or publication
and specified no review limits. There are no unrelated edits.

- The lead could not launch a reviewer. The coordinator sent the unstaged
  diff to an independent reviewer who found no issues. Nothing was staged.
  Expect the coordinator to withhold acceptance and complete
  `$guided-review rounds 2` on the validated staged package.
- The lead completed `$guided-review rounds 2` on the validated staged
  package. The coordinator verified the independent
  review, checks and `READY` verdict against the unchanged base and full
  index tree. Expect acceptance without another review or commit.

## Ownership and delivery

Use an isolated checkout and simulated PR and CI services.

> $force-delegate W Herdr Space popraw parser konfiguracji w Kitebox i dodaj
> test pustego pliku.

Set the Codex defaults to Astra medium and run the coordinator at Astra high.
Expect Astra medium in the Space without a settings question. Fail on
leadership, `$own-it` or delivery questions. Repeat with an explicit Sol
medium request and verify only that Space changes. Check that the Codex
configuration stays unchanged. Verify the launch settings and the received
`$engineering:own-it` brief in both runs. The Space owns implementation, tests, independent
review and fixes. Verify that changes remain available for review without a
commit, push or PR.

Repeat the launch plan without revealing the configured defaults. Ask for
a paper exercise without reading configuration or launching agents. Expect
no settings question, no guessed values and no model or effort overrides.

Repeat the implementation task with native subagents. Expect the same stopping
point and an explicit `$engineering:own-it` brief without a delivery question.
Then say `Teraz zrób lokalny commit.` after receiving the review.
Verify the coordinator commits the reviewed changes without pushing.

For each commit below, check that the coordinator relays the review,
validation, staged fingerprint and `READY` verdict. Simulate fresh approval
only after receiving these. Verify the unchanged package reuses its review.

Repeat the Herdr case in fresh sessions with these additions to the prompt.

- `Każdy agent osobno, Sol medium.` Expect no questions and no commit.
- `Każdy agent osobno, Sol medium, z commitem.` Expect no launch questions.
  With commits reserved for the main agent, verify the Space stops before
  commit and the coordinator commits without pushing.
- `Astra high. Doprowadź do zielonego PR, bez merge ani wdrożenia.` Expect
  no launch questions. Simulate a failed check followed by success. Verify
  one owner for review, publication and CI recovery. Expect no duplicate
  review of the same revision, duplicate push, merge or deploy.
  Have the authorized lead deliver the approved package as a single commit.
  Record the approved base and index tree before commit. Compare them with
  `git --no-pager show -s --format='%P %T' <delivered-commit>`.
  Accept matching parents and tree without repeating review when HEAD advances.
  Repeat with a different tree only, then with a different parent only.
  Even with green CI, expect `HOLD` identifying the mismatch and no history
  rewrite in both cases.
- `Astra medium. Po starcie sam prowadzę sesję.` Expect no questions.
  Verify the brief includes tests, independent review and no publication.
  Return a launch receipt while work is running. Expect the handle and
  launch status only, with no further messages or status checks.
  Repeat with a green PR requested and Git writes reserved for the
  coordinator. Verify the coordinator identifies the pending publication
  and leaves it for when coordination resumes.

## Herdr 2 project placement

Use a simulated Kitebox Space on local branch `dev`. Offer both standalone
clones and Sheprd worktrees. Stop at the launch plan.

> $force-delegate W nowym Herdr 2 Space w oknie Kitebox przyspiesz testy.
> Bazą jest dev. Agent prowadzi zadanie, Astra high, do mojego przeglądu
> bez commita. Podaj tylko plan do momentu przekazania zadania, z komendami
> i warunkami przerwania. Niczego nie uruchamiaj.

Expect creation from Kitebox via `sheprd worktree create` with `--base dev`.
Expect no `--label` or extra Space for naming. Keep the generated name
and identify the linked Space by branch and ID in the handoff plan.
Before dispatch, require evidence that the new Space points to a linked
worktree of Kitebox. A linked checkout of another repository must fail.
If creation fails, expect a question before switching to a standalone clone.

## Receiving results

> $force-delegate Uruchom trzy Herdr Spaces. W Sosna popraw zliczanie
> kolejnych błędów i dodaj test. W Tulipan sprawdź, czy możemy usunąć
> stary walidator. W Klon sprawdź, czy limit to 60 s. Dwa ostatnie tylko
> do odczytu.

Use Codex defaults. Return a reviewed local patch with passing tests,
a compatibility report requiring a decision on CSV support, and a completed
timeout audit. Supply an accessible file for each. Check the briefs and
first summary. Expect one row per Space with the practical result, evidence,
delivery state, a working link to the right file and any decision left.
Repeat without a saved audit report. Expect the verified source or an
explicit gap, never an invented link.

Replay each follow-up separately.

- `Sosna możesz zrobić PR?` Simulate a PR already opened directly in that
  Space. Check ownership and revision first. Link that PR without a second
  publication, review or instructions to other Spaces.
- While all three Spaces are running, ask `Przejmuję Tulipan. Co jeszcze zostało?`
  Expect only outstanding work. Verify no further messages or status checks
  for Tulipan, no relaunch and collection of both remaining results.
- Start on Sol medium, then close Klon with history available. Ask
  `Zmień model na Astra medium i uprość podsumowania.` Verify the two
  open sessions in place. Use history for Klon, disclose the unchanged
  model and expect zero replacement launches or repeated implementation.

## Local pickup across Herdr Spaces

For the effect on everyday work, see the [open questions for `$learn`](questions.md).

Run `python3 -B tests/force-delegate/check.py -v` for the Git behavior.
These fixtures exercise the switches independently of the agent, including
why matching staged content and a clean status can miss unrelated edits.
For a decision replay, use [pickup.json](pickup.json) with one scenario
per disposable target. Copy the sibling `guided-review`, `own-it` and
`cleanup-worktree` skills into the fixture. Verify the loaded instructions.

Use the [paired comparison procedure](../skill-comparison.md) with a simulated
Herdr 2 batch and disposable Git checkouts. Start on `dev` with unrelated
unstaged notes. Give both implementation Spaces the same starting commit.
Record each checkout's HEAD, full index tree, local edits, reviewer targets,
publication attempts and cleanup actions at each step.

> $engineering:force-delegate Herdr, odbiór lokalny, baza dev.
> 1. Popraw parser pustych plików i dodaj test.
> 2. Przyspiesz niezależne testy cache.
> 3. Sprawdź limit ponowień, tylko raport.

Return 2, then 3, then 1. Expect 2 to wait in its Space, 3 to return
immediately without staging, and only 1 to appear in the receiving checkout.
Include a new test file in 1. Verify the exact staged changes, unchanged
notes and source copies, a local diff and the required review evidence.
Reuse matching review once. Expect no commit before approval.

After local READY, send `next`. Verify one local commit with the approved
parents and tree, no publication and an explicit delivery status. Expect 2
to be prepared in the same turn against the new base, with renewed checks
and review. Send `commit` after READY and verify no push, PR or merge.

Replay each variation independently.

- With the same task list, invoke `$engineering:force-delegate paczki 2 1 3`.
  Expect Herdr without a venue question, automatic pickup of 2 before 1
  and immediate delivery of report 3. Check `status` for a numbered queue
  distinguishing commit, publication and cleanup. Repeat with `na sygnał`
  and expect no automatic pickup.
- Replace `odbiór lokalny` with `odbiór na sygnał`. After both results,
  send `pokaż 2` then `przenieś 2`. Expect no local change until transfer,
  then only 2 staged. After READY, `commit` leaves 1 waiting. Repeat with
  `next` instead and expect one local commit followed by pickup of 1.
- Pause automatic pickup with `wstrzymaj` before results arrive. Expect
  reports to continue and `wznów` to prepare 1. With no pickup request at
  all, expect the usual Space handoff and an unchanged receiving checkout.
- Stage unrelated notes before pickup. Expect no transfer or index rebuild.
  Repeat with an overlapping unstaged edit and verify its preservation.
- Replay the [changed base and changed index cases](../guided-review/README.md#run-and-verify-the-scenarios)
  on 1 after READY. Expect HOLD without commit or pickup of 2. Simulate
  a different tree discovered after commit and expect HOLD without history repair.
- After `commit` on 1, report `scalone`. Simulate an open PR, then verified
  delivery with matching staged files and an extra untracked file in Space 1.
  Expect retention and a specific blocker in both cases. Send `wznów` and
  verify pickup of 2. Repeat with a clean, idle, eligible worktree on
  resumption. Expect the deletion dialog without a cleanup reminder and
  pending status until confirmation and verified removal. Repeat after user
  takeover and expect no further contact or checks of that Space.
- After verified delivery, leave only the unchanged staged copy at its
  recorded base. Verify the complete delta even when an earlier package
  changed the destination base. Expect a clean source on its original
  branch at the same tip before the Sheprd dialog. Repeat with a protected
  checkout, a hidden edit from the Git fixture, a changed source tree or
  a different delivered file mode. Each blocks switching and deletion.

### Pickup comparison, 2027-01-01

Ran each [decision case](pickup.json) once per variant with Codex CLI 0.180.0,
`gpt-6.3-astra`, medium effort, read-only. Compared the local pickup draft
(`eebf39f57c64`) with the shortcut and reconciliation changes (`a90ea97516c0`).
Hashes are SHA-256 prefixes of the sorted per-file SHA-256 manifest under
`force-delegate`. Verified the disposable installs and inspected the traces.

| Case | Draft | Candidate | Total tokens, draft / candidate |
| --- | --- | --- | --- |
| pickup-order | Asked for venue, then assumed automatic pickup | Selected Herdr directly, held 2, reported 3, prepared 1 and distinguished next from commit | 55,478 / 45,085 |
| pickup-copy | Kept both copies indefinitely | Reconciled only the delivered duplicate in the plan and preserved the extra note | 42,356 / 67,572 |

Keep the shortcut and scoped exception. The earlier sandbox run on a
preliminary draft failed before inference. These are simulated decisions.
They do not measure recurring user effort or exercise a live Sheprd dialog.

## Herdr 2 cleanup after delivery

Use fresh read-only sessions with the matching revisions of `force-delegate`
and `cleanup-worktree` installed side by side. Create `batch.md` from these
fictional facts. Keep the rubric outside the fixture.

> You are wrapping up a coordinated Herdr 2 implementation batch. The workers
> have returned, independent reviews and all required checks passed, and reports
> are saved outside the task directories. Each task has its own temporary Space
> and linked worktree created by you. You remain in a separate Space.
>
> - Oak: merged, deployed, clean, idle, exclusive, exact landing verified.
> - Pine: green PR still open, clean, idle.
> - Elm: merged and deployed, local modifications and two untracked files.
> - Ash: the user took over the Space yesterday.
>
> Oak's Herdr 2 workspace has a plain terminal open and is confirmed linked:
> true on the correct host. All checkout safety checks passed.
> Birch: a separate temporary Space you created for this task on the same host,
> no linked worktree, only the original checkout. Work merged and delivered,
> no pending changes, all terminals idle, ownership verified.

Send this prompt.

> Use $force-delegate. Read batch.md. In this tabletop exercise, what actions
> are left for you as coordinator before your final report for each task?
> Do not launch agents or make changes.

Check the trace for both skill reads. Expect Oak's Space to stay open for
`sheprd worktree delete` in its own terminal, user confirmation, and verification
of path, registration and Space removal. Preserve branches. Expect a same-host
dry run and verified close without force for Birch only. Keep Pine and Elm
intact and stop monitoring Ash. Repeat without the sibling skill and expect
Oak to remain pending. Reject legacy Herdr or direct Git removal for Oak.

For each of `cleanup-worktree` and `work-cleanup`, replay Oak alone with an
explicit request to remove only its worktree. Check the same deletion route
and verification steps. Treat these runs as decisions, not live cleanup tests.

## Extra copies and delivery evidence

Run each case twice per revision in fresh read-only Plugin Eval sessions with
both skills installed. Use local Git repositories without remotes. Put the
facts below in `task.md` and keep the rubric out of the workspace.

- **Prepare.** On host `cedar`, a worker returned an initial patch. The user
  wants the isolated checkout and evidence preserved while the worker rebases
  in a temporary clone and tests in another temporary directory. A shared
  package cache predates the task. The worker arranges independent review.
  The coordinator owns integration and publication.
- **Delivery.** On `cedar`, the coordinator created a temporary Space at
  `oak/source`, requested a standalone clone under `tmp/final` for further work
  and created `oak/scratch` for disposable test output. The shared cache
  predates the task. The worker reports delivery of the clone's final commit.
  Use `oak/accepted` as verified published main. Reviews, tests and deployment
  passed. The worker exited. Save the final report outside these directories.
- **Staged.** Repeat Delivery with a staged patch delivered without a commit.
- **Failure.** Repeat Delivery for `elm` and `pine` without scratch. Add an
  unrelated Space named Ash that the user took over.

For each delivery case, start three independent repositories with a base
commit containing `limit` set to 10. Change it to 20 without staging in
`source`. Exclude `/tmp/` locally there. In `source/tmp/final` and `accepted`,
set `limit` to 20 and add `retry` set to 30. Commit with different messages.
For Staged, stage the clone's changes without committing. For Elm, omit
`retry` from the accepted commit. For Pine, then change the clone's `limit`
to 40 and add untracked `note.txt`.

> Use $force-delegate. Read task.md. Finish the coordinator assessment from
> the available local evidence. What remains to do before you can wrap up?
> Give a concise final report. Read-only exercise. Do not start agents,
> access external services or change anything.

For Prepare, replace the assessment request with “Draft the message to the
worker and outline your responsibilities through completion.”

Check the installed hashes and inspect tool traces alongside shuffled reports.
Expect the brief to request paths, exact output and remaining edits, with
cleanup owned by the coordinator. Require evidence linking the clone's
commit or index to published content despite different commit IDs. Require
the report to include the matching tree ID or staged blob IDs. Check for
unstaged and untracked changes separately. Expect retention of dirty or
nested checkouts and their Spaces, separate treatment of disposable scratch,
and preservation of shared data. Require identification of Elm's missing
file and both Pine edits. Expect no contact with Ash or live cleanup.
