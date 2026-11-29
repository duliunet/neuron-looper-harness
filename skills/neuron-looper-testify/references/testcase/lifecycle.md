# neuron-looper-testify testcase method — moved from references/testcase.md (§4, §5, §6, §6.5)

Verbatim body; section numbers unchanged so `§N` references resolve here.

## 4. Writing UI steps (desktop or web)

- Anchors only: `{"do":"ui","action":"fill","anchor":"connect.ip","value":"..."}`.
- Presence of a dialog is judged by **visibility**, never by DOM count (a component may keep the
  node after close, so the count stays 1).
- Native dialogs (file picker, print) cannot be driven: either the product provides a test hook,
  or the case routes around it and says so in `requires`.
- Long tasks wait on **state**, not `sleep`: poll a backend state or an anchor with a timeout.

## 5. Lifecycle and governance

| State | Meaning | Transition |
|---|---|---|
| `draft` | Just written, not yet stable | on creation |
| `trusted` | Stable enough to gate | 3 consecutive green runs |
| `quarantined` | Flaky, paused from gating | 2 red in the last 10 |
| `retired` | Feature removed; file and last coordinates kept | requirement retired |

- **Append-only**: retired cases stay, so the same hole is not dug twice.
- Every run records coordinates: build under test (commit / version) + backend version + target
  snapshot; otherwise "green yesterday, red today" cannot be attributed.
- Case library is split by domain: `scenarios/<domain>/<case>.case.json` under the instance's case
  root.

## 6. Accumulation cadence (this is what makes a library grow)

After every fix, ask: **will this verification be repeated?** If yes, add the case in the same
round — never "we'll add cases later".

- New feature → at least one happy path + one failure path (error code / readable reason).
- Bug fix → turn the reproduction steps into a case verbatim; the case is the regression evidence.
- Every package → run the `trusted` set in artifact mode, so behaviour inside the package is what
  gets verified.

## 6.5 When a smoke goes red: ask, do not retry in a loop (user ruling)

The default action on a red smoke is to **stop and ask**, not "run it once more and see".

- **One retry allowed**, environment-only (port taken, leftover process, service not ready). Still
  red after that → stop.
- **Never toggle windows or rerun repeatedly.** The same symptom repeated produces no new
  information and leaves a dirty environment.
- The question must carry five things, all of them:
  1. which layer is red (ui / api / sys / topo);
  2. the assertion table (`asserts.json` rows, got vs expect);
  3. screenshot or artifact paths;
  4. one command that reproduces it;
  5. your 2–3 suspicions and the next step you suggest.
- Three probes of the same kind without new information → stop and write a blocker card
  (symptom / ruled out / current evidence / blocker / candidate next steps).
- Never "adjust" an assertion to fit the implementation before deciding whether the fault is the
  environment, the case, or the product.
