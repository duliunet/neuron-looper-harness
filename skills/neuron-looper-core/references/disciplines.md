# Supreme disciplines — full text

> Core reference (`neuron-looper-core/references/disciplines.md`), shared by every `<prefix>-looper-milestone` instance; project parameters live in the instance's `references/project.md` and siblings.  **Read when**: a discipline's applicability is unclear, or when instantiating / auditing the skeleton
> The core router (`neuron-looper-core/SKILL.md`) holds the one-line form of every rule here; this file holds the procedure, templates and the reasons. Never restate a rule from here in the router at full length.

### Supreme disciplines (override everything else)

0. **The shared framework substrate is off-limits without an approved proposal.**
   The framework-substrate repository is the base every consumer project depends
   on: one edit there hits every consumer, and the consumers' gate chains do not
   run this round (skeleton v21). Look for an upper-layer
   alternative first — most needs can be met inside the product repo without
   touching the framework; propose a framework change only when the alternative
   would be clearly worse. The proposal states four things: what changes (file +
   symbol) / why the upper layer cannot solve it / blast radius (grep every
   consumer, other product lines included) / rollback cost — and NOT ONE
   framework line changes before the user signs it off. Two "looks like one
   line" traps are generic to the substrate and travel with the skeleton:
   reflection-registered RPC endpoints with zero in-language callers (a signature change
   compiles clean and breaks silently at runtime) and methods added to base
   structs embedded everywhere. Any in-repo precedent for the upper-layer
   alternative is a slot. The instance names the substrate in the optional
   `framework_repo` field of `references/project.md`. Numbered 0 so it lands in every milestone without
   renumbering disciplines 1–7 or the per-project disciplines appended after 7.
1. **Code is the only source of truth.** Every conclusion in skills, memory, or
   comments is a stale lead, not a fact — verify it in the current code before
   use. Symbols found by grep may be tombstones (comment-only survivors of
   deleted mechanisms); hit-count never proves a mechanism is alive. Same for a dirty working tree: before calling a change "the user's", check its mtime (`stat`) against `git log` and the build/session logs of that time — a generated `main.go` that differs only in its version number is a build side effect.
2. **Deleting code means deleting its comments and updating every skill that
   mentions it — same commit.** A skill corpus that drifts from the repo gets
   amplified into design errors by the next session.
3. **When comments, skills, and the latest spec contradict each other, ask the
   user promptly — never silently pick one.** Three sources disagreeing means at
   least one is stale; feeding the stale one downstream poisons every later
   judgment.
4. **★EXPLICIT INVOKE★ means really call the sibling skill through the Skill
   tool — not "read its doc and hand-roll the commands from memory."** Wherever
   the gate chain marks a sibling skill (smoke via the domain smoke skill, core
   loop via neuron-looper-engineering, arch diagram via neuron-looper-bg-memory),
   enter its full flow through the Skill tool. Hand-rolling skips the skill's
   liveness-probe / cleanup / pitfall steps and mistakes "it ran" for "it was
   verified" — as costly here as the discipline-1 hallucination. When
   instantiating, keep the ★EXPLICIT INVOKE★ markers verbatim and fill the
   `<domain smoke skill>` slot with the project's real smoke skill name.

   **Invocation receipt (v18).** An ★EXPLICIT INVOKE★ is only as real as the
   evidence of it: before any stage writes "engineering green", "smoke green", or
   a grounding record, the loop must be able to point at the Skill-tool call of
   that sibling in *this* round. The receipt is written down — in the grounding
   record (`receipt harness✓ engineering✓`), in the Gate 2 record
   (`receipt testify✓ smoke✓`, v29) and in the construction report
   (discipline 6) — and `✗ not invoked` is an allowed, honest value. The receipt is
   per slice: a sibling invoked for an earlier slice of the same session leaves its
   text in context, which reads like "already done"; it is not — each slice calls again.
   Gate 2 is where this fails most quietly: the smoke recipe is readable, so the loop
   hand-writes it instead of invoking the smoke skill, and a receipt without a
   test column never notices. Highly autonomous
   models fold a sibling's flow into their own context and simply start editing;
   a two-hop chain makes it worse (milestone → harness → engineering: by the
   second hop no trigger word is left to fire on, and the harness's spec sign-off
   reads like permission to code). **Rule of the next tool call**: once the stage
   chain reaches a ★EXPLICIT INVOKE★, the very next tool call is that Skill
   call — no Edit / Write / Bash on the code before it. Discovered late (code
   already edited, no call)? Do not discard the edit: invoke the sibling now with
   the spec plus the existing diff as its starting state and let its test → review
   loop run over it; the receipt records "invoked after N edits" — a scar, not a
   cover-up.
5. **Standalone entry — the milestone is self-sufficient; it never waits for
   `neuron-looper-harness` to have been invoked first.** Any invoke route
   (bare slash, trigger match, or hand-off) enters Stage 0 → lane switch on
   this skill's authority. **Self-sufficient does not mean harness-free**:
   in the construction lane the milestone itself ★EXPLICIT INVOKE★s
   `neuron-looper-harness` at Stage 3 (router "Lane switch"; detail in
   build.md) unless authorized direct entry applies per harness `work-kinds.md` §2b.1. Core back-end algorithms, framework base and uncertainty always require full harness and mandatory fresh-session independent review. Prior grounding never waives either. Otherwise default to harness. Direct engineering requires an eligible tweak or the user's explicit request for engineering (work-kinds.md §2b.1). A missing required invocation blocks advancement.
   **Sibling path (host-agnostic).** ★EXPLICIT INVOKE★ prefers the Skill tool.
   If the host catalog lacks `neuron-looper-*`, the next call must read that skill
   under the workspace skills root
   (`.vscode/skills/neuron-looper-<name>/SKILL.md` or the repo's configured
   skills root in `repo-map.md`). Independent reads may share that call.
   Follow the flow from disk — never a cloud/copy twin, never a hand-rolled paraphrase.
6. **The change ledger and the construction report — a long verdict run never
   swallows the coding narrative.** From Stage 3's first edit, maintain a running change ledger:
   `file + symbol | change type (added / deleted / semantics changed) | what
   the logic now does | which spec item it serves`. The complete ledger MUST be
   reported to the user BEFORE igniting any long verdict run (Gate 3 furnace) —
   the ignition request and the ledger travel on the same screen, so the user
   reviews the code delta while the run burns. The final verdict report
   re-attaches the final ledger beside the numbers: a verdict number whose code
   delta was never shown is unreviewable, and "the run is still going" is never
   a reason to postpone the report.

   **Construction report (v18) — Stage 3 has a mandatory exit report, whether or
   not a long run follows.** Engineering green is a number; the user needs the
   narrative. Before Gate 2, post in prose:
   1. Invocation receipt — which sibling skills were actually invoked this round (harness /
      engineering / the skills engineering routed to), each ✓ or ✗ not invoked
   2. Change ledger — the complete ledger (file + symbol | type | logic now | spec item)
   3. Problems and resolution — `problem | found at (compile / unit test / review / smoke) | root cause | resolution | written back to which skill`,
      one row per red hit during Stage 3; "none" is valid only when the round
      really never went red
   4. Workarounds and scars — anything worked around instead of fixed, out-of-scope findings,
      doubts that linger
   5. Gate 1 evidence — the exact command and its result
   6. Slice-exit checklist (status-report §3) — verbatim, ending with ⑤ `已完成 x/y ≈ p%（剩 n 项）· 下一步 <one item>`
      counted by hand from the synced spec plan ((□+◐)/all); the same block goes into the slice
      record. Iron rule: smoke + build/deploy green → fill it next, never open the next slice or
      report "done" first; code slices carry a current review receipt or say `未评审` + reason
   The pre-ignition ledger above is then a re-attachment of item 2, not its first
   showing. The report is what the user reads while Gate 2 / Gate 3 run; a round
   that goes engineering-green → smoke → verdict with no report in between hands
   the user a verdict about code they never saw change.
7. **The next-item handoff goes through the question-panel tool, never prose.**
   When an item finishes and the loop is about to ask "which one next", the choice
   MUST use the host's structured question interface when available — one question,
   one option per candidate item, each option
   carrying its blocking precondition in the description, and the recommended one
   placed first and marked as such. Prose bullet lists are forbidden **for this
   moment specifically**: a written-out menu buries the actionable choice in a wall
   of status text, forces the user to retype an item name to answer, and silently
   invites the loop to pick for them. The panel makes the decision one click and
   keeps the recommendation honest by forcing it into a ranked option.
   **The finished-work report stays prose** — only the forward-looking choice moves
   into the panel. If exactly one item is actionable and everything else is blocked,
   say so in one line and start it; a single-option panel is noise.

   **Multi-round campaign (round-end closing).** When a campaign spans rounds or the user
   advances by rounds, the finished-work report before the panel ends with the round-end
   closing block, and the ledger gets one appended row; the block ends with the
   recommended continuation prompt, so a bare "继续" can be replaced by a scope-bearing
   reply. When the spec is exhausted (no open slice or round left), no continuation prompt
   and no next-round scope: declare it closed, list deferred and postponed
   items as candidates, and invite a brainstorm for the next goal with its start prompt,
   asked through the question panel like any other choice.
   Rules: `neuron-looper-harness/references/status-report.md` §5.

## Options explained before asking (v72 #15, outside the 0–7 numbering)

**Rule**: no choice question — `question` panel or plain text — until the chat has, for every option: a self-describing plain-words name, then 是什么 · 改了什么 · 代价/风险 · 推荐与否. When the options differ in structure or flow, an option diagram rendered to PNG is embedded inline in the same message first. A coined code (A/B/C, P1–P3, S1–S3, 方案一/二) never appears before its definition and is never the only name of an option. Procedure, template and self-check: `neuron-looper-harness/references/discussion-protocol.md` §2c; drawing: `neuron-looper-core/references/diagram.md` § Option diagram.

**Why**: in a real milestone session the user was asked to pick `P1+P2 / 只做 P2 / P1+P2+P3` and `A / B / C / A+B 合体` with no definitions in the chat, replied "你给我的反馈里并没有p1-p3的具体释义，我该如何理解？", and dismissed the re-asked panel; option images sent to a preview pane went missing. A blind pick is not a decision, and every misunderstood pick costs a rebuild later.

## Live-mechanism change sheet (outside the 0–7 numbering)

**Rule**: before a slice changes or removes a mechanism already promoted to live use (its current behavior was chosen by an earlier recorded verdict or user decision — a case-law / decision-log coordinate exists — and this slice changes that chosen behavior; restoring intended behavior after a bug, or adding behind an off-by-default switch, is not a change — turning such a switch on, or making it default-on, is), the spec carries a change sheet: ① the evidence it was promoted on (verdict / case-law coordinate) ② the live evidence for changing it now (history-only does not count) ③ who carries the risk afterwards and how to switch back. No sheet → the build gate does not hold, and the spec review cannot be skipped (`neuron-looper-harness/references/spec-review.md` §1).

**Why**: a live mechanism was promoted on evidence; changing it on a fresh impression discards that evidence, and one red result judges only its own setup.

## Diagnosis cap (v38, outside the 0–7 numbering)

**Rule**: in the discussion or construction lane, when the same blocker survives **seven rounds** of diagnosis / testing without a decisive result, stop at the end of round seven. Never start round eight. Write a blocker card into `⏳` and ask the user: symptom · what is excluded · current evidence (commands and numbers) · where it is stuck · two or three next options with cost and a recommendation.

**What counts as a round**: one hypothesis + one measurement + one conclusion. Re-testing the same blocker with different parameters, environments or entry points is a new round. A **root-cause pivot** (the claimed mechanism or fix layer changes) counts as a round, and the **3rd pivot** on the same symptom forces the blocker card at once (symptom · each abandoned cause and what falsified it · open fork). An unreproduced root cause or a 2nd pivot makes the next slice a discriminating control-group experiment (`neuron-looper-testify/references/discriminating-experiment.md`). A loop that produces a new decisive fact each round (a compile-fix chain, a narrowing bisect) is not a "no result" diagnosis loop; still report every three rounds what was excluded and what is next.

**Why**: platform-level and intermittent problems make every re-run look different, so an unbounded loop feels like progress while yielding almost no new information; machine time is cheap, the user's decision time is not. The eighth round usually buys nothing and keeps the session and the user's attention occupied.

**Card requirement**: the user must be able to choose without re-reading logs. "Still investigating" without a card does not satisfy this rule.

## Process narration (v49, outside the 0–7 numbering)

**Rule**: the user reads only your prose. Reasoning blocks are not displayed and a tool call is not an explanation, so a turn that emits nothing but reasoning plus tool calls arrives as an empty bubble with a card in it.

- Write one or two plain lines after each evidence bundle — a batch of triggered read-table items finished, a batch sweep returned, a probe answered, a fix attempt ended: what you found / where you are / what is next.
- **Hard floor**: never let ten tool calls pass without a line of text. Twenty silent calls is an incident, not efficiency.
- **A decision panel is not narration.** Asking one question and then grinding for fifty steps still reads as silence: the panel marks a fork, it never reports progress.
- A construction checkpoint counts as narration.
- Write in the user's language, name no tool internals, and never paste raw output as a substitute for a sentence.

**Why**: model families differ widely here. Some narrate every step; others run fifty tool calls without a word, and from the outside that is indistinguishable from an agent that has lost the thread or is doing unrelated work. The user cannot audit a silent run, cannot interrupt it early, and only learns what happened from the final report — which is exactly the report that arrives too late to steer. Autonomy is not silence; the two got conflated because a silent run *looks* productive in the transcript while being invisible to the person paying for it.
