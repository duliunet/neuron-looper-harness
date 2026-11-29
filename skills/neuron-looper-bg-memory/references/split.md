# Split mode — base + per-module pieces

> neuron-looper-bg-memory reference. **Read when**: split mode

## Split mode: break a bloated skill into base + per-module pieces (this skill owns it)

Looper skeleton v14 routes smoke recipes and distill lessons per module and names
this skill as the only splitter — a smoke base or frame skill never self-splits.
Condense makes one skill smaller; Split makes one skill into several. They share
Pass 1/2 discipline but Split classifies by **module ownership**, not by bucket.

1. **Inventory** the skill's section map (`grep -n "^## \|^### "`, byte per section).
2. **Load the boundaries**: every `docs/architecture/*.md` `§一` owned-files list (both
   stacks). That list, not section titles or directory names, decides where a section
   belongs. If a touched module has no note, run Recall + Distill first to create one —
   never invent a module name for the split.
3. **Classify each section**: universal (build entry / topology / port probe / cleanup /
   cross-module iron rules) stays in the base; module-owned sections go to
   `<prefix>-frame-test-<module>` or `<prefix>-frame-<module>` when that skill exists or
   the v14 threshold is met (**> 8 KB or ≥ 3 independent recipes**), else to the base's
   `references/<module>.md`; a section whose symbols appear in **no** note is a
   **tombstone** — list it, do not move it.
4. **Verify before move** (Pass 2 discipline): grep every symbol a moved section cites;
   dead symbols get a dated death note in the destination, not a silent copy.
5. **Manifest before commit**: per-section destination, byte deltas, tombstone list, and
   the routing table the base will carry (`module → skill | references file`). One user
   confirmation, then one commit whose message carries the manifest summary. The base
   keeps a one-line pointer per moved section.

Self-check: base body contains no module-specific recipe afterwards; every promoted skill
has valid frontmatter and uses the note's exact filename as `<module>`; routing table
covers every module that received content; zero silently moved dead symbols.
