# neuron-looper-crew — moved from SKILL.md (§0, §1, §2)

Verbatim body; section numbers unchanged so `§N` references resolve here.

## 0. Entry routing

| Argument shape | Mode |
|---|---|
| Issue ids (`#12 #15 …`), or several one-line tasks | **Batch dispatch** — one milestone subagent per unit (§2) |
| One slice's task, no issue ids | **Single-slice crew** — roles per the project's role blueprint (`neuron-looper-core/references/crew.md`; project deltas in `<prefix>-looper-milestone/references/project-notes.md` § from crew.md), routing per §2 |
| Neither, and the work is not yet defined | Back to the discussion lane: goals and slicing first, crew later |

Limits: default 3 concurrent units and at most 5 live agents; `--max=N` overrides. Units beyond
the cap are queued and named in the report — never silently dropped.

Before dispatching, check the working spec: a unit already marked building is skipped and
reported. A unit that changes the shared framework substrate, or whose requirement has two
readings, is **not** dispatched — it goes to the user as one pending-decision row.

## 1. Unit = issue

One issue per subagent. Never bundle several issues into one prompt: gates are per slice, and a
bundled run reports one verdict for several claims. A unit's delivery is its own branch (never
the integration branch); the main thread reviews before anything merges.

## 2. Role routing (automatic; do not re-ask the user)

| Unit kind | Cast | Loads |
|---|---|---|
| Management · grounding · viability · acceptance | **main thread** (never offloaded) | harness + the project's brainstorm/veto court |
| Product / design — fuzzy requirement, needs 2–3 directions, new surface | 1 product agent | `neuron-looper-pm` |
| Requirement conflict — two readings, or two conclusions that cannot both hold | 2 debate agents, read-only, main thread referees | `neuron-looper-crew/references/debate.md` |
| Implementation — already buildable | 1 developer agent | `<prefix>-looper-milestone` → harness → engineering |
| Implementation · high risk — protocol frame / concurrency / storage format / crypto / money path, or `--verify` named | 1 developer + 1 verifier, launched together | developer as above; verifier loads `neuron-looper-crew/references/crosscheck.md` |
| Test — every slice's Gate 2 | 1 tester agent | the main thread writes the tier card first (`neuron-looper-testify`); the agent runs the project smoke base |
| Ops · diagnosis — a live instance misbehaves | 1 ops agent, **read-only** | the project's debug skill / `neuron-looper-debug` |
| Ops · deployment — the user named a release | **main thread** | the project's deploy skill |

Corrections that override the obvious reading:

1. Requirement **viability** is the main thread's veto court, not a debate. Debate is only for
   two readings / two conclusions that cannot both hold.
2. The **tier card is written by the main thread**; the tester executes it and returns the
   routed-findings table. Never let a tester self-tier — that is how every agent runs the full set.
3. **Deployment is never dispatched**: irreversible, production-side, credential-adjacent.
4. Product agents produce proposals only — a requirement card plus 2–3 directions. They do not
   start building; the user picks first.
