# Testify — findings for developers (§6)

> Moved verbatim from the testify entry (`SKILL.md`, v71 slimming); section numbers are unchanged so `testify §N` references still resolve.

## 6. Findings for developers — mandatory end of every test report

Every test report **opens** with a three-part summary in the user's preferred language or, if unset, the language of the current discussion.

1. Give the verdict, tested scope and report path in one sentence.
2. Show tested modules or cases and their §1c verdicts in a compact plain-text tree (`├─`, `└─`), followed by exactly one flow line using `->`.
3. Number any follow-ups or decisions, one short line each with a recommended default.

After the summary, the report body opens with the status flow (`neuron-looper-harness/references/status-report.md`: state line · what the run left untouched · the test plan's cells as a ✓/□ checklist, each ✓ with its §1c verdict and its measured number or coordinate chain) and ends with this table, even when it is empty ("no findings" is a valid row), **followed by status-flow block ⑤** — the spec's done share (counted from `▶ 开发计划`) and one recommended next focus.

| # | Category | Symptom | Minimal repro | Suspected location | Evidence | Route |
|---|---|---|---|---|---|---|
| 1 | product defect | <what happened vs expected> | <one command> | <file + symbol, or "unknown"> | <path> | next dev slice |

Categories and where they go — the coordinator routes each row the same day:

| Category | Meaning | Route |
|---|---|---|
| **product defect** | The code is wrong against an agreed rule | Next development slice, with the repro as its first test |
| **contract gap** | The interface between two parts cannot express what is needed | The contract owner's next slice |
| **design gap** | The behavior is undecided; any choice changes what users see | The spec's pending-decision queue, with a recommended default |
| **testability gap** | Something could not be verified for lack of a read path, probe, or log anchor | Development backlog (add the read path) |
| **harness defect** | The test tooling was wrong | Tester fixes it; counted in the yield ledger |
| **observation** | True, harmless, worth knowing | Ledger only |

Writing rules: one row per finding; the repro must run without the reporter; "suspected location"
says how it is known (read the code / measured / inferred); never bury a finding in prose above the table.
