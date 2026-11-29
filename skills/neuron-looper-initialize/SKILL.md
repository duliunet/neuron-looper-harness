---
name: neuron-looper-initialize
description: "Generate or upgrade <prefix>-looper-milestone and its sibling brainstorm from the skeleton templates; upgrade retrofits the skeleton without touching case law. Manual."
---

# Neuron Looper Initialize

Purpose: generate a `<prefix>-looper-milestone` (thin instance on `neuron-looper-core`) plus its sibling `<prefix>-brainstorm` / `<prefix>-testcase`, or upgrade / migrate an existing one without touching case law.

| Moment | Do / read |
|---|---|
| No milestone for the prefix | generate — §2 (`references/modes.md`) + `references/generate.md` |
| A milestone exists | upgrade — §2b (`references/modes.md`); stamped v70 or older → `references/migrate-v71.md` |
| Editing any skeleton-family skill | `references/authoring-rules.md` (language + authoring rules) |
| What ports vs. what is a slot · thin layout | §0 · §1 (`references/skeleton-overview.md`) |

Fatal rules: ① An existing milestone is upgraded, never regenerated (regeneration destroys case law). ② Never transplant another domain's case law; flesh grows from the target project's own loops. ③ Generic family skills are English, with no project names, paths, dates, hashes or figures; project facts go to a gitignored `<system>.local.md`. ④ No answer to "compiling green ≠ what green?" → do not generate. ⑤ Probe the toolchain read-only and install nothing without consent.
Rest: see the read table — on entering a row, the next tool call is a `Read` of that file (skip if read this session after the last compaction).

## Read-on-entry table (progressive disclosure)

**Rule of the next read**: on entering a row's moment, the next tool call is a `Read` of that file — unless it was read in this session after the last context compaction.

| Moment | Read |
|---|---|
| No milestone exists for the prefix → generate | `references/generate.md` + `references/skeleton/` (milestone-skill · brainstorm-skill · project · testcase · genome) |
| An instance stamped v70 or older (fat rule files, no `core_min`) → migrate | `references/migrate-v71.md` (optional aid `legacy/migrate-v71.py`) |
| A milestone exists → upgrade | `references/versions.md` (deltas since its stamp), then the skeleton files those deltas touch |
| Upgrading — the sibling `<prefix>-brainstorm` (same pass, step 5) | `neuron-looper-brainstorm/SKILL.md` (generic method); the instance keeps only `references/project-lens.md` |
| Generating or upgrading — the sibling `<prefix>-testcase` (same pass, step 5) | `references/skeleton/testcase.md` + this file's testcase slot list |
| Generating or upgrading — rules and reasons that must not be skipped | `references/anti-patterns.md` |
| Generating or upgrading — toolchain prerequisites (harness hook, Remotion for PM stills) | `references/toolchain-probes.md` (hook detail: `references/harness-hooks.md`) |
| New machine · fresh clone · reinstall · the per-turn hook is not installed | `references/machine-migration.md` (asset classes · installer · verify · record) |
| Changing the per-turn hook plugin (entry pack · prefix resolution · checkpoint · adapter · installer) | `references/harness-hooks.md` §7 + `references/versions.md` + `references/checklist.md` |
| Before declaring a generation / upgrade done | `references/checklist.md` + `scripts/lint-family.sh` |
| Case-law split (step ③, upgrade v17) | `references/case-law-split.md` |

## Sections (one-line form; full text in references/)

- **Language and authoring rules** (`references/authoring-rules.md`): skeleton-family skills are English (Chinese only inside emitted artifact templates); instances follow the project's language; every generic edit is English, project-free, date/hash-free, self-grepped, with project facts in `<system>.local.md`.
- **§0 Core insight** (`references/skeleton-overview.md`): the portable skeleton is copied verbatim; slots are filled per project.
- **§1 Skeleton** (`references/skeleton-overview.md`): thin instances on a shared core — generic rules live once in `neuron-looper-core` / `neuron-looper-brainstorm`; the instance holds project routing and facts.
- **§2 Generate** (`references/modes.md`): evidence first → ≤3 questions → copy skeleton + fill slots + sibling testcase → shared diagram component → seed 2–3 error rules → version banner; probe the toolchain before ③.
- **§2c Shared components** (`references/modes.md`): shared skills (e.g. `neuron-looper-core/references/diagram.md`) are never forked per prefix.
- **§2b Upgrade mode** (`references/modes.md`): detect existing milestones first; retrofit the skeleton per `references/versions.md` deltas, case law untouched.
