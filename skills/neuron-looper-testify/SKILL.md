---
name: neuron-looper-testify
description: "Test economy for the neuron-looper family: size verification to risk, no double measuring, routed findings, determinate smoke verdicts. Invoked at every non-exempt milestone Gate 2."
---

# Neuron Looper Testify

Purpose: how much to test and what a test report hands back — the first call of every non-exempt milestone Gate 2 (main thread or dispatched tester). English only; user-facing text in the user's language. On entry write `阶段: testify`; on a green receipt hand over with `阶段: gates`; red → back to `engineering`.

| Moment | Do / read |
|---|---|
| Gate 2 entry outside the reasoned docs/config/eligible tweak shortcut | this skill is invoked by a real `Skill` call (hard trigger from harness / engineering / core) → pick tier T0–T3 below → write the plan card (`references/test-plan-card.md`) → choose the evidence tier (`references/screenshots.md` §1f) → next tool call = the project's smoke skill |
| End of every test report | findings table (`references/findings.md`, §6) + status-flow ⑤ |

Fatal rules: ① self-verification (units, developer runs) never closes Gate 2 — only a T0 card or a justified `smoke_skipped`. ② The routed recipe runs by invoking the smoke skill, never a hand-written script. ③ Every cell is a determinate verdict with proof; hedged = `NOT RUN`. ④ No second measurement without added independence; T3 at most once per close. ⑤ Receipt `testify✓ smoke✓` carries this call's coordinate, the plan card path and the evidence tier — or the honest `✗`; no receipt blocks slice exit and close. ⑥ Frontend changes, including tweaks, require screenshot and URL verification. Follow `references/screenshots.md` for gaps. Other full receipts may use a diagram and test results.
Before acting, batch all triggered independent reads in one call, heading first (`neuron-looper-harness/references/read-budget.md` §3).

Comparison premise: for comparative/before-after tests during feature development, use the most time-saving test workflow that gives sufficient evidence to verify the change; stop once that evidence is sufficient instead of pursuing exhaustive coverage. Keep full or strict verification when required by release acceptance, core-algorithm gates, or an explicit user request.

## Depth ladder (full text and rules: `references/depth-ladder.md`)

| Tier | Trigger (any one) | Who | What runs |
|---|---|---|---|
| T0 unit | pure logic, no new I/O path or process boundary | developer | units + mutation checks |
| T1 self | a path units cannot reach (real RPC / scheduler / socket / restart) | developer | T0 + one single-process real run |
| T2 targeted | crosses nodes / versions · changes a contract · touches a safety boundary | tester | suites whose symbols intersect the ledger + the slice's new cells |
| T3 full | public surface change · code deletion · milestone close | tester | every suite, once |

Escalate on doubt, never on comfort; batch T2 for neighbouring slices; the tier is written on the card. Smoke tool ladder: MCP → direct HTTP RPC → shell over the existing channel → one-off script last (a re-implementing script is a finding).

## Read-on-entry table

| Moment | Read |
|---|---|
| Gate 2 entry · single-threaded Gate 2 detail | `references/depth-ladder.md` (§0 · §1 · §1b) |
| Writing the test plan card | `references/test-plan-card.md` (§2) |
| Capturing local command evidence (optional) | `references/evidence-runner.md` |
| Deciding whether a second party re-measures | `references/independence.md` (§3) |
| Before writing any test report | `references/findings.md` (§6) — three-part summary first, then status flow |
| Developer self-verification (engineering) | `references/developer-side.md` (§8) |
| A screenshot-bearing run · integration acceptance · choosing the evidence tier for the receipt | `references/screenshots.md` (§1d · §1e · §1f) |
| Writing any cell's verdict, the Gate 2 receipt or the tally | `references/verdicts.md` (§1c) |
| A red cell after a design change · a baseline mismatch · an invalid run · a task-shaped run starts · before reading an A/B number | `references/stop-rules.md` (§4 · §4b · §5 · §5b · §5c) |
| A root cause is unreproduced or contested · the 2nd root-cause pivot on one symptom | `references/discriminating-experiment.md` (§5d) |
| A red cell looks like upstream behaviour, or a known bug/limitation is suspected | `neuron-looper-harness/references/web-research.md` |
| Closing a tester round · picking a tier for an area with history | `references/yield-ledger.md` (§7) |
| Before dispatching a tester · before declaring Gate 2 closed | `references/anti-patterns.md` (§9) |
| A frontend module hands over or is tested | `references/ui-smoke-handles.md` |
| A run needs cross-machine diagnosis, remote commands, a persistent terminal or a desktop session (a `gate2` `smoke_recipe` naming a remote node → mandatory: `debug✓@<coordinate>`) | `neuron-looper-debug/SKILL.md` (execution extension; enter from the routed smoke skill when §1b's next-call rule applies) |
| A verified path will be repeated, a bug fix needs its reproduction kept, or the user asks to make a click a regression | `<prefix>-testcase` (this project's coordinates; method in `neuron-looper-testify/references/testcase.md`) |


## Rules held in references (one-line form; §4b · §5b · §5c → `references/stop-rules.md`, §5d → `references/discriminating-experiment.md`, §7 → `references/yield-ledger.md`)

- **§1c Determinate verdicts**: each cell `PASS · measured` / `PASS · reasoned` (deterministic paths only) / `FAIL` / `INVALID` / `NOT RUN` with proof; hedged = `NOT RUN`; a passing stub proves the stub; receipt derives from the cells; report the tally.
- **§4 Red after a design change**: classify by a control run on the previous verified commit (red there → expectation drift; green there → regression; flaky both → noise), never by reading code.
- **§5 Harness defects**: two invalid runs in one round → stop, report `harness defect`, fix, resume once; invalid runs renamed and counted, never evidence; every judge has a cell that can go red.
- **§8 Developer side — term check tests**: each in-scope code-used term row's check test is a cell (reported as a term × test matrix); missing, failing or a false `n/a: no code use` is `FAIL` (`references/developer-side.md`).

