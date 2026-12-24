# neuron-looper-initialize — moved from SKILL.md (§0, §1)

Verbatim body; section numbers unchanged so `§N` references resolve here.

## 0. Core insight: what ports, what doesn't

```
PORTABLE (skeleton, copy verbatim)        NOT PORTABLE (slots, fill per project)
──────────────────────────────            ──────────────────────────────
Supreme disciplines (all seven)             What Gate 3's "domain verdict" is
Entry-by-default (spec-driven, no         Gate 2's real-chain smoke tooling
  "what should I do?" questions)          Domain-specific error checklist
Standalone entry (milestone owns Stage 0→lane; construction Stage 3 invokes harness; empty-goal → goal panel; siblings from local skills root)    Long-run vocabulary in discipline 6
Repo sync (pull before baseline,          Which repos a round typically touches
  full push of every touched repo)        Remote/branch conventions
Out-of-domain repos → ticket branch,      Which repos are out-of-domain here,
  never their mainline; owner @-mentioned   and who owns each of them
Entry mode switch (discussion lane →      Which skill is <domain brainstorm skill>
  brainstorm skill + spec, no code;         (<prefix>-brainstorm; generate it via
  construction lane → harness at Stage 3;   skill-creator when absent)
  grounding record = reusable evidence only)
Discussion-lane PM opener (fuzzy idea →    (nothing — fully portable; the PM reads
  neuron-looper-pm, 🎯 card = skip token)     the domain through its own project lens)
Veto records carry coordinates and         What "equivalence" is measured on for a
  expire with the code (iron rule / lead)    pure refactor (<domain equivalence metrics>)
Cost-of-inaction ledger + sixth question   Which complexity metrics count
  + veto-ballot format + forced re-review    (<complexity metrics>)
Construction gears and their Gate-3s       Forced re-review threshold if the project
  (parameter tuning / pure refactor /      wants one other than 2 rounds / 30 days
   paradigm rewrite / wrap-up)
Upstream wiring (harness inside Stage 3;  Whether this project even uses GitLab
  GitLab requests → neuron-looper-gitlab)  The tracker's "awaiting verification"
Ticket close-out shape (comment sections,   label string (exact, per project)
  label handoff, never auto-close)
Change ledger (report code delta            (what "furnace"/"long run" means
  before ignition + beside verdict)         in this project)
Construction report + invocation receipt  (nothing — fully portable)
Slice sizing / stride budget rule           Stride budget numbers (defaults given)
Gate -1 corpus freshness audit            The five-question veto's answers
Gate 0 veto trial (question framework)    Baseline coordinate system
Single-variable declaration               Verdict artifact shape
Identity switch / preregistered criteria  Ignition thresholds (how long a run
SHIP → corpus sync → arch diff → README     needs explicit user sign-off)
"When to stop and ask" list               Which sibling skills receive verdicts
```

**Litmus**: anything that is a discipline / process / anti-self-deception
mechanism is skeleton; anything referencing a concrete command, metric, or past
incident is a slot.

## 1. The skeleton — thin instances on a shared core (v71)

From v71 generic rules live once in `neuron-looper-core` (lanes · stage chain · gates · disciplines · stop list, condensed refs + `*-detail.md`) and `neuron-looper-brainstorm` (decision method). A generated instance holds only project routing and project facts:

```
<prefix>-looper-milestone/
├── SKILL.md              ← references/skeleton/milestone-skill.md (≤60 lines / 1.2k tok: load core · core_min check · project read table)
└── references/
    ├── project.md        ← references/skeleton/project.md (`json looper-project`: core_min · framework_repo? · forge · commands)
    ├── case-law.md       ← project flesh (confidential, append-only)
    ├── repo-map.md       ← runtime coordinates (confidential; only when needed)
    └── <project files>   ← error-checklist · ticket · gitlab · project-notes … (each pointed at by a read-table row)
<prefix>-brainstorm/
├── SKILL.md              ← references/skeleton/brainstorm-skill.md (load the generic method · read the lens)
└── references/project-lens.md  ← six-question domain examples · §4 veto rows · domain cost line
<prefix>-testcase/
├── SKILL.md              ← references/skeleton/testcase.md (coordinates · coverage · runner · receipt)
├── scripts/run-case.py   ← references/skeleton/testcase-runner.py (verbatim)
└── scenarios/            ← project cases by domain
```

**Sibling instances generated in the same pass**: `<prefix>-brainstorm` and `<prefix>-testcase` (template `references/skeleton/testcase.md`); a generation is complete only when all three exist.
**Thin rules**: the instance SKILL's first 15 lines carry purpose · routing table · the core pointer · "core missing or older than `core_min` → stop"; every project file is named by a read-table row; no generic rule is copied into an instance (it would drift). The v27–v70 fat layout is frozen in `references/legacy-v70-layout.md`.

**Slots** (filled at generation; every one is marked `<slot…>` or `<…>` in the templates): what-this-drives paragraph · per-project disciplines 8+ · `<domain brainstorm skill>` · `<domain smoke skill>` · `<domain equivalence metrics>` · `<complexity metrics>` · ignition threshold · stride budget numbers · re-review threshold · baseline coordinate system · verdict artifact shape · Stage 9 slots (production / test pathspec, changelog file, version constant) · tracker label string · error checklist seeds · Stage-6 distribution targets · **testcase slots** (case root · runner · anchor sources · backend method sources · isolation · version coordinates · coverage matrix rows).
