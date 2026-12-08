---
name: neuron-looper-debug
description: "Distributed remote diagnosis and test execution for the neuron-looper family, extending testify with existing MCP, PTY and desktop channels; includes Windows node recipes (remote shell, Task Scheduler, session 0/2, Desktop/UIA). Project recipes live in `<system>.local.md`. Manual."
---

# Neuron Looper Debug

Purpose: execution extension of `neuron-looper-testify` for diagnosis or verification that crosses machines, processes, versions or desktop sessions — reach the right target and collect remote proof. Testify owns depth, verdicts and findings. A `gate2` whose `smoke_recipe` names a remote node (`remote_node`) fires it automatically (`debug✓@<coordinate>` or `debug n/a: <reason>`, checked by `receipt-check.py --phase`).

Fatal rules: ① Invoke testify first and consume its plan card; never repeat completed cells. ② Bind the target identity (process, flags, PID, endpoint) before any probe. ③ Product verification runs through the project's smoke skill; a successful remote command is not a verdict. ④ A timeout may follow success — inspect effects, never blind replay. ⑤ Project recipes live only in gitignored `<system>.local.md`; never invent or commit one.
Rest: see the read table — on entering a row, the next tool call is a `Read` of that file (skip if read this session after the last compaction).

| Moment | Read (this skill) |
|---|---|
| Entry / hand-off order (§0) · local-recipe rule | `references/entry-and-handoff.md` |
| Remote execution context · channel ladder · isolation / observation / stopping (§1–§3) | `references/remote-execution.md` |
| Return contract · authoring and maintenance (§4–§5) | `references/return-and-authoring.md` |

## Read-on-entry table (progressive disclosure)

**Rule of the next read**: entering a row's moment, the next tool call is a Read
of that file unless already read in this session after the last compaction.
Sibling skill paths below are relative to the parent skills directory.

| Moment | Read |
|---|---|
| First remote diagnosis or test in a run | `neuron-looper-testify/SKILL.md` |
| Selecting the project and execution channel | `references/projects.md`, then the project-specific debug notes in the active milestone instance (`<inst>/references/*.local.md`, e.g. `<system>.local.md`, `windows.local.md` for Windows nodes) when present |
| Writing any verdict or receipt | `neuron-looper-testify/references/verdicts.md` |
| A precondition fails, a run is invalid, a task waits, or an A/B comparison starts | `neuron-looper-testify/references/stop-rules.md` |
| Closing the report | `neuron-looper-harness/references/status-report.md` and testify's findings contract |

## Sections (one-line form)

- **§0 Entry**: testify first → project reference + bind target → smoke skill → return evidence to testify.
- **§1 Remote execution context**: extend the existing test plan card with a remote-context block.
- **§2 Execute through existing capabilities**: discover tools first; channel ladder MCP → HTTP RPC → …; verify the real endpoint; separate transport / method / effect; no replay on ambiguity; keep worker boundaries.
- **§3 Isolation, observation and stopping**: see the reference.
- **§4 Return contract**: evidence + findings back to testify and the caller.
- **§5 Authoring and maintenance**: method here, deployment facts in `<system>.local.md`.
