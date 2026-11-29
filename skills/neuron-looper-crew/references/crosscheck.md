> neuron-looper-crew reference — crosscheck mode (formerly the standalone crosscheck skill). **Read when**: fanning out independent work whose reports must corroborate, or a verifier is paired with an implementer.

# Multi-Agent Orchestration and Cross-Checking (neuron-looper-crew · crosscheck mode)

Purpose: an orchestration handbook for fan-out — split perspectives so two workstreams produce independent evidence, write colliding prompts, adjudicate disagreeing reports. Cross-checking is a by-product of independent work, never the goal.

| Moment | Read |
|---|---|
| Deciding whether / how to split (§0 positioning · §1 colliding splits · §2 independence constraints) | `references/crosscheck/positioning.md` |
| Writing the prompts · collecting reports · report honesty · anti-patterns · case law (§3–§7) | `references/crosscheck/prompts-and-adjudication.md` |
| Two-phase teamwork mode (blind `inherit`/`share` isolation → board reveal & live collision) | `references/crosscheck/teamwork-two-phase.md` |

Fatal rules: ① Never spawn an agent purely to "double-check" another; independent work first, independent evidence second. ② The verifier builds ground truth first without reading the implementation, and never waits on the implementer. ③ Both sides get the same field evidence, measured vs. inferred marked, and the same completion criterion. ④ The main agent keeps every adjudication; subagents supply numbers, not conclusions. ⑤ Spawning removes no gate; the report states invocation receipts (✓/✗) and who found what, how.
Rest: see the read table — on entering a row, the next tool call is a `Read` of that file (skip if read this session after the last compaction).

## Sections (one-line form)

- **§0 Positioning**: a handbook, not a licence to double-check; adjudication stays with the main agent; no gate removed.
- **§1 Colliding splits**: cut perspectives so the two tasks measure the same quantity for their own reasons.
- **§2 Three independence constraints**: ground truth before reading the implementation · launch both at once · same field evidence including your own unproven inference.
- **§3 Prompts**: same evidence, same completion criterion, one claim per agent, ground truth independent of the other side.
- **§4 Adjudication**: disagreement is investigated with evidence, not averaged.
- **§5 Honest report**: invocation receipts; who found what, by which method.
- **§6 Anti-patterns · §7 Case law**: see the reference.
- **§8 Two-phase teamwork mode**: Phase 1 blind isolation (implementer in `share`, verifier in `inherit`, sealed ground truth before any peer peek) → Phase 2 board reveal & live `@mention` collision on discrepancies, coordinator adjudicates (`references/crosscheck/teamwork-two-phase.md`).
