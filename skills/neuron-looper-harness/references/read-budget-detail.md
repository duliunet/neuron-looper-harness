# Read budget (context trimming, layer 3) — full text

> neuron-looper-harness reference, full text of `references/read-budget.md` (lean form). **Read when**: the lean file points here — that § only, heading first. Original trigger of the lean file: any path that is not a fast lane (full grounding, discussion lane, Gate 1 / Gate 2, close, entry pack / anchor recovery), or before reading anything outside this skill's own references.
> `SKILL.md` keeps the one-line form; §6 is the self-check for this skill's own text.

Fast lanes already say what not to load (`work-kinds.md` §2a / §2b). The slow paths are where context fills up "just in case": a court reference opened before any court is ruled, a project's case law read end to end, the initialize skill read to "understand the milestone", or the whole milestone skill re-read every stage. Each one costs tokens on every round and buys nothing the stage needs.

## 1. Three heavy sources and their only triggers

| Source | Read only when | Read how much | Never |
|---|---|---|---|
| `references/courts.md` (court procedure) | Gate 1 **ruled** a court (`gate1.court` ≠ `none`) | the one court section that was ruled | at Stage 0 / Stage 1, "to decide whether to convene", or on any fast lane |
| A milestone's case law / veto records (`<prefix>-looper-milestone/references/case-law.md` or equivalent) | Gate -1 veto check on a **named** mechanism · a court's YAGNI / veto argument · Stage 6 write-back (append only) | `grep -n` the mechanism / symbol, then read the matched entries ± a few lines | whole-file read; reading it to "get oriented"; reading before the goal card exists |
| `neuron-looper-initialize` | generating or upgrading a milestone instance · editing a skeleton-family skill (its authoring rule only) | the authoring-rule section, or the generate / upgrade reference the task names | as background for running a milestone; as a side door into any task |
| The calling milestone's `SKILL.md` / references | the milestone invoked this skill (it is already in context) · a stage row of its read table fires | the row's reference; the spec state head + current slice first | a second full read of a milestone `SKILL.md` already in context after the last compaction; reading another project's milestone |

## 2. Per-stage budget

| Stage | Reads | Not yet |
|---|---|---|
| Stage 0 (goal card, entry pack, anchor recovery) | spec state head · `▶ 目标与进度` / plan rows · standing decisions · `work-kinds.md` | courts, case law, initialize, bg-memory, full spec history |
| Stage 1 ground (full / delta) | `ground-and-rule.md` · bg-memory scoped to touched modules · architecture-note heads · case law by `grep` only for load-bearing mechanisms | courts; whole case law; unrelated modules |
| Gate 1 ruling | the facts gathered so far · `common-mistakes.md` | courts (until ruled) |
| Court (ruled) | `courts.md` section for that court · case-law entries the proposals cite | other courts' sections |
| Gate 2 / handoff | `gate2-handoff.md` · `gate-contracts.md` · the slice's spec rows | no initialize; no whole milestone re-read |
| Close / wrap | `work-kinds.md` §3 · `wording.md` · `doc-cadence.md` (+ §2b/§2c when they apply) · `git-report.md` | courts; case law beyond the append target |

## 3. How to read less

- **Heading or symbol first**: `grep -n '^#' <file>` or `grep -n <symbol> <file>`, then `Read` with an offset / limit around the hit. A whole-file read needs a reason written in the turn ("full read: the spec-control full-read condition X holds").
- **Already in context counts**: a reference read after the last compaction is not re-read; a skill loaded by `Skill(...)` this session is not re-opened by `Read`.
- **Missing or unreadable** source (no case law, no milestone, no initialize installed) → say `skipped: <source> absent` and continue; a missing optional source never blocks a gate (platform-optional).
- **Subagents** get the slice spec and the cited coordinates, not a copy of the heavy sources.

## 4. Skill loading

- **One load per session**: a skill already loaded with `Skill(...)` in this session is not loaded again — not at Gate 2, not at close, not "to re-check the rule". Its text is still in context.
- **After compaction**: do not re-`Skill()`; `grep -n '^#' <skill>/SKILL.md`, then read only the section the current stage needs.
- **Subagents**: a fresh subagent may load a skill once; hand it the slice spec and cited coordinates rather than asking it to load sibling skills "for context".
- **Re-audit**: `scripts/session-audit.py` (OpenCode, read-only; no db → SKIP) reports same-session Skill reloads; run it periodically and compare against the last figure in the working spec.

## 5. Milestone reference files

Milestone references (entry pack, build, spec control and the like) are large and read at nearly every stage; budget them by section, not by file.

- **Heading first**: `grep -n '^#' <milestone>/references/<file>.md`, then read only the section for the current stage (offset / limit around the hit).
- **Entry pack already injected** (the goal-cron hook or the host put the entry pack into this session) → do not read the entry-pack file again; work from the injected text.
- **Once per session**: a milestone reference read in this session is not read again; after compaction re-read only the section the current stage needs.
- **At close** (also after a compaction): `grep -n '^#' <milestone>/references/entry-pack.md` and read only the close section; never the whole entry pack again for closing.
- **Missing file or heading** → say `skipped: <file> absent` and continue; never a block.

## 6. Lint

Self-check (by reading; wording only, not behaviour) when editing `SKILL.md` or `references/`:

- [ ] no line tells the reader to read / load / preload a heavy source (courts, case law, initialize, a whole milestone skill) without a trigger or limit on the same line (`when`, `only`, `ruled`, `grep`, `section`, `do not`, `never`, …);
- [ ] no line tells the reader to reload / re-invoke a skill without one;
- [ ] no close-stage line reads the entry pack without both the heading `grep` and the close section.

**Budgets (measured by hand, warn-only)**: generic SKILL ≤120 lines / ≤2.5k tokens (except the harness entry SKILL, which is bounded by the bare-path cap, ≤3.5k), instance SKILL ≤60 lines / ≤1.2k, mandated core ref ≤2k; entry paths bare ≤3.5k · discussion ≤8k · build ≤12k; per-stage peak ≤18k (resident path + the reads that stage mandates; project smoke skills counted on their own). Measure with `wc -l` and `wc -c` (÷ 4 ≈ tokens). First-15-lines rule: purpose · routing table · fatal rules · read-table pointer.
