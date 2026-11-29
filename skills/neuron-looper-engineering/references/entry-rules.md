# neuron-looper-engineering — moved from SKILL.md

Verbatim body; section numbers unchanged so `§N` references resolve here.

> **Delegation is unrestricted.** Spawn subagents for planning, search, implementation, testing or review whenever they help; no per-round permission or unlock is needed. The main thread keeps adjudication, the final receipts and the gates — a subagent's report never replaces your own check of load-bearing claims. Orchestration discipline: `neuron-looper-crew/references/crosscheck.md`; crew fan-out: `neuron-looper-crew`.
> **Invoke this skill for every repository edit.** Any change to code, scripts, config or repo docs goes through this loop; do not hand-edit in the main thread, even for a one-line fix. A clear user request may invoke engineering directly — harness / Gate 2 is the default path for ambiguous goals, not a precondition.

A self-driving loop that carries one repo task from a written spec to a pushed commit, always **through the framework conventions and companion skills** — never hand-rolled outside them. Run autonomously end to end; pause only per "When to pause". Everything emitted to the user (spec, stage announcements, findings, report) follows the user's current language (`neuron-looper-core/references/language.md`); this file is English for the instructions. Announce each stage as you enter it.

**Review and evolution are hard exits (v63).** A code / scripts / config change closes on an **independent** review (a review subagent or `neuron-looper-crew/references/crosscheck.md`), never a self-review; docs / trivial edits may self-review and must say so. A process-level finding from that review is written back into the owning skill **in the same round** — a lesson that lives only in the spec is not evolution.

The target repository and its two skill layers are supplied by the calling milestone: framework / substrate conventions (named by the project's `repo-map`) and product / business conventions (the project's own `<prefix>-*` skills). Never assume a framework here; when invoked standalone, infer the repo from the working directory and confirm the two layers in one line before Stage 5 writes anything. The house dialect is in `references/code-conventions.md`: read it before the first edit and apply it whether or not the repository uses a framework.
