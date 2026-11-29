# Changelog

## Unreleased — prompt-driven slim-down

- Removed the OpenCode installer script; the goal-cron plugin (now 1.6.0) is installed by hand with the copy steps in `skills/neuron-looper-harness/assets/goal-cron/README.md`.
- Removed the plugin's slice-exit gate hook (`slice-check.js`): the gate script it called is not part of this repository. The slice-exit checklist in the skills is the rule.
- Replaced the family lint, git sweep, git facts, MR opener and machine probe scripts with written checklists and plain git commands (`initialize/references/checklist.md` § Family hygiene, `harness/references/git-report.md` §4, `gitlab/references/writeback-playbook.md` ⑥, `initialize/references/toolchain-probes.md` §3).
- The term table checker is now `skills/neuron-looper-core/scripts/term-gate.py` (Python 3.8+ standard library, any OS), with the same checks, messages and exit codes as the old shell version. One fix: former names separated by `；` are split on that character only (the shell version could split inside other Chinese characters and miss a collision).
- The advisory spec lock is now `skills/neuron-looper-harness/scripts/spec-lock.py` (Python 3.8+ standard library, any OS) and is marked optional: only needed when several sessions share one workspace. Same commands, lock file format, messages and exit codes as the shell version. Two fixes: `--prefix` / `--owner` / `--ttl` / `--docs` with no value now exit 2 instead of looping forever, and `status` / `gc --docs <missing dir>` now exit 1 instead of printing the error and then "no locks".
- `scripts/test-all.sh` is replaced by `scripts/test-all.py` (goal-cron `node --test`, `term-gate.test.py`, `spec-lock.test.py`). Scripts are optional helpers, not requirements: when the environment cannot run one, the agent skips it and walks the written checklist (`core/references/term-pointers.md`, `initialize/references/checklist.md`, `initialize/references/toolchain-probes.md`); `test-all.py` skips a suite whose interpreter is missing. The README lists no script prerequisites.
- Moved the OpenCode session audit and the v70→v71 migration aid out of this repository (use the v1.0 release for a v70-or-older instance).
- Pre-push cleanup: removed the unused Remotion frames and their source (`docs/looper-flow-*.png`, `docs/diagrams/`); the plugin resolves the home directory on Windows (`USERPROFILE` / `os.homedir()`) and declares its license; Linux-only checks (`findmnt`, systemd timers) are marked with macOS / Windows equivalents; a script error is "cannot run" (do the step by hand), never a PASS or FAIL; the Chinese template headings matched by the hook are declared machine keys (`core/references/language.md`); the wireframe template uses neutral English labels.
- Slimmer entry paths: the harness first screen, the milestone skeleton and `core/references/term-pointers.md` (lean form + `term-pointers-detail.md`) are back within their budgets; duplicated rule paragraphs keep one home; `initialize` moves its frozen version table and legacy checklist to `archive/`; two README sections are shorter in both languages.
- New rules: a close self-check at harness close and brainstorm exit (six dimensions; any problem is asked at once with situation, difficulty and directions); an assume-bugs round before independent review in `neuron-looper-engineering` (likely bug directions, with `skip review` and typed-answer options); the script fallback is one line in `neuron-looper-core/SKILL.md`.

## v1.0 — first public release

First public release of the generic neuron-looper skill family.

- Questions, new specs and replies follow the user's current language; existing files keep theirs. English and Chinese aliases for term picks, gear mode, and genome/spec headings are accepted equally (`skills/neuron-looper-core/references/language.md`). `term-gate.sh` accepts both forms.
- Illustrated README (English and Chinese): banner, term-awakening, pipeline and skill-family diagrams in `docs/assets/`, with light/dark variants.
