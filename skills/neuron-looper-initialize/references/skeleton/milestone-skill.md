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

## 0a Entry keyword (only when `references/project.md` sets `entry_keyword`)
User mentions `entry_keyword` → first tool call `Read`s `pointer_table`; then list recent session docs / recorded user decisions missing from it or from `references/<prefix>.genome.md` (fallback `terms.md`) as candidates in that file's `Candidates & rejected` (status `pending`). Never write a guessed definition; a row lands only after the user answers the model's question (`neuron-looper-core/references/term-pointers.md` §3).

## 0b Family entry (tiers X / D)
- First screen: `neuron-looper-harness/SKILL.md` — its first-screen, small-change and lite-entry lines pick the path (`change_tier: tweak` · `checklist-lite.md`).
- Framework-base methods (ask first), private helpers (new-code table), the review brief (filled, never narrowed) and the diagnosis handoff follow the harness iron rules (`neuron-looper-harness/references/iron-rules.md`).
- Shared paths: multi-agent `neuron-looper-crew` · diagrams `neuron-looper-core/references/diagram.md` · README `neuron-looper-engineering/references/readme.md` · automatic checks `neuron-looper-engineering/references/lintcollect.md` · case method `neuron-looper-testify/references/testcase.md`. This project's cases stay in `<prefix>-testcase` with this milestone, never in a generic skill.

Steps 1–4 (tiers X / D):

| Step | Do |
|---|---|
| 1 Load core | ★EXPLICIT INVOKE★ `neuron-looper-core` (Skill tool; else `Read` the sibling `neuron-looper-core/SKILL.md` next to this SKILL.md's directory; skill roots in order: `<ws>/.vscode/skills` → `<ws>/.opencode/skills` → `~/.config/opencode/skills`; none → stop and report) |
| 2 Version check | core missing, or core title (vNN) < `core_min` in `references/project.md` → **stop and report** |
| 3 Follow core lanes | every entry → core spec-control → management / discussion / construction; `<inst>` = this directory |
| 4 Project facts | the project read table below |

Fatal rules: every fatal rule in `neuron-looper-core` (do not summarize or renumber); discussion Gate 0 = ★EXPLICIT INVOKE★ `<prefix>-brainstorm`.
Review close-out (lenient, never blocks a commit; `neuron-looper-harness/references/gate-contracts.md` § Review receipt): ≥5 code edits without a current receipt → exit report `未评审` + reason; local model → a cloud reviewer if available, else `未评审` (local model); every final report of a code change carries the change report + review receipt block of `neuron-looper-engineering/references/report.md`.
Rest: on entering a read-table row, the next tool call `Read`s that file.

## Project read table

| Moment | Read |
|---|---|
| Every entry, before the working spec (the entry seed) · spec terms · term-pointer gate · gene scan | `references/<prefix>.genome.md` (fallback `terms.md`; rules: `neuron-looper-core/references/term-pointers.md`) |
| Gate -1 veto check · Stage 6 verdict write-back | `references/case-law.md` |
| Repo paths / remotes / build flags / owners · hook mode | `references/repo-map.md` |
| Tier R report · tier D slice exit | `progress_file` named in `references/project.md` |
| <project moment> | `references/<project file>.md` |
