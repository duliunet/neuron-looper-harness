# neuron-looper-manager — moved from SKILL.md

Verbatim body; section numbers unchanged so `§N` references resolve here.

> **Output language.** This file is in English; everything emitted to the user follows the
> user's current language (`neuron-looper-core/references/language.md`).
>
> **Position in the family.** A thin control panel over the client's session scheduler
> and the machine's local schedules (Linux systemd user timers, macOS launchd, Windows
> Task Scheduler). Session-scheduler tools, named once: OpenCode — `/automation` and
> `tools.automation.create` / `list` / `pause` / `resume` / `delete` (OpenCode ≥ 2.3.1;
> on by default since 2.4.0); Claude Code — `CronCreate` / `CronList` / `CronDelete`.
> After that, say create / list / pause / resume / delete the job. Manager list / stop uses delete, not pause or resume. It arms the timer and
> fixes two contracts: the **tick contract** (triage + write-back only) and the **work
> contract** (one subagent per issue the user names). The actual work never happens inside
> a tick; it happens in a subagent that calls `<prefix>-looper-milestone` explicitly.
