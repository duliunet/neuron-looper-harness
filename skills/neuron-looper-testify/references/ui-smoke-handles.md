# UI smoke handles — making a frontend module agent-testable

> neuron-looper-testify reference. **Read when**: planning or running an agent-driven smoke of a
> frontend module, or when a developer asks what a frontend slice must hand over to testers.
> `SKILL.md` §8 points here. Project coordinates (anchor table location, probe name, fake-source
> switches, fake-upstream launch) live in the project's own frontend skill, never here.

**Status: pilot.** Each project decides adoption per module with a pre-registered A/B in its
working spec (§6). Until a project has that verdict, treat the handles as recommended, not mandatory.

## 1. Why the default locators are not enough

An agent driving a real UI (browser automation, desktop-shell debugging protocol) has three
default ways to find and judge things, and each fails in a predictable way:

| Default | Fails when |
|---|---|
| Accessibility-snapshot ids | Ids are re-minted on every snapshot, so a recipe cannot be replayed as written; component libraries often omit state (selected, sent) from the tree |
| Visible text | Copy changes, localized builds, or the outcome has no visible text at all (e.g. "was the note actually sent?") |
| Screenshots | Costly per step, ambiguous, and useless for timing-dependent states |

Two further gaps no locator fixes: **states that need an external dependency** (a model, a device)
cannot be reached in a local run, and **states that exist only for an instant** (a race between two
clients) cannot be produced without controlling message timing.

## 2. Producer contract — what a frontend slice hands over

This list is mirrored, word for word, in `neuron-looper-engineering` (core loop review checklist,
"smoke handles"). Change both together.

(1) every interactive node and every node whose state a test must assert carries the module's
dedicated anchor attribute, and the anchor table is updated in the same commit; (2) the module's
read-only state probe exposes any state this round adds; (3) fake data is reachable only in
development builds and proven absent from the production bundle (grep for what must be absent and
for what must be present); (4) the anchor table and the code are compared by script before hand-over.

## 3. The four layers

```
 layer            what it buys                                  where it lives
 ───────────────  ────────────────────────────────────────────  ─────────────────────────────
 ① anchors        stable locate, independent of copy/language   attribute on DOM nodes
 ② state probe    assert without reading pixels or text         read-only global getter
 ③ fake source    reach every screen state with no backend       dev build only, query switch
 ④ fake upstream  real backend walks model-dependent paths      test tooling, outside src
 (+) frame gate   control message timing for race-only states   test-side injection only
```

### ① Anchors
- Name as `<block>.<element>` (e.g. `head.link`, `card.approve`); list items add an id attribute
  (`data-id`), state goes in a state attribute (`data-state`, `data-kind`) — never in the name.
- Attach to the element a script will act on. When a component wrapper swallows attributes
  (input wrappers, dialog buttons), use a directive or the component's pass-through props so the
  anchor lands on the real `<input>` / `<button>`; document that the anchor is "on the input".
- Anchors are for tests only: styles and logic must never select on them.
- Keep a table (anchor · what it is · extra attributes) next to the module and diff it against a
  grep of the code before each hand-over.

### ② State probe
- One global per module, installed as a **getter only** (no setter), returning a deep-frozen copy:
  writes from a test cannot change the page.
- Keep it in production builds — it doubles as a field-diagnosis tool — but it must expose nothing
  sensitive (no secrets, no full message bodies).
- Typical fields: connection state, current target (and its address), record counts by kind,
  the last N event names, the last request receipt, the current selection, active subscriptions.
- Refresh it on change, not on a timer the test has to race.

### ③ Dev-only fake source
- One switch point (e.g. a query parameter) that swaps the real data source for recorded frames;
  load the fake module with a **dynamic import inside a dev-only branch** — a static import keeps
  module-level side effects and drags the samples into production.
- Proof of absence must be two-sided: grep the production build for strings that **must be absent**
  (sample names, fake factory names) **and** for strings that **must be present** (the probe name, a
  real endpoint). A one-sided grep that finds nothing proves nothing.
- Provide named modes for the states tests need (running, queued, all frames replayed, every
  request rejected, long history to page through).
- A browser-only fallback (connect to an explicit address when the desktop shell's bridge is absent)
  belongs here too, dev-only.

### ④ Scripted fake upstream
For modules whose screens appear only after a model or external service acts:
- An OpenAI-compatible (or service-compatible) server in test tooling, built from runtime built-ins,
  **no new dependencies**.
- Identify the calling role from a stable marker in the request (e.g. the first line of the system
  prompt), then match rules top-down: role × round × text contains × previous tool × tools offered ×
  max hits. Replies: text, tool calls, delay, or an HTTP error.
- Small admin endpoints (state / reset / variables) and **one log line per request** (role, rule,
  tool, round). The log is corroborating evidence: a screen state counts only if the rule that should
  produce it is in the log.
- Verify every tool name and argument shape against the backend source before scripting it; mark
  what is unverified.

### (+) Frame gate
Some states exist only when one client acts before a broadcast reaches another (e.g. answering a
card that another client already answered). Produce them by holding inbound frames in the test
page, acting, then releasing. Attribute such cells to the gate, not to anchors (§6).

## 4. Consumer method — how a tester uses the handles

1. Test a **clean export of the commit under test** (an archive of that commit), not a shared
   working tree another agent is editing.
2. Locate by anchor, assert by probe, drive model-dependent paths with the fake upstream, and use
   the fake source for screens that need no backend.
3. Split tools by surface: browser automation for page logic against the dev server; the desktop
   shell's own automation or debugging protocol for paths that exist only there (window lifecycle,
   native dialogs, file export).
4. One short script per step group is fine; record the tool calls it cost.
5. Every cell needs a way to go red (test plan card rule) — for a probe assertion, name the field
   and the value that would fail it.

## 4b. Fast smoke loop — make the second run cheap

Where a tester round's wall time actually goes when nothing is reused:

```
 re-enter the process          every round
 stand up a baseline tree      + a second dev server, only to have something to diff against
 rewrite the browser driver    every round (an occupied automation profile forces a hand-rolled one)
 count anchors per scenario    × both arms, one by one
 screenshots                   mostly to compare against the reference image
```

The anchors, probe and fake source (§3) already exist; the waste is rebuilding the **harness around
them** each round. Three moves remove it:

1. **Persist the runner.** The driver the tester wrote (headless browser over its debugging
   protocol, its own profile directory) moves into the repo's test tooling — never `src` — behind one
   command: scenarios in, a table out (scenario × anchor counts, selected probe fields, console
   errors), plus JSON for diffing. Port and profile directory are parameters, so parallel agents never
   collide. It is reviewed like code; a broken runner is a `harness defect` (§5 of `SKILL.md`).
2. **Snapshot the baseline.** Per-scenario anchor counts (and the probe fields the suite asserts) are
   committed as a JSON snapshot next to the runner. A run diffs against the snapshot instead of a
   second server on the baseline commit. An intentional anchor change updates the snapshot **in the
   same commit**, through an explicit update flag — the snapshot diff in review is the record of
   "expected change". Never auto-accept a snapshot.
3. **Route regression by scenario.** Each fake-source scenario declares which components / anchor
   blocks it renders; the change ledger's files select the scenarios that intersect. A slice runs
   those plus its own new cells (tier T2); every scenario runs once at milestone close (T3). This is
   the depth ladder applied to UI scenarios.

What the snapshot does **not** replace: a **control arm for a new claim**. When a slice says "the old
bug is gone", the old commit must still reproduce the bug under the same probe once — that is what
gives the new cell the power to go red. Use a baseline export for that one cell, not for counting.

Record the round's wall time in the yield ledger before and after adopting the loop; adoption is
justified by that number, not by the elegance of the script.

## 5. Known pitfalls

| Pitfall | Handling |
|---|---|
| A native print / file dialog opened by the page freezes the automated page | Stub the call before the step (or replace the dialog in the shell's main process for that run) |
| An affordance appears only when content overflows (e.g. "new content ↓") | Shrink the viewport until it overflows |
| Setting an input value by script then clicking at once is dropped | Wait one frame or a short delay; real clicks are unaffected |
| Injected helpers vanish after a reload | Re-inject on every navigation |
| Type-checking a component set reports zero errors because the checker aborted early (e.g. two files differing only in case) | Before trusting "0 errors", plant one known type error and confirm it is reported |
| Shared working tree picks up another agent's uncommitted edits | Clean export per run; commit only your own paths (`git add <paths>`, never `-A`) |
| The desktop shell embeds an older browser engine than the test browser; a layout bug reproduces only in the shell (e.g. a default flex alignment on buttons differs) | Run layout-sensitive cells in the shell's own engine, or mark them "verified in test browser only" |
| A styling fallback never applies because the first variable is defined (`var(--defined, monospace)`) | Assert the computed value, not the stylesheet text |
| The request layer cancels "duplicate" in-flight requests keyed without their parameters; concurrent calls to one endpoint cancel each other and the page swallows the cancel as a business state | Reproduce with out-of-order responses (a delaying adapter); keep the cancelled path distinct from real "absent" states |

## 6. Pilot A/B — deciding adoption for a project

Pre-register the decision rule in the working spec **before** collecting data. For each slice:

- Run the same module-only steps twice. **Arm A**: accessibility ids + visible text only, no anchors,
  no probe. **Arm B**: anchors + probe (+ gate where needed).
- Record per step and arm: located and judged correctly (yes / no / unreachable), tool calls,
  manual recipe fixes; per slice: anchor lines added.
- Count only steps inside the module; legacy screens around it are text-only for both arms.
- Attribute causes: a failure from content overflow, native dialogs or timing is not a locator
  failure; say which layer (anchor, probe, gate, fake upstream) earned each win.
- Unreachable steps are listed, not dropped, and get a plan (fake source mode, fake upstream rule,
  or a later slice).

The verdict (adopt anchors broadly / keep only the probe / revisit the method) and its numbers go
in the project's spec and case law, not in this file.

## 7. Rolling out to another module

Naming rule first → state probe (cheapest, highest yield) → anchors on the module's interactive and
asserted nodes → fake source / fake upstream only for screens that depend on a model or device.
