---
name: neuron-looper-initialize
description: "Generate or upgrade <prefix>-looper-milestone and its sibling brainstorm from the skeleton templates; upgrade retrofits the skeleton without touching case law. Manual."
---

# Neuron Looper Initialize (v80)

Purpose: generate a `<prefix>-looper-milestone` (thin instance on `neuron-looper-core`) plus its sibling `<prefix>-brainstorm` / `<prefix>-testcase`, or upgrade / migrate an existing one without touching case law.

| Moment | Do / read |
|---|---|
| No milestone for the prefix | generate — §2 (`references/modes.md`) + `references/generate.md` |
| A milestone exists | upgrade — §2b (`references/modes.md`); stamped v70 or older → migrate it with the v1.0 release first (`references/modes.md` §2b) |
| Editing any skeleton-family skill | `references/authoring-rules.md` (language + authoring rules) |
| What ports vs. what is a slot · thin layout | §0 · §1 (`references/skeleton-overview.md`) |

Fatal rules: ① An existing milestone is upgraded, never regenerated (regeneration destroys case law). ② Never transplant another domain's case law; flesh grows from the target project's own loops. ③ Generic family skills are English, with no project names, paths, dates, hashes or figures; project facts go to a gitignored `<system>.local.md`. ④ No answer to "compiling green ≠ what green?" → do not generate. ⑤ Probe the toolchain read-only and install nothing without consent.
Rest: apply the stage reads rule below to both tables.

## Read-on-entry table

Archive paths start at the repository root. For legacy checklist audits only use `docs/archive/neuron-looper/initialize-archive/checklist-legacy.md`.

Before acting, batch all triggered independent reads in one call, heading first (`neuron-looper-harness/references/read-budget.md` §3).

| Moment | Read |
|---|---|
| No milestone exists for the prefix → generate | `references/generate.md` + `references/skeleton/` (milestone-skill · brainstorm-skill · project · testcase · genome) |
| A milestone exists → upgrade | `docs/archive/neuron-looper/initialize-archive/versions.md` (all deltas through the core SKILL.md version, including §2b steps 12–13), then the skeleton files those deltas touch |
| Upgrading — the sibling `<prefix>-brainstorm` (same pass, step 5) | `neuron-looper-brainstorm/SKILL.md` (generic method); the instance keeps only `references/project-lens.md` |
| Generating or upgrading — the sibling `<prefix>-testcase` (same pass, step 5) | `references/skeleton/testcase.md` + this file's testcase slot list |
| Generating or upgrading — rules and reasons that must not be skipped | `references/anti-patterns.md` |
| Generating or upgrading an instance | `references/toolchain-probes.md` (workspace anchor and optional rendering tools) |
| New machine, fresh clone or reinstall | `references/machine-migration.md` |
| Resolving the working spec or coordinating concurrent sessions | `references/harness-hooks.md` |
| Before declaring a generation / upgrade done | `references/checklist.md` (including § Family hygiene) |
| Case-law split (step ③, upgrade v17) | `references/case-law-split.md` |

## Sections (one-line form; full text in references/)

- **Language and authoring rules** (`references/authoring-rules.md`): skeleton-family skills are English (Chinese only inside emitted artifact templates); instances follow the project's language; every generic edit is English, project-free, date/hash-free, self-grepped, with project facts in `<system>.local.md`.
- **§0 Core insight** (`references/skeleton-overview.md`): the portable skeleton is copied verbatim; slots are filled per project.
- **§1 Skeleton** (`references/skeleton-overview.md`): thin instances on a shared core — generic rules live once in `neuron-looper-core` / `neuron-looper-brainstorm`; the instance holds project routing and facts.
- **§2 Generate** (`references/modes.md`): evidence first → ≤3 questions → copy skeleton + fill slots + sibling testcase → shared diagram component → seed 2–3 error rules → version banner; probe the toolchain before ③.
- **§2c Shared components** (`references/modes.md`): shared skills (e.g. `neuron-looper-core/references/diagram.md`) are never forked per prefix.
- **§2b Upgrade mode** (`references/modes.md`): detect existing milestones first; retrofit the skeleton through the current core version, case law untouched.
