# neuron-looper-core changelog

> Never read at runtime.

- v1.0 — first public release
- Language rule and English/Chinese aliases: `references/language.md`; `term-gate.sh` accepts both heading and status forms.
- Term checker ported to `scripts/term-gate.py` (Python 3.8+ stdlib); `term-gate.sh` and its shell test are removed; tests: `scripts/term-gate.test.py`.
- Specs may cite term IDs (agent-to-agent); only words to the user must use the plain name plus an explanation. Gate item 16 is retired and `term-gate.sh` no longer flags IDs in spec prose, basis lines or plan cells; IDs of missing / retired rows still hit #14.
