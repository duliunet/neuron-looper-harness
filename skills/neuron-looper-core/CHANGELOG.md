# neuron-looper-core changelog

> Never read at runtime.

- 2026-12-18 Stage chain paragraph: every progress report and confirmation ask carries the Design + Alignment lines of harness `status-report.md` §2b (harness v83d); never a bare "next step?" / "start?".
- 2026-12-15 fatal ③: the slice-exit checklist now names `screenshot`, and a compaction summary / handoff card must keep the checklist and the evidence-tier requirement; the first harness call after a compaction re-reads `status-report.md` §3 (companion of harness v83).
- 2026-12-11 `term-pointers.md` §5 and `term-pointers-detail.md` §5: a semantic row change syncs only active / in-flight specs; closed or archived specs are not rewritten or bannered and are checked on reopen by the harness Gate 1 old-spec drift repair.

- 2026-12-08 Gate 2 needs a real testify call and `receipt-check.py --phase`; missing / unknown `阶段` → `brainstorm` and restart; `ship` needs a `gate3` pass or the docs / config / tweak shortcut; a batch of ≥ 3 independent issues makes `neuron-looper-crew` mandatory.
- 2026-12-08 State head gains the `阶段` phase field (legacy `阶段规则` accepted); term-gate.py adds the genome-alignment summary (`--summary`) and configurable skill roots.
- v78 (2026-12-02) spec review, diagnose-before-build, live-mechanism change sheet (`core_min` stays 71): `references/discussion.md` Stage 1b DIAGNOSE (offline evidence, falsification first, baseline bit-identical) and three build-gate items (`spec-review:` at a terminal value or `n/a`; a `diagnose:` line, `n/a — wording/config only`; live-mechanism change sheet when it applies); `discussion-detail.md` § Diagnose before build; `disciplines.md` § Live-mechanism change sheet.
- v1.0 — first public release
- Language rule and English/Chinese aliases: `references/language.md`; `term-gate.sh` accepts both heading and status forms.
- Specs may cite term IDs (agent-to-agent); only words to the user must use the plain name plus an explanation. Gate item 16 is retired and `term-gate.sh` no longer flags IDs in spec prose, basis lines or plan cells; IDs of missing / retired rows still hit #14.
- Term checker ported to `scripts/term-gate.py` (Python 3.8+ stdlib); `term-gate.sh` and its shell test are removed; tests: `scripts/term-gate.test.py`. The checker is an optional helper: without Python, walk items 3 and 9–15 by hand (`references/term-pointers.md`). Spec lock and ship steps are marked optional.
- `references/term-pointers.md` is now the lean form (≤2k tokens); the full text with the same § numbers is `references/term-pointers-detail.md`. "Diagnosis cap" and "Status flow at every exit" each keep one full copy (`disciplines.md`, `gates-detail.md`); the other detail files point there.
- `references/language.md` § Machine keys lists the Chinese templates kept verbatim in every language (full paths); `assets/prototype-template.svg` uses neutral English labels.
- Script exit 2 is a usage error: fix the call once before treating the script as "cannot run" (`SKILL.md`, `term-pointers.md`, `spec-control-detail.md`). The lean term-pointers header lists when to read `term-pointers-detail.md`; `gates-detail.md` has a `## Status flow at every exit` heading.
- `SKILL.md` carries the script fallback in one line: scripts are optional, shell snippets are POSIX examples, a script error is "cannot run" (do the step by hand), never a PASS or FAIL.
