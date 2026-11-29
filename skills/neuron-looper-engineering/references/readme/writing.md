# What the README is for, its skeleton, extension-point section, trap-shaped details

> neuron-looper-engineering readme reference (`references/readme.md`). **Read when**: before writing or restructuring any README section

## 3. What the README is for (read this before writing a line)

**The README is a product-facing page, not a project journal.** Its reader is
someone who just found the repo and wants to know: what is this, how is it put
together, how do I build something with it today. That reader is served by
architecture, development model, core mechanisms, and **runnable examples**.

**Iteration history is out.** Per-round bug fixes, milestone tables, spec verdict
tables, gate/test result tables, changelogs — none of it belongs on this page. Not
because it is worthless, but because it is **written for a different reader** (the
team, the next loop) and it grows without bound. A README that accretes one row per
round drowns the parts a newcomer needs, and the drowning is silent: nobody deletes
anything, the page just stops being read.

**Out ≠ deleted — redirect it.** Every category moved off the page keeps exactly one
pointer line near the top, naming where it now lives:

| Category | Where it belongs | On the README |
|---|---|---|
| Fault history, version stream, per-round fixes | The repo's own changelog block or `CHANGELOG` | One pointer line |
| Milestone × spec verdicts, in-flight topics | The spec directory | One pointer line |
| Gate results, A/B numbers, raw logs | `runs/` archives | One pointer line |

A single line such as *"fault history and version stream live in `<path>`, not on
this page"* does the whole job — and it also tells the next loop where to put things,
which is why the pointer must not be dropped.

**Test the section you are about to add**: *would a newcomer trying to build
something with this project read it?* Yes → it belongs. Only the team or the next
loop would read it → it belongs somewhere else, with a pointer.

## 3b. Default skeleton (a starting point to adapt, never a form to fill)

Organize the page the way a well-run open-source project organizes its front page:
tagline first, architecture before detail, structure before deep-dive, then usage
with examples people can actually run.

> **Language**: this skill is written in English so it can be shared as-is, but the
> README it produces is written in **the project's own language** — the one its
> source comments, commit messages and docs already use. Headings below are English
> placeholders naming each section's *job*; translate them into that language when
> you write. A page whose headings do not match the codebase's language reads as
> imported boilerplate.

```markdown
# <project name>
> version / language / defining properties (single binary, no deps…)  ← "badges" line
> Scope: <what this page covers>
> <pointer line: history / specs / archives live elsewhere>

## 0. One-liner      what it is and what it gives you, in a sentence or two
## 1. Architecture   overall topology + main data flow (ASCII or mermaid, node
##                   labels in the project's language), then a module map table
##                   (directory → responsibility → key symbols)
## 2. Extension      the extension model: how someone plugs their own code in,
##      model        the signature rules they must obey, the framework
##                   capabilities they get for free                    (see §3c)
## 3. Demo           ★ from zero to a working call — copy-paste runnable,
##                   each snippet with its expected output
## 4. <domain>       the project's real capabilities, grouped by what a user
##      capabilities wants to do, each with the command or code that does it
## 5. Flags/config   the switches that matter, as a table
## 6. Build & layout how to build, what lands where
```

**Adapt it.** Section count, order, and naming follow what the project actually is:
a library leads with API and examples; a service leads with deployment and
endpoints; a framework leads with its extension point. **Adding a section the
project does not have is worse than omitting one it does** — an empty heading reads
as a gap in the product, not a gap in the document.

Section-writing notes:

- **§1 architecture diagram**: owned by `neuron-looper-bg-memory` (source ①) —
  embed its panorama diagram, condensed to README altitude, rather than hand-drawing
  a rival map. This skill's only additions: verify every kept node is a mechanism
  alive this round, and annotate data-flow direction plus the communication medium
  (RPC / channel / disk) if the panorama lacks them.
- **§2–3 development model and demos**: this is where depth earns its place. A
  newcomer's first hour is spent here, so **every example must be copy-paste
  runnable and show its expected output**. An example that cannot be run is worse
  than none: it looks like documentation while functioning as a trap.
- **§4 capability sections**: organize by **what the user wants to do**, not by the
  internal module that implements it. The reader arrives with a goal, not with your
  package layout.
- **Depth is fine; hollowness is not.** A sentence you cannot back with a
  `file + symbol` gets deleted. Long is acceptable when every paragraph is load-bearing.

## 3c. Writing an extension-point section (the highest-value page in the README)

If the project has plug-in points — vendor drivers, detectors, codecs, backends,
rule packs — this section is what a newcomer reads first and what a maintainer
re-reads at every new plug-in. Four parts, in this order:

1. **Why the seam exists**, in one sentence — what varies, and what stays common.
   *"Export formats differ per vendor, but the extraction target is identical; a
   driver only maps vendor format → unified `Section`, while dedup / graph write /
   provenance all live in the common layer."*
2. **The recipe as a single bolded formula**, naming every mandatory step and
   ending with the cost to the common layer:
   `Adding one = new dir <path> + implement <Interface> + register in init +
   blank import in main — not one line changes in the common layer.`
   State how dispatch happens (auto-claim probe, config entry, build tag).
3. **A table of what already exists**, one row per implementation, each row naming
   its *distinguishing* trait — not a restatement of its name. Include how far each
   one's coverage extends when partial (`covers A, B pending`); a reader must be
   able to tell "supported" from "supported for my case".
4. **The mutual-exclusion / precedence rule**, spelled out. Whenever several
   implementations self-select, the reader needs to know why they never fight:
   name the concrete discriminator each one probes.

Two hard rules for this section:

- **Keep the count in the prose in sync with the table.** A line reading
  "three drivers are supported" above a four-row table is the single most common
  rot in this section — the table gets a new row, the sentence does not.
  Grep the count sentence every time the table changes.
- **Every row must be traceable to a directory that exists this round.** A row for
  a planned-but-unwritten implementation turns the table from a map into a wish list.

## 3d. Argument order, and other trap-shaped details

When a call's parameters are positional and easy to transpose, **write the order
explicitly next to the example** — `(param order: caseID, query, limit, ownerID)`.
The same applies to any detail that is invisible until it bites: units (seconds vs
ms), 0- vs 1-based indices, whether a path is absolute, which field is optional.

These annotations are the cheapest thing in the README and the highest-signal:
they are written by someone who already lost an hour to it. A reader who transposes
two arguments gets a plausible-looking wrong answer, not an error — exactly the
failure a doc is supposed to prevent.

**Where real numbers exist, quote them.** An example annotated with the scale it was
actually measured at (`real case: 6,171 nodes / 13k edges / 92k messages`) tells the
reader this path runs on production data, not on a toy fixture. Cite measured values
only — a number you did not measure is worse than no number.
