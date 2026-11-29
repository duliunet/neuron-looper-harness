# §3 Post-generation checklist (current: v71)

> The generator's own gate for thin instances. The v27–v70 per-item list is frozen in `references/checklist-legacy.md`.

- [ ] `neuron-looper-core` and `neuron-looper-brainstorm` exist in the skills root (absent → install them first; never inline their rules)
- [ ] `<prefix>-looper-milestone/SKILL.md` ≤ 60 lines / 1.2k tok; first 15 lines: purpose · routing table · core pointer · "core missing or older than `core_min` → stop" · "rest: see the read table"
- [ ] `references/project.md` has the `json looper-project` block with `auto_push` (default false for a new person), `agent_runtime` (self-reported), `core_min: 71`, and `framework_repo` when the project builds on a shared framework repo
- [ ] `SKILL.md` carries the `## 0 Reply tier` block (Q ≤ 3 · R ≤ 6 tool calls, R reads only `progress_file`) above the step table, and `references/project.md` names `progress_file` (or the open question about it is recorded)
- [ ] `SKILL.md` carries the `## 0b Family entry` block; zero live references to retired family names (`neuron-looper-(crosscheck|debate|diagram|readme|testcase|lintcollect)`) outside case law / history files
- [ ] `references/<prefix>.genome.md` exists (from `references/skeleton/genome.md`, genome form: `Category · Root/Grown · Parents · Former names` columns (`类别 · 根/长 · 父词 · 旧称` also accepted), the config lines, `Candidates & rejected` · `Scanned specs` · `Proper nouns` (Chinese aliases also accepted; `neuron-looper-core/references/language.md`)) and is the first file in the instance `SKILL.md` read table (the entry seed, before the working spec), with no placeholder row left; every row was admitted by a user answer (its `Source` names it); no rule text asks for a cross-vendor review of terms; `neuron-looper-core/scripts/term-gate.sh` runs on it without FAIL. A leftover `terms.md` beside it is a FAIL (upgrade step 11 should have renamed it).
- [ ] Every file under `references/` and `scripts/` is named by a read-table row; every row names an existing file
- [ ] No generic rule text copied into the instance; no other project's vocabulary; no absolute paths or personal hosts in shareable files (`*.local.md` for those)
- [ ] `<prefix>-brainstorm` points at `neuron-looper-brainstorm` and holds only `references/project-lens.md` (+ case files); `<prefix>-testcase` audited against `references/skeleton/testcase.md`
- [ ] this prefix's entry paths measured (`neuron-looper-harness/references/read-budget-detail.md` §6): bare ≤ 3.5k · disc ≤ 8k · build ≤ 12k (warn-only); run `scripts/lint-family.sh` (FAIL = 0)
- [ ] Toolchain re-probed (`references/toolchain-probes.md`); hook mode recorded in `references/repo-map.md`
- [ ] Migration only: move list + verification report kept next to the spec, "missing" = 0
