> neuron-looper-engineering reference (formerly the standalone readme skill). **Read when**: reconciling the repo-root README against current code after a milestone ships (Stage 8), or a docs slice rewrites that README.

# Neuron Looper README (README panorama synchronizer)

> **Output language.** This skill is written in English, but everything it emits —
> README prose, diagram node labels, the conversational delivery summary — is
> written in the user's current language (`neuron-looper-core/references/language.md`;
> an existing README keeps its language). English here is for the instructions.
>
> **Genericity.** This skill is project-agnostic by design. It names no
> project's modules, gates, smoke skills, or metrics — all of that arrives from
> the invoking milestone loop or is discovered live in the repo. If you find
> yourself writing a project-specific rule here, it belongs in that project's
> milestone skill, not in this one.

## 0. Position in the family & when it runs

```
<prefix>-looper-milestone tail chain:
  SHIP → corpus sync → arch diff diagram (bg-memory)
                              │
                              ▼
                 ★Stage 8: this skill★  reconcile repo-root README.md
                                        against the current code
```

Two entries:

| Entry | Trigger | Difference |
|---|---|---|
| **Milestone tail** (default) | Stage 8 of any `<prefix>-looper-milestone` | The bg-memory panorama/diff and this round's change ledger are already on hand — **consume them, never re-scan / re-run** |
| **Standalone reconcile** | User says the README has drifted from the code, or asks for a README refresh | No fresh panorama → first ★EXPLICIT INVOKE★ `neuron-looper-bg-memory` on the main module(s), then proceed |

**When the milestone tail actually runs it** (documentation cadence, `neuron-looper-harness/references/doc-cadence.md`): at a consolidation trigger, not after every slice, and only if at least one captured slice carries `readme: yes` — a reader-facing change to usage, a capability, the architecture picture or a flag. **The flag is a marker, not a trigger**: a small slice ships with its captured `📝 待整理` line only; README and architecture diagrams wait for the milestone / whole-slice close. If no captured slice carries the flag, the stage is skipped and the spec records `README: skipped — no reader-facing change`; a run of internal refactors and bug fixes should not cost a README reconcile each.

**Why README earns its own stage**: skill corpus serves the next AI session,
architecture notes serve design recall — but README is the **first entry point
shared by humans and AI alike**: a cold-started session, a collaborator taking
over, your future self. A rotten README costs the same as drifted skill corpus:
the next round amplifies it into design errors.

## 1. Iron rules

1. **Write only after SHIP** — README records facts, not intentions. Describing
   "current state" before the change has landed is hallucination by schedule.
2. **Current code is the only source of truth** — carried-over sections are not
   exempt: spot-check key claims per section by grepping symbols live; every
   historical conclusion (including the previous README itself) is a stale lead.
3. **Reference by `file + symbol name`, never line numbers** — line numbers
   drift every commit while symbol names hold (family evidence: 20/20 pinned
   line numbers drifted, 20/20 symbol names survived). A pinned line number
   writes next session's misdirection into the corpus.
4. **Every example must be copy-paste runnable, with its expected output** —
   commands, flags, and snippets are re-checked against the current code and, where
   cheap, actually executed. An example that no longer runs is worse than no example:
   it reads as documentation while functioning as a trap, and it is the single
   fastest way to lose a newcomer.
5. **Never silently pick a side** — when old README prose / spec / code fight
   over a checkable fact: recompute live where possible, let the live result
   win, **and amend the losing artifact** (README or spec) in the same pass;
   when it can't be settled, run the `neuron-looper-harness` Contradiction
   Interrupt or ask the user. Never invent a bridging explanation that lets
   both sides be true.
6. **Content whose reader is not a newcomer moves out, with a pointer left
   behind** (§3). Iteration history, per-round fixes, spec verdicts, and gate numbers
   are all real and all belong elsewhere. **Moving is not deleting**: route it to its
   home (creating that file if the repo lacks one), leave the one-line pointer, and
   report what moved. **On a borderline call, move rather than delete** — a wrong move
   costs a pointer line, a wrong delete costs evidence. Depth about architecture and
   mechanisms stays — that is what the page is for.

## 2. Input collection (three sources, independent — gather in parallel)

**Source ① — architecture panorama**: the bg-memory output just written by the
milestone's arch-diff stage, plus the long-lived notes under
`docs/architecture/`. **Diagram/panorama content is `neuron-looper-bg-memory`'s
responsibility, not this skill's** — this skill embeds, trims, and dates that
output; it never draws an architecture map of its own from scratch. On the
standalone entry, invoke bg-memory first to produce it.

**Source ② — spec directory**: probe in order `.vscode/docs/` (the `.vscode`
may be a symlink, and may hang at the workspace root rather than the repo
root) → `<repo>/docs/` → `docs/`. Specs no longer produce a README table (§6);
they serve two purposes here: **confirming the pointer line's target path is
real**, and supplying background when a mechanism section needs rewriting.
Read a spec's **verdict status from the document body** (landed / in-flight /
vetoed / retired) — never guess from filenames — so a section is not written
around a mechanism that was vetoed or has already been retired.

**Source ③ — what this round changed**: from the invoking milestone loop, take
the **change ledger** (files + symbols + what the logic now does) — not its gate
results. Gate numbers no longer enter the README (§6); the ledger is what tells you
**which README sections are now stale** and must be rewritten in step 2 below.
On the standalone entry there is no ledger: fall back to `git log` since the
README's last update to find the touched areas.

## Read-on-entry table (progressive disclosure)

**Rule of the next read**: on entering a row's moment, the next tool call is a `Read` of that file — unless it was read in this session after the last context compaction.

| Moment | Read |
|---|---|
| Writing or restructuring any section (§3–§3d) | `references/readme/writing.md` |
| Reconciling an existing README (§4–§6) | `references/readme/update.md` |
| Before declaring done (§7) | `references/readme/mistakes.md` |
