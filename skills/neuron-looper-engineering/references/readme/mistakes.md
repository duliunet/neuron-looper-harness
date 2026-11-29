# Common mistakes

> neuron-looper-engineering readme reference (`references/readme.md`). **Read when**: before declaring the README done

## 7. Common mistakes

| Mistake | Fix |
|---|---|
| Updating the README before SHIP | Facts, not intentions — same crime as drawing the "after" architecture diagram pre-SHIP |
| Trusting the previous README's carried-over sections | Untouched sections still get the spot-audit (§4 step 3) |
| Pinning `file:line` in the README | Convert to symbol names (§4 step 4) |
| Mechanism deleted but README still describes it | Scrub in the same commit; its verdict row moves to the spec doc, not the README |
| Letting iteration history accumulate on the README | §3: it is written for a different reader and grows without bound. Move it out, leave one pointer line |
| Deleting a section instead of moving it | §5: outright deletion is only for content that is verifiably false. On a borderline call, move it — a wrong move costs a pointer line, a wrong delete costs evidence |
| Stopping to ask which filename the changelog should use | §5 step 2 — creating the destination is part of the job. Pick the repo's conventional name, do it, and say you did |
| Adding a skeleton section the project does not have | An empty heading reads as a gap in the product. Omit it (§3b) |
| Shipping an example that no longer runs | Iron rule 4: re-check against current code, run the cheap ones. Worse than no example |
| Organizing capability docs by internal module | Readers arrive with a goal, not with your package layout (§3b) |
| Table gains a row, the count sentence above it does not | §3c: "three drivers are supported" over a four-row table. Grep the count every time the table changes — the single most common rot in an extension-point section |
| Extension-point table row that restates the name | §3c: each row names the *distinguishing* trait, plus how far its coverage extends when partial |
| Several implementations self-select, precedence unstated | §3c: name the concrete discriminator each one probes, so the reader knows why they never fight |
| Positional example with the order left implicit | §3d: annotate `(param order: …)`. Transposed arguments yield a plausible wrong answer, not an error |
| Writing the README in a different language from the codebase | §3b: use the project's own language. Headings that do not match the source read as imported boilerplate |
| Picking a side when spec verdict and code disagree | Iron rule 5: recompute decides, amend the loser; unsettleable → Contradiction Interrupt or ask |
| Standalone entry drawing the architecture from memory | bg-memory first — live panorama, then write |
| Hardcoding a project's gates/modules/metrics into this skill | They belong in that project's milestone skill; this skill stays generic |
