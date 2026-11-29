# Engineering principles — full text

> neuron-looper-engineering reference. **Read when**: entering Stage 3 IMPLEMENT for the first time in the session, and whenever two principles collide (then drill further into `core-engineering.md`)
> `SKILL.md` keeps the one-line form of every rule here; this file holds the procedure, checklists and reasons.

## Engineering Principles — binding on every IMPLEMENT

The framework and business skills govern *which conventions you write to*; these
ten govern *what counts as well-written*. They are language-neutral and hold across
modules and every `<prefix>` — each project adapts the concrete numbers and commands
(file-size ceiling, pre-commit checks, which interfaces count as external) in its
own `<prefix>-*` skills. Both IMPLEMENT and code-review measure against them each
round. Tiebreaker when they collide: **a working product beats elegance, and
simplicity beats speculation.**

1. **Architecture and domain first — design complete, implementation restrained.**
   Plan toward the ideal architecture: business goal, domain boundaries, module
   responsibilities, dependency direction, and data flow are settled before coding;
   never trade the overall design for short-term convenience. `TODO: fix properly
   later` is not a plan — if the right design is known, build it; if genuinely
   unknown, **say so and ask**. But implement with restraint: **surgical edits beat
   large rewrites** (a large rewrite needs an explicit reason); no speculative
   abstraction — no interface for one implementation, no config nobody asked for, no
   forward-only wrapper. Abstract when the **second real use case** appears; a single
   scenario is implemented directly. "Simple" never excuses a broken solution.
2. **Elegant modules.** High cohesion, low coupling; a small, stable interface hides
   the internal complexity; responsibilities, names, dependencies, and extension
   points read naturally. Split by single responsibility. Keep files under the
   project's size ceiling (default **500 lines**) — nearing it is a signal to redraw
   module boundaries, not to keep appending.

   **One core per operation — batch/multi-open and single-shot are two entries over
   the same implementation.** When an operation is repeatable (scroll N times, click a
   sequence, upload N files, image N devices), build the core around a list of steps,
   expose a batch entry that owns looping / limits / abort semantics, and keep the
   single-shot entry as the one-step case calling the same executor. Two
   implementations drift: the single path silently misses fixes made to the batch
   path. A batch-only API forces callers to wrap single calls and learn a second
   shape; a single-only API forces N round-trips and hits per-turn budgets. The same
   rule covers concurrency / multi-open: design for N independent workers sharing one
   executor with per-worker state, while single-path stays usable and is the tested
   special case. (Case: a desktop RPC exposing Click/Scroll/Drag plus a Batch tool —
   both must call one `execStep`.)
3. **Clear boundaries and data flow.** Protocol / domain / persistence / view models
   do not leak into each other; data is validated and converted **at the boundary**;
   no mutable state shared across layers. Move a concern to where it belongs rather
   than threading a special case through the wrong layer.
4. **Security and isolation on by default.** Design for many users / tenants sharing
   the system unless the project states otherwise: explicit authentication,
   authorization, and data-isolation boundaries; least privilege; every external
   input is untrusted (that includes files, uploads, and LLM output); secrets never
   enter code, logs, or responses. A process-wide "current X" (current user / case /
   tenant) is a classic isolation leak — scope explicitly per request.
5. **Designed for concurrency and failure.** Consider idempotency, races, transaction
   boundaries, timeouts, cancellation, retries, back-pressure, and resource release
   up front. Never paper over problems with unbounded retries, swallowed errors, or
   implicit shared state.

   **Release on every exit path; quiesce, then measure.** Every acquired resource
   (lock, lease, slot, quota, handle) is released on success, error, cancellation,
   timeout and abandonment, in reverse order; stop new work before reading the
   outstanding amount.

   **A bounded queue declares its bound and its overflow policy** — back-pressure,
   counted drop, or close-and-resync — and the overflow event is observable.
6. **A complete frontend experience.** Control render cost, async state, and
   concurrent requests (stale responses must not overwrite fresh ones); keep the UI
   structure clear. Every user flow covers **loading, empty, error, retry, feedback,
   and accessibility** — and an empty state must say *why* it is empty.
7. **Reuse stable business semantics and existing dependencies.** Prefer existing
   framework / substrate capabilities and modules over inventing a parallel path;
   inventing needs Stage 2 evidence that the framework lacks it. Reuse existing
   modules and capabilities, but do not abstract merely because two pieces of code
   *look* alike — when duplication is kept on purpose, a comment says why (they
   evolve independently / abstraction not yet earned). Before adding a dependency:
   check what the project already depends on → read its docs and type definitions →
   **only then** conclude it lacks the capability. When one is truly needed, prefer a
   mature, well-maintained library over reimplementing common functionality — but a
   large dependency for five lines of logic is not a reduction in complexity. When
   the project's framework already provides lifecycle, pooling or sync primitives,
   they usually cover the need.
8. **Preserve context for future maintainers.** Code, comments, tests, and
   architecture notes are a collaboration medium across time. Every non-obvious
   design decision, compatibility constraint, known defect, and temporary measure
   records its **reason, blast radius, risk, and removal condition**; tech debt links
   to a trackable item (the in-flight spec's ledger); key architectural decisions
   land in the architecture notes / decision records. No context-free `TODO`.
9. **Verifiable, observable, reversible.** Every change is behaviorally testable, its
   runtime state observable, its failures locatable, with a backward-compatibility
   and rollback path considered. Errors and logs keep diagnostic context without
   leaking sensitive data. Grow in layers: one thin vertical slice runs before
   broadening, the system still runs at the end of every layer, and every
   intermediate commit is shippable — **never trade a working product for unfinished
   complexity.**

   **Every new mechanism ships with a tested switch back to the old semantics**
   (version / capability / feature flag / optional field); no switch means no A/B
   and no rollback.
10. **Deletion over compatibility.** Internal refactors delete the obsolete path
    outright — no compatibility layer, deprecated shim, or dual write; changing a
    signature means changing every call site. Compatibility of **external contracts**
    (published HTTP/RPC endpoints, cross-node protocols, persisted formats and
    schema migrations, consumers outside this repo) is evaluated separately as a
    contractual obligation, not as indulgence of old code — and is **stated
    explicitly** before any compatibility path is added.

Details, exception clauses, litmus tests, and counter-examples live in
`references/core-engineering.md` — drill down when a principle collides with
another consideration in this round.

**Settle 7 back at Stage 2**: reuse and dependency choices are selection decisions
and belong to REFERENCE. Discovering "the framework already had this" after the code is written
is too late. Confirm it while writing the routing line of the spec.

Before entering IMPLEMENT, state in a sentence or two **which principles shaped
this round's approach** — especially what you deleted, which existing framework /
dependency capability you reused (or why none fit), whether the edit stays surgical,
and why you ordered the layers as you did. **If a principle will be
violated this round, name the tradeoff out loud rather than quietly working
around it** — the same discipline as review's "knowingly not fixing requires a
stated reason" below.
