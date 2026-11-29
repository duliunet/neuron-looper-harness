# Testify — developer side (§8)

> Moved verbatim from the testify entry (`SKILL.md`, v71 slimming); section numbers are unchanged so `testify §N` references still resolve.

## 8. Developer side (engineering)

- **Invoke this skill before self-verification** (T0/T1): pick the tier, write the card, then run.
  The card and its screenshot list are part of the hand-back; a self-verify without a card is
  `testify✗`.
- Self-verify at the tier the change needs (T0 or T1), and **list every verified cell with its
  evidence path** in the hand-back report — that list becomes "already verified" on the next test plan card.
- **Visible-surface runs follow §1d**: screenshots at every phase transition and at least every 20 s
  during long waits; a long wait without periodic capture is not evidence.
- When a path cannot be observed from outside, add the smallest read-only probe or log anchor in the
  same slice (and say so), instead of leaving the tester to infer it.
- **A path this slice verified that will be repeated becomes a case in the same round** —
  ★EXPLICIT INVOKE★ `<prefix>-testcase` (coordinates for this project; method in
  `neuron-looper-testify/references/testcase.md`). A fixed bug's reproduction steps become a case verbatim. "Add cases
  later" is how a one-off script gets rewritten every time; the instance carries the case root and
  runner, so a missing instance routes to `neuron-looper-initialize` instead of a hand-rolled script.
- **Frontend modules**: the hand-over includes the UI smoke handles — anchors, read-only state probe,
  dev-only fake source — per the producer contract in `references/ui-smoke-handles.md` §2; testers
  locate and assert through them (§4 there), and a project decides adoption by the pilot A/B (§6 there).
  Once a module has more than one tester round, the tester's driver, an anchor snapshot and
  scenario routing go into the repo (§4b there) so later rounds stop rebuilding the harness.
- **Term check tests**: when the spec has a Terms & Definitions section, each in-scope row's check test
  (`neuron-looper-core/references/term-pointers.md` §6) runs in the T0 set and is listed as its own cell
  (cell label = the term's plain name + `核对 · PASS · measured` / `FAIL`, never a bare ID); a row with no check test, or `n/a: no code use` while code implements it, is a `FAIL` cell, never `NOT RUN`. The cells form a term × test matrix in the report; an 算法 or 理论 row also needs a known-answer sample (from the row's outside evidence) in its check test.
- Before reporting done, check the findings routed to you from the last tester round are addressed or explicitly deferred.
- **Every new guard or branch gets a mutation proof**: revert that guard alone (one branch at a time when it has several) and a named test must turn red; a suite that stays green with the change deleted proves nothing and is a finding. Helper-level tests rarely satisfy this — at least one test must drive the real loop/callback the guard lives in.
- **A user-added acceptance scenario is run as a test before anything ships** (e.g. "the link drops for more than N minutes"): split it by phase of the lifecycle it can land in; if any phase yields a false verdict, stop before building, report the evidence and the smallest fix, and wait for the user's decision.
