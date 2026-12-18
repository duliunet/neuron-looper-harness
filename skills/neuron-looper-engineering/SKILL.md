---
name: neuron-looper-engineering
description: "Self-driving dev loop for a repository: spec → test → implement → review → commit/push → distill, gated by 10 principles. Use whenever a task changes repository files (code, scripts, config, docs) — implement, fix, refactor, test, ship — even for a one-line change."
---

# Looper Engineering

Purpose: self-driving loop for every repository edit — spec → reference → implement → ship → distill, gated by 10 principles, through the framework and product skill layers supplied by the calling milestone. User-facing output follows the user's language (`neuron-looper-core/references/language.md`); announce each stage. On entry write `阶段: engineering` in the state head; at green return hand over with `阶段: testify` (non-integrated docs / config / eligible tweak: `ship`, with `testify n/a` + reason).

Fatal rules: ① Every repo edit (code, scripts, config, docs) goes through this loop — never hand-edit in the main thread, even one line. ② Code / scripts / config close on an **independent** review, never self-review — the one waiver is the user's explicit `skip review` on an ordinary change, never on a core back-end algorithm (`references/review-brief.md` § Skipping review); docs-only changes may self-review and must say so. ③ A process-level review finding is written back into the owning skill in the same round. ④ Never assume a framework: confirm the two skill layers before writing; read `references/code-conventions.md` before the first edit. ⑤ Delegation is free, but adjudication, receipts and gates stay on the main thread. ⑥ Outside the reasoned non-integration docs / config / eligible tweak shortcut, a green return ends with `next: Skill(neuron-looper-testify)` (Gate 2); your own runs and screenshots are self-test, never the acceptance receipt.
Before acting, batch all triggered independent reads in one call, heading first (`neuron-looper-harness/references/read-budget.md` §3). Running a stage from this router alone skips its checklists.
Parallelize only independent read-only checks or isolated tests. Preserve order, approvals, exits and evidence (§3).

## Read-on-entry table

| Moment | Read |
|---|---|
| Session entry, before the slice spec or any code (the entry seed) | `<prefix>-looper-milestone/references/<prefix>.genome.md` (fallback `terms.md`) once. Refresh per `neuron-looper-harness/references/read-budget.md` §3. |
| Delegation / invocation / review-exit / layer rules in full | `references/entry-rules.md` |
| `change_tier` handling · the five stages (one-line form) | `references/stages.md` |
| Principles (one-line) · output hygiene · exit report | `references/conduct.md` |
| Stage 1 SPEC + Stage 2 REFERENCE (skill routing tables) | `references/spec-routing.md` |
| An upstream API / version / known bug / standard is load-bearing | `neuron-looper-harness/references/web-research.md` |
| First IMPLEMENT of the session, or two principles collide | `references/principles.md` (deeper: `references/core-engineering.md`) |
| Writing or reviewing code where the house dialect matters (a request/response microservice framework, or a single-owner codebase with a strong style) | `references/code-conventions.md` |
| Stage 3 core loop | `references/core-loop.md` |
| Stage 1 when the spec has a Terms & Definitions section or the milestone `references/<prefix>.genome.md` (fallback `terms.md`) has rows in scope · a diff implements a defined term | `neuron-looper-core/references/term-pointers.md` §1, §3, §5–§7 |
| Every code-review pass (per round and aggregate) | `references/code-review-fallback.md` — Read § elegance + § performance before reviewing; the brief names both (`references/review-brief.md`); elegance checks surgical change + framework reuse |
| First review of the session, and before SHIP | `references/anti-patterns.md` |
| Stage 4 SHIP | `references/ship.md` |
| Stage 5 DISTILL | `references/distill.md` (machine-checkable lesson → `references/lintcollect.md`) |
| Repo-root README reconcile after a milestone ships, or a docs slice rewrites it | `references/readme.md` |
| Writing the exit report | `references/report.md` |
| Unclear scope or stop condition | `references/rules-full.md` |

## One-line form

- **change_tier**: `tweak` = one tight round for a clear, ordinary repository edit only (≤2 files, ≤50 net lines, no new mechanism, no API or contract change, no integration, harness `work-kinds.md` §2b). Independent light review still applies to code, scripts and config; `slice` = full Stage 3 (default); `paradigm` = full Stage 3 + independent review. Core back-end algorithm changes (concurrency/locks/queues, protocol framing or EOF/session lifecycle, data integrity/persistence, retry/timeout/scheduling state machines, framework base) and uncertain cases require the full harness and mandatory fresh-session independent review.
- **Change report** — record `改动汇报 S<n>` before each commit per `references/ship.md` with Design and Alignment lines. After verification, required reviews and green tests, report the change and commit and push autonomously without a separate approval pause. Framework core changes, going live or production deployment, and destructive Git operations require explicit user approval before acting.
- **Assume bugs (before independent review)**: assume the finished change has bugs; think through the likely bug directions (where they hide, why), then ask the user one round: review these directions (recommended) · `skip review` (ordinary changes only; never offered for a core back-end algorithm) · type your own. Dispatch the review with the chosen directions in the brief, unless skipped (`not reviewed (user skipped)`). Once per slice, not per inner round (`references/core-loop.md` step 3; `references/review-brief.md` § Skipping review).

Stop for ambiguous goals, ungoverned design forks, changed feasibility/scope, user-owned decisions, three distinct failed fixes, or a rejected hook. Pivot two or unreproduced cause → experiment. Pivot three or round seven → blocker and ask (`references/rules-full.md`). Ask before acting on review findings (auto may settle routine ordinary findings only). Never decide core findings for the user. Missing five-dimension review artifact when required → review✗, no commit. Green exit requires `engineering-testify-handoff` and invocation receipts.
