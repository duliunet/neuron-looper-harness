# neuron-looper-harness changelog

> Never read at runtime.

- opencode-context 2.0.0 (renamed from goal-cron): keeps the per-turn entry pack, compaction-recovery reminder, `[checkpoint N]`, and spec-lock renew / release; drops `goal_*`, the goal continuation loop, and `Cron*`. Install by hand with the copy steps in `assets/opencode-context/README.md` (`~/.config/opencode/plugins/looper-context/`). OpenCode `/goal` and `/automation` cover goals and scheduling. Without the plugin, the harness follows the text rules. Reinstalling under id `opencode-context` does not carry over 1.x `looper:active:` storage; checkpoint / compaction recovery stay disarmed until the milestone (or recovery) skill is invoked again. Delete any leftover `looper-goal-cron/` copy first.
- The repo-map record line is `Context | opencode-context=...` (replaces `Goals | goal/cron=...`).

- v1.0 — first public release
- Removed `scripts/git-report.sh`, `gitfacts.py` / `gitfacts.sh` and `session-audit.py`: `references/git-report.md` §4 lists plain git commands; `references/wording.md` §3 scans added lines with one pipeline.
- goal-cron 1.6.0 (superseded name and path; the bundle is now `opencode-context` 2.0.0 in `assets/opencode-context/`): `slice-check.js` removed (its gate script is not in this repository); installed by hand with the copy steps then in `assets/goal-cron/README.md`.
- Spec lock ported to `scripts/spec-lock.py` (Python 3.8+ stdlib, optional); `spec-lock.sh` and its shell test are removed; tests: `scripts/spec-lock.test.py`.
- Entry first screen (SKILL.md + `references/read-budget.md`) trimmed back under the 3.5k cap; the one-line iron rules point to their full text instead of restating it.
- goal-cron (superseded name; same behaviour in `opencode-context`): the entry pack resolves the home directory on Windows (`USERPROFILE`, then `os.homedir()`, which may fail and is then skipped) and the package declares its license.
- Close self-check at harness close (`references/work-kinds.md` §3 item 1, run first, before anything is marked closed): language-version consistency, cross-platform use, script fallback, desensitization, verbosity, compatibility and elegance; a problem is asked at once with situation, difficulty and directions. In 【自动档】 the engineering assume-bugs question takes the recommended option (review) and never the skip; a close self-check problem or a design-changing review finding still stops and asks.
- Review receipts accept `not reviewed (user skipped)` for an ordinary change the user chose not to review; the PowerShell git sweep strips the root prefix before filtering; Windows scratch uses `TEMP` / `TMP` and `$env:USERPROFILE`.
