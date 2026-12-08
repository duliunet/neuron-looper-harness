# Core router — full text

> Full text behind the core `SKILL.md` (condensed router). Read only the section you need — heading first. Slots shown as `<…>` are filled from the instance `references/project.md` / sibling files, never edited here. Project files named here (`references/case-law.md`, `references/repo-map.md`, `references/project.md`, error checklist) are the **instance's** files under `<prefix>-looper-milestone/references/`; core files are under `neuron-looper-core/references/`.

## Entry

Bare invocation enters this skill's own Stage 0 → Gate -1 → Stage 0c → lane switch on its own authority — no dependency on any upstream router having run.

Empty-goal bare invoke (no working spec, no named goal, no `[manager-tick]`): do Stage 0 patrol (2 rows/spec) → surface the 在办 head → ask one goal question (question panel) → write the goal card into the working spec. Do **not** preload the full read-on-entry table, do **not** enter construction, and do **not** ★EXPLICIT INVOKE★ harness until the lane switch actually lands on construction for a slice with no 🏗 grounding record.

## Read-on-entry table (progressive disclosure)

**Rule of the next read**: on entering a row's moment, the next tool call is a `Read` of that file — unless it was already read in this session after the last context compaction. Acting on a stage from this router alone is the same failure as hand-rolling a sibling skill (discipline 4).

| Moment | Read |
|---|---|
| Every invocation: Genome (entry seed, first, before the spec) → Stage 0 → 0b → Gate -1 → 0c requirement review / handoff recap → 0d gene scan (first entry of a session) | `<inst>/references/<prefix>.genome.md` (fallback `terms.md`), then `references/spec-control.md` |
| Lane = discussion | `references/discussion.md` |
| Lane = management (the invocation's first line carries `[manager-tick]`) | `neuron-looper-manager/references/management-lane.md` |
| Lane = construction: Gate 0' → Stage 3 → construction report | `references/build.md` |
| Gate 1 → Gate 3 | `references/gates.md` |
| Stage 5 → Stage 9 | `references/ship.md` |
| The round came from a ticket (Stage 8b, or before claiming anything on it is unreadable) | `references/ticket.md` |
| Independent roles or issues can run in parallel (fan-out may be self-initiated); a crew self-drives inside one authorization card and interrupts only for rule / design / must-choose | ★EXPLICIT INVOKE★ `neuron-looper-crew` (entry routing · claims · briefs · adjudication · receipt) + `references/crew.md` (role blueprint and authorization card) |
| A discipline's scope is unclear | `references/disciplines.md` |
| Gate -1 veto check · Stage 6 write-back | `references/case-law.md` |
| A verified flow will be repeated, a bug fix needs a regression, a package is delivered, or the user says "make this a case / turn this into a regression" | `<prefix>-testcase` (the instance carries the coordinates; the method is `neuron-looper-testify/references/testcase.md`) |
| Paths, remotes, build args, owners, harness hook mode | `references/repo-map.md` |
| SHIP commit / push policy (`auto_push`) · per-person looper config | `references/project.md` (`json looper-project`) |
| Explaining a call chain / root cause / design fork / UI change to the user | Read `neuron-looper-core/references/diagram.md` — persist the figure under `runs/<domain>/<ticket>/`, show it, then two lines of orientation |

## 0. Supreme disciplines (one-line form; full text and reasons in `references/disciplines.md`)

0. **The shared framework substrate is off-limits without an approved proposal.** Upper-layer alternative first; a proposal states what (file + symbol) / why the upper layer cannot / blast radius (every consumer grepped) / rollback — no framework line changes before the user signs. Traps: reflection-registered endpoints with zero callers; methods on base structs embedded everywhere.
1. **Code is the only source of truth.** Skills, memory and comments are stale leads; grep hits may be tombstones.
2. **Deleting code = deleting its comments and updating every skill that mentions it, same commit.**
3. **Comments, skills and the latest spec disagree → ask the user; never silently pick one.**
4. **★EXPLICIT INVOKE★ = a real Skill-tool call**, never "read its doc and hand-roll it". Receipt: before writing "engineering green" / "smoke green" / a grounding record / a Gate 2 record, point at this round's Skill call (`receipt harness✓ engineering✓`; Gate 2: `receipt testify✓ smoke✓`; a crew round also records `crew✓ <n> units · <m> agents`; `✗ not invoked` is honest). Every slice calls again — "invoked earlier this session" is no exemption. **Rule of the next tool call**: at a ★EXPLICIT INVOKE★ the next tool call is that Skill call — no Edit / Write / Bash first. Found late → invoke now with spec + existing diff, record "invoked after N edits".
5. **Standalone entry, fan-out allowed.** Spawn subagents when the split earns its cost (`references/crew.md`). Invoke `neuron-looper-engineering` for every repository edit; construction Stage 3 ★EXPLICIT INVOKE★s `neuron-looper-harness` unless a 🏗 grounding record exists for this slice. Empty-goal bare invoke → Stage 0c + goal panel only. Sibling missing from the host catalog → `Read` local `neuron-looper-*` from the workspace skills root (`repo-map.md`). Harness unavailable or declined → run standalone with no gate removed.
6. **Change ledger + construction report.** From the first edit keep `file + symbol | type | logic now | spec item`; the full ledger is shown before any long run and beside the verdict. Stage 3 always ends with a prose construction report (receipt · ledger · problems → root cause → resolution · workarounds/scars · Gate 1 evidence), opened by the status flow.
7. **The next-item handoff uses the question-panel tool, never prose bullets** — one question, recommended option first, each option names its precondition; one actionable item → say so and start it. In crew mode the authorization card stands in for the between-slice panel (crew.md). Before the panel: write the question as a row in the spec's `⏳ 待你决定` table; every invocation runs Stage 0c (requirement review + professional feedback + memory recap) first; after a long stage, recap in plain words first.

**Session memory comes only from the working spec (v39).** A new session is a new start: never read prior chat transcripts and never query the session database (the session database or chat exports) to rebuild context. Memory lives in the spec's status head, `⏳` queue, standing-decision list, grounding records, Gate 2 records and annotations. If the spec is missing it, ask the user or mark the evidence missing — chat history is not engineering evidence. **Handoff write-back**: before pausing or switching models, record in the spec head / an annotation the uncommitted files and their state (does it compile / do tests pass), the key measurements, and the next-step precondition; if it cannot be written down, record a handoff defect.

**Stage reference hint**: when spec writes are authorized, maintain the state-head `阶段` marker on phase entry and exit (`brainstorm` / `spec` / `engineering` / `testify` / `gates` / `ship` / `close`; `阶段规则` is a legacy alias; mapping and next artifact: `references/spec-control-detail.md` § Phase → next action). A missing or ambiguous marker never authorizes guessing. The OpenCode hint names a reference, not its contents or a completed read; verify the phase and read the applicable rule explicitly.

**Process narration (v49).** The user only ever sees your text — reasoning and tool calls render as nothing. After each evidence bundle (one read-table item, one batch sweep, one probe, one fix attempt), and never more than ~10 tool calls apart, write one or two plain lines: what you found / where you are / what is next. A decision panel marks a fork and never substitutes for progress reports; 20+ silent calls is an incident, not efficiency. A construction-lane `[checkpoint N]` reply counts as narration; the discussion and management lanes have no checkpoint, so the floor applies there by default. Full text: `references/disciplines.md` § Process narration. **Structure gets a picture (v64).** When a turn explains a path, a root cause, two competing options, a state machine or a UI change, Read `neuron-looper-core/references/diagram.md` first and point at the figure in two to four lines: prose-only topology makes the user rebuild the graph, and the two of you then argue about different pictures.

<slot: per-project disciplines 8+, appended after 7 — never renumber 0–7.>

## Lane switch (after Gate -1, before anything else)

**Total function (v38)**: every invocation lands in exactly one of **management / discussion / construction**. There is no fourth lane and no mode question panel; ambiguous input falls back to discussion.

| Order | Signal | Lane |
|---|---|---|
| 1 | The invocation's first line carries `[manager-tick]` (a `neuron-looper-manager` scheduled tick) | **Management** — control plane only: status read, triage, dispatch, inbox write-back, report; no product code, no design decision, no harness / engineering invocation |
| 2 | Spec status "施工中" **and** it carries a 【current workable item】 **and** the user's wording this round is not exploratory (I'd like / should we / worth it / options / discuss / brainstorm) | **Construction** |
| 3 | Everything else — 讨论中 / 暂停 / 已收口 / 搁置 / no working spec / conflicting signals | **Discussion** — writes no code |

- `暂停 / 已收口 / 搁置` are statuses, not lanes; they all enter through discussion. `暂停` means the discussion lane is paused, and resuming continues in discussion.
- "go / take over / continue" with a spec that is not `施工中`, or without a workable item, is **discussion**: complete Gate 0 / the slice spec first; write no code.
- A new slice (S<n+1>) added to a `施工中` spec is a new **discussion**: it needs its own Gate 0 conclusion + `goal-card` + `gate1-verdict` before a "start building" option; the previous slice's Gate 0 or a one-word "go with A" does not count.
- Exploratory wording always wins discussion, even when the spec says `施工中`.
- **Gear mode** (`neuron-looper-harness/references/gear-mode.md`): 【自动档】/[auto] / 【手动档】/[manual] / unset→手动档. Under **自动档**, a workable plan (施工中 + current workable item, or unchecked `▶ 开发计划` rows) + non-exploratory wording → **construction** and **skip Gate 0 brainstorm完善**; auto-accept recommended Gate 1 / diagram / next-item / 改动汇报 panels while still writing every gate artifact; one closing status-flow report. Still ask on Contradiction Interrupt, diagnosis cap, empty goal with no demand, or irreversible/live-interrupt without a standing decision.
- A scheduled tick whose task itself needs design or construction dispatches a normal milestone invocation (peer / subagent) instead of doing it inline; rules live in `neuron-looper-manager/references/management-lane.md`.
- **Diagnosis cap**: seven rounds on the same blocker without a decisive result → stop, write a blocker card into `⏳`, ask the user; never start round eight (full text in `references/disciplines.md`).

The only skip token for harness at Stage 3 is a `🏗 奠基记录` line for **this slice** in the working spec.

## Instance contract (moved verbatim from SKILL.md)

- `<inst>` = `<prefix>-looper-milestone/` beside this skill under the same skills root. Its `SKILL.md` (≤60 lines) names the prefix, the domain brainstorm / smoke / testcase skills and the project files; `references/project.md` holds `json looper-project` (`auto_push`, `agent_runtime`, `core_min`, optional `forge`, `commands`, `batch_regression`, `evidence_max_mb`).
- Core version is the `(vNN)` in this file's title. `core_min` above it, or this file missing → the instance stops and reports; never run from memory.
- Project facts (case law, repo map, toolchain, error checklist, entry pack, diagrams) live only in `<inst>/references/`; core text stays generic.

## Stage chain (details live in the file the table above routes to)

**Brackets [x] = on entering that block, the next tool call is `Read references/x.md`** (skip if read in this session after the last compaction), then do the line's work — ★EXPLICIT INVOKE★ included.

```
Genome   entry seed: Read <prefix>.genome.md (fallback terms.md) before the working spec   [spec-control]
Stage 0   patrol scan = 2 rows per spec (状态 / 下一步); load resume blocks and relevant history; home-coming check [spec-control]
LOCK      advisory spec lock: acquire this session's claim at Stage 0, release at close / wrap
          (optional neuron-looper-harness/scripts/spec-lock.py; the OpenCode entry pack reads it) [spec-control]
Stage 0a  loading guard (forensic/security line): grep resume blocks, paraphrase never dump      [spec-control]
Stage 0b  spec calibration — first invocation of a session only                                   [spec-control]
Gate -1   live / tombstone / dead audit + veto records → iron rule / lead                         [spec-control]
Stage 0c  requirement review + handoff recap — every invocation: rebuild the board from evidence → professional feedback → memory recap → next-step confirmation [spec-control]
Stage 0d  gene scan — first invocation of a session: past specs → candidate concepts → ask the user one by one [spec-control]
MODE      lane switch (v38 total function: management / discussion / construction; fallback discussion)
CREW      an execution style, not a lane: the user asks for multi-agent work this round →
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
Stage 3   run the skip-credential grep first; no record for this slice → ★EXPLICIT INVOKE★ neuron-looper-harness; record present → ★EXPLICIT INVOKE★ neuron-looper-engineering
          · goal-anchored (v33): harness scope = this slice's unticked ▶ 开发计划 rows + their short/mid goal; design-level problem → back to discussion, reopen goal checklist items [build]
REPORT    construction report (discipline 6), carrying the slice-exit checklist verbatim (status-report §3, ending with ⑤: 已完成 x/y≈p%（剩 n 项）· 下一步)
Gate 1    compile + full unit tests                                                              [gates]
Gate 2    ★EXPLICIT INVOKE★ neuron-looper-testify (tier + plan card) → ★EXPLICIT INVOKE★ <domain smoke skill> (next call after the card), every slice;
          self-runs never close it; ends with a `gate2-record` block self-checked against gate-contracts (all four cards), regression routed by changed symbols  [gates]
          · slice-exit iron rule (every slice, goal-loop auto-advance included): smoke + build/deploy green → the next action is
            the slice-exit checklist (testify · smoke · deploy · independent review · plan · ⑤), copied verbatim into the slice record
            and the report, before the next slice; unit tests never substitute; code: current review receipt or `未评审`
          · a path this slice verified that will be repeated (or a fixed bug's reproduction) → ★EXPLICIT INVOKE★ `<prefix>-testcase` in the same round; absent instance → route to neuron-looper-initialize, never a one-off script
Gate 3    domain verdict by gear; long run → plan + ledger + sign-off first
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

### Stage chain — condensed form (moved verbatim from SKILL.md; one line per block; brackets = the core reference to read)

```
Stage 0–0c  patrol (2 rows/spec) · lock · loading guard · calibration · Gate -1 · requirement review  [spec-control]
MODE        lane switch; ambiguous → discussion; a new slice in a 施工中 spec is a new discussion (needs this slice's own Gate 0 result + `goal-card` + `gate1-verdict` before 开工)
discussion  PM (fuzzy idea) → Gate 0 ★<prefix>-brainstorm → ▶ 目标与进度 → handoff panel (build only when the gate holds)  [discussion]
construct   Gate 0' → slice spec ≤1000 chars → git pull + baseline → Stage 3 ★harness / ★engineering → report  [build]
gates       Gate 1 compile + units → Gate 2 ★testify → ★smoke → gate2-record → slice-exit checklist → Gate 3 verdict  [gates]
ship        Stage 5 SHIP (full push per auto_push) → cadence → Stage 6–8 write-back → close / wrap → Stage 9 report  [ship]
```

## When to stop and ask the user

**Crew mode (inside a crew.md authorization card)**: interrupt only for rule / design / must-choose; items below of those kinds still stop the loop, the rest (which item is next, a run within the card's duration) do not.

Large corpus drift; calibration invalidates the planned slice; veto trial says "need premise"; a verdict red for design reasons; baseline sample too thin; the same red survives 3 different fixes; anything touching a user-pinned philosophy; any new mechanism-level idea; any run longer than <ignition threshold>; a 💸 row past the forced re-review threshold.

## Domain error checklist (rules only — the incidents behind them live in `references/case-law.md`)

<slot: 2–3 seed rules, each stated so it stays true for a reader who has never seen this codebase; write-back grows the rest.>

§ case law → `references/case-law.md`
