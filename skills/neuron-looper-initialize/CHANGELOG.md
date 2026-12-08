# neuron-looper-initialize changelog

> Never read at runtime.

- 2026-12-08 Checklist and harness-hooks require running the alignment gate on every in-flight spec; skeleton carries the phase field.
- 2026-12-02 v78: `references/modes.md` current version is v78; no skeleton change for instances.
- Stamp read (§2b): the upgrade-mode command no longer matches the read-table row `骨架版本史`. It accepts banner forms `骨架版本: vNN` / `Skeleton version: vNN` / `骨架 vNN` / `Skeleton vNN`, and when SKILL.md has none (typical after v71) takes the highest token from `references/history-notes.md` (banner forms, plus restamp bullets `- vNN` and table cells `| vNN |`). `grep -E` plus a no-shell reading fallback.

- Hook / migration / probe docs now describe the `opencode-context` bundle (entry pack, compaction recovery, `[checkpoint N]`, spec-lock renew / release) instead of `goal-cron`. The repo-map record line is `Context | opencode-context=...` (upgrade / re-probe replaces any `Goals | goal/cron=...` line). Current `references/` supersede archived `goal-cron` / `looper-goal-cron` install rules. Skipping the plugin does not disable OpenCode session loops (native `/automation`). Reinstalling under id `opencode-context` does not carry over 1.x `looper:active:` storage.

- v1.0 — first public release
- Removed `scripts/install-goal-cron.sh` (manual copy steps in `references/machine-migration.md` and the then goal-cron README, now `opencode-context`), `scripts/lint-family.sh` (now `references/checklist.md` § Family hygiene), `scripts/machine-probe.sh` (now the `references/toolchain-probes.md` §3 checklist) and the v70→v71 migration aid (`references/migrate-v71.md`, `scripts/legacy/migrate-v71.py`; use the v1.0 release). Scripts are optional helpers: a missing interpreter means the written checklist is walked by hand.
- `versions.md` and `checklist-legacy.md` moved from `references/` to `archive/` (frozen history; still read by upgrade mode). The milestone skeleton is back within the instance budget: the review close-out block points to `neuron-looper-engineering/references/report.md`, and the family-entry lines point to the harness first screen, iron rules, review brief and handoff card.
- Hook-contract changes are recorded in `CHANGELOG.md`; `archive/versions.md` stays frozen after v76 (`SKILL.md`, `references/modes.md`, `references/harness-hooks.md`, `references/authoring-rules.md`).
