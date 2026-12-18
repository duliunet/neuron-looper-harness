# Lite checklist — the whole lite entry

> neuron-looper-harness reference. **Read when**: any one holds — the instance marks a local model; this session has run more than about 10 diagnosis or log-reading rounds; the entry brings a handoff card; a one-file small edit. Read this instead of the read table. Open another file only when a line below names it.

1. Cheap question (one grep / one Read answers it) → answer and stop.
2. Any repository edit goes through `neuron-looper-engineering`; never edit in the main thread.
3. Small edit (one file, no new mechanism or contract, outside the framework base) → `references/work-kinds.md` §2b, `change_tier: tweak`. Anything bigger → normal stages.
4. Before the first edit the spec holds `goal-card`, `gate1`, `gate2`; the user's "ok" is not a card.
4a. `gate1` carries `genome_seed`: matched genome row (name search incl. former names) · its invariant · spec-vs-genome conflict? Missing → no edit.
5. Framework base: no new exported or cross-file function / method and no signature change without the user's approval → list it `status: open` and ask. A same-file private helper → a new-code table row (signature, call sites, why no reuse), reviewed at delivery. Never hide a helper in a nested closure.
6. Smallest edit that lands the slice; reuse before inventing. The exit report carries the reuse table and the new-code table.
7. Tests: only the changed packages, race detector on where the stack has one.
8. Review is independent: send `neuron-looper-engineering/references/review-brief.md` filled and un-narrowed; interrupted → re-dispatch; "pre-existing" needs a base-commit reproduction; a user `skip review` (ordinary change only) is recorded per that file's § Skipping review.
9. Concurrency: every timeout / cancel path releases what it started — prove it.
10. Before commit / push post `改动汇报 S<n>` and wait for approval.
11. Two sources contradict → stop, Contradiction Interrupt (`references/contradiction.md`). Same blocker seven rounds → blocker card, ask.
12. Diagnosis settled → handoff card, construction in a fresh session (`references/doc-cadence.md` §2b).
13. Gate 2 = `Skill(neuron-looper-testify)` after engineering returns green, then `scripts/receipt-check.py <spec> --phase`; docs / config / tweak may record `testify n/a` + reason; no call or non-zero exit blocks the exit. Every exit: slice-exit checklist (`references/status-report.md` §3) + workspace git sweep (`references/git-report.md`).
14. User-facing text in the user's language; skills stay project-agnostic.
