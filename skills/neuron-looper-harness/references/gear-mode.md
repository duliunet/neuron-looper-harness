# Gear mode — 【自动档】 / 【手动档】

> **Read when**: the user message (or the working spec's state head / standing-decisions) names a gear; on every harness / milestone entry before Gate 0 or the first question panel; when unsure whether to ask. Matching accepts every alias in `neuron-looper-core/references/language.md`; write the state-head `节奏` line in the user's current language.

## Detection (once per invoke)

| Signal in the user turn or `standing-decisions` | Gear |
|---|---|
| `【自动档】` · `自动档` · `[auto]` · `auto` · `auto gear` · `auto-mode` · `gear=auto` | **自动档** |
| `【手动档】` · `手动档` · `[manual]` · `manual` · `manual gear` · `manual-mode` · `gear=manual` | **手动档** |
| Neither (and no prior gear recorded for this working spec) | **手动档** (default) |

Write the resolved gear into the working spec's standing-decisions (one dated line) and the state head (`节奏: 自动档|手动档` — not `gear:`, which is the construction gear parameter tuning / pure refactor / paradigm rewrite / wrap-up, nor `change_tier`) on first detection. Later turns inherit that line until the user names the other gear. A mid-flight switch applies from the next slice boundary (finish the current slice under the old gear).

## 手动档 (default — current behaviour)

- Discussion / new-slice / incomplete spec → Gate 0 ★EXPLICIT INVOKE★ `<prefix>-brainstorm` (or `neuron-looper-brainstorm`) to refine the spec before construction.
- Every discussion / gate / next-item turn follows `references/discussion-protocol.md` (found → recommend → one question → echo).
- After each construction slice exit: status flow + slice-exit checklist **and** a short summary with one recommended next focus or a question panel (same as today).
- Core ⑦ diagram confirmation and Gate 1 user confirm wait for an explicit yes.
- **Multi-round campaign** (`references/status-report.md` §5): every round exit posts the round-end closing block before the next-item panel, including the campaign completion (with denominator and excluded scope) and the estimated remaining rounds with its basis; the user asks about remaining rounds → always answer. Apply the stall check (§5.4): remaining rounds unchanged for 2 consecutive rounds, or completion rising while remaining rounds stay the same → name the newly exposed scope, then re-estimate or ask the user whether to close or change direction. End with the recommended continuation prompt (§5.6), or the exhausted-spec brainstorm invitation (§5.7) when nothing is left.

## 自动档 (minimal ask · full harness by spec order · one closing report)

Intent: the user already trusts the ordered plan in the working spec; run the whole harness pipeline with as few chat questions as possible, then deliver one summary report.

### Do

1. **Follow the working spec's order** (`▶ 开发计划` / requirement rows / done-criteria). For each unfinished item: Stage 0 goal-card (if missing) → ground · Gate 1 → (court only if ruled) → Gate 2 · engineering · applicable testify and smoke checks · slice-exit checklist · applicable Gate 3 verdict → next item. No reordering for preference.
2. **Skip the brainstorm refinement** when the working spec already has a current workable item (or an ordered plan with unchecked rows). Do **not** open Gate 0 discussion to expand scope.
3. Keep every required card, confirmation record, independent review and evidence. Core back-end algorithms, framework base and uncertainty always require full harness and mandatory fresh-session independent review. Prior grounding never waives either. Otherwise default to harness. Direct engineering requires an eligible tweak or the user's explicit request for engineering (work-kinds.md §2b.1).
4. Auto-answer routine choices only (Gate 1, plan confirmation, next item, ordinary review directions). Record the recommendation with `节奏=自动档 assumed`. Always choose review. Fix routine in-scope ordinary findings and record evidence. Never decide core review findings for the user. After verification, required reviews and green tests, report the change and commit and push autonomously without a separate approval pause. Framework core changes, going live or production deployment, and destructive Git operations require explicit user approval before acting.
5. **Per-slice chat**: write the slice record + checklist into the **spec**; in chat, at most a one-line progress tick (`S<n> 绿 · 下一步 <item>`). No per-slice summary panel, no recommend/ask panel, no "keep discussing".
5b. **Remaining estimate before auto-continuing**: whenever 自动档 moves on to the next slice without asking the user, first print one 【剩余估算】 / [remaining estimate] block, then continue. The block states: the number of slices still open; their ids and names (from `▶ 开发计划` / the spec order); and a rough estimate of the remaining effort or time, with the basis (e.g. slices done so far × average time per slice). It adds one Alignment line (`references/status-report.md` §2b). Keep it to a few lines; never skip it because the estimate is rough — say "rough" instead. It is a report, not a question: do not wait for an answer. In a multi-round campaign it also carries the campaign completion and the estimated remaining rounds, and the stall check (§5.4) applies. If a problem or confusion point needs the user, stop and ask instead of continuing.
6. **Closing only**: when every plan row is done (or a fatal blocker stops the run), emit one full status-flow report (`references/status-report.md` ①–⑤) covering all slices, leftovers, git sweep, open `👀 人工复看` lines, and `待回归` rows from `docs/<prefix>/👀-batch-regression.md` (`references/batch-regression.md`).

### Still stop and ask (even in 自动档)

- Empty goal and no recoverable demand text → one goal question (Stage 0).
- Contradiction Interrupt / two sources disagree on a checkable fact.
- Diagnosis cap (7 rounds / 3rd root-cause pivot) → blocker card.
- The close self-check found a problem (`references/work-kinds.md` §3).
- Any core, framework base or uncertain review finding requiring a user decision. Ask before acting on those findings. Also stop on changes to design or scope.
- Framework core edits, production deployment or going live, and destructive Git operations. Auto never supplies red-line approval.
- Irreversible or live-interrupting step with no standing decision (production cutover, data delete, force-push, paid action).
- No usable working spec and the demand is too thin to invent a plan without guessing product intent → one clarifying question, then build the minimal goal-card and continue (still no full brainstorm loop).

### Must not

- Invent requirements or reorder the plan to "improve" it.
- Skip required independent review, smoke or version bump rules, or waive a core review.
- Treat "go ahead" as waiving a missing gate card (fatal ② still holds).
- Fall back to 手动档 mid-slice just because a soft doubt appeared — log the doubt into the spec and continue, or hit a "still stop" bullet above.

## Interaction with other files

| File | Effect under 自动档 |
|---|---|
| `discussion-protocol.md` | Not used for routine gate / next-item panels; still used if a "still stop and ask" bullet fires. |
| `working-aloud.md` | Moves 1–5, 7–9 hold; move 6/10 panels only on "still stop" bullets; no per-slice recap panel. |
| `status-report.md` §3 | Checklist still filled into the slice record every exit; chat panel deferred to the closing report. |
| core lane switch | `【自动档】` + workable plan → **construction** even if wording is brief ("继续" / bare demand); exploratory words (`讨论` / `brainstorm` / `要不要`) still force discussion. |
| Gate 0 brainstorm | Skipped when workable plan exists; otherwise one clarifying question max, not a six-question ballot. |
