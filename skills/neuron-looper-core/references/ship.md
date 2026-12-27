# SHIP, write-back, ticket close-out, handoff

> Core reference (`neuron-looper-core/references/ship.md`), shared by every `<prefix>-looper-milestone` instance; project parameters live in the instance's `references/project.md` and siblings.  **Read when**: the gates are green (Stage 5 → Stage 9)
> The core router (`neuron-looper-core/SKILL.md`) holds the one-line form of every rule here; this file holds the procedure, templates and the reasons. Never restate a rule from here in the router at full length.

## Stage steps covered by this file

```
Stage 5  SHIP: tombstone sweep → commit carrying the A/B numbers → FULL PUSH:
         every repo this round touched goes to its remote, none left behind —
         own-domain repos to their working branch, OUT-OF-DOMAIN repos to a
         dedicated ticket branch, never their mainline (see below) →
         one aggregate /code-review
CADENCE  Stages 6–8 follow `neuron-looper-harness/references/doc-cadence.md` (v26): every
         slice CAPTURES (≤3 one-line lessons + one `arch:` line + one `readme:` flag,
         appended to the working spec's `📝 待整理` block); the skill / note / README
         writes below run at a CONSOLIDATION trigger — milestone close, 5 slices captured,
         or the user asks — once over everything captured. Spec control state, veto
         records and 💸 rows are still written every slice, and discipline 2's same-commit
         skill update on deletion is never deferred. Two immediate one-line
         exceptions: a trap the next slice will step on; a statement on the next
         slice's path that the code contradicts
Stage 6  Corpus sync: write conclusions back to spec (every slice) + every affected skill
         (at consolidation: merge, dedupe, rewrite in place, ~15-line growth budget per target);
         verdicts and veto records land in `references/case-law.md` (v17) — SKILL.md
         receives only a red line already rewritten to stand without its evidence;
         failed verdicts are purchased veto evidence — never delete, date them, and
         write them WITH coordinates (mechanism file+symbol · commit · data · accounting);
         update the 💸 ledger rows this round touched (vetoed count / last review / status)
Stage 7  Architecture before/after diff diagram (★EXPLICIT INVOKE★ neuron-looper-bg-memory) —
         one per milestone at consolidation: milestone baseline commit vs HEAD, not one per slice
Stage 8  README panorama sync (Read neuron-looper-engineering/references/readme.md): reconcile the
         repo-root README.md against the current code — fixed skeleton (arch diagram /
         usage/demo sections) lives in that skill — the README is product-facing:
         iteration history and gate tables are redirected out, not accumulated. Consumes
         Stage 7's output and this round's gate results, no re-scan / no re-run. Runs at
         consolidation and only when a captured slice carries `readme: yes`; otherwise
         skipped with `README: skipped — no reader-facing change` recorded in the spec.
         the readme method (`neuron-looper-engineering/references/readme.md`) is generic — it takes the gate list from this loop's own
         gate chain; never write project specifics into that skill.
Stage 8b TICKET CLOSE-OUT — only when the round came from a tracked ticket:
         post the resolution comment and move the ticket to the "awaiting
         verification" state (★EXPLICIT INVOKE★ the tracker skill; see
         `ticket.md` § "Ticket close-out"). Skipped entirely for untracked rounds.
Stage 9  HANDOFF: post the "📊 harness 测评报告" (v24, six sections, every number
         measured live from git / changelog / run archives — template: `ship-detail.md`
         § "Stage 9 evaluation report"), then put the
         "which item next" choice to the user through the question-panel tool (discipline 7).
         After formal `close`: a single-round spec ends with the closing report; a
         multi-round spec that is exhausted gets the next-goal brainstorm invite
         (`neuron-looper-harness/references/round-convergence.md` §6). Neither writes a
         new `⏳` row into the closed spec.
```

### Stage 5 — SHIP

1. Tombstone sweep: deleted code goes with its comments; after adding or replacing a constant, grep its references (compilers rarely flag unused constants).
2. Every build that leaves the machine carries a four-part version `A.B.C.D`: **D** = commit count (automatic, never hand-edited); **C** +1 for a bug fix or small change; **B** +1 for a large module or major change, resetting C to 0; **A** is the user's alone — the agent never bumps it. Bump once per change (rebuilds of the same unreleased change keep A.B.C; D moves by itself), in the project's version constant before building, and note it in the changelog entry. **Parallel / worktree rule**: feature branches and agent worktrees never edit the version constant; the B/C bump happens once at merge into the main line by whoever merges; D stays automatic from the main-line commit count.
3. Commit carrying the A/B numbers; full push (below).
4. One aggregate review over all of the round's commits, in the main thread.
5. Release artifacts are logged the round they are built: any build that leaves the machine (upload, hot-update package, installer) gets one spec line `artifact <version> · <repo path>@<commit> · <proof>` before upload, and that commit's slice must pass the Gate 2 record self-check (`neuron-looper-harness/references/gate-contracts.md` § Self-check). No line, no upload; a superseded artifact is marked `superseded by <version>`, never deleted.

**Out-of-domain repos get an isolated ticket branch, never the mainline** — full procedure and reasons: `references/ship-detail.md` § Stage 5.

### Detail (read the section on its trigger, heading first)

`references/ship-detail.md`: Stage 5 out-of-domain push · Stage 5 shared docs repo push rejected · Stage 6 where write-back lands · Length governance · Stage 9 evaluation report · Session handoff (deployment · wrap-up · session switch).

### Closing record (v34)

When the milestone closes — its last slice ships, or the user shelves it — and before the Stage 9 report:

1. Wording scan of the spec head and body (`neuron-looper-harness/references/wording.md` §3), rewritten to zero.
2. State head `状态` → `已收口` (or `搁置` with the reason); `下一步` → the follow-up or `无`.
3. Append `## ▶ 结论记录` to the head file in the format of `neuron-looper-harness/references/work-kinds.md` §3 (目标 · 结果 · 关键决定 · 证据 · 遗留); the goal is the short / mid tiers of `▶ 目标与进度`, the result reads the `▶ 开发计划` ticks.
4. Change-report check: every slice commit has a matching `改动汇报 S<n>` (recorded before the commit, per `neuron-looper-engineering/references/ship.md`) in the spec; the close self-check (`neuron-looper-harness/references/gate-contracts-detail.md` § Close self-check, item 8) names each `切片出口 S<n>` without one. A missing report is named in 遗留, never back-filled as if it had been reviewed.
5. Wording and pointer check (close self-check item 11): no other spec in the spec directory still presents wording this milestone replaced as current, and `.active-spec` is cleared or names another open spec.
6. If this session holds the optional advisory spec lock, release it (`python3 neuron-looper-harness/scripts/spec-lock.py release <spec>`); a lock left behind on a closed spec hides it from the next session.

Why: later sessions recall earlier work by the head-row scan (`状态 | 类型 | 目标 | 结果`); a milestone that closes without the record is invisible to it.

