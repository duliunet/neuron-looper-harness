# neuron-looper-engineering — history

> Never read at runtime.

- 2026-12-18 Batch stage reads and independent checks, reuse the current session genome and verify tweak eligibility before the short loop. Core and uncertain changes require full harness and fresh-session review.
- 2026-12-11 genome-first reasoning: `stages.md` Stage 1 / Stage 3 replace the passive genome re-read with a two-line `long-term:` / `short-term:` alignment declaration; `review-brief.md` adds the **genome fidelity** dimension (departure from the genome = 必改 / P0; output line; brief completeness); `code-review-fallback.md` adds a `## Genome fidelity` checklist. Why: designs and spec-based fixes were derived from the short-term spec instead of the genome's long-term invariants.

- **2026-12-02 v78** — `references/review-brief.md`: spec reviews follow harness `spec-review.md` (own paragraph, outside the core back-end bullet); its delta round never applies to code review. The brief gains `Context:` — an ASCII architecture diagram and a genome table, authored minimally when the project has none; a `change_tier: tweak` review may use a one-line Context.
- 2026-12-08 v81 · SKILL writes `阶段: engineering` on entry and hands over with `testify` (docs / config / tweak: `ship` + `testify n/a`); `stages.md` DISTILL records `gate2-record.distill` (docs / config / tweak exempt), checked by `receipt-check.py`.
- 2026-12-08 v80 · fatal ⑥: a green return ends with `next: Skill(neuron-looper-testify)`; engineering runs and screenshots are self-test, never the Gate 2 receipt.
- 2026-11-29 synced from the public neuron-looper-harness repo (9444b83); its changes since v1.0:
  - Before independent review: assume bugs, list the likely bug directions and ask the user one round (directions · `skip review` · typed answer); once per slice (`references/core-loop.md` step 3). The skip is offered only for ordinary changes, never for a core back-end algorithm, and is recorded as `not reviewed (user skipped)` (`references/review-brief.md` § Skipping review); the chosen directions go into the brief's `Suspected bug directions` field. User-facing output follows the user's language instead of a fixed one.
- **2026-11-28 v77** — Stage 1 no longer lists term-pointer gate item numbers; it runs the items `term-pointers.md` §7 assigns to engineering Stage 1. (t463u)
- **2026-11-27 v75** — review findings written for the user use plain term names, never bare IDs; `see Txx` and the `Terms:` trailer stay as tooling. (t655u).
- **2026-11-27 v74** — entry seed: Stage 1 and the skill read table Read `<prefix>.genome.md` (fallback `terms.md`) before the slice spec or any code, and re-read at later stages; review-brief path updated. (t652u–t654u).
- **2026-11-27 v73** — term genome: Stage 1 runs gate items 1–5 and 8–13, 15 and requires a `依据术语` column on plan rows; review brief traces new functions / plan rows / diagram boxes to term rows and expects a `Terms:` commit trailer; after any independent code review report the model asks the user before acting (round 2 follows the user's answer). Independent review is a code-stage step only, never a term-stage step (t649u). Autopilot gear (`neuron-looper-harness/references/gear-mode.md`) is unchanged.
- **2026-11-26 v72 #31** — term pointers: Stage 1 cites terms by ID and runs term-pointer gate items 1–5 and 8; IMPLEMENT puts `see Txx` at a defined concept's code; review brief adds the term-pointer dimension (every term-pointer violation is 必改: it is a gate FAIL); read-table row. Rules: `neuron-looper-core/references/term-pointers.md`.

- **2026-11-23 v72 #28** — framework-base private helper relaxed: a same-file, unexported helper that changes no existing signature skips prior approval and is reviewed at delivery through its new-code table row (signature, call sites, why no reuse); exported, cross-file or signature-changing methods still wait; helpers hidden in closures stay forbidden (core-loop, review-brief, report).
- **2026-11-23 v72 #26** — review-brief: the brief is the filled template and is never narrowed (no speed/brevity instruction, no dropped dimension); an interrupted review is re-dispatched, never skipped; a finding dismissed as pre-existing needs a reproduction on the base commit; the concurrency dimension follows every timeout/cancel path down to the resources it started. core-loop / review-brief: a helper the slice needs is a framework method too (exported or not) — list it `status: open`, never hide it in a nested closure.

- **2026-11-15 v72 #24** — the exit report of every code change carries a 复用表 (existing functions / types used, file:line, where used) and a 新造表 (each new non-test symbol: signature, places searched, why none fit, framework-base approval coordinate); `新造: 无` must match the `+func` grep; the reviewer verifies every row. Reason: the user cannot align intent with what the agent actually did from prose alone. Files: references/report.md, references/conduct.md, references/review-brief.md.

- **2026-11-15 v72 #23** — gates are artifacts: a session that turns from discussion, diagnosis or read-only inspection to code re-enters at `gate1` + `gate2` (loading the engineering skill is not a gate); a user "ok" / "continue" / "push and build" authorises action, not a gate; for a shared or transport path tabulate `sender key | receiver key` per consumer and keep asymmetric fixes in the consumer's layer; no version bump, build, upload or hot-deploy before the first fresh-session review — report unreviewed and ask for an explicit waiver. Files: references/ship.md, references/anti-patterns.md, harness references/gate-contracts.md.

- **2026-11-15 v72 #22** — stop signals and resend tables: re-send only a signal the peer actually implements (a generic kill command may ignore sessions that never registered a trigger; the stream-end frame is what tears the producer down); a best-effort resend/tombstone table that only grows hits its cap and silently drops new entries, so alert on the cap anchor; start the measurement window when the receiver joins, not when the root booted. Files: references/anti-patterns.md, harness references/common-mistakes.md.

- **2026-11-15 v72 #21** — failure-path diagnosis and lifecycle gates: prove which path the failing frames actually take (and whether a consumer still exists) before choosing a mechanism; declare inbound vs outbound for every "close the channel" gate (outbound must never drop terminal notifications the node originates); replay/resend only on generation change, one-shot with TTL + cap; idle-based reclamation is void if the producer refreshes the idle stamp; guard shared containers in lightweight constructors; stop long-running helpers by pid, never by pattern. Files: references/anti-patterns.md.

- **2026-11-14 v72 #20** — no new framework-base method without user review: IMPLEMENT extends existing functions first, else lists the method `status: open` and waits; self-check and review brief list every new framework method, unapproved = blocking / 必改. Framework base = layers the owning milestone names. Files: references/core-loop.md, references/review-brief.md.

- **2026-11-06 v72 #10** — IMPLEMENT surgical-by-default + prefer framework reuse; elegance review must name surgical-vs-rewrite and reuse-vs-reinvent (reinvention without Stage 2 evidence is blocking). Files: core-loop.md, code-review-fallback.md, review-brief.md, stages.md, principles.md, SKILL.md. Why: user — prefer point edits and reuse over large rewrites and reinvention.

- **2026-11-06** — review briefs must name performance + elegance and require reading the code-review-fallback sections; bar-count-only review is `review✗`. Files: SKILL.md, references/stages.md, review-brief.md. Why: user — unnamed dimensions let bloat through.

- **2026-11-02 v72 #3** — change report gate: every slice stops before commit/push with a five-part `改动汇报 S<n>` (changes + why · `git diff --stat` verbatim · key logic hunks + why · build / vet / unit / frontend-build output · "not committed, not pushed, awaiting review"); commit/push only after approval, `auto_push` does not waive it; the report is copied into the slice record. Files: SKILL.md, references/ship.md. Why: user rule — review each slice's change before it lands.

- **2026-10-31** — audit fixes: a `tweak` self-reviews only docs / trivial edits (code tweak keeps one independent review subagent; harness work-kinds §2b.4 aligned); exit report pastes status-report §3 slice-exit checklist verbatim (`gate.sh slice` optional); pause rules point to v67/v68 root-cause discipline + testify §5d, fix count unified (3 fixes → pause, breakthrough before the 4th); dropped a date stamp, a language-specific file name and the Skill-tool-only receipt wording. Files: SKILL.md, references/core-loop.md, report.md, ship.md.
- **2026-10-30** — SHIP push reads `auto_push` from the active milestone's `json looper-project` block (`references/project.md`): true → push without asking; false / absent / no milestone → ask before pushing. Branch / upstream checked with harness `gitfacts.sh state`. Files: references/ship.md, SKILL.md.
- **2026-10-30** — exit report must emit `json engineering-testify-handoff` so milestone Gate 2 testify consumes changed_symbols / T0–T1 evidence / routed_suites / uncovered / smoke_skipped instead of re-inferring (`neuron-looper-harness/references/gate2-handoff.md`). Files: references/report.md, SKILL.md.
- **v63 (2026-10-29)** — independent review + evolution are hard exits. A code / scripts / config change closes on a review subagent or `neuron-looper-crosscheck`; self-review is allowed only for docs / trivial edits and must say so. A process-level finding is written back into the owning skill in the same round; a lesson that lives only in the spec is not evolution. The exit report carries a `review` and an `evolution` receipt.

- **v59 (2026-10-27)** — unrestricted delegation: removed the no-subagent hard constraint and the round-scoped unlock / code-review ban; subagents may be used for any work. The skill is the lane for every repository edit (description carries trigger keywords; one-line fixes included).

- Progressive disclosure: SKILL.md became a router; stage procedures moved into references/ verbatim.

## Revoked: aggregate review via the `/code-review` command (kept for history)

> ~~**The single exception (one aggregate review at SHIP)**~~: after all core-loop
> rounds exit clean and the commit is pushed, run `/code-review` **once** as an
> aggregate review. **Default to local-branch mode (bare `/code-review`, no
> arguments)** — it bundles the current branch's commits directly and needs
> **no GitHub remote and no PR**. Repos hosted on GitLab, on a self-hosted git,
> or with no remote at all still run it. Never skip this step because "there's no
> PR" (real lesson: a GitLab repo once got its aggregate review skipped over a
> mistaken belief that `gh` + a PR were required). Use `/code-review <PR#>` only
> when the user explicitly asks to review a specific GitHub PR.
> This one call is inherently multi-subagent (5+ Sonnet reviewers in parallel) —
> that's exactly what makes it more thorough than the per-round main-thread pass.
> Rationale: a main-thread per-round review naturally skews toward
> "blocking / don't regress", so it silently filters out findings that are "not
> blocking, merely inelegant", and it cannot see duplication spanning commits
> (real lesson: across a 4-commit loop the per-round reviews surfaced 1 of 8
> findings; the `/code-review` command surfaced all 8). This is not a
> "parallelize while we're at it" temptation — it is part of the SHIP gate, and it
> coexists with the per-round rule rather than contradicting it. Trigger
> conditions: **(a) every slice is green + clean, and (b) `git commit` has
> happened** — both satisfied means you may make this one call (run it even if
> push failed or there is no remote; it reviews the local commit). Calling it
> earlier violates the hard constraint.
- v71 #23: SKILL slimmed to entry form (purpose · read table · ≤5 fatal rules · one-line sections); body moved verbatim into references/ with section numbers kept.
