# Gate 2 spec alignment and the milestone contract — full text

> neuron-looper-harness reference, full text of `references/gate2-handoff.md` (lean form). **Read when**: the lean file points here — read only the named heading (`grep -n "^#"` first); do not re-read the milestone skill or initialize (`references/read-budget.md`)
> Every rule here also has a one-line form in `references/gate2-handoff.md`; this file holds the procedure, contracts, field table, example and reasons.

## Gate 2 — Spec alignment (user confirms before engineering)

Runs on both branches — after a Verdict with implementation work, or directly after Gate 1 on the no-court path. The chairman drafts the spec points and asks for sign-off. **Before the sign-off panel, post the sign-off card** (`references/discussion-protocol.md` §6: goal · change · before/after diagram · benefits · costs · out of scope · proof · undo · user's part) as chat text — the user approves from the card, never from the spec file:

- Goal and the observable done-condition (what makes it "green") — taken from the goal card (`references/work-kinds.md` §1), refined by the Verdict's smoke-test facet; never invented fresh here.
- **Kind and route**: code → engineering below; any other kind → the do + verify row of work-kinds.md §2, run in the main thread after this same sign-off.
- Slice order and priorities.
- Constraints / non-goals / anything still ambiguous.
- **Frontend slices**: the smoke handles the slice adds (anchors, probe fields, fake-source modes), so the tester's plan can locate and assert through them — contract in `neuron-looper-testify/references/ui-smoke-handles.md`.
- **Slice size.** The spec covers ≤ 3 items of the working spec, one architecture module, and is proven by one smoke recipe (stride budget: ≤ 5 files, ≤ ~300 net lines, ≤ 1 new mechanism — the milestone's defaults). If the aligned scope is bigger, Gate 2 splits it into ordered slices **here** and hands engineering the first one; the remainder goes into the working spec's item table as `todo`, for the user to pick at the milestone's handoff panel.

**Code slices**: only after the user signs off (or §2b.3 merge quotes a same-scope 开干) does the chairman compress everything into a ≤1000-char spec — written per `references/wording.md` §2 and scanned per §3, carrying `change_tier` from work-kinds.md §2b.4 — and ★EXPLICIT INVOKE★ `neuron-looper-engineering` through the Skill tool — the smoke-test scope becomes the spec's green gate unless tier is `tweak`; the backend/frontend facets become its Stage-2 skill-routing hints. On the §2b direct path, skip the harness two-hop and use the Thin path section below. If the court produced no implementation work (pure comprehension or a verification that upheld the status quo), deliver the Verdict + panorama and stop — no engineering invocation.

**Crew self-driving mode**: when the slice runs under a milestone crew authorization card (the task brief says so and the card is a dated line in the spec's standing decisions), the card is the sign-off — post the card-style summary as a report and proceed. Stop for sign-off only when the slice leaves the card's scope or budget, changes the framework substrate, or makes a design choice the card does not cover.

**Rule of the next tool call.** Sign-off is where the engineering call goes missing: "you may proceed" reads as "start editing", and a model holding the whole context folds engineering into itself. So: after the user signs off, **the very next tool call is `Skill(neuron-looper-engineering)`** — no Edit / Write / Bash on the code before it. If code was already edited before the call (discovered late), do not discard it: invoke engineering now with the spec plus the existing diff as its starting state, and record "invoked after N edits" in the receipt below. Engineering's exit report (invocation receipt · change ledger · problems → root cause → resolution · scars · green-gate evidence) is returned to the caller verbatim — never compressed into a one-line "engineering green".


## Thin path — code fast lane (work-kinds.md §2b)

When §2b.1 applies (clear edit → direct engineering):

1. Ensure `goal-card` + `gate1` (`court: none`, quote the clear ask) exist; lint with `--require goal-card,gate1`.
2. Post the discussion-protocol §6 card. If §2b.3 merge applies (user already said 开干 / approve for this scope), the card is a **report**, not a new panel — quote that authorization in the `gate2` marker.
3. Write `gate2` / `gate2-card` including `change_tier` (`tweak` | `slice` | `paradigm`). Lint `--require gate2`.
4. Compress the ≤1000-char engineering spec; first lines must carry `change_tier: <tier>` and `route: direct-engineering`.
5. Next tool call: `Skill(neuron-looper-engineering)` — unchanged rule of the next tool call.

Human confirmation is not waived: Gate 1 and the authorizing words (or an unmerged Gate 2 panel) remain the confirmation. Only a **duplicate** Gate 2 question is merged.

## Called from a milestone loop (contract)

A `<prefix>-looper-milestone` enters the construction lane and finds no grounding record for
its slice → it ★EXPLICIT INVOKE★s this skill. The pipeline is unchanged; four things are fixed
by the contract:

| | |
|---|---|
| **Input** | Working spec path + the slice (its current workable item, including its declared gear: parameter tuning / pure refactor / paradigm rewrite) + the milestone's Stage-1 spec (hypothesis / falsification / baseline) + the cost-of-inaction ledger row if the issue has one. The milestone has already run its spec calibration and corpus-freshness audit; do not redo them, consume the active-mechanism table as Stage-1 evidence |
| **Gate 2 alignment** | Align the milestone's Stage-1 spec, never rewrite it into a separate file; the ≤1000-char spec handed to `neuron-looper-engineering` is that spec, with the Verdict's smoke facet folded in |
| **Grounding record** | After engineering returns green, append a grounding record to the working spec **in the exact format the calling milestone defines** (the milestone skill carries the template): one dated line naming the slice, the panorama path, the convene ruling (no court / which court), that Gate 2 aligned the spec, the engineering-green commit, and the invocation receipts (`harness✓@<coordinate> engineering✓@<coordinate>`, or the honest `✗`; bare `✓` fails the close self-check, and, when GitLab is configured, a cited pipeline / MR is looked up at close (optional; skipped without GitLab) — see `references/error-classes.md`). This line is the milestone's only skip token for later rounds of the same slice — omit it and the next round re-runs the whole pipeline |
| **State head** | The working spec's state head (status · current slice · where in the chain · next step · pending decisions · latest evidence) is **rewritten by this skill twice**: when grounding completes (Stage 1 / Gate 1 ruling) and when control returns to the milestone. Every question this skill puts to the user is first a row in the spec's pending-decisions queue. Both blocks are defined by the milestone skeleton; this skill only writes them. |
| **Spec loading** | Follow the calling milestone's spec-control: read the state and current slice first, then targeted history as needed; a full read is required only under its explicit conditions. Single-file storage does not imply a full read on every entry. |
| **Goal anchor (v33)** | When the spec head carries `▶ 目标与进度` / `▶ 开发计划`: grounding scope = this slice's unticked plan rows + the short / mid goal they belong to; the `🏗 奠基记录` names the rows it covers; every court rules against that goal text; a design-level contradiction is not settled inside the court — mark the row ⚠ with the reason and return control to the milestone discussion lane, which reopens the affected goal checklist items |
| **Return** | Control goes back to the milestone **together with engineering's exit report** (receipt / ledger / problems → resolution / scars / green-gate evidence / **`engineering-testify-handoff`**) — the milestone posts it as its construction report before its own smoke gate; that report's status flow opens with the 3-level workspace git sweep (`references/git-report.md`). Copy the handoff block beside the `🏗 奠基记录` (see § Engineering → testify handoff). Engineering green is its **first gate only**; its smoke gate, domain verdict, SHIP and corpus sync are not this skill's business. If the Verdict produced no implementation work, return the Verdict + panorama and say so — the milestone decides whether the slice is closed |

Cheap-question rule still applies at the door. One evident edit on a drift-free path with
a clear user ask uses work-kinds.md §2b (direct engineering + optional panorama skip +
merged Gate 2 panel) — the pipeline is short, not skipped; markers still land.

## Engineering → testify handoff (mandatory on green return)

> **Why.** Testify runs in two legs: (1) engineering Stage 3 entry writes a T0/T1 plan card and self-verifies; (2) after engineering returns green, the milestone's Gate 2 invokes testify again for T2/T3 real-chain smoke. Without an explicit handoff, Gate 2 re-infers symbols, coverage and skip intent from prose. This section is the contract both legs share.

### Producer — engineering exit report

When engineering returns green to harness or a milestone (and when standalone engineering claims smoke-ready), the exit report **must** include one fenced block `json engineering-testify-handoff` **before** control returns. Missing or placeholder fields → treat as `engineering✗` for the testify leg; Gate 2 must not invent the ledger.

| Field | Type | Rule |
|---|---|---|
| `slice_id` | string | Same id as the latest `gate2` / `gate2-card` when present; else the slice label |
| `change_tier` | enum | `tweak` / `slice` / `paradigm` (unknown → `slice`) |
| `smoke_skipped` | bool | `true` only when `change_tier=tweak` and the testify→domain-smoke ring was not run before return |
| `smoke_skip_reason` | string | Required when `smoke_skipped=true` (e.g. `change_tier=tweak`); omit or `""` otherwise |
| `changed_symbols` | object[] | Non-empty unless the slice touched no code; each `{file, symbol}` from the change ledger |
| `self_verify.tier` | enum | `T0` / `T1` — the deepest self-verify tier actually run |
| `self_verify.cells` | object[] | Each `{id, verdict, coordinate}` — verdict per `neuron-looper-testify` §1c; coordinate is evidence path / command+exit / screenshot |
| `self_verify.testify_card` | string | Path or spec heading of the Stage-3 Test plan card |
| `routed_suites` | string[] | Suites whose registered symbols intersect `changed_symbols` (may be empty on pure T0 with no suite registry) |
| `already_verified` | object[] | Cells Gate 2 must **not** re-run: `{cell, evidence}` — usually mirrors `self_verify.cells` |
| `uncovered` | object[] | What self-verify could not see: `{area, reason, route}` — feeds Gate 2 Independent cells / `NOT RUN` routes (`route` e.g. `gate2-T2` / `manual` / `testability-gap`) |
| `commit` | string | Engineering-green commit SHA (or `uncommitted:<note>` only if push failed and was reported) |
| `green_gate_command` | string | Exact unit/self-run command used as the return-green gate |

Example:

```json engineering-testify-handoff
{
  "slice_id": "S3-auth-refresh",
  "change_tier": "slice",
  "smoke_skipped": false,
  "smoke_skip_reason": "",
  "changed_symbols": [{"file": "pkg/auth/refresh.go", "symbol": "Refresh"}],
  "self_verify": {
    "tier": "T1",
    "cells": [{"id": "Refresh happy path", "verdict": "PASS · measured", "coordinate": "runs/2026-10-30-S3/unit.log:42"}],
    "testify_card": "runs/2026-10-30-S3/testify-card.md"
  },
  "routed_suites": ["<smoke-skill>/auth"],
  "already_verified": [{"cell": "Refresh happy path", "evidence": "runs/2026-10-30-S3/unit.log:42"}],
  "uncovered": [{"area": "multi-node token revoke", "reason": "needs real peer", "route": "gate2-T2"}],
  "commit": "abc1234",
  "green_gate_command": "go test ./pkg/auth/ -run Refresh -count=1"
}
```

`tweak` example deltas: `"change_tier":"tweak"`, `"smoke_skipped":true`, `"smoke_skip_reason":"change_tier=tweak"`, `self_verify.tier` still `T0` or `T1` for the unit/self-run that justified green, `uncovered` may list `real-chain smoke skipped by tweak`.

### Consumer — milestone Gate 2 / testify second leg

After engineering green and the construction report are posted, **before** writing a new Test plan card:

1. Read the latest `engineering-testify-handoff` for this `slice_id` from the exit report (or the working-spec appendix harness copied).
2. Seed the Gate 2 testify card from it — do **not** re-derive from the diff alone:
   - `Changed symbols` ← `changed_symbols`
   - `Already verified` ← `already_verified` (tester must not repeat these)
   - `Routed suites` ← start from `routed_suites`, re-intersect only if the registry changed since `commit`
   - `Independent cells` ← start from `uncovered` where `route` is `gate2-T2` / `gate2-T3` / tester-owned
3. If `smoke_skipped=true`: do **not** invent a full T2/T3 plan from silence. Either close without a smoke ring (record `receipt.smoke=n/a` + the skip reason on `gate2-record` when the milestone still writes a record), or escalate tier only when scope grew past tweak after return.
4. Tier pick still follows `neuron-looper-testify` §1; the handoff supplies facts, not a forced T3.
5. `gate2-record.receipt.testify` coordinate should cite the Gate 2 card; the handoff's `self_verify.testify_card` stays the developer-leg receipt inside engineering's invocation receipt.

### Harness relay

When this skill is the caller: copy the `engineering-testify-handoff` block into the working spec next to the `🏗 奠基记录` line for the slice (same round as the grounding record). The milestone Gate 2 reads it from the spec — never from chat memory.
