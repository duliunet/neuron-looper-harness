---
name: <prefix>-looper-milestone
description: <one sentence: what this project's milestone loop drives>. Manually invoked.
---

# <Project> milestone loop

Purpose: `<prefix>` thin instance of the looper milestone — generic rules (lanes · stage chain · gates · disciplines 0–7 · stop list) live in `neuron-looper-core`; this file holds project routing and project files only.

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
User mentions `entry_keyword` → first tool call `Read`s `pointer_table`; then list recent session docs / recorded user decisions missing from it or from `references/<prefix>.genome.md` (fallback `terms.md`) as candidates in that file's `Candidates & rejected` (`候选与不收`; status `pending` / `待问`). Never write a guessed definition; a row lands only after the user answers the model's question (`neuron-looper-core/references/term-pointers.md` §3).

## 0b Family entry (tiers X / D)
- First screen: `neuron-looper-harness/SKILL.md` — `references/read-budget.md` first (a question one grep answers may skip it), then the one-line iron rules; a clear one-file change outside the framework base → harness `references/work-kinds.md` §2b (c), `change_tier: tweak`; lite entry (instance marks a local model · >~10 diagnosis / log rounds · handoff card · one-file small edit) → `neuron-looper-harness/references/checklist-lite.md`.
- A new exported or cross-file framework-base function / method, or a changed signature → spec `status: open`, ask first; a same-file private helper → engineering new-code table row (signature, call sites, why no reuse), reviewed at delivery; never a helper hidden in a closure. Review = `neuron-looper-engineering/references/review-brief.md` filled and never narrowed (resources released on every timeout / cancel path; interrupted → re-dispatch). A settled diagnosis → handoff card, construction in a fresh session (`neuron-looper-harness/references/doc-cadence.md` §2b).
- Shared paths: multi-agent `neuron-looper-crew` (crew · crosscheck · debate modes) · diagrams `neuron-looper-core/references/diagram.md` · README `neuron-looper-engineering/references/readme.md` · automatic checks `neuron-looper-engineering/references/lintcollect.md` · case method `neuron-looper-testify/references/testcase.md`. This project's cases stay in `<prefix>-testcase` with this milestone, never in a generic skill.

Steps 1–4 (tiers X / D):

| Step | Do |
|---|---|
| 1 Load core | ★EXPLICIT INVOKE★ `neuron-looper-core` (Skill tool; else `Read` the sibling `neuron-looper-core/SKILL.md` next to this SKILL.md's directory; skill roots in order: `<ws>/.vscode/skills` → `<ws>/.opencode/skills` → `~/.config/opencode/skills`; none → stop and report) |
| 2 Version check | core missing, or core title (vNN) < `core_min` in `references/project.md` → **stop and report** |
| 3 Follow core lanes | every entry → core spec-control → management / discussion / construction; `<inst>` = this directory |
| 4 Project facts | the project read table below |

Fatal rules: every fatal rule in `neuron-looper-core` (do not summarize or renumber); discussion Gate 0 = ★EXPLICIT INVOKE★ `<prefix>-brainstorm`.
Review close-out (lenient, never blocks a commit; 规则见 `neuron-looper-harness/references/gate-contracts.md` § Review receipt):
- Slice exit: a session with ≥5 code edits and no current review receipt (reviewed head ≠ final head, or none) → the exit / 收口 report states `未评审` + reason.
- Local model: still load the harness (step 1); send the review to a cloud model when one is available, otherwise mark the exit report `未评审` (local model, no cloud reviewer).
- Final / 收口 report of any code change, every slice, even late in a long session, must contain this whole block filled in — change report + review receipt (change report full form: `neuron-looper-engineering/references/ship.md`; post-review: only the last pass's 建议 items applied + tests rerun green keeps the receipt current; any other edit → re-review):
```
改动汇报 S<n>
改动: <one line per change + why>
git diff --stat: <paste verbatim>
关键 diff: <key hunks + why key>
评审回执
reviewed: <base>..<head>
reviewer: <agent/skill>  model: <model>
verdict: 必改 n / 应修 n / 建议 n
post-review: <none | applied 建议 #.. ; tests rerun green>
tests: <commands + result>
status: 已评审 | 未评审 (<reason>)
```
Rest: see the read table below — on entering a row, the next tool call is a `Read` of that file.

## Project read table

| Moment | Read |
|---|---|
| Every entry, before the working spec (the entry seed) | `references/<prefix>.genome.md` (fallback `terms.md`; rules: `neuron-looper-core/references/term-pointers.md`) |
| Gate -1 veto check · Stage 6 verdict write-back | `references/case-law.md` |
| Repo paths / remotes / build flags / owners · hook mode | `references/repo-map.md` |
| Tier R report · tier D slice exit | `progress_file` named in `references/project.md` |
| Spec terms · term-pointer gate · gene scan | `references/<prefix>.genome.md` (fallback `terms.md`; rules: `neuron-looper-core/references/term-pointers.md`) |
| <project moment> | `references/<project file>.md` |
