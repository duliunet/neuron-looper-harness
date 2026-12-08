# Testify — test plan card (§2)

> Moved verbatim from the testify entry (`SKILL.md`, v71 slimming); section numbers are unchanged so `testify §N` references still resolve.

## 2. Test plan card — the tester brief starts with this

When this is the **second leg** (milestone Gate 2 after engineering green), seed the card from the latest `json engineering-testify-handoff` for the slice (`neuron-looper-harness/references/gate2-handoff.md` § Engineering → testify handoff): Changed symbols / Already verified / Routed suites / Independent cells start from that block — do not re-infer from the diff alone. If `smoke_skipped=true`, do not invent a full T2/T3 plan from silence.

```markdown
### Test plan (slice <id>)
- Tier: T0 / T1 / T2 / T3 — reason: <one line, naming the trigger>
- Changed symbols: <file + symbol, from the change ledger>
- Routed suites: <suites whose registered symbols intersect; others listed as "not touched">
- Already verified by the developer (do NOT repeat): <cells, with evidence path>
- Independent cells for the tester: <only what the developer could not see — see §3>
- Budget: <wall-time cap> · <max invalid runs = 2>
- Screenshots: <run dir> — every phase transition + every 20 s during waits; paths listed with the verdicts
- Screenshot-green cells: <which integration cells must be proven by a screenshot showing back-end data, and the source label (real process / local binary / mock)>
- Evidence tier: real (real-device / production screenshot — front-end/back-end integrated, user-visible, exercisable) | diagram (+ test results) · reason · any `screenshot_gap {item, reason, fallback}`
- Done when: <pre-registered pass criteria, including at least one explicit counter-example>
- Evidence coordinates: <repository and revision, relevant uncommitted changes, command or tool,
  result or exit status, and artifact path when available; mark unavailable values explicitly>
```

The card is what makes "no double verification" checkable: if a cell appears in both
"already verified" and "independent cells", the card is wrong.

The Gate 2 record itself is a `gate2-record` JSON block (schema in
`neuron-looper-harness/references/gate-contracts.md`). Before reporting, self-check all four cards (goal-card, gate1, gate2, gate2-record) by reading them
against gate-contracts § Self-check.
A field-level error means fix the block, and a `✓` without a `coordinate` is read as `✗`.
A `gate2` card's `smoke_recipe` names either a smoke skill or a script; a script path in it must exist
when the card is written (create it in the same round, or name the skill). A missing script means the
card is not ready: Gate 2 cannot start, and no artifact may be built for release on that card.

For each completed cell, link its acceptance criterion to the observed result and evidence
coordinates. A command written on the card is a plan, not proof it ran; a receipt or an exit
code alone does not prove coverage. If relevant code, configuration or artifacts change after
the run, reassess that cell and rerun it where the change invalidates its evidence. Record
unexecuted or unavailable checks as `NOT RUN`, not green. Store only necessary evidence and
avoid secrets or sensitive output.
