# neuron-looper-manager — moved from SKILL.md (§0)

Verbatim body; section numbers unchanged so `§N` references resolve here.

## 0. Supreme disciplines

1. **User-triggered only.** This skill runs only when the user asks for it in the current round —
   natural language, or `@neuron-looper-manager` (frontmatter `disable-model-invocation: true`). Outside it, never create a session job or a local schedule — never call the client's session-scheduler tools,
   `ScheduleWakeup`, `RemoteTrigger`, the `schedule` skill, or install a timer / crontab entry on
   your own initiative — not to
   "keep an eye on" something, not as a follow-up, not because a loop looks useful.
2. **Every tick calls the milestone explicitly, with the management marker.** The armed prompt must begin with
   `[manager-tick] /<prefix>-looper-milestone ` so each firing goes through that skill's gate chain
   in the **management lane** (control plane: triage / status write-back / dispatch list; no product code inline; it may dispatch subagents).
   A bare task sentence as tick prompt is forbidden.
3. **Every subagent prompt opens with the explicit milestone call** (§3). A subagent that gets a
   bare task description will hand-roll the work and skip the gates.
4. **Test-environment access stays in the issue.** Specs and subagent prompts point to the issue
   note id; host logins and similar access details are never copied out of it.
5. **Stop means stop.** On "停 / stop / 关掉", delete the session job (or disable the local schedule) first,
   then report.
   Never re-arm in the same turn.
6. **The tick is control-plane, not a worker.** `[manager-tick]` puts the milestone in its
   management lane: read / triage / write inbox rows / report. It may dispatch subagents, but it
   must **not** edit product code inline, make design decisions, or run harness / engineering in
   the tick itself. Work starts by dispatching a subagent (§3); a tick may dispatch when triage
   shows a clear issue. See `references/management-lane.md`. Existing jobs armed before v38 lack
   the marker — re-arm them once, or they run as ordinary milestone calls.
