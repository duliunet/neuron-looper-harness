# Error classes for harness self-checks

> Failure labels for the stage self-check (`references/gate-contracts.md` § Self-check)
> and the close self-check (`references/gate-contracts-detail.md` § Close self-check).
> Name the class when reporting a failed line; **nothing auto-retries**.

## Classes

| `class` | Meaning | Agent action |
|---|---|---|
| `ok` | Every line ticked | Advance |
| `transient` | Likely temporary (file not yet written, lock contention, CI still running) | Re-check once later; if it still fails → treat as `permanent` |
| `permanent` | Card / record shape is wrong | Fix the card, then re-run the self-check; never advance with a known-bad card |
| `need_user` | Open human decision or unfinished plan / ⏳ row | Surface the pending row; do not invent an answer |

## Classification table (self-checks)

| Signal (message / cause) | `class` | Notes |
|---|---|---|
| cannot read the spec or a cited file that may still appear | `transient` | One retry |
| invalid JSON · field / enum / range / cross-field FAIL | `permanent` | Fix the fenced block |
| missing block the stage needs | `permanent` | Write the marker before advancing |
| slice: no slice record heading | `permanent` | Write the record under the heading in `references/gate-contracts.md` § Slice record heading; a heading without the record is still a gap |
| duplicate `goal-card` / duplicate `slice_id` | `permanent` | Keep one |
| open `pending.status=open` | `need_user` | Resolve ⏳ |
| close: missing 状态头 / 结论记录 | `permanent` | Structural close debt |
| close: plan rows still ☐/◐ · open ⏳ | `need_user` | Human or finish the slice |
| close: a block fails its self-check | inherit that line's `class` | Propagate worst class |
| bare `role✓` in 奠基 / 结论 / Gate 2 prose (no `@coord` / `(coord)`) | `permanent` | Close self-check item 9; fix shape before 已收口 |

## Worst-class fold

When several findings exist, the summary `class` is the worst of:
`permanent` > `need_user` > `transient` > `ok`.

## What this is not

- Not automatic retry of tools or stages (same standing veto as the AI-cluster
  harness: label only).
- Not a replacement for Gate human confirmation or for evidence truth.
- Not a migration of historical specs: old bare ✓ lines stay; agents write new lines with `@coord`.

## Prose receipt coordinates

Outside fenced `json gate2-record` blocks, every `role✓` must carry a coordinate:

```
receipt harness✓@Skill:this-round engineering✓@commit:abc1234
receipt testify✓@spec §Gate2 smoke✓@runs/…/summary.md
```

Parentheses form is accepted: `harness✓(Skill call this round)`.
`✗` / `n/a` / `—` need no coordinate. Self-check: search the spec for `✓` and confirm each one outside a `gate2-record` carries `@…` or `(…)`.

## CI read-back (layer 5: output → execute → verify) — optional enhancement

**GitLab is never a required component of the harness.** A hand-written coordinate (spec section, commit, local script output, evidence path) is always the baseline proof. When the project has GitLab, the close self-check additionally looks up (via `neuron-looper-gitlab`, `glab`, or the web UI) every pipeline / MR the spec cites **in a proof position** — state-head rows `最近证据` / `走到哪` / `状态`, `gate2-record` blocks, prose receipts `role✓@…` — and uses what GitLab actually returns. With no GitLab, the step is skipped and close behaves exactly as before.

| Situation | Level | Class | Effect on close |
|---|---|---|---|
| No GitLab access, no resolvable project, 404, 401 / 403, network / 5xx / timeout | skip | `ok` | none — the hand-written coordinate stands |
| pipeline `success` / `skipped` / `manual`; MR `merged` / `opened` with head pipeline ok or none | ok | `ok` | none — coordinate confirmed |
| pipeline `running` / `pending` / `created` | warning (exit 1) | `transient` | warn — not finished; re-check before close, never auto-retry |
| pipeline `failed` / `canceled`; MR head pipeline failed; MR `closed` unmerged | error (exit 2) | `permanent` | block — GitLab itself says the cited proof did not pass (false green) |

- Only a result GitLab **returned** can warn or block; absence or a failed read can neither.
- Project: canonical `pipeline:<group/repo>#<id>` / `mr:<group/repo>!<iid>`; shorthand `pipeline #<id>` / `MR !<iid>` resolves via the state-head row `GitLab 项目`, else env `GL_PROJECT`; unresolved → skip, never a guess. An MR is never required — a spec with no MR is complete.
- Credentials: the same `GITLAB_TOKEN` + `GL_API` that `neuron-looper-gitlab` uses; read only, nothing is written.
- The close report states how many coordinates were looked up vs skipped, so a close without GitLab is honest about being structural.
