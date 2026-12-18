# Gates 1–3 — compile, smoke, domain verdict (condensed)

> Core reference. **Read when**: Stage 3 returns (Gate 1 → Gate 2 → Gate 3 → status flow). This is the entry form: the step chain below is binding as written. Procedures, templates and reasons are in `references/gates-detail.md` — on reaching a step whose template or procedure you need, read only that heading's section there (grep the heading first). Project parameters come from the instance (`<prefix>-looper-milestone/references/project.md` and siblings).

```
Gate 1   Compile green + targeted unit tests for eligible tweaks, full relevant unit suite otherwise
Gate 2   Outside the documented shortcut, ★EXPLICIT INVOKE★ neuron-looper-testify (tier + plan card), then real-chain smoke (★EXPLICIT INVOKE★ <domain smoke skill> — the smoke BASE; it
         derives the touched module(s) from the change ledger and ★EXPLICIT INVOKE★s
         <prefix>-frame-test-<module> where one exists, else reads its own
         references/<module>.md; see "Smoke skill layering")
Gate 3   Unless exempt, DOMAIN VERDICT by gear (the reason this skill exists): parameter tuning =
         single-variable A/B; pure refactor = bit-identical replay on <domain
         equivalence metrics> + complexity not up; paradigm rewrite = whole-paradigm
         arm A/B, component vetoes are leads; wrap-up = no ignition, post-merge
         build + full unit tests + merge-base proof. Before igniting any long run, report
         the full change ledger (discipline 6)
```

Hard rules (one-line form):
- Only non-integrated docs, config or eligible tweaks may record `testify n/a` with a reason and omit milestone multi-node smoke and Gate 3. An existing Gate 3 must pass. Keep the green receipt, actual test results and frontend screenshot with URL verification. Otherwise invoke testify with a real coordinate and plan card. T1–T3 require smoke with a coordinate. Record evidence per harness `gate-contracts.md` and run `receipt-check.py <spec> --phase` on either route.
- Gate 1 checks against the current genome seed (`<prefix>.genome.md`, fallback `terms.md`) before judging. Green includes every in-scope code-used term row's passing check test, and the term-pointer gate items that `references/term-pointers.md` §7 assigns to engineering review · Gate 1, on the diff; a FAIL is a red Gate 1.
- When applicable, Gate 3 writes `json gate3` with slice_id, verdict, gear and coordinate. Ship requires pass. Every number carries its coordinates (detail § Verdict discipline).
- Required tests and build/deployment green → `gate2-record` → slice-exit checklist (harness `status-report.md` §3) → applicable Gate 3 verdict → next slice.

Sections in `references/gates-detail.md`:
- Gate 1 — compile + risk-based unit tests
- Gate 2 — real-chain smoke
- Gate 3 — domain verdict
- Smoke skill layering — base + per-module, threshold-promoted (v14)
- Verdict discipline (Gate 3 hard rules)
