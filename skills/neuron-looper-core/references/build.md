# Construction lane — slice, baseline, core loop, construction report (condensed)

> Core reference. **Read when**: the lane switch rules construction (Gate 0' → Stage-3 exit report). This is the entry form: the step chain below is binding as written. Procedures, templates and reasons are in `references/build-detail.md` — on reaching a step whose template or procedure you need, read only that heading's section there (grep the heading first). Project parameters come from the instance (`<prefix>-looper-milestone/references/project.md` and siblings).

```
Gate 0'  Veto already ruled and gear declared? The spec carries this slice's own Gate-0
         conclusion (the previous slice's does not count) AND its gear (parameter tuning / pure refactor / paradigm rewrite / wrap-up) → pass;
         missing conclusion → discussion lane (never invent a veto); missing gear → one question panel; no `plan-confirm` → core ⑦ first;
         current genome seed consulted (refresh per neuron-looper-harness/references/read-budget.md §3); the genome-alignment preflight run and its `Genome alignment:` verdict recorded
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
Stage 3  Apply harness work-kinds.md §2b.1. Default: ★EXPLICIT INVOKE★ neuron-looper-harness →
         scoped grounding → ruling → Gate 2 alignment → ★EXPLICIT INVOKE★ neuron-looper-engineering →
         record grounding and return. On authorized direct entry, invoke engineering with the same
         cards and record the harness n/a reason. Both routes: test →
         implement → independent review per `neuron-looper-engineering` (backend elegance + performance; frontend mobile
         adaptation when UI changes); open the change ledger at the first edit
         (discipline 6)
REPORT   STAGE-3 EXIT — construction report in prose (discipline 6, v18): invocation
         receipt · full change ledger · problems hit → root cause → resolution ·
         workarounds / scars · Gate 1 evidence. Mandatory even when no long run follows
```

Core back-end algorithms, framework base and uncertainty always require full harness and mandatory fresh-session independent review. Prior grounding never waives either. Otherwise default to harness. Direct engineering requires an eligible tweak or the user's explicit request for engineering (work-kinds.md §2b.1).

Eligible tweaks retain Gate 0', term checks, Stage 1–2, sign-off, targeted unit tests, lightweight independent non-doc review unless explicitly skipped by the user, the exit checklist and report. Only non-integrated docs, config or eligible tweaks may record `testify n/a` with a reason and omit milestone multi-node smoke and Gate 3. An existing Gate 3 must pass. Keep the green receipt, actual test results and frontend screenshot with URL verification. Standard and core changes run the full relevant unit suite.

Sections in `references/build-detail.md`:
- 🏗 奠基记录 (harness)
- Construction gears — parameter tuning / pure refactor / paradigm rewrite / wrap-up
- Slice sizing — the throttle (v19)
- Repo sync discipline — pull before, full push after
- Upstream wiring — harness by default, GitLab on request
- Goal-anchored construction (v33)
