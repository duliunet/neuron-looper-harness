# Reporting when done

> neuron-looper-engineering reference. **Read when**: writing the exit report (always the last step)
> `SKILL.md` keeps the one-line form of every rule here; this file holds the procedure, checklists and reasons.

## Reporting when done

After push succeeds, stop and report plainly (in the user's current language):

- What the task was and that it's shipped.
- Which skill(s) governed the implementation — the framework / substrate layer and
  the business (`<prefix>-*`) layer.
- The green gate you ran (exact command) and that it passed.
- **The review artifact** (mandatory, not optional): its path, the pass count, and the
  five dimensions — concurrency/races · boundaries and safety · performance ·
  comments/wording · test coverage — each marked as a finding (with its route) or
  "checked, none". A report without the path is `review✗`: the skill treats the review
  as not done, and Stage 4 should not have committed.
- A short summary of what changed across all rounds — not a round-by-round diary.
- Every cell you verified yourself, with its evidence path, at the tier `neuron-looper-testify` §1 assigns (T0 unit / T1 single-process real run) — the next tester skips these — and the status of findings routed to you from the last tester round (`neuron-looper-testify` §6).
- **`engineering-testify-handoff` (mandatory on green return to harness / milestone):** one fenced `json engineering-testify-handoff` block so Gate 2's testify leg consumes facts instead of re-inferring. Required fields — schema in `neuron-looper-harness/references/gate2-handoff-detail.md` § Producer — engineering exit report: `slice_id` · `change_tier` · `smoke_skipped` (+ `smoke_skip_reason` when true) · `changed_symbols[]` · `self_verify.{tier,cells[],testify_card}` · `routed_suites[]` · `already_verified[]` · `uncovered[]` · `commit` · `green_gate_command`. For `tweak`, set `smoke_skipped=true` and still list the unit/self-run cells. Missing block → `testify` leg treats the hand-back as incomplete.
- **Reuse table + new-code table (v72 #24, mandatory for any code change)** — so the user can align what was actually done with what was asked, without reading the diff:
  ```
  复用表
  | 复用了什么 (函数/类型/方法) | 位置 file:line | 用在哪 (本次 file:line) | 层 (框架基座 / 业务 / 依赖) |
  新造表
  | 新增 (名称 + 签名) | 位置 file:line | 先查过哪里 (仓库/目录/符号, 含检索命令) | 为什么现有的都不合适 | 是否框架基座 (是 → 批准坐标) |
  ```
  Every non-test new function / method / type / exported constant gets a row in the new-code table; `_test.go` helpers may be one summary row. An empty new-code table is written `新造: 无` and must match `git diff -U0 <base>..<head> | grep '^+func '` (paste the command output). A new-code row whose "先查过哪里" is empty, or that duplicates a reuse-table capability, is `reuse✗` and blocks the report. Search order when unsure: framework base first, then the business layer, then dependencies; build your own only when none fits. A framework-base private helper (same file, unexported, no existing signature changed) is approved here, at delivery: its row names the signature, call sites and why no existing function fits, and its last column reads `同文件私有 → 交付审`.
- The commit and that it's pushed. Anything left out of scope, if relevant.
- Which skill(s) you distilled lessons into across the four dimensions
  (`<prefix>-frame` (whole-repo) / `<prefix>-frame-<module>` / `<prefix>-frame-test` /
  `<prefix>-frontend`), and if you condensed or raised a size ceiling, that too.
- **Problems hit → how they were resolved** (v18), as a table: `problem | found at
  (compile / unit test / review / smoke) | root cause | resolution | written back to which skill` — one row per red the
  loop hit; "none" only when it truly never went red. Then a short **workarounds and scars**
  line: anything worked around instead of fixed, out-of-scope findings, doubts.
- **Invocation receipt**: which companion skills this loop actually loaded
  (Skill tool or Read of SKILL.md) (framework / business / smoke), each ✓ or ✗. A ✓ needs a coordinate —
  spec section title, command output, or the user's quoted words; a bare `✓` is read as
  `✗`, and a gate recorded after the fact is written as `补记` rather than converted into
  a ✓ for the original moment.
- **Review receipt (v63)**: the independent reviewer (agent / skill) and its coordinate, plus the coordinate of the user's answer to the post-report questions;
  `self-review (docs-only)` is the only allowed self value, and a self-review on a
  code change is `review✗`. Mandatory in the final / 收口 report of any code change,
  every slice, even late in a long session — fill this whole block (change report:
  `references/ship.md`; receipt fields: `neuron-looper-harness/references/gate-contracts.md` § Review receipt):
  ```
  改动汇报 S<n>
  改动: <one line per change + why>
  git diff --stat: <paste verbatim>
  关键 diff: <key hunks + why key>
  评审回执
  reviewed: <base>..<head>
  reviewer: <agent/skill>  model: <model>
  verdict: 必改 n / 应修 n / 建议 n
  post-review: <none | applied 建议 #.. ; tests rerun green>
  tests: <commands + result>
  status: 已评审 | 未评审 (<reason>)
  ```
- **Evolution receipt (v63)**: which skill file the process-level finding changed, or
  `none`; a lesson that lives only in the spec is not evolution.

State completion without hedging — you verified and pushed it, so say so. If a
doubt lingers, name it; don't bury it under a confident summary.

**When invoked from `neuron-looper-harness` or a `<prefix>-looper-milestone`**, this
report is posted at exit, *before* control returns — it is the caller's Stage-3
construction report, and the caller's smoke / domain verdict must not start until
the user has seen it. Report only what happened here: green gate, review, commit, and the `engineering-testify-handoff` block —
never the caller's later gates (the handoff is the input to those gates, not their result). Open it with the status flow
(`neuron-looper-harness/references/status-report.md`): state line · what stayed
untouched · the slice list with this slice ticked. Once smoke / integration and build + deploy are green, paste the
`neuron-looper-harness/references/status-report.md` §3 slice-exit checklist verbatim (each ✓ with this-turn evidence,
✗ + reason otherwise); code slices add the review receipt (`neuron-looper-harness/references/gate-contracts.md` § Review receipt).
