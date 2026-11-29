# §2 Generation procedure (five steps)

> neuron-looper-initialize reference. **Read when**: generating a new milestone (no `<prefix>-looper-milestone` exists yet)

## 2. Generation procedure (five steps)

### ① Evidence first, questions second

```bash
ls <workspace>/.vscode/docs/<prefix>   # the spec subdir for this prefix (create it if absent); notes live in <repo>/docs/architecture
cat <repo>/Makefile package.json go.mod 2>/dev/null   # build/test commands
ls "$SKILLS" | grep <prefix>                         # sibling skills available for routing; SKILLS = the client's skills root (see §2b)
```

**If `<prefix>-looper-milestone` already exists, this is NOT a generation task —
enter Upgrade mode (§2b).** Regenerating over an existing milestone would
destroy its accumulated case law, the one thing that cannot be rebuilt.

### ② Ask the user (max 3 questions — this decides generation quality)

1. **"In this project, compiling green ≠ what green?"** — Gate 3 is the entire
   reason a milestone loop exists. Quant = strategy-green (backtest A/B);
   ML = eval-green (held-out benchmark); services = load-green (stress test);
   protocol = interop-green (conformance suite); frontend = UX-green (E2E +
   visual regression). **No answer → do not generate; plain
   neuron-looper-engineering already covers that project.**
2. **"What shape is the verdict artifact?"** — which numbers the verdict table
   reads, and which dimension the attribution split uses.
3. **"Where does the spec live, which sibling skills exist, and which one is the
   domain brainstorm skill?"** — fixes the Stage-0 load path, the Stage-6
   write-back list, and the `<domain brainstorm skill>` slot. **No
   `<prefix>-brainstorm` yet → ★EXPLICIT INVOKE★ `skill-creator` to generate it
   as a sibling of the milestone before generating the milestone** (seed: the
   `superpowers:brainstorming` dialogue discipline with §1 pointing at
   `neuron-looper-harness/references/discussion-protocol.md` + the five veto
   questions + the goals-and-progress section copied from `<prefix>-brainstorm` §2b
   (three tiers, 10-item checklist, ≥90% build gate; v32 — plus the v33 build-gate delivery: architecture diagram + development plan, and the v34 wording subsection) + an empty idea→veto
   table; zero case law). **Carry the milestone's PM opener into the brainstorm in
   its broadened form**: fuzzy idea or user-visible design question → PM with 2–3
   stills; a trivial one-line / copy-only question → plain text with
   `PM skipped: trivial`.

### ②b Toolchain probes (before instantiation)

Probe two companion capabilities, read-only:

**Harness hook.** Detect the current agent and probe whether it can inject the entry anchor on
every request. Record one of three modes in the generated instance's `references/repo-map.md`:
A inject (green probe + a machine-readable anchor + explicit consent to edit global config),
B session-start read (default), C manual. If the project is single-repo and `repo-map.md`
would otherwise be absent, create it with just this line. Do not install a hook during
generation; do not choose A when the instance has no anchor yet.

**Remotion skills.** The PM renders direction stills with Remotion before Gate 0. Check that
`remotion-best-practices` is in the available-skills list the agent actually receives, that
`node` and `npx` are on `PATH`, and that the project's prototype workspace exists when the
project defines one. Missing → ask install-now / ASCII-for-now / skip; never install silently
and never write Remotion code from memory. The runtime check stays in
`neuron-looper-pm/references/prototype.md`; initialize only surfaces it early.

Record both in the same repo-map block. Procedure: `references/toolchain-probes.md`.

### ③ Instantiate: copy skeleton, fill slots

Copy the thin templates (§1 layout, v71): `skeleton/milestone-skill.md` → `<prefix>-looper-milestone/SKILL.md`, `skeleton/brainstorm-skill.md` → `<prefix>-brainstorm/SKILL.md` (+ an empty `references/project-lens.md` with the six-question domain column, an empty §4 veto table and the domain cost line), `skeleton/project.md` → `references/project.md`; translate into the target language and fill the slots. Generic rules are never copied — they live in `neuron-looper-core` / `neuron-looper-brainstorm`. (Pre-v71 instruction, frozen: Copy the skeleton files (§1 layout): `router.md` → `SKILL.md`, every other template → `references/`, translated into the target skill's language and renamed into the project's vocabulary, then fill the slots from ②: Gate-2 tooling, Gate-3 verdict command + preregistration template, baseline coordinates, verdict artifact, ignition thresholds, Stage-6 distribution targets. Rules stay where the template puts them — never pull a reference's procedure back into `SKILL.md`, and never drop a rule's one-line form from it. Start `CHANGELOG.md` with the current version row.)

**Fill `progress_file`** in `references/project.md` from ① evidence (the working spec carrying the state head); no such file yet → leave it out and record the open question. The `## 0 Reply tier` block is copied with the skeleton and has no other slot.

**Then generate the sibling `<prefix>-testcase`** from `references/skeleton/testcase.md`, as a
separate skill next to the milestone (not a file inside it). Every coordinate must come from
evidence collected in ①: case root, runner, anchor sources, backend method sources, isolation,
version coordinates, coverage matrix. A runner that does not exist yet is written as
`not built yet` plus what is used today — inventing a path or a command makes the whole case
library untrustworthy on its first run. The method (assertion layers, anchor contract, schema,
lifecycle) is not copied here; the instance points at `neuron-looper-testify/references/testcase.md`.

**Disciplines 5 and 6 ship verbatim** (translated into the target skill's
language). Their only slot is vocabulary: name the project's own long-run
concept in discipline 6 (backtest furnace / stress run / conformance sweep /
E2E batch), so "report the ledger before ignition" is unambiguous in that
domain. The v18 invocation receipt and construction report ship verbatim too; the
receipt's only slot is the sibling list (harness / engineering / the project's smoke
base). Also make the generated skill's opening section state discipline 5's
consequence operationally: bare invocation executes the default playbook
end-to-end, with no dependency on `neuron-looper-harness` having run.

**The entry mode switch ships verbatim** — the signal table, the discussion
lane's no-code rule, the construction lane's harness-at-Stage-3 rule, and the
grounding-record format. Its only slots are the `<domain brainstorm skill>` name
and the spec's two status words if the project spells them differently.

**The anti-paralysis trio ships verbatim** — veto-record coordinates + the
Gate -1 iron-rule/lead check, the 💸 ledger with its sixth question / ballot
format / forced re-review, and the three gears with their Gate-3 verdicts. Its
slots: `<domain equivalence metrics>` (what a pure refactor's replay must match
bit-for-bit — leave a labelled empty slot if the project has not yet had a pure
refactor round; the first one fills it), `<complexity metrics>` (default LOC /
function count / dependency count), and the re-review threshold only if the
project wants something other than 2 rounds / 30 days.

**Stage 0b ships verbatim** — its four passes are domain-agnostic (symbol
liveness / technical assertions / current-value statements / cross-reference
integrity), as is the `file + symbol name` reference rule. Fill only the
project-specific slot: which grep idiom separates code lines from comment lines
in this language. Keep the *why-it-is-mandatory* paragraphs — a pass with no
stated failure mode reads as bureaucratic overhead and gets skipped. State the
mechanism (qualifier loss / silently-completed to-do / line drift) in
domain-neutral terms; **never cite another product line's incident, symbols, or
numbers** — the target project cannot verify them and they seed hallucination
about a codebase it cannot see.

**Always create `references/project.md`** from `references/skeleton/project.md` with `"auto_push": false`. It is per-person config (engineering SHIP reads it); never copy another person's value — each owner opts in by editing their own instance.

**Create `references/repo-map.md` when the project spans more than one repo, needs
absolute paths, or has cross-product consumers (v17).** Put the path variables at its
top and write every command example in `SKILL.md` against them. A single-repo project
invoked from its own working directory does not need the file.

**Create `references/case-law.md` alongside `SKILL.md` (v17; rationale in `references/case-law-split.md`).** Case law is
generated as a separate file from day one, never as a section that gets carved
out later. Seed it with the section headers the project will fill (confirmed
mechanisms / veto evidence with coordinates / domain trap log) plus the same
"pending" line, and give `SKILL.md` its pointer line at the case-law slot:
`§N 判例 → references/case-law.md`. Also write the one-line boundary note into
the generated skill: sharing it means shipping `SKILL.md` alone.

**Create `references/<prefix>.genome.md` from `references/skeleton/genome.md`** (the project's entry seed; rules in
`neuron-looper-core/references/term-pointers.md`): drop the placeholder `T01` row and **seed no row yourself** — the
table starts empty with `Genome gate: grace` (`基因闸门: 宽限` is the same key); root candidates (the project's starting needs and boundaries, at most 12) are put
to the user one at a time in the term-pointers §3 form (name · definition · parent · category) and become rows only
after the answer. Mark it in the generated `SKILL.md` read table as the first file read at entry, before the working spec.
Never create a `terms.md` for a new instance.

**Do NOT import case law from any other domain's milestone skill.** Incidents,
named parameters, and metric anecdotes from another product line are noise at
best and hallucination seeds at worst. Leave the empty case-law file with its
headers + one line: "domain case law pending — written back by this project's
own loops."

### ④ Seed the domain error checklist (2–3 entries, no more)

Give starter analogues, let write-back grow the rest:
- ML: train/eval leakage ↔ look-ahead bias in time-series domains
- Services: cache/connection-pool state polluting consecutive load runs ↔ the
  determinism red line
- Universal: "benchmark metric up ≠ production outcome up" — per-unit gains say
  nothing about the aggregate once sizing/allocation reacts to them

### ⑤ Land it + calibration notice

Write the file and open it with a banner:
> Generated <date> by neuron-looper-initialize. **Case-law sections are empty —
> the first loops are deliberately thin. The skeleton runs first; the flesh is
> written back one verdict at a time, or this stays a hollow shell.**

The banner also carries a one-line skeleton-version stamp (in the target skill's own
language): `骨架版本: v<N> (<date>)` / `Skeleton version: v<N> (<date>)` — one line only; the
per-version history goes to `CHANGELOG.md`, never into the banner. It is
what lets a later invocation of this generator detect an outdated milestone and
upgrade it (§2b). Current version: see the table in §2b.
