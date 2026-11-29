# neuron-looper-debug — moved from SKILL.md (§0)

Verbatim body; section numbers unchanged so `§N` references resolve here.

> **Position in the family**: an execution extension of `neuron-looper-testify`,
> called when diagnosis or verification crosses machines, processes, versions or
> desktop sessions. Testify owns test depth, independence, budgets, verdicts and
> findings; this skill owns reaching the right target and collecting remote proof.
> It does not replace the project's smoke skill or create another acceptance gate.
> Generic instructions are English; user-facing output follows the user's language.
>
> **Project recipes are local, never committed.** A deployment's flags, ports, hosts, node
> ids, versions and dated evidence live in the active milestone instance's `<inst>/references/<system>.local.md`
> (gitignored by `*.local.md`). Absent recipe → derive from that project's own debug runbook
> and record the missing context; never invent one and never commit it here.

## 0. Entry and hand-off

1. **Invoke testify first**, unless already invoked for this run. Consume its test
   plan card; a read-only diagnosis uses the same card with a question and a falsifier,
   without inventing a code change or milestone. Do not repeat completed cells.
2. Read the applicable project reference, discover the existing control channel,
   and bind the target identity before executing a probe.
3. Invoke the project's smoke skill for product verification. This skill supplies
   the remote execution context, not a hand-written replacement for that recipe.
   Preserve testify's next-call rule: where a smoke invocation is due immediately,
   enter this extension from that smoke skill rather than inserting it before the call.
4. Return evidence and findings to testify and the caller. A successful remote
   command is not a product verdict; only the pre-registered cell can supply one.
