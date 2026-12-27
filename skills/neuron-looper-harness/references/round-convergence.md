# Multi-round campaign convergence (on-demand)

> **Read when**: the working spec has `多轮专项: on` in its state head, carries an active `## ▶ 轮次台账` for the current track while the state head does not say `多轮专项: off`, or the user explicitly advances a campaign round by round ("按建议继续第 N 轮" / discussion lays out a multi-round order). `多轮专项: off` always wins (§1). **Never preload** for single-round slices, ordinary small changes, or eligible `change_tier: tweak` edits.

This file is the single source of truth for multi-round convergence, stall detection, continuation prompts, and formal-close spec exhaustion. Other skills and references point here instead of duplicating rules.

---

## 1. Activation marker, precedence, and R-tier summary

### Precedence
1. **Explicit `off` wins**: state head carries `多轮专项: off` → skip this file completely, even if an older ledger exists (zero token overhead).
2. **Enabled**: state head carries `多轮专项: on` (inside the optional `专项摘要` row), or — with no `多轮专项` marker — an active `## ▶ 轮次台账` exists for the current track.
3. **Unset + user advances by rounds**: when a discussion round lays out a multi-round order or the user asks to advance round by round, enable by adding the state-head `专项摘要` row (`多轮专项: on`) and the initial `## ▶ 轮次台账` row.
4. **Otherwise disabled**: a single-round slice / small change / eligible `change_tier: tweak` with no marker and no active ledger → skip this file completely.

### State-head campaign summary (for Tier R & fast entry)
When enabled, keep one concise row inside `## ▶ 状态头` (template: core `spec-control-detail.md` § Spec state head):

```markdown
| 专项摘要 | <track-id> · 多轮专项: on · <done>/<total> (<固定分母口径>) · 预计剩余 <k> 轮 |
```

Tier R (`progress_file`-only) reports read this row directly without scanning the full ledger or loading this file.

---

## 2. Recoverable round ledger (`## ▶ 轮次台账`)

Sits immediately after `## ▶ 状态头`, append-only (never rewrite or reorder history rows; a correction appends a new row naming the row it corrects). Slice archiving never moves the ledger, the `专项摘要` row or historical gate evidence out of the working spec (`neuron-looper-core/references/spec-control-detail.md` § Keep the working spec light).

```markdown
## ▶ 轮次台账 (可选 · 仅多轮专项启用 · 只追加不改历史)
| 专项 | 轮次 | 行类型 | 本轮范围与关闭项 (含证据坐标) | 未结项编号 | 复验样本/约束与证据坐标 | 搁置/推迟 (用户原话/去向) | 预计剩余轮数 (依据) | 完成度 (固定分母) |
|---|---|---|---|---|---|---|---|---|
| <track> | R0 | 讨论 | 初始排序: R1 … → R2 … (项 A1..Ak) | A1..Ak | <基线样本/指标/约束> | 搁置: <用户原话> | <k> (<依据>) | 0/<k> (<口径> · 不计入: <排除范围>) |
| <track> | R1 | 轮末 | 关闭 A1 (<commit/run>) · A2 仍开放 | A2..Ak | <样本/复验约束 · 坐标> | — | <k1> (<依据>) | 1/<k> (<口径>) |
| <track> | R1·重规划 | 重规划 | 原因: <reason> · 转向 <新重点> | A2..Ak | <沿用或更新的约束> | 推迟: A4 → <去向> | <k1> (<依据>) | 1/<k> (<口径>) |
```

### Row kinds (distinguish round-end vs event rows)
- **`讨论` (`R0`)**: initial discussion-lane ordering, fixed item IDs, fixed initial denominator, baseline verification constraints, and user-shelved items (in the user's own words).
- **`轮末` (`R1`, `R2`, …)**: counts as a completed round. Only `轮末` rows increment the round number and enter stall detection.
- **`重规划` (`R<n>·重规划`)**: event row recording any departure from the initial or prior round order (reason, newly prioritized focus, postponed items, and where each postponed item goes). Does **not** increment the round number. Postponed items remain open until closed, explicitly deferred by the user, or canceled by the user.

### Compaction and new-session recovery (Stage 0 / 0c)
Never blindly read "the last two lines" of the ledger (they may belong to another track or be `重规划` event rows). Instead, **filter by the active `专项` (track ID)** and read:
1. The latest valid `轮末` row for that track (plus any later `重规划` row for that track);
2. All currently open item IDs (`未结项编号`), active re-verification samples/constraints/evidence coordinates, and all deferred/postponed items for that track;
3. The **last 3 valid `轮末` rows' remaining-round estimates** for that track, to deterministically recompute stall detection (§4).

---

## 3. Single `goal-card`, fixed denominator, and round vs slice boundary

### Preserve the single `goal-card` contract
- `references/gate-contracts.md` allows **exactly one `goal-card` per spec**.
- **Never** overwrite the campaign's `goal-card` or append a second `goal-card` for a new round. Keep the spec's one campaign `goal-card` and its original `done_criteria`.
- Each round's narrowed scope goes into the **state head** (`下一步` / `专项摘要`) and the **current slice card** (`gate2` / slice spec), explicitly citing the ledger round ID (`R<n>`).
- **`当前切片` keeps the real slice identity** (the slice the latest Gate 2 opened, `references/gate-contracts.md`). At round end, write the next action into `下一步` only; switch `当前切片` only when the next slice is authorized to start.
- Re-scope the `goal-card` only when the campaign's top-level goal itself genuinely changes (with explicit user approval).

### Fixed denominator and hard-bound residue
- At campaign start (`R0` / `R1`), assign stable acceptance-item IDs (e.g., `A1..Ak` — avoid `T01..T99` so they never collide with genome term IDs checked by `term-gate.py`) and fix the initial denominator `k` plus the excluded scope.
- At every `轮末` exit, account for every in-scope item by ID:
  - `关闭 (<commit / run / metric 证据坐标>)`
  - `仍开放`
  - `用户暂缓 (<用户原话>)`
  - `明确取消 (<原因与用户确认>)`
- Next-round scope **must** draw first from open item IDs (and newly exposed residue tied to them).
- Any newly added scope must state its origin and explicitly log the denominator delta (`分母 k → k+m，原因: …`). Silently swapping denominators or re-baselining to manufacture progress is forbidden.

### Round vs slice boundary and write timing
- **One round may span multiple slices.** Do not append a `轮末` row on intermediate slices.
- Append a `轮末` row **only when the round closes** (round scope finished, blocked, or paused by the user).
- **Write before commit**: update `## ▶ 轮次台账` and `## ▶ 状态头` (`专项摘要` included) **before** the exit commit (`spec✓`), so both land in that commit and never leave uncommitted dirty state.
- **【自动档】**: intermediate slices within a round emit only the short `【剩余估算】` block, carrying `专项完成度` and the estimated remaining rounds, without incrementing the round counter. At round close, the round-end closing block is folded into the 【剩余估算】 block.

---

## 4. Unified stall check

All skills and references share this **one** stall definition (never define an alternate formula elsewhere):

- **Trigger**: for the same track (`专项`), **two consecutive valid `轮末` transitions** (across the last 3 valid `轮末` rows `R(a) → R(b) → R(c)`, excluding `R0` discussion and `重规划` event rows) satisfy `R(b) ≥ R(a)` **and** `R(c) ≥ R(b)` (covers both flat and increasing remaining rounds — e.g. `2 → 2` is only 1 transition so not yet stalled; `2 → 2 → 2` or `2 → 3 → 3` is 2 consecutive non-decreasing transitions and triggers).
- **Action when triggered**:
  - If new scope was genuinely exposed, state exactly what was added and its origin (with explicit denominator delta if applicable), then re-estimate or ask the user to prioritize.
  - If **no new scope** was added, **stop and ask the user** to decide (close, pivot, or run a discriminating breakthrough experiment), in 【自动档】 too — never bypass stall detection by changing the denominator or endlessly re-estimating.

---

## 5. Round-end closing block and recommended continuation prompt

Keep output non-redundant with `references/status-report.md`:
- Status flow `⑤` keeps the single recommended next focus.
- The round-end closing block adds **only** residue delta, fixed-denominator campaign progress, remaining rounds, and deferred/postponed status (do not repeat the full status flow).
- Slice progress (`本轮 x/x，剩 0`) is always separated from campaign progress (`专项完成度`) so a finished slice never reads as a finished campaign.

```
轮末收束 · <track> R<n>
- 项状态变化: 关闭 <ID + 证据坐标> · 仍开放 <IDs> · 新发现残留 <items | 无>
- 搁置/推迟: <用户暂缓原话 · 推迟项及去向 | 无> · 外部阻塞: <blockers | 无>
- 专项完成度: <done>/<total> (<固定分母口径> ≈ <p>% · 不计入: <排除范围>) · 预计剩余轮数: <k> (依据: <basis>) [停滞检查: 正常 | 触发 → <说明>]
```

### Which next action to recommend (five states)
Pick the state before writing any recommended message; never point at an `R<n+1>` that does not exist:
1. **Continue the current round** — the round is not finished (e.g. the turn ran out of context or steps mid-round): recommend resuming the same `R<n>` scope.
2. **Start the next round** — the round closed and open items remain: recommend `R<n+1>` with 1–3 open item IDs.
3. **Unblock** — the round is blocked: recommend the unblocking action, not a continuation.
4. **Run formal close** — no open items remain but formal `close` has not succeeded: recommend the close steps (close self-check, `▶ 结论记录`, `receipt-check.py --phase`), not another round.
5. **Closed** — formal `close` succeeded: no continuation prompt; if the spec is exhausted, the §6 invite, otherwise the closing report and follow-up.

### Recommended continuation prompt (reuses the same 1–3 item next-round scope)
- **Manual gear (`手动档`)**: place right after the closing block and before the next-item question panel (core discipline 7), so the user can copy-paste a scope-bearing reply instead of a bare "继续":

```
推荐下一轮这样发：
按建议继续 <track> <R<n> 续做 | R<n+1>>：范围 <1–3 项未结编号与内容>；复验约束 <样本/指标/基线>；结轮更新台账、固定分母完成度与剩余轮数。
```

- **Auto gear (`【自动档】`)**: omit the copyable chat prompt **only while the same turn keeps working** (the next tool call follows immediately). If this turn ends and returns control to the user for any reason (stop condition, blocker, stall, context or step limit, wrap-up), do **not** omit it: say plainly that this round pauses here and resumes only after the user replies, then give the recommended continuation prompt. Never write "自动继续 / 我会自动接着跑 / 将自动推进下一轮" (or an equivalent) in a message that ends the turn.
- **Paste-and-run**: every recommended continuation prompt (and any recommended reply offered when a turn pauses) is a complete instruction the user can paste unchanged and start at once. Fill in the default next item IDs, the concrete action, and the acceptance criteria. No placeholders (`<…>`), open questions, or "请确认方向 / 你想先做哪个". On a fork, write the single most recommended option into the copyable block; the user can name another direction separately. Only when no safe default exists and the user must decide, ask that decision on its own instead of offering a "continue" prompt the user would have to rewrite.
- **Exceptions**: the 5c exceptions apply here too (`references/gear-mode.md` 5c): closed spec → no continuation message; blocked round → unblocking recommendation; no safe default → ask that decision alone.
- **Manual gear pause**: 手动档 ends the round by design; its closing message likewise never claims automatic continuation (`references/gear-mode.md` 5c).
- **Blocked round**: do **not** emit a continuation prompt; emit an unblocking recommendation instead, written to the same paste-and-run rule when the user can unblock it by replying.
- **Strict preconditions for a bare `"继续"` / `"continue"`**: treat a bare "继续" as adopting the last recommended continuation prompt **only when all four conditions hold**:
  1. Same active track (`专项`);
  2. A recent valid recommended continuation prompt exists;
  3. Premises, baseline, and verification constraints have not changed;
  4. No higher-priority pending decision (`⏳`), blocker, or approval gate is open.
- Adopting the prompt **only locks the next round's scope** (written into state head + slice card citing the round named by the chosen next-action state (`R<n>` when continuing the current round, `R<n+1>` only when starting the next round), never overwriting `goal-card`) — it **never** substitutes for any required approval, court ruling, or gate confirmation. A user reply naming a different scope or correction always wins.

---

## 6. Spec exhausted → next-goal brainstorm invitation (single canonical rule)

**"Spec exhausted" (`本 spec 已耗尽`) is strictly a derived state after formal `close` succeeds** (`状态: 已收口`, `阶段: close`, and `neuron-looper-harness/scripts/receipt-check.py <spec> --phase` passes). An empty plan table alone never triggers exhaustion.

All four conditions must hold simultaneously:
1. Acceptance criteria met (every planned slice and campaign acceptance item closed or explicitly canceled by the user);
2. All applicable gates PASS (`gate3` when required, `self-check: clean`, `receipt-check --phase` green);
3. Zero unresolved blockers and zero open `⏳` decisions;
4. Zero open postponed items from any `重规划` row (only items the user explicitly shelved/deferred do not block).

### Action once derived
- State plainly that the spec is closed and exhausted (`本 spec 已正式收口并耗尽`), and emit **no** continuation prompt.
- List only **verified, still-meaningful** deferred/shelved items as candidate directions for the next goal.
- Ask through the question-panel tool (core discipline 7) with those candidate directions **plus a `暂不启动` ("do not start now") option** and custom input allowed:
  - **Never write a new open `⏳ 待你决定` row into the closed spec** — this invitation is the entry to the **next** goal, not an open item on the closed spec.
  - Do not start the brainstorm, pick a direction, or write code until the user answers.
  - The start prompt below is a template: show it only after the user picks, with the chosen direction filled in (no `<…>` left).

```
Brainstorm 启动 Prompt：
围绕 <候选方向 / 新方向> 做一轮 brainstorm，先定短中长期目标、固定首轮验收项与轮次顺序，不写代码。
```

