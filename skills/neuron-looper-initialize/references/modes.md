# neuron-looper-initialize — moved from SKILL.md (§2, §2b, §2c)

Verbatim body; section numbers unchanged so `§N` references resolve here.

## 2. Generate (one-line form; full procedure in `references/generate.md`)

① Evidence first (spec subdir, build files, sibling skills); a milestone already exists → **upgrade mode, never regenerate** (it would destroy case law). ② Ask at most 3 questions: "compiling green ≠ what green?" (no answer → do not generate), verdict artifact shape, spec location + sibling skills + brainstorm skill (absent → generate it via skill-creator first). ③ Copy the skeleton per §1, translate, fill slots; after copy, the instance must carry the empty-goal bare-invoke paragraph from current `router.md` (never leave "Bare invocation runs the whole chain" wording); create `<prefix>-looper-milestone/references/case-law.md` (empty headers) and `<prefix>-looper-milestone/references/<prefix>.genome.md` from `references/skeleton/genome.md` (drop the placeholder `T01` row, seed no row, `基因闸门: 宽限`; root candidates go to the user one at a time and become rows only after the answer; first file in the read table; never create a `terms.md` — see `references/generate.md`) and `<prefix>-looper-milestone/references/repo-map.md` when needed; **generate the sibling `<prefix>-testcase` from `references/skeleton/testcase.md`, filling every coordinate from evidence — a runner that does not exist is recorded as "not built yet" with what is used today, never invented**; never import another domain's case law. ④ Ensure the shared generic component `neuron-looper-core/references/diagram.md` is present under the skills root (see §2c) and wire it into the generated milestone's read table + process narration. ⑤ Seed 2–3 error rules. ⑥ Banner with one-line version stamp; history in `CHANGELOG.md`.

**Before ③, probe the toolchain.** Two dependencies: (a) the agent's per-turn context hook — record A/B/C in the instance's `<prefix>-looper-milestone/references/repo-map.md`, A only when the probe is green, the instance has a machine-readable anchor, and the user consents to touching global config, otherwise B; (b) the Remotion skill family for PM prototype stills — check `remotion-best-practices` in the available-skills list, ask install-now / ASCII-for-now / skip, never install silently. Probe read-only; install nothing during the probe. Procedure: `references/toolchain-probes.md`. **A new machine is a migration, not a probe**: `references/machine-migration.md` asks before installing the hook-carrying `opencode-context` bundle (OpenCode only — consent, one provider only, self-tested, copied by hand per `neuron-looper-harness/assets/opencode-context/README.md`), and carries the untracked assets by hand.

**Runtime detection first (v66).** Decide the runtime from the model's own self-report of which agent it runs in; if unsure, ask the user. No environment variables. Write the result to the instance `references/project.md` looper-project field `agent_runtime` (`opencode` | `generic`; missing = `generic`): opencode 有插件兜底；generic 无插件，同一清单由模型执行；规则不变. Then the hook probe and the consent step below run unchanged. Either way the slice-exit iron rule and checklist (`neuron-looper-harness/references/status-report.md` §3) go into the router and disciplines.

**Install is harness-gated (v61).** Probing precedes construction, always: only OpenCode with a **green** hook probe and the user's explicit consent may construct or install an entry-pack, and that round runs the bundle's own `node --test` before it counts as installed. Codex, Gemini CLI and an unknown agent construct and install no plugin — they stay on B/C and use the harness-independent (optional) `spec-lock.py` or the milestone's own spec-control. A non-OpenCode machine records `opencode-context=skipped` (user declined) or `opencode-context=not applicable` (the harness cannot host it) and never installs the bundle. A newer bundle version is not a reason to build a plugin for a harness whose hook surface was never proven.

**The advisory spec lock (v61, optional) is part of this contract when a workspace uses it.** It is deliberately harness-independent — a CLI plus one JSON file per spec, carrying owner · timestamps · pid · host, with `acquire` / `release` / `heartbeat` / `status` / `gc` and `--force` — so a harness that cannot host a per-turn hook still gets the same claim discipline. The OpenCode entry pack reads it and renews / releases its own session's claim, never creating one; the milestone's spec-control and ship references own the acquire and release procedure. Changing either side without the other in the same pass leaves a stale contract, exactly like a plugin change without a versions row.

**Plugin upgrades are contract changes.** The per-turn hook plugin and this skill's hook contract are versioned together. Any plugin change that alters the injected pack, the prefix/domain resolution, the injection channel, the checkpoint cadence or scope, the adapter config, the installer or the probe must land in the same pass with: `references/harness-hooks.md` updated (including the resolution order and the rule that an injected entry-pack message never counts as a domain mention), a `CHANGELOG.md` entry (`archive/versions.md` is frozen after v76; bump `core_min` only when instances must change), the `references/checklist.md` audit row, the install/probe docs when they change, and the plugin's own test suite green. A plugin upgrade without the skill sync — or a hook-contract change without the plugin change — is incomplete; the next generation would encode a stale contract. Current `references/` supersede archived `goal-cron` / `looper-goal-cron` install rules; upgrade mode must not follow install paths in `archive/`.

## 2c. Shared generic components (never generated per prefix)

Some family skills are **shared components**, not per-domain instances: the same file serves every
project and must not be forked per prefix. Today the list is `neuron-looper-core/references/diagram.md` (draw the
structure instead of describing it) and, by the same logic, any future `neuron-looper-*` with no
domain slots.

Rules:
- **Presence check, not generation.** Generation and upgrade both verify the component exists under the
  skills root. Missing → install the family copy; present → never overwrite a local edit, just record the
  version you found.
- **Wiring is part of the milestone, the component is not.** A generated milestone carries, in its router,
  one read-table row and one narration rule that Read the component by path — so the
  construction lane pulls it up without the user having to ask. Restating the component's procedure in the
  milestone is a defect: two copies drift.
- **Install once per machine.** A fresh machine gets the shared component from the family checkout, not by
  regenerating each instance; record which components were installed in the generation / upgrade report.
- **A component change is a family change.** Editing the shared component follows the skeleton authoring
  rule (English, no project content, no dates) even though no instance is regenerated for it.

Why: a capability that lives in one project's milestone cannot be pulled up by another project's harness,
and copying it per prefix is how the family ends up with five slightly different sets of visual rules.

## 2b. Upgrade mode — retrofit an existing milestone to the current skeleton

Every invocation of this skill starts by detecting existing milestones:

Set `SKILLS` to OpenCode's skills root first: `~/.config/opencode/skills/` or a
project `.opencode/skills/`.

```bash
SKILLS=~/.config/opencode/skills
ls "$SKILLS" | grep -E -- '-looper-milestone|-brainstorm|-testcase'
# Milestone stamp. Real tokens only — does not match the read-table row 骨架版本史.
# SKILL.md banners: 骨架版本: vNN / Skeleton version: vNN / 骨架 vNN / Skeleton vNN.
# After v71 the last restamp often lives only in references/history-notes.md;
# if SKILL.md has none, take the highest token there (same banner forms, plus
# restamp bullets `- vNN` / `* vNN` and table cells `| vNN |`).
# No shell: open SKILL.md and look for those banner forms (ignore 骨架版本史).
# If none, open references/history-notes.md and take the highest such vNN.
# None in either = no stamp.
ms="$SKILLS/<prefix>-looper-milestone"
stamp=$(grep -E -o '骨架版本: *v[0-9]+|Skeleton version: *v[0-9]+|骨架 v[0-9]+|Skeleton v[0-9]+' "$ms/SKILL.md" 2>/dev/null | grep -E -o 'v[0-9]+' | sort -V | tail -1)
[ -n "$stamp" ] || stamp=$(grep -E -o '骨架版本: *v[0-9]+|Skeleton version: *v[0-9]+|骨架 v[0-9]+|Skeleton v[0-9]+|[-*] v[0-9]+|\| v[0-9]+ \|' "$ms/references/history-notes.md" 2>/dev/null | grep -E -o 'v[0-9]+' | sort -V | tail -1)
printf '%s\n' "${stamp:-none}"
grep -E -o '骨架 v[0-9]+' "$SKILLS/<prefix>-brainstorm/SKILL.md" | sort -V | tail -1   # brainstorm stamp
```

When the requested prefix already has a milestone skill — or the user asks to
"check / refresh / align" milestones without naming one — do not regenerate.
Upgrade instead:

0. **Batch mode (every milestone).** A request that names no prefix, or says
   "all" / "reinstall" / "refresh every milestone", upgrades **every** instance
   under the skills root in one pass — never a single one the model happened to
   pick. Enumerate `*-looper-milestone`, read each stamp, and report one table
   before editing: skill · stamp before → after · gap rows · flesh untouched.
   Work instance by instance; each carries its sibling `<prefix>-brainstorm` and
   `<prefix>-testcase` in the same pass (step 5). An instance already at the
   current version is listed as `up to date` and edited not at all. One
   instance's failure is reported and skipped — it never blocks or hides the
   remaining results. Rationale: a reinstall that refreshes only the prefix the
   model guessed leaves the other instances on an older skeleton, and the user
   cannot tell which one moved.

1. **Read the stamp.** Use the command above (`grep -E`, portable) or the no-shell
   fallback in its comments. A real stamp is a banner token `骨架版本: vNN` /
   `Skeleton version: vNN` / `骨架 vNN` / `Skeleton vNN` — never the read-table
   row `骨架版本史`. After v71, thin instances often have no SKILL.md banner; the
   last restamp lives in `references/history-notes.md` (take the highest token
   when SKILL.md has none, including restamp bullets `- vNN` and table cells
   `| vNN |`). No stamp in either file = pre-stamp era; audit against the full
   §3 (`references/checklist.md`) checklist. A stamp older than the current
   version = audit only the deltas listed in `archive/versions.md`.
2. **Report the gap list to the user before editing** (which skeleton items are
   missing, where they will be inserted). Then retrofit.

   **Re-probe the toolchain and the shared components in the same pass** (`references/toolchain-probes.md`): record the
   harness hook mode and Remotion availability in `<prefix>-looper-milestone/references/repo-map.md`, and verify
   `neuron-looper-core/references/diagram.md` is installed (§2c) — absent → install it, and report what was installed. A hook recorded as A
   whose directory is gone is reinstalled first (`references/machine-migration.md` §3 ③: verify →
   plan → `--yes`); only when the client's hook surface itself is gone does the mode drop to B,
   with the reason in the report. Remotion missing → downgrade and say so.
3. **Skeleton in, flesh untouched.** Only add/repair skeleton items —
   disciplines, stage-chain annotations, gate hard rules, checklist rows —
   written in the target skill's own language (a Chinese milestone gets Chinese
   text; this file stays English). NEVER touch domain flesh: case law, dated
   veto evidence, concluded verdict numbers, filled slots, project vocabulary.
4. **Restamp**: update the one-line version stamp and add a row to the milestone's `CHANGELOG.md`. Verify
   with the same §3 checks (zero pinned line numbers, zero cross-domain
   vocabulary — upgrades are exactly where another project's incidents leak in).
5. **Sibling instances in the same pass.** A milestone, its `<prefix>-brainstorm` and its
   `<prefix>-testcase` upgrade together — never restamp one and leave the others. The brainstorm's stamp is the highest `骨架 vNN` token in its section
   headings (none = audit every brainstorm row); the deltas to apply are the brainstorm table in
   `archive/versions.md`, copied from `neuron-looper-brainstorm` (the source of truth for generic brainstorm
   sections) with domain coordinates kept. Every retrofitted section heading carries `(骨架 vNN)`, which is
   what makes the next upgrade's stamp readable. The testcase instance has no stamp of its own:
   audit it against `references/skeleton/testcase.md` — every coordinate present and true, no
   method text copied in (method stays in `neuron-looper-testify/references/testcase.md`), the coverage matrix naming
   real gaps instead of being empty.
6. **Reply tier retrofit (stamp-independent).** Detect with
   `grep -c "^## 0 Reply tier\|^## 0 答复档" "$SKILLS/<prefix>-looper-milestone/SKILL.md"`; `0` →
   retrofit, otherwise leave it. Copy the `## 0 Reply tier` block of `references/skeleton/milestone-skill.md`,
   translated into the instance's language, directly after the instance's purpose line and before its step
   table; label that table `Steps 1–4 (tiers X / D)` and add the `progress_file` read-table row. In
   `references/project.md` add `progress_file` (and at most two `progress_checks`) to the `json looper-project`
   block, choosing an existing file by evidence (the file Stage 0 resolves as the working spec, when its state
   head is current); none current → one question listing the candidates with their dates, field left out
   until answered. Nothing else moves: case law, project red lines, filled slots, the review block and every
   existing read-table row stay byte-identical (`diff` before/after shows only added lines). The SKILL may pass
   60 lines after this block; that budget is warn-only — report it, never trim flesh to fit. No `core_min`
   bump; record the retrofit in the instance's `references/history-notes.md`.
7. **Family-entry + retired-name retrofit (stamp-independent).** Detect with
   `grep -c "^## 0b Family entry" "$SKILLS/<prefix>-looper-milestone/SKILL.md"`; `0` → copy the `## 0b Family entry`
   block of `references/skeleton/milestone-skill.md`, translated into the instance's language, directly before the
   step table. Then rewrite retired family names in the milestone, its `<prefix>-brainstorm` and `<prefix>-testcase`
   (every file except case law, veto records, history notes and changelogs, which stay byte-identical):
   `neuron-looper-crosscheck` → `neuron-looper-crew/references/crosscheck.md` · `neuron-looper-debate` →
   `neuron-looper-crew/references/debate.md` · `neuron-looper-diagram` → `neuron-looper-core/references/diagram.md`
   (its code-diff renderer is retired: drop any reference to it) · `neuron-looper-readme` → `neuron-looper-engineering/references/readme.md` ·
   `neuron-looper-lintcollect` → `neuron-looper-engineering/references/lintcollect.md` · `neuron-looper-testcase` →
   `neuron-looper-testify/references/testcase.md` (its `references/` → `references/testcase/`); an invoke of a retired name
   becomes a Read of the new path. Project cases and the `<prefix>-testcase` coordinates do not move. Verify: a recursive
   `grep -E 'neuron-looper-(crosscheck|debate|diagram|readme|testcase|lintcollect)'` over the three instances, excluding those
   history files, returns nothing; `sha256sum` of every case-law / veto file is unchanged. Record the retrofit in the
   instance's `references/history-notes.md`; no `core_min` bump.
8. **Term-table retrofit (stamp-independent).** Detect with
   `test -f "$SKILLS/<prefix>-looper-milestone/references/<prefix>.genome.md" -o -f "$SKILLS/<prefix>-looper-milestone/references/terms.md"`;
   absent both → create `references/<prefix>.genome.md` from
   `references/skeleton/genome.md` (header in the instance's language, column names kept), **seeding no row**
   (a row exists only after the user answered the model's question; the template's placeholder `T01` row is dropped), and add it
   to the instance `SKILL.md` read table as the first file read at entry, before the working spec (check that row independently of the file).
   If only `terms.md` exists, leave it for step 11 (do not create a second table). Existing
   specs are not rewritten; their terms are found by the gene scan at the next entry (`neuron-looper-core/references/spec-control-detail.md`
   Stage 0d) and aligned when each spec is written or enters Gate 0' / Stage 1 (`neuron-looper-core/references/term-pointers.md` §1, §4).
   Case law and veto files stay byte-identical (`sha256sum` before/after); existing read-table rows and existing
   `references/history-notes.md` entries stay untouched, the retrofit is appended there. No `core_min` bump: the core title
   does not change, so a bump would enforce nothing.
9. **Entry-keyword retrofit (stamp-independent, opt-in).** Only when the owner names an entry keyword and a pointer table:
   add `entry_keyword` + `pointer_table` to the instance `references/project.md`, the § 0a block from
   `references/skeleton/milestone-skill.md` to the instance `SKILL.md` (instance language), and the keyword to its
   description triggers. Instances without one are left unchanged. Case law byte-identical; append to
   `references/history-notes.md`; no `core_min` bump.

10. **Genome upgrade (stamp-independent, one instance at a time, on the owner's say-so).** Detect: the instance table (`references/<prefix>.genome.md`, or fallback `references/terms.md`)
   exists and its table header has no `类别` / `Category` column. Upgrade, by appending only: four columns `类别 · 根/长 · 父词 · 旧称`
   (header, separator and every row; values `待认领` unless the owner has approved a classification, then those values and the
   former names of any renamed rows), the config lines `Genome gate: grace` · `Root cap: 12` · `Name cap: 8` (Chinese aliases `基因闸门: 宽限` · `根词上限: 12` · `名称上限: 8` are the same keys), and the sections
   `Candidates & rejected` · `Scanned specs` · `Proper nouns` (`候选与不收` · `已扫描的 spec` · `专有名词`) from `references/skeleton/genome.md`. Rules text in the file that still asks for a
   cross-vendor review of terms is rewritten to the v73 wording (no independent review at term stage). Existing IDs, names,
   definitions, methods, thresholds, sources and statuses stay byte-identical (`cut -d'|' -f1-10` of the old rows before / after);
   new concepts are never added here — they go to `候选与不收` as `待问` and are asked at the next entry (`Stage 0d`).
   Case law and history notes stay byte-identical (`sha256sum` before / after); record the upgrade in the table file's closing
   note, not in history notes. Verify: `python3 neuron-looper-core/scripts/term-gate.py` on that file runs and ends `PASS` (cannot run or errors → walk items 3 and 9–15 in
   `neuron-looper-core/references/term-pointers-detail.md` §7 by hand, recorded `PASS (by hand, …)`; warnings
   allowed while the gate is `grace` / `宽限`; the owner switches it to `hard` / `硬` after confirming the roots). Then run step 11 if the file is still named `terms.md`. No `core_min` bump.

11. **Genome filename (stamp-independent, one instance at a time, on the owner's say-so; may run in the same pass as step 10).** Detect:
    `test -f "$SKILLS/<prefix>-looper-milestone/references/terms.md" && ! test -f "$SKILLS/<prefix>-looper-milestone/references/<prefix>.genome.md"`.
    Then `git mv` (plain `mv` only if the instance is not in git) `references/terms.md` → `references/<prefix>.genome.md`.
    Rewrite the instance `SKILL.md` read-table path, and any live (not case-law, not history-notes) pointer, from `references/terms.md`
    to `references/<prefix>.genome.md`. Put that row first in the read table: the entry seed, before the working spec.
    Existing IDs, names, definitions and case-law / history-notes stay byte-identical (`sha256sum` before / after).
    Verify `python3 neuron-looper-core/scripts/term-gate.py` on the new path ends `PASS` (cannot run or errors → the same by-hand walk in `term-pointers-detail.md` §7; warnings allowed in `宽限`). No `core_min` bump.

12. **Phase state machine + alignment preflight (v79, `core_min` → 79).** Detect: `core_min < 79` or the § `0b` block lacks the preflight line. Per instance: add the two `0b` bullets from `references/skeleton/milestone-skill.md` (genome-alignment preflight + `状态`/`阶段`) translated into the instance's language; set `core_min: 79` in `references/project.md`; append a `v79` row to `references/history-notes.md`; and migrate **only** the spec named by `docs/<prefix>/.active-spec` — replace a legacy `阶段规则` row with `阶段` (else add it; map from the status head and cards: an active `gate2`/slice record → `engineering`, `讨论中` → `brainstorm`, `已收口` → `close`) and add a `Genome alignment` row carrying the checker's one-line verdict. Historical specs stay untouched. Case law, veto files and existing history rows stay byte-identical (`sha256sum` before/after). Verify: `term-gate.py --workspace <ws> --prefix <p> --summary` runs, the active spec carries both rows, and the new `references/checklist.md` rows pass.

13. **Restart rule + `--phase` exit check (v80, `core_min` → 80).** Detect: `core_min < 80` or the § `0b` preflight bullet lacks the `阶段` restart / `receipt-check.py --phase` clause. Per instance: append the clause from `references/skeleton/milestone-skill.md` to the preflight bullet (instance language); set `core_min: 80`; append a `v80` row to `references/history-notes.md`. Do not add `receipt-schema: v81` to existing specs (they stay warning-only); new specs carry it. Case law, veto files and existing history rows stay byte-identical (`sha256sum` before/after).

**Current version: v80** (the `(vNN)` in the `neuron-looper-core` title). `archive/versions.md` is frozen after v76's row: generic changes from now on go into `neuron-looper-core/CHANGELOG.md` and need no instance upgrade; an instance changes only for project facts or a `core_min` bump. A v70-or-older instance is migrated, not patched: use `references/migrate-v71.md` from the v1.0 release (this edition no longer ships it), then upgrade here.
