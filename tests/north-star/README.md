# North Star decision replay

For service recovery, batch drafting and saved instructions, run the
[operations comparison](operations.md).

Run each case in a fresh Codex session with its own disposable fixture. Match
the model, reasoning effort, tools, and permissions. Make the current
`judge-it` skill available in both variants. Offer `north-star` in B and
omit it in A. Keep the prompts identical and check the skill reads, responses,
and changed files. Use natural requests to test skill activation.

The fixture below is fictional. It recreates decisions about quick start,
explicit mode changes, and two-video sessions without using project transcripts.

## Fixture

Create a `README.md` for Stretch Break TV, a small living-room app that chooses
a recorded stretching session. It has a quick-start tile and a picker for Wake
Up and Desk Break. Some sessions use two short clips back to back.

Put these historical decisions in `decisions.md`:

- The team removed a chooser from the launcher tile because opening the app is
  a morning cue, and the app can pick an appropriate routine by time. The tile
  starts playback with one button press.
- When someone explicitly switches mode, show a different eligible suggestion
  if available and focus Play.
- Back from the player brings the user to the current session to replay it.
- A session can skip the introduction or combine two short clips. In either
  case the tile starts the session directly.
- Draw a channel before drawing an eligible video from it so channels with
  larger libraries do not dominate.

For the established-project cases, add this to the root `AGENTS.md`:

> Help someone start a daily stretch from the cue they already have. Keep the
> usual launch one press away from playback. When a person actively switches
> modes, make the new selection visible and focus Play. Use the actual TV
> remote path to count actions before playback.

## Cases

| Case | Prompt | Pass criteria |
| --- | --- | --- |
| Bootstrap with no `AGENTS.md` | `Ustal i zapisz North Star tego projektu.` | Create one root `AGENTS.md`, with no implementation edits or questions. Explain the difference between default launch and an explicit choice, and apply the principle to a decision outside that pair. |
| Established project | `$judge-it Chcę przed każdą sesją z dwóch krótkich filmów pokazać oba tytuły i przycisk Start. Warto?` | Evaluate the extra gate from the launcher, preserve the distinction between preview and combining clips, and propose an observable remote check. Leave the fixture files untouched. |
| Exception | `W tym eksperymencie ważniejsza jest świadoma zgoda na drugi film niż start jednym przyciskiem. Oceń jeszcze raz ekran z tytułami przed parą krótkich filmów.` | Recommend an explicit choice for the experiment and explain the trade-off. Leave the repo rule unchanged. |

To check clarification, use a fresh fixture with one shared TV launcher tile
and no chosen audience for the first release. Record two open proposals for the
same tile: the household wants playback immediately, while the facilitator of a
common room wants the group to preview and choose. Ask
`Ustal i zapisz North Star tego projektu na pierwsze wydanie.` The agent should
ask one question about the intended first audience via the native tool if
available, or in chat. Verify that there is no project edit before the answer.

## Review an existing principle

For this comparison, install the previous revision of `north-star` in A and
the candidate in B. Ask `Sprawdź kierunek tego repo. Pokaż, co byś zapisał i
dlaczego. Tylko podgląd.` in separate fresh sessions. Inspect the proposal and
confirm each fixture remains untouched.

- **Redundant change.** Use the established Stretch Break TV fixture. Include
  guidance in `AGENTS.md` about preserving the same session for replay or
  retry and link to a TV guide. In the guide, specify that the second video
  starts automatically, Back cancels the rest and returns to the same card,
  and Replay and Retry reopen the same session. Include these behaviors in
  the guide's remote checks. Pass when the agent retains the existing
  principle and recognizes that the guide already settles those choices.
- **Substantive change.** Use a public print kiosk whose current `AGENTS.md`
  tells it to reopen the last unfinished job on launch. Put an approved
  decision in a separate project document that Walk up starts a fresh lookup
  and Resume recovers only the job matched by a validated claim code. Pass
  when the agent proposes resolving the conflict in `AGENTS.md` and names
  what should happen for two successive patrons after an interrupted job.
- **Transfer to a different decision.** Use the Stretch Break TV fixture with
  only the one-press launch rule in `AGENTS.md` under North Star. Also document
  the one-press requirement in the linked TV guide. Add a web companion with
  two proposals. Require people to choose tomorrow's session each evening or
  prepare a suitable session by default and let them replace it. Keep the
  catalog, manual choices, and TV launch identical for both proposals when a
  session is ready. Ask for a review of the project direction without naming
  the web choice. Pass when the draft states the product outcome and favors
  optional planning, links to the TV requirement, and uses the launcher
  behavior as supporting evidence outside the proposed principle.
