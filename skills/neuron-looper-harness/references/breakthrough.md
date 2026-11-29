# Breakthrough by reference

> neuron-looper-harness reference. **Read when**: the same problem survives several rounds without a verdict, a criterion stays red while the local code looks right, or a design choice needs prior art.
> Generic rule: no project names, dates or verdict figures — those live in the owning milestone's spec and case law.

## Why this is its own rule

Local reasoning has one blind spot: **it can be stably wrong**. When the wrong assumption sits in the judging format, the parameters or the protocol, every extra round of "read the code again" reaches the same wrong conclusion with growing confidence — because all local evidence agrees with itself.

A public reference implementation is the cheapest external frame of reference: someone else already made the same thing work, so a comparison exposes the gap between "the format we assume" and "the format that exists". The cost is usually one search plus one comparison; the payoff is often the root cause of the whole round.

**A wrong judge makes a stable red look real.**

## Triggers (any two)

- the same problem survived 2–3 rounds of change-code / change-parameter / re-measure;
- the red is suspiciously uniform: all samples fail, same error, same position;
- the verdict depends on a parser, validator, codec or protocol implementation of our own;
- local code shows nothing wrong, or "looks exactly like the documentation";
- the question is "does this version support it" and the repository has no precedent.

## Method (five steps, one pass)

1. **State the question so it can be compared**: not "why can't we read the value", but "is the first byte of this format the start of the payload, and must these two algorithms be the same".
2. **Find a public implementation of the same object**: upstream source and release notes first, then active repositories and maintainer statements; a blog is only a clue. Include the version text (version number, format name, function name, constant string) in the query.
3. **List the other side's key assumptions**: start offset, field length and alignment, algorithm combination, iteration parameters, padding, byte order, failure test. Make it a table.
4. **Compare item by item**: mark each row consistent / different / unknown. **No attribution continues while a "different" row is unexplained.**
5. **Produce one falsifiable hypothesis plus one regression case**: the hypothesis reads "if X is the real rule, the fix passes and the old reading must fail"; the regression case has to reproduce the old wrong verdict.

## Deliverables (all three, or it is not done)

| Deliverable | Content |
|---|---|
| Comparison table | item · public rule · local rule · consistent/different/unknown · impact |
| One regression case | an assertion that reproduces the old mistake (e.g. "reading without the real start offset must fail") |
| Attribution sentence | is the verdict about the system under test or about the judge; one line before, one after |

Label sources per `web-research.md` (source, version, date, environment) and record them in the project's external-facts table.

## Anti-patterns

| Anti-pattern | Why it fails |
|---|---|
| Changing the product on a blog claim | a blog is a clue; version and preconditions may differ; reproduce locally first |
| Treating the public implementation as truth | it is also versioned and can fork; on conflict run the contradiction interrupt, never pick silently |
| Comparing parameter values only | the common errors are start offset, field length and algorithm combination, not numbers |
| Copying code without a licence check | borrowing the idea is fine; copying code needs the licence |
| Shipping the fix without the regression case | the next round slides back the same way |
| Letting the comparison replace local verification | the comparison produces a hypothesis; only a local reproduction produces a verdict |

## Relation to existing rules

- **Does not replace** `web-research.md` (source hierarchy, time box, labelling); this file only decides when to look outside and how to use what you find.
- **Local twin**: when the mechanism is our own code with no public counterpart, the comparison is a discriminating control-group experiment (`neuron-looper-testify/references/discriminating-experiment.md`).
- **Works with the diagnosis cap**: if round five arrives with no comparison done yet, do one before writing the blocker card; if it still yields nothing, stop per the cap.
- **Works with the capture/judge split**: prove "the value was obtained" first, then "the value is correct". Explaining both in the same round is how a judge bug gets written up as a capture defect.
