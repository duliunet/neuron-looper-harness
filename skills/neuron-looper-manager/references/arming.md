# neuron-looper-manager — moved from SKILL.md (§1, §2)

Verbatim body; section numbers unchanged so `§N` references resolve here.

## 1. Arguments

| Form | Action |
|---|---|
| `<interval> <prefix> <task…>` e.g. `10m <prefix> 同步 GitLab 近 7 天工单` | arm a session loop (§2) |
| `<interval> <prefix>` (no task) | arm a session loop with the **default task** (§1.1) |
| `run <iid> [<iid>…]` | dispatch selected issues: spawn **one subagent per issue** (§3). Listing issues in plain text right after a tick report means the same thing |
| `schedule <time phrase> <prefix> <task…>` e.g. `schedule 每天3点 <prefix> 构建完整包` | install a local schedule (§2.1) — survives session exit, runs on this machine with local skills |
| `list` | `CronList` + `systemctl --user list-timers 'neuron-looper-*'`; show id or unit / cadence / prompt head / armed time |
| `stop [<job id or unit>]` | `CronDelete`, or `systemctl --user disable --now` + remove the unit files (no id and exactly one → that one; several → one question panel) |
| empty | show this table, do nothing |

Cloud routines are out of scope (they cannot reach local skills, VMs or the intranet).
Interval ≥ 60m or clock-time wording without `schedule` → one question panel: local schedule
vs this session only.
Prefix not resolvable to an existing `<prefix>-looper-milestone` → stop and ask.

### 1.1 Default task (user-defined)

When the user gives only `<interval> <prefix>`, the task is:

```
检索 GitLab 本项目工单仓最近 14 天内 (created_at 或 updated_at ≥ 当前-14d) 的打开中的
需求/BUG 工单; 新单与他人新评论落进 .vscode/docs/<prefix>/ 收件 spec (状态头水位 + 收件表
+ 同步记录一行); 默认只分诊回写并可派发: 需要施工的单按 §3 一单一个 subagent, 也可以在报告
里列成「待你点名」清单; 已派发的不重复派。
```

The default task only triages and may dispatch; it does not by itself authorize a
product-code edit in the main thread.

## 2. Arming a session loop

1. Convert interval to cron (`Nm` → `*/N * * * *`; uneven → round and say so).
2. Tick prompt = `[manager-tick] /<prefix>-looper-milestone <task…>`; append the scope the user gave
   (time window, `只分诊回写`, "已点名的不重复派") and the cadence line
   `基准间隔 <N>m · 连续 3 空轮退避到 <3N>m, 有新内容回到 <N>m (per §4.1)`.
3. `CronCreate` (recurring). Record in the owning project's inbox spec status head:
   `job <id> · <cadence> · armed <date time> · session-only, 7-day expiry`.
4. Run the first tick now via the Skill tool (the milestone, not this skill), with the first line
   `[manager-tick] /<prefix>-looper-milestone <task…>` so it lands in the management lane.
5. Report: job id, cadence, expiry, and how to stop it (say "stop", or `CronDelete` the job).

### 2.1 Local schedule (`schedule`)

A systemd user timer that starts a fresh headless OpenCode session at the given time with
`opencode run`. The steps below are Linux / systemd; elsewhere use the OS scheduler with the
same name, report and stop rules — macOS: a launchd `~/Library/LaunchAgents/<unit>.plist` with
`StartCalendarInterval`; Windows: `schtasks /Create /TN <unit> /SC DAILY /ST 03:00 /TR "<opencode run …>"`.

1. Resolve the launcher: `type -P opencode`; if it is an alias /
   function (`type opencode`), copy its env vars and flags into the unit explicitly — units see no
   alias.
   Proxies required by the CLI go into `Environment=`; the internet proxy must not leak into
   intranet calls (the milestone strips it per request).
2. Time phrase → `OnCalendar=` (`每天3点` → `*-*-* 03:00:00`), `Persistent=true` so a missed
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
