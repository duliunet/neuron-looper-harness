> neuron-looper-testify reference (formerly the standalone testcase method skill). Generic method only — each project's cases and coordinates stay in its own `<prefix>-testcase` instance. **Read when**: building or changing a re-runnable case, or a `<prefix>-testcase` instance points here for the method.

# Building and accumulating integration cases

Purpose: turn one manual verification into a re-runnable case and a library that survives maintenance. Covers how to build a case — not whether to test (`neuron-looper-testify`) or how to implement. Project coordinates live in each `<prefix>-testcase` instance.

| Moment | Read |
|---|---|
| Case shape · assertion layers · runner, cleanup and archive diffs (§0–§3) | `references/testcase/case-method.md` (schema: `references/testcase/case-schema.md`, anchors: `references/testcase/anchor-contract.md`) |
| UI steps · history, promotion and quarantine · write-back · red smoke (§4–§6.5) | `references/testcase/lifecycle.md` |
| Anti-patterns · family relation · contract catalogues (§7–§9) | `references/testcase/family-and-catalogues.md` |

Fatal rules: ① Assertions are layered: every case has at least one API or system-layer assertion; UI-only proves nothing. ② Anchors are contracts (`data-smoke` / `testid` / RPC name), never CSS classes, DOM depth or per-run values. ③ Every run is isolated (own user data, case dir, port segment) and records its version coordinates. ④ A red smoke: one environment-only retry, then ask the user — never loop or toggle windows. ⑤ The library is append-only: retired cases stay.
Before acting, batch all triggered independent reads in one call, heading first (`neuron-looper-harness/references/read-budget.md` §3).

## Sections (one-line form)

- **§0 Three iron rules** = fatal ①–③. **§1 Case shape** · **§2 Assertion layers** (all required layers must pass) · **§3 Runner contract**: `references/testcase/case-method.md`.
- **§4 UI steps** · **§5 Lifecycle** (append-only) · **§6 Accumulation cadence** · **§6.5 Red smoke** (ask, do not retry in a loop): `references/testcase/lifecycle.md`.
- **§7 Anti-patterns** · **§8 Relation to the family** · **§9 Contract catalogues**: `references/testcase/family-and-catalogues.md`.
