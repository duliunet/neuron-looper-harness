# Gate contracts — machine-checkable stage cards

> neuron-looper-harness reference. **Read when**: writing or advancing a goal card, Gate 1 card, Gate 2 card or a Gate 2 record
> `SKILL.md` keeps the one-line rule; this file owns the block format, fields and cross-field rules. Reasons, the optional `root-cause` block, the close self-check and what a card does not prove: `references/gate-contracts-detail.md`.

## Format

Each card is a fenced `json <kind>` block in the spec; a worked `gate2-record` example: `references/gate-contracts-detail.md` § Format example (read when writing the first card of a kind).

The fence tag is the block kind: `goal-card` · `gate1` · `gate2` · `gate2-record` · `gate3`, plus the optional `root-cause` and `plan-confirm`.
A block with any other tag is ignored, so unrelated JSON examples in a spec do not
trip the validator.

## The four kinds

### `goal-card` — Stage 0

| Field | Type | Rule |
|---|---|---|
| `goal` | string | non-empty |
| `done_criteria` | string[] | at least 1; each observable |
| `work_kind` | enum | `code` / `bugfix` / `config` / `design` / `ops` / `research` / `docs` |
| `out_of_scope` | string[] | may be empty; each non-empty |
| `batch` | int | optional: independent issues in this batch; ≥ 3 → `neuron-looper-crew` must fire (`crew✓@<coordinate>` or `crew n/a: <reason>`) |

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
| `grounding` | string | the `Skill(neuron-looper-bg-memory)` call coordinate (`ses_…@HH:MM` / commit), or `n/a: <reason>` (fast lane, cheap question) |
| `genome_seed` | object | `{matched, lineage, impact, relation, drift?}` — the four Genome seed lines of `ground-and-rule.md` § Gate 1 (`drift` when an older spec is cited or reopened). Required by rule on every lane; checked by reading and review, no script |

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
| `slice_id` | string | bind the current card, receipt and verdict by the same id. Use explicit ids for multi-slice specs |
| `change_tier` | enum | `tweak` / `slice` / `paradigm`; `tweak` requires ≤2 files, ≤50 net lines, 0 mechanisms (checked) and ordinary non-core scope per `work-kinds.md` §2b (reviewed) |
| `work_kind` | enum | per-slice override of goal kind. Only pure docs are review-exempt |
| `smoke_recipe` | string | non-empty |
| `proof` | string | non-empty |
| `undo` | string | non-empty |
| `user_part` | string | non-empty (`无` is valid) |
| `remote_node` | string | optional: the remote node the smoke runs on (a `smoke_recipe` with ssh / remote host wording counts too) → `neuron-looper-debug` must fire (`debug✓@<coordinate>` or `debug n/a: <reason>`) |
| `integration` | bool | default `false`; `true` only for a front-end/back-end integrated, user-visible surface that can be exercised (else `false`: backend-only, library, framework, not wired up) |
| `screenshot_required` | bool | must be `true` when `integration` is `true` |

### `gate2-record` — the only Gate 2 receipt

| Field | Type | Rule |
|---|---|---|
| `date` | string | `YYYY-MM-DD` |
| `slice` | string | non-empty |
| `slice_id` | string | match the current Gate 2 card |
| `tier` | enum | `T0` / `T1` / `T2` / `T3` |
| `recipe` | string | non-empty |
| `result` | enum | `green` / `red` / `no_power` |
| `evidence` | string | required for `green` / `red` |
| `reason` | string | required for `no_power`: what is missing + its `⏳` row + a minimal-env proposal (or `none: <why>`) |
| `screenshot` | string | required when `screenshot_required` is `true` |
| `evidence_kind` | enum | `real` (real-device / production screenshot) / `diagram` (architecture or flow diagram + test results); `prototype` never closes. Required for full green receipts (`receipt-check.py --strict`) |
| `evidence_reason` | string | why this tier was used; required with `evidence_kind` |
| `diagram` | string | path or spec § of the diagram; required when `evidence_kind=diagram` (`evidence` then holds the test results) |
| `screenshot_gap` | object | `{item, reason, fallback}` when a required `real` capture is impossible; all three non-empty; the user accepts it |
| `receipt.testify` | object | `{status, coordinate, plan_card}` (coordinate = `Skill(neuron-looper-testify)` call `ses_…@HH:MM`, or a commit hash for work recorded by commit; `plan_card` = path of the test plan card) or `{status: "n/a", reason}` |
| `receipt.smoke` | object | ✓ plus coordinate, or T0 n/a with reason |
| `receipt.testcase` | object | `{"status":"✓","coordinate":"…"}` (existing `.case.json` file, commit or `ses_…@HH:MM`) or `{"status":"n/a","reason":"…"}` with a non-empty reason |
| `receipt.review` | object | `{status: "✓" \| "skipped (user)", coordinate}` — review session / commit / review file; required for every non-docs slice (tweak included) |
| `distill` | string | `<n> lessons → <where>` or `none: <reason>`; required except docs / config / tweak |

### `gate3` — domain verdict (lightweight)

| Field | Type | Rule |
|---|---|---|
| `slice_id` | string | match the current Gate 2 card, see cross-block rules for untagged verdicts |
| `verdict` | enum | `pass` / `fail` / `no_power`; `ship` needs `pass` |
| `gear` | string | the declared gear |
| `coordinate` | string | `ses_…@HH:MM` or commit of the verdict |

Core back-end algorithms, framework base and uncertainty always require full harness and mandatory fresh-session independent review. Prior grounding never waives either. Otherwise default to harness. Direct engineering requires an eligible tweak or the user's explicit request for engineering (work-kinds.md §2b.1). Only non-integrated docs, config or eligible tweaks may record `testify n/a` with a reason and omit milestone multi-node smoke and Gate 3. An existing Gate 3 must pass. Record URL verification in the evidence and inspect the actual capture. The checker validates paths and gap fields only. Keep the green receipt, actual test results and frontend screenshot with URL verification.

Cross-field rules:

- Ship and close require `result=green` for the current slice. Require testify ✓ with invocation coordinate and existing plan card except on the reasoned shortcut. Run targeted unit tests for eligible tweaks, full relevant suite otherwise. Validate review, smoke tier, visible evidence and verdict independently.
- `T1` / `T2` / `T3` green requires `receipt.smoke.status=✓` with a coordinate, even on the shortcut; only `T0`
  may use `smoke.status=n/a` plus a reason.
- Testcase write-back is required for T2/T3, `receipt.smoke.status=✓` or a bugfix. Any of `gate2-record`, its `gate2` or `goal-card` may signal a bugfix with `bugfix: true` or `work_kind`, `kind` or `type` equal to `bugfix` (case-insensitive).
  Use `receipt.testcase` or write `testcase✓ <coordinate>`, `testcase: n/a (<reason>)` or `testcase n/a: <reason>` in prose. In multi-slice specs put prose under a unique `## S<n>` heading.
  With a state-head `receipt-schema: v82` or newer, or a filename dated 2026-12-25 or later, a missing receipt is a WARN and becomes an ERROR in strict mode. Earlier specs get this WARN only with explicit `--strict`.
- `status=✓` without `coordinate` is a blocking error — a bare `✓` counts as `✗`. A coordinate is a real tool call (`ses_…@HH:MM`) or commit; "已调入 / 已加载" prose is none. Same for slice-record `harness✓` / `engineering✓`.
- `status=n/a` requires `reason`; testify `n/a` only for a docs / config / tweak slice, never an `integration` one.
- Visible UI (including frontend paths on non-integrated tweaks) requires an existing screenshot and URL verification or a complete user-accepted gap. An integration requires real evidence. A diagram alone never covers UI. Non-visible full checks may use diagram plus test results. Keep actual test results on shortcuts.
- `scripts/receipt-check.py <spec> [--slice <id>] --phase` (read-only, stdlib) checks receipt structure and the `阶段` chain (each phase's cards; `gate2-record` before gates, `gate3 pass` before ship), `Genome alignment`, prose `role✓` coordinates (testify · smoke · harness · engineering · pm · brainstorm · crew · testcase · debug · grounding), `workspace✓` counts and `align✓` verdicts. Strict turns on at `阶段` gates / ship / close or `状态` 已收口 (or `--strict`); default mode only warns on older specs. Non-zero blocks slice exit and close. Missing / unknown `阶段` → WARN: set `brainstorm`, restart in the discussion lane. Manual fallback: walk the same fields by hand.
- **Legacy exemption**: a spec with no `receipt-schema: v81` state-head row whose file name carries a date before 2026-12-08 gets warnings only (`[legacy]`), even in auto-strict phases; new specs carry the row; `--no-legacy` overrides.
- An `integration` slice needs `pm✓@<coordinate>` (or `pm n/a: <reason>`); a `paradigm` slice needs `brainstorm✓@<coordinate>`.
- Integration requires screenshot_required=true. A failed or no_power verdict always blocks shipping.

Cross-block rules:

- exactly one `goal-card` per spec (multi-round campaigns keep that single campaign `goal-card` and place per-round narrowed scope in the state head and current slice card citing `R<n>`; `references/round-convergence.md` §3);
- The latest Gate 2 determines the current slice. Only its latest matching receipt counts. An untagged Gate 3 belongs to the preceding Gate 2.
- Tweak size requires explicit integer files, net_lines and mechanisms within the limits above. Missing data blocks.
- Only an explicit user skip on ordinary non-doc work can replace independent review. Config and code tweaks still require lightweight independent review.

### Review receipt — code slices (`gate2-record.receipt.review` is script-checked; this prose receipt is read-and-follow)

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
- core back-end algorithm, framework base or uncertain slice (`neuron-looper-engineering/references/review-brief.md`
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
| `confirmed` | bool | must be `true` — no explicit yes means no block (stay in discussion); 【自动档】 only: `true` with `user_words: "节奏=自动档 assumed"` stands in for the explicit yes |
| `user_words` | string | non-empty; the user's confirming words, quoted. 【自动档】 only: the literal `节奏=自动档 assumed`, never invented user words; record the user's gear instruction (message coordinate) beside the block |
| `slice_id` | string | optional; the slice this confirmation opens |

Self-check before construction's first edit: the block exists and meets all four rules above.

## Slice record heading

A slice record (the slice-exit checklist of `references/status-report.md` §3) opens with a level-2 heading carrying a slice token (`S<n>` / `切片` / `slice`) and a record word (`记录` / `汇报` / `收口` / `record` / `report`); the rule is self-checked by reading, no script:

```
## S<n> <short name> · 记录        (also: 切片 S<n> 汇报 / Slice S<n> record / … 收口 / report)
```

The heading exists because the record exists; never add a bare heading without the record.

Screenshot viewing: with image input available, the screenshot is loaded into the session and viewed before `screenshot✓` is claimed; without vision, the path is enough and is marked `(no-vision)` (`references/status-report.md` §3).

Every such record — a `gate2-record` or a prose record, whatever its heading calls it — carries the checklist `screenshot` line (`screenshot ✓ <path>` · `screenshot_gap: …` · `screenshot N/A <reason>`, or `evidence_kind: diagram` + `evidence_reason`). `receipt-check.py` reads it: a record naming a frontend path (default globs; extend with `--frontend-glob` or a state-head `frontend-globs` row) or opening a `前端 / Frontend / UI` bullet cannot close on N/A or a diagram.

## Self-check (read-and-follow; no script)

Only an eligible tweak with all required inputs, genome seed and valid same-scope authorization already present may write the three blocks together. Otherwise write per stage and wait for missing decisions. Never pre-write approval. Perform a single clean read-back per write. Check goal-card and gate1 in order, confirm sign-off, then check gate2. Stop at the first failed item, correct it and repeat before advancing.

| Advancing past | Blocks that must exist and pass |
|---|---|
| Stage 0 | `goal-card` (exactly one) |
| Gate 1 | + `gate1` |
| Gate 2 | + `gate2` |
| Gate 2 record | + `gate2-record`; the latest matching receipt for the current Gate 2 slice is green; a lone `gate2-record` is not a pass |

For every block checked:

- [ ] it is valid JSON in a fence tagged with its kind;
- [ ] every required field is present with the type and enum above, and every cross-field / cross-block rule holds;
- [ ] no placeholder value (`<...>`, `TODO`, `TBD`, `待填`, `-`); semantic strings (`proof`, `undo`, `recipe`, `evidence`, `coordinate`) are ≥ 3 chars;
- [ ] every `status: ✓` carries a `coordinate` (a bare `✓` is `✗`), every `n/a` a `reason`.
- [ ] `gate1` carries `genome_seed` with `matched`, `lineage`, `impact` and `relation` filled (rule-checked, not script-checked).

A tag is required only at the stage that needs it: an older spec without blocks is not retroactively blocked. Failure labels: `references/error-classes.md`. Close self-check: `references/gate-contracts-detail.md` § Close self-check.
