# Anti-patterns

> neuron-looper-testify reference. **Read when**: before dispatching a tester · before declaring Gate 2 closed

## 9. Anti-patterns

| Anti-pattern | Why it fails |
|---|---|
| Full regression after every slice | Wall time grows with the number of suites, not with the risk of the change |
| Tester re-runs the developer's grid on the same topology | Two measurements, one source of truth — no independence gained |
| Retrying a broken probe until it passes | Turns a harness defect into fake evidence |
| Dispatching a task-shaped run and waiting for the completion notice | A run queued behind a prerequisite burns its whole budget unseen; watch it every 5 minutes (§5c) |
| A red cell declared "design drift" without a control run | Hides real regressions behind a plausible story |
| Reading an A/B whose control never showed the reported symptom | Both arms may share a fallback path the field never takes; see §5b |
| Findings described only in the narrative | The next developer never sees them |
| A green verdict with no cell that could have gone red | Measures nothing |
| A cell closed with "should work / looks fine" or a guessed outcome | Not a verdict; it is `NOT RUN` until measured or proven by a coordinate chain (§1c) |
| A stub or fallback path reported as the real path passing | Proves the stub only; the real path is `NOT RUN` (§1c rule 2) |
| Rewriting the UI driver script every round | The harness is rebuilt each time; persist it once (`references/ui-smoke-handles.md` §4b) |
| A baseline server stood up only to count anchors | A committed snapshot answers the same question in a diff; keep baseline runs for control arms |
| Developer self-check runs one test command when the repo has two (lint/type check and the module suite) | A partial gate reports green; list every gate command in the hand-back |
