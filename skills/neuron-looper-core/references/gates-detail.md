# Gates 1–3 — compile, smoke, domain verdict

> Procedures for `gates.md`. Follow its stage order and the core SKILL.md stops. Fetch only the triggered section.

### Gate 1 — compile + risk-based unit tests

- **A new loop / background worker (thread, task, coroutine) must be driven by a unit test through at least two real iterations.** Testing only the pure functions it calls does not count: all-green pure-function tests plus a clean race detector can coexist with a loop that panics on its first real turn.
- **A change to the calling convention of an existing API starts with a grep of every existing call site.** Zero call sites passing it that way means the change breaks an unwritten convention everyone follows.
- Record current invocation coordinates. Only authorized direct entry per harness `work-kinds.md` §2b.1 may replace the harness receipt with an explicit n/a reason. Engineering is always required for repository edits.

### Gate 2 — real-chain smoke

Outside the shortcut in `gates.md`, even single-threaded:

```
★EXPLICIT INVOKE★ neuron-looper-testify   tier from the change ledger + test plan card
        │                                (changed symbols · routed recipe · cells already self-verified)
        ▼
★EXPLICIT INVOKE★ <domain smoke skill>   the smoke base; it routes by module (layering below)
        │                                rule of the next tool call: once the card names the recipe,
        │                                the next tool call is this Skill call — never a hand-written script
        ▼
test report      opens with the status flow, ends with the findings table (testify §6)
        ▼
case capture     path verified this slice will be repeated (or a fixed bug's reproduction) →
                 ★EXPLICIT INVOKE★ `<prefix>-testcase` in the same round, never "add cases later";
                 instance absent → route to neuron-looper-initialize; a one-off script is not a case
        ▼
Gate 2 record    one green gate2-record JSON block for this slice
```

- **Self-verification never substitutes Gate 2.** Engineering's unit tests and single-process self-runs are Gate 1 evidence and go into the card's "already verified" column; they do not close Gate 2. Only a tier the card justifies as T0 (pure logic, no I/O path, no process boundary) may close at "smoke not required", and the card must say so.
- **Gate 2 record** — use the canonical example in `neuron-looper-harness/references/gate-contracts-detail.md` § Format example. Run `receipt-check.py <spec> --phase` on both paths.
  Self-check it by reading (`neuron-looper-harness/references/gate-contracts.md` § Self-check, Gate 2 record row); all four blocks must exist — a lone `gate2-record` is not a pass. A field-level error means fix the block. A slice without this block has not passed Gate 2, whatever the chat says. `✗ not invoked` is an honest value; writing `smoke✓` with no Skill call to point at is not.
- **The smoke must build the precondition that makes the tested mechanism run.** A green topology is not an executed mechanism. If the run could not trigger the mechanism, record it as **no verdict power** with the reason — never green.
- **Regression set = routed by changed symbols, not the full set.** A landed recipe joins only when its anchors or tested symbols intersect the slice's change-ledger symbols; the rest are listed by name as "not touched (no symbol overlap)" and not run. Each recipe registers which symbols it verifies (unregistered = "verifies everything" until registered). Two non-exempt exceptions: the invariant a previous review or smoke caught a bug in runs two rounds in a row; a slice that touches a shared path (response writer / member selection / auth) pulls in every recipe depending on it. "Run everything to be safe" is not a reason — fix the recipe's symbol registration instead. Test-depth tiers, test plan cards and findings tables: `neuron-looper-testify`.
- Pure docs require claim checks. Keep the documented receipt even when smoke is exempt.

### Gate 3 — domain verdict

Before igniting any run longer than the project's ignition threshold, report the plan (topology / duration / metrics / stop condition) **with the full change ledger on the same screen** and get sign-off. Preregistration template (fill the left three columns before ignition):

| metric | expected direction | green threshold | A (old) | B (new) | ruling |
|---|---|---|---|---|---|
| | | | | | green / red / no verdict power |

### Smoke skill layering — base + per-module, threshold-promoted (v14)

A single `<prefix>-frame-test` accumulates one section per round and every Gate 2
loads all of it, most irrelevant to the module actually touched (field
observation: a smoke skill grew one section per round with zero references).
The fix mirrors the distill tiers (`<prefix>-frame` / `<prefix>-frame-<module>`):

```
<prefix>-frame-test                 BASE = Gate 2's only entry (the <domain smoke skill> slot)
  ├ universal recipe: build entry / topology / port probe / cleanup
  ├ iron rules: "topology green ≠ mechanism executed", sample size, probe-before-assert
  ├ routing table: touched module → its smoke skill
  └ references/<module>.md          small modules live here first
<prefix>-frame-test-<module>        promoted module skill (own recipes: fake upstream, probe source, tunnel setup…)
```

- **Module name = architecture-note filename.** `<module>` is whatever
  `neuron-looper-bg-memory` named the panorama: `docs/architecture/<module>.md`. The
  same name is used by the distill tier `<prefix>-frame-<module>`, the smoke skill
  `<prefix>-frame-test-<module>`, and `references/<module>.md` — one taxonomy, three
  consumers. The note's §① (architecture placement: which files / symbols the module
  owns) is the authoritative module boundary; never derive a module from directory
  names (a single source directory routinely spans several architectural modules).
- **Routing**: the base reads the slice's 🏗 grounding record in the working spec → takes
  the panorama path → `<module>` → ★EXPLICIT INVOKE★s `<prefix>-frame-test-<module>` if
  it exists, else reads `references/<module>.md`. Harness Stage 1 always builds that
  panorama for a fresh slice, and a direct engineering round must cite the verified panorama path in its
  handoff, so the module name is always available by Gate 2 — no
  path heuristics needed. Multi-module rounds run the universal recipe once and each
  module skill in turn.
- **Where a smoke lesson lands**: module skill exists → there; else → base
  `references/<module>.md`; cross-module / framework-wide → base body.
- **Promotion threshold**: a `references/<module>.md` above **8 KB or ≥ 3 independent
  recipes** (a fake upstream, a probe program, a tunnel setup each count as one) is
  promoted to `<prefix>-frame-test-<module>` with its own frontmatter; below that it
  stays a reference. This keeps the skill count from exploding on modules worth one page.
- **Who splits**: never the base itself (length governance) — `neuron-looper-bg-memory`
  Condense mode does the promotion: verify-before-move, cut list shown, base keeps a
  one-line pointer. It classifies each legacy section by the architecture notes' §①
  file/symbol lists, not by section titles; a recipe whose symbols appear in no note is
  a tombstone — flag it, do not move it.
- **Milestone wiring is unchanged**: Gate 2 still names the base; the base routes.

### Verdict discipline (Gate 3 hard rules)

- **Single-variable declaration** heads every A/B report: prove the two arms
  differ in exactly the variable under test, or the run has no verdict power.
- **Identity switch**: every new mechanism must switch off back to bit-identical
  old semantics — no ablation, no A/B, no falsifiability.
- **Long runs go to the background** (backtests, training, batch evaluation) and are judged finished by the runtime's completion notification — never by polling or sleep loops.
- **Preregister criteria before ignition; afterwards only read the verdict.**
  Choosing criteria after seeing numbers is storytelling.
- Verdict table must include a **"no verdict power"** row (dirty variable, or a
  known split-result question tested on only one subject) and the prohibition:
  **tuning parameters until green is overfitting, not improvement**.
- **Attribution ships with the verdict furnace** — dimension-split breakdown
  arms ignite in the same batch as the diff arms; a per-dimension diff table
  whose rows sum to the total gap ("the books must balance") beats guessing.
- **Verdict by gear** (build.md "Construction gears"): a pure refactor is judged on
  bit-identical replay plus complexity-not-up, never on "A/B roughly equal"; a
  paradigm rewrite declares its single variable as *the whole paradigm* and no
  component-level historical veto has verdict power over the arm — such vetoes
  enter the report as leads only.
- Arm clamps must log their own activation; verify the log line on a 30-second
  mini-run before igniting a full furnace (a silently-inactive arm produces a
  fake "no effect" verdict).
