# Gate 2 procedures and handoff schema

Apply `gate2-handoff.md` for entry, eligibility, approvals and relay.

## Gate 2 — Spec alignment (user confirms before engineering)
- Sign-off summary: goal, change, before/after diagram, benefits, costs, exclusions, proof, undo, user's part. Frontend handles include anchors, probe fields and fake-source modes. Offer deferred todo rows at milestone handoff.
- Use smoke scope as green gate except on tweaks. Backend/frontend facets guide Stage 2 routing. No implementation needed → no engineering invocation.
- Crew substitution requires both an explicit task brief and a dated standing decision. Post the summary as a report. Apply all scope, budget, substrate and design exceptions in the entry.
- Missed call: preserve existing edits and send both spec and diff. Relay receipt, ledger, problems, causes, resolutions, scars and evidence intact.

## Thin path — code fast lane (work-kinds.md §2b)

For direct engineering per §2b.1:

1. Check `goal-card` then `gate1` (court none, genome_seed, clear ask) against `gate-contracts.md` § Self-check.
2. Post the discussion-protocol §6 card. If §2b.3 merge applies (user already said 开干 / approve for this scope), the card is a **report**, not a new panel — quote that authorization in the `gate2` marker.
3. Verify `gate2` with authorization, matching slice and change_tier against the same checklist.
4. Compress the ≤1000-char engineering spec; first lines must carry `change_tier: <tier>` and `route: direct-engineering`.
5. Next tool call: `Skill(neuron-looper-engineering)` — unchanged rule of the next tool call.

Human confirmation is not waived: Gate 1 and the authorizing words (or an unmerged Gate 2 panel) remain the confirmation. Only a **duplicate** Gate 2 question is merged.

## Called from a milestone loop (contract)

| | |
|---|---|
| **Input** | Working spec path + the slice (its current workable item, including its declared gear: parameter tuning / pure refactor / paradigm rewrite / wrap-up) + the milestone's Stage-1 spec (hypothesis / falsification / baseline) + the cost-of-inaction ledger row if the issue has one. The milestone has already run its spec calibration and corpus-freshness audit; do not redo them, consume the active-mechanism table as Stage-1 evidence |
| **Gate 2 alignment** | Align the milestone's Stage-1 spec, never rewrite it into a separate file; the ≤1000-char spec handed to `neuron-looper-engineering` is that spec, with the Verdict's smoke facet folded in |
| **Grounding record** | After engineering returns green, append a grounding record to the working spec **in the exact format the calling milestone defines** (the milestone skill carries the template): one dated line naming the slice, the panorama path, the convene ruling (no court / which court), that Gate 2 aligned the spec, the engineering-green commit, and the invocation receipts (`harness✓@<coordinate> engineering✓@<coordinate>`, or the honest `✗`; bare `✓` fails the close self-check, and, when GitLab is configured, a cited pipeline / MR is looked up at close (optional; skipped without GitLab) — see `references/error-classes.md`). This line supports scoped grounding reuse only |
| **State head** | The working spec's state head (status · current slice · where in the chain · next step · pending decisions · latest evidence) is **rewritten by this skill twice**: when grounding completes (Stage 1 / Gate 1 ruling) and when control returns to the milestone. Every question this skill puts to the user is first a row in the spec's pending-decisions queue. Both blocks are defined by the milestone skeleton; this skill only writes them. |
| **Spec loading** | Follow the calling milestone's spec-control: read the state and current slice first, then targeted history as needed; a full read is required only under its explicit conditions. Single-file storage does not imply a full read on every entry. |
| **Goal anchor (v33)** | When the spec head carries `▶ 目标与进度` / `▶ 开发计划`: grounding scope = this slice's unticked plan rows + the short / mid goal they belong to; the `🏗 奠基记录` names the rows it covers; every court rules against that goal text; a design-level contradiction is not settled inside the court — mark the row ⚠ with the reason and return control to the milestone discussion lane, which reopens the affected goal checklist items |
| **Return** | Control goes back to the milestone **together with engineering's exit report** (receipt / ledger / problems → resolution / scars / green-gate evidence / **`engineering-testify-handoff`**) — the milestone posts it as its construction report before its own smoke gate; that report's status flow opens with the 3-level workspace git sweep (`references/git-report.md`). Copy the handoff block beside the `🏗 奠基记录` (see § Engineering → testify handoff). Engineering green is its **first gate only**; its smoke gate, domain verdict, SHIP and corpus sync are not this skill's business. If the Verdict produced no implementation work, return the Verdict + panorama and say so — the milestone decides whether the slice is closed |

Apply §2b.2 for panorama reuse and §2b.3 for duplicate panels. Keep all markers.

## Engineering → testify handoff (mandatory on green return)

### Producer — engineering exit report

When engineering returns green to harness or a milestone (and when standalone engineering claims smoke-ready), the exit report **must** include one fenced block `json engineering-testify-handoff` **before** control returns. Missing or placeholder fields → treat as `engineering✗` for the testify leg; Gate 2 must not invent the ledger.

| Field | Type | Rule |
|---|---|---|
| `slice_id` | string | Same id as the latest `gate2` when present; else the slice label |
| `change_tier` | enum | `tweak` / `slice` / `paradigm` (unknown → `slice`) |
| `smoke_skipped` | bool | `true` only for the reasoned docs/config/eligible tweak shortcut that omits milestone smoke |
| `smoke_skip_reason` | string | Required when `smoke_skipped=true` (e.g. `change_tier=tweak`); omit or `""` otherwise |
| `changed_symbols` | object[] | Non-empty unless the slice touched no code; each `{file, symbol}` from the change ledger |
| `self_verify.tier` | enum | `T0` / `T1` — the deepest self-verify tier actually run |
| `self_verify.cells` | object[] | Each `{id, verdict, coordinate}` — verdict per `neuron-looper-testify` §1c; coordinate is evidence path / command+exit / screenshot |
| `self_verify.testify_card` | string | Path or spec heading of the Stage-3 Test plan card, or n/a with reason for an authorized shortcut |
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
3. When `smoke_skipped=true`, validate scope again. Record the authorized shortcut and reason in the green receipt. Only T0 may use smoke n/a with a reason. T1–T3 require actual smoke coordinates. Omit only multi-node smoke on a qualifying T1 tweak and keep the local smoke receipt. Scope growth requires reclassification.
4. Tier pick still follows `neuron-looper-testify` §1; the handoff supplies facts, not a forced T3.
5. Outside the shortcut, record the actual Gate 2 testify invocation coordinate and plan_card separately from the developer-leg receipt.
