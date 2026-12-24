# Gate 2 spec alignment and the milestone contract

> neuron-looper-harness reference. **Read when**: entering Gate 2 (both branches), and whenever a milestone invoked this skill — Gate 2 sections only; do not re-read the milestone skill or initialize (`references/read-budget.md`).
> For sign-off exceptions, direct steps, milestone fields or handoff schema read the corresponding section of `gate2-handoff-detail.md`.

## Gate 2 — Spec alignment (user confirms before engineering)

Runs on both branches (after a Verdict with implementation work, or straight after Gate 1 on the no-court path). Post the sign-off card (`references/discussion-protocol.md` §6) as chat text before the sign-off panel; the user approves from the card, never from the spec file. The spec points:
- Goal + observable done-condition from the goal card (`references/work-kinds.md` §1), refined by the Verdict's smoke facet — never invented here.
- Route repository edits, including docs, to engineering. Work without repository edits follows `work-kinds.md` §2 in the main thread after sign-off.
- Slice order and priorities · constraints / non-goals / open ambiguity.
- Frontend slices: name the smoke handles the slice adds (`neuron-looper-testify/references/ui-smoke-handles.md`).
- Slice size: ≤ 3 working-spec items, one module, one smoke recipe (≤ 5 files, ≤ ~300 net lines, ≤ 1 new mechanism); bigger → split here, hand over the first slice, the rest become `todo` rows.

Repository edits: after sign-off (or a §2b.3 merge) compress to a ≤1000-char spec (`references/wording.md` §2 / §3, carrying `change_tier`) and ★EXPLICIT INVOKE★ `neuron-looper-engineering`. The compressed spec opens with a **Genome Slice**: the 1–5 `gate1.genome_seed.matched` rows copied verbatim from the genome (definition · decision method · thresholds · direct parent), then the line "Derive the approach from these rows' decision method and thresholds; if the spec conflicts with them, stop and report — do not invent an alternative." The slice is not counted in the 1000-char cap; no slice → no dispatch. no implementation work → deliver Verdict + panorama and stop. Crew self-driving mode: a dated crew authorization card is the sign-off unless the slice leaves its scope / budget, touches the framework substrate, or makes an uncovered design choice. Rule of the next tool call: after sign-off and successful card read-back the very next tool call is `Skill(neuron-looper-engineering)`; late discovery → invoke now with the existing diff, record "invoked after N edits"; engineering's exit report is relayed verbatim. Details and reasons → detail § Gate 2 — Spec alignment.

## Thin path — code fast lane (work-kinds.md §2b)

Only an eligible tweak with all required inputs, genome seed and valid same-scope authorization already present may write the three blocks together. Otherwise write per stage and wait for missing decisions. Never pre-write approval.

Apply §2b.1. Use one clean read-back of the saved blocks per write. First verify `goal-card` then `gate1` (court none, genome_seed) against the `gate-contracts.md` checklist. Post the §6 sign-off card and verify authorization (§2b.3). Then verify `gate2` with change_tier. Stop at the first failure, fix and recheck. Only then send the Genome Slice and ≤1000-char spec with tier and route to `Skill(neuron-looper-engineering)` as the next call.

## Called from a milestone loop (contract)

Core back-end algorithms, framework base and uncertainty always require full harness and mandatory fresh-session independent review. Prior grounding never waives either. Otherwise default to harness. Direct engineering requires an eligible tweak or the user's explicit request for engineering (work-kinds.md §2b.1).
- **Input**: working spec + slice (with its gear) + the milestone's Stage-1 spec + cost-of-inaction row; consume its calibration, do not redo it.
- **Gate 2 alignment**: align that Stage-1 spec in place; it is the ≤1000-char engineering spec.
- **Grounding record** — on engineering green, record the panorama, ruling and coordinate receipts for reuse only.
- **State head**: rewritten twice (grounding done · control returns); every user question is first a pending-decisions row.
- **Spec loading**: follow the milestone's spec-control; no full read without its condition.
- **Goal anchor (v33)**: scope = this slice's unticked plan rows + their goal; design contradiction → mark the row ⚠, return to the discussion lane.
- **Return**: hand back with engineering's exit report incl. `engineering-testify-handoff`; copy the block beside `🏗 奠基记录`; engineering green is the first gate only.

Cheap-question rule still applies at the door (work-kinds.md §2b: short pipeline, markers still land).

## Engineering → testify handoff (mandatory on green return)

Testify runs in two legs (engineering self-verify T0/T1, then milestone Gate 2 T2/T3); this block is their shared contract. Schema and validation → detail § Engineering → testify handoff.

### Producer — engineering exit report

Every green return carries one fenced `json engineering-testify-handoff` block before control returns; missing or placeholder fields = `engineering✗` for the testify leg. **Before writing the block, read detail § Producer** for the field table (`slice_id` · `change_tier` · `smoke_skipped` · `smoke_skip_reason` · `changed_symbols` · `self_verify.{tier,cells,testify_card}` · `routed_suites` · `already_verified` · `uncovered` · `commit` · `green_gate_command`), the example and the `tweak` deltas.

### Consumer — milestone Gate 2 / testify second leg

Before a new Test plan card: read the latest handoff for this `slice_id` → seed the card (`Changed symbols` · `Already verified` (not re-run) · `Routed suites` · `Independent cells` from `uncovered`) → `smoke_skipped=true` means no invented T2/T3 plan (only T0 may record `receipt.smoke=n/a` + reason) → tier still per testify §1 → `gate2-record.receipt.testify` cites the Gate 2 card. Numbered steps → detail § Consumer.

### Testify second leg — hard trigger outside the shortcut

Only non-integrated docs, config or eligible tweaks may record `testify n/a` with a reason and omit milestone multi-node smoke and Gate 3. An existing Gate 3 must pass. Keep the green receipt, actual test results and frontend screenshot with URL verification.

Outside that shortcut, on engineering's green return the **next tool call is `Skill(neuron-looper-testify)`** — before the slice-exit checklist, a `gate2-record`, or "已收口". Skipping it = `testify✗ not invoked`; a work-session coordinate, "已调入" prose or engineering's own run is not a receipt. Testify returns the plan card and the evidence tier; harness writes `gate2-record` (`receipt.testify` = coordinate (`ses_…@HH:MM` or commit hash) + `plan_card`, `evidence_kind` + `evidence_reason`, `screenshot` / `diagram`) and runs `scripts/receipt-check.py <spec> --phase` (strict turns on by itself at `阶段` gates / ship / close) (manual fallback: check the same fields by hand, § gate2-record). Missing receipt or a non-zero exit blocks slice exit and close. Evidence tiers: `real` (real-device / production screenshot) is required for frontend changes and a front-end/back-end integrated, user-visible surface that can be exercised (`gate2` `integration: true`); a backend-only, library, framework or not-yet-wired slice uses `diagram` (architecture / flow diagram, e.g. mermaid, plus the test results). A `real` item that cannot be captured → `screenshot_gap {item, reason, fallback}`; the user accepts the gap.

### Testcase write-back

Before checking a green `gate2-record`, record `receipt.testcase` if the slice is T2/T3, has
`receipt.smoke.status=✓` or fixes a bug. Cite an existing `.case.json` file, session coordinate
or commit hash with `✓`, or give a reason for `n/a`. Equivalent prose belongs under the same
slice heading. See [Gate 2 contracts](gate-contracts.md) for the schema and date cutoffs.

### Harness relay

Harness as caller copies the handoff block next to the slice's `🏗 奠基记录` in the same round; Gate 2 reads it from the spec, never from chat memory.
