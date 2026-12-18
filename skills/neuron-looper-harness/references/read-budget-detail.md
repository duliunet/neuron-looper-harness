# Read budget — maintenance checks

Runtime triggers, missing inputs, refresh, loading and batching: `read-budget.md` §§1–5.

## 6. Lint

Self-check (by reading; wording only, not behaviour) when editing `SKILL.md` or `references/`:

- [ ] no line tells the reader to read / load / preload a heavy source (courts, case law, initialize, a whole milestone skill) without a trigger or limit on the same line (`when`, `only`, `ruled`, `grep`, `section`, `do not`, `never`, …);
- [ ] no line tells the reader to reload / re-invoke a skill without one;
- [ ] close-stage reads are limited to the relevant section.

**Budgets (measured by hand, warn-only)**: generic SKILL ≤120 lines / ≤2.5k tokens (except the harness entry SKILL, which is bounded by the bare-path cap, ≤3.5k), instance SKILL ≤60 lines / ≤1.2k, mandated core ref ≤2k; entry paths bare ≤3.5k · discussion ≤8k · build ≤12k; per-stage peak ≤18k (resident path + the reads that stage mandates; project smoke skills counted on their own). Measure with `wc -l` and `wc -c` (÷ 4 ≈ tokens). First-15-lines rule: purpose · routing table · fatal rules · read-table pointer.
