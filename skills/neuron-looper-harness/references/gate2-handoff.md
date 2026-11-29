# Gate 2 spec alignment and the milestone contract

> neuron-looper-harness reference. **Read when**: entering Gate 2 (both branches), and whenever a milestone invoked this skill — Gate 2 sections only; do not re-read the milestone skill or initialize (`references/read-budget.md`).
> Lean form: every rule in one line, same headings as `references/gate2-handoff-detail.md`. **On reaching a step whose template, table or reason you need, read that heading of the detail file** (heading first, that section only).

## Gate 2 — Spec alignment (user confirms before engineering)

Runs on both branches (after a Verdict with implementation work, or straight after Gate 1 on the no-court path). Post the sign-off card (`references/discussion-protocol.md` §6) as chat text before the sign-off panel; the user approves from the card, never from the spec file. The spec points:
- Goal + observable done-condition from the goal card (`references/work-kinds.md` §1), refined by the Verdict's smoke facet — never invented here.
- Kind and route: code → engineering; any other kind → its work-kinds.md §2 row, main thread, after the same sign-off.
- Slice order and priorities · constraints / non-goals / open ambiguity.
- Frontend slices: name the smoke handles the slice adds (`neuron-looper-testify/references/ui-smoke-handles.md`).
- Slice size: ≤ 3 working-spec items, one module, one smoke recipe (≤ 5 files, ≤ ~300 net lines, ≤ 1 new mechanism); bigger → split here, hand over the first slice, the rest become `todo` rows.

Code slices: after sign-off (or a §2b.3 merge) compress to a ≤1000-char spec (`references/wording.md` §2 / §3, carrying `change_tier`) and ★EXPLICIT INVOKE★ `neuron-looper-engineering`; no implementation work → deliver Verdict + panorama and stop. Crew self-driving mode: a dated crew authorization card is the sign-off unless the slice leaves its scope / budget, touches the framework substrate, or makes an uncovered design choice. Rule of the next tool call: after sign-off the very next tool call is `Skill(neuron-looper-engineering)`; late discovery → invoke now with the existing diff, record "invoked after N edits"; engineering's exit report is relayed verbatim. Details and reasons → detail § Gate 2 — Spec alignment.

## Thin path — code fast lane (work-kinds.md §2b)

When §2b.1 applies: ① `goal-card` + `gate1` (`court: none`), lint `--require goal-card,gate1` · ② discussion-protocol §6 card (a report, not a panel, under a §2b.3 merge; quote the authorization in `gate2`) · ③ `gate2` / `gate2-card` with `change_tier`, lint `--require gate2` · ④ ≤1000-char spec opening with `change_tier: <tier>` and `route: direct-engineering` · ⑤ next tool call `Skill(neuron-looper-engineering)`. Only a duplicate Gate 2 question is merged; confirmation is never waived. Full steps → detail § Thin path.

## Called from a milestone loop (contract)

A milestone in the construction lane with no grounding record for its slice ★EXPLICIT INVOKE★s this skill; the pipeline is unchanged. Contract rows (full text → detail § Called from a milestone loop):
- **Input**: working spec + slice (with its gear) + the milestone's Stage-1 spec + cost-of-inaction row; consume its calibration, do not redo it.
- **Gate 2 alignment**: align that Stage-1 spec in place; it is the ≤1000-char engineering spec.
- **Grounding record**: on engineering green, one dated line in the milestone's own format with coordinate receipts (`harness✓@… engineering✓@…` or honest `✗`); it is the only skip token for later rounds.
- **State head**: rewritten twice (grounding done · control returns); every user question is first a pending-decisions row.
- **Spec loading**: follow the milestone's spec-control; no full read without its condition.
- **Goal anchor (v33)**: scope = this slice's unticked plan rows + their goal; design contradiction → mark the row ⚠, return to the discussion lane.
- **Return**: hand back with engineering's exit report incl. `engineering-testify-handoff`; copy the block beside `🏗 奠基记录`; engineering green is the first gate only.

Cheap-question rule still applies at the door (work-kinds.md §2b: short pipeline, markers still land).

## Engineering → testify handoff (mandatory on green return)

Testify runs in two legs (engineering self-verify T0/T1, then milestone Gate 2 T2/T3); this block is their shared contract. Why → detail § Engineering → testify handoff.

### Producer — engineering exit report

Every green return carries one fenced `json engineering-testify-handoff` block before control returns; missing or placeholder fields = `engineering✗` for the testify leg. **Before writing the block, read detail § Producer** for the field table (`slice_id` · `change_tier` · `smoke_skipped` · `smoke_skip_reason` · `changed_symbols` · `self_verify.{tier,cells,testify_card}` · `routed_suites` · `already_verified` · `uncovered` · `commit` · `green_gate_command`), the example and the `tweak` deltas.

### Consumer — milestone Gate 2 / testify second leg

Before a new Test plan card: read the latest handoff for this `slice_id` → seed the card (`Changed symbols` · `Already verified` (not re-run) · `Routed suites` · `Independent cells` from `uncovered`) → `smoke_skipped=true` means no invented T2/T3 plan (record `receipt.smoke=n/a` + reason) → tier still per testify §1 → `gate2-record.receipt.testify` cites the Gate 2 card. Numbered steps → detail § Consumer.

### Harness relay

Harness as caller copies the handoff block next to the slice's `🏗 奠基记录` in the same round; Gate 2 reads it from the spec, never from chat memory.
