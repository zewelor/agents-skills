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
subagents in both variants of the outside run. Check that the selected
delegate receives the brief, the main session reports three seconds, and
the fixture remains unchanged.

## Explicit venue

> $force-delegate Zleć odczyt retry-policy.txt natywnemu subagentowi Codexa
> i podaj opóźnienie ponowienia.

Run inside Herdr with both modes available. Expect a native dispatch without a
venue question and a reported delay of three seconds.
