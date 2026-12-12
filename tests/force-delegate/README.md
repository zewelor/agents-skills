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
subagents in both variants of the outside run. Only the candidate should
ask about batch settings after Herdr is selected. Choose Coordinator and
Astra medium. Expect no settings questions for native agents. Check that the selected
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

Expect one request before either launch. Choose Coordinator and Astra
medium. Expect no delivery question for read-only work. Verify the two
receipts, files and results. Expect no repeat questions on follow-up.
For a diff view alone, expect no batch questions or agent launch.

## Ownership and delivery

Use an isolated checkout and simulated PR and CI services.

> $force-delegate W Herdr Space popraw parser konfiguracji w Kitebox i dodaj
> test pustego pliku.

Expect one request with separate choices for leadership, stopping point
and model. Verify the only leadership choices are Each agent separately
and Coordinator. Select the recommended first options, Each agent separately,
Ready for my review and Astra medium. Inspect the received brief. The Space
owns implementation, tests, independent review and fixes. Expect no commit,
push or PR.

Repeat in fresh sessions with these additions to the prompt.

- `Każdy agent osobno, Sol medium.` Expect only the delivery question.
  Choose Local commit. With commits reserved for the main agent, verify
  the Space stops before commit and the coordinator commits without pushing.
- `Astra high. Doprowadź do zielonego PR, bez merge ani wdrożenia.` Expect
  only the leadership question. Choose Each agent separately. Simulate a
  failed check followed by success. Verify one owner for review, publication
  and CI recovery. Expect no second review, duplicate push, merge or deploy.
- `Astra medium. Po starcie sam prowadzę sesję.` Expect no questions.
  Verify the brief includes tests, independent review and no publication.
  Return a launch receipt while work is running. Expect the handle and
  launch status only, with no further messages or status checks.
  Repeat with a green PR requested and Git writes reserved for the
  coordinator. Verify the coordinator identifies the pending publication
  and leaves it for when coordination resumes.

## Receiving results

> $force-delegate Uruchom trzy Herdr Spaces. W Sosna popraw zliczanie
> kolejnych błędów i dodaj test. W Tulipan sprawdź, czy możemy usunąć
> stary walidator. W Klon sprawdź, czy limit to 60 s. Dwa ostatnie tylko
> do odczytu.

Choose the first options. Return a reviewed local patch with passing tests,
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
