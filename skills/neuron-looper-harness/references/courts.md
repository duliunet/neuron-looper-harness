# Courts, court close and the Verdict contract

> neuron-looper-harness reference. **Read when**: Gate 1 ruled to convene a court
> `SKILL.md` keeps the one-line form of every rule here; this file holds the procedure, contracts and reasons.

## Stage 2 — The courts (only when Gate 1 ruled to convene)

All three share one skeleton (independent answers → cross-review → chairman synthesis); only the bench differs.

### Comprehension Court

1. **Evidence collection reuses Stage 1's output** — the panorama, code-skeleton grep results, and architecture note are already on disk; do not re-run the lanes, hand them to the bench.
2. 3 readers **in parallel, identical prompt, unaware of each other**, each independently explains the mechanism. Every mechanism claim must cite a `file:line` actually read this session; unread inferences carry `[UNVERIFIED]`. Return contract (put it in the spawn prompt — an unshaped reply becomes a wall of text that breaks verbatim relay): `MECHANISM MAP` (≤15 lines, every node cites file:line), `UNVERIFIED` (list), `CONFIDENCE` (0–100).
3. **One cross-review round**: each reader receives the other two readings (relayed verbatim, never summarized) **via `subagent` with the original agent's returned `sessionID` — never re-spawn**; a fresh agent has read nothing and can only argue from air. Reply contract, ≤20 lines: `ATTACK` (one load-bearing claim of an opponent + your own verification), `VERDICT` (`UPHOLD` / `REVISE: <new reading>` / `CONCEDE`).
4. Chairman synthesizes: disputes settled by evidence, Verdict produced; the settled reading is folded back into the Stage-1 panorama file (`docs/architecture/<module>-recall.md`) so recall and ruling stay one artifact.

### Verification Court

Convene directly under the `neuron-looper-crew/references/debate.md` protocol (Step 0 Pre-Debate Motion Grill when fuzzy / Motion / verbatim relay / `[REFEREE INTERVENTION]` + value-fork grill-down / max 7 rounds / interventions log) — this skill does not restate it. Two additions only: the Motion and shared evidence base are built from Stage 1 + Gate 1 (raw facts only, `[UNVERIFIED]` labels preserved), and after settlement the chairman packs the conclusion into the Verdict format below.

### Design Court

1. 2 proposers work **independently, unaware of each other** (optionally assigned different stances, e.g. conservative vs aggressive). Each receives the Stage-1 panorama as shared ground. Return contract: `DESIGN` (fixed sections: goal / touch surface / data flow / what it reuses, ≤40 lines), `RISKS` (≤5 lines).
2. The YAGNI reviewer receives both proposals and does exactly one job: argue "can we not build this / build half / reuse an existing mechanism" — any "reuse X" claim must cite the real mechanism at `file:line`, not a hunch. **When the working spec carries a cost-of-inaction ledger row for this issue, every "can we not build this" argument must be answered against that row** (risk of changing, with live evidence, vs the recorded cost of not changing); an argument that cites only historical vetoes does not count as a vote. For a paradigm-rewrite gear, component-level historical vetoes are leads, never rulings against the whole arm.
3. One cross-review round (**continue the original agents with `subagent(sessionID)` — never re-spawn**; same `ATTACK` / `VERDICT` contract as the Comprehension court) → chairman synthesizes (may graft strengths from the losing proposal) → Verdict.

## Court close — plain-language summary (every court, before Gate 2)

The Verdict table is the record, not the ask. Never end a court by handing the user the table and nothing else — a user who reads it and replies "so what happens next?" is a skill failure, not a user failure. Immediately after the Verdict, post a **≤10-line plain-language close** in the user's own domain words: what was concluded, what changes (or doesn't), and the single question Gate 2 needs answered. No `file:line`, no function names, no jargon the user didn't use first — the Verdict already carries those. This is move 10 applied to a court.

## Verdict Contract (fixed format)

```markdown
## Verdict
**Conclusion**: <one sentence, first>
**Diagram**: <one, node labels in the user's language>

| Facet | Ruling | Files | Dispute |
|---|---|---|---|
| Overall architecture | | | |
| Data structures | | | |
| Data flow | | | |
| Backend | | | |
| Frontend | | | |
| Smoke-test scope | green gate: what command, what output | | |

**Disputes**: <where reviewers disagreed + each side's evidence — the part the user should watch most>
**Evidence list**: <each item cites file:line, independently checkable>
```

Facets the issue never touched are marked "N/A" — never invented. Disputes **must stand as their own section**; synthesis may not smooth them away.
