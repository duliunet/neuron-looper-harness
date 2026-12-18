---
name: neuron-looper-core
description: "Generic rules of every <prefix>-looper-milestone instance: lane switch, stage chain, gates, slice exit, spec control. Loaded by an instance; never invoked alone."
---

# Neuron Looper Core (v80)

Purpose: the single copy of the milestone loop's rules. An instance `<prefix>-looper-milestone` carries only project parameters and loads this file first. No instance for the prefix → `neuron-looper-initialize`. Replies, question options and new specs or docs follow `references/language.md` (the user's current language; English and Chinese aliases are accepted equally; existing files keep theirs).

| Lane (exactly one per invocation; v38 total function) | Signal | Read next |
|---|---|---|
| instance reply tier Q (answer) / R (report) | handled by the instance's `## 0 Reply tier` before this file loads; loaded anyway → stop here and answer within the instance's tool-call limit, no Stage 0 | the instance `SKILL.md` § 0 |
| every entry, before the lane (tiers X / D) | Genome (entry seed, first project file, before the spec) → alignment preflight (one command) → Stage 0 → 0b → Gate -1 → 0c → 0d (gene scan, first entry of a session) | `<inst>/references/<prefix>.genome.md` (fallback `terms.md`), then `references/spec-control.md` |
| empty-goal bare invoke (no working spec, no named goal, no `[manager-tick]`) | Stage 0 patrol only → surface the 在办 head → one goal question (question panel) → write the `goal-card`; no read-table preload, no construction, no harness call | `references/router-detail.md` § Entry |
| management | first line carries `[manager-tick]` | `neuron-looper-manager/references/management-lane.md` |
| construction | spec `施工中` + a workable item + this slice's own Gate 0 + non-exploratory wording | `references/build.md` |
| goal switch (a user turn names a goal / spec other than the working one) | new entry: Stage 0c recap of the old spec's state head → new `goal-card` → route this table again; the old route never carries over | `references/spec-control.md` |
| discussion (fallback; writes no code) | everything else, `暂停 / 已收口 / 搁置` included | `references/discussion.md` |

Fatal iron rules: ① ★EXPLICIT INVOKE★ = a real Skill-tool call as the next tool call, with receipts (`harness✓ engineering✓`, `testify✓ smoke✓`, per slice); each ✓ cites that call's coordinate `ses_…@HH:MM` — none, or "已调入" prose, = `✗ not invoked`. ② Gates are artifacts: no advance without the stage's spec block (`goal-card` · `gate1-verdict` · `gate2-card` · `gate2-record`); self-runs never close Gate 2 — Gate 2 needs a real `Skill(neuron-looper-testify)` call after engineering returns green, then `neuron-looper-harness/scripts/receipt-check.py <spec> --phase`; no receipt blocks slice exit and close. ③ Slice exit: smoke + build/deploy green → `gate2-record` → next action is the slice-exit checklist (`neuron-looper-harness/references/status-report.md` §3: testify · smoke · screenshot · deploy · independent review · plan) verbatim, before Gate 3 and any next slice, ending `⑤ 已完成 x/y≈p%（剩 n 项）· 下一步`. A compaction summary / handoff card must carry that checklist and the evidence-tier requirement (a visible-surface slice lists a real-device screenshot path or `screenshot_gap`, per slice, also inside a batch); the first harness call after a compaction re-reads `status-report.md` §3 before the next slice exit. ④ Diagnosis: the 2nd pivot or an unreproduced root cause → a discriminating experiment (`neuron-looper-testify` §5d) before any further fix; cap 7 rounds or the 3rd root-cause pivot → blocker card in `⏳`, ask. ⑤ Shared framework substrate: no edit without a signed proposal; code is the only truth. ⑥ Version `A.B.C.D` for anything leaving the machine: fix C+1; major B+1, C=0; A user-only; D = commit count; one bump per change. ⑦ Diagram gate: before construction's first edit or build (discussion's last step, or construction's first if discussion was skipped) show an approach diagram (`neuron-looper-core/references/diagram.md`) and ask; explicit yes → build + `plan-confirm` record; else discussion.
Working aloud (all entries, build/test included): before each tool call, a line on what it does and the fork it settles (one line per mechanical batch). After the 30th tool call since the last checkpoint, the next message is `▷ checkpoint N: 已做 · 发现 · 卡点 · 下一步` before any further tool call. Same approach failed twice or evidence contradicts the plan → stop and say so, then ④.
Scripts are optional helpers and shell snippets are POSIX examples (Windows: Git Bash / WSL or the PowerShell equivalent); exit 2 (usage) → fix the call once; still failing, a traceback or no interpreter is "cannot run", not a FAIL or PASS → do the step by hand and say so.
Rest: see the read table below — on entering a row, the next tool call is a `Read` of that file (skip if read this session after the last compaction).

## Instance contract

`<inst>` = `<prefix>-looper-milestone/`; project facts live only in `<inst>/references/`. Version check, `core_min`, `looper-project` fields: `references/router-detail.md` § Instance contract (read when loading an instance, or a version / field question comes up).

## Read-on-entry table

| Moment | Read |
|---|---|
| Every entry, before the working spec (the entry seed) | `<inst>/references/<prefix>.genome.md` (fallback `terms.md`); then `references/spec-control.md` |
| Lane = discussion | `references/discussion.md` |
| Lane = construction (Gate 0' → Stage 3 report) | `references/build.md` |
| Gate 1 → Gate 3 | `references/gates.md` |
| Stage 5 → Stage 9 · deploy · wrap · close | `references/ship.md` |
| Any package / build that leaves the machine, including via a project deploy skill | `references/ship.md` Stage 5 item 2 (version) first |
| A question, option list, new heading, or a user pick (accept / edit / gear) | `references/language.md` |
| Writing or aligning a spec · a term is new or changes · a diff implements a defined term | `references/term-pointers.md` (entry seed: first read, re-check at gates and before a spec/code write, ask the user to keep it current); the table is `<inst>/references/<prefix>.genome.md` (fallback `terms.md`); checker `scripts/term-gate.py` |
| A template / procedure behind a condensed step | `references/<x>-detail.md`, that heading only |
| Full router text (stage chain, stop list, lane rules) | `references/router-detail.md`, that heading only |
| A discipline's scope is unclear | `references/disciplines.md` |
| Round came from a ticket (Stage 8b) | `references/ticket.md` + `<inst>/references/ticket.md` when present |
| Multi-agent work this round (a batch of ≥ 3 independent issues → mandatory: `goal-card.batch`, `crew✓@<coordinate>`) | ★EXPLICIT INVOKE★ `neuron-looper-crew` + `references/crew.md` |
| Gate -1 veto check · Stage 6 write-back | `<inst>/references/case-law.md` (grep a named mechanism) |
| Paths, remotes, build args, hook mode | `<inst>/references/repo-map.md` |
| SHIP push policy · per-person config | `<inst>/references/project.md` |
| A verified flow will repeat · a fix needs a regression | ★EXPLICIT INVOKE★ `<prefix>-testcase` |
| Explaining a chain / root cause / fork / UI change | Read `neuron-looper-core/references/diagram.md` |
| Before any choice question (panel or text), every lane and gear | `neuron-looper-harness/references/discussion-protocol.md` §2c |
| Anything else project-specific | the instance's own read table |

## Disciplines (one-line form; full text `references/disciplines.md`)

0. Framework substrate off-limits without an approved proposal (what · why not upper layer · blast radius · rollback).
1. Code is the only source of truth; skills, memory, comments are leads.
2. Deleting code deletes its comments and updates every skill that names it, same commit.
3. Comments, skills and the latest spec disagree → ask; never pick silently.
4. ★EXPLICIT INVOKE★ = real Skill call, every slice; found late → invoke now with the diff, record "invoked after N edits".
5. Every repository edit goes through `neuron-looper-engineering`; construction Stage 3 invokes `neuron-looper-harness` unless this slice has a `🏗 奠基记录`.
6. Change ledger from the first edit; Stage 3 ends with a prose construction report opened by the status flow.
7. Next-item handoff = question panel (one question, recommended first), after a `⏳ 待你决定` row and the Stage 0c recap.

Options before asking (outside the 0–7 numbering): no choice question until every option has a plain-words name, 是什么 · 改了什么 · 代价/风险 · 推荐, and — when options differ in structure or flow — an inline PNG diagram in the same message; never an undefined code (A/B/C, P1–P3, S1–S3) as an option name. Full text `references/disciplines.md` § Options explained before asking.

Maintain two state-head rows when spec writes are authorized: `状态` (lifecycle: 讨论中 / 暂停 / 施工中 / 已收口 / 搁置 — the only lane switch input) and `阶段` (`brainstorm` / `spec` / `engineering` / `testify` / `gates` / `ship` / `close` — the next-action input; each value's next artifact and skill: `references/spec-control-detail.md` § Phase → next action). `阶段规则` stays accepted as a legacy alias; a missing or unknown `阶段` → set `brainstorm` and restart in the discussion lane; `neuron-looper-harness/scripts/receipt-check.py <spec> --phase` checks legal transitions (no `engineering → close` without testify; only docs / config / tweak may go `engineering → ship`). Entry preflight: run the genome-alignment checker (`references/term-pointers.md` §1) before the first spec or code write; `DRIFT` / `MISSING-TERMS` / `UNPARSABLE` stops the slice until the rows are aligned.

## Stage chain

Stage 0–0c → MODE → discussion | construct → gates → ship; each block's rules live in the reference the read table routes to. One-line-per-block form: `references/router-detail.md` § Stage chain (when the lane or next block is unclear).

Every stage exit rewrites the spec `▶ 状态头`; every design / build / test report opens with the status flow (`neuron-looper-harness/references/status-report.md`), block ④ = the 3-level git sweep; every progress report and confirmation ask carries the Design + Alignment lines (`status-report.md` §2b), never a bare "next step?" / "start?".

Stop and ask: large corpus drift · calibration invalidates the slice · Gate 0 says need-premise · design-red verdict · thin baseline · same red after 3 fixes · a user-pinned philosophy · any new mechanism-level idea · a run past the instance's ignition threshold · a 💸 row past re-review.
