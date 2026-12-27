# Read budget

First harness batch except one-lookup answers. Applies before outside reads and throughout non-fast paths. Fast paths retain `work-kinds.md` §2a/2b exclusions.

**Entry preflight (after the seed, before Stage 0, one command, no additional model reads)**: run the genome-alignment checker (`neuron-looper-core/references/spec-control.md` § ALIGN). Require a passing checker and exactly one `OK` verdict for the working spec. Copy the whole line, such as `Genome alignment: OK` or `Genome alignment: spec.md OK (12 rows)`, into the state head. A checked spec with no term references yields `OK (0 rows)`. Any other status including `DRIFT`, unknown, missing or ambiguous result → stop and resolve first, no spec or code write.

## 1. Heavy sources

Never preload courts, case law, initialize or archives. Only these triggers permit access:
- `courts.md` only after Gate 1 rules a court, only that court and shared close/verdict, never at Stage 0/1 or on fast paths.
- Instance `case-law.md` only after goal-card, by named mechanism/symbol at Gate −1, for a court veto/YAGNI argument or Stage 6 append. Fetch matching entries ± a few lines, never the whole file.
- `neuron-looper-initialize` only for generation/upgrade or its authoring rules for skeleton edits. History only on explicit audit, migration or maintenance. For spec recall use only the matching closed record per core `spec-control-detail.md` § Whole-spec archive.
- `round-convergence.md` only when `Multi-round campaign: on`, an active `## ▶ Round ledger` exists without a `Multi-round campaign: off` marker, or the user advances a campaign round by round; `Multi-round campaign: off` disables it; never preload on single-round slices or tweaks.
- Only the calling milestone and fired references, never another project or a redundant full load.

## Per-Stage Fetch Manifest

§2. Files under `neuron-looper-<skill>/references/` (harness unless scoped). Use one labeled shell call or parallel reads per ready batch. Arrows separate dependencies. Match headings and stop before the next same/higher heading, ignoring fenced examples. In step lists match the named label and its continuation. Include triggered entry-table rows, skip current sections per §3. Never read through a gate or replace a Skill call.

| Stage and trigger | Batch inputs in dependency order |
|---|---|
| Entry / grounding | `gear-mode.md`, `working-aloud.md`, core `spec-control.md` Genome/ALIGN + §3 seed → ALIGN → Stage 0–0d as applicable (first session calibration and user-facing gene scan only), spec state, pending, standing decisions, goals/current plan, `work-kinds.md` §1. Empty goal → core `router-detail.md` Entry only, patrol and ask. Ground: standing decisions first, `work-kinds.md` §§2–3 recall, `ground-and-rule.md` Stage 1, touched architecture heads, `doc-cadence.md` §4 delta → invoke bg-memory (`recall.md`) on full pass only (three heads per §2a or reuse §2b.2 when eligible) → Gate 1 section + `common-mistakes.md` before ruling. |
| Brainstorm / court | Discussion: core `discussion.md`, `discussion-protocol.md` §§1–2c, core `term-pointers.md` §§1–3,7 for terms/start. Fuzzy idea or visible design fork without card → PM first. Gate 0 → invoke prefix brainstorm, its `project-lens.md`, brainstorm `goals-and-plan.md`, `veto-cost-output.md` §§3–7, `grill-protocol.md` for fuzzy/architecture forks. Before build: `spec-review.md` §§1,6 (review → §§2–5), live change → core `disciplines.md` Live-mechanism change sheet, causal claim → core `discussion-detail.md` Diagnose before build. Only after ruling → `courts.md` named Court + Court close + Verdict Contract, cited vetoes per §1. |
| Build / engineering | Core `build.md`, `term-pointers.md` §7, `diagram.md`, instance `repo-map.md`, slice rows → plan-confirm, baseline, `gate2-handoff.md` Gate 2 + Called from a milestone, `discussion-protocol.md` §6 → sign-off and validated gate2 → invoke engineering. Engineering `entry-rules.md`, `stages.md`, `conduct.md`, `spec-routing.md` → `code-conventions.md`, `principles.md` on first implement/conflict, `core-loop.md`, testify `developer-side.md` §8 → review: engineering `review-brief.md`, `code-review-fallback.md` performance/elegance, `anti-patterns.md` → engineering `ship.md` (anti-patterns before SHIP), `distill.md` when applicable, `report.md`, harness `gate2-handoff-detail.md` Producer before green return. |
| Gate 2 / testify | Outside shortcut, green → invoke testify **next**. Core `gates.md` Gates 1–2, slice handoff, `gate2-handoff.md` Consumer through Harness relay + `gate2-handoff-detail.md` Consumer, testify `depth-ladder.md` §§0–1b, `test-plan-card.md` §2, `screenshots.md` §1f (+ §§1d–1e visible/integration) → required smoke call → testify `verdicts.md` §1c, `findings.md` §6, `yield-ledger.md` §7, `anti-patterns.md` §9. Both routes: gate2-record + review receipt, phase check → `status-report.md` §3 immediately on smoke/build/deploy green. |
| Gate 3 / ship / close | Applicable Gate 3: core `gates.md` Gate 3, `gates-detail.md` Verdict discipline, gear in `build-detail.md` Construction gears. Pass or authorized shortcut → core `ship.md` current stage, instance `project.md`, engineering `ship.md` + `anti-patterns.md` before SHIP. Slice capture: `doc-cadence.md` §§1–3 (§2b handoff, §2c delivered only). Close: `work-kinds.md` §3, `wording.md`, `gate-contracts-detail.md` Close self-check. Exits: `git-report.md`, `worktree-lifecycle.md`, `status-report.md`. |
| Tweak fast-path | Entry seed + ALIGN first. `checklist-lite.md`, `work-kinds.md` §2b, `ground-and-rule.md` Gate 1 genome_seed, `gate2-handoff.md` Thin path, `discussion-protocol.md` §6. Keep applicable build prerequisites, ordered cards, engineering/review, evidence and exit checks. No full grounding preload. Failed eligibility → full path. |

All rows: before spec writes read `wording.md`. For each card fetch `gate-contracts.md` Format + exact tag + Self-check (record → Slice record heading and Review receipt). Failed script → `error-classes.md`. For explanations use core `diagram.md`. First of kind → `gate-contracts-detail.md` Format example. Before a choice add `discussion-protocol.md` §§2b–2c, for progress/confirmation `status-report.md` §2b.

## 3. Stage reads, genome refresh and batch checks

Before acting fetch every currently triggered input together, heading/symbol first (one command with file headers and bounded ranges or parallel Read calls). State a reason for a whole-file read. Reuse only complete unchanged sections still in context since the last compaction. **Fail closed and re-read** if a required heading is missing, truncated or changed on disk. Stop and flag unresolved or unreadable inputs. Only optional background may be skipped, recorded as `skipped: <source> absent`. Give subagents the slice spec and coordinates only.

Genome: first project file, once at session entry before the working spec, shared across skills. Use `<inst>/references/<prefix>.genome.md` (legacy fallback `terms.md`). Missing → stop. Check freshness alongside existing checks (e.g. file hash). Refresh only after compaction, on disk change or a new/changed term. A stage or write alone never triggers a refresh. Keep all gate and pre-write checks.

**Batch checks.** Parallelize only independent read-only checks (such as git status/diff and receipt validation) and isolated tests. Builds and tests are stateful. Run builds and tests sharing output directories, ports or databases sequentially. Label each result and preserve every exit status, receipt and evidence. Respect dependencies, approvals and required Skill call order.

## 4. Skill loading

Cache only unchanged instruction text still in context. Recover missing sections after compaction. Each required Skill invocation must actually run again for every slice, with a fresh coordinate receipt. This applies to subagents too.

## 5. Milestone reference files

Use §3 on current-stage sections only, closing section at close. No full history by default.

## 6. Lint

For skill edits check `read-budget-detail.md` §6 (triggers, limits and token budgets).
