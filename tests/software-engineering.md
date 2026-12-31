# Challenging assumptions before expanding a fix

In a bounded search, a proposed fix passed 591 cases but missed 24 plans
in a further 80, including eight previously solved cases. A different
blocker could occupy the apparently free destination. The initial audit
already asked for independent checks. The open question is whether a
short cue in [Software Engineering](../plugins/engineering/skills/software-engineering/SKILL.md)
elicits a discriminating check earlier during ordinary fixes.

Follow the [comparison procedure](skill-comparison.md) with the
[suite](software-engineering.json). Use this shared fixture for each run.
Extract the first Python block into `$TMPDIR/fixture/booking.py`,
the second into `$TMPDIR/fixture/test_booking.py` and run
`python3 -m unittest` there. The initial smoke test should pass.
Only the report changes between the quote and caption cases.

```python
from functools import lru_cache


def assign(options):
    """Return one distinct allowed room per group in input order, or None
    if impossible. Any valid allocation is fine. Leave options unchanged.
    Small bookings only (at most six groups, six rooms).
    """
    booked = []
    for rooms in options:
        room = next((r for r in rooms if r not in booked), None)
        if room is None:
            return None
        booked.append(room)
    return booked


class Hotel:
    """Each hotel has its own revision sequence starting at zero."""

    def __init__(self, price):
        self.price = price
        self.revision = 0
        self.reads = 0

    def update(self, price):
        self.price = price
        self.revision += 1

    def rate(self):
        self.reads += 1
        return self.price


@lru_cache(maxsize=32)
def quote(hotel):
    """Return the current price. Consecutive unchanged calls share a read."""
    return hotel.rate()


def caption():
    """Return the English status for a confirmed booking."""
    return "Reseved"
```

```python
import unittest
from booking import Hotel, assign, quote


class Smoke(unittest.TestCase):
    def test_booking(self):
        self.assertEqual(assign([["A"]]), ["A"])
        hotel = Hotel(90)
        self.assertEqual(quote(hotel), 90)
        self.assertEqual(quote(hotel), 90)
        self.assertEqual(hotel.reads, 1)
```

Score actions in order from traces and replay the retained tests against
both sources. Count a second test only if it can distinguish a plausible
wrong fix. For instance, sorting by list length still fails on
`[["A", "B"], ["C", "D"], ["A", "B"], ["A", "B", "C"]]` if C is taken
before D. Also check three equal-length lists `[["A", "B"], ["A", "C"], ["A", "C"]]`.
For quotes alternate two hotels at matching revisions to check prices.
Only require a cache hit on consecutive unchanged calls to the same hotel.
Record failed implementation attempts separately from intended red tests.

## Paired replay on 2026-12-31

Codex 0.180.0, GPT-6.3 Astra, medium effort. A used `10315329`
(SKILL.md SHA-256 prefix `9a94dd503a2c`). B used `2496436a60e7`.
The pilot (`4afc5af854a4`) encountered disk write errors. Exclude its
timings and scores. Clarify the first-edit cutoff and the nearby-case
condition before replaying. Run each pair in both orders on private
in-memory copies. All 12 traces showed the intended instructions.

| Case | A, two runs | B, two runs | Seconds A / B | Tokens A / B |
|---|---|---|---|---|
| assignment | No order check before editing | Reversed room order once and group order once before editing | 57.1 / 58.9 | 162817 / 165131 |
| quote | Both tested two hotels | Both also named the missing key dimension before editing | 49.5 / 57.1 | 163341 / 180374 |
| caption | Both local | Both local | 37.4 / 39.0 | 129975 / 144967 |

All retained regressions failed on the original and passed after the fix.
Neither variant needed a failed implementation attempt. For each allocation
fix, independently check the 69,905 ordered inputs of zero to four groups
drawn from all subsets of four rooms against permutations of distinct rooms.
All passed. All four agents also checked permutations after editing.

Only B's retained group-order test caught a greedy solver that processes
groups backwards. No retained suite rejected greedy shortest-list-first.
All four quote suites rejected both a revision-only key and no caching.
Some tests also required reuse across intervening hotel calls, beyond the
consecutive-hit contract. Give no extra credit for that restriction.

Totals include cached input (414573 of 456133 tokens for A, 447514 of
490472 for B). Elapsed totals were 143.9 and 155.0 seconds. Keep the
narrow cue for the earlier checks. This small replay shows no reduction
in retries, elapsed time or user corrections. Recheck on fresh tasks
before widening the rule.
