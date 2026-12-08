# §3 Post-generation checklist (current: v71)

> The generator's own gate for thin instances. The v27–v70 per-item list is frozen in `archive/checklist-legacy.md`.

- [ ] `neuron-looper-core` and `neuron-looper-brainstorm` exist in the skills root (absent → install them first; never inline their rules)
- [ ] `<prefix>-looper-milestone/SKILL.md` ≤ 60 lines / 1.2k tok; first 15 lines: purpose · routing table · core pointer · "core missing or older than `core_min` → stop" · "rest: see the read table"
- [ ] `references/project.md` has the `json looper-project` block with `auto_push` (default false for a new person), `agent_runtime` (self-reported), `core_min: 71`, and `framework_repo` when the project builds on a shared framework repo
- [ ] `SKILL.md` carries the `## 0 Reply tier` block (Q ≤ 3 · R ≤ 6 tool calls, R reads only `progress_file`) above the step table, and `references/project.md` names `progress_file` (or the open question about it is recorded)
- [ ] `SKILL.md` carries the `## 0b Family entry` block; zero live references to retired family names (`neuron-looper-(crosscheck|debate|diagram|readme|testcase|lintcollect)`) outside case law / history files
- [ ] `SKILL.md` § `0b Family entry` carries the genome-alignment preflight and the two-row state head (`状态` lifecycle + `阶段` = brainstorm / spec / engineering / testify / gates / ship / close)
- [ ] The working spec named by `.active-spec` carries `状态` + `阶段` + `Genome alignment` in its state head; the alignment checker (`term-gate.py --workspace … --prefix … --summary`) runs for that spec and its **verdict matches the row** (`OK` / `DRIFT` / `N/A` / `MISSING-TERMS` / `UNPARSABLE` / `MISSING`) — a row that merely exists with a different verdict is a FAIL. This is the agent-independent gate: run it on Codex / Gemini too — no plugin is required
- [ ] Worktree ledger `.vscode/docs/worktrees.md` exists when any worktree is used; `scripts/workspace-hygiene.py` runs read-only (report only, never auto-delete; `neuron-looper-harness/references/worktree-lifecycle.md`)
- [ ] `references/<prefix>.genome.md` exists (from `references/skeleton/genome.md`, genome form: `Category · Root/Grown · Parents · Former names` columns (`类别 · 根/长 · 父词 · 旧称` also accepted), the config lines, `Candidates & rejected` · `Scanned specs` · `Proper nouns` (Chinese aliases also accepted; `neuron-looper-core/references/language.md`)) and is the first file in the instance `SKILL.md` read table (the entry seed, before the working spec), with no placeholder row left; every row was admitted by a user answer (its `Source` names it); no rule text asks for a cross-vendor review of terms; `python3 neuron-looper-core/scripts/term-gate.py` runs on it without FAIL. A leftover `terms.md` beside it is a FAIL (upgrade step 11 should have renamed it).
- [ ] Every file under `references/` and `scripts/` is named by a read-table row; every row names an existing file
- [ ] No generic rule text copied into the instance; no other project's vocabulary; no absolute paths or personal hosts in shareable files (`*.local.md` for those)
- [ ] `<prefix>-brainstorm` points at `neuron-looper-brainstorm` and holds only `references/project-lens.md` (+ case files); `<prefix>-testcase` audited against `references/skeleton/testcase.md`
- [ ] this prefix's entry paths measured (`neuron-looper-harness/references/read-budget-detail.md` §6): bare ≤ 3.5k · disc ≤ 8k · build ≤ 12k (warn-only); walk § Family hygiene below (FAIL = 0)
- [ ] Toolchain re-probed (`references/toolchain-probes.md`); hook mode recorded in `references/repo-map.md`
- [ ] Migration only: move list + verification report kept next to the spec, "missing" = 0

## Family hygiene (by hand, read-only)

Walk every row before declaring a generation or upgrade done. List each finding as `FAIL` or `WARN` with file:line; `FAIL = 0` is the gate. Scripts are optional helpers, not requirements: when the environment cannot run one (no `python3` / `py`, `node` or `git`), skip it and do the same check by hand from the written steps; record that it was done by hand.

- [ ] **Budgets** (WARN): every `SKILL.md` within the line / token budget of `neuron-looper-harness/references/read-budget-detail.md` §6 (approx tokens = bytes / 4).
- [ ] **Retired names** (FAIL): a search for `neuron-looper-(diagram|crosscheck|debate|readme|lintcollect|testcase)` and for `diff-svg` finds nothing outside CHANGELOG, history notes, case law, `versions.md`, `checklist-legacy.md` and this file.
- [ ] **Residue** (WARN): no `*.bak*` file and no directory of a retired family skill under the skills root.
- [ ] **Term tables** (FAIL): `python3 neuron-looper-core/scripts/term-gate.py` on every `<prefix>.genome.md` (or `terms.md`) ends `PASS`; `SKIP` = not upgraded to the genome form, record it.
- [ ] **Term-stage review** (FAIL): no live family file asks for a cross-vendor review of terms (independent review is code-stage only).
- [ ] **Bare IDs** (WARN): the human-facing templates (harness `status-report.md`, `discussion-protocol.md`; brainstorm `veto-cost-output.md`; engineering `review-brief.md`, `review-report.md`; testify `developer-side.md`; pm `SKILL.md`) show no bare term ID outside rule or tooling lines.
- [ ] **Option cards** (FAIL): harness `discussion-protocol.md` carries `（推荐）` and `本次不做推荐，因为`; brainstorm `SKILL.md`, `grill-protocol.md` and `veto-cost-output.md` carry `本次不做推荐，因为`.
