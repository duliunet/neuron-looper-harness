<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-en-dark.svg">
    <img src="docs/assets/banner-en-light.svg" alt="neuron-looper-harness — a self-driving dev loop, constrained by a shared glossary" width="900">
  </picture>
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-Apache%202.0-blue.svg" alt="License: Apache 2.0"></a>
  <a href="CHANGELOG.md"><img src="https://img.shields.io/badge/version-v1.0-informational.svg" alt="Version v1.0"></a>
  <img src="https://img.shields.io/badge/PRs-welcome-brightgreen.svg" alt="PRs welcome">
</p>

<p align="center">
  <a href="README.zh-CN.md">简体中文</a>
  ·
  <a href="CHANGELOG.md">Changelog</a>
  ·
  <a href="LICENSE">License</a>
  ·
  <a href="https://github.com/duliunet/neuron-looper-harness">GitHub</a>
</p>

# neuron-looper-harness

A family of agent skills for a self-driving development loop: turn one request into a landed commit, with grounding, judgment, implementation, tests, review, and write-back all written down, and people confirming only at the gates.

The hook is the **Term Awakening System**. Development is constrained by glossary terms, so the human and the model stay on one vocabulary. Specs and code point at those terms instead of redefining them, and wording does not drift as the work goes on.

This repository ships **12 generic skills**. They are not tied to any one product or company. From v71 on, shared rules live in `neuron-looper-core` (the milestone core) and `neuron-looper-brainstorm` (the generic decision method). Each project's `<prefix>-looper-milestone`, `<prefix>-brainstorm`, and `<prefix>-testcase` are thin instances that hold only project routing and project facts. `neuron-looper-initialize` generates those instances in the project itself; they are not part of this repo.

neuron-looper-harness is prompt-driven: the skills and checklists are the framework. It ships one checker script (`term-gate.py`, Python 3 stdlib) that scores the term table, plus an optional lock helper for multi-agent work and an optional OpenCode plugin.

The version stamp is the `(vNN)` in the `neuron-looper-core` title. An instance's `references/project.md` records the minimum core it needs as `core_min`. If the core is missing or older than that, the instance stops.

## Contents

- [Why a shared glossary](#why-a-shared-glossary)
- [Term Awakening System](#term-awakening-system)
- [The development pipeline](#the-development-pipeline)
- [The twelve skills](#the-twelve-skills)
- [What you get](#what-you-get)
- [Three standing rules](#three-standing-rules)
- [Prerequisites](#prerequisites)
- [Install](#install)
- [First generate](#first-generate-initialize)
- [How to use](#how-to-use)
- [Artifact drawers](#artifact-drawers)
- [Language](#language)
- [FAQ](#faq)
- [Contributing](#contributing)
- [License](#license)

## Why a shared glossary

Without a genome, the same idea often picks up a new wording in every file. A short, made-up example:

**Before** — three files, three wordings, no shared decision:

> Spec: "the request is retried after a short wait."<br>
> Code: `sleep(30)` with no comment about what 30 is.<br>
> Review: "the SLA window looks tight."

The user is then asked, and chooses **accept** (`收`) for a term the model proposed.

**After** — one frozen row, everything else points at it:

> Genome row T12: **request deadline** — the wall-clock limit after which a request fails and is not retried. Decision method: measured at the caller. Thresholds: set per RPC. Source: the user's answer at the start-work panel.<br>
> The spec copies that row **verbatim** into `Terms & definitions` (`术语与口径`). The body says only "request deadline" and `Basis: request deadline`.<br>
> Code: `const deadline = 30_000 // see T12`<br>
> Commit trailer: `Terms: T12`

That is all "awakening" means: a candidate is listed, you decide, and the row becomes the only source of truth.

## Term Awakening System

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/term-awakening-en-dark.svg">
    <img src="docs/assets/term-awakening-en-light.svg" alt="Term awakening lifecycle: a candidate is listed, the user chooses accept, edit, reject, or later, an accepted term becomes a genome row, the spec copies those rows, code and commits reference them, and slice exit checks that old wording is gone." width="900">
  </picture>
</p>

**"Awakening" is a metaphor.** Terms do not enter the table by themselves, and the model cannot add a row. A concept that turns up in discussion or construction is first written into the candidate table (`Candidates & rejected` / `候选与不收`) as `pending` (`待问`). At session entry the same table also receives concepts that older specs already use but the genome does not yet list. The user then chooses one of four answers (English and Chinese forms are the same answer; see [Language](#language)):

- **Accept** (`收`) — take the recommended name, definition, parent, and category
- **Edit** (`改`; `change` is also accepted) — edit one or more of those fields
- **Reject** (`不收`) — record the rejection and do not ask again unless the user raises it
- **Later** (`以后再问`) — leave it as a candidate

Only a user answer creates, edits, or retires a row. The row's `Source` is the coordinate of that answer. Independent review is not part of term admission; it happens only after code is written.

The table is the project's **genome**. It outlives every spec.

| Piece | Where it lives |
|---|---|
| Source of truth | `<prefix>-looper-milestone/references/<prefix>.genome.md` (fallback for instances not yet renamed: `terms.md`) |
| Rules | `skills/neuron-looper-core/references/term-pointers.md` |
| Language and aliases | `skills/neuron-looper-core/references/language.md` |
| Gate script | `skills/neuron-looper-core/scripts/term-gate.py` |
| Empty table | `neuron-looper-initialize` copies `references/skeleton/genome.md` when it generates an instance. Root terms are asked one at a time; the first row appears only after a yes. |

Once a term is accepted, it is frozen. Everything else points at it instead of writing a second definition:

- A spec copies the rows it uses, **verbatim**, into its `Terms & definitions` section (`术语与口径`) for the columns `ID · Term · Definition · Decision method · Thresholds · Source · Status`. The body of the spec may cite those terms by name or by ID (a spec is written by agents for agents), with a `Basis:` (`依据：`) line on a section and a `Basis terms` (`依据术语`) column on the plan table.
- Anything said to the user (chat, status reports, questions, summaries, review reports) uses the plain name plus a short plain explanation — never a bare ID, and never a name followed by an ID in parentheses.
- IDs are the internal index: the genome, specs, code comments `see Txx` at the definition site and at any inline re-implementation, and a commit trailer `Terms: T03,T05` for tooling.

A wording change is cleaned up in a **single pass**: the genome row, every spec in the spec directory that still states the old wording (rewrite an active spec; rewrite a closed or wholly replaced spec, or give it a one-line `superseded → …` banner), the project's locked-rules file when one is named, and the README section. Whoever lands the change does the cleanup; the other side only verifies (a reviewer never edits specs to close this item). At slice exit, `supersede✓` means the count of leftover old wording is 0. After a row changes, every descendant is marked `reconfirm` (`待复核`) until the user reconfirms it.

`term-gate.py` runs at the discussion panel, at the start of construction, and at review gates. Redefining a term in a spec, instead of citing its name, fails the gate. A recorded `term-gate: PASS` is checked again at later gates, not trusted from last time. Headless timer ticks never scan and never ask about terms. Term changes are cleaned up in the same slice; they do not wait for the documentation cadence used for experience notes, architecture notes, and README history.

## The development pipeline

The genome constrains wording throughout. The loop itself, once a project instance exists, is:

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/pipeline-en-dark.svg">
    <img src="docs/assets/pipeline-en-light.svg" alt="Development pipeline: spec, test, implement, review, commit, distill." width="900">
  </picture>
</p>

1. **Goal card** — every invoke starts here. Write `目标 · 完成标准 · 类型 · 不做` in the working spec before any construction gate.
2. **Brainstorm** — Gate 0 of the discussion lane: should we change this, and what? Six questions, a veto trial, and an output contract. No code.
3. **Spec** — the thin slice spec, including a verbatim `Terms & definitions` table for the terms it uses.
4. **Test** — engineering writes or runs tests first; at milestone Gate 2, `testify` sizes verification to risk and writes a test-plan card, then the project's smoke skill runs.
5. **Implement** — surgical edits, reuse before inventing. Every repository change goes through `neuron-looper-engineering`.
6. **Independent review** — after the code is written, never during term admission. A separate session reviews the diff; the main thread asks the user before acting on findings.
7. **Commit / SHIP** — green tests, the slice-exit checklist, and a `Terms:` trailer when the change cites genome rows. Push is a later, explicit step.
8. **Distill** — write back lessons that can be restated as rules; case law that still names an incident stays in the project instance.

On a live project the entry point is the generated `<prefix>-looper-milestone`. It routes each turn onto the manage, discuss, or build lane and runs the four gates. Typical construction: harness writes the goal card and scans earlier conclusion records → `bg-memory` rebuilds the panorama → you confirm the restatement and whether a review court is needed → `engineering` (test → change → independent review → SHIP) reaches green (milestone Gate 1) → Gate 2 `testify` + smoke → Gate 3 → write-back.

People are asked to decide in four places: the start-work panel, the long-run ignition sign-off, a Gate 3 red that points at design, and any change to a philosophy they already pinned. Everything else defaults to self-driving.

**Detailed maps** (who calls whom, and one round from a request to a recallable conclusion). The two diagrams below are hand-written SVGs with English labels, in the same style as the artwork above. The TypeScript source that first described this layout is still in `docs/diagrams/` (see `docs/diagrams/README.md`). The older Remotion frames `docs/looper-flow-A.png` and `docs/looper-flow-B.png` remain in the tree but are no longer used in this README.

**Who calls whom**

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/who-calls-whom-en-dark.svg">
    <img src="docs/assets/who-calls-whom-en-light.svg" alt="Who calls whom: a user request, an optional GitLab issue, or a timer tick enters the orchestration layer (project milestone, harness, optional brainstorm), then stage pieces (bg-memory, optional debate, engineering, testify, smoke base, testcase), then the control plane and write-back." width="900">
  </picture>
</p>

**One-round lifecycle**

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/round-lifecycle-en-dark.svg">
    <img src="docs/assets/round-lifecycle-en-light.svg" alt="One-round lifecycle: discuss (spec only), build (each slice clears the gates then ships), and close (write-back a conclusion the next round can recall)." width="900">
  </picture>
</p>

## The twelve skills

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/skill-family-en-dark.svg">
    <img src="docs/assets/skill-family-en-light.svg" alt="Skill family map: the twelve generic skills, with generated project instances shown dashed." width="900">
  </picture>
</p>

| Skill | Role | In one line |
|---|---|---|
| **core** | Shared milestone core | Every thin `<prefix>-looper-milestone` loads it first: manage / discuss / build routing, spec control, the stage chain, four gates, ship, discipline, crew and ticket conventions. The entry file is short; details are in `references/*-detail.md`. |
| **brainstorm** | Generic decision method | Discussion-lane Gate 0: should we change this, and what? Goals, veto, cost, output contract. A project `<prefix>-brainstorm` adds only `references/project-lens.md`. |
| **harness** | Orchestrator | Goal card → ground by kind → decide whether to open a court → route (code goes to engineering; design / ops / research / docs stay on the main thread) → accept against the card → write `▶ 结论记录`. Gear modes, evidence split, git inventory, and the seven-round diagnosis cap are in its references. |
| **bg-memory** | Stage 1 grounding | Rebuild a module panorama (where it lives, data flow, progress) and flag drift against the architecture note. |
| **engineering** | Engineering loop | Test → edit (surgical first; reuse a framework when one exists) → independent code review → SHIP. Every repository edit uses this loop, including a one-line fix. |
| **pm** | Discussion-lane lead-in | When the idea is still fuzzy: a real need, boundaries, 2–3 directions plus one aggressive direction, each with a prototype still. Writes a need card into the spec. No veto, no code. |
| **initialize** | Skeleton generator | Generates or upgrades `<prefix>-looper-milestone`, `<prefix>-brainstorm`, and `<prefix>-testcase`. From v71 the instances are thin (SKILL ≤ 60 lines); generic rules are not copied. Also documents the optional OpenCode plugin install (copy steps, no installer script). |
| **gitlab** | Task-source adapter | Credentials → project → list issues → pick one → route to the owning milestone. Never writes product code. |
| **testify** | Test economy | First step of every slice's Gate 2: size verification to risk, write a test-plan card, then hand off to the project's smoke skill. |
| **debug** | Testify, extended | When diagnosis or verification must cross machines, processes, or desktop sessions. Project recipes stay in the project. |
| **crew** | Multi-agent dispatch | Only when the user asks this turn. Non-overlapping claims, then concurrent subagents. Adds no skipped gates. Modes: dispatch, crosscheck, debate. |
| **manager** | Timers and dispatch | User-triggered only. Arms, lists, or stops session loops and local schedules. A tick triages and writes back; it does not write product code or run harness. |

## What you get

| | | |
|---|---|---|
| **A shared vocabulary** | **Gates you can read back** | **Thin project instances** |
| Terms enter only when you say yes. Specs copy rows verbatim; code points with `see Txx`. | Goal card, review, tests and write-back are written down. People confirm at the gates, not on every step. | Generic rules live here. `initialize` generates a short router in *your* repo, with no product facts copied the other way. |
| **Independent review after code** | **Test economy** | **Optional OpenCode hook** |
| Term admission has no review court. After the diff exists, a separate session reviews it. | `testify` sizes verification to risk, then your project's smoke skill runs. | A per-turn reminder and a self-check every 30 tool calls, only in sessions that actually run a milestone. |
| **Crew when you ask** | **Project-agnostic** | **Apache-2.0** |
| Dispatch, crosscheck or debate, this turn, with no skipped gates. | No product, host or company identity in the generic skills. | Use, modify and share under the [Apache License 2.0](LICENSE). |

## Three standing rules

1. **Ground, then judge.** No decision, motion, or restatement is written from memory. It has to sit on a live panorama.
2. **A review court is read-only.** Nobody edits files during review. Implementation is a separate stage after the court.
3. **A contradiction is a motion.** When two authoritative sources disagree on a checkable fact, do not split the difference and do not quietly pick a side. Freeze, name the conflict, trace it, open a court, and correct the side that is wrong.

## Prerequisites

This family does not run from a copy-paste alone:

| Need | What "enough" means | If it is missing |
|---|---|---|
| An agent that can load skills | OpenCode; see Install | The files are only documents |
| Workspace layout | Specs in `docs/<prefix>/`; archives in `docs/<prefix>/archive/`; hard-to-reproduce evidence in `runs/<prefix>/`; regenerable artifacts under `$HOME/tmp/<purpose>`; architecture notes in the code repo's `docs/architecture/`. Full table: `skills/neuron-looper-harness/references/workspace-layout.md` | Stage 0 cannot find the working spec, or evidence lands in the wrong tree |
| A git repository | Stage 2 pulls, then pins a baseline; SHIP pushes the whole change | The baseline is a made-up coordinate |
| Optional per-turn plugin | An adapter or the goal/cron bundle in OpenCode's global plugin directory | Work still runs; resume and construction self-checks lose one safety net |
| Python 3.8+ and git | Python 3.8+ (standard library only) and git; Node 18+ only for the optional plugin. Any OS: on Windows run `py` or `python` where the docs say `python3` | The term checker and its tests do not run |
| A Gate 2 smoke base | Each project's own smoke skill on a real path; comment- or docs-only changes may rely on a compile green | Construction cannot pass Gate 2 |

It also helps to put three things in the agent's `AGENTS.md`: output language, environment red lines (hosts that must not be touched), and commit discipline. The family's "write to the user in Simplified Chinese" follows that file; if you do not set it, the model uses its default language. When the user is writing in another language this turn, replies and new specs follow that language instead ([Language](#language)).

## Install

OpenCode discovers skills in these locations:

| Scope | Path |
|---|---|
| Global | `~/.config/opencode/skills/` |
| Project | `<project>/.opencode/skills/` |
| Compatible | `~/.agents/skills/` (and the same directory inside a project) |

Global install:

```bash
git clone https://github.com/duliunet/neuron-looper-harness.git ~/src/neuron-looper-harness
mkdir -p ~/.config/opencode/skills
cp -r ~/src/neuron-looper-harness/skills/* ~/.config/opencode/skills/
ls ~/.config/opencode/skills | wc -l
# → 12   (a smaller number means the source path was wrong)
```

If the skills root does not exist yet, a symlink keeps one copy in sync:

```bash
ln -s ~/src/neuron-looper-harness/skills ~/.config/opencode/skills
```

### Optional hook (recommended)

The copy above is the knowledge. This step adds a per-turn reminder: the global plugin injects the entry pack (status head, current slice card, ⏳) and, only in sessions that actually run a milestone, asks for a self-check every 30 tool calls.

1. In `skills/neuron-looper-harness/assets/goal-cron/`, run `node --test` (Node 18+); it must be green.
2. Make sure no other plugin under `~/.config/opencode/plugins/` injects a per-turn context (two hooks inject twice).
3. Copy that directory to `~/.config/opencode/plugins/looper-goal-cron/` (Windows: `%USERPROFILE%\.config\opencode\plugins\`), then restart OpenCode.

- OpenCode only. On other agents skip this step; the skills work without it.
- To verify, compare the installed files with the source directory. To roll back, delete the copy and restart.

`python3 scripts/test-all.py` in this repo runs the JavaScript suites, the term-gate tests and the spec-lock test.

## First generate (`initialize`)

Installing the generic skills does not create an entry point. `initialize` generates a three-piece instance for your project. It asks at most three questions; the answers set the quality of what is generated:

| Question | A useful answer | If you cannot answer |
|---|---|---|
| Compile-green is not which green? (what Gate 3 judges) | Quant = backtest A/B; service = load; protocol = interop; UI = E2E + visual regression | It will not generate — use `neuron-looper-engineering` alone |
| What does the verdict artifact look like? | Which numbers are read, and along which dimensions | The slots stay empty and every later round has to fill them |
| Where do specs live, which sibling skills exist, which one is brainstorm? | Stage 0 load path and the write-back list | If `<prefix>-brainstorm` is missing, it is generated first |

The result is `<prefix>-looper-milestone` (router) + `<prefix>-brainstorm` (discussion-lane veto court) + `<prefix>-testcase` (case library). Case law starts empty and is written back from later verdicts.

Then check the machine by hand with the checklist in `skills/neuron-looper-initialize/references/toolchain-probes.md` §3 (interpreters, workspace, credentials file, repos, plugin, temp directory). Every `FAIL` must be fixed; a `WARN` (often a missing `.active-spec` pointer or plugin) is written down.

Record four lines in the instance `repo-map.md` after the check: `Machine`, `Harness hook`, `Goals`, and `Toolchain`. Moving machines follows `skills/neuron-looper-initialize/references/machine-migration.md`.

## How to use

Skills are invoked in natural language (the model matches the description and loads the skill). They are not slash commands:

```
use neuron-looper-harness to add Y to module X
help me recall how the scheduler was designed     (hits bg-memory)
I have a fuzzy idea, help me sort it out          (hits pm)
generate a looper for myproject                   (hits initialize)
what tasks are open                               (hits gitlab)
```

You can also name the skill: `@neuron-looper-pm I have a fuzzy idea`.

Slash commands such as `/goal` and `/loop` belong to the optional workspace plugin, not to this skill family. A path like `/neuron-looper-xxx` is not an OpenCode skill invoke. Whether to spawn subagents is the user's decision this turn — "this looks parallelizable" is not authorization. `manager` is user-triggered only.

### Everyday phrases

The only project entry point is `<prefix>-looper-milestone`. It chooses the lane.

| You say | Lane | What happens |
|---|---|---|
| "Is this idea worth doing?" | Discuss | PM directions → six-question veto court → spec (goals / assumptions / falsifiers / startable items) → handoff panel |
| "Start work" (spec is in construction and startable) | Build | Slice spec → pull and pin a baseline → harness foundation → engineering (edit + independent review) → Gate 1 → Gate 2 testify / smoke → Gate 3 → SHIP |
| "Wrap up / stop here / open a new session" | Any | Corpus + rewritten status head + git inventory + a one-screen handoff card; the spec stays in progress |
| "Close it out" | Milestone close | Wording scan to 0 → write `▶ 结论记录` → mark closed |
| "Archive" | Closed, no open questions | Move to archive; read-only afterwards |
| "Crew on #1 #2" | Style, not a new lane | Non-overlapping claims → concurrent background agents → main thread reviews each result |
| A timer tick | Manage (first line `[manager-tick]`) | Triage / dispatch / status write-back only; no product code, no harness |

## Artifact drawers

These files are generated in the **project**, not in this repository:

| File | What it holds | Commit? |
|---|---|---|
| `references/case-law.md` | Project rulings | In the project repo, not here |
| `references/repo-map.md` | Runtime coordinates, machine rows | In the project repo, not here |
| `references/gitlab.md` | That project's issue tracker, title shape, labels, credentials location | In the project repo, not here |
| `references/<prefix>.genome.md` | The project's term genome | In the project repo, not here |

A lesson may enter a generic `SKILL.md` (or `neuron-looper-core`) only after it has been rewritten so it stands without naming a symbol or an incident. If it cannot be detached from the evidence, it stays case law. Sharing a milestone means sharing `SKILL.md` + `references/project.md` and asking the other side to install the same or a newer `neuron-looper-core`. Do not send the rest of the project files.

Generic skills contain no deployment facts. Project facts live under that project's `<prefix>-looper-milestone/references/`. Code dialect that is not project-specific lives in `neuron-looper-engineering/references/code-conventions.md`.

## Language

Skill bodies, trigger words, and cited rulings are English (more stable for the model, and easier to share). Chinese appears only in **product templates** that are later grepped back from a spec, a note, a README, or a ticket (status words, record lines such as `🏗 奠基记录`).

Questions, option lists, new specs, new docs and replies follow the **user's current language**. Existing project files keep the language they were written in; they are not rewritten to match a later turn. Fixed headings (`Terms & definitions` / `术语与口径`, `Candidates & rejected` / `候选与不收`, and the other genome headings) and the picks you type (`accept` / `收`, `edit` / `改`, `reject` / `不收`, `later` / `以后再问`, `[auto]` / `【自动档】`, `[manual]` / `【手动档】`) are aliases of each other. `term-gate.py` accepts both forms. The full table is `skills/neuron-looper-core/references/language.md`.

Runtime output still follows `AGENTS.md` when that file sets a language, unless the current turn is clearly in another language.

## FAQ

**Does the model add terms by itself?** No. It may propose a name, a definition, a parent and a category. Only your answer writes, edits or retires a row.

**Do I have to use OpenCode?** The skills are documents any agent can read. Skill *invocation*, the optional hook installer, and the per-turn entry pack are built for OpenCode. Other agents get an explicit `SKIP` from the installer, not a fake success.

**Is this tied to one product?** No. This repository is a generic family. Project routing and project facts live in the thin instance `initialize` generates inside your repo.

**How is the version stamped?** The `(vNN)` in the `neuron-looper-core` title. An instance records the minimum it needs as `core_min`. If the core is missing or older than that, the instance stops.

**Are `/goal` and `/loop` part of this family?** No. Those slash commands belong to the optional workspace plugin. Skills are invoked in natural language, or by naming the skill with `@…`.

**What if I already have Chinese headings in a genome?** Leave them. Chinese aliases stay valid; do not rename a heading just to match the English canonical form.

## Contributing

PRs are welcome. Please:

- Keep generic skills **project-agnostic**: no product names, hosts, IPs or chat ids.
- Run `python3 scripts/test-all.py` before you send a change (JavaScript suites, term-gate, spec-lock).
- Treat `neuron-looper-core` as the place for shared rules, and keep the resident `SKILL.md` budgets small.
- When a wording or a heading has a Chinese and an English form, accept both; do not invent a third.
- Do not add CI badges or usage statistics that this repository does not actually have.

## License

Licensed under the [Apache License 2.0](LICENSE).
