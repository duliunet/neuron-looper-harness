# Discussion lane (condensed)

> Core reference. **Read when**: the lane switch rules discussion. This is the entry form: the step chain below is binding as written. Procedures, templates and reasons are in `references/discussion-detail.md` — on reaching a step whose template or procedure you need, read only that heading's section there (grep the heading first). Project parameters come from the instance (`<prefix>-looper-milestone/references/project.md` and siblings).

```
PM       Fuzzy idea (no job sentence / "can't put it into words" / solution without a
         problem) or user-visible design choice (even with clear need), and no 🎯 card for it in the spec → ★EXPLICIT INVOKE★ neuron-looper-pm
         → 🎯 需求确认单 (pm) card in the spec. Clear idea or card present → skip, one line (v22)
Gate 0   Veto trial: ★EXPLICIT INVOKE★ <prefix>-brainstorm only (it Reads the method;
         absent → ★EXPLICIT INVOKE★ skill-creator to generate it first). Six questions
         (① real defect or natural property? ② right signal? ③ closes with native units? ④ skips
         work or duplicates a criterion? ⑤ has the user seen and accepted the core
         quantity? ⑥ what does not changing cost, where is it recorded?
         → veto / keep / need-premise. When intent or tradeoffs are fuzzy (or on the
         architecture path), run brainstorm §2c Grill-Me interview (one branch at a time →
         共享认知回执) before locking Stage 1. A veto ballot must cite live evidence and
         beat the 💸 ledger row; history-only ballots are invalid → need-premise
Stage 1  SPEC written into the working spec: hypothesis + falsification criteria (incl. an
         explicit counter-example — no counter-example means unfalsifiable, go back) +
         【current workable item】 (with its gear) + 💸 cost-of-inaction ledger rows; a veto
         becomes a veto record WITH coordinates. Status stays 讨论中
Stage 1b DIAGNOSE (spec rests on a causal claim): offline evidence before any build —
         falsification criteria written first; baseline arm reproduces the recorded result
         bit-identically; verdict written back into the spec (detail § Diagnose before build)
HANDOFF  Question panel (discipline 7): start building / keep discussing / shelve — "start building" appears ONLY when the
         build gate holds (v32): this slice's own Gate 0 result + `goal-card` + `gate1` in the spec
         (a previous slice's Gate 0 or a bare "go with A" does not count) · three goal tiers set and user-confirmed · short-term progress ≥ 90% · its three hard
         items (solution chosen / landing site / pending cleared) ticked · `spec-review:` at a terminal value or `n/a`
         (`neuron-looper-harness/references/spec-review.md` §1, §6) · `diagnose:` line present · when it applies:
         live-mechanism change sheet (`references/disciplines.md`); otherwise the panel is keep discussing
         (next question: item N) / shelve, and the state head's next-step row must not say build.
         "start building" → core ⑦ diagram gate first
         Between rounds: ask about the lowest-numbered unticked short-term item, tick, refresh ▶ 目标与进度.
         A discussion round that orders several rounds enables `Multi-round campaign: on` and writes `R0` into the optional
         round ledger; later departures append a `replan` event row (does not count as a round) with reason and postponed
         destinations. Only after formal `close` succeeds and the spec is exhausted, invite a next-goal brainstorm without
         writing `⏳` into the closed spec (`neuron-looper-harness/references/round-convergence.md`).
         Any 💸 row past the forced re-review threshold (≥2 vetoes or ≥30 days) is an
         option on this panel. "Start building" flips the spec to 施工中 → construction
```

Sections in `references/discussion-detail.md`:
- Entry mode switch — discussion lane vs construction lane
- Diagnose before build
- Cost-of-inaction ledger
- 💸 不动的代价台账
