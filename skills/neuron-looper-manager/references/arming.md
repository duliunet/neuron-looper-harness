# neuron-looper-manager — moved from SKILL.md (§1, §2)

Verbatim body; section numbers unchanged so `§N` references resolve here.

## 1. Arguments

| Form | Action |
|---|---|
| `<interval> <prefix> <task…>` e.g. `10m <prefix> sync GitLab issues from the last 7 days` | arm a session loop (§2) |
| `<interval> <prefix>` (no task) | arm a session loop with the **default task** (§1.1) |
| `run <iid> [<iid>…]` | dispatch selected issues: spawn **one subagent per issue** (§3). Listing issues in plain text right after a tick report means the same thing |
| `schedule <time phrase> <prefix> <task…>` e.g. `schedule daily at 03:00 <prefix> build the full package` | install a local schedule (§2.1) — survives session exit, runs on this machine with local skills |
| `list` | list session jobs + the local schedules (Linux / systemd: `systemctl --user list-timers 'neuron-looper-*'`; macOS: `launchctl list | grep neuron-looper`; Windows: `schtasks /Query /TN \neuron-looper\`); show id or unit / cadence / prompt head / armed time |
| `stop [<job id or unit>]` | delete the session job, or remove the local schedule (Linux / systemd: `systemctl --user disable --now` + remove the unit files; macOS: `launchctl bootout gui/$(id -u)/<unit>` + remove the plist; Windows: `schtasks /Delete /TN <unit> /F`) (no id and exactly one → that one; several → one question panel) |
| empty | show this table, do nothing |

Cloud routines are out of scope (they cannot reach local skills, VMs or the intranet).
Removing `~/.config/opencode/plugins/looper-goal-cron/` and restarting OpenCode stops timers
that plugin armed; they will not appear under `tools.automation.list`. If an inbox job id is
not in the client's session-job list, warn rather than assume it is gone.
Interval ≥ 60m or clock-time wording without `schedule` → one question panel: local schedule
vs this session only.
Prefix not resolvable to an existing `<prefix>-looper-milestone` → stop and ask.

### 1.1 Default task (user-defined)

When the user gives only `<interval> <prefix>`, the task is:

```
Search this project's GitLab issue repo for open feature / bug issues created or updated in
the last 14 days (created_at or updated_at ≥ now-14d); file new issues and other people's new
comments into the inbox spec under .vscode/docs/<prefix>/ (state-head watermark + inbox table
+ one sync-log line). By default only triage and write back, and dispatch when useful: issues
that need building get one subagent each per §3, or are listed in the report's 「待你点名」
(awaiting your pick) list; never dispatch an issue twice.
```

Write the actual prompt in the user's current language (`neuron-looper-core/references/language.md`).

The default task only triages and may dispatch; it does not by itself authorize a
product-code edit in the main thread.

## 2. Arming a session loop

1. Convert the interval to the client's trigger (OpenCode may use `every` or a cron expression;
   Claude Code uses a cron expression: `Nm` → `*/N * * * *`; uneven → round and say so).
2. Tick prompt = `[manager-tick] /<prefix>-looper-milestone <task…>`; append the scope the user gave
   (time window, "triage and write back only", "never re-dispatch a picked issue") and the cadence line
   `base interval <N>m · back off to <3N>m after 3 empty ticks, back to <N>m on new content (per §4.1)`.
3. If the client has no session scheduler (OpenCode < 2.3.1 with automations unavailable,
   automations disabled, or a client with neither `/automation` nor `Cron*`), say so and offer
   manual ticks or a §2.1 local schedule; do not invent tools. Otherwise create a recurring
   session job with the client's scheduler, using a conservative contract: current session;
   the action is the tick prompt; the trigger is `every` or a cron expression (backoff may use
   a cron expression such as `7,37 * * * *`). Record `session-only` as session-scoped if the
   client supports it; do not invent a TTL; if the client reports a lifetime, record that.
   Do not invent API field names. Record in the owning project's inbox spec status head:
   `job <id> · <cadence> · armed <date time> · session-only`.
4. Run the first tick now via the Skill tool (the milestone, not this skill), with the first line
   `[manager-tick] /<prefix>-looper-milestone <task…>` so it lands in the management lane.
5. Report: job id, cadence, and how to stop it (say "stop", or delete the job).

### 2.1 Local schedule (`schedule`)

A systemd user timer that starts a fresh headless OpenCode session at the given time with
`opencode run`. The steps below are Linux / systemd. Elsewhere use the OS scheduler with the
same name, report and stop rules:
put the full command (working directory, env vars, flags, log redirect) in a small wrapper
script, then schedule the wrapper —
- macOS: `~/Library/LaunchAgents/<unit>.plist` with `Label` = `<unit>`, `ProgramArguments` = the
  wrapper, `WorkingDirectory`, `StandardOutPath` / `StandardErrorPath`, and
  `StartCalendarInterval` from the time phrase; load with `launchctl bootstrap gui/$(id -u) <plist>`,
  remove with `launchctl bootout gui/$(id -u)/<unit>`.
- Windows: `Register-ScheduledTask` (PowerShell) with a trigger from the time phrase and the
  wrapper as the action, or `schtasks /Create /TN <unit> /TR "<wrapper>" /SC <schedule> /ST <HH:MM> /F`
  (`/TR` is limited to 261 characters, hence the wrapper).

1. Resolve the launcher: `type -P opencode`; if it is an alias /
   function (`type opencode`), copy its env vars and flags into the unit explicitly — units see no
   alias.
   Proxies required by the CLI go into `Environment=`; the internet proxy must not leak into
   intranet calls (the milestone strips it per request).
2. Time phrase → `OnCalendar=` (`daily at 03:00` → `*-*-* 03:00:00`), `Persistent=true` so a missed
   firing runs at next boot. Show the parsed calendar and `systemd-analyze calendar` output.
3. Unit name `neuron-looper-<prefix>-<slug>`; files in `~/.config/systemd/user/`:
   - `.service`: `Type=oneshot`, `WorkingDirectory=<workspace>`,
     `ExecStart=<launcher> <flags> "[manager-tick] /<prefix>-looper-milestone <task…>"`, where
     `<launcher>` is `opencode run` (add `--agent`/`--model` as needed),
     stdout/stderr appended to `~/.local/state/neuron-looper/<unit>.log`.
   - `.timer`: the `OnCalendar=` above.
4. Permission mode: the headless run cannot answer prompts. Use the flags the user's own
   launcher already carries; if none, one question panel (allowed-tools list vs the user's
   usual mode) — never pick a broader mode silently.
5. `systemctl --user daemon-reload && systemctl --user enable --now <unit>.timer`; then
   `list-timers` to show the next firing. `loginctl show-user $USER -p Linger` = `no` → tell the
   user the timer only fires while logged in (`loginctl enable-linger` lifts that; their call).
6. Record in the owning project's inbox spec status head:
   `timer <unit> · <OnCalendar> · armed <date time> · log <path>`.
7. Offer one dry run now (`systemctl --user start <unit>.service`) — only if the user says yes,
   since it runs the full task.
