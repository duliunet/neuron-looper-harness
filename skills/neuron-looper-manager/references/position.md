# neuron-looper-manager — moved from SKILL.md

Verbatim body; section numbers unchanged so `§N` references resolve here.

> **Output language.** This file is in English; everything emitted to the user follows the
> user's current language (`neuron-looper-core/references/language.md`).
>
> **Position in the family.** A thin control panel over `CronCreate` / `CronDelete` (session
> loops) and systemd user timers (local schedules). It arms the timer and fixes two contracts:
> the **tick contract** (triage + write-back only) and the **work contract** (one subagent per
> issue the user names). The actual work never happens inside a tick; it happens in a subagent
> that calls `<prefix>-looper-milestone` explicitly.
