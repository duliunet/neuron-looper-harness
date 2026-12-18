# neuron-looper-engineering changelog

> Never read at runtime.

- 2026-12-18 Change report gate: the `改动汇报` report and its approval ask carry the Design + Alignment lines (harness `status-report.md` §2b).
- 2026-12-11 Genome-first reasoning: `stages.md` Stage 1 / Stage 3 replace the passive genome re-read with a two-line `long-term:` / `short-term:` alignment declaration; `review-brief.md` adds the **genome fidelity** dimension (a departure from the genome is blocking); `code-review-fallback.md` adds a `## Genome fidelity` checklist.

- 2026-12-08 Writes `阶段: engineering` on entry and hands over with `testify`; a green return ends with `next: Skill(neuron-looper-testify)`; DISTILL records `gate2-record.distill` (docs / config / tweak exempt).
- **2026-12-02 v78** — `references/review-brief.md`: spec reviews follow harness `spec-review.md` (own paragraph, outside the core back-end bullet); its delta round never applies to code review. The brief gains `Context:` — an ASCII architecture diagram and a genome table, authored minimally when the project has none; a `change_tier: tweak` review may use a one-line Context.
- v1.0 — first public release
- Before independent review: assume bugs, list the likely bug directions and ask the user one round (directions · `skip review` · typed answer); once per slice (`references/core-loop.md` step 3). The skip is offered only for ordinary changes, never for a core back-end algorithm, and is recorded as `not reviewed (user skipped)` (`references/review-brief.md` § Skipping review); the chosen directions go into the brief's `Suspected bug directions` field. User-facing output follows the user's language instead of a fixed one.
