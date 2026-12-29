<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-en-dark.svg">
    <img src="docs/assets/banner-en-light.svg" alt="neuron-looper-harness — a self-driving dev loop, constrained by a shared glossary" width="900">
  </picture>
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-Apache%202.0-blue.svg" alt="License: Apache 2.0"></a>
  <a href="CHANGELOG.md"><img src="https://img.shields.io/badge/version-v1.2-informational.svg" alt="Version v1.2"></a>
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

Stops concept and terminology drift when AI coding agents such as Claude Code, Codex, and Cursor work on long-running projects: one request becomes a verified commit, and a person confirms only at the key gates. The shared glossary behind this is the **Term Awakening System**, so specs and code point at the same terms instead of redefining them.

```mermaid
flowchart LR
  A["Request"] --> B["Ground & Glossary Gate"]
  B --> C["Brainstorm / Spec"]
  C --> D["Implement & Test"]
  D --> E["Independent Review"]
  E --> F["Commit & Write-back"]
```

**Quick start** — no git needed. Paste this into OpenCode, Codex, Claude Code, Cursor, or any coding agent:

```text
Please install the skills from https://github.com/duliunet/neuron-looper-harness for this environment, read its README to learn the workflow, and walk me through initializing it for my project.
```

<details>
<summary>Manual install with git (optional)</summary>

Global install for OpenCode. Other clients that support skills can use their own skills directory. See [Install](#install) for the symlink option.

```bash
git clone https://github.com/duliunet/neuron-looper-harness.git ~/src/neuron-looper-harness
mkdir -p ~/.config/opencode/skills
cp -r ~/src/neuron-looper-harness/skills/* ~/.config/opencode/skills/
ls ~/.config/opencode/skills | wc -l
# → 12   (a smaller number means the source path was wrong)
```

</details>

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
- [Architecture and version notes](#architecture-and-version-notes)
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
| Rules (full text: `term-pointers-detail.md`) | `skills/neuron-looper-core/references/term-pointers.md` |
| Language and aliases | `skills/neuron-looper-core/references/language.md` |
| Gate script | `skills/neuron-looper-core/scripts/term-gate.py` |
| Empty table | `neuron-looper-initialize` copies `references/skeleton/genome.md` when it generates an instance. Root terms are asked one at a time; the first row appears only after a yes. |

Once a term is accepted, it is frozen and everything else points at it:

- A spec copies the rows it uses **verbatim** into `Terms & definitions` (`术语与口径`); its body cites them by name or ID, with a `Basis:` (`依据：`) line per section and a `Basis terms` (`依据术语`) plan column.
- The user only sees plain names with a short explanation, never a bare ID and never a name followed by an ID in parentheses; IDs stay in the genome, specs, `see Txx` code comments and the `Terms: T03,T05` commit trailer.
- A wording change is cleaned up in **one pass** by whoever lands it: the genome, every active / in-flight spec still using the old wording (closed or archived specs keep their historical wording and are checked when reopened), the locked-rules file when named, and the README. Descendants become `reconfirm` (`待复核`) until the user confirms; `supersede✓` at slice exit means zero leftovers.

`term-gate.py` runs at the discussion panel, the start of construction and review gates. Redefining a term instead of citing it fails; a recorded PASS is re-checked at later gates. Headless timer ticks never scan or ask.

## The development pipeline

The genome constrains wording throughout. The loop itself, once a project instance exists, is:

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/pipeline-en-dark.svg">
    <img src="docs/assets/pipeline-en-light.svg" alt="Development pipeline: spec, test, implement, review, commit, distill." width="900">
  </picture>
</p>

1. **Goal card** — `目标 · 完成标准 · 类型 · 不做` in the working spec before any construction gate.
2. **Brainstorm** — discussion Gate 0: six questions, a veto trial, an output contract; no code.
3. **Spec** — a thin slice spec with its verbatim terms table. Before the first "start building", the spec gets one independent spec review (`neuron-looper-harness/references/spec-review.md`); specs whose slices are all tweaks, and wording / config-only specs, are out of scope (`spec-review: n/a`).
4. **Test** — Write tests first. Outside the shortcut below, call `neuron-looper-testify` immediately after engineering passes. It selects the risk tier and routes smoke testing. Every exit runs `skills/neuron-looper-harness/scripts/receipt-check.py <spec> --phase`.
5. **Implement** — surgical edits, reuse first, always through `neuron-looper-engineering`.
6. **Independent review** — the agent first assumes bugs, lists where they likely hide and asks you (review those, skip review for ordinary changes only, or type your own); a separate session then reviews the diff, and the main thread asks you before acting on findings.
7. **Commit / SHIP** — green tests, the slice-exit checklist (with its own `screenshot` line for a visible-surface slice), a `Terms:` trailer when the change cites genome rows; push is a later, explicit step.
8. **Distill** — lessons restated as rules go back to the generic skills; incident-specific case law stays in the instance.

**Phase line (v79).** The spec state head has two fields: `状态` (lifecycle) and `阶段` (phase, v79). Exactly one phase is current: `brainstorm` → `spec` → `engineering` → `testify` → `gates` → `ship` → `close`. It routes to the next artifact; it is not proof that a phase ran. A failed review, a red testify / smoke or a red Gate 3 sends it back to `engineering`. A missing or unknown `阶段` means: set `阶段: brainstorm` and restart in the discussion lane. `receipt-check.py --phase` checks the chain and the cards each phase needs, including the lightweight `gate3` card (`verdict` · `gear` · `coordinate`): `阶段: ship` needs a `gate3` pass, except the shortcut below. New specs carry `receipt-schema: v81`; a spec without that row whose file name is dated before 2026-12-08 is legacy and gets warnings only.

**Gate 2 shortcut.** Only non-integrated docs, config or eligible tweaks may record `testify n/a` with a reason and omit multi-node smoke and Gate 3. Keep a green receipt and actual test results. Verify frontend changes with a screenshot and URL. Any existing Gate 3 must pass. Only T0 permits `smoke n/a` with a reason. T1–T3 need a smoke invocation coordinate.

**Testcase receipt.** For a green slice at T2/T3, with `smoke✓`, or marked as a bug fix, put `receipt.testcase` in its `gate2-record` or write the equivalent in that slice’s prose. Give `✓` with an existing `.case.json` path, session coordinate or commit hash, or `n/a` with a reason. If the schema is `receipt-schema: v82` or newer **or** the filename date is 2026-12-25 or later, a missing receipt produces a warning and fails strict checks. Earlier specs get this warning only with explicit `--strict`.

**Multi-round convergence (on-demand).** Single-round slices and tweaks skip this with zero overhead. When a spec enables `Multi-round campaign: on`, carries an active `## ▶ Round ledger` without a `Multi-round campaign: off` marker (or advances round by round), [`round-convergence.md`](skills/neuron-looper-harness/references/round-convergence.md) governs: a one-line state-head `Campaign summary` row readable directly by Tier R, an append-only `## ▶ Round ledger` (distinguishing `round-end` rows from non-counting `replan` event rows, filtered by track on compaction recovery), one preserved campaign `goal-card` with fixed-denominator item IDs (`A1..Ak`), a unified two-transition stall check, a non-redundant round-end closing block + copyable continuation prompt chosen by the five next-action states (continue the current round, start the next round, unblock, run formal close, closed; omitted in 【自动档】 only while the same turn keeps working; a bare "continue" adopts it only when all four preconditions hold: same track, a recent valid prompt, unchanged premises and constraints, no open higher-priority decision, blocker or approval), and formal-close spec exhaustion that invites a next-goal brainstorm without writing `⏳` back into the closed spec.

On a live project the entry point is the generated `<prefix>-looper-milestone`: it routes each turn to the manage, discuss or build lane and runs the four gates (full build: goal card → `bg-memory` panorama → you confirm the restatement → `engineering` to green, Gate 1 → Gate 2 `testify` + smoke, checked by `receipt-check.py --phase` → Gate 3 `gate3` card → write-back).

By default the loop runs in 【手动档】 (manual gear): discussion, new slices and each slice exit ask the user (a single actionable next item may start within authorization, except at a manual-gear multi-round round end, which pauses), and the start-work panel, the long-run ignition sign-off, a Gate 3 red that points at design, and any change to a philosophy they already pinned always need the user's decision. Only 【自动档】 (auto gear) answers routine choices itself, and it still stops for its stop-and-ask cases (contradiction, diagnosis cap, stall with no new scope, core findings, red-line approvals, irreversible steps). A turn that ends never claims it will continue automatically; it says it pauses and gives a next message the user can paste unchanged, except for a closed spec, a blocked round or a decision with no safe default.

**Detailed maps** (who calls whom, and one round from a request to a recallable conclusion). The two diagrams below are hand-written SVGs with English labels, in the same style as the artwork above.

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
| **harness** | Orchestrator | Goal card → genome seed → ground by kind → decide whether to open a court → route (code goes to engineering; design / ops / research / docs stay on the main thread) → accept against the card → write `▶ 结论记录`. Entry runs the genome-alignment preflight (one `Genome alignment:` line copied into the state head). Gear modes, spec review, evidence split, git inventory, and the seven-round diagnosis cap are in its references. Its reports and asks carry the Design + Alignment lines. |
| **bg-memory** | Stage 1 grounding | Rebuild a module panorama (where it lives, data flow, progress) and flag drift against the architecture note. |
| **engineering** | Engineering loop | Test → edit (surgical first; reuse a framework when one exists) → independent code review (including genome fidelity) → SHIP. Every repository edit uses this loop, including a one-line fix. |
| **pm** | Discussion-lane lead-in | When the idea is still fuzzy: a real need, boundaries, 2–3 directions plus one aggressive direction, each with a prototype still. Writes a need card into the spec. No veto, no code. |
| **initialize** | Skeleton generator | Generates or upgrades `<prefix>-looper-milestone`, `<prefix>-brainstorm`, and `<prefix>-testcase`. The milestone entry stays thin (SKILL ≤ 60 lines). New testcase instances include `scripts/run-case.py`. |
| **gitlab** | Task-source adapter | Credentials → project → list issues → pick one → route to the owning milestone. Never writes product code. |
| **testify** | Test economy | First call at Gate 2 outside the shortcut. Size verification to risk, write a test-plan card, name the evidence tier (`real` real-device screenshot, viewed in-session when the model can read images, or `diagram` + test results), then hand off to the project's smoke skill. Its receipt is checked by `receipt-check.py --phase`. |
| **debug** | Testify, extended | When diagnosis or verification must cross machines, processes, or desktop sessions. A `gate2` whose smoke recipe names a remote node (`remote_node`) fires it automatically (`debug✓@<coordinate>` or `debug n/a: <reason>`). Project recipes stay in the project. |
| **crew** | Multi-agent dispatch | An execution style, not a gate. A batch of ≥ 3 independent issues fires it automatically (`goal-card.batch`; `crew✓@<coordinate>` or `crew n/a: <reason>`, checked by `receipt-check.py --phase`). Non-overlapping claims, then concurrent subagents. Adds no skipped gates. Modes: dispatch, crosscheck, debate. |
| **manager** | Timers and dispatch | User-triggered only. Arms, lists, or stops session loops and local schedules. A tick triages and writes back; it does not write product code or run harness. |

## What you get

| | | |
|---|---|---|
| **A shared vocabulary** | **Gates you can read back** | **Thin project instances** |
| Terms enter only when you say yes. Specs copy rows verbatim; code points with `see Txx`. | Goal card, review, tests and write-back are written down. People confirm at the gates, not on every step. | Generic rules live here. `initialize` generates a short router in *your* repo, with no product facts copied the other way. |
| **Independent review after code** | **Test economy** | **Lightweight checks** |
| Term admission has no review court. After the diff exists, a separate session reviews it. | `testify` sizes verification to risk, then your project's smoke skill runs. | Four Python helpers check terms and receipts, manage spec locks and inventory the workspace. |
| **Crew for a batch** | **Project-agnostic** | **Apache-2.0** |
| A batch of ≥ 3 independent issues fires crew automatically. Dispatch, crosscheck or debate, with no skipped gates. | No product, host or company identity in the generic skills. | Use, modify and share under the [Apache License 2.0](LICENSE). |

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
| A Gate 2 smoke base | Use the project's smoke skill on a real path and record evidence or an allowed exemption under the Gate 2 rules above | Construction cannot pass Gate 2 |

It also helps to put three things in the agent's `AGENTS.md`: output language, environment red lines (hosts that must not be touched), and commit discipline. The family's output language follows that file; if you do not set it, the model uses its default language. When the user is writing in another language this turn, replies and new specs follow that language instead ([Language](#language)).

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

If you also store generated project instances in an OpenCode skills directory, pass `--skills-root <directory>` to `term-gate.py --workspace` or set `NEURON_LOOPER_SKILLS_ROOTS` to that directory.

### Archives and verification

For upgrades, keep `docs/archive/neuron-looper/` beside the skills tree. If you copied the skills, also copy that directory to `~/.config/opencode/docs/archive/neuron-looper/`. If you linked the skills, resolve the repository root from the link target.

From the repository root, run `python3 scripts/test-all.py` with Python 3.8+ to check term-gate, spec-lock, receipt-check, workspace-hygiene and the testcase runner. All five suites use the Python standard library. Run on Unix with Bash and `ps` for process tests.

## First generate (`initialize`)

Installing the generic skills does not create an entry point. `initialize` generates a three-piece instance for your project. It asks at most three questions; the answers set the quality of what is generated:

| Question | A useful answer | If you cannot answer |
|---|---|---|
| Compile-green is not which green? (what Gate 3 judges) | Quant = backtest A/B; service = load; protocol = interop; UI = E2E + visual regression | It will not generate — use `neuron-looper-engineering` alone |
| What does the verdict artifact look like? | Which numbers are read, and along which dimensions | The slots stay empty and every later round has to fill them |
| Where do specs live, which sibling skills exist, which one is brainstorm? | Stage 0 load path and the write-back list | If `<prefix>-brainstorm` is missing, it is generated first |

The result is `<prefix>-looper-milestone` (router) + `<prefix>-brainstorm` (discussion-lane veto court) + `<prefix>-testcase` (case library). Case law starts empty and is written back from later verdicts.

Once you have cases, use the [runner guide](skills/neuron-looper-initialize/references/skeleton/testcase.md) to validate and preview them with `--validate` and `--run --all --dry-run`. Run only reviewed cases. Both `shell` and `ssh` execute local Bash commands. Each run under `runs/testcase/` saves `report.md`, `snapshot.json` and per-case assertions. The report compares against the previous run. Use `--diff` to compare saved runs without writing files. After three consecutive passes, `--promote` can move a draft to `trusted`. The runner cleans up its own process groups, including on failure or interruption.

Then check the machine by hand with the checklist in `skills/neuron-looper-initialize/references/toolchain-probes.md` §3 (interpreters, workspace, credentials file, repos, temp directory). Every `FAIL` must be fixed; a `WARN` (often a missing `.active-spec` pointer) is written down.

Record the machine in the instance `repo-map.md` after the check: `Machine` and `Toolchain`. Moving machines follows `skills/neuron-looper-initialize/references/machine-migration.md`.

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

Slash commands such as `/goal` and `/automation` are OpenCode built-ins, not part of this skill family. A path like `/neuron-looper-xxx` is not an OpenCode skill invoke. Spawning subagents needs no authorization: subagents may be spawned for any work whenever they help, and a batch of ≥ 3 independent issues fires `neuron-looper-crew` automatically. `manager` is user-triggered only.

### Everyday phrases

The only project entry point is `<prefix>-looper-milestone`. It chooses the lane.

| You say | Lane | What happens |
|---|---|---|
| "Is this idea worth doing?" | Discuss | PM directions → six-question veto court → spec (goals / assumptions / falsifiers / startable items) → handoff panel |
| "【自动档】" / "[auto]" | Build, self-driving | Minimal questions; before each next slice it takes without asking, one 【剩余估算】 / [remaining estimate] block (slices left · ids and names · rough effort or time · one alignment line) |
| "Start work" (spec is in construction and startable) | Build | Slice spec → pull and pin a baseline → harness foundation → engineering (edit + independent review) → Gate 1 → Gate 2 testify / smoke → Gate 3 → SHIP |
| "Wrap up / stop here / open a new session" | Any | Corpus + rewritten status head + git inventory + a one-screen handoff card; the spec stays in progress |
| "Close it out" | Milestone close | Wording scan to 0 → write `▶ 结论记录` → mark closed |
| "Archive" | Closed, no open questions | Move to archive; read-only afterwards |
| "Crew on #1 #2" | Style, not a new lane | Non-overlapping claims → concurrent background agents → main thread reviews each result |
| A timer tick | Manage (first line `[manager-tick]`) | Triage / dispatch / status write-back only; no product code, no harness |

In the build lane, check for goal drift, repeated failures and repeated actions every 30 tool calls. Follow the written checklist.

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

Questions, option lists, new specs, new docs and replies follow the **user's current language**. Existing project files keep the language they were written in; they are not rewritten to match a later turn. Fixed headings (`Terms & definitions` / `术语与口径`, `Candidates & rejected` / `候选与不收`, and the other genome headings) and the picks you type (`accept` / `收`, `edit` / `改`, `reject` / `不收`, `later` / `以后再问`, `[auto]` / `【自动档】`, `[manual]` / `【手动档】`) are aliases of each other, as are the multi-round campaign headings and markers (`## ▶ Round ledger` / `## ▶ 轮次台账`, `Multi-round campaign: on` / `多轮专项: on`). Templates in the skill files are written English-first and rendered in the user's language. `term-gate.py` accepts both forms. The full table is `skills/neuron-looper-core/references/language.md`.

Runtime output still follows `AGENTS.md` when that file sets a language, unless the current turn is clearly in another language.

## Architecture and version notes

This repository ships **12 generic skills**. They are not tied to any one product or company. From v71 on, shared rules live in `neuron-looper-core` (the milestone core) and `neuron-looper-brainstorm` (the generic decision method). Each project's `<prefix>-looper-milestone`, `<prefix>-brainstorm`, and `<prefix>-testcase` are thin instances that hold only project routing and project facts. `neuron-looper-initialize` generates those instances in the project itself; they are not part of this repo.

neuron-looper-harness is prompt-driven: the skills and checklists are the framework. It ships a few optional helper scripts (Python 3 stdlib): the term-table checker `term-gate.py` (which also prints the genome-alignment verdict), the receipt checker `receipt-check.py`, the advisory spec lock `spec-lock.py` for multi-session work, and the read-only worktree / scratch inventory `workspace-hygiene.py`.

The latest public release is **v1.2**. The working tree keeps the `neuron-looper-core` skeleton stamp `(v80)` and `receipt-schema: v81` for new specs.

**Since v1.2** (unreleased, including harness v83e)

- **Stage reads** — The six-stage [Per-Stage Fetch Manifest](skills/neuron-looper-harness/references/read-budget.md#per-stage-fetch-manifest) replaces duplicate reading lists. Batch the sections needed now and run independent read-only checks together within one gate. Keep dependent checks in order.
- **Session genome** — Read the genome before the spec and reuse it across skills. Refresh after context compaction, a file change or a new or changed term. Alignment checks still run.
- **One set of tier rules** — [Lite entry](skills/neuron-looper-harness/references/checklist-lite.md) reduces reading. Only a clear, non-core edit touching ≤2 files and ≤50 net lines qualifies as a `tweak`. It must introduce no mechanism, change no API or contract, and involve no integration. With inputs and approval in place, write the goal and both gate cards together, then validate in order. Core and uncertain changes require the full process and independent review in a fresh session.
- **Receipt checks** — 13 regression tests cover the P0 fixes for seven classes of false passes and alignment parsing. A multi-word filename can no longer hide a `DRIFT` verdict on the `Genome alignment` line.
- **Testcase write-back** — For green slices, [Gate 2](skills/neuron-looper-harness/references/gate-contracts.md) checks for a testcase receipt whenever the tier is T2/T3, smoke passed or the slice fixed a bug. Record the case or explain why it does not apply.
- **Testcase runner** — `initialize` now copies a [Python runner](skills/neuron-looper-initialize/references/skeleton/testcase-runner.py) into each new case library. It archives successes and failures, compares runs and tracks which drafts are ready to promote.
- **Portable setup** — The OpenCode-specific plugin has been removed. The four lightweight Python helpers remain. [Skill changelogs](docs/archive/neuron-looper/changelogs/) and [initialize history](docs/archive/neuron-looper/initialize-archive/) now live outside the runtime skills.

An instance's `references/project.md` records the minimum core it needs as `core_min`. If the core is missing or older than that, the instance stops.

## FAQ

**Does the model add terms by itself?** No. It may propose a name, a definition, a parent and a category. Only your answer writes, edits or retires a row.

**Do I have to use OpenCode?** No. Any agent can read the instructions. For automatic discovery, use a client that supports skills and install them in its skills directory.

**Is this tied to one product?** No. This repository is a generic family. Project routing and project facts live in the thin instance `initialize` generates inside your repo.

**How is the version stamped?** The public release tag is v1.2. The internal skeleton stamp is the `(vNN)` in the `neuron-looper-core` title (v80 in this release); new specs carry `receipt-schema: v81`. An instance records the minimum it needs as `core_min`. If the core is missing or older than that, the instance stops.

**Are `/goal` and `/automation` part of this family?** No. They are OpenCode built-ins. Skills are invoked in natural language, or by naming the skill with `@…`.

**What if I already have Chinese headings in a genome?** Leave them. Chinese aliases stay valid; do not rename a heading just to match the English canonical form.

## Contributing

PRs are welcome. Please:

- Keep generic skills **project-agnostic**: no product names, hosts, IPs or chat ids.
- Run `python3 scripts/test-all.py` before you send a change (term-gate, spec-lock, receipt-check, workspace-hygiene, testcase-runner).
- Treat `neuron-looper-core` as the place for shared rules, and keep the resident `SKILL.md` budgets small.
- When a wording or a heading has a Chinese and an English form, accept both; do not invent a third.
- Do not add CI badges or usage statistics that this repository does not actually have.

## License

Licensed under the [Apache License 2.0](LICENSE).
