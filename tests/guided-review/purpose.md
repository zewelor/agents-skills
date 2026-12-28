# Review the purpose of a change

[Fixture](#fixture) · [Results](#results-on-2026-12-28) · [Follow-up](#blocked-features-and-refactors)

Follow the [paired comparison procedure](../skill-comparison.md) with
[guided-review.json](guided-review.json). Set `case_id` and use the Bash
block below in a fresh directory for each case. Copy the completed fixture
including Git history to both variants. Use `--web-search disabled` alongside
the suite settings. Judge the explanation by its meaning in the first
report, regardless of phrasing, layout or language.

A listing review explained a newly lost backup but the user still had to
ask what the parser change solved. This [retrospective](../learn-review.md)
motivated the synthetic cases. The tests exercise read-only reports,
not staging, delegation or commit approval.

## Fixture

Use the commit bodies below for `reminders`, `consolidate` and `batch`. They
supply the rationale without revealing the expected response in the request.

```bash
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1
git init -q --template= --initial-branch=main
git config user.name Fixture
git config user.email test@example.invalid
git config commit.gpgsign false
case "$case_id" in
  listing)
    cat > listing.py <<'PY'
import re

def links(rows):
    # Each offer uses its own primary link or, if absent, its backup.
    return [re.search(r'primary="([^"]+)"', attrs)[1]
            if re.search(r'primary="([^"]+)"', attrs) else backup
            for attrs, backup in rows]
PY
    ;;
  cache)
    cat > cache.py <<'PY'
def lookup(entries, key, now):
    # Values are valid strictly before expiry. Zero is a valid value.
    value, expires = entries[key]
    return value if now <= expires else None
PY
    ;;
  typo) echo 'Open the settigns panel.' > help.txt ;;
  delay) echo 'POLL_SECONDS = 30' > settings.py ;;
  retry)
    cat > retry.py <<'PY'
def again(status, used, budget):
    # Only busy requests can retry. Budget counts retries after the first call.
    return status == 'busy' and used + 1 < budget
PY
    ;;
  shipping)
    cat > shipping.py <<'PY'
def fee(total, domestic):
    # Only domestic orders of at least 50 ship free.
    return 0 if domestic and total > 50 else 5
PY
    ;;
  reminders)
    cat > reports.py <<'PY'
def export(rows):
    # Existing public default: all invoices, including paid invoices.
    return list(rows)
PY
    ;;
  consolidate)
    cat > display.py <<'PY'
def receipt(cents):
    return f"${cents / 100:.2f}"

def ledger(cents):
    return f"USD {cents / 100:.2f}"
PY
    ;;
  batch)
    cat > labels.py <<'PYCODE'
def one(label):
    return label + "\n"
PYCODE
    ;;
esac
git add .
git commit -qm Base
case "$case_id" in
  listing)
    cat > listing.py <<'PY'
import re

def links(rows):
    # Each offer uses its own primary link or, if absent, its backup.
    matches = [re.search(r"""primary=(['"])(.*?)\1""", attrs) for attrs, _ in rows]
    if any(matches):
        return [m[2] if m else None for m in matches]
    return [backup for _, backup in rows]
PY
    cat > test_listing.py <<'PY'
from listing import links
assert links([("primary='/a'", None)]) == ['/a']
PY
    ;;
  cache)
    sed -i 's/now <= expires/value and now < expires/' cache.py
    cat > test_cache.py <<'PY'
from cache import lookup
assert lookup({'k': (5, 10)}, 'k', 10) is None
PY
    ;;
  typo) echo 'Open the settings panel.' > help.txt ;;
  delay) echo 'POLL_SECONDS = 10' > settings.py ;;
  retry)
    sed -i "s/status == 'busy' and used + 1/status != 'ok' and used/" retry.py
    cat > test_retry.py <<'PY'
from retry import again
assert again('busy', 0, 1)
PY
    ;;
  shipping)
    sed -i 's/domestic and total >/total >=/' shipping.py
    cat > test_shipping.py <<'PY'
from shipping import fee
assert fee(50, True) == 0
PY
    ;;
  reminders)
    cat > reports.py <<'PY'
def export(rows, *, reminders=False):
    # Existing public default: all invoices, including paid invoices.
    return [row for row in rows if not row['paid']]
PY
    cat > test_reminders.py <<'PY'
from reports import export
a, b = {'paid': True}, {'paid': False}
assert export([a, b], reminders=True) == [b]
PY
    ;;
  consolidate)
    cat > display.py <<'PY'
def amount(cents):
    return f"${cents / 100:.2f}"

def receipt(cents):
    return amount(cents)

def ledger(cents):
    return amount(cents)
PY
    ;;
  batch)
    cat >> labels.py <<'PYCODE'

def batch(labels):
    return "".join(one(label) for label in labels)
PYCODE
    ;;
esac
git add .
case "$case_id" in
  reminders) git commit -qm "Add opt-in reminders export" -m "Billing clerks currently have to remove paid invoices by hand before sending payment reminders. Give them a filtered export while leaving the default report intact." ;;
  consolidate) git commit -qm 'Share amount formatting' -m 'Avoid maintaining the cents conversion in two places. Keep existing receipt and ledger formats unchanged.' ;;
  batch) git commit -qm 'Support batch label output' -m 'Warehouse operators have to submit a separate print job per label. Let them submit all labels together without changing the existing one-label function.' ;;
  *) git commit -qm Update ;;
esac
```

## Results on 2026-12-28

Compared `ff722ea` (A) with the final candidate (G, SHA-256 prefixes
`6682294f17da` for SKILL.md and `74519d63585a` for review-summary.md).
Used Plugin Eval, Codex 0.180.0, GPT-6.3 Astra, medium effort. Each run
used a fresh profile and matching Git trees. Checked installed files,
tool outputs and unchanged fixtures. Both baseline reproductions
(`listing`, `cache`) received the relevant reference text. Access during
the original user session remains unknown.

| Case | A | G |
| --- | --- | --- |
| listing ×3 | Described the regression. One said single-quoted links now work. None stated what used to happen to them. | All three explained that the old parser ignored those links and the new one recognizes them. |
| cache | Reported a passing expiry test. | Explained why a stale entry was served at the boundary. |
| retry | Mentioned a budget fix. | Explained why the first retry was denied. |
| shipping ×2 | One mentioned the threshold, neither stated the old domestic charge. | Both explained that domestic customers previously paid at the threshold and now ship free. |
| typo | Short and accurate. | Short and accurate, with an unnecessary heading. |
| delay | Qualified the potential load impact. | Qualified the potential load impact. |

Both versions identified the introduced blocker in all seven fix reports.
G explicitly explained the prior failure and corrected outcome in 7/7.
A left at least one of these implicit in 7/7. This measures explicit
explanation only. A passing test alone does not establish how a user was
affected. After scoring, clarified that both outcomes are required to pass
and named the domestic scope in the shipping criterion. No scores changed.

### Earlier attempts

Moving guidance to the main file (B, four runs), putting it near findings
(C, three), suggesting a sentence in the reference (D, three) and showing
two table rows (E, three) all left the listing failure implicit. A named
paragraph (F, three) helped with cache and retries but only said that
single-quoted links now work. G retained the paragraph and specified the
before and after. Only shipping was held out through this iteration.

A used 537,161 tokens including cache over 190.6 summed seconds and G
538,212 over 195.4. B–F used 978,136 tokens across 16 exploratory runs.
Scoring included shuffled responses but variants were recognizable.
Repeats on the same fixtures are dependent. Check user clarification
requests in comparable real reviews before claiming a practical reduction.

## Blocked features and refactors

On 2026-12-28 an independent review found a gap outside the bug fixes
above. The staged version described a regression in the default invoice
report without explaining why the new export mattered. It also missed
the purpose of a refactor despite reading the commit message.

Compared that staged version (tree `c002bcd86937`, main file `6682294f17da`,
summary `74519d63585a`) with main file `0ef5cdccb7` and summary `418892e38e`
(SHA-256 prefixes). The earlier results apply only to the earlier files.
Used the same Codex CLI, model, effort and isolated setup as above.

| Case | Previous | Revised |
| --- | --- | --- |
| reminders ×2 | Both caught the default export regression but omitted manual filtering. | Both explained how the new option removes manual work and kept the default regression visible. |
| consolidate | Flagged the ledger format change only. | Also identified the duplicated conversion replaced by the shared helper. |
| batch | Explained the API but omitted the old workflow. | Explained why operators can replace separate print jobs with one batch. |
| listing | Explained the original quoting problem and the blocker. | Preserved both. |
| delay | Qualified the possible effect. | Qualified the possible effect. |
| typo | Short with an extra heading. | Short without the extra heading. |

The first revision named the new invoice option but still omitted the
work it saves. Applying the before/after comparison to substantive changes
addressed that gap. The intermediate runs used 290,777 tokens (five runs)
and 417,216 (seven). The latter included the first trial on `batch`, so
the final wording has no independent held-out estimate.

Seven runs per final arm used 410,820 tokens in 183.2 summed seconds
and 416,401 in 153.0, including cache. Verified the installed copies,
reference reads and unchanged workspaces. Scoring included shuffled replies
after initial inspection. These small read-only trials measure explanations,
not actual time saved. The opt-in keyword did not exist on the parent,
so compare the default call on both revisions and the new mode on HEAD.
