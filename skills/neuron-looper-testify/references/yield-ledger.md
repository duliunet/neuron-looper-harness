# Yield ledger

> neuron-looper-testify reference. **Read when**: closing a tester round (append its row) · choosing the tier for an area with ledger history

## One-line form (moved verbatim from SKILL.md)

- **§7 Yield ledger**: one row per tester round in the working spec; two clean T2+ rounds drop a tier, a product defect holds T2+ for two changes.

## 7. Yield ledger — let the results tune the depth

The working spec keeps one ledger; one row per tester round.

```markdown
### Test yield ledger
| Round | Tier | Area | Wall time | Cells | Product defects | Contract / design / testability | Harness defects | Invalid runs |
```

Adaptive rules:
- An area with **two consecutive tester rounds at T2 or above and zero product defects** drops one
  tier for its next change, unless that change touches a public surface.
- An area where a tester round **found a product defect** stays at T2 or above for its next two changes.
- A round whose harness defects outnumber its product findings is reviewed: the suite itself needs work.
