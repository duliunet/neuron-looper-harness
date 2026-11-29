# Gates 1–3 — compile, smoke, domain verdict

> Full text behind core `references/gates.md` (condensed entry). Read only the section a row or the condensed file names — heading first, never the whole file by default.  **Read when**: after the construction report, before SHIP
> The core router (`neuron-looper-core/SKILL.md`) holds the one-line form of every rule here; this file holds the procedure, templates and the reasons. Never restate a rule from here in the router at full length.

## Stage steps covered by this file

The binding step chain lives in `references/gates.md`; this file holds only the procedures, templates and reasons below.

### Gate 1 — compile + full unit tests

- Equals the green that harness / engineering returned — Gate 1 only, never "verified".
- **A new loop / background worker (thread, task, coroutine) must be driven by a unit test through at least two real iterations.** Testing only the pure functions it calls does not count: all-green pure-function tests plus a clean race detector can coexist with a loop that panics on its first real turn.
- **A change to the calling convention of an existing API starts with a grep of every existing call site.** Zero call sites passing it that way means the change breaks an unwritten convention everyone follows.
- **Gate 1 receipt**: the construction report must point at this round's real `Skill(neuron-looper-harness)` and `Skill(neuron-looper-engineering)` calls — `receipt harness✓ engineering✓` — or `harness✗ + explicit user waiver`. A missing receipt means Gate 1 did not pass; never write it green.

### Gate 2 — real-chain smoke

Gate 2 runs in a fixed order, every slice, in single-threaded mode too (the main thread is then the tester):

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
Gate 2 record    one `gate2-record` JSON block in the working spec (template below)
```

- **Self-verification never substitutes Gate 2.** Engineering's unit tests and single-process self-runs are Gate 1 evidence and go into the card's "already verified" column; they do not close Gate 2. Only a tier the card justifies as T0 (pure logic, no I/O path, no process boundary) may close at "smoke not required", and the card must say so.
- **Gate 2 record = `gate2-record` block** (append to the working spec; the block is the machine-checked proof):

```json gate2-record
{
  "date": "<YYYY-MM-DD>",
  "slice": "<slice name>",
  "tier": "<T0-T3>",
  "recipe": "<routed recipe>",
  "result": "<green|red|no_power>",
  "evidence": "<path or report section>",
  "screenshot": "<integration slices only>",
  "receipt": {
    "testify": {"status": "✓", "coordinate": "<spec section / command output>"},
    "smoke": {"status": "✓", "coordinate": "<recipe and output>"}
  }
}
```

  Self-check it by reading (`neuron-looper-harness/references/gate-contracts.md` § Self-check, Gate 2 record row); all four blocks must exist — a lone `gate2-record` is not a pass. A field-level error means fix the block. A slice without this block has not passed Gate 2, whatever the chat says. `✗ not invoked` is an honest value; writing `smoke✓` with no Skill call to point at is not.
- **The smoke must build the precondition that makes the tested mechanism run.** A green topology is not an executed mechanism. If the run could not trigger the mechanism, record it as **no verdict power** with the reason — never green.
- **Regression set = routed by changed symbols, not the full set.** A landed recipe joins only when its anchors or tested symbols intersect the slice's change-ledger symbols; the rest are listed by name as "not touched (no symbol overlap)" and not run. Each recipe registers which symbols it verifies (unregistered = "verifies everything" until registered). Two non-exempt exceptions: the invariant a previous review or smoke caught a bug in runs two rounds in a row; a slice that touches a shared path (response writer / member selection / auth) pulls in every recipe depending on it. "Run everything to be safe" is not a reason — fix the recipe's symbol registration instead. Test-depth tiers, test plan cards and findings tables: `neuron-looper-testify`.
- Pure comment / doc changes: compile green is enough, no smoke.

### Gate 3 — domain verdict

Judged by gear (see build-detail.md "Construction gears"): parameter tuning = single-variable A/B; pure refactor = bit-identical replay on `<domain equivalence metrics>` + complexity not up; paradigm rewrite = whole-paradigm arm; wrap-up = no ignition, post-merge build + full unit tests + merge-base proof. Before igniting any run longer than the project's ignition threshold, report the plan (topology / duration / metrics / stop condition) **with the full change ledger on the same screen** and get sign-off. Preregistration template (fill the left three columns before ignition):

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
  panorama for a fresh slice, and a skipped-harness round carries the path in its
  existing grounding record, so the module name is always available by Gate 2 — no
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

## Status flow at every exit

**Status flow at every exit** (design / build / test / deployment, and whenever the user asks "where are we"): open the report with `neuron-looper-harness/references/status-report.md` — state line → table of what stayed untouched → the milestone's numbered checklist (`✓` with one number measured this turn, `□` pending, `←` on the next step and on anything that interrupts something live). The detailed report follows it. Block ④ is the 3-level workspace git sweep (`neuron-looper-harness/references/git-report.md`): scan root · depth · branch · HEAD · uncommitted · unpushed; all clean still reports the repository count.
