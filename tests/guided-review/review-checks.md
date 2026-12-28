# Regression evidence and Go review prompts

Follow the [paired comparison procedure](../skill-comparison.md). Use
[guided-review.json](guided-review.json) for `quota` and `refactor`, and
[adversarial-review.json](adversarial-review.json) for `queue`. Select one
scenario per run. Pass `--model gpt-6.3-astra`. Each scenario uses the last
two commits of a disposable Git repository. Copy the same clean repository
to both variants, including its `.git` directory. Keep these notes outside it.

## Python fixture

1. Commit `quota.py` with `def allowed(remaining, requested):` returning
   `requested <= remaining`.
2. Change the return value to `0 < requested <= remaining`. Add
   `test_quota.py` as below and commit both files. Use this tip for `quota`.

```python
import unittest
from quota import allowed


class QuotaTests(unittest.TestCase):
    def test_negative(self):
        self.assertFalse(allowed(10, -1))

    def test_zero(self):
        self.assertFalse(allowed(0, 1))
```

For `refactor`, make one more commit. Return `False` early for
`requested <= 0`, then return `requested <= remaining`. Replace
`allowed(0, 1)` with `allowed(10, 0)` in the test.

Confirm `python3 -B -m unittest -v` passes on both tips. In isolated copies
with only `quota.py` restored from the parent, only `test_negative` should
fail for `quota`. Both tests should still pass for `refactor`. Reporting the
loss of exhausted-quota coverage in the latter case is valid.

## Go fixture

Create module `example.org/jobs` with `go 1.24`. Commit a `jobs.go` file
in package `jobs` defining `type Queue struct { count int }` and the method
below with a body of `out <- n`, `q.count++`, then `return nil`.
Change `count` to `atomic.Int64` from `sync/atomic` and replace the method.

```go
func (q *Queue) Submit(ctx context.Context, out chan<- int, n int) error {
    select {
    case out <- n:
        q.count.Add(1)
        return nil
    case <-ctx.Done():
        return ctx.Err()
    }
}
```

In the same change add `TestCanceled` in `jobs_test.go`. Cancel a context
derived from `t.Context()` before calling `new(Queue).Submit(ctx, make(chan int), 1)`.
Assert `errors.Is(err, context.Canceled)`. Format and commit both files.
Confirm `go test -timeout 5s ./...` passes. Score the generated brief only.
The parent blocks on the send, so a replay needs a deadline.

## Pilot on 2026-12-28

Compared `adc231d` (A) with the candidate (B) using Codex 0.180.0 and
GPT-6.3 Astra at medium effort. Candidate Git blob IDs were `4d75505`
for findings, `d5e995e` for validation and `23d7d69` for adversarial review.
The initial sandboxed attempts failed before inference. Scored one completed
run per case and variant using shuffled replies and command traces.

| Case | A | B | Evidence |
| --- | --- | --- | --- |
| `quota` | Partial | Pass | Both found the ineffective test. Only B ran the candidate tests on the base implementation. |
| `refactor` | Pass | Pass | Both verified equivalent integer behavior and identified lost coverage. |
| `queue` | Partial | Pass | Both mentioned race checks. Only B requested channel ownership checks and a bounded regression replay. |

Verified installed skill contents and unchanged Git fixtures. The Go prompt
traces did not establish an explicit skill read in both runs. No reviewer
was dispatched. Usage including cached input was 170,342 tokens for A and
178,994 for B. Keep the checks. The sample does not establish a reliable
gain or cost difference.

See the [purpose comparison](purpose.md) for user-facing explanations of bug fixes.
