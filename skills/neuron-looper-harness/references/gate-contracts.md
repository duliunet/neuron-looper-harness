# Gate contracts — machine-checkable stage cards

> neuron-looper-harness reference. **Read when**: writing or advancing a goal card, Gate 1 card, Gate 2 card or a Gate 2 record
> `SKILL.md` keeps the one-line rule; this file owns the block format, fields and cross-field rules. Reasons, the optional `root-cause` block, the close self-check and what a card does not prove: `references/gate-contracts-detail.md`.

## Format

Each card is a fenced `json <kind>` block in the spec; a worked `gate2-record` example: `references/gate-contracts-detail.md` § Format example (read when writing the first card of a kind).

The fence tag is the block kind: `goal-card` · `gate1` · `gate2` · `gate2-record`, plus the optional `root-cause` and `plan-confirm`.
A block with any other tag is ignored, so unrelated JSON examples in a spec do not
trip the validator.

## The four kinds

### `goal-card` — Stage 0

| Field | Type | Rule |
|---|---|---|
| `goal` | string | non-empty |
| `done_criteria` | string[] | at least 1; each observable |
| `work_kind` | enum | `code` / `design` / `ops` / `research` / `docs` |
| `out_of_scope` | string[] | may be empty; each non-empty |

### `gate1` — restatement and convene ruling

| Field | Type | Rule |
|---|---|---|
| `restatement` | string | non-empty |
| `facts` | object[] | each `{claim, label, source}` |
| `facts[].label` | enum | `live` / `inferred` / `stored` / `EXT` |
| `facts[].source` | string | required for `live` / `EXT`; optional for `inferred` / `stored` |
| `court` | enum | `none` / `comprehension` / `verification` / `design` / `contradiction` |
| `pending` | object[] | each `{question, options[2..3], status}` |
| `pending[].status` | enum | `open` / `answered`; an `open` row is a warning |

**Re-entry when a session turns to construction.** A session that began as discussion,
diagnosis or read-only inspection and then turns to code ("implement plan X") must
re-enter the harness at `gate1` (restatement + facts) and `gate2` before
`neuron-looper-engineering` runs — loading the engineering skill alone is not a gate.
A choice on a plan card, "ok", "continue", "push and build" authorise direction and
action, never a gate: the card still has to be written into the spec. Missing cards are
the same failure as a skipped review, only harder to see afterwards.

### `gate2` — slice alignment

| Field | Type | Rule |
|---|---|---|
| `slice.items` | int | 1..3 |
| `slice.module` | string | non-empty |
| `slice.files` | int | 1..5 |
| `slice.net_lines` | int | 1..300 |
| `slice.mechanisms` | int | 0..1 |
| `slice_id` | string | optional; binds a record to this card |
| `smoke_recipe` | string | non-empty |
| `proof` | string | non-empty |
| `undo` | string | non-empty |
| `user_part` | string | non-empty (`无` is valid) |
| `integration` | bool | default `false` |
| `screenshot_required` | bool | must be `true` when `integration` is `true` |

### `gate2-record` — the only Gate 2 receipt

| Field | Type | Rule |
|---|---|---|
| `date` | string | `YYYY-MM-DD` |
| `slice` | string | non-empty |
| `slice_id` | string | optional; must match the latest card when present |
| `tier` | enum | `T0` / `T1` / `T2` / `T3` |
| `recipe` | string | non-empty |
| `result` | enum | `green` / `red` / `no_power` |
| `evidence` | string | required for `green` / `red` |
| `reason` | string | required for `no_power`: what is missing + its `⏳` row + a minimal-env proposal (or `none: <why>`) |
| `screenshot` | string | required when `screenshot_required` is `true` |
| `receipt.testify` | object | `{status, coordinate}` or `{status: "n/a", reason}` |
| `receipt.smoke` | object | same |

Cross-field rules:

- `result=green` requires `testify.status=✓` with a coordinate.
- `T1` / `T2` / `T3` green requires `smoke.status=✓` with a coordinate; only `T0`
  may use `smoke.status=n/a` plus a reason.
- `status=✓` without `coordinate` is a blocking error — a bare `✓` counts as `✗`. A coordinate is a real tool call (`ses_…@HH:MM`) or commit; "已调入 / 已加载" prose is none. Same for slice-record `harness✓` / `engineering✓`.
- `status=n/a` requires `reason`.
- `integration=true` requires `screenshot_required=true`, and a green record for
  that slice requires `screenshot`.

Cross-block rules:

- exactly one `goal-card` per spec;
- `slice_id` is unique per kind (`gate2` / `gate2-record`), and `--latest` binds the
  newest record to the newest card;
- a record whose `slice_id` matches a card with `integration: true` must set
  `screenshot_required: true` and carry `screenshot`.

### Review receipt — code slices (read-and-follow; no script checks it)

A code slice's record (the slice record below, next to its `gate2-record`) carries one
plain-text review receipt per review pass, latest last. `evidence` keeps pointing at the
review artifact; the receipt says what that review saw and found:

```
review-receipt:
  reviewed: <base_sha>..<head_sha>   (+ `git diff --stat` summary line, or a diff hash when uncommitted)
  reviewer: <session id / ses_… / subagent id>
  fresh:    yes | main-confirm <ses_…> | resumed <ses_…>    (core back-end algorithm: round 1 `yes`, round 2 `main-confirm`)
  model:    <reviewer model>
  verdict:  必改 n / 应修 n / 建议 n    (blocker / major / minor)
  dimensions: concurrency · boundaries/safety · performance · elegance · wording · tests — each findings or "checked, none"
             (a verdict line alone is review✗; brief must have named performance + elegance;
             elegance line covers surgical-vs-rewrite and framework-reuse-vs-reinvent)
  post-review: none | applied 建议 #<n>,#<n>; tests rerun green
  tests:    <commands run → pass/fail counts>  |  not run: <reason>
  status:   resolved | open: <what remains> | 未评审: <reason> | not reviewed (user skipped) — <answer coordinate>
```

Pre-close self-check (before `result=green`, ship, or the slice-exit report):

- `reviewed` head == the final head of the slice (`git rev-parse HEAD`, no uncommitted
  code diff). Any code edit after it → the receipt is stale: re-review
  `git diff <head_sha>..` and append a new receipt (`neuron-looper-engineering/references/core-loop.md`).
  Exception: edits that only apply that receipt's own 建议 (P2) items (no behaviour change
  beyond the reviewer's ask, no new logic files) with tests rerun green keep the receipt
  current — record them in `post-review`. A 必改 / 应修 fix or any other edit is stale.
- core back-end algorithm slice (`neuron-looper-engineering/references/review-brief.md`
  § Fresh-session final review): exactly one `fresh: yes` receipt (reviewer id in no earlier
  receipt), followed by at most one `fresh: main-confirm` receipt that answers each of its
  必改 / 应修 with `file:line` / test; both predate the push; no third reviewer round. Otherwise
  the slice is not green.
- the latest receipt's `必改` and `应修` are 0, or each remaining item has a written
  "knowingly not fixing" reason / debt entry.
- `tests` names real commands with results, or a reason.

A stale or missing receipt on a code slice means the record is not green (a user skip recorded per `neuron-looper-engineering/references/review-brief.md` § Skipping review stands in for it); say so
honestly (`未评审` + reason) instead of reusing an old receipt. Review brief that yields
these fields: `neuron-looper-engineering/references/review-brief.md`.

### `plan-confirm` — Diagram Confirmation Gate (core ⑦)

| Field | Type | Rule |
|---|---|---|
| `diagram` | string | path to the approach diagram; must exist under some ancestor of the spec's directory |
| `confirmed` | bool | must be `true` — no explicit yes means no block (stay in discussion) |
| `user_words` | string | non-empty; the user's confirming words, quoted |
| `slice_id` | string | optional; the slice this confirmation opens |

Self-check before construction's first edit: the block exists and meets all four rules above.

## Slice record heading

A slice record (the slice-exit checklist of `references/status-report.md` §3) opens with a level-2 heading carrying a slice token (`S<n>` / `切片` / `slice`) and a record word (`记录` / `汇报` / `收口` / `record` / `report`); the rule is self-checked by reading, no script:

```
## S<n> <short name> · 记录        (also: 切片 S<n> 汇报 / Slice S<n> record / … 收口 / report)
```

The heading exists because the record exists; never add a bare heading without the record.

## Self-check (read-and-follow; no script)

Before the first tool call of the next stage, re-read the spec's blocks and tick each line; any unticked line → fix the block first, never advance with a known-bad card.

| Advancing past | Blocks that must exist and pass |
|---|---|
| Stage 0 | `goal-card` (exactly one) |
| Gate 1 | + `gate1` |
| Gate 2 | + `gate2` |
| Gate 2 record | + `gate2-record`; the newest record's `slice_id` == the newest `gate2` card's (when the card has one); a lone `gate2-record` is not a pass |

For every block checked:

- [ ] it is valid JSON in a fence tagged with its kind;
- [ ] every required field is present with the type and enum above, and every cross-field / cross-block rule holds;
- [ ] no placeholder value (`<...>`, `TODO`, `TBD`, `待填`, `-`); semantic strings (`proof`, `undo`, `recipe`, `evidence`, `coordinate`) are ≥ 3 chars;
- [ ] every `status: ✓` carries a `coordinate` (a bare `✓` is `✗`), every `n/a` a `reason`.

A tag is required only at the stage that needs it: an older spec without blocks is not retroactively blocked. Failure labels: `references/error-classes.md`. Close self-check: `references/gate-contracts-detail.md` § Close self-check.
