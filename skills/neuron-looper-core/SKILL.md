---
name: neuron-looper-core
description: "Generic rules of every <prefix>-looper-milestone instance: lane switch, stage chain, gates, slice exit, spec control. Loaded by an instance; never invoked alone."
---

# Neuron Looper Core (v80)

Each `<inst>` (`<prefix>-looper-milestone/`) loads core first. No instance → `neuron-looper-initialize`. Only `<inst>/references/` carries project facts. On load, version or field questions check `references/router-detail.md` § Instance contract. Missing core or version below `core_min` → stop. Follow `references/language.md` (user language, both aliases, preserve existing file language).

| Lane (exactly one per invocation; v38 total function) | Signal | Read next |
|---|---|---|
| Q / R | instance §0 only, obey its tool cap, no Stage 0 | instance SKILL.md |
| X / D before routing | shared seed once per session before spec → ALIGN → 0 → 0b → Gate −1 → 0c → 0d (first user-facing entry) | `<inst>/references/<prefix>.genome.md` (fallback `terms.md`), then `references/spec-control.md` |
| empty-goal bare invoke (no working spec, no named goal, no `[manager-tick]`) | Stage 0 patrol only → surface the 在办 head → one goal question (question panel) → write the `goal-card`; no read-table preload, no construction, no harness call | `references/router-detail.md` § Entry |
| management | first line carries `[manager-tick]` | `neuron-looper-manager/references/management-lane.md` |
| construction | spec `施工中` + a workable item + this slice's own Gate 0 + non-exploratory wording | `references/build.md` |
| changed goal/spec | recap old head (0c), new goal-card, reroute from scratch | `references/spec-control.md` |
| discussion (fallback; writes no code) | everything else, `暂停 / 已收口 / 搁置` included | `references/discussion.md` |

## Fatal rules

① ★EXPLICIT INVOKE★ = next tool call, actual Skill every slice. Missing required skill → stop. Cite each call's `ses_…@HH:MM` (`harness✓ engineering✓`, `testify✓ smoke✓`). Crew rounds also record `crew✓ <n> units · <m> agents`. Prose alone = `✗ not invoked`.
② No advance without `goal-card`, `gate1`, `plan-confirm`, `gate2`, `gate2-record` at their stages. Green engineering → next call `Skill(neuron-looper-testify)` then required smoke. Only non-integrated docs/config/eligible tweak with reasoned `testify n/a` may skip to ship. Existing Gate 3 must pass. Missing receipts or failing `neuron-looper-harness/scripts/receipt-check.py <spec> --phase` blocks exit/close.
③ Smoke + build/deploy green → gate2-record → immediately copy `neuron-looper-harness/references/status-report.md` §3 checklist verbatim into record and report before Gate 3 or next slice (testify, smoke, screenshot, deploy, independent review, plan, `⑤ 已完成 x/y≈p%（剩 n 项）· 下一步`). Handoff/compaction summaries carry checklist and evidence tiers. Visible → real-device screenshot path or accepted screenshot_gap per slice even in batches. First harness call after compaction re-reads §3 before exit.
④ Pivot two or unreproduced cause → discriminating experiment (testify §5d) before further fixes. Round seven or pivot three → blocker card in `⏳`, ask.
⑤ Signed proposal before shared framework edits. Code is truth.
⑥ Anything leaving machine: A.B.C.D once per change, fix C+1, major B+1 and C=0, A user-only, D commit count.
⑦ Before first construction edit/build show approach diagram (`references/diagram.md`), ask and record yes in `plan-confirm`, else discussion. 【自动档】 may record the routine diagram confirmation as `user_words: "节奏=自动档 assumed"` (harness `gate-contracts.md` § `plan-confirm`), never as invented user words. Do this last in discussion or first if skipped.

Working aloud (all entries, build/test included): before each tool call, a line on what it does and the fork it settles (one line per mechanical batch). After the 30th tool call since the last checkpoint, the next message is `▷ checkpoint N: 已做 · 发现 · 卡点 · 下一步` before any further tool call. Same approach failed twice or evidence contradicts the plan → stop and say so, then ④.
Scripts are optional helpers and shell snippets are POSIX examples (Windows: Git Bash / WSL or the PowerShell equivalent); exit 2 (usage) → fix the call once; still failing, a traceback or no interpreter is "cannot run", not a FAIL or PASS → do the step by hand and say so.
Before acting, batch all triggered independent reads in one call, heading first (`neuron-looper-harness/references/read-budget.md` §3).
Parallelize only independent read-only checks or isolated tests. Keep order, approvals, statuses and evidence. See the same file’s §3 for seed refresh and **Per-Stage Fetch Manifest** for batches.

## Read-on-entry table

| Moment | Read |
|---|---|
| Gate 1 → Gate 3 | `references/gates.md` |
| Stage 5 → Stage 9 · deploy · wrap · close | `references/ship.md` |
| Any package / build that leaves the machine, including via a project deploy skill | `references/ship.md` Stage 5 item 2 (version) first |
| A question, option list, new heading, or a user pick (accept / edit / gear) | `references/language.md` |
| Spec writing/alignment, new or changed term, term implementation | `references/term-pointers.md`, current seed, `scripts/term-gate.py`. Ask user to keep terms current. |
| A template / procedure behind a condensed step | `references/<x>-detail.md`, that heading only |
| Stage sequence, crew stop exceptions or lane edge cases | `references/router-detail.md`, that heading only |
| A discipline's scope is unclear | `references/disciplines.md` |
| Ticket round (Stage 8b or before claiming unreadable) | `references/ticket.md` + `<inst>/references/ticket.md` when present |
| Multi-agent work this round (a batch of ≥ 3 independent issues → mandatory: `goal-card.batch`, `crew✓@<coordinate>`) | ★EXPLICIT INVOKE★ `neuron-looper-crew` + `references/crew.md` |
| Gate -1 veto check · Stage 6 write-back | `<inst>/references/case-law.md` (grep a named mechanism) |
| Paths, remotes, build args, owners | `<inst>/references/repo-map.md` |
| SHIP push policy · per-person config | `<inst>/references/project.md` |
| A verified flow will repeat · fix regression · delivery · user requests case | ★EXPLICIT INVOKE★ `<prefix>-testcase` |
| Explaining a chain / root cause / fork / UI change | Read `neuron-looper-core/references/diagram.md` |
| Before any choice question (panel or text), every lane and gear | `neuron-looper-harness/references/discussion-protocol.md` §2c |
| Anything else project-specific | the instance's own read table |

## Disciplines (one-line form; full text `references/disciplines.md`)

0. Framework substrate off-limits without an approved proposal (what · why not upper layer · blast radius · rollback).
1. Code is the only source of truth; skills, memory, comments are leads.
2. Deleting code deletes its comments and updates every skill that names it, same commit.
3. Comments, skills and the latest spec disagree → ask; never pick silently.
4. ★EXPLICIT INVOKE★ = real Skill call, every slice; found late → invoke now with spec and diff, record "invoked after N edits".
5. Every repository edit invokes `neuron-looper-engineering`. Core back-end algorithms, framework base and uncertainty always require full harness and mandatory fresh-session independent review. Prior grounding never waives either. Otherwise default to harness. Direct engineering requires an eligible tweak or the user's explicit request for engineering (work-kinds.md §2b.1).
6. Change ledger from the first edit; Stage 3 ends with a prose construction report opened by the status flow.
7. Next-item handoff = question panel (one question, recommended first, name preconditions), after a `⏳ 待你决定` row and Stage 0c recap. One actionable item → announce and start within authorization. 【自动档】 skips the routine between-slice panel (`neuron-looper-harness/references/gear-mode.md`). Whenever a turn ends and returns control to the user (either gear), never claim automatic continuation and give one paste-and-run next message, subject to the 5c exceptions (closed spec, blocked round, no safe default); a panel never replaces it with a direction question. In crew mode the authorization card replaces the between-slice panel only within scope. Multi-round campaign (`Multi-round campaign: on` only): round-end closing block + recommended continuation prompt precede the panel; once formal `close` succeeds and the spec is exhausted → no continuation prompt, invite a next-goal brainstorm without writing `⏳` back into the closed spec (`neuron-looper-harness/references/round-convergence.md`).

Before any choice: plain names (no undefined codes), meaning, change, cost/risk and recommendation per option, inline PNG in the same message for structural/flow differences (`references/disciplines.md`).

On authorized writes maintain `状态` (lifecycle/lane only) and `阶段` (next action, legacy `阶段规则`) at entry/exit. See `references/spec-control-detail.md` § Phase → next action. Missing/unknown → reset to `brainstorm` and restart discussion. At every exit run `receipt-check.py <spec> --phase`. Before spec/code writes require genome alignment OK. DRIFT / MISSING-TERMS / UNPARSABLE → stop until aligned.

Every stage exit rewrites the spec `▶ 状态头`; every design / build / test report opens with the status flow (`neuron-looper-harness/references/status-report.md`), block ④ = the 3-level git sweep; every progress report and confirmation ask carries the Design + Alignment lines (`status-report.md` §2b), never a bare "next step?" / "start?".

Stop and ask: large corpus drift · calibration invalidates the slice · Gate 0 says need-premise · design-red verdict · thin baseline · same red after 3 fixes · a user-pinned philosophy · any new mechanism-level idea · a run past the instance's ignition threshold · a 💸 row past re-review.
