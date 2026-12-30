---
name: neuron-looper-brainstorm
description: Generic "should we change this, and what" decision method for every <prefix>-brainstorm instance — the discussion-lane Gate 0 of a <prefix>-looper-milestone. Six questions, external feasibility, three-layer goals with a start gate, veto format, cost model, output contract. Loaded by a project's <prefix>-brainstorm, which adds only its domain lens. Produces decisions and spec sections, never code.
---

# Neuron Looper Brainstorm (v78)

Purpose: turn "I want to change X" into falsifiable spec sections and a go / keep-discussing / shelve choice — before any code. Instances (`<prefix>-brainstorm`) add only their domain lens (`references/project-lens.md`: six-question examples, veto table §4, domain cost line). On entry write `阶段: brainstorm`; "go" hands over with `阶段: spec`. A spec whose `阶段` is missing or unknown restarts here. A `paradigm` slice leaves a `brainstorm✓@<coordinate>` receipt.

| Moment | Do |
|---|---|
| A design idea arrives | classify path (probe / bounded / architecture), read repo state; unless it is a probe, answer the six questions (§2) from the repo while writing a ≤1000-char draft in chat (architecture path: also into the working spec) using engineering Stage 1 fields (`neuron-looper-engineering/references/stages.md`: goal · observable done-condition · layer · non-goals) — each done-condition names its verification method (a test, a command or an observation); a `veto` or `needs-premise` stops there (no grilling); open decisions are written as `⏳ 待你决定` rows in the working spec (create it if needed) with a recommended default, then grill only those (§2c) |
| Direction depends on external facts | §2a feasibility card + reuse-vs-new comparison → ask once |
| Verdict "keep" | build three-layer goals + checklists (§2b); ask the smallest unchecked short-term item |
| Start gate met | deliver architecture diagram + development plan, then offer 开干 |
| Multi-round campaign ordered in discussion | enable `Multi-round campaign: on`, write `R0` into the optional round ledger; later departures append a non-counting `replan` event row (`references/goals-and-plan.md` § Round order and replanning) |
| Spec exhausted (after formal `close` succeeds) | take verified deferred items as next-goal candidates (with a "Do not start now" option, never writing `⏳` into the closed spec) and run a brainstorm once the user chooses (`neuron-looper-harness/references/round-convergence.md` §6) |

Fatal rules: ① No code before the user says yes. ② Any unanswered six-question item stops the proposal. ③ "开干" only when the start gate (§2b) holds. ④ A veto needs this-round live evidence. ⑤ Gate 0 carries the brainstorm-loaded receipt (else `brainstorm✗`). ⑥ No coined terms, and the model never adds one itself: settled concepts are rows of `<prefix>-looper-milestone/references/<prefix>.genome.md` (fallback `terms.md`; the project genome / entry seed), admitted only by asking the user (name · definition · parent · category) and cited in human-facing text by the plain name only (never a bare ID); 开干 needs `term-gate: PASS` (`neuron-looper-core/references/term-pointers.md`).
Before acting, batch all triggered independent reads in one call, heading first (`neuron-looper-harness/references/read-budget.md` §3).

| Moment | Read |
|---|---|
| Session entry, before the working spec (once per session) | `<prefix>-looper-milestone/references/<prefix>.genome.md` (fallback `terms.md`; rules: `neuron-looper-core/references/term-pointers.md`). Refresh per `neuron-looper-harness/references/read-budget.md` §3. |
| Fuzzy intent / high-stakes design needing relentless decision-tree alignment | `references/grill-protocol.md` |
| Goal checklist, progress table, start-gate excuses, development-plan template | `references/goals-and-plan.md` |
| Before asking questions or summarizing the spec (§6 briefing) · veto, case table, cost model, output contract, anti-patterns | `references/veto-cost-output.md` |
| Writing the spec's Terms & Definitions section · a term is new or changes · term-pointer gate before 开干 | `neuron-looper-core/references/term-pointers.md` §1–§3, §7 |
| Domain examples, project veto rows, domain cost line | `<prefix>-brainstorm/references/project-lens.md` |
| Talking to the user | `neuron-looper-harness/references/discussion-protocol.md` |
| External facts | `neuron-looper-harness/references/web-research.md` |
| Wording scan before a handoff panel | `neuron-looper-harness/references/wording.md` |

## 0. Position

It is the discussion-lane Gate 0 of `<prefix>-looper-milestone`: six questions + veto + kept proposal. It is not implementation, not a probe patch, not a replacement for harness courts or engineering. Default move is "first price the cost of not changing" (a 💸 ledger row), not "default: don't change". Never pass the six questions from memory: their value is the coordinate-bearing veto table.

## 1. Conversation discipline

1. Classify the path aloud: probe (one answer) / bounded (change one existing flow) / architecture (new subsystem, changed shared interface). Unsure → heavier; hidden complexity only upgrades.
2. Read repository state first (files, recent commits, the working spec, existing domain skills — clues, re-verify in code).
3. Speak per the discussion protocol: ① found (plain words + figure) → ② recommend (+ 1–2 alternatives) → ③ one question with consequences → ④ echo. Six questions / veto / 💸 ledger are internal checks. Option cards (答题卡) before any picker: the recommended option is first, tagged `（推荐）`, with a one-sentence plain-language reason in the card or immediately before the panel; if none is recommendable, write `本次不做推荐，因为 <一句话>` and do not invent a tag (`neuron-looper-harness/references/discussion-protocol.md` §2c). For any frontend or user-visible surface requirement, invoke `Skill(neuron-looper-pm)` to produce and show 2–3 prototype stills before asking about the UI, locking the spec or requesting final sign-off. Never offer undefined codes (A/B/C, P1–P3) as options — plain-words names, definitions and an inline diagram first.
4. Hard gate: no code before the user's "yes".
5. Bounded path → a short design in chat; architecture path → the working spec (§6).

External facts: research per web-research; label `[EXT]` + source/version/date into the spec's `## 外部资料` table; they never override code facts — conflicts go to Contradiction Interrupt.

**Requirement vs genome (discussion lane).** When a user or requirement description in discussion contradicts an existing row of `<inst>/references/<prefix>.genome.md` (fallback `terms.md`) — its definition, decision method, threshold or parent invariant — pause and proactively ask the user, in plain words by term name, to choose: ① update the genome row (`neuron-looper-core/references/term-pointers.md` §5 change discipline), or ② adjust the requirement wording / scope to stay aligned with the genome. Never resolve the conflict silently and never proceed before the user decides.

## 2. Six questions (domain examples in the instance lens)

| # | Question |
|---|---|
| ① | Real defect, or a natural property of the medium? |
| ② | Is the signal right (a field only this mechanism advances; "restart fixed it" is not a signal)? |
| ③ | Can it close on a native unit (rounds, ms, counts, bytes)? No unit → no project. |
| ④ | Skipping a step, or duplicating an existing criterion / mechanism? New magic constants = alchemy. |
| ⑤ | Has the user seen and accepted the core quantity? |
| ⑥ | What does not changing cost, and where is it recorded (💸 ledger: topic / symptom / loss metric / first date)? |

Any unanswerable item: stop and answer it. Exits: veto / keep (into spec) / needs-premise (ask, ≤ 2 questions).

## 2a. External feasibility (ask after searching)

Feasibility card (can / cannot / conditional · prerequisites · verified / inferred / unknown) → comparison of ≥ 2 directions (reuse existing vs new mechanism; columns 方向 · 复用的现有能力 · 新增机制 · 前提 · 代价 · 可逆) → ask once; answer into `★ 用户既有决定清单`. Unconfirmed → Gate 0 is "needs-premise", never "keep".

## 2b. Three-layer goals and the start gate

Short / mid / long goals in the spec head `## ▶ 目标与进度`, each with a 10-item checklist (10 % each; ★ hard items 3 方案选定 · 4 落地位置 · 5 待决清零). Each round asks the smallest unchecked short-term item. "开干" appears only when: all three goals confirmed, short-term ≥ 90 %, all ★ items checked; otherwise the panel is 继续讨论 (下一问: 第 N 项) / 搁置. The core HANDOFF's conditional items (spec review, diagnosis verdict, live-mechanism change sheet) also apply. Then deliver the architecture diagram + `## ▶ 开发计划` before offering 开干. Details: `references/goals-and-plan.md`.

## 2c. Grill-Me interview (decision-tree alignment)

When intent or tradeoffs are fuzzy (or on `architecture` path), run relentless one-branch-at-a-time interviewing (`references/grill-protocol.md`): answer every factual question from the repo first; walk upstream dependencies one branch per turn; put the recommended option first, tagged `（推荐）`, with a one-sentence reason (or `本次不做推荐，因为 …` if none is recommendable); probe unstated assumptions and contradictions; stop only when every load-bearing branch is `已决 / 代码实证 / 延后` and emit a 1-screen **共享认知回执** into `§2b`.

## 3–7. Veto, cost, output, exits

Veto = `动的风险 X (本轮现场证据) > 不动的代价 Y (💸 台账第 N 行)`; history-only votes are invalid. Cost model: benefit · one-time cost · ongoing cost (+ the instance's domain line). Output contract and anti-patterns: `references/veto-cost-output.md`.

Diagnosis cap: 7 rounds per blocker, 3rd root-cause pivot → blocker card (core rule ④). Exit (开干 / 搁置): close self-check (`neuron-looper-harness/references/work-kinds.md` §3 item 1; problem → ask with situation · difficulty · directions; clean → one `self-check: clean` line in the exit confirmation), then the workspace git sweep per `neuron-looper-harness/references/git-report.md`.
