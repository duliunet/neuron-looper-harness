# Harness orchestration

Use the harness SKILL.md stage and trigger tables. For enforcement see `iron-rules.md`, for narration `working-aloud.md`, for scope and cache rules `read-budget.md`.

## Entry contract — invoke = Stage 0 (not the whole pipeline)

**What "entry" means here.** Invoking this skill (bare slash, Skill tool, or a milestone's construction-lane Stage 3 hand-off) **always lands at Stage 0**: write or confirm the `goal-card` in the working spec head before any grounding, court, or engineering call. Entry is Stage 0, not Gate 1, not Stage 1, and never a silent full run.

**Empty-goal bare invoke.** No working spec, no named goal, and no milestone hand-off that already carries a goal / `▶ 目标与进度` slice: do only Stage 0 patrol (two rows per spec when a prefix is known) → surface the 在办 head → ask **one** goal question (question panel) → write the `goal-card`. Do **not** preload the full read-on-entry table, do **not** invoke bg-memory, do **not** convene a court, and do **not** call engineering until Gate 1 is confirmed and Gate 2 (when implementation work exists) has its markers.

**Milestone relationship (unchanged ownership).** Every `<prefix>-looper-milestone` ★EXPLICIT INVOKE★s this skill as construction-lane Stage 3 unless core build.md authorizes direct engineering. Product milestone text is owned by `neuron-looper-initialize` generate/upgrade — this harness never hand-edits a generated `*-looper-milestone` instance to "fix" process law. Sibling `neuron-looper-*` skills resolve from the workspace skills root (`repo-map.md` when present); never a differently named cloud/vendor twin.

**Contracts kept.** The five-layer gate cards (`goal-card` · `gate1` · `gate2` · `gate2-record` + human confirmations) stay mandatory; this entry split only stops the loop from skipping Stage 0.

**Doc drift check (optional, read-only).** If a repo path is known for this invoke: after the `goal-card` exists, grep the backticked symbols and file paths in `docs/` and top-level README/ARCH notes against the repo (skip on empty-goal bare invoke with no repo). On a miss: alert the user and hang a row on `gate1.pending` with `status: open` — never auto-edit docs or code.

## Trigger semantics (which words fire this skill, and which must not)

This skill is **manually invoked**; its description carries no keyword list on purpose. When judging whether a request is harness-shaped, match the *situation*, not the word:

| Situation | Court | Guard |
|---|---|---|
| Two authoritative sources contradict each other **on a checkable fact** (spec vs backtest, note vs code, doc vs measurement) | Contradiction Interrupt → auto-convene Verification court | Only when both sides are checkable. "The numbers look bad" is not a contradiction; a failed expectation with no conflicting source is an investigation, not a court. |
| A diagnosis or conclusion needs adversarial testing | Verification court (`neuron-looper-crew/references/debate.md`) | Requires ground truth. Taste disputes go to the Design court. |
| The existing mechanism is not understood well enough to judge | Comprehension court | Grounding may settle it first; do not convene to compensate for not reading the code. |
| A new feature or design choice needs vetting | Design court | Only when the choice is genuinely forked; a settled requirement needs no court. |

Words that do **not** fire this skill on their own:

- **`review`** — code review, issue triage and user acceptance are not courts. Match the object: a design fork = Design court; a disputed diagnosis = Verification court; everything else = the ordinary path.
- **`council`** — a project-specific review ritual (some projects use the term). It is evidence that a court happened there, not a trigger for every project.
- A domain term for self-trade or internal netting never convenes debate. Look for cross-examination or conflicting explanations.
- A spec/backtest dispute requires an actual backtest and conflicting checkable evidence.

## Deliverable contract

User-facing outputs are fixed-format — the panorama file, the Verdict, the ≤1000-char engineering spec, and at close the spec's `▶ 结论记录` — never a wall of text. At **any** stage, two authoritative sources contradicting each other on a checkable fact freeze the pipeline → Contradiction Interrupt.

## Recovery across stages

Use the working spec as the task-state source, not a parallel state file. On a new session or after compaction, recover the goal, current slice, decisions, outstanding checks and next action from its resume blocks; read the governing reference for the stage before acting. Re-read it when its details are unavailable or it has changed; a previously invoked skill is not proof its instructions remain in context. A missing, ambiguous or truncated spec is not a green light: locate and read the correct spec, or ask if it cannot be identified. References are instructions, not an execution barrier; verify outcomes against evidence before claiming completion.

**Stage reference hint**: when working-spec writes are authorized, maintain exactly one state-head `阶段` marker on phase entry and exit: `brainstorm` = Gate 0 · `spec` = Gate 0′ / slice spec · `engineering` = Stage 3 · `testify` = change green, Gate 2 verification due · `gates` = smoke green, `gate2-record` + Gate 3 verdict due · `ship` = `gate3` pass (or the docs / config / tweak shortcut), delivery due · `close` = conclusion record + closed. `阶段规则` is a legacy alias; `entry` / `discussion` / `build` normalize to `spec` / `brainstorm` / `engineering`. Verify the current stage directly. For missing, stale, conflicting or unknown markers, set `阶段: brainstorm` and restart in the discussion lane (`receipt-check.py --phase` warns). A hint is not the reference contents or evidence it was read. Never edit a spec solely to add a marker in a read-only task.

## Stages — orchestration boundaries

- Confirm observable `目标 · 完成标准 · 类型 · 不做` (create `spec-<date>-<topic>.md` if needed). The milestone's `▶ 目标与进度` supplies scope. Only the user changes the goal.
- Gate 1 follows live grounding. Before offering a fix plan require this slice's goal-card, gate1 and milestone Gate 0 conclusion. Otherwise fill the gaps or offer only “fill X first”. Quote any prior authorization in its card. Auto answers only routine choices under `gear-mode.md`.
- For a ruled court: include return contracts in prompts, collect independent answers, cross-review once using each original sessionID (no re-spawn), relay verbatim, synthesize and close in ≤10 plain lines. No implementation → deliver Verdict/panorama, record and stop.
- Split mixed work by kind. Unknown → ask. Apply `work-kinds.md` §2 do/verify rows on the main thread for non-repository work. For any repo edit follow `gate2-handoff.md` including crew exceptions, card read-back and the next-call rule. Engineering's correction windows are sign-off and its verbatim exit report. Relay the JSON block beside the grounding record, never infer it from prose.
- Done-criteria met or user stops → record result or shelve per `work-kinds.md` §3. Keep handoff distinct from closure. With advisory locking, prune before Stage 0 acquire, release at close/wrap and verify own release at every exit (core `spec-control-detail.md` § Session spec lock).
- Forge/MR/CI integration is optional. Keep local coordinates, script results and spec evidence usable alone. Missing/unreadable forge never blocks. Apply returned blocking statuses in `gate-contracts-detail.md` § Close self-check. Verify actual evidence independently of checklist ticks.
