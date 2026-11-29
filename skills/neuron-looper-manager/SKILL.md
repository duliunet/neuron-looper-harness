---
name: neuron-looper-manager
description: "Arm / list / stop session loops and local schedules for the neuron-looper family; ticks triage, write back and may dispatch one subagent per issue. User-triggered only; never runs on its own."
disable-model-invocation: true
---

# Loop & Schedule Manager (neuron-looper-manager)

Purpose: a thin control panel to arm / list / stop session loops (the client's built-in scheduler) and local schedules (Linux systemd user timers, macOS launchd, Windows Task Scheduler), fixing the tick contract (triage + write-back) and the work contract (one subagent per user-named issue). User-triggered only.

| Moment | Read |
|---|---|
| Position · supreme disciplines (§0) | `references/position.md` · `references/supreme-disciplines.md` |
| Arguments · default task · arming a loop / local schedule (§1–§2) | `references/arming.md` |
| Work contract · named issue → subagent · reviewing deliveries (§3) | `references/work-contract.md` |
| Tick hygiene · idle back-off · when to stop and ask (§4–§5) | `references/tick-hygiene.md` |
| Management lane | `references/management-lane.md` |

Fatal rules: ① Runs only when the user asks this round; never arm a loop, timer or wakeup on your own initiative. ② Every tick prompt starts `[manager-tick] /<prefix>-looper-milestone ` and stays control-plane: triage, write-back, dispatch — no product code, no design decisions. ③ Every subagent prompt opens with the explicit milestone call. ④ Test-environment access stays in the issue; point at the note id, never copy logins. ⑤ "停 / stop / 关掉" → delete or disable first, then report; never re-arm in the same turn.
Rest: see the read table — on entering a row, the next tool call is a `Read` of that file (skip if read this session after the last compaction).

## Sections (one-line form)

- **§0 Disciplines 1–6**: user-triggered · marked tick prompt · explicit milestone call in subagents · access stays in the issue · stop means stop · tick is control-plane (pre-v38 jobs re-armed once).
- **§1 Arguments · §1.1 default task**: see `references/arming.md`.
- **§2 Arming · §2.1 local schedule**: see `references/arming.md`.
- **§3 Work contract · §3.1 named issue · §3.2 main-thread review of every delivery**: see `references/work-contract.md`.
- **§4 Tick hygiene · §4.1 idle back-off · §5 when to stop and ask**: see `references/tick-hygiene.md`.
