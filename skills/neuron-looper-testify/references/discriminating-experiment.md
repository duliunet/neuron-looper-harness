# Discriminating control-group experiment (§5d)

Use when a root cause is **unreproduced or contested**: the v67 repro-first slice, or the 2nd root-cause pivot on one symptom (harness seven-round cap). The output is a verdict on the hypotheses, not a fix. No product code; tier T2 by default (local twin / two instances of the same build).

## One-line form (moved verbatim from SKILL.md)

- **§5d Discriminating experiment** for an unreproduced / contested cause: ≥ 2 hypotheses · predictions per arm written first · one known-good control arm + arms varying one factor · four-row outcome table (H1 / H2 / both / neither) · verdict sets `reproduced` / `confidence`.

## Procedure (seven steps, written before the first run)

1. **Hypotheses**: list ≥ 2 competing causes (H1…Hn), one falsifiable line each.
2. **Predictions first**: for every hypothesis × arm, write the expected observable (anchor count / counter / latency) *before* running. Every pair of hypotheses must predict differently on at least one arm; if not, the experiment cannot discriminate — redesign it.
3. **Arms**: one **control arm** (known-good path, expected clean) plus experiment arms, each varying **exactly one factor** from the control. List what is held fixed (binary, topology, data source, config).
4. **Anchors**: name the log anchors / counters / timings read per arm, including the anchor of every existing defense on the failing path (`neuron-looper-harness/references/ground-and-rule.md`, root-cause claims).
5. **Outcome table**: hypothesis × outcome with all four rows — only H1 · only H2 · **both** · **neither**. *Neither* means the hypothesis set is incomplete → back to grounding, no fix plan.
6. **Run**: `stop-rules.md` §5b arm validity applies. An arm swapped or dropped mid-run is recorded with the reason; a control arm added mid-run is recorded as added.
7. **Verdict**: quote the arm table and the matched outcome row, keep raw evidence under the run directory, then state `reproduced` / `confidence` for the root-cause claim (and in the optional `json root-cause` block when one is kept).

## Stop rule

Two invalid runs → `harness defect` (§5). An outcome of *neither* twice → blocker card (harness diagnosis cap).

## Anti-patterns

| Anti-pattern | Why it fails |
|---|---|
| Outcome table with only "H1 or H2" | the real result is often *both*; it then gets explained after the fact |
| No known-good control arm | a symptom arm without a clean twin cannot tell the mechanism from the bench |
| An arm varying two factors | a positive result cannot be attributed |
| Predictions written after the run | any outcome "fits"; the experiment discriminated nothing |
