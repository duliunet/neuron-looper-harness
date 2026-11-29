# Core Engineering Principles — full text

> **Read when**: two principles collide, or a principle needs its exception clause.


The "Engineering Principles" section in SKILL.md is a condensed index of this
file. Here you get the details, the exception clauses, the litmus tests, and the
counter-examples. **Drill down here when one of the principles genuinely
collides with another consideration in the current round.**

These principles are **language-neutral**. Anything concrete — the file-size
ceiling, the pre-commit commands, which interfaces count as external contracts —
is set per project in its own `<prefix>-*` skills; where this file gives a number,
it is the default a project may override.

Tiebreaker when two principles pull in different directions: **a working product
beats elegance, and simplicity beats speculation.**

---

## 1. Architecture and domain first — design complete, implementation restrained

Plan toward the ideal architecture before writing code.

- Settle the business goal, domain boundaries, module responsibilities,
  dependency direction, and data flow first; the design should follow the
  domain's own rules and stay maintainable as it evolves.
- Never sacrifice the overall design for short-term convenience. `TODO: fix
  properly later` is not a plan of record: if the right design is known, **build
  it now**, even if it costs more up front; if it is genuinely unknown, **say so
  and ask** (the loop's "When to pause") — do not silently pick a placeholder.

But the *implementation* is restrained:

- No interface with a single implementation, no plugin system with one plugin.
- No config option nobody asked for — **hardcode until a second real case
  appears.**
- No factory, wrapper, or layer whose only job is to forward calls.
- Abstraction is deferred until the **second real use case** exists; a single
  scenario is implemented directly. That is also when you finally know what to
  extract.
- "Fully meets the requirement" is binding — simplicity is never an excuse for an
  incomplete or broken solution.

**Litmus test:** if the abstraction exists only to serve a requirement that does
**not exist yet**, delete it. If the *design* is incomplete (boundaries, data flow,
dependency direction unclear), stop and finish it — completeness of design and
restraint of implementation are not in tension.

## 2. Elegant modules

- High cohesion, low coupling; a small, stable interface encapsulates the
  internal complexity.
- Responsibilities, names, dependencies, and extension points should read
  naturally to someone who has never seen the module.
- Split code by single responsibility.
- **File-size ceiling** (default 500 lines, project-overridable): approaching it is
  a signal to redraw module boundaries first, not to keep appending. A file that
  keeps growing is usually two modules sharing one name.

## 3. Clear boundaries and data flow

- Protocol models (wire format), domain models, persistence models, and view
  models do not leak into each other.
- Data is **validated and converted at the boundary** where it enters or leaves a
  layer — not deep inside business logic.
- No mutable state shared across layers.
- Don't mix I/O, business logic, and presentation in one unit; move a concern to
  the place it belongs rather than threading a special case through the wrong
  layer.

## 4. Security and isolation on by default

- Design every feature for **many users / tenants sharing the system** unless the
  project explicitly states it is single-user; make authentication, authorization,
  and data-isolation boundaries explicit.
- Least privilege.
- Every external input is untrusted — requests, uploaded files, archive contents,
  third-party exports, and **LLM output** alike.
- Secrets never enter code, logs, or responses.

**Classic leak to watch for:** a process-wide "current X" (current user, current
case, current tenant) that requests implicitly read. It works in single-user
testing and silently crosses data between users the moment two sessions run at
once. Scope every read and write by an explicit identifier carried in the request.

## 5. Designed for concurrency and failure

Consider up front, not after the first incident:

- idempotency (a retried request must not double-apply),
- races and transaction boundaries,
- timeouts, cancellation, and retries (bounded, with back-off),
- back-pressure (what happens when producers outrun consumers),
- resource release on every exit path.

Never mask problems with unbounded retries, swallowed errors, or implicit shared
state. "Clear-then-write" in two separate transactions is a standing question:
if the process dies in between, what is left behind, and will the next run
recognise it?

## 6. A complete frontend experience

- Control render cost, async state, and concurrent requests — a stale response
  arriving late must not overwrite a fresh one.
- Keep the UI structure clear.
- Every user flow covers **loading, empty, error, retry, feedback, and
  accessibility**.
- Empty states distinguish their causes ("nothing found" ≠ "not run yet" ≠
  "unknown") — an empty state that lies is worse than an error.

Skip this principle only when the round touched no frontend.

## 7. Reuse stable business semantics and existing dependencies

**Prefer framework / substrate capabilities over inventing a parallel path** — inventing needs Stage 2 evidence that the framework lacks it. **Reuse, but by meaning, not by shape.**

- Prefer existing modules and capabilities.
- Do not abstract merely because two pieces of code *look* alike — similar shape
  with different business meaning will diverge, and a premature shared helper
  couples them.
- When duplication is kept deliberately, a comment says why (they evolve
  independently / the abstraction has not been earned yet).

**Dependencies:** before writing your own implementation or adding a package:

1. Check what the project already depends on (its dependency manifest / workspace).
2. Read the library's documentation and type definitions.
3. **Only then** conclude it lacks the capability.

Adding a redundant package because you did not read the docs is a defect, not an
oversight. When a new dependency is truly needed, prefer a mature, well-maintained
library over reimplementing common functionality (parsing, dates, HTTP, crypto,
retries, validation) — but weigh it honestly: a large dependency for five lines of
logic is not a reduction in complexity.

When the project's framework provides its own lifecycle, pooling or sync
primitives, those usually already cover the need; a hand-rolled parallel
implementation both breaks convention and will not survive review.

## 8. Preserve context for future maintainers

Code, comments, tests, and architecture notes are a collaboration medium across
time.

- Every non-obvious design decision, compatibility constraint, known defect, and
  temporary measure records **why, its blast radius, its risk, and its removal
  condition**.
- Tech debt links to a trackable item (in this family: the in-flight spec's cost
  ledger).
- Key architectural decisions land in the architecture notes / decision records
  (`docs/architecture/<module>.md`), not only in a commit message.
- No context-free `TODO`. A `TODO` without a reason and an exit condition is
  indistinguishable from an oversight.

## 9. Verifiable, observable, reversible

- Every change's behavior is testable, its runtime state observable, and its
  failures locatable.
- Consider backward compatibility and a rollback path for each change.
- Errors and logs keep enough diagnostic context to locate the failure, without
  leaking sensitive data.

**Grow in layers** — the same discipline from the delivery side:

- Start from the smallest version that works end to end; add each capability on
  top of **something that already works**.
- One thin vertical slice runs before broadening; after each layer, the product
  still runs.
- Sequence large changes so every intermediate commit is shippable.
- **Never trade a working product for unfinished complexity** — no half-migrated,
  non-functional state between steps.

This and the loop's "small slices" rule are two statements of one idea: small
slices bound the blast radius, layered growth guarantees the system is alive at
the end of every round.

## 10. Deletion over compatibility

Internal refactors delete the obsolete implementation outright.

- No compatibility layer, deprecated shim, feature flag guarding dead code, or
  dual write.
- Do not keep an old signature "just in case" — update every call site.
- If a rename or restructure is right, do it fully in one pass.

**External contracts are a separate question.** Published HTTP/RPC endpoints,
cross-node protocols, persisted data formats and schema migrations, and consumers
outside this repo carry a *contractual obligation*, evaluated on its own terms —
not an indulgence of old code. When one applies, **say so explicitly** before
adding the compatibility path; never add it silently.

When the project defines cross-node protocols, persisted data formats or external
consumers, those are external contracts. In-repo helpers, internal structs, and
frontend components are not — delete those.

---

## Counter-examples

- **"Let me add a flag for compatibility now and delete it next round."**
  Violates 10 (and 8 if it carries no removal condition). Next round usually never
  comes. Delete it cleanly now, or state that it hits an external contract.
- **"I'll extract an interface here, it'll be easier to extend later."**
  Violates 1. When "later" never arrives, that interface is pure liability.
- **"These two functions look the same, let me merge them."**
  Check 7 first: same shape, different business meaning → keep both and comment
  why.
- **"I'll change all three modules and run the tests once at the end."**
  Violates 9 and the small-slice discipline. When the intermediate state does not
  run, you cannot tell which change broke it.
- **"The framework probably doesn't have this, I'll write my own."**
  Violates 7. Grep the framework and the existing dependencies first; produce
  evidence that you checked.
- **"Store the selected case in the server so the frontend doesn't have to pass
  it."** Violates 4. Works for one user, silently crosses data for two.
- **"Wrap it in a retry loop until it succeeds."**
  Violates 5 (unbounded retry) and 9 (the real failure is never located).

## How each principle hooks into the loop's stages

| Principle | Where it binds |
|---|---|
| 1 architecture-first / restrained implementation | Stage 1 SPEC (design settled) + Stage 3 review (speculative abstraction, stopgap) |
| 2 elegant modules / 3 boundaries | Stage 3 review: module shape, duplication, elegance dimensions |
| 4 security & isolation / 5 concurrency & failure | Stage 3 IMPLEMENT + review: isolation-and-trust, concurrency-and-failure dimensions |
| 6 frontend experience | Stage 3 review on frontend rounds; Stage 4 frontend build + deploy |
| 7 reuse & dependencies | Settled at Stage 2 REFERENCE, during selection |
| 8 context for maintainers | Stage 3 review (missing context) + Stage 5 DISTILL / spec ledger |
| 9 verifiable & layered | Stage 3 TEST + small-slice discipline; Stage 4 pre-ship checks |
| 10 deletion over compatibility | Stage 3 review: compatibility-layer dimension |
