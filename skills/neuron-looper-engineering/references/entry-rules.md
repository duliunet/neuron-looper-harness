# Engineering entry and review

**Delegation is unrestricted.** Spawn subagents for planning, search, implementation, testing or review whenever they help; no per-round permission or unlock is needed. The main thread keeps adjudication, the final receipts and the gates — a subagent's report never replaces your own check of load-bearing claims. Orchestration discipline: `neuron-looper-crew/references/crosscheck.md`; crew fan-out: `neuron-looper-crew`.

One issue per agent, disjoint claims, worktrees and ports, verbatim return contracts. Rotate past 800k, dismiss at Verdict. Only the main thread may fan out (one nesting level). It integrates, verifies every load-bearing figure and ships. Delegation never bypasses harness.

**Invoke this skill for every repository edit.** Any change to code, scripts, config or repo docs goes through this loop; do not hand-edit in the main thread, even for a one-line fix. Core back-end algorithms, framework base and uncertainty always require full harness and mandatory fresh-session independent review. Prior grounding never waives either. Otherwise default to harness. Direct engineering requires an eligible tweak or the user's explicit request for engineering (work-kinds.md §2b.1). Retain all required cards. Only pure prose with no executable, config or contract change counts as docs-only. External notes without repository edits stay in harness.

Use companion skills for every implementation and test. Announce each stage in the user’s language (`neuron-looper-core/references/language.md`), including spec, findings and report.

**Review and evolution are hard exits (v63).** A code / scripts / config change closes on an **independent** review (a review subagent or `neuron-looper-crew/references/crosscheck.md`), unless the user explicitly skips an ordinary review per `review-brief.md`. Only docs-only changes may self-review and must say so. A process-level finding from that review is written back into the owning skill **in the same round** — a lesson that lives only in the spec is not evolution.

The target repository and its two skill layers are supplied by the calling milestone: framework / substrate conventions (named by the project's `repo-map`) and product / business conventions (the project's own `<prefix>-*` skills). Never assume a framework here; when invoked standalone, infer the repo from the working directory and confirm the two layers in one line before the first write. The house dialect is in `references/code-conventions.md`: read it before the first edit and apply it whether or not the repository uses a framework.

Default to autonomous execution within approvals. Stop conditions and prefix resolution: `rules-full.md`. Stage order and exit criteria: `stages.md`.
