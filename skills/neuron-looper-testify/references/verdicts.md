# Determinate verdicts

> neuron-looper-testify reference. **Read when**: writing a verdict for any smoke cell, deriving the Gate 2 receipt, or reporting the tally

## 1c. Determinate verdicts — every cell is proven, never imagined

A smoke run ends in a conclusion someone else can check. Each cell on the card gets exactly one
verdict, and each verdict carries its proof:

| Verdict | Meaning | Proof required |
|---|---|---|
| `PASS · measured` | Ran it; the observed value matches the pre-registered expectation | Command + raw output excerpt + the number, **and** a comparison: expected vs actual, or control arm (previous commit / counter-example) vs new arm. **Integration cells** (front-end surface joined to a back-end interface) additionally require a screenshot path showing back-end data, with its source labelled (real process / local binary / mock) — without it the cell is `NOT RUN` |
| `PASS · reasoned` | Not run; the outcome follows deterministically from the code | A chain of `file:line` coordinates a reader can walk step by step, plus why no runtime factor (I/O, timing, platform, data) can change it. **Not available to integration cells** — a join between two live processes is never deterministic from code alone |
| `FAIL` | Ran it; observed ≠ expected | Same as measured; goes to the findings table (§6) |
| `INVALID` | The run cannot count (precondition empty, arms identical, harness broken) | The failed check from §5 / §5b |
| `NOT RUN` | Could not be observed here | What is missing (platform, device, data, read path) and where it is routed (real-machine check / testability gap) |

Rules:
1. **No hedged verdicts.** "Should pass", "looks fine", "probably", "expected to work", "no errors
   seen" are not verdicts. If the sentence cannot be rewritten as one of the five rows above, the cell
   is `NOT RUN`.
2. **Never fill a gap with what the result would likely be.** A path not exercised is `NOT RUN`, even
   when the code looks obviously right; a stub or fallback path standing in for the real one (non-Windows
   stub for a registry read, fake upstream for a real device) proves only the stub — say so.
3. **`reasoned` is for deterministic paths only.** Any I/O, OS API, concurrency, timing or external data
   on the path → it must be `measured` or `NOT RUN`. `reasoned` cells are counted separately and are
   never the only evidence for a changed I/O path.
4. **A green with no possible red is not a PASS.** Each `measured` cell names the observation that
   would have made it FAIL (see §5 last bullet).
5. **The receipt is derived from the cells, not written by feel**: `smoke✓` only when every in-scope
   cell is `PASS` (measured or reasoned within rule 3); any `NOT RUN` on a changed path → `smoke✗` with
   the routed reason, e.g. `smoke✗ (registry read: NOT RUN on Linux → real-machine check)`.
6. **Report the tally** at the top of the status flow: `measured N · reasoned N · FAIL N · INVALID N · NOT RUN N`.
