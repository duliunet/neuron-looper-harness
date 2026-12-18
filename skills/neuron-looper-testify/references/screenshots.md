# Testify — screenshot discipline (§1d · §1e)

> Moved verbatim from the testify entry (`SKILL.md`, v71 slimming); section numbers are unchanged so `testify §N` references still resolve.

## 1d. Screenshot discipline — every run with a visible surface

A run that drives a desktop, GUI, installer, login screen or any on-screen state must
capture screenshots, not only logs:

- one at every phase transition (connect / unlock / shell / command / install / verify);
- one at least every 20 s while a single wait exceeds 20 s;
- saved under the run directory named in the report; every verdict cell of such a run
  lists its screenshot path.

A verdict for such a cell without a screenshot path is `NOT RUN`; "waited N minutes and
saw nothing" is a **harness defect**, not evidence. A long wait with no periodic capture
is an invalid run: fix the capture, then resume once.

### 1e. Integration acceptance is screenshot-green

A slice that joins a **front-end surface to a back-end interface** (page + RPC/API, a
desktop client against a real process, a console reading real case data) closes on
screenshots, not on logs or unit tests:

- one screenshot proving the data **came from the back end** — not an empty state, not a
  loading state, not a mock source — plus the reproduction steps that produced it;
- no screenshot → every such cell is `NOT RUN`, and the slice cannot be `PASS`;
- label the source in the report: real case process / local single binary / mock data.
  A mock screenshot may close **layout** cells only; it never closes a functional cell;
- an empty / error / loading screen may be attached as evidence but never counts as green
  on its own.

Exceptions must be written, never silent: a slice with no user-visible surface states that
in one line and keeps its interface/log evidence; a slice with no runnable environment
records the missing environment as a `👀 manual review` line instead of a `PASS`.

Only non-integrated docs, config or eligible tweaks may record `testify n/a` with a reason and omit milestone multi-node smoke and Gate 3. An existing Gate 3 must pass. Keep the green receipt, actual test results and frontend screenshot with URL verification. Outside this shortcut, invocation is mandatory in both lanes. development
self-verification (T0/T1) invokes this skill to pick the tier and write the card before
running; tester smoke (T2/T3) invokes it again for the independent cells. A slice that
skipped the card records `testify✗` and cannot close.

### 1f. Evidence tier and the receipt

Every full green Gate 2 names its evidence tier and why (`gate2-record` `evidence_kind` + `evidence_reason`):

- **`real`** — a real-device / production screenshot. **Required** for frontend paths and visible changes, including tweaks and exercisable integrations (§1e; `gate2` `integration: true`). Engineering's own screenshots are self-test only, never the acceptance evidence; this leg produces and judges it.
- **`diagram`** — an architecture / flow diagram (e.g. mermaid) plus the test results, for backend-only, library, framework or not-yet-wired slices (`diagram` path + `evidence`). State why no screenshot applies.
- **Gap** — a `real` item that cannot be captured: `screenshot_gap {item, reason, fallback}`; the fallback is the best remaining evidence; the user accepts or rejects the gap. A prototype or mock never closes a functional cell.

A transcript used as evidence carries response bodies (error code, body, audit line), not status codes alone. Security / permission slices give the denial result and its audit record.

Real-device checklist (generic): build the real binary from source on a fixed port with its own data dir · use real identity material, not a stub issuer · drive requests from a non-loopback source when the product trusts loopback · for browser-visible matrices run one same-origin page that performs the real calls and shows expected / actual / result, keep secrets out of URLs that leak via Referer · keep screenshot + body-bearing transcript + audit text together · clean up processes, credentials, policies and network namespaces afterwards.
