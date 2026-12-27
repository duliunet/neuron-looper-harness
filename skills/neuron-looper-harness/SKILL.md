---
name: neuron-looper-harness
description: "Goal-driven orchestration: goal card, ground, court, route by work kind, close. 【自动档】/[auto] = minimal ask, full harness by spec order, final report; 【手动档】/[manual] or unset = brainstorm + per-slice ask (default). Manual."
---

# Neuron Looper Harness

Purpose: the orchestration entry of the neuron-looper family — goal card, grounding, court ruling, routing by kind, verification against done-criteria, closing record. Every `<prefix>-looper-milestone` ★EXPLICIT INVOKE★s it at construction Stage 3 unless core `build.md` routes directly to engineering. Invoke = Stage 0.

**First batch**: `references/read-budget.md` § Per-Stage Fetch Manifest (except one-lookup answers). Before acting batch triggered independent reads in one call, heading first. Read `<inst>/references/<prefix>.genome.md` (fallback `terms.md`) once before spec, refresh per §3. Missing → stop. Run core `references/spec-control.md` ALIGN. Only OK advances, copy `Genome alignment:` line to state head. DRIFT / MISSING-TERMS / UNPARSABLE → stop before spec/code writes, resolve alignment first.
**Small-change lane.** One grep / Read answers it → answer, no stages. A clear, ordinary repository edit (≤2 files, ≤50 net lines, no new mechanism, no API or contract change, no integration) may use `change_tier: tweak` under `references/work-kinds.md` §2b. Core back-end algorithm changes (concurrency/locks/queues, protocol framing or EOF/session lifecycle, data integrity/persistence, retry/timeout/scheduling state machines, framework base) and uncertain cases require the full harness and mandatory fresh-session independent review.
**Lite entry** — any one holds: the instance marks a local model · more than ~10 diagnosis / log-reading rounds this session · entered with a handoff card · an eligible tweak → `references/checklist-lite.md`. Only an eligible tweak with all required inputs and valid authorization already present may combine `goal-card`, `gate1` with `genome_seed` and `gate2` in one pass. Other lite triggers shorten reading only.

| Stage | Do | Read |
|---|---|---|
| 0 goal card (`spec`) | write / confirm `goal-card` in the working spec head; empty goal → one goal question only | `references/work-kinds.md` §1 |
| 1 ground · Gate 1 (`spec`) | Full pass `Skill(neuron-looper-bg-memory)` (reuse/delta or three heads only per ground-and-rule.md, coordinate → `gate1.grounding`) → restatement + convene ruling → user confirms (【自动档】: auto-accept recommended, record `节奏=自动档 assumed`) | `references/ground-and-rule.md` · `references/gate-contracts.md` · `references/gear-mode.md` |
| 2 court (only if ruled) · Gate 2 (`engineering` → `testify` → `gates`) | court → Verdict; implementation → `gate2` → `Skill(neuron-looper-engineering)` → outside the documented shortcut, on its green return the next call is `Skill(neuron-looper-testify)` (hard trigger) | `references/courts.md` only if ruled · `references/gate2-handoff.md` |
| close (`ship` → `close`) | `gate3` card when required → verify done-criteria → close self-check (`references/gate-contracts-detail.md` § Close self-check, problem → ask with situation · difficulty · directions) → wording scan + `▶ 结论记录` + 已收口 (`self-check: clean`) → git sweep → status flow | `references/work-kinds.md` §3 · `references/status-report.md` |

Multi-round campaign exits (only when a campaign spans rounds or the user advances by rounds): append the round ledger row, post the round-end closing block and the recommended continuation prompt; when the spec is exhausted, declare it closed and invite a brainstorm for the next goal (`references/status-report.md` §5).

Fatal rules: ① Outside the reasoned non-integration docs / config / eligible tweak shortcut, Gate 2 closes only on a real `Skill(neuron-looper-testify)` call plus `scripts/receipt-check.py <spec> --phase` OK; no call = `testify✗ not invoked`, and engineering self-runs or harness notes never stand in. Slice exit — smoke + build/deploy green → `gate2-record` → immediately copy the slice-exit checklist (`references/status-report.md` §3) verbatim into record and report before any next slice, even on auto. Units never substitute; missing item = "缺 X，正在补". ② Gates are artifacts — no advance without the stage's `json` card in the spec; "go ahead" fixes scope, never waives a record; write each slice card at its authorized stage and update `当前切片`, `no_power` adds a `⏳` row, close = `▶ 结论记录` + 状态头 off 施工中, spec + `.active-spec` committed at every slice exit; whoever lands a wording change cleans up the old wording in the same slice; the other side only verifies. ③ Every repository edit invokes `neuron-looper-engineering` first. ④ Two sources contradicting on a checkable fact freeze the pipeline → Contradiction Interrupt. ⑤ Unreproduced cause or second pivot → discriminating experiment before further fixes. Third pivot or seven rounds → blocker card, ask. ⑦ No construction before core ⑦ (`plan-confirm`). ⑥ Version `A.B.C.D` per core ⑥: fix → C+1; major → B+1, C=0; A user-only; D = commit count; once per change. ⑧ Visible-surface slice → its own exit report lists a real-device screenshot path or `screenshot_gap {item, reason, fallback}`, per slice; batching never waives it; without it the report is not "done" ("缺截图，正在补"); no visible change → `screenshot N/A <reason>`; view it in-session when the model has vision.
Phase header (new specs carry `receipt-schema: v81`; older dated specs get warnings only): write `阶段` at every stage entry and exit (values in parentheses above; core `spec-control-detail.md` § Phase); only non-integrated docs / config / eligible tweaks may go `engineering → ship` with `testify n/a` + reason; missing or unknown → set `阶段: brainstorm` and restart in the discussion lane; run `receipt-check.py <spec> --phase` at every exit. Missing required receipts or non-zero exit blocks exit and close.
Record headings: a slice record opens with `## S<n> … 记录` holding real content (accepted tokens: `references/gate-contracts.md` § Slice record heading).

## Iron rules and read-on-entry table

Rules bind immediately. Read each triggered section before acting. Repeat required Skill calls with fresh coordinates each slice. Never pre-write approvals. `exit-sweep` stays prose. After sign-off and successful gate2 read-back the next call is engineering. Keep green receipts and results even on the shortcut that omits testify, multi-node smoke and Gate 3. Only T0 permits reasoned smoke n/a. Any existing Gate 3 must pass. Frontend always requires screenshot and URL verification.

| Read | Trigger and binding rule |
|---|---|
| `references/working-aloud.md` | First reply, build/test entry, recap, correction or panel. Narrate decisions. Keep code/system detail in files. Shrink blocked replies. |
| `references/gate-contracts.md` | Every card/record and advance: fenced JSON, coordinates and successful self-check on disk. Fail → classify via `references/error-classes.md`, fix and recheck, never auto-retry. |
| `references/work-kinds.md` | Stage 0 goal card · Gate 2 routes a non-code slice · a task closes · code fast lane / clear edit (§2b; no preload of courts / bg-memory / initialize / milestone skill) |
| `references/gate2-handoff.md` | Gate 2 (both branches; invoked by a milestone) · fast lane (Thin path) · engineering returns green / before milestone Gate 2 testify (§ Engineering → testify handoff) |
| `references/read-budget.md` | harness entry (first read batch) · before a milestone reference file (§5) · a non-fast path before courts / case law / initialize / a milestone skill |
| `references/wording.md` | Before spec writes/compression or closing record. Neutral wording from start, scan additions to zero before handoff, commit and close. |
| `references/discussion-protocol.md` | any discussion turn (court close, Gate questions, brainstorm) · a sign-off card |
| `references/gear-mode.md` | user names 【自动档】/【手动档】 · harness / milestone entry before Gate 0 or the first question panel · standing-decisions lacks a `节奏` line |
| `references/batch-regression.md` | Delivery, unified/device regression or `👀 人工复看`: close when all automatable checks green, human-only → that line + `docs/<prefix>/👀-batch-regression.md`, never wait. |
| `references/workspace-layout.md` | Paths, uncertain store or nested runs: specs `docs/<prefix>/`, archives under its archive/, evidence `runs/<prefix>/` (large → MANIFEST.md + ignore), scratch `$HOME/tmp/<purpose>/<session8>`. |
| `references/worktree-lifecycle.md` | Worktree creation/removal, clutter or any exit/handoff. Register isolation in `.vscode/docs/worktrees.md` before add. Every exit run `scripts/workspace-hygiene.py`, report only, never auto-delete. |
| `neuron-looper-testify/SKILL.md` | Every non-exempt milestone Gate 2 (single-threaded too) and before tester dispatch: real invocation, tier + plan card, routed smoke and findings table. |
| `references/status-report.md` | any milestone exit report · "where are we" · any progress report / confirmation ask (§2b) |
| `references/git-report.md` | Discussion or harness exit including Gate 2 handoff/Verdict stop: sweep 3 levels even clean. Before push list `@{u}..HEAD`, name or separate foreign commits. |
| `references/ground-and-rule.md` | Stage 1 + Gate 1 (before invoking bg-memory) |
| `references/common-mistakes.md` | before Gate 1 · before the first spawn |
| `references/courts.md` | Only Gate 1 ruled court. Read-only, no Verification without ground truth, taste → Design. Dismiss at Verdict. |
| `references/contradiction.md` | two sources contradict (any stage) |
| `references/web-research.md` | Load-bearing external fact: research, label, time-box. |
| `references/breakthrough.md` | same blocker 2–3 rounds without a verdict · stable red while local code looks right · verdict rests on a self-written parser or validator |
| `references/iron-rules.md` | Unclear rule, skill edit, evidence archive, scratch, repeated blocker, 30-call checkpoint, background work, rotation or after compaction. Free delegation, main thread verifies and gates. Past 800k context rotate after brief. Wait for background completion notices without polling. Never announce compaction or context numbers. |
| `references/iron-rules.md` § Construction and review | Every edit: surgical, framework reuse first. Signed proposal before substrate changes. New exported/cross-file function or method or signature change requires explicit user approval. Same-file private helpers → new-code table, never hide in closure. Framework core, live/production and destructive Git require explicit approval. |
| `neuron-looper-engineering/references/review-brief.md` | Code/scripts/config: independent review, filled uncut brief including correctness, races, performance and elegance. Interrupted → redispatch. Five dimensions or review✗ blocks commit/SHIP. Only explicit user skip for ordinary changes. Ask before acting on findings, never automate core decisions. Only pure docs may declare self-review. |
| `references/doc-cadence.md` | Capture, consolidation, delta grounding. §2b deployment/wrap/stop/session switch/settled diagnosis → handoff card, diagnosis → fresh session for build. Wrap leaves spec open, never archives. §2c actual delivery. |
| `references/orchestration.md` | Entry contract, trigger semantics, deliverables, recovery or orchestration boundaries. |
| `neuron-looper-debug/SKILL.md` | diagnosis or verification needs an existing remote node, terminal or desktop |
| `neuron-looper-core/references/diagram.md` | explaining a call chain / root cause / design fork / UI change (draw first, then two lines) |

Auto mode (【自动档】/[auto]): before each next slice taken without asking, print one 【剩余估算】 / [remaining estimate] block — remaining slice count, ids + names, rough effort / time + one Alignment line (§2b) — then continue.
Auto answers routine Gate 1, diagram and next-item choices only. Never automate red-line approvals, waive core review or decide core findings. Ask for contradictions, diagnosis cap, missing goal, insufficient plan inputs or irreversible/live interruption without standing decision.
