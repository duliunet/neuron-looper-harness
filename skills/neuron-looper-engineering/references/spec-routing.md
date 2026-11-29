# Stage 1 SPEC and Stage 2 REFERENCE

> neuron-looper-engineering reference. **Read when**: entering Stage 1 (before writing the spec) — it also carries the Stage-2 skill routing tables
> `SKILL.md` keeps the one-line form of every rule here; this file holds the procedure, checklists and reasons.

## Stage 1 — SPEC

Before touching code, write a spec so the target is explicit and testable.

- **Hard limit: 1000 characters.** Brevity forces clarity — if the task can't be
  pinned down in a paragraph or two, you don't understand it well enough to loop
  on it yet. Prefer a small diagram or bullet list over prose. Write it in
  the user's current language.
- Cover: the goal, the observable done-condition (what makes it "green") — copied from the
  working spec's goal card when harness passed one, never reworded, which
  layer it lives in — framework substrate (service base / task / comm / RPC /
  behavior tree) vs cluster business logic — and any constraints or non-goals.
- Do **not** pause for spec approval — write it, show it, keep going. Refine it in
  later rounds if reality disagrees.

- **A spec is one slice, never the whole plan (v19).** If the spec handed in (or
  the task you would write it from) covers more than ~3 requirement items, spans
  more than one architecture module, or cannot be proven by a single smoke recipe,
  do not start. Split it into ordered slices and write the spec for the first one
  only — goal / covered items / done-condition / regression set / the rest listed
  as explicitly out of scope — and say so. Implementing a full spec in one pass
  produces thousands of lines nobody can smoke, regress, or review: full throttle
  with no gear change. The layered-incremental-delivery principle below is the
  same rule stated as a principle; this is its hard stop.

If the goal admits multiple genuinely different interpretations and picking wrong
would waste real work, that's a "stuck" condition — pause and ask.

## Stage 2 — REFERENCE

Before writing, decide **which skill(s) govern this task**. Implementation MUST
follow their conventions — do not invent an ad-hoc approach that sidesteps them.

### The layering: framework vs business

A project may be organised in two layers: a **framework / substrate layer** shared by
several products, and a **business layer** specific to this repository. The calling
milestone names both layers and their skill prefixes in its `repo-map`; when this
skill runs standalone, infer them from the repository and confirm in one line.

- **Framework layer** — whenever the task touches shared substrate (service base
  classes, tasks, inter-node communication, RPC boundaries), load the project's
  framework skills as named by the milestone, regardless of which business prefix
  the task belongs to. A business-level RPC boundary still obeys the substrate's
  conventions.
- **Business layer** — logic specific to this repository (its domain modules, its
  frontend, its test harness) is governed by the project's own business skills,
  discovered by name (below).

A single task often spans both: load both and record both in the routing line.
The generic loop never hard-codes a framework's skill names; a project that has no
such layer simply has one row.

### Business-layer routing (`<prefix>-*`) — self-discovery

For logic specific to the cluster, don't rely on a hard-coded list — skills are
added and renamed. Instead:

1. List skills whose name starts with `<prefix>-` (or `<prefix>d-`).
2. Read their descriptions; pick the one(s) covering this task's domain area
   (a business module, the frontend, the test harness, …).
3. If two overlap, load both.

Record the routing decision in one line in the spec: which framework skill(s) and
which business skill(s) you're following, plus any external library/reference or
"no suitable reference, implementing directly" with a word on why. Don't pause
for approval — pick the obvious fits and note them. Pause only if no governing
skill exists AND the from-scratch path forks in ways the user should decide.

**External facts** (upstream API, pinned version, known bug, standard): follow
`neuron-looper-harness/references/web-research.md`; put source + version in the
routing line and the spec's `外部资料` table. A blog post is a clue; only the
upstream source or a local reproduction is a premise.
