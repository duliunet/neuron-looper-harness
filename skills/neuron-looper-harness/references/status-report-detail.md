# Milestone Status Flow — detail

> neuron-looper-harness reference. **Read when**: `references/status-report.md` points here; heading first. The lean form (five blocks, rule lines, §3 slice-exit checklist) is `references/status-report.md`.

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

- Fill §3 by hand (scripts optional). When testify is exempt write ⑤ at engineering or close. Also include it at discussion exits and progress inquiries.
  - **Manual count, in this order**: (1) sync the plan — tick rows done this round, add rows that are missing; (2) `done = ☑ / all rows` (◐ counts as not done), rounded to a whole %, counts written beside it (`已完成 7/12 ≈ 58%（剩 5 项，其中 ◐ 1）`; drop `，其中 ◐ n` when there is no ◐); (3) no plan → count the requirement table or the done-criteria and name the source.
  - **Back-compat (v70)**: older records written as `剩余 x/y ≈ p%` / `Spec remaining` stay valid (x = remaining there) and are not rewritten; the self-check reads p ≈ x/y (±1) in both forms.
  - Weight rows equally. If the head has `目标进度`, name and use it. Give each horizon its own share. Repair stale rows first, even work after closure. Pick from remaining □ or `下一步`. At 100% name the close step.
- Example of absent proof: `✓ 4. … (no measurement)`. For affected safety rows change the heading and explain the impact (“restarted 14:02, healthy again”). Never interrupt live work or take irreversible steps without the user's answer.
- In full status flows show Git even outside the two mandatory exits. Preserve the tier R exception in `status-report.md`. Collapse only when all repos are clean and counted. Above ~12 repositories list dirty/unpushed ones and count the clean remainder. Fold long plans with `✓ 1–6. … (see spec)`.
- Use the latest message language if user_language is unset, compose directly without translation. Keep code coordinates in the spec. Repair stale head, requirements and queue before reporting.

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
