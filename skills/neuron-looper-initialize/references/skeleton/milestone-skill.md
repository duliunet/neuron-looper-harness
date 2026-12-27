---
name: <prefix>-looper-milestone
description: <one sentence: what this project's milestone loop drives>. Manually invoked.
---

# <Project> milestone loop

Purpose: `<prefix>` thin instance of the looper milestone — generic rules live in `neuron-looper-core`; this file holds project routing and project files only.

## 0 Reply tier (decide before step 1)
| Tier | Signal | Read only | Max tool calls |
|---|---|---|---|
| Q answer | asks a fact / rule / term / file; no change asked | what the question names | 3 |
| R report | progress · status · where are we · summarize | `progress_file` + ≤ 2 `progress_checks` (`references/project.md`) | 6 |
| X diagnose · D develop | why · broken · investigate · any edit, spec write, run, ticket | steps 1–4 below | core rules |
1. Q and R skip steps 1–4, Stage 0, gates, the status flow, the git sweep, builds and tests. The Skill call that loaded this file does not count.
2. Limit reached → no more tool calls: answer now, mark unchecked claims `(unverified)`, ask once whether to dig deeper.
3. R reports from `progress_file` only, never rebuilt from git history, archives, builds or tests; missing or stale → say so with its date. Shape: state line · done / in progress / blocked · open decisions · unverified · one next step.
4. Never raise the tier yourself: work that needs an edit, build or test → ask; a yes starts a new tier D entry. Unsure → the lighter tier.
5. A tier D slice exit that moves plan state rewrites the `progress_file` state head in the same pass.
6. Multi-round campaign exits append one round-ledger row and post the round-end closing block with the recommended continuation prompt; when the spec is exhausted, declare it closed and invite a brainstorm for the next goal (`neuron-looper-harness/references/status-report.md` §5).

## 0a Entry keyword (only when `references/project.md` sets `entry_keyword`)
User mentions `entry_keyword` → include `pointer_table` in the first read batch (current context counts); then list recent session docs / recorded user decisions missing from it or from `references/<prefix>.genome.md` (fallback `terms.md`) as candidates in that file's `Candidates & rejected` (status `pending`). Never guess a definition; a row lands only on the user's answer (`neuron-looper-core/references/term-pointers.md` §3).

## 0b Family entry (tiers X / D)
- Entry preflight: run the genome-alignment checker (core `references/spec-control.md` § ALIGN) before the working spec; `OK` → copy the `Genome alignment:` line into the state head, `DRIFT` / `MISSING-TERMS` / `UNPARSABLE` → align first, no spec or code write. The state head carries `状态` (lifecycle) + `阶段` (next action; mapping: core `spec-control-detail.md` § Phase → next action); a missing or unknown `阶段` → set `brainstorm` and restart in the discussion lane; optional `## ▶ 轮次台账` after the state head only for a multi-round campaign (append-only; core `spec-control-detail.md` § Spec state head); every exit runs `neuron-looper-harness/scripts/receipt-check.py <spec> --phase` (new specs carry `receipt-schema: v81`; older dated specs only warn).
- First screen: `neuron-looper-harness/SKILL.md` — its entry lines pick the path (small change `change_tier: tweak` · lite `checklist-lite.md`).
- Framework-base methods (ask first) · private helpers (new-code table): `neuron-looper-harness/references/iron-rules.md`; review brief (filled, never narrowed): `neuron-looper-engineering/references/review-brief.md`; diagnosis handoff (fresh construction session): `neuron-looper-harness/references/doc-cadence.md` §2b.
- Shared paths: multi-agent `neuron-looper-crew` · diagrams `neuron-looper-core/references/diagram.md` · README `neuron-looper-engineering/references/readme.md` · automatic checks `neuron-looper-engineering/references/lintcollect.md` · case method `neuron-looper-testify/references/testcase.md`. Project cases stay in `<prefix>-testcase`, never in a generic skill.

Steps 1–4 (tiers X / D):

| Step | Do |
|---|---|
| 1 Load core | ★EXPLICIT INVOKE★ `neuron-looper-core` (Skill tool; else `Read` the sibling `neuron-looper-core/SKILL.md`; skill roots in order: `<ws>/.vscode/skills`; none → stop and report) |
| 2 Version check | core missing, or core title (vNN) < `core_min` in `references/project.md` → **stop and report** |
| 3 Follow core lanes | every entry → core spec-control → management / discussion / construction; `<inst>` = this directory |
| 4 Project facts | the project read table below |

Fatal rules: every fatal rule in `neuron-looper-core` (do not summarize or renumber); discussion Gate 0 = ★EXPLICIT INVOKE★ `<prefix>-brainstorm`.
Review close-out follows `neuron-looper-harness/references/gate-contracts.md`. Missing required review blocks commit. Core back-end algorithms, framework base and uncertainty always require full harness and mandatory fresh-session independent review. Prior grounding never waives either. Otherwise default to harness. Direct engineering requires an eligible tweak or the user's explicit request for engineering (work-kinds.md §2b.1).
Before acting, batch all triggered independent reads in one call, heading first (`neuron-looper-harness/references/read-budget.md` §3).

## Project read table

| Moment | Read |
|---|---|
| Session entry, before the working spec (once per session) · spec terms · term-pointer gate · gene scan | `references/<prefix>.genome.md` (fallback `terms.md`; rules: `neuron-looper-core/references/term-pointers.md`). Refresh per `neuron-looper-harness/references/read-budget.md` §3. |
| Gate -1 veto check · Stage 6 verdict write-back | `references/case-law.md` |
| Repo paths / remotes / build flags / owners | `references/repo-map.md` |
| Tier R report · tier D slice exit | `progress_file` named in `references/project.md` |
| <project moment> | `references/<project file>.md` |
