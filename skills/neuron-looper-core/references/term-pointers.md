# Term pointers — the project genome (one definition per concept, indexed by ID, cited by name or ID; told to the user by name)

> Core reference, lean form. **Read when**: a milestone, harness, brainstorm, engineering or pm entry (this file's seed is the first project file, before the working spec), writing or aligning a spec, a term is new or changes, a gate runs, a diff implements or tests a defined concept, or a review checks such a diff. Never resident; read the needed § only. Full text, same § numbers: `term-pointers-detail.md` — read its § when admitting, changing or retiring a row, running the gate by hand, in doubt about a column, config line or tracing form, or when editing these rules.

Purpose: the table is the project's **genome** and **entry seed**. Every requirement, architecture, algorithm, theory, logic and constraint concept is one row; every non-root row names the rows it grew from; every spec section, plan row, diagram box, code definition and test traces back to a row. Nothing enters the table unless the user said yes (§3).

## 1. Where the table lives

- **Authoritative table**: `<inst>/references/<prefix>.genome.md` (template `neuron-looper-initialize/references/skeleton/genome.md`; fallback `<inst>/references/terms.md` until `neuron-looper-initialize` upgrade step 11). It outlives every spec.
- **Entry seed** (milestone, harness, brainstorm, engineering and pm share it): Read the genome once at session entry, before the working spec. Refresh per `neuron-looper-harness/references/read-budget.md` §3. Use the current seed for all gate and pre-write checks.
- **Talk often**: a new concept or a drifted meaning → ask the user (§3); at most 5 questions per entry, the rest stay `待问`; every status report carries a short genome line.
- **Alignment is mechanical**: at entry and before any spec or code write run `python3 <skills>/neuron-looper-core/scripts/term-gate.py --workspace <workspace> --prefix <prefix> --summary`. Copy its one-line `Genome alignment:` verdict into the state head; any missing or non-OK alignment verdict stops the write until the spec's Terms rows match the genome (or the user answers, §3).
- **Spec table**: every spec opens (after its state head) with `Terms & definitions` copying the rows it uses verbatim (`ID · Term · Definition · Decision method · Thresholds · Source · Status`). A spec never holds a row, wording or threshold the table lacks.
- Columns, the candidate table and config lines (`基因闸门` · `根词上限` · `名称上限`): `term-pointers-detail.md` §1.

## 2. The genome model

Six categories (需求 · 架构 · 算法 · 理论 · 逻辑 · 约束); roots (`根`, user-stated, ≤ `根词上限`) and grown rows (`长`, ≥ 1 live parent, no loops); plain names ≤ `名称上限` characters, one concept per name, old names in `旧称`; definition = one spoken sentence + example + yes/no decision method. **No bare IDs to the user**: chat, reports and questions use the plain name and a short explanation; IDs stay in specs, code (`see Txx`) and the `Terms:` commit trailer. `term-pointers-detail.md` §2.

## 3. Admission: ask the user

The model never adds, edits or retires a row on its own. One question per candidate (a parent chain parent-first, shown as a small tree), each carrying the recommended name · one-line definition · parent(s) or root · category; options accept / edit / reject / later / accept-chain (aliases: `neuron-looper-core/references/language.md`). Row `Source` = the coordinate of that answer. Reject and later go to `Candidates & rejected (候选与不收)`. Sync citing specs, the locked-rules file and README in the same pass; no independent review at this stage. `term-pointers-detail.md` §3.

## 4. Entry scan

First milestone invocation per session (`spec-control.md` Stage 0d): concepts that past unscanned specs treat as settled and the table lacks become `待问` candidates, asked one at a time; headless ticks never ask or scan. `term-pointers-detail.md` §4.

## 5. Change discipline

A semantic row change lands in one pass (table · every active / in-flight spec still stating the old wording, rewritten or bannered · locked-rules file · README; closed or archived specs are not rewritten — they are checked on reopen by the Gate 1 old-spec drift repair) by whoever lands it; show the impact list first (`python3 neuron-looper-core/scripts/term-gate.py <prefix.genome.md> --impact Txx`); descendants become `待复核`; retired IDs stay as tombstones. Independent review belongs to code, not terms. `term-pointers-detail.md` §5.

## 6. Tracing

Spec section → `依据：` line · plan row → `依据术语` column · diagram box → term name · code → `see Txx` + `Terms:` trailer · test → ID in name and a passing `Check test`. An artifact that traces to nothing is an orphan: admit a term (§3) or drop it. `term-pointers-detail.md` §6.

## 7. Term-pointer gate (strict)

Any item → **FAIL**, no advance; items 9–15 only warn while `基因闸门: 宽限`. Full wording: `term-pointers-detail.md` §7.

| # | Fails when (short) | Checked at |
|---|---|---|
| 1 · 2 · 3 | spec redefines a concept · one concept, two names / definitions · `confirmed` row without source | brainstorm panel · brainstorm 开干 · Gate 0' · engineering Stage 1 |
| 4 | spec row ≠ table, or a retired term cited | same + `--spec` script check · engineering review · Gate 1 |
| 5 | a `pending user confirmation` or `待复核` row in scope at construction | brainstorm 开干 · Gate 0' · engineering Stage 1 |
| 6 · 7 | code lacks `see Txx` · row lacks a passing check test | engineering review · Gate 1 |
| 8 | new / changed row lacks its §3 sync or the admitting answer | Gate 0' · engineering Stage 1 |
| 9 · 12 · 15 | genealogy broken · bad name · 理论 row without outside evidence | brainstorm panel · brainstorm 开干 · Gate 0' · Stage 1 |
| 10 · 11 · 13 | root unconfirmed / over cap · orphans · changed row with a descendant not `待复核` | brainstorm 开干 · Gate 0' · Stage 1 (11 also when the plan is written) |
| 14 | `see Txx` or a spec ID points to a missing or retired row | engineering review · Gate 1 |

How to check: `python3 neuron-looper-core/scripts/term-gate.py <prefix.genome.md> [--spec F | --spec-dir D] [--code-root D]` covers items 3 and 9–15; `--spec` also covers item 4 (embedded Terms rows vs genome on name / definition / method / threshold, plus cited-but-not-embedded IDs; Source and Status are informational and not compared); items 1, 2, 5–8 by hand with `grep` (`term-pointers-detail.md` §7). Scripts are optional helpers, not requirements: when the environment cannot run one (no `python3` / `py`, `node` or `git`), walk items 3 and 9–15 in `term-pointers-detail.md` §7 by hand and record `PASS (by hand, …)`. Exit 2 (usage) → fix the call once; still failing, a traceback or no interpreter → it has not run: neither a PASS nor a FAIL — do the step by hand and say so.

Record in the gate block: `term-gate: PASS (<n> rows, <m> cited, <w> warns)` or `term-gate: FAIL #<item> <row or path:line>` (`PASS (0 rows)` when no concepts; by hand → `PASS (by hand, …)`). A recorded PASS is re-verified at each later gate.
