# Testify — optional evidence runner (§2)

> Moved verbatim from the testify entry (`SKILL.md`, v71 slimming); section numbers are unchanged so `testify §N` references still resolve.

For a local command in a Git repository, record evidence by hand next to the result: the
command, its exit code, and the repository's code/config state before and after
(`git rev-parse HEAD` + `git status --porcelain -- . ':!docs' ':!runs'`). Docs and run artifacts
(`docs/`, `runs/`, `.md`/`.txt`/`.rst`/`.log`/images) and untracked files are not part of the
fingerprint — writing the Gate card or saving a screenshot after the run does not invalidate the
evidence, while any code/config edit does. Before close, re-run the two git commands; a changed
HEAD or a non-empty status means the evidence is stale. This is local, unsigned evidence. The test plan and observed result still need review.
