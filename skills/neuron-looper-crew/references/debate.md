> neuron-looper-crew reference — debate mode (formerly the standalone debate skill). **Read when**: two agents must cross-examine a disputed diagnosis or high-stakes conclusion with verifiable ground truth (a harness Verification court).

# Neuron Looper Debate

## Overview

Referee-driven information mining protocol: two subagents provide independent perspectives on the same question, then cross-examine each other for up to 7 rounds while the referee (main thread) actively guides them toward an actionable conclusion. **Evidence beats rhetoric. Debate is a mechanism to surface information neither agent would find alone — not an end in itself.** The winner delivers a validated data package; the loser writes a lessons summary.

## When to Use

- A high-stakes conclusion needs independent verification (bug root cause, design tradeoff, data-analysis verdict)
- Two plausible-but-conflicting explanations exist and picking wrong is expensive
- NOT for: cheap facts (one grep settles it), matters of taste with no verifiable ground truth, tasks requiring file edits (debate is read-only)

## Referee's Role

The referee is a debate coach, not a passive relay. Goals in priority order:

1. **Actionable conclusion** (specific fix / clear root cause / concrete decision) — not "who wins"
2. **Independent perspectives preserved** (agents reason separately; never merge them into groupthink)
3. **Fast convergence** (fewer rounds when possible)

Interventions are legitimate and encouraged — but they MUST be labeled with a `[REFEREE INTERVENTION]` prefix in the relay, never disguised as the opponent's argument or baked silently into round instructions. Agents may push back on interventions with evidence. Every intervention is logged in the final report (see Settlement) so the user can see how much of the conclusion came from the agents vs the referee.

## Protocol

### Setup (main thread)

0. **Pre-Debate Motion Grill (optional, ≤2 turns when Motion is fuzzy)**: separate *verifiable factual claims* (arena for A vs B) from *unverifiable intent/tradeoff assumptions*. Resolve every factual question you can from the repo first; if a load-bearing intent premise is ambiguous, grill the user once with a `(Recommended)` option and concrete consequences before burning debate rounds on the wrong premise.
1. Frame the **Motion**: one-sentence question + the evidence arena (files, commands, data both sides may inspect).
2. **Shared evidence base = raw facts only** (data tables, logs, file paths, transcribed screenshots). Candidate hypotheses, suspicious directions, and pre-computed "insights" are referee opinions — do NOT bake them into the setup prompt. If you want to introduce them, do it as a labeled `[REFEREE INTERVENTION]` after round 1. Feeding agents a multiple-choice list of root causes turns diagnosis into selection and destroys independence.
3. Spawn agents A and B **in parallel** in background (`invoke_subagent` / `subagent(background: true)`), identical prompt, neither knows the other exists. Keep both returned handles (`conversationId` / `sessionID`) and wait for completion notifications without polling:
   > Answer the Motion. Return exactly: `POSITION` (≤3 sentences), `EVIDENCE` (verifiable items only: file:line, command + output, computation), `CONFIDENCE` (0–100). **Every mechanism claim (X causes Y via code path Z) must cite a file:line you actually read this session; mechanism inferences you did not verify by reading code must be tagged `[UNVERIFIED]`.** Read-only — do not modify any file.

### Debate rounds (max 7)

Each round, relay the opponent's latest message via **`subagent` with the original agent's `sessionID`** (preserves each agent's own context; never re-spawn). **Relay the opponent's POSITION / EVIDENCE / VERDICT verbatim and in full** — do not summarize away evidence details (your selection of "what matters" is itself a bias, and the agent needs raw material to attack). Referee guidance goes in a separate `[REFEREE INTERVENTION]` section, never woven into the opponent's text:

> Opponent's argument attached (verbatim). Reply within 30 lines total:
> 1. `ATTACK` — pick the opponent's **load-bearing claim**: the one where "if this is wrong, the whole conclusion collapses." Not a peripheral number, not a stylistic choice, not merely the weakest verifiable claim. If the opponent's position rests on a **mechanism claim** (X causes Y via code path Z), the mechanism itself is the load-bearing target — attack it by tracing the code path end-to-end, not by auditing arithmetic that the conclusion doesn't depend on. Verify before asserting: read the file / run the command yourself. Name the claim, state why it is load-bearing, and show your verification.
> 2. `DEFEND` — answer the attack on you with new evidence, not restatement. Any `[UNVERIFIED]` mechanism claim that got attacked must now be verified by reading the code, or dropped.
> 3. `VERDICT` — one of `UPHOLD` / `REVISE: <new position>` / `CONCEDE`.

### Referee interventions (allowed at any round)

Insert a `[REFEREE INTERVENTION]` block when:

- **Factual error you can verify**: an agent claims X, you read the file and X is wrong — cite file:line + the correct fact, ask the agent to reconsider. (Verify it yourself first; an unverified referee hunch is not an intervention, it's noise.)
- **Attack drift**: an agent spent the round on peripheral errors — call it out, name the load-bearing claim they should have attacked instead.
- **Unverified mechanism surviving**: a position still rests on an `[UNVERIFIED]` mechanism claim after round 1 — direct that agent to the exact file/function to read.
- **Non-landable win**: the leading position has no concrete fix, or the fix is "adjust the parameter" without a specific value, mechanism, and side-effect analysis — push for specifics: which file:line, what value, what breaks.
- **Missed angle**: both agents overlook something visible in the shared evidence base — introduce it as your own observation; both agents must respond to it.
- **Value-fork grill-down**: all factual disputes are resolved, yet both sides `UPHOLD` because they optimize different user priorities (e.g., latency vs safety, simplicity vs recall) — stop debating facts, distill the single load-bearing decision fork (recommended branch + concrete consequences), and grill the user once to settle the value fork.

The referee steers direction; the agents own the evidence. If you find yourself writing the argument for an agent, stop — hand them the pointer (file, function, question) and let them do the verification.

Termination checks after every round:

| Condition | Outcome |
|---|---|
| Either side `CONCEDE` | Opponent wins |
| Positions converge | Joint win — merge packages |
| Facts converge, only a user value-fork remains | Referee grills user once on the fork → settle |
| Both `UPHOLD` with no new evidence for 2 consecutive rounds | Early stop → main thread judges |
| Round 7 reached | Main thread judges |

### Judging (main thread, only if no concession)

Score on evidence quality alone: verified claims > unverified; reproduced command output > quoted memory; specific file:line > general reasoning. Confidence, verbosity, and rhetoric count for nothing.

### Settlement

- **Winner** (`subagent` with its `sessionID`): "You won. Submit the final data package: `CONCLUSION`, `EVIDENCE LIST` (each item independently checkable), `FIX_RECOMMENDATIONS` (prioritized, each with file:line, concrete value/change, and side-effects), `CAVEATS`." Main thread relays this package to the user as the deliverable.
- **Loser** (`subagent` with its `sessionID`): "You lost on `<point>`. Write ≤10 lines: what you got wrong, why it survived your own checking, and the one check that would have caught it." Main thread appends this to the report; offer to persist durable lessons into the matching project skill (user decides).
- **Referee interventions log**: the final report must include an `INTERVENTIONS LOG` — one line per intervention (round, type, what was injected). This lets the user judge how much of the conclusion the debate actually mined vs how much the referee seeded — and hedges the referee-driven mode's built-in risk: a wrong referee steers both agents into the same ditch.

## Common Mistakes

| Mistake | Fix |
|---|---|
| Referee disguises hints as the opponent's argument ("verify X specifically" woven into the relay) | All referee input goes in a labeled `[REFEREE INTERVENTION]` block; if you're editing the opponent's message to add steering, stop |
| Referee summarizes the opponent's evidence when relaying | Relay POSITION/EVIDENCE/VERDICT verbatim; summaries embed the referee's bias about what matters |
| Setup prompt feeds candidate root causes (A/B/C/... list) | Raw facts only in the shared base; hypotheses enter later as labeled interventions |
| Attacks target peripheral errors that don't threaten the conclusion | Ask: "if my attack lands, does the opponent's conclusion actually fall?" If no — don't spend the round on it |
| Mechanism claims asserted from memory, never read | Round-1 contract: mechanism claims cite a file:line actually read, or carry `[UNVERIFIED]`; referee intervenes on survivors |
| Attacks target style, not claims | Round contract requires naming one verifiable claim + the verification performed |
| Debating unverifiable taste | Stop — this skill requires ground truth to exist |
| 7 rounds of restatement | Two no-new-evidence rounds trigger early stop |
| Shotgun attacks on everything | One claim per round; depth beats breadth |
| Winning position ends at "root cause found" with no landable fix | Referee intervenes: demand file:line + concrete value + side-effects before settlement |
| Loser's lessons vanish | Explicitly offer to write them into the relevant SKILL.md |
