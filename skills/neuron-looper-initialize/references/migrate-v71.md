# Migration mode — fat (≤ v70) instance → thin v71 instance

> neuron-looper-initialize reference. **Read when**: an instance has the v70 rule files (`references/spec-control.md`, `build.md`, `gates.md`, …) or no `core_min`.

1. **Preconditions.** `neuron-looper-core` and `neuron-looper-brainstorm` exist; instance working trees clean. Batch mode migrates every instance in one pass (the generic/project split is decided by comparing instances).
2. **Classify every line** of the generic rule files (SKILL, spec-control, build, gates, ship, discussion, disciplines, crew, CHANGELOG; brainstorm SKILL): normalize the prefix to `<prefix>`; a line present in at least half of the instances' same file is generic; every other line is project content. Unclassifiable = project content.
3. **Write the thin instance.** New SKILL from `skeleton/milestone-skill.md` keeping the original frontmatter and title, plus the old read-table rows that name kept project files. Project lines → `references/project-notes.md` under `## from <file>` with the nearest heading kept; CHANGELOG project lines → `references/history-notes.md`; brainstorm project lines → `<prefix>-brainstorm/references/project-lens.md`. Kept untouched: project.md (gains `core_min: 71`; `agent_runtime` kept), case-law, repo-map, ticket, gitlab, error-checklist, other project files, scripts.
4. **Verify mechanically before deleting**: every project line appears verbatim in the new instance (missing must be 0); generic lines not found in core go to a shared residue list for review, never silently dropped. Keep the per-instance move list (file · line · class) and the verification table next to the migration spec.
5. **Repoint references** in other skills that named the deleted instance files (`<inst>/references/<stage>.md` → `neuron-looper-core/references/<stage>.md`, project deltas → `project-notes.md`).
6. **Measure**: the budgets in `neuron-looper-harness/references/read-budget-detail.md` §6, by hand.

Optional aid (archived, still runnable): `legacy/migrate-v71.py [--apply] [--skills DIR] [--out DIR] [prefix …]` — dry-run prints the verification table; `--apply` refuses unless missing = 0.
