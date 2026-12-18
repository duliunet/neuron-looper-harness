# Common mistakes — recovery

Apply `common-mistakes.md` before Gate 1 and first spawn. Use these checks when diagnosing a missed step.

| Mistake | Fix |
|---|---|
| Reading state off rendered UI or stored artifacts and calling it live data | Stored artifacts (cached exports, snapshots, rendered pages) can predate the feature. Recompute against the live path before it enters the Motion |
| Asking for sign-off with only a spec path / table | The user reads chat, not the source file. Post the sign-off card (discussion-protocol §6) first; the panel only asks approve / change / not now |
| Late engineering invocation | Preserve the diff. Mark the missed call honestly and pass the existing changes to engineering. |
| Returning to a milestone without writing the grounding record | The milestone reads the spec, not the session; a missing record re-runs grounding + ruling on the next round of the same slice |
| Court adjourns without amending the losing artifact | Amend the loser in-session, invalidate work built on it — else it re-fires next session |
| Posting a decision panel right after a long stage (court / smoke / probe) with no recap | The user was not in the room; a question they cannot place is unanswerable (move 10). Recap where we are → what was measured or ruled → talk → then the panel, whose options name things the recap introduced |
