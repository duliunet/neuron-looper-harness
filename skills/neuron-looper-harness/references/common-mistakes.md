# Common mistakes

> neuron-looper-harness reference. **Read when**: before Gate 1, and before the first spawn of the session.
> Lean form: one line per row, same order as `references/common-mistakes-detail.md` (full mistake → fix table with reasons). **When a row is unclear or you need its reason, grep its first words in the detail file.**

## Common Mistakes

Grounding and ruling
- Cheap question → answer at the door; no Stage 1, no court.
- Repo-local fact → grep the code, never the web; web claims → `references/web-research.md` (`[EXT]`, version/date, reproduce; local code wins).
- Ruling from impressions → bg-memory first; the panorama is the evidence floor.
- Entry pack / `阶段规则` hint or a truncated snapshot ≠ a completed read → verify the phase, read the governing reference.
- No Gate 1 confirmation → no agents.
- Court on a clean single-approach path → use the direct-loop row; drift on the touched path → convene, not noise.
- Chairman inference stated as fact → mark `[UNVERIFIED]`; rendered UI / stored artifacts ≠ live data → recompute on the live path.

Subagents and courts
- Initial reviewer prompts carry raw facts only; chairman views enter later as `[CHAIRMAN INTERVENTION]`.
- Relay reviewer output verbatim; cross-review continues the original agents by `sessionID`.
- Past 800k context → handoff brief, rotate; spawn prompts carry the return contract.
- Disputes get their own section; a court closes with the ≤10-line plain close, then Gate 2.
- Sign-off needs the sign-off card (discussion-protocol §6) in chat, not a spec path.
- Verdict → Gate 2 sign-off → `Skill(neuron-looper-engineering)` as the next tool call; late → invoke with the diff, receipt `engineering✗` / "after N edits".
- Return to a milestone only with the grounding record; engineering green is the first gate only.
- YAGNI votes must beat the cost-of-inaction row, not history alone; harness subagents retire at the Verdict.
- **Subagents used ≠ harness skipped** — grounding record, ruling and Gate 2 are still owed; `harness✗` is the honest value.
- Verdict = one sentence + one diagram + facet table.

Contradictions
- Contradictory sources → Contradiction Interrupt, never an invented bridge; no rounds of user adjudication (freeze, self-convene Verification court or live evidence).
- Neither spec nor backtest outranks the other; provenance + live recompute decide; amend the losing artifact in-session.

Working aloud
- Announce each move before the call; re-verify with the user's one-liner first; state corrections plainly and write the scar; ask only load-bearing forks, saying why; recap before any panel after a long stage.

Entry and family
- Bare harness invoke = Stage 0 only; empty goal stops at the goal panel + `goal-card`.
- Never hand-edit a generated `*-looper-milestone` to fix process law → change skeleton / slots, then upgrade.
- Resolve `neuron-looper-*` from the local skills root (`repo-map.md`), not a cloud / vendor copy.
- **Review briefs and change lists carry code anchors, not line numbers.** A brief that says "file:line" drifts as the branch moves; name the symbol + file + semantics, and re-derive the location yourself before editing.
- **Your own diagnostic command shows up in the logs you are counting.** A remote shell command line that contains the anchor keywords is logged by the executor, so `grep | wc -l` counts the probe itself. Ship the script base64-encoded and exclude the executor's log tag.
- **One MCP client at a time.** Concurrent calls through a client that keeps a fixed response-header file cross responses; a second call can receive the first call's payload.
- **Start the measurement window when the receiver joins, not when the root booted.** A long root uptime says nothing about a path whose consumer came online minutes ago; quote the window start explicitly.
