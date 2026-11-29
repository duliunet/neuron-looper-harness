# Two-Phase Blind-then-Board Teamwork Mode (neuron-looper-crew · crosscheck mode)

> Brings `/teamwork` live peer collaboration into `neuron-looper-crew` crosscheck mode **without breaking Fatal Rule ② (independence of ground truth)**.

## Why Naive Shared Boards Break Cross-Checking

A standard teamwork board lets every worker read every post in real time. If a verifier reads the implementer's code or report before building its own ground truth, **confirmation bias destroys independence** — turning cross-checking into rubber-stamping.

## Two-Phase Protocol

### Phase 1 — Blind Isolation (Independent Ground Truth)

1. **Workspace split**:
   - **Implementer / Author** works in `workspace: "share"` (isolated working copy) so unfinished edits are invisible to the verifier.
   - **Verifier / Independent Analyst** works in `workspace: "inherit"` (read-only baseline) and **must build its ground-truth oracle / measurement from raw data or specs first**, without reading the implementer's branch or report.
2. **Sealed-Envelope Rule**:
   - In Phase 1, both workers receive the exact same raw field evidence (measured vs. inferred marked) and completion criterion.
   - On a shared board, instruct both workers: **do NOT post partial conclusions or read the peer's findings until you have produced your own complete, verifiable numbers** (or dispatch Phase 1 via isolated subagents / private briefs, then reveal in Phase 2).

### Phase 2 — Board Reveal & Live Collision

1. Once **both** sides have sealed their independent numbers, the coordinator posts both results side-by-side on the shared board and opens live cross-examination:
   - If numbers **agree** within tolerance → record corroboration and settle (no extra rounds).
   - If numbers **disagree** → workers `@mention` each other directly on the board to pinpoint the exact divergence (data slice, formula, unit, edge case), citing reproducible commands and `file:line`.
2. **Coordinator Adjudicates** (Fatal Rule ④):
   - Never average disagreeing numbers. Re-verify the decisive command/file yourself, record who found what by which method, and emit the honest receipt (`✓/✗`).
3. **Reuse & Clean Teardown**:
   - Keep workers `waiting` if follow-up regression checks are expected; land verified work from `share` before calling `kill`.

## Fallback (No Native Swarm Board)

When running on `subagent` / `invoke_subagent` without a shared board:
- Phase 1 runs identical parallel background subagents;
- Phase 2 relays the sealed numbers verbatim between existing `sessionID` / `conversationId` instances (1–2 collision turns max) instead of re-spawning.
