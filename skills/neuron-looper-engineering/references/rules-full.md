# Hard constraint, scope and pause rules — full text

> neuron-looper-engineering reference. **Read when**: a rule's scope or a pause rule is unclear. `SKILL.md` holds the one-line form.

> **Delegation is unrestricted.** Spawn subagents for any work — planning,
> search, implementation, testing, review — without asking for a per-round
> unlock and without recording an authorization. The main thread keeps
> adjudication, the acceptance evidence and the gates; a subagent's summary is
> not a receipt, and the main thread re-checks every load-bearing number.
> Keep the orchestration contracts (one issue per subagent, non-overlapping
> claims / worktrees / ports, return contracts relayed verbatim, rotate at 800k,
> dismiss at Verdict). The platform limits nesting to one level, so a subagent
> cannot itself fan out; the main thread spawns on its behalf.
>
> **Engineering is the lane for repository edits.** Any change to code, scripts,
> config or repo docs goes through this loop. A clear user request may invoke it
> directly; harness / Gate 2 is the default for ambiguous goals, not a
> precondition. "I spawned subagents, so I skipped harness" stays invalid —
> execution style and process discipline are orthogonal.
>


A standardized self-driving loop that carries one repo task from a written spec
all the way to a pushed commit. Every implementation and test step is done
**through the relevant framework conventions and companion skills** — the loop
never hand-rolls code outside them.

> **Output language.** This skill is written in English, but everything the loop
> emits to the user — the spec, stage announcements, review findings, the final
> report — is written in **Simplified Chinese**, per the user's global AGENTS.md. English
> here is for the instructions; Chinese is for the conversation.

A project may ship a framework / substrate layer shared by several products and a
business layer specific to this repository. The loop routes work two ways: shared
substrate work to the project's framework skills, repository-specific work to its
business skills (Stage 2). The calling milestone names both layers; the generic loop
never hard-codes a framework's skill names.

It runs as one accountable loop; subagents may take parallel slices, but the
main thread integrates, verifies and ships. Parallel breadth helps research and
independent review; it never replaces the final check.

Default to running **autonomously** end to end. Pause only when genuinely stuck
(see "When to pause").

## The `<prefix>`: which project this loop serves

When the user invokes this loop they name a **project repo prefix**. That prefix
determines two things:

- **Governing conventions** — the two-layer split from Stage 2: shared substrate
  follows the project's framework skills; repository-specific logic follows the
  project's own `<prefix>-*` skills, discovered by name.
- **Where lessons get distilled** (Stage 5) — experience flows back into the
  project's own corpus skills (overall architecture, module specifics, test
  lessons, frontend lessons), named by the milestone's `repo-map` or discovered by
  prefix.

If the user doesn't state a prefix, infer it from the repo/directory name and
confirm in one line before Stage 5 writes anything. Everywhere below, `<prefix>`
means this value.

## The five stages

```
1. SPEC        write a short spec (≤1000 chars). This is the plan.
       │
2. REFERENCE   pick governing skills — the project's framework skills + its <prefix>-* business skills.
       │
3. CORE LOOP   ┌─► TEST ─► IMPLEMENT ─► CODE-REVIEW ─┐   repeat until
       │       │                             │        │   green + clean
       │       │                             ▼        │
       │       │                    (finding found    │
       │       │                    → real fix → re-review
       │       │                    until it converges)│
       │       └───────────────◄───────────────────┘
       │
4. SHIP        .gitignore check ─► commit ─► push ─► aggregate /code-review
       │
5. DISTILL     capture ≤3 one-line lessons in the spec's `📝 待整理` block each slice;
               write them into <prefix>-frame (whole) / -frame-<module> / -frame-test / -frontend
               only on a consolidation trigger (references/doc-cadence.md in the harness skill)

   ⟪Engineering Principles⟫ (10) — not a sixth stage, but a constraint
     cutting across 2 and 3: the selection principle (7 reuse &
     existing dependencies) is settled at Stage 2; the other nine
     are measured every round at Stage 3, during IMPLEMENT and review.
```

Announce each stage as you enter it so the user can follow along.

## When to pause and ask

Autonomous is the default. Stop and ask only when continuing means guessing at
something you can't verify:

- **Ambiguous direction** — the task has multiple genuinely different readings
  and picking wrong wastes real work. List the options; don't silently choose.
- **No governing skill + forking design** — neither a framework nor a
  `<prefix>-*` skill fits and the from-scratch approach forks in ways that are
  the user's call.
- **Stuck on red** — the same test has failed ~3 rounds despite *distinct* fix
  attempts. That usually means the problem is upstream (wrong assumption, missing
  context, environment). Surface it with what you've tried rather than flailing.
- **Scope surprise** — the task needs a decision that's the user's (data loss,
  unexpected dependency, architectural fork).

When you pause, give a compact status: what's green, what's red, what you tried,
and the specific question. Then wait.
