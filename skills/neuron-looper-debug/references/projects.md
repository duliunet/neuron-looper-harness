# Project recipe routing

> **Read when**: selecting the project / execution channel for a diagnosis.


Select by the system under test, not by the workstation running the agent.

Project recipes are private deployment context: they live **beside this file as
`<system>.local.md`** — gitignored by `*.local.md`, never committed to this shared repo.
A clone therefore ships the method (this file, `SKILL.md`, the scripts) and no project facts.

| System under test | Read | Responsibility |
|---|---|---|
| A control plane this family already reaches | that system's `<system>.local.md`, else the project's own debug / runbook skill | Discover the node and reach it safely through the existing distributed control plane |
| A node behind that control plane, Windows-specific | `<inst>/references/<system>.local.md`, then `<inst>/references/windows.local.md` when present | Session / task / UIA recipes for that platform |
| Another project using the same control plane | that project's own runbook + its existing smoke skill | Reuse transport only; derive product expectations from its own spec and recipe |

No matching recipe (`*.local.md` absent): record the missing project context, inspect the
project's architecture and smoke entry, and add a scoped local recipe only when supported by
evidence. Do not borrow another project's flags, ports, license assumptions or acceptance
criteria — and do not commit the recipe you write.
