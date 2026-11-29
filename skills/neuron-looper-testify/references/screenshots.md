# Testify — screenshot discipline (§1d · §1e)

> Moved verbatim from the testify entry (`SKILL.md`, v71 slimming); section numbers are unchanged so `testify §N` references still resolve.

## 1d. Screenshot discipline — every run with a visible surface

A run that drives a desktop, GUI, installer, login screen or any on-screen state must
capture screenshots, not only logs:

- one at every phase transition (connect / unlock / shell / command / install / verify);
- one at least every 20 s while a single wait exceeds 20 s;
- saved under the run directory named in the report; every verdict cell of such a run
  lists its screenshot path.

A verdict for such a cell without a screenshot path is `NOT RUN`; "waited N minutes and
saw nothing" is a **harness defect**, not evidence. A long wait with no periodic capture
is an invalid run: fix the capture, then resume once.

### 1e. Integration acceptance is screenshot-green

A slice that joins a **front-end surface to a back-end interface** (page + RPC/API, a
desktop client against a real process, a console reading real case data) closes on
screenshots, not on logs or unit tests:

- one screenshot proving the data **came from the back end** — not an empty state, not a
  loading state, not a mock source — plus the reproduction steps that produced it;
- no screenshot → every such cell is `NOT RUN`, and the slice cannot be `PASS`;
- label the source in the report: real case process / local single binary / mock data.
  A mock screenshot may close **layout** cells only; it never closes a functional cell;
- an empty / error / loading screen may be attached as evidence but never counts as green
  on its own.

Exceptions must be written, never silent: a slice with no user-visible surface states that
in one line and keeps its interface/log evidence; a slice with no runnable environment
records the missing environment as a `👀 manual review` line instead of a `PASS`.

**Invocation is mandatory in both lanes**, not only at Gate 2: development
self-verification (T0/T1) invokes this skill to pick the tier and write the card before
running; tester smoke (T2/T3) invokes it again for the independent cells. A slice that
skipped the card records `testify✗` and cannot close.
