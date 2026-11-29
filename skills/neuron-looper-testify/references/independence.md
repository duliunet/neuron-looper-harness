# Testify — independence over repetition (§3)

> Moved verbatim from the testify entry (`SKILL.md`, v71 slimming); section numbers are unchanged so `testify §N` references still resolve.

## 3. Independence over repetition — what a tester adds

A second measurement is worth its cost only when it is independent of the first.

| Worth a tester run | Not worth it |
|---|---|
| Multiple nodes / processes, real network between them | Re-running the developer's single-process grid on the same topology |
| Mixed old and new versions on the same cluster | Re-asserting values the unit tests already pin byte-for-byte |
| Adversarial input (a model or client that tries to cross a boundary) | Happy-path cells the developer already recorded with evidence |
| Black-box through the real user interface | Reading the same code and agreeing with it |
| Restart, kill, partition, slow peer | Repeating a green cell "to be sure" |
| A control run on the previous commit to classify a red cell | — |

A suspected upstream bug or known limitation is researched under
`neuron-looper-harness/references/web-research.md`: label it `[EXT]`, reproduce it locally,
and record it as `INVALID` / `NOT RUN` with the source — never as a product defect on the
strength of a blog post. If it changes the verdict or the slice's scope, report it to the user
before closing Gate 2; do not unilaterally downgrade or widen the slice.

A tester who finds no independent cell to add reports exactly that, and the coordinator closes
the slice at the developer's tier.
