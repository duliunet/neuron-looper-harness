# Distill mode — write or update the architecture note

> neuron-looper-bg-memory reference. **Read when**: distill mode, and at a doc-cadence consolidation

## Distill mode: write or update the architecture note

When the user wants design decisions recorded (either at design completion, or to
correct the note after a drift reconciliation), write to
`docs/architecture/<module>.md`.

**Record only what the code cannot tell you** — that is the note's sole reason to
exist. Anything step 1 can scan live (code skeletons, function lists) must not be
copied into the note: it will go stale immediately and become a source of drift.
What the note should hold:

- **Why it was designed this way**: the tradeoff made, which alternatives were
  rejected, and why (e.g. "reporting direction flipped from push to pull, because…")
- **Traps hit**: where things went wrong, and why the code takes a roundabout path
- **Key constraints / preconditions**: e.g. "each key belongs to exactly one node, no active-active"
- **Open questions**: things not yet settled, awaiting real trading experience

The note template is in `references/note-template.md`. If a note already exists,
incrementally update the relevant subsection rather than rewriting the whole file
(surgical: touch only what must change). After writing, it will show up in
`git status` — tell the user this is expected (the note lives in git and evolves
alongside the code).

---
