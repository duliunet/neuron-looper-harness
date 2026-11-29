# neuron-looper-gitlab — moved from SKILL.md

Verbatim body; section numbers unchanged so `§N` references resolve here.

> **Output language.** This file is written in English; everything the skill emits
> to the user follows the workspace convention (Simplified Chinese by default, per
> the global AGENTS.md).
>
> **Position in the family.** This is a **task-source adapter**, not a loop. It does
> exactly: resolve credential → identify project → pull issues → pick one → route to
> a milestone → write the result back. The actual gate chain lives entirely in the
> `<prefix>-looper-milestone` it routes to. **This skill never writes product code.**
>
> **Genericity discipline.** No host name, group, or repository name is hardcoded
> here. Every workspace-bound fact (GitLab address, repo→milestone map, out-of-domain
> owners) is **discovered at runtime** and recorded in the workspace corpus per §6 —
> never frozen into this file. **"Workspace corpus" means the owning project's milestone:
> `<prefix>-looper-milestone/references/gitlab.md`** (one file per project; see Appendix W).

---
