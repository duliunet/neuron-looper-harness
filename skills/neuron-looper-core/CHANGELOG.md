# neuron-looper-core changelog

> Never read at runtime.

- v1.0 — first public release
- Language rule and English/Chinese aliases: `references/language.md`; `term-gate.sh` accepts both heading and status forms.
- Specs may cite term IDs (agent-to-agent); only words to the user must use the plain name plus an explanation. Gate item 16 is retired and `term-gate.sh` no longer flags IDs in spec prose, basis lines or plan cells; IDs of missing / retired rows still hit #14.
- Term checker ported to `scripts/term-gate.py` (Python 3.8+ stdlib); `term-gate.sh` and its shell test are removed; tests: `scripts/term-gate.test.py`. The checker is an optional helper: without Python, walk items 3 and 9–15 by hand (`references/term-pointers.md`). Spec lock and ship steps are marked optional.
- `references/term-pointers.md` is now the lean form (≤2k tokens); the full text with the same § numbers is `references/term-pointers-detail.md`. "Diagnosis cap" and "Status flow at every exit" each keep one full copy (`disciplines.md`, `gates-detail.md`); the other detail files point there.
- `SKILL.md` carries the script fallback in one line: scripts are optional, shell snippets are POSIX examples, a script error is "cannot run" (do the step by hand), never a PASS or FAIL.
