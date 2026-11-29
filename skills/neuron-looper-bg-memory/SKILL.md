---
name: neuron-looper-bg-memory
description: "Rebuild a module's panorama (placement / data flow / progress) against its architecture note and flag drift; also distills decisions and condenses or splits bloated skills. Manual."
---

# Design Memory (neuron-looper-bg-memory)

> **Output language.** This skill is written in English, but everything it emits
> to the user — the panorama file, diagram node labels, and the conversational
> summary — is written in the user's current language (`neuron-looper-core/references/language.md`).
> English here is for the instructions; machine-key headings stay verbatim.

## What this skill solves

Some time after a backend, frontend, or full-stack module design is finished, all that's left in
your head is a vague impression: how did the data flow, why was it built this
way, how far did it get — all gone. The code is still there, but **code only
tells you "what it is now"; it cannot tell you "why it was done this way" or
"how far it got".**

So recall here means two streams of information overlaid:

```
   Current code (Go skeleton + TS skeleton)          Persistent note (docs/architecture/<module>.md)
        │  what it is now: data flow/types/methods/      │  what code can't say: why / traps hit / decisions /
        │  RPC fields consumed by the page              │  which files belong to this module (both stacks)
        └───────────────────┬────────────────────────────┘
                            ▼
      three-section panorama + drift highlights (what the note claims vs what the code does)
```

**Notes drift** — code changes and the note doesn't keep up; that's the norm. So
recall must never blindly trust the note: scan the code live, reconcile the two,
and call out the mismatches. Those mismatches are precisely the most valuable
part of the recall (you think it's still A; it's actually been B for a while).

## Three modes

| User's intent | Which path |
|---------|---------|
| "help me recall / re-familiarize with module X", "how does this thing work", "how far did it get" | **Recall mode** (the main path, below) |
| "update the architecture note for X", "write this decision down", "the design is done, let's capture it" | **Distill mode** (at the end) |
| "the milestone skill is too long, condense it", or any `-looper-milestone` skill has grown bloated | **Condense mode** (at the end) |
| "split this skill by module", or a smoke base / frame skill must be broken into base + `<prefix>-*-<module>` pieces (looper skeleton v14 delegates this here) | **Split mode** (at the end) |

**Cadence when invoked automatically by a loop** (`neuron-looper-harness/references/doc-cadence.md`): a standalone request always runs in full. Inside a milestone, a harness grounding pass on a module already grounded by an earlier slice is a *delta grounding* (the note + captured `arch:` lines + a diff stat — no three-lane collection, no new panorama file), and the before/after architecture diff is drawn once per milestone (baseline commit vs HEAD), at consolidation — not once per slice.

When you can't tell, default to **recall mode** — a confused user wants to see
the whole picture first, not to write documentation first.

---

## Read-on-entry table (progressive disclosure)

**Rule of the next read**: on entering a row's moment, the next tool call is a `Read` of that file — unless it was read in this session after the last context compaction.

| Mode | Read |
|---|---|
| Recall (default) | `references/recall.md` |
| Distill | `references/distill.md` (+ `references/note-template.md`) |
| Condense | `references/condense.md` |
| Split | `references/split.md` |


## Pre-completion self-check

- [ ] The recall map was **written to a md file in the working directory**, not
      just printed into the conversation
- [ ] Only markdown files were produced — no web server, no Python scripts
- [ ] All three sections are present (placement / data flow / progress); none missing
- [ ] Every node in the data-flow diagram resolves to a real `function name + file
      name`, with no vague placeholders
- [ ] Progress came from actually reading the in-flight spec, not from impressions
- [ ] Concept names in the map and diagram use the milestone genome's names (`<prefix>-looper-milestone/references/<prefix>.genome.md`, fallback `terms.md`); a node or section tracing to no row is listed as an orphan in the drift report, never renamed or coined silently
- [ ] Module kind (backend / frontend / full-stack) was stated; full-stack modules carry the
      cross-stack contract table; `§一` lists owned files for both stacks
- [ ] `<module>` reuses an existing note's filename when one exists — no synonyms coined
- [ ] If a note exists, drift reconciliation was done; if not, the user was asked
      whether to capture one
- [ ] The close named "what deserves attention right now" rather than stopping at
      "the diagram is done"
