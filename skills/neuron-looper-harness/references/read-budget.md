# Read budget (context trimming, layer 3)

> neuron-looper-harness reference. **Read when**: every harness entry (first tool call); then any path that is not a fast lane (full grounding, discussion lane, Gate 1 / Gate 2, close, entry pack / anchor recovery), or before reading anything outside this skill's own references.
> Lean form, same § numbers as `references/read-budget-detail.md` (tables, reasons, lint and budget-mode detail). **Read the detail § when** a source is not in the tables below, a whole-file read seems needed, or you are changing the lint or a budget.

Fast lanes already say what not to load (`work-kinds.md` §2a / §2b); slow paths fill context "just in case" — avoid it.

## 1. Three heavy sources and their only triggers

- `references/courts.md` — only after Gate 1 **ruled** a court; the ruled section only; never at Stage 0 / 1 or on a fast lane.
- A milestone's case law / veto records — Gate -1 on a **named** mechanism · a court's YAGNI / veto argument · Stage 6 append; `grep -n` then matched entries ± a few lines; never whole-file or "to get oriented".
- `neuron-looper-initialize` — only generating / upgrading an instance or editing a skeleton-family skill (that section); never as background.
- The calling milestone's `SKILL.md` / references — already in context when it invoked this skill; a fired row's reference only; never a second full read after the last compaction, never another project's milestone.

## 2. Per-stage budget

| Stage | Reads | Not yet |
|---|---|---|
| Stage 0 | spec state head · goal / plan rows · standing decisions · `work-kinds.md` | courts, case law, initialize, bg-memory, full history |
| Stage 1 ground | `ground-and-rule.md` · scoped bg-memory · architecture-note heads · case law by `grep` | courts; whole case law |
| Gate 1 ruling | facts so far · `common-mistakes.md` | courts (until ruled) |
| Court (ruled) | that `courts.md` section · cited case-law entries | other courts |
| Gate 2 / handoff | `gate2-handoff.md` · `gate-contracts.md` · the slice's spec rows | no initialize; no whole milestone re-read |
| Close / wrap | `work-kinds.md` §3 · `wording.md` · `doc-cadence.md` (+ §2b/§2c when they apply) · `git-report.md` | courts; case law beyond the append target |

## 3. How to read less

Heading or symbol first (`grep -n '^#'`, then offset / limit); a whole-file read states its reason in the turn. Already in context counts (no re-read after the last compaction). Missing source → `skipped: <source> absent`, never a block. Subagents get the slice spec and coordinates, not heavy sources.

## 4. Skill loading

One `Skill(...)` load per session; after compaction grep the skill's headings and read the needed section, never re-`Skill()`. Subagents load a skill at most once. Re-audit by counting Skill reloads in the session log.

## 5. Milestone reference files

Budget by section: heading first, the current stage's section only; entry pack already injected → do not read it; once per session; at close `grep -n '^#'` the entry pack and read only the close section; missing file or heading → `skipped: <file> absent`.

## 6. Lint

Self-check when editing a skill: every line telling the reader to read / load / reload a heavy source names a trigger or limit on the same line, and the close stage reads the entry pack only by heading `grep`. Budgets — resident paths (bare ≤3.5k · disc ≤8k · build ≤12k) and per-stage peaks (≤18k) — are measured by hand (`wc -c` ÷ 4 ≈ tokens). Detail → detail §6.
