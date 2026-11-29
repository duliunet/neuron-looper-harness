# Common mistakes — full text

> neuron-looper-harness reference, full table behind `references/common-mistakes.md` (lean form; same row order). **Read when**: a lean row is unclear or you need its reason — grep the row's first words, read that row only.
> `SKILL.md` keeps the one-line form of every rule here; this file holds the procedure, contracts and reasons.

## Common Mistakes

| Mistake | Fix |
|---|---|
| Convening (or even running Stage 1) for a cheap question | Refuse at the door; chairman answers directly |
| Web-searching a repo-local fact | Grep/read the code first; research only what the repo cannot answer |
| Treating a web claim as ground truth | Use `references/web-research.md`: label `[EXT]`, include version/date, reproduce locally; local code wins |
| Skipping the Stage-1 bg-memory pass and ruling from impressions | Ground before you rule — the panorama is the evidence floor |
| Treating the entry pack / `阶段规则` hint as a completed read, including after truncation | A path is not contents and a truncated snapshot is not the source; verify the phase and read the governing reference before acting |
| Skipping Gate 1, or spawning agents before the question is grounded | No user confirmation, no agents |
| Convening a court when the panorama shows a clean single-approach path | The ruling table has a direct-loop row for a reason — courts cost tokens |
| Direct-looping past a drift or dispute the panorama surfaced | Drift on the touched path is a convene signal, not noise |
| Chairman states an inference as fact in the restatement/Motion | Gate 1 step 3 — reviewers never re-check chairman-supplied facts; mark inferences `[UNVERIFIED]` |
| Reading state off rendered UI or stored artifacts and calling it live data | Stored artifacts (cached exports, snapshots, rendered pages) can predate the feature. Recompute against the live path before it enters the Motion |
| Chairman feeds own hypotheses/candidate answers into initial reviewer prompts | As in debate: initial prompts carry raw facts only; chairman opinions enter later, labeled `[CHAIRMAN INTERVENTION]` |
| Summarizing reviewer output when relaying | Relay verbatim; a summary is a bias |
| Cross-review round re-spawns fresh agents | Continue each original agent with `subagent` and its returned `sessionID` — its read context is the asset |
| Reusing a subagent until its context blows | Past 800k tokens, get a handoff brief and rotate to a fresh agent (Iron Rules) — a dead agent can't brief its successor |
| Spawn prompts omit the return contract | Contract goes in the spawn prompt; unshaped replies break relay and cross-review |
| Synthesis smooths disputes into "on balance..." | Disputes get their own section — that's what the user must watch |
| Ending a court with the Verdict table as the user's ask | Post the ≤10-line plain-language close, then ask at Gate 2 |
| Asking for sign-off with only a spec path / table | The user reads chat, not the source file. Post the sign-off card (discussion-protocol §6) first; the panel only asks approve / change / not now |
| Jumping from Verdict straight into implementation | Gate 2 is a hard gate — spec sign-off, then `neuron-looper-engineering` |
| Editing code after Gate 2 sign-off without the Skill call | Engineering's test → review loop, framework routing, and distill never ran; the grounding record's receipt field then has to say `engineering✗`. Next tool call after sign-off is the Skill call; discovered late → invoke with the diff, never discard |
| Returning to a milestone without writing the grounding record | The milestone's skip rule reads the spec, not the session; a missing record re-runs grounding + ruling on the next round of the same slice |
| Treating a milestone's later gates as done because engineering is green | Harness returns the first gate only; smoke and the domain verdict belong to the milestone |
| YAGNI reviewer voting "don't build" on historical vetoes alone | The cost-of-inaction ledger row is the counterweight the argument must beat; history-only votes are the corpus talking, not the code |
| Harness subagents carried into the engineering phase | Verdict = dismissal; engineering starts its own loop and may spawn its own agents |
| **Skipping harness because subagents were used** | Dispatching subagents is an *execution* choice; running harness is a *process* discipline — they are orthogonal. "I spawned two agents, so I went straight to coding" is an invalid reason: the grounding record, the court ruling, and Gate 2 spec sign-off are all still owed. Whether or not agents are spawned, harness still runs and every receipt is still written — `harness✗` in the record is the honest value, never the silent one |
| Verdict written as a wall of text | Contract is fixed: one-sentence conclusion + one diagram + facet table |
| Harmonizing contradictory sources with an invented bridging explanation | The contradiction is a Motion, not a footnote — run the Contradiction Interrupt |
| Letting the user adjudicate a spec-vs-backtest fight round after round | Freeze, name the center, then self-convene the Verification court or settle it with live evidence — never a round of user adjudication |
| Treating spec (or backtest) as automatically outranking the other side | Neither has rank; provenance + live recompute decide |
| Court adjourns without amending the losing artifact | Amend the loser in-session, invalidate work built on it — else it re-fires next session |
| Running N tool calls in silence, then handing over a conclusion | Announce each move with the fork it settles *before* the call (Working Aloud, moves 1 & 8); the user's one-line objection is cheaper than your next ten calls |
| Defending a conclusion against a user's one-liner | Re-verify with the fact they gave you first (move 4) — the objection exists because they know something you cannot grep |
| Burying a correction inside a confident summary | State it in one plain paragraph and write the scar to the spec (move 5); a correction the user has to dig for was never made |
| Pausing on trivia, sailing past the load-bearing fork | Ask only where the answer changes the code, and say why it is load-bearing (move 6); a single-option panel is noise, an unasked "is the other side also empty?" breaks production |
| Posting a decision panel right after a long stage (court / smoke / probe) with no recap | The user was not in the room; a question they cannot place is unanswerable (move 10). Recap where we are → what was measured or ruled → talk → then the panel, whose options name things the recap introduced |
| Treating a bare harness invoke as permission to run Stage 1 / Gate 1 unprompted | Entry is Stage 0 only; empty-goal stops at the goal panel + `goal-card` |
| Hand-editing a generated `*-looper-milestone` from inside harness to "fix" process law | Instance text is initialize generate/upgrade output; change the skeleton or slots, then upgrade |
| Resolving `neuron-looper-*` from a cloud/vendor copy when the workspace skills root has the family | Local skills root (`repo-map.md`) is the authority for sibling ★EXPLICIT INVOKE★ / Read |
