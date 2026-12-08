---
name: neuron-looper-crew
description: "Multi-agent work in three modes — crew: split work into roles with non-overlapping claims and dispatch in one message; crosscheck: colliding splits so independent reports corroborate; debate: two agents cross-examine a disputed conclusion while the main thread referees. Use when fan-out or adversarial verification earns its cost."
---

# Neuron Looper Crew

Purpose: an execution style, not a gate — split a batch of independent issues (or one slice) into roles, write non-overlapping claims, dispatch background subagents in one message, then adjudicate. Harness, testify, gates and the construction report all still run. A batch of ≥ 3 independent issues fires it automatically (`goal-card.batch`; receipt `crew✓@<coordinate>` or `crew n/a: <reason>`, checked by `receipt-check.py --phase`).

| Moment | Read |
|---|---|
| Position · manager-only main thread | `references/position.md` |
| Entry routing · unit = issue · role routing (§0–§2) | `references/dispatch.md` |
| Claims · briefs · adjudication · receipt · anti-patterns (§3–§7) | `references/claims-briefs-adjudication.md` |
| Teamwork / swarm mode (shared board · `share`/`branch` workspaces · persistent `waiting` · stall watch) | `references/teamwork-mode.md` |
| **crosscheck mode** — splitting perspectives so reports corroborate · colliding prompts · adjudicating disagreement · two-phase blind-then-board | `references/crosscheck.md` (its sections under `references/crosscheck/`) |
| **debate mode** — a Verification court or a disputed high-stakes conclusion with verifiable ground truth | `references/debate.md` |
| Single-slice role blueprint | `neuron-looper-core/references/crew.md` (+ instance project-notes `## crew`) |

Fatal rules: ① The main thread publishes, accepts and re-verifies; it never writes the implementation. ② Claims are written before dispatch; no two units share a path or port. ③ All briefs go out in one message, all in the background, each self-contained. ④ Adjudicate one report at a time and re-verify load-bearing claims — never relay. ⑤ Substrate changes, two-reading requirements and deployment are never dispatched; over-cap units are queued and named, never dropped.
Rest: see the read table — on entering a row, the next tool call is a `Read` of that file (skip if read this session after the last compaction).

## Sections (one-line form)

- **§0 Entry routing**: issue ids → batch dispatch; one slice → single-slice crew; undefined work → discussion lane. Default 3 concurrent units, ≤5 live agents (`--max=N`); skip units already building.
- **§1 Unit = issue**: one milestone subagent per issue.
- **§2 Role routing**: automatic, never re-asked; deployment is never dispatched.
- **§3 Claims**: directories, ports and spec rows claimed before dispatch.
- **§4 Briefs**: one message, all background; verifier builds its own baseline without reading the implementation; tester runs only the card's cells; ops diagnosis is read-only.
- **§5 Adjudication**: one at a time, never a relay.
- **§6 Receipt and report**: receipts per unit, queued units named.
- **§7 Anti-patterns**: see the reference.
- **§8 Teamwork mode**: when a native swarm board exists, prefer `share`/`branch` workspaces for parallel authors (`inherit` for readers/verifiers), peer `@mention` handoffs, persistent `waiting` workers (revive instead of re-spawn; merge before `kill`), and in-place model switching on quota/stall; otherwise fall back to hub-and-spoke subagents (`references/teamwork-mode.md`).
