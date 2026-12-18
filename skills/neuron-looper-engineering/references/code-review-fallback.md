# Code-review fallback checklist

> **Read when**: `/code-review` is unavailable, for the per-round or aggregate review.


Use this **only when the `/code-review` command is unavailable** (the official
`code-review` plugin isn't installed in this session). When `/code-review` is
available, prefer it — it's more thorough than this list.

Run every item against **this round's diff**, not the whole repo. For each, the
question is "did I introduce this problem", not "does the codebase have it".

## Backend: elegance

- **Surgical change** — Prefer the smallest diff that lands the slice (point edits,
  localized helpers, extending an existing path). A wholesale rewrite or large
  contiguous replacement where a point edit would do is a finding; a large rewrite
  must show an explicit reason in the round note.
- **Framework reuse** — Prefer existing framework / substrate capabilities
  (lifecycle wrappers, hubs, registries, pooling, helpers named by the project's
  framework skills) over a hand-rolled parallel. Reinventing without evidence that
  the framework lacks it is **blocking** for elegance, not a nit.
- **Layering and boundaries** — Does the change keep model / service / adapter
  layers separate, or leak a DB or transport type across a boundary?
- **Duplication** — Did I paste a block that already exists? Same-shaped
  structure appearing 2+ times is a signal to extract a shared helper.
- **Dead branches** — Any equivalent branches (e.g. switch cases with identical
  bodies) or code paths that can never execute?
- **Naming & intent** — Do new names say what the thing is, unambiguously?
- **Consistency** — Does the change match the framework's idioms (message / reply
  protocol, lifecycle wrappers, signature conventions) and the surrounding
  style (comment format, parameter order, error handling)?
- **Abstraction timing** — Is a new interface, factory or config justified by a
  second real use, or is it speculative? Did the change make the simple path
  harder to read?
- **Error semantics** — Errors are wrapped with context, not swallowed; timeouts,
  cancellation and retries are explicit; the failure path is testable.
- **Observability** — New paths log enough to diagnose without a debugger; no
  secrets or full user payloads in logs.

## Backend: performance

- **Hidden O(n²)** — A `for` loop calling a single-item helper that internally
  recomputes a whole segment turns O(n) work into O(n²). In batch paths, recompute
  the segment once and drop the per-item side effects.
- **N+1 / per-item recompute** — A loop issuing a query or recomputing a full
  segment per item; batch it or precompute once.
- **Redundant recompute** — Recomputing the same derived value every iteration
  instead of once outside the loop.
- **Needless allocation / serialization** — Allocating or marshalling in a hot
  path where a buffer, a cached value or a single pass would do.
- **Lock contention and serialization** — A global lock or a single worker turning
  parallel work into a queue; measure the hot path rather than guessing.
- **Unbounded growth** — Goroutines, maps, queues or caches with no release path;
  cancellation and cleanup on every exit.

## Frontend: mobile adaptation

Run the review at the narrowest supported viewport (360–414 px) and at 200% text
zoom, not only at the desktop width used during development.

- **Long text** — Long names, paths, hashes, error messages and i18n strings wrap
  or truncate with a tooltip; no horizontal page scroll, no clipped characters,
  no `white-space: nowrap` on user data.
- **Cards and grids** — Fixed widths, `min-width` and absolute positioning must
  not push cards outside their container; flex/grid children get `min-width: 0`;
  no overlap and no cards escaping the layout.
- **Tables** — Horizontal scrolling stays inside the table; sticky columns do not
  cover content; a long cell does not widen the page.
- **Touch targets** — Primary actions and list rows are reachable at ≥44 px; no
  hover-only action; inputs do not trigger double-tap zoom.
- **Viewport mechanics** — Safe-area insets, the on-screen keyboard opening and
  closing, and 100vh behaviour are checked on a real narrow viewport.
- **States** — Loading / empty / error / long-content states are reviewed on
  mobile, not only on desktop.
- **Blocking** — A clipped string, horizontal page scroll, overlapping cards or an
  unreachable action on the narrow viewport is **blocking**, not a nit.

## Genome fidelity

- **Derived from the genome** — Does the change follow the matched genome rows'
  definition, decision method and thresholds, rather than a rule re-derived from
  the spec or local code alone?
- **Parent-chain invariant** — Does it keep the invariant of the rows' parents up
  to the root, and leave sibling / descendant rows intact?
- **Spec vs genome** — If the spec (or an old spec) conflicts with a genome row,
  was it stopped and raised, not silently followed?
- **Blocking** — A departure from the genome is **blocking** (必改 / P0).

## Blocking vs nit

- **Blocking** = correctness bug, broken test, or something that will bite the
  next round. Fix it inside the current round before leaving the core loop.
- **Nit** = style-only, non-behavioral. Fold it into the current round if cheap;
  never open a separate cleanup round for it.

## House dialect

- **Dialect** — Does every new function follow `references/code-conventions.md`
  (method shape, return convention, error/anchor style, framework helpers before
  stdlib, naming, comment style, no spec/slice ids in comments, no test-only
  seams)? Run its review checklist on the diff.
