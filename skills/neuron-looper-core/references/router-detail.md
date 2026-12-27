# Core routing procedures

The route and stage read tables in `neuron-looper-core/SKILL.md` govern. Resolve project slots under `<inst>/references/`. Never act from this outline alone.

## Entry

Bare invocation enters this skill's own Stage 0 → Gate -1 → Stage 0c → lane switch on its own authority — no dependency on any upstream router having run.

Empty-goal bare invoke (no working spec, no named goal, no `[manager-tick]`): do Stage 0 patrol (2 rows/spec) → surface the 在办 head → ask one goal question (question panel) → write the goal card into the working spec. Do **not** preload the full read-on-entry table, do **not** enter construction, and do **not** ★EXPLICIT INVOKE★ harness until the lane switch actually lands on construction under the build.md routing rules.

**Session memory comes only from the working spec (v39).** A new session never rebuilds context from prior chat transcripts or the session database; memory lives in the spec's control blocks, and chat history is not engineering evidence. **Handoff write-back**: before pausing or switching models, record uncommitted files and their state, key measurements, and the next-step precondition in the spec; a handoff that cannot be written down is a handoff defect. Full text: `references/spec-control-detail.md` Stage 0c.

**Stage reference hint**: when spec writes are authorized, maintain the state-head `阶段` marker on phase entry and exit (`brainstorm` / `spec` / `engineering` / `testify` / `gates` / `ship` / `close`; `阶段规则` is a legacy alias; mapping and next artifact: `references/spec-control-detail.md` § Phase → next action). A missing or ambiguous marker never authorizes guessing. Verify the phase and read the applicable rule explicitly.

**Process narration (v49).** The user only ever sees your text — reasoning and tool calls render as nothing. After each evidence bundle (one read-table item, one batch sweep, one probe, one fix attempt), and never more than ~10 tool calls apart, write one or two plain lines: what you found / where you are / what is next. A decision panel marks a fork and never substitutes for progress reports; 20+ silent calls is an incident, not efficiency. A construction checkpoint counts as narration; the discussion and management lanes have no checkpoint, so the floor applies there by default. Full text: `references/disciplines.md` § Process narration. **Structure gets a picture (v64).** When a turn explains a path, a root cause, two competing options, a state machine or a UI change, Read `neuron-looper-core/references/diagram.md` first and point at the figure in two to four lines: prose-only topology makes the user rebuild the graph, and the two of you then argue about different pictures.

<slot: per-project disciplines 8+, appended after 7 — never renumber 0–7.>

## Lane switch — edge cases

No mode panel. Management ticks only triage, dispatch and report with inbox write-back. Dispatch design or construction as normal milestone invocations, never do either inline or invoke harness/engineering in the tick.
- `暂停 / 已收口 / 搁置` are statuses, not lanes; they all enter through discussion. `暂停` means the discussion lane is paused, and resuming continues in discussion.
- "go / take over / continue" with a spec that is not `施工中`, or without a workable item, is **discussion**: complete Gate 0 / the slice spec first; write no code.
- A new slice (S<n+1>) added to a `施工中` spec is a new **discussion**: it needs its own Gate 0 conclusion + `gate1` before a "start building" option; the previous slice's Gate 0 or a one-word "go with A" does not count. The spec keeps its single `goal-card` (`neuron-looper-harness/references/gate-contracts.md`); a new slice never adds a second one.
- Exploratory wording always wins discussion, even when the spec says `施工中`.
- **Gear mode** (`neuron-looper-harness/references/gear-mode.md`): 【自动档】/[auto] / 【手动档】/[manual] / unset→手动档. Under **自动档**, 施工中 + current workable item + this slice's own Gate 0 conclusion + non-exploratory wording → **construction** only with this slice’s required records and **skip routine Gate 0 refinement**; unchecked `▶ 开发计划` rows alone, a spec that is not `施工中`, or a new slice without its own Gate 0 never enter construction (the lane rules above take precedence over the gear); auto-answer routine Gate 1, diagram and next-item choices only while still writing every gate artifact; one closing status-flow report. Never automate red-line approvals, waive core review or decide core findings. Still ask on Contradiction Interrupt, diagnosis cap, empty goal with no demand, or irreversible/live-interrupt without a standing decision. A turn that ends and returns control to the user never claims automatic continuation (gear-mode 5c).

## Instance contract

- `<inst>` = `<prefix>-looper-milestone/` beside this skill under the same skills root. Its `SKILL.md` (≤60 lines) names the prefix, the domain brainstorm / smoke / testcase skills and the project files; `references/project.md` holds `json looper-project` (`core_min`, optional `forge`, `commands`, `batch_regression`, `evidence_max_mb`).
- Core version is the `(vNN)` in the title of `neuron-looper-core/SKILL.md`. Missing core entry or version below `core_min` → stop and report. Never run from memory.
- Project facts (case law, repo map, toolchain, error checklist, diagrams) live only in `<inst>/references/`; core text stays generic.

## Stage chain

**Brackets [x] require `references/x.md` in the current block's stage reads** before doing the line's work — ★EXPLICIT INVOKE★ included.

```
Genome    current entry seed → alignment preflight per [spec-control]
Stage 0   patrol scan = 2 rows per spec (状态 / 下一步); load resume blocks and relevant history; home-coming check [spec-control]
LOCK      advisory spec lock: acquire this session's claim at Stage 0, release at close / wrap
          (optional neuron-looper-harness/scripts/spec-lock.py) [spec-control]
Stage 0a  loading guard (forensic/security line): grep resume blocks, paraphrase never dump      [spec-control]
Stage 0b  spec calibration — first invocation of a session only                                   [spec-control]
Gate -1   live / tombstone / dead audit + veto records → iron rule / lead                         [spec-control]
Stage 0c  requirement review + handoff recap — every invocation: rebuild the board from evidence → professional feedback → memory recap → next-step confirmation [spec-control]
Stage 0d  gene scan — first user-facing invocation per session and milestone: past specs → candidate concepts → ask the user one by one [spec-control]
MODE      lane switch (v38 total function: management / discussion / construction; fallback discussion)
CREW      an execution style, not a lane: requested or self-initiated parallel work, mandatory for ≥3 independent issues →
          ★EXPLICIT INVOKE★ neuron-looper-crew for the dispatch protocol; the role blueprint and
          authorization card stay in references/crew.md
── management ──  only when the first line carries [manager-tick]: triage / dispatch / write-back / report;
                  no product code, no design decision, no harness / engineering   (neuron-looper-manager/references/management-lane.md)
── discussion ──                                                                                 [discussion]
PM        fuzzy idea OR user-visible design question → ★EXPLICIT INVOKE★ neuron-looper-pm
          (2–3 stills; 🎯 card = skip token; trivial → plain text)
Gate 0    ★EXPLICIT INVOKE★ <prefix>-brainstorm (absent → skill-creator): six questions, ballot vs 💸 ledger
Stage 1'  spec: ▶ goals & progress (short / mid / long, 10-item design checklist each) + hypothesis + counter-example; workable item only once the build gate holds; status stays 讨论中
HANDOFF   panel: gate holds (three tiers set · short-term ≥90% · three hard items ticked) → build / keep discussing / shelve; otherwise keep discussing (next question) / shelve; leaving the lane (build / shelve) carries the 3-level workspace git sweep
── construction ──                                                                               [build]
Gate 0'   veto conclusion + gear present, else back / one panel
Stage 1   slice spec ≤1000 chars (goal · covers 1–3 · done-when · regression · out-of-scope · gear); stride budget
Stage 2   git pull every touched repo, then pin the baseline
Stage 3   invoke harness then engineering. Direct engineering only per work-kinds.md §2b.1
          · goal-anchored (v33): harness scope = this slice's unticked ▶ 开发计划 rows + their short/mid goal; design-level problem → back to discussion, reopen goal checklist items [build]
REPORT    construction report (discipline 6), carrying the slice-exit checklist verbatim (status-report §3, ending with ⑤: 已完成 x/y≈p%（剩 n 项）· 下一步)
Gate 1    compile + targeted unit tests for eligible tweaks, full relevant suite otherwise
Gate 2    outside reasoned docs/config/eligible tweak shortcuts, invoke testify (tier + plan card) then required smoke skill
          self-runs never close it; ends with a `gate2-record` block self-checked against gate-contracts (all four cards), regression routed by changed symbols  [gates]
          · slice-exit iron rule (every slice, goal-loop auto-advance included): smoke + build/deploy green → the next action is
            the slice-exit checklist (testify · smoke · deploy · independent review · plan · ⑤), copied verbatim into the slice record
            and the report, before the next slice; unit tests never substitute; code: current review receipt or `未评审`
          · a path this slice verified that will be repeated (or a fixed bug's reproduction) → ★EXPLICIT INVOKE★ `<prefix>-testcase` in the same round; absent instance → route to neuron-looper-initialize, never a one-off script
Gate 3    domain verdict by gear unless a reasoned shortcut applies. Existing verdict must pass. Long run → plan + ledger + sign-off first
Stage 5   SHIP: sweep · changelog · commit with numbers · full push · one aggregate review        [ship]
          · tick as you finish (v33): this slice's ▶ 开发计划 rows ◐ → ☑ with commit + measured done-criteria [build]
CADENCE   per slice capture into 📝 待整理; Stages 6–8 run at consolidation
Stage 6   write-back: spec every slice; verdicts → references/case-law.md; new / changed cases
          recorded in `<prefix>-testcase` (coverage matrix + coordinates)
Stage 7   ★EXPLICIT INVOKE★ neuron-looper-bg-memory — one diff per milestone
Stage 8   Read neuron-looper-engineering/references/readme.md — only when a slice flagged readme: yes
Stage 8b  ticket close-out — ticket rounds only                                                  [ticket]
DEPLOY    user starts a deployment → deployment record + corpus consolidation + git sweep +
          resume card before the turn ends (neuron-looper-harness/references/doc-cadence.md §2b) [ship]
WRAP      user says "wrap up / stop here / new session" → corpus consolidation + state head +
          git sweep + resume card; the spec stays in flight, never closed or archived          [ship]
CLOSE     closing record (v34): milestone closes (last slice shipped / shelved) → wording scan of the spec to zero → ▶ 结论记录
          (goal · result · key decisions · evidence · leftovers; neuron-looper-harness/references/work-kinds.md §3) [ship]
          · wording (v34): discussion-lane spec text and the record use neutral vocabulary (neuron-looper-harness/references/wording.md)
Stage 9   status flow + "📊 harness 测评报告", then the discipline-7 panel                           [ship]
```

Every stage / gate exit rewrites the spec's `▶ 状态头`. **Specs are single-file**: no model stamp or model-specific `body/` directory; every model reads the state, current slice and decisions first, then relevant history as needed. A spec without a state head may require one full read to establish it, subject to the loading guard. A scan over many specs reads two rows each (`状态` / `下一步`). Every design / build / test exit opens its report with the status flow (`neuron-looper-harness/references/status-report.md`), whose block ④ is the 3-level workspace git sweep (`neuron-looper-harness/references/git-report.md`).

## When to stop and ask the user

**Crew mode (inside a crew.md authorization card)**: interrupt only for rule / design / must-choose; items in the entry stop list of those kinds still stop the loop, the rest (which item is next, a run within the card's duration) do not.
Apply the stop list in `neuron-looper-core/SKILL.md`.

## Domain error checklist (rules only — the incidents behind them live in `references/case-law.md`)

<slot: 2–3 seed rules, each stated so it stays true for a reader who has never seen this codebase; write-back grows the rest.>

Instance case law → `<inst>/references/case-law.md` only under read-budget.md §1.
