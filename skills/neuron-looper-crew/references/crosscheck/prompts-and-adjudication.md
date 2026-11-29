# neuron-looper-crew crosscheck mode — moved from references/crosscheck.md (§3, §4, §5, §6, §7)

Verbatim body; section numbers unchanged so `§N` references resolve here.

## 3. Writing the two prompts

Required in both (omit these and they simply run separately):
- **The same field evidence**, clearly marked as measured vs. inferred
- **The same completion criterion** — that shared number both sides must land on
- Boundaries: neither touches the other's territory (implementer leaves verification scripts alone, verifier leaves implementation code alone)
- **A claim per agent**: the brief names the directories and port range this agent owns for the round (and the working spec's item table records it as a document-level lease); an agent never starts or kills processes, or writes files, outside its claim, and marks the claim released in its report
- Iron rules: code is the only source of truth / surgical edits only / no further subagents / never report uncompiled code as done

Additionally for the implementer:
- Require the risky decision to be **isolated into its own function** (gives the verifier a single target, and makes the criterion swappable later)
- "If you find a more reliable basis, report it with evidence — **do not silently change strategy**" ← this is the clause under which the founding-round implementer overturned the main thread's inference while leaving a trail

Additionally for the verifier:
- **Ground truth before verification**, explicitly "does not depend on the other side's progress"
- Design criteria that catch **silent** errors — the class where the code is wrong yet the counts still reconcile
- Require a closing list of "risks still open, not covered this round"

**Use one report format for both**: change ledger / exact commands and output / problem → root cause → disposition / workarounds and scars. Matching formats are what make side-by-side reconciliation possible.

## 4. Collecting reports: adjudication discipline

**Once both reports are in, the main agent re-verifies the load-bearing numbers itself. Never act as a relay.**

Order of adjudication:

```
① Reconcile  — put the number both sides computed side by side
② Chase      — if they disagree, chase it to the bottom; the delta itself is the
               highest-value lead (founding round: a two-record gap between the
               exported count and the parsed count exposed a whitelist silently
               dropping records)
③ Re-verify  — run the load-bearing conclusion yourself, by a third path
               (founding round: ran the real pipeline over the full sample — a
               method neither agent had used)
④ Rule       — when they conflict, whoever brings field evidence wins; if neither
               does, go measure it yourself
⑤ Record     — strike through the overturned inference and annotate it with the
               evidence that killed it; never delete it
```

**Re-verification is not a formality**: in the founding round the main thread's first re-verification **failed** (the reproduction script read the wrong level of a nested structure and returned zero matches), and chasing that down revealed a missing step in the *chairman's* reproduction — the implementer had been right. **When re-verification fails, suspect your own reproduction before the other side's conclusion.**

**Contradictions are assets**: when the numbers disagree, resist harmonising. Every finding in the founding round came from numbers that refused to agree. **Silently picking one to believe** is the worst disposition (it is the milestone's "sources disagree → ask, never pick" discipline violated).

## 5. Two things the report must state honestly

1. **Invocation receipts**: which siblings were actually invoked this round, each ✓ or ✗. `✗ not invoked` is a legitimate honest value; **"I spawned subagents, so I skipped harness" is not a reason** — it is a scar to record.
2. **Who found what, and how**: which finding came from which side, by which method. This is both a checkable trail for the user and the evidence base for judging whether this split is worth repeating.

## 6. Anti-patterns

| Anti-pattern | Why it is fatal |
|---|---|
| Spawning an extra agent purely "to cross-check" | It has no independent task perspective and just nods along; double cost, no new evidence |
| Verifier reads implementation code, then writes assertions | Assertions become a mirror of the implementation — wrong together, green forever |
| Serial launch (verifier waits for implementation) | The second mover is dragged along by the first; independence goes to zero |
| Withholding the main thread's own inference | A wrong premise nobody can correct; in the founding round it was overturned *because* it was handed over |
| Relaying reports without re-verifying | The main agent degrades into a loudspeaker; when both sides are wrong, nobody notices |
| Harmonising mismatched numbers into "roughly consistent" | The delta was the highest-value lead, and harmonising throws it away |
| Skipping harness/engineering because subagents were used | Execution style ≠ process discipline; they are orthogonal |
| Having the author review its own code | Weak independence; use a reviewer that did not write it |
| Spawning an agent purely to double-check | No independent task perspective; cross-checking must be a by-product |

## 7. Case law

This skill keeps no case law. Concrete rounds (scenario, split, the numbers that collided,
token cost) are written to the **project's own milestone**: `<prefix>-looper-milestone/references/case-law.md`.
Distil only the generic lesson back into this file, with no dates, project names or numbers.
