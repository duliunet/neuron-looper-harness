# Scope and pause rules

`entry-rules.md` governs invocation, delegation, layers and review. `stages.md` owns the five stages.

## The `<prefix>`: which project this loop serves

When the user invokes this loop they name a **project repo prefix**. That prefix
determines two things:

- **Governing conventions** — the two-layer split from Stage 2: shared substrate
  follows the project's framework skills; repository-specific logic follows the
  project's own `<prefix>-*` skills, discovered by name.
- **Where lessons get distilled** (Stage 5) — experience flows back into the
  project's own corpus skills (overall architecture, module specifics, test
  lessons, frontend lessons), named by the milestone's `repo-map` or discovered by
  prefix.

If the user doesn't state a prefix, infer it from the repo/directory name and
confirm in one line before Stage 5 writes anything. Everywhere below, `<prefix>`
means this value.

## When to pause and ask

Autonomous is the default. Keep every approval and gate. Also stop when continuing means guessing: the goal has genuinely different readings (list them); no governing skill and the from-scratch design forks; the same test red after 3 distinct fixes; an external fact changes the design, scope or feasibility (research policy: `neuron-looper-harness/references/web-research.md`); a decision that is the user's (data loss, unexpected dependency, architectural fork). Give a compact status (green / red / tried / the question) and wait. **Seven-round cap (v38)**: when the same blocker survives seven diagnosis / test rounds without a decisive result, stop at the end of round seven, write the blocker card (symptom · excluded · evidence · fork · options) and ask; never start round eight. **Before the 4th fix** (i.e. at that pause): if the red is stable and the code looks correct, run the reference comparison in `neuron-looper-harness/references/breakthrough.md` — a wrong judging format reproduces the same red forever, and more patches only add surface area. **Root-cause discipline (v67/v68)**: an unreproduced cause is written `hypothesis · confidence` and the next slice is repro-first; a root-cause pivot counts as a diagnosis round and the 3rd pivot forces the blocker card; an unreproduced cause or the 2nd pivot triggers the discriminating experiment (`neuron-looper-testify/references/discriminating-experiment.md` §5d) — rules in `neuron-looper-harness/SKILL.md` and `references/work-kinds.md` §2.
