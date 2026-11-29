# Legacy v27–v70 fat-instance layout (frozen)

> Moved verbatim from the initialize entry at v71. Read only to understand an un-migrated instance; never generate this layout.

## 1. The skeleton — a router plus stage references (v27)

The skeleton is **files, not one page**: `references/skeleton/` holds the templates. A generated milestone is a short router that every invocation reads, plus stage references read only on entering their stage. Why: the construction lane loads milestone → harness → engineering in one round; a milestone carrying every procedure inline costs the model tens of thousands of tokens before it does anything, and most of it belongs to stages the round never reaches.

```
<prefix>-looper-milestone/
├── SKILL.md              ← references/skeleton/router.md   (≤30 KB: disciplines in one-line form ·
│                           read-on-entry table · lane switch · stage chain · stop-and-ask · error rules)
├── CHANGELOG.md          ← skeleton version history; never read at runtime
└── references/
    ├── spec-control.md   ← Stage 0 · 0b calibration · Gate -1 · state head / queue · doc placement
    ├── discussion.md     ← lane switch detail · PM opener · Gate 0 · 💸 ledger
    ├── build.md          ← Gate 0' · slice sizing · gears · baseline / pull · Stage 3 wiring
    ├── gates.md          ← Gate 1 · smoke layering + symbol-routed regression · verdict discipline
    ├── ship.md           ← SHIP · full push / out-of-domain branches · cadence · Stage 6–8 · Stage 9 report
    ├── ticket.md         ← Stage 8b close-out (ticket rounds only)
    ├── crew.md           ← multi-agent blueprint (only when the user asks)
    ├── disciplines.md    ← disciplines 0–7 full text with reasons
    ├── project.md        ← references/skeleton/project.md: per-person `json looper-project` config (`auto_push` default false)
    ├── case-law.md       ← project flesh (confidential, append-only)
    └── repo-map.md       ← runtime coordinates (confidential; only when needed)
```

**Sibling instances generated in the same pass** (separate skills, never inside the milestone
directory): `<prefix>-brainstorm` (discussion lane, veto court) and `<prefix>-testcase`
(re-runnable cases for this project). The milestone needs both — brainstorm by name in the
entry mode switch, testcase at Gate 2 / Stage 6 — so a generation is complete only when all
three exist. Template: `references/skeleton/testcase.md`, with the testcase slots below.
**Router rules** (the reason the split does not lose effect):
- Every hard rule keeps a **one-line form in the router**, so it fires even before its reference is read; the reference holds procedure, templates and reasons, never a rule absent from the router.
- **Rule of the next read**: entering a row of the read-on-entry table, the next tool call is a `Read` of that file unless it was read in this session after the last compaction — the reading analogue of discipline 4's rule of the next tool call.
- Each reference is pointed at by at least one table row; each table row names an existing file.
- The case-law split rationale (shareable `SKILL.md` vs confidential references) is generator knowledge: `references/case-law-split.md`.
- The status flow (`neuron-looper-harness/references/status-report.md`) opens every design / build / test exit report.

