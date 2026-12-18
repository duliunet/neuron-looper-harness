---
name: neuron-looper-engineering
description: "Self-driving dev loop for a repository: spec → test → implement → review → commit/push → distill, gated by 10 principles. Use whenever a task changes repository files (code, scripts, config, docs) — implement, fix, refactor, test, ship — even for a one-line change."
---

# Looper Engineering

Purpose: self-driving loop for every repository edit — spec → reference → implement → ship → distill, gated by 10 principles, through the framework and product skill layers supplied by the calling milestone. User-facing output follows the user's language (`neuron-looper-core/references/language.md`); announce each stage. On entry write `阶段: engineering` in the state head; at green return hand over with `阶段: testify` (docs / config / tweak: `ship`, with `testify n/a` + reason).

Fatal rules: ① Every repo edit (code, scripts, config, docs) goes through this loop — never hand-edit in the main thread, even one line. ② Code / scripts / config close on an **independent** review, never self-review — the one waiver is the user's explicit `skip review` on an ordinary change, never on a core back-end algorithm (`references/review-brief.md` § Skipping review); docs / trivial may self-review and must say so. ③ A process-level review finding is written back into the owning skill in the same round. ④ Never assume a framework: confirm the two skill layers before writing; read `references/code-conventions.md` before the first edit. ⑤ Delegation is free, but adjudication, receipts and gates stay on the main thread. ⑥ A green return ends with `next: Skill(neuron-looper-testify)` (Gate 2); your own runs and screenshots are self-test, never the acceptance receipt.
Rest: see the read table — on entering a row, the next tool call is a `Read` of that file (skip if read this session after the last compaction).

| Moment | Read (moved body) |
|---|---|
| Delegation / invocation / review-exit / layer rules in full | `references/entry-rules.md` |
| `change_tier` handling · the five stages (one-line form) | `references/stages.md` |
| Principles (one-line) · output hygiene · when to pause · exit report | `references/conduct.md` |

## Read-on-entry table (progressive disclosure)

**Rule of the next read**: on entering a row's moment, the next tool call is a `Read` of that file — unless it was read in this session after the last context compaction. Running a stage from this router alone skips its checklists.

| Moment | Read |
|---|---|
| Every entry, before the slice spec or any code (the entry seed) | `<prefix>-looper-milestone/references/<prefix>.genome.md` (fallback `terms.md`); re-read at every later stage and immediately before a spec or code write |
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
| The scope of a rule or a pause rule is unclear | `references/rules-full.md` |

## One-line form

- **change_tier**: `tweak` = one tight round (independent light review still required for code); `slice` = full Stage 3 (default); `paradigm` = full Stage 3 + independent review.
- **Change report gate (every slice)**: before each slice's commit/push, stop and post `改动汇报 S<n>` — ① 改动 (item + why, one line each) ② `git diff --stat` verbatim ③ 关键 diff (logic hunks + why key) ④ build / vet / unit test output (+ frontend build if the frontend changed) ⑤ "未 commit、未 push，等待审核"; commit/push only after approval (`auto_push` does not waive it). The report and its approval ask carry the Design + Alignment lines (`neuron-looper-harness/references/status-report.md` §2b). Format: `references/ship.md`.
- **Assume bugs (before independent review)**: assume the finished change has bugs; think through the likely bug directions (where they hide, why), then ask the user one round: review these directions (recommended) · `skip review` (ordinary changes only; never offered for a core back-end algorithm) · type your own. Dispatch the review with the chosen directions in the brief, unless skipped (`not reviewed (user skipped)`). Once per slice, not per inner round (`references/core-loop.md` step 3; `references/review-brief.md` § Skipping review).
- **Stages**: 1 SPEC · 2 REFERENCE · 3 core loop · 4 SHIP · 5 DISTILL — details in `references/stages.md`.
- **Principles / hygiene / pause / exit report**: `references/conduct.md` (full: `references/principles.md`, `references/report.md`).
