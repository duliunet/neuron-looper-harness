# Teamwork / Swarm Execution Mode (neuron-looper-crew)

> Absorbs the strengths of `/teamwork` (shared message board, workspace isolation, persistent workers, dynamic recovery) into `neuron-looper-crew`, while preserving all 5 Fatal Rules.

## Runtime Selection

| Runtime Capability | Mode | Mechanism |
|---|---|---|
| Native swarm board available (`swarm` tool) | **Teamwork Mode (preferred)** | Shared message board, named roster, `inherit`/`share`/`branch` workspaces, peer `@mention` handoffs |
| No swarm board (`subagent` / `invoke_subagent` only) | **Hub-and-Spoke Fallback** | Background subagents in one message + manual main-thread relay (existing §3–§5 flow) |

## Four Teamwork Upgrades

1. **Workspace Isolation Tiers (Eliminates Path-Lock Bottlenecks)**
   - **Readers / Verifiers / Ops diagnosis**: `workspace: "inherit"` (zero overhead, read-only).
   - **Parallel Authors (editing or building concurrently)**: `workspace: "share"` (git worktree-style independent working copy, shares repo storage, zero file collision) or `"branch"` (full isolated clone for risky experiments).
   - **Land-Before-Kill Rule**: `kill` permanently deletes a worker's `share`/`branch` workspace. Always merge/land verified work into the coordinator's working copy **before** calling `kill`. Never use `kill` as a pause.
2. **Shared Board & Peer-to-Peer Handoffs**
   - Post clear, self-contained public briefs stating each worker's ownership and "what done looks like".
   - Workers may `@mention` peers directly on the board to hand off intermediate artifacts (e.g., schema / test fixture / reproduction command) or challenge a discrepancy — without waiting for the coordinator to relay every hop.
   - **Coordinator still owns adjudication** (Fatal Rule ④): peer handoffs speed up execution, never replace coordinator re-verification of load-bearing claims.
3. **Persistent `waiting` Workers (Zero-Cost Sleep & Revive)**
   - Finished workers sleep in `waiting` state at zero token cost and retain full context.
   - For follow-up fixes or review rework, `@mention` / message the existing worker instead of spawning a fresh agent from scratch. Only `kill` when the entire milestone/batch is done and landed.
4. **Active Stall Watch & In-Place Model Recovery**
   - On long parallel batches, periodically check `status` (or assign a lightweight monitor on a timer) to detect stalled workers and nudge the single member who can unstick the board.
   - If a worker hits quota or capacity limits, switch its model in-place (`model` action, keeping full conversation) instead of killing and re-spawning.

## Guardrails Preserved

- Coordinator still never writes implementation code (Fatal Rule ①).
- Port claims and spec-row ownership are still declared before dispatch (Fatal Rule ②).
- Deployment and substrate-breaking changes are still never dispatched to workers (Fatal Rule ⑤).
