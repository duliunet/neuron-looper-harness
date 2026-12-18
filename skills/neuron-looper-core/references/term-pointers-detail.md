# Term pointers — the project genome (one definition per concept, indexed by ID, cited by name or ID; told to the user by name)

> Core reference, full text. Lean form with the same § numbers: `term-pointers.md` (read that first). **Read the detail § when**: admitting, changing or retiring a row, running the gate by hand, a column / config / tracing rule is in doubt, or editing the term rules. Never resident; read the needed § only.

Purpose: this table is the project's **genome**, and the **entry seed**. Every architecture, requirement, algorithm, theory, logic and constraint concept is one row; every row except a root says which rows it grew from; every spec section, plan row, diagram box, code definition and test traces back to a row. Names are everyday words, so people and models mean the same thing and reasoning stops drifting. Nothing enters the table unless the user said yes (§3). Models put their attention here first, and keep it current by asking the user.

## 1. Where the table lives

- **Authoritative table (the entry seed)**: `<inst>/references/<prefix>.genome.md` in the project's `<prefix>-looper-milestone` instance (template: `neuron-looper-initialize/references/skeleton/genome.md`). If that file is missing, fall back to `<inst>/references/terms.md` until the instance is upgraded (`neuron-looper-initialize` upgrade step 11). It outlives every spec.
- **First read, then re-check**: at milestone, harness, brainstorm, engineering and pm entry, Read the genome before the working spec. Read it again at every stage gate, and again immediately before any write to a spec or to code.
- **Talk often**: if discussion surfaces a new concept, or a used meaning no longer matches its row, pause and ask the user (§3). Only a user answer updates the seed. At most 5 questions per entry; the rest stay `待问`. Every status report carries a short genome line (what changed, what is still 待问 / 待复核), even when nothing changed.
- **Spec table**: every spec opens (right after its state head) with a `Terms & definitions` section (`术语与口径`; either heading is the same) listing the rows it uses, copied verbatim from the table for the columns `ID · Term · Definition · Decision method · Thresholds · Source · Status` (the ID column is the index; the rest of the spec may cite a term by name or by ID). The genealogy columns need not be copied. A spec never holds a row, wording or threshold the table lacks.
- **Columns** (one row per concept): `ID` (T01, T02 … never reused) · `Term` (one plain name) · `Definition` · `Decision method` · `Thresholds` · `Source` (file:line or the coordinate of a recorded user decision) · `Used in` · `Check test` (test name, `planned: <name>`, or `n/a: no code use`) · `Status` (`confirmed` / `待复核` / `retired`; `pending user confirmation` only on old rows, asked first at the next entry) · **`类别`** · **`根/长`** · **`父词`** · **`旧称`**. Header names may be Chinese or English (Category · Root/Grown · Parents · Former names).
- **Below the table**, same file: `Candidates & rejected` (`候选与不收`; either heading is the same; candidate table: `候选名 | 一句话来由 | 出处 | 状态 | 记录`, status `待问` / `不收` / `已收→Txx`) · `已扫描的 spec` (one `- <file> @ <date>` line per spec scanned at entry) · optional `专有名词` (fixed names from code or outside, each with what it means; they are not genome rows). Config lines: `基因闸门: 宽限|硬` · `根词上限: 12` · `名称上限: 8`.

## 2. The genome model

- **Category** (exactly one per row): 需求 (what is wanted) · 架构 (what sits where, how it connects) · 算法 (how to compute or decide) · 理论 (why that is right; needs outside evidence) · 逻辑 (rules, states, invariants) · 约束 (red lines, what must never happen).
- **Root** (`根`): a concept the user stated as part of the project's starting need or boundary, not derivable from other rows. No parent, status `confirmed`, at most `根词上限` (default 12). **Grown** (`长`): derived from one or more rows; `父词` lists at least one live parent ID. Parents exist, are not retired, and never loop.
- **Plain names**: everyday words, at most `名称上限` characters (default 8); no English, digits or underscores, no stacked coinages (`X+Y+Z`), no internal code names. One row = one concept = one name; a cell holding two names or two meanings is split. Old names go to `旧称` (separated by `；`) so history stays searchable; a new name may not equal another row's name or former name. Fixed names from outside go to `专有名词`, not into names. An optional `<inst>/references/jargon-deny.txt` lists words that must not appear in names. The check for "can a colleague outside the project follow this" is the user's, at the question (§3), not a script's.
- **User-facing words — no bare IDs.** A spec is written by agents for agents and may cite IDs anywhere. Anything said to the user (chat, status reports, questions, summaries, review reports) uses the term's plain name plus a short plain explanation. Never write a bare ID to the user, and never a name followed by an ID in parentheses. IDs are the internal index: the ID column of `<prefix>.genome.md`, specs, code comments `see Txx`, and the commit trailer `Terms:` (for tooling).
- **Definition** = one spoken sentence plus one example, with a yes/no decision method.

## 3. Admission: ask the user (问询评审)

1. **The model never adds a term on its own** — not as `pending`, not "obvious", not to fix a failing gate. Only a user answer puts a row, an edit or a retirement into the table. The model may propose; the user decides.
2. **One question per candidate** (a chain: parent first, each question names the parent already confirmed; show the whole chain as a small text tree first, and offer "整条按建议" as one option). Each question carries the model's recommendation for all four fields: **name** (plain words) · **one-line definition** (+ example) · **parent(s)** (from the table, or "root" and why, with the root count left) · **category**. Options: 收 / accept (as recommended) / 改 / edit (user edits a field; `change` also accepted) / 不收 / reject / 以后再问 / later. A whole parent chain may be taken with 整条按建议 / accept-chain. Aliases: `neuron-looper-core/references/language.md`.
3. Row `Source` = the coordinate of that user answer (date + message id or equivalent). Name, definition, parent and category all come from the answer; none is inferred.
4. 不收 and 以后再问 are written to `候选与不收` with the coordinate; a 不收 candidate is never asked again unless the user raises it.
5. In the same pass as the write: spec tables that cite the row, the project's locked-rules file (when named), the README section that states it. **No independent review at this stage.**
6. Changing or retiring a row, and re-parenting, is also a user answer; for any change to a root or a parent, show the impact list (§5) first.

## 4. Entry scan (past specs → candidates)

At a milestone's first invocation per session (`neuron-looper-core/references/spec-control.md` Stage 0d): read the milestone's past specs not listed in `已扫描的 spec` (or newer than the scan date), pull out concepts the specs use as settled (a noun, metric, state, threshold or rule that is defined or recurs) and the table lacks, put them in `候选与不收` as `待问`, then ask the user one at a time (§3 form, recommended parent included). Skip candidates already asked (收 / 不收). Old tables without the genealogy columns: offer the upgrade (`neuron-looper-initialize` upgrade step 10) as one question instead of scanning. Headless ticks never ask and never scan.

## 5. Change discipline and propagation

- A semantic change to a row (edited `Term` / `Definition` / `Decision method` / `Thresholds` / `类别` / `父词` / `Status`, retirement) lands in one pass: table · every active / in-flight spec in the spec directory that still states the old wording (including the current spec outside its change record: rewrite it). Closed or archived specs are not rewritten or bannered at change time; they keep their historical wording and are checked when cited or reopened (harness `ground-and-rule.md` § Gate 1, old-spec drift) · locked-rules file (when named) · README section. Done by whoever lands the change; the other side only verifies. Check: `grep -lF '<old wording>'` over the active / in-flight specs lists only the current spec (closed or archived specs may still hold the old wording), and `grep -nF '<old wording>' <current-spec>` hits only its change record (non-literal edits: use `--impact`); the change card reports `un-superseded hits: n → 0`. Edits to `Used in` / `Check test` alone are bookkeeping.
- **Impact list**: `python3 neuron-looper-core/scripts/term-gate.py <prefix.genome.md> --impact Txx [--spec-dir D] [--code-root D]` lists the term's descendants and every spec section, plan row, code pointer and test citing them. The change card lists each item as 已改 or 仍成立 (+ reason).
- After a change to a row, every descendant's status becomes `待复核` until the user (or the card) settles it: back to `confirmed` or edited. Retired IDs stay as tombstones; a vetoed or shelved row becomes `retired`.
- **Independent (other-vendor) review does not belong to terms.** It happens only after code is written (`neuron-looper-engineering/references/review-brief.md`), and after its report the model asks the user before acting.

## 6. Tracing (nothing floats)

| Artifact | Traces to a term by |
|---|---|
| spec section | a line `依据：` plus the term names or IDs (exempt: state head, ⏳, terms, goals, decisions list, plan, records) |
| plan row (`▶ 开发计划`) | a column `依据术语` with at least one term name or ID |
| architecture / flow diagram | every box and arrow labelled with a term name; the README beside it holds a box → term table |
| code | `see Txx` at the definition site (constant, threshold, decision function) and at any inline site that re-implements it; commit message ends `Terms: T03,T05` |
| test | the ID in the test name or comment; each row's `Check test` passes and asserts threshold, units and decision method on boundary cases; `planned:` is allowed only before the test exists and fails item 7 at review / Gate 1; `n/a: no code use` only when no code implements the row |

An artifact that traces to nothing is an **orphan**: either the user admits a new term (§3) or the artifact goes.

## 7. Term-pointer gate (strict)

Any one item → **FAIL**, no advance. Items 9–15 are warnings while the table says `基因闸门: 宽限` (set when an instance is upgraded; the user switches it to `硬` after confirming the roots).

| # | Fails when | Checked at |
|---|---|---|
| 1 | the spec body redefines or paraphrases a concept instead of citing its name | brainstorm panel · brainstorm 开干 · Gate 0' · engineering Stage 1 |
| 2 | one concept has two names or two definitions (inside the spec, or spec vs table) | same |
| 3 | a `confirmed` row lacks a traceable source | same |
| 4 | a spec row differs from, or is missing in, the current table (compare `ID · Term · Definition · Decision method · Thresholds · Source · Status`), or a spec cites a `retired` term (by name or ID), or new code cites a `retired` ID | same, and re-checked at engineering review · Gate 1 |
| 5 | a `pending user confirmation` or `待复核` row in scope is open when entering construction | brainstorm 开干 · Gate 0' · engineering Stage 1 |
| 6 | code implementing a concept lacks `see Txx` (definition site or inline site) | engineering review · Gate 1 |
| 7 | a row in scope lacks a passing check test that asserts it, or carries `planned:` / a false `n/a: no code use` | engineering review · Gate 1 |
| 8 | a new or changed row lacks its §3 step-5 sync, or lacks the user answer that admitted it (no answer, no row) | Gate 0' · engineering Stage 1 |
| 9 | genealogy broken: a grown row without a live parent, a root with a parent, a loop, a category outside the six | brainstorm panel · brainstorm 开干 · Gate 0' · Stage 1 |
| 10 | a root is not `confirmed`, or roots exceed the cap | brainstorm 开干 · Gate 0' · Stage 1 |
| 11 | orphans: a spec section without its `依据` line, a plan table without the `依据术语` column or with an empty cell | brainstorm 开干 · Gate 0' · Stage 1, and when the plan is written |
| 12 | a name is too long, has English / digits / underscore (unless in `专有名词`), holds several names, hits `jargon-deny.txt`, repeats another name or former name | brainstorm panel · brainstorm 开干 · Gate 0' · Stage 1 |
| 13 | a row's definition, method or threshold changed against the last commit and a descendant is not `待复核` | brainstorm 开干 · Gate 0' · Stage 1 |
| 14 | a `see Txx` in code, or an ID in a spec, points to a missing (code) or retired row | engineering review · Gate 1 |
| 15 | a 理论 row without outside evidence in `Source` (paper, protocol document, measurement, source code) | same as 9 |
| 16 | *(retired)* specs may cite IDs; the no-bare-ID rule covers user-facing words only (§2) | — |

How to check: `python3 neuron-looper-core/scripts/term-gate.py <prefix.genome.md> [--spec F | --spec-dir D] [--code-root D]` covers items 3 and 9–15 (11 for spec sections and the plan table, resolving names or IDs; diagram boxes by hand) and warns about unscanned specs and open `待问` candidates. Scripts are optional helpers, not requirements: when the environment cannot run one (no `python3` / `py`, `node` or `git`), skip it and do the same check by hand from the written steps; record that it was done by hand. Exit 2 (usage) → fix the call once; still failing, a traceback or no interpreter → the script has not run: that is neither a PASS nor a FAIL — do the step by hand and say so. For this table that means walking items 3 and 9–15 above and recording `term-gate: PASS (by hand, …)` or the failing item. Items 1, 2, 4–8 by hand with `grep`: list the spec's IDs; diff each spec row against the table; `grep -n` each name outside the table for restated definitions; for each touched row `grep -n 'see Txx'` at its definition site and inline sites; confirm each check test exists, ran and passed; for item 8 read the user answer's coordinate. The script reads files only.

Record in the gate block: `term-gate: PASS (<n> rows, <m> cited, <w> warns)` or `term-gate: FAIL #<item> <row or path:line>`. A spec with no defined concepts records `term-gate: PASS (0 rows)`; a spec that should have rows but has no table fails item 1. A recorded PASS is re-verified, not trusted, at each later gate.

Out of scope: model-side pointer or prompt mechanisms; this gate checks documents and code only.
