# Testify — depth ladder and single-threaded Gate 2 (§0 · §1 · §1b)

> Moved verbatim from the testify entry (`SKILL.md`, v71 slimming); section numbers are unchanged so `testify §N` references still resolve.

> **Position in the family**: the first call of every `<prefix>-looper-milestone` Gate 2, and a
> companion of `neuron-looper-harness` (which dispatches testers in crew mode) and
> `neuron-looper-engineering` (whose developers self-verify). This file is the
> single source for *how much* to test and *what a test report must hand back*. Harness,
> engineering and milestone instances state only their own deltas and point here.
> All user-facing text is written in the user's language; this file is English only so it stays shareable.

## 0. The two failures this skill prevents

```
over-testing                                   buried findings
  developer self-check  ─┐                       long test report
  tester re-runs same  ──┼─► same facts,          ├─ 30 green cells
  full regression again ─┘   measured 3 times     └─ 1 real defect in paragraph 9
                             (hours of wall time)    ↓ coordinator must dig it out by hand
```

- **Over-testing** is not "too many tests". It is the same fact measured again by a second party
  with no added independence, or a full regression run when the change touched nothing it covers.
- **Buried findings** is a reporting failure: the run found something, but it reaches the next
  developer only if the coordinator happens to notice it.

The rule in one line: **pick the depth from the change, test only what the previous layer could
not see, and close every report with a findings table that routes itself.**

## 1. Depth ladder — decide before dispatching anyone

The coordinator (the agent that dispatches testers) picks one tier per slice from the change
ledger, **before** writing a tester brief.

| Tier | Trigger (any one) | Who runs | What runs |
|---|---|---|---|
| T0 unit | Pure logic; no new I/O path, no process boundary | Developer | Unit tests + mutation checks |
| T1 self | A path unit tests cannot reach (real RPC, real scheduler, real socket, restart) | Developer | T0 + one single-process real run of the new path |
| T2 targeted | Crosses nodes / versions; changes a contract; touches a safety boundary (approval, permission, scope lock) | Tester | Only the suites whose registered symbols intersect the change ledger, plus the slice's own new cells |
| T3 full | Changes a public surface (an interface other products or users consume), deletes code, or the milestone is closing | Tester | Every suite, once |

Rules:
1. **Escalate on doubt, never on comfort.** "Run everything to be safe" is not a trigger.
   If coverage feels thin, register the suite's symbols properly so routing selects it.
2. **T3 at most once per milestone close, plus once after each public-surface change.**
   Two back-to-back full regressions with no public-surface change between them is a defect of the plan.
3. **Batch T2.** Two small slices on the same area that land close together get one tester run, not two.
4. **The tier is written down** (see §2). A tester brief without a tier is incomplete.

## 1b. Gate 2 in single-threaded mode — the main thread is the tester

Only non-integrated docs, config or eligible tweaks may record `testify n/a` with a reason and omit milestone multi-node smoke and Gate 3. An existing Gate 3 must pass. Keep the green receipt, actual test results and frontend screenshot with URL verification. For an eligible tweak, keep targeted unit tests and lightweight independent non-doc review unless the user explicitly skips review. Standard and core changes run the full relevant unit suite. Outside the shortcut, invoke testify even without a tester. The main thread then performs both roles.

1. **Write the card anyway** (§2). It is what turns "I already ran it" into a checkable claim.
2. **Self-verification is not Gate 2.** Unit tests and the developer's single-process runs go into
   "already verified". Only justified T0 may use reasoned smoke n/a. T1–T3 require smoke with a coordinate.
3. **The routed recipe is run by invoking the project's smoke skill**, as the next tool call after
   the card — never by hand-writing a script from the recipe's text. A readable recipe is the
   reason this step gets skipped; the smoke skill carries the preconditions, cleanup and routing
   a hand-written run drops.
4. **Hand back a receipt** for the milestone's Gate 2 record: `testify✓ smoke✓`, or the honest `✗`.
5. **Tool ladder when running the smoke**: MCP tools first, then the direct
   HTTP RPC, then a shell command over the existing remote channel, and only as the last resort a local
   Python/one-off script. A script that re-implements an RPC or a desktop action is a **finding**, not a
   recipe: record the missing MCP/HTTP capability and route it, instead of quietly keeping the script as
   the "working" path. Python is acceptable only when no MCP tool and no HTTP endpoint exists, and the
   run must say so in the report.
