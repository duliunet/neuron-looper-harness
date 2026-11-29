# Stage 5 — DISTILL

> neuron-looper-engineering reference. **Read when**: after SHIP, before the report
> `SKILL.md` keeps the one-line form of every rule here; this file holds the procedure, checklists and reasons.

## Stage 5 — DISTILL: reinforce the framework skills

Every module/task that ships is a chance to make the next one easier. Capture
what you learned this round so it compounds — this is how the loop gets *smarter*
over time, not just done. This runs **automatically**, no approval pause.

**Capture every slice, write on a trigger** (documentation cadence — the single source is
`neuron-looper-harness/references/doc-cadence.md`). At the end of a slice this stage only
appends to the working spec's `📝 待整理` block: at most three one-line lessons, each already
tagged with its target tier below, plus one `arch:` line and one `readme:` flag. The skills
themselves are edited when a consolidation trigger fires — the milestone closes, five slices
have been captured, or the user asks — and then all captured lines are merged, deduplicated
and written once, rewriting the section that already covers the topic instead of appending.
Two cases are written immediately as a single line: a trap the very next slice will step on,
and a statement on the next slice's path that the code contradicts. Editing up to four skills
after every small slice spends most of a slice's tokens on prose and makes the skills grow by
accretion; the tiers and the writing rules below are unchanged — they now describe where a
captured line is tagged to go and how consolidation writes it.

Split the lessons across **four** dimensions and route each to its skill. The
`<module>` is the module you worked on this round (e.g. `resolver`,
`websocket`) — **take it from the architecture note's filename**
(`docs/architecture/<module>.md`, built by `neuron-looper-bg-memory` at harness
Stage 1 and named in the spec's 🏗 grounding record), never from a directory name.
The same name drives the smoke skill routing (`<prefix>-frame-test-<module>`), so
the two tiers cannot drift apart.

- **Overall architecture & cross-cutting cautions** → `<prefix>-frame`
  Things true across the whole repo: a global architectural rule, a convention
  every module must follow, a caution that isn't specific to one module. The
  routing test: **does this lesson touch more than one module, or the framework
  as a whole? Then it belongs here.**
- **This module's specifics** → `<prefix>-frame-<module>`
  Everything scoped to the module you just built: its concrete implementation
  details, its gotchas, the API that bit you *inside this module*, its local
  conventions. Anything that isn't cross-module lands here — this is the default
  home for a round's lessons.
- **Testing lessons** → `<prefix>-frame-test-<module>` if that module smoke skill
  exists, else the base `<prefix>-frame-test`'s `references/<module>.md`; only
  cross-module / framework-wide smoke lessons go in the base body.
  A smoke-test trick, a misleading failure mode (e.g. a timeout that masqueraded
  as a real error), the exact command/envelope that finally exercised the path,
  a flaky-signal you learned to distrust. **Never append a module recipe to the
  base body** — the base is Gate 2's always-loaded entry and grows one section per
  round without bound if you do (a real note grew one section per round without bound). When a
  `references/<module>.md` passes 8 KB or ≥ 3 independent recipes, flag it for
  promotion to its own skill (done by `neuron-looper-bg-memory` Condense, not here).
- **Frontend lessons** → `<prefix>-frontend`
  Anything learned on the console/UI side: a component pattern, a real-time data
  wiring quirk, an RPC-field parsing trap, a chart/perf fix, a deploy step. Skip
  this dimension entirely if the round touched no frontend.

The overall-vs-module split is the one to get right: **cross-module or
framework-wide → `<prefix>-frame`; everything else → `<prefix>-frame-<module>`.**
Don't duplicate the same lesson into both — pick the tier it truly belongs to.

Only distill things worth keeping. If a round taught nothing new for a
dimension, skip that dimension. If the whole round taught nothing new, say "no
new lessons this round" — noise dilutes the skills.

### How to write it

1. **Target exists?** If the target skill (`<prefix>-frame`,
   `<prefix>-frame-<module>`, `<prefix>-frame-test`, or `<prefix>-frontend`)
   doesn't exist, create it as a proper skill (SKILL.md with valid frontmatter:
   `name`, `description`) before writing. Don't silently drop the lesson.
2. **Match the house style.** Read how the target skill already records lessons —
   its section structure, trigger-word conventions, comment format — and append
   in that same shape. A lesson that doesn't match the surrounding style is
   friction for whoever reads it next.
3. **Update, don't duplicate.** If a section already covers this area, extend it
   rather than adding a near-identical block.
4. **The `neuron-looper-*` family stays generic** (every member except a
   `<prefix>-looper-milestone`): write only rules that hold without the incident —
   no dates, no project / host / device / version names, no slice ids. Evidence and
   dated case law belong to the milestone's `references/case-law.md` or the spec.

### Size guard — keep skills from bloating

A skill that grows without bound stops being useful (and blows up context when
loaded). Before appending, check the target SKILL.md size against a **tolerance
ceiling** that starts at **16 KB**:

```
size ≤ ceiling            → append the lesson directly
size >  ceiling           → first CONDENSE the skill (see below), then append
condense couldn't get it under ceiling
                          → double the ceiling (16K→32K→64K→…) and try again
```

**Condensing** means: tighten wording, merge overlapping sections, factor
verbose material into a `references/` sub-file with a pointer from SKILL.md — the
progressive-disclosure pattern. The goal is to preserve every real lesson while
shrinking the always-loaded surface. Never condense by *deleting* lessons; if a
lesson is truly obsolete, note it as superseded rather than silently dropping it.

Report in the final summary: which skill(s) you appended to, and if you condensed
or raised a ceiling, say so and by how much.
