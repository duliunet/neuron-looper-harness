# Stage 1 Ground and Gate 1 convene ruling

> neuron-looper-harness reference. **Read when**: entering Stage 1 (before invoking bg-memory)
> `SKILL.md` keeps the one-line form of every rule here; this file holds the procedure, contracts and reasons.

## Stage 1 — Ground (`neuron-looper-bg-memory`)

**Ground on what the kind needs** (`references/work-kinds.md` §2): code → the bg-memory panorama below; design → earlier specs and architecture notes on the topic (plus the panorama when code exists); ops → a read-only probe of the live state taken this turn; **research / docs with no product-repo edit → the §2a fast lane (three heads only — do not run a full bg-memory redraw)**; research/docs that leave the fast lane → what the spec, notes and case law already hold (case law by `grep` on the named mechanism only — `references/read-budget.md` §1), or the code/system described. Every kind runs the recall scan (work-kinds.md §3) first, so earlier closed work on the same topic is read before anything is re-derived.


**Code reuse / skip (work-kinds.md §2b.2).** When a `🏗 奠基记录` exists for this slice, or same-slice resume with panorama still on disk and scope unchanged: do **not** redraw the module panorama. Gate 1 facts label `grounding: reuse` (or `grounding: delta` per doc-cadence) and cite the record / panorama path. A clear direct-engineering ask (§2b.1) likewise starts from the three heads (panorama head · architecture-note heads · 在办 head) unless a load-bearing claim needs a full pass.

**Fast lane short-circuit.** When work-kinds.md §2a applies, Stage 1 is: recall scan → panorama head → architecture-note heads → 在办 head → proceed to Gate 1 with default convene ruling `none`. Do not ★EXPLICIT INVOKE★ `neuron-looper-bg-memory` first; do not read a whole milestone skill; do not call `neuron-looper-initialize`. Missing head + load-bearing claim → say so in Gate 1 facts and fall back to the full pass below for that module only.

**Full pass (code, and any kind that left the fast lane).** Run `neuron-looper-bg-memory` on the module(s) the requirement touches, **before any judgment about convening is formed**. Scope the recall to the requirement: the panorama must cover the architecture placement, internal data flow, communication layers, and core data structures that the requirement will actually touch — not an unfocused tour of the whole repo. Multiple modules touched → recall the primary one fully, the others as one-line placements.

The output follows that skill's own contract (three-section markdown panorama + drift reconciliation, written to disk). Its drift section is the pipeline's early-warning system: a note-vs-code mismatch on the touched path is itself a signal for the convene ruling.
A Stage 0 doc drift check alert (read-only) that was hung on `gate1.pending` is the same class of signal: resolve or explicitly defer those pending rows before treating the path as drift-free; the probe never rewrites notes or code.

**Full pass vs delta grounding** (documentation cadence, `neuron-looper-harness/references/doc-cadence.md` §4): the first slice of a milestone that touches a module gets the full pass above. Later slices on that module read the architecture note plus the `arch:` lines captured since it was last reconciled plus `git diff --stat` on the module paths, and record `grounding: delta`. Fall back to the full pass when the note is missing or unmarked, when the diff holds commits that are not this milestone's own slices, when a contradiction surfaced, or when the slice enters a part of the module no earlier slice touched. Redrawing the same module's panorama before every small slice is the single largest documentation cost in the pipeline and buys nothing the note plus the delta does not already give.

**Why this is a hard stage, not a step** (real incident, abstracted): a chairman read a "nothing matched" label off a rendered report and told the user, as fact, that the matching mechanism scored zero across the whole dataset — then scoped the whole Motion around that. The stored artifact simply predated the feature and lacked the field entirely; the live recomputation returned hundreds of matches. Two of three proposals inherited the false premise. A bg-memory pass on that module would have surfaced the stored-artifact/feature-version skew before the Motion was ever written.

## Gate 1 — Requirement alignment + convene ruling (user confirms before anything spawns)

With grounding on disk (full panorama, **or** the three heads from the research/docs fast lane), the chairman posts one compact block and waits:

1. **Restatement**: the goal row of the goal card quoted, plus the issue as one sentence (the Motion / the mechanism in question / the feature goal), grounded in the panorama rather than impressions; the done-criteria listed under it.
2. **Scope**: which files/modules are in the evidence arena, what is explicitly out of scope.
3. **Fact labeling**: every fact handed downstream is labeled with how it is known. A number read from a live query is evidence; a number inferred from rendered UI or a stored artifact is a hypothesis — mark it `[UNVERIFIED]`. External facts carry `[EXT]` + source, version and date (`references/web-research.md`); a blog claim never outranks a local read. Reviewers treat chairman-supplied facts as ground truth and will not re-check them unprompted.
   **Root-cause claims** cite the confirming evidence (live log anchor / repro / `file:line`) **and** list every existing defense on the failing path (timeouts, watchdogs, cancels) plus the log counts of their anchors; the claim must explain why each defense did not fire. A defense left unexplained, or a 0-hit anchor the mechanism predicts should fire, falsifies the claim. Optional shape: a `json root-cause` block (`gate-contracts-detail.md`).
3a. **Genome seed** (mandatory on every lane, incl. the §2a / §2b fast lanes, `tweak` and a bugfix written from a spec): before the restatement, reverse-lookup the task's and spec's core entities — names, the 旧称 (former-names) column and partial names — in `<inst>/references/<prefix>.genome.md` (fallback `terms.md`), and record `gate1.genome_seed` with four lines; a missing line → Gate 1 not passed:
   - `matched`: 1–5 rows — name + decision method + thresholds — or `none: <grep evidence>`;
   - `lineage`: the parent chain up to the root, one sentence on the long-term invariant;
   - `impact`: sibling or descendant rows the change could break;
   - `relation`: the spec implements / refines / modifies those rows; conflict yes / no.
   A bugfix names which matched row's decision method or threshold the bug violates. A spec-vs-genome conflict → Contradiction Interrupt (`references/contradiction.md`).
   **Old-spec drift (lazy repair).** When the task cites or reopens an older spec, also fill `drift`: compare the spec's copied Terms table with the current genome (`python3 neuron-looper-core/scripts/term-gate.py <prefix.genome.md> --spec <old spec>`; by hand without Python). A spec without a Terms table is checked by the entity lookup above. Old spec stale → refresh its cited rows or add a one-line banner before deriving the approach; never fix code from stale wording. Code evolved and the genome row is behind → Contradiction Interrupt, candidate to the user; never edit a row silently.
4. **Convene ruling**: court or direct loop, with a one-line justification against the table below.
5. **Ask the user to confirm or correct. Do not proceed until confirmed.** (Recap first — move 10; and
   the question is a row in the spec's pending-decisions queue before it is a panel.)

### Ruling table

| Signal (panorama + requirement) | Ruling |
|---|---|
| "I can't understand this mechanism / lost the big picture"; or Stage 1 found drift with disputed readings of the code | **Comprehension court** — 3 independent readers |
| "AI claims X and I can't judge if it's right", and verifiable ground truth exists | **Verification court** — 2 debaters (`neuron-looper-crew/references/debate.md` protocol) |
| New feature where the design could run away: multiple plausible approaches, cross-module blast radius, or speculative-complexity risk | **Design court** — 2 proposers + 1 YAGNI reviewer |
| Two authoritative sources fight each other on a checkable fact (spec vs backtest, note vs code, claim vs recompute) | **Contradiction Interrupt** — provenance check, then auto-convened Verification court; no confirmation wait |
| Touch surface is small and well understood, one evident approach, no drift on the touched path | **No court — direct loop** (skip to Gate 2) |
| Research/docs fast lane (work-kinds.md §2a): three heads gathered, no product-repo edit, no contradiction/drift dispute on those heads | **No court — default** (confirm Gate 1, then do + `▶ 结论记录`; do not convene to compensate for skipping a full panorama) |

The ruling leans on evidence grounding produced (panorama or the three fast-lane heads): a clean, drift-free, single-approach path does not deserve a court. When the ruling is genuinely unclear, ask the user one question — never guess.
