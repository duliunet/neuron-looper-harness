# neuron-looper-harness changelog

> Never read at runtime.

- v1.0 — first public release
- Removed `scripts/git-report.sh`, `gitfacts.py` / `gitfacts.sh` and `session-audit.py`: `references/git-report.md` §4 lists plain git commands; `references/wording.md` §3 scans added lines with one pipeline.
- goal-cron 1.6.0: `slice-check.js` removed (its gate script is not in this repository); installed by hand with the copy steps in `assets/goal-cron/README.md`.
- Spec lock ported to `scripts/spec-lock.py` (Python 3.8+ stdlib, optional); `spec-lock.sh` and its shell test are removed; tests: `scripts/spec-lock.test.py`.
- Entry first screen (SKILL.md + `references/read-budget.md`) trimmed back under the 3.5k cap; the one-line iron rules point to their full text instead of restating it.
- Close self-check at harness close (`references/work-kinds.md` §3 item 5): language-version consistency, cross-platform use, script fallback, desensitization, verbosity, compatibility and elegance; a problem is asked at once with situation, difficulty and directions. Gear mode auto-accepts the engineering assume-bugs question.
