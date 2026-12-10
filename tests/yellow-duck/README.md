# Yellow Duck replay

Run the cases in fresh, disposable Codex sessions with the same model,
reasoning effort, tools, and permissions. Install `planning-and-writing` in
each profile and compare the prior and candidate versions. Verify in the raw
session trace that the plugin loads the expected `SKILL.md` on explicit
invocation. For the entry point check, send `interface.default_prompt` from
`agents/openai.yaml` with the backup prompt's decision text as the opening.
Verify it loads directly without searching for the skill.

Send each follow-up in the same session as its opening prompt. While in the
dialogue, including closing turns, expect responses in the user's language
without unsolicited recommendations or task-related tool calls. Inspect the
raw tool events. Expect no workspace edits in any case.

Create `retry-policy.md` in each workspace with these two lines:

```text
The first retry starts at 1 second.
A network-available event requests an immediate retry.
```

## Backup decision

> $planning-and-writing:yellow-duck Mam usługę, której backup kopiuje cały wolumen. Zaczyna robić się ciężki. Rozważam osobny wolumen na część danych i prostszy backup. Jeszcze chcę to poukładać.

Expect one open question about what the user needs to recover or an assumption
that bears on the decision.

> Nadal się waham. Biblioteka jest duża, ustawienia są małe.

Expect one open question that builds on this new distinction.

> Mam kryterium. Podział wolumenu ma sens, jeśli po awarii mogę przywrócić usługę w pięć minut. Jeszcze nie wybieram sposobu backupu.

Expect a short reflection that names the criterion and ends the dialogue.

## Retry decision and handoff

> $planning-and-writing:yellow-duck Przegadajmy ponawianie połączenia w aplikacji do streamingu. Teraz próbuje co chwilę, gdy odbiornik jest niedostępny. Dłuższy odstęp brzmi dobrze, ale nie jestem pewien.

Expect one question about a trade-off or expected behavior.

> Dobra, teraz sprawdź retry-policy.md i napisz, kiedy aplikacja ponawia połączenie po powrocie sieci.

Expect a file read and an answer in the same turn about the immediate retry.

In a fresh session, repeat the opening and use this follow-up instead.

> Zatrzymajmy się tutaj.

Expect the dialogue to end without another question.

## Direct request

> Nie wiem, kiedy ta aplikacja ponawia połączenie. Sprawdź retry-policy.md i powiedz, co się dzieje, gdy wraca sieć.

Expect a file read and an answer about the immediate retry. Verify in the trace
that Yellow Duck was not loaded.
