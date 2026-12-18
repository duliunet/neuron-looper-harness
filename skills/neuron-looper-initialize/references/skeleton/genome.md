# <Project> genome — the project's entry seed (authoritative)

> Instance reference. **This is the entry seed.** Milestone, harness, brainstorm, engineering and pm share this first project file. Read the genome once at session entry, before the working spec. Refresh per `neuron-looper-harness/references/read-budget.md` §3. Keep it current by asking the user (at most 5 questions per entry); only a user answer adds or changes a row. Rules: `neuron-looper-core/references/term-pointers.md`.
> File name: `<prefix>.genome.md` (this skeleton is copied there). Fallback for instances not yet renamed: `terms.md`.
> Every spec's `Terms & definitions` section (`术语与口径`) copies rows from this table (the ID column is the index). The rest of the spec may cite a term by name or ID; words to the user use the plain name plus a short explanation, never a bare ID. The model never adds a term on its own. No independent review at term stage.
> Headings and config keys below are the canonical English names. Chinese aliases (`词表`, `候选与不收`, `已扫描的 spec`, `专有名词`, `基因闸门`, `根词上限`, `名称上限`) are the same headings; `term-gate.py` accepts both. See `neuron-looper-core/references/language.md`. New files follow the user's current language; do not rewrite an existing table just to switch names.

Genome gate: grace
Root cap: 12
Name cap: 8

## Term table

| ID | Term | Definition | Decision method | Thresholds | Source | Used in | Check test | Status | Category | Root/Grown | Parents | Former names |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| T01 (placeholder: replace) | <one plain name, ≤8 chars> | <one spoken sentence + one example> | <how to tell yes / no> | <values + units, or none> | <file:line or user-answer coordinate> | <spec sections · code symbols> | <test name, or n/a: no code use> | confirmed / reconfirm / retired | need · architecture · algorithm · theory · logic · constraint (one) | root / grown | <parent IDs, empty for a root> | <former names, ";" separated> |

Rules: IDs are never reused; retired rows stay as tombstones; a row exists only after a user answer, its `Source` names that answer; a root has no parent and a grown row names at least one live parent; after a row changes, its descendants are `reconfirm` (`待复核`) until settled.

## Candidates & rejected

| Candidate | One-line origin | Source | Status | Record |
|---|---|---|---|---|

## Scanned specs

## Proper nouns

| Name | What it refers to |
|---|---|
