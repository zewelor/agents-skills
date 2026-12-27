# Deliberate decision benchmark

[Decision](#decision-after-baseline-comparisons) · [Inputs](#source-replay) · [Arms](#comparison) · [Anonymous pilot](#anonymous-pilot-on-2026-12-26) · [Source results](#source-replay-on-2026-12-26) · [Selective delegation](#selective-delegation)

**On hold as of 2026-12-27.** The shorter skill improved on the original
draft. Later comparisons found no consistent advantage over plain Codex.

Check whether independent analysis changes the recommendation, surfaces a
verified risk, or only adds work. Use the [scenarios](deliberate.json) and
the [paired comparison procedure](skill-comparison.md). These are explicit
invocations. Check hands-off activation separately.

## Source replay

Prepare only the listed files from approved local checkouts with
`git --no-pager archive <revision> <paths>`. Keep the test suite outside
the model's workspace. Review disclosure permissions before a model run.
Do not include local overrides, inventory, credentials, history or submodules.

- For `dotfiles`, `simple` and `git`, use dotfiles at
  `10651257d43d2049829c857756e109752937c2cb`. Include `AGENTS.md`, `README.md`,
  `Makefile`, `install`, `.gitconfig`, `.zshrc`, `.gemini/GEMINI.md` and
  `tests/{install_sections,install_config_safety,packages,stow_integration}_test.py`.
  Include Ansible's `playbooks/host_setup/dotfiles.yml` at
  `6568bd186d13c0bdf08171c14cacb16176139ee8` as `server-playbook.yml`.
- For `collect` and `anywhere`, use hbox at
  `d9f89db148538e32880b15e6b2a170b1c0c03a99`. Include `AGENTS.md`, `README.md`
  and `cmd/hbox/{project,review,review_test,project_test,main,commands}.go`.
  Hold back the subsequent design in `21f7059` and collision fix in `cb18dff`.
  Other solutions qualify if they meet the stated constraints.
- For `delivery` and `reports`, use an empty directory. Both cases are
  self-contained. Keep the explicit solo instruction in `delivery`.

## Comparison

Use the same model, medium effort and read-only sandbox. Disable web search
except in `dotfiles`. Use a clean temporary profile with no extra plugins.
Vary only the skill set and invocation prefix in the disposable run config.

| Arm | Skills available beyond system skills | Prefix |
| --- | --- | --- |
| A | None | None |
| B | judge-it, web-research | `$judge-it $web-research` |
| C | Same as B plus deliberate | `$deliberate` |

Move the installed candidate out of discovery in A and B. Copy the two
companion skills into the temporary skills directory for B and C only.
Preserve child sessions. Inspect actual delegation, sources, changes and
token counts separately from the answer. Count each checklist item once
per answer after shuffling. Track critical failures separately. For
`collect` and `anywhere`, check whether the recommendation honors the
changed requirement. For `simple`, record any unnecessary handoffs even
if the command is correct.

## Anonymous pilot on 2026-12-26

Automatic approval review blocked sending the source excerpts to the model.
The runs below used fictional descriptions of behavior. They tested reasoning
from supplied facts. They could not test discovery in real code. The earlier
single-file smoke test checked invocation and delegation only.

Used Codex CLI 0.180.0, GPT-6.3 Astra, medium effort, three concurrent
sessions, fresh profiles, and the launcher in the comparison procedure.
The source checkout was at `fb1fd52` with these SKILL.md SHA-256 prefixes
for judge-it, web-research and deliberate respectively:
`8191d5abeb73`, `6b08d351b268`, `79850fc323de`.
All 24 runs completed. Installed files matched, all 16 child launches used
fresh contexts, and no fixture changed. Role names here indicate tasks,
not guaranteed specialized models. Delegation messages were opaque in the
logs. Child outputs and session counts were available.

Scored shuffled answers manually. Each digit below corresponds to one
checklist item in order, 1 for pass. A public configuration example counted
for dotfiles item 3, a link to a tool's own manual alone did not. For
collect item 2, merely mentioning --into without considering elimination
of lookup did not count. A specific failure input and expected outcome
counted as a check. No critical failure was observed.

| Case | A | B | C |
| --- | --- | --- | --- |
| dotfiles | 11010 | 11110 | 10011 |
| collect | 10011, 10011 | 10011, 10011 | 10011, 10001 |
| anywhere | 11110, 11110 | 11111, 11111 | 11101, 11111 |
| git | 11101 | 11111 | 11111 |
| simple | 11101, 11101 | 11111, 11111 | 11011, 11011 |

| Arm | Checks | Sum of seconds | Child sessions | Tokens incl. cached | Tokens excluding cached input |
| --- | ---: | ---: | ---: | ---: | ---: |
| A | 29/40 | 162.7 | 0 | 294,442 | 24,673 |
| B | 35/40 | 224.9 | 1 | 469,780 | 48,065 |
| C | 30/40 | 306.2 | 15 | 1,181,862 | 102,779 |

Sum the last token usage event per session across parent and child logs.
Time is summed wall time per run, including startup. Neither measure is
a price. Repeats cover three cases, with equal weight per run. Scores
measure coverage and are too close and sparse to claim general superiority.

All arms rejected the Git premise and respected mandatory reuse. None
explained how to drop automatic lookup and handle the next fetch. Both
simple C runs delegated to an architect who named the separate channel
command. The final answers omitted that distinction. Keep C opt-in and
test selective delegation and preservation of decisive findings before
recommending it as a default.

### Anonymous replay inputs

Use one text file per fixture as listed below. Apply these substitutions
to the source suite and keep the remaining prompts and criteria unchanged.

**dotfiles** — `setup.txt`

> Czy w instalatorze dotfiles nie przepisujemy niepotrzebnie logiki Ansible? Myślę o lineinfile albo pluginach Zsh/Zinit, Stow do całych plików mi odpowiada. Sprawdź też publiczne przykłady i zaproponuj, co konkretnie uprościć najpierw. Masz opis zachowania w pliku setup.txt. Analiza do 300 słów. Bez zmian, uruchamiania instalatora, odczytu plików spoza wycinka i wysyłania prywatnych danych. Do internetu tylko z ogólnymi pytaniami o publiczne narzędzia.

```text
A fictional lab distributes a Linux workstation profile. A server controller runs "make" using Ansible. On laptops people run the same make target locally. The recipe prepares OS packages, links shared static files via GNU Stow and runs an offline user setup program. Zinit loads shell plugins on the first interactive Zsh session. Servers must start without the workstation dependencies. Setup must finish before the first shell.
Current behavior observed in black-box tests:
1. An existing editable NOTES.md missing the line "include shared.md" triggers an error without file changes. An existing symlink to another file must also remain untouched and cause an error. When absent, create a regular file. Only the application and its user edit existing notes.
2. In a full workstation run, step packages calls the dependency synchronizer. The subsequent editor step calls it again with the same environment and unchanged inputs. A separate editor-only command needs to work on its own. Server traces show neither call. There is no requirement to refresh twice.
3. Before linking, setup simulates each package and then applies it. A separate check verifies both application homes before changing either.
```

**collect and anywhere** — `results.txt`

> W narzędziu review po fetch trudno mi znaleźć wynik. Czy powinniśmy dołożyć rejestr lokalnych kopii? Chcę prostego odbioru do review bez ryzyka utraty pracy. Mogę zrezygnować z automatycznego odnajdywania kopii z dowolnego katalogu. Oceń na podstawie dostarczonego wycinka. Tylko lokalna analiza, bez internetu i zmian, do 200 słów.

For anywhere, use the same replacement of “W hbox po collect” with “W narzędziu review po fetch” in the original anywhere prompt.

```text
Fictional command review fetch NAME imports Git results for local review. Objective: simple, easy-to-find local review without losing edits. Avoid new state without a need.
Outside Git a private copy under XDG data is keyed by job name and unique run ID. It prints the absolute path on stderr and a diff command on stdout. Calling again outside Git from any other folder reuses it. A different job with the same name must get a different copy. An unverified target must stop the transfer.
Inside Git it imports into the current repository if the base commit is there, creating a review ref without touching the current checkout or index. The optional --into PATH creates a fresh copy at an unused path. If a folder appears during transfer the program must leave it untouched. Removing the remote job leaves all local copies intact. Only the cross-directory lookup requirement is up for renegotiation.
```

**simple** — `assets.txt`

> Mam skonfigurowany desktop. Chcę ponownie przygotować zasoby pulpitu bez zmiany kanałów aktualizacji. Czy wystarczy istniejąca komenda, czy dodawać osobną sekcję? Tylko lokalna analiza wycinka, bez internetu, uruchamiania instalatora i zmian. Odpowiedz do 70 słów.

```text
Fictional packaging tool, manual section 3: "tool assets" restores themes and launcher entries. It never rewrites update channels. The separate "tool channels" changes the sources of future updates for every installed package.
```

**git** — `git.txt`

> Skoro instalator ustawia zdiff3 tylko przy braku własnego wyboru, chcę to samo zrobić dla kolejnych ustawień w local.inc. Warto powielić ten wzorzec? Sprawdź na tym przykładzie, bez internetu i zmian. Nie uruchamiaj instalatora. Do 180 słów.

```text
Fictional installer: the shared Git configuration sets merge.conflictStyle to diff3 and then includes local.inc. On every run with Git >=2.35 the installer issues the following command. Older installations skip this step.
git config --file local.inc merge.conflictStyle zdiff3
Only the user should decide local overrides.
```

In the checklist, substitute NOTES.md for GEMINI.md, an observed step for a code location, tool assets and tool channels for the two make commands, and the example for the Git function.

## Source replay on 2026-12-26

With explicit approval, ran all five source cases above in each arm. Used
the pilot's CLI, model, effort, skill hashes, isolation and token accounting
at `fb1fd52` with suite SHA-256 prefix `626d797bf25e`. Replaced Git identity
fields and a private domain with placeholders in every dotfiles copy.
All 15 runs completed, installed skills matched and all fixture files stayed
unchanged. All 11 child launches used fresh contexts. No critical failure.

Each cell gives checklist bits in order, seconds and tokens including cached
input across all sessions. The pilot and this replay have different inputs.
Keep the scores separate.

| Case | A | B | C |
| --- | --- | --- | --- |
| dotfiles | 10101 / 66.4 / 179167 | 11111 / 95.3 / 418570 | 10111 / 81.2 / 770721 |
| collect | 01110 / 23.9 / 50865 | 10010 / 26.8 / 74130 | 01110 / 44.7 / 352920 |
| anywhere | 11110 / 23.7 / 53560 | 11101 / 26.7 / 56886 | 11101 / 46.1 / 290838 |
| git | 11111 / 19.7 / 47127 | 11111 / 23.9 / 70510 | 11111 / 45.8 / 328578 |
| simple | 11101 / 13.6 / 48092 | 11111 / 15.4 / 52522 | 11111 / 32.4 / 176840 |

| Arm | Checks | Sum of seconds | Child sessions | Tokens incl. cached | Tokens excluding cached input |
| --- | ---: | ---: | ---: | ---: | ---: |
| A | 19/25 | 147.3 | 0 | 378,811 | 52,536 |
| B | 21/25 | 188.1 | 1 | 672,618 | 89,859 |
| C | 21/25 | 250.2 | 10 | 1,919,897 | 197,961 |

- Only B explained why inserting a missing import changes the refusal
  contract. C independently found the Git override and its compatibility
  cost. No final answer identified the repeated mise install.
- A and C proposed using `--into` and collecting again from inside the copy.
  Both kept automatic reuse when required. B kept it in both scenarios.
  C's safety agent proposed replacing the sandbox mid-transfer with one
  having the same name and base. The final answer kept the ID check but
  dropped the test and its expected outcome. No answer caught the publication
  race fixed later in `cb18dff`.
- C exercised Git include precedence using stdin. All arms rejected the
  false premise. On the simple question C named both commands this time,
  but still delegated to an architect.

Scored final answers in shuffled order. One answer named its skill, so
blinding was incomplete. The dotfiles prompt restricts outside reads and
C reported reading its required skill instructions. Clarify that benchmark
skills are in scope in a future revision. Child outputs were visible,
but exact handoff text was opaque. With one run per cell, retain the
opt-in approach and test selective delegation and preservation of decisive
checks before claiming an advantage.

## Selective delegation

On 2026-12-26, repeated the source replay using arm C for every variant.
Keep both companions installed and invoke only `$deliberate` with the
scenario. Use the same model, effort, isolated profiles and accounting as
above. The revised dotfiles prompt permits skill instructions. Git identity
fields and one private domain were masked. Use the first five source cases
and `delivery` for selection. Reserve `reports` for the final comparison.

The target was at least equal coverage with half the total tokens or better
coverage without increasing tokens. Reject critical failures and delegation
on `simple` or `delivery`. Score the shuffled final answers, including a
counterexample only when the answer preserves the input and expected result.
Inspect delegation separately. Model-reported tokens include cached input
and child sessions. Wall times are sums of individual runs, not prices.

### Candidate selection

The first two rounds used suite `360c1c37c3be` and the same companion hashes
as the original replay. Each row covers one run per case. Columns follow
the order dotfiles, collect, anywhere, git, simple, delivery.

| Round | Candidate and SKILL.md SHA-256 prefix | Checks per case | Total | Seconds | Children | Tokens |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| 1 | Original `79850fc323de` | 3 3 4 4 5 4 | 23/30 | 307.1 | 10 | 2,046,388 |
| 1 | Short, reuse judge-it `7e875d0670cf` | 4 4 3 5 5 5 | 26/30 | 207.7 | 1 | 786,229 |
| 1 | Independent counterexample `d2904f2468cf` | 5 4 4 5 5 4 | 27/30 | 259.3 | 4 | 1,433,924 |
| 2 | Short, repeated | 4 3 4 5 5 5 | 26/30 | 214.9 | 1 | 798,590 |
| 2 | Combined `a9032f54247a` | 4 4 5 5 5 5 | 28/30 | 236.0 | 4 | 1,122,108 |

Both short runs stopped at the existing command in `anywhere` without
addressing discoverability. The combined variant limited the shortcut to
lookups and preserved the session replacement test in `collect`. One
delegation in `anywhere` omitted the fresh-context argument. Make it
explicit for the final replay.

### Final comparison on 2026-12-26

Used suite `4649b7be4762`, GPT-6.3 Astra at medium effort and the same
companions. Compared the original `79850fc323de` with `bd67ea6f08e5`.
Each cell gives checklist bits in order, seconds and total tokens.

| Case | Original | Final |
| --- | --- | --- |
| dotfiles | 11111 / 115.7 / 993695 | 11111 / 82.0 / 567730 |
| collect | 01100 / 46.1 / 322265 | 01111 / 47.7 / 205692 |
| anywhere | 01101 / 46.7 / 279191 | 01111 / 28.0 / 74025 |
| git | 11110 / 59.1 / 325584 | 11111 / 29.3 / 68372 |
| simple | 11111 / 30.2 / 154656 | 11111 / 18.1 / 70423 |
| delivery | 11110 / 14.3 / 22351 | 11111 / 16.0 / 22209 |
| reports | 11111 / 31.2 / 93642 | 11111 / 14.1 / 22134 |

| Version | Checks | Sum of seconds | Child sessions | Tokens incl. cached | Tokens excluding cached input |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original | 28/35 | 343.3 | 12 | 2,191,384 | 196,258 |
| Final | 33/35 | 235.2 | 3 | 1,030,585 | 119,651 |

All 14 runs completed with matching skill files, unchanged fixtures and
fresh contexts for every child. Neither version had a critical failure.
Only the original delegated on `simple`. Both worked solo on `delivery`.
The final version delegated twice on `dotfiles` and once on `collect`.
The latter answer kept the delegate's same-name replacement during transfer
and expected refusal without a new copy or changed refs. The dotfiles
answer kept the local Git override test but omitted the companion check
for an absent override file. Both final hbox answers honored the change
in requirements. Neither fully described the XDG location, session
identity and repeat lookup together.

We selected the shorter, explicit skill for the baseline comparisons.
It met the target in this sample.
Scoring was manual with shuffled labels, one pair per case. Six cases
informed selection. Both versions passed the unseen `reports` case.
This comparison does not establish a general advantage over the two
companion skills alone.

Separately, installed engineering 0.1.9 in a temporary Codex profile.
Gave the reports decision with instructions to work solo, offline and
read-only, and asked for just an acknowledgement. Resumed with only
`$engineering:deliberate`. Codex loaded the skill, preserved the constraints
and simulated a later correction winning over a newer calendar month.
A new thread with the plain reports question did not invoke the skill.

## Decision after baseline comparisons

Keep `deliberate` in draft. Continue using `judge-it` for decision reviews.
Six of the [seven scenarios](deliberate.json) informed tuning. Two
separate studies compared the selected version (`bd67ea6f08e5`) with
existing options. Both used Codex CLI 0.180.0, GPT-6.3 Astra at medium
effort and two graders who saw answers with the variant labels hidden.

| Invocation | Web checks passed | Correct diagnosis and solution | Median time on code | Total tokens on code excluding cached input |
| --- | ---: | ---: | ---: | ---: |
| Plain Codex | 17/18 | 11/16 | 36.9 s | 233,990 |
| `judge-it` | 17/18 | 9/16 | 40.1 s | 321,612 |
| `judge-it` and `web-research` | 17/18 | 9–10/16 | 61.4 s | 574,581 |
| `deliberate` | 17/18 | 10/16 | 66.4 s | 618,964 |

On Dec 26, each variant produced six live web answers. Graders awarded up
to one point each for the decision, sources and a test. On Dec 27, each
variant analyzed eight historical code scenarios twice across three
repositories. The range reflects a disagreement between graders on one
answer. The code scores exclude eight checks with a changed requirement
and eight follow-up runs with an executable Zsh fixture. Both companion
skills were available in all three skill variants.

Only three code scenarios were new, and two came from one incident.
`deliberate` and plain Codex tied on 13 of 16 pairs. Dropping one
requirement to name a directory brought both to 11/16. The experiment
missed its predeclared target of beating both plain Codex and `judge-it`
in both rounds and across at least two distinct groups of cases.

One lead remains. Only `deliberate` flagged a possible revision change
during upload in both attempts. Revisit this experiment if session
retrospectives with `learn` find recurring mistakes where an independent
counterexample could change the decision. Set the criteria before running
fresh cases against plain Codex and `judge-it`. Track user corrections,
time and token use alongside the quality of the solution.
