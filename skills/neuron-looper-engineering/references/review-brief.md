# Review brief template

> neuron-looper-engineering reference. **Read when**: dispatching any code review (Stage-3 review pass, re-review of an increment, Stage-4 aggregate review), to a subagent, another session, or yourself.
> Its output fills the review receipt in `neuron-looper-harness/references/gate-contracts.md` § Review receipt.

## Brief (paste and fill)

```
Review target: <repo> <base_sha>..<head_sha>   (incremental re-review: <reviewed_sha>..<head_sha>)
Diff stat:     <`git diff --stat <base>..<head>` summary line>
Scope / intent: <one or two lines: what the slice is meant to change>
Context:       <architecture diagram: ASCII, ≤ one screen, components + data/control flow of the touched area,
               landing sites marked> · <genome table: term ID → name → one-line meaning → where defined;
               only terms the diff uses>; neither exists → author a minimal one for this review, never omit;
               a `change_tier: tweak` review may give one line instead (touched component + terms used)
Suspected bug directions: <from the assume-bugs round: where bugs likely hide and why — extra focus only;
               it never narrows or drops a named dimension; omitted in a fresh-session final review brief>
Run tests:     <project test command(s) from repo-map>; if you cannot run them, say why.
Named dimensions (all required): semantic correctness · concurrency/races · boundaries and safety ·
               **performance** · **elegance** · comments/wording · test coverage · **genome fidelity**.
Before reviewing, Read `neuron-looper-engineering/references/code-review-fallback.md`
               § Backend: elegance and § Backend: performance (other stacks: the matching
               elegance/performance sections) and `references/anti-patterns.md`; naming the file is not reading it.
               Performance must name the hot path, complexity, allocations or query count — "looks fine" is not a review.
               Concurrency must follow every timeout / cancel / close path down to what it started
               (worker threads or goroutines, connections and dials, file handles, timers) and show each is
               released — an outer deadline that returns while an inner blocking call keeps running is a finding.
               Elegance must name bloat: duplication, dead code, needless layers or a simpler equivalent;
               **and** whether the diff is surgical vs a large rewrite, and whether framework /
               substrate capabilities were reused vs reinvented; and **list every new function /
               method or changed signature in the framework base** (layers the owning milestone
               names) — each without the user's recorded approval
               is 必改 (guard rails inside existing functions and `_test.go` helpers exempt; a same-file
               unexported helper changing no signature needs a new-code table row with signature,
               call sites and why no reuse instead — a missing row is 必改);
               a nested closure standing in for a helper counts as a new method.
Term pointers: when the spec has a Terms & Definitions section or the diff touches a concept defined in the milestone's
               `references/<prefix>.genome.md` (fallback `terms.md`), Read `neuron-looper-core/references/term-pointers.md` §6–§7;
               every defined concept the diff implements carries `see Txx`, matches its row (definition, thresholds,
               units, decision method) and has a passing check test; a redefinition, a second name for a row, a
               row-code mismatch, a missing `see Txx`, a missing / failing check test or a false `n/a: no code use`
               is 必改 (each is a gate FAIL, never deferrable as debt). Tracing: a new function, plan row or diagram box that traces to no term row is an orphan (应修); a `see Txx` pointing at a retired or missing row is 必改; the commit message may end with a `Terms:` trailer for tooling. Findings written for the user use the term's plain name only, never a bare ID.
Genome fidelity: does the change follow the matched genome rows' definition, decision method, thresholds and parent-chain invariant (the Gate 1 `genome_seed`)? An approach that departs from the genome, or re-derives a core rule without it, is 必改 (P0).
Reuse check:   check the author's 复用表 / 新造表 against the diff — every new non-test symbol has a row;
               for each new-code row, search the places it names (and the framework base) yourself and
               say whether an existing capability already covers it. A missing row, an unchecked row, or
               a re-implementation of an existing capability is 应修 (framework base: 必改).

Return, in this order:
1. Verdict line: 必改 n / 应修 n / 建议 n
2. Each finding: [必改|应修|建议] path:line — problem — suggested fix
   Then one line per dimension (concurrency · boundaries/safety · performance · elegance · wording · tests · term pointers when the spec has terms · genome fidelity): findings or "checked, none"
3. Tests: each command run, with its result (pass/fail counts or the failing lines),
   or the reason it could not run
4. Reviewed head: <head_sha> (the exact state you read)
```

## Brief completeness (before spawning)

A brief that does not name **performance** and **elegance** by name (listing only correctness / races /
regression / style / simpler-equivalent) is incomplete: do not spawn it; fix the brief first. A review
already returned from such a brief is re-dispatched with the missing dimensions named. A brief without the
`Context:` architecture diagram and genome table (tweak: the one-line form) is incomplete too. A brief that does not name genome fidelity is incomplete the same way.

The brief sent is this template, filled — pasted, or the file path plus the filled fields; a free-form brief is
incomplete. The main thread never narrows it: no speed or brevity instruction ("be quick", "crisp and fast",
"only check X") and no dropped dimension; a review run from a narrowed brief is `review✗`.

An interrupted review (aborted, timed out, context lost, no receipt) is re-dispatched with the same brief and
agent type — never skipped, never replaced by a self-review. No receipt, no commit — unless the user skipped review
before it started (§ Skipping review).

A finding dismissed as pre-existing (race-detector report, flaky test, lint) needs proof in the receipt: the same
report reproduced on `<base_sha>` (command + output). Without it the finding counts against this diff.

## Fresh-session final review — core back-end algorithms

**Core back-end algorithm** = a diff that changes concurrency / locks / queues, protocol framing or
EOF / session lifecycle, data integrity or persistence, retry / timeout / scheduling state machines,
or the shared framework substrate (core ⑤). Apply this rule to uncertain changes too. Require full harness regardless of prior grounding or direct requests. Auto never waives this review or decides its findings. For such a slice:

- **Two rounds, then stop.** Round 1 = one **fresh-session** independent review: a new spawn with no
  `sessionID`, never used by an earlier review of this slice and never the authoring session.
  Round 2 = the **main thread**, after the user has answered (the model shows round 1's report, lists each finding in plain words with a recommendation, and asks before acting): it fixes the 必改 / 应修 the user approved, checks each one itself
  (`file:line` + the test that proves it), and closes the slice. No further reviewer spawn,
  fresh or resumed — a fresh reviewer starts from zero and always finds something new, so a
  third round never converges. A fix the main thread cannot prove, or a new risk outside round 1's
  findings, goes to the user (`status: open: <item>`), not to another reviewer.
- Its brief is neutral: target range, diff stat, intent, the incident evidence / acceptance facts,
  tests to run. No "已改 / 按你意见 / 上一轮结论", no list of earlier findings, no author verdict.
- It runs before commit / push. A fresh review after the push is a late review: record
  `status: open: 推送早于独立终审` and fix forward.
- Round 1 receipt marks `fresh: yes`; round 2 is a main-thread receipt `fresh: main-confirm <round-1 ses_…>` + the coordinate of the user's answer
  listing each finding → fixed at `file:line` / test, or a written "knowingly not fixing" reason.
  A resumed reviewer (`fresh: resumed <ses_…>`) cannot close the slice.

A **spec** review before construction follows `neuron-looper-harness/references/spec-review.md` (full round + one delta round); the delta round never applies to code review.

## Skipping review — user choice, ordinary changes only

- **Offered** only in the assume-bugs round (`references/core-loop.md` step 3), and only for an ordinary change. A core back-end algorithm change (definition above) never gets the option: its fresh-session review and two-round cap always apply. Unsure whether a change is core → treat it as core.
- **Only an explicit user pick counts.** The agent never chooses it, 【自动档】 included (its recommended option is review).
- **Exempts** this slice's Stage-3 independent review rounds and its Stage-4 aggregate review. **Does not exempt** tests, smoke, the change report, the slice-exit checklist or any gate card. The next slice asks again.
- **Record**: write `receipt.review` with status `skipped (user)` and the user answer coordinate, plus one line `status: not reviewed (user skipped) — <coordinate of the user's answer>` in the slice record (receipt line of the slice-exit checklist) and in the change report's `status:` line.

## Send-back rule

A review reply missing the verdict line, a `file:line` on any finding, or the tests
section (results or a reason) is incomplete: send it back once with the missing items
named; do not record a receipt from it. A reviewer that only reads (e.g. an explore
agent without a shell) states "tests not run: no shell", and the main thread runs them
and records the result in the receipt.
