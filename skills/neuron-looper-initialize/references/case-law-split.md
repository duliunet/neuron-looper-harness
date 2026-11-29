# Case law outside SKILL.md — generator reference

> **Read when**: generating or upgrading a milestone (step ③ and upgrade v17). Not copied into the generated skill; the generated ship.md carries the short Stage-6 form.

### Case law lives outside SKILL.md — the shareable/confidential split (v17)

**The problem this solves.** A mature milestone's case law is two things fused into
one paragraph: a **transferable lesson** ("a signal used as proof-of-life may get
*denser* under the very failure it should detect") and the **project evidence that
purchased it** (commit hashes, incident timelines, internal symbol names, customer
sites, the user's verbatim rulings). The first survives a change of employer; the
second must never leave it. Field measurement: across five mature milestones, keyword
scanning for company identifiers found 22 lines — while the actual confidential mass
sat in the case-law sections, which contain **no greppable marker at all**. Any
sanitisation that works by matching strings therefore fails silently, and the file
cannot be shared, reviewed by an outsider, or opened on a personal machine.

**The split is structural, decided at generation time — never a later cleanup.**

```
<prefix>-looper-milestone/
├── SKILL.md                     ← skeleton · stages · gates · GENERAL red lines
│      "§N 判例 → references/case-law.md"   (pointer lines, always present)
└── references/
    ├── case-law.md              ← verdicts · veto evidence · incidents · commits
    └── repo-map.md              ← repo paths · remotes · build args · owners   (only if the
                                    project spans repos or needs absolute paths)
```

**Three drawers, not two.** Case law is *purchased evidence* — append-only, read at
Gate -1. A repo map is *runtime coordinates* — it changes as the project moves, and
every round reads it. Both are confidential; only their lifecycle differs, which is
why they are separate files rather than one appendix.

| Drawer | Holds | Lifecycle |
|---|---|---|
| `SKILL.md` — **shareable** | stage chain, gates, disciplines, verdict-table format, slot names, routing tables, thresholds; **red lines stated domain-neutrally** (the mechanism with the incident stripped); error-checklist rows phrased as rules | evolves with the skeleton |
| `references/case-law.md` — confidential | dated verdict entries, concluded A/B numbers, veto records with coordinates (`commit · data · accounting`), the incident behind each checklist row, user rulings verbatim | append-only, never rewritten |
| `references/repo-map.md` — confidential | repo paths + remotes, build/packaging arguments, cross-product consumer matrix, owners and role assignments, read-only dependency notes | rewritten whenever the project moves |

**Absolute paths and real names never appear in `SKILL.md`.** Command examples
reference a variable (`cd "$<PREFIX>_REPO"`) that `repo-map.md` defines at its top;
people are referenced by role ("the tester", "the A-line owner") and `repo-map.md`
maps role → handle. A new machine, a moved checkout, or a changed owner is then a
one-line edit in one file, and `SKILL.md` stays machine- and org-independent — which
is the same property that makes it shareable.

**The load-bearing rule: a lesson is promoted into `SKILL.md` only after it is
rewritten to stand without its evidence.** "Anything used as proof-of-life must be
checked for whether the failure mode makes it *more* frequent" belongs in the
skeleton; "commit `<hash>` — `<internal symbol>` kept refreshing liveness with
retry frames on the `<customer>` link" belongs in case-law.md. Same lesson, two
altitudes. If a red line cannot be written without naming a symbol or an incident,
it is not yet a red line — it is a case-law entry, and it stays there.

This does **not** weaken discipline 1 (code is the only source of truth) or the
veto-coordinate rule: coordinates still get written, just in the file that holds
the evidence. Gate -1 reads `references/case-law.md`; the pointer line in
`SKILL.md` is what makes that path discoverable rather than folklore.

**Consequences to wire into the generated skill:**
- Stage 6 (corpus write-back) names `references/case-law.md` as the landing file
  for verdicts and veto records, and `SKILL.md` only for a promoted red line.
- Gate -1 (corpus freshness) reads the external file for veto records.
- The condenser (bg-memory Condense mode) owns `references/case-law.md`'s length,
  not `SKILL.md`'s.
- Sharing the skill means shipping `SKILL.md` alone. The generated file says so in
  one line, so a future session does not have to re-derive the boundary.

