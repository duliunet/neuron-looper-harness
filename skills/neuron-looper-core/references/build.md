# Construction lane — slice, baseline, core loop, construction report (condensed)

> Core reference. **Read when**: the lane switch rules construction (Gate 0' → Stage-3 exit report). This is the entry form: the step chain below is binding as written. Procedures, templates and reasons are in `references/build-detail.md` — on reaching a step whose template or procedure you need, read only that heading's section there (grep the heading first). Project parameters come from the instance (`<prefix>-looper-milestone/references/project.md` and siblings).

```
Gate 0'  Veto already ruled and gear declared? The spec carries this slice's own Gate-0
         conclusion (the previous slice's does not count) AND its gear (parameter tuning / pure refactor / paradigm rewrite / wrap-up) → pass;
         missing conclusion → discussion lane (never invent a veto); missing gear → one question panel; no `plan-confirm` → core ⑦ first;
         genome seed re-read; the genome-alignment preflight run and its `Genome alignment:` verdict recorded
         (DRIFT / MISSING-TERMS / UNPARSABLE → align first or return to discussion); the term-pointer gate items that
         `references/term-pointers.md` §7 assigns to Gate 0' verified, `term-gate: PASS` recorded — FAIL → discussion lane
Stage 1  SPEC ≤1000 chars extracted from the working spec (never rewritten elsewhere):
         a goal-driven SLICE spec (v19) — goal / covers 1–3 items / done-when / regression-set /
         out-of-scope / gear; stride budget estimated here (≤1 module · ≤5 files · ≤~300 lines ·
         ≤1 new mechanism · 1 smoke recipe), over budget → split into ordered slices
         before any code; the working spec's item table gets exactly one `building` row
Stage 2  Baseline BEFORE touching code: `git pull` FIRST (every touched repo, in its repo-map checkout —
         a baseline pinned on stale HEAD is a fabricated coordinate), then pin
         every coordinate (commit / scope / data version / config / window);
         sample-size sanity check
Stage 3  Core loop. `change_tier: tweak` (work-kinds.md §2b.1) → ★EXPLICIT INVOKE★
         neuron-looper-engineering directly (receipt `harness n/a (change_tier: tweak)
         engineering✓`; do not invent a 🏗 skip token). Otherwise, no grounding record
         for this slice → ★EXPLICIT INVOKE★ neuron-looper-harness (bg-memory grounding — delta
         grounding for later slices on an already-grounded module, doc-cadence §4 —
         → convene ruling → Gate 2 spec alignment → ★EXPLICIT INVOKE★
         neuron-looper-engineering → grounding record written to the spec → control
         returns here). Grounding record present → ★EXPLICIT INVOKE★
         neuron-looper-engineering directly. Either way: test →
         implement → independent review per `neuron-looper-engineering` (backend elegance + performance; frontend mobile
         adaptation when UI changes); open the change ledger at the first edit
         (discipline 6)
REPORT   STAGE-3 EXIT — construction report in prose (discipline 6, v18): invocation
         receipt · full change ledger · problems hit → root cause → resolution ·
         workarounds / scars · Gate 1 evidence. Mandatory even when no long run follows
```

Small-change entry: a slice that meets `neuron-looper-harness/references/work-kinds.md` §2b.1 (`change_tier: tweak`) enters Stage 3 on that thin path — ★EXPLICIT INVOKE★ `neuron-looper-engineering` directly. What is skipped: harness grounding, court ruling, and harness's Gate 2 spec-alignment panel (not the milestone's Gate 2 smoke). What still applies: Gate 0', the term gate, Stage 1–2, Gates 1–3, the slice-exit checklist and the construction report. Stamp `change_tier: tweak` on the Stage-1 slice spec. `change_tier` is unrelated to the construction gear "parameter tuning" below.

Sections in `references/build-detail.md`:
- 🏗 奠基记录 (harness)
- Construction gears — parameter tuning / pure refactor / paradigm rewrite / wrap-up
- Slice sizing — the throttle (v19)
- Repo sync discipline — pull before, full push after
- Upstream wiring — harness by default, GitLab on request
- Goal-anchored construction (v33)
