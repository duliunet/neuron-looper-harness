# neuron-looper-crew crosscheck mode — moved from references/crosscheck.md (§0, §1, §2)

Verbatim body; section numbers unchanged so `§N` references resolve here.

> Distilled from a real multi-agent round (the founding case is recorded in that project's milestone case law). **This skill may decide to spawn agents when the split earns its cost.** It answers: **given that you are spawning them, how do you split the work so the split produces independent evidence rather than duplicate labour.**

## 0. Positioning (read this first — it governs how you use everything below)

| What it is | What it is not |
|---|---|
| An **orchestration handbook** for fan-out: split perspectives / write prompts / collect reports / adjudicate conflicts | Not a licence to spawn an agent purely to "double-check" another — that buys anxiety at double the token cost |
| A way to let two workstreams **incidentally** corroborate each other, buying extra thinking on stability, elegance, performance | An excuse to treat one shared measurement as two independent ones |
| The main agent keeps every adjudication right; the agents supply only evidence | Not outsourcing judgment to subagents; they produce numbers, you produce conclusions |

**Why cross-checking must not be the goal**: an agent spawned solely to "check the other one" performs duplicate labour with no independent task perspective of its own, so it mostly nods along with whatever the first agent concluded. Cross-checking that actually finds things is **always a by-product** — two agents each measure something *for their own task*, and the contradiction surfaces when their numbers refuse to agree. **Independent work first, independent evidence second.**

**It also removes no gate**: spawning subagents does not excuse skipping `neuron-looper-harness` or `neuron-looper-engineering`. Execution style and process discipline are orthogonal (see the harness anti-pattern table).

## 1. Which splits actually collide (how to cut perspectives)

Not every parallel split can cross-check. For a collision to be possible, both sides need **independent measurement paths to the same fact**:

| Split | Collides? | Why |
|---|---|---|
| Implementation ‖ independent verification (**preferred**) | ✅ strong | One derives numbers from the code, the other from the raw data — same quantity, two routes |
| Producer side ‖ consumer side | ✅ strong | A conservation account falls out for free: N collected should be N stored |
| Module A ‖ module B (no shared quantity) | ❌ weak | Each does its own thing; no common number to reconcile, nothing to collide |
| Write the code ‖ review that same code | ⚠️ weak | the author defends its own choices; prefer a reviewer that did not write it |

**The judgement in one line**: ask "will both sides compute **the same number**?" If you can name that number, the split is right. If you cannot, it is plain work-sharing — do not expect cross-checking from it.

## 2. The three independence constraints (these are what did the work)

Spawning two agents does not by itself produce independence. **Break any one of these and cross-checking degenerates into an echo**:

1. **The verifier builds ground truth first, without reading the implementation.**
   Its numbers must come from an independent pass over the **raw data**. Once it reads the implementation and then writes assertions, the assertions become a mirror of the implementation — when the implementation is wrong they are wrong with it, and stay green forever.
2. **Launch both at once; the verifier never waits on the implementer.**
   Give the verifier a first phase that does not depend on the other side's progress (build the baseline). Serial launch lets the first mover drag the second along.
3. **Hand both sides the same field evidence — including your own unproven inference.**
   **Pass your inference along and label it as an inference.** In the founding round it was exactly the main thread's own inference about a field's semantics that the implementer independently overturned — a wrong premise turned out to be the touchstone. Hide it and nobody can correct you.

**One cheap optional addition**: have one side run an **inversion check** — deliberately break the criterion and confirm the tests go red. A criterion that stays green under inversion is false green, and this single move falsifies "our tests were guarding nothing".
