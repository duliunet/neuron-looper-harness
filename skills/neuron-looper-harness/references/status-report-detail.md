# Milestone Status Flow — detail

> neuron-looper-harness reference. **Read when**: `references/status-report.md` points here; heading first. The lean form (five blocks, rule lines, §3 slice-exit checklist) is `references/status-report.md`.

**Why this exists**: after a long stage the user returns to a wall of logs and has to rebuild the picture themselves. A fixed five-block report answers the questions in one screen: what state are we in, what did we not touch, what is done and what is next, and whether anything still sits uncommitted. The user reads it in seconds and can object before the next step that cannot be undone.

## Example

(generic: bringing a new model backend online next to a live one):

```
State: preparation done; nothing rebuilt or restarted yet, the live service is unaffected.

Live service (untouched)
| item          | state                                   |
|---------------|-----------------------------------------|
| current model | model-A, running 11 h, healthy          |
| gateway       | running, default route A → B → local    |
| memory        | 16 GiB available                        |

New backend progress
  ✓ 1. feasibility + security review
  ✓ 2. weights downloaded, 177 shards, all checksums pass
  ✓ 3. image imported (:2e07), identical to upstream
  □ 4. build derived image with the extra library     ← next, no impact on live
  □ 5. stop model-A and measure idle memory           ← interrupts service, I ask first
  □ 6. first run with the upstream start script
  □ 7. wire into the switch script + watchdog
  □ 8. acceptance: tool calls 10/10, speed, queueing
```

```
Git (scan root ~/work · depth 3 · 4 repositories)
| repo  | branch | HEAD    | 已提交 | 已推送 |
|-------|--------|---------|--------|--------|
| app   | main   | 1a2b3c  | 3      | 3      |
| docs  | main   | 4d5e6f  | 2（+2 待提交文件） | 1（+1 待推提交） |
| tools | main   | 7a8b9c  | 0      | 无上游 |
| lab   | dev    | 0d1e2f  | 0      | 0      |
Totals: 5 commits this session · 4 pushed · 1 repo with pending commit · 1 with pending push · 1 no upstream
```

## 2. Rules

- **The slice record carries ⑤ too** — the slice-exit checklist (§3) goes verbatim into both the chat report and the spec's slice record (`## S<n> 记录` / `施工汇报`), so the record holds `testify✓`, the review evidence and the `已完成 x/y ≈ p%（剩 n 项）· 下一步 <item>` line (English: `Spec progress: x/y … ≈ p% (n left)`). The model fills it by hand; scripts are optional helpers (§3).

- **Block ⑤ closes every build / test exit** — engineering green, testify verdict, and a task close (`work-kinds.md` §3). When the slice routes engineering → testify, ⑤ is written once, at the **testify** exit (after verification, so the share rests on verified rows); a slice that skips testify (T0, docs, non-code) writes it at the engineering or close exit. Discussion-lane exits and "where are we" carry it too.
  - **Manual count, in this order**: (1) sync the plan — tick rows done this round, add rows that are missing; (2) `done = ☑ / all rows` (◐ counts as not done), rounded to a whole %, counts written beside it (`已完成 7/12 ≈ 58%（剩 5 项，其中 ◐ 1）`; drop `，其中 ◐ n` when there is no ◐); (3) no plan → count the requirement table or the done-criteria and name the source.
  - **Back-compat (v70)**: older records written as `剩余 x/y ≈ p%` / `Spec remaining` stay valid (x = remaining there) and are not rewritten; the self-check reads p ≈ x/y (±1) in both forms.
  - **Share is counted, not felt**: `done = ☑ rows / all rows`, left = □ + ◐ of the spec's `▶ 开发计划` (or requirement table / done-criteria when there is no plan), unit-weighted; write the counts beside the percent. If the spec head carries `目标进度`, use it and name it as the source. Several horizons (short / mid / long) get one share each.
  - **A stale plan is fixed first**: rows shipped this round but still □ (or work done after `已收口` that the plan does not list) are added / ticked in the spec before the share is computed — the number comes from disk, never from memory.
  - **Next focus is exactly one item**, taken from the remaining □ rows (or the spec's `下一步`), with a one-line reason. Alternatives go in `⏳ 待你决定`, not here. If nothing remains, say `已完成 N/N ≈ 100% — spec closable` and name the close step.

- **Every ✓ carries a number taken this turn** (command output, test count, commit hash, file size). A ✓ without evidence is a claim, and the list loses its value the first time one is wrong. A step done without measurable proof says so: `✓ 4. … (no measurement)`.
- **Steps are the milestone's own plan**, not this turn's tool calls. Take them from the working spec's requirement table or slice list; the numbering stays stable across reports so the user can say "go to 5".
- **The table is about safety, not about the work.** List what must stay unharmed; if something was touched, the heading says so and the row says how ("restarted 14:02, healthy again").
- **A step that interrupts something live or cannot be undone is marked `← I ask first`** and is never run without the user's answer — the arrow is a promise.
- **The Git block is mandatory at the two named exits** (discussion-lane exit: start building / shelve; harness exit: Gate 2 handoff / Verdict-only stop / close) and rides in every other status flow. Always state scan root, depth and repository count; `no upstream` is not zero. Table rows may collapse to a one-line `N repositories clean` only when every one is clean and the count is shown. Procedure: `references/git-report.md`.
- **Write in the report language from the first word**: compose directly in `user_language` (or the user's latest message language). Never draft in English and translate — translated reports carry English word order and lose the project's own terms.
- **Plain words** (discussion protocol §3): no internal symbols, no house jargon. Code coordinates belong in the spec.
- **Short**: safety table ≤6 rows, progress list ≤10 steps, Git table ≤~12 repositories (above that, dirty / unpushed rows plus a clean remainder). Longer plans fold done steps into one line (`✓ 1–6. … (see spec)`).
- **Source of truth is on disk**: generate the report from the working spec's state head, requirement table and pending-decisions queue, never from memory; fix those blocks first if they are stale.

## 4. Where it sits relative to other reports

| Moment | Report | Status flow |
|---|---|---|
| Design milestone ends (spec written / signed; discussion-lane exit) | sign-off card (discussion protocol §6) | after the card, as the progress view of the whole plan; carries the Git block |
| Harness hands off at Gate 2 or stops with a Verdict only | construction report / Verdict | **first**, with the Git block |
| Build milestone ends (engineering green) | construction report (receipt · ledger · problems · scars · gate evidence) | **first**, then the construction report; carries the Git block |
| Test milestone ends (smoke / soak verdict) | verdict table + findings table (testify §6) | **first**, then the verdict |
| Hand-off of the whole milestone | assessment report (six sections) | replaces section 1 "current state" |
| A task closes (any kind, `references/work-kinds.md` §3) | `▶ 结论记录` written to the spec | after the record, as the closing view |
| User asks "where are we" | — | alone |

It is a summary on top, never a replacement: the detailed report still follows in full.
