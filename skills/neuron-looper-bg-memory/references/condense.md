# Condense mode — milestone-skill diet

> neuron-looper-bg-memory reference. **Read when**: condense mode

## Condense mode: milestone-skill diet (this skill owns it)

When a `<prefix>-looper-milestone` skill grows too long, **this skill is the
designated condenser** — the milestone loop itself never self-edits for length.
The same applies to the smoke base `<prefix>-frame-test` (skeleton v14): when it is
asked to promote module sections into `<prefix>-frame-test-<module>` or
`references/<module>.md`, classify every legacy section by the **architecture notes'
§① file/symbol ownership** (`docs/architecture/<module>.md`), not by section titles
or directory names; the promoted skill takes the note's exact filename as `<module>`.
A recipe whose symbols appear in no note is a tombstone — flag it in the cut list,
do not move it.
Default target: **≤30KB** (the skill-size guideline, user ruling) unless the user names a
different number. This is a four-pass procedure, not a single rewrite.

### Pass 1 — Inventory (measure before cutting)

```bash
wc -c <skill>; grep -n "^## \|^### " <skill>          # section map
```

Classify every block into exactly one bucket:

| Bucket | Fate |
|---|---|
| Skeleton (stage chain / disciplines / verdict tables / checklists) | **Untouchable** |
| Case law (incident narratives) | Compress to trap→fix rows |
| Veto evidence (failed A/B verdicts) | Compress to one line: verdict + date + commit + revisit-condition |
| Perishable numbers (metrics, sizes, counts) | Delete, or date-stamp if load-bearing |
| Duplicates (same lesson told twice in different sections) | Merge into the canonical spot |
| Stale-suspect (claims that may no longer match the code/spec) | → Pass 2 |

### Pass 2 — Verify (the freshness audit, applied to prose)

For each stale-suspect claim: grep current code (live / tombstone / dead) and
check the latest working spec. Outcome per item: **KEEP / COMPRESS / DELETE /
ASK**. An item lands in ASK — never silently decided — when it is any of:

- a user-pinned rule whose current validity the condenser can't judge
- veto evidence whose "when to revisit" condition might be live right now
- a claim where code verification is inconclusive (symbol gone but semantics
  possibly renamed)
- direct user quotes / decisions whose reuse value only the user knows

### Pass 3 — Push Q&A promptly (human-in-the-loop protocol)

**Push the ASK bucket to the user as soon as Pass 2 finishes — not at the end,
and never resolve it yourself.** Use the interactive question tool when the
environment provides one; otherwise a numbered inline list. Format per item:

```
[condensed one-line summary of the block]
Why uncertain: <one line>
Options: keep as-is / compress to one line / delete
```

Batch into one round of at most 3–4 items (a second round only if the first
answers spawn new questions). While waiting, proceed with the KEEP/COMPRESS/
DELETE work that doesn't depend on the answers.

### Pass 4 — Execute + acceptance

Apply the cuts, then show the user a **cut manifest before committing**:
before/after byte counts, per-section deltas, the list of deletions (each with
its Pass-2 verification evidence), and where each compressed item now lives.
One confirmation, then a single commit whose message carries the manifest
summary.

Self-check: skeleton byte-identical where unchanged; zero undated deletions;
every ASK item resolved by the user, none by the condenser; target size met or
the shortfall explained.
