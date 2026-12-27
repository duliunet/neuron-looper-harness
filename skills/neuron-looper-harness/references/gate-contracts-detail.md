# Gate contracts — detail

> neuron-looper-harness reference. **Read when**: `references/gate-contracts.md` points here (writing a `root-cause` block, running the close self-check, or an error class is needed); heading first. Block formats and field rules: `references/gate-contracts.md`.

Persist the block once. Chat renders that record and never creates a second source.

### `root-cause` — optional diagnosis claim (v67)

Written when a slice asserts a root cause; self-check it (the rules below) whenever it is written.

| Field | Type | Rule |
|---|---|---|
| `claim` | string | non-empty, ≥ 3 chars |
| `evidence` | string[] | at least 1 (live log anchor / repro / `file:line`) |
| `defenses` | object[] | each `{name, anchor_hits, why_not_fired}` for every existing defense on the failing path |
| `defenses[].anchor_hits` | int | log count of the defense's anchor (0 allowed) |
| `defenses[].why_not_fired` | string | non-empty — an unexplained defense falsifies the claim |
| `reproduced` | bool | |
| `confidence` | enum | `low` / `med` / `high`; `reproduced=false` forbids `high` |
| `pivot_count` | int | root-cause pivots on this symptom; `≥ 3` is **BLOCKED** (write the blocker card) |

## Close self-check (read-and-follow; replaces the old close script)

Before writing `已收口`, read the spec once and tick each line; a missing key item (1, 2, 6, 7) means the spec may not be marked closed (item 6 included: more than one `goal-card` is never downgraded to a leftover); the others are named in 遗留 or fixed.

1. [ ] state head (状态头) present and current.
2. [ ] `▶ 结论记录` present and non-empty.
3. [ ] 开发计划: no row still `☐` / `◐`, or each one named in 遗留 (`need_user`).
4. [ ] no open `⏳` row (answered / decided / struck-through rows excluded).
5. [ ] a `corpus-out` anchor names where the lesson went (skill / case law).
6. [ ] exactly one `goal-card` and at least one `gate2-record`, both passing `references/gate-contracts.md` § Self-check.
7. [ ] every slice record passes the slice-exit checklist (`references/status-report.md` §3): `testify✓` with a `Skill(neuron-looper-testify)` coordinate + plan card + evidence tier or a reasoned shortcut per `gate-contracts.md` (`receipt-check.py --phase` OK), review evidence (review file path or `ses_…`) plus a current review receipt for code slices, and `已完成 x/y ≈ p%` with p = round(x/y·100) ±1 (legacy `剩余` / `Spec remaining` still accepted).
8. [ ] every `切片出口 S<n>` has a matching `改动汇报 S<n>`.
9. [ ] prose receipts outside `gate2-record` use `role✓@<coordinate>`: search the spec for `✓` and fix any bare one (`references/error-classes.md` § Prose receipt coordinates).
10. [ ] optional, GitLab only: each pipeline / MR cited as proof is looked up (`references/error-classes.md` § CI read-back).
11. [ ] required: for each wording change this milestone made (or `none`), `grep -lF '<old wording>' <spec-dir>/*.md` lists no other spec except closed or replaced ones carrying a `superseded → <row / file §>` banner (active specs are rewritten, not bannered); with the close, `.active-spec` is cleared or names another open spec.

The checklist proves structure only; verify the actual acceptance evidence separately.

CI coordinates may be read back when GitLab is available — an optional enhancement, never a requirement (`references/error-classes.md` § CI read-back). Write `pipeline:<group/repo>#<id>` / `mr:<group/repo>!<iid>`, or the shorthand `pipeline #<id>` / `MR !<iid>` with a state-head row `| GitLab 项目 | <group/repo> |`. Without GitLab the hand-written coordinate is the proof.

## What it does not prove

A passing block proves **shape and cross-field consistency**, never truth:

- it cannot prove the evidence exists, was produced by that command, or covers the
  claimed cell — record the command, its exit code and `git rev-parse HEAD` (plus
  `git status --porcelain` empty) next to the evidence, and re-check them before close;
- it cannot prove a screenshot shows back-end data — the human or the reviewer
  still looks at it;
- it cannot prove a human-only check happened — keep those as `👀 人工复看`;
- it does not replace the stage procedure or the user's sign-off.

## Format example

Canonical receipt for a non-visible slice. Save the test plan as `plan.md` beside the spec and replace the sample coordinates with actual invocations. Use the same slice id on the Gate 2 card.

```json gate2-record
{
  "date": "2026-01-01",
  "slice_id": "S1",
  "slice": "parser validation",
  "tier": "T2",
  "recipe": "run parser compatibility smoke across versions",
  "result": "green",
  "evidence": "compatibility smoke passed, exit 0",
  "evidence_kind": "diagram",
  "evidence_reason": "parser has no visible surface",
  "diagram": "spec § Parser flow",
  "receipt": {
    "testify": {"status": "✓", "coordinate": "ses_plan@10:05", "plan_card": "plan.md"},
    "smoke": {"status": "✓", "coordinate": "ses_test@10:10"},
    "review": {"status": "✓", "coordinate": "ses_review@09:55"}
  },
  "distill": "none: existing compatibility checks cover the change"
}
```
