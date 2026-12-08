# Gates 1–3 — compile, smoke, domain verdict (condensed)

> Core reference. **Read when**: Stage 3 returns (Gate 1 → Gate 2 → Gate 3 → status flow). This is the entry form: the step chain below is binding as written. Procedures, templates and reasons are in `references/gates-detail.md` — on reaching a step whose template or procedure you need, read only that heading's section there (grep the heading first). Project parameters come from the instance (`<prefix>-looper-milestone/references/project.md` and siblings).

```
Gate 1   Compile green + full unit tests (= the green harness/engineering returned; Gate 1 only)
Gate 2   ★EXPLICIT INVOKE★ neuron-looper-testify (tier + plan card), then real-chain smoke (★EXPLICIT INVOKE★ <domain smoke skill> — the smoke BASE; it
         derives the touched module(s) from the change ledger and ★EXPLICIT INVOKE★s
         <prefix>-frame-test-<module> where one exists, else reads its own
         references/<module>.md; see "Smoke skill layering")
Gate 3   DOMAIN VERDICT by gear (the reason this skill exists): parameter tuning =
         single-variable A/B; pure refactor = bit-identical replay on <domain
         equivalence metrics> + complexity not up; paradigm rewrite = whole-paradigm
         arm A/B, component vetoes are leads; wrap-up = no ignition, post-merge
         build + full unit tests + merge-base proof. Before igniting any long run, report
         the full change ledger (discipline 6)
```

Hard rules (one-line form):
- Gate 2 closes only with this round's testify receipt (a real `Skill(neuron-looper-testify)` call coordinate + plan card + evidence tier; `neuron-looper-harness/scripts/receipt-check.py <spec> --phase` OK; real-device screenshot only for an exercisable front-end/back-end integrated surface, else diagram + test results) + smoke receipt and a `json gate2-record` block (template: detail § Gate 2). Compile, unit tests or main-thread self-runs never close Gate 2.
- Gate 1 re-reads the genome seed (`<prefix>.genome.md`, fallback `terms.md`) before judging. Green includes every in-scope code-used term row's passing check test, and the term-pointer gate items that `references/term-pointers.md` §7 assigns to engineering review · Gate 1, on the diff; a FAIL is a red Gate 1.
- Gate 3 writes a `json gate3` card (`verdict` · `gear` · `coordinate`); `阶段: ship` needs `pass`. Gate 3 follows the declared gear; component vetoes are leads, every number carries its coordinates (detail § Verdict discipline).
- Order (pre-v71 v66 slice-exit rule): Gate 2 smoke + build/deploy green → `gate2-record` → slice-exit checklist (`neuron-looper-harness/references/status-report.md` §3) copied verbatim → Gate 3 verdict by gear → next slice. Every report opens with the status flow.

Sections in `references/gates-detail.md`:
- Gate 1 — compile + full unit tests
- Gate 2 — real-chain smoke
- Gate 3 — domain verdict
- Smoke skill layering — base + per-module, threshold-promoted (v14)
- Verdict discipline (Gate 3 hard rules)
