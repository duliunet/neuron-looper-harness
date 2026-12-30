# Milestone Status Flow (single source for every "where are we" report in the looper family)

> **Read when**: closing any design / build / test stage, or the user asks "where are we".
> Lean form; full rules (⑤ counting detail, back-compat, Git block), the reason, and §4 where it sits among other reports: `references/status-report-detail.md`.


Applies to: the exit of every design / build / test milestone — a discussion lane ending in a spec, an engineering loop returning green, a smoke or soak run finishing, a deployment step — and any time the user asks "where are we".
All user-facing text is written in the user's language; this file is English only so it stays shareable.
That language is `user_language` from the milestone's `references/project.md` looper-project block (e.g. `zh-CN`, `en`); when it is absent, use the language of the user's most recent message.


## 1. Five blocks, fixed order

- Every test report opens with the three-part summary defined in `neuron-looper-testify/references/findings.md` (§6), followed by the status flow below. Other reports are unchanged.

```
① State line      one sentence: what is finished, what is not started, whether anything live was affected
② Status table    `item | state` — the things the user cares about staying safe (running services,
                  branches, deployed versions, open decisions); heading says whether they were touched
③ Progress list   (v33: when the spec head has `▶ 开发计划`, this list IS that plan — same numbering, ☑ rows carry their evidence)
                  the milestone's steps as a numbered checklist inside a code block:
                    ✓ n. step — the one number that proves it (count, size, hash, pass rate)
                    □ n. step                        ← note
                  notes go only on: the next step · a step that interrupts something live ·
                  a step that needs the user's go-ahead
④ Git sweep       (state exits per the Git block rule below; a "where are we" / progress reply: only when
                  the user explicitly asks for it — otherwise omit block ④)
                  every git repository within 3 nested levels of the workspace root
                  (procedure: references/git-report.md):
                    scan root · depth · repository count · totals (session commits / pushed / pending / no upstream)
                    repo | branch | HEAD | committed | pushed
                  one row per repository; all clean still reports the count
⑤ Progress + next   (2026-10-31) the working spec's done share and ONE recommended focus:
                    Spec progress: <done>/<total> plan rows ≈ <pct>% (<left> left, <half> ◐) · source <which table>
                    Next focus: <one item> — why it is next (unblocks / risk / cheapest proof)
                    (multi-round campaign, references/round-convergence.md §5: a slice line such as `This round x/x, 0 left` is followed by
                    `Campaign completion: <done>/<total> <denominator> ≈ <p>% · excluded: <excluded scope> · estimated rounds left: <k>`)
```

Worked example (all five blocks): `references/status-report-detail.md` § Example.

## 2. Rules (one-line form; full text `references/status-report-detail.md` §2)

- **⑤ closes every build / test exit and goes verbatim into the slice record** (`## S<n> 记录` / `施工汇报`): `已完成 x/y ≈ p%（剩 n 项，其中 ◐ m）· 下一步 <one item> — <reason>` (English: `Spec progress: x/y … ≈ p% (n left)`); engineering → testify slices write it once, at the testify exit.
- **Count, don't feel**: sync the plan first (tick / add rows done this round) → `done = ☑ / all rows` of `▶ 开发计划` (◐ = not done; no plan → requirement table / done-criteria, name the source); legacy `剩余 x/y` records stay valid.
- **Next focus is exactly one item**; alternatives go to `⏳ 待你决定`; nothing left → `已完成 N/N ≈ 100% — spec closable` (closable is not closed or exhausted: formal `close` still has to succeed, `references/round-convergence.md` §6).
- **Every ✓ carries a number taken this turn**; steps are the milestone's own plan (stable numbering); the table is about safety, not the work; irreversible / live-interrupting steps are `← I ask first`.
- **Gene line** (always, even when nothing changed): block ② carries one line `基因表 | +n · 改 n · 待问 n · 待复核 n` counted from `<inst>/references/<prefix>.genome.md` (fallback `terms.md`); if nothing changed write `基因表 | 无变动 · 待问 n · 待复核 n`.
- **Git block** is mandatory at the discussion-lane exit and the harness exit (`references/git-report.md`): scan root, depth, repository count; `no upstream` is not zero. A "where are we" / progress question (a milestone's reply tier R) never runs the sweep unless the user explicitly asks for git state; it answers from the milestone's `progress_file`.
- **Language, words, length**: write in `user_language` from the first word, plain words, safety table ≤6 rows, progress ≤10 steps; generate from the spec on disk, never memory. Never use a term ID in any of the five blocks — write the plain name.

## 2b. Design + goal alignment (every progress report and every confirmation ask)

Every progress report and every confirmation / approval ask to the user (status flow, slice exit, change report, gate / next-item / start panel, sign-off card, blocker or review question, milestone report tier) carries, right after the state line (or before the question), 2–4 short lines in the user's language:

```
Design     what we are building and how (1–3 lines)
Alignment  serves <goal / requirement> · aligned with the agreed goal | drift: <what changed> | open deviation: <undecided point>
```

- **Never a bare ask**: "proceed to the next step?" / "start?" / "continue?" alone is not allowed; the question follows the Design and Alignment lines.
- Generated from the working spec on disk (goal-card, plan and goals, current approach / plan-confirm), never memory; conclusions only, no essay.
- 【自动档】: the 【剩余估算】 block adds one Alignment line; the one-line progress tick may add Alignment when the approach changed.
- Other skills point here; do not restate the rule.

## 3. Slice-exit checklist

Only non-integrated docs, config or eligible tweaks may record `testify n/a` with a reason and omit milestone multi-node smoke and Gate 3. An existing Gate 3 must pass. Keep the green receipt, actual test results and frontend screenshot with URL verification. For authorized exemptions, record n/a and the reason on the relevant checklist line. Once applicable tests and build / deployment are green, the next action is this close-out — no next slice, no "done". Fill it and copy it verbatim into the slice record and the construction report:

```
切片出口 S<n>
- [ ] report✓    改动汇报 S<n> recorded before commit @<commit> (engineering ship.md)
- [ ] testify✓@<ses_…@HH:MM>   `Skill(neuron-looper-testify)` 调用坐标 · 定档 <T?> · 计划卡 <位置> · 证据档 real 截图 <path> | diagram <path> + <理由> | gap <item·reason·fallback> · `receipt-check.py <spec> --phase` OK
- [ ] smoke✓@<coordinate>     <命令/用例> → <结果数字>
- [ ] screenshot✓ <path> | screenshot N/A <reason>   (mandatory, its own line, never folded into testify; a slice that changed a user-visible surface lists a real-device screenshot path, or `screenshot_gap: <item · reason · fallback>` the user accepts; N/A only when no visible surface changed; a batch report repeats this line once per slice)
- `screenshot` and vision: when the model accepts image input, load each real-device screenshot into the session (Read or attach the image file) so the model has actually viewed it before ticking `screenshot✓`, and post it in the session for the user; only when the model has no vision is recording the path or directory enough, written `screenshot✓ <path> (no-vision)`.
- [ ] build/deploy✓ <产物/环境> @<commit>   (无部署可写 N/A + 原因)
- [ ] review✓    <review 文件路径 | 评审子会话 ses_… | 人工评审人>   (独立 subagent/人, 不得自评; 核心后台算法: 首轮全新会话 fresh: yes + 次轮主线程 main-confirm 收口, 推送前, 不开第三轮)
- [ ] plan✓      ▶ 开发计划 第 <行> 已勾 ☑ @<commit>
- [ ] ⑤ 已完成 <☑数>/<总数> ≈ <p>%（剩 <□+◐数> 项，其中 ◐ <◐数>）· 下一步 <一项> — <理由>
- [ ] receipt✓   review-receipt reviewed <base>..<head> == 最终 head (或仅差 post-review 所记的建议项, 测试已重跑绿) · 必改 n / 应修 n / 建议 n   (代码切片; 无 → 未评审 + 原因; user skip → `not reviewed (user skipped)` + answer coordinate, `neuron-looper-engineering/references/review-brief.md` § Skipping review)
- [ ] distill✓   <n 条 → 去处 | none: 理由>   (docs / config / tweak 免)
- [ ] phase✓     `receipt-check.py <spec> --phase` OK · 状态头 `阶段` 已写为下一阶段
- [ ] spec✓      本片 gate1/gate2/gate2-record 卡在 spec · no_power/red 已成 ⏳ 行 · 状态头已更新 · spec + .active-spec 已 commit @<commit>
- [ ] align✓ OK   `term-gate.py --workspace <ws> --prefix <p> --summary` matches the state head. Any non-OK or absent result blocks exit.
- [ ] supersede✓ `.active-spec` names the current spec · wording this slice changed (or `wording: none`): `grep -lF '<old wording>' <spec-dir>/*.md` lists only closed or replaced specs carrying a `superseded → <row / file §>` banner (active specs are rewritten, not bannered) and the current spec, whose `grep -nF '<old wording>' <current-spec>` hits only its change record
- [ ] leftover✓  遗留项全部落成 ⏳ / 💸 行或 GitLab issue #（不许散文遗留）
- [ ] evidence✓  本片 `docs/` / `runs/` 产出已 commit+push；超阈值/always-large 只进 `MANIFEST.md`（name·size·sha1·再生法）并 gitignore，本体不入库
- [ ] workspace✓ 本片用过 worktree / 本会话 temp 目录 → `workspace-hygiene.py` 已跑：unregistered <n> / dirty <n> / stale <n> / 本会话 tmp <n>，全部进报告或 ⏳（只报告不自动删）；未用 → `workspace: none`
```

- Each `✓` carries evidence taken **this turn**; a missing item gets `✗` plus the reason, and the only allowed status is "缺 X，正在补".
- `screenshot` is its own checklist line because a combined testify line gets dropped in batch and post-compaction reports; `receipt-check.py` scans every slice record (whatever it is called) for it and errors when a frontend path or a `前端 / Frontend / UI` bullet has no screenshot path or gap.
- `supersede` is closed by whoever landed the wording change; the other side only verifies it (a reviewer never edits specs to close it).
- `review` is an independent subagent or a person — never a self-review; for a core back-end algorithm slice round 1 is a fresh session that took no earlier review round, and round 2 is the main thread confirming each finding (`main-confirm`) — no third reviewer round.
- Multi-round campaign (`Multi-round campaign: on` only; `references/round-convergence.md`): when a round closes, update the ledger and state head before the exit commit (`spec✓`), then post the round-end closing block and, per `round-convergence.md` §5–§6, the continuation prompt, the unblocking recommendation (blocked round) or the exhaustion invite (formal `close` succeeded and exhausted); an 【自动档】 turn that keeps working in the same turn omits the copyable prompt.
- Goal-loop and manual advancing follow the same checklist. The checklist is the rule on every runtime; no plugin gate replaces it.
- Self-check before posting: every line above is ticked with a coordinate or carries `✗` + reason; p = round(x/y·100) ±1; for code, the receipt's reviewed head equals the final head (`references/gate-contracts.md` § Review receipt).
- **【自动档】** (`references/gear-mode.md`): still fill this checklist into the slice record every exit; do **not** open a per-slice chat panel — chat gets at most a one-line progress tick, plus the 【剩余估算】 / [remaining estimate] block before each auto-continued next slice (`references/gear-mode.md` 5b); a turn that ends and hands control back to the user never claims automatic continuation and gives a paste-and-run next message (`references/gear-mode.md` 5c); the full ①–⑤ status flow is posted once at the closing report.

## 4. Where it sits relative to other reports

See `references/status-report-detail.md` §4 (always a summary on top, never a replacement for the detailed report).

**Optional report page** — only when a spec has had two review rounds or the user asks: one page (or file) updated in place — conclusion · milestone position + sign-off times · three-layer goals and progress · numbers tables · hypothesis verdict · decision log · review findings and verdicts · open items · plan diagram · next step. Chat gets 2–3 lines + the link; never a new page per update.

## 5. Multi-round campaigns (on-demand)

Single-round slices, ordinary small changes, and eligible `change_tier: tweak` edits skip this section completely.

When the working spec enables `Multi-round campaign: on`, carries an active `## ▶ Round ledger` without a `Multi-round campaign: off` marker (or the user advances round by round), load `references/round-convergence.md` on demand for the single source of truth on: the optional state-head `Campaign summary` row (Tier R readable), recoverable `## ▶ Round ledger`, single `goal-card` + fixed-denominator residue binding, round vs slice boundary, unified stall check, non-redundant round-end closing block & continuation prompt (status flow `⑤` keeps the single recommended next focus), and the formal-close spec-exhaustion brainstorm invitation.
