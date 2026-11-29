# neuron-looper-initialize changelog

> Never read at runtime.

- v1.0 — first public release
- Removed `scripts/install-goal-cron.sh` (manual copy steps in `references/machine-migration.md` and the goal-cron README), `scripts/lint-family.sh` (now `references/checklist.md` § Family hygiene), `scripts/machine-probe.sh` (now the `references/toolchain-probes.md` §3 checklist) and the v70→v71 migration aid (`references/migrate-v71.md`, `scripts/legacy/migrate-v71.py`; use the v1.0 release). Scripts are optional helpers: a missing interpreter means the written checklist is walked by hand.
- `versions.md` and `checklist-legacy.md` moved from `references/` to `archive/` (frozen history; still read by upgrade mode). The milestone skeleton is back within the instance budget: the review close-out block points to `neuron-looper-engineering/references/report.md`, and the family-entry lines point to the harness first screen, iron rules, review brief and handoff card.
- Hook-contract changes are recorded in `CHANGELOG.md`; `archive/versions.md` stays frozen after v76 (`SKILL.md`, `references/modes.md`, `references/harness-hooks.md`, `references/authoring-rules.md`).
