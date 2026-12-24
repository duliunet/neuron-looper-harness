# neuron-looper-testify testcase method — moved from references/testcase.md (§4, §5, §6, §6.5)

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
| `trusted` | Stable enough to gate | `--promote` after 3 consecutive green runs |
| `quarantined` | Flaky, paused from gating | Suggested after at least 2 reds in the last 10 |
| `retired` | Feature removed; file and last coordinates kept | requirement retired |

The [generic runner](case-method.md#3-runner-contract) appends one row per executed case to
`<runs-dir>/testcase-history.jsonl`. The first row also points to the report and snapshot.
Run-only rows do not affect streaks. Keep the case and archive roots stable because history
matches on case ID and relative path.

Use `--list` to check streaks and suggestions. `--promote PATH` uses existing history.
`--run PATH --promote` archives the current verdict first, then counts it. Only an eligible
`draft` changes, by atomic replacement. Serialize promotions. Symlinks and changed files are
refused. Decide quarantine manually. Use `--run --trusted` for gating, since `--all` and
`--domain` also select quarantined and retired cases.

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

For a green slice at T2/T3, with successful smoke or marked as a bugfix, write
`receipt.testcase` in its `gate2-record`. Supply a session coordinate, commit or existing `.case.json` path with `✓`,
or a concrete reason for `n/a`. For same-slice prose equivalents and enforcement see
[gate contracts](../../../neuron-looper-harness/references/gate-contracts.md).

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
